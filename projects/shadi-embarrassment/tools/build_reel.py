#!/usr/bin/env python3
"""shadi-embarrassment: build the cut ("[GROOM] — The Untold Story") end to end, offline.

Picture: 1920x1080, 30 fps, a 2.39:1 scope picture (1920x804) between black bars. Photos sit as archival prints on a dark
backdrop (never upscaled past their own pixels) or fill the frame when the source is big enough; every shot carries a slow
camera push; real clips and LTX shots play inside their prints. Grade: Adobe's own "Fuji F125 Kodak 2393" .cube (the
Premiere preset the V3 look will use) blended at 40 %, plus a light vignette. Type in the bars (Didot), dips to black
between chapters, one long dissolve (the 2015 -> today double exposure). Sound: the finished VO, the clips' own sound,
score A (Five Armies) with three planned drop-outs and a fade at the turn, score B (Quiet Raga) from the turn, music
ducked under the voice by a sidechain, mixed to -14 LUFS / -1 dBTP.

v4 (director, 2026-12-05: "every time the frame starts, it's like the video is starting from a still frame … the
transitions … feel a little jumpy"): picture is 1920x960 at 24 fps. Scenes start on their first moving frame (no held
photo), never freeze at the end (a short scene is slowed with motion-compensated in-betweens instead), are no longer
thinned by a duplicate-frame filter, and two (s03, s36) have LTX's 4-frame step cadence evened out. Real clips go 30 -> 24
by blending, not dropping frames, and their windows move at sub-pixel steps. Dissolves (8 frames) join scene to scene
where no punchline needs a hard cut; dips are 8 frames each way.

Usage: .venv/bin/python projects/shadi-embarrassment/tools/build_reel.py --vo audio/vo/v2/finished --name shadi_v1
Writes renders/exports/<name>.mp4, analysis/<name>_edl.json, analysis/map_<name>.json, renders/build/<name>/ (shots).
"""
import argparse, itertools, json, math, subprocess, wave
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
A = REEL / "raw/album"
LTX = REEL / "renders/ai/ltx"
SCN = REEL / "renders/ai/scenes"
W, H, PH, FPS = 1920, 1080, 960, 24        # v2: 2:1 picture, 24 fps (the AI scenes' rate)
BAR = (H - PH) // 2
CACHE = REEL / "renders/build/_x4cache"
FINISH = False   # --finish: ungraded plates (no LUT, vignette or baked primary) + a separate type layer, for Premiere   # v4: motion-compensated 4x in-betweens of slowed scenes
LUT = "/Applications/Adobe Premiere Pro 2026/Adobe Premiere Pro 2026.app/Contents/Lumetri/LUTs/Creative/Fuji F125 Kodak 2393 (by Adobe).cube"
LOOK_K = 0.40
# v5 ("The People vs. V."): Investigations for the trial, Pachelbel's Canon from the defence (the director's round-2 picks)
MUSIC_A = ROOT / "assets/music/kevin-macleod-investigations-ccby3.mp3"
MUSIC_B = ROOT / "assets/music/pachelbel-canon-3violini-fischer-ccby4.ogg"
MUSIC_A_SS, MUSIC_B_SS = 0.0, 8.6       # Investigations from its first pizzicato hit; the Canon from its melody entry
BEAT2 = 1.254                            # two beats of Investigations (95.7 BPM): one montage look
SUP = "/System/Library/Fonts/Supplemental/"
DIDOT = SUP + "Didot.ttc"
TYPE = SUP + "AmericanTypewriter.ttc"   # v5: exhibit tags and charges in the bars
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
    # v5 (director, 2026-12-05: "can the story be better?" -> boards, two stories, final = Story A, "The People vs. V."):
    # his friends take him to court; every photo is an exhibit. Charges escalate, the friends are his witnesses, the
    # verdict sets up his last line. Exhibit tags (top bar) and charges (bottom bar) in American Typewriter.
    {"id": "cold", "vo": "01_cold", "pre": 0.4, "post": 0.4, "shots": [{"kind": "black"}]},
    {"id": "title", "vo": None, "dur": 3.4, "shots": [{"kind": "title"}], "music_a": True},
    {"id": "accused", "vo": "02_accused", "pre": 0.3, "post": 0.6, "dip": True, "chapter": "THE ACCUSED", "shots": [sc("s03", eq=True)]},
    {"id": "sleep1", "vo": "03_sleep1", "pre": 0.4, "post": 0.4, "dip": True, "chapter": "CHARGE ONE · SLEEPING ON DUTY",
     "shots": [sc("s04", tag="EXHIBIT A · 2018")]},
    {"id": "sleep2", "vo": "04_sleep2", "pre": 0.15, "post": 0.4, "shots": [sc("s10", tag="EXHIBIT B · 2018")]},
    {"id": "cat", "vo": "05_cat", "pre": 0.2, "post": 1.0, "drop": True, "shots": [sc("s28b", eq=True, tag="EXHIBIT C · 2023")]},   # v5 gate: calmer retake, he sleeps on
    {"id": "fashion", "vo": "06_fashion", "pre": 0.4, "post": 0.2, "dip": True, "chapter": "CHARGE TWO · CRIMES AGAINST FASHION",
     "shots": [sc("s13", z=(1.0, 1.0), fy=0.0, tag="EXHIBIT D · 2019")]},   # his eyes sit near the scene's top
    {"id": "montage", "vo": None, "snap": True, "shots": [sc("s14", dur=BEAT2, tag="EXHIBIT E · 2020"),
                                                          sc("s36", dur=BEAT2, max_s=3.2, tag="EXHIBIT F · 2024")]},
    {"id": "fav", "vo": "08_fav", "pre": 0.1, "post": 0.9, "drop": True, "shots": [sc("s47", tag="EXHIBIT G · 2026")]},
    {"id": "fraud1", "vo": "08_fraud1", "pre": 0.4, "post": 0.3, "dip": True, "chapter": "CHARGE THREE · FRAUD",
     "shots": [sc("s20", tag="EXHIBIT H · 2021")]},
    {"id": "fraud2", "vo": "09_fraud2", "pre": 0.1, "post": 1.0, "drop": True, "shots": [sc("s23b", max_s=4.1, tag="EXHIBIT I · 2021")]},
    {"id": "peace", "vo": "10_peace", "pre": 0.4, "post": 0.1, "dip": True, "chapter": "CHARGE FOUR · DISTURBING THE PEACE",
     "shots": [sc("s05", from_s=0.25, tag="EXHIBIT J · 2018")]},
    {"id": "dance", "vo": None, "music_out": True, "shots": [clip(CLIP26, 0.0, 1.7, audio=1.0, card_h=0.92, tag="EXHIBIT K · 2023"),
                                                           clip(CLIP27, 0.0, 1.2, audio=1.0, card_h=0.92)]},
    {"id": "comedy", "vo": "11_comedy", "pre": 0.2, "post": 0.2, "shots": [clip(CLIP29, 40.0, 43.0, crop=PERF, card_h=0.96, tag="EXHIBIT L · 2023")]},
    {"id": "comic_clip", "vo": None, "music_out": True, "shots": [clip(CLIP29, 105.3, 112.6, audio=3.0, crop=PERF, card_h=0.96)]},
    {"id": "witness", "vo": "12_witness", "pre": 0.2, "post": 0.9, "music_a_fade": True,
     "shots": [clip(CLIP29, 15.0, 18.4, crop=AUDIENCE, card_h=0.92)]},
    {"id": "defence", "vo": "13_defence", "pre": 0.6, "post": 0.5, "dip": True, "music_b": True,
     "shots": [{"kind": "black", "dur": 1.0}, sc("s01", w=1.0, z=(1.03, 1.0), fade_in_s=0.5, tag="2015", chapter="THE DEFENCE")]},
    {"id": "these", "vo": "14_these", "pre": 0.2, "post": 0.3, "shots": [sc("s46b", xin=24)]},
    {"id": "half", "vo": "15_half", "pre": 0.1, "post": 0.4, "shots": [sc("s07b", max_s=2.1, xin=8)]},
    {"id": "without", "vo": "16_without", "pre": 0.2, "post": 0.6, "shots": [sc("s34b", xin=8)]},
    {"id": "verdict", "vo": "17_verdict", "pre": 0.4, "post": 0.5, "dip": True, "chapter": "THE VERDICT",
     "shots": [sc("s43", stamp_word="दो")]},
    {"id": "sentence", "vo": "18_sentence", "pre": 0.2, "post": 0.7, "shots": [sc("s42", from_s=0.25, keep_tail=True)]},   # v5 gate: real speed (slowed, the head-drop smeared)
    {"id": "accept", "vo": "19_accept", "pre": 0.15, "post": 0.2, "shots": [sc("s41")]},
    {"id": "thought", "vo": "19b_thought", "pre": 0.1, "post": 0.5, "shots": [sc("s10", from_s=1.83, z=(1.0, 1.0), fy=0.0, tag="EXHIBIT B · 2018")]},   # v5 gate: his face in frame, he nods off at real speed
    {"id": "close", "vo": "20_fin3", "pre": 0.25, "post": 0.12, "drop_b_from": 3.05,   # v6: the director's linked line; score dies before he turns on his friends
     "shots": [sc("s40b", xin=8, z=(1.0, 1.0), fy=0.0)]},
    {"id": "endcard", "vo": None, "dur": 2.8, "shots": [{"kind": "endcard"}]},
    {"id": "credits", "vo": None, "dur": 5.0, "shots": [{"kind": "credits"}]},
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
    # v4: 30 -> 24 by blending neighbours (dropping every 5th frame juddered); LTX scenes are true 24 fps, read as is
    vf = ["-vf", f"framerate=fps={FPS}:interp_start=15:interp_end=240"] if not native else []
    raw = subprocess.run(args + vf + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    frames = [Image.frombuffer("RGB", (w, h), raw[i * w * h * 3:(i + 1) * w * h * 3], "raw", "RGB", 0, 1).copy() for i in range(n)]
    if crop:
        x0, y0, x1, y1 = crop
        frames = [f.crop((int(f.width * x0), int(f.height * y0), int(f.width * x1), int(f.height * y1))) for f in frames]
    return frames[:n_max] if n_max else frames


SCENE_MOTION = {}


def scene_motion(sid):
    """Motion per frame step of an LTX scene, at 160x88 (area-averaged, so the model's grain drops out)."""
    if sid not in SCENE_MOTION:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(SCN / f"{sid}.mp4"), "-vf", "scale=160:88:flags=area",
                              "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        F = np.frombuffer(raw, np.uint8).reshape(-1, 88, 160).astype(np.float32)
        SCENE_MOTION[sid] = np.abs(np.diff(F, axis=0)).mean(axis=(1, 2))
    return SCENE_MOTION[sid]


def scene_span(sh):
    """[a, b) source frames to use: past frame 0 (the photo itself, then a pop), past a still head, before a still tail
    of 3+ frames, and before max_s (an absolute source time: where a face starts to drift or get invented)."""
    d = scene_motion(sh["id"]); n_src = len(d) + 1; med = float(np.median(d)) + 1e-6
    head = next((i for i, x in enumerate(d) if x >= 0.4 * med), 0)
    tail = next((i for i, x in enumerate(d[::-1]) if x >= 0.4 * med), 0)
    a = max(round(sh.get("from_s", 0) * FPS), head, 2)
    b = n_src - (tail if tail >= 3 and not sh.get("keep_tail") else 0)
    if sh.get("max_s"):
        b = min(b, round(sh["max_s"] * FPS))
    return a, b


def read_rgb(path, vf, w, h, keep=None):
    """Decode frames as PIL RGB, streaming; keep only the indices in `keep` (all when None)."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    sz = w * h * 3; out = {}; i = 0
    while True:
        buf = p.stdout.read(sz)
        if len(buf) < sz:
            break
        if keep is None or i in keep:
            out[i] = Image.frombuffer("RGB", (w, h), buf, "raw", "RGB", 0, 1).copy()
        i += 1
    p.wait()
    return out


def scene_frames_fit(sh, n):
    """Exactly n frames of an LTX scene from its first moving frame (v4: no held photo, no frozen end). Real speed when the
    scene is long enough; otherwise slowed with motion-compensated in-betweens (ffmpeg minterpolate at 4x, then picked
    evenly). eq=True also evens out LTX's 4-frame step cadence (s03, s36) by picking at even motion, not even time."""
    a, b = scene_span(sh); src = SCN / f"{sh['id']}.mp4"; eq = sh.get("eq", False)
    if b - a >= n and not eq:
        fr = read_rgb(src, f"select='between(n,{a},{a + n - 1})',setpts=N/{FPS}/TB", 1280, 704)
        return [fr[i] for i in sorted(fr)]
    if b - a > n:
        b = a + n                                                          # eq only: real speed
    cache = CACHE / f"{sh['id']}_{a}_{b}_x4.mkv"
    if not cache.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf",
                        f"select='between(n,{a},{b - 1})',setpts=N/{FPS}/TB,"
                        f"minterpolate=fps={4 * FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1",
                        "-c:v", "libx264", "-crf", "8", "-preset", "fast", str(cache)], check=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(cache), "-vf", "scale=160:88:flags=area", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], capture_output=True).stdout
    G = np.frombuffer(raw, np.uint8).reshape(-1, 88, 160).astype(np.float32); M = len(G)
    m = np.abs(np.diff(G, axis=0)).mean(axis=(1, 2))
    w = np.ones(M - 1)
    if eq and np.median(m) > 0.3:
        ms = np.convolve(np.pad(m, 8, mode="edge"), np.ones(17) / 17, mode="valid")
        w = np.clip(m / (ms + 1e-6), 0.25, 4.0)
    U = np.concatenate([[0.0], np.cumsum(w)])
    js = np.round(np.interp(np.linspace(0, U[-1], n), U, np.arange(M))).astype(int)
    fr = read_rgb(cache, "null", 1280, 704, keep=set(js.tolist()))
    print(f"    {sh['id']}: frames {a}-{b} ({b - a}) -> {n}, speed {(b - a) / n:.2f}{' eq' if eq else ''}")
    return [fr[j] for j in js]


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
    zc_t = zc[0] + (zc[1] - zc[0]) * e; k = 1 / zc_t
    x0 = (W - card.width * zc_t) / 2; y0 = (PH - card.height * zc_t) / 2         # v4: float position, affine scale
    if shadow is not None:
        sh, pad = shadow
        sx, sy = x0 - pad * zc_t + 8, y0 - pad * zc_t + 14
        shz = sh.transform((W, PH), Image.AFFINE, (k, 0, -sx * k, 0, k, -sy * k), resample=Image.BILINEAR)
        frame.paste(Image.new("RGB", (W, PH), (0, 0, 0)), (0, 0), shz)
    aff = (k, 0, -x0 * k, 0, k, -y0 * k)
    c = card.transform((W, PH), Image.AFFINE, aff, resample=Image.BICUBIC)
    mask = Image.new("L", card.size, 255).transform((W, PH), Image.AFFINE, aff, resample=Image.BILINEAR)
    frame.paste(c, (0, 0), mask)
    return frame


def fill(im, focus=(0.5, 0.5)):
    s = max(W / im.width, PH / im.height)
    if s > 1.0:
        return None                                                              # too small to fill without upscaling
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - W) * focus[0]); y = int((im.height - PH) * focus[1])
    return im.crop((x, y, x + W, y + PH))


def fit_full(im, fy=0.5):
    """A full-frame scene: scale to the frame width, crop to the picture height (fy 0 = keep the top, 0.5 = centre)."""
    s = W / im.width
    im = im.resize((W, max(PH, round(im.height * s))), Image.LANCZOS)
    y = round((im.height - PH) * fy)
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
    f = font(TYPE, 40)                                                           # v5 gate: 40 px, brighter
    for t, yc in ((top, BAR / 2), (bottom, H - BAR / 2)):
        if t:
            t = "\u2009".join(t)                                                  # light tracking
            tw = d.textlength(t, font=f); d.text(((W - tw) / 2, yc - 22), t, font=f, fill=(240, 222, 182, 255))
    im.save(path)
    return path


def stamp_overlay(path):
    """1920x1080 RGBA: a red GUILTY rubber stamp, tilted, in the picture's right third (v5 verdict)."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    st = Image.new("RGBA", (560, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
    d.rectangle([8, 8, 551, 191], outline=(190, 40, 32, 235), width=12)
    f = font(TYPE, 118, 2); tw = d.textlength("GUILTY", font=f)
    d.text(((560 - tw) / 2, 26), "GUILTY", font=f, fill=(190, 40, 32, 235))
    st = st.rotate(-9, expand=True, resample=Image.BICUBIC)
    im.paste(st, (1240, 330), st); im.save(path)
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
            base = text_frame([(f"THE PEOPLE vs. {GROOM.upper()}", font(DIDOT, 130, 2), 320, (240, 234, 222)),
                               ("C A S E   N O .   2 0 1 5 – 2 0 2 6", font(TYPE, 38), 540, (230, 210, 170)),
                               ("(the boys have evidence)", font(DIDOT, 44, 1), 630, (186, 178, 166))])
        elif kind == "endcard":
            base = text_frame([(f"शादी मुबारक हो, {GROOM_DEVA}", font(DEVA, 96), 270, (240, 234, 222)),
                               ("Case closed.", font(TYPE, 50), 470, (230, 210, 170)),
                               ("Made with love by the boys", font(DIDOT, 36, 1), 590, (186, 176, 162))])
        else:
            md, sm = font(DIDOT, 46), font(DIDOT, 34)
            base = text_frame([(f"{GROOM}’s voice: AI, with his permission", md, 300, (226, 218, 204)),
                               ("Some photos brought to life with AI", md, 370, (226, 218, 204)),
                               ("Music: “Investigations”, Kevin MacLeod (incompetech.com), CC BY 3.0", sm, 490, (180, 172, 160)),
                            ("“Pachelbel’s Canon per 3 violini e basso”, Michael Fischer v. Mollard, CC BY 4.0", sm, 540, (180, 172, 160))])
        for i in range(n): yield zoom(base, 1.0 + 0.02 * i / n)
        return
    zc = (z0, min(1.12, z0 + (z1 - z0) * 1.7))                                  # the print pushes ~1.7x the bg, capped
    import zlib
    drift = sh.get("drift", 60 if zlib.crc32(str(sh.get("n", sh.get("file", ""))).encode()) % 2 else -60)
    if kind == "scene":
        frames = scene_frames_fit(sh, n)
        gains = primary_params(frames[0], strength=0.3)
        for i in range(n):
            f = fit_full(frames[i] if FINISH else apply_primary(frames[i], gains), sh.get("fy", 0.5))
            yield zoom(f, z0 + (z1 - z0) * i / max(1, n - 1), cy=sh.get("fy", 0.5))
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
        frames = [primary(f, strength=0.25) for f in frames] if kind == "clip" and not FINISH else frames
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


def blend_in(gen, stash, k):
    """The first k frames dissolve from the previous shot's run-on frames (smoothstep)."""
    for i, f in enumerate(gen):
        if stash and i < min(k, len(stash)):
            t = (i + 1) / (k + 1); t = t * t * (3 - 2 * t)
            f = Image.blend(stash[i], f, t)
        yield f


def encode_plate(frames, n, out, fade_in=0.0, fade_out=0.0):
    """--finish: the ungraded picture, ProRes 422 HQ 10-bit, bars black (Premiere grades it)."""
    dur = n / FPS
    chain = f"[0:v]pad={W}:{H}:0:{BAR}:black"
    if fade_in: chain += f",fade=t=in:st=0:d={fade_in:.2f}"
    if fade_out: chain += f",fade=t=out:st={dur - fade_out:.3f}:d={fade_out:.2f}"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{PH}", "-r", str(FPS), "-i", "-",
                          "-vf", chain, "-frames:v", str(n), "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le",
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", str(FPS), str(out)], stdin=subprocess.PIPE)
    k = 0; f = None
    for f in frames:
        if k >= n: break
        p.stdin.write(f.tobytes()); k += 1
    while k < n:
        p.stdin.write(f.tobytes()); k += 1
    p.stdin.close(); p.wait()
    if p.returncode: raise SystemExit(f"plate failed: {out}")


def encode_type(n, out, overlay=None, stamp=None, cards=None, fade_in=0.0, fade_out=0.0):
    """--finish: the type layer for V5, ProRes 4444 with alpha. Bar type and the stamp over transparency, or a whole
    type card (opaque, with its own fades to black)."""
    dur = n / FPS
    if cards is not None:
        args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{PH}", "-r", str(FPS), "-i", "-"]
        chain = f"[0:v]pad={W}:{H}:0:{BAR}:black,format=rgba"
        if fade_in: chain += f",fade=t=in:st=0:d={fade_in:.2f}"
        if fade_out: chain += f",fade=t=out:st={dur - fade_out:.3f}:d={fade_out:.2f}"
        chain += "[v]"
    else:
        args = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black@0.0:s={W}x{H}:r={FPS}:d={dur:.3f},format=rgba"]
        chain = "[0:v]format=rgba[v]"
    last = "[v]"; k_in = 1
    if overlay:
        args += ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(overlay)]
        chain += (f";[{k_in}:v]format=rgba,fade=t=in:st=0.06:d=0.25:alpha=1,fade=t=out:st={max(0.6, min(dur, 3.4) - 0.3):.2f}:d=0.3:alpha=1[t];"
                  f"{last}[t]overlay=0:0:format=auto[vo]"); last = "[vo]"; k_in += 1
    if stamp:
        args += ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(stamp[0])]
        chain += f";[{k_in}:v]format=rgba,fade=t=in:st={stamp[1]:.3f}:d=0.06:alpha=1[st];{last}[st]overlay=0:0:format=auto[vs]"; last = "[vs]"
    p = subprocess.Popen(args + ["-filter_complex", chain, "-map", last, "-frames:v", str(n), "-c:v", "prores_ks", "-profile:v", "4444",
                                 "-pix_fmt", "yuva444p10le", "-r", str(FPS), str(out)], stdin=subprocess.PIPE if cards is not None else None)
    if cards is not None:
        k = 0; f = None
        for f in cards:
            if k >= n: break
            p.stdin.write(f.tobytes()); k += 1
        while k < n:
            p.stdin.write(f.tobytes()); k += 1
        p.stdin.close()
    p.wait()
    if p.returncode: raise SystemExit(f"type layer failed: {out}")


def encode_shot(frames, n, out, overlay=None, fade_in=0.0, fade_out=0.0, grade=True, stamp=None):
    dur = n / FPS
    lut = LUT.replace(":", "\\:").replace("'", "\\'")
    g = (f"[0:v]format=gbrp,split[o][l];[l]lut3d=file='{lut}':interp=tetrahedral[gr];[o][gr]blend=all_expr='A*{1-LOOK_K:.2f}+B*{LOOK_K:.2f}',"
         f"vignette=angle=PI/5.5" if grade else "[0:v]format=gbrp")
    chain = g + f",pad={W}:{H}:0:{BAR}:black,format=yuv420p[v]"
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{PH}", "-r", str(FPS), "-i", "-"]
    last = "[v]"
    if overlay:
        args += ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(overlay)]
        chain += (f";[1:v]format=rgba,fade=t=in:st=0.06:d=0.25:alpha=1,fade=t=out:st={max(0.6, min(dur, 3.4) - 0.3):.2f}:d=0.3:alpha=1[t];"
                  f"[v][t]overlay=0:0:format=auto[vo]")
        last = "[vo]"
    if stamp:
        k_in = 2 if overlay else 1
        args += ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(stamp[0])]
        chain += (f";[{k_in}:v]format=rgba,fade=t=in:st={stamp[1]:.3f}:d=0.06:alpha=1[st];{last}[st]overlay=0:0:format=auto[vs]")
        last = "[vs]"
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
    ap.add_argument("--finish", action="store_true", help="ungraded ProRes plates + a ProRes 4444 type layer for the Premiere finish")
    a = ap.parse_args()
    global FINISH; FINISH = a.finish; finish_rows = []
    BACK = backdrop()
    vo_dir = REEL / a.vo; bdir = REEL / "renders/build" / a.name; bdir.mkdir(parents=True, exist_ok=True)
    only = set(a.only.split(",")) if a.only else None

    # 1. timeline
    t = 0.0; edl = []; a_at = None
    import librosa
    ya, sra = librosa.load(str(MUSIC_A), sr=22050, mono=True, offset=MUSIC_A_SS, duration=100)
    beats_a = librosa.beat.beat_track(y=ya, sr=sra, units="time")[1]
    for b in PLAN:
        if b.get("music_a"):
            a_at = t
        if b.get("snap") and a_at is not None and edl:                        # v5: hold the shot before to land on a beat
            grid = a_at + beats_a; tb = float(grid[grid >= t + 0.04][0]); add = round((tb - t) * FPS)
            edl[-1]["shots"][-1]["frames"] += add; edl[-1]["len_s"] = round(edl[-1]["len_s"] + add / FPS, 3); t += add / FPS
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
                    "music_out": b.get("music_out", False), "drop_b_from": b.get("drop_b_from"), "shots": shots})
        t += sum(fr) / FPS
    total = t

    # 2. picture: one file per shot. v4: a shot with xin=k dissolves in over k frames from the shot before, which runs on
    # for those k frames (in motion, never a held frame); dips are 8 frames each way.
    files = []; CACHE.mkdir(parents=True, exist_ok=True)
    flat = [(bi, si) for bi, b in enumerate(edl) for si in range(len(b["shots"]))]
    stash = None
    for idx, (bi, si) in enumerate(flat):
        b = edl[bi]; sh = b["shots"][si]
        nxt_dip = bi + 1 < len(edl) and edl[bi + 1]["dip"]
        nxt = edl[flat[idx + 1][0]]["shots"][flat[idx + 1][1]] if idx + 1 < len(flat) else None
        k_out = (nxt or {}).get("xin", 0); k_in = sh.get("xin", 0)
        out = bdir / f"{bi:02d}_{b['id']}_{si}.mp4"; files.append(out)
        if only is not None and b["id"] not in only and (out.with_suffix(".mov").exists() if FINISH else out.exists()):
            stash = None
            if FINISH:                                                      # keep the plate and type file already rendered
                finish_rows.append({"plate": str(out.with_suffix(".mov")), "type": str(out.with_name(out.stem + "_type.mov")),
                                    "frames": sh["frames"], "kind": sh["kind"],
                                    "id": sh.get("id", Path(str(sh.get("file", ""))).name), "beat": b["id"]})
            continue
        ov = None
        top = sh.get("tag") or (b["year"] if si == 0 else None)
        bottom = sh.get("chapter") or (b["chapter"] if si == 0 else None)
        if top or bottom:
            ov = bar_overlay(bdir / f"ov_{b['id']}_{si}.png", top=top, bottom=bottom)
        stamp = None
        if sh.get("stamp_word") and b["vo"]:
            ws = json.load(open(vo_dir / "asr_words" / "transcripts" / f"{b['vo']}.json"))["words"]
            hit = next((w for w in ws if sh["stamp_word"] in str(w.get("text", w.get("word", "")))), None)
            ts = (b["vo_start_s"] - b["start_s"]) + (hit["end"] if hit else 1.0) - 0.05
            stamp = (stamp_overlay(bdir / "stamp.png"), max(0.1, ts))
        fin = 0.33 if (si == 0 and b["dip"]) else sh.get("fade_in_s", 0.0)
        fout = 0.33 if (si == len(b["shots"]) - 1 and nxt_dip) else 0.0
        if b["id"] == "credits" and si == len(b["shots"]) - 1: fout = 0.8
        grade = sh["kind"] not in ("title", "endcard", "credits", "black")
        it = blend_in(shot_frames(sh, (sh["frames"] + k_out) / FPS), stash, k_in)
        if FINISH:
            plate = out.with_suffix(".mov"); tl = out.with_name(out.stem + "_type.mov")
            if grade:
                encode_plate(itertools.islice(it, sh["frames"]), sh["frames"], plate, fin, fout)
                encode_type(sh["frames"], tl, ov, stamp)
            else:                                                            # a type card, or black: V1 black, the card on V5
                encode_plate(iter([Image.new("RGB", (W, PH))]), sh["frames"], plate)
                cards = itertools.islice(it, sh["frames"]) if sh["kind"] != "black" else None
                encode_type(sh["frames"], tl, cards=cards, fade_in=fin, fade_out=fout) if cards is not None else encode_type(sh["frames"], tl)
            finish_rows.append({"plate": str(plate), "type": str(tl), "frames": sh["frames"], "kind": sh["kind"],
                                "id": sh.get("id", Path(str(sh.get("file", ""))).name), "beat": b["id"]})
        else:
            encode_shot(itertools.islice(it, sh["frames"]), sh["frames"], out, ov, fin, fout, grade, stamp)
        stash = list(it)[:k_out] if k_out else None
        print(f"  {out.name}  {sh['frames'] / FPS:5.2f}s  {sh['kind']} {sh.get('id', sh.get('n', sh.get('file', '')))}"
              f"{f'  xin {k_in}' if k_in else ''}")
    if FINISH:
        f0 = 0
        for r in finish_rows:
            r["start_frame"] = f0; f0 += r["frames"]
        tlst = bdir / "type_list.txt"; tlst.write_text("".join(f"file '{r['type']}'\n" for r in finish_rows))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tlst), "-c", "copy",
                        str(bdir / "type_layer.mov")], check=True)
        json.dump({"fps": FPS, "frames": f0, "rows": finish_rows, "type_layer": str(bdir / "type_layer.mov")},
                  open(bdir / "FINISH.json", "w"), indent=1)
        print(f"finish: {len(finish_rows)} plates + type layer, {f0} frames -> {bdir}")
        return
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
    args += ["-ss", f"{MUSIC_A_SS}", "-t", f"{a_end - a_start:.3f}", "-i", str(MUSIC_A)]
    chains.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume='0.42*if({mute},0.0,1)':eval=frame,afade=t=in:d=0.12,"
                  f"afade=t=out:st={fstart:.3f}:d={a_end - a_start - fstart:.3f},adelay={int(a_start * 1000)}:all=1[ma]"); ka = k; k += 1
    b_start = next(b["start_s"] for b in edl if b["music_b"])
    windows_b = [(b["vo_start_s"] + b["drop_b_from"], b["vo_start_s"] + b["vo_dur_s"] + 0.06) for b in edl if b.get("drop_b_from")]
    windows += windows_b
    mute_b = "+".join(f"between(t,{w0 - b_start:.3f},{w1 - b_start:.3f})" for w0, w1 in windows_b) or "0"
    args += ["-ss", f"{MUSIC_B_SS}", "-t", f"{total - b_start + 0.5:.3f}", "-i", str(MUSIC_B)]
    chains.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume='0.55*if({mute_b},0.0,1)':eval=frame,afade=t=in:d=1.5,"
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
            d = sh["frames"] / FPS; shots_map.append({"name": f"{b['id']}:{sh['kind']}:{sh.get('id', sh.get('n', Path(str(sh.get('file', ''))).name))}",
                                                     "start": round(tt, 3), "end": round(tt + d, 3)}); tt += d
    json.dump(shots_map, open(REEL / f"analysis/map_{a.name}.json", "w"), indent=1)
    print(f"total {total:.2f} s → {out}")


if __name__ == "__main__":
    main()
