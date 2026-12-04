"""v11 handwriting type sheet (reel-local, 2026-11-15): the letter lines "written on in handwriting" (HQ brief item 2).

Six handwriting faces already on this Mac (no downloads), each setting L1 "Maa, is baar ghar nahi aa paaunga." in the
v6 corner (bottom-right of the 16:9 window) over shot 01 as graded for v11 (renders/tests/v11/grade_C2.mov), cream
#F5E6C8 with the reel's soft glow + shadow (make_type_v4d.compose). Sizes are matched so the first line is the same
width as v10d's Avenir Next 46, i.e. the same footprint in the frame.
Writes analysis/v11/samples/type_sheet_v11.jpg (phone size, 2 x 3) and type_sheet_v11_full/<id>.png (full window).
Usage (studio root): .venv/bin/python -I projects/could-not-go-home-diwali/tools/type_sheet_v11.py
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REEL = HERE.parent
sys.path.insert(0, str(HERE))
from make_type_v4d import compose, width  # noqa: E402

SUP = "/System/Library/Fonts/Supplemental/"
FACES = [  # id, label, path, ttc index
    ("A", "Bradley Hand Bold", SUP + "Bradley Hand Bold.ttf", 0),
    ("B", "Noteworthy Bold", "/System/Library/Fonts/Noteworthy.ttc", 1),
    ("C", "Snell Roundhand Bold", SUP + "SnellRoundhand.ttc", 1),
    ("D", "SignPainter HouseScript", SUP + "SignPainter.ttc", 0),
    ("E", "Savoye LET", SUP + "Savoye LET.ttc", 0),
    ("F", "Apple Chancery", SUP + "Apple Chancery.ttf", 0),
]
AV = ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", 46, index=5)
ROWS = ["Maa, is baar ghar", "nahi aa paaunga."]
CREAM = (245, 230, 200, 255)
WIN = (0, 606, 1080, 1214)
RIGHT, MY = 930, 38


def frame(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(REEL / "renders/tests/v11/grade_C2.mov"),
                          "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (1080, 1920), raw)


def main():
    out = REEL / "analysis/v11/samples"; (out / "type_sheet_v11_full").mkdir(parents=True, exist_ok=True)
    base = frame(0.9).convert("RGBA")
    target = width(ROWS[0], AV)
    tiles = []
    for fid, label, path, idx in FACES:
        size = 46
        f = ImageFont.truetype(path, size, index=idx)
        size = int(round(46 * target / width(ROWS[0], f) * 1.08))      # a touch larger: handwriting reads smaller
        f = ImageFont.truetype(path, size, index=idx)
        asc, desc = f.getmetrics()
        lh = int((asc + desc) * 0.92)
        y = WIN[3] - MY - lh * len(ROWS)
        spec = []
        for t in ROWS:
            spec.append((t, f, 0, CREAM, RIGHT - width(t, f), y)); y += lh
        im = base.copy(); im.alpha_composite(compose(spec, None))
        win = im.crop(WIN).convert("RGB")
        win.save(out / "type_sheet_v11_full" / f"{fid}.png")
        tiles.append((f"{fid}  {label}  ({size} px)", win))
    lab = ImageFont.truetype(SUP + "Arial Bold.ttf", 22)
    tw, th = 540, 304
    sheet = Image.new("RGB", (tw * 2, 3 * (th + 34)), (12, 12, 12))
    d = ImageDraw.Draw(sheet)
    for i, (txt, win) in enumerate(tiles):
        x, y = (i % 2) * tw, (i // 2) * (th + 34)
        d.text((x + 8, y + 6), txt, font=lab, fill=(240, 210, 80))
        sheet.paste(win.resize((tw, th), Image.LANCZOS), (x, y + 34))
    sheet.save(out / "type_sheet_v11.jpg", quality=92)
    print(out / "type_sheet_v11.jpg", sheet.size)


if __name__ == "__main__":
    main()
