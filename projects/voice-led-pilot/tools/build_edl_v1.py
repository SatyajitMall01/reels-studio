#!/usr/bin/env python3
"""EDL v1: pictures to the locked radio edit v5A (run sheet step 5). Cuts 1 frame before each clause onset (measured on
the VO stem's waveform), one subject per line, nobody twice, each shot inside its measured steady window
(projects/men-sit-alone/analysis/footage_review_motion.txt, read-only).

Framing: the 16:9 film frame inside 9:16 (the director's saved references: 23 of 30 horizontal with bars), full camera
width on landscape shots (Scale 28.125 after the clip's checked rotation); the two vertical shots (C087, C090) fill the
width and are positioned so the band shows the man. Black bars from a letterbox overlay; Hinglish subtitles (Roman,
exactly what's said; director, Checkpoint 0) in the lower bar, small serif, clear of the bottom 320 px.
Sequence 25 fps: 30 fps clips are conformed by interpretation (rate 25/30 = 0.8333 camera s per reel s, CLAUDE.md §3).

Usage: .venv/bin/python projects/voice-led-pilot/tools/build_edl_v1.py
Writes analysis/edl_v1.json, renders/overlays/letterbox.png, renders/overlays/subs/sub_NN.png
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
REL = "projects/voice-led-pilot"
ORIENT = json.loads((ROOT / "projects/men-sit-alone/analysis/orientation.json").read_text())
FPS = 25
BAND_H = 608                       # 1080 × 9/16
BAND_TOP = (1920 - BAND_H) // 2    # 656
FONT = "/System/Library/Fonts/Supplemental/Baskerville.ttc"


def clip(c: str) -> str:
    return str(next((REEL / "raw" / "b-roll").glob(f"*_{c}.mov")).relative_to(ROOT))


def native_fps(c: str) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate", "-of", "default=nw=1:nk=1",
                        str(ROOT / clip(c))], capture_output=True, text=True).stdout.strip().splitlines()[0].strip(",")
    n, d = r.split("/")
    return float(n) / float(d)


# (name, clip, start, end, src_in, line, shows, extra framing)
SHOTS = [
    ("01_C083", "C083", 0.00, 4.20, 0.30, "L1 Ek hafte tak maine akele baithe aadmiyon ko film kiya.",
     "a man alone on a bus-stop bench, head down over his phone", {}),
    ("02_C087", "C087", 4.20, 5.12, 0.50, "L2 Footpath pe,", "the man in the white shirt sitting on the footpath against the wall",
     {"vertical_center": 0.44}),
    ("03_C090", "C090", 5.12, 6.04, 0.20, "L2 Scooter pe,", "a man sitting on his scooter in the night lane, phone to his ear",
     {"vertical_center": 0.50}),
    ("04_C095", "C095", 6.04, 7.40, 2.00, "L2 Dukaan mein.", "the vendor sitting alone in his stall", {}),
    ("05_C073", "C073", 7.40, 10.52, 4.90, "L3 Koi kuch kehta nahi. Bas baithe rehte hain.",
     "two men on separate park benches, not talking, just sitting", {}),
    ("06_C094", "C094", 10.52, 12.12, 0.50, "L4 Duniya bhaagti rehti hai,", "traffic blurring past an auto rickshaw", {}),
    ("07_C092", "C092", 12.12, 13.76, 0.10, "L4 woh ruke rehte hain.", "the old barefoot man standing still while the street moves past", {}),
    ("08_C066", "C066", 13.76, 17.56, 1.00, "L5 Phir… maine camera neeche kiya.", "the camera looks down: the narrator's own legs, red Converse on the grass", {}),
    ("09_C082", "C082", 17.56, 23.60, 0.00, "L6 Main bhi unmein se ek hoon.", "the narrator's feet on a ledge among fallen flowers: he sits alone too", {"fade_out": 15}),
]
SUBS = [  # (text, start, end): from the clause onset (waveform) to the next clause or ~0.4 s after the line
    ("Ek hafte tak maine akele baithe\naadmiyon ko film kiya.", 0.21, 3.95),
    ("Footpath pe,", 4.26, 5.17), ("Scooter pe,", 5.17, 6.08), ("Dukaan mein.", 6.08, 7.10),
    ("Koi kuch kehta nahi.", 7.45, 8.70), ("Bas baithe rehte hain.", 8.70, 10.30),
    ("Duniya bhaagti rehti hai,", 10.59, 12.16), ("woh ruke rehte hain.", 12.16, 13.20),
    ("Phir… maine camera neeche kiya.", 13.83, 16.90),
    ("Main bhi unmein se ek hoon.", 17.62, 19.70),
]


def letterbox(path: Path) -> None:
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, BAND_TOP, 1080, BAND_TOP + BAND_H - 1], fill=(0, 0, 0, 0))
    im.save(path)


def subtitle(text: str, path: Path) -> None:
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 46)
    y = BAND_TOP + BAND_H + 70
    for row in text.split("\n"):
        d.text((540, y), row, font=f, fill=(242, 238, 228, 255), anchor="ma")
        y += 60
    im.save(path)


def main() -> None:
    ov = REEL / "renders" / "overlays"
    (ov / "subs").mkdir(parents=True, exist_ok=True)
    letterbox(ov / "letterbox.png")
    shots = []
    for name, c, s, e, src, line, shows, x in SHOTS:
        fps = native_fps(c)
        rate = round(FPS / fps, 4) if abs(fps - FPS) > 0.5 else 1.0
        rot = ORIENT.get(c, {}).get("premiere_rotation", 0)
        sh = {"name": name, "start": s, "end": e, "clip": clip(c), "src_in": src, "rate": rate, "rotation": rot,
              "line": line.split(" ", 1)[1], "shows": shows}
        if rot:                               # landscape: full camera width in the 16:9 band
            sh["scale"] = 28.125
            sh["pos"] = [540, 960]
        else:                                 # vertical: fill the width, centre the band on the man
            sh["scale"] = 50
            vc = x.get("vertical_center", 0.5)
            sh["pos"] = [540, round(960 - (vc * 1920 - 960))]
        if "fade_out" in x:
            sh["fade_out"] = x["fade_out"]
        sh["note"] = f"{c} native {fps:.0f} fps" + (f", interpreted at {FPS} (rate {rate})" if rate != 1.0 else "")
        shots.append(sh)
    overlays = [{"file": f"{REL}/renders/overlays/letterbox.png", "start": 0.0, "end": 23.6}]
    for i, (t, a, b) in enumerate(SUBS, 1):
        p = ov / "subs" / f"sub_{i:02d}.png"
        subtitle(t, p)
        overlays.append({"file": f"{REL}/renders/overlays/subs/sub_{i:02d}.png", "start": a, "end": b})
    edl = {"fps": FPS, "runtime": 23.6, "shots": shots, "overlays": overlays,
           "audio": [{"file": f"{REL}/renders/previews/voice-led-pilot_radio_v5A.wav", "start": 0.0, "in": 0.0, "gain_db": 0.0,
                      "fade_in": 0, "fade_out": 0.4}],
           "note": "v1 on the locked radio edit v5A; cuts 1 frame before each clause onset; 16:9 band; camera-true; restraint (no moves, hard cuts, fade out at the end)"}
    (REEL / "analysis" / "edl_v1.json").write_text(json.dumps(edl, ensure_ascii=False, indent=1))
    for sh in shots:
        print(f"{sh['name']:8s} {sh['start']:5.2f}–{sh['end']:5.2f} ({sh['end']-sh['start']:.2f} s) src {sh['src_in']} rate {sh['rate']} rot {sh['rotation']} scale {sh['scale']} | {sh['line']}")


if __name__ == "__main__":
    main()
