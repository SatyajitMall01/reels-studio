# Retro — written by the editor at the end of the reel

| Field | Value |
|---|---|
| Reel | shadi-embarrassment ("The People vs. V.": a wedding-screen roast of the groom, V., in his own cloned voice), pilot |
| Reel type | hybrid: first-person narration (consented voice clone) over full-frame AI scenes made from a friends' photo album, three real phone videos and a score; 16:9 wedding screen, not Instagram. Playbook story-montage with overrides (16:9 2:1 frame, every photo an AI scene, mock-epic then courtroom score). CR-20261204-shadi-embarrassment-photo-story-16x9-ltx |
| Arch version | 0.24.0 throughout |
| Rounds to approval | 2026-12-04 → 12-05. Interview → v1 print cut (review FAIL; director: "a slideshow") → LTX test scene → v2, every photo a full-frame AI scene (FAIL) → v3 (PASS WITH FIXES) → director: "starts from a still frame … transitions jumpy" + a new last line → v4 (PASS WITH FIXES) → director: "can the story be better?" → mood boards + storyboards for two stories → v5, a new story, "The People vs. V." (PASS WITH FIXES → PASS) → **v5 approved** → Premiere Lumetri finish (whole film within 6/255 of v5) → director: the last line doesn't link to the story → v6, the line rewritten in his words to answer the court → **v6 approved (final)**. 5 review-gate runs on a second model (2 FAIL, 3 PASS WITH FIXES, then 1 PASS on re-check) |
| Final runtime | 1:44.9 (v6), 1920×1080, 2:1 picture, 24 fps. 19 LTX scenes (local, 1280×704, 8–17 min each) + 3 real phone videos; 21 narration lines in the groom's cloned voice (VoiceStudio OmniVoice, non-commercial, consent on file); "Investigations" (Kevin MacLeod, CC BY 3.0) and Pachelbel's Canon (CC BY 4.0). Look: Fuji F125 Kodak 2393 at 40 % on V3, per-shot measured Lumetri primary. AI spend: $0 (all local) |

## What worked (keep doing)
- **Boards before a rebuild.** Two stories, each with a mood board and a frame-by-frame storyboard (`tools/boards.py`, one self-contained HTML page with the v4 film's own frames), then a final script. The director approved the next cut (v5) without notes. Four earlier versions had been built straight from a script.
- **A story device that gives every photo a job.** In the courtroom, each photo is an exhibit, so each joke is about what that photo proves. The earlier biopic leaned on film quotes and generic lines that any groom could get.
- **Measuring motion per shot at full rate, on grain-free low-res frames** (192×108, area-averaged). This found everything the director called "still frame, then animated" and "jumpy":
  - photo holds;
  - still heads in the AI scenes;
  - frozen tails where a slot outran its scene;
  - a duplicate-frame filter thinning real frames;
  - LTX's 4-frame step cadence (2× motion every 4th frame);
  - 30 → 24 frame drops on the phone clips.

  It then proved the fixes: still head/tail 0 frames, cadence ≤ 1.18 everywhere.
- **Retiming instead of freezing.** A scene shorter than its slot was slowed with motion-compensated in-betweens (ffmpeg minterpolate at 4×, then picked), which removed every frozen end. Fast moves (a head-drop) smear when slowed, so those play at real speed.
- **Even-motion picking** for scenes with the 4-frame cadence: the 4× stream is sampled at even cumulative motion, not even time.
- **Static camera and small actions for LTX scenes of real people.** Every retake that applied this held identity. The failures:
  - a rotating camera melted a face;
  - a lift or turn invented a hidden face;
  - a push-in on a small GIF redrew faces;
  - a waking-up action brought in a stray arm.
- **A clean finish split** (`build_reel.py --finish`): ungraded ProRes plates on V1 and one ProRes 4444 alpha type layer on V5, so Premiere grades only the picture.
  - The per-shot Lumetri primary was translated from the offline correction through the studio's measured Lumetri model: within 2.4/255 on the strongest shot.
  - The V3 vignette was calibrated in four stills.
  - The whole film came out within 6/255 of the approved cut.
- **A second-model review on full-rate cut strips** (12 frames a cut) rather than 2 fps sheets. Its v5 catches (an AI arm in the cat scene, a smear, the wrong face in the callback) were all real.
- **Transcript-checking every voice line with the large model, padded.** Short lines that garbled on every seed were rewritten longer, and every line then matched its script.
- **A late line change as a clone of the approved sequence.** v6 changed only the last line. Its Premiere sequence was cloned from v5's; only the close, end card and credits plates, the type layer and the mix were swapped in, so the approved grade stayed untouched and v5 stayed as the rollback. A punchline lands best on the director's own words: the "My Lord" I added was dropped by the voice, and he hadn't said it anyway.

## Friction (from the friction log, ranked by time lost)
| # | Phase | What happened | Workaround | Time lost |
|---|---|---|---|---|
| 1 | Story (v1–v4) | Four builds on a script of film-quote jokes and six chapters; the director only asked "can the story be better?" after v4 | Two boarded stories, then a rebuild | ~5 h |
| 2 | AI scenes | LTX-2.3 local at 8–17 min per 3–5 s scene with swap full; 8 retakes for identity or anatomy problems | Static camera, small actions, hidden faces kept hidden, seed 11; check every scene at full size | ~3 h of generation, ~1 h of checking |
| 3 | Gate → director (v3) | The gate passed shots that start on a still frame and freeze before the cut; 2 fps sheets can't show it, and I had listed the holds as "designed" | Full-rate motion measure per shot; cut strips for the reviewer | a round |
| 4 | Voice | OmniVoice garbles 1–2 s lines; small Whisper can't judge short clips | Three seeds, the large model on padded clips, longer lines | ~40 min |
| 5 | Grade | The offline vignette (ffmpeg `vignette=PI/5.5`) darkens the corners to about half: much stronger than the brief's "light vignette". Nobody noticed until the Premiere match | Matched it (approved look); noted for the next reel | ~15 min |
| 6 | Setup | Album in Google Photos (one 239 MB zip); Premiere's new project saved inside another reel's folder; the bridge not started | Save As into this reel's folder; one manual step | ~15 min |

## Change requests filed
- `CR-20261205-shadi-embarrassment-motion-continuity.md`: a motion-continuity row in the pregate (still head/tail per shot, frozen → still cuts, cadence ratio) and full-rate cut strips for the reviewer.
- `CR-20261205-shadi-embarrassment-ltx-real-people.md`: prompt and pipeline rules for LTX scenes of real people (static camera, no turn of a hidden face, no waking-up action, retime not freeze, even-motion picking, `--finish` split).
- Earlier: `CR-20261204-shadi-embarrassment-photo-story-16x9-ltx.md` (a photo-story playbook, 16:9 delivery).

## For the next reel like this
- Board two stories before the first build.
- Ask for true stories and a photo of the couple in the interview: they were never provided, and they are the biggest remaining upgrade.
- Budget LTX at about 12 min per scene with Premiere closed.
- Measure motion at full rate before any review.
