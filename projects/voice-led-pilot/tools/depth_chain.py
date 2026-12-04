#!/usr/bin/env python3
"""Round 9 (director: "more character and depth in the voice"): a gentle, natural depth chain on each voice piece,
before placement. Runs with VoiceStudio's Python (pedalboard):
  - warmth: low shelf +2 dB at 160 Hz (chest, proximity);
  - softer edge: −1.5 dB bell at 3.2 kHz (Q 0.9);
  - a short, quiet room: Reverb room_size 0.14, damping 0.65, wet 0.045 (≈ −27 dB), dry 1.0, mono; the tail is kept
    (0.45 s appended) so phrase ends decay into a room rather than stopping.
Nothing in time or pitch changes. Usage:
  "$HOME/Library/Application Support/VoiceStudio/runtime/project/.venv/bin/python" -I projects/voice-led-pilot/tools/depth_chain.py <pieces_manifest.json> <out_manifest.json>
"""
import json
import sys
from pathlib import Path

import numpy as np
import pedalboard
import soundfile as sf

ROOT = Path(__file__).resolve().parents[3]
src, dst = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
man = json.loads(src.read_text())
board = pedalboard.Pedalboard([
    pedalboard.LowShelfFilter(cutoff_frequency_hz=160, gain_db=2.0, q=0.7),
    pedalboard.PeakFilter(cutoff_frequency_hz=3200, gain_db=-1.5, q=0.9),
    pedalboard.Reverb(room_size=0.14, damping=0.65, wet_level=0.045, dry_level=1.0, width=0.0),
])
outdir = dst.parent / "pieces_depth"
outdir.mkdir(exist_ok=True)
for ln in man["lines"]:
    y, sr = sf.read(ROOT / ln["file"], dtype="float32")
    y = y if y.ndim == 1 else y.mean(axis=1)
    y = np.concatenate([y, np.zeros(int(0.45 * sr), np.float32)])
    z = board(y[np.newaxis, :], sr)[0]
    z *= np.max(np.abs(y)) / max(np.max(np.abs(z)), 1e-9)
    out = outdir / Path(ln["file"]).name
    sf.write(out, z, sr, subtype="PCM_24")
    # keep the transcripts next to the processed file (assemble_v3 reads word times from there)
    tr_src = (ROOT / ln["file"]).parent / "transcripts" / (Path(ln["file"]).stem + ".json")
    if tr_src.exists():
        (outdir / "transcripts").mkdir(exist_ok=True)
        (outdir / "transcripts" / tr_src.name).write_text(tr_src.read_text())
    ln["file"] = str(out.relative_to(ROOT))
    ln["dur_s"] = round(len(z) / sr, 3)
    ln["processing"] = "depth chain: +2 dB @160 Hz, −1.5 dB @3.2 kHz, room 4.5 % wet"
dst.write_text(json.dumps(man, ensure_ascii=False, indent=1))
print(f"{len(man['lines'])} pieces → {outdir}")
