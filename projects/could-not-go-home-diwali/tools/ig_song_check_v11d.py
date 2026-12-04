"""v11d (reel-local, 2026-11-16): hear the ambience under the song the reel was actually posted with.

Director, Checkpoint 2 on v11c: "I like the auto sound; how is it working with the audio in the actual IG? I have
used a different audio track." The ambience bed (audio/ambience_v11.wav) was levelled under the guide (the
reference's "Telephones"); the posted reel carries Instagram's "Maa Trending Version" (deliver/PACKAGE.md), which
can't be exported from Instagram. So the director screen-records the posted reel with sound, and this tool:

1. syncs the recording to the posted picture (deliver/could-not-go-home-diwali_IG.mp4 = v10d, same cut timings as
   v11d) by cross-correlating frame-to-frame brightness changes (the cuts), so the IG interface doesn't matter;
2. cuts the song out of the recording from the reel's first frame for 33.92 s → audio/guide_ig_maa.wav
   (a guide copy, CLAUDE.md §4c: archive and checks only, never posted);
3. measures the song's loudness in each ambience spot and reports how far the bed sits under it;
4. writes a phone check: v11d picture + song + ambience (renders/previews/..._v11d_IG_song_check_phone.mp4) and an
   A/B of the three spots, song alone then song + ambience (..._v11d_IG_song_AB_phone.mp4).
Usage (reel folder): ../../.venv/bin/python tools/ig_song_check_v11d.py <screen recording> [--amb-gain-db 0]
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np

REEL = 33.92
POSTED = Path("deliver/could-not-go-home-diwali_IG.mp4")
PIC = Path("renders/exports/could-not-go-home-diwali_v11d.mp4")
AMB = Path("audio/ambience_v11.wav")
SPOTS = [(0.0, 4.68, "auto engine (01-03)"), (17.04, 20.56, "distant crackers (12)"), (28.52, 31.72, "sparkler hiss (19)")]


def luma_curve(path, fps=25, w=72, h=128):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={fps},scale={w}:{h}:flags=area",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    # central band only (the reel's own picture; IG's buttons and caption sit at the edges)
    return a[:, int(h * 0.3):int(h * 0.7), int(w * 0.1):int(w * 0.75)]


def find_offset(rec, ref, fps=25):
    def sig(a):
        d = np.abs(np.diff(a, axis=0)).mean((1, 2))
        return (d - d.mean()) / (d.std() + 1e-6)
    s, r = sig(rec), sig(ref)
    if len(s) < len(r):
        raise SystemExit(f"recording ({len(s) / fps:.1f} s) is shorter than the reel ({len(r) / fps:.1f} s)")
    best = max(range(len(s) - len(r) + 1), key=lambda k: float(np.dot(s[k:k + len(r)], r)))
    score = float(np.dot(s[best:best + len(r)], r)) / len(r)
    return (best + 1) / fps, score  # +1: diffs start at frame 1


def loud(path, ss=None, t=None):
    cmd = ["ffmpeg", "-v", "info", "-nostats"]
    if ss is not None:
        cmd += ["-ss", f"{ss}", "-t", f"{t}"]
    cmd += ["-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    tail = err[err.rfind("Summary:"):]
    get = lambda key: float(tail.split(key)[1].split()[1]) if key in tail else float("nan")
    return {"I": get("I:"), "peak": get("Peak:")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("recording")
    ap.add_argument("--amb-gain-db", type=float, default=0.0, help="trim on the ambience bed for the check mix")
    a = ap.parse_args()

    off, score = find_offset(luma_curve(a.recording), luma_curve(POSTED))
    print(f"reel starts at {off:.2f} s in the recording (match score {score:.2f}; > 0.5 is a clear lock)")
    song = Path("audio/guide_ig_maa.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{off}", "-t", f"{REEL}", "-i", a.recording, "-vn",
                    "-ac", "2", "-ar", "48000", "-c:a", "pcm_s24le", str(song)], check=True)

    rep = {"offset_s": off, "match_score": score, "song_whole": loud(song), "spots": []}
    for s0, s1, lab in SPOTS:
        sg, am = loud(song, s0, s1 - s0), loud(AMB, s0, s1 - s0)
        rep["spots"].append({"spot": lab, "t": [s0, s1], "song_LUFS": sg["I"], "amb_LUFS": am["I"] + a.amb_gain_db,
                             "amb_under_song_LU": sg["I"] - (am["I"] + a.amb_gain_db)})
    Path("analysis/v11d/ig_song_check.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))

    g = f"volume={a.amb_gain_db}dB"
    out = Path("renders/previews/could-not-go-home-diwali_v11d_IG_song_check_phone.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(PIC), "-i", str(song), "-i", str(AMB), "-filter_complex",
                    f"[2:a]{g}[b];[1:a][b]amix=inputs=2:normalize=0:duration=first[m]", "-map", "0:v", "-map", "[m]",
                    "-c:v", "libx264", "-profile:v", "high", "-b:v", "6M", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-b:a", "192k", "-t", f"{REEL}", str(out)], check=True)
    print("->", out)

    # A/B: each spot twice, song alone, then song + ambience, with a label
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 40)
    ab = Path("renders/previews/could-not-go-home-diwali_v11d_IG_song_AB_phone.mp4")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); parts = []
        for i, (s0, s1, lab) in enumerate(SPOTS):
            for with_amb in (False, True):
                png = td / f"l{i}{with_amb}.png"
                im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
                ImageDraw.Draw(im).text((70, 380), ("SONG + ambience: " if with_amb else "SONG only: ") + lab,
                                        font=font, fill=(245, 230, 200, 255))
                im.save(png)
                o = td / f"p{i}{with_amb}.mp4"
                mix = f"[2:a]{g}[b];[1:a][b]amix=inputs=2:normalize=0:duration=first[m]" if with_amb else "[1:a]anull[m]"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0}", "-t", f"{s1 - s0}", "-i", str(PIC),
                                "-ss", f"{s0}", "-t", f"{s1 - s0}", "-i", str(song),
                                "-ss", f"{s0}", "-t", f"{s1 - s0}", "-i", str(AMB), "-i", str(png),
                                "-filter_complex", f"[0:v][3:v]overlay=0:0[v];{mix}", "-map", "[v]", "-map", "[m]",
                                "-c:v", "libx264", "-b:v", "6M", "-pix_fmt", "yuv420p", "-r", "25",
                                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(o)], check=True)
                parts.append(o)
        lst = td / "l.txt"; lst.write_text("".join(f"file '{p}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                        str(ab)], check=True)
    print("->", ab)


if __name__ == "__main__":
    main()
