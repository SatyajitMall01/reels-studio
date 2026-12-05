#!/usr/bin/env python3
"""shadi-embarrassment: finish a folder of rendered VO lines.

Per line:
1. VoiceStudio `audio clean` (local denoise).
2. Find the first voiced frame by pitch (librosa pYIN). If more than 0.25 s of audible, unvoiced sound comes before it
   (the clone's breath and hall-noise pre-roll), cut to 0.15 s before the voice and fade in over 15 ms.
3. Transcribe the cut take (local Whisper, Hindi). If the first word of the uncut take is missing from the cut take, keep
   the uncut (cleaned) take instead: some openings are breathy words, not noise.
Writes <dir>/finished/<id>.wav and <dir>/finished/FINISH.json.

Usage: .venv/bin/python projects/shadi-embarrassment/tools/vo_finish.py projects/shadi-embarrassment/audio/vo/v2
"""
import json, subprocess, sys, shutil, warnings
from pathlib import Path
import numpy as np

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[3]
VS = "/Applications/VoiceStudio.app/Contents/Resources/cli/voicestudio"
PY = str(ROOT / ".venv/bin/python")


def words(path: Path, outdir: Path) -> list[str]:
    subprocess.run([PY, str(ROOT / "scripts/transcribe_local.py"), str(path), "--edit-dir", str(outdir),
                    "--model", "large-v3-turbo", "--language", "hi", "--force"], capture_output=True)
    j = json.load(open(outdir / "transcripts" / f"{path.stem}.json"))
    return [w.get("text", w.get("word", "")).strip(" ,.।?!") for w in j["words"] if w.get("text", w.get("word", "")).strip()]


def main():
    import librosa
    d = Path(sys.argv[1]); out = d / "finished"; out.mkdir(exist_ok=True); tmp = out / "_tmp"; tmp.mkdir(exist_ok=True)
    spec = json.load(open(d / "vo_lines.json"))
    log = {}
    for ln in spec["lines"]:
        i = ln["id"]; src = d / f"{i}.wav"; clean = tmp / f"{i}_clean.wav"
        subprocess.run([VS, "audio", "clean", str(src), "-o", str(clean), "--overwrite"], capture_output=True)
        if not clean.exists():
            shutil.copy(src, clean)
        y, sr = librosa.load(clean, sr=16000); h = 400
        db = np.array([20 * np.log10(np.sqrt(np.mean(y[k:k + h] ** 2)) + 1e-9) for k in range(0, len(y) - h, h)])
        _, vf, _ = librosa.pyin(y, fmin=70, fmax=400, sr=sr, frame_length=1024, hop_length=h)
        vf = vf[:len(db)]
        fv = next((k for k in range(len(vf) - 2) if vf[k] and vf[k + 1] and vf[k + 2]), 0)
        t_v = fv * h / sr; pre = float((db[:fv] > db.max() - 40).sum() * h / sr)
        final = out / f"{i}.wav"; action = "kept"
        if pre > 0.25:
            cut = max(0.0, t_v - 0.15); trial = tmp / f"{i}_cut.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{cut:.3f}", "-i", str(clean), "-af", "afade=t=in:d=0.015",
                            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le", str(trial)], check=True)
            w_full = words(clean, tmp / "asr_full"); w_cut = words(trial, tmp / "asr_cut")
            if w_full and w_cut and w_full[0] == w_cut[0]:
                shutil.copy(trial, final); action = f"cut {cut:.2f}s"
            else:
                action = f"cut would drop '{w_full[0] if w_full else '?'}': kept uncut"
        if not final.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clean), "-af", "afade=t=in:d=0.015", "-ar", "48000",
                            "-ac", "1", "-c:a", "pcm_s24le", str(final)], check=True)
        dur = librosa.get_duration(path=str(final))
        log[i] = {"first_voiced_s": round(float(t_v), 3), "unvoiced_pre_s": round(pre, 3), "action": action, "dur_s": round(dur, 3)}
        print(f"{i:12} voice {t_v:4.2f}s pre {pre:4.2f}s → {action:40} {dur:5.2f}s")
    json.dump(log, open(out / "FINISH.json", "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
