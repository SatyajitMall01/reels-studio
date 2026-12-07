# HQ Backlog

Architecture work not yet done. HQ triages it at the start of each `/studio-hq` session. Change requests from reels are linked here when deferred.

## Next: kolkata batches (triaged 2026-11-08) and Batch C
v0.9.1 shipped the rules, notes and small fixes from the kolkata retro and its 12 CRs. v0.9.2 (Cinematic depth bake) and v0.10.0 (AI shots and the bad-footage ladder, `studio/plans/ai-shots-plan.md`) came in between, and v0.11.0 (real sound effects: Openverse, earshot, `sfx_sync.py`) took the next number on the director's request of 2026-11-12, and v0.12.0 (restraint by default and the quality probe, from the director's quality complaint of 2026-11-15) took the next one, so the process batch is now **v0.13** and the tools batch **v0.14**. Still open from v0.10.0: the Veo vs Omni comparison run (about $0.40, director's OK). The rest, in order, each with the director's go-ahead in an HQ session:
- **v0.13, process (kolkata's biggest losses: story ~5 h, song ~3 h, title and cover ~2 h):**
  - a line table for **every** reel type, by lyric meaning for songs, and a **story check** in `review-gate.md` / `reel-reviewer` (CR montage-line-table 1–2);
  - the `lyric-shots` skill the director asked for (CR lyric-shot-skill), tested on the kolkata song first;
  - a song-research step after the story spine, a "⏸ song audition" checkpoint, `song-research.md` and `scripts/song_fit.py` (CR song-research 1–3);
  - title words and a type sheet in Round 2, `scripts/make_title.py`, an `assets/fonts/` README, and a Phase 8 cover step (CR cover-title-type 1, 2, 4).
- **v0.14, tools (with Batch C below):**
  - `scripts/depth_clarity.py`, from `projects/_hqtest/tools/depth_clarity.py` (HQ C047, 2026-11-11). It uses `cine_bake --disparity-out` for denoise plus sharpening and local contrast on the focus plane only. With an AI fill it also matches the fill's bokeh and near-plane detail to the camera's, measured. It should run from the EDL next to `cine_bake.py`;
  - `scripts/gap_fill.py`, from `projects/_hqtest/tools/gap_fill_splice.py` (HQ C047 test, 2026-11-11). It puts an AI gap fill into a camera clip: bake-aware, upright, matched to the camera's colour, saturation and measured sharpness, with seam dissolves, and it reports the seam frame steps against the camera's. Also landscape and window support in `conform_clip.py`, which today crops to 1080×1920 only;
  - `scripts/preview_fx.py` (stabilise, motion-compensated slow-mo, ramps, whips, Screen overlays) and a shake ranking of planned windows (CR preview-fx);
  - `scripts/stock_search.py` (Pexels video and photos; the director adds the free key to `.env`) and a repeated-frame intake check with `conform_clip.py --dedup` (CR stock-intake);
  - an upright orientation sheet, an EDL `window` key in the preview and storyboard, and `camera_fidelity.py` decoding upright and measuring inside the window (CR landscape 1, 5, 6, 8);
  - `scripts/premiere_swap.py` on the ExtendScript library, and `frame_scan.py` ignoring V5 overlay regions (CR late-round-edits);
  - `shake_report.py --background`, played/unplayed beats in the beat grid, mist and film-stack previews in `look_preview.py`.
- **C, tools that save hours** (v0.8 plan, approved in outline 2026-11-01): a shared ExtendScript library (`scripts/es/studio.jsx`, including the read-back that writes `map_v<N>.json`, set Lumetri by occurrence and by `Look` ≠ 0, the in-point read-back, and transitions that warn when they come back short); a one-reel-at-a-time Premiere lock; a full-resolution pre-screen of candidate windows (zoom steps, jerks, flicker, orientation, faces/phones in the IG bands; also the pregate items CR puja-night-2-review-gate still lists); `<shoot>:<clip>` identity across the analysers, the `link_footage.sh` reference skip and a `link_footage.sh --copy --only <clips>` mode (CR pujo pool-survey); HTML word cards for Bangla/Devanagari. (The `shake_report` fps parse is done in v0.9.1.)
- **Open decisions for the director:**
  - a shared footage catalogue, `studio/footage/<shoot>.md`, that reel sessions append to (an ARCHITECTURE change; CR footage-catalogue 1–2);
  - Bengali shaping: **done in v0.23.0** for `graphic_blocks.py` and `split_stack.py` (`brew install fribidi`, the director's OK 2026-12-03; Pillow then shapes Bengali and Devanagari). Open: no native reader has checked the conjuncts; a shaped line takes no letter-spacing and is centred on the Latin cap height; `render_type_cards.py` and `text_behind.py` keep the plain Latin layout;
  - ~~delete or set aside the untracked `scripts/gemini_ig_studio_cli.py`~~ **set aside 2026-11-14** (v0.11.1, public repo): it, `gemini_setup_premiere_mcp.sh` and `GEMINI_IG_STUDIO_INTEGRATION.md` stay on the director's Mac, git-ignored, never pushed. The CLI can publish to Instagram directly, which the studio doesn't do (the director taps Share).

## Untriaged: external review (`studio/reviews/gemini-architecture-review-2026-10-15.md`, added 2026-10-15 by another tool)
Each item needs to be verified before it's adopted. The scripts it ships (`scripts/gemini_*.py`) haven't been reviewed yet.

| # | Claim | Verify by | Status |
|---|---|---|---|
| G1 | `assets/` is empty, so the LUT / SFX / grain steps have nothing to use. A starter pack generator is offered | Already true: assets are empty. Decide between a generated starter pack and real licensed assets | **done** v0.2.3: starter pack adopted, with 2 LUT fixes. Real licensed assets can be added alongside it at any time |
| G2 | `transcribe.py` exits when there's no ElevenLabs key. A local Whisper fallback is offered | Read `.vendor/video-use/helpers/transcribe.py`. Test the fallback on a talking-head pilot | **done differently** v0.9.0: the studio's own `scripts/transcribe_local.py` (faster-whisper) is the default; the offered `gemini_transcribe_fallback.py` was removed (no backend installed, never ran) |
| G3 | There's no loudness or beat-grid measurement. A librosa analyser is offered | Review the script, then run it on the first music-montage pilot | **partly adopted** v0.2.0: the beat grid was reviewed and tested on a 120 BPM click track (read 117.5 BPM, beats placed within about 1 frame). Used by §4c. The loudness half hasn't been reviewed |
| G4 | HyperFrames graphics on V2 sit under the V3 grade and get discoloured | Valid concern. Decide on a track layout change (graphics above the grade) | **rejected** 2026-10-16 by the director. Graphics stay on V2, under the grade |
| G5 | `set_clip_opacity` / `speed_change` / `reverse_clip` may not exist as tools | Grep the tool registry in the installed `adobe-premiere-pro-mcp` package | **rejected** 2026-10-16. Claim is false. All 52 tool names in the rules exist in server 1.2.9 (283 tools), including the 3 named. Rerun `scripts/check_tool_names.sh` after any MCP upgrade |
| G6 | Premiere tone-maps iPhone HLG before grading, so a Log LUT blows it out | Check on the first iPhone HDR clip in a pilot | open. `my-reel` footage is Rec.709 SDR, so it isn't tested there. Since v0.6.1: the ffmpeg route can't tone-map either (no `zscale` in this build), so Premiere is the only path for now |
| G7 | `scripts/gemini_setup_premiere_mcp.sh` (added 2026-10-16): setup with an npm fallback for a root-owned `/usr/local`, plus CEP debug mode for CSXS 9–16 (doctor covers 10–12) | Fold its npm-prefix fallback into `setup.sh`. Enable more CSXS versions only if the panel doesn't show in Premiere | open. File left untracked |

## From the my-reel retro (deferred)
- Template `.prproj` with a pre-made 1080×1920 adjustment layer and sequence presets. This would remove the one manual step (CR color-tools 3b).
  - Lead from Uski Aankhein: a sequence cloned from one that already has the V3 adjustment layer carries it along, so no manual step was needed there. Verify, then document it in the reality doc as the default route for later versions.
- Root cause of the silent Premiere export (upstream draft #15). Needs a minimal repro project.
- Map built-in Lumetri presets for Teal & Orange, Moody Desat, Clean Bright and Mono Drama (playbook §A3) as reels verify them.
- MCP smoke test: extend `check_tool_names.sh` to import and delete a dummy file in a scratch project, so tool regressions are caught after upgrades.
- File the upstream issues (the director decides).

## After Effects (from v0.4.0)
- Option: `@kumoproductions/mcp-aftereffects` (MIT, released 2026-10-16, 1 contributor, no panel needed). It's a richer AE MCP; adopting it is a dependency call for the director. Revisit once it has more history.
- AE 26.5 ships Adobe's own MCP server (`Contents/Required/MCP Server.plugin`). It's disabled behind a beta gate; recheck in later AE builds.
- Paid plugins (director decides): Neat Video (much stronger denoise than Remove Grain), Twixtor, RSMB, Deep Glow.
- `aerender` starts a second AE per shot (about 4 min each). If render time hurts, try `-reuse` or rendering from AE's own queue.
- ProRes 422 HQ needs a custom output-module template made once in AE's UI; today we use "High Quality" (ProRes 422).

## Motion graphics / AI (from v0.5.1)
- ~~Verify the Premiere import of a HyperFrames ProRes 4444 alpha MOV on V5~~: verified on puja-night-2 (CR-20261018-puja-night-2-motion-ai, item 1).
- ~~Verify the first real OpenRouter call~~: done 2026-10-18 ($0.12, `data:` URL first frame OK, 24 fps output). Still unverified: the Google fallback (its `predictLongRunning` vs `generateContent` note), if it's ever needed.
- Text behind the subject on moving shots needs motion tracking: either track the word to the subject, or limit it to holds (as now).
- Gemini Omni video-to-video restyle (the creator's "text behind the head"): not on Google's pricing page as of 2026-10-18. `text_behind.py` covers the need locally for free.
- A per-format motion-graphics kit (reusable title, end card and lower-third in the director's style) once v0.5.1-style formats exist.
- **Null Motion (nullmotion.com): parked 2026-11-12 by the director.** The director asked to add it "for motion graphics which we can use in future". HQ checked the site:
  - **What it is:** a paid editor that runs in a browser tab (Null Studio). You sign in with Google and pay through Stripe.
  - **Plans:** the motion-graphics library comes only with Creator ($29 a month, or $21 billed yearly) or Studio ($99, or $69 yearly). Starter ($10) doesn't include it.
  - **The MCP:** a local server at `127.0.0.1:4350/mcp` with 17 tools, which edits Null's own timeline only while its tab is open. Setup: `claude mcp add --transport http null-studio http://127.0.0.1:4350/mcp`.
  - **Export:** MP4 only (1080p from the MCP, 4K in the browser on Creator), with no transparent background.
  - **Templates:** 13 live ones (titles, lower thirds, kinetic type) and 45 pre-rendered transparent overlays. The overlays are landscape 1920×1080 and in a tech/creator style (charts, leaderboards, chat bubbles, confetti).
  - **Source code:** the GitHub repos it links (blixvip/NullMotion, arnoldwender/nullmotion) return 404. The other "nullmotion" repos are 0-star accounts, so there's no code to review.

  **Why parked:**
  - Graphics have to sit on V5 above the grade with a transparent background (HyperFrames → ProRes 4444). Null's MP4 would arrive baked onto footage.
  - It's a second editor competing with Premiere.
  - HyperFrames already makes 9:16 titles, lower thirds and kinetic type with a transparent background.

  **Look again if** Null exports with a transparent background (ProRes 4444, or WebM with alpha), ships 9:16 overlays in a style that fits the reels, and its local server's code can be reviewed. If adopted, it goes behind the same ask-first guard as Higgsfield, after the director subscribes.
- **LTX-2.3 local (tested 2026-11-23, not adopted yet; `studio/reviews/ltx-2.3-local-test-2026-11-23.md`).**
  - **What worked:** runs free on the Mac with `.vendor/ltx-2-mlx` and q4 weights, and the footage never leaves the Mac. The diya insert took 12 min for 4.8 s, the image was clean, and the hands were clean.
  - **What didn't:** it over-acted after 2.4 s, where Kling held the action. It needs about 16 GB, so it can't run while Premiere is open. The vendor-shot extend stalled on swap.
  - **Still to do:**
    - done 2026-12-03: the extend rerun, with Premiere closed. It finished in 6 min 20 s at a peak of 16.6 GB, and the join is smaller than the shot's own frame-to-frame change (0.0083 against a median 0.0135);
    - done 2026-12-03: seeds 7, 123 and 2026 on the 73-frame insert. All three leave the diya within about a second and one goes dark. With seed 42 that is 4 of 4 over-acting, so inserts with a small held action are not adopted;
    - get the director's view of the two phone copies (sent 2026-12-04), and with it whether extending a real shot becomes a free option (one shot, one seed so far).
  - **The director's OK (2026-12-03):** run the extend rerun and the extra seeds. They quit Premiere and say so first; HQ never closes Premiere itself. The phone copies go to them to judge.
  - **If adopted,** it becomes a free draft step on the bad-footage ladder, before a paid Kling or Veo run. The Premiere lock (Batch C) then needs a "Premiere closed" state.
- **VoiceStudio: local voiceover generation (installed 2026-11-23, testing pending; `studio/reviews/voicestudio-fit-2026-11-23.md`).**
  - **Installed:** `/Applications/VoiceStudio.app` v0.5.9-beta.8. Notarized; hash checked; analytics opt-in. It offers a CLI and an MCP at `localhost:3900/mcp/`.
  - **Licences:** the default OmniVoice model (the only one confirmed for Bengali) is non-commercial. VoxCPM2 is Apache-2.0 and covers Hindi and English.
  - **Proposed rule:** the director's own voice, consenting people, or designed voices only. No cloning of real third parties or known characters, and AI disclosure on posting.
  - **Setup done (2026-11-24):** all models fetched by HQ; the OmniVoice licence was accepted by the director "for testing".
  - **Shipped in v0.13.0:** `vo_render.py` (it enforces the consent and licence rule), `music_gaps.py`, the VO step in SKILL.md, and the rule in CLAUDE.md §5.
  - **Generation tested (2026-11-29, v0.14.0):** OmniVoice, Demo Voice, English and Hindi. It ran with Premiere open: 2 lines in 47 s, at 38 % free memory. Word timings came back correct, and the model is unloaded after each run.
  - **Voice-led pipeline:** approved for one pilot reel (`studio/plans/voice-led-pipeline-2026-11-29.md`). The pilot's retro decides whether it becomes the default.
  - **Still waiting:**
    - VoxCPM2 against OmniVoice on the same lines, and Bengali (the pilot's designed-voice round can do it);
    - the director's 20–30 s recording for an own-voice clone (the pilot asks);
    - the LTX draft step (HQ runs it in a generation window, with Premiere closed, when the pilot needs a shot);
    - the `.mcp.json` voicestudio entry (persistent config, the director's OK).
- **From the "AI" collection (2026-11-29, `studio/reviews/ai-saved-knowledge-2026-11-29.md` §2), trials waiting on the director's OK:**
  - **Instagram Edits for Mac, automation (MCP) server:** Instagram library music in an agent-driven edit. Pilot on a throwaway reel: is the music still licensed on export, what is the encode, and where is the token stored?
  - **DaVinci Resolve MCP** (`samuelgursky/davinci-resolve-mcp`, MIT): needs paid Resolve Studio.
  - **HTML design checkers** for HyperFrames cards (Impeccable, Hallmark): read the code first, then trial on one overlay.
  - **Graphify:** fewer tokens on the studio's large docs; measure before and after.
  - **CodexBar:** usage headroom before heavy rounds; read the source first.
  - **Scheduled HQ digest:** weekly new CRs, retros and AI spend against `ai-budget.json`.
  - **Session-end hook:** append the phase and next step to the reel's `project.md` (stage in `studio/harness/settings.json`).
  - **Title timing:** lock HyperFrames title scenes to bars from `beats.json`, and show the director six easings at the same duration.
  - **Look stages:** `look_preview.py` stage strips (camera → corrected → look).

## From v0.6.0 (playbooks + the WeAreNoCode kit)
- **Group B: talking-head tools (next minor version):** an audio cut audit (clipped words at cut edges; his most important finding), a paper-cut script from the transcript, dead-air detection on the cut, and camera-move helpers (local transcription: done in v0.9.0) for the `creator-explainer` rules. Build them before or during the first talking-head pilot.
- **VO timing (CR pujo external-vo-audio, goddess pilot-notes 23):** a speech-band onset refiner for Whisper's early word starts (first 5 ms frame within 8 dB of the word's peak), promoting Pujo's `tools/vo_timing.py`; a warning from the beat analyser when the track carries speech; maybe a `voiceover` sub-type of `hybrid`.
- **`creator-explainer` needs its pilot.** Every rule is adapted from 16:9 YouTube; log every misfit as a CR.
- **Premiere lock:** three reel sessions contend for one Premiere. A lock file (session, reel, since) checked before mutating tools, released at wrap-up.
- ~~A final re-review step after the review gate's last loop~~: done in v0.8.0 (one focused check of the last fixes).
- `CR-20261017-my-reel-directional-blur-scan`: one-directional smear and blur straddling a cut in `frame_scan.py`.
- `colour_report.py`: exclude designed fades from the crushed-shadows count.
- `CR-20261017-my-reel-qa-visual-review` leftovers: selects scored on their worst frame, not the average (a clip whose minimum sharpness is under 0.7 of its median); a cut-to-beat offset check on the export for `music-montage` reels (each cut against `analysis/beats.json`); a scripted scan for Warp's banner (today the editor and the reviewer look).
- After Effects ops still missing: handles on trimmed shots, and a `vector_detail` setting on `timewarp` (goddess CR item 39). (`light_rays` dropped: the director called the rays and leaks "cringe and less production grade" on my-reel v8.)
- From CR pujo lens-bokeh (deferred in v0.8.0): the per-shot stabilisation bake and its QA (first / mid / last frames, stability on a background ROI).
- ffmpeg build without libzimg (`zscale`) and freetype (`drawtext`). An ffmpeg with both would enable HDR → SDR tone-mapping and labelled sheets in one pass. That's an install the director decides on (it changes a system tool).
- Film-stock looks (v0.6.2): only `Fuji F125 Kodak 2393 (by Adobe)` is verified in Premiere.
  - The first reel that uses another look confirms the name with `getAllLumetriPresetsList()` and compares the Premiere still with the `look_preview.py` tile. That also tests whether Lumetri's Intensity mixes linearly. **Answered in v0.23.0** (CR-20261110-could-not-go-home-diwali-look-intensity): a built-in look matched the preview at the same number; a custom `.cube` needed about 0.67 × the preview's blend % (one `.cube`). Effects-playbook §A3 says set it by render.
  - It reports by CR, and HQ marks the row verified.
- **story-montage (v0.7.0) needs its pilot.** Pujo ki Asolei Sobar is the closest reel.
  - Unverified in Premiere: setting Leave Color (Using Hue) and the Lumetri Highlight / Shadow Tint wheels by script, Posterize Time, and the Lumetri saturation keyframes for the B&W → colour reveal.
  - Ask the director for the reference **with audio** to replace the provisional sound rules.
- **Footage (from v0.7.1):**
  - promote Pujo's `deflicker.py` to `scripts/`, with display-domain estimation by default (CR mains-flicker);
  - `frame_scan.py` export checks: `flicker` (≤ 1.5 % per tile), `jump`, `ghost`, `translation` (CR vfr-jump-qa);
  - **test an Apple Log / 10-bit HEVC clip** through Premiere before the first log shoot (the conversion LUT can't be applied by script: `apply_lut` is broken);
  - `teardown.py` misses dissolves (scene threshold), so cuts are undercounted on reels that use them (seen on Uski Aankhein).
- **Instagram (from v0.7.2):**
  - a "made with AI" behind-the-scenes reel playbook, for the tool and brand story (kept off topical posts);
  - a Graph API posting path (the pack's Publora flow or the `instagram:configure` plugin) for reels with their own licensed audio, once the director sets up the account;
  - re-check the strategy figures in `instagram-strategy.md` yearly.
- **Looks and AI shots (from v0.7.4):**
  - **Exact previews of dropdown-only looks.** Run a Hald CLUT identity (`ffmpeg -f lavfi -i haldclutsrc=level=8 -frames:v 1 hald8.png`) through Premiere's V3 look once per look, export the frame, and use it with `haldclut` in `look_preview.py`. That would make the `≈` looks exact: SpeedLooks (encrypted `.itx`), the Monochrome film looks, and `muted_red` with its Hue vs Sat curve. It needs Premiere free of reel sessions. The idea comes from the ffmpeg-lut-grade skill review; this ffmpeg has `haldclutsrc` and `haldclut`;
  - **verify `film-emulation-prompts`** on the first reel with an AI shot (draft numbers against its anchor, in a CR). A cheaper option, only with the director's OK for ≈ $0.24: two drafts of one prompt, with and without film-stock words, compared by `colour_report.py`. **First use reported in v0.23.0** (CR-20261111-could-not-go-home-diwali-film-emulation-first-use); the skill carries its findings.
- After Effects `glow` op: add Glow Colors (A & B, red/orange), so CineStill halation can be done in AE instead of the ffmpeg bake.
- Instagram plugin: needs the director's Graph API token via `instagram:configure`. Read-only use (insights, comments) recommended; posting only with approval per post.
- **From the reference study 2026-11-15** (`studio/reviews/reference-study-2026-11-15-composition-and-graphics.md`), each for the director to pick:
  - **Night grade test: done in v0.12.1.** The director picked C (camera exposure, near-black to black, saturation trimmed). Left over: the first reel graded under it reports the Lumetri Blacks value that gives the black point, and whether Premiere's Blacks raises saturation like the emulation. **Reported in v0.23.0** (CR-20261115-could-not-go-home-diwali-v11-night-rule): Blacks −3 to −5, set by render; in effects-playbook §A0.
  - **"Composition chapters" device** for cinematic-montage: HyperFrames red line diagrams on V5, drawn on and faded out, with a black chapter card before each still 3 s shot. Our own design, not a copy of the trend's look.
  - **Downscale measurement:** noise of a 16:9 frame inside 9:16 against a full-9:16 crop of the same landscape clip.
  - **Split-screen explainer layout** (graphics top, face bottom) in the creator-explainer playbook.

## Review-gate benchmark (CR-20261130, accepted 2026-11-30)
The director: "the review gate benchmarking has to be better." v0.14.1 shipped the depth probe and the reviewer's depth checklist; the benchmark itself is not built.
- **`studio/review-bench/`**: one case per director catch after a gate PASS, mixed with clean shots.
  - `cases.jsonl`, committed, text only: id, reel, export, time span, place in the frame, class (depth, over-processing, flicker, type, sound…), expected (the defect, or clean), the director's words, source CR.
  - Media stays out of git (the repo is public): strips are cut from the exports on this Mac into a git-ignored folder. Add the ignore rule with the first case.
- **`scripts/review_bench.py`**: `build` cuts blind full-rate strips with neutral names; `score` reads the reviewer's verdicts and gives recall per class and false alarms on the clean shots.
- **Runs:** blind `reel-reviewer` runs on the reviewer's model, whenever its checklist, prompt or model changes and at each HQ version. A class under about 80 % recall gets a pregate probe or a checklist item.
- **Seed cases** (from the CR): Men Sit Alone v5c 6.22–8.89 s (bench, sharp tree on a blurred lawn), bookseller p5n, portrait p5i and p5j, C087 p5d, Topaz on C087 p5e, the reviewer's own catches, and other reels' CRs (CR-20261110).
- **Phone-size crop** (CR item 5): one crop per depth-blurred shot inside the Instagram UI mock, in the pregate's `depth/` folder.
- **Probe gaps to close with real cases:** things wrongly blurred on the subject's plane; a subject whose feet are hidden behind a nearer blurred thing (untested, may fail falsely); the lineage of Men Sit Alone's `01_*` and `02_*` blurred clips.
- **CR-20261126 (`depth_lens.py` to `scripts/`)**: unblocked by the probe; needs its own triage.

## AI-folder pass 3 builds (`studio/reviews/ai-saved-pass3-2026-11-30.md`, queued 2026-11-30)
Measuring and safety tools (no creative call; HQ builds, tests on the saved references):
- [x] **A1 `learn_style.py` fixes** (v0.14.3). **Open:** the thresholds on references they weren't tuned on ("Reel Concepts"); false seams (a filmed monitor, an inset's edge) and soft splits; region changes counted only while that layout is on screen; animated changes per panel; first visual change (62 % against by-eye, so still by eye); `teardown.py` still lists a first-frame detection as the first cut (change its default after a run on our own exports). Was: Leave references above -1 dBTP out of the pooled peak target and count them; drop a "cut" in the first 0.1 s; picture shape per shot (card / full / split, the card's box in % of height); cuts counted apart for the layout and an embedded panel ("can't measure", never 0); hook rows (first change on screen, cuts in the first 7 s, longest hold after). Test references: 12, 29, 26, 42, 5, 10.
- [x] **`learn_style.py` pace inside black bars** (v0.14.4; tested on the 111 "Reel Concepts" references against readers' shot counts). **Open:** bars without a card layout (use the picture box as a region); split-seam panels over-read, so they aren't used for pace; a change of type on a text card reads as a cut; dark footage under-reads at 0.15 (one night reference needed 0.06); `teardown.py` and `analyze_footage.py` still detect on the whole frame, so a letterboxed reference or export under-reads there too.
- [ ] **`learn_style.py` pauses from the sound** (found 2026-11-30 on the 22 spoken-poem references): Whisper's word timings have no gaps (93 % of word-to-word gaps under 0.02 s; up to 10 % of words over 1 s), so "cuts inside a word" over-reads (0.65 against cuts in pauses on 18 of 22 by eye) and the pause rows under-count. Take pauses from audio silence (ffmpeg `silencedetect`) and test cuts against those. Whisper's language tag was wrong on at least 6 of 22: don't use it as a fact.
- [ ] **`learn_style.py` sung lyrics counted as speech** (found 2026-11-30, Reel Concepts): on song-led kinds the transcriber reads the song as speech (speaking voices by eye: 0 of 18 place montages against 11 measured, 3 of 8 ride films against 7, 8 of 11 city portraits against 9), so words per minute, pauses and hook words describe the song. Add a by-ear `voice: none / sung / spoken` flag per reference and pool the speech rows over the spoken ones only.
- [ ] **`learn_style.py` shape label of a picture in bars** (found 2026-11-30): five boxed references are 16:9 and one is square by the picture box and by eye, against a taller measured label. Find the cause; until then a profile's shapes are filled by eye.
- [ ] **`learn_style.py` zero cuts on night and wipe references** (found 2026-11-30): two references measured 0 cuts (about 5 shots each by eye) and a third lost about half. Same family as the dark-footage threshold in `teardown.py` and `analyze_footage.py`.
- [x] **A2 `caption_lint.py`** (v0.14.2, standalone): reading rate by kind, words per line, safe zone, words and numbers against the transcript, names, hook overlap. v0.17: `--poem-lines` (one line of 3–8 words a spoken line). v0.18: a card held 9 s or longer is checked as a held text card (lines of up to 6 words, 15 words in all). **Open:** pregate wiring; an adapter that reads boxes and times from a HyperFrames composition (today the safe zone needs a `box` per item); Hindi and Hinglish number words; captions in a different script from the speech; the caption limits (5 / 6 words a second) re-checked on the "Reel Concepts" references.
- [ ] **A3 likeness and brand gate in `gen_video.py`** (and the Higgsfield route): design first, warn-first. Real third parties, brand marks, known characters refused before spend; a corner check for generator watermarks on every generated clip.
- [ ] **A4 `retention_map`**: EDL beats tagged hook / open loop / tease / payoff / call to action; flags beside `brief-goldfish`.
- [ ] **A5 spoken-number strip** for `reel-reviewer`. **A6 B-roll ledger** (`analysis/broll_ledger.json`). **A7 gap-map sheet** for `music_gaps.py`.

Layouts and graphics (each a look; the director's keep / change / drop round on the B list was on 2026-12-01):
- [ ] **Picked by the director on 2026-12-01, each a brief option and never a default** (the pass-3 B list, `studio/reviews/ai-saved-pass3-2026-11-30.md` §4; eight built in v0.20.0; B1 waits for a talking-head reel):
  - [ ] B1 caption height: a trial on the next talking-head reel, captions at 66–75 % of height against today's 84 %, both shown to the director. No rule changes until they pick.
  - [x] B2 one caption line on the seam of the top/bottom split (the split itself is the stacked layout below). Built v0.20.0: `scripts/split_stack.py`.
  - [x] B3 `chapter_bar` / list progress: a bar, an "n / N" pill or dots from the EDL's section times, for reels over about 40 s. Built v0.20.0: `scripts/graphic_blocks.py chapter-bar`.
  - [x] B6 font-swap emphasis: one word a card in a second typeface, same size and colour. Not on a text-card reel, whose profile keeps one face. Built v0.20.0: `graphic_blocks.py font-swap`.
  - [x] B7 inset, strap and callout blocks. Built v0.20.0: `graphic_blocks.py inset | strap | lower-third | callout`.
  - [x] B8 count-up stat card (sourced numbers and real project data only). Built v0.20.0: `graphic_blocks.py count-up`, which refuses a number without `--source`.
  - [x] B10 translated subtitle lane: English lines from a Hindi or Hinglish take, local, read by the director before burn-in. Built v0.20.0: `scripts/subs_translate.py`; the machine draft needs the director's read.
  - [x] B11 `wipe_compare`: the camera file against the export under a moving wipe, a Checkpoint 2 review aid, never in the reel. Built v0.20.0: `scripts/wipe_compare.py`.
  - [x] B12 `card_behind`: `text_behind.py` places a card behind the subject. A designed move, only from the brief's effect list. Built v0.20.0: `text_behind.py --card`.
- [ ] **Follow-ups from the v0.20.0 builds:**
  - [ ] None of the v0.20 blocks has been imported and placed in Premiere on a real reel. The first reel to pick one reports in a CR.
  - [ ] `graphic_blocks.py`: Bengali and Devanagari text (it needs shaping and is refused today); a lighter chapter bar file (40–64 MB for 45 s); a `--prefix` that holds its place when the number gains a digit; a label that stays readable on bright, busy footage; an italic that matches the bold's weight in `font-swap`.
  - [ ] `subs_translate.py`: the machine draft got 3 of 5 judged lines wrong (past made present, a wish made a statement, a dropped "only") and its flags missed the tense errors. Try a second check of tense and mood, and better 2–4-word breaks. Hand-written lines without times are placed by length, which is a guess.
  - [ ] `split_stack.py`: a letterboxed (`contain`) fit. `text_behind.py --card`: a matte that drops objects beside the subject.
  - [ ] `wipe_compare.py`: slow-motion shots are untested (the one slowed stock shot was skipped at NCC 0.13); night shots under captions match at only about 0.5; a static shot's timing can't be measured, so the map's time stands; an unknown `--shots` name says only "no shot could be matched"; a shot takes about 25 s to render.
- Dropped by the director on 2026-12-01: B4 `cta_card`. Settled by earlier answers: B5 `card-canvas` (the boxed picture is a brief option since v0.15; its presets are the next item) and B9 loop ending (only when the brief's `Ending` line asks, v0.17.1).
- [ ] **Double exposure follow-ups** (v0.21, `scripts/double_exposure.py`, effects-playbook §D): (a) test the Premiere routes on a reel, the QE Cross Dissolve at 20–40 frames and a held mix with the second shot above the first at 50 % opacity, and write the verified one into the reality doc; (b) sources not tested: 10-bit, variable frame rate, rotated, 29.97 fps (zoom, shift, image sources and `--ease` ran on synthetic files only, and the eased weights weren't measured); (c) `--dissolve N` mixes N−1 frames when the clip's frame count minus N is odd; (d) a shared cover step that sets type on the plate (covers are reel-local today); (e) the pregate with a held double exposure in the map, not tried; (f) check the build subagent's claim that `camera_fidelity.decode()` with n > 1 and a half-frame-early seek repeats its first frame (`wipe_compare.cam_frames` calls it that way): a hypothesis until measured.
- [ ] **Boxed-picture presets** (v0.15 option, effects-playbook §B): a 16:9, 4:3 or square window with type in the bars as a named layout in `storyboard.py` and `preview_edl.py`, with the window passed on to `pregate.py --window`. Until then the first reel to pick a box builds it in its own folder and reports in a CR. Also wanted: a stacked top/bottom layout (the result over the maker, join at 45–60 % of height; craft-lesson rule 3, effects-playbook §B split-screen).
- [x] **Pause map and cut-by-phrase planner** (v0.22.0, `scripts/pause_map.py`; v0.15 exception, CLAUDE.md §4b): reads the voice's pauses from the sound and offers one cut per line pause, with an EDL skeleton. **Open:** no reel has used it (the voice-led pilot is the natural first); under music the speech detection isn't checked by eye for sung vocals and music-only gaps; one clean voice tested; not in the pregate.
- [ ] **Sound-based pauses in `learn_style.py`** (G12's second half, found v0.22.0): the profiles' pause and cut-in-pause rows come from Whisper word gaps, which catch the references' cuts at about chance (15 % against 14 % on the 22 spoken-poem references); `pause_map.py`'s speech detection catches 65 % against 33 %. Add rows from `pause_map.detect` and `cuts_in_pauses` beside the old ones (don't replace them: approved profiles cite them), then put the differences to the director: spoken-poem rule 3 says cut 0.3–0.5 s after a line, the sound-based median is 0.70 s. **The director (2026-12-03): "Show me both first".** On the next poem or letter reel, the preview shows one stretch cut both ways (`pause_map.py --cut-after 0.4` and `--cut-after 0.7`, then `preview_edl.py --only`) and they pick by eye. Rule 3 stays as approved until then.
- [ ] **`scripts/check_tool_names.sh` false positives** (seen 2026-12): it exits 1 on names that aren't Premiere tools (`depth_blur`, nine `earshot_*` names, `gain_db`). Give it an allow-list so a real wrong tool name stands out.
- [ ] **Flicker run on day footage only** isn't checked by script: `pregate.py` checks the count (one) and the start (after 3 s). A check needs the shots' night flag from the ingest report.
- [ ] **First-cut check** (CLAUDE.md §4a): no script reads an export's first cut against the rule: by 4 s; a single held shot for a text-card reel (v0.18); up to 9 s or no cut for a film-performance long take, with movement in the shot by 1 s (v0.19). `teardown.py` measures the first cut; a check needs the reel's kind from the brief and the map.

## From the v0.23.0 change-request pass (2026-12-03)
The director's decisions of 2026-12-03:
- [ ] **`transition-montage` playbook** (CR-20261122-men-sit-alone-transition-pipeline-4k, accepted in part): opt-in per reel, 1080×1920, AI from stills only, today's caps. Plain reels stay the default.
- [ ] **Per-reel sharpened upload file** (CR-20261129-men-sit-alone-render-diff-local-and-ig-sharpen, accepted in part): `encode_master.py` makes a second, lightly sharpened upload file (luma unsharp, start at 0.35); the director compares both on the phone and picks. Never a default. Same CR: `render_diff.py`'s 64×64 block test; the "a 4K upload doesn't beat 1080" line; `ig_sim.py` into `scripts/`; the private-upload test (ask for the reel link).
- [x] **Asked the director (2026-12-03):** may a stock photo the director picked go through the still → animate route (CR-20261111-could-not-go-home-diwali-film-emulation-first-use, proposal 3)? **"Case by case".** No standing route: each one is an exception they approve fresh, as on the Diwali reel. `motion-and-ai.md` is unchanged.

Open CRs (builds) that had no backlog line:
- [ ] CR-20261018-puja-night-2-focus-qa; CR-20261024-pujo-ki-asolei-sobar-skin-qa; CR-20261111-could-not-go-home-diwali-render-diff-text; CR-20261112-could-not-go-home-diwali-stock-ai-blend (`blend_insert.py`; its item 4, pinning the reviewer's model, is rejected); CR-20261124-men-sit-alone-lockoff-keys; CR-20261125-men-sit-alone-row-line-check; CR-20261123-men-sit-alone-cine-bake-noise; CR-20261126-men-sit-alone-premiere-grade-method.

Left over from the CRs closed in v0.23.0:
- [ ] **Warp** (CR-20261110-could-not-go-home-diwali-warp-by-script proposals 2–5; CR-20261018-puja-night-2-extendscript-notes items 27, 28): a `SKILL.md` Phase 5 step (stabilise in a clip-sized sequence, export, measure, cut from the render; default method Position, Scale, Rotation; measure shake first, never above the default Smoothness; nest-then-Warp softens a reframed clip, which corrects the skill's nest recipe); `stab_compare.py` and `clean_window.py` into `scripts/`; a `frame_scan.py` flag for Warp's black "extreme cropping" frames and a pregate crop check; the size change goes to the steadier shot of a same-axis pair; `--step 8.333` for step-prints at 25 fps (check `step_print.py` first).
- [ ] **Premiere reality doc**: two tests in Premiere (does `stabilize_clip` analyse by itself; which `remove` arguments delete a transition); rows for the bridge drop during a blocking export, the Auto-Save copy reopen check and imports in their own script call (CR-20261018-puja-night-2-premiere-session-setup); the ASC CDL indices (CR-20261126-men-sit-alone-premiere-grade-method); Premiere 27.0 beside 26.5.2; the Saturation slot count (the doc says 3, one dump shows 4); the QE Lumetri route is reported there while CLAUDE.md §2.5 names `color_correct` only; reported rows carry no ✅ until re-tested.
- [ ] **Pregate spans**: `photo` (needs a smooth-push check in `motion_audit.py`) and `hold` (needs `frame_scan.py` to tell repeated frames from a still subject); a dead-stall floor inside a `slowmo` span.
- [ ] **`ig-silent`**: the pregate reads the brief to choose the profile; test one real muted export that isn't digital silence.
- [ ] **After Effects**: run `"ease": 0` once for real (the Diwali job: frames 4, 36, 48 should read 24, 40, 46); a `framemix` option on `timewarp`.
- [ ] **Look previews**: `look_preview.py` and `preview_edl.py` label their number "linear blend %" and estimate an Intensity; fix the comment at the top of `look_preview.py`. Lumetri calibration proposal 2 (gain by CDL Slope, Basic Saturation never above 100) needs a test against effects-playbook §A3.
- [ ] **AI shots**: `gen_video.py` passes the draft's seed to the final when the provider returns one; test a prompt for phone-camera noise against the clean-image rule (CR-20261129-men-sit-alone-ai-insert-fit item 2); test `estimate_video_cost`.
- [ ] **Skill wording**: the interview's question order (audio route first); read back the music clip's source in/out after placing it; review effects-playbook §A0's "near-black (< 0.07) goes black" sentence; `camera_fidelity.py` on a windowed (boxed) reel.
- [ ] **Type after FriBiDi**: Pillow's default layout is now raqm, which kerns Latin type (up to about 5 % narrower at 96 px). `graphic_blocks.py`, `render_type_cards.py`, `text_behind.py` and `split_stack.py` name their layout. Not pinned: the review aids (`camera_fidelity.py`, `look_preview.py`, `pick_sheet.py`, `pause_map.py`, `preview_edl.py`, `storyboard.py`), and 74 tools inside reel folders that HQ doesn't edit. A reel that re-renders approved type from its own tool pins `layout_engine=ImageFont.Layout.BASIC` first.
- [ ] **Public guide**: `docs/GUIDE.md` and its PDFs don't cover v0.13–v0.23 (for example `--profile ig-silent`, the `slowmo` span). `setup.sh` and `README.md` don't name FriBiDi.

## From the sound study (2026-12-03, `projects/sound-study-01/STUDY.md`)

- [x] **Cut-in sound rules** (done v0.24.0, as a brief option; `CR-20261203-sound-study-cut-in-rules`): effects placed on the music's own hits, levels set against the song, a short music drop-out before a hit. The fair A/B and the director's verdict are in (2026-12-03: B on both A/Bs, with and without the drop-out). Wording is proposed in `CR-20261203-sound-study-rules-settlement` and lands with the tool; it also has to name the drop-out among the designed moves (CLAUDE.md's opening list, effects-playbook §0). Settle it against the fixed A2 level (CLAUDE.md §3), "no ducking" (§3, §4c, SKILL.md Phase 6, cinematic-montage), the 0.5–1 s drop-out row (effects-playbook §F), the director's −13 dB swishes, and "never re-cut approved sections" (§1). The measured note went in with v0.23.1.
- [x] **`sound_plan.py` into `scripts/`** (done v0.24.0; `CR-20261203-sound-study-sound-plan-tool`): after a guard for starts before 0 s, `big` hits exempt from the repeat rule, `--edl` input and a whole-reel `cues.json`, the hit-lift constant re-derived, a decision on baked gain against the `sfx_prep.py` one-gain rule, the A/B at the reel's own fps and size, a Premiere placement test read back with `sfx_sync.py`, and a second reel, sound set and frame rate.
- [x] **Fused-cue check in `sfx_sync.py`** (done v0.24.0 as `scripts/fused_check.py`; `CR-20261203-sound-study-sfx-sync-fused`): with the tool. Needs an upper bound, a check on its calibration gain, a "cannot check" result the pregate understands, a synthetic test with a fused cue, one decode rate, and a run on a real Premiere export of a cut-in reel.
- [x] **Second fix list before the three items above land together, as one minor version** (review agent, 2026-12-03; asked of the study session): a big hit at 0 s gets no lift and falls to −40 dB with no note; of two big hits 0.2 s apart the second's drop-out mutes the song under the first; drop-outs on one anchor stack to −48 dB; the test fails 2, 7 and 7 cases at 30, 29.97 and 23.976 fps; `fused_check.py` exits 0 on "cannot check" and writes no JSON; a lone boom 20 ms late still reads "present".
- [x] **Third fix list** (done, re-checked through the promotion patch; re-check of 2026-12-04; sent to the study session the same day, on the director's yes): `fused_check.py` passes a boom 3–4 frames late and a tone in its place; a cue `id` can write outside `-o`; wrong-typed cue values give tracebacks, a missing beats file is silent and a negative fps is accepted; a song starting after 0 s gets a drop-out over silence. Detail in `CR-20261203-sound-study-rules-settlement`. HQ's promotion patch (tool, fused check, `sfx_sync.py` FUSED verdict and line-72 fix, pregate row) and the v0.24.0 rule wording wait on it.
- [x] **Cue input for the sound plan** (done v0.24.0: `analysis/sound_cues_v<N>.json`, SKILL.md Phase 6): no studio EDL carries an effect `kind` or `big` (0 of 107), so `--edl` reads none of them. Decide the file a reel session writes (for example `analysis/sound_cues_v<N>.json`: kind, anchor shot or time, big) and where the skill asks for it (Phase 6).
- [x] **Check `scripts/sfx_sync.py` line 72** (fixed v0.24.0: `-ss` after `-i`): the review reports that its `-ss` decode drops the first 1,024 samples of an audio-only AAC file, so a sound at the very start can read as missing. Verify on a made file, then fix.
- [ ] **Pilot in Premiere** (HQ, with a reel session): nothing has been placed from a sound plan. Also still untested: a whole pregate passing end to end with a fused cue on a real export, natural sound or a hand-added effect under a fused hit (the fused check should WARN, not pass), and `--picture`. The first music-led reel after the tool lands pilots it, read back with `sfx_sync.py`.
- **Not adding the "Real SFX" skill** (the study read its code as text, nothing installed): it mixes outside Premiere, its library is UI sounds, its repo has no licence file, and nothing in it answers "cut in, not on top". Openverse (`sfx_fetch.py`) and earshot are already in the studio (v0.11.0) and stay as they are.

## From the creator study (2026-12-03, `projects/creator-study-01/STUDY.md`)

- [ ] **Scopes sheet** (`CR-20261203-creator-study-01-scopes-sheet`): a waveform, parade and vectorscope with a skin line on one sheet. Needs a run on real camera skin from the director's footage (three or more faces, day and night), a `--map` input, range handling and provenance in its JSON, the skin line checked once against Lumetri's vectorscope, a portable font, and one decision on how it sits with `colour_report.py --gold` and `CR-20261024-pujo-ki-asolei-sobar-skin-qa`.
- [ ] **Grade stopping check** (`CR-20261203-creator-study-01-grade-stopping-rules`): behind the scopes sheet. Thresholds from the director's own approved faces, worded as a check beside `camera_fidelity.py`. It doesn't rewrite effects-playbook §A1's judging order.
- [ ] **Sound rows in a style profile** (`CR-20261203-creator-study-01-sound-rows`): after the events-a-minute cap is fixed (20 tagged events a file at earshot's default detail), earshot reached through `scripts/earshot_util.py`, a visible cache, a run with `--ours` on one studio export and one song-led montage, and one earshot helper shared with the sound study's tools.
- [ ] **Stacked-screen reading in `learn_style.py`** (`CR-20261203-creator-study-01-learn-style-stacked-screen`): item 4 first ("can't measure (word timings)" in place of a false 0). The rest needs a test on a stacked reel, and the existing profiles re-run to show their numbers don't move.
- [ ] **Screen-focus pane in `split_stack.py`** (`CR-20261203-creator-study-01-screen-focus`): a pane fit that shows a chosen box of a screen recording whole. Needs a real screen recording, the right 120 px band, a Premiere recipe read back, and the frame rate from the footage. Only if the director wants screen-lesson reels.
- [ ] **Rapid shutter as an opt-in move** (`CR-20261203-creator-study-01-effect-recipes`; the director's pick, 2026-12-03: "Opt-in, after tests"): `burst_slide.py` rendered at 25 and 30 fps, a Premiere route, a pregate span type, and a look through Instagram's re-encode. Then an effect-list row in effects-playbook §D, picked per reel, never a default.
- [ ] **Creator intake in `/learn-style`** (`CR-20261203-creator-study-01-study-creator-skill`; the director's pick, 2026-12-03: "Fold into /learn-style"): one creator's account as a source, outliers first, with the study's reader notes and the tools that pass their fixes (`download_set.py` needs a host allow-list). No new session type. Every download is still asked for each time.
- [ ] **Apple Log route** (`CR-20261203-creator-study-01-log-route-shooting-guide`; the director says Blackmagic Cam offers it, 2026-12-03): waits on one short log clip from them (a face, day and night). Then `ingest_report.py`, the conversion-LUT route (CLAUDE.md §2.5) and the camera check, before the shooting guide changes.
- **Screen-lesson reels: not now** (the director, 2026-12-03; `CR-20261203-creator-study-01-screen-tutorial-profile`). The screen-focus pane and the stacked-screen reading above stay at the back of the queue.
- **Not adding crash zoom or subject flash**: not built or tested, and both overlap moves already on the effect list.

## From the skill-usage audit (2026-12-05, `studio/reviews/skill-usage-audit-2026-12-05.md`)

- [x] **`Style:` line in the brief template** (done v0.24.1): seven profiles are approved and `SKILL.md` Phase 2 says the brief names one, but `projects/_template/brief.md` has no line for it. The newest brief names none. The line takes a profile, or "none fits" with the reason.
- [x] **Voice-route line in the brief template** (done v0.24.1, as `Voice source`): recorded, the director's own, designed or consented, with the engine and its licence. `vo_render.py` asks for it; the brief doesn't.
- [x] **Delivery line in the brief template** (done v0.24.1): Instagram 9:16 by default. Anything else waits on the 16:9 decision below.
- [x] **`caption_lint.py` in the pregate** (done v0.24.1: `--text` / `--subs`, row `caption_lint`, `scripts/tests/test_pregate_text.py`). Still open: no reel has passed the pregate with `--text` on its own export, the safe zone is 1080×1920 only, and a reel with text and no list gets SKIP, not FAIL.
- [ ] **Word check in `vo_render.py`**: transcribe each take and compare it with its line, and fail a take that lost words. On the newest reel the engine dropped most of a line (15 words came out as 4) and the script reported a clean render. Needs a Hindi line and an English line in its test, and a tolerance for Hinglish spellings.
- [ ] **Decide `CR-20261204-shadi-embarrassment-photo-story-16x9-ltx`** (open): a 16:9 screen delivery (sequence, title-safe zone, `verify_render.py --profile screen`, the 9:16 assumptions in `caption_lint.py`, `storyboard.py`, `preview_edl.py` and the pregate); LTX for reel sessions (who may open a generation window, a shared runner in `scripts/`, a section in `motion-and-ai.md`); the photo-story playbook once the reel is approved.
- [ ] **One bar for voice consent** (the director decides): the rule says "written consent" and not what proof is enough. The pilot holds posting until the voice owner confirms from his own account; the newest reel accepted typed names on the director's word. Then say in `voicestudio-fit` how a document is recorded, since VoiceStudio's own field takes only spoken audio.
- [ ] **A natural, expressive generated voice**: the pilot is on hold for it and the newest reel's clone drew the same note. Test VoxCPM2 (a model download: the director's OK first), and write down what makes a good clone reference (a clean voice note, not a stage recording: 1.58× slower, fails on lines of 1.5 s or less).
- [ ] **Shared radio-edit tool**: both voice reels wrote their own (`voice-led-pilot/tools/radio_edit.py`, `shadi-embarrassment/tools/radio_edit.py`). Compare the two, then decide whether `music_gaps.py` grows or a new script lands. With it, say whether the voice-led order is still one pilot (CLAUDE.md §0).
- [ ] **Music search**: `sfx_fetch.py search` was borrowed to find licensed songs. Either name that use in its help and in effects-playbook §F, or add a music mode with the licence file it writes.
- [ ] **An EDL for a reel built from rendered pages**: `sound_plan.py`, `storyboard.py` and `preview_edl.py` read only the studio's shot EDL. Wait for the newest reel's own EDL v1 before deciding.
- [ ] **Hinglish transcription**: with the language on auto, Whisper read a Hinglish take as English and garbled it, and the Hindi pass was worse. Measure both passes on two Hinglish takes before `subs_translate.py` or the transcript check in `caption_lint.py` is trusted on one.
- [ ] **Prove the unproven tools on the next reels** (audit §4 D): `pause_map.py`, `graphic_blocks.py`, `subs_translate.py`, `split_stack.py`, `wipe_compare.py`, `double_exposure.py`, `text_behind.py --card`, `sound_plan.py` with `fused_check.py`, and a full `caption_lint.py` run. First chance: the review wipe at the Diwali v11 Checkpoint 2. Each first use reports in a CR.
- [ ] **`photo_prints.py`**: no reel has used it, and the one reel that shows photos as prints built its own pages. Ask that reel's retro why, then fix the tool or drop it from the story-montage playbook.
- [ ] **Re-run the scan** (`projects/_hqtest/tools/skill_usage_scan.py`) after each finished reel, and update the audit's tables.

## From the LTX identity test (2026-12-06, `studio/reviews/ltx-cinema-repos-2026-12-05.md` §6)

- [x] **The identity route as a brief option** (done v0.25.0): `scripts/ltx_identity.py`, `motion-and-ai.md` §3, `scripts/tests/test_ltx_identity.py`. A real photo of real people, faces held by an edge control clip; faces come alive, no actions; a turn of up to 6°.
- [ ] **Tests a reel shouldn't have to run first** (each needs Premiere closed and about 8 minutes a run):
  - full-size portrait (704×1280, 73 frames): only a 384×640, 1 s run exists;
  - a push-in and a pan built into the control clip, and a turn past 6° (the script refuses them until tested);
  - a second photo and a third seed, so `check`'s lines (faces 0.90 / 0.80, brightness 15 %, frozen under 0.40) rest on more than one photo;
  - an action bigger than a smile, from a pose or depth control clip made from a real moving clip. Checked 2026-12-08: the MLX port makes no control clips itself; Depth Anything V2 Small (ONNX, already on disk in two reel folders) ran at 0.10 s a frame with the studio's onnxruntime, so a depth clip needs no download; no pose estimator is installed (Swift is, so Apple's built-in body pose could be tried). A start still of the person in the clip's first pose is still needed, and LTX can't draw one;
  - the reel's other failures: a face the photo hides, a small source picture, art on a wall;
  - the fused adapter mode, `--single-stage` and the denser edge map.
- [ ] **Waits on the director** (`CR-20261205-shadi-embarrassment-ltx-real-people`): the prompt rules for plain image-to-video of real people (proposal 1; HQ hasn't tested them), and promoting the reel's retime and plate/type helpers (proposal 3).
- [ ] **Still not adopted:** plain LTX image-to-video and extends in a reel session (`CR-20261204-shadi-embarrassment-photo-story-16x9-ltx`, item 3, answered for the identity route only). The director's verdict on LTX at large is open.
- [ ] **The all-AI pilot (v0.26.0, started 2026-12-08):** one reel made wholly of LTX shots from the director's own photos, helmet on, music only (`motion-and-ai.md` §3, "The all-AI pilot"). Its retro decides whether the flow spreads. It needs from HQ, when the director asks: the push-in and pan test above (its reference moves on slow drifts, and `control` builds only a turn), and a look at how `check` and the pregate's camera check read a reel with no faces and no camera clips.
- [ ] **First use reports back:** the first reel on the route puts its `check` numbers in a change request, and HQ re-reads the lines. The check isn't a pregate row: its sheet goes to the reviewer by hand.

## Known gaps
- Music-montage runs on CLAUDE.md §4c rules, which haven't been tested in Premiere yet. The first pilot validates them.
- The guard hook was installed 2026-10-16. Its deny path hasn't been confirmed from a real reel session yet. The first pilot should hit it once, on purpose.
