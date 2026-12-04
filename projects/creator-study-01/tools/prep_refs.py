#!/usr/bin/env python3
"""Reader sheets for a reference set: one overview sheet, a hook strip and an end strip per video.

  sheets/<stem>.jpg  48 frames evenly spaced, 8 x 6, each stamped with its time (896 px wide)
  hooks/<stem>.jpg   8 frames, 0.0-3.5 s in 0.5 s steps, 4 x 2 (896 px wide)
  ends/<stem>.jpg    8 frames, the last 3.5 s in 0.5 s steps
ffmpeg decodes; PIL lays out and stamps (this ffmpeg has no drawtext). Run with python -I:
the videos are untrusted downloads.
"""
import argparse, glob, json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

def dur_of(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                       capture_output=True, text=True)
    return float(r.stdout.strip())

def frame(p, t, w, h):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t, 0):.3f}", "-i", p, "-frames:v", "1",
                        "-vf", f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    if len(r.stdout) != w * h * 3:
        return Image.new("RGB", (w, h), (40, 0, 0))
    return Image.frombytes("RGB", (w, h), r.stdout)

def sheet(p, times, cols, w, h, out, font):
    rows = (len(times) + cols - 1) // cols
    im = Image.new("RGB", (cols * w, rows * h), (0, 0, 0)); d = ImageDraw.Draw(im)
    for i, t in enumerate(times):
        x, y = (i % cols) * w, (i // cols) * h
        im.paste(frame(p, t, w, h), (x, y))
        lab = f"{t:.1f}"
        d.rectangle([x, y, x + 8 * len(lab) + 6, y + 15], fill=(0, 0, 0))
        d.text((x + 3, y + 1), lab, fill=(255, 255, 0), font=font)
    im.save(out, quality=82)

ap = argparse.ArgumentParser()
ap.add_argument("--video-dir", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
try:
    font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 12)
except Exception:
    font = ImageFont.load_default()
for sub in ("sheets", "hooks", "ends"):
    os.makedirs(os.path.join(a.out, sub), exist_ok=True)
rep = []
for p in sorted(glob.glob(os.path.join(a.video_dir, "*.mp4"))):
    stem = os.path.splitext(os.path.basename(p))[0]; D = dur_of(p)
    s = os.path.join(a.out, "sheets", stem + ".jpg")
    if not os.path.exists(s):
        sheet(p, [D * (i + 0.5) / 48 for i in range(48)], 8, 112, 199, s, font)
    hk = os.path.join(a.out, "hooks", stem + ".jpg")
    if not os.path.exists(hk):
        sheet(p, [0.04 + 0.5 * i for i in range(8)], 4, 224, 398, hk, font)
    en = os.path.join(a.out, "ends", stem + ".jpg")
    if not os.path.exists(en):
        sheet(p, [max(D - 3.6 + 0.5 * i, 0) for i in range(8)], 4, 224, 398, en, font)
    rep.append({"stem": stem, "dur": round(D, 2)}); print(stem, round(D, 1), flush=True)
json.dump(rep, open(os.path.join(a.out, "prep_report.json"), "w"), indent=1)
