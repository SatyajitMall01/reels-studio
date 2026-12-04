#!/usr/bin/env python3
"""After cine_bake.py: set each shot's conform rate from the file that actually plays (bakes keep their camera's own,
sometimes variable, frame rate: C094 25, C066 ~30.2, the rest 30). rate = sequence fps / file's average fps (the clip
is interpreted at the sequence rate, CLAUDE.md §3). Usage: .venv/bin/python projects/voice-led-pilot/tools/fix_baked_rates.py <edl_baked.json>
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
p = Path(sys.argv[1])
d = json.loads(p.read_text())
for s in d["shots"]:
    if "clip" not in s:
        continue
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate",
                        "-of", "default=nw=1:nk=1", str(ROOT / s["clip"])], capture_output=True, text=True).stdout.split()[0]
    n, dd = r.split("/")
    fps = float(n) / float(dd)
    rate = 1.0 if abs(fps - d["fps"]) < 0.5 else round(d["fps"] / fps, 4)
    if rate != s.get("rate"):
        print(f"{s['name']}: {fps:.2f} fps → rate {s.get('rate')} → {rate}")
    s["rate"] = rate
p.write_text(json.dumps(d, ensure_ascii=False, indent=1))
