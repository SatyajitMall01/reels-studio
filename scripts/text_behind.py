#!/usr/bin/env python3
"""Put a word, or a graphic card, BEHIND the subject of a shot (occluded by the idol / person), locally and free.

A designed move: only from the brief's effect list, and only on a steady hold.

How: cut the subject out of the shot with HyperFrames' `remove-background` (u2net_human_seg, CPU,
about 4 frames/s at 1080×1920), then stack footage → glowing text (--text) or the card image (--card)
→ subject cut-out. Exactly one of --text and --card is given.
Writes <out>.mov (ProRes 422 HQ, baked) plus <out>_compare.png (three frames) and runs
scripts/frame_scan.py on the result so matte flicker shows up as flags.

Verified on my-reel (2026-10-18):
  works    an idol or person in medium or close-up shot, against a contrasting background (blue Durga):
           clean matte, stable over 2 s of handheld footage, 0 scan flags
  weak     wide shots with a small subject (little to occlude)
  fails    busy, ornate full-frame close-ups (gold Durga): the matte turns to mush
The text is fixed to the screen, so use it on steady holds (scripts/motion_holds.py). On a moving
shot the subject drifts under the word. The model is trained on people; check every new subject type.
A card is cut by the same matte, so it works, is weak and fails on the same shots. A card covers more of
the picture than a word does, so a matte error shows as a larger patch of card on the subject, or of
subject missing from in front of it: read the compare PNG at the subject's edges.

Usage:
  ./.venv/bin/python scripts/text_behind.py <source clip> --in 12.3 --dur 3.0 --text DURGA \
      -o projects/<reel>/renders/behind/s07_C011 [--y 640] [--x-shift 0] [--size 400] \
      [--font "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"] [--color "#F5E6C8"] [--glow "#D4A017"]
--y is the top of the text in 1080×1920 pixels. Put it so the word crosses the subject's head or shoulders
(about 30–55 % occluded), never over the face.

A card in place of the word (a PNG with alpha: a lower third, a label, a stat card, drawn at the size it has
in the 1080×1920 frame):
  ./.venv/bin/python scripts/text_behind.py <source clip> --in 12.3 --dur 3.0 --card graphics/card.png \
      -o projects/<reel>/renders/behind/s07_C011_card [--card-x 120] [--card-y 700] [--card-scale 1.0] [--card-fade 0.3]
--card-x and --card-y are the card's left and top edge in 1080×1920 pixels (left out: centred on that axis).
--card-scale resizes the card first. --card-fade fades the card in over that many seconds; the subject stays
solid throughout. Keep the words on the card clear of the subject, or the subject hides them.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H = 1080, 1920


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", type=Path)
    ap.add_argument("--in", dest="in_s", type=float, required=True)
    ap.add_argument("--dur", type=float, required=True)
    what = ap.add_mutually_exclusive_group(required=True)
    what.add_argument("--text")
    what.add_argument("--card", type=Path, help="PNG with alpha, placed behind the subject in place of the text")
    ap.add_argument("-o", "--out", type=Path, required=True, help="output path without extension")
    ap.add_argument("--y", type=int, default=640)
    ap.add_argument("--x-shift", type=int, default=0)
    ap.add_argument("--size", type=int, default=400)
    ap.add_argument("--font", default="/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf")
    ap.add_argument("--color", default="#F5E6C8")
    ap.add_argument("--glow", default="#D4A017")
    ap.add_argument("--card-x", type=int, help="left edge of the card in px (default: centred)")
    ap.add_argument("--card-y", type=int, help="top edge of the card in px (default: centred)")
    ap.add_argument("--card-scale", type=float, default=1.0)
    ap.add_argument("--card-fade", type=float, default=0.0, help="seconds the card takes to fade in")
    args = ap.parse_args()
    if args.card and not args.card.is_file():
        sys.exit(f"✗ no card image at {args.card}")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="text_behind_") as tmpd:
        tmp = Path(tmpd)
        clip = tmp / "clip.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(args.in_s), "-t", str(args.dur), "-i", str(args.source),
                        "-an", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                        "-c:v", "libx264", "-crf", "12", str(clip)], check=True)
        print("▸ cutting out the subject (CPU)…", flush=True)
        r = subprocess.run(["npx", "hyperframes", "remove-background", str(clip), "-o", str(tmp / "fg.mov"), "--device", "cpu"],
                           capture_output=True, text=True, cwd=tmp)
        if r.returncode != 0 or not (tmp / "fg.mov").exists():
            sys.exit(f"✗ remove-background failed:\n{(r.stdout + r.stderr)[-800:]}")

        rate, graph = [], "[0:v][1:v]overlay=0:0:shortest=1[a];[a][2:v]overlay=0:0:format=auto"
        if args.card:
            card = Image.open(args.card).convert("RGBA")
            if args.card_scale != 1.0:
                card = card.resize((max(1, round(card.width * args.card_scale)), max(1, round(card.height * args.card_scale))),
                                   Image.LANCZOS)
            cx = (W - card.width) // 2 if args.card_x is None else args.card_x
            cy = (H - card.height) // 2 if args.card_y is None else args.card_y
            if cx >= W or cy >= H or cx + card.width <= 0 or cy + card.height <= 0:
                sys.exit(f"✗ the card ({card.width}×{card.height} at {cx},{cy}) lies outside the {W}×{H} frame")
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            layer.paste(card, (cx, cy))
            layer.save(tmp / "text.png")
            print(f"  card {card.width}×{card.height} at {cx},{cy}", flush=True)
            if args.card_fade > 0:      # the card image runs at the clip's frame rate, so the fade steps once a frame
                fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                                      "-of", "csv=p=0", str(clip)], capture_output=True, text=True, check=True).stdout.strip()
                rate = ["-framerate", fps]
                graph = f"[1:v]format=rgba,fade=t=in:st=0:d={args.card_fade}:alpha=1[c];" + graph.replace("[0:v][1:v]", "[0:v][c]")
        else:
            font = ImageFont.truetype(args.font, args.size, layout_engine=ImageFont.Layout.BASIC)
            txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(txt)
            x = (W - d.textlength(args.text, font=font)) / 2 + args.x_shift
            glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(glow).text((x, args.y), args.text, font=font, fill=(*hex_rgb(args.glow), 200))
            d.text((x, args.y), args.text, font=font, fill=(*hex_rgb(args.color), 255))
            Image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(22)), txt).save(tmp / "text.png")

        mov = args.out.with_suffix(".mov")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), *rate, "-loop", "1", "-i", str(tmp / "text.png"), "-i", str(tmp / "fg.mov"),
                        "-filter_complex", graph,
                        "-t", str(args.dur), "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", str(mov)], check=True)
        cmp_png = args.out.parent / (args.out.name + "_compare.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mov), "-vf",
                        f"fps=3/{args.dur},scale=360:640,tile=3x1", "-frames:v", "1", str(cmp_png)], check=True)
    scan = subprocess.run([sys.executable, str(ROOT / "scripts" / "frame_scan.py"), str(mov), "-o", str(args.out.with_suffix(".scan.json"))],
                          capture_output=True, text=True).stdout.strip().splitlines()
    print(f"✓ {mov}\n  compare: {cmp_png}\n  scan: {scan[-1] if scan else '?'}")


if __name__ == "__main__":
    main()
