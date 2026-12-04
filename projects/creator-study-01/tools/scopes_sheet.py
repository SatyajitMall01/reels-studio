#!/usr/bin/env python3
"""Scopes for an editor who can't open Premiere's Lumetri Scopes: waveform, RGB parade and
vectorscope of a frame, drawn beside the frame, with the readings a colourist takes from them.

Prototype from creator study 01 (the creator sets exposure on the waveform, balance on the
parade's shadows and highlights, and skin on the vectorscope's skin line). The studio already
reads whole-frame numbers (camera_fidelity.py, colour_report.py, and colour_report.py --gold for a
warm shot's midtone hue); this adds the scope picture and a patch the editor places.

  one frame   scopes_sheet.py <video|image> [--t 3.0] [--ref <file> --ref-t 12.4] [--box x,y,w,h] [--ref-box x,y,w,h]
                  -o sheet.png [--json out.json]
  a reel      scopes_sheet.py <export> --map analysis/map_v<N>.json [--shots a,b] [--at 0.5] [--box x,y,w,h] -o <folder>
              one sheet and one JSON per shot: the export at that shot's time below, the map's clip for it above

Readings (on full-range R'G'B', 0-1):
  exposure   black point (luma p0.5), white point (p99.5), median, share crushed (< 0.02) and clipped (any channel > 0.98)
  balance    R-G and B-G in the darkest 10 % and the brightest 10 % of unclipped pixels, and in near-neutral midtones
  saturation chroma p50 / p95 on the vectorscope, as a share of the 75 % colour-bar radius
  patch      with --box x,y,w,h (fractions of the frame): the mean colour of that patch, its channel offsets and its
             angle off the skin line, like a picker on a face or on something that should be neutral
  skin       pixels in a skin wedge (hue within 25 deg of the skin line at 123 deg, mid luma, modest chroma): their
             share of the frame and the median angle off the line (+ = toward yellow, - = toward red: red sits at
             103 deg, yellow at 175 deg). A warm wall or wood sits in the same wedge, so trust --box on the face.

What it does NOT know (v2, after HQ's review):
  - The drawn waveform is this tool's own (one column per picture column, 256 levels, a light vertical blur). It is
    not Lumetri's scope, and no number here was checked against Lumetri. The 123-degree skin line is the I axis of
    Rec.709 Cb/Cr; it has not been checked against Lumetri's vectorscope either.
  - The upper row is whatever file you give as --ref, or the clip the map names. A map's clip is often a processed
    plate, a stock clip or a generated insert, not a camera file: the JSON says where each row came from and nothing
    more. Its framing is not matched to the export (cover-crop only), so give --ref-box when the patch sits elsewhere.
  - Range and matrix are read from the file's own tags (ffprobe). An untagged YUV file is taken as TV range and, at
    720 lines or more, Rec.709. The JSON records what was read and what was assumed.
Nothing here grades anything: the reel's grade stays in Premiere (CLAUDE.md section 2).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

VERSION = "study-01 v2"
FW, FH = 270, 480          # frame thumbnail
SW, SH = 256, 256          # each scope
SKIN_DEG = 123.0           # the I axis ("skin line") on a Cb/Cr vectorscope
R75 = 0.75 * 0.5           # radius of 75 % colour bars is roughly this in Cb/Cr units of +-0.5
VZOOM = 2.0                # the vectorscope is drawn at 2x: camera footage rarely passes half the 75 % ring
STILLS = (".png", ".jpg", ".jpeg", ".tif", ".tiff")
FONTS = ("/System/Library/Fonts/Menlo.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf", "C:/Windows/Fonts/consola.ttf")


def font(force_default: bool = False):
    if not force_default:
        for f in FONTS:
            try:
                return ImageFont.truetype(f, 11)
            except Exception:
                continue
    try:
        return ImageFont.load_default(size=11)      # Pillow's own font: no path needed
    except TypeError:
        return ImageFont.load_default()


def colour_tags(path: str) -> dict:
    """What the file says about itself, and what this tool assumes where it says nothing."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,pix_fmt,color_range,color_space,color_transfer,color_primaries", "-of", "json", path],
                       capture_output=True, text=True)
    try:
        st = json.loads(r.stdout)["streams"][0]
    except Exception:
        raise RuntimeError(f"can't read {path}")
    pix = st.get("pix_fmt", "")
    rgb = pix.startswith(("rgb", "bgr", "gbr", "pal", "gray", "ya")) or (path.lower().endswith(STILLS) and not pix.startswith("yuv"))
    rng_tag, mat_tag = st.get("color_range"), st.get("color_space")
    assumed = []
    if rgb:
        rng, mat = "pc", None
    else:
        if rng_tag in ("pc", "jpeg") or pix.startswith("yuvj"):
            rng = "pc"
        elif rng_tag in ("tv", "mpeg"):
            rng = "tv"
        else:
            rng = "tv"; assumed.append("range (untagged: taken as TV)")
        if mat_tag in ("bt709", "smpte170m", "bt470bg", "bt2020nc"):
            mat = {"bt2020nc": "bt2020"}.get(mat_tag, mat_tag)
        else:
            mat = "bt709" if int(st.get("height", 0)) >= 720 or int(st.get("width", 0)) >= 1280 else "smpte170m"
            assumed.append(f"matrix (untagged: taken as {mat})")
    return {"width": st.get("width"), "height": st.get("height"), "pix_fmt": pix, "range_tag": rng_tag, "matrix_tag": mat_tag,
            "transfer_tag": st.get("color_transfer"), "range_used": rng, "matrix_used": mat, "assumed": assumed}


def grab(path: str, t: float, tags: dict) -> np.ndarray:
    """One frame as float R'G'B' 0-1 (full range), 270x480, cover-cropped to 9:16."""
    conv = "" if tags["matrix_used"] is None else f":in_color_matrix={tags['matrix_used']}:in_range={tags['range_used']}:out_range=pc"
    vf = f"scale={FW}:{FH}:force_original_aspect_ratio=increase{conv},crop={FW}:{FH},format=rgb24"
    cmd = ["ffmpeg", "-v", "error"]
    if not path.lower().endswith(STILLS):
        cmd += ["-ss", f"{t:.3f}"]
    cmd += ["-i", path, "-frames:v", "1", "-vf", vf, "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    if len(raw) != FW * FH * 3:
        raise RuntimeError(f"could not decode a frame from {path} at {t}s")
    return np.frombuffer(raw, np.uint8).reshape(FH, FW, 3).astype(np.float32) / 255.0


def ycbcr(rgb: np.ndarray):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return y, (b - y) / 1.8556, (r - y) / 1.5748


def patch(rgb: np.ndarray, box) -> dict:
    """What a colourist's picker reads on a patch: its mean colour, luma, and where it sits against the skin line."""
    h, w = rgb.shape[:2]
    p = rgb[int(box[1] * h): int((box[1] + box[3]) * h), int(box[0] * w): int((box[0] + box[2]) * w)].reshape(-1, 3)
    if p.size == 0:
        raise RuntimeError(f"the box {box} is outside the frame")
    y, cb, cr = ycbcr(p[None])
    m = p.mean(axis=0); ang = math.degrees(math.atan2(float(cr.mean()), float(cb.mean()))) % 360
    return {"box": list(box), "rgb": [round(float(v), 4) for v in m], "luma": round(float(y.mean()), 4),
            "R-G": round(float(m[0] - m[1]), 4), "B-G": round(float(m[2] - m[1]), 4),
            "chroma_of_75pct": round(float(math.hypot(float(cb.mean()), float(cr.mean()))) / R75, 3),
            "off_skin_line_deg": round((ang - SKIN_DEG + 180) % 360 - 180, 1)}


def readings(rgb: np.ndarray) -> dict:
    y, cb, cr = ycbcr(rgb)
    yf = y.ravel(); px = rgb.reshape(-1, 3)
    clipped = (px.max(axis=1) > 0.98)
    ok = ~clipped
    if ok.sum() < 100:
        ok = np.ones_like(clipped)
    lo_cut, hi_cut = np.percentile(yf[ok], 10), np.percentile(yf[ok], 90)
    lo = ok & (yf <= lo_cut); hi = ok & (yf >= hi_cut)
    chroma = np.hypot(cb, cr).ravel()
    mid = ok & (yf > 0.25) & (yf < 0.75) & (chroma < 0.03)

    def off(m):
        if m.sum() < 50:
            return None
        p = px[m].mean(axis=0)
        return {"R-G": round(float(p[0] - p[1]), 4), "B-G": round(float(p[2] - p[1]), 4)}

    ang = (np.degrees(np.arctan2(cr, cb)).ravel()) % 360.0
    d = (ang - SKIN_DEG + 180.0) % 360.0 - 180.0
    skin = (np.abs(d) < 25) & (chroma > 0.035) & (chroma < 0.22) & (yf > 0.2) & (yf < 0.85)
    return {
        "exposure": {"black_p0.5": round(float(np.percentile(yf, 0.5)), 4), "white_p99.5": round(float(np.percentile(yf, 99.5)), 4),
                     "median": round(float(np.median(yf)), 4), "crushed_pct": round(100 * float((yf < 0.02).mean()), 2),
                     "clipped_pct": round(100 * float(clipped.mean()), 2)},
        "balance": {"shadows": off(lo), "highlights": off(hi), "neutral_mids": off(mid),
                    "neutral_mid_share_pct": round(100 * float(mid.mean()), 2)},
        "saturation": {"chroma_p50_of_75pct": round(float(np.percentile(chroma, 50)) / R75, 3),
                       "chroma_p95_of_75pct": round(float(np.percentile(chroma, 95)) / R75, 3)},
        "skin": {"share_pct": round(100 * float(skin.mean()), 2),
                 "median_off_line_deg": round(float(np.median(d[skin])), 1) if skin.sum() > 200 else None},
    }


def tone(h: np.ndarray) -> np.ndarray:
    h = np.log1p(h.astype(np.float32)); m = h.max() or 1.0
    return np.clip(h / m * 1.6, 0, 1)


def waveform(chan: np.ndarray, colour) -> np.ndarray:
    """Column-wise histogram of one channel: x = picture column, y = level (top = 1.0)."""
    cols = np.clip((np.arange(chan.shape[1]) * SW / chan.shape[1]).astype(int), 0, SW - 1)
    lev = np.clip(np.rint(chan * (SH - 1)).astype(int), 0, SH - 1)
    hist = np.zeros((SH, SW), np.float32)
    np.add.at(hist, (SH - 1 - lev, np.broadcast_to(cols, chan.shape)), 1)
    hist[1:-1] = 0.25 * hist[:-2] + 0.5 * hist[1:-1] + 0.25 * hist[2:]      # hides the comb of expanded TV-range levels
    return (tone(hist)[..., None] * np.array(colour, np.float32)).astype(np.float32)


def parade(rgb: np.ndarray) -> np.ndarray:
    third = SW // 3
    out = np.zeros((SH, SW, 3), np.float32)
    for i, col in enumerate([(1, 0.25, 0.25), (0.25, 1, 0.25), (0.35, 0.45, 1)]):
        w = waveform(rgb[..., i], col)
        small = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).resize((third - 2, SH), Image.BILINEAR), np.float32) / 255.0
        out[:, i * third + 1: i * third + third - 1] = small
    return out


def vectorscope(rgb: np.ndarray) -> np.ndarray:
    y, cb, cr = ycbcr(rgb)
    x = np.clip(np.rint((cb * VZOOM + 0.5) * (SW - 1)).astype(int), 0, SW - 1).ravel()
    yy = np.clip(np.rint((0.5 - cr * VZOOM) * (SH - 1)).astype(int), 0, SH - 1).ravel()
    hist = np.zeros((SH, SW), np.float32)
    np.add.at(hist, (yy, x), 1)
    col = np.clip(rgb.reshape(-1, 3), 0, 1)
    acc = np.zeros((SH, SW, 3), np.float32); cnt = np.zeros((SH, SW), np.float32)
    np.add.at(acc, (yy, x), col); np.add.at(cnt, (yy, x), 1)
    return np.clip((0.35 + 0.65 * acc / np.maximum(cnt, 1)[..., None]) * tone(hist)[..., None], 0, 1)


def graticules(im: Image.Image, x0: int, y0: int, fnt) -> None:
    d = ImageDraw.Draw(im)
    for k, lab in ((0, "wave"), (1, "parade")):
        xx = x0 + k * (SW + 6)
        for f in (0.0, 0.25, 0.5, 0.75, 1.0):
            yy = y0 + int((1 - f) * (SH - 1))
            d.line([xx, yy, xx + SW - 1, yy], fill=(70, 70, 70))
        d.text((xx + 3, y0 + 2), lab, fill=(200, 200, 200), font=fnt)
    xx = x0 + 2 * (SW + 6); cx, cy = xx + SW // 2, y0 + SH // 2; r = int(R75 * 0.5 * VZOOM * (SW - 1))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(80, 80, 80))
    d.ellipse([cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2], outline=(50, 50, 50))
    d.line([cx - 5, cy, cx + 5, cy], fill=(110, 110, 110)); d.line([cx, cy - 5, cx, cy + 5], fill=(110, 110, 110))
    a = math.radians(SKIN_DEG)
    d.line([cx, cy, cx + int(math.cos(a) * r * 1.1), cy - int(math.sin(a) * r * 1.1)], fill=(255, 190, 120))
    d.text((xx + 3, y0 + 2), "vector 2x (rings 25, 50 %)", fill=(200, 200, 200), font=fnt)


def row(rgb: np.ndarray, label: str, fnt, box=None) -> Image.Image:
    im = Image.new("RGB", (FW // 2 + 8 + 3 * SW + 12, SH + 4), (12, 12, 12))
    th = Image.fromarray((rgb * 255).astype(np.uint8)).resize((FW // 2, FH // 2), Image.BILINEAR)
    if box:
        ImageDraw.Draw(th).rectangle([int(box[0] * FW / 2), int(box[1] * FH / 2), int((box[0] + box[2]) * FW / 2),
                                      int((box[1] + box[3]) * FH / 2)], outline=(255, 255, 0))
    im.paste(th, (0, 10))
    x0 = FW // 2 + 8
    for k, arr in enumerate((waveform(ycbcr(rgb)[0], (0.9, 0.9, 0.9)), parade(rgb), vectorscope(rgb))):
        im.paste(Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)), (x0 + k * (SW + 6), 2))
    graticules(im, x0, 2, fnt)
    d = ImageDraw.Draw(im); d.rectangle([0, 2, 8 * len(label) + 6, 17], fill=(0, 0, 0)); d.text((3, 3), label, fill=(255, 255, 0), font=fnt)
    return im


def one(src, t, ref, ref_t, box, rbox, out_png, fnt, ref_note=None) -> dict:
    out = {"tool": f"scopes_sheet.py ({VERSION})", "frame": {"source": src, "t": t, "box": box}}
    rows = []
    if ref:
        tg = colour_tags(ref); rgb_r = grab(ref, ref_t, tg)
        out["upper"] = {"source": ref, "t": ref_t, "box": rbox, "tags": tg,
                        "what_it_is": ref_note or "the file given as --ref (not checked to be a camera file)"}
        out["upper"].update(readings(rgb_r)); rows.append(row(rgb_r, "upper", fnt, rbox))
        if rbox:
            out["upper"]["patch"] = patch(rgb_r, rbox)
    tg = colour_tags(src); rgb = grab(src, t, tg)
    out["frame"]["tags"] = tg; out["frame"].update(readings(rgb)); rows.append(row(rgb, "export" if ref else f"t={t:g}", fnt, box))
    if box:
        out["frame"]["patch"] = patch(rgb, box)
    sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)), (12, 12, 12))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y)); y += r.height
    sheet.save(out_png); out["sheet"] = out_png
    if ref:
        c, f = out["upper"], out["frame"]

        def dd(sec, key):
            x, yv = c[sec].get(key), f[sec].get(key)
            return None if x is None or yv is None else round(yv - x, 4)

        out["change"] = {"black": dd("exposure", "black_p0.5"), "white": dd("exposure", "white_p99.5"), "median": dd("exposure", "median"),
                         "chroma_p95": dd("saturation", "chroma_p95_of_75pct"), "skin_deg": dd("skin", "median_off_line_deg")}
        if box and rbox:
            cp, fp = c["patch"], f["patch"]
            out["patch_change"] = {"luma": round(fp["luma"] - cp["luma"], 4), "chroma_of_75pct": round(fp["chroma_of_75pct"] - cp["chroma_of_75pct"], 3),
                                   "off_skin_line_deg": round(fp["off_skin_line_deg"] - cp["off_skin_line_deg"], 1)}
    return out


def parse_box(s, ap):
    if not s:
        return None
    try:
        b = [float(v) for v in s.split(",")]
        assert len(b) == 4 and all(0 <= v <= 1 for v in b) and b[2] > 0 and b[3] > 0
        return b
    except Exception:
        ap.error("a box is x,y,w,h as fractions of the frame, e.g. 0.56,0.36,0.10,0.06")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src"); ap.add_argument("--t", type=float, default=0.0)
    ap.add_argument("--ref", help="a file to draw above (the camera file, when you have it)"); ap.add_argument("--ref-t", type=float, default=0.0)
    ap.add_argument("--box", help="x,y,w,h as fractions of the frame: a patch to read like a picker")
    ap.add_argument("--ref-box", help="the same patch in the upper file when its framing differs (default: --box)")
    ap.add_argument("--map", help="analysis/map_v<N>.json: one sheet per shot, the map's clip above the export")
    ap.add_argument("--shots", default="", help="with --map: comma list of shot names (default: all)")
    ap.add_argument("--at", type=float, default=0.5, help="with --map: where in each shot to read, 0-1 (default the middle)")
    ap.add_argument("--plain-font", action="store_true", help="use Pillow's built-in font (what a machine with none of the listed fonts gets)")
    ap.add_argument("-o", "--out", required=True); ap.add_argument("--json")
    a = ap.parse_args()
    fnt = font(a.plain_font); box = parse_box(a.box, ap); rbox = parse_box(a.ref_box, ap) or box
    if not a.map:
        try:
            out = one(a.src, a.t, a.ref, a.ref_t, box, rbox if a.ref else None, a.out, fnt)
        except RuntimeError as e:
            sys.exit(str(e))
        if a.json:
            json.dump(out, open(a.json, "w"), indent=1)
        print(json.dumps(out, indent=1)); return
    m = json.load(open(a.map)); want = {s for s in a.shots.split(",") if s}
    os.makedirs(a.out, exist_ok=True); index = []
    for sh in m["shots"]:
        if want and sh["name"] not in want:
            continue
        t = sh["start"] + a.at * (sh["end"] - sh["start"])
        clip = sh.get("clip"); entry = {"shot": sh["name"], "export_t": round(t, 3), "clip": clip}
        if not clip or not os.path.exists(clip):
            entry["skipped"] = "the map's clip is missing"; index.append(entry); continue
        ref_t = (sh.get("src_in") or 0.0) + (t - sh["start"]) * (sh.get("rate") or 1.0)
        note = ("the clip the map names for this shot, cover-cropped (its framing is not matched). It may be a processed plate, "
                "a stock clip or a generated insert: read the map's note.")
        try:
            out = one(a.src, t, clip, ref_t, box, rbox, os.path.join(a.out, sh["name"] + ".png"), fnt, note)
        except RuntimeError as e:
            entry["skipped"] = str(e); index.append(entry); continue
        out["map"] = {"file": a.map, "shot": sh["name"], "start": sh["start"], "end": sh["end"], "note": (sh.get("note") or "")[:300]}
        json.dump(out, open(os.path.join(a.out, sh["name"] + ".json"), "w"), indent=1)
        entry.update({"clip_t": round(ref_t, 3), "change": out["change"], "black_export": out["frame"]["exposure"]["black_p0.5"]}); index.append(entry)
        print(sh["name"], json.dumps(out["change"]), flush=True)
    json.dump({"tool": f"scopes_sheet.py ({VERSION})", "export": a.src, "map": a.map, "at": a.at, "shots": index},
              open(os.path.join(a.out, "index.json"), "w"), indent=1)
    print(f"{sum(1 for e in index if 'skipped' not in e)} sheet(s), {sum(1 for e in index if 'skipped' in e)} skipped -> {a.out}")


if __name__ == "__main__":
    main()
