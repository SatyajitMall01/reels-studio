#!/usr/bin/env python3
"""Radio edit v3: the scored lines (tools/score_lines.py) placed on the song guide, with what the research says a
human recording has and a TTS stem lacks (analysis/vo_research/*.md):
  - a continuous room-tone bed (pink, HP 80 Hz, LP 5 kHz) at about −64 dBFS RMS: no digital silence between lines;
  - 2–3 breaths (no breath before the hook): a soft inhale before L3, the fullest before L5, a faint exhale before L6.
    Synthesised locally: white noise through the vocal-tract envelope (LPC) of the voice's own vowels, band-limited
    250 Hz–6 kHz, with an inhale or exhale envelope; levels relative to the next line's speaking level;
  - a light post chain on the VO: high-pass 75 Hz, −2 dB at 420 Hz, compression 2.5:1 for 2–4 dB, no presence boost;
  - the VO normalised to −16 LUFS (true peak −1.5 dB), as it will be exported for Instagram;
  - the song at the director's upload level (20 %).
Writes audio/vo/vo_stem_v3.wav (VO + breaths + room tone: the _IG audio before SFX), renders/previews/
voice-led-pilot_radio_v3.wav (+ phone mp4), analysis/radio_v3_lines.json.

Usage: .venv/bin/python projects/voice-led-pilot/tools/assemble_v3.py projects/voice-led-pilot/analysis/radio_v3.json
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np
import scipy.signal as ss
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
SR = 48000
FONT = "/System/Library/Fonts/Supplemental/Baskerville.ttc"
ROMAN = {"L1": "Ek hafte tak maine akele baithe aadmiyon ko film kiya.",
         "L2": "Footpath pe, Scooter pe, Dukaan mein.",
         "L3": "Koi kuch kehta nahi. Bas baithe rehte hain.",
         "L4": "Duniya bhaagti rehti hai, woh ruke rehte hain.",
         "L5": "Phir… maine camera neeche kiya.",
         "L6": "Main bhi unmein se ek hoon."}


def load(p: Path) -> np.ndarray:
    y, sr = sf.read(p)
    if y.ndim > 1:
        y = y.mean(axis=1)
    if sr != SR:
        y = librosa.resample(y, orig_sr=sr, target_sr=SR)
    return y


def breath(voice: np.ndarray, dur: float, kind: str, seed: int) -> np.ndarray:
    """Noise shaped by the voice's own vowel envelope (LPC 18), band 250 Hz–6 kHz, inhale/exhale envelope, peak 1."""
    hop = int(0.02 * SR)
    frames = [voice[i:i + hop] for i in range(0, len(voice) - hop, hop)]
    energy = np.array([np.sqrt(np.mean(f ** 2)) for f in frames])
    picks = np.argsort(energy)[-12:]
    a = np.mean([librosa.lpc(frames[i] * np.hanning(hop), order=18) for i in picks], axis=0)
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    x = ss.lfilter([1.0], a, rng.standard_normal(n + 2048))[2048:]
    b, aa = ss.butter(4, [250 / (SR / 2), 6000 / (SR / 2)], btype="band")
    x = ss.filtfilt(b, aa, x)
    t = np.linspace(0, 1, n)
    if kind == "inhale":   # rises through the breath, short release
        env = np.clip(t / 0.35, 0, 1) ** 1.5 * np.clip((1 - t) / 0.15, 0, 1) ** 0.8
    else:                  # exhale: quick onset, long decay
        env = np.clip(t / 0.08, 0, 1) * (1 - t) ** 1.8
    x = x * env
    return x / np.max(np.abs(x))


def main(cfg_path: Path) -> None:
    cfg = json.loads(cfg_path.read_text())
    man = json.loads((REEL / cfg["vo_manifest"]).read_text())
    by_id = {x["id"]: x for x in man["lines"]}
    end = cfg["end_s"]
    n = int(end * SR)
    vo = np.zeros(n)
    lines, allvoice = [], []
    for lid, start in cfg["place"].items():
        y = load(ROOT / by_id[lid]["file"])
        a = int(start * SR)
        vo[a:a + len(y)] += y[: max(0, n - a)]
        allvoice.append(y)
        tr = (ROOT / by_id[lid]["file"]).parent / "transcripts" / f"{lid}.json"
        words = []
        if tr.exists():
            d = json.loads(tr.read_text())
            w = d.get("words") or [x for sg in d.get("segments", []) for x in sg.get("words", [])]
            words = [{"t": round(start + float(x["start"]), 3), "w": (x.get("text") or x.get("word", "")).strip()}
                     for x in w if x.get("type", "word") == "word"]
        lines.append({"id": lid, "start": start, "end": round(start + len(y) / SR, 3), "peak": float(np.max(np.abs(y))), "words": words})
    for x, y in zip(lines, lines[1:]):
        if x["end"] > y["start"] + 1e-3:   # a room tail may run under the next piece's lead-in; a voice must not
            print(f"  note: {x['id']} tail runs {x['end'] - y['start']:.2f} s under {y['id']}")
    voice = np.concatenate(allvoice)
    # breaths: end `lead` s before the next line starts
    br = np.zeros(n)
    for i, b in enumerate(cfg.get("breaths", [])):
        nxt = next(l for l in lines if l["id"] == b["before"])
        x = breath(voice, b["dur"], b["kind"], seed=11 + i)
        # level: the breath's RMS sits `below_db` under the next line's speaking level (median RMS of its voiced
        # 20 ms frames); the reference reels' inhales average 31–42 dB under (AI_VOICE_HUMANISATION.md §1.3)
        ny = load(ROOT / by_id[b["before"]]["file"])
        fr = int(0.02 * SR)
        rms = np.array([np.sqrt(np.mean(ny[k:k + fr] ** 2)) for k in range(0, len(ny) - fr, fr)])
        speak = np.median(rms[rms > np.max(rms) * 10 ** (-30 / 20)])
        x *= speak * 10 ** (-b["below_db"] / 20) / np.sqrt(np.mean(x[x != 0] ** 2))
        stop = nxt["start"] - b.get("lead", 0.07)
        a = int((stop - b["dur"]) * SR)
        br[a:a + len(x)] += x
        b["placed_at"] = round(stop - b["dur"], 3)
    ver = cfg.get("version", "v3")
    tmp = REEL / "audio" / "vo" / "_v3_vo_dry.wav"
    sf.write(tmp, vo + br, SR, subtype="PCM_24")
    # light post chain on VO + breaths
    chain = cfg.get("vo_chain", "highpass=f=75:poles=2,equalizer=f=420:t=q:w=1.2:g=-2,"
                                "acompressor=threshold=-21dB:ratio=2.5:attack=12:release=140:knee=4:detection=rms:makeup=1.5")
    post = REEL / "audio" / "vo" / "_v3_vo_post.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", chain, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le", str(post)], check=True)
    y = load(post)[:n]
    # loudness: the VO as it will be exported for Instagram (−16 LUFS, true peak −1.5 dB), before the room tone
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(post), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    import re
    cur = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
    gain = cfg.get("vo_lufs", -16.0) - cur
    lim = REEL / "audio" / "vo" / "_v3_vo_lim.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(post), "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled", "-ar", str(SR), "-c:a", "pcm_s24le", str(lim)], check=True)
    y = load(lim)[:n]
    lim.unlink()
    print(f"VO {cur:.1f} → {cfg.get('vo_lufs', -16.0)} LUFS ({gain:+.1f} dB), limiter −1.5 dB")
    # room tone bed under everything
    rng = np.random.default_rng(5)
    white = rng.standard_normal(n + SR)
    b, a = ss.butter(1, 0.02)                       # crude pink-ish tilt
    pink = ss.lfilter([1, -0.97], [1], np.cumsum(white) * 0.02)[SR:] + white[SR:] * 0.15
    bh, ah = ss.butter(2, 80 / (SR / 2), "high")
    bl, al = ss.butter(2, 5000 / (SR / 2), "low")
    pink = ss.filtfilt(bl, al, ss.filtfilt(bh, ah, pink))
    pink *= 10 ** (cfg.get("room_tone_dbfs", -64) / 20) / np.sqrt(np.mean(pink ** 2))
    fi = int(0.3 * SR)
    pink[:fi] *= np.linspace(0, 1, fi)
    pink[-fi:] *= np.linspace(1, 0, fi)
    stem = y + pink
    ver = cfg.get("version", "v3")
    stem_path = REEL / "audio" / "vo" / f"vo_stem_{ver}.wav"
    sf.write(stem_path, stem, SR, subtype="PCM_24")
    tmp.unlink()
    post.unlink()
    # mix with the song at the upload level
    prev = REEL / "renders" / "previews"
    radio = prev / f"voice-led-pilot_radio_{ver}.wav"
    fs = end - cfg["music_fade_s"]
    dip = ""
    if cfg.get("music_dip"):   # the music steps down under the confession (preview only: Instagram plays its song at one level)
        dd = cfg["music_dip"]
        lo = 10 ** (dd["db"] / 20)
        a0, a1 = dd["at"], dd["at"] + dd.get("ramp", 0.6)
        dip = f",volume='if(lt(t,{a0}),1,if(lt(t,{a1}),1-(t-{a0})/({a1}-{a0})*(1-{lo:.4f}),{lo:.4f}))':eval=frame"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(REEL / cfg["music"]), "-i", str(stem_path), "-filter_complex",
                    f"[0:a]atrim=0:{end},volume={cfg['music_gain']}{dip},afade=t=out:st={fs}:d={cfg['music_fade_s']},aformat=sample_rates={SR}:channel_layouts=stereo[m];"
                    f"[1:a]aformat=sample_rates={SR}:channel_layouts=stereo[v];[m][v]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89[o]",
                    "-map", "[o]", "-t", str(end), str(radio)], check=True)
    (REEL / "analysis" / f"radio_{ver}_lines.json").write_text(json.dumps({"end_s": end, "lines": lines, "breaths": cfg.get("breaths", [])},
                                                                       ensure_ascii=False, indent=1))
    im = Image.new("RGB", (1080, 1920), (14, 14, 16))
    d = ImageDraw.Draw(im)
    big, small, tiny = ImageFont.truetype(FONT, 76), ImageFont.truetype(FONT, 38), ImageFont.truetype(FONT, 32)
    d.text((540, 260), f"Radio edit {ver}", font=big, fill=(245, 230, 200), anchor="mm")
    d.text((540, 350), cfg.get("card_subtitle", ""), font=small, fill=(170, 170, 170), anchor="mm")
    yy = 600
    for ln in lines:
        d.text((90, yy), f"{ln['start']:5.1f}s", font=tiny, fill=(150, 150, 150), anchor="lm")
        d.text((220, yy), ROMAN.get(ln["id"], ln["id"]), font=small, fill=(225, 225, 225), anchor="lm")
        yy += 120
    png = prev / f"voice-led-pilot_radio_{ver}.png"
    im.save(png)
    mp4 = prev / f"voice-led-pilot_radio_{ver}_phone.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "25", "-i", str(png), "-i", str(radio),
                    "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
                    "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", str(mp4)], check=True)
    for ln in lines:
        print(f"{ln['id']} {ln['start']:6.2f}–{ln['end']:6.2f}  {ROMAN.get(ln['id'], ln['id'])}")
    for b in cfg.get("breaths", []):
        print(f"breath ({b['kind']}, {b['dur']} s, −{b['below_db']} dB) at {b['placed_at']} before {b['before']}")
    print(f"→ {stem_path.relative_to(REEL)}, {radio.relative_to(REEL)}, {mp4.relative_to(REEL)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
