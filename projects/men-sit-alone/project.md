# Project Log

| Field | Value |
|---|---|
| Reel name | men-sit-alone |
| Status | done: posted 2026-11-29 (https://www.instagram.com/satyajitmall/reel/DgVKx1WTT-b/); bench blur note 2026-11-30 left as posted (director: "let it go"), CR to HQ |
| Reel type | music-montage |
| Playbook | cinematic-montage (proposed; pace set in Round 2) |
| Arch version | 0.12.1 (adopted 2026-11-25; its night camera-true rule doesn't apply: the director picked the reference look) |
| Pilot | yes |
| Current round | 5 |
| Premiere project | premiere/men-sit-alone.prproj |
| Latest sequence | Reel_men-sit-alone_v5c (id f0de080d-aaa1-42b8-9e4d-28d2bdc9af8f; v5b kept as reviewed) |
| Latest export | renders/exports/men-sit-alone_v5c_master_4k.mov → `_IG_sharp.mp4` (to post), `_IG.mp4`, `_IG_4K.mp4`, `_mix.mp4`, `_4K_mix.mp4`; phone `renders/previews/men-sit-alone_v5c_phone.mp4` |

## Now
<!-- Rewritten at the end of every round, in at most 30 lines. A new session reads this block and the latest round only (skill Phase 0). -->
- **Status: done and posted** (2026-11-29): https://www.instagram.com/satyajitmall/reel/DgVKx1WTT-b/ from `renders/exports/men-sit-alone_v5c_IG_sharp.mp4`, cover A, caption `deliver/caption.txt`, AI label on.
- **Post-publication note (2026-11-30):** the director found the bench shot's depth blur unnatural (6.22–8.89 s: the tree behind him stayed sharp while the lawn at its distance was blurred). He chose to **leave the posted reel** ("let it go") and send the lesson to HQ: `studio/change-requests/CR-20261130-men-sit-alone-review-gate-benchmark.md` (review-gate benchmark, depth-consistency probe, remove objects that fight the depth when regenerating). The planned v5d re-shoot was not run; no credits spent.
- **Premiere:** `premiere/men-sit-alone.prproj`, sequence `Reel_men-sit-alone_v5c` (id f0de080d-aaa1-42b8-9e4d-28d2bdc9af8f), 2160×3840 25p; v5b and v5 kept.
- **Open:** the director's ear check of the audio sync on the live reel; served re-check and Insights after 48–72 h (`instagram-served-check.md`).
- **Deliverables** (`renders/exports/`): masters `_master_4k.mov`, `_master_1080.mov`, `_master_1080_igsharp.mov`; `_IG.mp4`, `_IG_sharp.mp4` (posted), `_IG_4K.mp4`; archive `_mix.mp4`, `_4K_mix.mp4`; phone `renders/previews/men-sit-alone_v5c_phone.mp4`.
- **CRs from this reel:** 11 open for HQ. **Credits:** 373 Higgsfield credits (ledger). Nothing committed to git.

## Friction log
<!-- Pilot reels: one line each time something is slow, fails, needs a guess, a manual step or a workaround. Format: `- [phase] what happened → workaround → CR filed? (CR id / no)` -->

- [Phase 7b] p4 review: "clean windows" from the whole-frame motion review still drifted 60–130 px at the 9:16 crop → reel tool `tools/stab_keys.py` (per-frame Position keys) → CR-20261124-men-sit-alone-lockoff-keys
- [Phase 7b] pregate withholds the watch sheets and strips when its only FAILs are fade/dissolve artefacts → built them by hand with watch.py → CR-20261124-men-sit-alone-lockoff-keys (item 3)
- [Phase 7b] the hero long exposure (plain tmix) buried the man under the crowd → stacked composite: median plate over him, mean elsewhere (`tools/longexp_v5.py`) → CR: no

- [Phase 1] Ingest reports every clip as rotation −90; 28 of 32 are landscape lying on their side. Rotation checked by eye on mid frames both ways → `analysis/orientation.json`. CR: no (the kolkata CR covers it)
- [Phase 1] `drawtext` is missing from ffmpeg, so frame tiles have no timecodes. Tiled without labels; times from tile order. CR: no (known env quirk)
- [Phase 1] The reference's audio is 8.8 s against a 60 s target. Found on Instagram's audio page in Phase 1, so no rework later. CR: no
- [Phase 2] Instagram's web player gives only a 30 s preview of a library song, and the full song isn't reachable. Downloaded the preview as the guide with the director's OK (they chose a 30 s reel to match). CR: no
- [Phase 2] `gemini_audio_and_beat_analyzer.py` rejects .m4a ("Format not recognised"). Converted to WAV first. CR: no (small)
- [Phase 2] Whisper caught only the first two sung lines (2.0–10.1 s). Later line breaks estimated from loudness dips. CR: no
- [Phase 2] `pregate.py` frame_scan "frozen" and camera_fidelity FAIL on the 16:9 film frame (bars + Premiere rotation). Reel-local `tools/window_check.py` used instead → CR-20261123-men-sit-alone-letterbox-checks
- [Phase 7b] p5d/p5e: the pregate again withheld the watch sheets and strips (its only FAILs were the accepted bench "frozen" and the look's camera_fidelity) → built by hand with watch.py → CR-20261124-men-sit-alone-lockoff-keys (item 3)
- [Phase 7b] the quality probe's noise FAIL on the real hands appeared only after a shadow lift (0.43 → 0.57): lifting a Topaz clip exposes its temporal boil → temporal denoise (hqdn3d) before the grade → CR: no
- [Phase 7b] zsh doesn't word-split `set -- $var` in strip loops (third time) → run those loops in `bash -c` → CR: no (env quirk)
- [Phase 7b] p5g: a one-off dark 3 px line across the whole reel, made by one grade run and not reproducible; the pregate passed it, the reviewer caught it → `tools/linecheck.py` after every grade → CR-20261125-men-sit-alone-row-line-check
- [Phase 7b] ffmpeg here rejects `-vsync 0` (a select-to-raw pipe returns nothing, silently) → use `-fps_mode passthrough` → CR: no (env quirk)
- [Phase 2] p5n stock search: `.env` PEXELS_API_KEY is empty (API 401) → searched Pexels pages in Chrome (`__NEXT_DATA__`), sizes by header requests → CR-20261126-men-sit-alone-depth-lens-even-grade (addendum)
- [Phase 4] person mattes cost a Higgsfield credit each → macOS Vision person segmentation, on-device (`tools/person_matte.swift`) → CR-20261126-men-sit-alone-depth-lens-even-grade (addendum)
- [Phase 7b] Topaz on real footage read as "AI" to the director; a 4K → 60 % downscale of the camera file was crisper and real, but fine pinstripes moiréd → shirt-only anti-alias → CR: no
- [Phase 4] Per-subject relights (matte + skin-keyed face lift) read as patches to the director → even grade per shot + an even Shadows lift → CR-20261126-men-sit-alone-depth-lens-even-grade
- [Phase 4] No studio tool knows scene depth; row-based blur read "not natural" → `tools/depth_lens.py` (Depth Anything V2 Small, local ONNX) → CR-20261126-men-sit-alone-depth-lens-even-grade
- [Phase 7b] Kling with start = end frame froze the subject (motion 0.1); start-only with a subtle-life prompt worked → CR-20261126 (item 3)
- [Phase 7b] The pregate read FAIL on deliberate look/hold flags until run with `--look --allow` and designed `freeze` spans → use them from the start → CR: no
- [Phase 4] An options sheet of 7 shots hid the effect on the 8th (the silhouette went grey under a balance the director chose) → put every shot on option sheets, or check the unseen shots before rendering → CR: no
- [Phase 4] A shot-matching balance must only pull toward the target from one side (cool/desaturate); warming real footage pushed skin past the camera → clamp k ≥ 0, sat ≤ 1 → CR-20261126-men-sit-alone-depth-lens-even-grade (append)
- [Phase 2] The C068 lawn opener pans (motion 7.0). Swapped to the steady C077 path (diff 0.64). CR: no

- [Phase 2] Higgsfield `generate_video` with `get_cost: true` fails every time with "Structured content does not match the tool's output schema: data must NOT have additional properties". A real submission works. Priced from the ledger instead (Kling 3.0 pro 5 s = 8.75 credits) and checked the balance before and after. CR: added to CR-20261122 (tooling)
- [Phase 2] quality_probe's `--window` takes full-resolution pixels. Measured inside the 16:9 window, noise reads 0.49 (C087 0.71); on the whole frame, the bars dilute it to 0.047. The reference targets were measured on whole frames, bars included, so the two can't be compared. Added to CR-20261123-men-sit-alone-letterbox-checks
- [Phase 2] transition_fx's first encode lacked BT.709 primaries and transfer tags (verify_render FAIL). Fixed with `-x264-params colorprim/transfer/colormatrix`. CR: no

- [Phase 3] The Premiere project already open was Diwali's. Created this reel's own project by script (`app.newProject`), checked `app.project.path` before every write, and never touched or saved Diwali. CR: no
- [Phase 3] The Higgsfield CDN download of the Topaz files stalled at 2.9 MB. Restarted with `curl -C - --max-time 100` and retries. CR: no
- [Phase 7] The Cinematic bake nearly doubles noise (C083 0.41 → 0.78, C087 0.49 → 0.79) → CR-20261123-men-sit-alone-cine-bake-noise

<!-- The editor appends one section per round below: "## Round N — Proposal", "## Round N — Director notes", "## Round N — Changes made". Once this file passes about 4,000 words, move every round but the last two to log/rounds.md. -->

_Rounds 0–3 (setup, interview, v1–v3) are in `log/rounds.md`._

- [Phase 7] Hero 'floating' (p5p): a long-exposure protection matte drew the still man over walkers who were nearer the camera (impossible depth order), and the depth blur softened the seat he sits on → walkers in front cross him (`--boost`), a depth-of-field zone (`depth_lens.py --zone`), contact shadows → CR: addendum to CR-20261126-men-sit-alone-depth-lens-even-grade

- [Phase 4] No numeric model of Lumetri sliders → calibrated on a chart in a scratch sequence (49 renders) → CR-20261129-men-sit-alone-lumetri-calibration
- [Phase 4] Custom look cubes can't be loaded by script; the Look dropdown/Open panel don't work in background control → full-screen control at the director's request ("take control"), Ctrl+→ to reach Premiere's Space → same CR
- [Phase 7] Premiere's A3 had no end fade (p5x had 0.5 s) → Level keys by script, re-export → CR: no
- [Phase 7] ffprobe 8 stream_group line broke `tools/scopes.py` probe → reel fix (first line) → same CR (item 4)
- [Phase 7b] v5c: render_diff said "no picture change, no review needed" for a face-only grade change (whole-frame mean threshold) → compared the masters pixel by pixel and named the region for the reviewer → CR-20261129-men-sit-alone-render-diff-local-and-ig-sharpen
- [Phase 8] The 4K test upload looked soft on IG, but it wasn't posted publicly, so the served check couldn't run → simulated the basic tiers locally (`tools/ig_sim.py`), sharpened 1080 upload offered → same CR
- [Phase 4] Hero face: Tint alone moved the angle but painted a pink cheek patch inside an olive head → judged by eye on trial crops, settled on warmth plus tint (T 22, N 40) → CR: no
- [After posting] The bench's post depth blur (depth_lens.py, Depth Anything) kept the thin tree behind him sharp (top leaves 0.75 of their detail) while the lawn at its base went to 0.13; the reviewer saw the shot in p5o and passed it, the director caught it in the posted reel → left as posted (director) → CR-20261130-men-sit-alone-review-gate-benchmark

## Instagram package
**Draft v5c (2026-11-29), for Checkpoint 3.** Caption file: `deliver/caption.txt`. Cover: `deliver/cover_v5c_2.4s.jpg`.
- **Hooks (first line, < 125 characters):**
  1. "Every man I know has a spot where he goes to sit alone for a while, and nobody asks him why." (recommended; in the caption)
  2. "Men and their obsession with sitting alone. Nobody ever asks what they're thinking about."
  3. "He isn't waiting for anyone. He just needs a few minutes where nobody needs him."
- **Caption:** as in `deliver/caption.txt`:
  - the subject named in search words: men sitting alone, Kolkata, Bengaluru, Durga Puja;
  - one call to action: "Send this to the man in your life who goes quiet for a bit and comes back fine.";
  - credits: audio, the Pexels chai clip (filmsbyvinay), and the AI line, which names every generated shot.
- **Hashtags (5, on the subject):** #solitude #kolkata #bengaluru #indianstreets #streetcinematography.
- **AI info label: ON.** The reel contains AI-generated shots with people: bench, eye insert, silhouette, night portrait, old man, his eyes.
- **Originality note:** 6 of 13 shots are the director's own footage, 6 AI, 1 stock. Say it plainly; don't hide it.
- **Alt text:** "A cinematic montage of men sitting alone in Kolkata and Bengaluru: a hand lifting a glass of chai, an old bookseller in the window of his blue book stall, a man at a bus stop, a man on a bench, a man looking at his phone, a close-up of an eye lit by a screen, a priest alone before the Durga idol, a vendor, a silhouette on a river jetty at sunset, a man sitting still while a crowd blurs past, and an old man looking up."
- **Location:** Kolkata, India. The hook (the bookseller) and the Puja night are Kolkata; Bengaluru is named in the caption.
- **Cover: A, chosen by the director (2026-11-29):** "alone" behind the Howrah silhouette (frame 19.8 s, Vision person matte, Baskerville Italic, small caps above). File: `deliver/cover_A_alone.jpg` (1080×1920; title inside the 3:4 grid crop). Options B–D and the sheet are in `renders/cover/` (`tools/cover_v5c.py`).
- **Audio:** add "Jiya Lage Na" in Instagram with "Use audio" from 0:00 on the silent `_IG` file.
- **No** collab invite, **no** Story share (director profile).

## Round 5 — v5b: director's notes on the 4K test file (2026-11-29)
- **Notes:**
  - start the close-up after its lift;
  - masked Lumetri face lifts;
  - test the 4K file on IG first;
  - no upscaling (Topaz);
  - "0.09–0.11": the phone is too red, the flickering on screen;
  - add a close-up of eyes with screens flashing ("only the eyes … Indian, a little from far"; the character, clarity, processing and colour must fit the reel);
  - "not natural colour" on the man with the screen: a warm sunset look adjusted per shot, then his second reference post "these effects and colours wherever they match";
  - different frames should look similar (AI higher contrast; blue frames make the character dull and dark).
- **Built (sequence `Reel_men-sit-alone_v5b`, EDL `analysis/edl_v5b.json` = edl_v5.json, map `analysis/map_v5b.json`):**
  - close-up from 3.35 s (`11_face_b_lens.mp4`, the last 10 frames held under the fade);
  - eye insert 04b_AI_eye 10.44–11.89 (GPT Image still matched to his real skin, softness and noise, then Kling; credits below);
  - masked Lumetri (Premiere 26 Ellipse Mask Tool, by hand): faces of C087, the hero and the bookseller; C087's phone at saturation 35;
  - reference look:
    - per-shot V1 re-solved to `renders/previews/v5b_target.mov` (`tools/ref2_match.py`, `tools/render_ref2_target.py`);
    - V3 cube `msa_look_ref2b_{safe,tone}` (with a skin saturation knee after the first pass doubled skin chroma);
    - V3 Tint +6;
  - chai on a denoised plate (pregate grain 0.52 → 0.32).
- **Measured (scopes, v5 → v5b):**
  - spread: p50 0.40 → 0.25, p98 0.57 → 0.28, sat 0.25 → 0.14;
  - worst cut 7.5 → 3.5;
  - faces: C087 0.14 → about 0.21, hero 0.11 → 0.175, bookseller 0.08 → 0.145;
  - skin r/g 1.28–1.55.
- **Pregate:** `analysis/pregate_v5b/` round 1 FAIL (chai grain), round 2 PASS. Review: `analysis/review_v5b.md` (running).
- **Credits this round:** 25.25 (GPT Image 4 × 2; Kling 2 × 8.75, one of them the rejected face version). Reel total about 373.
- **Sent earlier:** `renders/exports/men-sit-alone_v5_IG_4K.mp4` for the director's upload test (v5, reviewed).
- **Review `analysis/review_v5b.md`:**
  - first pass FAIL (1 major, 6 minors); seven fixes (chai plate, eye blink speed, eye boil, title fade, …), pregate r3 PASS;
  - re-check 1 FAIL: the eye soft and ghosted after the blink (motion-compensated mean);
  - fix `04b_AI_eye_final2.mov`: centre-weighted 5-frame mean only on the still frames 24–27 and 33–35, the slide 28–32 untouched; pregate r4 PASS (eye grain 0.42 WARN);
  - **re-check 2 PASS**: sharpness after the blink 0.83 of the opening (was 0.57), single lashes at 100 %, no pop at the joins, nothing else changed (ΔL, audio md5).
- **Sent to the director (2026-11-29):** `renders/previews/men-sit-alone_v5b_phone.mp4`; 4K IG at `renders/exports/men-sit-alone_v5b_IG_4K.mp4` (143 MB, desktop upload). Open minor for him: the hero's face colour.

## Round 5 — v5c: the director approves v5b; hero face colour; Instagram softness (2026-11-29)
- **Director:** "Approve v5b". Asked "What would make it more cinematic?": **"Hero's face colour"**. The 4K test on Instagram: **"Looked soft"**.
- **Hero face:**
  - v5c = a duplicate of v5b;
  - trial grid on the masked Lumetri (Temperature / Tint: 10/4 base, 10/14, 10/24, 4/18, 16/18, 4/28, 4/45, 4/60, 0/75, 16/35, 22/40, 12/45), with 4K stills from Premiere measured by the reviewer's skin metric;
  - Tint alone moved about 0.33° per unit through the look cube; 4/60 reached 134° but read as a pink cheek patch in an olive head;
  - **chosen 22/40:** 141°, warm brown (`analysis/research/v5c_hero_trials.jpg`, `v5c_hero_face.jpg`, sent to the director).
- **Instagram softness:**
  - the test post isn't public (newest reel on @satyajitmall is from Nov 13, 33.9 s), so `instagram-served-check.md` couldn't run;
  - `tools/ig_sim.py` result: the 4K upload gives no gain over 1080, and a light unsharp recovers the 720p tier's loss;
  - `_IG_sharp.mp4` (unsharp 5:5:0.35, luma) made as the posting file.
- **Export:** the master in 22 s; `tools/encode_v5c.sh`; verify: IG files silent and IG_4K 4K by design, phone PASS (7.2 Mb/s).
- **Pregate `analysis/pregate_v5c/`:** PASS. But render_diff said "no picture change" (whole-frame threshold): masters compared by hand, changed pixels only in the hero's head box → CR-20261129-men-sit-alone-render-diff-local-and-ig-sharpen.
- **Review `analysis/review_v5c.md`: PASS**, no defects:
  - hero cheek 141.3°, flat per frame (std 2.4°), no patch or halo;
  - nothing else changed (ΔL 0.0000, audio md5 identical);
  - IG_sharp: edge overshoot ≤ +6/255, dark noise ×1.02–1.11, no visible grain, "0.35 is safe to post".
- **Instagram package** drafted (section above; `deliver/caption.txt`, `deliver/cover_v5c_2.4s.jpg`).
- **Checkpoint 2:** the director answered "Hero's face colour" (fixed in v5c) and "the 4K looked soft" (sharpened IG file).
- **Cover:** asked for "a creative cover"; four designed options (`renders/cover/cover_options.jpg`); **A chosen** ("alone" behind the Howrah silhouette).
- **Checkpoint 3:** "Approve package" (2026-11-29).
- **Retro:** `retro.md` → `studio/retros/men-sit-alone.md`. New CR-20261129-men-sit-alone-ai-insert-fit; addendum to the Lumetri calibration CR (masked face: warmth plus tint, never tint alone). Status `done`.

## Posting setup (2026-11-29, iPhone Mirroring; stopped before Share)
- **Video:** `deliver/post_v5c/men-sit-alone_IG.mp4` (= `_v5c_IG_sharp.mp4`), AirDropped by the director. The director widened Instagram's limited photo access to the two files.
- **Audio:** "Jiya Lage Na" (Sona Mohapatra, Ravindra Upadhyay; Talaash), Instagram's default section, no lyrics sticker. The director checks by ear in Preview that it lines up (voice in about 3.5 s, first cut on the downbeat at 3.92).
- **Cover:** `men-sit-alone_cover.jpg` (A) from the camera roll; the Profile grid crop was checked.
- **Caption:** `deliver/caption.txt`, typed key by key, every line checked on screen (handles, brackets, colons and hashtags arrived as typed).
- **Location:** Kolkata, West Bengal, India. The first pick, "Kolkata, India", showed "5km" (a pin near Bengaluru), so it was replaced.
- **Settings:** AI label ON; Audience Everyone; Trial off; Upload at highest quality ON (it already was). "Also share on" lists the director's Facebook profile, and the account settings are untouched; both are his choice.
- **Friction:**
  - background clicks don't reach Instagram through Mirroring, so full-screen control was needed;
  - typing in Spotlight via background `type` gave "aaaa", while per-key presses worked;
  - drag-scrolling did nothing; the scroll wheel at amount 30–50 per step scrolled;
  - another app's window sat over Mirroring until `open_application` brought it forward;
  - touching the phone ended the session ("iPhone in Use"), and Connect resumed it with the post intact;
  - Instagram has no alt-text field for reels in this version.

## Posted and served check (2026-11-29)
- **Live:** https://www.instagram.com/satyajitmall/reel/DgVKx1WTT-b/ (30.09 s). The director tapped Share.
- **Encode tier** (`instagram-served-check.md` §1, Chrome): `dash_baseline_1_v1`, H.264 baseline **720×1280 at 1.11 Mb/s**, the lowest tier, as on Kolkata. VP9-basic 720p and 360p rungs exist but had barely loaded in the browser.
- **Detail at 720p** (§2, t = 3/8/13/18/23 s; lumas within about 1.5):

  | Against | Detail kept |
  |---|---|
  | the unsharpened master | **0.96–1.09** (mean ≈ 1.01): Instagram's softening is fully paid back |
  | the posted `_IG_sharp` | 0.85–0.96 |
  | simulated, plain 1080 upload | 0.86–0.96 |

  8×8 block 1.01–1.15. The worst is 1.147 at 18 s (the jetty silhouette's glare on the water), at the edge of visible.
- **Audio:** the director checks by ear on the phone. Pending.
- **Next:** re-check in 48–72 h, when the reel may move to VP9 or the advanced ladder. Read Insights then.

## Post-publication note: the bench blur (2026-11-30)
- **Director:** "look at this frame, the blur and background work looks not natural at all" (screenshot of 6.22–8.89 s in Instagram's editor).
- **Cause, measured** (`analysis/research/bench_depth_consistency.jpg`, kept sharpness per 24 px block, blurred over unblurred):
  - the man, bench and path 1.00;
  - **the young tree's top leaves 0.75**, its trunk 0.34;
  - **the lawn at the tree's base 0.13**, the far lawn 0.13.

  The depth map put the thin tree far nearer than the ground it stands on, so it looks cut out.
- **Options given:** Kling with no added blur; a re-shoot with in-camera depth (GPT Image 2.6 "50 mm f/2.8" from the real C073 frame, then Kling; 2 + 8.75 credits); or leave it. The director picked the re-shoot and added "we can remove objects … the tree could have been removed". The plan is `renders/gen/v5d/bench_still_prompt.txt` and `analysis/research/bench_v5d_plan.jpg`.
- **Decision:** "Let it go, the reel is already published, but these things have to be kept in mind. The review gate benchmarking has to be better. Send it to master." No v5d, no repost, no credits spent.
- **Filed:** `studio/change-requests/CR-20261130-men-sit-alone-review-gate-benchmark.md`:
  - a blind benchmark of the reviewer on the director's past catches;
  - a depth-consistency probe in the pregate;
  - a "same distance, same softness" reviewer check;
  - depth from the lens rather than a depth map;
  - remove objects that fight the depth when regenerating.

  Sent to the HQ session.

> **HQ, 2026-12-04** (the director: "Scrub, then push"): reference creators' handles, post links, and reel and song titles were taken out of this folder's tracked files, because the repo is public.
