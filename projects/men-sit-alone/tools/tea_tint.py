#!/usr/bin/env python3
"""Reel-local (men-sit-alone): warm a milky-white drink in a moving glass toward chai, per frame (p5v, the stock opener:
Pexels 37967136 holds a glass of hot milk; the reel needs a glass of tea). Mask = bright, low-saturation pixels (the liquid
and its foam), feathered; multiplied toward a milk-tea colour. Steam and the dark scene are left alone (too dark or too thin).
Usage: .venv/bin/python projects/men-sit-alone/tools/tea_tint.py <in.mp4> -o <out.mp4> [--tea 1.0,0.82,0.6] [--lum 0.42] [--sat 0.22]
"""
import argparse, json, subprocess
import numpy as np
from scipy.ndimage import gaussian_filter, label, binary_fill_holes, binary_dilation

ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("-o", required=True)
ap.add_argument("--tea", default="1.0,0.82,0.6"); ap.add_argument("--lum", type=float, default=0.42); ap.add_argument("--sat", type=float, default=0.22)
ap.add_argument("--track", default="", help="rx,ry: track the glass by its brightest core (luma > 0.7) each frame and tint milk-coloured pixels inside an ellipse of these radii around it (p5v: pixel rules alone mixed up the milk, the blue shirt and the wooden stool)")
ap.add_argument("--blob", action="store_true", help="the liquid = the largest bright blob (luma > --lum, sat < --sat), holes filled: the whole drink, not just its foam")
a = ap.parse_args(); tea = np.array([float(v) for v in a.tea.split(",")], np.float32)
s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", a.inp],
                              capture_output=True, text=True).stdout)["streams"][0]
W, H, fps = s["width"], s["height"], s["r_frame_rate"]
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fps, "-i", "-", "-c:v", "libx264",
                        "-crf", "10", "-pix_fmt", "yuv420p", "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709", a.o], stdin=subprocess.PIPE)
n = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    x = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
    Y = x @ np.array([0.2126, 0.7152, 0.0722], np.float32); mx = x.max(2); sat = (mx - x.min(2)) / np.maximum(mx, 1e-3)
    if a.track:
        rx, ry = (float(v) for v in a.track.split(","))
        core = Y > 0.7; ys, xs = np.nonzero(core)
        if len(ys) > 200:
            cy, cx = np.median(ys), np.median(xs)
            yy, xx = np.mgrid[0:H, 0:W]
            ell = np.clip((1.15 - (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)) / 0.3, 0, 1)
            br = x[..., 2] / np.maximum(x[..., 0], 1e-3)
            milk = np.clip((Y - 0.18) / 0.12, 0, 1) * np.clip((br - 0.66) / 0.06, 0, 1) * np.clip((1.12 - br) / 0.06, 0, 1)
            q = gaussian_filter(ell * milk, 2.0)
        else:
            q = np.zeros((H, W), np.float32)
    elif a.blob:
        m = (Y > a.lum) & (sat < a.sat) & (x[..., 2] >= 0.68 * x[..., 0]); lab, k = label(m)   # creamy milk b/r ≈ 0.8; the orange wooden stool b/r ≈ 0.5
        if k:
            sizes = np.bincount(lab.ravel())[1:]; big = lab == 1 + sizes.argmax()
            ys, xs = np.nonzero(big); y0, y1, x0, x1 = max(ys.min() - 20, 0), ys.max() + 20, max(xs.min() - 20, 0), xs.max() + 20
            box = np.zeros_like(m); box[y0:y1, x0:x1] = True
            m = binary_dilation(binary_fill_holes(m & box), iterations=2)   # every qualifying pixel in the glass's box (its bright flutes too)
        q = gaussian_filter(m.astype(np.float32), 2.5) * np.clip((Y - 0.12) / 0.15, 0, 1)
    else:
        q = np.clip((Y - a.lum) / 0.12, 0, 1) * np.clip((a.sat - sat) / 0.1, 0, 1)
        q = gaussian_filter(q, 2.5)
    q = q[..., None]
    y = x * (1 - q) + x * tea * q
    enc.stdin.write((np.clip(y, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print(f"✓ {a.o} ({n} frames)")
