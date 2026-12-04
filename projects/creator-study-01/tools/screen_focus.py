#!/usr/bin/env python3
"""Screen-capture pane for a lesson reel: show ONE panel of an app screen, large enough to read on a phone,
with a ring at the point being clicked, above the speaker.

Prototype from creator study 01. The studio's craft-lesson profile lists "no screen-capture route" as a gap
(reel-concepts breakdown): a full app window in a 9:16 frame is unreadable. The creator studied here rarely shows
the whole window. Each step shows a crop of one panel on black, enlarged, switching by hard cut every 1-3 s as
the cursor moves on, with a mark on the cursor; the speaker stays in the lower half.

  screen_focus.py --screen <recording|still> --focus focus.json --dur 6 -o <out, no extension>
      [--screen-in 0] [--face <clip> --face-in 0 --face-focus 0.5,0.35] [--seam 0.50] [--fps N]
      [--label-px 13] [--ring "#3D8BFF"] [--allow-small]

focus.json  [{"t": 0.0, "box": [x, y, w, h]}, {"t": 2.4, "box": [x, y, w, h], "ring": [x, y]}, ...]
            fractions of the screen source; each entry holds until the next one (a hard switch).
Writes      <out>.mp4 (preview), <out>.jpg (mid-frame still of up to three segments), <out>.json (recipe)
Frame rate  the speaker clip's own; with no speaker, the screen recording's; a still alone gets 25. --fps overrides.

Rules it checks (exit 2 when one breaks, unless --allow-small):
  - the capture sits inside the safe zone of CLAUDE.md section 3: nothing above 220 px, nothing in the right 120 px
    (it lays out from x 24 to 936), and with no speaker nothing in the bottom 320 px;
  - with --label-px N (the height, in source pixels, of the smallest label that must be read), every segment
    shows that label at 16 px or taller in the 1080-wide frame. Below that, crop tighter.
The recipe gives Premiere's Motion Scale, Position and Crop for each segment (sequence 1080x1920, anchor at the
clip's centre, "Scale to Frame Size" off): the screen clip goes on V2, razored at each switch; the speaker on V1.
Not yet run in Premiere, and only ever tried on stand-in input: it needs a real screen recording.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

W, H = 1080, 1920
TOP_BAND, BOTTOM_BAND, RIGHT_BAND, MARGIN = 220, 320, 120, 24
MIN_LABEL = 16
STILLS = (".png", ".jpg", ".jpeg")


def probe(path: str):
    """width, height, frame rate (None for a still)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate",
                        "-of", "json", path], capture_output=True, text=True)
    st = json.loads(r.stdout)["streams"][0]
    fps = None
    if not path.lower().endswith(STILLS) and "/" in st.get("avg_frame_rate", ""):
        n, d = st["avg_frame_rate"].split("/")
        fps = round(float(n) / float(d), 3) if float(d) else None
    return int(st["width"]), int(st["height"]), fps


def even(v: float) -> int:
    return max(2, int(round(v / 2)) * 2)


def build(a, tmp: str) -> tuple[dict, list[str]]:
    is_still = a.screen.lower().endswith(STILLS)
    sw, sh, screen_fps = probe(a.screen)
    face = probe(a.face) if a.face else None
    fps = a.fps or (face[2] if face and face[2] else None) or screen_fps or 25.0
    seam_y = even(a.seam * H) if a.face else H - BOTTOM_BAND
    area = (MARGIN, TOP_BAND, W - RIGHT_BAND - 2 * MARGIN, seam_y - TOP_BAND - MARGIN)   # x, y, w, h the capture may fill
    focus = sorted(json.load(open(a.focus)), key=lambda f: f["t"])
    if not focus or focus[0]["t"] > 0:
        sys.exit("focus.json needs an entry at t = 0")
    problems, segs, recs = [], [], []
    for i, f in enumerate(focus):
        t0 = f["t"]; t1 = focus[i + 1]["t"] if i + 1 < len(focus) else a.dur
        if t1 <= t0:
            continue
        bx, by, bw, bh = f["box"]
        px, py = int(bx * sw) // 2 * 2, int(by * sh) // 2 * 2
        pw, ph = min(even(bw * sw), (sw - px) // 2 * 2), min(even(bh * sh), (sh - py) // 2 * 2)
        k = min(area[2] / pw, area[3] / ph)
        ow, oh = even(pw * k), even(ph * k)
        ox, oy = area[0] + (area[2] - ow) // 2, area[1] + (area[3] - oh) // 2
        label = round(a.label_px * k, 1) if a.label_px else None
        if label is not None and label < MIN_LABEL:
            problems.append(f"segment {i} ({t0:g}-{t1:g} s): a {a.label_px:g} px label shows at {label} px, under {MIN_LABEL}: crop tighter")
        bcx, bcy = px + pw / 2, py + ph / 2          # the box centre must land at the centre of its place on screen
        rec = {"start": t0, "end": t1, "scale_pct": round(100 * k, 2),
               "position": [round(ox + ow / 2 - (bcx - sw / 2) * k, 1), round(oy + oh / 2 - (bcy - sh / 2) * k, 1)],
               "crop_pct": {"left": round(100 * px / sw, 2), "top": round(100 * py / sh, 2),
                            "right": round(100 * (sw - px - pw) / sw, 2), "bottom": round(100 * (sh - py - ph) / sh, 2)},
               "on_screen_box": [ox, oy, ow, oh], "magnification": round(k, 3), "label_px_on_screen": label}
        vf = f"crop={pw}:{ph}:{px}:{py},scale={ow}:{oh}:flags=lanczos,pad={W}:{seam_y}:{ox}:{oy}:black,fps={fps:g},format=yuv420p"
        seg = os.path.join(tmp, f"s{i:02d}.mp4")
        src = ["-loop", "1", "-t", f"{t1 - t0:.3f}", "-i", a.screen] if is_still else ["-ss", f"{a.screen_in + t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", a.screen]
        cmd = ["ffmpeg", "-v", "error", "-y", *src]
        if f.get("ring"):
            rx, ry = f["ring"]
            cx, cy = ox + (rx * sw - px) * k, oy + (ry * sh - py) * k
            rad = int(0.045 * W)
            ring = Image.new("RGBA", (2 * rad + 8, 2 * rad + 8), (0, 0, 0, 0))
            ImageDraw.Draw(ring).ellipse([4, 4, 2 * rad + 4, 2 * rad + 4], outline=a.ring, width=5)
            rp = os.path.join(tmp, f"ring{i:02d}.png"); ring.save(rp)
            rec["ring_centre"] = [round(cx, 1), round(cy, 1)]
            if cx + rad > W - RIGHT_BAND or cy - rad < TOP_BAND:
                problems.append(f"segment {i}: the ring at {rec['ring_centre']} leaves the safe zone")
            cmd += ["-i", rp, "-filter_complex", f"[0:v]{vf}[b];[b][1:v]overlay={int(cx - rad - 4)}:{int(cy - rad - 4)}[v]", "-map", "[v]"]
        else:
            cmd += ["-vf", vf]
        cmd += ["-an", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-t", f"{t1 - t0:.3f}", seg]
        subprocess.run(cmd, check=True)
        segs.append(seg); recs.append(rec)
    recipe = {"sequence": [W, H], "fps": fps, "screen_source": [sw, sh], "seam_y": seam_y if a.face else None,
              "capture_area": list(area), "safe_zone": {"top": TOP_BAND, "right": RIGHT_BAND, "bottom": BOTTOM_BAND},
              "segments": recs, "problems": problems}
    lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    top = os.path.join(tmp, "top.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", top], check=True)
    out_mp4 = a.out + ".mp4"
    if a.face:
        fw, fh, _ = face; pane_h = H - seam_y
        k = max(W / fw, pane_h / fh); fx, fy = (float(v) for v in a.face_focus.split(","))
        vw, vh = W / k, pane_h / k
        x0 = min(max(fx * fw - vw / 2, 0), fw - vw); y0 = min(max(fy * fh - vh / 2, 0), fh - vh)
        recipe["speaker"] = {"scale_pct": round(100 * k, 2), "position": [round(-x0 * k + fw * k / 2, 1), round(seam_y - y0 * k + fh * k / 2, 1)],
                             "crop_pct": {"left": round(100 * x0 / fw, 2), "right": round(100 * (fw - x0 - vw) / fw, 2),
                                          "top": round(100 * y0 / fh, 2), "bottom": round(100 * (fh - y0 - vh) / fh, 2)}}
        fc = (f"[1:v]crop={even(vw)}:{even(vh)}:{int(x0)}:{int(y0)},scale={W}:{pane_h}:flags=lanczos,fps={fps:g},format=yuv420p[f];"
              f"[0:v][f]vstack=inputs=2[v]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", top, "-ss", f"{a.face_in:.3f}", "-t", f"{a.dur:.3f}", "-i", a.face,
                        "-filter_complex", fc, "-map", "[v]", "-map", "1:a?", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast",
                        "-c:a", "aac", "-shortest", out_mp4], check=True)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", top, "-vf", f"pad={W}:{H}:0:0:black", "-c:v", "libx264", "-crf", "17",
                        "-preset", "veryfast", out_mp4], check=True)
    tiles = []
    for rec in recs[:3]:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{(rec['start'] + rec['end']) / 2:.3f}", "-i", out_mp4, "-frames:v", "1",
                              "-vf", "scale=300:534", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) == 300 * 534 * 3:
            tiles.append(Image.frombytes("RGB", (300, 534), raw))
    if tiles:
        sheet = Image.new("RGB", (300 * len(tiles), 534))
        for i, t in enumerate(tiles):
            sheet.paste(t, (300 * i, 0))
        sheet.save(a.out + ".jpg", quality=88)
    json.dump(recipe, open(a.out + ".json", "w"), indent=1)
    return recipe, problems


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--screen", required=True); ap.add_argument("--screen-in", type=float, default=0.0)
    ap.add_argument("--focus", required=True); ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--face"); ap.add_argument("--face-in", type=float, default=0.0); ap.add_argument("--face-focus", default="0.5,0.35")
    ap.add_argument("--seam", type=float, default=0.50); ap.add_argument("--fps", type=float)
    ap.add_argument("--label-px", type=float); ap.add_argument("--ring", default="#3D8BFF"); ap.add_argument("--allow-small", action="store_true")
    ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="screen_focus_")
    try:
        recipe, problems = build(a, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(json.dumps(recipe, indent=1))
    if problems and not a.allow_small:
        print("\n".join("FAIL " + p for p in problems), file=sys.stderr); sys.exit(2)


if __name__ == "__main__":
    main()
