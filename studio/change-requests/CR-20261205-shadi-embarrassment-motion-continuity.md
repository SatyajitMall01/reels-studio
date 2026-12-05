# CR-20261205-shadi-embarrassment-motion-continuity

| Field | Value |
|---|---|
| From reel | `projects/shadi-embarrassment/` |
| Arch version | 0.24.0 |
| Type | script · rule |
| Severity | workaround (the director caught it; it cost a round) |
| Status | open |

## What happened
Review gate 2 passed v3 (PASS WITH FIXES). The director then watched it and said: "every time the frame starts, it's like the video is starting from a still frame and then the frame is animated … the transitions are not very accurate and it feels a little jumpy." The causes, measured afterwards:
- photo holds at shot starts;
- still heads in AI scenes (up to 20 frames);
- frozen tails where a slot outran its scene (up to 15 frames), so 5 cuts went frozen → still;
- a duplicate-frame filter that dropped real frames from slow scenes;
- LTX's 4-frame step cadence (every 4th frame moves about 2×);
- phone clips taken 30 → 24 fps by dropping every 5th frame.

None of this shows on the 2 fps sheets the reviewer reads. `verify_render`'s frozen-stretch flag listed some of these spans, and I marked them "designed".

## Workaround used in the reel
Two scratch measures, then fixes and a re-measure:
- `export_motion.py`: per shot, motion per frame at 192×108 area-averaged (the model's grain drops out); still head and still tail, frozen → still cuts.
- `cadence.py`: the period-4 motion ratio per shot.

Fixes:
- start every scene on its first moving frame;
- slow short scenes with motion-compensated in-betweens instead of freezing;
- even-motion picking for the cadence;
- 30 → 24 by frame blending.

After the fixes: still head/tail 0 frames on every shot, cadence ≤ 1.18. The reviewer also got 12-frame full-rate strips around every cut.

## Proposed change
1. **`scripts/pregate.py`: a motion-continuity row**, from a new `scripts/motion_continuity.py <export> --map <map>`. Per shot:
   - still head and still tail in frames (a run under 40 % of the shot's median motion);
   - exact repeats;
   - the period-4 cadence ratio.

   Per cut: FAIL when both sides are still (frozen → still). WARN for a head or tail of 6 frames or more, and for cadence above 1.3, unless the shot is listed `--designed`. Thresholds from this reel: the director noticed 10–20-frame holds; cadence 1.6–2.1 read as "jumpy".
2. **`review-gate.md`: full-rate cut strips** (6 frames before and 6 after each cut) for the reviewer, with the rule that motion at cuts is judged on these, never on 2 fps sheets.
3. **`premiere-mcp-reality.md` / effects-playbook §C:** a scene shorter than its slot is retimed, never held on its last frame; fast moves (a head-drop, a hand wave) play at real speed, because minterpolate smears them.
