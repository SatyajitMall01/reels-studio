#!/usr/bin/env python3
"""Reel-local (men-sit-alone): render the v5b colour target video: each shot of the approved v5 master normalised to the
director's iz_hxn reference band and given the ref2 look (tools/ref2_match.py), per shot stats from 6 mid frames.
The Premiere V1 values are then solved against it (tools/fit_v1_grade.py --target … --cube msa_look_ref2).
Usage (studio root): .venv/bin/python projects/men-sit-alone/tools/render_ref2_target.py
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
REEL = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REEL / "tools"))
import ref2_match as rm, scopes as sc
SRC = REEL / "renders/exports/men-sit-alone_v5_master_1080.mov"; OUT = REEL / "renders/previews/v5b_target.mov"
DEC = "scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int"
W, H, FPS = 1080, 1920, 25
edl = json.load(open(REEL / "analysis/edl_v5.json")); shots = edl["shots"]
stats = []
for s in shots:
    ts = sc.sample_times(s["start"], s["end"], 6); X = np.stack([sc.frame_at(SRC, t, 270, 480) for t in ts]); stats.append(rm.stats(X))
json.dump({s["name"]: st for s, st in zip(shots, stats)}, open(REEL / "analysis/research/ref2_shot_stats.json", "w"), indent=1)
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(SRC), "-vf", DEC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "prores_ks", "-profile:v", "3", "-vendor", "apl0", "-pix_fmt", "yuv422p10le",
                        "-vf", "scale=out_range=tv:out_color_matrix=bt709,format=yuv422p10le", "-color_primaries", "bt709",
                        "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", str(OUT)], stdin=subprocess.PIPE)
f = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    t = (f + 0.5) / FPS; i = max(k for k, s in enumerate(shots) if s["start"] <= t + 1e-6) if t >= shots[0]["start"] else 0
    x = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
    y = rm.ref2(rm.normalise(x, stats[i]))
    enc.stdin.write((y * 255 + 0.5).astype(np.uint8).tobytes()); f += 1
enc.stdin.close(); enc.wait(); print(f"✓ {OUT} ({f} frames)")
