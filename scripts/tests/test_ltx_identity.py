#!/usr/bin/env python3
"""Test scripts/ltx_identity.py (v0.25.0) on a made photo. No LTX, no model and no real photo is needed:
`control` and `check` are plain ffmpeg and numpy, and `run` is exercised only as a dry run.

Usage (from the studio root):  ./.venv/bin/python scripts/tests/test_ltx_identity.py [--out <folder>]
Exit 0 when every case reads as intended, 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
import ltx_identity as li  # noqa: E402

TOOL = [sys.executable, str(SCRIPTS / "ltx_identity.py")]
BOXES = "left:150,120,200,200;right:820,300,200,200"
PROMPT = ("Seen from above, two round paper faces lie on a wooden table in soft daylight. They smile and blink a little. "
          "Static camera; the camera does not move.")


def photo(path: Path) -> None:
    """A 1600x900 'photo': a textured ground and two faces made of circles, so the edge map has lines to hold."""
    rng = np.random.default_rng(3)
    base = np.clip(rng.normal(120, 6, (900, 1600, 3)) + np.linspace(-25, 25, 1600)[None, :, None], 0, 255).astype(np.uint8)
    im = Image.fromarray(base)
    d = ImageDraw.Draw(im)
    for cx, cy in ((310, 280), (1150, 500)):
        d.ellipse((cx - 110, cy - 110, cx + 110, cy + 110), fill=(205, 160, 130), outline=(40, 30, 30), width=4)
        for ex in (-40, 40):
            d.ellipse((cx + ex - 14, cy - 34, cx + ex + 14, cy - 6), fill=(30, 30, 30))
        d.arc((cx - 55, cy - 10, cx + 55, cy + 70), 20, 160, fill=(120, 30, 30), width=6)
    im.save(path)


def tool(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([*TOOL, *args], capture_output=True, text=True)


def count_frames(path: Path) -> int:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                        "stream=nb_read_frames", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return int(r.stdout.strip() or 0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else Path(tempfile.mkdtemp(prefix="ltx_identity_test_"))
    out.mkdir(parents=True, exist_ok=True)
    src = out / "photo.png"
    photo(src)
    results = []

    def case(name: str, ok: bool, note: str = "") -> None:
        results.append(ok)
        print(f"{'ok  ' if ok else 'FAIL'} {name}{': ' + note if note else ''}")

    # 1-3: the zoom a turn needs, and the refusals
    case("zoom for 6 deg at 1280x704 is 1.19 (the tested value)", li.turn_zoom(6, 1280, 704) == 1.19, str(li.turn_zoom(6, 1280, 704)))
    case("zoom for 0 deg is 1.0", li.turn_zoom(0, 1280, 704) == 1.0)
    r = tool("control", "--photo", str(src), "-o", str(out / "bad"), "--size", "1280x700")
    case("a size that isn't a multiple of 32 is refused", r.returncode != 0 and "multiple of 32" in r.stderr)
    r = tool("control", "--photo", str(src), "-o", str(out / "bad"), "--frames", "72")
    case("72 frames is refused (8k+1)", r.returncode != 0 and "8k+1" in r.stderr)
    r = tool("control", "--photo", str(src), "-o", str(out / "bad"), "--turn", "10")
    case("a 10 degree turn is refused as untested", r.returncode != 0 and "tested" in r.stderr)

    # 4-6: a still control at the smoke size
    still = out / "still"
    r = tool("control", "--photo", str(src), "-o", str(still), "--size", "640x384", "--frames", "25")
    meta = json.loads((still / "control.json").read_text()) if (still / "control.json").exists() else {}
    case("still control builds", r.returncode == 0 and all((still / f).exists() for f in
                                                           ("first.png", "plate.mp4", "control.mp4", "control_sheet.jpg")), r.stderr.strip()[-200:])
    case("still: 25 frames in plate and control", count_frames(still / "plate.mp4") == 25 and count_frames(still / "control.mp4") == 25)
    ctrl = li.frames(still / "control.mp4", 640, 384).astype(np.float32)
    tint = float(np.abs(ctrl[..., 0] - ctrl[..., 1]).mean() + np.abs(ctrl[..., 2] - ctrl[..., 1]).mean())
    case("still: the control is white lines on black, not tinted", tint < 4 and 0.003 < meta.get("edge_share_first_last", [0])[0] < 0.3,
         f"tint {tint:.2f}, share {meta.get('edge_share_first_last')}")
    case("still: the control doesn't move", float(np.abs(np.diff(ctrl[..., 0], axis=0)).mean()) < 0.5)

    # 7-8: a turning control
    turn = out / "turn"
    r = tool("control", "--photo", str(src), "-o", str(turn), "--size", "640x384", "--frames", "25", "--turn", "6")
    tmeta = json.loads((turn / "control.json").read_text()) if (turn / "control.json").exists() else {}
    case("turning control builds with its zoom", r.returncode == 0 and tmeta.get("zoom") == li.turn_zoom(6, 640, 384), str(tmeta.get("zoom")))
    plate = li.frames(turn / "plate.mp4", 640, 384).astype(np.float32)
    tc = li.frames(turn / "control.mp4", 640, 384).astype(np.float32)
    case("turn: the plate and its control move, and no black corner shows",
         float(np.abs(plate[-1] - plate[0]).mean()) > 2 and float(np.abs(tc[-1] - tc[0]).mean()) > 1
         and min(float(plate[-1][:6, :6].mean()), float(plate[-1][-6:, -6:].mean()),
                 float(plate[-1][:6, -6:].mean()), float(plate[-1][-6:, :6].mean())) > 40)

    # 9-11: the dry run and the prompt floor
    r = tool("run", "--dir", str(still), "--prompt", PROMPT, "--dry-run")
    case("dry run prints the command and generates nothing",
         r.returncode == 0 and "ic-lora" in r.stdout and "--video-conditioning" in r.stdout and "replace" in r.stdout
         and not list(still.glob("clip_seed*")), r.stderr.strip()[-200:])
    r = tool("run", "--dir", str(still), "--prompt", "make them smile", "--dry-run")
    case("a three-word prompt is refused", r.returncode != 0 and "too short" in r.stderr)
    r = tool("run", "--dir", str(out / "nowhere"), "--prompt", PROMPT, "--dry-run")
    case("run without a control folder is refused", r.returncode != 0 and "control" in r.stderr)

    # 12-15: the check, on stand-in clips made from the plate
    def encode(arr: np.ndarray, path: Path) -> None:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "640x384", "-r", "24", "-i", "-",
                        "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", str(path)], input=arr.tobytes(), check=True)

    sp = li.frames(still / "plate.mp4", 640, 384)
    boxes = BOXES.replace("150,120,200,200", "60,50,110,110").replace("820,300,200,200", "400,150,110,110")
    rng = np.random.default_rng(5)
    alive = np.clip(sp.astype(np.float32) + rng.normal(0, 4, sp.shape), 0, 255).astype(np.uint8)  # the photo, with a little life
    encode(alive, still / "clip_alive.mp4")
    r = tool("check", "--dir", str(still), "--clip", str(still / "clip_alive.mp4"), "--boxes", boxes)
    rep = json.loads((still / "check_clip_alive" / "identity.json").read_text()) if r.returncode == 0 else {"verdicts": {}, "faces": {}}
    case("a clip that keeps the photo passes faces and brightness",
         rep["verdicts"].get("faces", "").startswith("PASS") and rep["verdicts"].get("brightness", "").startswith("PASS")
         and (still / "check_clip_alive" / "identity_sheet.jpg").exists(), r.stderr.strip()[-200:] or json.dumps(rep["verdicts"])[:200])

    encode(sp, still / "clip_frozen.mp4")
    r = tool("check", "--dir", str(still), "--clip", str(still / "clip_frozen.mp4"), "--boxes", boxes)
    rep = json.loads((still / "check_clip_frozen" / "identity.json").read_text()) if r.returncode == 0 else {"verdicts": {}}
    case("a frozen photo gets the life WARN", rep["verdicts"].get("life", "").startswith("WARN"), rep["verdicts"].get("life", "")[:80])

    dim = alive.astype(np.float32)
    dim[18:] *= np.linspace(1.0, 0.6, 7)[:, None, None, None]  # falls 40 % over the last 7 frames
    encode(np.clip(dim, 0, 255).astype(np.uint8), still / "clip_dim.mp4")
    r = tool("check", "--dir", str(still), "--clip", str(still / "clip_dim.mp4"), "--boxes", boxes)
    rep = json.loads((still / "check_clip_dim" / "identity.json").read_text()) if r.returncode == 0 else {"verdicts": {}, "luma": {}}
    case("a clip whose brightness falls at the end gets the brightness WARN with its frame",
         rep["verdicts"].get("brightness", "").startswith("WARN") and 18 <= (rep["luma"].get("first_frame_off") or 0) <= 24,
         str(rep.get("luma")))

    other = alive.copy()
    other[8:, 50:160, 60:170] = other[8:, 50:160, 60:170][:, ::-1, ::-1]  # the left face turned upside down after frame 8
    encode(other, still / "clip_other.mp4")
    r = tool("check", "--dir", str(still), "--clip", str(still / "clip_other.mp4"), "--boxes", boxes)
    rep = json.loads((still / "check_clip_other" / "identity.json").read_text()) if r.returncode == 0 else {"verdicts": {}, "faces": {}}
    case("a face that changes reads REVIEW, and the other face still passes",
         rep["verdicts"].get("faces", "").startswith("REVIEW") and not rep["faces"].get("left", {}).get("pass", True)
         and rep["faces"].get("right", {}).get("pass", False), json.dumps(rep.get("faces"))[:200])

    r = tool("check", "--dir", str(still), "--clip", str(still / "clip_alive.mp4"), "--boxes", "left:600,300,200,200")
    case("a box that leaves the frame is refused", r.returncode != 0 and "leaves" in r.stderr)

    print(f"\n{sum(results)} of {len(results)} cases read as intended. Files: {out}")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
