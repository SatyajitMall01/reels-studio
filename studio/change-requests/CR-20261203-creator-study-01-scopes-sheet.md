# CR-20261203-creator-study-01-scopes-sheet

| Field | Value |
|---|---|
| From reel | `projects/creator-study-01/` (a study session, not a reel) |
| Arch version | 0.21.1 when the study began; 0.22.0 at filing |
| Type | script · skill |
| Severity | workaround (colour is verified "by render" with numbers but no scopes; a skin patch has no measure at all) |
| Status | queued as a build in `studio/BACKLOG.md` (2026-12-03): not promoted; needs a run on real camera skin |

## What happened
The director asked the study to learn one colourist's lessons and "have or develop those skills or tools". In his 15 grading lessons every stop rule is read on a scope:

| Step | What he reads | Reel |
|---|---|---|
| White balance | the vectorscope: the trace of the whites against the centre | 42 |
| Shadows | the RGB parade: the trace bottoms against a reference line | 41 |
| Highlights | the parade: the trace tops against the top of the scale | 40 |
| Skin | the vectorscope: a small skin patch against the skin line | 30 |
| Contrast | the parade is open while he drags | 38 |

The studio's editor can't open Premiere's Lumetri Scopes. `grep -il "vectorscope\|parade" scripts/*.py` finds nothing. `camera_fidelity.py` and `colour_report.py` give whole-frame numbers; no script draws a scope, reads a patch, or reads skin against a skin line. `CR-20261024-pujo-ki-asolei-sobar-skin-qa` (open) asked for a skin measure after five colour rounds, and found that a colour-only skin mask also catches warm walls and cloth.

## Workaround used in the study
`projects/creator-study-01/tools/scopes_sheet.py` (numpy + PIL + ffmpeg, under half a second a frame):

```
scopes_sheet.py <export> --t 29.0 --ref <camera file> --ref-t 0.93 \
    --box 0.56,0.36,0.10,0.06 --ref-box 0.58,0.27,0.10,0.06 -o sheet.png --json out.json
```
- Draws the frame, a luma waveform, an RGB parade and a vectorscope at 2× with 25 % and 50 % rings and the skin line (123°), for the camera file above the export.
- Prints: black point, white point, median, crushed and clipped share; R−G and B−G in the darkest tenth, the brightest tenth and the near-neutral midtones; chroma p50 and p95; and, with `--box`, the patch's mean colour, its channel offsets and its angle off the skin line. The patch is placed by the editor, so a warm wall isn't read as skin (the 2026-10-24 CR's finding).

Run on a posted studio reel (men-sit-alone v5c, shot 11, a close face, against the plate the map names for it, which is **not a camera file**; see the correction below):

| Reading | Plate | Export | Change |
|---|---|---|---|
| Black point (luma p0.5) | 0.0129 | 0.0106 | −0.002 |
| White point (p99.5) | 0.876 | 0.823 | −0.053 |
| Median | 0.254 | 0.184 | −0.070 |
| Chroma p95 (share of the 75 % ring) | 0.731 | 0.444 | −0.287 |
| Cheek patch: chroma | 0.258 | 0.067 | −0.191 |
| Cheek patch: angle off the skin line | +7.2° | +29.4° | +22.2° (toward yellow) |

The reel's muted look took three quarters of the skin's chroma and moved what was left 22° off the line. Whether that is right is the director's call; today no script shows it.

Also run: shot 04 of the same reel (a patch on hair read as no skin: the box must be on skin), and 28 frames of three reels' newest mix files for the black point (0.000–0.020; now saved, see the correction below). Sheets and JSON: `projects/creator-study-01/analysis/scopes/` (git-ignored).

**Not tested:** 10-bit or HDR sources; a landscape export (the frame is cover-cropped to 9:16); the skin line on very dark or very light skin under coloured light; any use inside the pregate.

### Correction after HQ's review (2026-12-03, v0.23.2)
- **Provenance.** "Camera" above was wrong: the frames it was tried on are not camera files. They are processed plates of one posted reel (per HQ's check of that reel's map: stock clips, depth-blur and clarity plates, a generated insert), and the first run paired the export with plates named in a later map version. Re-run with `--map` on the map that matches the export (13 sheets, `analysis/scopes/msa_v5c_map/`, each JSON naming both files). The skin figures come from one processed face and show only that the tool reads a patch; they are no threshold.
- **"No scopes" overstated.** `scripts/colour_report.py --gold` already reads a warm shot's midtone hue, and `CR-20261024-pujo-ki-asolei-sobar-skin-qa` is open. What is new here is the scope picture and the placed patch.
- **The black-point figure now has a file:** `analysis/scopes/black_points.json` (28 frames read, 11 + 10 + 7; three more times fell past one export's end). Whether each of the three mix files is the approved version was not checked.
- **Tool v2** (same file): range and matrix read from the file's tags, not forced to TV; the input path, time, box and tags written into the JSON; a `--map` input; fonts tried in turn, then Pillow's own. The drawn waveform is the tool's own and was never checked against Lumetri's; nor was the 123° skin line.

## Proposed change
1. **`scripts/scopes_sheet.py`**: promote the prototype. HQ to add: `--map analysis/map_v<N>.json --shots` to take the camera clip, time and framing from the map as `camera_fidelity.py` does (the prototype takes a hand-placed `--ref-box` when the framings differ).
2. **`.claude/skills/cinematic-reel/effects-playbook.md` §A1**, after the fixed-order line, add:
   > **Read each step on a scope sheet** (`scripts/scopes_sheet.py <export> --t … --ref <camera file>`): exposure on the waveform, balance on the parade's bottoms and tops and on a patch the director calls neutral (`--box`), skin on the vectorscope with a patch on the cheek. The sheet shows the camera file above the export. It measures; it sets no target: the camera-true bands of §A0 decide.
3. **`.claude/skills/cinematic-reel/review-gate.md`**: a shot with a face gets its scope sheet with a cheek patch in the reviewer's pack (HQ decides whether that is every face shot or only REVIEW shots).
4. **`CLAUDE.md` §5**, one line under "Camera check":
   > Scopes: `scripts/scopes_sheet.py <export|still> [--ref <camera file>] [--box x,y,w,h]` draws a waveform, an RGB parade and a vectorscope with the skin line beside the frame, and prints the black and white points, the channel offsets and a patch's reading. A measure for the editor and the director, never a target.

## Conflicts
None with the camera-true grade: the tool grades nothing. The creator's own white-balance rule ("centre the whole trace") **does** conflict with camera-true and is not proposed; only the patch read is.

## HQ decision
**Queued as a build** (HQ, 2026-12-03; a review agent ran the tool and read its code, and HQ checked the map and the studio's own tools. Not promoted to `scripts/`).
- **What holds.** The tool runs, makes no network calls and installs nothing. A waveform, a parade and a vectorscope with a skin line on one sheet is new to the studio.
- **What doesn't hold:**
  - the "camera plates" it was tried on are not camera files: `projects/men-sit-alone/analysis/map_v5c.json` names stock clips, depth-blur and clarity plates and an AI-made eye insert;
  - the "28 frames of three approved exports" has no file behind it;
  - "the studio has no scope" overlooks `scripts/colour_report.py --gold` (midtone hue on warm shots) and the open `CR-20261024-pujo-ki-asolei-sobar-skin-qa`;
  - a frame takes about 0.47 s, not 0.3.
- **Before it can be promoted:**
  - a run on real camera skin from the director's footage: three or more faces, day and night;
  - a `--map` input, so it reads the shots a reel uses;
  - range handling (it forces TV range), and the input path, time and box written into its JSON;
  - the skin line (123°) checked once against Lumetri's vectorscope;
  - a font that isn't one macOS path;
  - one decision on how it sits with `colour_report.py --gold` and the skin-check CR.
- **Queued in `studio/BACKLOG.md`.**
