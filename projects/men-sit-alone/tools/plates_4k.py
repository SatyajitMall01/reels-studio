#!/usr/bin/env python3
"""Reel-local (men-sit-alone): the ungraded V1 plates for the Premiere 4K build, one ProRes file per shot.

Each plate is the shot exactly as the approved preview framed it (scripts/preview_edl.py's own Reader and Framing:
same in-point, same nearest-frame timing, same Scale/Position), drawn straight into a 2160×3840 frame (Premiere 4K
terms: Scale ×2, Position ×2, one bicubic resample from the source), with no grade, no dissolve, no fade:
the grade is Premiere's (Lumetri), the dissolve and the end fade are Premiere's too.
Dissolve handles: a shot after a dissolve starts dissolve//2 frames early, the shot before it runs the other half
late (held on its last frame when the file runs out, as the preview did).

Usage (studio root): .venv/bin/python projects/men-sit-alone/tools/plates_4k.py projects/men-sit-alone/analysis/edl_v5.json \
    -o projects/men-sit-alone/renders/plates_4k [--only 04_C087,05_C050_priest]
Writes <out>/<shot>.mov (ProRes 422 10-bit, BT.709 TV range, 25 fps) and <out>/plates.json (each plate's reel start
frame, handle frames, frame count).
"""
import argparse, json, subprocess, sys, time
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import preview_edl as pe  # noqa: E402

K = 2                                   # 1080 → 2160
pe.W, pe.H = 1080 * K, 1920 * K
W, H = pe.W, pe.H
PRORES = ["-c:v", "prores_ks", "-profile:v", "2", "-vendor", "apl0", "-pix_fmt", "yuv422p10le",
          "-vf", "scale=out_range=tv:out_color_matrix=bt709,format=yuv422p10le,"
                 "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]


def to4k(s):
    s = dict(s)
    for k in ("dissolve", "fade_in", "fade_out", "grade"):
        s.pop(k, None)
    sc = s.get("scale")
    if isinstance(sc, list) or isinstance(s.get("pos", [0])[0], list):
        sys.exit(f"{s['name']}: keyed Scale/Position not handled here (v5 has none)")
    if sc is not None:
        s["scale"] = sc * K
    if "pos" in s:
        s["pos"] = [v * K for v in s["pos"]]
    return s


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("edl"); ap.add_argument("-o", required=True); ap.add_argument("--only")
    a = ap.parse_args()
    edl = json.load(open(a.edl)); fps = edl["fps"]; shots = edl["shots"]
    diss = pe.dissolves(edl)
    span = [(pe.frames(s["start"], fps), pe.frames(s["end"], fps)) for s in shots]
    edl4 = dict(edl); edl4["shots"] = [to4k(s) for s in shots]; edl4["overlays"] = []
    errs, warns, facts = pe.check(edl4)
    for w in warns: print("  !", w)
    if errs: sys.exit("\n".join(errs))
    out = Path(a.o); out.mkdir(parents=True, exist_ok=True)
    only = set(a.only.split(",")) if a.only else None
    meta_p = out / "plates.json"
    meta = json.load(open(meta_p)) if meta_p.exists() else {"fps": fps, "size": [W, H], "plates": {}}
    for i, s in enumerate(edl4["shots"]):
        if only and s["name"] not in only:
            continue
        t_start = time.time()
        pre = diss[i] // 2 if i else 0
        post = diss[i + 1] - diss[i + 1] // 2 if i + 1 < len(shots) else 0
        a0, b0 = span[i]; lo, hi = a0 - pre, b0 + post
        fact = facts[s["name"]]; fr = fact["framing"]; k = pe.prescale(fr)
        pw, ph = max(2, 2 * round(fact["w"] * k / 2)), max(2, 2 * round(fact["h"] * k / 2))
        rate = float(s.get("rate", 1.0))
        t0 = float(s.get("src_in", 0)) + (lo - a0) / fps * rate
        rd = pe.Reader(Path(ROOT / s["clip"]) if not Path(s["clip"]).is_absolute() else Path(s["clip"]), t0, rate, fps, hi - lo, (pw, ph))
        fx, fy = pw / fact["w"], ph / fact["h"]
        dst = out / f"{s['name']}.mov"
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                "-r", str(fps), "-i", "-", *PRORES, str(dst)], stdin=subprocess.PIPE)
        for f in range(lo, hi):
            src = rd.next()
            box = fr.crop(fx, fy, src.shape[1], src.shape[0])
            if box:
                arr = src[box[1]:box[1] + H, box[0]:box[0] + W]
            else:
                arr = np.asarray(Image.fromarray(src).transform((W, H), Image.AFFINE, fr.affine((f - a0) / fps, fx, fy),
                                                              resample=Image.BICUBIC, fillcolor=(0, 0, 0)))
            enc.stdin.write(np.ascontiguousarray(arr, np.uint8).tobytes())
        enc.stdin.close(); enc.wait(); rd.close()
        if enc.returncode:
            sys.exit(f"✗ encoder failed on {s['name']}")
        meta["plates"][s["name"]] = {"file": str(dst.resolve().relative_to(ROOT)), "reel_start_frame": a0, "reel_end_frame": b0,
                                     "head": pre, "tail": post, "frames": hi - lo}
        json.dump(meta, open(meta_p, "w"), indent=1)
        print(f"✓ {s['name']}: {hi - lo} frames (head {pre}, tail {post}) in {time.time() - t_start:.0f} s", flush=True)


if __name__ == "__main__":
    main()
