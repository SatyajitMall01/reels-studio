#!/usr/bin/env python3
"""Pack each reference's facts, caption and timed transcript into one small text file for a reader.

  packed/<NNN>.txt = facts line, caption, then the transcript as phrases with start times
A phrase breaks at a gap of 0.4 s or more between words, at sentence punctuation, or after 14 words.
Whisper's word times run with few gaps (studio backlog), so the times are for finding the frame, not for pause stats.
"""
import argparse, glob, json, os, re

ap = argparse.ArgumentParser()
ap.add_argument("--collection", required=True); ap.add_argument("--transcripts", required=True); ap.add_argument("-o", required=True)
a = ap.parse_args()
os.makedirs(a.o, exist_ok=True)
col = json.load(open(a.collection)); n_done = 0
for it in col["items"]:
    stem = f"{it['n']:03d}_{it['code']}"; tp = os.path.join(a.transcripts, stem + ".json")
    lines = [f"# {it['n']:03d} | {it['code']} | {it['kind']} | {it['date']} | {it['dur']} s | views {it['views']} | outlier {it['outlier']} | "
             f"likes {it['likes']} | comments {it['comments']} | reshares {it['reshares']} | audio {it['audio']} ({it['orig_title']})",
             "", "## Caption (post text)", (it["caption"] or "").strip(), "", "## Transcript (local Whisper, language tag hi; times in seconds)"]
    if os.path.exists(tp):
        words = [w for w in json.load(open(tp))["words"] if w.get("type") == "word"]
        cur, start, last_end = [], None, None
        def flush():
            global cur, start
            if cur:
                lines.append(f"[{start:6.2f}] " + " ".join(cur))
            cur, start = [], None
        for w in words:
            gap = (w["start"] - last_end) if last_end is not None else 0
            if cur and (gap >= 0.4 or len(cur) >= 14):
                flush()
            if start is None:
                start = w["start"]
            cur.append(w["text"].strip()); last_end = w["end"]
            if re.search(r"[.?!।]$", w["text"].strip()) and len(cur) >= 4:
                flush()
        flush()
        lines.append(""); lines.append(f"words {len(words)} | last word ends {words[-1]['end']:.2f} s" if words else "no words")
    else:
        lines.append("(no transcript)")
    open(os.path.join(a.o, f"{it['n']:03d}.txt"), "w").write("\n".join(lines) + "\n"); n_done += 1
print("packed", n_done)
