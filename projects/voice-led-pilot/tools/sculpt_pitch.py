#!/usr/bin/env python3
"""Flatten pitch movement inside a phrase and set its median, keeping formants (Rubber Band via pedalboard).
From analysis/vo_research/AI_VOICE_HUMANISATION.md §3.8 (Method 1). Runs with VoiceStudio's bundled Python, which has
pedalboard 0.9.20 (read-only use of that environment):

  "$HOME/Library/Application Support/VoiceStudio/runtime/project/.venv/bin/python" -I \
      projects/voice-led-pilot/tools/sculpt_pitch.py in.wav out.wav <target_median_hz> <alpha> [<keep_end>] [<end_fall_st>]

alpha = share of the movement around the phrase's own slope that is kept (0.35–1.0); the last 25 % of the voiced span
ramps back toward keep_end (default 0.85) so the final fall survives. end_fall_st (optional): over the last 0.45 s of the last phrase,
only 30 % of the movement is kept and a linear fall of that many semitones is laid on top (a statement that settles).
"""
import sys

import librosa
import numpy as np
import pedalboard
import soundfile as sf
from scipy.ndimage import median_filter, uniform_filter1d

src, dst = sys.argv[1], sys.argv[2]
target_hz, alpha = float(sys.argv[3]), float(sys.argv[4])
keep_end = float(sys.argv[5]) if len(sys.argv) > 5 else 0.85
end_fall = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0   # st: write a falling end into the last phrase
y, sr = sf.read(src, dtype="float32")
if y.ndim > 1:
    y = y.mean(axis=1)
hop = int(sr * 0.005)
f0, vf, _ = librosa.pyin(y, fmin=65, fmax=300, sr=sr, frame_length=2048 if sr >= 44100 else 1024, hop_length=hop)
st = 12 * np.log2(f0 / target_hz)
v = vf & np.isfinite(st)
t = np.arange(len(st))
# per phrase: voiced runs separated by >= 0.15 s of unvoiced frames each get their own slope (the phrase arc)
gap = int(0.15 / 0.005)
segs, s0, last = [], None, None
for i in np.where(v)[0]:
    if s0 is None:
        s0 = i
    elif i - last > gap:
        segs.append((s0, last)); s0 = i
    last = i
segs.append((s0, last))
line = np.full(len(st), np.nan)
alp = np.full(len(st), alpha)
for s, e in segs:
    m = v[s:e + 1]
    tt = t[s:e + 1]
    if m.sum() >= 6:
        a, b = np.polyfit(tt[m], st[s:e + 1][m], 1)
    else:
        a, b = 0.0, float(np.nanmedian(st[s:e + 1]))
    line[s:e + 1] = a * tt + b
    edge = s + 0.75 * (e - s)
    alp[s:e + 1] = np.where(tt < edge, alpha, alpha + (keep_end - alpha) * np.clip((tt - edge) / max(e - edge, 1), 0, 1))
dev = st - line
med = np.nanmedian(st[v])          # the whole file's median goes to target_hz
corr = np.where(v & np.isfinite(line), -med - (1 - alp) * dev, np.nan)
if end_fall > 0:
    # the last 0.45 s of the last phrase: keep only 30 % of its own movement (removes a sing-song lift on the final
    # syllable), then lay a linear fall of end_fall semitones over it: the statement settles
    real = [sg for sg in segs if (sg[1] - sg[0]) * 0.005 >= 0.15] or segs   # ignore voiced blips in the tail
    s, e = real[-1]
    st_fall = max(s, e - int(0.45 / 0.005))
    ramp = np.clip((t - st_fall) / max(e - st_fall, 1), 0, 1)
    tail = (t >= st_fall) & (t <= e) & v & np.isfinite(line)
    keep = 0.3 * (1 - ramp)
    corr = np.where(tail, -med - dev + keep * dev - ramp * end_fall, corr)
idx = np.where(np.isfinite(corr))[0]
corr = np.interp(t, idx, corr[idx])
corr = np.clip(uniform_filter1d(median_filter(corr, 9), 7), -4, 4)
per_sample = np.interp(np.arange(len(y)), t * hop, corr).astype(np.float64)
out = pedalboard.time_stretch(y[np.newaxis, :], sr, stretch_factor=1.0, pitch_shift_in_semitones=per_sample,
                              high_quality=True, preserve_formants=True)[0]
sf.write(dst, out, sr, subtype="PCM_24")
print(f"{dst}: median shift {-med:+.2f} st, alpha {alpha}")
