#!/usr/bin/env python3
"""Reel-local (men-sit-alone): the v5b colour target (director, 2026-11-29: the iz_hxn "Cinematic Fashion Frames" reel as
the colour reference: "these effects and colour scheme wherever they match"; "different frames need to look similar; AI
frames have higher contrast; blue frames make the character dull and dark").

Two parts, both on display-referred RGB 0–1:
  normalise(x, st)  per shot (V1's job): one tone curve through (p2, p50, p98) → the reference's (0.025, band, 0.78),
                    saturation toward 0.33, mid warmth toward +0.08 (shortest move, capped), so every shot lands alike;
  ref2(x)           the global look (V3's job, baked to a cube): a soft white shoulder (1.0 → 0.86), amber highlights,
                    richer reds/oranges and greens, calmer blues (blue no longer dominates the frame and the person).
Measured reference (analysis/ref_izhxn/ref_stats.json, 14 frames): p2 0.03 · p50 0.335 · p98 0.76 · sat 0.345 · R−B +0.088.
"""
import numpy as np
L = np.array([0.2126, 0.7152, 0.0722], np.float32)
P2T, P98T, SATT, RBT = 0.025, 0.78, 0.33, 0.08


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def stats(x):
    p = x.reshape(-1, 3); l = p @ L; mx, mn = p.max(1), p.min(1); s = np.where(mx > 0.1, (mx - mn) / np.maximum(mx, 1e-3), 0)
    mid = (l > 0.2) & (l < 0.6)
    return dict(p2=float(np.percentile(l, 2)), p50=float(np.percentile(l, 50)), p98=float(np.percentile(l, 98)),
                sat=float(s[mx > 0.1].mean()), rb=float((p[mid, 0] - p[mid, 2]).mean()) if mid.sum() > 500 else 0.0)


def p50_target(p50):
    # shortest move into one band (the reference sits at 0.335); the darkest shots come halfway up
    return float(np.clip(p50, 0.24, 0.42)) if p50 >= 0.17 else 0.5 * (p50 + 0.24)


def tone_curve(st):
    p98t = min(P98T, st["p98"] * 1.45)               # a low-key shot (the chai stall) keeps its night: whites lift at most ×1.45
    a = (st["p2"], st["p50"], st["p98"]); b = (P2T if st["p2"] < 0.06 else st["p2"] * 0.6, p50_target(st["p50"]), p98t)
    xs = np.array([0.0, max(a[0], 1e-3), a[1], min(a[2], 0.999), 1.0]); ys = np.array([0.0, b[0], b[1], b[2], max(b[2] + 0.06, 0.86)])
    xs = np.maximum.accumulate(xs + np.arange(5) * 1e-4); ys = np.maximum.accumulate(ys + np.arange(5) * 1e-4)
    return xs, ys


def normalise(x, st):
    l = (x @ L)[..., None]; xs, ys = tone_curve(st)
    lt = np.interp(l, xs, ys)
    wa = 1 - ss(0.08, 0.25, l)                      # darks: additive (their colour isn't scaled up with the lift)
    y = (x + (lt - l)) * wa + x * (lt / np.maximum(l, 1e-4)) * (1 - wa)
    k = float(np.clip(SATT / max(st["sat"], 1e-3), 0.75, 1.45)); ly = (y @ L)[..., None]
    kk = 1 + (k - 1) * ss(0.10, 0.30, ly) if k > 1 else k      # no saturation boost in the shadows (noise)
    y = ly + (y - ly) * kk
    d = float(np.clip(RBT - st["rb"], -0.05, 0.09)) * 0.8
    w = ss(0.05, 0.25, ly) * (1 - 0.5 * ss(0.6, 0.95, ly)); y = y + w * np.array([d / 2, 0.0, -d / 2], np.float32)
    return np.clip(y, 0, 1)


def ref2(x, k=0.62, top=0.86):
    l = (x @ L)[..., None]
    lt = np.where(l > k, k + (top - k) * np.tanh((l - k) / (top - k) * 0.95), l)
    y = x * (lt / np.maximum(l, 1e-4)); l = lt
    hl = ss(0.35, 0.85, l); mid = ss(0.12, 0.45, l) * (1 - hl)
    y = y + hl * np.array([0.03, 0.012, -0.03], np.float32) + mid * np.array([0.012, 0.003, -0.015], np.float32)
    y = np.clip(y, 0, 1); mx, mn = y.max(-1), y.min(-1); d = mx - mn; dd = np.maximum(d, 1e-6)
    r, g, b = y[..., 0], y[..., 1], y[..., 2]
    hue = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60
    def band(c, w): return np.clip(1 - np.abs(((hue - c + 180) % 360) - 180) / w, 0, 1)
    gate = ss(0.10, 0.22, mx) * ss(0.06, 0.16, d / np.maximum(mx, 1e-3))
    sk = 1 + gate * (0.12 * band(4, 12) + 0.10 * band(120, 45) - 0.12 * band(215, 40))   # reds (not the skin band), greens up; blues calmer
    ly = (y @ L)[..., None]; y = ly + (y - ly) * sk[..., None]
    return np.clip(y, 0, 1)


def skin_limit(y, s0=0.40, k=0.35):
    """v5b review fix (skin chroma doubled, r/g 1.9): a soft saturation knee on skin hues (5–45°), so the warm look and
    the per-shot saturation never push faces and hands orange. Per-pixel, bakes into the V3 cube."""
    mx, mn = y.max(-1), y.min(-1); d = mx - mn; dd = np.maximum(d, 1e-6)
    r, g, b = y[..., 0], y[..., 1], y[..., 2]
    hue = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60
    w = np.clip(1 - np.abs(((hue - 25 + 180) % 360) - 180) / 22, 0, 1) * ss(0.08, 0.16, mx)
    s = d / np.maximum(mx, 1e-3); s2 = np.where(s > s0, s0 + (s - s0) * k, s)
    sn = s + (s2 - s) * w                                   # new saturation, value (max) kept
    mnn = mx * (1 - sn); scale = np.where(d > 1e-6, (mx - mnn) / dd, 1.0)
    return np.clip(mx[..., None] - (mx[..., None] - y) * scale[..., None], 0, 1)
