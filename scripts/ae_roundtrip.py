#!/usr/bin/env python3
"""After Effects round-trip for finishing shots that Premiere can't do well.

For each shot in a jobs file it:
  0. if the source carries a rotation flag (the director's phone clips are stored landscape with a −90° flag), first
     writes an upright ProRes HQ trim of in_s−0.5 … out_s+0.5 s to projects/<reel>/renders/ae_src/ and uses that:
     After Effects ignores the flag, so the shot would come in sideways (goddess round 10),
  1. builds a fresh AE project via scripts/ae_bridge.py (import source, comp at the job's size — 1080x1920, or the
     camera's 2160x3840 so Premiere's framing and pushes carry over — at the reel's fps, source in-point at comp 0,
     optional rotation/fill),
  2. applies the ops in order,
  3. saves projects/<reel>/renders/ae/<name>.aep and renders <name>.mov headlessly with aerender
     (default output module "High Quality" = ProRes 422; pass --om for another template),
  4. checks that output frame 0 matches the source at the in-point (frame_match in the log),
     writes <name>_compare.png (source vs AE output, same moment) for checking by eye, and logs
     everything to projects/<reel>/analysis/ae_log.json.
The reel session then imports the .mov in Premiere and swaps it in for the original clip.

Jobs file (projects/<reel>/analysis/ae_jobs.json):
{
  "reel": "my-reel", "fps": 25, "width": 1080, "height": 1920,
  "shots": [
    {"name": "s01_C027", "source": "projects/my-reel/raw/b-roll/A001_10150436_C027.mov",
     "in_s": 2.0, "out_s": 4.5, "rotate": 0, "fill": true,
     "ops": [{"op": "denoise"},
             {"op": "timewarp", "speed": 50},
             {"op": "time_remap", "points": [[0, 0], [0.6, 1.5], [2.0, 2.0]], "ease": 75},
             {"op": "glow", "threshold": 80, "radius": 25, "intensity": 0.25},
             {"op": "grain", "intensity": 0.3}]}
  ]
}
Ops (built-in effects only; match names verified on AE 26.5 with `ae_bridge.py effects`):
  denoise     Remove Grain (VISINF Grain Removal), Viewing Mode = 4 (Final Output); "amount" (0.6),
              "passes" (2), "temporal": true adds temporal filtering. AE's defaults (1.0, 3 passes) cut
              noise 30 % on my-reel C027 but smeared texture
  timewarp    Timewarp (ADBE Timewarp), Pixel Motion, speed % (comp length = shot / speed)
  time_remap  speed ramp: points are [comp_s, source_s relative to in_s], Bezier keys with ease % (75 when left out).
              "ease": 0 writes linear keys instead: a constant speed between points (a plain retime, no ramp).
              Until v0.23 a 0 was read as "left out" and eased at 75 % (CR-20261112-could-not-go-home-diwali-v8-slowmo-and-blur)
              "blend": "pixel" turns on Pixel Motion frame blending, so the slow part of a ramp (e.g. 100 → 40 %)
              doesn't stutter on repeated frames (CR-20261108-kolkata-footage-catalogue item 4); "mix" = Frame Mix
  stabilise   NOT SUPPORTED. Added by script, Warp Stabilizer never analyses: every rendered frame
              carried a "Click Analyze to begin." banner (tested 2026-10-17). Stabilise in Premiere
              (skill Phase 5), or have the director click Analyze in AE by hand.
  glow        Glow (ADBE Glo2) on highlights: threshold % (80), radius (25), intensity (0.25)
  grain       Add Grain (VISINF Grain Implant) at a low intensity, after denoise if you want texture back

Usage:
  ./.venv/bin/python scripts/ae_roundtrip.py projects/<reel>/analysis/ae_jobs.json [--only NAME] [--om "High Quality"]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ae_bridge import run_jsx  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
AERENDER = "/Applications/Adobe After Effects 2026/aerender"

BUILD_JSX = r"""
var S = __SPEC__;
var proj = app.project;
// Safety: never discard the director's own AE work. Allowed: an empty untitled project, or a
// project this script made (saved under projects/<reel>/renders/ae/, or tagged with the marker folder).
var MARK = "__reels_studio_ae_roundtrip";
var ours = proj.file && proj.file.fsName.indexOf("/renders/ae/") >= 0;
for (var i = 1; i <= proj.numItems && !ours; i++) if (proj.item(i).name == MARK) ours = true;
if (!ours && (proj.numItems > 0 || proj.file)) {
    throw new Error("After Effects has another project open (" + (proj.file ? proj.file.fsName : "unsaved, " + proj.numItems + " items") +
                    "). Save and close it, or open a new empty project, then rerun.");
}
app.newProject();
proj = app.project;
proj.items.addFolder(MARK);
try {

var src = proj.importFile(new ImportOptions(new File(S.source)));
var timeScale = 1;   // AE time → file time (≠ 1 when a 24 fps clip is conformed to 25)
if (src.frameRate && Math.abs(src.frameRate - S.fps) > 0.01 && Math.abs(src.frameRate - S.fps) < 2) {
    timeScale = S.fps / src.frameRate;
    src.mainSource.conformFrameRate = S.fps;   // e.g. 24 → 25: frame-for-frame, like Premiere's interpretation
}
var srcDur = S.out_s - S.in_s;
var compDur = srcDur;
var tw = null, tr = null;
for (var i = 0; i < S.ops.length; i++) {
    if (S.ops[i].op == "timewarp") tw = S.ops[i];
    if (S.ops[i].op == "time_remap") tr = S.ops[i];
}
if (tw) compDur = srcDur / (tw.speed / 100);
if (tr) compDur = tr.points[tr.points.length - 1][0];
// The footage goes into a source comp that starts exactly at the shot's in-point; every op works on
// that nested comp. Retiming the footage layer directly was wrong: with layer.startTime = -in_s,
// Timewarp sampled source (t + in_s) × speed instead of in_s + t × speed (found in my-reel v7).
var srcComp = proj.items.addComp(S.name + "_src", S.width, S.height, 1, Math.max(srcDur, compDur), S.fps);
var fl = srcComp.layers.add(src);
fl.startTime = -S.in_s;             // source in-point lands at source-comp 0
try { if (fl.outPoint < srcComp.duration) fl.outPoint = srcComp.duration; } catch (e) {}  // a trimmed file can't extend; Timewarp only samples [0, srcDur] anyway
if (S.rotate) fl.property("ADBE Transform Group").property("ADBE Rotate Z").setValue(S.rotate);
if (S.fill !== false) {
    var r = fl.sourceRectAtTime(0, false);
    var sc = Math.max(S.width / r.width, S.height / r.height) * 100;
    fl.property("ADBE Transform Group").property("ADBE Scale").setValue([sc, sc]);
}
var comp = proj.items.addComp(S.name, S.width, S.height, 1, compDur, S.fps);
var layer = comp.layers.add(srcComp);   // layer time 0 = source in-point
if (layer.outPoint < compDur) layer.outPoint = compDur;

// Source moment shown at the middle of the comp (for the before/after still).
var mid = compDur / 2, srcMid = S.in_s + mid;
if (tw) srcMid = S.in_s + mid * tw.speed / 100;
if (tr) { for (var k = 1; k < tr.points.length; k++) { var a = tr.points[k - 1], b = tr.points[k];
          if (mid <= b[0]) { srcMid = S.in_s + a[1] + (b[1] - a[1]) * (mid - a[0]) / (b[0] - a[0]); break; } } }
var srcStart = S.in_s + (tr ? tr.points[0][1] : 0);   // source moment of output frame 0
var report = {name: S.name, compDur: compDur, srcMid: srcMid * timeScale, srcStart: srcStart * timeScale,
              timeScale: timeScale, applied: [], warnings: [], params: {}};
function setByName(fx, name, value) {
    for (var k = 1; k <= fx.numProperties; k++) {
        var p = fx.property(k);
        if (p.name == name) { try { p.setValue(value); return true; } catch (e) { report.warnings.push(fx.name + "." + name + ": " + e); return false; } }
    }
    report.warnings.push(fx.name + ": no property '" + name + "'");
    return false;
}
function listProps(fx) {
    var out = [];
    for (var k = 1; k <= fx.numProperties; k++) {
        var p = fx.property(k);
        var v = null; try { v = p.value; } catch (e) {}
        out.push([p.name, (typeof v == "number" || typeof v == "boolean") ? v : null]);
    }
    return out;
}
var fxGroup = layer.property("ADBE Effect Parade");
for (var i = 0; i < S.ops.length; i++) {
    var op = S.ops[i], fx = null;
    if (op.op == "denoise") {
        fx = fxGroup.addProperty("VISINF Grain Removal");
        setByName(fx, "Viewing Mode", op.viewing_mode || 4);    // 1 Preview (a small box), 2 Noise Samples, 3 Blending Matte, 4 Final Output (verified by render)
        if (op.temporal) setByName(fx, "Enable", 1);              // Temporal Filtering: steadier result on video, slower
        setByName(fx, "Noise Reduction", op.amount !== undefined ? op.amount : 0.6);   // AE default 1.0 smeared detail on my-reel C027
        setByName(fx, "Passes", op.passes || 2);
    } else if (op.op == "timewarp") {
        fx = fxGroup.addProperty("ADBE Timewarp");
        setByName(fx, "Method", op.method || 3);               // 3 = Pixel Motion
        setByName(fx, "Speed", op.speed);
    } else if (op.op == "time_remap") {
        layer.timeRemapEnabled = true;
        var trp = layer.property("ADBE Time Remapping");
        // Add ours first, then drop AE's two default keys: removing every key hides the property
        // ("Can not set value at time … property is hidden").
        var want = {};
        for (var k = 0; k < op.points.length; k++) { trp.setValueAtTime(op.points[k][0], op.points[k][1]); want[op.points[k][0].toFixed(3)] = 1; }  // source comp starts at in_s
        for (var k = trp.numKeys; k >= 1; k--) if (!want[trp.keyTime(k).toFixed(3)]) trp.removeKey(k);
        if (op.ease === 0) {
            // "ease": 0 = linear keys. KeyframeEase takes an influence of 0.1–100, so 0 can't be an ease, and
            // `op.ease || 75` used to turn it into 75.
            for (var k = 1; k <= trp.numKeys; k++) trp.setInterpolationTypeAtKey(k, KeyframeInterpolationType.LINEAR);
        } else {
            var ease = new KeyframeEase(0, op.ease || 75);
            for (var k = 1; k <= trp.numKeys; k++) {
                trp.setInterpolationTypeAtKey(k, KeyframeInterpolationType.BEZIER);
                trp.setTemporalEaseAtKey(k, [ease], [ease]);
            }
        }
        report.params.time_remap_keys = op.ease === 0 ? "linear" : "bezier, ease " + (op.ease || 75) + " %";
        layer.outPoint = compDur;
        if (op.blend == "pixel" || op.blend == "mix") {
            // The remap samples the nested source comp at in-between times, so the blending has to be on the
            // footage layer inside it; on the outer precomp layer alone it rendered identical repeats.
            var fbt = op.blend == "pixel" ? FrameBlendingType.PIXEL_MOTION : FrameBlendingType.FRAME_MIX;
            fl.frameBlendingType = fbt; srcComp.frameBlending = true;
            layer.frameBlendingType = fbt; comp.frameBlending = true;
            report.params.time_remap_blend = op.blend;
        }
        report.applied.push("time_remap");
        continue;
    } else if (op.op == "stabilise") {
        throw new Error("stabilise isn't supported by script: Warp Stabilizer never analyses and renders a 'Click Analyze to begin.' banner. Stabilise in Premiere instead (skill Phase 5).");
    } else if (op.op == "glow") {
        fx = fxGroup.addProperty("ADBE Glo2");
        // 80 / 25 / 0.25: 70 / 0.5 clipped 21–54 % of pixels on ungraded night shots (my-reel v7)
        setByName(fx, "Glow Threshold", op.threshold !== undefined ? op.threshold : 80);
        setByName(fx, "Glow Radius", op.radius !== undefined ? op.radius : 25);
        setByName(fx, "Glow Intensity", op.intensity !== undefined ? op.intensity : 0.25);
    } else if (op.op == "grain") {
        fx = fxGroup.addProperty("VISINF Grain Implant");
        if (op.intensity !== undefined) setByName(fx, "Intensity", op.intensity);
    } else {
        report.warnings.push("unknown op " + op.op);
        continue;
    }
    report.applied.push(op.op);
    report.params[op.op] = listProps(fx);   // read back, so the log shows what AE actually holds
}
return report;
} catch (e) {
    proj.close(CloseOptions.DO_NOT_SAVE_CHANGES);   // don't leave a half-built project blocking the next run
    throw e;
}
"""

SAVE_JSX = r"""
var S = __SPEC__;
var comp = null;
for (var i = 1; i <= app.project.numItems; i++) if (app.project.item(i) instanceof CompItem && app.project.item(i).name == S.name) comp = app.project.item(i);
if (!comp) throw new Error("comp " + S.name + " not found");
app.project.save(new File(S.aep));
return {saved: S.aep};
"""


def jsx(template: str, spec: dict) -> str:
    return template.replace("__SPEC__", json.dumps(spec))


def rotate_vf(rotate: float) -> str:
    """ffmpeg filter matching the job's extra rotation (AE Rotate Z, clockwise), so source and output compare like for like."""
    r = int(round(rotate or 0)) % 360
    return {0: "", 90: "transpose=1,", 180: "hflip,vflip,", 270: "transpose=2,"}.get(r, "")


def compare_still(source: Path, src_mid: float, out_mov: Path, png: Path, comp_dur: float, rotate: float = 0) -> None:
    """Source vs AE render at the same moment (middle of the shot, mapped through any retime), side by side."""
    mid = comp_dur / 2
    tmp_a, tmp_b = png.with_suffix(".a.png"), png.with_suffix(".b.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(src_mid), "-i", str(source), "-frames:v", "1",
                    "-vf", rotate_vf(rotate) + "scale=540:960:force_original_aspect_ratio=increase,crop=540:960", str(tmp_a)], check=False)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(mid), "-i", str(out_mov), "-frames:v", "1",
                    "-vf", "scale=540:960", str(tmp_b)], check=False)
    if tmp_a.exists() and tmp_b.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp_a), "-i", str(tmp_b), "-filter_complex", "hstack",
                        str(png)], check=False)
    for t in (tmp_a, tmp_b):
        t.unlink(missing_ok=True)


def frame_match(source: Path, src_t: float, out_mov: Path, rotate: float = 0) -> dict:
    """Is output frame 0 the source frame at src_t? Compares it with source frames around src_t.

    Effects (denoise, glow) change pixels, so this is relative: the nearest source moment should be
    src_t itself. A best offset ≠ 0 means the shot was retimed from the wrong place.
    """
    def grab(path: Path, t: float, rot: float = 0) -> np.ndarray | None:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t, 0):.3f}", "-i", str(path), "-frames:v", "1",
                              "-vf", rotate_vf(rot) + "scale=72:128,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
        return np.frombuffer(raw, np.uint8).astype(float) if len(raw) == 72 * 128 else None
    out0 = grab(out_mov, 0.0)
    if out0 is None:
        return {"ok": False, "error": "couldn't read output frame 0"}
    diffs = {}
    for off in (-2.0, -1.0, -0.5, -0.2, 0.0, 0.2, 0.5, 1.0, 2.0):
        f = grab(source, src_t + off, rotate)  # rotate the source like the job did (v0.4.1 falsely flagged rotate: 180 shots)
        if f is not None and src_t + off >= 0:
            diffs[off] = float(np.abs(f - out0).mean())
    best = min(diffs, key=diffs.get)
    return {"ok": best == 0.0, "expected_source_s": round(src_t, 3), "best_offset_s": best,
            "diffs": {str(k): round(v, 2) for k, v in diffs.items()}}


def rotation(path: Path) -> int:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream_side_data=rotation:stream_tags=rotate", "-of", "json", str(path)], capture_output=True, text=True).stdout
    s = (json.loads(out or "{}").get("streams") or [{}])[0]
    for sd in s.get("side_data_list", []) or []:
        if "rotation" in sd:
            return int(float(sd["rotation"]))
    return int(float((s.get("tags") or {}).get("rotate", 0)))


def upright_trim(source: Path, in_s: float, out_s: float, dest: Path, handle: float = 0.5) -> float:
    """ProRes HQ trim of source, upright (ffmpeg applies the rotation flag), with handles. Returns the trim's start in source s.
    dest's name should carry in/out, so a changed window never reuses an old trim; it's written to a temp name, then renamed."""
    t0 = max(0.0, in_s - handle)
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_name(dest.stem + ".part.mov")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.4f}", "-i", str(source), "-t", f"{out_s - t0 + handle:.4f}", "-an",
                        "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(tmp)], check=True)
        tmp.rename(dest)
    return t0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jobs", type=Path)
    ap.add_argument("--only", help="run just this shot name")
    ap.add_argument("--om", default="High Quality", help="aerender output module template (default ProRes 422)")
    args = ap.parse_args()

    jobs = json.loads(args.jobs.read_text())
    reel = jobs["reel"]
    out_dir = ROOT / "projects" / reel / "renders" / "ae"
    out_dir.mkdir(parents=True, exist_ok=True)
    log_path = ROOT / "projects" / reel / "analysis" / "ae_log.json"
    log = json.loads(log_path.read_text()) if log_path.exists() else []

    for shot in jobs["shots"]:
        if args.only and shot["name"] != args.only:
            continue
        spec = {**shot, "fps": jobs.get("fps", 25), "width": jobs.get("width", 1080), "height": jobs.get("height", 1920),
                "source": str((ROOT / shot["source"]).resolve())}
        rot = rotation(Path(spec["source"]))
        if rot:
            trim = ROOT / "projects" / reel / "renders" / "ae_src" / f"{shot['name']}_{shot['in_s']:.3f}-{shot['out_s']:.3f}_upright.mov"
            t0 = upright_trim(Path(spec["source"]), shot["in_s"], shot["out_s"], trim)
            print(f"  source has a {rot}° rotation flag: using the upright trim {trim.relative_to(ROOT)}", flush=True)
            if shot.get("rotate"):
                print(f"  ! the job also sets rotate {shot['rotate']}: the trim is already upright, so that rotates it again", flush=True)
            spec.update(source=str(trim), in_s=round(shot["in_s"] - t0, 4), out_s=round(shot["out_s"] - t0, 4))
        spec["aep"] = str(out_dir / f"{shot['name']}.aep")
        mov = out_dir / f"{shot['name']}.mov"
        print(f"▸ {shot['name']}: building in After Effects", flush=True)
        built = run_jsx(jsx(BUILD_JSX, spec), timeout_s=300)
        entry = {"name": shot["name"], "time": time.strftime("%Y-%m-%d %H:%M:%S"), "spec": shot, "build": built}
        if not built.get("ok"):
            print(f"✗ build failed: {built.get('error')}")
            log.append(entry)
            break
        rep = built["result"]
        for w in rep.get("warnings", []):
            print(f"  ! {w}")
        saved = run_jsx(jsx(SAVE_JSX, spec), timeout_s=120)
        if not saved.get("ok"):
            print(f"✗ save failed: {saved.get('error')}")
            entry["save"] = saved
            log.append(entry)
            break
        print(f"  rendering with aerender ({args.om})", flush=True)
        r = subprocess.run([AERENDER, "-project", spec["aep"], "-comp", shot["name"], "-OMtemplate", args.om,
                            "-output", str(mov)], capture_output=True, text=True)
        entry["aerender_rc"] = r.returncode
        entry["aerender_tail"] = (r.stdout + r.stderr)[-1500:]
        if r.returncode != 0 or not mov.exists():
            print(f"✗ aerender failed (rc {r.returncode}):\n{entry['aerender_tail']}")
            log.append(entry)
            break
        probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate:format=duration",
                                "-of", "json", str(mov)], capture_output=True, text=True).stdout
        entry["output"] = {"mov": str(mov.relative_to(ROOT)), "probe": json.loads(probe or "{}")}
        png = out_dir / f"{shot['name']}_compare.png"
        compare_still(Path(spec["source"]), rep["srcMid"], mov, png, rep["compDur"], shot.get("rotate", 0))
        entry["frame_match"] = fm = frame_match(Path(spec["source"]), rep["srcStart"], mov, shot.get("rotate", 0))
        if not fm.get("ok"):
            print(f"  ! FRAME MISMATCH: output frame 0 looks like source {fm.get('expected_source_s')} {fm.get('best_offset_s'):+} s, "
                  "not the in-point. Don't use this render; report it to HQ.")
        entry["compare_png"] = str(png.relative_to(ROOT)) if png.exists() else None
        log.append(entry)
        print(f"✓ {mov.relative_to(ROOT)}  · compare: {entry['compare_png']}")

    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps(log, indent=1))
    print(f"log: {log_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
