# Skill-usage audit, 2026-12-05 (studio v0.24.0)

The director asked three things: are the new skills and tools being used as each reel needs them, what is better now, and what is still missing. This is HQ's answer, read from the reel folders as they stand. No rule or tool changed with it. The open items are in `studio/BACKLOG.md`, "From the skill-usage audit".

## How it was measured
- `projects/_hqtest/tools/skill_usage_scan.py` counted every tool name in each reel folder's briefs, logs, JSON and tools.
- HQ read the brief, the log and the change request of `shadi-embarrassment`, the only reel started on v0.24.0.
- HQ counted where each tool is named in the files a reel session follows: `SKILL.md`, the brief template, the effects playbook, the three playbooks, the review gate and the pregate.
- **Limits.** A name in a log isn't proof of a run. A reel keeps the version it started on, so older reels aren't expected to use newer tools.

## 1. Short answer
- **Yes, where two things hold:** a workflow step calls the tool, and the reel is a kind the tool was built for. The newest reel used the goldfish review, the voice tools, the listening tools and the effect list, each for a need its brief states, and turned cut-in sound off with a written reason (§2).
- **Not yet, for most of v0.20 to v0.24.** One reel has started since v0.20. It's a 16:9 photo story, and the 9:16 tools refuse it. The nine rows of §4 D have never run on a real reel.
- **Some pieces go unused because nothing asks for them** (§4 C). The clearest: seven style profiles are approved, and the brief template has no `Style:` line.

### Reels since v0.13
| Reel | Version | Where it stands | New pieces it used |
|---|---|---|---|
| `voice-led-pilot` | 0.14.3 | Checkpoint 1 passed; build on hold since 2026-12-01, because the generated voice doesn't sound natural enough yet | goldfish review, `vo_render.py`, `music_gaps.py`, the pick sheet, a `Style:` line (no profile existed then) |
| `shadi-embarrassment` | 0.24.0 | brief v1b, then a voice round and a music round; AI shots rendering | see §2 |
| `men-sit-alone` | 0.12.1 | posted 2026-11-29 | none from v0.13 on, by its version. It went through the whole v0.12 gate: pregate, quality probe, motion audit, camera check |
| `could-not-go-home-diwali` v11 | 0.12.1 | waiting at Checkpoint 2 | none from v0.13 on. The review wipe (v0.20) is made for this checkpoint and hasn't been offered |

## 2. The newest reel against its needs
| What the reel needs | Studio piece | Used as intended? | What happened |
|---|---|---|---|
| A plan that can be built | goldfish review (skill Phase 2, step 6) | yes | 33 gaps: 8 would have broken the build, 18 would have failed review, 7 were polish. All were closed in the brief before a page was rendered |
| The groom narrates in his own voice, partly in Hindi | `vo_render.py`, the voice rule, VoiceStudio | yes, and the rule held | Three documents were turned down as not consent. The clone was made after a fourth. The director's verdict: the likeness is right, the expression is flat, and lines open with noise |
| Timing that follows the voice | the voice-led order (v0.14) | yes in practice | The rule still says one pilot reel. The reel wrote its own `tools/radio_edit.py`: three versions, 1:53.5 down to 1:47.0 |
| Music it may use | `sfx_fetch.py search`, licence files, beat grids, earshot ranking | yes, past their written scope | Two rounds: first two cues, then nine tracks measured and ranked against a described mood. The tools were built for sound effects, not songs |
| Photos that move, with nothing uploaded | LTX local, by HQ's test findings | outside the architecture: change request filed | It extends a real clip (the mode that held in HQ's test), keeps each move to 2 s or less, and runs with Premiere closed. The first extend took 6 minutes and joined cleanly |
| AI prompts that don't bake a look in | the film-emulation rule | yes | The brief has every prompt describe the scene ungraded |
| Restraint | the effect list | yes | Three designed moves, each with its reason, and a list of what isn't used |
| Text the room can read | `caption_lint.py` | planned, in part | It will run without the safe-zone check, which assumes 1080×1920 |
| Sound effects | `sfx_fetch.py`, earshot; cut-in sound | cut-in turned off, with a reason | `sound_plan.py` needs a studio EDL, and this reel's pages are rendered whole |
| A style to aim at | the approved profiles | **no** | The brief has no `Style:` line. None of the seven fits a photo story, but the brief doesn't say so, because nothing asks |
| Photos as prints on paper | `photo_prints.py` | not considered | The pages are built in HyperFrames. The tool has never been used by any reel |
| Checks before review | `pregate.py`, `verify_render.py` | planned, with workarounds | The resolution row will fail on purpose. The camera check, storyboard and offline preview aren't used |

## 3. What is better now
1. **Plans are checked before anything is built.** The goldfish review found 33 gaps on this reel's first brief. Gaps like these used to surface in review rounds.
2. **A voice can be made on this Mac, in Hindi, and the consent rule holds under pressure.** The reel session refused to clone until it had a consent record, three times.
3. **The studio can listen.** earshot ranked nine tracks against a described mood and measured the room noise under a voice. Every track got a beat grid, and the first two cues were filed with their licences.
4. **AI motion with no upload and no cost.** LTX local extends a real clip, and the reel session reused HQ's test results instead of finding them again.
5. **Restraint is written into the plan.** Each designed move is listed with its reason, and the director approves the list.
6. **Taste is on file:** seven approved style profiles, three playbooks, and the two studies of the director's saved collections.
7. **Sound cut into the music.** The director picked it on two A/Bs. The planner and its checks are in `scripts/` (not yet used in Premiere).
8. **Text tools:** a reading-rate and spelling check, graphic blocks in Latin, Devanagari and Bengali, and translated subtitles the director must read first (none used on a reel yet).
9. **The older gate works.** `men-sit-alone` was posted through the full pregate.
10. **The public repo is kept clean:** names, consent records and other people's handles stay out of tracked files.

## 4. What is still missing
### A. Found by the newest reel (`CR-20261204-shadi-embarrassment-photo-story-16x9-ltx`, open)
- **A 16:9 screen delivery.** The sequence size, the safe zone, `verify_render.py`, `caption_lint.py`, `storyboard.py`, `preview_edl.py` and the pregate all assume 1080×1920. The change request also asks whether −14 LUFS is right for a venue.
- **A photo-story playbook.** None of the three covers a reel led by photos and typed lines.
- **LTX for reel sessions.** Only HQ had run it. There is no shared runner, no rule on who may open a generation window, and nothing on LTX in `motion-and-ai.md`.
- **An EDL for a reel built from rendered pages.** `sound_plan.py`, the storyboard and the offline preview read only the studio's shot EDL.

### B. Voice
- **`vo_render.py` doesn't check the words.** The engine dropped the end of a line and the script reported a clean render: 15 words came out as 4, and only a transcription caught it. Each take should be transcribed and compared with its line.
- **A natural, expressive voice.** The pilot is on hold for it, and the newest reel's clone has the same note. The engine in use has no emotion control. VoxCPM2 is still untested.
- **A clone from a stage recording** speaks at the stage's pace (1.58× slower), fails on lines of 1.5 s or less, and carries room noise. The studio has no guidance on what makes a good reference.
- **What counts as written consent isn't defined.** The pilot holds posting until the voice owner confirms from his own account. The newest reel accepted an agreement with typed names, on the director's word. Two reels, two bars. VoiceStudio's own consent field takes only spoken audio, so the record lives in the reel's git-ignored folder.
- **No shared radio-edit tool.** Both voice reels wrote their own.
- **Hinglish transcription is unreliable.** With the language left to auto, Whisper read a Hinglish take as English and garbled it, and the Hindi pass was worse. `subs_translate.py` and the transcript check in `caption_lint.py` both lean on it.

### C. Wiring: built, but nothing asks for it
- **No `Style:` line in the brief template.** `SKILL.md` Phase 2 and CLAUDE.md both refer to the brief's `Style`.
- **No line in the brief template for the voice route** (recorded, the director's own, designed, or consented, with the engine and its licence).
- **No line for the delivery** (Instagram 9:16, or something else).
- **`caption_lint.py` isn't in the pregate**, so it runs only when the editor remembers it.
- **The voice-led order is still written as one pilot.** A second reel now follows it.
- **No music search tool.** `sfx_fetch.py search` was borrowed for songs.
- **`photo_prints.py`** is named in the effects playbook and in story-montage, and no reel has used it.

### D. Built, not yet proven on a real reel
| Tool | Since | What would prove it |
|---|---|---|
| `pause_map.py` | v0.22 | the first poem, letter or slow-narration reel |
| `graphic_blocks.py` | v0.20 | a reel whose brief picks a block; a Hindi or Bengali line for v0.23 |
| `subs_translate.py` | v0.20 | a Hindi or Hinglish take that needs English subtitles |
| `split_stack.py` | v0.20 | a stacked-layout reel |
| `wipe_compare.py` | v0.20 | any Checkpoint 2: the Diwali v11 one is waiting now |
| `double_exposure.py` | v0.21 | a cover, or a dissolve on an effect list; the Premiere route is untested |
| `text_behind.py --card` | v0.20 | a card behind the subject on a steady hold |
| `sound_plan.py`, `fused_check.py` | v0.24 | the first music-led reel; nothing has been placed in Premiere from a plan |
| `caption_lint.py` | v0.14.2 | a full run on a reel's captions, with boxes |

The text-card and film-performance rules (v0.18, v0.19) also wait for their first reel, and no brief has named any of the seven style profiles yet.

### E. Housekeeping
- The newest reel's log holds the groom's name in Devanagari on two lines, and its brief says names stay in git-ignored files. Its session fixes that before the folder is ever committed.
- Three "CR candidate" notes in that reel's friction log aren't filed yet (the word check, the clone's pace, how a consent document is recorded).
- `voice-led-pilot`'s status row still reads "Phase 0", while its Now block says Checkpoint 1 passed.

## 5. Suggested order
1. **Wiring fixes** (a patch, safe for reels in flight): the `Style:`, voice-route and delivery lines in the brief template, and `caption_lint.py` in the pregate. **Done in v0.24.1, the same day.**
2. **The word check in `vo_render.py`.** The newest reel needs it now.
3. **Decide the open change request:** the 16:9 screen delivery, and LTX for reel sessions with a shared runner.
4. **One bar for voice consent**, set by the director.
5. **Prove the tools in §4 D on the next reels**, starting with the review wipe on Diwali v11.
6. **The photo-story playbook**, once the newest reel is approved.
