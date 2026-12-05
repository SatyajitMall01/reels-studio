#!/usr/bin/env python3
"""shadi-embarrassment: build the cut ("[GROOM] — The Untold Story") end to end, offline.

Picture: 1920x1080, 30 fps, a 2.39:1 scope picture (1920x804) between black bars. Photos sit as archival prints on a dark
backdrop (never upscaled past their own pixels) or fill the frame when the source is big enough; every shot carries a slow
camera push; real clips and LTX shots play inside their prints. Grade: Adobe's own "Fuji F125 Kodak 2393" .cube (the
Premiere preset the V3 look will use) blended at 40 %, plus a light vignette. Type in the bars (Didot), dips to black
between chapters, one long dissolve (the 2015 -> today double exposure). Sound: the finished VO, the clips' own sound,
score A (Five Armies) with three planned drop-outs and a fade at the turn, score B (Quiet Raga) from the turn, music
ducked under the voice by a sidechain, mixed to -14 LUFS / -1 dBTP.

Usage: .venv/bin/python projects/shadi-embarrassment/tools/build_reel.py --vo audio/vo/v2/finished --name shadi_v1
Writes renders/exports/<name>.mp4, analysis/<name>_edl.json, analysis/map_<name>.json, renders/build/<name>/ (shots).
"""
import argparse, json, math, subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
# Names and film lines live in a git-ignored file, so this public repo never carries them.
_PRIVATE = REEL / "analysis/private_names.json"
PRIV = json.loads(_PRIVATE.read_text(encoding="utf-8")) if _PRIVATE.exists() else {}
GROOM = PRIV.get("groom", "[GROOM]")
GROOM_DEVA = PRIV.get("groom_deva", GROOM)
TAGLINE_V1 = PRIV.get("tagline_v1", "")
A = REEL / "raw/album"
LTX = REEL / "renders/ai/ltx"
SCN = REEL / "renders/ai/scenes"
W, H, PH, FPS = 1920, 1080, 960, 24        # v2: 2:1 picture, 24 fps (the AI scenes' rate)
BAR = (H - PH) // 2
LUT = "/Applications/Adobe Premiere Pro 2026/Adobe Premiere Pro 2026.app/Contents/Lumetri/LUTs/Creative/Fuji F125 Kodak 2393 (by Adobe).cube"
LOOK_K = 0.40
MUSIC_A = ROOT / "assets/music/kevin-macleod-five-armies-ccby3.mp3"
MUSIC_B = ROOT / "assets/music/nimisha-shankar-quiet-raga-ccby4.ogg"
SUP = "/System/Library/Fonts/Supplemental/"
DIDOT = SUP + "Didot.ttc"
DEVA = "/System/Library/Fonts/Kohinoor.ttc"

P = {  # album number -> file
    1: "IMG_20151022_202214.jpg", 2: "IMG-20170903-WA0024.jpg", 3: "P_20171014_194831_vHDR_On.jpg",
    4: "IMG-20180309-WA0000.jpg", 6: "IMG_20180416_233732.jpg", 10: "20180929_020541.jpg", 13: "IMG-20190531-WA0035.jpg",
    12: "P_20190301_213532_vHDR_On.jpg", 14: "IMG_20200308_130539.jpg", 16: "IMG-20200327-WA0010.jpg", 20: "IMG-20210425-WA0018.jpg", 21: "IMG-20210425-WA0019.jpg",
    22: "IMG-20210425-WA0020.jpg", 23: "IMG-20210425-WA0021.jpg", 31: "IMG-20240224-WA0005.jpg", 34: "IMG-20241116-WA0009.jpg",
    36: "IMG20241225213104.jpg", 37: "IMG20241225214529.jpg", 40: "IMG20250516222023.jpg", 41: "IMG20251108182316.jpg", 43: "IMG-20261018-WA0023.jpg",
    45: "IMG-20261204-WA0100.jpg", 46: "IMG-20261204-WA0099.jpg", 47: "IMG-20261204-WA0098.jpg",
}
CLIP26, CLIP27, CLIP29 = A / "61c9c431363a4bd79a92958b3378be17.mov", A / "fd1b10af0a444f06a13f1c91e9b71f7b.mov", A / "VID20230506202505.mp4"


STORY = (0.0, 0.075, 1.0, 0.80)        # Instagram story screenshot: the picture and its caption, no handle bar or nav bar
STAGE = (0.0, 0.08, 1.0, 0.6425)       # #29 stand-up, 1080x1920 -> 1:1 on him (v2; the Buddha painting is in it)
PERF = (0.10, 0.12, 0.74, 0.62)        # #29 waist-up, 691x960: fills the picture height at 1:1, no painting (v3)
AUDIENCE = (0.0, 0.52, 1.0, 1.0)       # #29: the audience on the floor


def ph(n, **kw): return {"kind": "photo", "n": n, **kw}
def sc(sid, **kw): return {"kind": "scene", "id": sid, "z": kw.pop("z", (1.0, 1.02)), **kw}
def ltx(file, still, **kw): return {"kind": "ltx", "file": str(LTX / file), "still": still, **kw}
def clip(path, t0, t1, **kw): return {"kind": "clip", "file": str(path), "in": t0, "out": t1, **kw}


# beats: vo line (or None), pre/post seconds, shots (weights split the beat; "dur" fixes a shot), chapter/year labels,
# "dip": dip to black into this beat, "drop": music A drop-out over the VO line
PLAN = [
    {"id": "cold", "vo": "01_cold", "pre": 0.6, "post": 0.5, "shots": [{"kind": "black"}]},
    {"id": "title", "vo": None, "dur": 3.4, "shots": [{"kind": "title"}], "music_a": True},
    # v2 (director, 2026-12-05: "I want proper 2 minutes of AI video … every photo referenced to create a scene"):
    # every photo is a full-frame LTX scene (tools/scenes.py); the three real videos stay real, shown vertical over a
    # blurred fill. Family-safe picks only (no drinks, bong or beer label). Scenes play from their start; a slot longer
    # than its scene holds the last frame.
    {"id": "intro", "vo": "02_intro", "pre": 0.3, "post": 0.7, "dip": True, "shots": [sc("s41")]},
    {"id": "begin", "vo": "03_begin", "pre": 0.5, "post": 0.6, "dip": True, "chapter": "CHAPTER ONE  ·  THE BEGINNING", "year": "2017",
     "shots": [sc("s03", lead_s=0.6)]},
    {"id": "sleep1", "vo": "04_sleep1", "pre": 0.4, "post": 0.4, "dip": True, "chapter": "CHAPTER TWO  ·  THE SLEEPER",
     "shots": [sc("s04")]},
    {"id": "sleep2", "vo": "05_sleep2", "pre": 0.2, "post": 0.6, "drop": True, "shots": [sc("s28")]},
    {"id": "style1", "vo": "06_style1", "pre": 0.4, "post": 0.3, "dip": True, "chapter": "CHAPTER THREE  ·  THE STYLE ICON",
     "shots": [sc("s14")]},
    {"id": "style2", "vo": "07_style2", "pre": 0.1, "post": 0.2, "shots": [sc("s36", max_s=3.2, lead_s=0.4)]},
    {"id": "fav", "vo": "08_fav", "pre": 0.1, "post": 0.7, "drop": True, "shots": [sc("s47")]},
    {"id": "actor1", "vo": "09_actor1", "pre": 0.4, "post": 0.2, "dip": True, "chapter": "CHAPTER FOUR  ·  THE ACTOR", "year": "2021",
     "shots": [sc("s20")]},
    {"id": "actor2", "vo": "10_actor2", "pre": 0.1, "post": 0.7, "drop": True, "shots": [sc("s23b", max_s=4.1, lead_s=0.5)]},
    {"id": "dance1", "vo": "11_dance1", "pre": 0.4, "post": 0.1, "dip": True, "chapter": "CHAPTER FIVE  ·  THE DANCER",
     "shots": [sc("s05", from_s=0.6)]},
    {"id": "dance_clips", "vo": None, "shots": [clip(CLIP26, 0.0, 1.7, audio=1.0, card_h=0.92), clip(CLIP27, 0.0, 1.2, audio=1.0, card_h=0.92)], "music_out": True},
    {"id": "dance2", "vo": "12_dance2", "pre": 0.3, "post": 0.6,
     "shots": [clip(CLIP26, 2.45, 3.8, crop=(0.25, 0.2, 1.0, 0.75), card_h=0.92), sc("s42", w=1.0, from_s=0.5)]},
    {"id": "comic1", "vo": "13_comic1", "pre": 0.4, "post": 0.2, "dip": True, "chapter": "CHAPTER SIX  ·  THE COMEDIAN",
     "shots": [clip(CLIP29, 40.0, 43.5, crop=PERF, card_h=0.96)]},
    {"id": "comic_clip", "vo": None, "music_out": True, "shots": [clip(CLIP29, 105.3, 112.6, audio=3.0, crop=PERF, card_h=0.96)]},
    {"id": "comic2", "vo": "14_comic2", "pre": 0.2, "post": 0.6, "shots": [clip(CLIP29, 20.0, 24.6, crop=AUDIENCE, card_h=0.92)]},
    {"id": "turn1", "vo": "15_turn1", "pre": 0.6, "post": 0.8, "dip": True, "music_a_fade": True,
     "shots": [{"kind": "black", "dur": 1.0}, sc("s01", w=1.0, z=(1.03, 1.0))]},
    {"id": "turn2", "vo": "16_turn2", "pre": 0.2, "post": 0.4, "music_b": True,
     "shots": [sc("s46b", w=1.0, dissolve_from="s01", dissolve_s=1.2), sc("s07b", w=1.0, max_s=2.1, lead_s=0.5)]},
    {"id": "turn3", "vo": "17_turn3", "pre": 0.2, "post": 0.6, "shots": [sc("s34b")]},
    {"id": "fin1", "vo": "18_fin1", "pre": 0.4, "post": 0.3, "dip": True, "shots": [sc("s43")]},
    {"id": "fin2", "vo": "19_fin2", "pre": 0.2, "post": 0.3, "shots": [sc("s40b", w=0.65), sc("s41", w=0.35, from_s=2.5)]},
    {"id": "fin3", "vo": "20_fin3", "pre": 0.3, "post": 1.6, "dip": True, "shots": [{"kind": "endcard"}]},
    {"id": "credits", "vo": None, "dur": 4.2, "shots": [{"kind": "credits"}]},
]
DROP_PAD = 0.25


def clause_onsets(vo_dir, vo_id, pre):
    """Clause onsets in a finished VO line, in seconds from the beat start: word starts after a gap of 0.12 s or more."""
    f = vo_dir / "asr_words" / "transcripts" / f"{vo_id}.json"
    if not f.exists():
        return []
    ws = [w for w in json.load(open(f))["words"] if str(w.get("text", w.get("word", ""))).strip()]
    out = []
    for i, w in enumerate(ws):
        if i > 0 and w["start"] - ws[i - 1]["end"] >= 0.12:
            out.append(pre + w["start"])
    return out


def wav_dur(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def video_frames(path, t0=None, t1=None, n_max=None, native=False, crop=None):
    """Decode a clip to RGB frames at 30 fps (CFR), with its rotation applied by ffmpeg."""
    import io
    args = ["ffmpeg", "-v", "error"]
    if t0 is not None: args += ["-ss", f"{t0:.3f}"]
    args += ["-i", str(path)]
    if t1 is not None: args += ["-t", f"{t1 - (t0 or 0):.3f}"]
    png = subprocess.run(args + ["-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    w, h = Image.open(io.BytesIO(png)).size                                      # size after ffmpeg's auto-rotation
    vf = ["-vf", f"fps={FPS}"] if not native else []
    raw = subprocess.run(args + vf + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    frames = [Image.frombuffer("RGB", (w, h), raw[i * w * h * 3:(i + 1) * w * h * 3], "raw", "RGB", 0, 1).copy() for i in range(n)]
    if native:                                                                   # LTX padded 24 fps motion to 30: drop the repeats
        keep = [frames[0]]
        prev = np.asarray(frames[0].convert("L"), np.float32)
        for f in frames[1:]:
            cur = np.asarray(f.convert("L"), np.float32)
            if np.abs(cur - prev).mean() > 0.35:
                keep.append(f)
            prev = cur
        frames = keep
    if crop:
        x0, y0, x1, y1 = crop
        frames = [f.crop((int(f.width * x0), int(f.height * y0), int(f.width * x1), int(f.height * y1))) for f in frames]
    return frames[:n_max] if n_max else frames


def primary_params(im, strength=0.35, target=0.43, night=False):
    """Gentle per-shot primary, measured once per shot so a clip never flickers: partial grey-world white balance and,
    only for an underexposed day picture, a lift toward the shared midpoint. Bright pictures keep their file exposure;
    night pictures keep theirs too (effects-playbook §A0)."""
    a = (np.asarray(im.convert("RGB").resize((256, max(1, round(256 * im.height / im.width))))).astype(np.float32) / 255.0) ** 2.2
    means = a.reshape(-1, 3).mean(0); g = means.mean()
    gains = (g / np.maximum(means, 1e-4)) ** (0.15 if night else strength)
    lin = a * gains
    med = float(np.median((0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]) ** (1 / 2.2)))
    ev = 0.0
    if not night and 0.05 < med < target:
        ev = float(np.clip(math.log2(target / med) * 2.2, 0.0, 0.30)) * 0.6
    return gains * (2 ** ev)


def apply_primary(im, gains):
    lin = (np.asarray(im.convert("RGB")).astype(np.float32) / 255.0) ** 2.2 * gains
    return Image.fromarray((np.clip(lin, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8))


def primary(im, strength=0.35, target=0.43, night=False):
    return apply_primary(im, primary_params(im, strength, target, night))


def backdrop():
    y, x = np.mgrid[0:PH, 0:W]
    r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - PH * 0.46) / (PH * 0.9)) ** 2)
    v = np.clip(1 - r, 0, 1) ** 1.6
    base = np.array([8, 7, 7], np.float32); hi = np.array([52, 45, 39], np.float32)
    img = base + (hi - base) * v[..., None]
    return Image.fromarray(img.astype(np.uint8))


BACK = None


MAX_UP = 1.4                     # a print may be scaled up at most this much (plain Lanczos, no AI upscaling)
BG_PAD = 1.18                    # the blurred background is rendered larger than the frame so it can drift and push


def make_card(im, max_h=int(PH * 0.84), max_w=1500):
    """The print: borderless, at most MAX_UP of its own pixels, with a 2 px dark edge."""
    s = min(max_h / im.height, max_w / im.width, MAX_UP)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    card = Image.new("RGB", (im.width + 4, im.height + 4), (12, 10, 9)); card.paste(im, (2, 2))
    return card


def make_bg(im, gain=0.46):
    """The photo's own colour behind the print: cover-scaled, heavily blurred, darkened and a little desaturated."""
    bw, bh = round(W * BG_PAD), round(PH * BG_PAD)
    s = max(bw / im.width, bh / im.height)
    small = im.resize((max(1, round(im.width * s / 4)), max(1, round(im.height * s / 4))), Image.BILINEAR)
    small = small.filter(ImageFilter.GaussianBlur(10))
    bg = small.resize((max(bw, round(im.width * s)), max(bh, round(im.height * s))), Image.BICUBIC)
    x = (bg.width - bw) // 2; y = (bg.height - bh) // 2; bg = bg.crop((x, y, x + bw, y + bh))
    a = np.asarray(bg).astype(np.float32)
    grey = a.mean(axis=2, keepdims=True); a = (grey + (a - grey) * 0.75) * gain
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def shadow_for(card):
    pad = 40
    sh = Image.new("L", (card.width + 2 * pad, card.height + 2 * pad), 0)
    ImageDraw.Draw(sh).rectangle([pad, pad, pad + card.width, pad + card.height], fill=190)
    return sh.filter(ImageFilter.GaussianBlur(22)), pad


def layered(bg, card, t, zb=(1.0, 1.035), zc=(1.0, 1.06), drift=0.0, shadow=None):
    """One frame: the background pushes slowly (zb) and drifts sideways; the print pushes faster (zc): parallax."""
    e = t * t * (3 - 2 * t) * 0.35 + t * 0.65                                    # a gentle ease, mostly linear
    z = zb[0] + (zb[1] - zb[0]) * e
    a = 1 / z
    ox = (bg.width - W * a) / 2 + drift * (e - 0.5) * a; oy = (bg.height - PH * a) / 2
    frame = bg.transform((W, PH), Image.AFFINE, (a, 0, ox, 0, a, oy), resample=Image.BILINEAR)
    zc_t = zc[0] + (zc[1] - zc[0]) * e
    cwz, chz = max(1, round(card.width * zc_t)), max(1, round(card.height * zc_t))
    c = card.resize((cwz, chz), Image.BICUBIC)
    x = (W - cwz) // 2; y = (PH - chz) // 2
    if shadow is not None:
        sh, pad = shadow
        shz = sh.resize((max(1, round(sh.width * zc_t)), max(1, round(sh.height * zc_t))), Image.BILINEAR)
        dark = Image.new("RGB", shz.size, (0, 0, 0))
        frame.paste(dark, (x - round(pad * zc_t) + 8, y - round(pad * zc_t) + 14), shz)
    frame.paste(c, (x, y))
    return frame


def fill(im, focus=(0.5, 0.5)):
    s = max(W / im.width, PH / im.height)
    if s > 1.0:
        return None                                                              # too small to fill without upscaling
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - W) * focus[0]); y = int((im.height - PH) * focus[1])
    return im.crop((x, y, x + W, y + PH))


def fit_full(im):
    """A full-frame scene: scale to the frame width, centre-crop to the picture height."""
    s = W / im.width
    im = im.resize((W, max(PH, round(im.height * s))), Image.LANCZOS)
    y = (im.height - PH) // 2
    return im.crop((0, y, W, y + PH))


def zoom(frame, z, cx=0.5, cy=0.5):
    if abs(z - 1.0) < 1e-4:
        return frame
    # affine: output pixel (u,v) samples input at centre + (u - centre)/z
    a = 1 / z; c0 = W * cx * (1 - a); f0 = PH * cy * (1 - a)
    return frame.transform((W, PH), Image.AFFINE, (a, 0, c0, 0, a, f0), resample=Image.BICUBIC)


def load_photo(n, crop=None):
    im = ImageOps.exif_transpose(Image.open(A / P[n])).convert("RGB")
    if n == 46:
        im = im.rotate(180)
    if crop:
        x0, y0, x1, y1 = crop; im = im.crop((int(im.width * x0), int(im.height * y0), int(im.width * x1), int(im.height * y1)))
    return primary(im, night=n in (1, 45))


def font(path, size, idx=0):
    return ImageFont.truetype(path, size, index=idx)


def text_frame(lines):
    """lines: [(text, font, y, colour)] centred, on black, picture-area sized."""
    im = Image.new("RGB", (W, PH), (0, 0, 0)); d = ImageDraw.Draw(im)
    for t, f, y, col in lines:
        tw = d.textlength(t, font=f); d.text(((W - tw) / 2, y), t, font=f, fill=col)
    return im


def bar_overlay(path, top=None, bottom=None):
    """1920x1080 RGBA with type centred in the letterbox bars."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = font(DIDOT, 36)
    for t, yc in ((top, BAR / 2), (bottom, H - BAR / 2)):
        if t:
            t = " ".join(t)                                                       # wide tracking
            tw = d.textlength(t, font=f); d.text(((W - tw) / 2, yc - 22), t, font=f, fill=(246, 240, 228, 255))
    im.save(path)
    return path


def shot_frames(sh, dur, vo_text=None):
    """Yield picture-area frames (PIL RGB 1920x804) for one shot."""
    n = max(1, round(dur * FPS)); z0, z1 = sh.get("z", (1.0, 1.035))
    kind = sh["kind"]
    if kind == "black":
        blk = Image.new("RGB", (W, PH), (0, 0, 0))
        for _ in range(n): yield blk
        return
    if kind in ("title", "endcard", "credits"):
        if kind == "title":
            base = text_frame([(GROOM.upper(), font(DIDOT, 190, 2), 200, (240, 234, 222)),
                               ("T H E   U N T O L D   S T O R Y", font(DIDOT, 40), 440, (220, 212, 198)),
                               ("(some stories should have stayed untold)", font(DIDOT, 40, 1), 530, (176, 168, 156))])
        elif kind == "endcard":
            base = text_frame([(f"शादी मुबारक हो, {GROOM_DEVA}", font(DEVA, 92), 190, (240, 234, 222)),
                               (TAGLINE_V1, font(DIDOT, 46, 1), 380, (210, 200, 186)),
                               ("Made with love by the boys", font(DIDOT, 32, 1), 500, (180, 170, 156))])
        else:
            md, sm = font(DIDOT, 40), font(DIDOT, 30)
            base = text_frame([(f"{GROOM}’s voice: AI, with his permission", md, 260, (226, 218, 204)),
                               ("Some photos brought to life with AI", md, 320, (226, 218, 204)),
                               ("Music: “Five Armies”, Kevin MacLeod (incompetech.com), CC BY 3.0", sm, 430, (170, 162, 150)),
                            ("“Quiet Raga”, Nimisha Shankar, CC BY 4.0", sm, 474, (170, 162, 150))])
        for i in range(n): yield zoom(base, 1.0 + 0.02 * i / n)
        return
    zc = (z0, min(1.12, z0 + (z1 - z0) * 1.7))                                  # the print pushes ~1.7x the bg, capped
    import zlib
    drift = sh.get("drift", 60 if zlib.crc32(str(sh.get("n", sh.get("file", ""))).encode()) % 2 else -60)
    if kind == "scene":
        p = SCN / f"{sh['id']}.mp4"
        frames = video_frames(p, native=True)
        frames = frames[round(sh.get("from_s", 0) * FPS):] or frames[-1:]
        if sh.get("max_s"):
            frames = frames[:max(1, round(sh["max_s"] * FPS))]           # end before an invented face (s36: the beard comes off)
        if sh.get("lead_s"):
            frames = [frames[0]] * round(sh["lead_s"] * FPS) + frames           # hold the photo first (under a dip and a chapter title)
        gains = primary_params(frames[0], strength=0.3)
        other = None
        if sh.get("dissolve_from"):
            of = video_frames(SCN / f"{sh['dissolve_from']}.mp4", native=True)
            other = fit_full(apply_primary(of[-1], primary_params(of[0], strength=0.3)))
        k = max(1, round(sh.get("dissolve_s", 0) * FPS)) if other is not None else 0
        for i in range(n):
            f = fit_full(apply_primary(frames[min(i, len(frames) - 1)], gains))
            f = zoom(f, z0 + (z1 - z0) * i / max(1, n - 1))
            if i < k:
                t = i / k; t = t * t * (3 - 2 * t); f = Image.blend(other, f, t)
            yield f
        return
    if kind == "clipstill":
        fr = video_frames(sh["file"], sh["t"], sh["t"] + 0.2, n_max=1)[0]
        bg, card = make_bg(fr), make_card(fr); shd = shadow_for(card)
        for i in range(n): yield layered(bg, card, i / max(1, n - 1), (1.0, 1.03), zc, drift, shd)
        return
    if kind == "photo":
        im = load_photo(sh["n"], sh.get("crop"))
        bg, card = make_bg(im), make_card(im); shd = shadow_for(card)
        if sh.get("dissolve_from"):
            src = load_photo(sh["dissolve_from"]); bg2, card2 = make_bg(src), make_card(src); shd2 = shadow_for(card2)
            k = max(1, round(sh.get("dissolve_s", 1.2) * FPS))
            for i in range(n):
                fz = layered(bg, card, i / max(1, n - 1), (1.0, 1.03), zc, drift, shd)
                if i < k:
                    t = i / k; t = t * t * (3 - 2 * t)
                    yield Image.blend(layered(bg2, card2, 1.0, (1.0, 1.03), (1.06, 1.08), drift, shd2), fz, t)
                else:
                    yield fz
            return
        for i in range(n): yield layered(bg, card, i / max(1, n - 1), (1.0, 1.03), zc, drift, shd)
        return
    if kind in ("ltx", "clip"):
        p = Path(sh["file"])
        if kind == "ltx" and not p.exists():                                    # not rendered yet: the real still
            yield from shot_frames({"kind": "photo", "n": sh["still"], "z": (z0, z1)}, dur); return
        frames = video_frames(p, sh.get("in"), sh.get("out"), crop=sh.get("crop")) if kind == "clip" else video_frames(p)
        frames = [primary(f, strength=0.25) for f in frames] if kind == "clip" else frames
        if sh.get("hold_last"):
            frames = [frames[-1]]
        mh = int(PH * sh.get("card_h", 0.84)); gain = 0.62 if kind == "clip" else 0.46   # v3: bigger windows, a brighter fill
        bg = make_bg(frames[0], gain); card0 = make_card(frames[0], max_h=mh); shd = shadow_for(card0)
        if kind == "clip" and sh.get("card_h", 0) > 0.9: zc = (1.0, 1.03)                    # a big window pushes less, stays in frame
        cache = {}
        for i in range(n):
            j = min(i, len(frames) - 1)
            if j not in cache:
                cache = {j: make_card(frames[j], max_h=mh)}                                # keep one card: frames advance in order
            yield layered(bg, cache[j], i / max(1, n - 1), (1.0, 1.03), zc, drift, shd)
        return
    raise ValueError(kind)


def encode_shot(frames, n, out, overlay=None, fade_in=0.0, fade_out=0.0, grade=True):
    dur = n / FPS
    lut = LUT.replace(":", "\\:").replace("'", "\\'")
    g = (f"[0:v]format=gbrp,split[o][l];[l]lut3d=file='{lut}':interp=tetrahedral[gr];[o][gr]blend=all_expr='A*{1-LOOK_K:.2f}+B*{LOOK_K:.2f}',"
         f"vignette=angle=PI/5.5" if grade else "[0:v]format=gbrp")
    chain = g + f",pad={W}:{H}:0:{BAR}:black,format=yuv420p[v]"
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{PH}", "-r", str(FPS), "-i", "-"]
    last = "[v]"
    if overlay:
        args += ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(overlay)]
        chain += (f";[1:v]format=rgba,fade=t=in:st=0.25:d=0.5:alpha=1,fade=t=out:st={max(0.8, min(dur, 3.2) - 0.5):.2f}:d=0.5:alpha=1[t];"
                  f"[v][t]overlay=0:0:format=auto[vo]")
        last = "[vo]"
    fades = []
    if fade_in: fades.append(f"fade=t=in:st=0:d={fade_in:.2f}")
    if fade_out: fades.append(f"fade=t=out:st={dur - fade_out:.3f}:d={fade_out:.2f}")
    if fades:
        chain += f";{last}{','.join(fades)}[vf]"; last = "[vf]"
    p = subprocess.Popen(args + ["-filter_complex", chain, "-map", last, "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium",
                                 "-crf", "14", "-pix_fmt", "yuv420p", "-r", str(FPS), str(out)], stdin=subprocess.PIPE)
    k = 0
    for f in frames:
        if k >= n: break
        p.stdin.write(f.tobytes()); k += 1
    last_f = f
    while k < n:
        p.stdin.write(last_f.tobytes()); k += 1
    p.stdin.close(); p.wait()
    if p.returncode: raise SystemExit(f"encode failed: {out}")


def main():
    global BACK
    ap = argparse.ArgumentParser()
    ap.add_argument("--vo", default="audio/vo/v2/finished")
    ap.add_argument("--name", default="shadi_v1")
    ap.add_argument("--only", help="comma-separated beat ids to (re)render; others reuse their shot files")
    a = ap.parse_args()
    BACK = backdrop()
    vo_dir = REEL / a.vo; bdir = REEL / "renders/build" / a.name; bdir.mkdir(parents=True, exist_ok=True)
    only = set(a.only.split(",")) if a.only else None

    # 1. timeline
    t = 0.0; edl = []
    for b in PLAN:
        vd = wav_dur(vo_dir / f"{b['vo']}.wav") if b.get("vo") else 0.0
        fixed = 0.0
        for sh in b["shots"]:
            if sh["kind"] == "clip": sh["dur"] = sh["out"] - sh["in"]
            if "dur" in sh: fixed += sh["dur"]
        if b.get("vo"):
            blen = b["pre"] + vd + b["post"]
        else:
            blen = b.get("dur", fixed)
        blen = max(blen, fixed + 0.5 * sum(1 for s in b["shots"] if "dur" not in s))
        free = blen - fixed; ws = [s.get("w", 1.0) for s in b["shots"] if "dur" not in s]; wsum = sum(ws) or 1
        shots = []
        for sh in b["shots"]:
            d = sh["dur"] if "dur" in sh else free * sh.get("w", 1.0) / wsum
            shots.append({**sh, "dur_s": round(d, 4)})
        # snap shot lengths to frames and keep the beat length exact
        fr = [max(1, round(s["dur_s"] * FPS)) for s in shots]; fr[-1] += round(blen * FPS) - sum(fr)
        # cuts inside a spoken line land 2 frames before a clause onset (CLAUDE.md §4b), never mid-word or mid-pause
        if b.get("vo") and len(shots) > 1:
            onsets = clause_onsets(vo_dir, b["vo"], b["pre"])
            if onsets:
                bounds = list(np.cumsum(fr[:-1]) / FPS); new = []
                for tb in bounds:
                    near = min(onsets, key=lambda o: abs(o - tb))
                    tc = near - 2 / FPS if abs(near - tb) <= 1.2 else tb
                    lo = (new[-1] if new else 0) + 0.7; tc = max(tc, lo)
                    new.append(tc)
                edges = [0] + [round(x * FPS) for x in new] + [round(blen * FPS)]
                if all(edges[i + 1] - edges[i] >= round(0.7 * FPS) for i in range(len(edges) - 1)):
                    fr = [edges[i + 1] - edges[i] for i in range(len(edges) - 1)]
        for s, f in zip(shots, fr): s["frames"] = f
        edl.append({"id": b["id"], "start_s": round(t, 3), "len_s": round(sum(fr) / FPS, 3), "vo": b.get("vo"),
                    "vo_start_s": round(t + b.get("pre", 0), 3) if b.get("vo") else None, "vo_dur_s": round(vd, 3),
                    "chapter": b.get("chapter"), "year": b.get("year"), "dip": b.get("dip", False), "drop": b.get("drop", False),
                    "music_a": b.get("music_a", False), "music_a_fade": b.get("music_a_fade", False), "music_b": b.get("music_b", False),
                    "music_out": b.get("music_out", False), "shots": shots})
        t += sum(fr) / FPS
    total = t

    # 2. picture: one file per shot
    files = []
    for bi, b in enumerate(edl):
        nxt_dip = bi + 1 < len(edl) and edl[bi + 1]["dip"]
        for si, sh in enumerate(b["shots"]):
            out = bdir / f"{bi:02d}_{b['id']}_{si}.mp4"; files.append(out)
            if out.exists() and only is not None and b["id"] not in only:
                continue
            ov = None
            if si == 0 and (b["chapter"] or b["year"]):
                ov = bar_overlay(bdir / f"ov_{b['id']}.png", top=b["year"], bottom=b["chapter"])
            fin = 0.27 if (si == 0 and b["dip"]) else 0.0
            fout = 0.27 if (si == len(b["shots"]) - 1 and nxt_dip) else 0.0
            if b["id"] == "credits" and si == len(b["shots"]) - 1: fout = 0.8
            grade = sh["kind"] not in ("title", "endcard", "credits", "black")
            encode_shot(shot_frames(sh, sh["frames"] / FPS), sh["frames"], out, ov, fin, fout, grade)
            print(f"  {out.name}  {sh['frames'] / FPS:5.2f}s  {sh['kind']} {sh.get('n', sh.get('file', ''))}")
    lst = bdir / "list.txt"; lst.write_text("".join(f"file '{f}'\n" for f in files))
    pic = bdir / "picture.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(pic)], check=True)

    # 3. sound
    args = ["ffmpeg", "-v", "error", "-y"]; chains = []; labels = []; k = 0
    for b in edl:
        if b["vo"]:
            args += ["-i", str(vo_dir / f"{b['vo']}.wav")]
            chains.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(b['vo_start_s'] * 1000)}:all=1[a{k}]")
            labels.append(f"[a{k}]"); k += 1
        tt = b["start_s"]
        for sh in b["shots"]:
            if sh["kind"] == "clip" and sh.get("audio"):
                d = sh["out"] - sh["in"]
                args += ["-ss", str(sh["in"]), "-t", f"{d:.3f}", "-i", sh["file"]]
                chains.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=90,volume={sh['audio']},"
                              f"afade=t=in:d=0.05,afade=t=out:st={d - 0.1:.3f}:d=0.1,adelay={int(tt * 1000)}:all=1[a{k}]")
                labels.append(f"[a{k}]"); k += 1
            tt += sh["frames"] / FPS
    a_start = next(b["start_s"] for b in edl if b["music_a"])
    fade_b = next(b for b in edl if b["music_a_fade"])
    a_end = fade_b["vo_start_s"] + fade_b["vo_dur_s"] + 0.2
    windows = [(b["vo_start_s"] - DROP_PAD, b["vo_start_s"] + b["vo_dur_s"] + DROP_PAD) for b in edl if b["drop"]]
    windows += [(b["start_s"] - 0.05, b["start_s"] + b["len_s"] + 0.05) for b in edl if b["music_out"]]
    # times inside the music-A input stream (it starts at a_start)
    mute = "+".join(f"between(t,{w0 - a_start:.3f},{w1 - a_start:.3f})" for w0, w1 in windows) or "0"
    fstart = fade_b["vo_start_s"] - a_start
    args += ["-ss", "4.43", "-t", f"{a_end - a_start:.3f}", "-i", str(MUSIC_A)]  # v3: the 4.83 s swell lands 0.4 s into the title, the 7.99 s one on the intro
    chains.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume='0.42*if({mute},0.0,1)':eval=frame,afade=t=in:d=0.12,"
                  f"afade=t=out:st={fstart:.3f}:d={a_end - a_start - fstart:.3f},adelay={int(a_start * 1000)}:all=1[ma]"); ka = k; k += 1
    b_start = next(b["start_s"] for b in edl if b["music_b"])
    args += ["-ss", "1.88", "-t", f"{total - b_start + 0.5:.3f}", "-i", str(MUSIC_B)]
    chains.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.55,afade=t=in:d=1.5,"
                  f"afade=t=out:st={total - b_start - 3.0:.3f}:d=3.0,adelay={int(b_start * 1000)}:all=1[mb]"); k += 1
    chains.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,apad=whole_dur={total:.3f},asplit=3[vo][k1][k2]")  # key outlives the voice: music returns under the end cards
    chains.append("[ma][k1]sidechaincompress=threshold=0.015:ratio=10:attack=30:release=350[mad]")
    chains.append("[mb][k2]sidechaincompress=threshold=0.015:ratio=6:attack=40:release=500[mbd]")
    chains.append(f"[vo][mad][mbd]amix=inputs=3:normalize=0:duration=longest,apad=whole_dur={total:.3f},atrim=0:{total:.3f},"
                  f"loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    mix = bdir / "mix.wav"
    subprocess.run(args + ["-filter_complex", ";".join(chains), "-map", "[out]", "-ar", "48000", "-c:a", "pcm_s16le", str(mix)], check=True)

    # 4. mux
    out = REEL / "renders/exports" / f"{a.name}.mp4"; out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pic), "-i", str(mix), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(out)], check=True)
    json.dump({"total_s": round(total, 3), "beats": edl, "music_a_start": a_start, "music_a_end": a_end, "music_b_start": b_start,
               "dropouts": windows}, open(REEL / f"analysis/{a.name}_edl.json", "w"), indent=1, ensure_ascii=False, default=str)
    shots_map = []; tt = 0.0
    for b in edl:
        for sh in b["shots"]:
            d = sh["frames"] / FPS; shots_map.append({"name": f"{b['id']}:{sh['kind']}:{sh.get('n', Path(str(sh.get('file', ''))).name)}",
                                                     "start": round(tt, 3), "end": round(tt + d, 3)}); tt += d
    json.dump(shots_map, open(REEL / f"analysis/map_{a.name}.json", "w"), indent=1)
    print(f"total {total:.2f} s → {out}")


if __name__ == "__main__":
    main()
