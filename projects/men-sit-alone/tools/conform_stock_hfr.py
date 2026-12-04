#!/usr/bin/env python3
"""Reel-local (men-sit-alone): conform a high-frame-rate handheld stock clip to the reel's 25 fps, locked off and clean.

p5u pregate on the Pexels chai pour (1080×1920, 100 fps, dark, handheld): quality_probe FAIL grain 0.70 (the grade lifts a
dark, noisy clip) and motion_audit REVIEW (a side-to-side sway of ±4–8 px per 1/100 s = ±30 px per 25 fps frame).
  1. measure every 100 fps frame's shift against the previous one (phase correlation on a 2× downscale, sub-pixel by a
     parabola fit on the peak), accumulate, and cancel it (lock-off, about the trajectory's middle);
  2. average each group of N consecutive locked frames into one output frame: noise drops by √N and moving things
     (the pour) get the motion blur of a 1/25 s shutter, as a 25 fps camera would record;
  3. scale about the centre (--scale) so the shifted edges never show; light temporal denoise is left to ffmpeg (optional).

Usage: .venv/bin/python projects/men-sit-alone/tools/conform_stock_hfr.py <in> -o <out.mp4> --ss 0.3 --t 2.0 [--group 4] [--scale 1.06]
"""
import argparse, json, subprocess
import numpy as np
from scipy.ndimage import shift as ndshift, zoom


def probe(p):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                   "-of", "json", p], capture_output=True, text=True).stdout)["streams"][0]
    return s["width"], s["height"]


def frames(p, ss, t, W, H):
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(t), "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    while True:
        b = q.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def subpix(c):
    iy, ix = np.unravel_index(np.argmax(c), c.shape); h, w = c.shape
    def para(m1, m0, p1): d = m1 - 2 * m0 + p1; return 0.0 if abs(d) < 1e-12 else 0.5 * (m1 - p1) / d
    dy = iy + para(c[(iy - 1) % h, ix], c[iy, ix], c[(iy + 1) % h, ix])
    dx = ix + para(c[iy, (ix - 1) % w], c[iy, ix], c[iy, (ix + 1) % w])
    if dy > h / 2: dy -= h
    if dx > w / 2: dx -= w
    return dy, dx


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("-o", required=True)
    ap.add_argument("--ss", type=float, default=0.0); ap.add_argument("--t", type=float, required=True)
    ap.add_argument("--group", type=int, default=4); ap.add_argument("--scale", type=float, default=1.06)
    ap.add_argument("--roi", default="", help="y0,y1: register on this band only (static things: the row of glasses), each frame against the FIRST frame (no drift)")
    a = ap.parse_args(); W, H = probe(a.inp)
    # pass 1: trajectory: each frame against the first, on the static band (p5u: frame-to-frame on the whole frame followed the kettle)
    y0, y1 = (int(v) for v in a.roi.split(",")) if a.roi else (0, H)
    hb = (y1 - y0) // 2
    win = np.outer(np.hanning(hb), np.hanning(W // 2)).astype(np.float32)
    ref, traj = None, []
    for f in frames(a.inp, a.ss, a.t, W, H):
        g = f[y0:y1].astype(np.float32).mean(2)[::2, ::2][:hb] * win
        F = np.fft.rfft2(g - g.mean())
        if ref is None: ref = F; traj.append(np.zeros(2)); continue
        R = ref * np.conj(F); R /= np.maximum(np.abs(R), 1e-9)
        dy, dx = subpix(np.fft.irfft2(R, s=g.shape)); traj.append(np.array([-dy * 2, -dx * 2]))
    traj = np.array(traj); mid = (traj.max(0) + traj.min(0)) / 2
    print(f"trajectory range y {np.ptp(traj[:, 0]):.1f} x {np.ptp(traj[:, 1]):.1f} px over {len(traj)} frames")
    # pass 2: lock, group-average, scale
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "25", "-i", "-",
                            "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", "-x264-params",
                            "colorprim=bt709:transfer=bt709:colormatrix=bt709", a.o], stdin=subprocess.PIPE)
    buf, n = [], 0
    for i, f in enumerate(frames(a.inp, a.ss, a.t, W, H)):
        d = mid - traj[i]                                # move the frame back onto the middle of the path
        x = np.stack([ndshift(f[..., c].astype(np.float32), (-d[0], -d[1]), order=1, mode="nearest") for c in range(3)], -1)
        buf.append(x)
        if len(buf) == a.group:
            m = np.mean(buf, 0); buf = []
            z = zoom(m, (a.scale, a.scale, 1), order=1); zh, zw = z.shape[:2]; y0, x0 = (zh - H) // 2, (zw - W) // 2
            enc.stdin.write(np.clip(z[y0:y0 + H, x0:x0 + W] + 0.5, 0, 255).astype(np.uint8).tobytes()); n += 1
    enc.stdin.close(); enc.wait(); print(f"✓ {a.o} ({n} frames at 25 fps)")


if __name__ == "__main__":
    main()
