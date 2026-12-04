#!/usr/bin/env python3
"""Reel-local (men-sit-alone): anti-alias a fine pinstriped shirt that moirés after a 4K → 60 % scale (p5f review:
C087's shirt shimmered as he breathed, frame-to-frame high-frequency residual 3.4× the reel's other shots; the
director's "flickering"). Only the shirt is softened: bright, low-saturation pixels inside the person matte, a soft
mask, a small Gaussian; face, hair, hands and wall keep full detail.

Usage: .venv/bin/python projects/men-sit-alone/tools/shirt_aa.py <framed.mp4> <matte.mp4> -o <out.mp4> [--sigma 1.0]
"""
import argparse, subprocess
import numpy as np
from PIL import Image, ImageFilter

W, H = 1080, 1920


def reader(p):
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = q.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("matte"); ap.add_argument("-o", required=True)
    ap.add_argument("--sigma", type=float, default=1.0)
    ap.add_argument("--uniform", action="store_true", help="p5k: one solid shirt region (closed, holes filled), so the whole "
                    "shirt is softened evenly; p5h's brightness-keyed mask left crisp and soft patches (director: 'error in clarity')")
    a = ap.parse_args()
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "25", "-i", "-",
                            "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", "-x264-params",
                            "colorprim=bt709:transfer=bt709:colormatrix=bt709", a.o], stdin=subprocess.PIPE)
    n = 0
    for f, c in zip(reader(a.inp), reader(a.matte)):
        x = f.astype(np.float32) / 255
        al = np.clip((c.astype(np.float32).mean(2) - 3) / 5, 0, 1)
        lum = x @ np.array([0.2126, 0.7152, 0.0722], np.float32); mx, mn = x.max(2), x.min(2); sat = (mx - mn) / np.maximum(mx, 1e-3)
        t = np.clip((lum - 0.42) / 0.12, 0, 1) * np.clip((0.22 - sat) / 0.08, 0, 1) * al
        if a.uniform:
            from scipy import ndimage as nd
            yy, xx = np.mgrid[0:H, 0:W]
            extra = (nd.binary_dilation(al > 0.15, iterations=30) | ((yy > 1650) & (xx > 250)) | ((xx < 220) & (yy > 940) & (yy < 1300))) & (lum > 0.45)
            b = (lum > 0.28) & (sat < 0.25) & ((al > 0.15) | extra)          # C087: + the hem below the remapped matte, the left cuff, his back edge
            b = nd.binary_closing(b, structure=np.ones((21, 21))); b = nd.binary_fill_holes(b)
            r_, g_, bb_ = x[..., 0], x[..., 1], x[..., 2]; dd_ = np.maximum(mx - mn, 1e-6)
            hue = np.where(mx == r_, ((g_ - bb_) / dd_) % 6, np.where(mx == g_, (bb_ - r_) / dd_ + 2, (r_ - g_) / dd_ + 4)) * 60
            skin_dark = ((hue < 45) & (sat > 0.30)) | (lum < 0.12)               # hands, face, phone, hair: never softened (the cream shirt's warm folds sit under sat 0.3)
            b &= ~nd.binary_dilation(skin_dark, iterations=4)
            b &= ~((xx < 330) & (yy < 800))                                   # C087: the phone and his hands
            b &= ~((xx < 420) & (yy < 990) & (al < 0.5))                       # the wall between his arms
            b &= ~((xx > 940) & (al < 0.3) & (lum < 0.6))                      # the pavement along his back
            lab, k = nd.label(b)
            if k: sz = nd.sum(b, lab, range(1, k + 1)); b = lab == (1 + int(np.argmax(sz)))
            b = nd.binary_erosion(b, iterations=3); t = b.astype(np.float32)
        m = np.asarray(Image.fromarray((t * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4 if not a.uniform else 6)), np.float32)[..., None] / 255
        b = np.asarray(Image.fromarray(f).filter(ImageFilter.GaussianBlur(a.sigma)), np.float32) / 255
        y = x * (1 - m) + b * m
        enc.stdin.write(np.clip(y * 255 + 0.5, 0, 255).astype(np.uint8).tobytes()); n += 1
    enc.stdin.close(); enc.wait(); print(f"✓ {a.o} ({n} frames)")


if __name__ == "__main__":
    main()
