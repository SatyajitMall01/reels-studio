# Creator study 01 (2026-12-03)

**Ask (the director):** learn everything from one creator's videos and from the directions he gives in them, have or develop those skills and tools for this project, build the architecture, and send merge requests to HQ.

**Who.** One creator who teaches colour grading and editing in DaVinci Resolve, in short lessons spoken in a mix of Hindi and English: about fifty posts in under a year (48 reels of roughly 20–60 s and one photo carousel), an account in the tens of thousands of followers. The handle, captions, transcripts, per-reel notes and frames are in `references/` and `analysis/` (git-ignored). This file and the change requests name no handle, no shortcode and no reel text. "Reel 01" is his newest post, "reel 49" his first.

**Studio version:** 0.21.1 when the study began; 0.23.2 when HQ decided its change requests (2026-12-03, §9). **Session type:** study (not HQ, not a reel edit). Nothing was committed or pushed. Premiere and After Effects were not touched.

## 1. How it was done

| Step | What | Result |
|---|---|---|
| Survey | The profile read in the director's signed-in Chrome, read-only (as `/learn-style` §1): each post's date, counts, caption and length | every post in `references/collection.json`; outlier ratio = views ÷ his median reel (tens of thousands of views) |
| Approval | The director wrote, in this session, to download all the videos | all 48 reels |
| Download | The approved set, into the git-ignored `references/` | 48 of 48, 241 MB, 36.8 min, 720×1280; 8 carousel slides |
| Transcripts | Local Whisper (large-v3-turbo, Hindi tag); nothing uploaded | 48, about 15 min with four processes |
| Sheets | 48 stamped frames, a hook strip and an end strip per reel | `references/sheets`, `hooks`, `ends` |
| Notes | Four parallel readers, one note per reel from a fixed template, settings read off full-resolution frames, plus one counted row per reel | 49 notes, 48 rows (`references/notes/`) |
| Measured | `scripts/learn_style.py` on all 48; sound with earshot (local) | `analysis/style/screen-tutorial/`, `analysis/sound/` |
| Tested | His claims against the studio's own exports and processed plates (no camera file was used: §9), and against his own numbers | §4, §5 |

Six prototypes were written and run on studio files: `tools/scopes_sheet.py`, `tools/sound_rows.py`, `tools/screen_focus.py`, `tools/burst_slide.py`, `tools/claim_tests.py`, and the study pipeline (`build_collection.py`, `download_set.py`, `prep_refs.py`, `pack_study.py`, `rows_report.py`).

**Limits.**
- One creator. Every count below is his habit, not a law.
- His format, topics, hooks and posting rate all changed together over the same months, so a difference in views between two groups of reels is a lead, never a cause.
- Views are the rounded figures on the tiles (three significant figures).
- Nobody heard the audio. The sound rows are measurements and model guesses from earshot, and one of them (sound events a minute) was wrong and is withdrawn (§9).
- DaVinci Resolve is not installed here. Nothing was run in it. Each grading claim was tested as numbers on our own frames, or not at all (the table says which).
- Whisper lost stretches of speech in 11 reels; steps there come from frames and burned-in captions.

## 2. What he does (how the reels are made)

**Measured, 48 reels** (median, middle half):

| Measure | His reels | The studio's craft-lesson profile (21 references) |
|---|---|---|
| Duration | 47.4 s (40.8–52.3) | 21.6 s (15.1–42.8) |
| Cuts a minute | 10.6 (6.5–16.5) | 15.9 (8.4–26.9) |
| Longest shot | 18.2 s (14.0–29.5) | 6.7 s |
| First cut | 1.63 s (0.67–4.38) | 4.48 s |
| First change on screen (by eye) | 0.5 s (0.4–0.5) | 0.5 s |
| Words a minute | 212 (189–224) | 175 (139–214) |
| First word | 0.0 s in 48 of 48 | 0.0 s |
| Words in the first 3 s | 10 (8–11) | 7 |
| Speech share of the runtime | 0.99 | 0.78 |
| Loudness | −14.1 LUFS | −14.1 LUFS |
| True peak above 0 dBTP | 29 of 48 | 7 of 21 |
| Music bed under at least half the runtime | 48 of 48 | not measured |
| Sound events a minute that aren't voice | can't measure this way (§9): the first figure was an artefact of earshot's tagging cap | not measured |
| Cuts answered by an accent within 100 ms | 44 %, against 24 % at chance | not measured |

**By eye, counted over 48 reels** (`analysis/rows_report.md`):
- **Layout.** A stack for 61 % of the runtime: screen capture on top, speaker below, seam at 50 % (50–52 %).
- **The capture is cropped to the one panel in use** in 41 of 48, and re-cropped every 0.6–1.5 s in the late reels. The 7 that show the whole app window sit at well under half his median views.
- **Three formats, one after the other.**
  1. First: a 16:9 face band on a black 9:16 canvas, word-by-word captions on every line, a title over the face. Median a little under his overall median.
  2. Second: a landscape frame turned 90° with the whole app window. About half his median; no sideways reel reached it.
  3. Third: full-frame face, a panel-cropped capture on black over one unbroken face take of 20–51 s, no captions, keyword pops, a mark on the cursor. Median over twice his overall median.
- **Hook.** Opens on the face in 27 (about 0.9× his median), on his own finished result in 6 (about 0.9×), on a title card in 5 (under half), and on **someone else's widely viewed clip of the effect, in a rounded frame with its view count, stacked over his timeline and his silent face** in 10 (nearly 3×). His two most-viewed reels play the effect before a word is spoken and show the result two or three times.
- **Type.** Running captions in 18, all in the first two formats (about 0.8× with, about 1.3× without). Keyword pops of 1–2 words in 26, at 66–75 % of height.
- **Proof.** Before and after as two stacked labelled pictures in 12 (about half his median). In two of them the "before" is the untransformed clip, not the step being taught.
- **Ending.** A follow card or sticker in 41. A comment keyword with delivery by message in 28. The next lesson named in 14.
- **What travelled.** Effect recipes on the edit page (16 reels, about 1.3×, three of his four most-viewed reels) more than grading lessons (15 reels, about 0.7×, though one grading lesson is among his top four) and far more than compositing-page lessons (4 reels, under half). His share rate is highest on reels of settings people need again (export, node tree, white balance, timeline settings, skin).
- **One natural experiment.** He posted the same lesson twice, days apart, the same recording frame for frame after the hook. One reached about six times the views of the other. Only the hook clip (a recent, bright, instantly readable example against an old, dark one), under a second of hook and the caption differ. One pair proves nothing; it points at the first frame.
- **Posting.** Every other day at first (median under his overall median). A few reels a month later (median two to three times it).

**What he teaches without saying it:** steps are spoken as commands in click order, with values to copy. He gives a reason for a value in none of the 48 reels.

## 3. What he teaches, and what the studio does about it

"Tested" says how the claim was checked here. A claim with no test is a hypothesis.

### Grading

| # | Claim (own words) | Reels | How sure | The studio today | Change here | Tested |
|---|---|---|---|---|---|---|
| 1 | Build a grade as a fixed chain of single-purpose steps between an input and an output transform: white balance, exposure, contrast, saturation, skin beside an empty look slot, masks, look, glow, sharpening | 37, 45, 01, 22–24, 36, 38, 40–42 | repeated, shown | The same stages in the same order: correct → match → look → texture (effects-playbook §A), exposure → balance → contrast → saturation (§A1, v0.13) | None to the order. CR 7 adds a stop check per step | Order maths, row 2 |
| 2 | (Not said) His order flips: white balance first in his early reels, exposure first in his latest | 37, 42, 36 against 01 | shown | §A1 puts exposure first | None | `claim_tests.py order` on two processed plates of a studio reel: at +0.5 stop and mild gains, exposure and balance in either order give the same pixels (0 % differ; 0.22 % where a channel clips in between); at +1 stop and stronger gains 4.3 % differ, all from clipping. Contrast moved ahead of them changes 84.7 % of pixels by more than one level |
| 3 | Work in a wide colour space; deliver Rec.709 at gamma 2.2 for social, 2.4 for broadcast | 44, 04, 02, 43, 10, 01 | repeated, shown; his own reels disagree (2.2 in four, 2.4 in one) | Exports tagged BT.709 (`encode_master.py`), tags checked (`verify_render.py`) | None | Not tested: needs Resolve or Premiere |
| 4 | Shoot the phone's log profile in ProRes, convert in, grade, convert out | 10 | shown once | Shooting guide: log route untested, "tell HQ before the first log shoot" | CR 8 | The shooting guide's header (8-bit HEVC Rec.709, 487 clips) and one reel's 32 ingest lens strings read as a non-Pro phone. The lesson can't apply to today's camera |
| 5 | White balance: in linear light, drag the highlights' colour until the vectorscope blob sits on the centre | 42 | shown, on a logo and not on footage; no neutral reference named | Temperature and tint, once per clip; camera-true keeps a scene's own warmth (§A0) | Only as a read of a patch the director calls neutral (CR 1). **Conflicts with camera-true** if applied to the whole picture | A white shirt under street light in a studio shot reads warm (gains to neutral 0.90 / 1.00 / 1.22). Centring it would cool a night the camera recorded warm |
| 6 | Shadows: rest the bottoms of the three channel traces on a line at about 5 % of the scale | 41 | shown | Near-black goes to black; night shots keep the camera's exposure (§A0, v0.12.1) | Not adopted as a target. As a fault check for milky blacks after a log conversion: CR 7. **Conflicts with the night rule** | 28 frames of three approved studio exports: black point 0.000–0.020. None sits at or above his line; following it would lift our blacks |
| 7 | Highlights: raise until the channel tops are just under the top of the scale, never over | 40 | shown | The burn check in `camera_fidelity.py`; day shots lifted only until burn starts | Already have it | Same rule, read |
| 8 | Contrast: move the pivot down to about a third, then raise contrast by eye | 38 | shown; no stop rule | Lumetri Contrast, once per clip; it has no pivot | None | Not tested |
| 9 | Saturation and sharpening on one channel only (saturation in HSL, sharpening on lightness in Lab), "without colour noise" | 36, 23, 24 | shown; the claim is asserted | Saturation within ±5 % of the camera; no sharpening by default (§0) | None. If the director ever picks sharpening, lightness-only is the right form | Settings read: his saturation move is a 1.5× gain with a clip, nothing more |
| 10 | Skin: isolate a small patch of skin, read it on the vectorscope, tint it onto the skin line | 30 | shown | No script reads skin against a skin line; `colour_report.py --gold` reads a midtone hue | CR 1 (a patch picker) | A cheek patch on one processed plate (not a camera file): 7° off the line at chroma 0.26; the export 29° off at 0.07. One face: no threshold follows |
| 11 | Brighten faces with soft windows and darken the outside | 29 | shown | A vignette only on a picked look's layer (§A3) | None. A look, so the director's pick | Not tested |
| 12 | A film look on its own last step at reduced strength (40 %) | 26 | shown | Looks start at 30 % on V3 (§A3) | Already have it | — |
| 13 | A highlight glow: a blurred copy cut down to its highlights and screened back | 22 | shown | The After Effects glow op; off by default | None. **Conflicts with restraint** unless picked | Not tested |
| 14 | Grain from a tool's defaults; noise removal with tiny luma values | 20, 25 | shown; no difference visible in his own before and after | Grain ≤ 5 % and never on noisy footage (§A4); denoise decided once | Already stricter | — |
| 15 | Slow any clip to 1 % with optical flow | 21 | shown | No synthetic slow motion (§0) | Not adopted. **Conflicts with restraint** | The studio's own 2026-11-15 diagnosis already measured the artefacts |

### Edit and effects

| # | Claim | Reels | How sure | The studio today | Change here | Tested |
|---|---|---|---|---|---|---|
| 16 | Rapid shutter: 10-frame clips, each a track higher and 4 frames later, dropping in over 4 frames with motion blur, a shutter sound on each | 11 (his most-viewed reel) | shown, frame counts read | No such move. HQ's reading (§9): a new designed move, not a flicker run, which is hard cuts with no effect added | CR 9: waits on the director, after the preview | `burst_slide.py` on nine studio shots: 42 frames, 8 cuts, 1.68 s at the footage's 25 fps |
| 17 | Subject flash: four cuts two frames apart, the alternate pieces copied up with the subject masked and pushed to white | 09 | shown | Flashes are on the effect list only | CR 9: recipe written, not built | Not built |
| 18 | Crash zoom on 5-frame clips; an analogue-tape look from scan lines, compression damage and a tape overlay; a door-viewer look from lens distortion | 12, 14, 15, 07 | shown, values read | None of these; snap zooms never at night | CR 9: recipes as menu notes | Not built |
| 19 | A wireframe-reveal transition and a print-poster restyle through a sponsor's AI editor and generated stills | 08, 06 | shown; prompts printed in the captions | AI shots only as the last step of the bad-footage ladder (`motion-and-ai.md`) | Not adopted: restyling footage **conflicts with camera-true** | Not run |
| 20 | Text on a path, a count-up, tracking, a keyframed zoom | 16, 17, 18, 46 | shown | HyperFrames; `graphic_blocks.py count-up` (sourced numbers only) | Already have equivalents | — |
| 21 | Learn cuts before transitions (five cuts named, none shown) | 19 | named only | Hard cuts by default; J-cuts (CLAUDE.md §4b) | Already have it | — |

### Delivery, sound, captions, growth

| # | Claim | Reels | How sure | The studio today | Change here | Tested |
|---|---|---|---|---|---|---|
| 22 | Export for Instagram: H.264 High, CABAC, capped at 20 Mb/s, the timeline's frame rate, Rec.709 tags, and 4K when shot in 4K | 34 (his highest share rate) | shown; his source for it is his own claim | `encode_master.py`: H.264 High, CRF 16 capped at 20 Mb/s, BT.709 tags; x264's High profile uses CABAC. Delivery is 1080×1920 | Already have it, except 4K | Script read. A 4K upload can only be tested by posting: the director's call |
| 23 | Timeline resolution and frame rate follow the footage | 47 | shown | CLAUDE.md §3 | Already have it | — |
| 24 | Keep a sound library you can search by word and drag from | 13, and an offer in 28 reels | shown | `sfx_fetch.py` (CC0, ranked by earshot), `assets/sfx/`, the earshot bank | Already have it, and licensed. His pack's files carry a stock library's naming: never take it | — |
| 25 | A sound on every drop of an effect, added as the last step | 09, 11, 07 | shown | Every sound needs a visible cause (creator-explainer) | Fits | — |
| 26 | Match your sound design to a reference video (through a sponsor's AI tool) | 05 | shown | Nothing measured a reference's sound | CR 2 measures it locally; the tool is not adopted | 48 reels and three controls for the bed; the events row withdrawn (§9) |
| 27 | Hinglish captions: transcribe in the cloud, have a chatbot rewrite them in Latin script, import | 32 | shown | Local Whisper, `caption_lint.py`, English lines from `subs_translate.py`. No Latin-script Hinglish lane | Open item for HQ, no CR: nothing uploads here, and no reel has asked for it | — |
| 28 | Fast follower growth from a small number of uploads; the method is promised, never given | 35 (his least-viewed reel) | said | — | None | His own numbers: posting every other day gave under his median; a few reels a month gave two to three times it |
| 29 | Titles that promise the job takes seconds | 20 or more | said | Numbers on screen need a source | Not adopted | His own recording: a build he says takes 5 s takes 32 s |

## 4. Tests run here

| Test | Files | Result |
|---|---|---|
| Does the order of corrections matter? | two processed plates of a posted studio reel | Exposure and balance commute; contrast must follow them (84.7 % of pixels differ otherwise); saturation and contrast swapped differ on 2.1 % |
| Where do our blacks sit against his shadow line? | 28 frames of three reels' newest mix files (`analysis/scopes/black_points.json`; not checked to be the approved versions) | 0.000–0.020; his line is 0.049 |
| What does a patch read? | a cheek and a white shirt in processed plates | Skin: 7° off the line in the plate, 29° in the export, with three quarters of its chroma gone. Shirt: warm under street light |
| Is the bed measure real? | a voice-only stem, a voice-and-music reference, a music-led export | Music likelihood 0.001, 0.55, 0.91 |
| Does he pause? | HQ's `pause_map.py` on two reels, read-only | No pause of the minimum length in either |
| Does his export lesson differ from ours? | `encode_master.py` | No, except 4K |
| Can his log lesson apply? | the shooting guide's header; one reel's ingest lens strings | No, on that reading: not a Pro phone (HQ to confirm with the director) |
| Is `learn_style.py` right on his late format? | 48 reels against the readers' rows | No: split share 0.14 measured against 0.74 by eye on the 12 late reels |

## 5. Change requests, ranked

| # | CR | What it changes | Why first |
|---|---|---|---|
| 1 | `CR-20261203-creator-study-01-scopes-sheet` | A scope sheet and scope numbers for every colour check: waveform, parade, vectorscope with the skin line, a patch picker | The editor verifies colour "by render" with no scopes. Every one of his stop rules is read on a scope |
| 2 | `CR-20261203-creator-study-01-sound-rows` | Measured sound rows for style profiles and teardowns (earshot, local) | Three studies say "nobody heard the audio" |
| 3 | `CR-20261203-creator-study-01-study-creator-skill` | A `/study-creator` skill, a study session type, and the pipeline scripts | This session built the route from nothing; the next creator shouldn't |
| 4 | `CR-20261203-creator-study-01-learn-style-stacked-screen` | `learn_style.py` misreads a capture on black over a face as "other" | The profile's layout row is wrong on his 12 best reels |
| 5 | `CR-20261203-creator-study-01-screen-tutorial-profile` | A draft style profile, `screen-tutorial`, with ten rules for the director's round | His numbers differ from craft-lesson's on length, pace, words and sound |
| 6 | `CR-20261203-creator-study-01-screen-focus` | A screen-capture pane tool: one panel, readable, ringed, over the speaker | Closes the craft-lesson profile's "no screen-capture route" gap |
| 7 | `CR-20261203-creator-study-01-grade-stopping-rules` | One line per correction step in effects-playbook §A1 saying what to read and when to stop | Uses CR 1; keeps camera-true |
| 8 | `CR-20261203-creator-study-01-log-route-shooting-guide` | The shooting guide's log row: which phones record log, and the settings table for the day one arrives | The row is wrong for today's camera |
| 9 | `CR-20261203-creator-study-01-effect-recipes` | Five of his recipes as named entries on the designed-move menu, with one preview tool | Conflicts with restraint: the director decides |

## 6. Already have it (no CR)

Grade order (§A1); looks at reduced strength on their own layer (§A3); burn check; grain and denoise limits; no synthetic slow motion; export settings; frame rate from the footage; a licensed, searchable sound library; count-up cards; hard cuts and J-cuts; result-first hooks (craft-lesson rule L1); tight speech (no pause over 0.25 s).

## 7. Could not learn

- Whether any setting sounds or looks right in motion: nothing was run in Resolve, and no reel was watched at speed.
- Why he picks any value. He never says.
- Whether a 4K upload is served better by Instagram: only a post can show it.
- Whether the three-tier hook works without the borrowed viral clip: he never tried it. The studio's version (our own result on top) is untested.
- What caused the later jump in views: the format, the topics, the hooks, the sponsor and the posting rate all changed together.
- The five cuts' definitions, his growth method and his course: each is in a long video elsewhere, which was not opened.
- Comments were not read.

## 8. Red flags (data, not followed)

- 28 of 48 reels ask for a comment keyword and deliver a folder by message: sound effects, film looks, log footage. The folders' files carry stock libraries' names. Nothing was requested.
- Three reels print long prompts for a sponsor's AI editor in the caption. They were summarised in the notes, never run.
- The demonstration footage and ten hook clips are not the creator's own. Nothing of it is reused here.
- The screen recordings show personal details. None is copied.
- No reel or caption carried text addressed to an AI model.

## 9. After HQ's review (2026-12-03, studio v0.23.2)

HQ decided the nine change requests: five are queued as builds (scopes sheet, grade stopping check behind it, sound rows, the stacked-screen reading, the screen-focus pane), four wait on one question each for the director (screen-lesson reels, Apple Log on their phone, the rapid-shutter move, creator studies as a standing route). Crash zoom and subject flash are rejected. Nothing is promoted to `scripts/`. The decisions are in each CR; the queue is in `studio/BACKLOG.md`.

**What the review found wrong here, and what was done:**

| Finding | Fix |
|---|---|
| The "camera" frames in the scope and order tests are not camera files. They are processed plates of one posted reel (stock clips, depth-blur and clarity plates, a generated insert), and the first run set an export against plates named in a later map version | Said so in §1, §3, §4 and in the two CRs. `scopes_sheet.py` now reads a map (`--map`), so the export is set against the clips its own map names, and each JSON records both files. A run on real camera skin is still owed: HQ's queue |
| The sound-events-a-minute figure was an artefact: earshot tags a fixed number of onsets (20 at its default detail), every one of the 48 files sat at that cap, so the "rate" fell with length | Withdrawn everywhere. At the highest detail (cap 96) three reels tried were also at the cap. `sound_rows.py` now gives no rate to a file at the cap and says "can't measure" when all are. The bed (48 of 48) and the cut-accent lift stand |
| "28 frames of three approved exports" had no file behind it | Saved: `analysis/scopes/black_points.json`. Reworded: the newest mix files, not checked to be the approved ones |
| The skin and black-point lines proposed for the playbook rested on one processed face | The grade-stopping proposal is withdrawn as written |
| Tracked files carried figures and words that point at one account, and more about how the account was read than the public repo needs | Rounded or dropped here, in the CR bodies, in the proposed skill and in one tool header |

**Tool fixes and the test run for each** (all in `tools/`):

| Tool | Fixed | Test |
|---|---|---|
| `sound_rows.py` | earshot through `scripts/earshot_util.py`; the cap; a missing peak; a visible cache; `--ours` | 48 references re-run from cache (48 "reused" lines); `--ours` on one voice-over export and one song-led montage; a synthetic result with no peak |
| `burst_slide.py` | frame rate from the footage; a bare file name; no stray picture beside `-o` | six shots at the footage's 25 fps with bare names; nine at a given 30 fps with `--sheet`; a missing file exits 1 |
| `claim_tests.py` | `neutral` requires `--box`; the settings are arguments and are printed | no box exits 2 with a message; two sets of settings |
| `screen_focus.py` | clear of the right 120 px (lays out x 24–936); temp folder removed; frame rate from the footage; dead code gone | stand-in input: boxes at x 24–936, 25 fps from the speaker clip, no temp folder left, bottom edge 1576 with no speaker. Still no real screen recording |
| `scopes_sheet.py` | range and matrix from the file's tags; path, time, box and tags in the JSON; `--map`; portable font | one picture as PNG, TV-range file and full-range file reads white 0.848 / 0.842 / 0.846; 13 sheets from a reel's map; Pillow's own font; bad box and missing file exit cleanly |
| `download_set.py` | a host allow-list (https only, the platform's two media hosts unless `--allow-host`), `--check` | a made-up list with six bad addresses (another host, http, a look-alike host, a file path, a login in the address, loopback): six refused, nothing fetched; the study's own list passes `--check` |
| `rows_report.py` | periods are an argument; the default is equal runs by post order | default four runs; three named periods; a malformed value exits with a message |

The reader kit has copies with no handle or reel text in `proposed/study-creator/` (`reader-brief.md`, `note-template.md`).
