#!/usr/bin/env python3
"""Reel-local (men-sit-alone): hero long exposure v11 (director: "shot looks weird").

v7–v10 built the still base from a median of many AI frames, which smears every detail a little (worst on his face),
and the face lift made the smear glow. v11 builds it the way a photographer composites a long exposure:
  base    the mean of a few real, clean frames where nobody crosses him (crisp street, crisp man, natural face)
  streak  the mean of the last 12 frames of the 96 fps interpolated copy (a 1/8 s exposure: smooth, directional)
  key     the streak only where the picture moves: alpha = opacity × smoothstep(|streak − base| from 0.03 to 0.12)
So static areas stay crisp and every passer (in front of him too, as physics says) is a translucent smear.

Usage: .venv/bin/python projects/men-sit-alone/tools/longexp_v11.py --src clip.mp4 --i96 clip_96.mp4 --base 57:64 -o out.mp4
"""
import argparse, subprocess
from collections import deque
import numpy as np

W, H = 1080, 1920


def reader(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--src", required=True); ap.add_argument("--i96", required=True); ap.add_argument("-o", required=True)
    ap.add_argument("--base", default="57:64"); ap.add_argument("--window", type=int, default=12); ap.add_argument("--opacity", type=float, default=0.75)
    ap.add_argument("--protect", default="", help="cx,cy,rx,ry,strength[,fall]: fade the ghosts over his head. With fall: full strength "
                    "inside the ellipse (his face), fading to 0 at radius 1+fall (the soft edge sits on the wall, not on his skin)")
    ap.add_argument("--protect-matte", default="", help="alpha.png: no ghosts over the man (his own outline, eroded 3 px, 2 px feather): "
                    "walkers pass behind his silhouette, so there is no disc, ring or veil (p5d review)")
    ap.add_argument("--lift", default="", help="alpha.png,gain: light the man on the crisp base before the ghosts go on (p5d review: "
                    "his face at 0.13). Holes closed, eroded inward, shadow lift rolling off above 0.7 (no glow, no blown shirt)")
    ap.add_argument("--contact", default="", help="cx,cy,rx,ry,dark;…: soft contact shadows where he touches the step (p5q, director: "
                    "'seems [he] is floating'). Multiplies the still base only (the motion key reads the untouched base)")
    ap.add_argument("--protect-strength", type=float, default=1.0, help="scale for --protect-matte: 1 = no ghosts over him; 0.5 = a walker "
                    "who crosses in front of him passes over him half-seen (p5q: with 1, the walker who crosses in front of him at 0.8–1.4 s "
                    "vanished behind his outline, so he read as pasted in front of nearer people: 'floating')")
    ap.add_argument("--boost", default="", help="cx,cy,rx,ry,opacity,fall: raise the ghost opacity round him, full inside the ellipse, "
                    "fading to --opacity at radius 1+fall (review_p5q option C: a walker who crosses in front of him blocks him like a real "
                    "body for a moment, instead of a veil that turns him into a double exposure)")
    a = ap.parse_args()
    F = np.stack(list(reader(a.src))); n = len(F)
    b0, b1 = map(int, a.base.split(":")); base = F[b0:b1].astype(np.float32).mean(0)
    prot = np.zeros((H, W, 1), np.float32)
    if a.protect:
        from PIL import Image, ImageFilter
        v = [float(t) for t in a.protect.split(",")]; cx, cy, rx, ry, st = v[:5]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        if len(v) > 5:                                    # core mode (p5d review): 1.0 on the face, falloff outside it
            d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2); t = np.clip((1 + v[5] - d) / v[5], 0, 1)
            prot = (st * t * t * (3 - 2 * t))[..., None]
        else:
            e = (np.clip(1.2 - (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1) * 255).astype(np.uint8)
            prot = (np.asarray(Image.fromarray(e).filter(ImageFilter.GaussianBlur(60)), np.float32) / 255 * st)[..., None]
    if a.protect_matte:
        from PIL import Image, ImageFilter
        pm = Image.open(a.protect_matte).convert("L").filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
        pm = np.asarray(pm.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
        prot = np.maximum(prot, pm * a.protect_strength)
    if a.lift:
        from PIL import Image, ImageFilter
        path, g = a.lift.rsplit(",", 1); g = float(g)
        m = Image.open(path).convert("L").filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))   # close the plaid holes
        m = np.asarray(m.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(4)), np.float32)[..., None] / 255
        lum = (base @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None] / 255
        roll = np.clip(1 - lum / 0.7, 0, 1)
        LIFT = 1 + (g - 1) * m * roll                     # static map from the unlifted base: the motion key stays as it was
    else:
        LIFT = None
    if a.contact:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); sh = np.zeros((H, W), np.float32)
        for e in filter(None, a.contact.split(";")):
            cx, cy, rx, ry, dk = (float(v) for v in e.split(","))
            q = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
            sh = np.maximum(sh, dk * np.clip(1 - q, 0, 1) ** 1.5)          # darkest at the contact line, fading out
        from scipy.ndimage import gaussian_filter
        sh = gaussian_filter(sh, 4).astype(np.float32)
        SH = (1 - sh)[..., None]
        LIFT = SH if LIFT is None else LIFT * SH
    OP = a.opacity
    if a.boost:
        v = [float(t) for t in a.boost.split(",")]; cx, cy, rx, ry, bo, fall = v
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        q = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2); t = np.clip((1 + fall - q) / fall, 0, 1)
        OP = (a.opacity + (bo - a.opacity) * t * t * (3 - 2 * t))[..., None]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                            "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-x264-params",
                            "colorprim=bt709:transfer=bt709:colormatrix=bt709", a.o], stdin=subprocess.PIPE)
    buf, acc, k, written, out = deque(), np.zeros((H, W, 3), np.float64), 0, 0, base
    for fr in reader(a.i96):
        buf.append(fr); acc += fr
        if len(buf) > a.window: acc -= buf.popleft()
        if k % 4 == 0 and written < n:
            st = (acc / len(buf)).astype(np.float32)
            d = np.abs(st - base).max(2) / 255
            t = np.clip((d - 0.03) / 0.09, 0, 1); al = OP * (t * t * (3 - 2 * t))[..., None] * (1 - prot)
            out = (base * LIFT if LIFT is not None else base) * (1 - al) + st * al   # the man is lit, the passers are not
            enc.stdin.write(np.clip(out + 0.5, 0, 255).astype(np.uint8).tobytes()); written += 1
        k += 1
    while written < n: enc.stdin.write(np.clip(out + 0.5, 0, 255).astype(np.uint8).tobytes()); written += 1
    enc.stdin.close(); enc.wait(); print(f"✓ {a.o} ({written} frames)")


if __name__ == "__main__":
    main()
