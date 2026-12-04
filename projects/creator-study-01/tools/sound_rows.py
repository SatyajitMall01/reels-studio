#!/usr/bin/env python3
"""Measured sound rows for a set of reference reels, so a style profile's sound row isn't filled blind.

learn_style.py measures loudness and peak; the profile's "Music and sound" row is filled by eye. earshot (the
studio's local ears, reached through scripts/earshot_util.py, pinned, CLI only: nothing is uploaded) can listen:
`earshot timeline` gives sections with music / speech likelihoods, tagged events, and how often a picture cut is
answered by an accent, against chance.

  sound_rows.py --ref-dir <videos> -o <out folder> [--detail normal] [--only 9,11] [--fresh] [--ours <export> ...]
writes <out>/<stem>.<detail>.json (earshot's result), <out>/sound_rows.json and SOUND.md.

Rows per reference and pooled (median, middle half):
  bed            share of the runtime whose section reads as music at 0.25 or more (AST), and the mean music likelihood
  events / min   tagged events that aren't voice, 6 dB or more over their bed. earshot tags only its N most prominent
                 onsets (12 at --detail low, 20 at normal, 96 at high): the tagged count is a BUDGET, not a detection.
                 A reference at the cap has no rate (the count stops, the minutes don't), so it is left out of this
                 row and counted in "at the tagging cap". On speech-led reels every reference sits at the cap at every
                 detail (48 of 48 at normal; 3 of 3 tried at high, where the same reels read 33-63 "events" a minute
                 against about 13 at normal): there the row prints "can't measure". v1 of this tool reported a rate
                 anyway, and it fell with reel length (r = -0.51). That row was wrong.
  kinds          each kind's share of the tagged non-voice events. A hint only: in a speech-led mix most tagged onsets
                 are syllables, and CLAP reads many of them as pops or clicks
  cut accents    share of picture cuts with an accent within 100 ms, and the same share at chance; lift = the ratio.
                 In a busy mix some onset is near any time (sfx_sync.py found this), so only the lift counts.
  loudness       integrated LUFS and true peak OF THE FILE GIVEN. A reference saved from Instagram is Instagram's
                 re-encode: these two describe the reference and are never a mix target.
--ours measures our own export(s) the same way and prints each row beside the references' middle half.
A cached JSON is reused only when it was made at the same --detail; the tool says so each time. --fresh re-runs.
Tags are CLAP guesses on short excerpts: counts, times and levels are measurements, kinds are hints.
"""
from __future__ import annotations

import argparse, glob, json, os, statistics as st, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from earshot_util import need_earshot, run_json  # noqa: E402  (the studio's pinned earshot)

CAP = {"low": 12, "normal": 20, "high": 96}
VOICE = "VOICE"


def listen(video: str, out_dir: str, detail: str, fresh: bool) -> dict | None:
    out = Path(out_dir) / f"{Path(video).stem}.{detail}.json"
    if out.exists() and not fresh:
        try:
            d = json.loads(out.read_text())
            if d.get("detail") == detail:
                print(f"  reused cached {out.name} (detail {detail}; --fresh re-runs)", flush=True)
                return d
        except Exception:
            pass
    try:
        return run_json(["timeline", video, "--detail", detail], out, timeout=1800)
    except Exception as e:  # earshot's own error line
        print(f"  earshot failed on {Path(video).name}: {e}", file=sys.stderr)
        return None


def row(d: dict, detail: str) -> dict:
    dur = d["duration"]; secs = d.get("sections") or []
    w = [(s["end"] - s["start"], s.get("ast") or {}) for s in secs]
    tot = sum(x for x, _ in w) or 1.0
    tagged = [e for e in d.get("events") or [] if e.get("kind")]
    nonvoice = [e for e in tagged if e["kind"] != VOICE and (e.get("prominence_db") or 0) >= 6]
    kinds: dict[str, int] = {}
    for e in nonvoice:
        kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
    at_cap = len(tagged) >= CAP[detail]
    stt = ((d.get("sync") or {}).get("cuts") or {}).get("stats") or {}
    a, c = stt.get("accent_within_100ms"), stt.get("accent_chance_within_100ms")
    loud = d.get("loudness") or {}
    return {"dur": round(dur, 1), "lufs": loud.get("integrated_lufs"), "true_peak": loud.get("true_peak_dbtp"),
            "music": round(sum(x * a_.get("Music", 0) for x, a_ in w) / tot, 3),
            "speech": round(sum(x * a_.get("Speech", 0) for x, a_ in w) / tot, 3),
            "bed_share": round(sum(x for x, a_ in w if a_.get("Music", 0) >= 0.25) / tot, 2),
            "tagged": len(tagged), "at_cap": at_cap, "nonvoice_events": len(nonvoice),
            "events_per_min": None if at_cap else round(len(nonvoice) * 60 / dur, 1),
            "kinds": kinds, "cuts": stt.get("n"), "cut_accent_100ms": a, "cut_accent_chance": c,
            "cut_accent_lift": round(a / c, 2) if a is not None and c else None}


def pool(vals):
    v = sorted(x for x in vals if x is not None)
    if not v:
        return None
    q = st.quantiles(v, n=4) if len(v) >= 4 else [v[0], st.median(v), v[-1]]
    return {"median": round(st.median(v), 2), "p25": round(q[0], 2), "p75": round(q[2], 2), "n": len(v)}


def fmt(p, u=""):
    return "–" if not p else f"{p['median']}{u} ({p['p25']}–{p['p75']}{u}, n {p['n']})"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref-dir", required=True); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--detail", default="normal", choices=list(CAP)); ap.add_argument("--only", default="")
    ap.add_argument("--fresh", action="store_true"); ap.add_argument("--ours", nargs="*", default=[])
    a = ap.parse_args()
    need_earshot(); os.makedirs(a.out, exist_ok=True)
    if a.detail == "low":
        print("note: --detail low runs no music detector; the bed rows will read 0", file=sys.stderr)
    only = {x.zfill(3) for x in a.only.split(",") if x}
    rows = {}
    for v in sorted(glob.glob(os.path.join(a.ref_dir, "*.mp4"))):
        stem = Path(v).stem
        if only and stem[:3] not in only:
            continue
        print(stem, flush=True)
        d = listen(v, a.out, a.detail, a.fresh)
        if d:
            rows[stem] = row(d, a.detail); print("  " + json.dumps(rows[stem]), flush=True)
    keys = ("lufs", "true_peak", "music", "speech", "bed_share", "events_per_min", "cut_accent_100ms", "cut_accent_chance", "cut_accent_lift")
    pooled = {k: pool([r[k] for r in rows.values()]) for k in keys}
    total_k = {}
    for r in rows.values():
        for k, n in r["kinds"].items():
            total_k[k] = total_k.get(k, 0) + n
    allk = sum(total_k.values()) or 1
    pooled.update({"kind_share": {k: round(n / allk, 3) for k, n in sorted(total_k.items(), key=lambda kv: -kv[1])},
                   "references": len(rows), "detail": a.detail, "tag_cap": CAP[a.detail],
                   "at_cap": sum(1 for r in rows.values() if r["at_cap"]),
                   "with_bed": sum(1 for r in rows.values() if r["bed_share"] >= 0.5),
                   "peak_known": sum(1 for r in rows.values() if r["true_peak"] is not None),
                   "peak_above_0": sum(1 for r in rows.values() if r["true_peak"] is not None and r["true_peak"] > 0)})
    ours = {}
    for o in a.ours:
        print("ours:", Path(o).name, flush=True)
        d = listen(o, a.out, a.detail, a.fresh)
        if d:
            ours[Path(o).stem] = row(d, a.detail)
    json.dump({"pooled": pooled, "rows": rows, "ours": ours}, open(os.path.join(a.out, "sound_rows.json"), "w"), indent=1)
    md = [f"# Sound rows (earshot timeline, --detail {a.detail}, local)", "",
          f"{len(rows)} reference(s). A music bed under at least half the runtime in {pooled['with_bed']}. "
          f"At the tagging cap ({CAP[a.detail]} tagged events) in {pooled['at_cap']}: those are left out of the events-a-minute row. "
          f"True peak above 0 dBTP in {pooled['peak_above_0']} of the {pooled['peak_known']} with a peak reading.", "",
          "| Measure | Median (middle half) |", "|---|---|",
          f"| Music likelihood (0–1) | {fmt(pooled['music'])} |", f"| Speech likelihood (0–1) | {fmt(pooled['speech'])} |",
          f"| Share of runtime with a bed | {fmt(pooled['bed_share'])} |",
          f"| Tagged sound events a minute (not voice, 6 dB or more over the bed; references under the cap only) | "
          + ("can't measure: every reference is at earshot's tagging cap, so the count is a budget" if rows and pooled["at_cap"] == len(rows) else fmt(pooled["events_per_min"])) + " |",
          f"| Cuts answered by an accent within 100 ms | {fmt(pooled['cut_accent_100ms'])} |",
          f"| The same at chance | {fmt(pooled['cut_accent_chance'])} |", f"| Lift over chance | {fmt(pooled['cut_accent_lift'], '×')} |",
          f"| Loudness of the file (a re-encode if it came from Instagram: never a mix target) | {fmt(pooled['lufs'], ' LUFS')} |",
          f"| True peak of the file (same caveat) | {fmt(pooled['true_peak'], ' dBTP')} |", "",
          "Kinds, as a share of the tagged events that aren't voice: " + ", ".join(f"{k} {round(100 * v)} %" for k, v in pooled["kind_share"].items()) + ".",
          "Kinds are CLAP guesses on short excerpts; counts, times and levels are measurements."]
    if ours:
        md += ["", "## Ours, beside the references' middle half", "| Measure | References | " + " | ".join(ours) + " |", "|---|---|" + "---|" * len(ours)]
        for k, u in (("music", ""), ("bed_share", ""), ("events_per_min", ""), ("cut_accent_100ms", ""), ("cut_accent_lift", "×"), ("lufs", " LUFS"), ("true_peak", " dBTP")):
            p = pooled[k]; cells = []
            for r in ours.values():
                v = r[k]
                if v is None:
                    cells.append("at the cap" if k == "events_per_min" and r["at_cap"] else "–")
                else:
                    where = "" if not p else (" (inside)" if p["p25"] <= v <= p["p75"] else " (below)" if v < p["p25"] else " (above)")
                    cells.append(f"{v}{u}{where}")
            md.append(f"| {k} | {fmt(p, u)} | " + " | ".join(cells) + " |")
    open(os.path.join(a.out, "SOUND.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
