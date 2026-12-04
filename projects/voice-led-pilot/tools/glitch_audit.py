#!/usr/bin/env python3
"""Why v3 sounds worse than v2 (director, 2026-12-01: "hiccupy, glitchy, the pauses are not natural, it is not how
people speak"). Measures, per file:
  hard_edges      speech starting or stopping faster than a voice does: a ≥ 30 dB level change inside 15 ms
                  (natural word ends decay over 50–150 ms)
  cuts_in_line    silences ≥ 0.2 s inside a line (between its first and last word)
  pitch_warble    voiced frames where F0 jumps ≥ 1.5 semitones in 10 ms (processing warble), per second of voice
  flux_spikes     spectral-flux spikes ≥ 6 σ inside voiced speech, per second (clicks, phasey joins)
Usage: .venv/bin/python projects/voice-led-pilot/tools/glitch_audit.py name=wav [name=wav …]
"""
from __future__ import annotations

import sys

import librosa
import numpy as np
import soundfile as sf


def audit(path: str) -> dict:
    y, sr = sf.read(path)
    if y.ndim > 1:
        y = y.mean(axis=1)
    y = librosa.resample(y, orig_sr=sr, target_sr=24000)
    sr = 24000
    h = int(sr * 0.005)
    n = len(y) // h
    db = np.array([20 * np.log10(max(np.sqrt(np.mean(y[i * h:(i + 1) * h] ** 2)), 1e-7)) for i in range(n)])
    speak = np.percentile(db, 90)
    voiced_lvl = db > speak - 25
    edges = 0
    for i in range(3, n):
        if abs(db[i] - db[i - 3]) >= 30 and max(db[i], db[i - 3]) > speak - 15:
            edges += 1
    # collapse runs
    # silences inside speech spans (a span = speech separated by >= 0.6 s, i.e. one line)
    act = np.where(voiced_lvl)[0]
    spans, s0, last = [], None, None
    for i in act:
        if s0 is None:
            s0 = i
        elif i - last > int(0.6 / 0.005):
            spans.append((s0, last)); s0 = i
        last = i
    if s0 is not None:
        spans.append((s0, last))
    cuts = 0
    for a, b in spans:
        q = ~voiced_lvl[a:b]
        run = 0
        for v in q:
            if v:
                run += 1
            else:
                if run * 0.005 >= 0.2:
                    cuts += 1
                run = 0
    hop = 240
    f0, vf, _ = librosa.pyin(y, fmin=65, fmax=300, sr=sr, frame_length=1024, hop_length=hop)
    st = 12 * np.log2(f0 / np.nanmedian(f0[vf]))
    d = np.abs(np.diff(st))
    both = vf[1:] & vf[:-1]
    warble = int(np.sum((d >= 1.5) & both))
    voiced_s = np.sum(vf) * hop / sr
    S = np.abs(librosa.stft(y, n_fft=512, hop_length=120))
    flux = np.sqrt(np.sum(np.diff(S, axis=1).clip(min=0) ** 2, axis=0))
    fr_db = librosa.amplitude_to_db(S.sum(axis=0) + 1e-9)[1:]
    sp = fr_db > np.percentile(fr_db, 40)
    z = (flux - np.median(flux[sp])) / (np.std(flux[sp]) + 1e-9)
    spikes = int(np.sum((z > 6) & sp))
    return {"hard_edges": edges, "lines": len(spans), "cuts_in_line": cuts,
            "pitch_warble_per_s": round(warble / max(voiced_s, 0.1), 2), "flux_spikes_per_s": round(spikes / max(voiced_s, 0.1), 2),
            "voiced_s": round(float(voiced_s), 1)}


if __name__ == "__main__":
    for it in sys.argv[1:]:
        name, p = it.split("=", 1)
        print(name, audit(p))
