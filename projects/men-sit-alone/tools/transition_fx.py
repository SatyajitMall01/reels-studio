#!/usr/bin/env python3
"""Reel-local preview pass (men-sit-alone): light-led transitions drawn onto a rendered preview, inside the 16:9 window.

Preview approximations of the designed transitions in brief.md; the final versions are built in After Effects at 4K
(CC Light Sweep + Glow, letterbox matte). Audio is copied untouched.

Types (one entry per cut in <transitions.json>):
  bloom  {"t", "frames", "strength"}  the picture blooms to a warm white around the cut and settles
  sweep  {"t", "frames", "dir"}       a soft diagonal band of warm light crosses the window; the cut sits under it
  slit   {"t", "close_from", "open_frames"}  the 16:9 window squeezes to a glowing line before the cut and opens after

Usage: .venv/bin/python projects/men-sit-alone/tools/transition_fx.py <in.mp4> <transitions.json> -o <out.mp4>
"""
import argparse, json, subprocess
import numpy as np
from PIL import Image, ImageFilter

W, H = 1080, 1920
WARM = np.array([1.0, 0.95, 0.86], np.float32)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate,nb_frames",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
    n, d = out[0].split("/")
    return float(n) / float(d)


def glow(img, sigma):
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma))
    return np.asarray(im, np.float32) / 255


def screen(a, b):
    return 1 - (1 - a) * (1 - b)


def bloom(win, s, strength=1.0):
    s = min(1.0, s * strength)
    g = glow(np.clip(win * 1.6 - 0.25, 0, 1), 22)
    out = screen(win, g * (0.9 * s))
    return out + (WARM - out) * (0.62 * s ** 2)


def sweep(win, p, direction, s):
    h, w = win.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    axis = (xx / w) * direction + (yy / h) * 0.35          # diagonal
    centre = -0.4 + 1.8 * p if direction > 0 else 0.6 - 1.8 * p + 0.35
    band = np.exp(-((axis - centre) / 0.11) ** 2)[..., None]
    light = band * WARM
    out = screen(win, light * 0.95)
    out = screen(out, glow(out * band, 18) * 0.6)
    return out + (WARM - out) * (0.18 * s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("spec"); ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    x0, y0, ww, wh = spec["window"]
    fps = probe(a.inp)
    plan = {}                                               # frame → list of (fn, args)
    for t in spec["transitions"]:
        cut = round(t["t"] * fps)
        if t["type"] in ("bloom", "sweep"):
            n = t.get("frames", 10); half = n / 2
            for k in range(-int(half), int(half) + 1):
                s = np.cos(np.pi * k / (2 * (half + 1))) ** 2
                p = (k + half) / n
                plan.setdefault(cut + k, []).append((t["type"], dict(s=float(s), p=float(p), dir=t.get("dir", 1), strength=t.get("strength", 1.0))))
        elif t["type"] == "slit":
            c0 = round(t["close_from"] * fps); m = t.get("open_frames", 10)
            for f in range(c0, cut):
                q = (f - c0 + 1) / (cut - c0)                # 0→1 closing
                plan.setdefault(f, []).append(("slit", dict(open=1 - (q ** 2) * 0.995)))
            for f in range(cut, cut + m):
                q = (f - cut + 1) / m                        # 0→1 opening
                plan.setdefault(f, []).append(("slit", dict(open=0.005 + 0.995 * (1 - (1 - q) ** 2))))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{fps}", "-i", "-",
                            "-i", a.inp, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "medium", "-crf", "15",
                            "-pix_fmt", "yuv420p", "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                            "-c:a", "copy", a.out], stdin=subprocess.PIPE)
    i = 0; size = W * H * 3
    while True:
        buf = dec.stdout.read(size)
        if len(buf) < size: break
        if i in plan:
            fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
            win = fr[y0:y0 + wh, x0:x0 + ww]
            for kind, kw in plan[i]:
                if kind == "bloom":
                    win = bloom(win, kw["s"], kw["strength"])
                elif kind == "sweep":
                    win = sweep(win, kw["p"], kw["dir"], kw["s"])
                elif kind == "slit":
                    o = kw["open"]; vis = max(2, int(wh * o)); top = (wh - vis) // 2
                    mask = np.zeros((wh, 1, 1), np.float32); mask[top:top + vis] = 1
                    line = np.exp(-((np.arange(wh) - wh / 2) / (3 + 40 * (1 - o))) ** 2)[:, None, None] * (1 - o) ** 0.5
                    win = win * mask + (1 - mask) * 0.0
                    win = screen(win, line * WARM * 0.9)
            fr[y0:y0 + wh, x0:x0 + ww] = np.clip(win, 0, 1)
            buf = (fr * 255 + 0.5).astype(np.uint8).tobytes()
        enc.stdin.write(buf); i += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"✓ {a.out}  ({i} frames, {len(plan)} touched)")


if __name__ == "__main__":
    main()
