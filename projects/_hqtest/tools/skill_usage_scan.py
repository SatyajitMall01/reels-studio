"""Read-only: count how often each studio tool is named in every reel folder's briefs, logs, JSON and tools.
A name in a log is not proof of a run: read the log before drawing a conclusion.
Usage: ./.venv/bin/python projects/_hqtest/tools/skill_usage_scan.py <out.json>   (run from the repo root)
First used for studio/reviews/skill-usage-audit-2026-12-05.md."""
import pathlib, re, json, sys
ROOT = pathlib.Path("projects")
TOOLS = ["ingest_report", "cine_bake", "analyze_footage", "teardown", "learn_style", "brief-goldfish", "caption_lint",
         "graphic_blocks", "subs_translate", "vo_render", "music_gaps", "pause_map", "pick_sheet", "storyboard",
         "preview_edl", "split_stack", "camera_fidelity", "wipe_compare", "double_exposure", "sound_plan",
         "fused_check", "sfx_fetch", "sfx_prep", "sfx_sync", "earshot", "conform_clip", "gen_video", "text_behind",
         "step_print", "photo_prints", "look_preview", "pregate", "quality_probe", "motion_audit", "render_diff",
         "depth_consistency", "verify_render", "encode_master", "reel-reviewer", "film-emulation", "hyperframes",
         "ae_roundtrip", "watch.py", "transcribe", "beat_analyzer", "studio/styles/"]
EXT = {".md", ".json", ".py", ".sh", ".txt"}
rows = {}
meta = {}
for d in sorted(p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith("_")):
    text = []
    for f in d.rglob("*"):
        if f.is_file() and f.suffix in EXT and f.stat().st_size < 600_000 and "node_modules" not in f.parts \
                and "references" not in f.parts and "transcripts" not in f.parts:
            try:
                text.append(f.read_text(errors="ignore"))
            except Exception:
                pass
    blob = "\n".join(text)
    rows[d.name] = {t: len(re.findall(re.escape(t), blob)) for t in TOOLS}
    pm = d / "project.md"
    m = {}
    if pm.exists():
        s = pm.read_text(errors="ignore")
        for key in ("Status", "Arch version", "Pilot", "Reel type", "Type"):
            mm = re.search(r"^\|\s*" + key + r"\s*\|\s*(.+?)\s*\|\s*$", s, re.M)
            if mm:
                m[key] = mm.group(1)[:70]
    meta[d.name] = m
json.dump({"rows": rows, "meta": meta}, open(sys.argv[1], "w"), indent=0)
for n, m in meta.items():
    print(n, "|", m)
print()
names = list(rows)
print("tool".ljust(18), " ".join(n[:8].ljust(8) for n in names))
for t in TOOLS:
    print(t[:18].ljust(18), " ".join(str(rows[n][t] or ".").ljust(8) for n in names))
