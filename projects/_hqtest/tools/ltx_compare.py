#!/usr/bin/env python3
"""LTX-2.3 local test (HQ, 2026-11-23): put each LTX result next to what the studio has today, for the phone,
and measure it.

  insert  LTX image-to-video vs the Kling insert, both from the same first-frame still and prompt (Diwali S12, diya).
          Stacked 16:9 windows in one 1080x1920 frame, Kling on top, LTX below, played at 25 fps.
  extend  the real vendor shot (C062) and the same shot with LTX's extension after it. The join is labelled.

Numbers (written to <out>/ltx_results.json):
  - per clip: drift from the anchor still over time (mean luma, warmth = mean(R-B)), frame-to-frame change (motion),
    flicker (whole-frame luma minus its 5-frame average: RMS and peak), all on 640x352 luma;
  - extend: the jump at the join (mean abs difference between the last real frame and the first new one) against the
    real shot's own frame-to-frame differences (median and max), and the colour shift across the join.
quality_probe.py --whole runs separately on each clip (grain), as it does for every studio shot.

Usage:
  python ltx_compare.py insert --kling K.mp4 --ltx L.mp4 --still S.png -o OUT
  python ltx_compare.py extend --src SRC.mp4 --ltx L.mp4 --src-frames 73 -o OUT
"""
import argparse, json, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
WIN_W, WIN_H = 1080, 608
MW, MH = 640, 352


def font(sz):
    for p in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def frames(path, w, h, fps=None):
    vf = f"scale={w}:{h}:flags=lanczos:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24"
    if fps:
        vf = f"fps={fps}," + vf
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, h, w, 3)


def luma(a):
    a = a.astype(np.float32) / 255
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def series(fr):
    y = luma(fr)
    m = y.mean(axis=(1, 2))
    warm = (fr[..., 0].astype(np.float32) - fr[..., 2]).mean(axis=(1, 2)) / 255
    d = np.abs(np.diff(y, axis=0)).mean(axis=(1, 2)) if len(y) > 1 else np.zeros(0)
    k = np.ones(5) / 5
    fl = m[2:-2] - np.convolve(m, k, mode="valid") if len(m) > 5 else np.zeros(0)
    return m, warm, d, fl


def summary(fr, still=None):
    m, warm, d, fl = series(fr)
    out = {"frames": int(len(fr)), "luma_first": round(float(m[0]), 4), "luma_last": round(float(m[-1]), 4),
           "warm_first": round(float(warm[0]), 4), "warm_last": round(float(warm[-1]), 4),
           "motion_median": round(float(np.median(d)), 4) if len(d) else None,
           "flicker_rms": round(float(np.sqrt((fl ** 2).mean())), 4) if len(fl) else None,
           "flicker_peak": round(float(np.abs(fl).max()), 4) if len(fl) else None}
    if still is not None:
        s = luma(still[None])[0]
        sw = float((still[..., 0].astype(np.float32) - still[..., 2]).mean() / 255)
        out["still_luma"], out["still_warm"] = round(float(s.mean()), 4), round(sw, 4)
        out["luma_drift_end"] = round(float(m[-1] - s.mean()), 4)
        out["warm_drift_end"] = round(float(warm[-1] - sw), 4)
    return out


def label(text, sub, y, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((40, y), text, font=font(44), fill=(255, 255, 255, 255))
    if sub:
        d.text((40, y + 56), sub, font=font(30), fill=(255, 210, 90, 255))
    im.save(path)
    return path


def encode(cmd_filter, inputs, out, dur=None):
    args = ["ffmpeg", "-v", "error", "-y"]
    for i in inputs:
        args += ["-i", i]
    args += ["-filter_complex", cmd_filter, "-map", "[v]", "-r", "25", "-c:v", "libx264", "-crf", "16",
             "-preset", "medium", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
             "-colorspace", "bt709", "-an"]
    if dur:
        args += ["-t", str(dur)]
    subprocess.run(args + [out], check=True)


def win(i, tag):
    # a 16:9 source scaled into the reel's 1080x608 window, played at 25 fps (Kling's 24 fps is conformed by frame
    # count like the studio does, so both run frame for frame)
    return (f"[{i}:v]setpts=N/25/TB,scale={WIN_W}:{WIN_H}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={WIN_W}:{WIN_H},format=yuv420p[{tag}]")


def insert(a):
    os.makedirs(a.out, exist_ok=True)
    still = np.asarray(Image.open(a.still).convert("RGB").resize((MW, MH), Image.LANCZOS))
    res = {"kling": summary(frames(a.kling, MW, MH), still), "ltx": summary(frames(a.ltx, MW, MH), still)}
    top, bot = 330, 330 + WIN_H + 160
    lb = label("Kling 3.0 pro (in v11)", "Higgsfield, 8.75 credits", top - 120, f"{a.out}/lbl_top.png")
    lb2 = label("LTX-2.3 on this Mac", a.ltx_note, bot - 120, f"{a.out}/lbl_bot.png")
    n = min(res["kling"]["frames"], res["ltx"]["frames"])
    f = (f"color=black:s={W}x{H}:r=25[bg];{win(0, 'k')};{win(1, 'l')};"
         f"[bg][k]overlay=0:{top}:shortest=1[a];[a][l]overlay=0:{bot}:shortest=1[b];"
         f"[b][2:v]overlay=0:0[c];[c][3:v]overlay=0:0,format=yuv420p[v]")
    encode(f, [a.kling, a.ltx, lb, lb2], f"{a.out}/insert_kling_vs_ltx_phone.mp4", dur=n / 25)
    json.dump({"insert": res}, open(f"{a.out}/ltx_results_insert.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


def extend(a):
    os.makedirs(a.out, exist_ok=True)
    src, ltx = frames(a.src, MW, MH), frames(a.ltx, MW, MH)
    n = a.src_frames
    ys, yl = luma(src), luma(ltx)
    # where does the LTX file's copy of the source end? Use its own frames: the output holds source + new frames.
    real_d = np.abs(np.diff(ys, axis=0)).mean(axis=(1, 2))
    j = min(n, len(yl) - 1)
    jump = float(np.abs(yl[j] - yl[j - 1]).mean())
    pre = series(ltx[:j])
    post = series(ltx[j:])
    res = {"source_frames": int(len(src)), "ltx_frames": int(len(ltx)), "new_frames": int(len(ltx) - j),
           "join_jump": round(jump, 4), "real_diff_median": round(float(np.median(real_d)), 4),
           "real_diff_max": round(float(real_d.max()), 4),
           "join_luma_shift": round(float(post[0][:8].mean() - pre[0][-8:].mean()), 4),
           "join_warm_shift": round(float(post[1][:8].mean() - pre[1][-8:].mean()), 4),
           "ltx_copy_vs_source": round(float(np.abs(yl[:min(j, len(ys))] - ys[:min(j, len(ys))]).mean()), 4),
           "new_part": summary(ltx[j:])}
    lb = label("Real shot (v11 uses all of it)", f"{len(src) / 25:.2f} s, then it cuts", 210, f"{a.out}/lbl_top.png")
    lb2 = label("Same shot + LTX extension", f"join at {j / 25:.2f} s", 210 + WIN_H + 160, f"{a.out}/lbl_bot.png")
    top, bot = 330, 330 + WIN_H + 160
    dur = len(ltx) / 25
    f = (f"color=black:s={W}x{H}:r=25[bg];{win(0, 's')};{win(1, 'l')};"
         f"[bg][s]overlay=0:{top}:eof_action=pass[a];[a][l]overlay=0:{bot}[b];"
         f"[b][2:v]overlay=0:0[c];[c][3:v]overlay=0:0,format=yuv420p[v]")
    encode(f, [a.src, a.ltx, lb, lb2], f"{a.out}/extend_vendor_phone.mp4", dur=dur)
    # a still strip across the join: 3 real frames before, 5 new frames after, at the reel's window size
    pick = [j - 3, j - 2, j - 1, j, j + 1, j + 2, j + 4, j + 8]
    pick = [p for p in pick if 0 <= p < len(ltx)]
    big = frames(a.ltx, 540, 304)
    strip = Image.new("RGB", (540 * 4, 304 * 2 + 60), (0, 0, 0))
    d = ImageDraw.Draw(strip)
    for i, p in enumerate(pick):
        x, y = (i % 4) * 540, (i // 4) * (304 + 30) + 30
        strip.paste(Image.fromarray(big[p]), (x, y))
        d.text((x + 8, y - 26), f"frame {p} {'REAL' if p < j else 'LTX'}", font=font(20), fill=(255, 255, 255))
    strip.save(f"{a.out}/extend_join_strip.jpg", quality=92)
    json.dump({"extend": res}, open(f"{a.out}/ltx_results_extend.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("insert")
    i.add_argument("--kling", required=True); i.add_argument("--ltx", required=True); i.add_argument("--still", required=True)
    i.add_argument("--ltx-note", default="free, local"); i.add_argument("-o", "--out", required=True)
    e = sub.add_parser("extend")
    e.add_argument("--src", required=True); e.add_argument("--ltx", required=True)
    e.add_argument("--src-frames", type=int, required=True); e.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    insert(a) if a.cmd == "insert" else extend(a)


if __name__ == "__main__":
    main()
