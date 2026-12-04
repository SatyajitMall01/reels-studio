#!/usr/bin/env python3
"""Render small graphic blocks as 1080x1920 transparent overlays for V5: chapter bar, font-swap card, inset, strap, lower third, callout, count-up stat.

Each run writes three files to -o: <name>.mov (ProRes 4444 with alpha, at the reel's fps), <name>.png (the
settled state) and <name>.json (the spec, the drawn box in pixels, in/out times, fps, and an "items" list that
scripts/caption_lint.py reads as it is). Frames are drawn with PIL and piped to ffmpeg: local, free, and the same
frames every run. Nothing here needs HyperFrames or Premiere.

Why: these four were picked by the director as brief options (BACKLOG B3, B6, B7, B8). Every block is an option a
brief picks, never a default. They are plain on purpose: small type, flat plates, no glow, no shadow unless asked,
moves of 0.15-0.3 s that ease out and never bounce. A block FAILS (exit 2, nothing written) when any drawn pixel
leaves the Instagram safe zone: clear of the top 220 px, bottom 320 px and right 120 px (CLAUDE.md §3).

Usage (every block also takes -o, --name, --fps, --in, --out, --fade, --move fade|rise|wipe|none, --color, --shadow):
  chapter-bar   B3, for reels over about 40 s. Spans 0 to the runtime (--in/--out are ignored).
      ./.venv/bin/python scripts/graphic_blocks.py chapter-bar --sections "0:Intro,12.5:Setup,31:Result" --runtime 45 \\
          --style bar|pill|dots [--labels] [--x 120] [--y 236] [--width 840] --fps 25 -o projects/<reel>/renders/graphics
      --edl analysis/edl_v<N>.json gives the runtime and fps in place of the two flags (either EDL layout: fps +
      shots, or seq_fps + rows), and the sections too if it carries them (a "section" on its shots, or a top-level
      "sections": [[t, label], ...]); --sections wins. bar fills with time, one segment per section; pill reads
      "2 / 5"; dots light the current section. --labels (bar only) shows the current section's name.
  font-swap     B6: one word of a card line in a second typeface, same size and colour. Not on a text-card reel.
      ... font-swap --text "the *silent* hour" --font "DIN Alternate Bold" --swap-font "Georgia Italic" --size 84 --y 900 \\
          --in 4 --out 7 --fps 25 -o ...          ("\\n" breaks the line; mark exactly ONE word)
      Both faces are stamped from one pen position on the baseline, so they share it by construction. The run then
      measures it: the bottom edge of flat capitals ("HE") in each face, to a quarter pixel, reported in the sidecar
      ("baseline") with a warning above 0.5 px. --swap-dy nudges a face whose own baseline is off. An italic's
      lowercase dips below the baseline by design (Georgia Italic: 0.75 px at 84 px), so its bottom pixel row can
      read 1 px lower than the upright's; the sidecar gives that too. --swap-scale x sizes the swapped word to the
      same x-height (cap height for an all-caps word); the default 1.0 keeps the point size, as the brief option says.
  inset         B7a: a bordered, rounded window holding a screenshot or a screen recording, with up to 3 small labels.
      ... inset --media shot.png|rec.mp4 [--media-in 2.0] [--window x,y,w,h] [--fit cover|contain] [--radius 24] \\
          [--border 3] [--label "Step one@200,330"] ... --in 6 --out 10 --fps 25 -o ...
  strap         B7b: one headline line on a solid plate.   ... strap --text "A plain headline" [--y 280] [--x 120]
  lower-third   B7c: ONE URL or handle for 2-3 s.           ... lower-third --text "@yourhandle" --in 20 --out 22.5
  callout       B7d: 1-3 rounded highlight boxes, each appearing at its own time, with an optional dim outside them.
      ... callout --boxes "250,520,300,90@0;250,760,420,120@1.2" [--dim 0.45] [--region x,y,w,h | --media shot.png --window x,y,w,h]
      Box times are seconds after --in. With --media the screenshot is drawn in an inset window under the boxes and
      the dim stays inside it; with --region it stays inside that rectangle; with neither it covers the whole frame.
  count-up      B8: a stat that counts from --from to --to and settles (ease-out), with an optional one-line label.
      ... count-up --from 0 --to 12480 --source "analysis/summary.md, clips ingested" [--prefix "$"] [--suffix " km"] \\
          [--label "frames checked"] [--count-dur 1.2] [--grouping western|indian|none] [--show-source] --in 8 --out 12
      --source is REQUIRED and the run refuses without it: sourced numbers and real project data only. It is written
      to the sidecar and not drawn, unless --show-source. Every digit sits in a cell as wide as the widest digit and
      the number is anchored at its right edge, so nothing shifts as digits change, with any font. It grows leftwards
      one cell when it gains a digit, and a --prefix steps left with it.
  --spec file.json sets any of the flags from a JSON object (same names; "block" picks the block). A sidecar works.

Fonts: a name as Font Book shows it ("Helvetica Neue Medium", "Baskerville Italic") or a file ("path.ttc#2"), found in
the Mac's font folders the way render_type_cards.py does. Defaults: DIN Condensed Bold for headlines and numbers (the
director's type style on this Mac), DIN Alternate Bold for small type. A missing font or glyph is an error, never a swap.

Limits:
  - Latin, Devanagari and Bengali type. A Devanagari or Bengali line is shaped with raqm (v0.23; Pillow has it once
    FriBiDi is installed: `brew install fribidi`), needs --font to name a face that has the script, and takes no
    letter-spacing. Without raqm the script refuses such a line. Right-to-left and the other Indic scripts are
    still refused (untested; use HyperFrames). Latin lines keep the plain layout: no GPOS kerning or ligatures.
  - The whole-frame callout dim is a scrim, not content: it is drawn but left out of the box and the safe-zone check.
  - --move rise comes up 14 px, so leave that much room above the bottom safe line. Moves step in whole pixels.
  - An inset video is read at the reel's fps from --media-in and holds its last frame if it runs out. No audio.
  - Alpha is straight (not premultiplied). ffprobe shows yuva444p12le: ffmpeg decodes every ProRes 4444 as 12-bit.
  - A chapter bar for a 45 s reel is about 1,100 frames: a minute or two, and a file of tens of MB.
  - Over bright or busy footage plain type can sink: --shadow 0.5 adds a soft drop shadow (not a glow). Off by default.
  - Drawn to a frame at t = (n + 0.5) / fps. Variable-font instances (SF, New York) are not selectable; they are
    also licensed for Apple UI only, so the defaults avoid them.

Exit 0 written, 2 refused (safe zone, no source, bad spec, missing font or glyph), 1 ffmpeg failed.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps, features

W, H = 1080, 1920
SAFE = {"top": 220, "bottom": H - 320, "left": 0, "right": W - 120}     # Instagram UI bands (CLAUDE.md §3, V5)
SS = 4                      # shapes and type are drawn at 4x and averaged down: smooth corners, quarter-pixel fills
FONT_DIRS = [Path("/System/Library/Fonts"), Path("/System/Library/Fonts/Supplemental"),
             Path("/Library/Fonts"), Path.home() / "Library/Fonts"]
HEAD_FONT, SMALL_FONT, SWAP_FONT = "DIN Condensed Bold", "DIN Alternate Bold", "Georgia Italic"
CREAM, PLATE = "#F5E6C8", "#101010"
RISE = 14                   # px, --move rise
STILLS = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".bmp"}
NOTDEF = "￿"
ALIAS = {"in": "t_in", "out": "t_out", "from": "v_from", "to": "v_to"}   # spec keys that can't be Python names


def die(msg: str) -> None:
    print(f"✗ {msg}", file=sys.stderr)
    sys.exit(2)


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = str(h).lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        die(f"colour '{h}': use #RRGGBB")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def quad(v, what: str) -> tuple[int, int, int, int]:
    try:
        x, y, w, h = (int(round(float(n))) for n in (v.split(",") if isinstance(v, str) else v))
    except (ValueError, TypeError):
        die(f"{what}: expected x,y,w,h in pixels, got '{v}'")
    if w <= 0 or h <= 0:
        die(f"{what}: width and height must be positive")
    return x, y, w, h


def union(a, b):
    if a is None or b is None:
        return a or b
    return min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])


def ease(p: float) -> float:
    """Ease-out cubic on 0..1: quick off the mark, settles without overshoot."""
    p = min(1.0, max(0.0, p))
    return 1 - (1 - p) ** 3


def fps_arg(fps: float) -> str:
    for exact, rational in ((29.97, "30000/1001"), (23.976, "24000/1001"), (59.94, "60000/1001")):
        if abs(fps - exact) < 0.01:
            return rational
    return f"{fps:g}"


# ---------- fonts and masks ----------

def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


@lru_cache(maxsize=None)
def find_font(name: str) -> tuple[str, int]:
    """A font file ('path' or 'path#face') or a face name ('Helvetica Neue Medium'): returns (file, face index)."""
    path, _, idx = name.partition("#")
    if Path(path).is_file():
        return path, int(idx or 0)
    key, seen, family = norm(name), [], None
    files = [f for d in FONT_DIRS if d.is_dir() for f in sorted(d.glob("*.[ot]t[fc]"))
             if key.startswith(norm(f.stem)) or norm(f.stem).startswith(key)]
    for f in sorted(files, key=lambda f: -len(norm(f.stem))):
        for i in range(64 if f.suffix.lower() in (".ttc", ".otc") else 1):
            try:
                fam, style = ImageFont.truetype(str(f), 20, index=i).getname()
            except OSError:
                break
            seen.append(f"{fam} {style}")
            if norm(fam + style) == key or (norm(fam) == key and norm(style) in ("regular", "roman", "book")):
                return str(f), i
            if norm(fam) == key and family is None:
                family = (str(f), i)
    if family:
        return family
    die(f"no font '{name}' on this Mac" + (f". Near it: {', '.join(seen[:14])}" if seen else ""))


@lru_cache(maxsize=None)
def face(font: str, px: float, shaped: bool = False) -> ImageFont.FreeTypeFont:
    path, idx = find_font(font)
    layout = ImageFont.Layout.RAQM if shaped else ImageFont.Layout.BASIC
    return ImageFont.truetype(path, max(1, round(px * SS)), index=idx, layout_engine=layout)


def needs_shaping(s: str) -> bool:
    """Devanagari or Bengali in the line: conjuncts, reph and vowel signs are only right when the line is shaped."""
    return any(0x0900 <= ord(c) <= 0x09FF for c in s)


@lru_cache(maxsize=None)
def _mask(font: str, px: float, s: str, tracking: float = 0.0, shaped: bool = False):
    f = face(font, px, shaped)
    parts, x = [], 0.0
    for c in (s if tracking and not shaped else [s]):     # a shaped line is one run: letter-spacing would break it
        parts.append((x, c))
        x += f.getlength(c) + tracking * SS
    adv = x - tracking * SS
    boxes = [(px0, f.getbbox(c, anchor="ls")) for px0, c in parts] or [(0, (0, 0, 0, 0))]
    l, r = min(p + b[0] for p, b in boxes), max(p + b[2] for p, b in boxes)
    t, b = min(b[1] for _, b in boxes), max(b[3] for _, b in boxes)
    x0, y0, x1, y1 = math.floor(l / SS) - 1, math.floor(t / SS) - 1, math.ceil(r / SS) + 1, math.ceil(b / SS) + 1
    im = Image.new("L", ((x1 - x0) * SS, (y1 - y0) * SS), 0)
    d = ImageDraw.Draw(im)
    for px0, c in parts:
        d.text((px0 - x0 * SS, -y0 * SS), c, font=f, fill=255, anchor="ls")
    return im.reduce(SS), x0, y0, adv / SS


def text_mask(font: str, px: float, s: str, tracking: float = 0.0):
    """A string as a 1x mask: (mask, dx, dy, advance). The mask's top-left goes at pen + (dx, dy), where the pen is the
    start of the line ON THE BASELINE, so two faces stamped from one pen height share a baseline."""
    if any(0x0590 <= ord(c) <= 0x08FF or 0x0A00 <= ord(c) <= 0x0DFF for c in s):
        die(f"'{s}': right-to-left scripts, and Indic scripts other than Devanagari and Bengali, aren't tested here. "
            "Use HyperFrames for this line.")
    shaped = needs_shaping(s)
    if shaped and not features.check("raqm"):
        die(f"'{s}': Devanagari and Bengali need text shaping, and this Pillow has none (raqm is off). "
            "Install FriBiDi (`brew install fribidi`), or use HyperFrames for this line.")
    blank = _mask(font, 24, NOTDEF)[0]
    for c in sorted(set(s)):                                # one letter at a time, unshaped: is it in the font at all
        if unicodedata.category(c) == "Cf":                 # joiners (ZWJ, ZWNJ) have no glyph of their own
            continue
        m = _mask(font, 24, c)[0]
        if not c.isspace() and m.size == blank.size and m.tobytes() == blank.tobytes():
            die(f"font '{font}' has no glyph for '{c}' (U+{ord(c):04X}) in '{s}'"
                + (". Name a face that has the script with the block's font flag "
                   "(assets/fonts/TiroBangla-Regular.ttf, Kohinoor Bangla, Kohinoor Devanagari)" if shaped else ""))
    return _mask(font, px, s, tracking, shaped)


def solid(mask: Image.Image):
    """The box of pixels at least half covered: where a letter's edge really is, not its faintest antialiasing."""
    return mask.point(lambda v: 255 if v >= 128 else 0).getbbox()


@lru_cache(maxsize=None)
def glyph_h(font: str, px: float, ref: str = "H") -> int:
    """Height above the baseline of a reference letter: 'H' the capital height, 'x' the x-height."""
    m, _, dy, _ = text_mask(font, px, ref)
    return -(dy + solid(m)[1])


def foot(font: str, px: float, ref: str = "HE") -> float:
    """How far below the pen's baseline the bottom edge of `ref` sits, to a quarter pixel (measured at 4x).
    Flat capitals stand on the baseline, so "HE" reads 0 in a face whose baseline is where the pen puts it."""
    f = face(font, px)
    l, t, r, b = f.getbbox(ref, anchor="ls")
    im = Image.new("L", (r - l + 8, b - t + 8), 0)
    ImageDraw.Draw(im).text((4 - l, 4 - t), ref, font=f, fill=255, anchor="ls")
    return (solid(im)[3] - (4 - t)) / SS


@lru_cache(maxsize=None)
def rrect(w: int, h: int, r: float, ring: float = 0) -> Image.Image:
    """A w x h rounded rectangle as a 1x mask; ring > 0 keeps only an outline that wide."""
    im = Image.new("L", (w * SS, h * SS), 0)
    d = ImageDraw.Draw(im)
    r = min(r, w / 2, h / 2)
    d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), r * SS, fill=255)
    if ring and w > 2 * ring and h > 2 * ring:
        d.rounded_rectangle((ring * SS, ring * SS, (w - ring) * SS - 1, (h - ring) * SS - 1), max(0, r - ring) * SS, fill=0)
    return im.reduce(SS)


def cells(font: str, px: float, s: str) -> list[float]:
    """The advance of each character of a number, every digit given the widest digit's cell."""
    f = face(font, px)
    digit = math.ceil(max(f.getlength(d) for d in "0123456789") / SS)
    return [digit if c.isdigit() else f.getlength(c) / SS for c in s]


# ---------- the frame ----------

class Frame:
    """One transparent 1080x1920 frame, and the box of everything stamped on it (taken before clipping to the frame)."""

    def __init__(self) -> None:
        self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.under = None       # a whole-frame scrim (callout dim): drawn below the block, not counted in the box
        self.box = None
        self.texts: list[tuple[str, tuple]] = []

    @staticmethod
    def _lay(target: Image.Image, tile: Image.Image, x: int, y: int) -> None:
        sx, sy, ex, ey = max(0, -x), max(0, -y), min(tile.width, W - x), min(tile.height, H - y)
        if ex > sx and ey > sy:
            target.alpha_composite(tile.crop((sx, sy, ex, ey)), (x + sx, y + sy))

    def stamp(self, mask: Image.Image, x: int, y: int, rgb, op: float = 1.0, count: bool = True):
        """Lay a mask down in one flat colour (masks, never antialiased drawing on RGBA: no dark fringes). Returns its box."""
        bb = mask.getbbox()
        if bb is None or op <= 0:
            return None
        tile = Image.new("RGBA", mask.size, tuple(rgb) + (255,))
        tile.putalpha(mask if op >= 1 else mask.point(lambda v: int(v * op + 0.5)))
        box = (x + bb[0], y + bb[1], x + bb[2], y + bb[3])
        if count:
            self.box = union(self.box, box)
            self._lay(self.im, tile, x, y)
        else:
            self.under = self.under or Image.new("RGBA", (W, H), (0, 0, 0, 0))
            self._lay(self.under, tile, x, y)
        return box

    def picture(self, pic: Image.Image, x: int, y: int, mask: Image.Image) -> None:
        tile = pic.convert("RGBA")
        tile.putalpha(mask)
        self.box = union(self.box, (x, y, x + pic.width, y + pic.height))
        self._lay(self.im, tile, x, y)

    def number(self, font: str, px: float, s: str, right: float, base: int, rgb, op: float = 1.0) -> float:
        """Stamp a number leftwards from its right edge, one character per cell. Returns the left edge."""
        x = right
        for c, w in zip(reversed(s), reversed(cells(font, px, s))):
            x -= w
            m, dx, dy, adv = text_mask(font, px, c)
            self.stamp(m, round(x + (w - adv) / 2) + dx, base + dy, rgb, op)
        return x

    def line(self, s: str, font: str, px: float, x: int, y: int, rgb, plate_op: float = 0.0, plate: str = PLATE,
             padx: int = 0, pady: int = 0, radius: float = 0, tracking: float = 0.0, op: float = 1.0, centre: bool = False):
        """One line of type, on a rounded plate when plate_op > 0. x is the left edge (the centre with centre=True), y the
        top of the plate, or of the capital height without one. Capitals are centred in the plate; descenders hang."""
        m, dx, dy, adv = text_mask(font, px, s, tracking)
        cap = glyph_h(font, px)
        if plate_op > 0:
            pady = max(pady, dy + (m.getbbox() or (0, 0, 0, 0))[3] + 4)       # room for descenders
        w, h = math.ceil(adv) + 2 * padx, cap + 2 * pady
        left = x - w // 2 if centre else x
        if plate_op > 0:
            self.stamp(rrect(w, h, radius), left, y, hex_rgb(plate), plate_op * op)
        box = self.stamp(m, left + padx + dx, y + pady + cap + dy, rgb, op)
        return (left, y, left + w, y + h) if plate_op > 0 else box

    def finish(self, op: float = 1.0, dy: int = 0, wipe: float = 1.0, shadow: float = 0.0):
        """The finished RGBA frame and its box, after the group fade, rise, wipe and optional drop shadow."""
        im, box = self.im, self.box
        if shadow > 0 and box:
            soft = im.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * shadow))
            black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            black.putalpha(soft)
            under = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            under.alpha_composite(black.crop((0, 0, W, H - 3)), (0, 3))
            under.alpha_composite(im)
            im, box = under, union(box, under.getchannel("A").getbbox())
        if self.under is not None:
            base = self.under.copy()
            base.alpha_composite(im)
            im = base
        if wipe < 1 and box:
            cut = round(box[0] + (box[2] - box[0]) * wipe)
            im = im.copy()
            im.paste((0, 0, 0, 0), (max(0, cut), 0, W, H))
            box = (box[0], box[1], cut, box[3]) if cut > box[0] else None
        if dy:
            moved = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            moved.paste(im, (0, dy))
            im, box = moved, box and (box[0], box[1] + dy, box[2], box[3] + dy)
        if op < 1:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * op + 0.5)))
            box = box if op > 0 else None
        return im, box


# ---------- blocks ----------

class Block:
    kind = "card"           # caption_lint kind of its text
    default_dur = 3.0

    def __init__(self, a: argparse.Namespace) -> None:
        self.a = a
        a.t_in = float(a.t_in or 0)
        a.t_out = float(a.t_out) if a.t_out is not None else a.t_in + self.default_dur
        self.dur = a.t_out - a.t_in
        if self.dur <= 0:
            die("--out must be later than --in")
        self.rgb = hex_rgb(a.color)
        self.still_t = self.dur / 2
        self.notes: dict = {}

    def state(self, t: float):
        """What the block shows at t seconds after its in point, as a hashable value: equal states reuse a frame."""
        return 0

    def still_state(self):
        return self.state(self.still_t)

    def paint(self, fr: Frame, state) -> None:
        raise NotImplementedError

    def env(self, t: float) -> tuple[float, int, float]:
        """(opacity, rise px, wipe 0..1) of the whole block at t: the in and out moves."""
        a = self.a
        if a.move == "none" or a.fade <= 0:
            return 1.0, 0, 1.0
        i, o = ease(t / a.fade), ease((self.dur - t) / a.fade)
        if a.move == "rise":
            return round(i * o, 3), round((1 - i) * RISE), 1.0
        if a.move == "wipe":
            return round(o, 3), 0, round(i, 3)
        return round(i * o, 3), 0, 1.0

    def frame(self, state, env=(1.0, 0, 1.0)):
        fr = Frame()
        self.paint(fr, state)
        return (*fr.finish(*env, shadow=self.a.shadow), fr.texts)

    def items(self, texts, box) -> list[dict]:
        return [{"text": s, "start": self.a.t_in, "end": self.a.t_out, "box": b or box} for s, b in texts]


class ChapterBar(Block):
    """A thin progress bar, an "n / N" pill or dots that follow the reel's sections."""
    kind = "title"
    GAP, MIX, REST = 6, 0.2, 0.32       # px between segments, s to change section, opacity of what isn't current

    def __init__(self, a: argparse.Namespace) -> None:
        try:
            edl = json.loads(Path(a.edl).read_text()) if a.edl else {}
        except (OSError, ValueError) as e:
            die(f"--edl: {e}")
        shots = edl.get("shots") or edl.get("rows") or [{}]
        a.runtime = a.runtime or edl.get("runtime") or shots[-1].get("end") or shots[-1].get("t1")
        a.fps = a.fps or edl.get("fps") or edl.get("seq_fps")
        if not a.runtime:
            die("chapter-bar needs --runtime, or an --edl that has a runtime")
        rows = self.rows(a, edl)
        if len(rows) < 2 or rows[0][0] != 0 or any(b[0] <= c[0] for c, b in zip(rows, rows[1:])) or rows[-1][0] >= a.runtime:
            die(f"chapter-bar: sections must start at 0, rise, end before the runtime, and be at least two; got {rows}")
        if a.runtime < 40:
            print(f"! chapter bars are for reels over about 40 s; this one is {a.runtime:g} s", file=sys.stderr)
        a.t_in, a.t_out = 0.0, float(a.runtime)
        super().__init__(a)
        self.sec = [(t, lab, rows[i + 1][0] if i + 1 < len(rows) else self.dur) for i, (t, lab) in enumerate(rows)]
        n = len(self.sec)
        if a.style == "bar":
            usable, x, self.segs = a.width - self.GAP * (n - 1), 0.0, []
            track = Image.new("L", (a.width * SS, a.thick * SS), 0)
            d = ImageDraw.Draw(track)
            for t0, _, t1 in self.sec:
                w = usable * (t1 - t0) / self.dur
                x0 = round(x * SS)
                d.rounded_rectangle((x0, 0, max(x0, round((x + w) * SS) - 1), a.thick * SS - 1), a.thick * SS / 2, fill=255)
                self.segs.append((x, w))
                x += w + self.GAP
            self.track4, self.track, self.wide = track, track.reduce(SS), a.width
        elif a.style == "pill":
            self.tail = f" / {n}"
            self.num_w = math.ceil(sum(cells(a.font, a.size, f"{n}{self.tail}")))
            self.wide = self.num_w + 44
        else:
            self.dot = a.thick + 4
            self.wide = n * self.dot + (n - 1) * 12
        self.left = a.x if a.x is not None else (W - self.wide) // 2

    @staticmethod
    def rows(a: argparse.Namespace, edl: dict) -> list[tuple[float, str]]:
        try:
            if isinstance(a.sections, str):
                return [(float(t), lab.strip()) for t, _, lab in (p.partition(":") for p in a.sections.split(",") if p.strip())]
            src = a.sections or edl.get("sections")
            if src:
                return [(float(s["t"]), str(s.get("label", ""))) if isinstance(s, dict) else (float(s[0]), str(s[1])) for s in src]
        except (ValueError, KeyError, IndexError, TypeError):
            die('chapter-bar: sections look like "0:Intro,12.5:Setup,31:Result"')
        rows: list[tuple[float, str]] = []
        for r in edl.get("shots") or edl.get("rows") or []:
            if r.get("section") and (not rows or rows[-1][1] != str(r["section"])):
                rows.append((float(r.get("start", r.get("t0", 0))), str(r["section"])))
        if not rows:
            die("chapter-bar needs --sections: this EDL has no \"sections\" list and its shots carry no \"section\"")
        return rows

    def state(self, t: float):
        i = max(j for j, s in enumerate(self.sec) if t >= s[0] or j == 0)
        t0, _, t1 = self.sec[i]
        mix = 1.0 if i == 0 else round(ease((t - t0) / self.MIX), 2)
        if self.a.style != "bar":
            return i, mix
        x, w = self.segs[i]
        return i, mix if self.a.labels else 1.0, round((x + w * (t - t0) / (t1 - t0)) * SS)

    def label(self, fr: Frame, j: int, op: float = 1.0):
        a = self.a
        return fr.line(self.sec[j][1], a.font, a.size, self.left, a.y + a.thick + 16, self.rgb, tracking=1.0, op=0.92 * op)

    def paint(self, fr: Frame, st) -> None:
        a, i, mix, n = self.a, st[0], st[1], len(self.sec)
        if a.style == "bar":
            fr.stamp(self.track, self.left, a.y, self.rgb, 0.28)
            played = Image.new("L", self.track4.size, 0)
            played.paste(255, (0, 0, st[2], played.height))
            fr.stamp(ImageChops.multiply(self.track4, played).reduce(SS), self.left, a.y, self.rgb)
            for j, op in ((i - 1, 1 - mix), (i, mix)):
                if a.labels and j >= 0 and op > 0 and self.sec[j][1]:
                    self.label(fr, j, op)
        elif a.style == "pill":
            cap = glyph_h(a.font, a.size)
            fr.stamp(rrect(self.wide, cap + 24, (cap + 24) / 2), self.left, a.y, hex_rgb(PLATE), 0.6)
            right = fr.number(a.font, a.size, self.tail, self.left + 22 + self.num_w, a.y + 12 + cap, self.rgb)
            for j, op in ((i, 1 - mix), (i + 1, mix)):
                if j >= 1 and op > 0:
                    fr.number(a.font, a.size, str(j), right, a.y + 12 + cap, self.rgb, op)
        else:
            for j in range(n):
                lit = mix if j == i else 1 - mix if j == i - 1 else 0.0
                fr.stamp(rrect(self.dot, self.dot, self.dot / 2), self.left + j * (self.dot + 12), a.y, self.rgb,
                         self.REST + (1 - self.REST) * lit)

    def items(self, texts, box) -> list[dict]:
        if self.a.style != "bar" or not self.a.labels:
            return []
        return [{"text": lab, "start": t0, "end": t1, "box": self.label(Frame(), j)}
                for j, (t0, lab, t1) in enumerate(self.sec) if lab]


class FontSwap(Block):
    """A card line with ONE word in a second typeface, same size and colour, on one baseline."""

    def __init__(self, a: argparse.Namespace) -> None:
        super().__init__(a)
        raw = (a.text or "").replace("\\n", "\n")
        marked = re.findall(r"\*([^*\n]+)\*", raw)
        if len(marked) != 1 or len(marked[0].split()) != 1:
            die('font-swap: --text needs exactly ONE word marked, like "the *quiet* part"')
        ref = "x" if any(c.islower() for c in marked[0]) else "H"
        ratio = glyph_h(a.swap_font, a.size, ref) / glyph_h(a.font, a.size, ref)
        self.swap_px = a.size / ratio if str(a.swap_scale) == "x" else a.size * float(a.swap_scale)
        self.lines = [[(p, i % 2 == 1) for i, p in enumerate(re.split(r"\*([^*]+)\*", ln)) if p] for ln in raw.split("\n")]
        self.plain = raw.replace("*", "")
        feet = [foot(a.font, a.size), foot(a.swap_font, self.swap_px) + a.swap_dy]      # flat capitals, per face
        diff = round(feet[1] - feet[0], 2)
        self.notes["baseline"] = {
            "how": "both faces are stamped from one pen row on the baseline; measured at 4x as the bottom edge of the "
                   "flat capitals 'HE' in each face, in px below that row",
            "base_face_px_below_pen": feet[0], "swap_face_px_below_pen": feet[1], "difference_px": diff, "swap_dy": a.swap_dy,
            "lowercase_n_px_below_pen": {"base_face": foot(a.font, a.size, "n"),
                                         "swap_face": foot(a.swap_font, self.swap_px, "n") + a.swap_dy,
                                         "note": "a face's own overshoot below the baseline, by design; not corrected"}}
        self.notes["swap"] = {"word": marked[0], "size_px": round(self.swap_px, 2),
                              f"{'x' if ref == 'x' else 'cap'}_height_vs_base_at_same_size": round(ratio, 3)}
        if abs(diff) > 0.5:
            print(f"! baselines differ by {diff:+g} px: nudge with --swap-dy {-round(diff)}", file=sys.stderr)

    def paint(self, fr: Frame, _) -> None:
        a = self.a
        cap, pitch = glyph_h(a.font, a.size), round(a.size * 1.18)
        box = None
        for j, segs in enumerate(self.lines):
            sized = [(s, a.swap_font if sw else a.font, self.swap_px if sw else a.size, a.swap_dy if sw else 0) for s, sw in segs]
            width = sum(text_mask(f, px, s)[3] for s, f, px, _ in sized)
            x = float(a.x) if a.x is not None else (W - width) / 2
            base = round(a.y + cap / 2 + (j - (len(self.lines) - 1) / 2) * pitch)
            for s, f, px, nudge in sized:
                m, dx, dy, adv = text_mask(f, px, s)
                box = union(box, fr.stamp(m, round(x) + dx, base + nudge + dy, self.rgb))
                x += adv
        fr.texts.append((self.plain, box))


class Inset(Block):
    """A bordered, rounded window holding a screenshot or screen recording, with up to 3 small labels."""
    default_dur = 4.0

    def __init__(self, a: argparse.Namespace) -> None:
        super().__init__(a)
        if not a.media or not Path(a.media).is_file():
            die(f"{a.block} --media: no such file '{a.media}'")
        self.src, self.video, self.read, self.last = Path(a.media), None, 0, None
        still = self.src.suffix.lower() in STILLS
        first = Image.open(self.src).convert("RGB") if still else self.grab(a.media_in, None)
        if a.window:
            self.win = quad(a.window, "--window")
        else:
            w = 720
            h = min(1100, round(w * first.height / first.width))
            self.win = ((W - w) // 2, (SAFE["top"] + SAFE["bottom"] - h) // 2, w, h)
        x, y, w, h = self.win
        self.mask = rrect(w, h, a.radius)
        self.ring = rrect(w, h, a.radius, a.border) if a.border > 0 else None
        if still:
            size = (w, h)
            self.pic = (ImageOps.fit(first, size, Image.LANCZOS) if a.fit == "cover"
                        else ImageOps.pad(first, size, Image.LANCZOS, color=PLATE))
        else:
            self.pic = self.grab(a.media_in + self.still_t, (w, h)) or self.grab(a.media_in, (w, h))
        self.labels = []
        for lab in a.label or []:
            m = re.fullmatch(r"(.+)@\s*(-?\d+)\s*,\s*(-?\d+)\s*", lab)
            if not m:
                die(f'--label "{lab}": expected "text@x,y" (top-left of its plate, in frame pixels)')
            self.labels.append((m[1].strip(), int(m[2]), int(m[3])))
        if len(self.labels) > 3:
            die("inset: at most 3 labels")

    def vf(self, size) -> str:
        if size is None:
            return "null"
        w, h = size
        if self.a.fit == "cover":
            return f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}"
        return (f"scale={w}:{h}:force_original_aspect_ratio=decrease:flags=lanczos,"
                f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x{PLATE.lstrip('#')}")

    def grab(self, t: float, size):
        """One video frame at t s, as RGB (None past the end). size None keeps the video's own size."""
        out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, t):.3f}", "-i", str(self.src), "-vf", self.vf(size),
                              "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout
        if not out:
            if size is None:
                die(f"--media: ffmpeg can't read a frame from '{self.src}'")
            return None
        return Image.open(__import__("io").BytesIO(out)).convert("RGB")

    def state(self, t: float):
        return 0 if self.src.suffix.lower() in STILLS else int(t * self.a.fps)

    def still_state(self):
        return "still"

    def picture_at(self, n) -> Image.Image:
        if n == "still" or self.src.suffix.lower() in STILLS:
            return self.pic
        w, h = self.win[2:]
        if self.video is None:
            self.video = subprocess.Popen(
                ["ffmpeg", "-v", "error", "-ss", f"{self.a.media_in:.3f}", "-i", str(self.src), "-an",
                 "-vf", f"fps={fps_arg(self.a.fps)},{self.vf((w, h))}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                stdout=subprocess.PIPE)
        while self.read <= n:
            buf = self.video.stdout.read(w * h * 3)
            if len(buf) < w * h * 3:
                break               # ran out: hold the last frame
            self.last, self.read = Image.frombytes("RGB", (w, h), buf), self.read + 1
        return self.last or self.pic

    def paint(self, fr: Frame, n) -> None:
        a, (x, y, _, _) = self.a, self.win
        fr.picture(self.picture_at(n), x, y, self.mask)
        if self.ring:
            fr.stamp(self.ring, x, y, self.rgb)
        for s, lx, ly in self.labels:
            fr.texts.append((s, fr.line(s, a.font, a.size, lx, ly, self.rgb, 0.85, PLATE, 14, 9, 8)))


class Strap(Block):
    """One headline line on a solid plate."""
    kind = "title"

    def __init__(self, a: argparse.Namespace) -> None:
        super().__init__(a)
        if not (a.text or "").strip() or "\n" in a.text or "\\n" in a.text:
            die("strap: --text is one line")

    def paint(self, fr: Frame, _) -> None:
        a = self.a
        box = fr.line(a.text, a.font, a.size, a.x if a.x is not None else W // 2, a.y, self.rgb, a.plate_opacity, a.plate,
                      round(a.size * 0.42), round(a.size * 0.3), 4, centre=a.x is None)
        fr.texts.append((a.text, box))


class LowerThird(Block):
    """ONE URL or handle for 2-3 s, low on the frame."""
    default_dur = 2.5

    def __init__(self, a: argparse.Namespace) -> None:
        super().__init__(a)
        if not re.fullmatch(r"@[\w.]+|(https?://)?[\w-]+(\.[\w-]+)+(/[^\s]*)?", a.text or ""):
            die(f"lower-third: --text is ONE URL or handle (\"@name\" or \"site.tld/page\"), got '{a.text}'")
        if not 2.0 <= round(self.dur, 3) <= 3.0:
            die(f"lower-third: on screen 2-3 s, got {self.dur:g} s")

    def paint(self, fr: Frame, _) -> None:
        a = self.a
        if a.plate_opacity > 0:
            box = fr.line(a.text, a.font, a.size, a.x, a.y, self.rgb, a.plate_opacity, a.plate, 18, 12, 8)
        else:
            cap = glyph_h(a.font, a.size)
            rule = fr.stamp(rrect(3, cap + 12, 1), a.x, a.y, self.rgb)
            box = union(rule, fr.line(a.text, a.font, a.size, a.x + 17, a.y + 6, self.rgb))
        fr.texts.append((a.text, box))


class Callout(Block):
    """1-3 rounded highlight boxes, each appearing at its time, with an optional dim outside them."""
    default_dur = 4.0

    def __init__(self, a: argparse.Namespace) -> None:
        super().__init__(a)
        self.boxes = []
        for part in a.boxes if isinstance(a.boxes, list) else [p for p in (a.boxes or "").split(";") if p.strip()]:
            geo, _, at = str(part).partition("@")
            self.boxes.append((quad(geo, "--boxes"), float(at or 0)))
        if not 1 <= len(self.boxes) <= 3:
            die('callout: --boxes takes 1 to 3 boxes, "x,y,w,h@seconds;x,y,w,h@seconds"')
        self.inset = Inset(a) if a.media else None
        self.region = self.inset.win if self.inset else quad(a.region, "--region") if a.region else None
        self.still_t = min(self.dur - a.fade - 0.02, max(t for _, t in self.boxes) + a.fade + 0.02)
        self.notes["dim"] = {"opacity": a.dim, "area": list(self.region) if self.region else "whole frame",
                             "in_box_and_safe_zone_check": bool(self.region)} if a.dim > 0 else None

    def state(self, t: float):
        return tuple(round(ease((t - at) / self.a.fade), 2) if self.a.fade > 0 else float(t >= at) for _, at in self.boxes)

    def paint(self, fr: Frame, ops) -> None:
        a = self.a
        if self.inset:
            self.inset.paint(fr, 0)
        if a.dim > 0 and max(ops) > 0:
            rx, ry, rw, rh = self.region or (0, 0, W, H)
            keep = rrect(rw, rh, a.radius if self.region else 0)
            for ((bx, by, bw, bh), _), op in zip(self.boxes, ops):
                hole = Image.new("L", (rw, rh), 255)
                hole.paste(rrect(bw, bh, a.box_radius).point(lambda v: 255 - int(v * op)), (bx - rx, by - ry))
                keep = ImageChops.multiply(keep, hole)
            fr.stamp(keep, rx, ry, (0, 0, 0), a.dim * max(ops), count=self.region is not None)
        for ((bx, by, bw, bh), _), op in zip(self.boxes, ops):
            fr.stamp(rrect(bw, bh, a.box_radius, a.stroke), bx, by, self.rgb, op)


class CountUp(Block):
    """A stat whose number counts up to a sourced value and settles, with an optional one-line label."""
    default_dur = 3.5

    def __init__(self, a: argparse.Namespace) -> None:
        if not str(a.source or "").strip():
            die("count-up needs --source: where the number comes from (a file, a ledger, a dated measurement). "
                "Sourced numbers and real project data only.")
        if a.v_to is None:
            die("count-up needs --to")
        super().__init__(a)
        self.dec = a.decimals if a.decimals is not None else len(str(a.v_to).partition(".")[2])
        self.v0, self.v1 = float(a.v_from), float(a.v_to)
        self.at = a.fade if a.count_at is None else a.count_at
        self.still_t = min(self.dur - a.fade - 0.02, self.at + a.count_dur + 0.1)
        if self.still_t < self.at + a.count_dur:
            die(f"count-up: the count ends at {self.at + a.count_dur:g} s but the block is only {self.dur:g} s long")
        self.final = self.fmt(self.v1)
        pre, suf = (text_mask(a.font, a.size, s)[3] if s else 0.0 for s in (a.prefix, a.suffix))
        total = pre + sum(cells(a.font, a.size, self.final)) + suf
        self.left = float(a.x) if a.x is not None else (W - total) / 2
        self.right = round(self.left + total - suf)
        self.base = round(a.y + glyph_h(a.font, a.size) / 2)
        self.notes.update(source=a.source.strip(), final=self.final, number_right_edge_x=self.right,
                          digit_cell_px=cells(a.font, a.size, "0")[0])

    def fmt(self, v: float) -> str:
        whole, _, frac = f"{abs(v):.{self.dec}f}".partition(".")
        if self.a.grouping == "western":
            whole = f"{int(whole):,}"
        elif self.a.grouping == "indian" and len(whole) > 3:
            whole = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", whole[:-3]) + "," + whole[-3:]
        return ("-" if v < 0 and float(whole.replace(",", "") + "." + (frac or "0")) else "") + whole + ("." + frac if frac else "")

    def state(self, t: float):
        p = ease((t - self.at) / self.a.count_dur) if self.a.count_dur > 0 else 1.0
        return self.fmt(self.v1 if p >= 1 else self.v0 + (self.v1 - self.v0) * p)

    def paint(self, fr: Frame, s: str) -> None:
        a = self.a
        left = fr.number(a.font, a.size, s, self.right, self.base, self.rgb)
        if a.prefix:
            m, dx, dy, adv = text_mask(a.font, a.size, a.prefix)
            fr.stamp(m, round(left - adv) + dx, self.base + dy, self.rgb)
        if a.suffix:
            m, dx, dy, _ = text_mask(a.font, a.size, a.suffix)
            fr.stamp(m, self.right + dx, self.base + dy, self.rgb)
        y, said = self.base + round(a.size * 0.2), f"{a.prefix}{self.final}{a.suffix}"
        for text, px, op in ((a.label, a.label_size, 0.92), (f"Source: {a.source.strip()}" if a.show_source else "", 24, 0.6)):
            if text:
                adv = text_mask(a.label_font, px, text)[3]
                x = round(self.left) if a.x is not None else round((W - adv) / 2)
                fr.line(text, a.label_font, px, x, y, self.rgb, op=op)
                y += glyph_h(a.label_font, px) + 18
                said += "\n" + text
        fr.texts.append((said, None))


BLOCKS = {"chapter-bar": ChapterBar, "font-swap": FontSwap, "inset": Inset, "strap": Strap,
          "lower-third": LowerThird, "callout": Callout, "count-up": CountUp}


# ---------- render ----------

def guard(box, name: str, when: str) -> None:
    l, t, r, b = box
    if t < SAFE["top"] or b > SAFE["bottom"] or l < SAFE["left"] or r > SAFE["right"]:
        die(f"'{name}' leaves the safe zone {when}: box x {l}–{r}, y {t}–{b}; allowed x {SAFE['left']}–{SAFE['right']}, "
            f"y {SAFE['top']}–{SAFE['bottom']}. Move it or make it smaller. Nothing written.")


def render(blk: Block, a: argparse.Namespace) -> None:
    name = a.name or a.block + (f"_{a.style}" if a.block == "chapter-bar" else "")
    n = max(1, math.floor(blk.dur * a.fps + 0.5 + 1e-6))     # half a frame rounds up: the block covers its span
    still, box, texts = blk.frame(blk.still_state())
    if box is None:
        die(f"'{name}': nothing drawn")
    guard(box, name, "in its settled state")
    a.outdir.mkdir(parents=True, exist_ok=True)
    part = a.outdir / f"{name}.part.mov"
    ff = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", fps_arg(a.fps), "-i", "-",
         "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuva444p10le,"
                "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
         "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-vendor", "apl0",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+write_colr", str(part)],
        stdin=subprocess.PIPE)
    last, buf = object(), b""
    try:
        for i in range(n):
            t = (i + 0.5) / a.fps
            key = (blk.state(t), blk.env(t))
            if key != last:
                im, b, _ = blk.frame(*key)
                if b:
                    guard(b, name, f"at {t:.2f} s")
                    box = union(box, b)
                buf, last = im.tobytes(), key
            ff.stdin.write(buf)
        ff.stdin.close()
        if ff.wait() != 0:
            raise RuntimeError("ffmpeg failed")
    except BaseException as e:
        ff.kill()
        part.unlink(missing_ok=True)
        if isinstance(e, (RuntimeError, BrokenPipeError)):
            print(f"✗ {name}: {e}", file=sys.stderr)
            sys.exit(1)
        raise
    mov, png, side = (a.outdir / f"{name}{ext}" for ext in (".mov", ".png", ".json"))
    part.replace(mov)
    still.save(png)
    xywh = [box[0], box[1], box[2] - box[0], box[3] - box[1]]
    back = {v: k for k, v in ALIAS.items()}
    spec = {back.get(k, k): (str(v) if isinstance(v, Path) else v) for k, v in vars(a).items() if k != "spec"}
    side.write_text(json.dumps({
        "block": a.block, "name": name, "mov": mov.name, "png": png.name, "size": [W, H], "fps": a.fps, "frames": n,
        "duration": round(n / a.fps, 4), "in": a.t_in, "out": a.t_out, "box": xywh,
        "safe_zone": {"clear_top": SAFE["top"], "clear_bottom": H - SAFE["bottom"], "clear_right": W - SAFE["right"], "inside": True},
        "fonts": {k: find_font(v)[0] for k, v in vars(a).items() if k.endswith("font") and isinstance(v, str)},
        **{k: v for k, v in blk.notes.items() if v is not None},
        "items": [{"id": f"{name}_{j}" if j else name, "kind": blk.kind, **it,
                   "box": [it["box"][0], it["box"][1], it["box"][2] - it["box"][0], it["box"][3] - it["box"][1]]}
                  for j, it in enumerate(blk.items(texts, box))],
        "spec": spec}, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ {mov}  box x {box[0]}–{box[2]}, y {box[1]}–{box[3]}  {n} frames at {a.fps:g} fps  (+ {png.name}, {side.name})")


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    sub = ap.add_subparsers(dest="block", required=True, metavar="block")
    subs = {}

    def block(name: str, fade: float = 0.2, font: str = SMALL_FONT, size: float = 30, y: int | None = None, xhelp: str = "left edge"):
        sp = sub.add_parser(name, help=BLOCKS[name].__doc__, allow_abbrev=False)
        sp.add_argument("-o", "--outdir", type=Path, help="folder for <name>.mov, .png and .json")
        sp.add_argument("--name", help="file name without extension (default: the block's name)")
        sp.add_argument("--fps", type=float, help="the reel's frame rate")
        sp.add_argument("--in", dest="t_in", type=float, default=0.0, help="reel time the block comes on, s")
        sp.add_argument("--out", dest="t_out", type=float, help="reel time it goes off, s")
        sp.add_argument("--fade", type=float, default=fade, help="length of the in and out move, s (0.15-0.3; 0 = cut)")
        sp.add_argument("--move", choices=["fade", "rise", "wipe", "none"], default="fade")
        sp.add_argument("--color", default=CREAM, help="type and line colour, #RRGGBB")
        sp.add_argument("--shadow", type=float, default=0.0, help="soft drop shadow strength 0-1 (default none)")
        sp.add_argument("--font", default=font)
        sp.add_argument("--size", type=float, default=size, help="type size, px")
        sp.add_argument("--x", type=int, help=f"{xhelp} (default: centred on the frame)")
        sp.add_argument("--y", type=int, default=y, help="vertical anchor of the block, px (the top edge of a bar, strap or lower third; the middle of the type for count-up and font-swap). The sidecar's box has the real edges")
        sp.add_argument("--spec", help="JSON file of flag values")
        subs[name] = sp
        return sp

    def window(sp):
        sp.add_argument("--media", help="screenshot or screen recording shown in the window")
        sp.add_argument("--media-in", type=float, default=0.0, help="start this far into a video, s")
        sp.add_argument("--window", help="x,y,w,h of the window (default 720 wide, centred in the safe zone)")
        sp.add_argument("--fit", choices=["cover", "contain"], default="cover")
        sp.add_argument("--radius", type=float, default=24)
        sp.add_argument("--border", type=float, default=3, help="border width, px (0 = none)")
        sp.add_argument("--label", action="append", help='"text@x,y", up to 3')

    sp = block("chapter-bar", fade=0.0, y=SAFE["top"] + 16)
    sp.add_argument("--sections", help='"0:Intro,12.5:Setup,31:Result"')
    sp.add_argument("--runtime", type=float)
    sp.add_argument("--edl", help="analysis/edl_v<N>.json: runtime, fps and, if it has them, sections")
    sp.add_argument("--style", choices=["bar", "pill", "dots"], default="bar")
    sp.add_argument("--labels", action="store_true", help="bar: show the current section's name under it")
    sp.add_argument("--width", type=int, default=840, help="bar width, px")
    sp.add_argument("--thick", type=int, default=6, help="bar thickness, px (dots are 4 px larger)")

    sp = block("font-swap", font=SMALL_FONT, size=84, y=900)
    sp.add_argument("--text", help='the line, one word marked: "the *quiet* part"')
    sp.add_argument("--swap-font", default=SWAP_FONT)
    sp.add_argument("--swap-scale", default="1.0", help='size of the swapped word against the line, or "x" to match x-heights')
    sp.add_argument("--swap-dy", type=int, default=0, help="nudge the swapped word down, px")

    window(block("inset"))

    sp = block("strap", font=HEAD_FONT, size=64, y=280)
    sp.add_argument("--text")
    sp.add_argument("--plate", default=PLATE)
    sp.add_argument("--plate-opacity", type=float, default=1.0)

    sp = block("lower-third", size=40, y=1490)
    sp.set_defaults(x=80)
    sp.add_argument("--text", help="one URL or handle")
    sp.add_argument("--plate", default=PLATE)
    sp.add_argument("--plate-opacity", type=float, default=0.0, help="0 = a thin rule and the text; above 0 = a plate")

    sp = block("callout")
    window(sp)
    sp.set_defaults(border=3)
    sp.add_argument("--boxes", help='"x,y,w,h@seconds;..." 1-3 boxes in frame pixels')
    sp.add_argument("--dim", type=float, default=0.0, help="darken everything outside the boxes, 0-0.8")
    sp.add_argument("--region", help="x,y,w,h the dim stays inside (default with --media: its window)")
    sp.add_argument("--box-radius", type=float, default=14)
    sp.add_argument("--stroke", type=float, default=4, help="outline width, px")

    sp = block("count-up", font=HEAD_FONT, size=200, y=820, xhelp="left edge of the settled number")
    sp.add_argument("--from", dest="v_from", default="0")
    sp.add_argument("--to", dest="v_to")
    sp.add_argument("--source", help="REQUIRED: where the number comes from")
    sp.add_argument("--show-source", action="store_true", help="draw the source as a small line")
    sp.add_argument("--count-dur", type=float, default=1.2, help="length of the count, s")
    sp.add_argument("--count-at", type=float, help="count starts this long after --in (default: after the fade)")
    sp.add_argument("--prefix", default="")
    sp.add_argument("--suffix", default="")
    sp.add_argument("--label", default="")
    sp.add_argument("--label-font", default=SMALL_FONT)
    sp.add_argument("--label-size", type=float, default=38)
    sp.add_argument("--decimals", type=int, help="default: as many as --to has")
    sp.add_argument("--grouping", choices=["western", "indian", "none"], default="western")
    return ap, subs


def main() -> None:
    ap, subs = build_parser()
    argv = sys.argv[1:]
    if "--spec" in argv[:-1]:
        try:
            data = json.loads(Path(argv[argv.index("--spec") + 1]).read_text())
        except (OSError, ValueError) as e:
            die(f"--spec: {e}")
        spec = dict(data.get("spec", data))
        name = spec.pop("block", None)
        if argv[0].startswith("-"):
            argv = [name or ""] + argv
        if argv[0] in subs:
            vals = {ALIAS.get(k, k).replace("-", "_"): v for k, v in spec.items()}
            unknown = sorted(set(vals) - {act.dest for act in subs[argv[0]]._actions})
            if unknown:
                die(f"--spec: {argv[0]} has no setting {', '.join(unknown)}")
            subs[argv[0]].set_defaults(**vals)
    a = ap.parse_args(argv)
    if not a.outdir:
        die("-o: give the output folder")
    a.outdir = Path(a.outdir)
    if not 0 <= a.shadow <= 1 or a.fade < 0 or (a.block == "callout" and not 0 <= a.dim <= 0.8):
        die("--shadow is 0-1, --fade is 0 or more, --dim is 0-0.8")
    if a.fade > 0.3 and a.move != "none":
        print(f"! --fade {a.fade:g} s: the house move is 0.15-0.3 s", file=sys.stderr)
    blk = BLOCKS[a.block](a)
    if not a.fps or a.fps <= 0:
        die("--fps: give the reel's frame rate (analysis/summary.md)")
    render(blk, a)


if __name__ == "__main__":
    main()
