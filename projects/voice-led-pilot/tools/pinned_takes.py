#!/usr/bin/env python3
"""Round 4 voice: every line rendered in clone mode from ONE sculpted reference of Voice A (seed 42), raw, through
VoiceStudio's local API, N takes per line; then Whisper-checked and measured. The speaker is pinned by the reference,
so seeds vary only the delivery (round 2–3 mixed different designed speakers: AI_VOICE_HUMANISATION.md §1.2).

Usage: .venv/bin/python projects/voice-led-pilot/tools/pinned_takes.py [--seeds 1,2,3,4,5,6] [--only L1,L3]
Writes audio/vo/pinned/takes/<line>_s<seed>.wav + transcripts, and takes.json (measurements).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vs_api import render  # noqa: E402

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
PIN = REEL / "audio" / "vo" / "pinned"
REF = PIN / "ref" / "ref_a_s0.45.wav"
REF_TEXT = "शाम को मैं अक्सर छत पर अकेला बैठ जाता हूँ। नीचे सड़क चलती रहती है, और मैं बस देखता रहता हूँ।"
LINES = {
    "L1": "एक हफ़्ते तक मैंने अकेले बैठे आदमियों को फ़िल्म किया।",
    "L2": "फ़ुटपाथ पे, स्कूटर पे, दुकान में।",
    "L3": "कोई कुछ कहता नहीं। बस बैठे रहते हैं।",
    "L4": "दुनिया भागती रहती है, वो रुके रहते हैं।",
    "L5": "फिर… मैंने कैमरा नीचे किया।",
    "L6": "मैं भी उनमें से एक हूँ।",
}


def norm(s: str) -> str:
    s = s.replace("़", "").replace("्", "").replace("ँ", "ं")
    return re.sub(r"[।,.…?!\s]", "", s)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="1,2,3,4,5,6")
    ap.add_argument("--only")
    a = ap.parse_args()
    seeds = [int(s) for s in a.seeds.split(",")]
    only = set(a.only.split(",")) if a.only else set(LINES)
    out = PIN / "takes"
    out.mkdir(parents=True, exist_ok=True)
    meas_path = PIN / "takes.json"
    meas = json.loads(meas_path.read_text()) if meas_path.exists() else {}
    for lid, text in LINES.items():
        if lid not in only:
            continue
        for s in seeds:
            name = f"{lid}_s{s}"
            raw = out / f"{name}.raw.wav"
            render(text, str(raw), ref=str(REF), ref_text=REF_TEXT, seed=s)
            wav = out / f"{name}.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "aresample=48000:filter_size=64:cutoff=0.97",
                            "-ac", "1", str(wav)], check=True)
            raw.unlink()
            subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "scripts/transcribe_local.py"), str(wav), "--edit-dir", str(out),
                            "--language", "hi", "--model", "large-v3-turbo", "--force"], capture_output=True)
            d = json.loads((out / "transcripts" / f"{name}.json").read_text())
            w = d.get("words") or [x for sg in d.get("segments", []) for x in sg.get("words", [])]
            heard = " ".join((x.get("text") or x.get("word", "")).strip() for x in w if x.get("type", "word") == "word")
            meas[name] = {"line": lid, "seed": s, "text": text, "heard": heard, "ok": norm(heard) == norm(text)}
            print(f"{name}: {'OK ' if meas[name]['ok'] else 'BAD'} {heard}", flush=True)
            meas_path.write_text(json.dumps(meas, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
