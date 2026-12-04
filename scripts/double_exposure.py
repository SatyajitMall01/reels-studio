#!/usr/bin/env python3
"""
double_exposure.py — two pictures on top of each other: a cover still, a held double exposure, a long dissolve.

Why: paused on the middle frame of a cross dissolve, two shots read as one double exposure (men-sit-alone v5c, 23.38 s:
a seated man in daylight over a night profile). This makes that frame on purpose, so it can be looked at before it is
built: as a reel cover, as a hold, or as a dissolve long enough to see. A hold and a long dissolve are designed moves:
they go in the brief's effect list and the director approves them (effects-playbook §0).

The frame is always 1080×1920. Each source, a video or an image, fills it (centre crop, Lanczos); `--a-zoom` /
`--b-zoom` (1.0 or more) and `--a-shift` / `--b-shift X,Y` (output px, +X right, +Y down) reframe one source. A source
is written `path` or `path@seconds`. A negative shift needs the `=` form: `--a-shift=-60,0`.

Blend (`--mode`, `--weight` 0–1, default 0.5):
  mix      out = (1 − w)·A + w·B                 what a cross dissolve shows at weight w
  screen   out = 1 − (1 − A)·(1 − w·B)           brighter: lights add, blacks stay out of the way
  lighten  out = max(A, w·B)                     the brighter of the two, channel by channel
`--linear` blends in linear light (a 2.4 power, BT.1886) instead of on the encoded values. Encoded is the default.

  still   one frame of each      → out.png, out_sheet.jpg (the cover, Instagram's 3:4 profile-grid crop outlined, and
                                   that crop alone), out.json (sources, times, framing, mode, weight, luma p02/p50/p98
                                   of A, B and the blend). No type is drawn.
  sheet   candidates, labelled   → sheet.jpg (+ sheet.json): every A time × B time, or the times × `--weights` when one
                                   side has a single time. 16 cells at most.
  clip    a hold or a dissolve   → out.mov (ProRes 422 HQ, 1080×1920, `--fps`, no audio, BT.709 tags),
                                   out_preview.mp4 (H.264), out.json (settings, per-frame weights, `premiere_recipe`).
          `--hold W`: both pictures for the whole clip, B at weight W.
          `--dissolve N`: A plays, B takes over across N frames centred in the duration (linear; `--ease` smoothstep).
          In screen and lighten, a dissolve brings B up to full by the middle, then takes A down.

Usage:
  ./.venv/bin/python scripts/double_exposure.py still --a SRC[@S] --b SRC[@S] -o out.png [--no-levels]
        [--mode mix|screen|lighten] [--weight 0.5] [--linear] [--a-zoom Z] [--b-zoom Z] [--a-shift X,Y] [--b-shift X,Y]
  ./.venv/bin/python scripts/double_exposure.py sheet --a SRC --a-times t1,t2,… --b SRC --b-times t1,t2,… -o sheet.jpg
        [--weights 0.35,0.5,0.65] [--mode …] [--weight …] [--linear] [framing options]
  ./.venv/bin/python scripts/double_exposure.py clip --a CLIP --a-in S --b CLIP --b-in S --dur S --fps F -o out.mov
        (--hold W | --dissolve N [--ease]) [--mode …] [--linear] [framing options]

Reads 8 bits a channel (a 10-bit source is rounded on the way in); the blend is done in floating point and the ProRes
is written from 16 bits. Frames are found by number from a constant frame rate: a variable-rate file can land a frame
off. A clip at another frame rate than `--fps` repeats or drops frames; nothing is frame-blended.

Exit codes: 0 ok · 1 a source is missing, unreadable or shorter than the time asked · 2 bad arguments.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from camera_fidelity import H_OUT, LUMA, W_OUT, decode, load_font, probe  # noqa: E402
from encode_master import PICTURE  # noqa: E402  (H.264 High, BT.709 TV range, tagged)
from preview_edl import fps_arg, frames as to_frames  # noqa: E402
from wipe_compare import Frames  # noqa: E402  (one file's frames in order, by frame number)

W, H = W_OUT, H_OUT
GAMMA = 2.4                           # --linear: encoded value ** 2.4 (BT.1886 display light)
GRID_Y = (240, 1680)                  # Instagram's profile grid shows the cover's middle 3:4: 1080×1440
MAX_CELLS = 16                        # a candidate sheet stays readable up to here
TILE = (360, 640)                     # one candidate on the sheet
IMAGES = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}
MODES = ("mix", "screen", "lighten")
BT709 = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
BG, INK, DIM, MARK = (14, 14, 14), (255, 255, 255), (170, 170, 170), (240, 210, 80)
REALITY = ".claude/skills/cinematic-reel/premiere-mcp-reality.md"


def die(msg: str) -> None:
    """A bad argument."""
    print(f"✗ {msg}", file=sys.stderr)
    sys.exit(2)


def fail(msg: str) -> None:
    """A source that is missing, unreadable or too short; or an encoder that failed."""
    print(f"✗ {msg}", file=sys.stderr)
    sys.exit(1)


# ---------- arguments ----------
def pair(text: str) -> tuple[float, float]:
    try:
        x, y = (float(v) for v in text.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected X,Y in output px, got {text!r}")
    return x, y


def number_list(text: str) -> list[float]:
    try:
        vals = [float(v) for v in text.split(",") if v.strip()]
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected numbers with commas between them, got {text!r}")
    if not vals:
        raise argparse.ArgumentTypeError("expected at least one number")
    return vals


def parse_src(text: str) -> tuple[Path, float | None]:
    """`path` or `path@seconds`. An `@` that isn't followed by a number belongs to the path."""
    head, sep, tail = text.rpartition("@")
    if sep and head:
        try:
            return Path(head).expanduser(), float(tail)
        except ValueError:
            pass
    return Path(text).expanduser(), None


def check_weight(w: float, name: str = "--weight") -> float:
    if not (0.0 <= w <= 1.0):          # also catches nan
        die(f"{name} {w:g} is outside 0–1")
    return w


# ---------- sources ----------
class Source:
    """One side of the blend: where it is, what it is, and how it sits in the 1080×1920 frame."""

    def __init__(self, tag: str, text: str, zoom: float, shift: tuple[float, float]):
        self.tag = tag
        self.path, self.t = parse_src(text)
        if self.t is not None and self.t < 0:
            die(f"{tag}: a time can't be negative ({self.t:g} s)")
        if not (zoom >= 1.0):
            die(f"--{tag.lower()}-zoom {zoom:g} is below 1.0: the picture would no longer fill the frame")
        if not self.path.is_file():
            fail(f"{tag}: source not found: {self.path}")
        self.image = self.path.suffix.lower() in IMAGES
        self.still: np.ndarray | None = None
        if self.image:
            try:
                self.still = np.asarray(ImageOps.exif_transpose(Image.open(self.path)).convert("RGB"))
            except Exception:  # noqa: BLE001  (PIL raises several kinds for a bad file)
                fail(f"{tag}: can't read {self.path} as an image")
            self.h, self.w = self.still.shape[:2]
            self.fps, self.duration = 0.0, None
            if self.t is not None:
                print(f"! {tag}: {self.path.name} is a still, the time {self.t:g} s is ignored")
                self.t = None
        else:
            try:
                p = probe(self.path)
            except (subprocess.CalledProcessError, IndexError, KeyError, ValueError):
                fail(f"{tag}: can't read {self.path} as video (no picture stream ffprobe can open)")
            self.w, self.h, self.fps, self.duration = p["w"], p["h"], p["fps"], p["duration"]
            if not (self.w and self.h and self.fps > 0):
                fail(f"{tag}: can't read {self.path} as video (no size or frame rate)")
        self.zoom = zoom
        self._frame_it(shift)

    def _frame_it(self, asked: tuple[float, float]) -> None:
        """Cover fit: the box of source px that fills the frame, after zoom and shift. A shift is held inside the
        picture, so the frame never shows an edge."""
        base = max(W / self.w, H / self.h)
        s = base * self.zoom
        slack = (max(0.0, (self.w * s - W) / 2), max(0.0, (self.h * s - H) / 2))      # output px either way
        got = tuple(float(np.clip(v, -m, m)) for v, m in zip(asked, slack))
        if any(abs(g - v) > 1e-6 for g, v in zip(got, asked)):
            need = max((W + 2 * abs(asked[0])) / (self.w * base), (H + 2 * abs(asked[1])) / (self.h * base))
            print(f"! {self.tag}: shift {asked[0]:g},{asked[1]:g} px asked, {got[0]:g},{got[1]:g} px fits at zoom "
                  f"{self.zoom:g} (zoom {need:.2f} or more to move that far)")
        bw, bh = W / s, H / s
        cx, cy = self.w / 2 - got[0] / s, self.h / 2 - got[1] / s
        self.asked, self.shift = asked, got
        self.box = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
        self.same = (self.w, self.h) == (W, H) and max(abs(self.box[0]), abs(self.box[1])) < 1e-6 and self.zoom == 1.0

    def fit(self, frame: np.ndarray) -> np.ndarray:
        """A source frame (h, w, 3 uint8) → the 1080×1920 frame."""
        if self.same:
            return frame
        return np.asarray(Image.fromarray(frame).resize((W, H), Image.LANCZOS, box=self.box))

    def frame_no(self, t: float) -> int:
        """The frame on screen at t seconds."""
        return int(math.floor(t * self.fps + 1e-3))

    def check_time(self, t: float, upto: float | None = None) -> None:
        """Exit 1 when t (or the span t…upto) is past the source's end."""
        if self.image or not self.duration:
            return
        if t >= self.duration:
            fail(f"{self.tag}: {t:g} s is past the end of {self.path.name} ({self.duration:.2f} s)")
        if upto is not None and upto > self.duration + 0.5 / self.fps:
            fail(f"{self.tag}: {self.path.name} runs out: in {t:g} s + {upto - t:g} s is past its end "
                 f"({self.duration:.2f} s)")

    def grab(self, t: float | None) -> np.ndarray:
        """The fitted frame at t (a still ignores t)."""
        if self.image:
            return self.fit(self.still)
        self.check_time(t)
        j = self.frame_no(t)
        try:                                               # half a frame early makes frame j the first one out
            fr = decode(self.path, (j - 0.5) / self.fps, 1, (self.w, self.h), as_uint8=True)
        except (subprocess.CalledProcessError, ValueError):
            fail(f"{self.tag}: ffmpeg could not decode {self.path.name} at {t:g} s")
        if not len(fr):
            fail(f"{self.tag}: no frame at {t:g} s in {self.path.name} (past its last frame)")
        return self.fit(fr[0])

    def describe(self, t: float | None = None) -> dict:
        d = {"path": str(self.path), "kind": "image" if self.image else "video", "source_size": [self.w, self.h],
             "zoom": self.zoom, "shift_asked_px": list(self.asked), "shift_px": [round(v, 2) for v in self.shift],
             "box_source_px": [round(v, 2) for v in self.box]}
        if not self.image:
            d["fps"] = round(self.fps, 4)
            if t is not None:
                j = self.frame_no(t)
                d.update(time=t, frame=j, frame_time=round(j / self.fps, 4))
        return d

    def at(self, t: float | None) -> str:
        return "still" if self.image else f"{t:.2f} s"


# ---------- the blend ----------
def gains_for(mode: str, w: float) -> tuple[float, float]:
    """A's and B's gain for a still or a hold at weight w."""
    return (1.0 - w, w) if mode == "mix" else (1.0, w)


def gains_at(mode: str, u: float) -> tuple[float, float]:
    """A's and B's gain at dissolve position u (0 = A alone, 1 = B alone)."""
    return (1.0 - u, u) if mode == "mix" else (min(1.0, 2.0 - 2.0 * u), min(1.0, 2.0 * u))


def blend(a8: np.ndarray, b8: np.ndarray, mode: str, ga: float, gb: float, linear: bool) -> np.ndarray:
    """Two fitted uint8 frames → float32 0..1."""
    if gb == 0.0 and ga == 1.0:
        return a8.astype(np.float32) / 255
    if ga == 0.0 and gb == 1.0:
        return b8.astype(np.float32) / 255
    a, b = a8.astype(np.float32) / 255, b8.astype(np.float32) / 255
    if linear:
        a, b = np.power(a, GAMMA), np.power(b, GAMMA)
    a, b = a * ga, b * gb
    if mode == "mix":
        out = a + b
    elif mode == "screen":
        out = 1.0 - (1.0 - a) * (1.0 - b)
    else:
        out = np.maximum(a, b)
    out = np.clip(out, 0.0, 1.0)
    return np.power(out, 1.0 / GAMMA) if linear else out


def to8(x: np.ndarray) -> np.ndarray:
    return (x * 255.0 + 0.5).astype(np.uint8)


def luma(x8: np.ndarray) -> dict:
    """Rec.709 luma of the encoded values, 0–255: the 2nd, 50th and 98th percentile."""
    p = np.percentile(x8.astype(np.float32) @ LUMA, (2, 50, 98))
    return {"p02": round(float(p[0]), 1), "p50": round(float(p[1]), 1), "p98": round(float(p[2]), 1)}


def blend_name(mode: str, w: float, linear: bool) -> str:
    return f"{mode} {w:.2f}" + (" linear" if linear else "")


# ---------- drawing ----------
def text_fit(d: ImageDraw.ImageDraw, text: str, width: int, size: int):
    """The largest font from `size` down that keeps the text inside `width`."""
    while size > 9:
        f = load_font(size)
        if d.textlength(text, font=f) <= width:
            return f
        size -= 1
    return load_font(size)


def cover_sheet(img8: np.ndarray, path: Path, title: str) -> None:
    """The cover at half size with the 3:4 grid crop outlined, next to that crop alone."""
    pad, head, sub = 16, 40, 30
    full = Image.fromarray(img8).resize((W // 2, H // 2), Image.LANCZOS)
    crop = Image.fromarray(img8[GRID_Y[0]:GRID_Y[1]]).resize((W // 2, (GRID_Y[1] - GRID_Y[0]) // 2), Image.LANCZOS)
    im = Image.new("RGB", (pad * 3 + W, head + sub + H // 2 + pad), BG)
    d = ImageDraw.Draw(im)
    d.text((pad, 10), title, font=text_fit(d, title, im.width - 2 * pad, 20), fill=MARK)
    f = load_font(16)
    x2, y = pad * 2 + W // 2, head + sub
    d.text((pad, head + 4), "cover 1080×1920 · the line is the grid crop", font=f, fill=INK)
    d.text((x2, head + 4), f"profile grid 3:4 · y {GRID_Y[0]}–{GRID_Y[1]}", font=f, fill=INK)
    im.paste(full, (pad, y))
    im.paste(crop, (x2, y + GRID_Y[0] // 2))
    for k in range(3):                                      # the crop's outline, 3 px, on the cover
        d.rectangle([pad + k, y + GRID_Y[0] // 2 + k, pad + W // 2 - 1 - k, y + GRID_Y[1] // 2 - 1 - k], outline=MARK)
    im.save(path, quality=90)


def grid_layout(lens: list[int]) -> tuple[int, int]:
    """Rows and columns: two varying things make the two axes; one wraps at four across."""
    multi = [n for n in lens if n > 1]
    if len(multi) == 2:
        return multi[0], multi[1]
    n = multi[0] if multi else 1
    rows = math.ceil(n / 4)
    return rows, math.ceil(n / rows)


# ---------- still ----------
def side_times(src: Source, times: list[float] | None, flag: str) -> list[float | None]:
    if src.image:
        if times:
            print(f"! {src.tag}: {src.path.name} is a still, {flag} is ignored")
        return [None]
    ts = times if times else ([src.t] if src.t is not None else None)
    if ts is None:
        die(f"{src.tag}: give {flag} or write the source as path@seconds")
    if any(t < 0 for t in ts):
        die(f"{src.tag}: a time can't be negative")
    return ts


def out_path(a, suffixes: tuple[str, ...], sources: list[Source]) -> Path:
    out: Path = a.out
    if out.suffix.lower() not in suffixes:
        die(f"-o must end in {' or '.join(suffixes)} (got {out.name})")
    for s in sources:
        if out.resolve() == s.path.resolve():
            die(f"-o is the {s.tag} source itself: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    return out


def cmd_still(a) -> int:
    w = check_weight(a.weight)
    A, B = Source("A", a.a, a.a_zoom, a.a_shift), Source("B", a.b, a.b_zoom, a.b_shift)
    out = out_path(a, (".png",), [A, B])
    ta, tb = side_times(A, None, "a time")[0], side_times(B, None, "a time")[0]
    fa, fb = A.grab(ta), B.grab(tb)
    ga, gb = gains_for(a.mode, w)
    img = to8(blend(fa, fb, a.mode, ga, gb, a.linear))
    lev = None
    if a.levels:
        # a 50/50 mix lifts the blacks and dims the highlights; stretch the blend back to the sources' own range
        la, lb, lm = luma(fa), luma(fb), luma(img)
        lo, hi = min(la["p02"], lb["p02"]), max(la["p98"], lb["p98"])
        if lm["p98"] - lm["p02"] >= 8:
            k = (hi - lo) / (lm["p98"] - lm["p02"])
            img = np.clip((img.astype(np.float32) - lm["p02"]) * k + lo, 0, 255).round().astype(np.uint8)
            lev = {"from_p02_p98": [lm["p02"], lm["p98"]], "to_p02_p98": [lo, hi], "gain": round(k, 3)}
    Image.fromarray(img).save(out)
    sheet = out.with_name(out.stem + "_sheet.jpg")
    title = (f"{blend_name(a.mode, w, a.linear)}{' · levels' if lev else ''} · A {A.path.name} {A.at(ta)} · "
             f"B {B.path.name} {B.at(tb)}")
    cover_sheet(img, sheet, title)
    lum = {"a": luma(fa), "b": luma(fb), "blend": luma(img)}
    side = out.with_suffix(".json")
    side.write_text(json.dumps({
        "tool": "double_exposure.py still", "out": str(out), "sheet": str(sheet), "size": [W, H],
        "mode": a.mode, "weight": w, "gain_a": ga, "gain_b": gb,
        "blend_space": f"linear light (power {GAMMA})" if a.linear else "encoded values",
        "a": A.describe(ta), "b": B.describe(tb),
        "levels": lev or "off",
        "luma_0_255": lum, "luma_note": "Rec.709 luma of the encoded 8-bit values: 2nd, 50th and 98th percentile",
        "grid_crop": {"aspect": "3:4", "y": list(GRID_Y), "size": [W, GRID_Y[1] - GRID_Y[0]]},
        "type": "none drawn",
    }, indent=2, ensure_ascii=False) + "\n")
    print(f"✓ {out}  ({blend_name(a.mode, w, a.linear)}, A {A.at(ta)}, B {B.at(tb)})")
    print(f"  sheet  {sheet}  (cover, 3:4 grid crop outlined, and the crop alone)")
    print("  luma p02/p50/p98   " + " · ".join(f"{k} {v['p02']:.0f}/{v['p50']:.0f}/{v['p98']:.0f}" for k, v in
                                                 (("A", lum["a"]), ("B", lum["b"]), ("blend", lum["blend"]))))
    print(f"  json   {side}")
    return 0


# ---------- sheet ----------
def cmd_sheet(a) -> int:
    check_weight(a.weight)
    for v in a.weights or []:
        check_weight(v, "--weights")
    A, B = Source("A", a.a, a.a_zoom, a.a_shift), Source("B", a.b, a.b_zoom, a.b_shift)
    out = out_path(a, (".jpg", ".jpeg", ".png"), [A, B])
    ta, tb = side_times(A, a.a_times, "--a-times"), side_times(B, a.b_times, "--b-times")
    ws = a.weights or ([0.35, 0.5, 0.65] if len(ta) == 1 and len(tb) == 1 else [a.weight])
    lens = [len(ta), len(tb), len(ws)]
    if all(n > 1 for n in lens):
        die("A times, B times and weights all vary: a sheet has two axes, so fix one of them")
    n = lens[0] * lens[1] * lens[2]
    if n > MAX_CELLS:
        die(f"the grid would have {n} cells ({lens[0]} A × {lens[1]} B × {lens[2]} weights); {MAX_CELLS} is the most. "
            "Give fewer times or weights")
    for s, ts in ((A, ta), (B, tb)):
        for t in ts:
            s.check_time(t)
    fa, fb = {t: A.grab(t) for t in ta}, {t: B.grab(t) for t in tb}
    rows, cols = grid_layout(lens)
    pad, head, cap = 12, 46, 30
    tw, th = TILE
    im = Image.new("RGB", (pad + cols * (tw + pad), head + rows * (th + cap + pad)), BG)
    d = ImageDraw.Draw(im)
    title = f"double exposure · {a.mode}" + (" · linear light" if a.linear else "") + f" · A {A.path.name} · B {B.path.name}"
    d.text((pad, 12), title, font=text_fit(d, title, im.width - 2 * pad, 20), fill=MARK)
    cells, i = [], 0
    for t1 in ta:
        for t2 in tb:
            for w in ws:
                ga, gb = gains_for(a.mode, w)
                tile = Image.fromarray(to8(blend(fa[t1], fb[t2], a.mode, ga, gb, a.linear))).resize(TILE, Image.LANCZOS)
                x, y = pad + (i % cols) * (tw + pad), head + (i // cols) * (th + cap + pad)
                im.paste(tile, (x, y))
                text = f"{i + 1} · A {A.at(t1)} · B {B.at(t2)} · {a.mode} {w:.2f}"
                d.text((x, y + th + 5), text, font=text_fit(d, text, tw, 17), fill=INK)
                cells.append({"n": i + 1, "a_time": t1, "b_time": t2, "weight": w})
                i += 1
    im.save(out, quality=90)
    side = out.with_suffix(".json")
    side.write_text(json.dumps({
        "tool": "double_exposure.py sheet", "out": str(out), "mode": a.mode,
        "blend_space": f"linear light (power {GAMMA})" if a.linear else "encoded values",
        "a": A.describe(), "b": B.describe(), "rows": rows, "cols": cols, "tile": list(TILE), "cells": cells,
    }, indent=2, ensure_ascii=False) + "\n")
    print(f"✓ {out}  ({n} candidates, {rows} × {cols}, {a.mode}" + (", linear light" if a.linear else "") + ")")
    print(f"  json   {side}  (each numbered cell's times and weight)")
    return 0


# ---------- clip ----------
def ramp(total: int, n: int, ease: bool) -> list[float]:
    """B's weight on every frame: 0 until the dissolve, 1 after it, N frame steps centred in the clip between."""
    mid = (total - 1) / 2
    u = [min(1.0, max(0.0, (k - mid) / n + 0.5)) for k in range(total)]
    return [v * v * (3 - 2 * v) for v in u] if ease else u


def timecode(n: int, fps: float) -> str:
    base = int(round(fps))
    return f"00;00;{n // base:02d};{n % base:02d}"


def premiere_recipe(kind: str, mode: str, out: Path, preview: Path, n: int, fps: float, w: float, linear: bool,
                    ease: bool) -> str:
    """Worded from the reality doc only. A step it doesn't cover is marked 'not verified'."""
    baked = (f"Source: {REALITY}. "
             f"BAKED ROUTE (this file as it is): import {out.name} by ExtendScript app.project.importFiles(paths, true, "
             "targetBin, false) (import_folder is broken); place it over the span it replaces with "
             "add_to_timeline_batch; read the clip back (get_clip_properties, get_timeline_gaps, and the doc's in-point "
             "read-back); then export_frame with no format argument and check the still against "
             f"{preview.name}, by numbers and by eye (Rule 1). ")
    if kind == "dissolve":
        if mode != "mix":
            return baked + (f"NATIVE ROUTE: not verified. The doc has no way to build a {mode} dissolve in Premiere; "
                            "use the baked file.")
        return baked + (
            "NATIVE ROUTE (not this file's pixels): the two shots cut together on one track, then the doc's QE "
            "snippet: app.enableQE(); var tr = qe.project.getVideoTransitionByName(\"Cross Dissolve\"); "
            f"qe.project.getActiveSequence().getVideoTrackAt(t).getItemAt(k).addTransition(tr, true, \"{timecode(n, fps)}\") "
            "(true = clip START, false = END). add_transition and add_transition_to_clip land one cut off: don't use "
            f"them. Not verified: the doc shows only \"00;00;00;08\", so the duration string for {n} frames is a guess "
            "in the same shape. Read back seq.videoTracks[t].transitions[j].start/end: a transition shorter than asked "
            "means a clip had no media past the cut on that side (kolkata C076 got 5–6 of 10 frames); say so rather "
            "than re-adding it. Not verified: that Premiere's Cross Dissolve gives the same ramp or the same blend as "
            f"this file ({'smoothstep' if ease else 'linear'} ramp, {'linear light' if linear else 'encoded values'}). "
            "Check a mid-dissolve export_frame (no format) against the preview.")
    blend_mode = {
        "mix": "Normal = 18 (verified by render)",
        "screen": "Screen = 22 (inferred from alphabetical order in the doc, not verified by render)",
        "lighten": "not verified: Lighten has no number in the doc's table (Lighter Color = 12 is verified by render, "
                   "but that it matches this tool's lighten is not)",
    }[mode]
    return baked + (
        "NATIVE ROUTE (not this file's pixels): B on the track above A for the length of the hold. Blend mode by "
        f"ExtendScript clip.components[\"Opacity\"].properties[1].setValue(n, true): {blend_mode}. set_blend_mode is "
        f"broken (Illegal Parameter type). Not verified: setting B's Opacity to a fixed {w * 100:g} %. The doc records "
        "no working way to set a static opacity, only that Opacity keyframes did not render on a clip interpreted to "
        "another frame rate. Not verified: that Premiere's composite matches this file's blend "
        f"({'linear light' if linear else 'encoded values'}). Check with export_frame (no format) against the preview.")


def cmd_clip(a) -> int:
    if (a.hold is None) == (a.dissolve is None):
        die("give one of --hold W or --dissolve N" + (", not both" if a.hold is not None else ""))
    if a.hold is not None:
        check_weight(a.hold, "--hold")
    if not (a.dur > 0):
        die(f"--dur {a.dur:g} must be above 0")
    A, B = Source("A", a.a, a.a_zoom, a.a_shift), Source("B", a.b, a.b_zoom, a.b_shift)
    out = out_path(a, (".mov",), [A, B])
    if a.fps is not None and not (a.fps > 0):
        die(f"--fps {a.fps:g} must be above 0")
    fps = a.fps or A.fps or B.fps
    if not (fps > 0):
        die("two stills have no frame rate: give --fps")
    total = to_frames(a.dur, fps)
    if total < 1:
        die(f"--dur {a.dur:g} s is under one frame at {fps:g} fps")
    ins = {}
    for s, given, flag in ((A, a.a_in, "--a-in"), (B, a.b_in, "--b-in")):
        if given is not None and given < 0:
            die(f"{flag} can't be negative")
        if given is not None and s.t is not None and abs(given - s.t) > 1e-9:
            die(f"{s.tag}: {flag} {given:g} and @{s.t:g} disagree: give one")
        ins[s.tag] = 0.0 if s.image else (given if given is not None else (s.t or 0.0))
    if a.dissolve is not None:
        if a.dissolve < 1:
            die(f"--dissolve {a.dissolve} must be at least 1 frame")
        if a.dissolve > total:
            die(f"--dissolve {a.dissolve} frames is longer than the clip ({total} frames at {fps:g} fps)")
        weights = ramp(total, a.dissolve, a.ease)
        gains = [gains_at(a.mode, u) for u in weights]
        kind = "dissolve"
    else:
        if a.ease:
            print("! --ease only shapes a dissolve; ignored on a hold")
        weights = [a.hold] * total
        gains = [gains_for(a.mode, a.hold)] * total
        kind = "hold"
    for s in (A, B):
        s.check_time(ins[s.tag], ins[s.tag] + a.dur)

    def index(s: Source, k: int) -> int:
        return s.frame_no(ins[s.tag] + k / fps)

    readers = {s.tag: None if s.image else Frames(s.path, index(s, 0), s.fps, (s.w, s.h)) for s in (A, B)}
    fixed = {s.tag: s.fit(s.still) if s.image else None for s in (A, B)}
    vf = ("scale=out_color_matrix=bt709:out_range=tv,format=yuv422p10le,"
          "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}",
                            "-r", fps_arg(fps), "-i", "-", "-an", "-vf", vf, "-c:v", "prores_ks", "-profile:v", "3",
                            "-pix_fmt", "yuv422p10le", "-vendor", "apl0", *BT709, "-color_range", "tv",
                            "-movflags", "+write_colr", str(out)], stdin=subprocess.PIPE)
    cache: dict[str, tuple[int, np.ndarray]] = {}

    def frame(s: Source, k: int) -> np.ndarray:
        if s.image:
            return fixed[s.tag]
        j = index(s, k)
        if s.tag not in cache or cache[s.tag][0] != j:
            raw = readers[s.tag].get(j)
            if raw is None:
                enc.kill()
                fail(f"{s.tag}: no frame at {ins[s.tag]:g} s in {s.path.name}")
            cache[s.tag] = (j, s.fit(raw))
        return cache[s.tag][1]

    try:
        for k in range(total):
            ga, gb = gains[k]
            x = blend(frame(A, k), frame(B, k), a.mode, ga, gb, a.linear)
            enc.stdin.write((x * 65535.0 + 0.5).astype("<u2").tobytes())
    except BrokenPipeError:
        pass
    finally:
        short = {t: (r.short if r else 0) for t, r in readers.items()}
        for r in readers.values():
            if r:
                r.close()
    enc.stdin.close()
    enc.wait()
    if enc.returncode:
        fail("the ProRes encoder failed")
    preview = out.with_name(out.stem + "_preview.mp4")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-an", *PICTURE, "-crf", "18",
                        "-movflags", "+faststart", str(preview)])
    if r.returncode:
        fail("the preview encoder failed")
    notes = ["8 bits a channel are read from each source; the blend is floating point and the ProRes is written from 16 bits"]
    for s in (A, B):
        if not s.image and abs(s.fps - fps) > 1e-3:
            notes.append(f"{s.tag} is {s.fps:g} fps on a {fps:g} fps clip: frames repeat or drop, none are blended")
            print(f"! {notes[-1]}")
        if short[s.tag]:
            notes.append(f"{s.tag} ran out: its last frame is held")
            print(f"! {notes[-1]}")
    mixed = [k for k, u in enumerate(weights) if 0.0 < u < 1.0]
    move = ({"frames": a.dissolve, "ease": "smoothstep" if a.ease else "linear",
             "a_alone_until_frame": (mixed[0] - 1) if mixed else None, "b_alone_from_frame": (mixed[-1] + 1) if mixed else None,
             "mixed_frames": len(mixed), "mid_frame": (total - 1) / 2, "b_weight_per_frame": [round(u, 4) for u in weights]}
            if kind == "dissolve" else {"weight": a.hold, "gain_a": gains[0][0], "gain_b": gains[0][1]})
    sides = {}
    for s in (A, B):
        d = s.describe()
        if not s.image:
            d.update({"in": ins[s.tag], "first_frame": index(s, 0), "last_frame": index(s, total - 1)})
        sides[s.tag.lower()] = d
    side = out.with_suffix(".json")
    side.write_text(json.dumps({
        "tool": "double_exposure.py clip", "out": str(out), "preview": str(preview), "size": [W, H],
        "fps": round(fps, 4), "frames": total, "dur": round(total / fps, 4),
        "codec": "ProRes 422 HQ (prores_ks profile 3, yuv422p10le), BT.709 tags, TV range, no audio",
        "kind": kind, "mode": a.mode, "blend_space": f"linear light (power {GAMMA})" if a.linear else "encoded values",
        kind: move, **sides, "notes": notes,
        "premiere_recipe": premiere_recipe(kind, a.mode, out, preview, a.dissolve or 0, fps, a.hold or 0.0, a.linear, a.ease),
    }, indent=2, ensure_ascii=False) + "\n")
    what = (f"dissolve {a.dissolve} frames{' eased' if a.ease else ''}, mixed on {len(mixed)}" if kind == "dissolve"
            else f"hold {a.mode} {a.hold:.2f}")
    print(f"✓ {out}  ({total} frames at {fps:g} fps, {total / fps:.2f} s, ProRes 422 HQ; {what}"
          + (", linear light" if a.linear else "") + ")")
    print(f"  preview  {preview}")
    print(f"  json     {side}  (settings and the Premiere recipe)")
    return 0


# ---------- main ----------
def add_common(p: argparse.ArgumentParser, weight: bool) -> None:
    p.add_argument("--a", required=True, metavar="SRC", help="the first picture: a video or an image, `path` or `path@seconds`")
    p.add_argument("--b", required=True, metavar="SRC", help="the second picture, written the same way")
    p.add_argument("-o", "--out", type=Path, required=True)
    p.add_argument("--mode", choices=MODES, default="mix", help="mix (default), screen or lighten")
    if weight:
        p.add_argument("--weight", type=float, default=0.5, help="0–1, default 0.5: B's share in mix; B's strength in screen and lighten")
    p.add_argument("--linear", action="store_true", help="blend in linear light (default: on the encoded values)")
    for tag in ("a", "b"):
        p.add_argument(f"--{tag}-zoom", type=float, default=1.0, metavar="Z", help=f"enlarge {tag.upper()} past the fill, 1.0 or more")
        p.add_argument(f"--{tag}-shift", type=pair, default=(0.0, 0.0), metavar="X,Y",
                       help=f"move {tag.upper()} in output px, +X right, +Y down (negative: --{tag}-shift=-60,0)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("still", help="one blended frame, a cover sheet and a JSON sidecar")
    add_common(p, weight=True)
    p.add_argument("--levels", action=argparse.BooleanOptionalAction, default=True,
                   help="stretch the blend back to the sources' own black and white points (2nd and 98th percentile "
                        "of luma). On by default since v0.21.1: the director's standard for covers. --no-levels gives "
                        "the plain mix, which is what a dissolve in Premiere shows")
    p.set_defaults(run=cmd_still)
    p = sub.add_parser("sheet", help="a labelled grid of candidates")
    add_common(p, weight=True)
    p.add_argument("--a-times", type=number_list, metavar="t1,t2,…", help="A's candidate times, seconds")
    p.add_argument("--b-times", type=number_list, metavar="t1,t2,…", help="B's candidate times, seconds")
    p.add_argument("--weights", type=number_list, metavar="w1,w2,…",
                   help="candidate weights (default 0.35,0.5,0.65 when A and B have one time each, else --weight)")
    p.set_defaults(run=cmd_sheet)
    p = sub.add_parser("clip", help="a held double exposure or a long dissolve, as ProRes")
    add_common(p, weight=False)
    p.add_argument("--a-in", type=float, metavar="S", help="where A starts, seconds (default its @seconds, else 0)")
    p.add_argument("--b-in", type=float, metavar="S", help="where B starts, seconds")
    p.add_argument("--dur", type=float, required=True, metavar="S", help="length of the clip, seconds")
    p.add_argument("--fps", type=float, metavar="F", help="the clip's frame rate: the sequence's (default A's own)")
    p.add_argument("--hold", type=float, metavar="W", help="both pictures for the whole clip, B at weight W (0–1)")
    p.add_argument("--dissolve", type=int, metavar="N", help="A, then B takes over across N frames centred in the clip")
    p.add_argument("--ease", action="store_true", help="smoothstep dissolve (default linear)")
    p.set_defaults(run=cmd_clip)
    a = ap.parse_args()
    return a.run(a)


if __name__ == "__main__":
    sys.exit(main())
