# The sound cue file: a proposal for HQ (sound-study-01, second review)

**Why there's a file at all.** None of the studio's 107 `edl_v*.json` files says what an effect is or whether it's a
big moment: no `kind`, no `big`. So `--edl` read none of them; kolkata `edl_v8` stopped at "needs a kind", and puja
`edl_v1` raised a KeyError. The EDL keeps doing what it does well, giving the shot times. The effects get a small
file of their own, written by the reel session beside the EDL.

## Where, and who writes it

- `projects/<reel>/analysis/sound_cues_v<N>.json`, beside `edl_v<N>.json`, one per cut version. It is git-ignored with
  the rest of `analysis/`.
- The reel session writes it in Phase 6 (sound design), after the director has approved the effect list. That is the
  same moment the effects are chosen today.
- `sound_plan.py run --cues <file>` reads the EDL the file names, then the file. It writes `cues.json`: where each
  effect goes in Premiere, and what the pregate checks.

## Fields

| field | required | what |
|---|---|---|
| `edl` | yes, or `--edl` | the EDL, from the studio root (or the cue file's own folder) |
| `fps` | only if the EDL has none | six studio EDLs carry no rate (puja's four, one diwali time list, one pujo frame list). 23.976 / 29.97 are read as 24000/1001, 30000/1001 |
| `music.file` | yes | the song on A3, as on the timeline: the licensed track, or the guide for an Instagram-audio reel |
| `music.in`, `music.start`, `music.gain_db` | no (0) | the song's in point, its timeline start, its clip level |
| `music.mode` | no (`baked`) | `baked`: the song is in the export (drop-outs possible). `ig-audio`: Instagram adds it at upload (no drop-outs) |
| `music.beats` | no | the song's `beats.json` (song time, a `beat_times_s` list). A named file that is missing or not valid JSON is an error. With none named, the tool tracks beats itself and says so in the plan's notes |
| `premiere.export_delay_s` | no (0) | Premiere's AAC export delay, 0.021333 s, measured on puja-night-2 |
| `natural.file` | no | a natural-sound stem, for the A/B only |
| `cues[]` | yes, ≥ 1 | one per effect on the approved effect list |
| `cues[].id` | no (`cueN`) | a name for PLAN.md, `cues.json` and the pregate; unique. It becomes a file name, so it may hold only letters, digits and `. _ @ + -` (up to 64, starting with a letter or digit): no `/`, `\` or `..` |
| `cues[].kind` | yes | hit, boom, swish, whoosh, riser, shutter, pop |
| `cues[].file` | yes | the sound, from the studio root (`assets/sfx/…`) |
| `cues[].in` | no (0) | the in point inside the file |
| `cues[].at` | yes | its moment: `{"cut": n}`, the cut into shot `n` (the EDL's `n`, or its 1-based place), optionally `"frames": k` after it; or `{"t": seconds}` for a moment inside a shot (a graphic reveal) |
| `cues[].big` | no (false) | a big moment: always kept by the repeat rule, and gets a drop-out on a baked reel |
| `cues[].was` | no | `{"start", "gain_db"}`: where an earlier version placed it; only for an on-top/cut-in A/B |

**Errors.** Every problem in the file is collected and printed as one plain message, with no traceback. For example:

```
sound_plan.py: cue file …/sound_cues_bad.json:
  no_kind: `kind` must be one of hit, boom, swish, whoosh, riser, shutter, pop (got None)
  no_file: file nowhere/x.wav: no such file
  no_file: `at.cut` 9 is no shot in edl_v1.json (shots 1, 2, 3)
  no_at: needs `at`: {"cut": <shot n>} (the cut into that shot) or {"t": <seconds>}
```

Every field is checked for type and range before anything runs:
- a string where a number goes;
- a null `music.in`;
- an `in` past the file's end;
- fps outside 1–240;
- a zero-length EDL;
- a missing or broken beats file;
- an id that would leave the output folder.

Other plain messages: an EDL with no frame rate ("give `fps` in the cue file"), `--edl` without `--cues`, and a moment
outside the reel. The test checks 16 such inputs, and three problems at once.

**The EDL side.** The studio's EDLs time their shots six ways, and all of them are read:
- `start`/`end`;
- `rec_in`/`rec_out`;
- `seq_in`/`seq_out`;
- `t0`/`t1`;
- `rec: [in, out]`;
- `startF`/`endF` in frames.

Shots that give only a `dur` run back to back. Shots can sit under `shots`, under `rows`, or in a bare list.

**How many EDLs read:**
- **100 of the 107** read as they are.
- **106 of 107** read once the cue file supplies the fps (the six without a rate: puja `edl_v1`, `v1b`, `v4`, `v5`, diwali `edl_v3b_times`, pujo `edl_v9r`).
- **The one that can't** is a re-pick proposal, a list of times with no shot ends, so it isn't an EDL.
- **Two that failed before now read:** kolkata `edl_v8` (26 shots, its own 25 fps) and puja `edl_v1` (14 rows, with the cue file's fps).

## Worked example: puja-night-2

The 14 effects puja shipped in v6d, on puja's last EDL (`edl_v5.json`: 30 shots, timed by `rec`, no fps). The real file
is `analysis/puja/sound_cues_v5.json`, git-ignored because it names the song. Here the song's file name is replaced.

```json
{
 "edl": "projects/puja-night-2/analysis/edl_v5.json",
 "fps": 25,
 "music": {"file": "projects/puja-night-2/music/<guide>.mp3", "in": 105.6003, "start": 0.0, "gain_db": -3.04,
           "mode": "baked", "beats": "projects/puja-night-2/analysis/beats.json"},
 "premiere": {"export_delay_s": 0.021333},
 "natural": {"file": "projects/sound-study-01/analysis/puja/shipped/natural_patched.wav"},
 "cues": [
  {"id": "riser@2.78",   "kind": "riser",  "file": "assets/sfx/gemini_riser_sub_hit.wav", "at": {"cut": 1},  "was": {"start": 2.78, "gain_db": -16}},
  {"id": "boom@3.78",    "kind": "boom",   "file": "assets/sfx/gemini_bass_drop_boom.wav", "at": {"cut": 1}, "big": true, "was": {"start": 3.78, "gain_db": -15}},
  {"id": "swish@15.09",  "kind": "swish",  "file": "assets/sfx/gemini_snap_swish.wav",    "at": {"cut": 9},  "was": {"start": 15.09, "gain_db": -13}},
  {"id": "whoosh@20.0",  "kind": "whoosh", "file": "assets/sfx/gemini_whoosh_soft.wav",   "at": {"cut": 14}, "was": {"start": 20.0, "gain_db": -13}},
  {"id": "swish@31.51",  "kind": "swish",  "file": "assets/sfx/gemini_snap_swish.wav",    "at": {"t": 31.58}, "was": {"start": 31.51, "gain_db": -13}},
  "… 7 more …",
  {"id": "riser@39.43",  "kind": "riser",  "file": "assets/sfx/gemini_riser_sub_hit.wav", "at": {"cut": 27}, "was": {"start": 39.43, "gain_db": -16}},
  {"id": "boom@40.42",   "kind": "boom",   "file": "assets/sfx/gemini_bass_drop_boom.wav", "at": {"cut": 27}, "big": true, "was": {"start": 40.42, "gain_db": -15}}
 ]
}
```

- **Moments.** Ten effects sit on a cut (`at.cut`). Four of the swishes fall inside shots, on the music, so they're given as times (`at.t`).
- **Time base.** The song's `in` is on the timeline, so it is the export-aligned in point (105.579) plus the export delay (0.0213). EDL v4's own music entry gives 105.6.

**Checked.** `sound_plan.py run --cues analysis/puja/sound_cues_v5.json` gives the same plan as the hand-written
`analysis/puja/plan_in.json` the A/B was made from:
- the same 10 effects kept and 4 dropped;
- every anchor within 0.1 ms;
- every clip level within 0.01 dB;
- every start on the same frame.

The picture events differ by up to 0.01 s, because EDL v5's cuts are rounded to 10 ms. Output:
`analysis/puja/plan_from_cues_v5/`.

## Open for HQ

- The name and place (`analysis/sound_cues_v<N>.json`), and which line of SKILL.md Phase 6 asks for it.
- Whether `was` stays. It only serves an on-top/cut-in A/B, which a normal reel won't make.
- A sound placed by hand in Premiere after the plan is not in the cue file. The pregate would then check `cues.json`
  against an export that has an extra sound. `sfx_sync` doesn't mind an extra sound, but the fused check's calibration
  might.
