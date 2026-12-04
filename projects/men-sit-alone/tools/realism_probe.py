#!/usr/bin/env python3
"""Reel-local (men-sit-alone): frame-by-frame "is it a camera?" measurements, so the AI shots can be matched to the
director's real footage by numbers (director, p5t: "this looks fake … use reference … do frame by frame analysis of all
frames and construct the best possible output").

Per frame (luma Y, 0-1, at the reel's 1080×1920 scale):
  noise      std of the fine residual (Y − gauss(Y, 1)) on FLAT pixels (lowest 25 % of gauss-2 gradient), by luma band
             (shadows 0.05–0.25, mids 0.25–0.6): a camera has noise that grows with signal; AI is near-clean
  grain      the residual's lag-1 autocorrelation on flat pixels: ~0 = fine sensor/codec noise, high = blotchy
  chroma     std of the Cb/Cr residual on flat pixels (chroma noise)
  tnoise     temporal noise: std of (Y_t − Y_t−1) on flat, static pixels / √2
  acut       acutance on strong edges: mean |∇Y| at the top 1 % gradient pixels ÷ local contrast (an over-sharpened AI edge is steep)
  fine       fine-detail ratio on textured pixels: energy of (Y − gauss 0.8) ÷ energy of (Y − gauss 2.5); oversharpened/AI-
             "crisp" detail pushes this up, an optical camera MTF rolls it off
  micro      micro-contrast: mean local std (7 px) ÷ mean local std (31 px) on textured pixels ("clarity")
  sat, p2, p50, p98    picture
  shake      global frame-to-frame motion (phase correlation, px)

  .venv/bin/python projects/men-sit-alone/tools/realism_probe.py shots <video> --edl <edl.json> -o <out.json>
  .venv/bin/python projects/men-sit-alone/tools/realism_probe.py clip <clip> --scale <s> [--rotate cw|ccw] [--crop w:h:x:y] [--ss 1 --t 3] --label C087 -o <out.json>
"""
import argparse, json, subprocess
import numpy as np
from scipy.ndimage import gaussian_filter, uniform_filter, sobel

W, H = 1080, 1920
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)


def frames(src, vf=None, ss=None, t=None, w=W, h=H):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + ["-i", src] + (["-t", str(t)] if t else [])
    cmd += (["-vf", vf] if vf else []) + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3).astype(np.float32) / 255


def measure(x, prev=None):
    Y = x @ LUMA
    g2 = np.hypot(sobel(gaussian_filter(Y, 2), 0), sobel(gaussian_filter(Y, 2), 1))
    flat = g2 <= np.percentile(g2, 25)
    res = Y - gaussian_filter(Y, 1)
    out = {}
    for name, lo, hi in (("noise_sh", 0.05, 0.25), ("noise_mid", 0.25, 0.6)):
        m = flat & (Y > lo) & (Y < hi)
        out[name] = float(res[m].std()) if m.sum() > 2000 else None
    m = flat & (Y > 0.05) & (Y < 0.85)
    if m.sum() > 2000:
        r0 = res[:, :-1][m[:, :-1]]; r1 = res[:, 1:][m[:, :-1]]
        out["grain"] = float(np.corrcoef(r0, r1)[0, 1])
        cb = (x[..., 2] - Y) / 1.8556; cr = (x[..., 0] - Y) / 1.5748
        out["chroma"] = float(np.hypot((cb - gaussian_filter(cb, 1))[m].std(), (cr - gaussian_filter(cr, 1))[m].std()))
    else:
        out["grain"] = out["chroma"] = None
    g = np.hypot(sobel(Y, 0), sobel(Y, 1)) / 8
    e = g >= np.percentile(g, 99)
    lc = np.sqrt(np.maximum(uniform_filter(Y * Y, 9) - uniform_filter(Y, 9) ** 2, 0))
    out["acut"] = float(np.mean(g[e] / np.maximum(lc[e], 0.02)))
    tex = (g2 >= np.percentile(g2, 60))
    f1 = Y - gaussian_filter(Y, 0.8); f2 = Y - gaussian_filter(Y, 2.5)
    out["fine"] = float((f1[tex] ** 2).mean() / max((f2[tex] ** 2).mean(), 1e-9))
    s7 = np.sqrt(np.maximum(uniform_filter(Y * Y, 7) - uniform_filter(Y, 7) ** 2, 0))
    s31 = np.sqrt(np.maximum(uniform_filter(Y * Y, 31) - uniform_filter(Y, 31) ** 2, 0))
    out["micro"] = float(s7[tex].mean() / max(s31[tex].mean(), 1e-6))
    mx, mn = x.max(2), x.min(2)
    out["sat"] = float(((mx - mn) / np.maximum(mx, 1e-3))[mx > 0.1].mean())
    out["p2"], out["p50"], out["p98"] = (float(v) for v in np.percentile(Y, [2, 50, 98]))
    if prev is not None:
        P = prev @ LUMA
        F = np.fft.rfft2(Y[::4, ::4]); G = np.fft.rfft2(P[::4, ::4]); R = F * np.conj(G); R /= np.maximum(np.abs(R), 1e-9)
        c = np.fft.irfft2(R, s=Y[::4, ::4].shape); iy, ix = np.unravel_index(np.argmax(c), c.shape)
        hh, ww = c.shape; dy = iy if iy < hh // 2 else iy - hh; dx = ix if ix < ww // 2 else ix - ww
        out["shake"] = float(np.hypot(dx, dy) * 4)
        d = Y - P; stat = flat & (np.abs(gaussian_filter(d, 3)) < 0.01) & (Y > 0.05)
        out["tnoise"] = float(d[stat].std() / np.sqrt(2)) if stat.sum() > 2000 else None
    return out


def summarize(rows):
    keys = sorted({k for r in rows for k in r if k not in ("t",)})
    s = {}
    for k in keys:
        v = [r[k] for r in rows if r.get(k) is not None]
        if v: s[k] = {"median": float(np.median(v)), "p10": float(np.percentile(v, 10)), "p90": float(np.percentile(v, 90))}
    return s


def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    a1 = sp.add_parser("shots"); a1.add_argument("video"); a1.add_argument("--edl", required=True); a1.add_argument("-o", required=True)
    a2 = sp.add_parser("clip"); a2.add_argument("clip"); a2.add_argument("--scale", type=float, default=1.0)
    a2.add_argument("--rotate", choices=["cw", "ccw"]); a2.add_argument("--crop"); a2.add_argument("--ss", type=float); a2.add_argument("--t", type=float)
    a2.add_argument("--label", required=True); a2.add_argument("-o", required=True); a2.add_argument("--every", type=int, default=1)
    a = ap.parse_args()
    if a.cmd == "shots":
        E = json.load(open(a.edl)); fps = E.get("fps", 25); res = {}
        cur = {s["name"]: [] for s in E["shots"]}; prev = None
        for i, x in enumerate(frames(a.video)):
            t = i / fps
            sh = next((s for s in E["shots"] if s["start"] <= t < s["end"]), None)
            if sh is None: prev = x; continue
            same = prev is not None and (i - 1) / fps >= sh["start"]
            r = measure(x, prev if same else None); r["t"] = round(t, 2); cur[sh["name"]].append(r); prev = x
        res = {n: {"frames": rows, "summary": summarize(rows)} for n, rows in cur.items()}
        json.dump(res, open(a.o, "w"), indent=0)
        print(f"{'shot':20s} " + " ".join(f"{k:>9s}" for k in ("noise_sh", "noise_mid", "tnoise", "chroma", "grain", "acut", "fine", "micro", "shake")))
        for n, r in res.items():
            S = r["summary"]; print(f"{n:20s} " + " ".join(f"{S[k]['median']:9.4f}" if k in S else f"{'-':>9s}" for k in
                                                         ("noise_sh", "noise_mid", "tnoise", "chroma", "grain", "acut", "fine", "micro", "shake")))
    else:
        vf = []
        if a.rotate: vf.append("transpose=1" if a.rotate == "cw" else "transpose=2")
        if a.crop: vf.append("crop=" + a.crop)
        vf.append(f"scale=iw*{a.scale}:ih*{a.scale}:flags=bicubic,crop={W}:{H}")
        rows, prev = [], None
        for i, x in enumerate(frames(a.clip, ",".join(vf), a.ss, a.t)):
            if i % a.every == 0:
                r = measure(x, prev); r["t"] = i; rows.append(r)
            prev = x
        S = summarize(rows); json.dump({a.label: {"frames": rows, "summary": S}}, open(a.o, "w"), indent=0)
        print(f"{a.label:20s} " + " ".join(f"{S[k]['median']:9.4f}" if k in S else f"{'-':>9s}" for k in
                                         ("noise_sh", "noise_mid", "tnoise", "chroma", "grain", "acut", "fine", "micro", "shake")))


if __name__ == "__main__":
    main()
