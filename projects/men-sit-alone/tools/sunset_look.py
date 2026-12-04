#!/usr/bin/env python3
"""Reel-local (men-sit-alone): candidate "warm sunset" looks on top of the v5 grade (director, 2026-11-29: "warm dramatic
sunset LUT but adjusted frame by frame"). Display-space, per-pixel (so it bakes exactly into a cube for Lumetri):
  highlights warm gold, mids warm, shadows a touch teal (separation), optional contrast, warm-hue saturation that only
  touches pixels with real colour and level (no hue noise in near-black hair).  k = 1 golden hour, 2 dramatic sunset.
"""
import numpy as np
L = np.array([0.2126, 0.7152, 0.0722], np.float32)
PRESETS = {1: dict(hl=[0.06, 0.022, -0.055], mid=[0.025, 0.004, -0.03], sh=[-0.008, 0.0, 0.012], con=0.0, osat=1.10),
           2: dict(hl=[0.11, 0.035, -0.085], mid=[0.045, 0.0, -0.045], sh=[-0.012, -0.006, 0.02], con=0.10, osat=1.22)}


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def sunset(x, k, amount=1.0):
    if k == 0 or amount == 0: return x
    p = PRESETS[k]; l = (x @ L)[..., None]
    hl = ss(0.30, 0.85, l); mid = ss(0.10, 0.45, l) * (1 - hl); sh = 1 - ss(0.05, 0.30, l)
    y = x + amount * (hl * np.array(p["hl"]) + mid * np.array(p["mid"]) + sh * np.array(p["sh"]))
    if p["con"]:
        ly = (y @ L)[..., None]; s = ly + amount * p["con"] * (ly - 0.42) * ly * (1 - ly) * 2; y = y * (s / np.maximum(ly, 1e-3))
    y = np.clip(y, 0, 1); mx, mn = y.max(-1), y.min(-1); d = mx - mn
    r, g, b = y[..., 0], y[..., 1], y[..., 2]; dd = np.maximum(d, 1e-6)
    hue = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60
    w = np.clip(1 - np.abs(((hue - 25 + 180) % 360) - 180) / 40, 0, 1) * ss(0.10, 0.22, mx) * ss(0.06, 0.16, d / np.maximum(mx, 1e-3))
    ly = (y @ L)[..., None]; y = ly + (y - ly) * (1 + amount * (p["osat"] - 1) * w[..., None])
    return np.clip(y, 0, 1)
