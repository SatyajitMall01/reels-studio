# CR-20261123-men-sit-alone-cine-bake-noise

| Field | Value |
|---|---|
| From reel | `projects/men-sit-alone/` |
| Arch version | 0.12.0 |
| Type | script · rule |
| Severity | workaround (did it the slow way) |
| Status | open |

## What happened
The v2 4K export failed `quality_probe.py` on one shot: 05_C087, grain/noise 0.72 > 0.5, measured inside the 16:9 window. Tracking it down: **the Cinematic-mode bake (`scripts/cine_bake.py`) nearly doubles temporal noise** against the sharp camera file, over the same span, measured the same way (`quality_probe.py --whole`, H.264 CRF 10 intermediates):

| Clip | Camera file | Bake (recorded f-number) | Change |
|---|---|---|---|
| C083 (Nov 15, f/3) | 0.414 | 0.778 | +88 % |
| C087 (Nov 15, f/3) | 0.493 | 0.789 | +60 % |
| C073 | not measured (too much motion) | — | — |

The likely cause is that the baked blur is recomputed every frame from the 512×288 disparity map. Small frame-to-frame changes in the blur radius make the out-of-focus background shimmer ("boil"). The noise measure reads that as grain, and so would Instagram's basic encode. Since v0.12, grain is exactly what the director complains about.

## Workaround used in the reel
- 05_C087: **Topaz 2160p AI enhance of the bake** (Higgsfield `upscale_video`, provider topaz, 5 credits) → 0.556 on the span, 0.543 in the reel. Still just over the line. The director chooses between that and the sharp camera file (0.49, no blur).
- C083 stays baked (0.43 in the reel, a WARN).

## Proposed change
1. **`cine_bake.py`: temporally smooth the disparity / blur radius** before rendering, e.g. a 5–9-frame median or an EMA per pixel on the disparity map, or a per-shot fixed blur map for locked-off shots. Then re-measure noise against the camera file.
2. **A check in `cine_bake.py`:** after each bake, run `quality_probe.py --whole` on the bake and on the camera span, and warn when the bake adds more than +20 % noise.
3. **effects-playbook §B (Depth on Cinematic-mode footage):** note the noise cost until (1) lands. Locked-off shots in a reel that's judged on noise may be better sharp.

## HQ decision
<!-- HQ fills this in. -->
