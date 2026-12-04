# CR-20261203-sound-study-rules-settlement

| Field | Value |
|---|---|
| From | `projects/sound-study-01/` (study session; the director's request of 2026-12-03) |
| Arch version | 0.23.1 when HQ reviewed; the studio is at 0.23.2 as this is written |
| Type | rule |
| Severity | polish (quality) |
| Status | done (v0.24.0): cut-in sound is a brief option on a music-led reel; the first reel to use it pilots it in Premiere |
| Goes with | `CR-20261203-sound-study-sound-plan-tool.md`, `CR-20261203-sound-study-sfx-sync-fused.md` (both queued) |

## What happened
HQ's review of the cut-in rules found five lines in the current rule files that the proposed text met without settling, and three numbers that needed their source stated. This CR proposes wording for each. It also records what changed in the evidence since the first CR (`projects/sound-study-01/STUDY.md`, "What HQ's review changed").

1. **The A/B is now fair.** Its A side is the shipped `puja-night-2_v6d_mix` export's own sound. The first A/B's rebuild put the effects 21–41 ms early: Premiere snaps each clip start to the nearest frame, and the AAC export plays all audio 21.33 ms late. That made the shipped boom look buried. **It isn't:** it adds +7.5 dB to its 80–103 Hz band, and `sfx_sync` passes all 14 shipped effects.
2. **Numbers, with their source** (`tools/derive_constants.py`):

   | Number | Source |
   |---|---|
   | Lift at a hit cut: **+3.9 dB** | Music-led cuts on a top-10 % hit, n 439. The "+4.3" was the top-3 % subset |
   | The hit lands **+0.47 frame** after the cut | n 439. The "+0.41" pooled speech-led reels in |
   | **77 of 111** use no effects | Readers' notes, not a measurement |

## Workaround used in the study
None in a reel. The prototype applies the wording below; nothing in the rule files changed.

## Proposed change
One proposal per conflict. Each keeps today's rule as the default and adds the cut-in step as an option the brief turns on. Nothing changes for a reel that doesn't plan its sound with `sound_plan.py`.

**1. The fixed −14 to −18 dB for A2 (`CLAUDE.md` §3, A2 row).** Today:
> From `assets/sfx/`, on B-roll entries and graphic reveals, −14 to −18 dB.

Proposed:
> From `assets/sfx/`, on B-roll entries and graphic reveals. Default −14 to −18 dB. A music-led reel whose brief turns on "cut-in sound" takes each effect's level from `scripts/sound_plan.py` (effects-playbook §F "Cut in"), set against the song at that moment. The director's −13 dB swishes stay the starting point, and the plan reports any move from it.

**2. "No ducking" on a music-led reel against the −24 dB drop-out.** The lines: `CLAUDE.md` §3 A3 row ("Music-montage: lead track, peaks −1 to −3 dB, no ducking"), §4c ("Music on A3 at full level … and no ducking"), `SKILL.md` Phase 6 ("music-montage: music leads, peaks −1…−3 dB, no ducking"), and the cinematic-montage playbook ("The music leads. Peaks −1…−3 dB, no ducking").

A drop-out isn't ducking. Ducking follows another track's level all the time; a drop-out is a single edit of the music at one planned moment, like a cut. Proposed: keep every "no ducking" as it is, and add one sentence after each:
> A planned drop-out (effects-playbook §F) isn't ducking: it's an edit of the music at one moment, listed in the brief's effect list like any designed move.

The drop-out goes on the effect list, so the existing restraint rule (effects-playbook §0: two or fewer designed moves per reel) counts it.

**3. The 0.5–1 s drop-out row already in effects-playbook §F** ("Emotional turn | music drops out for 0.5–1 s (silence is an effect)"). The new drop-out is a different move: shorter, and ending on a hit, where the existing row is a held silence. Proposed: keep the row, and add one below it:
> | Big hit (hook, climax), brief's choice | music out for half a beat (0.19–0.43 s; the references' median 0.27 s) at −24 dB, back on the hit; a riser leading in plays inside the gap. Not possible with Instagram's library audio | same |

**4. The director's −13 dB swishes** (cinematic-montage playbook: "At about −13 dB in the mix, the level the director asked for in puja-night-2"). Proposed: keep the sentence, and append:
> With a sound plan, −13 dB is the starting level: `sound_plan.py` reports the swish's level in its own band and whether `sfx_sync` finds it. A move of more than 3 dB from −13 goes to the director as an A/B before it ships.

In puja the plan moved swishes −0.2…+2.7 dB on the original file, so this changes nothing there.

**5. "Move the cut, not the sound" against "never re-cut approved sections" (`CLAUDE.md` §1).** The prototype already does this: a cut more than a frame off the music's attack is a picture note in `PLAN.md`, never an automatic re-cut. Proposed wording for effects-playbook §F, replacing the first CR's rule 1 sentence ("A cut more than a frame off the music's attack is moved, not the sound"):
> The sound stays on the music's attack. A cut more than a frame off it becomes a note in the round's proposal. The editor moves the cut only on the director's yes, and never in an approved section (`CLAUDE.md` §1).

**6. Numbers in the rule text.** Wherever the first CR's wording gave "+4.3 dB", use **+3.9 dB** ("the median lift at a music-led hit cut, n 439, `projects/sound-study-01/tools/derive_constants.py`"). Drop "+0.41 frame", or give "+0.47 frame (n 439)". Write "77 of 111 saved references use no sound effects" as "readers' notes on the 111 saved references found no sound effects in 77".

**Reels it affects.** None until a brief turns on "cut-in sound". Today's defaults are unchanged.

## HQ decision
**Accepted in part; it lands with the tool** (HQ, 2026-12-03, checked on studio v0.23.2. A review agent ran the tools, measured both A/Bs from their audio and located every quoted line; HQ re-measured the loudness and spot-checked four file claims).
- **The director's verdict.** They picked B, the cut-in mix, on both A/Bs: with the music drop-out and, on the Instagram-audio version, without it. The study session recorded both in `STUDY.md`; HQ did not hear them said. Cut-in sound is the direction for music-led reels.
- **Both A/Bs are fair.** A matches the shipped export's own sound for 27–43 s (correlation 0.9995). The halves sit at −14.1 and −14.0 LUFS on the first A/B and −14.1 and −14.1 on the second, where B's music is untouched. Limits: A always plays first and the halves are labelled; the hook, where the plan lowers the boom most (9.4 dB), is outside the window.
- **HQ's own correction.** The v0.23.1 decision read the shipped boom at +11.4 dB in its band and blamed a one-frame slip in Premiere. Against a like-for-like mix it reads +7.5 dB (+7.7 by subtracting the boom from the export). The +11.4 was read against a mix that lacks the shipped riser's sub-hit. The offset is Premiere snapping each clip start to a frame, plus the AAC export's 21.33 ms delay.
- **Accepted as wording, to go in when the rule text does:** item 2 (a planned drop-out isn't ducking: the four "no ducking" lines keep their wording and gain the sentence), item 5 (a cut off the music's attack is a note, moved only on the director's yes and never in an approved section) and item 6 (+3.9 dB, +0.47 frame and n 439 all re-derive; "77 of 111" as readers' notes).
- **Accepted in substance, blocked on the tool:** items 1, 3 and 4 name `scripts/sound_plan.py`, which isn't in `scripts/`.
- **What the wording still misses** (HQ writes these when it lands):
  - the designed moves named in CLAUDE.md's opening list and effects-playbook §0 are picture moves only, so the drop-out has to be added there before "counts as a designed move" means anything. Puja's plan has two drop-outs, which with other moves can pass the §0 limit;
  - SKILL.md Phase 6 and effects-playbook §F each state the A2 levels a second time, and need the same sentence as CLAUDE.md §3;
  - "effects-playbook §F, Cut in" doesn't exist yet;
  - item 4's swish range is stale (the plan now moves swishes −1.6 to +2.9 dB).
- **Why the tool can't be promoted yet** (the review agent's runs):
  - `scripts/sfx_sync.py` fails both fused booms on the plan's own mix, so a cut-in reel can't pass the pregate until the fused check lands with the tool;
  - a big hit at 0 s gets no lift (not a number) and falls to −40 dB with no note; of two big hits 0.2 s apart, the second's drop-out mutes the song under the first; drop-outs on one anchor stack to −48 dB;
  - `--edl` reads no studio EDL: none of the studio's 107 carries an effect `kind` or `big`, so the cues need a file of their own;
  - the test passes 42 of 42 at 25 fps and fails 2, 7 and 7 cases at 30, 29.97 and 23.976 fps;
  - `fused_check.py` exits 0 on "cannot check" and writes no JSON; a planned mix 20 ms late reads "off plan" while the boom alone 20 ms late still reads "present";
  - nothing has been placed in Premiere from a plan.
- **Queued in `studio/BACKLOG.md`.** The study session has a second fix list. HQ promotes the tool, the fused check and this wording together, as one minor version, and the first music-led reel after that pilots it.
- **Update, 2026-12-04: the second fix list re-checked; still not promoted** (an independent review agent's runs; nothing applied, studio at v0.23.3).
  - **Holds:** no not-a-number or silent −40 dB at 0 s (13 plans); the music never drops below −24.0 dB (26 arrangements); the test passes 64 of 64 at 23.976, 25, 29.97 and 30 fps; 100 of 107 EDLs read and 106 with the fps given; `fused_check.py` exits 0 / 1 / 3 as tabled; the `scripts/sfx_sync.py` line-72 fault is real (audio-only AAC: 31,659 of 32,000 samples, a click at 10 ms gone) and `-ss` after `-i` fixes it with the real puja export bit-identical.
  - **Blocks promotion:**
    1. `fused_check.py` passes a boom 3–4 frames late (puja, 160 ms late: +6.1 against +6.3 dB, exit 0). `frame_blind` tests only one frame each way. It reads band level, not the sound: a 90 Hz tone in the boom's place also reads present.
    2. A cue `id` goes unsanitised into a file name, so a cue file can write outside the `-o` folder.
    3. Wrong-typed cue values still give tracebacks (11 found: a string in `at.t`, `in` or `gain_db`, `music.in` null, a bad beats file, an empty EDL, `in` past the file's end); a missing beats file is ignored without a word; a negative fps is accepted.
    4. A song that starts after 0 s with a boom on its first note: "song already lifts +121.3 dB" and a drop-out over silence.
  - **"Puja re-plans identical" holds in part:** same effects kept, anchors within 0.02 ms, clip levels within 0.06 dB, 9 of 10 effect files bit-identical; the music bed differs at −33 dB after the decode fix.
  - **HQ's promotion patch is not built.** The agent building it stopped when the account ran out of usage credits. The rule wording is drafted and dry-run only.
- **Done in v0.24.0 (2026-12-04).** After three fix lists, each re-checked by an agent that hadn't seen the last, and HQ's own runs from `scripts/`: the tool's test passes at 23.976, 25, 29.97 and 30 fps; the shipped puja export still reads 14 of 14; puja planned with the promoted tool gives 8 found, 2 fused, and the fused check passes both. All six items are in: the A2 default stays and the plan's levels apply when the brief turns cut-in sound on (CLAUDE.md §3); every "no ducking" line gains the drop-out sentence; the drop-out is a row in effects-playbook §F and a designed move in §0 and CLAUDE.md's opening list (the hook's hit and the climax at most, counted as one move); the −13 dB swishes are the plan's starting level; a cut off the music's attack is a note, never an automatic re-cut; the numbers carry their source. Still open: nothing has been placed in Premiere from a plan.
