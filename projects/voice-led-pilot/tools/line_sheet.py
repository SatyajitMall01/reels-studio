#!/usr/bin/env python3
"""Pictures to the fixed audio (run sheet step 5): per line, upright frames of each candidate clip across its steady
window, labelled, so a shot is picked by what it shows (skill Phase 2, line table). Rotation from Men Sit Alone's
checked orientation.json (read-only).

Usage: .venv/bin/python projects/voice-led-pilot/tools/line_sheet.py
Writes analysis/picks/<line>.jpg
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
RAW = REEL / "raw" / "b-roll"
ORIENT = json.loads((ROOT / "projects/men-sit-alone/analysis/orientation.json").read_text())
FONT = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 22)
SMALL = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 18)

# line -> [(clip, [times], note)]  (times inside the measured steady windows, footage_review_motion.txt)
LINES = {
    "L1 'Ek hafte tak maine akele baithe aadmiyon ko film kiya'": [
        ("C083", [0.5, 1.5, 2.5, 3.5, 4.5], "bus-stop bench, phone; steady 0–5 s"),
        ("C073", [1.0, 3.0, 5.0, 6.8, 7.4], "park, far bench; steady 6.5–7.5"),
        ("C087", [0.5, 1.5, 2.5, 3.5], "footpath wall, phone (vertical)")],
    "L2 'Footpath pe, Scooter pe, Dukaan mein'": [
        ("C087", [0.5, 1.5, 2.5, 3.5], "FOOTPATH: white shirt on the pavement (vertical)"),
        ("C088", [0.5, 1.2, 2.0, 2.4], "footpath, 2nd angle (vertical)"),
        ("C090", [0.2, 0.6, 1.0, 1.4], "SCOOTER: night lane, phone to ear (vertical)"),
        ("C095", [1.0, 2.5, 4.0, 5.5], "DUKAAN: vendor in his stall"),
        ("C096", [0.3, 1.0, 1.6, 2.2], "dukaan: man at a dark shop entrance")],
    "L3 'Koi kuch kehta nahi. Bas baithe rehte hain.'": [
        ("C073", [1.0, 3.0, 5.0, 6.8, 7.4], "park, a man alone on a far bench"),
        ("C097", [0.1, 0.4, 0.7, 1.0], "steps by a shop, porters pass (1.2 s)"),
        ("C096", [0.3, 1.0, 1.6, 2.2], "dark shop entrance, sitting")],
    "L4 'Duniya bhaagti rehti hai, woh ruke rehte hain'": [
        ("C094", [0.6, 1.2, 1.8, 2.4], "WORLD: auto rickshaw, motion"),
        ("C093", [0.3, 1.0, 1.8, 2.6], "WORLD: porter with a sack"),
        ("C079", [4.0, 6.0, 8.0, 10.0], "WORLD: walkers, park path"),
        ("C092", [0.3, 1.0, 1.6, 1.9], "old barefoot man standing, traffic"),
        ("C097", [0.1, 0.4, 0.7, 1.0], "STILL: man on steps while porters pass")],
    "L5 'Phir… maine camera neeche kiya'": [
        ("C066", [0.5, 3.0, 6.0, 9.0, 10.8], "POV: legs, red Converse on the grass (steady 0–11)"),
        ("C082", [0.5, 2.0, 3.5, 5.0], "POV: red Converse on a ledge, flowers")],
    "L6 'Main bhi unmein se ek hoon'": [
        ("C082", [0.5, 2.0, 3.5, 5.0, 5.8], "POV: ledge, flowers (steady 0–6)"),
        ("C066", [0.5, 3.0, 6.0, 9.0, 10.8], "POV: grass")],
}


def clip_path(c: str) -> Path:
    return next(RAW.glob(f"*_{c}.mov"))


def frame(c: str, t: float, out: Path) -> None:
    rot = ORIENT.get(c, {}).get("rotate", "none")
    vf = {"cw": "transpose=1,", "ccw": "transpose=2,"}.get(rot, "")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t}", "-i", str(clip_path(c)), "-frames:v", "1",
                    "-vf", f"{vf}scale=-2:360", str(out)], check=True)


def main() -> None:
    out = REEL / "analysis" / "picks"
    out.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    for title, cands in LINES.items():
        rows = []
        for c, times, note in cands:
            ims = []
            for t in times:
                f = tmp / f"{c}_{t}.png"
                frame(c, t, f)
                ims.append((t, Image.open(f).convert("RGB")))
            rows.append((c, note, ims))
        wmax = max(sum(im.width + 8 for _, im in ims) for _, _, ims in rows) + 20
        H = 60 + sum(360 + 56 for _ in rows)
        sheet = Image.new("RGB", (wmax, H), (18, 18, 20))
        d = ImageDraw.Draw(sheet)
        d.text((12, 14), title, font=FONT, fill=(245, 230, 200))
        y = 60
        for c, note, ims in rows:
            d.text((12, y), f"{c}  ·  {note}", font=FONT, fill=(255, 255, 255))
            x = 12
            for t, im in ims:
                sheet.paste(im, (x, y + 30))
                d.text((x + 6, y + 34), f"{t:.1f}s", font=SMALL, fill=(255, 230, 0))
                x += im.width + 8
            y += 360 + 56
        name = title.split(" ")[0]
        sheet.save(out / f"{name}.jpg", quality=85)
        print(out / f"{name}.jpg")


if __name__ == "__main__":
    main()
