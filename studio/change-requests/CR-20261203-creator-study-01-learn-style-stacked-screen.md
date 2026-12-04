# CR-20261203-creator-study-01-learn-style-stacked-screen

| Field | Value |
|---|---|
| From reel | `projects/creator-study-01/` (a study session) |
| Arch version | 0.21.1 when the study began; 0.22.0 at filing |
| Type | script |
| Severity | workaround (the layout and shape rows were filled from the readers' counts instead) |
| Status | queued as a build in `studio/BACKLOG.md` (2026-12-03): item 4 first |

## What happened
`scripts/learn_style.py --name screen-tutorial` on 48 reels of one creator (`projects/creator-study-01/analysis/style/screen-tutorial/`, git-ignored). Four readers coded each reel's layout shares by eye. Against them:

| Group | Split share, measured | "Other", measured | Split share, by eye |
|---|---|---|---|
| The 24 early reels (a 16:9 face band on black, capture above it) | 0.68 | 0.00 | 0.56 |
| **The 12 late reels (full-frame face, then a panel-cropped capture on black over the face)** | **0.14** | **0.65** | **0.74** |
| All 48 | 0.40 | 0.06 | 0.61 |

1. **A screen capture on black over a face is read as "other".** Measured split share is within 0.15 of the readers' on 26 of 48 reels; 9 reels the readers put at 0.4 or more read under 0.2. Eight are among the 12 late reels and the ninth (reel 13) uses the same format: the top pane is mostly black with a small bright panel that changes every 0.6–1.5 s, so no steady seam is found. The late reels are his best run (over twice his median views), so the profile's layout line is wrong exactly where it matters.
2. **Where a seam is found, it is right:** within 5 points of the readers' on 29 of 38, median difference 0.2 points.
3. **Shape labels are wrong on stacked frames.** The header reads "vertical 9:16 ×26, 4:5 with bars ×16, square with bars ×3, 4:3 with bars ×1, vertical 9:16 with bars ×2". Every file is a full 9:16 frame; the black around a face band or a cropped capture is read as bars. (Same family as the open backlog item on boxed pictures.)
4. **A first frame was dropped as a non-cut in 21 reels.** Right for a file's start artefact, but here it is a designed entry (a zoom-blur or flash frame at 0.0 s). The profile should say so, since "enters on a blur" is a habit of this format.
5. **"Pauses ≥ 0.25 s: 0" and "Median pause 0.0 s" on all 48.** The known word-timing gap (backlog). Here it happens to be true: HQ's `pause_map.py`, tried read-only on two reels, found no pause of the minimum length (VAD mode, voice over a bed). The row still can't tell "no pauses" from "can't measure".
6. **The experimental first visual change** was within 0.5 s of the readers' on 37 of 48 (77 %; 62 % on the earlier set).

## Workaround used in the study
The by-eye rows of the study's `STYLE.md` carry the readers' counted shares (`analysis/rows_report.md`): split 61 % of the runtime (36–76 %), seam 50 % (50–52 %), face full frame 18 %.

## Proposed change
In `scripts/learn_style.py`:
1. **A "stack on black" layout.** When the upper part of the frame is mostly black with a bright box that keeps changing, and the lower part holds a steady picture, count the time as split with the seam at the lower picture's top edge. Test against this set: the 12 late reels should move from 0.14 to within 0.15 of 0.74. The readers' rows (`references/notes/rows_*.jsonl`, one JSON line per reel with `share_split`, `seam_pct`, `tiers`) are the ground truth; they stay in the study's git-ignored folder for HQ to use.
2. **Shape from the file when the frame is full.** A 9:16 file whose black regions change during the reel is a layout, not bars: label it "vertical 9:16" and let the layout row carry the stack.
3. **Count dropped first frames in the profile** as "enters on a transition frame in N references" instead of only "dropped".
4. **Pause rows:** print "can't measure (word timings)" when every reference reads 0, until the pause map feeds this row.

## Conflicts
None.

## HQ decision
**Queued as a build** (HQ, 2026-12-03; a review agent checked the findings against `scripts/learn_style.py`).
- **What holds.** `learn_style.py` reads a stacked reel (screen above, speaker below) as one picture, so its motion, layout and cut rows mix two panes. Item 4 is the smallest and safest: print "can't measure (word timings)" where every reference reads 0, in place of a false 0.
- **Not applied now.** `learn_style.py` is behind every approved style profile. A change to how it reads a picture needs a test on a stacked reel, and a re-run of the existing profiles to show their numbers don't move.
- **Queued in `studio/BACKLOG.md`**, item 4 first.
