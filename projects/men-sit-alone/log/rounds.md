# men-sit-alone: earlier rounds (moved from project.md, 2026-11-25)

## Round 0 — Setup (2026-11-15)
- Started from the HQ session on the director's request; only the working title is known.
- Studio v0.12.0 (in the working tree, not yet committed): restraint by default; pregate runs `quality_probe.py` against `studio/reference-targets.json` (the "Reel Concepts" collection: median temporal noise 0.08, motion 1.8, 23 of 30 horizontal frames). Night footage: no punch-ins tighter than 80 % width. Landscape footage: the 16:9 film frame is offered first.
- Director profile read: handle @satyajitmall, DIN Condensed Bold fallback, camera-true taste, Blackmagic Cam on iPhone 17. Branding not re-asked.
- No shoot folder for this reel under `~/Documents/Video /` (only KOLKATA2026, Puja/Pujo Oct 15–21, Pujo ki Sobar, Uski Ankehe).

## Round 1 — Interview (asked 2026-11-15)
Questions put: who speaks (→ reel type / playbook) · what viewers should feel or do · length · soundtrack route · in text: the idea in 1–2 sentences, what the clips show and where they are, who it's for, 1–3 references.

### Answers (2026-11-15)
| Question | Answer | Means |
|---|---|---|
| Who speaks | No speech, music only | reel type `music-montage`; playbook `cinematic-montage`; no transcription; beat grid from the guide audio (`gemini_audio_and_beat_analyzer.py`) |
| End feeling | Feel it, reflect | quiet, lingering ending; no hard CTA in the picture |
| Length | About 60 s | longer than the 30–45 s default; runtime follows the chosen audio section |
| Soundtrack | Instagram audio at upload | cut to a stereo guide copy; check the audio's IG page (library song or "Original audio", creator) in Phase 1, not at posting |

Still open (asked in chat): idea, footage location, audience, references, which audio.

## Round 1 — Transition research (2026-11-22)
- Director asked for an analysis of "street cinema transition effects" from their Google Images search.
- Read: ~30 image results, 4 articles (Adobe, Mosaico, Lightworks, Dreamina), 1 IG tutorial reel (byrvm_contentcreation, Spring app, freeze-and-blend).
- Finding: about two thirds of the results sell overlay packs; no article gives street technique; the cut is everyone's default.
- Proposal: occlusion cut as the signature device (planned in the EDL, so outside the effect budget), 1–2 pose matches, ≤ 1 slow dissolve, Dip to Black at the end. Shot notes in §4 of the doc.
- CR to file if adopted: "occlusion cut" + "pose match" in effects-playbook §D, and a tool that finds occlusion frames.

## Round 1 — Transition pipeline decision (2026-11-22)
- The director asked to learn the cinematic transitions on Instagram and rebuild them from their footage with AI + Premiere + After Effects, all in 4K.
- Research: captions of 40 top "cinematic transition" posts; 3 reels watched frame by frame (harshhh.verse Indore 204K, jihadk__ cut-out 192K, joshua.esca Higgsfield 32K). 10 families catalogued in `analysis/transitions/ig-cinematic-transitions-pipeline.md`. Suggested reference: harshhh.verse "Just another day walking the streets of Indore", which has a man sitting alone on a night platform, a 16:9 frame inside bars, and a phone-UI overlay.
- Answers: any clip may be uploaded to AI · 250 credits + $10 for this reel · 4K master + 1080 IG · calm light-led transitions plus one fast build.
- CR filed: `studio/change-requests/CR-20261122-men-sit-alone-transition-pipeline-4k.md` (new transition-montage playbook, AI as a transition tool, 4K pipeline, upscale exception, AE light job types, transition teardown, video mattes, per-reel AI caps).

## Round 1 — Phase 1: footage and reference (2026-11-22)
- `ingest_report.py --scan`:
  - HEVC 8-bit; 30 fps × 23, 25 fps × 9; 19 Cinematic-mode clips; 2 VFR; 9 green casts.
  - **Measured flicker ≥ 1 %** on C067, C075, C076, C080, C084, C085, C086, C088 and **C089 (4.5 %)**. The daylight ones don't matter; avoid C089, which C090 replaces.
- `analyze_footage.py`: overview sheets and summary. Orientation checked by eye both ways: 16 clips need +90, 12 need −90, 4 are vertical (`analysis/orientation.json`).
- Reference teardown: 8.94 s, 3 cuts, median shot 2.24 s, 0 flashes, luma 0.24, R−B −0.055, −14 LUFS.
- **Audio page checked (Phase 1 rule):** Original audio by framesbysrijan, 8.8 s, used in 279 reels. It's a clip of "Kaahe Mose" (Priyansh). **The audio is shorter than the planned 60 s**, so this goes to the director in Round 2.
- The reference has **no transitions**, while the plan is light-led transitions plus one build. Noted for the director, not re-asked.

## Round 2 — Director answers (2026-11-22)
| Question | Answer | Means |
|---|---|---|
| Audio / length | **A different song**, ~60 s | Not the reference's 8.8 s audio. I research songs that fit the story; the director picks; IG library song at upload, cut to a guide copy the director supplies (CLAUDE.md §4c) |
| Framing | **16:9 film frame** | whole landscape frame in bars inside 9:16 (effects-playbook §B option B); title in the bars; C087–C090 (vertical) need their own treatment |
| Frame rate | **25 fps** | brief override of CLAUDE.md §3 "most common rate": 30 fps clips interpreted to 25 (17 % slower, calm), 25 fps clips true speed; natural sound pitch shift irrelevant (music-led) |
| Title | **"Men and their obsession with sitting alone"**, centred serif | the trend's line, kept on screen like the reference; serif type sheet before the brief |

## Round 2 — Song (2026-11-22)
- Researched the audio on 20 top "men and their obsession with sitting alone" reels (`analysis/music_shortlist.md`). All the candidates are Instagram library songs.
- **Director picked: Mukesh · "Main Pal Do Pal Ka Shair Hoon"** (Instagram library song, added at upload). Its source: Kabhi Kabhie, 1976; music Khayyam, lyrics Sahir Ludhianvi.
- Effect on the plan: the song is slow and has no build, so the "one fast build" decided earlier becomes a gentle swell, or is dropped. This is flagged for the brief.
- **Needed from the director:** a guide copy of the exact Instagram audio from 0:00 (a screen recording of Instagram playing it is fine), saved in `assets/music/` or `references/`. The EDL and beat grid can't be planned without it (CLAUDE.md §4c).

## Round 2 — Look and title (2026-11-22)
- Look sheet (`analysis/looks/looks_sheet.png`): 4 stills (C073 park, C083 bus stop, C090 night scooter, C095 vendor) × camera, Fuji Eterna→3510, Kodak 500T→2395, Mono, all at 30 %. **Director picked camera-true.**
- Type and framing sheet (`analysis/looks/type_framing_sheet.png`): Baskerville, Hoefler Text and Cochin over the picture, and Baskerville in the top bar. Over the picture, the title covers the man on centred shots. **Director picked Baskerville in the top bar.**
- Round 2 is now complete except the music file.

## Round 1 — Proposal (2026-11-23)
- **Guide copy:** downloaded with the director's OK. Instagram's 30.1 s preview of the library song (/reels/audio/215580506416842/, 185 KB) is in `assets/music/main_pal_do_pal_ig_preview_guide.m4a`. The web player has only 30 s, so the **reel is 30.1 s** (director: "~30 s on this section").
- **Hook options** (recommended first):
  1. the title over the quiet park lawn, 0–2 s, then the first line lands on my legs at 2.00 s;
  2. open straight on the POV legs (cut the 2 s lawn; 28 s);
  3. open on the bus-stop man C083 (strongest image) and move the lawn to the end.
- **EDL v1** (`analysis/edl_v1.json` → `edl_v1_baked.json`; 5 Cinematic spans baked):

| # | clip | reel in–out | src in | text / action | V1 move | V5 | transition out | SFX |
|---|---|---|---|---|---|---|---|---|
| 1 | C068 lawn | 0.00–2.00 | 8.0 | title on | none | bars + title | cut | – |
| 2 | C066 POV legs | 2.00–5.84 | 3.0 | L1 | none | " | cut | – |
| 3 | C073 bench men | 5.84–10.31 | 1.5 | L2 | none | " | cut | – |
| 4 | C083 bus stop | 10.31–14.58 | 1.0 | L3 | none | " | cut | – |
| 5 | C087 wall (vertical) | 14.58–18.70 | 1.0 | L4 | none | " | **light sweep (E1)** | (A/B soft whoosh) |
| 6 | C093 porter | 18.70–20.39 | 0.8 | contrast | none | " | cut | – |
| 7 | C095 vendor | 20.39–22.31 | 2.0 | | none | " | cut | – |
| 8 | C097 steps | 22.31–23.47 | 0.0 | | none | " | cut | – |
| 9 | C096 doorway | 23.47–26.15 | 0.0 | | none | " | **natural wipe (E2)** | – |
| 10 | C090 night scooter (vertical) | 26.15–30.09 | 1.0 | close | none | " | **fade 40 f (E3)** | – |

- **Runtime:** 30.08 s, 752 frames at 25 fps.
- **Storyboard:** `analysis/storyboard_v1.jpg`. **Preview:** `renders/previews/men-sit-alone_p1.mp4`, phone copy `_p1_phone.mp4` (28.3 MB). The preview is the camera's colour with hard cuts; E1 is built later in After Effects as the 4K transition sample.

## Round 1b — Director notes on p1 (2026-11-23)
1. "Still the footage and song do not match"
2. "AI enhancements, where are they?"
3. "Where are the transition effects?"
4. (mid-turn) "If the footage doesn't match, you can use some stock footage"
5. (mid-turn) "Take the raw video, extend it and edit it or add elements to it using AI, the same footage"

## Round 1b — Changes made (p2)
1. **Song match:** I measured the song properly (63 BPM; ~4 s sung phrases starting at 2.0, 6.5, 10.6, 14.6, 19.9, 24.2, 28.2 s; instrumental gap at 18.9–19.9 s). p1 had cut mid-phrase 6 times and chopped the market into 1–2 s pieces. In p2, **every cut is on a phrase onset, one man per phrase**, 9 shots (`analysis/edl_v2.json`). Dropped: C093 porter, C096 doorway.
2. **AI:** two Higgsfield Kling 3.0 pro pieces from the director's own frames:
   - **blossoms added** to the POV legs shot (02_AI_C066);
   - the 1.2 s man-on-steps shot **extended** by 2.8 s (08_AI_C097ext; the real-to-AI join is seamless).

   17.5 credits, logged in `studio/ledger/higgsfield-credits.jsonl`. Both match their camera frames (luma within 0.01).
3. **Transitions:** 7 light-led transitions (3 blooms, 3 light sweeps, a letterbox slit with a glowing line in the instrumental gap) plus the fade, drawn into the preview by `tools/transition_fx.py`. Strip: `analysis/p2_check/transitions_strip.jpg`. The final is built in After Effects at 4K.
4. **Stock:** allowed and noted. Not needed for v2; offered per phrase in the brief's open questions.
5. **AI on raw footage:** done for 2 shots (5 above). More pieces wait on the director's picks.
- **Not done:** the 4K upscale of the AI pieces, the After Effects builds, the Premiere build, and a light denoise (open question: the camera's own noise).
- **Checks:**
  - verify_render PASS (p2 and phone);
  - motion_audit PASS;
  - `window_check` PASS on 9/9.

  frame_scan and camera_fidelity still false-FAIL on the bars (CR filed).

## Checkpoint 1 — approved (2026-11-23)
- The director approved p2 (`analysis/edl_v2.json`, `analysis/transitions_v2.json`, both AI pieces). The brief v2 binds.
- The build starts: Topaz 2160p upscale of both AI pieces, 4K transition overlays, Premiere 4K sequence.

## Round 2 — Build (2026-11-23)
- **AI pieces:** Topaz 2160p upscale of both AI pieces, 10 credits (Kling 24 fps → interpreted to 25). The crop check shows real detail and no plastic faces (`analysis/p2_check/topaz_compare_C097ext.png`).
- **Overlays at 4K** (`tools/render_overlays_4k.py`, from `transitions_v2.json`):
  - V5: bars + title + slit + fade, ProRes 4444 alpha;
  - V4: blooms + sweeps, ProRes 4444 alpha, Screen.
- **Premiere** (`tools/build_premiere_v2.py` → `analysis/es/build_v2.jsx`): own project `premiere/men-sit-alone.prproj`, sequence `Reel_men-sit-alone_v2`, 2160×3840 25 fps.
  - All 9 shots placed by frame and read back exact.
  - Rotation, Scale 56.25 (landscape and AI) or 100 (vertical).
  - C090 Lumetri exposure +0.3.
  - Guide on A3 at +3 dB.
  - Checked by still export at every shot and transition (`analysis/v2_stills/sheet.jpg`).
- **Master v2:** ProRes 422 10-bit 4K, 30.08 s; audio peak −2.1 dBFS, −15.2 LUFS.
- **Deliverables:** `_mix` 1080 (16.4 MB), `_IG` (silent, by design: the song is added in the app), `_4K_mix` archive (71 MB), phone copy.
- **Pregate v2:**
  - **PASS:** verify_render, motion_audit, `tools/window_check.py` (9/9).
  - **False FAIL (bars):** frame_scan frozen and camera_fidelity (CR-20261123 letterbox).
  - **Real FAIL:** quality_probe, 05_C087 noise 0.72.
- **Fix v2b:** C087 swapped for a Topaz 2160p AI enhance of its bake (5 credits) → 0.54 in the reel. **Still over 0.50**; the director chooses: A accept with depth, B sharp camera file (0.49).
- **Credits so far:** 32.5 of 250 (2 Kling + 3 Topaz).

## Round 2 — Director decision (2026-11-23)
- C087: **"A, keep depth"**, the Cinematic bake with the Topaz enhance at noise 0.54. Director-accepted, so pregate runs with `--allow-noise 05_C087_topaz`.

## Round 3 — Director notes on v2b (2026-11-23, sent while the review gate ran)
1. "What is this transition effect, is it cinematic or outdated 2000s video?"
2. "Also change audio"
3. "Also AI enhancement and framing of videos is not correct"
4. Adobe types-of-film-transitions page: "where are these kinds of frames?" (the hero: a diagonal light-split composite, low-key amber night)
5. Envato "simple transitions" templates: "check this" (move / rotate / zoom with motion blur, RGB split, flat shapes, camera flash)

## Round 3 — Response so far
- **Answer to 1:** yes. The blooms and diagonal light sweeps are generic 2000s-style light wipes. Review gate stopped.
- **AI reframe test** (Higgsfield `reframe`, C083, 720p, 26.25 credits): **rejected**. It invented a Bengali-script sign in Bangalore, drifted the camera, and morphed the bus-shelter roof (`renders/gen/reframe/C083_reframe_sheet.png`). Cost at scale: about 26 credits per 5 s at 720p, 64 at 1080p.
- **Samples:**
  - `renders/samples/tx_zoomrot_C087_C095.mp4`: a full-screen 9:16 motion transition (punch-in + rotate, real motion blur, `tools/motion_tx.py`);
  - `renders/samples/adobe_style_split_mock.jpg`: a diagonal light split, two men, low-key amber/teal.
- **Credits:** 58.75 of 250.

## Round 3 — v3 design and changes (2026-11-23)
- **Song:** "Jiya Lage Na" (Sona Mohapatra, Ravindra Upadhyay; Talaash), an Instagram library song (/reels/audio/1864385280343389/, 84K reels).
  - Guide copy `assets/music/jiya_lage_na_ig_preview_guide.m4a` (30.1 s preview, downloaded with the director's OK).
  - Structure: intro 0–3.9 (no beat); voice enters about 3.5; first downbeat 3.92; accents 8.36 / 11.52 / 13.72 / 16.51 / 20.87 / 24.61 / 26.94; breath 12.0–13.2; instrumental gap 21.0–23.4; the voice returns at 23.38; the beat ends at 28.56.
- **Edit grammar** (director: "understand how cinematic video works with audio and transition"): Murch's Rule of Six. Every cut is placed for emotion and story first, then rhythm (beats, accents, breaths), then eye-trace.
  - **Removed:** every decorative effect (blooms, sweeps, slit, zoom/rotate).
  - **Kept, because motivated:** the phone-to-phone match cut (C083 → C087); scale rising wide → medium → close up to the peak; a contrast cut into the wide hero in the instrumental gap; the cut on the voice's return; one dissolve for time passing (day → night); the fade as the beat ends.
- **Framing:** full 9:16. Each landscape shot is cropped on its man by thirds and leading lines (`analysis/v3/crops/landscape_sheet.jpg`). The C073 crop moved to the steady stretch at camera 6.0 s (its start pans).
- **Hero frame** (the director's street pick: a still man while the crowd streams past): the Kling extension of C097 with a real 12-frame long-exposure blend, in the instrumental gap. The man stays sharp; the porter and passers-by streak.
- **Grade** (director's portrait and street picks; "faces blended into the blacks"): `tools/grade_v3.py`.
  - Low-key tone curve with teal shadows and warm highlights, saturation 0.85, vignette.
  - A skin-tone qualifier, +0.25 stop.
  - A feathered key-light window per man.
  - Faces measured against the camera: +7 … +29 %, the hero −4 %. Frames overall a little darker than the camera. No blue cast.
  - The first grade's blue blotches in black hair were a bug (colour scaled in near-black pixels); fixed.
- **Title** over the opening only (0–8.4 s: path and POV, no faces), fading out. Full-frame titles would have crossed faces.
- **Rejected:** the AI reframe (invented a Bengali sign, drifted, morphed the roof; 26.25 credits) and the zoom/rotate sample ("gimmicky, like an 80s Hindi picture").
- **Files:** `analysis/edl_v3.json`, `analysis/v3/cut_sheet_v3.jpg`, `analysis/v3/grade/faces_camera_old_new.jpg`, `renders/previews/men-sit-alone_p3b_phone.mp4`.
- **Credits:** 58.75 of 250.

## Round 4 — Director notes on p3b (2026-11-24)
1. "Has this video passed the review gate?" **No.** p3b was sent as a design preview without the pregate or the reviewer; my process error, admitted. Nothing goes out ungated from now on.
2. "Shots not clean; the person rolls out of frame; rule of composition not followed." The audit found:
   - C073's camera drops to the floor in the last third (I placed it at 6.0 instead of the measured steady 5.0–8.0);
   - C083 starts with the man cut at the left edge (it pans);
   - the C087 face is cut at the right edge;
   - the hero man is jammed against the left edge.
3. "First shot hazy; the walker too far."
4. "Shoes not clean, not AI-enhanced properly."
5. "Kolkata has men sitting, standing, walking alone: use a couple."
6. "Deep research on cinematic motion blur and camera work; storytelling is bad."
7. "No close-ups, portraits, hands or actions. Why do you have AI models?"

## Round 4 — Response (planning; nothing built)
- **Footage review:** camera movement measured for all 32 clips + 6 Kolkata picks (`analysis/footage_review_motion.txt`); clean windows in `analysis/v4_story_and_review.md`. 101 Kolkata clips scanned upright (`analysis/kolkata_scan/`).
- **Research:** `analysis/research_cinematic_techniques.md` (locked-off grammar, real time-blur, rack focus, motivated push-ins, occlusion wipes, real-light transitions, Murch's Rule of Six).
- **Story v4:** 11 beats, wide → close → wide rhythm, two cities, "every man holds something he doesn't say" (`analysis/v4_story_and_review.md`, `analysis/v4_board/storyboard_v4.jpg`).
- **Kolkata:** C087 opening (a man at the jetty railing), C104 (the old bookseller). C012 and C086 rejected after a closer look.
- **AI close-ups:** C083 push-in ✓; C095 hands, motion good but framing cuts the face (redo tighter). 76.25 of 250 credits.

## Round 4 — Build and review gate (2026-11-24)
The director approved the v4 story ("Approve, build v4"). Nothing went to the director before the gate. Every gate below was reel-reviewer on Claude Fable 5.1; the editor is Opus 5.5.
- **p4** (`edl_v4.json`): **FAIL**, 7 majors (`analysis/review_p4.md`): C073 pan, C087 creep and phone cut, C083 tilt and toe cut, dark bookseller face, the hero (nothing passing for 1.7 s), three AI shots in a row with the ghat palette seam, C090 noise.
- **p4b** (`edl_v4b.json`; the file was edited further for p4c, so `edl_v4c.json` is the p4c state): **FAIL**, 4 majors (`analysis/review_p4b.md`). Its changes:
  - real and AI shots alternate, the ghat is out, C092 is in;
  - lock-off keys (`tools/stab_keys.py`);
  - hero regenerated with continuous traffic (Kling, 8.75 credits);
  - C090 from a Topaz span (5 credits);
  - C095 temporal denoise;
  - face keys, chai warmed, title 53 px cap on a band.
- **p4c** (`edl_v4c.json`): fixes p4b's 4 majors:
  - C087 tile-tracked lock;
  - hero v7: clean plate plus interpolated streaks, none over the man;
  - CU087 dropped (its eye read shut in every frame), so C087 holds through the breath;
  - C092 in-point earlier, so he exits as the dissolve starts.
  - The minors are fixed or argued in the reviewer brief.
- **Workarounds:**
  - pregate sheets built by hand;
  - the title span typed `title`;
  - fade and dissolve flags noted in `analysis/pregate_p4c/EDITOR_NOTES.md`;
  - CR-20261124-men-sit-alone-lockoff-keys filed.

## Round 5 — Director notes on p4d (2026-11-24/25)
p4d passed the review gate (`analysis/review_p4d.md`). The director's notes on it, and what v5 does:
1. **"More dramatic shots"** → a new dusk silhouette at a Kolkata jetty (Howrah bridge, low sun; Kling text-to-video), and a night profile portrait after his reference image, made from the bus-stop man (GPT Image 2.6 relit still → Kling).
2. **"Why are we repeating shots"** (the C083 wide + its AI push-in) → the AI push-in is out.
3. **Bench "too far / not clear"** → recreated close and clean from the 1.6× crop (Kling).
4. **C087 "glitch"** → the Cinematic bake's boiling depth edge; v5 uses the sharp camera file with the same homography lock.
5. **Hero "more accurate"** → regenerated with walkers at mid distance; long exposure v8 (median plate + interpolated streaks).
6. **Old man "recreate for depth"** → an 85 mm f/1.4 re-shoot of his frame (GPT Image) animated by Kling.
7. **"End on the old man's eyes"** → the night scooter ending is out; it ends on an extreme close-up of his eyes lifting into the lens.
8. **Colour**: "not cinematic yet", then the reference reel kowalskyprod "Autumn color grade" (Instagram DfzgRHHt8DH), "across all shots".
   - Measured on its stage frames (`analysis/ref_kowalsky/`); rebuilt as `tools/ref_look.py`:
     - tone: median 0.47 → 0.17, with deep blacks;
     - yellows and oranges move to rust;
     - greens move to olive-teal and blues to deep teal;
     - teal shadow density.
   - Director: "the reference's subject is a white woman, she stands out; darkening makes our characters very dark." So each man gets a subject relight: the density applies to the world, and he keeps his camera brightness plus a small lift. The skin key works only inside the subject.
   - The sunset sky and the chai bokeh get tone only, because hue-selective moves contour on smooth 8-bit gradients (the director: "check how odd they are").
9. **"Enhance background or character with AI"** → the vendor re-shot at 85 mm f/1.4: the toys and banner melt into bokeh (GPT Image → Kling).
- **Credits:** reel at 240.75 when the director raised the budget (2026-11-25, "Raise budget more") to about 300: Topaz clarity on the three real shots (bookseller, C083, C087) and a 4K enhance pass on the AI shots for the final build.
10. **Depth ("depth is gradual … apply on every footage wherever applicable")**: thin-lens blur by distance (`analysis/research/depth_of_field_notes.md`), applied with person mattes on the bookseller, C083, the bench, C087 and the hero (`tools/depth_dof.py`). The AI shots with far backgrounds and the dusk silhouette were already right. The vendor: the first AI re-shoot's uniform 40 px wash read as a cut-out; the real footage looked flat. Final: a re-shoot with the AI's clarity and correct, gradual depth (50 mm f/2.8).
- **p5 review gate: FAIL** (`analysis/review_p5.md`). The majors:
  - real faces dark next to bright AI faces;
  - the bookseller relight spilled onto the wall;
  - the silhouette read as a photo;
  - grey streak veils over the hero;
  - the old man's camera orbited and he never lifted his head;
  - the time of day broke twice.
- **p5b fixes:**
  - faces relit through real person mattes (Higgsfield background remover) and face boxes to one target (luma about 0.25), with no ellipse spill;
  - silhouette regenerated with visible life (frame motion 1.34 vs 0.21);
  - hero long exposure v9: crisp coloured walker streaks, none over the man's matte;
  - old man re-shot at dusk under streetlight; Kling start + end frames keep the camera locked (≤ 5 px) while he lifts his head;
  - the eyes close-up graded to dusk and started after his gaze is up;
  - chai in-point after its focus snap; bench foreground blur.
- **Credits:** 288 of the raised ~300.

- **p5b review gate: FAIL** (`analysis/review_p5b.md`). The director also said "edits are coming too dark". p5c:
  - grade about a stop brighter;
  - lifts that roll off before the highlights;
  - hero walkers cross him like a real long exposure, with later light;
  - the old man's head lift in the shot;
  - eyes re-generated from the dusk frame.
- **p5c: PASS** (`analysis/review_p5c.md`). Carried minors: bench stillness, C087 hair in the IG band, one C083 tail frame, silhouette hands, portrait beard.
- **Credits:** 296.75 (ledger) of the raised ~300.

## Round 5 — Director notes on p5c and the p5d/p5e fixes (2026-11-25)
1. **Hero face crop: "SHOT LOOK WEIRD"** (smeared, glowing face).
   - Cause: the median plate smeared his detail, and the face lift made the smear glow.
   - Long exposure v11 (`tools/longexp_v11.py`):
     - base: the mean of 7 clean real frames;
     - streaks: 1/8 s, keyed to motion only.
   - p5d review FAIL: the face was crisp but too dark (cheek 0.13), and a walker still washed it.
   - p5e:
     - his figure is lit on the base under his person matte (×1.7 shadow lift, roll-off above 0.7; cheek 0.23);
     - walkers pass behind his silhouette (matte with holes filled, eroded 7 px, 2 px feather).
   - Rejected on the way: a face ellipse (a dark disc in the ghosts), and a lift after compositing (blown ghosts).
2. **"THIS ONE"** (the AI hands close-up looked weird).
   - Replaced by a crop of the real C095 4K camera file: src 2.5, rotation 90, scale 240, locked off with `stab_keys.py --tiles` (≤ 2 px), Topaz 2160p clarity.
   - p5d review: it sat 0.07 darker than its neighbours.
   - p5e:
     - `grade_v3.py PRE_LIFT 0.7` (shadow/mid lift, whites held);
     - temporal denoise (hqdn3d, boil 0.51 → 0.12), because the lift exposed the boil and the probe FAILed at 0.57.
- **Gate:**
  - p5d FAIL (`analysis/review_p5d.md`);
  - p5e PASS (`analysis/review_p5e.md`): cheek 0.23, sharper than p5d, no leak or halo; hands within 0.02 of both neighbours; no regressions.
- **Credits:** +5 (Topaz on the real hands): 301.75 of the raised ~300.
- **Housekeeping:**
  - Rounds 0–3 moved to `log/rounds.md` (project.md had passed 4,000 words);
  - Arch 0.12.1 adopted (its night rule doesn't apply to this look).

## Round 5 — Director notes on p5e and the p5f–p5h fixes (2026-11-25)
The director's notes on p5e: "flickering, wrong frame, image broken, looks too AI and bright", with frames of C087, the hands and the hero's face. "The final frame (the old man at dusk) looks the most clear and crisp."
1. **Wrong frame (C087):** his head was cut by the right edge. Now Scale 60, pos x 437.5: the whole head is in frame (83 % of the width), checked against the homography lock's black borders on every frame.
2. **Image broken (C087):** depth blur plus the look's rust boost turned the rusty steel bracket behind his head into a brown smear.
   - No depth blur on C087 (the wall is right behind him) and no Topaz: the 4K camera file downscaled.
   - Relight matte remapped to the new framing, fading out where the old crop ended; face box moved onto his face.
3. **Looks too AI and bright (hands):** Topaz is gone. It's the real camera crop with a temporal-only denoise (boil 0.68 → 0.15), and the lift went from 0.7 to 0.25.
4. **Flickering:**
   - (a) The hero's head ellipse bulged past his nose, so walkers flowed round a dark hole in front of his face. Now his tight outline (`hero_alpha_tight.png`, `hero_alpha_lift.png`).
   - (b) Found by the reviewer: C087's pinstriped shirt moiréd as he breathed. Fixed with a shirt-only anti-alias (`tools/shirt_aa.py` σ2.0) and hqdn3d 0:0:4:5.
- **Gate:**
  - p5f PASS + minor (the moiré);
  - p5g FAIL: a global pre-blur softened his face, and a one-off dark line (rows 444–447) appeared in that grade run only (`tools/linecheck.py`; CR-20261125-men-sit-alone-row-line-check);
  - **p5h PASS** (`analysis/review_p5fgh.md`).
- **Credits:** no new spend (301.75).

## Round 5 — Director notes on p5h and the p5i–p5k fixes (2026-11-25/26)
1. **"Error in clarity, patchy colour grading" (C087)** and **"editing and colour grading issues" (bookseller):**
   - The cause: the per-subject relight lit each man as a bright patch (face discs, matte holes in hair). The shirt anti-alias used a brightness-keyed mask, so it was patchy.
   - Now the real shots get an even grade (no keys): exposure per shot, the look at half strength, skin-safe hue curves. The bookseller gets an even Shadows lift (face 0.03 → 0.12).
   - C087's shirt is anti-aliased as one solid region.
2. **"Ass elevated" (hero):** walkers showed between him and the step he sits on. The protection matte now includes the riser under his seat, and the ×1.7 lift is gone.
3. **"Looks too AI, blur not natural" (portrait):**
   - Re-shot: a GPT Image still with unretouched skin and progressive lens depth (+2 credits).
   - Kling run 1 drifted and opened his mouth (+8.75).
   - Run 2, start = end frame, froze him (+8.75, director approved).
   - Run 3, start only with subtle life, is used (+8.75, director approved).
4. **"Natural aperture and progressive blur" (on the old man):** the director chose a real depth map. Depth Anything V2 Small (download approved) drives a thin-lens disc blur on the five real shots (`tools/depth_lens.py`). The AI shots keep their own blur.
- **Gate:** p5j FAIL (portrait frozen, bookseller dark, C087 shimmer back); **p5k PASS** (`analysis/review_p5jk.md`).
- **Credits:** 330 (ledger).

## Round 5 — Director note on p5k: "fix colour grading please" (2026-11-26)
- **Diagnosis:** the reel had two grades. The real day shots were near camera colour (half-strength look). The AI dusk shots were full-strength orange; they were generated warm (raw mid R−B +0.17–0.23, sat 0.39–0.53), and the old man's skin read orange.
- **Options sheet** (`analysis/grade_fix/grade_options.jpg`, 7 key shots): now / A balanced lighter / B balanced fuller. **The director chose A.**
- **p5l:** a per-shot balance before the look (white-balance gains plus a saturation scale to a day or dusk target, from each shot's middle frame), the look at 0.45 everywhere, and the hero's extra warm tint removed. **Review FAIL:** the silhouette (not on the sheet) went grey; the hands were warmed past the camera.
- **p5m:** the balance only cools and desaturates; the silhouette gets its own gold target and +0.08 exposure. **Review PASS** (`analysis/review_p5lm.md`).
- **Credits:** none (330 total).

## Round 5 — Director note on p5m: the hands shot (2026-11-26)
1. **"Can we use a different frame here? something more impactful?"** (frame of 05_CU_C095, the vendor's belly, jeans and tin):
   - Sheet of re-framings from C095 (`analysis/hands_pick/hands_options.jpg`): closer (soft, a 3× crop), his face + tin (sharp, but the same man as the AI vendor next), an AI low macro (~11 credits).
   - **Director: "come up with a different footage, search for stock footage or other footage by my camera".**
2. **Search:**
   - Pexels: 28 queries, ~970 results, 7 shortlisted (`analysis/hands_pick/stock_candidates.png`, `.md`, with 4K file names and sizes).
   - Pixabay: nothing usable.
   - Own footage, all shoots: no daytime close-up of a man alone outside the Bangalore set; the 9 best are Puja nights (`own_candidates.jpg`). The 30 fps Oct 18–19 night clips flicker at 10 Hz.
   - **Director picked "Own 2: priest alone"** (Pujo Oct 20 C050) over stock. Nothing downloaded.
3. **p5n:** 05_C050_priest at 11.89–14.81, built as follows:
   - copied into `raw/b-roll/` (`raw/SOURCES.md`);
   - src 0.4–3.32, Scale 72.5, locked off by keys;
   - temporal denoise (the first build FAILed grain 0.55);
   - Vision person matte (`tools/person_matte.swift`, free) and depth-lens blur `--far 8`;
   - BALANCE (0.15, 0.50) so the temple lamps stay warm, EVEN 1.55.

   06's line is no longer "whose hands". Pregate PASS.
- **Credits:** none (330 total).
- **Gate:** first p5n build FAILed the quality probe (priest grain 0.55) → temporal denoise → **p5n PASS** (`analysis/review_p5n.md`, Claude Fable 5.1): 3 minors (priest saturation/warmth vs neighbours; the fidelity map; a pink blob at his nape). Regression: frames identical outside 11.88–14.80, audio sample-identical.

## Round 5 — Director note on p5n: the bookseller's blur (2026-11-26)
1. **"what this?"** (frame of the bookseller under the title), then **"the blur is not natural"**.
   - Cause: `depth_lens.py` blurred anything nearer than the man as much as anything behind him. On a long lens across a street, the depth model put the road, kerb, pavement books and leaves in front of him, which blurred into a tilt-shift band with only his height sharp. He had asked for the background to blur.
   - (A face-lift options sheet, `analysis/bookseller_q/bookseller_options.jpg`, went unanswered: his note was the blur. The face lift is unchanged.)
2. **p5o:** `depth_lens.py --near 0` (background only) on all six depth-blurred shots, previous settings otherwise. Old vs new: `analysis/bookseller_q/blur_old_vs_bg.jpg`. p5n EDL kept as `analysis/edl_v5n.json`.
   - Pregate PASS. New WARN: C083 grain 0.32 (its foreground paving is sharp now).
   - **Review p5o: FAIL** (`analysis/review_p5o.md`). The blur fix passed on all six shots (no band, seam or halo). Major: the bookseller's face read as a lifted pale mask against the camera (face +40 %, eyes collapsed; SHADOW_LIFT 2.5 since p5j). Minors: the title now sits over the sharp sign lettering and leaves; the bench's last ~1.4 s is near-still (carried).
3. **p5p:** bookseller EVEN 1.4 → 1.25 and SHADOW_LIFT 2.5 → 1.0. Face mean 6.2 vs camera 6.4; shirt 115 vs 111 (it was 131). Test sheet: `analysis/bookseller_q/face_cam_now_C_D_E.jpg`.
- **Gate:** **p5p PASS** (`analysis/review_p5p.md`): face mean 14.5 vs camera 16.5 (p5o 23.0), std and edges back near the camera. Only the bookseller changed; audio identical. Minors: the bookseller is darker than the camera in the midtones; title over the sign; bench settle (both carried).
- **Credits:** none (330 total).

## Round 5 — Director note on p5p: the hero "floating" (2026-11-26)
1. **"seems [he] is floating"** (his frame: the hero at 21.0 s). Asked who, on an annotated frame (`analysis/hero_float/which_floating.jpg`), he picked **the sitting man**.
   - Causes:
     - Depth order (the main one). The walkers walk on the steps in front of him, but the protection matte (full strength since p5e) cut every ghost at his outline. In the crossing at ~21.7–22.2 s, the walker's body showed above and beside him, never over him, so he sat in front of nearer people (`analysis/hero_float/ghost_heat.jpg`, `cross_v1_v2.jpg`).
     - The depth blur softened the step, dog and sack he sits among (radius 2.9–3.4 px).
     - There were no contact shadows.
   - Fixes for all three:
     - `tools/longexp_v11.py --contact` (soft shadows under seat and sandals);
     - `tools/depth_lens.py --zone 0.21` (a depth-of-field zone: step, dog, sack and shutter sharp; only the lit shop beyond blurs);
     - the crossing (below).
2. **p5q:** the crossing walker passed over him at half strength (`--protect-strength 0.5`). Pregate PASS.
   - **Review p5q: FAIL** (`analysis/review_p5q.md`): he turned into a see-through grey figure inside the walker. Face luma 15 → 85, with an alpha step at his outline: a double exposure.
   - The reviewer's preferred fix was a window with no crossing. It doesn't exist: a walker crosses him every ~1.8 s (frames 21–48, 66–93, 114+ of 121).
3. **A/B for the director** (`analysis/hero_float/hero_crossing_B_vs_C.mp4`):
   - B: he shows through evenly, a soft ellipse cap at 0.5;
   - C: the walker blocks him, with ghost opacity rising to 0.97 round him (`--boost`).
   
   He picked **C: blocked**.
4. **p5r:** hero clip `renders/gen/v5/hero_q/08_lens_C.mp4`. Recipe: `longexp_v11.py --base 57:64 --boost 525,1110,300,420,0.97,0.8 --contact "395,1368,135,26,0.45;548,1500,140,16,0.5;655,1455,80,12,0.4"` → framing `hero_q/08_frame_C.json` → `depth_lens.py --focus 520,800,600,880 --far 8 --matte-png hero_alpha_seat.png --near 0 --zone 0.21`. p5p EDL `edl_v5p.json`, p5q EDL `edl_v5q.json`. brief.md effect #1 updated.
5. **Director: "learn to colour grade in Premiere, cinematic, by each frame's colours, make the video uniform."**
   - A background study wrote `analysis/research/premiere_grading_method.md`. Its scope:
     - correct → match to a hero (04_C087) on scopes → one look on V3;
     - one Lumetri per clip set by script, plus ASC CDL for shadow tint;
     - skin on the 123° line.
   - Supporting files:
     - `tools/scopes.py`;
     - `analysis/research/shot_match_targets.json`;
     - CR-20261126-men-sit-alone-premiere-grade-method.
   - The worst cuts in p5p: C087 → priest at 11.89 (score 10.8), priest → C095 at 14.81 (8.1), chai → bookseller at 1.60 (5.7).
   - Three decisions for the director before the build:
     - the priest at warmth 0.10 / saturation 0.36;
     - AI faces darkened 0.6–1.3 stops to one face level;
     - the dusk orange, calmer or kept.
   - Its slider values are uncalibrated until a 10-still test.
- **Gate:** p5q FAIL (`analysis/review_p5q.md`); **p5r PASS** (`analysis/review_p5r.md`). The crossing reads as a passer-by in front of a still man: hidden 0.48 s, no rim, no pop; no regressions. Minor: the walker is solid from chest to hips but his head and shoulders stay at ghost 0.75 (the boost ellipse is torso-height). A fix is rendering: `--boost 525,800,300,900,0.97,0.8` (full standing height) → `hero_q/08_lens_C2.mp4`.
- **Director on p5r (2026-11-27): "Looks right".** **p5s PASS** (`analysis/review_p5s.md`): the walker is solid head to toe, nothing else changed. Note: the taller boost also makes two shop-doorway pedestrians a little more opaque at 21.4–23.3 (consistent with a long exposure). p5s = the locked hero.
- **Grading decisions (2026-11-27,** sheet `analysis/grade_decisions/decisions_sheet.jpg`, made by `tools/grade_decision_sheet.py` as approximations on p5r frames): 1. the priest **calmer**; 2. faces to one level by **lifting the real ones** (AI faces kept; Shadows on C087/hero/C083); 3. dusk orange **kept**. Recorded in brief.md Colour.
- **Credits:** none (330 total).

## Round 5 — Director note on p5s: the final shot's depth and crispness (2026-11-27)
1. **The note (voice):** "the final shot is the most crisp shot, and the rest of the footage is not matching it … the final shot looks too AI edited, and the background, even though it is blurry, has no actual depth … suddenly a scooter passes behind a man … AI enhance the actual background of that footage. Do not overdo it."
   - "Final shot" = the old man at dusk (10_AI_oldman), as in Round 5's "the final frame". The rider passes behind him at 26.8–27.6 s as sharp as he is, while the far lights are bokeh.
2. **Measured** (person-only detail, hf p90, Vision matte; scratch measurement): old man 0.023, eyes 0.026, C095 0.049, C083 0.027, portrait 0.022, bookseller 0.020, bench 0.018, priest 0.016, **C087 0.007** (the outlier). C087's skin is smooth in the camera file itself, and most of his body is the white shirt that carries the anti-moiré blur (p5e).
3. **p5t:**
   - **Old man:** a depth-map lens on the background only (`depth_lens.py --near 0 --zone 0.05 --far 14 --cap 8`; new `--cap` option). The rider is excluded from the Vision matte; clip `renders/gen/v5/oldman_q/10_lens_cap.mp4`. Background detail 0.0117 → 0.0089; the man unchanged.
   - **C087 / priest:** restrained clarity (`tools/clarity.py` 1.2 / 0.8: cored luma detail, not on the white shirt or near-black). Priest 0.0162 → 0.0185; C087 0.0072 → 0.0077 (barely: the source is soft).
   - A depth-of-field zone on C087 (`--zone 0.2`) was tried and changed little at full frame; not used.
   - Pregate PASS (render_diff 8.88–14.8 and 25.8–28.08 s).
- **Open:** C087 can only reach the AI shots' crispness with AI enhancement (Topaz), which the director called waxy in p5e. Put it to him as an option, not a silent change.
- **Gate:** **p5t PASS** (`analysis/review_p5t.md`).
  - Old man: the background reads as one long lens; the rider is as soft as the parked scooters at his distance (sharpness 9–13 on every frame, no pop); no halo or rim; the man untouched.
  - C087: face ×1.5–1.8 Laplacian, no noise boost; the shirt shows no moiré, though it wasn't fully excluded (cuff/collar +20–60 % high-pass, the spectral peak unchanged).
  - Priest: crisper, visible on the phone. No regressions.
  - Reviewer notes for the director: C087's crispness gain is marginal at phone size (a real phone frame won't match an 85 mm AI portrait; options: accept it, or soften the old man slightly); the rider still passes (now out of focus); the near sack is soft from the source.
- **Credits:** none (330 total).

## Round 5 — Director note on p5t: "this looks fake" (2026-11-27)
1. **The note:** three frames (the chai opener, the old man at dusk, the night portrait): "This looks fake, try and use reference of original video". Then: "can use reference stock images or find more realistic use of AI … need to match the frames, do frame by frame analysis of all frames and construct the best possible output."
2. **Frame-by-frame analysis** (`tools/realism_probe.py`; `analysis/realism/`): every frame of all 12 shots (p5t raw), plus the camera files (C087, C050) at the reel's scale.
   - The camera has fine sensor texture: fine-detail ratio 0.14–0.19, temporal noise 0.010–0.013.
   - Every reel shot is cleaned to about a tenth of that.
   - The AI shots are the smoothest: fine ratio 0.05–0.09, against 0.10–0.12 for the processed real shots. That is the "plastic" look: crisp shapes, no pixel-level texture.
   - Adding grain would trade "fake" for "grainy" (the director's earlier complaint; the quality probe fails grain), so the fix is real sources.
3. **Options sheet** (`analysis/ai_vs_real/real_options.jpg`). The director picked:
   - **Chai:** a real stock pour, the kettle (Pexels 40764703 by filmsbyvinay, 1080×1920 100 fps, 4.4 MB, downloaded with his OK; `raw/stock/pexels_40764703/`, `raw/SOURCES.md`). Real speed, src 0.4–2.0 s. Shot renamed **00_STOCK_chai** (grade: day balance, tone-only look, subject window on the glasses).
   - **Old man + eyes:** "keep AI, more real". Kling 3.0 pro from **his real C092 frames** as start images (his real face, street and daylight), 2 × 8.75 = 17.5 credits (approved up to 40; studio month total now 535.25, past the 450 cap with his approval).
     - Wide: src 2.5 s (after Kling's opening pan), locked (stab_keys, residual < 1 px), depth lens background only (`--zone 0.08 --far 12 --cap 8`).
     - Face: src 2.85 s (his eyes lift), depth lens (`--zone 0.05 --far 10 --cap 7`).
     - Both now daylight: BALANCE moved to the day target; subject windows updated.
     - Files: `renders/gen/v5/oldman_real/`.
   - **Night portrait:** kept as it is.
4. **p5u** = p5t with these three shots (p5t EDL `analysis/edl_v5t.json`).
5. **p5u pregate FAIL** on the stock pour only: grain 0.70 (a dark clip lifted by the grade) and handheld sway (jerk p95 13.9). A lock failed: the identical glasses alias the registration (`tools/conform_stock_hfr.py`, kept for reference). Speed A/B (`analysis/ai_vs_real/chai_speed_ab.mp4`): the director picked 4× slow.
6. **Then the director: "how does it fit the men-sit-alone storyline … someone's hand picks up the glass of tea."**
   - Downloaded with his OK: Pexels 37967136 (kuiyibo, 4K 60 fps, 14.5 MB): a man alone setting down a steaming glass. It is milk, not chai.
   - A/B of a reversed "pick up" against the as-filmed "set down", both with the milk tinted to chai (`tools/tea_tint.py --track`; `analysis/ai_vs_real/chai_hand_ab.mp4`). **Director: "both do not look real … first take a real footage and then enhance it."** Not used: no reversing, no recolouring.
   - **Used:** the real pickup inside the kettle clip we already had (Pexels 40764703 at 5.62–6.44 s): a hand takes one glass of real chai and lifts it away. 2× true slow motion from the 100 fps file (frame pairs blended for natural motion blur) and a temporal denoise (`renders/gen/v5/chai_stock/chai_pickup_2x.mp4`). Effect list #2 updated.
   - For the 4K master: AI enhancement of this real clip (Topaz 4K via Higgsfield, ~5 credits, ask first).

- **Open:** the night portrait (23.38–25.80) now sits between the day hero and the day old man (a night beat in a day run).
- **Gate:**
  - p5u pregate FAIL (stock pour grain and sway).
  - **p5v review FAIL** (`analysis/review_p5v.md`). The AI old man and his face read as real (camera locked, consistent face, correct hands and feet). Two majors:
    - the chai graded 30 % under its source, crushed (24–33 % < 0.02) and cooled;
    - the night portrait → daylight old man cut at 25.80, the largest jump in the reel.
  - Minors: an invented scooter plate (legible at 100 % only); he lifts his head twice across the 28.07 cut-in; the brief's ending still said "into the lens"; a brand script at the chai's bottom edge.
- **p5w:**
  - **Chai:** graded to its source (EVEN 1.15, PRE_LIFT 0.6, a warm restore; luma ≈ 0.13, crushed ≈ 10 %, R−B +0.065 vs the source's +0.067), Scale 106 and up 70 px.
  - **Night → day:** the director picked "grade the old man to dusk". A global day-for-dusk grade on 10 and 11 (`grade_v3.py DUSK_GLOBAL`: −1.2 stop, cool ambient on shadows and mids, highlights keep their warmth; no relight; wide luma 0.298 vs the night portrait's 0.301). Test sheets in the session scratch.
  - **Plate:** a local 5 px defocus (`oldman_real/10_wide_lens_plate.mp4`).
  - **Brief:** §1 ending and the AI table updated.
  - **Pregate:** `analysis/map_v5w.json` points the chai at its real source (src 5.62, rate 0.5), so camera_fidelity compares it instead of "allowing" it.
  - Not fixed: the double head lift at 28.07. The face clip can start at most 2 frames later; Kling's clip is 5.04 s.
- **Gate p5w: FAIL** (`analysis/review_p5w.md`):
  - major: the chai reframe left a 12-row black strip at the bottom (Scale 106 at y 890) and brought the brand script in;
  - major: the dusk grade turned his skin grey (face R−B −0.002, sat ×0.34);
  - minor: the dusk had no white point (p98 0.58);
  - minor: the double head lift (carried).
- **p5x:**
  - chai Scale 112, pos (540, 1040): bottom rows hold picture (luma 0.128), the script below 1920;
  - dusk grade with a feathered warm-skin key: no cool ambient or desaturation on skin. Face R−B +0.10 to +0.15 (raw +0.19). A highlight knee keeps p98 0.73–0.78. Wide mean 0.330 vs the night portrait's 0.301;
  - a wide from src 2.15 was tried for the double lift and didn't fix it (the wide's own lift happens early). Kept the reviewed src 2.5. Minor carried.
- **Gate p5x: PASS** (`analysis/review_p5x.md`, after two reviewer restarts on API/network errors):
  - chai: bottom rows hold picture (0.09–0.12), no brand script;
  - skin brown (wide face R−B +0.144, CU +0.098; hue 25–28°), white point p98 0.72–0.77;
  - 25.80 cut +0.023; no synthetic lines; no regressions.
  - Minors: the wide's forearm and hand are ×1.2 more saturated than the camera (skin key keeps full chroma; fix: sat ×0.85–0.90 inside the key); the double head lift at 28.07 (director's call: start the close-up after its lift, src ≈ 3.35 s).
- **Credits:** +17.5 → **347.5** for the reel. Downloads: Pexels 40764703 (4.4 MB), 37967136 (14.5 MB, unused).

## Round 5 — Director approves p5x; Premiere 4K grade and render (2026-11-29)
- **Director:** "Nice now colour grade the entire thing accurately render 4k video for instagram"; then "Take control of this laptop and please do it yourself" (for the look loading).
- **Build:** `Reel_men-sit-alone_v5` (`tools/build_premiere_v5.py`): 4K plates (p5x framing, dissolve handles), 4K title + fade overlays, Cross Dissolve 579–589, song on A3.
- **Calibration (Step 0 of `analysis/research/premiere_grading_method.md`):** chart + 49 still renders; models in CR-20261129-men-sit-alone-lumetri-calibration.
- **Solve:** per shot, Lumetri (T, N, Sat ≤ 100, Shadows, Exposure ≤ 0) → CDL (slope, offsets, power, sat) → look cube → vignette, fitted to p5x frames, then the director's decisions. Restricted re-solves for the face lift failed (a face in shade shares its level with the shadows around it): plain Shadows, capped by p50.
- **Applied and verified by render:** V1 0.3–0.9/255 from the model; master within about 0.5/255 of the prediction.
- **Looks loaded** by the editor (full-screen control): segment read-back shows the look path, Intensity 100, Vignette −0.05.
- **Exports:** the master in 15 s (audio present); end audio fade added and re-exported; encodes and verify (`_mix`, phone PASS; `_IG` "silent" by design).
- **Pregate:** PASS (`analysis/pregate_v5_4k/`). **Review `analysis/review_v5_4k.md`: FAIL, 1 major.** The grade passed every shot. The end fade stopped at about 82 % black: linear compositing plus an off-scale ProRes alpha.
- **Fix:** an opaque black clip on V5 with per-frame Opacity keys (1 − w^2.4). The ramp matches p5x's weights exactly, and the last frame is 0.002. Re-exported and re-encoded; pregate `analysis/pregate_v5_4k_b/`; reviewer re-check.
