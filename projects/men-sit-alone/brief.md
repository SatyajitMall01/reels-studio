# Brief — written by the editor, approved by the director

**Status:** **v5** (Round 5, 2026-11-24/25), built on the approved v4 story with the director's Round 5 notes: more dramatic shots, no repeated shots, the bench recreated, C087 clean, the old man with depth, an ending on his eyes, AI background enhancement, and the colour of his reference reel (a colour-grade reel the director sent) across all shots, with our brown-skinned men kept bright. History: v4 → v4d passed the review gate (`analysis/review_p4d.md`).

## 1. The idea
- **Reel type:** music-montage. **Playbook:** cinematic-montage.
- **Overrides** (director):
  - 25 fps;
  - full 9:16;
  - a low-key street-cinema grade with faces kept readable;
  - AI close-ups and new AI characters/places, labelled;
  - Kolkata footage alongside Bangalore;
  - 4K master + a 1080 Instagram file.
- **Concept:** "Jiya lage na": the heart won't settle. Two cities, one habit: men who sit alone, each holding something he doesn't say (a phone, a call, a prayer he doesn't finish).
- **Arc:** day → late afternoon → the world rushes past → evening → an old man's eyes.
  - Day: men alone at a stall, a bus stop, a bench, a wall; a priest alone before Durga on a Puja night (his face turned away from her); a vendor.
  - Late afternoon: a lone silhouette at a Kolkata jetty, the widest frame, where the song opens up; the river shimmers, a boat drifts.
  - The instrumental gap: the crowd streams past one still man.
  - Night: the bus-stop man again, alone on an overpass with his earphones (the day dissolves into night).
  - The end, at dusk (p5w): the real old barefoot man (C092, rebuilt by AI from his own frames) stands on the pavement and looks ahead; we cut into his face as his eyes lift. A day-for-dusk grade of his real daylight, so it follows the night portrait. (Earlier: 'his eyes look into the lens'; the director chose his real profile frame.)
- **Goal:** recognition and reflection; send it to a man you know.
- **Length:** 30.1 s (Instagram's section of the song).

## 2. Hook (0–3.9 s, the song's intro, no beat)
- A **macro of a single cutting-chai glass** on a stone ledge, the street blurred behind (AI).
- Then **the old bookseller** sitting alone in the window of his blue stall (Kolkata).
- Title "Men and their obsession with sitting alone" (Baskerville) over the opening only, fading out by 3.9 s.

## 3. References → parameters
- The reference creator's reel: locked-off men alone; one serif line.
- Director's frame picks:
  - a cinematic portrait (muted olive-teal, warm skin, shallow depth);
  - a still man while the crowd streams past (long exposure);
  - Adobe's low-key amber frames.
- Research (`analysis/research_cinematic_techniques.md`): locked-off grammar, a real time-blur, motivated push-ins, Murch's Rule of Six.

## 4. Treatment
### Pace and cuts
Song "Jiya Lage Na" (structure in `analysis/song3/`):
- intro 0–3.9;
- voice from about 3.5;
- downbeats 3.92 / 6.22 / 14.81 / 25.80 / 28.07;
- beats 8.89 / 11.89;
- accents 16.51 / 20.87;
- breath 12.0;
- instrumental gap 21.0–23.4;
- the voice returns 23.38;
- the beat ends 28.56.

Every cut is on one of these. 12 shots, 1.6–4.4 s: chai 0–1.60 · bookseller 1.60–3.92 · C083 3.92–6.22 · bench 6.22–8.89 · C087 8.89–11.89 · priest 11.89–14.81 · vendor 14.81–16.51 · dusk silhouette 16.51–20.87 · hero 20.87–23.38 · night portrait 23.38–25.80 · old man 25.80–28.07 · his eyes 28.07–30.09.

### Camera
- **Locked-off everywhere.** Every real shot sits inside its measured clean window (`analysis/footage_review_motion.txt`), and the remaining handheld drift is cancelled with per-frame Position keys (`tools/stab_keys.py`, the preview's Warp Stabilizer "No Motion"; residual ≤ 6 px on every real shot, measured on fixed features):
  - C083 0.3–2.2 (Scale 93);
  - C087 0–2.5 (the **sharp camera file**: the Cinematic bake's depth edge boiled, the director's "glitch"; locked by a per-frame homography on the wall, `tools/lock_similarity.py`; Scale 60, 83 % of the width, so his whole head is in frame (p5e: "wrong frame"), checked against the warp's borders on every frame);
  - Kolkata C104 3.0–5.3 (Scale 90.5).
- **The only move:** the slow push into the old man's eyes at the end.
- **No** zooms, spins, flashes, sweeps or slits.

### Transitions
Hard cuts; one dissolve (day → night, time passing: 10 frames centred on 23.38 as the voice returns, into the night portrait); a cut-in on the 28.07 downbeat from the old man to his eyes; the fade to black over the last 20 frames.

### Effect list
| # | Move | Where | Why |
|---|---|---|---|
| 1 | Long exposure, stacked like a photographer's: a crisp base from the mean of his clean real frames (no median plate, no face lift: the director saw a smeared, glowing face on p5c), with 1/8 s motion streaks (12 frames of a 96 fps interpolation) keyed to motion only. p5r (director: "seems [he] is floating"; he picked "C: blocked" from a B/C A/B): the walkers are in front of him, so they pass in front of him. The one who crosses him at about 21.7–22.2 s blocks him for about half a second like a real passer-by (ghost opacity rising to 0.97 round him, `--boost`; no protection matte, no lift). Soft contact shadows under his seat and sandals (`--contact`), and the step, dog, sack and shutter he sits among stay sharp (`depth_lens.py --zone 0.21`). Superseded: "walkers pass behind his silhouette" (p5d–p5p) read as pasted on; a half-strength veil (p5q) read as a double exposure | 20.87–23.38, the instrumental gap | the reel's thesis: the world rushes, he doesn't (the director's reference) |
| 2 | True slow motion (2×) on the real chai pickup: the 100 fps Pexels clip, frame pairs blended (natural motion blur), so the handheld sway reads smooth (director: real footage, enhanced; p5v) | 0–1.6, under the title | a hand picks up one glass of chai: the ritual before sitting alone |
| 2 | Dissolve, 10 frames | 23.38 | the day passing into night |
| 3 | Slow push-in to the eyes (AI) | 28.07–30.09 | the ending the director asked for |

- **Real sources over generated (p5u, director: "this looks fake … use reference of original video … stock images or more realistic use of AI"):** the chai opener is real stock footage (Pexels 40764703 by filmsbyvinay, Pexels licence; credit in the IG caption is optional but kind); the old man and his face are AI (labelled) generated FROM his real C092 frames, so face, street and daylight come from the camera. The night portrait stays AI.

### Colour
- **Look: the director's reference reel** (a colour-grade reel the director sent), measured on its own stage frames (`analysis/ref_kowalsky/`) and rebuilt in `tools/ref_look.py`:
  - **tone:** an S on luma, lifted after the director's "too dark" (the reel's median is about 0.29; blacks held at p2 ≤ 0.03, highlights held);
  - **hue vs hue:** yellows and oranges → rust; greens → olive-teal; blues → deep teal;
  - **hue vs sat / luma:** rust up; greens and blues denser (subtractive);
  - **split tone:** teal density in the shadows, warm highlights.
- **One balanced grade (p5l–p5m, director: "fix colour grading", chose "A: balanced, lighter"):** every shot is first balanced to one target (multiplicative white balance on R/B plus a saturation scale; it only cools or calms, never warms), then takes the same look at 0.45. Day target mid R−B +0.04 / sat 0.24; dusk and night +0.08 / 0.30; the jetty silhouette keeps its gold (+0.15); the priest under temple lamps keeps their warmth (+0.15 / 0.50, p5n).
- **Even grade on the real shots (p5h–p5j, director: "patchy colour grading"):** bookseller, C083, bench, C087, the priest and the hero take the look evenly: no subject matte, no face or skin key, no relight.
  - One exposure per shot puts each face at or near the camera's own level.
  - Skin-safe hue curves (no orange → rust rotation, a smaller orange saturation boost), so brown skin stays brown without any key.
  - The AI shots keep the full look with a soft subject ellipse.
- **Exposure normalisation:** one gain per shot before the look (the shot's 90th percentile → 0.78, at most ×1.45), so dark shots aren't crushed by a curve built on a bright overcast frame.
- **Tone only on the dusk sky and the chai bokeh:** hue-selective moves contour on smooth 8-bit gradients.
- **Clarity:** the bookseller and C083 get a Topaz 4K enhance (director: "the character on the left looks better"). C087 doesn't: Topaz read as AI and waxy to the director (p5e). C087 is the 4K camera file downscaled (natively crisp). C087's pinstriped shirt moiréd after the downscale and gets a shirt-only anti-alias (`tools/shirt_aa.py`).
- **Depth of field (p5j, director: "natural aperture and progressive blur"):** a real depth map, not a guess from frame height.
  - Depth Anything V2 Small, local ONNX (`models/`, Apache-2.0).
  - Thin-lens blur proportional to each pixel's inverse-depth distance from his plane, with a disc aperture kernel in linear light (lights become round bokeh). The background is gathered without the man (no halo); he stays the real footage (`tools/depth_lens.py`).
  - **Background only (p5o, director on the bookseller: "the blur is not natural"):** only what is behind the man blurs (`--near 0`); anything nearer (road, kerb, paving, leaves, steps) stays as the camera saw it. Blurring the foreground too had made a tilt-shift band on long-lens street shots.
  - Applied to bookseller, C083, bench, C087, the priest and the hero, each with a far-background radius from what is physically behind him (6–18 px). On C087 the wall right behind him stays nearly sharp. The AI shots with far backgrounds and the dusk silhouette were already right.
- **Premiere grade method (2026-11-27, director: "learn how to colour grade in Premiere, cinematic, by each frame's colours, make the video uniform"):** `analysis/research/premiere_grading_method.md`. Correct each clip, match every clip to the hero reference 04_C087 on scopes (black point 0.00–0.03, white roll-off p98 0.75–0.92, skin on the 123° line ± 6°, near-neutral tint), then the reference look once on V3. One Lumetri per V1 clip set by script, ASC CDL for shadow tint, check renders measured with `tools/scopes.py`. **Director's decisions (sheet `analysis/grade_decisions/decisions_sheet.jpg`):**
  1. **The priest calmer:** toward the temple target (saturation about 0.36, warmth about +0.10 before the look), still warm and lamp-lit;
  2. **Faces to one level by lifting the real ones:** the AI faces stay as they are (he liked the old man's clarity); the shaded real faces (C087, the hero, C083) are lifted with Shadows, not Exposure, so the walls and street around them don't burn;
  3. **Dusk orange kept:** the old man's and his eyes' orange is the scene's light (lamps, bokeh), not a cast; no Hue vs Sat cut.
- **Premiere:**
  - Lumetri Basic + RGB Curves for the tone;
  - Hue vs Hue / Hue vs Sat / Hue vs Luma curves for the hue moves;
  - Color Wheels for the split;
  - a masked Lumetri (subject) per shot for the relight.

### AI-generated shots (labelled; Higgsfield: Kling 3.0 pro, GPT Image 2.6 for relit/refocused start frames)
| Shot | What | Source |
|---|---|---|
| ~~00_NEW_chai~~ | replaced in p5u–p5v by real stock (00_STOCK_chai: Pexels 40764703, a hand picks up a glass of chai) | (no longer AI) |
| 03_AI_bench | the bench man, close and clean | Kling from the 1.6× crop of C073 |
| 06_C095 | the vendor at his stall, crisp, the toys just behind him slightly soft | GPT Image re-shoot of his frame at 50 mm f/2.8 (his clarity, optically correct gradual depth) → Kling |
| 07_AI_silhouette | a lone man at a Kolkata jetty railing in the golden late afternoon, Howrah bridge; the water shimmers, a boat drifts, birds cross | text-to-video (new; regenerated with visible life) |
| 08_HERO_longexp | the steps man sits while walkers pass as long-exposure figures | Kling from the C097 frame + stacked long exposure |
| 09_AI_portrait | the bus-stop man at night, profile, earphones, overpass railing, progressive city bokeh | p5j re-shoot (director: "looks AI, blur not natural"): GPT Image 2.6 with unretouched skin and progressive lens depth → Kling with the still as start and end frame (camera locked, lips closed) |
| 10_AI_oldman | dusk (graded): the real old barefoot man (C092) stands by the scooters and looks ahead; camera locked | Kling 3.0 pro from his REAL C092 frame at 2.0 s (start image), locked off, background-only depth lens, day-for-dusk grade (p5u–p5w) (8.75 credits) |
| 11_AI_eyes | his real face in close-up (profile): his eyes lift and look ahead | Kling 3.0 pro from his REAL C092 face crop at 2.0 s, background-only depth lens, day-for-dusk grade (p5u–p5w) (8.75 credits) |

- **Real, not AI:** the 11.89–14.81 slot is the director's own Puja footage (Oct 20 C050, a priest alone before Durga), picked over seven Pexels clips (p5n; `analysis/hands_pick/`). It replaced the C095 hands crop (director: "something more impactful"); the AI hands before it read as weird (p5c). Framed at Scale 72.5 (69 % of the width; he is small in the medium frame), locked off by Position keys, Vision person matte + depth-map lens blur.
- **Credits:** 330 (ledger; p5n spent none). The director approved the portrait re-shoot and its locked re-run past the ~300. The 4K pass on the AI shots at the final build will need more, or Kling's 4K mode.
- **Instagram AI label:** ON.

### Type
Title only, over the opening: Baskerville, two lines, cap height 53 px, on a soft dark band (60 %), 0.2–3.9 s.

### Sound
"Jiya Lage Na" (Sona Mohapatra, Ravindra Upadhyay; Talaash), an Instagram library song added at upload.
- **Guide copy:** `assets/music/jiya_lage_na_ig_preview_guide.m4a`.
- **Deliverables:** `_mix` (archive) and `_IG` (silent).
- **Natural sound:** muted. **SFX:** none.

## 5. Shots
`analysis/edl_v5.json` (v4d: `analysis/edl_v4d.json`; v4: `analysis/edl_v4.json`).

## 6. Must / must not
- **Must:**
  - every man is a different man, except the bus-stop man's night callback and the old man's cut-in to his eyes (both asked for by the director);
  - no shot runs past its clean window;
  - no face cut by a frame edge in a medium shot;
  - faces readable;
  - cuts on the song's structure.
- **Must not:**
  - decorative transitions;
  - punch-ins on night footage;
  - grain or sharpening;
  - the reference's audio.

## 7. Open
- **The final 4K build:** the grade has to be reproduced (Premiere Lumetri with masks, or baked per shot).
- **Credits for the final 4K:** the director decides between more credits for Topaz on the AI shots, or Premiere's own upscale.
