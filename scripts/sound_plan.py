#!/usr/bin/env python3
"""Sound plan: cut sound effects INTO the music, on the picture.

From sound-study-01: built, measured and twice reviewed by HQ in projects/sound-study-01/tools, then moved into
scripts/ with every planned number as it was. STUDY.md, CUE_FILE.md, PREGATE_FUSED.md, tools/… and analysis/… named
below are in that folder. Opt-in: a reel that never runs this is planned and checked exactly as before.

The studio's rule is "SFX on A2 at −14…−18 dB, music on A3": one level per effect, on its picture event, wherever the
song is. The director hears that as effects stuck on top of the song. This plans each effect against the song under
it, renders the result, and checks it. Measured basis (STUDY.md; tools/derive_constants.py on analysis/refs):
  - 42 music-led references (speech < 0.20), 827 cuts: a cut lands on a top-10 % music onset 53.1 % of the time,
    42.5 % by chance; that onset's strength peaks +0.47 frame after the cut (median; p25–p75 −0.65…+1.36);
  - 16 of the 42 pull the music out for 0.19–0.43 s (median 0.27 s, 23.9 dB down); 85 % of those end on a hit;
  - a top-10 % hit cut lifts the mix +3.9 dB over the second before (median of 439; p25–p75 +1.5…+6.3).

Time. Every sound here is in EXPORT time: what the viewer hears. Premiere (puja-night-2 v6d, all 14 effects,
tools/shipped_stems.py) snaps a clip's start to the nearest frame (a tie to the later one) and its AAC export plays
all audio, music included, 21.33 ms late (1024 samples at 48 kHz). So a clip at timeline time S sounds at
snap(S) + delay. Picture events (cuts) are in picture time, as in the EDL.

Per effect (`cut-in`), each step reported in PLAN.md:
  1 anchor   its sync point (a hit's attack; a whoosh's or riser's peak) goes on the strongest top-10 % music onset
             within ±2 frames of the picture event, refined to the attack on the 48 kHz waveform; else on a beat
             within ±2 frames; else on the event, flagged OFF-MUSIC. A music attack more than a frame from the cut is
             a picture NOTE for the director, never an automatic re-cut (CLAUDE.md §1).
  2 repeats  the same kind within one bar of the last kept one is dropped. A cue marked `big` is always kept.
  3 room     baked music only: before a `big` boom / hit, or one a riser leads into, the music drops out for half a
             beat (0.19–0.43 s) at −24 dB, back on the hit. One drop-out per moment (hits within 2 frames share it);
             never over another effect's first 250 ms or another drop-out (it is shortened to clear them, and skipped,
             with a note, under 0.19 s); never before 0 s. With Instagram's library audio (`ig-audio`) the song can't
             be edited: no drop-out.
  4 pitch    a tonal effect (clear 30–500 Hz peak at its hit, ≥ 10 dB over the band) is resampled to the nearest of
             the song's tonic, fifth or the bass note at the hit (±6 st), then measured again.
  5 level    hit / boom: the mix rises +3.9 dB; where the song already rises that much, or there's under 0.3 s of
             song before the hit to measure (the reel's first moments), +3 dB in its own band only.
             whoosh +6, swish +3 dB in its band; riser 3 dB under the song before the moment. Floor: sfx_sync's own
             test (PSR ≥ 15) at plan time; a boom or hit under PSR 9 is marked `fused` (never raised to pass) and
             gets a band check instead (scripts/fused_check.py).
  6 phase    a low hit (its band under 200 Hz) is moved ±6 ms at most to the spot where it adds to the song's low end
             instead of cancelling it; its band gain at slips of ±5…±40 ms is reported. One frame can swing it 11 dB.
  7 tail     60 ms fade, ending before the next effect and the next music hit (an untuned sound) or accent (tuned).
  8 placing  the file starts on a frame of the TIMELINE (`start_frame`; 23.976 / 29.97 are 24000/1001, 30000/1001);
             the sub-frame offset is in its head, so Premiere's snap can't move it. A start before 0 s trims the head.
             Files are written at −3 dBFS peak (sfx_prep.py's rule: one clip level means the same for every file); the
             level is the clip's `gain_db`.
  fused      a fused hit gets what the export must show in its band, and the plan's mix WITHOUT it around the hit
             (fused_ref/<id>.wav), so fused_check.py can take the plan away and find the hit's own sound: its frame,
             that it's the planned sound, its level (PREGATE_FUSED.md).
Input checks: every field is type- and range-checked before anything runs (ids become file names: letters, digits and
. _ @ + - only, and nothing is written outside -o); all problems come back as one plain message.
`on-top` renders the same cues the old way through the placement model: each file as placed, at its dB, untouched.

Input, for a reel: its sound cue file (CUE_FILE.md) beside its EDL. The EDL gives the shot times (any of the studio's
six timings); the cue file gives the music, the effects, each one's moment (`at`: the cut into a shot, or a time) and
`big`. No studio EDL carries an effect's kind, so the EDL alone isn't enough. Input for the study's A/B: a plan JSON
  {"fps": 25, "dur": 55.6,
   "music": {"file": "...", "in": 105.579, "start": 0, "gain_db": -3.04, "mode": "baked" | "ig-audio",
             "time_base": "export" | "timeline"},      (export: `in` already aligned to the export's sound)
   "premiere": {"export_delay_s": 0.021333}, "beats": "beats.json" (song time), "natural": {"file": "..."} (optional),
   "cues": [{"id", "kind", "file", "event", "start" (old timeline start), "gain_db" (old level), "big"}]}
  kinds: hit, boom, swish, whoosh, riser, shutter, pop. A missing field is one plain message, never a traceback.

Outputs in -o: plan.json, PLAN.md, sfx/<id>.wav, cues.json (whole reel: fps, timeline starts and frames, clip levels,
drop-outs as A3 keyframes, fused checks; sfx_sync.py reads its `cues` as a cue sheet), mix_on-top.wav, mix_cut-in.wav.
--window A,B: both windows loudness-matched (−14 LUFS, same limiter), sfx_sync and the fused check on each;
--on-top-audio <export> takes the A side from a real export; --picture <export> writes ab.mp4 (A, a card, B) at that
export's frame rate and size.

Usage, for a reel session (from the studio root), once the director has approved the effect list:
  ./.venv/bin/python scripts/sound_plan.py run --cues projects/<reel>/analysis/sound_cues_v4.json \
        -o projects/<reel>/analysis/sound_v4 --cues-out projects/<reel>/analysis/sfx_cues_v4.json \
        [--mode ig-audio] [--export-delay 0.021333]
  --cues      the cue file the session writes beside edl_v4.json (CUE_FILE.md)
  --cues-out  cues.json written a second time, at the path the pregate is given:
                  ./.venv/bin/python scripts/pregate.py <export> … --sfx-cues projects/<reel>/analysis/sfx_cues_v4.json
              sfx_sync.py finds each effect from it and fused_check.py reads the fused ones. Its paths (sfx/,
              fused_ref/) are from the studio root, so the copy works anywhere, and the -o folder has to stay.
              It is refused when it names an input file (the cue file is sound_cues_v4.json; this list is
              sfx_cues_v4.json).
  Then read PLAN.md and place each sfx/<id>.wav by cues.json: its `start_frame`, its `gain_db`, the A3 keyframes.
The study's A/B, from a hand-written plan JSON:
  ./.venv/bin/python scripts/sound_plan.py run plan_in.json -o <dir> [--window 27,43]
        [--on-top-audio <export>] [--picture <export>]
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def _studio_root(start: Path) -> Path:
    """the studio root is the first folder up from here that holds scripts/sfx_sync.py (here in the study's tools/,
    or scripts/ itself once promoted)"""
    for p in (start, *start.parents):
        if (p / "scripts" / "sfx_sync.py").exists():
            return p
    sys.exit(f"sound_plan.py: no studio root (a folder with scripts/sfx_sync.py) above {start}")


ROOT = _studio_root(HERE)
sys.path.insert(0, str(ROOT / "scripts"))
from sfx_sync import BAND_EDGES, SEARCH_S, TEMPLATE_MAX_S, band_energy, gcc_phat  # noqa: E402  (the pregate's own test)

SR = 48000
ASR, AHOP = 22050, 128           # music analysis: 5.8 ms onset resolution
DROP_DB = -24.0                  # references: median drop-out depth −23.9 dB
DROP_MIN, DROP_MAX = 0.19, 0.43  # references: drop-out p25–p75
HIT_WINDOW_S = 0.25              # a hit's own stretch (level, band and fused checks): no drop-out may cover another's
MIN_BEFORE_S = 0.3               # the lift needs this much song before the hit; less (the reel's first moments): weight rule
SILENCE_DB = -60.0               # song quieter than this (43 ms level) counts as "no song" (a song that starts late)
MATCH_FRAMES = 6                 # fused_check matches a fused hit's own sound ±6 frames around its plan time
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._@+-]{0,63}$")
HIT_LIFT_DB = 3.9                # derive_constants.py: music-led cuts on a top-10 % hit, median of 439
HIT_WEIGHT_BAND_DB = 3.0         # where the song already lifts that much, the effect adds weight in its band only
BAND_TARGET = {"whoosh": 6.0, "swish": 3.0, "shutter": 3.0, "pop": 0.0}
FOUND_PSR, FOUND_RAISE_MAX = 15.0, 9    # sfx_sync's "found" line; a whoosh at +3 in its band was buried (PSR 4.6)
FUSED_BELOW_PSR = 9.0                   # sfx_sync's "matched by level" line (8) plus 1
FOUND_MAX_OFF_S = 0.06                  # 1.5 frames at 25 fps: inside sfx_sync's 2-frame rule, with margin
AUDIBLE_FLOOR_DB = -12.0                # an effect's loudest 43 ms no lower than the song's median level there − 12 dB
FILE_PEAK_DB = -3.0                     # sfx_prep.py's peak: one clip level means the same for every file
PHASE_MAX_S, PHASE_STEP_S = 0.006, 0.00025
LOW_BAND_HZ = 200.0
SLIPS_MS = (-40, -20, -10, -5, 0, 5, 10, 20, 40)
TONAL_PROMINENCE_DB = 10.0
KIND = {   # sync point, longest tail after the sync point (s), may be tonal
    "hit": ("attack", 0.6, True), "boom": ("attack", 1.5, True), "swish": ("peak", 0.25, False),
    "whoosh": ("peak", 0.5, False), "riser": ("peak", 0.7, True), "shutter": ("attack", 0.25, False),
    "pop": ("attack", 0.2, False)}
MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
FONTS = ["/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf",
         "/Library/Fonts/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]


class InputError(Exception):
    """a problem with the input files: printed as a plain message, never a traceback"""


def id_problem(i) -> str | None:
    """a cue id becomes a file name: letters, digits and . _ @ + - only, no path separators, no '..'"""
    if not isinstance(i, str) or not i:
        return "needs a text `id`"
    if "/" in i or "\\" in i or ".." in i:
        return f"id {i!r} has a path separator or '..': it becomes a file name"
    if not SAFE_ID.match(i):
        return f"id {i!r}: use letters, digits and . _ @ + - (up to 64, not starting with one of . _ @ + -)"
    return None


def file_stem(i: str) -> str:
    if id_problem(i):
        raise InputError(id_problem(i))
    return i.replace("@", "_at_")


def inside(root: Path, p: Path) -> Path:
    """every file the plan writes must resolve inside -o"""
    if not p.resolve().is_relative_to(root.resolve()):
        raise InputError(f"refusing to write {p}: outside the output folder {root}")
    return p


def media_dur(path: Path) -> float | None:
    q = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    try:
        return float(q.stdout.strip())
    except ValueError:
        return None


def num(errs: list, where: str, d: dict, key: str, default=None, lo=None, hi=None, required=False):
    """a number from d[key]: absent → default (or an error if required); present but not a finite number, or out of
    [lo, hi] → an error in errs (one plain message at the end), and the default"""
    if not isinstance(d, dict) or key not in d:
        if required:
            errs.append(f"{where}: needs `{key}`")
        return default
    v = d[key]
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        errs.append(f"{where}: `{key}` must be a number (got {v!r})")
        return default
    if (lo is not None and v < lo) or (hi is not None and v > hi):
        errs.append(f"{where}: `{key}` {v:g} is out of range ({'' if lo is None else f'{lo:g}'}…{'' if hi is None else f'{hi:g}'})")
        return default
    return float(v)


def beats_problem(path: Path) -> str | None:
    if not path.exists():
        return f"beats file {path}: no such file"
    try:
        b = json.loads(path.read_text())
    except json.JSONDecodeError as x:
        return f"beats file {path}: not valid JSON ({x})"
    b = b.get("music", b) if isinstance(b, dict) else None
    bt = b.get("beat_times_s") if isinstance(b, dict) else None
    if not isinstance(bt, list) or not bt or not all(isinstance(t, (int, float)) and not isinstance(t, bool) for t in bt):
        return f"beats file {path}: needs a `beat_times_s` list of numbers (as gemini_audio_and_beat_analyzer.py writes)"
    return None


def norm_fps(f: float) -> float:
    """23.976 / 29.97 / 47.952 / 59.94 are the NTSC rates n·1000/1001 (Premiere's own); anything else as given"""
    for n in (24, 30, 48, 60):
        if abs(f - n * 1000 / 1001) < 0.005:
            return n * 1000 / 1001
    return float(f)


def res(p: str | Path) -> Path:
    p = Path(p)
    return p if p.is_absolute() else ROOT / p


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)


def decode(path: Path, start: float = 0.0, dur: float | None = None, sr: int = SR, ch: int = 2) -> np.ndarray:
    # -ss AFTER -i (decode, then skip): an input seek on an audio-only AAC file (.m4a) drops its first 1,024 samples
    # (21.3 ms; a click at 10 ms vanished) and lands 832–960 samples off later on. MP3 and MP4 with video were exact
    # either way (analysis/ss_check/, 2026-12-04). Decoding from 0 costs well under a second on a song.
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-i", str(path)]
    if start > 0:
        cmd += ["-ss", f"{start:.6f}"]
    if dur is not None:
        cmd += ["-t", f"{dur:.4f}"]
    cmd += ["-vn", "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"]
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode(errors="replace")[-200:])
    x = np.frombuffer(p.stdout, np.float32).astype(np.float64)
    return x.reshape(-1, ch) if ch > 1 else x


def write_wav(path: Path, x: np.ndarray, sr: int = SR, subtype: str = "PCM_24") -> None:
    import soundfile as sf
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), x.astype(np.float32), sr, subtype=subtype)


def peak_db(x: np.ndarray) -> float:
    return 20 * math.log10(max(float(np.abs(x).max()), 1e-9))


def snap(t: float, fps: float) -> float:
    """Premiere's clip-start snap, measured on puja-night-2: the nearest frame, a tie to the later one"""
    return math.floor(t * fps + 0.5 + 1e-9) / fps


def env_db(m: np.ndarray, win: int = 2048, hop: int = 512) -> tuple[np.ndarray, np.ndarray]:
    """short-term level (≈ 43 ms windows) of a mono 48 kHz signal: times, dB"""
    if len(m) < win:
        m = np.pad(m, (0, win - len(m)))
    n = 1 + (len(m) - win) // hop
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    e = np.sqrt(np.mean(m[idx] ** 2, axis=1))
    return (np.arange(n) * hop + win / 2) / SR, 20 * np.log10(np.maximum(e, 1e-7))


def to16(x48: np.ndarray) -> np.ndarray:
    from scipy.signal import resample_poly
    return resample_poly(x48, 1, 3)


def band_level16(x16: np.ndarray, lo: float, hi: float) -> float:
    """mean power (dB) of a mono 16 kHz stretch in one band, length-independent (Hann window). The same function
    measures the plan and the export (fused_check.py), at sfx_sync's own rate."""
    if len(x16) < 32:
        return -200.0
    w = np.hanning(len(x16))
    f = np.abs(np.fft.rfft(x16 * w)) ** 2
    fr = np.fft.rfftfreq(len(x16), 1 / 16000)
    return float(10 * np.log10(f[(fr >= lo) & (fr < hi)].sum() / (np.sum(w ** 2) * len(x16)) + 1e-20))


def fine_env16(x16: np.ndarray, hop: int = 16, win: int = 80) -> np.ndarray:
    """a sharp level curve for aligning an export to the plan: pre-emphasised (so hats and attacks, not the bass, set
    it), 5 ms windows every 1 ms, dB. fused_check.py finds the export's offset by matching it."""
    if len(x16) < win + 1:
        return np.zeros(0)
    y = x16[1:] - 0.97 * x16[:-1]
    e = np.sqrt(np.convolve(y * y, np.ones(win) / win, "valid")[::hop])
    return 20 * np.log10(np.maximum(e, 1e-7))


def band_env16(x16: np.ndarray, hop: int = 320, win: int = 640) -> list[float]:
    """broadband (80–7900 Hz) level every 20 ms, for the fused check's calibration"""
    out = []
    for i in range(0, max(1, len(x16) - win + 1), hop):
        out.append(round(band_level16(x16[i:i + win], BAND_EDGES[0], BAND_EDGES[-1]), 2))
    return out


# ── music ──────────────────────────────────────────────────────────────────────────────────────────────────────
class Music:
    def __init__(self, spec: dict, dur: float, beats_path: str | None, delay: float):
        import librosa
        self.spec, self.dur = spec, dur
        g = 10 ** (float(spec.get("gain_db", 0)) / 20)
        # where the song starts in export time
        self.t0 = float(spec.get("start", 0.0)) + (0.0 if spec.get("time_base") == "export" else delay)
        self.song_in = float(spec.get("in", 0.0))
        n = int(dur * SR)
        x = decode(res(spec["file"]), self.song_in, max(0.0, dur - self.t0)) * g
        lead = int(round(self.t0 * SR))
        self.x = np.zeros((n, 2))
        m = min(len(x), n - lead)
        if m > 0:
            self.x[lead:lead + m] = x[:m]
        self.mono = self.x.mean(axis=1)
        y = librosa.resample(self.mono.astype(np.float32), orig_sr=SR, target_sr=ASR)
        self.y22 = y
        on = librosa.onset.onset_strength(y=y, sr=ASR, hop_length=AHOP)
        frames = librosa.onset.onset_detect(onset_envelope=on, sr=ASR, hop_length=AHOP, backtrack=True, units="frames")
        peaks = librosa.onset.onset_detect(onset_envelope=on, sr=ASR, hop_length=AHOP, backtrack=False, units="frames")
        order = np.argsort(np.argsort(on))
        pct = 100.0 * order / max(len(on) - 1, 1)
        k = min(len(frames), len(peaks))
        self.onsets = [(float(frames[i] * AHOP / ASR), float(pct[peaks[i]])) for i in range(k)]
        self.beats, bar_s = [], None
        if beats_path and res(beats_path).exists():
            b = json.loads(res(beats_path).read_text())
            b = b.get("music", b)
            self.beats = [t - self.song_in + self.t0 for t in b.get("beat_times_s", []) if 0 <= t - self.song_in + self.t0 <= dur]
            bar_s = b.get("bar_s")
        if not self.beats:
            _, bt = librosa.beat.beat_track(onset_envelope=on, sr=ASR, hop_length=AHOP, units="time")
            self.beats = list(map(float, bt))
        db = np.diff(self.beats)
        self.beat_s = float(np.median(db)) if len(db) else 0.6
        self.bar_s = float(bar_s or 4 * self.beat_s)

    def onset_near(self, t: float, tol: float, min_pct: float = 90.0) -> tuple[float, float] | None:
        """the strongest top-(100 − min_pct) % onset within ±tol of t (then the nearest), refined to its attack"""
        c = [(abs(o - t), -p, o, p) for o, p in self.onsets if abs(o - t) <= tol and p >= min_pct]
        if not c:
            return None
        c.sort(key=lambda r: (r[1], r[0]))
        return self.refine(c[0][2]), c[0][3]

    def refine(self, t: float) -> float:
        """the onset's attack on the 48 kHz waveform: the last 1 ms window under 10 % of the climb before the peak,
        searched 20 ms before to 40 ms after. In a dense mix the first crossing is often noise at the window's edge
        (puja-night-2: 6 of 8 moved exactly −20 ms), so the climb that leads to the peak is used."""
        a, b = int(max(0, t - 0.02) * SR), int(min(self.dur, t + 0.04) * SR)
        m = self.mono[a:b]
        w = int(0.001 * SR)
        if len(m) < 4 * w:
            return t
        e = np.sqrt(np.convolve(m ** 2, np.ones(w) / w, "same"))
        k = int(np.argmax(e))
        b0 = max(w, int(0.015 * SR))
        base = float(np.median(e[:b0]))
        if k <= b0 or e[k] <= base * 1.5:
            return t
        below = np.nonzero(e[:k] < base + 0.1 * (e[k] - base))[0]
        if not len(below) or below[-1] + 1 < b0:
            return t
        return float((a + below[-1] + 1) / SR)

    def song_s(self, a: float, b: float) -> float:
        """seconds of the song (not silence: its 43 ms level over SILENCE_DB) between a and b"""
        a, b = max(0.0, a), min(self.dur, b)
        if b - a < 0.05:
            return 0.0
        t, d = env_db(self.mono[int(a * SR):int(b * SR)])
        return float((d > SILENCE_DB).sum() * 512 / SR)

    def next_hit(self, t: float, min_pct: float = 90.0) -> float | None:
        later = [o for o, p in self.onsets if o > t and p >= min_pct]
        return min(later) if later else None

    def bass_note(self, t: float) -> tuple[int | None, float]:
        seg = self.mono[int(t * SR):int((t + 0.4) * SR)]
        if len(seg) < SR // 10:
            return None, 0.0
        n = 8 * len(seg)
        f = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        band = (fr >= 30) & (fr <= 250)
        mb = 20 * np.log10(np.maximum(f[band], 1e-12))
        i = int(np.argmax(mb))
        return int(round(69 + 12 * np.log2(fr[band][i] / 440))) % 12, float(mb[i] - np.median(mb))

    def key(self, t: float, span: float = 8.0) -> tuple[int, str, float]:
        import librosa
        a, b = int(max(0, t - span) * ASR), int(min(self.dur, t + span) * ASR)
        ch = librosa.feature.chroma_cqt(y=self.y22[a:b], sr=ASR, hop_length=512).mean(axis=1)
        best = (-2.0, 0, "major")
        for k in range(12):
            for prof, mode in ((MAJOR, "major"), (MINOR, "minor")):
                r = float(np.corrcoef(ch, np.roll(prof, k))[0, 1])
                if r > best[0]:
                    best = (r, k, mode)
        return best[1], best[2], round(best[0], 3)


# ── one sound effect ────────────────────────────────────────────────────────────────────────────────────────────
def sync_point(x: np.ndarray, kind: str) -> float:
    """seconds into the file: a hit's attack (first 5 ms window within 20 dB of its peak), or the envelope peak"""
    m = np.abs(x).mean(axis=1) if x.ndim > 1 else np.abs(x)
    w = int(0.005 * SR)
    # causal: each window ends at its sample. A centred window "hears" an instant attack 2.5 ms early once silence
    # sits in front of it (a padded head), so the same sound measured 2.4 ms apart with and without its head.
    e = np.sqrt(np.convolve(m ** 2, np.ones(w) / w, "full")[: len(m)])
    if KIND[kind][0] == "peak":
        s = np.convolve(e, np.ones(int(0.03 * SR)) / int(0.03 * SR), "same")
        return float(np.argmax(s) / SR)
    k = int(np.argmax(e))
    above = np.nonzero(e[:k + 1] >= e[k] * 0.1)[0]
    return float(above[0] / SR) if len(above) else float(k / SR)


def pitch_of(x: np.ndarray, at: float | None = None, dur: float = 0.3) -> tuple[float | None, float]:
    """dominant 30–500 Hz peak and its prominence over the band median (dB), over [at, at+dur] or the loudest 300 ms"""
    m = x.mean(axis=1) if x.ndim > 1 else x
    w = int(dur * SR)
    if len(m) < w:
        m = np.pad(m, (0, w - len(m)))
    k = int(at * SR) if at is not None else int(np.argmax(np.convolve(m ** 2, np.ones(w), "valid")))
    k = min(max(0, k), len(m) - w)
    seg = m[k:k + w] * np.hanning(w)
    f = np.abs(np.fft.rfft(seg, 8 * w))
    fr = np.fft.rfftfreq(8 * w, 1 / SR)
    band = (fr >= 30) & (fr <= 500)
    fb, mb = fr[band], 20 * np.log10(np.maximum(f[band], 1e-12))
    i = int(np.argmax(mb))
    return float(fb[i]), float(mb[i] - np.median(mb))


def shift_semitones(x: np.ndarray, n: float) -> np.ndarray:
    """resample so it plays n semitones higher (and shorter), like tape"""
    if abs(n) < 1e-6:
        return x
    import librosa
    tgt = int(round(SR / 2 ** (n / 12)))
    return np.stack([librosa.resample(x[:, c].astype(np.float32), orig_sr=SR, target_sr=tgt) for c in range(x.shape[1])],
                    1).astype(np.float64)


def fade_tail(x: np.ndarray, end_s: float, fade_s: float = 0.06) -> np.ndarray:
    n = min(len(x), max(1, int(end_s * SR)))
    y = x[:n].copy()
    f = min(int(fade_s * SR), n)
    if f > 1:
        y[-f:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, f)))[:, None]
    return y


def band_ratio_db(sfx: np.ndarray, mus: np.ndarray) -> np.ndarray:
    """per sfx_sync band: SFX energy over music energy (dB) over the SFX's loudest 250 ms, at 16 kHz"""
    s16, m16 = to16(sfx), to16(mus)
    w = min(int(0.25 * 16000), len(s16))
    j = int(np.argmax(np.convolve(s16 ** 2, np.ones(w), "valid")))
    bs, bm = band_energy(s16[j:j + w]), band_energy(m16[j:j + w])
    r = 10 * np.log10(np.maximum(bs, 1e-20) / np.maximum(bm, 1e-20))
    return np.where(bs > bs.max() * 1e-3, r, -99.0)


def found_psr(bed: np.ndarray, sfx: np.ndarray, start_s: float) -> float:
    """sfx_sync's own test at plan time, searched the way the pregate searches: the effect's waveform (its first
    TEMPLATE_MAX_S) inside the real mix (bed, mono 48 kHz, the whole reel, plus the effect at start_s), ±SEARCH_S
    around its start. Searching only its own stretch missed look-alike hits in the song (a noise burst over noise
    hats passed here and failed in the export)."""
    s48 = sfx[: int(TEMPLATE_MAX_S * SR)]
    a = int(round((start_s - SEARCH_S) * SR))
    b = int(round((start_s + SEARCH_S) * SR)) + len(s48)
    win = np.zeros(b - a)
    lo, hi = max(0, a), min(len(bed), b)
    if hi > lo:
        win[lo - a:hi - a] = bed[lo:hi]
    place(win[:, None], sfx[:, None], start_s - a / SR)
    s = to16(s48)
    s = s - s.mean()
    seg = to16(win)
    if len(seg) < len(s) or np.sqrt(np.mean(s * s)) < 1e-6:
        return 0.0
    k, psr = gcc_phat(seg, s)
    off_s = k / 16000 - SEARCH_S
    # sfx_sync fails a match more than 2 frames off: a strong peak on a look-alike song hit is not "found" (a pop
    # at −40 dB matched the next kick's click 2.4 frames later at PSR 21.6)
    return psr if abs(off_s) <= FOUND_MAX_OFF_S else 0.0


def jump_db(mix_mono: np.ndarray, a: float, ref_a: float) -> float:
    """the references' lift: loudest 43 ms in [a, a+0.25] minus the median level in [ref_a−1.0, ref_a−0.05].
    NaN when there's under MIN_BEFORE_S of song before ref_a (a hit in the reel's first moments): the caller must
    treat that as "no lift to measure", never compare it."""
    if ref_a - 0.05 - max(0.0, ref_a - 1.0) < MIN_BEFORE_S:
        return float("nan")
    lo = max(0.0, ref_a - 1.1)
    t, d = env_db(mix_mono[int(lo * SR):int((a + 0.35) * SR)])
    t = t + lo
    aft, bef = (t >= a) & (t <= a + 0.25), (t >= ref_a - 1.0) & (t <= ref_a - 0.05)
    if not aft.any() or not bef.any():
        return float("nan")
    return float(d[aft].max() - np.median(d[bef]))


def finite(v: float, nd: int = 2) -> float | None:
    """a number for JSON: NaN / inf (nothing to measure) become null, never NaN in plan.json"""
    return round(float(v), nd) if v is not None and np.isfinite(v) else None


def clean(o):
    """every NaN / inf in a result tree becomes null, so plan.json is valid JSON whatever a measure returned"""
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (float, np.floating)):
        return float(o) if np.isfinite(o) else None
    return o


def place(buf: np.ndarray, x: np.ndarray, start_s: float) -> slice:
    """add x into buf at start_s (export time, may be fractional samples: rounded); returns the slice used"""
    a = int(round(start_s * SR))
    i0 = max(0, -a)
    a = max(0, a)
    e = min(len(buf), a + len(x) - i0)
    if e > a:
        buf[a:e] += x[i0:i0 + e - a]
    return slice(a, max(a, e))


# ── input: the reel's EDL (shot times) + its sound cue file (the effects) ─────────────────────────────────────
# No studio EDL carries an effect's kind or `big` (0 of 107, HQ review 2026-12-03), so the effects come from a cue
# file the reel session writes beside its EDL (CUE_FILE.md). The EDL gives only the shots' timeline times; the studio's
# EDLs time them six ways, all read here.
SHOT_TIMES = (("start", "end"), ("rec_in", "rec_out"), ("seq_in", "seq_out"), ("t0", "t1"))


def load_json(path: Path, what: str):
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        raise InputError(f"{what} {path}: no such file") from None
    except json.JSONDecodeError as x:
        raise InputError(f"{what} {path}: not valid JSON ({x})") from None


def edl_shots(edl: Path, fps_hint=None) -> tuple[float, float, list[dict]]:
    """(fps, runtime, [{n, start, end}]) from any studio EDL shape: `shots` or `rows` (or a bare list), each timed by
    start/end, rec_in/rec_out, seq_in/seq_out, t0/t1, rec [in, out], startF/endF (frames) or dur (back to back).
    Every problem is collected into one plain message."""
    e = load_json(edl, "EDL")
    top = e if isinstance(e, dict) else {}
    shots = e if isinstance(e, list) else (e.get("shots") or e.get("rows") or [] if isinstance(e, dict) else [])
    if not shots:
        raise InputError(f"EDL {edl}: no `shots` or `rows` list")
    errs: list[str] = []
    fk = next((k for k in ("fps", "reel_fps", "seq_fps") if top.get(k) is not None), None)
    fps = num(errs, f"EDL {edl.name}", top, fk, lo=1, hi=240) if fk else None
    if fps is None and fps_hint is not None:
        fps = num(errs, "cue file", {"fps": fps_hint}, "fps", lo=1, hi=240)
    fps = norm_fps(fps) if fps else None
    out, t = [], 0.0
    for i, s in enumerate(shots, 1):
        if not isinstance(s, dict):
            errs.append(f"EDL {edl.name}: shot {i} isn't an object")
            continue
        n = s.get("n", i)
        w = f"EDL {edl.name}: shot {n}"
        st = en = None
        for k0, k1 in SHOT_TIMES:
            if s.get(k0) is not None:
                st, en = num(errs, w, s, k0, lo=0), num(errs, w, s, k1, lo=0)
                break
        else:
            if isinstance(s.get("rec"), list) and s["rec"]:
                r2 = {"rec in": s["rec"][0], "rec out": s["rec"][1] if len(s["rec"]) > 1 else None}
                st, en = num(errs, w, r2, "rec in", lo=0), (num(errs, w, r2, "rec out", lo=0) if r2["rec out"] is not None else None)
            elif s.get("startF") is not None:
                if not fps:
                    errs.append(f"{w} is timed in frames (startF) and the EDL has no fps: give `fps` in the cue file")
                    continue
                sf, ef = num(errs, w, s, "startF", lo=0), num(errs, w, s, "endF", lo=0)
                st, en = (None if sf is None else sf / fps), (None if ef is None else ef / fps)
        if st is None:
            st = t                                           # back to back
        if en is None:
            d = num(errs, w, s, "dur", lo=0)
            if d is None:
                if "dur" not in s:
                    errs.append(f"{w} has no end (start/end, rec_in/rec_out, seq_in/seq_out, t0/t1, rec, startF/endF or dur)")
                continue
            en = st + d
        if en < st:
            errs.append(f"{w} ends ({en:g} s) before it starts ({st:g} s)")
        out.append({"n": n, "start": st, "end": en})
        t = en
    if not fps:
        errs.append(f"EDL {edl.name}: no frame rate (fps, reel_fps or seq_fps): give `fps` in the cue file")
    dk = next((k for k in ("runtime", "runtime_s", "end") if top.get(k) is not None), None)
    dur = num(errs, f"EDL {edl.name}", top, dk, lo=0) if dk else (out[-1]["end"] if out else 0.0)
    if not errs and (not dur or dur <= 0):
        errs.append(f"EDL {edl.name}: the edit has zero length")
    if errs:
        raise InputError("\n  ".join(errs))
    return fps, float(dur), out


def find_path(p, base: Path) -> Path:
    """a path in a cue file: relative to the studio root (as in every studio EDL), or to the cue file's own folder"""
    q = Path(str(p))
    if q.is_absolute():
        return q
    return res(q) if res(q).exists() or not (base / q).exists() else base / q


def spec_from_cue_file(cue_path: Path, edl_arg: Path | None, a) -> dict:
    """the plan spec from a reel's cue file (CUE_FILE.md) and its EDL. Every problem, here and in validate_spec, is
    collected and raised as one plain message: a missing or wrong-typed field never reaches a traceback."""
    c = load_json(cue_path, "cue file")
    if not isinstance(c, dict):
        raise InputError(f"cue file {cue_path}: must be an object with `music` and `cues`")
    base = cue_path.parent
    edl = edl_arg or (find_path(c["edl"], base) if isinstance(c.get("edl"), str) and c["edl"] else None)
    if edl is None:
        raise InputError(f"cue file {cue_path}: names no EDL: add \"edl\" or pass --edl")
    fps, dur, shots = edl_shots(edl, c.get("fps"))
    by_n = {str(s["n"]): s for s in shots}
    errs: list[str] = []
    m = c.get("music") if isinstance(c.get("music"), dict) else {}
    if not m.get("file"):
        errs.append("`music` needs at least {\"file\": ...} (the song on A3, as on the timeline)")
    mode = a.mode or m.get("mode") or "baked"
    cues = []
    raw = c.get("cues")
    if not isinstance(raw, list) or not raw:
        errs.append("`cues` must be a list with at least one effect")
        raw = []
    for i, q in enumerate(raw, 1):
        if not isinstance(q, dict):
            errs.append(f"cue {i}: must be an object")
            continue
        name = q.get("id") if q.get("id") is not None else f"cue{i}"
        w = f"{name}" if isinstance(name, str) else f"cue {i}"
        at, ev = q.get("at"), None
        if isinstance(at, dict) and "cut" in at:
            s = by_n.get(str(at["cut"]))
            fr = num(errs, w, at, "frames", default=0.0, lo=-1000, hi=1000)
            if s is None:
                errs.append(f"{w}: `at.cut` {at['cut']!r} is no shot in {edl.name} (shots {', '.join(map(str, by_n))})")
            else:
                ev = s["start"] + fr / fps
        elif isinstance(at, dict) and "t" in at:
            ev = num(errs, f"{w}: `at`", at, "t")
        else:
            errs.append(f"{w}: needs `at`: {{\"cut\": <shot n>}} (the cut into that shot) or {{\"t\": <seconds>}}")
        was = q.get("was") if isinstance(q.get("was"), dict) else {}
        if q.get("was") is not None and not isinstance(q.get("was"), dict):
            errs.append(f"{w}: `was` must be an object {{start, gain_db}}")
        cues.append({"id": name, "kind": q.get("kind"),
                     "file": str(find_path(q["file"], base)) if isinstance(q.get("file"), str) and q["file"] else q.get("file"),
                     "in": q.get("in", 0), "event": ev, "big": bool(q.get("big")),
                     "start": was.get("start"), "gain_db": was.get("gain_db"), "_at_bad": ev is None})
    beats = m.get("beats") or c.get("beats") or (str(a.beats) if a.beats else None)
    nat = c.get("natural") if isinstance(c.get("natural"), dict) else ({"file": a.natural} if a.natural else None)
    prem = dict(c.get("premiere") or {}) if isinstance(c.get("premiere"), dict) else {}
    if a.export_delay is not None:
        prem["export_delay_s"] = a.export_delay
    spec = {"fps": fps, "dur": dur, "cuts": [round(s["start"], 6) for s in shots if s["start"] > 0],
            "beats": str(find_path(beats, base)) if isinstance(beats, str) and beats else beats,
            "music": {"file": str(find_path(m["file"], base)) if isinstance(m.get("file"), str) and m.get("file") else m.get("file"),
                      **{k: m[k] for k in ("in", "start", "gain_db") if k in m}, "mode": mode, "time_base": "timeline"},
            "premiere": prem,
            "natural": ({**nat, "file": str(find_path(nat["file"], base))} if isinstance(nat.get("file"), str) else nat) if nat else None,
            "cues": cues, "from": {"cue_file": rel(cue_path), "edl": rel(edl)}}
    validate_spec(spec, f"cue file {cue_path}", errs)
    return spec


def validate_spec(spec: dict, src: str, errs: list[str] | None = None) -> None:
    """every field the plan reads, for both inputs (a cue file, a plan JSON): types, ranges, files. All problems are
    raised together as one plain message. On success the numbers are floats and spec["notes"] says what was assumed."""
    errs = [] if errs is None else errs
    notes: list[str] = []
    if not isinstance(spec, dict):
        raise InputError(f"{src}: must be a JSON object")
    fps = num(errs, "plan", spec, "fps", lo=1, hi=240, required=True)
    dur = num(errs, "plan", spec, "dur", lo=0.05, hi=3600, required=True)
    durs: dict[str, float | None] = {}

    def length(f: str) -> float | None:
        if f not in durs:
            durs[f] = media_dur(res(f))
        return durs[f]

    def file_ok(where: str, f) -> bool:
        if not isinstance(f, str) or not f:
            errs.append(f"{where}: needs `file`")
            return False
        if not res(f).exists():
            errs.append(f"{where}: file {rel(res(f))}: no such file")
            return False
        if length(f) is None:
            errs.append(f"{where}: file {rel(res(f))}: not a sound ffmpeg can read")
            return False
        return True

    m = spec.get("music")
    if not isinstance(m, dict):
        errs.append("needs `music` (an object with `file`)")
        m = {}
    m_ok = file_ok("music", m.get("file")) if m else False
    for k, lo, hi in (("in", 0, None), ("start", 0, 3600), ("gain_db", -60, 24)):
        m[k] = num(errs, "music", m, k, default=0.0, lo=lo, hi=hi)
    if m_ok and m["in"] is not None and m["in"] >= length(m["file"]):
        errs.append(f"music: `in` {m['in']:g} s is past the song's end ({length(m['file']):.2f} s)")
    if m.get("mode", "baked") not in ("baked", "ig-audio"):
        errs.append(f"music: `mode` {m.get('mode')!r} must be \"baked\" (the song is in the export) or \"ig-audio\" "
                    "(Instagram adds it at upload)")
    if m.get("time_base", "timeline") not in ("timeline", "export"):
        errs.append(f"music: `time_base` {m.get('time_base')!r} must be \"timeline\" or \"export\"")
    prem = spec.get("premiere") if isinstance(spec.get("premiere"), dict) else {}
    spec["premiere"] = {**prem, "export_delay_s": num(errs, "premiere", prem, "export_delay_s", default=0.0, lo=0, hi=0.2)}
    b = spec.get("beats")
    if b is not None:
        if not isinstance(b, str) or not b:
            errs.append(f"beats: must be a file path (got {b!r})")
        elif beats_problem(res(b)):
            errs.append(beats_problem(res(b)))
    else:
        notes.append("no beats file: the beat grid is tracked from the song itself (librosa); give the song's beats.json "
                     "from gemini_audio_and_beat_analyzer.py for the grid the cut was made on")
    nat = spec.get("natural")
    if nat is not None:
        if not isinstance(nat, dict):
            errs.append("natural: must be an object {file, gain_db}")
        else:
            file_ok("natural", nat.get("file"))
            nat["gain_db"] = num(errs, "natural", nat, "gain_db", default=0.0, lo=-60, hi=24)
    if "fused_below_psr" in spec:
        spec["fused_below_psr"] = num(errs, "plan", spec, "fused_below_psr", lo=0, hi=10000)
    raw = spec.get("cues")
    if not isinstance(raw, list) or not raw:
        if not any("`cues`" in x for x in errs):
            errs.append("`cues` must be a list with at least one effect")
        raw = []
    seen = set()
    for i, q in enumerate(raw, 1):
        if not isinstance(q, dict):
            errs.append(f"cue {i}: must be an object")
            continue
        w = q["id"] if isinstance(q.get("id"), str) and q.get("id") else f"cue {i}"
        bad = id_problem(q.get("id"))
        if bad:
            errs.append(f"{w}: {bad}")
        elif q["id"] in seen:
            errs.append(f"{w}: the same id twice")
        seen.add(q.get("id"))
        if q.get("kind") not in KIND:
            errs.append(f"{w}: `kind` must be one of {', '.join(KIND)} (got {q.get('kind')!r})")
        q_in = num(errs, w, q, "in", default=0.0, lo=0)
        if file_ok(w, q.get("file")) and q_in is not None and q_in >= length(q["file"]):
            errs.append(f"{w}: `in` {q_in:g} s is past the end of {q['file']} ({length(q['file']):.2f} s)")
        q["in"] = q_in if q_in is not None else 0.0
        if not q.pop("_at_bad", False):
            ev = num(errs, w, q, "event", required=True)
            if ev is not None and dur is not None and not (0.0 <= ev <= dur):
                errs.append(f"{w}: its moment {ev:.3f} s is outside the reel (0–{dur:.2f} s)")
            q["event"] = ev
        for k, lo, hi in (("start", 0, 3600), ("gain_db", -60, 24)):
            if q.get(k) is not None:
                q[k] = num(errs, f"{w} (`was`/old placement)", q, k, lo=lo, hi=hi)
    # duplicate messages (a value checked twice) read once
    errs[:] = list(dict.fromkeys(errs))
    if errs:
        raise InputError(f"{src}:\n  " + "\n  ".join(errs))
    spec["fps"], spec["dur"], spec["music"] = fps, dur, m
    spec["notes"] = notes


# ── plan ───────────────────────────────────────────────────────────────────────────────────────────────────────
def plan(spec: dict, music: Music) -> list[dict]:
    fps = float(spec["fps"])
    mode = spec["music"].get("mode", "baked")
    cues = sorted(spec["cues"], key=lambda c: c["event"])
    out, last_kept = [], {}
    for c in cues:
        kind = c["kind"]
        x = decode(res(c["file"]), float(c.get("in", 0)))
        r = {"id": c["id"], "kind": kind, "file": c["file"], "in": float(c.get("in", 0)), "event": c["event"],
             "old_start": c.get("start"), "old_gain_db": c.get("gain_db"), "big": bool(c.get("big")), "notes": []}
        r["sync_in_file"] = round(sync_point(x, kind), 4)
        hit = music.onset_near(c["event"], 2.0 / fps)                                   # 1 anchor (±2 frames)
        if hit:
            anchor, how = hit[0], f"music onset (top {max(1, int(np.ceil(100 - hit[1])))} %)"
        else:
            nb = min(music.beats, key=lambda b: abs(b - c["event"])) if music.beats else None
            if nb is not None and abs(nb - c["event"]) <= 2.0 / fps:
                anchor, how = nb, "beat"
            else:
                anchor, how = c["event"], "OFF-MUSIC: no music hit or beat within 2 frames of the picture event"
        r.update({"anchor": round(anchor, 5), "anchored_on": how,
                  "anchor_minus_event_frames": round((anchor - c["event"]) * fps, 2)})
        if hit and abs(anchor - c["event"]) > 1.0 / fps:
            r["notes"].append(f"picture note for the director: the music's hit starts {(anchor - c['event']) * fps:+.1f} "
                              "frames from the cut. The sound stays on the music; the cut moves only if the director "
                              "asks (approved sections aren't re-cut, CLAUDE.md §1)")
        prev = last_kept.get(kind)                                                         # 2 repeats
        if not r["big"] and prev is not None and anchor - prev < music.bar_s - 0.05:
            r.update({"keep": False, "why": f"same kind {anchor - prev:.2f} s after the last one (< one bar, "
                                            f"{music.bar_s:.2f} s): the music already hits here"})
            out.append(r)
            continue
        r["keep"] = True
        last_kept[kind] = anchor
        out.append(r)
    kept = sorted((r for r in out if r["keep"]), key=lambda r: r["anchor"])
    # 3 room. One drop-out per moment, never over another effect's own stretch (its first HIT_WINDOW_S) or another
    # drop-out: two big hits 0.2 s apart had the second's drop-out mute the song under the first (which then fell to
    # −40 dB), and two on one anchor stacked to −48 dB. A riser leading into the hit plays inside the gap by design.
    same = 2.0 / fps
    drops: list[dict] = []
    for r in kept:
        lead = any(o["kind"] == "riser" and abs(o["anchor"] - r["anchor"]) <= same for o in kept)
        if r["kind"] not in ("boom", "hit") or not (r["big"] or lead):
            continue
        if mode != "baked":
            r["notes"].append("ig-audio: Instagram adds the song, so no drop-out is possible here")
            continue
        shared = next((d for d in drops if abs(d["to"] - r["anchor"]) <= same), None)
        if shared:
            r["notes"].append(f"shares the drop-out before {shared['for']} (one drop-out per moment)")
            continue
        d = float(np.clip(music.beat_s / 2, DROP_MIN, DROP_MAX))
        frm, why = r["anchor"] - d, ""
        blockers = [(o["anchor"] + HIT_WINDOW_S, o["id"]) for o in kept
                    if o is not r and o["kind"] != "riser" and o["anchor"] < r["anchor"] - same
                    and o["anchor"] + HIT_WINDOW_S > frm]
        blockers += [(p["to"], f"the drop-out before {p['for']}") for p in drops if p["to"] > frm]
        if frm < 0:
            blockers.append((0.0, "the start of the reel"))
        if blockers:
            frm, why = max(blockers)
        room = r["anchor"] - frm
        if room >= DROP_MIN and music.song_s(frm, r["anchor"]) < 0.5 * room:
            r["notes"].append("no drop-out: the song is silent before it (it hasn't started), so there's nothing to drop")
            continue
        if room < DROP_MIN:
            r["notes"].append(f"no drop-out: only {max(0.0, room):.2f} s of song before it (from {why}); "
                              f"a drop-out needs {DROP_MIN:.2f} s and never covers another effect or drop-out")
            continue
        if blockers:
            r["notes"].append(f"drop-out shortened to {room:.2f} s to clear {why}")
        r["dropout"] = {"from": round(frm, 5), "to": round(r["anchor"], 5), "len": round(room, 3), "db": DROP_DB}
        drops.append({"from": frm, "to": r["anchor"], "for": r["id"]})
    for r in kept:
        for o in kept:
            if r["kind"] == "riser" and o.get("dropout") and abs(o["anchor"] - r["anchor"]) <= 2.0 / fps:
                r["dropout_from"] = o["dropout"]["from"]
    return out


def build(spec: dict, music: Music, rows: list[dict], sfx_dir: Path) -> dict:
    """process every kept cue and return the mixes (export time)"""
    fps, dur = float(spec["fps"]), music.dur
    delay = float((spec.get("premiere") or {}).get("export_delay_s", 0.0))
    fused_below = float(spec.get("fused_below_psr", FUSED_BELOW_PSR))
    n = int(dur * SR)
    natural = np.zeros((n, 2))
    if spec.get("natural"):
        nx = decode(res(spec["natural"]["file"])) * 10 ** (float(spec["natural"].get("gain_db", 0)) / 20)
        natural[:min(n, len(nx))] = nx[:n]
    mus_cut = music.x.copy()
    env_all = np.ones(n)
    for r in rows:
        if r.get("keep") and r.get("dropout"):
            d = r["dropout"]
            a, b = int(d["from"] * SR), int(d["to"] * SR)
            g = 10 ** (d["db"] / 20)
            env = np.ones(n)
            env[a:b] = g
            ramp = min(int(0.010 * SR), b - a)
            env[a:a + ramp] = np.linspace(1, g, ramp)
            back = min(int(0.003 * SR), b - a)
            env[b - back:b] = np.linspace(g, 1, back)
            env_all = np.minimum(env_all, env)       # never stacks: the deepest drop-out at any moment is the drop-out
    mus_cut *= env_all[:, None]
    kept = sorted((r for r in rows if r.get("keep")), key=lambda r: r["anchor"])
    sfx_cut = np.zeros((n, 2))
    placed: dict[str, tuple[slice, np.ndarray]] = {}
    for i, r in enumerate(kept):
        x = decode(res(r["file"]), r["in"])
        cc = float(np.corrcoef(x[:, 0], x[:, 1])[0, 1]) if x[:, 0].std() > 0 and x[:, 1].std() > 0 else 1.0
        if cc < -0.3:                       # a phone speaker sums to mono: channels that cancel play the louder one
            x = np.repeat(x[:, [int(np.argmax((x ** 2).sum(axis=0)))]], 2, axis=1)
            r["notes"].append(f"channels cancel in mono (r {cc:.2f}): louder channel on both")
        sp0 = sync_point(x, r["kind"])                                                     # 4 pitch
        f0, prom = pitch_of(x, sp0)
        fe, _ = pitch_of(x, sp0 + 0.3)
        r["pitch"] = {"f0_hz": round(f0, 1) if f0 else None, "prominence_db": round(prom, 1)}
        if f0 and fe and abs(12 * np.log2(fe / f0)) >= 1.0 and len(x) / SR > sp0 + 0.45:
            r["pitch"]["glide"] = f"{f0:.0f} → {fe:.0f} Hz over its next 0.3 s (tuned at the hit)"
        if KIND[r["kind"]][2] and f0 and prom >= TONAL_PROMINENCE_DB:
            tonic, mode, conf = music.key(r["anchor"])
            bass, bprom = music.bass_note(r["anchor"])
            midi = 69 + 12 * np.log2(f0 / 440)
            pc = int(round(midi)) % 12
            tgt = {tonic, (tonic + 7) % 12} | ({bass} if bass is not None and bprom >= TONAL_PROMINENCE_DB else set())
            sh = min((d for d in range(-6, 7) if (pc + d) % 12 in tgt), key=abs)
            sh_fine = sh + (round(midi) - midi)
            x = shift_semitones(x, sh_fine)
            k = 2 ** (-sh_fine / 12)
            f1, _ = pitch_of(x, sync_point(x, r["kind"]), 0.3 * k)
            m1 = 69 + 12 * np.log2(f1 / 440)
            r["pitch"].update({"note": NOTES[pc], "music_key": f"{NOTES[tonic]} {mode} (r {conf})",
                               "music_bass": None if bass is None else f"{NOTES[bass]} ({bprom:.0f} dB)",
                               "shift_semitones": round(sh_fine, 2), "to": NOTES[(pc + sh) % 12],
                               "after": f"{NOTES[int(round(m1)) % 12]} {100 * (m1 - round(m1)):+.0f} cents ({f1:.1f} Hz)"})
        else:
            r["pitch"]["note"] = "untuned (noise-like or not a tonal kind)"
        sp = sync_point(x, r["kind"])
        nxt = [o["anchor"] for o in kept[i + 1:] if o["anchor"] > r["anchor"] + 2.0 / fps]   # 7 tail
        hit = music.next_hit(r["anchor"] + 0.12, 97.0 if "shift_semitones" in r["pitch"] else 90.0)
        limits = [r["anchor"] + KIND[r["kind"]][1]] + [t - 1.0 / fps for t in nxt[:1]] + ([hit - 0.02] if hit else [])
        end_tl = max(min(limits), r["anchor"] + 0.08)
        x = fade_tail(x, sp + (end_tl - r["anchor"]))
        r["tail_ends"] = round(end_tl, 3)
        # 5 level, on the unplaced sound (x starts at its own t = 0; its sync point sp lands on the anchor)
        es = r["anchor"] - sp                                                          # export start of the file
        bed = mus_cut + natural + sfx_cut
        seg = slice(max(0, int(round(es * SR))), min(n, int(round(es * SR)) + len(x)))
        tmp = np.zeros((seg.stop - seg.start, 2))
        place(tmp, x, es - seg.start / SR)
        xs = tmp
        xm, bed_m, mus_here = xs.mean(axis=1), bed[seg].mean(axis=1), mus_cut[seg].mean(axis=1)
        if r["kind"] in ("hit", "boom"):
            ref_a = r["dropout"]["from"] if r.get("dropout") else r["anchor"]
            # a lift needs song before the hit: none in the reel's first moments, or before a song that starts late
            # (a song starting at 3 s read "+121.3 dB" against the silence before it)
            own = (jump_db(bed.mean(axis=1), r["anchor"], ref_a)
                   if music.song_s(ref_a - 1.0, ref_a - 0.05) >= MIN_BEFORE_S else float("nan"))
            no_before = not np.isfinite(own)
            r["song_own_lift_db"] = None if no_before else round(own, 1)
            if no_before or own >= HIT_LIFT_DB:
                # weight in the hit's STRONGEST band (by its own energy): the band with the biggest ratio can be one the
                # song leaves empty, which set a harmonic test boom to the −40 dB floor
                s16 = to16(xm)
                w = min(int(0.25 * 16000), len(s16))
                j = int(np.argmax(np.convolve(s16 ** 2, np.ones(w), "valid")))
                kb = int(np.argmax(band_energy(s16[j:j + w])))
                gdb = float(HIT_WEIGHT_BAND_DB - band_ratio_db(xm, mus_here)[kb])
                floor = float(np.median(env_db(bed_m)[1]) + AUDIBLE_FLOOR_DB - env_db(xm)[1].max())
                gdb = max(gdb, floor)
                said = (f"under {MIN_BEFORE_S:.1f} s of song before it (the reel's first moments, or the song "
                        "hasn't started), so no lift to measure" if no_before
                        else f"the song already lifts {own:+.1f} dB here")
                r["level_rule"] = (f"{said}: weight only, {HIT_WEIGHT_BAND_DB:+.0f} dB over the "
                                   f"music in its strongest band ({BAND_EDGES[kb]:.0f}–{BAND_EDGES[kb + 1]:.0f} Hz), audible floor "
                                   f"{AUDIBLE_FLOOR_DB:+.0f} dB")
            else:
                add = HIT_LIFT_DB - own
                t_b, d_b = env_db(bed_m)
                w_hit = (t_b + seg.start / SR >= r["anchor"]) & (t_b + seg.start / SR <= r["anchor"] + 0.25)
                lo, hi = -40.0, 6.0
                for _ in range(24):
                    mid = (lo + hi) / 2
                    _, d_t = env_db(bed_m + xm * 10 ** (mid / 20))
                    lo, hi = (mid, hi) if d_t[w_hit].max() - d_b[w_hit].max() < add else (lo, mid)
                gdb = (lo + hi) / 2
                r["level_rule"] = f"the song lifts {own:+.1f} dB here, so the effect adds {add:+.1f} dB (target {HIT_LIFT_DB:+.1f})"
        elif r["kind"] == "riser":
            pre_end = int(r["dropout_from"] * SR) if r.get("dropout_from") else seg.start
            d_m = env_db(mus_cut.mean(axis=1)[max(0, pre_end - SR):max(pre_end, int(0.05 * SR))])[1]
            gdb = float(np.median(d_m) - 3.0 - env_db(xm)[1].max())
            r["level_rule"] = "riser's loudest moment 3 dB under the music's level before the moment"
        else:
            gdb = float(BAND_TARGET.get(r["kind"], 0.0) - band_ratio_db(xm, mus_here).max())
            r["level_rule"] = f"best band {BAND_TARGET.get(r['kind'], 0.0):+.0f} dB over the music there"
            # a band the song leaves empty makes "+x dB in its band" nearly silent: keep it audible against the song
            floor = float(np.median(env_db(bed_m)[1]) + AUDIBLE_FLOOR_DB - env_db(xm)[1].max())
            if gdb < floor:
                gdb = floor
                r["level_rule"] += f"; raised to the audible floor (loudest moment {AUDIBLE_FLOOR_DB:+.0f} dB under the song's median there)"
        if not np.isfinite(gdb):
            raise RuntimeError(f"{r['id']}: no level could be set ({r.get('level_rule', '')})")
        if gdb <= -40.0:
            r["notes"].append(f"level at the −40 dB floor (rule wanted {gdb:+.1f} dB): {r.get('level_rule', '')}. "
                              "Check it by ear or drop it")
        gdb = float(np.clip(gdb, -40.0, 6.0))
        bed_mono, x_mono = bed.mean(axis=1), x.mean(axis=1)
        psr = found_psr(bed_mono, x_mono * 10 ** (gdb / 20), es)
        raised = 0
        if r["kind"] in ("boom", "hit") and psr < fused_below:
            r["fused"] = True
            r["notes"].append(f"fused with the song's hit (PSR {psr:.1f}): sfx_sync can't separate it; checked in its band")
        while r["kind"] not in ("boom", "hit") and psr < FOUND_PSR and raised < FOUND_RAISE_MAX and gdb < 6.0:
            gdb += 1.0
            raised += 1
            psr = found_psr(bed_mono, x_mono * 10 ** (gdb / 20), es)
        r["psr"] = round(psr, 1)
        if r["kind"] not in ("boom", "hit") and psr < FOUND_PSR:
            r["notes"].append(f"buried: sfx_sync can't find it even {raised} dB up (PSR {psr:.1f}); "
                              "the song has look-alike sounds here: pick another sound or drop it")
        if raised:
            r["level_rule"] += f"; raised {raised} dB so sfx_sync finds it (PSR {psr:.1f})"
        if gdb >= 6.0:
            r["notes"].append("level capped at +6 dB: the sound is too small for this spot; pick a fuller one")
        r["gain_db_total"] = round(gdb, 2)
        x = x * 10 ** (gdb / 20)
        # 6 phase: a low hit goes where it adds to the song's low end, ±6 ms at most
        k_band = int(np.argmax(band_energy(to16(x.mean(axis=1)))))
        lo_hz, hi_hz = float(BAND_EDGES[k_band]), float(BAND_EDGES[k_band + 1])
        r["band_hz"] = [round(lo_hz), round(hi_hz)]
        shift = 0.0
        if r["kind"] in ("boom", "hit") and hi_hz <= LOW_BAND_HZ + 1:
            w = slice(int(r["anchor"] * SR), min(n, int((r["anchor"] + 0.25) * SR)))
            bed_w = bed[w].mean(axis=1)
            xmono = x.mean(axis=1)

            def band_gain(dt: float) -> float:
                loc = np.zeros(w.stop - w.start)
                place(loc[:, None], xmono[:, None], es + dt - w.start / SR)
                return band_level16(to16(bed_w + loc), lo_hz, hi_hz)
            grid = np.arange(-PHASE_MAX_S, PHASE_MAX_S + 1e-9, PHASE_STEP_S)
            vals = [band_gain(d) for d in grid]
            shift = float(grid[int(np.argmax(vals))])
            without = band_level16(to16(bed_w), lo_hz, hi_hz)
            r["phase"] = {"band_hz": [round(lo_hz), round(hi_hz)], "moved_ms": round(1000 * shift, 2),
                          "adds_db_at_slip_ms": {str(s): round(band_gain(shift + s / 1000) - without, 1) for s in SLIPS_MS}}
            sl = [v for s, v in r["phase"]["adds_db_at_slip_ms"].items() if abs(int(s)) <= 10]
            if max(sl) - min(sl) > 6.0:
                r["notes"].append(f"phase-sensitive: a ±10 ms slip changes what it adds in {round(lo_hz)}–{round(hi_hz)} Hz "
                                  f"by {max(sl) - min(sl):.0f} dB; keep the frame-aligned file and check the export")
        es += shift
        # 8 placing: the clip starts on a TIMELINE frame; the sub-frame rest goes into the file's head
        tl = es - delay                                                                   # timeline start wanted
        f_idx = math.floor(tl * fps + 1e-9)
        if f_idx < 0:
            trim = -tl
            x = x[int(round(trim * SR)):]
            r["notes"].append(f"it would start {trim:.3f} s before 0 s: {trim:.3f} s of its head trimmed")
            f_idx, tl, es = 0, 0.0, delay
        s_frame = f_idx / fps
        head = int(round((tl - s_frame) * SR))
        x = np.vstack([np.zeros((head, 2)), x])
        # unrounded to the nanosecond: at 29.97 / 23.976 fps a frame isn't a round number of ms, and rounding to 10 µs
        # moved starts off their frame (the test failed 7 cases there). start_frame is the frame Premiere places it on.
        r["start_frame"] = int(f_idx)
        r["start"] = round(s_frame, 9)                                                     # Premiere timeline
        r["export_start"] = round(s_frame + delay, 9)                                      # where it sounds
        sl = place(sfx_cut, x, r["export_start"])
        placed[r["id"]] = (sl, x[: sl.stop - sl.start].copy())
        r["band_over_music_db"] = round(float(band_ratio_db(xm * 10 ** (gdb / 20), mus_here).max()), 1)
        # one clip level means the same for every file: the file peaks at −3 dBFS and the clip's gain_db is the level
        norm = FILE_PEAK_DB - peak_db(x)
        r["gain_db"] = round(-norm, 2)
        r["sfx_file"] = rel(inside(sfx_dir.parent, sfx_dir / f"{file_stem(r['id'])}.wav"))
        write_wav(res(r["sfx_file"]), x * 10 ** (norm / 20))
    # fused hits: what the export must show, measured at 16 kHz like sfx_sync. Two readings (fused_check.py):
    #  - the band: what the hit adds in its own band, as heard (with / without, calibrated on the song before it);
    #  - the sound itself: the plan's mix WITHOUT the hit is kept around it (fused_ref/<id>.wav), so the check can
    #    subtract it from the export and match what's left against the hit's own file, ±MATCH_FRAMES. That reads its
    #    timing and that it is the planned sound: the band alone passed a boom 4 frames late and a 90 Hz tone.
    full = mus_cut + natural + sfx_cut
    ref_dir = sfx_dir.parent / "fused_ref"
    for r in kept:
        if not r.get("fused"):
            continue
        sl, xs = placed[r["id"]]
        without = full.copy()
        without[sl] -= xs
        lo_hz, hi_hz = r["band_hz"]
        t, dur_h = r["anchor"], 0.25
        rf, rt = max(0.0, t - 1.3), max(0.0, t - 0.5)
        f16, w16 = to16(full.mean(axis=1)), to16(without.mean(axis=1))
        cut = lambda y, a, b: y[int(a * 16000):int(b * 16000)]  # noqa: E731
        w_end = min(dur, t + dur_h + MATCH_FRAMES / fps + 0.05)
        ref_file = inside(sfx_dir.parent, ref_dir / f"{file_stem(r['id'])}.wav")
        write_wav(ref_file, cut(w16, rf, w_end), sr=16000, subtype="FLOAT")
        r["fused_check"] = {"t": round(t, 5), "dur": dur_h, "band_hz": [round(lo_hz), round(hi_hz)],
                            "with_db": round(band_level16(cut(f16, t, t + dur_h), lo_hz, hi_hz), 2),
                            "without_db": round(band_level16(cut(w16, t, t + dur_h), lo_hz, hi_hz), 2),
                            "ref_from": round(rf, 4), "ref_to": round(rt, 4),
                            "ref_band_db": round(band_level16(cut(f16, rf, rt), lo_hz, hi_hz), 2),
                            "ref_broad_db": round(band_level16(cut(f16, rf, rt), BAND_EDGES[0], BAND_EDGES[-1]), 2),
                            "env_from": round(rf, 4), "env_db": band_env16(cut(f16, rf, t + dur_h)),
                            # the stretch before the hit, 1 ms steps: where the export sits against the plan
                            "align_from": round(rf, 4), "align_hop_s": 0.001,
                            "align_env_db": [round(float(v), 1) for v in fine_env16(cut(f16, rf, rt))],
                            # the sound itself: the planned mix without it, and the hit as placed
                            "residual": {"without_file": rel(ref_file), "from": round(int(rf * 16000) / 16000, 6), "sr": 16000,
                                         "hit_file": r["sfx_file"], "hit_export_start": r["export_start"],
                                         "hit_gain_db": r["gain_db"], "fps": fps, "match_frames": MATCH_FRAMES}}
    # on top: every cue as placed (snapped + export delay), untouched, at its dB, music untouched
    sfx_top = np.zeros((n, 2))
    top_placed: dict[str, tuple[slice, np.ndarray]] = {}
    for r in rows:
        if r.get("old_start") is None:
            continue
        x = decode(res(r["file"]), r["in"]) * 10 ** ((r.get("old_gain_db") or 0) / 20)
        r["old_export_start"] = round(snap(r["old_start"], fps) + delay, 9)
        sl = place(sfx_top, x, r["old_export_start"])
        top_placed[r["id"]] = (sl, x[: sl.stop - sl.start].copy())
    return {"on-top": music.x + natural + sfx_top, "cut-in": full, "sfx_cut": sfx_cut, "sfx_top": sfx_top,
            "music_cut": mus_cut, "natural": natural, "top_placed": top_placed}


def band_readings(rows: list[dict], mixes: dict, real: np.ndarray | None) -> list[dict]:
    """each fused hit's band, read the same way on both sides: what the hit adds to its band over its first 250 ms
    (the mix with it minus the mix without it), in the cut-in rebuild, in the on-top rebuild (the shipped cue through
    the placement model), and on the real export, calibrated against the on-top rebuild by its broadband level over
    the stretch 1.3–0.5 s before (a check that the model matches the shipped mix)"""
    out = []
    on_top = mixes["on-top"]
    for r in rows:
        fc = r.get("fused_check")
        if not fc:
            continue
        lo, hi = fc["band_hz"]
        t, d = fc["t"], fc["dur"]
        rd = {"id": r["id"], "band_hz": fc["band_hz"], "t": t, "cut_in_adds_db": round(fc["with_db"] - fc["without_db"], 2)}
        cut = lambda y, a, b: to16(y[int(a * SR):int(b * SR)].mean(axis=1))  # noqa: E731
        if r["id"] in mixes["top_placed"]:
            sl, xs = mixes["top_placed"][r["id"]]
            wo = on_top.copy()
            wo[sl] -= xs
            w_with, w_wo = band_level16(cut(on_top, t, t + d), lo, hi), band_level16(cut(wo, t, t + d), lo, hi)
            rd["on_top_rebuild_adds_db"] = round(w_with - w_wo, 2)
            if real is not None:
                g = (band_level16(cut(real, t - 1.3, t - 0.5), BAND_EDGES[0], BAND_EDGES[-1])
                     - band_level16(cut(on_top, t - 1.3, t - 0.5), BAND_EDGES[0], BAND_EDGES[-1]))
                m = band_level16(cut(real, t, t + d), lo, hi) - g
                rd.update({"real_export_gain_db": round(g, 2), "real_export_adds_db": round(m - w_wo, 2),
                           "real_minus_on_top_rebuild_db": round(m - w_with, 2)})
        out.append(rd)
    return out


# ── loudness-matched window, checks, A/B ───────────────────────────────────────────────────────────────────────
def loudness(path: Path) -> tuple[float, float]:
    import re
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", e)[-1])


def window_mix(x: np.ndarray, w0: float, w1: float, out: Path, lufs: float = -14.0) -> dict:
    raw = out.with_name(out.stem + "_raw.wav")
    write_wav(raw, x[int(round(w0 * SR)):int(round(w1 * SR))])
    i0, _ = loudness(raw)
    g = lufs - i0
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af",
                    f"volume={g:.2f}dB,alimiter=limit=0.89:level=disabled:attack=1:release=50", "-ar", str(SR),
                    "-c:a", "pcm_s24le", str(out)], check=True)
    raw.unlink()
    i1, tp = loudness(out)
    return {"gain_db": round(g, 2), "lufs": i1, "true_peak": tp}


def run_sfx_sync(mix: Path, cues: list[dict], out: Path, fps: float) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    (out / "cues.json").write_text(json.dumps(cues, indent=1))
    subprocess.run([sys.executable, str(ROOT / "scripts/sfx_sync.py"), str(mix), "--cues", str(out / "cues.json"),
                    "-o", str(out), "--fps", f"{fps:g}"], capture_output=True, text=True)
    f = out / "sfx_sync.json"
    return json.loads(f.read_text()) if f.exists() else {"verdict": "DIDN'T RUN"}


def probe(path: Path) -> tuple[float, int, int]:
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate", "-of", "json", str(path)], capture_output=True, text=True)
    s = json.loads(p.stdout)["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return float(num) / float(den), int(s["width"]), int(s["height"])


def font(size: int, path: str | None):
    from PIL import ImageFont
    for f in ([path] if path else []) + FONTS:
        try:
            return ImageFont.truetype(f, size)
        except (OSError, TypeError):
            continue
    return ImageFont.load_default()


def concat_list(paths: list[Path]) -> str:
    """an ffmpeg concat list: each path single-quoted, with a ' inside written as '\\'' (a -o with an apostrophe
    broke the list)"""
    return "".join("file '" + str(p).replace("'", "'\\''") + "'\n" for p in paths)


def ab_video(picture: Path, w0: float, w1: float, wa: Path, wb: Path, out: Path, tmp: Path, font_path: str | None,
             la: str, lb: str) -> dict:
    from PIL import Image, ImageDraw
    fps, W, H = probe(picture)
    tmp.mkdir(parents=True, exist_ok=True)
    s = W / 1080
    for name, text in (("la.png", la), ("lb.png", lb)):
        im = Image.new("RGBA", (W, int(140 * s)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        f = font(int(52 * s), font_path)
        d.rounded_rectangle((40 * s, 30 * s, 60 * s + d.textlength(text, font=f) + 20 * s, 120 * s), int(18 * s), fill=(0, 0, 0, 170))
        d.text((60 * s, 45 * s), text, fill=(255, 255, 255, 255), font=f)
        im.save(tmp / name)
    im = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font(int(64 * s), font_path)
    y = H // 2 - int(80 * s)
    for line in ("Same picture, same sounds.", "Next: B, effects cut in."):
        d.text(((W - d.textlength(line, font=f)) / 2, y), line, fill=(235, 235, 235), font=f)
        y += int(90 * s)
    im.save(tmp / "card.png")
    # picture: three parts joined as video only; sound: one continuous WAV muxed once. Joining AAC segments put B's
    # sound 59 ms (1.5 frames) after its picture: every segment adds encoder padding.
    venc = ["-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-preset", "medium", "-b:v", "6M", "-r", f"{fps:g}"]
    dur, top = w1 - w0, int(H * 220 / 1920)
    for tag, lab in (("a", "la.png"), ("b", "lb.png")):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{w0:.3f}", "-t", f"{dur:.3f}", "-i", str(picture),
                        "-i", str(tmp / lab), "-filter_complex", f"[0:v]setsar=1[v];[v][1:v]overlay=0:{top}[o]",
                        "-map", "[o]", "-an", *venc, str(tmp / f"{tag}.mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", "1.2", "-i", str(tmp / "card.png"),
                    "-vf", "setsar=1", "-an", *venc, str(tmp / "card.mp4")], check=True)
    (tmp / "list.txt").write_text(concat_list([tmp / n for n in ("a.mp4", "card.mp4", "b.mp4")]))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"), "-c", "copy",
                    str(tmp / "video.mp4")], check=True)
    k = int(round(dur * SR))
    xa, xb = decode(wa)[:k], decode(wb)[:k]
    xa, xb = (np.pad(x, ((0, k - len(x)), (0, 0))) for x in (xa, xb))
    write_wav(tmp / "audio.wav", np.vstack([xa, np.zeros((int(1.2 * SR), 2)), xb]))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "video.mp4"), "-i", str(tmp / "audio.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(out)], check=True)
    return {"fps": fps, "size": [W, H], "b_starts_at": round(dur + 1.2, 3)}


def remeasure(rows: list[dict], mix: np.ndarray, sfx_only: np.ndarray, music_only: np.ndarray, music: Music, fps: float,
              style: str) -> list[dict]:
    out = []
    mono, mmono = mix.mean(axis=1), music_only.mean(axis=1)
    for r in rows:
        if style == "cut-in" and not r.get("keep"):
            continue
        if style == "on-top":
            if r.get("old_export_start") is None:
                continue
            sync = r["old_export_start"] + r["sync_in_file"]
        else:
            sync = r["anchor"]
        h = music.onset_near(sync, 3.0 / fps)
        a, b = int(max(0, sync - 0.3) * SR), min(len(mono), int((sync + 0.6) * SR))
        ref = music.mono if r["kind"] == "riser" else mmono
        br = band_ratio_db(sfx_only[a:b].mean(axis=1), ref[a:b])
        out.append({"id": r["id"], "sync_s": round(sync, 4),
                    "music_hit_offset_frames": None if not h else round((sync - h[0]) * fps, 2),
                    "on_music_hit_1f": bool(h and abs(sync - h[0]) <= 1.0 / fps),
                    "lift_db": finite(jump_db(mono, sync, r["dropout"]["from"] if style == "cut-in" and r.get("dropout") else sync), 1),
                    "best_band_over_music_db": round(float(br.max()), 1)})
    return out


def whole_reel_cues(rows: list[dict], delay: float, fps: float) -> dict:
    """for Premiere and the pregate: timeline starts (seconds and frame), clip levels, A3 drop-out keyframes, fused
    checks. sfx_sync.py reads its `cues` list as a cue sheet as it is."""
    kept = [r for r in rows if r.get("keep")]
    kf = lambda t: max(0.0, round(t - delay, 4))  # noqa: E731  (export time → timeline)
    return {"what": "sound_plan.py cue list: `start` is the Premiere timeline (export sounds it `export_delay_s` later), "
                    "`start_frame` the frame it sits on; `gain_db` is the clip Level (files peak at −3 dBFS)",
            "fps": fps, "export_delay_s": delay,
            "cues": [{"id": r["id"], "kind": r["kind"], "file": r["sfx_file"], "start": r["start"],
                      "start_frame": r["start_frame"], "in": 0.0,
                      "gain_db": r["gain_db"], **({"fused": True, "fused_check": r.get("fused_check")} if r.get("fused") else {})}
                     for r in kept],
            "a3_keyframes": [{"for": r["id"], "db": [[kf(r["dropout"]["from"] - 0.010), 0.0],
                                                     [kf(r["dropout"]["from"]), r["dropout"]["db"]],
                                                     [kf(r["dropout"]["to"] - 0.003), r["dropout"]["db"]],
                                                     [kf(r["dropout"]["to"]), 0.0]]}
                             for r in kept if r.get("dropout")]}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("plan_in", type=Path, nargs="?", help="a hand-written plan JSON (the study's A/B); reels use --cues")
    r.add_argument("--cues", type=Path, help="the reel's sound cue file (CUE_FILE.md); its EDL gives the shot times")
    r.add_argument("--edl", type=Path, help="the EDL, when the cue file doesn't name it")
    r.add_argument("--beats", type=Path)
    r.add_argument("--mode", choices=("baked", "ig-audio"), default=None, help="overrides the cue file's music mode")
    r.add_argument("--export-delay", type=float, default=None,
                   help="the export's audio delay (s); Premiere's AAC export, measured on puja-night-2: 0.021333")
    r.add_argument("--natural", help="a natural-sound stem (export time) added to both rebuilt mixes")
    r.add_argument("-o", "--out", type=Path, required=True)
    r.add_argument("--cues-out", type=Path, help="also write cues.json to this path, for the pregate's --sfx-cues "
                                                  "(projects/<reel>/analysis/sfx_cues_v<N>.json)")
    r.add_argument("--window", help="A,B seconds: loudness-matched A/B of this span")
    r.add_argument("--on-top-audio", type=Path, help="take the A (on top) side from this real export's sound")
    r.add_argument("--picture", type=Path, help="the reel export whose picture the A/B uses")
    r.add_argument("--font", help="a .ttf/.ttc for the A/B labels (default: the first system font found)")
    a = ap.parse_args()
    try:
        run(a)
    except InputError as x:
        sys.exit(f"sound_plan.py: {x}")
    except RuntimeError as x:              # ffmpeg couldn't read a file, or a level couldn't be set
        sys.exit(f"sound_plan.py: {x}")
    except Exception as x:                 # never a traceback for the editor; SOUND_PLAN_DEBUG=1 shows it
        import os
        if os.environ.get("SOUND_PLAN_DEBUG"):
            raise
        sys.exit(f"sound_plan.py: internal error, please report it with the input files: {type(x).__name__}: {x} "
                 "(SOUND_PLAN_DEBUG=1 shows where)")


def run(a) -> None:
    if a.cues_out and res(a.cues_out).resolve() in [res(p).resolve() for p in (a.cues, a.edl, a.plan_in) if p]:
        raise InputError(f"--cues-out {a.cues_out} is one of the input files and would be overwritten: give the list "
                         "for the pregate its own name (projects/<reel>/analysis/sfx_cues_v<N>.json)")
    if a.cues:
        spec = spec_from_cue_file(res(a.cues), res(a.edl) if a.edl else None, a)
    elif a.edl:
        raise InputError("--edl needs --cues: the effects come from the reel's sound cue file (CUE_FILE.md); "
                         "no studio EDL carries an effect's kind")
    elif a.plan_in:
        spec = load_json(a.plan_in, "plan")
        if isinstance(spec, dict):
            if a.export_delay is not None:
                spec["premiere"] = {**(spec.get("premiere") if isinstance(spec.get("premiere"), dict) else {}),
                                    "export_delay_s": a.export_delay}
            if a.mode and isinstance(spec.get("music"), dict):
                spec["music"]["mode"] = a.mode
            if a.beats:
                spec["beats"] = str(a.beats)
        validate_spec(spec, f"plan {a.plan_in}")
    else:
        raise InputError("give a plan JSON or --cues <the reel's sound cue file>")
    spec["fps"] = norm_fps(float(spec["fps"]))
    fps, dur = spec["fps"], float(spec["dur"])
    delay = float((spec.get("premiere") or {}).get("export_delay_s", 0.0))
    out = a.out if a.out.is_absolute() else ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    music = Music(spec["music"], dur, spec.get("beats"), delay)
    rows = plan(spec, music)
    mixes = build(spec, music, rows, out / "sfx")
    # float: a mix over 0 dBFS stays exact (24-bit clipped one and added harmonics in a boom's band: +13 dB)
    write_wav(out / "mix_on-top.wav", mixes["on-top"], subtype="FLOAT")
    write_wav(out / "mix_cut-in.wav", mixes["cut-in"], subtype="FLOAT")
    mix_peaks = {k: round(peak_db(mixes[k]), 2) for k in ("on-top", "cut-in")}
    (out / "cues.json").write_text(json.dumps(clean(whole_reel_cues(rows, delay, fps)), indent=1))
    if a.cues_out:                       # the same list at the path the pregate is given (--sfx-cues)
        res(a.cues_out).parent.mkdir(parents=True, exist_ok=True)
        res(a.cues_out).write_text((out / "cues.json").read_text())
    meas = {"on-top": remeasure(rows, mixes["on-top"], mixes["sfx_top"], music.x, music, fps, "on-top"),
            "cut-in": remeasure(rows, mixes["cut-in"], mixes["sfx_cut"], mixes["music_cut"], music, fps, "cut-in")}
    result = {"spec": spec, "fps": fps, "export_delay_s": delay, "bar_s": music.bar_s, "beat_s": music.beat_s,
              "cues": rows, "measured": meas, "mix_peak_dbfs": mix_peaks,
              "band_readings": band_readings(rows, mixes, decode(res(a.on_top_audio)) if a.on_top_audio else None)}
    if a.window:
        sys.path.insert(0, str(HERE))
        import fused_check as FC
        w0, w1 = map(float, a.window.split(","))
        win = {}
        sources = {"on-top": decode(res(a.on_top_audio)) if a.on_top_audio else mixes["on-top"], "cut-in": mixes["cut-in"]}
        for style in ("on-top", "cut-in"):
            wf = out / f"window_{style}.wav"
            win[style] = window_mix(sources[style], w0, w1, wf)
            win[style]["source"] = rel(res(a.on_top_audio)) if style == "on-top" and a.on_top_audio else f"{style} rebuild"
            if style == "on-top":
                cues = [{"id": r["id"], "file": r["file"], "start": round(r["old_export_start"] - w0, 5), "in": r["in"],
                         "gain_db": round((r.get("old_gain_db") or 0) + win[style]["gain_db"], 2)}
                        for r in rows if r.get("old_export_start") is not None and w0 <= r["old_export_start"] + r["sync_in_file"] < w1]
            else:
                cues = [{"id": r["id"], "file": r["sfx_file"], "start": round(r["export_start"] - w0, 6), "in": 0.0,
                         "gain_db": round(win[style]["gain_db"] + r["gain_db"], 2)}
                        for r in rows if r.get("keep") and not r.get("fused") and w0 <= r["anchor"] < w1]
            win[style]["sfx_sync"] = {k: v for k, v in run_sfx_sync(wf, cues, out / f"sync_{style}", fps).items()
                                      if k in ("verdict", "sounds")}
            win[style]["fused_check"] = FC.check(wf, result, w0)
        result["window"] = {"from": w0, "to": w1, **win}
        if a.picture:
            result["ab"] = {"file": rel(out / "ab.mp4"), **ab_video(
                res(a.picture), w0, w1, out / "window_on-top.wav", out / "window_cut-in.wav", out / "ab.mp4", out / "_ab",
                a.font, "A · effects on top" + (" (as shipped)" if a.on_top_audio else ""),
                "B · effects cut in" + (", no drop-out" if spec["music"].get("mode") == "ig-audio" else ""))}
    (out / "plan.json").write_text(json.dumps(clean(result), indent=1, default=float))
    write_md(result, out / "PLAN.md")
    print((out / "PLAN.md").read_text())


def write_md(res_: dict, path: Path) -> None:
    kept = [r for r in res_["cues"] if r.get("keep")]
    span = max(r["event"] for r in res_["cues"]) - min(r["event"] for r in res_["cues"]) if res_["cues"] else 0
    notes = [f"- {n}" for n in (res_.get("spec") or {}).get("notes", [])] + \
        [f"- {r['id']}: {n}" for r in kept for n in r.get("notes", [])]
    L = ["# Sound plan", "",
         f"Beat {res_['beat_s']:.3f} s · bar {res_['bar_s']:.3f} s · {res_['fps']:g} fps · export delay "
         f"{1000 * res_['export_delay_s']:.2f} ms · kept {len(kept)} of {len(res_['cues'])} effects "
         f"({30 * len(kept) / max(span, 30):.1f} per 30 s) · mix peaks: on top {res_['mix_peak_dbfs']['on-top']:+.1f}, "
         f"cut in {res_['mix_peak_dbfs']['cut-in']:+.1f} dBFS"
         + (" (over 0 dBFS: lower the master before export)" if max(res_['mix_peak_dbfs'].values()) > 0 else ""), "", *notes, "",
         "Levels: `vs file` is the gain on the original file (comparable with the old placement's dB); `clip` is the "
         "Premiere clip level on the processed file, which peaks at −3 dBFS.", "",
         "| cue | kind | picture event | anchored on | Δ frames | kept | drop-out | pitch | dB vs file (was) · clip | best band over music | phase | tail ends |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res_["cues"]:
        p = r.get("pitch", {})
        ps = (f"{p.get('note')} → {p.get('to')} ({p.get('shift_semitones'):+.2f} st; key {p.get('music_key')}; bass "
              f"{p.get('music_bass')}; after: {p.get('after')})") if "shift_semitones" in p else p.get("note", "")
        d, ph = r.get("dropout"), r.get("phase")
        phs = (f"moved {ph['moved_ms']:+.2f} ms; adds at slip −10/0/+10 ms: {ph['adds_db_at_slip_ms']['-10']}/"
               f"{ph['adds_db_at_slip_ms']['0']}/{ph['adds_db_at_slip_ms']['10']} dB") if ph else ""
        L.append(f"| {r['id']} | {r['kind']} | {r['event']:.2f} | {r['anchored_on']} | {r['anchor_minus_event_frames']:+.2f} | "
                 f"{'yes' if r['keep'] else 'no: ' + r.get('why', '')} | {'%.2f s at %g dB' % (d['len'], d['db']) if d else ''} | "
                 f"{ps} | {r.get('gain_db_total', '')} ({r.get('old_gain_db')}) · {r.get('gain_db', '')} | "
                 f"{r.get('band_over_music_db', '')} | {phs} | {r.get('tail_ends', '')} |")
    if res_.get("band_readings"):
        L += ["", "## Fused hits: what each adds to its own band (first 250 ms), on both sides", "",
              "| cue | band | cut-in rebuild | on-top rebuild (shipped placement) | real export | real − on-top rebuild |",
              "|---|---|---|---|---|---|"]
        L += [f"| {b['id']} | {b['band_hz'][0]}–{b['band_hz'][1]} Hz | {b['cut_in_adds_db']:+.1f} dB | "
              f"{b.get('on_top_rebuild_adds_db', float('nan')):+.1f} dB | {b.get('real_export_adds_db', float('nan')):+.1f} dB | "
              f"{b.get('real_minus_on_top_rebuild_db', float('nan')):+.1f} dB |" for b in res_["band_readings"]]
    for style in ("on-top", "cut-in"):
        m = res_["measured"][style]
        L += ["", f"## Measured in the rebuild, {style}: {len(m)} effects, {sum(x['on_music_hit_1f'] for x in m)} within 1 frame of a music onset", "",
              "| cue | sync s | music hit offset (frames) | lift (dB) | best band over music (dB) |", "|---|---|---|---|---|"]
        L += [f"| {x['id']} | {x['sync_s']} | {x['music_hit_offset_frames']} | {x['lift_db']} | {x['best_band_over_music_db']} |" for x in m]
    if "window" in res_:
        w = res_["window"]
        L += ["", f"## Window {w['from']}–{w['to']} s (loudness-matched)", ""]
        for style in ("on-top", "cut-in"):
            s = w[style]
            sounds = s["sfx_sync"].get("sounds", [])
            L.append(f"- **{style}** ({s['source']}): {s['lufs']} LUFS, true peak {s['true_peak']} dBTP; sfx_sync "
                     f"{s['sfx_sync'].get('verdict')}: " + "; ".join(f"{x['id']} {x['verdict']}" for x in sounds)
                     + "; fused check: " + ("; ".join(f"{x['id']} {x['verdict']} ({x['why']})" for x in s["fused_check"]) or "none"))
    path.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
