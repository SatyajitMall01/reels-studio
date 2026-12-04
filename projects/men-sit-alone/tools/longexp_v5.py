#!/usr/bin/env python3
"""Reel-local (men-sit-alone): the hero long exposure, stacked the way a photographer does it.

Everywhere: the mean of the last 12 frames (a 0.5 s exposure at 24 fps), so the crowd streaks.
Over the seated man and the dog: mostly one still plate, the median of frames --plate (2.0–5.0 s), where passers drop
out because none covers a pixel for half that time; he "does not move", and a quarter of the streaking mean stays on
top, so the crowd still ghosts across him.

Input: the Kling 3.0 pro clip made from the C097 frame (renders/gen/hf/HERO_C097_traffic_kling.mp4, 1080×1920, 24 fps).
Output: renders/samples/longexp_traffic_v6.mp4, same frame count and timing (24 fps), so EDL src times carry over.
Usage: .venv/bin/python projects/men-sit-alone/tools/longexp_v5.py [--keep 0.75] [--plate 48:121]
"""
import argparse, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

REEL = Path(__file__).resolve().parents[1]
W, H = 1080, 1920
SRC = REEL / "renders/gen/hf/HERO_C097_traffic_kling.mp4"
OUT = REEL / "renders/samples/longexp_traffic_v6.mp4"
BX0, BX1, BY0, BY1 = 120, 1000, 560, 1640          # median box (covers the mask)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--keep", type=float, default=0.75); ap.add_argument("--from", dest="f0", type=int, default=0)
    ap.add_argument("--plate", default="48:121", help="frames whose median is the still plate of the man (a:b)")
    a = ap.parse_args()
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(SRC), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); n = len(F)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    m = np.clip(1.25 - (((xx - 520) / 330) ** 2 + ((yy - 1100) / 470) ** 2), 0, 1) ** 1.2   # man + dog, feathered
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(20)), np.float32)[..., None] / 255 * a.keep
    p0, p1 = map(int, a.plate.split(":")); box = F[p0:p1, BY0:BY1, BX0:BX1]
    plate = np.concatenate([np.median(box[:, r:r + 60], axis=0) for r in range(0, BY1 - BY0, 60)]).astype(np.float32)
    csum = np.cumsum(np.concatenate([np.zeros((1, H, W, 3), np.float64), F.astype(np.float64)]), axis=0)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                            "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-x264-params",
                            "colorprim=bt709:transfer=bt709:colormatrix=bt709", str(OUT)], stdin=subprocess.PIPE)
    for i in range(n):
        lo = max(0, i - 11); mean = (csum[i + 1] - csum[lo]) / (i + 1 - lo)
        out = mean.astype(np.float32)
        mm = m[BY0:BY1, BX0:BX1]
        out[BY0:BY1, BX0:BX1] = out[BY0:BY1, BX0:BX1] * (1 - mm) + plate * mm
        enc.stdin.write(np.clip(out + 0.5, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait(); print(f"✓ {OUT} ({n} frames)")


if __name__ == "__main__":
    main()
