#!/usr/bin/env python3
"""Measure how a finished reel's soundtrack meets its picture cuts: hits on cuts, beats, dips, drop-outs, swells.

Sound-study-01 (2026-12-03). Reads reel files and their cut lists, writes numbers. It never copies sound or picture.
Run with `python -I` when the inputs are downloaded references.

For every cut (from a learn_style.py report.json, or --cuts), on the reel's mixed audio (mono, 22.05 kHz):
  hit_pct     the strongest onset within [cut − 1 frame, cut + 2 frames], as a percentile of the reel's own onset
              strength. A "hit on the cut" is ≥ 90 (top 10 % of the reel's onsets).
  beat_ms     distance to the nearest librosa beat.
  dip_db      the lowest 46 ms level in [cut − 0.5 s, cut − 0.03 s] minus the median level in [cut − 2.0, cut − 0.5].
              A dip is ≤ −6 dB: the music is pulled back just before the cut.
  jump_db     the highest level in [cut, cut + 0.25 s] minus the median level in [cut − 1.0, cut − 0.05].
  swell_db    mean level in the last 0.25 s before the cut minus the mean level 1.25–1.0 s before it (a riser).
Chance: the same measures at the cut times shifted by random ±0.3–1.2 s (20 draws), so "hits on cuts" can be
compared with what any time in that reel would score.

Drop-outs: stretches ≥ 0.12 s where the level is ≥ 20 dB under the reel's median, away from the first and last
0.5 s. For each: its length, whether a cut falls within 2 frames of its end, and whether a top-10 % onset follows
within 3 frames of its end ("silence before a hit").

Usage:
  .venv/bin/python -I projects/sound-study-01/tools/ref_sound_measure.py --reports <dir with */report.json> ... \
      -o projects/sound-study-01/analysis/refs
  .venv/bin/python -I projects/sound-study-01/tools/ref_sound_measure.py --video <mp4> --cuts 1.2,3.4 --fps 25 -o <dir>
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

SR, HOP = 22050, 256
ROOT = Path(__file__).resolve().parents[3]


def decode(path: Path) -> np.ndarray:
    p = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR),
                        "-f", "f32le", "-"], capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode(errors="replace")[-200:])
    return np.frombuffer(p.stdout, np.float32).astype(np.float64)


def features(y: np.ndarray) -> dict:
    import librosa
    on = librosa.onset.onset_strength(y=y.astype(np.float32), sr=SR, hop_length=HOP)
    rms = librosa.feature.rms(y=y.astype(np.float32), frame_length=1024, hop_length=HOP)[0]
    db = 20 * np.log10(np.maximum(rms, 1e-6))
    _, beats = librosa.beat.beat_track(onset_envelope=on, sr=SR, hop_length=HOP, units="time")
    order = np.argsort(np.argsort(on))
    pct = 100.0 * order / max(len(on) - 1, 1)
    return {"on": on, "pct": pct, "db": db, "beats": np.asarray(beats, float), "t": np.arange(len(on)) * HOP / SR}


def win(t: np.ndarray, a: float, b: float) -> np.ndarray:
    return (t >= a) & (t <= b)


def cut_measures(F: dict, c: float, fps: float) -> dict | None:
    t, db = F["t"], F["db"]
    w_hit = win(t, c - 1 / fps, c + 2 / fps)
    w_ctx, w_pre = win(t, c - 2.0, c - 0.5), win(t, c - 0.5, c - 0.03)
    w_after, w_before = win(t, c, c + 0.25), win(t, c - 1.0, c - 0.05)
    w_s1, w_s0 = win(t, c - 0.25, c), win(t, c - 1.25, c - 1.0)
    if not (w_hit.any() and w_ctx.any() and w_pre.any() and w_after.any() and w_before.any() and w_s0.any()):
        return None
    beat_ms = float(np.min(np.abs(F["beats"] - c)) * 1000) if len(F["beats"]) else None
    w_off = win(t, c - 3 / fps, c + 3 / fps)
    k_off = int(np.argmax(np.where(w_off, F["on"], -1.0)))
    return {"t": round(c, 3), "hit_pct": round(float(F["pct"][w_hit].max()), 1),
            "hit_off_f": round(float((t[k_off] - c) * fps), 2),   # strongest onset-strength frame within ±3 frames
            "beat_ms": None if beat_ms is None else round(beat_ms, 1),
            "dip_db": round(float(db[w_pre].min() - np.median(db[w_ctx])), 1),
            "jump_db": round(float(db[w_after].max() - np.median(db[w_before])), 1),
            "swell_db": round(float(db[w_s1].mean() - db[w_s0].mean()), 1)}


def dropouts(F: dict, cuts: np.ndarray, fps: float, dur: float) -> list[dict]:
    t, db = F["t"], F["db"]
    live = db > -80
    if not live.any():
        return []
    floor = np.median(db[live]) - 20.0
    quiet = (db < floor) & (t > 0.5) & (t < dur - 0.5)
    out, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j + 1 < len(quiet) and quiet[j + 1]:
                j += 1
            a, b = t[i], t[j] + HOP / SR
            if b - a >= 0.12:
                after = win(t, b - 1 / fps, b + 3 / fps)
                out.append({"start": round(a, 3), "end": round(b, 3), "len": round(b - a, 3),
                            "depth_db": round(float(np.median(db[i:j + 1]) - np.median(db[live])), 1),
                            "cut_at_end": bool(len(cuts) and np.min(np.abs(cuts - b)) <= 2 / fps),
                            "cut_at_start": bool(len(cuts) and np.min(np.abs(cuts - a)) <= 2 / fps),
                            "hit_after": bool(after.any() and F["pct"][after].max() >= 90)})
            i = j + 1
        else:
            i += 1
    return out


def analyse(video: Path, cuts: list[float], fps: float, rng: np.random.Generator) -> dict:
    y = decode(video)
    dur = len(y) / SR
    F = features(y)
    cuts = [c for c in cuts if 0.3 < c < dur - 0.3]
    rows = [r for r in (cut_measures(F, c, fps) for c in cuts) if r]
    chance = []
    for _ in range(20):
        for c in cuts:
            s = c + rng.choice([-1, 1]) * rng.uniform(0.3, 1.2)
            if 0.3 < s < dur - 0.3:
                r = cut_measures(F, s, fps)
                if r:
                    chance.append(r)
    loud = F["db"][F["db"] > -80]
    return {"video": str(video), "dur": round(dur, 2), "fps": fps, "cuts": rows, "chance": chance,
            "dropouts": dropouts(F, np.asarray(cuts), fps, dur),
            "median_db": round(float(np.median(loud)), 1) if len(loud) else None,
            "tempo_beats": len(F["beats"])}


def rates(rows: list[dict], fps: float) -> dict:
    if not rows:
        return {}
    def frac(f):
        return round(float(np.mean([f(r) for r in rows])), 3)
    bm = [r["beat_ms"] for r in rows if r["beat_ms"] is not None]
    return {"n": len(rows), "hit90": frac(lambda r: r["hit_pct"] >= 90), "hit97": frac(lambda r: r["hit_pct"] >= 97),
            "beat_1f": round(float(np.mean([b <= 1000 / fps for b in bm])), 3) if bm else None,
            "dip6": frac(lambda r: r["dip_db"] <= -6), "dip10": frac(lambda r: r["dip_db"] <= -10),
            "jump6": frac(lambda r: r["jump_db"] >= 6), "swell6": frac(lambda r: r["swell_db"] >= 6),
            "median_jump_db": round(float(np.median([r["jump_db"] for r in rows])), 1)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reports", nargs="*", type=Path, default=[], help="folders holding */report.json (learn_style.py)")
    ap.add_argument("--video", type=Path)
    ap.add_argument("--cuts", help="comma-separated cut times (s) for --video")
    ap.add_argument("--fps", type=float, default=25.0)
    ap.add_argument("--label", default="")
    ap.add_argument("-o", "--out", type=Path, required=True)
    a = ap.parse_args()
    rng = np.random.default_rng(7)
    jobs = []
    for d in a.reports:
        for rep in sorted(d.glob("*/report.json")):
            r = json.loads(rep.read_text())
            v = Path(r["video"])
            v = v if v.is_absolute() else ROOT / v
            jobs.append((rep.parent.name, d.name, v, r["pacing"].get("cut_times") or [], float(r.get("fps") or 25)))
    if a.video:
        jobs.append((a.label or a.video.stem, "single", a.video, [float(x) for x in (a.cuts or "").split(",") if x], a.fps))
    a.out.mkdir(parents=True, exist_ok=True)
    allres = []
    for name, group, v, cuts, fps in jobs:
        try:
            res = analyse(v, cuts, fps, rng)
        except Exception as e:  # noqa: BLE001 - one bad file shouldn't stop the batch
            print(f"skip {name}: {e}", file=sys.stderr)
            continue
        res.update({"name": name, "group": group, "rates": rates(res["cuts"], fps), "chance_rates": rates(res["chance"], fps)})
        del res["chance"]
        allres.append(res)
        r, c = res["rates"], res["chance_rates"]
        print(f"{group[:22]:22s} {name[:22]:22s} cuts {r.get('n', 0):3d}  hit90 {r.get('hit90', 0):.2f} (chance {c.get('hit90', 0):.2f})"
              f"  beat±1f {r.get('beat_1f') or 0:.2f} ({c.get('beat_1f') or 0:.2f})  dip6 {r.get('dip6', 0):.2f} ({c.get('dip6', 0):.2f})"
              f"  dropouts {len(res['dropouts'])}")
    (a.out / "ref_sound.json").write_text(json.dumps(allres, indent=1))
    print(f"→ {a.out / 'ref_sound.json'} ({len(allres)} reels)")


if __name__ == "__main__":
    main()
