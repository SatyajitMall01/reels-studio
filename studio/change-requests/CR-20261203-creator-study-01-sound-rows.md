# CR-20261203-creator-study-01-sound-rows

| Field | Value |
|---|---|
| From reel | `projects/creator-study-01/` (a study session) |
| Arch version | 0.21.1 when the study began; 0.22.0 at filing |
| Type | script · skill |
| Severity | workaround (a profile's sound row is filled without anyone hearing the references) |
| Status | queued as a build in `studio/BACKLOG.md` (2026-12-03): fixes asked of the study session |

## What happened
- `scripts/learn_style.py` measures loudness and true peak. Its "Music and sound (bed, level under speech, SFX)" row is in the **by-eye** table.
- Both earlier studies say so in their limits: "Nobody heard the audio" (`studio/reviews/ai-saved-pass3-2026-11-30.md`), and the craft-lesson profile's sound line was written by readers who could not hear it.
- The studio already has ears: earshot (`~/.local/bin/earshot`, MIT, local). Its `timeline` command returns sections with music and speech likelihoods, tagged events, and how often a picture cut is answered by an accent, **with the same figure at chance**. No study had pointed it at references.
- `sfx_sync.py`'s warning still holds: in a busy mix some onset is near any time, so a raw hit rate means nothing. Only the lift over chance counts.

## Workaround used in the study
`projects/creator-study-01/tools/sound_rows.py --ref-dir <videos> -o <folder>`: runs `earshot timeline --detail normal` per reference (about 35 s each), keeps each result, and pools:
- bed: share of the runtime whose section reads as music at 0.25 or more, and the mean music likelihood;
- tagged events a minute that aren't voice, by kind, only those 6 dB or more over their bed;
- cuts answered by an accent within 100 ms, the same at chance, and the lift;
- loudness and true peak.

**Controls on studio files** (is the bed measure real?):

| File | Music likelihood | Bed share |
|---|---|---|
| a voice-only stem | 0.001 | 0.0 |
| a voice-and-music reference | 0.55 | 1.0 |
| a music-led export | 0.913 | 1.0 |

**On the creator's 48 reels** (`projects/creator-study-01/analysis/sound/SOUND.md`, git-ignored):

| Measure | Median (middle half) |
|---|---|
| A music bed under at least half the runtime | 48 of 48 |
| Music likelihood | 0.64 (0.56–0.69) |
| Tagged events a minute, not voice | 13.3 (9.4–18.5) |
| … pops and clicks | 6.9 (3.1–8.6) |
| … whooshes | 1.9 (0.0–3.9) |
| … hits | 1.4 (0.0–3.7) |
| Cuts answered by an accent within 100 ms | 0.44 (0.33–0.52) |
| The same at chance | 0.24 (0.22–0.25) |
| Lift | 1.85× (1.45–2.16×) |
| True peak above 0 dBTP | 29 of 48 |

His late reels carry 15.5 events a minute against 10.6 in the early ones. That is a finding the four readers could not make ("a bed can't be judged" is in every note).

**Limits.** Event kinds are CLAP guesses on short excerpts: counts, times and levels are measurements, kinds are hints. `--detail low` runs no AST and reads every file as no music (found the hard way: the first control run returned zeros). Not tested on a song-led montage, where the "bed" is the lead.

### Correction after HQ's review (2026-12-03, v0.23.2)
- **The events-a-minute rows above are wrong and are withdrawn** (the four table rows from "Tagged events a minute" to "hits", and the sentence comparing his late and early reels). earshot tags only its most prominent onsets: 20 at `--detail normal`. All 48 files sat at exactly 20, so the "rate" was 20 divided by the length (r = −0.51 against duration). At `--detail high` (cap 96) three reels tried also sat at the cap and read 33–63 "events" a minute. The tagged count is a budget at every detail on speech-led reels; the kinds are mostly syllables read as pops. **No events-a-minute figure for this creator stands.**
- **What stands:** a music bed in 48 of 48 (three controls), cuts answered by an accent 0.44 against 0.24 at chance (earshot's own count over all onsets, not the tagged ones), and loudness and peak as a description of Instagram's re-encode, never a mix target.
- **Tool v2** (`tools/sound_rows.py`): earshot through `scripts/earshot_util.py`; a reference at the cap gets no rate, and the row prints "can't measure" when every reference is there; a missing peak is handled; a cached result is reused only at the same detail, and the tool says so; `--ours` added and run on one voice-over export (cut-accent lift 2.96×, above the references' middle half) and one song-led montage (1.44×, below; its file reads −11.5 LUFS).
- In the proposal below, read "events a minute" as "the tagged count and whether it is at the cap". A real sound-effect rate needs a detector that isn't a fixed budget: not built.

## Proposed change
1. **`scripts/learn_style.py`**: after the loudness pass, run the same listening per reference and add measured rows to `STYLE.md`: bed share, events a minute (total and by kind), cut-accent lift. Keep the by-eye sound row for what a measure can't say (which instrument, whether the voice is synthetic). HQ may import `sound_rows.py` or call earshot through `scripts/earshot_util.py`, which already pins the binary.
2. **`scripts/teardown.py --ours`**: the same rows for our export, so `COMPARE.md` shows our sound events a minute and cut-accent lift beside the reference's.
3. **`.claude/skills/learn-style/SKILL.md` §2**, add:
   > Sound is measured too (earshot, local, never its `llm` command): the share of the runtime under a music bed, sound events a minute that aren't voice, and how often a cut is answered by an accent against chance. Kinds are model guesses; counts and times are measurements. Use `--detail normal` or higher: `low` runs no music detector.

## Related
The sound study's CRs filed the same day (`CR-20261203-sound-study-*`) are about mixing our own effects into a song. This one measures references. They don't overlap.

## Conflicts
None from the tool. What it measured on this creator conflicts with the creator-explainer playbook's sound rules (every sound has a visible cause; one or two sounds in the hook; never a whoosh under text): his reels run 13 events a minute. Those rules are the director's standard and stand; the CR proposes no change to them.

## HQ decision
**Queued as a build** (HQ, 2026-12-03; a review agent ran the tool, and HQ read its counting code and re-counted its inputs. Not promoted to `scripts/`).
- **What holds.** Sound rows in a style profile are worth having: `scripts/learn_style.py` measures only loudness today. The tool works on the device through earshot, and nothing is uploaded.
- **Before it can be promoted:**
  - the events-a-minute row is capped. At `--detail normal`, the tool's default, earshot tags exactly 20 events in each of the 49 files, and the row counts only tagged events (HQ check). So the number falls as a reel gets longer, whatever is in it. Use `--detail high`, or restate the measure;
  - it hard-codes the earshot path (`sound_rows.py:27`). The studio's pinned copy is reached through `scripts/earshot_util.py`;
  - `true_peak > 0` breaks when the peak is missing;
  - a cached earshot JSON is reused without a word, so a changed setting doesn't re-run;
  - the loudness it reads is Instagram's re-encode. It can describe a reference, and can't set a mix target;
  - `--ours` has never run: it needs one studio export and one song-led montage;
  - one earshot helper shared with the sound study's work, not two.
- **Queued in `studio/BACKLOG.md`.** The study session has been asked for the fixes inside its own folder.
