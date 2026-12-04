#!/usr/bin/env python3
"""Reel-local (men-sit-alone) preview grade v3b: the low-key street-cinema tonality the director liked, with the men's
faces kept readable (director, 2026-11-23: "faces are blended into the blacks … find that balance").

How a colourist does it, per frame:
  1. base       gentle tone curve (only the deepest shadows go down; low-mids where darker skin sits are kept),
                teal shadows / warm highlights, saturation 0.85, soft vignette
  2. skin       a skin-tone qualifier (hue 0–50°, sat 0.12–0.75, value 0.06–0.9, feathered) lifts faces +0.35 stop
                and keeps them warm
  3. window     a feathered elliptical "key light" per shot on the man (+0.3 stop inside), so he separates from the
                darker surroundings

Preview only; the Premiere build reproduces it with Lumetri (curves + HSL secondary + masked exposure) or bakes it.
Usage: .venv/bin/python projects/men-sit-alone/tools/grade_v3.py <in.mp4> <edl.json> -o <out.mp4> [--windows v4|v4b]
"""
import argparse, json, subprocess
import numpy as np
from PIL import Image, ImageFilter

W, H = 1080, 1920
# per-shot subject windows in output pixels: (cx, cy, rx, ry, stops)
WINDOWS = {
    # v3 names
    "03_C073": (440, 820, 260, 380, 0.30), "04_C083": (400, 900, 300, 520, 0.30), "05_C087": (560, 760, 420, 520, 0.35),
    "06_HERO_longexp": (330, 940, 300, 420, 0.35), "08_C095": (540, 980, 380, 560, 0.30), "09_C090": (420, 860, 330, 460, 0.40),
    # v4 names
    "01_K087_jetty": (250, 1000, 260, 480, 0.30), "02_C083": (400, 900, 300, 520, 0.30), "03_CU_C083": (620, 640, 380, 520, 0.25),
    "04_C073": (440, 820, 260, 380, 0.30), "05_C087": (700, 800, 380, 480, 0.35), "06_CU_C087": (480, 760, 380, 520, 0.25),
    "07_K104_bookseller": (540, 900, 300, 450, 0.30), "01_K104_bookseller": (540, 900, 300, 450, 0.30), "07_NEW_ghat": (540, 1350, 260, 360, 0.20), "08_HERO_longexp": (300, 960, 300, 420, 0.35), "09_C095": (540, 980, 380, 560, 0.30),
    "11_C090": (420, 860, 330, 460, 0.20),
}
# v4b (p4 review fixes): stronger key on the bookseller and the hero (reviewer: face luma 19.5 / 21.6)
WINDOWS_V4B = {
    "01_K104_bookseller": (520, 880, 260, 400, 1.6), "02_C083": (470, 820, 300, 520, 0.35), "03_CU_C083": (620, 640, 380, 520, 0.25),
    "04_C073": (590, 560, 220, 300, 0.30), "05_CU_C087": (500, 900, 360, 480, 0.25), "06_C087": (820, 880, 320, 480, 0.40),
    "08_C095": (480, 700, 320, 460, 0.30), "09_HERO_longexp": (470, 1080, 260, 420, 1.0), "10_C092": (560, 600, 260, 520, 0.40),
    "11_C090": (380, 780, 300, 420, 0.20),
}
# V5 aliases (Round 5 names) reuse the v4b keys
WINDOWS_V4B.update({"04_C087": WINDOWS_V4B["06_C087"], "06_C095": WINDOWS_V4B["08_C095"], "08_HERO_longexp": WINDOWS_V4B["09_HERO_longexp"]})
# the chai reads as milk (reviewer): warm the liquid in the glass toward tea
CHAI = (590, 1160, 190, 280)                       # p4b: up and taller, so the foam warms too
# a second, face-only key (p4b review: the bookseller face still dark on a white shirt)
FACE_V4B = {"01_K104_bookseller": (557, 790, 75, 95, 0.9), "06_C087": (730, 810, 95, 115, 0.5), "04_C087": (730, 810, 95, 115, 0.5)}   # C087: p4c review minor
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = 1 - 0.22 * np.clip((((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2) - 0.35, 0, 1)[..., None]
CURVE_X = np.array([0, 0.06, 0.15, 0.30, 0.50, 0.80, 1.0]); CURVE_Y = np.array([0.02, 0.045, 0.125, 0.27, 0.47, 0.78, 0.95])


def load_cube(path):
    """Adobe .cube (3D, red fastest) → (N, N, N, 3) indexed [b, g, r] and the domain."""
    n, lo, hi, rows = None, np.zeros(3, np.float32), np.ones(3, np.float32), []
    for line in open(path, encoding="utf-8", errors="ignore"):
        t = line.strip().split()
        if not t or t[0].startswith("#"): continue
        if t[0] == "LUT_3D_SIZE": n = int(t[1])
        elif t[0] == "DOMAIN_MIN": lo = np.array(t[1:4], np.float32)
        elif t[0] == "DOMAIN_MAX": hi = np.array(t[1:4], np.float32)
        elif t[0][0] in "0123456789-.": rows.append([float(v) for v in t[:3]])
    return np.array(rows, np.float32).reshape(n, n, n, 3), lo, hi


def apply_cube(x, cube, mix):
    """Trilinear 3D LUT on RGB in 0–1, blended with the input at `mix` (Lumetri Creative Intensity)."""
    lut, lo, hi = cube; n = lut.shape[0]
    p = np.clip((x - lo) / (hi - lo), 0, 1) * (n - 1); i0 = np.floor(p).astype(np.int32); i1 = np.minimum(i0 + 1, n - 1); f = p - i0
    r0, g0, b0 = i0[..., 0], i0[..., 1], i0[..., 2]; r1, g1, b1 = i1[..., 0], i1[..., 1], i1[..., 2]
    fr, fg, fb = f[..., 0:1], f[..., 1:2], f[..., 2:3]
    c = lambda b, g, r: lut[b, g, r]
    y = ((c(b0, g0, r0) * (1 - fr) + c(b0, g0, r1) * fr) * (1 - fg) + (c(b0, g1, r0) * (1 - fr) + c(b0, g1, r1) * fr) * fg) * (1 - fb) + \
        ((c(b1, g0, r0) * (1 - fr) + c(b1, g0, r1) * fr) * (1 - fg) + (c(b1, g1, r0) * (1 - fr) + c(b1, g1, r1) * fr) * fg) * fb
    return x * (1 - mix) + y * mix


def win_mask(cx, cy, rx, ry):
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    return np.clip(1.4 - d, 0, 1)[..., None] ** 1.5           # feathered ellipse


LOOK = None   # (cube, mix) from --look
REF_LOOK = False   # --ref-look: the director's reference (tools/ref_look.py) replaces the v3 base grade
_GAIN, _SUB = {}, {}


# p5 review: faces are relit through real person mattes (no ellipse spill) to one face target for the reel
FACE_TARGET = 0.27
MATTES = {   # shot → (matte clip: a background-remover cutout on black, frame offset, "static" = one median matte)
    "01_K104_bookseller": ("renders/gen/v5/dof/01_matte.mp4", 0, False),
    "02_C083": ("renders/gen/v5/dof/02_matte.mp4", 0, False),
    "03_AI_bench": ("renders/gen/v5/dof/03_matte.mp4", 0, False),
    "04_C087": ("renders/gen/v5/dof/04_matte_s60.mp4", 0, False),   # p5f: the Scale-69 matte remapped to Scale 60
    "08_HERO_longexp": ("renders/gen/v5/hero_matte.mp4", 0, True),
}
# explicit face boxes (x0, y0, x1, y1) where the matte's top isn't the head (raised hands) or the head is mostly hair
FACE_BOX = {"04_C087": (590, 720, 770, 1000), "08_HERO_longexp": (430, 690, 610, 890), "03_AI_bench": (190, 580, 350, 770),
            "01_K104_bookseller": (490, 690, 640, 850)}
GAIN_CAP = {"01_K104_bookseller": 2.2, "08_HERO_longexp": 1.0}   # deep-shade men: light the whole figure, not a face spotlight
SUBJ_LIFT = {"01_K104_bookseller": 1.7, "08_HERO_longexp": 1.35}
LATE_LIGHT = {"00_STOCK_chai": np.array([1.04, 1.0, 0.94], np.float32)}   # p5w: the tea keeps its amber (the look cooled it to R−B +0.037 vs the source +0.067)   # p5l: the hero's extra warm tint is gone; the dusk BALANCE target carries the later light   # p5b: the lane after the golden silhouette, in later, warmer light   # whole-figure lift (as a lamp would), default 1.08
PRE_LIFT = {"05_CU_C095": 0.4, "00_STOCK_chai": 0.6}   # p5w: review_p5v major #1 (the stock chai crushed and cooled vs its source)
# p5j review: the bookseller's face (deep shade, no relight now) read as a dark blob. An even "Shadows" lift on the whole
# frame after the look, on luma only: l' = l + a·l·(1 − l/0.25)², so only values under 0.25 rise; no key, no matte.
SHADOW_LIFT = {"01_K104_bookseller": 1.0}   # p5p (review_p5o major: at 2.5 his face read as a pale mask, +40 % over the camera, eyes collapsed): 1.0 with EVEN 1.25 matches the camera face (mean 6.2 vs 6.4) and shirt (115 vs 111)
# p5l (director: "fix colour grading"): the reel had two grades (near-camera day shots, orange AI dusk shots). Every shot
# is first balanced to one target, then takes the same look strength: BALANCE[shot] = (mid R−B target, mean sat target),
# measured on the shot's first frame and fixed for the shot (no flicker). Day +0.04 / 0.24; dusk and night +0.08 / 0.30.
BALANCE = {**{n: (0.04, 0.24) for n in ("00_NEW_chai", "01_K104_bookseller", "02_C083", "03_AI_bench", "04_C087", "05_CU_C095", "06_C095", "10_AI_oldman", "11_AI_eyes")},   # p5u: the old man and his face are rebuilt from the real C092 daylight frame
           **{n: (0.08, 0.30) for n in ("08_HERO_longexp", "09_AI_portrait")},
           "07_AI_silhouette": (0.15, 0.30),
           "05_C050_priest": (0.15, 0.50), "00_STOCK_chai": (0.07, 0.30)}   # p5n: the priest under temple lamps keeps their warmth and colour (a night interior in the day run; tested 0.04/0.24 → grey, 0.15/0.50 natural)   # director chose A; p5l review: the golden late-afternoon silhouette keeps its gold
_BAL = {}
# p5h (director: "error in clarity, patchy colour grading", "editing and colour grading issues" on the bookseller):
# the subject/face relight lit each man as a bright patch against a darkened world. These real shots now get an even
# grade: no matte, no face or skin key, one exposure for the whole frame (set so his face lands near 0.22), skin-safe
# hue curves.
EVEN = {"00_STOCK_chai": 1.15, "01_K104_bookseller": 1.25, "02_C083": 1.3, "03_AI_bench": 1.1, "04_C087": 1.15, "08_HERO_longexp": 1.55, "07_AI_silhouette": 1.08, "05_C050_priest": 1.55}   # shot → exposure gain: face at or near the camera's own level, median near the camera's, p99 ≤ 0.95   # p5d review: the hands sat 0.07 under their neighbours; p5e's 0.7 read 'too bright' to the director → 0.25
DUSK = set()
# p5w (director picked 'grade the old man to dusk' after review_p5v: night portrait → daylight old man at 25.80): a global day-for-dusk grade,
# even over the whole frame (no relight, no matte): exposure in stops, a cool ambient on shadows/mids, highlights (the lit lights) keep their warmth
DUSK_GLOBAL = {"10_AI_oldman": (-1.2, (0.78, 0.92, 1.22)), "11_AI_eyes": (-1.2, (0.78, 0.92, 1.22))}   # the eyes clip is now shot at dusk          # graded to dusk to hold the arc (p5 review: night → daylight)
_MAT, _IDX = {}, {}
REEL = __import__("pathlib").Path(__file__).resolve().parents[1]


def _load_matte(shot):
    import subprocess as sp
    path, off, static = MATTES[shot]
    raw = sp.run(["ffmpeg", "-v", "error", "-i", str(REEL / path), "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    c = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    a = np.clip((c - 3) / 5, 0, 1)        # cutout on black: dark clothes still count
    if static: a = np.median(a, axis=0)[None]
    return a, off


def _alpha(shot):
    if shot not in MATTES: return None
    if shot not in _MAT: _MAT[shot] = _load_matte(shot)
    a, off = _MAT[shot]; i = _IDX.get(shot, 0)
    al = a[min(len(a) - 1, i + off)].copy()
    if shot in FACE_BOX:                                         # the remover can drop a dark head: add it back, softly
        x0, y0, x1, y1 = FACE_BOX[shot]; cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        al = np.maximum(al, np.clip(1.3 - (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1))
    # feathered INWARD (erode, then soften): no ring of background escapes the darkening (director: halos, 'pasted')
    return np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255


def _face_relight(y, x0, al, box=None, cap=3.0, body=1.08):
    """Lift the face (skin inside the head of the matte) to FACE_TARGET; the body gets a mild lift."""
    m = al > 0.5
    if m.sum() < 500: return y
    rows = np.where(m.any(1))[0]; top, bot = rows[0], rows[-1]
    head = np.zeros_like(m)
    if box: head[box[1]:box[3], box[0]:box[2]] = True
    else: head[top:top + max(40, int(0.24 * (bot - top)))] = True
    mx, mn = x0.max(2), x0.min(2); d = mx - mn; s = np.where(mx > 1e-4, d / np.maximum(mx, 1e-4), 0)
    r, g, b = x0[..., 0], x0[..., 1], x0[..., 2]; dd = np.where(d > 1e-6, d, 1)
    h = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60
    skin = m & head & (h < 48) & (s > 0.12) & (s < 0.75) & (mx > 0.05)
    if skin.sum() < 150: skin = m & head
    lum = y @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    med = float(np.median(lum[skin]))
    gain = float(np.clip(FACE_TARGET / max(med, 1e-3), 1.0, cap))
    wf = np.asarray(Image.fromarray((skin * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    wf = np.clip(wf / max(wf.max(), 1e-3), 0, 1) * al
    roll = np.clip(1 - lum / 0.85, 0, 1)[..., None]           # shadow lift: rolls off before the highlights (no blown shirts)
    y = y * (1 + (gain - 1) * wf[..., None] * roll) * (1 + (body - 1) * al[..., None] * roll)
    return y


def bal_gains(x, shot):
    """White-balance gain k and saturation scale that bring this frame's mid-tones to BALANCE[shot]."""
    lu = x @ np.array([0.2126, 0.7152, 0.0722], np.float32); mid = (lu > 0.2) & (lu < 0.6)
    if mid.sum() < 1000: mid = lu > 0.05
    rb = float((x[..., 0] - x[..., 2])[mid].mean())
    k = (rb - BALANCE[shot][0]) / max(float((x[..., 0] + x[..., 2])[mid].mean()), 0.1)   # multiplicative: blacks stay black
    mx_, mn_ = x.max(2), x.min(2); sat_ = float(np.where(mx_ > 0, (mx_ - mn_) / np.maximum(mx_, 1e-3), 0).mean())
    # p5l review: only ever cool down and calm down, never warm up or saturate (the hands' skin went warmer than the camera)
    return max(k, 0.0), float(np.clip(BALANCE[shot][1] / max(sat_, 1e-3), 0.6, 1.0))


def grade_ref(f, shot):
    import ref_look as rl
    x = f.astype(np.float32) / 255
    if shot in PRE_LIFT: x = x + PRE_LIFT[shot] * x * (1 - x) ** 2          # y = x + a·x·(1−x)²: 0 and 1 fixed, whites nearly still
    if shot in BALANCE:
        if shot not in _BAL: _BAL[shot] = bal_gains(x, shot)    # main() measures the shot's middle frame first (p5l: a first frame inside a dissolve misled it)
        k, ss = _BAL[shot]
        x = np.clip(x * np.array([1 - k, 1, 1 + k], np.float32), 0, 1)         # white balance (channel gains): mid R−B to the target
        lu = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
        x = np.clip(lu + (x - lu) * ss, 0, 1)                                    # saturation to the target
    if shot not in _GAIN: _GAIN[shot] = 1.0 if shot in rl.TONE_ONLY else rl.auto_gain(x)   # one gain per shot, from its first frame
    al = _alpha(shot)
    sub = None
    if al is not None:
        sub = al
    elif shot in rl.SUBJECTS:
        cx, cy, rx, ry, _ = rl.SUBJECTS[shot]
        if shot not in _SUB: _SUB[shot] = rl.subject_mask(x.shape[:2], cx, cy, rx, ry)
        sub = _SUB[shot]
    if shot == "00_NEW_chai":                                  # the chai stays tea, not milk
        lq = x @ np.array([0.2126, 0.7152, 0.0722], np.float32); sat = x.max(2) - x.min(2)
        q = (np.clip((lq - 0.25) / 0.1, 0, 1) * np.clip((0.22 - sat) / 0.1, 0, 1))[..., None] * rl.subject_mask(x.shape[:2], *CHAI)[..., None]
        x = x * (1 - q) + x * np.array([1.0, 0.86, 0.64], np.float32) * q
    if shot in EVEN:                                           # even grade: no keys, one exposure
        al = sub = None; _GAIN[shot] = EVEN[shot]
    x0 = np.clip(x * _GAIN[shot], 0, 1)
    y = rl.look(x, strength=rl.STRENGTH.get(shot, 1.0), gain=_GAIN[shot], subject=sub, lift=1.0, tone_only=shot in rl.TONE_ONLY,
                skin_safe=shot in EVEN)
    if al is not None: y = _face_relight(y, x0, al, FACE_BOX.get(shot), GAIN_CAP.get(shot, 3.0), SUBJ_LIFT.get(shot, 1.08))
    if shot in LATE_LIGHT: y = y * LATE_LIGHT[shot]
    if shot in DUSK and sub is not None:                       # the world goes to dusk, the lit face stays
        bgk = (1 - sub)[..., None]
        y = y * (1 - bgk) + y * np.array([0.52, 0.58, 0.72], np.float32) * bgk
    if shot in DUSK_GLOBAL:
        # p5x (review_p5w #3, #4): skin keeps its brown (no cool ambient, no desaturation on a feathered warm-skin key),
        # and the top of the picture keeps a white point (a knee: bright areas fall back toward their own value × 0.85)
        st, cool = DUSK_GLOBAL[shot]; L709 = np.array([0.2126, 0.7152, 0.0722], np.float32)
        r, g, b = y[..., 0], y[..., 1], y[..., 2]; mx = y.max(2); mn = y.min(2); c = mx - mn + 1e-6
        hue = (np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360
        skin = ((hue > 10) & (hue < 50) & (c / np.maximum(mx, 1e-3) > 0.12) & (mx > 0.08)).astype(np.float32)
        skin = np.asarray(Image.fromarray((skin * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)), np.float32)[..., None] / 255
        lin = np.clip(y, 0, 1) ** 2.2 * 2 ** st
        Lw = np.clip(1 - (lin @ L709) / 0.55, 0, 1)[..., None] * (1 - skin)
        lin = lin * (1 - Lw) + lin * np.array(cool, np.float32) * Lw
        d = np.clip(lin, 0, 1) ** (1 / 2.2); lq = (d @ L709)[..., None]
        d = np.clip(lq + (d - lq) * (0.85 + 0.15 * skin), 0, 1)
        Lo = (y @ L709)[..., None]; k = np.clip((Lo - 0.55) / 0.3, 0, 1) ** 1.5      # knee: whites stay near 0.70
        y = d * (1 - k) + np.clip(y * 0.85, 0, 1) * k
    _IDX[shot] = _IDX.get(shot, 0) + 1
    if shot in SHADOW_LIFT:
        a_ = SHADOW_LIFT[shot]; l_ = y @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        t_ = np.clip(1 - l_ / 0.25, 0, 1); l2 = l_ + a_ * l_ * t_ * t_
        y = y * (l2 / np.maximum(l_, 1e-4))[..., None]
    y = y * (1 - 0.4 * (1 - VIG))                              # softer vignette (director: too dark)
    k = 0.86; y = np.where(y > k, k + (1 - k) * np.tanh((y - k) / (1 - k)), y)
    return (np.clip(y, 0, 1) * 255 + 0.5).astype(np.uint8)


def grade(f, shot, windows=WINDOWS):
    if REF_LOOK: return grade_ref(f, shot)
    x = f.astype(np.float32) / 255
    lum = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # 1 base: curve on luma, keep chroma ratios
    nl = np.interp(lum, CURVE_X, CURVE_Y)
    x = x + (nl - lum)[..., None]                               # additive: dark pixels keep their colour (v3b fix: no blue blotches)
    lum2 = nl[..., None]
    sh = np.clip(1 - lum2 / 0.45, 0, 1) * np.clip((lum2 - 0.02) / 0.06, 0, 1)   # split-tone fades out in the deepest blacks
    hl = np.clip((lum2 - 0.55) / 0.45, 0, 1)
    x = x + sh * np.array([-0.018, -0.002, 0.016]) + hl * np.array([0.028, 0.008, -0.032])
    g = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    x = g[..., None] + (x - g[..., None]) * 0.85
    # 2 skin qualifier
    mx, mn = x.max(2), x.min(2); s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-4), 0)
    r, gg, b = x[..., 0], x[..., 1], x[..., 2]
    hue = (np.degrees(np.arctan2(np.sqrt(3) * (gg - b), 2 * r - gg - b)) + 360) % 360
    skin = ((hue < 50) | (hue > 345)) & (s > 0.12) & (s < 0.75) & (mx > 0.06) & (mx < 0.9)
    m = np.asarray(Image.fromarray((skin * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)), np.float32)[..., None] / 255
    x = x * (1 + m * (2 ** 0.25 - 1)) + m * np.array([0.008, 0.003, -0.005])
    # 3 subject window
    if shot == "00_NEW_chai" and windows is WINDOWS_V4B:
        cx, cy, rx, ry = CHAI; lq = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        sat = x.max(2) - x.min(2)
        q = (np.clip((lq - 0.25) / 0.1, 0, 1) * np.clip((0.22 - sat) / 0.1, 0, 1) * 255).astype(np.uint8)
        q = np.asarray(Image.fromarray(q).filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255
        q = q * np.clip(1.2 - (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1)[..., None]
        x = x * (1 - q) + x * np.array([1.0, 0.86, 0.64], np.float32) * q
    if shot in windows:
        cx, cy, rx, ry, st = windows[shot]
        x = x * (1 + win_mask(cx, cy, rx * 0.8, ry * 0.8) * (2 ** (st * 0.6) - 1))
    if windows is WINDOWS_V4B and shot in FACE_V4B:
        cx, cy, rx, ry, st = FACE_V4B[shot]
        x = x * (1 + win_mask(cx, cy, rx, ry) * (2 ** (st * 0.6) - 1))
    x = x * VIG
    k = 0.82; x = np.where(x > k, k + (1 - k) * np.tanh((x - k) / (1 - k)), x)   # soft highlight shoulder: lifts never clip whites
    if LOOK: x = apply_cube(np.clip(x, 0, 1), *LOOK)          # V3 creative look (Premiere: Lumetri Creative, same LUT)
    return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("edl"); ap.add_argument("-o", required=True)
    ap.add_argument("--windows", default="v4", choices=["v4", "v4b"])
    ap.add_argument("--look", help="Adobe film .cube for the V3 look"); ap.add_argument("--look-mix", type=float, default=0.85)
    ap.add_argument("--ref-look", action="store_true", help="the director's colour reference (tools/ref_look.py) instead of the v3 grade")
    a = ap.parse_args(); win = WINDOWS_V4B if a.windows == "v4b" else WINDOWS
    global LOOK, REF_LOOK
    if a.look: LOOK = (load_cube(a.look), a.look_mix)
    REF_LOOK = a.ref_look
    import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent))
    edl = json.load(open(a.edl)); fps = edl["fps"]
    spans = [(round(s["start"] * fps), round(s["end"] * fps), s["name"]) for s in edl["shots"]]
    def shot_at(i):
        for f0, f1, n in spans:
            if f0 <= i < f1: return n
        return None
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                            "-i", a.inp, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p",
                            "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709", "-c:a", "copy", a.o], stdin=subprocess.PIPE)
    if REF_LOOK:                                               # per-shot balance from each shot's middle frame
        for f0, f1, n in spans:
            if n not in BALANCE: continue
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.inp, "-ss", f"{(f0 + f1) / 2 / fps:.3f}", "-frames:v", "1", "-f", "rawvideo",
                                  "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            if len(raw) == W * H * 3:
                xm = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
                if n in PRE_LIFT: xm = xm + PRE_LIFT[n] * xm * (1 - xm) ** 2
                _BAL[n] = bal_gains(xm, n)
    i, size = 0, W * H * 3
    while True:
        buf = dec.stdout.read(size)
        if len(buf) < size: break
        enc.stdin.write(grade(np.frombuffer(buf, np.uint8).reshape(H, W, 3), shot_at(i), win).tobytes()); i += 1
    enc.stdin.close(); enc.wait(); dec.wait(); print(f"✓ {a.o} ({i} frames)")


if __name__ == "__main__":
    main()
