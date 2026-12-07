# CR-20261205-shadi-embarrassment-ltx-real-people

| Field | Value |
|---|---|
| From reel | `projects/shadi-embarrassment/` |
| Arch version | 0.24.0 |
| Type | skill (`motion-and-ai.md`) · script |
| Severity | workaround |
| Status | partly done (v0.25.0): an identity route for real photos is a brief option (`scripts/ltx_identity.py`, `motion-and-ai.md` §3); the prompt rules of proposal 1 and the helpers of proposal 3 wait on the director, in `studio/BACKLOG.md` |

## What happened
19 LTX-2.3 local scenes (q4, distilled, 1280×704, 24 fps), each made from a real photo of real people (the groom and his friends). Eight needed a retake. Every failure came from the action or the camera, not the model's quality:

| Scene | Prompt | Failure |
|---|---|---|
| s46 | top-down camera, slowly rotating | a face melted after 0.6 s |
| s34 | a lift that turns a friend whose face the photo hides | the model drew the hidden face |
| s23 | laughing behind his hand, reaching toward the lens | it drew the face the hand hid |
| s07 | a push-in on a small GIF | the three faces were redrawn and drifted |
| s40 | a painted wall behind him | a cartoon face grew in the art |
| s28 | the man wakes and turns over | a stray arm, his face changed, his vest opened |
| s36 | Santa pulls the fake beard | ends before the beard comes off (`max_s`) |

Also:
- **Time:** 8–17 min per 3–5 s scene with swap at 15–17 of 16–18 GB. Premiere had to stay closed, so other sessions had to be told.
- **Output:** a 4-frame step cadence on some scenes, and the first frame is the photo itself, so there's a pop to frame 1.

## Workaround used in the reel
- **Prompts:** a static camera, small actions, and any hidden face kept hidden ("his face stays behind his hand the whole time"; "the man keeps sleeping and does not move his arms; his vest stays in place"); "no faces or figures anywhere in the artwork". Seed 11 for retakes. Every retake that applied these held identity.
- **Pipeline** (`projects/shadi-embarrassment/tools/scenes.py` and `build_reel.py`):
  - skip frame 0 and any still head;
  - `max_s` before a face drifts;
  - retime with minterpolate 4× instead of freezing;
  - even-motion picking for the cadence;
  - `fy` to frame from the top when eyes sit near the scene's top edge;
  - `--finish` for ungraded ProRes plates plus a ProRes 4444 type layer for Premiere.

## Proposed change
1. **`motion-and-ai.md`, a "real people" block for image-to-video:**
   - static or near-static camera; no orbit or rotation;
   - no push-in on a source under about 800 px;
   - no action that turns a hidden face to camera, lifts a person, wakes a sleeper or brings a new limb into frame;
   - "no faces in the artwork" when a wall carries art;
   - check every scene at 100 % at start, middle, end and every head turn.
2. **A budget line:** LTX local at about 12 min per 5 s scene on the 24 GB Mac, sequential only, Premiere and VoiceStudio unloaded, with a generation window logged in `project.md`.
3. **Promote the reel's helpers to `scripts/`** if HQ wants them: the scene retime (minterpolate 4× with even-motion picking) and the `--finish` plate/type split. Both are inside `projects/shadi-embarrassment/tools/build_reel.py` today.

## HQ decision
**2026-12-06, v0.25.0, in part.** HQ tested scene s46 with an edge control clip and the Union Control adapter (`studio/reviews/ltx-cinema-repos-2026-12-05.md` §6), and the director said "Yes, add it".
- **Proposal 1, answered another way for the main case.** The reel's own retake of s46 (a static camera and small actions in the prompt, first frame only) scored a face match of 0.44–0.51, and one face read as someone else by the end. The control-clip route scored 0.94–0.99, and held the faces through a 6° turn. So the rule that went in is the route, not the prompt block: `motion-and-ai.md` §3, "A photo of real people brought to life", with `scripts/ltx_identity.py`. Its "check at 100 % at start, middle and end" is the script's `check` sheet.
- **Still open, for the director:** the rest of proposal 1's prompt rules (no push-in on a source under about 800 px, hidden faces, wall art), which HQ hasn't tested and which the route doesn't cover; and proposal 3's helpers.
- **Proposal 2, for this route only:** the rule gives the time (7 to 8.5 minutes for 3 s), Premiere closed by the director, the generation window in `project.md`, and one run at a time, which the script enforces. A budget line for plain LTX waits with the rest.
