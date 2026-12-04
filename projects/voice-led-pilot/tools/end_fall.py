#!/usr/bin/env python3
"""Lay a gentle falling end on a line: over its last `span` seconds of voice, pitch ramps down to −`st` semitones,
formants kept (Rubber Band via pedalboard). Nothing else in the line changes. Runs with VoiceStudio's Python:
  "$HOME/Library/Application Support/VoiceStudio/runtime/project/.venv/bin/python" -I end_fall.py in.wav out.wav 2.0 0.35
"""
import sys

import numpy as np
import pedalboard
import soundfile as sf

src, dst, st, span = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
y, sr = sf.read(src, dtype="float32")
if y.ndim > 1:
    y = y.mean(axis=1)
h = int(sr * 0.005)
db = np.array([20 * np.log10(max(np.sqrt(np.mean(y[i * h:(i + 1) * h] ** 2)), 1e-7)) for i in range(len(y) // h)])
last = np.where(db > np.percentile(db, 90) - 30)[0][-1] * h        # end of the voice
start = max(0, last - int(span * sr))
curve = np.zeros(len(y))
ramp = np.linspace(0, 1, last - start) ** 1.3
curve[start:last] = -st * ramp
curve[last:] = -st
out = pedalboard.time_stretch(y[np.newaxis, :], sr, stretch_factor=1.0, pitch_shift_in_semitones=curve.astype(np.float64),
                              high_quality=True, preserve_formants=True)[0]
sf.write(dst, out, sr, subtype="PCM_24")
print(dst)
