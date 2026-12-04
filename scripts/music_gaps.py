#!/usr/bin/env python3
"""Find the music's gaps — its quiet breaks and sparse stretches — where spoken lines can sit (v0.13).

From the director's "AI" collection (reel 10, a Premiere breakdown): edit to the music first, then let dialogue or VO
fill the music's gaps. Pushing every line onto a beat leaves dead air between lines and fights the song; lines that
interlock with the music's breaks keep both readable. The studio's beat grid (`beats.json`, from
gemini_audio_and_beat_analyzer.py) says where to cut; this says where a voice fits without ducking.

A frame is part of a gap when its short-term loudness (0.35 s) is at least --drop dB under the music's own local
level (the 8 s rolling median), or when it is sparse (few onsets) and no louder than the track's median. Gaps shorter
than --min-gap are dropped; edges within 0.15 s of a beat snap to it.

With voice lines (--lines vo_manifest.json from scripts/vo_render.py, or --line id:seconds), each line is placed in
order into the first gap after the previous one that holds it plus --pad. Lines that fit nowhere are listed: they go
under the music with ducking (CLAUDE.md §3: music −18…−22 dB under speech), or the line is shortened.

Usage:
  ./.venv/bin/python scripts/music_gaps.py assets/music/<track>.mp3 [--beats projects/<reel>/analysis/beats.json] \
      [--start 12.5 --end 60] [--lines projects/<reel>/audio/vo/vo_manifest.json | --line hook:2.4 --line l2:3.1] \
      -o projects/<reel>/analysis
Writes <out>/music_gaps.json and <out>/music_gaps.png (loudness curve, gaps shaded, beats, placed lines).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

SR, HOP = 22050, 512


def rolling_median(x: np.ndarray, win: int) -> np.ndarray:
    pad = win // 2
    xp = np.pad(x, pad, mode="edge")
    from numpy.lib.stride_tricks import sliding_window_view
    return np.median(sliding_window_view(xp, win), axis=1)[: len(x)]


def smooth(x: np.ndarray, win: int) -> np.ndarray:
    k = np.ones(max(win, 1)) / max(win, 1)
    return np.convolve(x, k, mode="same")


def load_beats(path: Path | None) -> list[float]:
    if not path or not path.exists():
        return []
    d = json.loads(path.read_text())
    m = d.get("music", d)
    return [float(t) for t in (m.get("beat_times_s") or m.get("beats") or [])]


def find_gaps(y: np.ndarray, drop: float, min_gap: float, beats: list[float], t0: float) -> tuple[list[dict], dict]:
    import librosa
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=HOP)[0]
    fps = SR / HOP
    db = smooth(20 * np.log10(np.maximum(rms, 1e-6)), int(0.35 * fps))
    local = rolling_median(db, int(8 * fps) | 1)
    onset = smooth(librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP), int(0.5 * fps))
    onset = onset[: len(db)] if len(onset) >= len(db) else np.pad(onset, (0, len(db) - len(onset)), mode="edge")
    onset_ref = rolling_median(onset, int(8 * fps) | 1)
    quiet = db <= local - drop
    sparse = (onset <= 0.5 * np.maximum(onset_ref, 1e-6)) & (db <= np.median(db))
    mask = quiet | sparse
    t = np.arange(len(db)) / fps + t0

    gaps, i = [], 0
    while i < len(mask):
        if not mask[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(mask) and mask[j + 1]:
            j += 1
        gaps.append([i, j])
        i = j + 1
    merged: list[list[int]] = []  # bridge breaks < 0.2 s
    for g in gaps:
        if merged and (g[0] - merged[-1][1]) / fps < 0.2:
            merged[-1][1] = g[1]
        else:
            merged.append(g)

    out = []
    for a, b in merged:
        s, e = float(t[a]), float(t[b] + 1 / fps)
        if e - s < min_gap:
            continue
        snapped = {}
        for name, val in (("start", s), ("end", e)):
            if beats:
                nb = min(beats, key=lambda x: abs(x - val))
                if abs(nb - val) <= 0.15:
                    snapped[name] = nb
        s2, e2 = snapped.get("start", s), snapped.get("end", e)
        kind = "quiet" if quiet[a:b + 1].mean() >= 0.5 else "sparse"
        out.append({"start_s": round(s2, 2), "end_s": round(e2, 2), "dur_s": round(e2 - s2, 2), "kind": kind,
                    "depth_db": round(float((local[a:b + 1] - db[a:b + 1]).mean()), 1),
                    "start_on_beat": "start" in snapped, "end_on_beat": "end" in snapped})
    curve = {"t": t, "db": db, "local": local}
    return out, curve


def place(lines: list[dict], gaps: list[dict], pad: float, within: float, t0: float) -> tuple[list[dict], list[dict]]:
    """In spoken order. A line may wait at most `within` s after the previous line (or the music start) for a gap that
    holds it; otherwise it is marked to go under the music, and the cursor moves on by its length as if spoken there."""
    placed, missed, after = [], [], t0
    for ln in lines:
        need = ln["dur_s"] + pad
        for g in gaps:
            s = max(g["start_s"], after)
            if s - after > within:
                break
            if g["end_s"] - s >= need:
                placed.append({**ln, "start_s": round(s + pad / 2, 2), "end_s": round(s + pad / 2 + ln["dur_s"], 2), "gap_start_s": g["start_s"]})
                after = s + need
                break
        else:
            missed.append({**ln, "at_s": round(after, 2)})
            after += need
            continue
        if not placed or placed[-1]["id"] != ln["id"]:
            missed.append({**ln, "at_s": round(after, 2)})
            after += need
    return placed, missed


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("music", type=Path)
    ap.add_argument("--beats", type=Path, help="beats.json from gemini_audio_and_beat_analyzer.py (snaps gap edges to beats)")
    ap.add_argument("--start", type=float, default=0.0, help="music time where the reel's music starts")
    ap.add_argument("--end", type=float, help="music time where it ends")
    ap.add_argument("--drop", type=float, default=6.0, help="dB under the local level that counts as a gap (default 6)")
    ap.add_argument("--min-gap", type=float, default=0.6, help="shortest useful gap in seconds (default 0.6)")
    ap.add_argument("--lines", type=Path, help="vo_manifest.json from vo_render.py (uses id and dur_s, in order)")
    ap.add_argument("--line", action="append", default=[], help="id:seconds, repeatable, in spoken order")
    ap.add_argument("--pad", type=float, default=0.15, help="breathing room around a placed line (default 0.15 s)")
    ap.add_argument("--within", type=float, default=4.0, help="longest a line may wait for a gap after the previous line (default 4 s)")
    ap.add_argument("-o", "--out", type=Path, required=True)
    a = ap.parse_args()

    import librosa
    y, _ = librosa.load(str(a.music), sr=SR, mono=True, offset=a.start, duration=(a.end - a.start) if a.end else None)
    beats = [b for b in load_beats(a.beats) if b >= a.start and (a.end is None or b <= a.end)]
    gaps, curve = find_gaps(y, a.drop, a.min_gap, beats, a.start)

    lines: list[dict] = []
    if a.lines and a.lines.exists():
        lines = [{"id": x["id"], "dur_s": float(x["dur_s"])} for x in json.loads(a.lines.read_text()).get("lines", [])]
    lines += [{"id": s.split(":")[0], "dur_s": float(s.split(":")[1])} for s in a.line]
    placed, missed = place(lines, gaps, a.pad, a.within, a.start) if lines else ([], [])

    a.out.mkdir(parents=True, exist_ok=True)
    res = {"music": str(a.music), "window_s": [a.start, a.end or round(a.start + len(y) / SR, 2)], "drop_db": a.drop,
           "gaps": gaps, "total_gap_s": round(sum(g["dur_s"] for g in gaps), 2), "placed": placed, "unplaced": missed}
    (a.out / "music_gaps.json").write_text(json.dumps(res, indent=1))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(14, 3.2), dpi=110)
    ax.plot(curve["t"], curve["db"], lw=0.8, color="#333", label="loudness (0.35 s)")
    ax.plot(curve["t"], curve["local"] - a.drop, lw=0.8, ls="--", color="#999", label=f"local level − {a.drop:g} dB")
    for g in gaps:
        ax.axvspan(g["start_s"], g["end_s"], color="#7fc97f" if g["kind"] == "quiet" else "#beaed4", alpha=0.45)
    for b in beats:
        ax.axvline(b, color="#ccc", lw=0.4, zorder=0)
    lo = float(np.min(curve["db"]))
    for p in placed:
        ax.plot([p["start_s"], p["end_s"]], [lo + 2, lo + 2], lw=5, color="#d95f02", solid_capstyle="butt")
        ax.text(p["start_s"], lo + 3.5, p["id"], fontsize=7, color="#d95f02")
    ax.set_xlabel("music time (s)"); ax.set_ylabel("dB"); ax.legend(loc="upper right", fontsize=7)
    ax.set_title(f"{a.music.name}: {len(gaps)} gaps ({res['total_gap_s']} s); green quiet, purple sparse; orange = placed lines", fontsize=9)
    fig.tight_layout(); fig.savefig(a.out / "music_gaps.png"); plt.close(fig)

    print(f"{len(gaps)} gaps, {res['total_gap_s']} s in all")
    for g in gaps:
        print(f"  {g['start_s']:7.2f}–{g['end_s']:7.2f}  {g['dur_s']:5.2f} s  {g['kind']:6s}  −{g['depth_db']} dB"
              f"{'  on beat' if g['start_on_beat'] else ''}")
    if lines:
        for p in placed:
            print(f"  line {p['id']:8s} {p['start_s']:7.2f}–{p['end_s']:7.2f}  in a gap")
        for m in missed:
            print(f"  line {m['id']:8s} ~{m['at_s']:7.2f}            under the music (duck −18…−22 dB) or shorten")
        print(f"placed {len(placed)}/{len(lines)} lines in gaps")
    print(f"wrote {a.out / 'music_gaps.json'}")


if __name__ == "__main__":
    main()
