#!/usr/bin/env python3
"""Reel-local (men-sit-alone): stills sheet for the three grading decisions in analysis/research/premiere_grading_method.md §7.
Approximations on the graded preview's frames (saturation, warmth, exposure in linear light, Hue-vs-Sat on orange), to show
the DIRECTION of each proposal; the real values are set in Premiere's Lumetri and measured with tools/scopes.py.
Usage: .venv/bin/python projects/men-sit-alone/tools/grade_decision_sheet.py <preview.mp4> -o <sheet.jpg>
"""
import argparse, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont

def frame(v, t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", v, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(1920, 1080, 3).astype(np.float32) / 255
lin = lambda x: np.clip(x, 0, 1) ** 2.2
srgb = lambda x: np.clip(x, 0, 1) ** (1 / 2.2)
Y = lambda x: x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
def sat(x, s): y = Y(x)[..., None]; return np.clip(y + s * (x - y), 0, 1)
def warm(x, k): return np.clip(x * np.array([1 - k, 1, 1 + k], np.float32), 0, 1)
def stops(x, st): return srgb(lin(x) * 2 ** st)
def orange(x, s):
    mx, mn = x.max(2), x.min(2); c = mx - mn + 1e-6
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    h = np.where(mx == r, ((g - b) / c) % 6, np.where(mx == g, (b - r) / c + 2, (r - g) / c + 4)) * 60
    w = np.clip(1 - np.abs(h - 32) / 22, 0, 1)[..., None] * np.clip(c / 0.15, 0, 1)[..., None]
    y = Y(x)[..., None]; return np.clip(y + (1 - s * w) * (x - y), 0, 1)

def tile(x, label, w=300):
    im = Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).resize((w, int(w * 16 / 9)), Image.LANCZOS)
    d = ImageDraw.Draw(im); f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 19)
    tw = d.textlength(label, font=f); d.rectangle([0, 0, tw + 14, 30], fill=(0, 0, 0)); d.text((7, 4), label, font=f, fill=(255, 225, 0))
    return im

def row(title, tiles):
    W = sum(t.width for t in tiles) + 8 * (len(tiles) - 1); im = Image.new("RGB", (W, tiles[0].height + 44), (24, 24, 24))
    ImageDraw.Draw(im).text((8, 8), title, font=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 26), fill=(255, 255, 255))
    x = 0
    for t in tiles: im.paste(t, (x, 44)); x += t.width + 8
    return im

ap = argparse.ArgumentParser(); ap.add_argument("v"); ap.add_argument("-o", required=True); a = ap.parse_args()
c087, priest, c095 = frame(a.v, 10.4), frame(a.v, 13.3), frame(a.v, 15.6)
bench, oldman, eyes = frame(a.v, 7.6), frame(a.v, 27.0), frame(a.v, 29.0)
rows = [
    row("1  The priest: calm him toward his day neighbours?", [tile(c087, "C087 (before him)"), tile(priest, "priest NOW"),
        tile(warm(sat(priest, 0.75), 0.05), "priest CALMER (proposed)"), tile(c095, "vendor (after him)")]),
    row("2  AI faces: bring them down to the real faces' level?", [tile(c087, "C087 real face"), tile(bench, "bench NOW"),
        tile(stops(bench, -0.5), "bench DARKER"), tile(oldman, "old man NOW"), tile(stops(oldman, -1.2), "old man DARKER")]),
    row("3  Dusk orange: keep it, or calm it?", [tile(oldman, "old man NOW"), tile(orange(oldman, 0.3), "old man orange -30%"),
        tile(eyes, "eyes NOW"), tile(orange(eyes, 0.3), "eyes orange -30%")]),
]
W = max(r.width for r in rows); H = sum(r.height for r in rows) + 16 * (len(rows) - 1)
sheet = Image.new("RGB", (W, H), (24, 24, 24)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height + 16
sheet.save(a.o, quality=90); print("✓", a.o, sheet.size)
