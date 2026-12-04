#!/usr/bin/env python3
"""Reel-local (men-sit-alone): add shallow depth of field to a locked-off clip whose subject stands still
(director, Round 5, on the old barefoot man: "can be recreated to add depth").

A vertical "in focus" capsule follows the standing subject (centre x, half width, top, bottom); outside it the frame
falls off into a lens-like blur that grows with distance from the capsule (two blur levels mixed), so the market
behind melts while his outline and the ground at his feet stay sharp. The capsule is generous and feathered, so his
small head and arm moves stay inside it.

Usage: .venv/bin/python projects/men-sit-alone/tools/focus_falloff.py <in.mp4> -o <out.mp4>
          --capsule 470,300,150,1920 [--feather 160] [--blur 6,14]
"""
import argparse, json, subprocess
import numpy as np
from PIL import Image, ImageFilter


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("-o", required=True)
    ap.add_argument("--capsule", required=True, help="cx,halfwidth,top,bottom in px"); ap.add_argument("--feather", type=float, default=160)
    ap.add_argument("--blur", default="6,14", help="near,far Gaussian radii")
    a = ap.parse_args()
    cx, hw, top, bot = (float(v) for v in a.capsule.split(",")); r1, r2 = (float(v) for v in a.blur.split(","))
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                                    "-of", "json", a.inp], capture_output=True, text=True).stdout)["streams"][0]
    W, H, fps = pr["width"], pr["height"], pr["r_frame_rate"]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = np.maximum(np.abs(xx - cx) - hw, 0); dy = np.maximum(top - yy, 0) + np.maximum(yy - bot, 0)
    d = np.hypot(dx, dy) / a.feather                          # 0 inside the capsule, 1 one feather away
    near = np.clip(d, 0, 1)[..., None]; far = np.clip(d - 1, 0, 1)[..., None]
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fps, "-i", "-",
                            "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-x264-params",
                            "colorprim=bt709:transfer=bt709:colormatrix=bt709", a.o], stdin=subprocess.PIPE)
    n = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        im = Image.frombytes("RGB", (W, H), buf); x = np.asarray(im, np.float32)
        b1 = np.asarray(im.filter(ImageFilter.GaussianBlur(r1)), np.float32); b2 = np.asarray(im.filter(ImageFilter.GaussianBlur(r2)), np.float32)
        out = x * (1 - near) + (b1 * (1 - far) + b2 * far) * near
        enc.stdin.write(np.clip(out + 0.5, 0, 255).astype(np.uint8).tobytes()); n += 1
    enc.stdin.close(); enc.wait(); print(f"✓ {a.o} ({n} frames)")


if __name__ == "__main__":
    main()
