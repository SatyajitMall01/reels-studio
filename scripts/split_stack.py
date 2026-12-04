#!/usr/bin/env python3
"""Stacked top/bottom layout: two pictures in one 1080×1920 frame, one caption line on the seam.

The RESULT goes on top and the process or the speaker below. A brief picks this layout; it is never
a default (CLAUDE.md §3 keeps vertical footage full frame).

What it costs. Each pane shows a crop of its source, and the tool prints how much of each one is left.
At a 50 % seam a pane is 1080×960:
  vertical footage (9:16)                   full width, half the height (50 %)
  landscape footage (16:9, or a clip that
  lies on its side and takes --*-rotate)    full height, 63 % of the width
CLAUDE.md §3 asks a full-frame vertical shot to show at least 80 % of the camera width. A stacked pane
keeps that width on vertical footage but drops half the height, and falls under it on landscape footage,
so the director sees the still before the layout goes in a brief.

Writes, from -o <out> (a path without extension):
  <out>.mp4        preview: H.264, the bottom pane's audio if it has any
  <out>_seam.mov   the seam captions alone, ProRes 4444 with alpha, for Premiere V5 (only with --captions)
  <out>.json       the Premiere recipe: Motion Scale, Position, Rotation and Crop for each pane
  <out>.jpg        one still with the Instagram UI bands shaded, as scripts/storyboard.py shades them

Captions. --captions takes the items scripts/caption_lint.py reads ([{"text", "start", "end"}], seconds
from the start of this shot). Each is drawn as ONE line centred on the seam, on a plain plate. The tool
exits 2 when a caption has more than one line, when its plate is wider than the safe width (clear of the
right 120 px, and the same on the left), when two captions are on screen together, or when the seam puts
the plate outside the vertical safe zone (top 220 px, bottom 320 px). A line outside 2-4 words is only
warned about here: caption_lint.py judges words and reading rate.

The Premiere maths (sequence 1080×1920, "Scale to Frame Size" OFF, anchor point at the clip's centre).
The source size is the size Premiere shows, after the file's own rotation flag. With --*-rotate r
(Premiere's Rotation, clockwise) the upright picture is uw×uh = sh×sw for ±90, else sw×sh.
  pane        top = (0, 0, 1080, seam_y), bottom = (0, seam_y, 1080, 1920 - seam_y); seam_y is an even row
  scale       k = max(pane_w / uw, pane_h / uh)          Scale % = 100 · k   (cover: the pane is filled)
  window      the pane shows vw × vh = pane_w / k × pane_h / k upright source pixels, starting at
              x0 = clamp(fx · uw - vw / 2, 0, uw - vw), y0 likewise, where the focus (fx, fy) is the
              point of the picture, 0..1, that the pane centres on
  Position    x = pane_x - x0 · k + uw · k / 2           y = pane_y - y0 · k + uh · k / 2
  Crop %      left = x0 / uw, right = (uw - x0 - vw) / uw, top = y0 / uh, bottom = (uh - y0 - vh) / uh
              (× 100), in the upright picture. Premiere crops the clip before it rotates it, so with
              Rotation +90 the clip's own Left / Top / Right / Bottom take the upright Top / Right /
              Bottom / Left, and with -90 they take Bottom / Left / Top / Right.
  tracks      top pane on V2, bottom pane on V1, seam captions on V5
Check: a 2160×3840 clip at a 50 % seam gives Scale 50, Crop Top + Bottom 50 % in all, Position y 480 and
1440: the playbook's split-screen line. The preview rounds the scaled picture and the crop to even
pixels, and the recipe is worked out from those rounded numbers, so plain ffmpeg scale / crop / overlay
with the recipe gives the preview back.

Usage:
  ./.venv/bin/python scripts/split_stack.py --top <result clip> --top-in 2.0 --bottom <speaker clip> \
      --bottom-in 11.4 --dur 4 -o projects/<reel>/renders/stack/s03 [--fps 25] [--seam 0.50] \
      [--top-focus 0.5,0.4] [--bottom-focus 0.5,0.3] [--top-rotate 90] [--bottom-rotate -90] \
      [--captions items.json] [--size 60] [--font <ttf>] [--plate "#111111"] [--ink "#FFFFFF"]

Exit codes: 0 written, 2 the layout breaks a rule above or the tool could not run.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

sys.path.insert(0, str(Path(__file__).resolve().parent))
from caption_lint import SAFE, H, W, load_items  # noqa: E402

SEAM_MIN, SEAM_MAX = 0.42, 0.60
LINE_WORDS = (2, 4)
FONT = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
FONT_WIDE = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"   # scripts DIN has no letters for (shaped when Pillow has raqm)
# Arial Unicode has Bengali letters but doesn't shape them (no reph, no conjuncts), so Bengali gets its own face
FONT_BENGALI = next(((f, i) for f, i in (("/System/Library/Fonts/KohinoorBangla.ttc", 3),      # face 3 is Bold
                                         (str(Path(__file__).resolve().parent.parent / "assets/fonts/TiroBangla-Regular.ttf"), 0))
                     if Path(f).exists()), (FONT_WIDE, 0))
RATES = {23.976: "24000/1001", 29.97: "30000/1001", 59.94: "60000/1001"}
ROTATE = {0: "", 90: "transpose=1,", -90: "transpose=2,", 180: "hflip,vflip,"}
BT709 = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def die(msg: str) -> None:
    print(f"✗ {msg}", file=sys.stderr)
    sys.exit(2)


def even(v: float) -> int:
    return 2 * round(v / 2)


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def fps_arg(fps: float) -> str:
    for k, v in RATES.items():
        if abs(fps - k) < 0.01:
            return v
    return f"{fps:g}"


def probe(path: Path) -> dict:
    """Display size (after the file's rotation flag), frame rate, and whether there is audio."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)], capture_output=True, text=True)
    if r.returncode != 0:
        die(f"cannot read {path}: {r.stderr.strip()[-200:]}")
    streams = json.loads(r.stdout).get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    if v is None:
        die(f"{path}: no video stream")
    rot = 0.0
    for sd in v.get("side_data_list", []):
        if "rotation" in sd:
            rot = float(sd["rotation"])
    w, h = int(v["width"]), int(v["height"])
    if round(abs(rot)) % 180 == 90:
        w, h = h, w
    num, den = (v.get("avg_frame_rate") or "0/1").split("/")
    return {"w": w, "h": h, "fps": float(num) / float(den) if float(den) else 0.0,
            "audio": any(s.get("codec_type") == "audio" for s in streams)}


def pair(text: str) -> tuple[float, float]:
    try:
        x, y = (float(p) for p in text.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError("expected x,y from 0 to 1, e.g. 0.5,0.4")
    if not (0 <= x <= 1 and 0 <= y <= 1):
        raise argparse.ArgumentTypeError("focus x and y run from 0 to 1")
    return x, y


def pane_geometry(sw: int, sh: int, rotate: int, pane: tuple[int, int, int, int], focus: tuple[float, float]) -> dict:
    """Cover fit of one pane, in even pixels, and the Premiere Motion + Crop numbers that give the same picture."""
    px, py, pw, ph = pane
    uw, uh = (sh, sw) if rotate in (90, -90) else (sw, sh)
    k = max(pw / uw, ph / uh)
    scaled_w, scaled_h = max(pw, even(uw * k)), max(ph, even(uh * k))
    cx = int(clamp(even(focus[0] * scaled_w - pw / 2), 0, scaled_w - pw))
    cy = int(clamp(even(focus[1] * scaled_h - ph / 2), 0, scaled_h - ph))
    up = {"left": cx / scaled_w, "right": (scaled_w - cx - pw) / scaled_w,
          "top": cy / scaled_h, "bottom": (scaled_h - cy - ph) / scaled_h}
    own = {0: {"left": "left", "top": "top", "right": "right", "bottom": "bottom"},
           90: {"left": "top", "top": "right", "right": "bottom", "bottom": "left"},
           -90: {"left": "bottom", "top": "left", "right": "top", "bottom": "right"},
           180: {"left": "right", "top": "bottom", "right": "left", "bottom": "top"}}[rotate]
    pos = (px - cx + scaled_w / 2, py - cy + scaled_h / 2)
    return {
        "pane": [px, py, pw, ph], "upright_size": [uw, uh], "scaled": [scaled_w, scaled_h], "crop_px": [cx, cy],
        "motion": {"scale": round(100 * k, 3), "position": [round(pos[0], 2), round(pos[1], 2)],
                   "position_norm": [round(pos[0] / W, 5), round(pos[1] / H, 5)], "rotation": rotate},
        "crop": {side: round(100 * up[own[side]], 3) for side in ("left", "top", "right", "bottom")},
        "shows": {"width_pct": round(100 * pw / scaled_w, 1), "height_pct": round(100 * ph / scaled_h, 1)},
    }


def plan_captions(items: list[dict], seam_y: int, dur: float, fps: float, args) -> tuple[list[dict], list[str], list[str]]:
    """Where each caption's plate sits, plus the rule breaks (fatal) and the warnings."""
    fails, warns, plan = [], [], []
    left, right = SAFE["right"], W - SAFE["right"]            # a matching margin on the left
    pad_x, pad_y = round(args.size * 0.5), round(args.size * 0.36)
    for it in sorted(items, key=lambda i: i["start"]):
        text = it["text"].strip()
        if "\n" in text:
            fails.append(f"{it['id']}: {len(text.splitlines())} lines; the seam carries one line ({text!r})")
            continue
        wide = any(ord(c) > 0x2FF for c in text)
        bengali = any(0x0980 <= ord(c) <= 0x09FF for c in text)
        path, idx = FONT_BENGALI if bengali else (FONT_WIDE if wide else args.font, 0)
        font = ImageFont.truetype(path, args.size, index=idx,
                                  layout_engine=ImageFont.Layout.RAQM if wide and features.check("raqm")
                                  else ImageFont.Layout.BASIC)
        cap = font.getbbox("H")
        ink = font.getbbox(text)
        plate_w, plate_h = even(ink[2] - ink[0] + 2 * pad_x), even(cap[3] - cap[1] + 2 * pad_y)
        x0, y0 = (W - plate_w) // 2, seam_y - plate_h // 2
        box = [x0, y0, x0 + plate_w, y0 + plate_h]
        n = len(text.split())
        if not LINE_WORDS[0] <= n <= LINE_WORDS[1]:
            warns.append(f"{it['id']}: {n} words on the line (2-4 asked); caption_lint.py judges it")
        if box[0] < left or box[2] > right:
            fails.append(f"{it['id']}: plate {plate_w} px wide, the safe width is {right - left} px "
                         f"(x {left}-{right}); shorten the line or lower --size ({text!r})")
        if box[1] < SAFE["top"] or box[3] > H - SAFE["bottom"]:
            fails.append(f"{it['id']}: plate y {box[1]}-{box[3]} is outside the safe zone "
                         f"(y {SAFE['top']}-{H - SAFE['bottom']}) at this seam")
        f0, f1 = round(it["start"] * fps), round(min(it["end"], dur) * fps)
        if it["end"] > dur + 1e-6:
            warns.append(f"{it['id']}: ends at {it['end']:g} s, after the shot ({dur:g} s); cut there")
        if f1 <= f0:
            warns.append(f"{it['id']}: not on screen inside this shot; skipped")
            continue
        if plan and f0 < plan[-1]["f1"]:
            fails.append(f"{it['id']}: on screen with {plan[-1]['id']}; the seam carries one line at a time")
        plan.append({"id": it["id"], "text": text, "start": it["start"], "end": it["end"], "f0": f0, "f1": f1,
                     "plate": box, "font": font,
                     "origin": (x0 + pad_x - ink[0], seam_y - (cap[1] + cap[3]) / 2)})
    return plan, fails, warns


def caption_frame(c: dict, args) -> bytes:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = c["plate"]             # PIL draws the far edge too, so the plate ends one pixel short of it
    d.rounded_rectangle((x0, y0, x1 - 1, y1 - 1), radius=round(args.size * 0.22), fill=(*hex_rgb(args.plate), 235))
    d.text(c["origin"], c["text"], font=c["font"], fill=(*hex_rgb(args.ink), 255))
    return img.tobytes()


def write_seam(plan: list[dict], n_frames: int, rate: str, mov: Path, args) -> None:
    """The captions alone on a clear frame: ProRes 4444 with alpha, frame-exact."""
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", rate, "-i", "-",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuva444p10le,setparams=colorspace=bt709:"
                  "color_primaries=bt709:color_trc=bt709:range=tv",
           "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", *BT709,
           "-movflags", "+write_colr", str(mov)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    clear = bytes(W * H * 4)
    frames = [clear] * n_frames
    for c in plan:
        drawn = caption_frame(c, args)
        for f in range(c["f0"], min(c["f1"], n_frames)):
            frames[f] = drawn
    for fr in frames:
        p.stdin.write(fr)
    p.stdin.close()
    if p.wait() != 0:
        die("ffmpeg could not write the seam overlay")


def shade_bands(still: Image.Image) -> Image.Image:
    """The Instagram UI bands, shaded as scripts/storyboard.py shades them."""
    layer = Image.new("RGBA", still.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for box in ((0, 0, W, SAFE["top"]), (0, H - SAFE["bottom"], W, H),
                (W - SAFE["right"], SAFE["top"], W, H - SAFE["bottom"])):
        d.rectangle(box, fill=(255, 40, 40, 40), outline=(255, 60, 60, 160))
    return Image.alpha_composite(still.convert("RGBA"), layer).convert("RGB")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--top", type=Path, required=True, help="the result: the top pane (Premiere V2)")
    ap.add_argument("--top-in", type=float, default=0.0)
    ap.add_argument("--bottom", type=Path, required=True, help="the process or the speaker: the bottom pane (V1)")
    ap.add_argument("--bottom-in", type=float, default=0.0)
    ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--fps", type=float, help="sequence frame rate (default: the bottom clip's)")
    ap.add_argument("--seam", type=float, default=0.50, help=f"seam height as a share of the frame, {SEAM_MIN}-{SEAM_MAX}")
    for side in ("top", "bottom"):
        ap.add_argument(f"--{side}-fit", choices=["cover"], default="cover", help="cover: fill the pane, crop the rest")
        ap.add_argument(f"--{side}-focus", type=pair, default=(0.5, 0.5), metavar="x,y",
                        help="the point of the picture, 0..1, the pane centres on")
        ap.add_argument(f"--{side}-rotate", type=int, choices=sorted(ROTATE), default=0,
                        help="Premiere Rotation for a clip that lies on its side (orientation.json premiere_rotation)")
    ap.add_argument("--captions", type=Path, help="items JSON (text, start, end), as caption_lint.py reads")
    ap.add_argument("--size", type=int, default=60, help="caption type size in px")
    ap.add_argument("--font", default=FONT)
    ap.add_argument("--plate", default="#111111")
    ap.add_argument("--ink", default="#FFFFFF")
    ap.add_argument("-o", "--out", type=Path, required=True, help="output path without extension")
    args = ap.parse_args()

    for p in (args.top, args.bottom):
        if not p.exists():
            die(f"no such clip: {p}")
    if args.dur <= 0:
        die("--dur must be above 0")
    top, bottom = probe(args.top), probe(args.bottom)
    fps = args.fps or bottom["fps"]
    if not fps:
        die("could not read a frame rate; pass --fps")
    rate, n_frames = fps_arg(fps), round(args.dur * fps)
    seam_y = even(args.seam * H)

    fails = []
    if not SEAM_MIN <= args.seam <= SEAM_MAX:
        fails.append(f"seam {args.seam:g} is outside {SEAM_MIN}-{SEAM_MAX} of the frame height")
    plan, warns = [], []
    if args.captions:
        try:
            items = load_items(args.captions)
        except (ValueError, OSError) as e:
            die(str(e))
        plan, cap_fails, warns = plan_captions(items, seam_y, args.dur, fps, args)
        fails += cap_fails
    for w in warns:
        print(f"! {w}")
    if fails:
        for f in fails:
            print(f"✗ {f}", file=sys.stderr)
        return 2

    geo = {"top": pane_geometry(top["w"], top["h"], args.top_rotate, (0, 0, W, seam_y), args.top_focus),
           "bottom": pane_geometry(bottom["w"], bottom["h"], args.bottom_rotate, (0, seam_y, W, H - seam_y), args.bottom_focus)}

    args.out.parent.mkdir(parents=True, exist_ok=True)
    mp4, seam_mov = args.out.with_suffix(".mp4"), args.out.parent / (args.out.name + "_seam.mov")
    if plan:
        write_seam(plan, n_frames, rate, seam_mov, args)

    def chain(g: dict, rotate: int) -> str:
        # start_time=0: frame n of each pane is the source frame nearest to its in-point + n / fps, whatever the
        # clip's own frame timing (camera files here run 29.995 fps), so the two panes stay in step
        return (f"fps={rate}:start_time=0,{ROTATE[rotate]}scale={g['scaled'][0]}:{g['scaled'][1]}:flags=bicubic,"
                f"crop={g['pane'][2]}:{g['pane'][3]}:{g['crop_px'][0]}:{g['crop_px'][1]},setsar=1")

    graph = (f"[0:v]{chain(geo['top'], args.top_rotate)}[t];[1:v]{chain(geo['bottom'], args.bottom_rotate)}[b];"
             f"[t][b]vstack=inputs=2[s];")
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{args.top_in}", "-t", f"{args.dur + 0.5}", "-i", str(args.top),
           "-ss", f"{args.bottom_in}", "-t", f"{args.dur + 0.5}", "-i", str(args.bottom)]
    if plan:
        cmd += ["-i", str(seam_mov)]
        graph += "[s][2:v]overlay=0:0:format=auto,format=yuv420p[v]"
    else:
        graph += "[s]format=yuv420p[v]"
    cmd += ["-filter_complex", graph, "-map", "[v]"]
    if bottom["audio"]:
        cmd += ["-map", "1:a:0", "-c:a", "aac", "-b:a", "256k"]
    cmd += ["-frames:v", str(n_frames), "-t", f"{args.dur}", "-r", rate, "-c:v", "libx264", "-crf", "18", "-maxrate", "20M",
            "-bufsize", "40M", "-pix_fmt", "yuv420p", *BT709, "-movflags", "+faststart", str(mp4)]
    if subprocess.run(cmd).returncode != 0:
        die("ffmpeg could not render the preview")

    still_t = ((plan[0]["f0"] + plan[0]["f1"]) / 2 / fps) if plan else args.dur / 2
    jpg, raw = args.out.with_suffix(".jpg"), args.out.parent / (args.out.name + "_still_tmp.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{still_t:.3f}", "-i", str(mp4), "-frames:v", "1", str(raw)], check=True)
    shade_bands(Image.open(raw)).save(jpg, quality=90)
    raw.unlink()

    recipe = {
        "tool": "split_stack", "sequence": {"w": W, "h": H, "fps": fps}, "dur": args.dur,
        "seam": args.seam, "seam_y": seam_y,
        "panes": {},
        "captions": {"track": "V5", "overlay": str(seam_mov) if plan else None,
                     "items": [{k: c[k] for k in ("id", "text", "start", "end", "plate")} for c in plan]},
        "notes": ["Scale to Frame Size OFF; anchor point at the clip's centre; Position in sequence pixels "
                  "(position_norm is the same point as a share of 1080×1920).",
                  "Crop is Premiere's Crop effect, in % of the clip's own frame, before Rotation.",
                  "source_size is the size Premiere shows, after the file's rotation flag."],
    }
    for side, src, info, t_in, track in (("top", args.top, top, args.top_in, "V2"), ("bottom", args.bottom, bottom, args.bottom_in, "V1")):
        g = geo[side]
        recipe["panes"][side] = {"track": track, "source": str(src), "in": t_in, "source_size": [info["w"], info["h"]],
                                 "fit": "cover", "focus": list(getattr(args, f"{side}_focus")),
                                 **{k: g[k] for k in ("pane", "motion", "crop", "shows", "scaled", "crop_px")}}
    js = args.out.with_suffix(".json")
    js.write_text(json.dumps(recipe, indent=2, ensure_ascii=False) + "\n")

    print(f"✓ {mp4}  ({W}×{H}, {fps:g} fps, {n_frames} frames, seam at y {seam_y})")
    for side in ("top", "bottom"):
        g = geo[side]
        m, c = g["motion"], g["crop"]
        print(f"  {side:<6} shows {g['shows']['width_pct']:g} % of the source width, {g['shows']['height_pct']:g} % of its height"
              f"  |  Scale {m['scale']:g}  Position {m['position'][0]:g},{m['position'][1]:g}  Rotation {m['rotation']}"
              f"  Crop L{c['left']:g} T{c['top']:g} R{c['right']:g} B{c['bottom']:g}")
    if plan:
        print(f"  seam captions: {seam_mov}  ({len(plan)} lines, ProRes 4444 alpha, for V5)")
    print(f"  recipe: {js}\n  still:  {jpg}")
    print("  A stacked pane shows less than a full-frame shot (CLAUDE.md §3): a layout the brief picks, never a default.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
