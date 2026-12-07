"""HQ test tool, 2026-12-05: how well an image-to-video clip keeps the people of its source photo.

For each clip it measures, against a reference (the photo, or a plate of the photo with a camera move in it):
  - face match: correlation of each face box in frame n with the same box in the reference's frame n
    (blurred grey, 1.0 = unchanged). A face that turns or laughs lowers it too, so this is a proxy:
    the 100 % crops on the sheet are the judge of identity.
  - motion: mean change between neighbouring frames, in 8-bit levels, for the frame and for each face box.
  - edge hold (with --control): the share of the control clip's edge pixels that have an edge of the output
    within 3 px, per frame.
It writes identity.json, identity.md and identity_sheet.jpg. Nothing is uploaded.

Usage:
  ltx_identity_check.py -o OUT --boxes "left:110,10,180,180;mid:570,10,180,180" \
      --clip NAME=CLIP.mp4,REF[,CONTROL.mp4] [--clip ...]
REF is a still (png/jpg) or a clip with one frame per output frame.
"""
import argparse
import json
import pathlib
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1280, 704


def frames(path, vf=""):
    """All frames of a clip (or a still) as uint8 RGB, scaled to W x H."""
    chain = f"scale={W}:{H}:flags=bicubic" + (f",{vf}" if vf else "")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", chain, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def grey(rgb):
    return rgb.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)


def blur(g, r=2):
    return np.asarray(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)


def ncc(a, b):
    a, b = a - a.mean(), b - b.mean()
    d = float(np.sqrt((a * a).sum() * (b * b).sum()))
    return float((a * b).sum() / d) if d > 1e-6 else 0.0


def dilate(mask, k=7):
    return np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(k))) > 127


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--boxes", required=True, help='"name:x,y,w,h;..." in the 1280x704 frame')
    ap.add_argument("--clip", action="append", required=True, help="NAME=CLIP,REF[,CONTROL]")
    ap.add_argument("--edges", default="format=gray,edgedetect=mode=canny:low=0.1:high=0.4")
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    boxes = {}
    for part in a.boxes.split(";"):
        name, nums = part.split(":")
        boxes[name] = tuple(int(v) for v in nums.split(","))

    report, rows = {}, []
    for spec in a.clip:
        name, rest = spec.split("=", 1)
        parts = rest.split(",")
        clip, ref = parts[0], parts[1]
        control = parts[2] if len(parts) > 2 else None
        f = frames(clip)
        n = len(f)
        r = frames(ref)
        if len(r) == 1:
            r = np.repeat(r, n, axis=0)
        r = r[:n]
        g = np.stack([grey(x) for x in f])
        gr = np.stack([grey(x) for x in r])
        picks = [1, n // 4, n // 2, 3 * n // 4, n - 1]
        rec = {"clip": clip, "ref": ref, "frames": n, "picks": picks, "faces": {}}
        step = np.abs(np.diff(g, axis=0))
        rec["motion_frame"] = round(float(step.mean()), 3)
        rec["change_from_first_at_end"] = round(float(np.abs(g[-1] - g[0]).mean()), 2)
        for bn, (x, y, w, h) in boxes.items():
            sims = [ncc(blur(g[i, y:y + h, x:x + w]), blur(gr[i, y:y + h, x:x + w])) for i in range(n)]
            below = next((i for i, s in enumerate(sims) if s < 0.8), None)
            rec["faces"][bn] = {
                "match_at_picks": [round(sims[i], 3) for i in picks],
                "match_min": round(min(sims[1:]), 3),
                "match_mean": round(float(np.mean(sims[1:])), 3),
                "first_frame_below_0.8": below,
                "motion": round(float(step[:, y:y + h, x:x + w].mean()), 3),
            }
        if control:
            ce = frames(control)[:n, :, :, 0] > 127
            oe = frames(clip, a.edges)[:, :, :, 0] > 127
            hold = []
            for i in range(1, min(n, len(ce))):
                tot = int(ce[i].sum())
                hold.append(float((ce[i] & dilate(oe[i])).sum() / tot) if tot else 0.0)
            rec["edge_hold_mean"] = round(float(np.mean(hold)), 3)
            rec["edge_hold_end"] = round(hold[-1], 3)
            rec["control"] = control
        report[name] = rec

        # one sheet row: five frames, then for each face the reference crop and the clip's crop at start, middle, end
        tw, th = 384, 211
        cells = [Image.fromarray(f[i]).resize((tw, th), Image.LANCZOS) for i in picks]
        face_cells = []
        for bn, (x, y, w, h) in boxes.items():
            face_cells.append(Image.fromarray(r[0, y:y + h, x:x + w]))
            for i in (picks[0], picks[2], picks[4]):
                face_cells.append(Image.fromarray(f[i, y:y + h, x:x + w]))
        fh = max(c.height for c in face_cells)
        row_w = max(tw * len(cells), sum(c.width for c in face_cells) + 12 * len(boxes))
        row = Image.new("RGB", (row_w, 18 + th + 14 + fh), (16, 16, 16))
        d = ImageDraw.Draw(row)
        d.text((4, 3), f"{name}: frames {picks} of {n}", fill=(235, 235, 235))
        for k, c in enumerate(cells):
            row.paste(c, (k * tw, 18))
        xx = 0
        for k, c in enumerate(face_cells):
            if k % 4 == 0 and k:
                xx += 12
            row.paste(c, (xx, 18 + th + 14))
            if k % 4 == 0:
                d.text((xx + 3, 18 + th + 1), f"{list(boxes)[k // 4]}: photo | start | middle | end (100 %)", fill=(235, 235, 235))
            xx += c.width
        rows.append(row)

    sheet = Image.new("RGB", (max(x.width for x in rows), sum(x.height for x in rows) + 6 * (len(rows) - 1)), (0, 0, 0))
    yy = 0
    for x in rows:
        sheet.paste(x, (0, yy))
        yy += x.height + 6
    sheet.save(out / "identity_sheet.jpg", quality=90)
    (out / "identity.json").write_text(json.dumps(report, indent=1))

    md = ["| Clip | Frame motion | Change from first frame at end | Edge hold (mean / end) | "
          + " | ".join(f"{b}: match min / mean, motion" for b in boxes) + " |",
          "|---|---|---|---|" + "---|" * len(boxes)]
    for name, rec in report.items():
        eh = f"{rec['edge_hold_mean']} / {rec['edge_hold_end']}" if "edge_hold_mean" in rec else "—"
        md.append(f"| {name} | {rec['motion_frame']} | {rec['change_from_first_at_end']} | {eh} | "
                  + " | ".join(f"{v['match_min']} / {v['match_mean']}, {v['motion']}" for v in rec["faces"].values()) + " |")
    (out / "identity.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
