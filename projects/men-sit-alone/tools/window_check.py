#!/usr/bin/env python3
"""Reel-local workaround (men-sit-alone): camera check + frozen check inside the 16:9 film-frame window.

Why: studio camera_fidelity.py and frame_scan.py measure the whole 9:16 frame. With the 16:9 film frame the black bars
are 68 % of it, so every shot reads as crushed and dark, and locked-off shots read as "frozen". camera_fidelity.py also
doesn't model Premiere's ±90 Rotation, which every landscape clip here needs. CR filed (see project.md).

Per shot (EDL shots with a clip): the render's window (y 656–1264) at mid-shot vs the camera frame at the same moment,
put through the same framing (rotation, Scale, Position), compared on luma, saturation, hue, crushed (<0.02) and
clipped (>0.98) %. Frozen: runs of ≥ 4 frames with mean abs diff < 0.15 (0–255 scale) inside the window.

Usage: .venv/bin/python projects/men-sit-alone/tools/window_check.py <render> <edl_baked.json> -o <out_dir>
"""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np

W, H, WY0, WY1 = 1080, 1920, 656, 1264


def frame_at(path, t, vf):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{max(t,0):.3f}", "-i", path, "-frames:v", "1", "-vf", vf,
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    return raw


def window_from_camera(shot, t_cam):
    rot = shot.get("rotation", 0)
    scale = shot.get("scale", 50) / 100.0
    x, y = shot.get("pos", [540, 960])
    tr = {90: "transpose=1,", -90: "transpose=2,", 0: ""}[rot]
    # decoded (autorotated) frame → Premiere rotation → scale → place on 1080x1920 → crop the window
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation",
                            "-of", "json", shot["clip"]], capture_output=True, text=True).stdout
    st = json.loads(probe)["streams"][0]
    w, h = st["width"], st["height"]
    r = 0
    for sd in st.get("side_data_list", []):
        if "rotation" in sd: r = int(sd["rotation"])
    if r in (90, -90, 270, -270): w, h = h, w
    if rot in (90, -90): w, h = h, w
    sw, sh = round(w * scale), round(h * scale)
    ox, oy = round(x - sw / 2), round(y - sh / 2)
    vf = (f"{tr}scale={sw}:{sh},pad=w=max(iw\\,{W}+{abs(ox)}+10):h=max(ih\\,{H}+{abs(oy)}+10):x={max(ox,0)}:y={max(oy,0)},"
          f"crop={W}:{WY1-WY0}:{max(-ox,0)}:{WY0 + max(-oy,0)}")
    raw = frame_at(shot["clip"], t_cam, vf)
    return np.frombuffer(raw, np.uint8)[: W * (WY1 - WY0) * 3].reshape(WY1 - WY0, W, 3).astype(np.float32) / 255


def stats(img):
    lum = img @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    mx, mn = img.max(2), img.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = img[..., 0].mean(), img[..., 1].mean(), img[..., 2].mean()
    hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
    return dict(luma=float(lum.mean()), sat=float(sat.mean()), hue=float(hue), crush=float((lum < 0.02).mean() * 100),
                clip=float((lum > 0.98).mean() * 100))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("render"); ap.add_argument("edl"); ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    edl = json.loads(Path(a.edl).read_text()); fps = edl["fps"]
    rows, fails = [], 0
    for s in edl["shots"]:
        if "clip" not in s: continue
        mid = (s["start"] + s["end"]) / 2
        t_cam = s.get("src_in", 0) + (mid - s["start"]) * s.get("rate", 1)
        rr = frame_at(a.render, mid, f"crop={W}:{WY1-WY0}:0:{WY0}")
        ren = np.frombuffer(rr, np.uint8)[: W * (WY1 - WY0) * 3].reshape(WY1 - WY0, W, 3).astype(np.float32) / 255
        cam = window_from_camera(s, t_cam)
        R, C = stats(ren), stats(cam)
        dl = R["luma"] - C["luma"]; ds = R["sat"] / max(C["sat"], 1e-6); dh = (R["hue"] - C["hue"] + 180) % 360 - 180
        g = s.get("grade", {}) or {}
        allowed_lift = abs(g.get("exposure", 0)) > 0
        f = []
        if abs(dl) > 0.06 and not allowed_lift: f.append(f"luma {dl:+.3f}")
        if not 0.85 <= ds <= 1.15: f.append(f"sat ×{ds:.2f}")
        if abs(dh) > 8 and C["sat"] > 0.08: f.append(f"hue {dh:+.1f}°")
        if R["crush"] > C["crush"] + 3: f.append(f"crush {C['crush']:.1f}→{R['crush']:.1f} %")
        # frozen runs inside the window
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s['start']:.3f}", "-t", f"{s['end']-s['start']:.3f}", "-i", a.render,
                              "-vf", f"crop={W}:{WY1-WY0}:0:{WY0},scale=270:152,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
        n = len(raw) // (270 * 152)
        fr = np.frombuffer(raw, np.uint8)[: n * 270 * 152].reshape(n, 152, 270).astype(np.float32)
        d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2)) if n > 1 else np.array([])
        run = best = 0
        for x in d:
            run = run + 1 if x < 0.15 else 0; best = max(best, run)
        if best >= 4: f.append(f"frozen run {best} frames")
        verdict = "FAIL" if f else "PASS"
        fails += bool(f)
        rows.append((s["name"], verdict, C, R, float(d.min()) if len(d) else 0, float(np.median(d)) if len(d) else 0, "; ".join(f) or "—",
                     "exposure lift by plan" if allowed_lift else ""))
    md = ["# Window check (16:9 film frame, reel-local workaround)", "",
          "| Shot | Verdict | Luma cam → render | Sat cam → render | Hue cam → render | Crush % | Frame diff min / median | Findings | Note |",
          "|---|---|---|---|---|---|---|---|---|"]
    for n, v, C, R, dmin, dmed, f, note in rows:
        md.append(f"| {n} | {v} | {C['luma']:.3f} → {R['luma']:.3f} | {C['sat']:.3f} → {R['sat']:.3f} | {C['hue']:.0f}° → {R['hue']:.0f}° | "
                  f"{C['crush']:.1f} → {R['crush']:.1f} | {dmin:.2f} / {dmed:.2f} | {f} | {note} |")
    md.append(""); md.append(f"**Verdict: {'FAIL' if fails else 'PASS'}** ({fails} of {len(rows)} shots)")
    (out / "WINDOW_CHECK.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
