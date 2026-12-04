#!/usr/bin/env python3
"""Is a fused hit in the export as planned? The check sfx_sync.py can't make.

From sound-study-01 (projects/sound-study-01/tools, with sound_plan.py; PREGATE_FUSED.md is in that folder), moved into
scripts/ as it was. It reads only cues a sound plan marked `fused`: a reel without one never runs it.

A boom that sound_plan.py puts on the song's own hit (`fused`) has no waveform of its own to find: on puja-night-2 the
cut-in boom matched at PSR 6.1, 5 frames off and 10 dB off its level. The plan writes what the export must show
instead (`fused_check` in plan.json / cues.json), measured at 16 kHz like sfx_sync:
  band_hz, t, dur        the hit's own sfx_sync band, and its first 250 ms
  with_db, without_db    that band's mean power in the planned mix with the hit, and without it
  ref_from/ref_to        a stretch 1.3–0.5 s before the hit: its band and broadband power (ref_band_db, ref_broad_db)
  env_db                 the planned mix's broadband level every 20 ms from ref_from to the end of the hit
  align_env_db           a sharp level curve (1 ms steps) over the reference stretch, for finding the export's offset
  residual               the planned mix WITHOUT the hit around it (fused_ref/<id>.wav, 16 kHz) and the hit's own file,
                         level and export start: so the hit itself can be found in the export, not only its band

Per fused cue:
  1 align        the export is matched to the plan over the reference stretch (±100 ms, 1 ms steps, refined). The
                 offset is reported, not judged: if the whole export sits 20 ms late (another export delay), the boom
                 still sits on the song's hit, which is what this checks. Over 2 frames, or a match under r 0.8:
                 CANNOT CHECK.
  2 calibrate    at the aligned spot, the export's band gain and broadband gain over the reference stretch must agree
                 within 3 dB, and its 20 ms level curve must follow the plan's (r ≥ 0.8). Otherwise this export isn't
                 the planned mix there (a music-less upload, another version): CANNOT CHECK.
  3 the sound    the planned mix without the hit is lined up to the sample, scaled by the export's gain and
                 subtracted; what's left is matched against the hit's own file, ±6 frames (band-limited to where the
                 hit's energy is). It must be the planned sound (match r ≥ 0.6), on its frame (within half a frame)
                 and at its level (within ±3 dB); else OFF PLAN, or MISSING if nothing is left. This is what catches a
                 boom whole frames late or another sound in its place: the band alone passed a boom 4 frames late and
                 a 90 Hz tone at the boom's level (HQ review, 2026-12-04).
  4 read         the hit's band (minus the export's broadband gain) against the plan, as heard:
                   PRESENT    within ±tol of "with"
                   MISSING    within ±tol of "without"
                   OFF PLAN   neither: louder or quieter than planned by more than tol (slipped, doubled, another mix)
                   CAN'T TELL the plan's hit changes its band by under 1 dB
                 tol = min(2 dB, half the plan's with − without)

A slip of the hit ALONE: whole frames (what a misplaced clip does) read OFF PLAN in step 3; a sub-frame slip (which a
frame-aligned file can't make in Premiere) is judged by its band, as the plan's slip table predicts. A plan made before
2026-12-04 has no residual: its PRESENT goes to the pregate as WARN (identity and timing unchecked).

Writes into -o: fused_check.json and FUSED_CHECK.md. Overall verdict and exit code:
  PASS (every fused cue PRESENT) or SKIP (none in the plan)   exit 0
  FAIL (any MISSING or OFF PLAN)                              exit 1
  WARN (any CANNOT CHECK or CAN'T TELL, no FAIL): listen      exit 3
  (argparse's own usage errors exit 2)

Usage, for a reel session (from the studio root). scripts/pregate.py runs this itself when its --sfx-cues list holds
a fused cue, and writes fused/ in its own folder. By hand:
  ./.venv/bin/python scripts/fused_check.py projects/<reel>/renders/exports/<reel>_v4_mix.mp4 \
        --plan projects/<reel>/analysis/sfx_cues_v4.json -o projects/<reel>/analysis/fused_v4
        [--offset 27.0]       (--offset: the export's start in plan time, for a window export)
--plan is sound_plan.py's cues.json, its --cues-out copy, or its plan.json. Each fused cue names its own reference
files in it (fused_ref/<id>.wav and sfx/<id>.wav in the plan's -o folder, as paths from the studio root).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sound_plan as SP  # noqa: E402
from sfx_sync import BAND_EDGES  # noqa: E402

MIN_SEP_DB, TOL_DB, CAL_DB, ENV_R, ALIGN_R = 1.0, 2.0, 3.0, 0.8, 0.8
SEARCH_S, MIN_ALIGN_S = 0.10, 0.2
RHO_MIN, LAG_MAX_FRAMES, FIT_TOL_DB, LEFT_MIN_DB = 0.6, 0.5, 3.0, -10.0


def decode16(path: Path) -> np.ndarray:
    """16 kHz mono, as sfx_sync reads; through sound_plan's reader (-ss after -i: an audio-only AAC loses nothing)"""
    return SP.decode(path, 0.0, None, 16000, 1)


def frac_shift(y: np.ndarray, d: float) -> np.ndarray:
    """y(t + d), d in samples (|d| < 1), by a phase ramp"""
    if abs(d) < 1e-6:
        return y
    n = len(y)
    f = np.fft.rfftfreq(n)
    return np.fft.irfft(np.fft.rfft(y) * np.exp(2j * np.pi * f * d), n)


def band_limit(y: np.ndarray, hi_hz: float, lo_hz: float = 20.0) -> np.ndarray:
    f = np.fft.rfftfreq(len(y), 1 / 16000)
    Y = np.fft.rfft(y)
    Y[(f < lo_hz) | (f > hi_hz)] = 0
    return np.fft.irfft(Y, len(y))


def residual_match(x: np.ndarray, fc: dict, sh: float, g_broad_db: float) -> dict | None:
    """the hit itself in the export: subtract the planned mix without it (lined up to the sample, at the export's
    gain), then match what's left against the hit's own file ±match_frames. Returns lag (frames), r, fitted level."""
    rd = fc.get("residual")
    if not rd:
        return None
    try:
        wo = SP.decode(SP.res(rd["without_file"]), 0.0, None, 16000, 1)
        # the plan folds to mono as the channel mean; ffmpeg's own -ac 1 is 3 dB louder (0.707 per channel)
        hit = SP.decode(SP.res(rd["hit_file"]), 0.0, None, 16000, 2).mean(axis=1) * 10 ** (rd["hit_gain_db"] / 20)
    except RuntimeError as e:
        return {"error": f"the plan's reference files can't be read ({e})"}
    w0, fps, n = rd["from"], float(rd["fps"]), len(wo)
    P = 48                                                  # ±3 ms to line up to the sample
    a = int(round((w0 + sh) * 16000))
    ref_n = int((fc["ref_to"] - w0) * 16000)
    if a - P < 0 or a + n + P > len(x) or ref_n < 1600:
        return {"error": "the reference stretch runs past the export's ends"}
    c = np.correlate(x[a - P:a + ref_n + P], wo[:ref_n], "valid")
    k = int(np.argmax(c))
    frac = 0.0
    if 0 < k < len(c) - 1:
        den = c[k - 1] - 2 * c[k] + c[k + 1]
        frac = 0.5 * (c[k - 1] - c[k + 1]) / den if den < 0 else 0.0
    e = frac_shift(x[a + k - P:a + k - P + n + 1], frac)[:n]
    resid = e / 10 ** (g_broad_db / 20) - wo
    tmpl = np.zeros(n)
    i0 = int(round((rd["hit_export_start"] - w0) * 16000))       # 16 kHz here (SP.place works at 48 kHz)
    j0, j1 = max(0, i0), min(n, i0 + len(hit))
    if j1 > j0:
        tmpl[j0:j1] = hit[j0 - i0:j1 - i0]
    L = int(round(rd.get("match_frames", 6) / fps * 16000))
    m0 = int(round((fc["t"] - 0.02 - w0) * 16000))
    m1 = int(round((fc["t"] + fc["dur"] - w0) * 16000))
    if m0 - L < 0 or m1 + L > n:
        return {"error": "the plan's reference is too short for the match window"}
    tm = tmpl[m0:m1]
    if not np.any(tm):
        return {"error": "the hit's file is silent in its window"}
    pw = np.abs(np.fft.rfft(tm)) ** 2
    fr = np.fft.rfftfreq(len(tm), 1 / 16000)
    k95 = min(len(fr) - 1, int(np.searchsorted(np.cumsum(pw) / pw.sum(), 0.95)))
    hi = float(np.clip(1.5 * fr[k95], 200.0, 4000.0))
    tm = band_limit(tm, hi)
    rs = band_limit(resid[m0 - L:m1 + L], hi)
    cc = np.correlate(rs, tm, "valid")                       # lag −L … +L
    e2 = np.convolve(rs ** 2, np.ones(len(tm)), "valid")
    tn = float(np.sqrt(np.sum(tm ** 2)))
    if tn == 0:
        return {"error": "the hit's file is silent in its window"}
    j = int(np.argmax(cc))
    rho = float(cc[j] / (tn * np.sqrt(max(e2[j], 1e-30))))
    fit = float(cc[j] / tn ** 2)
    left = float(10 * np.log10(max(np.mean(rs ** 2), 1e-30) / max(np.mean(tm ** 2), 1e-30)))   # all that's left, ±L
    return {"lag_frames": round((j - L) / 16000 * fps, 2), "match_r": round(rho, 3),
            "fit_db": round(20 * np.log10(fit), 2) if fit > 0 else None, "left_db": round(left, 1), "band_hi_hz": round(hi)}
PREGATE = {"PRESENT": "PASS", "MISSING": "FAIL", "OFF PLAN": "FAIL", "CANNOT CHECK": "WARN", "CAN'T TELL": "WARN"}


def fused_cues(plan: dict) -> list[dict]:
    return [c for c in plan.get("cues", []) if c.get("fused_check")]


def align(x: np.ndarray, fc: dict, offset: float) -> tuple[float | None, float]:
    """(lag s, r): where the plan's reference stretch sits in the export, relative to plan time − offset"""
    pe = np.asarray(fc.get("align_env_db") or [], float)
    hop = float(fc.get("align_hop_s", 0.001))
    if len(pe) * hop < MIN_ALIGN_S or pe.std() == 0:
        return None, 0.0
    a = fc["align_from"] - offset - SEARCH_S
    lead = max(0.0, -a)
    seg = x[int(max(0.0, a) * 16000):int((fc["align_from"] - offset + len(pe) * hop + SEARCH_S + 0.01) * 16000)]
    ee = SP.fine_env16(seg)
    if lead:
        ee = np.concatenate([np.full(int(round(lead / hop)), ee.min() if len(ee) else -140.0), ee])
    n = int(round(2 * SEARCH_S / hop)) + 1
    if len(ee) < len(pe) + n - 1:
        return None, 0.0
    pz = (pe - pe.mean()) / pe.std()
    rs = np.zeros(n)
    for k in range(n):
        w = ee[k:k + len(pe)]
        rs[k] = float(np.mean(pz * (w - w.mean()) / w.std())) if w.std() > 0 else 0.0
    k = int(np.argmax(rs))
    frac = 0.0
    if 0 < k < n - 1:
        den = rs[k - 1] - 2 * rs[k] + rs[k + 1]
        frac = 0.5 * (rs[k - 1] - rs[k + 1]) / den if den < 0 else 0.0
    return (k + frac) * hop - SEARCH_S, float(rs[k])


def check(export: Path, plan: dict, offset: float = 0.0) -> list[dict]:
    x = decode16(export)
    length = len(x) / 16000
    fps = float(plan.get("fps") or 25.0)
    out = []
    for c in fused_cues(plan):
        fc = c["fused_check"]
        lo, hi = fc["band_hz"]
        row = {"id": c["id"], "t": fc["t"], "band_hz": fc["band_hz"], "with_db": fc["with_db"], "without_db": fc["without_db"]}
        a, b = fc["ref_from"] - offset, fc["t"] + fc["dur"] - offset
        if a < 0 or b > length:
            out.append({**row, "verdict": "CANNOT CHECK", "why": f"outside this export ({fc['ref_from']:.2f}–{fc['t'] + fc['dur']:.2f} s "
                                                                f"in plan time; the export covers {offset:.2f}–{offset + length:.2f} s)"})
            continue
        if "align_env_db" not in fc:          # a plan made before 2026-12-04: read at plan time, as then
            lag, r_al = 0.0, None
            row.update({"offset_ms": None, "align_r": None, "note": "plan has no alignment curve: read at plan time"})
        else:
            lag, r_al = align(x, fc, offset)
            row.update({"offset_ms": None if lag is None else round(1000 * lag, 1), "align_r": round(r_al, 3)})
        if r_al is not None and (lag is None or r_al < ALIGN_R):
            why = ("under 0.2 s of song before the hit to align on" if lag is None and r_al == 0.0
                   else f"the export doesn't match the plan before the hit (best r {r_al:.2f})")
            out.append({**row, "verdict": "CANNOT CHECK", "why": f"alignment: {why} (this export isn't the planned mix here)"})
            continue
        if abs(lag) > 2.0 / fps:
            out.append({**row, "verdict": "CANNOT CHECK",
                        "why": f"the export's sound sits {1000 * lag:+.0f} ms off the plan's time base (over 2 frames): "
                               "check the export delay and the music's alignment"})
            continue
        sh = lag - offset                     # plan time p is at p + sh in the export
        cut = lambda p, q: x[int(round((p + sh) * 16000)):int(round((q + sh) * 16000))]  # noqa: E731
        ref = cut(fc["ref_from"], fc["ref_to"])
        g_band = SP.band_level16(ref, lo, hi) - fc["ref_band_db"]
        g_broad = SP.band_level16(ref, BAND_EDGES[0], BAND_EDGES[-1]) - fc["ref_broad_db"]
        env = np.array(SP.band_env16(cut(fc["env_from"], fc["t"] + fc["dur"])))
        pe = np.array(fc["env_db"])
        k = min(len(env), len(pe))
        r_env = float(np.corrcoef(env[:k], pe[:k])[0, 1]) if k > 3 and env[:k].std() > 0 and pe[:k].std() > 0 else 0.0
        row.update({"gain_band_db": round(g_band, 2), "gain_broad_db": round(g_broad, 2), "env_r": round(r_env, 3)})
        if abs(g_band - g_broad) > CAL_DB or r_env < ENV_R:
            out.append({**row, "verdict": "CANNOT CHECK",
                        "why": f"calibration: band gain {g_band:+.1f} vs broadband {g_broad:+.1f} dB, level curve r {r_env:.2f} "
                               "(this export isn't the planned mix here)"})
            continue
        m = SP.band_level16(cut(fc["t"], fc["t"] + fc["dur"]), lo, hi) - g_broad
        rm = residual_match(x, fc, sh, g_broad)
        if rm:
            row["sound"] = rm
        sep = fc["with_db"] - fc["without_db"]
        tol = min(TOL_DB, sep / 2)
        over = m - fc["without_db"]
        row.update({"measured_db": round(m, 2), "over_without_db": round(over, 2), "plan_adds_db": round(sep, 2)})
        at = f" (export offset {1000 * lag:+.1f} ms, aligned)" if abs(lag) >= 0.002 else ""
        if sep < MIN_SEP_DB:
            v, why = "CAN'T TELL", f"the plan's hit changes its band by only {sep:.1f} dB: listen"
        elif abs(m - fc["with_db"]) <= tol:
            v, why = "PRESENT", f"{over:+.1f} dB over the plan without it (plan: {sep:+.1f} ± {tol:.1f}){at}"
        elif abs(m - fc["without_db"]) <= tol:
            v, why = "MISSING", f"{over:+.1f} dB over the plan without it (plan: {sep:+.1f}){at}"
        else:
            v, why = "OFF PLAN", (f"{over:+.1f} dB over the plan without it, against {sep:+.1f} planned: "
                                  f"{'louder' if m > fc['with_db'] else 'quieter'} by {abs(m - fc['with_db']):.1f} dB "
                                  f"(slipped, doubled, or another mix){at}")
        # the sound itself comes first: a band that reads right doesn't make a late boom or a tone in its place right
        pregate = None
        if rm and "error" not in rm:
            gone = rm["left_db"] <= LEFT_MIN_DB
            if gone and v in ("MISSING", "OFF PLAN", "CAN'T TELL"):
                v, why = "MISSING", f"nothing of it left once the planned mix is taken away ({rm['left_db']:+.1f} dB); {why}"
            elif rm["match_r"] < RHO_MIN:
                v, why = "OFF PLAN", (f"not the planned sound: what's there matches its file at r {rm['match_r']:.2f} "
                                      f"(needs {RHO_MIN}); band {over:+.1f} dB against {sep:+.1f}{at}")
            elif abs(rm["lag_frames"]) > LAG_MAX_FRAMES:
                v, why = "OFF PLAN", (f"{abs(rm['lag_frames']):.1f} frames {'late' if rm['lag_frames'] > 0 else 'early'} "
                                      f"(its own sound found at r {rm['match_r']:.2f}); band {over:+.1f} dB against {sep:+.1f}{at}")
            elif rm["fit_db"] is not None and abs(rm["fit_db"]) > FIT_TOL_DB:
                v, why = "OFF PLAN", (f"its own level {rm['fit_db']:+.1f} dB from the plan (r {rm['match_r']:.2f}); "
                                      f"band {over:+.1f} dB against {sep:+.1f}{at}")
            elif v == "PRESENT":
                why += f"; its own sound on its frame ({rm['lag_frames']:+.2f} frames, r {rm['match_r']:.2f}, level {rm['fit_db']:+.1f} dB)"
        elif v == "PRESENT":
            pregate = "WARN"
            why += ("; the sound itself unchecked: " + (rm["error"] if rm else "the plan has no residual reference "
                                                         "(made before 2026-12-04)") + ": listen")
        out.append({**row, "verdict": v, "why": why, **({"pregate": pregate} if pregate else {})})
    for r in out:
        r.setdefault("pregate", PREGATE[r["verdict"]])
    return out


def overall(rows: list[dict]) -> str:
    if not rows:
        return "SKIP"
    p = {r["pregate"] for r in rows}
    return "FAIL" if "FAIL" in p else "WARN" if "WARN" in p else "PASS"


EXIT = {"PASS": 0, "SKIP": 0, "FAIL": 1, "WARN": 3}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("export", type=Path)
    ap.add_argument("--plan", type=Path, required=True, help="plan.json or cues.json from sound_plan.py")
    ap.add_argument("--offset", type=float, default=0.0)
    ap.add_argument("-o", "--out", type=Path, required=True, help="writes fused_check.json and FUSED_CHECK.md here")
    a = ap.parse_args()
    if not a.export.exists():
        sys.exit(f"fused_check.py: no export {a.export}")
    try:
        plan = json.loads(a.plan.read_text())
    except (FileNotFoundError, json.JSONDecodeError) as x:
        sys.exit(f"fused_check.py: plan {a.plan}: {x}")
    rows = check(a.export, plan, a.offset)
    verdict = overall(rows)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "fused_check.json").write_text(json.dumps({"export": str(a.export), "plan": str(a.plan), "offset": a.offset,
                                                         "verdict": verdict, "exit": EXIT[verdict], "cues": rows}, indent=1))
    md = [f"# Fused check: {a.export.name}", "", f"**{verdict}** · {len(rows)} fused cue(s) · plan {a.plan}", "",
          "| cue | t (s) | band | verdict | pregate | why |", "|---|---|---|---|---|---|"]
    md += [f"| {r['id']} | {r['t']:.3f} | {r['band_hz'][0]}–{r['band_hz'][1]} Hz | {r['verdict']} | {r['pregate']} | {r['why']} |"
           for r in rows]
    (a.out / "FUSED_CHECK.md").write_text("\n".join(md) + "\n")
    for r in rows:
        print(f"{r['verdict']:12s} {r['id']:18s} {r['why']}")
    print(f"\n{verdict} · {a.out / 'FUSED_CHECK.md'}" if rows else "SKIP · no fused cues in the plan")
    sys.exit(EXIT[verdict])


if __name__ == "__main__":
    main()
