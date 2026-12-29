# Publication Preview r1 approval — preparation only

Status: **PREPARED_ONLY — no mutating API call, memo copy, runtime write, project import, Git command, network or subagent run.**

## Authority and exact target

- Human reply `十分な出来です。どちらも承認します。` in [human-decision.md](../human-decision.md) (`f24539d6…`, 1,096 B), bound to Preview r1 [README](../../../outputs/publication-preview-a7ed649f/README.md) and [astra-resolution.md](../astra-resolution.md) §1 (`8a1f2e96…`, 1,702 B).
- Only `.rephase-1-editorial-runtime/preview-retention-20261227T193224Z/candidate-work`, reviewed commit `a7ed649f1e2cfdc947ebc74d87036a72239d2e0b`, parent `acde3d9f874bfe7e38babbbf38279c9b3049dcb8`, tree `dca843ff88923b095e12048fa1a250168dc5acec`.
- `reviewed_by = "Human Owner (chat approval)"`; `reviewed_repository_commit_sha = a7ed649f1e2cfdc947ebc74d87036a72239d2e0b`; `expected_revision = 1`; `reviewed_at` captured by the child as actual UTC immediately before each API call.
- One exclusive copy of the decision memo to `review-data-retained/human-decisions/publication-preview-approval-20261228.md`; `review_reference` is that repository-relative path.

## Sequence and control

1. Pure stdlib DATA preflight (`preflight-observation.json`, 371/371 checks pass): full worktree and `.git` inventory pins for source/copy/bare; both local, tracking and bare Profile heads; commit/tree objects; index pins; original source, retained State and display snapshot State; Candidate/PDF exact hashes and page counts (SP 65, W34 15); architecture gate files; publication approval/review/snapshot/memo absence; both guard paths absent; next publication preview revision = 1.
2. Refusal/data/test before writes: read-only negative checks, five in-memory plan-mutation refusal tests, script compile/AST checks, 10 pinned pure v5 helper blocks, expected signature map, and exact route/path/config consistency.
3. One exclusive memo copy (O_EXCL/O_NOFOLLOW, mode 0664), then serial normal API calls: **`SP-efficient-llm-2026` first, `2026-W34` second**, no parallel, no retry, no cleanup/rollback.
4. Each route: DATA record -> exclusive marker -> REAL record -> owned-group child using `python3 -B` normal unpatched `survey_human_gate_v2.record_publication_preview_approval` -> post checks -> next route. Any nonzero/refusal/timeout/drift stops immediately, preserves partial files and reports.

Process control: nice +10, `RLIMIT_AS = 4 GiB`, umask 002, serial; isolated `HOME/TMPDIR/XDG_*` under `/tmp/opencode/preview-approval-20261228T064300Z`; offline Git environment; no operator Git commands; no commit/push/network/Production. Per-child monotonic deadlines: **SP 1,200 s, W34 2,400 s**; TERM then 5 s grace then KILL/reap of owned process group; check group gone.

## Actual API inspection and expected writes

`record_publication_preview_approval(repo_root, cfg, state_path, reviewed_by, reviewed_at, review_reference, *, expected_revision=None, reviewed_commit_sha=None) -> (updated_state, record_path, index_path)` (actual signature pinned in `plan.json`).

Downstream checked calls include `_state_context`, `_dm022_require_ready`, `_validate_gate_pending`, `_load_review_index`, `_next_revision`, `_authority`, `_reviewed_artifacts` (validate_candidate + PDF), `_review_commit` (override SHA; reachability), `agent.approve_publication_preview` (verify_agent_state_basis, READY entry/prepublish, validate_candidate, build_preview_approval twice deriving State through manuscript, State validation and State write), `_snapshot_approval`, `_write_review_record` and read-only validation. No other writer is called.

Exact per-route writes (5 paths each, plus memo; no other worktree/DB/ref/index changes):

- new `sources/<issue>/gates/publication-preview-approval.json`
- new `sources/<issue>/gates/reviews/approvals/publication-r1.json` (byte-equal snapshot)
- new `sources/<issue>/gates/reviews/publication-r1.json`
- modified `sources/<issue>/gates/review-index.json` (preserve architecture r1 row; append PUBLICATION_PREVIEW r1 APPROVED exact record ref)
- modified `sources/<issue>/production-state.json` (publication_preview approved; canonical approval provenance; publication_preview checkpoint passed/provenance; `next_action=stage:freeze`; `terminal_reason=null`; all other keys/history unchanged; architecture preserved)

Expected total delta: 7 new files (memo + 3 new per route), 4 modified files (State + review index per route), 0 deletions; `.git` and original source/bare byte-identical pre/post; no guard created.

## Timing estimate and evidence

- Pending baseline: SP 32.385 s, W34 175.812 s for State+READY (5 adopted-graph full validations + 1 candidate validation + read-only Git). Approval repeats **25 adopted-graph full validations** (3 State validations × 3 PREARCH proofs = 9; 8 readiness calls × 2 full = 16), includes **8 completion-receipt rechecks**, **4 candidate validations**, and 5 route writes.
- Estimate: SP **~130–220 s** against 1,200 s deadline; W34 **~750–1,100 s** against 2,400 s deadline. Selected deadlines retain ≥ ~2× upper-estimate headroom while stopping mid-operation only at the deadline.
- Prepared files: [plan.json](plan.json), [adapter.py](adapter.py), [data_preflight.py](data_preflight.py), [supervisor.py](supervisor.py), [preflight-observation.json](preflight-observation.json). Runtime execution directory and scratch are intentionally still absent.

## Blockers

None for preparation. Execution requires the separate independent check/authorization before any state change; no such execution or runtime write was performed here.
