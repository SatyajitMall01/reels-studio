#!/usr/bin/env python3
"""Reel-local (men-sit-alone) Step 0: read the calibration stills (tools/calib_chart.py chart, analysis/es/calib_run.jsx)
and test models of each Lumetri / ASC CDL control against Premiere's own output. Prints the error of each model."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
REEL = Path(__file__).resolve().parents[1]; ST = REEL / "analysis/calib/stills"
lay = json.load(open(REEL / "analysis/calib/chart_layout.json"))
def load(n): return np.asarray(Image.open(ST / f"cal_{n}.png").convert("RGB"), np.float32) / 255
def patches(im):
    P = lay["patch"]; return np.array([im[y + 6:y + P - 6, x + 6:x + P - 6].reshape(-1, 3).mean(0) for r, g, b, y, x in lay["cells"]])
chart = np.asarray(Image.open(REEL / "analysis/calib/chart.png").convert("RGB"), np.float32) / 255
X = patches(chart); N0 = patches(load("neutral"))
print("neutral vs chart: max", np.abs(N0 - X).max() * 255, "mean", np.abs(N0 - X).mean() * 255)
LUMA = np.array([0.2126, 0.7152, 0.0722])
def rep(name, pred, Y):
    e = np.abs(pred - Y) * 255; ok = (Y.max(1) < 0.995) & (Y.min(1) > 0.005)
    print(f"  {name:38s} mean {e[ok].mean():5.2f}  p95 {np.percentile(e[ok], 95):5.2f}  max {e[ok].max():6.2f} /255")
for n, E in (("exp_p1", 1), ("exp_m1", -1)):
    Y = patches(load(n)); print(n)
    for g in (2.2, 2.4, 2.6):
        rep(f"gamma {g} linear gain", np.clip((N0 ** g * 2 ** E) ** (1 / g), 0, 1), Y)
    # per-level response on greys
    gr = (np.ptp(X, 1) < 1e-3)
    print("   greys in→out:", [(round(a, 3), round(b, 3)) for a, b in zip(N0[gr][::3, 0], Y[gr][::3, 0])])
for n in ("temp_p40", "temp_m40", "tint_p40", "tint_m40"):
    Y = patches(load(n)); print(n)
    ok = (N0.min(1) > 0.05) & (N0.max(1) < 0.8) & (Y.max(1) < 0.98)
    for g in (1.0, 2.2, 2.4):
        gain = np.median((Y[ok] ** g) / np.maximum(N0[ok] ** g, 1e-4), 0)
        rep(f"gamma {g} gains {np.round(gain, 4)}", np.clip((N0 ** g * gain) ** (1 / g), 0, 1), Y)
for n, s in (("sat_150", 1.5), ("sat_50", 0.5)):
    Y = patches(load(n)); print(n)
    for g in (1.0, 2.2, 2.4):
        L = (N0 ** g) @ LUMA; pr = np.clip(L[:, None] + s * (N0 ** g - L[:, None]), 0, 1) ** (1 / g); rep(f"gamma {g} rec709 luma", pr, Y)
Y = patches(load("cdl")); sl = np.array([1.2, 1.0, 0.8]); of = np.array([0.03, 0, -0.03]); pw = np.array([0.8, 1.0, 1.25])
print("cdl")
for g in (1.0, 2.2, 2.4):
    v = np.clip(N0 ** g * sl + of, 0, 1) ** pw; L = v @ LUMA; v = L[:, None] + 0.7 * (v - L[:, None])
    rep(f"ASC formula in gamma {g}", np.clip(v, 0, 1) ** (1 / g), Y)
for n in ("con_p40", "hl_m50", "sh_p50", "wh_m50", "bl_p50"):
    Y = patches(load(n)); gr = (np.ptp(X, 1) < 1e-3)
    print(n, "greys in→out:", [(round(a, 3), round(b, 3)) for a, b in zip(N0[gr][::2, 0], Y[gr][::2, 0])])
    # is it a luma curve applied as a ratio (colour kept) or per channel?
    from numpy import interp
    gi, go = N0[gr][:, 0], Y[gr][:, 0]; o = np.argsort(gi)
    rep("per-channel grey curve", np.stack([interp(N0[:, c], gi[o], go[o]) for c in range(3)], 1), Y)
    Lin = N0 @ LUMA; Lo = interp(Lin, gi[o], go[o]); rep("luma curve as ratio", np.clip(N0 * (Lo / np.maximum(Lin, 1e-4))[:, None], 0, 1), Y)
v = load("vig_m1"); n0 = load("neutral"); fl = slice(*lay["flat"])
gm = (v / np.maximum(n0, 1e-3)).mean(2)
print("vignette gain on the flat band, rows 2720-3839, cols every 270:", np.round(gm[3800, ::270], 3), "centre row 1920:", np.round(gm[1920, ::270], 3))
np.save(REEL / "analysis/calib/vig_m1_gain.npy", gm.astype(np.float32))
