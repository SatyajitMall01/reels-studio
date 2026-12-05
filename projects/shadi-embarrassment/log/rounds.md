# Rounds log (moved from project.md)

Older rounds, moved here when project.md passed 4,000 words (skill Phase 0). The last two rounds stay in project.md.

## Round 1 — Proposal (2026-12-04)
Brief v1 is in `brief.md`, since rewritten as **v1b** after the goldfish review. v1b's §4 Pace supersedes the page times in the EDL table below. Runtime **1:28** (1:34 with §7). 16:9, 30 fps, graphics-led: HyperFrames pages, assembled in Premiere.

**Goldfish review (2026-12-04):** 33 gaps: 8 build-breaking, 18 review-failing, 7 polish. All are resolved in v1b or turned into the brief's open questions:
- music first, page lengths snap to bars;
- clips conformed to CFR before the pages;
- the AI hold rule and fallback;
- §1, §2, §3, §4, §6, OPEN and END re-timed to the reading rule (OPEN 7 s, §3 12 s);
- 8 stamps, TURN without one;
- no photo correction (camera-true, #1 not lifted);
- a per-tool 16:9 QA workaround table;
- cut-in sound off for v1;
- every override named;
- font sizes and contrast for a hall screen;
- a words-on-screen table.

**Hook options**
1. **Exhibit A (recommended).** The blank contract, then #43 (tiara + "BIRTHDAY GIRL" sash) drops in at 0.4 s, "Before you say 'I do'…" types on, and UNDER REVIEW stamps on the first music hit at 2.6 s. It tells the room the format in 3 s, and its best photo pays off again at the END.
2. **Cat cold open.** #28 plays (the real clip, then LTX's cat waking up), freezes, and the typed line reads "Exhibit C. We'll get to that." Then the title. It opens on the funniest motion, but the format arrives later (about 5 s).
3. **His own voice.** One line of V.'s stand-up (#29) cold, then a hard cut to the title. A strong laugh if the line lands, but it needs the Hindi transcript to pick it, and a line out of context can fall flat.

**EDL (page level; beat-level timings come once the music is picked)**
| # | page | exhibits | text / action | motion | out | SFX |
|---|---|---|---|---|---|---|
| 1 | OPEN 0:00–0:06 | #43 | title · "Before you say 'I do'… read the fine print." | #43 drops 0.4 s; typing | cut | paper tap, keys, stamp UNDER REVIEW |
| 2 | §1 0:06–0:16 | #4 · #10 · #28 | "Sleeps anywhere. On anyone." · ¹ cat testifies | drops on beats; #28 plays real 1.7 s + AI-1 1.6 s | cut | taps, keys, stamp CONFIRMED |
| 3 | §2 0:16–0:28 | #14 · #13 · #47 · #45 · #36 | "Fashion sense: under review." · ² headband | drops; #47 AI-2 2 s | cut | taps, keys, stamp UNDER REVIEW |
| 4 | §3 0:28–0:38 | #20→#21→#22→#23 | "Acting career: one chocolate ad. Unaired." · ³ | one frame, slides swap on beats, ends on "BLOOPER" | cut | keys, stamp REJECTED |
| 5 | §4 0:38–0:46 | #26 · #27 (clips) | "Dance moves: no refunds." · ⁴ | the clips play, with their own sound | cut | stamp NO REFUNDS; music −22 dB under the clips |
| 6 | §5 0:46–0:52 | #9 · #42 | "Braces: gone. Smile: same." | side by side | cut | stamp CONFIRMED |
| 7 | §6 0:52–1:00 | #29 (clip) | "Stand-up career: one open mic. Reviews pending." · ⁶ | one 4–6 s line, subtitled | cut | stamp PENDING; music −20 dB under him |
| (7b) | §7 optional +4 s | #17 | "Self-image: slightly divine." | still | cut | stamp |
| 8 | TURN 1:00–1:12 | #1 · #3 · #31 · #34 · #46 | "But…" (1.5 s silence) → "He's been ours since 2015." | slower drops | cut | music drop-out, then the warm cue |
| 9 | END 1:12–1:20 | #43 | signature lines · TERMS ACCEPTED · "Some exhibits have been dramatised." | #43 AI-3 2 s; hold 1.5 s | cut to black | stamp |

**AI:** AI-1 done (seed 42, sent to the director). AI-2 and AI-3 run after the brief is approved, 2–3 seeds each, in one generation window with Premiere closed (about 7 min a seed).

## Round 1 — Music shortlist (2026-12-04)
Director: "Two cues, you suggest". Nothing licensed fitted in `assets/music/`. Openverse metadata search (`sfx_fetch.py search`, CC0 / public domain / CC BY only; nothing downloaded yet):

| Cue | Track | Licence | Length | File | Why |
|---|---|---|---|---|---|
| 1 (clauses, ~66 s) | **"Investigations", Kevin MacLeod** (recommended) | CC BY 3.0 | 93.5 s | mp3 3.7 MB | pizzicato detective: the "evidence" joke in music, clear plucked downbeats for drops and stamps |
| 1 | "Scheming Weasel (slower version)", Kevin MacLeod | CC BY 3.0 | 110.9 s | oga 1.4 MB | comic mischief, pizzicato |
| 1 | "March of the Spoons", Kevin MacLeod | CC BY 3.0 | 186.4 s | mp3 6.0 MB | a comic march: the "stately, slightly pompous" route |
| 2 (turn + END, ~22 s) | **Pachelbel's Canon, arr. for 3 violins and bass, Michael Fischer v. Mollard** (recommended) | CC BY 4.0 | 247.5 s | ogg 4.0 MB | the wedding's own music arrives as the roast ends: warm, and the payoff |
| 2 | Gymnopédie No. 1 (Satie), performed by Kevin MacLeod | CC BY 3.0 | 187.1 s | mp3 7.5 MB | gentle piano, more wistful |
| 2 | "Tender Moments Acoustic Loop", BaDoink (Freesound) | CC0 | 89.9 s | mp3 1.9 MB | warm acoustic, no credit needed |

- Left out on purpose: "Sneaky Snitch" and "Monkeys Spinning Monkeys", which are internet-meme tracks the room may know.
- Landing pages are in the Openverse cache, with Commons `curid` 64741421, 36474720, 64730861, 42967072, 64738758, and Freesound 548174.
- **Downloaded 2026-12-04 with the director's OK** ("Yes, download all 6"): 24.5 MB to `music/candidates/`, with `LICENCES.json`.
- **Measured** (local only: librosa beat grid to `analysis/music/<track>/`, earshot rank):

  | Track | BPM | Bar | earshot, cue 1 description | earshot, cue 2 description |
  |---|---|---|---|---|
  | Investigations | 95.7 | 2.51 s | **#1, z +4.3, strong** ("playful and quirky") | no match |
  | March of the Spoons | 86.1 | 2.79 s | #2, z +4.1, strong ("jazz") | no match |
  | Scheming Weasel (slower) | 136 | 1.77 s | #3, z +3.5, strong ("jazz") | no match |
  | Gymnopédie No. 1 | 76 (3/4: the 4/4 grid is wrong) | — | no match | **#1, z +3.8, strong** (solo piano) |
  | Pachelbel's Canon | 112 (likely double-time) | 2.14 s | plausible | #2, z +2.9, plausible (string quartet) |
  | Tender Moments | 123 | 1.95 s | no match | #3, z +2.6, plausible (acoustic guitar) |

- **Samples sent** (`renders/previews/music/`, all −16 LUFS ± 1.2):
  - three 20 s cue 1 excerpts, each from where the reel would enter its track;
  - three turn samples: Investigations' last 6 s up to its 65.1 s accent, 1.02 s of silence (checked), then 14 s of each cue 2.
- **Editor's recommendation:** cue 1 **Investigations** (concept and earshot agree). Cue 2 is a taste call: **Pachelbel** for the wedding payoff, or **Gymnopédie**, which earshot hears as the warmest. The director decides by ear.
- **CC BY needs a credit:** a small credit line after the END page (or in the caption if posted), e.g. "Music: 'Investigations' by Kevin MacLeod (incompetech.com), CC BY 3.0 · Canon in D, arr. Michael Fischer v. Mollard, CC BY 4.0".
- **Plan once the download is OK'd** (6 files, 24.5 MB, to `music/candidates/`, git-ignored):
  1. earshot rank against each cue's description;
  2. beat grid on each;
  3. one 25 s A/B sample per cue pair at the OPEN → §1 timing, for the director's ear;
  4. the picks copied to `assets/music/` with a licence sidecar.

## Round 2 — Director pivot: first-person voiceover (2026-12-04)
- **Music picked:** cue 1 "Investigations" (Kevin MacLeod, CC BY 3.0), cue 2 Pachelbel's Canon (arr. Michael Fischer v. Mollard, CC BY 4.0). Filed as `assets/music/kevin-macleod-investigations-ccby3.mp3` and `assets/music/pachelbel-canon-3violini-fischer-ccby4.ogg`, each with a `.licence.json` holding its credit line.
- **Director's new direction (mid-turn):** V. narrates his own embarrassing journey in first person, partly in Hindi, in his own cloned voice, with famous film dialogues as punchlines ("my name is V., I'll take you through my embarrassing journey").
- **Editor's response:**
  - storyline v1 written in `audio/vo/script_v1.md` (git-ignored: names and film lines). V. tells it his way, the friends' stamps fact-check each boast, and the friends' "Terms & Conditions" becomes the ending. About 1:40.
  - film lines re-spoken as short parody quotes; no film audio.
  - his real voice is used once (#29).
- **Voice clone on hold:** `scripts/vo_render.py` accepts only `own`, `designed` or `consented: <who + where the written consent is>`, and the studio never clones a real third party without written consent (CLAUDE.md §5). Routes put to the director: (A) V.'s written OK plus a clean voice note → local OmniVoice clone; (B) a friend narrates; (C) a designed voice.
- **Held until the storyline and voice route are settled:** EDL v1 (timing now follows the VO, CLAUDE.md §4b, not bars) and the AI-2 / AI-3 LTX runs.
- Reel type stays `hybrid`; the brief moves to v2 once the storyline is approved.
- **2026-12-04, director:** "he is ok with clone". **Still needed before cloning:**
  1. V.'s own written OK, saved in `raw/consent/` (git-ignored);
  2. a clean 20–30 s voice note from him. The stand-up clip's speech is only about 3.6 dB over its room noise (best 20 s window: 22 % clear speech), too weak for a good clone.
- **2026-12-04, consent document:** the director sent `~/Downloads/Voice Cloning Consent and License Agreement.pdf`. It's an **unsigned template**: both signature lines are blank, and the permitted uses, exclusivity, revocability, payment and term are still bracketed placeholders. Not filed as consent; no clone made. It needs the brackets filled (scope: this wedding video, its screening and sharing) and V.'s signature, or V.'s own written message instead.
- **2026-12-04, consent document, second look:** the director said "i uploaded a pdf". The only recent PDF is the same template (saved 23:12), still unsigned and unfilled. The editor filled its placeholders for this one video and printed a ready-to-sign copy, sent to the director: `raw/consent/voice_consent_ready_to_sign.pdf` (git-ignored). It sets:
  - **scope:** first-person narration of this wedding video, screening at the events, sharing on WhatsApp and Instagram, with an on-screen AI-voice note;
  - **terms:** non-exclusive, revocable, no payment;
  - **data:** the model stays local and is deleted 30 days after delivery;
  - **generation:** new audio ends at delivery.

  The clone starts only once V. has signed it and his voice note has arrived.
- **2026-12-04, fourth consent document ("…Agreement (2).pdf"): filed as the consent record**, `raw/consent/voice_consent_typed_2026-12-04.pdf` (git-ignored).
  - Scope: non-exclusive, revocable, non-commercial and recreational creative use, which covers this wedding video.
  - Signatures are typed names. Accepted on the director's word that V. agreed; the director was asked to make sure V. has seen it.
  - **The reel must stay non-commercial** (no brand deal or monetised post), or the scope doesn't cover it.
  - Clone: `voice_rights: "consented: V., typed-signature agreement 2026-12-04 in raw/consent/voice_consent_typed_2026-12-04.pdf"`, plus `voicestudio voices consent set` on the cloned voice. **Still needed: a clean 20–30 s voice note from V.**
- **2026-12-04, director: "Try the stand-up clip". Clone made from #29**, VoiceStudio id `9abfebcc` ("shadi-groom-clone", OmniVoice, Hindi, local):
  - reference: three English/Hinglish stretches of #29 (66.4–78.6, 79.5–86.6, 104.4–113.5 s), 28.9 s, cleaned with `voicestudio audio clean`. Speech margin over noise went from 10.4 to 23.0 dB. earshot still hears a "busy café" room under clear male speech (Speech 0.93). Files in `audio/clone_prep/`;
  - VoiceStudio's own consent field takes only spoken audio consent, and a cloned voice's description can't be set by API. The consent record is `raw/consent/` plus `voice_rights` in `audio/vo/vo_lines.json`;
  - test lines 01, 05 and 16 kept all their words; their noise margin is 12–21 dB, against 15–23 for the scratch voice. Likeness A/B for the director: `renders/previews/voice/likeness_real_clone_scratch.m4a` (real 9 s → clone ×3 → scratch ×3).
- **Clone narration v1** (2026-12-04/05):
  - **pace:** at speed 1.0 the clone took 85 s against the scratch voice's 56. The speech itself is 1.58× slower: the stand-up's stage delivery carried over, and capping pauses would save only 0.7 s. Re-rendered at **speed 1.3**, giving 66 s.
  - **OmniVoice clone failures, caught by Hindi transcription:** it drops line openings and anything after "…", and it can't land lines of 1.5 s or less ("हाय, मैं [V.]" came out as noise at every seed).
  - **fixes:** no ellipses; Roman spelling for "moves", "joke" and "ad"; "2015" moved from the narration to a typed date on the page; the intro merged into one line with a lead-in, which the engine dropped. Seed 7 gives "मैं [V.], हाँ हाँ, वही टियारा वाला".
  - **seeds:** seed 23 for 09; the rest seed 7. The final takes are in `audio/vo/final/` (19 files). Discarded seed trials are in `audio/vo/try*/`; the speed-1.0 set is in `audio/vo/v1_speed1.0/`.
  - **radio edit:** `renders/previews/radio/radio_clone_v1.m4a`, **1:53.5**, −15.9 LUFS. The silence at the turn is 1.4 s (the music is quiet just before its cut). 3.5 s over the director's 1:50 cap: tighten holds when the EDL is written.
  - The VoiceStudio model was unloaded afterwards; memory is back to 50 % free.
- **Director's notes on clone v1 (2026-12-05), mapped 1:1:**
  1. "Sounds like him exactly": likeness confirmed; the clone stays.
  2. **"Expression could have been better."** OmniVoice has no emotion control, only inline reaction tags and seed choice. Pitch movement was used as a liveliness measure: reaction tags plus three seeds on four punchlines. Kept:
     - 05 (seed 7 with `[dissatisfaction-hnn]`): spread 4.28 semitones against 1.52;
     - 11 (seed 7 with "!"): spread 2.30 against 0.74.

     07 stays as it was (the surprise tag added a stray "हाँ"). 02 stays (the livelier takes dropped "आज मेरी शादी है" at every seed). Better expression needs a more animated reference, a voice note, or an engine with emotion direction (VoxCPM2: a model download, so the director's OK first).
  3. **"Not sure the background sound works, especially at the beginning."** Music 1 is now ducked under the voice by a sidechain (`tools/radio_edit.py --duck`); music-only holds sit 7–12 dB under the speech level. In v2 the music enters at the 2015 page, so the intro is voice only. A/B sent: `renders/previews/radio/opening_AB_voiceonly_vs_music.m4a`.
  4. **"Every time he starts talking there is some noise first."** 9 of 19 lines opened with 0.3–0.6 s of breath and hall-noise-like sound before the voice (spectral flatness about 0.3). Fix: every line through `voicestudio audio clean`, then trimmed to 80 ms before the voice onset with a 10 ms fade-in. Words re-checked by transcript; line 14's breathy "Audience" was taken for noise, so it's kept untrimmed. Log: `audio/vo/final_v2/`.
  - **Radio edit v2:** `renders/previews/radio/radio_clone_v2.m4a`, 1:51.7, −15.8 LUFS. Still 1.7 s over the 1:50 cap.
- **2026-12-05, director:** "Voice-only intro" (music 1 enters at the 2015 page). Then, mid-build: "right before 0:01 you can hear a background noise" and "change the music altogether".
  - **Noise before 0:01:** line 01 opened with 1.05 s of unvoiced murmur, the fumbled lead-in. The flatness detector had taken it for voice. Re-scanned all 19 lines with pitch tracking (pYIN, first voiced frame) and cut 01, 02, 05 and 17 to 0.12 s before the voice. 10 and 14 lost words when cut (breathy "और फिर" and "Audience"), so they stay untrimmed. The set is in `audio/vo/final_v3/` (log `TRIM_PYIN.json`).
  - **Radio v3** (`renders/previews/radio/radio_clone_v3.m4a`): holds tightened, intro voice-only, music ducked. **1:47.0.**
  - **Music: Investigations + Pachelbel dropped** (they stay in `assets/music/`, licensed but unused). New direction proposed: Indian sounds to match the Hindi, filmy narration. Openverse shortlist (metadata only, not downloaded):
    - cue 1: "Naraina" (Kevin MacLeod, CC BY 3.0), "Bhangra rhythm 3" (sankalp, CC BY 4.0), "Reaggeton Bhangra" and "Drunk Desi Dub" (MumBai Mafia, Jamendo, CC BY 3.0), "Tablas and Sitars" (Antti Luode, CC BY 3.0);
    - cue 2: "Hindu_Wedding_Ceremony_Music" (bobv2, Freesound, CC0), "Indian Flute" (Antti Luode, CC BY 3.0), "Quiet Raga" and "Evening Raga" (Nimisha Shankar, CC BY 4.0).

    About 31 MB. Waiting on the director's OK to download.
  - **LTX batch running** (AI-2, AI-3) in a generation window; clip prep started (`analysis/clips/` dance strips).
  - **2026-12-05, director: "Yes, download all 9".** 30.5 MB to `music/candidates_v2/`, with `LICENCES.json`.
    - **Beats** (`analysis/music_v2/`): Tablas and Sitars 172 BPM · Bhangra rhythm 3 112 · Naraina 162 · Reaggeton Bhangra 123 · Desi Dub 118 · Quiet Raga 83 · Evening Raga 129 · Indian Flute 96 · Wedding Ceremony 112.
    - **earshot, cue 1** ("playful Indian, tabla / dhol / sitar, comic groove"): Bhangra rhythm 3 z +4.4 (celebratory) = Tablas and Sitars z +4.4 (playful and quirky; highest cosine) > Naraina +3.7. Reaggeton Bhangra +2.8 (techno) and Desi Dub +1.8 drop out.
    - **earshot, cue 2** ("warm Indian, flute / shehnai / sitar, wedding blessing"): Quiet Raga z +5.5 > Evening Raga +4.4 > Indian Flute +3.6 (heard as sad) > Wedding Ceremony +3.2.
    - **Samples under the real narration, ducked** (`renders/previews/radio/music_v2/`, −15.5…−16.6 LUFS): cue 1 A Tablas / B Bhangra / C Naraina; turn A Quiet Raga / B Evening Raga / C Wedding Ceremony. `tools/radio_edit.py` gained `--m1/--m1-in/--m2/--m2-in`.
- **2026-12-04, third consent document** ("…Agreement (1).pdf"): the template again, with V.'s surname added, every placeholder still open, and the signature block removed. Not consent; nothing cloned. The record has to come from V. himself: his signature on the ready-to-sign copy, or his own message (a screenshot is enough).
- **Scratch radio edit** (`renders/previews/radio/radio_scratch.m4a`, 1:42.8, −16.1 LUFS; tool `tools/radio_edit.py`; timing skeleton `analysis/radio_scratch_timing.json`):
  - pages OPEN 9.0 · 2015 6.5 · NEEND 12.3 · FASHION 9.2 · ACTING 13.3 · DANCE 9.7 · BRACES 3.7 · STANDUP 13.8 · silence 1.0 at 77.4 s · TURN 10.9 · END 13.5;
  - real clip sound: #26 0–2.5 s, #27 0–1.2 s, #29 105.3–112.6 s (line B, checked by transcript: "I'm a DJ, I'm a fighter pilot, but that is not my whole personality, guys").
- **Scratch-render lesson:** OmniVoice dropped the end of a line after a second "…" (two lines). It's fixed with commas and a split line, and all 19 lines were checked by Hindi transcription. The clone script uses no stacked ellipses.
- **Scratch VO for timing:** the 18 lines of script v1 in Devanagari (`audio/vo/scratch/vo_lines.json`), on the existing designed voice "VLP Narrator (designed)" (read-only use; `voice_rights: designed`). OmniVoice, Hindi, non-commercial. The clone replaces it line for line.

## Round 3 — v1 full cut (2026-12-05)
Director: "Don't show me samples… you do everything end to end now. … cinematic … needs to look real." Plus: "are we making sure all the concepts … recently done … are used?" (answered with the tools table in brief v2 §4).
- **Built offline** with `tools/build_reel.py` → `renders/exports/shadi_v1.mp4`:
  - **1:51.1**, 1920×1080, 30 fps, −14.0 LUFS, −1.5 dBTP;
  - phone copy `renders/previews/shadi_v1_phone.mp4`, 57 MB (`encode_master --phone --max-mb 60`; at 29 MB a 1:51 1080p copy is too starved).
- **First pass rejected by the editor:** the small prints on flat black read as a slideshow (and verify flagged dozens of "frozen" stretches). Rebuilt as layered prints:
  - the photo's own blurred, darkened copy fills the frame;
  - prints up to 84 % of the picture height, scaled up at most 1.4×;
  - the background and the print push at different rates (parallax);
  - borderless with a soft shadow.
- **Other fixes from my own sheet review:**
  - #10 and #6 not cropped to fill (a 4:3 to 2.39 crop cut faces);
  - dance clips trimmed to the frames with him in shot (#26 0–1.7 s, #27 0–1.2 s; the whips cut out); #26 2.3–3.8 s (the friends' deadpan faces) is the picture for "party कभी नहीं हुई";
  - comedian line 14 on #12 instead of a third identical stage frame;
  - the finale's "kainaat" line on #40 instead of a 10 s tiara hold;
  - credits reduced to readable disclosure lines.
- **QA:** `verify_render`: everything passes except the expected 1080×1920 row; the black runs are all designed. The editor's 100 % crops of the last frame of every LTX move show stable faces and identity, a clean cat and clean backgrounds (`analysis/ai_crops_v1/`). `reel-reviewer` is running.

## Round 4 — Review FAIL + director: "this is a slideshow" (2026-12-05)
- **`reel-reviewer` on v1: FAIL**, 22 findings (also running Opus 5.5, so a second gate on another model is due).
  - **Blockers:** drinks in #16, #31 and the dance-audience shot; a bong in #2's background. All pulled; #12 too (a beer label on his forehead).
  - **Majors:** 24 fps LTX motion padded to 30 (every 5th frame repeated); the intro AI rushed in and drew the face; the hug AI invented V.'s hidden face; the tiara's held frame was a motion smear; music cut to silence under the end cards (the sidechain key ended with the voice); cuts mid-word; the story-screenshot UI; upscaled prints; grade outliers.
- **Director (mid-fix):** "It looks again like a slideshow with a voiceover … I want proper 2 minutes of AI video … every photo should be referenced to create a scene around it, complete AI scene on the same characters in the photo."
- **New route: every photo becomes a full-frame AI scene** (`tools/scenes.py`, LTX-2.3 local, 1280×704, 24 fps):
  - the photo is cropped 16:9 around its people and pinned as frame 0. Small WhatsApp photos are a 0.85 guide instead, so the model redraws detail;
  - the same image is a 0.5 guide at the last frame, to hold identity;
  - 23 scenes, 73 s of picture, about 10 min each.
  - **Test #4: a real-looking 4 s scene with the faces held** (sent to the director). The batch started 02:04 (`renders/ai/scenes/run_all.sh`, about 3½ h).
- **`tools/build_reel.py` v2:**
  - 24 fps, 2:1 picture (1920×960), `scene` shots full frame;
  - real clips (#26, #27, #29) vertical over a blurred fill;
  - a double exposure between two full scenes at the turn (s01 → s46);
  - cuts snapped to clause onsets (word timings `audio/vo/v2/finished/asr_words/`);
  - voice bus padded so the music returns under the end cards;
  - stand-up line with the score out;
  - primary measured once per shot.

  The print version is kept as `tools/build_reel_v1_prints.py`.
- **Next:** batch done → build v2 → own checks (full-size AI frames, words, drinks) → second review gate on a different model → phone copy to the director.

## Round 4b — director on the test scene (2026-12-05)
- "What is enhancement AI in this?" Honest answer: almost none. Measured 0.22/255 change per frame, because pinning the photo at both ends made the model sit still. The batch was stopped 4 min in.
- "Making them feel more snugly … moving, snuggling each other, turning around … getting into a cozier place. Like, enhance the video, not little glimpses and pieces."
- **v2b scenes:**
  - 17 continuous scenes, mostly 4–5 s (dropped as glimpses: s10, s13, s45, s37, s33, s09);
  - the photo stays as frame 0, with no end anchor;
  - every prompt has a camera move and a full action arc;
  - s04 rewritten as the snuggle (they nuzzle closer, turn their heads to each other, settle into a cosier position);
  - s04 renders first, for the director to see.
- `tools/build_reel.py` PLAN follows (one scene per line in most chapters; the chapter-one year card now 2017, matching #3's stamp).
- **s04 v2b rendered 02:21** (12.5 min, 121 frames): **7.56/255 change per frame**, against 0.22 anchored. They nuzzle closer, an arm drapes across, the heads turn to each other, faces held. In the last ~1.3 s their faces press nearly nose to nose: the editor proposed trimming at about 3.5 s for a family screen. **Director: "Keep it full"** (2026-12-05): s04 plays all 5.04 s. The other 16 scenes are rendering. At 03:23, 5 of 17 were done at 12–17 min each (memory pressure), ETA about 05:40. Offered Kling (Higgsfield) for the last 12, about 30 min and about 100 credits with the photos uploaded; **director: "Keep local LTX"**.

## Round 5 — v2: full-frame AI scenes (2026-12-05)
- **Scene batch v2b** finished 05:26: 17 scenes, all rc=0, 8–17 min each (swap 15–17 GB throughout).
- **Editor's checks** (every scene at full size; start, middle, end and every head turn; `renders/ai/scenes/check/`):
  - **Kept, full length:** s41, s01, s03, s28, s14, s47, s20, s05, s42, s07, s43, s40, s04.
  - **s36:** cut at 3.2 s (the beard comes off and a new face is drawn).
  - **s46:** the camera rotated 90° and melted the left friend after 0.6 s → retake s46b, static camera, seed 11: clean.
  - **s34:** the lift turned the friend from the rock and drew his hidden face after 1.0 s → retake s34b, no lift, seed 11: his face stays on the rock.
  - **s23:** his face was half behind his hand in the photo, and the AI shows it whole from 0.5 s. It looks plausibly him; the director judges.
  - **s40:** turns from a 3/4 profile to the camera (extrapolated, plausible); a cartoon face in the projected wall art at about 1.75 s reads as part of the art.
  - **s07:** faces drift slightly after 1.5 s but stay recognisable.
- **Build** (`tools/build_reel.py --name shadi_v2`, 5 min 39 s; turn2/turn3 rebuilt with `--only` after the retakes, 29 s): 1:49.6.
- **QA:**
  - `verify_render`: only the expected FAILs (1080×1920 row; designed black runs). Frozen: designed cards, plus three short last-frame holds (s03 0.54 s, s14 0.6 s, s46b 0.6 s where the dedupe drops its near-identical last frames).
  - Audio: music present under the end cards (−17 dB RMS), fades over the last 2 s.
  - `caption_lint`: 1 FAIL, the credits card (29 words in 4.2 s). The 13 disclosure words read at 3.1/s; the rest is the CC BY attribution line, small print kept so the film stays under 1:50 → accepted, logged.
  - Sheets `analysis/watch_v2/`.
- **Review gate 2** (`reel-reviewer` on Sonnet, a different model from the editor) on v2: **FAIL**, 16 findings.
  - **Blocker:** a wine glass at the edge of #26's friends shot. Cause: v2's clip path dropped the `crop` argument (a build bug), so no clip was cropped.
  - **Majors:** s07 faces drift on the push-in; s23 invents the face his hand hid; s40 grows a cartoon face in the wall art; real clips are tiny windows on a muddy fill (the stand-up about 80 px wide).
  - **Minors:**
    - s03 freezes on a blurred face;
    - s04 reads as a near-kiss (the director already chose "Keep it full");
    - s05 and s42 opening smears;
    - s36 ends on a smeared hat;
    - s14 hand warp;
    - s34b is the stillest scene;
    - the sash is gibberish;
    - the title hit;
    - the small tagline and credits;
    - a Buddha painting behind the stand-up.

## Round 6 — v3: gate-2 fixes (2026-12-05)
- **Retakes v3** (seed 11, 06:07–06:29):
  - **s07b:** static camera, photo pinned; faces hold to 2.1 s, then the camera lunges, so it's cut at 2.1 s.
  - **s23b:** his face stays behind his hand, cut at 4.1 s before it shows.
  - **s40b:** "no faces in the artwork"; clean.
- **`tools/build_reel.py`** (v2 kept as `tools/build_reel_v2.py`):
  - clips: the crop is passed through; windows `card_h` 0.92–0.96 of the picture height; the fill brightened from 0.46 to 0.62;
  - the stand-up is waist-up (`PERF`, 691×960 at 1:1, the painting out); #26's friends cropped to `(0.25, 0.2, 1, 0.75)` (glass out, checked on every frame);
  - `lead_s`, a photo hold at a scene's start instead of a frozen blurred end: s03 0.6, s36 0.4, s07b 0.5, s23b 0.5;
  - s05 starts at 0.6 s and s42 at 0.5 s;
  - title tagline 30 → 40 px; credits 36 → 40 px, the music credit 24 → 30 px on two lines;
  - music A starts at 4.43 s in the track: the 4.83 s swell lands 0.4 s into the title and the 7.99 s swell on the intro (2.16 s was the strongest onset, but the title then sat on its decay).
- **Not changed:**
  - the Comedian's length: the 7.3 s is his real joke with its own audio;
  - s04: the director's call;
  - s14 hand warp: a trim would freeze 1.6 s;
  - s34b: the warm beat;
  - the sash: illegible at that size.
- **QA v3:**
  - `verify`: only the expected FAILs; frozen = the designed cards, the lead holds, the s46b settle and the s07b end hold (a clean grinning frame, checked);
  - −13.8 LUFS, −1.5 dBTP;
  - sheets `analysis/watch_v3/`;
  - caption_lint: the same credits exception.
- **Re-review (gate 2, Sonnet) on v3: PASS WITH FIXES.**
  - **FIXED:** the glass (checked on 6 frames), s07b, s23b, s40b, s03, s05/s42, s36.
  - **PARTLY:**
    - real clips: much bigger and accepted, still 15.5 s vertical;
    - the title swell: waveform only;
    - the credits: still small on a big screen.
  - **New minors:**
    - N1, the camera whip's green tail in #26's first 4 frames → cut in at 2.45 s, checked clean;
    - N2, s23b's 0.5 s photo hold → kept (it matches the photo).
  - #8 s04 stays the director's call.
- **Delivered:** `renders/exports/shadi_v3.mp4` (1:49.6, −13.8 LUFS, −1.5 dBTP); phone copy `renders/previews/shadi_v3_phone.mp4` (57.4 MB, 3.9 Mb/s).

## Round 7 — v4: director's notes on v3 (2026-12-05)
- **Notes (director, before approving v3):**
  1. "every time … the frame starts, it's like the video is starting from a still frame and then the frame is animated";
  2. "the transitions are not very accurate and it feels a little jumpy";
  3. line 20 rewritten in his own words: a cheeky last line with a swear word (text only in the git-ignored `audio/vo/v2/fix20_s7/vo_lines.json`). Asked bleep or full: **"Say it uncensored."**
- **Measured on v3** (motion per frame at 192×108, so the model's grain drops out; scratch scripts `scene_motion.py`, `export_motion.py`, `scene_heads.py`):
  - still starts: the `lead_s` photo holds (s03 14 f, s36 10 f, s23b 12 f, s07b 12 f) and s28's own 20-frame still head;
  - frozen ends where a slot outran its scene: s14 15 f, s46b 14 f, s07b 11 f, s04 4 f, s01/s42 3 f;
  - so 5 cuts went frozen → still (24.5, 34.8, 46.0, 82.7, 85.8 s): stop, cut, still, move;
  - the duplicate-frame filter (written for 30 fps LTX output) dropped 14 real frames from s46b and 2 from s40b: stutter;
  - LTX's 4-frame step cadence: every 4th frame moves about 2× (s03 2.0, s36 1.7);
  - the real clips went 30 → 24 fps by dropping every 5th frame: judder; their windows grew in whole-pixel steps.
- **Fixes in `tools/build_reel.py`** (v3 kept as `tools/build_reel_v3.py`):
  - every scene starts on its first moving frame (past frame 0, the photo itself, and any still head); no photo holds;
  - a scene shorter than its slot is slowed with motion-compensated in-betweens (ffmpeg `minterpolate` 4×, then picked), never frozen; the speed of each is in the build log;
  - no duplicate-frame filter; s03 and s36 picked at even motion to remove the cadence;
  - clips 30 → 24 by frame blending; windows at sub-pixel positions;
  - 8-frame dissolves scene to scene where no punchline needs the hard cut (s14→s36, s46b→s07b, s07b→s34b, s43→s41, s41→s40b); s01→s46b 1 s, both moving; the cut out of black into s01 is a 0.5 s fade; dips 8 frames each way;
  - hard cuts kept into the three drop-out punchlines and the real clips.
- **New ending:**
  - line 20 rendered in V.'s voice (seed 7 of 7/23/11: the only take with every word right), finished by `tools/vo_finish.py`, the pause before the last word lengthened by 0.28 s; the old take is in `audio/vo/v2/finished/_v3/`;
  - line 19 (the film quote) now plays over s41, the intro's arms-out pose, as a bookend; line 20 over s40b (he turns to camera and smiles);
  - score B cuts dead in the pause before the last word (a fourth drop-out), and the end card smash-cuts in on it; score B returns under the card.
- **Build v4:** 9 min. Scene speeds: s04 0.95, s28 0.92, s14 0.83, s36 0.86 (eq), s47 0.92, s23b 0.82, s42 0.81, s01 0.71, s46b 0.67 (near-still), s07b 0.86, s43 0.98, s41 0.77, s40b 0.88; the rest real speed.
- **QA v4, measured the same way as v3:**
  - still head / still tail: 0 frames on every scene (v3: up to 20 / 15);
  - no cut goes frozen → still;
  - 4-frame cadence ratio: 1.02–1.18 on every shot (v3: s03 2.07, s36 1.61, the stand-up clips 1.28–1.42);
  - in-between frames checked at 100 % on faces and hands (`analysis/motion_v4/`): clean; s01's waving hand reads as motion blur; the object by s42's glasses is a window latch in the scene itself;
  - `verify`: only the expected FAILs; frozen = the designed cards only; −13.8 LUFS, −1.5 dBTP; 111.25 s;
  - the ending in `mix.wav`: score dead at 101.7 s, a 0.5 s near-silent beat at 103.0, the last word ends on the end card's first frame (104.46 s), score back from 105.1.
- **Review gate (Sonnet), full-rate cut strips (`analysis/cuts_v4/`): PASS WITH FIXES.**
  - **FIXED:** the still starts and jumpy cuts (all five former frozen → still cuts land on moving frames; dissolves, the fade into s01 and the dips run unbroken); no v3 regressions.
  - **Fixed after the gate:** (1) s40b cut off his eyes through the last line: the source has his eyes at its top edge, so the shot now crops from the top (`fy=0`) with no push (checked at 100.9, 102.1, 103.6, 104.3 s: eyes and smile in frame; the forehead stays cut, as in the source); (2) the s43 → s41 dissolve stacked two faces for 8 frames: now a hard cut on the line change.
  - **Not changed:** two single near-duplicate frames in the phone clips (56.2, 63.7 s), from the source's variable frame rate; no ghosting that reads wrong.
  - **Audience note:** line 20's swear word is the director's call.
- **Delivered:** `renders/exports/shadi_v4.mp4` (1:51.3, −13.8 LUFS, −1.5 dBTP); phone copy `renders/previews/shadi_v4_phone.mp4` (57.5 MB).
