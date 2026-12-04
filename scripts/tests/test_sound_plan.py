#!/usr/bin/env python3
"""Tests for sound_plan.py and fused_check.py on a synthetic song whose answers are known (from sound-study-01).

The song: 120 BPM (beat 0.5 s, bar 2.0 s), an A1 kick (55 Hz) on every beat from 0.5 s, a louder accent at 6.0 s, an
A2 bass pad and hi-hat noise; 12 s at 48 kHz. The plan uses a 21.33 ms export delay (puja-night-2's Premiere export),
so every music time below is shifted by it in export time. Run it at each rate the studio cuts at:
23.976, 25, 29.97 and 30 fps (--fps).

Checks (HQ's two reviews, 2026-12-03):
  anchor     the boom on the 6.0 accent; an onset 1.8 frames before an event is taken, one 2.4 frames after is not
  repeats    swishes inside a bar dropped; a second boom marked `big` kept inside the bar, an unmarked one dropped
  start < 0  a riser whose start falls before 0 s is trimmed, not a crash
  room/pitch the drop-out is half a beat and ends on the hit; the F# boom goes to A or E
  room rules a big hit at 0 s: no NaN, a level, no drop-out (and the plan says why); two big hits 0.2 s apart: the
             second gets no drop-out over the first; two on one anchor share one drop-out, measured −24 dB, not −48;
             in every plan no drop-out covers another effect's first 250 ms or another drop-out
  placing    every start on a timeline frame (start_frame), export start = start + delay, the sync point on its anchor
  one gain   every processed file peaks at −3.0 dBFS; the clip level carries the rest
  outputs    whole-reel cues.json (fps, frames, kept cues, fused checks, A3 keyframes); no NaN in any JSON
  sfx_sync   every effect that isn't fused PASSES, or the plan itself called it buried (a WARN is not a pass)
  fused      at a real level (the song has its own sub hit, so the boom adds ~+7 dB in its band; puja: +6.3, +6.8):
             PRESENT in the plan's mix, MISSING without it, OFF PLAN doubled; the whole mix 20 ms late: PRESENT with the
             offset measured; the boom alone 5, 20, 40 ms late: what the plan's slip table predicts; CANNOT CHECK on a
             music-less export and outside a window; the CLI writes fused_check.json and exits 0 / 1 / 3
  cue file   the reel's cue file + EDL: events from `at.cut` and `at.t`; the six EDL timings read the same; missing
             fields, an unknown shot and a missing fps are plain messages (no traceback); --cues-out writes the same
             list as cues.json and is refused on the cue file itself
  on top     the song untouched where no effect plays; the old placement through the model (snap + delay)

Usage (from the studio root):
  ./.venv/bin/python scripts/tests/test_sound_plan.py [--fps 29.97] [--out <dir>]   (~1 min)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent      # scripts/: this file is in scripts/tests/
sys.path.insert(0, str(HERE))
import fused_check as FC  # noqa: E402
import sound_plan as SP  # noqa: E402

_ap = argparse.ArgumentParser()
_ap.add_argument("--fps", type=float, default=25.0, help="the timeline rate to test (the studio cuts at 23.976, 25, 29.97, 30)")
_ap.add_argument("--out", type=Path, default=None, help="where to write (default: a new temporary folder)")
_A = _ap.parse_args()
OUT = _A.out or Path(tempfile.mkdtemp(prefix="sound_plan_test_"))
RAW_FPS = _A.fps                      # as a reel would write it
FPS = SP.norm_fps(RAW_FPS)            # what the plan uses (29.97 → 30000/1001)
SR, DUR, DELAY = 48000, 12.0, 0.021333
FAILS: list[str] = []


def check(cond: bool, what: str) -> None:
    print(f"{'PASS' if cond else 'FAIL'}  {what}")
    if not cond:
        FAILS.append(what)


def no_nan(text: str) -> bool:
    def bad(c):
        raise ValueError(c)
    try:
        json.loads(text, parse_constant=bad)
        return True
    except ValueError:
        return False


def tone(f: float, dur: float, decay: float, amp: float) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    return amp * np.sin(2 * np.pi * f * t) * np.exp(-t / decay)


def make_song(path: Path, sub_at_6: float = 0.0) -> None:
    rng = np.random.default_rng(1)
    n = int(DUR * SR)
    t = np.arange(n) / SR
    y = 0.05 * np.sin(2 * np.pi * 110 * t)
    y += rng.standard_normal(n) * 0.01 * (np.sin(2 * np.pi * 4 * t) > 0)
    for b in np.arange(0.5, DUR, 0.5):
        acc = abs(b - 6.0) < 1e-6
        k = tone(55, 0.35, 0.08, 0.6 if acc else 0.3)
        k[:48] += np.hanning(96)[:48] * (0.5 if acc else 0.25)
        a = int(b * SR)
        y[a:a + len(k)] += k[: n - a]
    if sub_at_6:                      # the song's own sub hit on the accent, like puja's: a boom there fuses with it
        s = tone(46.25, 1.2, 0.35, sub_at_6) + tone(92.5, 1.2, 0.25, 0.6 * sub_at_6)
        s[:24] *= np.linspace(0, 1, 24)
        y[int(6.0 * SR):int(6.0 * SR) + len(s)] += s
    SP.write_wav(path, np.stack([y, y], 1) * 0.7)


def make_sfx(d: Path) -> dict:
    rng = np.random.default_rng(2)
    boom = tone(46.25, 1.2, 0.35, 0.5) + tone(92.5, 1.2, 0.25, 0.3) + tone(138.75, 1.2, 0.18, 0.15)   # F#1, with harmonics like a real boom
    boom[:24] *= np.linspace(0, 1, 24)
    sw = rng.standard_normal(int(0.15 * SR)) * np.hanning(int(0.15 * SR)) * 0.5
    wl = int(0.6 * SR)
    wh = rng.standard_normal(wl) * np.concatenate([np.linspace(0, 1, int(0.3 * SR)) ** 2,
                                                   np.linspace(1, 0, wl - int(0.3 * SR)) ** 2]) * 0.4
    rl = int(1.0 * SR)
    ri = rng.standard_normal(rl) * np.concatenate([np.linspace(0, 1, int(0.95 * SR)) ** 3, np.linspace(1, 0, rl - int(0.95 * SR))]) * 0.4
    sh = rng.standard_normal(int(0.08 * SR)) * np.exp(-np.arange(int(0.08 * SR)) / (0.01 * SR)) * 0.6
    files = {}
    pop = tone(1200, 0.06, 0.012, 0.6)
    for name, x in (("boom", boom), ("swish", sw), ("whoosh", wh), ("riser", ri), ("shutter", sh), ("pop", pop)):
        f = d / f"test_{name}.wav"
        SP.write_wav(f, np.stack([x, x], 1))
        files[name] = str(f)
    return files


def run(spec_path: Path | None, out: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(HERE / "sound_plan.py"), "run", *([str(spec_path)] if spec_path else []),
                           "-o", str(out), *extra], capture_output=True, text=True)


def run_spec(name: str, spec: dict, *extra: str) -> tuple[subprocess.CompletedProcess, dict]:
    p = OUT / name
    p.mkdir(parents=True, exist_ok=True)
    (p / "plan_in.json").write_text(json.dumps(spec))
    r = run(p / "plan_in.json", p, *extra)
    res = json.loads((p / "plan.json").read_text()) if r.returncode == 0 else {"cues": []}
    return r, res


def room_invariants(res: dict, label: str) -> None:
    """no drop-out covers another effect's first 250 ms (risers and same-moment cues excepted) or another drop-out"""
    kept = [r for r in res["cues"] if r.get("keep")]
    drops = [(r["dropout"]["from"], r["dropout"]["to"], r["id"]) for r in kept if r.get("dropout")]
    bad = []
    for a, b, i in drops:
        for o in kept:
            if o["id"] == i or o["kind"] == "riser" or abs(o["anchor"] - b) <= 2.0 / FPS:
                continue
            if o["anchor"] < b and o["anchor"] + SP.HIT_WINDOW_S > a:
                bad.append(f"{i}'s drop-out covers {o['id']}")
        for a2, b2, i2 in drops:
            if i2 != i and a < b2 and a2 < b:
                bad.append(f"{i} and {i2} overlap")
    check(not bad, f"room ({label}): no drop-out over another effect's hit or another drop-out ({'; '.join(bad) or 'none'})")


def lvl(x: np.ndarray, a: float, z: float) -> float:
    return 10 * np.log10(np.mean(x[int(a * SR):int(z * SR)] ** 2) + 1e-20)


def expected_verdict(adds: float, sep: float) -> tuple[str, float]:
    """what fused_check should say for a boom that adds `adds` dB when the plan says `sep`, and the margin to a border"""
    tol = min(FC.TOL_DB, sep / 2)
    if abs(adds - sep) <= tol:
        return "PRESENT", tol - abs(adds - sep)
    if abs(adds) <= tol:
        return "MISSING", tol - abs(adds)
    return "OFF PLAN", min(abs(adds - sep), abs(adds)) - tol


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"fps {RAW_FPS} (plan: {FPS:.6f}) · out {OUT}")
    song = OUT / "song.wav"
    make_song(song)
    fx = make_sfx(OUT)
    beats = OUT / "beats.json"
    beats.write_text(json.dumps({"music": {"beat_times_s": list(np.arange(0.5, DUR, 0.5)), "bar_s": 2.0}}))
    D = DELAY
    cues = [{"id": "riser@0.5", "kind": "riser", "file": fx["riser"], "event": 0.5 + D, "start": 0.0, "gain_db": -14},
            {"id": "swish@2", "kind": "swish", "file": fx["swish"], "event": 2.0 + D, "start": 1.95, "gain_db": -14},
            {"id": "swish@2.5", "kind": "swish", "file": fx["swish"], "event": 2.5 + D, "start": 2.45, "gain_db": -14},
            {"id": "swish@3", "kind": "swish", "file": fx["swish"], "event": 3.0 + D, "start": 2.95, "gain_db": -14},
            {"id": "shutter@3.5", "kind": "shutter", "file": fx["shutter"], "event": 3.5 + D + 1.8 / FPS, "start": 3.55, "gain_db": -14},
            {"id": "pop@4.4", "kind": "pop", "file": fx["pop"], "event": 4.5 + D - 2.4 / FPS, "start": 4.40, "gain_db": -14},
            {"id": "boom@6", "kind": "boom", "file": fx["boom"], "event": 6.02, "start": 6.0, "gain_db": -12, "big": True},
            {"id": "boom@7", "kind": "boom", "file": fx["boom"], "event": 7.0 + D, "start": 7.0, "gain_db": -12, "big": True},
            {"id": "boom@7.5", "kind": "boom", "file": fx["boom"], "event": 7.5 + D, "start": 7.5, "gain_db": -12},
            {"id": "whoosh@9", "kind": "whoosh", "file": fx["whoosh"], "event": 9.0 + D, "start": 8.7, "gain_db": -14}]
    spec = {"fps": RAW_FPS, "dur": DUR, "music": {"file": str(song), "in": 0.0, "gain_db": 0.0, "mode": "baked", "time_base": "timeline"},
            "premiere": {"export_delay_s": D}, "beats": str(beats), "cues": cues}
    p, res = run_spec("baked", spec, "--window", "0,12")
    check(p.returncode == 0, f"run exits 0 ({p.stderr.strip()[-300:]})")
    check(no_nan((OUT / "baked" / "plan.json").read_text()), "outputs: plan.json is valid JSON (no NaN)")
    C = {r["id"]: r for r in res["cues"]}
    b = C["boom@6"]
    check(abs(b["anchor"] - (6.0 + D)) <= 0.001, f"anchor: boom on the 6.0 accent in export time ({b['anchor']} vs {6.0 + D:.4f})")
    check(C["shutter@3.5"]["anchored_on"].startswith("music onset") and abs(C["shutter@3.5"]["anchor"] - (3.5 + D)) < 0.002,
          f"anchor: onset 1.8 frames before the event is taken ({C['shutter@3.5']['anchored_on']}, {C['shutter@3.5']['anchor']})")
    check(not C["pop@4.4"]["anchored_on"].startswith("music onset"),
          f"anchor: onset 2.4 frames after the event is not taken ({C['pop@4.4']['anchored_on']})")
    check(C["swish@2"]["keep"] and not C["swish@2.5"]["keep"] and not C["swish@3"]["keep"], "repeats: swishes inside a bar dropped")
    check(C["boom@7"]["keep"] and not C["boom@7.5"]["keep"], "repeats: a `big` boom inside the bar is kept, an unmarked one dropped")
    ri = C["riser@0.5"]
    check(ri["keep"] and ri["start"] == 0.0 and any("trimmed" in n for n in ri["notes"]),
          f"start < 0: the riser's head is trimmed, no crash (start {ri.get('start')}, notes {ri.get('notes')})")
    d = b.get("dropout") or {}
    check(bool(d) and abs(d["to"] - b["anchor"]) < 1e-3 and abs(d["len"] - 0.25) < 1e-3, f"room: half-beat drop-out ends on the hit ({d})")
    check(b["pitch"].get("to") in ("A", "E"), f"pitch: F# boom to A or E (to {b['pitch'].get('to')}, after {b['pitch'].get('after')})")
    room_invariants(res, "main plan")
    for r in res["cues"]:
        if not r.get("keep"):
            continue
        on_frame = abs(r["start"] * FPS - r["start_frame"]) < 1e-6
        check(on_frame and abs(r["export_start"] - r["start"] - D) < 1e-7,
              f"placing: {r['id']} starts on frame {r['start_frame']} ({r['start']}) and sounds {D * 1000:.2f} ms later ({r['export_start']})")
        x = SP.decode(SP.res(r["sfx_file"]))
        heard = r["export_start"] + SP.sync_point(x, r["kind"])
        want = r["anchor"] + (r.get("phase") or {}).get("moved_ms", 0) / 1000
        if "trimmed" not in " ".join(r["notes"]):
            check(abs(heard - want) <= 0.0015, f"placing: {r['id']} sync point lands on its anchor ({heard:.4f} vs {want:.4f})")
        check(abs(SP.peak_db(x) - SP.FILE_PEAK_DB) < 0.05, f"one gain: {r['id']} file peaks at {SP.peak_db(x):.2f} dBFS")
    cj_text = (OUT / "baked" / "cues.json").read_text()
    cj = json.loads(cj_text)
    kept = [r for r in res["cues"] if r.get("keep")]
    check(no_nan(cj_text) and abs(cj["fps"] - FPS) < 1e-9 and len(cj["cues"]) == len(kept)
          and all("start_frame" in c for c in cj["cues"])
          and len(cj["a3_keyframes"]) == sum(bool(r.get("dropout")) for r in kept)
          and all(c.get("fused_check") for c in cj["cues"] if c.get("fused")),
          f"outputs: cues.json has fps, {len(cj['cues'])} cues with frames, {len(cj['a3_keyframes'])} drop-outs, fused checks")
    sounds = {s["id"]: s for s in res["window"]["cut-in"]["sfx_sync"].get("sounds", [])}
    non_fused = [r for r in kept if not r.get("fused")]
    agree = [(r["id"], sounds.get(r["id"], {}).get("verdict"), any("buried" in n for n in r["notes"])) for r in non_fused]
    # the plan's findability agrees with the pregate: a PASS, or the plan already said "buried" and sfx_sync fails it.
    # A WARN is not a pass.
    check(len(sounds) == len(non_fused) and all((v == "PASS" and not bur) or (v == "FAIL" and bur) for _, v, bur in agree),
          "sfx_sync agrees with the plan: " + ", ".join(f"{i} {v}{' (plan: buried)' if bur else ''}" for i, v, bur in agree))
    check(sum(v == "PASS" for _, v, _ in agree) >= len(agree) - 1, "sfx_sync: all but the deliberately buried pop PASS")
    top = SP.decode(OUT / "baked" / "mix_on-top.wav").mean(axis=1)
    song_x = np.zeros(len(top))
    sx = SP.decode(song).mean(axis=1)
    song_x[int(round(D * SR)):] = sx[: len(top) - int(round(D * SR))]
    check(abs(lvl(top, 10.0, 10.45) - lvl(song_x, 10.0, 10.45)) < 0.1, "on top: the song untouched where no effect plays")
    s2 = C["swish@2"]
    want = SP.snap(1.95, FPS) + D
    check(abs(s2["old_export_start"] - want) < 1e-7, f"on top: start 1.95 → snapped {SP.snap(1.95, FPS):.5f} + delay "
                                                     f"({s2['old_export_start']} vs {want:.6f})")

    # ── room rules: a big hit at 0 s, two big hits 0.2 s apart, two on one anchor ─────────────────────────────────
    rcues = [{"id": "boom@0", "kind": "boom", "file": fx["boom"], "event": 0.0, "start": 0.0, "gain_db": -12, "big": True},
             {"id": "boom@6", "kind": "boom", "file": fx["boom"], "event": 6.0 + D, "start": 6.0, "gain_db": -12, "big": True},
             {"id": "boom@6.2", "kind": "boom", "file": fx["boom"], "event": 6.2 + D, "start": 6.2, "gain_db": -12, "big": True},
             {"id": "boom@9", "kind": "boom", "file": fx["boom"], "event": 9.0 + D, "start": 9.0, "gain_db": -12, "big": True},
             {"id": "hit@9", "kind": "hit", "file": fx["boom"], "event": 9.0 + D, "start": 9.0, "gain_db": -12, "big": True}]
    p, rr = run_spec("room", {**spec, "cues": rcues})
    check(p.returncode == 0 and no_nan((OUT / "room" / "plan.json").read_text()),
          f"room: a plan with a hit at 0 s runs, valid JSON ({p.stderr.strip()[-200:]})")
    R = {r["id"]: r for r in rr["cues"]}
    if R:
        b0 = R["boom@0"]
        check(b0["song_own_lift_db"] is None and not b0.get("dropout")
              and (b0["gain_db_total"] > -40 or any("−40 dB floor" in n for n in b0["notes"]))
              and any("no drop-out" in n for n in b0["notes"]),
              f"room: boom at 0 s gets a level ({b0['gain_db_total']} dB, {b0.get('level_rule', '')[:60]}…) and no drop-out, "
              "and the plan says why")
        check(R["boom@6"].get("dropout") and not R["boom@6.2"].get("dropout") and R["boom@6"]["gain_db_total"] > -39
              and any("no drop-out" in n for n in R["boom@6.2"]["notes"]),
              f"room: two big hits 0.2 s apart: only the first has a drop-out; the first keeps a level ({R['boom@6']['gain_db_total']} dB)")
        nine = [R["boom@9"], R["hit@9"]]
        check(sum(bool(r.get("dropout")) for r in nine) == 1 and any("shares the drop-out" in n for r in nine for n in r["notes"]),
              "room: two big hits on one anchor share one drop-out")
        dd = next(r["dropout"] for r in nine if r.get("dropout"))
        mix = SP.decode(OUT / "room" / "mix_cut-in.wav").mean(axis=1)
        depth = lvl(mix, dd["from"] + 0.03, dd["to"] - 0.02) - lvl(song_x, dd["from"] + 0.03, dd["to"] - 0.02)
        check(abs(depth - SP.DROP_DB) < 1.5, f"room: that drop-out measures {depth:.1f} dB, not stacked ({SP.DROP_DB:.0f} planned)")
        room_invariants(rr, "close hits")

    # ── fused, at a real level ──────────────────────────────────────────────────────────────────────────────────
    song_sub = OUT / "song_sub.wav"
    make_song(song_sub, sub_at_6=0.4)
    fspec = {**spec, "music": {**spec["music"], "file": str(song_sub)}, "fused_below_psr": 1000.0,
             "cues": [c for c in cues if c["id"] in ("swish@2", "boom@6", "whoosh@9")]}
    p, fres = run_spec("fused", fspec)
    fb = {r["id"]: r for r in fres["cues"]}.get("boom@6", {})
    fc = fb.get("fused_check") or {}
    sep = fc["with_db"] - fc["without_db"] if fc else 0.0
    check(p.returncode == 0 and fb.get("fused") and 4.0 <= sep <= 10.0,
          f"fused: planned fused at a real level: adds {sep:+.1f} dB in {fc.get('band_hz')} Hz (puja: +6.3, +6.8) "
          f"({p.stderr.strip()[-200:]})")
    if fc:
        F = OUT / "fused"
        mix = SP.decode(F / "mix_cut-in.wav")
        SP.write_wav(F / "x_with.wav", mix, subtype="FLOAT")
        xb = SP.decode(SP.res(fb["sfx_file"])) * 10 ** (fb["gain_db"] / 20)

        def variant(name: str, k: float = 0.0, slip_s: float = 0.0) -> Path:
            y = mix.copy()
            if slip_s:
                SP.place(y, -xb, fb["export_start"])
                SP.place(y, xb, fb["export_start"] + slip_s)
            else:
                SP.place(y, xb * k, fb["export_start"])
            SP.write_wav(F / name, y, subtype="FLOAT")
            return F / name

        def verdict(path: Path, offset: float = 0.0) -> dict:
            return {r["id"]: r for r in FC.check(path, fres, offset)}["boom@6"]

        v = verdict(F / "x_with.wav")
        check(v["verdict"] == "PRESENT", f"fused: PRESENT in the plan's mix ({v['why']})")
        v = verdict(variant("x_without.wav", -1.0))
        check(v["verdict"] == "MISSING", f"fused: MISSING without the boom ({v['why']})")
        v = verdict(variant("x_doubled.wav", 1.0))
        check(v["verdict"] == "OFF PLAN", f"fused: OFF PLAN with the boom doubled, +6 dB ({v['why']})")
        k = int(0.020 * SR)
        SP.write_wav(F / "x_mix_late20.wav", np.vstack([np.zeros((k, 2)), mix])[: len(mix)], subtype="FLOAT")
        v = verdict(F / "x_mix_late20.wav")
        check(v["verdict"] == "PRESENT" and v.get("offset_ms") is not None and abs(v["offset_ms"] - 20.0) <= 1.5,
              f"fused: the whole mix 20 ms late is PRESENT, its offset measured ({v.get('offset_ms')} ms; {v['why']})")
        slips = (fb.get("phase") or {}).get("adds_db_at_slip_ms") or {}
        for ms in (5, 10):             # under half a frame: a frame-aligned file can't slip this in Premiere; judged by its band
            v = verdict(variant(f"x_boom_late{ms}.wav", slip_s=ms / 1000))
            if str(ms) not in slips:
                check(False, f"fused: the plan has no slip reading at +{ms} ms")
                continue
            want, margin = expected_verdict(slips[str(ms)], sep)
            if margin < 0.5:
                print(f"note  fused: boom alone {ms} ms late: slip table {slips[str(ms)]:+.1f} dB sits within 0.5 dB of a "
                      f"border; read {v['verdict']} ({v['why']})")
                continue
            check(v["verdict"] == want, f"fused: the boom alone {ms} ms late reads {v['verdict']}, as its slip table "
                                        f"predicts ({slips[str(ms)]:+.1f} dB → {want}; {v['why'][:90]})")
        for k in (1, 2, 3, 4, 5):      # whole frames, what a misplaced clip does: the band alone passed 3 and 4 frames late
            v = verdict(variant(f"x_boom_late{k}f.wav", slip_s=k / FPS))
            lag = (v.get("sound") or {}).get("lag_frames")
            check(v["verdict"] == "OFF PLAN" and v["pregate"] == "FAIL" and lag is not None and abs(lag - k) <= 0.1,
                  f"fused: the boom alone {k} frame(s) late reads OFF PLAN, {lag} frames late ({v['why'][:70]})")
        t_ = np.arange(len(xb)) / SR
        env_ = np.maximum.accumulate(np.abs(xb).max(axis=1)[::-1])[::-1]
        for amp in (0.5, 1.0):         # a 90 Hz tone in the boom's place, with its level curve
            y = mix.copy()
            SP.place(y, -xb, fb["export_start"])
            tone_ = np.sin(2 * np.pi * 90 * t_) * env_ * amp
            SP.place(y, np.stack([tone_, tone_], 1), fb["export_start"])
            SP.write_wav(F / f"x_tone{amp}.wav", y, subtype="FLOAT")
            v = verdict(F / f"x_tone{amp}.wav")
            check(v["pregate"] == "FAIL" and ("not the planned sound" in v["why"] or v["verdict"] == "MISSING"),
                  f"fused: a 90 Hz tone (×{amp}) in the boom's place fails: {v['verdict']} ({v['why'][:80]})")
        y = np.zeros_like(mix)
        for r in fres["cues"]:
            if r.get("keep"):
                SP.place(y, SP.decode(SP.res(r["sfx_file"])) * 10 ** (r["gain_db"] / 20), r["export_start"])
        SP.write_wav(F / "x_no_music.wav", y, subtype="FLOAT")
        v = verdict(F / "x_no_music.wav")
        check(v["verdict"] == "CANNOT CHECK", f"fused: CANNOT CHECK on a music-less export ({v['why']})")
        SP.write_wav(F / "x_window.wav", mix[int(8 * SR):int(12 * SR)], subtype="FLOAT")
        v = verdict(F / "x_window.wav", 8.0)
        check(v["verdict"] == "CANNOT CHECK" and "outside" in v["why"], f"fused: CANNOT CHECK outside a window ({v['why']})")
        old_plan = json.loads(json.dumps(fres))
        for r in old_plan["cues"]:
            if r.get("fused_check"):
                r["fused_check"].pop("residual", None)
        v = {r["id"]: r for r in FC.check(F / "x_with.wav", old_plan)}["boom@6"]
        check(v["verdict"] == "PRESENT" and v["pregate"] == "WARN",
              f"fused: a plan with no residual reference: PRESENT goes to the pregate as WARN ({v['why'][-70:]})")
        for name, code, ov in (("x_with.wav", 0, "PASS"), ("x_without.wav", 1, "FAIL"), ("x_boom_late3f.wav", 1, "FAIL"),
                               ("x_no_music.wav", 3, "WARN")):
            o = F / f"cli_{name[:-4]}"
            q = subprocess.run([sys.executable, str(HERE / "fused_check.py"), str(F / name), "--plan", str(F / "cues.json"),
                                "-o", str(o)], capture_output=True, text=True)
            j = json.loads((o / "fused_check.json").read_text()) if (o / "fused_check.json").exists() else {}
            check(q.returncode == code and j.get("verdict") == ov and j.get("exit") == code,
                  f"fused CLI: {name} exits {q.returncode} (want {code}), fused_check.json says {j.get('verdict')} (want {ov})")

    # ── the reel's cue file + its EDL ───────────────────────────────────────────────────────────────────────────
    E = OUT / "cuefile"
    E.mkdir(exist_ok=True)
    F2 = round(2 * FPS) / FPS                                 # shot 2 starts on a frame near 2 s
    F6 = round(6 * FPS) / FPS
    shapes = {
        "start_end": {"fps": RAW_FPS, "runtime": DUR, "shots": [{"start": 0, "end": F2}, {"start": F2, "end": F6}, {"start": F6, "end": DUR}]},
        "rec_list": [{"n": 1, "rec": [0, F2]}, {"n": 2, "rec": [F2, F6]}, {"n": 3, "rec": [F6, DUR]}],
        "rows_rec_in": {"rows": [{"n": 1, "rec_in": 0, "rec_out": F2}, {"n": 2, "rec_in": F2, "rec_out": F6},
                                 {"n": 3, "rec_in": F6, "rec_out": DUR}], "end": DUR},
        "frames": {"reel_fps": RAW_FPS, "shots": [{"startF": 0, "endF": round(2 * FPS)}, {"startF": round(2 * FPS), "endF": round(6 * FPS)},
                                                  {"startF": round(6 * FPS), "endF": round(DUR * FPS)}]},
        "seq": {"seq_fps": RAW_FPS, "shots": [{"seq_in": 0, "seq_out": F2}, {"seq_in": F2, "seq_out": F6}, {"seq_in": F6, "seq_out": DUR}]},
        "t0_t1": {"seq_fps": RAW_FPS, "rows": [{"t0": 0, "t1": F2}, {"t0": F2, "t1": F6}, {"t0": F6, "t1": DUR}]},
        "dur_only": {"fps": RAW_FPS, "shots": [{"dur": F2}, {"dur": F6 - F2}, {"dur": DUR - F6}]},
    }
    got = {}
    for name, e in shapes.items():
        f = E / f"edl_{name}.json"
        f.write_text(json.dumps(e))
        try:
            _, _, sh = SP.edl_shots(f, RAW_FPS if name in ("rec_list", "rows_rec_in") else None)
            got[name] = [round(s["start"], 4) for s in sh]
        except SP.InputError as x:
            got[name] = str(x)
    want_starts = [0.0, round(F2, 4), round(F6, 4)]
    check(all(v == want_starts for v in got.values()), f"cue file: the six EDL timings give the same shots ({got})")
    (E / "edl_v1.json").write_text(json.dumps(shapes["start_end"]))
    cue = {"edl": "edl_v1.json", "music": {"file": str(song), "in": 0.0, "gain_db": 0.0, "mode": "baked", "beats": str(beats)},
           "premiere": {"export_delay_s": D},
           "cues": [{"id": "swish_a", "kind": "swish", "file": fx["swish"], "at": {"cut": 2}, "was": {"start": F2 - 0.05, "gain_db": -14}},
                    {"id": "boom_b", "kind": "boom", "file": fx["boom"], "at": {"t": 6.0}, "big": True}]}
    (E / "sound_cues_v1.json").write_text(json.dumps(cue))
    q = run(None, E / "out", "--cues", str(E / "sound_cues_v1.json"), "--cues-out", str(E / "sfx_cues_v1.json"))
    ok = q.returncode == 0 and (E / "out" / "cues.json").exists()
    ej = json.loads((E / "out" / "plan.json").read_text()) if ok else {"cues": []}
    ev = {r["id"]: round(r["event"], 4) for r in ej["cues"]}
    check(ok and ev == {"swish_a": round(F2, 4), "boom_b": 6.0},
          f"cue file: two effects read, events from at.cut and at.t ({ev}; {q.stderr.strip()[-200:]})")
    check(ok and (E / "sfx_cues_v1.json").exists() and (E / "sfx_cues_v1.json").read_text() == (E / "out" / "cues.json").read_text(),
          "cue file: --cues-out writes the same list as cues.json (the pregate's --sfx-cues)")
    kept_text = (E / "sound_cues_v1.json").read_text()
    q = run(None, E / "clobber", "--cues", str(E / "sound_cues_v1.json"), "--cues-out", str(E / "sound_cues_v1.json"))
    check(q.returncode != 0 and "Traceback" not in q.stderr and "--cues-out" in q.stderr
          and (E / "sound_cues_v1.json").read_text() == kept_text,
          f"cue file: --cues-out on the cue file itself is refused and the file is untouched ({q.stderr.strip()[:110]!r})")
    bad = {**cue, "cues": [{"id": "no_kind", "file": fx["swish"], "at": {"cut": 2}},
                           {"id": "no_file", "kind": "swish", "file": "nowhere/x.wav", "at": {"cut": 9}},
                           {"id": "no_at", "kind": "boom", "file": fx["boom"]}]}
    (E / "sound_cues_bad.json").write_text(json.dumps(bad))
    q = run(None, E / "bad", "--cues", str(E / "sound_cues_bad.json"))
    msg = q.stderr
    check(q.returncode != 0 and "Traceback" not in msg and all(s in msg for s in ("no_kind: `kind`", "no_file: file nowhere",
                                                                                   "`at.cut` 9", "no_at: needs `at`")),
          f"cue file: missing fields are one plain message, no traceback ({msg.strip()[:300]!r})")
    (E / "edl_nofps.json").write_text(json.dumps(shapes["rec_list"]))
    (E / "sound_cues_nofps.json").write_text(json.dumps({**cue, "edl": "edl_nofps.json"}))
    q = run(None, E / "nofps", "--cues", str(E / "sound_cues_nofps.json"))
    check(q.returncode != 0 and "Traceback" not in q.stderr and "frame rate" in q.stderr,
          f"cue file: an EDL with no fps is a plain message ({q.stderr.strip()[:160]!r})")
    q = run(None, E / "edlonly", "--edl", str(E / "edl_v1.json"))
    check(q.returncode != 0 and "Traceback" not in q.stderr and "--cues" in q.stderr,
          f"--edl alone is a plain message ({q.stderr.strip()[:160]!r})")
    (E / "plan_bad.json").write_text(json.dumps({"fps": RAW_FPS, "music": {"file": str(song)}, "cues": [{"id": "x", "kind": "boom"}]}))
    q = run(E / "plan_bad.json", E / "planbad")
    check(q.returncode != 0 and "Traceback" not in q.stderr and "needs" in q.stderr,
          f"plan JSON: missing fields are a plain message ({q.stderr.strip()[:160]!r})")

    # ── ids become file names: never outside -o ──────────────────────────────────────────────────────────────────
    X = OUT / "ids"
    X.mkdir(exist_ok=True)
    evil = {**spec, "cues": [dict(cues[6], id="../../escaped_evil")]}
    (X / "plan_in.json").write_text(json.dumps(evil))
    q = run(X / "plan_in.json", X / "out")
    check(q.returncode != 0 and "Traceback" not in q.stderr and "path separator" in q.stderr
          and not (OUT / "escaped_evil.wav").exists() and not (X / "escaped_evil.wav").exists(),
          f"ids: an id with '..' is refused with a plain message and nothing is written outside -o ({q.stderr.strip()[-120:]!r})")
    check(SP.id_problem("boom@6") is None and SP.id_problem("a/b") and SP.id_problem("..x") and SP.id_problem(".hidden")
          and SP.id_problem("a\\b") and SP.id_problem(""), "ids: letters, digits and . _ @ + - only; no separators, '..' or a leading dot")
    try:
        SP.inside(X / "out", X / "out" / ".." / "x.wav")
        ok = False
    except SP.InputError:
        ok = True
    check(ok, "ids: a written path that resolves outside -o is refused")

    # ── every wrong-typed or out-of-range input: one plain message, never a traceback ─────────────────────────────
    V = OUT / "bad"
    V.mkdir(exist_ok=True)
    (V / "edl.json").write_text(json.dumps({"fps": RAW_FPS, "runtime": DUR, "shots": [{"start": 0, "end": 2}, {"start": 2, "end": DUR}]}))
    (V / "edl_zero.json").write_text(json.dumps({"fps": RAW_FPS, "shots": [{"start": 0, "end": 0}]}))
    (V / "edl_nofps.json").write_text(json.dumps([{"n": 1, "rec": [0, 2]}, {"n": 2, "rec": [2, DUR]}]))
    (V / "beats_bad.json").write_text("{not json")
    good = {"edl": "edl.json", "music": {"file": str(song), "in": 0, "gain_db": 0, "beats": str(beats)},
            "cues": [{"id": "b", "kind": "boom", "file": fx["boom"], "at": {"cut": 2}}]}

    def bad_cue(path: tuple, value, **top):
        c = json.loads(json.dumps(good))
        d = c
        for k in path[:-1]:
            d = d[k]
        d[path[-1]] = value
        c.update(top)
        return c
    cases = {"at.t a string": (bad_cue(("cues", 0, "at"), {"t": "abc"}), "`t` must be a number"),
             "in a string": (bad_cue(("cues", 0, "in"), "x"), "`in` must be a number"),
             "was.gain_db a string": (bad_cue(("cues", 0, "was"), {"gain_db": "x"}), "`gain_db` must be a number"),
             "music.in null": (bad_cue(("music", "in"), None), "`in` must be a number"),
             "music.gain_db a string": (bad_cue(("music", "gain_db"), "loud"), "`gain_db` must be a number"),
             "beats not JSON": (bad_cue(("music", "beats"), str(V / "beats_bad.json")), "not valid JSON"),
             "beats missing": (bad_cue(("music", "beats"), str(V / "nope.json")), "no such file"),
             "a zero-length EDL": (bad_cue(("edl",), "edl_zero.json"), "zero length"),
             "in past the file's end": (bad_cue(("cues", 0, "in"), 99.0), "past the end"),
             "fps -25": (bad_cue(("edl",), "edl_nofps.json", fps=-25), "out of range"),
             "at.frames a string": (bad_cue(("cues", 0, "at"), {"cut": 2, "frames": "x"}), "`frames` must be a number")}
    for name, (c, want) in cases.items():
        f = V / f"cue_{len(name)}_{abs(hash(name)) % 10000}.json"
        f.write_text(json.dumps(c))
        q = run(None, V / "out", "--cues", str(f))
        check(q.returncode != 0 and "Traceback" not in q.stderr and want in q.stderr,
              f"input: {name}: a plain message ({q.stderr.strip().splitlines()[-1][:110] if q.stderr.strip() else 'none'!r})")
    pcases = {"plan: event a string": (lambda s_: s_["cues"][0].update(event="x"), "`event` must be a number"),
              "plan: music.in null": (lambda s_: s_["music"].update({"in": None}), "`in` must be a number"),
              "plan: fps -25": (lambda s_: s_.update(fps=-25), "out of range"),
              "plan: beats not JSON": (lambda s_: s_.update(beats=str(V / "beats_bad.json")), "not valid JSON"),
              "plan: dur 0": (lambda s_: s_.update(dur=0), "out of range")}
    for name, (mod, want) in pcases.items():
        s_ = json.loads(json.dumps(spec))
        mod(s_)
        f = V / f"plan_{abs(hash(name)) % 10000}.json"
        f.write_text(json.dumps(s_))
        q = run(f, V / "out2")
        check(q.returncode != 0 and "Traceback" not in q.stderr and want in q.stderr,
              f"input: {name}: a plain message ({q.stderr.strip().splitlines()[-1][:110] if q.stderr.strip() else 'none'!r})")
    many = bad_cue(("cues", 0, "in"), "x")
    many["music"]["gain_db"] = "loud"
    many["cues"][0]["kind"] = "bang"
    (V / "many.json").write_text(json.dumps(many))
    q = run(None, V / "out", "--cues", str(V / "many.json"))
    check(q.returncode != 0 and "Traceback" not in q.stderr and all(w in q.stderr for w in ("`in` must", "`gain_db` must", "`kind` must")),
          "input: three problems in one file come back together in one message")
    nb = json.loads(json.dumps(spec))
    nb.pop("beats")
    SP.validate_spec(nb, "test")
    check(any("no beats file" in n for n in nb.get("notes", [])), f"input: no beats file is said in the plan's notes ({nb.get('notes')})")

    # ── a song that starts late: no lift against silence, no drop-out over it ──────────────────────────────────────
    sl = OUT / "song_late.wav"
    sx2 = SP.decode(song)
    k3 = int(3.0 * SR)
    SP.write_wav(sl, np.vstack([np.zeros((k3, 2)), sx2[int(0.5 * SR):]])[: len(sx2)])          # its first kick at 3.0 s
    p, lr = run_spec("late_song", {**spec, "music": {**spec["music"], "file": str(sl)},
                                   "cues": [{"id": "boom@3", "kind": "boom", "file": fx["boom"], "event": 3.0 + D, "big": True}]})
    lb = (lr["cues"] or [{}])[0]
    check(p.returncode == 0 and lb.get("song_own_lift_db") is None and not lb.get("dropout")
          and any("silent before it" in n for n in lb.get("notes", [])),
          f"late song: a boom on its first note gets no lift against silence ({lb.get('song_own_lift_db')}) and no drop-out "
          f"over it ({lb.get('dropout')})")

    # ── an apostrophe in the output folder: the A/B's concat list ──────────────────────────────────────────────────
    Q = OUT / "it's here"
    Q.mkdir(exist_ok=True)
    for nm in ("a", "b"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:s=64x64:r=25:d=0.2", "-c:v", "libx264",
                        str(Q / f"{nm}.mp4")], check=True)
    (Q / "list.txt").write_text(SP.concat_list([Q / "a.mp4", Q / "b.mp4"]))
    q = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(Q / "list.txt"), "-c", "copy",
                        str(Q / "v.mp4")], capture_output=True, text=True)
    check(q.returncode == 0 and (Q / "v.mp4").exists(), f"A/B: the concat list works in a folder with an apostrophe ({q.stderr.strip()[:80]})")

    # ── ig-audio ────────────────────────────────────────────────────────────────────────────────────────────────
    p, ig = run_spec("ig", {**spec, "music": {**spec["music"], "mode": "ig-audio"}})
    igc = {r["id"]: r for r in ig["cues"]}
    check(p.returncode == 0 and not igc["boom@6"].get("dropout") and any("ig-audio" in n for n in igc["boom@6"]["notes"]),
          "ig-audio: no drop-out, and the plan says why")
    print(f"\n{len(FAILS)} FAIL" if FAILS else "\nALL PASS", f"· fps {RAW_FPS}")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
