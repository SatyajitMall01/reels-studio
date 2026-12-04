#!/usr/bin/env python3
"""Reel-local (men-sit-alone): a 2160×3840 calibration chart for measuring Lumetri / ASC CDL slider responses in Premiere.
Rows 0–1319: a 17³ RGB grid (4913 patches, 24 px). Rows 1320–1439: a 256-step grey ramp. Rows 1440–2719: the 12 v5
plates' middle frames (360×640 each, 6×2). Rows 2720–3839: flat 50 % grey (vignette shape).
Writes analysis/calib/chart.png and chart_layout.json. Usage (studio root): .venv/bin/python projects/men-sit-alone/tools/calib_chart.py
"""
import json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
REEL = Path(__file__).resolve().parents[1]
DEC = "scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int"
W, H, P, N = 2160, 3840, 24, 17
img = np.full((H, W, 3), 128, np.uint8)
v = np.round(np.linspace(0, 255, N)).astype(np.uint8)
cells = []
k = 0
for b in range(N):
    for g in range(N):
        for r in range(N):
            row, col = divmod(k, W // P); y, x = row * P, col * P
            img[y:y + P, x:x + P] = (v[r], v[g], v[b]); cells.append([int(v[r]), int(v[g]), int(v[b]), y, x]); k += 1
for i in range(256):
    x0 = 56 + i * 8; img[1320:1440, x0:x0 + 8] = i
meta = json.load(open(REEL / "renders/plates_4k/plates.json"))
for j, (name, p) in enumerate(meta["plates"].items()):
    n = p["head"] + (p["reel_end_frame"] - p["reel_start_frame"]) // 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(REEL.parents[1] / p["file"]), "-vf", f"select=eq(n\\,{n}),{DEC},scale=360:640:flags=area",
                          "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(640, 360, 3); y, x = 1440 + (j // 6) * 640, (j % 6) * 360
    img[y:y + 640, x:x + 360] = f
Image.fromarray(img).save(REEL / "analysis/calib/chart.png")
json.dump({"patch": P, "cells": cells, "ramp": {"y": [1320, 1440], "x0": 56, "step": 8}, "frames": [1440, 2720], "flat": [2720, 3840]},
          open(REEL / "analysis/calib/chart_layout.json", "w"))
print("✓ chart.png", len(cells), "patches")
