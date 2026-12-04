#!/usr/bin/env python3
"""Reel-local (men-sit-alone): the director's colour reference (Instagram reel DfzgRHHt8DH, kowalskyprod
"Autumn color grade": S-Log2 → Rec.709 → LUT → HUES → FINAL), rebuilt as a look we can apply to every shot.

Measured on the reel's own stage frames (analysis/ref_kowalsky/, Rec.709 vs FINAL):
  tone    median luma 0.47 → 0.17, p05 0.23 → 0.04, p95 0.85 → 0.70: dense, low-key, deep blacks
  hue     yellows and oranges (38–56°) rotate to rust red-orange (17–26°), saturation about 0.5
  shadows neutrals and greens become dark teal-blue (hue 190–210°, high saturation, very low value)
  skin    stays warm and bright, separated from the dark surround
The look is built the way a colourist does it, in this order:
  1 tone curve on luma (low-key S), skin protected (it keeps most of its brightness)
  2 hue vs hue: yellow/orange → rust; green → teal-green; blue/cyan → deep teal
  3 hue vs sat and hue vs luma (subtractive density): rust up, greens and blues down in value
  4 split tone: teal into the shadows, warm into the highlights
Premiere: Lumetri Basic + RGB Curves (tone), Hue vs Hue / Hue vs Sat / Hue vs Luma curves (2–3), Color Wheels
shadows/highlights (4); or this module baked to a .cube (bake_cube) for Lumetri Creative.

Usage (comparison sheet on stills):
  .venv/bin/python projects/men-sit-alone/tools/ref_look.py <still.png …> -o sheet.jpg [--strength 1.0]
"""
import argparse
import numpy as np
from PIL import Image, ImageFilter

LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)
# luma tone curve (input → output), from the reference's Rec.709 → FINAL quantiles, softened at the top
TONE_X = np.array([0.0, 0.05, 0.15, 0.30, 0.47, 0.62, 0.75, 0.85, 0.95, 1.0])
TONE_Y = np.array([0.0, 0.02, 0.075, 0.18, 0.31, 0.45, 0.60, 0.76, 0.88, 0.93])   # Round 5: director 'too dark' → mids +0.6 stop, toe lifted


def rgb2hsv(x):
    mx, mn = x.max(2), x.min(2); d = mx - mn
    r, g, b = x[..., 0], x[..., 1], x[..., 2]; dd = np.where(d > 1e-6, d, 1)
    h = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60
    h = np.where(d > 1e-6, h, 0); s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0)
    return h, s, mx


def hsv2rgb(h, s, v):
    h = (h % 360) / 60; i = np.floor(h).astype(np.int32) % 6; f = h - np.floor(h)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    r = np.choose(i, [v, q, p, p, t, v]); g = np.choose(i, [t, v, v, q, p, p]); b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], -1)


def bump(h, c, w):
    """Smooth hue window centred on c (degrees), half-width w."""
    d = np.abs(((h - c + 180) % 360) - 180)
    return np.clip(1 - d / w, 0, 1) ** 2 * (3 - 2 * np.clip(1 - d / w, 0, 1))


SKIN_SMAX = 0.62
SUBJECT_PROTECT = 0.55   # p5b: 0.85 left a hard tonal edge round each man (director: halo, pasted)      # the reference's own frame: 0.42 (its foliage sits at 0.5); this reel has no orange foliage


def auto_gain(x, target=0.82, lo=1.0, hi=1.45):
    """Exposure normalisation before the look: the shot's 90th-percentile luma lands at `target` (gain within lo–hi),
    so a darker shot isn't crushed by a curve made on a bright overcast frame. Use one gain per shot (no flicker)."""
    return float(np.clip(target / max(np.percentile(x @ LUMA, 90), 1e-3), lo, hi))


# per-shot subject relight, output px (cx, cy, rx, ry, lift): the look darkens the world, not the man.
# Director (Round 5): the reference's subject is fair-skinned and pops on her own; ours are brown-skinned,
# so the subject keeps (and gently gains) brightness while the background takes the density.
SUBJECTS = {
    "00_NEW_chai": (590, 1180, 240, 320, 1.05), "00_STOCK_chai": (520, 1000, 430, 330, 1.05), "01_K104_bookseller": (550, 1000, 190, 340, 1.30),
    "02_C083": (520, 1000, 360, 560, 1.10), "03_AI_bench": (500, 820, 190, 250, 1.05),
    "04_C087": (760, 1050, 430, 760, 1.12), "05_CU_C095": (560, 1000, 480, 380, 1.0),
    "06_C095": (590, 1150, 420, 700, 1.10), "08_HERO_longexp": (520, 1120, 300, 380, 1.25),
    "09_AI_portrait": (620, 860, 380, 560, 1.10), "10_AI_oldman": (640, 980, 260, 900, 1.10),
    "11_AI_eyes": (700, 560, 230, 320, 1.08),
}


# per-shot strength of the look: a gradated sunset sky and a soft bokeh plate band under hue moves
STRENGTH = {n: 0.45 for n in ("00_NEW_chai", "00_STOCK_chai", "01_K104_bookseller", "02_C083", "03_AI_bench", "04_C087", "05_CU_C095", "05_C050_priest", "06_C095", "07_AI_silhouette", "08_HERO_longexp", "09_AI_portrait", "10_AI_oldman", "11_AI_eyes")}   # p5l, director chose "A: balanced, lighter": one look strength for every shot after the per-shot balance
TONE_ONLY = {"07_AI_silhouette", "00_NEW_chai", "00_STOCK_chai"}   # smooth 8-bit gradients (an AI sunset sky, a bokeh plate): no hue-selective moves, no gain


def subject_mask(shape, cx, cy, rx, ry):
    H, W = shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    m = np.clip(1.6 - d, 0, 1)
    return m * m * (3 - 2 * m)


def skin_mask(x, h, s, v):
    """Soft skin key (smooth ramps, no hard edges for gradients to contour on)."""
    def ramp(a, lo, hi): t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)
    hw = ramp(h, 0, 8) * (1 - ramp(h, 36, 46))
    sw = ramp(s, 0.10, 0.18) * (1 - ramp(s, SKIN_SMAX - 0.06, SKIN_SMAX + 0.06))
    vw = ramp(v, 0.06, 0.14) * (1 - ramp(v, 0.93, 0.99))
    m = (hw * sw * vw * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(m).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255


def look(x, strength=1.0, skin_keep=0.8, gain=1.0, subject=None, lift=1.0, tone_only=False, skin_safe=False):
    """x: float RGB 0–1 (Rec.709 display). Returns the reference look, blended at `strength`.
    skin_safe (p5h, director: 'patchy colour grading'): an even grade with no spatial keys at all. The hue curves are
    global, so brown skin shares hue 15–35° with wood and rust; skin_safe drops the orange → rust rotation and most of
    the orange saturation boost, so faces stay brown without any skin key or subject matte."""
    x0 = np.clip(x * gain, 0, 1)
    h, s, v = rgb2hsv(x0); sk = skin_mask(x0, h, s, v)
    # skin protection only inside the subject (faces are always there): never on skies, bokeh or walls
    sk = sk * np.clip(subject * 1.5, 0, 1) if subject is not None else np.zeros_like(sk)
    ws = np.clip((s - 0.12) / 0.28, 0, 1); ws = ws * ws * (3 - 2 * ws)   # hue moves only where there is colour (grey hue is noise)
    wv = np.clip((0.97 - v) / 0.45, 0, 1); ws = ws * wv * wv * (3 - 2 * wv)   # and not in bright skies or highlights (no ring round a sun)
    if tone_only: ws = np.zeros_like(ws)
    # 2 hue vs hue (on the original hue)
    dh = (-30 * bump(h, 55, 28) * (0.5 if skin_safe else 1)   # yellow → orange-rust
          - 18 * bump(h, 36, 18) * (0 if skin_safe else 1)       # orange → rust
          + 30 * bump(h, 100, 60)        # green → olive-teal
          - 30 * bump(h, 235, 50))       # blue → teal
    dh = dh * (1 - sk * 0.8) * ws        # skin keeps its hue; greys don't move
    h2 = h + dh
    # 3 hue vs sat / luma (subtractive density)
    sat = (1 + (0.10 if skin_safe else 0.40) * bump(h, 35, 45) - 0.35 * bump(h2, 130, 60) + 0.45 * bump(h2, 200, 40))
    val = (1 - 0.35 * bump(h2, 150, 50) - 0.30 * bump(h2, 200, 45))
    sat = 1 + (sat - 1) * ws; val = 1 + (val - 1) * ws
    sub = subject if subject is not None else np.zeros_like(s)
    val = 1 + (val - 1) * (1 - sub)                          # the man keeps his density
    sat = sat * (1 - sk) + sk * 1.05; val = val * (1 - sk) + sk
    s2 = np.clip(s * sat, 0, 1); v2 = v * val
    y = hsv2rgb(h2, s2, v2)
    # 1 tone on luma (additive, so dark pixels keep their colour), skin protected
    l = y @ LUMA; lt = np.interp(l, TONE_X, TONE_Y)
    p = np.maximum(sk * skin_keep, sub * SUBJECT_PROTECT)    # protection: skin, and part of the subject (full protection reads as a cut-out)
    lifted = l * (1 + (lift - 1) * np.maximum(sub, sk * sub))  # a gentle key on the man
    tgt = lt * (1 - p) + np.maximum(lifted, lt) * p
    y = y * (tgt / np.maximum(l, 1e-4))[..., None] * (l > 1e-4)[..., None] + (l <= 1e-4)[..., None] * y
    # 4 split tone: teal shadows, warm highlights
    l2 = (y @ LUMA)[..., None]
    sh = np.clip(1 - l2 / 0.35, 0, 1) * np.clip(l2 / 0.03, 0, 1); hl = np.clip((l2 - 0.45) / 0.5, 0, 1)
    sh = np.clip(1 - l2 / 0.40, 0, 1)
    y = y * (1 - sh * np.array([0.16, 0.0, -0.26])) + hl * np.array([0.030, 0.010, -0.025])   # teal density in the shadows
    y = np.clip(y, 0, 1)
    return x0 * (1 - strength) + y * strength


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("stills", nargs="+"); ap.add_argument("-o", required=True)
    ap.add_argument("--strength", type=float, default=1.0); ap.add_argument("--width", type=int, default=360)
    ap.add_argument("--auto-gain", action="store_true", help="normalise each still's exposure before the look")
    a = ap.parse_args()
    rows = []
    for p in a.stills:
        im = Image.open(p).convert("RGB"); w = a.width; hgt = round(im.height * w / im.width); im = im.resize((w, hgt), Image.LANCZOS)
        x = np.asarray(im, np.float32) / 255
        g = auto_gain(x) if a.auto_gain else 1.0
        y = (look(x, a.strength, gain=g) * 255 + 0.5).astype(np.uint8)
        rows.append(np.concatenate([np.asarray(im), y], 1))
    H = max(r.shape[0] for r in rows)
    rows = [np.pad(r, ((0, H - r.shape[0]), (0, 0), (0, 0))) for r in rows]
    Image.fromarray(np.concatenate(rows, 1)).save(a.o, quality=90); print("✓", a.o)


if __name__ == "__main__":
    main()
