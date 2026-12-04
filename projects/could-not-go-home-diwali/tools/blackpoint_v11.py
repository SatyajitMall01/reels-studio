"""Measure Lumetri's low-tone transfer per shot: camera luma -> render luma, pixel for pixel, inside the 16:9 window.

For the v0.12.1 night rule the studio needs the Lumetri Blacks value that gives HQ's black point (night grade test
version C: out = (in - 0.035) / 0.965, display-referred). Each shot of a test export carries its own Blacks value
(Lumetri Basic is a per-pixel tone operation, so one export calibrates several values). The camera picture is rebuilt
at the exact Premiere framing (tools/window_fidelity_v11.py: framing reproduced at NCC 0.93-1.00, zero offset).

Per shot: 7 frames spread over the shot; luma bins of 0.005 from 0 to 0.30; the mean render luma per bin; the black
point (camera luma where the render first rises above 2/255); and the mean error against HQ's curve on 0.035-0.20.

Usage (studio root): .venv/bin/python -I projects/could-not-go-home-diwali/tools/blackpoint_v11.py <render.mov>
    --map <map.json> --shots 01_C049_auto 02_C048_auto_turn ... -o <out.json>
"""
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("wf", HERE / "window_fidelity_v11.py")
wf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wf)
cf = wf.cf
FPS = 25.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("render", type=Path)
    ap.add_argument("--map", type=Path, required=True)
    ap.add_argument("--shots", nargs="+", required=True)
    ap.add_argument("-o", "--out", type=Path, required=True)
    ap.add_argument("--bp", type=float, default=0.035, help="HQ's black point")
    a = ap.parse_args()
    shots = {s["name"]: s for s in json.loads(a.map.read_text())}
    res = {}
    for nm in a.shots:
        s = shots[nm]
        n0, n1 = int(round(s["start"] * FPS)) + 2, int(round(s["end"] * FPS)) - 3
        idx = list(np.linspace(n0, n1, 7).round().astype(int))
        R = cf.render_frames(a.render, idx, (1080, 1920))
        clip = wf.STUDIO / s["clip"]
        cams, rens = [], []
        for n in idx:
            t_cam = s.get("src_in", 0.0) + (n / FPS - s["start"]) * s.get("rate", 1.0)
            img = wf.media_frames(clip, t_cam, 1)[0]
            win, _, _ = wf.crop_win(wf.scaled(img, s["scale"], s.get("rot", 0)), s["pos"])
            cams.append(cf.gray(win).ravel())
            rens.append(cf.gray(R[n][wf.WY0:wf.WY1]).ravel())
        c, r = np.concatenate(cams), np.concatenate(rens)
        edges = np.arange(0, 0.305, 0.005)
        curve = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = (c >= lo) & (c < hi)
            if m.sum() > 200:
                curve.append([round(float((lo + hi) / 2), 4), round(float(r[m].mean()), 4), int(m.sum())])
        bp = None
        for x, y, _ in curve:
            if y > 2 / 255:
                bp = x
                break
        tgt = [(x, y, (max(x - a.bp, 0)) / (1 - a.bp)) for x, y, _ in curve if a.bp <= x <= 0.20]
        err = float(np.mean([y - t for _, y, t in tgt])) if tgt else None
        res[nm] = {"black_point_in": bp, "mean_err_vs_hq_0.035_to_0.20": None if err is None else round(err, 4),
                   "out_at_in": {f"{x:.4f}": y for x, y, _ in curve if x in (0.0225, 0.0325, 0.0425, 0.0525, 0.0725, 0.1025, 0.1525, 0.2025)},
                   "curve": curve}
        print(f"{nm:30s} black point (render > 2/255) at camera {bp}  mean err vs HQ curve {res[nm]['mean_err_vs_hq_0.035_to_0.20']}  "
              + " ".join(f"{k}->{v:.3f}" for k, v in res[nm]["out_at_in"].items()))
    a.out.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
