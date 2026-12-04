#!/usr/bin/env python3
"""How the voice sits in the reel: saved voiceover reels vs ours (director, 2026-12-01: "compare the video with the
voiceover videos I saved on Instagram; it still doesn't come out clean and natural").

Per reel, from its demucs stems (vocals = the voice, plus any singing; no_vocals = the music bed):
  voice_over_music_lu   loudness of the voice minus the music, during the spoken words (LU)
  singing_under_voice   share of the time between spoken phrases where the vocals stem still has a voice
                        (a sung song under the VO; our guide is sung almost throughout)
  music_level_lufs      the bed's integrated loudness
  gap_floor_db          the voice stem's level in pauses, under its speaking level (room / breath; −60 = dead)
  tail_ms               how long a phrase end takes to fall 30 dB (natural decay, room, reverb)
  low_mid_db            voice energy 100–300 Hz vs 1–3 kHz (warmth / proximity)
  air_db                voice energy 5–10 kHz vs 1–3 kHz (breath, air, sibilance)
  hnr_db                harmonics-to-noise ratio on voiced frames (very clean synthetic voices run high)
Usage: .venv/bin/python projects/voice-led-pilot/tools/vo_mix_compare.py name=<vocals.wav>:<no_vocals.wav>:<transcript.json> …
"""
from __future__ import annotations

import json
import re
import subprocess
import sys

import librosa
import numpy as np


def lufs_of(y: np.ndarray, sr: int) -> float:
    import tempfile, soundfile as sf
    with tempfile.NamedTemporaryFile(suffix=".wav") as t:
        sf.write(t.name, y, sr)
        err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", t.name, "-af", "ebur128", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(m[-1]) if m else float("nan")


def words(tr: str) -> list[tuple[float, float]]:
    d = json.load(open(tr))
    w = d.get("words") or [x for s in d.get("segments", []) for x in s.get("words", [])]
    return [(float(x["start"]), float(x["end"])) for x in w if x.get("type", "word") == "word"]


def band(S, freqs, lo, hi):
    return float(np.mean(S[(freqs >= lo) & (freqs < hi)]))


def measure(voc: str, mus: str, tr: str) -> dict:
    sr = 24000
    v, _ = librosa.load(voc, sr=sr, mono=True)
    m, _ = librosa.load(mus, sr=sr, mono=True)
    n = min(len(v), len(m))
    v, m = v[:n], m[:n]
    ws = words(tr)
    # spoken spans (merge words closer than 0.25 s)
    spans = []
    for a, b in ws:
        if spans and a - spans[-1][1] < 0.25:
            spans[-1][1] = max(spans[-1][1], b)
        else:
            spans.append([a, b])
    mask = np.zeros(n, bool)
    for a, b in spans:
        mask[int(a * sr):int(b * sr)] = True
    vo_l = lufs_of(v[mask], sr)
    mu_l = lufs_of(m[mask], sr)
    hop = int(sr * 0.01)
    db = 20 * np.log10(np.maximum(librosa.feature.rms(y=v, frame_length=hop * 2, hop_length=hop)[0], 1e-7))
    mm = mask[::hop][:len(db)]
    db = db[:len(mm)]
    speak = np.percentile(db[mm], 50) if mm.any() else np.percentile(db, 90)
    gaps = []
    for (a1, b1), (a2, b2) in zip(spans, spans[1:]):
        if a2 - b1 >= 0.4:
            gaps.append((b1 + 0.25, a2 - 0.05))
    gap_db, singing = [], []
    for a, b in gaps:
        seg = db[int(a * 100):int(b * 100)]
        if len(seg):
            gap_db.append(np.median(seg) - speak)
            singing.append(np.mean(seg > speak - 15))
    tails = []
    for a, b in spans:
        i = int(b * 100)
        if i + 60 < len(db):
            ref = np.max(db[max(0, i - 10):i + 1])
            k = next((j for j in range(i, i + 60) if db[j] < ref - 30), None)
            if k is not None:
                tails.append((k - i) * 10)
    S = np.abs(librosa.stft(v, n_fft=2048, hop_length=512))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
    fm = np.zeros(S.shape[1], bool)
    for a, b in spans:
        fm[int(a * sr / 512):int(b * sr / 512)] = True
    Sv = 20 * np.log10(np.maximum(S[:, fm], 1e-9))
    mid = band(Sv, freqs, 1000, 3000)
    hnr = []
    harm = librosa.effects.harmonic(v[mask])
    perc = v[mask] - harm
    if len(harm) > sr:
        hnr = [10 * np.log10(np.mean(harm ** 2) / max(np.mean(perc ** 2), 1e-12))]
    return {"voice_over_music_lu": round(vo_l - mu_l, 1), "music_level_lufs": round(lufs_of(m, sr), 1),
            "singing_under_voice": round(float(np.mean(singing)), 2) if singing else None,
            "gap_floor_db": round(float(np.median(gap_db)), 1) if gap_db else None,
            "tail_ms": int(np.median(tails)) if tails else None,
            "low_mid_db": round(band(Sv, freqs, 100, 300) - mid, 1), "air_db": round(band(Sv, freqs, 5000, 10000) - mid, 1),
            "hnr_db": round(hnr[0], 1) if hnr else None, "spoken_s": round(sum(b - a for a, b in spans), 1)}


if __name__ == "__main__":
    out = {}
    for it in sys.argv[1:]:
        name, rest = it.split("=", 1)
        voc, mus, tr = rest.split(":")
        out[name] = measure(voc, mus, tr)
        print(f"{name:14s} {out[name]}", flush=True)
    prev = json.load(open("projects/voice-led-pilot/analysis/vo_mix_compare.json")) if __import__("os").path.exists("projects/voice-led-pilot/analysis/vo_mix_compare.json") else {}
    prev.update(out)
    json.dump(prev, open("projects/voice-led-pilot/analysis/vo_mix_compare.json", "w"), indent=1, default=float)
