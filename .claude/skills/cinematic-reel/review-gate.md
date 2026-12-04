# Review gate (skill Phase 7b)

**The editor never grades its own work.** Before any cut goes to the director, a reviewer on a **different model** watches it and lists what's broken. The director only sees a cut that has passed, or has failed with every finding answered.

Why: in the my-reel pilot, every defect the director or a later frame-by-frame check caught had already passed the editor's own number-based QA. That included a Timewarp in the wrong place, smear on C073 since v6, ghosting on C076, and decorative looks that cheapened v8.

## Steps
0. **The brief must be current.** Before the gate, update `brief.md` so it describes the plan the director has approved *so far*: structure, runtime, looks, type, must-haves. Log changes in its changelog section. The first gate run on my-reel judged v8 against the v1 brief and reported "brief drift" instead of real problems.
1. **Shot map:** write `analysis/map_v<N>.json` in **reel time** from this version's cut (skill Phase 3), one object per shot. For an offline preview, the EDL it was rendered from is the map, and the pregate takes `--profile ig-quiet`:
   ```json
   [{"name": "01_C010", "start": 0.00, "end": 2.32, "clip": "projects/<reel>/raw/b-roll/A001_10211852_C010.mov", "src_in": 0.00, "rate": 1.0},
    {"name": "05_C051", "start": 8.40, "end": 10.24, "clip": "projects/<reel>/raw/b-roll/A001_10212101_C051.mov", "src_in": 4.00, "rate": 0.553},
    {"name": "13_end_card", "start": 27.48, "end": 29.84}]
   ```
   - `clip` is the **camera file**, relative to the studio root, even for a slow-mo shot swapped for an After Effects render (then `rate` = the speed). `src_in` is camera seconds at the shot's first frame; `rate` is camera seconds per reel second (× interpreted / native fps for a conformed clip). Names are unique. Cards, graphics and AI shots need only name, start and end. Details in `scripts/camera_fidelity.py`.
   - **A shot with a depth blur added in post** (a lens blur from a depth map or a mask, on real or AI footage; not depth the camera recorded, and not a `cine_bake.py` bake) also names it: `"depth_blur": {"blurred": "<the blurred clip in the cut>", "source": "<the same clip before the blur, same size>"}`, with optional `in` (seconds into the blurred clip at the shot's first frame) and `rate`. When `clip` already is the blurred clip, `"depth_blur": "<its unblurred source>"` is enough. The pregate then runs `scripts/depth_consistency.py` on the shot. **A gate PASS doesn't cover a post depth blur the map doesn't name**: the probe never ran on it (CR-20261130).
2. **Pregate (scripts, minutes, no tokens),** from the studio root:
   ```
   ./.venv/bin/python scripts/pregate.py projects/<reel>/renders/exports/<reel>_v<N>.mp4 \
       --map projects/<reel>/analysis/map_v<N>.json -o projects/<reel>/analysis/pregate_v<N> \
       --fps <seq fps> --expect <runtime s> --designed <T0-T1:type …> [--window x,y,w,h] \
       [--reviewed projects/<reel>/renders/exports/<reel>_v<last PASS>.mp4 --reviewed-map projects/<reel>/analysis/map_v<last PASS>.json] \
       [--allow <shots>] [--look] [--exclude-band 0.72,0.82] \
       [--text projects/<reel>/analysis/text_items_v<N>.json] [--subs <subtitles>] [--transcript <words>] [--names <file>]
   ```
   - `--profile`: `ig-quiet` for a no-music file that still has sound; `ig-silent` (v0.23) for an `_IG` file with the guide muted. The pregate doesn't read the brief, so the editor passes it.
   - `--designed`: **typed** spans in seconds where some scan flags are intended, e.g. `0-0.5:fade 0-1.56:step-print 27.3-29.84:end-card`. A `flicker-run` span (v0.15) is refused when there are two, or when it starts inside the hook (effects-playbook §0, §D); that the run sits on day footage is the reviewer's check.
     - Each type expects only its own flags: a step-print expects holds, not blur; an end card expects black and a freeze; a `slowmo` span (v0.23) expects held frames, not blur, black or a brightness jump.
     - Inside any designed span the quality probe drops its cadence and flicker flags. For a `slowmo` span the full-rate strip is the only check for stutter, and a dead stall inside it passes the scan: the reviewer looks.
     - An untyped span allows black only.
     - A designed span is still checked and still reviewed. Calling something designed doesn't make it good (v0.10.2, Diwali v3b).
   - `--window`: the picture's window in the export (4:3 or 4:5 windowed reels), for the motion audit and the strips.
   - `--exclude-band`: leave the subtitle band out of the colour stats (white captions can trip the burn check).
   - `--allow` / `--look`: the shots and the look the brief names as deliberate departures from the camera.
   - `--text` / `--subs` (v0.24.1): the reel's on-screen text, the same files `caption_lint.py` read before the overlay render, with `--transcript`, `--names` and `--poem-lines` as there. A text FAIL stops the pregate; `--allow-text <id>` is for a FAIL that `project.md` says stands, and it then reads WARN. Pass the list whenever the reel shows captions, cards or titles: without it the row reads SKIP, and nothing has read the words on that export.

   It runs `verify_render.py`, `frame_scan.py` (every frame), **`motion_audit.py`** (camera shake per shot; a step-print whose held images jump more than 4 px FAILs; shake over the limits marks the shot REVIEW), `camera_fidelity.py`, **`depth_consistency.py`** (each shot whose map entry has `depth_blur`: a thing that keeps more than 2× the sharpness of the ground it stands on FAILs, and one touching the frame's top or side edge is REVIEW; it writes `depth/<shot>.json`, `_map.jpg` and `_crops.jpg`), **`sfx_sync.py`** (every sound effect from the EDL `audio` list or `--sfx-cues`, found in the export's audio: missing or more than 2 frames off FAILs; an effect the sound plan put on the song's own hit is reported FUSED and checked by `fused_check.py` in a row of its own, v0.24), **`caption_lint.py`** (the reel's on-screen text, when `--text` or `--subs` is passed, v0.24.1) and, with `--reviewed` (the last version that **passed** the gate, not just the previous export), `render_diff.py`. Then `watch.py` makes the 2 fps sheets and the **full-rate strips** (`strips/`: the hook, every designed span, every REVIEW shot, every shot with a post depth blur). A check that crashes counts as a FAIL. **Fix every FAIL first:** in the first five reels 47 of 59 gate runs failed, mostly on things a script can see. It writes `shots.json` and states the review scope in `PREGATE.md`: full, focused on the changed shots, sound only, or no change (nothing to review).
3. **Call the reviewer:** the Agent tool with `subagent_type: "reel-reviewer"` and a **`model` other than the editor's own**: Fable for an Opus editor; Opus for a Fable or Sonnet editor. If that model is out of credits or unavailable, take the remaining model that still isn't the editor's (Sonnet for an Opus or Fable editor, Fable for a Sonnet editor). Never the editor's own model; if none is available, stop and tell the director.
   - **Full review** for a new cut (the first review, or when pregate says the structure changed). The prompt gives the export path, the pregate folder (`scan.json`, `motion.json`, `watch/index.md`, **`strips/index.md`**, `fidelity/FIDELITY.md` and `fidelity/fidelity_sheet.jpg`, `depth/*_map.jpg` + `depth/*_crops.jpg` for shots with a post depth blur, `sfx/SFX_SYNC.md` + `sfx/sound_sheet.png` when the reel has sound effects, and `text/caption_lint.md` when the pregate read the reel's text), `brief.md`, the brief's playbook (`playbooks/<name>.md`) and `studio/director-profile.md`.
   - **Focused review** for a fix version with the same cut: the same inputs plus `diff.json`, and the instruction to judge **only the changed shots** and confirm the rest is untouched (frames and audio md5). Goddess v9b–v10b ran this way. For a sound-only change, the reviewer judges the sound at the changed moments.
   - Both get a scratch dir for frames (`analysis/review_v<N>/frames/`), this round's director notes (what was supposed to change), and **the editor's model name**, so the reviewer can refuse to run on the same model.

   **Don't** pass your own QA conclusions or your reasons for choices. The reviewer judges blind. **A REVIEW shot can't be waived by the editor.** Only the reviewer's verdict on its strip clears it, and a "defect" verdict is answered like any major (step 5).
   A focused review still reads the strips of any changed shot, the hook and any designed span.
   If `reel-reviewer` isn't listed as an agent type (an older session), use `general-purpose` with the same `model` rule and tell it to read and follow `.claude/agents/reel-reviewer.md`.
4. **Save the report** as `analysis/review_v<N>.md`, unedited.
5. **Answer every blocker and major** in `project.md` under `## Round N — Review gate`:
   - **fixed:** what changed;
   - **intended:** why, and the director will be asked about it at Checkpoint 2;
   - **disagree:** with evidence, e.g. a frame showing the reviewer misread it.
6. **After fixes, re-run steps 2–4 on the new export.** At most 2 loops; then one **focused check of the last fixes** (changed shots only), so no fix reaches the director unseen. In four reels the cap was hit and the last fixes went unreviewed. If blockers are still open after that, stop and tell the director.
7. **At Checkpoint 2,** include a 3-line review summary: the verdict, what was fixed, and what's left as intended or disputed.
   - When the director wants to see what the grade and the finishing changed, send a wipe of the camera files against the export with it (`scripts/wipe_compare.py`, v0.20). It is a review aid: it never goes in a reel and is never posted.

## Calibration (my-reel v8, 2026-10-17)
Blind Fable review vs the pilot's own frame-by-frame QA:
- **Caught 5 of the pilot's 8 failing shots fully and 2 partly.** It missed C029's ray haze and C073's 0.2 s jerks.
- **Found 12 real issues the pilot's QA missed:** dissolves where the brief says hard cuts, the title not in the profile's type style, a repeated subject, a phone in frame, a music hit with no cut, a static hook.
- **Changes made after this run:** `frame_scan.py` catches both C073 jerks and C076's smear to within a few frames; the haze check went into the reviewer's checklist; step 0 keeps the brief current.

A full review costs about 15 min and 200k tokens on Fable. In the first five reels the gate ran 59 times (47 FAIL); goddess alone ran 23, which used up the week's Fable allowance. Hence the pregate, focused reviews and the model fallback (v0.8).

## Learning
- A finding that comes back in two reels is a studio rule: file a CR.
- A reviewer miss that the director catches is a gap in `.claude/agents/reel-reviewer.md`'s checklist: file a CR so HQ adds it.
- A director catch after a gate PASS is also a **benchmark case**. Put the export, the time span, the place in the frame and the director's words in the CR. HQ keeps the cases and re-tests the reviewer on them when its checklist or model changes (`studio/review-bench/`, queued in `studio/BACKLOG.md`, CR-20261130).
