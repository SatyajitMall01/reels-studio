# CR-20261126-men-sit-alone-depth-lens-even-grade

| Field | Value |
|---|---|
| From reel | `projects/men-sit-alone/` |
| Arch version | 0.12.1 |
| Type | script · rule |
| Severity | workaround |
| Status | open |

## What happened
Two lessons from Round 5 (director notes p5c–p5j).
1. **Synthetic depth of field.**
   - The director rejected every blur that wasn't distance-true. A uniform AI-reshoot wash "looks unnatural"; a blur guessed from frame height "blur is also not natural".
   - On the old man frame he asked for "natural aperture and progressive blur" on every shot.
   - The studio has no tool that knows scene depth.
2. **Local relighting.**
   - Per-subject relights (person matte + skin-keyed face lift, ellipse subjects) made men read as lit patches: "patchy colour grading", "editing and colour grading issues", a face disc, a blotchy hair matte.
   - Even per-shot exposure plus an even "Shadows" lift fixed it.

## Workaround used in the reel
- **`projects/men-sit-alone/tools/depth_lens.py`.**
  - Depth Anything V2 Small (ONNX, Apache-2.0, ~99 MB in `projects/men-sit-alone/models/`, the director approved the download) on 8 frames per shot, median: a static depth map, no flicker.
  - Thin-lens blur ∝ |D − D_focus| (affine-invariant inverse depth: the offset cancels).
  - Disc aperture kernel in linear light, FFT once per frame (~1.2 s/frame at 1080×1920 on an M4 Pro, CPU).
  - The background is gathered without the person (no halo); the person comes from a matte.
  - Focus from the median depth over the matte (a dark head in a doorway read as "far").
  - The depth span is floored at 0.2, so a frame whose far end sits near the subject can't explode the scale.
- **`tools/grade_v3.py` EVEN / SHADOW_LIFT.** No keys on real shots: one exposure per shot, the look at half strength, skin-safe hue curves, an even luma-only shadow lift.

## Proposed change
1. Promote `depth_lens.py` to `scripts/` (model path from an env var or `assets/models/`, a setup step to fetch it), and document it in effects-playbook §B as the only synthetic depth of field. Pregate idea: compare the blur radius against depth rank to catch inverted blur.
2. effects-playbook §A: forbid skin- or matte-keyed relights on real footage by default (director: patchy). Use even exposure and an even Shadows lift instead; a soft subject ellipse only on AI shots.
3. film-emulation-prompts: first studio use (portrait). Name near, middle and far planes for progressive depth, and ask for "unretouched skin: pores, stubble". The still read real. Kling with start = end frame froze the subject (motion 0.1); start frame only with a subtle-life prompt worked.

## HQ decision
<!-- HQ fills this in. -->

## Addendum (2026-11-26, p5n): free person mattes and stock search
- **Person mattes on-device, no credits.** `projects/men-sit-alone/tools/person_matte.swift` runs macOS Vision `VNGeneratePersonSegmentationRequest` (accurate) on PNG frames and writes one mask per frame. It matted the priest shot (C050, 73 frames) cleanly for `depth_lens.py --matte`, where the earlier shots used Higgsfield's background remover (1 credit each). Proposal: promote it as `scripts/person_matte.swift` (or wrap it in a Python CLI that takes a video), and use it before any paid matte.
- **Stock search without the Pexels key.** `.env` has an empty `PEXELS_API_KEY`, so the API returned 401. The search ran in Chrome by reading each Pexels search page's `__NEXT_DATA__` (id, title, size, fps, creator, preview file) and laying the thumbnails and preview frames out in the page for a 9:16 contact sheet; Pixabay's search was mostly off-topic. File sizes came from header requests on the `video_files` links. The BACKLOG's `scripts/stock_search.py` would make this one command once the director adds the free key.

## Addendum (2026-11-26, p5p → p5r): depth order and a focus zone
- **Long-exposure composites keep the depth order.** Anything nearer the camera than the protected subject passes in front of him. On the hero, a protection matte that cut every walker ghost at his outline made the director say "seems [he] is floating", even though the walkers were on the steps in front of him. A half-strength veil fixed the order but read as a double exposure (review_p5q). What worked: the crossing walker's ghost opacity rises to near-solid round him (`longexp_v11.py --boost`), so a passer-by blocks him for a moment, as in life. The director picked it from an A/B.
- **A depth-of-field zone for the depth lens.** Blur starting right at the subject's depth softened the step, dog and sack he sits among, so a sharp man sat on a soft seat. `depth_lens.py --zone` keeps a band of depth behind him sharp; blur grows only beyond it. Proposal: make the zone part of any studio depth-blur tool (default about 0.2 in normalised inverse depth for a seated subject).
- **Contact shadows** under the seat and feet (`longexp_v11.py --contact`, ≤ 50 %) helped only a little at phone size. Reviewer: "do little, but don't hurt".
