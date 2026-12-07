# LTX for short films: repos and guides (HQ, 2026-12-05)

**The director asked** for repos that show how to use LTX well, and how to make a short film with a story and consistent people, not only single clips.

**Short answer.** No single repo teaches "cinema with LTX". The method is spread over Lightricks' own docs, a few tools that plan and build a film shot by shot, and the adapters that hold a face or a place steady. The most useful find is at home: the MLX port already on this Mac (`.vendor/ltx-2-mlx`, v0.18.0, the latest release) has the story and consistency controls built in, and the studio's scripts call only two of its commands. Its own notes also explain the face drift the newest reel's review reported.

No rule or tool changed with this file. On 2026-12-05 nothing was installed and no model was downloaded. On 2026-12-06, with the director's OK, HQ downloaded one adapter (0.65 GB) and ran the identity test in §6. The director then said "Yes, add it", and studio v0.25.0 made the recipe a brief option (`scripts/ltx_identity.py`, `motion-and-ai.md` §3).

## How it was checked
- GitHub search (`gh search repos`, 26 queries), sorted by stars. Stars and push dates are as of 2026-12-05.
- For each repo in §2 HQ read the README, and the named guide where one is listed. A repo marked *description only* was not read past its one-line description.
- Lightricks' docs were read as text: the prompting guide, the IC-LoRA adapter page and the 2.3-against-2.5 compatibility page.
- The local port's `README.md`, `docs/PIPELINES.md`, `docs/PIPELINE_MATURITY.md` and its notes file were read on disk.
- **Limits.** Reading a README isn't a test. Every "works" below is the repo's own claim unless it says HQ ran it. Only the two tests in `ltx-2.3-local-test-2026-11-23.md` and the identity test in §6 were run here.

## 1. What this Mac already has and hasn't used
The studio's scripts on disk call `generate --distilled` with one first frame (HQ's tests at 25 fps; the newest reel's first batch at 30 fps and its 19 final scenes at 24) and `extend --distilled`. The same install also has:

| Control | Command | What it gives a story | State in the port |
|---|---|---|---|
| Several anchor images in one shot | `generate … --image PATH FRAME STRENGTH`, repeatable; `FRAME` may be `last` | A shot that starts on one photo and lands on another: first, middle and last frames | Stable |
| Interpolate between two images | `generate --two-stage` with both images bound as `guide`, plus `--refine-audio` | A move from one composed frame to the next | Stable (slow: dev model with CFG) |
| Actions in order inside one take | `--segment "text" [LEN]`, repeatable (Prompt Relay) | "He looks up, then smiles, then turns" happens in that order, each in its slice of the clip | Validated on 2.3 and 2.5 packs |
| A control clip | `ic-lora --lora … --video-conditioning clip.mp4` | Depth, edges or pose from a reference clip steer the shot | Stable |
| Redo part of a clip | `retake --start --end` | Fix one bad second without losing the rest | Beta: the join isn't always clean |
| A negative prompt on the fast model | `generate --distilled --nag --negative-prompt …` | "No extra people, no text" on the distilled path, which otherwise ignores negatives | Experimental |
| A better prompt | `enhance --prompt … --mode t2v` | The model's own rewrite of a short prompt | — |
| Training | `train`, `preprocess`, `slice` | A character or style LoRA | Not checked: memory need on 24 GB unknown |

**Three things in the port's own notes change how the studio should prompt:**
1. **A first frame alone doesn't hold a face.** The notes say the `generate` modes use the anchor image as a start and then drift toward the prompt, over about 4 s, even with an anchor at both ends. That matches what the newest reel's review reported (faces drifting, a hidden face invented).
2. **The port's recipe for holding identity in a still scene:** make a control clip from the photo itself (ffmpeg edge detection, the same frame repeated), then run `ic-lora` with Lightricks' Union Control adapter, that control clip and the photo as first frame. The edges pin the picture's structure on every frame, not only the first. Its figure: 1280×704, 97 frames in 15 minutes on an M2 Pro with 32 GB. **Run here on 2026-12-06: it holds the faces (§6).**
3. **LTX-2.3 was trained at 24 fps**, and the port warns that rates far from it drift. HQ's tests ran at 25 and the newest reel's first batch at 30; its 19 final scenes already ran at 24 (corrected the same day, from the reel's `tools/scenes.py`). Generate at 24 and retime with `scripts/conform_clip.py`, as the studio already does for Veo.

## 2. The repos
"Here?" is whether it can run on this Mac as it is (M4 Pro, 24 GB, macOS 15).

### Official (Lightricks)
| Repo | What it is | Why it matters for a film | Here? |
|---|---|---|---|
| [Lightricks/LTX-2](https://github.com/Lightricks/LTX-2) (10.5k stars, Apache-2.0 code; weights under the LTX-2 Community License) | The reference pipelines and the LoRA trainer | The list of pipelines is the map of what LTX can do: distilled, two-stage, keyframe interpolation, IC-LoRA, audio-to-video, retake, HDR. Its README carries the short official prompt recipe | No (NVIDIA). The MLX port mirrors it |
| [Lightricks/ComfyUI-LTXVideo](https://github.com/Lightricks/ComfyUI-LTXVideo) (4.3k) | The official ComfyUI nodes, with example workflows for 2.3 and 2.5 | The example workflows are the reference recipes: two-stage, Union Control (depth, pose, edges), motion tracking, Ingredients (a reference sheet) | Needs ComfyUI: not installed, untested on this Mac |
| [Lightricks/LTX-Desktop](https://github.com/Lightricks/LTX-Desktop) (2.4k, Apache-2.0) | Lightricks' own desktop app: text, image (start and end frame) and audio to video, extend, retake, an assistant | The easiest official route | **No.** Local generation needs macOS 26 and 32 GB or more; this Mac has macOS 15 and 24 GB |
| [Lightricks/LTX-Video](https://github.com/Lightricks/LTX-Video) (11.6k) | The earlier model line | Background only | *Description only* |

### Building a film shot by shot
| Repo | What it is | Why it matters | Here? |
|---|---|---|---|
| [WhatDreamsCost/WhatDreamsCost-ComfyUI](https://github.com/WhatDreamsCost/WhatDreamsCost-ComfyUI) (2.1k, GPL-3.0) | "LTX Director": a timeline editor inside ComfyUI for LTX 2.3. Prompt segments, any number of keyframes, your own audio, IC-LoRA and reference-image tracks, retake | The closest thing to directing a sequence with LTX. Its author reports the Ingredients adapter held identity better than the two community methods they tried | Needs ComfyUI |
| [kijai/ComfyUI-PromptRelay](https://github.com/kijai/ComfyUI-PromptRelay) (498, no licence file) | Timed prompt segments in one generation | The idea behind `--segment` in our port. Read it for the syntax and how to split a take into beats | Already in the port |
| [Blizaine/Maestro](https://github.com/Blizaine/Maestro) (1.1k, non-commercial licence on the software) | A local studio with a Director mode: song or story → shot plan → character references and keyframes → clips → assembly, with a review at each stage | The clearest written pipeline for a short film. Its Director guide says each shot's reviewed still is the start frame, and the plan tracks who owns which prop and the end state each shot must leave for the next | **No** (Windows or Linux, NVIDIA). Read for the method only |
| [mrbizarro/Phosphene](https://github.com/mrbizarro/Phosphene) (554, MIT) | A Mac app on LTX: storyboard (a local model writes the shot list, you edit it, draft small, finish the takes you keep), keyframes, extend, a timeline, character training from 15–50 photos | The only film-level tool found that claims this class of Mac: from 16 GB, character training listed at 24 GB | Claims yes. An install, so it needs the director's OK. Not tested |
| [wassermanproductions/blockout](https://github.com/wassermanproductions/blockout) (240, Apache-2.0) | Previs: stage grey mannequins, set real lenses and camera moves, export a reference clip, a depth pass, stills and a written prompt; ships a depth-control workflow with an LTX profile | Blocking and camera decided before the model runs, the way a set works. Its depth pass is the kind of control clip `ic-lora` takes | App not tested. The pairing with our port is untested |
| [KevinHanson/heremes-ltx-project](https://github.com/KevinHanson/heremes-ltx-project) (0 stars, no licence) | A manifest-driven runner on the same MLX port: render one shot from a seed image, trim to an exact frame count, validate, assemble in manifest order, make a contact sheet | The shape a shared studio runner could take: one manifest row per shot, raw output kept, checks before assembly | Read for the idea only: no licence, so no code is copied |

### Holding a person or a place steady
| Repo or adapter | What it is | Note |
|---|---|---|
| Union Control IC-LoRA ([docs](https://docs.ltx.io/open-source-model/integration-tools/ic-lo-ra-adapters), in `ComfyUI-LTXVideo` and our port) | Depth, edges or pose from a clip steer the shot | The base of the identity recipe in §1. Official, 0.65 GB, not gated |
| Ingredients IC-LoRA (same docs page) | A reference sheet (people, props and places on black) given as a still clip, with a two-part prompt: what the sheet shows, then what happens | Lightricks' own answer to consistent characters across clips. Official, 1.31 GB, access-gated on Hugging Face. Whether our port runs it on the 2.3 pack is untested |
| [liconstudio/ComfyUI-Licon-MSR](https://github.com/liconstudio/ComfyUI-Licon-MSR) (381, MIT) | A node that builds the reference clip for a community multi-subject LoRA: up to four subjects and a background | Community alternative to Ingredients. ComfyUI only |
| [ID-LoRA/ID-LoRA](https://github.com/ID-LoRA/ID-LoRA) (368) | One model that copies a face from an image and a voice from a short recording | **Under the studio's voice and likeness rule:** only with the person's written consent. Its own README lists impersonation as a risk. Not proposed |
| Camera-move LoRAs (Lightricks: dolly in, out, left, right, jib up, down, static) | A fixed camera move per adapter | Published for the first LTX-2 model. Use on 2.3 is unverified |
| [wildminder/awesome-ltx2](https://github.com/wildminder/awesome-ltx2) (606) | The index: every model, quantised pack, encoder, LoRA, node set and workflow collection for LTX-2, 2.3 and 2.5 | Start here to find anything. It also lists face-swap and adult LoRAs: the studio doesn't use those |

A community workflow collection on Hugging Face (`RuneXX/LTX-2.3-2.5-Workflows`, indexed in awesome-ltx2) has the story building blocks as ComfyUI graphs: first-last frame, first-middle-last frame, character sheet from a reference image, and multi-extend for long takes. *Index entry only; not opened.*

## 3. The official guides
- **Prompting** ([docs.ltx.io prompting guide](https://docs.ltx.io/open-source-model/usage-guides/prompting-guide)). In our words:
  - One flowing paragraph in the present tense, 4–8 sentences for a single shot, in this order: the shot, the scene and light, the action, the people, the camera, the sound. The LTX-2 README adds: under 200 words.
  - Every sentence needs a verb that does something. A description of how things look gives the model nothing to animate.
  - Emotion as something the body does, not as a label.
  - Say how the subject looks after a camera move, so the move finishes.
  - One light logic per shot. A few people and actions, not a crowded frame.
  - **A prompt written for another model shouldn't be pasted in unchanged.** HQ's first test gave LTX the prompt written for Kling, and LTX over-acted. That may be part of the cause; it's a guess until retested.
  - **From a first frame, write one continuous take.** Cuts inside a clip are for text-to-video.
  - **Several shots in one generation is an LTX-2.5 feature** (2–4 shots, each cut named in prose, the person described again after each cut). On 2.3 a cut is made in the edit.
  - On-screen text isn't reliable: add titles in post.
- **Consistent characters** ([ltx.io blog](https://ltx.io/blog/how-to-maintain-character-consistency-in-ai-video), from the search summary, not opened): a reference image for each shot, a trained character LoRA, and the same character description repeated word for word in every prompt.
- **Camera and light** ([camera movement](https://ltx.io/blog/camera-movement-prompt-guide), [lighting](https://ltx.io/blog/lighting-prompt-guide)): *links from search; not opened.*
- **2.3 against 2.5** ([compatibility page](https://docs.ltx.io/open-source-model/reference/workflow-asset-compatibility)): never mix a 2.3 adapter with a 2.5 model unless a workflow says so.

## 4. The method these sources agree on
1. **Write the film as shots first.** Each shot has one job, one action, one camera move and an end state the next shot starts from.
2. **Fix the look of each person and place before any video:** a reference sheet, or one approved still per shot. The stills are reviewed and approved; the video model only moves them.
3. **One shot, one generation, short.** Image-to-video from the approved still, one continuous take. Cuts happen in the edit.
4. **Hold identity with structure, not with words:** a control clip (edges, depth or pose), an end-frame anchor, or a reference sheet. A first frame alone drifts.
5. **Order the action with timed segments** when a take has more than one beat.
6. **Draft small, finish few.** Low-resolution drafts of every shot, then full quality only for the takes that are kept.
7. **Repair, don't re-roll:** retake the bad second, extend the good clip, and keep only the new frames of an extend (HQ's test showed LTX re-encodes the source frames).
8. **Finish outside the model:** type, grade, sound and conform.

The studio already works this way from step 8 back to step 3. Steps 2, 4 and 5 are where it has tools it hasn't used.

## 5. What it would take here
| Step | Needs | Cost |
|---|---|---|
| Timed segments, a last-frame anchor, the `--nag` negative, 24 fps, a prompt rewritten to the official structure | Nothing new | LTX time only: about 7 min a 73-frame clip, Premiere closed |
| The identity recipe (edges + Union Control) | One download: `ltx-2.3-22b-ic-lora-union-control-ref0.5.safetensors`, 0.65 GB, from `Lightricks/LTX-2.3-22b-IC-LoRA-Union-Control` on Hugging Face (not gated, LTX-2 Community License) | Downloaded and tested on 2026-12-06 with the director's OK (§6) |
| A reference sheet (Ingredients) | One download: `ltx-2.3-22b-ic-lora-ingredients-0.9.safetensors`, 1.31 GB, access-gated: the director accepts the terms on Hugging Face from their own account | The director's OK; untested in the port on 2.3 |
| A trained character LoRA | Lightricks' trainer wants an 80 GB NVIDIA card (32 GB with its low-memory config). The port's `train` and Phosphene's claim of training at 24 GB are both untested | Later. A cloud trainer would mean uploading people's photos, which needs the director's OK each time |
| LTX-2.5 (multi-shot prompts, auto duration) | A 47 GB (4-bit, "lower quality" by the port's table) or 75 GB (8-bit) pack. A speed study on a 64 GB Mac measured 26–29 GB peak for the 8-bit pack | Doesn't fit 24 GB with confidence. Not proposed |
| ComfyUI and the Director timeline | A new install and its node sets | Not proposed until the MLX route is shown to fall short |

The studio's AI-shot rules don't change with any of this (`motion-and-ai.md` §3): the director approves each shot in the brief, real people only as the brief allows, nothing shown as proof, the AI label at posting.

## 6. The identity test (HQ, 2026-12-06)
**The director's OK:** "Yes, download + test". One file was downloaded, `ltx-2.3-22b-ic-lora-union-control-ref0.5.safetensors` (654,465,352 bytes; its sha256 equals Hugging Face's own), to `.vendor/ltx-models/ic-lora-union-control/`, which is git-ignored. Every run was local. Nothing was uploaded.

**The photo.** Scene s46 of the newest reel: three men seen from above. The reel's first try (first frame only, "top-down camera, slowly rotating") lost a face after 0.6 s. Its retake (first frame only, still camera) is the clip the reel used.

**What ran.** `projects/_hqtest/tools/ltx_identity_20261205.sh`: the 4-bit distilled pack, `ic-lora` in its default two stages, the adapter at 1.0, the photo as first frame, 1280×704, 73 frames at 24 fps, Premiere closed. Each clip took 7 to 8.5 minutes and peaked at 15.7 GB, the same as a plain `generate`.

**How it was measured.** `projects/_hqtest/tools/ltx_identity_check.py`:
- **Face match:** each face's box in frame n against the same box in the photo (for the turning clip, in the turning photo's frame n). 1.0 is unchanged. A laugh or a head turn lowers it too, so the 100 % crops are the judge and the number is the summary.
- **Frame motion:** the mean change between neighbouring frames, in 8-bit levels.
- **Edge hold:** the share of the control clip's edge pixels that have an edge of the output within 3 px.
- **Brightness:** mean luma through the clip.

| Clip | Face match, mean (left / mid / right) | Lowest | Frame motion | Edge hold, mean / end | Brightness |
|---|---|---|---|---|---|
| Reel's first try: first frame only, rotating camera | 0.08 / 0.14 / 0.10 | −0.61 | 8.62 | — | — |
| Reel's retake: first frame only, still camera | 0.44 / 0.51 / 0.46 | −0.19 | 1.07 | 0.67 / 0.45 | 55 → 53, steady |
| Recipe, still control, seed 11 | 0.985 / 0.970 / 0.983 | 0.957 | 0.69 | 0.87 / 0.45 | 55 → 49 → 58 → **36** (falls over the last 0.5 s) |
| Recipe, still control, seed 7 | 0.997 / 0.995 / 0.993 | 0.984 | 0.26 | 0.97 / 0.97 | 55–57, flat |
| Recipe, control turning 6°, seed 7 | 0.944 / 0.946 / 0.936 | 0.885 | 1.28 (the turning photo alone: 1.55) | 0.87 / 0.72 | 49, flat |
| Recipe, still control at half strength, seed 11 | 0.976 / 0.921 / 0.976 | 0.818 | 1.31 | 0.64 / 0.23 | 55 → **32** → 57 → **29** |

**What the test shows**
1. **The recipe holds the faces.** At 100 %, all three men are the same people at the start, the middle and the end of every recipe clip. In the reel's retake, which passed its review, the heads have turned by the middle, and the middle man's face reads as a different face by the end.
2. **A camera move works when it is in the control clip, not in the prompt.** The photo was turned 6° over the clip with ffmpeg, its edges became the control, and the faces held through the move with flat brightness. This is the scene that melted a face when the prompt asked for the rotation.
3. **The price is action.** With the edges pinned at full strength the men smile and laugh in place. Nobody waves, leans or rolls, though the prompt asked for it, and hands and bodies stay where the photo has them. What LTX adds over the plain turning photo is the faces coming alive, and little else.
4. **A still control clip is seed luck.** Seed 11 gave smiles and a fall in brightness over the last half second; seed 7 gave flat brightness and almost no motion (0.26, close to a frozen photo). Two seeds only.
5. **Half strength isn't a way to get the action back.** One wave appears, the brightness pumps from 55 to 32 and back, and the edge hold falls to 0.23 by the end.

**Two corrections to the port's recipe on this Mac**
- **The control clip:** `format=gray,` goes before `edgedetect`. On ffmpeg 9.0.2 the recipe as written runs the edge filter on the colour planes too and gives green lines on green; with the grey step it gives white lines on black.
- **The adapter stays unfused:** `LTX2_LORA_MODE=unfused`. The port's notes say a 4-bit pack re-quantises a fused adapter and loses most of its update. HQ ran only the unfused mode, so the fused mode's result here isn't measured.

**Not tested**
- More than this one photo, or more than two seeds.
- A bigger move: a larger turn, a push-in or a pan. Each needs its own control clip, and a turn past a few degrees needs more zoom to hide the corners.
- An action bigger than a smile. That would take a control clip made from a real moving clip (pose or depth), the adapter's other use.
- The reel's other failures: a face the photo hides, a small source picture, art on a wall.
- `--single-stage`, the denser edge map (built, not run) and the dev transformer, which isn't on this Mac.
- The sound: an `ic-lora` clip carries a generated audio track, and the command has no `--no-audio`. A reel would drop it.
- No reel has used the recipe.

**What it means for the studio (v0.25.0, 2026-12-06).** For a real photo of real people that a reel wants to bring to life, `CR-20261205-shadi-embarrassment-ltx-real-people` proposed "static camera, small actions". This test pointed to a stronger rule for the same case: build the camera move into a control clip from the photo, run the recipe, and expect faces that come alive, not actions. The director said "Yes, add it", and it's now a brief option: `scripts/ltx_identity.py` (`control`, `run`, `check`) and a block in `motion-and-ai.md` §3. The script's `check` gave the same numbers as the table above on all five clips. One small portrait run (384×640, 25 frames) went through the script in 62 s and held its one face at 0.98; full-size portrait isn't run. The CR's other proposals wait on the director (`studio/BACKLOG.md`).

Files (git-ignored): the clips and logs in `projects/_hqtest/renders/ltx/identity/`, the side-by-side in `compare/s46_identity_compare.mp4`, the face crops in `compare/s46_faces_sheet.jpg`.

## Sources
- Repos: linked in §2. The MLX port: [dgrauet/ltx-2-mlx](https://github.com/dgrauet/ltx-2-mlx) (172 stars, MIT), read from `.vendor/ltx-2-mlx/` at v0.18.0.
- Lightricks docs: [prompting guide](https://docs.ltx.io/open-source-model/usage-guides/prompting-guide), [IC-LoRA adapters](https://docs.ltx.io/open-source-model/integration-tools/ic-lo-ra-adapters), [compatibility](https://docs.ltx.io/open-source-model/reference/workflow-asset-compatibility), [ComfyUI tutorial for LTX-2.3](https://docs.comfy.org/tutorials/video/ltx/ltx-2-3).
- Adapter sizes and gating: the Hugging Face model API for the two Lightricks repos, read without a download.
- HQ's own tests: `studio/reviews/ltx-2.3-local-test-2026-11-23.md`.
