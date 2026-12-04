#!/usr/bin/env python3
"""Checkpoint 0b round 3 (director: "not perfect yet; look how voice modulation and emotional touch work in Instagram
reels with voiceover"). Picks each clause's take to match the measured delivery of the director's saved Hindi
monologue reels (analysis/vo_refs/DELIVERY.md: Reel Concepts 061 = the Pujo reference, and 086):
  - whole clause at natural pace, no breaks inside it (breaks go between clauses, in the radio edit);
  - pitch a little under the voice's median (target −1.5 st; the references sit at ~110 Hz);
  - steady inside the phrase: F0 std near 2.0 st (references 0.7–1.4; ours were 3–5, sing-song);
  - the phrase settles: ends ≥ 1 st under its median, and its last third under its first third (declination).
The list line (l2) keeps the round-2 take with its two breaks shortened to 0.35 s (list cadence, reference 054).
Writes audio/vo/designed_r/<clause>.wav (peak −3 dBFS), vo_manifest.json and picks.json.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
VO = REEL / "audio" / "vo"
CAND = VO / "designed_r" / "candidates"
OUT = VO / "designed_r"
SR = 48000
VOICE_F0 = 130.8          # approved Voice A median (picks.json of round 2)
TARGET_OFF = -1.5
TARGET_STD = 2.0
ORDER = ["hook", "l2", "l3a", "l3b", "l4a", "l4b", "l5", "l6"]
MUST_FALL = {"hook", "l3a", "l3b", "l4b", "l5", "l6"}   # statements settle; l4a (comma) may rise


def norm(s: str) -> str:
    s = s.replace("़", "").replace("्", "").replace("ँ", "ं")
    return re.sub(r"[।,.…?!\s]", "", s)


def heard(tr: Path) -> str:
    d = json.loads(tr.read_text())
    w = d.get("words") or [x for s in d.get("segments", []) for x in s.get("words", [])]
    return " ".join((x.get("text") or x.get("word", "")).strip() for x in w if x.get("type", "word") == "word")


def contour(path: Path) -> dict | None:
    y, sr = librosa.load(str(path), sr=16000)
    f0, v, _ = librosa.pyin(y, fmin=65, fmax=300, sr=sr, frame_length=1024, hop_length=160)
    f = f0[v & ~np.isnan(f0)]
    if len(f) < 10:
        return None
    st = 12 * np.log2(f / np.median(f))
    n = len(st)
    return {"f0": float(np.median(f)), "std": float(np.std(st)), "final": float(np.median(st[int(n * .7):])),
            "decl": float(np.median(st[int(n * 2 / 3):]) - np.median(st[: n // 3])), "dur": len(y) / sr}


def finish(src: Path, dst: Path) -> float:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", "volume=0dB", "-ar", str(SR), "-ac", "1", str(dst)], check=True)
    y, sr = sf.read(dst)
    y = y * (10 ** (-3 / 20) / np.max(np.abs(y)))
    sf.write(dst, y, sr)
    return len(y) / sr


def l2_short_breaks(dst: Path, brk: float = 0.35) -> float:
    """Round-2 list take (l2_s101) with breaks after each 'pe' (cut points found on the waveform)."""
    y, sr = sf.read(VO / "designed_h" / "candidates" / "l2_s101.wav")
    y = y.mean(axis=1) if y.ndim > 1 else y
    fade = int(0.012 * sr)
    out, last = [], 0
    for c in (0.785, 1.395):
        k = int(c * sr)
        seg = y[last:k].copy()
        seg[-fade:] *= np.linspace(1, 0, fade)
        out += [seg, np.zeros(int(brk * sr))]
        last = k
    tail = y[last:].copy()
    tail[:fade] *= np.linspace(0, 1, fade)
    out.append(tail)
    z = np.concatenate(out)
    z *= 10 ** (-3 / 20) / np.max(np.abs(z))
    tmp = dst.with_suffix(".tmp.wav")
    sf.write(tmp, z, sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-ar", str(SR), "-ac", "1", str(dst)], check=True)
    tmp.unlink()
    return len(z) / sr


def main() -> None:
    spec = json.loads((CAND / "vo_lines.json").read_text())
    groups: dict[str, list[dict]] = {}
    for ln in spec["lines"]:
        clause = ln["id"].rsplit("_s", 1)[0]
        c = contour(CAND / f"{ln['id']}.wav")
        h = heard(CAND / "transcripts" / f"{ln['id']}.json")
        ok = norm(h) == norm(ln["text"])
        if not c:
            groups.setdefault(clause, []).append({**ln, "heard": h, "ok": False, "score": -99})
            continue
        off = 12 * np.log2(c["f0"] / VOICE_F0)
        score = -99.0
        if ok and abs(off) <= 3:
            score = -abs(c["std"] - TARGET_STD) - 0.5 * abs(off - TARGET_OFF) + (1.0 if c["final"] <= -1 else 0) + (0.5 if c["decl"] < 0 else 0)
            if clause in MUST_FALL and c["final"] > -1:
                score -= 3.0
        groups.setdefault(clause, []).append({**ln, "heard": h, "ok": ok, "f0_off_st": round(off, 1), "std_st": round(c["std"], 2),
                                              "final_st": round(c["final"], 2), "decl_st": round(c["decl"], 2), "score": round(score, 2)})
    lines, report = [], {}
    for clause in ORDER:
        dst = OUT / f"{clause}.wav"
        if clause == "l2":
            dur = l2_short_breaks(dst)
            lines.append({"id": "l2", "text": "फ़ुटपाथ पे, स्कूटर पे, दुकान में।", "file": str(dst.relative_to(ROOT)), "dur_s": round(dur, 3),
                          "take": "designed_h/l2_s101 (speed 0.9)", "breaks_s": [0.35, 0.35]})
            print(f"✓ l2: round-2 take, breaks 0.35 s → {dur:.2f} s")
            continue
        cands = groups[clause]
        best = max(cands, key=lambda c: c["score"])
        report[clause] = {"picked": best["id"], "candidates": cands}
        if best["score"] <= -99:
            print(f"✗ {clause}: no take passed")
            continue
        dur = finish(CAND / f"{best['id']}.wav", dst)
        lines.append({"id": clause, "text": best["text"], "file": str(dst.relative_to(ROOT)), "dur_s": round(dur, 3), "take": best["id"],
                      "seed": best["seed"], "speed": best["speed"], "engine": "omnivoice", "voice": spec["voice"], "language": "Hindi",
                      "use": "noncommercial", "voice_rights": "designed", "licence": "CC-BY-NC"})
        print(f"✓ {clause}: {best['id']} f0 {best['f0_off_st']:+} st, std {best['std_st']}, final {best['final_st']}, decl {best['decl_st']} → {dur:.2f} s ({best['heard']})")
    (OUT / "vo_manifest.json").write_text(json.dumps({"source": "tools/delivery_pick.py", "lines": lines}, ensure_ascii=False, indent=1))
    (OUT / "picks.json").write_text(json.dumps(report, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
