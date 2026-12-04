#!/usr/bin/env python3
"""Reel-local (men-sit-alone): a modern motion transition between two 9:16 clips, for a sample.

Envato-style "move, rotate, zoom": the outgoing shot punches in and rotates a few degrees with real motion blur
(8 sub-frames averaged per frame), the cut lands at peak speed, the incoming shot settles from the same speed.
Optional 1-frame exposure kick at the cut. Output 1080x1920, 25 fps.

Usage: .venv/bin/python projects/men-sit-alone/tools/motion_tx.py A.mp4 a_out_s B.mp4 b_in_s -o out.mp4
       [--hold 1.2] [--frames 7] [--zoom 1.45] [--rot 7] [--kick 0.25]
"""
import argparse, subprocess
import numpy as np
from PIL import Image

W, H, FPS = 1080, 1920, 25


def read(path, t0, n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", path, "-frames:v", str(n), "-vf",
                          f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    k = len(raw) // (W * H * 3)
    return [Image.frombytes("RGB", (W, H), raw[i * W * H * 3:(i + 1) * W * H * 3]) for i in range(k)]


def xf(im, s, deg):
    big = im.resize((int(W * s), int(H * s)), Image.BILINEAR).rotate(deg, resample=Image.BILINEAR)
    x, y = (big.width - W) // 2, (big.height - H) // 2
    return big.crop((x, y, x + W, y + H))


def blurred(im, s0, s1, r0, r1, sub=8):
    acc = np.zeros((H, W, 3), np.float32)
    for k in range(sub):
        u = k / (sub - 1)
        acc += np.asarray(xf(im, s0 + (s1 - s0) * u, r0 + (r1 - r0) * u), np.float32)
    return acc / sub


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a"); ap.add_argument("a_out", type=float); ap.add_argument("b"); ap.add_argument("b_in", type=float)
    ap.add_argument("-o", required=True); ap.add_argument("--hold", type=float, default=1.2)
    ap.add_argument("--frames", type=int, default=7); ap.add_argument("--zoom", type=float, default=1.45)
    ap.add_argument("--rot", type=float, default=7.0); ap.add_argument("--kick", type=float, default=0.25)
    a = ap.parse_args()
    n, hold = a.frames, int(a.hold * FPS)
    A = read(a.a, a.a_out - (hold + n) / FPS, hold + n)
    B = read(a.b, a.b_in, hold + n)
    ease_in = lambda u: u ** 3            # accelerate into the cut
    ease_out = lambda u: 1 - (1 - u) ** 3  # decelerate out of it
    frames = [np.asarray(f, np.float32) for f in A[:hold]]
    for i in range(n):                    # outgoing: 1 → zoom, 0 → rot
        u0, u1 = ease_in(i / n), ease_in((i + 1) / n)
        frames.append(blurred(A[hold + i], 1 + (a.zoom - 1) * u0, 1 + (a.zoom - 1) * u1, a.rot * u0, a.rot * u1))
    for i in range(n):                    # incoming: zoom → 1, −rot → 0
        u0, u1 = ease_out(i / n), ease_out((i + 1) / n)
        f = blurred(B[i], a.zoom - (a.zoom - 1) * u0, a.zoom - (a.zoom - 1) * u1, -a.rot * (1 - u0), -a.rot * (1 - u1))
        if i == 0 and a.kick: f = f + (255 - f) * a.kick
        frames.append(f)
    frames += [np.asarray(f, np.float32) for f in B[n:n + hold]]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p",
                            "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709", a.o], stdin=subprocess.PIPE)
    for f in frames:
        enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    print(f"✓ {a.o} ({len(frames)} frames)")


if __name__ == "__main__":
    main()
