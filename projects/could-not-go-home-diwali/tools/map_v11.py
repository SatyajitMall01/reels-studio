"""Shot map with camera clips and Premiere framing, from a sequence read-back (analysis/es/read_v10d_v11.jsx output).

--mode mid : the framing at each shot's middle (smoothstep between the two Motion keys), to measure v10d as posted.
--mode base: the first key's framing, held (v11: the +5 % push removed).
Interpreted clips: rate = interpreted fps / native fps (07's Pexels 50 fps file plays at 25).

Usage (studio root): .venv/bin/python -I projects/could-not-go-home-diwali/tools/map_v11.py <readback.json> --mode mid -o <map.json>
"""
import argparse
import json
import subprocess
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[3]
REEL = "projects/could-not-go-home-diwali/"
FPS = 25.0
NATIVE = {}


def native_fps(path):
    if path not in NATIVE:
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                            "-of", "csv=p=0", str(STUDIO / path)], capture_output=True, text=True).stdout.strip()
        n, d = o.splitlines()[0].strip(",").split("/")
        NATIVE[path] = float(n) / float(d)
    return NATIVE[path]


def at(keys, static, t):
    if not keys:
        return static
    ks = sorted(keys, key=lambda k: k[0])
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u)
            return [a + (b - a) * u for a, b in zip(v0, v1)] if isinstance(v0, list) else v0 + (v1 - v0) * u
    return ks[-1][1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("readback", type=Path)
    ap.add_argument("--mode", choices=["mid", "base"], required=True)
    ap.add_argument("-o", "--out", type=Path, required=True)
    a = ap.parse_args()
    d = json.loads(a.readback.read_text())
    rows = []
    for it in d["tracks"][0]["items"]:
        m = [f for f in it["fx"] if f["name"] == "Motion"][0]
        P = {p[1]: p for p in m["props"]}
        start, end = it["start"] / FPS, it["end"] / FPS
        media = it["media"].split("reels-studio/")[-1]
        rate = FPS / native_fps(media) if abs(native_fps(media) - FPS) > 0.01 else 1.0
        src_in = it["inS"] * rate
        if a.mode == "mid":
            t = it["inS"] + (end - start) / 2            # key times are media (clip) time
            sc, po = at(P["Scale"][3], P["Scale"][2], t), at(P["Position"][3], P["Position"][2], t)
        else:
            sc = P["Scale"][3][0][1] if P["Scale"][3] else P["Scale"][2]
            po = P["Position"][3][0][1] if P["Position"][3] else P["Position"][2]
        rows.append({"name": it["name"], "start": round(start, 3), "end": round(end, 3), "clip": media,
                     "src_in": round(src_in, 4), "rate": rate, "scale": round(sc, 4), "pos": [round(v, 6) for v in po],
                     "rot": P["Rotation"][2]})
    rows.append({"name": "20_end_card", "start": 31.72, "end": 33.92})
    a.out.write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
