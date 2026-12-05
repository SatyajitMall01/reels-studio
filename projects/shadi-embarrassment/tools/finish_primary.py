#!/usr/bin/env python3
"""shadi-embarrassment: per-shot Lumetri primary for the Premiere finish, measured on the ungraded plates.

Reproduces build_reel.py's offline primary (a partial grey-world white balance in linear light, strength 0.3 for AI
scenes and 0.25 for phone clips, plus an exposure lift of at most 0.18 EV on dim day pictures) as Lumetri values, using
the studio's measured Lumetri model (premiere-mcp-reality.md, "Lumetri numeric behaviour"): per 100 units, display-space
log gain R +0.25 / B -0.32 for Temperature, and R, B +0.30 / G -0.12 for Tint; Exposure as linear-light stops.
Measured on one frame per plate, past any fade or dissolve. Writes analysis/finish_primary.json.
"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from build_reel import primary_params  # noqa: E402
from PIL import Image

REEL = Path(__file__).resolve().parent.parent
d = json.load(open(REEL / "renders/build/shadi_v5_finish/FINISH.json"))
edl = {b["id"]: b for b in json.load(open(REEL / "analysis/shadi_v5_finish_edl.json"))["beats"]} if (REEL / "analysis/shadi_v5_finish_edl.json").exists() else {}
rows = []
for k, r in enumerate(d["rows"]):
    if r["kind"] not in ("scene", "clip"):
        rows.append({**r, "lumetri": None}); continue
    fr = min(r["frames"] - 1, 30 if r["id"] == "s46b" else 12)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", r["plate"], "-vf", f"select='eq(n,{fr})',crop=1920:960:0:60", "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    im = Image.frombuffer("RGB", (1920, 960), raw, "raw", "RGB", 0, 1)
    gains = primary_params(im, strength=0.3 if r["kind"] == "scene" else 0.25)
    dlog = np.log(gains) / 2.2                                               # display-space log gains
    dR, dG, dB = [float(x) for x in dlog]
    t = (dR - dB) / 0.0057                                                   # Temperature units
    u = (dR - dG - 0.0025 * t) / 0.0042                                      # Tint units
    c = dG + 0.0012 * u                                                      # what's left is a level change
    ev = 2.2 * c / math.log(2)
    rows.append({**r, "frame": fr, "gains": [round(float(g), 4) for g in gains],
                 "lumetri": {"temperature": round(t, 1), "tint": round(u, 1), "exposure": round(ev, 3)}})
    print(f"{k:2d} {r['beat']:10s} {r['id'][:12]:12s} gains {np.round(gains, 3)} -> temp {t:6.1f} tint {u:6.1f} exp {ev:+.3f}")
json.dump(rows, open(REEL / "analysis/finish_primary.json", "w"), indent=1)
