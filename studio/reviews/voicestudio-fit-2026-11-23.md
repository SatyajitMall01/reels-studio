# VoiceStudio: fit for reel voiceovers (HQ, 2026-11-23)

**Director's ask:** install VoiceStudio (github.com/debpalash/VoiceStudio) and check whether it can make the reels' voiceovers: the director's own voice, character voices, or a third party's voice. The goal is a strong VO voice.

**Status (2026-11-24):** installed, vetted and set up. Generation hasn't been tested yet; that waits until Premiere is closed (memory).
- Setup answers: automatic error reports and usage analytics are off; the translator is set to offline only; the microphone was never asked; dictation was skipped.
- Already on: Accessibility was "Granted" before HQ took over. It is only used for dictation paste, which the studio doesn't use. The director can turn it off in System Settings.
- The invisible watermark is still **off**. HQ recommends turning it on (open question for the director).
- **OmniVoice licence: accepted by the director, "for testing"** (`accepted_at` 2026-11-24T04:30Z). Under CC-BY-NC, OmniVoice audio goes only in tests and unpaid reels. Paid, brand or monetised reels use VoxCPM2.

## What it is
- A local "ElevenLabs alternative": an Electron app plus a Python backend.
- Features: text to speech, voice cloning from a reference clip, voice design from a text description, dubbing and transcription.
- It runs on the Mac with no account. Optional paid Pro and Cloud tiers exist; we don't need them.
- Interfaces:
  - the GUI;
  - a CLI (`/Applications/VoiceStudio.app/Contents/Resources/cli/voicestudio speak --voice … -o out.wav`);
  - a local REST API;
  - an **MCP server** on the running app at `http://localhost:3900/mcp/` (`generate_speech`, `clone_voice`, `design_voice`, `list_voices`, `transcribe`). Reel sessions could request VO lines through it directly.
- Repo: 117k stars and 13k forks, created 2026-04, pushed daily.
  - The star count is high next to the Mac downloads per release (about 130–480). Treat the popularity as unverified.
  - The code, signing and privacy below were checked directly.

## Vetting (done)
| Check | Result |
|---|---|
| Installer | `VoiceStudio-0.5.9-beta.8-mac-arm64.dmg` (181 MB) from the GitHub release. SHA-256 matches the release's `SHA256SUMS.txt` |
| Signing | Developer ID Application: YUPCHA SOFTWARES PRIVATE LIMITED (CR8M2NTH2K). **Notarized and stapled**; Gatekeeper accepts it with no bypass |
| Installed | `/Applications/VoiceStudio.app` (417 MB), v0.5.9-beta.8. Settings go to `~/Library/Application Support/VoiceStudio/` |
| Privacy (docs/electron-privacy.md) | Usage analytics (Supermetry) is **opt-in**, and automatic crash reports are **off by default**. **Decline both at setup** |
| Watermark | Generated audio carries an invisible AudioSeal watermark (`mark_synthetic`). Keep it on |
| App licence | AGPL-3.0: free to use, including commercially. We only run the app and don't modify or redistribute it, so AGPL puts no duty on us |

## Setup note: model download fails with "destination validation was interrupted" (2026-11-24)
- **Symptom.** After the runtime installs, the app's model step fails for every model: "Download failed — Model download destination validation was interrupted". Retrying gives the same error.
- **Cause.** The backend log (`~/Library/Application Support/OmniVoice/omnivoice.log`) shows what's underneath: Hugging Face drops connections mid-file ("peer closed connection without sending complete message body"). It's the same throttle the LTX download hit.
  - The "max" performance profile queues 4 models at once: OmniVoice, whisper-large-v3-mlx, Parakeet, NLLB. Each is fetched as 8 parallel ranges.
  - When one range drops, the app cancels the others mid-check and reports the error as a terminal safety refusal (`segmented_download.py`, `_gather_or_cancel`). So it doesn't resume and doesn't fall back to its plain downloader.
- **Fix that worked.** Pre-fetch the model, logged in, into the default HF cache (`~/.cache/huggingface/hub`) that the app reads. Use `huggingface_hub.snapshot_download` in a retry loop (HQ scratchpad `voicestudio/fetch_model.py`).
  - Fetch the revision the app pins (`backend/config/model_licenses.json` → `runtime_revision`), not `main`. For OmniVoice that is `c5fdb5cc…`.
  - On 2026-11-24 the `main` fetch (`3fc979d1…`) downloaded the same weight blobs, so the pinned snapshot then linked in 1 s.
  - It's 3.27 GB, about 21 min at 2.6 MB/s, finished on the first attempt. SHA-256 matches Hugging Face's LFS hashes.
  - Afterwards `GET http://127.0.0.1:3900/setup/status` returned `models_ready: true, missing: []`. Then press Retry or Continue in the app.
- **The other three models.** The setup screen still failed on them, so HQ fetched them the same way, one at a time, at the app's pinned revisions. They are 6.1 GB in all and took 41 min. All three match Hugging Face's SHA-256 hashes.
  - Parakeet `2bda32ec…`
  - NLLB `f8d333a0…` (CC-BY-NC; used only for the app's dubbing translation)
  - whisper-large-v3-mlx `49e6aa28…`
- **Needed for VO:** only the TTS model (OmniVoice, and later VoxCPM2). Whisper, Parakeet and NLLB serve the app's own transcription, dictation and translation. The studio transcribes with its own Whisper, so those three can stay undownloaded.

## The licence catch: each voice model has its own terms
The app's licence doesn't cover the voice models (`docs/licensing/model-license-data.json`).
- **The default engine, OmniVoice, is non-commercial (CC-BY-NC).** It is the one that covers 646 languages, including **Bengali**.
- Commercial-OK engines (Apache-2.0 or MIT) that clone and/or design voices:

| Engine | Licence | Clone | Design from text | Languages that matter to us |
|---|---|---|---|---|
| OmniVoice (default) | **CC-BY-NC** | yes | yes | Bengali, Hindi, English (646 in all) |
| VoxCPM2 | Apache-2.0 | yes | yes | Hindi, English (30 in all, **no Bengali**) |
| Qwen3-TTS (mlx) | Apache-2.0 | yes (Base) | yes (VoiceDesign) | English (no Hindi or Bengali) |
| CosyVoice3 | Apache-2.0 | yes | no | English, Chinese, others (no Hindi listed) |
| MOSS-TTS v1.5 / dots.tts | Apache-2.0 | yes | no | 31 / 24 languages, Bengali **untested** |
| GPT-SoVITS | MIT | yes (fine-tune) | no | zh/en/ja/ko/yue |
| Kokoro-82M | Apache-2.0 | no (preset voices) | no | English, Hindi |

**Studio reading:**
- A reel that earns money (brand deals, paid partnerships, the creator bonus) is commercial use. For those reels, use a commercial-OK engine: VoxCPM2 for Hindi or English.
- Bengali VO on OmniVoice is safe only while the account isn't monetised. **That's the director's call.** MOSS-TTS and dots.tts get a Bengali test first.

## Whose voice (rule HQ proposes, for the director's OK)
- **The director's own voice: yes.** Cloned from a clean 15–30 s recording of the director.
- **A person who gave written consent** (a friend, a hired voice artist): yes. Keep the consent note in the reel's `project.md`.
- **Designed voices**, such as "an elderly Bengali grandmother, warm and slow" or "a deep, calm male narrator": yes. They are synthetic, belong to no one, and are the best route to a strong character voice.
- **A real third party without consent** (a celebrity, a public figure, someone from a video) or **a known film or cartoon character's voice**: **no.** It impersonates a real person or uses someone else's character, and India's personality-rights rulings and Instagram's impersonation rules both cover it. HQ won't clone such a voice, even for a test.
- **Disclosure:** a cloned or synthetic VO that sounds like a real person gets Instagram's AI label at posting, and a credit line ("Voice: AI, made with VoiceStudio").

## Where it fits the workflow
- `story-montage` and `hybrid` reels with VO. The brief's line table (SKILL.md Phase 2, item 3) becomes the script.
  1. VoiceStudio renders each line, or the whole script, to WAV.
  2. Run `transcribe_reel.sh` on the WAV for word timing.
  3. Cut on clause onsets (CLAUDE.md §4b), exactly as with a recorded VO.
- **Short character lines** in a montage: a designed voice per character.
- **Pickups:** a line the director forgot to record, in their cloned voice. The brief says so, and the director approves.
- **Not for:** replacing a real spoken moment on camera, or proof. The bad-footage-ladder rules (`motion-and-ai.md` §3) apply to synthetic audio the same way they apply to AI shots.

## Next (in order)
1. **Director:** open VoiceStudio and finish its first-run setup.
   - **Decline** analytics and automatic error reports.
   - Let it install the default runtime and model.

   HQ can't click through it, because app control was declined.
2. HQ runs headless tests with the CLI, about 10 minutes, all local and free:
   - a **designed** narrator voice, the same Hindi and English line on VoxCPM2 and OmniVoice;
   - **Bengali** on OmniVoice, MOSS-TTS and dots.tts;
   - the **director's own clone**, from a 20–30 s clean recording the director supplies.

   Each is measured for loudness and peak against the A1 rules (peaks −6…−3 dB) and for Whisper word timing, and sent to the director as phone-playable audio.
3. If the director likes the voices, the change goes in as **v0.13**:
   - add the `voicestudio` MCP to `.mcp.json` (persistent configuration, so it needs the director's OK);
   - add a VO step in SKILL.md Phase 2 and Phase 4;
   - put the consent and licence rule in CLAUDE.md;
   - add a `vo_render.py` wrapper that writes `projects/<reel>/audio/vo/`.
