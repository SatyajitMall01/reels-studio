"""Text behind the subject inside the 16:9 window (reel-local v11; scripts/text_behind.py assumes a full 9:16 frame).

1. The shot's window as Premiere shows it (media frames, Rotation -90, Scale, Position from analysis/v11/map_v11_cam.json,
   static: the v11 framing), 1080 x 608.
2. HyperFrames `remove-background` (u2net human segmentation, local) cuts out the person on every frame.
3. The word(s) in the letter's handwriting, cream with the reel's soft glow + shadow, drawn in window coordinates.
4. Overlay alpha = text alpha x (1 - person alpha): a ProRes 4444 overlay for Premiere V5 (1080 x 1920, the window at
   y 606), so V1 and its grade stay untouched and the word sits between the picture and the person.
Also writes <out>_preview.mov (the overlay over a graded render of the shot, for the phone sample) and <out>_strip.png.

Usage (studio root):
  .venv/bin/python -I projects/could-not-go-home-diwali/tools/text_behind_v11.py --shot 02_C048_auto_turn --text "Maa" \
      --size 300 --x 560 --y 120 -o projects/could-not-go-home-diwali/renders/behind/v11_02_maa \
      [--grade projects/could-not-go-home-diwali/renders/tests/v11/grade_C2.mov] [--fade-in 0.24] [--fade-out 0.12]
--x is the text's centre and --y its top, in window pixels (0..1080, 0..608). Multi-line text: "\\n".
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

STUDIO = Path(__file__).resolve().parents[3]
REEL = STUDIO / "projects/could-not-go-home-diwali"
WY0, WH = 606, 608
FPS = 25
FONT = str(STUDIO / "assets/fonts/Kalam-Bold.ttf")   # director picked Kalam (2026-11-15); the sample used Bradley Hand


def window_clip(s, out: Path):
    sc = s["scale"] / 100.0
    W, H = round(3840 * sc), round(2160 * sc)
    x = round(W / 2 - s["pos"][0] * 1080)
    y = round(H / 2 - (s["pos"][1] * 1920 - WY0))
    dur = s["end"] - s["start"]
    vf = f"transpose=2,scale={W}:{H}:flags=lanczos,crop=1080:{WH}:{x}:{y}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['src_in']:.4f}", "-i", str(STUDIO / s["clip"]), "-t", f"{dur:.3f}",
                    "-an", "-vf", vf, "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", str(out)], check=True)


def text_layer(text, size, cx, top, colour=(245, 230, 200)):
    f = ImageFont.truetype(FONT, size)
    rows = text.split("\\n")
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 0.9)
    glow = Image.new("RGBA", (1080, WH), (0, 0, 0, 0)); shadow, txt = glow.copy(), glow.copy()
    g, s, d = ImageDraw.Draw(glow), ImageDraw.Draw(shadow), ImageDraw.Draw(txt)
    y = top
    for r in rows:
        x = cx - f.getlength(r) / 2
        g.text((x, y), r, font=f, fill=(0, 0, 0, 150)); s.text((x + 3, y + 4), r, font=f, fill=(0, 0, 0, 200))
        d.text((x, y), r, font=f, fill=colour + (255,)); y += lh
    out = Image.new("RGBA", (1080, WH), (0, 0, 0, 0))
    out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(28)))
    out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(9)))
    out.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(4)))
    out.alpha_composite(txt)
    return np.asarray(out, np.float32) / 255


def read_rgba(path: Path, n, w, h):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 4)[:n].astype(np.float32) / 255


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", required=True)
    ap.add_argument("--text", required=True)
    ap.add_argument("--size", type=int, default=300)
    ap.add_argument("--x", type=float, default=540)
    ap.add_argument("--y", type=float, default=100)
    ap.add_argument("--map", type=Path, default=REEL / "analysis/v11/map_v11_cam.json")
    ap.add_argument("--grade", type=Path, default=REEL / "renders/tests/v11/grade_C2.mov")
    ap.add_argument("--fade-in", type=float, default=0.24)
    ap.add_argument("--fade-out", type=float, default=0.12)
    ap.add_argument("--wipe", type=float, default=0.0, help="write the text on left to right over this many seconds (v11 review #6)")
    ap.add_argument("-o", "--out", type=Path, required=True)
    a = ap.parse_args()
    s = {r["name"]: r for r in json.loads(a.map.read_text())}[a.shot]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    n = int(round((s["end"] - s["start"]) * FPS))
    with tempfile.TemporaryDirectory(prefix="tb11_") as td:
        td = Path(td)
        window_clip(s, td / "win.mp4")
        r = subprocess.run(["npx", "hyperframes", "remove-background", str(td / "win.mp4"), "-o", str(td / "fg.mov"), "--device", "auto"],
                           capture_output=True, text=True, cwd=td)
        if r.returncode or not (td / "fg.mov").exists():
            sys.exit("remove-background failed:\n" + (r.stdout + r.stderr)[-800:])
        fg = read_rgba(td / "fg.mov", n, 1080, WH)
        T = text_layer(a.text, a.size, a.x, a.y)
        cols = np.where(T[..., 3].max(0) > 0.02)[0]
        x0, x1, feather = float(cols.min()), float(cols.max()), 90.0
        X = np.arange(1080, dtype=np.float32)[None, :]
        print(f"text spans x {x0:.0f}-{x1:.0f} (window px)")
        frames = []
        for i in range(len(fg)):
            t = i / FPS
            k = min(1.0, t / a.fade_in) if a.fade_in > 0 else 1.0
            k *= min(1.0, max(0.0, (n / FPS - t) / a.fade_out)) if a.fade_out > 0 else 1.0
            al = T[..., 3] * (1 - fg[i][..., 3]) * k
            if a.wipe > 0:
                u = min(1.0, t / a.wipe); u = u * u * (3 - 2 * u)
                reveal = x0 - feather + (x1 - x0 + 2 * feather) * u
                al = al * np.clip((reveal - X) / feather, 0, 1)
            fr = np.zeros((1920, 1080, 4), np.float32)
            fr[WY0:WY0 + WH, :, :3] = T[..., :3]
            fr[WY0:WY0 + WH, :, 3] = al
            frames.append((fr * 255 + .5).astype(np.uint8))
        # overlay: ProRes 4444 with alpha
        mov = a.out.with_suffix(".mov")
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1080x1920", "-r", str(FPS),
                              "-i", "-", "-c:v", "prores_ks", "-profile:v", "4", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16", str(mov)],
                             stdin=subprocess.PIPE)
        for fr in frames:
            p.stdin.write(fr.tobytes())
        p.stdin.close(); p.wait()
        # preview over the graded render of this shot
        prev = a.out.parent / (a.out.name + "_preview.mov")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['start']:.3f}", "-t", f"{n / FPS:.3f}", "-i", str(a.grade), "-i", str(mov),
                        "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto", "-c:v", "prores_ks", "-profile:v", "3", str(prev)], check=True)
        strip = a.out.parent / (a.out.name + "_strip.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(prev), "-vf", f"crop=1080:{WH}:0:{WY0},fps={4 * FPS / n},scale=540:304,tile=4x1",
                        "-frames:v", "1", str(strip)], check=True)
    print(f"overlay {mov}\npreview {prev}\nstrip {strip}")


if __name__ == "__main__":
    main()
