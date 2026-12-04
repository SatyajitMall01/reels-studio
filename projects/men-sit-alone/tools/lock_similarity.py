#!/usr/bin/env python3
"""Reel-local (men-sit-alone): lock off a handheld clip whose drift includes roll and scale (C087: the wall's top
drifts right while its bottom drifts left), which Position keys alone can't cancel (p4c review major #1).

1. tracks several fixed points on ONE plane (wall grout; never objects at other depths) by NCC against frame 0
   (tools/track_ncc.py), on a 1080×1920 copy;
2. fits a similarity transform per frame (rotation, uniform scale, shift; least squares, Umeyama) from frame 0 to t;
3. warps every full-resolution frame back onto frame 0 (bicubic) and writes a new clip, same size and fps.
   The edges this exposes are hidden by the shot's framing (check with preview_edl.py's black-edge report).

Usage: .venv/bin/python projects/men-sit-alone/tools/lock_similarity.py <in.mp4> -o <out.mp4> --track "x,y,w,h;…"
"""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import track_ncc as tn   # noqa: E402


def fit_similarity(p, q):
    """q ≈ s·R·p + t (p, q: N×2). Returns 2×3 matrix."""
    mp, mq = p.mean(0), q.mean(0); P, Q = p - mp, q - mq
    U, S, Vt = np.linalg.svd(Q.T @ P)
    D = np.diag([1, np.sign(np.linalg.det(U @ Vt))]); R = U @ D @ Vt
    s = (S * np.diag(D)).sum() / (P ** 2).sum()
    t = mq - s * R @ mp
    return np.hstack([s * R, t[:, None]])


def fit_homography(p, q):
    """q ≈ H(p) (N ≥ 4 points on one plane), least squares DLT. Returns the 8 PIL PERSPECTIVE coefficients."""
    A, b = [], []
    for (x, y), (u, v) in zip(p, q):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.lstsq(np.array(A), np.array(b), rcond=None)[0]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("-o", required=True); ap.add_argument("--track", required=True)
    ap.add_argument("--radius", type=int, default=10); ap.add_argument("--frames", type=int, help="only the first N frames (the span the reel uses)")
    ap.add_argument("--smooth", type=int, default=7, help="median-5 then an N-frame moving average on each track (fit jitter)")
    ap.add_argument("--model", choices=["similarity", "homography"], default="similarity",
                    help="homography: a wall seen at an angle, whose perspective changes as the camera tilts (≥ 4 points)")
    a = ap.parse_args()
    boxes = tn.parse(a.track)
    g = tn.gray(a.inp); g = g[:a.frames] if a.frames else g; n = len(g)
    tr = tn.tracks(g, boxes, a.radius)
    if a.smooth > 1:                                         # tracker noise becomes frame-to-frame jitter in the warp
        def sm(v):
            pad = np.pad(v, (2, 2), mode="edge"); med = np.array([np.median(pad[i:i + 5]) for i in range(len(v))])
            k = a.smooth; pad = np.pad(med, (k // 2, k // 2), mode="edge"); return np.convolve(pad, np.ones(k) / k, mode="valid")
        tr = [(np.stack([sm(d[:, 0]), sm(d[:, 1])], 1), p) for d, p in tr]
    c0 = np.array([[x + w / 2, y + h / 2] for x, y, w, h in boxes])
    for b, (d, pk) in zip(boxes, tr):
        print(f"  {b}: x {d[:,0].min():+.1f}…{d[:,0].max():+.1f} y {d[:,1].min():+.1f}…{d[:,1].max():+.1f}  NCC ≥ {pk.min():.2f}")
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                                       "-of", "json", a.inp], capture_output=True, text=True).stdout)["streams"][0]
    FW, FH, fps = probe["width"], probe["height"], probe["r_frame_rate"]
    k = FW / tn.W                                            # tracking scale → full resolution
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}", "-r", fps, "-i", "-",
                            "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", "-x264-params",
                            "colorprim=bt709:transfer=bt709:colormatrix=bt709", a.o], stdin=subprocess.PIPE)
    rot, sc = [], []
    for i in range(n):
        buf = dec.stdout.read(FW * FH * 3)
        if len(buf) < FW * FH * 3: break
        q = c0 + np.array([tr[j][0][i] for j in range(len(boxes))])
        im = Image.frombytes("RGB", (FW, FH), buf)
        if a.model == "homography":
            Hc = fit_homography(c0 * k, q * k)
            def hp(x, y):
                w = Hc[6] * x + Hc[7] * y + 1
                return np.array([(Hc[0] * x + Hc[1] * y + Hc[2]) / w, (Hc[3] * x + Hc[4] * y + Hc[5]) / w])
            r = np.array([np.hypot(*(hp(x, y) - np.array([u, v]))) for (x, y), (u, v) in zip(c0 * k, q * k)])
            rot.append(r.max()); sc.append(r.mean())
            out = im.transform((FW, FH), Image.PERSPECTIVE, tuple(Hc), resample=Image.BICUBIC)
        else:
            M = fit_similarity(c0 * k, q * k)                 # frame-0 coords → frame-i coords (full res)
            rot.append(np.degrees(np.arctan2(M[1, 0], M[0, 0]))); sc.append(np.hypot(M[0, 0], M[1, 0]))
            out = im.transform((FW, FH), Image.AFFINE, tuple(M.ravel()), resample=Image.BICUBIC)
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait(); dec.kill(); dec.wait()    # kill: with --frames the decoder still has frames queued
    if a.model == "homography": print(f"✓ {a.o}: fit residual max {max(rot):.1f} px (full res), mean {np.mean(sc):.1f}, {len(rot)} frames")
    else: print(f"✓ {a.o}: roll {min(rot):+.2f}…{max(rot):+.2f}°, scale {min(sc):.4f}…{max(sc):.4f}, {len(rot)} frames")


if __name__ == "__main__":
    main()
