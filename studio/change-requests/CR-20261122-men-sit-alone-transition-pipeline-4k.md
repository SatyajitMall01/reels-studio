# CR-20261122-men-sit-alone-transition-pipeline-4k

| Field | Value |
|---|---|
| From reel | `projects/men-sit-alone/` |
| Arch version | 0.12.0 |
| Type | rule · skill · script · reel-type |
| Severity | blocker (the director's request can't be done under the current rules without per-reel overrides) |
| Status | accepted in part (2026-12-03): an opt-in `transition-montage` playbook at 1080, queued in `studio/BACKLOG.md`; 4K, clip uploads and higher caps not approved |

## What happened
The director (2026-11-22, Men Sit Alone) asked for a new way of working:
- **Transitions** like the cinematic ones on Instagram: light, motion graphics and motion. Catalogue with sources: `projects/men-sit-alone/analysis/transitions/ig-cinematic-transitions-pipeline.md` §1.
- **AI fills in what the footage lacks.** Where the director's footage wasn't shot for a transition, or isn't good enough, AI tools (OpenRouter models, Higgsfield) regenerate, edit or optimise it to match the reference, before Premiere and After Effects cut and finish it.
- **Every video in 4K**, using AI upscaling where a source is below 4K.

This conflicts with five current rules:
1. effects-playbook §0 (v0.12): restraint by default. Designed moves come only from the effect list, two or fewer per reel. Flashes, light leaks, whips and speed effects are off by default.
2. motion-and-ai.md §3 and `studio/ai-budget.json`:
   - AI only as the **last step of the bad-footage ladder**, not as a transition tool;
   - **stills only**, never a clip;
   - **$4 / 90 Higgsfield credits / 4 shots / 24 s** per reel.
3. effects-playbook §0: **no AI upscaling** (uski-aankhein round 6: plastic faces).
4. CLAUDE.md §3: the sequence is **1080×1920**. `encode_master.py`, `verify_render.py`, `storyboard.py`, `preview_edl.py` and `camera_fidelity.py` assume 1080 wide.
5. No playbook fits a transition-led montage. cinematic-montage is hard-cut by default.

## Workaround used in the reel
The director decided for this reel (2026-11-22):
- **any clip may be uploaded** to OpenRouter or Higgsfield when a transition needs it;
- **250 Higgsfield credits + $10 OpenRouter** for the reel, which lifts the 4-shot / 24 s cap;
- a **4K master + a 1080 IG** file;
- **calm, light-led transitions plus one fast build**.

These run as brief overrides, each with its reason. The first step is one transition built end to end as a 4K sample.

Limits hit:
- `gen_video.py` enforces the shared `studio/ai-budget.json` ($4 per reel) with no per-reel override, and sends stills only. So OpenRouter tops out at $4 for this reel, and clip uploads go through Higgsfield.
- Higgsfield credits are counted by hand in the ledger, as now.

## Proposed change
1. **New playbook `transition-montage`**: light / motion-graphics transitions over clean, camera-true holds. The holds stay under §0's quality rules (`quality_probe.py` on holds); transitions are typed `--designed` spans in the pregate. Its transition menu: the 10 families in the catalogue, each with a recipe and its sound.
2. **AI as a transition tool** (motion-and-ai.md §3): a second use case beside the ladder.
   - Start + end still → in-between frames: Kling 3.0 pro on Higgsfield, Omni / Veo on OpenRouter.
   - Generated whips, orbits and pushes.
   - Its own caps, set by the director.
   - The director decides whether short clips may be uploaded for video-to-video.
3. **4K pipeline:**
   - an optional 2160×3840 sequence;
   - `encode_master.py` → 4K archive + 1080 IG deliverable (Instagram serves 1080 at most, `instagram-served-check.md`);
   - `verify_render.py` 4K profile;
   - preview and storyboard scripts scale-aware.

   The director's camera files are already 4K, so their shots need no upscaling.
4. **Upscaling exception:** AI-generated pieces only, through Higgsfield `upscale_video`, after an HQ test on the director's footage (shimmer, faces, against camera neighbours at phone size). Never on camera footage.
5. **After Effects job types** in `ae_roundtrip.py`:
   - light sweep (CC Light Sweep);
   - lens flare;
   - glow / bloom flash;
   - Transform shutter-angle motion-blur whip;
   - particle break-up on a matte (CC Pixel Polly / Shatter);
   - shape-mask reveal.
6. **Transition teardown:** a full-rate strip and "card" per transition in the reference (duration, direction, light source, what each side must show), so a transition is matched by numbers.
7. **Video mattes:** promote the HyperFrames `remove-background` path in `text_behind.py` to a general subject-matte tool for cut-out transitions.
8. **Per-reel AI caps:** `gen_video.py` reads a reel override (e.g. `projects/<reel>/ai-budget.json`, written only from the director's recorded answer) on top of the studio file, and gets a `--clip` input for video-to-video when the reel allows clip uploads.

## Addendum 2026-11-23: Higgsfield price check broken
`mcp__higgsfield__generate_video` with `params.get_cost: true` fails on every call with "Structured content does not match the tool's output schema: data must NOT have additional properties". This is a client-side output-schema check, and it fails even with a minimal prompt. A real submission works: job IDs come back, and `jobs_wait` and `balance` work.
- **Workaround in the reel:** I priced from the ledger (Kling 3.0 pro, 5 s, start image = 8.75 credits) and checked the balance before and after each job (3972.62 → 3955.12 for 2 jobs).
- **Proposed:** motion-and-ai.md's "price with get_cost first" step needs this fallback until the server's schema is fixed. Or HQ pins the MCP version.

## HQ decision
**Accepted in part** (HQ, 2026-12-03, on the director's choice in a question round the same day: "Opt-in playbook, 1080").
- **Accepted:** a `transition-montage` playbook, picked per reel in the brief. Plain reels stay the default.
- **Limits the director kept:** 1080×1920; AI made from stills only; today's cost caps.
- **Not approved:** 4K delivery, clip uploads to AI services, higher caps.
- **Queued in `studio/BACKLOG.md`:** the playbook build. The `get_cost` fallback this CR asks for is already in `motion-and-ai.md`.
