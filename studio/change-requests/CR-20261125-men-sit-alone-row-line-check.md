# CR-20261125-men-sit-alone-row-line-check

| Field | Value |
|---|---|
| From reel | `projects/men-sit-alone/` |
| Arch version | 0.12.1 |
| Type | script |
| Severity | workaround |
| Status | open |

## What happened
- **The defect.** p5g carried a dark 3 px line (rows 444–447, ~60 % of the row's value), edge to edge, in every shot from about 3 s to the end.
- **Where it came from.** The raw cut (`preview_edl.py`) was clean. The line was in the graded file (reel-local `tools/grade_v3.py`).
- **Not reproducible.** The same code on the same raw, run again (and replayed frame by frame in a fresh process), produced no line. Cause unknown: a one-off fault in that render.
- **How it got through.** `pregate.py` passed it:
  - `render_diff` reported only C087 as changed (the line sat under its threshold);
  - `frame_scan` has no row-artefact check.
- **Who caught it.** The reviewer, by a per-row diff against the previous version.

## Workaround used in the reel
- `projects/men-sit-alone/tools/linecheck.py <input> <output>`: compares every 10th frame of a render with its input, and flags a row that stands out from its neighbours more in the output than in the input.
- Run after every grade.
- Title band edges are designed and read as flags.

## Proposed change
In `scripts/pregate.py` (or `frame_scan`), add a **row/column artefact check**: per frame, the second difference of the row means (and column means). FAIL when a row departs from its neighbours by more than about 6/255 on more than a few consecutive frames outside `--designed` spans. Do the same in `render_diff`: report a row/column-shaped change even when the mean diff is below threshold.

## HQ decision
<!-- HQ fills this in. -->
