# Premiere MCP: what actually works

Verified by the `my-reel` pilot on **Premiere 26.5.2 + adobe-premiere-pro-mcp 1.2.9** (2026-10-16). When either version changes, re-test the ❌ rows and update this file. Bugs are drafted for upstream in `studio/upstream/premiere-mcp-issues.md`.

## Rule 1: verify by render, never by the tool's reply
Many tools return `success`, `deleted: true` or `accepted_unverified` without doing the work. After every colour, transition, opacity, blend or audio change:
1. **Export a still**: `export_frame` with **no `format` argument**.
2. **Check it**:
   - numerically: luma, saturation, and `ffmpeg -af volumedetect` for audio;
   - and by eye.

Structural edits are checked with `get_timeline_gaps` / `get_timeline_summary` (CLAUDE.md §2.4).

## Rule 2: read script results through a file
`execute_extendscript` and `evaluate_expression` always return `"undefined"`. Make the script write its result, then read the file with Bash:

```javascript
var f = new File("/Users/<you>/Documents/reels-studio/projects/<reel>/analysis/_es_out.txt");
f.encoding = "UTF-8";  // before open(): without it, non-ASCII text (Lumetri property names) wrote 0 bytes (reported: puja-night-2, 2026-10-18)
f.open("w"); f.write(JSON.stringify(result)); f.close();
```
`in`, `new`, `class`, `default` and `delete` are reserved words in ExtendScript. One of them as a bare object key (`{in: 1.2}`) fails the whole script with only "ExtendScript execution failed via CEP evalScript()": no line number, no output file, and `node --check` accepts it. Quote the key: `{"in": 1.2}` (reported: puja-night-2, 2026-10-18; could-not-go-home-diwali, 2026-11-12).

## Tool status

| Tool | Status | Use instead |
|---|---|---|
| `verify_premiere_connection`, `list_sequences`, `add_to_timeline_batch`, `create_bin`, `duplicate_sequence`, `set_override_frame_rate`, `set_clip_rotation`, `remove_from_timeline`, `get_timeline_gaps`, `get_clip_properties`, `list_clip_effects`, `save_project` | ✅ works as documented | — |
| `import_folder` | ❌ `targetBin.importFiles is not a function` | ExtendScript: `app.project.importFiles(paths, true, targetBin, false)` |
| `import_media` with `binName` | ⚠️ imports, but into the project root | Import with the snippet above, or move afterwards (`item.moveBin(bin)`) |
| `delete_multiple_project_items` | ❌ `deleteResults.filter is not a function` | Temp-bin delete (below) |
| `delete_project_item` (footage) | ❌ says `deleted: true`, item stays | Temp-bin delete (below) |
| `execute_extendscript`, `evaluate_expression` | ⚠️ run, but return `"undefined"` | Rule 2 |
| `export_frame` with `format:"png"`, or into a folder that doesn't exist | ❌ `Illegal Parameter type` (same error for both) | Omit `format`; create the folder first |
| `color_correct` | ⚠️ writes only Contrast, Temperature, Tint. Brightness/Highlights/Shadows are ignored. `saturation` lands as 0 **and** zeroes Creative Saturation, so the clip turns **black & white**. It also writes its temperature and tint into HSL Secondary (props 101, 102), not only Basic (14, 15) (reported: puja-night-2, 2026-10-18) | Lumetri recipe (below). Never pass `saturation`. puja-night-2 set props 101 and 102 back to 0 after the call; their effect on the picture wasn't measured |
| `set_effect_property` | ⚠️ sets only the **first** property with that name. Lumetri has 3 × "Saturation", 2 × "Intensity", 2 × "Contrast" | Set by occurrence in ExtendScript |
| `add_adjustment_layer` | ❌ makes a transparent PNG, not an adjustment layer. No scripting API for adjustment layers exists | Director makes one by hand (below) |
| `apply_lut` | ❌ reports success, loads nothing (custom `.cube` can't be loaded by script) | A look with a built-in preset: `app.project.applyLumetriPreset("<preset name>")` on the selected clip (325 built-ins: `getAllLumetriPresetsList()`). Any other look: the director picks it in Creative → Look. **Never write the Lumetri `Look` slot**: it's a dropdown index, and later writes change the number, not the look (effects-playbook §A3) |
| `set_blend_mode` | ❌ `Illegal Parameter type` | Set `Opacity.properties[1]` with the enum below |
| `add_transition`, `add_transition_to_clip` | ❌ lands one cut off, returns `accepted_unverified` | QE snippet (below) |
| Opacity keyframes on a clip interpreted to another fps | ❌ didn't render (Motion keyframes did) | Dip to Black transition for fades |
| `set_clip_volume {volumeDb}` | ❌ writes linear 0 → silent | Level formula (below) |
| `slip_edit` | ⚠️ `offset` ignored | Use `deltaSeconds` |
| `razor_timeline_at_time` with `audioTrackIndices: []` | ⚠️ empty array = **all** audio tracks | List the tracks you mean |
| `speed_change` | ⚠️ keeps the timeline duration and changes the source span (2.0 = twice the source) | Speed-ramp recipe in playbook §C |
| A speed-changed clip's `inPoint` / `outPoint` (QE `setSpeed`) | ⚠️ read and write **source time ÷ speed**. Writing raw source seconds moved both in-points (goddess round 10) | Write source ÷ speed, then check source = DOM value × speed |
| Scale keyframes on a speed-changed clip | ❌ didn't run the full ramp (goddess v10: C051 still at 0.56 Scale partway through) | Slow-mo through After Effects (playbook §C), swapped in at 100 % speed, with the push keyed on that clip |
| Keyframes on a track item by script (Motion Scale; Lumetri Exposure, prop 19, with `setTimeVarying(true)`, `addKey`, `setValueAtKey`) | ⚠️ key times are **source (media) time**, not sequence time (reported: puja-night-2, 2026-10-18). On a 91.25 % clip, Exposure keys at `inPoint` and `inPoint + 1.0` ramped over ≈ 1 s of the reel (same reel, per-frame luma on the export); the row above is where Scale keys failed | `t.seconds = clip.inPoint.seconds + offset`, then check a still at each end of the ramp |
| Optical Flow (QE `setTimeInterpolationType(2)`) | ⚠️ falls back to frame blends on fast or crossing motion: a doubled arm and a sharp/soft pulse on a 25 fps night crowd (goddess v10) | After Effects Timewarp (`after-effects.md`) |
| `set_time_interpolation` | ⚠️ only calls QE `setFrameBlend(bool)`, whatever mode is passed (reported: puja-night-2, 2026-10-18) | QE `item.setTimeInterpolationType(n)`, then read `timeInterpolationType` back. 2 = Optical Flow (row above); 1 = Frame Blending, which removed the repeated frames of a 92.4 % retime (same reel); 0 = frame sampling, assumed and not measured |
| `freeze_frame` | untested: no reel's notes name it | A hold that worked (reported: puja-night-2, 2026-10-18): razor both ends, naming the tracks so the music isn't cut, then `speed_change {speed: 0.01}` on the middle piece, which holds its first frame. The frame scan reports the span "frozen", so list it as designed. On a Warp clip the hold jumped ≈ 25 px (same reel: the hold piece isn't stabilised) |
| `get_encoder_presets` | ⚠️ finds no factory presets | Built-in `.epr` paths (below) |
| `create_sequence` | ⚠️ needs an `.sqpreset` | `create_sequence_from_clips` on a clip with the target size and fps |
| `exportAsMediaDirect` / `export_sequence` | ⚠️ correct picture. **Silent audio** only in the my-reel pilot (both H.264 presets below, −91 dB, tracks unmuted; cause unknown). With audio since, by each reel's own log: the ProRes 422 preset on kolkata v1 and on men-sit-alone v5 (a 4K, 30 s master in 15 s; reported 2026-11-29), and the H.264 High Bitrate preset on puja-night-2 v1. So the preset doesn't explain the pilot's silence | Always check audio after export. Fallback: `scripts/mix_from_edl.py` |
| `applyLumetriPreset` on a clip that **already has a Lumetri** | ⚠️ adds a second Lumetri and inserts it **before** the old one; the `Look` slot reads 1 after any preset (kolkata v7: intensity 30 landed on the old, look-less Lumetri, so the look rendered at 100 %) | Find the look's Lumetri by `Look` ≠ 0 or a non-empty look path (prop 32), never by position; or apply the preset to a layer with no Lumetri |
| QE `addTransition` where the clip has no media past its out-point (or before its in-point) | ⚠️ silently makes a shorter, one-sided transition: 5–6 of 10 frames, ending on the cut (kolkata C076) | Read back `transitions[j].start/end` and flag any shorter than asked |
| `setInPoint` + `overwriteClip` | ⚠️ landed 1 frame early on 2 of 26 video clips and on audio (kolkata v2, v3, v6). On an audio-only item (the music MP3), `setInPoint(x, 4)` was silently ignored and `setInPoint(x, 2)` (2 = audio) worked (reported: puja-night-2, 2026-10-18) | In-point read-back (snippet below), on every placed clip, the music included |
| `stabilize_clip` (Warp Stabilizer) | ⚠️ applies, and on kolkata (3 clips) analysed by itself. `AnalysisStatusCounter` 104 = running, 408 = done; the property name carries the auto-scale ("Auto-scale (103.1%)"). Changing Smoothness after analysis doesn't re-solve. Reported since, not re-tested by HQ: status 201 = never analysed; the `method` argument is ignored, and Warp's default Method is Subspace Warp, which bends the picture; a Method change after analysis doesn't re-solve either (could-not-go-home-diwali, 2026-11-10). In one pass it started analysis on only 7 of 25 clips (puja-night-2, 2026-10-18), and 4 of 11 analysed when QE set properties on all of them in one loop (diwali) | One clip at a time (Warp snippet below), and never a second call on the same clip. Wait for 408 before exporting, then check a frame of every Warp clip: 408 doesn't prove a solve |
| Gaussian Blur (Premiere 2026, `AE.Impact_Blur_FX`) | ⚠️ the size property is **Amount**; scripts looking for "Blurriness" fail with `null is not an object` | Find properties by `displayName` "Amount" |
| Wonder Glow, Echo Glow, Edge Glow, VR Glow, Alpha Glow (new in 2026) | untested | Soft bloom: the V2 highlight-copy recipe (effects-playbook §A4) |
| `$.evalFile` on a missing or empty file | ⚠️ fails silently | Check the file exists and is non-empty before running it |
| `add_track {position: "below"}` | ⚠️ inserts at index 0 and shifts every audio track (A1 becomes A2 …), so a script that mutes `audioTracks[2]` for the `_IG` export would mute the SFX, not the music (reported: puja-night-2, 2026-10-18) | `position: "above"` (appends), then read the track list back |
| QE `exportFramePNG("00;00;SS;FF", path)` on `qe.project.getActiveSequence()` | reported to work: 14 stills from one script in ~3 s (puja-night-2, 2026-10-18); the full composite at sequence size, V3 look and V5 included, in loops of 6–49 settings (men-sit-alone, 2026-11-29) | Use it for a batch of check stills; `export_frame` for a single one |
| `ProjectItem.refreshMedia()` after a file is re-rendered under the same name | ⚠️ **two reports disagree; untested by HQ.** puja-night-2 (2026-10-18): it picked up a re-rendered `.mov` with the same frame count, when run after the render had finished. uski-aankhein (2026-10-21): it returned true, then the V2 Screen overlay rendered wrong (frame luma 0.376, against 0.249 expected) | Until it is tested: render to a new file name, then `ProjectItem.changeMediaPath(path, true)`, which keeps the clip's effects and is safe only when one sequence uses the item (reported: men-sit-alone, 2026-11-29), or import fresh and re-place (uski-aankhein). Check a still either way |
| `Sequence.clone()` | ⚠️ names the copy "<name> Copy"; masks and effects carry over (reported: men-sit-alone, 2026-11-29) | Rename the copy, then `openSequence` it before QE tools (CLAUDE.md §2.6) |
| ffmpeg ProRes 4444 alpha overlays (`prores_ks`, yuva444p12le) | ⚠️ partial alpha composites weaker than the file says: 0.97 rendered as ≈ 0.87, 1.0 as full (reported: puja-night-2, 2026-10-18). "Composite in linear color" is on by default in new 4K sequences, so fades and soft edges blend in linear light (reported: men-sit-alone, 2026-11-29) | Full-opacity cores for masks and type. Check every soft edge and fade on a still. men-sit-alone's end fade: an opaque black clip with per-frame Opacity keys of 1 − w^2.4 (CR-20261129 lumetri-calibration, addendum) |

## Snippets

**Delete project items (temp bin):**
```javascript
var tmp = app.project.rootItem.createBin("_delete_me");
// for each item to delete: item.moveBin(tmp);
tmp.deleteBin();
```
Then confirm with `list_project_items`.

**Lumetri primary correction (per clip):**
1. One `color_correct` call with only `contrast`, `temperature` and `tint`. That creates the clip's single Lumetri.
2. Then use ExtendScript to set the rest by property **occurrence** inside that Lumetri, and write the values to the file per Rule 2:
   - Exposure is in **stops** (e.g. +0.5);
   - Highlights and Shadows;
   - Basic Saturation is **0–200** (100 = neutral);
   - set **Creative Saturation = 100**, or the clip may stay desaturated.

Property indices on one Lumetri (26.5.2; reported: puja-night-2, 2026-10-18; the same indices in `projects/we-never-treated-her-like-a-goddess/analysis/_es_out_v3map.txt`): 14 Temperature · 15 Tint · 16 Basic Saturation · 19 Exposure · 20 Contrast · 21 Highlights · 22 Shadows · 23 Whites · 24 Blacks · 38 Look Intensity · 40 Faded Film · 42 Vibrance · 43 Creative Saturation · 101, 102 HSL Secondary Temperature, Tint · 110–113 Vignette Amount, Midpoint, Roundness, Feather. Check `displayName` at the index before writing.

Without `color_correct` (reported: puja-night-2 v5, 30 clips; men-sit-alone): QE `qeItem.addVideoEffect(qe.project.getVideoEffectByName("Lumetri Color"))` adds exactly one Lumetri (also "ASC CDL") with none of `color_correct`'s side effects; every value is then set through the DOM. It is still an effect that can't be removed, so check `list_clip_effects` first.

**Lumetri numeric behaviour (26.5.2)** (reported: men-sit-alone, 2026-11-29: a 4913-patch chart, 49 settings, one still each by QE `exportFramePNG`; error = mean over the chart, /255; not re-measured by HQ):

| Control | Behaviour | Model error |
|---|---|---|
| Exposure < 0 | linear-light gain, gamma 2.4: `(x^2.4 · 2^E)^(1/2.4)` | 0.07–0.24 |
| Exposure > 0 | gain plus a highlight roll-off, not a gain (E = +1: 0.75 → 0.886) | 3–10 for a pure gain |
| Temperature, Tint | display-space per-channel gains. Per 100 units, log gain ≈ R +0.25 / B −0.32 (Temperature); R and B +0.30 / G −0.12 (Tint) | 0.2–0.35 |
| Basic Saturation ≤ 100 | linear-light (2.4), Rec.709 luma | 0.25 |
| Basic Saturation > 100 | no simple model fits; the reel used ASC CDL Saturation instead | — |
| Whites | display gain (+30 → × 1.091, −20 → × 0.943) | 0.25 |
| Shadows | about a per-channel tone curve (+50: 0.125 → 0.184, 0.5 → 0.557) | 0.8–2.5 |
| ASC CDL | the exact ASC formula in display space: clamp ≥ 0 after slope and offset, then power, then Rec.709 saturation | 0.29 |
| Lumetri, then ASC CDL | Lumetri is processed first, though `components` lists ASC CDL first | 0.25 |
| Vignette Amount | strong at any visible value: −0.05 ≈ corners 0.93, edge-mid 0.97; −1 ≈ corners 0.66 | — |

`components` lists a clip's effects **newest first** after Opacity and Motion, and they render in add order: Lumetri → ASC CDL → Lumetri → Lumetri lists as newest Lumetri, Lumetri, ASC CDL, first Lumetri. Find an instance by add order (reverse list order), never by list position: a script that went by position overwrote two primaries (reported: men-sit-alone, 2026-11-29).

**Blend mode** (`clip.components["Opacity"].properties[1].setValue(n, true)`), alphabetical enum:

| Mode | n |
|---|---|
| Color | 0 |
| Color Burn | 1 |
| Color Dodge | 2 |
| Darken | 3 |
| Darker Color | 4 |
| Difference | 5 |
| Dissolve | 6 |
| Exclusion | 7 |
| Lighter Color | 12 |
| Multiply | 17 |
| **Normal** | **18** |
| **Overlay** | **19** |
| Pin Light | 20 |
| Saturation | 21 |
| **Screen** | **22** |
| **Soft Light** | **23** |

Verified by render: 6, 12, 18, 19, 23. The rest is inferred from alphabetical order.

**Transition at a cut (QE):**
```javascript
app.enableQE();
var tr = qe.project.getVideoTransitionByName("Cross Dissolve");  // or "Dip to Black", "Dip to White"
qe.project.getActiveSequence().getVideoTrackAt(t).getItemAt(k).addTransition(tr, true, "00;00;00;08"); // true = clip START, false = END
```
Check the result with `seq.videoTracks[t].transitions[j].start/end`. Remove a wrong one with `transitions[j].remove(true, true)`. puja-night-2 removed audio and video transitions with `remove(false, false)` (2026-10-18): both forms are reported to work, and what the arguments change is untested, so read `transitions.numItems` back.
Audio (reported: puja-night-2, 2026-10-18): `qe.project.getAudioTransitionByName("Exponential Fade")` on a `getAudioTrackAt(t)` item. On the music's end fade, Exponential Fade gives an even dB slope; a Constant Power fade-out holds level until the last ~0.3 s.
A transition shorter than asked means the clip had no handle on that side (see the table); say so rather than re-adding it.

**In-point read-back (every placed clip):** `setInPoint` + `overwriteClip` can land a frame early, and nothing reports it. Work in frames (`TPF` = ticks per frame = 254016000000 / fps):
```javascript
function T(fr) { var t = new Time(); t.ticks = String(Math.round(fr * TPF)); return t; }
function F(t) { return Math.round(t.ticks / TPF); }
item.setInPoint(T(src), 4); item.setOutPoint(T(src + dur), 4);
track.overwriteClip(item, T(f0)); item.clearInPoint(4); item.clearOutPoint(4);
var c = /* the track item now starting at frame f0 */;
if (F(c.inPoint) != src) { c.inPoint = T(src); c.start = T(f0); }
if (F(c.end) != f0 + dur) c.end = T(f0 + dur);
```
Verified on kolkata v6–v8 (`projects/kolkata/tools/swap_v7.py`).
A clip placed by `overwriteClip` comes in at Scale 100: a 2× zoom for 4K in a 1080×1920 sequence. Set the reel's base scale right after placing or re-placing, and read it back (reported: puja-night-2, 2026-10-18).

**Trim in place** (reported: puja-night-2, 2026-10-18, checked there by stills matched to source frames). A placed clip's source range can change without remove + re-place, and its effects, rotation and Lumetri stay:
- `trackItem.inPoint` and `trackItem.outPoint` are writable. To extend a clip: `inPoint` → `end` → `outPoint`, in that order.
- `trackItem.start = t` trims the head; the clip keeps its end.
- After either, `inPoint` / `outPoint` can read back **stale** (so can `outPoint` after `end` on a speed-changed clip). Set them explicitly, then verify by a still, not by read-back.

**Warp Stabilizer, one clip at a time** (reported: could-not-go-home-diwali, 2026-11-10, `projects/could-not-go-home-diwali/analysis/es/rewarp.jsx`; not re-tested by HQ). Properties by index: 3 Result (0 = Smooth Motion, 1 = No Motion) · 4 Smoothness · 5 Method (0 = Position, 1 = Position/Scale/Rotation, 2 = Perspective, 3 = Subspace Warp, the default) · 9 Framing · 11 Maximum Scale · 31 AnalysisStatusCounter.
1. Remove the clip and place it again, so the effect stack is clean.
2. QE `addVideoEffect(qe.project.getVideoEffectByName("Warp Stabilizer"))`, then at once set Result, Method, Smoothness and Maximum Scale (the reel: Method 1, Maximum Scale 120).
3. Wait for status 408 before the next clip. To change Method or Smoothness later, start again at step 1.
4. Check a frame of every Warp clip. No Motion past Maximum Scale rendered every frame **black** with a red "To avoid extreme cropping…" banner, while the status read 408 and the label had no %.

Also reported, by puja-night-2 (2026-10-18):
- Smoothness 100 set by script brought up the same error frame, and it stayed after the value was set back.
- A dissolve over a Warp clip shows the analysis banner (the handles aren't analysed). Warp on a clip that Motion also scales (62 %) juddered by 2 frames; diwali stabilised in a clip-sized sequence and cut from its render.
- **The two reels disagree on a QE-added Warp.** On puja-night-2 it never started analysing ("Click Analyze to begin", and setting props 0 and 1 didn't start it). On diwali it analysed when step 2 followed straight after adding, one clip at a time. Untested by HQ.

**Audio level:**
- Premiere's clip Level is linear, with `0.17783` = 0 dB.
- `Level = 10^((dB − 15) / 20)`, so −16 dB → 0.0282.

**Export presets** (built in, since `get_encoder_presets` finds none):
- **The master (default since v0.8):** `/Applications/Adobe Premiere Pro 2026/Adobe Premiere Pro 2026.app/Contents/Settings/IngestPresets/Transcode/Match Source - Apple ProRes 422.epr` with `exportAsMediaDirect` (10-bit 4:2:2; used on uski and goddess). Then `scripts/encode_master.py` makes the H.264 deliverables and the phone copy.
- The H.264 presets below gave 9.2–9.5 Mb/s Main profile, which looked blocky on the iPhone. Use them only for a quick internal check:
- `/Applications/Adobe Premiere Pro 2026/Adobe Premiere Pro 2026.app/Contents/Settings/IngestPresets/Transcode/Match Source - H.264 High Bitrate.epr`
- `/Applications/Adobe Media Encoder 2026/Adobe Media Encoder 2026.app/Contents/MediaIO/systempresets/4E49434B_48323634/00 - Match Source - High bitrate.epr`

**After every export:**
```bash
ffmpeg -i renders/exports/<file>.mp4 -af volumedetect -vn -f null - 2>&1 | grep max_volume
```
- `max_volume` must be above −20 dB.
- If it isn't, the export is silent. Rebuild the audio with `scripts/mix_from_edl.py` and say so in the round notes.

**Adjustment layer (the one manual step).** Send the director exactly this:
1. In Premiere's Project panel: File → New → Adjustment Layer → OK (it uses the sequence settings).
2. Come back and say "done".

Then place it on V3 across the reel with `add_to_timeline`, and load the look by its route in the film table (effects-playbook §A3):
- a **preset** look by `applyLumetriPreset`;
- a **dropdown** look: the director picks it, in the same message as the adjustment layer when possible ("then on V3: Lumetri → Creative → Look → <name>").

Premiere 2026 has **no Leave Color** effect, and the Lumetri Hue vs Sat curve and tint wheels can't be set by script. Both are UI steps.

More UI-only steps (reported; not re-tested by HQ):
- **Creative → Look → Browse…** for a custom `.cube`: the Look dropdown and the Open panel don't work in the background, so Premiere must be in front (full-screen control, or the director) (men-sit-alone, 2026-11-29; uski-aankhein, 2026-10-21).
- **Masks** (Ellipse, Rectangle, Pen Mask Tool): neither the mask nor its Path, Feather or Expansion is visible to ExtendScript, only the effect's own properties (men-sit-alone, 2026-11-29).
