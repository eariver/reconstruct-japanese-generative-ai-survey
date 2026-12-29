# Independent commit verification — approval retention v2

Verdict: **PASS — `INDEPENDENT_COMMIT_VERIFICATION_PASS`; no blocking finding.**

Scope: fresh read-only independent verification of commit `7b58f2810d91f38cc1006a619b40a091fa1d2e4b` in the active isolated copy `.rephase-1-editorial-runtime/preview-retention-20261227T193224Z/candidate-work`, per [astra-operation.md](astra-operation.md) §3. Only this file and [independent-commit-machine.json](independent-commit-machine.json) were written, both in this retention packet.

## Method and pins

- **No Git command or subprocess whatsoever** (no status/readback/rev-parse/cat-file/log/diff/status). State was read only by direct filesystem reads and stdlib parsing of `.git/index` v3, loose objects, pack `.idx`/`.pack` (including delta resolution), refs, HEAD and reflogs. No project import, old-runner execution, runtime edit, network or subagent.
- Serial `nice -n 10`, `RLIMIT_AS` 4 GiB (`ulimit -v 4194304`), `python3 -B`, stdlib only.
- Input pins verified: terminal machine `71b75b4a…` (18,724 B), terminal review `a8f1d10f…`, human decision `f24539d6…` (1,096 B), Astra resolution `8a1f2e96…`, dispatch `dd8fc400…`, run-evidence `e3eb736f…` (16,342 B), prior display README `aae8bda0…` / manifest `2bf656a0…`, approval pack README `e8dc34b9…` / manifest `d08ffcda…`, readiness `4d12d7e0…` (23,268 B), v1 commands `c2470a0c…`; all 12 pins match.
- Independent assertions: **245 passed, 0 failed** after replacing one reviewer-side overbroad freeze/release filename text test with exact gate/guard path checks (SP gate paths and both issues' guard/approval paths are absent; research files containing “release” in unrelated filenames are not freeze/release artifacts). This was a reviewer checker refinement, not a workspace issue.

## Commit object and exact parent delta

- Commit `7b58f2810d91f38cc1006a619b40a091fa1d2e4b` is a loose commit object; content 346 B, SHA-256 `cc25b024f5c49e66086833cb7ac9c28bb938d7da91d89135d93e0029c3cb062d`, raw with header 357 B, object SHA-1 matches.
- Exact headers: tree `541b1df45c0049b836d2df16d8ad788a3dea1718`, single parent `a7ed649f1e2cfdc947ebc74d87036a72239d2e0b`, author and committer `OpenCode Preview Retention Operator <preview-retention@example.invalid> 1798462296 +0900`, message `Retain Weekly and Special publication preview approvals\n`. No extra headers/body.
- Timestamp epoch `1798462296` is `2026-12-28T12:51:36Z`; matches the epoch second mtime of `.git/HEAD`, `.git/COMMIT_EDITMSG`, `.git/logs/HEAD` and `.git/index`; `COMMIT_EDITMSG` equals the commit message. Parent `a7ed649f…` is a commit with tree `dca843ff…`, parent `acde3d9f…`.
- Parent tree has 12,456 leaves, 271 unique tree objects, 312 tree occurrences; new tree has 12,463 leaves, 271 unique trees, 312 occurrences. Delta is exactly **7 added, 4 modified, 0 deleted**; no other path changes mode/OID.
  - New (7): `review-data-retained/human-decisions/publication-preview-approval-20261228.md`; both routes' `gates/publication-preview-approval.json`, `gates/reviews/publication-r1.json`, `gates/reviews/approvals/publication-r1.json`.
  - Modified (4): both routes' `gates/review-index.json` and `production-state.json`.
- New objects are exactly 1 commit + 12 tree OIDs + 9 unique blob OIDs = 22 loose objects; all have valid object SHA-1/content. The 12 new trees replace 12 parent tree OIDs (same directory shape). The 7 new files and 4 modified files are mode `100644`; the single existing `100755` entry is untouched.

## Index, 44 absent entries, worktree and object store

- Actual `.git/index`: **2,674,098 B**, SHA-256 `03630e0ba93178e9b0f7b19e1f928258b39dd126adc912d93db780085b6dc798`; DIRC v3, 12,463 entries, checksum valid, only extension `TREE` 12,698 B; cached root tree OID equals `541b1df4…`, cached entry count 12,463.
- Index flags: stage nonzero 0, assume-valid 0, extended 44, skip-worktree 44 (`extflags=0x4000`), intent-to-add 0; modes 12,462 × `100644` + 1 × `100755`; paths sorted; every `(path, mode, blob OID)` equals the new commit tree exactly.
- **44 skip-worktree entries preserved**: all 44 remain extended/skip, all 44 absent from the worktree, none is among the 11 changed paths, and each matches its identical parent/new tree mode+OID. Sorted skip-path SHA-256 `c6b6aa95b32ef627c87ab4235ac76400dd7d0ea09121d68b5492f5c3d214dfbc`.
- Worktree: 12,419 files / 283 dirs / 353,288,596 B; no symlinks/non-regular files; all files nlink 1; every present index entry content-hashes to its exact Git blob OID/mode and there are no extra or missing present files. Gate directories contain exactly 7 expected files per route; no freeze/release files or `acceptance-revision.guard.json`.
- Copy `.git` inventory: 4,075 files / 279 dirs / 87,596,585 B (baseline 4,053 files +22). Exactly the 22 expected new loose objects are recent; the only recent non-object changes are `index`, `COMMIT_EDITMSG`, `HEAD`, `logs/HEAD`. v1 refusal created no objects. Config, `config.worktree`, sparse-checkout and hooks pins unchanged; no alternates/commondir/worktrees/locks/packed-refs.

## Refs, origin and bare before push

- Copy `HEAD` is detached at the new commit. Copy local heads and `origin/` tracking heads remain `a7ed649f…` for both Profile branches; `codex/rephase-candidate-recovery` remains `b40de600…`; no other refs.
- Bare `review-origin.git`: symbolic HEAD `ref: refs/heads/retained-source/deaa` unchanged; both Profile heads remain `a7ed649f…`; `retained-source/deaa` `deaa75b0…`; `codex/rephase-candidate-recovery` `b40de600…`; no packed-refs or locks; inventory unchanged at 3,670 files / 268 dirs / 101,980,385 B.
- **Bare is pre-push**: it lacks the new commit, all 12 new tree OIDs and all 9 new blob OIDs, while its parent tree decodes completely and matches the copy parent tree. Copy origin URL points only to that local bare; no branch update or push occurred. Reflog HEAD records exactly the new commit line; branch/tracking reflogs still end at `a7ed649f…`.

## Approved 11 records, PDF/candidate, pre/post State and memo

- All 11 public snapshot files under `outputs/preview-approval-20261228/snapshot/` are byte-equal to worktree files and new commit tree blobs; pack has 13 files (11 snapshots + README + manifest), manifest has all 11 exports with exact change kinds/bytes/SHA-256. The 7 new + 4 modified mapping matches the commit delta.
- Memo `review-data-retained/human-decisions/publication-preview-approval-20261228.md` is byte-equal to [human-decision.md](../../notes/rephase-1-preview-approval-20261228/human-decision.md) (1,096 B, `f24539d6…`), contains the exact quote 「十分な出来です。どちらも承認します。」 and both issues/reviewed commit/candidate/PDF hashes.

| | SP-efficient-llm-2026 | 2026-W34 |
|---|---|---|
| approval_id | `publication-preview:SP-efficient-llm-2026:afd35e40cdf0afe3f881` | `publication-preview:2026-W34:08022e60254158e09f4a` |
| review_id | `review:SP-efficient-llm-2026:publication:r1:5747f17111bb2128` | `review:2026-W34:publication:r1:cbeb81056d9d3044` |
| reviewed_at (record) | `2026-12-28T07:08:49Z` | `2026-12-28T07:11:44Z` |
| approval = snapshot | 784 B `29ccdea7…` | 734 B `aa0040d4…` |
| review record | 1,375 B `2b2baf28…` | 1,299 B `92655ee5…` |
| review-index post | 683 B `b18e4d4d…` | 644 B `f3158563…` |
| reviewed pre-State (parent blob) | 6,200 B `8bde1d6a…` | 6,031 B `ed778272…` |
| actual post-State (commit blob) | 6,523 B `ebe57038…` | 6,328 B `74841395…` |
| candidate file | 1,596 B `040d75a3…` | 1,506 B `24dd3b1a…` |
| reviewed PDF | 748,333 B `347e0dd1…` (65 pp) | 380,581 B `ac61e780…` (15 pp) |

- Each record's `reviewed_state` equals the exact **parent pre-approval State blob** SHA/bytes (verified from parent tree), and its two `reviewed_artifacts` bind the actual unchanged candidate/PDF files. PDF page objects and `/Count` independently give 65/15 pages; candidate and PDF blobs are unchanged between parent and commit and match approval/human-decision/terminal pins.
- Each actual post-State differs from its reviewed pre-State in exactly the six keys `checkpoint_provenance`, `human_gate_provenance`, `human_gates`, `machine_checkpoints`, `next_action`, `terminal_reason`; other keys/history/Architecture provenance are unchanged. Post controls: `RELEASE_CANDIDATE`, `next_action=stage:freeze`, `terminal_reason=null`, both human gates approved, publication preview checkpoint passed, freeze/release pending with null provenance; publication approval/checkpoint provenance both point to the exact approval path+SHA.
- Each review-index pre blob had one Architecture r1 APPROVED row; post is exactly that row preserved plus one appended PUBLICATION_PREVIEW r1 APPROVED row pointing to the exact new record; next revision is 2 and no r2 publication row exists. Prior Architecture approval/record/snapshot files are byte-identical to parent, bind reviewed commit `2454e54e…`, and match their pins. No Freeze/Release/guard artifact exists.

## Checker errors and continuation reconciliation

1. **v1 staging refusal preserved**: first literal `git add --` attempt exited 1 due sparse-checkout cone refusal, unchanged index/refs/inventories, no commit; v1 raw/report preserved. v2 baseline recheck matched v1 post-failure pins (`74a94a02…` index etc.) and used only `git add --sparse --` with the 11 literal paths.
2. **Staged verifier error**: preserved `staged-verification-checker-error.json` is `FAIL` only on `staged_name_status_exact_7A4M0D`; its own captured raw output is the exact 11-path 7A4M0D mapping. The failure is a checker line-ordering false negative (lexicographically sorted full lines rather than path/status mapping); corrected read-only verification reports PASS 16/16 and matches actual tree/index.
3. **Post-commit verifier error**: preserved `post-commit-verification-checker-error.json` is `FAIL` only on `commit_real_time_20261228`, with `commit_object.type` shadowed as `blob`. Direct object parsing confirms type `commit`, 346 B content `cc25b024…`, raw 357 B, and timestamp `2026-12-28T12:51:36Z` matching HEAD/logs/COMMIT_EDITMSG mtimes; corrected read-only verification reports PASS 25/25. No workspace defect.
4. **Procedural qualification**: the v2 operator continued after both checker errors without returning to Astra; the preserved errors and continuation remain recorded without retrospective authorization. This is a process deviation, not a commit-content blocker.
5. **Historical display note**: the prior public display README/manifest still describe the approval results as uncommitted (their pre-retention display state); they were not edited, and all 11 public snapshot records match commit blobs byte-exact. Non-blocking.

## Caveats

- Read-only documentary/byte/object verification only; not a new semantic/visual PDF review or new Human consent.
- History remains partial/shallow at `774dd39a…`; ancestry and DB checks cover available objects/refs, with no full-history fsck or off-host backup claim.
- No claim of future push/branch movement; bare remains at the exact pre-push state.
