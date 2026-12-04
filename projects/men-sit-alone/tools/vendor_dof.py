#!/usr/bin/env python3
"""Reel-local (men-sit-alone): physically scaled depth of field on the real vendor shot (Round 5).

Director: "the background looks unnatural … depth is gradual". The AI re-shoot gave his toys (0.3–0.6 m behind
him) a 40 px wash, the blur of something 10 m away. Thin-lens blur (analysis/research/depth_of_field_notes.md) at
85 mm f/1.4 from 4.2 m puts them at about 4–7 px, the wall and banner (+1–1.5 m) at about 10–15 px, and the clothes
stacked in front (−0.4 m) at about 4 px.

Matte: Higgsfield video background remover (a cutout on black) → alpha, plus the steel tin (at his distance; the
remover drops it), feathered. Blur: Gaussian sigma ≈ disc / 2.5, graded with height (the rack behind him, then
the wall and banner further back at the top), and a lighter blur on the foreground stack.

Usage: .venv/bin/python projects/men-sit-alone/tools/vendor_dof.py <framed.mp4> <cutout.mp4> -o <out.mp4>
"""
import argparse, subprocess
import numpy as np
from PIL import Image, ImageFilter

W, H = 1080, 1920
TIN = (720, 1430, 210, 110)          # cx, cy, rx, ry of the tin and hands (output px)


def frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("framed"); ap.add_argument("cutout"); ap.add_argument("-o", required=True)
    ap.add_argument("--near", type=float, default=2.4); ap.add_argument("--far", type=float, default=4.5); ap.add_argument("--front", type=float, default=1.6)
    a = ap.parse_args()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    tin = np.clip(1.4 - (((xx - TIN[0]) / TIN[2]) ** 2 + ((yy - TIN[1]) / TIN[3]) ** 2), 0, 1)
    far_w = np.clip((900 - yy) / 900, 0, 1)[..., None]                 # higher in frame = further back (wall, banner)
    front = ((yy > 1330) & (xx < 380)).astype(np.float32)               # the clothes stacked in front, lower left
    front = np.asarray(Image.fromarray((front * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(25)), np.float32)[..., None] / 255
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "25", "-i", "-",
                            "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", "-x264-params",
                            "colorprim=bt709:transfer=bt709:colormatrix=bt709", a.o], stdin=subprocess.PIPE)
    n = 0
    for f, c in zip(frames(a.framed), frames(a.cutout)):
        lum = c.astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        al = np.clip((lum - 4) / 10, 0, 1); al = np.maximum(al, tin)
        al = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255
        im = Image.fromarray(f); x = f.astype(np.float32)
        bn = np.asarray(im.filter(ImageFilter.GaussianBlur(a.near)), np.float32); bf = np.asarray(im.filter(ImageFilter.GaussianBlur(a.far)), np.float32)
        bfr = np.asarray(im.filter(ImageFilter.GaussianBlur(a.front)), np.float32)
        bg = bn * (1 - far_w) + bf * far_w
        bg = bg * (1 - front) + bfr * front
        out = x * al + bg * (1 - al)
        enc.stdin.write(np.clip(out + 0.5, 0, 255).astype(np.uint8).tobytes()); n += 1
    enc.stdin.close(); enc.wait(); print(f"✓ {a.o} ({n} frames)")


if __name__ == "__main__":
    main()
