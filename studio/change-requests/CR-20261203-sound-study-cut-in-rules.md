# CR-20261203-sound-study-cut-in-rules

| Field | Value |
|---|---|
| From | `projects/sound-study-01/` (study session, not a reel; the director's request of 2026-12-03) |
| Arch version | 0.22.0 |
| Type | rule · skill |
| Severity | polish (quality): the director hears our sound effects as "stuck on top" of the music |
| Status | done (v0.24.0), as a brief option: the six rules are effects-playbook §F "Cut in"; the default A2 levels stay for every other reel |
| Goes with | `CR-20261203-sound-study-sound-plan-tool.md` (the script), `CR-20261203-sound-study-sfx-sync-fused.md` (the check) |

Director, 2026-12-03: "We cannot just simply have an SFX and music on top, which makes the video look very stupid. It had to be cut into the video in a way where the music and SFX go into together."

## What happened
The studio's sound rule is one fixed level per effect, placed on its picture event: A2 at −14…−18 dB, swishes at −13. Nothing looks at the song under the effect. The full evidence is in `projects/sound-study-01/STUDY.md`. In short:

1. **Our "before": puja-night-2 v6d**, 14 effects in 55.6 s, the song as a guide.
   - **Timing was not the fault.** 10 of 14 effects already sat within a frame of a music onset.
   - **Level.** The climax boom (−15 dB) isn't found by `sfx_sync.py` in a loudness-matched window: PSR 12.3, it fits −27 dB, buried under the song's own hit. Meanwhile the whooshes sit 7–13 dB over the song in their own band.
   - **Key.** The song is E major (C# minor at the hook); its bass at the two big hits is B and G#. The boom's hit is A#, a semitone off B. The riser's sub hit is F#.
   - **No room.** The song plays straight through every big hit.
   - **Repeats.** Five identical swishes in 3.2 s, one a beat.
2. **The director's saved references** (111 "Reel Concepts"; 42 music-led, 827 cuts in the 35 with cuts):
   - **77 of 111 use no sound effects.**
   - Cuts meet the music's own attack: on a top-10 % onset 53 % of the time, against 42 % by chance; the hit lands +0.41 frame after the cut. They don't meet the beat grid: ±1 frame of a beat 19 %, against 15 % by chance.
   - No broadband dip before cuts (38 % against 39 % by chance).
   - **16 of 42 pull the music out** for 0.19–0.43 s (median 0.27 s, about 24 dB down), and 85 % of those drop-outs end on a hit.
   - A hit cut lifts the mix +4.3 dB over the second before (median; p25–p75 +2…+8).
3. **The tools in the post change none of this:**
   - Openverse and earshot are already in the studio (v0.11.0);
   - Real SFX sets fixed peak levels per role and ducks only on a manual flag;
   - earshot's `critique` scores the on-top and cut-in windows identically (1.0, 20 of 20 in range);
   - earshot's `sfx render --pitch` moves only a hit's first 60 ms.

## Workaround used in the study
`projects/sound-study-01/tools/sound_plan.py` plans each effect against the song (CR …-sound-plan-tool):
- the anchor on the music's attack;
- repeats inside a bar dropped;
- a drop-out before the big hits;
- tonal hits tuned to the key or bass;
- a level from the song there;
- short tails.

It rendered the A/B: puja 27–43 s, both halves −14 LUFS. In the cut-in half 4 of 5 effects pass `sfx_sync`, and the fused climax boom is confirmed by its band check.

## Proposed change

**1. `effects-playbook.md` §F.** Insert after the "Where sounds come from" list and its "The director judges…" paragraph, before the Moment table:

> **Cut in, not on top (v0.23, sound-study-01).** In a music-led reel a sound effect is part of the song's moment, never a second track over it. The director's saved references:
> - 77 of 111 use no effects;
> - in the music-led ones the song makes the hits;
> - 16 of 42 pull the music out for a moment and bring it back on the hit.
>
> `scripts/sound_plan.py` plans and checks every rule below.
> 1. **On the music's attack.** The effect's sync point sits on the strongest music onset within ±2 frames of its picture event: a hit's attack, or a whoosh's or riser's peak. In the references the hit lands 0…+1 frame after the cut. A cut more than a frame off the music's attack is moved, not the sound.
> 2. **Take turns.** Where the music plays, an effect either fuses with the music's hit or stays out. The one or two big moments (the hook's hit, the climax) get a **drop-out**:
>    - the music out for half a beat (0.19–0.43 s) at −24 dB, back on the hit;
>    - a riser leading in plays inside that gap;
>    - no broadband side-chain ducking: the references don't use it.
> 3. **In the key.** A tonal effect (a boom, a sub hit, a pitched riser) is tuned at its hit to the song's tonic, its fifth, or the bass note sounding there, whichever is nearest (±6 st), and measured after.
> 4. **Level from the song there, not a fixed dB.**
>    - A hit lifts the mix +4.3 dB over the second before. Where the song already rises that much, the effect only adds weight: +3 dB in its own band.
>    - A whoosh sits +6 dB in its own band, a swish +3 dB.
>    - A riser stays 3 dB under the song before the moment.
>    - Every effect must be findable by `sfx_sync.py` (PSR ≥ 15). A boom fused with the song's hit is marked `fused` and checked in its band, never raised to pass.
> 5. **Short tails.** An untuned effect ends (60 ms fade) before the next music hit and the next effect; a tuned one may ring to the next accent.
> 6. **No repeat inside a bar.** The same effect again within one bar reads as a pattern laid on the song, and the song already hits there.
>
> **With Instagram's library audio** the song is added at upload and `_IG` carries the effects alone, so rule 2's drop-out is impossible. Plan in `ig-audio` mode and keep effects fewer.
>
> earshot's `critique` and its `sfx render --pitch` are not for this job (sound-study-01): the first can't tell on-top from cut-in, and the second retunes only a hit's attack.

In the same section:
- Replace "It should land within 2 frames of its visual cause." (the "Place each SFX by its transient" bullet) with:
  > It lands on the music's attack within 2 frames of its visual cause (rule 1 above; `sound_plan.py` gives the frame, and bakes the sub-frame offset into the processed file).
- In the Moment table, keep the "Emotional turn" row and add a row:
  > | Big hit (hook, climax) | music drop-out, half a beat at −24 dB, back on the hit; riser inside the gap, boom tuned and fused | same |

**2. `CLAUDE.md` §3 table.**
- A2 row, from "From `assets/sfx/`, on B-roll entries and graphic reveals, −14 to −18 dB." to:
  > From `assets/sfx/`, cut into the music (effects-playbook §F "Cut in"): on the music's attack at the picture event, tuned, level set against the song there by `scripts/sound_plan.py`, not a fixed dB.
- A3 row, append:
  > Baked music: a drop-out of half a beat (−24 dB) before the one or two big hits (§F "Cut in").

**3. `CLAUDE.md` §4c, "Audio" bullets.** Replace "SFX on A2 as usual." with:
> SFX on A2 are cut into the song, not laid over it (effects-playbook §F "Cut in"). With Instagram's library audio the song can't be edited: fewer effects, planned in `ig-audio` mode.

**4. `playbooks/cinematic-montage.md`, Sound.**
- In the swishes bullet, replace "At about −13 dB in the mix, the level the director asked for in puja-night-2 (…)" with:
  > At the level `sound_plan.py` sets from the song there. In puja-night-2 that kept swishes at −10…−13 dB, which the director had asked for ("louder swishes"). One per bar at most.
- Replace "**Risers into the big hits.** A sub-boom or bass drop on the 1–2 biggest accents, at −15…−18 dB." with:
  > **The 1–2 biggest accents.** A drop-out of half a beat before the hit (baked music only), a riser inside it if the brief lists one, and a boom tuned to the song, adding weight only where the song already lifts.

**5. `SKILL.md` Phase 6, first bullet.** Replace "Levels: the playbook's (cinematic-montage swishes about −13 dB; otherwise −14…−18 dB)." with:
> Timing, tuning, drop-outs, levels and tails from `scripts/sound_plan.py` (effects-playbook §F "Cut in"). Its `PLAN.md` goes in the round notes, and its picture notes (a cut more than a frame off the music's attack) go to the cut.

**Reels it affects.** Any reel that places sound effects, from its next round (a minor change).
- could-not-go-home-diwali and voice-led-pilot: none of their 14 + 14 EDLs lists an effect, so nothing changes now.
- talking-head reels are untouched: the rules apply where music leads.

**Not settled by this CR:**
- **The levels and the drop-out depth are first values** from the references and one reel. The director's A/B verdict decides whether they stand.
- **The whooshes came out up to 2.2 dB under the shipped puja levels** (−14.7…−17.2 dB against −13…−15). Listen for that in the A/B.

## HQ decision
**Partly done** (HQ, 2026-12-03, checked against the files on studio v0.23.0; a review agent re-derived the numbers and HQ re-ran the key check).
- **Added in v0.23.1** (patch; safe mid-reel: a check step and two measured facts, no level or rule changes): effects-playbook §F, after "within 2 frames of its visual cause". In a music-led reel, check first whether the music already hits at the picture event. The numbers behind it hold when re-derived: 42 music-led references of 111, 827 cuts, a cut on a strong music hit 53.1 % of the time against 42.5 % by chance; 16 of the 42 pull the music out before a hit (59 drop-outs, median 0.27 s).
- **Not added: the six rules, the level rewrite and the drop-out.**
  - Nobody has heard it. The CR's own status waits for the director's verdict on the A/B.
  - The A/B isn't a fair test yet. Its "on top" side is a rebuild, not the shipped mix. At the climax boom (40.42 s) the study's own `fused_check.py` reads +11.4 dB in the boom's band (80–103 Hz) on the shipped `puja-night-2_v6d_mix` export, −1.8 dB on the rebuild and +4.1 dB on the cut-in mix (HQ run, 2026-12-03). `scripts/sfx_sync.py` passes all 14 shipped effects on the real export, that boom one frame late. Premiere placed the boom a frame after the plan time, and one frame moves its level in that band by about 11 dB. So "the shipped boom is buried" describes the rebuild, not the reel.
  - Two numbers don't reproduce: the "+4.3 dB" lift at a hit cut (the review gets +3.9 dB over 439 hit cuts) and "+0.41 frame". "77 of 111 use no sound effects" is readers' notes, not a measurement. Rules 3–6 (tuning, in-band levels, tails, one a bar) come from one reel.
  - The rewrite meets lines it doesn't settle: the fixed −14 to −18 dB for A2 (CLAUDE.md §3); "no ducking" on a music-led reel (CLAUDE.md §3 and §4c, SKILL.md Phase 6, the cinematic-montage playbook) against a −24 dB drop-out; the 0.5–1 s drop-out row already in effects-playbook §F; the swishes at about −13 dB that the director asked for (the tool puts whooshes up to 2.2 dB lower and the hook boom 9.5 dB lower); and "move the cut, not the sound" against "never re-cut approved sections" (CLAUDE.md §1).
  - The rule text names `scripts/sound_plan.py`, which isn't in `scripts/`.
- **Queued in `studio/BACKLOG.md`:** the cut-in rules, after a fair A/B (the "on top" side taken from the real export) and the director's verdict by ear. The study session has been asked for the rebuild.
- **Update, 2026-12-03 (v0.23.3).** The A/B was rebuilt from the real export and is fair, and the director picked B on it and on an Instagram-audio version with the song untouched. `CR-20261203-sound-study-rules-settlement.md` says what lands and when, and corrects the +11.4 dB reading and the "one frame" cause given above.
- **Done in v0.24.0 (2026-12-04).** After three fix lists, each re-checked by an agent that hadn't seen the last, and HQ's own runs from `scripts/`: the tool's test passes at 23.976, 25, 29.97 and 30 fps; the shipped puja export still reads 14 of 14; puja planned with the promoted tool gives 8 found, 2 fused, and the fused check passes both. The six rules are effects-playbook §F "Cut in", worded as `CR-20261203-sound-study-rules-settlement.md` settled them. Not taken from this CR: the fixed A2 levels are not replaced, they stay the default.
