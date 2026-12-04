#!/usr/bin/env python3
"""English subtitle lines for a Hindi or Hinglish take, read by the director before anything is burned in.

An option a brief picks, never a default. A wrong translation burned into a posted reel can't be taken back, and
nothing downstream reads the words against the voice again: the overlay render and caption_lint.py only see
English. So this lane has a gate. The machine (or the editor) drafts, the director reads every line against what
was said, and `export` refuses until that read is recorded for exactly the text being exported.

  draft    <media> -o <folder>   English lines with times -> subs_en.json ("approved": false) + subs_en_review.md
           Mode 1 (default): faster-whisper large-v3 with task="translate", from the local Hugging Face cache
             only (models--Systran--faster-whisper-large-v3). The studio's large-v3-turbo is not trained to
             translate. Nothing is ever downloaded: if the cached model is missing, incomplete or won't load,
             the script stops, says so, and mode 2 is the way on.
           Mode 2 (--lines <file>): English lines the editor wrote by hand from the transcript, one per phrase.
             A text file, optionally "start | end | text" on every line, or a JSON list of {text, start, end}.
             The script only times and checks them. Lines with times keep them. Lines without are laid over
             the speech: each pause goes to the line break that keeps every stretch at the take's own pace,
             and a line with a number stays where that number is spoken. That is a guess (the review file says
             so) and needs --transcript, or the cached model to make one.
  review   <subs_en.json>        rewrite the review file after the lines were edited by hand
  approve  <subs_en.json> --director-read [--by director]
           The editor runs this ONLY after the director has read subs_en_review.md and said yes. Without
           --director-read it refuses. It also refuses when the review file shows other text than the JSON.
  export   <subs_en.json>        caption items for the overlay render (subs_en_items.json), then caption_lint.py
           Refuses with exit 2 unless approved, and approval is tied to a hash of the line texts: any edit to
           the words after approval resets it. Times are not in the hash, so lines can be retimed to the cut.

Timing (take seconds; --offset on export shifts them to reel seconds):
  - Each translated sentence spans the source words spoken in it (--transcript, the word-level JSON from
    transcribe_local.py; without one the same cached model transcribes the take to source_words.json).
  - It is split at phrase pauses: gaps between transcript words, plus silences in the audio that Whisper hid
    inside a stretched word. A start that Whisper put inside a silence moves to where the sound starts.
  - Lines are 2-4 words, or one line of 3-8 words with --poem-lines (CLAUDE.md §3, V5). Breaks prefer
    punctuation and pauses and avoid ending on "the", "of", "and". Between two pauses the lines share the
    time by length: Hindi and English order their words differently, so a word-for-word time means nothing.
  - Readable minimum: a line stays on screen at least 0.8 s and no faster than 4.8 words a second (just under
    caption_lint's comfortable 5). A run of lines short of time holds its last line into the pause after it,
    then comes on up to 0.4 s early, and its longer lines give time to the short ones. A line still short is
    flagged "fast". Lines never overlap; gaps under 0.3 s are closed.

The review file is a table the director reads: time, what was said in that span, the English line, and a check
column. Flags: unsure (a word Whisper gave under 0.30 probability, or a whole sentence with avg_logprob under
-0.7), name (a capitalised word inside a sentence), number, no-source, timing-guess, long, fast, edited. Names
and numbers are always flagged because machine translation gets them wrong.

Usage:
  ./.venv/bin/python scripts/subs_translate.py draft projects/<reel>/audio/vo.wav \\
      --transcript projects/<reel>/transcripts/vo.json [--language hi] [--poem-lines] [--lines lines.txt] \\
      -o projects/<reel>/analysis/subs_en
  ./.venv/bin/python scripts/subs_translate.py approve projects/<reel>/analysis/subs_en/subs_en.json --director-read
  ./.venv/bin/python scripts/subs_translate.py export projects/<reel>/analysis/subs_en/subs_en.json [--offset 2.4]

Limits:
  - Whisper's translation is a draft. It flattens tone and tense, drops or guesses idioms, and is weaker on
    Hinglish, where the English words are already there and the Hindi around them gets paraphrased.
  - A name at the start of a sentence is not flagged, and Hindi number words (do, pachaas) are not read as
    numbers: only digits and English number words are.
  - The "said" column is what was spoken while the line is on screen, not a word-for-word match.
  - Hand-written lines without times can land a phrase early or late when the English is much shorter or
    longer than the Hindi. "timing-guess" marks the stretches that fit badly; check the rest on the preview.
  - Silences are found only on a clean voice track; under music the split falls back to transcript gaps.
  - Without --transcript the same model transcribes the take first, slowly on a CPU (126 s for a 45 s take
    in the test): give the take's transcribe_local.py JSON when there is one.
  - The output is English in Latin script, so there are no text-shaping problems (the reason Devanagari
    captions need a browser render). Nothing uploads: model, audio and text stay on this machine.

Exit 0 done (export: lint PASS or WARN), 1 export lint FAIL, 2 refused or couldn't run, 3 caption_lint couldn't run.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"          # this tool never downloads: the cached model or nothing

sys.path.insert(0, str(Path(__file__).resolve().parent))
from caption_lint import load_transcript, numbers_in, words_of  # noqa: E402

SR = 16000
MODEL = "large-v3"
MODEL_REPO = "models--Systran--faster-whisper-large-v3"
MODEL_FILES = ("model.bin", "config.json", "tokenizer.json", "preprocessor_config.json")
LINE_WORDS = (2, 4)             # CLAUDE.md §3, V5
POEM_WORDS = (3, 8)
MIN_ON_SCREEN_S = 0.8           # readable minimum: this long, and
READ_WPS = 4.8                  # no faster than this (caption_lint warns above 5)
MAX_BORROW_S = 0.4              # a run of lines short of time comes on this much early, at most
MIN_GAP_S = 0.3                 # a shorter gap between two lines is closed: it reads as a flicker
PAUSE_S = 0.15                  # a gap between transcript words this long is a phrase pause
AUDIO_PAUSE_S = 0.3             # a silence in the audio this long is one too
QUIET_DB = 25.0                 # silence = this far under the loud speech (95th percentile of 20 ms frames)
EDGE_S = 1.5                    # source words this far outside every sentence belong to no line
SKIP_PAUSE = 0.3                # hand-written lines: what it costs to leave a pause inside a line (plus its length)
PIN_TOL_S = 0.3                 # ... and how far outside its stretch a line's number may be spoken
LOW_LOGPROB = -0.7
LOW_WORD_P = 0.3
NO_END = set("a an the of to in on at for with by from and or but that who which when if as is are was were be my "
             "your his her its our their this these those i he she we they will would can could every very just "
             "so than into there it you not".split())
STARTS = {**dict.fromkeys("in on at of to for with by from into".split(), 0.5),      # a good word to start a line on:
          **dict.fromkeys("that who which when where while because and but or if so".split(), 1.0)}     # a new clause
SELF = {"I", "I'm", "I'll", "I've", "I'd"}
EDGES = "\"'()[]{}.,;:!?\u2026\u2014\u2013-\u201c\u201d\u2018\u2019"
DRAFT_FLAGS = ("unsure", "no-source", "timing-guess")
TIMING_GUESS = ("a guess: lines laid over the speech by their length, at its pauses and at numbers both share. "
                "Check every line on the preview, or give \"start | end | text\"")


class NoModel(Exception):
    pass


def refuse(msg: str) -> int:
    print(f"subs_translate: refused: {msg}", file=sys.stderr)
    return 2


# ---------------------------------------------------------------------------------------------- model and audio

def model_dir() -> Path:
    """The complete large-v3 snapshot in the local Hugging Face cache."""
    hub = Path(os.environ.get("HF_HUB_CACHE")
               or Path(os.environ.get("HF_HOME") or Path.home() / ".cache" / "huggingface") / "hub")
    for snap in sorted((hub / MODEL_REPO / "snapshots").glob("*")):
        if all((snap / f).is_file() for f in MODEL_FILES) and any(snap.glob("vocabulary.*")):
            return snap
    raise NoModel(f"no complete {MODEL} snapshot under {hub / MODEL_REPO}")


def load_model():
    snap = model_dir()
    try:
        from faster_whisper import WhisperModel
        return WhisperModel(str(snap), device="cpu", compute_type="int8", local_files_only=True)
    except Exception as e:                                      # a corrupt file, a missing package
        raise NoModel(f"{MODEL} did not load offline ({type(e).__name__}: {e})") from e


def whisper(model, audio, language: str | None, task: str, vad: bool):
    segs, info = model.transcribe(audio, language=language, task=task, word_timestamps=True, vad_filter=vad,
                                  beam_size=5, condition_on_previous_text=False)
    return list(segs), info.language


def quiet_runs(audio) -> list[tuple[float, float]]:
    """Silences of 0.2 s or more: 20 ms frames at least QUIET_DB under the loud speech. A click or a breath of
    0.1 s inside a silence doesn't break it. A music bed leaves nothing quiet, so this returns nothing."""
    import numpy as np
    n = SR // 50
    if len(audio) < n * 50:
        return []
    fr = audio[: len(audio) // n * n].reshape(-1, n).astype("float64")
    db = 10 * np.log10((fr ** 2).mean(axis=1) + 1e-12)
    quiet = db < np.percentile(db, 95) - QUIET_DB
    runs: list[tuple[float, float]] = []
    a = None
    for i, q in enumerate(list(quiet) + [False]):
        if q and a is None:
            a = i
        elif not q and a is not None:
            if runs and a - runs[-1][1] <= 5:
                runs[-1] = (runs[-1][0], i)
            else:
                runs.append((a, i))
            a = None
    return [(round(s * 0.02, 2), round(e * 0.02, 2)) for s, e in runs if e - s >= 10]


def leave_quiet(t: float, runs: list[tuple[float, float]], forward: bool) -> float:
    """A start that sits inside a silence moves to its end; an end moves back to where the silence begins."""
    for s, e in runs:
        if forward and s <= t < e:
            return e
        if not forward and s < t <= e:
            return s
    return t


def find_pauses(words: list[dict], runs: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Phrase pauses: gaps between transcript words, plus audio silences the transcript shows no gap for."""
    out = [(leave_quiet(a["end"], runs, False), leave_quiet(b["start"], runs, True))
           for a, b in zip(words, words[1:]) if b["start"] - a["end"] >= PAUSE_S]
    out += [(s, e) for s, e in runs if e - s >= AUDIO_PAUSE_S and not any(s < pe and ps < e for ps, pe in out)]
    return sorted(out)


def spoken_at(w: dict) -> float:
    """When a source word is heard. Whisper stretches a word back over the pause before it: trust its end."""
    return max(w["start"], w["end"] - 0.15)


# ------------------------------------------------------------------------------------------------ line building

def end_cost(tok: str) -> float:
    """Cost of ending a line on this word: punctuation is a good place, an article or a preposition a bad one."""
    last = tok.rstrip("\"')\u201d\u2019")[-1:]
    if last in ".!?":
        return -4.0
    if last in ",;:\u2014\u2013":
        return -2.5
    return 3.0 if tok.casefold().strip(EDGES) in NO_END else 0.5


def split_at(toks: list[str], lo: int, hi: int, bonus: dict[int, float]) -> list[int]:
    """Line ends (word counts) that cut a sentence into lines of lo-hi words at the cheapest places.
    bonus[i] = what a phrase pause is worth for a break before word i."""
    n, target = len(toks), (lo + hi) / 2
    best, back = [0.0] + [1e9] * n, [0] * (n + 1)
    for i in range(1, n + 1):
        for j in range(max(0, i - hi), i):
            size = i - j
            c = best[j] + 1.0 + 0.15 * (size - target) ** 2 + (6.0 * (lo - size) if size < lo else 0.0)
            c += sum({-4.0: 5.0, -2.5: 1.5}.get(end_cost(t), 0.0) for t in toks[j:i - 1])   # punctuation inside
            if i < n:
                c += end_cost(toks[i - 1]) - bonus.get(i, 0.0) - STARTS.get(toks[i].casefold().strip(EDGES), 0.0)
            if c < best[i]:
                best[i], back[i] = c, j
    cuts, i = [], n
    while i > 0:
        cuts.append(i)
        i = back[i]
    return cuts[::-1]


def lay_out(texts: list[str], t0: float, t1: float, anchors: dict[int, tuple[float, float]]) -> list[list[float]]:
    """[start, end] per line from t0 to t1. anchors[k] = the pause line k starts after. Between two pauses the
    lines share the time by their length."""
    out: list[list[float]] = []
    edges = [0] + sorted(anchors) + [len(texts)]
    a = t0
    for i0, i1 in zip(edges, edges[1:]):
        b = anchors[i1][0] if i1 in anchors else t1
        w = [len(t) + 1 for t in texts[i0:i1]]
        t = a
        for x in w:
            out.append([t, t + (b - a) * x / sum(w)])
            t = out[-1][1]
        a = anchors[i1][1] if i1 in anchors else t1
    return out


def english_words(seg) -> list[dict]:
    """A translated sentence's words with Whisper's rough times; lone punctuation joins the word before it."""
    out: list[dict] = []
    for w in seg.words or []:
        t = w.word.strip()
        if not t:
            continue
        if out and not words_of(t):
            out[-1]["text"] += t
            out[-1]["end"] = max(out[-1]["end"], w.end)
        else:
            out.append({"text": t, "start": w.start, "end": max(w.end, w.start), "p": w.probability})
    return out


def machine_lines(segs, words, pauses, runs, lo: int, hi: int) -> tuple[list[dict], list[dict]]:
    """Mode 1: each translated sentence over the source words spoken in it, cut into lines at pauses."""
    items, sentences, floor = [], [], 0.0
    for k, seg in enumerate(segs):
        toks = english_words(seg)
        if not toks:
            continue
        a = (segs[k - 1].end + seg.start) / 2 if k else seg.start - EDGE_S
        b = (seg.end + segs[k + 1].start) / 2 if k + 1 < len(segs) else seg.end + EDGE_S
        mine = [w for w in words if a <= spoken_at(w) < b]
        t0, t1 = (mine[0]["start"], mine[-1]["end"]) if mine else (seg.start, seg.end)
        t0 = max(leave_quiet(t0, runs, True), floor)
        t1 = max(leave_quiet(t1, runs, False), t0 + 0.1)
        bonus: dict[int, float] = {}
        at: dict[int, tuple[float, float]] = {}
        for ps, pe in pauses:                                   # each pause goes to the best break next to it
            if not (t0 + 0.2 < ps and pe < t1 - 0.2):
                continue
            near = [i for i in range(1, len(toks))
                    if toks[i - 1]["start"] - 0.15 < pe and ps < toks[i]["end"] + 0.15]
            if not near:
                continue
            i = min(near, key=lambda i: (end_cost(toks[i - 1]["text"]),
                                         abs((toks[i - 1]["end"] + toks[i]["start"]) / 2 - (ps + pe) / 2)))
            if i not in at or pe - ps > at[i][1] - at[i][0]:
                at[i], bonus[i] = (ps, pe), min(3.0, 1.0 + 2.0 * (pe - ps))
        cuts = split_at([t["text"] for t in toks], lo, hi, bonus)
        starts = [0] + cuts[:-1]
        anchors: dict[int, tuple[float, float]] = {}
        last = t0
        for n, i in enumerate(starts):
            if i in at and at[i][0] > last + 0.2:
                anchors[n], last = at[i], at[i][1]
        texts = [" ".join(t["text"] for t in toks[i:j]) for i, j in zip(starts, cuts)]
        whole = (seg.avg_logprob < LOW_LOGPROB or seg.no_speech_prob > 0.5 or seg.compression_ratio > 2.4)
        for (i, j), text, (s, e) in zip(zip(starts, cuts), texts, lay_out(texts, t0, t1, anchors)):
            scored = [t for t in toks[max(i, 1):j]] or toks[i:j]        # a sentence's first word always scores low
            weak = min(scored, key=lambda t: t["p"])
            flags = [f"unsure: whole sentence (avg_logprob {seg.avg_logprob:.2f})"] if whole else []
            if weak["p"] < LOW_WORD_P:
                flags.append(f"unsure: {weak['text'].strip(EDGES)} ({weak['p']:.2f})")
            items.append({"text": text, "start": s, "end": e, "seg": k, "machine": text,
                          "confidence": round(weak["p"], 2), "flags": flags})
        floor = t1
        sentences.append({"start": round(t0, 2), "end": round(t1, 2), "source": " ".join(w["text"] for w in mine),
                          "english": seg.text.strip(), "avg_logprob": round(seg.avg_logprob, 2)})
    return items, sentences


def read_lines(path: Path) -> list[dict]:
    """Hand-written lines: a JSON list of {text, start?, end?}, or text, one line per phrase, optionally
    "start | end | text" (seconds; a tab works too). "#" lines and blank lines are skipped."""
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        rows = json.loads(raw)
        rows = rows.get("items", rows) if isinstance(rows, dict) else rows
        out = [{k: r[k] for k in ("text", "start", "end") if r.get(k) is not None} for r in rows]
    else:
        out = []
        for ln in raw.splitlines():
            ln = ln.strip()
            if not ln or ln.startswith("#"):
                continue
            m = re.match(r"(\d+(?:\.\d+)?)\s*[|\t]\s*(\d+(?:\.\d+)?)\s*[|\t]\s*(.+)$", ln)
            out.append({"text": m.group(3).strip(), "start": float(m.group(1)), "end": float(m.group(2))}
                       if m else {"text": ln})
    out = [r for r in out if str(r.get("text", "")).strip()]
    timed = [r for r in out if "start" in r and "end" in r]
    if not out or (timed and len(timed) != len(out)):
        raise ValueError(f"{path.name}: no lines in it" if not out
                         else f"{path.name}: {len(timed)} of {len(out)} lines have times; give all or none")
    return out


def anchor(weights: list[int], t0: float, t1: float, pauses,
           pins: dict[int, float]) -> tuple[dict[int, tuple[float, float]], set[int]]:
    """Hand-written lines without times: which line break each pause falls on. Chosen as a whole, so that every
    stretch of lines between two pauses is spoken at about the take's own rate (letters a second). A pause may
    sit inside a line, at a cost that grows with its length. pins = {line: the second its number is spoken},
    and a pinned line stays in the stretch that holds that second. Returns {line: the pause it starts after}
    and the lines of any stretch spoken far off that rate: their times are a guess."""
    inside = [p for p in pauses if t0 + 0.2 < p[0] and p[1] < t1 - 0.2]
    n = len(weights)
    if n < 2 or not inside:
        return {}, set()
    marks = [(t0, t0)] + inside + [(t1, t1)]                    # the start, the pauses, the end
    gap = [e - s for s, e in marks]
    rate = sum(weights) / max((t1 - t0) - sum(gap), 0.1)
    cum = [0]
    for w in weights:
        cum.append(cum[-1] + w)

    def miss(j0: int, k0: int, j: int, k: int) -> tuple[float, float]:
        """Seconds spoken between two marks, and how long these lines should take."""
        return marks[j][0] - marks[j0][1] - sum(gap[j0 + 1:j]), (cum[k] - cum[k0]) / rate

    def solve(pins: dict[int, float]) -> dict:
        best: dict[tuple[int, int], tuple[float, tuple[int, int] | None]] = {(0, 0): (0.0, None)}
        for j in range(1, len(marks)):
            for k in ([n] if j == len(marks) - 1 else range(1, n)):
                ways = []
                for (j0, k0), (cost, _) in list(best.items()):
                    if j0 < j and k0 < k and all(marks[j0][1] - PIN_TOL_S <= t <= marks[j][0] + PIN_TOL_S
                                                 for line, t in pins.items() if k0 <= line < k):
                        spoken, want = miss(j0, k0, j, k)
                        ways.append((cost + (spoken - want) ** 2 + sum(SKIP_PAUSE + g for g in gap[j0 + 1:j]),
                                     (j0, k0)))
                if ways:
                    best[(j, k)] = min(ways)
        return best

    best = solve(pins)
    if (len(marks) - 1, n) not in best:                         # the pins can't all hold: lay by length alone
        best = solve({})
    anchors, loose, at = {}, set(), (len(marks) - 1, n)
    while best[at][1] is not None:
        prev = best[at][1]
        spoken, want = miss(*prev, *at)
        if abs(spoken - want) > max(0.6, 0.4 * want):
            loose |= set(range(prev[1], at[1]))
        if prev[0]:
            anchors[prev[1]] = marks[prev[0]]
        at = prev
    return anchors, loose


def hand_lines(hand: list[dict], words, pauses, runs) -> list[dict]:
    """Mode 2: the editor's lines. Their own times when given, else laid over the speech at its pauses."""
    if "start" in hand[0]:
        return [{"text": str(h["text"]).strip(), "start": float(h["start"]), "end": float(h["end"]), "seg": n,
                 "flags": []} for n, h in enumerate(sorted(hand, key=lambda h: float(h["start"])))]
    texts = [str(h["text"]).strip() for h in hand]
    t0, t1 = leave_quiet(words[0]["start"], runs, True), words[-1]["end"]
    said, written = ([re.findall(r"\d+", str(x["text"])) for x in rows] for rows in (words, hand))
    once = {d for d in sum(said, []) if sum(said, []).count(d) == 1 and sum(written, []).count(d) == 1}
    pins = {n: (w["start"] + w["end"]) / 2 for w, ds in zip(words, said) for d in ds if d in once
            for n, ls in enumerate(written) if d in ls}
    anchors, loose = anchor([len(t) + 1 for t in texts], t0, t1, pauses, pins)
    return [{"text": text, "start": s, "end": e, "seg": n, "flags": ["timing-guess"] if n in loose else []}
            for n, (text, (s, e)) in enumerate(zip(texts, lay_out(texts, t0, t1, anchors)))]


def need_s(text: str) -> float:
    return max(MIN_ON_SCREEN_S, len(words_of(text)) / READ_WPS)


def fit(items: list[dict], t_end: float) -> None:
    """Give every line its readable minimum without overlap. Lines that touch are one run. A run short of time
    holds its last line into the pause after it, then comes on up to MAX_BORROW_S early; inside the run the
    longer lines give time to the short ones. Then flicker gaps are closed."""
    i, prev_end = 0, 0.0
    while i < len(items):
        j = i + 1
        while j < len(items) and items[j]["start"] - items[j - 1]["end"] < 1e-6:
            j += 1
        run = items[i:j]
        need, dur = [need_s(it["text"]) for it in run], [it["end"] - it["start"] for it in run]
        if any(d < n - 1e-6 for d, n in zip(dur, need)):
            a, b = run[0]["start"], run[-1]["end"]
            b = max(b, min(a + sum(need), items[j]["start"] if j < len(items) else t_end))
            a = min(a, max(b - sum(need), a - MAX_BORROW_S, prev_end))
            span, held = b - a, set()
            if sum(need) >= span:                               # no room: every line gets its share, and a flag
                dur = [span * n / sum(need) for n in need]
            else:
                while True:
                    free = span - sum(need[k] for k in held)
                    rest = sum(d for k, d in enumerate(dur) if k not in held)
                    new = [need[k] if k in held else free * d / rest for k, d in enumerate(dur)]
                    low = {k for k in range(len(run)) if k not in held and new[k] < need[k] - 1e-9}
                    if not low:
                        dur = new
                        break
                    held |= low
            for it, d in zip(run, dur):
                it["start"], it["end"] = a, a + d
                a += d
        prev_end, i = run[-1]["end"], j
    for it, nxt in zip(items, items[1:]):
        if 0 < nxt["start"] - it["end"] < MIN_GAP_S:
            it["end"] = nxt["start"]


def tidy(items: list[dict], t_end: float) -> None:
    for it in items:
        it["start"], it["end"] = round(max(0.0, it["start"]), 2), round(min(it["end"], t_end), 2)
    for a, b in zip(items, items[1:]):
        a["end"] = min(a["end"], b["start"])


def attach_source(items: list[dict], words: list[dict]) -> str:
    """Each line's "said" text: the source words heard while it is on screen. Returns the words under no line."""
    cuts = [(a["end"] + b["start"]) / 2 for a, b in zip(items, items[1:])]
    lo, hi = [items[0]["start"] - EDGE_S] + cuts, cuts + [items[-1]["end"] + EDGE_S]
    for it, a, b in zip(items, lo, hi):
        it["source"] = " ".join(w["text"] for w in words if a <= spoken_at(w) < b)
        if words and not it["source"]:
            it["flags"].append("no-source")
    return " ".join(f"{w['text']} ({w['start']:.1f})" for w in words if not lo[0] <= spoken_at(w) < hi[-1])


# ------------------------------------------------------------------------------------ the file, flags and review

def text_hash(items: list[dict]) -> str:
    return hashlib.sha256("\n".join(str(i["text"]).strip() for i in items).encode("utf-8")).hexdigest()[:16]


def refresh(doc: dict) -> None:
    """Flags that depend on the text as it stands: name, number, long, fast, edited."""
    hi = (POEM_WORDS if doc.get("poem_lines") else LINE_WORDS)[1]
    prev_seg, prev_tok = None, "."
    for it in doc["items"]:
        said = {w.strip(EDGES).casefold() for w in str(it["text"]).split()}
        flags = [f for f in it.get("flags", []) if f.split(":")[0] in DRAFT_FLAGS       # an unsure word edited away
                 and (not (m := re.match(r"unsure: (\S+) \(\d", f)) or m.group(1).casefold() in said)]
        names = []
        for j, tok in enumerate(str(it["text"]).split()):
            bare = tok.strip(EDGES).replace("\u2019", "'")
            opens = (j == 0 and it.get("seg") != prev_seg) or prev_tok.rstrip("\"')\u201d\u2019")[-1:] in ".!?" \
                or tok[:1] in "\"'(\u201c\u2018"
            if bare and bare[0].isupper() and not opens and bare not in SELF:
                names.append(bare)
            prev_tok = tok
        prev_seg = it.get("seg")
        if names:
            flags.append("name: " + ", ".join(names))
        nums = [n["raw"] for n in numbers_in(str(it["text"])) if n["strong"]]
        if nums:
            flags.append("number: " + ", ".join(nums))
        n_words, dur = len(words_of(str(it["text"]))), it["end"] - it["start"]
        if max(len(words_of(ln)) for ln in str(it["text"]).split("\n")) > hi:
            flags.append(f"long: {n_words} words")
        if need_s(str(it["text"])) - dur > 0.015:
            flags.append(f"fast: {n_words} words in {dur:.2f} s")
        if "machine" in it and str(it["text"]).strip() != it["machine"]:
            flags.append("edited")
        it["flags"] = flags


def stats(items: list[dict]) -> dict:
    counts = Counter(len(words_of(str(i["text"]))) for i in items)
    durs = sorted(i["end"] - i["start"] for i in items)
    rates = sorted(len(words_of(str(i["text"]))) / max(i["end"] - i["start"], 1e-6) for i in items)
    return {"lines": len(items), "words": sum(k * v for k, v in counts.items()),
            "words_per_line": {str(k): counts[k] for k in sorted(counts)},
            "on_screen_s": [round(durs[0], 2), round(durs[len(durs) // 2], 2), round(durs[-1], 2)],
            "words_per_s": [round(rates[0], 2), round(rates[len(rates) // 2], 2), round(rates[-1], 2)],
            "flagged": sum(1 for i in items if i.get("flags"))}


def cell(s: str) -> str:
    return str(s).replace("|", "\\|").replace("\n", " / ")


def write_review(doc: dict, path: Path) -> None:
    st = stats(doc["items"])
    lo, hi = POEM_WORDS if doc.get("poem_lines") else LINE_WORDS
    if doc.get("approved"):
        status = f"yes, by {doc.get('approved_by')} on {doc.get('approved_on')}"
    else:
        status = "no" + (f" ({doc['approval_reset']})" if doc.get("approval_reset") else "")
    md = [f"# English subtitles to read: {Path(doc['media']).name}", "",
          f"- Made {doc['made']} by subs_translate.py: {doc['engine']}",
          f"- Spoken language: {doc.get('source_language') or 'not given'}. Said-column from: "
          f"{doc.get('transcript') or 'no transcript'}",
          f"- {st['lines']} lines, {st['words']} words. Words a line (rule {lo}-{hi}): "
          + ", ".join(f"{v} of {k}" for k, v in st["words_per_line"].items()),
          f"- On screen {st['on_screen_s'][0]}-{st['on_screen_s'][2]} s (median {st['on_screen_s'][1]}); "
          f"reading rate {st['words_per_s'][0]}-{st['words_per_s'][2]} words/s (median {st['words_per_s'][1]}). "
          f"Minimum: {MIN_ON_SCREEN_S} s and no faster than {READ_WPS:g} words/s. Times are take seconds.",
          f"- Times from: {doc.get('timing') or 'not recorded'}",
          f"- Lines with something to check: {st['flagged']}",
          f"- Approved: {status}",
          f"- Text hash: `{text_hash(doc['items'])}` (approval holds for exactly these words)", "",
          "**Director: read every line against what was said, the flagged ones first.** A machine translation "
          "gets names, numbers, tense and tone wrong. Say which lines to change. The editor changes them in "
          "`subs_en.json`, runs `review`, and you read this file again. Nothing is burned in before your yes.",
          "", "| # | time (s) | said in that span (original) | English line | check |", "|---|---|---|---|---|"]
    for it in doc["items"]:
        md.append(f"| {it['id']} | {it['start']:.2f}-{it['end']:.2f} | {cell(it.get('source') or '-')} | "
                  f"{cell(it['text'])} | {cell('; '.join(it.get('flags', [])))} |")
    if doc.get("sentences"):
        md += ["", "## By sentence (the machine's English, before any edit)", "",
               "| time (s) | said (original) | English | numbers: said / English | avg_logprob |", "|---|---|---|---|---|"]
        for s in doc["sentences"]:
            nums = " / ".join(", ".join(n["raw"] for n in numbers_in(s[k]) if n["strong"]) or "-"
                              for k in ("source", "english"))
            md.append(f"| {s['start']:.2f}-{s['end']:.2f} | {cell(s['source'] or '-')} | {cell(s['english'])} | "
                      f"{nums} | {s['avg_logprob']} |")
    if doc.get("uncovered"):
        md += ["", f"**Spoken but under no English line:** {doc['uncovered']}"]
    path.write_text("\n".join(md) + "\n", encoding="utf-8")


def load_doc(arg: Path) -> tuple[dict, Path]:
    path = arg / "subs_en.json" if arg.is_dir() else arg
    doc = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or not isinstance(doc.get("items"), list) or not doc["items"]:
        raise ValueError(f"{path}: not a subs_en.json (no items)")
    return doc, path


def save(doc: dict, path: Path) -> None:
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    write_review(doc, path.with_name("subs_en_review.md"))


def drop_stale_approval(doc: dict) -> bool:
    """Approval holds for one text. True when the words changed after it and it was reset here."""
    h = text_hash(doc["items"])
    if doc.get("approved") and doc.get("approved_hash") != h:
        doc.update(approved=False, approval_reset=f"reset {datetime.date.today().isoformat()}: the words changed "
                   f"after the approval of {doc.get('approved_on')} by {doc.get('approved_by')} "
                   f"({doc.get('approved_hash')} -> {h})", approved_by=None, approved_on=None, approved_hash=None)
        return True
    return False


# ----------------------------------------------------------------------------------------------------- commands

def cmd_draft(a) -> int:
    dest = a.out / "subs_en.json"
    if dest.exists() and not a.force:
        return refuse(f"{dest} exists; a new draft would drop its edits and approval (--force to replace it)")
    if not a.media.exists():
        return refuse(f"no such file: {a.media}")
    lo, hi = POEM_WORDS if a.poem_lines else LINE_WORDS
    language = None if a.language == "auto" else a.language
    try:
        hand = read_lines(a.lines) if a.lines else None
        words = load_transcript(a.transcript) if a.transcript else []
    except (OSError, ValueError, KeyError) as e:
        return refuse(str(e))
    timed = bool(hand) and "start" in hand[0]
    from transcribe_local import pcm, scribe_shape
    audio = pcm(a.media)
    if not len(audio):
        return refuse(f"{a.media.name}: no audio in it")
    model, took, transcript = None, {}, str(a.transcript) if a.transcript else None
    if hand is None or (not timed and not words):
        try:
            t = time.time()
            model = load_model()
            took["load"] = time.time() - t
        except NoModel as e:
            if hand is not None:
                return refuse("lines without times need --transcript (the take's word-level JSON), or \"start | end "
                              f"| text\" on every line. There is no usable local model to transcribe with: {e}")
            return refuse(f"the local model is not usable offline: {e}.\n  Nothing was downloaded. Mode 2 still "
                          "works: write the English lines by hand from the transcript, one per phrase, and run\n"
                          "  subs_translate.py draft <media> --lines <lines.txt> --transcript <words.json> -o <folder>"
                          "\n  (or give every line its times as \"start | end | text\").")
    a.out.mkdir(parents=True, exist_ok=True)
    if model is not None and not words:                             # no transcript given: the same model writes one
        t = time.time()
        segs, found = whisper(model, audio, language, "transcribe", a.vad)
        took["transcribe"] = time.time() - t
        src = a.out / "source_words.json"
        src.write_text(json.dumps(scribe_shape(segs, found, MODEL), ensure_ascii=False, indent=1), encoding="utf-8")
        words, transcript, language = load_transcript(src), str(src), language or found
    runs = quiet_runs(audio)
    pauses = find_pauses(words, runs)
    if hand is None:
        t = time.time()
        segs, found = whisper(model, audio, language, "translate", a.vad)
        took["translate"] = time.time() - t
        items, sentences = machine_lines(segs, words, pauses, runs, lo, hi)
        engine, language = f"faster-whisper {MODEL}, task=translate (local cache, offline)", language or found
        timing = "the translate segments, moved to the speech's own pauses"
    else:
        items, sentences, engine = hand_lines(hand, words, pauses, runs), [], f"hand-written lines ({a.lines})"
        timing = "the editor's own" if timed else TIMING_GUESS
    if not items:
        return refuse("no lines came out: no speech found")
    if not timed:
        fit(items, len(audio) / SR)
    tidy(items, len(audio) / SR)
    uncovered = attach_source(items, words) if words else ""
    for n, it in enumerate(items, 1):
        it.update(id=f"s{n:02d}", kind="caption")
    doc = {"tool": "subs_translate.py", "made": datetime.date.today().isoformat(), "media": str(a.media),
           "transcript": transcript, "engine": engine, "timing": timing, "source_language": language, "poem_lines": bool(a.poem_lines),
           "approved": False, "approved_by": None, "approved_on": None, "approved_hash": None,
           "sentences": sentences, "uncovered": uncovered,
           "items": [{k: it[k] for k in ("id", "kind", "text", "start", "end", "source", "flags", "seg", "machine",
                                         "confidence") if k in it} for it in items]}
    refresh(doc)
    save(doc, dest)
    st = stats(doc["items"])
    print(f"subs_translate draft: {st['lines']} lines, {st['words']} words from {a.media.name} "
          f"({len(audio) / SR:.1f} s). {engine}")
    if took:
        print("  model loaded offline: yes. " + ", ".join(f"{k} {v:.1f} s" for k, v in took.items()))
    print(f"  words a line: {st['words_per_line']}  on screen {st['on_screen_s']} s (min, median, max)  "
          f"reading rate {st['words_per_s']} words/s  pauses found: {len(pauses)}")
    print(f"  to check: {st['flagged']} lines  ->  {dest}  (approved: false)\n"
          f"  the director reads {dest.with_name('subs_en_review.md')}")
    return 0


def cmd_review(a) -> int:
    doc, path = load_doc(a.subs)
    reset = drop_stale_approval(doc)
    refresh(doc)
    save(doc, path)
    print(f"subs_translate review: {len(doc['items'])} lines, text hash {text_hash(doc['items'])}, approved: "
          f"{str(bool(doc.get('approved'))).lower()}" + (" (approval reset: the words changed)" if reset else "")
          + f" -> {path.with_name('subs_en_review.md')}")
    return 0


def cmd_approve(a) -> int:
    doc, path = load_doc(a.subs)
    if not a.director_read:
        return refuse("approval needs --director-read. Run it only after the director has read "
                      f"{path.with_name('subs_en_review.md')} and said yes.")
    review, h = path.with_name("subs_en_review.md"), text_hash(doc["items"])
    m = re.search(r"Text hash: `([0-9a-f]{16})`", review.read_text(encoding="utf-8")) if review.exists() else None
    if not m or m.group(1) != h:
        return refuse(f"{review.name} does not show these lines (the JSON was edited after it was written). "
                      "Run `review`, and the director reads the new file.")
    doc.update(approved=True, approved_by=a.by, approved_on=datetime.date.today().isoformat(), approved_hash=h)
    doc.pop("approval_reset", None)
    save(doc, path)
    print(f"subs_translate approve: {len(doc['items'])} lines approved by {a.by} on {doc['approved_on']} "
          f"(text hash {h})")
    return 0


def cmd_export(a) -> int:
    doc, path = load_doc(a.subs)
    if drop_stale_approval(doc):
        refresh(doc)
        save(doc, path)
        return refuse(f"the words changed after approval, so it is reset ({doc['approval_reset']}). "
                      "The director reads the new subs_en_review.md, then `approve` again.")
    if not doc.get("approved"):
        return refuse(f"{path.name} is not approved. The director reads subs_en_review.md first; then "
                      "`approve --director-read`.")
    items, bad = doc["items"], []
    for prev, it in zip([None] + items, items):
        if not str(it["text"]).strip():
            bad.append(f"{it['id']} has no text")
        if it["end"] <= it["start"]:
            bad.append(f"{it['id']} ends before it starts")
        if prev and it["start"] < prev["end"] - 1e-6:
            bad.append(f"{it['id']} starts before {prev['id']} ends")
    if bad:
        return refuse("the times don't hold: " + "; ".join(bad))
    out = a.out or path.with_name("subs_en_items.json")
    out.write_text(json.dumps([{"id": it["id"], "kind": "caption", "text": str(it["text"]).strip(),
                                "start": round(it["start"] + a.offset, 3), "end": round(it["end"] + a.offset, 3)}
                               for it in items], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"subs_translate export: {len(items)} approved lines (by {doc.get('approved_by')}, "
          f"{doc.get('approved_on')}) -> {out}")
    cmd = [sys.executable, str(Path(__file__).with_name("caption_lint.py")), str(out), "-o",
           str(out.parent / "caption_lint")]
    cmd += (["--poem-lines"] if doc.get("poem_lines") else []) + (["--names", str(a.names)] if a.names else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    print((r.stdout + r.stderr).strip())
    return r.returncode if r.returncode in (0, 1) else 3


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("draft", help="English lines with times, for the director to read")
    d.add_argument("media", type=Path, help="the take: audio or video")
    d.add_argument("-o", "--out", type=Path, required=True, help="folder for subs_en.json and subs_en_review.md")
    d.add_argument("--transcript", type=Path, help="word-level transcript of the take (transcribe_local.py JSON)")
    d.add_argument("--lines", type=Path, help="mode 2: English lines written by hand, one per phrase")
    d.add_argument("--language", default="hi", help="spoken language (hi for Hindi and Hinglish; auto to detect)")
    d.add_argument("--poem-lines", action="store_true", help="one line of 3-8 words instead of 2-4 (CLAUDE.md §3)")
    d.add_argument("--vad", action="store_true", help="skip non-speech with Whisper's voice detector")
    d.add_argument("--force", action="store_true", help="replace an existing subs_en.json")
    d.set_defaults(run=cmd_draft)
    r = sub.add_parser("review", help="rewrite the review file after hand edits")
    r.add_argument("subs", type=Path)
    r.set_defaults(run=cmd_review)
    p = sub.add_parser("approve", help="record the director's yes (only after the director read the review file)")
    p.add_argument("subs", type=Path)
    p.add_argument("--director-read", action="store_true",
                   help="the director has read subs_en_review.md and said yes")
    p.add_argument("--by", default="director", help="who read and approved")
    p.set_defaults(run=cmd_approve)
    e = sub.add_parser("export", help="caption items for the overlay render; refuses unless approved")
    e.add_argument("subs", type=Path)
    e.add_argument("-o", "--out", type=Path, help="items file (default: subs_en_items.json beside the subs file)")
    e.add_argument("--offset", type=float, default=0.0, help="seconds added to every time (take -> reel seconds)")
    e.add_argument("--names", type=Path, help="names file for caption_lint.py")
    e.set_defaults(run=cmd_export)
    a = ap.parse_args()
    try:
        return a.run(a)
    except (OSError, ValueError) as err:
        return refuse(str(err))


if __name__ == "__main__":
    sys.exit(main())
