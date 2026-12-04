#!/usr/bin/env python3
"""Reel-local (men-sit-alone v5c): simulate Instagram's basic encodes on candidate uploads and measure what survives.
Candidates, all from the 4K ProRes master:
  4k      the 4K upload; IG scales it to 1080 itself (bicubic assumed)
  1080    our 1080 upload (lanczos)
  1080s1  1080 + light unsharp (luma 5x5, 0.35)
  1080s2  1080 + medium unsharp (luma 5x5, 0.6)
Served tiers (measured on our past reels, instagram-served-check.md):
  vp9_1080  vp9-basic 1080p at 3.0 Mb/s (Goddess, Pujo)
  h264_720  dash_baseline 720p at 1.39 Mb/s (Kolkata)
Metric: the served-check maths (mean |dx|+|dy| luma, 8x8 block ratio) at fixed times, against the master at that size.
Usage (studio root): .venv/bin/python projects/men-sit-alone/tools/ig_sim.py <master_4k.mov> -o <dir>
"""
import argparse, json, subprocess
from pathlib import Path
import numpy as np

CAND = {"4k": "scale=1080:1920:flags=bicubic", "1080": "scale=1080:1920:flags=lanczos",
        "1080s1": "scale=1080:1920:flags=lanczos,unsharp=5:5:0.35:5:5:0", "1080s2": "scale=1080:1920:flags=lanczos,unsharp=5:5:0.6:5:5:0"}
TIERS = {"vp9_1080": (1080, 1920, ["-c:v", "libvpx-vp9", "-b:v", "3M", "-maxrate", "3.5M", "-bufsize", "6M", "-deadline", "good", "-cpu-used", "5", "-row-mt", "1"], "webm"),
         "h264_720": (720, 1280, ["-c:v", "libx264", "-profile:v", "baseline", "-preset", "veryfast", "-b:v", "1.39M", "-maxrate", "1.6M", "-bufsize", "2.8M"], "mp4")}
TIMES = [3, 8, 13, 18, 22.6, 27]

def run(cmd): subprocess.run(cmd, check=True, capture_output=True)

def grab(path, t, W, H, pre=""):
    vf = (pre + "," if pre else "") + f"scale={W}:{H}:flags=bicubic:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24"
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(path), "-frames:v", "1", "-vf", vf, "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)

def detail(a):
    L = 0.2126*a[..., 0] + 0.7152*a[..., 1] + 0.0722*a[..., 2]; W = L.shape[1]
    dx = np.abs(np.diff(L, axis=1))[1:, :]; dy = np.abs(np.diff(L, axis=0))[:, 1:]; cols = np.arange(1, W)
    return float(L.mean()), float((dx + dy).mean()), float(dx[:, cols % 8 == 0].mean() / dx[:, cols % 8 != 0].mean())

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("master"); ap.add_argument("-o", required=True); a = ap.parse_args()
    out = Path(a.o); out.mkdir(parents=True, exist_ok=True); res = {}
    for c, vf in CAND.items():
        up = out / f"up_{c}.mov"
        if not up.exists(): run(["ffmpeg", "-y", "-v", "error", "-i", a.master, "-vf", vf + ",format=yuv422p10le", "-c:v", "prores_ks", "-profile:v", "2", "-an", str(up)])
        for tn, (W, H, args, ext) in TIERS.items():
            sv = out / f"ig_{c}_{tn}.{ext}"
            if not sv.exists(): run(["ffmpeg", "-y", "-v", "error", "-i", str(up), "-vf", f"scale={W}:{H}:flags=bicubic,format=yuv420p", *args, "-an", str(sv)])
            rows = []
            for t in TIMES:
                lm, dm, bm = detail(grab(a.master, t, W, H)); ls, ds, bs = detail(grab(sv, t, W, H))
                rows.append(dict(t=t, luma_m=round(lm, 1), luma_s=round(ls, 1), kept=round(ds/dm, 3), block=round(bs, 3)))
            res[f"{c}/{tn}"] = dict(kept=round(float(np.mean([r["kept"] for r in rows])), 3), block=round(float(np.mean([r["block"] for r in rows])), 3), rows=rows)
            print(f"{c:7s} {tn:9s} kept {res[f'{c}/{tn}']['kept']:.3f}  block {res[f'{c}/{tn}']['block']:.3f}", flush=True)
    (out / "ig_sim.json").write_text(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
