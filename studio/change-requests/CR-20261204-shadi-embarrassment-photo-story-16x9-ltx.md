# CR-20261204-shadi-embarrassment-photo-story-16x9-ltx

| Field | Value |
|---|---|
| From reel | `projects/shadi-embarrassment/` |
| Arch version | 0.24.0 |
| Type | reel-type · rule · harness |
| Severity | workaround |
| Status | open |

## What happened
The director asked for a wedding video for a friend's groom, made from a shared photo album: 47 items over 11 years. 43 are photos, 25 of them WhatsApp copies of 364–1280 px. There are three phone clips and one GIF. Three things in it fall outside the studio:
1. **16:9, for a screen at the wedding.** CLAUDE.md §3 fixes every reel at 1080×1920. The skill, the safe zone, `verify_render.py` (1080×1920), `storyboard.py` (Instagram bands) and the pregate all assume vertical.
2. **Photo-led story.** "Not a slideshow, a storyline": a roast told in clause cards (a "Terms & Conditions" to the bride) with photos as exhibits on a designed page. None of the three playbooks covers a photo-led reel whose story is carried by type rather than by speech or music. `story-montage` is the closest (one recurring character).
3. **AI on LTX-2.3 local from a reel session.** The director chose LTX over Higgsfield for this reel ("use ltx please"). LTX is "not adopted yet" (`studio/reviews/ltx-2.3-local-test-2026-11-23.md`), and only HQ has run it. The reel's photos show private people, so local generation also keeps them off third-party servers.

## Workaround used in the reel
- 16:9 recorded in the brief as an override. The delivery checks will be run with explicit sizes where the scripts allow it; the gaps get logged in the friction log as they come up.
- Playbook `story-montage`, with overrides in the brief (photo-led, clause cards instead of VO, a paper-page look around camera-true photos).
- LTX run with a copy of HQ's capped runner pattern in `projects/shadi-embarrassment/tools/ltx_run.sh`: Premiere closed, a generation window announced in the reel's `project.md`, and local weights only (`HF_HUB_OFFLINE=1`). First test: extend the album's Live Photo, the mode HQ found works, rather than animating a still, which over-acted in HQ's tests.

## Proposed change
1. **CLAUDE.md §3 / skill Phase 3 / `verify_render.py` / `storyboard.py`:** a `Delivery: 16:9 screen` brief option, with a 1920×1080 sequence, no Instagram bands, a title-safe zone in place of the IG safe zone, and a `--profile screen` in `verify_render.py`. The loudness target for a venue screen also differs from −14 LUFS.
2. **New playbook `photo-story`** (once this reel is approved): pace per card, how photos enter (exhibits, pins, frames), how many AI-animated photos per minute, and the rules for animating real private people (affectionate; no AI on undressed photos; no added drink, drugs or body changes; label; local first).
3. **LTX for reel sessions:** decide whether a reel session may run LTX itself in a generation window, and promote `tools/ltx_run.sh` to `scripts/` if so. The memory rule stays: Premiere closed, one window at a time.

## HQ decision
<!-- HQ fills this in. -->
**2026-12-06, a note, not a decision (v0.25.0).** Item 3 is answered for one route only: a reel session may run `scripts/ltx_identity.py` (a real photo of real people, faces held by an edge control clip; `motion-and-ai.md` §3), with Premiere closed by the director and one run at a time. Plain LTX image-to-video and extends stay not adopted, and `tools/ltx_run.sh` isn't promoted. Items 1 and 2 and the rest of item 3 are open.
