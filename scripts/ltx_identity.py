#!/usr/bin/env python3
"""A photo of real people brought to life, on this Mac (studio v0.25.0; a brief option, motion-and-ai.md §3).

LTX-2.3 animates the photo while an edge control clip, made from the photo itself, and Lightricks' Union
Control adapter hold every outline in place, so the faces stay the people in the photo. A camera move is
built into the control clip, never asked for in the prompt. Expect faces that come alive (a smile, a laugh,
a blink), not actions: hands and bodies stay where the photo has them.

Everything is local: nothing is uploaded or downloaded, and nothing is spent. It needs the LTX install of
studio/reviews/ltx-2.3-local-test-2026-11-23.md and the adapter of studio/reviews/ltx-cinema-repos-2026-12-05.md
(§5, §6), and it says what is missing. Premiere must be closed for `run`: ask the director to quit it.

  control   the photo -> first.png, plate.mp4 (the photo with the move, no AI), control.mp4 (its edges)
  run       control folder + prompt -> a silent clip and a .json sidecar with the "AI-generated" label
  check     the clip against the plate: face match, brightness, motion, edge hold, and a sheet of 100 % crops

Usage (from the studio root):
  ./.venv/bin/python scripts/ltx_identity.py control --photo <photo> -o <folder> [--turn 6] [--size 1280x704]
  ./.venv/bin/python scripts/ltx_identity.py run --dir <folder> --prompt "<what the photo shows, small life>" [--seed 7] [--dry-run]
  ./.venv/bin/python scripts/ltx_identity.py check --dir <folder> --boxes "left:110,10,180,180;mid:570,10,180,180"

Tested on one photo (three men seen from above, 1280x704, 73 frames, a still control and a 6 degree turn).
A portrait size, a push-in and a pan are not tested: the first reel to need one asks HQ.
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / ".vendor/ltx-2-mlx/.venv/bin/ltx-2-mlx"
MODEL = ROOT / ".vendor/ltx-models/ltx-2.3-mlx-q4"
GEMMA = ROOT / ".vendor/ltx-models/gemma-3-12b-it-4bit"
ADAPTER = ROOT / ".vendor/ltx-models/ic-lora-union-control/ltx-2.3-22b-ic-lora-union-control-ref0.5.safetensors"
ADAPTER_BYTES = 654_465_352  # sha256 a1b888a87f661d27f08b394ae559e8e1050be33900bcc36a5cdf659e48f88d18
EDGES = "format=gray,edgedetect=mode=canny:low=0.1:high=0.4"  # grey first: without it ffmpeg 9 draws green on green
MAX_TURN = 6.0  # degrees over the clip: the only move tested
LABEL = "AI-generated (LTX-2.3 local, Union Control IC-LoRA; made from a real photo; no watermark)"
# Lines for `check`, read off the one test photo (studio/reviews/ltx-cinema-repos-2026-12-05.md §6).
FACE_MEAN, FACE_LOW = 0.90, 0.80  # recipe clips: mean 0.92-0.99; a first-frame-only clip: 0.44-0.51
LUMA_DRIFT = 0.15                 # a good clip stayed within 4 %; the bad seed fell 35 % in its last half second
FROZEN = 0.40                     # frame motion under a still control: 0.69 smiled, 0.26 was close to a frozen photo


def die(msg: str, code: int = 1):
    print(f"ltx_identity: {msg}", file=sys.stderr)
    sys.exit(code)


def ff(*args: str) -> None:
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *args], capture_output=True, text=True)
    if r.returncode:
        die("ffmpeg failed: " + r.stderr.strip()[-400:])


def frames(path: Path, w: int, h: int, vf: str = "") -> np.ndarray:
    """All frames of a clip (or a still) as uint8 RGB at w x h."""
    chain = f"scale={w}:{h}:flags=bicubic" + (f",{vf}" if vf else "")
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", chain, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True)
    if r.returncode or not r.stdout:
        die(f"can't read {path}: {r.stderr.decode(errors='replace').strip()[-300:]}")
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w, 3)


def grey(rgb: np.ndarray) -> np.ndarray:
    return rgb.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)


def blur(g: np.ndarray, r: int = 2) -> np.ndarray:
    return np.asarray(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)


def ncc(a: np.ndarray, b: np.ndarray) -> float:
    a, b = a - a.mean(), b - b.mean()
    d = float(np.sqrt((a * a).sum() * (b * b).sum()))
    return float((a * b).sum() / d) if d > 1e-6 else 0.0


def dilate(mask: np.ndarray, k: int = 7) -> np.ndarray:
    return np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(k))) > 127


def parse_size(text: str) -> tuple[int, int]:
    try:
        w, h = (int(v) for v in text.lower().split("x"))
    except ValueError:
        die(f"--size wants WxH, got {text!r}")
    if w % 32 or h % 32 or w < 256 or h < 256:
        die(f"--size {w}x{h}: LTX wants both sides a multiple of 32 (1280x704, 704x1280, 640x384)")
    return w, h


def turn_zoom(turn: float, w: int, h: int) -> float:
    """The zoom that keeps a w x h frame filled while the photo turns by `turn` degrees, rounded up to 0.01."""
    t = math.radians(abs(turn))
    return math.ceil((math.cos(t) + max(w / h, h / w) * math.sin(t)) * 100 - 1e-9) / 100


def load_meta(folder: Path) -> dict:
    f = folder / "control.json"
    if not f.exists():
        die(f"{f} not found: run `control` first")
    return json.loads(f.read_text())


# ---------------------------------------------------------------- control
def cmd_control(a) -> None:
    photo = Path(a.photo)
    if not photo.exists():
        die(f"photo not found: {photo}")
    w, h = parse_size(a.size)
    if a.frames % 8 != 1 or a.frames < 9:
        die(f"--frames {a.frames}: LTX wants 8k+1 frames (25, 49, 73, 97)")
    if abs(a.turn) > MAX_TURN:
        die(f"--turn {a.turn}: only a turn of up to {MAX_TURN:g} degrees is tested. A bigger move needs an HQ test first "
            "(file a change request).")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    zoom = 1.0
    if a.turn:
        zoom = turn_zoom(a.turn, w, h)
        move = (f"scale={2 * w}:{2 * h}:force_original_aspect_ratio=increase:flags=lanczos,crop={2 * w}:{2 * h},"
                f"rotate=a='({a.turn}*PI/180)*n/{a.frames - 1}':ow=iw:oh=ih:bilinear=1,"
                f"crop=iw/{zoom}:ih/{zoom},scale={w}:{h}:flags=lanczos")
    else:
        move = f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}"
    enc = ["-frames:v", str(a.frames), "-r", str(a.fps), "-c:v", "libx264", "-preset", "veryfast", "-an"]
    ff("-framerate", str(a.fps), "-loop", "1", "-i", str(photo), "-filter_complex",
       f"[0:v]{move},split=2[p0][c0];[p0]format=yuv420p[p];[c0]{EDGES},format=yuv420p[c]",
       "-map", "[p]", *enc, "-crf", "12", str(out / "plate.mp4"),
       "-map", "[c]", *enc, "-crf", "18", str(out / "control.mp4"))
    ff("-i", str(out / "plate.mp4"), "-frames:v", "1", "-update", "1", str(out / "first.png"))

    plate, ctrl = frames(out / "plate.mp4", w, h), frames(out / "control.mp4", w, h)
    if len(plate) != a.frames or len(ctrl) != a.frames:
        die(f"expected {a.frames} frames, got plate {len(plate)} and control {len(ctrl)}")
    c = ctrl[[0, -1]].astype(np.float32)
    tint = float(np.abs(c[..., 0] - c[..., 1]).mean() + np.abs(c[..., 2] - c[..., 1]).mean())
    share = [round(float((x.mean(-1) > 127).mean()), 4) for x in c]
    if tint > 4:
        die(f"the control clip isn't neutral (channel difference {tint:.1f}): the edge filter ran on colour")
    if min(share) < 0.003:
        die(f"the control clip is almost empty (edge share {share}): the photo is too soft or too dark for this edge map")
    tw, th = (480, round(480 * h / w)) if w >= h else (round(480 * w / h), 480)
    sheet = Image.new("RGB", (tw * 2, th * 2 + 16), (16, 16, 16))
    for k, im in enumerate((plate[0], ctrl[0], plate[-1], ctrl[-1])):
        sheet.paste(Image.fromarray(im).resize((tw, th), Image.LANCZOS), ((k % 2) * tw, 16 + (k // 2) * th))
    ImageDraw.Draw(sheet).text((4, 2), f"plate | control: first frame (top), last frame (bottom); turn {a.turn:g} deg, zoom {zoom}",
                               fill=(235, 235, 235))
    sheet.save(out / "control_sheet.jpg", quality=90)
    meta = {"photo": str(photo), "width": w, "height": h, "frames": a.frames, "fps": a.fps, "turn_deg": a.turn,
            "zoom": zoom, "edges": EDGES, "edge_share_first_last": share,
            "made": datetime.datetime.now().isoformat(timespec="seconds")}
    (out / "control.json").write_text(json.dumps(meta, indent=1))
    print(f"control: {out}/first.png, plate.mp4, control.mp4, control_sheet.jpg ({w}x{h}, {a.frames} frames at {a.fps} fps, "
          f"turn {a.turn:g} deg, zoom {zoom}, edge share {share[0]:.1%} -> {share[1]:.1%})")
    print("next: look at control_sheet.jpg (every face needs lines), then `run`. For `check`, draw one box per face on "
          "first.png that still covers the face in the plate's last frame.")


# ---------------------------------------------------------------- run
def running(pattern: str, field: str = "comm") -> bool:
    """Is a process whose name (`comm`) or whole command line (`command`) holds `pattern` running, this one aside?"""
    out = subprocess.run(["ps", "-axo", f"pid=,{field}="], capture_output=True, text=True).stdout
    me = str(os.getpid())
    return any(pattern in line and line.split(None, 1)[0] != me for line in out.splitlines())


def short(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def cmd_run(a) -> None:
    folder = Path(a.dir)
    meta = load_meta(folder)
    if a.prompt_file:
        prompt = Path(a.prompt_file).read_text().strip()
    else:
        prompt = (a.prompt or "").strip()
    if len(prompt.split()) < 12:
        die("the prompt is too short: say what the photo shows, the small life in it (a smile, a laugh, a blink) and the "
            "camera as the control clip has it (motion-and-ai.md §3)")
    out = Path(a.out) if a.out else folder / f"clip_seed{a.seed}.mp4"
    if out.exists() and not a.overwrite:
        die(f"{out} exists: pick another --out or --seed, or pass --overwrite")
    raw = out.with_name(out.stem + "_ltx_raw.mp4")
    cmd = [str(CLI), "ic-lora", "--prompt", prompt, "--lora", str(ADAPTER), "1.0",
           "--video-conditioning", str(folder / "control.mp4"), "1.0",
           "--image", str(folder / "first.png"), "0", "1.0", "replace",
           "--width", str(meta["width"]), "--height", str(meta["height"]), "--frames", str(meta["frames"]),
           "--frame-rate", str(meta["fps"]), "--seed", str(a.seed), "--low-ram",
           "--model", str(MODEL), "--gemma", str(GEMMA), "--output", str(raw)]
    missing = [short(p) for p in (CLI, MODEL, GEMMA, ADAPTER, folder / "control.mp4", folder / "first.png") if not p.exists()]
    if ADAPTER.exists() and ADAPTER.stat().st_size != ADAPTER_BYTES:
        missing.append(f"{ADAPTER.name} is {ADAPTER.stat().st_size} bytes, not {ADAPTER_BYTES}: a partial download")
    premiere = running("MacOS/Adobe Premiere Pro")  # the app itself, not its leftover crash handler
    other = running("ltx-2-mlx", "command")
    if a.dry_run:
        print("dry run: nothing generated.")
        print("  missing: " + (", ".join(missing) if missing else "nothing"))
        print(f"  Premiere open: {'YES (run would refuse)' if premiere else 'no'}; another LTX run: {'YES (run would refuse)' if other else 'no'}")
        print(f"  output: {out} (silent) + {out.with_suffix('.json').name}; cap {a.cap} s; adapter unfused; seed {a.seed}")
        print("  command: " + " ".join(f'"{c}"' if " " in c else c for c in cmd))
        return
    if missing:
        die("not on this Mac: " + "; ".join(missing) + ". The installs and downloads are HQ's, each with the director's OK.", 3)
    if premiere:
        die("Premiere is open, and LTX needs its memory. Ask the director to save and quit Premiere; never close it yourself.", 2)
    if other:
        die("another LTX run is going on this Mac. One at a time: wait for it.", 2)
    if running("MacOS/VoiceStudio"):
        print("note: VoiceStudio is open and holds memory; the test runs passed with it open.")
    env = dict(os.environ, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", LTX2_LORA_MODE="unfused")
    log = out.with_suffix(".log")
    start = time.time()
    with open(log, "w") as lf:
        p = subprocess.Popen(["/usr/bin/time", "-l", *cmd], stdout=lf, stderr=subprocess.STDOUT, env=env, start_new_session=True)
        try:
            rc = p.wait(timeout=a.cap)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGTERM)
            time.sleep(3)
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            die(f"stopped after the {a.cap} s cap (the Mac was likely swapping). Log: {log}", 4)
    secs = round(time.time() - start)
    if rc or not raw.exists():
        die(f"LTX ended with code {rc}. Log: {log}", 5)
    peak = None
    for line in log.read_text(errors="replace").splitlines():
        if "peak memory footprint" in line:
            peak = round(int(line.split()[0]) / 1e9, 1)
    ff("-i", str(raw), "-map", "0:v:0", "-c:v", "copy", "-an", "-movflags", "+faststart", str(out))  # LTX adds a sound track
    raw.unlink()
    side = {"label": LABEL, "clip": str(out), "photo": meta["photo"], "prompt": prompt, "seed": a.seed,
            "width": meta["width"], "height": meta["height"], "frames": meta["frames"], "fps": meta["fps"],
            "turn_deg": meta["turn_deg"], "adapter": ADAPTER.name, "adapter_strength": 1.0, "lora_mode": "unfused",
            "model": MODEL.name, "seconds": secs, "peak_memory_gb": peak, "cost_usd": 0,
            "made": datetime.datetime.now().isoformat(timespec="seconds")}
    out.with_suffix(".json").write_text(json.dumps(side, indent=1))
    print(f"run: {out} ({secs} s, peak {peak} GB, silent) + {out.with_suffix('.json').name}")
    print(f"next: check --dir {folder} --clip {out} --boxes \"name:x,y,w,h;...\"")


# ---------------------------------------------------------------- check
def cmd_check(a) -> None:
    folder = Path(a.dir)
    meta = load_meta(folder)
    w, h, turn = meta["width"], meta["height"], meta["turn_deg"]
    clips = sorted(folder.glob("clip_seed*.mp4"), key=lambda p: p.stat().st_mtime)
    clip = Path(a.clip) if a.clip else (clips[-1] if clips else None)
    if clip is None or not clip.exists():
        die("no clip: pass --clip")
    boxes = {}
    for part in a.boxes.split(";"):
        try:
            name, nums = part.split(":")
            x, y, bw, bh = (int(v) for v in nums.split(","))
        except ValueError:
            die(f'--boxes wants "name:x,y,w,h;...", got {part!r}')
        if x < 0 or y < 0 or x + bw > w or y + bh > h or bw < 16 or bh < 16:
            die(f"box {name} leaves the {w}x{h} frame or is under 16 px")
        boxes[name.strip()] = (x, y, bw, bh)
    out = Path(a.out) if a.out else folder / f"check_{clip.stem}"
    out.mkdir(parents=True, exist_ok=True)

    f, r = frames(clip, w, h), frames(folder / "plate.mp4", w, h)
    n = min(len(f), len(r))
    if n < 9:
        die(f"too few frames to check: clip {len(f)}, plate {len(r)}")
    f, r = f[:n], r[:n]
    g = np.stack([grey(x) for x in f])
    gr = np.stack([grey(x) for x in r])
    step = np.abs(np.diff(g, axis=0))
    picks = [1, n // 4, n // 2, 3 * n // 4, n - 1]
    rep = {"clip": str(clip), "frames": n, "fps": meta["fps"], "turn_deg": turn, "faces": {}, "verdicts": {}}
    rep["motion_frame"] = round(float(step.mean()), 3)
    rep["motion_plate"] = round(float(np.abs(np.diff(gr, axis=0)).mean()), 3)

    face_ok = True
    for name, (x, y, bw, bh) in boxes.items():
        sims = [ncc(blur(g[i, y:y + bh, x:x + bw]), blur(gr[i, y:y + bh, x:x + bw])) for i in range(n)]
        mean, low = float(np.mean(sims[1:])), float(min(sims[1:]))
        ok = mean >= FACE_MEAN and low >= FACE_LOW
        face_ok &= ok
        rep["faces"][name] = {"match_mean": round(mean, 3), "match_low": round(low, 3),
                              "match_at_picks": [round(sims[i], 3) for i in picks],
                              "motion": round(float(step[:, y:y + bh, x:x + bw].mean()), 3), "pass": ok}
    rep["verdicts"]["faces"] = ("PASS by the numbers: the 100 % crops on the sheet still decide" if face_ok else
                                f"REVIEW: a face is under {FACE_MEAN} mean or {FACE_LOW} at its lowest. Look at its crops")

    luma = g.reshape(n, -1).mean(1)
    base = float(luma[1:min(13, n)].mean())
    off = np.abs(luma - base) / max(base, 1e-6)
    bad = [i for i in range(1, n) if off[i] > LUMA_DRIFT]
    rep["luma"] = {"base": round(base, 1), "min": round(float(luma[1:].min()), 1), "max": round(float(luma[1:].max()), 1),
                   "end": round(float(luma[-1]), 1), "first_frame_off": bad[0] if bad else None}
    rep["verdicts"]["brightness"] = (
        f"WARN: brightness leaves {LUMA_DRIFT:.0%} of its start at frame {bad[0]} ({bad[0] / meta['fps']:.2f} s). "
        "Use the clip before that, or run another seed" if bad else "PASS: steady")

    if not turn and rep["motion_frame"] < FROZEN:
        rep["verdicts"]["life"] = (f"WARN: frame motion {rep['motion_frame']} is close to a frozen photo (under {FROZEN}). "
                                   "Run another seed")
    elif not turn:
        rep["verdicts"]["life"] = f"PASS: frame motion {rep['motion_frame']}"
    else:
        rep["verdicts"]["life"] = (f"by eye: frame motion {rep['motion_frame']} against the plate's {rep['motion_plate']}; "
                                   "the move hides whether the faces came alive")

    ce = frames(folder / "control.mp4", w, h)[:n, :, :, 0] > 127
    oe = frames(clip, w, h, EDGES)[:n, :, :, 0] > 127
    hold = [float((ce[i] & dilate(oe[i])).sum() / max(int(ce[i].sum()), 1)) for i in range(1, n)]
    rep["edge_hold_mean"], rep["edge_hold_end"] = round(float(np.mean(hold)), 3), round(hold[-1], 3)

    tw, th = (384, round(384 * h / w)) if w >= h else (round(384 * w / h), 384)
    cells = [Image.fromarray(f[i]).resize((tw, th), Image.LANCZOS) for i in picks]
    face_cells = []
    for name, (x, y, bw, bh) in boxes.items():
        face_cells.append(Image.fromarray(r[0, y:y + bh, x:x + bw]))
        for i in (picks[0], picks[2], picks[4]):
            face_cells.append(Image.fromarray(f[i, y:y + bh, x:x + bw]))
    fh = max(c.height for c in face_cells)
    sheet = Image.new("RGB", (max(tw * len(cells), sum(c.width for c in face_cells) + 12 * len(boxes)), 18 + th + 14 + fh),
                      (16, 16, 16))
    d = ImageDraw.Draw(sheet)
    d.text((4, 3), f"{clip.name}: frames {picks} of {n}", fill=(235, 235, 235))
    for k, c in enumerate(cells):
        sheet.paste(c, (k * tw, 18))
    xx = 0
    for k, c in enumerate(face_cells):
        if k % 4 == 0 and k:
            xx += 12
        sheet.paste(c, (xx, 18 + th + 14))
        if k % 4 == 0:
            d.text((xx + 3, 18 + th + 1), f"{list(boxes)[k // 4]}: photo | start | middle | end (100 %)", fill=(235, 235, 235))
        xx += c.width
    sheet.save(out / "identity_sheet.jpg", quality=90)
    (out / "identity.json").write_text(json.dumps(rep, indent=1))

    md = [f"# Identity check: {clip.name}", "",
          f"{n} frames at {meta['fps']} fps, turn {turn:g} deg. Lines read off one test photo "
          "(studio/reviews/ltx-cinema-repos-2026-12-05.md §6): the sheet's 100 % crops decide.", "",
          "| Face | Match, mean | Lowest | Start / quarter / middle / three-quarter / end | Motion | |", "|---|---|---|---|---|---|"]
    for name, v in rep["faces"].items():
        md.append(f"| {name} | {v['match_mean']} | {v['match_low']} | {' / '.join(str(s) for s in v['match_at_picks'])} | "
                  f"{v['motion']} | {'PASS' if v['pass'] else 'REVIEW'} |")
    md += ["", f"- **Faces:** {rep['verdicts']['faces']}",
           f"- **Brightness:** {rep['verdicts']['brightness']} (start {rep['luma']['base']}, lowest {rep['luma']['min']}, "
           f"highest {rep['luma']['max']}, end {rep['luma']['end']})",
           f"- **Life:** {rep['verdicts']['life']}",
           f"- **Edge hold:** mean {rep['edge_hold_mean']}, end {rep['edge_hold_end']} (the share of the control's lines the clip keeps within 3 px)",
           "", "Sheet: `identity_sheet.jpg`."]
    (out / "identity.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[4:]))
    print(f"written: {out}/identity.md, identity.json, identity_sheet.jpg")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("control", help="build first.png, plate.mp4 and control.mp4 from the photo")
    c.add_argument("--photo", required=True)
    c.add_argument("-o", "--out", required=True, help="the control folder (inside the reel's renders/)")
    c.add_argument("--size", default="1280x704", help="WxH, both multiples of 32 (default 1280x704, the tested size)")
    c.add_argument("--frames", type=int, default=73, help="8k+1 (default 73: 3 s at 24 fps)")
    c.add_argument("--fps", type=int, default=24)
    c.add_argument("--turn", type=float, default=0.0, help=f"degrees the camera turns over the clip, up to {MAX_TURN:g} (default 0: still)")
    c.set_defaults(fn=cmd_control)
    r = sub.add_parser("run", help="generate the clip (Premiere closed; about 8 minutes at 1280x704, 73 frames)")
    r.add_argument("--dir", required=True, help="the control folder")
    r.add_argument("--prompt")
    r.add_argument("--prompt-file")
    r.add_argument("--seed", type=int, default=7)
    r.add_argument("-o", "--out", help="default <dir>/clip_seed<seed>.mp4")
    r.add_argument("--cap", type=int, default=2400, help="seconds before the run is stopped (default 2400)")
    r.add_argument("--overwrite", action="store_true")
    r.add_argument("--dry-run", action="store_true", help="print the checks and the command; generate nothing")
    r.set_defaults(fn=cmd_run)
    k = sub.add_parser("check", help="measure the clip against the plate and write the face sheet")
    k.add_argument("--dir", required=True, help="the control folder")
    k.add_argument("--clip", help="default: the newest clip_seed*.mp4 in the folder")
    k.add_argument("--boxes", required=True, help='one box per face in the frame, "name:x,y,w,h;..."')
    k.add_argument("-o", "--out", help="default <dir>/check_<clip name>")
    k.set_defaults(fn=cmd_check)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
