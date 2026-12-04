#!/usr/bin/env python3
"""Check a reel's on-screen text before the overlay render: reading rate, line length, safe zone, spoken words and numbers, names, hook clutter.

Captions, titles and cards are rendered to 1080x1920 overlays (HyperFrames, ffmpeg, PNG cards) and nothing reads
the words again after that. This reads the text items first and writes one row per problem.

Input: a JSON list of text items (or {"items": [...]}). Times are reel seconds; a line break is "\\n".

  [{"id": "c01", "kind": "caption", "text": "Minimax just made it", "start": 2.26, "end": 3.0},
   {"id": "k01", "kind": "card", "text": "95% cheaper", "start": 3.0, "end": 6.0, "box": [140, 700, 760, 260]}]

  kind   caption (follows the speech), card or title. Default caption.
  box    optional [x, y, w, h] of the drawn text in px on 1080x1920. Without it the safe zone is not checked.

--subs reads the two subtitle files reels keep in analysis/ instead of (or as well as) an items file:
  a list of {"card", "text", "f0", "f1"} in frames (needs --fps), or {"blocks": [[start_s, end_s, "line one|line two"]]}.
EDL overlays (analysis/edl_v<N>.json) carry only file, start and end, so there is no EDL adapter.

Checks:
  rate          words / seconds on screen. A card or title is read cold: FAIL above 4.0 words/s, WARN above
                3.0. A caption follows the speech, so it can't be slower than the voice (the references
                speak at 3.0-4.3 words/s on average, faster in bursts): FAIL above 6.0, WARN above 5.0.
  short         WARN when an item is on screen under 0.4 s.
  line-words    captions: WARN on a line over 4 words (studio rule: 2-4 words a line).
                With --poem-lines (a poem, a letter or slow narration: CLAUDE.md §3, V5): one line of
                3-8 words a spoken line; WARN on a line over 8 words or a caption of more than one line.
                A card on screen 9 s or longer is a held text card (CLAUDE.md §3, V5, v0.18): WARN on a
                line over 6 words, or on more than 15 words in all. Shorter cards are not checked.
  safe-zone     with a box: FAIL inside the top 220 px, bottom 320 px or right 120 px, or off the frame.
  not-spoken    with --transcript, captions only: WARN on words not spoken within the item's span +/- 1.0 s.
  number        with --transcript: a number on screen that differs from a number spoken in that span (digits in
                any script, and simple English number words) is a FAIL on a caption and a WARN on a card or
                title, which may not follow the speech. A number with no spoken number to compare is a WARN on
                a caption and a note on a card or title.
  name          with --names (one name or term per line): FAIL on text within a small edit distance of a listed
                name but not equal to it. A real word that sits one letter from a name: list it in the file too.
  hook-overlap  WARN when two items are on screen at once inside the first 3 s.

Text can be Hinglish, Devanagari or Bengali: words are split on whitespace and compared after Unicode
normalisation (NFKC, case-folded, punctuation dropped). The report lists what a run could not compare:
speech in another script than the caption, Hindi number words, items without a box.

Usage:
  ./.venv/bin/python scripts/caption_lint.py projects/<reel>/analysis/text_items_v1.json \\
      --transcript projects/<reel>/transcripts/<take>.json --names projects/<reel>/analysis/names.txt \\
      -o projects/<reel>/analysis/caption_lint_v1

Writes caption_lint.md and caption_lint.json in the -o folder. Exit 0 PASS or WARN, 1 FAIL, 2 couldn't run.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

W, H = 1080, 1920
SAFE = {"top": 220, "bottom": 320, "right": 120}    # Instagram UI bands (CLAUDE.md §3, V5)
FAIL_WPS = 4.0              # words per second on screen, card or title (read cold)
WARN_WPS = 3.0
CAP_FAIL_WPS = 6.0          # caption: follows the speech, which runs 3.0-4.3 words/s in the references
CAP_WARN_WPS = 5.0
MIN_ON_SCREEN_S = 0.4
MAX_LINE_WORDS = 4          # captions: 2-4 words a line
POEM_MAX_LINE_WORDS = 8     # --poem-lines: one subtitle line of 3-8 words a spoken line (CLAUDE.md §3, V5)
HELD_CARD_S = 9.0           # a card on screen this long is a held text card (CLAUDE.md §3, V5, v0.18)
HELD_CARD_LINE_WORDS = 6    # its lines run to 6 words
HELD_CARD_WORDS = 15        # and it carries 7-15 words in all
SPAN_PAD_S = 1.0            # speech is searched this far either side of the item
NAME_MAX_DIST = 2           # edits allowed for "nearly a listed name" (1 for names under 8 letters)
NAME_MIN_LEN = 5            # shorter names are not fuzzy-matched: too many real words sit one letter away
HOOK_S = 3.0
OVERLAP_MIN_S = 0.04        # one frame of touch at a cut is not an overlap

KINDS = ("caption", "card", "title")
NUKTAS = {"\u093c", "\u09bc", "\u0a3c", "\u0abc", "\u0b3c"}
SPLIT_INSIDE = re.compile(r"[/\\|]")

UNITS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
         "nine": 9}
TEENS = {"ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
         "seventeen": 17, "eighteen": 18, "nineteen": 19}
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fourty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
        "eighty": 80, "ninety": 90}
SCALES = {"thousand": 1e3, "million": 1e6, "billion": 1e9, "trillion": 1e12, "lakh": 1e5, "lakhs": 1e5,
          "lac": 1e5, "lacs": 1e5, "crore": 1e7, "crores": 1e7}
SUFFIX = {"k": 1e3, "m": 1e6, "mn": 1e6, "b": 1e9, "bn": 1e9, "cr": 1e7}       # glued to the digits: 5k, 2M
ORDINALS = {"third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10,
            "eleventh": 11, "twelfth": 12, "thirteenth": 13, "fourteenth": 14, "fifteenth": 15, "sixteenth": 16,
            "seventeenth": 17, "eighteenth": 18, "nineteenth": 19, "twentieth": 20, "thirtieth": 30,
            "fortieth": 40, "fiftieth": 50, "hundredth": 100, "thousandth": 1000}
ATOM = re.compile(r"(?P<num>\d{1,3}(?:,\d{2,3})*,\d{3}(?:\.\d+)?|\d+(?:\.\d+)?|(?<!\d)\.\d+)|(?P<word>[^\W\d_]+)")


# ---------- text ----------
def fold_digits(s: str) -> str:
    """NFKC, with every Unicode decimal digit (Devanagari, Bengali, full-width) as ASCII."""
    s = unicodedata.normalize("NFKC", s)
    return "".join(str(unicodedata.decimal(c)) if unicodedata.category(c) == "Nd" else c for c in s)


def norm(tok: str) -> str:
    """Comparison form: NFKC, case-folded, digits as ASCII, punctuation / symbols / zero-width dropped.
    Combining marks stay (Devanagari matras); the nukta goes and chandrabindu reads as anusvara."""
    out = []
    for c in fold_digits(tok).casefold():
        if c in NUKTAS:
            continue
        if c == "\u0901":
            c = "\u0902"
        if unicodedata.category(c)[0] in "LNM":
            out.append(c)
    return "".join(out)


def is_word(tok: str) -> bool:
    return any(unicodedata.category(c)[0] in "LN" for c in tok)


def words_of(text: str) -> list[str]:
    """What a viewer reads: whitespace tokens that hold a letter or a digit."""
    return [t for t in text.split() if is_word(t)]


def pieces(text: str) -> list[tuple[str, str]]:
    """(raw, normalised) per word, with dashes and slashes inside a token split: twenty-four, 24/7."""
    out = []
    for tok in text.split():
        tok = re.sub(r"['\u2019]s\b", "", tok)                       # Claude's -> Claude
        tok = "".join(" " if unicodedata.category(c) == "Pd" else c for c in SPLIT_INSIDE.sub(" ", tok))
        for p in tok.split():
            n = norm(p)
            if n:
                out.append((p.strip(".,;:!?\"'()[]{}\u201c\u201d\u2018\u2019\u2026\u0964"), n))
    return out


def script_of(tok: str) -> str:
    for c in tok:
        if unicodedata.category(c)[0] == "L":
            return unicodedata.name(c, "UNKNOWN").split()[0]
    return ""


def main_script(toks: list[str]) -> str:
    count: dict[str, int] = {}
    for t in toks:
        s = script_of(t)
        if s:
            count[s] = count.get(s, 0) + 1
    return max(count, key=count.get) if count else ""


def osa(a: str, b: str, cap: int) -> int:
    """Edit distance with swaps of neighbouring letters; returns cap + 1 as soon as it is over cap."""
    if abs(len(a) - len(b)) > cap:
        return cap + 1
    prev2: list[int] = []
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                cur[j] = min(cur[j], prev2[j - 2] + 1)
        if min(cur) > cap:
            return cap + 1
        prev2, prev = prev, cur
    return prev[-1]


# ---------- numbers ----------
def numbers_in(text: str) -> list[dict]:
    """Numbers in a text: {value, base, scaled, strong, raw}. strong = a claim (digits, or a number word that
    is not a lone "one" or a lone "million"); weak = evidence only (ordinals, lone "one", lone scale words)."""
    s = fold_digits(text).casefold()
    atoms = [(m.lastgroup, m.group(), m.start(), m.end()) for m in ATOM.finditer(s)]
    out: list[dict] = []
    i = 0

    def gap(k: int) -> str:                                         # text between atom k and atom k + 1
        return s[atoms[k][3]:atoms[k + 1][2]] if k + 1 < len(atoms) else "\n"

    def soft(k: int) -> bool:                                       # only spaces or a hyphen in between
        return gap(k).strip(" \t-\u2010\u2011") == "" and "\n" not in gap(k)

    while i < len(atoms):
        kind, tok, _, _ = atoms[i]
        if kind == "num":
            base = float(tok.replace(",", ""))
            value, scaled, raw = base, False, tok
            if i + 1 < len(atoms) and atoms[i + 1][0] == "word":
                nxt = atoms[i + 1][1]
                if gap(i) == "" and nxt in SUFFIX:
                    value, scaled, raw = base * SUFFIX[nxt], True, tok + nxt
                    i += 1
                else:
                    while i + 1 < len(atoms) and soft(i) and (atoms[i + 1][1] in SCALES
                                                              or atoms[i + 1][1] == "hundred"):
                        value *= SCALES.get(atoms[i + 1][1], 100.0)
                        scaled, raw = True, f"{raw} {atoms[i + 1][1]}"
                        i += 1
            out.append({"value": value, "base": base, "scaled": scaled, "strong": True, "raw": raw})
            i += 1
            continue
        if tok in ORDINALS:
            out.append({"value": float(ORDINALS[tok]), "base": float(ORDINALS[tok]), "scaled": False,
                        "strong": False, "raw": tok})
            i += 1
            continue
        if not (tok in UNITS or tok in TEENS or tok in TENS or tok in SCALES or tok == "hundred"):
            i += 1
            continue
        # a run of English cardinal words: "two thousand five hundred", "twenty-four", "seven"
        total, cur, last, run = 0.0, 0.0, "", []
        while i < len(atoms) and atoms[i][0] == "word":
            w = atoms[i][1]
            if w in UNITS:
                if last in ("unit", "teen") or (last == "tens" and cur % 10):
                    break
                cur, last = cur + UNITS[w], "unit"
            elif w in TEENS:
                if last in ("unit", "teen", "tens"):
                    break
                cur, last = cur + TEENS[w], "teen"
            elif w in TENS:
                if last in ("unit", "teen", "tens"):
                    break
                cur, last = cur + TENS[w], "tens"
            elif w == "hundred":
                if last == "hundred":
                    break
                cur, last = max(cur, 1.0) * 100, "hundred"
            elif w in SCALES:
                total, cur, last = total + max(cur, 1.0) * SCALES[w], 0.0, "scale"
            else:
                break
            run.append(w)
            i += 1
            if not (i < len(atoms) and soft(i - 1)):
                break
        value = total + cur
        if run and i + 1 < len(atoms) and atoms[i][1] == "point" and soft(i - 1) and atoms[i + 1][1] in UNITS:
            j, digits = i + 1, ""                                   # "two point five"
            while j < len(atoms) and atoms[j][1] in UNITS and soft(j - 1):
                digits += str(UNITS[atoms[j][1]])
                j += 1
            value, run, i = value + float("0." + digits), run + ["point"] + list(digits), j
        lone = len(run) == 1 and (run[0] == "one" or run[0] in SCALES or run[0] == "hundred")
        out.append({"value": value, "base": value, "scaled": any(w in SCALES for w in run),
                    "strong": not lone, "raw": " ".join(run)})
    return out


def same_number(a: dict, b: dict) -> bool:
    def eq(x: float, y: float) -> bool:
        return abs(x - y) <= 1e-9 * max(1.0, abs(x), abs(y))
    return eq(a["value"], b["value"]) or (a["scaled"] != b["scaled"] and eq(a["base"], b["base"]))


def fmt_num(v: float) -> str:
    return f"{v:,.0f}" if float(v).is_integer() else f"{v:g}"


# ---------- inputs ----------
def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        raise ValueError(f"{path.name} is not readable JSON: {e}") from None


def load_items(path: Path) -> list[dict]:
    data = read_json(path)
    rows = data.get("items") if isinstance(data, dict) else data
    if not isinstance(rows, list):
        raise ValueError(f"{path.name}: expected a JSON list of text items, or {{\"items\": [...]}}")
    items = []
    for n, r in enumerate(rows, 1):
        if not isinstance(r, dict) or "text" not in r or "start" not in r or "end" not in r:
            raise ValueError(f"{path.name}: item {n} needs text, start and end")
        items.append({"id": str(r.get("id") or f"item_{n:02d}"), "kind": r.get("kind", "caption"),
                      "text": str(r["text"]), "start": float(r["start"]), "end": float(r["end"]),
                      "box": r.get("box")})
    return items


def load_subs(path: Path, fps: float | None) -> list[dict]:
    """The two subtitle files reels write to analysis/: frame cards, or second blocks with | as the line break."""
    data = read_json(path)
    items = []
    if isinstance(data, dict) and isinstance(data.get("blocks"), list):
        for n, b in enumerate(data["blocks"], 1):
            items.append({"id": f"sub_{n:02d}", "kind": "caption", "text": str(b[2]).replace("|", "\n"),
                          "start": float(b[0]), "end": float(b[1]), "box": None})
    elif isinstance(data, list) and data and all(isinstance(r, dict) and "f0" in r and "f1" in r for r in data):
        if not fps:
            raise ValueError(f"{path.name} is in frames (f0, f1): give --fps, the sequence frame rate")
        for n, r in enumerate(data, 1):
            stem = Path(str(r.get("card") or f"sub_{n:02d}")).stem
            items.append({"id": stem, "kind": "caption" if stem.startswith("sub") else "card",
                          "text": str(r["text"]), "start": r["f0"] / fps, "end": r["f1"] / fps, "box": None})
    else:
        raise ValueError(f"{path.name}: not a subtitle file this reads (a list of card/text/f0/f1 rows, "
                         f"or {{\"blocks\": [[start, end, text]]}})")
    return items


def check_items(items: list[dict]) -> None:
    seen: set[str] = set()
    for it in items:
        if it["kind"] not in KINDS:
            raise ValueError(f"item {it['id']}: kind {it['kind']!r} is not one of {', '.join(KINDS)}")
        if not it["end"] > it["start"] >= 0:
            raise ValueError(f"item {it['id']}: end {it['end']} must be after start {it['start']}, both >= 0")
        box = it["box"]
        if box is not None and not (isinstance(box, (list, tuple)) and len(box) == 4
                                    and all(isinstance(v, (int, float)) for v in box)
                                    and box[2] > 0 and box[3] > 0):
            raise ValueError(f"item {it['id']}: box must be [x, y, w, h] in px with w and h above 0")
        if it["id"] in seen:
            raise ValueError(f"item id {it['id']!r} is used twice")
        seen.add(it["id"])


def load_transcript(path: Path) -> list[dict]:
    data = read_json(path)
    rows = data.get("words") if isinstance(data, dict) else data
    if not isinstance(rows, list):
        raise ValueError(f"{path.name}: no word list (expected words[{{text, start, end, type}}])")
    words = [{"text": str(w["text"]), "start": float(w["start"]), "end": float(w["end"])}
             for w in rows if isinstance(w, dict) and w.get("type", "word") == "word"
             and w.get("start") is not None and w.get("end") is not None]
    if not words:
        raise ValueError(f"{path.name}: no timed words in it")
    glued: list[dict] = []          # Whisper splits numbers: "$1" + ".20." -> "$1.20.", "2" + ".5" -> "2.5"
    for w in sorted(words, key=lambda w: w["start"]):
        t = fold_digits(w["text"].strip())
        if glued and re.match(r"[.,]\d", t) and re.search(r"\d$", glued[-1]["text"]):
            glued[-1] = {"text": glued[-1]["text"] + t, "start": glued[-1]["start"], "end": w["end"]}
        elif t:
            glued.append({"text": t, "start": w["start"], "end": w["end"]})
    return glued


def load_names(path: Path) -> list[str]:
    rows = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines()]
    return [ln for ln in rows if ln and not ln.startswith("#")]


def spoken_text(words: list[dict], t0: float, t1: float) -> str:
    """The words spoken in a span: every word that overlaps it."""
    return " ".join(w["text"] for w in words if w["end"] >= t0 and w["start"] <= t1)


# ---------- checks ----------
def lint(items: list[dict], words: list[dict] | None, names: list[str] | None, th: dict):
    rows: list[dict] = []
    notes: list[str] = []

    def add(it: dict, check: str, sev: str, what: str, fix: str) -> None:
        rows.append({"id": it["id"], "time": f"{it['start']:.2f}-{it['end']:.2f}", "start": round(it["start"], 3),
                     "end": round(it["end"], 3), "kind": it["kind"], "check": check, "severity": sev,
                     "what": what, "fix": fix})

    # names: normalised form with single spaces, and how far a typo may sit
    listed, short_names = [], []
    for nm in names or []:
        key = " ".join(n for _, n in pieces(nm))
        if not key:
            continue
        if len(key.replace(" ", "")) < th["name_min_len"]:
            short_names.append(nm)
        listed.append({"name": nm, "key": key, "n": len(key.split()),
                       "fuzzy": len(key.replace(" ", "")) >= th["name_min_len"],
                       "cap": min(th["name_dist"], max(1, len(key.replace(" ", "")) // 4))})
    name_keys = {x["key"] for x in listed}
    if short_names:
        notes.append(f"Names under {th['name_min_len']} letters are matched exactly only, so a typo of them is "
                     f"not caught: {', '.join(short_names)}.")

    unboxed = [it["id"] for it in items if it["box"] is None]
    if unboxed:
        notes.append(f"Safe zone not checked on {len(unboxed)} of {len(items)} items: no box given.")
    if words is None:
        notes.append("No transcript given: spoken words and numbers were not compared.")
    if names is None:
        notes.append("No names file given: names were not checked.")
    cross_script: list[str] = []
    card_numbers: list[str] = []

    for it in items:
        dur = it["end"] - it["start"]
        lines = [ln for ln in it["text"].split("\n") if ln.strip()]
        n_words = len(words_of(it["text"]))

        # 1 reading rate
        if n_words:
            wps = n_words / dur
            cap = it["kind"] == "caption"
            fail_wps = th["cap_fail_wps"] if cap else th["fail_wps"]
            warn_wps = th["cap_warn_wps"] if cap else th["warn_wps"]
            hold, keep = n_words / warn_wps, int(dur * warn_wps)
            fix = (f"Hold it {hold:.1f} s or longer, or cut it to {keep} word{'s' if keep != 1 else ''}"
                   if 1 <= keep < n_words else f"Hold it {hold:.2f} s or longer")
            count = f"{n_words} word{'s' if n_words != 1 else ''}"
            if wps > fail_wps:
                add(it, "rate", "FAIL", f"{count} in {dur:.2f} s = {wps:.1f} words/s "
                    f"(limit {fail_wps:.1f} for a {it['kind']})", fix + f" ({warn_wps:.1f} words/s).")
            elif wps > warn_wps:
                add(it, "rate", "WARN", f"{count} in {dur:.2f} s = {wps:.1f} words/s "
                    f"(comfortable up to {warn_wps:.1f} for a {it['kind']})", fix + ".")
        if dur < th["min_s"]:
            add(it, "short", "WARN", f"on screen {dur:.2f} s (under {th['min_s']:g} s)",
                f"Hold it {th['min_s']:g} s or longer, or join it to the next item.")

        # 2 words per line
        if it["kind"] == "caption":
            long = [(k, len(words_of(ln)), ln.strip()) for k, ln in enumerate(lines, 1)
                    if len(words_of(ln)) > th["max_line_words"]]
            if long:
                what = "; ".join(f"line {k} has {n} words: \"{ln}\"" for k, n, ln in long)
                add(it, "line-words", "WARN", what,
                    (f"Split it into two subtitles of 3-{th['max_line_words']} words, at a phrase."
                     if th.get("poem_lines") else
                     f"Break it into lines of 2-{th['max_line_words']} words, or split it into two captions."))
            if th.get("poem_lines") and len(lines) > 1:
                add(it, "line-words", "WARN", f"{len(lines)} lines; a poem subtitle is one line",
                    "Put the spoken line on one line, or split it into two subtitles at a phrase.")
        elif it["kind"] == "card" and dur >= HELD_CARD_S:
            long = [(k, len(words_of(ln)), ln.strip()) for k, ln in enumerate(lines, 1)
                    if len(words_of(ln)) > HELD_CARD_LINE_WORDS]
            if long:
                what = "; ".join(f"line {k} has {n} words: \"{ln}\"" for k, n, ln in long)
                add(it, "line-words", "WARN", what,
                    f"A held text card takes lines of up to {HELD_CARD_LINE_WORDS} words: break the line at a phrase.")
            if n_words > HELD_CARD_WORDS:
                add(it, "line-words", "WARN",
                    f"{n_words} words on a held card (7-{HELD_CARD_WORDS} read well in one hold)",
                    "Cut words, or split it into two cards.")

        # 3 safe zone
        if it["box"] is not None:
            x, y, w, h = (float(v) for v in it["box"])
            lo_y, hi_y, hi_x = th["safe_top"], H - th["safe_bottom"], W - th["safe_right"]
            bad, moves = [], []
            if y < lo_y:
                bad.append(f"top edge y={y:g} is {lo_y - y:g} px inside the top {lo_y} px")
                moves.append(f"down {lo_y - y:g} px")
            if y + h > hi_y:
                bad.append(f"bottom edge y={y + h:g} is {y + h - hi_y:g} px inside the bottom "
                           f"{th['safe_bottom']} px")
                moves.append(f"up {y + h - hi_y:g} px")
            if x + w > hi_x:
                bad.append(f"right edge x={x + w:g} is {x + w - hi_x:g} px inside the right "
                           f"{th['safe_right']} px")
                moves.append(f"left {x + w - hi_x:g} px")
            if x < 0:
                bad.append(f"left edge x={x:g} is off the frame")
                moves.append(f"right {-x:g} px")
            if bad:
                too_big = h > hi_y - lo_y or w > hi_x
                fix = (f"The box ({w:g}x{h:g}) is bigger than the safe area ({hi_x}x{hi_y - lo_y}): "
                       f"set the type smaller or break the lines." if too_big
                       else f"Move it {' and '.join(moves)}.")
                add(it, "safe-zone", "FAIL", "; ".join(bad), fix)

        toks = pieces(it["text"])

        # 4 against the speech
        if words is not None:
            t0, t1 = it["start"] - th["pad_s"], it["end"] + th["pad_s"]
            said_text = spoken_text(words, t0, t1)
            said = [n for _, n in pieces(said_text)]
            said_set = set(said) | {a + b for a, b in zip(said, said[1:])}
            span = f"{max(t0, 0):.2f}-{t1:.2f} s"

            if it["kind"] == "caption":
                mine = [(raw, n) for raw, n in toks if not any(c.isdigit() for c in n)]
                s_cap, s_said = main_script([n for _, n in mine]), main_script(said)
                if mine and not s_said:
                    add(it, "not-spoken", "WARN", f"no speech in {span}; the caption has {len(mine)} words",
                        "Move the caption onto its line, or make it a card if it is not meant to follow the "
                        "speech.")
                elif mine and s_cap != s_said:
                    cross_script.append(f"{it['id']} ({s_cap.title()} text, {s_said.title()} speech)")
                elif mine:
                    missing = []
                    for k, (raw, n) in enumerate(mine):
                        nxt = mine[k + 1][1] if k + 1 < len(mine) else ""
                        prv = mine[k - 1][1] if k else ""
                        if n in said_set or n + nxt in said_set or prv + n in said_set:
                            continue
                        cap = max(1, len(n) // 4)
                        near = min(said, key=lambda sw: osa(n, sw, cap))
                        missing.append(f"{raw} (heard \"{near}\")" if osa(n, near, cap) <= cap else raw)
                    if missing:
                        add(it, "not-spoken", "WARN",
                            f"{len(missing)} of {len(mine)} words not spoken in {span}: {', '.join(missing)}",
                            "Match the caption to the spoken words (or the transcript is wrong: check by ear).")

            shown = numbers_in(it["text"])
            claims = [c for c in shown if c["strong"]]
            heard = numbers_in(said_text)
            for a, b in zip(list(heard), heard[1:]):               # "twenty twenty-six" -> 2026, weak
                if (a["value"].is_integer() and b["value"].is_integer() and 10 <= a["value"] <= 99
                        and 0 <= b["value"] <= 99):
                    v = a["value"] * 100 + b["value"]
                    heard.append({"value": v, "base": v, "scaled": False, "strong": False, "raw": "joined"})
            wrong = [c for c in claims if not any(same_number(c, s) for s in heard)]
            free = [s for s in heard if s["strong"] and not any(same_number(c, s) for c in shown)]
            if wrong and free:                                      # a caption follows the speech; a card may not
                add(it, "number", "FAIL" if it["kind"] == "caption" else "WARN",
                    f"on screen {', '.join(c['raw'] for c in wrong)}; spoken in {span}: "
                    f"{', '.join(dict.fromkeys(fmt_num(s['value']) for s in free))}",
                    "Write the number that is spoken, or fix the VO line." if it["kind"] == "caption"
                    else f"If this {it['kind']} states the spoken figure, write the number that is spoken.")
            elif wrong and it["kind"] == "caption":
                add(it, "number", "WARN",
                    f"on screen {', '.join(c['raw'] for c in wrong)}; no other number recognised in the speech "
                    f"in {span}, so it can't be compared",
                    "Check the number against the VO by ear.")
            elif wrong:
                card_numbers.append(f"{it['id']} ({', '.join(c['raw'] for c in wrong)})")

        # 5 names
        if listed:
            norms = [n for _, n in toks]
            hits = []
            for nm in listed:
                if not nm["fuzzy"]:
                    continue
                for size in {max(1, nm["n"] - 1), nm["n"], nm["n"] + 1}:
                    for k in range(len(norms) - size + 1):
                        win = " ".join(norms[k:k + size])
                        if win in name_keys or win in (nm["key"] + "s", nm["key"] + "es"):
                            continue
                        if any(" ".join(norms[a:a + nm["n"]]) in (nm["key"], nm["key"] + "s", nm["key"] + "es")
                               for a in range(k, k + size - nm["n"] + 1)):
                            continue                                # the name itself, with a neighbour
                        d = osa(win, nm["key"], nm["cap"])
                        if d <= nm["cap"]:
                            hits.append((d, size, k, nm["name"]))
            used: set[int] = set()
            for d, size, k, name in sorted(hits):
                if used & set(range(k, k + size)):
                    continue
                used |= set(range(k, k + size))
                seen_txt = " ".join(raw for raw, _ in toks[k:k + size])
                add(it, "name", "FAIL", f"misspelled name: \"{seen_txt}\" is {d} edit{'s' if d > 1 else ''} "
                    f"from \"{name}\"", f"Write \"{name}\". If \"{seen_txt}\" is a real word here, add it to "
                    f"the names file.")

    # 6 two items at once in the hook
    order = sorted(items, key=lambda it: (it["start"], it["end"]))
    for a_i, a in enumerate(order):
        for b in order[a_i + 1:]:
            lo, hi = max(a["start"], b["start"]), min(a["end"], b["end"])
            if hi - lo > th["overlap_s"] and lo < th["hook_s"]:
                add(b, "hook-overlap", "WARN",
                    f"on screen with {a['id']} from {lo:.2f} to {hi:.2f} s, inside the first {th['hook_s']:g} s",
                    "Show one text item at a time in the hook: move or shorten one of them.")

    if cross_script:
        notes.append("Spoken words not compared where the caption and the speech are in different scripts "
                     "(a translation or a transliteration): " + ", ".join(cross_script) + ".")
    if card_numbers:
        notes.append("Numbers on cards or titles with no spoken number near them, not compared: "
                     + ", ".join(card_numbers) + ".")
    if words is not None:
        notes.append("Numbers are read as digits (any script) and simple English number words. Hindi or "
                     "Hinglish number words, fractions said in words and a lone \"one\" are not compared.")
    rows.sort(key=lambda r: (r["start"], r["severity"] != "FAIL", r["id"], r["check"]))
    return rows, notes


# ---------- report ----------
def cell(s: str) -> str:
    return str(s).replace("|", "\\|").replace("\n", " / ")


def write_report(out: Path, rows: list[dict], notes: list[str], items: list[dict], verdict: str,
                 sources: dict, th: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    n_fail = sum(r["severity"] == "FAIL" for r in rows)
    n_warn = len(rows) - n_fail
    (out / "caption_lint.json").write_text(json.dumps(
        {"verdict": verdict, "items": len(items), "fail": n_fail, "warn": n_warn, "sources": sources,
         "thresholds": th, "frame": [W, H], "findings": rows, "not_compared": notes},
        indent=1, ensure_ascii=False), encoding="utf-8")
    md = [f"# Caption lint: {verdict}", "",
          f"{len(items)} text items, {n_fail} FAIL, {n_warn} WARN.", ""]
    md += [f"- {k}: `{v}`" for k, v in sources.items() if v]
    md += ["", "## Findings", ""]
    if rows:
        md += ["| Item | Time (s) | Check | Severity | What | Fix |", "|---|---|---|---|---|---|"]
        md += [f"| {cell(r['id'])} | {r['time']} | {r['check']} | {r['severity']} | {cell(r['what'])} | "
               f"{cell(r['fix'])} |" for r in rows]
    else:
        md.append("None.")
    md += ["", "## Not checked or not compared", ""]
    md += [f"- {n}" for n in notes] or ["- Nothing."]
    md += ["", "## Limits used", "",
           f"- Reading rate, card or title: FAIL above {th['fail_wps']:g} words/s, WARN above {th['warn_wps']:g}. "
           f"Caption: FAIL above {th['cap_fail_wps']:g}, WARN above {th['cap_warn_wps']:g}. "
           f"WARN under {th['min_s']:g} s on screen.",
           f"- Caption lines: WARN above {th['max_line_words']} words."
           + (" Poem lines (--poem-lines): one line a subtitle." if th.get("poem_lines") else ""),
           f"- Held card (on screen {HELD_CARD_S:g} s or longer): WARN on a line above {HELD_CARD_LINE_WORDS} words, "
           f"or above {HELD_CARD_WORDS} words in all.",
           f"- Safe zone on {W}x{H}: clear of top {th['safe_top']} px, bottom {th['safe_bottom']} px, "
           f"right {th['safe_right']} px.",
           f"- Speech: the item's span +/- {th['pad_s']:g} s. Names: up to {th['name_dist']} edits, names of "
           f"{th['name_min_len']} letters or more. Hook: first {th['hook_s']:g} s.", ""]
    (out / "caption_lint.md").write_text("\n".join(md), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("items", nargs="?", type=Path, help="JSON list of text items (see above)")
    ap.add_argument("--subs", type=Path, help="a reel's analysis/subtitles_v<N>.json (frame cards or blocks)")
    ap.add_argument("--fps", type=float, help="sequence frame rate, for a --subs file in frames")
    ap.add_argument("--transcript", type=Path, help="word-level transcript JSON (words[{text, start, end, type}])")
    ap.add_argument("--names", type=Path, help="text file, one name or term per line (# starts a comment)")
    ap.add_argument("-o", "--out", type=Path, required=True, help="folder for caption_lint.md and .json")
    ap.add_argument("--fail-wps", type=float, default=FAIL_WPS, help=f"card or title, default {FAIL_WPS}")
    ap.add_argument("--warn-wps", type=float, default=WARN_WPS, help=f"card or title, default {WARN_WPS}")
    ap.add_argument("--caption-fail-wps", type=float, default=CAP_FAIL_WPS, help=f"default {CAP_FAIL_WPS}")
    ap.add_argument("--caption-warn-wps", type=float, default=CAP_WARN_WPS, help=f"default {CAP_WARN_WPS}")
    ap.add_argument("--min-s", type=float, default=MIN_ON_SCREEN_S, help=f"default {MIN_ON_SCREEN_S}")
    ap.add_argument("--max-line-words", type=int, default=MAX_LINE_WORDS, help=f"default {MAX_LINE_WORDS}")
    ap.add_argument("--poem-lines", action="store_true",
                    help=f"a poem, a letter or slow narration: one subtitle line of 3-{POEM_MAX_LINE_WORDS} words")
    ap.add_argument("--safe-top", type=int, default=SAFE["top"], help=f"default {SAFE['top']}")
    ap.add_argument("--safe-bottom", type=int, default=SAFE["bottom"], help=f"default {SAFE['bottom']}")
    ap.add_argument("--safe-right", type=int, default=SAFE["right"], help=f"default {SAFE['right']}")
    ap.add_argument("--pad-s", type=float, default=SPAN_PAD_S, help=f"default {SPAN_PAD_S}")
    ap.add_argument("--name-dist", type=int, default=NAME_MAX_DIST, help=f"default {NAME_MAX_DIST}")
    ap.add_argument("--name-min-len", type=int, default=NAME_MIN_LEN, help=f"default {NAME_MIN_LEN}")
    ap.add_argument("--hook-s", type=float, default=HOOK_S, help=f"default {HOOK_S}")
    ap.add_argument("--overlap-s", type=float, default=OVERLAP_MIN_S, help=f"default {OVERLAP_MIN_S}")
    a = ap.parse_args()
    th = {"fail_wps": a.fail_wps, "warn_wps": a.warn_wps, "cap_fail_wps": a.caption_fail_wps,
          "cap_warn_wps": a.caption_warn_wps, "min_s": a.min_s, "max_line_words": a.max_line_words,
          "safe_top": a.safe_top, "safe_bottom": a.safe_bottom, "safe_right": a.safe_right, "pad_s": a.pad_s,
          "name_dist": a.name_dist, "name_min_len": a.name_min_len, "hook_s": a.hook_s,
          "overlap_s": a.overlap_s, "poem_lines": a.poem_lines}
    if a.poem_lines and a.max_line_words == MAX_LINE_WORDS:
        th["max_line_words"] = POEM_MAX_LINE_WORDS
    try:
        if not a.items and not a.subs:
            raise ValueError("give an items JSON, or --subs <subtitles file>")
        if a.warn_wps > a.fail_wps:
            raise ValueError("--warn-wps is above --fail-wps")
        if a.caption_warn_wps > a.caption_fail_wps:
            raise ValueError("--caption-warn-wps is above --caption-fail-wps")
        items = (load_items(a.items) if a.items else []) + (load_subs(a.subs, a.fps) if a.subs else [])
        if not items:
            raise ValueError("no text items in the input")
        check_items(items)
        words = load_transcript(a.transcript) if a.transcript else None
        names = load_names(a.names) if a.names else None
        rows, notes = lint(items, words, names, th)
        verdict = "FAIL" if any(r["severity"] == "FAIL" for r in rows) else "WARN" if rows else "PASS"
        sources = {"items": str(a.items or ""), "subs": str(a.subs or ""),
                   "transcript": str(a.transcript or ""), "names": str(a.names or "")}
        write_report(a.out, rows, notes, items, verdict, sources, th)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as e:
        print(f"caption_lint: couldn't run: {e}")
        return 2
    n_fail = sum(r["severity"] == "FAIL" for r in rows)
    print(f"caption_lint: {verdict}  {n_fail} FAIL, {len(rows) - n_fail} WARN on {len(items)} text items "
          f"-> {a.out / 'caption_lint.md'}")
    return 1 if verdict == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
