"""Camera check inside the 16:9 window, with the v0.12.1 rules (reel-local stand-in for scripts/camera_fidelity.py).

scripts/camera_fidelity.py needs the camera picture to fill the whole 1080x1920 frame and ignores Premiere's Motion
Rotation, so it can't measure this reel (16:9 window at y 606-1214, clips tagged -90 and turned back by Rotation -90).
CR-20261104-kolkata-landscape-footage-9x16 item 6 is still open. This tool rebuilds each shot's camera picture at the
exact Premiere framing (read back from the sequence: Scale, Position, Rotation, static), finds the camera frame within
+-3 frames by edge NCC, crops the window and judges it with camera_fidelity.py's own stats() and judge() (v0.12.1:
night shots not brightened, near-black may go black, saturation on camera tones above 0.15).

Map rows (JSON list): {"name", "start", "end", "clip" (studio-relative media path), "src_in" (media seconds at the
shot's first frame), "rate" (media s per reel s, default 1), "scale" (Premiere %), "pos" [fx, fy] (fractions of
1080x1920), "rot" (Premiere degrees)}. Rows without "clip" are skipped.

Usage (studio root):
  .venv/bin/python -I projects/could-not-go-home-diwali/tools/window_fidelity_v11.py <render.mov> --map <map.json> -o <dir>
      [--look] [--allow 07_S1] [--at 0.5]
"""
import argparse
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

STUDIO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("camfid", STUDIO / "scripts" / "camera_fidelity.py")
cf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cf)

WY0, WY1 = 606, 1214            # the 16:9 window (v6 layout), 1080 x 608
FPS = 25.0


def media_frames(path: Path, t: float, n: int):
    """n frames from t, autorotated by the file's tag, float 0..1 (exact rounding, as camera_fidelity)."""
    p = cf.probe(path)
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t, 0):.4f}", "-i", str(path), "-frames:v", str(n), "-an",
                          "-vf", f"scale=flags=bicubic+{cf.EXACT},format=rgb24", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    fr = np.frombuffer(out, np.uint8)
    return fr.reshape(-1, p["h"], p["w"], 3).astype(np.float32) / 255


def scaled(img, scale, rot):
    """img rotated by rot (Premiere: negative = counter-clockwise) and scaled by scale %."""
    k = int(round(-rot / 90.0)) % 4           # np.rot90 k turns counter-clockwise
    im = np.rot90(img, k) if k else img
    h, w = im.shape[:2]
    s = scale / 100.0
    W, H = max(1, int(round(w * s))), max(1, int(round(h * s)))
    return np.asarray(Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).resize((W, H), Image.LANCZOS),
                      np.float32) / 255


def crop_win(big, pos, dx=0, dy=0):
    """The 16:9 window cut from the scaled image centred at pos (+dx, dy px), as Premiere shows it."""
    H, W = big.shape[:2]
    cx, cy = pos[0] * 1080 + dx, pos[1] * 1920 + dy
    x0, y0 = int(round(cx - W / 2)), int(round(cy - H / 2))
    win = np.zeros((WY1 - WY0, 1080) + big.shape[2:], np.float32)
    ys, xs = WY0 - y0, 0 - x0                  # window's top-left in the scaled image
    sy0, sx0 = max(ys, 0), max(xs, 0)
    sy1, sx1 = min(ys + (WY1 - WY0), H), min(xs + 1080, W)
    if sy1 > sy0 and sx1 > sx0:
        win[sy0 - ys:sy1 - ys, sx0 - xs:sx1 - xs] = big[sy0:sy1, sx0:sx1]
    covered = ys >= 0 and xs >= 0 and ys + (WY1 - WY0) <= H and xs + 1080 <= W
    return win, covered, 100.0 * 1080 / W


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("render", type=Path)
    ap.add_argument("--map", type=Path, required=True)
    ap.add_argument("-o", "--out", type=Path, required=True)
    ap.add_argument("--look", action="store_true")
    ap.add_argument("--allow", nargs="*", default=[])
    ap.add_argument("--at", type=float, default=0.5)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    shots = json.loads(a.map.read_text())
    picks = {s["name"]: int(round((s["start"] + a.at * (s["end"] - s["start"])) * FPS)) for s in shots if s.get("clip")}
    R = cf.render_frames(a.render, list(picks.values()), (1080, 1920))
    font = cf.load_font(22)
    rep, rows_sheet = {"render": str(a.render), "shots": {}}, []
    for s in shots:
        nm = s["name"]
        if not s.get("clip"):
            rep["shots"][nm] = {"skipped": "no clip"}
            continue
        n = picks[nm]
        F = R[n][WY0:WY1]
        t_cam = s.get("src_in", 0.0) + (n / FPS - s["start"]) * s.get("rate", 1.0)
        clip = STUDIO / s["clip"]
        fps_c = cf.probe(clip)["fps"] or FPS
        fr = media_frames(clip, t_cam - 3 / fps_c, 7)
        Fe = cf.edges(cf.gray(F))[::2, ::2]
        best = None
        for i, img in enumerate(fr):           # camera frame: +-3 frames at the read-back framing
            win, cov, width = crop_win(scaled(img, s["scale"], s.get("rot", 0)), s["pos"])
            c = cf.ncc(cf.edges(cf.gray(win))[::2, ::2], Fe)
            if best is None or c > best[0]:
                best = (c, i, win, cov, width, 1.0, 0, 0)
        i0, img = best[1], fr[best[1]]
        for f in (0.985, 0.99, 0.995, 1.0, 1.005, 1.01, 1.015):   # then a small scale/offset refine (reported)
            big = scaled(img, s["scale"] * f, s.get("rot", 0))
            E = cf.edges(cf.gray(big))
            for ddx in range(-24, 25, 4):
                for ddy in range(-24, 25, 4):
                    ew, _, _ = crop_win(E, s["pos"], ddx, ddy)
                    c = cf.ncc(ew[::2, ::2], Fe)
                    if c > best[0]:
                        win, cov, width = crop_win(big, s["pos"], ddx, ddy)
                        best = (c, i0, win, cov, width, f, ddx, ddy)
        c, i, ideal, cov, width, fk, ddx, ddy = best
        mask = np.ones(F.shape[:2], bool)
        visible = mask & (cf.gray(ideal) >= cf.SAT_FLOOR)
        cam, ren = cf.stats(ideal, mask, visible), cf.stats(F, mask, visible)
        rows = cf.judge(cam, ren, 100.0, a.look)
        if c < 0.35:
            rows.append(("FAIL", "match", f"weak match NCC {c:.2f}"))
        if not cov:
            rows.append(("FAIL", "cover", "the clip doesn't fill the window at this framing"))
        worst = "FAIL" if any(r[0] == "FAIL" for r in rows) else "WARN" if any(r[0] == "WARN" for r in rows) else "PASS"
        verdict = "ALLOWED" if worst == "FAIL" and nm in a.allow else worst
        # black point: where the camera's near-black (< 0.07) lands in the render, and the camera's p03.5
        yc, yr = cf.gray(ideal), cf.gray(F)
        nb = yc < cf.NEAR_BLACK
        bp = {"cam_near_black_%": round(float(nb.mean() * 100), 2),
              "render_luma_of_cam_near_black": round(float(yr[nb].mean()), 4) if nb.any() else None,
              "cam_p035": round(float(np.percentile(yc, 3.5)), 4), "render_p035": round(float(np.percentile(yr, 3.5)), 4),
              "render_black_%_lt0.03": round(float((yr < 0.03).mean() * 100), 2)}
        rep["shots"][nm] = {"verdict": verdict, "render_frame": n, "camera_s": round(t_cam - 3 / fps_c + i / fps_c, 3),
                            "frame_offset": i - 3, "ncc": round(c, 3), "refine": [fk, ddx, ddy], "width_%": round(width, 1), "camera": cam,
                            "render": ren, "black_point": bp,
                            "checks": [{"level": l, "check": ch, "detail": d} for l, ch, d in rows]}
        print(f"{nm:36s} {verdict:7s} ncc {c:.2f} off {i - 3:+d} ref {fk:.3f} {ddx:+d},{ddy:+d}  " +
              "  ".join(f"{ch} {l}" for l, ch, _ in rows if l in ("FAIL", "WARN")))
        rows_sheet.append((f"{nm}  {verdict}", [("camera at the reel's framing", ideal), ("render", F)]))
    vs = [v["verdict"] for v in rep["shots"].values() if "verdict" in v]
    rep["verdict"] = "FAIL" if "FAIL" in vs else "WARN" if "WARN" in vs else "PASS"
    (a.out / "fidelity.json").write_text(json.dumps(rep, indent=1))
    md = [f"# Window camera check: {a.render.name}", "", f"**Verdict: {rep['verdict']}** (v0.12.1 rules, "
          "`tools/window_fidelity_v11.py`, camera_fidelity's stats/judge inside the 16:9 window)", "",
          "| Shot | Verdict | Luma cam → render | Sat × | Hue Δ | Crushed % cam → render (near-black cam) | "
          "cam near-black lands at | Findings |", "|---|---|---|---|---|---|---|---|"]
    for nm, v in rep["shots"].items():
        if "verdict" not in v:
            md.append(f"| {nm} | – | | | | | | {v['skipped']} |")
            continue
        cm, rn, bp = v["camera"], v["render"], v["black_point"]
        dh = "" if cm["hue"] is None or rn["hue"] is None else f"{(rn['hue'] - cm['hue'] + 180) % 360 - 180:+.1f}°"
        fnd = "; ".join(f"{c['check']} {c['level']}: {c['detail']}" for c in v["checks"] if c["level"] in ("FAIL", "WARN"))
        md.append(f"| {nm} | {v['verdict']} | {cm['luma']:.3f} → {rn['luma']:.3f} | {rn['sat'] / max(cm['sat'], 1e-3):.2f} | "
                  f"{dh} | {cm['crushed_%']:.1f} → {rn['crushed_%']:.1f} ({cm['near_black_%']:.1f}) | "
                  f"{bp['render_luma_of_cam_near_black']} | {fnd} |")
    (a.out / "FIDELITY.md").write_text("\n".join(md) + "\n")
    if rows_sheet:
        cf.sheet(rows_sheet, 540, 304, a.out / "fidelity_sheet.jpg", font)
    print(f"\n{rep['verdict']} · {a.out / 'FIDELITY.md'}")


if __name__ == "__main__":
    main()
