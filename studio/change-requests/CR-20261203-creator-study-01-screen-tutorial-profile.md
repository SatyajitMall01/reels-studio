# CR-20261203-creator-study-01-screen-tutorial-profile

| Field | Value |
|---|---|
| From reel | `projects/creator-study-01/` (a study session) |
| Arch version | 0.21.1 when the study began; 0.22.0 at filing |
| Type | skill (a style profile) · reel-type note |
| Severity | polish (a new kind of reel has no measured profile; nothing is blocked) |
| Status | not built (2026-12-03): the director answered "Not now"; kept as notes, re-opened only on their ask |

## What happened
The approved `craft-lesson` profile pools 21 mixed lessons (talkers, list cards, reveals). This creator's 48 reels are one narrow kind, a **screen lesson**: a speaker and an app screen, one technique, 40–52 s. Measured the same way, it differs from craft-lesson on most rows:

| Row | craft-lesson | screen lesson (48 reels) |
|---|---|---|
| Duration | 21.6 s (15.1–42.8) | 47.4 s (40.8–52.3) |
| Cuts a minute | 15.9 | 10.6 (6.5–16.5) |
| Longest shot | 6.7 s | 18.2 s (14.0–29.5) |
| First cut | 4.48 s | 1.63 s (0.67–4.38) |
| Words a minute | 175 | 212 (189–224) |
| Words in the first 3 s | 7 | 10 (8–11) |
| Speech share | 0.78 | 0.99 |

The profile is at `projects/creator-study-01/analysis/style/screen-tutorial/` (`STYLE.md` with every by-eye row filled, `style.json`, `refs/`), written with `-o` so it never touched `studio/styles/`. Its sound row is measured (see the sound-rows CR). Its layout row uses the readers' counts, because `learn_style.py` misreads this layout (see the stacked-screen CR).

One creator is not a taste. What makes the set worth a profile is that his format changed twice within a year and the views moved with it (a little under his median, then about half, then over twice it), so the set carries its own before and after. Every difference below is a lead, not a cause: topics, hooks, sponsor and posting rate changed at the same time.

## Workaround used in the study
None needed: no reel was made.

## Proposed change
1. **Install the profile as a draft**: copy the folder to `studio/styles/screen-tutorial/` (git-ignored), `Status: draft`.
2. **Put these ten rules to the director** in the `/learn-style` §4 round (groups of two or three, each with "all of these"). Evidence in brackets; a rule that touches a studio rule says so.

   - S1. **Stack the screen over the speaker**, seam at 50–52 % of height, for about 60 % of the runtime. [stack share 0.61 (0.36–0.76); seam 50 % (50–52), n 38] Already possible: `split_stack.py` (v0.20).
   - S2. **Never show the whole app window; crop to the one panel in use** and re-crop as the cursor moves on, every 1–3 s. [cropped in 41 of 48; the 7 whole-window reels sit at 0.4× his median] Needs the screen-focus CR.
   - S3. **Never turn a landscape frame sideways.** [his six sideways reels: 0.36–0.7×] Agrees with 9:16 delivery.
   - S4. **Voice from the first frame, 10 words in the first 3 s, the technique's name on screen by 2.5 s.** [first word 0.0 s in 48 of 48; 10 words (8–11)]
   - S5. **Open on the finished result, moving, before any explanation**; show it again at the end. [his two biggest reels play the effect before a word; a title card first: 5 reels at 0.4×] *His strongest hook (10 reels, 2.9×) opens on another account's viral clip with its view count. That part is not proposed: rights, and the studio never shows proof it didn't shoot. The studio's version, our own result on top, is untested.*
   - S6. **40–52 s, one technique, 4–7 steps, each step a command in click order.** [duration 47.4 s; steps 5 (4–7)] Add what he never does: one clause of why.
   - S7. **One unbroken take of the speaker under the changing capture**; the cuts are in the capture. [late reels: face takes of 20–51 s; 10.6 cuts a minute overall; longest shot 18.2 s]
   - S8. **Keyword pops in place of running captions**: 1–2 words when a term is first said, at 66–75 % of height, 1–2 s. [pops in 26 of 48; no captions in his latest 30 reels, 1.3× against 0.8× with captions] *Touches the studio's caption habit for talking reels; a brief option, not a default.*
   - S9. **Tight speech, about 190–225 words a minute, no pause.** [212 (189–224); no pause found on the sound in two reels tried] Agrees with CLAUDE.md §4b.
   - S10. **End on the result, then one line.** [follow card in 41 of 48] *His endings carry a comment-keyword offer (28 of 48) and a follow card inside Instagram's bottom band. Neither is proposed: the director dropped the call-to-action card on 2026-12-01, and the ending rule (v0.16) stands.*

3. **Not proposed, and named in the profile as not adopted:** borrowed clips and view-count tags; frequent sound effects under type (not counted: the study's events-a-minute figure was withdrawn; creator-explainer: every sound needs a visible cause); true peaks above 0 dBTP (29 of 48); the saturated, sharpened face grade (camera-true); time promises in titles; flash and zoom-blur entries (restraint).
4. **`.claude/skills/cinematic-reel/playbooks/creator-explainer.md`**: no rule changes now. After the director's round, the kept rules go in as one "Screen lessons" block that points to the profile, as the craft-lesson rules did.

## Conflicts
Named per rule above: S5 (borrowed footage), S8 (captions), S10 (endings). The restraint default, the camera-true grade and the sound rules stand unless the director decides otherwise.

## HQ decision
**Not built: the director answered "Not now"** (HQ, 2026-12-03; a review agent checked the ten rules against the study's numbers and the studio's rules).
- **The question:** do you want to make screen-lesson reels (a screen recording above, you talking below)? If yes, the ten rules come to you as a draft to keep, change or drop.
- **The director's answer (2026-12-03): "Not now".** Nothing is built. The ten rules stay here as notes. The screen-focus pane and the stacked-screen reading stay queued, behind everything a reel in flight needs.
- **Why it is not a style profile yet:**
  - it pools the creator's whole set in three formats. `/learn-style` §1 asks for 5–12 references of one kind, outliers first, and only 6 of these are at 3× or more;
  - rule S8 (pop-ups at 66–75 % height) meets the creator-explainer playbook's "No card or caption over the face, in any frame", and itself rests on a trial nobody ran;
  - rule S4 (first word at 0.0 s) is a Whisper time, which can run early (CLAUDE.md §4b);
  - nothing has been tried on the director's footage.
- **If they ask later:** the profile is rebuilt from the screen-lesson reels alone, outliers first, and shown to the director rule by rule (`/learn-style` §4). The screen-focus pane and the stacked-screen reading move up the queue.
