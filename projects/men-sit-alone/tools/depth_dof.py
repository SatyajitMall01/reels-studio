#!/usr/bin/env python3
"""Reel-local (men-sit-alone): physically graded depth of field on a framed shot (Round 5, director: "depth is
gradual … apply this concept on every footage wherever it is applicable").

One virtual lens for the reel (85 mm f/1.4 full frame; analysis/research/depth_of_field_notes.md). The focus plane
runs through the man; every other pixel's blur comes from its distance to that plane, estimated per shot as a
function of frame height (floor and ground planes recede upward; backgrounds sit above, foregrounds below):
  --sigma "y:σ,y:σ,…"   Gaussian sigma (≈ blur disc / 2.5) at frame rows, interpolated between
  --matte cutout.mp4    the man, from a background remover (a cutout on black) → stays sharp
  --keep cx,cy,rx,ry    extra things at his distance (a tin, a sack, a dog), ellipses, ';'-separated
Blur uses normalised convolution on the background only (G(img·(1−α)) / G(1−α)), so the man's colours never bleed
into the blurred background (no halo).

Usage: .venv/bin/python projects/men-sit-alone/tools/depth_dof.py <framed.mp4> -o <out.mp4> --sigma "0:3,1000:2,1700:0,1920:1.2"
          [--matte cutout.mp4] [--keep "640,1100,420,420"]
"""
import argparse, json, subprocess
import numpy as np
from PIL import Image, ImageFilter

LEVELS = [0.0, 0.75, 1.5, 2.5, 4.0, 6.0, 9.0, 12.0]


def reader(path, W, H):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def gblur(a, s):
    if s <= 0: return a
    if a.ndim == 2:
        return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), np.float32) / 255
    chans = [np.asarray(Image.fromarray(np.clip(a[..., c], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), np.float32) for c in range(3)]
    return np.stack(chans, -1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("-o", required=True)
    ap.add_argument("--sigma", required=True); ap.add_argument("--matte"); ap.add_argument("--keep", default="")
    a = ap.parse_args()
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                                    "-of", "json", a.inp], capture_output=True, text=True).stdout)["streams"][0]
    W, H, fps = pr["width"], pr["height"], pr["r_frame_rate"]
    pts = sorted((float(p.split(":")[0]), float(p.split(":")[1])) for p in a.sigma.split(","))
    sig = np.interp(np.arange(H), [p[0] for p in pts], [p[1] for p in pts])[:, None] * np.ones((1, W))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    keep = np.zeros((H, W), np.float32)
    for k in filter(None, a.keep.split(";")):
        cx, cy, rx, ry = (float(v) for v in k.split(","))
        keep = np.maximum(keep, np.clip(1.4 - (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1))
    # level index and blend weight per pixel (static: sigma depends on the row only)
    lv = np.array(LEVELS); i1 = np.clip(np.searchsorted(lv, sig), 1, len(lv) - 1); i0 = i1 - 1
    w = np.clip((sig - lv[i0]) / (lv[i1] - lv[i0]), 0, 1)[..., None]
    used = sorted(set(i0.ravel().tolist()) | set(i1.ravel().tolist()))
    mats = reader(a.matte, W, H) if a.matte else None
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fps, "-i", "-",
                            "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", "-x264-params",
                            "colorprim=bt709:transfer=bt709:colormatrix=bt709", a.o], stdin=subprocess.PIPE)
    n = 0
    for f in reader(a.inp, W, H):
        x = f.astype(np.float32)
        al = keep.copy()
        if mats is not None:
            c = next(mats, None)
            if c is not None:
                lum = c.astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
                al = np.maximum(al, np.clip((lum - 4) / 10, 0, 1))
        al = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(2.5)), np.float32) / 255
        bgw = 1 - al
        stack = {}
        for j in used:
            s = LEVELS[j]
            if s == 0: stack[j] = x; continue
            num = gblur(x * bgw[..., None], s); den = gblur(bgw, s)[..., None]
            stack[j] = np.where(den > 0.02, num / np.maximum(den, 1e-3), gblur(x, s))
        lo = np.zeros_like(x); hi = np.zeros_like(x)
        for j in used:
            m0 = (i0 == j)[..., None]; m1 = (i1 == j)[..., None]
            lo = np.where(m0, stack[j], lo); hi = np.where(m1, stack[j], hi)
        blur = lo * (1 - w) + hi * w
        out = x * al[..., None] + blur * (1 - al[..., None])
        enc.stdin.write(np.clip(out + 0.5, 0, 255).astype(np.uint8).tobytes()); n += 1
    enc.stdin.close(); enc.wait(); print(f"✓ {a.o} ({n} frames)")


if __name__ == "__main__":
    main()
