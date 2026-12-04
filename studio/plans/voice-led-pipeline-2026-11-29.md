# Proposal: a voice-led reel pipeline (HQ, 2026-11-29)

**Status: approved for one pilot reel** (director, 2026-11-29: "Approve, test it"). It ships in v0.14.0 as an **opt-in flow**: only a reel whose `project.md` says `Flow: voice-led (pilot)` uses it. Every other reel keeps today's footage-first flow. The pilot's retro decides whether it becomes the default for voiced reels (decision 1 below, then a major version).

**Ask:** "With the voice tool and the local video tool, we will change the entire reel-making mechanism."

**Today the pipeline is footage-first:**
1. interview;
2. analyse the clips;
3. brief and EDL;
4. preview;
5. Premiere build;
6. colour, graphics and sound;
7. review.

Voice comes from a person (or nobody), and a missing shot means a paid AI run.

**The proposal is audio-first for every voiced reel**, using what v0.13 added and what the "AI" collection taught (`studio/reviews/ai-saved-knowledge-2026-11-29.md`):
- write the words;
- make the voice locally;
- lay it on the music's gaps;
- then pick pictures for each line, generating a missing shot locally first.

`music-montage` reels without voice keep today's beat-first path.

## The new flow
| # | Step | Tool | Who decides | Changed from today |
|---|---|---|---|---|
| 0 | Interview + **pick a style profile** (or make one with `/learn-style` from 5–12 outlier references) | `/learn-style`, `learn_style.py` | director approves the profile once per kind of reel | **new** |
| 1 | **Script first:** hook (strongest line in the first 3 s, ~10 words, from the profile's hook numbers), then one line per beat of the story → the brief's line table | `ig-hook-extractor` formulas, the profile | director approves the words | earlier and explicit; today words come after the footage |
| 2 | **Voice:** render every line in the director's cloned voice, a designed voice, or a consenting person's, with the licence matching the reel's use | `vo_render.py` → VoiceStudio (local) | director approves the voice on a phone copy | **new** (today: a recorded VO or none) |
| 3 | **Radio edit:** music cut to length, beat grid, gaps; VO lines placed in the music's breaks, the rest ducked | `gemini_audio_and_beat_analyzer.py`, `music_gaps.py` | editor; director hears it at Checkpoint 1 | **new**: the audio is fixed before any picture |
| 4 | **Pictures to the audio:** one shot per line from the whole pool (what in the frame shows the line), cuts on clause onsets | `pick_sheet.py --all`, the line table | editor | same rule, but now timed to a finished track |
| 5 | **Missing shot:** the bad-footage ladder as today; the new step is **a free local LTX-2.3 draft first** (with Premiere closed), then a paid Kling or Veo final only if the draft fails, each with the director's OK | LTX (`ltx-2-mlx`), `gen_video.py`, Higgsfield | director approves each AI shot in the brief | **new local step** (LTX not adopted yet, below) |
| 6 | Storyboard + offline preview, **goldfish review** of the written plan | `storyboard.py`, `preview_edl.py`, `brief-goldfish` | **⏸ Checkpoint 1** (from the phone via Remote Control if needed) | goldfish is new |
| 7 | Premiere build: camera-true colour, captions grouped locally, SFX | as today | editor | unchanged |
| 8 | Pregate + `reel-reviewer`, then the director | as today | **⏸ Checkpoint 2** | unchanged |
| 9 | Package: AI labels for generated voice and shots, credits | `ig-*` skills | **⏸ Checkpoint 3** | labels made explicit |

## What it changes in practice
- **Rounds:** the words and the voice are approved before any picture is cut. In the first five reels, 11 rounds went to shots that didn't show their line (SKILL.md Phase 2). With the audio fixed first, picture notes stop moving the timing.
- **Cost:** voice and draft AI shots are free and local. Paid generation drops to finals only.
- **Footage never leaves the Mac** for voice or drafts.

## Constraints (the 24 GB Mac)
- VoiceStudio (~3 GB model) and LTX-2.3 (~16 GB) can't share memory with Premiere: Premiere alone held 21 GB.
- Steps 2 and 5 run in a **"generation window" with Premiere closed**, between reels or before the build. That needs a studio rule: one reel session owns the window, and the Batch C Premiere lock gains a "closed for generation" state.
- Every generation run asks first only where it costs money (Kling/Veo, Higgsfield); local runs need no ask, but they announce the window.

## Not decided yet (each one is the director's call)
1. **Adopt this flow** for voiced reels (`story-montage`, `hybrid`, `creator-explainer`)? It would ship as a major version (v1.0, or v0.14 if kept opt-in per reel).
2. **The director's voice clone:** a 20–30 s clean recording (quiet room, phone close, natural pace).
3. **Commercial or not:** monetised reels need VoxCPM2 (Hindi and English, commercial-OK). Bengali has no commercial-OK engine confirmed yet.
4. **LTX adoption:** needs the extend test and 2–3 more seeds with Premiere closed (`studio/reviews/ltx-2.3-local-test-2026-11-23.md`).
5. **Instagram Edits for Mac's MCP** (the collection's reel 22) as the place to add Instagram library music. That would remove the guide-copy workaround (CLAUDE.md §4c). A pilot first.

## First test (approved 2026-11-29)
One short `hybrid` reel (20–30 s) from footage already shot:
- the director writes or approves 5 lines;
- the lines are rendered in a designed voice and in the director's clone, and compared;
- radio edit, then picture;
- one missing shot drafted on LTX.

It gets measured against `teardown.py` and the profile and reviewed as usual, and the retro decides the rule.

### Pilot run sheet (the reel session follows this order; everything else is the normal skill)
1. **Phase 0 interview**, as usual, plus three questions the pilot needs:
   - **Footage:** which shoot it uses (footage already shot, so no new filming).
   - **Use:** commercial or not (decision 3). That sets the engine: `voxcpm2` for commercial, `omnivoice` allowed otherwise.
   - **The director's clone:** whether they'll record 20–30 s now (decision 2: quiet room, phone close, natural pace, AirDropped into `projects/<reel>/audio/vo/ref/`). Without one, the pilot uses a designed voice only, and the comparison waits.
   
   Record `Flow: voice-led (pilot)` and `Pilot: yes` in `project.md`.
2. **Script first.**
   - About 5 lines; the hook is about 10 words in the first 3 s.
   - Use the style profile's hook numbers when one is approved; otherwise the playbook's.
   - The line table goes in the brief **before** any shot is picked.
   - **⏸ Checkpoint 0: the words.** The director approves the lines.
3. **Voice.** `scripts/vo_render.py` renders every line (skill Phase 2, step 3b), in the designed voice and, if recorded, the clone.
   - Make a phone copy of each voice reading the lines.
   - **⏸ Checkpoint 0b: the voice.** The director picks one from the phone copies.
   - Check memory first (the generation window, below). `vo_render.py` unloads the model after each run.
4. **Radio edit.**
   - Beat grid: `gemini_audio_and_beat_analyzer.py`.
   - Gaps: `music_gaps.py --lines audio/vo/vo_manifest.json`.
   - Render the music and VO as one WAV (`renders/previews/<reel>_radio.wav`, via ffmpeg).
   - The radio edit fixes the reel's timing. Picture notes after this point may not move a line.
5. **Pictures to the audio.**
   - Skill Phase 2, steps 3–5: the line table's `shot` and `shows` columns, `pick_sheet.py --all`, the EDL, the storyboard and the preview over the radio edit.
   - Cut on clause onsets from `vo_render.py --transcribe`.
6. **Missing shot (LTX test, decision 4).**
   - If a line has no shot after the bad-footage ladder (`motion-and-ai.md` §3), the brief gives the shot a row labelled **AI-generated**, as today.
   - The reel session files the request in `project.md` (`LTX draft wanted: <shot, first-frame still, prompt>`). **HQ runs the LTX draft** in a generation window: LTX isn't adopted, and this run is part of HQ's adoption test.
   - A paid Kling or Veo final only follows with the director's OK, under the usual caps.
7. **Goldfish, Checkpoint 1**, then the normal build, pregate, reviewer and Checkpoint 2, then the package with AI labels.
8. **Retro.** Compare with the footage-first reels:
   - rounds per checkpoint, and picture notes that moved timing;
   - time from interview to Checkpoint 1;
   - memory incidents;
   - voice quality notes.

   File the retro in `studio/retros/`. HQ then decides decision 1.

### The generation window (the 24 GB Mac)
- **Before any VoiceStudio or LTX run,** check `memory_pressure` (free %) and `sysctl vm.swapusage`.
- **VoiceStudio** (~3 GB): runs alongside an open Premiere when free memory is 30 % or more. HQ's test on 2026-11-29: 2 lines in 47 s at 38 % free, back to 51 % once the model was unloaded (`vo_render.py` does that itself).
- **LTX** (~16 GB): run it only with Premiere and After Effects closed.
- **Never close Premiere yourself.** Ask the director to save and quit it at a point where no reel session is mid-edit, and say which run is waiting for it.
- **One window at a time:** announce it in `project.md` (`Generation window: <what>, started <time>`) and remove the line afterwards.
