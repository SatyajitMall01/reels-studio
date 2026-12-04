#!/usr/bin/env python3
"""Reel-local (men-sit-alone): bake the approved look (tools/ref_look.py, the director's first colour reference, p5l
strength 0.45) into 3D LUTs for the V3 adjustment layer's Lumetri Creative → Look (Browse…).

With no subject matte, ref_look.look() is a pure per-pixel transform, so it bakes exactly. Each cube holds the look
already mixed at 45 % plus the p5x highlight knee (0.86, tanh shoulder), so Creative Intensity stays at 100:
  msa_look45_safe.cube   skin-safe hue curves (every real and AI shot)
  msa_look45_tone.cube   tone only, no hue moves (the chai bokeh and the AI sunset sky: 8-bit gradients)
Input and output: Rec.709 display-referred 0–1 (what Lumetri hands a Creative look).

Usage (studio root): .venv/bin/python projects/men-sit-alone/tools/bake_ref_cube.py [--size 33]
"""
import argparse, sys
from pathlib import Path

import numpy as np

REEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REEL / "tools"))
import ref_look as rl  # noqa: E402

KNEE = 0.86


def knee(y):
    return np.where(y > KNEE, KNEE + (1 - KNEE) * np.tanh((y - KNEE) / (1 - KNEE)), y)


def lut(n, tone_only):
    v = np.linspace(0, 1, n, dtype=np.float32)
    b, g, r = np.meshgrid(v, v, v, indexing="ij")           # .cube order: red fastest
    x = np.stack([r, g, b], -1).reshape(n * n, n, 3)
    y = rl.look(x, strength=0.45, gain=1.0, subject=None, lift=1.0, tone_only=tone_only, skin_safe=True)
    return np.clip(knee(y), 0, 1).reshape(-1, 3)


def apply(x, table, n):
    """Trilinear lookup (for checking the bake against ref_look on real frames)."""
    t = table.reshape(n, n, n, 3); p = np.clip(x, 0, 1) * (n - 1); i0 = np.floor(p).astype(int); i1 = np.minimum(i0 + 1, n - 1); f = p - i0
    out = 0
    for dr in (0, 1):
        for dg in (0, 1):
            for db in (0, 1):
                ir = i1[..., 0] if dr else i0[..., 0]; ig = i1[..., 1] if dg else i0[..., 1]; ib = i1[..., 2] if db else i0[..., 2]
                w = (f[..., 0] if dr else 1 - f[..., 0]) * (f[..., 1] if dg else 1 - f[..., 1]) * (f[..., 2] if db else 1 - f[..., 2])
                out = out + t[ib, ig, ir] * w[..., None]
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--size", type=int, default=33); a = ap.parse_args(); n = a.size
    out = REEL / "analysis/research"
    for name, tone in (("msa_look45_safe", False), ("msa_look45_tone", True)):
        t = lut(n, tone)
        with open(out / f"{name}.cube", "w") as f:
            f.write(f'TITLE "men-sit-alone {name} (ref_look 0.45 + knee 0.86)"\nLUT_3D_SIZE {n}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
            for row in t:
                f.write(f"{row[0]:.6f} {row[1]:.6f} {row[2]:.6f}\n")
        np.save(out / f"{name}.npy", t)
        # bake check on a random colour sample: trilinear cube vs the look itself
        rng = np.random.default_rng(1); x = rng.random((4096, 1, 3), dtype=np.float32)
        ref = np.clip(knee(rl.look(x, strength=0.45, subject=None, tone_only=tone, skin_safe=True)), 0, 1)[:, 0]
        err = np.abs(apply(x[:, 0], t, n) - ref)
        print(f"✓ {name}.cube ({n}³): bake error mean {err.mean() * 255:.2f}, p99 {np.percentile(err, 99) * 255:.2f} /255")


if __name__ == "__main__":
    main()
