#!/usr/bin/env python3
"""Wipe compare: each shot's camera file against the export, under a moving wipe line (a review aid, never part of a reel).

The director judges a reel against what the camera recorded ("not that bad in quality the raw videos ... the final renders
are horrible"; "over processed instead of looking HD"). scripts/camera_fidelity.py turns that into numbers for one frame a
shot. This makes it something to watch on a phone: for every shot the camera picture, rebuilt at the export's own framing
with no grade, on the left of a 2 px white line, and the export on the right, so what the grade and the finishing changed
shows at a glance. The line sweeps left → right → left across each shot (eased), or parks at 50 % with --hold.

How a shot is lined up (edge maps throughout, camera_fidelity's, so a grade doesn't fool it):
  framing  near the middle of the shot, camera_fidelity's match() and refine() find the scale and offset the export shows
           (±--slack s around the map's time). polish() then finishes it to a quarter of a pixel at full size: refine()
           steps 2 px, a frame's worth of movement on a locked-off shot. The same is done on the frames the wipe shows
           10 % and 90 % into the shot. A framing counts as moved only when moving it fits clearly better (0.02 NCC) and by
           more than 3 px; then (a push, a keyframed move) it runs in straight lines between the three.
  time     camera frame for reel frame n = floor(src_in × camera fps + n × rate × camera fps / reel fps + offset + 0.5):
           the map's speed or conform, one whole camera frame per reel frame, never a blend (Premiere without frame
           blending). The offset is measured: on a moving camera a wrong frame with a shifted framing looks like the right
           one, so at the anchor the map's frame, the match's, and the best of a half-size search of the whole window
           (framing free to slide 24 px) with its two neighbours are each polished at full size. The best fit wins; fits
           within 0.005 NCC go to the map's time. Through that framing, five points of the shot (10 / 30 / 50 / 70 / 90 %)
           are then searched ±3 frames. A point counts as measured only when the fit falls away on both sides of one
           frame (0.01 NCC two frames out, not at the edge of the frames tried); two points agreeing can move the offset
           by whole frames. The report gives, per point, the measured frame minus the model's ("timing residual", camera
           frames). Where nothing singles a frame out (a still shot) the map's own time stands.
  picture  the camera frame is resized through that framing with Lanczos, the same picture camera_fidelity measures.

Input: the export (1080×1920) and the shot map camera_fidelity.py reads, or an EDL (scripts/preview_edl.py) whose "shots" are
these rows. Keys used: name, start, end, clip, src_in, rate, and rotation (or rot) when it is a right angle. Scale and
position are not read: the framing is measured from the export. Run from the studio root: relative clip paths resolve there.

A shot is skipped, never the whole run, and listed with its reason, when it has no "clip" (card, graphic, generated shot),
its clip is missing, it lies past the export's end, no framing is found, or the best match is weak (NCC < --min-ncc, 0.35 as
in camera_fidelity).

Writes <out>.mp4 (H.264 High, yuv420p, CRF 16, the export's frame rate, no audio unless --audio: then the export's own, cut to
the same shots), <out>.json (per shot: match NCC, width shown, camera offset, timing residuals, framing drift, where the
shot sits in the wipe file, and the skipped shots) and, with --split-still, <out>_stills/<shot>.jpg: the shot's middle
frame with the line at 50 %.

Limits:
  - The "camera" is whatever clip the map names. If that is a processed plate (denoise, depth blur, a bake), the wipe shows
    what came after it, not the whole chain from the sensor.
  - A dissolve or fade shows the export's blend against this shot's camera picture alone.
  - Overlays, type and grain are on the export side only; a heavy overlay can weaken a match.
  - Warp Stabilizer, a speed ramp, or a move that isn't a straight line between the three framings is followed only roughly:
    the report's drift and residual say how far off. Reverse speed and a rotation that isn't a right angle are skipped.
  - A boxed reel (the picture in a 16:9 or 4:3 window) needs --window X,Y,W,H: the wipe then runs inside the window and the
    bars stay the export's.
  - Camera frames are counted by number, so a variable-frame-rate clip drifts (the residuals show it; conform it first).
  - A short shot's sweep is quick. Use --hold to read it.

Usage (from the studio root):
  ./.venv/bin/python scripts/wipe_compare.py projects/<reel>/renders/exports/<reel>_v3_IG.mp4 \
      --map projects/<reel>/analysis/map_v3.json -o projects/<reel>/renders/previews/<reel>_v3_wipe.mp4
      [--shots 02_C083,05_C050] [--max-shots 6] [--hold] [--split-still] [--audio] [--window 0,606,1080,608]
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import camera_fidelity as cf  # noqa: E402
from camera_fidelity import EXACT, decode, edges, gray, load_font, match, ncc, phase_corr, probe, refine, resize  # noqa: E402
from encode_master import PICTURE, has_audio  # noqa: E402
from preview_edl import fps_arg, frames as to_frames, over  # noqa: E402

W, H = cf.W_OUT, cf.H_OUT
PROBES = (0.1, 0.3, 0.5, 0.7, 0.9)   # where in a shot the camera frame is looked for; framing at the first, middle and last
SEARCH = 3                            # camera frames tried either side of the model at each probe
PAD = 24                              # half-size px the framing may slide while the camera frame is looked for
DISTINCT = 0.01                       # the fit must fall this much (NCC) two frames from the best for a time to count as measured
TIE = 0.005                           # camera frames that fit this closely (NCC) are a tie: the map's own time wins
MOVED = 0.02                          # a framing has moved only when moving it fits this much better (NCC)
STATIC_PX = 3.0                       # framings within this many output px are one fixed framing (refine() steps 2 px)


# ---------- frames ----------
def turn(x: np.ndarray, q: int) -> np.ndarray:
    """q quarter-turns counter-clockwise, for (h, w, 3) or (n, h, w, 3)."""
    return np.ascontiguousarray(np.rot90(x, q, axes=(-3, -2))) if q else x


def frame_count(path: Path, info: dict) -> int:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of",
                          "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip().split(",")[0]
    return int(out) if out.isdigit() else int(round(info["duration"] * info["fps"]))


def cam_frames(clip: Path, j0: int, n: int, cam: dict, q: int, half: bool = False) -> np.ndarray:
    """n camera frames from frame number j0 (uint8), upright and turned q quarter-turns; at half size with `half`.
    Seeking half a frame early makes frame j0 the first one out. Fewer come back past the clip's end."""
    sw, sh = cam["w"], cam["h"]
    small = (int(sw * 0.5) // 2 * 2, int(sh * 0.5) // 2 * 2) if half else None
    return turn(decode(clip, (j0 - 0.5) / cam["fps"], n, (sw, sh), small, as_uint8=True), q)


class Frames:
    """Frames of one file in order, by frame number, from `first`: uint8, upright, optionally cropped (x, y, w, h) while
    decoding. Holds the last frame when the file runs out (`short` counts those)."""

    def __init__(self, path: Path, first: int, fps: float, size: tuple[int, int], crop: tuple | None = None):
        w, h = (crop[2], crop[3]) if crop else size
        vf = (f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}," if crop else "") + f"scale=flags=bicubic+{EXACT},format=rgb24"
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, (first - 0.5) / fps):.5f}", "-i", str(path),
                                   "-an", "-vf", vf, "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                  stdout=subprocess.PIPE)
        self.i, self.shape, self.last, self.short = first - 1, (h, w, 3), None, 0

    def get(self, j: int) -> np.ndarray | None:
        ended = False
        while self.i < j and not ended:
            buf = self.p.stdout.read(self.shape[0] * self.shape[1] * 3)
            if len(buf) < self.shape[0] * self.shape[1] * 3:
                ended = True
            else:
                self.last, self.i = np.frombuffer(buf, np.uint8).reshape(self.shape), self.i + 1
        self.short += ended
        return self.last

    def close(self) -> None:
        self.p.kill()
        self.p.stdout.close()
        self.p.wait()


# ---------- geometry ----------
def to_box(k: float, y0: int, x0: int, sw: int, sh: int, ww: int, wh: int) -> tuple[float, ...]:
    """camera_fidelity's framing (the source resized by k, then cut at y0, x0) as a box in source px."""
    w, h = round(sw * k), round(sh * k)
    return (x0 * sw / w, y0 * sh / h, (x0 + ww) * sw / w, (y0 + wh) * sh / h)


def box_at(track: list, n: float) -> tuple[float, ...]:
    """The framing at shot frame n: one box, or straight lines between (frame, box) anchors, continued past the ends."""
    if len(track) == 1:
        return track[0][1]
    i = min(max(1, next((i for i, (m, _) in enumerate(track) if m >= n), len(track) - 1)), len(track) - 1)
    (n0, b0), (n1, b1) = track[i - 1], track[i]
    u = (n - n0) / (n1 - n0)
    return tuple(a + (b - a) * u for a, b in zip(b0, b1))


def rebuild(src: np.ndarray, box: tuple, size: tuple[int, int], origin: tuple[int, int] = (0, 0)) -> np.ndarray:
    """The camera picture inside `box` (source px) at `size`, Lanczos, no grade: camera_fidelity's `ideal`, without resizing
    the whole frame. `origin` is where `src`'s top-left sits in the full frame when it was cropped while decoding."""
    h, w = src.shape[:2]
    x0, y0 = max(0.0, box[0] - origin[0]), max(0.0, box[1] - origin[1])
    x1, y1 = min(float(w), box[2] - origin[0]), min(float(h), box[3] - origin[1])
    return np.asarray(Image.fromarray(src).resize(size, Image.LANCZOS, box=(x0, y0, x1, y1)))


def line_x(n: int, total: int, hold: bool, win: tuple) -> int:
    """Where the wipe line stands at shot frame n: left edge → right edge → left edge of the window, eased; 50 % with hold."""
    p = 0.5 if hold or total < 2 else 0.5 - 0.5 * math.cos(2 * math.pi * n / (total - 1))
    return win[0] + int(round(p * win[2]))


# ---------- matching ----------
def full_match(F: np.ndarray, clip: Path, cam: dict, q: int, j_mid: int, span: int, sw: int, sh: int):
    """camera_fidelity's search around camera frame j_mid (±span frames): (ncc, camera frame, k, y0, x0) or None."""
    j_lo = max(0, j_mid - span)
    small = cam_frames(clip, j_lo, j_mid + span - j_lo + 1, cam, q, half=True)
    best = match(F, small, 0.5, sw, sh)
    del small
    if best is None:
        return None
    c0, i, k, y0, x0 = best
    S = cam_frames(clip, j_lo + i, 1, cam, q)
    top = refine(F, S[0].astype(np.float32) / 255, k, y0, x0) if len(S) else None
    return (*top[:1], j_lo + i, *top[1:]) if top else (c0, j_lo + i, k, y0, x0)


def time_search(F: np.ndarray, clip: Path, cam: dict, q: int, j_lo: int, j_hi: int, box: tuple, size: tuple[int, int],
                sw: int, sh: int) -> dict[int, tuple[float, int, int]]:
    """How well each camera frame j_lo..j_hi fits the export frame F through `box`: {frame: (edge NCC, dy, dx)}, at half
    size. The box may slide up to PAD px where the source has picture to spare (dy, dx, in output px), because on a moving
    camera a wrong frame and a shifted framing look alike: time and position are searched together."""
    w2, h2 = size[0] // 2, size[1] // 2
    Fe = edges(gray(resize(F, w2, h2)))
    if j_hi < max(0, j_lo):
        return {}
    fr = cam_frames(clip, max(0, j_lo), j_hi - max(0, j_lo) + 1, cam, q, half=True)
    if len(fr) == 0:
        return {}
    ry, rx = fr.shape[1] / sh, fr.shape[2] / sw
    kx, ky = w2 / (box[2] - box[0]), h2 / (box[3] - box[1])        # half-size output px per source px
    pl, pt = (int(max(0, min(PAD, math.floor(box[0] * kx)))), int(max(0, min(PAD, math.floor(box[1] * ky)))))
    pr, pb = (int(max(0, min(PAD, math.floor((sw - box[2]) * kx)))), int(max(0, min(PAD, math.floor((sh - box[3]) * ky)))))
    wide = ((box[0] - pl / kx) * rx, (box[1] - pt / ky) * ry, (box[2] + pr / kx) * rx, (box[3] + pb / ky) * ry)
    out = {}
    for i, f in enumerate(fr):
        B = edges(gray(rebuild(f, wide, (w2 + pl + pr, h2 + pt + pb)).astype(np.float32) / 255))
        best = (ncc(B[pt:pt + h2, pl:pl + w2], Fe), 0, 0)
        if pl + pr + pt + pb:
            dy, dx = phase_corr(B, Fe)
            if dy + h2 <= B.shape[0] and dx + w2 <= B.shape[1]:
                c = ncc(B[dy:dy + h2, dx:dx + w2], Fe)
                if c > best[0]:
                    best = (c, 2 * (dy - pt), 2 * (dx - pl))
        out[max(0, j_lo) + i] = best
    return out


def luma(S: np.ndarray) -> Image.Image:
    """One camera frame (uint8) as a float luma image, for polish()."""
    return Image.fromarray(np.ascontiguousarray(gray(S.astype(np.float32) / 255), dtype=np.float32))


def polish(Fe: np.ndarray, G: Image.Image, start: tuple[float, float, float], size: tuple[int, int],
           steps: tuple = (1.0, 0.5, 0.25)):
    """Part-pixel finish of a framing, on full-size edge maps. refine() steps 2 px and 0.25 %; on a locked-off shot that
    is as much as one frame of movement, enough to make the wrong camera frame fit best. Fe: the export frame's edge map.
    G: the camera frame's luma. start and result: (x0, y0, s), the framing's top-left in source px and its scale in output
    px per source px. Returns (edge NCC, x0, y0, s). Steps of 1, 0.5 and 0.25 output px, uphill only; with no steps, the
    start's own fit."""
    sw, sh = G.size
    ww, wh = size
    s_min = max(ww / sw, wh / sh)

    def fit(cx: float, cy: float, s: float):
        s = max(s, s_min)
        x0, y0 = min(max(0.0, cx - ww / s / 2), sw - ww / s), min(max(0.0, cy - wh / s / 2), sh - wh / s)
        B = np.asarray(G.resize(size, Image.LANCZOS, box=(x0, y0, min(float(sw), x0 + ww / s), min(float(sh), y0 + wh / s))))
        return ncc(edges(B)[::2, ::2], Fe[::2, ::2]), x0 + ww / s / 2, y0 + wh / s / 2, s

    top = fit(start[0] + ww / start[2] / 2, start[1] + wh / start[2] / 2, start[2])
    for px in steps:
        for _ in range(3):
            moved = False
            for dx, dy, ds in ((px, 0, 0), (-px, 0, 0), (0, px, 0), (0, -px, 0), (0, 0, px), (0, 0, -px)):
                c = fit(top[1] + dx / top[3], top[2] + dy / top[3], top[3] * (1 + 2 * ds / max(ww, wh)))
                if c[0] > top[0] + 1e-5:
                    top, moved = c, True
            if not moved:
                break
    c, cx, cy, s = top
    return c, cx - ww / s / 2, cy - wh / s / 2, s


def frame_box(v: tuple, size: tuple[int, int]) -> tuple[float, ...]:
    """polish()'s (ncc, x0, y0, s) as a box in source px."""
    return (v[1], v[2], v[1] + size[0] / v[3], v[2] + size[1] / v[3])


def peak(c: dict[int, tuple]) -> tuple[int, bool]:
    """The best-fitting frame, and whether the picture really singles it out: the fit must fall away on both sides of it,
    by DISTINCT two frames out, and it must not sit at the edge of the frames tried (the true best may lie outside).
    A still shot, or noise, gives a flat or jagged curve: not measurable."""
    j = max(c, key=lambda v: c[v][0])
    for s in (-1, 1):
        if j + s not in c:
            return j, False
        if j + 2 * s in c:
            if not (c[j][0] > c[j + s][0] > c[j + 2 * s][0] and c[j][0] - c[j + 2 * s][0] >= DISTINCT):
                return j, False
        elif c[j][0] - c[j + s][0] < DISTINCT / 2:
            return j, False
    return j, True


def analyse(s: dict, export: Path, fps: float, n_export: int, win: tuple, a) -> dict:
    """Find one shot's camera frames and framing. Returns the report row; "status" is "ok" or "skipped" (with "why")."""
    row = {"name": s["name"], "start": s["start"], "end": s["end"], "clip": s.get("clip")}

    def skip(why: str, **more) -> dict:
        return {**row, "status": "skipped", "why": why, **more}

    if not s.get("clip"):
        return skip("no camera clip in the map (card, graphic or generated shot)")
    clip = Path(s["clip"])
    if not clip.exists():
        return skip(f"camera clip not found: {clip} (paths resolve from the studio root)")
    rate = float(s.get("rate", 1.0))
    if rate < 0:
        return skip("reverse speed is not handled")
    rot = float(s.get("rotation", s.get("rot", 0)) or 0)
    if abs(rot / 90 - round(rot / 90)) > 1e-3:
        return skip(f"rotation {rot:g}° is not a right angle")
    q = int(round(-rot / 90)) % 4                       # Premiere turns clockwise for a positive rotation
    f0, f1 = to_frames(s["start"], fps), min(to_frames(s["end"], fps), n_export)
    total = f1 - f0
    if total < 2:
        return skip("the shot is past the export's end (check the map's start/end)")
    cam = probe(clip)
    if cam["fps"] <= 0:
        return skip("the camera clip has no frame rate")
    sw, sh = (cam["h"], cam["w"]) if q % 2 else (cam["w"], cam["h"])
    wx, wy, ww, wh = win
    step = rate * cam["fps"] / fps                      # camera frames per reel frame
    base = float(s.get("src_in", 0.0)) * cam["fps"]

    pts, F = sorted({int(round(p * (total - 1))) for p in PROBES}), {}
    for n in pts:
        fr = decode(export, (f0 + n - 0.5) / fps, 1, (W, H))
        if len(fr):
            F[n] = np.ascontiguousarray(fr[0][wy:wy + wh, wx:wx + ww])
    pts = [n for n in pts if n in F]
    if not pts:
        return skip("no export frames could be read for the shot")
    mid = pts[len(pts) // 2]

    # 1. the framing and the camera frame, by camera_fidelity's search: the middle first, then its neighbours
    span, anchor, seen = max(1, int(round(a.slack * cam["fps"]))), None, []
    for n in sorted(pts, key=lambda n: abs(n - mid))[:3]:
        r = full_match(F[n], clip, cam, q, int(round(base + n * step)), span, sw, sh)
        if r:
            seen.append((r[0], n, r))
            if r[0] >= a.min_ncc:
                break
    if not seen:
        return skip("no framing found near the map's camera time (check clip, src_in and rate)")
    c_top, n_top, r_top = max(seen, key=lambda v: v[0])
    if c_top < a.min_ncc / 2:                           # between half the line and the line: step 3 decides, on the right frame
        return skip(f"match confidence too low (best NCC {c_top:.2f} < {a.min_ncc:g})", ncc=round(c_top, 3))
    anchor = (n_top, *r_top)
    n_a, c_a, j_a, k, y0, x0 = anchor
    box = to_box(k, y0, x0, sw, sh, ww, wh)

    # 2. the anchor's camera frame. The whole ±slack window is read at half size, time and position together; then the
    #    frames that came out of it, the match's own and the map's are each fitted to a part of a pixel at full size. The
    #    best fit is the frame; fits within TIE go to the map's own time (a still shot, an even pan: the picture can't tell).
    near = min(12, max(SEARCH, int(round(SEARCH * step))))
    Fe = {n: edges(gray(F[n])) for n in pts}
    wide = time_search(F[n_a], clip, cam, q, int(round(base + n_a * step)) - span, int(round(base + n_a * step)) + span,
                       box, (ww, wh), sw, sh)
    if not wide:
        return skip("the camera clip ends before the shot's middle (check src_in and rate)")
    j_pk = max(wide, key=lambda v: wide[v][0])
    j_map = min(max(int(math.floor(base + n_a * step + 0.5)), min(wide)), max(wide))
    start, fits, lum = (box[0], box[1], ww / (box[2] - box[0])), {}, {}
    for j in dict.fromkeys((j_map, j_a, j_pk - 1, j_pk, j_pk + 1)):
        S = cam_frames(clip, j, 1, cam, q) if j >= 0 else ()
        if len(S):
            sy, sx = wide.get(j, (0, 0, 0))[1:]
            lum[j] = luma(S[0])
            fits[j] = polish(Fe[n_a], lum[j], (start[0] + sx / start[2], start[1] + sy / start[2], start[2]), (ww, wh))
    if not fits:
        return skip("the camera clip ends before the shot's middle (check src_in and rate)")
    j_a = max(fits, key=lambda j: fits[j][0])
    if j_map in fits and fits[j_map][0] >= fits[j_a][0] - TIE:
        j_a = j_map
    d = j_a - (base + n_a * step)
    held, lum = fits[j_a], {n_a: lum[j_a]}
    picked = {"shot_frame": n_a, "map_frame": j_map, "cam_frame": j_a, "fits": {str(j): round(v[0], 3) for j, v in sorted(fits.items())}}
    box = frame_box(held, (ww, wh))

    # the same search, ±near frames, at every probe through that framing; the offset most measured probes agree with
    curves, best = {}, {}
    for n in pts:
        j_c = int(math.floor(base + n * step + d + 0.5))
        curves[n] = time_search(F[n], clip, cam, q, j_c - near, j_c + near, box, (ww, wh), sw, sh)
        if curves[n]:
            best[n] = peak(curves[n])
    measured = [(n, j) for n, (j, ok) in best.items() if ok]
    if measured:
        # mid-plateau: part of a frame always, a whole frame or more only when two probes say so (one probe alone can be
        # a look-alike frame)
        shifts = np.arange(-(near * 100 + 49), near * 100 + 50) / 100
        score = np.array([sum(int(math.floor(base + n * step + d + v + 0.5)) == j for n, j in measured) for v in shifts])
        allowed = (np.abs(shifts) <= 0.49) | (score >= 2)
        top = np.flatnonzero(allowed & (score == score[allowed].max()))
        runs = np.split(top, np.flatnonzero(np.diff(top) > 1) + 1)
        run = min(runs, key=lambda r: float(np.abs(shifts[r]).min()))
        d += float(shifts[run[len(run) // 2]])

    def model(n: int) -> int:
        return max(0, int(math.floor(base + n * step + d + 0.5)))

    # 3. the framing, to a part of a pixel, on the frames the wipe will show: the anchor and near both ends. Each starts
    #    from the anchor's framing or from refine()'s (±8 px, ±1.5 %, for a push or a move), whichever fits better.
    anchors = {}
    for n in dict.fromkeys((pts[0], n_a, pts[-1])):
        if n not in best:
            continue
        if n == n_a and model(n) == j_a:
            top, G = held, lum[n_a]
        else:
            S = cam_frames(clip, model(n), 1, cam, q)
            if len(S) == 0:
                continue
            G, sy, sx = luma(S[0]), *curves[n].get(model(n), (0, 0, 0))[1:]
            tries = [polish(Fe[n], G, held[1:], (ww, wh))]
            r = refine(F[n], S[0].astype(np.float32) / 255, k, max(0, y0 + sy), max(0, x0 + sx))
            if r:
                rb = to_box(r[1], r[2], r[3], sw, sh, ww, wh)
                if max(abs(u - v) for u, v in zip(rb, frame_box(tries[0], (ww, wh)))) * held[3] > 1.5:
                    tries.append(polish(Fe[n], G, (rb[0], rb[1], ww / (rb[2] - rb[0])), (ww, wh)))
            top = max(tries, key=lambda v: v[0])
        if top[0] >= a.min_ncc:
            anchors[n], lum[n] = top, G
    if not anchors:
        return skip(f"match confidence too low (best NCC {c_a:.2f} < {a.min_ncc:g})", ncc=round(c_a, 3))
    n_ref = max(anchors, key=lambda n: anchors[n][0])
    for n in anchors:                                   # a weak anchor's polish wanders: same framing unless clearly better
        if n != n_ref:
            same = polish(Fe[n], lum[n], anchors[n_ref][1:], (ww, wh), steps=())
            if same[0] >= anchors[n][0] - MOVED:
                anchors[n] = same
    boxes = {n: frame_box(v, (ww, wh)) for n, v in anchors.items()}
    drift = max(abs(b - r) * anchors[n_ref][3] for bx in boxes.values() for b, r in zip(bx, boxes[n_ref]))
    track = [(n_ref, boxes[n_ref])] if drift <= STATIC_PX or len(boxes) < 2 else sorted(boxes.items())

    resid = {n: j - model(n) for n, (j, ok) in best.items() if ok}
    worst = max((abs(v) for v in resid.values()), default=0)
    return {**row, "status": "ok", "f0": f0, "frames": total, "rate": rate, "quarter_turns": q,
            "cam_fps": round(cam["fps"], 4), "cam_size": [sw, sh],
            "ncc": round(min(v[0] for v in anchors.values()), 3),
            "ncc_at": {str(n): round(v[0], 3) for n, v in sorted(anchors.items())},
            "width_pct": round(100 * max(ww / sw, wh / sh) / anchors[n_ref][3], 1),
            "framing": "fixed" if len(track) == 1 else "tracked", "drift_px": round(drift, 1),
            "cam_first_frame": model(0), "cam_frames_per_reel_frame": round(step, 5),
            "cam_offset_frames": round(d, 2), "cam_offset_s": round(d / cam["fps"], 4),
            "timing": {"probes": [{"shot_frame": n, "cam_frame": j, "model": model(n), "ncc": round(curves[n][j][0], 3),
                                   "residual": resid.get(n)} for n, (j, _) in sorted(best.items())],
                       "anchor": picked, "measured": len(resid), "of": len(best), "max_residual_frames": worst,
                       "max_residual_ms": round(1000 * worst / cam["fps"], 1)},
            "cam_model": {"base": base, "step": step, "offset": d},      # camera frame = floor(base + n × step + offset + 0.5)
            "boxes": [[n, [round(v, 4) for v in b]] for n, b in track],  # [shot frame, camera px x0, y0, x1, y1]
            "_track": track, "_model": (base, step, d), "_cam": cam}


# ---------- drawing ----------
def pill(text: str, font, alpha: int = 150) -> np.ndarray:
    """Text on a translucent dark pill, RGBA float 0..1 (drawn with PIL: this ffmpeg has no drawtext)."""
    x0, y0, x1, y1 = font.getbbox(text)
    im = Image.new("RGBA", (x1 - x0 + 24, y1 - y0 + 18), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=8, fill=(0, 0, 0, alpha))
    d.text((12 - x0, 9 - y0), text, fill=(255, 255, 255, 235), font=font)
    return np.asarray(im, np.float32) / 255


def stamp(frame: np.ndarray, patch: np.ndarray, x: int, y: int) -> None:
    h, w = patch.shape[:2]
    if x < 0 or y < 0 or x + w > frame.shape[1] or y + h > frame.shape[0]:
        return
    part = frame[y:y + h, x:x + w]
    part[:] = np.clip(over(part.astype(np.float32), patch) + 0.5, 0, 255).astype(np.uint8)


def compose(E: np.ndarray, C: np.ndarray, x: int, win: tuple, tags: tuple, info: np.ndarray) -> np.ndarray:
    """Camera left of the line, export right of it (and everywhere outside the window), the 2 px line, the labels."""
    wx, wy, ww, wh = win
    out = E.copy()
    if x > wx:
        out[wy:wy + wh, wx:x] = C[:, :x - wx]
    a, b = max(wx, x - 1), min(wx + ww, x + 1)
    out[wy:wy + wh, a:b] = 255
    cam_tag, exp_tag = tags
    if x - 14 - cam_tag.shape[1] >= wx + 8:
        stamp(out, cam_tag, x - 14 - cam_tag.shape[1], wy + 28)
    if x + 14 + exp_tag.shape[1] <= wx + ww - 8:
        stamp(out, exp_tag, x + 14, wy + 28)
    stamp(out, info, 24, H - 96)
    return out


def render_shot(r: dict, export: Path, fps: float, win: tuple, enc, a, stills: Path | None, fonts: tuple) -> int:
    """Write one shot's frames to the encoder. Returns how many camera frames were held past the clip's end."""
    wx, wy, ww, wh = win
    base, step, d = r["_model"]
    cam, q, track, total = r["_cam"], r["quarter_turns"], r["_track"], r["frames"]
    crop, origin = None, (0, 0)
    if q == 0:                                          # decode only the part of the camera frame the shot shows
        bx = [box_at(track, n) for n in (0, total - 1)] + [b for _, b in track]
        cx, cy = max(0, int(min(b[0] for b in bx) - 8) // 2 * 2), max(0, int(min(b[1] for b in bx) - 8) // 2 * 2)
        cw = min(cam["w"], int(math.ceil(max(b[2] for b in bx) + 8))) - cx
        ch = min(cam["h"], int(math.ceil(max(b[3] for b in bx) + 8))) - cy
        if cw // 2 * 2 >= 16 and ch // 2 * 2 >= 16:
            crop, origin = (cx, cy, cw // 2 * 2, ch // 2 * 2), (cx, cy)
    camf = Frames(Path(r["clip"]), max(0, int(math.floor(base + d + 0.5))), cam["fps"], (cam["w"], cam["h"]), crop)
    expf = Frames(export, r["f0"], fps, (W, H))
    tags = (pill("CAMERA", fonts[0]), pill("EXPORT", fonts[0]))
    try:
        for n in range(total):
            E = expf.get(r["f0"] + n)
            S = camf.get(max(0, int(math.floor(base + n * step + d + 0.5))))
            if E is None or S is None:
                raise RuntimeError("no frames could be decoded")
            C = rebuild(turn(S, q), box_at(track, n), (ww, wh), origin)
            info = pill(f"{r['name']}   {(r['f0'] + n) / fps:6.2f} s", fonts[1])
            enc.stdin.write(compose(E, C, line_x(n, total, a.hold, win), win, tags, info).tobytes())
            if stills is not None and n == total // 2:
                still = stills / (re.sub(r"[^\w.#-]+", "_", r["name"]) + ".jpg")
                Image.fromarray(compose(E, C, wx + ww // 2, win, tags, info)).save(still, quality=92)
                r["still"] = str(still)
    finally:
        camf.close()
        expf.close()
    return camf.short


def audio_graph(rows: list, fps: float) -> str:
    """The export's audio, cut to the rendered shots and joined."""
    if len(rows) == 1:
        r = rows[0]
        return f"[1:a]atrim={r['f0'] / fps:.5f}:{(r['f0'] + r['frames']) / fps:.5f},asetpts=PTS-STARTPTS[a]"
    g = f"[1:a]asplit={len(rows)}" + "".join(f"[s{i}]" for i in range(len(rows))) + ";"
    g += "".join(f"[s{i}]atrim={r['f0'] / fps:.5f}:{(r['f0'] + r['frames']) / fps:.5f},asetpts=PTS-STARTPTS[t{i}];"
                 for i, r in enumerate(rows))
    return g + "".join(f"[t{i}]" for i in range(len(rows))) + f"concat=n={len(rows)}:v=0:a=1[a]"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("export", type=Path, help="the export or master (1080×1920)")
    ap.add_argument("--map", type=Path, required=True, help="shot map JSON, the one camera_fidelity.py reads (or an EDL)")
    ap.add_argument("-o", "--out", type=Path, required=True, help="the wipe video (.mp4); the report goes beside it as .json")
    ap.add_argument("--shots", help="comma-separated shot names: only these, in the map's order")
    ap.add_argument("--max-shots", type=int, help="stop after this many shots have matched")
    ap.add_argument("--hold", action="store_true", help="park the line at 50 %% instead of sweeping")
    ap.add_argument("--split-still", action="store_true", help="also write one JPG per shot, the line at 50 %%")
    ap.add_argument("--audio", action="store_true", help="carry the export's audio for the shots shown (default: silent)")
    ap.add_argument("--window", metavar="X,Y,W,H", help="a boxed reel's picture window, in export px (default: the full frame)")
    ap.add_argument("--slack", type=float, default=0.4, help="time search either side of the mapped camera time, s")
    ap.add_argument("--min-ncc", type=float, default=0.35, help="a match below this is too weak to show (camera_fidelity's line)")
    ap.add_argument("--crf", type=int, default=16)
    a = ap.parse_args()

    t_start = time.time()
    rp = probe(a.export)
    if (rp["w"], rp["h"]) != (W, H):
        sys.exit(f"export is {rp['w']}×{rp['h']}, expected {W}×{H}")
    fps, n_export = rp["fps"], frame_count(a.export, rp)
    win = (0, 0, W, H)
    if a.window:
        win = tuple(int(v) for v in a.window.split(","))
        if len(win) != 4 or win[0] < 0 or win[1] < 0 or win[0] + win[2] > W or win[1] + win[3] > H or min(win[2:]) < 16:
            sys.exit("--window X,Y,W,H must lie inside the 1080×1920 frame")
        cf.W_OUT, cf.H_OUT = win[2], win[3]             # camera_fidelity's matcher reads the picture size from these
    if not a.map.is_file():
        sys.exit(f"✗ map not found: {a.map}")
    data = json.loads(a.map.read_text())
    shots = data["shots"] if isinstance(data, dict) else data
    if isinstance(data, dict) and data.get("fps") and abs(float(data["fps"]) - fps) > 0.01:
        print(f"  ! the map says {float(data['fps']):g} fps, the export is {fps:g} fps: shot frames follow the export")
    seen: dict[str, int] = {}
    for s in shots:                                     # unique names, as camera_fidelity: a clip used twice keeps both
        seen[s["name"]] = seen.get(s["name"], 0) + 1
        if seen[s["name"]] > 1:
            s["name"] = f"{s['name']}#{seen[s['name']]}"
    want = [n.strip() for n in a.shots.split(",") if n.strip()] if a.shots else None
    for n in want or []:
        if n not in seen:
            print(f"  ! --shots: no shot named {n} in the map")

    rows, matched = [], 0
    print(f"{'shot':22s} {'':8s} {'NCC':>5s} {'width':>6s} {'cam offset':>11s} {'timing residual':>22s} {'framing':>14s}")
    for s in shots:
        if want is not None and s["name"] not in want:
            continue
        if a.max_shots and matched >= a.max_shots:
            break
        try:
            r = analyse(s, a.export, fps, n_export, win, a)
        except Exception as e:                          # one shot never fails the run
            r = {"name": s["name"], "start": s.get("start"), "end": s.get("end"), "clip": s.get("clip"),
                 "status": "skipped", "why": f"error while matching: {type(e).__name__}: {e}"}
        rows.append(r)
        if r["status"] != "ok":
            print(f"{r['name']:22s} {'skipped':8s} {r['why']}")
            continue
        matched += 1
        t = r["timing"]
        print(f"{r['name']:22s} {'ok':8s} {r['ncc']:5.2f} {r['width_pct']:5.0f}% {r['cam_offset_frames']:+8.2f} fr "
              f"{t['max_residual_frames']:3d} fr ({t['measured']}/{t['of']} measured) "
              f"{r['framing']:>7s} {r['drift_px']:4.1f} px", flush=True)

    good = [r for r in rows if r["status"] == "ok"]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    stills = None
    if a.split_still and good:
        stills = a.out.with_name(a.out.stem + "_stills")
        stills.mkdir(parents=True, exist_ok=True)
    report = {"export": str(a.export), "map": str(a.map), "out": str(a.out), "fps": fps, "line": "hold" if a.hold else "sweep",
              "window": list(win), "frames": 0, "duration": 0.0, "shots": rows,
              "skipped": [{"name": r["name"], "why": r["why"]} for r in rows if r["status"] != "ok"]}
    side = a.out.with_suffix(".json")

    def write_report() -> None:
        side.write_text(json.dumps({k: ([{kk: vv for kk, vv in r.items() if not kk.startswith("_")} for r in v]
                                        if k == "shots" else v) for k, v in report.items()}, indent=1))

    if not good:
        write_report()
        sys.exit(f"✗ no shot could be matched: nothing to show ({side})")

    with_audio = a.audio and has_audio(a.export)
    if a.audio and not with_audio:
        print("  ! --audio: the export has no audio, the wipe is silent")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fps_arg(fps), "-i", "-"]
    if with_audio:
        cmd += ["-i", str(a.export), "-filter_complex", audio_graph(good, fps), "-map", "0:v", "-map", "[a]",
                "-c:a", "aac", "-b:a", "256k"]
    else:
        cmd += ["-an"]
    enc = subprocess.Popen([*cmd, *PICTURE, "-crf", str(a.crf), "-movflags", "+faststart", str(a.out)], stdin=subprocess.PIPE)
    fonts = (load_font(30), load_font(26))
    at = 0
    for r in good:
        try:
            held = render_shot(r, a.export, fps, win, enc, a, stills, fonts)
        except BrokenPipeError:
            break
        except Exception as e:                          # the frames already written stay; the shot is marked
            r["render_error"] = f"{type(e).__name__}: {e}"
            held = 0
            print(f"  ! {r['name']}: {r['render_error']}")
        r["out_first_frame"], r["out_frames"] = at, r["frames"]
        if held:
            r["cam_frames_held"] = held
            print(f"  ! {r['name']}: the camera clip ends {held} frames early, its last frame is held")
        at += r["frames"]
    enc.stdin.close()
    enc.wait()
    report["frames"], report["duration"] = at, round(at / fps, 3)
    write_report()
    if enc.returncode:
        sys.exit("✗ the encoder failed")
    skipped = report["skipped"]
    print(f"✓ {a.out}  ({len(good)} shots, {at / fps:.2f} s, {at} frames, {time.time() - t_start:.0f} s)")
    if stills:
        print(f"  stills → {stills}/")
    if skipped:
        print(f"  skipped {len(skipped)}: " + "; ".join(f"{k['name']} ({k['why']})" for k in skipped))
    print(f"  report → {side}")


if __name__ == "__main__":
    main()
