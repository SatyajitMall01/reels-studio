#!/usr/bin/env python3
"""v3: the picture sets the pace and the narration fits into it (director, 2026-12-01: "the audio should fit the video
… take the natural pace of the video, look at Men Sit Alone, then fit the audio into it").

1. Picture first: ten shots at Men Sit Alone's pace (its v5 cut: 12 shots, median 2.37 s, 1.6–4.4 s), each inside its
   clip's measured steady window. Same shots, src-ins, framing and rules as the approved EDL v1b.
2. The voice (picked takes, used as spoken) is split only where the speaker already pauses: the list after each "pe",
   L4 at its comma, L5 between "maine" and "camera"; each split is checked by transcribing both pieces.
3. Each piece enters `ENTRY` s after its shot's cut (the picture lands first, then the word that names it) and must end
   ≥ 0.25 s before the next cut. A subtitle per piece, from its first word to the cut.
Writes audio/vo/voxcpm/<V>/pieces/*.wav + manifest, analysis/radio_v3<V>.json (for assemble_v3.py) and
analysis/edl_v3<V>.json.

Usage: .venv/bin/python projects/voice-led-pilot/tools/fit_to_picture.py <V> <music.wav> <music_gain_db>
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

# (shot name, length s, src_in) — picture first, Men Sit Alone's pace
PICTURE = [("01_C083", 4.20, 0.30), ("02_C087", 2.20, 0.50), ("03_C090", 2.00, 0.20), ("04_C095", 2.32, 2.00),
           ("05_C073", 3.60, 4.60), ("06_C094", 2.28, 0.30), ("07_C092", 1.80, 0.06), ("08_C077", 2.20, 1.90),
           ("09_C066", 2.60, 1.00), ("10_C082", 4.60, 0.00)]
# (piece id, source line, (first word index, last word index) in that line's Whisper words or None = whole line,
#  shot it sits in, entry s after the cut, subtitle)
PIECES = [("L1", "L1", None, "01_C083", 0.24, "Ek hafte tak maine akele baithe\naadmiyon ko film kiya."),
          ("L2a", "L2", (0, 1), "02_C087", 0.36, "Footpath pe,"),
          ("L2b", "L2", (2, 3), "03_C090", 0.32, "Scooter pe,"),
          ("L2c", "L2", (4, 5), "04_C095", 0.36, "Dukaan mein."),
          ("L3", "L3", None, "05_C073", 0.36, "Koi kuch kehta nahi.\nBas baithe rehte hain."),
          ("L4a", "L4", (0, 3), "06_C094", 0.32, "Duniya bhaagti rehti hai,"),
          ("L4b", "L4", (4, 7), "07_C092", 0.16, "woh ruke rehte hain."),
          ("L5a", "L5", (0, 1), "08_C077", 0.40, "Phir maine…"),
          ("L5b", "L5", (2, 4), "09_C066", 0.32, "camera neeche kiya."),
          ("L6", "L6", None, "10_C082", 0.44, "Main bhi unmein se ek hoon.")]


PIECES_BY_VERSION = {"Lr": [
    ("L1", "L1", None, "01_C083", 0.24, "Ek hafte tak… maine akele baithe\naadmiyon ko film kiya."),
    ("L2a", "L2", "P0", "02_C087", 0.36, "Footpath pe…"),
    ("L2b", "L2", "P1", "03_C090", 0.32, "Scooter pe…"),
    ("L2c", "L2", "P2", "04_C095", 0.36, "Dukaan mein."),
    ("L3", "L3", None, "05_C073", 0.36, "Koi kuch kehta nahi.\nBas baithe rehte hain."),
    ("L4a", "L4a", None, "06_C094", 0.32, "Duniya bhaagti rehti hai,"),
    ("L4b", "L4b", None, "07_C092", 0.12, "woh ruke… rehte hain."),
    ("L5a", "L5a", None, "08_C077", 0.40, "Phir maine…"),
    ("L5b", "L5b", None, "09_C066", 0.32, "camera neeche kiya."),
    ("L6", "L6", None, "10_C082", 0.52, "Main bhi unmein se ek hoon.")]}


def words(tr: Path) -> list[dict]:
    d = json.loads(tr.read_text())
    w = d.get("words") or [x for s in d.get("segments", []) for x in s.get("words", [])]
    return [{"s": float(x["start"]), "e": float(x["end"]), "w": (x.get("text") or x.get("word", "")).strip()}
            for x in w if x.get("type", "word") == "word"]


def transcribe(wav: Path, d: Path) -> str:
    subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "scripts/transcribe_local.py"), str(wav), "--edit-dir", str(d),
                    "--language", "hi", "--model", "large-v3-turbo", "--force"], capture_output=True)
    return " ".join(w["w"] for w in words(d / "transcripts" / f"{wav.stem}.json"))


def quietest(y: np.ndarray, sr: int, a: float, b: float) -> int:
    h = int(sr * 0.005)
    ia, ib = max(1, int(a * sr) // h), min(len(y) // h - 2, int(b * sr) // h)
    if ib <= ia:
        return int((a + b) / 2 * sr)
    db = np.array([np.sqrt(np.mean(y[i * h:(i + 4) * h] ** 2)) for i in range(ia, ib)])
    return (ia + int(np.argmin(db))) * h


def snap(t: float) -> float:
    return round(round(t / F) * F, 2)


def main() -> None:
    V, music, gain_db = sys.argv[1], sys.argv[2], float(sys.argv[3])
    vd = REEL / "audio" / "vo" / "voxcpm" / V
    lines_dir = vd / "lines"
    pdir = vd / "pieces"
    pdir.mkdir(exist_ok=True)
    # cut times
    cuts, t = {}, 0.0
    for name, length, _ in PICTURE:
        cuts[name] = (round(t, 2), round(t + length, 2))
        t += length
    runtime = round(t, 2)
    man, place, report = [], {}, []
    split_cache: dict[str, tuple[np.ndarray, int, list[dict]]] = {}
    pieces = PIECES_BY_VERSION.get(V, PIECES)
    for pid, lid, span, shot, entry, sub in pieces:
        if lid not in split_cache:
            y, sr = sf.read(lines_dir / f"{lid}.wav")
            y = y.mean(axis=1) if y.ndim > 1 else y
            split_cache[lid] = (y, sr, words(lines_dir / "transcripts" / f"{lid}.json"))
        y, sr, ws = split_cache[lid]
        if span is None:
            seg = y.copy()
        elif isinstance(span, str):   # "P<k>": the k-th piece between the line's two longest pauses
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
            runs = sorted(sorted(runs, key=lambda r: r[1] - r[0], reverse=True)[:2])
            mids = [0] + [int((a + b) / 2 * h) for a, b in runs] + [len(y)]
            k = int(span[1])
            seg = y[mids[k]:mids[k + 1]].copy()
            fi, fo = int(0.008 * sr), int(0.06 * sr)
            if k > 0:
                seg[:fi] *= np.linspace(0, 1, fi)
            if k < 2:
                seg[-fo:] *= np.linspace(1, 0, fo)
        else:
            i0, i1 = span
            a = 0 if i0 == 0 else quietest(y, sr, ws[i0 - 1]["e"] - 0.10, ws[i0]["s"] + 0.10)
            b = len(y) if i1 >= len(ws) - 1 else quietest(y, sr, ws[i1]["e"] - 0.10, ws[i1 + 1]["s"] + 0.10)
            seg = y[a:b].copy()
            fi, fo = int(0.008 * sr), int(0.06 * sr)
            if i0 > 0:
                seg[:fi] *= np.linspace(0, 1, fi)
            if i1 < len(ws) - 1:
                seg[-fo:] *= np.linspace(1, 0, fo)
        out = pdir / f"{pid}.wav"
        sf.write(out, seg, sr, subtype="PCM_24")
        heard = transcribe(out, pdir)
        c0, c1 = cuts[shot]
        start = round(c0 + entry, 3)
        end = start + len(seg) / sr
        room = c1 - end
        place[pid] = start
        man.append({"id": pid, "file": str(out.relative_to(ROOT)), "dur_s": round(len(seg) / sr, 3), "from": lid, "sub": sub,
                    "voice_rights": "consented: the voice owner (name in consent/), consent/Voice Cloning Consent Form.docx",
                    "engine": "voxcpm2", "use": "noncommercial"})
        report.append((pid, shot, start, end, room, heard))
        flag = "" if room >= 0.2 else "  ← RUNS INTO THE NEXT SHOT"
        print(f"{pid:4s} in {shot}: {start:6.2f}–{end:6.2f} (room to the cut {room:+.2f} s){flag} | {heard}")
    (vd / "pieces_manifest.json").write_text(json.dumps({"source": "tools/fit_to_picture.py", "lines": man}, ensure_ascii=False, indent=1))
    radio = {"version": f"v3{V}", "music": str(Path(music).relative_to(REEL)) if Path(music).is_absolute() else music.replace("projects/voice-led-pilot/", ""),
             "music_gain": round(10 ** (gain_db / 20), 3), "end_s": runtime, "music_fade_s": 0.4,
             "vo_manifest": str((vd / "pieces_manifest.json").relative_to(REEL)), "place": place, "breaths": [], "room_tone_dbfs": -66,
             "vo_chain": "highpass=f=75:poles=2,equalizer=f=420:t=q:w=1.2:g=-2,acompressor=threshold=-26dB:ratio=3:attack=8:release=160:knee=4:makeup=3",
             "card_subtitle": "Picture first (Men Sit Alone's pace) · narration fitted into the shots"}
    (REEL / "analysis" / f"radio_v3{V}.json").write_text(json.dumps(radio, ensure_ascii=False, indent=1))
    # EDL v3
    base = {s["name"]: s for s in json.loads((REEL / "analysis" / "edl_v1b.json").read_text())["shots"]}
    shots = []
    for name, length, src in PICTURE:
        s = dict(base[name])
        s["start"], s["end"], s["src_in"] = cuts[name][0], cuts[name][1], src
        if name == "10_C082":
            s["fade_out"] = 10
        shots.append(s)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from build_edl_v1b import subtitle
    ov = REEL / "renders" / "overlays" / f"subs_v3{V}"
    ov.mkdir(parents=True, exist_ok=True)
    overlays = [{"file": "projects/voice-led-pilot/renders/overlays/letterbox.png", "start": 0.0, "end": runtime}]
    for k, (pid, lid, span, shot, entry, sub) in enumerate(pieces):
        p = ov / f"{pid}.png"
        subtitle(sub, p)
        a = snap(place[pid] + 0.04)
        b = cuts[shot][1] if shot != "10_C082" else snap(place[pid] + [m for m in man if m["id"] == pid][0]["dur_s"] + 1.2)
        overlays.append({"file": str(p.relative_to(ROOT)), "start": a, "end": b})
    edl = {"fps": FPS, "runtime": runtime, "shots": shots, "overlays": overlays,
           "audio": [{"file": f"projects/voice-led-pilot/renders/previews/voice-led-pilot_radio_v3{V}.wav", "start": 0.0, "in": 0.0, "gain_db": 0.0, "fade_in": 0, "fade_out": 0.0}],
           "note": "v3: picture first at Men Sit Alone's pace; narration fitted into the shots (voice stem from assemble_v3.py includes the bed)"}
    (REEL / "analysis" / f"edl_v3{V}.json").write_text(json.dumps(edl, ensure_ascii=False, indent=1))
    print(f"runtime {runtime} s; shots {[round(b - a, 2) for a, b in cuts.values()]}")


if __name__ == "__main__":
    main()
