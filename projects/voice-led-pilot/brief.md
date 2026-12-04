# Brief — written by the editor, approved by the director

> Claude writes this file after the interview and footage analysis. The director only answers questions, shares references, and approves. Don't fill it in by hand; ask Claude to change anything.

**Status:** **approved at Checkpoint 1 (2026-12-01, round 1)**: EDL v1b as previewed (`renders/previews/voice-led-pilot_p1b_phone.mp4`). Words approved at Checkpoint 0 (2026-11-30); voice v5A at Checkpoint 0b (2026-12-01, round 6); radio edit v5A fixes the timing. Next: the Premiere build. Voice, radio edit and pictures are filled in after each checkpoint (`studio/plans/voice-led-pipeline-2026-11-29.md`, Pilot run sheet).

## 1. The idea
- **Reel type:** hybrid (generated Hinglish VO over an Instagram library song; no speech in the footage).
- **Flow:** voice-led (pilot). Words → voice → radio edit → pictures. After the radio edit, picture notes may not move a line.
- **Playbook:** story-montage. **Overrides:**
  - no sizzle hook, no photo prints, no split screen, no B&W prologue: the restraint default (effects-playbook §0) and the reference's locked-off holds;
  - the recurring character is the narrator, unseen until the turn: his POV feet appear exactly on "camera neeche kiya" (15.16), not a person on screen every 5–8 s;
  - 23.76 s, not 45–60 s.
- **Style:** no approved profile (director, 2026-11-29: "Playbook + [the reference creator]"). Targets come from the playbook and the measured the reference creator reference (below).
- **One-line concept:** "I'm one of them." A week of filming men who sit alone in Bangalore, until the camera turns down and the filmmaker finds he is one of them.
- **Story arc:** setup (I filmed them) → list (where they sit) → what they do (nothing, they just sit) → contrast (the world rushes, they stay) → turn (I lowered the camera) → payoff (I'm one of them).
- **Goal:** recognition; the viewer sends it to a man they know.
- **Audience:** young urban Indian men and the people who love them; Hinglish speakers.
- **Target length:** 20–30 s (≤ 30.1 s, the song's Instagram preview section).
- **Footage:** the Men Sit Alone shoot (32 clips, Bangalore, Nov 14 / 15 / 21), linked from `projects/men-sit-alone/raw/b-roll/Men Sit alone/` (`raw/SOURCES.md`). Its Phase 1 analysis is reused read-only (`projects/men-sit-alone/analysis/clip_notes.md`, `orientation.json`, `ingest.md`).

## 2. Hook (0–3 s)
- **Line:** "Ek hafte tak maine akele baithe aadmiyon ko film kiya." (10 words; voice from 0.21 s, line done 3.67 s).
- **Shot:** C083, a man alone on a bus-stop bench, head down over his phone, 0.00–4.20 s (camera 0.30–3.80, steady window 0–5 s). The first frame is the subject; voice from 0.21 s; the picture changes at "Footpath" (4.20).
- **Visual move:** none planned (locked-off, restraint default). What moves inside the frame: the man's head and thumbs on his phone, people on the pavement and traffic behind the shelter. CLAUDE.md §4a asks for "immediate visual motion" in 0–3 s; this hold overrides it on the restraint default and the reference's locked-off holds, **for the director to confirm at Checkpoint 1** (alternative: a gentle push-in on C083, ~4 % over the 4.2 s, allowed on steady holds, effects-playbook §0).
- **On-screen text:** the VO subtitle only.

## 3. References → concrete parameters
| Reference | What we take from it | Measured |
|---|---|---|
| The reference creator's reel (measured in Men Sit Alone, `projects/men-sit-alone/analysis/clip_notes.md`) | locked-off men alone, hard cuts, no transitions, one quiet serif line | 4 shots of ~2.2 s in 8.9 s; first cut ~2.2 s |

## 4. Treatment
### Pace and cuts (pictures to the locked radio edit)
- 10 shots in 23.76 s, 0.92–6.20 s (median 1.62 s). Every cut sits 1 frame before a clause onset measured on the VO stem's waveform (CLAUDE.md §4b); no cut lands inside a pause.
- The list ("Footpath pe, Scooter pe, Dukaan mein") gets one shot per word (0.92 / 0.92 / 1.36 s); the rest are holds. "Phir maine…" plays over an empty park path (C077), and the cut to the narrator's POV lands on "camera" (15.16). The payoff shot holds 6.2 s while the song answers ("Main pal do pal ka shayar hoon", 19.9–23.44), then fades to black over the last 10 frames (23.36–23.76; a Dip to Black / opacity keys on V1, audio fades over the same 0.4 s). The reel ends on the song's 23.75 beat.
- Hard cuts only; no transitions, moves, speed changes, flashes or SFX.

### Framing
- **The 16:9 film frame inside 9:16** (picture band 1080×608, y 656–1264, black bars from `renders/overlays/letterbox.png`): the director's saved references are 23 of 30 horizontal with bars; landscape shots show the **full camera width** (Scale 28.125 after the clip's checked rotation, Men Sit Alone's `orientation.json`).
- The two vertical shots fill the width and are positioned on the man (C087 band centred at 44 % of the frame height: face + phone; C090 at 50 %: the man + his scooter). They lose height, not width.
- **Rotation:** camera files and bakes are 3840×2160 with a −90 rotation tag (Premiere shows them portrait). The EDL's `rotation` is the **Motion → Rotation to type in Premiere**, the same for a camera file and its bake (bakes keep the tag): +90 or −90 per clip from Men Sit Alone's checked `orientation.json`; 0 for the true vertical C087 and C090.
- Alternative for Checkpoint 1: full 9:16 like Men Sit Alone (landscape shots then show ~32 % of the camera width; landscape framing is the director's pick, CLAUDE.md §3). Choosing it means a new EDL v2 and storyboard (Scale/X per shot, subtitles over the picture).

### Frame rate (Checkpoint 1 question)
- The ten shots: **30 fps × 6** (C083, C087, C073, C077, C066 ≈ 30.3 VFR, C082 29.15 VFR on the camera / 30 as baked) and **25 fps × 4** (C090, C095, C094, C092). The pool is 30 fps × 23. CLAUDE.md §3's default is the most common rate: **30**.
- **Plan in EDL v1b: 25 fps**, the 30 fps files conformed by interpretation (`set_override_frame_rate` 25, never `speed_change`): they play 17–18 % slower: the hook (C083: a bus stop, with cars behind), the footpath man, the park benches, the park path, and the two POV shots (handheld). Rates come from the file actually played (`tools/fix_baked_rates.py`: bakes keep their camera's rate, C066 30.3 → 0.8244, C094 25 → 1.0).
- **Option: 30 fps** (the studio default): the six 30 fps shots at real speed; the four 25 fps shots conformed to 30 play 20 % faster (scooter man 0.92 s, vendor 1.36 s, traffic 1.6 s, the old man 1.64 s).
- **Option: 25 fps at real speed** (Premiere drops 1 frame in 6 from the 30 fps shots): real speed everywhere; a small judder on moving parts (cars behind C083, handheld POVs).

### Colour
- **Camera-true** (effects-playbook §A0): per-clip primary correction only, no creative look, no texture. C090 is a dark lane at dusk (17:02) under neon shop lights: it keeps the camera's exposure (§A0, v0.12.1) and stays darker than its neighbours.
- **Cinematic-mode depth baked** at the recorded focus for C083, C087, C073, C094, C066, C082 (`scripts/cine_bake.py`, `analysis/edl_v1_baked.json`). Men Sit Alone found C087's bake edge "boiled"; on the 2 fps preview sheets (`analysis/watch_p1/`) the 0.92 s used here looks clean; the pregate's full-rate strip checks it, and the fallback is the unbaked camera file.

### Effect list (restraint by default, effects-playbook §0)
None. Real speed (apart from the 30 → 25 conform), hard cuts, locked-off holds, a fade to black at the end.

### Type and graphics
- **Subtitles only:** Hinglish in Roman letters, exactly what's said (director, Checkpoint 0), Baskerville 46 px, cream white (#F2EEE4), centred in the lower black bar (y ~1334–1394), clear of the bottom 320 px. One caption per clause (11 captions; L5 split at its real pause: "Phir maine…" / "camera neeche kiya."), each change snapped onto the cut when within 2 frames of it, all on the 25 fps grid, held to the next caption when the gap is under 0.8 s (`renders/overlays/subs/`, times in `analysis/edl_v1b.json`). **Overrides:** the story-montage playbook's one quiet serif line over the profile's DIN Condensed, and over CLAUDE.md's 2–4 words per line (L1 runs 4 + 5 words on two rows, L6 6 words on one).
- **Tracks:** V1 shots; **V5** `renders/overlays/letterbox.png` (bars, the whole reel); **V6** subtitles, above the bars.
- No title card, no end card.

### Voice (generated, v0.13 / v0.14)
- **Voice (locked, v5A):** Voice A ("VLP Narrator (designed)", VoiceStudio 126b8a49, an OmniVoice design, seed 42) re-voiced on **VoxCPM2** by cloning one calm reference read of it (`audio/vo/pinned/ref/ref_a_s0.45.wav`), with the delivery direction "calm, intimate, speaking softly and naturally to one close friend, conversational Hindi, not performed". Six whole lines, used as spoken (no tempo, holds, pitch edits or cuts inside lines): `audio/vo/voxcpm/A/lines/`, manifest `audio/vo/voxcpm/A/vo_manifest.json`. History: Checkpoint 0b took 6 rounds (`project.md`).
- **Whose:** `designed` (an original VoiceStudio voice, no real person).
- **Language:** Hinglish, rendered as VoiceStudio "Hindi" with Hindi words in Devanagari; English loanwords tested in both scripts.
- **Engine / use:** `noncommercial` (director, 2026-11-29). Final engine VoxCPM2 (Apache-2.0, installed 2026-12-01 with the director's OK); the cloned reference was made with OmniVoice (CC-BY-NC), so the reel stays non-commercial.
- **Label:** generated VO. Instagram package: AI label + "Voice: AI, made with VoiceStudio".

### Sound
- **Tracks for the build** (`analysis/edl_v1b.json` audio): **A1** the VO stem `audio/vo/vo_stem_v5A.wav` at 0 dB (−16 LUFS, true peak −1.5 dB, room tone −66 dBFS), start 0, in 0; **A3** the guide copy `audio/music/main_pal_do_pal_guide.wav` (converted from `assets/music/main_pal_do_pal_ig_preview_guide.m4a`) at **−13.98 dB** (= 20 %, the director's upload level), start 0, in 0. Both fade over the last 0.4 s. Clip sound (A2) **muted**; **no SFX** (the restraint default and the playbook's "SFX only with a visible cause"; confirmed at Checkpoint 1). Sound design = the VO, its room tone and the song.
- **Levels measured:** the locked radio mix (VO + guide at 20 %) is −15.2 LUFS, peak −2.8 dBFS. Exports: `_mix` (A1 + A3) to −14 LUFS ± 2 / ≤ −1 dBTP (`verify_render.py`); `_IG` = A3 muted, VO only, checked with `--profile ig-quiet`.
- **Instagram song:** Mukesh, "Main Pal Do Pal Ka Shair Hoon" (Kabhi Kabhie, 1976), the library song the director picked for Men Sit Alone; Instagram audio page `/reels/audio/215580506416842/` (`assets/music/README.md`). The guide is Instagram's own 30.1 s preview of it. **At upload:** add that song, keep its default start (the preview section: the first sung "Main" at ~2.0 s into the reel), set the music to 20 % and the original audio (our VO) to 100 %. **Check:** Mukesh's "Main pal do pal ka shayar hoon" must start ~0.9 s after "…ek hoon" (19.9 s). **Fallback** if the default start differs: drag the song's start until the first sung "Main" lands at 2.0 s. If the song isn't offered in the app, stop and pick another route with the director (the `_mix` can't be posted).
- **Beat grid:** `analysis/beats.json` (129 BPM as detected; beats 23.29, 23.75; the reel ends on 23.75). **Music gaps:** `analysis/music_gaps.json`: 2 gaps, 2.1 s in all; the song is sung almost throughout, so the VO lines sit after the singer's phrase ends.
- **Radio edit (locked, v5A):** `analysis/radio_v5A.json` → `renders/previews/voice-led-pilot_radio_v5A.wav`. The payoff "Main bhi unmein se ek hoon" (17.60–19.04) is answered by Mukesh's "Main pal do pal ka shayar hoon" (19.9–23.44). Picture notes may not move these times (run sheet step 4).

| line | start | end | words (Whisper, reel time in `analysis/radio_v5A_lines.json`) |
|---|---|---|---|
| L1 | 0.20 | 3.67 | एक हफ़ते तक मैंने अकेले बैठे आदमियों को फिल्म किया. |
| L2 | 4.25 | 6.81 | फुटपाथ पे, स्कूटर पे, दुकान में |
| L3 | 7.44 | 10.00 | कोई कुछ कहता नहीं, बस बैठे रहते हैं. |
| L4 | 10.58 | 12.82 | दुनिया भागती रहती है वो रुके रहते हैं |
| L5 | 13.80 | 16.52 | फिर मैंने कैमरा नीचे किया |
| L6 | 17.60 | 19.04 | मैं भी उन में से एक हूँ |

## 5. Clips
Picked from the whole pool on per-line sheets of upright frames inside each clip's steady window (`analysis/picks/L1–L6.jpg`, `tools/line_sheet.py`).

### Shot table (EDL v1b, `analysis/edl_v1b.json`; built from `edl_v1b_baked.json`)
| # | Reel s | Clip | Camera s | Line | What in the frame shows it |
|---|---|---|---|---|---|
| 1 | 0.00–4.20 | C083 (bake) | 0.30–3.80 | Ek hafte tak maine akele baithe aadmiyon ko film kiya. | a man alone on a bus-stop bench, head down over his phone |
| 2 | 4.20–5.12 | C087 (bake) | 0.50–1.27 | Footpath pe, | the man in the white shirt sitting on the footpath against the wall |
| 3 | 5.12–6.04 | C090 | 0.20–1.12 | Scooter pe, | a man on his scooter in a dark lane at dusk, phone to his ear |
| 4 | 6.04–7.40 | C095 | 2.00–3.36 | Dukaan mein. | the vendor sitting alone in his stall |
| 5 | 7.40–10.52 | C073 (bake) | 4.90–7.50 | Koi kuch kehta nahi. Bas baithe rehte hain. | two men on separate park benches, not talking, just sitting |
| 6 | 10.52–12.12 | C094 (bake) | 0.50–2.10 | Duniya bhaagti rehti hai, | traffic passing behind an auto rickshaw whose driver sits still (checked on the preview: buses and cars pass) |
| 7 | 12.12–13.76 | C092 | 0.10–1.74 | woh ruke rehte hain. | the old barefoot man standing still while people and scooters pass (he starts walking only after 2 s, outside the shot) |
| 8 | 13.76–15.16 | C077 | 1.90–3.07 | Phir maine… | the long park path, empty: the narrator alone, the moment before the camera turns down |
| 9 | 15.16–17.56 | C066 (bake) | 1.00–2.98 | camera neeche kiya. | the camera looks down: the narrator's own legs, red Converse on the park grass |
| 10 | 17.56–23.76 | C082 (bake) | 0.00–5.17 | Main bhi unmein se ek hoon. | the narrator's feet on a ledge among fallen flowers: he sits alone too |

Cut onsets are measured on the VO stem's waveform; "woh" (12.16) was checked by transcribing the audio from 12.12 ("वो रुके…" starts there; Whisper's 11.94 runs early).

Changed from the word-stage pool check: L3 is one hold of C073 (C096's frame is crossed by passers-by at both ends; C097 is 1.2 s, too short for a clause); L4's world is C094's traffic (sharper than the walkers C074/C079 and the porter C093) and its still man is C092 (C097 too short); L5 is split over C077 and C066 so the POV lands on "camera" (goldfish).

### Line table (words first: ⏸ Checkpoint 0)
Shots are picked **after** the radio edit. The "pool check" column only confirms that the footage can show each line, so no line is approved that no shot can show (11 rounds in the first five reels went to shots that didn't show their line).

| id | Line (Hinglish, as spoken) | Rendered as (VoiceStudio, Devanagari) | English (subtitle option) | Pool check: footage that can show it |
|---|---|---|---|---|
| hook | Ek hafte tak maine akele baithe aadmiyon ko film kiya. | एक हफ़्ते तक मैंने अकेले बैठे आदमियों को फ़िल्म किया। | For a week, I filmed men who sit alone. | yes: bus-stop bench man (C083), park bench (C073) |
| l2 | Footpath pe. Scooter pe. Dukaan mein. | फ़ुटपाथ पे। स्कूटर पे। दुकान में। | On the footpath. On a scooter. In a shop. | yes, one shot per word: C087 (footpath, wall), C090 (scooter, night), C095 (his stall) |
| l3 | Koi kuch kehta nahi. Bas baithe rehte hain. | कोई कुछ कहता नहीं। बस बैठे रहते हैं। | Nobody says anything. They just sit. | yes: C073 park bench, C097 steps |
| l4 | Duniya bhaagti rehti hai. Woh ruke rehte hain. | दुनिया भागती रहती है। वो रुके रहते हैं। | The world keeps running. They stay still. | yes: walkers C074 / C079 / porter C093, then a still man (C097, 1.2 s) |
| l5 | Phir maine camera neeche kiya… | फिर मैंने कैमरा नीचे किया… | Then I lowered the camera… | yes: POV down at red Converse on the grass (C066) |
| l6 | …main bhi unmein se ek hoon. | …मैं भी उनमें से एक हूँ। | …I'm one of them. | yes: POV red Converse on a ledge with flowers (C082) |

43 words; at a calm 2.5–3 words/s, about 16–19 s of speech in a 25–30 s reel.

**Hook options** (Checkpoint 0):
1. **"Ek hafte tak maine akele baithe aadmiyon ko film kiya."** (10 words, confession) ← recommended: it states what we're watching and plants the "I" the twist pays off.
2. "Maine socha tha yeh reel un aadmiyon ke baare mein hai." (11 words, set-up for the twist; the payoff becomes "…par yeh mere baare mein thi.")
3. "Is shehar mein har kone pe ek aadmi akela baitha hai." (11 words, observation; weaker link to the twist.)

### Review gate targets for this reel (replace the playbook's section thresholds)
- Every cut 0–2 frames before its clause onset (`analysis/radio_v5A_lines.json`); no cut inside a pause; no subtitle visible across a cut.
- Shots: the list shots 0.92–1.36 s, every other shot ≥ 1.4 s; median 1.6 s (± 25 %).
- Camera: locked-off; drift ≤ 6 px per 0.5 s at 136 px width on the holds (C073 is the loosest: ≤ 6); no stabiliser banner.
- Picture checks measure the band only (y 656–1264); the bars are designed black. Designed span: the fade 23.36–23.76.
- Camera-true: every shot inside its camera bands (`camera_fidelity.py`); C090 allowed darker than its neighbours.
- Audio: `_mix` −14 LUFS ± 2, ≤ −1 dBTP; `_IG` VO only (`--profile ig-quiet`).

## 6. Must-haves / must-NOT-haves
- The words are approved before the voice; the voice before the radio edit; the radio edit fixes the timing before any picture is cut.
- Restraint default: real speed, hard cuts, still or steady camera (effects-playbook §0).
- No line claims something about a real stranger that the footage doesn't show (no invented back-stories).
- Never clone a real person's voice without their written consent. The voice is now the voice owner's, cloned with his written consent (`consent/Voice Cloning Consent Form.docx`); **posting waits on his confirmation from his own account** (Checkpoint 3).
- The people on screen are strangers filmed in public (Men Sit Alone shoot), without releases; the VO only says what the footage shows (men sitting alone), and invents nothing about them.
- **Package:** the AI label on (generated voice); credit line "Voice: AI, made with VoiceStudio (OmniVoice, VoxCPM2)" plus the studio's AI-edit line; non-commercial post (director, 2026-11-29). Cover candidate: C082 at ~20 s (the feet among the flowers) or the hook frame; chosen at Checkpoint 3.

## 7. Decisions at Checkpoint 1 (director, 2026-12-01)
- **Framing:** the 16:9 film frame with bars (as previewed).
- **Frame rate:** 25 fps, the 30 fps shots conformed by interpretation and 17–18 % slower (as previewed), overriding CLAUDE.md §3's most-common-rate default.
- **Hook:** held still (overrides §4a's "immediate visual motion"; restraint default).
- **Sound:** VO + song only; no SFX; clip sound muted.

Settled at Checkpoint 0: the POV feet (C066, C082) are the director's own; subtitles in Hinglish (Roman); the song stays under the VO at one level (20 %) for the whole reel, since Instagram can't duck.

## 8. Open questions
- none
