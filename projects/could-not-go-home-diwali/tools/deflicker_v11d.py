"""v11d (reel-local, 2026-11-16): even out the fountain light on the Kling cracker insert (19).

Director, Checkpoint 2 on v11c: 19's fountain light "reads as flicker". Measured on the source
(renders/gen/v11/S19_kling2_conf25.mov, 80 frames): the frame brightness climbs for 16 frames and
then drops in one frame (frames 21, 37, 53, 69: -10 %, -26 %, -10 %, -15 %), a sawtooth from the
generation, not a fountain. The drop is global but not a flat gain (the darker tones fall more), so
each frame gets a global tone curve that maps its own luma quantiles onto the temporally smoothed
quantiles (gaussian, sigma frames). Global per frame: sparks, smoke and the man keep their own
motion and detail; only the frame-wide light level is evened out, and the fountain's growth over
the shot (a slow trend) stays. Chroma follows the same brightness ratio, taken from a blurred luma
so the shadows' noise isn't amplified.

v11d-2 (review FAIL on the global curve): the sawtooth isn't even across the frame (at the 30.00 drop the plume
fell ~29 %, the floor under the man 45 %, his shirt 13 %), so one curve per frame over-corrected the man and the floor
and they pulsed against the plume. Default mode is now `local`: a spatially low-passed gain map. Per frame, the luma
above black is blurred (gaussian, --sigma-px source px), smoothed over time per position (gaussian, --sigma frames),
and the ratio smoothed/actual is the gain at that place (clamped), upsampled and applied to luma and chroma. The man,
the floor and the plume each get their own ratio; a spark burst in the plume is answered in the plume only.
`--mode global` keeps the first method for the record.
Sweep on 19 (reviewer's patches, largest 1-frame step: shirt / bright floor / plume; source 12 / 30 / 21 %):
global 27 / 9 / 17 (FAIL: counter-phase on the man); local 120 px 3.3 / 6.7 / 5.0; 80 px 2.7 / 7.1 / 3.4;
40 px 2.5 / 5.4 / 2.0; **24 px 2.4 / 3.3 / 1.6 (used, v11e)**. 24 px holds its 0.6..1.8 limits in ~1 % of the frame
(dark drifting smoke, upper right); 1:1 crops show no ghosting or halo there. `--mode sawtooth` (regress each place
on the floor-and-shirt sawtooth) under-corrected the floor (-16 % left at 30.00) because the seam also reshapes the
glow, so it isn't used.

Not the studio's mains deflicker (CR-20261023, a 10 Hz lock-in per tile): this is a one-off
sawtooth, so a temporal low-pass of the tone distribution is the right tool.
Usage (reel folder): ../../.venv/bin/python tools/deflicker_v11d.py <src.mov> <dst.mov> [--sigma 6]
"""
import argparse
import subprocess

import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, zoom

W, H = 1920, 1080
P = np.r_[0.2, 0.5, np.arange(1, 100, 2.0), 99.5, 99.8]


def frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "yuv422p10le", "-"],
                         stdout=subprocess.PIPE)
    ny, nc = W * H, (W // 2) * H
    while True:
        b = p.stdout.read((ny + 2 * nc) * 2)
        if len(b) < (ny + 2 * nc) * 2:
            break
        a = np.frombuffer(b, np.uint16)
        yield (a[:ny].reshape(H, W).astype(np.float32), a[ny:ny + nc].reshape(H, W // 2).astype(np.float32),
               a[ny + nc:].reshape(H, W // 2).astype(np.float32))
    p.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--sigma", type=float, default=6.0, help="temporal smoothing, frames")
    ap.add_argument("--mode", choices=["local", "sawtooth", "global"], default="local")
    ap.add_argument("--sigma-px", type=float, default=24.0, help="local mode: spatial blur of the gain map, source px")
    ap.add_argument("--clamp", type=float, nargs=2, default=[0.6, 1.8], help="local mode: gain limits")
    a = ap.parse_args()
    if a.mode == "local":
        return local(a)
    if a.mode == "sawtooth":
        return sawtooth(a)

    q = np.array([np.percentile(Y[::4, ::4], P) for Y, _, _ in frames(a.src)])  # (n, len(P)) code values
    Q = gaussian_filter1d(q, a.sigma, axis=0, mode="nearest")
    n = len(q)
    lum_before = []
    lum_after = []
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv422p10le", "-s", f"{W}x{H}",
                            "-r", "25", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709",
                            "-color_trc", "bt709", "-i", "-", "-c:v", "prores_ks", "-profile:v", "3",
                            "-pix_fmt", "yuv422p10le", a.dst], stdin=subprocess.PIPE)
    for i, (Y, U, V) in enumerate(frames(a.src)):
        src_k = np.maximum.accumulate(np.r_[0.0, q[i], 1023.0] + np.arange(len(P) + 2) * 1e-3)
        dst_k = np.maximum.accumulate(np.r_[0.0, Q[i], 1023.0])
        Yn = np.interp(Y, src_k, dst_k)
        # chroma: same brightness ratio as the luma, from a blurred luma (1/8 res) so the shadow noise stays put
        yb = gaussian_filter(Y[::8, ::8], 2.0)
        r = (np.interp(yb, src_k, dst_k) - 64 + 8) / (yb - 64 + 8)
        r = np.clip(r, 0.7, 1.45)
        rc = zoom(r, (H / r.shape[0], (W // 2) / r.shape[1]), order=1)[:H, :W // 2]
        Un, Vn = 512 + (U - 512) * rc, 512 + (V - 512) * rc
        lum_before.append(Y[::4, ::4].mean()); lum_after.append(Yn[::4, ::4].mean())
        planes = [np.clip(np.rint(p), 0, 1023).astype(np.uint16) for p in (Yn, Un, Vn)]
        enc.stdin.write(b"".join(p.tobytes() for p in planes))
    enc.stdin.close(); enc.wait()
    lb, la = np.array(lum_before), np.array(lum_after)
    st = lambda v: np.abs(np.diff(v) / v[:-1] * 100)
    print(f"{n} frames, sigma {a.sigma}: largest frame-to-frame step {st(lb).max():.1f} % -> {st(la).max():.1f} %, "
          f"steps over 6 %: {(st(lb) > 6).sum()} -> {(st(la) > 6).sum()}")
    print("before", " ".join(f"{v:.0f}" for v in lb))
    print("after ", " ".join(f"{v:.0f}" for v in la))
    print("->", a.dst)


def local(a, k=8):
    """Gain map per frame: temporally smoothed local luma over actual local luma (both blurred, above black)."""
    lo = np.array([Y.reshape(H // k, k, W // k, k).mean((1, 3)) for Y, _, _ in frames(a.src)])  # (n, 135, 240)
    s_cells = a.sigma_px / k
    B = np.array([gaussian_filter(np.maximum(f - 64, 0) + 4, s_cells, mode="nearest") for f in lo])
    T = gaussian_filter1d(B, a.sigma, axis=0, mode="nearest")
    G = np.clip(T / B, *a.clamp)
    G = np.array([gaussian_filter(g, s_cells / 3, mode="nearest") for g in G])
    print(f"{len(G)} frames, gain range {G.min():.2f}..{G.max():.2f}, frames clipped at a limit: "
          f"{int(((G <= a.clamp[0] + 1e-3) | (G >= a.clamp[1] - 1e-3)).any((1, 2)).sum())}")
    apply_gain(a, G)


def apply_gain(a, G):
    """Multiply luma above black and chroma by the gain map G (n, h, w), upsampled bilinear to the frame."""
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv422p10le", "-s", f"{W}x{H}",
                            "-r", "25", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709",
                            "-color_trc", "bt709", "-i", "-", "-c:v", "prores_ks", "-profile:v", "3",
                            "-pix_fmt", "yuv422p10le", a.dst], stdin=subprocess.PIPE)
    for i, (Y, U, V) in enumerate(frames(a.src)):
        g = zoom(G[i], (H / G.shape[1], W / G.shape[2]), order=1)[:H, :W]
        gc = g[:, ::2]
        Yn = 64 + (Y - 64) * g
        Un, Vn = 512 + (U - 512) * gc, 512 + (V - 512) * gc
        planes = [np.clip(np.rint(p), 0, 1023).astype(np.uint16) for p in (Yn, Un, Vn)]
        enc.stdin.write(b"".join(p.tobytes() for p in planes))
    enc.stdin.close(); enc.wait()
    print("->", a.dst)


def sawtooth(a, k=8):
    """Remove only the part of each place's light that follows the generation's sawtooth.

    s(t): the high-passed log luma of a static, lit reference (the man's shirt and the bright floor by the cone, the
    reviewer's patches; window px / 0.5634 = source px). Every position's own high-passed log luma is regressed on s(t)
    over the shot, giving its amplitude a(x) (spatially smoothed, 0..2); the gain is exp(-a(x) s(t)). Smoke drift and
    the plume's own spark bursts don't follow s(t), so they stay.
    """
    lo = np.array([Y.reshape(H // k, k, W // k, k).mean((1, 3)) for Y, _, _ in frames(a.src)])  # (n, 135, 240)
    sc = a.sigma_px / k
    L = np.log(np.array([gaussian_filter(np.maximum(f - 64, 0) + 4, sc, mode="nearest") for f in lo]))
    Hp = L - gaussian_filter1d(L, a.sigma, axis=0, mode="nearest")
    ref = np.zeros(lo.shape[1:], bool)
    ref[160 // k:586 // k, 266 // k:586 // k] = True  # shirt
    nl = (np.median(lo, 0) - 64) / 876
    band = np.zeros_like(ref); band[994 // k:1066 // k, :] = True
    ref |= band & (nl > 0.2) & (nl < 0.55)  # bright floor beside the cone
    s = Hp[:, ref].mean(1)
    amp = (Hp * s[:, None, None]).sum(0) / (s ** 2).sum()
    amp = np.clip(gaussian_filter(amp, sc, mode="nearest"), 0, 2.0)
    G = np.exp(-amp[None] * s[:, None, None])
    sh = amp[160 // k:586 // k, 266 // k:586 // k].mean()
    print(f"{len(G)} frames; sawtooth s(t) {s.min() * 100:+.0f}..{s.max() * 100:+.0f} % (log); amplitude: shirt "
          f"{sh:.2f}, reference {amp[ref].mean():.2f}, frame median {np.median(amp):.2f}, max {amp.max():.2f}; "
          f"gain {G.min():.2f}..{G.max():.2f}")
    apply_gain(a, G)


if __name__ == "__main__":
    main()
