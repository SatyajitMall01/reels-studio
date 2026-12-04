#!/usr/bin/env python3
"""Depth-blur consistency: would one lens at one focus explain this blur? (v0.14.1, CR-20261130)

A blur added in post from a depth map (tools like depth_lens.py, or any AI "portrait" pass) can leave a thing sharp
while the ground it stands on is blurred. A real lens can't do that: things at the same distance are equally soft.
The Men Sit Alone bench shot went out with a sharp tree on a blurred lawn, and the review gate passed it.

This compares the blurred clip with its unblurred source, frame by frame (the source frame is found by best match):
  kept sharpness   fine-detail level (RMS) of the blurred frame / the source frame, per 24 px block.
                   1.0 = untouched, 0.1 = heavily blurred. Flat blocks (sky, walls) have no detail and are skipped.
  ground           the median kept sharpness of each block row: what the lens does to the scene at that height.
  regions          connected blocks that keep more than --ratio x their row's ground, in two bands: in focus
                   (>= 85 % of the focus level) and part blurred.
  base test        each region is compared with the ground directly under its lowest row (an upright thing is as
                   far away as the ground it stands on). More than --ratio x that ground = the defect.
Verdicts: FAIL (a region over the ratio), REVIEW (over the ratio but touching the top or a side of the frame: it may
be a near thing hanging into shot, so the reviewer decides from the crops), PASS.
Known limits (the reviewer still looks at the map and the crops):
  - it finds things kept too SHARP only. A thing wrongly BLURRED on the subject's own plane (a signboard blurred
    above the sharp stall it hangs on) isn't measured: that's the reviewer's "same distance, same softness" check;
  - a wrongly sharp thing that touches the in-focus subject in the picture merges with it and is missed;
  - a region resting on another kept thing is judged with that thing; one with no textured ground under it is
    judged against its row;
  - a subject whose feet are hidden behind a nearer, rightly blurred thing may fail falsely (untested);
  - a source that isn't the blur's direct input, or sharpening after the blur, reads above 1.0: the output says so.

Usage:
  ./.venv/bin/python scripts/depth_consistency.py <blurred.mp4> --source <unblurred.mp4> -o <out.json>
      [--span T0 T1] [--source-span T0 T1] [--frames 3] [--ratio 2.0]
Writes <out>.json, <out>_map.jpg (frame beside its kept-sharpness map, regions boxed) and <out>_crops.jpg
(100 % crops at each flagged region's base). Exit 0 PASS or REVIEW, 1 FAIL, 2 couldn't run.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

B = 24            # block size, px at full resolution
SW, SH = 90, 160  # matching size
EIGHT = np.ones((3, 3), bool)


def probe(p: Path) -> tuple[int, int, float, float]:
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(p)],
                       capture_output=True, text=True)
    j = json.loads(o.stdout)
    s = j["streams"][0]
    a, b = s["r_frame_rate"].split("/")
    return int(s["width"]), int(s["height"]), float(a) / float(b), float(j["format"]["duration"])


def frame(p: Path, t: float, w: int, h: int, fmt: str = "gray") -> np.ndarray:
    ch = 1 if fmt == "gray" else 3
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t, 0):.4f}", "-i", str(p), "-frames:v", "1",
                          "-vf", f"scale={w}:{h}:flags=area", "-pix_fmt", fmt, "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    if len(raw) < w * h * ch:
        raise RuntimeError(f"no frame at {t:.2f} s in {p.name}")
    a = np.frombuffer(raw[:w * h * ch], np.uint8)
    return a.reshape(h, w) if ch == 1 else a.reshape(h, w, 3)


def small_all(p: Path, span: tuple[float, float] | None) -> np.ndarray:
    cut = ["-ss", f"{span[0]:.4f}", "-t", f"{span[1] - span[0]:.4f}"] if span else []
    raw = subprocess.run(["ffmpeg", "-v", "error", *cut, "-i", str(p), "-vf", f"scale={SW}:{SH}:flags=area",
                          "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    n = len(raw) // (SW * SH)
    return np.frombuffer(raw[:n * SW * SH], np.uint8).reshape(n, SH, SW).astype(np.float32)


def energy(g: np.ndarray) -> np.ndarray:
    g = g.astype(np.float32)
    hf = g - ndi.gaussian_filter(g, 1.5)
    r, c = g.shape[0] // B, g.shape[1] // B
    return (hf * hf)[:r * B, :c * B].reshape(r, B, c, B).mean(axis=(1, 3))


def analyse(eb: np.ndarray, es: np.ndarray, ratio: float) -> dict:
    valid = es > 1.0
    k = np.where(valid, np.clip(np.sqrt(eb / np.maximum(es, 1e-6)), 0, 1.5), np.nan)  # amplitude, not energy
    rows, cols = k.shape
    if valid.sum() < 50:
        return {"verdict": "REVIEW", "note": "too little texture to judge", "regions": [], "k": k}
    p95 = float(np.nanpercentile(k, 95))
    focus_level = min(p95, 1.0)  # a sharpened clip reads above 1: untouched is still 1
    ground = np.full(rows, np.nan)
    for r in range(rows):
        v = k[r][valid[r]]
        if v.size >= max(4, cols // 8):
            ground[r] = np.median(v)
    idx = np.where(~np.isnan(ground))[0]
    ground = np.interp(np.arange(rows), idx, ground[idx])
    out = {"focus_level": round(focus_level, 3), "sharpest": round(p95, 3),
           "median_kept": round(float(np.nanmedian(k)), 3), "regions": [], "k": k}
    if p95 > 1.15:
        out["note"] = ("the blurred clip is sharper than the source in places: sharpening came after the blur, "
                       "or this isn't its direct source")
    if out["median_kept"] > 0.9:
        out.update(verdict="PASS", note="no blur found: the two clips are equally sharp")
        return out
    elev = valid & (np.nan_to_num(k) > np.maximum(ratio * ground[:, None], 0.25 * focus_level))
    focus = elev & (np.nan_to_num(k) >= 0.85 * focus_level)
    mid = elev & ~focus & ~ndi.binary_dilation(focus, EIGHT)
    for band, mask in (("in focus", focus), ("part blurred", mid)):
        lab, n = ndi.label(mask, EIGHT)
        for i in range(1, n + 1):
            m = lab == i
            if m.sum() < 8:
                continue
            rr, cc = np.where(m)
            base = int(rr.max())
            if base >= rows - 1:
                continue  # runs off the bottom of the frame: its base isn't in shot
            bc = cc[rr >= base - 1]
            c0, c1 = max(0, int(bc.min()) - 1), min(cols, int(bc.max()) + 2)
            r1 = min(rows, base + 3)
            under = valid[base + 1:r1, c0:c1]
            g = under & ~elev[base + 1:r1, c0:c1]
            if g.sum() >= 2:
                ref, ref_from = float(np.median(k[base + 1:r1, c0:c1][g])), "ground under its base"
            elif under.sum() >= 2:
                continue  # it rests on another kept thing, not on the ground: judged with that thing
            else:
                rg = valid[base + 1] & ~elev[base + 1]
                if rg.sum() < 4:
                    continue  # nothing textured to compare with
                ref, ref_from = float(np.median(k[base + 1][rg])), "its base row"
            kept = float(np.median(k[m]))
            x = kept / max(ref, 0.05)
            edge = bool(rr.min() == 0 or cc.min() == 0 or cc.max() == cols - 1)
            verdict = "PASS" if x <= ratio else ("REVIEW" if edge else "FAIL")
            out["regions"].append({
                "band": band, "blocks": int(m.sum()), "kept": round(kept, 2), "ground": round(ref, 2),
                "ratio": round(x, 1), "ground_from": ref_from, "touches_edge": edge, "verdict": verdict,
                "box": [int(cc.min()) * B, int(rr.min()) * B, (int(cc.max()) + 1) * B, (base + 1) * B],
                "base_xy": [int((bc.min() + bc.max() + 1) * B / 2), (base + 1) * B]})
    vs = [r["verdict"] for r in out["regions"]]
    out["verdict"] = "FAIL" if "FAIL" in vs else "REVIEW" if "REVIEW" in vs else "PASS"
    return out


def pictures(blur: Path, t: float, w: int, h: int, res: dict, stem: Path) -> list[str]:
    rgb = frame(blur, t, w, h, "rgb24")
    k = np.nan_to_num(res["k"], nan=-1.0)
    heat = np.clip(k, 0, 1) * 255
    heat_rgb = np.stack([heat, heat, heat], -1).astype(np.uint8)
    heat_rgb[k < 0] = (20, 30, 70)  # no texture: not judged
    hm = Image.fromarray(heat_rgb).resize((w, k.shape[0] * B), Image.NEAREST)
    sheet = Image.new("RGB", (w * 2 + 12, h), (0, 0, 0))
    sheet.paste(Image.fromarray(rgb), (0, 0))
    sheet.paste(hm, (w + 12, 0))
    d = ImageDraw.Draw(sheet)
    crops = []
    for r in res["regions"]:
        if r["verdict"] == "PASS":
            continue
        col = (255, 40, 40) if r["verdict"] == "FAIL" else (255, 210, 0)
        for dx in (0, w + 12):
            x0, y0, x1, y1 = r["box"]
            d.rectangle([x0 + dx, y0, x1 + dx, y1], outline=col, width=5)
        if len(crops) < 4:
            cx, cy = r["base_xy"]
            x0, y0 = min(max(cx - 270, 0), w - 540), min(max(cy - 330, 0), h - 540)
            crops.append(Image.fromarray(rgb[y0:y0 + 540, x0:x0 + 540]))
    sheet = sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS)
    sheet.save(f"{stem}_map.jpg", quality=88)
    made = [f"{stem}_map.jpg"]
    if crops:
        row = Image.new("RGB", (540 * len(crops) + 8 * (len(crops) - 1), 540), (0, 0, 0))
        for i, c in enumerate(crops):
            row.paste(c, (i * 548, 0))
        row.save(f"{stem}_crops.jpg", quality=92)
        made.append(f"{stem}_crops.jpg")
    return made


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("blurred", type=Path)
    ap.add_argument("--source", type=Path, required=True, help="the same shot before the blur")
    ap.add_argument("-o", "--out", type=Path, required=True)
    ap.add_argument("--span", type=float, nargs=2, metavar=("T0", "T1"), help="seconds of the blurred clip the reel uses")
    ap.add_argument("--source-span", type=float, nargs=2, metavar=("T0", "T1"), help="where to look in a long source")
    ap.add_argument("--frames", type=int, default=3)
    ap.add_argument("--ratio", type=float, default=2.0)
    a = ap.parse_args()
    try:
        w, h, _, dur = probe(a.blurred)
        sw, sh, sfps, sdur = probe(a.source)
        if (w, h) != (sw, sh):
            raise RuntimeError(f"sizes differ: {w}x{h} blurred, {sw}x{sh} source (give the source at the blurred clip's framing)")
        if not a.source_span and sdur * sfps > 3000:
            raise RuntimeError("source is long: give --source-span")
        small = small_all(a.source, tuple(a.source_span) if a.source_span else None)
        if not len(small):
            raise RuntimeError("no frames read from the source")
        s0 = a.source_span[0] if a.source_span else 0.0
        t0, t1 = a.span if a.span else (0.0, dur)
        t1 = min(t1, dur - 0.04)
        times = [t0 + (t1 - t0) * (i + 1) / (a.frames + 1) for i in range(a.frames)]
        results = []
        for t in times:
            lo = frame(a.blurred, t, SW, SH).astype(np.float32)
            mae = np.abs(small - lo).mean(axis=(1, 2))
            j = int(mae.argmin())
            if mae[j] > 8:
                raise RuntimeError(f"no source frame matches the blurred clip at {t:.2f} s (best difference {mae[j]:.1f}/255)")
            ts = s0 + j / sfps
            res = analyse(energy(frame(a.blurred, t, w, h)), energy(frame(a.source, ts, w, h)), a.ratio)
            res.update(t=round(t, 3), source_t=round(ts, 3), match=round(float(mae[j]), 2))
            results.append(res)
    except (RuntimeError, OSError, KeyError, ValueError) as e:
        print(f"depth_consistency: couldn't run: {e}")
        return 2
    order = {"FAIL": 0, "REVIEW": 1, "PASS": 2}
    worst = min(results, key=lambda r: (order[r["verdict"]], -max([x["ratio"] for x in r["regions"]] or [0])))
    stem = a.out.with_suffix("")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    files = pictures(a.blurred, worst["t"], w, h, worst, stem)
    for r in results:
        r.pop("k")
    verdict = worst["verdict"]
    a.out.write_text(json.dumps({"verdict": verdict, "ratio_limit": a.ratio, "blurred": str(a.blurred),
                                 "source": str(a.source), "files": files, "frames": results}, indent=1))
    bad = [x for x in worst["regions"] if x["verdict"] != "PASS"]
    detail = "; ".join(f"{x['band']} region keeps {x['kept']} on ground {x['ground']} ({x['ratio']}x) at {x['box']}"
                       for x in sorted(bad, key=lambda x: -x["ratio"])[:3])
    print(f"depth_consistency: {verdict} at {worst['t']} s, focus level {worst.get('focus_level')}, "
          f"{len(bad)} region(s) over {a.ratio}x" + (f": {detail}" if detail else "") + (f" ({worst['note']})" if worst.get("note") else ""))
    return 1 if verdict == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
