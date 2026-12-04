# CR-20261203-creator-study-01-study-creator-skill

| Field | Value |
|---|---|
| From reel | `projects/creator-study-01/` (a study session) |
| Arch version | 0.21.1 when the study began; 0.22.0 at filing |
| Type | skill · script · harness (a third kind of session) |
| Severity | workaround (the study built its own route, tools and rules in its folder) |
| Status | queued as a build in `studio/BACKLOG.md` (2026-12-03): the director chose to fold the useful steps into `/learn-style`; no new session type |

## What happened
The director asked for "the same depth of study on one creator". The studio has `/learn-style` (5–12 references of one kind) and two HQ reviews of saved collections, but:
- **no skill** for a whole creator: survey, outliers, approval, download, notes, claims, CRs;
- **no scripts** in `scripts/` for the survey, the download, the sheets or the packed transcripts;
- **no session type**: `studio/ARCHITECTURE.md` §1 knows HQ sessions and reel sessions. A study session's write scope came from its task text alone;

## Workaround used in the study
A pipeline in `projects/creator-study-01/tools/`, run end to end on one creator's posts (48 reels and a carousel):

| Tool | Does | Measured here |
|---|---|---|
| (signed-in Chrome, read-only, as `/learn-style` §1) | each post's date, counts, caption and length | a few minutes |
| `build_collection.py` | `collection.json`: one row a post, outlier ratio, estimated size | a median, and the handful of reels at 3× or more |
| `download_set.py` | the approved set, no cookies, with a probe report | 48 of 48, 241 MB (the stream manifests suggested 307 MB) |
| `scripts/transcribe_local.py` ×4 processes | word-level transcripts | 37 minutes of audio in about 15 minutes |
| `prep_refs.py` | overview sheet, hook strip, end strip per reel, 896 px wide | 48 reels |
| `pack_study.py` | facts + caption + timed transcript in one small text file per reel | 49 files |
| a written reader brief, a note template, a finished example note | four parallel readers, 12 reels each, one note and one counted JSON row per reel | 49 notes (58–76 lines a reel); 32–42 minutes a reader |
| `rows_report.py` | counts each by-eye column and sets it against the outlier ratio | 48 rows, 14 columns |

What the method bought that the earlier studies lacked:
- **settings read off frames, not transcripts**: the readers logged about 30 places where the speech and the screen disagree (a value said as a whole number is a decimal on screen; a control said to go all the way stops well short);
- **counted by-eye columns** (the pass-3 review says its by-eye table "was read, not counted");
- **the creator's advice checked against the creator's own numbers** (his growth claim against his posting dates and views).

## Proposed change
1. **New skill `.claude/skills/study-creator/SKILL.md`.** Full proposed text: `projects/creator-study-01/proposed/study-creator/SKILL.md` (three stages, the public-repo rule, the never list). Copy it as it stands, replacing `tools/` with `scripts/` once item 2 is done.
2. **Promote to `scripts/`** (names are HQ's to choose): `build_collection.py` → `creator_survey.py`; `download_set.py` → `ref_download.py`; `prep_refs.py` → `ref_sheets.py`; `pack_study.py` → `ref_pack.py`; `rows_report.py` → `ref_rows.py`. All take paths as arguments and are safe to run with `python -I` on untrusted downloads.
3. **Reader kit** in the skill folder: `reader-brief.md` and `note-template.md`. Copies with no handle or reel text are in `projects/creator-study-01/proposed/study-creator/` (`reader-brief.md`, `note-template.md`).
4. **`studio/ARCHITECTURE.md` §1**, add a third column or a row:
   > **Study session.** Purpose: learn from references or a creator. Start: a new session at the root with `/study-creator <name>`. Writes: only `projects/<study>/` and new files in `studio/change-requests/`. Never touches Premiere or After Effects. Its tracked files carry no handle, shortcode or reel text.
5. **`.claude/hooks/guard_architecture.py`**: nothing to change if a study session is treated as a non-HQ session (it was, and the task text held).
6. **`.claude/skills/learn-style/SKILL.md` §1**: after "Read the counts in the director's signed-in Chrome", add "(`/study-creator` Stage 1 has the route and the scripts)".

## Conflicts
None with a studio rule. One thing for HQ to weigh: the survey opens every post of one account in the director's signed-in browser. It is read-only and at a person's pace, but a much larger account would want a slower pace and the director's nod on the count first.

## HQ decision
**Queued: folded into `/learn-style`, no new session type** (HQ, 2026-12-03; a review agent read the proposed skill and the tools behind it).
- **The question:** do you want creator studies as a standing route? Each one is a signed-in read of one creator's whole account plus a bulk download, and the download would still be asked for each time.
- **The director's answer (2026-12-03): "Fold into /learn-style".** No third kind of session and no second skill. HQ adds the study's useful steps to `/learn-style` as a wider intake (one creator's account as a source, outliers first) and promotes the tools that pass their fixes. Every download is still asked for each time.
- **Not added now:**
  - it is a third kind of session. `studio/ARCHITECTURE.md` §1, CLAUDE.md §0.1 and the guard hook know two, HQ and reel. A study session works today under the reel-session rule;
  - stages 1–2 repeat `/learn-style` §1–2. They belong there, as a wider intake, not in a second skill;
  - `download_set.py` fetches any address in its JSON. It needs a host allow-list first;
  - the reader kit exists only in the git-ignored `references/notes/`, so the skill points at files a clone doesn't have;
  - the one-line addition to `instagram-served-check.md` is unverified, and is held with the skill.
- **Done in v0.23.2:** the public-repo rule the study followed (no handle, shortcode, link or quoted words in a tracked file) is now in `/learn-style` "Never".
- **Before any commit:** the CR and the proposed skill carry detail of how the account was read that goes beyond the signed-in, read-only Chrome reading `/learn-style` §1 already states. It doesn't belong in a public repo, and the study session has been asked to cut it.
- **Not done:** the session type in ARCHITECTURE and the hook. The director didn't pick the standing route.
