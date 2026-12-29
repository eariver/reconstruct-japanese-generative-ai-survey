# Isolated two-edition Freeze — preparation only (2026-12-29)

Status: **PREPARED_ONLY — no Freeze, stage validation, advance, marker, runtime write, project import/execution, Git command, network, subagent or Release workflow was executed.** Preparation files and read-only DATA preflight only. Machine plan: [plan.json](plan.json). DATA preflight: [data-preflight.json](data-preflight.json) (`567/567` checks pass; stdlib only; no Git commands).

## Authority and exact target

- Authority: [astra-resolution.md](../astra-resolution.md) §2, [entry.md](../entry.md), [entry-machine.json](../entry-machine.json), [independent-retention-machine.json](../../rephase-1-approval-retention-20261228/independent-retention-machine.json).
- Only active `.rephase-1-editorial-runtime/preview-retention-20261227T193224Z/candidate-work`; bare `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/review-origin.git`; approved HEAD `7b58f2810d91f38cc1006a619b40a091fa1d2e4b`, parent `a7ed649f1e2cfdc947ebc74d87036a72239d2e0b`, tree `541b1df45c0049b836d2df16d8ad788a3dea1718`.
- Serial order: **SP-efficient-llm-2026 first, 2026-W34 second**. Public release identities are profile-derived: `special/efficient-llm-2026` and `weekly/2026-W34` (legacy issue-id/special-regex helpers are not used).
- Pre-state bytes pinned for both States; full worktree (12,419 files / 283 dirs / 353,288,596 B), copy `.git` (4,075 / 279 / 87,597,299 B), bare (3,692 / 268 / 101,991,778 B), index, object counts/digests, refs, HEAD and result commit object pinned and re-verified by DATA preflight.

## Exact per-route sequence (SP then W34)

1. **FREEZE** — `adapter.py` calls `survey_profiled_freeze_v2._safe_state_profile`, verifies canonical Candidate/approval/visual/profile pins and profile-derived identity, no renewal/revalidation pointer, prior `VALIDATED_DRAFT` checkpoint `checkpoints: []`, guard absent and targets absent, then calls guarded `survey_publication_v2.build_freeze` with actual UTC `datetime.now(timezone.utc)`, approved Candidate PDF bytes, and no override. Writes only `publication/v2/freeze-record-v2.json` and `release-manifest-v2.json`. Both built-in `require_research_operation_ready` checks run inside `build_freeze` (entry and prepublish). The unguarded profiled CLI/legacy `validate_freeze` is not used.
2. **STAGE_VALIDATION** — normal CLI `python3 -B -m scripts.survey_stage_validation_v2 --repo-root <copy> --state <state_rel> --artifact freeze-record=... --artifact release-manifest=... --artifact visual-review-record=... --output <new-report-rel>` (no `--recorded-at`; CLI generates actual UTC). Exact three current artifacts; `visual-review-record` is the immutable Candidate pre-preview `publication/v2/visual-review-v2.json`. Writes only the exclusive `CORE_STAGE_CONTRACT` report (`0o644`) pinning current result HEAD `7b58f281…`, pre-State/Profile/contract and all three artifacts.
3. **ADVANCE** — after the report is verified PASS with exact fields/bytes/State/Profile/implementation/timestamp window, install one new exclusive repository-local deterministic review input (`stage-reviews/freeze-advance-stage-<short>.json`, `O_EXCL|O_NOFOLLOW`, `0o664`, no caller `status`/result authority), then normal CLI `python3 -B -m scripts.survey_agent_control_v2 --repo-root <copy> advance-stage --state <state_rel> --artifact ...x3 --reviews <review-input-rel> --summary <pinned>` (no `--recorded-at`, no `--implementation-sha`; CLI generates actual UTC and current HEAD). Writes canonical `orchestration/v2/checkpoints/RELEASE_CANDIDATE.json` (`0o664`) then the State (`0o664`) to `FROZEN` (`next_action=stage:release`, `terminal_reason=null`, `machine_checkpoints.freeze=passed`, freeze provenance exact checkpoint, history appended to 10 rows, Human gates preserved). Stop at `FROZEN`; no Release workflow.

## Source constraints verified by static AST/text DATA preflight

- `build_freeze` signature/keys/install order checked; readiness called twice; Freeze pair installed exclusively and revalidated; no subprocess/network in writer.
- `_safe_state_profile` validates State via `validate_agent_state`, requires `RELEASE_CANDIDATE`, approved Publication Preview, profile SHA and repo-local source_root.
- Stage validator `REQUIRED_CURRENT["RELEASE_CANDIDATE"]` is exactly `{"freeze-record","release-manifest","visual-review-record"}`; missing/extra current artifacts refused; report exclusive `0o644`; RELEASE_CANDIDATE semantics bind exact Candidate pre-preview VISUAL, approval, Freeze/Manifest and PDF chain.
- Prior Candidate resolution: `VALIDATED_DRAFT.json` has `checkpoints: []`; state `checkpoint_provenance.validation` points to `DRAFT_COMPLETE.json`; stage `_prior_artifacts` resolves `publication-candidate` through `_publication_approval_artifacts` (approved Publication Preview provenance), not the empty checkpoint list. Candidate path/SHA match approval and canonical source path.
- Config `stage_plan.RELEASE_CANDIDATE.artifacts` lists only the two configured names while schema `freezeArtifacts` and stage validation require the third `visual-review-record`; plan passes all three explicitly to both validation and advance.
- Review input schema exact five fields (`check_id, kind, executor, evidence, result_path`); caller `status` is refused; result authority is computed by the loader.
- Public identity/profile title derives from profile `paths.survey_root` basename + `publication_profile`; both profile JSONs, quality bundles, candidates, approvals and visual reviews bound to the same identity.
- True CLI-generated times: no `--recorded-at`, `--implementation-sha` or `--frozen-at` override in any argv; adapter captures `datetime.now(timezone.utc)`; stage CLI and advance CLI default to `datetime.now(timezone.utc)`; advance resolves HEAD via normal `git rev-parse HEAD` child read only.

## Allowed files/modes and evidence discipline

- Per route (all parent dirs exist; no dir changes, no deletions):
  - FREEZE: new `freeze-record-v2.json` `0o775`, `release-manifest-v2.json` `0o775` (writer `os.open` default mode `0o777` under supervisor umask `0o002`).
  - STAGE_VALIDATION: new report `0o644`.
  - ADVANCE: new review input `0o664`, new checkpoint `0o664`, modified State `0o664`.
  - Overall both routes: 10 new files, 2 modified States; copy `.git` and bare byte-identical; protected inputs (both PDFs, candidate, approval, visual, reviews, profiles, manuscripts, sources, bundles, PREARCH records, memo) never changed.
- Each step: full worktree chain equal to previous verified post → DATA (preconditions + predictions) → fresh exclusive marker → REAL preflight → pinned v5 `run_supervised` child → post delta/mode/state/child-window checks → next step. Fresh marker and REAL created only after DATA; Review input only after verified report PASS.
- Supervision: serial, nice +10, `RLIMIT_AS` 4 GiB, child umask `0o002`, isolated `HOME/TMPDIR/XDG` under `/tmp/opencode`, `PYTHONUSERBASE=/home/eariver/.local`, `PYTHONDONTWRITEBYTECODE=1`, no Git overrides/lazy fetch/optional locks/system or global config, no network/PYTHONPATH. Per child 1200 s monotonic deadline, TERM then 5 s grace then KILL/reap, owned process group gone check. No retry/cleanup; failures and partials preserved and execution stops immediately.

## Invocation boundaries and confirmation needs

- Preparation work only under `notes/rephase-1-freeze-20261229/preparation/`. Execution run directory `notes/rephase-1-freeze-20261229/execution/run-freeze-01` and scratch `/tmp/opencode/freeze-20261228T193000Z` are absent and will be created exclusively only on dispatch.
- No execution is authorized by this preparation. Requires separate **independent plan confirmation** and **explicit root dispatch** before running `supervisor.py`.
- Unresolved/qualifications: Freeze pair, report, checkpoint and State writes are non-atomic prefixes (no rollback; identical retry only if later explicitly authorized); fixed 1200 s per-child deadline is unmeasured for these routes (timing should be watched; timeout preserves partials and stops); no Release, merge verification, branch action, commit or push is in scope. `AUTHORIZED` status in an isolated release manifest is not publication permission.
