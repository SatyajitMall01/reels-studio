# Sound study 01: sound effects and music as one mix

| Field | Value |
|---|---|
| Kind | Study session (not a reel). Requested by the director, 2026-12-03. Revised after HQ's review (studio v0.23.1) and its second review (v0.23.3) |
| Studio version | 0.22.0 when started; HQ decided the first CRs on 0.23.1 |
| Question | (1) Do Openverse, "Real SFX" and earshot need to be added? (2) How do sound effects get cut into a music-led reel together with the music, instead of sitting on top of it? |
| Prototype | `tools/sound_plan.py`, `tools/fused_check.py`, `tools/test_sound_plan.py`; measuring tools `tools/ref_sound_measure.py`, `tools/derive_constants.py`, `tools/shipped_stems.py` |
| A/B | `renders/ab_puja/ab.mp4` (git-ignored): puja-night-2, 27–43 s. **A is the shipped export's own sound.** B is the cut-in rebuild. `renders/ab_puja_ig/ab.mp4`: the same A against B planned for Instagram's library audio (no drop-out) |
| Change requests | `CR-20261203-sound-study-cut-in-rules.md`, `…-sound-plan-tool.md`, `…-sfx-sync-fused.md` (decided by HQ), and the follow-up `CR-20261203-sound-study-rules-settlement.md` |
| Promoted | Studio v0.24.0 (HQ): `scripts/sound_plan.py`, `scripts/fused_check.py`, `scripts/tests/test_sound_plan.py`. Those copies are the source from now on; `tools/` here is the prototype, and a change goes to HQ as a CR. Cut-in sound is a brief option on a music-led reel, off by default; the first reel to turn it on is the Premiere pilot |
| Director's verdict | 2026-12-03, on the rebuilt A/B: "Yes, B is better". On the Instagram-audio A/B (no drop-out): "Yes, B still better". The CRs waited on this; HQ applies or queues them |

The repo is public: this file names no reference, creator, shortcode or song. Per-reference numbers are in `analysis/`
(git-ignored).

## What HQ's review changed (read this first)

**The first A/B was not a fair test, and it's withdrawn.** Its "on top" side was my rebuild, not the shipped mix, and it put every shipped effect 21–41 ms early against the song:
- the music was aligned to the export;
- the effects were placed at the script's times.

`tools/shipped_stems.py` measured where Premiere really put all 14 effects: each **clip start snapped to the nearest frame** (a tie to the later one), **plus a constant 21.33 ms** (1024 samples). That delay is the AAC export's, and the music carries it too. The model fits every effect within 0.02 ms.

The early placement made the climax boom *cancel* against the song's low end in the rebuild. So my first claim that the shipped boom was "buried" described the rebuild, not the reel:
- **on the real export, the shipped boom adds +7.5 dB** to its 80–103 Hz band;
- `sfx_sync` passes all 14 shipped effects.

**The new A/B:**
- **A is the real export's sound.**
- **B is the cut-in rebuild in the same time base**, with the same natural sound taken from the effects-only `_IG` upload. Six spans were patched where subtraction left traces.
- Both halves are loudness-matched (−14.0 LUFS, the same limiter).
- Sound against picture, measured: A +1 ms, B 0 ms.

**Two numbers were re-derived, with the working** (`tools/derive_constants.py`; both measurement runs give the same figures):
- **The lift at a hit cut is +3.9 dB** (music-led cuts on a top-10 % hit, n 439; p25–p75 +1.5…+6.3). The first "+4.3 dB" was the top-3 % subset (n 181) and didn't say so.
- **The hit lands +0.47 frame after the cut** (music-led top-10 % hit cuts, n 439; p25–p75 −0.65…+1.36). The first "+0.41" pooled speech-led reels in.

**"77 of 111 references use no sound effects" is from readers' notes, not a measurement.**

## Short answer

1. **The three tools.** Nothing new to install.
   - Openverse and earshot are already in the studio (v0.11.0).
   - HQ isn't adding Real SFX. It mixes outside Premiere, its library is UI sounds, its repo has no licence file, and its levels are fixed per role.
   - Its ideas worth keeping are built into the prototype or proposed: mono fold, a kick check on the beat grid, a low-end clash check.
2. **On the shipped puja-night-2 mix**, the effects sit on the song like this. Measured through the placement model, which matches the real export within 0.6 dB at the booms:
   - **Timing is close, not exact.** 9 of 14 land within a frame of a music onset, most 0.5–1.4 frames *after* the song's own attack.
   - **One level for every effect**, wherever the song is. The whooshes stand 5.6–13.2 dB over the song in their own band; the swishes −3…+4 dB.
   - **No room is made** for the two big hits. The song plays straight through them.
   - **Untuned booms.** The boom's hit is A# (57 Hz); the song's bass at those hits is B and G#.
   - **Repeats.** Five identical swishes in 3.2 s, one a beat.
   - **The boom is not buried:** it adds +7.5 to +8.2 dB in its band.
3. **The director's saved references** (42 music-led of 111, 827 cuts):
   - a cut lands on a top-10 % music onset 53.1 % of the time, against 42.5 % by chance;
   - 16 of the 42 pull the music out for 0.19–0.43 s (median 0.27 s, 23.9 dB down), and 85 % of those drop-outs end on a hit;
   - the mix lifts +3.9 dB at a hit cut.
4. **The prototype plans each effect against the song** and checks the result with the studio's own `sfx_sync.py`, plus a band check for the hits `sfx_sync` can't separate. **The director's ear on the A/B is the real test: "Yes, B is better"** (2026-12-03). On the Instagram-audio A/B, with no drop-out: **"Yes, B still better"**. Each verdict is on B as a whole, so which change carries it isn't known.

## Part 1: the three tools

| Tool | Status | What was tested here | Verdict |
|---|---|---|---|
| **Openverse** | Already have: `scripts/sfx_fetch.py` (v0.11.0) | Nothing relevant to mixing | Already have |
| **earshot** (MIT, pinned `4ac3d2a`) | Already have: `rank`, `find`, `sheet`, `sfx render` | • `measure --music` gives the same keys as the prototype on the same song windows (E major r 0.857; C# minor r 0.697).<br>• `sfx render --pitch` on `cut_hit/sub` moves only the first 60 ms (151 → 208/227/291 Hz); the body stays at 92 Hz.<br>• `critique` scores the first A/B's two windows identically (1.0, 20 of 20 in range).<br>• `llm`: never (it uploads audio) | Already have. Optional key cross-check; don't tune with `--pitch`; don't judge mixes with `critique` |
| **Real SFX** (github.com/Clipwing/skills, `skills/real-sfx`) | Not installed. Code read as text through the GitHub API | No LICENSE file (the README says "Scripts: MIT"). 7.0 MB, 936 audio files (78 UI cues × styles).<br>• moments from frame differences;<br>• reads HyperFrames `data-start` and GSAP;<br>• fixed peak level per role;<br>• a manual broadband duck;<br>• snaps hits to beats ±50 ms after a kick check;<br>• retunes UI sounds only;<br>• folds anti-phase stereo; flags low-end collisions.<br>Optional downloads include a 2.75 GB model run with `trust_remote_code` | Not added (HQ, v0.23.1). Ideas taken: mono fold (built); kick-checked grid and low-end collision (proposed) |

## Part 2: measured findings

**Evidence.**
- **References:** `projects/_hqtest/references/` (read-only, Python run with `-I`), cut times from their `learn_style.py` reports. **Music-led** means speech in under 20 % of the reel. Chance: the same measures at the cut times shifted ±0.3–1.2 s, 20 draws.
- **Our reel: puja-night-2 v6d.**
  - `_v6d_mix` is the archive mix with the guide song baked in.
  - `_v6d_IG` is the effects-only upload: puja was posted with Instagram's library song, so on Instagram the effects play under the library audio at Instagram's own level.
- **men-sit-alone's `deliver/`** has no effects and silent audio: not usable as a "before".

| Question | Measured | So |
|---|---|---|
| **Timing: the picture event or the beat grid?** | Music-led cuts land on a top-10 % music onset 53.1 % of the time, against 42.5 % by chance. Within ±1 frame of a beat-tracker beat: 19 % against 15 %. On a hit cut, the onset's strength peaks **+0.47 frame** after the cut (p25–p75 −0.65…+1.36) | Sound and cut meet on the **music's own attack**, not on the grid. An effect goes on that attack, so it fuses with it |
| **Room in the music** | No broadband dip before cuts (a dip of 6 dB or more: 38 % against 39 % by chance). **Drop-outs:**<br>• 16 of 42 music-led reels have them, 59 in all;<br>• 0.27 s median (p25–p75 0.19–0.43), 23.9 dB down;<br>• 85 % end on a hit, 20 % on a cut | Take turns: the big moment gets a drop-out of half a beat and comes back on the hit. This is an edit of the music, not ducking (see the follow-up CR) |
| **Pitch** | Puja's song: E major (r 0.856) at the climax, C# minor (r 0.704) at the hook, matching earshot. Bass at the two big hits: B and G#. The boom's hit is A# (57 Hz) | Tonal hits are tuned at their hit to the nearest of tonic, fifth or bass note, and measured after: B +0 cents, G# +0 cents, E +0 cents |
| **Level against the song there** | References: +3.9 dB lift at a hit cut. Puja: the song alone, with the drop-out, already lifts +9.9 and +15.5 dB at the two big hits. A whoosh at +3 dB in its band was buried by `sfx_sync`'s own test; a pure-tone pop isn't found even 9 dB up (see below) | Booms add weight in their strongest band only. Every other effect must pass `sfx_sync`'s own test at plan time, searched the way the pregate searches, or the plan says "buried" |
| **Phase of a low hit** | One frame moves a boom's contribution in its band by about 11 dB (HQ), and the plan's slip table agrees. Puja's two booms, after alignment (moved +4.25 and +6.0 ms; the second at the edge of the ±6 ms search):<br>• within ±10 ms, what they add changes by up to 3.5 dB;<br>• at ±40 ms (one frame), by 10–12 dB (+0.2…+11.9 and +1.7…+10.5 dB) | A low hit's level is only as good as its placement. The frame-aligned file start (no snap) and the measured export delay are what hold it; a slip of a frame undoes the level plan. The search stays within ±6 ms on purpose: further would move the hit off the song's attack |
| **How many** | Readers' notes: 77 of 111 references have no effects. Puja shipped 14 in 55.6 s; the repeat rule keeps 10 | The brief's effect list sets the count; the script only thins repeats |

## The A/B: what it shows and what it doesn't

**It shows:**
- the shipped mix (A, the real export's sound) against the same 16 s planned the cut-in way (B);
- the same picture, the same natural sound, the same loudness (−14.0 LUFS, the same limiter), and the same effect files.

In B, the effects:
- sit on the song's own attacks;
- the boom is tuned and phase-aligned;
- the music drops out for 0.32 s before the climax hit;
- three of five repeated swishes are gone, and tails are shorter.

**The climax boom on both sides,** read the same way (what it adds to its 80–103 Hz band over its first 250 ms):

| Side | What the boom adds |
|---|---|
| A, real export | +7.5 dB |
| A, on-top rebuild through the placement model | +8.1 dB (a check that the model matches) |
| B, the plan | +6.3 dB |
| B, the window | +6.5 dB, fused check PRESENT |

**It doesn't show:**
- **A Premiere export of B.** B is a rebuild. Premiere's placement is modelled (14 of 14 shipped effects within 0.02 ms), but no cut-in reel has been through Premiere.
- **What Instagram plays.** Puja went out with Instagram's library song added at upload, which can't take a drop-out. That case has its own A/B, `renders/ab_puja_ig/ab.mp4` (made on the director's ask, 2026-12-03):
  - the same A;
  - B is the `ig-audio` plan: the song untouched, the same effect levels, tuning and placement, and no drop-out;
  - `sfx_sync` passes 5 of 5 effects in B, the climax boom among them. Without a drop-out it isn't fused;
  - the climax boom adds +6.3 dB to its band, against +7.5 in A;
  - sound sits on its window to the sample in both halves, at −14.0 LUFS;
  - the director's verdict: "Yes, B still better".

  Both halves still use the guide song at the archive mix's level. On Instagram, the song's level against the effects is Instagram's.
- **A rule.** The levels are first values from the references and one reel.
- **Exact loudness in B's drop-out.** B's natural sound is the shipped stem with six spans (five swishes, the riser) filled from neighbouring ambience, because subtraction cancels them only 10–11 dB.
- **Level for level.** Hook boom −24.4 dB against −15 shipped; climax boom −19.5 against −15; whooshes −13.9…−15.9 against −13…−15; swishes −10.2…−14.6 against −13 (dB on the original file).

## What the prototype does

For a reel: `tools/sound_plan.py run --cues projects/<reel>/analysis/sound_cues_v<N>.json -o <dir> [--mode ig-audio]`. The EDL gives the shot times (any of the studio's six timings) and the cue file gives the effects (`CUE_FILE.md`). For the study's A/B: `run plan_in.json -o <dir>`. A missing field is one plain message, never a traceback.

**Time base.** Everything is in export time; picture events are in picture time. A clip at timeline time S sounds at snap(S) + delay.

Per effect:
1. **Anchor.** The strongest top-10 % music onset within ±2 frames, centred on the event, refined to its attack. Else a beat; else OFF-MUSIC. A music attack more than a frame off the cut is a picture note for the director, never a re-cut.
2. **Repeats.** The same kind inside a bar is dropped. A `big` cue is always kept.
3. **Room** (baked music only). Half a beat at −24 dB before a big hit, written as A3 keyframes in `cues.json`. One drop-out per moment: hits within 2 frames share it. It never covers another effect's first 250 ms or another drop-out: it is shortened to clear them, and skipped with a note under 0.19 s. Never before 0 s.
4. **Pitch.** Retuned to the nearest of tonic, fifth or bass note, then measured again.
5. **Level.**
   - Hit / boom: the +3.9 dB lift, or +3 dB in its strongest band where the song already lifts that much, or where there's under 0.3 s of song before the hit to measure a lift on (a hit in the reel's first moments).
   - A level that lands on the −40 dB floor gets a note; a level that can't be set stops the run with a plain message.
   - Whoosh +6, swish +3 dB in its band.
   - Riser 3 dB under the song.
   - An audible floor: the effect's loudest moment no more than 12 dB under the song's median there.
   - `sfx_sync`'s test (PSR ≥ 15, peak within 1.5 frames, the reel's real mix ±0.3 s around) at plan time. Booms under PSR 9 are marked `fused` and given a band check (`fused_check`).
6. **Phase.** A low hit is moved ±6 ms at most to where it adds to the song's low end; its band gain at slips of ±5…±40 ms is reported.
7. **Tail.** A 60 ms fade before the next effect and the next music hit.
8. **Placing.**
   - The file starts on a timeline frame (`start_frame`; 23.976 and 29.97 are 24000/1001 and 30000/1001), with the sub-frame offset in its head; a start before 0 s trims the head.
   - **Files peak at −3 dBFS and the level is the clip's `gain_db`.** That's `sfx_prep.py`'s one-gain rule, chosen over baking a level into each file so the editor can move a level in Premiere without re-rendering, and so the pregate reads one clip level the same way for every file.

**Outputs:**
- `plan.json` and `PLAN.md`;
- `sfx/`;
- **`cues.json`** (whole reel: fps, timeline starts and frames, clip levels, A3 drop-out keyframes, fused checks; `sfx_sync.py` reads it as a cue sheet);
- float-WAV mixes (a mix over 0 dBFS is reported, never clipped);
- with `--window` / `--on-top-audio` / `--picture`: the A/B, at the picture's own frame rate and size.

**`tools/fused_check.py`** reads a fused hit at 16 kHz with the plan's own band function:
- **Align first.** It matches the export to the plan over the song before the hit (1 ms steps, ±100 ms) and reports the offset. A whole export 20 ms late still reads PRESENT, because the boom still sits on the song's hit. More than 2 frames off, or no match (r < 0.8), reads CANNOT CHECK.
- **CANNOT CHECK** also outside the export, or when the calibration fails (band gain against broadband gain over 3 dB, or the level curve r < 0.8).
- **The sound itself** (third review). The plan keeps its mix without the hit around it (`fused_ref/<id>.wav`). The check lines the export up to it to the sample, takes it away, and matches what's left against the hit's own file, ±6 frames.
  - It must be the planned sound (match r ≥ 0.6), on its frame (within half a frame) and at its level (±3 dB).
  - Else it reads OFF PLAN, or MISSING if nothing is left.
  - Why this and not the alternatives:
    - a wider slip table reads level only, so it can't tell a tone from a boom;
    - an envelope shape can be matched by another sound;
    - what's left after taking the plan away is the hit itself, so its frame, its identity and its level are all read directly.
- **The band, as heard:** PRESENT / MISSING within ±min(2 dB, half the planned gain); OFF PLAN louder or quieter than planned.
- **A boom alone slipped under half a frame** (which a frame-aligned file can't do in Premiere) is judged by its band, as the slip table predicts. One frame or more reads OFF PLAN, "N frames late".
- **A plan from before 2026-12-04** has no residual reference: its PRESENT goes to the pregate as WARN.
- **Output.** It writes `fused_check.json` with a verdict and a `pregate` line per cue. It exits 0 (PASS / SKIP), 1 (FAIL) or 3 (WARN). What the pregate should do with it: `PREGATE_FUSED.md`.

## How it was tested

**Synthetic song** (`tools/test_sound_plan.py --fps 23.976 | 25 | 29.97 | 30`: 93 checks, all pass at each rate):
- **Anchor:** the boom on its accent within 1 ms; an onset 1.8 frames from the event taken, one 2.4 frames off refused.
- **Repeats:** swishes dropped; a `big` boom kept inside the bar.
- **Head trim:** a riser starting before 0 s is trimmed, with no crash.
- **Room and pitch:** a half-beat drop-out; F# → E.
- **Placing:** every start on a frame, export start = start + 21.33 ms, sync point on its anchor (≤ 1.5 ms).
- **One gain:** every file at −3.00 dBFS.
- **Room rules:**
  - a big hit at 0 s gets a level, no NaN and no drop-out, and the plan says why;
  - of two big hits 0.2 s apart, only the first gets a drop-out;
  - two hits on one anchor share one drop-out, measured at −24.0 dB, not −48;
  - in every plan, no drop-out covers another effect or drop-out.
- **Outputs:** `cues.json` with fps and frames; no NaN in any JSON; `ig-audio` with no drop-out.
- **Cue file:**
  - events from `at.cut` and `at.t`;
  - the six EDL timings read the same;
  - missing fields, an unknown shot, a missing fps, `--edl` alone and a bad plan JSON each give a plain message, with no traceback.
- **Inputs** (third review): 16 wrong-typed or out-of-range inputs each give a plain message, with no traceback.
  - 11 in a cue file, among them a string in `at.t`, `in` or `gain_db`, `music.in` null, a bad or missing beats file, a zero-length EDL, `in` past the file's end and fps −25.
  - 5 in a plan JSON.
  - Three problems in one file come back in one message.
  - With no beats file at all, the plan says so in its notes.
- **Ids:** an id with `..` is refused and nothing is written outside `-o`; a path resolving outside `-o` is refused.
- **A late song:** a boom on the first note of a song that starts at 3 s gets no lift against the silence and no drop-out over it.
- **The A/B's concat list** works in a folder with an apostrophe.
- **`sfx_sync` agrees with the plan:** 6 PASS, plus one tonal pop the plan itself called buried, which `sfx_sync` fails. A WARN no longer counts as a pass.
- **The fused check, at a real level.** The song has its own sub hit on the accent, so the boom adds +7.7 dB in its band; puja's add +6.3 and +6.8.
  - PRESENT in the plan's mix; MISSING without the boom; OFF PLAN doubled.
  - The whole mix 20 ms late reads PRESENT, with the offset measured at 20.0 ms.
  - The boom alone 5 and 10 ms late reads what its slip table predicts (OFF PLAN, PRESENT).
  - 1, 2, 3, 4 and 5 frames late reads OFF PLAN with the frame count, at every rate.
  - A 90 Hz tone in its place, at half and at full level, reads "not the planned sound" (r 0.27).
  - CANNOT CHECK on a music-less mix and outside a window.
  - A plan with no residual reference sends PRESENT to the pregate as WARN.
  - The CLI writes `fused_check.json` and exits 0, 1 (missing; 3 frames late) or 3.

**puja-night-2 v6d:**
- **The placement model** fits all 14 shipped effects within 0.02 ms.
- **The model rebuild against the real export:** within 0.6 dB at both booms' bands.
- **`sfx_sync` on the A window** (the real export): 8 of 8 PASS.
- **B window:** 4 of 4 PASS, and the fused boom PRESENT (+6.5 dB against +6.3 planned).
- **`ig-audio` B window:** 5 of 5 PASS.
- **Second review re-run** (the fixed tool, both modes): the same plan as the A/B the director heard in every decision. The same effects are kept, every start lands on the same frame, and every drop-out is the same.
  - **Not bit-identical** (HQ's check): anchors within 0.02 ms, clip levels within 0.06 dB, 9 of 10 effect files bit-identical.
  - **The music bed differs at −33 dB.** The reader now seeks after `-i`, and on the song's MP3 the two decodes differ at −29 dB with no whole-sample shift.
- **The cue-file route:** `analysis/puja/sound_cues_v5.json` on EDL v5 gives the same plan as the hand-written one: anchors within 0.1 ms, levels within 0.01 dB, the same frames.
- **The fused check on puja's own plan** (third review, with the sound match):
  - as planned: both PRESENT, the sound found at r 0.999, level 0.0 dB;
  - the whole mix 20 ms late: PRESENT, with the offset measured;
  - the climax boom 5 and 10 ms late: PRESENT;
  - 1–5 frames late: OFF PLAN with the exact count. HQ's 160 ms case read PRESENT before, at +6.1 against +6.3;
  - a 90 Hz tone in the hook boom's place: OFF PLAN, r 0.31;
  - missing: MISSING;
  - doubled: OFF PLAN, +6.0 dB;
  - the same through AAC 256k at −2 dB (r 0.999, level within 0.02 dB).
- **The fused check on the shipped export:**
  - against the `ig-audio` plan: OFF PLAN, 5.3 dB louder (the upper bound working);
  - against the baked plan: CANNOT CHECK, level curve r 0.53, because the shipped mix isn't that plan.

**Faults found and fixed after HQ's review:**
- the on-top rebuild's placement (above);
- the plan-time findability searched only the effect's own stretch: a pop matched the next kick's click 2.4 frames off;
- band targets in a band the song leaves empty set effects near −40 dB: there's now an audible floor, and booms use their strongest band;
- a centred attack window read instant attacks 2.4 ms early once a head pad sat in front;
- 24-bit mixes clipped and added harmonics in a boom's band (+13 dB);
- the ±2-frame search was −1.5…+2.5;
- a `big` hit could be dropped as a repeat;
- a start before 0 s crashed;
- the A/B render hard-coded 25 fps, 1080×1920 and one font.

**Faults found and fixed after HQ's second review** (each reproduced first, except where noted):
- a big hit at 0 s got a NaN lift and fell to −40 dB with no note: it now gets the weight rule, a reason, and no drop-out without room;
- a drop-out could mute the song under another hit (the first of two big hits fell to −40 dB), and two on one anchor stacked to −48 dB: one drop-out per moment, clear of other hits;
- starts rounded to 10 µs fell off their frame at 30, 29.97 and 23.976 fps (2, 7 and 7 failures), and the test expected 25 fps: starts are now kept to the nanosecond with `start_frame`, and NTSC rates are exact;
- `--edl` read no studio EDL: a cue file beside the EDL now gives the effects, and the reader takes all six EDL timings;
- `fused_check` exited 0 on "cannot check" and wrote no JSON: it now writes `fused_check.json` and exits 0, 1 or 3;
- a whole mix 20 ms late read OFF PLAN: it now aligns first. A boom alone 20 ms late reading PRESENT reproduced too, and is kept on purpose (see above);
- the fused test sat at +15.3 dB: it now runs at +7.7;
- `ROOT` assumed the study folder, and the test wrote into it: the root is found by `scripts/sfx_sync.py`, and the test writes to a temporary folder (`--out`);
- the reader's `-ss` before `-i` dropped the first 1,024 samples of an audio-only AAC file (`analysis/ss_check/`). This wasn't reported against `sound_plan.py`; it was found while checking HQ's `sfx_sync` note. No study number was affected: the music is MP3, and the exports are MP4 with video.

**Faults found and fixed after HQ's third review** (each reproduced first):
- **A late boom and a wrong sound passed.** The band check passed a boom 3–4 frames late, and a tone at the boom's level would have passed too. On puja my 90 Hz tone at 0.7× the boom's level read OFF PLAN (too loud), and a tone at its level reads right. It now matches the hit's own sound in what's left after taking the plan away.
- **A cue id went into a file name unchecked.** `../../escaped_evil` wrote outside `-o`. Ids are now checked, and every written path must resolve inside `-o`.
- **11 inputs gave tracebacks**, a missing beats file was ignored, and fps −25 was accepted. Every field is now type- and range-checked up front, and every problem comes back in one plain message.
- **A song starting at 3 s with a boom on its first note** read "+121.3 dB" of lift and got a drop-out over silence. Silence before the song now counts as no song.
- **`cues.json` skipped the NaN clean-up**, and an apostrophe in `-o` broke the A/B's concat list.

## Not tested, or not known

- **One listen, one verdict.** The director picked B over A ("Yes, B is better"). B changes several things at once (effects on the song's attacks, levels set against the song, a tuned and phase-aligned boom, a drop-out, fewer repeats, shorter tails), so the verdict doesn't say which of them matters. The drop-out can't happen with Instagram's library audio. On the `ig-audio` A/B (`renders/ab_puja_ig/ab.mp4`), which leaves it out, the director still picked B ("Yes, B still better"), so the cut-in wins without the drop-out too. Which of the remaining changes carries it is still not known.
- **No Premiere run** of a cut-in plan: placement is modelled from the shipped reel, not tested on a new one.
- **One reel, one sound set** (the Gemini starter sounds). The real reel is 25 fps; the other three rates are tested on the synthetic song only.
- **`sfx_sync` doesn't find a pure-tone pop.** Its whitened correlation needs broadband content: the synthetic 1.2 kHz pop wasn't found even 9 dB up. Tonal UI pops and bells may need the band check too.
- **The key reading** is one chroma profile per section: unreliable on drones or key changes, and its r is reported.
- **Resampling changes a sound's length** by 2^(n/12).
- **Not built:** phrase-level music edits, a kick check of the beat grid, a low-end collision line.

## Files

| Path | What |
|---|---|
| `tools/ref_sound_measure.py` | The reference measures, now with per-cut hit offsets. Output in `analysis/refs/`, `analysis/refs_v2/` |
| `tools/derive_constants.py` | Every reference number with its population. Output in `analysis/constants_refs*.md` |
| `tools/shipped_stems.py` | Where Premiere put each shipped effect, plus the natural-sound stem. Output in `analysis/puja/shipped/` |
| `tools/sound_plan.py`, `tools/fused_check.py`, `tools/test_sound_plan.py` | The prototype, its band check and its test (`--fps`, `--out`; a temporary folder by default) |
| `CUE_FILE.md` | The proposed sound cue file a reel writes beside its EDL, with puja's worked example |
| `PREGATE_FUSED.md` | What the pregate should see for a fused cue, from `sfx_sync` and from `fused_check` |
| `analysis/ss_check/` | The `-ss` check: a click lost from an audio-only AAC file |
| `analysis/puja/` | Puja's cue list and plan inputs; `sound_cues_v5.json` and `plan_from_cues_v5/` (the cue-file route) |
| `renders/ab_puja/`, `renders/ab_puja_ig/` | The plans, processed effects, mixes, windows, checks and `ab.mp4` |
