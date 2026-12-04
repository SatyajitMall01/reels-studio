#!/usr/bin/env python3
"""EDL v2: the approved picture plan (EDL v1b, Checkpoint 1) re-cut to a new voice's timing. Same ten shots, framing,
src-ins and rules; every cut and subtitle is re-anchored to its word in the new radio edit:
  cut = 1 frame before the word's onset (Whisper word time refined on the VO stem's waveform: the first rise of
  ≥ 12 dB within −0.30…+0.20 s), snapped to the 25 fps grid; subtitles snap to the cut, else to the grid; held to the next
  subtitle when the gap is < 0.8 s. The payoff shot holds `tail` seconds after the last word, then fades 10 frames.

Usage: .venv/bin/python projects/voice-led-pilot/tools/build_edl_v2.py <radio_lines.json> <vo_stem.wav> <music.wav> <music_gain_db> <out_edl.json> [tail_s]
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
FPS = 25
F = 1 / FPS


def norm(s: str) -> str:
    s = s.replace("़", "").replace("्", "").replace("ँ", "ं").lower()
    return re.sub(r"[।,.…?!\s]", "", s)


ANCHORS = [  # (shot, line, word to cut on: Devanagari or Latin spelling Whisper may use; None = the line's first word)
    ("01_C083", "L1", None), ("02_C087", "L2", None), ("03_C090", "L2", ["स्कूटर", "scooter"]), ("04_C095", "L2", ["दुकान"]),
    ("05_C073", "L3", None), ("06_C094", "L4", None), ("07_C092", "L4", ["वो", "woh", "वह"]), ("08_C077", "L5", None),
    ("09_C066", "L5", ["कैमरा", "camera", "कमरा"]), ("10_C082", "L6", None),
]
SUB_TEXT = [  # (text, line, word or None)
    ("Ek hafte tak maine akele baithe\naadmiyon ko film kiya.", "L1", None),
    ("Footpath pe,", "L2", None), ("Scooter pe,", "L2", ["स्कूटर", "scooter"]), ("Dukaan mein.", "L2", ["दुकान"]),
    ("Koi kuch kehta nahi.", "L3", None), ("Bas baithe rehte hain.", "L3", ["बस"]),
    ("Duniya bhaagti rehti hai,", "L4", None), ("woh ruke rehte hain.", "L4", ["वो", "woh", "वह"]),
    ("Phir maine…", "L5", None), ("camera neeche kiya.", "L5", ["कैमरा", "camera", "कमरा"]),
    ("Main bhi unmein se ek hoon.", "L6", None),
]


def snap(t: float) -> float:
    return round(round(t / F) * F, 2)


def main() -> None:
    lines_p, stem, music, gain_db, out = sys.argv[1:6]
    tail = float(sys.argv[6]) if len(sys.argv) > 6 else 3.0
    L = {l["id"]: l for l in json.loads(Path(lines_p).read_text())["lines"]}
    y, sr = sf.read(stem)
    y = y.mean(axis=1) if y.ndim > 1 else y
    h = int(sr * 0.01)
    db = np.array([20 * np.log10(max(np.sqrt(np.mean(y[i * h:(i + 1) * h] ** 2)), 1e-9)) for i in range(len(y) // h)])

    def onset(t_guess: float) -> float:
        a, b = max(0, int((t_guess - 0.30) * 100)), min(len(db) - 2, int((t_guess + 0.20) * 100))
        for i in range(a + 3, b):
            if db[i] - min(db[max(a, i - 8):i]) >= 12 and db[i] > np.percentile(db, 60):
                return i / 100
        return t_guess

    def word_time(lid: str, word) -> float:
        ws = L[lid]["words"]
        if word is None:
            return onset(L[lid]["start"] + 0.07)
        for w in ws:
            if any(norm(w["w"]).startswith(norm(x)) for x in word):
                return onset(w["t"])
        raise SystemExit(f"{lid}: no word {word} in {[w['w'] for w in ws]}")

    base = json.loads((REEL / "analysis" / "edl_v1b.json").read_text())
    shots = {s["name"]: s for s in base["shots"]}
    cuts = [0.0] + [snap(word_time(lid, w) - F) for name, lid, w in ANCHORS[1:]]
    end = snap(L["L6"]["end"] + tail)
    new = []
    for k, (name, lid, w) in enumerate(ANCHORS):
        s = dict(shots[name])
        s["start"] = cuts[k]
        s["end"] = cuts[k + 1] if k + 1 < len(cuts) else end
        new.append(s)
    subs_t = [snap(word_time(lid, w)) for _, lid, w in SUB_TEXT]
    subs_t = [min(cuts, key=lambda c: abs(c - t)) if min(abs(c - t) for c in cuts) <= 2 * F + 1e-6 else t for t in subs_t]
    overlays = [{"file": base["overlays"][0]["file"], "start": 0.0, "end": end}]
    ov = REEL / "renders" / "overlays" / "subs_v2"
    ov.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from build_edl_v1b import subtitle
    for i, (txt, lid, _) in enumerate(SUB_TEXT):
        a = subs_t[i]
        line_end = snap(L[lid]["end"] + 0.3)
        nxt = subs_t[i + 1] if i + 1 < len(subs_t) else None
        b = nxt if (nxt is not None and nxt - line_end < 0.8) else line_end
        p = ov / f"sub_{i + 1:02d}.png"
        subtitle(txt, p)
        overlays.append({"file": str(p.relative_to(ROOT)), "start": a, "end": max(b, a + 0.4)})
    edl = {"fps": FPS, "runtime": end, "shots": new, "overlays": overlays,
           "audio": [{"file": str(Path(stem).relative_to(ROOT)) if Path(stem).is_absolute() else stem, "start": 0.0, "in": 0.0, "gain_db": 0.0, "fade_in": 0, "fade_out": 0.4},
                     {"file": music, "start": 0.0, "in": 0.0, "gain_db": float(gain_db), "fade_in": 0, "fade_out": 0.4}],
           "note": f"v2: EDL v1b's shots re-cut to {lines_p}; cuts 1 frame before each word's waveform onset"}
    Path(out).write_text(json.dumps(edl, ensure_ascii=False, indent=1))
    for s in new:
        print(f"{s['name']:8s} {s['start']:6.2f}–{s['end']:6.2f} ({s['end'] - s['start']:.2f} s)")
    print("subs", subs_t, "end", end)


if __name__ == "__main__":
    main()
