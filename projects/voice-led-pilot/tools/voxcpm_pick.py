#!/usr/bin/env python3
"""Round 6: pick the VoxCPM2 takes the v4 way and lay out a radio edit per version.
Per line: word-perfect (Whisper), a natural amount of pitch movement (1.8–3.4 st), a falling end preferred, pitch close
to the other lines; trimmed with the voice's own onset and decay; loudness matched; the payoff 1.5 dB softer, with the
gentle end fall (tools/end_fall.py) only if its chosen take doesn't already fall. Then a radio config with v4's
spacing (perceived pauses 0.9 / 0.95 / 0.9 / 1.3 / 1.4 s between lines, hook at 0.2 s).

Usage: .venv/bin/python projects/voice-led-pilot/tools/voxcpm_pick.py A   (or B)
Writes audio/vo/voxcpm/<V>/lines/<L>.wav, vo_manifest.json, analysis/radio_v5<V>.json
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pinned_takes import norm  # noqa: E402

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
VSPY = str(Path.home() / "Library/Application Support/VoiceStudio/runtime/project/.venv/bin/python")
LEVEL = {"L1": 0, "L2": 0, "L3": 0, "L4": 0, "L5": -0.5, "L6": -1.5,
         "L4a": 0, "L4b": -0.5, "L5a": -2.5, "L5b": -2.5}       # Lr: the confession 2.5–3 dB quieter (the review: −20–30 %)
ORDER = {"Lr": ["L1", "L2", "L3", "L4a", "L4b", "L5a", "L5b", "L6"]}
LEVEL_BY_VERSION = {"Lr": {"L6": -3.0}}
GAPS = [0.9, 0.95, 0.9, 1.3, 1.4]
GAPS_BY_VERSION = {"L": [0.55, 0.6, 0.55, 0.85, 1.0]}          # conversational: his reel has almost no pauses
SPLIT_COMMAS = {"L2": 2, "L4": 1}   # v3 splits these lines at their commas: prefer takes Whisper hears pausing there
FORCE = {"Ls": {"L4": "L4_s2"}, "Ld": {"L4": "L4_s4", "L6": "L6_s3"}}   # v3 splits L4 at its comma: use the take that pauses there ("है, वो")
STD_BAND = {"L": (2.5, 5.0), "Ls": (2.5, 5.0), "Ld": (2.0, 5.5)}                                     # lively: his reel moves 4.9 st inside a phrase
LEAD, TAIL = 0.07, 0.25


def lufs(path: Path) -> float:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])


def prosody(y: np.ndarray, sr: int) -> dict | None:
    f0, v, _ = librosa.pyin(y, fmin=65, fmax=300, sr=sr, frame_length=2048, hop_length=int(sr * 0.005))
    f = f0[v & np.isfinite(f0)]
    if len(f) < 20:
        return None
    st = 12 * np.log2(f / np.median(f))
    n = len(st)
    return {"f0": float(np.median(f)), "std": float(np.std(st)), "final": float(np.median(st[int(n * .75):]))}


def trim(y: np.ndarray, sr: int) -> np.ndarray:
    h = int(sr * 0.005)
    db = np.array([20 * np.log10(max(np.sqrt(np.mean(y[i * h:(i + 1) * h] ** 2)), 1e-7)) for i in range(len(y) // h)])
    act = np.where(db > np.percentile(db, 90) - 45)[0]
    a = max(0, int((act[0] * 0.005 - LEAD) * sr))
    b = min(len(y), int((act[-1] * 0.005 + TAIL) * sr))
    z = y[a:b].copy()
    f = int(0.15 * sr)
    z[-f:] *= np.linspace(1, 0, f) ** 2
    fi = int(0.02 * sr)
    z[:fi] *= np.linspace(0, 1, fi)
    return z


def main(V: str) -> None:
    vd = REEL / "audio" / "vo" / "voxcpm" / V
    meas = json.loads((vd / "takes.json").read_text())
    out = vd / "lines"
    out.mkdir(exist_ok=True)
    cands: dict[str, list[dict]] = {}
    latin = {"footpath": "फुटपाथ", "scooter": "स्कूटर", "camera": "कैमरा", "film": "फिल्म"}

    def ok(m: dict) -> bool:
        if m["ok"]:
            return True
        h = m["heard"].lower()
        for k, v in latin.items():   # Whisper sometimes spells the English loanwords in Latin letters: same words
            h = h.replace(k, v)
        return norm(h) == norm(m["text"])
    for name, m in meas.items():
        if not ok(m):
            continue
        y, sr = sf.read(vd / "takes" / f"{name}.wav")
        p = prosody(y if y.ndim == 1 else y.mean(axis=1), sr)
        if p:
            cands.setdefault(m["line"], []).append({"take": name, **{k: round(v, 2) for k, v in p.items()}})
    ref = float(np.median([c["f0"] for L in cands for c in cands[L]]))
    man, durs = [], {}
    for L in ORDER.get(V, ["L1", "L2", "L3", "L4", "L5", "L6"]):
        if L not in cands:
            sys.exit(f"{V} {L}: no word-perfect take")

        def score(c):
            lo, hi = STD_BAND.get(V, (1.8, 3.4))
            s = 0.0 if lo <= c["std"] <= hi else -min(abs(c["std"] - lo), abs(c["std"] - hi))
            s -= max(0, abs(12 * np.log2(c["f0"] / ref)) - 1.0)
            s += 1.0 if c["final"] <= -0.3 else 0
            s += 0.5 if (L == "L6" and c["final"] <= -1.0) else 0
            return s
        def score2(c):
            s = score(c)
            if V in ("Ls", "Ld") and L in SPLIT_COMMAS:
                s += 1.5 if meas[c["take"]]["heard"].count(",") >= SPLIT_COMMAS[L] else 0
            return s
        best = max(cands[L], key=score2)
        if FORCE.get(V, {}).get(L):
            best = next(c for c in cands[L] if c["take"] == FORCE[V][L])
        y, sr = sf.read(vd / "takes" / f"{best['take']}.wav")
        z = trim(y if y.ndim == 1 else y.mean(axis=1), sr)
        tmp = out / f"{L}.tmp.wav"
        sf.write(tmp, z, sr, subtype="PCM_24")
        note = "as spoken"
        if L == "L6" and best["final"] > -0.3 and V != "Lr":   # Lr: no pitch edits at all (the review heard an artifact after "hoon")
            fell = out / "L6.fall.wav"
            subprocess.run([VSPY, "-I", str(REEL / "tools" / "end_fall.py"), str(tmp), str(fell), "2.0", "0.35"], check=True, capture_output=True)
            fell.replace(tmp)
            note = "as spoken + gentle end fall (its final 'hoon' lifted)"
        g = -20.0 - lufs(tmp) + LEVEL_BY_VERSION.get(V, {}).get(L, LEVEL[L])
        dst = out / f"{L}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", f"volume={g:.2f}dB", "-c:a", "pcm_s24le", str(dst)], check=True)
        tmp.unlink()
        subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "scripts/transcribe_local.py"), str(dst), "--edit-dir", str(out),
                        "--language", "hi", "--model", "large-v3-turbo", "--force"], capture_output=True)
        d = json.loads((out / "transcripts" / f"{L}.json").read_text())
        w = d.get("words") or [x for sg in d.get("segments", []) for x in sg.get("words", [])]
        heard = " ".join((x.get("text") or x.get("word", "")).strip() for x in w if x.get("type", "word") == "word")
        durs[L] = len(z) / sr
        man.append({"id": L, "file": str(dst.relative_to(ROOT)), "dur_s": round(durs[L], 3), "take": best["take"], "level_db": LEVEL[L],
                    "processing": note, "engine": "voxcpm2", "voice": {"A": "Voice A (cloned)", "L": "the voice owner (cloned, consent/Voice Cloning Consent Form.docx)"}.get(V, "VoxCPM2-designed man"),
                    "voice_rights": "consented: the voice owner (name in consent/), consent/Voice Cloning Consent Form.docx" if V == "L" else "designed", "use": "noncommercial", "licence": "Apache-2.0"})
        print(f"{V} {L}: {best['take']} std {best['std']} final {best['final']} f0 {best['f0']} → {durs[L]:.2f} s | {note} | {heard}")
    (vd / "vo_manifest.json").write_text(json.dumps({"source": "tools/voxcpm_pick.py", "lines": man}, ensure_ascii=False, indent=1))
    if V in ORDER:
        print("(pieces are placed by fit_to_picture.py)")
        return
    place, t = {}, 0.20
    for i, L in enumerate(["L1", "L2", "L3", "L4", "L5", "L6"]):
        place[L] = round(t, 2)
        if i < 5:
            t += durs[L] + GAPS_BY_VERSION.get(V, GAPS)[i] - (LEAD + TAIL)
    cfg = {"version": f"v5{V}", "music": "audio/music/main_pal_do_pal_guide.wav", "music_gain": 0.20, "end_s": 23.6, "music_fade_s": 0.4,
           "vo_manifest": str((vd / "vo_manifest.json").relative_to(REEL)),
           "card_subtitle": "VoxCPM2 · " + {"A": "Voice A cloned", "L": "the voice owner's voice (consented)"}.get(V, "designed Hindi voice") + " · lines as spoken",
           "place": place, "breaths": [], "room_tone_dbfs": -66}
    (REEL / "analysis" / f"radio_v5{V}.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1))
    print(f"radio_v5{V}.json place {place}")


if __name__ == "__main__":
    main(sys.argv[1])
