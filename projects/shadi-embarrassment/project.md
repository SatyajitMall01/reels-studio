# Project Log

| Field | Value |
|---|---|
| Reel name | shadi-embarrassment |
| Status | **Finished:** v6 approved, Premiere finish delivered (2026-12-05) |
| Reel type | hybrid (V.'s cloned first-person narration + 17 full-frame LTX scenes from the photos + 3 real clips + score) |
| Playbook | story-montage (closest), with overrides in brief v2.1: 16:9 2:1 frame, first-person cloned narration, every photo a full-frame AI scene, mock-epic score. CR filed for a photo-story playbook |
| Flow | footage-first |
| Arch version | 0.24.0 |
| Pilot | yes |
| Current round | 10 |
| Premiere project | `premiere/shadi_people_vs_v.prproj` |
| Latest sequence | `Reel_shadi_v6_finish` (v5's kept as the rollback) |
| Latest export | `renders/exports/shadi_v6_final.mp4` (1:44.9, Premiere finish; master `shadi_v6_premiere_master.mov`) |
| Started | 2026-12-04, from the HQ session |
| Director's words | "a small project called Shadi Embarrassment … for V." (V. is a person's short name; kept out of this tracked file until the director clears it for the public repo) |

## Now
<!-- Rewritten at the end of every round, in at most 30 lines. A new session reads this block and the latest round only (skill Phase 0). -->
- **Status (2026-12-05):** **v6 APPROVED: final.** v5 with the director's last line linked to the court (Round 10). The screen file is `renders/exports/shadi_v6_final.mp4` (1:44.9); master `renders/exports/shadi_v6_premiere_master.mov`, phone copy `renders/previews/shadi_v6_final_phone.mp4`. Project `premiere/shadi_people_vs_v.prproj`, sequence `Reel_shadi_v6_finish` (locked; v5's kept as the rollback). Committed on `main` as "shadi-embarrassment: final cut (v6), pilot retro and two CRs" (not pushed). V.'s name and the v1–v4 film tagline live in the git-ignored `analysis/private_names.json`, which the tools read; without that file they draw "[GROOM]".
- **Locked:** 16:9, 2:1 picture, 24 fps; V.'s cloned voice (consent `raw/consent/`, **non-commercial only**: never monetised); line 20 uncensored (director); AI labelled in the credits.
- **Story:** courtroom roast (Round 8; script `audio/vo/script_v3.md`). Score "Investigations" + Pachelbel's Canon (CC BY, credited).
- **Grade:** per-shot measured Lumetri primary on V1; F125/2393 at 40 % + a matched vignette on V3; type on V5 (Round 9).
- **Pilot close-out:** retro `studio/retros/shadi-embarrassment.md`; CRs motion-continuity and ltx-real-people (2026-12-05), photo-story-16x9-ltx (2026-12-04).
- **Open (only if the director wants them):**
  - a photo of V. with the bride (under the sentence);
  - true stories from the boys;
  - English subtitles;
  - screening specs and date;
  - an Instagram package (non-commercial, AI labels; the swear word may limit reach);
  - Kling/Veo for the hero scenes.

## Round 0: Interview
<!-- Answers as the director gives them. -->
- 2026-12-04: Round 1 questions sent.
- 2026-12-04, director's answer (paraphrased):
  - A friend of the director's sent a shared photo album about one of *his* friends, V., the **groom**. The reel is a wedding video that **embarrasses the groom**, made from the album's clips and photos.
  - Length **1:00, 1:20 or 1:50**: longer than the studio default, by the director's choice.
  - **Not a slideshow**: it has a storyline. Mood board first.
  - **AI generation from the photos**, keeping each photo's own setting and the people in it (no new settings), with V. as the central character.
- Album surveyed in Chrome (thumbnails only, nothing downloaded): 47 items, 2015 → 2026, 43 photos, 3 videos (2023), 1 GIF. Per-item notes in `analysis/album_inventory.md`, link and names in `raw/SOURCES.md` (both git-ignored).
- Reel type: probably `hybrid` (photos + 3 videos + AI shots + music, voice still open); playbook closest is `story-montage` (one recurring character). A photo-led wedding roast fits no playbook well: CR due once the format is settled.
- Rules to hold for AI shots of real people (proposed to the director): affectionate roast only; no AI on the shirtless photos (#19, #30, #38); nothing sexual, no added alcohol or drugs, nothing that changes anyone's body; every AI shot labelled; each paid run needs the director's OK. The studio's per-reel AI caps ($4 and 4 shots on OpenRouter, 90 Higgsfield credits) are too small for a photo-led reel of this length: raise for this reel only with the director's yes.

## Generation window
- 2026-12-05 11:57–12:10, LTX retake s28b (seed 11, 12.7 min, rc=0). **CLOSED 2026-12-05 12:10.**
- 2026-12-05 10:47–11:07, LTX v5 scenes (`renders/ai/scenes/run_all.sh`, skips the 17 done): s10 (11.9 min), s13 (10.4 min), seed 7, both rc=0, swap 15–16 of 16–17 GB. **CLOSED 2026-12-05 11:07.**
- 2026-12-05 06:07–06:29, LTX retakes v3 (`renders/ai/scenes/run_retakes.sh`): s07b (8.7 min), s23b (14.5 min), s40b (10.5 min), seed 11, all rc=0. **CLOSED 2026-12-05 06:29.**
- 2026-12-05 05:29–05:49, LTX retakes v2c (`renders/ai/scenes/run_retakes.sh`): s46b (8.7 min), s34b (10.5 min), seed 11, both rc=0. **CLOSED 2026-12-05 05:49.**
- 2026-12-05 02:15–05:26, LTX scene batch v2b (`renders/ai/scenes/run_all.sh`): 17 full-frame scenes, 3–5 s each, no end anchor, all rc=0, 8–17 min each (swap stayed 15–17 of 16–18 GB throughout, which is what slowed it). Premiere closed throughout. **CLOSED 2026-12-05 05:26.** (The 02:05 batch of 23 anchored scenes was stopped after the director's notes.)
- 2026-12-05 00:26–01:24, LTX-2.3 local: AI-2 (#47 ×3), AI-3 (#43 s42, s7; s123 stopped to free memory for the VO render), v2 #41 #3 #14 #34 (s7). **CLOSED 2026-12-05 01:24.** Was: LTX batch (`tools/ltx_batch_ai23.sh`): AI-2 (#47) and AI-3 (#43), 3 seeds each, about 45 min. Premiere closed, VoiceStudio model unloaded, 56 % memory free, swap 8.9 of 10.2 GB. Other sessions: please don't open Premiere or run VoiceStudio/LTX until this says CLOSED.
- 2026-12-04 22:31–22:37, LTX-2.3 local (`.vendor/ltx-2-mlx`, q4): Premiere closed, VoiceStudio open and idle, 50 % memory free. One extend: #28 Live Photo, seed 42, 6 min 1 s. Swap went 2.9 → 9.8 GB (the swap file grew to 11 GB). **CLOSED 2026-12-04.**
  - Result: 97 frames = the real 49 + 48 new. The join at frame 49 is seamless (frames 47–50 checked). In the new part the cat wakes, sits up, looks up and rests its paws on his arm; he sleeps on. It doesn't reach his cheek as prompted. The cat's pose changes from curled to sitting. Phone copy: `renders/ai/ltx/check/cat28_s42_phone.mp4` (plays twice; the second time tags the AI part).

## Friction log
<!-- Pilot reels: one line each time something is slow, fails, needs a guess, a manual step or a workaround. Format: `- [phase] what happened → workaround → CR filed? (CR id / no)` -->
- [Phase 1] Footage arrived as a Google Photos shared album, not a folder on the Mac; the album opened behind a join-invite dialog → surveyed the grid by DOM in Chrome, then "Download all" (one 239 MB zip) after the director's OK → no CR
- [Phase 1] HEAD requests on the album's thumbnail URLs return the thumbnail's size, not the original's, so the download ask could only quote an estimate → noted → no CR
- [Phase 0] Delivery is 16:9 for a wedding screen; the studio is 9:16 end to end → override in the brief → CR-20261204-shadi-embarrassment-photo-story-16x9-ltx
- [Phase 0] Photo-led roast fits no playbook → story-montage with overrides → same CR
- [Phase 1] Whisper `large-v3-turbo` with auto language heard the Hinglish stand-up (#29) as English and garbled it; it also invented "Sous-titrage Société Radio-Canada" on a music-only clip → rerun with `--language hi` before quoting → no CR (known Whisper behaviour)
- [AI] The director picked LTX-2.3 local over Higgsfield; LTX isn't adopted yet and only HQ has run it → copied HQ's capped runner into `tools/ltx_run.sh`, opened a generation window → same CR
- [AI] The Live Photo's MP4 is 2.46 s long but holds only 50 video frames (1.67 s) → cut 49 frames (LTX needs 8k+1) → no CR
- [AI] The LTX extend (49 + 48 frames, 768×1024) took 6 min 1 s, and swap grew from 2.9 to 9.8 GB with VoiceStudio open; `/usr/bin/time` reported a 5.1 GB peak RSS because `--low-ram` maps the weights, which understates the real footprint → log swap, not RSS, for the generation window → same CR
- [AI] This ffmpeg has no `drawtext`, so the review copy's "AI from here" tag was a PIL PNG overlay → known env quirk → no CR
- [Phase 2] Goldfish found 33 gaps in brief v1, mostly from the graphics-led, 16:9 build the studio's 9:16 tools don't cover (verify_render hard-codes 1080×1920, caption_lint's frame is 1080×1920, storyboard/preview_edl draw Instagram bands, sound_plan needs a studio EDL) → per-tool workaround table in brief v1b → same CR
- [VO] VoiceStudio `voices consent set` accepts only an audio file (a spoken consent), not a signed document, and `voices update` rejects `description` → the consent record lives in `raw/consent/` and `voice_rights` → CR candidate: say in the VoiceStudio fit notes how a document-based consent is recorded
- [VO] Cloning from a stage recording: the room tone is reduced by `audio clean` but not gone ("busy café"); the clone lines are about 3 dB noisier than a designed voice → a clean voice note remains the better source → no CR
- [VO] A clone from a stage recording speaks at the stage's pace (1.58× slower than the designed voice) and fails on lines ≤ 1.5 s and on line openings. Each fix needed a render-and-transcribe loop of about 5–10 min; the whole clone pass took about 45 min → CR candidate: `vo_render.py` should transcribe every take and fail any whose words fall short of the line, try the next seed, and warn on lines under 2 s
- [VO] OmniVoice (Hindi) silently dropped the rest of a line after a second "…": `vo_render.py` reported a clean render, and only a transcription caught it (15 words came out as 4) → commas and a split line; every line now checked by `transcribe_local.py --language hi` → CR candidate: `vo_render.py --transcribe` should compare the words against the line text and fail on a short render
- [Phase 1] The `--language hi` pass on the Hinglish stand-up was worse than the English pass; both garble the room sound. Candidate lines picked from the English stretches both passes agree on; the director picks by ear → no CR

- [AI] The 17-scene LTX batch (1280×704, 73–121 frames) took 3 h 11 min on the 24 GB M4 Pro, 8–17 min a scene, with swap at 15–17 GB throughout; the director asked twice why it was slow → logged the per-scene times; a cloud model (Kling) was offered and declined → same CR (budget LTX at ~10 min a 4 s scene on this Mac)
- [AI] Two prompt patterns broke identity: a rotating top-down camera melted a face after 0.6 s (s46), and a lift turned a person whose face the photo hid, so the model drew it (s34, as with v1's hug). Static camera and no body turn fixed both on one retake (seed 11) → CR candidate: motion-and-ai.md prompt rules for real people ("no camera rotation; no action that turns a hidden face to camera")
- [QA] `watch.py --shots` needs a shot list, and `build_reel.py`'s EDL has beats, not shot times → a 10-line converter in the session (`analysis/shots_v2.json`) → no CR (reel-local tool)
- [QA] `verify_render` flags a scene's natural settle as "frozen" when the native decode's dedupe drops near-identical last frames → judged by eye on the sheets → no CR
- [QA] Gate 2 passed v3, and the director then caught what a 2 fps sheet can't show: shots that start on a still frame, freeze before the cut, and step at 6 Hz (LTX's 4-frame cadence, 30 → 24 frame drops). I had even listed the holds as "designed" frozen spans → measured per shot at full rate and fixed in v4 → CR candidate: a motion-continuity row in the pregate (still head and tail per shot, cadence ratio, frozen → still cuts) for any reel with AI or retimed shots

<!-- The editor appends one section per round below: "## Round N — Proposal", "## Round N — Director notes", "## Round N — Changes made". Once this file passes about 4,000 words, move every round but the last two to log/rounds.md. -->

Rounds 1–7 (proposal, music shortlist, voiceover pivot, v1 cut, the slideshow FAIL, the LTX test scene, v2, v3 gate fixes, v4 motion fixes and the new last line) are in `log/rounds.md`.

## Round 8 — v5: a new story, "The People vs. V." (2026-12-05)
- **Director, after v4:** "can the story be better, are these the best videos we could have made?" My answer: no on both. The jokes leaned on film quotes, not on him; there was no bride; the rhythm never changed; six chapters was too many; and the local model caps the scenes. Then: "Write the storyboard properly, mood board and the storyboard … show both the stories, storyboards, and then come up with a final script and result."
- **Boards:** `tools/boards.py` → `renders/boards/boards_v5.html` (git-ignored, sent): a mood board and storyboard for each story, and the final script.
  - **A, "The People vs. V.":** a courtroom roast; every photo is an exhibit.
  - **B:** the v4 biopic tightened to 4 chapters, with a sleep callback.
  - **Final = A plus B's callback.** Every photo gets a job as evidence; the charges escalate; the friends turn out to be his witnesses; the verdict sets up his line. It also uses the director's own round-2 music picks.
- **New AI scenes (LTX local, 10:47–11:07):** s10 (#10, asleep with his glasses on, opens his eyes "thinking", nods off onto his friend) and s13 (#13, the loud shirt: flips the collar, hand on hip). Both checked at full size: faces match the photos, nothing hidden is invented. s13 is framed from the top of the scene.
- **Voice:** 19 new lines (`audio/vo/v3/`, script `audio/vo/script_v3.md`, both git-ignored). Seven re-taken (seeds 23/11). Three short lines garbled on every seed, so they were lengthened: the comedy line, the sentence and the callback. All transcript-checked with the large model. Finished by `tools/vo_finish.py`. Line 08 ("favourite") and line 20 (the director's) are reused from v2.
- **`tools/build_reel.py` v5** (v4 kept as `tools/build_reel_v4.py`):
  - new plan;
  - Investigations (from 0 s) and the Canon (from 8.6 s);
  - exhibit tags (top bar) and charges (bottom bar) in American Typewriter 30 px;
  - a red GUILTY stamp timed to the word;
  - the fashion montage snapped to the music's beat, two beats a look;
  - the title "THE PEOPLE vs. [GROOM] / Case No. 2015–2026 / (the boys have evidence)"; the end card "Case closed."; music credits updated.
- **QA v5:**
  - first build: the stand-up shot held its last frame for 0.9 s (the clip ran out before the line) and s05 ran at 0.65 → clip lengthened, s05 from 0.25 s (0.74), tags 26 → 30 px, rebuilt;
  - final: still head / tail 0 frames on every scene; no frozen → still cut; cadence ≤ 1.18 except the near-still callback (1.41, motion 1.3, not visible);
  - `verify`: only the expected FAILs; frozen = the designed cards; −14.3 LUFS, −1.5 dBTP; 103.0 s.
- **Review gate (Sonnet, editor Opus): PASS WITH FIXES → fixes → re-review PASS.**
  - **Fixed:**
    - s28 (the cat): the man turned over, an arm came in from the side, his face changed, the vest opened. Re-rendered as s28b (seed 11, 11:57–12:10): he sleeps throughout, only the cat moves. Played at real speed with the cadence evened.
    - s42 ("life imprisonment"): in-betweens smeared the fast head-drop. Now real speed, keeping the scene's own collapsed end (0.3 s near-still: him lying on the desk).
    - The callback: his face was cropped and the friend dominated. Now from 1.83 s, top-framed, real speed (he opens his eyes, then nods off onto his friend), re-tagged Exhibit B.
    - Tags 30 → 40 px, brighter, faster fades.
    - The audience shot now shows the clipboards (15.0–18.4 s); the video has no audience faces.
    - Title and end card centred; credits larger and 5.0 s.
  - **Kept (taste):** the chocolate order (he performs the ad, then "ate it myself" over the blooper). The reviewer accepts it as advisory.
  - **Minor, open:** s46b's brief holds at 0.74; s40b's busy projection colour (it is the photo); the cat shot shows bare shoulders in a sleeveless vest, as in the photo.
- **Delivered:** `renders/exports/shadi_v5.mp4` (1:43.5, −14.3 LUFS, −1.5 dBTP); phone copy `renders/previews/shadi_v5_phone.mp4` (57.4 MB).
- **Director, 2026-12-05: "Approve v5".** Story, cut, voice, music and timing are locked. Next: the Premiere finish. Ungraded plates and a type layer from `tools/build_reel.py --finish`; per-shot Lumetri primary, measured; F125/2393 on V3 at 40 %; export checked against v5.

## Round 9 — the Premiere finish of v5 (2026-12-05)
- **Plates:** `tools/build_reel.py --finish` → `renders/build/shadi_v5_finish/`.
  - 30 ungraded ProRes 422 HQ plates: no LUT, no vignette, no baked primary, no type.
  - One ProRes 4444 alpha type layer (bars, stamp, title, end card, credits).
  - `FINISH.json`; 2,484 frames, the same as v5.
- **Premiere 26.5.3:** the director's new project was saved inside another reel's folder (named after the groom, in `projects/men-sit-alone/premiere/`). Saved As `premiere/shadi_people_vs_v.prproj`; his file was left as it was. Sequence `Reel_shadi_v5_finish` (1920×1080, 24 fps):
  - **V1:** the plates, placed frame-accurately (read back: 0 mismatches);
  - **V3:** the director's adjustment layer;
  - **V5:** the type layer;
  - **A1:** the v5 mix.
- **Primary:** `tools/finish_primary.py` turns the offline correction into Temperature/Tint/Exposure per shot via the studio's measured Lumetri model. One QE Lumetri per picture shot (25). Test still on s46b: within 2.4/255 of the offline correction.
- **Look (V3):** `applyLumetriPreset("Fuji F125 Kodak 2393 (by Adobe)")`, Intensity 40, Exposure −0.03, Temperature +3.
  - The vignette was matched to v5's ffmpeg vignette in four still loops: Amount −2.3, Midpoint 26, Feather 72; mean diff 23 → 8.9/255.
  - v5's vignette is strong: corners at about half the centre. The brief said "light"; the approved look was matched.
- **Export:** `exportAsMediaDirect` with the ProRes 422 preset in 15 s → `renders/exports/shadi_v5_premiere_master.mov`, audio present (peak −1.5 dB). Then:
  - `encode_master.py` → `renders/exports/shadi_v5_final.mp4` (H.264 High, 89.5 MB);
  - phone copy `renders/previews/shadi_v5_final_phone.mp4` (57.4 MB).
- **QA:**
  - `verify`: only the expected FAILs (resolution; black = the designed open, dips, defence black, end card);
  - −14.3 LUFS, −1.5 dBTP, 103.5 s;
  - against v5, whole film: mean diff 6.0/255, brightness +0.7; worst shot 10.4 (vignette shape);
  - the type layer is intact.
- **Delivered:** `shadi_v5_final.mp4` (the screen file) and the master. Pilot retro: `studio/retros/shadi-embarrassment.md`. CRs: `CR-20261205-shadi-embarrassment-motion-continuity`, `CR-20261205-shadi-embarrassment-ltx-real-people`.

## Round 10 — v6: the last line linked to the court (2026-12-05)
- **Director:** the last line and the story before it "are not linking … like आप कुछ भी सजा सुनाओ but अब तो मुझे मेरी वाली मिल गई, बाकी सारे दोस्त [swear word]". Line 20 now addresses the court: "whatever sentence you give, I've got mine; the rest of my friends …" (text in the git-ignored `audio/vo/v3/fix20_s23/vo_lines.json`; uncensored, his choice).
- **Voice:** three seeds. Seed 23 is the only take with every word of his line. I had added "My Lord" in front; no take kept it, and his own words didn't have it.
  - Finished by `tools/vo_finish.py`.
  - The mid-phrase pause after "the rest" cut from 0.6 to 0.2 s; the beat before the punch word kept.
  - 5.5 s (was 4.1). The v5 take is in `audio/vo/v3/finished/_v5/`.
- **Build:**
  - score B now dies at 3.05 s into the line, just before he turns on his friends, and returns under the end card;
  - s40b runs at 0.67 (near-still after his turn);
  - offline `renders/exports/shadi_v6.mp4` (104.9 s), rebuilt from v5's shots for the last four.
- **Premiere:** `Reel_shadi_v6_finish` is a clone of v5's sequence, which is kept as the rollback.
  - New plates for close, end card and credits (`renders/build/shadi_v6_finish/`, `--finish --only`, which now keeps the rows it skips).
  - The close plate has the same Lumetri as v5's (2.0 / 0.7 / −0.002); new type layer and mix; the adjustment layer extended to 2,517 frames.
  - Read-back: 0 mismatches.
- **Export:** master `renders/exports/shadi_v6_premiere_master.mov` (2,517 frames, audio −1.5 dB peak) → `renders/exports/shadi_v6_final.mp4` (90.2 MB), phone copy `renders/previews/shadi_v6_final_phone.mp4`.
  - `verify`: only the expected FAILs; −14.4 LUFS, −1.5 dBTP; 104.9 s.
  - Motion: still head and tail 0 on the changed shots; the dissolve into the close is intact.
  - The grin to camera lands on the punch word.
- **Director: "Approve v6"** (2026-12-05). Final. `Reel_shadi_v6_finish` locked; project saved.

## Instagram package
<!-- Filled in after final approval. -->

