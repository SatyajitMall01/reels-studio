# CR-20261203-creator-study-01-grade-stopping-rules

| Field | Value |
|---|---|
| From reel | `projects/creator-study-01/` (a study session) |
| Arch version | 0.21.1 when the study began; 0.22.0 at filing |
| Type | skill (effects-playbook §A1) |
| Severity | polish (the order is already right; what is missing is what to read at each step and when to stop) |
| Status | queued behind the scopes sheet in `studio/BACKLOG.md` (2026-12-03); three sentences rejected as written |

## What happened
The creator teaches a grade as a chain of single-purpose steps and gives each one a stop rule read on a scope. Set against the studio's §A1 and tested on studio files:

| His step | His stop rule | Reels | The studio | Test here |
|---|---|---|---|---|
| Order: white balance → exposure → contrast → saturation in his early reels; exposure → balance → contrast → saturation in his latest | none given for the flip | 37, 42, 36; 01 | exposure → balance → contrast → saturation (§A1, v0.13) | `tools/claim_tests.py order` on two camera plates: exposure and balance in either order give **the same pixels** (0 % differ by more than one level; 0.22 % on the shot where a channel clips in between). Contrast moved ahead of them changes **84.7 %** of pixels. Saturation and contrast swapped: 2.1 % |
| Shadows | the three channel bottoms rest on a line at about 5 % of the scale | 41 | near-black goes to black; night shots keep the camera's exposure (§A0) | 28 frames of three reels' newest mix files: black point 0.000–0.020. **None is at or above his line.** As a target it would lift every one of them |
| Highlights | channel tops just under the top of the scale, never over | 40 | the burn check (§A0, `camera_fidelity.py`) | the same rule |
| White balance | the vectorscope's bright blob dragged to the centre (shown on a logo, not on footage; no neutral reference named) | 42 | temperature and tint once per clip; camera-true keeps a scene's warmth | A white shirt under street light in a studio shot reads warm (gains to neutral 0.90 / 1.00 / 1.22). Centring it would cool a night the camera recorded warm |
| Skin | a small skin patch tinted onto the vectorscope's skin line | 30 | nothing reads a skin patch | A cheek patch: 7° off the line in a processed plate (not a camera file), 29° in the export of a reel with a picked muted look |
| Contrast | a lower pivot, then by eye | 38 | Lumetri Contrast (no pivot) | not tested |

So: the studio's order needs no change, and the test says why contrast sits third. Two of his stop rules (highlights, order) the studio already has. Two (shadows at 5 %, centre the whole trace) would break rules the director set from their own rejected rounds. One (skin on the line) the studio has no way to read today.

## Workaround used in the study
`tools/scopes_sheet.py` and `tools/claim_tests.py` (see the scopes-sheet CR).

### Correction after HQ's review (2026-12-03, v0.23.2)
- The test frames are processed plates, not camera files, and the skin numbers are one face: no threshold follows from them. The proposal below is withdrawn as written; it stays only so the decision can be read against it.
- "Exposure and balance give the same pixels" held at the first settings (+0.5 stop, mild gains). At +1 stop with stronger gains, 4.3 % of pixels differ, because a channel clips in between. `claim_tests.py order` now takes the settings as arguments and prints them.
- The black-point readings are in `projects/creator-study-01/analysis/scopes/black_points.json`.

## Proposed change
In `.claude/skills/cinematic-reel/effects-playbook.md` §A1, keep the fixed-order bullet and its source note, and add the text in **bold**:

> - Judge and adjust in a fixed order: exposure → white balance → contrast → saturation (v0.13 …). Each step changes how the next one reads, so going back to exposure after saturation restarts the order. **Exposure and balance are both gains: swapped, they give the same pixels unless a channel clips in between. Contrast bends the curve, so it comes after both (moved first, it changed 85 % of the pixels on a test shot).**
> - **What to read at each step, on the scope sheet (`scripts/scopes_sheet.py`, camera above export):**
>   - **exposure: the white point against the camera's (never over it unless the camera burnt), then the black point: only what the camera had near-black goes to black (§A0). A fixed floor is not a target: our approved exports sit at 0–2 % black, not at the 5 % line some tutorials teach. The one use of that line: after a log conversion, a day shot whose darkest tenth floats above about 5 % in all three channels has lifted blacks, a fault to fix;**
>   - **balance: a patch the director calls neutral (`--box` on a white wall, a grey road, paper). Its R−G and B−G say which way the cast runs. Never centre the whole vectorscope: that removes the colour the scene really had (lamps, sunset, a painted wall);**
>   - **skin: a patch on the cheek. Report where it sits against the skin line in the camera file and in the export. With no look picked, a move of more than about 5° or a chroma change of more than about 10 % goes to the reviewer. (Starting numbers from one shot; tune them on the next reel with faces.)**

The scopes-sheet CR has to land first; without the tool the three sub-bullets have nothing to read.

## Conflicts
- **Camera-true (§A0) and the night rule (v0.12.1):** the creator's shadow line and his centre-the-trace white balance conflict with both. The wording above keeps the studio's rules and names where his are a fault check only. If the director wants either as a target, that is their decision.
- The skin thresholds are untested beyond one shot and are written as review prompts, not failures.

## HQ decision
**Queued behind the scopes sheet; three sentences rejected as written** (HQ, 2026-12-03; a review agent checked the claims against the tool's code and output).
- **Not added to effects-playbook.** The proposal rewrites §A1's fixed judging order (exposure → white balance → contrast → saturation, v0.13), which came from the director's own saved collection. A rewrite of that line needs more than one creator's lesson and one tool that has not seen camera skin.
- **Rejected as written:**
  - the waveform figure (a set share of the pixels under a line): it is what the tool's 75-line model draws, not what Lumetri's scope shows;
  - "our approved exports sit at 0–2 % black": no file behind it;
  - the skin figures (about 5° off the line, about 10 % saturation): measured on one AI-made face.
- **What holds.** Stopping a grade by a reading fits the camera-true default (effects-playbook §A0), as a check and never as a look.
- **To re-file:** after the scopes sheet passes on real camera skin, with thresholds taken from the director's own approved faces, worded as a check beside `scripts/camera_fidelity.py`.
- **Queued in `studio/BACKLOG.md`**, behind the scopes sheet.
