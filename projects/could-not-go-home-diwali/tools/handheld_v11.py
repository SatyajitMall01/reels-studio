"""v11 (reel-local, 2026-11-16): put the director's own handheld camera path on an AI insert, path only, no grain.

Review v11 #2: Kling's diya (12) is locked off (jitter 0.09 px) between the director's handheld shots and reads as a still.
The path is the one tools/blend_v10.py measured on the director's handheld shots (13, 14, 16, 18, 09: detrended, chained,
x1.25) and saved for 12 in analysis/v10_notes/blend_v10.json ("path_window_px", 88 frames, window px). It is applied as a
sub-pixel move inside a 2 % zoom, exactly as blend_v10.py's move(). No grain is added (v11 don't-do list).
Usage (reel folder): ../../.venv/bin/python tools/handheld_v11.py <src.mov> <dst.mov> --key 12 --scale 0.5634 [--frames 88]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import blend_v10 as b  # noqa: E402  (read, move, ZOOM)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--key", default="12")
    ap.add_argument("--scale", type=float, required=True, help="the clip's Premiere scale as a fraction (window px per source px)")
    ap.add_argument("--w", type=int, default=1920); ap.add_argument("--h", type=int, default=1080)
    a = ap.parse_args()
    pth = np.array(json.loads(Path("analysis/v10_notes/blend_v10.json").read_text())[a.key]["path_window_px"], np.float32)
    X = b.read(a.src, a.w, a.h)
    if len(X) > len(pth):
        sys.exit(f"path has {len(pth)} frames, clip {len(X)}")
    pth = pth[:len(X)] - pth[:len(X)].mean(0)
    src_px = pth / a.scale
    print(f"{len(X)} frames, path rms {np.sqrt((pth ** 2).sum(1).mean()):.2f} window px = {np.sqrt((src_px ** 2).sum(1).mean()):.2f} source px")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv422p10le", "-s", f"{a.w}x{a.h}", "-r", "25",
                            "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-i", "-",
                            "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", a.dst], stdin=subprocess.PIPE)
    for i, (Y, U, V) in enumerate(X):
        dx, dy = src_px[i]
        planes = [np.clip(np.rint(b.move(p, dx, dy, d)), 0, 1023).astype(np.uint16) for p, d in ((Y, 1), (U, 2), (V, 2))]
        enc.stdin.write(b"".join(p.tobytes() for p in planes))
    enc.stdin.close(); enc.wait()
    print("->", a.dst)


if __name__ == "__main__":
    main()
