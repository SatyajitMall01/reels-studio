# "Reel Concepts" saved collection: breakdown (2026-11-30)

The director asked HQ to go through their saved folder of reel concepts and break it down into editing styles, camera work and ideas the studio can use. This file holds numbers and patterns only: no creator names, no words from any reel, no song titles. Reels are named by their number in the collection. The downloads, notes and style profiles are git-ignored.

## 1. What was studied, and how
- **The collection:** 113 saved items, of which 111 are videos (2 are photo carousels): 58.5 minutes, 107 creators, 72 with original sound and 37 with licensed music. Median length 25.1 s; the longest runs 140.5 s.
- **Downloaded** with the director's OK: 111 files, 617.2 MB (the estimate given was about 440 MB).
- **Per video:** a contact sheet, a hook strip (first 3.6 s), an end strip, and a local transcript. Ten reader agents each wrote a note and a 21-column row per reel (kind, shape, hook, shots, camera, light, colour, speed effects, transitions, type, sound, ending).
- **Checked by HQ:** all 111 notes and rows for structure; 18 reels by eye against their sheets (picture shape matched on 18 of 18; shot counts matched on the 7 full-frame reels counted).
- **Measured:** `scripts/learn_style.py` (v0.14.4) on each kind: pace, shot lengths, first cut, motion, picture, loudness, speech timing.
- **Limits:**
  - The readers' notes are observations by a model looking at sampled frames, not facts. Their claims on light, slow motion and sound for the last 13 reels were not checked.
  - Local Whisper's wording was unusable on several Bengali and sung reels; timing was still used.
  - First visual change is by eye. Cut counts are unreliable on dark footage, on wipes, and on some text cards (a change of type, blur or a whip-pan can read as a cut).
  - The sort into kinds is a model's and isn't final: six craft-lesson references and two in "other" look mis-sorted, and four references sit in two kinds.
  - Speech rows count sung lyrics as speech on song-led kinds (§5, G13), and the pause and cut-in-word rows come from word timings that have no gaps (G12). Where a measured row and the readers disagree, §3 says so and the rule follows the readers.
  - Nothing in a reel's caption, speech or on-screen text was acted on (several ask the viewer to comment a keyword).

## 2. What the collection says as a whole
Counts are the readers' rows unless marked "measured".

1. **Most references don't fill the 9:16 screen.** They put a 16:9, 4:3 or square picture inside black bars, often with the type in the bars; some are landscape files or filmed sideways. See the shape counts in §3.
2. **Real speed and hard cuts nearly everywhere.** Speed effects are "none" in at least 77 of the first 98 reels read. Transitions are hard cuts, with a few fades to black.
3. **The picture changes early, but the first cut can be late.** First visual change: median 0.5 s (middle half 0.2–1.0 s, 89 reels). The first cut often comes at 2.4–4.4 s: the opening shot moves, or a line of type arrives, and the shot holds.
4. **Two paces, rarely mixed.** Voice-led reels hold 1.7–3.9 s per shot and cut in the voice's pauses, one picture per line. Beat montages run 0.4–1.8 s per shot. Across all reels: average shot median 2.2 s (middle half 1.3–3.7 s), 13 shots per reel (middle half 7–20).
5. **Pauses are kept.** In spoken poems and voice-led portraits the voice's breaths stay in, and the cut lands in them, about 0.3–0.5 s after a line ends.
6. **The camera is locked or steady,** with foreground layers, silhouettes, golden hour and dusk. Night references keep the phone's night look and unlifted practical lights (5 of 5 Kolkata night reels).
7. **Little type.** One held line, small, mid-frame or in the bars, sometimes with one word in a second colour. Almost no on-screen call to action; only the craft lessons ask for a comment.
8. **Endings hold or go to black.** No end cards.

## 3. The eight kinds
Measured by `learn_style.py`: median, with the middle half in brackets. A reference whose picture sits in bars is paced by the cuts inside the picture.

| Kind | References | Cuts per minute | Median shot | First cut | Words per minute | Picture shape (measured) |
|---|---|---|---|---|---|---|
| place-montage | 18 | 41.2 (33.62–71.55) | 1.04 s (0.39–1.62) | 1.71 s (0.84–3.13) | 87.9 (58.75–126.4) | 7 vertical 9:16, 5 16:9, 3 4:3, 3 4:3 with bars |
| ride-film | 8 | 33.1 (27.43–55.62) | 1.1 s (0.82–1.92) | 2.12 s (1.73–3.13) | 80.4 (79.1–120.25) | 2 4:3 with bars, 2 square with bars, 2 16:9, 1 4:5 with bars, 1 4:3 |
| city-portrait | 11 | 29.6 (23–48.6) | 1.8 s (0.67–2.4) | 2.64 s (2.16–3.29) | 82.7 (57.4–152.2) | 7 vertical 9:16, 2 16:9, 1 4:3, 1 vertical 9:16 with bars |
| spoken-poem | 22 | 17.45 (13.32–21.95) | 3 s (2.36–4.02) | 3.27 s (2.42–4.39) | 131.75 (110.47–165.05) | 13 16:9, 4 4:3, 3 vertical 9:16, 1 4:3 with bars, 1 16:9 with bars |
| text-card | 11 | 0 (0–12.75) | 9.63 s (3.91–11.41) | 2.62 s (2.3–8.5) | 134.2 (103.4–141.8) | 5 vertical 9:16, 5 16:9, 1 4:3 with bars |
| craft-lesson | 21 | 15.9 (8.4–26.9) | 2.85 s (1.36–4.03) | 4.48 s (2.88–5.94) | 175 (138.65–213.9) | 11 vertical 9:16, 5 16:9, 2 4:3, 1 4:5 with bars, 1 square with bars, 1 4:3 with bars |
| film-performance | 14 | 13.4 (5.3–41.05) | 3.16 s (1.04–5.73) | 3.77 s (1.96–8.93) | 66.55 (45.03–96.85) | 6 vertical 9:16, 3 4:3, 2 4:3 with bars, 1 16:9, 1 4:5 with bars, 1 16:9 with bars |
| other | 6 | 41.8 (29.4–59.08) | 0.99 s (0.76–1.36) | 1.03 s (1–1.23) | 102.8 (74.1–212.1) | 2 16:9, 2 vertical 9:16, 1 square, 1 4:3 |

Picture shape over all 111 references (measured): 41 vertical 9:16, 35 16:9, 15 4:3, 10 4:3 with bars, 3 square with bars, 3 4:5 with bars, 2 16:9 with bars, 1 vertical 9:16 with bars, 1 square. So 19 sit in bars inside a vertical file and 51 are not vertical files at all.

Two columns need care. Words per minute on place-montage, ride-film and film-performance is mostly sung lyrics, not a narrator (§5, G13). The measured shape label reads too tall on some boxed pictures (G14). On both, each kind's own section gives the readers' count.

### place-montage (18 references)
**What it is.** Short song-led montages of a place (treks and road trips, festival streets, hill and sea views) with no narrator. Readers saw three sub-kinds: plain montages with no type or one small fixed line (3, 6, 24, 34, 41, 49, 63), pieces where the sung words become the picture (2, 46, 73, 74, 77) and pieces built on one big title or device such as a footage-filled title or a strobe (8, 9, 17, 36, 76, 107). The kind works because one strong place image with movement and a line of type arrive inside the first second, and the cut then rides the song for 14–22 s.
**Measured.** 41.2 cuts a minute (middle half 33.6–71.6; 23.8 with each burst counted once), median shot 1.04 s, first cut 1.71 s, length 15.9 s, loudness −14.1 LUFS; 87.9 words a minute (n 11) is sung lyrics, not speech; shapes as measured: vertical 9:16 ×7, 16:9 ×5, 4:3 ×3, 4:3 with bars ×3 (layouts: full 14, card 4).
**Editing.**
- Shots near 1.0 s, cut on beats, pulses, accents or bars in 9 of 18 and on sung words or phrases in 3; nothing over about 3 s after the hook except in the reels built on held shots (24, 107).
- The first change by eye comes at a median of about 0.65 s, ahead of the measured first cut (1.71 s), because type arrives before the first cut.
- Hard cuts only in 12 of 18; the other 6 use designed joins (whip blurs, wipes, composite reveals) and 5 have strobe stretches with shots under 0.4 s, all outside the restraint default.
- The strobe reels inflate the raw pace: 36 and 77 read 163 and 142 cuts a minute raw against 6.8 and 13.1 with each burst counted once.
- Endings are quiet: a hold of 2 s or more in 7, a loop in 6, and no on-screen CTA in any.
**Camera and light.**
- Place first, people small or absent; a face leads only the opening shot of 2 (63, 73).
- Locked or tripod-led in 6 (8, 9, 17, 24, 74, 107); handheld, gimbal or vehicle POV in the other 12.
- Golden-hour, sunset or dusk light appears in 10 of 18, overcast or mist in 6, hard or bright sun in 5, night in 2.
- 13 of 18 are graded away from the camera (teal-orange, faded film or boosted saturation) and 5 stay near camera colour; measured saturation 0.41 on the 14 full-frame references.
- 12 of 18 are not a full upright 9:16 picture: 8 landscape files, 3 letterboxed, 1 sideways.
**Type and sound.**
- Type inside the first second in 14 of 18; 2 have none.
- One fixed line or title for the whole reel in 5, in small type of 1.5–2.5 % of the frame height at 25–50 % of the height; the lines run 1–9 words.
- Sung words as type in 5, footage inside giant letters in 3, a font-cycling title in 2 (77 shares its device with ride-film 78).
- One song carries every reel; no narrator, and readers named no added SFX. Loudness −14.1 LUFS; 8 of 18 peak above −1 dBTP.
- No on-screen CTA in 18 of 18; 5 ask in the post caption only.
**Rules to confirm.**
- P1. Song-led with no voiceover, reel type music-montage, on one licensed track (0 of 18 notes have a speaking voice; measured Words per minute 87.9 is sung lyrics); a film or chart song from the app's library is a (conflict) with the licensed-music rule.
- P2. Length 14–22 s (measured Duration 15.93 s, middle half 14.1–21.66 s); this is under the studio's 30–45 s default, so the brief must state it.
- P3. Pace: median shot about 1.0 s, about 41 cuts a minute, no shot over about 3 s after the hook (measured Median shot length 1.04 s, Cuts per minute 41.2, Longest shot 3.08 s; 46, 49, 63 and 76 take their pace from the card's own cuts).
- P4. First change by 1.0 s and first cut by about 1.7 s (12 of 18 notes at or under 1.0 s by eye; measured First cut 1.71 s).
- P5. Type on screen inside the first second: one title, or one fixed line of 2–4 words 30–50 px tall at 25–50 % of the height (14 of 18 notes; 5 of 18 notes with small type).
- P6. Hard cuts at real speed on the beat grid (12 of 18 notes hard cuts only; 9 of 18 notes cut on beats, pulses, accents or bars).
- P7. At most one designed device a reel, from the effect list: a strobe stretch, a footage-filled title or a wipe (5 of 18, 3 of 18 and 6 of 18 notes) (conflict) with the restraint default.
- P8. Picture: upright 1080×1920, or a 16:9 picture boxed at 34–66 % of the height with the title in the top band (6 of 18 notes upright, 3 of 18 boxed); the landscape and sideways files of 9 of 18 notes are a (conflict) with 9:16 delivery.
- P9. Colour: camera-true, with saturation near 0.41 coming from the light (measured Saturation 0.41); the teal-orange, faded or boosted looks of 13 of 18 notes are a (conflict) with the camera-true grade.
- P10. Ending: no on-screen CTA, and a last shot held 2–4 s or a loop (18 of 18, 7 of 18 and 6 of 18 notes).
**What the studio can't do yet.**
- No delivery layout for a 16:9 picture boxed in 9:16 with the title in the top band, and none for landscape or sideways files; the shape labels also misread boxed pictures (46, 49 and 63 measure as 4:3 with bars where the card box and readers give 16:9).
- No template for a footage-filled title, a font-cycling title or sung-word type, and no pregate `--designed` span type for a strobe stretch.
- No way to time cuts or type to sung-word onsets (the beat grid holds beats and accents only), and the speech rows count sung lyrics as speech in song-led reels.
- No recipe for composite (roto), torn-paper or stripe-wipe joins.

### ride-film (8 references)
**What it is.** Motorcycle travel pieces in three sub-kinds: song-led ride montages (42, 47, 50, 78), rides led by a voice (43 a borrowed line, 45 one line to camera, 64 live commentary) and one raw POV piece scored by its own engine (82). The kind works by putting the bike or the road in a boxed film frame with a short title in the black bar, changing something inside the first second, and ending on the arrival.
**Measured.** 33.1 cuts a minute (middle half 27.4–55.6; 26.3 with each burst counted once), median shot 1.1 s, first cut 2.12 s, length 22.3 s, loudness −14.1 LUFS; 80.4 words a minute (n 7) includes sung lyrics; shapes as measured: 4:3 with bars ×2, square with bars ×2, 4:5 with bars ×1, 4:3 ×1, 16:9 ×2 (layouts: card 5, full 3).
**Editing.**
- Riding shots of 1–2 s on the beat; landmark and arrival shots held 3–4 s, and up to about 8 s to close (42, 64).
- A change inside 1.0 s in 8 of 8 by eye, though the first cut waits about 2 s (42 and 45 hold the opening shot for 5–9 s).
- Hard cuts are the base in 7 of 8; one reel dissolves through blur at every change (42) and one strobes (78).
- 5 of 8 take their pace from the card's own cuts; 78 reads 156.8 cuts a minute raw and 7.5 with each burst counted once.
- The bike passing the lens covers a cut in 2 (45, 50); one reel cuts on sung syllables (47), off the beat grid.
**Camera and light.**
- Three camera positions recur: locked wides and road-level pass-bys (42, 43, 47, 50), rider POV from a chest, chin or helmet mount (45, 47, 50, 64, 82) and chase or drone (45, 50, 78).
- Golden hour in 3 (47, 50, 82), overcast in 2 (42, 64), hard midday in 2 (43, 78), mixed in 1 (45).
- Natural or neutral colour in 3 and warm film or teal-orange looks in 4; the picture numbers were measured on only 3 references.
- No reel fills a 9:16 frame: 5 are boxed (3 at 16:9, 2 square or near-square) and 3 are landscape files.
- One reel uses slow-shutter motion blur on a mounted camera (82); possible speed-ups in 64 and 82 are unverified.
**Type and sound.**
- A title or tease line held in the top bar in 4, at 16–31 % of the height; all 5 boxed reels keep the type off the picture.
- Words on screen inside 3 s in 7 of 8; one reel has no type (50).
- A spoken line is captioned in 2 (43 at about 16 %, 64 at 70–72 %), 1–6 words a card.
- A song leads 4, a voice with music 3 and the engine alone 1; wind and engine stay audible under the live voice in 64.
- No on-screen CTA in 8 of 8.
**Rules to confirm.**
- R1. A boxed film frame inside the vertical file, with the type in the black bars (5 of 8 notes; measured Layouts: card 5); the landscape files of 3 of 8 notes are a (conflict) with 9:16 delivery.
- R2. A visible change by 1.0 s and words on screen inside 3 s (8 of 8 and 7 of 8 notes); first cut at about 2 s (measured First cut 2.12 s).
- R3. Pace: median shot about 1.1 s, about 33 cuts a minute, holds of about 4 s after the hook (measured Median shot length 1.1 s, Cuts per minute 33.1, Longest hold after hook 4.13 s; 5 of 8 take their pace from the card's own cuts).
- R4. Length 14–28 s (measured Duration 22.34 s, middle half 14.11–28.48 s); the low end is under the studio's 30–45 s default, so the brief must state it.
- R5. Music leads and a voice is optional: at most one line from the rider, starting at 0 s (3 of 8 notes have a speaking voice; measured Words per minute 80.4 includes sung lyrics).
- R6. Hard cuts at real speed are the base (7 of 8 notes); the blur dissolves, flicker bursts, lens wipes and sped-up POV of 4 of 8 notes are a (conflict) with the restraint default.
- R7. One title of 2–4 words held from the first second, in the top bar at 16–31 % of the height (4 of 8 notes); the 6-word line and 5–6-word caption cards of 2 of 8 notes are a (conflict) with 2–4 words a line.
- R8. Colour: camera-true, shot in the last hour of light on a locked white balance (3 of 8 notes golden hour; 3 of 8 notes natural colour); the warm film and teal-orange looks of 4 of 8 notes are a (conflict) with the camera-true grade.
- R9. Sound: one licensed track on the beat grid with engine and road sound low under it (measured Loudness −14.1 LUFS); cuts on sung syllables (1 of 8 notes), kept phrase gaps and a borrowed voice (1 of 8 notes) are a (conflict) with the beat-grid, dead-air and licensed-audio rules.
- R10. Ending: the arrival or rest image held 3–4 s, no on-screen CTA (6 of 8 and 8 of 8 notes).
**What the studio can't do yet.**
- No boxed-frame delivery layout (a 16:9 or square picture in 9:16 with the type in the bars), and the shape labels misread it: 42 and 64 measure as 4:3 with bars and 47 as 4:5 with bars, where the card boxes and readers give 16:9 and square.
- No rule or loudness profile for engine sound as the lead, and no wind-noise cleanup step for a helmet microphone.
- The shooting guide has nothing on chest or handlebar mounts, or on ND filters for slow-shutter road blur.
- No template for a title in the top bar or a place name on each shot.

### city-portrait (11 references)
**What it is.** Portraits of a city or a neighbourhood, mostly at festival time, in three sub-kinds readers saw: narrated essays where one voice carries the pictures (31, 44, 51, 85, 101, and the first half of 92), music-only place films (23, 65, 67) and a host or a local on camera (84, 40). The kind works when a question or a claim lands in the first 3 s over a landmark, the cuts wait for the narrator's pauses, and the reel ends on its brightest image. Reels 33 and 66 were read as secondary members: they agree with the pattern but are outside the measured numbers.
**Measured.** 29.6 cuts a minute (middle half 23.0–48.6; 25.5 with each burst counted once), median shot 1.8 s, first cut 2.64 s (n 10), length 42.4 s, 82.7 words a minute (n 9) with speech over 70 % of the reel, loudness −14.1 LUFS; shapes as measured: vertical 9:16 ×7, 16:9 ×2, 4:3 ×1, vertical 9:16 with bars ×1 (layouts: full 9, other 2).
**Editing.**
- One shot a phrase at about 1.8–2.4 s in the narrated reels, cut in the voice's pauses (6 of 11); the music-led reels and stretches cut on beats or phrases (5).
- Something moves or appears by 0.5 s in 11 of 11; the first cut comes at about 2.6 s.
- Hard cuts only in 9 of 11; 2 use designed moves (23, 92) and 3 fade to black to end.
- 3 change gear between fast bursts and slow holds (23, 65, 92); finale holds run 4–5 s.
- Night footage under-reads cuts: 84 measured none where readers saw about 5 shots, and readers say about half of 51's cuts were missed.
**Camera and light.**
- Handheld in 7, locked or tripod-steady in 3 (51, 65, 67), drone and gimbal in 1 (101).
- Night leads 6 of 11, with lamps, LED strings or flames as the key, no fill and shadows left dark; exposure is set for the light source and people go to silhouette (85, 92).
- Phone-native colour in 4 and a grade in 7 (warm against teal or blue in 3, film emulation in 2); noise is visible in 4 night reels and no added grain was seen.
- A full upright 9:16 picture in 6; 3 landscape files, 1 sideways, 1 inset card.
**Type and sound.**
- A title pinned for the whole reel in 3 and an opening title only in 3; yellow or orange type in 5; no type in 1.
- Captions follow the voice in 4 of the 8 voiced reels, 1–6 words a card, at heights from 30 % to 72 %; 2 reels put type inside the app's top band (85, 92). The hook image of 84 was opened: its title sits at about 20 %, clear of the band.
- Readers heard Bengali in 5 and Hindi in 2; the measured language tags are wrong (Bengali tagged as another language in 3, and one reel forced to English).
- Voice over a bed in 5 and festival drums as the bed in 3; no added SFX named; the bed level under speech was not measured.
- No on-screen CTA in 11 of 11.
**Rules to confirm.**
- C1. One narrator's voice carries the reel, from 0 s, over about 70 % of the runtime (8 of 11 notes have a speaking voice, 5 of 11 a narrator throughout; measured First word 0.0 s, Share with speech 0.7).
- C2. Hook: a question or a claim of about 6 words in the first 3 s, over a landmark or a moving reveal (6 of 11 notes; measured Words in first 3 s 6.0).
- C3. Something moves or appears by 0.5 s; first cut at 2–3.3 s (11 of 11 notes; measured First cut 2.64 s).
- C4. Length 37–50 s at about 30 cuts a minute, median shot 1.8 s, finale holds of 4–5 s (measured Duration 42.35 s, Cuts per minute 29.6, Median shot length 1.8 s, Longest hold after hook 3.93 s; night footage under-reads cuts, and 84 measured none).
- C5. Cuts sit in the narrator's pauses, one shot a phrase, with pauses of 0.5–1 s kept (6 of 11 notes; measured Median pause 0.72 s) (conflict) with the 0.25 s dead-air rule; measured Cuts inside a word 0.74 disagrees with the notes and is unsettled.
- C6. Hard cuts at real speed (9 of 11 notes); the zoom-blurs, whip joins, flashes and end fades of 5 of 11 notes are a (conflict) with the restraint default.
- C7. Night with practical light as the key, no fill, shadows left dark, no grain (6 of 11 notes; measured Luma 0.3); the graded looks of 7 of 11 notes are a (conflict) with the camera-true grade.
- C8. Type: one place-name or claim title of at most 2 lines, pinned at 18–22 % of the height or shown for 1.5–3 s, in one yellow or orange accent (6 of 11 notes with a title; 5 of 11 notes yellow or orange); the type in the top 10 % of 2 of 11 notes (85, 92) is a (conflict) with the top 220 px.
- C9. Captions of the voice in 2–4 words a card between 30 % and 72 % of the height (4 of 8 voiced notes); cards of 5–6 words are a (conflict) with 2–4 words a line.
- C10. Ending: the strongest image held 3–5 s, no on-screen CTA, no loop (7 of 11, 11 of 11 and 9 of 11 notes).
**What the studio can't do yet.**
- The transcriber mis-tags Bengali, so the word timings, the pause rows and the cuts-inside-a-word row (0.74) can't be trusted for this kind; readers saw the cuts in pauses.
- Scene detection under-reads cuts in dark footage (84, 51), so the pace rows for night reels run low.
- No caption template for Bengali or Romanised Bengali with English subtitles, two-size key words, or a pinned title on black boxes.
- No rule for a narrator's kept pauses: the talking-head rule cuts dead air over 0.25 s, and this kind keeps 0.5–1 s.

### spoken-poem (22 references)
**What it is.** One voice reads a poem, a letter or a confession over pictures that never show the speaker talking. Sub-kinds readers saw: poems over street and city portraits (038, 061, 089, 091, 093, 094, 103), place and travel essays (020, 033, 048, 066, 100, 104, 111), small staged films (054, 072, 099, 113), mood pieces on a few held plates (086, 095, 109) and one fast collage (088). It works because the pictures wait for the voice: one line, one picture, and the cut falls in the breath after the line.
**Measured.** 17.45 cuts per minute (13.32–21.95), median shot 3.0 s, first cut 3.27 s, duration 36.33 s; 131.75 words per minute, speech on 79 % of the reel, 5 pauses of 0.25 s or more (median pause 0.7 s), 1.18 s of silence at a cut; shapes 16:9 ×13, 4:3 ×5 (one with bars), vertical 9:16 ×3, 16:9 inside a vertical file ×1.
**Editing.**
- One shot per line or two: readers' average shot is 2.4–4.5 s on 17 of 22; the slowest hold 6–25 s (095, 111). Real speed and hard cuts on 21 of 22; an end fade to black on 7.
- Cuts fall in the voice's pauses or at line ends on 18 of 22 (checked on the waveform on 061, 104, 109). The 4 exceptions cut on a fixed 0.33 s grid (088), mid-line (093), on each list word (094) or with flashes (048).
- What the speech numbers show: the pauses are kept. 5 pauses of 0.25 s or more per reel, median pause 0.7 s, and 1.18 s of silence where a cut falls (17 of 22 at 0.7 s or more). The studio's talking-head rule would remove every one of them (conflict). The three reels readers heard as unpaused have the shortest gaps at a cut: 054, 088, 094 at 0.22–0.34 s.
- The measured share of cuts inside a word (0.65) contradicts the readers and should not be used for this kind: on Hindi, Urdu and Bengali audio the transcript stretches word spans across silences (109 has no gaps at all in its word times; 061 and 104 read 0.90 and 0.93 where readers saw every cut in a breath). Timing was used, not the transcript's words.
- Pace detector misreads: over-reads 054 (hard-swapped centre subtitles and a shadow; 23 cuts and 19 flashes against about 11 shots by eye) and 048 (flashes); under-reads 086, 091, 099, 109 (a missed cut, pass-by wipes, a dissolve, a cut from black).
**Camera and light.**
- Locked or near-locked camera on about 17 of 22; slow slides or pushes on 033, 072, 103; handheld tele on 091, 093; a stabilised chase vehicle on 054.
- Foreground layers and frames within frames (windows, foliage, gates, a postcard edge) on at least 7 (020, 033, 066, 089, 091, 100, 104); lone small figures and backs of heads more than faces.
- Available light only: overcast day on 5 (033, 038, 061, 089, 095), night or dusk practicals on 6 (066, 086, 093, 099, 100, 109), sunrise or golden hour on 4 (048, 094, 104, 111).
- Picture is dark and muted (luma 0.29, saturation 0.31): an evident look on 16 of 22 (warm against teal 8, sepia or faded 5, B&W 2, red duotone 1), close to the camera on 4 (061, 086, 093, 109).
**Type and sound.**
- Words on screen on 18 of 22: a one-line subtitle of 3–8 words at 85–96 % of the picture's height on 11, mid-frame on 3, in empty space on 2, none on 4. Small type (2.5–4 % of height on the 5 sized), white or pale yellow, sentence case.
- One opening title on 6 (written on, typed on, or a film title), 1–4 words where counted, gone within about 5 s.
- Voice from the first 0.5 s on 19 of 22. By ear: Hindi or Urdu 10, Bengali about 8, English 4; the machine language tags are wrong on at least 6 (038, 066, 093, 095, 100, 111).
- A soft bed on 17, voice alone on 5, no sound effects on any; −14.1 LUFS; 16 of 22 peak above −1 dBTP. One bed was read at 6–10 dB under the voice (033).
- No on-screen call to action on any; no loop on about 18; last shot held 2.5–4.7 s on 9.
**Rules to confirm.**
S1. Voice over pictures, one reader, never a face talking to camera; first word by 0.5 s and 7–10 words in the first 3 s. [22 of 22 notes; First spoken word 0.0 s; Words in the first 3 s 8.0]
S2. Keep the reader's pauses: 0.5–1.2 s between lines, about 5 per reel, speech on about 80 % of the runtime. (conflict): the talking-head rule removes dead air over 0.25 s. [Pauses ≥ 0.25 s 5.0; Median pause 0.7 s; Share of reel with speech 0.79; 20 of 22 notes]
S3. Cut in the breath, 0.3–0.5 s after a line ends, placed by the waveform and not by the beat. (conflict): talking-head cuts go on word boundaries. [18 of 22 notes; Speech gap at a cut 1.18 s; the measured Cuts inside a word 0.65 disagrees and is not trusted]
S4. One shot per line or two: shots of 2.4–4.0 s, 13–22 cuts per minute, no shot under 1.6 s, first cut at 2.4–4.4 s, runtime 29–42 s. [Median shot 3.0 s; Cuts per minute 17.45; Shortest shot 1.64 s; First cut 3.27 s; Duration 36.33 s]
S5. Hard cuts at real speed on a locked or slow camera; at most one end fade to black of about 1 s; slow motion, flashes and flicker only from the effect list. [21 of 22 notes real speed; about 17 of 22 notes locked; 7 of 22 notes end fade]
S6. Subtitle every spoken line: one line of 3–8 words, about 3 % of height, at 67–83 % of height. (conflict): over the 2–4 word caption line; the references' 85–96 % would sit in the bottom 320 px. [18 of 22 notes show the words; 11 of 22 notes at 85–96 %]
S7. Deliver 1080×1920 full frame, or a 16:9 film frame at 34–66 % of height with subtitles under it when the director picks it. (conflict): 19 of 22 references are 16:9, 4:3 or sideways files. [picture shapes 16:9 ×13, 4:3 ×5, vertical ×3; 1 of 22 notes film frame in a vertical file]
S8. One look for the whole reel, camera-true unless the director picks B&W or a warm faded look; no grain on night shots. (conflict): 16 of 22 are graded away from the camera. [16 of 22 notes; Luma 0.29; Saturation 0.31]
S9. Voice leads: a quiet bed or none, no sound effects, −14 LUFS, −1 dBTP, music from the licensed folder. (conflict): 2 references sit on library songs and 16 of 22 peak above −1 dBTP. [17 of 22 notes bed; 0 of 22 notes SFX; Loudness −14.1 LUFS]
S10. End on a held shot of 2.5–4.5 s after the last line, with no on-screen call to action and no forced loop. [22 of 22 notes no call to action; about 18 of 22 notes no loop; 9 of 22 notes hold 2.5–4.7 s]
**What the studio can't do yet.**
- No rule set for a voice that keeps its pauses: the talking-head rule (remove pauses over 0.25 s, cut on word boundaries) is the opposite of this kind. It needs its own voice-paced rule, or the voice-led pilot's flow, with cuts placed in breaths on the waveform.
- No reliable word timing for Bengali, Hindi and Urdu recitation or for sung lines: local transcription mis-tags the language and stretches words over silences, so the cuts-inside-a-word measure and transcript-based cut placement fail. A waveform pause finder is needed for both.
- No subtitle template for Bengali or Devanagari script or for romanised lines, and the text check fails a 3–8 word line against the 2–4 word limit.
- No layout for a 16:9 film frame inside 9:16 with subtitles in the black below it, and no rule for where a subtitle goes when the reference puts it at 85–96 % of a wide picture.

### text-card (11 references)
**What it is.** One line, couplet, quote or definition set in small type over a single mood shot or a handful of shots, 9–14 s long and usually built to loop. Sub-kinds readers saw: one held card over one shot (087, 096, 105) or over a few shots cut to music (035, 055, 097, 102), lyric cards timed to a song (004, 005, 056), and a poster card over a flickering background (106). It works because the whole line is readable in the first second and the picture gives a reason to stay and read it again.
**Measured.** Duration 11.54 s (10.86–13.71); 0.0 cuts per minute (0.0–12.75), median shot 9.63 s, first cut 2.62 s on the 5 that cut; 134.2 words per minute on the 5 files tagged as speech (4 are sung lines, so not a target); shapes vertical 9:16 ×5, 16:9 ×5, 4:3 with bars ×1; layouts full 8, card 2, split 1.
**Editing.**
- 6 of 11 are one shot with no cut; 097 has one cut at 8.5 s; 035, 055, 102 cut 4–9 shots hard on music hits (055 on every 4th pulse). 9 of 11 run 8.9–13.8 s and 8 loop cleanly.
- The card is on from frame 0 and never changes on 7 of 11: 7–15 words held 8.9–20.8 s.
- The measured pace is not safe for this kind. A B&W flash with a script swap reads as a cut on 005 (1 cut measured, none by eye); motion blur and a whip-pan read as 28 cuts against about 9 shots on 035, whose type never changes (the burst-once figure of 20.2 per minute is close to the readers); the 92 cuts on 106 are a real background flicker behind a static card; 4 real cuts on 102 were missed.
- So a change of type or look explains one over-read (005), not two: 035 is blur, not type. The experimental first visual change matched readers within 0.5 s on 5 of 11 because it does not see static or slowly revealed type.
- Designed moves on 6: key-word B&W flashes of 0.3–0.6 s (004, 005), a word reveal (056), a type-on (102), a whip-pan and blur (035), flicker (106); none on 5.
**Camera and light.**
- Locked or near-still frame on 9 of 11; a slow pan or drift past out-of-focus foreground on 087 and 096.
- The subject is small, a silhouette, or hands only, and the type sits in the empty or dark part of the frame (on 055 it crosses the subjects).
- Night, dusk or firelight on 5 (055, 056, 087, 102, 105), usually one practical or one hard source; measured luma 0.22, saturation 0.33.
- One colour family per reel; B&W on 097 and as flashes on 004 and 005; readers saw a heavy look on 004, 035, 106 and a natural picture on 005, 055, 096.
**Type and sound.**
- Words per card and hold: 035 7 words for 20.8 s; 055 7 for 8.9 s; 087 15 for 11.5 s; 096 15 for 9.6 s; 097 8 plus one hero word for 13.6 s; 102 about 14 plus a headword for 13.8 s; 105 about 8 plus an attribution line for 12.0 s. That is 0.3–1.6 words per second.
- Lyric cards: 1–2 words per card swapped on each sung word (004, 005); two lines of 3–4 words revealed word by word over about 9 s (056). Poster card: two static titles of 4–5 words with subtitles of 3–7 words for 2–3 s each (106).
- Type is small, about 2–2.5 % of frame height on the two vertical references sized by eye (096, 102); serif on 5, sans on 6; an accent colour on 5; one larger hero word in a second script on 4. Height: 37–66 % on 6, 17–33 % on 3; only 106's subtitles (90–96 %) would break the bottom band.
- No spoken voice on 10 of 11 and no sound effects on any; music carries 9, and at least 5 use library or trending songs (conflict with music licensed). Loudness −14.1 LUFS, true peak −2.8 dBTP.
**Rules to confirm.**
T1. The card is the reel: type on screen from frame 0 and, in the plain version, never changing. [11 of 11 notes type by 0.1 s; 7 of 11 notes one card held]
T2. 7–15 words on 2–3 lines, held 9–14 s, at most 1.6 words per second; or 1–2 words per sung word on a lyric card. (conflict): lines of 5–12 words on 3 references against 2–4 words per caption line. [words_per_card; 7 of 11 notes; 3 of 11 notes lyric-timed]
T3. Runtime 9–14 s, ending on the frame and the card it started on so it loops. [Duration 11.54 s, 10.86–13.71; 8 of 11 notes clean loop]
T4. One held shot, or at most 5 shots cut hard on music hits, with no cut before 2.3 s. [6 of 11 notes single shot; Cuts per minute 0.0; First cut 2.62 s, n 5; 3 of 11 notes cuts on hits]
T5. Count shots by eye for this kind: a type or look change, motion blur or a busy background reads as cuts in the measured pace, and static type hides real ones. [3 of 11 over-read, 1 of 11 under-read against Cuts per minute; First visual change matched 5 of 11]
T6. Small quiet type: about 2.5 % of height, one face and one weight, white plus at most one accent colour and one hero word of up to 3× the line height. [2 of 11 sized by eye; 5 of 11 notes accent colour; 4 of 11 notes second-script hero word]
T7. Type block at 37–66 % of height in the picture's empty area, clear of the top 220 px, bottom 320 px and right 120 px. [6 of 11 notes mid-frame; 3 of 11 notes at 17–33 %; 1 of 11 notes subtitles at 90–96 %, not copied]
T8. A dark picture in one colour family, camera-true, locked or slowly drifting; B&W flashes, word reveals and flicker only from the effect list. (conflict): the restraint default on 6 of 11 [004, 005, 035, 056, 102, 106] and the camera-true grade on 4 [004, 035, 097, 106]. [Luma 0.22; Saturation 0.33; 9 of 11 notes locked or near-still; 6 of 11 notes a designed move]
T9. Music only: no voiceover, no sound effects, cuts and flashes on hits; a licensed track, or a library song added at upload over a guide copy. (conflict): music licensed, since 5 of 11 use library or trending songs. [10 of 11 notes no spoken voice; 11 of 11 notes no SFX]
T10. Deliver 1080×1920 full frame with no on-screen call to action and no end card. (conflict): 6 of 11 files are 16:9, 4:3 or sideways. [11 of 11 notes no call to action; shapes vertical ×5, 16:9 ×5, 4:3 with bars ×1]
**What the studio can't do yet.**
- No card template (quote, couplet, definition, line plus hero word) in the graphics tools, and no second-script hero-word type (Devanagari, Urdu, Bengali).
- The text check has no held-card item: its 2–4 words a line limit fails the 5–12 word lines of 087, 096, 102, and nothing checks a minimum hold or the 1.6 words per second ceiling.
- The style measurer cannot tell a type, look or background change from a cut and misses cuts under static type; this kind needs a by-eye shot count or a mask for type and flashes, and a first-visual-change measure that sees type.
- No loop check (first frame against last frame) and no playbook for a 9–14 s reel: the studio's default target is 30–45 s.

### craft-lesson (21 references)
**What it is.** Short lessons on shooting, editing, colour and camera settings. Readers saw four sub-kinds: talk-to-camera tutorials with screen captures or inserts (012, 062, 068, 069, 075, 081), list lessons on cards and labels, mostly with no voice (015, 027, 030, 070, 071, 080), result-against-process reveals (007, 014, 016, 079), and five pieces that only look like lessons (010 a skit, 013 a showcase, 032 a pitch for a longer tutorial, 057 a sponsored tool explainer, 090 a commentary). The kind works when the finished result is on screen inside the first second and each step is one label, one picture and one change.
**Measured.** 15.9 cuts a minute (8.4–26.9), median shot 2.85 s (1.36–4.03), first cut 4.48 s (2.88–5.94, n 20), duration 21.64 s (15.14–42.81); 175 words a minute (138.65–213.9, n 15) with the first word at 0.0 s; picture shapes: vertical 9:16 ×11, 16:9 ×5, 4:3 ×2, 4:3 with bars ×1, 4:5 with bars ×1, square with bars ×1.
**Editing.**
- Result first: 13 of 21 open on the finished result or a before/after, and the first change by eye comes at a median 0.5 s (0.0–1.2 s) while the first hard cut waits until 4.48 s (measured median).
- Middle pace overall, with spikes: five reels use bursts of 0.08–0.3 s shots (007, 010, 014, 016, 062), which is why 010 and 014 read 76–81 cuts a minute raw and 9.5–11.4 with each burst counted once.
- List lessons give each item one beat: 0.6–1.8 s an item in 015 and 027, about 3 s in 030, 070 and 071 (071 cuts on the bar at 3, 6, 9 and 12 s), 3–4 s in 080.
- Talkers hold the face 3–9 s between jump cuts and change an insert or panel every 1.2–3 s instead of cutting the speaker (068, 075, 081, 090).
- Speech is looser than the studio rule: median pause 0.4 s, 0.43 s of silence at a cut, 0.4 of cuts inside a word (conflict with the talking-head rule).

**Camera and light.**
- 8 of 10 talkers are locked off at medium or close (012, 027, 032, 057, 062, 075, 081, 090); 2 are handheld selfies (068, 069).
- 5 light the talker low-key with a warm or red practical in frame (012, 057, 062, 081, 090); the daylight talkers use a window or low side sun (032, 075).
- Every comparison is shot from a locked camera so only the taught variable changes: light (007, 027), grade (014, 015), framing device (030, 070, 071), mask (068), crop (075).
- 7 landscape files and 2 sideways ones: the lesson footage was shot wide and never reframed for the upright frame (conflict with 9:16 delivery).
- The settings lessons mount an action or 360 camera on a vehicle or helmet in hard sun (010, 080, 081).

**Type and sound.**
- Hero labels of 1–4 words, heavy caps, one per step; 9 place them in the top 5–35 % of height and 4 of those sit inside the top 220 px (conflict).
- Captions in 7 of the 12 voiced reels: 1–9 words a card at 62–80 % of height, yellow on the caption or key word in 5; 6 of the 7 go past 4 words (conflict).
- Voice: 10 talk to camera at a measured 175 words a minute (readers put the fastest at 4–5 words a second); 9 have no maker voice and 2 use dubbed or lifted dialogue.
- Sound: 5 talkers on voice alone, 4 over a low bed; timed SFX in 6; a dropout or near-silence before a reveal in 3 (016, 030, 070). 14 of 21 peak above −1 dBTP and 7 clip, so their peaks are not a target.
- Ending: no ask in 12 of 21, a comment-keyword ask in 7, a save ask in 1, a link card in 1.

**Rules to confirm.**
- L1. Open on the finished result or a before/after inside the first 1.0 s, with a first change that is not the speaker moving by 0.5 s. [21 of 21 notes change by 1.2 s, median 0.5 s; 13 of 21 notes open on the result; measured First cut 4.48 s]
- L2. Run 15–45 s at 8–27 cuts a minute with a median shot of 1.4–4.0 s; the first hard cut can wait until 3–6 s. [Duration 21.64 s (15.14–42.81); Cuts per minute 15.9 (8.4–26.9); Median shot 2.85 s (1.36–4.03); First cut 4.48 s (2.88–5.94)]
- L3. Frame upright, and when a screen, a timeline or the result shares the frame with the maker, stack them with the result on top and the join at 45–60 % of height; 9 of 21 references are landscape or sideways files instead. (conflict, for those 9: 9:16 delivery) [7 of 21 notes stack; 6 joins read at 42–59 %; Picture shapes: vertical 9:16 ×11 of 21]
- L4. A voice lesson talks fast from the first frame: 140–215 words a minute, first word by 1.0 s, about 7 words in the first 3 s; 9 of 21 teach with no maker voice, on labels and music. [Words per minute 175.0 (138.65–213.9); First spoken word 0.0 s (0.0–0.97); Words in the first 3 s 7.0; 10 and 9 of 21 notes]
- L5. Breath stays in the speech: median pause 0.4 s, 0.43 s of silence at a cut, and 0.4 of cuts land inside a word. (conflict: kill dead air over 0.25 s; cuts on word boundaries) [Median pause 0.4 s (0.32–0.53); Speech gap at a cut 0.43 s; Cuts inside a word 0.4]
- L6. Captions on voiced lessons run 1–9 words a card at 62–80 % of height with yellow on the caption or its key word. (conflict: 2–4 words per caption line) [7 of 21 notes; 6 of those 7 go past 4 words]
- L7. One hero label of 1–4 words per step, heavy caps, in the top 5–35 % of height. (conflict where it sits inside the top 220 px: 4 of 21) [20 of 21 notes carry type; 9 of 21 notes place it high]
- L8. One designed move carries the proof: a before/after wipe or split, a strobe or burst of 0.08–0.3 s shots, a mask wipe or a crop that opens. (conflict: restraint default; needs the effect list) [17 of 21 notes; Shortest shot 0.87 s (0.17–2.83)]
- L9. Grade is stylised teal-orange when colour or mood is the subject and plain otherwise, with yellow or red as the single accent for type and lines. (conflict: camera-true grade by default) [8 of 21 notes stylised; 10 of 21 notes keep an accent]
- L10. End on the result or the last example held 2–4 s with no ask; a comment-keyword ask is the other pattern. [12 of 21 notes end with no ask; 7 of 21 notes ask for a comment keyword]

**What the lessons teach.**

| Technique | Reels | What it claims | Fit with the studio | How sure (from the note alone) |
|---|---|---|---|---|
| S-curve pinned at mid-grey | 012 | Pull saturation and contrast to zero in the grading app's tonal-zone wheels so the picture collapses to one grey, read where the single spike sits on the curve's histogram, pin a point there, reset, turn on editable curve handles and bend an S around the pin. | Needs a test. Flag: readers judged that the spike marks the working space's pivot, not that shot's own average, so the pin is the same for every shot; the route is tied to one app. In the studio's editor the matching anchor would sit at about 41–46 % input. A gentle S fits camera-true, a strong one does not. | Medium: steps are shown and said; the mid-grey reading looks wrong as stated. |
| Grade in a fixed order | 015, 014 | 015 walks one shot through log to Rec.709, balance, look, glow, hue shifts and a final trim, 0.6–0.9 s a state; 014 only shows shoot flat, grade orange and teal, then reveal the flat source. | The order fits (correct, match, look, texture). The glow and strong hue shifts conflict with camera-true. Flag: readers doubted that heavy hue pushes hold up on 8-bit log (banding). | Low to medium: order only, no settings. |
| Light the wall, not the face | 007 | One light bounced off a white wall, subject small and low in the frame with empty space above, shown black-and-white and high-key beside its setup. | Fits as a shooting tip. Black-and-white is a look the director has to pick. | Medium: shown in the setup panel, nothing said, no numbers. |
| A vocabulary of 24 lighting setups | 027 | Names 24 setups, one per 0.7–1.8 s, each shown as an AI relight of one locked shot. | Needs a test. Flag: readers saw several renders that do not match the setup named (a cheek-light pattern missing in one, wardrobe colour changing in another), so it works as a word list, not as proof. | Low. |
| Composition devices, diagram then shot | 030, 070, 071 | Symmetry, asymmetric balance, frame within a frame, layering through a long lens, parallel diagonals, a change of level, one-point perspective, radial lines, thirds and a golden spiral, each as a line diagram of about 1 s that gives way to a locked shot of about 2 s. | Fits shot planning and the storyboard. Flag: in 071 the thirds example is a centred, symmetric frame and the spiral overlay only loosely follows its shot. | High for 030 (each shot matches its diagram), medium for 070, low for the two flagged in 071. |
| Build the reel like a trailer | 062 | Open on a question, keep the answer for the last seconds, and check the cut by pausing at the halfway point: the answer should not be out yet. | Fits the hook rule and brief writing. The retention gain is spoken only, with no figure shown. | Medium for the structure, low for the retention claim. |
| Object-edge mask wipe | 068 | Tripod, matched exposure on both clips, clip A stacked over clip B, a polygon mask on A that follows the edge of an object crossing the frame, keyed frame by frame. | Needs a tool or test: a designed move, so effect list first; in the studio's editor it is a hand-drawn mask with about 5–15 px feather (the reader's route, not from the reel). Flag: the post text names a different app from the one on screen. | Medium: steps shown on a screen recording. |
| A five-sound kit | 069 | A click under pop-ups, a flash hit under quick cuts, a whoosh under scene changes, a glitch on text and a riser before a reveal, each fired once on its own word. | Fits the SFX track for entries and reveals (click, riser). The whoosh, glitch and flash hit belong to moves the restraint default leaves out. No levels given. | Medium: each sound is demonstrated once. |
| Hand-opened crop with landing bumps | 075 | One locked horizontal clip in a vertical sequence, a crop keyed open as the hands part, and position nudged down a few pixels on each landing; amounts and easing are not given. | Conflicts unless listed as a designed span: bumps over 4 px would fail `scripts/motion_audit.py`. | Medium: steps shown, numbers missing. |
| Slice-collage title | 016 | About 6 clips cropped to vertical slices with staggered entries over about 12 tracks, squashed to a line and resolved into a title by a letter scramble; the post claims it takes under 10 minutes. | Needs a tool: no template, and it is a designed move. The time claim is unverified. | Low: claimed in the post text, partly shown. |
| A layered timeline | 079 | About 3 adjustment-layer tracks on top, 3 video tracks, 1 music, 1 dialogue and about 9 SFX tracks. | Conflicts in part: the studio keeps one look layer and one SFX track. The reel's dialogue and footage are borrowed (rights risk). | Low: inferred from a still screenshot. |
| One coloured hinge letter in a title | 013 | A single red letter acts as the hinge of a masked letter reveal with holds of about 2 s; settings cannot be read. | Fits as a type idea for the motion-graphics tool (single accent). | Low: shown only, filmed off a laptop screen. |
| Action-camera settings | 080, 081 | 4K at 30 fps (081: 24 for more blur); strongest stabilisation with the widest view; ISO 100 (081: 100–800); shutter 1/80 (080) or 1/60 at 30 fps and 1/120 at 60 fps (081); auto white balance; a log profile (081); ND 8, 16 or 32 by light (080), ND8 when cloudy and ND16 in sun (081). | Conflicts: auto white balance against the locked-white-balance rule (both reels). Flags: 1/80 at 30 fps is faster than the 1/60 that the 180-degree rule gives, and the two reels disagree; ND16 (4 stops) looks too weak to hold 1/60 in full sun at ISO 100 on a fixed lens near f/2.8, which needs about 5–6 stops (ND32 to ND64). 30 fps fits only a 29.97 sequence. | Medium that this is what they claim (cards in 080, spoken in 081); the shutter and ND figures need a test. |
| Third-person shot from a hidden stick | 010 | A 360 camera on a stick that the stitch hides gives a following view of the rider with no second person. | Needs a tool: a 360 camera and a reframe step the studio does not have. | Medium: shown, gear-bound. |

No technique is taught in 032 (a pitch), 057 (a product claim readers could not check) or 090 (a commentary).

**What the studio can't do yet.**
- No stacked-layout template: result or screen on top, maker below, join at 45–60 % of height, with captions and safe zones worked out for both halves.
- No screen-capture route: recording an app screen, zooming on one control and marking it (cursor circle, arrow) has no script or motion-graphics template.
- No diagram-card template (black card, thin lines, one label of 1–4 words, 0.8–1.0 s) and no rule for a no-voice lesson, which is neither a talking-head reel nor a plain music montage.
- The profile's seam finder read 079's join at 61.4 % where the picture ends at about 42 % (it locked onto a line inside the timeline screenshot), so a stacked layout needs a by-eye check before its seam is used as a target.

### film-performance (14 references)
**What it is.** Pieces where a performance or a short film is the content and nobody explains it. Readers saw three sub-kinds: sung, lip-synced or eyes-to-music performances (001, 098, 108, 110), short films and brand films (025, 053, 058, 059, 060), and craft showcases staged as a performance for the camera (011, 018, 019, 028, 029). The kind works on one clear idea held long enough to read, a song or score doing the talking, and a reveal that the sound sets up.
**Measured.** 13.4 cuts a minute (5.3–41.05; 8.45 with bursts counted once), median shot 3.16 s (1.04–5.73), first cut 3.77 s (1.96–8.93, n 13), duration 23.27 s (16.11–43.54); 66.55 words a minute over 6 references, mostly sung, so not a speech target; picture shapes: vertical 9:16 ×6, 4:3 ×3, 4:3 with bars ×2, 16:9 ×1, 16:9 with bars ×1, 4:5 with bars ×1.
- Where outliers pull the pooled rows: the two named ones (098, a single take with 0 cuts over 79.4 s; 053, at 140.5 s) barely move the medians, which are the same or within 2 s without them (cuts a minute 13.4 either way, duration 23.3 s against 21.5 s). They stretch the ranges instead.
- Duration: the upper quartile (43.54 s) and the mean (about 41 s) are set by 053, 059 (112.8 s) and 098; 10 of 14 run 12.8–28.1 s.
- Cuts a minute: the middle half (5.3–41.05) is wide because the set has two modes, and both ends are distorted: 098 reads 0.0 and 059 reads 1.1, 029 reads 186.4 (pixilation; 5.7 with the burst counted once) and 053 reads 44.0 where readers counted about 70 shots (about 30 a minute), its light streaks and flashes being read as cuts.
- First cut: 098 has none, so the row is n 13 and leaves the slowest opening out; 059 (46.44 s), 058 (14.32 s) and 060 (10.1 s) lift its upper quartile to 8.93 s.
- Longest shot (9.21 s) and longest hold after the hook (6.88 s, up to 13.02 s) are lifted by the long-take pieces (098, 059, 108, 058, 060); median shot's upper quartile (5.73 s) likewise.
- Speech rows rest on 6 references of mostly sung words (053's first word comes at 20.88 s); luma and saturation rest on 12, since 059 and 098 are bands on black, and 029 is black-and-white (saturation 0.035).

**Editing.**
- Two modes: 9 of 14 hold their shots (0–15 cuts a minute; one take in 098, 3–5 shots of 25–35 s in 059) and 4 cut to the beat at 35–62 a minute (011, 025, 028, 053); 029 is pixilation at 4–5 frames a pose.
- The hook is one held shot: 9 of 14 do not cut before 3 s, and the first change by eye (a title, a tilt, a fade up) comes at a median 0.5 s.
- When there are cuts they sit on beats, bars or sung lines (001, 011, 019, 025, 028, 029, 058); 059 lets its song run under long takes without cutting to it.
- Reveal shape: a long set-up, a faster passage, then a hold on the reveal (058: an 11 s take, 3.3 s of 0.2–0.5 s whips, a 3.5 s final hold; 060: one 10.1 s tilt-up; 028: a 4.7 s set-up, then 13 stills at about 1.0 s).
- 7 of 14 build on one designed move, mostly in camera (011, 025, 029, 053, 058, 108, 110): a conflict with the restraint default unless it is on the effect list.

**Camera and light.**
- Locked off or static in 6 (018, 019, 029, 059, 108, 110) and one deliberate move in 4 (025 lateral tracking in one screen direction, 058 table-level tracking, 060 a tilt-up, 001 from a moving vehicle); 098 is a handheld selfie tilted 20–30 degrees.
- One source, exposed for it: a single window (018, 058 with clipped highlights), candles and one practical (059), one cold blue source (098), night practicals (019, 028), hard sun (001, 060).
- Faces and objects are shot close: a frontal extreme close-up (108), a table-level miniature (058), ultra-wide low angles next to long-lens shallow focus in one reel (011).
- Only 5 of 14 fill an upright frame; 6 are landscape or 4:3 files and 3 hold a band at 24–40 % of height (conflict with 9:16 delivery for the 6 files).
- 053 is the one crew piece (dolly, slider, cinema lens, slow motion); nothing else in the set needs more than a phone or one camera and a tripod.

**Type and sound.**
- Type is one small title of 2–4 words, labels or a sign-off card in 8 of 14 and absent in 3; captions in 5, with 3 at 92–94 % of height (conflict with the bottom 320 px) and 2 static lines of 10–12 words (conflict with 2–4 words a line).
- No voice to camera in 14 of 14; the 6 references measured as speech are mostly sung lines (66.55 words a minute, median pause 2.07 s), not a pace target.
- A song or score leads; 7 drop to silence or near-silence for 0.5–3.5 s right before the reveal or the drop, and 4 open on ambience or a chant before the music enters.
- Loudness median −14.1 LUFS, true peak −3.5 dBTP (n 9); 5 of 14 peak above −1 dBTP and 2 clip.
- No on-screen ask in 14 of 14; 4 end on a logo, sign-off, handle or credit card and 4 loop.

**Rules to confirm.**
- F1. One performer or one idea, held: median shot 3.16 s and a longest hold after the hook of 3–13 s. [Median shot 3.16 s (1.04–5.73); Longest hold after the hook 6.88 s (3.16–13.02); 6 of 14 notes are one setup or long takes]
- F2. Pace comes in two modes, not one middle: 0–15 cuts a minute in 9 of 14 and 35–62 in 4, plus one pixilation piece at 186; the pooled 13.4 describes the slow group only. [Cuts per minute 13.4 (5.3–41.05), 8.45 with bursts counted once; per-reference table]
- F3. Hold the hook as one shot: first change by eye at about 0.5 s, first hard cut at 2–9 s. [First cut 3.77 s (1.96–8.93), n 13; 10 of 13 notes change by 1.0 s; 9 of 14 notes do not cut before 3 s]
- F4. No voice to camera and no on-screen ask; words are sung, lip-synced or sparse scene dialogue. [14 of 14 notes; Share of the runtime with speech 0.23, mostly sung]
- F5. The music leads, and 0.5–3.5 s of silence or room tone sits right before the reveal or the drop. [7 of 14 notes; Loudness −14.1 LUFS]
- F6. Cuts, when there are any, fall on beats, bars or sung lines; 4 of 14 ride a known song. (conflict: music licensed) [7 of 14 notes cut to the music; 4 of 14 notes]
- F7. Type is one small title of 2–4 words or nothing; subtitles for sung lines sit at 92–94 % of height in 3 of 14 and static lines run 10–12 words in 2. (conflict: type clear of the bottom 320 px; 2–4 words per caption line) [8 of 14 notes with a title, labels or a card; 3 and 2 of 14 notes]
- F8. The picture is often not full 9:16: 6 of 14 are landscape or 4:3 files and 3 hold a band at 24–40 % of height. (conflict, for the 6 files: 9:16 delivery) [Picture shapes: vertical 9:16 ×6 of 14; 9 of 14 notes]
- F9. One designed move, made in camera, carries half the set: whip joins, pixilation at 4–5 frames a pose, slow shutter, double exposure, slow motion. (conflict: restraint default; needs the effect list) [7 of 14 notes; Shortest shot 1.25 s (0.17–2.56)]
- F10. One colour idea per piece, with a pushed or single-hue grade, black-and-white or grain in 6 of 14. (conflict: camera-true grade; no grain on noisy footage) [6 of 14 notes: 011, 019, 029, 053, 059, 098]

**What the studio can't do yet.**
- No playbook or reel type for a performance piece: a 0-cut take, or a film not cut to its music, fits neither the talking-head rule nor the beat-grid rule, and none of the three playbooks covers it.
- No rule or check for a planned silence: nothing plans a 0.5–3.5 s gap before a reveal (`scripts/music_gaps.py` finds the music's own breaks for voice lines, not a gap cut in on purpose).
- No typed designed span for pixilation, double exposure or long superimposed dissolves; pixilation at 4–5 frames a pose would need its own allowance in `scripts/motion_audit.py`, which fails steps over 4 px.
- No caption position for a band layout (subtitles directly under a picture that fills 24–40 % of height), and the profile's box finder read 098's picture as 31.9–60.6 % of height where it runs to about 70–72 %.

### other (6 references)
**What it is.** A mixed set with no single style: a desk-at-night mood loop (21), a song-led micro-story with a payoff (22), a narrated shop tour (26), a day-in-life POV montage (52) and two reposted film scenes (83, 112). The three original song-led reels work through close shots of hands and objects and a payoff or a loop at the end; the film reposts and the character-voice tour are out of scope to copy.
**Measured.** 41.8 cuts a minute (middle half 29.4–59.1; 25.7 with each burst counted once), median shot 0.99 s, first cut 1.03 s (n 5), length 30.6 s, 102.8 words a minute (n 5, sung lyrics included), loudness −14.1 LUFS; shapes as measured: 16:9 ×2, vertical 9:16 ×2, square ×1, 4:3 ×1 (layouts: full 6).
**Editing.**
- First cut at or under 1.2 s in 4 of 6; shots near 1.0 s.
- Setup then payoff in 2 (22, 112) and a closed loop in 1 (21).
- Hard cuts in 5 of 6; 21 joins every shot with an object wipe at real speed, which the cut detector read as no cuts.
**Camera and light.**
- Close-ups of hands and objects in 3 (21, 22, 52), locked or still in 2 of them (21, 22).
- Warm practicals against cool accents in 2 (21, 22); phone-native daylight or shop light in 2 (26, 52).
- Only 2 of 6 are a full upright 9:16 picture; 22 is a 3:2 picture that the shape label rounds to 16:9.
**Type and sound.**
- A fixed line or title for the whole reel in 3 (26, 52, 83); captions of sung or spoken lines in 2 (22, 112); no type in 1 (21).
- Song only in 3, a narrator in 1, a film's own sound in 2.
- Type sits in the bottom 320 px in 2 (22 at about 92 %, 83 at 85–95 %).
**Rules to confirm.**
- O1. Mixed set, no single style: take patterns only from the three original song-led reels (21, 22, 52); the two film reposts (83, 112) and the character-voice tour (26) are out of scope to copy (6 of 6 notes) (conflict) with the studio's voice and licence rules.
- O2. Close shots of hands and objects as the picture, median shot about 1.0 s, first cut by about 1.0 s (3 of 6 notes; measured Median shot length 0.99 s, First cut 1.03 s).
- O3. Setup then payoff: the payoff held for the last 2–3 s, or a loop back to the opening image (3 of 6 notes: 21, 22, 112).
- O4. One fixed line of 2–4 words on screen from the first frame at 42–45 % of the height, or no type at all (3 of 6 notes with a fixed line; 1 of 6 notes with none).
- O5. Hard cuts at real speed (5 of 6 notes); the object wipes, lens swipe and fades of 4 of 6 notes are a (conflict) with the restraint default.
- O6. Picture upright 1080×1920; the landscape, square and 4:3 files of 4 of 6 notes are a (conflict) with 9:16 delivery.
**What the studio can't do yet.**
- No recipe for in-camera or masked object wipes as the only transition, and the cut detector reads them as no cuts.
- The text check has no mode for a sung line or for type on a screen filmed in the shot.
- The set needs re-sorting before it can be a profile: 83 and 112 are reposts, and 26 may sit better with city-portrait.

## 4. Where the references agree with the studio, and where they don't

| Studio rule | What the collection shows | Verdict |
|---|---|---|
| Restraint default: real speed, hard cuts, still or steady camera (effects-playbook §0) | Real speed and hard cuts in nearly every reel; locked or steady camera | **Agrees.** The rule stands |
| Camera-true grade; night shots keep the camera's exposure (§A0, v0.12.1) | Night references keep the phone's night look; day references are warm and natural, not stylised | **Agrees.** The rule stands |
| 3-second hook with immediate visual motion (CLAUDE.md §4a) | Change inside 1 s, but often from movement in the shot or a line of type, with the first cut at 2–4 s | **Agrees,** with one note: the motion doesn't have to be a cut |
| Kill dead air over 0.25 s (§4b) | Spoken poems and voice-led portraits keep their pauses and cut in them | **Conflicts** for one kind of reel. Decision X1 |
| 9:16 full frame; vertical footage shows ≥ 80 % of its width (§3) | A large share of references sit in bars or aren't vertical | **Not a conflict** (landscape footage already gets the 16:9 film frame, playbook §B), but the studio has no presets for 4:3, square, or type in the bars. Decision X2 |
| Captions 2–4 words a line; cards read at ≤ 4 words a second (`caption_lint.py`) | Poem and quote cards hold longer lines for longer | **Needs a mode,** not a rule change. Gap G4 |
| Flicker and step-prints only as designed spans (pregate) | A few montages use a flicker run of 0.13–0.4 s shots on purpose | **Conflicts** with the director's own "glitchy, flickery" complaint about our reels. Decision X3 |
| Locked white balance (shooting guide) | One camera lesson teaches auto white balance | **Conflicts.** The studio's rule is measured on the director's own footage; the lesson isn't adopted |

## 5. What the studio can't do yet
Ranked by how many kinds need it. Measuring and checking tools are HQ's to build; templates, layouts and rule changes wait for the director's answers in §6.

| # | Gap | Kinds that need it | What it would be |
|---|---|---|---|
| G1 | Scene cuts inside the picture and on dark footage | all with bars; night | `teardown.py` and `analyze_footage.py` still detect on the whole frame, so a letterboxed reference or export under-reads; dark footage needs a lower threshold (one night reference showed no cuts at 0.15, and its cuts at 0.06). `learn_style.py` is fixed for pictures in bars (v0.14.4), but still measured zero cuts on two references (a night reel with about 5 shots by eye, and one cut with wipes) and missed about half the cuts of a third |
| G2 | A pause map and a cut-by-phrase planner | spoken-poem, city-portrait, film-performance | Find the voice's breaths on the waveform and offer cut points 0.3–0.5 s after each line, one picture per line. Close to the voice-led pilot's radio edit. **Built in v0.22.0:** `scripts/pause_map.py` |
| G3 | Layout presets | place-montage, ride-film, spoken-poem, text-card | Picture in bars (16:9, 4:3, square) with a type zone in the bars; stacked split screen; rounded card. In `storyboard.py`, `preview_edl.py` and the Premiere build, with a letterbox-size and top-band check |
| G4 | A poem and quote mode in `caption_lint.py` | spoken-poem, text-card | Longer lines and holds for a card that is read, not glanced at; its own reading-rate limits |
| G5 | Type templates | text-card, spoken-poem, city-portrait | One held line; a chapter card; text that scrolls with a voice; write-on; Bengali letter-by-letter type-on; footage-filled type |
| G6 | Designed-span types for flicker runs and flash cross-cuts | place-montage, ride-film | So the frame scan allows a planned run and still fails an accidental one. Only if X3 says yes |
| G7 | Stills on the beat | place-montage | A route in `preview_edl.py` for photo sequences cut to the beat grid |
| G8 | Engine and location sound as the lead track | ride-film | Today natural sound is muted or ≤ −20 dB in a montage (§4c); a ride film leads with it. More than one SFX track |
| G9 | Lyric and word timing for sung audio | film-performance, spoken-poem | Whisper's wording fails on sung and Bengali audio; a forced-alignment or by-ear route |
| G10 | Shooting-guide additions | craft-lesson | 180° shutter and the ND strength it needs by light; mounts; what the lessons teach that survives a check against the director's own footage |
| G11 | Sideways and landscape delivery | city-portrait, film-performance | A reel made to be watched with the phone turned. Rare; not planned unless the director wants one |
| G12 | Pauses and cut-in-word from the sound, not from word timings | spoken-poem, craft-lesson | Whisper's word timings run with no gaps: on the 22 spoken poems 93 % of word-to-word gaps are under 0.02 s, and up to 10 % of a reel's words last over 1 s, because a word is stretched across the pause after it. So the profile row "cuts inside a word" over-reads (0.65 measured, against cuts in pauses on 18 of 22 by eye) and isn't a target yet. Whisper's language tag is also wrong on at least 6 of the 22. Fix in `learn_style.py`: take pauses from the audio's silence, and test cuts against those. **Half built in v0.22.0:** `scripts/pause_map.py` does both; `learn_style.py` still uses word gaps |
| G13 | Speech rows that tell a sung lyric from a speaking voice | place-montage, ride-film, city-portrait | The transcriber counts sung lyrics as speech. Speaking voices by the readers: 0 of 18 place montages (11 measured with speech), 3 of 8 ride films (7 measured), 8 of 11 city portraits (9 measured). On song-led kinds the words-per-minute, pause and hook-word rows describe the song, not a narrator, and aren't targets. Fix in `learn_style.py`: a by-ear `voice: none / sung / spoken` flag per reference, and speech rows pooled over the spoken ones only |
| G14 | The shape label of a picture in bars | place-montage, ride-film | The measured shape label reads too tall on boxed pictures: five references are 16:9 and one is square by the picture box and the readers, against a taller label. Cause not found yet. Until fixed, §3's shapes are the readers' |

**For AI shots and extension** (generated fill, extending a clip): the collection is almost all camera footage, so it adds no generation technique. It sets what a generated or extended shot must match: real speed, a locked or steady camera, the camera's own night exposure, one lens at one focus. Those are already the rules in `motion-and-ai.md` and the review gate.

## 6. The keep / change / drop round
Three things went to the director; the answers so far are at the end of this section:

**A. Decisions that touch a studio rule**
- **X1. Spoken poems keep their pauses.** A reel whose voice is a poem, a letter or a slow narration keeps pauses up to the length the voice gives them, and cuts in them; §4b's "kill dead air over 0.25 s" stays for every other talking reel.
- **X2. Pictures in bars as a layout the brief can pick.** 16:9, 4:3 or square picture in the vertical frame, with the type in the bars. Offered in the brief next to full frame; never the default for vertical footage.
- **X3. Flicker runs.** Either never (the restraint default as it is), or allowed as a named effect, at most one run per reel, outside the hook, only on day footage.
- **X4. Endings.** Default to a held last shot or a cut to black, with no end card unless the brief asks for one.
- **X5. The hook's motion can be movement in the shot or a line of type,** with the first cut as late as 4 s, when the opening shot is the strongest one.

**B. The style profiles.** Each kind in §3 lists 6–10 rules. The director keeps, changes or drops each; a kept set becomes an approved profile a brief can name (`Style: studio/styles/<profile>/STYLE.md`). Seven profiles are installed as drafts in `studio/styles/` (`Status: draft`, git-ignored); a draft is a suggestion and binds nothing. "Other" is six mixed references and stays as notes, not a style.

**C. The earlier list** from the "AI" collection (rule and look changes B1–B12 in `studio/reviews/ai-saved-pass3-2026-11-30.md` §4) is still open and can be answered in the same round.

### The director's answers so far (2026-11-30 and 2026-12-01)
- **X1: keep pauses.** Poem, letter and slow-narration reels keep the voice's pauses and cut inside them; talking-head reels keep the 0.25 s rule. In the rules since v0.15.0.
- **X2: yes, as an option.** The brief offers a boxed picture next to full frame; vertical footage still defaults to full frame. In the rules since v0.15.0.
- **X3: one named run per reel.** A flicker run only from the effect list: at most one, outside the hook, day footage only. In the rules since v0.15.0, with a pregate span type.
- **X4: adopted (2026-12-01).** Every reel ends on its last shot held or a cut to black, with an end card or a fade only when the brief asks. In the rules since v0.16.0. (Recorded as not adopted on 2026-11-30: the director had ticked one box per question, and that was misread.)
- **X5: adopted.** The hook's motion can be movement in the shot or a line of type, and the first cut can come as late as 4 s. In the rules since v0.15.0.
- **city-portrait:** rules 1 (one narrator from 0 s), 5 (cuts in the narrator's pauses) and 9 (captions of 2–4 words) kept on 2026-11-30; rules 2, 3, 4, 6, 7, 8 and 10 kept on 2026-12-01 (first recorded as dropped: the same misreading). The profile is approved with all ten rules; the reference habits that conflict with a studio rule (zoom-blurs and flashes, graded looks, type in the top 10 %) are not adopted.
- **spoken-poem:** all ten rules kept on 2026-12-01, asked in groups with an "all of these" choice. Rule 6 (each spoken line as one subtitle line of 3–8 words) is a studio exception for a poem, a letter or slow narration, in the rules since v0.17.0. The profile is approved; reference habits that break a studio rule are named in it as not adopted.
- **place-montage:** all ten rules kept on 2026-12-01. Rule 10 as: the last shot held 2–4 s by default, a loop only when the brief asks for one (a loop is a named ending in the rules since v0.17.1). The profile is approved; reference habits that break a studio rule (a library song baked into the export, landscape and sideways files, graded looks as a default) are named in it as not adopted.
- **craft-lesson:** all ten rules kept on 2026-12-01. Rule 5 as the studio's tight speech cut (pauses over 0.25 s cut, speech edits on word boundaries): the references' breath of about 0.4 s is not adopted, and its measure from word timings is rough. No rule file changed. The profile is approved; reference habits that break a studio rule (cards of up to 9 words, labels inside the top 220 px, a teal-orange default, landscape files, a comment-keyword ask) are named in it as not adopted.
- **ride-film:** all ten rules kept on 2026-12-01. Rule 1 as the studio rule, framing by the footage: landscape ride footage is offered the boxed 16:9 frame first, vertical footage full frame first with the box as an option. No rule file changed. The profile is approved; reference habits that break a studio rule (landscape files, dissolves and bursts as a default, lines of 5–6 words, warm and teal-orange looks, a borrowed voice) are named in it as not adopted.
- **text-card:** all ten rules kept on 2026-12-01. Rule 2 was put as a single choice and answered "up to 6 words a line": a held text card carries 7–15 words on 2–3 lines of up to 6 words, a studio exception in the rules since v0.18.0. Rule 4's single held shot is named in `CLAUDE.md` §4a. Rules 3, 8, 9 and 10 are kept in the studio's wording (length stated in the brief, a loop only when asked; camera-true with effects only from the effect list; a licensed track or the guide-copy route; 1080×1920). The profile is approved.
- **film-performance:** all ten rules kept on 2026-12-01. Rule 3 was put as a single choice and answered "long take, brief-named": when the brief names the piece a long take, the first cut may come at up to 9 s, or never for a one-take piece, with movement in the shot by 1 s, a studio exception in `CLAUDE.md` §4a since v0.19.0. Rules 6 to 10 are kept in the studio's wording (a licensed track or the guide-copy route; type in the safe zone at 2–4 words a line; 1080×1920 with a boxed window as a brief option; at most one designed move from the effect list; camera-true unless a look is picked). The profile is approved. All seven styles of the breakdown are now approved.
- **Pass-3 list B1–B12:** put to the director on 2026-12-01. Picked as brief options, never defaults: B1 (a caption-height trial on the next talking-head reel), B2 (the seam caption), B3, B6, B7, B8, B10, B11, B12. Dropped: B4 (the call-to-action end card). B5 and B9 were settled by earlier answers. Eight were built in v0.20.0 (2026-12-01); B1 waits for a talking-head reel.
- **Still to put to the director:** nothing. Every style and list of this breakdown has had its round.

## 7. What changed in the studio from this study so far
- **v0.14.4:** `learn_style.py` counts cuts inside the picture when a reference sits in black bars. Tested on these 111 references against the readers' shot counts: on the 15 references in bars, within 20 % of the reader on 9 (5 before), median error a factor of 1.15 (1.8 before).
- Seven draft style profiles in `studio/styles/` (git-ignored, `Status: draft`).
- `studio/BACKLOG.md`: three `learn_style.py` items found here (pauses from the sound, sung lyrics counted as speech, shape labels of boxed pictures).
- No rule, look, playbook or template changed.
- **v0.15.0 (2026-12-01):** X1, X2, X3 and X5 written into `CLAUDE.md`, `effects-playbook.md`, the skill, the brief template and `pregate.py` (`studio/CHANGELOG.md`); the city-portrait profile approved with three rules.
- **v0.16.0 (2026-12-01):** X4 written into `CLAUDE.md` §4a, with the playbooks, the skill and the brief template pointing to it. city-portrait approved with all ten rules. `/learn-style` §4 now asks in groups with an "all of these" choice.
- **v0.17.0 (2026-12-01):** the poem subtitle line (one line of 3–8 words a spoken line) written into `CLAUDE.md` §3, with `caption_lint.py --poem-lines`. spoken-poem approved with all ten rules.
- **v0.17.1 (2026-12-01):** a loop named as an ending the brief can ask for (`CLAUDE.md` §4a, the brief template's `Ending` line). place-montage approved with all ten rules.
- **v0.18.0 (2026-12-01):** the held text card (7–15 words on 2–3 lines of up to 6 words, on screen 9 s or longer) written into `CLAUDE.md` §3, and the single held shot of a text-card reel into §4a; `caption_lint.py` checks a card held 9 s or longer. text-card approved with all ten rules.
- **v0.19.0 (2026-12-01):** the film-performance long take written into `CLAUDE.md` §4a: a reel the brief names a long take may hold its first cut to 9 s, or not cut at all, with movement in the shot by 1 s. film-performance approved with all ten rules.
- **v0.22.0 (2026-12-03):** G2 built as `scripts/pause_map.py` (pauses from the sound, one cut in each line pause, an EDL skeleton). G12 half built: the tool measures pauses and cuts-in-pause from the sound, and on the 22 spoken-poem references the cuts fall in a sound-measured pause 65 % of the time against 33 % by chance (word gaps: 15 % against 14 %); `learn_style.py` still uses word gaps. Measured this way the references cut a median 0.70 s after a line ends, against rule 3's 0.3–0.5 s, and hold a median of 8 line pauses a reel against about 5: open, the approved profile is unchanged.
