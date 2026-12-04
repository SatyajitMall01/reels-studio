#!/usr/bin/env python3
"""Reel-local (men-sit-alone): the V5 overlays of the v5 Premiere 4K build, drawn at 2160×3840 (not upscaled).

  title_v5_4k.mov   0.00–3.92 s  "Men and their obsession / with sitting alone", the p5x title (title_v4c.png) redrawn at
                    2× (Baskerville 156 px, soft dark band, drop shadow); alpha fades in 0.2–0.7 s and out 3.42–3.92 s
  fade_v5_4k.mov    29.29–30.09 s  black, alpha rising over the last 20 frames: the p5x end fade (picture × (b−f−0.5)/20)
Both ProRes 4444 + alpha (straight), 25 fps, placed on V5 with Normal blend, above the V3 look (so the type stays clean).

Usage (studio root): .venv/bin/python projects/men-sit-alone/tools/overlays_4k_v5.py
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REEL = Path(__file__).resolve().parents[1]
OUT = REEL / "renders/overlays"
W, H, FPS, K = 2160, 3840, 25, 2


def enc(path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-vendor", "apl0", str(path)],
                            stdin=subprocess.PIPE)


def title_png():
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Baskerville.ttc", 78 * K)
    lines = ["Men and their obsession", "with sitting alone"]; lh = 96 * K; y0 = 300 * K
    yy = np.arange(H, dtype=np.float32); band = np.exp(-((yy - (y0 + lh - 10 * K)) / (135 * K)) ** 2) * 0.6
    img = np.zeros((H, W, 4), np.float32); img[..., 3] = np.repeat(band[:, None], W, 1) * 255
    base = Image.fromarray(img.astype(np.uint8), "RGBA")
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    tx = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(tx)
    for i, l in enumerate(lines):
        w = dt.textlength(l, font=font); x = (W - w) / 2; y = y0 + i * lh
        d.text((x + 2 * K, y + 3 * K), l, font=font, fill=(0, 0, 0, 200)); dt.text((x, y), l, font=font, fill=(250, 247, 240, 255))
    out = Image.alpha_composite(Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(4 * K))), tx)
    out.save(OUT / "title_v5_4k.png")
    return np.asarray(out, np.float32)


def main():
    t = title_png()
    n = round(3.92 * FPS); p = enc(OUT / "title_v5_4k.mov")
    for f in range(n):
        s = f / FPS
        a = min(max((s - 0.2) / 0.5, 0), 1) * min(max((3.92 - s) / 0.5, 0), 1)
        fr = t.copy(); fr[..., 3] *= a
        p.stdin.write(np.clip(fr + 0.5, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(f"✓ title_v5_4k.mov ({n} frames)")
    p = enc(OUT / "fade_v5_4k.mov"); fout = 20
    for j in range(fout):                        # reel frames b−20 … b−1; picture weight (b−f−0.5)/20
        a = 1 - (fout - j - 0.5) / fout
        fr = np.zeros((H, W, 4), np.uint8); fr[..., 3] = int(round(a * 255))
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait(); print(f"✓ fade_v5_4k.mov ({fout} frames)")


if __name__ == "__main__":
    main()
