#!/usr/bin/env python3
"""Round 4: turn the pinned clone-mode takes into the scored VO lines (analysis/vo_research/NARRATION_CRAFT.md §2.5,
AI_VOICE_HUMANISATION.md §3.4–3.9, analysis/vo_study/STUDY.md).

Per line:
  1. pick the take closest to the score: word-perfect (Whisper), F0 near the line's slot in the arc, movement inside
     the phrase near 1.2 st, a falling end, pace in range;
  2. hold the operative word (Hindi focus = length, not loudness): Rubber Band time-stretch of that word only;
  3. sculpt pitch: median to the arc slot, movement scaled toward ~1.2 st, formants kept (tools/sculpt_pitch.py);
  4. set the pauses inside the line at real word boundaries (list breaks after "pe", the sentence gap in L3, the
     comma in L4, after "Phir");
  5. trim: 30 ms before the first word, keep a 200 ms tail with a 100 ms fade (no digital cut-offs);
  6. level and colour by the score (L6 quietest by effort: −2.5 dB and a gentle cut above 3 kHz).
Every edited line is re-transcribed, and each inserted pause is checked by transcribing the audio before it.

Run with VoiceStudio's Python (pedalboard):
  "$HOME/Library/Application Support/VoiceStudio/runtime/project/.venv/bin/python" -I projects/voice-led-pilot/tools/score_lines.py
Writes audio/vo/pinned/lines/<L>.wav, vo_manifest.json, score.json.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np
import pedalboard
import soundfile as sf

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
PIN = REEL / "audio" / "vo" / "pinned"
TAKES = PIN / "takes"
OUT = PIN / "lines"
STUDIO_PY = str(ROOT / ".venv/bin/python")
SCULPT = str(REEL / "tools" / "sculpt_pitch.py")
VSPY = sys.executable
SR = 48000

# the score (NARRATION_CRAFT.md §2.4–2.5), F0 slots on a 110 Hz voice
SCORE = {
    # tempo: duration multiplier on the whole take (clone mode reads ~2.9 w/s; references 3.6–4.0)
    # fall: semitones written into the end of the last phrase (statements settle; the payoff deepest)
    "L1": {"f0": 113, "pace": (2.8, 3.3), "hold": [("अकेले", 1.15)], "gaps": [], "db": 0.0, "tempo": 0.86, "fall": 1.5},
    "L2": {"f0": 112, "pace": (2.8, 3.4), "hold": [], "gaps": [("पे", 0, 0.28), ("पे", 1, 0.34)], "db": -0.5, "tempo": 0.90, "fall": 1.5},
    "L3": {"f0": 110, "pace": (2.8, 3.4), "hold": [("बस", 1.30)], "gaps": [("नहीं", 0, 0.55)], "db": -0.75, "tempo": 0.90, "fall": 1.8},
    "L4": {"f0": 110, "pace": (3.0, 3.6), "hold": [], "gaps": [("है", 0, 0.36)], "db": -0.5, "tempo": 0.92, "fall": 2.0, "alpha_min": 0.65},
    "L5": {"f0": 110, "pace": (2.5, 3.1), "hold": [("फिर", 1.55)], "gaps": [("फिर", 0, 0.50)], "db": -1.0, "tempo": 1.0, "fall": 1.8},
    "L6": {"f0": 105, "pace": (4.0, 6.0), "hold": [], "gaps": [], "db": -2.5, "soft": True, "tempo": 1.15, "fall": 3.0},
}
TARGET_STD = 1.2


def norm(s: str) -> str:
    s = s.replace("़", "").replace("्", "").replace("ँ", "ं")
    return re.sub(r"[।,.…?!\s]", "", s)


def transcribe(wav: Path, edit_dir: Path) -> list[dict]:
    subprocess.run([STUDIO_PY, str(ROOT / "scripts/transcribe_local.py"), str(wav), "--edit-dir", str(edit_dir),
                    "--language", "hi", "--model", "large-v3-turbo", "--force"], capture_output=True)
    d = json.loads((edit_dir / "transcripts" / f"{wav.stem}.json").read_text())
    w = d.get("words") or [x for sg in d.get("segments", []) for x in sg.get("words", [])]
    return [{"s": float(x["start"]), "e": float(x["end"]), "w": (x.get("text") or x.get("word", "")).strip()}
            for x in w if x.get("type", "word") == "word"]


def prosody(y: np.ndarray, sr: int, words: list[dict]) -> dict:
    hop = int(sr * 0.005)
    f0, v, _ = librosa.pyin(y, fmin=65, fmax=300, sr=sr, frame_length=2048, hop_length=hop)
    f = f0[v & np.isfinite(f0)]
    if len(f) < 20:
        return {}
    st = 12 * np.log2(f / np.median(f))
    n = len(st)
    t0, t1 = words[0]["s"], words[-1]["e"]
    return {"f0": float(np.median(f)), "std": float(np.std(st)), "final": float(np.median(st[int(n * .75):])),
            "pace": len(words) / max(t1 - t0, 0.3), "dur": len(y) / sr}


def find_word(words: list[dict], target: str, nth: int = 0) -> int | None:
    k = 0
    for i, w in enumerate(words):
        if norm(w["w"]).startswith(norm(target)) or norm(target) in norm(w["w"]):
            if k == nth:
                return i
            k += 1
    return None


def rms_db(y: np.ndarray, sr: int, hop: float = 0.005) -> np.ndarray:
    h = int(sr * hop)
    n = len(y) // h
    return np.array([20 * np.log10(max(np.sqrt(np.mean(y[i * h:(i + 1) * h] ** 2)), 1e-7)) for i in range(n)])


def quietest(y: np.ndarray, sr: int, a: float, b: float) -> float:
    """Time of the quietest 20 ms inside [a, b]."""
    db = rms_db(y, sr)
    ia, ib = max(1, int(a / 0.005)), min(len(db) - 4, int(b / 0.005))
    if ib <= ia:
        return (a + b) / 2
    sm = np.convolve(db, np.ones(4) / 4, mode="same")
    return (ia + int(np.argmin(sm[ia:ib]))) * 0.005


def splice_gap(y: np.ndarray, sr: int, at: float, target: float) -> np.ndarray:
    """Make the silence at `at` last `target` s: measure the quiet run around it (< speech −32 dB), cut to a point,
    insert silence (12 ms fades at the joins)."""
    db = rms_db(y, sr)
    thr = np.percentile(db, 90) - 32
    k = int(at / 0.005)
    a = k
    while a > 0 and db[a - 1] < thr:
        a -= 1
    b = k
    while b < len(db) - 1 and db[b + 1] < thr:
        b += 1
    cur = (b - a) * 0.005
    fade = int(0.012 * sr)
    left = y[: int(a * 0.005 * sr) + fade].copy()
    right = y[int(b * 0.005 * sr) - fade:].copy()
    left[-fade:] *= np.linspace(1, 0, fade)
    right[:fade] *= np.linspace(0, 1, fade)
    gap = np.zeros(int(max(target, 0.05) * sr))
    return np.concatenate([left, gap, right]), cur


def stretch_word(y: np.ndarray, sr: int, s: float, e: float, factor: float) -> np.ndarray:
    """Lengthen [s, e] by `factor` (1.3 = 30 % longer), 15 ms crossfades."""
    a, b = int(s * sr), int(e * sr)
    seg = y[a:b]
    if len(seg) < int(0.05 * sr):
        return y
    st = pedalboard.time_stretch(seg[np.newaxis, :].astype(np.float32), sr, stretch_factor=1.0 / factor,
                                 high_quality=True, preserve_formants=True, transient_mode="mixed")[0]
    x = int(0.015 * sr)
    out = np.concatenate([y[:a], st, y[b:]])
    # smooth the two joins
    for j in (a, a + len(st)):
        if x < j < len(out) - x:
            out[j - x:j + x] = np.convolve(out[j - x - 2:j + x + 2], np.ones(5) / 5, mode="valid")
    return out


def trim(y: np.ndarray, sr: int, words: list[dict]) -> np.ndarray:
    db = rms_db(y, sr)
    thr = np.percentile(db, 90) - 40
    voiced = np.where(db > thr)[0]
    a = max(0, int((voiced[0] * 0.005 - 0.03) * sr))
    b = min(len(y), int((voiced[-1] * 0.005 + 0.20) * sr))
    z = y[a:b].copy()
    f = int(0.10 * sr)
    z[-f:] *= np.linspace(1, 0, f) ** 2
    fi = int(0.008 * sr)
    z[:fi] *= np.linspace(0, 1, fi)
    return z


def main() -> None:
    meas = json.loads((PIN / "takes.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    work = OUT / "work"
    work.mkdir(exist_ok=True)
    report, manifest = {}, []
    for lid, sc in SCORE.items():
        cands = []
        for name, m in meas.items():
            if m["line"] != lid or not m["ok"]:
                continue
            wav = TAKES / f"{name}.wav"
            y, sr = sf.read(wav)
            words = json.loads((TAKES / "transcripts" / f"{name}.json").read_text())
            ww = words.get("words") or [x for sg in words.get("segments", []) for x in sg.get("words", [])]
            ws = [{"s": float(x["start"]), "e": float(x["end"]), "w": (x.get("text") or x.get("word", "")).strip()}
                  for x in ww if x.get("type", "word") == "word"]
            p = prosody(y, sr, ws)
            if not p:
                continue
            lo, hi = sc["pace"]
            d = (abs(12 * np.log2(p["f0"] / sc["f0"])) / 1.5 + abs(p["std"] - TARGET_STD) / 0.6
                 + max(0, p["final"] + 0.8) / 0.8 + (max(0, lo - p["pace"]) + max(0, p["pace"] - hi)) / 0.4)
            cands.append({"take": name, **{k: round(v, 2) for k, v in p.items()}, "dist": round(float(d), 2)})
        if not cands:
            print(f"✗ {lid}: no usable take")
            continue
        best = min(cands, key=lambda c: c["dist"])
        name = best["take"]
        y, sr = sf.read(TAKES / f"{name}.wav")
        words = transcribe(TAKES / f"{name}.wav", work) if False else None
        ww = json.loads((TAKES / "transcripts" / f"{name}.json").read_text())
        ww = ww.get("words") or [x for sg in ww.get("segments", []) for x in sg.get("words", [])]
        words = [{"s": float(x["start"]), "e": float(x["end"]), "w": (x.get("text") or x.get("word", "")).strip()}
                 for x in ww if x.get("type", "word") == "word"]
        steps = [f"take {name}"]
        # 2. hold the operative word
        for word, factor in sc["hold"]:
            i = find_word(words, word)
            if i is None:
                steps.append(f"hold {word}: not found")
                continue
            s = words[i]["s"]
            e = words[i]["e"]
            # Whisper starts run early: start the stretch at the word's quietest-point onset
            s = quietest(y, sr, max(0, s - 0.08), s + 0.06) if i > 0 else s
            y = stretch_word(y, sr, s, e, factor)
            steps.append(f"hold {word} ×{factor}")
            tmp = work / f"{lid}_h.wav"
            sf.write(tmp, y, sr)
            words = transcribe(tmp, work)
        # 2b. tempo of the whole line (Rubber Band, formants kept)
        if abs(sc.get("tempo", 1.0) - 1.0) > 0.01:
            y = pedalboard.time_stretch(y[np.newaxis, :].astype(np.float32), sr, stretch_factor=1.0 / sc["tempo"],
                                        high_quality=True, preserve_formants=True, transient_mode="mixed")[0]
            steps.append(f"tempo ×{sc['tempo']}")
        # 3. sculpt pitch (median to the arc slot, movement toward 1.2 st, the end falls)
        alpha = float(np.clip(TARGET_STD / max(best["std"], 0.1), sc.get("alpha_min", 0.45), 1.0))
        a_in, a_out = work / f"{lid}_pre.wav", work / f"{lid}_sc.wav"
        sf.write(a_in, y, sr, subtype="PCM_24")
        subprocess.run([VSPY, "-I", SCULPT, str(a_in), str(a_out), str(sc["f0"]), f"{alpha:.2f}",
                        f"{alpha:.2f}", str(sc.get("fall", 0))], check=True, capture_output=True)
        y, sr = sf.read(a_out)
        steps.append(f"sculpt f0→{sc['f0']} Hz, alpha {alpha:.2f}, end fall −{sc.get('fall', 0)} st")
        words = transcribe(a_out, work)
        # 4. pauses inside the line, at real word boundaries (process right to left so times stay valid)
        gaps = []
        for word, nth, target in sc["gaps"]:
            i = find_word(words, word, nth)
            if i is None or i + 1 >= len(words):
                steps.append(f"gap after {word}#{nth}: not found")
                continue
            at = quietest(y, sr, words[i]["e"] - 0.10, words[i + 1]["s"] + 0.12)
            gaps.append((at, target, word, nth))
        for at, target, word, nth in sorted(gaps, reverse=True):
            y, cur = splice_gap(y, sr, at, target)
            steps.append(f"gap after {word}#{nth}: {cur:.2f}→{target:.2f} s")
        # 5. trim, 6. level and colour
        y = trim(y, sr, words)
        if sc.get("soft"):
            y = pedalboard.Pedalboard([pedalboard.HighShelfFilter(cutoff_frequency_hz=3000, gain_db=-2.5, q=0.7)])(
                y[np.newaxis, :].astype(np.float32), sr)[0]
            steps.append("soft: shelf −2.5 dB above 3 kHz")
        y = y / np.max(np.abs(y)) * 10 ** (-3 / 20) * 10 ** (sc["db"] / 20)
        out = OUT / f"{lid}.wav"
        sf.write(out, y, SR if sr == SR else sr, subtype="PCM_24")
        words = transcribe(out, OUT)
        heard = " ".join(w["w"] for w in words)
        p = prosody(y, sr, words)
        report[lid] = {"picked": best, "candidates": cands, "steps": steps, "heard": heard,
                       "final": {k: round(v, 2) for k, v in p.items()}}
        manifest.append({"id": lid, "file": str(out.relative_to(ROOT)), "dur_s": round(len(y) / sr, 3), "take": name,
                         "level_db": sc["db"], "engine": "omnivoice", "mode": "clone (pinned Voice A reference)",
                         "voice": "VLP Narrator (designed), pinned", "voice_rights": "designed", "use": "noncommercial",
                         "licence": "CC-BY-NC"})
        print(f"✓ {lid}: {name} → {len(y)/sr:.2f} s | {' ; '.join(steps[1:])} | heard: {heard} | "
              f"f0 {p.get('f0', 0):.0f} std {p.get('std', 0):.2f} final {p.get('final', 0):.1f} pace {p.get('pace', 0):.2f}", flush=True)
    (PIN / "vo_manifest.json").write_text(json.dumps({"source": "tools/score_lines.py", "lines": manifest}, ensure_ascii=False, indent=1))
    (PIN / "score.json").write_text(json.dumps(report, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
