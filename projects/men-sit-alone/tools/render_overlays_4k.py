#!/usr/bin/env python3
"""Reel-local (men-sit-alone): the 4K overlay layers for the Premiere build, from analysis/transitions_v2.json.

  V5  renders/overlays/v5_bars_title_slit_4k.mov   ProRes 4444 + alpha, Normal blend: black bars, the Baskerville title in
                                                    the top bar, the letterbox slit (window closes to a glowing line and
                                                    opens, 18.95–20.32 s) and the fade of the picture window (29.00–30.09 s)
  V4  renders/overlays/v4_light_4k.mov              ProRes 4444 + alpha, Screen blend: the blooms and light sweeps

Same timing and shapes as tools/transition_fx.py (the approved p2 preview). The bloom here is a warm light swell over the
window; p2 also glowed the picture's own highlights, which Premiere can't take from a layer. Checked by render after the
build (export_frame at each transition).

Usage: .venv/bin/python projects/men-sit-alone/tools/render_overlays_4k.py
"""
import json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REEL = Path(__file__).resolve().parents[1]
W, H, FPS, END = 2160, 3840, 25, 30.09
WX, WY, WW, WH = 0, 1312, 2160, 1216            # 16:9 window at 4K (2 × the 1080 layout)
WARM = np.array([255, 242, 219], np.float32)
spec = json.loads((REEL / "analysis/transitions_v2.json").read_text())
NF = round(END * FPS)


def ffmpeg_writer(path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-vendor", "apl0", str(path)],
                            stdin=subprocess.PIPE)


# ---------- static bars + title ----------
base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
d = ImageDraw.Draw(base)
d.rectangle([WX, WY, WX + WW - 1, WY + WH - 1], fill=(0, 0, 0, 0))
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Baskerville.ttc", 100)
lines = ["Men and their obsession", "with sitting alone"]; lh = 118; cy = WY - 300; y0 = cy - lh * len(lines) // 2
for i, l in enumerate(lines):
    w = d.textlength(l, font=font); d.text(((W - w) / 2, y0 + i * lh), l, font=font, fill=(250, 247, 240, 255))
BASE = np.asarray(base, np.float32)

# ---------- per-frame plans ----------
light = {}                                        # frame → list
slit = {}
for t in spec["transitions"]:
    cut = round(t["t"] * FPS)
    if t["type"] in ("bloom", "sweep"):
        n = t.get("frames", 10); half = n / 2
        for k in range(-int(half), int(half) + 1):
            s = float(np.cos(np.pi * k / (2 * (half + 1))) ** 2); p = (k + half) / n
            light.setdefault(cut + k, []).append((t["type"], s, p, t.get("dir", 1), t.get("strength", 1.0)))
    elif t["type"] == "slit":
        c0 = round(t["close_from"] * FPS); m = t.get("open_frames", 10)
        for f in range(c0, cut):
            q = (f - c0 + 1) / (cut - c0); slit[f] = 1 - (q ** 2) * 0.995
        for f in range(cut, cut + m):
            q = (f - cut + 1) / m; slit[f] = 0.005 + 0.995 * (1 - (1 - q) ** 2)
FADE0, FADE1 = round(29.0 * FPS), NF

yy, xx = np.mgrid[0:WH, 0:WW].astype(np.float32)
radial = np.exp(-(((xx - WW / 2) / (WW * 0.7)) ** 2 + ((yy - WH / 2) / (WH * 0.8)) ** 2))


def light_frame(items):
    a = np.zeros((WH, WW), np.float32)
    for kind, s, p, direction, strength in items:
        s2 = min(1.0, s * strength)
        if kind == "bloom":
            a = np.maximum(a, (0.55 + 0.45 * radial) * (0.85 * s2 ** 1.3))
        else:
            axis = (xx / WW) * direction + (yy / WH) * 0.35
            centre = -0.4 + 1.8 * p if direction > 0 else 0.6 - 1.8 * p + 0.35
            band = np.exp(-((axis - centre) / 0.11) ** 2)
            a = np.maximum(a, np.clip(band * 0.95 + 0.18 * s2, 0, 1))
    im = np.zeros((H, W, 4), np.float32)
    im[WY:WY + WH, WX:WX + WW, :3] = WARM
    im[WY:WY + WH, WX:WX + WW, 3] = a * 255
    soft = Image.fromarray(im.astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(6))
    return np.asarray(soft, np.uint8)


def v5_frame(f):
    im = BASE.copy()
    if f in slit:
        o = slit[f]; vis = max(2, int(WH * o)); top = (WH - vis) // 2
        win = im[WY:WY + WH]
        win[:top, :, :] = [0, 0, 0, 255]; win[top + vis:, :, :] = [0, 0, 0, 255]
        g = np.exp(-((np.arange(WH) - WH / 2) / (6 + 80 * (1 - o))) ** 2) * (1 - o) ** 0.5
        a = np.clip(g, 0, 1)[:, None]
        win[:, :, :3] = win[:, :, :3] * (1 - a[..., None]) + WARM * a[..., None]
        win[:, :, 3] = np.maximum(win[:, :, 3], a * 255)
    if FADE0 <= f < FADE1:
        q = (f - FADE0 + 1) / (FADE1 - FADE0)
        win = im[WY:WY + WH]
        win[:, :, 3] = np.maximum(win[:, :, 3], q * 255)
    return im.astype(np.uint8)


out = REEL / "renders/overlays"; out.mkdir(parents=True, exist_ok=True)
Image.fromarray(BASE.astype(np.uint8), "RGBA").save(out / "bars_title_4k.png")
w5 = ffmpeg_writer(out / "v5_bars_title_slit_4k.mov"); w4 = ffmpeg_writer(out / "v4_light_4k.mov")
empty = np.zeros((H, W, 4), np.uint8).tobytes(); base_bytes = BASE.astype(np.uint8).tobytes()
for f in range(NF):
    w5.stdin.write(v5_frame(f).tobytes() if (f in slit or f >= FADE0) else base_bytes)
    w4.stdin.write(light_frame(light[f]).tobytes() if f in light else empty)
for w in (w5, w4):
    w.stdin.close(); w.wait()
print(f"✓ {NF} frames · light frames {len(light)} · slit frames {len(slit)} · fade {FADE0}–{FADE1}")
print(out / "v5_bars_title_slit_4k.mov"); print(out / "v4_light_4k.mov")
