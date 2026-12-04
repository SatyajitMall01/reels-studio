# CR-20261129-men-sit-alone-lumetri-calibration

| Field | Value |
|---|---|
| From reel | `projects/men-sit-alone/` |
| Arch version | 0.12.1 |
| Type | skill · script |
| Severity | workaround |
| Status | partly done (v0.23.0): the reality-doc notes are in; proposal 2 queued in `studio/BACKLOG.md` |

## What happened
The director asked for an accurate, uniform Premiere grade of the approved preview (p5x) and a 4K render. To grade by script and land on measured targets, the editor needed to know what each Lumetri control does numerically. The reality doc knows the property indices but not the math.

I measured it on Premiere 26.5.2:
- one chart clip, 4913 RGB patches plus a ramp plus reel frames (`projects/men-sit-alone/tools/calib_chart.py`);
- one still per setting through QE `exportFramePNG`, 49 settings;
- fitted by `tools/calib_fit.py` and `tools/fit_v1_grade.py`.

Findings (error = mean over the chart, /255):

| Control | Behaviour | Model error |
|---|---|---|
| Exposure < 0 | linear-light gain, gamma 2.4: `(x^2.4·2^E)^(1/2.4)` | 0.07–0.24 |
| Exposure > 0 | gain plus a highlight roll-off; not a gain (E = +1: 0.75 → 0.886, not clip) | 3–10 for a pure gain |
| Temperature, Tint | display-space per-channel gains, roughly luma-normalised. Per 100 units, log gain ≈ R +0.25 / B −0.32 (Temperature), R and B +0.30 / G −0.12 (Tint) | 0.2–0.35 |
| Basic Saturation ≤ 100 | linear-light (2.4), Rec.709 luma | 0.25 |
| Basic Saturation > 100 | no simple model fits; avoid, use ASC CDL Saturation | — |
| Whites | display gain (+30 → ×1.091, −20 → ×0.943) | 0.25 |
| Shadows | about a per-channel tone curve (+50: 0.125 → 0.184, 0.5 → 0.557) | 0.8–2.5 |
| ASC CDL | exact ASC formula in display space: clamp ≥ 0 after slope and offset, then power, then Rec.709 saturation | 0.29 |
| Order | a clip given Lumetri then ASC CDL (QE `addVideoEffect` in that order) processes Lumetri first, even though `components` lists ASC CDL first | 0.25 |
| Vignette | strong at any visible Amount. −0.05 ≈ corners 0.93, edge-mid 0.97; −1 ≈ corners 0.66 | — |

Also seen:
- Lumetri Basic Correction is fully predictable once these are known. Per-shot values solved against a target picture landed within 0.3–0.9/255 by render.
- A custom `.cube` loaded through Creative → Look → Browse… needed the editor to take full-screen control: the Look dropdown and the Open panel don't work in the background.
- Premiere was in its own Space; switching needed Ctrl+→ (a system key grant). `osascript activate` timed out (AppleEvent −1712).
- `exportAsMediaDirect` with "Match Source - Apple ProRes 422" exported a 4K 30 s master **with audio** in 15 s (the reality doc says silent audio in the pilot).
- ffprobe 8 prints a `stream_group` line before the stream for ProRes and H.264 files with a data track. Any script that parses `-of csv=p=0` width,height by splitting the whole output breaks: the reel's `tools/scopes.py` did; fixed there by taking the first line.

## Workaround used in the reel
- The tools above. Grade plan: `projects/men-sit-alone/analysis/research/v1_grade_plan.json`.
- Calibration stills: `projects/men-sit-alone/analysis/calib/`.
- The look cube made by `tools/bake_ref_cube.py`, loaded by hand on the four V3 segments.

## Proposed change
1. `premiere-mcp-reality.md`:
   - add the table above as "Lumetri numeric behaviour (26.5.2)";
   - correct the `exportAsMediaDirect` row (audio exported on men-sit-alone v5);
   - add "the Look Browse… step needs the app in front (full-screen control or the director)".
2. `effects-playbook.md` §A1/§A2: grade by solving per-shot values from these models, then verify by render. Use positive gain via ASC CDL Slope, never positive Exposure; keep Basic Saturation ≤ 100.
3. Promote `calib_chart.py` + a generic `lumetri_fit.py` to `scripts/`, so any reel can match a target picture (an approved preview, or a hero shot) in Premiere.
4. Check `scripts/` for ffprobe width/height parsing that would break on a `stream_group` line.

## HQ decision
**Partly done** (HQ, 2026-12-03, checked against the files on studio v0.22.0).
- **Added in v0.23.0** (patch; safe mid-reel: reality-doc notes only): the Lumetri calibration notes in `premiere-mcp-reality.md`, marked reported, not re-tested by HQ.
- **Queued in `studio/BACKLOG.md`:** proposal 2 (gain by CDL Slope; Basic Saturation never above 100). It goes against the effects playbook's §A3 wording, so it needs a test first.

## Addendum (v5b, same day)
- **Effect order vs listing:** `TrackItem.components` lists effects newest-first after Opacity/Motion. A clip given Lumetri → CDL → Lumetri → Lumetri lists as `Lumetri(newest) | Lumetri | ASC CDL | Lumetri(first)`, while it renders in add order. A script that finds "the second Lumetri" by list position writes the wrong instance: it overwrote two primaries before a read-back caught it. Identify instances by add order, i.e. reverse list order.
- **Masks (Premiere 26.5):** the masks live in an "Unassigned Masks" section and the Tools panel's mask group (Object / Ellipse / Rectangle / Pen Mask Tool). With an effect selected in Effect Controls, a drag with the Ellipse Mask Tool in the Program monitor attaches the mask to that effect. Neither the mask's properties (Path, Feather, Expansion) nor the mask itself are visible to ExtendScript (only Lumetri's own 130 properties). So masks are a UI step (full-screen control), and feather is typed in the panel.
- **Composite in linear color** is on by default in new 4K sequences. Alpha overlays (fades, title bands) then composite in linear light. A ProRes 4444 alpha written by ffmpeg also decoded on a different scale. Fix used: an opaque black clip with per-frame Opacity keys of 1 − w^2.4.
- **Proposed:** add these to `premiere-mcp-reality.md`, and give `pregate`/`verify_render` a note that an IG-silent file fails "audio present" by design.

## Addendum (v5c, same day): a masked face through a warm look
- The hero's olive face (vectorscope 153°, against 127–141° on the other faces) was pulled into the band with the masked Lumetri. **Tint alone** moved the angle only about 0.33° per unit through the V3 look cube. Tint +60 reached 134° but painted a **pink cheek patch** inside an olive forehead and neck: right by the numbers, wrong on the picture.
- **Temperature +22, Tint +40** (about 1:2) gave 141° and read as warm light on brown skin. The reviewer confirmed no patch, no edge, and a flat value per frame (std 2.4°).
- **Proposed:** in `effects-playbook.md` §A2, move skin hue with warmth and tint together, never tint alone, and judge on crops of the face beside the reel's other faces, not on the angle alone.
