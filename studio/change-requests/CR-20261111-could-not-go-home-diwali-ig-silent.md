# CR-20261111-could-not-go-home-diwali-ig-silent

| Field | Value |
|---|---|
| From reel | `projects/could-not-go-home-diwali/` |
| Arch version | 0.10.2 |
| Type | script |
| Severity | polish (a false FAIL on the upload file) |
| Status | done (v0.23.0) |

## What happened
The director chose to add the soundtrack in Instagram (library song) at upload. This is a `music-montage` reel, and its natural sound was muted from v3b on (CLAUDE.md §4c allows "muted or ≤ −20 dB"). So the `_IG` file carries a silent stereo track.

`scripts/verify_render.py <reel>_v3f_IG.mp4 --profile ig-quiet --allow-black 28.56-30.76` gives:

```
FAIL  audio present        silent
```

The `ig-quiet` profile assumes quiet natural sound under the music Instagram adds. A deliberately silent upload has no way through.

## Workaround used in the reel
- The `_IG` file was accepted with that single FAIL, after checking that every other check PASSes or WARNs. It's logged in `project.md`.
- The `_mix` (guide baked in, archive only) PASSes.

## Proposed change
- `verify_render.py`: add `--silent-ok` (or a profile `ig-silent`) for music-montage uploads whose natural sound is muted by design. It passes when the track is silent, and still checks that the track exists, its length and its layout.
- `pregate.py` passes the flag through when the brief's reel type is `music-montage` and the audio route is "added in Instagram".

## HQ decision
**Done** (HQ, 2026-12-03).
- **Added in v0.23.0** (minor; safe mid-reel: a new optional profile): `verify_render.py --profile ig-silent` (exactly one audio track, AAC, 48 kHz, stereo, and silent: true peak under −80 dBTP; no loudness row), passed through by `pregate.py --profile`. CLAUDE.md §4c and §5, `SKILL.md` and `review-gate.md` name it.
- **Tested.** 11 real files under `mix` and `ig-quiet`: the old and the new script give the same result. 5 of 5 real muted `_IG` files pass and 6 of 6 files with sound fail. Made-up files: a leftover 60 or 70 dB down fails; 80 or 90 dB down and 1-LSB noise pass; no track, mono, 44.1 kHz, two tracks and AC-3 fail. This CR's own command returns 0 with `ig-silent` and 1 with `ig-quiet`.
- **Not done.** The pregate doesn't read the brief to choose the profile: the editor passes the flag. A real muted export that isn't digital silence is untested.
