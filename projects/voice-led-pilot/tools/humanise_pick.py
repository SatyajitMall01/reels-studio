#!/usr/bin/env python3
"""Director note at Checkpoint 0b (round 2): "humanise it: add breaks, ups and downs".

For each clause, pick the most expressive of its seeded takes (audio/vo/designed_h/candidates/):
  1. Whisper must hear the words exactly (nukta / virama / punctuation / spacing ignored);
  2. the take must stay on the voice: median F0 within ±3 semitones of the approved Voice A's median;
  3. among those, the most pitch movement (std of F0 in semitones), with a bonus for the end shape the line wants:
     a continuation rise on "duniya bhaagti rehti hai," (end ≥ 0 st), a suspended l5 (end ≥ −0.5),
     a falling l6 and l4b (end < 0).
Then the breaks: the break at each ',' / '…' (located from Whisper's word timings, cut at the quietest 10 ms of that
word boundary, never inside a word) is lengthened to its target
(comma 0.30 s, the l2 list's commas 0.55 s, "…" 0.50 s), cut at the quietest point, so the words keep their own coarticulation.
Writes audio/vo/designed_h/<clause>.wav (48 kHz mono, peak −3 dBFS) and vo_manifest.json (music_gaps.py reads it),
plus picks.json with every candidate's numbers.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prosody import measure  # noqa: E402

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
VO = REEL / "audio" / "vo"
CAND = VO / "designed_h" / "candidates"
OUT = VO / "designed_h"
SR = 48000

WANT_END = {"l4a": "rise", "l5": "level", "l4b": "fall", "l6": "fall"}
PAUSE_TARGET = {",": 0.30, "…": 0.50}
PAUSE_TARGET_BY_CLAUSE = {"l2": {",": 0.55}}   # the list: one held shot per place
F0_TOL_ST = 3.0


def norm(s: str) -> str:
    s = s.replace("\u093c", "").replace("\u094d", "")  # nukta, virama
    s = s.replace("ँ", "ं")
    s = re.sub(r"\[[^\]]*\]", "", s)                   # tags
    s = re.sub(r"[।,.…?!\s]", "", s)
    return s


def heard(tr: Path) -> str:
    d = json.loads(tr.read_text())
    w = d.get("words") or [x for s in d.get("segments", []) for x in s.get("words", [])]
    return " ".join((x.get("text") or x.get("word", "")).strip() for x in w if x.get("type", "word") == "word")


def words_of(tr: Path) -> list[dict]:
    d = json.loads(tr.read_text())
    w = d.get("words") or [x for s in d.get("segments", []) for x in s.get("words", [])]
    return [{"start": x["start"], "end": x["end"], "text": (x.get("text") or x.get("word", "")).strip()}
            for x in w if x.get("type", "word") == "word"]


def stretch_pauses(wav_in: Path, wav_out: Path, text: str, tr: Path, targets: dict | None = None) -> list[float]:
    """Lengthen the break at each ',' / '…' to its target, cut at the quietest 10 ms inside the word boundary where
    the mark sits (from Whisper's word timings, ±0.12 s), never inside a word."""
    targets = {**PAUSE_TARGET, **(targets or {})}
    y, sr = sf.read(wav_in)
    if y.ndim > 1:
        y = y.mean(axis=1)
    hop = int(sr * 0.01)
    frames = len(y) // hop
    db = np.array([20 * np.log10(max(np.sqrt(np.mean(y[i * hop:(i + 1) * hop] ** 2)), 1e-6)) for i in range(frames)])
    words = words_of(tr)
    # where each mark falls, counted in normalised characters
    marks, count = [], 0
    for tok in text.split():
        count += len(norm(tok))
        m = re.search(r"[,…]", tok)
        if m and tok != text.split()[-1]:
            marks.append((count, m.group(0)))
    cuts = []
    for chars, mark in marks:
        acc = 0
        for j, w in enumerate(words[:-1]):
            acc += len(norm(w["text"]))
            if acc >= chars:
                lo = min(w["end"], words[j + 1]["start"]) - 0.12
                hi = max(w["end"], words[j + 1]["start"]) + 0.12
                a, b = max(1, int(lo * sr / hop)), min(frames - 2, int(hi * sr / hop))
                k = a + int(np.argmin(db[a:b])) if b > a else a
                # existing quiet around the cut
                q0 = k
                while q0 > 0 and db[q0 - 1] < -40:
                    q0 -= 1
                q1 = k
                while q1 < frames - 1 and db[q1 + 1] < -40:
                    q1 += 1
                cur = (q1 - q0 + 1) * hop / sr if db[k] < -40 else 0.0
                cuts.append((k * hop, max(0.0, targets[mark] - cur)))
                break
    pieces, last, added = [], 0, []
    for pos, need in sorted(cuts):
        pieces.append(y[last:pos])
        if need > 0:
            pieces.append(np.zeros(int(need * sr)))
            added.append(round(need, 2))
        last = pos
    pieces.append(y[last:])
    out = np.concatenate(pieces)
    tmp = wav_out.with_suffix(".tmp.wav")
    sf.write(tmp, out, sr)
    peak = np.max(np.abs(out))
    gain = 10 ** (-3 / 20) / peak if peak > 0 else 1
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", f"volume={gain:.4f}", "-ar", str(SR), "-ac", "1", str(wav_out)], check=True)
    tmp.unlink()
    return added


def main() -> None:
    spec = json.loads((CAND / "vo_lines.json").read_text())
    approved = json.loads((VO / "designed" / "vo_manifest.json").read_text())
    f0s = [measure(str(ROOT / x["file"]))["f0_med_hz"] for x in approved["lines"]]
    ref = float(np.median(f0s))
    by_clause: dict[str, list[dict]] = {}
    for ln in spec["lines"]:
        clause = ln["id"].split("_s")[0].replace("sigh", "")
        m = measure(str(CAND / f"{ln['id']}.wav"))
        h = heard(CAND / "transcripts" / f"{ln['id']}.json")
        if "f0_med_hz" not in m:
            by_clause.setdefault(clause, []).append({**ln, **m, "heard": h, "words_ok": False, "f0_off_st": None,
                                                     "std_st": None, "end_st": None, "score": -99})
            continue
        ok_words = norm(h) == norm(ln["text"])
        st_off = 12 * np.log2(m["f0_med_hz"] / ref)
        want = WANT_END.get(clause)
        end = m["end_st"]
        shape = 0.0
        if want == "rise":
            shape = 1.0 if end >= 0 else 0.0
        elif want == "level":
            shape = 1.0 if end >= -0.5 else 0.0
        elif want == "fall":
            shape = 1.0 if end < 0 else 0.0
        score = m["std_st"] + shape if ok_words and abs(st_off) <= F0_TOL_ST else -99
        by_clause.setdefault(clause, []).append({**ln, **m, "heard": h, "words_ok": ok_words,
                                                 "f0_off_st": round(float(st_off), 1), "score": round(score, 2)})
    lines, report = [], {"voice_f0_median_hz": round(ref, 1), "clauses": {}}
    for clause, cands in by_clause.items():
        best = max(cands, key=lambda c: c["score"])
        report["clauses"][clause] = {"picked": best["id"], "candidates": cands}
        if best["score"] < 0:
            print(f"✗ {clause}: no take passed (words or pitch); keeping none")
            continue
        out = OUT / f"{clause}.wav"
        added = stretch_pauses(CAND / f"{best['id']}.wav", out, best["text"], CAND / "transcripts" / f"{best['id']}.json",
                               PAUSE_TARGET_BY_CLAUSE.get(clause))
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
                                   capture_output=True, text=True).stdout)
        lines.append({"id": clause, "text": best["text"], "file": str(out.relative_to(ROOT)), "dur_s": round(dur, 3),
                      "take": best["id"], "seed": best["seed"], "speed": best["speed"], "engine": "omnivoice",
                      "voice": spec["voice"], "language": "Hindi", "use": "noncommercial", "voice_rights": "designed",
                      "licence": "CC-BY-NC", "pauses_added_s": added})
        print(f"✓ {clause}: {best['id']}  std {best['std_st']} st, end {best['end_st']} st, f0 {best['f0_off_st']:+} st, "
              f"pauses +{added}  → {dur:.2f} s   (heard: {best['heard']})")
    (OUT / "vo_manifest.json").write_text(json.dumps({"source": "tools/humanise_pick.py", "lines": lines}, ensure_ascii=False, indent=1))
    (OUT / "picks.json").write_text(json.dumps(report, ensure_ascii=False, indent=1, default=float))
    print(f"{len(lines)} clauses, {sum(x['dur_s'] for x in lines):.1f} s of voice")


if __name__ == "__main__":
    main()
