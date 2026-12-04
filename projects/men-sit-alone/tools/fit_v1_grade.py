#!/usr/bin/env python3
"""Reel-local (men-sit-alone): solve each V1 clip's Lumetri + ASC CDL values so that the Premiere chain
    V1 Lumetri Basic (Temperature, Tint, Exposure ≤ 0, Shadows, Saturation ≤ 100) → ASC CDL (slope, offset RGB, power, sat)
    → V3 look cube (msa_look45_safe / _tone) → V3 Lumetri Vignette (Amount −0.05)
reproduces the approved p5x picture shot by shot, then applies the director's grade decisions (2026-11-26):
    the priest calmer (saturation 0.36, mid warmth +0.10, skin onto the skin line), real faces lifted to ≥ 0.18
    (C087, the hero; the bookseller stays at camera level), every reliable face within 123 ± 8° on the vectorscope.

Every control is modelled from Premiere's own renders of the calibration chart (Step 0, analysis/calib/, tools/calib_fit.py):
  Temperature / Tint = display-space channel gains (interpolated from ±10…±80 renders, 0.2–0.35/255 error)
  Exposure (negative) = linear-light gain, gamma 2.4 (0.07/255)       Saturation (≤ 100) = linear-light Rec.709 (0.25/255)
  ASC CDL = the ASC formula in display space (0.29/255)                Lumetri runs before the CDL (combined render 0.25/255)
  Shadows = a per-channel tone curve (interpolated from +25…+100 renders, 0.8–2.5/255 mean; checked by render)
Positive gain is CDL Slope (display gain + clip, as p5x's EVEN gains), never positive Exposure (it rolls off).

Inputs: renders/previews/p5_raw.mp4 (the ungraded framed cut) and men-sit-alone_p5x.mp4 (approved), 6 frames per shot,
title rows, dissolve and fade excluded. Writes analysis/research/v1_grade_plan.json (+ a printed table).

Usage (studio root): .venv/bin/python projects/men-sit-alone/tools/fit_v1_grade.py [--shots 05_C050_priest]
"""
import argparse, json, sys, tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.optimize import least_squares

REEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REEL / "tools"))
import scopes as sc  # noqa: E402

CAL = REEL / "analysis/calib"; ST = CAL / "stills"
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)
TONE = {"00_STOCK_chai", "07_AI_silhouette"}
VIG_AMOUNT = -0.05
W, H = 540, 960                                     # working size (the vignette map is resampled to it)
lay = json.load(open(CAL / "chart_layout.json"))
CUBE = "msa_look45"


def _load(n): return np.asarray(Image.open(ST / f"cal_{n}.png").convert("RGB"), np.float32) / 255
def _patches(im):
    P = lay["patch"]; return np.array([im[y + 6:y + P - 6, x + 6:x + P - 6].reshape(-1, 3).mean(0) for r, g, b, y, x in lay["cells"]])
def _ramp(im):
    y0, y1 = lay["ramp"]["y"]; return np.array([im[y0 + 20:y1 - 20, 56 + i * 8 + 2:56 + i * 8 + 6].reshape(-1, 3).mean(0) for i in range(256)])


class Model:
    def __init__(self):
        n0 = _patches(_load("neutral")); r0 = _ramp(_load("neutral"))
        ok = (n0.min(1) > 0.05) & (n0.max(1) < 0.8)
        def gains(n):
            y = _patches(_load(n)); m = ok & (y.max(1) < 0.98); return np.median(y[m] / n0[m], 0)
        self.T = {0: np.ones(3)}; self.N = {0: np.ones(3)}
        for v, n in ((10, "t10"), (20, "t20"), (-20, "t_m20"), (40, "temp_p40"), (-40, "temp_m40"), (80, "t80"), (-80, "t_m80")): self.T[v] = gains(n)
        for v, n in ((10, "n10"), (20, "n20"), (-20, "n_m20"), (40, "tint_p40"), (-40, "tint_m40")): self.N[v] = gains(n)
        self.SH = {0: (r0[:, 0], r0[:, 0])}
        for v, n in ((25, "sh_p25"), (50, "sh_p50"), (75, "sh_p75"), (100, "sh_p100")):
            r = _ramp(_load(n)); self.SH[v] = (r0[:, 0], r[:, 0])
        self.shv = sorted(self.SH); self.grid = np.linspace(0, 1, 256)
        self.shc = {v: np.interp(self.grid, *self.SH[v]) for v in self.shv}
        self.cube = {k: np.load(REEL / f"analysis/research/{CUBE}_{k}.npy").reshape(33, 33, 33, 3) for k in ("safe", "tone")}
        g = (_load("vig_m005") / np.maximum(_load("neutral"), 1e-3)).mean(2); m = (_load("neutral").min(2) > 0.15) & (_load("neutral").max(2) < 0.9)
        yy, xx = np.mgrid[0:3840, 0:2160].astype(np.float32); rx = ((xx - 1080) / 1080)[m]; ry = ((yy - 1920) / 1920)[m]
        A = np.stack([np.ones_like(rx), rx ** 2, ry ** 2, rx ** 4, ry ** 4, rx ** 2 * ry ** 2, rx ** 6, ry ** 6], 1)
        self.vc = np.linalg.lstsq(A, g[m], rcond=None)[0]

    def vig(self, h, w):
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); rx = (xx + 0.5 - w / 2) / (w / 2); ry = (yy + 0.5 - h / 2) / (h / 2)
        c = self.vc; return np.clip(c[0] + c[1] * rx ** 2 + c[2] * ry ** 2 + c[3] * rx ** 4 + c[4] * ry ** 4 + c[5] * rx ** 2 * ry ** 2 + c[6] * rx ** 6 + c[7] * ry ** 6, 0, 1)

    def _g(self, tab, v):
        ks = sorted(tab); return np.exp([np.interp(v, ks, [np.log(tab[k][c]) for k in ks]) for c in range(3)])

    def shadows(self, v, s):
        if s == 0: return v
        ks = self.shv; s = float(np.clip(s, ks[0], ks[-1]))
        j = max(i for i, k in enumerate(ks) if k <= s); j2 = min(j + 1, len(ks) - 1)
        t = 0 if j2 == j else (s - ks[j]) / (ks[j2] - ks[j])
        curve = self.shc[ks[j]] * (1 - t) + self.shc[ks[j2]] * t
        return np.interp(np.clip(v, 0, 1), self.grid, curve)

    def lookup(self, x, kind):
        t = self.cube[kind]; n = 33; p = np.clip(x, 0, 1) * (n - 1); i0 = np.floor(p).astype(np.int32); i0 = np.minimum(i0, n - 2); f = p - i0
        out = 0
        for dr in (0, 1):
            for dg in (0, 1):
                for db in (0, 1):
                    w = (f[..., 0] if dr else 1 - f[..., 0]) * (f[..., 1] if dg else 1 - f[..., 1]) * (f[..., 2] if db else 1 - f[..., 2])
                    out = out + t[i0[..., 2] + db, i0[..., 1] + dg, i0[..., 0] + dr] * w[..., None]
        return out

    def v1(self, x, p):
        """V1 clip: Lumetri Basic then ASC CDL. p = dict(T, N, gain, sat, SH, off[3], pow)."""
        g = p["gain"]; E = 2.4 * np.log2(min(g, 1.0)); slope = max(g, 1.0)
        S = min(p["sat"], 1.0); csat = max(p["sat"], 1.0)
        v = x * self._g(self.T, p["T"]) * self._g(self.N, p["N"])
        l = np.clip(v, 0, None) ** 2.4 * 2 ** E; v = l ** (1 / 2.4)
        v = self.shadows(v, p["SH"])
        l = np.clip(v, 0, None) ** 2.4; L = (l @ LUMA)[..., None]; l = np.clip(L + S * (l - L), 0, None); v = l ** (1 / 2.4)
        v = np.clip(v * slope + np.array(p["off"], np.float32), 0, None) ** p["pow"]
        L = (v @ LUMA)[..., None]; v = L + csat * (v - L)
        return v

    def full(self, x, p, kind, vg):
        return np.clip(self.lookup(self.v1(x, p), kind) * vg, 0, 1)

    @staticmethod
    def lumetri_values(p):
        g = p["gain"]
        return {"Temperature": round(p["T"], 1), "Tint": round(p["N"], 1), "Exposure": round(2.4 * np.log2(min(g, 1.0)), 3),
                "Shadows": round(p["SH"], 1), "Saturation": round(100 * min(p["sat"], 1.0), 1),
                "cdl": {"slope": round(max(g, 1.0), 4), "offset": [round(o, 4) for o in p["off"]], "power": round(p["pow"], 4),
                        "sat": round(max(p["sat"], 1.0), 4)}}


def stats(y, skin):
    """The scopes.py numbers on a stack of frames (N, h, w, 3) and its skin mask."""
    p = y.reshape(-1, 3); lu = p @ LUMA; s, mx = sc.hsv_sat(p); mid = (lu > 0.2) & (lu < 0.6); neu = mid & (s < 0.25)
    out = {"p2": float(np.percentile(lu, 2)), "p50": float(np.percentile(lu, 50)), "p98": float(np.percentile(lu, 98)),
           "sat": float(s[mx > 0.1].mean()), "mid_rb": float((p[mid, 0] - p[mid, 2]).mean()) if mid.sum() > 200 else None,
           "neutral_gm": float((p[neu, 1] - (p[neu, 0] + p[neu, 2]) / 2).mean()) if neu.sum() > 200 else None}
    if skin is not None and skin.sum() > 150:
        k = y[skin]; sy, cb, cr = sc.ycbcr(k)
        out["skin"] = sc.circ_mean_deg(cb, cr, np.hypot(cb, cr)); out["face"] = float(np.median(sy))
        out["skin_chroma"] = float(np.hypot(cb, cr).mean())
    return out


def frames(video, ts):
    return np.stack([sc.frame_at(video, t, W, H) for t in ts])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--shots"); ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--raw", default=str(REEL / "renders/previews/p5_raw.mp4")); ap.add_argument("--target", default=str(REEL / "renders/previews/men-sit-alone_p5x.mp4"))
    ap.add_argument("-o", default=str(REEL / "analysis/research/v1_grade_plan.json"))
    ap.add_argument("--edl", default=str(REEL / "analysis/edl_v5.json"))
    ap.add_argument("--cube", default="msa_look45", help="V3 look cube prefix in analysis/research (…_safe/_tone .npy)")
    ap.add_argument("--no-decisions", action="store_true", help="fit the target as it is (the target already carries the decisions)")
    a = ap.parse_args()
    global CUBE; CUBE = a.cube
    M = Model(); vg = M.vig(H, W)[None, ..., None]
    edl = json.load(open(a.edl)); only = set(a.shots.split(",")) if a.shots else None
    plan = json.load(open(a.o)) if Path(a.o).exists() else {"shots": {}}
    plan["model"] = {"chain": "Lumetri(T,N,E,SH,S) → ASC CDL → V3 cube → V3 vignette −0.05", "vig_coef": [float(c) for c in M.vc]}
    rng = np.random.default_rng(7)
    for s in edl["shots"]:
        name = s["name"]
        if only and name not in only: continue
        ts = sc.sample_times(s["start"], s["end"], a.n); kind = "tone" if name in TONE else "safe"
        X = frames(a.raw, ts); Y = frames(a.target, ts)
        valid = np.ones(X.shape[:3], bool)
        for k, t in enumerate(ts):
            if t <= 3.92:                             # the title and its soft band (p5x only): rows 100–780 of 1920
                valid[k, int(100 * H / 1920):int(780 * H / 1920)] = False
        # faces (Vision) on the target frames
        skin = np.zeros(X.shape[:3], bool)
        with tempfile.TemporaryDirectory() as td:
            fd, md = Path(td) / "f", Path(td) / "m"; fd.mkdir(); md.mkdir()
            for k in range(len(ts)): Image.fromarray((Y[k] * 255 + 0.5).astype(np.uint8)).save(fd / f"{k}.png")
            faces = sc.run_vision(fd, md)
            for k in range(len(ts)):
                mp = md / f"{k}.png"; person = (np.asarray(Image.open(mp)) > 127) if mp.exists() else None
                m, how = sc.skin_mask(Y[k], faces.get(f"{k}.png", []), person)
                if m is not None and how == "face": skin[k] = m & valid[k]
        idx = np.flatnonzero(valid.ravel()); pick = rng.choice(idx, min(40000, idx.size), replace=False)
        sidx = np.flatnonzero(skin.ravel()); spick = rng.choice(sidx, min(6000, sidx.size), replace=False) if sidx.size else np.array([], int)
        Xf = X.reshape(-1, 3); Yf = Y.reshape(-1, 3); Vf = np.broadcast_to(vg, X.shape[:3] + (1,)).reshape(-1, 1)
        allp = np.concatenate([pick, spick]); wts = np.concatenate([np.ones(pick.size), np.full(spick.size, 2.0)])[:, None]
        xs, ys, vs = Xf[allp], Yf[allp], Vf[allp]
        keys = ["T", "N", "gain", "sat", "o0", "o1", "o2", "pow"]
        lo = [-100, -60, 0.3, 0.5, -0.15, -0.15, -0.15, 0.4]; hi = [100, 60, 3.0, 1.6, 0.15, 0.15, 0.15, 2.0]
        def P(v, SH=0.0): return {"T": v[0], "N": v[1], "gain": v[2], "sat": v[3], "off": [v[4], v[5], v[6]], "pow": v[7], "SH": SH}
        def res(v): return ((np.clip(M.lookup(M.v1(xs, P(v)), kind) * vs, 0, 1) - ys) * wts).ravel()
        r = least_squares(res, [0, 0, 1, 1, 0, 0, 0, 1], bounds=(lo, hi), x_scale=[20, 10, 0.2, 0.1, 0.02, 0.02, 0.02, 0.1])
        p0 = P(r.x); fit = M.full(X, p0, kind, vg)
        st_t = stats(Y * valid[..., None] + fit * (~valid[..., None]), skin); st_f = stats(fit, skin)
        mae = float(np.abs(fit - Y)[valid].mean() * 255)
        # --- the director's decisions, as the shortest move from the p5x match
        p1 = dict(p0); note = []
        def st(p): return stats(M.full(X, p, kind, vg), skin)
        def gm_ok(z, ref):                            # neutral G−M stays in −0.012…+0.028, or no worse than p5x was
            g = z.get("neutral_gm"); return g is None or (-0.012 <= g <= 0.028) or abs(g - 0.008) <= abs((ref or 0.008) - 0.008)
        if a.no_decisions: pass
        elif name == "05_C050_priest":                   # calmer: sat 0.36, mid R−B +0.10, skin toward the line (decision 1)
            def r2(v):
                q = dict(p0, sat=p0["sat"] * v[0], T=p0["T"] + v[1], N=p0["N"] + v[2]); z = st(q)
                return [(z["sat"] - 0.36) / 0.01, (z["mid_rb"] - 0.10) / 0.01, max(z.get("skin", 0) - 131.0, 0) / 1.0,
                        max(-0.010 - z["neutral_gm"], 0) / 0.002, v[1] / 200, v[2] / 200]
            q = least_squares(r2, [0.8, -10, 5], bounds=([0.4, -80, -40], [1.2, 40, 40]), diff_step=0.05).x
            p1 = dict(p0, sat=p0["sat"] * q[0], T=p0["T"] + q[1], N=p0["N"] + q[2]); note.append("priest calmer (decision 1)")
        LIFT = {"04_C087": (0.18, 0.45), "08_HERO_longexp": (0.18, 0.40), "01_K104_bookseller": (st_t.get("face"), st_t["p50"] + 0.02)}
        if not a.no_decisions and name in LIFT and LIFT[name][0] and st_f.get("face"):   # real faces lifted with Shadows (decision 2); the bookseller back to his p5x face
            tgt, p50max = LIFT[name]; cand = []
            for shv in range(5, 101, 5):
                q = dict(p0, SH=float(shv)); z = st(q); cand.append((z.get("face", 0), z["p50"], z["p2"], q))
                print(f"   Shadows {shv}: face {z.get('face', 0):.3f} p2 {z['p2']:.3f} p50 {z['p50']:.3f} p98 {z['p98']:.3f}", flush=True)
                if z.get("face", 0) >= tgt - 0.003 or z["p50"] > p50max: break
            okc = [c for c in cand if c[1] <= p50max and c[2] <= 0.03]
            if okc:
                best = max(okc, key=lambda c: c[0]); p1 = dict(p1, SH=best[3]["SH"])
                note.append(f"face lift Shadows {p1['SH']:.0f}: face {best[0]:.3f}" + ("" if best[0] >= tgt - 0.003 else
                            f" (target {tgt:.2f}; stopped where the frame's mid level reaches {p50max:.2f})") + " (decision 2)")
        # skin hue: reliable faces keep p5x's angle, held inside 117–131 (123 ± 8); Tint only, neutrals kept in their window
        z = st(p1); rel = z.get("face", 0) >= 0.12 and z.get("skin_chroma", 0) >= 0.035
        if not a.no_decisions and rel and z.get("skin") and name != "05_C050_priest":
            want = float(np.clip(st_t.get("skin") or z["skin"], 117, 131))
            if abs(z["skin"] - want) > 2:
                sgn = 1 if z["skin"] > want else -1   # magenta (+) turns skin to a lower angle
                for dn in np.arange(1, 16, 1.0):
                    q = dict(p1, N=p1["N"] + sgn * dn); zq = st(q)
                    if not gm_ok(zq, st_t.get("neutral_gm")): break
                    p1 = q
                    if abs(zq["skin"] - want) <= 2: break
                note.append(f"Tint {p1['N'] - p0['N']:+.0f}: skin toward {want:.0f}°")
        st_1 = st(p1)
        plan["shots"][name] = {"kind": kind, "times": ts, "fit_mae_255": round(mae, 2), "params_fit": p0, "params": p1, "notes": note,
                               "lumetri": M.lumetri_values(p1), "p5x": st_t, "model_fit": st_f, "model_final": st_1}
        json.dump(plan, open(a.o, "w"), indent=1, default=float)
        f = lambda d, k: "  --  " if d.get(k) is None else f"{d[k]:6.3f}" if k != "skin" else f"{d[k]:6.1f}"
        print(f"{name:20s} mae {mae:4.2f}/255 | p5x  p50 {f(st_t,'p50')} sat {f(st_t,'sat')} rb {f(st_t,'mid_rb')} skin {f(st_t,'skin')} face {f(st_t,'face')}")
        print(f"{'':20s}              | fit  p50 {f(st_f,'p50')} sat {f(st_f,'sat')} rb {f(st_f,'mid_rb')} skin {f(st_f,'skin')} face {f(st_f,'face')}")
        print(f"{'':20s}              | v5   p50 {f(st_1,'p50')} sat {f(st_1,'sat')} rb {f(st_1,'mid_rb')} skin {f(st_1,'skin')} face {f(st_1,'face')}  {M.lumetri_values(p1)} {note}", flush=True)


if __name__ == "__main__":
    main()
