# CR-20261203-sound-study-sfx-sync-fused

| Field | Value |
|---|---|
| From | `projects/sound-study-01/` (study session; the director's request of 2026-12-03) |
| Arch version | 0.22.0 |
| Type | script |
| Severity | workaround: without it, the pregate FAILs every boom that's cut into the song's own hit |
| Status | done (v0.24.0): `scripts/fused_check.py`, a FUSED verdict in `sfx_sync.py` and a `fused_check` row in the pregate |

## What happened
`sfx_sync.py` finds each effect by correlating its file's waveform with the export (GCC-PHAT). Its own docstring already says "sub-bass booms correlate weakly". Under the cut-in rules a boom lands on the song's own hit, together with a riser's sub hit, so three low thumps share one instant and the correlation can't separate them.

puja-night-2's climax boom, measured on the loudness-matched window:

| Mix | PSR | Fitted level vs plan | Offset | `sfx_sync` verdict | Truth |
|---|---|---|---|---|---|
| On top (shipped placement, −15 dB) | 12.3 | −26.8 vs −15.1 | +0.67 f | FAIL "missing, moved or buried" | present but buried: a fair FAIL |
| Cut in (planned `fused`) | 6.1 | −10.1 vs −0.1 | 5.1 f | FAIL | present as planned |

Raising the fused boom to get past the line defeats the rule: +9 dB only reached PSR 8.9. So the plan marks it `fused`, and its presence has to be checked another way.

## Workaround used in the study
`projects/sound-study-01/tools/fused_check.py`. For every cue marked `fused`, `sound_plan.py` writes into `plan.json` what the export must show (`fused_check`):
- `band_hz`: the hit's own `sfx_sync` band;
- `with_db` and `without_db`: that band's level over the hit's first 250 ms, in the planned mix with the hit and without it;
- `ref_from`, `ref_to`, `ref_db`: the same band's level 1.3–0.5 s before the hit, which calibrates the export's overall gain.

The check measures the export's band level at the hit, takes off the gain from the reference stretch, and calls it:
- PRESENT when it's closer to "with";
- MISSING when it's closer to "without";
- CAN'T TELL when the hit changes its band by less than 1 dB.

Tested on the puja climax boom (80–103 Hz; the plan says the boom adds +4.1 dB):

| Export | Measured over "without" | Verdict |
|---|---|---|
| Cut-in mix (full, and the 27–43 s window) | +4.4 dB | PRESENT |
| The B half of the A/B `ab.mp4`, after AAC | +4.5 dB | PRESENT |
| The same mix with both booms subtracted (full, and the window) | +0.3 dB | MISSING |

## Proposed change
In `scripts/sfx_sync.py`:
1. **`load_entries`:** carry `fused_check` from a cue sheet entry (`--cues`) into the entry dict.
2. **`check()`:** at the top, when the entry has `fused_check`, return the band test instead of the correlation. The code is `fused_check.check()`, ported:
   - decode the export at 48 kHz mono over `[t, t + dur]` and `[ref_from, ref_to]`;
   - take the band energy in `band_hz` with the same Hann-window FFT as the plan;
   - the verdict:

   | Band test | `sfx_sync` verdict |
   |---|---|
   | PRESENT | PASS ("fused: present in its band, +x dB over the plan without it") |
   | MISSING | FAIL |
   | CAN'T TELL | WARN "fused: listen at t" |

   Keep the 48 kHz decode: the plan's values were measured at 48 kHz with these window lengths, and the reference calibration only cancels when both sides use the same rate and lengths.
3. **Docstring.** After the "Why not earshot's own listening here" paragraph, add:
   > A cue the sound plan marks `fused` (a boom on the song's own hit) has no waveform of its own to find (puja-night-2: PSR 6.1, matched 5 frames off). Its presence is checked in its own band against the plan's mix with and without it (`fused_check`).
4. **Pregate.** No change: it already passes `--sfx-cues`. The `cues.json` from `sound_plan.py` carries `fused_check`.

**Reels it affects:** only reels planned with `sound_plan.py`. Cue sheets without `fused_check` run exactly as today.

## HQ decision
**Queued as a build, with the sound-plan tool** (HQ, 2026-12-03; `fused_check.py` run by HQ and by a review agent on the real exports).
- **Not added to `scripts/sfx_sync.py`.** The band test can't yet tell a fused effect from a louder song or a slipped effect:
  - no upper bound: the shipped `puja-night-2_v6d_mix` export reads PRESENT at +13.0 and +11.4 dB against plan levels of +2.9 and +4.1;
  - no check on its own calibration: on the music-less `_IG` export it reads PRESENT at +70.1 dB;
  - a fused cue outside the export is skipped without a word, and the pregate has no "cannot check" result to receive;
  - it has never run on a Premiere export of a cut-in reel (none exists), and the synthetic test has no fused cue;
  - it decodes at 48 kHz where `sfx_sync.py` works at 16 kHz.
- **The CR's evidence row** (the "on top" boom failing) is the study's rebuild. The shipped export passes.
- **Queued in `studio/BACKLOG.md`** with the tool it depends on.
- **Update, 2026-12-03 (v0.23.3).** The upper bound, the "cannot check" result and the shared decode rate are done. A silent or wrong file is no longer reported as present. Still open: "cannot check" exits 0 and writes no JSON, and a lone boom 20 ms late still reads "present". Detail in `CR-20261203-sound-study-rules-settlement.md`.
- **Done in v0.24.0 (2026-12-04).** After three fix lists, each re-checked by an agent that hadn't seen the last, and HQ's own runs from `scripts/`: the tool's test passes at 23.976, 25, 29.97 and 30 fps; the shipped puja export still reads 14 of 14; puja planned with the promoted tool gives 8 found, 2 fused, and the fused check passes both. Not folded into `sfx_sync.py`: it is `scripts/fused_check.py`, run by the pregate only when `sfx_sync.py` reports a FUSED cue. It works by what is left of the export once the plan's mix without the hit is taken away, so a boom 1 to 5 frames late, a tone in its place, a missing and a doubled boom all fail (16 of 16 broken mixes read as intended, in a sandbox, through the pregate's own function). The same patch fixes the `-ss` decode in `sfx_sync.py`.
