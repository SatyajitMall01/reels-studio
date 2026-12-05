#!/usr/bin/env python3
"""shadi-embarrassment: mood boards + storyboards for two story directions, and the final script, as one HTML page.

Reads audio/vo/v3/stories.json (git-ignored: names and lines). Frames come from the v4 export (graded, framed as in the
film) or, for scenes not in v4, from the scene file when it exists, else the photo crop the scene starts from.
Writes renders/boards/boards_v5.html (git-ignored), every image inline so the page opens anywhere.

Usage: .venv/bin/python projects/shadi-embarrassment/tools/boards.py [--final A]
"""
import argparse, base64, html, io, json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REEL = Path(__file__).resolve().parent.parent
# Names and film lines live in a git-ignored file, so this public repo never carries them.
_PRIVATE = REEL / "analysis/private_names.json"
PRIV = json.loads(_PRIVATE.read_text(encoding="utf-8")) if _PRIVATE.exists() else {}
GROOM = PRIV.get("groom", "[GROOM]")
GROOM_DEVA = PRIV.get("groom_deva", GROOM)
SCN = REEL / "renders/ai/scenes"
EXP = REEL / "renders/exports/shadi_v4.mp4"
MAP = json.load(open(REEL / "analysis/map_shadi_v4.json"))
SUP = "/System/Library/Fonts/Supplemental/"
DIDOT, TYPE, DEVA = SUP + "Didot.ttc", SUP + "AmericanTypewriter.ttc", "/System/Library/Fonts/Kohinoor.ttc"
TW, TH = 480, 240


def grab(t, src=EXP):
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(src), "-frames:v", "1", "-f", "image2pipe",
                          "-vcodec", "png", "-"], capture_output=True).stdout
    im = Image.open(io.BytesIO(png)).convert("RGB")
    if src == EXP:
        im = im.crop((0, 60, 1920, 1020))                                    # the 2:1 picture, no bars
    return fit(im)


def fit(im):
    s = max(TW / im.width, TH / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - TW) // 2, (im.height - TH) // 2
    return im.crop((x, y, x + TW, y + TH))


def in_v4(key):
    for s in MAP:
        if s["name"].endswith(key) or s["name"].startswith(key):
            return s
    return None


def frame_for(pic):
    """(image, caption) for one beat's picture."""
    if pic == "black":
        return Image.new("RGB", (TW, TH), (0, 0, 0)), "black"
    if pic.startswith(("title:", "endcard:")) or pic == "credits":
        lines = pic.split(":", 1)[1].split("|") if ":" in pic else ["credits"]
        im = Image.new("RGB", (TW, TH), (8, 8, 8)); d = ImageDraw.Draw(im)
        y = 50
        for k, ln in enumerate(lines):
            dev = any("ऀ" <= ch <= "ॿ" for ch in ln)
            f = ImageFont.truetype(DEVA if dev else DIDOT, 34 if k == 0 else 17, index=0 if dev else (2 if k == 0 else 0))
            w = d.textlength(ln, font=f); d.text(((TW - w) / 2, y), ln, font=f, fill=(236, 228, 214) if k == 0 else (190, 180, 166))
            y += 62 if k == 0 else 30
        return im, "type card"
    if pic.startswith("montage:"):
        ids = pic.split(":")[1].split(",")
        ims = [frame_for(i)[0] for i in ids]
        out = Image.new("RGB", (TW, TH)); w = TW // len(ims)
        for k, im in enumerate(ims):
            out.paste(im.crop(((TW - w) // 2, 0, (TW - w) // 2 + w, TH)), (k * w, 0))
        return out, "montage on the beat"
    if pic.startswith("clip:"):
        key = {"dance": "dance_clips:clip:61c9", "standup": "comic_clip:", "audience": "comic2:"}[pic.split(":")[1]]
        s = next(x for x in MAP if x["name"].startswith(key.split(":clip")[0]) and (key.endswith(":") or key.split(":")[-1] in x["name"]))
        return grab(s["start"] + 0.45 * (s["end"] - s["start"])), "real phone video"
    s = in_v4(f":{pic}")
    if s:
        return grab(s["start"] + 0.55 * (s["end"] - s["start"])), "AI scene (v4 frame)"
    if (SCN / f"{pic}.mp4").exists():
        return grab(2.0, SCN / f"{pic}.mp4"), "new AI scene"
    return fit(Image.open(SCN / "in" / f"{pic}.png").convert("RGB")), "new AI scene (rendering: the photo it starts from)"


def est(b):
    p = b["pic"]
    if p.startswith("title"): return 3.4
    if p.startswith("endcard"): return 2.8
    if p == "credits": return 4.0
    if p.startswith("montage"): return 2.0
    if p == "clip:dance": return 2.9
    base = len(b["vo"]) / 15.0 + 0.9 if b["vo"] else 0.0
    if p == "clip:standup": base += 4.5
    if "drop-out" in b.get("music", ""): base += 0.8                       # room for the laugh
    return round(base, 1)


def b64(im, q=82):
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=q); return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def type_sample(story):
    im = Image.new("RGB", (TW * 2, 150), (10, 10, 10)); d = ImageDraw.Draw(im)
    if story == "A":
        d.text((24, 18), f"THE PEOPLE vs. {GROOM.upper()}", font=ImageFont.truetype(DIDOT, 46, index=2), fill=(236, 228, 214))
        d.text((24, 92), "EXHIBIT C · 2023    CHARGE ONE · SLEEPING ON DUTY", font=ImageFont.truetype(TYPE, 20), fill=(216, 196, 154))
        st = Image.new("RGBA", (220, 80), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rectangle([4, 4, 215, 75], outline=(179, 38, 30, 255), width=5)
        sd.text((22, 14), "GUILTY", font=ImageFont.truetype(TYPE, 44, index=1), fill=(179, 38, 30, 255))
        st = st.rotate(-8, expand=True, resample=Image.BICUBIC); im.paste(st, (700, 30), st)
    else:
        d.text((24, 10), GROOM.upper(), font=ImageFont.truetype(DIDOT, 70, index=2), fill=(236, 228, 214))
        d.text((24, 100), "CHAPTER ONE  ·  THE SLEEPER", font=ImageFont.truetype(DIDOT, 22), fill=(201, 162, 74))
    return im


CSS = """
:root{--bg:#0e0d0c;--card:#181614;--ink:#ece4d6;--mute:#a59c8e;--line:#2b2723;--acc:#d8c49a;--red:#c2412f}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 -apple-system,Helvetica,Arial,sans-serif}
main{max-width:1180px;margin:0 auto;padding:28px 16px 80px}
h1{font:600 30px/1.2 Didot,Georgia,serif;margin:0 0 6px}h2{font:600 24px/1.25 Didot,Georgia,serif;margin:42px 0 6px;color:var(--acc)}
h3{font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:var(--mute);margin:22px 0 8px}
p{margin:6px 0;color:#d6cdbf}.mute{color:var(--mute)}.pill{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:2px 10px;font-size:12px;color:var(--mute);margin-right:6px}
.sw{display:flex;gap:10px;flex-wrap:wrap}.sw div{width:120px}.sw i{display:block;height:46px;border-radius:6px;border:1px solid var(--line)}.sw span{font-size:12px;color:var(--mute)}
.mood{display:grid;grid-template-columns:1fr 1fr;gap:18px}.mood img{width:100%;border-radius:6px}
.keys{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.keys img{width:100%;border-radius:4px}
.board{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden}
.panel .img{position:relative}.panel img{display:block;width:100%;aspect-ratio:2/1;object-fit:cover}
.bar{position:absolute;left:0;right:0;font:11px/1.3 "American Typewriter",Courier,monospace;color:var(--acc);background:rgba(0,0,0,.72);padding:3px 8px;letter-spacing:.06em}
.bar.t{top:0}.bar.b{bottom:0}
.meta{padding:10px 12px}.meta .id{font-weight:600;color:var(--acc)}.meta .tc{float:right;color:var(--mute);font-size:12px}
.vo{font-size:16px;margin:6px 0 2px;color:var(--ink)}.en{font-size:13px;color:var(--mute);font-style:italic}
.tags{margin-top:8px;font-size:12px;color:var(--mute)}.tags b{color:#cfc5b6;font-weight:500}
.new{color:#7fc3b0}.final{border:1px solid var(--acc);border-radius:10px;padding:18px;background:#15130f}
table{border-collapse:collapse;width:100%;font-size:14px}td,th{border-bottom:1px solid var(--line);padding:7px 8px;vertical-align:top;text-align:left}
th{color:var(--mute);font-weight:500;font-size:12px;text-transform:uppercase;letter-spacing:.08em}
@media (max-width:900px){.board{grid-template-columns:1fr 1fr}.mood{grid-template-columns:1fr}}
@media (max-width:560px){.board{grid-template-columns:1fr}.keys{grid-template-columns:1fr 1fr}}
"""


def story_html(key, st, cache):
    out = [f'<h2>Story {key}: {html.escape(st["title"])}</h2><p>{html.escape(st["logline"])}</p><p class="mute">{html.escape(st["why"])}</p>']
    m = st["mood"]
    out.append('<h3>Mood board</h3><div class="mood"><div>')
    out.append('<div class="sw">' + "".join(f'<div><i style="background:{c}"></i><span>{html.escape(n)}</span></div>' for n, c in m["palette"]) + "</div>")
    for k in ("type", "music", "picture", "sound"):
        out.append(f'<p><span class="pill">{k}</span>{html.escape(m[k])}</p>')
    out.append(f'</div><div><img alt="type" src="{b64(type_sample(key))}"><div class="keys" style="margin-top:8px">')
    keys = [b["pic"] for b in st["beats"] if b["pic"].startswith("s")][:6]
    out.append("".join(f'<img alt="{k}" src="{cache[k][0]}">' for k in keys) + "</div></div></div>")
    out.append('<h3>Storyboard</h3><div class="board">')
    t = 0.0
    for b in st["beats"]:
        img, cap = cache[b["pic"]][0], cache[b["pic"]][1]
        d = est(b)
        bars = (f'<div class="bar t">{html.escape(b["bar"][0])}</div>' if b["bar"][0] else "") + \
               (f'<div class="bar b">{html.escape(b["bar"][1])}</div>' if b["bar"][1] else "")
        newtag = ' <span class="new">· new scene</span>' if b.get("new") else ""
        out.append(f'<div class="panel"><div class="img"><img alt="{b["id"]}" src="{img}">{bars}</div><div class="meta">'
                   f'<span class="id">{b["id"]}</span><span class="tc">{int(t // 60)}:{t % 60:04.1f} · {d:.1f} s</span>'
                   + (f'<div class="vo">{html.escape(b["vo"])}</div><div class="en">{html.escape(b["en"])}</div>' if b["vo"] else
                      f'<div class="en">{html.escape(b["en"])}</div>')
                   + f'<div class="tags"><b>picture</b> {html.escape(b["pic"].split(":")[0] if ":" in b["pic"] else b["pic"])} — {html.escape(cap)}{newtag}'
                   + (f'<br><b>cut</b> {html.escape(b["cut"])}' if b.get("cut") else "")
                   + (f'<br><b>music</b> {html.escape(b["music"])}' if b.get("music") else "") + "</div></div></div>")
        t += d
    out.append(f'</div><p class="mute" style="margin-top:10px">Estimated running time: {int(t // 60)}:{t % 60:04.1f} (from line length; the real cut is timed to the rendered voice).</p>')
    return "\n".join(out), t


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--final", default="A"); a = ap.parse_args()
    stories = json.load(open(REEL / "audio/vo/v3/stories.json"))
    cache = {}
    for st in stories.values():
        for b in st["beats"]:
            if b["pic"] not in cache:
                im, cap = frame_for(b["pic"]); cache[b["pic"]] = (b64(im), cap)
            for k in (b["pic"].split(":")[1].split(",") if b["pic"].startswith("montage:") else []):
                if k not in cache:
                    im, cap = frame_for(k); cache[k] = (b64(im), cap)
    secs = {}; body = []
    for k, st in stories.items():
        h, secs[k] = story_html(k, st, cache); body.append(h)
    fin = stories[a.final]
    rows = "".join(f'<tr><td>{b["id"]}</td><td>{html.escape(b["vo"]) or "<span class=mute>(" + html.escape(b["en"] or b["pic"].split(":")[0]) + ")</span>"}</td>'
                   f'<td class="mute">{html.escape(b["en"]) if b["vo"] else ""}</td><td class="mute">{html.escape(b["pic"].split(":")[0] if ":" in b["pic"] else b["pic"])}</td></tr>'
                   for b in fin["beats"])
    final = f'''<h2>Final script: Story {a.final}, {html.escape(fin["title"])}</h2><div class="final">
<p><b>Why {a.final}.</b> {html.escape(fin["why"])}</p>
<p><b>Taken from B:</b> the sleep callback. In A, after "I accepted it happily", a hard cut back to Exhibit B (asleep with his glasses on): "after a lot of careful thought", right before your last line.</p>
<p><b>Still needs you (it gets better with these, it works without them):</b> one photo of him with the bride, for the sentence ("life, with her"); and any true story the boys tell about him, which would replace a charge.</p>
<table><tr><th>#</th><th>Line (his voice)</th><th>Meaning</th><th>Picture</th></tr>{rows}</table></div>'''
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shadi film boards</title><style>{CSS}</style></head><body><main>
<h1>Mood boards and storyboards: two stories, one final script</h1>
<p class="mute">Wedding-screen film, 16:9 with a 2:1 picture, in V.'s cloned voice. Every picture is an AI scene from a real album photo, or one of the three real phone videos. Frames are from the v4 film; the two new scenes show the photo they start from until their render finishes.</p>
<p><span class="pill">Story A ≈ {int(secs["A"] // 60)}:{secs["A"] % 60:02.0f}</span><span class="pill">Story B ≈ {int(secs["B"] // 60)}:{secs["B"] % 60:02.0f}</span><span class="pill">v4 = 1:51</span></p>
{"".join(body)}
{final}
</main></body></html>'''
    out = REEL / "renders/boards/boards_v5.html"; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(page)
    print(f"{out}  {out.stat().st_size / 1e6:.1f} MB  A {secs['A']:.0f} s  B {secs['B']:.0f} s")


if __name__ == "__main__":
    main()
