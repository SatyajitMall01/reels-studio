#!/usr/bin/env python3
"""Preview of a "rapid shutter" burst: several shots, each dropping in from the top over the one before, a few frames apart.

Prototype from creator study 01, for the director to SEE the move on their own footage before it is ever put on a
brief's effect list. The creator's recipe: clips of 10 frames, each one a track higher and 4 frames later than the
last, sliding from one frame-height above to rest over 4 frames, eased in, with motion blur; a shutter sound on each
drop. 9 shots take 42 frames.

This is a designed move and a burst (4 or more cuts inside 2 s): it breaks the restraint default unless the brief lists
it, and it is the kind of flicker the director called "glitchy" on earlier reels (effects-playbook section 0).
Nothing here puts it in a reel.

  burst_slide.py --shots <clip>[@<s>] <clip>[@<s>] ... -o out.mp4 [--fps N] [--hold 10] [--step 4] [--slide 4] [--sheet out.jpg]
A shot without @<s> starts at 0 s. The frame rate is the first shot's own unless --fps is given: the frame counts
(hold, step, slide) are frames at that rate, so the burst is shorter at 30 fps than at 24.
Writes out.mp4 (1080x1920, silent). With --sheet it also writes every 2nd frame of the burst as one picture.
Motion blur is real: positions are rendered at 4x the frame rate and averaged (a 360-degree shutter on the slide only).
"""
from __future__ import annotations

import argparse, os, subprocess, sys

W, H, OVER = 1080, 1920, 4


def fps_of(path: str) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate,r_frame_rate",
                        "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().replace("\n", ",")
    for part in r.split(","):
        if "/" in part:
            n, d = part.split("/")
            if float(d or 0) > 0 and float(n) > 0:
                return round(float(n) / float(d), 3)
    sys.exit(f"can't read a frame rate from {path}: pass --fps")


def split_shot(s: str):
    """<clip>@<seconds>, or a bare path (a path may itself contain '@': only a numeric tail counts)."""
    path, sep, t = s.rpartition("@")
    if sep:
        try:
            return path, float(t)
        except ValueError:
            pass
    return s, 0.0


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--shots", nargs="+", required=True); ap.add_argument("-o", "--out", required=True)
ap.add_argument("--fps", type=float); ap.add_argument("--hold", type=int, default=10)
ap.add_argument("--step", type=int, default=4); ap.add_argument("--slide", type=int, default=4); ap.add_argument("--sheet")
a = ap.parse_args()
shots = [split_shot(s) for s in a.shots]
for p, _ in shots:
    if not os.path.exists(p):
        sys.exit(f"no such file: {p}")
fps = a.fps or fps_of(shots[0][0])
n = len(shots); total = (a.step * (n - 1) + a.hold) / fps
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={fps * OVER:g}:d={total:.4f}"]
for path, t in shots:
    cmd += ["-ss", f"{t:.3f}", "-t", f"{a.hold / fps + 0.2:.3f}", "-i", path]
fc, last = [], "0:v"
for i in range(n):
    t0 = i * a.step / fps; d = a.slide / fps
    fc.append(f"[{i + 1}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={fps * OVER:g},"
              f"trim=duration={a.hold / fps:.4f},setpts=PTS-STARTPTS+{t0:.4f}/TB,format=yuv420p[v{i}]")
    fc.append(f"[{last}][v{i}]overlay=x=0:y='-H*(1-pow(min(1\\,max(0\\,(t-{t0:.4f})/{d:.4f}))\\,2))':eof_action=pass[o{i}]")
    last = f"o{i}"
fc.append(f"[{last}]tmix=frames={OVER},fps={fps:g},format=yuv420p[v]")
cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-t", f"{total:.4f}", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", a.out]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode:
    sys.exit(r.stderr[-800:])
frames = int(round(total * fps))
if a.sheet:
    from PIL import Image
    picks = list(range(0, frames, 2))[:21]; tw, th = 128, 228
    sheet = Image.new("RGB", (tw * 7, th * ((len(picks) + 6) // 7)))
    for k, f in enumerate(picks):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{f / fps:.4f}", "-i", a.out, "-frames:v", "1", "-vf", f"scale={tw}:{th}",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) == tw * th * 3:
            sheet.paste(Image.frombytes("RGB", (tw, th), raw), ((k % 7) * tw, (k // 7) * th))
    sheet.save(a.sheet, quality=85)
burst = "a burst by the studio's own count (4 or more cuts inside 2 s)" if n - 1 >= 4 and total <= 2 else "not a burst by the studio's count"
print(f"{n} shots, {frames} frames, {total:.2f} s at {fps:g} fps ({'given' if a.fps else 'from the first shot'}); {n - 1} cuts inside {total:.2f} s: {burst}")
