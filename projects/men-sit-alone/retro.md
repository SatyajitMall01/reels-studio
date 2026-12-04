# Retro — written by the editor at the end of the reel

| Field | Value |
|---|---|
| Reel | men-sit-alone ("Men and their obsession with sitting alone": men who sit alone in Kolkata and Bengaluru, to "Jiya Lage Na"), pilot |
| Reel type | music-montage, playbook cinematic-montage with overrides (25 fps, full 9:16, AI close-ups and characters labelled, 4K master + 1080 Instagram file) |
| Arch version | 0.12.0 at start, 0.12.1 adopted 2026-11-25; the studio was at 0.13.0 at approval |
| Rounds to approval | 2026-11-15 → 11-29. Interview 11-15, then the transition pipeline research (11-22). **Checkpoint 1** p1 → p2 approved 11-23. Premiere v2/v2b, then back to previews: p3, p3b, p4, p4b–d. **Round 5 ran 24 offline previews (p5 → p5x)** on realism, depth, colour and the ending; p5x approved 11-29 ("Nice"). Premiere 4K: v5 (review FAIL on the end fade → PASS), v5b on the director's notes after his 4K test (review FAIL ×2: chai grain, eye boil, eye softness → PASS), v5b approved; then v5c (the hero's face, a sharpened IG file; PASS). **v5c + package approved 11-29**; cover A picked from four designed options. 25 review reports, several with re-checks. Not posted yet (posting when the director asks) |
| Final runtime | 30.09 s, 13 shots: 6 the director's own (bookseller, bus stop, C087 phone, priest, vendor, the long-exposure hero); 6 AI (bench, eye insert, jetty silhouette, night portrait, the old man and his eyes, the old man made from his real frames); 1 Pexels stock (chai, 100 fps true slow motion). 2160×3840 25p master, graded in Premiere (Lumetri + ASC CDL per clip, masked face Lumetri on three shots, the second reference look as a .cube on V3). AI spend: 373 Higgsfield credits (57 ledger entries), plus earlier OpenRouter drafts |

## What worked (keep doing)
- **A numeric model of Lumetri** (49 chart renders, `tools/calib_chart.py`, `tools/calib_fit.py`).
  - Per-shot values solved by least squares (`tools/fit_v1_grade.py`) reproduced the approved preview in Premiere at 0.3–0.9/255 per shot, and the master landed within about 0.5/255 of the prediction.
  - Every later grade change was a re-solve and a 15–22 s export, not a slider hunt.
- **Settling everything on offline previews.** Pace, picks, framing, realism and even the reference look were settled on `preview_edl.py` renders before Premiere was touched. The 4K build then needed no picture changes, only grade notes.
- **The reviewer on a different model (Fable)** caught what the pregate passed:
  - the end fade stopping at 82 % black (linear compositing);
  - the hero's mask spilling onto the shutter;
  - the look capping whites at cream;
  - the eye insert going soft and ghosted after the blink;
  - a one-off 3 px line across the reel (p5g);
  - a face-only change that render_diff called "no change" (v5c).
- **Free, local replacements for paid steps:**
  - macOS Vision person mattes (`tools/person_matte.swift`) instead of a credit per matte;
  - Depth Anything V2 (`tools/depth_lens.py`) for real depth of field;
  - `ig_sim.py` to test a delivery choice without posting.
- **Real before AI when the director says "fake".** p5u–p5w swapped AI for Pexels stock (chai) and rebuilt the old man from his own frames. The director's notes about fakeness stopped after that.
- **Showing trials before committing a creative call:**
  - hero face crops at five settings (Tint alone painted a pink patch; the numbers alone would have shipped it);
  - cover options judged in the 3:4 grid crop;
  - the eye still matched to the reel's skin, softness and noise before animating.
- **A duplicate sequence per version** (v5 → v5b → v5c). Every round had a rollback, and the pixel diff proved v5c touched only the hero's head.

## Friction (from the friction log, ranked by time lost)
| # | Phase | What happened | Workaround | Time lost |
|---|---|---|---|---|
| 1 | Round 5 previews | 24 previews (p5 → p5x): AI shots read fake, Topaz read as AI, per-subject relights read as patches, row-based blur read unnatural, the hero "floated", the bookseller's blur, the final shot's depth and crispness | Real/stock over AI, even grade per shot, local depth lens, depth-ordered long-exposure composite | ~2 days |
| 2 | Phase 4 (Premiere grade) | No numeric model of Lumetri; custom looks only through the Look dropdown (full-screen control, Ctrl+→ to Premiere's Space); masks invisible to script | Chart calibration; the editor drove the UI; masks drawn by hand with the Ellipse Mask Tool | ~4 h |
| 3 | v5b eye insert | Face close-up generated before the director's "only the eyes" (1 Kling run wasted); the eye blinked at half speed, boiled (probe 0.61), then the temporal fix blurred it | Still matched to the reel, 2× blink, centre-weighted mean only on still frames | ~3 h, 3 review loops, 8.75 credits |
| 4 | Phase 7b | Real shots drifted 60–130 px at the 9:16 crop inside "clean windows" | Per-frame Position keys (`tools/stab_keys.py`), homography lock on C087 | ~2 h |
| 5 | Phase 7b | Pregate withheld the sheets and strips on designed-span FAILs; false FAILs on the 16:9 window, holds and the look | `--look --allow`, typed `--designed` spans, sheets by hand, `window_check.py` | ~1.5 h |
| 6 | Phase 7 | The Cinematic bake nearly doubled noise (C083 0.41 → 0.78) | Sharp camera files on locked shots | ~1 h |
| 7 | Phase 2 | No Pexels key; Higgsfield `get_cost` schema error | Pexels pages in Chrome; priced from the ledger | ~45 min |
| 8 | Phase 7 | End fade only 82 % black (linear compositing + off-scale ProRes alpha) | Opaque black clip, Opacity keys 1 − w^2.4 | ~40 min |
| 9 | v5c | render_diff missed a face-only change; the 4K IG test wasn't public, so it couldn't be measured | Masters compared by hand; IG tiers simulated, sharpened 1080 file | ~30 min |

## Change the studio (each one becomes a CR)
| # | Change | File / section | CR id |
|---|---|---|---|
| 1 | Transition-montage playbook; AI as a transition tool | playbooks/, motion-and-ai.md | CR-20261122-men-sit-alone-transition-pipeline-4k |
| 2 | Smooth the Cinematic bake's disparity; warn on added noise | scripts/cine_bake.py, effects-playbook §B | CR-20261123-men-sit-alone-cine-bake-noise |
| 3 | A picture-window field for every check; rotation in camera_fidelity | EDL/map, pregate, frame_scan, camera_fidelity, render_diff | CR-20261123-men-sit-alone-letterbox-checks |
| 4 | Promote lock-off keys; steadiness measured at the crop; pregate writes sheets on designed-span FAILs | scripts/, motion_holds.py, pregate.py | CR-20261124-men-sit-alone-lockoff-keys |
| 5 | Row/column line check in the pregate | pregate.py / frame_scan.py | CR-20261125-men-sit-alone-row-line-check |
| 6 | Local depth lens; no skin-keyed relights on real footage; portrait prompt notes | scripts/, effects-playbook §A/§B, film-emulation-prompts | CR-20261126-men-sit-alone-depth-lens-even-grade |
| 7 | Scopes in the pregate; measured shot-matching spine | scripts/scopes.py, effects-playbook §A2 | CR-20261126-men-sit-alone-premiere-grade-method |
| 8 | Lumetri numeric table; solve-then-verify grading; masks and effect order; masked-face tint note | premiere-mcp-reality.md, effects-playbook §A1/§A2 | CR-20261129-men-sit-alone-lumetri-calibration |
| 9 | render_diff sees local changes; sharpened 1080 IG delivery; ig_sim | scripts/render_diff.py, encode_master.py, instagram-served-check.md | CR-20261129-men-sit-alone-render-diff-local-and-ig-sharpen |
| 10 | An AI insert must be matched to the reel (clarity, noise, colour, scale) on a sheet beside its neighbours before animation, and scoped by the director's words first ("only the eyes") | motion-and-ai.md §3, film-emulation-prompts | CR-20261129-men-sit-alone-ai-insert-fit |
| 11 | Benchmark the review gate on the director's past catches (recall per defect class); a depth-consistency probe for post depth blur; "same distance, same softness" in the reviewer's checklist; depth from the lens, and remove objects that fight it when regenerating | studio/review-bench/, pregate.py, reel-reviewer.md, effects-playbook §B, motion-and-ai.md §3 | CR-20261130-men-sit-alone-review-gate-benchmark |

## Director's notes pattern
What the director asked for in more than one round. These are likely candidates for new defaults.
- **"Looks fake / AI":** AI faces, the Topaz look, synthetic blur, relit subjects, the first eye insert. He accepts AI when it is built from his real frames or matched to the reel's grain and softness, and prefers real stock to a generated shot.
- **Uniform colour across shots:**
  - "fix colour grading please";
  - "different frames need to look similar";
  - AI shots read higher contrast, and blue frames made faces dull.
  
  He wants one reel-wide look matched per shot, with brown faces kept bright and warm.
- **Reference looks by link:** a first colour reference, then a second reference ("these effects and colours wherever they match"). Measure the reference's frames and match per shot; don't pick a preset.
- **Depth and crispness:** real lens-like depth, not row blur; sharp subjects. No upscaling (no Topaz).
- **Faces readable:** lift faces, but evenly (masks only where they don't show); skin brown, not olive, orange or pink.
- **Test on Instagram before trusting a file** (the 4K test). Ask for the test link so it can be measured.

## Tool reality check
Premiere MCP tools that failed, behaved unexpectedly or needed a different name than the docs say.
- **Lumetri:**
  - `TrackItem.components` lists effects newest-first but renders them in add order. A script that finds "the second Lumetri" by list position writes the wrong instance.
  - Masks (Premiere 26 Tools-panel Ellipse Mask Tool) aren't visible to ExtendScript.
  - The Look dropdown's Browse… needs the app in front.
- **Rendering and export:**
  - `exportAsMediaDirect` with "Match Source - Apple ProRes 422" exported a 4K master **with audio** in 15–22 s.
  - QE `exportFramePNG` renders the full composite (V3 look and V5 included) at sequence size, and was reliable in loops of 6–49 settings.
  - Composite in linear colour is on by default in 4K sequences: alpha overlays composite in linear light.
- **Media:** `ProjectItem.changeMediaPath(path, true)` swaps a clip's media and keeps its effects (safe only when the item is used by one sequence).
- **Sequences:** `Sequence.clone()` names the copy "<name> Copy". It needs renaming and `openSequence` before QE tools reach it. Masks and effects carry over.
- **Outside Premiere:**
  - ffprobe 8 prints a `stream_group` line first on ProRes/H.264 with a data track; parse the first line only.
  - Higgsfield `generate_video` with `get_cost: true` fails on an output-schema error; real submissions work.

## Addendum (2026-11-30, after posting): the gate missed the bench blur
- **What happened:**
  - The director found the bench shot's depth blur unnatural in the posted reel. The tree behind him stayed sharp (top leaves kept 0.75 of their detail) while the lawn at its base was blurred to 0.13.
  - The reviewer had looked at exactly this shot in p5o and passed it, putting the odd top edge down to Kling.
  - The director let it go: no repost.
- **Lesson:** the gate has never been measured against what the director catches. The same class (synthetic depth, AI look) got past it at least twice in this reel: the bookseller after the p5n PASS, and the bench.
- **The director's two asks, for every reel from now on:**
  - better benchmarking of the review gate;
  - when regenerating, remove the objects that cause the problem: "we can remove objects from videos … the tree could have been removed".
- **Filed:** CR-20261130-men-sit-alone-review-gate-benchmark (row 11).

