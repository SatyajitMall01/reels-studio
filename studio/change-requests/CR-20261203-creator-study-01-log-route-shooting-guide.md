# CR-20261203-creator-study-01-log-route-shooting-guide

| Field | Value |
|---|---|
| From reel | `projects/creator-study-01/` (a study session) |
| Arch version | 0.21.1 when the study began; 0.22.0 at filing |
| Type | rule (the shooting guide) · skill note |
| Severity | polish (one row of the guide points the director at a setting their phone doesn't have) |
| Status | queued in `studio/BACKLOG.md` (2026-12-03): the director says Apple Log is offered; waits on one short test clip from them |

## What happened
`studio/shooting-guide-blackmagic-cam.md`, Codec row: "HEVC 10-bit, or Apple Log, if your app version offers it … Apple Log needs a log → Rec.709 conversion in the edit, which the studio hasn't tested yet: tell HQ before the first log shoot".

The creator has six reels on exactly that route (reels 44, 04, 02 on colour management; 43 and 01 on the output transform; 10 on phone log). Read off his frames:

| Where | Setting | Value |
|---|---|---|
| Phone | Camera → Formats | ProRes on; ProRes encoding = the phone's second-generation log profile |
| Project colour management | Colour science | the app's manual (display-referred) mode |
| | Timeline colour space | the app's wide gamut with its intermediate log curve |
| | Output colour space | Rec.709 at gamma 2.2 for social delivery (the Mac variant of that tag on a Mac); gamma 2.4 for broadcast |
| First step of the grade (input transform) | from | the camera's colour space and log curve (shown for one mirrorless log format and for the phone's log) |
| | to | the wide gamut and intermediate curve |
| Last step (output transform) | from → to | the wide gamut and intermediate curve → Rec.709, gamma 2.2 in four reels and 2.4 in one |
| | tone mapping | the app's default method, adaptation 9.00, no gamut mapping (shown, never said) |
| Between them | every correction | exposure, balance, contrast, saturation |

**Checked against the director's footage:**
- The guide's own header says what the camera gave: HEVC, 8-bit, Rec.709, from Blackmagic Cam on the iPhone 17 (487 clips). One reel's ingest report (men-sit-alone) reads the lens as that phone's main or 26 mm lens, with no "Pro" in any of its 32 lens strings.
- ProRes and the log profile are recorded by the Pro models of the phone only (the editor's knowledge; not checked on the maker's page, since this study opened no web page). On that reading **the Codec row offers a setting today's camera can't record**, and "if your app version offers it" puts the blame on the app.
- So the creator's log lessons don't apply to any footage the studio holds. Nothing could be tested on real log files. His output gamma is not consistent across his own reels, so it is not a setting to copy.

## Workaround used in the study
None. No log file exists here, DaVinci Resolve is not installed, and study sessions don't touch Premiere.

## Proposed change
1. **`studio/shooting-guide-blackmagic-cam.md`, Codec row.** Replace the first cell and the note with:
   > **HEVC at the highest bitrate; 10-bit if the app offers it on this phone.** Log and ProRes are recorded only by the Pro models. If the camera changes to one that records log, tell HQ before the first shoot: the log → Rec.709 route is not tested here.

   HQ should confirm the phone model with the director in one question before applying (the lens strings suggest it; they don't prove it).
2. **`.claude/skills/cinematic-reel/effects-playbook.md` §A1**, at the log exception ("a camera log→Rec709 conversion LUT may be a clip's single Lumetri"), add one sentence:
   > Corrections belong **before** the conversion to Rec.709 (a colourist's rule: exposure and balance are made in the camera's wide space, the output transform comes last). A LUT in Lumetri's Input slot runs before the Basic controls, so they act after it: on the first log reel, test both orders on stills and record which one keeps the highlights.
3. **`studio/BACKLOG.md`**: one line, "First log shoot: test Premiere's own log handling against an input LUT; settle the output gamma (2.2 or 2.4) by a phone check with the director."

## Conflicts
None. Item 2 is a test to run, not a rule.

## HQ decision
**Queued: waits on a test clip** (HQ, 2026-12-03).
- **The question:** does Blackmagic Cam on your phone offer Apple Log as a recording option?
- **The director's answer (2026-12-03): "Yes, it's there".** HQ has asked them for one short log clip (a face, day and night). Until it exists and is measured, the shooting guide stays as it is.
- **Nothing here is tested.** The studio holds no log clip, so every number in the proposal is the creator's lesson, not a measurement.
- **No rule text until a log clip exists.** If it is offered: one short test (a face, day and night), measured through `scripts/ingest_report.py`, the conversion-LUT route (CLAUDE.md §2.5) and the camera check, before `studio/shooting-guide-blackmagic-cam.md` changes.
- **If it is not offered:** closed as not applicable.
