#!/usr/bin/env python3
"""Radio edit (voice-led pilot, run sheet step 4): the approved VO clauses placed on the Instagram song's guide copy,
which plays at the director's one upload level (20 %) for the whole reel. Instagram can't duck, so the lines are
placed between the singer's phrases instead (analysis/song/: Whisper word timings of the guide), not in
music_gaps.py's gaps (2.1 s in 30.1 s, 0 of 8 lines placed).

Reads analysis/radio_v<N>.json:
  {"music": "audio/music/main_pal_do_pal_guide.wav", "music_gain": 0.20, "end_s": 28.2, "music_fade_s": 0.8,
   "vo_manifest": "audio/vo/designed_h/vo_manifest.json", "place": {"hook": 0.15, "l2": 4.10, …},
   "gain_db": {"l6": -1.5}, "card_subtitle": "…"}
Writes renders/previews/voice-led-pilot_radio_v<N>.wav (mix), audio/vo/vo_stem_v<N>.wav (VO only, the _IG audio
before SFX), analysis/radio_v<N>_lines.json (each clause's start/end and word onsets in reel time, for the EDL),
and a phone copy renders/previews/voice-led-pilot_radio_v<N>_phone.mp4.

Usage: .venv/bin/python projects/voice-led-pilot/tools/radio_edit.py projects/voice-led-pilot/analysis/radio_v1.json
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
SR = 48000
FONT = "/System/Library/Fonts/Supplemental/Baskerville.ttc"
ROMAN = {"hook": "Ek hafte tak maine akele baithe aadmiyon ko film kiya.",
         "l2": "Footpath pe, Scooter pe, Dukaan mein.",
         "l3a": "Koi kuch kehta nahi.", "l3b": "Bas baithe rehte hain.",
         "l4a": "Duniya bhaagti rehti hai,", "l4b": "Woh ruke rehte hain.",
         "l5": "Phir… maine camera neeche kiya.", "l6": "Main bhi unmein se ek hoon."}


def words(tr: Path) -> list[dict]:
    d = json.loads(tr.read_text())
    w = d.get("words") or [x for s in d.get("segments", []) for x in s.get("words", [])]
    return [{"t": round(x["start"], 3), "w": (x.get("text") or x.get("word", "")).strip()} for x in w if x.get("type", "word") == "word"]


def main(cfg_path: Path) -> None:
    cfg = json.loads(cfg_path.read_text())
    ver = cfg_path.stem.split("_")[-1]
    man = json.loads((REEL / cfg["vo_manifest"]).read_text())
    by_id = {x["id"]: x for x in man["lines"]}
    end = cfg["end_s"]
    lines = []
    for cid, start in cfg["place"].items():
        x = by_id[cid]
        f = ROOT / x["file"]
        tr = f.parent / "transcripts" / f"{cid}.json"
        lines.append({"id": cid, "start": start, "end": round(start + x["dur_s"], 3), "file": str(f),
                      "words": [{"t": round(start + w["t"], 3), "w": w["w"]} for w in words(tr)] if tr.exists() else []})
    for a, b in zip(lines, lines[1:]):
        assert a["end"] <= b["start"], f"{a['id']} overlaps {b['id']}"
    assert lines[-1]["end"] <= end, "last line runs past the end"

    def mix(with_music: bool, out: Path) -> None:
        inputs, filt, labels = [], [], []
        n = 0
        if with_music:
            inputs += ["-i", str(REEL / cfg["music"])]
            fs = end - cfg["music_fade_s"]
            filt.append(f"[0:a]atrim=0:{end},volume={cfg['music_gain']},afade=t=out:st={fs}:d={cfg['music_fade_s']},"
                        f"aformat=sample_rates={SR}:channel_layouts=stereo[m]")
            labels.append("[m]")
            n = 1
        else:
            filt.append(f"anullsrc=r={SR}:cl=stereo,atrim=0:{end}[m]")
            labels.append("[m]")
        for i, ln in enumerate(lines):
            inputs += ["-i", ln["file"]]
            ms = int(round(ln["start"] * 1000))
            g = cfg.get("gain_db", {}).get(ln["id"], 0)
            filt.append(f"[{n + i}:a]aformat=sample_rates={SR}:channel_layouts=stereo,volume={g}dB,adelay={ms}|{ms}[v{i}]")
            labels.append(f"[v{i}]")
        filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,alimiter=limit=0.89[out]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]",
                        "-t", str(end), "-ar", str(SR), str(out)], check=True)

    prev = REEL / "renders" / "previews"
    prev.mkdir(parents=True, exist_ok=True)
    radio = prev / f"voice-led-pilot_radio_{ver}.wav"
    stem = REEL / "audio" / "vo" / f"vo_stem_{ver}.wav"
    mix(True, radio)
    mix(False, stem)
    (REEL / "analysis" / f"radio_{ver}_lines.json").write_text(json.dumps({"end_s": end, "lines": lines}, ensure_ascii=False, indent=1))

    # phone copy: a still card listing the lines with their reel times
    im = Image.new("RGB", (1080, 1920), (14, 14, 16))
    d = ImageDraw.Draw(im)
    big, small, tiny = ImageFont.truetype(FONT, 76), ImageFont.truetype(FONT, 40), ImageFont.truetype(FONT, 34)
    d.text((540, 260), f"Radio edit {ver}", font=big, fill=(245, 230, 200), anchor="mm")
    d.text((540, 350), cfg.get("card_subtitle", "Voice A · song at 20 %"), font=small, fill=(170, 170, 170), anchor="mm")
    y = 560
    for ln in lines:
        d.text((120, y), f"{ln['start']:5.1f}s", font=tiny, fill=(150, 150, 150), anchor="lm")
        d.text((260, y), ROMAN.get(ln["id"], ln["id"]), font=small, fill=(225, 225, 225), anchor="lm")
        y += 110
    png = prev / f"voice-led-pilot_radio_{ver}.png"
    im.save(png)
    mp4 = prev / f"voice-led-pilot_radio_{ver}_phone.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "25", "-i", str(png), "-i", str(radio),
                    "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", str(mp4)], check=True)
    for ln in lines:
        print(f"{ln['id']:5s} {ln['start']:6.2f}–{ln['end']:6.2f}  {ROMAN.get(ln['id'], '')}")
    print(f"→ {radio.relative_to(REEL)}, {stem.relative_to(REEL)}, {mp4.relative_to(REEL)} ({end} s)")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
