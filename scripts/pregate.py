#!/usr/bin/env python3
"""Pregate: the scripted checks that run before the LLM review gate (review-gate.md step 2). Minutes, no tokens.

In the first five reels the gate ran 59 times and failed 47, at about 200k tokens a run. Most FAILs were things a
script can see. This runs them first, and the reviewer is only called on a clean pregate:

  1. verify_render.py   the file: codec, profile, bitrate, size, fps, tags, black/frozen frames, loudness   FAIL → stop
                        (black inside a fade or end-card span is allowed)
  2. frame_scan.py      every frame: blur dips, frozen runs, luma jumps, black/white frames.
                        A flag inside a --designed span is expected ONLY if the span's type expects that flag
                        (v0.10.2: a step-print expects holds, not blur; an end card black and freeze). Any other
                        flag  FAIL → stop (look at it, then fix it, or type the span and say why in project.md)
  2b. motion_audit.py   camera shake per shot (the frame's outer ring, so a moving subject isn't counted):
                        a step-print whose held images jump > 4 px                                         FAIL → stop
                        camera jerk p95 > 6 or a jump > 8 px  → REVIEW: the reviewer must judge that shot on its
                        full-rate strip. The editor can't waive it (CR gate-missed-glitch).
  2c. quality_probe.py  per shot against the director's saved references (studio/reference-targets.json, v0.12):
                        grain/noise above the FAIL line                                                    FAIL → stop
                        (replace or re-frame the shot; --allow-noise <shot> only after the director accepts it)
                        noise over the WARN line, busy motion, flicker, repeated frames or jumps inside a shot → WARN,
                        and the shot gets a full-rate strip for the reviewer
  3. camera_fidelity.py each shot against its camera file: brightness, colour, crush, burn, framing         FAIL → stop
                        (skipped with --no-fidelity, or when the map has no camera clips)
  3b. sfx_sync.py       every sound effect found in the export's own audio (its file's waveform, GCC-PHAT): missing,
                        or more than 2 frames off its plan                                                FAIL → stop
                        weak match, level off the plan, or under the mix in every band → WARN: listen at that time.
                        Runs when the --map EDL has an `audio` list with effects, or with --sfx-cues; with earshot
                        installed it also draws sfx/sound_sheet.png (frames, events, spectrogram, loudness) for the reviewer.
                        A cue the sound plan marked `"fused": true` (sound_plan.py: a hit placed on the song's own hit)
                        is reported FUSED and counted apart: sfx_sync can't judge it, so it can't fail or warn here.
  3b2. fused_check.py   only when sfx_sync reports a FUSED cue (--sfx-cues is then sound_plan.py's cues.json, or its
                        --cues-out copy). The plan's mix without the hit (fused_ref/<id>.wav in the plan's folder,
                        named in each cue's `fused_check`, so nothing more is passed here) is taken away from the
                        export, and what is left must be the hit's own sound, on its frame, at its level and as
                        planned in its band. MISSING or OFF PLAN                                         FAIL → stop
                        CANNOT CHECK, CAN'T TELL, or a band that reads right when the sound itself couldn't be
                        checked (no reference in the plan, or its file is gone) → WARN: listen at that time.
                        A fused cue the plan carries no `fused_check` for was checked by nothing           FAIL → stop
  3c. depth_consistency.py  only for map shots with a `depth_blur` field (a blur added in post from a depth map):
                        `clip` is the blurred clip in the cut, `depth_blur` its unblurred source. A thing kept sharp
                        on blurred ground (the Men Sit Alone bench tree, CR-20261130)                       FAIL → stop
                        A region at the frame's edge → REVIEW. Every blurred shot gets a full-rate strip, and
                        depth/<shot>_map.jpg + _crops.jpg go to the reviewer.
  3d. caption_lint.py   the reel's on-screen text, when --text (the items list) or --subs is passed (v0.24.1):
                        reading rate, words a line, the safe zone when an item has a box, words and numbers
                        against --transcript, names against --names. A FAIL finding (too fast to read, inside an
                        Instagram band, a wrong number on a caption, a misspelled name)                    FAIL → stop
                        (--allow-text <item id> only for a FAIL that project.md says stands; it then reads WARN)
                        A WARN finding → WARN: the reviewer reads those lines (text/caption_lint.md).
                        Without --text or --subs the row is SKIP: pass the list whenever the reel shows captions,
                        cards or titles, or nothing has read the words on that export.
  4. render_diff.py     with --reviewed: what changed since the last version that PASSED the gate, so the review can
                        be focused. Not merely the previous export: after an unreviewed in-between version the
                        scope would miss changes (kolkata v8 → v8b missed the title). --prev is the old name.
  5. watch.py           2 fps contact sheets for the reviewer (only when 1–3 pass)
  5b. strips            every frame (the sequence's fps) of the hook (0–3 s), of every designed span and of every
                        REVIEW shot, in strips/. 2 fps sheets can't show an 8 Hz jerk; these can.
A check that crashes or leaves no output counts as a FAIL. Old outputs in -o are cleared first.

Writes into -o: shots.json (from the map, for the gate), <export>_VERIFY.md, scan.json, fidelity/, diff.json, watch/, text/
and PREGATE.md, which says PASS/FAIL and the review scope. Exit 1 on FAIL.

Usage (from the studio root):
  ./.venv/bin/python scripts/pregate.py projects/<reel>/renders/exports/<reel>_v4.mp4 \
      --map projects/<reel>/analysis/map_v4.json -o projects/<reel>/analysis/pregate_v4 \
      --fps 25 --expect 29.84 --designed 0-1.56:step-print 27.3-29.84:end-card [--window 0,505,1080,810] \
      [--reviewed projects/<reel>/renders/exports/<reel>_v3.mp4 --reviewed-map projects/<reel>/analysis/map_v3.json] \
      [--allow 01_C010] [--allow-noise 05_C044] [--exclude-band 0.72,0.82] [--look] [--profile ig-quiet|ig-silent] [--min-mbps 12] \
      [--sfx-cues projects/<reel>/analysis/sfx_cues_v4.json] \
      [--text projects/<reel>/analysis/text_items_v4.json] [--subs projects/<reel>/analysis/subtitles_v4.json] \
      [--transcript <words.json>] [--names <names.txt>] [--poem-lines] [--allow-text <item id> ...]
--designed takes typed spans in seconds of reel time, T0-T1:type. Types and the scan flags each one expects:
  fade (black, luma_jump) · end-card (black, frozen, luma_jump, blur_dip, white) · title (frozen, blur_dip, luma_jump)
  step-print (frozen; plus the hold-shift check) · flash (luma_jump, white, blur_dip) · transition (blur_dip, luma_jump)
  freeze (frozen) · slowmo (frozen: slowed footage changes less from frame to frame; a blur_dip, the smear of a bad retime, still fails)
  flicker-run (luma_jump, white, blur_dip; one per reel, never inside the hook: effects-playbook §0 and §D).
  An untyped span allows black only, and pregate says so.
--window x,y,w,h: the picture's window in the export (a 4:3 or 4:5 window), for the motion audit.
The map is camera_fidelity.py's shot map (name, start, end, clip, src_in, rate), or the EDL preview_edl.py renders;
shots without a clip are fine. A shot with a post depth blur adds "depth_blur": "<its unblurred source clip>" when `clip` is the blurred clip,
  or "depth_blur": {"blurred": "<blurred clip>", "source": "<the same clip before the blur>"} when `clip` is the camera file
  (optional "in" and "rate": seconds into the blurred clip at the shot's first frame, and its speed). For an offline preview, pass --profile ig-quiet: its audio isn't loudness-normalised.
For an _IG file with the guide music muted and a silent track on purpose (CLAUDE.md §4c), pass --profile ig-silent: verify_render.py then wants the track there and silent.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = sys.executable
sys.path.insert(0, str(HERE))
from media_info import fps_of  # noqa: E402

HOOK_END = 3.0  # seconds; a flicker run may not start before it
# Which frame_scan flags each type of designed span expects (v0.10.2). An untyped span allows black only.
SPAN_FLAGS = {
    "fade": {"black", "luma_jump"},
    "end-card": {"black", "frozen", "luma_jump", "blur_dip", "white"},
    "title": {"frozen", "blur_dip", "luma_jump"},
    "step-print": {"frozen"},
    "flash": {"luma_jump", "white", "blur_dip"},
    "transition": {"blur_dip", "luma_jump"},
    "freeze": {"frozen"},
    "slowmo": {"frozen"},  # v0.23: slowed footage changes less from frame to frame; smear (blur_dip) and jumps still fail
    "flicker-run": {"luma_jump", "white", "blur_dip"},  # v0.15: one named run per reel, after the hook
    "untyped": {"black"},
}


def run(args: list[str]) -> tuple[int, str]:
    p = subprocess.run([PY, *args], capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def last_line(txt: str) -> str:
    lines = [ln for ln in txt.splitlines() if ln.strip()]
    return lines[-1][-300:] if lines else "no output"


# What each fused_check.py verdict is to the pregate (sound-study-01, PREGATE_FUSED.md). A PRESENT whose own sound
# wasn't checked (a plan with no residual reference, or a fused_ref file that can't be read) arrives as WARN in the
# cue's own `pregate` field. The worse of the two is used, so that field can't soften a verdict.
FUSED_LINE = {"PRESENT": "PASS", "MISSING": "FAIL", "OFF PLAN": "FAIL", "CANNOT CHECK": "WARN", "CAN'T TELL": "WARN"}
WORSE = {"PASS": 0, "WARN": 1, "FAIL": 2}


def fused_row(export: Path, plan: Path, fused_ids: list[str], out: Path) -> tuple[str, str]:
    """3b2. The cues sfx_sync reported FUSED, read by fused_check.py in their own bands: (result, detail) for the row.
    FAIL when any reads MISSING or OFF PLAN, when the check didn't run, or when a fused cue has no `fused_check` in
    the plan (sfx_sync let it through, so something has to check it). WARN when any needs a listen. Otherwise PASS.
    fused_check.py finds each hit's reference files (fused_ref/, sfx/) by the paths in the plan itself."""
    rc, txt = run([str(HERE / "fused_check.py"), str(export), "--plan", str(plan), "-o", str(out)])
    fj = out / "fused_check.json"
    if rc not in (0, 1, 3) or not fj.exists():              # 0 PASS or SKIP, 1 FAIL, 3 WARN; anything else is a crash
        return "FAIL", f"didn't run: {last_line(txt)}"
    cues = json.loads(fj.read_text()).get("cues", [])
    line = {c["id"]: max(FUSED_LINE.get(c.get("verdict"), "FAIL"), c.get("pregate") if c.get("pregate") in WORSE else "FAIL",
                         key=WORSE.get) for c in cues}
    unread = [i for i in fused_ids if i not in line]
    bad = [c for c in cues if line[c["id"]] == "FAIL"]
    warn = [c for c in cues if line[c["id"]] == "WARN"]

    def said(c: dict) -> str:
        return f"{c['id']} at {c['t']:.2f} s: {c['verdict']}: {c['why']}"

    if unread or bad:
        return "FAIL", "; ".join([f"{i}: marked fused, but {plan.name} has no `fused_check` for it, so nothing checked it "
                                  "(--sfx-cues takes sound_plan.py's cues.json)" for i in unread] + [said(c) for c in bad + warn])
    if warn:
        return "WARN", "; ".join(said(c) for c in warn) + " → listen at those times (fused/FUSED_CHECK.md)"
    late = sorted({f"{c['offset_ms']:+.1f}" for c in cues if abs(c.get("offset_ms") or 0.0) >= 2.0}, key=float)
    return "PASS", (f"{len(cues)} fused hit(s) as planned in their bands ("
                    + ", ".join(f"{c['id']} {c['over_without_db']:+.1f}" for c in cues) + " dB)"
                    + (f"; the export's sound sits {' to '.join(late[::max(1, len(late) - 1)])} ms off the plan's time base "
                       "(lined up before reading)" if late else ""))


def text_row(items: Path | None, subs: Path | None, transcript: Path | None, names: Path | None, poem_lines: bool,
             allow: list[str], fps: float, out: Path) -> tuple[str, str]:
    """3d. The reel's on-screen text, read by caption_lint.py: (result, detail) for the row. FAIL when the check didn't
    run, or a finding is a FAIL on an item --allow-text doesn't name. WARN when findings are left to read: a WARN
    finding, a FAIL that --allow-text lets stand, or an --allow-text id that has no FAIL (a stale allowance would
    hide the next one). Otherwise PASS. The safe zone is only checked on items that carry a box."""
    args = [str(HERE / "caption_lint.py")] + ([str(items)] if items else [])
    if subs:
        args += ["--subs", str(subs), "--fps", f"{fps:g}"]
    if transcript:
        args += ["--transcript", str(transcript)]
    if names:
        args += ["--names", str(names)]
    if poem_lines:
        args.append("--poem-lines")
    rc, txt = run(args + ["-o", str(out)])
    cj = out / "caption_lint.json"
    if rc not in (0, 1) or not cj.exists():                 # 0 PASS or WARN, 1 FAIL; 2 is "couldn't run"
        return "FAIL", f"didn't run: {last_line(txt)}"
    rep = json.loads(cj.read_text())
    finds = rep.get("findings", [])
    bad = [r for r in finds if r["severity"] == "FAIL" and r["id"] not in allow]
    stand = [r for r in finds if r["severity"] == "FAIL" and r["id"] in allow]
    warn = [r for r in finds if r["severity"] != "FAIL"]
    stale = sorted(set(allow) - {r["id"] for r in stand})

    def some(rs: list[dict], n: int) -> str:
        said = [f"{r['id']} at {r['time']} s: {r['check']}: {r['what']}".replace("|", "/") for r in rs[:n]]
        return "; ".join(said) + (f"; and {len(rs) - n} more" if len(rs) > n else "")

    notes = len(rep.get("not_compared", []))
    tail = (f"; {notes} note(s) on what wasn't checked" if notes else "") + " (text/caption_lint.md)"
    if bad:
        return "FAIL", some(bad, 6) + (f"; plus {len(stand)} allowed and {len(warn)} WARN" if stand or warn else "") + tail
    parts = []
    if stand:
        parts.append(f"{len(stand)} FAIL allowed by --allow-text: " + some(stand, 4))
    if warn:
        by: dict[str, int] = {}
        for r in warn:
            by[r["check"]] = by.get(r["check"], 0) + 1
        parts.append(f"{len(warn)} WARN (" + ", ".join(f"{k} {v}" for k, v in sorted(by.items())) + "): " + some(warn, 4))
    if stale:
        parts.append("--allow-text names " + ", ".join(stale) + ", which has no FAIL: drop it")
    if parts:
        return "WARN", "; ".join(parts) + " → the reviewer reads those lines" + tail
    return "PASS", f"{rep.get('items', 0)} text item(s) read, no finding" + tail


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("export", type=Path)
    ap.add_argument("--map", type=Path, required=True)
    ap.add_argument("-o", "--out", type=Path, required=True)
    ap.add_argument("--reviewed", "--prev", dest="prev", type=Path,
                    help="the last export that PASSED the review gate (not just the previous export)")
    ap.add_argument("--reviewed-map", "--prev-map", dest="prev_map", type=Path,
                    help="that version's map, to tell a moved cut from a changed shot")
    ap.add_argument("--fps", type=float)
    ap.add_argument("--expect", type=float, help="expected duration, s")
    ap.add_argument("--profile", choices=["mix", "ig-quiet", "ig-silent"], default="mix",
                    help="verify_render.py's audio profile: ig-quiet for a preview or a no-music file with sound on it, "
                         "ig-silent for an _IG file with the guide music muted (a silent track on purpose)")
    ap.add_argument("--min-mbps", type=float, default=12.0)
    ap.add_argument("--designed", nargs="*", default=[], metavar="T0-T1:type",
                    help="typed spans (s) where some scan flags are intended: fade, end-card, title, step-print, flash, transition, freeze, "
                         "slowmo, flicker-run")
    ap.add_argument("--window", help="x,y,w,h of the picture in the export, for the motion audit (default the whole frame)")
    ap.add_argument("--allow", nargs="*", default=[], help="shots whose fidelity FAILs are deliberate (in the brief)")
    ap.add_argument("--allow-noise", nargs="*", default=[], help="shots whose grain/noise FAIL the director accepted "
                    "(quality_probe --allow; note it in project.md)")
    ap.add_argument("--exclude-band", action="append", default=[], metavar="Y0,Y1")
    ap.add_argument("--look", action="store_true", help="a creative look is on (camera_fidelity --look)")
    ap.add_argument("--no-fidelity", action="store_true")
    ap.add_argument("--sfx-cues", type=Path, help="the sound effects as placed, when the --map has no EDL audio list: "
                                                    "[{id, file, start, in, dur, gain_db}] (sfx_sync.py), or sound_plan.py's cues.json as it is")
    ap.add_argument("--text", type=Path, help="the reel's on-screen text for caption_lint.py: a JSON list of items "
                                               "[{id, kind, text, start, end, box}] (captions, cards, titles)")
    ap.add_argument("--subs", type=Path, help="a subtitles file for caption_lint.py (frame cards or blocks), with or without --text")
    ap.add_argument("--transcript", type=Path, help="word-level transcript: caption_lint.py compares words and numbers with the speech")
    ap.add_argument("--names", type=Path, help="names and terms, one a line: caption_lint.py catches a misspelled one")
    ap.add_argument("--poem-lines", action="store_true", help="a poem, a letter or slow narration: one subtitle line of 3-8 words")
    ap.add_argument("--allow-text", nargs="*", default=[], metavar="ID",
                    help="text items whose caption_lint FAIL stands on purpose (say why in project.md); each then reads WARN")
    a = ap.parse_args()
    if (a.transcript or a.names or a.poem_lines or a.allow_text) and not (a.text or a.subs):
        sys.exit("--transcript, --names, --poem-lines and --allow-text go with --text or --subs")

    if not a.export.exists():
        sys.exit(f"No export {a.export}")
    out = a.out
    out.mkdir(parents=True, exist_ok=True)
    for old in ("scan.json", "diff.json", "PREGATE.md", "shots.json", "motion.json", "strips.json", "quality.json", "QUALITY.md"):
        (out / old).unlink(missing_ok=True)
    for old in ("fidelity", "watch", "strips", "sfx", "depth", "fused", "text"):
        shutil.rmtree(out / old, ignore_errors=True)
    smap = json.loads(a.map.read_text())
    smap = smap["shots"] if isinstance(smap, dict) else smap         # an EDL (preview_edl.py) or a plain map
    shots = [[s["name"], s["start"], s["end"]] if isinstance(s, dict) else list(s) for s in smap]
    (out / "shots.json").write_text(json.dumps(shots, indent=1))
    designed, untyped = [], []
    for span in a.designed:
        times, _, kind = span.partition(":")
        t0, t1 = (float(x) for x in times.split("-"))
        kind = kind.strip().lower() or "untyped"
        if kind not in SPAN_FLAGS:
            sys.exit(f"--designed {span}: unknown type {kind!r} (types: {', '.join(k for k in SPAN_FLAGS if k != 'untyped')})")
        if kind == "untyped":
            untyped.append(span)
        designed.append((t0, t1, kind))
    runs = [(t0, t1) for t0, t1, kind in designed if kind == "flicker-run"]
    if len(runs) > 1:
        sys.exit(f"--designed: {len(runs)} flicker-run spans; a reel gets at most one (effects-playbook §0)")
    if runs and runs[0][0] < HOOK_END:
        sys.exit(f"--designed: the flicker-run starts at {runs[0][0]:g} s, inside the hook (0–{HOOK_END:g} s); effects-playbook §0")
    black_ok = [f"{t0:g}-{t1:g}" for t0, t1, kind in designed if "black" in SPAN_FLAGS[kind]]
    seq_fps = a.fps or fps_of(a.export)
    rows: list[tuple[str, str, str]] = []
    hard_fail = False

    # 1. the file
    args = [str(HERE / "verify_render.py"), str(a.export), "--profile", a.profile, "--min-mbps", str(a.min_mbps), "--out", str(out)]
    if black_ok:
        args += ["--allow-black", *black_ok]
    if a.fps:
        args += ["--fps", str(a.fps)]
    if a.expect:
        args += ["--expect", str(a.expect)]
    rc, txt = run(args)
    fails = [ln.strip() for ln in txt.splitlines() if ln.startswith("FAIL")]
    rows.append(("FAIL" if rc else "PASS", "verify_render", "; ".join(fails) or (last_line(txt) if rc else "all file checks pass")))
    hard_fail |= rc != 0

    # 2. every frame
    rc, txt = run([str(HERE / "frame_scan.py"), str(a.export), "-o", str(out / "scan.json"), "--shots", str(out / "shots.json")])
    if rc or not (out / "scan.json").exists():
        rows.append(("FAIL", "frame_scan", f"didn't run: {last_line(txt)}"))
        hard_fail = True
    else:
        flags = json.loads((out / "scan.json").read_text())["flags"]
        def expected(f):
            return any(t0 - 0.05 <= f["t0"] and f["t1"] <= t1 + 0.05 and f["type"] in SPAN_FLAGS[kind] for t0, t1, kind in designed)
        loose = [f for f in flags if not expected(f)]
        detail = "; ".join(f"{f['type']} {f['shot']} {f['t0']}–{f['t1']} s ({f['value']})" for f in loose)
        if loose and untyped:
            detail += f" · untyped span(s) {', '.join(untyped)} allow black only: give each a type (fade, end-card, …)"
        rows.append(("FAIL" if loose else "PASS", "frame_scan",
                     detail or f"{len(flags)} flag(s), each one expected by its span's type"))
        hard_fail |= bool(loose)

    # 2b. camera motion: step-print holds (FAIL) and shake over the limits (REVIEW, on full-rate strips)
    review_shots: list[tuple[str, float, float]] = []
    args = [str(HERE / "motion_audit.py"), str(a.export), "--shots", str(out / "shots.json"), "-o", str(out / "motion.json"),
            "--fps", f"{seq_fps:g}"]
    steps = [f"{t0:g}-{t1:g}" for t0, t1, kind in designed if kind == "step-print"]
    if steps:
        args += ["--step-print", *steps]
    if a.window:
        args += ["--window", a.window]
    rc, txt = run(args)
    if not (out / "motion.json").exists():
        rows.append(("FAIL", "motion_audit", f"didn't run: {last_line(txt)}"))
        hard_fail = True
    else:
        mo = json.loads((out / "motion.json").read_text())["shots"]
        bad = [m for m in mo if m["verdict"] == "FAIL"]
        review_shots = [(m["shot"], m["t"][0], m["t"][1]) for m in mo if m["verdict"] == "REVIEW"]
        if bad:
            rows.append(("FAIL", "motion_audit", "; ".join(f"{m['shot']}: {m['why']}" for m in bad)))
        rows.append(("REVIEW" if review_shots else "PASS", "motion_audit",
                     ("; ".join(f"{m['shot']}: {m['why']}" for m in mo if m["verdict"] == "REVIEW")
                      + " → the reviewer judges these on strips/ (not waivable)") if review_shots
                     else f"{len(mo)} shots within the motion limits" + (f", {len(steps)} step-print(s) steady" if steps else "")))
        hard_fail |= bool(bad)

    # 2c. picture quality against the director's references: grain FAILs, the rest WARN with a strip
    quality_shots: list[tuple[str, float, float]] = []
    args = [str(HERE / "quality_probe.py"), str(a.export), "--shots", str(out / "shots.json"), "-o", str(out / "quality.json")]
    if designed:
        args += ["--designed", *[f"{t0:g}-{t1:g}" for t0, t1, _ in designed]]
    if a.allow_noise:
        args += ["--allow", *a.allow_noise]
    if a.window:
        args += ["--window", a.window]
    rc, txt = run(args)
    if not (out / "quality.json").exists():
        rows.append(("FAIL", "quality_probe", f"didn't run: {last_line(txt)}"))
        hard_fail = True
    else:
        q = json.loads((out / "quality.json").read_text())
        bad = [x for x in q["shots"] if x["verdict"] == "FAIL"]
        warn = [x for x in q["shots"] if x["verdict"] == "WARN"]
        quality_shots = [(x["shot"], float(x["t"][0]), float(x["t"][1])) for x in warn]
        head = f"noise {q['reel_temporal_noise']} · motion {q['reel_motion']} (references {q['targets']['temporal_noise']} · {q['targets']['motion']})"
        if bad:
            rows.append(("FAIL", "quality_probe", head + "; " + "; ".join(f"{x['shot']}: {x['why']}" for x in bad)))
        if warn:
            rows.append(("WARN", "quality_probe", head + "; " + "; ".join(f"{x['shot']}: {x['why']}" for x in warn)
                         + " → strips for the reviewer; see QUALITY.md"))
        elif not bad:
            rows.append(("PASS", "quality_probe", head + f"; {len(q['shots'])} shots within the reference targets"))
        hard_fail |= bool(bad)

    # 3. against the camera
    has_clips = any(isinstance(s, dict) and s.get("clip") for s in smap)
    if a.no_fidelity or not has_clips:
        rows.append(("SKIP", "camera_fidelity", "--no-fidelity" if a.no_fidelity else "no camera clips in the map"))
    else:
        args = [str(HERE / "camera_fidelity.py"), str(a.export), "--map", str(a.map), "-o", str(out / "fidelity")]
        if a.allow:
            args += ["--allow", *a.allow]
        if a.look:
            args.append("--look")
        for band in a.exclude_band:
            args += ["--exclude-band", band]
        rc, txt = run(args)
        fj = out / "fidelity" / "fidelity.json"
        if not fj.exists():
            rows.append(("FAIL", "camera_fidelity", f"didn't run: {last_line(txt)}"))
            hard_fail = True
        else:
            rep = json.loads(fj.read_text())
            bad = [n for n, v in rep["shots"].items() if v.get("verdict") == "FAIL"]
            allowed = [n for n, v in rep["shots"].items() if v.get("verdict") == "ALLOWED"]
            detail = ("FAIL on " + ", ".join(bad)) if bad else "every shot within the camera bands"
            if allowed:
                detail += f" (allowed: {', '.join(allowed)})"
            rows.append(("FAIL" if bad or rc else "PASS", "camera_fidelity", detail + "; see fidelity/FIDELITY.md for WARNs"))
            hard_fail |= bool(bad) or rc != 0

    # 3c. a depth blur added in post: would one lens at one focus explain it? (CR-20261130)
    depth_shots: list[tuple[str, float, float]] = []
    def depth_pair(s: dict) -> tuple[str, str, float, float] | None:
        """(blurred clip, its unblurred source, seconds into the blurred clip, its rate), or None when it can't be read."""
        d = s.get("depth_blur")
        if isinstance(d, dict) and d.get("blurred") and d.get("source"):     # `clip` stays the camera file
            return str(d["blurred"]), str(d["source"]), float(d.get("in") or 0.0), float(d.get("rate") or 1.0)
        if isinstance(d, str) and s.get("clip"):                             # `clip` is the blurred clip in the cut
            return str(s["clip"]), d, float(s.get("src_in") or 0.0), float(s.get("rate") or 1.0)
        return None

    def depth_line(txt: str) -> str:
        lines = [ln for ln in txt.splitlines() if ln.strip()]
        return lines[-1].removeprefix("depth_consistency: ")[:420] if lines else "no output"

    blurred = [s for s in smap if isinstance(s, dict) and s.get("depth_blur")]
    if blurred:
        (out / "depth").mkdir(exist_ok=True)
        bad, review, broken = [], [], []
        for s in blurred:
            name, t0, t1 = str(s["name"]), float(s["start"]), float(s["end"])
            pair = depth_pair(s)
            if pair is None:
                broken.append(f'{name}: `depth_blur` must be the unblurred source (with `clip` the blurred clip), '
                              'or {"blurred": …, "source": …}')
                continue
            b_clip, b_src, src_in, b_rate = pair
            dj = out / "depth" / f"{name}.json"
            rc, txt = run([str(HERE / "depth_consistency.py"), b_clip, "--source", b_src, "-o", str(dj),
                           "--span", f"{src_in:g}", f"{src_in + (t1 - t0) * b_rate:g}"])
            depth_shots.append((name, t0, t1))
            if rc not in (0, 1) or not dj.exists():
                broken.append(f"{name}: {depth_line(txt)}")
            elif rc == 1:
                bad.append(f"{name}: {depth_line(txt)}")
            elif json.loads(dj.read_text()).get("verdict") == "REVIEW":
                review.append(f"{name}: {depth_line(txt)}")
        if broken:
            rows.append(("FAIL", "depth_consistency", "didn't run: " + "; ".join(broken)))
        if bad:
            rows.append(("FAIL", "depth_consistency", "; ".join(bad) + " → see depth/*_map.jpg and *_crops.jpg"))
        if review:
            rows.append(("REVIEW", "depth_consistency", "; ".join(review) + " → the reviewer judges these on depth/*_crops.jpg"))
        if not (broken or bad or review):
            rows.append(("PASS", "depth_consistency", f"{len(blurred)} blurred shot(s): no thing kept sharper than the ground it stands on; "
                         "the reviewer still checks depth/*_map.jpg (things wrongly blurred aren't measured)"))
        hard_fail |= bool(bad or broken)

    # 3b. the sound effects, in the export's own audio
    sfx_args = None
    if a.sfx_cues:
        sfx_args = ["--cues", str(a.sfx_cues)]
    elif isinstance(json.loads(a.map.read_text()), dict) and json.loads(a.map.read_text()).get("audio"):
        sfx_args = ["--edl", str(a.map)]
    if sfx_args is None:
        rows.append(("SKIP", "sfx_sync", "no sound-effect list (an EDL --map with `audio`, or --sfx-cues)"))
    else:
        rc, txt = run([str(HERE / "sfx_sync.py"), str(a.export), *sfx_args, "-o", str(out / "sfx"), "--fps", f"{seq_fps:g}",
                       "--sheet"])
        sj = out / "sfx" / "sfx_sync.json"
        if not (out / "sfx" / "SFX_SYNC.md").exists():
            rows.append(("FAIL", "sfx_sync", f"didn't run: {last_line(txt)}"))
            hard_fail = True
        elif not sj.exists():
            rows.append(("SKIP", "sfx_sync", "the list has no sound effects (music and guides are skipped)"))
        else:
            rep = json.loads(sj.read_text())
            bad = [x for x in rep["sounds"] if x["verdict"] == "FAIL"]
            warn = [x for x in rep["sounds"] if x["verdict"] == "WARN"]
            fused = [x for x in rep["sounds"] if x["verdict"] == "FUSED"]   # on the song's own hit: fused_check.py judges
            detail = "; ".join(f"{x['id']}: {x['why']}" for x in bad + warn) or \
                f"{len(rep['sounds']) - len(fused)} effect(s) found, each within 2 frames of its plan"
            rows.append(("FAIL" if bad else "WARN" if warn else "PASS", "sfx_sync",
                         detail + (" → listen at those times (sfx/SFX_SYNC.md)" if warn and not bad else "")
                         + (f"; {len(fused)} fused (see fused_check)" if fused else "")))
            hard_fail |= bool(bad)
            if fused:                                                        # 3b2. their level in their own bands
                result, detail = fused_row(a.export, a.sfx_cues or a.map, [x["id"] for x in fused], out / "fused")
                rows.append((result, "fused_check", detail))
                hard_fail |= result == "FAIL"

    # 3d. the words on screen
    if not (a.text or a.subs):
        rows.append(("SKIP", "caption_lint", "no text list: pass --text or --subs when the reel shows captions, cards or titles"))
    else:
        result, detail = text_row(a.text, a.subs, a.transcript, a.names, a.poem_lines, a.allow_text, seq_fps, out / "text")
        rows.append((result, "caption_lint", detail))
        hard_fail |= result == "FAIL"

    # 4. what changed
    scope = "full review (first review of this cut)"
    changed: list[str] = []
    if a.prev:
        if not a.prev_map:
            rows.append(("INFO", "render_diff", "no --reviewed-map, so a moved cut can't be ruled out: full review"))
        args = [str(HERE / "render_diff.py"), str(a.prev), str(a.export), "-o", str(out / "diff.json"), "--shots", str(a.map)]
        if a.prev_map:
            args += ["--prev-shots", str(a.prev_map)]
        rc, txt = run(args)
        if rc or not (out / "diff.json").exists():
            rows.append(("FAIL", "render_diff", f"didn't run: {last_line(txt)}"))
            hard_fail = True
        else:
            d = json.loads((out / "diff.json").read_text())
            scope, changed = d["scope"], d["changed_shots"]
            spans = ", ".join(f"{s['t0']}–{s['t1']} s" for s in d["changed_spans"])
            what = spans or ("different length" if d["frames"][0] != d["frames"][1] else "no picture change")
            rows.append(("INFO", "render_diff", f"{d['structure']} structure, audio {'identical' if d['audio_identical'] else 'changed'}; {what}"))

    # 5. sheets for the reviewer
    if not hard_fail:
        rc, txt = run([str(HERE / "watch.py"), str(a.export), "-o", str(out / "watch"), "--fps", "2", "--shots", str(out / "shots.json")])
        rows.append(("PASS" if rc == 0 else "FAIL", "watch", "contact sheets in watch/" if rc == 0 else last_line(txt)))
        hard_fail |= rc != 0
        # 5b. every frame where 2 fps can't see: the hook, the designed spans, the REVIEW shots
        dur = max(float(s[2]) for s in shots) if shots else 3.0
        spans = [["hook_0-3s", 0.0, min(3.0, dur)]] + [[f"designed_{kind}_{t0:g}-{t1:g}", t0, t1] for t0, t1, kind in designed] \
            + [[f"review_{n}", t0, t1] for n, t0, t1 in review_shots] \
            + [[f"quality_{n}", t0, t1] for n, t0, t1 in quality_shots if n not in {r[0] for r in review_shots}] \
            + [[f"depth_{n}", t0, t1] for n, t0, t1 in depth_shots
               if n not in {r[0] for r in review_shots} | {q[0] for q in quality_shots}]
        (out / "strips.json").write_text(json.dumps(spans, indent=1))
        rc, txt = run([str(HERE / "watch.py"), str(a.export), "-o", str(out / "strips"), "--fps", f"{seq_fps:g}",
                       "--shots", str(out / "strips.json"), "--per-sheet", "40", "--cols", "8", "--tile", "216"]
                      + (["--crop", a.window] if a.window else []))
        rows.append(("PASS" if rc == 0 else "FAIL", "strips", f"{len(spans)} full-rate strip(s) in strips/ ({seq_fps:g} fps)"
                     if rc == 0 else last_line(txt)))
        hard_fail |= rc != 0

    verdict = "FAIL" if hard_fail else "PASS"
    if not hard_fail and review_shots:
        scope += f"; full-rate verdicts needed on {len(review_shots)} REVIEW shot(s)"
    if not hard_fail and depth_shots:
        scope += f"; depth-and-focus verdicts needed on {len(depth_shots)} blurred shot(s)"
    md = [f"# Pregate: {a.export.name}", "", f"**{verdict}**" + ("" if hard_fail else f" · review scope: **{scope}**"
          + (f" ({', '.join(changed)})" if changed and scope.startswith("focused") else "")), "",
          "| Check | Result | Detail |", "|---|---|---|"]
    md += [f"| {c} | {r} | {d} |" for r, c, d in rows]
    md += ["", "Fix every FAIL before calling the reviewer. On PASS, give the reviewer this folder: `shots.json`, `scan.json`, "
           "`motion.json`, `QUALITY.md`, `watch/index.md`, **`strips/index.md` (every frame of the hook, the designed spans and the REVIEW "
           "shots: the reviewer must give each a verdict)**, `fidelity/FIDELITY.md` + `fidelity/fidelity_sheet.jpg`, and "
           "`diff.json` for a focused review, plus `sfx/SFX_SYNC.md` and `sfx/sound_sheet.png` when the reel has sound effects, and `depth/*_map.jpg` + "
           "`depth/*_crops.jpg` when a shot has a post depth blur (the reviewer gives each a same-distance-same-softness verdict)."]
    if any(c == "fused_check" for _, c, _ in rows):
        md += ["", "Some effects sit on the song's own hit (fused). sfx_sync can't find those, so `fused/FUSED_CHECK.md` reads each "
               "one's level in its own band: it goes to the reviewer with `sfx/SFX_SYNC.md`, and a WARN there is a time to listen at."]
    if any(c == "caption_lint" and r != "SKIP" for r, c, _ in rows):
        md += ["", "The reel's on-screen text was read by `caption_lint.py`: `text/caption_lint.md` goes to the reviewer. A WARN there "
               "is a line to read on the sheets, and its last section lists what it couldn't check (no box, no transcript, no names file)."]
    (out / "PREGATE.md").write_text("\n".join(md) + "\n")
    for r, c, d in rows:
        print(f"{r:5s} {c:16s} {d}")
    print(f"\n{verdict} · {out / 'PREGATE.md'}" + ("" if hard_fail else f" · {scope}"))
    sys.exit(1 if hard_fail else 0)


if __name__ == "__main__":
    main()
