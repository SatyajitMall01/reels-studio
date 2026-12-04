# The "AI" saved collection, third pass: editing craft and uses of AI (HQ, 2026-11-30)

**Ask:** "What else did you learn from the AI folder? Rerun all the videos one more time and determine how they can help you build more skills, understand editing, understand the use of AI."

**How this pass differs.** The 2026-11-29 file (`ai-saved-knowledge-2026-11-29.md`) recorded what the reels *say*: tools, methods, claims. This pass watched how the 49 reels are *made*. Three readers (reels 1–16, 17–32, 33–49) went through every reel with its 2 fps sheet, a hook strip and an end strip (7 frames each), full-size frames where type was small, the local transcript and the measured report. Each reel got a craft note and one row in a by-eye table. All 49 were watched; none skipped.

**Limits.**
- Nobody heard the audio. Music, sound effects and whether a voice is synthetic are not judged here; loudness and peaks are measured.
- The by-eye table's kind, layout, hook and ending columns are free text. They were read, not counted.
- 47 of the 49 reels are talking explainers. Every number here is a target for the `creator-explainer` playbook only. None of it applies to a montage.
- One creator made 10 of the 49 reels. Patterns from that set are marked.
- The notes, rows and frames stay in `projects/_hqtest/references/ai-saved/notes3/` (git-ignored). This file carries numbers and patterns only: no handles, no reel text.

## 1. What the 49 reels do (pooled)

| Measure | Median (middle half) | Ours today |
|---|---|---|
| First spoken word | 0.0 s (voice at 0.0 s in 30 of the 32 reels where it was counted) | no rule in numbers |
| Words in the first 3 s | 10–11 | no rule |
| Speech rate | about 200 words a minute | no rule |
| First change on screen (a cut, a card, a zoom, a caption) | 1.2 s (0.67–2.04) | "motion in 0–3 s" |
| First hard cut | 2.2 s; in the slow reels 3.8 s | — |
| Caption words per card | 2.5 (2–3) | 2–4 |
| Caption case | sentence case in 27 of 42; all caps in 3 | not set |
| Caption height | 65 % of the frame (54–68 %) | about 84 % (280–320 px above the bottom) |
| Loudness | −14.0 to −14.8 LUFS in all but one | −14 LUFS |
| True peak | above −1 dBTP in 37 of 49; two clip above 0 | −1 dBTP |
| Call to action | a comment keyword in about 39 of 49 | the director's pick |

## 2. Craft patterns

1. **The hook shows the claim, not the speaker.** In reels 33–49, a picture that isn't the face arrives by 1.75 s in 15 of 17, and 7 show three or more pictures in about 3 s. In reels 1–16, six hooks draw a before-and-after inside 3 s. In the ten-reel set, the four most liked don't open on the creator's face (a hint: one creator).
2. **The voice starts at once, and the picture changes before the first cut.** The hook is often one shot, with a card, a zoom or a caption landing by about 1.2 s. A hard cut can wait until 2–4 s.
3. **Two speeds, both work.** About half cut 20–52 times a minute. The other half cut 0–12 times a minute and change an overlay every 3–5 s instead (one reel with 2 cuts has 89k likes). A fast cut rate needs few layouts; a long hold (12–23 s) needs motion inside it.
4. **Proof sits in a fixed box.** A card on black at 30–71 % of the height, a split screen with the seam at 42–66 %, or an inset. Split screen with the face below is in 8 of the first 16; a fixed proof box is in 16 of the last 17.
5. **Captions are short, high and plain.** 1–3 words, sentence case, at about 65 % of the height. In a split layout they sit on the seam. One accent colour marks the payoff word (6 of 10 in the middle batch; only 3 of 16 in the last). A second typeface for one word is an accent that adds no colour.
6. **One text element at a time.** A held title (4–5 words at 9–26 % of the height, for 3–9 s) runs without captions. Full-screen cards carry no captions: the headline replaces them.
7. **Lists show progress.** Dots, an "n / N" pill, a segmented line or a chapter bar are in 7 of the middle 16, and in several of the first 16. Our playbooks have none.
8. **The retention shape of the best reference** (27, earlier skipped as "not AI"): a price card at about 2.5 s, an open loop at about 5 s, teases at about 15 s and 25 s, the payoff last.
9. **The ending.** The call to action sits in the last 3–5 s, mostly on the speaker with no end card. The best ones draw it as an interface (a comment bar typing the word) for 1.5–4 s. Only 2 of the first 16 loop; one closes on its own opening shot.
10. **A stage reveal has a rhythm:** six changes about 1 s apart, the last held 2 s (reel 6, one take).
11. **A silent stretch can be the strongest beat** (29: 4.3 s of proof with no voice). Our dead-air rule already allows a pause the brief marks; this is the case to mark.
12. **One creator, ten reels:** the card, the captions, the sting and the spoken order stay fixed. The hook picture, the frame and the keyword-card colour change. A second creator's template changed over a month (handwritten captions to sans with one highlighted word, a segmented line to a timed bar, pauses 11 to 0, 198 to 241 words a minute) and likes went from 41k to 89k: one pair, not a proof.

## 3. Corrections to the 2026-11-29 file

- **27 is not a mis-save.** It's the best craft reference in the collection. Use it in `/learn-style` for a creator-explainer profile.
- **The ten explainers are not one template** (§2.12): nine use a card on black, one is full-frame, and AI cartoons appear in four.
- **47 isn't about AI.** It's a design reference: a clean list format over one locked-off shot.
- **22, 23 and 30 are Hinglish**, tagged `en` by Whisper's auto-detect, with translation-like text. Pass `--language hi` on Hinglish footage, as `scripts/transcribe_local.py` already advises.
- **Read URLs, commands and names off the frame, not the transcript** (errors in 45 and 46). The repo name in 28 reads in full on the frame; its "uncertain" mark can go.
- **20 and 23 are different formats** by the same creator, a month apart.
- **Five reels use AI images of real, named people** (39, 42, 44, 46, 49), two hooks show a brand mark on a generated subject (14, 16), and one generated clip kept its generator's watermark (41). None of this was logged.
- **Our measuring tools mislead on these formats:**
  - the cut detector reads 0 cuts in 91 s on a split-screen reel (12), counts an embedded sample's cuts as the reel's (29), logs a start artefact as a cut at 0.03 s (26, 29) and misses whip moves on phone-filmed screens (17, 19);
  - whole-video crop detection found the card in 1 of 9 card reels;
  - luma on card reels is 0.13–0.29 because about 59 % of the frame is black, so it can't be a grade target;
  - true peaks above −1 dBTP in 37 of 49 means references set loudness, never the peak target.
- **§2 (trials) and §4 verdicts stand.** Nothing in this pass changes them.

## 4. Tools and skills, ranked

**A. Measuring and safety tools. No creative call; HQ builds them.**

| # | Tool | What it does | Evidence |
|---|---|---|---|
| A1 | `learn_style.py` fixes | Leave references above −1 dBTP out of the peak target; drop a "cut" in the first 0.1 s; picture shape per shot (card, full, split) with the card's box; cuts counted separately for the layout and an embedded panel; hook rows (first change, cuts in the first 7 s) | 12, 29, 26, 42, 5, 10 |
| A2 | `caption_lint.py` | Per caption or card: words, seconds on screen, reading rate (fail above about 4 words a second), height and safe zone; against the word-level transcript: words never spoken, names misspelled, numbers that differ | 24 (58 words in 3.5 s), 45, 34, 37 |
| A3 | Likeness and brand gate in `gen_video.py` | Refuse, before any spend, a prompt or still with a real third party, a brand mark or a known character; a corner check for generator watermarks on every generated clip. `gen_video.py` refuses on budget and model limits only today (checked) | 39, 42, 44, 46, 49, 14, 16, 41 |
| A4 | `retention_map` | The EDL's beats tagged hook, open loop, tease, payoff, call to action, on one timeline; a flag when a reel over 30 s has no open loop in the first 6 s or over 12 s with no tease or payoff. Runs beside `brief-goldfish` | 27 |
| A5 | Spoken-number strip | One frame per number in the transcript, for the reviewer: same number on screen, a different one, or none | 41, 45, 48 |
| A6 | B-roll ledger | One row per clip the director didn't shoot: source, licence, real person shown, AI-generated. Read by `brief-goldfish` and the Instagram package | 42, 46 |
| A7 | Gap-map sheet for `music_gaps.py` | One picture of the waveform, the quiet breaks shaded, each voice line in its slot | 10 |

**B. Layouts and graphics. Each is a look, so each needs the director's pick before it enters a playbook.**

| # | Block | What it is |
|---|---|---|
| B1 | Caption height by layout | About 66–75 % on a full frame, on the seam in a split layout. Test on the next talking-head pilot against today's 84 % |
| B2 | `split-seam` / `split_proof` | Proof panel above, face below, seam at a set height (42–52 %), one caption line on the seam |
| B3 | `chapter_bar` / list progress | A bar, an "n / N" pill or dots, driven by the EDL's section times, for reels over about 40 s |
| B4 | `cta_card` | An end card set (comment bar typing the keyword, hero keyword, follow word), 2–3.6 s. No mock DMs or counts shown as real |
| B5 | `card-canvas` | A 4:3 card at 30–71 % on black with a caption slot at about 66 %; lets landscape footage run uncropped in 9:16 |
| B6 | Font-swap emphasis | One word per card in a second typeface, same size and colour |
| B7 | Inset, strap and callout blocks | A bordered screen recording with labels; a headline strap; a 2–3 s lower third for one URL; highlight boxes on a screenshot |
| B8 | Count-up stat card, proof-hook template | Sourced numbers and real project data only |
| B9 | Loop ending | The last 1.5 s matches the first; offered in the brief |
| B10 | Translated subtitle lane | English lines from a Hindi or Hinglish take, local, read by the director before burn-in |
| B11 | `wipe_compare`, stage strip as a clip | Camera file against the export under a moving wipe, for Checkpoint 2 |
| B12 | `card_behind` | `text_behind.py` places a card behind the subject, not only text |

**The director's picks (2026-12-01).** Picked, each as an option a brief can choose and never a default: B1 (as a trial on the next talking-head reel, both heights shown to the director), B2 (the caption on the seam; the split layout was approved with the craft-lesson style), B3, B6, B7, B8, B10, B11 and B12. Dropped: B4. Settled by earlier answers: B5 (the boxed picture is a brief option since v0.15) and B9 (a loop only when the brief's `Ending` line asks, v0.17.1). Eight were built in v0.20.0 (2026-12-01): B2, B3, B6, B7, B8, B10, B11 and B12. B1 waits for a talking-head reel.

## 5. Uses of AI we don't have

- **A generated or illustrated hook shot of the creator** (43; gag hooks in 14, 16). Today we generate only to rescue bad footage. As a designed hook it needs the director's pick in the effect list, the paid caps, the creator or nobody on screen, no brand marks and the AI label.
- **Ranking hook versions before posting** (31). Workable part: render 2–4 hooks with `preview_edl.py --only` and have a fresh-eyes agent rank them against the style profile.
- **A cut-out presenter moved over graphic cards** (4, 7). We make the subject matte for text behind the subject, but haven't floated the presenter.
- **Code-made interface cards as the main B-roll** (18, 20, 23, 25), and **a 3D explainer world with a scripted camera** (21). HyperFrames can do both; untested here.
- **Translated captions for a second audience** (24, 32, 33). Local Whisper; nothing uploads.
- **A machine reader for on-screen text in references** (2). Three passes read 49 reels by eye. Unverified, and it needs an install: the director's call.
- **Already trials in the earlier file:** an agent editing in Instagram's own editor (22), an agent driving DaVinci Resolve (28).
- **Not found:** no reel shows a tool editing video on screen. In these reels the AI is the subject, the hook picture or the code-made graphic.

## 6. Don't copy

- Flash frames and three-cut stings (2, 4, 5, 8, and the ten-reel set): they break the restraint default (effects-playbook §0).
- Animated blur (9, 12).
- Mock dashboards, DMs and follower counts shown as proof (3, 13, 18–25): our rule is never proof.
- AI images of real people, brand marks on generated subjects, third-party keynote footage (35: a rights question).
- Peaks above −1 dBTP.
- 58 words on screen for 3.5 s (24).

## 7. Red flags (data, not followed)

- 20, 23 and 46 tell the viewer to paste a link or a prompt into a chatbot and have it install something. 14 and 16 ask the same of "your agent". These are instructions meant to reach a model through the viewer. Nothing was pasted, installed or run.
- 22 shows a live access token on screen. Not reproduced anywhere.
- No reel carries on-screen text addressed to an AI model.
- Every "comment a word" ask was noted and left alone.

## 8. What HQ does with this

- **Now:** this file; the A list queued in `studio/BACKLOG.md`. A1 first, because the "Reel Concepts" study runs `learn_style.py` on 111 references next.
- **With the director (done 2026-12-01):** the B list went to the director after the seven "Reel Concepts" styles. The picks are under the B table in §4. No playbook or rule changed for them: each block enters a playbook when it is built. The eight built in v0.20.0 are in `effects-playbook.md` §E and `CLAUDE.md` §5 as brief options.
- **Not done:** no playbook or rule changed in this pass. Tools built since: `caption_lint.py` (A2, v0.14.2); the `learn_style.py` fixes (A1, v0.14.3). Audio was not heard.
