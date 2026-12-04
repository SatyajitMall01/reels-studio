#!/usr/bin/env python3
"""Render a reel's voiceover lines with VoiceStudio, locally, and check them against the studio's rules (v0.13).

The brief's VO line table becomes `projects/<reel>/audio/vo/vo_lines.json`:
  {"use": "noncommercial" | "commercial",                 # commercial = brand deal, paid partnership, monetised reel
   "engine": "omnivoice" | "voxcpm2" | …,                 # VoiceStudio TTS engine id (voicestudio engines list)
   "voice": "<saved VoiceStudio voice name or id>",
   "voice_rights": "own" | "designed" | "consented: <who, where the written consent is>",
   "language": "Hindi", "speed": 1.0, "seed": 7,            # VoiceStudio language name ("English", "Hindi", "Bengali")
   "lines": [{"id": "hook", "text": "…", "instruct": "[sigh]", "voice": "…", "language": "…", "seed": …}, …]}
Per-line keys override the top-level ones.

Rules it enforces before rendering anything (studio/reviews/voicestudio-fit-2026-11-23.md):
  - voice_rights must be own, designed, or consented with a named record; a real third party, a celebrity or a known
    character is refused;
  - a non-commercial engine (OmniVoice: CC-BY-NC) is refused on a commercial reel; use VoxCPM2 (Apache-2.0);
Then per line: `voicestudio speak` -> trim silence at both ends -> 48 kHz mono WAV, peak −3 dBFS (CLAUDE.md §3, A1
peaks −6…−3 dB) -> measure length, loudness and true peak -> audio/vo/<id>.wav.
Writes audio/vo/vo_manifest.json (lines in order with dur_s; scripts/music_gaps.py --lines reads it) and, with
--transcribe, word timings via scripts/transcribe_local.py (cut on clause onsets, CLAUDE.md §4b).

VoiceStudio must be running (its backend at 127.0.0.1:3900). Generation loads a ~3 GB model: with Premiere open on the
24 GB Mac, check `memory_pressure` first and run at 30 % free or more (HQ's LTX test stalled at full swap). Tested
2026-11-29 with Premiere open: 2 lines (English, Hindi) in 47 s, at 38 % free. The model is unloaded after every run
unless --keep-loaded.

Usage:
  ./.venv/bin/python scripts/vo_render.py projects/<reel>/audio/vo/vo_lines.json [--only hook,l3] [--transcribe] [--dry-run] [--keep-loaded]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = "/Applications/VoiceStudio.app/Contents/Resources/cli/voicestudio"
NONCOMMERCIAL_ENGINES = {"omnivoice"}  # k2-fsa/OmniVoice weights are CC-BY-NC (VoiceStudio's licence registry, fit study)
PEAK_DBFS = -3.0


def check_rights(spec: dict) -> str | None:
    r = str(spec.get("voice_rights", "")).strip().lower()
    if r in ("own", "designed"):
        return None
    if r.startswith("consented") and len(r.split(":", 1)[-1].strip()) > 3:
        return None
    return ("voice_rights must be 'own', 'designed' or 'consented: <who + where the written consent is kept>'. "
            "The studio never clones a real third party, a celebrity or a known character's voice.")


def check_licence(spec: dict, engine: str) -> str | None:
    use = str(spec.get("use", "")).strip().lower()
    if use not in ("commercial", "noncommercial"):
        return "set use: commercial (brand deal, paid partnership, monetised reel) or noncommercial"
    if use == "commercial" and engine in NONCOMMERCIAL_ENGINES:
        return f"engine '{engine}' is non-commercial (CC-BY-NC); a commercial reel needs a commercial-OK engine such as voxcpm2"
    return None


def loudness(wav: Path) -> dict:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    def last(p: str) -> float | None:
        m = re.findall(p, err)
        return float(m[-1]) if m and m[-1] != "-inf" else None
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)],
                         capture_output=True, text=True).stdout.strip()
    return {"dur_s": round(float(dur or 0), 3), "lufs": last(r"I:\s+(-?[\d.]+) LUFS"), "true_peak_db": last(r"Peak:\s+(-?[\d.]+|-inf) dBFS")}


def finish(raw: Path, out: Path) -> None:
    """Trim silence at both ends (keeping 60 ms), 48 kHz mono, peak to −3 dBFS."""
    trim = ("silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.06,"
            "areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.06,areverse")
    tmp = out.with_suffix(".trim.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", trim, "-ar", "48000", "-ac", "1", str(tmp)], check=True)
    vd = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"max_volume:\s+(-?[\d.]+) dB", vd)
    gain = PEAK_DBFS - float(m.group(1)) if m else 0.0
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", f"volume={gain:.2f}dB", "-c:a", "pcm_s24le", str(out)], check=True)
    tmp.unlink(missing_ok=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("lines", type=Path, help="vo_lines.json (see header)")
    ap.add_argument("--only", help="comma-separated line ids to (re)render")
    ap.add_argument("--transcribe", action="store_true", help="word timings with transcribe_local.py")
    ap.add_argument("--model", default="large-v3-turbo", help="Whisper model for --transcribe")
    ap.add_argument("--dry-run", action="store_true", help="check the rules and print the plan; render nothing")
    ap.add_argument("--keep-loaded", action="store_true",
                    help="leave the TTS model in memory (default: unload it, ~3 GB, so Premiere keeps its memory)")
    a = ap.parse_args()

    spec = json.loads(a.lines.read_text())
    out_dir = a.lines.parent
    only = set(a.only.split(",")) if a.only else None
    problems = []
    if (msg := check_rights(spec)):
        problems.append(msg)
    for ln in spec.get("lines", []):
        eng = ln.get("engine", spec.get("engine", "omnivoice"))
        if (msg := check_licence(spec, eng)):
            problems.append(f"{ln.get('id')}: {msg}")
        if not ln.get("id") or not ln.get("text"):
            problems.append(f"a line is missing id or text: {ln}")
    if problems:
        sys.exit("refused:\n  " + "\n  ".join(dict.fromkeys(problems)))

    man_path = out_dir / "vo_manifest.json"
    manifest = json.loads(man_path.read_text()) if man_path.exists() else {"lines": []}
    by_id = {x["id"]: x for x in manifest.get("lines", [])}
    for ln in spec["lines"]:
        if only and ln["id"] not in only:
            continue
        p = {k: ln.get(k, spec.get(k)) for k in ("engine", "voice", "language", "speed", "seed", "instruct")}
        cmd = [CLI, "speak", "--json", "--overwrite", "--voice", str(p["voice"]), "-o", str(out_dir / f"{ln['id']}.raw.wav")]
        for flag in ("engine", "language", "speed", "seed", "instruct"):
            if p[flag] not in (None, ""):
                cmd += [f"--{flag}", str(p[flag])]
        cmd.append(ln["text"])
        if a.dry_run:
            print("would run:", " ".join(cmd[:-1]), repr(ln["text"]))
            continue
        print(f"rendering {ln['id']} …", flush=True)
        r = subprocess.run(cmd, capture_output=True, text=True)
        raw = out_dir / f"{ln['id']}.raw.wav"
        if r.returncode != 0 or not raw.exists():
            sys.exit(f"VoiceStudio failed on {ln['id']}: {(r.stderr or r.stdout).strip()[:400]}")
        wav = out_dir / f"{ln['id']}.wav"
        finish(raw, wav)
        raw.unlink(missing_ok=True)
        by_id[ln["id"]] = {"id": ln["id"], "text": ln["text"], "file": str(wav), **loudness(wav), **{k: v for k, v in p.items() if v is not None},
                           "use": spec["use"], "voice_rights": spec["voice_rights"], "licence": "CC-BY-NC" if p["engine"] in NONCOMMERCIAL_ENGINES else "commercial-OK"}
    if a.dry_run:
        return
    if not a.keep_loaded:
        unload_models()
    manifest = {"source": str(a.lines), "lines": [by_id[ln["id"]] for ln in spec["lines"] if ln["id"] in by_id]}
    man_path.write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    total = sum(x["dur_s"] for x in manifest["lines"])
    print(f"{len(manifest['lines'])} lines, {total:.1f} s of voice -> {man_path}")
    if a.transcribe:
        # VoiceStudio takes language names ("Hindi"); Whisper takes codes ("hi"). One run per language, so a
        # Hindi line isn't transcribed as English. An unknown name falls back to Whisper's own detection.
        groups: dict[str | None, list[str]] = {}
        for x in manifest["lines"]:
            groups.setdefault(whisper_lang(x.get("language")), []).append(x["file"])
        for code, files in groups.items():
            cmd = [sys.executable, str(ROOT / "scripts" / "transcribe_local.py"), *files, "--edit-dir", str(out_dir),
                   "--model", a.model] + (["--language", code] if code else [])
            if subprocess.run(cmd, cwd=ROOT).returncode != 0:
                sys.exit(f"transcription failed for language {code or 'auto'}: {', '.join(files)}")


def unload_models() -> None:
    """Free VoiceStudio's TTS model (~3 GB) after a run; on the 24 GB Mac Premiere needs it back (HQ, 2026-11-29:
    free memory 38 % with OmniVoice loaded, 51 % after unloading)."""
    r = subprocess.run([CLI, "models", "loaded", "--json"], capture_output=True, text=True)
    try:
        loaded = json.loads(r.stdout).get("models", [])
    except (json.JSONDecodeError, AttributeError):
        print("note: couldn't list VoiceStudio's loaded models; unload by hand with `voicestudio models unload <id>`")
        return
    for m in loaded:
        if m.get("unloadable"):
            u = subprocess.run([CLI, "models", "unload", m["id"], "--json"], capture_output=True, text=True)
            print(f"unloaded {m['id']}" if u.returncode == 0 else f"note: couldn't unload {m['id']}: {u.stderr.strip()[:200]}")


WHISPER_CODES = {"english": "en", "hindi": "hi", "bengali": "bn", "bangla": "bn", "tamil": "ta", "telugu": "te",
                 "marathi": "mr", "gujarati": "gu", "kannada": "kn", "malayalam": "ml", "punjabi": "pa", "urdu": "ur",
                 "odia": None, "assamese": "as", "nepali": "ne", "spanish": "es", "french": "fr", "german": "de"}


def whisper_lang(lang) -> str | None:
    s = str(lang or "").strip().lower()
    if not s or s == "auto":
        return None
    if len(s) in (2, 3) and s.isalpha():
        return s
    return WHISPER_CODES.get(s)


if __name__ == "__main__":
    main()
