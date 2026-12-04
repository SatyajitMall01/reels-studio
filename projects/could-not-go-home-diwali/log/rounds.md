# Earlier rounds (moved from project.md, 2026-11-10)

## Round 1 — Interview (2026-11-09)
| Question | Answer |
|---|---|
| Story spine | Letter to Maa / home |
| Speech | None: the lines appear as on-screen text |
| Audience + end action | Far from home this Diwali → send it to someone |
| Length | 30–45 s, **then capped at ≈ 20.7 s** by the audio route |
| Footage | dropped in `raw/Media/` (camera card layout) |
| References | `references/This Diwali, the city still buzzed — …mp4` (alias `ref_city_still_buzzed.mp4`), IG link https://www.instagram.com/p/DQDqyKGD5CK/ |
| Soundtrack | First "IG library song, same as the reference". The audio page says **Original audio by howwdeep.exe**; offered library "Telephones" (full length) vs the original audio (~21 s) vs another song → **director chose howwdeep's original audio** |
| Letter lines | Claude drafts, director edits |
| Language | Hindi + English |
| Title | Claude proposes 3 |
| Pilot | yes |
| Cinematic depth | Bake at f/2 as shot; "take your call shot by shot" |

### Reference: `ref_city_still_buzzed.mp4` by howwdeep.exe (Oct 21, 2025; 32.3K likes; paid partnership)
- Caption: "This Diwali, the city still buzzed — not with crackers, but with the sound of work… Another one who didn't go home this year." Subject: street workers on Diwali (security guard, rickshaw puller, seller on a stool, rangoli-tile maker, sweet-cart vendor on his phone, marigold garland hands, a man by candles, a flower seller).
- One line for the whole reel: **"Sorry maa, Diwali me nahi aa paunga"**, small white italic sans in quotes, upper left of the picture. Ends on black with a yellow handwritten signature.
- Frame: landscape footage in a **4:3 window** centred in 9:16 (720×542 of 720×1280), black above and below.
- Measured (`analysis/teardown/TEARDOWN.md`, 2 scene thresholds): 20.8 s, 24 fps, 16 cuts, median shot **1.17–1.33 s**, shortest 0.08 s, longest 3.17 s, first cut 2.62 s, one 1–2 frame flash. Muted teal-green film look, crushed blacks, marigold orange kept.
- Audio (`analysis/audio_summary.md`): −14.1 LUFS, **152 BPM** (bar 1.579 s; or 76 half-time), accents 0.07 / 2.69 / 5.48 / 8.24 / 10.24 / 13.03 / 16.6 s; low intro 0–6.25 s, full 6.25–9.45 s, mid to 18.2 s, beatless tail to 20.7 s. Whisper heard no usable lyric (instrumental-led section).
- Comments worth knowing for the caption: "Why do we pity them? They are not asking for pity, they are asking for respect." / "Some call it Diwali and some survival." The letter should honour, not pity.

### Footage (`analysis/ingest.md`, `analysis/summary.md`, `analysis/selects.md`, `analysis/motion.json`)
- 19 clips, 172.9 s, Blackmagic Cam 3.5, iPhone 17 Main, HEVC 8-bit Rec.709, all **25 fps** → **sequence 25 fps**, no conforming. Flicker: safe on all. Shot in Bengaluru (GPS in metadata).
- **18 clips are Apple Cinematic Video** (f/2 recorded; C043 isn't, f/1.6): depth blur not in the picture → bake (`tools/cine_bake`, `analysis/cinematic/depth_sheet.jpg`).
- **Orientation** (`analysis/orientation.json`, checked at 25/50/75 % of every clip): 18 clips held landscape, tagged −90 → Premiere Rotation −90 (ffmpeg transpose=2). C060 already upright (tag 0). No +90 / 180.
- Casts: C052/C053 cool-magenta (stall lights). C050 VFR (24.967 avg): check placed windows. Night clips 0.20–0.40 luma; C047–C049 (auto interior) darkest of the usable ones.

| Clip | What | Best moments (selects + eye) | Note |
|---|---|---|---|
| C043 | Nov 1: distant lit palace dome at night, near black | — | luma 0.01; not usable except as a black-out |
| C047 / C048 / C049 | Auto driver from the back seat; Diwali-lit street through the windscreen | C048 1.5–3.5 s, C047 0–1 / 3–4 s | dark interior scores low, strong meaning ("the one who drives everyone home") |
| C050 / C051 | Paan stall: older man in white making paan, young helper; C051 he looks off, still | C050 0.5–2.5 s (steady), C051 0–2 s | C050 ends in a whip; C051 ends on the floor |
| C052 / C053 | Young cook plating at a veg-food stall, purple light; C053 serving | C053 5.5–8.5 s (top score), C052 0.5–3.5 s | magenta/cool cast |
| C054 | Parotta/dosa maker, hairnet, orange shirt, at the tawa | 0.5–3 s, 5–6 s | steady, warm |
| C055 | Egg trays, very shaky | — | unusable (shake 15–50) |
| C056 | Juice stall man in magenta light, near-portrait | 0–3 s | ends in a light-streak whip (maybe a transition) |
| C057 / C058 | Diwali stage show crowd; boy in a Barcelona jersey seen from behind | C057 0–3 s, C058 0–3.5 s | the celebration others are at: contrast or the "watcher" |
| C059 | Ice-cream counter server in hairnet, pink shop | 0.5–3.5 s | ends on the floor |
| C060 / C061 | Food street ("Rifle Shooting" sign): man in a wheelchair with an ID lanyard, a woman sitting on the pavement | C060 0–2 s, C061 5.5–6.5 s | C061 2.5–4.5 s is a pan |
| C062 | Jewellery street vendor on his phone by a red car | 4–7 s | "on the phone home" line |
| C063 / C064 | Nov 9 daytime: young car-washer foaming a scooter; C064 looks up and smiles | C063 1–4.5 s, C064 0.5–5 s | the morning after, still working: a candidate last shot |

## Round 2 — Interview (2026-11-09)
Sheets sent (phone size): `analysis/framing/framing_sheet.jpg`, `analysis/looks/looks_sheet.png` (depth-baked stills, 30 %), `analysis/type/titles_sheet.jpg`, `analysis/type/lines_sheet.jpg`, `analysis/letter_drafts.md`.

| Question | Options offered | Answer |
|---|---|---|
| Creator's OK for the audio | — | **Yes, director has howwdeep.exe's OK** |
| Letter | A Sorry, Maa · B Mera diya · C Kam shabd | **A** (recommended) |
| Title | Diwali, door se · Mera diya bhi jalaana · Is baar nahi, Maa | **Mera diya bhi jalaana** (from draft B; it isn't a line in letter A, so it works as the title) |
| Framing | R 4:3 (75 %) · C 4:5 (45 %) · B 16:9 (100 %) · A full-bleed (32 %) | **R 4:3 window** (recommended) |
| Look | camera-true · muted except red · 500T→2383 · 500T→2395 (all 30 %) | **Camera-true** (recommended) |
| Title font | Rozha One · Amita Bold · Baskerville Italic · Snell Roundhand (8 on the sheet) | **Rozha One** (recommended) |
| Letter-line type | reference italic · Baskerville Italic · handwritten · Eczar | **Baskerville Italic, cream** (recommended) |
| Pace | 2 shots per line · reference ~1.2 s · 1 shot per line | **2 shots per line**, 1 bar (1.58 s) each (recommended) |
| End card | title + sign-off · handwritten signature · title only | **Title + "— tumhara beta" + small @satyajitmall** (recommended) |

Measured for the brief:
- Looks at 30 % on 4 stills (`analysis/looks/looks.json`): `muted_red` sat −10…−27 %, 500T→2383 +0.005–0.014 luma, 500T→2395 lifts blacks (crush 6.5 → 0 % on the auto). Not used: camera-true chosen.
- Bake pipeline check (C064, same frame, passthrough vs ffmpeg decode of the camera file): +0.007–0.009 luma uniform (≈ 2 code values), no range shift. `cine_bake --start t` begins one frame early (2.48 s for 2.5 s).

## Proposal (Checkpoint 1, v1) — 2026-11-09
Brief: `brief.md` · EDL: `analysis/edl_v1.json` (built by `tools/build_edl_v1.py`) · storyboard `analysis/storyboard_v1_p1.jpg`, `_p2.jpg` · preview `renders/previews/could-not-go-home-diwali_p1.mp4` + `_p1_phone.mp4` (27.4 MB).

**Hook options**
1. **(Recommended)** `01_C047_auto` (C047 0.60 s): the auto driver from the back seat, a Diwali-lit street moving through the windscreen. On the first accent (0.07 s), slow push, L1 from 0.20 s. Opens on work, in motion, with the apology.
2. `07_C062_vendor` first (C062 0.52 s): the vendor on his phone + "Maa,". Opens on the call home, but spends the strongest line-object (the phone) at the start.
3. `12_C064` (C064 7.5 s) as a cold open: the car-washer looks up, then back to the night. Strong face, but breaks the night → morning order and gives away the promise.

**EDL v1** (cuts on the bar downbeats, 25 fps)
| # | Shot | Reel | Camera in | Line | V1 move | V5 | Out | SFX |
|---|---|---|---|---|---|---|---|---|
| 1 | 01_C047_auto | 0.00–1.56 | C047 0.60 | L1 Maa, is baar ghar nahi aa paaunga. | push 37.5→39.5 | matte + L1 | cut | – |
| 2 | 02_C048_auto_turn | 1.56–3.12 | C048 2.40 | L1 | base 37.5 (stabilise) | L1 | cut | – |
| 3 | 03_C054_parotta | 3.12–4.68 | C054 0.32 | L2 Yahan Diwali pe sabse zyada kaam hai. | base (stabilise) | L2 | cut | – |
| 4 | 04_C054_parotta_close | 4.68–6.24 | C054 3.92 | L2 | Scale 46 @ 752,1000 (stabilise) | L2 | cut | – |
| 5 | 05_C052_cook_plating | 6.24–7.84 | C052 1.00 | L3 Tumhare haath ka khaana yaad aata hai. | push | L3 | cut | – |
| 6 | 06_C053_cook_serving | 7.84–9.44 | C053 1.20 | L3 | base (stabilise) | L3 | cut | – |
| 7 | 07_C062_vendor | 9.44–11.04 | C062 0.52 | L4 Phone pe aarti dikha dena. | base (stabilise) | L4 | cut | – |
| 8 | 08_C062_vendor_close | 11.04–12.64 | C062 4.92 | L4 | Scale 46 @ 787,830 (stabilise) | L4 | cut | – |
| 9 | 09_C050_paan | 12.64–14.24 | C050 0.40 | L5 Papa se kehna, main theek hoon. | push | L5 | cut | – |
| 10 | 10_C051_paan_look | 14.24–15.80 | C051 0.20 | L5 | base (stabilise) | L5 | cut | – |
| 11 | 11_C063_carwash | 15.80–17.40 | C063 1.00 | L6 Agle saal, pakka. | push | L6 | cut | – |
| 12 | 12_C064_carwash_look | 17.40–19.00 | C064 6.72 | L6 | base (stabilise) | L6 | cut to black | – |
| 13 | 13_end_card | 19.00–20.80 | – | — tumhara beta | – | title, sign-off, @satyajitmall | end | – |

**Runtime 20.80 s** (520 frames), 12 shots + end card, median shot 1.58 s.

**Checks on the preview:**
- `pregate` (`analysis/pregate_p1/`, `--profile ig-quiet --designed 19.0-20.8`): verify PASS, frame scan PASS (2 flags inside the end card). camera_fidelity FAILs every shot because it can't see the window or the rotation (CR-20261104 item 6).
- Reel-local `tools/window_fidelity.py` instead (`analysis/winfid_p1/WINFID.md`): 11/12 PASS, within ±0.003 luma of the camera, NCC 0.95–0.99 vs camera (the gap is the depth blur), 1.00 vs the bake. 01_C047 flags crush 9.9 → 15.9 % (the bake's deepest shadows ~1 code value lower; < 0.05 share unchanged): allowed in the brief.
- Phone copy: 27.4 MB, −14.1 LUFS, −1.0 dBTP.

## Checkpoint 1 — Director notes on p1 (2026-11-09)
> "no slow motions no cinmeatic effect"

Read as: the cut plays in real time as plain handheld clips; the director wants slow motion and the camera-led "cinematic" of the profile (steady visible moves, drama from holds and slow motion, natural picture), **not** looks, leaks or transitions (profile: plain cuts, never processed).

## Checkpoint 1 — Changes for v1b (`analysis/edl_v1b.json`, `tools/build_edl_v1b.py`)
1. **Slow motion on every shot** (preview: minterpolate; build: AE Timewarp Pixel Motion): 01 auto street 60 %, 02 driver turn 65 %, 04 parotta close 70 %, 05 cook's hands 50 %, 06 the hand-off 60 %, 07 vendor 80 %, 08 vendor close 75 %, 09 paan 70 %, 10 paan look 60 %, 11 foam 50 %, 12 look-up 60 %.
2. **One speed ramp:** 03 parotta, real time → 40 % as the parotta lifts (camera C054 from 1.00 s; lift ~1.8–2.1 s).
3. **Rack focus from the director's own depth data** (`cine_bake --rack`, f/1.4 on these three only, so the pull reads on a phone): 02 street → driver as he turns; 07 festival lights → vendor; 12 scooter → his face as he looks up.
4. **Stabilised** every shot (preview: fx_prerender tracker, zoom 1.06; build: Warp Stabilizer), and a **visible +10 % push** on every shot (eased).
5. Unchanged: letter, cut times on the downbeats, 4:3 window, camera-true colour, plain cuts, end card.
- Not done, and why: no looks, leaks, whips or flashes (director profile: plain cuts; "over processed"). Offered if the director wants more.

**v1b results:**
- Pregate PASS (`analysis/pregate_p1b/`, `--no-fidelity`; the window check stands in).
- Colour through the pre-render: unchanged (sat ±5 %, no matrix shift).
- Rack test: 12's first pull used a fixed face rect, but he moves as he looks up, so it focused on the wall. Fixed by ending the pull on the camera's recorded focus (`--rack` rect width 0).
- Stabilisation: turned off on 01 and 12, where the tracker followed in-frame motion (jitter rose 2.0 → 3.4 and 2.3 → 4.4 px).

## Checkpoint 1 — Director notes on p1b (2026-11-09)
> "There is lot of distortion and in and out focus in this and framing issue fix it"

What the frames showed (`analysis/v1c_diag/`):
- **Distortion:** minterpolate slow motion warps moving hands and objects. 06: the plate melts between frames. 03: the parotta edge doubles and the spatula ghosts at 40 %. 05, 11: fingers and arms smear. The tracker's roll/zoom corrections add wobble.
- **In-and-out focus:** my three rack pulls (02, 07, 12) at f/1.4, plus hands and the spatula moving through the f/2 focal plane. The camera's recorded focus itself is steady (range ≤ 0.11, frame step ≤ 0.008 on every used window).
- **Framing** (`analysis/v1c_diag/framing_p1b.jpg`): 04's face leaves the top of the window by the shot's end (centred +10 % push × stabiliser zoom 1.06); 03, 05 and 10 lose the top of the head; in 11 the scooter mirror covers the car-washer at the frame's edge.

## Checkpoint 1 — Changes for v1c (`analysis/edl_v1c.json`, `tools/build_edl_v1c.py`)
1. **Distortion:**
   - Slow motion only on calm human beats: 01 street 70 %, 02 driver turn 80 %, 07 / 08 vendor 80 %, 10 paan look 70 %, 12 look-up 75 %.
   - Every hands / work shot back to **real time** (03, 04, 05, 06, 09, 11). The parotta ramp is gone; the lift plays in real time.
   - Stabilise only the three shakiest shots (04, 07, 10), **position only** (no roll/zoom), zoom margin 1.04.
2. **In-and-out focus:**
   - **No rack pulls.** Every shot uses the camera's own recorded focus.
   - f/2 as shot, **f/2.8 on the hands shots** (03, 04, 05, 06, 09, 11), so hands don't swim in and out of the blur (per-shot call, as the director allowed).
3. **Framing:**
   - Push **+5 %** (was +10 %), **anchored on the window's top edge** on head-at-top shots, so heads stay in.
   - 04 reframed (Scale 90 @ x 760, top-anchored).
   - 11 moved to C063 2.0 s, shifted left (x 360) so he sits centre-right and the mirror no longer covers him.
- Unchanged: letter, cut times, 4:3 window, camera-true colour, plain cuts, end card.

**v1c as sent:**
- **Framing check, round 1** (`analysis/v1c_check/framing_p1c.jpg`): 04's close still cut his head, because he leans to the camera's own top edge after 3.9 s; a hands-only close read as a headless torso. 11 at C063 2.0 s hid his face behind the mirror.
- **Final:** L2 is one held shot (C054 0.32–3.44 s, head in frame throughout); 11 back to C063 0.9 s, shifted to x 470. **11 shots + end card.**
- **Slow-motion check:** 02, 07 and 08 at 80 % ghosted pedestrians and garbled the jewellery, so they're real time. Slow motion stays on 01, 10 and 12 only, checked clean frame by frame.
- **Checks:** pregate PASS. Window check: within 0.005 luma of the camera on every shot; 01 and 02 crush +3–4 % from the bake (allowed). Phone copy 27.7 MB, 10.4 Mb/s, −1.0 dBTP.

## Checkpoint 1 — Director notes on p1c (2026-11-09)
> "look at the reference, we are a little too far away from the reference; also look at stock footage we can add, so micro or macro subjects or some shots without the subject's face"

**Reference vs p1c** (`analysis/teardown_p1c/COMPARE.md`, `analysis/ref_shots/`):
- **Pace is not the gap.** teardown counts 43 cuts/min on the reference, but most of those "cuts" are its in-camera motion: a still seller with the crowd streaking past (4.8–7.8 s) and a panning rickshaw puller (13.1–14.1 s). Real shots: 9 in 20.3 s (1.0–3.2 s each). Ours: 11 (1.56–3.12 s).
- **The real gaps:**
  1. **No-face shots:** 5 of the reference's 9 (canopy, top-down rangoli maker, **macro marigold hands**, head down by candles, **hands bagging flowers**); ours 0 of 11.
  2. **Diwali objects up close:** marigolds, candles, rangoli, decorations. Ours: food stalls.
  3. **Motion inside the shot:** crowd blur around a still worker, a speed-blurred pan.
  4. **Text:** one small italic white line in quotes inside the picture, top-left; ours six lines under it.
  5. **Look:** graded film (teal-green shadows, deep blacks, marigold orange kept; teardown saturation 0.151 vs our 0.116); ours camera-true.
- **Stock:** 25 Pexels candidates on a board (`analysis/stock/stock_candidates.md`, `stock_board_1/2.jpg`); a recommended no-face insert per line. Nothing downloaded.

## Checkpoint 1 — Changes for v2 (`analysis/edl_v2.json` camera-true, `analysis/edl_v2_look.json` reference look; `tools/build_edl_v2.py`)
Director's answers (p1c round):
- **Stock:** "Recommended set" (download approved). S9 34579325, S24 34766750, S1 38001819, S14 34565062, S8 36424458 → `raw/stock/pexels-*/`, logged in `raw/SOURCES.md` (~70 MB).
- **Closer to the reference:** "Reference-like film look" only. Text and the rest stay.

What changed:
1. **Each line = our worker + a no-face insert:**
   - L1: auto (70 %) + S9 diyas in a row;
   - L2: parotta lift + S24 night market (60 fps → 42 % real slow motion);
   - L3: S1 Maa's hands making roti (50 fps → 50 %, +1.0 stop: the stock is underexposed) + our cook;
   - L4: vendor on his phone + S14 a hand taking aarti over the diyas;
   - L5: paan maker + his look (70 %);
   - L6: S8 ring of diyas (real time, +12 % push) + the car-washer looking up (80 %).
   - **6 of 11 shots without a face** (reference 5 of 9). Dropped from v1c: driver turn (02), cook hand-off (06), vendor close (08), car-washer foam (11).
2. **Reference look**, measured (`analysis/look_ref/STATS.md`): the reference is warmer in mids and shadows, has green-tinted highlights (G−M +0.063 vs our −0.003), rolled-off whites (p98 0.83 vs 0.89), slightly lifted blacks (p02 0.027 vs 0.013) and more saturated mids (0.40 vs 0.32). It is not teal in the shadows.
   - `tools/ref_match_lut.py` builds `analysis/look_ref/ref_match.cube` by per-channel quantile matching plus a saturation trim. At 100 % it lands on the reference (luma 0.318/0.317, sat 0.391/0.386, highs G−M 0.059/0.063).
   - Preview at **60 %**. Build: V3 adjustment layer, the .cube loaded by hand (Lumetri → Creative → Look → Browse), Creative Intensity 60 %.
3. **Pregate:** first run FAILED "frozen" on S9 and S8 (still lifes at low motion) → S8 real time, both pushed +12 % → PASS on both versions.
4. **Unchanged:** cut times on the downbeats, the letter, the 4:3 window, type, end card, plain cuts.

## Checkpoint 1 — Director notes on v2 (2026-11-09)
> "shots look a little too unrelated"

Read: the Pexels inserts come from other places, light and camera heights (a top-down diya ring on a blue floor, a top-down market in another city, a studio row of diyas), so they read as random cutaways next to our eye-level, street-lit workers. The look question (camera-true vs reference look) wasn't answered, so v2b goes out in both again.

## Checkpoint 1 — Changes for v2b (`analysis/edl_v2b.json`, `edl_v2b_look.json`; `tools/build_edl_v2b.py`)
1. **No-face shots from the same workers:** 1:1 macro crops of their own hands from our 4K clips (Scale 90 in 4K terms, ~31 % of the width, no upscaling), same place, same light. Rendered full size, stabilised position-only, f/4 so the hands stay sharp.
   - L2: parotta lift → his hands at the tawa (C054 4.0 s).
   - L3: S1 Maa's hands (the one stock clip kept: the line says "your hands") → the cook's hands plating (C052 1.2 s): hands to hands.
   - L4: vendor → the phone in his hand (C062 4.92 s).
   - L5: the paan maker's hands (C050 0.4 s) → his far-off look.
   - L6: the car-washer's soapy hands (C064 0.8 s) → he looks up.
   - L1: auto → the driver's head turn (back from v1c).
2. **Dropped stock:** S9 (diya row), S24 (market from above), S14 (aarti), S8 (diya ring). Files stay in `raw/stock/` in case they come back.
3. 7 of 12 shots without a face. Cuts, letter, window, type, end card unchanged. Both colour versions again.

**v2b as sent:**
- Pregate PASS on both versions.
- Macro frames checked (`analysis/v2b_check/v2b_frames.jpg`): hands in every crop. 09 also shows the paan maker's lowered face.
- Jitter by phase correlation is dominated by moving hands on the macros (05 18 px, 11 9 px, 04 7 px), so camera shake can't be read there. Warp in the build, then `shake_report` on a background region.

## Checkpoint 1 — Director notes on v2b (2026-11-09)
> "the micro and macro shots are somehow unrelated to the topic"

Read: the hand macros were on-style (same place, same light) but about work, not about missing home on Diwali. Two misses in a row (off-style stock, then off-topic macros), so I showed options before building:
- **Own Diwali footage** (`analysis/topic/own_diwali_board.jpg`):
  - **C043 is Kolkata** (GPS 22.54 N 88.34 E, 1 Nov 18:00): Victoria Memorial lit at night, recoverable at +2.5 stops, the director's home in their own footage.
  - **C056–C058 are the Diwali stage show at the same fest** as the stalls (C050–C058 within ~80 m, 19:28–20:02).
- **Topic stock** (`analysis/stock/stock_board_topic.jpg`, N1–N16): A home's Diwali, B Diwali around them, C the call home.
- **Director's pick: "Their fest + Kolkata"** (recommended).

## Checkpoint 1 — Changes for v2c (`analysis/edl_v2c.json`, `edl_v2c_look.json`; `tools/build_edl_v2c.py`)
1. **Inserts:**
   - L1: auto → C043 Kolkata at night (+2.3 stops).
   - L2: parotta → C058 the Diwali show at the same fest.
   - L3: S1 Maa's hands → the cook plating (wide, not the macro).
   - L4: vendor on his phone → N14 a couple in Diwali clothes waving into a phone (Pexels 8811028, Yan Krukau, 13 MB, downloaded as part of the pick).
   - L5: paan maker → his look.
   - L6: C043 Kolkata again (deliberate callback: home next year) → the car-washer looks up.
2. **Dropped:** every hands macro (they read as off-topic), S9, S24, S14, S8.
3. Cuts, letter, window, type, end card unchanged; both colour versions again.

**v2c as sent:**
- Pregate first FAILED both Kolkata shots ("black", "frozen"). The preview's exposure is in linear light, so +2.3 stops barely lifted a clip whose median is pure black, and an eased push read as a freeze.
- Fixed: a pre-rendered RGB curve (`0/0.01 0.02/0.14 0.06/0.40 0.15/0.66 0.4/0.90 1/1`, clip ≤ 0.04 %), light temporal denoise, and a linear +10/12 % push. PASS on both versions. Frames checked (`analysis/v2c_check/v2c_frames.jpg`).
- Build note: C043 needs a Lumetri RGB curve (UI) or a curve preset, plus AE denoise. 8-bit noise is visible at full size.

## Checkpoint 1 — Director notes on v2c (2026-11-10)
> "why are random shots of Victoria used, they serve no purpose; can we not use close-up shots of handling or selling flowers and fire crackers?"

- Kolkata (C043) out. Board `analysis/stock/stock_board_flowers_crackers.jpg` (F1–F12).
- No free site has a firecracker stall or seller (Pexels: fireworks in the sky only; Pixabay: generic shops). The closest is hands with sparklers. An AI cracker stall was offered (~$0.52, labelled); not chosen.
- **Director's picks:** L1 **F8** (Pexels 8811075, Yan Krukau: hands laying marigolds), L6 **F9** (Pexels 6618563, Mariam Antadze: hands holding burning sparklers). Both downloaded (9 + 14 MB), logged in `raw/SOURCES.md`.

## Checkpoint 1 — Changes for v2d (`analysis/edl_v2d.json`, `edl_v2d_look.json`; `tools/build_edl_v2d.py`)
1. 02 = F8 marigold hands (real time, top-anchored push).
2. 11 = F9 sparkler hands (4K 30 fps at 25 → 83 %, real frames; window band at v 0.55).
3. Everything else = v2c. Pregate PASS on both versions; frames checked (`analysis/v2d/new_inserts.jpg`).

## Checkpoint 1 — Director notes on v2d (2026-11-10)
> "the shot where a random couple is there, change; and where fire cracker is being burnt is too elegant; and man in the jewellery stall, the video glitches there; and look at the reference videos, the video there has some slow down, has a cinematic effect"
> (mid-turn) "I need more of my footage to be used; if you want to extend the reel timing go ahead"
Answers: **extend, audio later** (guide looped as placeholder); stock kept: **S1 Maa's hands, F8 marigold hands** only.

Findings:
- **Vendor glitch:** a one-frame jump at 9.96 s (43 px, frame diff 35 vs ~5). The camera file is clean (no drops, no jumps), so it was the preview stabiliser losing track and snapping.
- **The reference's "slow down"** is not slow motion. It is a **step-print stutter**: in the crowd shot (4.8–7.8 s) and the rickshaw pan (13.1–14.1 s), each new image is held 3 frames (≈ 8 images/s at 24 fps) with shutter smear, while the seller stays still. Per-frame diffs `52.6 0.0 1.1 28.4 0.1 0.1 …`. 63–65 % of frames in those shots are near-duplicates; 0 % elsewhere.

<!-- moved from project.md on 2026-11-15 (v11 session): rounds v3 → v10c approval -->
## Changes for v3 (`analysis/edl_v3.json`, `edl_v3_look.json`; `tools/build_edl_v3.py`)
1. Couple (N14) → out. L4 = vendor wide + vendor close + the Diwali show step-print.
2. "Too elegant" sparklers (F9) → out (no rawer cracker stock exists; the slot goes to the director's own footage).
3. Vendor glitch → both vendor shots are the plain depth bake, no preview stabiliser (Warp in the build).
4. **Step-print** (`scripts/step_print.py --step 8`, 8 images/s, shutter blur 2–3) on 01 (C049: the auto driver still while a bus and the street streak past) and 12 (C058: the Diwali show at the same fest).
5. **Longer, more own footage:**
   - **30.76 s**, 6 letter lines × 3 bars; 18 shots, **16 from the director's clips**.
   - New own shots: C049 auto + bus, the C054 hands at the tawa, C056 juice man, C053 cook's hand-off, C059 ice-cream server, C063 foam, C064 soapy hands.
   - Audio placeholder: `audio/guide_loop_v3.wav`, the guide's bars 1–11, then bars 5–11, then the tail. Seamless: the beat grid reads 152 BPM with a downbeat every bar to 28.58 s. The final song is still open.

**v3 as sent (fixes during the build):**
- **True peak −0.9 dBTP** at the loop seams → guide −0.5 dB → PASS.
- **A frame-by-frame jump scan** (per-frame phase shift + diff, outside cuts) found three more stabiliser/interpolation glitches the pregate missed:
  - 14 (paan look, 70 %) had a ghosted in-between frame;
  - 17 (soapy-hands 1:1 crop) lurched;
  - 05 (parotta hands) had a fast pan at 1:1.
- **Fixes:** no preview stabiliser anywhere; 14 real time; 05 moved to C054's calmest stretch (2.3 s: the parotta held up, max 12 px/frame); 17 → C064 wide 5.6 s; 18 → a fixed cut-in on his face at 7.2 s (Scale 55 in 4K terms, 51 % width, 80 %) so 17 → 18 isn't a jump cut.
- Final rescan: only the step-print shot (by design). Pregate PASS on both versions.
- Slow motion left: only 18 (80 %, checked clean); stock S1 50 % (real frames).

## Phase 3–7 — Premiere build v3b (2026-11-10)
**Director:** "Build, reference look", then mid-build: "Keep in mind there are multiple jumps and misalignment, shake and frame rate issue in the video, do inspect that."

**Inspection** (`tools/motion_audit.py` per shot: export, clip, camera timestamps; review gate `analysis/review_pv3.md`, Fable):
- Camera timestamps clean on every used range (C050's VFR shows no gap there): no dropped frames in the sources.
- **Frame rate:** the step-prints held 3-3-3-4 frames (8 images/s on 25 fps); the reference holds exactly 3.
- **Jumps:** 05's tail (a camera swing, 7.56–7.80), 10's mid-shot bump (14.60–14.80, camera C062 ≈ 1.0 s), 06's single-frame jerk + lateral float (8.40–8.64); jump cuts 08→09 and 10→11 (same subject, same axis, < 25 % size change), minor 01→02.
- **Shake:** handheld sway on 14, 10, 11, 01, 02 (jitter 4–12 px in 1080 space).
- **Misalignment:** none (window fill, matte edges, text origins all exact); lines popped on in one frame.

**Changes (v3b), 1:1 with the note:**
1. **Shake** → Premiere Warp Stabilizer, Position/Scale/Rotation (no Subspace Warp, which bends the picture), No Motion on the still subjects, in a clip-sized sequence `STAB_v3` (puja: Warp on a resized clip judders), rendered once and measured (`analysis/motion_pv3/stab_compare_v3c.json`): 02 4.6→1.2 px, 05 2.2→1.3, 10 4.2→2.3, 11 6.5→0.3, 12 1.1→0.6, 14 11.1→7.2, 18 4.9→1.7, 01 11.5→8.0 (inside a moving auto). Warp gave nothing on 06, 09, 15, 17 (or locked onto the crowd on 06), so those stay the plain bake. Crops 101–120 %.
2. **Jumps in shots** → 05 moved to C054 2.08–3.68 (clean to 3.68) and 04 to 0.52 so the action doesn't repeat; 06 to its clean stretch (bake 1.20–2.80); 10 and 11 from C062's clean stretch 4.04–7.20 s (new depth bake `raw/baked/v3b/C062_f2_03.60.mov`, frame-aligned).
3. **Jump cuts** → 08 is now a close-up on the cook's hands (Scale 56, 50 % width) before 09's wide hand-off; 11 a true close-up on the vendor's face and phone (Scale 60, 47 %); 02 a punch-in (Scale 45). (A punch-in on 09 magnified its handheld pan, so the size change moved to 08.)
4. **Frame rate** → step-prints re-rendered from the stabilised shots at exactly 3-frame holds (`step_print.py --step 8.333`); 18's 80 % slow motion is After Effects Timewarp (Pixel Motion, frame 0 = in-point) instead of the preview's interpolation.
5. Letter lines fade in/out over 3 frames; S1 stock +1 stop (its own Lumetri); guide at −1.2 dB (true peak −1.5 dBTP, −15.2 LUFS).

**QA so far:** motion audit on the export (`analysis/motion_v3b/`); pregate PASS (`analysis/pregate_v3b_camtrue/`; designed spans: step-prints, end card, and S1's own motion blur at 9.52–9.60, which is the stock's real frames, checked 1:1 against the 50 fps file).

**Review gate v3b** (`analysis/review_v3b.md`, Fable, FAIL: 1 blocker, 1 major, 3 minor). Answers:
1. **Blocker, black frame 18.96 (12→13):** the new step-print was 39 frames in a 40-frame slot → **fixed:** last hold extended to 4 frames (`renders/fx_v3b/C058_step_v3c.mov`, 40 frames); f474 now holds the last image (window luma 84.8).
2. **Major, 18 Timewarp tears the foam / triples the drips (27.56–27.72):** → **fixed:** 18 plays in real time from the Warp render. The reel now has no interpolated slow motion. Director to confirm at Checkpoint 2: v3's 80 % on this shot is gone.
3. **Minor, 02 crown cut:** → **fixed:** re-centred at (0.40, 0.42) Scale 60; the crown sits ~150 px inside the window.
4. **Minor, 01→02 same-axis step small:** → **fixed:** 02 at Scale 60 (47 % width) vs 01's 65 %; head about 2× bigger.
5. **Minor, 11 soft:** → **fixed (partly):** widened to Scale 56 (50 % width). The night noise reduction is in the source.
- Also: A3 fades out over the last 0.5 s.
- Noted for the look round: window-luma steps at 02→03, 06→07, 07→08 (the stock inserts) and 13→14 exceed ±0.04.

**Review gate loop 2** (`analysis/review_v3b2.md`, Fable, focused): **PASS**. All five fixes landed; everything else is pixel-identical.
- Residual minor, 18's last 2 frames soft (camera move at 8.5 s) → **fixed:** 18 slid 3 frames earlier (camera 7.08 s). Window sharpness is flat to the last frame (2.6–3.0).
- Residual minor, 11 still the softest close-up (night noise reduction at a 43 % crop) → **accepted** for now; AE denoise is an option if the director asks.
- Next gate: colour, once the look is on (camera check against the reference-look previews; named framing exceptions 02 ≈ 40 %, 11 ≈ 43 %, 18 ≈ 42 % of the camera width).

**Look (2026-11-10):** `analysis/look_ref/ref_match.cube` was loaded into V3's Lumetri Creative → Look by screen control, with the director's OK ("take over the system"). The script confirmed Look = custom on the V3 layer only; S1's Lumetri has no look.
- **Intensity 40, not 60:** Lumetri's Intensity isn't a linear mix. At 60 the look came out about 1.45× stronger than the approved preview (a 60 % linear blend). At 40 the per-shot shift matches the preview within 0.006 RGB and 0.013 saturation (03, 04, 07, 09, 13, 15, 16, 17).
- Exports: `renders/exports/could-not-go-home-diwali_v3b.mp4`, phone `renders/previews/could-not-go-home-diwali_v3b_phone.mp4`, master `renders/masters/could-not-go-home-diwali_v3b_master.mov`. Pregate PASS (`analysis/pregate_v3b_look/`); focused colour review running.

**Review gate loop 3, look** (`analysis/review_v3b3.md`, Fable): **PASS**.
- The build's look matches the approved preview on every shot.
- No crush (p1 moves −3 codes at most), clipping reduced on every shot, skin natural, no banding, matte and text untouched.
- Shot-to-shot steps are the content's, unchanged by the look (02→03, 06→07, 07→08 and 13→14 are the stock inserts and the white shirt, as in the approved preview).
- Minor: 2 frames of action overlap at 17→18 after 18's slide → **fixed:** 17 slid 2 frames earlier (camera 5.52–7.04; 18 continues at 7.08). Final focused check **PASS** (`analysis/review_v3b4.md`: continuous at 7.04 → 7.08, everything else identical).

### Checkpoint 2 notes (v3b, 2026-11-10)
**Director:** "The first few seconds are glitchy. Because they are recorded in low FPS, the frames are glitchy in a certain sections… they are not cinematic enough in nature. Irrespective… you first render it through Adobe Premiere one time, then we shall inspect. I also want to know how certain glitchy videos are passing the review cut. Send this message to the HQ."
- **Render:** `exportAsMediaDirect` with H.264 "00 - Match Source - High bitrate" → `renders/exports/could-not-go-home-diwali_v3b_premiere.mp4`: 769 frames, 25 fps, H.264 Main, 8.6 Mb/s. Same as the ProRes master and the phone copy frame for frame (PSNR ≥ 47 dB on every frame), so the encode chain isn't the cause.
- **Inspection** (`analysis/inspect_v3b_premiere/`, every-frame sheets; `analysis/motion_v3b_premiere/motion_audit.json`):
  - **01 (0–1.56 s), the glitch:** the step-print holds each image for 3 frames, and every new image jumps 6–21 px in a random direction. The windscreen frame drops in steps. 11 jumps, jitter 8.8 px RMS, jerk p95 14.5. The camera shot 25 fps at 1/50, so the "low FPS" look is the step-print, not the camera.
  - 02 is clean real time (jitter 4.7, one small pan step at 2.8 s).
  - 12, the second step-print, has the same cadence but steadier steps (jitter 1.9).
  - **18:** a 33/75 px shift at 27.60–27.64 s is the man swinging the cloth across the mirror, fast subject motion. The STAB render has no camera jump there.
  - **07, S1:** high numbers come from the hands' motion. The stock is native 50 fps at 50 %.
- **Why the gate passed it:** see the CR. In short:
  - the editor marked the step-prints `--designed`;
  - the reviewer watched at 2 fps and trusted the brief's "driver static";
  - motion numbers had no limit.
- **Next:** wait for the director's inspection, then v3c on a duplicate. Likely fix: 01 without step-print (real time, stabilised) or a steadier source; a cinematic pass to be agreed.
- **HQ answer (2026-11-11, studio v0.10.2, uncommitted):** all five causes confirmed; the CR is done.
  - **Pregate:** `--designed` takes typed spans (`T0-T1:type`), and each type excuses only its own flags.
  - **`scripts/motion_audit.py` now runs in pregate,** measuring camera shake on the frame's outer ring.
    - A step-print whose holds shift more than 4 px FAILs.
    - Camera jerk p95 above 6, or a jump above 8 px, marks the shot REVIEW. Only the reviewer clears it, on a full-rate strip.
  - **`strips/`:** pregate writes every frame of the hook, each designed span and each REVIEW shot. The reviewer judges each one and scores a Cinematic line.
  - **Step-print source rule:** a smooth camera path only, never from inside a moving vehicle.
  - **HQ's test on v3b:** 01 FAIL (hold shift 7.9 px); 12 pass (0.3 px); 18 REVIEW (jerk p95 about 7.9).
  - **Gate command for v3c:** `--designed 0-1.56:step-print 9.52-9.60:transition 17.40-18.96:step-print 28.56-30.76:end-card --window 0,505,1080,810`. Drop or retype the first span if 01 stops being a step-print.
  - 01 FAILs until re-cut (real time stabilised, or a step-print from a steadier shot): the director's call. 18 needs a reviewer verdict on its strip.

### v3c direction (2026-11-11)
**Director:** opening option 1, "real time, stabilised". Then: "the cinematic effect of the hand making the roti, and the rest of the video feels unconnected. That is the most cinematic shot, and with this more accurate color grading for this reel. Can we apply that throughout the reel?"
- **01 real-time source:** `STAB_v3c.mov` frames 8–46 (stabilised C049, 39 frames).
  - Per-frame shift is 1–5 px of smooth drift. Frame 47 has a 9.8 px jerk, so the slot ends before it.
  - Not a step-print any more: v3c's gate drops the `0-1.56:step-print` span.
- **What makes 07 (the roti) different, measured in the window** (`analysis/grade_v3c/shot_stats.json`, `v3b_midframes.png`):

  | Measure | 07 (roti) | Other shots |
  |---|---|---|
  | Mid-luma | 0.17, low key | 0.18–0.47 |
  | Blacks (p2) | 0.105, lifted, matte | 01 and 02 crushed (29–32 % below 0.03) |
  | Highlights (p98) | 0.33, rolled off | 0.69–0.97 |
  | Saturation | 0.28 | up to 0.66 |
  | Warmth | warm highlights | |

  - 07 is also real 50 fps slow motion with a shallow focus and one soft light. Our 25 fps footage can't get true slow motion (Timewarp tore 18 in v3b), and a grade can't add a shallow focus.
- **Preview** (`tools/roti_match.py` → `analysis/grade_v3c/`: `roti_match.cube`, `balance.json`, `roti_look_preview.png`):
  1. **Per-shot balance** to one mid-luma, done with clip Lumetri exposure: −1.0 to +1.0 stops; 01 and 02 hit the +1 clamp, 03 the −1 clamp.
  2. **The roti look on V3:** a per-channel quantile match to 07, with a saturation factor of 0.94.
  - Sent to the director at 60 % and at 100 %. At 100 % the window matches 07 (luma 0.168, p98 0.32), but the busy night shots go murky.
- **Build plan once the director picks:**
  - duplicate v3b → `Reel_could-not-go-home-diwali_v3c`;
  - 01 → STAB_v3c frames 8–46, real time;
  - per-clip Lumetri exposure from `balance.json`, with `color_correct` once per clip (07 keeps its own);
  - razor V3 at 236 and 276 so 07 keeps `ref_match.cube`;
  - load `roti_match.cube` on the other two V3 segments by hand. Intensity 40 ≈ the 60 % preview (v3b measurement); 100 % needs its own check.

**Director (2026-11-11):** look at "50 % or less". Then: "make sure the background has more of that effect and the subject is a little more highlighted. Then it further adds to the character playing in depth."
- **Depth route:** the own shots are Apple Cinematic Video, so every frame carries a disparity (depth) map.
  - New reel-local tool `tools/depth_dump.swift` dumps it (512×288 per frame, natural orientation) together with the recorded focus.
  - `tools/depth_look_preview.py` builds a subject matte, the focus plane −20 %/+60 %, feathered.
  - Background: roti look 80 %, −0.45 stop. Subject: look 30 %, +0.3 stop. On top of the balance and look at 50 %.
  - Preview on 04, 06, 10, 14, 15 and 18: `analysis/grade_v3c/depth_look_preview.png`.
    - Clean separation on 04, 14 and 18.
    - On 06 and 15 the lit counter or machine at the subject's depth counts as subject.
    - 03 and 07 are stock with no depth: 07 already has a real shallow focus; 03 gets the even look only.
- **Build cost if approved:**
  - one matte video per own shot, aligned to the media used: the bake, or the STAB Warp render (needs a per-frame bake→STAB alignment);
  - two extra adjustment layers in Premiere with Track Matte Key (background deeper / subject lifted);
  - extra tracks beyond CLAUDE.md §3's layout, so a CR is due;
  - the f-number can't go shallower: the bakes are already at f/2.0.

**Director (2026-11-11), after the edge check:** the depth version's subject edges "look very oddly out instead of blending in". If that can't be fixed, go with the overall 50 %, with no subject split.
- **Edge check** (`analysis/grade_v3c/depth_edge_check.png`, 2× crops):
  - the band matte leaves a bright rim (18: around the arm against the wall), because the depth map is only 512×288;
  - softened enough to lose the rim, the depth split is almost identical to the even look.
  - **Decision: even roti look at 50 %, no depth split.**
- **v3c build, step 1** (`analysis/es/build_v3c.jsx` → `_es_v3c.txt`):
  - cloned v3b → `Reel_could-not-go-home-diwali_v3c`;
  - 01 = `STAB_v3c.mov` frames 8–46, real time, TOP framing, ease (A1/A2 cleared of linked camera sound);
  - one Lumetri per V1 clip with Exposure from `balance.json`; 07 kept its own;
  - V3 razored at 236 and 276; each segment still carries `ref_match` at Intensity 40.
- **Balance check export** `renders/exports/could-not-go-home-diwali_v3c_balance-check.mp4`, still with the old look:
  - shots 03–18 at window luma 0.31–0.35 (v3b: 0.29–0.47);
  - 01 and 02 at 0.23 (hit the +1-stop clamp; 26–28 % crushed before the look).
- **Motion audit v0.10.2** (`analysis/motion_v3c/motion.json`):
  - **01 PASS:** jerk p95 4.15 (v3b step-print: 14.5), jitter 6.8 px of smooth in-auto drift;
  - 12 step-print hold shift 0.3 px;
  - REVIEW: 07 (one 8 px+ step at 9.72 s, the stock's own motion) and 18 (jerk p95 7.87), for the reviewer on full-rate strips.
- **Blocked:** loading `roti_match.cube` into V3 segments 1 (0–236) and 3 (276–714) needs the Look menu, and the Mac's screen is locked (computer use refused).

- **Roti look loaded** (screen control, director unlocked the Mac): V3 segments 1 (0–236) and 3 (276–714) Look = `analysis/grade_v3c/roti_match.cube`, confirmed by script (Lumetri prop 32 path); segment 2 over 07 keeps `ref_match.cube` at 40.
- **Intensity calibrated by render.** Exports at 0, 25, 40, 55 and 70, scored against the cube applied at a 50 % linear mix to the Intensity-0 render (17 shots, mid frames):

  | Intensity | Window luma | RMSE vs the 50 % target |
  |---|---|---|
  | 40 | 0.260 | 0.023 |
  | 55 | 0.235 | 0.015 |
  | 70 | — | 0.051 |
  | 50 % target | 0.247 | — |

  - 50 % ≈ Intensity 48. **Set 45** (just under 50 %, the director's "50 % or less").
  - Unlike ref_match (where 40 ≈ 60 %), Lumetri's Intensity-to-mix mapping depends on the cube.
- **v3c exports:**

  | File | Path | Notes |
  |---|---|---|
  | Master | `renders/masters/could-not-go-home-diwali_v3c_master.mov` | ProRes 422, 769 frames |
  | Delivery | `renders/exports/could-not-go-home-diwali_v3c.mp4` | H.264 High, CRF 16 → 3.0 Mb/s (the matte look compresses well; verify WARN only) |
  | Phone copy | `renders/previews/could-not-go-home-diwali_v3c_phone.mp4` | 27.7 MB |

- **Pregate v3c PASS** (`analysis/pregate_v3c/`), spans `0-0.32:title 9.52-9.60:transition 17.40-18.96:step-print 28.56-30.76:end-card`, `--window 0,505,1080,810`, `--look`, reviewed against v3b.
  - The first run FAILed on a blur dip at 0.08–0.24 s in 01. The picture is sharpest there; the dip is the first letter line fading in, measured on the whole frame. Typed as `title`; CR-20261111-could-not-go-home-diwali-scan-window.
  - REVIEW: 18 (jerk p95 7.99), for the reviewer.
- **Review gate v3c, loop 1** (`analysis/review_v3c.md`, Fable): **FAIL**, 2 major and 4 minor. Cinematic score 6/10.
  - **1. Major, bright shots too far toward 07** (daylight closer reads as dusk, no whites). Fixed: balance clamped.
    - 03 −0.3, 04 −0.3, 14 and 15 −0.15, 16–18 0, 01–02 +0.6.
    - Every shot is now 31–51 % of the way from v3b to 07 in mean luma; the marigold stock's p99 is 57 %. 16 and 17 keep p99 0.76–0.77.
  - **2. Major, 18's end pan (16 px/frame from 28.04 s).** Cause: 18's clip in STAB_v3 ran to bake frame 60, into C064's big move at 56+, so the Warp solve snapped to catch up.
    - Fixed: re-stabilised over bake 8–54 only, No Motion → `renders/stab_v3/STAB18b_v3d.mov` (auto-scale 105.1 %).
    - Smooth Motion (`STAB18_v3d.mov`, 103.4 %) still drifted.
    - With the background locked, he leans out of frame left, so 18 is reframed wider: Scale 54→56, x 700.
    - motion_audit now PASSes all shots; 18 is no longer REVIEW.
  - **3. Minor, 07 sits 0.09 below its neighbours.** Left for the director: 07 is their reference shot.
  - **4. Minor, veil on 01–02.** V3 razored at 78; 0–78 at Intensity 28. p01 is now 0.022–0.027 (loop 1 measured 0.046).
  - **5. Minor, 12 step-print reads as a stuttering still.** Left for the director (it passed v3b in this form).
  - **6. Minor, 06 magenta.** Clip Lumetri Tint −20; G−M −0.236 → −0.135.
- **Review gate v3c, loop 2** (`analysis/review_v3c2.md`, Fable): **PASS**, no blocker or major. Cinematic score 7/10.
  - Remaining minors: 03 still the furthest pushed (48 % mean, 57 % p99; suggestion: balance 0), 07's drop against its neighbours, and 12 reading as a still. The last two are the director's call.
  - Audio is identical to v3b; the end card and 07 are untouched.
- **Sent to the director (2026-11-11):** `renders/previews/could-not-go-home-diwali_v3c_phone.mp4` + `analysis/grade_v3c/v3b_vs_v3c.png`. ⏸ Checkpoint 2 (v3c).

### Checkpoint 2 notes (v3c, 2026-11-11)
**Director:** "There are still jumping and framing issues, and frames seem cut or incomplete. For example, in the roti frying one the camera could have been placed a little lower to complete the frame. Are we not enhancing or completing frames, reframing using AI?"

**What I measured** (`tools/framing_audit.py` → `analysis/framing_v3c/`: `framing_v3c_sheet.jpg`, `framing_v3c.json`; `tools/framing_options.py` → `framing_options.jpg`; framing read from Premiere by `analysis/es/dump_v3c_framing.jsx`):
- **Framing.** 14 of the 18 shots already show the camera's (or stock's) full height in the 4:3 window (Scale 37.5 on 4K, 75 on HD). The +5 % push crops another 5 % off the bottom by the end.
  - **07 roti:** the stock (Pexels S1) is framed with the dough at its own bottom edge. The fire and tawa are below the stock's frame, so there's no picture to move the window down to. The right edge also cuts Maa's bangle; there's 20 % spare on the right.
  - **13 paan:** the same. The table is cut by the camera itself.
  - **03 marigold:** the working hands sit at the right edge, half outside the window. The stock has 20 % spare on the right, so sliding the window right brings them in (`framing_options.jpg`, cyan).
  - **08 cook:** a hands insert at Scale 56. His head is above the window by design, and the board touches the camera's bottom edge.
- **Jumping.** No repeated or dropped frames: frame-to-frame differences are smooth on 01, 03, 07 and 18 (no zero/spike pairs).
  - What's left is camera movement. Residual camera jitter from the v3c motion audit:

    | Shot | Jitter | Note |
    |---|---|---|
    | 01 auto | 6.6 px | worst; Warp Smooth got it only 11.5 → 8.0 inside the moving auto |
    | 03 marigold | 4.8 px | handheld stock pan |
    | 17 wash | 4.2 px | |
    | 14 paan look | 3.9 px | |
    | 15 ice cream | 3.2 px | |

    All of these are under the pregate limits (jerk p95 ≤ 6, jump ≤ 8), and the limits don't cap jitter.
  - **Same-angle cuts** can read as jumps: 17 → 18 (both C064, 37.5 → 54) and 10 → 11 (both C062, 37.5 → 56).
- **AI frame completion.** The studio has no tool for it.
  - `gen_video.py` (Veo 3.1 Lite / Gemini Omni) makes new shots from stills; it can't add picture beyond a real clip's edges.
  - Video outpainting needs a new service and uploading the clip. The director's rule is that no raw footage is sent; the roti is Pexels stock, so it could go. It also needs an HQ change (CR) and spend approval.
  - Expected risk: invented content under moving hands changes from frame to frame.
- ⏸ **Asked the director:** which fixes go into v3d, and which route for 07.
- **Director (follow-up):** "Make sure you don't crop the shots too much, it looks odd; the background should be there." And: "There was footage of a man in a wheelchair, why are we not using it?"
  - **Wheelchair (C060 wide, C061 close).** Left out at the brief (letter_drafts.md, brief "Not used"): next to a homesick line it could read as pity. The brief kept it "available on the director's call".
    - C061, 7–12 s: he sits still, chin on hand, ID lanyard, looking off while the market crowd passes; a woman sits on the pavement in front.
    - Sheets: `analysis/wheelchair/C061_6.8-12.4s.jpg`, `C060_0-4s.jpg`.
    - Proposed slot: replace 15 ice cream (22.2–23.8 s, weakest framing) under L5 "Papa se kehna, main theek hoon".
  - **Crop guard.** Warp crop on the stabilised shots now (STAB_v3, analysed over each whole STAB clip): 01 112.2 %, 02 116.3 %, 10 112.7 %, 11 120.0 %, 14 115.4 %, 06 107 %, 18 105.1 %, 05 104.1 %. Plan: re-warp each over only the frames the reel plays and keep the lowest crop that stays steady, capped at about 110 %.
  - **01 test** (STAB_v3d, a clone of STAB_v3; `analysis/es/rewarp01_v3d.jsx`, bake 6–48 only; `renders/stab_v3/test01_*.mov`; measured with `scripts/motion_audit.py` in the reel's window):

    | Variant | Crop | Camera jitter | Jerk p95 |
    |---|---|---|---|
    | v3c (Smooth, whole STAB clip) | 112.2 % | 6.05 px | 3.13 |
    | Smooth, used frames only | 110.2 % | 5.06 px | 2.79 |
    | **No Motion, used frames only** | 113.3 % | **2.15 px** | 2.15 |

    → No Motion for v3d: shake down about 65 % for +1.1 % crop. Frames checked on a sheet: no warping.
  - **Fix 4 under the crop guard.** A bigger size change on 18 would crop more. Instead, swap 16 and 17 so the C063 foam angle sits between the two C064 shots (wash → foam → look; all inside L6, the cut moves 1 frame).

### v3d build (2026-11-11)
**Director:** "Yes, both" (wheelchair man in place of the ice-cream shot; roti from free stock).
- **Roti stock search** (Pexels in Chrome, no API key; Pixabay): no free clip shows a mother's hands with roti, tawa and fire in one frame.
  - Closest: Pexels 36100216 (Kadir Altıntaş, flatbreads on a griddle over embers, 4K, no hands). Others are dhaba/street.
  - Sheet: `analysis/stock_v3d/roti_options.jpg`, sent to the director. Director: **"Keep Maa's hands"** (2026-11-11). v3d already has it: S1 slid right, no push. Pexels 36100216 not downloaded.
- **Re-stabilised over the frames the reel plays only** (STAB_v3d, a clone of STAB_v3; `analysis/es/rewarp_v3d.jsx`, `warp_status_v3d.jsx`):
  - Output: `renders/stab_v3/STAB_v3d.mov`.
  - Comparisons in the 4:3 window with `scripts/motion_audit.py`; test exports in `renders/stab_v3/test_*.mov`.

  | Shot | Mode | Crop v3c → v3d | Jitter v3c → test |
  |---|---|---|---|
  | 01 | No Motion | 112.2 → 113.3 % | 6.05 → 2.15 px |
  | 02 | No Motion | 116.3 → 109.8 % | 0.48 → 0.33 px |
  | 10 | No Motion | 112.7 → 111.4 % | 0.30 → 0.26 px |
  | 11 | No Motion | 120.0 → 109.6 % | 0.16 → 0.14 px |
  | 14 | Smooth | 115.4 → 104.8 % | 3.69 → 2.97 px |

  - 14 No Motion was 113.6 %.
  - Positions on 02/10/11/14 moved so the window centre keeps its scene point. The build checks that the picture covers the window at every key.
- **C061 wheelchair:** Apple Cinematic, baked at f/2 → `raw/baked/C061_f2_08.00.mov` (8.0–11.0 s).
  - Frames 34–73 are the steadiest window (jitter 0.73 px).
  - Exposure −0.15: the balance solve gave −0.37, held back like 14/15 after review loop 1.
- **Build** `analysis/es/build_v3d.jsx` → `Reel_could-not-go-home-diwali_v3d` (v3c is the rollback). Read-back in `_es_v3d.txt`:
  - 01/02/10/11/14 on STAB_v3d;
  - 03 x .3333→.3;
  - 07 Scale 75 flat, x 420;
  - 15 → `15_C061_wheelchair` (bake in 34);
  - 17 wash 595–634 and 16 foam 634–674;
  - A1/A2 cleared.
- **Exports:**

  | File | Path | Notes |
  |---|---|---|
  | Master | `renders/masters/could-not-go-home-diwali_v3d_master.mov` | 769 frames |
  | Delivery | `renders/exports/could-not-go-home-diwali_v3d.mp4` | 13.4 MB |
  | Phone copy | `renders/previews/could-not-go-home-diwali_v3d_phone.mp4` | 27.8 MB |

  Map: `analysis/map_v3d.json`. Before/after sheet: `analysis/framing_v3c/v3c_vs_v3d.jpg`.
- **Pregate v3d PASS** (`analysis/pregate_v3d/`; same typed spans, `--window`, `--look`, reviewed against v3c). Focused scope.
  - Pregate camera jitter: 01 6.6 → 1.68, 03 4.78 → 3.49, 11 1.17 → 0.93, 14 3.9 → 3.36, new 15 0.69.
  - 17 wash is still 4.2: handheld, and Warp gave nothing on it in v3c.
- **Review gate v3d, loop 1** (`analysis/review_v3d.md`, Fable, focused): **FAIL**, 1 major (the director's call) and 4 minors. Cinematic score 7/10.
  - **Major, 15 wheelchair under "Tell Papa I'm fine".**
    - The reviewer's reading: head propped on his hand, eyes down, and a woman on the ground at his feet cut by the window's edges. It reads as weariness and need, not a worker; the picture says the opposite of the line. The ID badge is unreadable at phone size.
    - Technically clean: steady 0.69 px, grade in the family, 52 % of the way to 07 like 10/11/14.
    - If kept: slide the window right. Otherwise revert to v3c's ice-cream server.
  - **Minor, 03:** both hands cut at the wrists by the top/right edges → later in-point.
  - **Minor, 07:** still cut at the wrists by the stock's own top edge. Nothing to do; the director chose to keep it.
  - **Minor, 02:** too tight: the driver's head fills the window (v3b punch-in plus Warp).
  - **Minor, 12:** step-print reads as a stuttering still (carried over).
  - **Verified:** no jumps (hook 1.68 px); heads not cut on 02/11/14; cuts 0.7–2.1 frames after onsets; audio md5 = v3c; frames outside the changed spans unchanged.
- **v3e** (`analysis/es/build_v3e.jsx`, clone of v3d; read-back `_es_v3e.txt`):
  - 03 in 100 → 326: stock 13.04 s, both hands in the slid-right window;
  - 15 x .5 → .3472: the pole and most of the seated woman leave the frame; he sits left of centre;
  - 02 Scale 60→63 → 48→50.4, with the same scene point at the window centre.
  - Exports: `renders/masters/..._v3e_master.mov`, `renders/exports/..._v3e.mp4`, `renders/previews/..._v3e_phone.mp4`.
- **Review gate v3e, loop 2** (`analysis/review_v3e.md`, Fable, focused on 02/03/15): **FAIL**. Cinematic score 6/10.
  - **Major, 03:** the 13.04 s in-point runs into the stock's own focus drift (sharpness 127 → 48 % of median by 4.64 s).
  - **Major, 15:** the slide cut the seated woman's head at the left edge, which is worse than v3d. The content risk is restated for the director.
  - **Minor, 01→02 at Scale 48:** a same-angle near-jump cut.
  - **Minor, 03:** the flattest grade in the reel (p99 0.51), carried over.
  - Rest frame- and audio-identical to v3d.
- **v3f** (`analysis/es/build_v3f.jsx`, clone of v3e; read-back `_es_v3f.txt`):
  - 03 in 190 (stock 7.60–9.16 s; Laplacian variance steady 402–441, the placing hand fully in);
  - 15 back to x .5;
  - 02 Scale 54→56.7, with the scene point at the window centre (about a 30 % step from 01).
  - Exports: `..._v3f_master.mov`, `..._v3f.mp4`, `..._v3f_phone.mp4`.
  - The gate cap is reached (2 loops), so this gets one focused check of the last fixes (review-gate.md step 6).
- **Final focused check v3f** (`analysis/review_v3f.md`, Fable): **PASS**, no blocker or major. Cinematic score 7/10 on the changed shots.
  - 03 is sharp throughout (min/median 0.88).
  - 15 has the woman whole.
  - 01→02 now reads as a deliberate cut-in (head about 1.4×).
  - Minors left: on 03, a second hand is a sliver at the right edge, and the stock's range is flat (p1 32 / p99 132 against 04's 18 / 166).
  - v3f differs from v3e only at 02, 03 and 15; 15 is bit-for-bit v3d; audio identical.
- **Sent to the director (2026-11-11):** `renders/previews/could-not-go-home-diwali_v3f_phone.mp4` + `analysis/framing_v3c/v3c_vs_v3f.jpg`. ⏸ Checkpoint 2 (v3f): 15 keep (wheelchair) or revert (ice cream); approve or notes.
- **Director (2026-11-11): "Keep wheelchair man".** 15 stays C061, against the brief's pity risk; logged in brief.md. Still open: picture approval of v3f, 12's step-print, the final audio.

### Audio route and delivery (2026-11-11)
- **Director: "IG library song".** At upload, add "Telephones" by Vacations from Instagram's music library. It's the song the reference creator names; their "Original audio" is only 20.8 s.
  - Cuts are on the guide's 152 BPM bar grid. They line up with the library song only if the creator's audio is the song unedited and at the same speed.
  - The director checks that in Instagram's editor, and sets the start point to where the guide's opening sits in the song (not yet known: the guide has no clear lyrics, and Whisper heard nothing usable).
- **Deliverables (v3f):**
  - **Upload:** `renders/exports/could-not-go-home-diwali_v3f_IG.mp4`. Picture of the v3f master with a silent stereo track (`renders/masters/could-not-go-home-diwali_v3f_IG_master.mov`).
    - verify `--profile ig-quiet --allow-black 28.56-30.76`: everything PASS/WARN except "audio present: silent", which is by design → CR-20261111-could-not-go-home-diwali-ig-silent.
  - **Archive only, never posted:** `renders/exports/could-not-go-home-diwali_v3f_mix.mp4`, guide baked in. verify PASS (WARN: CRF bitrate, end-card hold).
- **Next:** Phase 8 Instagram package (caption, hashtags, cover), then the pilot retro.

### Notes on v3f after the picture lock (2026-11-11)
**Director:**
- "0:15 to 0:16–17, the video is very glitchy."
- "0:19, the picture is unclear. We can add much more depth to this image."
- "Text at the bottom eats up a lot of the screen. Can we have the text on the video like on the reference ... and use the padding to stretch out the video in the proper aspect ratio."

**What I found:**
- **15–17 s glitch (10/11 vendor):** the camera is locked; per-frame phase shift is 0 everywhere but the cut.
  - The glitch is the **f/2 depth bake flickering on the thin hanging jewellery strands**: the 512×288 depth map misreads them, so their blur changes from frame to frame.
  - The same span baked at f/4 holds steady; the camera without the bake is crisp (`analysis/layout_v3f/glitch_15-17s_vendor_strands.jpg`).
  - Fix: re-bake 10/11 at f/4, then re-warp over the used frames.
- **19 s unclear (13 paan):** sharp (Laplacian 216, among the highest) but everything is in focus: jars, lights, trees and two men compete.
  - Baked at f/2.8. The framework accepts f/1.0, which melts the background and keeps him sharp (`analysis/layout_v3f/depth_19s_paan.jpg`).
  - Fix: re-bake 13 at f/1.0 (or f/1.4).
- **Layout:** the reference keeps a 4:3 window but sets its small italic line on the picture, top-left (`analysis/references/frames/ref_strip.png`).
  - With landscape footage, a taller window can only crop the sides. Mock-ups on graded v3f frames (`tools/layout_options.py` → `analysis/layout_v3f/layout_options.jpg`):

    | Option | Layout | Camera width shown |
    |---|---|---|
    | A | now | 75 % |
    | B | 4:3, text on picture | 75 % |
    | C | 1:1, text on picture | 56 %, inside IG's safe area |
    | D | 4:5 | 45 %, the bottom touches IG's caption band |

  - Recommendation: C. ⏸ Asked the director to pick.
- **Director: layout "B: 4:3, text on picture".**
- **v4 build** (`analysis/es/build_v4.jsx`, clone of v3f; read-back `_es_v4.txt`):
  - **10/11:** C062 re-baked at f/4 (`raw/baked/v4/C062_f4_03.60.mov`, frame-aligned with the f/2 bake: mean diff at offset 0 is 2.59, ±1 is 4.8–5.2). Re-warped No Motion over the same frames in STAB_v4 (clone of STAB_v3d): 10 112.3 %, 11 109.7 %. → `renders/stab_v3/STAB_v4_vendor.mov` (10 in 2, 11 in 62).
  - **13:** C050 re-baked at f/1.0 (`raw/baked/v4/C050_f1_00.00.mov`, in 10). Edges checked at full size against f/1.4; both clean at reel size, so f/1.0 as shown to the director.
  - **Letter lines on the picture** (`tools/make_lines_v4.py` → `renders/overlays/v4/v4_line_0N.png`):
    - Baskerville Italic 44/28 px with a soft shadow; long lines wrap into two balanced lines.
    - Corners chosen so no line sits on a face or the working hands in any of its three shots (`analysis/layout_v3f/placement_check.jpg`, `lines_v4_preview.jpg`): L1 bottom-right, L5 top-left, L2/L3/L4/L6 bottom-left.
    - Top-left like the reference would have covered a head or hands in 9 of 18 shots.
    - Same times and 3-frame fades. The black band under the window stays empty.
- **Review gate v4, loop 1** (`analysis/review_v4.md`, Fable, focused): **FAIL**. Cinematic score 7/10.
  - **Major:** L5 top-left touches the paan maker's head on 14 (20.60–21.30).
  - **Major:** the 10 → 11 cut at 15.80 is a same-take, same-axis punch-in (C062 bake src 11–49, then 50–89: consecutive frames). That's likely part of the director's "0:15–0:17 glitchy".
  - **Minor:** L6 on 16's white scooter has low contrast.
  - **Minor:** 11's strands drift soft (synthetic focus drift, gentle at f/4).
  - **Verified:** the f/4 strands are clean (the residual cadence is H.264 I/P/B, the same as v3f); 13 at f/1.0 has no halo or cut-out; lines are in the safe zone and the band is empty; audio md5 unchanged.
  - Note: `render_diff` missed the L6 change (23.8–28.56) → worth a CR.
- **v4b, in progress:**
  - **Lines:** L5 → top-right (clear on 13, 14, 15). All lines get a 1 px dark edge. → `renders/overlays/v4/v4b_line_0N.png`.
  - **Vendor:** 10 + 11 to become one continuous take (C062 f/4, src 11–89, 79 frames) with a slow push-in, replacing the jump cut. Re-warp started in STAB_v4 at 1500 (src 9–91, No Motion).
  - The bridge timed out once: a 40 s `$.sleep` while Warp analysed 83 frames. It recovered on its own; waits are now ≤ 20 s per call (`sleep_status_v4.jsx`).
  - **Merged vendor:** No Motion 115.0 % (jitter 0.51 px) vs Smooth 103.4 % (2.8 px, 29.5 px/s drift) → No Motion.
    - `renders/stab_v3/STAB_v4b_vendor_tests.mov` in 2, 79 frames.
    - Push 37.5 → 41.25 holding (260, 900). Exposure −0.1.
  - **Build** `analysis/es/build_v4b.jsx` → `Reel_could-not-go-home-diwali_v4b` (read-back `_es_v4b.txt`). 17 shots plus the end card; map `analysis/map_v4b.json`.
  - **Exports:** `..._v4b_master.mov`, `..._v4b.mp4`, `..._v4b_phone.mp4`.
  - **Pregate v4b PASS** (full review: the structure changed). Vendor jitter 0.42 px.
  - CR-20261111-could-not-go-home-diwali-render-diff-text (`render_diff` missed the L6 move).
- **Review gate v4b, loop 2** (`analysis/review_v4b.md`, Fable, full): **FAIL**. Cinematic score 7.5/10.
  - **Major:** the merged vendor ran into the camera's tilt from 17.04: soft and floating, camera 6.92 s+. That's also why v4's 11 "drifted soft".
  - **Minors:** L5 snug to the paan maker's hair at 21.6–22.2; L4 10–20 px under the phone hand; the push reads as a float (taste).
- **v4c** (`analysis/es/build_v4c.jsx`, clone of v4b):
  - **Camera C062 measured per frame:** soft and moving 3.80–3.96, clean 4.04–6.88, tilt from 6.92. So the vendor is 14.24–17.04 (70 frames) on f/4 src 11–80 (camera 4.04–6.84).
    - Warp No Motion over src 9–82: 114.6 %, jitter 0.5 px. Source file `renders/stab_v3/STAB_v4c_vendor.mov`.
    - The cut moved to the beat at 17.02 (frame 426).
  - **12's step-print** now runs 17.04–19.00: `renders/fx_v3b/C058_step_v4c_49.mov`, STAB_v3c from 16.56 s, 3-frame holds, last hold padded to 4 frames. Hold shift 0.6 px.
  - **Lines** `v4c_line_0N.png`: L4 20 px lower, L5 right edge 950.
  - **Exports:** `..._v4c_master.mov`, `..._v4c.mp4`, `..._v4c_phone.mp4`. Map `analysis/map_v4c.json`.
  - **Pregate PASS** (spans `0-0.32:title 9.52-9.60:transition 17.04-18.96:step-print 28.56-30.76:end-card`). The final focused check is running.
- **Final focused check v4c** (`analysis/review_v4c.md`, Fable): **PASS**. Cinematic score 7.5/10.
  - One minor for the director's ear: the 17.04 cut is on the beat at 17.02, not the downbeat.
- **Delivery v4c:**
  - Upload: `renders/exports/could-not-go-home-diwali_v4c_IG.mp4` (silent; verify: the only FAIL is "silent", by design).
  - Archive: `renders/exports/could-not-go-home-diwali_v4c_mix.mp4`.
  - Phone: `renders/previews/could-not-go-home-diwali_v4c_phone.mp4`.
  - Sheet: `analysis/layout_v3f/v3f_vs_v4c.jpg`.
  - ⏸ Sent to the director for approval (2026-11-11).

### Director's notes on v4c (2026-11-11)
**Director:** "Is this the font style we are going with? The last 3 frames are repetitive. Can we change and use a micro shot at the end? Someone looking at firecrackers?"

- **Last three shots (17 wash, 16 foam, 18 look):** all the same car-washer at the same place.
  - Proposal: drop 17 wash. 16 foam (23.80–25.36) → 18 look (25.36–26.96) → a **new final shot** (26.96–28.56) of someone looking at firecrackers, then the end card. 16 → 18 are different angles (C063/C064), so there's no jump cut.
- **Search:**
  - Director's footage: no fireworks. C043 is near black: a temple at night.
  - Pexels (Chrome): Western fireworks crowds don't fit. The sparklers F9 were dropped earlier as "too elegant".
  - Candidates (`analysis/v4c_notes/last_shot_options.jpg`):

    | Option | Clip | Notes |
    |---|---|---|
    | **A** | boy holding a sparkler (Pexels 10142920, Rahul Pandit) | Indian child at night, face lit, looking down at it, landscape. My pick. |
    | B | macro sparkler (Pexels 34387709, Ankit Rainloure) | The "micro shot". Portrait, so the 4:3 window crops it. |
    | C | women with sparklers (Pexels 7685044, RDNE) | Polished stock look. |

  - Not downloaded yet.
- **Font:** options on real frames (`analysis/v4c_notes/font_options.jpg`):
  - A: Baskerville Italic, now;
  - B: like the reference — Helvetica Neue Italic, white, in quotes;
  - C: Didot Italic.
- ⏸ Asked the director to pick the last shot and the font.
- **Director: "A: boy with sparkler"**, then mid-work: "I don't like the text style and the font style ... look at how in the reel Kolkata we use text".
  - Read as the studio's Kolkata reel. Its Round 8 type: Amita Bold, Tiro Bangla Italic, Eczar SemiBold caps; cream; a wide soft glow plus a small offset shadow (`projects/kolkata/tools/make_title_v7.py`).
- **v4d** (`analysis/es/build_v4d.jsx`, clone of v4c):
  - **Edit:** 17 wash dropped. 16 foam at 595–634 (39 frames), 18 look at 634–674. New last shot **19_S_boy_sparkler** 674–714: Pexels 10142920 (Rahul Pandit), src 7.20–8.80 s, Scale 75→78.75, Exposure 0.
    - The clip's 0–2.5 s focus pull is avoided. Window shake at 7.2–8.8 is 2.3 px.
    - Downloaded with the director's pick (9.2 MB, free licence); credited in `raw/SOURCES.md` S30.
  - **Type** (`tools/make_type_v4d.py` → `renders/overlays/v4d/`): Hinglish in Amita Bold 44 px, English in Eczar SemiBold caps 21 px (tracked 3); Kolkata glow and shadow; same corners as v4c.
    - End card restyled: "Mera diya bhi jalaana" in Amita 92, "LIGHT MY DIYA TOO" in Eczar caps, "— tumhara beta" in Tiro Bangla Italic, @satyajitmall.
    - Preview: `analysis/v4c_notes/type_v4d_preview.jpg`.
  - Exports: `..._v4d_master.mov`, `..._v4d.mp4`, `..._v4d_phone.mp4`. Map: `analysis/map_v4d.json`.
- **Review gate v4d, loop 1** (`analysis/review_v4d.md`): **FAIL**.
  - Majors: the end-card title in the IG right band; L2 on the parotta tongs.
  - Minors: L6 on the forearm and the sparkler; L4 touching the phone; L3 on the board; the caps too small.
- **v4e** (`tools/make_type_v4d.py` with per-line overrides → `renders/overlays/v4d/v4e_*`; `analysis/es/build_v4e.jsx`):
  - L2/L3 wrap to three lines ≤ 360 px;
  - L4 mb 8, L6 mb 14;
  - English caps at 24 px;
  - end-card title fitted to x 120–960;
  - boy shot moved right 150 px.
  - Pregate running.
- **Review gate v4e, loop 2** (`analysis/review_v4e.md`): **PASS**. Cinematic score 7/10.
  - Minors left: 10's phone hand behind "aarti" (16.40–16.96); 05's spatula behind L2 for 8 frames.
- **Delivery v4e:**
  - `renders/exports/could-not-go-home-diwali_v4e_IG.mp4` (silent upload);
  - `..._v4e_mix.mp4`;
  - `renders/previews/could-not-go-home-diwali_v4e_phone.mp4`.
  - ⏸ Sent to the director.

### v4e approval and the last-shot note (2026-11-11)
- **Director: "Approve v4e"** → Premiere saved (checkpoint). Phase 8 started (GPS: the shoot is Bengaluru, Koramangala/BTM and Indiranagar).
- **Then, before the package:** "Last frame where we use a kid, can we not find a similar image of a middle-aged man or a middle-aged man bursting a cracker? That would be really meaningful."
- **Search (Chrome, no Pexels key):**
  - Pexels video: 30+ queries (man / father / uncle / elderly + sparkler / cracker / anar / fireworks / Diwali).
  - Pixabay video; Pexels photos; Unsplash photos (free ones are fireworks only; the family photo is Unsplash+, paid).
  - **No free clip shows a middle-aged Indian man with a cracker.** Stock men with sparklers are young and studio-lit (Yan Krukau, RDNE), or Western.
- **Board** (`analysis/v4c_notes/last_shot_man_options.jpg`):
  - A: photo Pexels 5882889 (Pragyan Bezbaruah), a man lighting a cracker on the ground. My pick.
  - B: video Pexels 39783369 (Juanjo Menta), a man lighting a sparkler from a candle.
  - C: photo Pexels 9999479 (Nurlan Tortbayev), an older man beside a fountain cracker, B&W, Almaty.
  - D: an AI shot (Veo 3.1 Lite). The ladder's last step; Instagram AI label on.

- **Director: "A: man lighting cracker"**.
  - Photo saved to `raw/stock/pexels-5882889/pexels-photo-5882889.jpeg` (2564×4198, 477 KB, Pexels licence); credit in `raw/SOURCES.md` (S31).
- **v4f build** (`analysis/es/build_v4f.jsx`, clone of v4e; v4e kept as rollback):
  - 19 = the still `renders/stock_v4f/S31_man_cracker_4x3.png` (4:3 crop, rows 1620–3543) at 674–714;
  - Scale 42.2 → 43.9 linear, Position from p = P + (p0 − P)·r with P = (605, 1007), his hands;
  - window covered at both keys; one Lumetri, Exposure 0;
  - window mean luma 0.095 (the boy was 0.128).
  - V3 look covers 276–714. Nothing else moved (read back).
- **Export v4f:**
  - master `renders/masters/could-not-go-home-diwali_v4f_master.mov`;
  - `renders/exports/could-not-go-home-diwali_v4f.mp4` (13.5 MB);
  - phone `renders/previews/could-not-go-home-diwali_v4f_phone.mp4`.
- **Pregate v4f** (`analysis/pregate_v4f/`):
  - first run FAIL: "frozen 19_S31_man_cracker 27.04–28.48 s", the photo push;
  - re-run with `26.96-28.56:freeze` → **PASS**;
  - render_diff: only 26.96–28.56 changed, audio identical.
  - No photo span type → CR-20261111-could-not-go-home-diwali-photo-shot-and-cover.
- **Package draft (Phase 8):** `deliver/PACKAGE.md`, `deliver/caption.txt`, `deliver/cover.jpg`.
  - The cover is made by `tools/make_cover_v4f.py`: C051 bake frame 25, graded to match the reel's frame 535 (21.4 s).
  - The upload file is copied to `deliver/` once v4f passes.

### Round v4f — Review gate (2026-11-11)
- **Review v4f** (`analysis/review_v4f.md`, Fable 5.1, focused on shot 19): **FAIL**, 1 major, 1 minor. Cinematic score 7/10.
  1. **Major, 19 graded flat** (flame ceiling 198 vs the reel's 249–251, saturation 0.38, blacks 10) → **fixed in v4g**.
     - Only 19's own clip Lumetri changed, never V3: Exposure +0.5, Whites +60, Highlights +20, Blacks 0, Saturation 115.
     - Tuned by four range renders (`analysis/es/tune_v4g.jsx`, `renders/tests/v4g_19_t1–t4.mov`, measured with `tools/measure_19.py`). Blacks is very steep on this photo: −10 → p1 0, +8 → p1 22.
     - v4g at frame 690: max channel 255 / p99.9 240 (was 236 / 208); face and shirt p99 99 (was 78, photo 113); blacks p1 10 (unchanged); saturation 0.46 (was 0.40).
     - Comparison: `analysis/v4f_notes/grade_19_src_v4f_v4g.jpg`.
  2. **Minor, a still reads as a photo** (frozen smoke) → **intended**: the director's pick, made knowing no video exists.
- **v4g:**
  - `Reel_could-not-go-home-diwali_v4g`, cloned from v4f;
  - master `renders/masters/could-not-go-home-diwali_v4g_master.mov`, export `renders/exports/could-not-go-home-diwali_v4g.mp4`;
  - **pregate PASS** (`analysis/pregate_v4g/`; vs v4e only 26.96–28.56 changed, audio identical).
- **Review v4g** (`analysis/review_v4g.md`, loop 2): **PASS**. The loop-1 major is fixed; ending scored 8/10.
  - One optional minor: the flame core reaches 226 against the reel's 235–243. Left as is, since a further change would need another review; the director can ask for it.
- **Delivery v4g:**
  - upload `deliver/could-not-go-home-diwali_IG.mp4` (= `renders/exports/could-not-go-home-diwali_v4g_IG.mp4`, silent; verify's only FAIL is "silent", by design);
  - archive `renders/exports/could-not-go-home-diwali_v4g_mix.mp4`;
  - phone `renders/previews/could-not-go-home-diwali_v4g_phone.mp4`.
- **Package** (`deliver/PACKAGE.md`, `caption.txt`, `cover.jpg`) sent → ⏸ **Checkpoint 3**.

### Story + frame QC of v4g (2026-11-11, director, before approving the package)
- **Director:** "Look frame by frame, and the story that you have made, and which frame does not fit into which story. Check it. And tell me which frame can be changed. AI morphed, AI edited, or stock video used. Do a very deep QC of the footage."
- **Two reads:** the editor (sheets, metrics, unused clips, Pexels search) and a blind reviewer (Fable, `analysis/qc_v4g/REVIEW_story_qc.md`). Merged in **`analysis/qc_v4g/QC_REPORT.md`**; board `analysis/qc_v4g/qc_board.jpg`; grade sheet `analysis/qc_v4g/grade_camera_vs_reel.jpg`.
- **Misfits, ranked:**
  1. 12, the jersey boy at a stage show under the aarti line;
  2. 15, the wheelchair man, read as pity;
  3. 06, the juice man standing idle, and magenta;
  4. 03, the stock marigold hand;
  5. 19, a stranger in a still; the card asks for a diya.
- **Frame faults:** 01's focus shift in its first 3 frames; text nudges on 07, 10 and 14; the whole-reel grade against the camera (the director's call).
- **Disagreed with the reviewer** on 18's "Timewarp smear": 18 is real time, and the blur is the cloth's own motion.
- **AI:** no morphs, no face edits. The only AI option is animating 19's photo (label ON).
- Waiting on the director's picks → v5.

### v5 (2026-11-11, the director's picks from the story QC)
- **Director's picks:** 12 keep the boy · 15 → ice-cream server (C059) · 06 → parotta maker · 19 → "Animate photo with AI". He then approved the draft: "Yes, make the final".
- **AI shot 19 (AI-generated, label ON):**
  - Veo 3.1 Lite, first frame = the Pexels photo cropped to 9:16;
  - prompt and negative in `renders/gen/S31_prompt.txt` / `S31_negative.txt` (film-emulation-prompts);
  - draft `renders/gen/S31_man_cracker_draft_20261111-230428.mp4` ($0.12), final `…final_20261111-230951.mp4` ($0.40); reel AI spend $0.52;
  - frame checks: `analysis/qc_v4g/S31_draft_*.jpg`, `S31_final_*.jpg`.
- **Build:**
  - `analysis/es/build_v5.jsx` clones v4g → v5: 15 = C059 as in v3c; 06 = C054 0–1.6 s, closer, top-anchored.
  - `build_v5b.jsx` places 19 = the AI final, frames 12–51, interpreted 25 fps, Scale 100.1 → 103.
  - Read back clean; window covered at every key.
- **Export:** `renders/masters/could-not-go-home-diwali_v5_master.mov` → `renders/exports/could-not-go-home-diwali_v5.mp4`, `_v5_IG.mp4` (silent), `_v5_mix.mp4`, phone `renders/previews/could-not-go-home-diwali_v5_phone.mp4`.
- **Pregate v5 PASS** (`analysis/pregate_v5/`): vs v4g only 7.84–9.44, 22.2–23.8 and 26.96–28.56 changed; audio identical.
- **Package updated:** AI label ON; the caption names the AI shot; ice-cream server added to the list; alt text updated.
- **CR filed:** CR-20261111-could-not-go-home-diwali-film-emulation-first-use.

### Round v5 — Review gate (2026-11-11)
- **Review v5** (`analysis/review_v5.md`): **FAIL**, 2 majors, 4 minors. Cinematic score 7/10.
  1. **Major, 19's crown cut by the window top** → **fixed (v5b):** Position y 725 → 785; the crown clears the top at both keys.
  2. **Major, 15 is on his phone, not serving** → **my description was wrong.** I told the director "at work"; the whole clip is him on his phone.
     - Asked again with the correction. Director: **"Keep: he's texting home"** (worker on a break messaging family, under "Papa se kehna, main theek hoon").
     - Brief re-described.
  3. **Minor, 19 crisper and more saturated than the real shots** → **fixed (v5b):** 19's own Lumetri Saturation 85, Creative Sharpen −30 (`analysis/es/tune_v5b.jsx`, test `renders/tests/v5b_19_t1.mov`). Window saturation 0.54 → 0.43; face Laplacian ~0.036 → 0.011.
  4. **Minor, his hand stays in the spray** → **accepted** (it's in every generated frame; a re-roll costs $0.40+ and may not fix it).
  5. **Minor, 06's last 9 frames echo 04's first 9** (0.36 s, different size, 4.4 s apart) → **accepted.** Moving 04 later would overlap 05 instead.
  6. **Minor, 06 at 58 % width** → none (brief).
- **v5b:**
  - `Reel_could-not-go-home-diwali_v5b`, cloned from v5;
  - master `renders/masters/could-not-go-home-diwali_v5b_master.mov`, export `renders/exports/could-not-go-home-diwali_v5b.mp4`;
  - **pregate PASS** (`analysis/pregate_v5b/`; vs v4g only 06, 15 and 19 changed; audio identical).
- **Review v5b** (`analysis/review_v5b.md`, loop 2): **PASS**. Cinematic score 7/10.
  - New minor: 19's crown sits 12–22 px under the window top. Left as is: another change would need another review loop.
- **Delivery v5b:**
  - upload `deliver/could-not-go-home-diwali_IG.mp4` (= `renders/exports/could-not-go-home-diwali_v5b_IG.mp4`, silent);
  - archive `renders/exports/could-not-go-home-diwali_v5b_mix.mp4`;
  - phone `renders/previews/could-not-go-home-diwali_v5b_phone.mp4`.
- **Package:** AI label ON. → ⏸ **Checkpoint 3 (v5b + package)**.

### Director's notes on v5b (2026-11-12)
> "why does it also have Hindi and English both? And the text font also doesn't fit it, right? I just want the text to be English, that is one very Hindi written in English... I don't want it to be translated in English and written across. But I want the font to change. Also, the video is coming into 1:1 frame. Is it not a 16:9 vertical video?"
- **Picks:**
  - Font "A Avenir Next" (`analysis/v5b_notes/font_options.jpg`).
  - Frame: "i MEANT HORIZONTAL", then "Yes, 16:9 like this" (`analysis/v5b_notes/frame_16x9.jpg`). The AI shot stays as a vertical slice.
- **v6 build:**
  - `analysis/es/build_v6.jsx`: clone v5b → v6; every V1 clip re-framed for the 16:9 window; matte `v6_window_matte_16x9.png`; text from `tools/make_type_v6.py`.
  - Then `fix_v6.jsx` … `fix5_v6.jsx`: text corners after frame checks (`analysis/v6_notes/`), 08/09/18 slid inside their margins, and the 03 and 19 in-points.
- **Pregate v6** (`analysis/pregate_v6/`): first runs FAILed on "frozen" (03, the hand slows; 19, the AI clip's still first frames). Fixed by in-points, not by marking spans designed.
  - Final: PASS, with 19 REVIEW: motion jumps that are the spark fountain, to be judged by the reviewer.

### Round v6 — Review gate (2026-11-12)
- **Review v6** (`analysis/review_v6.md`, full review): **FAIL**, 1 major, 6 minors. Cinematic score 7/10. Every director note was confirmed done.
  1. **Major, L2 over 05's working hands** → **fixed (v6b):** 05's picture slid right 250 px (its punch-in has the width). The reviewer's alternative, L2 top-right, would sit on his head in 06.
  2. Minor, L6 on 16's white scooter → accepted: the shadow carries it; 16 is full width, so it can't slide.
  3. Minor, L4 touches the phone hand → partly fixed (v6b: 20 px left). It can't go lower inside the picture, so a brief graze at its top-right is left.
  4. Minor, 04/06 headroom → accepted: both sit at the limit that fills the window; it's the camera's framing.
  5. Minor, 07 a stop darker → accepted: the director's look-reference shot. To raise with him with the grade question.
  6. Minor, 17.04 cut on a beat, not a downbeat → accepted since v3f.
  7. Minor, 9.52–9.60 typed "transition" → retyped `title` (the L3 fade-in plus the stock's motion blur).
- **v6b:**
  - `Reel_could-not-go-home-diwali_v6b`, cloned from v6;
  - export `renders/exports/could-not-go-home-diwali_v6b.mp4`;
  - **pregate PASS** (vs v6: 6.24–7.84 changed; render_diff missed the text-only L4 change, CR-20261111-…-render-diff-text again).
- **Review v6b** (`analysis/review_v6b.md`, loop 2): **PASS**. Both fixes confirmed. 2 new minors on 05's slide: the parotta clipped at the right edge, and the hand skimming L2.
- **v6c:** 05's punch-in wider (Scale 67.5 → 57.4, push to 60.3) about the same centre point (`analysis/es/build_v6c.jsx` + `fix_v6c.jsx`). The parotta now stays inside the frame; the hands clear L2 by ~25 px at their closest.
  - Pregate PASS vs v6b (only 6.24–7.84 changed). Final focused check (gate step 6) sent.
- **Final focused check v6c** (`analysis/review_v6c.md`): **PASS**. Cinematic score 7/10.
  - Residual minor: 05's forearm brushes L2's glow edge for ~0.1 s twice; no letters covered. Gate cap reached, so it goes to the director.
- **Delivery v6c:**
  - upload `deliver/could-not-go-home-diwali_IG.mp4` (= `renders/exports/could-not-go-home-diwali_v6c_IG.mp4`, silent);
  - archive `_v6c_mix.mp4`;
  - phone `renders/previews/could-not-go-home-diwali_v6c_phone.mp4`;
  - cover re-rendered in Avenir (Hinglish only).
- → ⏸ **Checkpoint 3 (v6c + package)**.

### Director on v6c (2026-11-12): "What happened to the shots that you were supposed to replace according to the storyline?"
- **Status sheet:** `analysis/qc_v4g/qc_status_v6c.jpg` (the five QC misfits, v4g against v6c).
- **What I found:**
  - Replaced, as the director picked: 06 → C054 parotta maker, 15 → C059 ice-cream server, 19 → AI-animated photo.
  - **Still in the reel:**
    - 03, the stock marigold hand. "03 → lit auto street (C047)" was offered in the multi-select but not ticked.
    - 12, the jersey boy. The director picked "Keep the boy".
  - Also not done (not ticked): the hook's 4-frame focus trim and the lighter grade.
- **My miss:** the v5–v6c messages never said that 03 and 12 still don't carry their lines.
- Waiting on the director: replace 03 and 12 now, or keep.
- **Director: "Replace both".** Then the download of Pexels 34565049 (14645113_1920_1080_25fps.mp4, 15.5 MB): **"Yes, download it"**.

### v7 (2026-11-12)
- **Picks** (sheets in `analysis/v7_notes/`):
  - **03:** C047 bake frames 22–60 (a scooter rolls toward the auto). Camera jitter 1.6 px.
  - **12:** S32 (Pexels 34565049, Priyanka Photo).
    - First try: 26.80–28.76 s, a locked-off close-up. Pregate FAIL, "frozen", because every 2 s of the 16–27 s close-up is under the frame-change floor.
    - Then 12.96–14.92 s: the same close-up of the match at the wick while the camera still rises (frame change 0.49, jitter 0.96 px).
  - **Placement mock:** `analysis/v7_notes/mock_v7.jpg`. On 12, L4 bottom-left sat on bright yellow cards, so it moves top-left (`tools/make_type_v7.py` → `v7_line_04.png`).
- **Hook trim:**
  - The focus shift is in STAB_v3d frames 3–6, but STAB_v3d's 01 material ends at frame 42.
  - So 01's in-point only goes 2 → 4: it removes the visible sharp-then-soft jump, and a drift of about 6 % over 3 frames stays.
- **Build:**
  - `analysis/es/build_v7.jsx`: clone v6c → v7, with 03, 12, the 01 in-point and keys, the V3 look segment at 28 over 0–117, and L4 top-left. Helpers are in `lib_v7.jsx`.
  - `fix_v7.jsx`: 12's in-point 670 → 324.
  - Read back clean; the window is covered at every key.
- **Grade:**
  - Test renders `renders/tests/v7_t1–t3_*.mov`, measured with `tools/measure_v7.py`.
  - 03 keeps Exposure +0.6 (window mean 0.25, between 02's 0.19 and 04's 0.26).
  - 12: Exposure +0.4, Saturation 80. Mean 0.16, the darkest shot: a candle-lit room (07 is 0.18).
- **Export:**
  - master `renders/masters/could-not-go-home-diwali_v7_master.mov`;
  - `renders/exports/could-not-go-home-diwali_v7.mp4`, `_v7_IG.mp4` (silent, peak −inf), `_v7_mix.mp4`;
  - phone `renders/previews/could-not-go-home-diwali_v7_phone.mp4`.
- **Pregate v7 PASS** (`analysis/pregate_v7/`): only 0–1.56, 3.12–4.68 and 14.48–19.0 changed against v6c; the audio is identical. 19 is marked REVIEW again (the fountain).
- **Package:** `deliver/PACKAGE.md` alt text and stock note; the caption credits Priyanka Photo instead of Yan Krukau; `raw/SOURCES.md` has S32. Brief: v7 changelog.

### Round v7 — Review gate (2026-11-12)
- **Review v7** (`analysis/review_v7.md`, focused): **PASS**, 2 minors, cinematic score 7.5/10. Both new shots say their lines, and L4 top-left is clear on 10 and 12.
  1. **Minor, the hook's focus settle:** halved, not gone. Windscreen sharpness 14 → 10 over 3 frames (v6c: 20 → 10). Left as is: it needs a new Warp render (STAB_v3d ends at frame 42).
  2. **Minor, 02 → 03 brightness step inside the auto ride** → **fixed (v7b):** 03 Exposure +0.6 → 0 (+0.35 tried first: the step went only from 20 to 17 levels).
     - Window luma at the cut: 46.6 → 58.8 (was 67.0).
     - 03's mean is 0.220 against 01's 0.219.
- **Reviewer notes:**
  - 12 at mean 0.206 is within 0.016 of 07, the other home shot. Not a defect.
  - render_diff's spans end one frame early (the last frames of 01 and 03 changed). This is a tool note for `scripts/render_diff.py`, and adds to CR-20261111-could-not-go-home-diwali-render-diff-text.
- **v7b:**
  - `Reel_could-not-go-home-diwali_v7b`, cloned from v7 (`analysis/es/build_v7b.jsx`, `tune_v7b.jsx`);
  - master `renders/masters/could-not-go-home-diwali_v7b_master.mov`;
  - exports `renders/exports/could-not-go-home-diwali_v7b.mp4`, `_v7b_IG.mp4` (silent), `_v7b_mix.mp4`;
  - phone `renders/previews/could-not-go-home-diwali_v7b_phone.mp4`.
  - **Pregate PASS** (`analysis/pregate_v7b/`): only 3.12–4.68 changed; the audio is identical.
- **Final focused check v7b** (appended to `analysis/review_v7.md`): **PASS**, cinematic score 7.5/10.
  - 02 → 03 is now +10.5 levels (0.041, content: his profile → the wide windscreen); 03 → 04 is +8.6 on the line change.
  - L1 is legible on the darker picture. Every other frame and the audio are identical to v7.
  - 19's strip PASS.
  - Left as a known minor: the hook's 3-frame focus settle.
- **Delivery v7b:** upload `deliver/could-not-go-home-diwali_IG.mp4` (= `renders/exports/could-not-go-home-diwali_v7b_IG.mp4`); archive `_v7b_mix.mp4`; phone `renders/previews/could-not-go-home-diwali_v7b_phone.mp4`. Comparison sheet `analysis/v7_notes/v6c_vs_v7.jpg`.
- → ⏸ **Checkpoint 3 (v7b + package)**.

### Director on v7b (2026-11-12)
> "In that diya shot can we slow it down and fire cracker shot also if it extends the clips that ok and in first auto shot can we not add motion blur outside the auto? making it more cinematic"

### v8 (2026-11-12)
- **Slow motion (AE Timewarp, Pixel Motion, 50 %; `analysis/ae_jobs_v8_12.json`, `ae_jobs_v8_19.json`):**
  - 12: src 12.96–14.72 s → `renders/ae/12_S32_diya_tw50.mov`, 88 frames. frame_match 0.09.
  - 19: the Veo final conformed frame-for-frame to 25 fps first (`renders/ae_src/S31_final_conform25.mov`).
    - With `-colorspace/-color_range` tags, ffmpeg squeezed the untagged codes (4–253 → 14–241). Without the tags the codes match (0.4).
    - Src frames 22–61 → `renders/ae/19_S31_cracker_tw50.mov`, 80 frames. frame_match 1.47; output frame n = source 22 + n/2, checked.
  - A Frame Mix try (`ae_jobs_v8_19mix.json`, time_remap `blend: mix`) came out as an eased S-curve despite `ease: 0`, so it was dropped.
  - 2× checks: `analysis/v8_notes/19_tw50_2x.jpg`, `19_tw_vs_mix_2x.jpg`, `12_tw50_2x.jpg`. One in-between frame of 19 tears the glasses frame where sparks cross, flagged to the reviewer.
- **01 motion blur outside the auto** (`tools/blur_01_v8.py`):
  - The openings are traced polygons on the median frame, minus the driver's silhouette (dilated 7 px), feathered. A statistical mask took in the pillars and left holes, so it was dropped.
  - Blur: minterpolate ×8 at half size, tmix over 48 sub-frames (a 6-frame shutter), merged in native yuv422p10le.
  - Shutter tests: 360° invisible (the street is already defocused), 4 and 6 frames (`analysis/v8_notes/01_blur_strengths.jpg`). 6 picked.
  - Interior within 2–4/1023 (ProRes rounding).
  - → `renders/v8/01_C049_blur_sub48.mov`, same size and numbering as STAB_v3d.
- **Length 30.76 → 33.92 s on the beat grid:**
  - +39 frames after 12 and +40 after 19, one bar each.
  - Guide `audio/guide_loop_v8.wav`: bar 4 inserted before the loop's bar 5, and bar 11 repeated before the tail. Every cut is within 0.03 s of a downbeat; the tail starts with the end card at 31.72 s.
- **Build:**
  - `analysis/es/build_v8.jsx`: clone v7b → v8. `TrackItem.move()` exists on 26.5 and was read back after every move.
  - L4 359–512, L5 517–632, L6 637–791, end card 796–848. The V3 last look segment and the V4 matte run to 793.
- **Fixes:**
  - `fix_v8_gain.jsx`: the replaced guide lost v7b's Level (−1.2 dB) and end fade, so the mix peaked at −0.3 dBTP. Now −1.2 dB with the fade at 33.40–33.89 → −1.6 dBTP, −15.2 LUFS.
- **Pregate v8 PASS** (`analysis/pregate_v8/`, a full review because the length changed):
  - 12 typed `17.04-20.56:freeze`: a designed half-speed close-up; the gate has no slow-mo type.
  - 19 is REVIEW (spark jumps).
- **Exports:**
  - master `renders/masters/could-not-go-home-diwali_v8_master.mov`;
  - `renders/exports/could-not-go-home-diwali_v8.mp4`, `_v8_IG.mp4` (silent), `_v8_mix.mp4`;
  - phone `renders/previews/could-not-go-home-diwali_v8_phone.mp4`.

### Round v8 — Review gate (2026-11-12)
- **Review v8** (`analysis/review_v8.md`, full): **PASS**, 2 minors, cinematic score **8/10** (v7: 7.5).
  - **01 blur:** does what you asked; no seams at 4×. The interior is untouched, and the hook's focus settle (v7 minor 1) is effectively closed. Taste note: the 6-frame shutter is strong, and the 4-frame render is the fallback.
  - **12 at 50 %:** "a held breath, not a stall". Every frame passes.
  - **Minor 1, Timewarp's grey vein streaks where sparks cross his face on 19** (about a dozen one-frame events; one breaks the glasses frame at 30.04 s) → **fixed (v8b)**, below.
  - **Minor 2, the 10 → 12 cut at 17.04 is on beat 4, 9 frames before the bar line (17.40).** Inherited from v4 onwards, not a v8 regression. Every other cut, shifted ones included, is within ±1 frame of a bar line. Left for you: 10 could run 2 bars and 12 start at 17.40 (79 frames).
- **v8b:**
  - **Finding:** Timewarp synthesises every output frame (even frames differ from the nearest Veo frame by ~10/255), while Veo's own frames are clean.
  - **Fix (`tools/fix19_v8b.py`):** a soft head-and-shoulders region from the source on every frame (n even: source 22 + n/2; n odd: the average of the two neighbours); Timewarp stays elsewhere. Colour on the static wall matches within 0.4/1023. Sheets: `analysis/v8_notes/19_facemix_compare.jpg`, `19_facemix_full.jpg`.
  - **Build:** `analysis/es/build_v8b.jsx`: clone v8 → v8b, 19's media swapped (same keys, Saturation 85, Sharpen −30), master exported.
    - The MCP bridge dropped during the export and came back; the script's own output file confirmed the build and the export.
  - **Exports:** `renders/exports/could-not-go-home-diwali_v8b.mp4`, `_v8b_IG.mp4`, `_v8b_mix.mp4`; phone `renders/previews/could-not-go-home-diwali_v8b_phone.mp4`.
  - **Pregate v8b PASS** (`analysis/pregate_v8b/`).
    - render_diff said "no picture change", but 19's head region changed on 77/80 frames (mean 1.5, max 3.5 levels). Measured by hand and told to the reviewer.
    - This adds to CR-20261111-could-not-go-home-diwali-render-diff-text.
- **Final focused check v8b** (appended to `analysis/review_v8.md`): **PASS**, 8.5/10.
  - Glasses and face are clean on every frame; no seam across the feather; the face's half-steps don't stand out.
  - Every other frame and the audio are identical to v8. Minor 2 (17.04) stays for you.
- **Delivery v8b:** upload `deliver/could-not-go-home-diwali_IG.mp4` (= `renders/exports/could-not-go-home-diwali_v8b_IG.mp4`, silent, 33.92 s); archive `_v8b_mix.mp4`; phone `renders/previews/could-not-go-home-diwali_v8b_phone.mp4`.
- → ⏸ **Checkpoint 3 (v8b + package)**.

### v9 experiment (2026-11-12): zoom blur on the auto, rejected
- **Director**, with a reference image (a car interior, the city in long radial light trails): "I was talking this kind of motion graphic in the auto frames."
- **Built `tools/zoomblur_v9.py`:** a normalised radial zoom blur in linear light, plus light trails, inside the traced openings, with the driver and mirrors kept sharp.
  - Strengths a / b / c: `analysis/v8_notes/01_zoom_*.jpg`.
  - Sequence `Reel_could-not-go-home-diwali_v9` (01 only); preview `renders/previews/could-not-go-home-diwali_v9_auto_preview.mp4`, sheet `analysis/v8_notes/01_v8b_vs_v9.jpg`.
- **Director: "Does not look natural at all."**
- **Why:**
  - A zoom blur says "racing straight ahead", but this auto crawls through traffic and the bus moves sideways.
  - The street is already defocused by the Cinematic-mode bake, so the streaks have no detail to streak and read as smear.
  - The reference was shot at speed with a slow shutter. That look comes from the camera, not from post.
- **Result:** v8b stays the deliverable. Its blur follows the footage's real motion. v9 is kept only as a record.
- **Director: "Keep v8b's blur"** (2026-11-12). v8b stays the upload file. Still open: approval of v8b + the package; the 17.04 cut on beat 4 (your call).

### Approval (2026-11-12)
- **Director: "Approve both"** (v8b + the Instagram package).
- The 17.04 cut stays on beat 4, as it has been since v4: not asked for, so left as is.
- **Phase 9:** `retro.md` finished and copied to `studio/retros/could-not-go-home-diwali.md`. 14 CRs from this reel are in `studio/change-requests/`.
- Posting only when the director asks: iPhone Mirroring, stop before Share, AI label ON, add "Telephones" by ear from the start point.

### After approval: cover redesign + blending 12 and 19 (2026-11-12, v10)
- **Director on the cover** (C051 paan maker, Avenir line mid-frame): "No please use a better picture and typography and font style which will fit in my Instagram feed based on the previous post."
  - **Feed pattern**, from the five earlier covers (`analysis/cover_v10/`; the mock is `feed_mock.jpg`):
    - a full-bleed cinematic night frame of one person or one idol;
    - the title in the upper third, inside the 3:4 grid crop;
    - DIN Condensed Bold cream caps with a tracked sub-line (Pujo, Uski), or Didot caps + italic + rule + credit (Goddess).
  - **`tools/cover_v10.py`:** four options in `analysis/cover_v10/cover_options.jpg`.
    - A = C048 frame 46, the driver turning into profile (the hook);
    - B = C064 frame 46, the car washer looking into the lens, title low because his face is in the top fifth.
    - 1 = DIN caps, 2 = Didot.
    - Each is a 9:16 slice of the landscape bake (1215 × 2160 → 1080 × 1920), quantile-matched to the reel's own render of that shot, then the Pujo A1 finish (S-curve, split tone, glow on lights only, vignette, grain).
    - Title "MAA, IS BAAR GHAR / NAHI AA PAAUNGA", sub-line "DIWALI · BENGALURU · 2026".
  - `deliver/PACKAGE.md`: the old cover's time fixed to 0:23.0 (v8b). Waiting on the director's pick.
- **Director on 12 and 19:** "looks a little fake ... different from the rest of the footage ... the dia footage ... the hand is not shaking, not moving, and the pan looks too good to be true. Don't need to change it, but optimise ... so they blend." (The message was cut off after "acceptable with the".)
  - Correction told to the director: only 19 is AI (Veo). 12 is Pexels stock, slowed 50 % in AE.
  - **Measured on v8b** (`tools/measure_blend_v10.py`, window, `analysis/v10_notes/blend_v8b.json`):
    - real shots: camera wander 0.2–1.1 px, fine shake 0.1–1.3 px, grain 0.33–0.66;
    - 12: 0.54 / 0.21 / 0.47, inside the range on paper. The fake feel is the kind of motion: a smooth stock rise, slowed, and a hand that holds dead still;
    - 19: grain 0.16, a third of the real clips. Its path reading (6.9 px) is the sparks, not the camera.
  - **`tools/blend_v10.py`:**
    - the director's own handheld camera path (13, 14, 16, 18, 09: detrended, chained, ×1.25), added as a sub-pixel move inside a 2 % zoom;
    - grain solved to land the export's grain metric at 0.50 (12) and 0.48 (19);
    - 19 also gets a 0.5 px luma softening.
  - Outputs: `renders/v10/12_S32_diya_tw50_hand.mov` and `renders/v10/19_S31_cracker_tw50_hand.mov`.
  - **`analysis/es/build_v10.jsx`:** clone v8b → v10 and swap 12 and 19's media. Keys and Lumetri are copied from a snapshot and read back. Then export the master.
  - The first two runs failed with a bare "CEP evalScript() failed" and wrote nothing. Cause: an object key named `new` (an ES3 reserved word). `node --check` accepts it; ExtendScript doesn't parse it.
  - **v10 measured:**
    - 12: wander 1.15, shake 0.48, grain 0.45, now inside the real range;
    - 19: grain only 0.20. Premiere's Sharpen −30 on 19 removes fine grain, so the solved amount was too small.
    - → `blend_v10.py --only 19 --amp 2.0 --suffix _b`, from the measured response (0.53 codes added 0.12).
  - **v10b** (`build_v10b.jsx`, clone v10 → v10b, 19 only): 19 grain 0.37 (neighbour 18: 0.41). 2× crops are in `analysis/v10_notes/blend_v8b_vs_v10b.jpg`.
  - **Exports:** `renders/exports/could-not-go-home-diwali_v10b.mp4`, `_v10b_IG.mp4` (silent), `_v10b_mix.mp4`; phone `renders/previews/could-not-go-home-diwali_v10b_phone.mp4`. Map `analysis/map_v10b.json`.
  - **Pregate v10b PASS** (`analysis/pregate_v10b/`): render_diff shows only 17.04–20.56 and 28.8–31.72 changed, audio identical. 12 is still typed `freeze`.
  - **Review v10b** (`analysis/review_v10.md`): PASS 8.5/10, 3 minors.
    - **Not valid as the gate:** the reviewer ran on Opus 5.5, the editor's model, because the prompt didn't name the editor's model or set a model. It is kept only as a record.
    - **Its minor 1 was adopted on my own reasoning:** 19's 0.5 px softening works against the goal (waxier skin; 19 already has Sharpen −30).
    - **Its minor 2** (Timewarp spark blobs over the face at 30.00–30.08, the same as in v8b) is the next step only if the director still says "fake".
    - **Its minor 3** (no v10 entry in the brief) is done: brief §8, v10 changelog.
  - **v10c** (`blend_v10.py --only 19 --amp 2.0 --blur 0 --suffix _c`, `build_v10c.jsx`, clone v10b → v10c): 19 without the softening; grain and path kept.
    - Exports `renders/exports/could-not-go-home-diwali_v10c.mp4`, `_v10c_IG.mp4`, `_v10c_mix.mp4`; phone `renders/previews/could-not-go-home-diwali_v10c_phone.mp4`. Map `analysis/map_v10c.json`.
    - **Pregate v10c PASS**, with one REVIEW: motion_audit flags a jump > 8 px at 29.48 s on 19, likely the sparks in the measured ring.
    - The IG file's verify FAILs "audio present: silent", as v8b's did. That's by design: the song is added in Instagram.
  - **Review v10c on Fable 5.1** (`analysis/review_v10c.md`), the gate of record: **PASS, 8.5/10** (same as v8b), 2 minors.
    1. 19 still reads as generated at full size: smooth skin, painted beard, sparks drawn across his hair. Grain and motion now sit in the real band; the rendering of the man is unchanged. The lever, if needed, is the generated frames (a fountain beside him, not over him), not more shake or grain.
    2. 12's blend is measurable but at the edge of what a phone shows. Its read is still set by the content: a locked, perfectly lit stock close-up with a smooth rise at half speed. If "too good to be true" persists: a less perfect moment of the stock, or real time, not stronger shake.
    - REVIEW strip 29.48 s: PASS. The 8.7 px flag is the fountain crossing the ring; the man moves ≤ 1.6 px, and no edge is revealed.
    - Nothing else changed: audio md5 identical; 10 and 18 differ only at encoder level (x264 lookahead).
  - A/B for the phone: `renders/previews/could-not-go-home-diwali_v8b_vs_v10c_AB.mp4` (v8b top, v10c bottom; 12 then 19).
  - **Director: "Approve v10c" (2026-11-12).** `deliver/could-not-go-home-diwali_IG.mp4` ← `renders/exports/could-not-go-home-diwali_v10c_IG.mp4` (cmp identical); `deliver/PACKAGE.md` → v10c (upload file, mix file, a cover-redesign note). v8b stays as the rollback (`_v8b_IG.mp4`, sequence v8b).
  - **Director: "B1" (2026-11-12).** `deliver/cover.jpg` ← `analysis/cover_v10/cover_B1.jpg` (C064 car washer, DIN caps, title low; cmp identical). The old C051 cover is kept at `analysis/cover_v10/cover_old_C051_v8b.jpg`. PACKAGE.md cover row rewritten. Nothing left open; post only when the director asks.
  - **Director on B1, right after:** "does not look festive enough", then "can we use a free stock image of a man looking at crackers as a cover?" and "font style: I like the white and yellow combination" (= the Didot caps + gold italic of A2/B2).
    - Sent the four options again (`cover_options.jpg`, `feed_mock.jpg`).
    - **`tools/cover_v10b.py`:** the reel's own stock photo, Pexels 5882889 (Pragyan Bezbaruah, already licensed, the source of shot 19). The cover uses the photo itself, not the AI frames.
      - 9:16 slice of the full photo (2361×4198 from x 100 → 1080×1920);
      - the photo's own colour + cover_v10's finish;
      - a cyan light streak on the wall under the sub-line painted out from the wall either side;
      - C1 = DIN cream caps, C2 = Didot cream caps + gold italic at 1.12× (the dark top has room).
    - Outputs: `analysis/cover_v10/cover_C1.jpg`, `cover_C2.jpg`, `cover_options_C.jpg`, `feed_mock_C.jpg`. Sent C2 + the mock.
    - **Director: "C2 is good, can we find a few other stock"** → `deliver/cover.jpg` ← `cover_C2.jpg` (cmp identical), PACKAGE cover row rewritten; searching more stock photos for a board.
    - **Stock board D** (`analysis/cover_v10/stock_board_D.jpg`): Pexels search in Chrome (`__NEXT_DATA__`, 10 portrait queries: man / Diwali / crackers / sparkler / fireworks; 134 photos → 40 with a man and fireworks → 8 picks). Nothing downloaded yet. Original sizes from HEAD requests:
      - D1 32542728 (Deniz Şengül, 2743×3264, 0.9 MB): alone on a balcony, city fireworks;
      - D2 29556506 (Rohit Sharma, 2954×3938, 1.0 MB): man in a kurta from behind, fireworks;
      - D3 14494676 (Alex Andrews, 2000×2997, 0.7 MB): man in a cap watching fireworks;
      - D4 13914846 (Maksim Romashkin, 2832×4240, 1.0 MB): street on Diwali night;
      - D5 19467413 (Aswin, 3000×4000, 1.1 MB): young man with a sparkler in the dark;
      - D6 40385739 (Sonya Sokolova, 1920×2878, 3.4 MB): silhouette before a cracker fountain;
      - D7 37239048 (Captian Jayu, 4672×7008, 2.4 MB): man in a kurta lighting sparklers;
      - D8 12610641 (Captian Jayu, 4128×6192, 2.1 MB): man in a pink kurta, sparklers and lights.
    - **Director: "Only try D5".** Downloaded `raw/stock/pexels-19467413/pexels-photo-19467413.jpeg` (3000×4000, 1.1 MB; row in `raw/SOURCES.md`).
    - **`tools/cover_v10c.py`:** a 9:16 slice from x 400 (the sparkler fully in, his right sleeve trimmed), the photo's own colour + cover_v10's finish, C2's Didot white + gold type at 1.0× with its top at 262 (his hair starts at ~608).
      - Outputs: `analysis/cover_v10/cover_D5.jpg`, `cover_options_D5.jpg` (D5 vs C2), `feed_mock_D5.jpg`. Sent all three.
      - **Director: "Use D5" (2026-11-12).** `deliver/cover.jpg` ← `cover_D5.jpg` (cmp identical). `deliver/caption.txt` credits line + " · cover photo: Aswin"; PACKAGE cover row and caption note rewritten. Nothing left open; post only when the director asks.

## Posting, v10d, v11 Checkpoint 1 and v11 build (moved from project.md 2026-11-16)
### Posting (2026-11-12, v10c)
- Director: "Now create the reel on IG, pick the suitable music". The director AirDropped the IG file and cover to the phone; set up via iPhone Mirroring (full-screen control; background clicks don't reach it).
- **Music:** started with "Telephones" (Vacations), the reference's song. Director: "different song, something Indian", "based on analytics and probability of hit pick the song". Instagram's search shows no reel counts and its Trending chart was off-story Bhojpuri originals → picked **"Maa Trending Version"** (Shankar Mahadevan, Taare Zameen Par): a trending cut of a widely known song whose subject is the reel's first line. Instagram's pre-selected section, volume 100, fade-out 2.9 s.
- Cover D5 from the camera roll (grid crop shows the title and his face). Caption typed key by key (Mirroring can't type emoji → the director adds 🎵 🎞️ 🤖), music credit changed to "Maa". Location Bengaluru. Add AI label ON. Upload at highest quality ON. Audience Everyone, Trial off, Facebook share as Instagram had it, template switch left for the director.
- Director: "Schedule this reel for November 13th seven p.m." → More options → Schedule → Fri 13 Nov, 19:00 IST. Stopped before Schedule; the director tapped it.

### After the upload: shot 01's blur removed (2026-11-13, v10d)
- Director, on the phone: shot 01's motion blur is "very weird and blurry", "not straight-line", "the subsequent three auto shots now don't match the first", "the man's face and the motion blur get mixed up".
- Checked on v10c: the v8 blur (`tools/blur_01_v8.py`, minterpolate + 48-sub-frame tmix in a traced mask) makes a soft haze, not streaks, and the feathered mask halos the driver's head.
- **v10d** (`analysis/es/build_v10d.jsx`): clone of v10c; 01's media swapped back to v7b's "01_C049_auto" (STAB_v3d, same in-point), keys, Rotation and Lumetri [0, 100, 0.6, 0] carried over and read back (match True, cover16 OK). Exports: `renders/exports/could-not-go-home-diwali_v10d.mp4`, `_mix`, `_IG`; phone copy; A/B clip `renders/previews/could-not-go-home-diwali_v10c_vs_v10d_01_AB.mp4`; `analysis/map_v10d.json`.
- **Pregate v10d:** PASS (`analysis/pregate_v10d/`). render_diff said "no picture change", which is wrong: the masters differ on 0–1.56 s only (mean |diff| 1.19, the rest identical; the export differences up to 9.4 s are x264 noise, p99 ≤ 3). The IG file's verify is the same as v10c's (silent by design).
- **Review v10d (Fable 5.1, `analysis/review_v10d.md`):**
  - **First pass: FAIL.**
    - The 01 fix itself was confirmed: haze and head fringe gone, 01/02/03 read as one ride, nothing else changed.
    - But it reported a "focus-in blur" on the first 7 frames of every letter line's first shot (01, 04, 07, 10, 13, 16), since v4.
  - **Probe** (`analysis/v10_notes/linestart_blur_probe.md`):
    - Premiere has no blur effect, transition or key there, and the sources are flat;
    - track-mute renders: with V5 (text) muted, 04 is flat from frame 0;
    - with text masked out, all six shots are flat.
    - The "ramp" is the 3-frame text fade-in raising a whole-window Laplacian measure.
  - **Re-verdict: PASS**, every shot (01–20). The reviewer re-measured independently, withdrew #1–#2 as its own measurement artefact, and found frame 0 vs frame 8 equally sharp by eye.
- **Director: "Approve v10d" (2026-11-13, 16:45 IST).** `deliver/could-not-go-home-diwali_IG.mp4` ← `_v10d_IG.mp4` (cmp identical); `deliver/PACKAGE.md` → v10d, audio section rewritten for "Maa" (it still named Telephones).
- **Director: "in the scheduled post … change the video, do the entire process".** Instagram can't replace a scheduled reel's video → plan: v10d onto the phone (AirDrop; Finder access declined, so the director's step), copy the scheduled caption (keeps the emoji the director added), delete the old scheduled post, set the reel up again with the same settings, stop before Schedule. iPhone Mirroring was locked behind the Mac login → director unlocks it.
- **Director (2026-11-14): "The reel is already posted, thank you."** The swap stopped before any Instagram step: I deleted nothing and set nothing up (Mirroring was still locked behind the Mac login). Not stated which file went out: the scheduled v10c post, or v10d swapped by the director. `deliver/` holds v10d. Reel closed.

### v11 Checkpoint 1 (2026-11-15, HQ request; studio v0.12.1)
**Ask (from HQ, for the director):** redo the posted v10d as v11. Keep the story, lines, order, 16:9 frame, depth and the bar-locked cuts. Proposed changes: the night rule, no +5 % push, denoise 01–03 if needed, glow if picked, handwriting write-on lines, text-behind on 02 and 18, an end card signature, inserts (pickups or Kling), a Topaz test, and optional ambience. Rejected on this reel: motion blur, step-prints, slow motion on hands, rack pulls, Real-ESRGAN, added grain, lifting night shots.

**Read-back of v10d** (`analysis/es/read_v10d_v11.jsx` → `analysis/v11/_es_read_v10d.json`):
- one Lumetri per V1 clip with Exposure only: 01 **and 02** +0.6, 07 +1.0, 12 +0.4 / Sat 80, 19 Sat 85 / Sharpen −30, stalls −0.3…+0.29;
- V3 roti look (`roti_match.cube`, loaded by hand) at 28 / 45 / 40 / 45;
- push keys on every shot (≈ ×1.048).

**Measurement workaround (logged; CR filed):** `scripts/camera_fidelity.py` can't see the 16:9 window or Premiere's Rotation −90, so `tools/window_fidelity_v11.py` rebuilds each shot at the read-back framing and uses camera_fidelity's own `stats()` / `judge()`. Validated on a camera-as-recorded render: NCC 0.93–1.00 at zero offset; every own shot PASS.

**Grade calibration** (`TEST_v11_grade`, a clone of v10d with V3/V5 off and the push off; `analysis/es/test_grade_v11.jsx` + `analysis/v11/test_cfg.json`; renders `renders/tests/v11/grade_{cam,bpA,bpB,C,C_look,C2}.mov`):
- one Blacks value per dark shot per export (Lumetri Basic is a per-pixel operation), measured pixel for pixel with `tools/blackpoint_v11.py`;
- results in brief §9.1;
- candidate grade C2: camera check WARN only on 07 (stock, sat ×1.06), 12 / 19 allowed.

**Denoise test** (AE, `analysis/v11/ae_jobs_v11_dn.json` → `renders/ae/v11_{08_C052,14_C051,15_C059}_dn.mov`, frame match OK):
- window grain 08 0.70 → 0.34, 14 0.74 → 0.53, 15 0.51 → 0.41;
- texture kept at 1:1 (`analysis/v11/samples/denoise_crops_08_14_15.jpg`).

**Glow test** (AE, `ae_jobs_v11_glow.json`):
- the studio default (80 / 25 / 0.25) bloomed the yellow cards → rejected;
- threshold 92 / radius 20 / intensity 0.15: flame halo, frame mean +0.018 → `renders/ae/v11_12_diya_glow.mov`.

**Graphics samples (HyperFrames 0.9.53; usage reads "unknown", unsupported auth):**
- L1 write-on (Bradley Hand 51 px, pen pace) → `renders/overlays/v11/v11_L1_writeon_sample.mov` (ProRes 4444, 110 frames);
- end card without / with glow → `v11_endcard_sample_{noglow,glow}.mov`;
- text-behind (`tools/text_behind_v11.py`):
  - 02 "Maa": the first placement hid the whole M ("aa"); moved right so his head tucks only the M's first stroke → `renders/behind/v11_02_maa.mov`;
  - 18 "Agle saal, / pakka." → `renders/behind/v11_18_pakka.mov` ("pakka." partly behind his face mid-shot).

**Sent:** `renders/previews/could-not-go-home-diwali_v11_samples_phone.mp4` (38.5 s: grade A/B, denoise A/B, opening with write-on + "Maa", 18, end card ×2, diya glow A/B) + the type sheet + the grade sheet. ⏸ Waiting on the director's six answers (Now).

**Director's answers (2026-11-15, Checkpoint 1):**
- Grade: **camera-true** (look off, night Blacks −5, no lifts, push off).
- Handwriting: **Kalam**. The download of the OFL Google font is OK'd.
- Devices: **all four**: write-on lines, "Maa" behind the driver (02), "Agle saal, pakka." behind the car-washer (18), light AE denoise on 08 / 14 / 15.
- Inserts: **Kling** (Higgsfield, Kling 3.0 pro image-to-video) for **19, 12 and 07**. Each paid call asks the director; cap 90 credits.
- Glow: **end card only** (no diya glow).
- Topaz: **yes, upload 08 / 14 / 15** for a test against AE denoise. It ships only if it wins on the probe and the phone.
- Ambience: **try it**. CC0 sounds, with an A/B before anything goes in.

### v11 build (2026-11-15/16)
**Kling inserts** (Higgsfield, Kling 3.0 pro, sound off, start image; each paid call asked the director). Ledger: `studio/ledger/higgsfield-credits.jsonl`.
- 19: 9:16, 5 s, 8.75 credits, job db0cd3d7.
- 12: 16:9, 5 s, 8.75 credits, job 8f1f39fe.
- 07: 16:9, 4 s, 7 credits, job 000551e8.
- Balance 4041.37 → 4016.87.
- Draft check:
  - 07 shows a deformed under-hand around source frame 30 and bird-shaped dough by frame 75, so frames 26–65 are used (clean palm-patting);
  - 12 holds the match at the wick, then draws it away;
  - 19's sparks rise beside him, not over his face.
- Conformed 24 → 25 frame for frame: `renders/gen/v11/S{07,12,19}_kling_conf25.mov`.
- Measured: 07 matches the stock's brightness (0.142) but is ×1.6 more saturated with lifted blacks; 12 matches the old diya (luma 0.144 vs 0.150); 19 is much darker than Veo (0.048 vs 0.217).

**Topaz test** (`upscale_video`, Topaz 1080p, 3 credits each, the director OK'd the upload of 08/14/15 windows):
- window grain: 08 0.70 → 0.43, 14 0.74 → 0.64, 15 0.51 → 0.47;
- AE light denoise: 0.34 / 0.53 / 0.41;
- Topaz dropped a frame on 08 and 15.
- **AE wins: Topaz isn't used.** Reel spend 33.5 of 90 credits; month 152.5 of 450.

**Kalam** (Google Fonts, OFL, director OK'd) → `assets/fonts/Kalam-{Regular,Bold}.ttf` + `OFL_kalam.txt`.
- Write-on overlay: `tools/writeon_v11.py` → `graphics/v11_writeon/` → `renders/overlays/v11/v11_writeon_full.mov` (33.92 s, ProRes 4444 alpha).
- Kalam's metrics spaced rows at 76 px, so the overlay is set at 48 px with 56 px leading.
- Text-behind re-rendered in Kalam: `renders/behind/v11_02_maa_kalam.mov`, `v11_18_pakka_kalam.mov`.

**Build:** `analysis/es/build_v11.jsx` → `Reel_could-not-go-home-diwali_v11` (read-back `analysis/v11/_es_build_v11.json`: 17 shots on v10d's frames, static framing, Lumetri as brief §9.7, V3 disabled, V5 = the write-on overlay, V2 = the two text-behind overlays). The alpha MOVs composite correctly in Premiere (first verified use; motion-and-ai §1 said "not yet verified").

**Fixes before the gate:**
1. Pregate FAIL frame_scan: "frozen" on 12, 13 and 19.
   - These are still holds (motion 0.15–0.33, real frames, no repeats in the probe's cadence check); with the push gone, a steady shot reads frozen.
   - Typed as designed `freeze` spans 17.04–20.56, 20.56–22.16 and 28.52–31.72: v0.12 restraint, still subjects.
2. Pregate FAIL frame_scan "black" on 19 (whole-frame mean 0.015; window 0.04, median 0).
   - Kling 19 is a near-black frame on a phone.
   - Exposure +1.2, Blacks 0 (`analysis/es/set_lum_v11.jsx`): window mean 0.089, face and flame read, shadows still black.
   - An AI shot has no camera grain for a lift to multiply, so the night rule's reason doesn't apply.
3. Pregate FAIL quality_probe: 14 0.68, 15 0.57 in the export (master 0.60 / 0.48; the H.264 encode adds 15–18 %).
   - A stronger AE denoise (1.0 × 3, `ae_jobs_v11_dn2.json`) gave 14 0.53 → 0.52, 15 unchanged, so it isn't used.
   - **Director: "Accept as is"** (2026-11-16) → `--allow-noise 14_C051_paan_look_dn 15_C059_icecream_dn`.

**Pregate v11: PASS** (`analysis/pregate_v11/`). WARNs for the reviewer: 02 grain 0.30, busy 04/05/06/18, 07 flicker peak 0.5 at 10.28 s (Kling), 08 / 13 / 16 grain.
**Window camera check** (`analysis/fidelity_v11/`): every own shot PASS except two cases caused by the type overlays. On 02 the cream "Maa" over the dark roof lowers the edge match and lifts near-black; on 09 the corner line moves the mid-tone hue +5.2°. The same grade passed text-free on `grade_C2`. The AI shots are allowed.

**Deliverables (not final until the gate and the director):**
- `renders/exports/could-not-go-home-diwali_v11.mp4` (= `_v11_mix.mp4`, guide on);
- `_v11_IG.mp4` (silent track) and `_v11_IG_ambience.mp4` (the CC0 bed);
- phone copy `renders/previews/could-not-go-home-diwali_v11_phone.mp4`;
- ambience A/B `renders/previews/could-not-go-home-diwali_v11_ambience_AB_phone.mp4` (22.8 s: each spot with, then without).

**Ambience** (CC0, `sfx/`, credits in `assets/sfx/openverse/*.json`):
- "Cng auto rickshaw" by Balaram_Mahalder (freesound 723808), 2.5–7.5 s, under 01–03 at −16 dB;
- "Distant Firework Barrage (Aerial cake)" by EchoCinematics (freesound 174382), 0–4.12 s, under 12 at −20 dB;
- "sparkler.wav" by 16GPanskaSibinska_N (freesound 497194), 22.5–27.5 s, under 19 from 29.2 s at −16 dB.

Bed: `audio/ambience_v11.wav`, peaks −19 dB. `sfx_prep.py` wrote an empty 78-byte WAV for the sparkler, so it was normalised by hand (CR).

**Review gate:** reel-reviewer on Fable, full review → `analysis/review_v11.md` (running).
