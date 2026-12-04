#!/usr/bin/env python3
"""Round 6: the six lines on VoxCPM2 (director: "still sounds AI, no feeling, Hindi not natural → try another engine").
Two versions, each one man for the whole reel, each line rendered whole and used as spoken (the v4 lesson):
  A  VoxCPM2 cloning Voice A from the same pinned reference (audio/vo/pinned/ref/ref_a_s0.45.wav), with a delivery
     direction as VoxCPM2's "(control)" prefix;
  L  the consenting voice owner's voice cloned from his reel (0–5.7 s, demucs + clean), with his written consent
     (consent/Voice Cloning Consent Form.docx), no direction prefix;
  B  a VoxCPM2-designed man: one reference read is designed from a description (no reference audio), then every line
     is cloned from that read with the same direction.
Local only (VoiceStudio 127.0.0.1:3900). Usage:
  .venv/bin/python projects/voice-led-pilot/tools/voxcpm_takes.py [--versions A,B] [--seeds 1,2,3] [--only L1]
Writes audio/vo/voxcpm/<V>/takes/<L>_s<seed>.wav, transcripts, takes.json.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pinned_takes import LINES, REF, REF_TEXT, norm  # noqa: E402
from vs_api import render  # noqa: E402

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
OUT = REEL / "audio" / "vo" / "voxcpm"
DIRECTION = "calm, intimate, speaking softly and naturally to one close friend, conversational Hindi, not performed"
DESIGN = ("a man in his early thirties from North India, low warm voice, slightly husky, speaking natural conversational "
          "Hindi, calm and intimate, close to the microphone")
STEPS = 10   # VoxCPM2's own default inference timesteps
# Ld (round 9, director: "natural, but needs more character and depth, more modulation"): per-line delivery direction as
# VoxCPM2's "(control)" prefix, following the story's arc; the turn and the payoff cloned from a slower sample.
LD_DIRECTION = {
    "L1": "warm and curious, confiding, like telling a close friend a story",
    "L2": "observant, gently listing what he saw, a small pause after each",
    "L3": "softer and thoughtful, a little lower",
    "L4": "the first half brisk like a busy street, the second half slow and still",
    "L5": "slower and hesitant, turning inward",
    "L6": "very slow, deep and quiet, an honest admission",
}
LD_REF = {"L5": "ref_slow0.65.wav", "L6": "ref_slow0.65.wav"}
# Lr (round 10, the director's pasted review of p4): every piece its own utterance and its own direction, so the
# pauses are real ones and the confession can drop into a close, quiet voice.
LR_LINES = {
    "L1":  ("एक हफ़्ते तक… मैंने अकेले बैठे आदमियों को फ़िल्म किया।", "steady and conversational, mid-tone, like telling a close friend", "ref_slow0.75.wav"),
    "L2":  ("फ़ुटपाथ पे… स्कूटर पे… दुकान में।", "slowly listing what he saw, the first two unfinished and rising slightly, the last one settling", "ref_slow0.75.wav"),
    "L3":  ("कोई कुछ कहता नहीं। बस बैठे रहते हैं।", "softer and thoughtful", "ref_slow0.75.wav"),
    "L4a": ("दुनिया भागती रहती है,", "quick and brisk, like a busy street", "ref_slow0.75.wav"),
    "L4b": ("वो रुके… रहते हैं।", "slow and still, stretching the word ruke", "ref_slow0.65.wav"),
    "L5a": ("फिर मैंने…", "soft and hesitant, close to the microphone, thinking", "ref_slow0.65.wav"),
    "L5b": ("कैमरा नीचे किया।", "soft and quiet, close to the microphone", "ref_slow0.65.wav"),
    "L6":  ("मैं भी उनमें से एक हूँ।", "almost a whisper, close to the microphone, an internal thought, slow", "ref_slow0.65.wav"),
}


def transcribe(wav: Path, d: Path) -> str:
    subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "scripts/transcribe_local.py"), str(wav), "--edit-dir", str(d),
                    "--language", "hi", "--model", "large-v3-turbo", "--force"], capture_output=True)
    j = json.loads((d / "transcripts" / f"{wav.stem}.json").read_text())
    w = j.get("words") or [x for sg in j.get("segments", []) for x in sg.get("words", [])]
    return " ".join((x.get("text") or x.get("word", "")).strip() for x in w if x.get("type", "word") == "word")


def to48(src: Path, dst: Path) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", "aresample=48000:filter_size=64:cutoff=0.97", "-ac", "1", str(dst)], check=True)
    src.unlink()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--versions", default="A,B")
    ap.add_argument("--seeds", default="1,2,3")
    ap.add_argument("--only")
    a = ap.parse_args()
    seeds = [int(s) for s in a.seeds.split(",")]
    only = set(a.only.split(",")) if a.only else set(LINES)
    for V in a.versions.split(","):
        vd = OUT / V
        (vd / "takes").mkdir(parents=True, exist_ok=True)
        meas_p = vd / "takes.json"
        meas = json.loads(meas_p.read_text()) if meas_p.exists() else {}
        instruct = DIRECTION
        if V in ("L", "Ls", "Ld", "Lr"):   # the voice owner, written consent in consent/ (posting gated on his own-account confirmation)
            ref = str(OUT / "L" / ("ref_slow0.75.wav" if V == "Ls" else "ref.wav"))   # Ls: the reference slowed to 0.75 (pitch and formants kept): VoxCPM2 ignores `speed` but follows the reference's pace
            ref_text = "भाई, तुम ना, रील को एक छोटी वीडियो की तरह बनाते हो, स्टार्ट, मिडल, एंड, और लोग बीच में स्क्रोल कर जाते हैं, है ना?"
            instruct = None   # the clone carries his conversational delivery; no "(control)" prefix
        elif V == "A":
            ref, ref_text = str(REF), REF_TEXT
        else:
            refw = vd / "ref_design.wav"
            if not refw.exists():
                raw = vd / "ref_design.raw.wav"
                render(REF_TEXT, str(raw), seed=1, engine="voxcpm2", instruct=DESIGN, steps=STEPS)
                to48(raw, refw)
                print(f"B reference: {transcribe(refw, vd)}", flush=True)
            ref, ref_text = str(refw), REF_TEXT
        items = {k: v[0] for k, v in LR_LINES.items()} if V == "Lr" else LINES
        for lid, text in items.items():
            if lid not in only and not (V == "Lr" and a.only is None):
                continue
            for s in seeds:
                name = f"{lid}_s{s}"
                raw = vd / "takes" / f"{name}.raw.wav"
                t0 = time.time()
                r_ref, r_ins = ref, instruct
                if V == "Ld":
                    r_ref = str(OUT / "L" / LD_REF.get(lid, "ref_slow0.75.wav"))
                    r_ins = LD_DIRECTION[lid]
                if V == "Lr":
                    r_ref = str(OUT / "L" / LR_LINES[lid][2])
                    r_ins = LR_LINES[lid][1]
                render(text, str(raw), ref=r_ref, ref_text=ref_text, seed=s, engine="voxcpm2", instruct=r_ins, steps=STEPS)
                secs = time.time() - t0
                wav = vd / "takes" / f"{name}.wav"
                to48(raw, wav)
                heard = transcribe(wav, vd / "takes")
                meas[name] = {"line": lid, "seed": s, "text": text, "heard": heard, "ok": norm(heard) == norm(text), "render_s": round(secs, 1)}
                print(f"{V} {name}: {'OK ' if meas[name]['ok'] else 'BAD'} {secs:4.1f}s  {heard}", flush=True)
                meas_p.write_text(json.dumps(meas, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
