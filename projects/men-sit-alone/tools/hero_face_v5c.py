#!/usr/bin/env python3
"""Reel-local (men-sit-alone v5c): measure the hero's face on Premiere trial stills (4K PNG -> 1080) with the
reviewer's skin metric (vectorscope angle atan2(Cr,Cb), HSV hue/sat, Rec.709 L, r/g), against the export frame.
Usage: .venv/bin/python projects/men-sit-alone/tools/hero_face_v5c.py <still.png ...> [--export renders/exports/men-sit-alone_v5b_mix.mp4 --t 22.6]
"""
import argparse, colorsys, subprocess
import numpy as np
from PIL import Image
BOXES = {"cheek": (830, 915, 530, 600), "face": (840, 920, 500, 590)}

def skin(a):
    m = a.reshape(-1, 3).mean(0) / 255; r, g, b = m; Y = 0.2126*r + 0.7152*g + 0.0722*b
    Cb = (b - Y) / 1.8556; Cr = (r - Y) / 1.5748; h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return dict(vec=round(float(np.degrees(np.arctan2(Cr, Cb))), 1), hue=round(h*360, 1), sat=round(s, 3), L=round(float(Y), 3), rg=round(float(r/g), 2))

def still(p):
    return np.asarray(Image.open(p).convert("RGB").resize((1080, 1920), Image.LANCZOS))

def frame(path, t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-vf",
                        "scale=1080:1920:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(1920, 1080, 3)

def report(name, a):
    print(f"{name:34s} " + "  ".join(f"{k} {skin(a[y0:y1, x0:x1])}" for k, (y0, y1, x0, x1) in BOXES.items()))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("stills", nargs="+"); ap.add_argument("--export"); ap.add_argument("--t", type=float, default=22.6)
    a = ap.parse_args()
    if a.export: report(f"export@{a.t}", frame(a.export, a.t))
    for p in a.stills: report(p.split("/")[-1], still(p))
