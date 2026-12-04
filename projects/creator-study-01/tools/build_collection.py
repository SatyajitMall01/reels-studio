#!/usr/bin/env python3
"""Build collection.json for a creator study from what was read in the director's signed-in Chrome (read-only).

Inputs (both under references/, git-ignored):
  --raw    one row per post: its code, time posted, counts, caption, length and media address
  --tiles  [[code, "views"], ...] with views as shown on the profile (34.2K, 1.2M)
Output: collection.json (newest first, n = 1 is the newest) and a printed summary.
Outlier ratio = views / median views of all reels (learn-style skill, step 1).
"""
import argparse, json, re, statistics, datetime, sys

def views(s):
    s = s.strip().replace(",", "")
    m = re.match(r"^([\d.]+)\s*([KMB]?)$", s, re.I)
    if not m:
        return None
    return int(float(m.group(1)) * {"": 1, "K": 1e3, "M": 1e6, "B": 1e9}[m.group(2).upper()])

def dur(s):
    if not s:
        return None
    m = re.match(r"^PT(?:(\d+)H)?(?:(\d+)M)?([\d.]+)S$", s)
    return round(int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + float(m.group(3)), 2) if m else None

ap = argparse.ArgumentParser()
ap.add_argument("--raw", required=True); ap.add_argument("--tiles", required=True); ap.add_argument("-o", required=True)
a = ap.parse_args()
raw = json.load(open(a.raw)); tiles = json.load(open(a.tiles))
tv = {c: views(v) for c, v in tiles["tiles"]}
rows = sorted(raw["rows"], key=lambda r: -r["taken_at"])
reel_views = [tv[r["code"]] for r in rows if r["code"] in tv and tv[r["code"]]]
med = statistics.median(reel_views)
out = []
for i, r in enumerate(rows, 1):
    v = tv.get(r["code"]); d = dur(r.get("dur")); bw = r.get("bw") or []
    vv = (r.get("vv") or [{}])[0] if r.get("vv") else {}
    out.append({
        "n": i, "code": r["code"], "kind": "reel" if r.get("mtype") == 2 else "carousel",
        "date": datetime.datetime.fromtimestamp(r["taken_at"], datetime.timezone.utc).strftime("%Y-%m-%d"),
        "dur": d, "views": v, "outlier": round(v / med, 2) if v else None,
        "likes": r.get("like"), "comments": r.get("com"), "reshares": r.get("reshare"), "reposts": r.get("repost"),
        "w": r.get("ow"), "h": r.get("oh"), "vw": vv.get("w"), "vh": vv.get("h"),
        "audio": r.get("audio_type"), "orig_title": r.get("orig_title"), "orig_owner": r.get("orig_owner"),
        "song": r.get("song"), "artist": r.get("artist"),
        "dash_top_kbps": round(max(bw) / 1000) if bw else None,
        "est_mb": round(d * (max(bw) + 64000) / 8e6, 1) if d and bw else None,
        "caption": r.get("cap"), "alt": r.get("acc"), "coauthors": r.get("co"),
        "ncarousel": r.get("ncar") or 0, "carousel": r.get("carousel"),
        "url": vv.get("url"),
    })
meta = {"fetched_at": raw.get("fetched_at"), "profile": tiles.get("profile"), "median_views": med,
        "reels": sum(1 for o in out if o["kind"] == "reel"), "posts": len(out),
        "total_s": round(sum(o["dur"] or 0 for o in out), 1),
        "est_total_mb": round(sum(o["est_mb"] or 0 for o in out), 1)}
json.dump({"meta": meta, "items": out}, open(a.o, "w"), ensure_ascii=False, indent=1)
print(json.dumps(meta, ensure_ascii=False))
print(" n date        dur  views  outl  likes   com  share  cap")
for o in out:
    cap = (o["caption"] or "").split("\n")[0][:60]
    print(f"{o['n']:2d} {o['date']} {o['dur'] or 0:5.1f} {o['views'] or 0:7d} {o['outlier'] or 0:5.2f} {o['likes'] or 0:6d} {o['comments'] or 0:5d} {o['reshares'] or 0:6d}  {cap}")
