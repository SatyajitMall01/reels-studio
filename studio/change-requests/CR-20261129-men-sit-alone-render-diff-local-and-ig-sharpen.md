# CR-20261129-men-sit-alone-render-diff-local-and-ig-sharpen

| Field | Value |
|---|---|
| From reel | `projects/men-sit-alone/` |
| Arch version | 0.12.1 |
| Type | script · skill |
| Severity | workaround |
| Status | accepted in part (2026-12-03): the sharpen as a per-reel second upload file, queued; never a default; the render-diff half stays a build in `studio/BACKLOG.md` |

## What happened
1. **`render_diff.py` misses local changes.** v5c changed only the hero's face: the masked Lumetri's Temperature and Tint, inside a box of about 400×450 px at 1080, over 2.5 s. `pregate.py` reported `render_diff | INFO | … no picture change` and scope **"no change: no review needed"**. The cause is that a span counts as changed only when the **whole-frame** mean absolute difference passes `--thresh 0.7`. A face-sized grade change moves the whole-frame mean by about 0.1–0.3 and is skipped. An editor who trusted the scope line would have sent a changed face to the director unreviewed.
2. **The director's 4K test file looked soft on Instagram.** The test post wasn't public, so `instagram-served-check.md` couldn't run. The reel tool `tools/ig_sim.py` simulated the two basic tiers we have measured (vp9-basic 1080p at 3 Mb/s; H.264 baseline 720p at 1.39 Mb/s) on four candidate uploads from the 4K master:

| Upload | vp9 1080 kept | 720 baseline kept | 8×8 block |
|---|---|---|---|
| 4K (Instagram downscales) | 0.958 | 0.904 | 1.09 / 1.13 |
| 1080 lanczos | 0.962 | 0.904 | 1.09 / 1.13 |
| 1080 + unsharp 5:5:0.35 (luma) | 1.044 | 0.961 | 1.11 / 1.13 |
| 1080 + unsharp 5:5:0.6 (luma) | 1.101 | 1.002 | 1.12 / 1.12 |

   - A 4K upload gains nothing over 1080 on the basic tiers.
   - A light luma unsharp at 1080 gives back the detail the 720p tier takes, and only slightly oversharpens the 1080p tier.
   - Crops: `projects/men-sit-alone/analysis/research/ig_sim_crops.jpg`.

## Workaround used in the reel
- The face change was found by comparing the masters pixel by pixel (changed pixels only in the head box; max difference 0 on 12 sampled frames elsewhere). The reviewer was told the exact region to check.
- `renders/exports/men-sit-alone_v5c_IG_sharp.mp4`: 1080 lanczos + `unsharp=5:5:0.35:5:5:0`, offered to the director as the posting file next to the plain `_IG`.

## Proposed change
1. `scripts/render_diff.py`: count a frame as changed when either the whole-frame mean passes `--thresh`, or any 64×64 block's mean absolute difference passes about 3/255. Report the changed region's bounding box with the span, and have `pregate.py` print it in the scope line ("local change: x0–x1, y0–y1").
2. `instagram-served-check.md` / `encode_master.py`:
   - add an `--ig` delivery mode that writes the 1080 upload with a light luma unsharp (0.35 by default);
   - say plainly that a 4K upload doesn't beat 1080 on the basic tiers;
   - promote `ig_sim.py` (the reel's tool) to `scripts/`, so a reel can test a delivery choice before posting.

   Verify against a real served reel before making it the default.
3. `instagram-served-check.md`: if the director tested an upload privately (draft, close friends, or deleted), the check can't run. Ask for the reel link at upload-test time.

## HQ decision
**Accepted in part** (HQ, 2026-12-03, on the director's choice in a question round the same day: "Offer per reel").
- **Accepted:** a reel can get a second, lightly sharpened upload file (luma unsharp; this CR suggests 0.35), made by `scripts/encode_master.py`. The director compares both on the phone and picks. Nothing changes unless picked, and it is never a default.
- **Queued in `studio/BACKLOG.md`:** that build; proposal 1 (`render_diff.py`'s 64×64 block test); the rest of proposal 2 (the "a 4K upload doesn't beat 1080" line, `ig_sim.py` into `scripts/`); proposal 3 (a private upload test: ask for the reel link).

## Addendum (posted, same day): the served check confirms the sharpened upload
- The reel went live at https://www.instagram.com/satyajitmall/reel/DgVKx1WTT-b/ from `_IG_sharp.mp4` (1080 + unsharp 0.35, luma).
- Instagram served `dash_baseline_1_v1`, 720p at 1.11 Mb/s. Detail kept against the **unsharpened** master at 720p: 0.96–1.09 (mean ≈ 1.01). The simulation predicted 0.90–1.00 for this file and 0.86–0.96 for a plain 1080 upload.
- So on the lowest tier, the light sharpen pays back what Instagram's encode takes. Block 1.01–1.15 (worst on bright water glare).
