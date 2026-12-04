# CR-20261203-sound-study-sound-plan-tool

| Field | Value |
|---|---|
| From | `projects/sound-study-01/` (study session; the director's request of 2026-12-03) |
| Arch version | 0.22.0 |
| Type | script · skill |
| Severity | polish (quality): the tool behind `CR-20261203-sound-study-cut-in-rules.md` |
| Status | done (v0.24.0): `scripts/sound_plan.py` and `scripts/tests/test_sound_plan.py`, after three fix lists |

## What happened
Nothing in `scripts/` plans a sound effect against the music under it:
- `sfx_prep.py` trims and normalises a file;
- `sfx_sync.py` checks the export;
- `music_gaps.py` finds gaps for voice lines;
- the level, the tuning, the room in the song and the tail are all left to a fixed dB.

The measurements and the reasons for each rule are in `projects/sound-study-01/STUDY.md`.

## Workaround used in the study
**The prototype: `projects/sound-study-01/tools/sound_plan.py`**, about 740 lines, with its test `tools/test_sound_plan.py`.

```
.venv/bin/python projects/sound-study-01/tools/sound_plan.py run plan_in.json -o <dir> [--window A,B] [--picture <export>]
```

**Input:** fps and length; the music (file, in point, gain, mode `baked` or `ig-audio`); `beats.json`; the cues. Each cue gives its kind (hit, boom, swish, whoosh, riser, shutter, pop), file, picture event, the old start and dB, and `big`.

**Steps per effect**, each written to `PLAN.md` and `plan.json`:
1. **Anchor.** The sync point goes on the strongest music onset within ±2 frames, refined to its attack on the 48 kHz waveform. A cut more than a frame off the attack gets a picture note.
2. **Repeats.** The same kind within one bar is dropped.
3. **Drop-out.** Baked music only: half a beat (0.19–0.43 s) at −24 dB before a big hit.
4. **Tuning.** Resampled to the nearest of tonic, fifth or bass note (±6 st), then measured again.
5. **Level.** Set from the song there:
   - a hit rises +4.3 dB, or adds +3 dB in its band where the song already rises that much;
   - a whoosh +6, a swish +3 in its band;
   - a riser 3 dB under the song.
6. **Findability floor.** `sfx_sync`'s own test, PSR ≥ 15, run at plan time. Booms are marked `fused` instead; see `CR-20261203-sound-study-sfx-sync-fused.md`.
7. **No clipping.** The file's peak stops at −1 dBFS and the rest becomes `clip_gain_db`.
8. **Tail.** A 60 ms fade before the next hit or effect.
9. **Frame start.** The file starts on a frame, with the sub-frame offset in its head.
10. **Mono fold.** Channels with r < −0.3 play their louder side.

**Output:** `on-top` and `cut-in` mixes. With `--window`, both are loudness-matched to −14 LUFS, `sfx_sync.py` runs on each, and `ab.mp4` is written.

**Tested:**
- **Synthetic song:** 26 checks, all pass (`tools/test_sound_plan.py`, about 5 s).
- **puja-night-2 v6d's 14 shipped effects:**
  - the on-top rebuild matches the shipped mix (level envelope r 0.997, median 0.04 dB);
  - in cut-in, 10 of 14 are kept, anchored within −0.58…+0.63 frames of their cuts;
  - the retunes measure +0 cents on target;
  - `sfx_sync` passes 4 of 5 effects in the cut-in window; the fifth is the fused boom, which its band check confirms.
- **`ig-audio` mode:** 5 of 5 pass.
- **Faults fixed on the way** (STUDY.md): booms driven to −40 dB, a buried whoosh, a clipping file, onset refinement on noise, a gliding boom read off-note, and A/B sound running 59 ms behind picture.

## Proposed change
1. **Promote:**
   - `projects/sound-study-01/tools/sound_plan.py` → `scripts/sound_plan.py`;
   - `tools/test_sound_plan.py` → `scripts/test_sound_plan.py`;
   - `tools/fused_check.py` folds into `sfx_sync.py` (the other CR).

   At promotion:
   - **Paths:** `ROOT = HERE.parents[2]` becomes `HERE.parent`, and the `sys.path` insert of `ROOT / "scripts"` becomes `HERE`.
   - **EDL input:** add `--edl analysis/edl_v<N>.json` so a reel needs no separate input file:
     - the EDL's `audio` entries gain `kind`, `event` and `big`;
     - the longest entry, or one marked `"music": true`, is the music;
     - beats come from `analysis/beats.json`;
     - `--mode ig-audio` follows the brief's audio route.
   - **Cue list for the pregate:** write `analysis/sound_v<N>/cues.json` (processed file, frame start, `clip_gain_db`, `fused_check`) for the whole reel, so the pregate's `--sfx-cues` checks the processed effects. Today the prototype writes cue lists only for an A/B window.
   - **Premiere route:**
     - processed files from `analysis/sound_v<N>/sfx/` go on A2 at `start`, with clip Level `10^((clip_gain_db − 15)/20)` (effects-playbook §F "Setting levels");
     - each drop-out is A3 audio keyframes: 0 dB at `from − 0.010`, −24 dB at `from` and at `to − 0.003`, 0 dB at `to`;
     - verify by export (reality doc Rule 2a). **Not tested in Premiere.**
2. **`CLAUDE.md` §5**, after the "Sound effects" item, add:
   > Sound plan (v0.23): `scripts/sound_plan.py run --edl analysis/edl_v<N>.json -o analysis/sound_v<N>` cuts each sound effect into the music (effects-playbook §F "Cut in"):
   > - on the music's attack;
   > - repeats inside a bar dropped;
   > - a drop-out before the big hits (baked music only);
   > - tonal hits tuned;
   > - a level from the song there;
   > - short tails.
   >
   > It writes processed files, `PLAN.md` and the cue list the pregate checks. `--window A,B --picture <export>` makes a loudness-matched A/B for the director.
3. **`SKILL.md` Phase 6**, after "Run `scripts/sfx_prep.py`…", add:
   > Then run `scripts/sound_plan.py` and place what it gives. Its picture notes (a cut more than a frame off the music's attack) go back to the cut.
4. **Optional:** promote `tools/ref_sound_measure.py` (cut-against-sound measures for references, with a chance baseline) to `scripts/`, so HQ can re-measure when the reference collection changes. Its numbers belong with `studio/reference-targets.json`.

**Follow-ups, not built.** Ideas from Real SFX's code, written fresh:
- **Check the beat grid against the kicks before snapping to it.** Real SFX marks a grid unusable when under 50 % of its beats sit within 40 ms of a kick. Our `gemini_audio_and_beat_analyzer.py` gives no confidence.
- **A low-end collision line in `PLAN.md`:** the song's 30–140 Hz band strong at a heavy hit, with the hit within 6 dB of it.

**Reels it affects:** reels that place sound effects, from their next round. None of the current reels in flight lists an effect.

**Known limits:**
- no ears: the director's A/B is the test;
- the key reading is one chroma profile per section: unclear on drones or key changes, and its r is reported;
- resampling changes a sound's length by 2^(n/12);
- the phrase-level music edits are not built.

## HQ decision
**Queued as a build** (HQ, 2026-12-03; the tool and its test were run by a review agent. Not promoted to `scripts/`).
- **What holds.** `test_sound_plan.py` passes 26 of 26. The tool makes no network calls and runs only ffmpeg and `scripts/sfx_sync.py`. Its level formula agrees with effects-playbook §F.
- **Before it can be promoted:**
  - it crashes when an effect would start before 0 s (a hook hit on the first accent can), because the start time has no guard;
  - the repeat rule can drop a `big` hit;
  - its input is a hand-written `plan_in.json`, not an EDL, and there is no whole-reel `cues.json`;
  - the hit-lift constant is hard-coded from a number that doesn't reproduce (+4.3 dB; the review gets +3.9);
  - it bakes a different gain into every file, against the `sfx_prep.py` rule that one clip gain means the same for every file (effects-playbook §F);
  - the A/B render is fixed at 25 fps, 1080×1920 and one macOS font; the search window is −1.5 to +2.5 frames, not the ±2 it states; the docstring is stale;
  - the test never exercises the fused path, and takes an `sfx_sync` WARN as a pass;
  - one reel, one sound set, 25 fps, and no Premiere placement test. The shipped effects sat 0.3–1.0 frame late in Premiere, and one frame moves a low boom's level in its band by about 11 dB, more than the margins the plan works with.
- **Queued in `studio/BACKLOG.md`.** The study session has been asked for the fixes inside its own folder. HQ promotes after they pass and the director has heard a fair A/B.
- **Update, 2026-12-03 (v0.23.3).** The first fix list is done or partly done (review agent: one gain, the window, the A/B render, the hit lift, `big` hits and the docstring done; starts before 0 s, `--edl` and the Premiere slip partly). New faults and what still blocks promotion are in `CR-20261203-sound-study-rules-settlement.md`.
- **Done in v0.24.0 (2026-12-04).** After three fix lists, each re-checked by an agent that hadn't seen the last, and HQ's own runs from `scripts/`: the tool's test passes at 23.976, 25, 29.97 and 30 fps; the shipped puja export still reads 14 of 14; puja planned with the promoted tool gives 8 found, 2 fused, and the fused check passes both. `scripts/sound_plan.py` reads a cue file beside the reel's EDL (`analysis/sound_cues_v<N>.json`; fields in `projects/sound-study-01/CUE_FILE.md`) and writes the pregate's cue list with `--cues-out`. The copy in the study's folder is now the prototype: changes go to `scripts/` by CR.
