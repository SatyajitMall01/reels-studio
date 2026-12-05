#!/usr/bin/env python3
"""shadi-embarrassment: assemble the scratch radio edit (sound only) from the VO lines, the real clip audio and the two
music cues, and write the timing skeleton EDL v1 will start from.

Usage: .venv/bin/python projects/shadi-embarrassment/tools/radio_edit.py [--vo-dir audio/vo/scratch] [-o renders/previews/radio]
Events are (reel_time_s, kind, source, src_in, src_out_or_None, gain). Times are the scratch plan; the clone keeps the
same order and re-times from its own line lengths (the script recomputes starts from each line's real duration).
"""
import argparse, json, subprocess, wave
from pathlib import Path

REEL = Path(__file__).resolve().parent.parent
ROOT = REEL.parent.parent
MUSIC1 = ROOT / "assets/music/kevin-macleod-investigations-ccby3.mp3"
MUSIC2 = ROOT / "assets/music/pachelbel-canon-3violini-fischer-ccby4.ogg"
CLIP26 = REEL / "raw/album/61c9c431363a4bd79a92958b3378be17.mov"
CLIP27 = REEL / "raw/album/fd1b10af0a444f06a13f1c91e9b71f7b.mov"
CLIP29 = REEL / "raw/album/VID20230506202505.mp4"

# page plan: (page, [items]); an item is ("vo", id, gap_after) or ("clip", path, in, out, gain, gap_after) or ("hold", s)
PLAN = [
    ("OPEN",    [("hold", 0.6), ("vo", "01_open1", 0.4), ("vo", "02_open2", 0.4), ("hold", 1.0)]),           # stamp HEAVILY EDITED
    ("2015",    [("hold", 0.8), ("vo", "03_y2015", 0.6)]),        # the date types first
    ("NEEND",   [("hold", 0.3), ("vo", "04a_neend1", 0.3), ("vo", "04b_neend1", 0.2), ("hold", 3.3),        # cat: real + AI
                 ("vo", "05_neend2", 0.4), ("hold", 0.9)]),                                                  # stamp CONFIRMED
    ("FASHION", [("hold", 0.3), ("vo", "06_fashion1", 0.3), ("hold", 1.9), ("vo", "07_fashion2", 0.4), ("hold", 0.9)]),
    ("ACTING",  [("hold", 0.3), ("vo", "08_acting1", 0.2), ("hold", 3.6), ("vo", "09_acting2", 0.4), ("hold", 0.9)]),
    ("DANCE",   [("hold", 0.3), ("vo", "10_dance1", 0.2), ("clip", CLIP26, 0.0, 2.5, 1.0, 0.0), ("clip", CLIP27, 0.0, 1.2, 1.0, 0.2),
                 ("vo", "11_dance2", 0.4), ("hold", 0.8)]),
    ("BRACES",  [("hold", 0.3), ("vo", "12_braces", 0.4), ("hold", 1.1)]),
    ("STANDUP", [("hold", 0.3), ("vo", "13_standup1", 0.3), ("clip", CLIP29, 105.3, 112.6, 3.0, 0.3),
                 ("vo", "14_standup2", 0.4), ("hold", 0.8)]),
    ("BUT",     [("silence", 1.0)]),                                                                         # music out
    ("TURN",    [("hold", 0.3), ("vo", "15_turn1", 1.1), ("vo", "16_turn2", 2.2)]),
    ("END",     [("hold", 0.3), ("vo", "17_end1", 0.4), ("vo", "18_end2", 0.5), ("hold", 3.7)]),            # TERMS ACCEPTED, fine print
]


def wav_dur(p: Path) -> float:
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vo-dir", default="audio/vo/scratch")
    ap.add_argument("-o", "--out", default="renders/previews/radio")
    ap.add_argument("--name", default="radio_scratch", help="output and timing-file stem")
    ap.add_argument("--music-from", default="OPEN", help="page where music 1 enters (OPEN = from the first frame)")
    ap.add_argument("--m1", help="music 1 file (default: Investigations)")
    ap.add_argument("--m1-in", type=float, default=0.09, help="music 1 source in-point, s")
    ap.add_argument("--m2", help="music 2 file (default: Pachelbel)")
    ap.add_argument("--m2-in", type=float, default=0.07, help="music 2 source in-point, s")
    ap.add_argument("--duck", action="store_true", help="duck the music under the voice (sidechain) instead of one fixed level")
    a = ap.parse_args()
    vo_dir, out = REEL / a.vo_dir, REEL / a.out
    out.mkdir(parents=True, exist_ok=True)
    t, events, pages = 0.0, [], []
    cue1_end = None
    for page, items in PLAN:
        p0 = t
        for it in items:
            if it[0] in ("hold", "silence"):
                t += it[1]
                if it[0] == "silence":
                    cue1_end = p0
            elif it[0] == "vo":
                f = vo_dir / f"{it[1]}.wav"; d = wav_dur(f)
                events.append({"t": round(t, 3), "kind": "vo", "id": it[1], "file": str(f), "dur": round(d, 3), "page": page})
                t += d + it[2]
            elif it[0] == "clip":
                _, f, i0, i1, g, gap = it
                events.append({"t": round(t, 3), "kind": "clip", "file": str(f), "in": i0, "out": i1, "gain": g, "dur": i1 - i0, "page": page})
                t += (i1 - i0) + gap
        pages.append({"page": page, "start": round(p0, 3), "end": round(t, 3), "len": round(t - p0, 3)})
    total = t
    turn_start = next(p["end"] for p in pages if p["page"] == "BUT")

    # one ffmpeg graph: each event delayed into place; music 1 ducked under clips, out at the silence; music 2 from the turn
    args, chains, labels = ["ffmpeg", "-v", "error", "-y"], [], []
    for i, e in enumerate(events):
        if e["kind"] == "vo":
            args += ["-i", e["file"]]
            chains.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(e['t']*1000)}:all=1[e{i}]")
        else:
            args += ["-ss", str(e["in"]), "-t", str(e["dur"]), "-i", e["file"]]
            chains.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={e['gain']},afade=t=in:d=0.05,"
                          f"afade=t=out:st={e['dur']-0.08}:d=0.08,adelay={int(e['t']*1000)}:all=1[e{i}]")
        labels.append(f"[e{i}]")
    n = len(events)
    duck = "+".join(f"between(t,{e['t']-0.1:.2f},{e['t']+e['dur']+0.1:.2f})" for e in events if e["kind"] == "clip")
    m_start = next(p["start"] for p in pages if p["page"] == a.music_from)       # music 1 can enter after the intro
    m_len = cue1_end - m_start
    base1, base2 = (0.40, 0.45) if a.duck else (0.24, 0.30)                    # with ducking, the gaps can sit higher
    args += ["-ss", f"{a.m1_in:.3f}", "-t", f"{m_len:.3f}", "-i", str(a.m1 or MUSIC1)]
    chains.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume='if({duck},0.04,{base1})':eval=frame,"
                  f"afade=t=in:d={0.6 if m_start > 0 else 0.01},afade=t=out:st={m_len-0.12:.3f}:d=0.12,"
                  f"adelay={int(m_start*1000)}:all=1[m1]")
    args += ["-ss", f"{a.m2_in:.3f}", "-t", f"{total - turn_start + 1.5:.3f}", "-i", str(a.m2 or MUSIC2)]
    chains.append(f"[{n+1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={base2},"
                  f"afade=t=out:st={total - turn_start - 0.5:.3f}:d=2.0,adelay={int(turn_start*1000)}:all=1[m2]")
    if a.duck:
        # voice bus keys a compressor on each music cue: about −18…−22 dB under speech, back up in the gaps (CLAUDE.md §3 A3)
        chains.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,asplit=3[vo][k1][k2]")
        chains.append("[m1][k1]sidechaincompress=threshold=0.015:ratio=12:attack=30:release=350:makeup=1[m1d]")
        chains.append("[m2][k2]sidechaincompress=threshold=0.015:ratio=8:attack=40:release=500:makeup=1[m2d]")
        chains.append("[vo][m1d][m2d]amix=inputs=3:normalize=0:duration=longest,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    else:
        labels += ["[m1]", "[m2]"]
        chains.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    wav = out / f"{a.name}.wav"
    subprocess.run(args + ["-filter_complex", ";".join(chains), "-map", "[out]", "-ar", "48000", "-c:a", "pcm_s16le", str(wav)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-c:a", "aac", "-b:a", "192k", str(out / f"{a.name}.m4a")], check=True)
    json.dump({"total_s": round(total, 3), "cue1_end_s": round(cue1_end, 3), "turn_start_s": round(turn_start, 3),
               "pages": pages, "events": events}, open(REEL / f"analysis/{a.name}_timing.json", "w"), indent=1)
    for p in pages:
        print(f"{p['page']:8} {p['start']:6.2f} – {p['end']:6.2f}  ({p['len']:.2f} s)")
    print(f"total {total:.2f} s · cue 1 ends {cue1_end:.2f} s · Pachelbel from {turn_start:.2f} s → {out / (a.name + ".m4a")}")


if __name__ == "__main__":
    main()
