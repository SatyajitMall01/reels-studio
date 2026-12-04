# CR-20261124-men-sit-alone-lockoff-keys

| Field | Value |
|---|---|
| From reel | `projects/men-sit-alone/` |
| Arch version | 0.12.0 |
| Type | script · rule |
| Severity | workaround (built a reel-local tool) |
| Status | open |

## What happened
The p4 review gate failed three real shots for handheld drift inside their "clean windows" (C073 pans 120 px in 1.2 s; C087 creeps 75/60 px; C083 tilts 76 px). `footage_review_motion` and `motion_holds.py` call these spans steady, because they measure coarse whole-frame motion. The reviewer measured the drift on the rendered 9:16 crop, where a full-bleed crop of landscape 4K magnifies it about 3.4×. `motion_audit.py` flags drift but nothing in the studio removes it. `preview_edl.py` has no stabilizer, and Premiere's Warp Stabilizer can't be driven or checked by script.

## Workaround used in the reel
`projects/men-sit-alone/tools/stab_keys.py`:
1. renders the shot alone at its EDL framing;
2. measures each frame's shift against the first by FFT phase correlation (Hann window, sub-pixel);
3. writes per-frame Position keys that cancel it, centred on the range, optionally at a new Scale;
4. offers `--fit N`, a polynomial, for noisy measurements (bokeh backgrounds, night);
5. `--check` measures the residual.

Results on p4b: residual ≤ 2 px on C104, C083, C073, C095 and C092. `motion_audit` passes all 12 shots. Vertical drift needs Scale headroom on full-bleed landscape crops (+3 to +5 %).

The same keys carry into Premiere as Motion › Position keyframes. That's the same mechanism the EDL already uses for pushes.

## Proposed change
1. **Promote `stab_keys.py`** to `scripts/` (e.g. `scripts/lockoff.py`). Add an EDL flag (`"stabilize": "lock"`) that `preview_edl.py` resolves before rendering, and that the Premiere build writes as Position keys.
2. **`motion_holds.py` / footage review:** measure steadiness at the planned 9:16 crop scale, not the whole frame, so "clean windows" match what the reviewer sees.
3. **pregate:** when the only FAILs are inside `--designed` fade/dissolve spans (blur_dip, noise read from a fade), still write `watch/` and `strips/`, and say the FAIL is inside a designed span. Today the sheets are withheld, and the editor builds them by hand.

## HQ decision
<!-- HQ fills this in. -->
