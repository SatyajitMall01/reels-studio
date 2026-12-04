#!/usr/bin/env python3
"""Checkpoint 0b phone copies: each candidate voice reads the approved lines in order, over the song at the
level the director will set at upload (~20 %), on a still card. Reel-local tool (voice-led pilot).

Usage: .venv/bin/python projects/voice-led-pilot/tools/voice_ab.py
Writes renders/previews/voice_<A|B>_<name>.mp4 (+ .wav)
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REEL = Path(__file__).resolve().parent.parent
VO = REEL / "audio" / "vo"
MUSIC = REEL / "audio" / "music" / "main_pal_do_pal_guide.wav"
OUT = REEL / "renders" / "previews"
SR = 48000
MUSIC_GAIN = 0.20          # the director's planned Instagram music level (~20 %)
LEAD = 0.6                 # seconds before the hook
PAUSE_IN_BEAT = 0.35       # between clauses of one beat (l3a→l3b, l4a→l4b)
PAUSE_BEAT = 0.75          # between beats
PAUSE_TWIST = 1.0          # before the payoff line
ORDER = ["hook", "l2", "l3a", "l3b", "l4a", "l4b", "l5", "l6"]
ROMAN = {"hook": "Ek hafte tak maine akele baithe aadmiyon ko film kiya.",
         "l2": "Footpath pe. Scooter pe. Dukaan mein.",
         "l3a": "Koi kuch kehta nahi.", "l3b": "Bas baithe rehte hain.",
         "l4a": "Duniya bhaagti rehti hai.", "l4b": "Woh ruke rehte hain.",
         "l5": "Phir maine camera neeche kiya…", "l6": "…main bhi unmein se ek hoon."}

FONT = "/System/Library/Fonts/Supplemental/Baskerville.ttc"


def card(path: Path, title: str, sub: str) -> None:
    im = Image.new("RGB", (1080, 1920), (14, 14, 16))
    d = ImageDraw.Draw(im)
    big = ImageFont.truetype(FONT, 84)
    mid = ImageFont.truetype(FONT, 44)
    small = ImageFont.truetype(FONT, 40)
    d.text((540, 300), title, font=big, fill=(245, 230, 200), anchor="mm")
    d.text((540, 400), sub, font=mid, fill=(170, 170, 170), anchor="mm")
    y = 620
    for k in ORDER:
        d.text((540, y), ROMAN[k], font=small, fill=(225, 225, 225), anchor="mm")
        y += 110
    d.text((540, 1650), "Song at ~20 % (your planned Instagram level)", font=small, fill=(140, 140, 140), anchor="mm")
    im.save(path)


def build(tag: str, folder: str, label: str) -> Path:
    man = json.loads((VO / folder / "vo_manifest.json").read_text())
    by_id = {x["id"]: x for x in man["lines"]}
    t, starts = LEAD, []
    for i, k in enumerate(ORDER):
        starts.append((k, round(t, 3)))
        t += by_id[k]["dur_s"]
        nxt = ORDER[i + 1] if i + 1 < len(ORDER) else None
        if nxt in ("l3b", "l4b"):
            t += PAUSE_IN_BEAT
        elif nxt == "l6":
            t += PAUSE_TWIST
        elif nxt:
            t += PAUSE_BEAT
    total = t + 1.2
    inputs, filt = ["-i", str(MUSIC)], [f"[0:a]atrim=0:{total:.3f},volume={MUSIC_GAIN},aformat=sample_rates={SR}:channel_layouts=stereo[m]"]
    labels = ["[m]"]
    for n, (k, s) in enumerate(starts, start=1):
        inputs += ["-i", str(REEL.parent.parent / by_id[k]["file"])]
        ms = int(s * 1000)
        filt.append(f"[{n}:a]aformat=sample_rates={SR}:channel_layouts=stereo,adelay={ms}|{ms}[v{n}]")
        labels.append(f"[v{n}]")
    filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,alimiter=limit=0.89[out]")
    OUT.mkdir(parents=True, exist_ok=True)
    wav = OUT / f"voice_{tag}_{folder}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]", "-ar", str(SR), str(wav)], check=True)
    png = OUT / f"voice_{tag}_{folder}.png"
    card(png, f"Voice {tag}", label)
    mp4 = OUT / f"voice_{tag}_{folder}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "25", "-i", str(png), "-i", str(wav),
                    "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", str(mp4)], check=True)
    (OUT / f"voice_{tag}_{folder}_starts.json").write_text(json.dumps({"starts": starts, "total_s": round(total, 3)}, indent=1))
    print(f"{mp4.relative_to(REEL)}: {total:.1f} s, starts {starts}")
    return mp4


if __name__ == "__main__":
    build("A", "designed", "VLP Narrator (designed: male, low, Indian accent)")
    build("B", "demo", "Demo Voice (VoiceStudio's bundled original)")
