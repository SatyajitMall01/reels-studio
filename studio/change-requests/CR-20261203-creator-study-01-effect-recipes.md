# CR-20261203-creator-study-01-effect-recipes

| Field | Value |
|---|---|
| From reel | `projects/creator-study-01/` (a study session) |
| Arch version | 0.21.1 when the study began; 0.22.0 at filing |
| Type | skill (effects-playbook menu) · script |
| Severity | polish (menu entries the director may or may not want; nothing is blocked) |
| Status | queued as a build in `studio/BACKLOG.md` (2026-12-03): rapid shutter picked by the director as an opt-in move, after tests; crash zoom and subject flash rejected (not built) |

## What happened
The director asked to "have or develop" the skills this creator teaches. Sixteen of his 48 reels are effect recipes, and three of his four most-viewed reels are among them. The readers took every value off the frames. The studio has none of these as a named move:

| Move | His recipe (values read off his screen) | Reel | Nearest thing here |
|---|---|---|---|
| **Rapid shutter** | 9 clips of 10 frames; each one a track higher and 4 frames later; each drops from one frame-height above to rest over 4 frames, eased in, motion blur on; a shutter sound on every drop | 11 | a flicker run (v0.15: one per reel, from the effect list, outside the hook, day footage only) |
| **Subject flash** | 4 cuts, 2 frames apart; pieces 2 and 4 copied to the track above; on each copy the subject is masked by hand and pushed to full white; a shutter sound on every cut | 09 | flashes are on the effect list only; `text_behind.py` already makes a subject matte |
| **Crash zoom** | 5-frame clips; an adjustment clip over each scaling 1.0 → 1.3 with motion blur | 12 | snap zooms: effect list only, never on night footage |
| **Analogue-tape look** | scan lines (frequency 14.7, angle 20.9°) + compression damage (quality 17.9) + a tape overlay clip in Screen mode at 108 % | 14, 15 | none; texture overlays are V4, ≤ 5 % |
| **Door-viewer look** | lens distortion at −1.0 with reflected edges, a ring graphic above at about 216 %, a knock sound | 07 | none |

Not listed: two reels that restyle footage through a sponsor's AI editor and generated stills (a wireframe-reveal transition, a print-poster restyle). Restyling camera footage conflicts with the camera-true grade and the AI-shot rules; they are recorded in the study, not proposed.

**What the views do and don't say.** These are the reels that travelled on a *tutorial* account, to people who want to learn the move. That says the moves are wanted by editors. It doesn't say a reel that uses one does better. The director's own notes on our reels ("glitchy, flickery", 2026-11-15) point the other way, which is why the restraint default exists.

## Workaround used in the study
One preview tool, so the director can see the top move on their own footage before it goes anywhere: `projects/creator-study-01/tools/burst_slide.py`.

```
burst_slide.py --shots <clip>@<s> <clip>@<s> ... -o out.mp4 [--fps 24] [--hold 10] [--step 4] [--slide 4]
```
- Positions are rendered at four times the frame rate and averaged, so the drop has real motion blur and the held frames stay sharp.
- Run on nine shots of a posted studio reel: 42 frames, 8 cuts. First rendered at a default 24 fps (1.75 s); the tool now takes the footage's own rate, and the preview was re-rendered at 25 fps (1.68 s). At 30 fps the same frame counts take 1.40 s. By the studio's own count that is a burst (4 or more cuts inside 2 s), and `pregate.py` would flag it unless it is a designed span.
- Preview and a 21-frame sheet: `projects/creator-study-01/analysis/burst/msa_burst.mp4` and `msa_burst_sheet.jpg` (git-ignored, local).

The other four recipes are written down, not built. The subject flash needs a matte per shot; the tape overlay in his demo is a downloaded clip of unknown licence, so ours would have to be made in code.

**Not tested:** any of these in Premiere; the burst at 25 or 30 fps; the burst through Instagram's encode (a small account's basic encode spends its bits on exactly this kind of motion).

## Proposed change
Only if the director, having watched the preview, wants the move on the menu:
1. **`.claude/skills/cinematic-reel/effects-playbook.md` §D**, a new entry:
   > **Rapid shutter (a designed move; a kind of flicker run, so the v0.15 limits apply: one per reel, outside the hook, day footage only).** 6–9 shots of 10 frames, each entering 4 frames after the last by dropping from above over 4 frames with motion blur; one shutter sound per drop, within 2 frames (§F). Preview with `scripts/burst_slide.py` on the reel's own shots; the director approves the preview before the build. Typed as a designed span for the pregate.
2. **`scripts/burst_slide.py`**: promote the prototype; HQ to add the shutter sounds from the earshot bank and a ProRes output for V2.
3. **`.claude/skills/cinematic-reel/effects-playbook.md` §C / §D**, one line each for the crash zoom and the subject flash, marked "recipe from a tutorial, not built or tested here", so a reel that picks one files a CR with what worked.
4. The tape look and the door-viewer look: **no entry**. Both are whole-picture treatments of the kind the 2026-11-15 diagnosis called over-processed.

If the director doesn't want it, close this CR as rejected; the recipes stay in `projects/creator-study-01/STUDY.md` §3.

## Conflicts
- **Restraint default (effects-playbook §0):** every move here breaks it unless the brief's effect list names it. "Two or fewer designed moves per reel" stands.
- **The flicker-run rule (v0.15):** a rapid-shutter burst is a flicker run. This CR doesn't ask to loosen its limits.
- **Borrowed footage:** every one of his demos runs on downloaded music videos. Ours run on the director's footage only.

## HQ decision
**Rapid shutter queued as an opt-in move, after tests; crash zoom and subject flash rejected** (HQ, 2026-12-03; a review agent ran `burst_slide.py`, and HQ checked the preview file and the playbook).
- **Rapid shutter.** Built as `burst_slide.py`, with one 1.75 s preview in the study's folder (1080×1920, 24 fps).
  - It is a new move, not a flicker run. A flicker run is hard cuts "with no flash or glitch effect added", at most one a reel, after 3 s, day footage only (effects-playbook §0 and §D).
  - The restraint default stands. If the director wants it, it is an effect-list move picked per reel, never a default.
  - **The question:** after watching the preview, do you want it on the menu?
  - **The director's answer (2026-12-03): "Opt-in, after tests".** It goes on the menu only once the tests below pass, as an effect-list move picked per reel.
  - **If yes, before it is offered in a brief:** renders at 25 and 30 fps (the tool defaults to 24), a Premiere route, a pregate span type, and a look through Instagram's re-encode.
- **Crash zoom and subject flash: rejected.** They are the creator's tutorial steps only. Neither was built or tested, and both overlap moves already on the effect list (snap zooms, flashes). Re-file with a preview if a brief asks for one.
- **Before any commit:** this CR and the tool's header describe the source reel by its view ratio, which points at one account. The study session has been asked to drop it.
