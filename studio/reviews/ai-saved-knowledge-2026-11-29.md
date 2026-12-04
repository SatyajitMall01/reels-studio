# What the director's "AI" saved collection teaches (HQ, 2026-11-29)

**Ask:** "Learn from all the reels saved in AI … not to replicate them, but the knowledge these people across the globe have covered. Then develop each skill and tool in association with the tools we have (VoiceStudio, the local video tool), and change the reel-making mechanism."

**Method:**
- **The reels.** All 49 reels in the Instagram saved collection "AI" (38.6 min) were listed through the director's signed-in Chrome, read-only. With the director's OK they were downloaded from Instagram's CDN into `projects/_hqtest/references/ai-saved/`, which is git-ignored and never committed.
- **Transcripts.** Made locally with faster-whisper large-v3-turbo; nothing was uploaded.
- **Per-reel notes.** Each reel got a contact sheet plus full-resolution frames wherever a screen showed a repo, terminal, prompt or settings panel. Three parallel readers wrote one note per reel (`notes/<NN>_<code>.md`): tools, steps, claims, cost, studio relevance and red flags.
- **Checks.** Nothing a reel named was installed or run. HQ checked the claims that would change a decision against primary sources (bottom of this file).

**Short answer:**
- About a third of the collection is useful to the studio. Most of that is **methods**, which we can build with what we already have: a measured style profile, a fresh-eyes plan review, voice placed in the music's gaps, a reference picker based on outliers, and phone approvals.
- A smaller part is **tools worth a trial**, each needing the director's OK: Instagram Edits for Mac's MCP, the DaVinci Resolve MCP, and HTML design checkers for our graphics.
- The rest is news, hype, or outside the studio's work (SEO, trading, databases).

## 1. Build now: methods that fit the current stack (v0.13)

| # | Idea | Source reel(s) | What HQ builds |
|---|---|---|---|
| 1 | **Teach Claude the director's taste, measured.** References → frames + transcript → numbers saved as a style file that every edit starts from ("my-style"): cut rate, hook payoff by 3 s, caption 1–3 words at a fixed height, one accent colour, pauses at cuts | 12 (allaboutaibygiri, Ep 2.1) | `scripts/learn_style.py` + `/learn-style` skill → `studio/styles/<name>/STYLE.md`. It reuses `teardown.py`'s measures and adds speech measures (words per minute, first word, pauses at cuts, hook). Phase 2 of `/cinematic-reel` reads the profile the brief names |
| 2 | **"Elephant plans, goldfish reviews."** One long chat writes the plan; a fresh agent with no memory reads only the written plan, and every question it has is a gap, where the bugs come from. More goldfish then try to break it | 13 (v.i.s.h.ai, egm.dev) | `.claude/agents/brief-goldfish.md`. It reads only `brief.md`, the EDL and the storyboard, and runs before Checkpoint 1. It's the same idea as `reel-reviewer`, moved earlier |
| 3 | **Edit to the music, and put spoken lines in its gaps.** Don't push dialogue onto beats (that leaves dead air); let lines fill the music's quiet breaks. The lines that say who or what it's about become the hook | 10 (thisiszohair, Premiere breakdown) | `scripts/music_gaps.py`: the music's low-energy breaks, snapped to `beats.json`, with a fit check for each VO line's length. Feeds the VO step below |
| 4 | **Voiceovers from a local voice tool, placed by timing** | director's request + 10 + 12 | `scripts/vo_render.py`: the brief's VO line table → VoiceStudio CLI → `projects/<reel>/audio/vo/<id>.wav`, peak −3 dBFS. A manifest records length, loudness, engine and licence, and refuses a non-commercial engine on a commercial reel |
| 5 | **Pick references by outlier ratio,** not by gut: views ÷ that creator's median views; study only reels above 3× | 23 (Instagram skill pack, `/ig-viral`) | A step in `/learn-style` (how to choose references), done in the director's Chrome, read-only |
| 6 | **Caption grouping:** never split words that belong together (names, numbers with units, verb + particle, idioms); break on syntax | 9 (Gemini SRT prompt) | One rule added to the studio caption rules. The HyperFrames `embedded-captions` skill already groups by pause and sentence. No cloud upload: we keep local Whisper |
| 7 | **Approve from the phone.** Claude Code's built-in Remote Control (`/remote-control`) lets the director answer question rounds and checkpoints while exports and the reviewer run on the Mac | 49, 25 | A line in the skill. Never use bypass-permissions mode (the demo did) |
| 8 | **Fixed order for each clip's primary correction** (exposure → balance → contrast → saturation), and **stage strips** (camera → corrected → look) when showing looks | 5, 6 | A rule in effects-playbook §A1, and a later option for `look_preview.py` |

## 2. Trial: tools that need the director's OK (install, account or persistent config)

| Tool | Source | Checked | Why it could matter | Open questions |
|---|---|---|---|---|
| **Instagram Edits for Mac: automation (MCP) server** | 22 (damini.creator) | **Real.** Edits for Mac launched Nov 2026 with an "Enable Automation Server" option for AI agents (local HTTP MCP, bearer token). Not installed here | **Instagram's licensed music library** inside an agent-driven edit, which is the gap that cost Pujo six versions (CLAUDE.md §4c). Also Instagram's own auto-ducking and 4K export | Does library music stay licensed on export? Bitrate and encode? The token sits in plain text in `~/.claude.json`. Install plus `claude mcp add` is persistent config, so the director must OK it. A pilot on a throwaway reel comes first |
| **DaVinci Resolve MCP** | 28 (codernormie) | **Real.** `samuelgursky/davinci-resolve-mcp`, MIT, uses Resolve's scripting API | Resolve's colour page through code could replace the Premiere Lumetri workarounds (reality doc). Its node graph and Color Space Transform are better than one Lumetri per clip | External scripting needs **Resolve Studio** (paid). Resolve isn't installed. It's a big change of NLE, so it gets an HQ test only if the director wants it |
| **HTML design checkers** (Impeccable by pbakaus, Hallmark by Nutlope, Taste, Unslop) | 8 (sohail_systems) | Names read off screen; not yet checked | Catch uneven spacing and type in HyperFrames title cards before render | Read each skill's code first; trial on one overlay |
| **Graphify** (local knowledge graph of a codebase, `/graphify`) | 18, 24 | Apache-2.0 per the page shown | Fewer tokens when sessions read the studio's large scripts and docs | Measure before and after; the "billions of tokens" claim is hype |
| **Archify** (`tt-a1i/archify`, MIT) | 30 | Repo shown on screen | Animated diagram of the studio pipeline for the guide | Low priority |
| **CodexBar** (`brew install --cask steipete/tap/codexbar`, MIT) | 48 | Tap read off screen; the voice-over's command leaves the tap out | See Claude usage before a heavy export + pregate + reviewer round | Read its source; it claims to read only local data |
| **Scheduled HQ digest** (Claude scheduled tasks) | 44 | Feature exists in this app | Weekly: new CRs and retros, AI spend against `ai-budget.json` | Never posts or spends unattended; creating a schedule is persistent config |

## 3. Know, don't build
- **Colour:** the Color Space Transform "sandwich" in Resolve: CST_IN to DaVinci Wide Gamut / Intermediate, grade, then CST_OUT to Rec.709 Gamma 2.4 (reel 5). Log → 709 → look, as two separate steps (reels 1, 6). This matches our camera-true rule (effects-playbook §A0).
- **Editing craft:** test cuts on small audiences (Kallaway's 200-viewer test); storyboard before cutting (reel 7, three YouTube creators).
- **Launch and explainer videos from a project folder** (29) and **graphic-led explainers** (12's own edit) overlap with our HyperFrames skills (`product-launch-video`, `pr-to-video`). Nothing new to build. Reel 29's idea of locking title scenes to musical bars ("128 BPM · bar 1/8") and showing six easings at one duration is noted for the HyperFrames type menu.
- **Instagram growth methods** (23): 26 hook formulas, a swipe file of hooks, a 12-part profile rubric. Useful for the existing `ig-*` packaging skills. Its auto-comment, auto-reply and auto-DM skills break Instagram's terms: never.
- **AI news worth knowing:** Opal agent steps (38); GPT-5.4 computer use (39); Claude scheduled tasks and Marketplace (44); memory import, `claude.com/import-memory` (46); Agent Lightning, reward-trained agents (35); PageIndex, RAG without vectors (36); the Jev decision engine (32); HelixDB-style graph+vector databases (33); OCRia-nano-1, CPU OCR (2); Freefield, an open-source Higgsfield-style studio on ComfyUI that needs a big GPU (14).

## 4. Skip, with the reason
| Item | Reel(s) | Why |
|---|---|---|
| "Unlimited free Higgsfield" (`Open-Higgsfield-AI`) | 17 | A UI over a paid third-party API (MuAPI), not Higgsfield. The unsigned app needs Gatekeeper bypassed |
| Free-token routers (OmniRoute, "8–10 billion tokens") | 18, 24 | Credit farming and model swapping behind Claude's interface: ToS and quality risk |
| AirLLM ("70B on a 4 GB GPU") | 43 | Real, but it streams the model from disk for every token, so it's far too slow for us |
| MiniMax M2.5 / MaxClaw ("Claude 95 % cheaper") | 41 | The reel's own chart shows it below Claude; the Opus price quoted is out of date |
| TRIBE v2 ("predict the brain's response to your hook") | 31 | **CC BY-NC** (Meta's own blog), plus gated Llama 3.2. Predicted fMRI response isn't a reach metric |
| Day-trading skill pack | 20 | Outside scope; includes an order executor |
| LinkedIn agent pack, AI-detector evasion | 16 | Platform terms; outside scope |
| SEO skills, Search Console audits | 4, 11, 26 | Outside scope |
| Cloudflare startup credits | 19 | Outside scope; the "$350k for everyone" contradicts the criteria on screen |
| Shed (phone control through a public tunnel) | 25 | Exposes the Mac's terminal through `trycloudflare.com`; Claude's own Remote Control does this safely |
| Claude-Flow / Ruflo (60-agent swarm) | 45 | Hooks on every event plus routing to "free layer" models. The useful part (save the phase and next step on session end) is a 10-line hook we can stage |
| Gadget review | 27 | Not AI; probably saved by mistake |

## 5. Red flags across the collection
- **Links hidden behind "comment for DM"** in about 30 of 49. Names were read off the screen instead.
- **"Paste the link into Claude and say install"** (14, 16, 20, 23, 26). The studio never installs code it hasn't read.
- **Borrowed footage:** one creator's 10 daily news reels often show a different tool from the one being talked about. The screen was trusted over the voice-over.
- **Inflated numbers:** star counts, "13,000+" counters, "Google open-sourced" (13), and the "17 reels at once" dashboard (3) that looks like a mock-up.
- **Live secrets on screen** (22 shows its creator's MCP bearer token).

## 6. Claims checked against primary sources
| Claim | Result | Source |
|---|---|---|
| Edits for Mac has an MCP automation server | Confirmed by several reports (Nov 2026); setup from a tutorial, not Meta's docs | [letsdatascience](https://letsdatascience.com/news/instagram-launches-edits-desktop-app-on-macos-with-ai-agent-e84e59ce), [iclarified](https://iclarified.com/103303/instagram-launches-free-edits-app-for-mac-with-4k-exports-and-ai-agent-support), [ithinkdiff](https://www.ithinkdiff.com/edits-for-mac-free-instagram-video-editor-ai-agents/), [iphonewired tutorial](https://iphonewired.com/jailbreak/1200309/) |
| DaVinci Resolve MCP by samuelgursky | Exists, MIT; clone and `python install.py`, Resolve running | [GitHub](https://github.com/samuelgursky/davinci-resolve-mcp) |
| TRIBE v2 is "free to use" | Non-commercial (CC BY-NC); the text encoder needs gated Llama 3.2-3B | [Meta AI blog](https://ai.meta.com/blog/tribe-v2-brain-predictive-foundation-model/) |
| `skill-creator` official plugin | Already available in this studio's Claude Code (`skill-creator` skill) | local |

## Files
- Per-reel notes, sheets, frames and transcripts: `projects/_hqtest/references/ai-saved/` (git-ignored; batch summaries `notes/_batch_*.md`).
- What changed in the studio: `studio/CHANGELOG.md` v0.13.0.
- The new reel mechanism (proposal): `studio/plans/voice-led-pipeline-2026-11-29.md`.
