#!/usr/bin/env python3
"""Reel-local (men-sit-alone v5c): four designed cover options from graded v5c frames (1080×1920, lanczos from the
4K master, renders/cover/frames/f_<t>.png), in the reel's title type (Baskerville), plus a review sheet showing each
cover full, its 3:4 profile-grid crop (y 240–1680), and the four side by side at grid size.

  A  "alone" set behind the jetty silhouette (Vision person matte, tools/person_matte.swift), Howrah bridge, sun
  B  six men sitting alone, a 2×3 contact sheet under the title
  C  the eye close-up with the phone in the iris, title over the brow
  D  the still man in the rush (long exposure), title over a darkened top

Usage (reel folder): ../../.venv/bin/python tools/cover_v5c.py
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = Path(__file__).resolve().parents[1]
FR = R / "renders/cover/frames"; OUT = R / "renders/cover"
BASK = "/System/Library/Fonts/Supplemental/Baskerville.ttc"
W, H = 1080, 1920
CREAM = (246, 238, 222)
GRID = (0, 240, 1080, 1680)  # the profile grid's 3:4 crop


def font(size, face=0):
    return ImageFont.truetype(BASK, size, index=face)


def frame(t):
    return Image.open(FR / f"f_{t}.png").convert("RGB")


def text_layer(lines, centre_y, size, face=0, track=0, fill=CREAM, shadow=170, blur=10, lead=1.18):
    """Centred lines on a transparent layer, with a soft drop shadow. Returns RGBA."""
    f = font(size, face); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay); ds = ImageDraw.Draw(sh); lh = size * lead; y0 = centre_y - lh * len(lines) / 2
    for i, l in enumerate(lines):
        widths = [d.textlength(c, font=f) for c in l]; tw = sum(widths) + track * (len(l) - 1); x = (W - tw) / 2; y = y0 + i * lh
        for c, cw in zip(l, widths):
            ds.text((x + 3, y + 5), c, font=f, fill=(0, 0, 0, shadow)); d.text((x, y), c, font=f, fill=fill + (255,)); x += cw + track
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(sh, lay)


def vgrad(img, y0, y1, a0, a1):
    """Darken img between rows y0..y1, alpha a0 → a1 (0..1)."""
    a = np.zeros((H, 1), np.float32); ys = np.arange(H)
    t = np.clip((ys - y0) / max(1, y1 - y0), 0, 1); a[:, 0] = np.where((ys >= y0) & (ys <= y1), a0 + (a1 - a0) * t, 0)
    x = np.asarray(img).astype(np.float32) * (1 - a[..., None])
    return Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))


def cover_a():
    base = frame("19.8"); m = Image.open(R / "renders/cover/matte/f_19.8.png").convert("L")
    # keep only the man above the rail line for the occlusion (the matte also takes the shadow and rail)
    m = m.filter(ImageFilter.GaussianBlur(1.2))
    img = base.convert("RGBA")
    word = text_layer(["alone"], 800, 330, face=2, fill=CREAM, shadow=150, blur=14)
    small = text_layer(["MEN AND THEIR OBSESSION", "WITH SITTING"], 470, 46, face=0, track=7, shadow=190, blur=8, lead=1.45)
    img = Image.alpha_composite(img, word)
    man = base.convert("RGBA"); man.putalpha(m)
    img = Image.alpha_composite(img, man)
    img = Image.alpha_composite(img, small)
    return img.convert("RGB")


def cover_b():
    img = Image.new("RGB", (W, H), (12, 11, 10)); d = ImageDraw.Draw(img)
    # title band inside the grid crop
    t = text_layer(["Men and their obsession", "with sitting alone"], 385, 66, face=0, shadow=0, blur=1)
    img = Image.alpha_composite(img.convert("RGBA"), t).convert("RGB")
    # six men, each cropped around him (x0, y0 of a 1080-frame crop of the tile's aspect)
    picks = [("3.86", 580, 1130), ("5.0", 512, 1070), ("7.5", 568, 990), ("13.0", 696, 1006), ("15.6", 540, 950), ("22.6", 528, 1106)]
    tw, th, g = 342, 566, 12; x0 = (W - 3 * tw - 2 * g) // 2; ytop = 520
    pos = [(x0 + (k % 3) * (tw + g), ytop + (k // 3) * (th + g)) for k in range(6)]
    for k, (t_, cx, cy) in enumerate(picks):
        f = frame(t_); cw = 600; ch = int(cw * th / tw)
        x = int(np.clip(cx - cw / 2, 0, W - cw)); y = int(np.clip(cy - ch / 2, 0, H - ch))
        img.paste(f.crop((x, y, x + cw, y + ch)).resize((tw, th), Image.LANCZOS), pos[k])
    # small frame numbers, contact-sheet feel
    fn = font(22, 0)
    for k in range(6):
        d.text((pos[k][0] + 8, pos[k][1] + th - 30), f"{k + 1:02d}", font=fn, fill=(230, 222, 205))
    return img


def cover_c():
    base = vgrad(frame("10.6"), 0, 780, 0.66, 0.0)
    t = text_layer(["Men and their obsession", "with sitting alone"], 420, 72, face=0, shadow=200, blur=10)
    return Image.alpha_composite(base.convert("RGBA"), t).convert("RGB")


def cover_d():
    base = vgrad(frame("22.6"), 0, 860, 0.80, 0.0)
    t1 = text_layer(["Men and their obsession", "with sitting alone"], 470, 70, face=0, shadow=210, blur=10)
    return Image.alpha_composite(base.convert("RGBA"), t1).convert("RGB")


def sheet(covers):
    pw, ph = 360, 640; gw = 300; gh = 400
    im = Image.new("RGB", (len(covers) * (pw + 20) + 20, ph + gh + 110), (20, 20, 20)); d = ImageDraw.Draw(im)
    for k, (name, c) in enumerate(covers):
        x = 20 + k * (pw + 20); im.paste(c.resize((pw, ph), Image.LANCZOS), (x, 40)); d.text((x + 4, 14), f"{name}  (full 9:16)", fill=(255, 230, 120))
        g = c.crop(GRID).resize((gw, gh), Image.LANCZOS); im.paste(g, (x + (pw - gw) // 2, ph + 90)); d.text((x + 4, ph + 66), "profile grid (3:4)", fill=(200, 200, 200))
    return im


if __name__ == "__main__":
    cs = [("A", cover_a()), ("B", cover_b()), ("C", cover_c()), ("D", cover_d())]
    for n, c in cs: c.save(OUT / f"cover_{n}.png"); c.save(OUT / f"cover_{n}.jpg", quality=95)
    sheet(cs).save(OUT / "cover_options.jpg", quality=92); print("wrote", OUT / "cover_options.jpg")
