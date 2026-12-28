# Pending Publication Preview read-only predicates — 2026-12-27 UTC

**Verdict: `PENDING_PREVIEW_READONLY_PREDICATES_PASS`.**

Real retained `scripts.survey_human_gate_v2` read-only pending-Preview predicates executed serially, SP then W34, once per route (attempt-02 after a pre-spawn supervisor harness correction; attempt-01 preserved) on the verified retained candidate-work at commit `a7ed649f1e2cfdc947ebc74d87036a72239d2e0b`, tree `dca843ff88923b095e12048fa1a250168dc5acec`. No mutator/approval/rejection/invalidation/recording API, CLI stage replay, re-render, runtime edit, network, subagent, commit, push or Human decision. Display copies/presentation were not created; independent confirmation precedes presentation per root §6.

## Exact identity, pins and scope

- Candidate-work: `.rephase-1-editorial-runtime/preview-retention-20261227T193224Z/candidate-work`; detached HEAD raw `a7ed649f… + "\n"`; index `74a94a0209d06de6fe399a8bf6c1242f6b60a0c082057b248faa422e4d47be4e`; parent `acde3d9f874bfe7e38babbbf38279c9b3049dcb8`; commit loose object sha1 `a7ed649f…`, body 349 B SHA256 `7bacfb254736a9f977e496db581e78e058750c852b66275f8d06806bfb08dd70`, message SHA256 `e0af3310…`; tree object sha1 `dca843ff…`, raw 543 B.
- Copy refs direct files: heads `weekly/2026-W34-v2-work` and `special/efficient-llm-2026-work` = `a7ed649f…`; tracking refs same; `codex/rephase-candidate-recovery` = `b40de600…`; no packed-refs. Bare heads: both Profile branches `a7ed649f…`, `codex/rephase-candidate-recovery` `b40de600…`, `retained-source/deaa` `deaa75b0…`; bare HEAD symbolic `ref: refs/heads/retained-source/deaa\n`. Original source HEAD remains `acde3d9f…`.
- Machine pins loaded/verified from [push-v2.json](../push-v2.json) (SHA256 `290d5565…`), [setup.json](../setup.json) (`3a2edf8f…`), [independent-commit-machine.json](../independent-commit-machine.json) (`e2eed065…`), source-operation plan (`e4cd6606…`), weekly-02 plan (`92f62fc1…`), advance-v3 plan (`96b5f4c6…`) and confirmation (`48734dba…`). No manual duplicate route pins; full inventories match push-v2 post pins.
- Pre/post full inventories (identical pre and post, match push-v2 post pins):
  - source_worktree `3c9a086d…` (12412 files/283 dirs/353280593 B; metadata `1fa9790a…`), source_git `1ee96884…` (3909/279/84156384; metadata `39a57126…`)
  - copy_worktree `3c9a086d…` (metadata `0e2ad2c0…`), copy_git `78d19650…` (4053/279/87584048; metadata `ef76f9e0…`), copy index `74a94a02…`
  - bare `128b1c44…` (3670/268/101980385; metadata `6b5f0fd3…`)
- Original source, retained copy (worktree/.git/index), and bare unchanged pre/post; pending State/gate surface unchanged.

## Signatures inspected before calls

Retained `scripts/survey_human_gate_v2.py` SHA256 `101792ad8070607e3f735ddf6e0f6d60f0b3c77afeaab85347cc87e5bee246b6`, 74,902 B, loaded from candidate-work by the child. Exact `inspect.signature` checks matched the prepared expected map for `_state_context`, `_dm022_require_ready`, `_validate_gate_pending`, `_current_pending_gate`, `_load_review_index`, `_next_revision`, `_authority`, `_reviewed_artifacts`, `_require_expected_branch_head`, `_review_commit`. Child call order was exactly that list. Child AST contains only those ten `hg` predicates (plus `hg.__file__`), no subprocess and no mutator/write call.

## Predicate results

| Fact | SP-efficient-llm-2026 | 2026-W34 |
|---|---|---|
| State (`sources/<issue>/production-state.json`) | `8bde1d6a3e7b92a6ca150f988142d28996e1201d20324bf8d83a46e6c544c439` | `ed7782721e812730531ad2f08fb0acf9401ea7abb22a27035bf8f396d360205c` |
| Profile SHA256 | `aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45` | `2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1` |
| Lifecycle / next / terminal | `RELEASE_CANDIDATE` / `PUBLICATION_PREVIEW` / `HUMAN_GATE_REACHED` | same |
| `human_gates` | `architecture_review=approved`, `publication_preview=pending` | same |
| `human_gate_provenance.publication_preview` | `null` | `null` |
| `_state_context` / `_dm022_require_ready` / `_validate_gate_pending` | PASS / PASS / PASS | PASS / PASS / PASS |
| `_current_pending_gate` | `PUBLICATION_PREVIEW` | `PUBLICATION_PREVIEW` |
| Review index | `03d06ca184cd944f75bea1f4bb90ba7f944ea9881512d767bf06dec7e6867938` | `c33cd6a2ef0a604dba35b8db22e7839851c0400fcef03b6bc10e2b9bd16f6486` |
| Review rows | 1 × `ARCHITECTURE_REVIEW` r1 APPROVED, record `fc842409…` | 1 × `ARCHITECTURE_REVIEW` r1 APPROVED, record `d2c3e5e1…` |
| `_next_revision(..., "PUBLICATION_PREVIEW", None)` | `1` | `1` |
| `_authority(state)` | path+SHA `8bde1d6a…` | path+SHA `ed778272…` |
| Reviewed artifacts (`require_current_candidate_validity=True`) | Candidate `040d75a3271d26484d084e1378c8158056b6c28d7736bc9d540547685408c495`; PDF `347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93` | Candidate `24dd3b1a87141be987472e7b06c193216d8c2dfd9abde1fb6e1ed60f6010da2c`; PDF `ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b` |
| `_require_expected_branch_head` | `special/efficient-llm-2026-work == a7ed649f…` PASS | `weekly/2026-W34-v2-work == a7ed649f…` PASS |
| `_review_commit` exact override | `commit_sha=a7ed649f…` matches, State + 2 artifacts byte/reachability checks PASS | same |
| Pending approval/review record absence (`lexists`) | publication approval absent; publication-r1 review record absent | same |

## Supervision, records and time

- Reviewed pure v5 `run_supervised` block only, loaded via AST from `notes/rephase-1-reader-layout-20261226/source-operation/code/source_supervisor.py` (53,467 B, SHA256 `3ec11f40…`); all 10 block hashes verified (`run_supervised` `d016c4bf…`); old runner functions not loaded.
- Nice 0→10 and RLIMIT_AS 4294967296/4294967296 applied before children; serial; children ran with isolated `HOME`/`TMPDIR`/`XDG_CONFIG_HOME`/`XDG_CACHE_HOME` under `/tmp/opencode/preview-pending-20261227T203200Z`, `PYTHONUSERBASE=/home/eariver/.local`, `PYTHONDONTWRITEBYTECODE=1`, `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_SYSTEM=/dev/null`, `GIT_ALLOW_PROTOCOL=file`, terminal prompt/askpass/ssh disabled; no forbidden Git overrides. No operator Git commands; only product read-only Git calls in verified cwd.
- SP child: rc 0, 32.385 s, 2026-12-27T20:29:20Z→20:29:53Z, stdout 6401 B `9b052c19…`, stderr 0 B; no timeout/TERM/KILL; leader reaped; group gone after reap.
- W34 child: rc 0, 175.812 s, 2026-12-27T20:29:58Z→20:32:55Z, stdout 6232 B `32d217f6…`, stderr 0 B; no timeout/TERM/KILL; leader reaped; group gone after reap.
- Supervisor total 229.062 s; timeouts 1200 s / grace 5 s; exclusive DATA/marker/REAL/log/supervision/post records per route under [run-pending-preview-02/](run-pending-preview-02/). Evidence: [run-evidence.json](run-pending-preview-02/run-evidence.json) SHA256 `f70d27e9…`; [pre-observation.json](run-pending-preview-02/pre-observation.json) `d2c4c7ad…`; [post-observation.json](run-pending-preview-02/post-observation.json) `a5687387…`.

## Preserved pre-spawn harness error (attempt-01)

The first supervisor attempt stopped before spawning any child (no child process, no stdout/stderr/supervision, no candidate/DB change) on an operator-harness coding error: `AttributeError: 'dict' object has no attribute 'run_supervised'` when calling the loaded helper namespace. Its raw run directory [run-pending-preview-01/](run-pending-preview-01/), its script/plan/preparation copies in [attempt-01-harness-error/](attempt-01-harness-error/) and scratch `/tmp/opencode/preview-pending-20261227T202600Z` are preserved. The harness call was corrected (`["run_supervised"]`) and fresh attempt-02 ran the predicates once per route; no product predicate was re-run after a predicate failure.

## Scripts / files

- [pending_supervisor.py](pending_supervisor.py) (`0cb0a59d…`, 67332 B), [pending_child.py](pending_child.py) (`17227713…`, 15868 B), [plan.json](plan.json) (`9053c59c…`), [preparation.json](preparation.json) (`ef38331a…`), [attempt-01-harness-error/](attempt-01-harness-error/).
