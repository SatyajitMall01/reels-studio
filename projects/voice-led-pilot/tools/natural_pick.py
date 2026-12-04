#!/usr/bin/env python3
"""v4 (director, 2026-12-01: v2 was better than v3; v3 is "hiccupy, glitchy, the pauses are not natural, not how people
speak"). Diagnosis (tools/glitch_audit.py): v3's own edits made it worse: 5 silences cut into lines (v2: 2), lines sped
up 8–14 %, held syllables, pitch flattened to 3.8 st, synthetic breaths right before lines.

So v4 uses the pinned clone-mode takes AS SPOKEN: whole lines, the model's own pauses and pitch, no tempo, no holds,
no pitch sculpting, no cuts inside lines, no synthetic breaths. Only:
  - pick per line: word-perfect; a natural amount of pitch movement (1.8–3.4 st, v2's range), a falling end preferred;
    pitch close to the other lines (one man);
  - trim with the voice's own onset and decay (70 ms before, 250 ms after, 150 ms fade);
  - match line loudness (±0), the last line 1.5 dB softer;
  - one pitch edit: the payoff's final "hoon" lifts on every pinned take, so it gets a 2 st fall over its last 0.35 s
    (tools/end_fall.py), nothing else flattened.
Writes audio/vo/pinned/lines_v4/<L>.wav + transcripts + vo_manifest_v4.json.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
PIN = REEL / "audio" / "vo" / "pinned"
OUT = PIN / "lines_v4"
LEVEL = {"L1": 0, "L2": 0, "L3": 0, "L4": 0, "L5": -0.5, "L6": -1.5}


def lufs(path: Path) -> float:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])


def main() -> None:
    sc = json.loads((PIN / "score.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    allf0 = [c["f0"] for L in sc for c in sc[L]["candidates"]]
    ref = float(np.median(allf0))
    man = []
    for L in ["L1", "L2", "L3", "L4", "L5", "L6"]:
        best, bs = None, -1e9
        if L == "L6":   # every pinned payoff take lifts its final "hoon"; take the lowest, softest one and give it a gentle fall
            best = next(c for c in sc[L]["candidates"] if c["take"] == "L6_s10")
        for c in ([] if L == "L6" else sc[L]["candidates"]):
            off = abs(12 * np.log2(c["f0"] / ref))
            s = 0.0
            s -= 0 if 1.8 <= c["std"] <= 3.4 else min(abs(c["std"] - 1.8), abs(c["std"] - 3.4))
            s -= max(0, off - 1.0)
            s += 1.0 if c["final"] <= -0.3 else 0
            s += 0.5 if (L == "L6" and c["final"] <= -1.0) else 0
            if s > bs:
                best, bs = c, s
        y, sr = sf.read(PIN / "takes" / f"{best['take']}.wav")
        h = int(sr * 0.005)
        db = np.array([20 * np.log10(max(np.sqrt(np.mean(y[i * h:(i + 1) * h] ** 2)), 1e-7)) for i in range(len(y) // h)])
        act = np.where(db > np.percentile(db, 90) - 45)[0]
        a = max(0, int((act[0] * 0.005 - 0.07) * sr))
        b = min(len(y), int((act[-1] * 0.005 + 0.25) * sr))
        z = y[a:b].copy()
        f = int(0.15 * sr)
        z[-f:] *= np.linspace(1, 0, f) ** 2
        fi = int(0.02 * sr)
        z[:fi] *= np.linspace(0, 1, fi)
        tmp = OUT / f"{L}.tmp.wav"
        sf.write(tmp, z, sr, subtype="PCM_24")
        if L == "L6":   # the one pitch edit in v4: a 2 st fall over the payoff's last 0.35 s, nothing flattened
            vspy = str(Path.home() / "Library/Application Support/VoiceStudio/runtime/project/.venv/bin/python")
            fell = OUT / "L6.fall.wav"
            subprocess.run([vspy, "-I", str(REEL / "tools" / "end_fall.py"), str(tmp), str(fell), "2.0", "0.35"], check=True, capture_output=True)
            fell.replace(tmp)
        g = -20.0 - lufs(tmp) + LEVEL[L]
        out = OUT / f"{L}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", f"volume={g:.2f}dB", "-c:a", "pcm_s24le", str(out)], check=True)
        tmp.unlink()
        subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "scripts/transcribe_local.py"), str(out), "--edit-dir", str(OUT),
                        "--language", "hi", "--model", "large-v3-turbo", "--force"], capture_output=True)
        d = json.loads((OUT / "transcripts" / f"{L}.json").read_text())
        w = d.get("words") or [x for sg in d.get("segments", []) for x in sg.get("words", [])]
        heard = " ".join((x.get("text") or x.get("word", "")).strip() for x in w if x.get("type", "word") == "word")
        man.append({"id": L, "file": str(out.relative_to(ROOT)), "dur_s": round(len(z) / sr, 3), "take": best["take"],
                    "level_db": LEVEL[L], "processing": "none (trim, loudness match only)", "voice": "VLP Narrator (designed), pinned",
                    "engine": "omnivoice", "mode": "clone", "voice_rights": "designed", "use": "noncommercial", "licence": "CC-BY-NC"})
        print(f"{L}: {best['take']} std {best['std']} final {best['final']} f0 {best['f0']} → {len(z)/sr:.2f} s | {heard}")
    (PIN / "vo_manifest_v4.json").write_text(json.dumps({"source": "tools/natural_pick.py", "lines": man}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
