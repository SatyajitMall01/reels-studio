#!/usr/bin/env python3
"""Re-derive the study's reference numbers from ref_sound.json, with every definition written out (sound-study-01).

HQ's review (2026-12-03) could not reproduce two numbers the first STUDY.md gave: "+4.3 dB" (the mix's rise at a hit
cut) and "+0.41 frame" (where the hit lands against the cut). Both came from ad-hoc runs whose population was not
stated. This prints each number with its population, so anyone gets the same figure from the same file.

Definitions (ref_sound_measure.py):
  music-led   a reference whose speech share (its learn_style.py report) is under 0.20
  hit cut     a cut whose strongest onset within [cut − 1 frame, cut + 2 frames] is in the top 10 % of that reel's
              onset strengths (hit_pct ≥ 90); "top 3 %" is hit_pct ≥ 97
  lift        jump_db: the loudest 46 ms level in [cut, cut + 0.25 s] minus the median level in [cut − 1.0, cut − 0.05]
  hit offset  hit_off_f: frames from the cut to the strongest onset-strength frame within ±3 frames (onset strength
              peaks a little after a sound's attack starts)

Usage: .venv/bin/python -I projects/sound-study-01/tools/derive_constants.py <ref_sound.json> --reports <style dirs> [-o out.md]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def q(x: list[float]) -> str:
    a = np.asarray(x, float)
    return f"median {np.median(a):+.2f}, p25–p75 {np.percentile(a, 25):+.2f}…{np.percentile(a, 75):+.2f} (n {len(a)})"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ref_sound", type=Path)
    ap.add_argument("--reports", nargs="+", type=Path, required=True)
    ap.add_argument("-o", "--out", type=Path)
    a = ap.parse_args()
    R = json.loads(a.ref_sound.read_text())
    speech = {}
    for d in a.reports:
        for rep in d.glob("*/report.json"):
            speech[rep.parent.name] = (json.loads(rep.read_text()).get("speech") or {}).get("speech_share") or 0.0
    M = [r for r in R if speech.get(r["name"], 0.0) < 0.2]
    Mc = [r for r in M if r["cuts"]]
    cuts = [c for r in Mc for c in r["cuts"]]
    hit90 = [c for c in cuts if c["hit_pct"] >= 90]
    hit97 = [c for c in cuts if c["hit_pct"] >= 97]
    lines = [f"# Re-derived reference constants ({a.ref_sound})", "",
             f"References: {len(R)}; music-led (speech < 0.20): {len(M)}; with cuts: {len(Mc)}; cuts: {len(cuts)}.", "",
             "| Number | Population | Value |", "|---|---|---|",
             f"| Lift at a hit cut (dB) | music-led cuts, hit_pct ≥ 90 | {q([c['jump_db'] for c in hit90])} |",
             f"| Lift at a hit cut (dB) | music-led cuts, hit_pct ≥ 97 | {q([c['jump_db'] for c in hit97])} |",
             f"| Lift at any cut (dB) | all music-led cuts | {q([c['jump_db'] for c in cuts])} |"]
    if all("hit_off_f" in c for c in cuts):
        lines += [f"| Hit offset (frames) | music-led cuts, hit_pct ≥ 90 | {q([c['hit_off_f'] for c in hit90])} |",
                  f"| Hit offset (frames) | music-led cuts, hit_pct ≥ 97 | {q([c['hit_off_f'] for c in hit97])} |"]
        lifted = [r for r in Mc if r["rates"].get("hit90", 0) - r["chance_rates"].get("hit90", 0) >= 0.2]
        hl = [c["hit_off_f"] for r in lifted for c in r["cuts"] if c["hit_pct"] >= 90]
        if hl:
            lines.append(f"| Hit offset (frames) | hit cuts in the {len(lifted)} music-led reels that cut on hits "
                         f"(hit90 rate ≥ chance + 0.20) | {q(hl)} |")
    hit_rate = np.mean([c["hit_pct"] >= 90 for c in cuts])
    ch = [r["chance_rates"] for r in Mc]
    ch_rate = sum(x["hit90"] * x["n"] for x in ch) / sum(x["n"] for x in ch)
    D = [d for r in M for d in r["dropouts"]]
    lines += [f"| Cuts on a hit | music-led cuts | {100 * hit_rate:.1f} % against {100 * ch_rate:.1f} % by chance |",
              f"| Drop-outs | music-led | {len(D)} in {sum(1 for r in M if r['dropouts'])} of {len(M)} reels; length "
              f"{q([d['len'] for d in D])} s; depth {q([d['depth_db'] for d in D])} dB; end on a hit "
              f"{100 * np.mean([d['hit_after'] for d in D]):.0f} %; end on a cut {100 * np.mean([d['cut_at_end'] for d in D]):.0f} % |"]
    text = "\n".join(lines) + "\n"
    print(text)
    if a.out:
        a.out.write_text(text)


if __name__ == "__main__":
    main()
