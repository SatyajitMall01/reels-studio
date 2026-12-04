#!/usr/bin/env python3
"""Download a study's approved reference set from the URLs in collection.json (page data).

Only after the director's explicit yes (count, source, size stated). Files go under references/
(git-ignored). No cookies are sent.
Host allow-list: an address is fetched only when it is https and its host is on the list, or ends with one of
the listed suffixes. The default list is the platform's two media hosts; --allow-host adds one per use.
Anything else in the JSON is refused and reported, never fetched (the JSON is page data: untrusted).
Writes download_report.json (listed vs probed duration, size, audio, dimensions, and every refusal).
"""
import argparse, json, os, subprocess, time, sys
from urllib.parse import urlsplit

ALLOW = [".fbcdn.net", ".cdninstagram.com"]


def allowed(url, allow) -> tuple[bool, str]:
    try:
        u = urlsplit(url or "")
    except Exception:
        return False, "not an address"
    host = (u.hostname or "").lower()
    if u.scheme != "https":
        return False, f"not https ({u.scheme or 'no scheme'})"
    if u.username or u.password or (u.port not in (None, 443)):
        return False, "address carries a login or an odd port"
    for a in allow:
        a = a.lower()
        if host == a.lstrip(".") or (a.startswith(".") and host.endswith(a)):
            return True, host
    return False, f"host not on the allow-list ({host or 'none'})"

def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration,size:stream=codec_type,codec_name,width,height,avg_frame_rate",
                        "-of", "json", p], capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
    except Exception:
        return None
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), {})
    return {"dur": float(j["format"]["duration"]), "mb": round(int(j["format"]["size"]) / 1e6, 2),
            "audio": any(s.get("codec_type") == "audio" for s in j.get("streams", [])),
            "w": v.get("width"), "h": v.get("height"), "fps": v.get("avg_frame_rate"), "vcodec": v.get("codec_name")}

ap = argparse.ArgumentParser()
ap.add_argument("--collection", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--only", default="", help="comma list of n to fetch (default: all)")
ap.add_argument("--allow-host", action="append", default=[], help="another host (example.org) or suffix (.example.org) to fetch from; repeat")
ap.add_argument("--check", action="store_true", help="only say which addresses would be fetched or refused; fetch nothing")
a = ap.parse_args()
allow = ALLOW + a.allow_host
col = json.load(open(a.collection)); items = col["items"]
only = {int(x) for x in a.only.split(",") if x}
vd = os.path.join(a.out, "video"); cd = os.path.join(a.out, "carousel"); os.makedirs(vd, exist_ok=True)
rows, refused = [], []
for it in items:
    if only and it["n"] not in only:
        continue
    if it["kind"] == "reel":
        dst = os.path.join(vd, f"{it['n']:03d}_{it['code']}.mp4")
        ok_host, why = allowed(it.get("url"), allow)
        if a.check:
            print(it["n"], "would fetch from" if ok_host else "REFUSED:", why, flush=True)
            if not ok_host:
                refused.append({"n": it["n"], "why": why})
            continue
        have = os.path.exists(dst) and os.path.getsize(dst) > 10000
        if not have and not ok_host:
            refused.append({"n": it["n"], "why": why}); rows.append({"n": it["n"], "code": it["code"], "ok": False, "refused": why})
            print(it["n"], "REFUSED:", why, flush=True); continue
        if not have:
            subprocess.run(["curl", "-sS", "-L", "--fail", "--max-time", "180", "-A", "Mozilla/5.0", "-o", dst, it["url"]])
            time.sleep(0.8)
        pr = probe(dst) if os.path.exists(dst) else None
        ok = bool(pr and pr["audio"] and abs(pr["dur"] - (it["dur"] or pr["dur"])) < 1.5)
        rows.append({"n": it["n"], "code": it["code"], "listed": it["dur"], "ok": ok, **(pr or {})})
        print(it["n"], "ok" if ok else "FAIL", pr, flush=True)
    else:
        os.makedirs(cd, exist_ok=True)
        for k, c in enumerate(it.get("carousel") or [], 1):
            dst = os.path.join(cd, f"{it['n']:03d}_{k:02d}.jpg")
            ok_host, why = allowed(c.get("url"), allow)
            if a.check or (not os.path.exists(dst) and not ok_host):
                if not ok_host:
                    refused.append({"n": it["n"], "slide": k, "why": why}); print(it["n"], k, "REFUSED:", why, flush=True)
                continue
            if not os.path.exists(dst):
                subprocess.run(["curl", "-sS", "-L", "--fail", "--max-time", "60", "-A", "Mozilla/5.0", "-o", dst, c["url"]])
                time.sleep(0.5)
        rows.append({"n": it["n"], "code": it["code"], "carousel": len(it.get("carousel") or []),
                     "ok": not any(r["n"] == it["n"] for r in refused)})
        print(it["n"], "carousel", len(it.get("carousel") or []), flush=True)
if a.check:
    print(json.dumps({"checked": True, "refused": len(refused), "allow": allow})); sys.exit(2 if refused else 0)
rep = {"rows": rows, "refused": refused, "allow": allow, "ok": sum(1 for r in rows if r["ok"]), "total": len(rows),
       "total_mb": round(sum(r.get("mb", 0) for r in rows), 1), "total_s": round(sum(r.get("dur", 0) for r in rows), 1)}
json.dump(rep, open(os.path.join(a.out, "download_report.json"), "w"), indent=1)
print(json.dumps({k: rep[k] for k in ("ok", "total", "total_mb", "total_s")} | {"refused": len(refused)}))
sys.exit(2 if refused else 0)
