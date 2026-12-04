#!/usr/bin/env python3
"""Reel-local (men-sit-alone): restrained clarity (luma detail) so the real shots sit nearer the old man's crispness
(director, p5s: "the final shot is the most crisp shot, and the rest of the footage is not matching it … do not overdo it").

detail = Y − gauss(Y, sigma); out = RGB + amount · detail · mask, where the mask leaves out
  - bright near-white low-saturation areas (the pinstriped shirt on C087: sharpening it brings back the moiré, p5e),
  - near-black (noise lives there), and
  - flat areas (|detail| below a noise floor is not boosted, so grain isn't sharpened).
Measured on the person with tools/scopes-style hf p90 (|Y − gauss(Y, 1.2)|); target: within ~70 % of the old man's 0.023.

Usage: .venv/bin/python projects/men-sit-alone/tools/clarity.py <in.mp4> -o <out.mp4> --amount 0.8 [--sigma 1.2] [--floor 0.006]
"""
import argparse, json, subprocess
import numpy as np
from scipy.ndimage import gaussian_filter

def probe(p):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                                   "-of", "json", p], capture_output=True, text=True).stdout)["streams"][0]
    return s["width"], s["height"], s["r_frame_rate"]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("-o", required=True)
    ap.add_argument("--amount", type=float, default=0.8); ap.add_argument("--sigma", type=float, default=1.2)
    ap.add_argument("--floor", type=float, default=0.006, help="detail below this (noise) is not boosted")
    ap.add_argument("--white", default="0.62,0.14", help="luma,sat: leave out brighter-and-greyer pixels (the white shirt)")
    a = ap.parse_args(); W, H, fps = probe(a.inp); wl, ws = map(float, a.white.split(","))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fps, "-i", "-",
                            "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", "-x264-params",
                            "colorprim=bt709:transfer=bt709:colormatrix=bt709", a.o], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        x = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
        Y = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        d = Y - gaussian_filter(Y, a.sigma)
        sat = (x.max(2) - x.min(2)) / np.maximum(x.max(2), 1e-3)
        m = 1 - np.clip((Y - wl) / 0.08, 0, 1) * np.clip((ws - sat) / 0.06, 0, 1)      # not the white shirt
        m *= np.clip((Y - 0.04) / 0.06, 0, 1)                                           # not near-black
        m = gaussian_filter(m, 2)
        dd = np.sign(d) * np.maximum(np.abs(d) - a.floor, 0)                            # coring: noise isn't boosted
        y = np.clip(x + (a.amount * dd * m)[..., None], 0, 1)
        enc.stdin.write((y * 255 + 0.5).astype(np.uint8).tobytes()); n += 1
    enc.stdin.close(); enc.wait(); print(f"✓ {a.o} ({n} frames)")

if __name__ == "__main__":
    main()
