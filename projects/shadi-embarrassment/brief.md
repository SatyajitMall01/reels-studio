# Brief — written by the editor, approved by the director

> Claude writes this file after the interview and footage analysis. The director only answers questions, shares references, and approves. Don't fill it in by hand; ask Claude to change anything.

**Status:** **v2.1, 2026-12-05.** v2 replaced v1b ("Terms & Conditions"). Director: rethink the storyline, mood board and music by the mood of a self-narrated, funny-humiliating video; make it cinematic and real-looking; build it end to end.
**v2.1 (director, after the v1 print cut):** "I don't need a slideshow. I want proper 2 minutes of AI video … every photo should be referenced to create a scene around it, complete AI scene on the same characters." So every photo is now a **full-frame AI scene** (LTX-2.3 local), not a print. The parts of this brief that described prints are rewritten below; the story, narration, music and look are unchanged.

**v3 story (the v5 cut), 2026-12-05.** Director, after v4: "can the story be better?" and "write the storyboard properly, mood board and the storyboard … show both the stories … then come up with a final script and result." Two stories were boarded (`renders/boards/boards_v5.html`, git-ignored): A, a courtroom roast, and B, the v4 biopic tightened. **Final = A plus B's sleep callback.** This section overrides §1–§4 below where they differ; the rest stands.
- **Concept:** *The People vs. [GROOM].* On his wedding day his friends take him to court; he defends himself, in his own voice, to "My Lord", and every album photo is an exhibit against him. Each joke is about what a photo proves, not a film quote.
- **Arc:** voice on black → title → the accused → four charges that escalate (sleeping on duty, three exhibits; crimes against fashion, a beat montage; fraud, the chocolate ad; disturbing the peace, the dance and stand-up videos) → the defence (his witnesses are the friends) → the verdict (guilty; sentence: life; accepted "after careful thought", a callback to the sleeping charge) → his own last line → "Case closed."
- **Music:** "Investigations" (Kevin MacLeod, CC BY 3.0) for the trial; Pachelbel's Canon (3 violins, Michael Fischer v. Mollard, CC BY 4.0) from the defence. These are the director's round-2 picks. Four drop-outs.
- **Type:** Didot title and end card; exhibit tags (top bar) and charges (bottom bar) in American Typewriter, manila; a red GUILTY stamp at the verdict (a designed type move).
- **New scenes:** s10 (#10, asleep with his glasses on, 2018) and s13 (#13, the loud shirt on a balcony, 2019), LTX local, static camera.
- **Effect list additions:** the GUILTY stamp; a two-look fashion montage cut on the music's beat (two beats each); the rest as v4 (slowed scenes, dissolves inside a charge, dips between charges, hard cuts on punchlines).
- **Target length:** about 1:40, with room after each punchline for the hall to laugh.

Conventions: the groom is "V." and the bride "the bride" in this tracked file. Names, the script and the film lines live only in git-ignored files (`audio/vo/script_v2.md`). Photo numbers are album order (`analysis/album_inventory.md`).

## 1. The idea
- **Reel type:** hybrid. The narration (V.'s cloned voice) leads; CLAUDE.md §4b applies (cuts on clause onsets, no dead air). Score under the voice.
- **Voice pacing:** tight, comic timing.
- **Playbook:** story-montage, the closest (one recurring character, a story told by a narrator). **Overrides, each with its reason:**
  1. **16:9 1920×1080 for a wedding screen**, with a 2:1 letterbox (1920×960 picture, 60 px bars; v2.1, was 2.39:1). CR-20261204-shadi-embarrassment-photo-story-16x9-ltx.
  2. **First-person narration by the subject, in his own cloned voice** (consent: `raw/consent/`, non-commercial only).
  3. **Every photo becomes a full-frame AI scene** (v2.1, the director's call; was "archival prints"). Generated at 1280×704 and scaled 1.5× to the frame: a deliberate break of v1's "never upscale", accepted because the director wants motion over pixel count.
  4. **Mock-epic score:** the playbook's sound section is provisional, and the comedy needs the grand-score-versus-reality contrast.
  5. **AI is the picture, not an effect:** 17 LTX scenes, local, no upload; disclosed in the credits.
- **Concept:** *[GROOM] — The Untold Story.* A mock-epic biopic narrated by the groom himself. He tells his life like a grand Bollywood biography (solemn voice, epic score, chapter titles, scope frame, film grade); every grand claim is deflated by the evidence on screen. The joke is the gap between how he tells it and what we see.
- **Arc:**
  - cold open + title;
  - six chapters (The Beginning · The Sleeper · The Style Icon · The Actor · The Dancer · The Comedian), each a grand claim then a deflation;
  - the turn: the music falls away, then "these people", the friends 2015 → today;
  - the finale: the crown, the wedding, the bride.
- **Goal:** the room laughs at V. all the way through, then goes warm at the turn. Embarrassed and loved, never humiliated.
- **Audience:** wedding guests on a big screen. Family-safe by default (no drinks, no shirtless, no religious edit).
- **Target length:** about 1:50 (the director's maximum). The VO sets it: see EDL v2.

## 2. Hook (0–6 s)
- 0–3 s: black. V.'s voice alone (the director picked a voice-only intro): "हर महान इंसान की एक कहानी होती है। मेरी कहानी, थोड़ी अलग है।"
- Then the title card **[GROOM] / THE UNTOLD STORY / (some stories should have stayed untold)** lands on Five Armies' first percussive hit.
- **Override of CLAUDE.md §4a:** the first picture comes at about 5 s. A biopic cold open is a voice on black; the motion in the hook is the title landing on the hit.

## 3. References → parameters
No reference reel. The look is a biopic-trailer grammar (scope letterbox, serif chapter titles, archival prints, a slow push), measured against the director profile: hard cuts, steady camera, clean pictures, no upscaling.

## 4. Treatment
### Build route
- **v2 (this round): an offline full cut**, `tools/build_reel.py`, from the finished narration and the scenes in `renders/ai/scenes/`, so the director judges the whole film on the phone. (v1 was the print cut, rejected as a slideshow.)
  - **Grade:** Adobe's own `Fuji F125 Kodak 2393 (by Adobe).cube` blended at 40 % plus a light vignette. That's the same file as the scriptable Premiere preset "Fuji F125 Kodak 2393 (by Adobe)" (effects-playbook §A3, `f125_2393`), so the preview look is the real look.
  - **Per-photo primary:** partial grey-world white balance and an exposure nudge toward a shared midpoint (night photos keep their exposure, §A0).
- **On approval: the Premiere finish**, the director's standing preference ("real Lumetri cinematic grade + measured shot matching"):
  - a 1920×1080 30 fps sequence;
  - one `color_correct` + script Lumetri per clip, matched to a hero shot on scopes;
  - the F125/2393 preset on the V3 adjustment layer at 40 %, which takes the director's one manual click to create the layer;
  - exported stills checked against measured numbers.

### Pace
- The narration drives the cut (§4b): shots change on clause onsets inside a line, and a beat ends 0.2–0.9 s after its line.
- Chapters open with a 9-frame dip to black and a chapter title in the lower bar (2.5 s).
- Average shot is about 2.5 s; the longest holds (the finale) are about 5 s.

### Picture
- **Frame:** 1920×1080, 2:1 picture (1920×960) between black bars. The bars carry only type.
- **Scenes:** each photo is the opening frame of a 3–5 s LTX scene at 24 fps; full frame, with a slight push (2 %). A scene is cut short (`max_s`) where the model starts drawing a face the photo hid or smears. **v4 (director's note on v3: shots started on a still frame, cuts felt jumpy):** every scene starts on its first moving frame, never holds the photo and never freezes; a scene shorter than its slot is slowed with motion-compensated in-betweens (0.67–0.98, see the effect list). s40b is framed from the top of the scene (his eyes sit at its top edge).
- **Camera:** whatever move the scene's prompt asks for (push, orbit, follow, static); no added shake.
- **Real clips** (#26, #27 dance with their own sound; #29 stand-up line) play at real speed in a window 92–96 % of the picture height over a blurred fill of themselves. The stand-up is cropped waist-up (no wall painting), the friends' shot cropped to their faces (a drink at the frame's edge is cropped out).

### Effect list (designed moves)
| # | Move | Where | Why |
|---|---|---|---|
| 1 | **Full-frame AI scenes** (LTX local, disclosed in the credits) | all 17 photos in the cut (table below) | the director: "complete AI scene on the same characters in the photo", "not a slideshow" |
| 2 | **Music drop-outs** (§F, an edit of the score) | under the punchlines of lines 05, 08 and 10, and (v4) in the pause before line 20's last word, with a smash cut to the end card | comic timing: the score dies under the deflation |
| 3 | **Double exposure / long dissolve**, 1 s (§D) | 2015's two friends (#1) dissolving into today's gang (#46) at the start of line 16, both moving | time passing; the director loves the look ([[director-double-exposure]]) |
| 4 | **Dissolves, 8 frames** (v4) | scene to scene where no punchline needs the hard cut: s14→s36, s46b→s07b, s07b→s34b, s41→s40b; dips to black 8 frames each way; a 0.5 s fade from black into s01 | the director: "the transitions … feel a little jumpy" |
| 5 | **Slowed scenes** (v4, motion-compensated in-betweens) | s04 0.95, s28 0.92, s14 0.83, s36 0.86, s47 0.92, s23b 0.82, s42 0.81, s01 0.71, s46b 0.67, s07b 0.86, s41 0.77, s40b 0.88 | fills each line's slot without freezing; s03 and s36 also have LTX's 4-frame step evened out |

Not used: speed ramps, shakes, whips, flashes, light leaks, grain, sharpening, upscaling.

### AI shots (LTX-2.3 local)
**Rules (v2.1):**
- the first frame is the real photo, cropped 16:9 around the people (`tools/scenes.py`). A crop needing ≤ 1.35× is pinned ("replace"); a small WhatsApp photo is a strong guide (0.85), so the model redraws its detail;
- same room, people and clothes; the room may extend past the photo's edge;
- a scene's action is the photo's story played forward (the director: "moving, snuggling, turning … not little glimpses");
- **no face the photo hid**: a scene ends before the model draws one (s36 at 3.2 s; s34 retaken);
- no AI on the shirtless photos; family-safe picks only (no drinks, bong or beer label);
- each scene is checked at full size by the editor (start, middle, end, and every move that turns a head) before it's used;
- credited at the end ("Some photos brought to life with AI").

**Scenes** (all LTX-2.3 local, q4, distilled, 24 fps, 1280×704, seed 7 unless noted; prompts in `renders/ai/scenes/in/`):
| Scene | Photo | Action | Used |
|---|---|---|---|
| s41 | #41 | hero by the pool, arms wide, camera orbits | intro; fin2 tail |
| s03 | #3 | superhero X pose, breaks into laughter | The Beginning |
| s04 | #4 | two friends asleep snuggle closer (faces touch at the end) | The Sleeper |
| s28 | #28 Live Photo | the cat wakes him | The Sleeper |
| s14 | #14 | headband skincare routine, blows a kiss | The Style Icon |
| s36 | #36 | Santa walks and waves; ends at 3.2 s | The Style Icon |
| s47 | #47 | runway walk and pose | The Style Icon |
| s20 | #20 | chocolate ad: bite, bliss, thumbs up | The Actor |
| s23b | #23 | blooper: laughs behind his hand, turns away (retake seed 11, cut at 4.1 s before his face shows; the seed-7 take drew the face his hand hid) | The Actor |
| s05 | #5 | bad dance in a doorway | The Dancer |
| s42 | #42 | office canteen, slumps onto the table | The Dancer |
| s01 | #1 | 2015, two friends walk to the camera at night | the turn |
| s46b | #46 | three on the rug laugh and wave, static camera (retake seed 11: the seed-7 camera rotated and melted a face) | the turn (dissolve from s01) |
| s07b | #7 GIF | three in suits, the whisper (retake seed 11, static camera, photo pinned; plays to 2.1 s: the seed-7 push-in redrew the faces) | the turn |
| s34b | #34 | the hug at the rock, his face kept on the rock (retake seed 11: seed 7 drew his hidden face) | the turn |
| s43 | #43 | the crown: straightens the tiara, queen wave | finale |
| s40b | #40 | dreamy gaze at the art wall, turns to camera (retake seed 11: seed 7 grew a cartoon face in the wall art) | finale |

Not used from v1: AI-1 cat extend, AI-2, AI-3 and the v2 768×1024 takes (superseded by the scenes).

### Type
- Didot: the title 190 px; chapter titles 36 px, tracked caps, in the lower bar; years (2015, 2021) in the upper bar.
- End card: **शादी मुबारक हो, [GROOM]** (Kohinoor Devanagari) / a famous Hindi film line as the tagline (text in the git-ignored `analysis/private_names.json`)
- Credits card:
  - AI-voice and AI-photo disclosure;
  - music credits (CC BY);
  - "Made with love by the boys".
- English subtitles for the Hindi narration are **not** in v1. They're an option: the director reads every line first (`subs_translate.py`).

### Sound
- **Score A:** "Five Armies", Kevin MacLeod (CC BY 3.0, earshot #1 for "grand heroic film score", z +4.2). It enters on the title hit and carries the chapters, ducked under the voice by a sidechain (music-only gaps sit 7–12 dB under speech). It drops out for the three punchlines and the dance clips, and fades out under "पर इस पूरी कहानी में…".
- **About 1 s of near-silence**, then **Score B:** "Quiet Raga", Nimisha Shankar (CC BY 4.0, earshot's warmest, z +5.5) under the friends and the finale, fading under the credits.
- **Cut-in sound:** no sound effects are placed. The music edits themselves (drop-outs) carry the comedy, so `sound_plan.py` has nothing to place.
- **Mix:** −14 LUFS, true peak ≤ −1 dBTP (−1.5 target).

### Studio tools and lessons in use
| Studio piece | Used how |
|---|---|
| Restraint default (§0) | three designed moves only; real-speed clips; no grain, sharpening or upscaling |
| Camera-true + one look (§A0, §A3) | gentle per-photo primary, then one film look for all; the Premiere finish matches shots on scopes |
| Film-look table (`look_preview`) | the exact F125/2393 LUT and its Premiere preset route |
| VoiceStudio rules (`vo_render.py`) | clone with a consent record, non-commercial engine, every line transcript-checked, finished by `tools/vo_finish.py` (denoise + pitch-based onset trim) |
| LTX (HQ test) | extend for real clips, short moves for stills, Premiere closed, generation window logged |
| film-emulation-prompts | LTX prompts describe the scene ungraded, with the camera still and nothing new added |
| Double exposure (director memory) | the one long dissolve at the turn |
| Music by mood, measured | earshot ranking against the brief's moods; beat grids (`gemini_audio_and_beat_analyzer.py`) |
| Review gate | `verify_render` (the 1080×1920 row is an expected fail), `watch.py` sheets, `reel-reviewer` agent, plus the editor's own 100 % crops of every AI shot ([[director-depth-and-gate]]: the gate isn't trusted on AI alone) |
| `caption_lint` | reading rate of title, chapter and end cards (no boxes: the 9:16 frame doesn't apply) |
| Not applicable here | pause_map (no slow narration); camera_fidelity (photos, not camera clips); cine_bake / depth (no Cinematic mode, no added depth); stacked layout, graphic blocks (16:9 type is our own); sound_plan (no effects to place); style profiles (none fits a comic biopic) |

## 5. Pictures
The full shot list is in the script table (`audio/vo/script_v2.md`) and in EDL v2 (`analysis/shadi_v1_edl.json`, written by the build).

## 6. Must / must not
- **Must:**
  - V. in every chapter;
  - the friends as they are;
  - photos never upscaled;
  - narration on clause onsets;
  - AI and voice disclosed in the credits;
  - non-commercial use only;
  - names only in git-ignored files.
- **Must not:**
  - a slideshow (static photos one after another);
  - jokes about the bride or her family;
  - drinks, shirtless or the religious edit;
  - transition sound effects or whooshes;
  - any change to identity or body.

## 7. Open questions (for v1 notes)
1. English subtitles for the Hindi narration?
2. The bride's name for the end card?
3. The screening specs (projector or LED, laptop or USB) and the wedding date.
