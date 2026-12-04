#!/usr/bin/env python3
"""Reel-local (men-sit-alone): lock off a handheld shot with Position keys, the way Premiere's Warp Stabilizer
"No Motion" would, but as plain Motion keys the preview, the pregate and the Premiere build all read.

1. renders the shot alone at its EDL framing (scripts/preview_edl.py, --clean), static position;
2. measures each frame's whole-frame shift against the first by phase correlation (numpy FFT, sub-pixel), on
   a centre-weighted window so passers at the edges count less;
3. writes per-frame Position keys that cancel the shift (centred on the middle of the measured range, so the needed
   margin is half the range), optionally at a new Scale (scaled about the frame centre) and with a reframe offset.

Translation only (no roll, no zoom). Re-run on the output EDL to check the residual (--check).

Usage (studio root):
  .venv/bin/python projects/men-sit-alone/tools/stab_keys.py <edl.json> <shot> -o <out_edl.json>
      [--scale 96] [--dx 60] [--dy 0] [--smooth 3] [--fit 3] [--roi x,y,w,h] [--check]
"""
import argparse, copy, json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
W, H, DS = 1080, 1920, 2           # measure at half resolution


def render(shot, fps, out):
    s = copy.deepcopy(shot); dur = s["end"] - s["start"]
    s["start"], s["end"] = 0.0, round(dur, 3)
    for k in ("dissolve", "fade_in", "fade_out"): s.pop(k, None)
    e = {"fps": fps, "shots": [s]}
    p = Path(out).with_suffix(".json"); p.write_text(json.dumps(e))
    r = subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "scripts/preview_edl.py"), str(p), "-o", out, "--clean"],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stdout + r.stderr)
    return r.stdout


def frames(path):
    w, h = W // DS, H // DS
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)


def shift(a, b, win):
    """(dx, dy) such that b ≈ a moved by (dx, dy), sub-pixel."""
    A = np.fft.fft2((a - a.mean()) * win); B = np.fft.fft2((b - b.mean()) * win)
    R = B * np.conj(A); R /= np.abs(R) + 1e-6
    c = np.fft.ifft2(R).real
    iy, ix = np.unravel_index(np.argmax(c), c.shape)
    def sub(m, i, n):
        l, r = m[(i - 1) % n], m[(i + 1) % n]; d = l - 2 * m[i] + r
        return i + (0.5 * (l - r) / d if abs(d) > 1e-9 else 0)
    fy = sub(c[:, ix], iy, c.shape[0]); fx = sub(c[iy, :], ix, c.shape[1])
    if fy > c.shape[0] / 2: fy -= c.shape[0]
    if fx > c.shape[1] / 2: fx -= c.shape[1]
    return fx * DS, fy * DS


def measure(path, roi=None):
    if TRACK:                                                # NCC on fixed features (tools/track_ncc.py), averaged
        import track_ncc as tn
        tr = tn.tracks(tn.gray(path), TRACK); return np.mean([d for d, _ in tr], axis=0)
    f = frames(path)
    if roi:                                                  # x, y, w, h in output px: track a man-free patch (wall, sign)
        x, y, w_, h_ = (v // DS for v in roi); f = f[:, y:y + h_, x:x + w_]
    h, w = f.shape[1:]
    if TILES:                                                # robust: frame-to-frame, median of a tile grid, accumulated
        th, tw = min(160, h), min(160, w)
        ys = np.linspace(0, h - th, max(1, round(h / th))).astype(int); xs = np.linspace(0, w - tw, max(1, round(w / tw))).astype(int)
        win = np.outer(np.hanning(th), np.hanning(tw)).astype(np.float32)
        acc, out = np.zeros(2), [np.zeros(2)]
        for i in range(1, len(f)):
            v = np.array([shift(f[i - 1][y:y + th, x:x + tw], f[i][y:y + th, x:x + tw], win) for y in ys for x in xs])
            v = v[(np.abs(v) < 40).all(1)]                   # a tile on a passer can jump: drop it
            acc = acc + (np.median(v, 0) if len(v) else 0); out.append(acc.copy())
        return np.array(out)
    win = np.outer(np.hanning(h), np.hanning(w)).astype(np.float32)
    return np.array([shift(f[0], fi, win) for fi in f])


TILES = False
TRACK = None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("edl"); ap.add_argument("shot"); ap.add_argument("-o")
    ap.add_argument("--scale", type=float); ap.add_argument("--dx", type=float, default=0); ap.add_argument("--dy", type=float, default=0)
    ap.add_argument("--smooth", type=int, default=3); ap.add_argument("--fit", type=int, default=0)
    ap.add_argument("--roi", help="x,y,w,h in output px: measure only this man-free patch")
    ap.add_argument("--track", help="x,y,w,h;… fixed features to track by NCC (output px of the static render)")
    ap.add_argument("--tiles", action="store_true", help="frame-to-frame tile-median tracking (people moving, soft walls)")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(); global TILES, TRACK; TILES = a.tiles; roi = tuple(int(v) for v in a.roi.split(",")) if a.roi else None
    if a.track: sys.path.insert(0, str(Path(__file__).resolve().parent)); TRACK = [tuple(int(v) for v in b.split(",")) for b in a.track.split(";")]
    edl = json.loads(Path(a.edl).read_text()); fps = edl["fps"]
    i = next(k for k, s in enumerate(edl["shots"]) if s["name"] == a.shot); shot = edl["shots"][i]
    tmp = tempfile.mkdtemp(prefix="stab_")
    if a.check:
        render(shot, fps, tmp + "/chk.mp4"); d = measure(tmp + "/chk.mp4", roi); d -= d[0]
        print(f"{a.shot} residual: x {d[:,0].min():+.1f}…{d[:,0].max():+.1f}  y {d[:,1].min():+.1f}…{d[:,1].max():+.1f} px  "
              f"(max frame step {np.abs(np.diff(d, axis=0)).max():.1f} px)")
        return
    base = copy.deepcopy(shot)
    if isinstance(base["pos"][0], (int, float)): p0 = base["pos"]
    else:                                                    # already keyed: the base is the centre of the key range
        k = np.array(base["pos"])[:, 1:]; p0 = list((k.max(0) + k.min(0)) / 2)
    s0 = base.get("scale", 50); s0 = s0 if isinstance(s0, (int, float)) else s0[0][1]
    base["pos"], base["scale"] = list(p0), s0
    render(base, fps, tmp + "/m.mp4")
    d = measure(tmp + "/m.mp4", roi)
    if a.fit:                                                # slow creep under noisy measurement: a smooth polynomial
        t = np.arange(len(d)); d = np.stack([np.polyval(np.polyfit(t, d[:, j], a.fit), t) for j in (0, 1)], 1)
    elif a.smooth > 1:
        k = np.ones(a.smooth) / a.smooth
        d = np.stack([np.convolve(np.pad(d[:, j], (a.smooth // 2,), mode="edge"), k, mode="valid") for j in (0, 1)], 1)
    d -= (d.max(0) + d.min(0)) / 2                           # centre the range
    sf = a.scale or s0; f = sf / s0
    x0 = 540 + (p0[0] - 540) * f + a.dx; y0 = 960 + (p0[1] - 960) * f + a.dy
    keys = [[round(n / fps, 4), round(x0 - dx * f, 1), round(y0 - dy * f, 1)] for n, (dx, dy) in enumerate(d)]
    rng = d.max(0) - d.min(0)
    print(f"{a.shot}: measured range x {rng[0]:.0f} px, y {rng[1]:.0f} px (at scale {s0}) → keys at scale {sf}, "
          f"base pos ({x0:.0f}, {y0:.0f}), {len(keys)} keys")
    shot.update({"pos": keys, "scale": sf, "ease": "linear"})
    shot["note"] = (shot.get("note", "") + f" · stabilized: per-frame Position keys (tools/stab_keys.py), range x {rng[0]:.0f} y {rng[1]:.0f} px").strip(" ·")
    Path(a.o or a.edl).write_text(json.dumps(edl, indent=1))
    print("wrote", a.o or a.edl)


if __name__ == "__main__":
    main()
