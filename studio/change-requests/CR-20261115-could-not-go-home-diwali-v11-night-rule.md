# CR-20261115-could-not-go-home-diwali-v11-night-rule

| Field | Value |
|---|---|
| From reel | `projects/could-not-go-home-diwali/` |
| Arch version | 0.12.1 |
| Type | rule · script · skill |
| Severity | workaround |
| Status | done (v0.23.0) |

## What happened
The v11 redo is the first reel graded under the v0.12.1 night rule. HQ asked for the Lumetri Blacks value that gives the black point. The grade was calibrated on Premiere renders of a clone of v10d (`TEST_v11_grade`). Each dark shot carried its own Blacks value in one export, since Lumetri Basic works per pixel. Each shot was then measured pixel for pixel against its camera frame at the exact read-back framing. Data: `projects/could-not-go-home-diwali/analysis/v11/bp_A.json`, `bp_B.json`, `winfid_*`, `qp_*`.

1. **The Blacks number.** Lumetri Blacks is a toe curve, not HQ's linear stretch `(in − 0.035) / 0.965`. Here is the camera luma where the render first rises above 2/255:

   | Blacks | 0 | −3 | −5 | −7 | −10 | −20 | −30 |
   |---|---|---|---|---|---|---|---|
   | black point | 0.0075 | ~0.04 | 0.05–0.055 | 0.057 | 0.068 | 0.078 | 0.10 |

   - −3 ≈ HQ's 0.035.
   - −10 takes everything under 0.07 to black, and FAILs camera_fidelity's crush limit on the auto shots (43–50 % vs a 42–46 % limit).
   - Mid-tones barely move at −3 to −5 (camera 0.15 → 0.146–0.149). HQ's version C darkened them to ~0.12.
   - Saturation on camera tones above 0.15 rises only ×1.01–1.04 at −3 to −7. **Basic Saturation 90 isn't needed with Lumetri: 100 PASSES.** At 97 it was ×0.97.
   - Grain in flat dark areas (`quality_probe`, window): 02 0.65 → 0.32 at −3, 03 0.48 → 0.12 at −7, 01 0.51 → 0.10 at −10.
   - The reel uses **−5** on 01–03 and on the stock night insert.
2. **camera_fidelity.py can't measure this reel.** It needs the camera picture to fill 1080×1920 and ignores Premiere's Motion Rotation. A 16:9 window from −90-tagged clips turned back by Rotation −90 gave weak matches everywhere. This is CR-20261104 item 6, still open.
3. **HQ's v10d quality number omitted the window.** The v0.12.0 changelog says "Tested: Diwali v10d, 18 shots, PASS (noise 0.037)". That was measured over the whole 9:16 frame, black bars included. With `--window 0,606,1080,608` the posted v10d has **6 FAILs** (02, 08, 09, 10, 14, 15: 0.52–0.67) and reel noise 0.45. `pregate.py` accepts `--window` but doesn't require it.
4. **Camera-true un-hides grain that a matte look was flattening.** With the roti look off, 08 and 14 go 0.66 / 0.56 → 0.82 / 0.82. AE Remove Grain (0.6, 2 passes, temporal) cut 20–52 %, more than after-effects.md's "−12…−29 %", and kept texture at 1:1.
5. **The AE glow default is too strong on a lit stock close-up.** threshold 80 / radius 25 / intensity 0.25 bloomed the yellow paper cards around a diya. 92 / 20 / 0.15 gave a flame-only halo, frame mean +0.018.
6. **HyperFrames retired `/motion-graphics`.** `npx hyperframes skills update motion-graphics` now says so; its knowledge lives in `/hyperframes` (references/overlays, motion). motion-and-ai.md §1 still routes there. HyperFrames 0.9.53's `remove-background` and alpha MOV render (ProRes 4444, yuva444p12le) both worked.

7. **`sfx_prep.py` can write an empty file and still say "✓ prepared".** On `assets/sfx/openverse/sparkler_fountain_hiss.wav` (5 s, peak −17.7 dBFS) it logged `peak_before_dbfs: null`, `transient_before_s: 1.53` and wrote a 78-byte WAV with no samples.
8. **frame_scan reads a still hold as "frozen".** v0.12 removes pushes, so a steady shot of a still subject (motion 0.15–0.33, real frames, no repeats in quality_probe's cadence check) FAILs. Three v11 shots had to be typed `freeze`.
9. **Kling 3.0 pro inserts (Diwali v11).**
   - Image-to-video from a stock or first-frame still, 4–5 s, pro, sound off: 7 / 8.75 credits.
   - 2 of 3 drafts usable whole, and 1 usable for its middle 40 frames (deformed under-hand, morphing dough).
   - Kling followed "sparks low beside his hand" only partly, and rendered the night scene much darker than Veo (0.05 vs 0.22 mean), which needed a +1.2 stop lift.
   - Topaz (`upscale_video`, 3 credits per 1.6 s) lost to AE denoise on all three shots and dropped a frame on two.

10. **Kling clips can carry a light sawtooth (v11d, director's note "reads as flicker").** The 16:9 cracker insert's frame brightness climbs for 16 frames and drops in one frame (frames 21 / 37 / 53 / 69 of 80, −10 to −26 %), lighting the man and the floor with it. quality_probe flagged it only as a "jump" and a flicker peak, and the reviewer called it a natural sputter; the director saw flicker on the phone. A global per-frame tone-curve deflicker (luma quantiles mapped onto their gaussian-smoothed values, σ 6 frames; `tools/deflicker_v11d.py`) took the largest step from 27.6 % to 3.2 % in the window with no visible artefact. 07 and 12 (also Kling) had no such steps.
11. **The reel-reviewer agent isn't pinned to a different model.** `.claude/agents/reel-reviewer.md` has no `model:` line. Launched without an override in an Opus 5.5 session, it came up on Opus 5.5 and refused ("NOT RUN (same model as the editor)"), as it should. It ran with `model: fable` passed by hand.

## Workaround used in the reel
- `tools/window_fidelity_v11.py`: rebuilds each shot's camera picture at the Premiere read-back framing (Scale / Position / Rotation, ±3 frames, a small refine), crops the window, and judges with camera_fidelity's own `stats()` / `judge()`. It validated at NCC 0.93–1.00 on a camera-as-recorded render.
- `tools/map_v11.py`: builds the map from a sequence read-back.
- `tools/blackpoint_v11.py`: the transfer measure.
- `tools/text_behind_v11.py`: text behind the subject inside a window, as an alpha overlay on V5, so V1 and its grade stay untouched.

## Proposed change
1. effects-playbook §A0 / §A1 night rule: "Lumetri **Blacks −3 to −5** (−3 ≈ a 0.035 black point, −5 ≈ 0.05; measured on Diwali v11). Keep Basic Saturation at 100 and trim only if `camera_fidelity` WARNs." Drop "about 90".
2. camera_fidelity.py: accept the map's `rot`, `scale`, `pos` and a `--window x,y,w,h`. Item 6 of CR-20261104; the reel tool is a working reference.
3. pregate.py: take the window from the map or EDL, or FAIL when the export has black bars and `--window` is missing. Re-measure v10d in the v0.12.0 changelog and reference-targets notes (0.45, not 0.037).
4. after-effects.md: denoise measured −20…−52 % on Diwali 08 / 14 / 15. Glow default threshold 90+ and intensity ≤ 0.15 on lit close-ups, or check clipping first.
6. sfx_prep.py: fail loudly when no peak is found or the output is empty.
7. frame_scan.py: a "hold" type, or tell a still subject (motion > 0, no repeated frames) from a true freeze.
8. motion-and-ai.md §3: add the Kling image-to-video and Topaz numbers above.
5. motion-and-ai.md §1: route alpha overlays through `/hyperframes` (motion-graphics is retired). Note that `--format mov` renders ProRes 4444 alpha at the reel fps, and `local()` @font-face works for local renders.

9. motion-and-ai.md §3 / pregate: measure every AI clip's per-frame brightness before placing it, and run a tone-curve deflicker (the reel tool is a working reference) when a step over 6 % repeats at a fixed period.
10. `.claude/agents/reel-reviewer.md`: add `model: fable` (or whichever model differs from the editor's), so the gate never needs a hand-passed override.

## HQ decision
**Done** (HQ, 2026-12-03, checked against the files on studio v0.22.0).
- **Added in v0.23.0** (patch; safe mid-reel: wording only): effects-playbook §A0 and `SKILL.md` carry the reported numbers (Lumetri Blacks −3 to −5, set by render; Basic Saturation left at 100). This closes the v0.12.1 leftover in the backlog.
- **Kept.** §A0's "near-black (< 0.07) goes black" sentence; its review is queued.
- **Not added.** A `hold` span type: `frame_scan.py` can't yet tell repeated frames from a still subject. Queued in `studio/BACKLOG.md`.
