"""v11 Checkpoint 1 phone samples (reel-local, 2026-11-15): one 9:16 file, each device labelled on screen.

Segments (each starts with a 1.2 s label card, then plays):
  1 grade   A/B stacked: top = v10d as posted, bottom = v11 grade (camera exposure, night black point, no look, no push)
            on 01 auto, 08 cook, 14 paan look, 12 diya
  2 denoise A/B stacked: top = v11 grade (camera), bottom = + light AE Remove Grain, on 08, 14, 15
  3 opening as it would play: 01-03 in the v11 grade + L1 written on in handwriting + "Maa" behind the driver on 02
  4 18 with "Agle saal, pakka." behind the car-washer, played twice
  5 end card written on and signed: without glow, then with glow
  6 diya 12 A/B stacked: top = as is, bottom = + AE glow (only if renders/ae/v11_12_diya_glow.mov exists)
Writes renders/previews/could-not-go-home-diwali_v11_samples.mov (ProRes) for encode_master.py --phone.
Usage (studio root): .venv/bin/python -I projects/could-not-go-home-diwali/tools/samples_v11.py
"""
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

STUDIO = Path(__file__).resolve().parents[3]
REEL = STUDIO / "projects/could-not-go-home-diwali"
V10D = REEL / "renders/masters/could-not-go-home-diwali_v10d_master.mov"
C2 = REEL / "renders/tests/v11/grade_C2.mov"
OV = REEL / "renders/overlays/v11"
SCR = Path("/private/tmp/claude-503/-Users-SATYAJIT-MALL-Documents-reels-studio/114de165-7fbf-4fe6-a105-cb0afdbb840c/scratchpad")
SHOTS = {"01": (0.0, 1.56), "02": (1.56, 3.12), "08": (11.04, 12.64), "12": (17.04, 20.56), "14": (22.16, 23.76),
         "15": (23.76, 25.36), "18": (26.92, 28.52)}
F_B = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 40)
F_S = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 34)
ENC = ["-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", "-r", "25", "-an"]


def png(path, lines, top=300):
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = top
    for i, t in enumerate(lines):
        f = F_B if i == 0 else F_S
        d.text((70, y), t, font=f, fill=(245, 230, 200, 255) if i == 0 else (225, 225, 225, 255)); y += 58 if i == 0 else 48
    im.save(path)
    return path


def run(args):
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + args, check=True)


def card(td, name, lines, dur=1.6):
    p = png(td / f"{name}.png", lines, 760)
    out = td / f"{name}.mov"
    run(["-f", "lavfi", "-i", f"color=black:s=1080x1920:r=25:d={dur}", "-i", str(p), "-filter_complex", "[0][1]overlay=0:0",
         "-t", str(dur)] + ENC + [str(out)])
    return out


def stacked(td, name, top_src, bot_src, spans, lab_top, lab_bot):
    """A/B: top window y 330-938, bottom 1050-1658; spans = [(t0,t1) or (path_top, path_bot, t0, t1)]."""
    parts = []
    lab = png(td / f"{name}_lab.png", [lab_top], 262)
    ImageDraw.Draw(Image.open(lab))  # keep PIL happy
    labb = png(td / f"{name}_labb.png", [lab_bot], 982)
    for k, sp in enumerate(spans):
        if len(sp) == 2:
            a, b, t0, t1 = top_src, bot_src, sp[0], sp[1]
            fa = f"[0:v]crop=1080:608:0:606[a]"
            fb = f"[1:v]crop=1080:608:0:606[b]"
            ia = ["-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", str(a), "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", str(b)]
        else:
            a, b, t0, t1 = sp
            fa, fb = "[0:v]scale=1080:608[a]", "[1:v]scale=1080:608[b]"
            ia = ["-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", str(a), "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", str(b)]
        out = td / f"{name}_{k}.mov"
        run(ia + ["-f", "lavfi", "-i", "color=black:s=1080x1920:r=25", "-i", str(lab), "-i", str(labb), "-filter_complex",
                  f"{fa};{fb};[2:v][a]overlay=0:330:shortest=1[x];[x][b]overlay=0:1050[y];[y][3]overlay=0:0[z];[z][4]overlay=0:0",
                  "-t", f"{t1 - t0:.3f}"] + ENC + [str(out)])
        parts.append(out)
    return parts


def main():
    REEL.joinpath("renders/previews").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="smp11_") as td:
        td = Path(td)
        seq = []
        # 1 grade
        seq.append(card(td, "c1", ["1  Grade", "top: v10d as posted (roti look, lifts)", "bottom: v11 camera exposure, night black point,",
                                   "no look, no push. Shots 01, 08, 14, 12"]))
        seq += stacked(td, "g", V10D, C2, [SHOTS["01"], SHOTS["08"], SHOTS["14"], SHOTS["12"]], "v10d as posted", "v11 grade")
        # 2 denoise
        seq.append(card(td, "c2", ["2  Light denoise (After Effects)", "top: v11 grade (camera grain)", "bottom: + Remove Grain 0.6, 2 passes",
                                   "08 cook, 14 paan look, 15 ice-cream server"]))
        dn = [(SCR / f"w_{k}_orig.mov", SCR / f"w_{k}_dn.mov", 0.0, 1.6) for k in ("08", "14", "15")]
        seq += stacked(td, "d", None, None, dn, "camera grain", "light denoise")
        # 3 opening with write-on + Maa
        seq.append(card(td, "c3", ["3  Opening as it would play", "line 1 written on in handwriting (Bradley Hand)",
                                   "+ \"Maa\" behind the driver on shot 02"]))
        op = td / "open.mov"
        run(["-ss", "0", "-t", "4.68", "-i", str(C2), "-itsoffset", "0.2", "-i", str(OV / "v11_L1_writeon_sample.mov"),
             "-itsoffset", "1.56", "-i", str(REEL / "renders/behind/v11_02_maa.mov"), "-filter_complex",
             "[0:v][2:v]overlay=0:0:eof_action=pass[x];[x][1:v]overlay=0:0:eof_action=pass", "-t", "4.68"] + ENC + [str(op)])
        seq.append(op)
        # 4 shot 18
        seq.append(card(td, "c4", ["4  \"Agle saal, pakka.\" behind the car-washer", "shot 18, played twice"]))
        s18 = td / "s18.mov"
        run(["-i", str(REEL / "renders/behind/v11_18_pakka_preview.mov"), "-vf", "loop=1:40:0"] + ENC + [str(s18)])
        seq.append(s18)
        # 5 end card
        seq.append(card(td, "c5", ["5  End card written on and signed", "first without glow, then with a soft glow"]))
        for v in ("noglow", "glow"):
            e = td / f"e_{v}.mov"
            run(["-f", "lavfi", "-i", "color=black:s=1080x1920:r=25:d=2.2", "-i", str(OV / f"v11_endcard_sample_{v}.mov"),
                 "-filter_complex", "[0][1]overlay=0:0", "-t", "2.2"] + ENC + [str(e)])
            seq.append(e)
        # 6 diya glow
        g = REEL / "renders/ae/v11_12_diya_glow.mov"
        if g.exists():
            seq.append(card(td, "c6", ["6  Diya: After Effects glow", "top: as is   bottom: + soft glow on the flame (threshold 92, 0.15)"]))
            seq += stacked(td, "gl", None, None, [(REEL / "renders/v10/12_S32_diya_tw50_hand.mov", g, 0.0, 3.52)], "as is", "+ glow")
        lst = td / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in seq))
        out = REEL / "renders/previews/could-not-go-home-diwali_v11_samples.mov"
        run(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)])
    print(out)


if __name__ == "__main__":
    main()
