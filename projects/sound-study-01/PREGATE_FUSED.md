# What the pregate should see for a fused cue (sound-study-01, for HQ)

**The problem, measured.** On puja's own cut-in plan (`sound_plan.py` on `analysis/puja/plan_in.json`), `scripts/sfx_sync.py
<mix> --cues cues.json` passes 8 effects and fails both booms:

```
FAIL     3.76  boom@3.78    not found within ±0.3 s (PSR 7.0, fits -25 dB vs planned -22.92): missing, moved or buried
FAIL    40.40  boom@40.42   not found within ±0.3 s (PSR 6.5, fits -28 dB vs planned -17.96): missing, moved or buried
```

That is expected, because the plan put them on the song's own hit. `fused_check.py` on the same mix reads both PRESENT
(+6.8 and +6.3 dB in 80–103 Hz, as planned) and exits 0.

**An effects-only render doesn't rescue the timing.**
- In a render of A2 alone, `sfx_sync` still fails both booms (PSR 6.6 and 5.4). The riser that leads into each boom has
  its own sub hit on the same moment.
- With the risers taken out, both booms PASS at +0.5 frames.
- So a fused boom's frame can't be read by correlating the whole mix in either render while another hit shares its moment.

**What the check does instead (third review).** It finds the boom's own sound in the full mix:
- the plan keeps its mix without the boom around the hit (`fused_ref/<id>.wav`);
- `fused_check.py` lines the export up to it to the sample, takes it away, and matches what's left against the boom's
  own file, ±6 frames.
- A band reading alone, the second review's check, passed a boom 4 frames late (+6.1 against +6.3 dB) and a 90 Hz tone
  at the boom's level.

On puja's plan it reads:
- the boom 1–5 frames late: OFF PLAN, with the frame count exact;
- a 90 Hz tone in its place: OFF PLAN at match r 0.31;
- the boom missing: MISSING;
- the boom doubled: OFF PLAN, +6.0 dB.

The same holds through AAC 256k at −2 dB: r 0.999, level within 0.02 dB.

## The proposal

**1. `cues.json` marks the cue** (already written by `sound_plan.py`):

```json
{"id": "boom@40.42", "kind": "boom", "file": "…/sfx/boom_at_40.42.wav", "start": 40.4, "start_frame": 1010, "in": 0.0,
 "gain_db": -17.96, "fused": true,
 "fused_check": {"t": 40.42765, "dur": 0.25, "band_hz": [80, 103], "with_db": -33.68, "without_db": -40.0,
                 "residual": {"without_file": "…/fused_ref/boom_at_40.42.wav", "hit_file": "…/sfx/boom_at_40.42.wav",
                              "hit_export_start": 40.421333, "hit_gain_db": -17.96, "fps": 25.0, "match_frames": 6},
                 "…": "calibration and alignment curves"}}
```

**2. `sfx_sync.py` reports it as FUSED, not FAIL.**
- A cue with `"fused": true` still gets searched, and its PSR and offset are kept for the record.
- Its verdict is `FUSED`, and it doesn't count toward the file's FAIL / WARN or its exit code.
- The row the pregate reads in `sfx_sync.json`:

```json
{"id": "boom@40.42", "planned_start": 40.4, "verdict": "FUSED", "psr": 6.5,
 "why": "on the song's own hit: sfx_sync can't separate it; fused_check.py reads it in its band"}
```

The pregate's sfx_sync row counts these separately, for example "8 effect(s) found …; 2 fused (see fused_check)".

**3. The pregate runs `fused_check.py`** when `cues.json` has any fused cue:

```
fused_check.py <export> --plan <cues.json> -o <out>/fused
```

It writes `fused_check.json` with one overall `verdict` and an `exit` code. Each cue carries its own `verdict`, plus a
`pregate` field that is the line the pregate shows:

| fused_check verdict | pregate | exit (whole file) | meaning |
|---|---|---|---|
| PRESENT | PASS | 0 | its own sound found on its frame (within half a frame, match r ≥ 0.6, level ±3 dB) and its band reads as planned (± min(2 dB, half the planned add)) |
| PRESENT from a plan with no residual reference | WARN | 3 | the band reads as planned, but the sound itself wasn't checked (a plan made before 2026-12-04): listen |
| MISSING | FAIL | 1 | the band reads as if the hit weren't there |
| OFF PLAN | FAIL | 1 | not the planned sound (match r < 0.6); or whole frames off; or its own level more than 3 dB off; or its band louder or quieter than planned beyond tolerance |
| CANNOT CHECK | WARN | 3 | outside this export; or the export doesn't line up with the plan before the hit (r < 0.8), sits more than 2 frames off its time base, or fails calibration |
| CAN'T TELL | WARN | 3 | the planned hit changes its band by under 1 dB: listen |
| (no fused cues) | SKIP | 0 | |

The pregate row is `FAIL` if any cue is FAIL (a hard fail, like sfx_sync's), `WARN` if any is WARN, and otherwise `PASS`.
For example: `PASS fused_check 2 fused hit(s) as planned in their bands (boom@3.78 +6.8, boom@40.42 +6.3 dB)`. A WARN
puts that moment on the reviewer's strip, like an sfx_sync masking WARN.

**4. How each kind of slip reads**, on puja's plan and on the synthetic tests:

| what happened | reads | why |
|---|---|---|
| the whole export 5–40 ms late (another export delay) | PRESENT, `offset_ms` reported | the boom still sits on the song's hit; the check aligns on the song before reading |
| the whole export more than 2 frames off | CANNOT CHECK | the export's time base is wrong: check the export delay and the music's alignment |
| the boom alone under half a frame late (5, 10 ms) | what its band reads, as the slip table predicts | a frame-aligned file can't slip less than a frame in Premiere; puja's climax boom 10 ms late: PRESENT |
| the boom alone 1–5 frames late | OFF PLAN, "N frames late" | the hit's own sound found N frames off (puja and synthetic, every frame rate) |
| another sound in its place (a 90 Hz tone) | OFF PLAN, "not the planned sound" | what's left matches the boom's file at r 0.27–0.31 |

## Not settled here

- The sound match hasn't met a real Premiere export of a cut-in plan. A sound in the export that the plan doesn't have
  (natural sound on A1, an effect added by hand) stays in what's left and lowers the match r: tested only through AAC
  and a gain change.

- Nothing has run on a Premiere export of a cut-in plan. Placement is modelled from puja's shipped reel (14 of 14
  effects within 0.02 ms).
- A sound added by hand after the plan changes the mix the fused check calibrates against. It would read CANNOT CHECK
  (WARN), not a false PASS.
- `scripts/sfx_sync.py` line 72 (`-ss` before `-i`) drops the first 1,024 samples of an audio-only AAC file:
  `analysis/ss_check/SS_CHECK.md` and `click.m4a`. `fused_check.py` decodes through it. Premiere's MP4 exports (with
  video) and MP3s aren't affected.
