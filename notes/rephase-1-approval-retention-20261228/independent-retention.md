# Independent retention verification — Publication Preview approval retention final push

Verdict: **PASS — `INDEPENDENT_RETENTION_VERIFICATION_PASS`; 286 independent checks passed, 0 failed; no blocking finding.**

Scope: fresh read-only independent verification per [AGENTS.md Role contract](../../AGENTS.md) and [astra-push.md](astra-push.md) §4 of the final local push and committed approval records for `7b58f2810d91f38cc1006a619b40a091fa1d2e4b` in active `.rephase-1-editorial-runtime/preview-retention-20261227T193224Z/candidate-work` and existing bare `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/review-origin.git`. Only this file and [independent-retention-machine.json](independent-retention-machine.json) were written in this packet (machine: 41,644 B `b6440d2071e604607237cccb9f073d483eba439a9320027548436510fb0250f1`).

## Method

- **No Git command or subprocess whatsoever** (no status/readback/rev-parse/cat-file/log/diff), no workspace Git DB, no network, no project/runner import, no subagent, no runtime edit. State was read only by direct filesystem/stdlib parsing of loose and packed Git objects (full delta resolution), refs/reflogs, `.git/index` v3/TREE extension, worktree files and PDFs. Serial `nice -n 10`, `RLIMIT_AS` 4 GiB, `python3 -B`, stdlib only.
- Input pins all matched: [readiness.json](readiness.json) `4d12d7e0…`, [commit-machine.json](commit-machine.json) `d428e8ae…`, [independent-commit.md](independent-commit.md) `a69af2f0…`, v1/v2 commit raws, [push-machine.json](push-machine.json) and raw 65 commands/165 checks, terminal machine `71b75b4a…`/review `a8f1d10f…`/human decision `f24539d6…`/run evidence `e3eb736f…`, approval pack README `e8dc34b9…`/manifest `d08ffcda…`, prior display README `aae8bda0…`/manifest `2bf656a0…`, and prior retention key files.

## Commit, exact delta, index and worktree

- `7b58f2810d91f38cc1006a619b40a091fa1d2e4b` verified from loose objects in both DBs: type `commit`, 346 B content SHA-256 `cc25b024f5c49e66086833cb7ac9c28bb938d7da91d89135d93e0029c3cb062d`, 357 B raw; tree `541b1df45c0049b836d2df16d8ad788a3dea1718`, single parent `a7ed649f1e2cfdc947ebc74d87036a72239d2e0b` (tree `dca843ff…`, parent `acde3d9f…`), author/committer `OpenCode Preview Retention Operator <preview-retention@example.invalid> 1798462296 +0900`, message `Retain Weekly and Special publication preview approvals\n`. Timestamp `2026-12-28T12:51:36Z` matches HEAD/COMMIT_EDITMSG/logs/HEAD/index mtimes. Result is the single reachable child of `a7ed649f…`.
- Available first-parent chain length 27 ends at shallow boundary `774dd39a951c9ac3818e83dfffd4c7666efb0a20`; includes `acde3d9f…`, `004269fb…` and `2454e54e…` (2454 ancestor of 004269), all parsed from copy and bare objects.
- Tree delta vs parent: **7 added / 4 modified / 0 deleted** (all `100644`; the one existing `100755` untouched). Added: shared memo `review-data-retained/human-decisions/publication-preview-approval-20261228.md`; both routes' `gates/publication-preview-approval.json`, `gates/reviews/publication-r1.json`, `gates/reviews/approvals/publication-r1.json`. Modified: both routes' `gates/review-index.json` and `production-state.json`. New leaves 12,463 vs parent 12,456; 271 unique trees / 312 occurrences each; new objects exactly 1 commit + 12 trees + 9 unique blobs = 22.
- All 271 result-tree objects and all 4,257 unique closure blobs (312,472,080 B) decoded, SHA-1-verified and equal in copy and bare; all 13 key blobs (9 approval/delta, 2 candidates, 2 PDFs) independently hash/size-verified in both DBs.
- Index: 2,674,098 B `03630e0ba93178e9b0f7b19e1f928258b39dd126adc912d93db780085b6dc798`, v3, 12,463 entries, valid trailer, only TREE extension 12,698 B (root `541b1df4…`, count 12,463), all entries equal commit tree; 44 extended/skip-worktree entries (44 distinct paths digest `c6b6aa95…`), 0 stage-nonzero/assume-valid/intent-to-add; 12,462×`100644` + 1×`100755`. All 44 absent paths remain absent, unchanged from parent, none among the 11.
- Worktree: 12,419 files / 283 dirs / 353,288,596 B, all regular nlink 1, no extra/missing present files; every present file content-hashes to its index/tree blob. Operator digest `18257143…`; inventory pins equal terminal/pre-commit post-state (`inventory_sha256` `356ec041…`, content `5afa40da…`, dirs `28bc5bd2…`, nodes `a092d1db…`).

## Refs, push and no Freeze

- All **six Profile tips = `7b58f281…`**: copy local heads and `origin/` tracking heads for `weekly/2026-W34-v2-work` and `special/efficient-llm-2026-work`, and both bare heads. Copy `HEAD` detached at result; bare `HEAD` symbolic `ref: refs/heads/retained-source/deaa`. Unrelated refs unchanged: copy/bare `codex/rephase-candidate-recovery` = `b40de600…`; bare `retained-source/deaa` = `deaa75b0…`. No tag refs (bare empty `refs/tags` directory), no packed-refs, locks, alternates/commondir/worktrees/shared-index; distinct DB realpaths/object inodes; origin URL exact local bare path, no pushurl; config/sparse/exclude/hooks pins unchanged (14 sample hooks each, 0 non-sample).
- Push raw: 65/65 commands exit 0; one `push --atomic --no-follow-tags` explicit two-refspec local file-protocol push (`a7ed649..7b58f28`), no force/tags; one expected-old `update-ref --stdin` transaction (`start/prepare/commit: ok`); 165/165 verification checks pass. Copy object store unchanged (4,041 files / 84,888,290 B `7332e5df…`); bare object store gained exactly the 22 new objects (3,647→3,669 files; 101,953,937→101,965,330 B; `8f777579…`), no removed/changed object.
- **No Freeze/Release/guard:** each route gate tree has exactly the 7 expected Architecture/publication files (no freeze/release/guard under gates or review-data-retained; no `acceptance-revision.guard.json` or issue freeze/release `*.json` artifacts); post States keep `machine_checkpoints.freeze/release = pending`, provenance freeze/release `null`, `next_action = stage:freeze`, `terminal_reason = null`. Architecture files are byte-equal to parent and still bind reviewed commit `2454e54e…`.

## Approval records, memo, post-states and export

| | SP-efficient-llm-2026 | 2026-W34 |
|---|---|---|
| approval_id | `publication-preview:SP-efficient-llm-2026:afd35e40cdf0afe3f881` | `publication-preview:2026-W34:08022e60254158e09f4a` |
| review_id | `review:SP-efficient-llm-2026:publication:r1:5747f17111bb2128` | `review:2026-W34:publication:r1:cbeb81056d9d3044` |
| decision / reviewed_at | APPROVED / `2026-12-28T07:08:49Z` | APPROVED / `2026-12-28T07:11:44Z` |
| approval = snapshot | 784 B `29ccdea704f358aae4c53ec9294f8345094fa5d19827e6b44cd93948ba9f4edc` | 734 B `aa0040d4692484d51872b2f5ecd6a6fa7e8880031ee64f4889a17552b0fbaa05` |
| review record | 1,375 B `2b2baf286b65915e94ef9da496b7fcada76860ea9f5382fb2d7065e423cbb56a` | 1,299 B `92655ee58f1b10fda36ca756f338ccbd735b7423b2bf53c402862d133c122e95` |
| review-index post | 683 B `b18e4d4d53f5d054f16d6825dd1386b41af80a7e8be339a76e94401b10e7563a` | 644 B `f3158563256ce3564a5ec51a1ac8c67173bca6cbee73eea43b7b259050f4db3c` |
| pre-State (parent blob) | 6,200 B `8bde1d6a3e7b92a6ca150f988142d28996e1201d20324bf8d83a46e6c544c439` | 6,031 B `ed7782721e812730531ad2f08fb0acf9401ea7abb22a27035bf8f396d360205c` |
| post-State (commit blob) | 6,523 B `ebe5703863660e015972d28633ccb0756b2cc9b7451defa74ca6a4bbda8c8325` | 6,328 B `74841395f23295795e7feed2da738ed2be4a1b699e7f221aa4df23283d83a9f7` |
| candidate | 1,596 B `040d75a3271d26484d084e1378c8158056b6c28d7736bc9d540547685408c495` | 1,506 B `24dd3b1a87141be987472e7b06c193216d8c2dfd9abde1fb6e1ed60f6010da2c` |
| PDF | 748,333 B `347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93` (65 pp) | 380,581 B `ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b` (15 pp) |

- Both approvals are `PUBLICATION_PREVIEW` r1 `APPROVED`, `reviewed_by = "Human Owner (chat approval)"`, reviewed commit `a7ed649f…`, `review_reference = review-data-retained/human-decisions/publication-preview-approval-20261228.md`; snapshots byte-equal approvals; records bind exact pre-State (`reviewed_state`), candidate and PDF; candidates/PDFs byte-identical parent→commit; PDF pages re-derived from decompressed page objects 65/15. All values match `independent-terminal-machine.json` and export manifest.
- Memo is byte-equal to [human-decision.md](../../notes/rephase-1-preview-approval-20261228/human-decision.md) (`f24539d6…`, 1,096 B), contains exact quote 「十分な出来です。どちらも承認します。」 plus both issues, reviewed commit and candidate/PDF hashes.
- Each post-State differs from its reviewed pre-State in exactly `checkpoint_provenance`, `human_gate_provenance`, `human_gates`, `machine_checkpoints`, `next_action`, `terminal_reason`; `RELEASE_CANDIDATE`, both human gates approved, publication_preview checkpoint passed, freeze/release pending with null provenance, publication provenance = exact approval path+SHA, Architecture provenance/history unchanged. Review-index is pre Architecture r1 APPROVED row preserved + one appended PUBLICATION_PREVIEW r1 APPROVED row pointing to exact record; no r2 row. Architecture pins unchanged: W34 approval `55b39bc1…`/record `d2c3e5e1…`; SP approval `472d89ba…`/record `fc842409…`; Architecture memo unchanged parent→commit.
- Export [pack](../../outputs/preview-approval-20261228/README.md): 11 snapshot files byte-equal commit blobs/worktree; manifest 11 exports exact; pack 13 files. Prior display pack [publication-preview-a7ed649f](../../outputs/publication-preview-a7ed649f/README.md) README/manifest/PDFs/pre-State/candidate files unchanged and equal approved blobs. The approval export README/manifest still describe the pre-retention uncommitted display state; left byte-exact and superseded by commit `7b58f281…` (non-blocking).

## Evidence reconciliation, sparse refusal, prior deviations

- Commit v2 raw: 14/14 commands exit 0, one commit; staged write-tree `541b1df4…`; preserved staged/post checker errors are false negatives only (`staged_name_status_exact_7A4M0D` line-order; `commit_real_time_20261228` shadowed type). Corrected read-only checks pass 16/16 and 25/25; the operator continuation after both errors without returning is recorded as a process deviation with no retrospective authorization.
- Sparse refusal preserved: v1 `add_literal_11_paths` exit 1 refused paths outside sparse-checkout cone; no index/refs/heads/object/worktree change (`74a94a02…`, 2,673,186 B, 12,456 entries, no commit/branch/push); v1 commands `c2470a0c…`/post-failure `e92860af…` retained; v2 baseline matched exact v1 post-failure pins and used only authorized `git add --sparse --` on the 11 literal paths. One commit remained authorized; v1 reports kept.
- Prior observer deviations remain preserved (prior packet key files 23/23 pins unchanged; prior 659-check verdict and `deviations_checked` intact: setup preflight KeyError, inspect-assertion continuation, post-commit parser failure, first push preflight, pending attempt-01) and are not retroactively authorized.

## Post-push inventory pins for handoff

- Candidate worktree: 12,419 files / 283 dirs / 353,288,596 B; operator digest `18257143f92f8bd6616d7517b380c486df1438a21ad9abbeebe3d39eeec8348f`; inventory/content/dirs/nodes pins `356ec041…` / `5afa40da…` / `28bc5bd2…` / `a092d1db…`.
- Candidate index: 2,674,098 B `03630e0ba93178e9b0f7b19e1f928258b39dd126adc912d93db780085b6dc798` (12,463 entries; 44 skip-worktree).
- Candidate `.git`: 4,075 files / 279 dirs / **87,597,299 B** (post-push; commit-machine pre-push 87,596,585 B + 714 B from permitted ref/reflog updates), inventory `7622cf09…`, content `ba5f1fff…`, dirs `79eedc34…`, nodes `4d8dc63a…`; object store unchanged 4,041 files / 84,888,290 B `7332e5df…`.
- Bare `review-origin.git`: **3,692 files / 268 dirs / 101,991,778 B**, inventory `7a9ff41e…`, content `42c65ce8…`, dirs `8cdd01b7…`, nodes `b61c9cee…`; object store 3,669 files / 101,965,330 B `8f777579…` (pre-push 3,647 / 101,953,937 B `a793ae15…`, +22 objects/+11,393 B; bare total pre-push 3,670 / 101,980,385 B +22 files/+11,393 B).

## Limits

Read-only documentary/byte/object/index/PDF verification only, not a new semantic/visual PDF review or new Human consent. Push pre-state was verified from preserved push evidence and consistency with current post-state (no independent pre-push snapshot); no continuous no-drift claim. History remains partial/shallow at `774dd39a…`; local-only retention, not off-host backup. Prior research limitations (W34 2 / SP 13), whole NOT_READY, audit/adoption/net-savings open, and freeze/release pending are unchanged.

Machine companion: [independent-retention-machine.json](independent-retention-machine.json), 41,644 B SHA-256 `b6440d2071e604607237cccb9f073d483eba439a9320027548436510fb0250f1`.
