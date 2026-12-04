#!/usr/bin/env python3
"""Measure how a voiceover is delivered, so "modulation and emotional touch" can be compared by number between the
director's saved reels and our generated VO (voice-led pilot). Works on a voice track with the music mostly removed
(VoiceStudio `audio clean`) plus its word-level transcript (scripts/transcribe_local.py).

Per voice:
  pace      words per second of speech (pauses excluded), and how much it changes from phrase to phrase (CV)
  pauses    pauses ≥ 0.15 s inside the speech (energy below the voice's speaking level −28 dB): per 10 s,
            median and longest, share of time
  phrases   words per phrase (a phrase = speech between pauses)
  pitch     overall range (F0 p10–p90, semitones); within-phrase movement (std, st); between-phrase movement
            (std of phrase medians, st: "ups and downs" from line to line); phrase-final shape (last 30 % against
            the phrase median, st: negative = falls); declination (last third − first third of each phrase, st)
  loudness  phrase-to-phrase level std (dB): soft lines against strong lines
  stretch   longest words by seconds per character (held words)

Usage: .venv/bin/python projects/voice-led-pilot/tools/vo_delivery.py <name>=<wav>:<transcript.json> … [-o out.json]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import librosa
import numpy as np


def words_of(tr: Path) -> list[dict]:
    d = json.loads(tr.read_text())
    w = d.get("words") or [x for s in d.get("segments", []) for x in s.get("words", [])]
    return [{"s": float(x["start"]), "e": float(x["end"]), "w": (x.get("text") or x.get("word", "")).strip()}
            for x in w if x.get("type", "word") == "word" and (x.get("text") or x.get("word", "")).strip()]


def measure(wav: Path, tr: Path) -> dict:
    y, sr = librosa.load(str(wav), sr=16000, mono=True)
    hop = 160  # 10 ms
    rms = librosa.feature.rms(y=y, frame_length=640, hop_length=hop)[0]
    db = 20 * np.log10(np.maximum(rms, 1e-6))
    words = words_of(tr)
    if not words:
        return {"note": "no words"}
    t0, t1 = words[0]["s"], words[-1]["e"]
    i0, i1 = int(t0 * 100), min(len(db) - 1, int(t1 * 100))
    speak = np.percentile(db[i0:i1], 80)
    quiet = db < speak - 28
    # pauses inside the speech span
    pauses, run = [], None
    for i in range(i0, i1):
        if quiet[i] and run is None:
            run = i
        if not quiet[i] and run is not None:
            if (i - run) >= 15:
                pauses.append((run / 100, i / 100))
            run = None
    # phrases between pauses; words assigned by midpoint
    bounds = [t0] + [p for a, b in pauses for p in (a, b)] + [t1]
    spans = [(bounds[k], bounds[k + 1]) for k in range(0, len(bounds), 2)]
    phrases = []
    for a, b in spans:
        ws = [w for w in words if a - 0.05 <= (w["s"] + w["e"]) / 2 <= b + 0.05]
        if ws and b - a > 0.15:
            phrases.append({"a": a, "b": b, "words": ws})
    f0, vflag, _ = librosa.pyin(y, fmin=65, fmax=400, sr=sr, frame_length=1024, hop_length=hop)
    f0 = np.where(vflag, f0, np.nan)
    allf = f0[~np.isnan(f0)]
    ref = np.median(allf) if len(allf) else np.nan
    st = 12 * np.log2(f0 / ref)
    ph_med, within, finals, decl, ph_db, rates = [], [], [], [], [], []
    for p in phrases:
        ia, ib = int(p["a"] * 100), int(p["b"] * 100)
        s = st[ia:ib]
        s = s[~np.isnan(s)]
        ph_db.append(float(np.percentile(db[ia:ib], 80)))
        rates.append(len(p["words"]) / max(p["b"] - p["a"], 0.1))
        if len(s) < 8:
            continue
        med = np.median(s)
        ph_med.append(med)
        within.append(np.std(s))
        n = len(s)
        finals.append(np.median(s[int(n * 0.7):]) - med)
        decl.append(np.median(s[int(n * 2 / 3):]) - np.median(s[: max(1, n // 3)]))
    speech_time = sum(p["b"] - p["a"] for p in phrases)
    ptimes = [b - a for a, b in pauses]
    stretch = sorted(((w["e"] - w["s"]) / max(len(w["w"]), 1), w["w"], round(w["e"] - w["s"], 2)) for w in words)[-4:]
    return {
        "dur_speech_span_s": round(t1 - t0, 1),
        "words": len(words),
        "pace_wps": round(len(words) / max(speech_time, 0.1), 2),
        "pace_cv": round(float(np.std(rates) / np.mean(rates)), 2) if rates else None,
        "pauses_per_10s": round(len(pauses) / (t1 - t0) * 10, 1),
        "pause_median_s": round(float(np.median(ptimes)), 2) if ptimes else 0,
        "pause_max_s": round(max(ptimes), 2) if ptimes else 0,
        "pause_share": round(sum(ptimes) / (t1 - t0), 2),
        "words_per_phrase": round(float(np.median([len(p["words"]) for p in phrases])), 1) if phrases else None,
        "pitch_range_st": round(float(np.nanpercentile(st, 90) - np.nanpercentile(st, 10)), 1),
        "within_phrase_std_st": round(float(np.median(within)), 2) if within else None,
        "between_phrase_std_st": round(float(np.std(ph_med)), 2) if ph_med else None,
        "phrase_final_st": round(float(np.median(finals)), 2) if finals else None,
        "falls_share": round(float(np.mean(np.array(finals) < -0.5)), 2) if finals else None,
        "declination_st": round(float(np.median(decl)), 2) if decl else None,
        "phrase_level_std_db": round(float(np.std(ph_db)), 2) if ph_db else None,
        "f0_median_hz": round(float(ref), 1),
        "held_words": [(w, d) for _, w, d in stretch],
        "phrases": [" ".join(w["w"] for w in p["words"]) for p in phrases],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("items", nargs="+")
    ap.add_argument("-o", "--out", type=Path)
    a = ap.parse_args()
    res = {}
    for it in a.items:
        name, rest = it.split("=", 1)
        wav, tr = rest.split(":", 1)
        res[name] = measure(Path(wav), Path(tr))
        r = res[name]
        print(f"{name:8s} pace {r['pace_wps']} w/s (cv {r['pace_cv']}) · pauses {r['pauses_per_10s']}/10s med {r['pause_median_s']} max {r['pause_max_s']} share {r['pause_share']} · "
              f"{r['words_per_phrase']} w/phrase · pitch range {r['pitch_range_st']} st, within {r['within_phrase_std_st']}, between {r['between_phrase_std_st']}, "
              f"final {r['phrase_final_st']} (falls {r['falls_share']}), decl {r['declination_st']} · level std {r['phrase_level_std_db']} dB · F0 {r['f0_median_hz']}")
    if a.out:
        a.out.write_text(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
