#!/usr/bin/env python3
"""LTX-2.3 local test, part 2 (HQ, 2026-12-03): several seeds of one insert, stacked for the phone, with numbers.

  python ltx_seeds_phone.py --still S.png -o OUT seed7=A.mp4 seed123=B.mp4 seed2026=C.mp4

Writes OUT/insert_seeds_phone.mp4 (1080x1920, the clips stacked, labelled, played twice) and OUT/seeds_results.json:
per clip, mean luma of the first and last frame, drift from the anchor still, and frame-to-frame change (median, and
the first second against the rest), all on 640x352 luma. Same measures as ltx_compare.py.
"""
import argparse, json, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
MW, MH = 640, 352


def font(sz):
    for p in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def luma_frames(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={MW}:{MH},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, MH, MW).astype(np.float32) / 255.0


def measure(path, still_luma, fps):
    f = luma_frames(path)
    d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
    n1 = int(round(fps))
    return {"frames": int(len(f)), "luma_first": round(float(f[0].mean()), 4), "luma_last": round(float(f[-1].mean()), 4),
            "luma_drift_end": round(float(f[-1].mean() - still_luma), 4),
            "motion_median": round(float(np.median(d)), 4),
            "motion_first_second": round(float(np.median(d[:n1])), 4),
            "motion_after": round(float(np.median(d[n1:])), 4) if len(d) > n1 else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", required=True)
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--fps", type=float, default=25.0)
    ap.add_argument("clips", nargs="+", help="label=path")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    pairs = [c.split("=", 1) for c in a.clips]
    still = np.asarray(Image.open(a.still).convert("L").resize((MW, MH)), np.float32) / 255.0
    res = {"still_luma": round(float(still.mean()), 4)}
    for label, path in pairs:
        res[label] = measure(path, float(still.mean()), a.fps)
    json.dump(res, open(os.path.join(a.out, "seeds_results.json"), "w"), indent=1)

    n = len(pairs)
    win_h = (W * 704 // 1280) // 2 * 2          # 594
    gap = (H - n * win_h) // (n + 1)
    lbl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(lbl)
    ys = []
    for i, (label, _) in enumerate(pairs):
        y = gap + i * (win_h + gap)
        ys.append(y)
        dr.text((24, y - 44), f"LTX local  {label}", font=font(34), fill=(255, 255, 255, 255))
    lp = os.path.join(a.out, "labels.png")
    lbl.save(lp)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={a.fps}"]
    for _, path in pairs:
        cmd += ["-stream_loop", "1", "-i", path]
    cmd += ["-i", lp]
    fc, last = [], "0:v"
    for i, y in enumerate(ys):
        fc.append(f"[{i + 1}:v]scale={W}:{win_h}[v{i}]")
        fc.append(f"[{last}][v{i}]overlay=0:{y}:shortest=1[o{i}]")
        last = f"o{i}"
    fc.append(f"[{last}][{n + 1}:v]overlay=0:0[out]")
    out = os.path.join(a.out, "insert_seeds_phone.mp4")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[out]", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(json.dumps(res, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    main()
