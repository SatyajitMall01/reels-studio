#!/usr/bin/env python3
"""Reel-local (men-sit-alone): lens blur from a real depth map (Round 5, director on the old man frame: "can we have all
video with this clarity, but the background needs natural aperture and progressive blur").

The old `depth_dof.py` guessed depth from frame height, so a near object and a far one at the same height got the same
blur. This one measures depth:
  depth   Depth Anything V2 Small (ONNX, models/depth_anything_v2_small, Apache-2.0) on 8 frames spread through the
          shot, median → one static relative inverse-depth map D per shot (locked-off shots: no depth flicker)
  lens    thin lens: blur disc ∝ |1/d − 1/s| = |D − D_focus| (affine-invariant inverse depth: the unknown offset
          cancels). D_focus is the median D on the focus box (his face). --far sets the disc radius (px) at the far
          background (5th percentile of D); everything else scales from it, so a wall right behind him stays nearly
          sharp and the street beyond goes soft: progressive blur
  render  in linear light with a disc (aperture) kernel, so lights open into round bokeh. The background gathers only
          background pixels (normalised convolution, the man excluded), so he never bleeds into it (no halo). He
          stays the real footage (person matte, 1.5 px feather). Radii ≥ 4 px run at half resolution (blur hides it)

Usage: .venv/bin/python projects/men-sit-alone/tools/depth_lens.py <in.mp4> -o <out.mp4> --focus x0,y0,x1,y1 --far 16
          [--matte cutout.mp4 | --matte-png alpha.png] [--keep "cx,cy,rx,ry;…"] [--depth-png out.png] [--near 0]
"""
import argparse, json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy.signal import fftconvolve

MODEL = Path(__file__).resolve().parents[1] / "models/depth_anything_v2_small/model.onnx"
LEVELS = [0.0, 1.0, 1.75, 2.75, 4.0, 5.5, 7.5, 10.0, 13.0, 17.0, 22.0, 28.0]
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)


def probe(p):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_frames",
                                   "-of", "json", p], capture_output=True, text=True).stdout)["streams"][0]
    return s["width"], s["height"], s["r_frame_rate"], int(s.get("nb_frames", 0) or 0)


def reader(p, W, H):
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = q.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def depth_map(frames, W, H):
    import onnxruntime as ort
    sess = ort.InferenceSession(str(MODEL), providers=["CPUExecutionProvider"])   # CoreML spent minutes compiling
    w, h = 518, 924                                        # multiples of 14, about 9:16
    mean, std = np.array([0.485, 0.456, 0.406], np.float32), np.array([0.229, 0.224, 0.225], np.float32)
    ds = []
    for f in frames:
        x = np.asarray(Image.fromarray(f).resize((w, h), Image.BICUBIC), np.float32) / 255
        x = ((x - mean) / std).transpose(2, 0, 1)[None]
        d = sess.run(None, {"pixel_values": x})[0][0]
        ds.append(np.asarray(Image.fromarray(d.astype(np.float32)).resize((W, H), Image.BICUBIC)))
    D = np.median(np.stack(ds), 0)
    lo, hi = np.percentile(D, 1), np.percentile(D, 99)
    return np.clip((D - lo) / max(hi - lo, 1e-6), 0, 1).astype(np.float32)


def disc(r):
    R = int(np.ceil(r)) + 1
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
    k = np.clip(r + 0.5 - np.sqrt(xx ** 2 + yy ** 2), 0, 1)
    return k / k.sum()


def conv(a, k):
    if a.ndim == 2: return fftconvolve(a, k, mode="same")
    return np.stack([fftconvolve(a[..., c], k, mode="same") for c in range(a.shape[2])], -1)


def half(a):
    return a[: a.shape[0] // 2 * 2, : a.shape[1] // 2 * 2].reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, *a.shape[2:]).mean((1, 3))


def up(a, H, W):
    if a.ndim == 2: return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.BILINEAR))
    return np.stack([np.asarray(Image.fromarray(a[..., c].astype(np.float32)).resize((W, H), Image.BILINEAR)) for c in range(a.shape[2])], -1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("-o", required=True)
    ap.add_argument("--focus", required=True, help="x0,y0,x1,y1: the focus box (his face)")
    ap.add_argument("--far", type=float, required=True, help="disc radius in px at the far background (5th percentile of depth)")
    ap.add_argument("--matte", help="person cutout clip (on black), per frame"); ap.add_argument("--matte-png", help="static person alpha")
    ap.add_argument("--keep", default="", help="extra things in his plane, ellipses cx,cy,rx,ry;… (kept sharp)")
    ap.add_argument("--depth-png", help="save the depth and blur-radius maps for checking")
    ap.add_argument("--near", type=float, default=1.0, help="blur scale for things NEARER than him (0 = background only). p5o, director "
                    "on the bookseller: 'the blur is not natural': a depth model's foreground (road, kerb, leaves) blurred into a "
                    "tilt-shift band on a long lens across a street; he asked for the background to blur")
    ap.add_argument("--zone", type=float, default=0.0, help="depth of field behind him, in inverse-depth units: what sits within "
                    "this much behind him stays sharp, and the blur grows only beyond it (p5q, director on the hero: 'seems [he] is "
                    "floating': the step, dog and sack he sits among blurred while he stayed sharp, so he read as pasted on)")
    ap.add_argument("--cap", type=float, default=0.0, help="max added radius in px (0 = none). For a frame whose far background is "
                    "already lens-blurred (AI bokeh): a steeper --far brings the mid distance (a passing scooter) up to the blur its depth "
                    "implies, and the cap stops the far end from opening further (p5t, director on the old man: 'no actual depth … a scooter "
                    "passes behind … do not overdo it')")
    a = ap.parse_args()
    W, H, fps, n = probe(a.inp)
    F = list(reader(a.inp, W, H)); n = len(F)
    D = depth_map([F[i] for i in np.linspace(0, n - 1, min(8, n)).astype(int)], W, H)
    x0, y0, x1, y1 = (int(v) for v in a.focus.split(","))
    Df = float(np.median(D[y0:y1, x0:x1]))
    m0 = None                                              # focus from his whole matte when there is one (a dark head can read as far)
    if a.matte_png: m0 = np.asarray(Image.open(a.matte_png).convert("L"), np.float32) / 255 > 0.5
    elif a.matte: m0 = (next(reader(a.matte, W, H)).astype(np.float32) @ LUMA - 3) / 5 > 0.5
    if m0 is not None and m0.sum() > 2000: Df = float(np.median(D[m0]))
    far = float(np.percentile(D, 5)); k = a.far / max(Df - far - a.zone, 0.2)   # span floored: a frame whose far end sits near him can't explode the scale
    behind = np.maximum(Df - a.zone - D, 0)                                       # D is inverse depth: D < Df is behind him
    r = np.clip(k * np.where(D < Df, behind, a.near * (D - Df)), 0, LEVELS[-1]).astype(np.float32)
    if a.cap > 0: r = np.minimum(r, a.cap)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    keep = np.zeros((H, W), np.float32)
    for e in filter(None, a.keep.split(";")):
        cx, cy, rx, ry = (float(v) for v in e.split(","))
        keep = np.maximum(keep, np.clip(1.4 - (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1))
    r = r * (1 - keep)
    if a.depth_png:
        Image.fromarray(np.concatenate([(D * 255).astype(np.uint8), (np.clip(r / LEVELS[-1], 0, 1) * 255).astype(np.uint8)], 1)).save(a.depth_png)
        print(f"focus D {Df:.3f}, far D {far:.3f}, k {k:.1f} px per unit; radius p50 {np.median(r):.1f} p95 {np.percentile(r, 95):.1f}")
    lv = np.array(LEVELS); i1 = np.clip(np.searchsorted(lv, r), 1, len(lv) - 1); i0 = i1 - 1
    wt = np.clip((r - lv[i0]) / (lv[i1] - lv[i0]), 0, 1)[..., None]
    used = sorted(set(i0.ravel().tolist()) | set(i1.ravel().tolist()))
    # FFT once per frame, kernels precomputed: conv = irfft2(rfft2(padded image) · rfft2(kernel at the origin))
    from scipy import fft as sfft
    P = int(np.ceil(LEVELS[max(used)])) + 2; shp = (sfft.next_fast_len(H + 2 * P), sfft.next_fast_len(W + 2 * P))
    KF = {}
    for j in used:
        if LEVELS[j] == 0: continue
        kk = disc(LEVELS[j]); R = kk.shape[0] // 2; big = np.zeros(shp, np.float32); big[: kk.shape[0], : kk.shape[1]] = kk
        KF[j] = sfft.rfft2(np.roll(big, (-R, -R), (0, 1)), workers=-1)
    def pad(a): return np.pad(a, ((P, shp[0] - H - P), (P, shp[1] - W - P)) + ((0, 0),) * (a.ndim - 2), mode="reflect")
    static = None
    if a.matte_png: static = np.asarray(Image.open(a.matte_png).convert("L"), np.float32) / 255
    mats = reader(a.matte, W, H) if a.matte else None
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fps, "-i", "-",
                            "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", "-x264-params",
                            "colorprim=bt709:transfer=bt709:colormatrix=bt709", a.o], stdin=subprocess.PIPE)
    for f in F:
        s = static.copy() if static is not None else np.zeros((H, W), np.float32)
        if mats is not None:
            c = next(mats, None)
            if c is not None: s = np.maximum(s, np.clip((c.astype(np.float32) @ LUMA - 3) / 5, 0, 1))
        s = np.maximum(s, (keep > 0.5).astype(np.float32))
        hard = np.asarray(Image.fromarray((s * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)), np.float32) / 255   # exclude his edge from the gather
        soft = np.asarray(Image.fromarray((s * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
        lin = (f.astype(np.float32) / 255) ** 2.2
        hl = np.clip((lin @ LUMA - 0.80) / 0.2, 0, 1)[..., None]
        linb = lin * (1 + 1.5 * hl)                                # clipped lights carry more energy than 1.0: round, bright bokeh
        wb = 1 - hard
        A = sfft.rfft2(pad(np.concatenate([linb * wb[..., None], wb[..., None]], -1)), axes=(0, 1), workers=-1)
        stack = {}
        for j in used:
            if LEVELS[j] == 0: stack[j] = linb; continue
            c4 = sfft.irfft2(A * KF[j][..., None], s=shp, axes=(0, 1), workers=-1)[P:P + H, P:P + W]
            num, den = c4[..., :3], c4[..., 3:4]
            stack[j] = np.where(den > 0.03, num / np.maximum(den, 1e-4), linb)
        lo = np.zeros_like(lin); hi = np.zeros_like(lin)
        for j in used:
            m0 = (i0 == j)[..., None]; m1 = (i1 == j)[..., None]
            lo = np.where(m0, stack[j], lo); hi = np.where(m1, stack[j], hi)
        bg = lo * (1 - wt) + hi * wt
        bg = np.where(r[..., None] < 0.5, lin, bg)                # in focus: the original pixel (no highlight boost)
        y = lin * soft + bg * (1 - soft)
        y = np.clip(y, 0, 1) ** (1 / 2.2)
        enc.stdin.write(np.clip(y * 255 + 0.5, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait(); print(f"✓ {a.o} ({n} frames)")


if __name__ == "__main__":
    main()
