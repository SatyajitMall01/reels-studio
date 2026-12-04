#!/usr/bin/env python3
"""Reel-local (men-sit-alone): numeric video scopes per EDL shot, and a shot-match plan for the Premiere grade.

Measures what a colourist reads off Lumetri Scopes, on a few mid-shot frames of every shot:
  waveform  luma p2 (black point) / p50 (mid) / p98 (white point), near-black and clipped share
  parade    per-channel means in shadows / mids / highlights, per-channel p2 / p98
  balance   R-B (temperature) and G-M (tint) in the mids, on near-neutral pixels only, in the shadows, in the highlights
  vector    mean saturation (HSV, on pixels with value > 0.1) and mean chroma
  skin      vectorscope angle of face skin (atan2(Cr, Cb), BT.709) against the skin-tone line (123 deg), skin luma
Faces come from macOS Vision (face rectangles + person segmentation, on-device, free). Skin is read from faces only;
--skin-person also reads it from the person matte (hands, arms) when no face is found, labelled "person".
Writes <out>/<label>_scopes.json and <out>/<label>_scopes.png (per shot: frame | waveform | RGB parade | vectorscope).
The JSON also lists the jump at every cut, worst first.

  .venv/bin/python projects/men-sit-alone/tools/scopes.py measure <video> [--edl analysis/edl_v5.json] [-o analysis/research/scopes] [--n 5]
  .venv/bin/python projects/men-sit-alone/tools/scopes.py match <raw_scopes.json> [--graded <graded_scopes.json>] [--hero 04_C087]
                   [--calib calib.json] -o analysis/research/shot_match_targets.json
  .venv/bin/python projects/men-sit-alone/tools/scopes.py check <export_scopes.json> [--targets analysis/research/shot_match_targets.json]
                   (after a Premiere pass: every shot's values against its target windows, with the slider to trim)

Run from the studio root. Values are on a 0-1 scale of full-range RGB decoded from BT.709 TV range, so 0 = video black
(code 16) and 1 = video white (235): the same 0-100 % as Lumetri's waveform.
"""
import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REEL = Path(__file__).resolve().parents[1]
ROOT = REEL.parents[1]
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)
SKIN_LINE = 123.0          # deg, the I line drawn as the skin-tone line on a YUV vectorscope
# designed spans (brief §4): the title over the opening (rows only), the dissolve at 23.38, the fade over the last 20 frames
AVOID_TIMES = [(23.18, 23.58), (29.29, 30.09)]
TITLE = (0.2, 3.9, 250, 560)   # t0, t1, row0, row1 (full-res rows) excluded from the measurement while the title is up
# tolerance per quantity for "matched" (A2: adjacent shots within about 0.04 exposure and 0.03 warm/cool)
SKIN_FROM_PERSON = False       # --skin-person: without a face, read skin from the person matte (hands, arms)
LV = 220            # waveform rows: one per 8-bit video code (16-235), so no empty bins
VZ = 2.0            # vectorscope zoom (natural footage sits well inside 25 % saturation)
TOL = {"p2": 0.02, "p50": 0.04, "p98": 0.05, "sat": 0.03, "rb": 0.03, "gm": 0.02, "skin": 5.0, "face": 0.06}

FONT = None
for f in ("/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/SFNSMono.ttf"):
    try:
        FONT = ImageFont.truetype(f, 15); break
    except OSError:
        pass
FONT = FONT or ImageFont.load_default()

VISION_SWIFT = r'''
import Foundation
import Vision
import CoreImage
import ImageIO
let a = CommandLine.arguments
let inDir = URL(fileURLWithPath: a[1]), outDir = URL(fileURLWithPath: a[2])
let files = try FileManager.default.contentsOfDirectory(atPath: inDir.path).filter { $0.hasSuffix(".png") }.sorted()
let ctx = CIContext()
var rows: [String] = []
for f in files {
    let url = inDir.appendingPathComponent(f)
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil), let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { continue }
    let h = VNImageRequestHandler(cgImage: img, options: [:])
    let fr = VNDetectFaceRectanglesRequest()
    let seg = VNGeneratePersonSegmentationRequest(); seg.qualityLevel = .accurate; seg.outputPixelFormat = kCVPixelFormatType_OneComponent8
    try? h.perform([fr, seg])
    var faces: [String] = []
    for o in fr.results ?? [] { let b = o.boundingBox; faces.append("[\(b.origin.x),\(b.origin.y),\(b.size.width),\(b.size.height),\(o.confidence)]") }
    rows.append("\"\(f)\":[\(faces.joined(separator: ","))]")
    if let buf = seg.results?.first?.pixelBuffer {
        var m = CIImage(cvPixelBuffer: buf)
        m = m.transformed(by: CGAffineTransform(scaleX: CGFloat(img.width) / m.extent.width, y: CGFloat(img.height) / m.extent.height))
        if let cg = ctx.createCGImage(m, from: CGRect(x: 0, y: 0, width: img.width, height: img.height), format: .L8, colorSpace: CGColorSpaceCreateDeviceGray()),
           let dst = CGImageDestinationCreateWithURL(outDir.appendingPathComponent(f) as CFURL, "public.png" as CFString, 1, nil) {
            CGImageDestinationAddImage(dst, cg, nil); CGImageDestinationFinalize(dst)
        }
    }
}
print("{" + rows.joined(separator: ",") + "}")
'''


# ---------------------------------------------------------------- decoding
def probe(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", str(video)], capture_output=True, text=True).stdout.strip().splitlines()[0].split(",")   # ffprobe 8 can print a stream-group line too
    return int(out[0]), int(out[1])


def frame_at(video, t, w, h):
    vf = f"scale={w}:{h}:flags=area:in_color_matrix=bt709:in_range=tv,format=rgb24"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1", "-vf", vf,
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(raw) < w * h * 3:
        raise RuntimeError(f"no frame at {t:.3f} s in {video}")
    return np.frombuffer(raw[: w * h * 3], np.uint8).reshape(h, w, 3).astype(np.float32) / 255.0


def sample_times(start, end, n):
    d = end - start
    lo, hi = start + max(0.2 * d, 0.2), end - max(0.2 * d, 0.2)
    for a, b in AVOID_TIMES:                       # keep clear of the designed dissolve and fade
        if a < hi and b > lo:
            if a - lo >= hi - b: hi = min(hi, a - 0.04)
            else: lo = max(lo, b + 0.04)
    if n == 1 or hi <= lo:
        return [round((lo + hi) / 2, 3)]
    return [round(lo + (hi - lo) * k / (n - 1), 3) for k in range(n)]


# ---------------------------------------------------------------- measurement
def ycbcr(x):
    y = x @ LUMA
    cb = (x[..., 2] - y) / 1.8556
    cr = (x[..., 0] - y) / 1.5748
    return y, cb, cr


def hsv_sat(x):
    mx, mn = x.max(-1), x.min(-1)
    return np.where(mx > 1e-3, (mx - mn) / np.maximum(mx, 1e-3), 0), mx


def circ_mean_deg(cb, cr, w=None):
    if cb.size == 0:
        return None
    w = np.ones_like(cb) if w is None else w
    return float((math.degrees(math.atan2(float((cr * w).sum()), float((cb * w).sum()))) + 360) % 360)


class Acc:
    """Accumulates one shot's pixels (subsampled) and its scope histograms."""

    def __init__(self, w):
        self.px, self.sk, self.w = [], [], w
        self.wave = np.zeros((LV, 256), np.float64)             # rows = level (0 = top = 1.0), one row per 8-bit video code
        self.par = np.zeros((3, LV, 256), np.float64)
        self.vec = np.zeros((256, 256), np.float64)              # rows = Cr (top +), cols = Cb

    def add(self, x, valid, skin):
        h, w, _ = x.shape
        y, cb, cr = ycbcr(x)
        cols = np.broadcast_to((np.arange(w) * 256 // w)[None, :], (h, w))
        def wf(v): return np.clip((1 - np.clip(v, 0, 1)) * (LV - 1) + 0.5, 0, LV - 1).astype(np.int64)
        vm = valid
        self.wave += np.bincount((wf(y)[vm] * 256 + cols[vm]), minlength=LV * 256).reshape(LV, 256)
        for c in range(3):
            self.par[c] += np.bincount((wf(x[..., c])[vm] * 256 + cols[vm]), minlength=LV * 256).reshape(LV, 256)
        u = np.clip(cb * 255 * VZ + 128, 0, 255).astype(np.int64); v = np.clip(128 - cr * 255 * VZ, 0, 255).astype(np.int64)
        self.vec += np.bincount((v[vm] * 256 + u[vm]), minlength=65536).reshape(256, 256)
        self.px.append(x[vm][::7])                                # every 7th valid pixel is plenty for statistics
        if skin is not None and skin.any():
            self.sk.append(x[skin])

    def stats(self):
        p = np.concatenate(self.px, 0)
        y = p @ LUMA
        sat, mx = hsv_sat(p)
        _, cb, cr = ycbcr(p)
        chroma = np.hypot(cb, cr)
        def bal(m):
            if m.sum() < 200: return None, None
            q = p[m].mean(0)
            return round(float(q[0] - q[2]), 4), round(float(q[1] - (q[0] + q[2]) / 2), 4)
        mid = (y > 0.2) & (y < 0.6)
        neutral = mid & (sat < 0.25)
        shadow = (y > 0.02) & (y < 0.15)
        high = (y > 0.65) & (y < 0.97)
        zones = {}
        for name, m in (("shadows", (y > 0.02) & (y < 0.2)), ("mids", mid), ("highs", (y >= 0.6) & (y < 0.98))):
            zones[name] = [round(float(v), 4) for v in p[m].mean(0)] if m.sum() > 100 else None
        out = {
            "luma": {"p2": r3(np.percentile(y, 2)), "p10": r3(np.percentile(y, 10)), "p50": r3(np.percentile(y, 50)),
                     "p90": r3(np.percentile(y, 90)), "p98": r3(np.percentile(y, 98)), "mean": r3(y.mean()),
                     "near_black_pct": round(float((y < 0.07).mean() * 100), 2),
                     "clip_pct": round(float((mx >= 254.5 / 255).mean() * 100), 2)},
            "parade": {"zones_rgb": zones,
                       "p2_rgb": [r3(np.percentile(p[:, c], 2)) for c in range(3)],
                       "p98_rgb": [r3(np.percentile(p[:, c], 98)) for c in range(3)]},
            "sat": r3(sat[mx > 0.1].mean()), "chroma": r3(chroma.mean()),
            "mid_hue_deg": hue_of(p[mid].mean(0)) if mid.sum() > 200 else None,
        }
        out["balance"] = dict(zip(("mid_rb", "mid_gm"), bal(mid)))
        out["balance"].update(dict(zip(("neutral_rb", "neutral_gm"), bal(neutral))))
        out["balance"].update(dict(zip(("shadow_rb", "shadow_gm"), bal(shadow))))
        out["balance"].update(dict(zip(("high_rb", "high_gm"), bal(high))))
        out["balance"]["neutral_share"] = round(float(neutral.mean()), 3)
        out["skin"] = None
        if self.sk:
            s = np.concatenate(self.sk, 0)
            sy, scb, scr = ycbcr(s)
            ang = circ_mean_deg(scb, scr, np.hypot(scb, scr))
            out["skin"] = {"n": int(len(s)), "angle_deg": round(ang, 1), "off_line_deg": round(ang - SKIN_LINE, 1),
                           "luma_p50": r3(np.median(sy)), "chroma": r3(np.hypot(scb, scr).mean()),
                           "r_over_g": round(float(s[:, 0].mean() / max(s[:, 1].mean(), 1e-4)), 3)}
            out["skin"]["reliable"] = out["skin"]["chroma"] >= 0.035 and out["skin"]["luma_p50"] >= 0.12   # dark or grey faces: angle is noise
        return out


def r3(v):
    return round(float(v), 3)


def hue_of(c):
    mx, mn = float(c.max()), float(c.min()); d = mx - mn
    if d < 1e-6: return None
    if mx == c[0]: h = 60 * (((c[1] - c[2]) / d) % 6)
    elif mx == c[1]: h = 60 * ((c[2] - c[0]) / d + 2)
    else: h = 60 * ((c[0] - c[1]) / d + 4)
    return round(float(h), 1)


def skin_mask(x, face_boxes, person):
    """Face skin: the central part of each Vision face box, inside the person matte, with a loose colour gate.
    Fallback (no face): skin-coloured pixels of the person matte (hands, arms). Returns (mask, source)."""
    h, w, _ = x.shape
    y, cb, cr = ycbcr(x)
    ang = (np.degrees(np.arctan2(cr, cb)) + 360) % 360
    chroma = np.hypot(cb, cr)
    gate = (ang > 70) & (ang < 180) & (chroma > 0.012) & (y > 0.03) & (y < 0.95)
    m = np.zeros((h, w), bool)
    for (fx, fy, fw, fh, conf) in face_boxes:
        if conf < 0.5 or fw * w < 12: continue
        x0, x1 = int((fx + 0.2 * fw) * w), int((fx + 0.8 * fw) * w)
        y0, y1 = int((1 - fy - 0.85 * fh) * h), int((1 - fy - 0.15 * fh) * h)   # Vision origin is bottom-left
        m[max(y0, 0):max(y1, 0), max(x0, 0):max(x1, 0)] = True
    if person is not None: m &= person
    m &= gate
    if m.sum() >= 150:
        return m, "face"
    if person is None or not SKIN_FROM_PERSON:     # default: skin is read from faces only (a person matte also finds glasses and silhouettes)
        return None, None
    m2 = person & (ang > 95) & (ang < 150) & (chroma > 0.03) & (chroma < 0.25) & (y > 0.06) & (y < 0.9)
    return (m2, "person") if m2.sum() >= 400 else (None, None)


def run_vision(pngs_dir, masks_dir):
    with tempfile.TemporaryDirectory() as td:
        sw = Path(td) / "vision.swift"; sw.write_text(VISION_SWIFT)
        r = subprocess.run(["swift", str(sw), str(pngs_dir), str(masks_dir)], capture_output=True, text=True)
    if r.returncode != 0:
        print("  (Vision unavailable: skin from colour only)", r.stderr[-300:], file=sys.stderr)
        return {}
    return json.loads(r.stdout.strip().splitlines()[-1])


def measure(a):
    video = Path(a.video)
    edl = json.loads((ROOT / a.edl).read_text() if not Path(a.edl).is_absolute() else Path(a.edl).read_text())
    W, H = probe(video)
    out_dir = Path(a.o); out_dir.mkdir(parents=True, exist_ok=True)
    label = a.label or video.stem
    shots = edl["shots"]
    plan = [(s, sample_times(s["start"], s["end"], a.n)) for s in shots]
    with tempfile.TemporaryDirectory() as td:
        fdir, mdir = Path(td) / "f", Path(td) / "m"; fdir.mkdir(); mdir.mkdir()
        frames = {}
        for i, (s, ts) in enumerate(plan):
            for k, t in enumerate(ts):
                x = frame_at(video, t, W, H)
                key = f"{i:02d}_{k}.png"; x8 = (x * 255 + 0.5).astype(np.uint8); frames[key] = (i, t, x8)
                Image.fromarray(x8).save(fdir / key, compress_level=1)
        faces = {} if a.no_faces else run_vision(fdir, mdir)
        accs = [Acc(W) for _ in shots]; thumbs = {}; face_n = [0] * len(shots); src = [set() for _ in shots]
        for key in sorted(frames):
            i, t, x8 = frames[key]
            x = x8.astype(np.float32) / 255.0
            valid = np.ones(x.shape[:2], bool)
            if TITLE and TITLE[0] <= t <= TITLE[1]:
                valid[TITLE[2]:TITLE[3]] = False
            mp = mdir / key
            person = (np.asarray(Image.open(mp), np.uint8) > 127) if mp.exists() else None
            fb = faces.get(key, [])
            face_n[i] += sum(1 for f in fb if f[4] >= 0.5)
            sk, how = skin_mask(x, fb, person)
            if sk is not None: sk &= valid; src[i].add(how)
            accs[i].add(x, valid, sk)
            if i not in thumbs or key.endswith(f"_{len(plan[i][1]) // 2}.png"):
                thumbs[i] = x
    res = []
    for i, (s, ts) in enumerate(plan):
        st = accs[i].stats()
        if st["skin"]: st["skin"]["source"] = "face" if "face" in src[i] else "person"
        res.append({"name": s["name"], "start": s["start"], "end": s["end"], "times": ts, "faces_found": face_n[i], **st})
    cuts = cut_jumps(res)
    doc = {"video": str(video), "edl": a.edl, "frames_per_shot": a.n, "scale": "0-1 full-range RGB from BT.709 TV range",
           "skin_line_deg": SKIN_LINE, "tolerance": TOL, "shots": res, "cuts": cuts,
           "cuts_worst_first": [c["at"] for c in sorted(cuts, key=lambda c: -c["score"])],
           "spread": spread(res)}
    jp = out_dir / f"{label}_scopes.json"; jp.write_text(json.dumps(doc, indent=1))
    contact(res, accs, thumbs, out_dir / f"{label}_scopes.png", label)
    print(f"✓ {jp}\n✓ {out_dir / (label + '_scopes.png')}")
    print_table(res, cuts)


def val(s, q):
    b = s["balance"]
    return {"p2": s["luma"]["p2"], "p50": s["luma"]["p50"], "p98": s["luma"]["p98"], "sat": s["sat"],
            "rb": b["mid_rb"], "gm": b["mid_gm"],
            "skin": s["skin"]["angle_deg"] if s.get("skin") and s["skin"].get("reliable") else None,
            "face": (s["skin"] or {}).get("luma_p50")}[q]


def cut_jumps(res):
    out = []
    for a_, b_ in zip(res, res[1:]):
        d = {}
        for q in TOL:
            va, vb = val(a_, q), val(b_, q)
            d[q] = None if va is None or vb is None else round(vb - va, 3 if q != "skin" else 1)
        score = max(abs(v) / TOL[q] for q, v in d.items() if v is not None)
        worst = max((q for q in d if d[q] is not None), key=lambda q: abs(d[q]) / TOL[q])
        out.append({"at": b_["start"], "from": a_["name"], "to": b_["name"], "delta": d, "score": round(score, 2), "worst": worst})
    return out


def spread(res):
    """Reel-wide spread of each quantity (max - min, and std): how far the shots sit from one grade."""
    o = {}
    for q in TOL:
        v = [val(s, q) for s in res if val(s, q) is not None]
        o[q] = {"min": round(min(v), 3), "max": round(max(v), 3), "range": round(max(v) - min(v), 3), "std": round(float(np.std(v)), 3)}
    return o


def print_table(res, cuts):
    print(f"\n{'shot':20s} {'p2':>6s} {'p50':>6s} {'p98':>6s} {'sat':>6s} {'midRB':>7s} {'midGM':>7s} {'neuRB':>7s} {'shdRB':>7s} {'skin°':>6s} {'skinY':>6s}")
    for s in res:
        b = s["balance"]; k = s["skin"] or {}
        f = lambda v, n=3: "   -  " if v is None else f"{v:+.{n}f}" if isinstance(v, float) and v < 0 else f"{v:.{n}f}" if v is not None else "-"
        print(f"{s['name']:20s} {s['luma']['p2']:6.3f} {s['luma']['p50']:6.3f} {s['luma']['p98']:6.3f} {s['sat']:6.3f} "
              f"{b['mid_rb'] if b['mid_rb'] is not None else float('nan'):+7.3f} {b['mid_gm'] if b['mid_gm'] is not None else float('nan'):+7.3f} "
              f"{b['neutral_rb'] if b['neutral_rb'] is not None else float('nan'):+7.3f} {b['shadow_rb'] if b['shadow_rb'] is not None else float('nan'):+7.3f} "
              f"{k.get('angle_deg', float('nan')):6.1f} {k.get('luma_p50', float('nan')):6.3f}")
    print("\ncuts, worst first:")
    for c in sorted(cuts, key=lambda c: -c["score"]):
        print(f"  {c['at']:6.2f} {c['from']:>18s} → {c['to']:18s} score {c['score']:5.2f} ({c['worst']})  {c['delta']}")


# ---------------------------------------------------------------- contact sheet
def _blur(h, axes=(0,)):
    for ax in axes:                                   # 1-2-1 twice: hides the empty bins between decoded 8-bit levels
        for _ in range(2):
            h = 0.5 * h + 0.25 * (np.roll(h, 1, ax) + np.roll(h, -1, ax))
    return h


def _scope_img(hist, color, size, axes=(0,)):
    hist = _blur(hist, axes)
    nz = hist[hist > 0]
    h = np.clip(hist / max(np.percentile(nz, 99.0) if nz.size else 1, 1e-9), 0, 1) ** 0.45
    rgb = (h[..., None] * np.array(color, np.float32)[None, None]).clip(0, 1)
    return Image.fromarray((rgb * 255).astype(np.uint8)).resize(size, Image.BILINEAR)


def _graticule(img, levels=(0, 0.25, 0.5, 0.75, 1.0)):
    d = ImageDraw.Draw(img); w, h = img.size
    for l in levels:
        yy = int((1 - l) * (h - 1)); d.line([(0, yy), (w, yy)], fill=(70, 70, 70))
    return img


def _vectorscope(hist, size=256):
    img = _scope_img(hist, (0.85, 0.95, 0.85), (size, size), axes=(0, 1))
    d = ImageDraw.Draw(img); c = size / 2
    for rr in (0.47, 0.235):
        d.ellipse([c - size * rr, c - size * rr, c + size * rr, c + size * rr], outline=(70, 70, 70))
    for name, rgb in (("R", (1, 0, 0)), ("Yl", (1, 1, 0)), ("G", (0, 1, 0)), ("Cy", (0, 1, 1)), ("B", (0, 0, 1)), ("Mg", (1, 0, 1))):
        x = np.array(rgb, np.float32) * 0.75 / VZ               # the 75 % targets, drawn at the zoomed scale (shown at 75/VZ %)
        y_, cb, cr = ycbcr(x[None]); px, py = c + cb[0] * size * VZ, c - cr[0] * size * VZ
        d.rectangle([px - 4, py - 4, px + 4, py + 4], outline=(150, 150, 150)); d.text((px + 6, py - 6), name, fill=(150, 150, 150), font=FONT)
    r = size * 0.47; a = math.radians(SKIN_LINE)
    d.line([(c, c), (c + r * math.cos(a), c - r * math.sin(a))], fill=(230, 160, 90), width=1)
    d.line([(c - 4, c), (c + 4, c)], fill=(120, 120, 120)); d.line([(c, c - 4), (c, c + 4)], fill=(120, 120, 120))
    return img


def contact(res, accs, thumbs, path, label):
    TW, TH, SH = 162, 288, 288
    rows = []
    for i, s in enumerate(res):
        th = Image.fromarray((thumbs[i] * 255 + 0.5).astype(np.uint8)).resize((TW, TH), Image.LANCZOS)
        wave = _graticule(_scope_img(accs[i].wave, (0.6, 1.0, 0.6), (300, SH)))
        par = Image.new("RGB", (3 * 170 + 8, SH))
        for c, col in enumerate(((1, 0.35, 0.35), (0.35, 1, 0.35), (0.45, 0.55, 1))):
            par.paste(_graticule(_scope_img(accs[i].par[c], col, (170, SH))), (c * 174, 0))
        vec = _vectorscope(accs[i].vec, SH)
        row = Image.new("RGB", (TW + 300 + par.width + SH + 40, TH + 40), (16, 16, 16))
        x = 0
        for im in (th, wave, par, vec):
            row.paste(im, (x, 36)); x += im.width + 10
        b = s["balance"]; k = s["skin"]
        txt = (f"{s['name']}  {s['start']:.2f}-{s['end']:.2f}   p2 {s['luma']['p2']:.3f}  p50 {s['luma']['p50']:.3f}  p98 {s['luma']['p98']:.3f}"
               f"   sat {s['sat']:.3f}   mid R-B {b['mid_rb']:+.3f} G-M {b['mid_gm']:+.3f}"
               + (f"   skin {k['angle_deg']:.0f}° ({k['off_line_deg']:+.0f}, {k['source']})" if k else "   skin -"))
        ImageDraw.Draw(row).text((6, 8), txt, fill=(235, 235, 235), font=FONT)
        rows.append(row)
    W = max(r.width for r in rows)
    sheet = Image.new("RGB", (W, sum(r.height for r in rows) + 30), (8, 8, 8))
    ImageDraw.Draw(sheet).text((6, 6), f"{label}: frame | luma waveform (0-100 %) | RGB parade | vectorscope ×{VZ:g} (targets at {75 / VZ:g} %, skin line {SKIN_LINE:.0f}°)",
                               fill=(200, 200, 200), font=FONT)
    y = 30
    for r in rows:
        sheet.paste(r, (0, y)); y += r.height
    sheet.save(path, optimize=True)


# ---------------------------------------------------------------- shot-match plan
# Light groups of this reel (brief §1 arc: day → late afternoon → night → dusk). The reel-wide SPINE (black point,
# white roll-off, skin on the skin-tone line, neutral shadows) is one value for every shot; warmth, saturation and mid
# luma are one value per group: the approved BALANCE arc (p5l: day +0.04 / 0.24, dusk and night +0.08 / 0.30, the
# golden silhouette keeps its gold), matched two-sided this time, with tint and black point matched too.
GROUPS = {"day": ["00_NEW_chai", "01_K104_bookseller", "02_C083", "03_AI_bench", "04_C087", "06_C095"],
          "temple": ["05_C050_priest"], "golden": ["07_AI_silhouette"], "late": ["08_HERO_longexp"],
          "dusk_night": ["09_AI_portrait", "10_AI_oldman", "11_AI_eyes"]}
# per group: mid R-B target, saturation target, p50 window, face-luma window (V1 output, before the V3 look)
FACE = (0.18, 0.30)   # one face-luma window for every group (V1 output, before the look)
GROUP_T = {"day":        {"mid_rb": 0.04, "sat": 0.22, "p50": (0.30, 0.45), "face": FACE},
           "temple":     {"mid_rb": 0.10, "sat": 0.36, "p50": (0.24, 0.32), "face": FACE},   # proposal: p5n kept 0.15 / 0.50
           "golden":     {"mid_rb": 0.15, "sat": 0.28, "p50": (0.45, 0.58), "face": None},
           "late":       {"mid_rb": 0.08, "sat": 0.26, "p50": (0.26, 0.36), "face": FACE},
           "dusk_night": {"mid_rb": 0.08, "sat": 0.30, "p50": (0.22, 0.34), "face": FACE}}
SPINE = {"p2": (0.0, 0.03), "p2_target": 0.02, "p98": (0.75, 0.92), "clip_pct_max": 0.5, "skin_deg": (SKIN_LINE - 6, SKIN_LINE + 6),
         "shadow_rb": (-0.02, 0.02), "shadow_gm": (-0.02, 0.02), "neutral_gm": (-0.012, 0.028)}
REAL = {"01_K104_bookseller", "02_C083", "04_C087", "05_C050_priest"}       # camera footage: camera bands apply (effects-playbook §A2)
NIGHT_RULE = False   # project.md: v0.12.1's night camera-true rule doesn't apply here (the director picked the reference look)
EXCEPT = {"01_K104_bookseller": {"sat": (0.28, 0.34), "face": None,          # the stall is blue paint; his face stays at camera level (p5o/p5p)
                                 "why": "blue paint stall carries the saturation; face kept at camera level (director p5o)"}}
# first-order slider models until calibrated on this machine (doc Step 0). --calib calib.json overrides any of them.
CALIB = {"exp_gamma": 2.4,   # Lumetri Basic runs in linear light (blob: Linearize 2.4 → BasicCorrection3): display gain = 2^(E/2.4)
         "temp_k": 0.0050,   # ΔR-B per Temperature unit per unit of mid luma (goddess C010: +75 → ≈ +0.115 at mid ≈ 0.3)
         "tint_k": 0.0050,   # ΔG-M per Tint unit (+ = magenta = G down) per unit of mid luma: assumed equal to temp_k
         "blacks_k": 0.0008, # Δp2 per Blacks unit (goddess C007/C010, moved together with Contrast/Shadows: rough)
         "whites_k": 0.0015, # Δp98 per Whites unit: guess
         "hl_k": 0.0020,     # Δp98 per Highlights unit: guess
         "shadows_k": 0.0012}  # Δ face luma (a face in shade, about 0.1-0.2) per Shadows unit: guess


def group_of(name):
    for g, ns in GROUPS.items():
        if name in ns: return g
    return "day"


def reliable_skin(s):
    k = s.get("skin")
    return bool(k) and k["chroma"] >= 0.035 and k["luma_p50"] >= 0.12


def face_luma_ok(s):
    k = s.get("skin")
    return bool(k) and k.get("source") == "face" and k["n"] >= 300


def clampw(v, w):
    return min(max(v, w[0]), w[1])


def plan_shot(s, cal):
    """Lumetri starting values for one shot (V1 clip, one Lumetri), in the order a colourist sets them:
    1 saturation (how much colour the content carries), 2 exposure (the face, else the mid), 3 temperature (the light:
    mid warmth toward the group target, but never pushing near-neutral surfaces out of 0 … +0.08), 4 tint (skin onto the
    skin-tone line, near-neutral whites out of green/magenta), 5 black point and white roll-off, 6 ASC CDL offsets for
    the shadow tint (the scriptable stand-in for the Shadows colour wheel)."""
    name, g = s["name"], group_of(s["name"]); gt = dict(GROUP_T[g]); ex = EXCEPT.get(name, {})
    L, b = s["luma"], s["balance"]; real = name in REAL
    sat_w = ex.get("sat", (gt["sat"] - 0.03, gt["sat"] + 0.03)); face_w = ex["face"] if "face" in ex else gt["face"]
    notes = []
    # 1 saturation: to the group target (real footage at most +5 % over its camera, generated shots at most +15 %)
    sat_t = gt["sat"] if "sat" not in ex else (sat_w[0] + sat_w[1]) / 2
    S = int(round(100 * sat_t / max(s["sat"], 1e-3)))
    S = max(50, min(105 if real else 115, S))
    k_s = S / 100; sat_t = s["sat"] * k_s
    rb_s = b["mid_rb"] * k_s                                          # chroma (and so mid R-B) scales with saturation
    n_ok = b["neutral_share"] >= 0.08 and b["neutral_rb"] is not None
    nrb_s = (b["neutral_rb"] * (0.5 + 0.5 * k_s)) if n_ok else None   # near-neutral pixels carry little chroma
    ngm_s = ((b["neutral_gm"] if n_ok else b["mid_gm"]) or 0.0) * (0.5 + 0.5 * k_s)
    # 2 exposure: the face into its window when a reliable face is measured, else the mid into the group window
    night = L["mean"] < 0.25
    p50_gain = clampw(L["p50"], gt["p50"]) / max(L["p50"], 1e-3)
    if face_w and face_luma_ok(s):
        basis = "face"; gain = clampw(s["skin"]["luma_p50"], face_w) / max(s["skin"]["luma_p50"], 1e-3)
        # the face leads, but the mid stays inside the group window: a face in shade is lifted with Shadows, not Exposure
        gain = min(gain, gt["p50"][1] / max(L["p50"], 1e-3)) if gain > 1 else max(gain, gt["p50"][0] / max(L["p50"], 1e-3))
    else:
        basis = "p50"; gain = p50_gain
    if gain > 1: gain = min(gain, SPINE["p98"][1] / max(L["p98"], 1e-3))   # no lift past the white roll-off
    if NIGHT_RULE and night and gain > 1:
        gain = 1.0; notes.append("night rule (camera mean < 0.25): no lift (§A0)")
    E = round(cal["exp_gamma"] * math.log2(max(gain, 1e-3)), 2)
    g_d = 2 ** (E / cal["exp_gamma"])
    mid_l = max(0.1, min(0.6, L["p50"] * g_d))
    # 3 temperature: mid warmth toward the group target; near-neutral surfaces kept within 0 … +0.08 (no blue whites);
    #   camera footage warmed by at most +0.01 (p5l: warming real footage pushed skin past the camera)
    d = gt["mid_rb"] - rb_s
    if n_ok:
        d = max(d, 0.0 - nrb_s); d = min(d, 0.08 - nrb_s) if nrb_s < 0.08 else min(d, 0.0)
    if real: d = min(d, 0.0)
    T = int(max(-60, min(60, round(d / (cal["temp_k"] * mid_l)))))
    d = T * cal["temp_k"] * mid_l
    rb_after = rb_s + d
    if rb_after - gt["mid_rb"] > 0.03:
        notes.append(f"mid warmth {rb_after:+.3f} stays {rb_after - gt['mid_rb']:+.3f} over the group target because it is content "
                     "(lamps, bokeh, skin), not the light: if the director wants it calmer, Hue vs Sat on orange −10…−20 % (UI step)")
    # 4 tint: near-neutral G-M into its window; skin onto the line when it is more than 4° off; skin kept inside ±6°
    gm_t = clampw(ngm_s, SPINE["neutral_gm"])
    Ti = -(gm_t - ngm_s) / (cal["tint_k"] * mid_l)
    skin_after = None
    if reliable_skin(s):
        k = s["skin"]; ch = max(k["chroma"] * k_s, 1e-3); off = k["angle_deg"] - SKIN_LINE
        pu = 0.595 * cal["tint_k"] * max(k["luma_p50"] * g_d, 0.1)          # |ΔCbCr| per Tint unit, ~perpendicular to the line
        rot = lambda t: math.degrees(math.atan2(t * pu, ch))                 # + tint (magenta) turns skin toward red (lower angle)
        if abs(off) > 4:
            Ti = math.copysign(ch * math.tan(math.radians(abs(off) - 3)) / pu, off)
        lo, hi = SPINE["skin_deg"]
        for _ in range(60):                                                   # keep the skin inside the window
            a_ = k["angle_deg"] - rot(Ti)
            if a_ < lo: Ti -= 0.5
            elif a_ > hi and Ti < 30: Ti += 0.5
            else: break
        skin_after = round(k["angle_deg"] - rot(round(Ti)), 1)
    Ti = int(max(-30, min(30, round(Ti))))
    gm_after = ngm_s - Ti * cal["tint_k"] * mid_l
    # 5 black point, white roll-off (whites stretched only on day and golden shots: night stays as shot)
    p2_after = L["p2"] * g_d
    Bl = int(max(-40, round((SPINE["p2_target"] - p2_after) / cal["blacks_k"]))) if p2_after > SPINE["p2"][1] else 0
    p98_after = L["p98"] * g_d
    Hi = Wh = 0
    if p98_after > SPINE["p98"][1] or L["clip_pct"] > SPINE["clip_pct_max"]:
        Hi = -int(min(40, round(max(p98_after - SPINE["p98"][1], 0) / cal["hl_k"]) + (15 if L["clip_pct"] > SPINE["clip_pct_max"] else 0)))
    elif p98_after < SPINE["p98"][0] and g in ("day", "golden") and not night:
        Wh = int(min(30, round((SPINE["p98"][0] + 0.02 - p98_after) / cal["whites_k"])))
    Sh = 0; face_after = s["skin"]["luma_p50"] * g_d if s.get("skin") else None
    if face_w and basis == "face" and face_after < face_w[0] - 0.005:
        Sh = int(min(30, round((face_w[0] - face_after) / cal["shadows_k"])))
        notes.append(f"face in shade ({face_after:.3f}) under its window after the capped exposure: Shadows +{Sh} (not Exposure, which would burn the bright surround)")
        face_after += Sh * cal["shadows_k"]
    # 6 shadow tint → ASC CDL offsets: half the excess over ±0.02, at most ±0.02 per channel
    def excess(v, w): return 0.0 if w[0] <= v <= w[1] else v - (w[1] if v > w[1] else w[0])
    drb = 0.5 * excess(b["shadow_rb"] or 0.0, SPINE["shadow_rb"]); dgm = 0.5 * excess(b["shadow_gm"] or 0.0, SPINE["shadow_gm"])
    cdl = [round(max(-0.02, min(0.02, v)), 4) for v in (-drb / 2 + dgm / 3, -2 * dgm / 3, drb / 2 + dgm / 3)]
    if night: notes.append("dark by the camera-mean test (< 0.25): watch the noise if lifted (the night rule is off for this reel)")
    if name in EXCEPT: notes.append(EXCEPT[name]["why"])
    if real: notes.append("camera footage: cooled only, never warmed (p5l); saturation at most +5 % over the camera (§A2 camera bands)")
    lum = {"Temperature": T, "Tint": Ti, "Exposure": E, "Contrast": 0, "Highlights": Hi, "Shadows": Sh, "Whites": Wh,
           "Blacks": Bl, "Saturation": S, "CreativeSaturation": 100}
    pred = {"p2": round(SPINE["p2_target"] if Bl else p2_after, 3), "p50": round(L["p50"] * g_d, 3),
            "p98": round(SPINE["p98"][1] if Hi else min(p98_after + Wh * cal["whites_k"], 1.0), 3), "sat": round(sat_t, 3),
            "mid_rb": round(rb_after, 3), "neutral_rb": round(nrb_s + d, 3) if n_ok else None, "neutral_gm": round(gm_after, 3),
            "skin_deg": skin_after, "face_luma": round(face_after, 3) if face_after is not None else None}
    win = {"p2": list(SPINE["p2"]), "p98": list(SPINE["p98"]), "p50": list(gt["p50"]),
           "mid_rb": [round(gt["mid_rb"] - 0.03, 3), round(gt["mid_rb"] + 0.03, 3)], "neutral_rb": [0.0, 0.08],
           "sat": [round(x, 3) for x in sat_w], "neutral_gm": list(SPINE["neutral_gm"]), "skin_deg": list(SPINE["skin_deg"]),
           "face_luma": list(face_w) if face_w else None, "shadow_rb": list(SPINE["shadow_rb"]), "shadow_gm": list(SPINE["shadow_gm"])}
    return g, win, lum, cdl, pred, basis, notes


def match(a):
    raw = json.loads(Path(a.raw).read_text())
    graded = json.loads(Path(a.graded).read_text()) if a.graded else None
    cal = dict(CALIB)
    if a.calib: cal.update(json.loads(Path(a.calib).read_text()))
    S_ = {s["name"]: s for s in raw["shots"]}
    G_ = {s["name"]: s for s in graded["shots"]} if graded else {}
    rows = []
    for s in raw["shots"]:
        g, win, lum, cdl, pred, basis, notes = plan_shot(s, cal)
        b, L, k = s["balance"], s["luma"], s.get("skin") or {}
        row = {"name": s["name"], "start": s["start"], "end": s["end"], "group": g, "real_camera": s["name"] in REAL,
               "measured_raw": {"p2": L["p2"], "p50": L["p50"], "p98": L["p98"], "clip_pct": L["clip_pct"], "mean": L["mean"],
                                "sat": s["sat"], "mid_rb": b["mid_rb"], "mid_gm": b["mid_gm"], "neutral_rb": b["neutral_rb"],
                                "neutral_gm": b["neutral_gm"], "shadow_rb": b["shadow_rb"], "shadow_gm": b["shadow_gm"],
                                "skin_deg": k.get("angle_deg"), "face_luma": k.get("luma_p50"), "skin_reliable": reliable_skin(s)},
               "target_window": win, "exposure_basis": basis,
               "lumetri_v1": lum,
               "asc_cdl_v1": {"slope_rgb": [1.0, 1.0, 1.0], "offset_rgb": cdl, "power_rgb": [1.0, 1.0, 1.0], "saturation": 1.0},
               "predicted_after_v1": pred, "notes": notes}
        gs = G_.get(s["name"])
        if gs:
            gk = gs.get("skin") or {}
            row["measured_p5p"] = {"p2": gs["luma"]["p2"], "p50": gs["luma"]["p50"], "p98": gs["luma"]["p98"], "sat": gs["sat"],
                                   "mid_rb": gs["balance"]["mid_rb"], "mid_gm": gs["balance"]["mid_gm"], "neutral_gm": gs["balance"]["neutral_gm"],
                                   "shadow_rb": gs["balance"]["shadow_rb"], "skin_deg": gk.get("angle_deg"), "face_luma": gk.get("luma_p50")}
        rows.append(row)
    hero = S_[a.hero]
    doc = {"reel": "men-sit-alone", "edl": raw["edl"], "measured_on": raw["video"], "graded_compare": graded["video"] if graded else None,
           "hero": a.hero, "hero_measured": {"p2": hero["luma"]["p2"], "p50": hero["luma"]["p50"], "p98": hero["luma"]["p98"], "sat": hero["sat"],
                                             "mid_rb": hero["balance"]["mid_rb"], "neutral_rb": hero["balance"]["neutral_rb"],
                                             "neutral_gm": hero["balance"]["neutral_gm"], "skin_deg": (hero.get("skin") or {}).get("angle_deg")},
           "spine": SPINE, "group_targets": GROUP_T, "groups": GROUPS, "real_camera": sorted(REAL), "exceptions": EXCEPT,
           "slider_model": cal, "slider_model_status": "first-order estimates; calibrate with the Step 0 still test, then re-run with --calib",
           "scale": raw["scale"], "shots": rows}
    if graded:
        doc["p5p_cuts_worst_first"] = sorted(graded["cuts"], key=lambda c: -c["score"])
        doc["p5p_spread"] = graded["spread"]
        doc["raw_spread"] = raw["spread"]
    # predicted jumps at every cut after the V1 match (same tolerance units as the measured ones)
    pj = []
    for r1, r2 in zip(rows, rows[1:]):
        p1, p2_ = r1["predicted_after_v1"], r2["predicted_after_v1"]
        d = {q: (None if p1.get(q) is None or p2_.get(q) is None else round(p2_[q] - p1[q], 3)) for q in ("p2", "p50", "sat", "mid_rb", "skin_deg", "face_luma")}
        pj.append({"at": r2["start"], "from": r1["name"], "to": r2["name"], "delta": d})
    doc["predicted_cuts_after_v1"] = pj
    Path(a.o).parent.mkdir(parents=True, exist_ok=True)
    Path(a.o).write_text(json.dumps(doc, indent=1))
    print(f"✓ {a.o}")
    print(f"\n{'shot':20s} {'grp':10s}  Sat   T   Ti     E   Hi  Wh  Bl  Sh | CDL offset R,G,B        | pred p2/p50/sat/RB/skin")
    for r in rows:
        l, p = r["lumetri_v1"], r["predicted_after_v1"]
        o = r["asc_cdl_v1"]["offset_rgb"]
        print(f"{r['name']:20s} {r['group']:10s} {l['Saturation']:4d} {l['Temperature']:+4d} {l['Tint']:+4d} {l['Exposure']:+5.2f} {l['Highlights']:+4d} {l['Whites']:+3d} {l['Blacks']:+3d} {l['Shadows']:+3d} | "
              f"{o[0]:+.3f},{o[1]:+.3f},{o[2]:+.3f} | {p['p2']:.3f} {p['p50']:.3f} {p['sat']:.3f} {p['mid_rb']:+.3f} {p['neutral_rb']} {p['neutral_gm']:+.3f} {p['skin_deg']} {p['face_luma']}")


def check(a):
    """Compare a measured render (scopes.py measure on a Premiere export, V3 look off) with the target windows."""
    tg = json.loads(Path(a.targets).read_text()); ms = json.loads(Path(a.measured).read_text())
    M = {s["name"]: s for s in ms["shots"]}
    cal = tg["slider_model"]
    print(f"{'shot':20s} {'p2':>14s} {'p50':>14s} {'p98':>14s} {'sat':>14s} {'midRB':>15s} {'neuGM':>15s} {'skin°':>13s} {'face':>14s}")
    fails = 0
    for r in tg["shots"]:
        s = M.get(r["name"])
        if not s: continue
        w = r["target_window"]; b = s["balance"]; k = s.get("skin") or {}
        vals = {"p2": s["luma"]["p2"], "p50": s["luma"]["p50"], "p98": s["luma"]["p98"], "sat": s["sat"], "mid_rb": b["mid_rb"],
                "neutral_gm": b["neutral_gm"], "skin_deg": k.get("angle_deg") if k.get("reliable") else None,
                "face_luma": k.get("luma_p50") if k.get("source") == "face" else None}
        cells, hints = [], []
        for q in ("p2", "p50", "p98", "sat", "mid_rb", "neutral_gm", "skin_deg", "face_luma"):
            v, ww = vals[q], w.get(q)
            if v is None or not ww:
                cells.append(f"{'-':>14s}"); continue
            ok = ww[0] - 1e-9 <= v <= ww[1] + 1e-9
            fails += 0 if ok else 1
            cells.append(f"{v:8.3f} {'ok' if ok else 'OUT':>4s} ")
            if not ok:
                dv = (ww[0] if v < ww[0] else ww[1]) - v
                mid_l = max(0.1, min(0.6, s["luma"]["p50"]))
                hint = {"p2": f"Blacks {dv / cal['blacks_k']:+.0f}", "p50": f"Exposure {cal['exp_gamma'] * math.log2(max(1e-3, (v + dv) / max(v, 1e-3))):+.2f}",
                        "p98": f"Highlights {dv / cal['hl_k']:+.0f}" if dv < 0 else f"Whites {dv / cal['whites_k']:+.0f}",
                        "sat": f"Saturation ×{(v + dv) / max(v, 1e-3):.2f}", "mid_rb": f"Temperature {dv / (cal['temp_k'] * mid_l):+.0f}",
                        "neutral_gm": f"Tint {-dv / (cal['tint_k'] * mid_l):+.0f}", "skin_deg": "Tint " + ("+" if dv < 0 else "−") + " (skin onto the line)",
                        "face_luma": "Shadows +" if dv > 0 else "Exposure −"}[q]
                hints.append(f"{q}: {hint}")
        print(f"{r['name']:20s} " + "".join(cells))
        for h in hints: print(f"{'':22s}↳ {h}")
    print(f"\n{fails} values outside their windows")
    print("cuts, worst first:")
    for c in sorted(ms["cuts"], key=lambda c: -c["score"])[:6]:
        print(f"  {c['at']:6.2f} {c['from']} → {c['to']}  score {c['score']} ({c['worst']})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    m = sp.add_parser("measure"); m.add_argument("video"); m.add_argument("--edl", default="projects/men-sit-alone/analysis/edl_v5.json")
    m.add_argument("-o", default="projects/men-sit-alone/analysis/research/scopes"); m.add_argument("--n", type=int, default=5)
    m.add_argument("--label"); m.add_argument("--no-faces", action="store_true")
    m.add_argument("--skin-person", action="store_true", help="without a face, read skin from the person matte")
    t = sp.add_parser("match"); t.add_argument("raw"); t.add_argument("--graded"); t.add_argument("--hero", default="04_C087")
    t.add_argument("--calib"); t.add_argument("-o", required=True)
    c = sp.add_parser("check"); c.add_argument("measured"); c.add_argument("--targets", default="projects/men-sit-alone/analysis/research/shot_match_targets.json")
    a = ap.parse_args()
    global SKIN_FROM_PERSON
    SKIN_FROM_PERSON = getattr(a, "skin_person", False)
    {"measure": measure, "match": match, "check": check}[a.cmd](a)


if __name__ == "__main__":
    main()
