#!/usr/bin/env python3
"""Render one line through VoiceStudio's local HTTP API (127.0.0.1:3900/generate), raw: no broadcast leveler/EQ/limiter
(effect_preset=raw) and no silence cutting (postprocess_output=false). The CLI can't set these
(analysis/vo_research/AI_VOICE_HUMANISATION.md §1.2, §5.1). Local only; nothing leaves the Mac.

Design mode:  --profile 126b8a49 --seed 42           (Voice A; any other seed is a different designed speaker)
Clone mode:   --ref ref.wav --ref-text "<exact Devanagari transcript>" --seed N   (speaker pinned by the reference;
              the seed then varies only the delivery)

VoxCPM2 (round 6): --engine voxcpm2; with --ref, --instruct becomes VoxCPM2's "(control)text" delivery prefix
(controllable cloning); without a reference, --instruct is the voice-design description.

Usage: .venv/bin/python projects/voice-led-pilot/tools/vs_api.py --text "…" -o out.wav [--profile ID | --ref f --ref-text t]
       [--engine voxcpm2] [--instruct "calm, intimate…"] [--emotion …]
       [--seed 42] [--speed 1.0] [--guidance 2.0] [--class-temp 0.0] [--denoise true] [--steps 32]
"""
from __future__ import annotations

import argparse
import subprocess
import sys

URL = "http://127.0.0.1:3900/generate"


def render(text: str, out: str, profile: str | None = None, ref: str | None = None, ref_text: str | None = None,
           seed: int = 42, speed: float = 1.0, guidance: float = 2.0, class_temp: float = 0.0,
           denoise: bool = True, steps: int = 32, language: str = "Hindi", engine: str | None = None,
           instruct: str | None = None, emotion: str | None = None) -> None:
    cmd = ["curl", "-s", "-f", "-X", "POST", URL, "-H", "x-voicestudio-csrf: 1",
           "-F", f"text={text}", "-F", f"language={language}", "-F", f"seed={seed}", "-F", f"speed={speed}",
           "-F", "effect_preset=raw", "-F", "postprocess_output=false",
           "-F", f"num_step={steps}", "-F", f"guidance_scale={guidance}", "-F", f"class_temperature={class_temp}",
           "-F", f"denoise={'true' if denoise else 'false'}", "-o", out]
    if engine:
        cmd += ["-F", f"engine={engine}"]
    if instruct:
        cmd += ["-F", f"instruct={instruct}"]
    if emotion:
        cmd += ["-F", f"emotion={emotion}"]
    if profile:
        cmd += ["-F", f"profile_id={profile}"]
    if ref:
        cmd += ["-F", f"ref_audio=@{ref}", "-F", f"ref_text={ref_text or ''}"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"render failed ({r.returncode}): {r.stderr[:300]}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True)
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--profile")
    ap.add_argument("--ref")
    ap.add_argument("--ref-text")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--guidance", type=float, default=2.0)
    ap.add_argument("--class-temp", type=float, default=0.0)
    ap.add_argument("--denoise", default="true")
    ap.add_argument("--steps", type=int, default=32)
    ap.add_argument("--engine")
    ap.add_argument("--instruct")
    ap.add_argument("--emotion")
    a = ap.parse_args()
    render(a.text, a.out, a.profile, a.ref, a.ref_text, a.seed, a.speed, a.guidance, a.class_temp,
           a.denoise.lower() == "true", a.steps, engine=a.engine, instruct=a.instruct, emotion=a.emotion)
    print(a.out)
