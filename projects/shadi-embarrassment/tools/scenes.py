#!/usr/bin/env python3
"""shadi-embarrassment v2: every photo becomes a full-frame AI scene (LTX-2.3 local).

For each scene: crop the photo to 16:9 around its people (cy/cx), save it as the opening frame at 1280x704, and write
the prompt. The photo is pinned as frame 0 when the crop has enough pixels ("replace"); a small WhatsApp photo is given
as a strong guide instead ("guide" 0.85), so the model redraws detail at 1280x704 while keeping the people. No end anchor: the scene is free to
move (v2b; the anchored test barely moved, 0.22/255 per frame). 24 fps (LTX-2.3's training rate).

Usage: .venv/bin/python projects/shadi-embarrassment/tools/scenes.py prep          # opening frames + prompts + run list
       projects/shadi-embarrassment/renders/ai/scenes/run_all.sh                   # renders every scene not yet done
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageOps

REEL = Path(__file__).resolve().parent.parent
A = REEL / "raw/album"
OUT = REEL / "renders/ai/scenes"
W, H = 1280, 704
LOOK = "Realistic skin and faces, natural colours as in the photo, no added colour grading, cinematic 35 mm film shot."

# id, photo file, crop centre (cx, cy), frames (8k+1 at 24 fps), camera, action
SCENES = [
    ("s04", "IMG-20180309-WA0000.jpg", (0.5, 0.35), 121, "Slow, gentle push in, soft morning light.",
     "Two young Indian men lie asleep on a bed, one resting his head on the other's shoulder, a colourful paisley pillow behind them. Still asleep, they snuggle closer: the friend nuzzles deeper into his shoulder and drapes an arm across his chest, the other turns his head toward him and rests his cheek on his friend's hair, and they shift into a cosier, warmer position with peaceful sleepy smiles."),
    ("s41", "IMG20251108182316.jpg", (0.5, 0.30), 121, "The camera slowly orbits around him from the left.",
     "A bearded young Indian man with glasses in a turquoise kurta stands by a small indoor pool in a warm room with wooden beams and plants, arms spread wide like a Bollywood hero. A breeze lifts his kurta, he turns his face to the camera with a proud smile and spreads his arms even wider."),
    ("s01", "IMG_20151022_202214.jpg", (0.5, 0.55), 73, "Handheld camera backs away as they approach.",
     "At night by an old stone wall, two young Indian friends stand together; one waves wildly at the camera and laughs, the other throws an arm around his shoulders, and they walk toward the camera."),
    ("s03", "P_20171014_194831_vHDR_On.jpg", (0.5, 0.45), 121, "The camera slowly pushes in.",
     "In a hostel room with a star of fairy lights and a poster on the wall, a young Indian man with glasses in a blue t-shirt holds his arms crossed in an X over his chest like a superhero salute. He takes a deep breath, steps toward the camera, strikes the pose harder with a fierce face, holds it, then breaks into laughter."),
    ("s28", None, (0.5, 0.42), 121, "Static camera.",
     "A bearded Indian man in a white vest sleeps on his side on a navy blue bed, his head on a floral pillow; a ginger and white cat is curled on his chest. The cat wakes, stands up on his chest, stretches and taps his face with its paw again and again; the man frowns, turns away and pulls the pillow over his head."),
    ("s14", "IMG_20200308_130539.jpg", (0.5, 0.32), 121, "The camera slowly pushes in.",
     "A young Indian man with glasses wears a fluffy mint bow headband and a grey hoodie in a bright room with a wooden door. He fixes the headband in an imaginary mirror, pats his cheeks like a skincare advertisement, blows a kiss at the camera and finishes with a dramatic model pose, looking over his glasses."),
    ("s36", "IMG20241225213104.jpg", (0.5, 0.33), 97, "Handheld camera walks backwards in front of him.",
     "On a quiet residential lane at night, a young Indian man dressed as Santa Claus with a white beard, red suit, hat and glasses walks toward the camera waving and shaking his cloth bag; his fake beard slips and he pushes it back up."),
    ("s47", "IMG-20261204-WA0098.jpg", (0.5, 0.35), 73, "The camera follows him.",
     "In a plain room, a young Indian man with glasses in a loud multicoloured shirt over a red t-shirt walks forward like on a fashion runway, stops, puts one hand behind his head and the other on his hip, and narrows his eyes at the camera."),
    ("s20", "IMG-20210425-WA0018.jpg", (0.5, 0.42), 121, "Static camera, like a TV advertisement.",
     "Against a pale green wall, a curly-haired young Indian man in a dark blue t-shirt slowly unwraps a chocolate bar like a TV advertisement, takes a big bite, closes his eyes in exaggerated bliss, sways a little, then turns to the camera and gives a thumbs up, chocolate on his lips."),
    ("s23", "IMG-20210425-WA0021.jpg", (0.5, 0.42), 121, "Static camera.",
     "Against a pale green wall, a curly-haired young Indian man in a dark blue t-shirt tries to act in a chocolate advertisement but bursts out laughing, doubles over, waves his hand at the camera to stop recording and reaches toward the lens, still giggling."),
    ("s05", "IMG-20180406-WA0004.jpg", (0.5, 0.30), 73, "Static camera.",
     "In a dim hostel room doorway, a young Indian man with glasses in a grey t-shirt starts dancing badly: awkward shoulder moves, flailing arms, a clumsy spin that nearly hits the door."),
    ("s42", "IMG-20260814-WA0004.jpg", (0.5, 0.45), 73, "Static camera with a slow push.",
     "In a bright office canteen with long windows, a young Indian man with glasses in a blue checked shirt talks to someone off camera, then slumps forward and rests his head on his arms on the wooden table, bored."),
    ("s46", "IMG-20261204-WA0099.jpg", (0.5, 0.50), 73, "Top-down camera, slowly rotating.",
     "Seen from above, three young Indian men lie side by side on a patterned rug in warm red light; they burst out laughing, one rolls onto another, and they wave up at the camera."),
    ("s07", "IMG_20180427_180804-ANIMATION.gif", (0.5, 0.40), 73, "Slow push in.",
     "In a hostel room, three young Indian men in dark suits pose like gangsters; the one in the middle wears a long curly wig and round sunglasses. They lean in, lower their sunglasses together, the one in the wig flips his hair, and they all laugh."),
    ("s34", "IMG-20241116-WA0009.jpg", (0.5, 0.40), 97, "Static camera.",
     "On a quiet road beside a large rock under a clear sky, a young man in a green patterned shirt hugs his friend in a pink kurta from behind, squeezes tighter and lifts him slightly off the ground; the man in the pink kurta keeps his face turned to the rock; both laugh."),
    ("s43", "IMG-20261018-WA0023.jpg", (0.5, 0.30), 121, "Slow push in.",
     "In a room with cream curtains and an arched window, a bearded young Indian man with glasses wears a small silver tiara and a gold sash over a patterned white shirt. He straightens the tiara, lifts his chin, puts his hand back on his hip and waves slowly like a queen, with a small proud smile."),
    ("s40", "IMG20250516222023.jpg", (0.5, 0.35), 97, "Very slow push in.",
     "A bearded young Indian man with glasses stands in front of a wall painted with bright swirling colours, gazing into the distance with a dreamy, hopeful expression, then turns to the camera with a soft smile."),
    # v5 (2026-12-05, story "The People vs. V."): two more exhibits. Static camera, small actions (Round 6 lessons).
    ("s10", "20180929_020541.jpg", (0.5, 0.78), 121, "Static camera.",
     "Two young Indian men are fast asleep side by side, their heads resting against a wooden wardrobe; the one behind wears "
     "glasses and sleeps with them on. He snores softly, his glasses slowly slide down his nose and his head tips gently onto "
     "his friend's head; his friend sleeps on with his mouth slightly open."),
    ("s13", "IMG-20190531-WA0035.jpg", (0.5, 0.25), 97, "Static camera.",
     "On a balcony with metal window grilles in daylight, a thin young Indian man with glasses and a moustache in a loud "
     "black-and-white patterned shirt flips his collar up with both hands, smooths the front of his shirt and puts one hand "
     "on his hip with a serious, proud model face."),
]


# retakes (v2c, 2026-12-05): s46's rotating camera melted the left friend after 0.6 s; s34's lift turned the friend
# away from the rock and the model drew his hidden face after 1.0 s. Same opening frame, calmer action, static camera.
RETAKES = [
    ("s46b", "s46", 73, 11, "Static camera looking straight down; the camera does not move or rotate.",
     "Seen from directly above, three young Indian men lie side by side on a patterned rug in warm red light, looking up at "
     "the camera. They burst out laughing together, shoulders shaking; the one on the right waves up at the camera, and the "
     "two on the right lean their heads toward each other, laughing."),
    ("s34b", "s34", 97, 11, "Static camera.",
     "On a quiet road beside a large rock under a clear sky, a young man in a green patterned shirt hugs his friend in a pink "
     "kurta from behind, squeezes him tight and rocks him gently side to side, grinning at the camera. His friend keeps his "
     "forehead pressed against the rock the whole time, the back of his head to the camera, and pats the rock with one hand."),
    # v3 retakes after review gate 2 (2026-12-05): s07 faces drifted on the push-in (small GIF redrawn bigger); s23 drew the
    # face his hand hid; s40 grew a cartoon face in the wall art and a waxy face at the end. Static or near-static camera,
    # small actions, hidden faces kept hidden.
    ("s07b", "s07", 73, 11, "Static camera, no zoom.",
     "In a hostel room, three young Indian men in dark suits pose like gangsters; the one in the middle wears a long curly "
     "wig and round green sunglasses. The one on the right leans in and whispers in his ear, the one on the left grins, "
     "and the one in the wig tosses his hair and laughs.", ("replace", "1.0")),
    ("s23b", "s23", 121, 11, "Static camera.",
     "Against a pale green wall, a curly-haired young Indian man in a dark t-shirt with an orange knot print laughs behind "
     "his raised hand, his hand covering his face the whole time, shoulders shaking; still hiding his face, he turns his "
     "head away from the camera and waves his other hand at the camera to stop recording."),
    ("s40b", "s40", 97, 11, "Very slow push in.",
     "A bearded young Indian man with glasses stands in front of a wall lit by a projection of bright swirling abstract "
     "colours, with no faces or figures anywhere in the artwork. He gazes into the distance with a dreamy, hopeful "
     "expression, then slowly turns his head toward the camera with a soft smile."),
    # v5 gate (2026-12-05): s28's man turned over, an arm came in from the side, his face changed and the cat's paws
    # opened his vest. He now sleeps on and doesn't move; only the cat acts.
    ("s28b", "s28", 121, 11, "Static camera.",
     "A bearded Indian man in a white vest sleeps on his side on a navy blue bed, his head on a floral pillow, a ginger and "
     "white cat curled against his chest. The cat wakes up, stretches, climbs up onto his shoulder and gently pats his "
     "cheek with one paw again and again. The man keeps sleeping the whole time, frowns a little in his sleep, and does "
     "not move his arms or his body; his vest stays in place."),
]


def retakes():
    lines = ["#!/bin/zsh", "# retakes v2c; Premiere must be closed", "cd /Users/SATYAJIT.MALL/Documents/reels-studio || exit 1",
             "export LTX_OUT_DIR=projects/shadi-embarrassment/renders/ai/scenes", "R=projects/shadi-embarrassment/tools/ltx_run.sh",
             "D=projects/shadi-embarrassment/renders/ai/scenes"]
    table = json.load(open(OUT / "SCENES.json"))
    anchors = {t["id"]: t["anchor"].split() for t in table}
    for rid, src, frames, seed, cam, action, *ov in RETAKES:
        mode, strength = ov[0] if ov else anchors[src]
        (OUT / "in" / f"{rid}.txt").write_text(f"{action} {cam} {LOOK}")
        lines.append(f'[ -f $D/{rid}.mp4 ] || $R {rid} 1500 generate --prompt "$(cat $D/in/{rid}.txt)" '
                     f'--image $D/in/{src}.png 0 {strength} {mode} '
                     f'--width {W} --height {H} --frames {frames} --frame-rate 24 --seed {seed} --distilled --low-ram --no-audio --output $D/{rid}.mp4')
        print(f"{rid}: from {src}, {frames / 24:.2f}s, seed {seed}, {mode} {strength}")
    lines.append('echo "retakes done $(date +%H:%M:%S)"')
    (OUT / "run_retakes.sh").write_text("\n".join(lines) + "\n"); (OUT / "run_retakes.sh").chmod(0o755)


def crop169(im, cx, cy):
    ar = W / H
    if im.width / im.height > ar:
        w = int(im.height * ar); x = int((im.width - w) * cx); return im.crop((x, 0, x + w, im.height))
    h = int(im.width / ar); y = int((im.height - h) * cy); return im.crop((0, y, im.width, y + h))


def prep():
    (OUT / "in").mkdir(parents=True, exist_ok=True)
    lines = ["#!/bin/zsh", "# renders every scene not done yet; Premiere must be closed", "cd /Users/SATYAJIT.MALL/Documents/reels-studio || exit 1",
             "export LTX_OUT_DIR=projects/shadi-embarrassment/renders/ai/scenes", "R=projects/shadi-embarrassment/tools/ltx_run.sh",
             "D=projects/shadi-embarrassment/renders/ai/scenes"]
    table = []
    for sid, f, (cx, cy), frames, cam, action in SCENES:
        if f is None:   # the cat: the Live Photo's first frame
            import subprocess, io
            png = subprocess.run(["ffmpeg", "-v", "error", "-i", str(A / "IMG_8312.MP4"), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                                 capture_output=True).stdout
            im = Image.open(io.BytesIO(png)).convert("RGB")
        else:
            im = Image.open(A / f); im.seek(0); im = ImageOps.exif_transpose(im).convert("RGB")
        if sid == "s46":
            im = im.rotate(180)
        c = crop169(im, cx, cy)
        scale = W / c.width
        c.resize((W, H), Image.LANCZOS).save(OUT / "in" / f"{sid}.png")
        mode = "replace" if scale <= 1.35 else "guide"
        strength = "1.0" if mode == "replace" else "0.85"
        prompt = f"{action} {cam} {LOOK}"
        (OUT / "in" / f"{sid}.txt").write_text(prompt)
        last = frames - 1
        lines.append(f'[ -f $D/{sid}.mp4 ] || $R {sid} 1500 generate --prompt "$(cat $D/in/{sid}.txt)" '
                     f'--image $D/in/{sid}.png 0 {strength} {mode} '
                     f'--width {W} --height {H} --frames {frames} --frame-rate 24 --seed 7 --distilled --low-ram --no-audio --output $D/{sid}.mp4')
        table.append({"id": sid, "photo": f, "crop_scale_up": round(scale, 2), "anchor": f"{mode} {strength}", "frames": frames,
                      "seconds": round(frames / 24, 2), "prompt": prompt})
        print(f"{sid}: {frames / 24:4.2f}s  upscale x{scale:4.2f} → {mode} {strength}")
    lines.append('echo "all scenes done $(date +%H:%M:%S)"')
    (OUT / "run_all.sh").write_text("\n".join(lines) + "\n"); (OUT / "run_all.sh").chmod(0o755)
    json.dump(table, open(OUT / "SCENES.json", "w"), indent=1, ensure_ascii=False)
    print(f"{len(table)} scenes, {sum(t['seconds'] for t in table):.1f} s of picture")


if __name__ == "__main__":
    retakes() if sys.argv[1:] == ["retakes"] else prep()
