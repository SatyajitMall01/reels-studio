# Brief — written by the editor, approved by the director

> Claude writes this file after the interview and footage analysis. The director only answers questions, shares references, and approves. Don't fill it in by hand; ask Claude to change anything.

**Status:** draft / approved on ____

## 1. The idea
- **Reel type:** talking-head · music-montage · hybrid (sets the editing rules, CLAUDE.md §4)
- **Voice pacing (spoken reels):** tight (dead air over 0.25 s is cut: the default) · poem / letter / slow narration (the voice's pauses stay and cuts land in them, CLAUDE.md §4b; subtitles may be one line of 3–8 words a spoken line, §3)
- **Voice source:** on camera · a recorded voiceover (who) · a generated voiceover (`scripts/vo_render.py`): the director's own voice, a designed voice, or a person with written consent (who, and where the record is kept), with the engine and its licence (CLAUDE.md §5) · none
- **Playbook:** cinematic-montage · creator-explainer · … (`.claude/skills/cinematic-reel/playbooks/`). **Overrides:** any playbook rule this reel changes, with the reason, or "none"
- **Style:** the approved profile this reel aims at (`studio/styles/<profile>/STYLE.md`), with any row it breaks on purpose and why · "none fits", with the reason (skill Phase 2)
- **One-line concept:**
- **Story arc:** (setup → turn → payoff)
- **Goal:** (what the viewer should feel or do)
- **Audience:**
- **Target length:**
- **Delivery:** Instagram Reel, 1080×1920 (the default, CLAUDE.md §3). Any other screen or size is an override: say what and why here and file a change request, because the checks assume 9:16

## 2. Hook (0–3 s)
- **Line / moment:** (talking-head: quote + timecode · music-montage: shot + timecode + accent beat)
- **Visual move:** (a film-performance piece may be named a long take here: the first cut at up to 9 s, or none for one take, with movement in the shot by 1 s, CLAUDE.md §4a)
- **On-screen text:** (captions and titles 2–4 words a line; a held text card, where one card is the reel: 7–15 words on 2–3 lines of up to 6 words, on screen 9 s or longer, CLAUDE.md §3)

## 3. References → concrete parameters
| Reference | What we take from it | Measured |
|---|---|---|
| | | avg shot ___ s, first cut ___ s |

## 4. Treatment
### Pace
- Average shot length · cut style (hard / J-cut / match cut) · energy curve

### Colour
- **Primary correction (per clip, V1/V2):** what each clip needs (from `analysis/summary.md`)
- **Shot matching:** which clips must match which
- **Creative look (V3 adjustment layer):** none (camera-true, the default, effects-playbook §A0), or the look the director picked on the Round 2 sheet: name, intensity (start 30 %), why
- **Texture (V4):** none by default (and always none on footage that already shows noise: all night phone footage); otherwise grain ≤ 5 %, light leaks, vignette, halation
- **Camera-check exceptions:** shots allowed to depart from their camera file (`camera_fidelity.py --allow`), each with its reason
- **Framing:** full frame (the default on vertical footage), or a boxed picture: a 16:9, 4:3 or square window with type in the bars (§B; the director's pick). For landscape footage, the pick from §B (the 16:9 film frame offered first). **Exceptions:** shots tighter than 80 % of the camera width, each with its reason (never on night footage)

### Effect list (restraint by default, effects-playbook §0)
Default: **none**. Real speed, hard cuts, still or steady camera, the last shot held or a cut to black at the end (CLAUDE.md §4a). Two or fewer is the guide.

| # | Move (from `effects-playbook.md`) | Shot / beat | Why this reel needs it |
|---|---|---|---|
| | e.g. real slow-mo (shot at 50 fps) · step-print · punch-in · flash · dissolve (10 frames reads as a soft cut; 20–40 frames, or a held double exposure, shows both shots: effects-playbook §D) · flicker run (one, after 3 s, day footage only) · a card behind the subject (steady hold) | | |

Synthetic slow motion from footage below 2× the sequence rate is listed only after the director picks it on a phone sample of that shot.

### Type & graphics
- Caption style · font · colours · position · motion graphics beats
- Blocks, only if picked (effects-playbook §E, v0.20): chapter bar or list progress · font-swap word · inset / strap / lower third / callout · count-up stat (name its source) · stacked layout with one caption line on the seam · translated English subtitles (the director reads every line first)
- **Ending:** the last shot held · a cut to black (the defaults, CLAUDE.md §4a) · a dip to black · an end card (only when the director asks for one: what it says) · a loop (the last shot flows back into the first; only when the director asks for one)

### Sound
- Music (file / mood / BPM / beat grid from `analysis/audio_summary.md`) · SFX density · special moments (silence drop, bass hit) · cut-in sound: off / on (a music-led reel: effects placed and levelled against the song by `scripts/sound_plan.py`, effects-playbook §F; a music drop-out before a big hit goes on the effect list)

## 5. Clips
| Clip | Role (A-roll / B-roll / hero) | Notes from the analysis |
|---|---|---|

### Line table (VO and dialogue reels)
One row per spoken clause, searched across the whole pool (`scripts/pick_sheet.py --all`). One subject per line; no person twice unless it's a callback.

| Line | Shot | What in the frame shows it |
|---|---|---|

## 6. Must-haves / must-NOT-haves
-

## 7. Open questions
-
