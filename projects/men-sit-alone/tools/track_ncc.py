#!/usr/bin/env python3
"""Reel-local (men-sit-alone): track fixed features (a pipe end, wall grout, sign lettering) by normalised
cross-correlation against their first-frame template, the way the reviewer measures drift on an export.

Each template is searched within ±R px of its previous position, always matched against the frame-0 template (so
there's no accumulated drift), with a sub-pixel parabolic peak. Used by stab_keys.py --track, and on its own to measure
the residual of a render:

  .venv/bin/python projects/men-sit-alone/tools/track_ncc.py <video> --start S --end S --track "x,y,w,h;x,y,w,h"
"""
import argparse, subprocess
import numpy as np

W, H = 1080, 1920


def gray(path, start=None, dur=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{start:.3f}"] if start is not None else []) + ["-i", str(path)]
    cmd += (["-t", f"{dur:.3f}"] if dur is not None else []) + ["-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)


def ncc_map(img, tpl):
    """NCC of tpl at every offset inside img (img bigger than tpl), via sliding windows."""
    from numpy.lib.stride_tricks import sliding_window_view
    th, tw = tpl.shape
    win = sliding_window_view(img, (th, tw))                 # (oy, ox, th, tw)
    t = (tpl - tpl.mean()) / (tpl.std() + 1e-6)
    m = win.mean(axis=(2, 3), keepdims=True); s = win.std(axis=(2, 3), keepdims=True) + 1e-6
    return (((win - m) / s) * t).mean(axis=(2, 3))


def track(frames, box, R=10):
    x, y, w, h = box; tpl = frames[0][y:y + h, x:x + w]
    pos, out, peak = np.array([0.0, 0.0]), [], []
    for f in frames:
        cx, cy = int(round(pos[0])), int(round(pos[1]))
        x0, y0 = max(0, x + cx - R), max(0, y + cy - R)
        sub = f[y0:min(H, y + cy + h + R), x0:min(W, x + cx + w + R)]
        c = ncc_map(sub, tpl); iy, ix = np.unravel_index(np.argmax(c), c.shape)
        def par(a, i):
            if 0 < i < len(a) - 1:
                d = a[i - 1] - 2 * a[i] + a[i + 1]
                return i + (0.5 * (a[i - 1] - a[i + 1]) / d if abs(d) > 1e-9 else 0)
            return float(i)
        fx, fy = par(c[iy, :], ix), par(c[:, ix], iy)
        pos = np.array([x0 + fx - x, y0 + fy - y]); out.append(pos.copy()); peak.append(float(c[iy, ix]))
    return np.array(out), np.array(peak)


def tracks(frames, boxes, R=10):
    return [track(frames, b, R) for b in boxes]


def parse(s):
    return [tuple(int(v) for v in b.split(",")) for b in s.split(";")]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--start", type=float); ap.add_argument("--end", type=float)
    ap.add_argument("--track", required=True); ap.add_argument("--radius", type=int, default=10)
    a = ap.parse_args()
    f = gray(a.video, a.start, (a.end - a.start) if a.end else None)
    for b, (d, p) in zip(parse(a.track), tracks(f, parse(a.track), a.radius)):
        print(f"{b}: x {d[:,0].min():+.1f}…{d[:,0].max():+.1f}  y {d[:,1].min():+.1f}…{d[:,1].max():+.1f} px  "
              f"(step ≤ {np.abs(np.diff(d, axis=0)).max():.1f}, NCC {p.min():.2f}–{p.max():.2f})")


if __name__ == "__main__":
    main()
