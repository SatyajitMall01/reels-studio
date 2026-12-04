#!/usr/bin/env python3
"""Test the pregate's caption_lint row (pregate.py step 3d, v0.24.1) on made text items. No export is needed:
text_row() only runs caption_lint.py and turns its findings into the row.

Usage (from the studio root):  ./.venv/bin/python scripts/tests/test_pregate_text.py [--out <folder>]
Exit 0 when every case reads as intended, 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
import pregate  # noqa: E402

CLEAN = [{"id": "c01", "kind": "caption", "text": "We came home", "start": 0.5, "end": 2.0},
         {"id": "k01", "kind": "card", "text": "Three nights later", "start": 3.5, "end": 6.0, "box": [200, 800, 600, 200]}]
FAST = CLEAN + [{"id": "k02", "kind": "card", "text": "This card has far too many words to be read in one second flat",
                 "start": 7.0, "end": 8.0}]
LONG_LINE = CLEAN + [{"id": "c02", "kind": "caption", "text": "six words sit on this line", "start": 7.0, "end": 10.0}]
IN_BAND = CLEAN + [{"id": "k03", "kind": "card", "text": "Too low", "start": 7.0, "end": 10.0, "box": [200, 1700, 600, 150]}]
NAME = CLEAN + [{"id": "c03", "kind": "caption", "text": "from Kolkatta", "start": 7.0, "end": 9.0}]
PIPE = CLEAN + [{"id": "c04", "kind": "caption", "text": "one | two three four five six", "start": 7.0, "end": 10.0}]
SUBS = [{"card": 1, "text": "We came home", "f0": 12, "f1": 60}, {"card": 2, "text": "Three nights later", "f0": 90, "f1": 150}]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, help="keep the made files and reports here (default: a temp folder)")
    a = ap.parse_args()
    tmp = None if a.out else tempfile.TemporaryDirectory()
    root = a.out or Path(tmp.name)
    root.mkdir(parents=True, exist_ok=True)

    def made(name: str, data) -> Path:
        p = root / f"{name}.json"
        p.write_text(json.dumps(data, ensure_ascii=False))
        return p

    names = root / "names.txt"
    names.write_text("Kolkata\n")
    cases = [
        # name, want, must be in the detail, kwargs for text_row
        ("clean", "PASS", "2 text item(s) read", dict(items=made("clean", CLEAN))),
        ("fast card", "FAIL", "k02", dict(items=made("fast", FAST))),
        ("fast card, allowed", "WARN", "1 FAIL allowed by --allow-text", dict(items=made("fast2", FAST), allow=["k02"])),
        ("long caption line", "WARN", "line-words", dict(items=made("long", LONG_LINE))),
        ("card in the bottom band", "FAIL", "safe-zone", dict(items=made("band", IN_BAND))),
        ("misspelled name", "FAIL", "name", dict(items=made("name", NAME), names=names)),
        ("stale allowance", "WARN", "which has no FAIL", dict(items=made("clean2", CLEAN), allow=["k09"])),
        ("allowance on another item", "FAIL", "k02", dict(items=made("fast3", FAST), allow=["k01"])),
        ("subtitles in frames", "PASS", "2 text item(s) read", dict(subs=made("subs", SUBS))),
        ("items file missing", "FAIL", "didn't run", dict(items=root / "nothing_here.json")),
        ("a pipe in the text", "WARN", "line-words", dict(items=made("pipe", PIPE))),
    ]
    bad = 0
    for i, (name, want, needle, kw) in enumerate(cases):
        full = dict(items=None, subs=None, transcript=None, names=None, poem_lines=False, allow=[], fps=25.0)
        full.update(kw)
        result, detail = pregate.text_row(out=root / f"case_{i:02d}", **full)
        ok = result == want and needle in detail and "|" not in detail
        bad += not ok
        print(f"{'ok  ' if ok else 'BAD '} {name:28s} {result:4s} (want {want})  {detail[:150]}")

    # the flags that only make sense with a text list are refused before anything runs
    p = subprocess.run([sys.executable, str(SCRIPTS / "pregate.py"), str(root / "no.mp4"), "--map", str(root / "no.json"),
                        "-o", str(root / "refused"), "--names", str(names)], capture_output=True, text=True)
    ok = p.returncode != 0 and "go with --text or --subs" in (p.stdout + p.stderr) and not (root / "refused").exists()
    bad += not ok
    print(f"{'ok  ' if ok else 'BAD '} {'--names without a text list':28s} refused before any output" if ok
          else f"BAD  --names without a text list: rc {p.returncode}, {(p.stdout + p.stderr)[-200:]}")
    print("ALL PASS" if not bad else f"{bad} case(s) wrong")
    if tmp:
        tmp.cleanup()
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
