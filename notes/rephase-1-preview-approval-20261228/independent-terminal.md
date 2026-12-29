# Independent terminal verification — Publication Preview r1 approval recording

Verdict: **PASS — INDEPENDENT_APPROVAL_VERIFICATION_PASS; no blocking finding, no unauthorized Freeze/Release, no retry.**

Scope: read-only independent verification of `execution/run-approval-r1` against the active isolated copy `.rephase-1-editorial-runtime/preview-retention-20261227T193224Z/candidate-work`, per [astra-resolution.md](astra-resolution.md) §1 and [astra-dispatch.md](astra-dispatch.md). Only this file and [independent-terminal-machine.json](independent-terminal-machine.json) were written, both in this approval packet.

## Method and constraints

- **No Git command whatsoever** (no status/readback/cat-file/rev-parse). Git state was read only by direct file reads and stdlib parsing of `.git/index` v3, loose objects and pack `.idx`/`.pack` (including deltas), refs and `HEAD`. No project import, no runner replay, no network, no subagent, no scratch/runtime write.
- Serial `nice -n 10`, `ulimit -v 4194304` (4 GiB), `python3 -B`, stdlib only.
- Input pins verified: `plan.json` `cc366052…` (11,465 B); `astra-resolution.md` `8a1f2e96…`; `human-decision.md` `f24539d6…` (1,096 B); display README `aae8bda0…` / manifest `2bf656a0…`; machine pin `09be32e4…`; helper `3ec11f40…`; adapter `dd0a06be…`; data_preflight `16f306f2…`; supervisor `307bab2f…`; all 11 source module pins; all run-evidence file pins (SP/W34 DATA, REAL, marker, stdout, stderr, supervision, post, memo-copy, pre/post observation, run-start, refusal-data-test); 0 pin failures. `run-evidence.json` `e3eb736f…` (16,342 B).

## Live delta — exactly 11 files (7 new, 4 modified, 0 deleted)

Baseline established independently without trusting the post-observation claim: the copy Git index is unchanged from pre (`74a94a02…`, 2,671,186 B, 12,456 entries, 44 extended/skip-worktree, 0 stage-nonzero, 0 intent-to-add, TREE extension 12,698 B, checksum valid); all 12,456 index `(path, mode, blob OID)` entries equal the decoded tree `dca843ff…` of reviewed commit `a7ed649f…`. Worktree Git-blob SHA-1 comparison against those entries yields exactly 4 mismatches, 0 missing entries, 44 skip-worktree paths absent, and exactly 7 files not in index/tree. The unchanged original source copy also differs from the live copy in exactly those 11 paths (7 copy-only, 4 content-different, 0 deleted). All 11 are regular mode `0o664`, nlink 1.

New (7):
- `review-data-retained/human-decisions/publication-preview-approval-20261228.md` — 1,096 B, `f24539d65a05572b20556b5de05ab741a6fc70be88a080092df3c91ad474ada6` (byte-equal to `human-decision.md`; exclusive copy)
- `sources/SP-efficient-llm-2026/gates/publication-preview-approval.json` — 784 B, `29ccdea704f358aae4c53ec9294f8345094fa5d19827e6b44cd93948ba9f4edc`
- `sources/SP-efficient-llm-2026/gates/reviews/publication-r1.json` — 1,375 B, `2b2baf286b65915e94ef9da496b7fcada76860ea9f5382fb2d7065e423cbb56a`
- `sources/SP-efficient-llm-2026/gates/reviews/approvals/publication-r1.json` — 784 B, `29ccdea7…` (byte-equal snapshot)
- `sources/2026-W34/gates/publication-preview-approval.json` — 734 B, `aa0040d4692484d51872b2f5ecd6a6fa7e8880031ee64f4889a17552b0fbaa05`
- `sources/2026-W34/gates/reviews/publication-r1.json` — 1,299 B, `92655ee58f1b10fda36ca756f338ccbd735b7423b2bf53c402862d133c122e95`
- `sources/2026-W34/gates/reviews/approvals/publication-r1.json` — 734 B, `aa0040d4…` (byte-equal snapshot)

Modified (4):
- `sources/SP-efficient-llm-2026/production-state.json` — 6,523 B, `ebe5703863660e015972d28633ccb0756b2cc9b7451defa74ca6a4bbda8c8325`
- `sources/SP-efficient-llm-2026/gates/review-index.json` — 683 B, `b18e4d4d53f5d054f16d6825dd1386b41af80a7e8be339a76e94401b10e7563a`
- `sources/2026-W34/production-state.json` — 6,328 B, `74841395f23295795e7feed2da738ed2be4a1b699e7f221aa4df23283d83a9f7`
- `sources/2026-W34/gates/review-index.json` — 644 B, `f3158563256ce3564a5ec51a1ac8c67173bca6cbee73eea43b7b259050f4db3c`

Live copy worktree: 12,419 files / 283 dirs / 353,288,596 B, inventory `356ec041…`, content `5afa40da…` (pre was 12,412 files / 353,280,593 B). Run flow summary checks: SP-DATA tree after memo = 12,413 files (`pre+1096 B`), SP-post intermediate = 12,416 files, W34-DATA current = SP-post summary, W34-post final = live summary (all 7 fields including dirs/nodes meta match).

## Source, bare and copy DB unchanged; refs/ancestry

Independently recomputed full tree inventories (same digest definition as pinned pre-observation) match pre-observation exactly, including `nodes_meta_digest`:
- copy `.git`: 4,053 files / 87,584,048 B — content `39d3dd02…`, nodes `ef76f9e0…` (byte-identical; copy index `74a94a02…` unchanged)
- original source worktree: 12,412 files / 353,280,593 B — content `81d30fb7…`, nodes `1fa9790a…` unchanged
- original source `.git`: 3,909 files / 84,156,384 B — content `e117c2ac…`, nodes `39a57126…` unchanged (index `7ecf6296…` unchanged)
- bare `review-origin.git`: 3,670 files / 101,980,385 B — content `5ed2bb94…`, nodes `6b5f0fd3…` unchanged

Refs read directly: copy HEAD `a7ed649f…`; both Profile local heads and both `origin/` tracking heads at `a7ed649f…`; `codex/rephase-candidate-recovery` at `b40de600…`; source HEAD `acde3d9f…` with both Profile heads/tracking at `004269fb…`; bare HEAD `ref: refs/heads/retained-source/deaa`, `retained-source/deaa` at `deaa75b0…`, both Profile heads at `a7ed649f…`; no `packed-refs` in copy/source/bare; shallow boundary `774dd39a…`. Commit `a7ed649f…` parsed: parent `acde3d9f…`, tree `dca843ff…`, body SHA-256 `7bacfb25…`, message SHA-256 `e0af3310…`, raw 360 B / tree raw 543 B. Walk of available commit objects confirms both prior Architecture commits are ancestors: reviewed `2454e54e…` and approved `004269fb…` (and `2454e54e…` is an ancestor of `004269fb…`), with automated `git` never invoked.

## Approval, snapshot, index, State and genuine r1 decisions

Both routes are **PUBLICATION_PREVIEW revision 1, decision APPROVED**, `reviewed_by = "Human Owner (chat approval)"`, `reviewed_repository_commit_sha = a7ed649f1e2cfdc947ebc74d87036a72239d2e0b`, `review_reference = review-data-retained/human-decisions/publication-preview-approval-20261228.md`, `reviewed_at` = actual captured UTC (SP `2026-12-28T07:08:49Z`, W34 `2026-12-28T07:11:44Z`), `requested_changes = null`, `regeneration_boundary = null`. Memo contains the exact Human quote 「十分な出来です。どちらも承認します。」, both issues, reviewed commit and the candidate/PDF SHA table matching actual bytes.

| | SP-efficient-llm-2026 | 2026-W34 |
|---|---|---|
| approval_id | `publication-preview:SP-efficient-llm-2026:afd35e40cdf0afe3f881` | `publication-preview:2026-W34:08022e60254158e09f4a` |
| review_id | `review:SP-efficient-llm-2026:publication:r1:5747f17111bb2128` | `review:2026-W34:publication:r1:cbeb81056d9d3044` |
| reviewed State (pre-approval blob) | 6,200 B `8bde1d6a…` | 6,031 B `ed778272…` |
| reviewed candidate | 1,596 B `040d75a3…` | 1,506 B `24dd3b1a…` |
| reviewed PDF | 748,333 B `347e0dd1…`, 65 pages | 380,581 B `ac61e780…`, 15 pages |
| approval / snapshot SHA | 784 B `29ccdea7…` (byte-equal) | 734 B `aa0040d4…` (byte-equal) |
| review record SHA | `2b2baf28…` | `92655ee5…` |
| review-index post SHA | `b18e4d4d…` | `f3158563…` |
| post State SHA | `ebe57038…` | `74841395…` |

- Approval/approval snapshot/record JSON field sets and values match the exact writer/review shapes (candidate then PDF artifacts; record `approval` path+SHA; `reviewed_state` = pre-approval State blob SHA; snapshot byte-equal approval). Display pack PDFs are byte-equal to the committed PDF blobs; display State snapshots equal reviewed pre-States; display candidates equal reviewed candidates. PDF page counts 65/15 independently re-derived by parsing/decompressing PDF page objects (also `/Count 65` / `/Count 15`).
- Review-index: pre blob contains one `ARCHITECTURE_REVIEW` r1 APPROVED row (record SHA `fc842409…` SP / `d2c3e5e1…` W34); post is byte-exact pre rows + exactly one appended `PUBLICATION_PREVIEW` r1 APPROVED row pointing to the exact new record path/SHA; next publication preview revision = 2; no r2 publication decision exists. Git index unchanged (no Git-index additions).
- Previous Architecture records preserved: `architecture-approval.json`, `reviews/architecture-r1.json`, `reviews/approvals/architecture-r1.json` are byte-identical to commit tree and pre pins (approval SHA `472d89ba…` SP / `55b39bc1…` W34; record `fc842409…` / `d2c3e5e1…`; snapshots equal approvals); architecture records still reference reviewed commit `2454e54e…`, decision APPROVED.
- State diff per route is exactly the 6 top-level keys `checkpoint_provenance`, `human_gate_provenance`, `human_gates`, `machine_checkpoints`, `next_action`, `terminal_reason`; history/lifecycle/target_gate/all other keys unchanged. Post: `human_gates = {architecture_review: approved, publication_preview: approved}`, architecture provenance preserved, `human_gate_provenance.publication_preview` and `checkpoint_provenance.publication_preview` = approval path+exact SHA, `machine_checkpoints.publication_preview = passed`, `freeze = pending`, `release = pending`, `checkpoint_provenance.freeze/release = null`, `next_action = stage:freeze`, `terminal_reason = null`, `lifecycle_state = RELEASE_CANDIDATE`.

## Supervision timing and unauthorized-action checks

Run directory contains exactly the 20 expected evidence files; one memo copy, one SP and one W34 invocation, no retry/duplicate logs or partials. Timeline (UTC):
`07:08:37` run start → `07:08:46` pre-observation + exclusive memo copy → `07:08:49` SP DATA/REAL/marker/supervision start + captured UTC → `07:11:40` SP exit/reaped/group gone → `07:11:44` W34 DATA/REAL/marker/supervision start + captured UTC → `07:27:27` W34 exit/reaped/group gone → `07:27:34` post-observation + run end (1,136.70 s total).

- SP supervision: pid/pgid 1134642, start mono 166913.308334, spawned 166913.309089, captured 166913.879032 (<1 s after spawn), exit observed 167084.742624, reaped 167084.751432, group gone 167084.759608; duration 171.434 s vs 1,200 s deadline (lead elapsed 170.776 s). W34: pid/pgid 1134771, start 167088.293144, spawned .293845, captured 167088.885605, exit 168031.836107, reaped .844841, group gone .852825; duration 943.542 s vs 2,400 s deadline (lead elapsed 942.860 s). Serial gap SP gone → W34 start = 3.534 s monotonic (4 s UTC). Both returncode/exit_status 0, exception null, stderr 0 bytes, stdout pins match, `timed_out/term_sent/kill_sent = false`, leader reaped, group gone after reap, no timeout/grace trigger.
- `reviewed_at` seconds equal adapter captured UTC and lie inside each supervision window; W34 recorded time is after SP completion. Run-evidence constraints: nice 0→10, RLIMIT_AS soft/hard 4 GiB, umask 002, serial, retry/cleanup disallowed; supervisor source enforces `os.nice(+10)` and `RLIMIT_AS`; isolated offline env checked by adapter. All post records `POST_PASS`, runtime_writes_exact true, guard absent after, copy `.git` unchanged, post checks 0 failed.
- **No unauthorized Freeze or Release**: gate directories contain only the 7 expected architecture/publication files per route (no freeze/release files); specific freeze/release approval/record paths absent; guard `acceptance-revision.guard.json` absent for both; states and machine controls remain freeze/release pending with null provenance; no commit/push/network/Production action in evidence.

## Caveats

1. This is a read-only independent documentary/byte/timing verification, not a new semantic or visual review of the PDFs and not new Human consent. The chat reply is an operator transcription; no chat timestamp exists, so actual UTC recording instants are used and verified against approved evidence.
2. Pre/post observation files and run evidence are self-recorded by the supervised run; this review independently re-derived their pins/digests/state/contents, not continuous external monitoring. Process nice/RLIMIT_AS inheritance is supported by recorded supervisor constraints and supervisor source, not an external `/proc` snapshot of the child.
3. Git history is partial/shallow at `774dd39a…`; ancestry and unchanged DB checks are limited to available objects/refs. No full object-store fsck/all-blob decode or off-host backup claim: all 312 trees / 12,456 tree entries were decoded and matched to the unchanged index, every non-skip worktree file was content-hashed against its index blob OID, and key blobs (pre-States, candidates, PDFs, profiles, architecture gate files, pre review-indexes) were decoded directly.
4. No Git command was run; copy/source/bare state was verified by direct `.git` file/object parsing. Original source/bare/copy `.git` have no drift versus pinned pre-observation inventories, but that comparison is against the pinned pre-observation snapshot, not an independent earlier witness.
5. Prior review limits (W34 two / SP thirteen research limitations, whole NOT_READY, audit/adoption/net-savings open) are unchanged by this approval recording and were not re-adjudicated here.

Consolidated independent assertions: **240 passed, 0 failed** (reviewer-side checker expectation/path adjustments during construction were corrected and re-verified; no workspace defect found).
