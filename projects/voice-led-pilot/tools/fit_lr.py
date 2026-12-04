#!/usr/bin/env python3
"""Round 10 layout: the review's slower, directed pieces (version Lr) placed in the picture. The picture still leads
(natural holds, each inside its steady window), with holds lengthened where the slower voice needs room; cuts land on
words, never inside a pause:
  C092 (the old man, still) carries "woh ruke…"; the cut to the empty park path (C077) lands on "rehte"; C077 then holds
  "rehte hain", a pause, and "Phir maine…"; the POV lands on "camera".
Reads the pieces fit_to_picture.py made (audio/vo/voxcpm/Lr/pieces_manifest.json + transcripts).
Writes analysis/radio_v3Lr.json and analysis/edl_v3Lr.json (+ subtitles).
Usage: .venv/bin/python projects/voice-led-pilot/tools/fit_lr.py <music.wav> <music_gain_db>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
F = 0.04
LEAD = 0.07   # each piece starts 70 ms before its first word (voxcpm_pick.py trim)


def snap(t: float) -> float:
    return round(round(t / F) * F, 2)


def speech_end(p: Path) -> float:
    y, sr = sf.read(p)
    y = y if y.ndim == 1 else y.mean(axis=1)
    h = int(sr * 0.01)
    db = np.array([20 * np.log10(max(np.sqrt(np.mean(y[i * h:(i + 1) * h] ** 2)), 1e-9)) for i in range(len(y) // h)])
    return float(np.where(db > np.percentile(db, 90) - 35)[0][-1] / 100)


def onset_after_pause(p: Path) -> float:
    """Where speech resumes after the piece's longest internal pause (≥ 0.2 s)."""
    y, sr = sf.read(p)
    y = y if y.ndim == 1 else y.mean(axis=1)
    h = int(sr * 0.01)
    db = np.array([20 * np.log10(max(np.sqrt(np.mean(y[i * h:(i + 1) * h] ** 2)), 1e-9)) for i in range(len(y) // h)])
    thr = np.percentile(db, 90) - 30
    act = np.where(db > thr)[0]
    runs, s0 = [], None
    for i in range(act[0], act[-1]):
        if db[i] < thr and s0 is None:
            s0 = i
        if db[i] >= thr and s0 is not None:
            runs.append((s0, i)); s0 = None
    a, b = max(runs, key=lambda r: r[1] - r[0])
    return b / 100


def word_onset(piece_id: str, word: str) -> float:
    d = json.loads((REEL / "audio/vo/voxcpm/Lr/pieces/transcripts" / f"{piece_id}.json").read_text())
    w = d.get("words") or [x for s in d.get("segments", []) for x in s.get("words", [])]
    for x in w:
        if (x.get("text") or x.get("word", "")).strip().startswith(word):
            return float(x["start"])
    raise SystemExit(f"{piece_id}: no '{word}'")


def main() -> None:
    music, gain_db = sys.argv[1], float(sys.argv[2])
    man = json.loads((REEL / "audio/vo/voxcpm/Lr/pieces_manifest.json").read_text())
    P = {x["id"]: x for x in man["lines"]}
    end_of = {k: speech_end(ROOT / v["file"]) for k, v in P.items()}
    place, shots = {}, []
    t = 0.0

    def shot(name, length, src):
        nonlocal t
        shots.append((name, round(t, 2), round(t + length, 2), src))
        t = round(t + length, 2)

    def put(pid, at):
        place[pid] = round(at, 3)

    # 1–4: as p3/p4 (accepted pace)
    put("L1", 0.24); shot("01_C083", 4.20, 0.30)
    put("L2a", t + 0.36); shot("02_C087", 2.20, 0.50)
    put("L2b", t + 0.32); shot("03_C090", 2.00, 0.20)
    put("L2c", t + 0.36); shot("04_C095", 2.32, 2.00)
    # 5: L3, the hold sized to the line (+0.3 s of air)
    put("L3", t + 0.36)
    shot("05_C073", snap(0.36 + end_of["L3"] + 0.32), 4.30)
    # 6: L4a quick
    put("L4a", t + 0.32)
    shot("06_C094", snap(0.32 + end_of["L4a"] + 0.30), 0.30)
    # 7: the old man carries "woh ruke…"; cut on "rehte"
    l4b = t + 0.12
    put("L4b", l4b)
    rehte = l4b + onset_after_pause(ROOT / P["L4b"]["file"])   # the waveform: speech resumes after the held pause
    shot("07_C092", snap(rehte - F - t), 0.06)
    # 8: the empty path holds "rehte hain", a pause, then "Phir maine…"
    l5a = l4b + end_of["L4b"] + 0.70
    put("L5a", l5a)
    cut9 = snap(l5a + end_of["L5a"] + 0.60)
    shot("08_C077", round(cut9 - t, 2), 1.00)
    # 9: the POV lands on "camera"
    put("L5b", t + 0.32); shot("09_C066", 2.60, 1.00)
    # 10: the payoff, quiet and close, then the hold
    put("L6", t + 0.52)
    shot("10_C082", snap(min(0.52 + end_of["L6"] + 2.9, 30.04 - t)), 0.00)
    runtime = t
    for name, a, b, _ in shots:
        print(f"{name:8s} {a:6.2f}–{b:6.2f} ({b - a:.2f} s)")
    for pid, at in place.items():
        print(f"  {pid:4s} at {at:6.2f}, speech to {at + end_of[pid]:6.2f}")
    print("runtime", runtime)
    radio = {"version": "v3Lr", "music": music.replace("projects/voice-led-pilot/", ""), "music_gain": round(10 ** (gain_db / 20), 3),
             "music_dip": {"at": round(place["L5a"] - 0.4, 2), "db": -8, "ramp": 0.8}, "end_s": runtime, "music_fade_s": 0.6,
             "vo_manifest": "audio/vo/voxcpm/Lr/pieces_manifest.json", "place": place, "breaths": [], "room_tone_dbfs": -66,
             "vo_chain": "highpass=f=75:poles=2,equalizer=f=420:t=q:w=1.2:g=-2,acompressor=threshold=-26dB:ratio=3:attack=8:release=160:knee=4:makeup=3",
             "card_subtitle": "Review fixes: separate pieces, quieter confession, ambience, music dip"}
    (REEL / "analysis/radio_v3Lr.json").write_text(json.dumps(radio, ensure_ascii=False, indent=1))
    base = {s["name"]: s for s in json.loads((REEL / "analysis/edl_v1b.json").read_text())["shots"]}
    eshots = []
    for name, a, b, src in shots:
        s = dict(base[name]); s["start"], s["end"], s["src_in"] = a, b, src
        if name == "10_C082":
            s["fade_out"] = 15
        eshots.append(s)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from build_edl_v1b import subtitle
    ov = REEL / "renders/overlays/subs_v3Lr"
    ov.mkdir(parents=True, exist_ok=True)
    cuts = {name: (a, b) for name, a, b, _ in shots}
    SUBS = [("L1", "Ek hafte tak… maine akele baithe\naadmiyon ko film kiya.", None, cuts["01_C083"][1]),
            ("L2a", "Footpath pe…", None, cuts["02_C087"][1]), ("L2b", "Scooter pe…", None, cuts["03_C090"][1]),
            ("L2c", "Dukaan mein.", None, cuts["04_C095"][1]),
            ("L3", "Koi kuch kehta nahi.\nBas baithe rehte hain.", None, cuts["05_C073"][1]),
            ("L4a", "Duniya bhaagti rehti hai,", None, cuts["06_C094"][1]),
            ("L4b", "woh ruke…", None, cuts["07_C092"][1]),
            ("L4b2", "rehte hain.", cuts["08_C077"][0], round(place["L5a"] - 0.2, 2)),
            ("L5a", "Phir maine…", None, cuts["08_C077"][1]),
            ("L5b", "camera neeche kiya.", None, cuts["09_C066"][1]),
            ("L6", "Main bhi unmein se ek hoon.", None, snap(place["L6"] + end_of["L6"] + 1.2))]
    overlays = [{"file": "projects/voice-led-pilot/renders/overlays/letterbox.png", "start": 0.0, "end": runtime}]
    for sid, txt, a, b in SUBS:
        p = ov / f"{sid}.png"
        subtitle(txt, p)
        start = a if a is not None else snap(place[sid] + LEAD)
        overlays.append({"file": str(p.relative_to(ROOT)), "start": start, "end": b})
    edl = {"fps": 25, "runtime": runtime, "shots": eshots, "overlays": overlays,
           "audio": [{"file": "projects/voice-led-pilot/renders/previews/voice-led-pilot_radio_v3Lr.wav", "start": 0.0, "in": 0.0, "gain_db": 0.0, "fade_in": 0, "fade_out": 0.0}],
           "note": "v3Lr: the review's pieces in the picture; ambience per shot added by tools/ambience.py"}
    (REEL / "analysis/edl_v3Lr.json").write_text(json.dumps(edl, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
