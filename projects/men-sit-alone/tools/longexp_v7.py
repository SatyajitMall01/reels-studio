#!/usr/bin/env python3
"""Reel-local (men-sit-alone): the hero long exposure, v7 (p4b review major #2: "banded smoke", "veils the man").

1. plate:  the median of all 121 Kling frames, full frame: the street and the seated man with the passers removed.
2. streak: the mean of the last 24 frames (--window) of a 96 fps motion-interpolated copy (a 0.25 s exposure with 4× the
           sub-frames, so a passer is a smooth translucent smear instead of 12 stepped copies).
3. out = plate · (1 − a) + streak · a, with a = --opacity (0.65) on the street, feathered to 0 over the man, his sandals and the dog:
         he is the clean plate, still and sharp, with no ghost across his face; the crowd stays readable behind.

Input:  renders/gen/hf/HERO_C097_traffic_kling.mp4 (24 fps) and its 96 fps copy (ffmpeg minterpolate mci, made first).
Output: renders/samples/longexp_traffic_v7.mp4, 24 fps, same timing as the Kling clip (EDL src times carry over).
Usage:  .venv/bin/python projects/men-sit-alone/tools/longexp_v7.py [--opacity 0.65] [--window 24] [--src clip --i96 clip_96 -o out]
"""
import argparse, subprocess
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

REEL = Path(__file__).resolve().parents[1]
W, H = 1080, 1920
SRC = REEL / "renders/gen/hf/HERO_C097_traffic_kling.mp4"
I96 = REEL / "renders/gen/hf/HERO_C097_traffic_kling_96.mp4"
OUT = REEL / "renders/samples/longexp_traffic_v7.mp4"


def reader(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--opacity", type=float, default=0.65); ap.add_argument("--window", type=int, default=24)
    ap.add_argument("--matte", help="the man's alpha (a still cutout on black): no streaks over him")
    ap.add_argument("--src", default=str(SRC)); ap.add_argument("--i96", default=str(I96)); ap.add_argument("-o", default=str(OUT))
    a = ap.parse_args(); src, i96, out_path = Path(a.src), Path(a.i96), Path(a.o)
    F = np.stack(list(reader(src))); n = len(F)
    plate = np.concatenate([np.median(F[:, r:r + 120], axis=0) for r in range(0, H, 120)]).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    man = np.clip(1.25 - (((xx - 520) / 330) ** 2 + ((yy - 1100) / 470) ** 2), 0, 1) ** 1.2
    feet = np.clip(1.25 - (((xx - 720) / 320) ** 2 + ((yy - 1370) / 180) ** 2), 0, 1) ** 1.2   # sandals + dog (p4c review)
    man = np.maximum(man, feet)
    man = np.asarray(Image.fromarray((man * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(30)), np.float32) / 255
    if a.matte:                                              # the man's own outline, dilated and feathered
        mt = Image.open(a.matte).convert("L").resize((W, H))
        mt = (np.asarray(mt, np.float32) > 3).astype(np.uint8) * 255
        man = np.asarray(Image.fromarray(mt).filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(10)), np.float32) / 255
    alpha = (a.opacity * (1 - np.clip(man * 1.6, 0, 1)))[..., None]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                            "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-x264-params",
                            "colorprim=bt709:transfer=bt709:colormatrix=bt709", str(out_path)], stdin=subprocess.PIPE)
    buf, acc, k, written = deque(), np.zeros((H, W, 3), np.float64), 0, 0
    for fr in reader(i96):
        buf.append(fr); acc += fr
        if len(buf) > a.window: acc -= buf.popleft()
        if k % 4 == 0 and written < n:
            streak = (acc / len(buf)).astype(np.float32)
            out = plate * (1 - alpha) + streak * alpha
            enc.stdin.write(np.clip(out + 0.5, 0, 255).astype(np.uint8).tobytes()); written += 1
        k += 1
    last = out
    while written < n:                                       # the interpolated copy ends a few frames early: hold
        enc.stdin.write(np.clip(last + 0.5, 0, 255).astype(np.uint8).tobytes()); written += 1
    enc.stdin.close(); enc.wait(); print(f"✓ {out_path} ({written} frames, plate from {n})")


if __name__ == "__main__":
    main()
