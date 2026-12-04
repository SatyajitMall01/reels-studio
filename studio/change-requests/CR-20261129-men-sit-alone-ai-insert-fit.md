# CR-20261129-men-sit-alone-ai-insert-fit

| Field | Value |
|---|---|
| From reel | `projects/men-sit-alone/` |
| Arch version | 0.12.1 |
| Type | skill |
| Severity | workaround |
| Status | partly done (v0.23.0): item 2 not added |

## What happened
The director asked for an insert: "one more close-up of eyes on which screens are flashing" (v5b). It took four tries.
1. **The first still was a face close-up.** The director answered "Not like this, I meant only the eyes, no face", with a reference of an eye macro and the note "but Indian and a little from far". One Kling run (8.75 credits) had already gone on animating the rejected face. The scope (how much face) was never asked.
2. **The second still matched the reference, not the reel.** It was clean and detailed, with no grain and studio colour. Asking to make it "a little older" sent us off course ("the man looks older" / "the image needs to be old"). The director then said what he meant: "Understand the characters in the reel, the quality of the videos … the clarity, the image processing, and the color, everything should fit into the reel."
3. **The fit pass worked:** the still was matched to the neighbouring real shot (C087), with skin hue and saturation, softness (blur radius by edge spectrum), noise level and colour measured on the real frame and applied before animation. It was approved and animated.
4. **Kling's output then needed fixes.** It boiled (quality probe 0.61), the blink ran at half speed, and the temporal fix ghosted the eye. That took three review loops.

## Workaround used in the reel
- `renders/gen/v5/eyes_insert/`: the reel frame refs (`reel_c087_frame.jpg`, `reel_c083_frame.jpg`), the raw still, the matched still `eye_reelfit.png`, and `eye_only.json` (the measured targets).
- After Kling: blink frames retimed 2×; a centre-weighted 5-frame mean only on still stretches, with motion frames left untouched (`renders/plates_4k_b/04b_AI_eye_final2.mov`).

## Proposed change
1. `motion-and-ai.md` §3 (before any paid run):
   - **ask the scope in the director's words**: what is in frame (only the eyes / the face / the hands), how far, and which reel shot it sits next to. Show one still before any animation run.
   - **"Fit the reel" is a required step:** measure the neighbouring real shot (skin hue and saturation, noise, softness, black level, colour balance) and match the still to it, on a sheet beside that neighbour at phone size. A generated still that looks better than the real footage is wrong.
2. `film-emulation-prompts`: for close-ups, describe the reel's capture ("phone camera, slight noise, natural softness"), not a macro lens, unless the director asks for macro.
3. `motion-and-ai.md`, after animation:
   - check Kling's temporal boil with `quality_probe.py` on the insert alone;
   - fix it with a centre-weighted mean on still stretches only. Motion-compensated averaging ghosted the eye.
   - check that blinks run at real speed: Kling's ran at about half.

## HQ decision
**Partly done** (HQ, 2026-12-03, checked against the files on studio v0.22.0).
- **Added in v0.23.0** (patch; safe mid-reel: wording only): `motion-and-ai.md` §3 gets a lead line and three bullets on fitting an AI insert to its neighbours.
- **Not added.** Item 2 (prompt for phone-camera noise): it conflicts with the `film-emulation-prompts` skill, which asks for a clean image because grain comes from V4. Queued in `studio/BACKLOG.md` as a test.
