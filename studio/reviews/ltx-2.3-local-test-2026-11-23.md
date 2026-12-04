# LTX-2.3 on the studio Mac: local test (HQ, 2026-11-23)

**Question.** Can LTX-2.3 (Lightricks, open weights) run on the director's Mac and replace or come before the paid AI shots (Kling 3.0 pro on Higgsfield, Veo on OpenRouter)? Its main draw for this studio: it's free per run, and the director's footage never leaves the Mac.

**Short answer.** It runs, for free, and its image is clean. On one seed it followed the prompt's action less well than Kling. It needs about 16 GB of memory, which it can't get while Premiere is open, so it competes with every reel session. **Not adopted yet.** The extend test (lengthening a real shot) didn't finish (see Test 2).

## Setup
| | |
|---|---|
| Port | `ltx-2-mlx` (community MLX port), commit `747b30ef`, in `.vendor/ltx-2-mlx/` (git-ignored) |
| Weights | `dgrauet/ltx-2.3-mlx-q4` (4-bit, transformer `distilled-1.1`, 19 GB) + `mlx-community/gemma-3-12b-it-4bit` (text encoder, 7.5 GB), in `.vendor/ltx-models/` (git-ignored). SHA-256 checked against Hugging Face |
| Download | Anonymous Hugging Face downloads were throttled to about 1 MB/s with constant drops. Logged in (`hf auth login`, the director's read token), it ran at 3 MB/s. Plan on 2–3 hours, and log in first |
| Machine | M4 Pro, 24 GB. Premiere and After Effects were open but idle |
| Licence | LTX-2 Community License: free below $10M a year in revenue |

## Test 1: diya insert (Diwali S12), LTX against the Kling draft in v11
Same first-frame still (`S12_first_1280x704.png`) and the same prompt Kling got, minus its inline "Avoid:" list. The distilled model ignores negative prompts, and naming faces or hands in a positive prompt can draw them in. Settings: 1280×704 (larger than the reel's 1080×608 window), 121 frames, 25 fps, seed 42, `generate --distilled --low-ram --no-audio`.

**Time and memory:** 12 min 05 s for 4.84 s of video.
- Gemma: 7 s.
- Stage 1 (half resolution): 8 steps × 25 s.
- Stage 2 (refine): 3 steps × 152 s.
- Decode: 47 s.

Peak memory footprint 15.7 GB (Metal peak 13.4 GB, while decoding).

**Phone copy:** `projects/_hqtest/renders/ltx/compare/insert_kling_vs_ltx_phone.mp4`, with Kling on top and LTX below, in the reel's window. Numbers are in `ltx_results_insert.json` and `q_*/QUALITY.md`. All renders are git-ignored.

| Measure (640×352 luma; quality probe at 540×960) | Kling 3.0 pro | LTX-2.3 | Notes |
|---|---|---|---|
| Luma, first frame / still | 0.153 / 0.158 | 0.151 / 0.158 | Both hold the still |
| Luma drift by the end | +0.002 | −0.033 | LTX's darkens as the lit kurta leaves frame; within the ±0.04 match tolerance |
| Warm drift by the end | +0.022 | −0.023 | Both within ±0.03 |
| Motion (median frame change) | 0.0034 | 0.0062 | LTX moves about 2× as much |
| Quality probe: noise | 0.192 | 0.157 | Both PASS. Both are cleaner than our camera clips (0.23–0.51) |
| Quality probe: motion | 0.75 | 1.45 | Reference median 1.8 |
| Quality probe: flicker peak | 0.12 | 0.38 | Both PASS |

**By eye (8-frame grids):**
- **Image.** Hands and fingers were clean in every sampled LTX frame, and the matchbox and bangles stayed consistent.
- **Action.** LTX over-acts. Up to about 2.4 s it follows the brief: the wick catches and the match draws away. After that, she leans back, raises the match, then gets up and leaves frame (frames 100–120). The focus racks to the diya as she goes.
- **Kling** keeps her hand at the diya until about 3.6 s, then draws the match away, as the prompt asks.

**Verdict:** for this shot, Kling is usable for all 4.8 s and LTX for its first 2.4 s. This is one seed only, so it isn't a fair realism verdict.

## Test 2: extend the real vendor shot (C062, used in full in v11): did not finish
Plan: `extend --distilled --extend-frames 5` on `vendor_73f_1280x704.mp4` (73 frames). That adds 40 frames (1.6 s) after the shot, with the source's last 25 frames pinned. Prompt: `in/vendor_extend_prompt.txt`.
- Stage 1 finished in 2 min 18 s (8 × 14.5 s).
- Refine never started a step. Swap was full at 38.6 of 39.9 GB, and Premiere's footprint was 21 GB (it had been open 14 days).
- HQ stopped the run after about 50 minutes with no progress, so the open apps wouldn't be put at risk.
- **To rerun** (about 6 minutes): close Premiere (or restart the Mac) at a time when no reel session is mid-edit.

## What this means for the studio
1. **Memory is the real cost.** LTX needs about 16 GB, and Premiere alone held 21 GB, so LTX can't run alongside an open Premiere session. Batch C's one-reel-at-a-time Premiere lock would need a "no Premiere" state for local AI runs.
2. **Where it could fit:** a free first draft on the bad-footage ladder (`motion-and-ai.md` §3), before a paid Kling or Veo run. It suits short inserts (about 2–3 s) taken from the start of a clip. The rules are unchanged: the director approves the shot in the brief, there is no proof footage, and the AI label stays.
3. **Not adopted until:**
   - the extend test runs;
   - 2–3 more seeds of the diya insert show whether the over-acting is a pattern;
   - the director watches the phone copy.

   A shorter clip (73 frames) should take about 7 minutes per seed.

## Files
- `projects/_hqtest/tools/ltx_compare.py`: stacked phone comparison and measurements, for `insert` and `extend`.
- `projects/_hqtest/renders/ltx/`: inputs, the LTX output and the comparison (git-ignored).
- HQ scratchpad: download and run logs (`dl4.log`, `run1.log`, `run2.log`).

## Part 2 (2026-12-03): the two open tests, with Premiere closed
The director quit Premiere and gave the OK. Same port, weights and settings as above; `HF_HUB_OFFLINE=1`, local weights only. Runner: `projects/_hqtest/tools/ltx_rerun_20261203.sh` (each run capped at 25 minutes). Swap was empty at the start and 7.5 GB at the end.

### Test 2 again: extend the real vendor shot: finished
`extend --distilled --low-ram --extend-frames 5`, seed 42, on the 73-frame shot. Output 113 frames (40 new, 1.6 s). **6 min 20 s**, peak memory footprint 16.6 GB.

| Measure (640×352 luma) | Value |
|---|---|
| Jump at the join | 0.0083 |
| The real shot's own frame-to-frame change | median 0.0135, max 0.0293 |
| Brightness shift across the join | 0.0015 |
| Warmth shift across the join | 0.0045 |
| New part: motion (median), flicker (RMS) | 0.0194, 0.0011 |
| LTX's copy of the 73 source frames against the source | 0.0124 |

- **The join holds.** It is smaller than the shot's normal frame-to-frame change, and brightness and colour carry across.
- **By eye** (six frames across the new part): the vendor keeps looking at his phone, the stall and the car hold their shape, and nothing over-acts.
- **Use only the new frames.** LTX re-encodes the source frames it returns, so a reel would keep the real 73 and take the 40 new ones.
- Phone copy: `projects/_hqtest/renders/ltx/compare_extend/extend_vendor_phone.mp4`.

### Test 1 again: three more seeds of the diya insert, 73 frames
Same still and prompt as seed 42. Seeds 7, 123 and 2026. **7 min 21 s each**, peak footprint 14.6 GB.

| Seed | What the hand does (frames 0, 24, 48, 72) | Brightness, first to last frame | Motion (median) |
|---|---|---|---|
| 7 | lights the wick, pulls away by about 1 s, then sits back with both hands at her chest | 0.158 to 0.158 | 0.0043 |
| 123 | raises the flame by about 1 s, then holds it up in both hands | 0.158 to 0.155 | 0.0068 |
| 2026 | lifts the match high by about 1 s; the picture then goes dark | 0.158 to 0.049 | 0.0081 |

(Kling's insert: motion 0.0034, and it held the action for all 4.8 s.)

- **The over-acting is a pattern.** With seed 42 that is 4 of 4: none holds the small action the prompt asks for. The new seeds leave the diya inside the first second; seed 42 held for 2.4 s. One seed in four also lost its exposure.
- Phone copy: `projects/_hqtest/renders/ltx/compare_seeds/insert_seeds_phone.mp4` (the three seeds stacked, played twice). Numbers: `compare_seeds/seeds_results.json`. Tool: `projects/_hqtest/tools/ltx_seeds_phone.py`.

### Where that leaves it
- **Insert from a still with a small, held action: not adopted.** Four seeds, four misses. A paid Kling or Veo run stays the route for those.
- **Extending a real shot by a second or two: it works on this one shot.** One shot and one seed, so it isn't a rule yet. It would be an AI shot like any other (the brief approves it, the label stays), and the footage never leaves the Mac.
- **Cost stays memory.** About 15–17 GB, so Premiere must be closed, and the Mac still swapped 7.5 GB with other apps open.
- **Still open:** the director's view of the two phone copies, and with it whether extends become a free option.
