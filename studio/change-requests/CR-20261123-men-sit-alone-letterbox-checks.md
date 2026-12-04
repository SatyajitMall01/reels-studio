# CR-20261123-men-sit-alone-letterbox-checks

| Field | Value |
|---|---|
| From reel | `projects/men-sit-alone/` |
| Arch version | 0.12.0 |
| Type | script |
| Severity | workaround (did it the slow way) |
| Status | open |

## What happened
The reel uses the **16:9 film frame** (effects-playbook §B option B, offered first since v0.12): landscape clips at Scale 28.125 with Premiere **Rotation ±90**, inside black bars (picture window y 656–1264 of 1080×1920). `pregate.py` failed the offline preview `men-sit-alone_p1.mp4` on two checks, and both are false alarms:

1. **`frame_scan.py` "frozen":** C077, C066, C083 and C087 are locked-off holds, as in the director's references. The scan measures the whole 9:16 frame, so the 68 % of black bars dilutes the frame difference below the frozen threshold. Inside the window, the frame diffs are 0.29–1.67 and no frame repeats (bake checked: 0 duplicates).
2. **`camera_fidelity.py`, FAIL on all 10 shots:**
   - It compares the whole frame, so "crushed 68 %" and "luma −0.2…−0.37" are the bars.
   - Its framing search doesn't model Premiere's Motion Rotation: "no framing found near camera 2.33 s" on C073, and widths of 37–56 %.

The new v0.12 framing default therefore can't pass the pregate.

## Workaround used in the reel
`projects/men-sit-alone/tools/window_check.py` crops the window (y 656–1264) from the render. For each shot it rebuilds the camera frame through the EDL's rotation, Scale and Position, then compares:
- luma, saturation, hue, crushed and clipped %;
- frozen runs inside the window.

Result on p1: PASS on all 10 shots (luma within 0.01 of camera, hue within 3°, no frozen runs). `quality_probe.py` without `--window` passed (noise 0.047, motion 1.49), but that number is bar-diluted: see item 5.

## Proposed change
1. **An EDL / map field for the picture window**, e.g. `"window": [0, 656, 1080, 608]` (or an overlay flagged as a matte).
   - `frame_scan.py`, `camera_fidelity.py` and `render_diff.py` measure only inside it.
   - `pregate.py` passes it through to every check, not only to `motion_audit` and `quality_probe`, which already take `--window`.
2. **`camera_fidelity.py` models `rotation`** from the map: Premiere Motion Rotation ±90/180, applied before scale and offset.
3. **`storyboard.py` and `preview_edl.py`:** don't report "black edges" for shots inside a declared window.
4. Optionally promote `window_check.py` as a fallback.
5. **`quality_probe.py` targets vs windows** (found on p2):
   - **Bars dilute the noise reading:** measured on the whole frame, the black bars are the flat blocks the noise median uses, so a letterboxed reel reads about 0.03–0.05 regardless of its picture. With `--window 0,656,1080,608` (full-resolution pixels) the same p2 reads 0.49, and C087 0.71.
   - **The targets have the same problem:** `reference-targets.json` was measured on whole frames, and 23 of the 30 references are letterboxed, so the 0.08 target is probably bar-diluted too.
   - **Fix:** re-measure the references inside their picture window and store both numbers.
   - **The docs:** pregate's help should say the window is in full-resolution pixels. I first passed half-resolution values, and every shot read 0.0.

## Addendum 2026-11-24 (p4, full-frame 9:16)
- **`quality_probe.py` reads a fade to black as grain.** In p4, 11_C090 fails at noise 1.07. The fade segment alone (28.5–30.09 s) reads 1.13; the shot's clean middle can't be measured (motion 6.4, as in the camera file). The whole-frame brightness compensation doesn't cancel a multiplicative fade. **Proposed:** exclude `--designed` fade, dissolve and transition spans from the noise sample, not only from flicker and cadence.
- **`camera_fidelity.py` on full-frame 9:16 crops of rotated landscape clips:** "weak match (NCC 0.02–0.15)", plus width FAIL at 34–42 %. The second is by design for a full-bleed crop (§B option A). Same rotation gap as item 2.

## HQ decision
<!-- HQ fills this in. -->
