#!/usr/bin/env python3
"""Count the readers' by-eye rows and set each feature against the outlier ratio.

  rows_report.py --rows 'notes/rows_*.jsonl' --collection collection.json -o analysis/rows_report.md
      [--periods "early:37-49;middle:13-36;late:1-12"] [--groups 4]
For every yes/no or category feature: how many reels have it, and the median outlier ratio with and without it.
Periods are runs of post numbers (n = 1 is the newest). With no --periods the posts are cut into --groups equal
runs, oldest first, so nothing here is tied to one creator. Features that changed together over time can't be told
apart: a difference here is a lead, not a cause.
"""
import argparse, glob, json, statistics as st, collections

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--rows", required=True); ap.add_argument("--collection", required=True); ap.add_argument("-o", required=True)
ap.add_argument("--periods", default="", help='"label:lo-hi;label:lo-hi" in post numbers'); ap.add_argument("--groups", type=int, default=4)
a = ap.parse_args()
col = {o["n"]: o for o in json.load(open(a.collection))["items"]}
rows = []
for f in sorted(glob.glob(a.rows)):
    for line in open(f):
        line = line.strip()
        if line:
            try:
                rows.append(json.loads(line))
            except Exception as e:
                print("bad row in", f, line[:80])
rows = {r["n"]: r for r in rows}.values()
rows = sorted(rows, key=lambda r: r["n"])
for r in rows:
    r["outlier"] = col[r["n"]]["outlier"]; r["date"] = col[r["n"]]["date"]; r["dur"] = col[r["n"]]["dur"]
med = lambda L: round(st.median(L), 2) if L else None
out = [f"# By-eye rows, counted ({len(rows)} reels)", ""]
def cat(key, title=None):
    groups = collections.defaultdict(list)
    for r in rows:
        v = r.get(key)
        groups[str(v)].append(r["outlier"])
    out.append(f"## {title or key}"); out.append("| value | reels | median outlier | best |"); out.append("|---|---|---|---|")
    for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        out.append(f"| {k} | {len(v)} | {med(v)} | {max(v)} |")
    out.append("")
for k in ("kind", "resolve_page", "opens_on", "tiers", "captions", "keyword_pops", "cursor_marks", "ui_zoom", "before_after",
          "borrowed_footage", "ending", "cta_keyword", "next_video_tease", "needs_studio"):
    cat(k)
def num(key):
    v = [r[key] for r in rows if isinstance(r.get(key), (int, float))]
    if v:
        q = st.quantiles(v, n=4) if len(v) >= 4 else [min(v), st.median(v), max(v)]
        out.append(f"- {key}: median {med(v)} (middle half {round(q[0], 2)}–{round(q[2], 2)}, n {len(v)})")
out.append("## Numbers")
for k in ("first_change_s", "first_cut_s", "share_face_full", "share_screen_full", "share_split", "share_other", "seam_pct", "caption_height_pct", "steps", "numbers_stated"):
    num(k)
out.append("")
out.append("## Periods")
if a.periods:
    try:
        periods = [(lab.strip(), int(r.split("-")[0]), int(r.split("-")[1])) for lab, r in (x.split(":") for x in a.periods.split(";") if x.strip())]
    except Exception:
        raise SystemExit('--periods is "label:lo-hi;label:lo-hi", e.g. "early:25-49;late:1-24"')
else:
    ns = sorted((r["n"] for r in rows), reverse=True)                # oldest post first
    size = -(-len(ns) // max(1, a.groups))
    chunks = [ns[i:i + size] for i in range(0, len(ns), size)]
    periods = [(f"group {i + 1} of {len(chunks)}, oldest first (posts {min(c)}–{max(c)})", min(c), max(c)) for i, c in enumerate(chunks)]
for name, lo, hi in periods:
    g = [r for r in rows if lo <= r["n"] <= hi]
    if not g:
        continue
    f = lambda key: sum(1 for r in g if r.get(key) is True)
    out.append(f"- {name}: {len(g)} reels, median outlier {med([r['outlier'] for r in g])}; captions {f('captions')}, keyword pops {f('keyword_pops')}, cursor marks {f('cursor_marks')}, "
               f"borrowed footage {f('borrowed_footage')}, comment keyword {f('cta_keyword')}, next-lesson tease {f('next_video_tease')}; "
               f"opens on {dict(collections.Counter(r.get('opens_on') for r in g))}; median first change {med([r['first_change_s'] for r in g if isinstance(r.get('first_change_s'), (int, float))])} s; "
               f"median seam {med([r['seam_pct'] for r in g if isinstance(r.get('seam_pct'), (int, float))])} %")
open(a.o, "w").write("\n".join(out) + "\n"); print("\n".join(out))
