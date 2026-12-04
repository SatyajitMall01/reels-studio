#!/usr/bin/env python3
"""Learn a style from reference reels, as numbers: the measured half of a studio style profile (v0.13).

Idea from the director's "AI" saved collection (reel 12, "teach Claude your editing style"): a model forgets your taste
in every new chat, so measure it once from references and save it where every brief starts. The studio already
measures pictures (teardown.py, quality_probe.py); this adds what a voiced reel is made of — speech pace, the hook,
pauses at cuts, whether the voice runs over cuts — and pools many references into medians and ranges.

Per reference (reusing teardown.measure, so numbers match the teardown loop):
  pacing    cuts per minute, median / shortest / longest shot, first cut
  frame     coded size, picture shape after removing bars (cropdetect): vertical / 4:5 / square / 16:9 / 4:3 with bars
  motion, picture, sound   as teardown.py
  speech    (from a local Whisper word list) words per minute, share of the reel with speech, first word,
            words in the first 3 s, the first ~12 words (the spoken hook), pauses ≥ 0.25 s, the gap around each cut,
            cuts that land inside a word ("the voice never stops"), cuts within 0.10 s of a word edge
Pooled over all references: median and p25–p75 per measure -> style.json, and STYLE.md with the numbers plus empty
"by eye" rows (layout, type, captions, colour, graphics, voice, music) that Claude fills from the sheets — pixels can't
read type or judge a voice. The /learn-style skill (.claude/skills/learn-style/SKILL.md) runs this and fills those rows.

Transcripts: pass --transcripts <dir> holding <stem>.json from scripts/transcribe_local.py (same shape as Scribe).
Missing ones are made with transcribe_local.py (local faster-whisper; --model, default large-v3-turbo for Hinglish).

Usage (from the studio root):
  ./.venv/bin/python scripts/learn_style.py --name explainer-hinglish --ref refs/a.mp4 --ref refs/b.mp4 \
      [--transcripts refs/transcripts] [-o studio/styles/explainer-hinglish]
  ./.venv/bin/python scripts/learn_style.py --name montage --ref-dir projects/<reel>/references
Writes <out>/style.json, <out>/STYLE.md and <out>/refs/<stem>/{report.json,sheet.png}. studio/styles/ is git-ignored:
profiles quote references' hooks and describe the director's taste.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import teardown  # noqa: E402  (same measures as the teardown loop)

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".webm"}
MIN_CUT_S = 0.10   # a "cut" before this is the file's first frame, not an edit
HOOK_S = 7.0       # the hook rows count cuts in the first 7 s
GW, GH = 64, 320   # small grey frames for the picture shape: one row is 0.3 % of the height
DARK = 0.045       # bar black. A near-black vignette reads about 0.02, a dark UI panel about 0.06
BAR_ROW = 0.8      # a row is bar when this share of it is bar black: a black shirt or dark hair never fills a row
SEAM_IN = 10       # a seam sits this far (% of height) inside the picture: a card's edge under a headline is no seam
PACE_NOTE = "can't measure whole-frame (split/card layout)"
CARD_NOTE = "not a grade target (card on black)"
CARD_PACE = "the card's own cuts (picture in bars)"
PACE_KEYS = ("cuts", "cuts_per_min", "avg_shot_s", "median_shot_s", "shortest_s", "longest_s")


def size_and_shape(video: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation",
                          "-of", "json", str(video)], capture_output=True, text=True).stdout
    s = (json.loads(out or "{}").get("streams") or [{}])[0]
    w, h = int(s.get("width", 0)), int(s.get("height", 0))
    if any(abs(int(d.get("rotation", 0))) == 90 for d in s.get("side_data_list", []) or []):
        w, h = h, w
    err = subprocess.run(["ffmpeg", "-hide_banner", "-t", "20", "-i", str(video), "-vf", "fps=2,cropdetect=limit=24:round=2:reset=0",
                          "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    crops = re.findall(r"crop=(\d+):(\d+):\d+:\d+", err)
    cw, ch = (int(crops[-1][0]), int(crops[-1][1])) if crops else (w, h)
    if cw < 0.5 * w or ch < 0.3 * h:  # a dark frame fools cropdetect; keep the coded frame
        cw, ch = w, h
    r = cw / ch if ch else 0
    shape = ("vertical 9:16" if r < 0.62 else "4:5" if r < 0.86 else "square" if r < 1.15 else
             "4:3" if r < 1.5 else "16:9" if r < 1.95 else "wider than 16:9")
    bars = (cw, ch) != (w, h) and (w - cw > 8 or h - ch > 8)
    return {"coded": f"{w}x{h}", "picture": f"{cw}x{ch}", "shape": shape + (" with bars" if bars else ""), "aspect": round(r, 3)}


def grey(video: Path, fps: float, w: int, h: int, t: float | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", *(["-t", str(t)] if t else []), "-i", str(video), "-vf", f"fps={fps},scale={w}:{h}:flags=area",
           "-pix_fmt", "gray", "-f", "rawvideo", "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.uint8)
    return a[: a.size // (w * h) * w * h].reshape(-1, h, w).astype(np.float32) / 255


def runs(mask: np.ndarray, min_len: int) -> list[tuple[int, int]]:
    """Runs of True in a 1-D mask at least min_len long, as (start, end) with the end exclusive."""
    e = np.flatnonzero(np.diff(np.concatenate([[0], mask.astype(np.int8), [0]])))
    return [(int(a), int(b)) for a, b in zip(e[::2], e[1::2]) if b - a >= min_len]


def shot_shape(seg: np.ndarray, ctx: np.ndarray) -> dict:
    """One shot's picture shape. seg: its grey frames. ctx: about 2 s of frames around it, because a seam has to persist."""
    h = seg.shape[1]
    dark = (seg < DARK).mean((0, 2))                         # share of bar-black pixels in each row
    box = runs(dark < BAR_ROW, round(0.06 * h))              # picture rows; a line of type in a bar is too short to count
    if not box:
        return {"cls": "other", "top": None, "bottom": None, "seam": None}
    top, bottom = box[0][0] / h * 100, box[-1][1] / h * 100
    big = [r for r in box if r[1] - r[0] >= 0.15 * h]
    stacked = any(b[0] - a[1] >= 0.03 * h for a, b in zip(big, big[1:]))   # two pictures on black, one above the other
    seam = None
    if len(ctx) >= 3 and not stacked:
        edge = (np.abs(ctx[:, 2:] - ctx[:, :-2]) > 0.05).mean(0) >= 0.6      # a horizontal edge present in most frames
        full, side = edge.mean(1), np.minimum(edge[:, :16].mean(1), edge[:, -16:].mean(1))
        y = (np.arange(h - 2) + 1.5) / h * 100
        ok = (full >= 0.75) & (side >= 0.7) & (y >= 30) & (y <= 72) & (y >= top + SEAM_IN) & (y <= bottom - SEAM_IN)
        if ok.any():
            seam = float(y[int(np.argmax(np.where(ok, full, 0)))])
    if seam is None and not stacked:                         # a black panel above or below the picture is a seam too
        if 30 <= top <= 72 and bottom >= 96:
            seam = top
        elif top <= 4 and 30 <= bottom <= 72:
            seam = bottom
    if stacked:
        cls = "other"
    elif seam is not None:
        cls = "split"
    elif top <= 4 and bottom >= 96:
        cls = "full"
    elif top >= 5 and bottom <= 95 and bottom - top <= 80:
        cls = "card"
        solid = runs(dark < 0.5, round(0.15 * h))            # the card itself, without a headline or chips touching it
        if solid:
            a, b = max(solid, key=lambda r: r[1] - r[0])
            top, bottom = a / h * 100, b / h * 100
    else:
        cls = "other"
    return {"cls": cls, "top": top, "bottom": bottom, "seam": seam}


def wmedian(vals: list[float], weights: list[float]) -> float:
    order = np.argsort(vals)
    cw = np.cumsum(np.asarray(weights)[order])
    return round(float(np.asarray(vals)[order][int(np.searchsorted(cw, cw[-1] / 2))]), 1)


def layout(video: Path, cuts: list[float], dur: float) -> tuple[dict, np.ndarray]:
    """Picture shape per shot (per ~2 s window inside a long shot): full, card (a shorter picture on black),
    split (a seam across the frame at 30-72 % of the height) or other. Shares are of the runtime.
    Also returns the 4 fps grey frames it read."""
    g = grey(video, 4, GW, GH)
    edges = sorted({0.0, dur, *[c for c in cuts if 0 < c < dur]})
    bounds = []
    for a, b in zip(edges, edges[1:]):
        k = max(round((b - a) / 2.0), 1) if b - a > 3.0 else 1
        bounds += [a + (b - a) * i / k for i in range(k)]
    segs = []
    for a, b in zip(bounds, bounds[1:] + [dur]):
        i0 = int(round(a * 4)); i1 = max(int(round(b * 4)), i0 + 1)
        if i0 >= len(g) or b - a <= 0:
            continue
        c = (i0 + i1) // 2
        s = shot_shape(g[i0:i1], g[max(0, min(i0, c - 4)): max(i1, c + 4)])
        segs.append({**s, "start": a, "end": b})
    total = sum(s["end"] - s["start"] for s in segs) or 1.0
    share = {c: round(sum(s["end"] - s["start"] for s in segs if s["cls"] == c) / total, 2) for c in ("full", "card", "split", "other")}

    def med(cls: str, key: str) -> float | None:
        ss = [s for s in segs if s["cls"] == cls and s[key] is not None]
        return wmedian([s[key] for s in ss], [s["end"] - s["start"] for s in ss]) if ss else None
    timeline: list[list] = []
    for s in segs:
        if timeline and timeline[-1][2] == s["cls"]:
            timeline[-1][1] = round(s["end"], 2)
        else:
            timeline.append([round(s["start"], 2), round(s["end"], 2), s["cls"]])
    return {"share": share,
            "card_box_pct": {"top": med("card", "top"), "bottom": med("card", "bottom")} if share["card"] else None,
            "seam_pct": med("split", "seam"),
            "split_box_pct": {"top": med("split", "top"), "bottom": med("split", "bottom")} if share["split"] else None,
            "timeline": timeline}, g


def region_cuts(video: Path, regions: list[tuple[str, float, float]], threshold: float) -> list[list[float]]:
    """teardown's scene detection on each region alone (the crop comes before the scene filter), in one decode.
    Each region also passes its first frame: ffmpeg fails on an output that gets no frame, and a region without cuts is a result."""
    chains = [f"crop=iw:ih*{(b - a) / 100:.4f}:0:ih*{a / 100:.4f},select='eq(n,0)+gt(scene,{threshold})',showinfo" for _, a, b in regions]
    k = len(chains)
    if k == 1:
        graph, idx = f"[0:v]{chains[0]}[o0]", [2]
    else:
        graph = f"[0:v]split={k}" + "".join(f"[s{i}]" for i in range(k)) + ";" + ";".join(f"[s{i}]{c}[o{i}]" for i, c in enumerate(chains))
        idx = [3 + 3 * i for i in range(k)]  # filters are numbered in graph order: split, then crop / select / showinfo per region
    cmd = ["ffmpeg", "-hide_banner", "-i", str(video), "-filter_complex", graph]
    for i in range(k):
        cmd += ["-map", f"[o{i}]", "-an", "-f", "null", "-"]
    run = subprocess.run(cmd, capture_output=True, text=True)
    if run.returncode:
        return []                                            # no region numbers is better than a false 0
    return [[c for c in [float(x) for x in re.findall(rf"Parsed_showinfo_{i} @[^\n]*?pts_time:([\d.]+)", run.stderr)][1:] if c >= MIN_CUT_S]
            for i in idx]                                    # [1:] drops the first frame passed above


def pace_numbers(times: list[float], dur: float) -> dict:
    """teardown.measure's pacing numbers, from a list of cut times."""
    bounds = [0.0, *times, dur]
    spans = [b - a for a, b in zip(bounds, bounds[1:])]
    shots = [x for x in spans if x >= 0.12]
    return {"cuts": len(shots) - 1 if shots else 0, "flashes": sum(1 for x in spans if x < 0.12),
            "cuts_per_min": round((len(shots) - 1) / dur * 60, 1) if dur and shots else 0,
            "avg_shot_s": round(float(np.mean(shots)), 2) if shots else None,
            "median_shot_s": round(float(np.median(shots)), 2) if shots else None,
            "shortest_s": round(min(shots), 2) if shots else None, "longest_s": round(max(shots), 2) if shots else None,
            "first_cut_s": round(times[0], 2) if times else None, "cut_times": [round(c, 2) for c in times]}


def one_per_edit(cuts: list[float]) -> list[float]:
    """teardown's flash rule: detections closer than 0.12 s are one edit."""
    out: list[float] = []
    for c in cuts:
        if not out or c - out[-1] >= 0.12:
            out.append(c)
    return out


def bursts(cuts: list[float], n: int = 4, within: float = 2.0) -> list[tuple[int, int]]:
    """Index ranges (first, last) of cuts that sit n or more inside `within` seconds."""
    hit = [False] * len(cuts)
    for i in range(len(cuts)):
        j = i
        while j + 1 < len(cuts) and cuts[j + 1] - cuts[i] <= within:
            j += 1
        if j - i + 1 >= n:
            hit[i: j + 1] = [True] * (j - i + 1)
    return [(a, b - 1) for a, b in runs(np.array(hit, bool), 1)] if cuts else []


def first_visual_change(video: Path, cuts: list[float]) -> float | None:
    """EXPERIMENTAL. The first cut, or the first moment three or more small blocks step to a new value and hold
    (a caption or card landing), whichever is earlier. Against 48 by-eye readings it was within 0.5 s on 30 (62 %),
    the best of 720 settings tried on those same reels: it misses animation that runs from frame 0 and fires on a
    speaker's movement. Not a profile number; the STYLE.md row stays by eye."""
    g = grey(video, 10, 108, 192, t=12.5)
    b = g.reshape(len(g), 24, 8, 18, 6).mean((2, 4)) if len(g) else g
    step = None
    for t in range(3, len(b) - 3):
        before, after = b[t - 3: t], b[t: t + 3]
        if int(((np.abs(after.mean(0) - before.mean(0)) > 0.06) & (before.std(0) < 0.01) & (after.std(0) < 0.01)).sum()) >= 3:
            step = t / 10
            break
    found = [x for x in (step, cuts[0] if cuts else None) if x is not None]
    return round(min(found), 2) if found else None


def refine(rep: dict, video: Path, threshold: float) -> None:
    """Adds what the whole-frame numbers hide: peaks over -1 dBTP, the picture's shape, pace per panel, cut bursts, the hook."""
    dur, pc, snd = rep["duration_s"], rep["pacing"], rep["sound"]
    tp = snd.get("true_peak")
    snd["peak_above_minus1"] = tp is not None and tp > -1.0
    snd["clips_above_0"] = tp is not None and tp > 0.0

    cuts = one_per_edit(pc["cut_times"])
    lay, g = layout(video, cuts, dur)
    rep["layout"] = lay
    if lay["share"]["card"] > 0.5:
        rep["picture"]["note"] = CARD_NOTE
    regions: list[tuple[str, float, float]] = []
    if lay["share"]["split"] >= 0.2 and lay["seam_pct"] is not None:
        box = lay["split_box_pct"]
        regions += [("above the seam", box["top"], lay["seam_pct"] - 1.5), ("below the seam", lay["seam_pct"] + 1.5, box["bottom"])]
    if lay["share"]["card"] >= 0.2:
        regions.append(("card", lay["card_box_pct"]["top"] + 0.5, lay["card_box_pct"]["bottom"] - 0.5))
    regions = [r for r in regions if r[2] - r[1] >= 8]                 # a black panel beside the picture is not a region
    found = region_cuts(video, regions, threshold) if regions else []
    if found:
        pc["regions"] = []
        for (name, a, b), rc in zip(regions, found):
            n = len(one_per_edit(rc))
            rows = g[:, round(a / 100 * GH): round(b / 100 * GH)]      # scene detection can't see graphics that animate in:
            moving = float((np.abs(np.diff(rows, axis=0)).mean((1, 2)) > 0.03).mean()) if len(rows) > 1 else 0.0  # so say how often it moves
            pc["regions"].append({"name": name, "rows_pct": [round(a, 1), round(b, 1)], "cuts": n,
                                  "changes_per_min": round(n / dur * 60, 1) if dur else 0, "moving_share": round(moving, 2),
                                  "cut_times": [round(c, 2) for c in rc]})

    card = next((r for r in pc.get("regions", []) if r["name"] == "card"), None)
    if card and lay["share"]["card"] > 0.5:                              # a picture in bars: the bars dilute the whole-frame scene
        pc["whole_frame_raw"] = {k: pc[k] for k in (*PACE_KEYS, "flashes", "first_cut_s", "cut_times")}   # score, so the pace is
        pc.update(pace_numbers(card["cut_times"], dur), pace_from=CARD_PACE)                              # the card's own count
        cuts = one_per_edit(pc["cut_times"])

    bs = bursts(cuts)
    in_burst = {i for a, b in bs for i in range(a + 1, b + 1)}          # a burst keeps its first cut
    calm = [c for i, c in enumerate(cuts) if i not in in_burst]
    pc["bursts"] = [{"start_s": cuts[a], "end_s": cuts[b], "cuts": b - a + 1} for a, b in bs]
    pc["cuts_in_bursts"] = sum(b - a + 1 for a, b in bs)
    pc["cuts_per_min_no_bursts"] = round(len(calm) / dur * 60, 1) if dur else 0
    early = [c for c in cuts if c < HOOK_S]
    spans = [b - max(a, HOOK_S) for a, b in zip([0.0, *cuts], [*cuts, dur]) if b > HOOK_S]
    rep["hook"] = {"cuts_first_7s": len(early), "share_of_cuts": round(len(early) / len(cuts), 2) if cuts else None,
                   "longest_hold_after_hook_s": round(max(spans), 2) if spans else None,
                   "first_visual_change_s_experimental": first_visual_change(video, pc["cut_times"])}

    if pc["cuts"] == 0 and dur > 30 and not pc.get("pace_from") and any(r["cuts"] or r["moving_share"] >= 0.2 for r in pc.get("regions", [])):
        pc.setdefault("whole_frame_raw", {k: pc[k] for k in PACE_KEYS})  # a still seam hides a panel's edits: never report 0
        pc.update({k: None for k in PACE_KEYS}, note=PACE_NOTE, cuts_per_min_no_bursts=None)
        rep["hook"].update(cuts_first_7s=None, longest_hold_after_hook_s=None)


def transcript_for(video: Path, tdir: Path, model: str) -> dict | None:
    js = tdir / f"{video.stem}.json"
    if not js.exists():
        tdir.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, str(ROOT / "scripts" / "transcribe_local.py"), str(video), "--edit-dir", str(tdir.parent),
                        "--model", model, "--vad"], check=False)
        if (tdir.parent / "transcripts" / js.name).exists() and tdir.name != "transcripts":
            js = tdir.parent / "transcripts" / js.name
    return json.loads(js.read_text()) if js.exists() else None


def speech(tr: dict | None, dur: float, cuts: list[float]) -> dict:
    words = [w for w in (tr or {}).get("words", []) if w.get("type") == "word" and w.get("end", 0) > w.get("start", 0)]
    if len(words) < 5:
        return {"has_speech": False}
    st = np.array([w["start"] for w in words]); en = np.array([w["end"] for w in words])
    spans, a, b = [], st[0], en[0]  # union of word spans, bridging gaps < 0.3 s
    for s, e in zip(st[1:], en[1:]):
        if s - b < 0.3:
            b = max(b, e)
        else:
            spans.append((a, b)); a, b = s, e
    spans.append((a, b))
    talk = sum(e - s for s, e in spans)
    gaps = st[1:] - en[:-1]
    around, inside, near = [], 0, 0
    for c in cuts:
        if np.any((st < c - 0.04) & (en > c + 0.04)):
            inside += 1
        before, after = en[en <= c + 0.04], st[st >= c - 0.04]
        if len(before) and len(after):
            around.append(float(max(after.min() - before.max(), 0)))
        edge = np.min(np.abs(np.concatenate([st, en]) - c))
        near += int(edge <= 0.10)
    span = en[-1] - st[0]
    return {
        "has_speech": True, "language": (tr or {}).get("language_code"),
        "words": len(words), "wpm": round(len(words) / span * 60, 1) if span > 0 else None,
        "speech_share": round(talk / dur, 2) if dur else None,
        "first_word_s": round(float(st[0]), 2),
        "words_first_3s": int(np.sum(st < 3.0)),
        "hook_text": " ".join(w["text"] for w in words[:12]),
        "pauses_ge_0_25s": int(np.sum(gaps >= 0.25)),
        "median_pause_s": round(float(np.median(gaps[gaps >= 0.25])), 2) if np.any(gaps >= 0.25) else 0.0,
        "gap_at_cuts_median_s": round(float(np.median(around)), 2) if around else None,
        "cuts_inside_a_word": round(inside / len(cuts), 2) if cuts else None,
        "cuts_near_word_edge": round(near / len(cuts), 2) if cuts else None,
    }


def pool_value(rep: dict, label: str, path: tuple):
    """A reference's value for a pooled row, or None when it must not set that target."""
    if label == "True peak" and rep["sound"].get("peak_above_minus1"):
        return None                                       # louder than a delivery may be: not a target
    if label in ("Luma", "Contrast", "Saturation") and rep["picture"].get("note"):
        return None                                       # mostly black bars around a card
    return teardown.get(rep, path)


def ref_row(rep: dict) -> str:
    """One STYLE.md line per reference: what its pooled numbers stand on."""
    pc, lay, snd = rep["pacing"], rep["layout"], rep["sound"]
    shape = ", ".join(f"{c} {round(v * 100)} %" for c, v in sorted(lay["share"].items(), key=lambda kv: -kv[1]) if v)
    if lay["card_box_pct"]:
        shape += f"; card box {lay['card_box_pct']['top']}–{lay['card_box_pct']['bottom']} %"
    if lay["seam_pct"] is not None:
        shape += f"; seam at {lay['seam_pct']} %"
    pace = pc.get("note") or f"{pc['cuts_per_min']}" + (" (card)" if pc.get("pace_from") else "") + (f" ({pc['cuts_per_min_no_bursts']} with {len(pc['bursts'])} burst(s) counted once)"
                                                         if pc["bursts"] else "")
    if pc.get("regions"):
        pace += "; " + ", ".join(f"{r['name']} {r['changes_per_min']}" + ("" if r["cuts"] else f" (moving {round(r['moving_share'] * 100)} % of the time)")
                                 for r in pc["regions"])
    first = "–" if pc["first_cut_s"] is None else f"{pc['first_cut_s']} s"
    grade = rep["picture"].get("note") or f"{rep['picture']['luma']} / {rep['picture']['saturation']}"
    tp = snd.get("true_peak")
    peak = "–" if tp is None else f"{tp} dBTP" + (", clips" if snd["clips_above_0"] else ", above −1" if snd["peak_above_minus1"] else "")
    return f"| {Path(rep['video']).stem} | {shape} | {pace} | {first} | {grade} | {peak} |"


def pool(values: list) -> dict | None:
    v = [x for x in values if isinstance(x, (int, float)) and not isinstance(x, bool)]
    if not v:
        return None
    return {"median": round(float(np.median(v)), 2), "p25": round(float(np.percentile(v, 25)), 2),
            "p75": round(float(np.percentile(v, 75)), 2), "n": len(v)}


MEASURES = [  # (label, key path, unit)
    ("Duration", ("duration_s",), "s"), ("Cuts per minute", ("pacing", "cuts_per_min"), ""),
    ("Median shot", ("pacing", "median_shot_s"), "s"), ("Shortest shot", ("pacing", "shortest_s"), "s"),
    ("Longest shot", ("pacing", "longest_s"), "s"), ("First cut", ("pacing", "first_cut_s"), "s"),
    ("Cuts per minute, each burst counted once", ("pacing", "cuts_per_min_no_bursts"), ""),
    ("Cuts in the first 7 s", ("hook", "cuts_first_7s"), ""), ("Share of all cuts in the first 7 s", ("hook", "share_of_cuts"), "share"),
    ("Longest hold after the hook", ("hook", "longest_hold_after_hook_s"), "s"),
    ("Motion (mean change)", ("motion", "mean_change"), ""), ("Luma", ("picture", "luma"), ""),
    ("Contrast", ("picture", "contrast"), ""), ("Saturation", ("picture", "saturation"), ""),
    ("Loudness", ("sound", "lufs"), "LUFS"), ("True peak", ("sound", "true_peak"), "dBTP"),
    ("Words per minute", ("speech", "wpm"), ""), ("Share of reel with speech", ("speech", "speech_share"), ""),
    ("First spoken word", ("speech", "first_word_s"), "s"), ("Words in the first 3 s", ("speech", "words_first_3s"), ""),
    ("Pauses ≥ 0.25 s", ("speech", "pauses_ge_0_25s"), ""), ("Median pause", ("speech", "median_pause_s"), "s"),
    ("Speech gap at a cut (median)", ("speech", "gap_at_cuts_median_s"), "s"),
    ("Cuts inside a word (voice runs over the cut)", ("speech", "cuts_inside_a_word"), "share"),
    ("Cuts within 0.10 s of a word edge", ("speech", "cuts_near_word_edge"), "share"),
]

BY_EYE = """## By eye (Claude fills these from the sheets in refs/*/sheet.png; pixels can't read them)
| Row | What the references do | Rule for our reels |
|---|---|---|
| Layout (where the face, the screen, the B-roll sit) | | |
| Hook (first 3 s: what is said, what is shown, what moves) | | |
| First visual change (s: the first cut, card, caption or zoom that is not the speaker moving) | by eye | |
| Captions (words per card, case, size, height on screen, style) | | |
| Type (hero words, fonts, weight, how often) | | |
| Colour (palette, single accent?, grade) | | |
| Graphics devices (cards, screen recordings, diagrams, arrows) | | |
| Transitions and designed moves | | |
| Voice (who speaks, energy, pace, language mix) | | |
| Music and sound (bed, level under speech, SFX) | | |
| Ending (CTA, loop, last frame) | | |
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--name", required=True, help="profile name, e.g. explainer-hinglish")
    ap.add_argument("--ref", type=Path, action="append", default=[], help="a reference video (repeat)")
    ap.add_argument("--ref-dir", type=Path, help="a folder of reference videos")
    ap.add_argument("--transcripts", type=Path, help="folder of <stem>.json Whisper transcripts (default <out>/transcripts)")
    ap.add_argument("--model", default="large-v3-turbo", help="faster-whisper model for missing transcripts")
    ap.add_argument("--threshold", type=float, default=0.15, help="scene-change threshold, as teardown.py")
    ap.add_argument("-o", "--out", type=Path, help="output folder (default studio/styles/<name>)")
    a = ap.parse_args()

    refs = list(a.ref) + (sorted(p for p in a.ref_dir.iterdir() if p.suffix.lower() in VIDEO_EXT) if a.ref_dir else [])
    if not refs:
        ap.error("give --ref or --ref-dir")
    out = a.out or ROOT / "studio" / "styles" / a.name
    tdir = a.transcripts or out / "transcripts"
    reps = []
    for v in refs:
        print(f"measuring {v.name}", flush=True)
        rep = teardown.measure(v, out / "refs" / v.stem, a.threshold, 2.0, MIN_CUT_S)
        rep["frame"] = size_and_shape(v)
        refine(rep, v, a.threshold)
        rep["speech"] = speech(transcript_for(v, tdir, a.model), rep["duration_s"], rep["pacing"]["cut_times"])
        (out / "refs" / v.stem / "report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
        reps.append(rep)

    pooled = {lab: pool([pool_value(r, lab, path) for r in reps]) for lab, path, _ in MEASURES}
    stem = lambda r: Path(r["video"]).stem
    peaks = [r for r in reps if r["sound"].get("true_peak") is not None]
    peak = {"references": len(peaks), "above_minus1": sum(r["sound"]["peak_above_minus1"] for r in peaks),
            "above_0": sum(r["sound"]["clips_above_0"] for r in peaks)}
    no_pace = [stem(r) for r in reps if r["pacing"].get("note")]
    no_grade = [stem(r) for r in reps if r["picture"].get("note")]
    start_cuts = [stem(r) for r in reps if r["pacing"].get("dropped_start_cuts")]
    layouts: dict[str, int] = {}
    for r in reps:
        top = max(r["layout"]["share"].items(), key=lambda kv: kv[1])[0]
        layouts[top] = layouts.get(top, 0) + 1
    shapes: dict[str, int] = {}
    for r in reps:
        shapes[r["frame"]["shape"]] = shapes.get(r["frame"]["shape"], 0) + 1
    langs: dict[str, int] = {}
    for r in reps:
        if r["speech"].get("has_speech"):
            langs[r["speech"]["language"] or "?"] = langs.get(r["speech"]["language"] or "?", 0) + 1
    style = {"name": a.name, "references": [str(v) for v in refs], "pooled": pooled, "shapes": shapes, "layouts": layouts,
             "peak": peak, "pace_not_measured": no_pace, "not_grade_targets": no_grade, "start_cuts_dropped": start_cuts,
             "spoken": sum(1 for r in reps if r["speech"].get("has_speech")), "languages": langs,
             "hooks": [{"ref": Path(r["video"]).stem, "first_word_s": r["speech"].get("first_word_s"),
                        "text": r["speech"].get("hook_text")} for r in reps if r["speech"].get("has_speech")]}
    (out / "style.json").write_text(json.dumps(style, indent=1, ensure_ascii=False))

    md = [f"# Style profile: {a.name}", "",
          f"Measured by `scripts/learn_style.py` from {len(refs)} reference(s); {style['spoken']} with speech "
          f"({', '.join(f'{k} {n}' for k, n in langs.items()) or 'none'}). Picture shapes: "
          + ", ".join(f"{k} ×{n}" for k, n in shapes.items()) + ".", "",
          "Ranges are the middle half of the references (p25–p75). A brief that cites this profile aims inside them,",
          "or says which row it breaks on purpose.", "", "## Measured", "| Measure | Median | Middle half (p25–p75) | n |", "|---|---|---|---|"]
    for lab, _, unit in MEASURES:
        p = pooled[lab]
        if p:
            u = f" {unit}" if unit and unit != "share" else ""
            md.append(f"| {lab} | {p['median']}{u} | {p['p25']}–{p['p75']}{u} | {p['n']} |")
    md += ["", f"- {peak['above_minus1']} of {peak['references']} references peak above −1 dBTP ({peak['above_0']} above 0): "
           "left out of the peak target." + ("" if pooled["True peak"] else " None is left, so there is no peak target: deliver at −1 dBTP.")]
    if no_pace:
        md.append(f"- Pace: {PACE_NOTE} for {', '.join(no_pace)}. Left out of the pace and hook-cut rows; "
                  "their panels' changes per minute are in the table below.")
    if no_grade:
        md.append(f"- Luma, contrast and saturation: {CARD_NOTE} for {', '.join(no_grade)}. Left out of those three rows.")
    if start_cuts:
        md.append(f"- A cut before {MIN_CUT_S:.2f} s is the file's first frame, not an edit: dropped in {len(start_cuts)} reference(s).")
    md += ["- A burst is 4 or more cuts inside 2 s (a flash montage or an embedded sample). The burst row counts each one as a single cut.",
           "", "## Per reference", "Picture shape is a share of the runtime: full, card (a shorter picture on black), split (a seam across "
           "the frame) or other. Pace is cuts per minute; for a split or card, each region's own changes per minute follow "
           "(a region with no hard cut also says how much of the time its picture moves: graphics that animate in are not cuts).", "",
           "| Reference | Picture shape | Pace | First cut | Luma / saturation | True peak |", "|---|---|---|---|---|---|",
           *[ref_row(r) for r in reps]]
    md += ["", "## Spoken hooks (first ~12 words; for pattern, never to copy)", "| Reference | First word at | Opening words |", "|---|---|---|"]
    md += [f"| {h['ref']} | {h['first_word_s']} s | {h['text']} |" for h in style["hooks"]]
    md += ["", BY_EYE, "First visual change stays by eye: the measured value was within 0.5 s of 48 by-eye readings on only 30 "
           "(62 %). It is kept per reference as `hook.first_visual_change_s_experimental` in report.json, never as a target.", "",
           "## References", *[f"- `{v}`" for v in refs], ""]
    (out / "STYLE.md").write_text("\n".join(md))
    print(f"wrote {out / 'STYLE.md'}")


if __name__ == "__main__":
    main()
