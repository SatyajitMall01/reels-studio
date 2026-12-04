# CR-20261130-men-sit-alone-review-gate-benchmark

| Field | Value |
|---|---|
| From reel | `projects/men-sit-alone/` |
| Arch version | 0.12.1 (studio at 0.14.0) |
| Type | agent · script · skill |
| Severity | workaround: the defect shipped in the posted reel, and the director let it go |
| Status | accepted: items 2, 3, 4 applied in v0.14.1 (2026-11-30); items 1 and 5 queued in `studio/BACKLOG.md` |

Director, 2026-11-30: "Let it go, the reel is already published, but these things have to be kept in mind. The review gate benchmarking has to be better. Send it to master."

## What happened
1. **A depth blur that no lens could make went out in the posted reel.**
   - The shot: 03_AI_bench, 6.22–8.89 s of https://www.instagram.com/satyajitmall/reel/DgVKx1WTT-b/.
   - The blur: a Kling clip run through `tools/depth_lens.py --near 0` (Depth Anything V2 Small, background only).
   - The fault: the depth map put the thin young tree behind the bench (trunk and top leaves) much nearer than the lawn it stands on. The tree stayed sharp while the grass at its own distance was blurred, so it looked cut out and pasted on.
   - Who caught it: the director, after posting, at phone size in Instagram's editor ("the blur and background work looks not natural at all").
2. **Measured** on frame 1.0 s: the sharpness the blur kept, per 24 px block, as the blurred render's high-frequency energy over the unblurred clip's.

   | Region | Kept (median) |
   |---|---|
   | The man, the bench, the near path | 1.00 |
   | **The tree's top leaves** (about 3 m behind him) | **0.75** |
   | The tree trunk | 0.34 |
   | **The lawn at the tree's base** (same distance) | **0.13** |
   | The far lawn and trees | 0.13 |

   The tree's top kept **5.8×** the detail of the ground it stands on. Map: `projects/men-sit-alone/analysis/research/bench_depth_consistency.jpg` (white = kept sharp).
3. **The gate looked at this shot and passed it.**
   - `analysis/review_p5o.md`, "The six depth-blurred shots": "03 bench: path, dirt and bench sharp; lawn and far trees soft; the leaf halo at the top is the Kling clip's own rim-lit edges … not from the blur."
   - The reviewer saw the odd top edge, put it down to Kling, and never checked the tree against the ground at its base.
   - Every later review (p5p → v5c) carried the shot as unchanged.
   - The pregate has no check of depth consistency.
4. **The same class got past the gate before.**
   - p5n passed (`review_p5n.md`, VERDICT: PASS). Then the director, on the bookseller: "the blur is not natural" (p5o).
   - In the same round the director also wrote "looks too AI, blur not natural" (portrait) and "glitch" (the Cinematic bake's boiling depth edge on C087). Both are AI or synthetic-depth artefacts.
   - Synthetic depth and the AI look are the director's most repeated rejection in this reel (retro, "Director's notes pattern").
   - We don't know the reviewer's catch rate on this class, because it has never been measured.

## Workaround used in the reel
- None in the reel: the director chose to leave the posted reel as it is.
- The fix was planned but not run:
  - a GPT Image 2.6 re-shoot of the real C073 frame "with a 50 mm lens at f/2.8", so the depth comes from the generation and not from a depth map, with **the tree removed** (director: "we can remove objects from videos … the tree could have been removed");
  - then Kling.
- The plan is in `projects/men-sit-alone/renders/gen/v5d/bench_still_prompt.txt` and `analysis/research/bench_v5d_plan.jpg`. No credits were spent.

## Proposed change
1. **A benchmark for the review gate: `studio/review-bench/`.**
   - **Cases:** every director note on a defect the gate passed or didn't flag becomes one case:
     - frames or a full-rate strip from the passed export;
     - the region;
     - the director's words;
     - the defect class (synthetic depth, AI look, boil, cut-out, colour patch, glitch, ...).
   - **Negatives:** approved clean shots, mixed in.
   - **When to run:** run `reel-reviewer` blind on the set (no labels, cases shuffled with the negatives) whenever its prompt, model or checklist changes, and at each HQ version.
   - **What it reports:**
     - recall per class (cases caught);
     - false alarms.
   - **The bar:** a class under about 80 % recall gets a dedicated pregate probe or a checklist item, and the review-gate doc says plainly that a PASS doesn't cover that class until then.
   - **Seed cases from this reel:**
     - bench v5c 6.22–8.89 (cut-out tree);
     - bookseller p5n (blur not natural);
     - portrait p5i/p5j (looks AI, blur not natural);
     - C087 p5d (depth-edge glitch);
     - the Topaz pass on C087, p5e (waxy).

     The reviewer's own catches go in as positives, for regression: end fade 82 %, hero mask spill, eye insert boil and ghost (retro, "What worked").
   - Other reels' CRs add theirs (e.g. CR-20261110 Diwali glitch).
2. **A depth-consistency probe in `pregate.py`**, for every shot that has blur added in post (an EDL field such as `"depth_blur": "<unblurred source>"`, or the brief's effect list):
   - Compute the kept-sharpness map against the unblurred source, as in item 2 of "What happened".
   - Group the blocks by depth band. For objects standing on the ground (trees, poles, people), use the ground row where they stand, not the depth map's own value. Thin structures are where monocular depth fails.
   - **FAIL** when a connected region keeps more than **2×** the median of its depth band: a sharp island in a blurred band. The bench gives 5.8×.
   - Write the map plus 100 % crops of the flagged regions to the reviewer's strips.
3. **`reel-reviewer.md` checklist: "same distance, same softness".**
   - For every shot with blur added in post or by AI, look at 100 % crops along each sharp/soft boundary, and check every upright thing (tree, pole, person, sign) against the ground at its base.
   - Ask one question: would one lens at one focus explain this?
   - "The model's own edges" isn't an explanation unless the unblurred source shows the same thing at the same strength.
4. **Depth rules** (effects-playbook §B, motion-and-ai.md §3; also blocks promoting `depth_lens.py` from CR-20261126 as it stands):
   - Prefer depth made in camera: Cinematic mode, or a lens described in the AI still's prompt ("50 mm f/2.8", which the vendor shot proved).
   - Add a post depth blur only when the probe in item 2 passes.
   - **When regenerating an AI shot, remove whatever would fight the depth or the read**: thin trees, poles or clutter just behind the subject. Ask the director about removals in the same question as the regeneration.
5. **Catch it before posting.** The director saw it at phone size in Instagram's editor.
   - The reviewer's phone-size sheets showed the same frames and passed them.
   - So, for the synthetic-depth class, require one phone-size crop per blurred shot inside the Instagram UI mock (`storyboard.py` bands), with the shot paused at its sharpest frame.
   - The director reads the reel this way; the reviewer reads contact sheets.

## HQ decision
**Accepted, all five items, in two steps** (HQ, 2026-11-30). The director asked for it ("the review gate benchmarking has to be better"), and the defect is reproduced by measurement.

**Applied in v0.14.1** (patch; safe mid-reel: a reel is affected only when its map names `depth_blur`):
- **Item 2, the probe.** `scripts/depth_consistency.py` compares a blurred clip with its unblurred source and fails a thing that keeps more than 2× the sharpness of the ground it stands on. `scripts/pregate.py` runs it on every shot whose map entry has `depth_blur` (step 3c), writes `depth/<shot>.json`, `_map.jpg` and `_crops.jpg`, adds a full-rate strip of the shot, and names the depth verdicts in the review scope. The field has two forms, because `review-gate.md` defines `clip` as the camera file while this reel's map names the processed clip: a string (the unblurred source, when `clip` is the blurred clip) or `{"blurred": …, "source": …}`.
- **Item 3, the checklist.** `.claude/agents/reel-reviewer.md` has "Depth and focus: same distance, same softness": 100 % and phone-size crops along every sharp/soft boundary, each upright thing against the ground at its base, and "the model's own edges" is no explanation unless the unblurred source shows it. The reviewer reads the `depth/` files and each `depth_<shot>` strip.
- **Item 4, the depth rules.** effects-playbook §B "Depth blur added in post", with a pointer in `motion-and-ai.md` §3: depth from the camera first, then the lens described in an AI still's prompt, a post blur last; a post blur ships only when the probe passes and the reviewer clears it; when a thing fights the depth, regenerate without it and ask the director about the removal in the same question.
- `review-gate.md`: the `depth_blur` field, the probe in the pregate's list, a PASS doesn't cover a post depth blur the map doesn't name, and a director catch after a PASS is a benchmark case.

**Measured on this reel's files** (read only; nothing in the reel folder was written):
- the posted bench clip `dof/03_lens_bg.mp4` against `dof/03_AI_bench.mp4`: **FAIL**, a region keeping 0.52 on ground at 0.12 (4.5×) and one keeping 0.45 on 0.17 (2.6×). The same FAIL through the full pregate on `men-sit-alone_v5c_mix.mp4`;
- `dof/03_lens.mp4`: FAIL, the crown keeps 0.92–0.94 on ground at 0.11–0.14 (6.9–8.2×);
- `dof/03_dof.mp4` (the tree blurred with the lawn): PASS, alone and through the full pregate;
- the unblurred clip against itself: PASS, "no blur found".

The probe's numbers differ from the CR's (0.75 on 0.13) because it measures 24 px blocks and takes the ground from the two rows under each region; both say the same thing.

**Queued in `studio/BACKLOG.md`:**
- **Item 1, the benchmark** (`studio/review-bench/` and `scripts/review_bench.py`): a larger build, next after the Reels study unless the director moves it up. The seed cases listed here go in first. Until it exists, a gate PASS is still one reviewer's reading.
- **Item 5, the phone-size crop in the Instagram UI mock**: with the benchmark. The checklist already asks the reviewer for a 360 px look.

**Not covered:** the probe finds things kept too sharp, not things wrongly blurred; a wrongly sharp thing that touches the in-focus subject merges with it; the bookseller and portrait clips (`01_*`, `02_*`) were measured, but which file was each blur's direct input isn't confirmed. CR-20261126's `depth_lens.py` promotion is no longer blocked by this, and gets its own triage.
