#!/usr/bin/env python3
"""Round 10 (the director's pasted review: "add subtle ambient street/park room tone underneath the voiceover so it
feels grounded in the real world"): give each shot its own natural sound, quiet, under the narration. For every shot in
a (baked) EDL, measure its clip's loudness over the span the shot uses and set `audio_db` so that span plays at
TARGET LUFS (default −40: about 24 LU under the −16 LUFS voice). The confession shots can sit lower (`--soft`).
Interpreted 30 fps clips play their sound ~17 % slower and lower in pitch: fine for a quiet bed (CLAUDE.md §3).

Usage: .venv/bin/python projects/voice-led-pilot/tools/ambience.py <edl_baked.json> [--target -40] [--soft 08_C077,09_C066,10_C082:-46]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def lufs(path: Path, a: float, d: float) -> float | None:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{a}", "-t", f"{max(d, 0.5)}", "-i", str(path),
                          "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(m[-1]) if m and float(m[-1]) > -70 else None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("edl")
    ap.add_argument("--target", type=float, default=-40.0)
    ap.add_argument("--soft", default="")
    a = ap.parse_args()
    soft_names, soft_target = set(), None
    if a.soft:
        names, t = a.soft.split(":")
        soft_names, soft_target = set(names.split(",")), float(t)
    p = Path(a.edl)
    d = json.loads(p.read_text())
    for s in d["shots"]:
        if "clip" not in s:
            continue
        dur_cam = (s["end"] - s["start"]) * s.get("rate", 1.0)
        L = lufs(ROOT / s["clip"], s["src_in"], dur_cam)
        target = soft_target if s["name"] in soft_names else a.target
        if L is None:
            s["audio_db"] = None
            print(f"{s['name']}: no usable sound")
            continue
        s["audio_db"] = round(target - L, 1)
        print(f"{s['name']}: clip {L:.1f} LUFS → gain {s['audio_db']:+.1f} dB (target {target})")
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
