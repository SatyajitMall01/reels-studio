#!/usr/bin/env python3
"""Where Premiere really put each sound effect, and the clips' natural sound without them (sound-study-01).

Reads a reel's effects-only export (the `_IG` upload: effects + natural sound, music muted) and the cue list that
placed the effects. For each effect: its exact start in the export (GCC-PHAT, then a parabolic sub-sample peak on
the plain correlation), its gain per channel (least squares), and how far subtracting it cancels it. What's left
is the natural-sound stem, so a rebuilt mix can carry the same natural sound as the shipped one.

It also tests a placement model: Premiere snaps a clip's start to the nearest frame (a tie goes to the later one),
and the export carries a constant audio delay. Each effect's actual start minus its snapped start should be that
same delay.

Usage:
  .venv/bin/python projects/sound-study-01/tools/shipped_stems.py <export_IG.mp4> --cues cues.json --fps 25 -o <dir>
Writes <dir>/natural.wav (48 kHz stereo, the export's length), placements.json, PLACEMENTS.md.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sound_plan as SP  # noqa: E402

SR = SP.SR
SEARCH_S = 0.12


def snapped(t: float, fps: float) -> float:
    """Premiere's frame snap as measured on puja-night-2: the nearest frame, a tie to the later one"""
    return math.floor(t * fps + 0.5 + 1e-9) / fps


def frac_shift(x: np.ndarray, d: float) -> np.ndarray:
    """delay a (n, ch) signal by d samples (any real d), by a phase ramp"""
    n = len(x)
    m = 1 << int(np.ceil(np.log2(n + abs(int(d)) + 64)))
    f = np.fft.rfftfreq(m)
    X = np.fft.rfft(x, m, axis=0) * np.exp(-2j * np.pi * f * d)[:, None]
    return np.fft.irfft(X, m, axis=0)[:n]


def locate(y: np.ndarray, s: np.ndarray, guess: float) -> float:
    """start of template s (mono) in y (mono) near `guess` seconds, to a fraction of a sample"""
    a = max(0, int((guess - SEARCH_S) * SR))
    seg = y[a:a + len(s) + int(2 * SEARCH_S * SR)]
    k0, _ = SP.gcc_phat(seg, s)
    lo, hi = max(0, k0 - 96), min(len(seg) - len(s), k0 + 96)
    c = np.correlate(seg[lo:hi + len(s)], s, "valid")
    k = int(np.argmax(c))
    off = 0.0
    if 0 < k < len(c) - 1:
        den = c[k - 1] - 2 * c[k] + c[k + 1]
        off = 0.5 * (c[k - 1] - c[k + 1]) / den if den != 0 else 0.0
    return (a + lo + k + off) / SR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("export", type=Path)
    ap.add_argument("--cues", type=Path, required=True)
    ap.add_argument("--fps", type=float, required=True)
    ap.add_argument("-o", "--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    y = SP.decode(a.export)
    res = y.copy()
    cues = sorted(json.loads(a.cues.read_text()), key=lambda c: c["start"])
    rows = []
    for _pass in range(2):            # overlapping effects: a second pass fits each one on the cleaner residual
        rows = []
        for c in cues:
            x = SP.decode(SP.res(c["file"]))
            # second pass: put this effect's first fit back, then fit it again on the cleaner residual
            base = res if "_placed" not in c else res + c["_placed"]
            tm = x.mean(axis=1)[: int(1.5 * SR)]
            t = locate(base.mean(axis=1), tm - tm.mean(), c["start"] + 0.021)
            i0 = int(np.floor(t * SR))
            frac = t * SR - i0
            xs = frac_shift(np.vstack([x, np.zeros((64, 2))]), frac)
            e = min(len(base), i0 + len(xs))
            w = base[i0:e]
            xs = xs[: e - i0]
            g = np.array([float(np.dot(w[:, ch], xs[:, ch]) / max(np.dot(xs[:, ch], xs[:, ch]), 1e-12)) for ch in (0, 1)])
            placed = np.zeros_like(res)
            placed[i0:e] = xs * g
            res = base - placed
            c["_placed"] = placed
            sfx_db = 10 * np.log10(np.mean(placed[i0:e] ** 2) + 1e-20)
            left_db = 10 * np.log10(np.mean(res[i0:e] ** 2) + 1e-20)
            snap = snapped(c["start"], a.fps)
            rows.append({"id": c["id"], "planned_start": c["start"], "snapped_start": round(snap, 4),
                         "actual_start": round(t, 5), "actual_minus_snapped_ms": round((t - snap) * 1000, 2),
                         "gain_db": [round(20 * np.log10(max(abs(v), 1e-9)), 2) for v in g],
                         "effect_db": round(sfx_db, 1), "left_after_db": round(left_db, 1),
                         "cancelled_db": round(sfx_db - left_db, 1)})
    SP.write_wav(a.out / "natural.wav", res)
    # what subtraction can't cancel (AAC keeps a swish's noise only as noise: about 10 dB) is patched: a span louder
    # than the ambience on both sides by 2 dB takes the quieter side's ambience, with 15 ms crossfades
    patched, patches = res.copy(), []
    m = res.mean(axis=1)
    lvl = lambda a, b: 10 * np.log10(np.mean(m[max(0, int(a * SR)):max(1, int(b * SR))] ** 2) + 1e-20)  # noqa: E731
    for r, c in zip(rows, cues):
        n = len(SP.decode(SP.res(c["file"])))
        a0, b0 = r["actual_start"], r["actual_start"] + n / SR
        ghost, before, after = lvl(a0, b0), lvl(a0 - (b0 - a0) - 0.05, a0 - 0.05), lvl(b0 + 0.05, b0 + (b0 - a0) + 0.05)
        if ghost <= max(before, after) + 2.0 or a0 - (b0 - a0) - 0.05 < 0:
            continue
        src = a0 - (b0 - a0) - 0.05 if before <= after else b0 + 0.05
        i, j, s = int(a0 * SR), int(b0 * SR), int(src * SR)
        fill = res[s:s + (j - i)]
        xf = min(int(0.015 * SR), (j - i) // 4)
        ramp = np.ones(j - i)
        ramp[:xf], ramp[-xf:] = np.linspace(0, 1, xf), np.linspace(1, 0, xf)
        patched[i:j] = res[i:j] * (1 - ramp[:, None]) + fill * ramp[:, None]
        patches.append({"id": r["id"], "span": [round(a0, 3), round(b0, 3)], "ghost_db": round(ghost, 1),
                        "ambience_db": round(min(before, after), 1), "filled_from": round(src, 3)})
    SP.write_wav(a.out / "natural_patched.wav", patched)
    (a.out / "patches.json").write_text(json.dumps(patches, indent=1))
    print(f"patched {len(patches)} spans: " + ", ".join(f"{p['id']} ({p['ghost_db']} over {p['ambience_db']} dB)" for p in patches))
    d = np.array([r["actual_minus_snapped_ms"] for r in rows])
    summary = {"export": str(a.export), "fps": a.fps, "delay_ms_median": round(float(np.median(d)), 2),
               "delay_ms_spread": [round(float(d.min()), 2), round(float(d.max()), 2)], "effects": rows}
    (a.out / "placements.json").write_text(json.dumps(summary, indent=1))
    L = [f"# Where Premiere put each effect: {a.export.name}", "",
         f"Model: start snapped to the nearest frame (a tie to the later one) plus a constant export delay. "
         f"Actual minus snapped: median {summary['delay_ms_median']} ms, range {summary['delay_ms_spread']} ms.", "",
         "| effect | planned | snapped | actual | actual − snapped (ms) | gain L/R dB | cancelled by subtraction (dB) |",
         "|---|---|---|---|---|---|---|"]
    L += [f"| {r['id']} | {r['planned_start']} | {r['snapped_start']} | {r['actual_start']} | {r['actual_minus_snapped_ms']} | "
          f"{r['gain_db'][0]} / {r['gain_db'][1]} | {r['cancelled_db']} |" for r in rows]
    (a.out / "PLACEMENTS.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
