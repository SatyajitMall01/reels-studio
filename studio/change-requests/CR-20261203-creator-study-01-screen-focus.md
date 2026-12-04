# CR-20261203-creator-study-01-screen-focus

| Field | Value |
|---|---|
| From reel | `projects/creator-study-01/` (a study session) |
| Arch version | 0.21.1 when the study began; 0.22.0 at filing |
| Type | script |
| Severity | workaround (a prototype in the study folder; no reel has needed it yet) |
| Status | queued as a build in `studio/BACKLOG.md` (2026-12-03): not promoted; needs a real screen recording |

## What happened
- The reel-concepts breakdown lists, under craft-lesson, "No screen-capture route: recording an app screen, zooming on one control and marking it (cursor circle, arrow) has no script or motion-graphics template." `studio/BACKLOG.md` also has an open follow-up for a letterboxed (`contain`) fit in `split_stack.py`.
- This creator's 48 reels show what the route has to do. He **never leaves the whole window on screen**: the capture is cropped to the one panel in use in 41 of 48 reels and re-cropped every 0.6–1.5 s in the late ones; the 7 reels with the whole window sit at 0.4× his median, and his six sideways whole-window reels at 0.36–0.7×.
- The crop is what makes a 9:16 frame readable: on his panels the smallest labels measure about 10–14 px tall at 720 px width, so 15–21 px at 1080. The tool's floor is 16.
- The capture sits on black, below the top of the frame (the top 14–17 % is empty in the reels measured), over the speaker, with the seam at 50–52 %. A mark on the cursor (a ring, a dot or an arrow) appears in 11 reels.

`split_stack.py` fills a pane by cover-crop around a focus point: right for footage, wrong for a screen, where the box to show is exact and nothing may be cut off.

## Workaround used in the study
`projects/creator-study-01/tools/screen_focus.py`:

```
screen_focus.py --screen <recording|still> --focus focus.json --dur 6 -o <out> \
    [--face <clip> --face-in 0 --face-focus 0.5,0.35] [--seam 0.50] [--label-px 13]
focus.json: [{"t": 0.0, "box": [x, y, w, h]}, {"t": 2.4, "box": [...], "ring": [x, y]}, ...]
```
- Each entry is a hard switch to a new box (fractions of the screen source), fitted whole inside the pane on black, below Instagram's top 220 px; a ring is drawn where the entry says the click is.
- With `--face` it stacks the speaker below (cover-crop, as `split_stack.py`).
- With `--label-px N` (the height in source pixels of the smallest label that must be read) it **fails** any segment that shows that label under 16 px at 1080 wide.
- Writes a preview, a still of each segment, and the Premiere recipe per segment (Scale, Position, Crop; screen on V2 razored at each switch, speaker on V1), in the same maths as `split_stack.py`.

Test (studio files only: a studio render sheet as the "screen", a camera plate as the speaker; `analysis/screen_focus/`, git-ignored):

| Segment | Box | Magnification | A 14 px label shows at | Result |
|---|---|---|---|---|
| 0.0–0.8 s | 34 % × 16 % of the source | 2.8× | 39.3 px | passes |
| 0.8–1.5 s | 17 % × 8 %, with a ring | 5.6× | 78.5 px | passes |
| 1.5–2.2 s | the whole width | 1.0× | 13.4 px | **fails**: "crop tighter" |

The preview is 1080×1920, 25 fps, capture between y 220 and the seam at 960.

**Not tested:** a real app recording (none is on this Mac, and the study did not record the director's screen); a retina recording's label sizes; a cursor that moves inside a segment (the ring is fixed per segment); the Premiere recipe in Premiere (study sessions don't touch it).

## Proposed change
1. **`scripts/screen_focus.py`**: promote the prototype, or fold it into `split_stack.py` as `--top-fit contain --top-box x,y,w,h` with a focus list. HQ's call; the checks to keep are the top band, the whole box visible, and the label floor.
2. **`.claude/skills/cinematic-reel/effects-playbook.md` §E**, after the stacked-layout line, add:
   > **A screen in the top pane (a brief option):** never the whole window. `scripts/screen_focus.py` shows one panel at a time on black, below the top 220 px, switching by hard cut as the work moves on, with a ring on the click. The smallest label that must be read shows at 16 px or taller at 1080 wide, or the crop is tighter.
3. **`caption_lint.py`**: no change. A keyword pop over the speaker's pane is an ordinary caption item.

## Conflicts
None. It is a layout the brief picks, like the stack it sits in. A ring is a mark with a visible cause, not a designed move.

## HQ decision
**Queued as a build** (HQ, 2026-12-03; a review agent ran the tool and read its code. Not promoted to `scripts/`).
- **What holds.** A zoomed screen pane above the speaker is a layout the studio can't make today: `scripts/split_stack.py` fills a pane by cover-crop only (`--top-fit` has one choice, `cover`).
- **Before it can be promoted:**
  - a real screen recording from the director. The tool has only seen made-up input;
  - the right 120 px band. The tool lays out from x 24 to 1056, so "Conflicts: None" is wrong against CLAUDE.md §3 (V5: clear of the right 120 px);
  - the Premiere recipe run once and read back;
  - folded into `split_stack.py` as a pane fit, not a second stacking tool;
  - temp files cleaned up, the frame rate taken from the footage (it defaults to 25), dead code removed.
- **It matters only if the director wants screen-lesson reels** (`CR-20261203-creator-study-01-screen-tutorial-profile`).
- **Queued in `studio/BACKLOG.md`.**
