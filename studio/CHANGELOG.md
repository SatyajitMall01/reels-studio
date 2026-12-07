# Studio Changelog

## 0.26.0 — 2026-12-08

**One pilot reel may be made wholly of AI shots: the all-AI pilot, with local LTX from the director's own photos.** (minor, safe mid-reel: nothing changes for any other reel.)

**Why.** The director asked on 2026-12-08 for a complete AI reel and chose, in HQ's question rounds: the director as the only character, helmet on with the face never seen; each shot started from one of the director's own real photos; local LTX only, free; music only; one reel by another creator as the style to follow. The AI-shot rules cap a reel at 4 generated shots and 24 s, under 25 % of the runtime and never two in a row, as the last step of the bad-footage ladder, so a reel session could not have made it.

**What changed.**
- `motion-and-ai.md` §3, a new block, "The all-AI pilot": for one pilot reel (`Flow: all-ai (pilot)`), the ladder, the 4 shots and 24 s caps, the 25 % share and "never two in a row" are lifted. It may use only the v0.25.0 identity route, from the director's own photos, with no paid generation. A time budget (shots × up to 3 seeds × 8 minutes) is approved at Checkpoint 1 in place of a money cap. Everything else stays: each shot in the brief as "AI-generated", the director's yes on each clip, at most 3 seeds, never proof, the AI label at posting.
- The same block says what a reference reel may give (the pattern only: its frames are never a control clip), and that a slow push or pan is made in the edit, because `control` builds only a turn of up to 6°.
- `CLAUDE.md` §0, the skill's Phase 0 "Flow" line and the `project.md` template's Flow row name the pilot.
- `studio/BACKLOG.md`: the pilot, what it needs from HQ, and what HQ checked on copying movement from a clip (a depth clip needs no download; no pose estimator is installed; a start still is still missing).

**Tested.** Nothing new was run: this is a rule for one pilot. It rests on the identity route as tested for v0.25.0 (one photo, 1280×704, 73 frames, two seeds).

**Not tested.** A whole reel on the route; a subject with no face in view; a push, pan or drift built into the control clip; full-size portrait; how the pregate's camera check reads a reel with no camera clips. The pilot's friction log, change requests and retro report them.

## 0.25.0 — 2026-12-06

**A real photo of real people can be brought to life on this Mac with the faces held: a brief option, `scripts/ltx_identity.py`.** (minor, safe mid-reel: nothing changes for a reel that doesn't pick it.)

**Why.** The newest reel animated 19 real photos with LTX from the first frame alone, and eight needed a retake because faces drifted (`CR-20261205-shadi-embarrassment-ltx-real-people`). HQ's research found the fix already in the MLX port on this Mac: an edge control clip made from the photo, plus Lightricks' Union Control adapter (`studio/reviews/ltx-cinema-repos-2026-12-05.md`). The director approved the 0.65 GB download and a test on one photo, saw the result, and said "Yes, add it".

**What the test showed** (review §6; one photo, three men seen from above, 1280×704, 73 frames):
- Face match against the photo: 0.94–0.99 with the route, against 0.44–0.51 in the reel's accepted retake and 0.08–0.14 in its first try.
- A 6° camera turn built into the control clip held all three faces with flat brightness. The same turn asked for in the prompt had lost a face in 0.6 s.
- The price is action. The men smile and laugh in place; nobody waves or leans, though the prompt asked.
- A still control clip is seed luck: one seed's brightness fell 35 % in its last half second, the other gave a nearly frozen photo.
- Half strength is no fix: brightness pumps and the lines are lost.

**What changed:**
- `scripts/ltx_identity.py` (new), three commands:
  - `control --photo <photo> -o <folder> [--turn <deg>] [--size WxH] [--frames N]`: writes `first.png`, `plate.mp4` (the photo with the move, no AI), `control.mp4` (its edges) and a sheet. It refuses a size that isn't a multiple of 32, a frame count that isn't 8k+1, a turn past 6°, a tinted control clip and an almost empty one. The grey step sits before the edge filter, because ffmpeg 9 otherwise draws green lines on green.
  - `run --dir <folder> --prompt "…" [--seed 7] [--dry-run]`: runs the port's `ic-lora` with the adapter at 1.0, unfused (the port's notes: a 4-bit pack loses most of a fused adapter), offline. It refuses while Premiere is open or another LTX run is going, names any missing install, stops at a time cap, strips the sound LTX adds, and writes a `.json` sidecar with the "AI-generated" label. It has no strength switch.
  - `check --dir <folder> --boxes "<one box per face>"`: each face against the plate (PASS at a mean of 0.90 and a lowest of 0.80, else REVIEW), brightness (WARN past 15 % of its start, with the frame), life under a still control (WARN under 0.40 frame motion), edge hold, and a sheet of 100 % crops. The lines are read off the one test photo.
- `scripts/tests/test_ltx_identity.py` (new): 19 cases on a made photo. It needs no LTX and no real photo.
- `.claude/skills/cinematic-reel/motion-and-ai.md` §3: a new block, "A photo of real people brought to life", with when to use it, what it gives, the six steps, what is and isn't tested, the licence, and the rules that still apply. The ladder's step 5 names it. It is the only LTX route in the studio: plain LTX image-to-video and extends stay not adopted.
- CLAUDE.md §5 (one line), `SKILL.md` Phase 2 (the brief's generated-shots row), `docs/GUIDE.md` §13 and its script table, and the PDF.
- `CR-20261205-shadi-embarrassment-ltx-real-people`: partly done, with HQ's decision. `CR-20261204-shadi-embarrassment-photo-story-16x9-ltx`: a note on its item 3; it stays open. `studio/BACKLOG.md`: a new section with what is left.
- `studio/reviews/ltx-cinema-repos-2026-12-05.md` (new): the research and the test. `projects/_hqtest/tools/ltx_identity_20261205.sh` and `ltx_identity_check.py` (new): the test's own runner and measure, kept as its record.

**Tested.**
- `scripts/tests/test_ltx_identity.py`: 19 of 19. The refusals refuse; a still and a turning control build with the right frame counts, white lines on black and no black corner; the dry run prints the command; a clip that keeps the photo passes, a frozen one gets the life WARN, a clip that dims at the end gets the brightness WARN with its frame, and a face that changes reads REVIEW while the other still passes.
- `control` on the test photo, against the control clips the test ran with: 99 % of the lines sit within 2 px, still and turning (98.6 % on the turn's last frame; the test's own plate over-turned by about a quarter of a degree, the script's ends on 6°).
- `check` on the test's five clips gives the review's numbers: the two good recipe clips and the turning clip PASS on faces; seed 11 gets the brightness WARN at frame 67 (2.79 s); seed 7 gets the life WARN (0.26); half strength gets the brightness WARN; the reel's retake reads REVIEW (0.44–0.51).
- `run`, end to end, once: a 384×640 portrait crop of the same photo, 25 frames, seed 7, in 62 s at a 15.7 GB peak. The clip is silent H.264, the sidecar carries the label, and `check` read the one face at 0.98 with steady brightness and the life WARN.

**Not tested.**
- **No full-length run went through the new script.** The five full clips were made by the test's own runner, which calls the same command with the same settings.
- **Full-size portrait** (704×1280, 73 frames): only the small run above. A full-frame vertical shot is a first use.
- **Any move but a turn of up to 6°.** A push-in, a pan and a bigger turn are refused by the script until HQ tests them.
- **A second photo, a third seed.** The `check` lines rest on one photo.
- **An action bigger than a smile, a hidden face, a small source picture, wall art, the fused adapter mode.**
- **No reel has used the route.** The first one reports its `check` numbers in a change request. The check isn't a pregate row.

## 0.24.1 — 2026-12-05

**Wiring: the brief template now asks for the voice source, the style profile and the delivery, and the pregate reads the reel's on-screen text.** (patch, safe mid-reel: a pregate run without `--text` or `--subs` gains one SKIP row and nothing else in it changes. The template lines reach new briefs only.)

**Why.** The skill-usage audit (`studio/reviews/skill-usage-audit-2026-12-05.md`) found pieces that were built and that nothing asked for. Seven style profiles are approved, and the brief template had no `Style:` line, so the newest brief names none. `vo_render.py` asks whose voice it is, and the brief never recorded it. A 16:9 reel had no line to say so. `caption_lint.py` had never run in full on a reel, because only the editor's memory called it. The director said "Yes, fix wiring".

**What changed:**
- `projects/_template/brief.md`, three lines in §1:
  - **Voice source:** on camera, a recorded voiceover, a generated one (the director's own voice, a designed voice, or a person with written consent and where the record is kept, with the engine and its licence), or none;
  - **Style:** the approved profile the reel aims at and any row it breaks on purpose, or "none fits" with the reason;
  - **Delivery:** an Instagram Reel at 1080×1920 by default. Anything else is an override with a change request, because the checks assume 9:16.
- `scripts/pregate.py`, a new row `caption_lint` (step 3d):
  - `--text <items.json>` and `--subs <subtitles>` take the files `caption_lint.py` read before the overlay render, with `--transcript`, `--names` and `--poem-lines` passed through. The report goes to `text/` in the pregate folder.
  - A FAIL finding fails the pregate. `--allow-text <item id>` is for a FAIL that `project.md` says stands: it then reads WARN. An allowance that matches no FAIL also reads WARN, so a stale one can't hide the next FAIL.
  - Without a text list the row reads SKIP and says to pass one when the reel shows captions, cards or titles.
- `scripts/tests/test_pregate_text.py` (new): 12 cases on made text.
- Rule text: CLAUDE.md §5 (the text check and the pregate list), `SKILL.md` Phase 5 step 5, `review-gate.md` steps 2 and 3, `reel-reviewer.md` (the reviewer gets `text/caption_lint.md`, and reports a SKIP on a reel that has text), `docs/GUIDE.md` and its PDF.
- `studio/reviews/skill-usage-audit-2026-12-05.md` (new) and `projects/_hqtest/tools/skill_usage_scan.py` (new): the audit and the scan it was read from. `studio/BACKLOG.md` has its 15 items; four are done here.

**Tested.**
- `scripts/tests/test_pregate_text.py`: ALL PASS. A clean list passes; a card too fast to read, a card in the bottom band and a misspelled name fail; an allowed FAIL, a long caption line and a stale allowance read WARN; an allowance on another item doesn't cover the FAIL; a missing file reads "didn't run"; subtitles in frames are read; the pass-through flags are refused without a text list, before any output.
- A real export (`men-sit-alone` v2b `_IG`, 30 s, 25 fps), old pregate against new with the same arguments: `PREGATE.md` differs by the one SKIP row, and `scan.json`, `motion.json`, `quality.json` and `shots.json` are byte-identical. That export fails its frame scan in both, as it did in the reel.
- The same export with a real reel's subtitles file (29 lines): the row reads PASS, and `PREGATE.md` tells the reviewer to read `text/caption_lint.md`.
- A second real subtitles file (18 lines) straight through `caption_lint.py`: 1 FAIL (7 words in 1.16 s) and 3 WARN (five-word lines). That reel is finished and isn't touched; it shows the check finds real things.

**Not built yet.**
- **No reel has passed the pregate with `--text` on its own export.** The first one reports in a change request.
- **The safe zone is still 1080×1920 only.** A 16:9 reel leaves `box` out, so its title-safe zone is checked by eye. This waits on the open 16:9 change request.
- **The pregate can't tell that a reel has text.** A reel with captions and no `--text` gets SKIP, not FAIL. The reviewer is told to report it.
- **Nothing checks the three new brief lines.** The goldfish review reads the brief and may flag an empty one; no script does.
- The other 11 audit items are open in `studio/BACKLOG.md`: the word check in `vo_render.py`, the 16:9 and LTX change request, one bar for voice consent, the tools not yet proven on a reel.

## 0.24.0 — 2026-12-04

**Cut-in sound: on a music-led reel the brief can now have each sound effect placed and levelled against the song, with a pregate check for effects that sit on the song's own hit.** (minor, safe mid-reel: off unless a brief turns it on. A reel with no fused cue gets the same pregate rows and exit code as before, and no reel in flight uses it.)

**Why.** The director asked for sound effects cut into the music, not laid on top of it, and picked the cut-in mix over the shipped one on two A/Bs of puja-night-2, with a music drop-out and without one. The sound study built the tools; HQ sent them back three times before promoting them.

**What changed:**
- `scripts/sound_plan.py` (new). `run --cues analysis/sound_cues_v<N>.json -o <folder> --cues-out analysis/sfx_cues_v<N>.json` reads the reel's EDL and a cue file written from the approved effect list. It puts each effect on the music's own attack, tunes a boom to the song, sets its level against the song at that moment, drops repeats inside a bar, and plans a drop-out before a big hit when the music is baked in. It writes `PLAN.md`, the processed sounds and the pregate's cue list. `--mode ig-audio` plans for a reel whose song Instagram adds at upload.
- `scripts/fused_check.py` (new). An effect on the song's own hit can't be found by its waveform. The check takes the plan's mix without that hit away from the export, and what is left must be the planned sound, on its frame and at its level.
- `scripts/sfx_sync.py`: a cue marked fused is reported FUSED and counts toward no FAIL, WARN or exit code. Its decode now seeks after `-i`: before, an audio-only AAC file lost its first 1,024 samples and an MP3 could land up to 50 ms off.
- `scripts/pregate.py`: when a cue is FUSED, `fused_check.py` runs and gets its own row. A fused cue the plan carries no check for fails.
- Rules: CLAUDE.md §3 (the A2 default stays; the plan's levels when the brief turns cut-in sound on), §4c and the opening list (a planned drop-out is a designed move, not ducking), §5; SKILL.md Phase 6; effects-playbook §0 and §F ("Cut in": six rules, how to run it, a drop-out row); the cinematic-montage playbook; the brief template's Sound line; the review gate and the guide.
- `scripts/tests/test_sound_plan.py` (new; the first test in `scripts/tests/`).

**Tested.**
- HQ, from `scripts/`: the tool's test passes at 23.976, 25, 29.97 and 30 fps; `sfx_sync.py` on the shipped puja export still reads 14 of 14; puja planned from its cue file gives 10 effects, 8 found and 2 fused, and `fused_check.py` passes both (+6.3 dB at the climax, on its frame).
- Build agent, in a sandbox copy: pregate output on the shipped export byte-identical before and after; 16 of 16 broken mixes read as intended through the pregate's own function (a boom 1 to 5 frames late, a tone in its place, removed and doubled all FAIL; the whole mix 20 ms late passes with the offset reported; a silent file and another song WARN); a bad cue id and wrong-typed values are refused with one plain message; the decode fix exact on WAV, .m4a, MP3 and MP4.
- Review agents, twice, before the patch: the earlier faults reproduced and then gone (a hit at 0 s falling to −40 dB, stacked drop-outs, tracebacks, a cue id writing outside the output folder, a late boom passing).

**Not built yet.**
- Nothing has been placed in Premiere from a sound plan, and no whole pregate has passed end to end with a fused cue on a real export. The first music-led reel to turn cut-in sound on is a pilot and files a CR.
- The levels and the drop-out's size are first values, from the director's 42 saved music-led references and one reel. The director heard 16 s of one reel, with A always first; the hook wasn't in it.
- Natural sound or a hand-added effect under a fused hit hasn't been tried: the fused check should warn, not pass.
- `sfx_sync.py` skips any cue whose path contains "guide", fused ones too.

## 0.23.3 — 2026-12-03

**The director picked cut-in sound on two A/Bs; the sound study's follow-up change request is accepted in part and lands with the tool.** (patch, safe mid-reel: one sentence in effects-playbook §F brought up to date. No level, rule or tool changes, and no reel in flight is affected.)

**Why.** v0.23.1 queued the cut-in rules until the director had heard a fair A/B. The study session rebuilt the A/B from the shipped export and made a second with the song untouched, as an Instagram-audio reel needs. The director picked the cut-in mix on both. The study then filed `CR-20261203-sound-study-rules-settlement` to settle the five rule conflicts HQ had listed.

**What changed:**
- effects-playbook §F: the note from v0.23.1 no longer says the cut-in rules wait for the director's ear. It records the verdict, and that today's levels stand until the planning tool and its pregate check are in `scripts/`.
- The settlement change request is decided: items 2, 5 and 6 accepted as wording, items 1, 3 and 4 accepted in substance but blocked on the tool. The three earlier sound change requests each carry an update line.
- `studio/BACKLOG.md`: the sound section lists what must pass before the tool, the fused check and the wording land together as one minor version.

**Tested.**
- Review agent, from the audio: each A/B's A side matches the shipped export (correlation 0.9995); B's music is untouched in the Instagram-audio version, and `sfx_sync` finds 5 of 5 effects there; +3.9 dB, +0.47 frame and n 439 re-derive; `test_sound_plan.py` passes 42 of 42 at 25 fps.
- HQ: each half's loudness re-measured (−14.1 and −14.0 LUFS; −14.1 and −14.1); `scripts/sfx_sync.py` line 72, the tool's constants and "0 of 107 studio EDLs carry an effect kind" checked in the files.
- **A correction to 0.23.1:** the shipped climax boom reads +7.5 dB in its band against a like-for-like mix, not +11.4, and the offset comes from frame snapping plus the AAC export's 21.33 ms delay, not a one-frame slip.

**Not built yet.**
- `sound_plan.py` and the fused-cue check are not in `scripts/`, so a cut-in reel can't pass the pregate today. The review found new faults: a hit at 0 s falls to −40 dB, drop-outs stack, no studio EDL can be read, and the test fails off 25 fps. The study session has a second fix list.
- Nothing has been placed in Premiere from a sound plan. The first music-led reel after the tool lands pilots it.
- HQ didn't hear the director's verdicts. They were given in the study's chat and are recorded in its write-up.
- The A/Bs don't cover the hook, and A always played first.

## 0.23.2 — 2026-12-03

**The creator study's merge request reviewed: one public-repo rule added to `/learn-style`, and its nine change requests queued, parked on a question for the director, or rejected in part.** (patch, safe mid-reel: one line under "Never" in the learn-style skill. No reel rule, level or tool changes, and no reel in flight is affected.)

**Why.** The director asked for a parallel chat to learn from one creator's account and send its proposal to HQ. `projects/creator-study-01/STUDY.md` arrived with ten tools, a proposed skill and nine change requests. A review agent went through the tools and the claims; HQ spot-checked them.

**What changed:**
- `/learn-style` "Never": no creator's handle, reel shortcode or link, or quoted words from a reel in a tracked file, and view and follower counts rounded so they don't point at one account. The study followed this rule; it wasn't written down anywhere.
- Nine change requests decided:
  - queued as builds: the scopes sheet, the grade stopping check (behind it; three of its sentences rejected as written), sound rows for style profiles, the stacked-screen reading in `learn_style.py`, the screen-focus pane;
  - waiting on one question each for the director: a screen-lesson profile, a log shooting route, the rapid-shutter move, creator studies as a standing route;
  - rejected: crash zoom and subject flash (not built, and they overlap moves already on the effect list).
- `studio/BACKLOG.md` has a new section for them.
- Nothing from the study is in `scripts/`, the playbooks or the shooting guide.

**Tested.**
- A hygiene scan of the 21 files that would be tracked (the write-up, the proposed skill, ten tools, nine change requests), by the review agent. HQ re-ran the handle search: 0 hits.
- HQ checks:
  - the scopes CR's "camera plates" are stock clips, processed plates and an AI-made insert (`projects/men-sit-alone/analysis/map_v5c.json`);
  - `sound_rows.py` hard-codes the earshot path, and earshot's default detail tags exactly 20 events in each of the 49 files, which caps the events-a-minute row;
  - `split_stack.py` has one pane fit, `cover`;
  - the rapid-shutter preview exists: 1080×1920, 24 fps, 1.75 s.
- One review claim didn't hold and was left out: `scripts/ae_roundtrip.py` has no parade scope (the word there is After Effects' name for a layer's effects group).

**Not built yet.**
- Nothing from the study has been tried on the director's camera footage or in Premiere, and no reel was watched at speed or heard by a person.
- No pattern is shown to move views: one creator, with time mixed in.
- The write-up and two change requests still carry a few quoted fragments and figures that point at the account. The study session has been asked to round or drop them before any commit.
- The four questions for the director. (Answered later the same day: screen-lesson reels "Not now"; Apple Log is offered on their phone, so the log route waits on a test clip; rapid shutter "Opt-in, after tests"; creator studies "Fold into /learn-style". Recorded in the four change requests and `studio/BACKLOG.md`; no rule or tool changed. Three older questions were answered too: the local LTX tests run once the director has quit Premiere; poem cut timing (0.4 s against 0.7 s after a line) is shown both ways on the next poem reel before the profile changes; stock photo → animate stays case by case, with no standing route.)

## 0.23.1 — 2026-12-03

**The sound study's merge request reviewed: one measured note added to the sound-effects rules, and its three change requests queued.** (patch, safe mid-reel: one check step in effects-playbook §F. No level, rule or tool changes, and no reel in flight is affected.)

**Why.** The director asked for a separate chat to work out how sound effects get cut into a music-led reel with the music, not laid on top, and to send its proposal to HQ. `projects/sound-study-01/STUDY.md` arrived with four tools and three change requests. A review agent re-derived the numbers and ran the tools; HQ re-ran the key check.

**What changed:**
- effects-playbook §F: in a music-led reel, check first whether the music already hits at the picture event, with two measured facts from the director's 42 saved music-led references (a cut on a strong music hit 53 % of the time against 42 % by chance; 16 of 42 pull the music out for about a quarter of a second before a hit). Whether an effect also goes there stays the brief's call.
- Three change requests decided: the cut-in rules partly done (this note) and the rest queued; `sound_plan.py` and the fused-cue check queued as builds. `studio/BACKLOG.md` has a new section for them.
- The "Real SFX" skill is not added (nothing was installed). Openverse and earshot were already in the studio.

**Tested.**
- The reference numbers, re-derived by the review agent: 111 references, 42 music-led, 827 cuts, 53.1 % against 42.5 %; drop-outs in 16 of 42 reels (59, median 0.27 s).
- The study's `fused_check.py`, run by HQ on the real `puja-night-2_v6d_mix` export and on the study's two rebuilt mixes: the climax boom reads +11.4 dB in its band on the real export, −1.8 dB on the "on top" rebuild and +4.1 dB on the cut-in mix. `sfx_sync.py` passes 14 of 14 effects on the real export.
- `test_sound_plan.py`: 26 of 26 pass (review agent).

**Not built yet.**
- Nobody has heard the cut-in mix. The study's A/B isn't a fair test yet: its "on top" side is a rebuild that buries the climax boom the shipped mix carries. The study session has been asked to rebuild that side from the real export.
- The cut-in rules, `sound_plan.py` in `scripts/` and the fused-cue check wait on that A/B, the director's verdict and the fixes listed in the three change requests.
- The creator study's nine change requests are still under review.

## 0.23.0 — 2026-12-03

**The change-request pass: 18 CRs closed, an `ig-silent` file check, a `slowmo` pregate span, Bengali and Hindi type in the small graphics tools, and the director's three decisions recorded.** (minor, safe mid-reel: new optional checks and wording that records what reels already found. One side effect needs care: after the FriBiDi install, type re-rendered from a reel's own tool can come out up to about 5 % narrower; see "Reels affected".)

**Why.** 36 change requests were open. HQ triaged them (2 already done, 13 small fixes, 18 builds, 2 for the director, 1 rejected) and ran the fixes as three parallel lanes, each checked by HQ before it was applied. The director answered three questions on 2026-12-03.

**What changed:**
- **File check.** `verify_render.py --profile ig-silent`: an `_IG` file with the guide muted must hold exactly one audio track (AAC, 48 kHz, stereo) and be silent (true peak under −80 dBTP); no loudness row. `pregate.py --profile` passes it through. CLAUDE.md §4c and §5, `SKILL.md` and `review-gate.md` name it.
- **Pregate.** A `slowmo` designed-span type that allows the `frozen` flag only.
- **After Effects.** `ae_roundtrip.py` takes `"ease": 0` as linear time-remap keys; the default stays 75. **Not yet run in After Effects.**
- **Type.** `graphic_blocks.py` shapes Devanagari and Bengali lines (they need `--font`; no letter-spacing; right-to-left and other Indic scripts are still refused). `split_stack.py` shapes a Bengali or Hindi caption on the seam. `render_type_cards.py` and `text_behind.py` name the plain layout they always had. CLAUDE.md §5 says so.
- **Rules from reels** (wording only): the audio's Instagram page is checked in Phase 1; Creative Intensity is set by render, not from the preview's blend %; a clip is trimmed to the frames the reel plays, plus 2-frame handles, before Warp analyses it; the night grade's Blacks value (−3 to −5, by render); "Share or Schedule" and a "Before Share or Schedule" section in the posting notes; fitting an AI insert to its neighbours; the first use of the `film-emulation-prompts` skill; the guide copy is one continuous stretch of the audio (CLAUDE.md §4c).
- **Premiere reality doc**: 145 → 198 lines, from three reels' notes (ExtendScript, Warp by script, Lumetri calibration). Every new row is marked "reported" with its reel, because HQ did not re-test it in Premiere; where reels disagree the doc says so.
- **Template.** `projects/_template/renders/stills/`.
- **Change requests.** 15 closed with a decision in this pass and 3 on status alone (2 already done, 1 rejected as a default). 18 builds stay open, each with a backlog line.
- **The director's decisions.** Transition-led reels: an opt-in `transition-montage` playbook at 1080×1920, AI from stills only, today's caps (queued; 4K, clip uploads and higher caps not approved). A light sharpen for Instagram: offered per reel as a second upload file, never a default (queued). Bengali and Hindi type: install FriBiDi and test (done, below).
- **Backlog.** A new section holds every leftover from this pass.

**Tested.**
- `ig-silent`: 11 real files under `mix` and `ig-quiet` give the same result on the old and the new script. 5 of 5 real muted `_IG` files pass; 6 of 6 files with sound fail. Made-up files: a leftover 60 or 70 dB down fails; 80 or 90 dB down and 1-LSB noise pass; no track, mono, 44.1 kHz, two tracks and AC-3 fail.
- `slowmo`: Diwali v8 with `17.04-20.56:slowmo` returns 0, and 1 without it; a blur dip or black inside the span still fails.
- `"ease": 0`: arithmetic and a mock only.
- Type, by eye and not by a native reader: `graphic_blocks.py` shapes Bengali (Tiro Bangla) and Hindi (Kalam Bold, Kohinoor Devanagari), mixed Latin and Bengali works, and a Latin strap is pixel-identical to its v0.20 render. `split_stack.py` shapes a Bengali and a Hindi caption.
- FriBiDi 1.0.18 (`brew install fribidi`, the director's OK): Pillow 12.3.0 then reports raqm, fribidi and harfbuzz.

**Reels affected.**
- `could-not-go-home-diwali` (at Checkpoint 2): nothing approved is re-opened. Its `_IG` file now has a profile it passes. Its saved After Effects job with `ease 0` would render linear keys if re-run. If the reel re-renders approved type from a tool in its own folder, that tool pins `layout_engine=ImageFont.Layout.BASIC` first, or the type can come out up to about 5 % narrower (measured at 96 px: DIN Condensed Bold 449 → 435, Helvetica 965 → 913).
- `my-reel`: one saved After Effects job carries `ease 0`, as above.
- Every reel folder: 74 tools there call `ImageFont.truetype` without naming a layout. HQ doesn't edit them.

**Not built yet.**
- The `transition-montage` playbook and the per-reel sharpened upload file.
- `photo` and `hold` span types; a dead-stall floor inside a `slowmo` span (the quality probe drops cadence and flicker flags inside any designed span); `framemix` on `timewarp`.
- The pregate doesn't read the brief to choose `ig-silent`; a muted export that isn't digital silence is untested.
- Warp: the clip-sized-sequence step, the two compare tools and the black-frame flag (CR proposals 2–5).
- Nothing in the reality doc's new rows was re-tested in Premiere.
- Shaped type: no letter-spacing, centred on the Latin cap height, not read by a native reader. `docs/GUIDE.md`, its PDFs, `setup.sh` and `README.md` don't mention any of this yet.
- Two study sessions (a creator study and a sound study) sent change requests on 2026-12-03; they are under review and not part of this version.

## 0.22.0 — 2026-12-03

**A pause map and cut-by-phrase planner: `scripts/pause_map.py` reads a voice's pauses from the sound and offers one cut in each line pause.** (minor, safe mid-reel: a new optional planning tool. Nothing in the pregate changes, no rule or approved profile changes, and no reel in flight is affected; the voice-led pilot is the natural first user.)

**Why.** Gaps G2 and G12 of the "Reel Concepts" breakdown; the director said "Yes, build" on 2026-12-03. Since v0.15 a poem, a letter or slow narration keeps the voice's pauses and the cuts land inside them (CLAUDE.md §4b), but the editor had no tool to find them: Whisper's word times run into each other and show few real gaps.

**What changed:**
- `scripts/pause_map.py` (new): `<voice or video> -o <folder> [--fps N] [--transcript <words> | --lines <file>] [--mode auto|energy|vad] [--min-pause 0.25] [--line-pause 0.5] [--cut-after 0.4] [--min-shot 1.6] [--max-shot 4.4] [--end S]`.
  - It finds speech and pauses from the sound. `energy` reads the level (a clean voice). `vad` uses speech detection (a voice over music). `auto` finds the pauses with speech detection, measures how far under the voice they sit, and picks `energy` at 34 dB or more.
  - A pause of 0.5 s or longer is a line pause; a shorter one is free. Each line pause gets one cut, 0.4 s after the line ends, on a frame and inside the pause. A pause is left uncut when the cut would make a shot under 1.6 s.
  - It writes `pause_map.json`, `pause_map.md`, `pause_map.png` (waveform, pauses, cuts) and `edl_skeleton.json` (each shot's times and words; the clips are picked after).
  - It warns on a shot over 4.4 s with no pause to split at, a first cut after 4 s, a hold after the last line outside the spoken-poem profile's range, and written lines that don't match the phrases found.
- `CLAUDE.md` §5 names the tool and §4b points to it. `SKILL.md` Phase 2 gets step 3c, before the EDL is written.
- `studio/BACKLOG.md`: the planner is marked built; two new lines (sound-based pauses in `learn_style.py`; `check_tool_names.sh` false positives).

**Tested.**
- The voice-led pilot's clean voice (23.6 s, six lines placed at 0.20, 3.71, 6.80, 10.14, 13.76 and 17.77 s): `energy` and `auto` give 6 shots with cuts at 3.32, 6.28, 9.84, 12.96 and 16.76 s, each before the next line starts. `auto` chose `energy` (the pauses sit 52 dB under the voice). `vad` gives 7 shots, with one more cut at 15.12 s.
- The 22 spoken-poem references (voice over music), run by an agent that didn't write the tool: `auto` picks `vad` on 22 of 22 (their pauses sit 3–21 dB under the voice). The references' own cuts fall inside a `vad` pause 65 % of the time against 33 % by chance, and inside a word-gap pause 15 % against 14 %. `energy` finds almost no pause under music.
- A separate code review found three bugs: the default end rounded to under the last phrase, a silent file read as speech, and a cut on the pause's edge at 23.976 and 29.97 fps. All three are fixed and re-run on made-up files, and on 60,000 random pauses at seven frame rates, with no cut on or outside an edge.
- `--lines` with a matching, a mismatched and an empty file, and `--transcript` on one reference, behave as written.

**Not built yet.**
- Under music, speech detection can take a sung vocal for speech or a music-only gap for a pause; nobody checked this by eye. It finds no pause in continuous loud sound (one reference), and it can't help when a reel cuts faster than the voice pauses (one reference).
- Measured from the sound, the references cut a median 0.70 s after a line ends and hold a median of 8 line pauses a reel. The approved spoken-poem profile says 0.3–0.5 s and about 5. The profile is unchanged; the difference goes to the director.
- `learn_style.py` still measures pauses from word gaps (G12's second half, in the backlog).
- One clean voice was tested. `--lines` was tested with lines that weren't that take's exact words, so only its handling is covered. No reel has used the tool, and it isn't in the pregate.

## 0.21.1 — 2026-12-01

**A double-exposure cover has its contrast restored by default.** (patch, safe mid-reel: only `double_exposure.py still` changes, and no reel in flight uses it.)

**Why.** The director compared the plain 50/50 mix with the contrast-restored one on the men-sit-alone sample and picked contrast restored as the standard for covers (2026-12-01). The plain mix lifts blacks and dims highlights, which goes flat at grid-thumbnail size.

**What changed:**
- `scripts/double_exposure.py still`: `--levels` is on by default; `--no-levels` gives the plain mix. `sheet` and `clip` are unchanged: a held double exposure or a dissolve inside a reel still shows the plain mix, as Premiere does.
- `CLAUDE.md` §5 and `SKILL.md` (the posting package's cover line) say so.

**Tested** on men-sit-alone v5c (A at 21.8 s, B at 24.6 s). With no flag: levels from 20.1–167.6 to 5.9–223.3, gain 1.474, blend luma p02/p50/p98 8.4 / 130.0 / 222.8, pixel-identical to v0.21.0's `--levels` sample. With `--no-levels`: 20.1 / 104.2 / 167.6, pixel-identical to v0.21.0's plain sample. With `--levels` written out: identical to the default. The script compiles.

**Not changed or not tested.** `sheet` still shows candidate pairs as the plain mix, so a pair picked there looks punchier on the cover. The restore is skipped when the blend's own range is under 8 of 255; that case has no test on real footage. No cover with type has been made from a double exposure yet.

## 0.21.0 — 2026-12-01

**Double exposure: a shared tool for covers, a held double exposure and a long dissolve, with two rows in effects-playbook §D.** (minor, safe mid-reel: a new script and two new menu rows. No rule changes for a reel in flight, and neither reel in flight has a dissolve on its effect list.)

**Why.** On 2026-12-01 the director paused the review-wipe sample near its end and wrote that the "transition effect" was amazing and should be used in covers and other reels. The frame isn't from the wipe tool. It is men-sit-alone v5c's own day → night Cross Dissolve (effect list row 2, 10 frames at 23.38 s) caught half-way: the day hero shot and the night portrait at about 50/50. At 10 frames (0.4 s) the look passes too fast to see in motion.

**What changed:**
- `scripts/double_exposure.py` (new), at 1080×1920, local, no network:
  - `still --a SRC[@S] --b SRC[@S] -o out.png [--mode mix|screen|lighten] [--weight W] [--linear] [--levels]`: one blended frame with no type, a sheet with Instagram's 3:4 grid crop marked, and a JSON sidecar (sources, times, mode, luma of both sources and the blend). `--levels` stretches the blend back to the sources' own black and white points; it is a cover option, off by default.
  - `sheet`: a labelled grid of candidate pairs, up to 16.
  - `clip --hold W | --dissolve N [--ease]`: ProRes 422 HQ without audio, an H.264 phone preview, and a sidecar with a Premiere recipe worded from the reality doc.
- `effects-playbook.md` §D: two rows, **Long dissolve** (20–40 frames; 10 or under reads as a soft cut) and **Double exposure, held** (1–3 s, from the effect list, counted toward §0's guide of two designed moves or fewer, steady shots, pair picked on the sheet).
- `CLAUDE.md` §5: one line for the tool. `projects/_template/brief.md`: the effect-list example names both. `SKILL.md` (posting package): a designed cover may be a double exposure of two graded frames from the export.

**Tested** on men-sit-alone v5c's export (25 fps), day hero + night portrait:
- `still`, A 21.8 s + B 24.6 s, mix 0.5: luma p02/p50/p98 of 255 is A 15/113/223, B 6/70/206, blend 20/104/168 (milky). With `--levels`: 8/130/223, gain 1.47, 0.44 % of pixels at black, none at white.
- `sheet`: 3 × 3 pairs (A at 21.2, 21.8 and 22.2 s against B at 23.8, 24.6 and 25.4 s). The row with A at 21.8 s reads cleanest by eye.
- `clip --dissolve 30` (50 frames): first frame against A alone differs by 0.52 of 255, last against B alone by 0.42, frame 24's fitted weight is 0.483 (designed 0.483). `clip --hold 0.5` (48 frames): fitted weight 0.50 on frames 0, 24 and 47. Both are ProRes 422 HQ, 1080×1920, 25 fps, TV range, BT.709 tags, no audio.
- Failures: a missing source exits 1 (re-run by HQ). The build subagent reported exit 1 for a time past the end and exit 2 for a weight of 1.5, for `--hold` with `--dissolve`, and for a 20-cell grid; HQ didn't re-run those three.
- On this pair `mix` reads best; the build subagent found `screen` and `lighten` lose the night face.

**Not built or not tested yet.**
- Both Premiere routes: the QE Cross Dissolve at 20–40 frames, and a held mix (the reality doc has no verified way to set a static opacity by script). The baked hold mixes camera files before correction, so its two shots share one primary correction.
- 10-bit, variable-frame-rate, rotated and 29.97 fps sources. Zoom, shift, image sources and `--ease` ran on synthetic files only.
- A shared cover step that sets type on the plate, and the pregate with a held double exposure in the map.
- `--dissolve N` mixes N−1 frames when the clip's frame count minus N is odd.

## 0.20.0 — 2026-12-01

**Eight of the nine picked blocks are built, each as an option a brief has to name: graphic blocks, the seam caption on a stacked layout, a card behind the subject, translated subtitles and the review wipe.** (minor, safe mid-reel: no default changed, `text_behind.py --text` works as before, nothing is wired into the pregate, and no reel in flight uses any of them.)

**Why.** The director picked B1, B2, B3, B6, B7, B8, B10, B11 and B12 from the pass-3 list on 2026-12-01 (`studio/reviews/ai-saved-pass3-2026-11-30.md` §4) and said to build them.

**What changed:**
- `scripts/graphic_blocks.py` (new; B3, B6, B7, B8): `chapter-bar` (a bar, an "n / N" pill or dots), `font-swap`, `inset`, `strap`, `lower-third`, `callout` and `count-up`. Each renders ProRes 4444 alpha for V5, a still and a sidecar that `caption_lint.py` reads. It exits 2 and writes nothing when a block leaves the safe zone, when a count-up has no `--source`, or when the text isn't Latin.
- `scripts/split_stack.py` (new; B2): a top/bottom stacked layout with one caption line on the seam. It writes a preview, the seam plate as alpha, a still with the Instagram bands shaded, and the Premiere recipe for each pane. Seam at 42–60 % of height.
- `scripts/text_behind.py` (B12): `--card <png>` puts a card behind the subject, with `--card-x`, `--card-y`, `--card-scale` and `--card-fade`. Exactly one of `--text` and `--card`.
- `scripts/subs_translate.py` (new; B10): `draft` (the cached large-v3 with `task="translate"`, offline, or the editor's own `--lines`), `review`, `approve --director-read` and `export`. The export is refused until the approval matches the exact text, and runs `caption_lint.py`.
- `scripts/wipe_compare.py` (new; B11): each shot's camera file, at the export's own framing and ungraded, against the export under a moving wipe line; `--hold` parks the line and `--split-still` writes a still a shot. It reuses `camera_fidelity.py`'s matching. A shot with no camera clip or a weak match is skipped and listed.
- Rules and pointers: `CLAUDE.md` §5 (four tool lines and `--card`), `effects-playbook.md` §E (what each block is for and its limits), `motion-and-ai.md` §2 (`--card`), `SKILL.md` (the graphics step), `review-gate.md` (the wipe at Checkpoint 2), `projects/_template/brief.md` (the blocks line and the effect-list example) and `creator-explainer.md` (the blocks as options, and the caption height trial).

**Tested.**
- Graphic blocks: 19 sample renders at 25 fps on a night test frame. HQ's own render had its alpha box equal to the sidecar's box, and four refusals (outside the safe zone, a count-up without a source) exited 2 with nothing written. `caption_lint.py` read six sidecars and passed.
- Stacked layout: the Premiere recipe rebuilt in ffmpeg differs from the preview by a mean of 3.4 of 255. A seam outside 0.42–0.60, a two-line caption and a plate outside the safe zone each exit 2.
- Card behind: on a seated man against a wall, the head and hands sit in front of the card. A pipe bracket beside the head also stays in front, and hair edges are soft on a pale card. The builder reports the `--text` path gives the same bytes as before; HQ didn't re-run that.
- Translated subtitles: on the director's 44.6 s Hindi take, large-v3 loaded offline in about 3 s and translated in about 20 s: 31 lines of 2–4 words, 1.8–4.8 words a second, lint pass. HQ ran the gate itself: export before approval 2, approval without `--director-read` 2, approval 0, export 0, export after a text edit 2. **Of 5 lines judged, 3 were wrong** (past made present, a wish made a statement, a dropped "only"), and the flags missed the tense errors.
- Review wipe: on men-sit-alone v5c (six shots asked for; 11.0 s out, H.264 High, 1080×1920, at the export's 25 fps) five shots matched at NCC 0.96–0.99 with a timing residual of 0 frames, one of them a 24→25 fps conformed clip. The stock shot, the only slowed one, was skipped at NCC 0.13, so slow motion is untested. On diwali v11e's boxed window (`--window 0,606,1080,608 --hold --audio`) two night shots matched at only NCC 0.50 and 0.55, and the end card was skipped as having no camera clip. HQ read both reports, rendered one shot itself (exit 0, 39 frames; on the still the picture runs unbroken through the line) and ran three failures: a missing map, an unknown shot name and a run where every shot is skipped each exit 1 with no video written. The builder's own check puts each side within 0.7–1.8 of 255 of its source; HQ didn't re-run that.

**Not built yet.** B1, the caption height trial, waits for a talking-head reel. No block has been placed in Premiere on a real reel. Bengali and Devanagari text in `graphic_blocks.py`. A check of tense and mood for the machine translation. A letterboxed fit for the stacked layout. None of the new tools is in the pregate.

## 0.19.0 — 2026-12-01

**A film-performance reel that the brief names a long take may hold its first cut to 9 s, or not cut at all; the film-performance style profile is approved.** (minor, safe mid-reel: only a reel whose brief names a long take is touched, and no reel in flight is a film-performance reel.)

**Why.** The director kept all ten rules of the film-performance profile (14 of their saved "Reel Concepts" reels) on 2026-12-01. Rule 3 needed a real choice against §4a's first cut by 4 s: the references hold the opening as one shot, with movement by 0.5–1 s and the first hard cut at 2–9 s (9 of 14 don't cut before 3 s, and 6 of 14 are one setup or long takes). The director picked "long take, brief-named".

**What changed:**
- `CLAUDE.md` §4a: a film-performance reel (the brief's `Style`) that the brief names a long take may hold its first cut to 9 s, or not cut at all when it is one take, with movement in the shot by 1 s. Every other reel keeps the first cut by 4 s.
- `projects/_template/brief.md` (`Visual move`): the place where a brief names the long take.
- `studio/styles/film-performance/STYLE.md` (git-ignored): approved with all ten rules. Reference habits that break a studio rule are named as not adopted: known songs baked into the export, subtitles in the bottom band and lines of 10–12 words, landscape and 4:3 files, and designed moves and graded looks as a default.
- `studio/BACKLOG.md`: a first-cut check is listed as not built.

**Tested.** Nothing to run: no script reads the first-cut rule. The edited rule lines and the profile's rules block were read back.

**Not built yet.** No script checks an export's first cut against §4a, for any kind of reel. No film-performance reel has been made with the profile.

**Also on 2026-12-01 (no rule file changed, no version).** The layout and graphics list of the "AI" folder's third pass (B1–B12) went to the director. Picked as brief options, never defaults: a caption-height trial (B1), the seam caption (B2), the chapter bar (B3), font-swap emphasis (B6), inset, strap and callout blocks (B7), the count-up stat card (B8), the translated subtitle lane (B10), the review wipe (B11) and a card behind the subject (B12). Dropped: the call-to-action end card (B4). None is built yet; the builds are queued in `studio/BACKLOG.md`.

## 0.18.0 — 2026-12-01

**A held text card may carry 7–15 words on 2–3 lines of up to 6 words, and a text-card reel may be one held shot; the text-card style profile is approved.** (minor, safe mid-reel: the lint adds warnings only for cards on screen 9 s or longer, the lint isn't in the pregate, and no reel in flight is a text-card reel.)

**Why.** The director kept all ten rules of the text-card profile (11 of their saved "Reel Concepts" reels) on 2026-12-01. Rule 2 needed a real choice against the 2–4 words-a-line rule: the references hold 7–15 words on 2–3 lines for 9–14 s, at most 1.6 words a second, so a line runs to 5–6 words. The director picked "up to 6 words a line". Rule 4 (one held shot) meets §4a's first cut by 4 s, so §4a now names the case.

**What changed:**
- `CLAUDE.md` §3 (V5): a held text card, on screen 9 s or longer at no more than 1.6 words a second, may carry 7–15 words on 2–3 lines of up to 6 words. Captions and titles keep 2–4 words a line.
- `CLAUDE.md` §4a: a text-card reel, where one held card is the reel, may be a single held shot with its motion inside the shot.
- `scripts/caption_lint.py`: a card on screen 9 s or longer is checked as a held text card. It warns on a line over 6 words, or on more than 15 words in all. Cards under 9 s are not checked for line length, as before. The reading-rate check is unchanged (a card fails above 4 words a second).
- `CLAUDE.md` §5, `effects-playbook.md` (the captions line) and `projects/_template/brief.md` (`On-screen text`) point to the rule.
- `studio/styles/text-card/STYLE.md` (git-ignored): approved with all ten rules. Reference habits that break a studio rule are named as not adopted: designed moves and graded looks as a default, a library song baked into the export, and 16:9, 4:3 and sideways files.

**Tested.** `caption_lint.py` on a five-item sample: a held card of 15 words on three lines of up to 6 passes; a 7-word line on a held card warns; 17 words on a held card warns; a 3 s card with a 7-word line is not checked; a 5-word caption line warns as before. The script compiles.

**Not built yet.** The lint doesn't check a held card's 1.6 words a second on its own (with the 15-word limit it would only catch 15 words held under 9.4 s), and it doesn't count the card's lines. It isn't in the pregate. No text-card reel has been made with the profile.

## 0.17.1 — 2026-12-01
**A loop is a named ending the brief can ask for, and the place-montage style is approved with all ten rules** (patch, safe mid-reel: the default ending is unchanged, a held last shot or a cut to black; no reel in flight asks for a loop).

**Why.** The director kept all ten place-montage rules (18 of their saved reels) and chose, for rule 10, "Hold, or loop if asked": 7 of 18 references hold the last shot, 6 of 18 loop. `CLAUDE.md` §4a named an end card and a fade as the endings a brief can ask for, and a loop was not named, so a brief had no line to ask for one.

**What changed:**
- `CLAUDE.md` §4a: "An end card, a fade or a loop (the last shot flows back into the first) only when the brief asks for one".
- `projects/_template/brief.md`, the `Ending` line: a loop added as an option, only when the director asks for one.
- `studio/styles/place-montage/STYLE.md` (git-ignored): approved 2026-12-01. Reference habits that break a studio rule are named as not adopted: a library song baked into the export (the guide-copy route of §4c stands), landscape and sideways delivery files, and graded looks as a default.
- `studio/styles/craft-lesson/STYLE.md` (git-ignored): approved 2026-12-01 with all ten rules, and no rule file changed for it. The director kept the studio's tight speech cut for lessons (§4b); captions stay 2–4 words a line, labels stay out of the top 220 px, and the comment-keyword ask is not adopted.
- `studio/styles/ride-film/STYLE.md` (git-ignored): approved 2026-12-01 with all ten rules, and no rule file changed for it. The director kept the studio's framing by the footage (effects-playbook §B): the boxed 16:9 frame is offered first on landscape ride footage, full frame first on vertical.
- `studio/BACKLOG.md`: a stacked top/bottom layout added to the boxed-picture presets item.
- `studio/reviews/reel-concepts-breakdown-2026-11-30.md`: the answers recorded.

**Tested.** Text only: every replacement matched once in a dry run before it was written, and the changed lines were read back.

**Not built yet.** No script checks a loop (that the last frames match the first, and that the music joins); the reviewer judges it by eye on the end strip. `storyboard.py` and `preview_edl.py` have no loop preview.

## 0.17.0 — 2026-12-01
**A poem, a letter or slow narration may carry each spoken line as one subtitle line of 3–8 words, and the spoken-poem style is approved with all ten rules** (minor, safe mid-reel: only a reel whose brief says `Voice pacing: poem / letter / slow narration` can use the longer line, and every other reel keeps 2–4 words a line. could-not-go-home-diwali is not affected. voice-led-pilot may use it if its brief names that pacing).

**Why.** The director's answer on 2026-12-01 to the spoken-poem round. 18 of the 22 poem reels in their "Reel Concepts" collection show each spoken line as one line of 3–8 words, and the studio's 2–4 word line would break a poem's line in two. A style profile can't override a studio rule, so the line length was asked as its own question, and the director chose the exception (`studio/reviews/reel-concepts-breakdown-2026-11-30.md`). The other nine rules were asked in three groups, each with an "all of these" choice. They kept all of them.

**What changed:**
- **`CLAUDE.md` §3 (V5 row)**: the exception, keyed to the brief's `Voice pacing`. The safe zone is unchanged: the references' subtitle position at 85–96 % of the height is not adopted, and poem subtitles sit at 67–83 %.
- **`scripts/caption_lint.py --poem-lines`**: a caption line WARNs above 8 words in place of 4, and a caption of more than one line WARNs. The reading-rate limits are unchanged. `--max-line-words` still overrides the limit.
- **Pointers**: effects-playbook §E (captions), skill Phase 5 step 5, the brief template's `Voice pacing` line, and the lint's line in `CLAUDE.md` §5.
- **`studio/styles/spoken-poem/STYLE.md`** (git-ignored): `Status: approved 2026-12-01`, ten rules. Rules 2, 3, 5 and 10 point to the studio rules they match (§4a, §4b). Rule 4's first cut stops at the studio's 4 s. Rules 7, 8 and 9 name the reference habits that are not adopted: 16:9 and 4:3 delivery files, graded looks as a default, library songs and peaks above −1 dBTP.
- **Review file and backlog**: the answers recorded; five styles and the pass-3 list B1–B12 still wait for the director.

**Tested.** `caption_lint.py` on a four-caption sample. Without the flag, lines of 6, 9 and 5 words WARN. With `--poem-lines`, the 6-word line passes, the 9-word line WARNs, and a two-line caption WARNs as "a poem subtitle is one line". The report names the mode. Exit 0 in both runs (WARN only).

**Not built yet.** No script reads the brief's `Voice pacing` to turn the flag on: the editor passes it. The lint is still not in the pregate. A lower limit (a line under 3 words) is not flagged.

## 0.16.0 — 2026-12-01
**Every reel now ends plain by default: the last shot held or a cut to black, with an end card or a fade only when the brief asks. The city-portrait style is approved with all ten rules** (minor, safe mid-reel: an approved brief's ending stands, and a reel takes the new default at its next brief. could-not-go-home-diwali, at Checkpoint 2 on v11e, keeps the ending its brief has. voice-led-pilot hasn't planned its pictures yet, so its brief takes the new default).

**Why.** 0.15.0 recorded plain endings (X4) as not adopted and seven city-portrait rules as dropped. That was a misreading: the director had ticked one box per question. Asked again on 2026-12-01, with an "all of these" choice in each group, they kept every rule and adopted X4. The evidence is the same study: the director's saved "Reel Concepts" reels hold their last shot or go to black, with no end cards (`studio/reviews/reel-concepts-breakdown-2026-11-30.md`, finding 8).

**What changed:**
- **Ending (X4), `CLAUDE.md` §4a.** New rule for all reels: the last shot held, or a cut to black. An end card or a fade only when the brief asks for one.
- **Pointers to it.** `effects-playbook.md` §E and skill Phase 2: music-montage type defaults to a title only (it was a title and an end card). `cinematic-montage` playbook: a title only, and the dip to black at the end is the brief's pick. `story-montage` playbook: the thank-you card and the fade to black at the end only when the brief asks.
- **Brief template.** A new `Ending` line (the last shot held · a cut to black · a dip to black · an end card), and the effect-list default names the plain ending.
- **`studio/styles/city-portrait/STYLE.md`** (git-ignored): approved with all ten rules. Rules 6, 7 and 8 keep the part that agrees with the studio (hard cuts at real speed; night by practical light with no grain; one title at 18–22 % of the height). The references' zoom-blurs and flashes, graded looks and type in the top 10 % are named as not adopted.
- **`/learn-style` §4.** Rule rounds are asked in groups of two or three, each with an "all of these" choice, and what is dropped is read back before it's written.
- The 0.15.0 entry and the study's answers block carry correction notes.

**Tested.** Text only: no script changed. A search of the rule files finds no place that still makes an end card or a dip to black the default. The pregate's `end-card` span type stays, for briefs that ask for one. No reel has ended under the new rule yet.

**Not built yet.** No script checks that an export has no end card when its brief has none; the reviewer judges the ending against the brief. The other six style profiles and the pass-3 list B1–B12 wait for the director.

## 0.15.0 — 2026-12-01
**The director's first decisions from the "Reel Concepts" study are in the rules: poem pauses stay, a boxed picture is a brief option, one named flicker run is allowed, and the hook can hold its first shot** (minor, safe mid-reel: new options and one new pregate span type, and no default changes for a reel already briefed. No reel in flight uses a style profile, a flicker run or a boxed picture; the voice-led pilot may use the pause exception if its brief says so).

**Why.** The director's saved "Reel Concepts" collection (111 reels, `studio/reviews/reel-concepts-breakdown-2026-11-30.md`) differs from the studio's rules in five places. They went to the director as X1–X5 on 2026-11-30. Four were adopted. The fifth, plain endings as a studio default (X4), was not, so endings stay as the brief and the playbook set them. *(Corrected in 0.16.0: the director had ticked one box per question; X4 is adopted.)*

**What changed:**
- **Pauses (X1), `CLAUDE.md` §4b.** A poem, a letter or slow narration keeps the voice's own pauses, and picture cuts land inside them, one shot a phrase. False starts, fillers and repeated takes are still cut. Every other spoken reel keeps the 0.25 s rule. The brief template has a new `Voice pacing` line that says which one applies.
- **Hook (X5), `CLAUDE.md` §4a.** The hook's motion can be movement inside the shot or a line of type coming on, as well as a push-in, flash B-roll or a title card. The first cut may come as late as 4 s when the opening shot is the reel's strongest.
- **Boxed picture (X2), `effects-playbook.md` §B.** The brief may place the picture as a 16:9, 4:3 or square window with the type in the bars, on any footage. Vertical footage still defaults to full frame, and the director picks per reel. `CLAUDE.md` §3 (V1 row), skill Phase 2 and the brief template's Framing line point to it.
- **Flicker run (X3), `effects-playbook.md` §0 and §D.** A burst of hard cuts with shots of 0.13–0.4 s is a designed move: at most one per reel, after 3 s, day footage only, named on the effect list. The default stays none.
- **`scripts/pregate.py`:** a new designed-span type, `flicker-run` (allows `luma_jump`, `white`, `blur_dip`). Two runs, or a run that starts before 3 s, are refused with a message. `review-gate.md` names the type. That the run sits on day footage isn't checked by script; the reviewer judges it.
- **`studio/styles/city-portrait/STYLE.md`** (git-ignored): approved by the director with rules 1 (one narrator from 0 s), 5 (cuts in the narrator's pauses) and 9 (captions of 2–4 words). The other seven were dropped, so the studio's own defaults cover them. *(Corrected in 0.16.0: the director kept all ten.)*

**Tested.** `pregate.py` on a 6 s test clip with white flashes at 3–4 s: with `--designed 3-4:flicker-run` the frame scan passes (15 flags, each expected by the span); without the span it fails on the same flags. Two runs, a run at 1 s and an unknown type are each refused. No reel has used a flicker run, a boxed picture or the pause exception yet: the first one reports in a CR.

**Not built yet** (`studio/BACKLOG.md`): storyboard and preview presets for boxed pictures, the pause map and cut-by-phrase planner, a script check for day footage under a flicker run. The other six style profiles wait for the director's keep, change or drop.

## 0.14.4 — 2026-11-30
**The style measure counts cuts inside the picture when a reference sits in black bars** (patch, safe mid-reel: `learn_style.py` only; `teardown.py` and the teardown loop's numbers don't change; no reel in flight uses a style profile).

**Why.** Most of the director's "Reel Concepts" references don't fill 9:16: the picture is a 16:9, 4:3 or square box with black above and below. ffmpeg's scene score is taken over the whole frame, so the bars dilute it and the 0.15 threshold misses real cuts. Tested on 111 references against shot counts ten reader agents made on the frames (18 of those spot-checked by HQ): on the 15 references with a card layout, the whole-frame count was within 20 % of the reader's on 5, and its median error was a factor of 1.8.

**What changed in `scripts/learn_style.py`:**
- **A reference whose picture is a card for more than half its runtime takes its pace from the card's own cuts.** Cuts, cuts per minute, shot lengths, first cut, bursts and the hook rows all use them. The per-reference row marks the pace `(card)`, `report.json` gets `pacing.pace_from`, and the whole-frame numbers stay in `pacing.whole_frame_raw`.
- A one-take card (no cut inside the picture) now reports 0 cuts instead of "pace not measured".
- Split screens are unchanged: a seam's panels over-read (33 against 16 shots on one reference), so they are still shown beside the whole-frame count, never used for it.

**Tested** on the same 111 references: card references within 20 % of the reader's count 5 → 9 of 15, median error factor 1.8 → 1.15, closer on 9 and further on 2 (both are text cards, where a change of type reads as a cut). References without bars: 66 of 92 within 20 % before and after.

**Still open** (BACKLOG): bars without a card layout; type changes counted as cuts; dark footage (one night reference needed a 0.06 threshold); `teardown.py` and `analyze_footage.py` detect on the whole frame too.

## 0.14.3 — 2026-11-30
**The style measure stops mis-reading split screens, cards, first frames and clipped audio** (patch, safe mid-reel: `learn_style.py` only; the teardown loop's numbers don't change).

**Why.** The third pass over the director's "AI" collection (`studio/reviews/ai-saved-pass3-2026-11-30.md`, tool A1) found places where `learn_style.py` wrote a wrong number as if it were measured: a split-screen reference read as 0 cuts; a "first cut" at 0.03 s that is the file's first frame; clipped references pulling the pooled true peak to −0.7 dBTP, above the studio's own −1 limit; cards on black pulling the luma down; flash bursts counted as pace. The "Reel Concepts" study runs it on 111 references next, so these went first.

**What changed in `scripts/learn_style.py`:**
- **Picture layout per reference**, as a share of the runtime: full, card (a shorter picture on black, with its box in % of height), split (with the seam's height) or other.
- **A split or card reference gets each region's changes per minute**, and how much of the time that region's picture moves. A reference whose whole-frame cuts can't be counted says "can't measure", never 0, and is left out of the pooled pace. Its old pacing keys are null and the raw detections stay in `pacing.whole_frame_raw`.
- **A cut before 0.10 s is dropped** (the file's first frame) and listed in `pacing.dropped_start_cuts`. `teardown.measure()` takes `min_cut_s` for this; its default 0 keeps `teardown.py` as it was.
- **Bursts**: 4 or more cuts inside 2 s (a flash montage or an embedded sample). A second pace row counts each burst once.
- **Hook rows**: cuts in the first 7 s, their share of all cuts, the longest hold after the hook.
- **True peak**: references above −1 dBTP are counted and left out of the pooled target. With none left, the profile says to deliver at −1 dBTP.
- **A card on black** has its luma, contrast and saturation marked "not a grade target" and left out of those rows.
- **First visual change stays by eye.** The measured value agreed within 0.5 s with 30 of 48 by-eye readings (62 %), so it is kept per reference as `hook.first_visual_change_s_experimental` and never pooled.
- `.claude/skills/learn-style/SKILL.md` step 2 and `CLAUDE.md` §5 name the new rows.

**Tested** (HQ's own run, after the builder's):
- Six references (5, 10, 12, 26, 29, 42) against the saved baseline: all 39 old report keys are still there. First cut 0.04 → 0.83 s, 0.03 → 9.93 s and 0.03 → 1.9 s, each matching the by-eye reading. The 0-cut split screen now reads "can't measure", split 87 %, seam at 65.8 % (66 by eye). The card reads 92 % card, box 30.3–70.9 % (30–71 by eye). Seams on the other three are within about 3 points of the by-eye reading, except reference 10 (61.7 against 55–60).
- All 49, from the builder's run, its output read by HQ: cuts a minute 20.2 → 20.25 (n 48), first cut 2.2 → 2.53 s, luma 0.42 → 0.45 (n 38), true peak −0.7 dBTP (n 49) → −1.7 (n 12; 37 peak above −1 dBTP, 11 above 0).
- A 16:9 clip with no transcript: transcribed locally, read as 16:9, full 100 %, first cut where the vertical source has it.
- `teardown.py --ref … --ours …`: the same numbers as before.

**Not covered:**
- The thresholds were tuned on these same 49 references. "Reel Concepts" is the first set they haven't seen.
- A filmed monitor or the edge of an inset or card can read as a seam (7 of 49), a soft-edged split can be missed (2 of 49), and one seam read 64 % against 43 % by eye. The layout shares are a first sort; the by-eye Layout row decides.
- A region's changes are counted over the whole runtime, not only while that layout is on screen. Animated changes inside a panel aren't counted.
- Dropping the start cut moves the speech-at-cut rows a little on three references.
- `teardown.py`'s own report still lists a first-frame detection as the first cut (backlog).
- Each reference takes 1.2–1.6× as long to measure.

**Reels in flight.** None affected: no reel has an approved style profile yet.

## 0.14.2 — 2026-11-30
**On-screen text is checked before it is rendered** (patch, safe mid-reel: a new optional check, not in the pregate).

**Why.** Third pass over the director's "AI" collection (`studio/reviews/ai-saved-pass3-2026-11-30.md`, tool A2): captions, cards and titles are rendered to overlays and nothing reads the words again. The references show the faults this lets through: a card with 58 words on screen for 3.5 s, a name spelled two ways, a number on screen that differs from the number spoken.

**What changed:**
- **`scripts/caption_lint.py`** (new, standard library only): reads a JSON list of text items (`id`, `kind` caption / card / title, `text`, `start`, `end`, optional `box`), or with `--subs` the two subtitle files reels keep in `analysis/`. Checks: reading rate, time on screen under 0.4 s, more than 4 words on a caption line, the Instagram safe zone (with a box), caption words not spoken (with `--transcript`), a number that differs from the spoken one, a name one or two letters off a listed name (`--names`), two items at once in the first 3 s. Writes `caption_lint.md` and `.json`; exit 0 PASS or WARN, 1 FAIL, 2 couldn't run.
- **Reading rate is set by kind.** A card or title is read cold: WARN above 3 words a second, FAIL above 4. A caption follows the voice, which runs 3.0–4.3 words a second in the references, so it gets WARN above 5 and FAIL above 6. One limit of 4 for everything failed both shipped reels' speech-synced subtitles.
- **`SKILL.md`** Phase 5 step 5 and **`CLAUDE.md`** §5 name the check.

**Tested.** Built by a subagent, re-run by HQ. A 14-item bad fixture: exit 1, with the 58-word card, the misspelled name, the box in the bottom band, the 6-word line, the 0.32 s item and the hook overlap each reported; a clean fixture: exit 0. With the fixture's transcript: a caption number that differs from the spoken one FAILs, a card number WARNs, unspoken caption words WARN. Rate limits on a 5-item fixture: caption 5.5 words/s WARN, 7.0 FAIL; card 3.5 WARN, 4.5 FAIL; warn above fail: exit 2. Real files, read-only: Goddess `subtitles_v1.json` (29 items) passes; Pujo `subtitles_v17.json` (18 items) fails on one subtitle, 7 words in 1.16 s.

**Not covered.** No rendered overlay is read: the check sees the text and times it is given. The safe zone, names and hook overlap ran on made-up data only. Hindi and Hinglish number words, fractions, and captions in a different script from the speech aren't compared. Not wired into `pregate.py`.

**Reels in flight.** Voice-led pilot: may run it before its caption render; nothing changes if it doesn't.

## 0.14.1 — 2026-11-30
**A depth blur added in post is measured before review; the reviewer checks depth; the gate benchmark is queued** (patch, safe mid-reel: a reel changes only when its shot map names `depth_blur`).

**Why.** CR-20261130 (Men Sit Alone, sent at the director's request): the reel was posted with a sharp tree standing on a blurred lawn, after a gate PASS that read the tree's edge as the AI model's own. The director: "these things have to be kept in mind. The review gate benchmarking has to be better."

**What changed:**
- **`scripts/depth_consistency.py`** (new): compares a blurred clip with its unblurred source, block by block, and fails a thing that keeps more than 2× the sharpness of the ground it stands on (REVIEW when it touches the frame's top or side edge). Writes a JSON, a sharpness map and crops.
- **`scripts/pregate.py`**, step 3c: runs the probe on every shot whose map entry has `depth_blur`, a string (the unblurred source, when `clip` is the blurred clip) or `{"blurred": …, "source": …}` (when `clip` is the camera file). A FAIL or a probe that can't run fails the pregate. Each blurred shot gets a full-rate strip, and the review scope names the depth verdicts. A map without the field behaves as before.
- **`.claude/agents/reel-reviewer.md`:** new inputs (`depth/` files, `depth_<shot>` strips) and a checklist item, "Depth and focus: same distance, same softness".
- **`review-gate.md`:** the `depth_blur` map field; the probe in the pregate's list; a PASS doesn't cover a post depth blur the map doesn't name; a director catch after a PASS is a benchmark case.
- **effects-playbook §B, "Depth blur added in post"**, with a pointer in `motion-and-ai.md` §3: camera depth first, the lens in an AI still's prompt second, a post blur last and only when the probe passes; when a thing fights the depth, regenerate without it and ask the director about the removal in the same question. CLAUDE.md §5 lists the probe in the pregate.
- **`studio/BACKLOG.md`:** the review-gate benchmark (`studio/review-bench/`, `scripts/review_bench.py`), queued.

**Tested** on Men Sit Alone's files (read only):
- the posted bench clip (`dof/03_lens_bg.mp4`): FAIL, 4.5× and 2.6×, run alone and through the full pregate on the posted export `men-sit-alone_v5c_mix.mp4`;
- a second variant (`dof/03_lens.mp4`): FAIL, 6.9–8.2×;
- the version with the tree blurred (`dof/03_dof.mp4`): PASS alone, and through the full pregate with `--look`: overall PASS, a `depth_03_AI_bench` strip, and the scope line "depth-and-focus verdicts needed on 1 blurred shot(s)";
- the unblurred clip against itself: PASS, "no blur found";
- pregate wiring on five hand-made maps: both `depth_blur` forms, a missing source file and a malformed entry (both "didn't run" FAIL rows), and a map without the field (no row, no `depth/` folder).

**Not done:**
- The benchmark and the phone-size crop in the Instagram UI mock (backlog).
- The probe doesn't find things wrongly blurred, and a wrongly sharp thing touching the in-focus subject merges with it. A subject whose feet are hidden behind a nearer blurred thing is untested.
- The bookseller and portrait clips were measured (one FAIL at 3.1× on `01_lens.mp4`), but which file fed each blur isn't confirmed, so they aren't counted as tests.
- The pregate flags for the Men Sit Alone runs were reconstructed by HQ, not taken from the reel's own run.
- No reel has run a full review with the new checklist item yet.

## 0.14.0 — 2026-11-29
**The voice-led flow, opt-in for one pilot reel; VoiceStudio generation tested** (minor, safe mid-reel: only a reel that records `Flow: voice-led (pilot)` changes; every other reel keeps the footage-first flow).

**Why.** The director approved the voice-led pipeline proposal for a first test ("Approve, test it").

**What changed:**
- **`studio/plans/voice-led-pipeline-2026-11-29.md`:** status approved for one pilot. New sections:
  - **Pilot run sheet.** The order is words (⏸ Checkpoint 0), voice (⏸ Checkpoint 0b), radio edit, pictures, then an LTX draft for a missing shot, run by HQ. Then the normal Checkpoint 1 onward, and a retro with fixed measures.
  - **Generation window.** Check memory before any VoiceStudio or LTX run. LTX runs only with Premiere closed, and the director quits Premiere, never a session. One window at a time, announced in `project.md`.
- **Skill Phase 0:** the `Flow` choice. A reel is `footage-first` unless it's the pilot, and a session never opts a reel in by itself. `projects/_template/project.md` gained the `Flow` row, and CLAUDE.md §0 a one-line pointer.
- **`scripts/vo_render.py`:**
  - `--transcribe` maps VoiceStudio's language names to Whisper codes ("Hindi" → `hi`) and runs once per language. It used to pass "English" straight to Whisper, which refused it, and the script still exited 0. A failed transcription now exits with an error.
  - It unloads VoiceStudio's model after every run (`--keep-loaded` to skip). With the model loaded, free memory was 38 %; once it was unloaded, 51 %.

**Tested** (`projects/_hqtest/renders/vo_smoke/`, git-ignored):
- OmniVoice with the bundled Demo Voice rendered 2 lines with Premiere open: English (3.25 s, −19.0 LUFS) and Hindi in Devanagari (2.07 s, −16.7 LUFS). Both peak at −3.0 dBTP.
- The run took 47 s with the model load.
- Whisper read the lines back word for word. One Hindi word came back as जाकता instead of जागता; listen for it at the voice checkpoint.
- Auto-unload works: no models were loaded after the run.

**Not done:**
- VoxCPM2 and Bengali.
- The clone.
- The LTX extend test.
- The pilot reel itself, which starts now in its own session.

## 0.13.0 — 2026-11-29
**Learned from the director's "AI" collection: style profiles, a fresh-eyes plan review, voiceover from VoiceStudio placed in the music's gaps** (minor, safe mid-reel: every addition is opt-in at the next brief; nothing already approved or exported changes).

**Why.** The director: learn the knowledge in the 49 reels saved in "AI", then develop each skill and tool around the studio's own (VoiceStudio, the local video tool) and change how reels are made.
- **How the reels were studied:**
  - All 49 were read in the director's Chrome (read-only), downloaded with their OK (git-ignored) and transcribed locally.
  - Every reel got a note on tools, steps, claims, cost and relevance, with full-resolution frames for repos and commands.
  - The claims that change decisions were checked against primary sources.
- **Knowledge base:** `studio/reviews/ai-saved-knowledge-2026-11-29.md`, with what to build, what to trial and what to skip, and why.

**What changed:**
- **`/learn-style` skill + `scripts/learn_style.py`** (reel 12, "teach Claude your editing style").
  - Measures 5–12 references, picked by outlier ratio (reel 23), into `studio/styles/<profile>/STYLE.md`.
  - The numbers reuse `teardown.py`'s measures: pace, shots, motion, picture, loudness. New speech measures: words per minute, share with speech, first word, words in the first 3 s, pauses, the speech gap at cuts, cuts inside a word. It also records the picture shape after bars.
  - Rows filled by eye from the sheets: layout, captions, type, colour, graphics, voice, music.
  - Tested on 4 explainer references: 213 wpm, 10.5 words in the first 3 s, 0.25 s speech gap at cuts, 38 % of cuts inside a word.
  - `studio/styles/` is git-ignored except its README.
- **`brief-goldfish` agent** (reel 13, "plan with an elephant, review with a goldfish"). Before Checkpoint 1 it reads only the brief, EDL, storyboard, playbook and profile, and lists gaps, contradictions and missed edge cases. Skill Phase 2, step 6.
- **`scripts/vo_render.py`.** The brief's VO line table → VoiceStudio CLI → `audio/vo/<id>.wav` (silence trimmed, 48 kHz mono, peak −3 dBFS) plus `vo_manifest.json`, with optional local word timings.
  - It refuses a voice that isn't `own`, `designed` or `consented: …`, and a non-commercial engine (OmniVoice, CC-BY-NC) on a commercial reel.
  - Rules and dry run tested; the finish step measured −3.0 dBTP. Generation itself isn't tested yet: it waits on swap (Premiere open).
- **`scripts/music_gaps.py`** (reel 10: edit to the music, put dialogue in its gaps). It finds the music's quiet and sparse breaks (−6 dB under the local level, ≥ 0.6 s, edges snapped to `beats.json`) and places VO lines in order, each waiting at most 4 s. Lines that don't fit are marked to duck under the music. Tested on the dum-durga track: it found the two real breaks (17–18.7 s, 59–63 s).
- **Skill (`cinematic-reel/SKILL.md`):**
  - Phase 2: `Style:` from an approved profile; step 3b, generated VO with voice rights, licence, AI label and gap placement; step 6, goldfish review; Remote Control for checkpoints from the phone (never in bypass mode).
  - Phase 5: the caption grouping rule (never split a name, a number and its unit, a verb and its particle, or an idiom; captions made locally).
- **effects-playbook §A1:** judge and adjust in the order exposure → white balance → contrast → saturation (reels 5–6).
- **CLAUDE.md §5:** the four new tools, with the voice consent and licence rule.

**Not adopted (needs the director's OK, see the knowledge base §2):**
- Instagram Edits for Mac's MCP server: Instagram library music in an agent edit; not installed; persistent config.
- The DaVinci Resolve MCP: Resolve Studio is paid and not installed.
- HTML design checkers for HyperFrames; Graphify; CodexBar; a scheduled weekly HQ digest.

## 0.12.1 — 2026-11-15
**Night shots keep the camera's exposure; the black point takes near-black to black** (patch, safe mid-reel: a reel picks it up at its next grade round. Nothing already exported changes).

**Why.** The director sent three references with "learn" (`studio/reviews/reference-study-2026-11-15-composition-and-graphics.md`). The night one keeps deep blacks around bright lights and reads clean, while our default grade brightened dark night shots. The director said "yes, test it".
- **Test.** Three Goddess night shots, the same camera frames rendered three ways:
  - A, the posted lift (+0.9 to +2.0 stops, Shadows up to +45, emulated);
  - B, the camera as recorded;
  - C, camera tones with near-black taken to black.

  Each went through an export encode and an Instagram-like VP9 encode at 3 Mb/s, and was measured in the same flat dark areas.
- **Results:**
  - A raised dark-area grain ×1.08 / ×1.24 / ×3.4 and boil ×1.04 / ×1.42 / ×4.3 against the camera, more after the Instagram-like encode (boil up to ×4.9);
  - C cut the boil ×0.2–0.6 where the shadows went black;
  - A also turned C027's black sky muddy olive.
- **The director picked C on the phone.**

**What changed:**
- **effects-playbook §A0 / §A1.** Night shots (camera mean below 0.25) aren't brightened:
  - keep the camera's exposure;
  - Blacks down until what the camera recorded near-black (< 0.07) goes black;
  - Basic Saturation about 90, because a black point raises saturation (×1.09–1.21 measured; at 90, C027 and C044 match the camera);
  - protect the lights.

  A night shot too dark to read without a big lift is dropped or reshot, not lifted. Day shots keep the old rule: lift only until burn starts.
- **`scripts/camera_fidelity.py`:**
  - **luma:** a night shot lifted more than 0.03 over its camera WARNs ("a lift multiplies the grain"); darkening that near-black going black explains is allowed;
  - **crushed:** FAILs only above what the camera recorded near-black, + 2 points. Before, it counted any pixel under 0.03 against the camera's own, which failed untouched camera frames on night shots (C027 21.5 → 25.8 %, C017 71.2 → 73.9 %);
  - **saturation:** measured on camera tones above 0.15.
  - Tested on the nine test renders:
    - B (camera) PASSes on C027 and C044, and WARNs on C017 (saturation ×1.06);
    - A WARNs as a lifted night shot (and FAILs on the emulation's burnt lights and hue);
    - C with Saturation 90 PASSes on C027 and C044, and WARNs on C017 (saturation ×1.09).
- **Docs:** reel-reviewer (night blacks are intended; a lifted night shot is checked for grain), GUIDE §A0 and the shooting tip, and the shooting guide ("expose so the subject reads": the edit won't brighten a night shot).
- **Test tools:** `projects/_hqtest/tools/nightgrade_*.py`, results in `nightgrade_results_2026-11-15.json`.

**Limits:**
- A is an emulation of Lumetri, not a Premiere render.
- The Blacks setting that gives a 3.5 % black point in Lumetri isn't measured yet. The first reel graded under this sets it by render, against `camera_fidelity`, and reports it.

## 0.12.0 — 2026-11-15
**Restraint by default, a per-shot quality probe against the director's saved references, a shooting guide built on what the footage needs, and a post-upload check of what Instagram actually serves** (minor: reels in progress pick it up at their next round, CLAUDE.md §0.1).

**Why.** The director: "The videos are glitchy, the light flickers, the video flickers here and there, the edit looks off, and everything looks unnatural and grainy." HQ measured the evidence in `studio/reviews/quality-diagnosis-2026-11-15.md`:
- the 30 reels in the director's Instagram "Reel Concepts" collection and the 4 studio reels on their Reels tab, as Instagram serves them;
- the 6 local finals, 7 local references and sample camera files;
- the review history of all 7 reels.

**Findings:**
- **Noise.** The references sit at a temporal noise of 0.08 (median). Pujo is at 0.49 and Goddess at 0.38: noisier than 29 and 27 of the 30. A later recheck of all 487 camera clips, on still frames only, put them at 0.23–0.51 by ISO (3–6× the references), with a 2× crop adding about 1.3–1.4×. The first figures (0.4–0.9, crops up to 12×) had read camera motion as noise. `quality_probe.py` now measures noise on still frames only. The same recheck found the camera settings off: only 72 clips at 1/50 s, auto exposure on three nights, Oct 15 recorded in HD at 13 Mb/s, and a median camera motion of 6.4 against the references' 1.8 (shooting guide updated).
- **Motion.** The references sit at 1.8. Pujo is at 8.3 and Goddess at 6.1, busier than 29 of the 30.
- **Shape.** 23 of the 30 references are horizontal frames.
- **Treatment.** Synthetic slow motion ghosted or smeared in 6 of 7 reels. A step-print on handheld footage read as glitchy. Stacked grain, sharpen, denoise and AI upscaling were called over-processed.
- **Flicker** came from 30 fps at a 1/60 s shutter under 50 Hz lamps, which post-production couldn't fully remove.
- **Instagram's encode.** Instagram serves a small account's reels with its basic encode: Goddess and Pujo as VP9 basic 1080p at 2.8–3.2 Mb/s (83–95 % of the export's detail), Kolkata as only H.264 baseline 720p at 1.39 Mb/s, with +20–28 % 8×8 blocking. Most references get the advanced q20–q90 ladder.

**What changed:**
- **Restraint by default** (CLAUDE.md intro and §3; effects-playbook new **§0**, §A0, §A4, §B, §C, §D; SKILL.md Phases 2, 5, 5b; the cinematic-montage, story-montage and creator-explainer playbooks; `projects/_template/brief.md`):
  - real speed, hard cuts, a still or steady camera;
  - every designed move goes on the brief's new **effect list**, which the director approves. Default none, two or fewer is the guide;
  - no synthetic slow motion unless the director picks it on a phone sample;
  - Warp only on shots that still shake after picking the steady take;
  - no crop-in or punch-in on night or noisy footage, and the 16:9 film frame offered first for landscape footage;
  - no grain on footage that already shows noise, and no sharpening, clarity or AI upscaling unless picked;
  - denoise decided once, never stacked.
- **`scripts/quality_probe.py`** (new; run by `pregate.py` as check 2c). For every shot it measures temporal noise, motion, flicker (RMS and peak) and cadence (repeated frames, jumps), against `studio/reference-targets.json` (new: the Reel Concepts medians and provisional thresholds).
  - Noise above 0.50 fails. `--allow-noise <shot>` is only for a shot the director accepted.
  - Noise above 0.30, motion above 4.3, a flicker pulse above 2 levels, or a repeat or jump inside a shot each give a WARN plus a full-rate strip for the reviewer.
  - `--whole` measures a camera clip, to tell whether a source is already noisy.
  - Tested: Diwali v10d, 18 shots, PASS (noise 0.037). Goddess v10b FAILs (0.63, motion 6.3). A Goddess camera clip FAILs (0.52), so its noise comes from the shoot.
- **Shooting guide:**
  - the shutter, not the frame rate, stops lamp flicker;
  - 30 fps at 1/50 s marked for a test night, because 25 fps doesn't divide the iPhone's 120 Hz;
  - slow motion at 2× the night's rate at 1/100 s;
  - landscape for horizontal-frame reels;
  - ISO ≤ 800 at night, and the 26 mm lens at night;
  - frame each shot as it will be used (no crop-in later);
  - hold still, and never zoom while recording.
- **`instagram-served-check.md`** (new, skill folder), plus a Phase 8 step. After posting, record:
  - Instagram's encode tier, served resolution and bitrate;
  - the detail kept against the export, using read-only snippets in Claude in Chrome;
  - **that the audio plays**, by the director's ear.

  Before Share, check that "Upload at highest quality" is on. The phone check (iPhone Mirroring) found:
  - "Upload at highest quality" on, and "Use less mobile data" off;
  - views of 127–501 per reel;
  - Goddess's sound bar reading "Audio unavailable". HQ first took that to mean silence. The director unmuted it and the voiceover plays, so the label is now recorded as not evidence.
- **Director profile** (local): the Reel Concepts collection recorded as the target look. Slow motion off unless picked, or shot at 2×. Stabilise only what still shakes.
- **Docs:** GUIDE.md (§1, shooting, §11, pregate, tools), ARCHITECTURE §2 (`studio/reviews/`, `studio/reference-targets.json`). The BACKLOG process and tools batches move to v0.13 and v0.14.

**Reels in flight:**
- my-reel (build), and Pujo and Goddess (packaging) pick this up at their next round.
- Nothing already exported changes.
- The probe's thresholds are provisional, from 6 reels. HQ recalibrates them after the first reel cut under v0.12.

## 0.11.1 — 2026-11-14
**Public GitHub repo: a clean layout, a complete guide with PDFs, and nothing personal or copyrighted in git** (patch, safe mid-reel: no workflow rule changed; reel sessions see only that their media stays out of git, as before). The director asked for the repo on GitHub with a clean structure and enough guides, and chose a public repo, reel text and code only, MIT, every branch pushed, and history rewritten so the personal files leave it.
- **`.gitignore` rebuilt for a public repo.** Reel folders keep only text and code (`.md .py .sh .swift .jsx .html .json .txt`), minus their `audio/ music/ sfx/ grade/ stock/ renders/ transcripts/ .hyperframes/ assets/` folders and the Real-ESRGAN binaries. Before this, `git add -A` would have added 601 files and 1.1 GB, including commercial songs, audio from reference reels, the director's voice takes, posted reels and lyric transcripts. Now it's 371 files, 3.3 MB.
- **Personal files are local only**:
  - `studio/director-profile.md` is git-ignored, with a blank `studio/director-profile.example.md` that `setup.sh` copies into place;
  - `studio/ledger/*.jsonl` is git-ignored, with `studio/ledger/README.md` explaining both logs (`gen_video.py` already creates its ledger on first use);
  - the three files were removed from every commit on every branch with `git filter-branch`. A full bundle of the old history was saved first.
- **Set aside, not pushed** (BACKLOG open decision): `scripts/gemini_ig_studio_cli.py` (it publishes to Instagram directly), `scripts/gemini_setup_premiere_mcp.sh` and `GEMINI_IG_STUDIO_INTEGRATION.md` stay on the Mac, git-ignored. `GEMINI_ARCHITECTURE_REVIEW.md` moved to `studio/reviews/gemini-architecture-review-2026-10-15.md`, and BACKLOG points there.
- **The complete guide**: `docs/GUIDE.md` (22 sections, from install to a posted reel), built from CLAUDE.md, the skill, ARCHITECTURE and the review gate, plus `docs/GUIDE.pdf` (19 pages) and `docs/shooting-guide.pdf`.
  - `scripts/build_guide_pdf.py` rebuilds the PDFs: markdown-it-py (CommonMark and tables, so lists and code render as on GitHub), then headless Chrome with a throwaway profile, on A4 with page numbers.
  - `setup.sh` installs `markdown-it-py` into `.venv`.
- **README rewritten for public readers**: what you need, setup, making a reel, layout, what's not in the repo, licence and credits. The long sections moved into the guide.
- **`LICENSE`: MIT.** Folders with their own licence keep it (the two forked skills).
- **ARCHITECTURE §2**: rows added for `docs/`, `LICENSE`, `.gitignore` and `studio/reviews/`, plus local-only notes on the profile, the ledger and reel media.
- **Personal paths**: 36 old per-reel scripts now use `$HOME` / `Path.home()` instead of `/Users/<name>`; every edited script passed `bash -n` / `py_compile`. Five lines keep the absolute path: four ExtendScript `var K` paths in old Premiere build scripts, which Premiere needs absolute, and one Adobe Fonts path.

## 0.11.0 — 2026-11-12
**Real sound effects, and the pregate checks every one in the export** (minor, safe mid-reel: sourcing is opt-in, and the new pregate step runs only when an EDL `--map` lists sound effects or `--sfx-cues` is given; Diwali's maps have none). The director picked "Openverse + earshot" after HQ checked three tools from a post (Openverse, Real SFX, earshot) at their source.
- **Openverse → `scripts/sfx_fetch.py`** (`search`, `get`, `keep`, `credits`).
  - Verified 2026-11-12: there's no key. Anonymous use allows 20 requests a minute, 200 a day and 240 results per search; responses are cached for 24 h.
  - `category=sound_effect` drops every Freesound result, so it isn't used.
  - Files are Freesound's 128 kb/s MP3 previews.
  - CC0 hits: whoosh 240, firecracker 155, temple bell 57.
  - Licences: CC0 / PDM by default; CC BY only on request, marked credit_required; BY-SA, NC, ND and Sampling+ refused.
  - `keep` writes a new WAV plus a licence sidecar into `assets/sfx/openverse/` and never overwrites.
  - Tested on "temple bell": 6 downloads, ranked by earshot (5 "strong"), a `find` trim, `keep`, its overwrite refusal, `sfx_prep`, `credits`.
- **earshot v0.4.1** (github.com/Leonxlnx/earshot, MIT, commit `4ac3d2a`, pinned in `scripts/earshot_util.py`). Reviewed before install:
  - it shells out only to ffmpeg/ffprobe;
  - its models (CLAP, Apache-2.0; AST, BSD-3) are pinned safetensors revisions;
  - the network is used only for that one model download;
  - Gemini upload exists only in the `llm` extra, which isn't installed.

  Installed with `uv tool` as a CLI at `~/.local/bin/earshot`, with 1.1 GB of models in `~/.cache/earshot`; `setup.sh` installs the same pin.
- **earshot set → `scripts/earshot_bank.py`.** Nine code-made sounds in `assets/sfx/earshot/` (riser, sub hit, whip, swell, flick, shutter, pop, sub drop, reverse swell).
  - Seeds are fixed, so a re-render is byte-identical (checked by md5).
  - All nine are clean on earshot's audit. No recorded audio, so no credit.
  - The director has a 31 s A/B against the Gemini starter sounds. The Gemini column stays the default in effects-playbook §F until their verdict.
- **`scripts/sfx_sync.py` + pregate step 3b.** Every placed sound effect, from the EDL `audio` list or a cue sheet, is found in the export's own audio by its file's waveform: GCC-PHAT, with a local refinement for sub-bass.
  - Missing, or more than 2 frames off its plan: FAIL.
  - A weak match, a level outside −6…+9 dB of the plan, or masking in every band: WARN.
  - With earshot installed it also draws `sfx/sound_sheet.png` for the reviewer.
  - Validated on kolkata v6 / v6_3 and puja-night-2 v5c:
    - all 13 real placements were found on frame;
    - all 8 fakes were rejected (the same files at wrong times);
    - a 3-frame shift read −3.0 frames.
  - The masking line (−10 dB) has no ground truth yet.
- **Rejected, with the measurements:**
  - **earshot's own cue sync** for this job: in a music-led mix some onset is always near. It scored a cue with no sound effect "on frame" (puja), and on kolkata its hit rate equalled chance (0.333 vs 0.336).
  - **Real SFX (Clipwing):** it mixes outside Premiere into a new MP4, its 78 bundled sounds are UI clicks, and it needs `ffmpeg-full`.
- **Rules:**
  - effects-playbook §F gets "Where sounds come from" (the director's own, then Openverse, then the designed sets), both columns, and an "SFX in the EDL" line;
  - skill Phase 6;
  - CLAUDE.md §5;
  - review-gate.md and the reel-reviewer brief (the reviewer judges Sound from `SFX_SYNC.md` and the sheet);
  - README `assets/sfx/`.
- **Numbering:** the queued process and tools batches move to v0.12 and v0.13 (BACKLOG).
- **Next:** the director's A/B verdict, which decides §F's default column. The first reel that hears a buried effect logs its `sfx_sync` number in a CR, to set the masking line.

## 0.10.3 — 2026-11-11
**Higgsfield MCP connected, behind a director-only gate** (patch, safe mid-reel). The director asked to connect Higgsfield. On 2026-11-10 they planned to use it with Fable 5.2, "because those give better results".
- **`.mcp.json`:** Higgsfield's official server `https://mcp.higgsfield.ai/mcp`, over streamable HTTP. It signs in with OAuth through Higgsfield's Clerk login (`claude-code` is a listed client; probed: 401 plus protected-resource metadata). There's no API key. It needs a paid Higgsfield plan. Every session loads it on start, after the director signs in once with `/mcp`.
- **Guard:** `permissions.ask: ["mcp__higgsfield"]` in `.claude/settings.json`, plus a new PreToolUse hook `.claude/hooks/ask_paid_ai.py` (matcher `mcp__higgsfield__.*`) that returns `ask` with the tool and its input. Every Higgsfield call needs the director's yes, because every MCP generation spends credits on any plan and the ledger only counts OpenRouter dollars. Hook tested: it asks on a Higgsfield call, stays silent on other tools and on bad input.
- **Rule:** motion-and-ai.md §3 ("Higgsfield (MCP)"), with a pointer in CLAUDE.md §5. A reel uses it only when the brief names it.
- **Caps (director, 2026-11-11):** 90 credits per reel and 450 per calendar month for the whole studio, HQ tests included, on top of the OpenRouter dollar caps. The 4 shots and 24 s per reel count both providers together. Every job is appended to a new `studio/ledger/higgsfield-credits.jsonl`, seeded with the three test jobs (November so far: 119 of 450). Totals come from that file, not from Higgsfield's `transactions`, which also holds the director's own use.
- **Surveyed and priced** (2026-11-11, from a Fable 5.2 session, every call approved by the director, 0 credits spent):
  - about 140 tools;
  - 59 video models, 21 of which take a start + end frame;
  - balance 4,246 credits on `max`;
  - `get_cost: true` prices a job without submitting it.

  The price table is in motion-and-ai.md §3: Veo 3.1 Lite 6, Kling 3.0 pro 7, Omni 9 (720p) or 13 (1080p), Seedance 2.0 48, Cinema Studio 4.0 64 credits per 4 s.
- **C047 gap-fill test** (2026-11-11, 119 credits, director approved; balance 4246.49 → 4127.49). The same stills and prompt as the Omni test, run on Kling 3.0 pro (7), Seedance 2.0 (48) and Cinema Studio 4.0 (64). Each charge matched its `get_cost` price.
  - **Kling 3.0 pro landed closest to still B of any model tested:** 4.3 off at 4.00 s, against Omni's 6.9. Spliced into the real take, its seams measured 0.012 and 0.009, against the camera's 0.009. It invented a masked motorbike rider passing close, although the prompt and its "Avoid:" list already ruled that out, so the rule is to check every Kling draft and re-roll one that invents.
  - **Seedance 2.0 and Cinema Studio 4.0 don't hold the end frame.** Seedance ends on another view; Cinema Studio hard-cuts to another street at 2.54 s. Cinema Studio needs `mode: "omni_reference"` for stills (the 422 from `t2v` isn't charged).
  - The full table is in motion-and-ai.md §3.
- **Next:** the dollar value of a credit on the director's plan. The Higgsfield CLI and the `higgsfield-ai/skills` pack aren't installed: they're third-party, so that waits for the director's OK.

## 0.10.2 — 2026-11-11
**The review gate can't be talked past** (patch, safe mid-reel; blocker CR from could-not-go-home-diwali). The director asked "how certain glitchy videos are passing the review cut". Diwali v3b's opening step-print was made from a handheld shot inside a moving auto, so every held image jumped 6–21 px. It passed pregate and four reviews.

**Why it passed (each cause verified in the scripts):**
1. **The editor's own `--designed` spans excused every scan flag inside them.**
2. **The reviewer saw only 2 fps sheets.** It can't see an 8 Hz jerk, and it took the brief's "driver static" as a fact.
3. **The reel-local motion numbers had no limit,** so they decided nothing.
4. **No rule said what a step-print may be made from.**
5. **The checklist had no "is it cinematic?" line.**

**What changed:**
- **New `scripts/motion_audit.py`** (promoted from the reel's tool, made general). It measures camera shake per shot on the frame's **outer ring**, so a moving subject isn't counted (Diwali S1's hands), with `--window` for 4:3 and 4:5 reels.
  - **A step-print whose held images jump more than 4 px off the smooth path FAILs.**
  - **Camera jerk p95 above 6, or a jump above 8 px, marks the shot REVIEW.**

  On v3b: shot 01 FAILs (7.9 px), the reel's other step-print passes (0.3 px, a steady source), and shot 18 goes to REVIEW (jerk 7.9). The Diwali session had pulled shot 18's frames as a suspect too.
- **`pregate.py`:**
  - **typed designed spans** (`T0-T1:fade|end-card|title|step-print|flash|transition|freeze`). Each type allows only its own scan flags: v3b's blur flash inside the step-print now FAILs. An untyped span allows black only;
  - runs the motion audit;
  - writes **full-rate strips** (`strips/`, every frame at the sequence's rate, cropped to `--window`) of the hook, every designed span and every REVIEW shot.

  Tested on v3b in three ways: typed spans FAIL on shot 01; the old untyped call FAILs with a "type the span" hint; with shot 01 passed off as a title, it still lands in REVIEW, which the editor can't waive.
- **`watch.py`:** `--crop x,y,w,h`; at full rate it lands on each frame (it used to sample midway and slip into the next shot).
- **The reviewer (`reel-reviewer.md`):**
  - reads every strip and gives each one a verdict;
  - treats a designed span as the editor's intent to be judged, and **the brief as intent, not fact**;
  - gets a **Cinematic** line: steady motion, a sharp subject, clear intent, and an effect in the hook that reads as a fault is a major.

  `review-gate.md`: REVIEW shots can't be waived by the editor, and focused reviews still read the hook and designed-span strips.
- **Step-print source rule** (effects-playbook §C, story-montage): only from a smooth camera path (locked off, a steady pan, or ≤ 2 px residual shake), never random shake or the inside of a moving vehicle. Check the render's hold shift before placing it.
- **CLAUDE.md §5:** the pregate line names the motion audit and the strips.

Reels in flight: could-not-go-home-diwali, at its next gate. It must type its spans and pass `--window 0,505,1080,810`; shot 01 needs a steadier source or real-time playback.

## 0.10.1 — 2026-11-11
**First Veo vs Omni gap-fill test** (patch, safe mid-reel). The director approved both runs ($0.40). Both models got the same two stills, 4 s apart, from Diwali C047, and the real 4 s between them was the ground truth.

- **Veo 3.1 Lite** ($0.12):
  - smooth (biggest frame step 0.022, against the camera's 0.012);
  - but it invented traffic beside the auto, including a man on a motorbike with his face visible.
- **Gemini Omni** ($0.28):
  - kept the street close to the real one;
  - turned the driver's head into profile, which the prompt said to avoid;
  - popped at 3.36 s (a 9× frame step) snapping toward the last still.
- **Neither landed exactly on still B.**
- **Rule (`motion-and-ai.md` §3):** Veo Lite is the default for gap fills. Omni waits until its end snap is solved. Never cut straight from a gap-fill's last frame into the real shot.
- **`gen_video.py` fix:** Omni refused `generate_audio: false` (400, not charged), so models without a silent price now ask for the sound they bill, and `conform_clip.py` strips it.
- Files: `projects/_hqtest/renders/gen/cmp_c047_*` (both drafts, `side_by_side_phone.mp4`, the sheet and the numbers).
- **Round 2, Omni with the camera block** (1080p, 4 s, $0.42, the director asked):
  - no pop (biggest frame step 0.017, was 0.106), lands on still B, the driver faces forward, nothing invented near the camera;
  - best of the three, so it's the pick for gap fills (one test).
  - Spliced into the real C047 in place of 3–7 s (`cmp_c047_spliced_*`), after a sharpness match (it was 1.4× crisper, so `gblur` sigma 1.0), a saturation match (×1.14) and 3-frame seam dissolves. The seams measured 0.012 and 0.011, against the camera's 0.009, and the frame scan flags only the camera clip's own end.
  - `scripts/gap_fill.py` added to the v0.12 backlog.
- **Depth-aware clarity** (director: "the depth and clarity can be better enhanced"):
  - **`cine_bake --disparity-out F`** writes the phone's recorded depth map (Float16 512×288 per frame, plus focus per frame in `F.json`).
  - **The pass:** denoise, then sharpening and local contrast only on the focus plane. On C047, near-plane detail rose 31 % and near/far separation went from 1.69 to 2.36, with the bokeh unchanged.
  - **The AI fill:** its bokeh and near-plane detail were matched to the camera's, so its separation went from 1.18 to 2.30, against the real parts' 2.36. Seams 0.012 against a 0.009 frame step.
  - f/1.4 over f/2 gained little (2.42 against 2.36).
  - An image-only focus mask failed on night phone footage, so the depth map is needed.
  - Effects-playbook §B; `scripts/depth_clarity.py` added to the v0.12 backlog.
- **Cinematic at generation** (director: "add the cinematic effect while creating the video itself"). `film-emulation-prompts` gets a **camera block** that goes in every prompt:
  - shallow depth of field matched to the reel's bakes, naming what is sharp and what falls off;
  - an angle and height with a reason;
  - the lens;
  - one motivated, steady move (dolly, gimbal or tripod, so it intercuts with phone footage);
  - a foreground layer and natural motion blur.

  The colour stays ungraded, since Premiere's look would otherwise land twice. Gap fills keep the angle of their stills. The negative list adds deep focus, everything sharp, shaky camera and jerky motion. `motion-and-ai.md` §3 and the director profile now say the same.

## 0.10.0 — 2026-11-11
**AI shots as the last step of a bad-footage ladder** (minor: new capability and a policy change, safe mid-reel; reels pick it up at their next round). Decided with the director on 2026-11-10; plan in `studio/plans/ai-shots-plan.md`.

Why: the director wants AI video wherever stock doesn't fit or our own footage is bad, and asked for Claude Fable 5.2 to make it in-house.
- **Checked:** Fable 5.2 (`claude-fable-5-2`, released 2026-11-09) is "Text and images → text" on Anthropic's model page, and Anthropic has released no video generation, frame filling or stabilisation.
- **So:** Claude plans, prompts and checks each shot, and the frames still come from a paid video model.

**Policy (director, 2026-11-10):**
- AI is the last step of the **ladder**:
  1. fix locally for free: Warp, After Effects Pixel Motion for gaps under about 1 s, denoise, a crop within the width floor;
  2. another take;
  3. free stock;
  4. a code-built shot;
  5. a paid AI shot from stills.
- It **may show the subjects** (before: never), and is still never proof.
- **Stills only:** no clip is ever uploaded.
- **Caps $4, 4 shots and 24 s per reel; $20 a month** (before: $2, 2 shots, 16 s; $10).

**`gen_video.py`:**
- `--model omni` (Gemini Omni 1.2 Flash, 3–15 s). A first and a last still fill the frames between them.
- Omni has no silent price, so the estimate includes sound (4 s 720p draft $0.28, 8 s 1080p final $0.83). A negative prompt is written into the prompt for models that take none.
- Stills are checked against what the model accepts. The ledger records the stills and `sound_billed`, and the label names the model.
- **Removed:** `--provider google`. Its Veo `-preview` models on the Gemini API were shut down on 2026-10-22 (Google's video docs), so the route was dead. OpenRouter is the only provider. `.env.example` says `GEMINI_API_KEY` is unused.
- Verified by dry runs only (nothing spent):
  - Veo draft $0.12; Omni draft between two Diwali stills $0.28; Omni final $0.83;
  - a 5 s Veo duration and a missing still are refused.

**Other changes:**
- **Rules:** `motion-and-ai.md` §3 (the ladder, Omni, gap filling, no fallback, the widened policy); director profile; CLAUDE.md §5; SKILL Phase 2 (the AI row lists the ladder steps tried); `film-emulation-prompts` rule 1; the story-montage and cinematic-montage AI sections; `instagram-strategy.md` (say when a generated shot shows a person).
- **`reel-reviewer`:** AI-shot checks for finger counts, bending tools, a generated person's face or clothes drifting or not matching their real shots, gibberish text, details dropped from the anchor still, and gap-fills whose motion doesn't continue. Any of these on a generated subject is a major.
- **`studio/ai-budget.json`:** new caps and policy text.
- The planned batches move up one version: process **v0.11**, tools **v0.12** (BACKLOG and the kolkata CRs).

**Not done:** the first Omni shot. A Veo vs Omni comparison on the same Diwali still pair, about $0.40, runs only with the director's OK on that run.

## 0.9.2 — 2026-11-10
**Cinematic-mode depth bake** (patch, safe mid-reel), with the director's go-ahead ("Promote now").

Why: the director shot the Diwali pool in Blackmagic Cam's Cinematic mode for its shallow depth of field, and saw it on the phone but not on the Mac. Apple Cinematic Video stores a sharp picture plus a depth track (`dish`) and focus metadata (`mebx`). Only Apple frameworks draw the blur, so Premiere, ffmpeg and every studio script showed it sharp, and nothing in ingest said so (CR-20261109-could-not-go-home-diwali-cinematic-depth).

- **New `scripts/cine_bake.swift`**, promoted from the Diwali reel's tool, built to `scripts/bin/cine_bake` by `setup.sh` (git-ignored). It renders the depth with Apple's Cinematic framework (`CNRenderingSession`, macOS 14+) at the recorded focus and f-number (`--fnumber` overrides), into ProRes 422 HQ with BT.709 tags and the source's rotation tag. Two fixes over the reel version:
  - `--audio` no longer hangs (it wrote a 0-byte file): sound is now read and written alongside the picture;
  - `--start` snaps to the nearest camera frame, and frames before it are dropped, so t = 0 is exactly that camera frame (verified: a passthrough bake's first frame differs by 0.34 grey levels from camera frame 3, against 1.9–2.1 from its neighbours).
- **New `scripts/cine_bake.py`:**
  - `--check` lists the Cinematic clips (Diwali: 18 of 19; app proxies skipped);
  - `--edl` bakes every Cinematic clip an EDL uses, over the used span plus 0.48 s handles (spans under 1 s apart share a bake), with sound. It writes `raw/baked/<camera stem>_f<F>_<start>-<end>.mov`, `analysis/bake_map_<edl>.json` and `analysis/<edl>_baked.json` (clips repointed, `src_in` shifted);
  - non-Cinematic shots are left alone, unchanged bakes are reused, and `--fnumber-for C062=2.8` sets one clip's f-number.

  Tested on a 4-shot Diwali EDL (2 bakes, 5.1 s of 4K in 1.7 s); `preview_edl.py` renders the baked EDL.
- **`ingest_report.py`:** a `cinematic` flag (format tag `com.apple.quicktime.cinematic-video-intent=1` or a `dish` track) with what to do, and the recorded aperture in the Lens column.
- **Rules:**
  - SKILL Phase 1: bake from the first EDL on, before anything renders. Storyboard, preview, pregate (so `camera_fidelity.py` compares against the bake) and the Premiere build read `edl_v<N>_baked.json`;
  - CLAUDE.md §5: a one-line pointer;
  - effects-playbook §B: depth as recorded; f/2.8 for slowed hands and tools crossing the focus; focus pulls only when the director asks (Diwali p1b's pulls read as "in and out focus").
- **Shooting guide:** a Cinematic mode row: fine for depth, the blur needs the bake, f/2.8 is safer for slowed hands.
- **Director profile:** shoots Cinematic mode for depth; wants the depth as shot, with no pulls unless asked.

Reels in flight: could-not-go-home-diwali keeps its own `tools/cine_bake` (same output, apart from the fixes above) and can switch at its next bake.

## 0.9.1 — 2026-11-08
**Kolkata pilot fixes** (patch, safe mid-reel). The first batch from the kolkata retro and its 12 CRs, triaged with the director; the rest is planned as v0.10 (process) and v0.11 (tools, with Batch C) in `BACKLOG.md`.

Why: kolkata (hybrid, 76.2 s, 26 shots) took 8 rounds and 16 gate runs, and its retro logs about 22 hours of friction. This patch takes the parts that are rules, notes and small script fixes.

- **Frame-rate crash fixed in four scripts.** On the director's rotation-tagged camera files, ffprobe's csv output reads `25/1,`, so `shake_report.py`, `colour_report.py`, `frame_scan.py` and `render_diff.py` all failed with `ValueError: '1,'` (verified). New `scripts/media_info.py` `fps_of` (ffprobe JSON, avg → r_frame_rate fallback) replaces their parsers; all four now run on a kolkata camera clip.
- **`look_preview.py`** keeps each still's own aspect per row, so portrait and landscape stills can share a sheet.
- **`pregate.py --reviewed / --reviewed-map`**: the last export that **passed** the gate, not just the previous export (kolkata's scope after an unreviewed v8 missed the title change). `--prev` stays as the old name; `review-gate.md` updated. Tested end to end on kolkata v8b → v8c.
- **`ae_roundtrip.py` `time_remap` `"blend": "pixel"`** (or `"mix"`): Pixel Motion frame blending for speed ramps. It has to sit on the footage layer inside the nested source comp; on the outer layer alone a 100 → 40 % ramp still rendered 21 of 37 slow frames as exact repeats, with it inside 0 of 37.
- **Reality doc:** `applyLumetriPreset` on a clip with a Lumetri adds a second one *before* it (find the look by `Look` ≠ 0); QE transitions come back shorter and one-sided without a handle; `setInPoint` + `overwriteClip` can land 1 frame early (read-back snippet); Warp's status codes (104 running, 408 done); Gaussian Blur's **Amount**; the new glow effects untested; `export_frame` fails on a missing folder; `$.evalFile` fails silently on an empty file.
- **effects-playbook:**
  - §A3: `eterna_3510` verified (kolkata, 30 %); **Creative Intensity mixes linearly** (verified within 0.003 of the preview tile); preset step 1 finds the look's Lumetri by `Look` ≠ 0.
  - §A4: the Premiere-native **soft bloom** (a V2 highlight copy, Screen 30 %) with kolkata's verified numbers.
  - §B: the 80 % width rule is for vertical footage; landscape footage gets full-bleed, a 16:9 frame or a 4:5 window, picked by the director (also CLAUDE.md §3 V1, SKILL Phase 3).
- **SKILL Phase 1:** landscape phone footage: confirm each clip's rotation on frames turned both ways at its best moment, record `analysis/orientation.json`, re-check "unusable" clips at their best window.
- **`motion-and-ai.md` §3:** with stock allowed, search stock video *and photos* before proposing an AI shot (kolkata: $0.64 on an AI tram, then a real photo).
- **`film-emulation-prompts`:** rule 6, words Veo takes literally (signs, regional objects); the Daylight street row's sunny and overcast wordings, from kolkata's two drafts.
- **`instagram-strategy.md`:** a Cover section (the grid shows a 3:4 crop; full 9:16 cover, upload from the camera roll).
- **Shooting guide:** holding the phone landscape (check the orientation lock, or note it on the slate).
- **Director profile:** lyrics and montages get one shot per line too; the song carries the story (never the reference's song by default); few but strong Pujo shots in a city reel; stabilise handheld moves by default; plain cuts; their own title words and characterful type; the KOLKATA2026 orientation note and the kolkata content row.
- `SKILL.md`'s `edl_v1b` example now reads `edl_v1b.json`, so `check_tool_names.sh` passes again (all tool names exist in server 1.2.9).

CRs: kolkata film-emulation-first-use and look-preset-second-lumetri done; landscape, soft-bloom, song-research, montage-line-table, preview-fx, cover-title-type, footage-catalogue, late-round-edits and stock-intake partly done; lyric-shot-skill accepted for v0.10.

## 0.9.0 — 2026-11-04
**Offline previews first, local transcripts** (Batch B of the v0.8 plan, `studio/plans/v0.8-plan.md`, with the director's go-ahead).

Why: the first five reels took about 11 director rounds each. 17 rounds were about pace or story, and 11 about shots that didn't show their line. Each was found on a Premiere export, while five reels shared one Premiere. ElevenLabs Scribe returned 401 on three reels in a row.

- **New `scripts/preview_edl.py`** (promoted from Pujo's `tools/preview_assemble.py`, which built v6–v10 while Premiere was busy). It renders the cut from **one EDL file**, `analysis/edl_v<N>.json`, straight off the camera files, in minutes:
  - Premiere-style Scale and Position, with keys (ease or linear), and Rotation;
  - speed and conform through `rate` (0 = a freeze);
  - dissolves centred on the cut, fades, stills and black, V5 overlays (PNG or alpha video);
  - the VO / music tracks and each shot's own sound;
  - an "offline preview · colour approximate" label in the top band.

  It checks first, and renders nothing on a missing clip, a shot that runs past its clip, an overlap or an unknown key. It reports the width shown per shot and any framing that leaves black edges. `--only` renders chosen shots back to back (a grade sample) with a re-timed EDL beside it. Tested on goddess (13 shots, 29.84 s, rendered in 48 s). Ungraded, `camera_fidelity.py` puts every shot within 0.005 luma, saturation × 0.98–1.00 and < 1° hue of its camera file. The 0.553 slow-mo shot repeats 44 % of its frames and the conformed 30 fps shot none. The pregate runs on it.
- **The EDL is the shot map:** `camera_fidelity.py`, `render_diff.py` and `pregate.py` take the EDL object (`"shots"`) as well as a plain map list. The storyboard, the preview, the pregate and the Premiere build read the same file.
- **New `scripts/storyboard.py`** (from goddess, uski and Pujo, rebuilt for the third time by a reel). It shows in / mid / out frames through each shot's framing, with the overlays on screen and the **Instagram UI bands shaded**. Labels give the clip, its in-point, speed or conform, the width shown (orange < 80 %, red < 70 %), and the line the shot carries.
- **New `scripts/pick_sheet.py`** (from goddess and Pujo). It shows 6 frames per clip with camera times, and the shoot date and time decoded from Blackmagic names (clip numbers repeat across shoots). `--all` covers the whole pool.
- **Measurement fix in `camera_fidelity.py`:**
  - frames are now decoded with exact YUV→RGB rounding (`accurate_rnd+full_chroma_int`). ffmpeg's default read every frame about 0.007 darker, with about 1 point more "crushed";
  - v0.8.0 read camera and render the same way, so its camera-vs-render deltas hold to about 0.0005. Absolute numbers (reel mean luma, crushed %) now read true;
  - found because the preview baked the bias in on decode.
- **Local Whisper is the studio transcriber.**
  - New `scripts/transcribe_local.py` uses faster-whisper 1.2.1, installed in `.venv` by `setup.sh`. It decodes audio with ffmpeg and writes the Scribe JSON shape, so `pack_transcripts.py` and `timeline_view.py` read it unchanged. On the goddess VO: 78 words in 4 s on `small`.
  - `transcribe_reel.sh` uses it by default. It takes files (an external VO or a reference's audio), plus `--model` and `--language` (`large-v3-turbo` for Hindi or Bangla); `--scribe` keeps ElevenLabs.
  - The key is optional in `setup.sh`, README and `.env.example`.
  - Removed `scripts/gemini_transcribe_fallback.py`: no backend was installed, so it never ran (backlog G2).
- **CLAUDE.md §4b:** cut on the clause onset, placed on the waveform 0–2 frames before the speech; Whisper's starts ran 0.3 s early on goddess.
- **SKILL:**
  - **Phase 0:** reads `project.md`'s new **`## Now`** block and the latest round, not the whole log. `## Now` is rewritten every round, and old rounds move to `log/rounds.md` past about 4,000 words (logs reached 10–21k words).
  - **Round 1:** question 7, "is the soundtrack existing audio?".
  - **Phase 1:** copy the shortlist into `raw/` (the director wants copies), and transcribe with local Whisper.
  - **Phase 2:**
    - a **line table** for VO and dialogue reels: one row per clause, searched across the whole pool;
    - the EDL JSON;
    - the storyboard and the phone preview, sent at Checkpoint 1;
    - pregate on previews (`--profile ig-quiet`).
  - **Pace, picks, framing and slow-mo windows are settled on previews**, and Checkpoint 1 notes become a new EDL and preview, not a Premiere build.
  - **Phase 3:** builds from the EDL's values.
  - **Checkpoint 2 routes notes:**
    - pace, picks and framing → a new preview first;
    - grade → camera | now | proposed, plus a 6 s `--only` sample on the phone, before any Lumetri change.
- **Reviewer:** a "Pictures and words" major for a shot that doesn't show its line, a picture change in a pause, or the same person on two lines. **review-gate.md:** the EDL is the map for a preview.
- **Director profile** (CRs uski and Pujo director-profile, goddess):
  - a new **Taste** section: natural and HD, never processed; pictures change on the words; literal depiction; vary the people; the deity only with a reason; steady moves; drama from holds and slow motion;
  - judged on the phone, with review copies sent as files;
  - copies, not links;
  - stock only on the director's ask;
  - the footage paths and `<shoot>:<clip>` naming;
  - the existing-audio habit;
  - the five reels in the content table.
- **Templates:** `project.md` gets `## Now` (approved decisions moved into it); `brief.md` gets the line table.
- **CRs:**
  - done: uski director-profile and Pujo director-profile;
  - goddess pilot-notes: items 1, 5, 7, 11, 25 and 40, and 23 in part;
  - Pujo pool-survey, external-vo-audio and premiere-ops: in part;
  - uski script-gaps: items 4 and 24;
  - puja-night-2 script-bugs: item 5.

  Deferred to the backlog: the copy mode of `link_footage.sh` (Batch C), the VO onset refiner, and the beat analyser's speech warning.
- **Reviewed before release** by an independent agent (Sonnet), with synthetic clips whose every frame carries its number. Fixed and retested:
  - duplicate shot names rendered the wrong framing (now an error);
  - a dissolved shot that starts on its clip's first frame ran one frame late;
  - a dissolve handle before reel frame 0 misaligned its shot;
  - `--only` kept the full runtime;
  - unknown keys on overlays, audio tracks and the EDL, negative rates and rotation keys rendered silently (now errors). A dissolve on the first shot or after a gap is a warning;
  - every overlay was loaded at once, and video overlays' ffmpeg kept running (now loaded on first use and released after);
  - every render left a temp folder;
  - `transcribe_local.py` kept a transcript made with another model or language, and stopped on a clip with no audio;
  - `transcribe_reel.sh` gets `--force`, `--vad` and clear errors for a missing value or an unknown option.

  Found while retesting: bicubic resampling at a sub-pixel offset added about 1 point of crush on a dark shot. Static shots are now copied by an integer crop from the prescaled frame, which also renders faster.
- **Reels in flight:** goddess and Pujo have locked pictures and aren't affected. A reel mid-edit (my-reel) picks this up at its next round (minor version). The next reel starts on 0.9.0.

## 0.8.0 — 2026-11-01
**Camera-true pictures, cheaper review** (Batch A of the v0.8 plan, `studio/plans/v0.8-plan.md`, approved by the director; evidence from all five reels, 23 CRs and 4 retros).

Why: 55 director rounds across five reels, 20 of them on colour or image quality ("over processed instead of looking HD", goddess v6c). The review gate ran 59 times and failed 47, at ~200k tokens a run, which used up the week's Fable allowance. HQ's own round-9 brief for goddess gave fixed brightness targets that burnt night shots in v9c; this release grades against each shot's camera file instead.

- **Grade: camera-true by default** (effects-playbook new §A0; §A1–A4; CLAUDE.md opening list, §2.5, §3 V1/V3/V4 rows; SKILL Round 2 and Phase 4; the three playbooks' colour lines):
  - each shot is corrected toward its own camera file: brightness at or a little above it, lifted only until burn starts (any channel at 255 beyond light sources ≤ 2 %), saturation ±5 %, hue ±3°, crush no worse than the camera's;
  - fixed brightness numbers are reported, never aimed at;
  - **no creative look by default.** A look is used only when the director picks it on a camera | camera-true | look sheet plus a 6 s phone sample, starting at 30 %. `muted_red` becomes an option in story-montage;
  - **texture is optional:** never grain on night phone footage, ≤ 5 % elsewhere when the brief has it (was 10–15 % on every reel); no extra sharpening. The brief template now records the look, the texture and the camera-check and framing exceptions.
- **Framing: ≥ 80 % of the camera width** (Scale ≤ 62.5 on vertical 4K), pushes ~+6, tighter only when the brief names the shot (effects-playbook §B, SKILL Phase 3, CLAUDE.md V1 row). Named moves (punch-ins, snap zooms) may go tighter for their few frames; landscape sources are judged against the widest 9:16 framing they allow.
- **New `scripts/camera_fidelity.py`.** It finds each shot's camera frame and framing by edge matching (±0.4 s, any scale), rebuilds the camera image at that framing, and checks brightness, saturation, hue, crush, burn and width shown. `--allow` for deliberate departures, `--look` when a chosen look is on. A missing clip, a shot past the render's end, no framing found or a weak match FAILs (fix the map or `--allow` it). Tested on goddess: v8b FAILs 13 of 14 shots (darker, crushed, muted, 61–78 % width), v9e passes except its two named fixes; all 14 framings found. On Pujo's final (30 fps, a warm baked look) all 7 framings were found; the look's colour shifts show as WARN with `--look`, and its real departures (one shot 0.07 darker than its camera, one more crushed, two at 61–64 % width) still FAIL.
- **Delivery: a ProRes master, then `scripts/encode_master.py`** (H.264 High, CRF 16 capped at 20 Mb/s, BT.709, TV range; `--phone` makes a ≤ 29 MB review copy). Goddess v10b: 18.5 Mb/s, SSIM 0.986, PSNR 43.0 dB and no level shift against the master; `aq-mode 3` gained nothing, so it isn't used. The phone copy is capped at the delivery bitrate, and the script prints the `--min-mbps` floor to verify it with. Untagged masters get BT.709 tags set on the frames. `verify_render.py` now fails Main profile, < 12 Mb/s (`--min-mbps`) and yuvj420p; a low bitrate from its own x264 CRF ≤ 18 encode is a WARN (simple content), and `--allow-black T0-T1` waives designed black anywhere in the reel. Reality doc: the "Match Source - Apple ProRes 422" preset path.
- **Slow motion:** After Effects Timewarp (Pixel Motion, at camera size) is the default on ≤ 30 fps footage; Premiere Optical Flow only on calm shots (effects-playbook §C, after-effects.md, SKILL Phase 5b). Reality doc: a speed-changed clip's in/out are source ÷ speed, its Scale keys don't run the full ramp, Optical Flow falls back to frame blends. **`ae_roundtrip.py`** now detects the phone's −90° rotation flag and feeds AE an upright ProRes HQ trim (tested: 2160×3840, first frame identical to the camera's). The reviewer gets the measured slow-mo bar.
- **Review gate** (review-gate.md, reel-reviewer.md, SKILL Phase 7b):
  - **new `scripts/pregate.py`** runs `verify_render`, `frame_scan` (any flag outside a `--designed` span fails), `camera_fidelity`, `render_diff` and `watch` in about 2.5 min with no tokens, and the reviewer is called only on a pass. It clears old outputs first, and a check that crashes or writes nothing counts as a FAIL;
  - **new `scripts/render_diff.py`**: the frame spans and shots that changed since the last reviewed version (colour at 54×96, so H.264 noise doesn't count but a saturation-only change does), whether the audio is identical, and whether the cut moved. Exact on goddess v9d→v9e (4 shots) and v10→v10b (the 2 slow-mo shots);
  - **focused reviews** of the changed shots for fix versions (or of the sound, for a sound-only change), full reviews for new cuts, and one focused check of the last fixes after loop 2. review-gate.md now gives a worked shot-map example and a runnable pregate command;
  - **the reviewer is no longer pinned to Fable:** the editor passes a model other than its own (Fable for Opus, Opus for Fable or Sonnet, then the remaining one when that's out of credits), names its own model in the prompt, and the reviewer refuses to run on the same one;
  - the reviewer gets the camera sheet and the rule that a shot darker, flatter, more muted, tighter or more burnt than its camera file is a major.
- **CLAUDE.md §4c:** IG audio added at upload is cut to a **guide copy** of that exact audio (not a stand-in at the same BPM); `_mix` is archive-only, `_IG` has the guide muted; the audio's IG page is checked in Phase 1. §5 lists the new tools.
- **CLAUDE.md §4c** also has a step in SKILL Phase 1: when the soundtrack is existing Instagram audio, check its page then.
- **Cleanup:** removed `studio/harness/settings.json` (an unused copy of `.claude/settings.json`); `.gitignore` ignores `__pycache__/`; README's script line and colour steps; `projects/_template/renders/masters/` and `previews/`.
- **Reviewed before release** by an independent agent (Sonnet). Its findings were fixed and retested: pregate failing open on a crashed check, camera_fidelity crashes on a bad map, designed black only allowed at the end, the phone-copy floor, landscape width, and leftover look/grain wording.
- **CRs:** goddess pilot-notes 26, 30, 33, 36–38 done, 39 done except AE Timewarp's `vector_detail` option (backlog); pujo correction-stacking, uski script-gaps (a) and puja-night-2 review-gate done in part; pujo reference-grade-match (force-match) and lens-bokeh (synthetic bokeh) rejected in part.
- **Reels in flight:** goddess (posting) and Pujo (ready to share) have locked pictures and aren't affected. The next reel starts on 0.8.0. A reel mid-edit picks this up at its next round (minor version).

## 0.7.4 — 2026-10-30
**AI-shot prompts that leave the grade to Premiere** (director's request: "a studio-scoped version of the film-emulation skill, for AI-shot prompts only, fixed to our measured film table").
- **New skill `film-emulation-prompts`**, a studio fork of mcpmarket's `color_grading_film_emulation` (MIT, `LICENSE` in the folder; tracked through a `.gitignore` exception). It writes the light and colour block of a `gen_video.py` prompt:
  - **the scene described ungraded**, as the director's phone records it: lens, vertical 4K, light source and direction, natural white balance, clean image;
  - **no film-stock names, grades, grain, halation or letterbox in the prompt**, because the V3 look and V4 grain grade AI shots like every clip, and a baked look would get the look twice;
  - a standard `--negative` list;
  - a light table for the studio's usual scenes (pandal, LED street, sodium, diyas, daylight, river at dusk);
  - for each film-table look id, what the look adds (our measurements), what the prompt should give it, and what to leave out. For example, `muted_red` needs the story's reds and gold clearly in frame; `cinestill` needs bare bulbs against dark, but never "glow";
  - **a draft check by numbers** (`colour_report.py` against the anchor shot: luma ±0.04, warm/cool ±0.03, no lifted blacks, teal shadows, grain or bars) before asking for the final.

  The original's film-stock lore is dropped where our measurements contradict it ("500T cool shadows", "Eterna pastel").
  **Untested:** the first reel to use it reports in a CR.
- **`motion-and-ai.md` §3 "How":** steps 2 and 4 use the skill and the draft check. CLAUDE.md §5 points at it.
- **Reviewed, not imported: `ffmpeg-lut-grade` 1.0.0** (mcpmarket tarball). Its read: it overlaps `ffmpeg-color-grading-chromakey`, ships no licence, and its renders break studio rules (x264 CRF 18 with `-c:a copy`, no BT.709 tags; it relies on `zscale`, which this ffmpeg lacks). One idea went to the backlog: a Hald identity through Premiere for exact previews of dropdown-only looks.

## 0.7.3 — 2026-10-29
**Film looks: preset or dropdown, and `muted_red` without Leave Color** (CR-20261028-we-never-treated-her-like-a-goddess-pilot-notes, items 8, 12, 14, 16; director's request).
- **Each look now names its route in Premiere.** Premiere 26.5's own preset file (`Lumetri Presets.prfpset`), confirmed live on the goddess reel:
  - **preset**, applied by script with `applyLumetriPreset`: only the five Fuji-negative film looks (F125 → 2393 / 2395, Eterna 250D → 3510 / 2395, Reala 500D → 2393), with their preset spelling ("Fuji Eterna 250D …", not the LUT file's "ETERNA");
  - **dropdown**, picked in Lumetri → Creative → Look by the director (or by computer use with their OK): the Kodak 5218 / 5205 looks, the Monochrome film looks and `SL BLEACH NDR`. The v0.6.2 table called all of them scriptable, which was wrong.
  - **Never write the Lumetri `Look` slot by script.** It's a dropdown index: later writes change the number, not the look.
- **`muted_red` rebuilt for Premiere 2026, which has no Leave Color effect:**
  - the V3 Lumetri's **Hue vs Sat** curve keeps ±T° of red, ramps over about 20°, and sets all other hues to 46 %. It's a UI step: the curve and the tint wheels can't be set by script;
  - **verified by render** on the goddess reel against the preview;
  - **tolerance 45 for gold idols:** at 12–25, gold turns silver-grey.
- **Intensity:** the CLAUDE.md V3 row now defers to each look's §A3 value (usually 40–80 %; `muted_red` 35 %, mono 100 %) instead of a flat 40–80 %.
- **Files:**
  - `effects-playbook.md` §A3: look bullet, presets table, film table, build steps, and a new Hue vs Sat recipe;
  - `story-montage.md` Colour;
  - `premiere-mcp-reality.md` (`apply_lut` row, the adjustment-layer step);
  - SKILL Round 2 and Phase 4;
  - `CLAUDE.md` §2.5 and the §3 V3 row;
  - `scripts/look_preview.py`: each look marked `preset:` or `dropdown:`, muted_red's label and the `--red-tolerance` help.
- **Still open in that CR:** Pillow can't shape Bangla, the transcription fallback, link_footage's reference-folder skip, clip keys, the cross-project active sequence, the export bridge, safe zones on the storyboard, and colour_report's hue sample.

## 0.7.2 — 2026-10-28
**Instagram strategy and posting rules** (CR-20261027-pujo-ki-asolei-sobar-ig-strategy-posting, applied with the director's go-ahead).
- **`cinematic-reel/instagram-strategy.md`** (studio-owned; it overrides the third-party `ig-*` pack where they disagree):
  - at most 5 hashtags, all on topic, no tool or brand tags;
  - keywords in the caption text, plus alt text and location;
  - the ranking signals (watch time, likes per reach, sends per reach) and one "send this to…" call to action;
  - the 2026 originality rule;
  - the **AI-credit line** with verified handles (@claudeai, @adobevideo; @premierepro is not Adobe);
  - **AI info label:** on only when the reel contains an AI-generated shot; off for AI-edited real footage.

  The research figures come from the reel session's sources and are marked for a yearly re-check.
- **`cinematic-reel/ig-posting-reality.md`:** what works when posting through iPhone Mirroring:
  - key-press typing (no `?`, `_`, emoji or paste);
  - slow-drag scrolling and lagging sliders;
  - phone locked, full-screen approval;
  - firm rules: only on the director's ask; the director taps Share; reuse consent and Photos access are the director's; touch nothing else in the account.
- **Skill Phase 8** is rewritten to match. `motion-and-ai.md` §3 states both label cases.
- **Director profile:** a new Instagram section (AI credit line, no collab invites, no Story share, topical hashtags, posting via the app).
- **Backlog:** a "made with AI" behind-the-scenes playbook; a Graph API posting path once the director's account is set up.

## 0.7.1 — 2026-10-27
**Ingest check and the camera shooting guide** (director's request: "how are you getting these raw videos").
- **What the footage really is**, from all 329 clips:
  - Blackmagic Cam 3.5 on an iPhone 17, not a Blackmagic camera body: HEVC Main **8-bit** Rec.709, about 56 Mb/s, no log;
  - mixed 25 / 30 / 24 / 23.976 fps, 10 variable-rate clips;
  - **144 clips at high mains-flicker risk** (30 fps at 1/60 s);
  - 93 of 123 clips at 5600 K show an orange cast under warm lamps;
  - **a burned-in LUT is not recorded anywhere in the file.**
- **`scripts/ingest_report.py`** (Phase 1, first step):
  - reads codec, bit depth, colour tags, rotation, bitrate, nominal vs average fps, and the app's white balance, shutter, ISO, lens and slate note;
  - takes 3 stills per clip for black and white points, saturation and casts;
  - rates flicker from shutter × fps × `--mains`.
  - With `--scan` it decodes every frame to measure flicker (lock-in on the alias cycle, whole frame and 6 bands), dropped-frame gaps and isolated picture jumps.
  - It groups clips by **shoot night** (from the recording time, after-midnight clips joined to the evening before) and white balance, as Phase 4's match groups.
  - It writes `analysis/ingest.md` and `ingest.json`.
  - Verified against what Pujo ki Asolei Sobar found by hand: C004's jump at 12.53 s (15 dropped frames), C028's flicker (3.9 % / 6.1 %), C043 safe. A full card of 329 clips takes 2 min; a reel's 54 clips with `--scan` take 2¼ min.
- **`studio/shooting-guide-blackmagic-cam.md`:** one page covering:
  - 25 fps at 1/50 s (50 fps at 1/100 s for slow motion);
  - white balance set to the light (3200 K in pandals);
  - 10-bit or Apple Log if the app offers it, with Apple Log untested in the edit;
  - ISO low, highlights protected;
  - LUT for the monitor only, or its name in the slate notes;
  - 5–10 s holds and ambience.
- The director profile gets a Camera section. README links the guide. `CLAUDE.md` §5 and skill Phase 1 run the ingest check.
- **CRs:** `mains-flicker` and `vfr-jump-qa` are **partly done**: detection and measurement on the raw clips. Deflicker promotion and the `frame_scan.py` export checks stay in the backlog.

## 0.7.0 — 2026-10-21
**Third editing playbook, `story-montage`, with its tools** (director's request, from the "Two Sides of Bangkok" teardown).
- **`playbooks/story-montage.md`:** a narrated montage carried by one recurring character, measured from the reference (150 cuts viewed; 112 real shots once the step-prints are merged).
  - **Section arc:** sizzle hook of 4–7-frame flashes → title over a real moment → optional B&W prologue → a long character hold → discovery at ~1.1 s → a step-print chaos beat → a breather at ~2 s → a calm section locked to one shot per bar (2.06 s ≈ 117 BPM) → split-screen theme → ending holds and a thank-you card in the local script. Scaled to a 45–60 s reel.
  - **Devices:** photo-print inserts, B&W → colour reveal on a match cut, top/bottom split screen with native-language words.
  - **Colour:** measured and turned into rules: sat 0.34, reds 0.82, gold mids at 37°, mint highlights, warm shadows, whites rolled off.
  - **Status:** untested. The reference had no audio, so the sound rules are provisional.
  - Chosen in Phase 0 for `hybrid` reels with a VO and one recurring character.
- **`scripts/step_print.py`:** the step-printed stutter as a render. Long-shutter smear (`tmix`), 12 images/s, re-timed to the reel's fps so each image holds 2–3 frames, ProRes 422 HQ with BT.709 tags. It measures the holds it produced. Tested on 4K C186 at 25 and 30 fps: holds 2–3 frames, 12.0 images/s, 2.7 s to render 2 s.
- **`scripts/photo_prints.py`:** photo-print inserts.
  - Graded stills or `clip@t` on a fine-grained off-white paper with a soft shadow, cropped to 3:4 / 3:2 print shapes.
  - Per-print durations for beat sync; optional settle, tilt, border and a white shutter flash.
  - ProRes with BT.709 tags, plus a sheet and timings.
  - Tested on mixed portrait and landscape footage: 5 prints rendered in 5.5 s.
- **`muted_red` look** in `look_preview.py`: 500T print at 35 %, then a hue-only "leave red" pass modelled on Premiere's Leave Color (Using Hue), plus mint highlights and warm shadows.
  - On 4 of our stills: sat 0.54 → 0.36 with reds kept.
  - `--red-tolerance 25` keeps saffron (0.47).
  - Added to the film table with its Premiere build, which is unverified by script.
- **`teardown.py` fix:** `--ours` is now optional, so Phase 1 can measure references alone (writes `TEARDOWN.md`). Before this, the skill's Phase 1 command failed. Contact sheets now keep the video's aspect (landscape references were squashed).
- Wired into the effects menu (§A3 film table, §C Time, §E Type), the playbook index, Phase 0, `CLAUDE.md` §5 and the README.

## 0.6.2 — 2026-10-21
**Film-stock look table with tested previews and Premiere settings** (director's request, after the external "color-grading-film-emulation" skill turned out to be prompt words only).
- **Premiere's own film emulations are now mapped** (effects-playbook §A3, film table): 12 looks with their exact `applyLumetriPreset` name, intensity, measured character, the Lumetri adjustments for the V3 layer, and what each suits.
  - The looks: Kodak Vision 500T and 250D, Fuji F125, Eterna and Reala, each printed to Kodak 2383 / 2393 / 2395 or Fuji 3510; two Monochrome looks; CineStill 800T with halation; bleach bypass.
  - Found on disk: Premiere ships 115 LUTs, including Adobe's film emulations as plain `.cube` files.
- **`scripts/look_preview.py`**: renders those looks on the director's stills (or `clip@time`) as a labelled sheet plus measurements (the same stats as `colour_report.py`).
  - `exact` looks read **the same `.cube` Premiere uses**, blended at the intensity.
  - `≈` looks are approximations, since SpeedLooks `.itx` and the Monochrome `.look` files aren't readable outside Premiere, and halation isn't a Premiere effect.
  - Wired into Round 2 ("show, don't name").
- **Tested on 4 real stills:** Durga and priest at night, the night temple, a daylight baul, neon arches. Findings now in the table:
  - 500T → 2383 moves hue +1.5° toward gold, so it's the best night fit;
  - F125 → 2393 (the proven Warm Film) and F125 → 2395 push toward red (−1.0° / −3.1°);
  - every 2395 print lifts the blacks to 0 % crush;
  - Eterna → 3510 is the most saturated, not pastel.
- **Halation bake** for the CineStill look: the AE `glow` op has no colour setting, so the red bloom is an ffmpeg render, tuned on crops to stay at ≤ 2 % clipping after the look. Tested on 4K footage, with BT.709 tags.
- `check_tool_names.sh` now ignores look ids defined in `look_preview.py`. They share the snake_case shape of tool names.
- **Verified in Premiere:** only `Fuji F125 Kodak 2393 (by Adobe)` (my-reel, puja-night-2; its recipe is in the table). The other rows are named from Premiere's own LUT folder. Their first reel use verifies them by render (backlog).

## 0.6.1 — 2026-10-21
**Imported skill: `ffmpeg-color-grading-chromakey`** (director's request), from josiahsiegel/claude-plugin-marketplace (MIT; licence kept in the skill folder; commit `9ae4e4a`).
- **Scoped to work around the Premiere grade**, never instead of it:
  - look previews on the director's stills (Round 2, "show, don't name");
  - pre-rendered effect shots the brief plans (keep-one-colour, sepia, film look);
  - keying green-screen elements to ProRes 4444 alpha;
  - BT.709 tag fixes.

  Its auto-trigger description was rewritten so reel sessions don't grade the reel in ffmpeg.
- **Every recipe was tested** on ffmpeg 9.0.2, with a real my-reel still and a test green screen. Fixed and re-verified:
  - "keep only red" came out fully grey; replaced with `colorhold` / `hsvhold`;
  - animated `colorbalance` / `colortemperature` errored; animated with `sendcmd`. `eq` time expressions need `eval=frame`;
  - the dream glow blended in YUV and went magenta; now blends in RGB;
  - the chromakey start of 0.3 made a warm subject see-through; now sample the screen colour and start at 0.10–0.15;
  - colour-balance despill tinted the whole subject; now uses the `despill` filter;
  - a no-op "LUT intensity" recipe was removed;
  - ProRes overlays were half-tagged; now `setparams` + `write_colr`.
- **Studio notes:**
  - teal & orange, the `vintage` preset and the 35mm chain overshoot on warm night footage;
  - HDR → SDR needs `zscale`, which this ffmpeg lacks;
  - no `drawtext`, so sheets are labelled with Pillow.
- Wired into `effects-playbook.md` (§A4 keying, new §A5), the skill's Round 2 look question and `CLAUDE.md` §5.
- **Tracked in git as a studio fork** (`.gitignore` exception, like `cinematic-reel`). Unlike third-party skills, it isn't reinstalled by `setup.sh`, so our fixes stay.

## 0.6.0 — 2026-10-19
**Editing playbooks, plus our own file, sound and AI-clip tools** (director's decision: "multiple editing playbooks for different kinds of videos"). Ideas came from the WeAreNoCode YouTube Editor kit; all code is the studio's own.
- **Editing playbooks** (`.claude/skills/cinematic-reel/playbooks/`): one file per kind of video, holding its style rules (pace, camera, type, transitions, sound, colour, QA thresholds), each with its reason and source.
  - `cinematic-montage`: proven, distilled from my-reel and puja-night-2. Swishes go only on real fast motion, never under text, at about −13 dB (the director's puja-night-2 note).
  - `creator-explainer`: untested, adapted from the kit's 16:9 rules to 9:16. Silence by default, every sound needs a visible cause, never a whoosh under text; top-anchored punch-ins 118–125 %; a card never covers the face.
  - The brief names its playbook and any overrides. Phase 0 proposes it. The reviewer reads it and judges against its QA thresholds.
  - The README covers how a liked result becomes a new playbook.
- **`scripts/verify_render.py`**: the final file gate (Phase 7). Checks codec, 1080×1920, fps, bitrate, 4:2:0, BT.709 tags, duration, audio/video length, black frames outside the end fade, frozen stretches, true peak ≤ −1 dBTP, and −14 ± 2 LUFS (`mix`) or peak only (`ig-quiet`).
  - `--fix-tags` remuxes losslessly with tags.
  - `--fix-loudness` writes a −14 LUFS copy with the picture copied.
  - Tested on my-reel v10 (PASS, −11.5 LUFS warned; fixed copy −14.0 / −4.4 dBTP) and puja-night-2 v5b_IG (PASS).
- **`scripts/conform_clip.py`**: makes AI, stock or still clips reel-ready. Frame-for-frame retime to the reel's fps, `--start` to skip the settle-in, 1080×1920 crop, audio stripped, ProRes 422 HQ with BT.709 tags, `--match <still>` colour transfer (`.cube`), and still → push-in. Tested on the Veo test draft.
- **`scripts/teardown.py`**: measures the reference and our cut the same way (pacing incl. flashes, motion, picture, loudness) and writes `COMPARE.md` flagging gaps beyond tolerance. Used in Phase 1 for targets and in Phase 7 to compare.
- **`scripts/sfx_prep.py`**: trims leading silence and peak-normalises SFX to −3 dBFS, reporting the transient time. SFX are placed by their transient.
- **Sound and loudness rules:** `effects-playbook.md` §F now points to the playbook for which sounds to use and adds −14 LUFS / −1 dBTP for every mixed export.
- **AI-shot rules** (`motion-and-ai.md` §3): never proof, never two in a row, 2–5 s, check the draft against its still, conform with `conform_clip.py`, and turn on Instagram's AI label at posting (Phase 8). Added to the reviewer's checklist.
- The kit is kept as a gitignored reference in `assets/reference-kits/` (its scripts are not run).

## 0.5.3 — 2026-10-18
- **First real AI video call verified**, approved by the director. Test shot: a push into the temple courtyard, starting from a C027 still.
  - OpenRouter → Veo 3.1 Lite draft (720p, 4 s, no audio).
  - Charged **$0.12 = estimate**; the ledger is correct.
  - Output 720×1280, 4.0 s, no audio track.
  - The `data:` URL first frame works: frame 0 matched our still at 0.6/255.
  - 0 frame-scan flags.
- **Learned: Veo outputs 24 fps.** Conform it to the reel's rate on import. `motion-and-ai.md` §3 has the verified facts.

## 0.5.2 — 2026-10-18
**AI video moved to OpenRouter, with a cost structure** (director's decision).
- **`scripts/gen_video.py` rewritten:**
  - default provider is OpenRouter (`OPENROUTER_API_KEY`), model `google/veo-3.1-lite`, **audio off**;
  - Google Gemini API direct stays as a fallback (`--provider google`; it always bills audio);
  - **draft** mode (720p, 4 s, ≈ $0.12) and **final** mode (1080p, 8 s, ≈ $0.40), replacing the old 1080p-with-audio default (≈ $0.96);
  - **prices are read live** from OpenRouter's public video model list on every run, so they never go stale;
  - unsupported durations and resolutions are rejected before sending;
  - the ledger records **the actual cost OpenRouter reports** per job;
  - optional `--first-frame` / `--last-frame` stills from the director's footage.
- **Caps** (`studio/ai-budget.json`), all checked before anything is sent:
  - $10/month;
  - per reel: $2, 2 final shots, 16 s of generated footage;
  - per shot: 3 drafts + 1 final.

  All were tested against a temporary ledger; failed or uncharged jobs don't count.
- **Utilisation structure** (`motion-and-ai.md` §3):
  - no raw footage ever goes to a paid API; all analysis is local;
  - the reviewer sees contact sheets only;
  - only stills go up as first or last frames;
  - generated shots stay under 25 % of a reel's runtime.
- The director profile and `CLAUDE.md` are updated, and `OPENROUTER_API_KEY` placeholders added to `.env` and `.env.example`.

## 0.5.1 — 2026-10-18
**Motion graphics, text behind the subject, AI video**, from the YouTube workflow review. The director approved tests A and B and setup C.
- **A, motion graphics** (HyperFrames `/motion-graphics`):
  - The test title "DURGA PUJA 2026" went through director → builder → check → render: ProRes 4444 with alpha, 1080×1920, 25 fps, 3.0 s, rendered in 7 s.
  - It composited cleanly over real Puja shots.
  - Learned: placement must be per shot ("2026" sat on the gold Durga's crown).
  - The Premiere import isn't verified yet: Premiere was in use by a reel session.
- **B, text behind the subject: new `scripts/text_behind.py`.**
  - Local `remove-background` matte (CPU, 4 fps), then footage + glowing word + cut-out, with a compare strip and a frame scan.
  - Verified: clean and stable on the blue Durga, both as a still and as 2 s of handheld video with 0 scan flags.
  - Weak on wide shots; it fails on busy ornate close-ups (the gold Durga matte turns to mush).
  - The word is fixed to the screen, so use it on holds only.
- **C, AI video: new `scripts/gen_video.py`** (Google Veo 3.1 via the Gemini API, the director's choice).
  - Dry run by default.
  - Monthly budget in `studio/ai-budget.json` (**$10**); spend is logged to `studio/ledger/ai-spend.jsonl`, and over-budget calls are refused.
  - `--why` is required, per the policy "only when footage can't".
  - Output goes to `renders/gen/` with an "AI-generated" sidecar.
  - Prices were checked on Google's pricing page: Fast 1080p is $0.12/s, so ≈ $0.96 per 8 s shot.
  - Verified: the dry run, the budget refusal and the missing-key stop. **A real call isn't verified yet**: it needs the director's `GEMINI_API_KEY` (a placeholder was added to `.env` and `.env.example`).
- **New `.claude/skills/cinematic-reel/motion-and-ai.md`** with all three recipes and their limits. Also updated:
  - skill Phase 2 (generated shots listed with cost) and Phase 5 (V5 graphics, text-behind on holds);
  - playbook §E;
  - `CLAUDE.md` tooling and ownership;
  - the director profile's AI policy;
  - the guard hook's carve-out for `studio/ledger/`, and an `ARCHITECTURE.md` row for it.

## 0.5.0 — 2026-10-17
**Review gate + watch**, from the "Claude edits every video" workflow (Nishant Chahar), adapted to this studio.
- **New `scripts/watch.py`:** samples any video at N fps into labelled contact sheets, one per shot (`--shots`) or per section, with the audio waveform under each sheet, plus `index.md` / `index.json`. Takes about 9 s for a 50 s reel.
- **New `scripts/frame_scan.py`:** checks every frame for blur or smear dips, frozen frames, flicker and black or white frames. Takes about 2 s. It catches what 2 fps sheets can't: on my-reel v8 it flagged C073's camera jerks (30.40 and 30.88 s) and C076's Timewarp smear (37.96 s) to within a few frames.
- **New `.claude/agents/reel-reviewer.md`:** an independent reviewer on a **different model** (Fable) that judges a render blind against the brief and the director profile, and returns a verdict plus a defect table.
- **New skill Phase 7b + `review-gate.md`:** every version goes through the gate before Checkpoint 2.
  - Step 0 keeps `brief.md` current.
  - At most 2 fix loops.
  - Every blocker and major is answered as fixed, intended or disagree.
- **Calibration on my-reel v8**, blind vs the pilot's frame-by-frame QA:
  - 5 of 8 failing shots caught fully, 2 partly, 1 missed (ray haze);
  - 12 extra real issues found;
  - the misses led to the frame scan and a haze check.
- **Fix: `ae_roundtrip.py` `frame_match` and the compare still now rotate the source like the job.** v0.4.1 falsely failed `rotate: 180` shots; v8 s06 and s09 now pass.
- `CLAUDE.md` tooling lines for watch and the review gate.

## 0.4.1 — 2026-10-17
After Effects fixes from my-reel v7 (pilot reports).
- **Fix: Timewarp retimed from the start of the source file, not the shot's in-point.**
  - With `layer.startTime = -in_s`, Timewarp sampled (t + in_s) × speed. On C076 (in 15.96 s, 60 %) the output showed source 9.6–11.7 s.
  - Every shot is now built as a source comp starting at the in-point, and all ops apply to that nested comp.
  - Verified: frame 0 = in-point on C076 and on the C077 ramp (in 7.6 s); duration 2.11 s ÷ 0.6 = 3.52 s.
  - My v0.4.0 check missed this: its stills didn't match, and I blamed the still's timing instead of the render.
- **Fix: a pre-trimmed source went black after its media ended** on slow-mo shots. The source comp outlasts the output, so it's fixed; verified, no black tail. Pre-trimming is no longer needed.
- **New `frame_match` check** in `ae_roundtrip.py`: output frame 0 vs the source around the in-point, accounting for 24→25 fps conforms. It warns loudly on a mismatch, and the result is logged.
- **Glow defaults** are now threshold 80 / radius 25 / intensity 0.25, after 70 / 0.5 clipped 21–54 % of pixels on night shots. The docs note that glow shots need exposure checks against their neighbours.
- **Docs:** v7 denoise results (−12…−29 % dark-area noise), the frame_match step, and pre-trimming no longer needed.

## 0.4.0 — 2026-10-17
**After Effects finishing** (CR-20261017-my-reel-after-effects-bridge).
- **New `scripts/ae_bridge.py`:**
  - runs ExtendScript in the director's running AE via osascript `DoScript` with a file loader, and returns JSON;
  - `verify` checks the connection, and `effects` checks effect match names.
- **New `scripts/ae_roundtrip.py`:** jobs JSON → one AE project per shot → `aerender` ProRes 422 → before/after still + log.
  - Ops: `denoise`, `timewarp`, `time_remap` (true eased speed ramps), `glow`, `grain`.
  - Safety: it never touches another open AE project.
- **Verified by render on my-reel footage:**
  - Remove Grain needs Viewing Mode 4; it gets studio defaults that keep texture;
  - Timewarp and the time-remap ramp are clean;
  - Glow is `ADBE Glo2`.
- **Rejected:** Warp Stabilizer by script. It never analyses and renders a "Click Analyze to begin." banner, so stabilising stays in Premiere.
- **New `.claude/skills/cinematic-reel/after-effects.md`** + skill **Phase 5b**, and a `CLAUDE.md` tooling line.
- **Fix:** `shake_report.py` / `colour_report.py` crashed on files where ffprobe lists the stream twice (found testing ProRes output).
- **Backlog:** kumoproductions AE MCP (dependency decision), Adobe's own AE MCP (beta-gated), paid plugins (Neat Video, Twixtor, RSMB, Deep Glow), aerender speed, a ProRes 422 HQ template.

## 0.3.2 — 2026-10-17
Montage craft from my-reel rounds 2–6 (CR-20261016-my-reel-montage-craft).
- **Brief (skill Phase 2, CLAUDE.md §4c):** music-montage briefs state an **energy arc** (default: slow open → build → full → breath → payoff → outro) and a **motion style**. Never one shot per bar throughout.
- **New scripts**, generalised from the pilot's and tested on v6 (numbers match the pilot's reports):
  - `selects_score.py`: best 1 s moments per clip, shoot-wide ranking;
  - `motion_holds.py`: static holds and pans per clip;
  - `shake_report.py`: per-shot jitter for before/after stabilisation;
  - `colour_report.py`: per-frame colour QA with montage targets and a gold-hue check.
- **Playbook:**
  - no shake or snap zoom on handheld footage (push/pull on holds instead);
  - Optical Flow slow-mo allowed at 25 fps on calm shots;
  - grain 10–15 % by default;
  - warm-look red-push warning;
  - music-montage words default to title + end card.
- **Skill Phase 5:** Warp Stabilizer on handheld moves by default (nest recipe for speed-changed or interpreted clips), then re-measure and scan for Warp banners.
- **Skill Phase 4:** colour QA on every frame before review.
- **Checkpoint 2:** the director watches full-screen with sound, and gets one "what would make it more cinematic?" question.

## 0.3.1 — 2026-10-16
The rest of the first pilot's feedback (`my-reel` retro + 5 CRs). Main lesson: **many Premiere MCP tools report success without doing the work.**
- **New `.claude/skills/cinematic-reel/premiere-mcp-reality.md`:** every broken or partly working tool on Premiere 26.5.2 / MCP 1.2.9, with the fallback the pilot verified. It covers import, delete, colour, adjustment layer, LUT, blend mode, transitions, volume, slip, razor, export presets, silent export and script results. CLAUDE.md §2 now requires **verify by render, never by the tool's reply**.
- **Conform by interpretation (CLAUDE.md §3):** outlier frame rates are fixed with `set_override_frame_rate` before placement, not with `speed_change`.
- **Colour (CLAUDE.md §2.5, playbook §A1/§A3/§A4):**
  - `color_correct` only for contrast / temperature / tint, plus a Lumetri script recipe for the rest;
  - the adjustment layer is one manual step for the director;
  - looks use built-in Lumetri presets (custom `.cube` files can't be loaded by script);
  - blend-mode enum documented;
  - V4 fades with the picture.
- **Transitions / sound / export:**
  - QE transition snippet and Dip-to-Black fades;
  - volume formula;
  - built-in `.epr` paths;
  - mandatory audio check after export;
  - new **`scripts/mix_from_edl.py`**, the fallback that rebuilds the mix and muxes it onto the picture.
- **Type:** new **`scripts/render_type_cards.py`** renders PNG word and end cards with a safe-zone guard and a system-font fallback. End cards must be checked over the real outro frame.
- **New `studio/director-profile.md`:** handle, type style and working preferences, read by every reel in Phase 0, so branding is asked once.
- **Speed ramp recipe** rewritten for how `speed_change` actually behaves.
- **Upstream:** 15 issues drafted in `studio/upstream/premiere-mcp-issues.md` (not filed).

## 0.3.0 — 2026-10-16
First pilot feedback applied. Both change requests are from `my-reel`.
- **CR-20261016-my-reel-beat-summary → `gemini_audio_and_beat_analyzer.py`:**
  - "4-Bar Downbeats" is renamed "Bar downbeats (every 4th beat)", and the bar length is shown;
  - the beat range is stated (the beatless intro and outro are now visible);
  - a new **Energy / sections** table labels intro, build, drop, breakdown and outro from per-bar loudness;
  - new **Candidate cuts** give the best 3 start/end pairs for 15/30/45/60 s, scored on energy, first hit ≤ 3 s, a clean ending and starting on a phrase;
  - the dialogue table only appears when clips are passed.

  Tested on Dum Durga: the sections match the pilot's hand-made map, and the 30 s candidates include its chosen 61.9 s start.
- **CR-20261016-my-reel-footage-overview → `analyze_footage.py`:**
  - new `overview_<n>.jpg`: labelled mid-frame thumbnails, 20 per sheet, built from frames already grabbed (no extra decoding);
  - new `--norm auto|talking-head|shoot`: by default, a shoot with median exposure < 0.30 is judged relative to its own median. On `my-reel` that's 19 darker and 7 brighter clips, instead of 70/77 "underexposed".
  - **Not done: auto upside-down detection.** On the pilot's 5 known upside-down clips, the top-vs-bottom brightness and detail heuristics were spread across the whole range, and the metadata of upside-down and upright clips is identical apart from timestamps. Upside-down clips are spotted on the overview sheets instead. That check found 3 more likely ones (C014, C015, C020).
- **Skill Phase 1:** look at the overview sheets first, then the candidates' contact sheets; use the energy/sections table and candidate cuts to pick the music section.

## 0.2.5 — 2026-10-16
- **Skill Phase 1: handle Premiere sample media.**
  - Premiere 2026's New Project screen imports 17 Adobe sample clips and a `Sequence 01` by default. This was found in `my-reel.prproj`.
  - The reel session now lists them and asks the director before removing the project references.
- **Bridge verified end to end:** `verify_premiere_connection` → connected (Premiere 26.5.2).

## 0.2.4 — 2026-10-16
- **`link_footage.sh`:**
  - new `references` role, which links into `projects/<reel>/references/`;
  - footage roles now skip reference folders (`*ref*rence*`, which also matches the director's "Refference" spelling), so a reference reel can't be linked in as footage.
- **`analyze_footage.py`: default `--scene-threshold` lowered from 0.3 to 0.15.**
  - On `my-reel`'s dark, beam-lit reference, 0.3 found 3 cuts (5.4 s average).
  - The count settles at 8 cuts from 0.15 down to 0.1 (2.4 s average, 1.6 s median), which matches the contact sheet.
- **Skill Phase 1:** cross-check the reference cut count against its contact sheet.

## 0.2.3 — 2026-10-16
- **Starter asset pack adopted (G1).** `scripts/gemini_generate_starter_pack.py` was reviewed and run. It generates:
  - 5 LUTs in `assets/luts/`;
  - 6 SFX in `assets/sfx/`;
  - a 16mm grain loop in `assets/overlays/`.

  The files are git-ignored and can be regenerated. `setup.sh` now generates them when no LUTs exist.
- **Fixes to the generator after testing on real `my-reel` frames:**
  - Teal & Orange turned pure black navy. The tint now fades in from black.
  - The "Log to Rec709" LUT was a contrast curve, not a real camera conversion. It's renamed `gemini_flat_contrast_boost.cube` so it can't be mistaken for the clip-level log LUT that CLAUDE.md §2.5 allows.
- **Playbook:**
  - §A3 maps each look to its LUT file, with notes from the test;
  - §A4 adds a stronger grain range (40–60 %), because 30 % is barely visible;
  - §F names each SFX file and notes they're placeholders.

## 0.2.2 — 2026-10-16
Found while preparing the first pilot (`my-reel`: 77 iPhone 17 / Blackmagic Cam clips, mostly 25 fps).
- **Rule: sequence frame rate matches the footage** (CLAUDE.md §3, skill Phase 3).
  - The most common frame rate in the footage wins.
  - Outlier clips are conformed with `speed_change`.
  - This replaces the old "30 fps default", which would have made 25 fps footage stutter.
- **New: `scripts/link_footage.sh <reel> <dir> [a-roll|b-roll]`.**
  - Symlinks footage that lives outside the studio into `raw/` and records it in `raw/SOURCES.md`.
  - Originals are never copied or moved.
  - Skips macOS `._*` files and camera `Proxy/` folders.
  - Safe to re-run.
- **Fix: `analyze_footage.py` skips `._*` metadata files** when scanning a folder.

## 0.2.1 — 2026-10-16
- **New: `scripts/check_tool_names.sh`.** It lists the Premiere MCP server's tools over stdio and fails if any tool name in `CLAUDE.md` or the cinematic-reel skill and playbook doesn't exist. Premiere doesn't need to be running. Result today: all 52 names are valid against server 1.2.9 (283 tools).
- **Gemini review triage.**
  - G4 (move graphics above the grade): rejected by the director.
  - G5 (wrong tool names): rejected; the check above shows the claim is false.
- Guard hook installed (`.claude/settings.json`).

## 0.2.0 — 2026-10-15
- **HQ / reel-session split.**
  - Each reel is its own sub-project, edited in its own session.
  - One HQ session owns the architecture (`studio/ARCHITECTURE.md`).
- **Guard hook.** `.claude/hooks/guard_architecture.py` blocks edits to HQ-owned files from reel sessions. The hook is staged in `studio/harness/settings.json`. It becomes active once installed into `.claude/settings.json`.
- **Change requests.** Reel sessions file them in `studio/change-requests/`, and HQ triages them with `/studio-hq`.
- **Pilot programme.**
  - Every pilot reel keeps a friction log.
  - Every pilot reel writes a `retro.md`, copied to `studio/retros/`.
- **Reel types.** `talking-head`, `music-montage` and `hybrid` are now defined. Music-montage cuts on the music's beat grid and skips transcription.
- **`project.md` fields.** The template now records the architecture version, reel type and pilot flag. `new_reel.sh` fills in the version.

## 0.1.0 — 2026-10-15
- Initial bootstrap. Covers:
  - `CLAUDE.md` contract;
  - `/cinematic-reel` skill and effects playbook;
  - analysis and transcription scripts;
  - Premiere MCP setup.
