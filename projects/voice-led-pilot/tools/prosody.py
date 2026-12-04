#!/usr/bin/env python3
"""Measure a VO take's prosody so "humanise" notes can be checked by number, not only by ear (voice-led pilot).

Per WAV: duration, median F0 (Hz), pitch movement (F0 p10–p90 in semitones, and the std of F0 in semitones),
the end-of-line fall/rise (last voiced 25 % against the line's median, semitones), and the internal pauses
(silences ≥ 80 ms inside the line).

Usage: .venv/bin/python projects/voice-led-pilot/tools/prosody.py <wav> [<wav> …]
"""
from __future__ import annotations

import sys

import librosa
import numpy as np


def measure(path: str) -> dict:
    y, sr = librosa.load(path, sr=22050, mono=True)
    dur = len(y) / sr
    f0, voiced, _ = librosa.pyin(y, fmin=60, fmax=300, sr=sr, frame_length=1024, hop_length=256)
    f = f0[voiced & ~np.isnan(f0)]
    if len(f) < 5:
        return {"file": path, "dur_s": round(dur, 2), "note": "too little voicing"}
    st = 12 * np.log2(f / np.median(f))
    tail = st[int(len(st) * 0.75):]
    # pauses: RMS below -40 dBFS for >= 80 ms, not at the edges
    hop = 256
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=hop)[0]
    db = 20 * np.log10(np.maximum(rms, 1e-6))
    quiet = db < -40
    pauses, run = [], 0
    for i, q in enumerate(quiet):
        if q:
            run += 1
        else:
            if run and (i - run) > 3 and run * hop / sr >= 0.08:
                pauses.append(round(run * hop / sr, 2))
            run = 0
    return {"file": path.split("/")[-1], "dur_s": round(dur, 2), "f0_med_hz": round(float(np.median(f)), 1),
            "range_st_p10_p90": round(float(np.percentile(st, 90) - np.percentile(st, 10)), 1),
            "std_st": round(float(np.std(st)), 2), "end_st": round(float(np.median(tail)), 1),
            "pauses_s": pauses}


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(measure(p))
