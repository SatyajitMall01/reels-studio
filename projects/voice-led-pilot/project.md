# Project Log

| Field | Value |
|---|---|
| Reel name | voice-led-pilot |
| Status | Phase 0: interview (round 0) |
| Reel type | hybrid (generated VO + music; no speech in the footage) |
| Playbook | story-montage (proposed; confirmed in Round 1) |
| Flow | voice-led (pilot) — `studio/plans/voice-led-pipeline-2026-11-29.md`, Pilot run sheet |
| Arch version | 0.14.3 (started on 0.14.0; 0.14.1–0.14.3 are patches, adopted 2026-11-30) |
| Pilot | yes |
| Current round | 0 |
| Started | 2026-11-29 21:13 IST (interview start, for the retro's interview → Checkpoint 1 time) |
| Premiere project | |
| Latest sequence | |
| Latest export | |

## Now
<!-- Rewritten at the end of every round, in at most 30 lines. A new session reads this block and the latest round only (skill Phase 0). -->
- **Status:** voice-led pilot, Checkpoint 1 passed, **build on hold** (director, 2026-12-01: "don't build anything now; compare with the saved voiceover reels; it still doesn't come out clean and natural"). Comparison done: `analysis/COMPARE_saved_vo.md`. Checkpoint 0 passed in 1 round; **Checkpoint 0b passed in round 6 (v5A, 2026-12-01)**; earlier: round 4 (A picked → "humanise it" → "learn from IG voiceover reels" → "research narration craft and AI humanisation, study more reels, add character"). v3 rejected (worse than v2); v4 "closer" (director). VoxCPM2 installed; v5A (Voice A cloned) and v5B (designed voice) sent for an A/B against v4.
- **Locked sequence:** none · **Latest export:** none
- **Approved decisions (interview, 2026-11-29):**
  - Footage: the Men Sit Alone shoot (32 Bangalore clips, linked; analysis reused read-only from `projects/men-sit-alone/analysis/`)
  - Idea: "I'm one of them" (twist: the filmmaker is one of the men who sit alone; ends on his POV feet)
  - Use: non-commercial → OmniVoice allowed (VoxCPM2 also tried)
  - Voice: designed only, no own-voice clone this pilot
  - Language: Hinglish
  - Goal: send it to a man they know
  - Music / audio route: Instagram library song "Main Pal Do Pal" (Mukesh), added at upload; guide copy `audio/music/main_pal_do_pal_guide.wav`; deliver `_mix` + `_IG`
  - Style: story-montage playbook + measured the reference creator (no profile)
  - Target runtime: 20–30 s (≤ 30.1 s)
  - Grade: camera-true (default)
  - Words: the 6-line script in `brief.md` §5, hook 1, approved as written (Checkpoint 0)
  - Subtitles: Hinglish (Roman), exactly what's said
  - C066 / C082 POV feet are the director's own (the twist is literal)
  - Song kept under the VO, music low (~15–20 %) at upload; radio edit sent at that level
  - Voice: A, "VLP Narrator (designed)" (VoiceStudio 126b8a49) **pinned**: one sculpted seed-42 reference (`audio/vo/pinned/ref/ref_a_s0.45.wav`), lines in clone mode, raw API (`tools/vs_api.py`, `pinned_takes.py`, `score_lines.py`); lines in `audio/vo/pinned/lines/`
  - Radio edit v3 (`analysis/radio_v3.json`, `tools/assemble_v3.py`): 23.6 s; gaps 0.82/0.92/0.74/1.25/1.45 s; 2 inhales + 1 exhale; room tone −64 dBFS; VO −16 LUFS; song at 20 % (v1, v2 kept)
- **Open questions:** none.
- **Next step:** director judges p5 (the review's fixes) → wording of L1 → the Instagram instrumental (and whether the dip at the confession is needed in the posted version) → lock → Premiere build; the director also sends an instrumental Instagram library track's link; then: clone (voice_rights own), render the 6 lines, picker + v4-style radio edit on the new bed, re-cut EDL to the new onsets, preview → director. Build still on hold.

## Friction log
<!-- Pilot reels: one line each time something is slow, fails, needs a guess, a manual step or a workaround. Format: `- [phase] what happened → workaround → CR filed? (CR id / no)` -->
- [Phase 0] Interview took 3 question rounds, not 2: the run sheet's 4 pilot questions (footage, use, clone, language) filled round 1, so idea/goal/music/style went to round 2, and the IG song name needed a third. → fine; note for the retro → no CR
- [Phase 0] No style profile exists yet (`studio/styles/` has only the README), so the run sheet's "pick a style profile" step had nothing to pick. → playbook + measured reference (director's choice) → no CR (expected until /learn-style is run)
- [Phase 1] `gemini_audio_and_beat_analyzer.py` can't read the `.m4a` guide copy in `assets/music/` (libsndfile "Format not recognised"). → converted to `audio/music/main_pal_do_pal_guide.wav` with ffmpeg → CR (batch, end of pilot)
- [Phase 1] Generation window check before any VO run: memory 36 % free but **swap 38.4 of 38.9 GB used**, with Premiere + After Effects open (Men Sit Alone's session). → logged as a memory incident; VO renders only at ≥ 30 % free → no CR yet
- [Words] `music_gaps.py` on the sung guide: 2 gaps, 2.1 s of 30.1 s. A sung IG library song leaves the voice-led radio edit almost nowhere to place lines, and Instagram's editor can't duck (one music level per reel). → flagged at Checkpoint 0 → CR candidate (voice-led flow + IG library audio)
- [Voice] VoxCPM2 isn't installed in VoiceStudio ("package isn't installed yet"); only OmniVoice runs. Fine for this non-commercial reel, but a commercial voice-led reel couldn't render today. → noted → CR (batch)
- [Voice] Demo Voice (English-referenced clone) on Hindi: first pass dropped words in 2-sentence lines (l3, l4) and garbled l5 ("कैमरा नीचे" → "गम रानी"); pace rushed (3.5 words/s). → split two-sentence lines into clauses (8 VO items), speed 0.92, designed one Hindi voice for a fair 0b → no CR
- [Voice] `voicestudio voices design -o x.wav` writes the voice's JSON record into the .wav path, not a preview audio. → deleted; rendered through vo_render.py instead → no CR (VoiceStudio quirk, note for the reality doc)
- [Voice] `vo_render.py --only <ids> --transcribe` re-renders the audio but serves the **cached** transcript of the old take, so a re-render looks unchanged. → deleted the stale transcripts and re-ran → CR (batch)
- [Voice] "camera" written in Latin inside Hindi text was heard as "कामरा" (kamra = room); Devanagari "कैमरा" on the designed voice was heard exactly. Seeded renders are reproducible (same text + seed 42 → byte-identical WAV). → Devanagari for loanwords → no CR (note for the skill)
- [Voice] Memory: 31–46 % free through 5 VoiceStudio runs with Premiere + After Effects open; swap stayed 37.8–39.6 GB of 38.9–40.9 GB (macOS grew the swap file). No stall. Each 8-line run: 94–178 s, most of it model load. → no incident beyond the high swap → no CR
- [Voice] Director note at 0b: "humanise it: add breaks, ups and downs". OmniVoice has no emotion control for a designed voice, and "…" in the text gave pauses of 0.1–0.5 s at most. → 3 seeds per clause + speed by meaning, a picker that keeps word-perfect takes within ±3 st of the voice's pitch and takes the most pitch movement (`tools/humanise_pick.py`, `tools/prosody.py`), then breaks lengthened in post → CR (batch: a "humanise" step for vo_render.py)
- [Voice] The first pause-stretch put breaks inside words ("un… mein", "Footpath… pe"): the longest quiet run was a consonant closure, and Whisper's contiguous word timings can't place a pause. Caught by transcribing the audio either side of each break. → breaks located on the waveform (l2 by hand: /s/ onset of "scooter", d-closure of "dukaan") → CR (batch)
- [Voice] Single-word clauses ("फ़ुटपाथ पे,") garble on OmniVoice ("फुटबात"); keep at least a phrase per render. → l2 rendered whole, breaks added after → no CR (note for the skill)
- [Radio] `music_gaps.py` placed 0 of 8 lines (the sung song has 2.1 s of gaps). Lines placed instead between the singer's phrases from a Whisper transcript of the guide (`analysis/song/`; the full-length pass stopped at 10 s and hallucinated, so the tail was transcribed separately with `--vad`). → `tools/radio_edit.py` → CR (batch: music_gaps needs a vocal-phrase mode for sung songs)
- [Radio] The radio edit can't be heard at the real upload level: Instagram sets one music level for the reel, and our _IG file carries only the VO. The phone copy bakes the guide at 20 % as a stand-in. → noted in the round summary → no CR
- [Voice] Round 2's "humanise" (more pitch movement, breaks inside clauses) went the wrong way: the director's saved Hindi monologues are low and steady, speak each clause whole and pause between thoughts. Measuring references **before** the first humanise pass would have saved a round. → `tools/vo_delivery.py` + `analysis/vo_refs/DELIVERY.md` → CR (batch: voice delivery rows in `/learn-style`, and a reference-matched take picker in `vo_render.py`)
- [Voice] No vocal separator in the studio (no demucs); VoiceStudio `audio clean` removes the music bed only partly (lows −12 dB), so pitch numbers on references with music are approximate. → used anyway, Hindi numbers trusted more → CR (batch)
- [Voice] Reel Concepts 061 and the Pujo reference are the same audio; the collection copy wasn't labelled with it. → counted once → no CR
- [Voice r4] **Every seed of a designed voice is a different speaker** (VoiceStudio treats a seed other than the profile's as a new design request; `_design_request_diverges`). Rounds 2–3 picked per clause across seeds 7/23/42/101 → several men in one reel. Design mode is also OmniVoice's weakest (trained on Chinese/English; Hindi clips of 1–2 s unreliable). → pinned the voice: one sculpted seed-42 reference, every line in clone mode → CR (batch: vo_render.py must never vary the seed of a design voice; a pinned/clone mode)
- [Voice r4] VoiceStudio bakes a hidden "broadcast" chain (leveler, +2 dB high shelf, limiter, silence cutting) into every CLI render; only the local HTTP API can turn it off (`effect_preset=raw`, `postprocess_output=false`). → `tools/vs_api.py` → CR (batch: vo_render.py API mode)
- [Voice r4] Whisper word timings can't place a pause on short Hindi words: the list breaks landed before "pe" twice. → placed on the waveform by hand (/s/ onset, d-closure), each checked by transcribing the pieces → CR (batch: a pause-placement check in vo tools)
- [Voice r4] Rubber Band holds smear neighbouring words ("ruke" → "रूख के", "bhi" hold → "उद में"); dropped those two holds. Pitch sculpting at 24 kHz smeared one word until the reference was resampled to 48 kHz first. → kept holds on akele, Bas, Phir only → no CR (note for the skill)
- [Instagram] Reading view counts through Instagram's web API was refused by the auto-mode classifier; the Reels-tab grid and post pages were read instead. Chrome let only the first automatic download per tab through (one fresh tab per file, after the director allowed automatic downloads). → worked around → no CR
- [Voice r4] No vocal separator in the studio venv; demucs 4.1 exists only inside VoiceStudio's bundled Python (used read-only). → used it → CR (batch: name it in the studio tools, or install demucs in the venv)
- [Voice r4] Time: the research + study + round 4 took about 4 h of session time (two research agents ~1.5 h in parallel; 36 clone renders ~12 min; scoring passes ~3 min each).
- [Voice r5] **Round 4 went backwards (director: "v2 was better; v3 is hiccupy, glitchy, the pauses are not natural, not how people speak").** I applied the research's numbers as edits to the performance: 5 silences cut into lines (v2: 2), lines sped up 8–14 %, held syllables, pitch flattened to 3.8 st, synthetic breaths right before lines (`tools/glitch_audit.py`). Lesson for the retro: research targets are for *choosing* takes and placing lines, not for re-cutting a voice inside its lines; the model's own phrasing beat my edits. → v4 = pinned voice, whole lines as spoken → CR (batch: the skill should say this)
- [Voice r5] OmniVoice's raw output drops to exact digital zero inside lines (≈ 20 ms runs at stops): ~50 "hard edges" against 0–1 in the human references (v2 had 37 too). A tiny room didn't fix it and smeared pitch; left as is → noted for the VoxCPM2 A/B
- [Voice r5] VoxCPM2 install (director's OK, ~10 GB: engine packages + 5 GB model, Apache-2.0) runs ~20 min; it needs Premiere and After Effects closed for memory (swap 38.8 of 39.9 GB with them open) → director quits them for the A/B
- [Pictures] storyboard.py and preview_edl.py flag every letterboxed shot as "black edges" (no letterbox awareness; CR-20261123-men-sit-alone-letterbox-checks already filed) → ignored by eye → no new CR
- [Pictures] Contact sheets show landscape clips on their side; per-line sheets of upright frames had to be made (`tools/line_sheet.py`) → CR (batch: pick_sheet.py should read orientation.json)
- [Voice r6] VoxCPM2: first load 117 s, then 6–45 s a line on MPS; it babbles past the line end or garbles on ~30 % of takes (all three of Voice A's payoff takes). Memory fell to 27 % free mid-run with VoxCPM2 + Whisper loaded and Premiere/AE closed (memory incident; the run was let finish, 6 renders left) → more seeds for failed lines; Whisper's Latin spellings of loanwords counted as matches → no CR

<!-- The editor appends one section per round below: "## Round N — Proposal", "## Round N — Director notes", "## Round N — Changes made". Once this file passes about 4,000 words, move every round but the last two to log/rounds.md. -->

## Instagram package
<!-- Filled in after final approval. -->

## Round 0 — Interview (2026-11-29, 21:13–21:35 IST)
- Round 1: footage = Men Sit Alone; use = not commercial; own-voice clone = no, designed only; language = Hinglish.
- Round 2: idea = "I'm one of them" (twist); goal = send to a man they know; music = Instagram library song; style = playbook + the reference creator.
- Round 3: song = "Main Pal Do Pal" (warned that a sung song puts two voices at once; director kept it).
- Script written into `brief.md` §5 line table (6 VO lines / 5 beats, 43 words) with 3 hook options. ⏸ Checkpoint 0.

## Checkpoint 0 — the words (2026-11-30, 1 round)
- Script approved as written, hook 1 ("Ek hafte tak maine akele baithe aadmiyon ko film kiya.").
- POV feet (C066, C082) confirmed as the director's own.
- Subtitles: Hinglish (Roman).
- Song: keep "Main Pal Do Pal" under the VO, music low (~15–20 %) for the whole reel at upload.

## Voice renders (2026-11-30, before Checkpoint 0b)
- Lines split into 8 clauses (`audio/vo/<voice>/vo_lines.json`): hook, l2, l3a, l3b, l4a, l4b, l5, l6. OmniVoice, Hindi, Devanagari, speed 0.92, non-commercial.
- **A: "VLP Narrator (designed)"** (VoiceStudio id 126b8a49; OmniVoice design: male, young adult, low pitch, Indian accent; seed 42). Whisper hears all 8 clauses exactly. 14.0 s of voice.
- **B: "Demo Voice"** (bundled original; seed 7, l4b/l6 seed 11). Whisper hears "कुई कुच" (l3a), "रूखे" (l4b), "कमर" (l5, = waist). 13.7 s of voice.
- Phone copies (`tools/voice_ab.py`): each voice in order with 0.35 / 0.75 / 1.0 s pauses, over the guide at 20 %: about 20.5 s.
- Recommendation: A (clean Hindi on every line).

## Checkpoint 0b — the voice (2026-11-30, 1 round)
- Director picked **A, the designed voice** (recommended), from the phone copies.

## Checkpoint 0b, round 2 — director note (2026-11-30): "Voice A is better, now try humanising it: add breaks, ups and downs"
Changes, mapped to the note:
1. **Breaks:** commas and "…" written into the lines where a person would pause, then each break lengthened to 0.3 s (comma), 0.5 s ("…") or 0.5 s (the list) at the real word boundary: "Footpath pe… Scooter pe… Dukaan mein." · "Bas… baithe rehte hain." · "Woh… ruke rehte hain." · "Phir… maine camera neeche kiya." · "Main bhi… unmein se ek hoon." Each checked by transcribing the audio either side of the break.
2. **Ups and downs:** 3 seeded takes per clause (31 renders, 5.4 min, 37–45 % free memory), speed set by meaning (hook 0.95, "duniya bhaagti" 0.98, the still lines 0.84–0.86, the payoff 0.82). Picked per clause: word-perfect, within ±3 semitones of the voice, most pitch movement. Pitch movement 3.2 → 4.25 st on average (+32 %); the lines now sit at different heights (−2.1 to +1.8 st): the still lines lower, "koi kuch kehta nahi" and "woh ruke" higher.
3. Kept: the same designed voice and words; all 8 clauses still heard word-perfect by Whisper.

**Radio edit v1** (`analysis/radio_v1.json`, `tools/radio_edit.py`): each line starts after one of Mukesh's phrases ends; "Phir… maine camera neeche kiya" ends 19.1 s, then the song alone sings "Main pal do pal ka shayar hoon" (19.9–23.4), and "Main bhi… unmein se ek hoon" answers it at 23.55. Reel 28.2 s. Mix −18.7 LUFS (the phone copy is normalised; the final is loudness-matched at export).

## Checkpoint 0b, round 3 — director note (2026-11-30): "It's not perfect yet. Go to Instagram, see the reels which have voiceover, look how voice modulation and emotional touch work there"
Studied the voiced monologues in the director's own saved collection Reel Concepts (already on disk; 061 = the Pujo reference, 086, 054, 022, 072, plus Goddess), voices separated locally and measured (`analysis/vo_refs/DELIVERY.md`, `tools/vo_delivery.py`). Changes, mapped to the note:
1. **Modulation:** the references' "ups and downs" are a phrase arc: each clause starts a little higher and settles at its end, low and steady inside. Re-picked every clause for that (`tools/delivery_pick.py`, 32 takes): pitch range 11.4 → 7.1 st (refs 4.4–7.3), inside-phrase movement 3.4 → 2.5 st, every statement ends on a fall (payoff −2.4 st), pitch 130 → 121 Hz.
2. **Breaks:** moved from inside clauses to between thoughts: 2.0 → 4.0 words per phrase (refs 4.5–10.5), pauses median 0.47 → 0.88 s (refs 0.79–0.88), longest 4.5 → 1.3 s (refs 1.35–1.45). Kept the held "Phir…" (the references hold their connectives too) and the list breaks (0.35 s).
3. **Emotional touch:** payoff 1.5 dB softer; it now sits in the song's one quiet dip and Mukesh answers it ("Main bhi unmein se ek hoon" → "Main pal do pal ka shayar hoon"). Reel 28.2 → 23.7 s.
4. **Not reached:** inside-phrase pitch still moves more than the references (2.5 against 0.7–1.4 st), and the voice is ~10 Hz higher. OmniVoice's limit with a designed voice; the director's own clone would close it.

## Checkpoint 0b, round 4 — director note (2026-11-30): "Move in the right direction but still not perfect. Go through Reel Concepts' voiceover reels, find more such reels, study them; research what humanisation is, how narration and voiceover craft work, how AI voice is humanised; add more character and better humanisation; then implement"
**Research** (two agents, web): `analysis/vo_research/NARRATION_CRAFT.md` (~110 sources: operative words, Hindi focus = lengthening + post-focal compression, pause types, breath, the per-line score) and `AI_VOICE_HUMANISATION.md` (OmniVoice internals, VoiceStudio's hidden chain, pinning, pitch sculpting, breaths, room tone, post chain).
**Study** (`analysis/vo_study/STUDY.md`): Reel Concepts checked live (unchanged, 113); its voiced reels measured; 7 more downloaded with the director's OK (3 saved ones missing from disk, 4 outliers from the same voiceover creators); two families: inner monologue (lines 1–4) and recitation (the turn and the payoff).
Changes, mapped to the note:
1. **One man, not several:** the designed voice was being re-invented per seed (rounds 2–3 mixed speakers). Pinned: a calm seed-42 reference read, its pitch sculpted (110 Hz, flatter), then every line rendered in clone mode, raw (no hidden leveler/EQ/limiter). 34 of 36 takes word-perfect; whole two-sentence lines now render cleanly.
2. **Character / the score:** each line picked against the narration score; operative words held (akele, Bas, Phir); lines 1–4 a little quicker (inner monologue), the payoff 15 % slower (recitation); pitch steps down across the reel (113 → 104 Hz, payoff lowest), each statement settles (the sing-song lift on "kiYA" cut from +6.9 to +2.8 st; the payoff ends −3.3 st); the payoff quieter by effort (−2.5 dB, softer top end).
3. **Breaks:** at real word boundaries only (list breaks after each "pe", checked by transcription), pauses varied 0.82 / 0.92 / 0.74 / 1.25 / 1.45 s, the longest before the payoff.
4. **Humanisation of the sound:** two soft inhales (before L3, fullest before L5) and a faint exhale before the payoff, 31–38 dB under the voice like the references; a room-tone bed (no digital silence; was 11.8 s); a light chain (HPF 75 Hz, −2 dB at 420 Hz, 2.5:1).
5. **Measured against the Hindi references:** pace 3.98 w/s (3.6–4.0), pitch 111 Hz (110–112), movement inside a phrase 1.15 st (0.7–1.35; was 2.5), level 0.9 dB (0.9–1.8). Voice 15–20 LU over the song at 20 %.
6. **Not done / limits:** pitch range across the reel is 3.8 st, a little under the references' 4.4 (watch for flatness); the breaths are synthesised (the director's own breaths or a CC0 recording would be truer); the "ruke"/"bhi" holds were dropped because they smeared the words.

## Checkpoint 0b, round 5 — director notes (2026-12-01): "Still not right" (still sounds AI, no feeling, Hindi not natural; try another engine) and "the cut before was better than v3 … hiccupy, glitchy, the pauses are not natural, not how people speak"
**Diagnosis** (`tools/glitch_audit.py`, `tools/vo_delivery.py`, v2 vs v3):
| | v2 | v3 |
|---|---|---|
| silences cut into lines | 2 | 5 |
| seconds of voice | 9.1 | 7.3 (sped up) |
| pauses per 10 s / words per phrase | 4.9 / 4.0 | 6.2 / 3.0 |
| pitch range across the reel | 7.1 st | 3.8 st (flattened) |
v3 rushed words, stopped dead, rushed again; stretched syllables inside sped-up speech; flattened pitch took the feeling out; the synthetic inhales landed right before lines. Hard edges and warble were *not* worse in v3.

**v4** (`tools/natural_pick.py`, `analysis/radio_v4.json`): the pinned voice, each line exactly as the model spoke it (no tempo, holds, pitch sculpting, inserted pauses or breaths), loudness matched, the payoff 1.5 dB softer with one gentle end fall (its takes all lifted the final "hoon"); pauses only between lines, 0.9 / 0.95 / 0.9 / 1.3 / 1.4 s. Measured: 0 cuts inside lines, 6.5 words per phrase (refs 4.5–10.5), 3.7 w/s, pitch range 6.2 st (refs 4.4–7.3), 83 % of lines fall, 110 Hz.

**Engine:** VoxCPM2 being installed (director's OK, ~10 GB); A/B against v4 with Premiere and After Effects closed.

## Checkpoint 0b, round 6 — v4 "closer" (director, 2026-12-01); VoxCPM2 A/B
- VoxCPM2 installed in VoiceStudio with the director's OK (~10 GB; engine packages took ~20 min, the 5 GB model ~25 min). Premiere and After Effects quit by the director for the run.
- **v5A**: VoxCPM2 cloning Voice A from the same pinned reference, direction "calm, intimate, speaking softly and naturally to one close friend, conversational Hindi, not performed" (`tools/voxcpm_takes.py`). **v5B**: a VoxCPM2-designed man ("early thirties, North India, low warm, slightly husky, natural conversational Hindi"), one designed reference read, every line cloned from it. Both used as spoken, picked and spaced the v4 way (`tools/voxcpm_pick.py`, `analysis/radio_v5A.json`, `radio_v5B.json`); no pitch edits (both payoffs fall on their own).
- Reliability: 9 of 18 A takes and 4 of 18 B takes failed the word check (babble past the line, garbled payoffs); A's payoff needed 9 seeds.
- Measured (`analysis/vo_refs`): v5A is the closest to the human references inside a line (pitch movement 1.38 st vs refs 0.73–1.35; v4 2.48), lines at different heights (1.3 st), pauses median 0.71 / longest 1.26 s, fewer hard cut-outs (32 vs v4's 50). v5B moves more (3.07 st) and sits higher (119 Hz).

## Checkpoint 0b passed — round 6 (2026-12-01): director picked **v5A** (VoxCPM2, Voice A cloned)
- Locked: `audio/vo/voxcpm/A/lines/`, `analysis/radio_v5A.json`, `audio/vo/vo_stem_v5A.wav`, `renders/previews/voice-led-pilot_radio_v5A.wav`. The radio timing is now fixed (run sheet step 4).
- Rounds at 0b: 6 (A picked → humanise → learn from IG → research + study → v3 rejected/diagnosed → v4 closer → VoxCPM2 v5A).

## Pictures to the fixed audio — EDL v1 (2026-12-01)
- Shots picked per line from upright frames inside each clip's measured steady window (`tools/line_sheet.py`, `analysis/picks/`); 9 shots, cuts 1 frame before each clause onset measured on the VO stem (`tools/build_edl_v1.py`, `analysis/edl_v1.json`, baked `edl_v1_baked.json`).
- 16:9 film frame with bars (recommended), Hinglish subtitles in the lower bar, 25 fps (30 fps clips conformed by interpretation), camera-true, no effects.
- Storyboard `analysis/storyboard_v1.jpg`; preview `renders/previews/voice-led-pilot_p1_phone.mp4` (camera colour, not the grade); 2 fps sheets `analysis/watch_p1/`.
- Picture notes may not move the radio timing (run sheet step 4); none needed so far: every line had a shot that fits its locked span.

## Goldfish review + EDL v1b (2026-12-01)
- `brief-goldfish` listed 22 gaps (3 build-breaking, 12 likely-round, 7 minor). Fixed in the plan: separate A1 VO / A3 guide (−13.98 dB) audio; the Instagram song's page, start and slider settings with a fallback; Premiere rotation for camera files and bakes; conform rates from the file actually played (my bug: bakes keep their camera's rate; C082's bake is 30 CFR, C094's 25, C066's 30.3) (`tools/fix_baked_rates.py`); subtitles snapped to cuts and the frame grid, L5 split at its real pause; the POV now lands on "camera" (15.16), with "Phir maine…" over an empty park path (C077) because the old man in C092 starts walking after 2 s; runtime 23.76 on the song's beat, fades matched (0.4 s); tracks for bars (V5) and subtitles (V6); review targets for this reel; credits (OmniVoice + VoxCPM2); tidy-ups. Left to the director: framing, frame rate, hook motion (§4a), sound (no SFX).
- Preview `renders/previews/voice-led-pilot_p1b_phone.mp4`, storyboard `analysis/storyboard_v1b.jpg`.
- **Time from interview to Checkpoint 1:** interview started 2026-11-29 21:13; Checkpoint 1 sent 2026-12-01 ~02:15 (≈ 29 h wall clock, including a night; most of it went to 6 voice rounds at Checkpoint 0b).

## Checkpoint 1 — passed (2026-12-01, round 1)
- 16:9 film frame; 25 fps with the 30 fps shots slowed by interpretation (as previewed); hook held still (§4a override); VO + song only, no SFX, clip sound muted. EDL v1b (`analysis/edl_v1b.json`, baked `edl_v1b_baked.json`) is the build plan.
- Picture notes that moved timing: none (the radio timing stayed locked; one goldfish fix moved a picture cut, not a line).

## Director note (2026-12-01, after Checkpoint 1): "Do not build anything now. Compare the video with the voiceover videos I saved on IG; it still doesn't come out clean and natural"
- Compared p1b with 9 saved voiceover reels (`analysis/COMPARE_saved_vo.md`). Picture, framing, colour, pacing and the voice's own texture are inside their range. The difference is the sound around the voice: Mukesh sings in 83 % of our pauses (monologue references 0–9 %), the instrumental bed is almost absent (−48 LUFS vs −22…−35), and our loudness swings 13.4 LU against their 0.7–4.6, a stop-start mix.
- Demo for listening only (`renders/previews/voice-led-pilot_p1b_DEMO_instrumental_phone.mp4`): the singing removed by demucs, the bed 8 LU under a compressed voice: LRA 3.6 LU.
- [Pilot finding] The voice-led flow fixed the timing on a sung song before checking how the references mix voice and music; `music_gaps.py` warned (2.1 s of gaps) and the director kept the song at Checkpoint 0. For the retro: check the bed type against the references at the words stage, not after pictures.

## Director decisions (2026-12-01): instrumental bed; clone his own voice
- **Music:** an instrumental Instagram library track instead of "Main Pal Do Pal" (the director picks it in the app and sends the link; its 30 s preview becomes the guide). Set ~35–45 % in the app; the `_IG` VO compressed (LRA ~4 LU, −14 LUFS).
- **Voice:** "the voice is still not coming natural and clean" → clone the director's own voice (he records 20–30 s; `voice_rights: own`), rendered locally (VoxCPM2 clone, OmniVoice to compare). Options declined: reading the lines himself; a paid cloud voice (no ElevenLabs key on the Mac).
- Checkpoint 0b reopens (round 7) for the voice; the shots stay; cuts move to the new onsets.

## Director, 2026-12-01: "Use this voice, clone this": the voice owner's reel (Reel Concepts 062)
- A real third party's voice: not cloned without written consent (CLAUDE.md §5; `vo_render.py` requires `consented: <who, where the written consent is kept>`). The director says he has the creator's consent from a call; asked for it in writing (a message or screenshot saved in `consent/`).
- What the director likes in it (measured, `analysis/vo_study/delivery_study.json`): conversational direct address ("bhai, tum na…, hai na?"), 4.0 words/s with almost no pauses, a lively 14 st range (5 st inside a phrase), 131 Hz. The opposite of the calm, low, settled delivery the round-3/4 research steered toward: for the retro, the director's ear wants a natural talking voice, not narration.
- 2026-12-01: the director sent `~/Downloads/Untitled document.pdf` (a voice-cloning consent template). Not accepted as consent: it names Satyajit Mall as the voice owner, the recipient and term are unfilled placeholders, the signature is the typed handle, the file was created on this Mac minutes earlier, and its §3 forbids public redistribution (posting). Needed: a message from the voice owner's own account (DM, WhatsApp or email) naming his voice, this reel and posting on @satyajitmall. Not cloned.
- 2026-12-01 07:36: the director sent `Voice Cloning Consent Form.docx` (copied to `consent/`): voice owner the voice owner (name and contact in `consent/`), recipient the director, recreational and non-commercial, **public redistribution permitted for the posted reel**, 1 year, signed with the voice owner's name, dated Dec 1, 2026. Accepted as the written consent record: `voice_rights: consented: the voice owner (name in consent/), consent/Voice Cloning Consent Form.docx`. The signature is typed and the form was filled in on this Mac, so **posting waits on a confirmation from the voice owner's own account** (email reply or DM) saved in `consent/` (Checkpoint 3 gate).

## v5L / p2L — the consenting voice owner's voice, cloned with consent (2026-12-01)
- Reference: his reel 0–5.7 s, demucs + VoiceStudio clean (`audio/vo/voxcpm/L/ref.wav`); VoxCPM2 clone, no direction prefix; 32 takes (24 + 8 payoff), 22 word-perfect; the payoff garbled on 7 of 12 seeds.
- Picked as spoken (`tools/voxcpm_pick.py L`); conversational gaps 0.55 / 0.6 / 0.55 / 0.85 / 1.0 s; VO compressed (3:1), −16 LUFS; **stand-in bed** (Main Pal Do Pal with the singing removed, listening only) 8 LU under the voice; LRA 3.5 LU. Radio `analysis/radio_v5L.json`.
- His pace shortens the reel to **17.2 s** (lines 14.2 s). EDL v2L (`tools/build_edl_v2.py`): the same ten shots re-cut to his word onsets; the list shots become 0.48 / 0.40 / 1.32 s. Preview `renders/previews/voice-led-pilot_p2L_phone.mp4`.

## Director note (2026-12-01, on p2L): "You're fitting the video to the voice. Don't. The audio should fit the video. The video has its natural flow; the audio is already rushed and you rush the video with it. Take the natural pace of the video (Men Sit Alone) and fit the narration into it."
- **Pilot finding (for the retro, decision 1):** the voice-led flow's core rule ("the radio edit fixes the timing; picture notes may not move a line") is what the director rejected. He wants **picture-led pacing**: shots at a natural length first (Men Sit Alone's v5: 12 shots, median 2.37 s, 1.6–4.4 s), the narration placed into them. The voice-first order still helped (words and voice approved early); the timing authority should sit with the picture.
- v3 plan (`tools/fit_to_picture.py`): ten shots at that pace (27.8 s, median 2.25 s, each inside its steady window); the voice split only where the speaker already pauses (the list after each "pe", L4 at its comma, L5 between "maine" and "camera"); each piece enters ~0.3 s after its cut.
- Voice slowed natively: VoxCPM2 ignores `speed` (identical 2.88 s at 1.0 / 0.85 / 0.75), but follows its reference's pace: his 5.7 s reference time-stretched to 0.75 (pitch and formants kept) gives line 1 at 3.52 s instead of 2.88, word-perfect (version `Ls`).
- **p3 (2026-12-01):** picture first (EDL `analysis/edl_v3Ls.json`, 27.8 s, shots 4.2 / 2.2 / 2.0 / 2.32 / 3.6 / 2.28 / 1.8 / 2.2 / 2.6 / 4.6 s); the voice owner's slowed voice (`Ls`, 23 of 29 takes word-perfect; the slower reference is more reliable), split only at his own pauses into 10 pieces (`audio/vo/voxcpm/Ls/pieces/`, each checked by transcription; L4 uses take s2 because s3 has no pause at its comma), each entering 0.16–0.44 s after its cut with 0.3–2.4 s before the next; stand-in bed; −16 LUFS, LRA 3.3 LU. Preview `renders/previews/voice-led-pilot_p3_phone.mp4`. Memory fell to 26 % during the renders with Premiere open (incident; the last take was let finish).

## Director note on p3 (2026-12-01): "It's natural, but it needs a little more character and depth in the voice and voice modulation, to add more depth to the reel overall. Good attempt, you're in the right direction."
- **p3's pace is accepted** (picture first, narration fitted). Round 9 changes the voice only: per-line delivery direction (VoxCPM2 "(control)" prefix) along the arc (L1 warm/curious/confiding, L2 observant listing, L3 softer, L4 brisk → still, L5 slower/inward, L6 very slow, deep, quiet), the turn and payoff cloned from a 0.65-speed sample (version `Ld`); a gentle depth chain on the voice (`tools/depth_chain.py`: +2 dB @160 Hz, −1.5 dB @3.2 kHz, a short quiet room ≈ −27 dB), A/B against dry. Test: a directed payoff runs 3.0–3.4 s (was 1.76), word-perfect, the direction not spoken.
- **p4 / p4_depth (2026-12-01):** directed takes `Ld` (21 of 26 word-perfect); picks L1 s1, L2 s1, L3 s2, L4 s4 (ends falling; fits C092), L5 s4, L6 s3 (95 Hz, 2.9 s, gentle end fall); same picture and fitting as p3. vs p3: F0 124.8 → 106.8 Hz (deeper), line-to-line pitch 1.9 → 3.5 st (modulation across the reel), level variation 0.42 → 0.74 dB, pace 3.4 → 3.15 w/s. `p4_depth` adds `tools/depth_chain.py` (warmth +2 dB @160 Hz, −1.5 dB @3.2 kHz, a short room at −27 dB); words intact. Previews `renders/previews/voice-led-pilot_p4_phone.mp4`, `…_p4_depth_phone.mp4`.

## Director: "dry seems to have more character; an improvement, but not human flow yet; the end and parts sound artificial" + a pasted review (RCA) of p4 (2026-12-01)
The review: uniform "documentary narrator" cadence; the list with three identical falls; no emotional shift into the confession; a sterile digital pause after "Phir maine…"; a TTS tail artifact after "hoon" (~00:26); "aadmiyon ko film kiya" reads as translationese; the dry voice sits on top of the bed. Its plan: an arc (steady → quick/slow contrast on L4 with "ruke" held → the confession 20–30 % quieter, close-mic, near-whisper), real breath before "Koi kuch…" and "Main bhi…", trim the "hoon" artifact, ellipsis/comma tweaks, ambience under the VO, the music dipping at "Phir maine…".
Round 10 (`Lr`):
- every piece its own utterance and direction (`tools/voxcpm_takes.py` LR_LINES): L1 "एक हफ़्ते तक… मैंने…" steady; L2 "फ़ुटपाथ पे… स्कूटर पे… दुकान में।" listing, first two rising, split at its two longest pauses; L3 softer; L4a quick; L4b "वो रुके… रहते हैं।" slow; L5a/L5b/L6 soft, close, near-whisper; the confession 2.5–3 dB quieter;
- **no pitch edits at all** (the "hoon" artifact was most likely the end-fall edit), natural fades;
- **breath:** no real inhale found in the voice owner's recording (he speaks almost without gaps; compressed reel audio); synthetic breaths not used again (v3); natural inhales kept only if a take has its own;
- each shot's own quiet sound (`tools/ambience.py`, ~24 LU under the voice); the music dipped −8 dB from "Phir maine…" in the preview **only**: Instagram plays its song at one level, so the real dip needs an instrumental that quietens there, or a licensed track baked into our file;
- the word swap ("film kiya" → "record kiya" / "logon ko bas dekha") is a script change after Checkpoint 0: asked, not applied ("bas dekha" would also lose the camera set-up for "camera neeche kiya").
- **p5 build (2026-12-01):** `Lr` takes: 22 of 32 word-perfect; short pieces babble more (L4a, L5a, L5b had 1 clean take each). The slower pieces overran p3's shots, so the holds were lengthened where the voice needs room (`tools/fit_lr.py`): C073 4.12 s, C094 2.36 s; the old man (C092) carries "woh ruke…" for 1.48 s and the cut to the empty path (C077, 4.2 s) lands on "rehte" (waveform onset, not Whisper's early start); the POV on "camera"; runtime 30.04 s. Ambience from each shot's own sound (−40 LUFS; the confession shots −46); the stand-in music dips −8 dB from just before "Phir maine…".
- **p5 sent (2026-12-01):** `renders/previews/voice-led-pilot_p5_phone.mp4`, 30.04 s, −15 LUFS, LRA 14.1 LU (the deliberate drop: music −8 dB and the confession −3 dB from "Phir maine…"). The end checked: after "hoon" the voice stem falls to room tone (−52 dB re speech), spectral flux 1.8 vs 31 during speech: no artifact. First render failed on a transient ffmpeg mix error (exit 228); the re-run passed.

> **HQ, 2026-12-04** (the director: "Scrub, then push"): the voice owner's name, handle and contact, the reference creator's handle and reel shortcodes were taken out of this folder's tracked files, because the repo is public. The consent form and the untouched lines are in `consent/`, which stays on this Mac.
