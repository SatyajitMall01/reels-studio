# CR-20261126-men-sit-alone-premiere-grade-method

| Field | Value |
|---|---|
| From reel | `projects/men-sit-alone/` |
| Arch version | 0.12.1 |
| Type | script · skill · rule |
| Severity | workaround |
| Status | open |

## What happened
The director, on p5p: "I don't think you have learnt how to use Adobe Premiere to properly colour grade in a cinematic way, depending on each frame's colours, and how to make the video uniform."

The reel's colour had been built outside Premiere in Python (`tools/grade_v3.py` + `tools/ref_look.py`), and the studio had no measured way to match shots inside Premiere.

Effects-playbook §A2 says only "adjacent shots within ±0.04 exposure and ±0.03 warm/cool", checked by contact sheets. That leaves out:
- skin hue (the vectorscope's skin-tone line);
- tint;
- black point;
- shadow tint;
- face brightness.

Measured on p5p (`projects/men-sit-alone/analysis/research/premiere_grading_method.md` §2):
- **Worst cuts:** 11.89 C087 → priest scores 10.8 (Δsat +0.323, ΔR−B +0.116, Δface +0.177) and 14.81 scores 8.1. A score of 1 is within tolerance.
- **The grade widened two spreads** compared with the camera and AI sources:
  - skin hue on reliable faces: 117.9–135.5° → 121.2–142.5°;
  - face luma: 0.075–0.449 → 0.087–0.567.
- **The balance never matched tint or black point.** It was one-sided (cool and desaturate only). The bench keeps G−M +0.056; the black point runs 0.000–0.050.
- **The dusk AI shots' orange is content** (near-neutral R−B only +0.02…+0.03), yet it was fought with white balance. Their neutrals went blue and their skin went yellow.

## Workaround used in the reel
1. **`projects/men-sit-alone/tools/scopes.py`** (reel-local):
   - `measure <video>`: per EDL shot, 5 mid-shot frames, it records
     - luma p2 / p50 / p98, near-black and clipped share;
     - the RGB parade by zone;
     - saturation;
     - R−B and G−M on mids, near-neutral pixels, shadows and highlights;
     - the skin vectorscope angle against the 123° line and the face luma. Faces come from macOS Vision face rectangles and person segmentation: on-device, free.

     It writes JSON plus a contact sheet (frame | waveform | RGB parade | vectorscope), and lists the jump at every cut, worst first.
   - `match`: from the measurements and the target windows, the starting values of one Lumetri per clip (Temperature, Tint, Exposure, Highlights, Whites, Blacks, Shadows, Saturation) and ASC CDL offsets for the shadow tint.
   - `check`: an export against the windows, naming the slider to trim.
2. **`projects/men-sit-alone/analysis/research/premiere_grading_method.md`**: the method for Premiere 26.5.2, with sources. In short:
   - correct each clip, then match it to a hero (C087) on a reel-wide spine plus a group arc;
   - one Lumetri per clip by script, through QE `addVideoEffect` with slot names checked;
   - ASC CDL Offsets as the scriptable Shadows wheel;
   - a check render with the look off, trimmed at most twice;
   - then the look on V3, with one global Tint trim if skin drifts.
3. **`projects/men-sit-alone/analysis/research/shot_match_targets.json`**: per shot, the measured values, windows, starting values and predicted result.

## Proposed change
1. **Promote `scopes.py` to `scripts/scopes.py`.**
   - Make it EDL-generic: the title band, designed spans and light groups move to arguments or the brief.
   - The pregate runs `measure` on every export and puts the cut table, worst first, into the reviewer's pack.
2. **effects-playbook §A2: replace the two numbers with the measured spine.**

   | Quantity | Window |
   |---|---|
   | Black point p2 | 0.00–0.03 (milky blacks to 0.02; crushed blacks never lifted) |
   | White roll-off | p98 ≤ 0.92, clipped ≤ 0.5 % |
   | Reliable faces | 123 ± 6° on the vectorscope |
   | Face luma | one window per reel (here 0.18–0.30) |
   | Near-neutral G−M | hero ± 0.02 |
   | Shadow tint | ±0.02 |

   Warmth, saturation and mid luma get one target per light group (the brief's arc).
   - **Match two-sided, with the shortest move into the window.** Camera footage keeps §A0's bands.
   - **Order:** Saturation (content) → Exposure (face, else mid; faces in shade with Shadows) → Temperature (light, never pushing near-neutrals out of 0…+0.08) → Tint (skin angle: Temperature moves skin *along* the line, Tint turns it *onto* it) → Blacks / Whites → ASC CDL Offsets for the shadow tint.
3. **premiere-mcp-reality.md: add the Lumetri property map** (from `projects/we-never-treated-her-like-a-goddess/analysis/_es_out_v3map.txt`).
   - 14 Temperature, 15 Tint, 16 Basic Saturation, 19–24 Exposure … Blacks;
   - 38 Creative Intensity, 40–43 Faded Film / Sharpen / Vibrance / Creative Saturation, 45 Tint Balance;
   - 101–105 HSL correction, 110–113 Vignette;
   - blobs: 44 tint wheels, 53 RGB curves, 58 / 61 / 64 / 67 / 70 hue curves, 79 colour wheels.

   Also add:
   - **The QE route** (`qe…addVideoEffect(getVideoEffectByName("Lumetri Color"))`) as the verified alternative to `color_correct`. It was used on goddess A1 and puja-night-2 v5, and has no black-and-white risk.
   - **ASC CDL** (0 / 3 / 6 slopes verified by render; 1 / 4 / 7 offsets and 2 / 5 / 8 powers by order, check `displayName`) as the scriptable lift / gamma / gain.
4. **HQ test on a scratch project, never one in use: write property 0 back.**
   - Lumetri property 0 ("Blob") decodes, read as UTF-16 bytes holding UTF-8, to the whole Lumetri state as XML.
   - The curves are stored there as text: `ToneCurvesLuma "cubic,value:0@0;1@1"`, `HueSatCurve "non-over-const,value:1@0;1@1"`. The wheels and tints are probably stored there too once set.
   - The shader chain shows Basic Correction between a gamma 2.4 linearise and its inverse, so Exposure works as a linear-light gain.
   - The test: read property 0, edit one curve string, `setValue` it back, check by render.
   - If it works, Hue vs Sat (`muted_red`), RGB curves and the colour wheels become scriptable. Today they are UI-only (reality doc).
5. **Calibrate the slider models once, on one clip** (the method's Step 0: 10 stills, `calib.json`).
   - The fitted values are ΔR−B per Temperature unit, ΔG−M per Tint unit, Δp2 per Blacks unit, and so on.
   - Record them in the reality doc. Today the only data point is goddess C010 (+75 → about +0.115 R−B).
6. **Never use Color Match / Apply Match for a build.**
   - It writes the colour wheels (blobs we can't read back) and can reset existing Lumetri settings (Adobe).
   - Premiere 27.0 removes it.
   - Comparison View stays a director-side visual check.
7. **Premiere 27.0 is installed alongside 26.5.2.**
   - Its Color Mode retires the Lumetri panel and removes Clip Match.
   - Lumetri effects still open and edit in the Properties panel.
   - Before any reel moves to 27.0, HQ re-tests the reality doc's ❌ rows and the property map on 27.0.

## HQ decision
<!-- HQ fills this in. -->
