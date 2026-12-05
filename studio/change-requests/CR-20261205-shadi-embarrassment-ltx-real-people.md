# CR-20261205-shadi-embarrassment-ltx-real-people

| Field | Value |
|---|---|
| From reel | `projects/shadi-embarrassment/` |
| Arch version | 0.24.0 |
| Type | skill (`motion-and-ai.md`) · script |
| Severity | workaround |
| Status | open |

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
