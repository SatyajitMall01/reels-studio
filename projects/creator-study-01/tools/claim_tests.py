#!/usr/bin/env python3
"""Small numeric tests of grading claims from creator study 01, run on the studio's own frames.

  claim_tests.py order <video> --t 10 [--stops 0.5] [--gains 1.06,1.0,0.92] [--contrast 1.2] [--pivot 0.435] [--sat 1.15]
        does the ORDER of exposure / balance / contrast / saturation change the picture?
  claim_tests.py neutral <video> --t 10 --box x,y,w,h
        the channel gains that would make a patch neutral (white balance by a patch). --box is required.

`order` models each correction the plain way (exposure and balance as gains in linear light, contrast as a
pivoted power curve on display values, saturation as a scale around luma) and applies them in two orders.
It answers "does the maths care about the order?", not "what does Lumetri do": Lumetri applies its Basic
Correction sliders in its own fixed order whatever order the editor touches them in.
"""
from __future__ import annotations

import argparse, json, subprocess, sys
import numpy as np

W, H = 270, 480


def grab(path, t):
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase:in_color_matrix=bt709:in_range=tv:out_range=pc,crop={W}:{H},format=rgb24"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", vf, "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    if len(raw) != W * H * 3:
        sys.exit("no frame")
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float64) / 255.0


lin = lambda v: np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
enc = lambda v: np.where(v <= 0.0031308, v * 12.92, 1.055 * np.clip(v, 0, None) ** (1 / 2.4) - 0.055)
exposure = lambda rgb, stops: np.clip(enc(lin(rgb) * 2.0 ** stops), 0, 1)
balance = lambda rgb, g: np.clip(enc(lin(rgb) * np.array(g)), 0, 1)
contrast = lambda rgb, c, pivot=0.435: np.clip(pivot * (np.clip(rgb, 1e-6, 1) / pivot) ** c, 0, 1)


def saturation(rgb, s):
    y = (rgb * np.array([0.2126, 0.7152, 0.0722])).sum(-1, keepdims=True)
    return np.clip(y + (rgb - y) * s, 0, 1)


def diff(a, b):
    d = np.abs(a - b)
    return {"mean": round(float(d.mean()), 5), "p99": round(float(np.percentile(d, 99)), 5), "max": round(float(d.max()), 5),
            "pixels_over_1_level_pct": round(100 * float((d.max(-1) > 1 / 255).mean()), 2)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("test", choices=["order", "neutral"]); ap.add_argument("src"); ap.add_argument("--t", type=float, default=0)
    ap.add_argument("--box", help="x,y,w,h as fractions of the frame (neutral)")
    ap.add_argument("--stops", type=float, default=0.5); ap.add_argument("--gains", default="1.06,1.0,0.92")
    ap.add_argument("--contrast", type=float, default=1.2); ap.add_argument("--pivot", type=float, default=0.435)
    ap.add_argument("--sat", type=float, default=1.15)
    a = ap.parse_args()
    if a.test == "neutral":
        try:
            box = [float(v) for v in (a.box or "").split(",")]
            assert len(box) == 4 and all(0 <= v <= 1 for v in box) and box[2] > 0 and box[3] > 0
        except Exception:
            ap.error("neutral needs --box x,y,w,h as fractions of the frame, e.g. --box 0.2,0.58,0.16,0.10")
    try:
        G = tuple(float(v) for v in a.gains.split(",")); assert len(G) == 3
    except Exception:
        ap.error("--gains takes three numbers, e.g. 1.06,1.0,0.92")
    rgb = grab(a.src, a.t)
    if a.test == "order":
        E, C, S = a.stops, a.contrast, a.sat
        con = lambda v, c: contrast(v, c, a.pivot)
        out = {
            "settings": {"stops": E, "gains": list(G), "contrast": C, "pivot": a.pivot, "saturation": S, "source": a.src, "t": a.t},
            "exposure_then_balance vs balance_then_exposure": diff(balance(exposure(rgb, E), G), exposure(balance(rgb, G), E)),
            "exp>bal>contrast>sat vs bal>exp>contrast>sat": diff(saturation(con(balance(exposure(rgb, E), G), C), S),
                                                                 saturation(con(exposure(balance(rgb, G), E), C), S)),
            "exp>bal>contrast>sat vs contrast>exp>bal>sat": diff(saturation(con(balance(exposure(rgb, E), G), C), S),
                                                                 saturation(balance(exposure(con(rgb, C), E), G), S)),
            "exp>bal>contrast>sat vs exp>bal>sat>contrast": diff(saturation(con(balance(exposure(rgb, E), G), C), S),
                                                                 con(saturation(balance(exposure(rgb, E), G), S), C)),
        }
    else:
        x, y, w, h = box
        p = lin(rgb[int(y * H): int((y + h) * H), int(x * W): int((x + w) * W)].reshape(-1, 3)).mean(0)
        g = p[1] / p
        out = {"patch_linear_rgb": [round(float(v), 4) for v in p], "gains_to_neutral": [round(float(v), 3) for v in g],
               "reading": ("warm cast (red over blue)" if p[0] > p[2] * 1.03 else "cool cast (blue over red)" if p[2] > p[0] * 1.03 else "neutral within 3 %")
                          + (", green" if p[1] > max(p[0], p[2]) * 1.03 else ", magenta" if p[1] < min(p[0], p[2]) * 0.97 else "")}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
