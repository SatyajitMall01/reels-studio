#!/usr/bin/env python3
"""pause_map.py: find a voice's pauses on the sound and plan one picture per line (v0.22).

A poem, a letter or slow narration keeps its own pauses, and picture cuts land inside them
(CLAUDE.md §4b, the v0.15 exception). Whisper's word times can't place those cuts: 93 % of its
word gaps are under 0.02 s. This reads the sound instead.

  ./.venv/bin/python scripts/pause_map.py <voice or video> -o <folder> [--fps 25]
      [--transcript words.json | --lines lines.txt] [--mode auto|energy|vad]
      [--min-pause 0.25] [--line-pause 0.5] [--cut-after 0.4]
      [--min-shot 1.6] [--max-shot 4.4] [--end S]

Writes pause_map.json, pause_map.md, pause_map.png and edl_skeleton.json (shots with no clips yet).

How it finds speech
  energy  a clean voice on its own: level against the voice's own loud parts (28 dB under them
          is a pause), so a breath falls inside the pause.
  vad     a voice over music or noise: Silero VAD (the copy inside faster-whisper, offline).
          It reads sung vocals as speech, and it can miss a pause the music fills.
  auto    finds the pauses with vad, then measures them: energy when they sit 34 dB or more under the voice
          (nothing fills them), else vad.

Other scripts can import load_audio, speech_segments, detect and cuts_in_pauses.
"""
import argparse
import json
import math
import pathlib
import statistics
import subprocess
import sys

import numpy as np

SR = 16000
WIN, HOP = 0.02, 0.01
ENERGY_DROP_DB = 28.0   # a pause sits this far under the voice's loud parts
AUTO_QUIET_DB = 34.0    # auto picks energy when the voice's pauses sit this far under it (nothing fills them)
AUTO_RANGE_DB = 40.0    # auto's fallback when VAD finds no pause to measure: energy only on a file this clean
MIN_TOP_DB = -60.0      # a file whose loud parts sit under this level is silent
BRIDGE_S, MIN_SEG_S = 0.12, 0.08
SOFT_DB, SOFT_MAX_S = 18.0, 0.6   # a short sound this far under the voice is a breath, not a word
EDGE_S = 0.08           # a cut stays at least this far before the next line
HOOK_CAP_S = 4.0        # CLAUDE.md §4a
TAIL_MIN_S, TAIL_MAX_S = 2.5, 4.5   # spoken-poem profile, rule 10


def r3(x):
    return round(float(x), 3)


def load_audio(path, sr=SR):
    """Mono float32 at `sr`, decoded by ffmpeg (audio or video file)."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr),
                        "-f", "s16le", "-"], capture_output=True)
    if p.returncode != 0 or not p.stdout:
        sys.exit(f"ffmpeg could not read audio from {path}: {p.stderr.decode(errors='replace')[:300]}")
    return np.frombuffer(p.stdout, dtype=np.int16).astype(np.float32) / 32768.0


def envelope_db(a, sr=SR):
    """RMS level in dB, 20 ms window every 10 ms. Frame i covers [i*HOP, i*HOP + WIN]."""
    w, h = int(sr * WIN), int(sr * HOP)
    if len(a) < w:
        return np.full(1, -120.0)
    c = np.concatenate(([0.0], np.cumsum(a.astype(np.float64) ** 2)))
    idx = np.arange(0, len(a) - w + 1, h)
    return 10 * np.log10(np.maximum((c[idx + w] - c[idx]) / w, 1e-12))


def energy_segments(db, top):
    on = db > top - ENERGY_DROP_DB
    e = np.flatnonzero(np.diff(np.concatenate(([0], on.astype(np.int8), [0]))))
    merged = []
    for i0, i1 in zip(e[0::2], e[1::2]):
        s, t = i0 * HOP + HOP / 2, i1 * HOP + HOP / 2
        if merged and s - merged[-1][1] < BRIDGE_S:
            merged[-1][1] = t
        else:
            merged.append([s, t])
    segs, soft = [], []
    for s, t in merged:
        if t - s < MIN_SEG_S:
            continue
        under = top - float(db[int(s / HOP):int(t / HOP) + 1].max())
        if t - s < SOFT_MAX_S and under > SOFT_DB:
            soft.append({"start": r3(s), "end": r3(t), "peak_under_voice_db": round(under, 1)})
        else:
            segs.append((s, t))
    return segs, soft


def vad_segments(a, sr=SR):
    from faster_whisper.vad import VadOptions, get_speech_timestamps
    opts = VadOptions(threshold=0.5, min_speech_duration_ms=120, min_silence_duration_ms=150, speech_pad_ms=0)
    return [(t["start"] / sr, t["end"] / sr) for t in get_speech_timestamps(a, opts, sampling_rate=sr)]


def gap_level(db, top, s, t, trim=0.0):
    """How far under the voice the loudest sound inside a pause is, measured trim seconds in from its edges."""
    m = min(trim, (t - s) / 4)
    i0 = min(math.ceil((s + m) / HOP), len(db) - 1)
    i1 = min(max(i0 + 1, math.floor((t - m - WIN) / HOP) + 1), len(db))
    return top - float(db[i0:i1].max())


def speech_segments(a, sr=SR, mode="auto"):
    """-> (segments [(start, end)], mode used, level info, envelope in dB)."""
    db = envelope_db(a, sr)
    top, floor = float(np.percentile(db, 95)), float(np.percentile(db, 5))
    info = {"top_db": round(top, 1), "floor_db": round(floor, 1), "range_db": round(top - floor, 1)}
    vs = None
    if mode == "auto":   # energy only when the voice's own pauses are quiet; music in them means VAD
        vs = vad_segments(a, sr)
        gaps = [gap_level(db, top, s1, s2, 0.1) for (_, s1), (s2, _) in zip(vs, vs[1:]) if s2 - s1 >= 0.25]
        if gaps:
            q = float(np.median(gaps))
            mode = "energy" if q >= AUTO_QUIET_DB else "vad"
            info["auto"] = f"the pauses sit {q:.0f} dB under the voice; energy needs {AUTO_QUIET_DB:.0f} dB"
        else:
            mode = "energy" if top - floor >= AUTO_RANGE_DB else "vad"
            info["auto"] = "no pause to measure: chosen by the file's level range"
    if mode == "energy":
        segs, info["soft_sounds"] = energy_segments(db, top) if top > MIN_TOP_DB else ([], [])
    else:
        segs, info["soft_sounds"] = (vs if vs is not None else vad_segments(a, sr)), []
    return segs, mode, info, db


def detect(path, mode="auto", min_pause=0.25, line_pause=0.5, return_audio=False):
    """Phrases (speech with no gap of min_pause or longer) and the pauses between them."""
    a = load_audio(path)
    dur = len(a) / SR
    segs, used, info, db = speech_segments(a, SR, mode)
    soft = info.pop("soft_sounds")
    trim = 0.1 if used == "vad" else 0.0   # VAD edges are coarse: measure a pause's level away from them
    ph = []
    for s, t in segs:
        if ph and s - ph[-1][1] < min_pause:
            ph[-1][1] = t
        else:
            ph.append([s, t])
    pauses = []
    for i in range(len(ph) - 1):
        s, t = ph[i][1], ph[i + 1][0]
        pauses.append({"id": i + 1, "start": r3(s), "end": r3(t), "dur": r3(t - s),
                       "kind": "line" if t - s >= line_pause else "breath",
                       "peak_under_voice_db": round(gap_level(db, info["top_db"], s, t, trim), 1)})
    d = {"file": str(path), "duration": r3(dur), "mode": used, "level": info,
         "speech_share": round(sum(t - s for s, t in ph) / dur, 3) if dur else 0.0,
         "phrases": [{"id": i + 1, "start": r3(s), "end": r3(t), "dur": r3(t - s), "text": ""}
                     for i, (s, t) in enumerate(ph)],
         "pauses": pauses, "soft_sounds": soft}
    return (d, a) if return_audio else d


def cuts_in_pauses(cuts, pauses, tol=0.04):
    """Share of picture cuts that fall inside a sound pause (tol seconds of slack at each edge)."""
    if not cuts:
        return None
    return round(sum(any(p["start"] - tol <= c <= p["end"] + tol for p in pauses) for c in cuts) / len(cuts), 3)


def cut_time(p, fps, cut_after):
    """A frame inside the pause: cut_after seconds into a line pause, the middle of a short one."""
    s, e = p["start"], p["end"]
    t = s + max(0.0, min(cut_after, (e - s) - EDGE_S)) if p["kind"] == "line" else (s + e) / 2
    lo, hi = math.ceil((s + 0.001) * fps), math.floor((e - 0.001) * fps)   # 1 ms inside, so the rounded time is too
    if lo > hi:
        return None
    return r3(min(max(round(t * fps), lo), hi) / fps)


def plan(d, end, fps, cut_after, min_shot, max_shot):
    """One picture per line: cut in every line pause, then mend shots that are too short or too long."""
    P, warns = d["pauses"], []
    for p in P:
        p["cut"], p["used"], p["why"] = cut_time(p, fps, cut_after), False, ""
    used = {i for i, p in enumerate(P) if p["kind"] == "line" and p["cut"] is not None}

    def edges():
        idx = sorted(used, key=lambda i: P[i]["cut"])
        return idx, [0.0] + [P[i]["cut"] for i in idx] + [end]

    while True:  # a shot under min_shot loses its neighbouring cut with the shorter pause
        idx, t = edges()
        short = [k for k in range(len(t) - 1) if t[k + 1] - t[k] < min_shot - 1e-6]
        if not short or not idx:
            break
        k = short[0]
        drop = min((idx[j] for j in (k - 1, k) if 0 <= j < len(idx)), key=lambda i: P[i]["dur"])
        used.discard(drop)
        P[drop]["why"] = f"not cut: it would leave a shot under {min_shot} s"
    while True:  # a shot over max_shot is split at its longest free pause
        idx, t = edges()
        add = None
        for k in range(len(t) - 1):
            a, b = t[k], t[k + 1]
            if b - a <= max_shot + 1e-6:
                continue
            cand = [i for i, p in enumerate(P) if i not in used and p["cut"] is not None
                    and a + min_shot <= p["cut"] <= b - min_shot]
            if cand:
                add = max(cand, key=lambda i: (P[i]["dur"], -abs(P[i]["cut"] - (a + b) / 2)))
                break
        if add is None:
            break
        used.add(add)
        P[add]["why"] = f"cut: splits a shot over {max_shot} s"
    idx, t = edges()
    for i in idx:
        P[i]["used"] = True
        P[i]["why"] = P[i]["why"] or "cut: line pause"
    shots = []
    for k in range(len(t) - 1):
        a, b = t[k], t[k + 1]
        ids = [p["id"] for p in d["phrases"] if a <= (p["start"] + p["end"]) / 2 < b]
        shots.append({"n": k + 1, "start": r3(a), "end": r3(b), "dur": r3(b - a), "phrases": ids,
                      "pause": P[idx[k - 1]]["id"] if k else None,
                      "line": " ".join(x for x in (d["phrases"][i - 1]["text"] for i in ids) if x)})
        last = k == len(t) - 2   # the last shot's hold after the voice isn't counted
        span = d["phrases"][-1]["end"] - a if last else b - a
        if span > max_shot + 1e-6:
            warns.append(f"Shot {k + 1} ({a:.2f}–{b:.2f} s) {'has the voice for' if last else 'runs'} {span:.1f} s, "
                         f"over {max_shot} s, with no pause to split at: hold it, or cut inside the phrase on a "
                         "word boundary by eye.")
    if not P:
        warns.append("No pause of the minimum length was found: one shot. Lower --min-pause, or try the other --mode.")
    if len(shots) > 1 and shots[0]["end"] > HOOK_CAP_S + 1e-6:
        warns.append(f"First cut at {shots[0]['end']:.2f} s: CLAUDE.md §4a allows up to {HOOK_CAP_S:.0f} s. "
                     "Cut earlier inside the first line by eye, or name the exception in the brief.")
    tail = end - d["phrases"][-1]["end"]
    if tail < TAIL_MIN_S:
        warns.append(f"The last line ends {tail:.2f} s before the end. The spoken-poem profile holds the last shot "
                     f"{TAIL_MIN_S}–4.5 s after it: pass --end with the reel's runtime.")
    elif tail > TAIL_MAX_S + 1e-6:
        warns.append(f"The reel runs {tail:.2f} s after the last line. The spoken-poem profile holds the last shot "
                     f"{TAIL_MIN_S}–{TAIL_MAX_S} s: shorten --end, or plan a picture change in the tail by eye.")
    if d["soft_sounds"]:
        warns.append(f"{len(d['soft_sounds'])} short soft sound(s) were read as breaths, not words, and left inside "
                     "pauses: " + ", ".join(f"{x['start']:.2f} s" for x in d["soft_sounds"]) + ". Check them by ear.")
    if d["mode"] == "vad":
        warns.append("Found with VAD (voice over music or noise): sung vocals read as speech, and music can fill a "
                     "pause. Check the cuts against pause_map.png.")
    return shots, warns


def words_to_phrases(words, phrases):
    """Each word goes to the phrase it overlaps most, in order."""
    out, last = [[] for _ in phrases], 0
    for w in words:
        ws, we = float(w["start"]), float(w["end"])
        best, ov = None, 0.0
        for i in range(last, len(phrases)):
            o = min(we, phrases[i]["end"]) - max(ws, phrases[i]["start"])
            if o > ov:
                best, ov = i, o
            if phrases[i]["start"] > we:
                break
        if best is None:
            mid = (ws + we) / 2
            best = min(range(last, len(phrases)),
                       key=lambda i: min(abs(mid - phrases[i]["start"]), abs(mid - phrases[i]["end"])))
        out[best].append(w["text"].strip())
        last = best
    for p, x in zip(phrases, out):
        p["text"] = " ".join(x)


def apply_lines(lines, shots, d):
    """Written lines onto shots: one per shot, else one per line group, else one per phrase."""
    ph = d["phrases"]
    groups, cur = [], [ph[0]["id"]]
    for i, p in enumerate(d["pauses"]):
        if p["kind"] == "line":
            groups.append(cur)
            cur = []
        cur.append(ph[i + 1]["id"])
    groups.append(cur)
    if len(lines) == len(shots):
        for s, ln in zip(shots, lines):
            s["line"] = ln
        return f"{len(lines)} written lines, one per shot."
    if len(lines) == len(groups):
        first, how = {g[0]: ln for g, ln in zip(groups, lines)}, "one per line pause group"
    elif len(lines) == len(ph):
        first, how = {p["id"]: ln for p, ln in zip(ph, lines)}, "one per phrase"
    else:
        return (f"MISMATCH: {len(lines)} written lines, but {len(shots)} shots, {len(groups)} line groups and "
                f"{len(ph)} phrases were found. Change --line-pause, or pass --transcript.")
    for s in shots:
        s["line"] = " / ".join(first[i] for i in s["phrases"] if i in first) or "(the line before runs on)"
    return f"{len(lines)} written lines, {how}."


def draw(a, d, shots, end, path, fps):
    from PIL import Image, ImageDraw, ImageFont

    def font(sz):
        for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
            try:
                return ImageFont.truetype(f, sz)
            except OSError:
                pass
        return ImageFont.load_default()

    f1, f2 = font(17), font(13)
    W, MX, RH, HEAD, ROW = 1600, 30, 150, 54, 12.0
    total = max(end, d["duration"])
    rows = max(1, math.ceil(total / ROW - 1e-9))
    pw = W - 2 * MX
    pps = pw / ROW
    img = Image.new("RGB", (W, HEAD + rows * RH + 8), "white")
    g = ImageDraw.Draw(img)
    g.text((MX, 8), f"{pathlib.Path(d['file']).name}  |  found with: {d['mode']}  |  {len(shots)} shots  |  {fps:g} fps",
           fill=(0, 0, 0), font=f1)
    g.text((MX, 31), "orange: line pause    blue: short pause    red: cut, with the shot that starts there",
           fill=(90, 90, 90), font=f2)
    peak = max(float(np.abs(a).max()), 1e-4)

    def band(r):
        y = HEAD + r * RH
        return y + 24, y + 114

    for p in d["pauses"]:
        col = (255, 221, 170) if p["kind"] == "line" else (205, 226, 255)
        r = int(p["start"] // ROW)
        while r < rows and r * ROW < p["end"]:
            x0 = MX + (max(p["start"], r * ROW) - r * ROW) * pps
            x1 = MX + (min(p["end"], (r + 1) * ROW) - r * ROW) * pps
            y0, y1 = band(r)
            g.rectangle([x0, y0, x1, y1], fill=col)
            r += 1
    step = ROW * SR / pw
    for r in range(rows):
        y0, y1 = band(r)
        mid, half = (y0 + y1) / 2, (y1 - y0) / 2 - 2
        seg = a[int(r * ROW * SR):int((r + 1) * ROW * SR)]
        for x in range(pw):
            c = seg[int(x * step):int((x + 1) * step)]
            if not len(c):
                break
            g.line([MX + x, mid - float(c.max()) / peak * half, MX + x, mid - float(c.min()) / peak * half],
                   fill=(70, 70, 70))
        g.line([MX, y1 + 1, MX + pw, y1 + 1], fill=(170, 170, 170))
        for s in range(int(ROW) + 1):
            if r * ROW + s > total + 1e-6:
                break
            x = MX + s * pps
            g.line([x, y1 + 1, x, y1 + 6], fill=(120, 120, 120))
            if s % 2 == 0:
                g.text((x + 2, y1 + 7), f"{r * ROW + s:.0f}s", fill=(120, 120, 120), font=f2)
    for s in shots:
        r = min(int(s["start"] // ROW), rows - 1)
        x = MX + (s["start"] - r * ROW) * pps
        y0, y1 = band(r)
        if s["n"] > 1:
            g.line([x, y0 - 4, x, y1], fill=(210, 30, 30), width=2)
        g.text((x + 3, y0 - 20), f"S{s['n']:02d}", fill=(210, 30, 30), font=f2)
    img.save(path)


def write_md(path, d, shots, warns, notes, end, fps, args):
    P = d["pauses"]
    linep = [p["dur"] for p in P if p["kind"] == "line"]
    lens = [s["dur"] for s in shots]
    lv = d["level"]
    L = [f"# Pause map: {pathlib.Path(d['file']).name}", "",
         "Pauses are read from the sound, not from the transcript. Cuts are offered inside them: "
         f"{args.cut_after} s after a line ends, or in the middle of a short pause. Frames at {fps:g} fps.", "",
         "| | |", "|---|---|",
         f"| Found with | {d['mode']} (loud parts {lv['top_db']} dB, quiet parts {lv['floor_db']} dB, "
         f"{lv['range_db']} dB apart) |",
         f"| Audio / reel end | {d['duration']:.2f} s / {end:.2f} s |",
         f"| Speech | {d['speech_share'] * 100:.0f} % of the audio, in {len(d['phrases'])} phrases |",
         f"| Pauses | {len(linep)} line pauses (≥ {args.line_pause} s), {len(P) - len(linep)} short "
         f"({args.min_pause}–{args.line_pause} s) |",
         f"| Median line pause | {statistics.median(linep):.2f} s |" if linep else "| Median line pause | none |",
         f"| Shots | {len(shots)}: median {statistics.median(lens):.2f} s, shortest {min(lens):.2f} s, "
         f"longest {max(lens):.2f} s |",
         f"| First cut | {shots[0]['end']:.2f} s |" if len(shots) > 1 else "| First cut | none |",
         f"| Hold after the last line | {end - d['phrases'][-1]['end']:.2f} s |", "",
         "## Shots", "", "| Shot | In | Out | Length | Cut lands in | Line |", "|---|---|---|---|---|---|"]
    for s in shots:
        pz = next((p for p in P if p["id"] == s["pause"]), None)
        where = f"pause {pz['id']} ({pz['dur']:.2f} s, {pz['kind']})" if pz else "start"
        L.append(f"| S{s['n']:02d} | {s['start']:.2f} | {s['end']:.2f} | {s['dur']:.2f} | {where} | {s['line']} |")
    L += ["", "## Pauses", "",
          "`Under the voice` is how far the loudest moment in the pause sits under the voice's loud parts: "
          "a small number means a breath, music or noise fills it.", "",
          "| # | From | To | Length | Kind | Under the voice | Cut at | What happened |", "|---|---|---|---|---|---|---|---|"]
    for p in P:
        cut = f"{p['cut']:.2f}" if p["used"] else "–"
        L.append(f"| {p['id']} | {p['start']:.2f} | {p['end']:.2f} | {p['dur']:.2f} | {p['kind']} | "
                 f"{p['peak_under_voice_db']:.0f} dB | {cut} | {p['why'] or ('free: a short pause' if p['cut'] is not None else 'no frame falls inside it')} |")
    L += ["", "## Check", ""] + [f"- {w}" for w in warns + notes] + ([] if warns + notes else ["- Nothing flagged."])
    L += ["", "## Limits", "",
          "- A plan, not a cut: the editor picks which pauses carry a picture change, and the director approves the EDL.",
          "- Words next to a short pause can land on the wrong side of it (Whisper's word times run early or late).",
          "- `energy` needs a clean voice. Over music use `vad`, and check by eye: it reads sung vocals as speech.",
          "- `edl_skeleton.json` has no clips, framing or overlays yet."]
    pathlib.Path(path).write_text("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser(description="Find a voice's pauses on the sound and plan one picture per line.")
    ap.add_argument("audio", help="voice or video file")
    ap.add_argument("-o", "--out", required=True, help="output folder")
    ap.add_argument("--fps", type=float, default=25.0)
    ap.add_argument("--transcript", help="word-level transcript JSON (transcribe_local.py / Scribe shape)")
    ap.add_argument("--lines", help="text file, one written line per row")
    ap.add_argument("--mode", choices=["auto", "energy", "vad"], default="auto")
    ap.add_argument("--min-pause", type=float, default=0.25)
    ap.add_argument("--line-pause", type=float, default=0.5)
    ap.add_argument("--cut-after", type=float, default=0.4)
    ap.add_argument("--min-shot", type=float, default=1.6)
    ap.add_argument("--max-shot", type=float, default=4.4)
    ap.add_argument("--end", type=float, help="the reel's runtime in seconds (default: the audio's length)")
    args = ap.parse_args()
    if args.line_pause < args.min_pause or args.max_shot < 2 * args.min_shot:
        sys.exit("--line-pause must be at least --min-pause, and --max-shot at least twice --min-shot")
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    d, a = detect(args.audio, args.mode, args.min_pause, args.line_pause, return_audio=True)
    if not d["phrases"]:
        sys.exit(f"No speech found in {args.audio} with --mode {d['mode']}. Try the other mode.")
    fps = args.fps
    end, last = round((args.end or d["duration"]) * fps) / fps, d["phrases"][-1]["end"]
    if end < last and last - end < 1 / fps:   # the voice runs to the last frame: round up, not down
        end = math.ceil(last * fps - 1e-6) / fps
    if end < last:
        sys.exit(f"--end {end:.2f} is before the last line ends ({d['phrases'][-1]['end']:.2f} s)")
    notes = []
    if args.transcript:
        j = json.loads(pathlib.Path(args.transcript).read_text())
        words = [w for w in j.get("words", []) if w.get("type", "word") == "word" and str(w.get("text", "")).strip()]
        words_to_phrases(words, d["phrases"])
    shots, warns = plan(d, end, fps, args.cut_after, args.min_shot, args.max_shot)
    if args.lines:
        lines = [x.strip() for x in pathlib.Path(args.lines).read_text().splitlines() if x.strip()]
        if not lines:
            sys.exit(f"--lines {args.lines} has no lines in it")
        note = apply_lines(lines, shots, d)
        (warns if note.startswith("MISMATCH") else notes).append(note)
    cuts = [s["start"] for s in shots[1:]]
    result = dict(d, fps=fps, end=r3(end), cuts=cuts, cut_frames=[round(c * fps) for c in cuts], shots=shots,
                  warnings=warns, notes=notes,
                  settings={k: getattr(args, k) for k in ("min_pause", "line_pause", "cut_after", "min_shot", "max_shot")})
    (out / "pause_map.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    edl = {"fps": fps, "runtime": r3(end),
           "shots": [{"name": f"S{s['n']:02d}", "start": s["start"], "end": s["end"], "clip": "", "src_in": None,
                      "rate": 1.0, "rotation": 0, "line": s["line"], "shows": "", "scale": None, "pos": None,
                      "note": f"in-cut inside pause {s['pause']}" if s["pause"] else "opening shot"} for s in shots],
           "overlays": [],
           "audio": [{"file": str(args.audio), "start": 0.0, "in": 0.0, "gain_db": 0.0, "fade_in": 0, "fade_out": 0.0}],
           "note": "Skeleton from pause_map.py: shot times from the voice's pauses. Clips, framing and overlays are "
                   "the editor's to fill; the director approves the EDL."}
    (out / "edl_skeleton.json").write_text(json.dumps(edl, indent=1, ensure_ascii=False) + "\n")
    write_md(out / "pause_map.md", d, shots, warns, notes, end, fps, args)
    draw(a, d, shots, end, out / "pause_map.png", fps)
    nl = sum(p["kind"] == "line" for p in d["pauses"])
    if "auto" in d["level"]:
        print(f"auto chose {d['mode']}: {d['level']['auto']}")
    print(f"{d['mode']}: {len(d['phrases'])} phrases, {nl} line pauses, {len(d['pauses']) - nl} short; "
          f"{len(shots)} shots, cuts at {', '.join(f'{c:.2f}' for c in cuts) or 'none'}")
    for w in warns + notes:
        print("  !", w)
    print("wrote", out)


if __name__ == "__main__":
    main()
