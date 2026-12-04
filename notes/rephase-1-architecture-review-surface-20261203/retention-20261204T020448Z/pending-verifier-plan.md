# Pending verifier + launch plans — FROZEN FOR ROOT REVIEW ONLY, DO NOT EXECUTE

Packet: `notes/rephase-1-architecture-review-surface-20261203/retention-20261204T020448Z/`
Authority: root §11 + §12. Actual snapshot `2454e54e…` retained via atomic push (see `raw-retain-20261204T020541Z/summary.json`).
No project execution yet. No writer, no fake approval, no `validate_stage` at Human Gate.

## Frozen files (this packet)
- `pending-verifier.py` — compact pending-only verifier, read-only.
- `launch-2026-W34.sh` / `launch-2026-W34.json` — W34 exact argv/cwd/env/source/snapshot, 1200s TERM5/KILL new session.
- `launch-SP-efficient-llm-2026.sh` / `launch-SP-efficient-llm-2026.json` — SP same.
- `raw-retain-20261204T020541Z/` — corrected retention raw (packet-only, preferred retrieval).
- `preserved-retain-snapshot-20261204T020237Z/` — byte-exact copy of failed 020237 raw (wrapper expectation bug, no mutation).
- `preserved-arch-retain-20261204T020800Z.py` — original script before correction.
- `corrected-arch-retain-20261204T020448Z.py` — corrected script actually executed.

## Verifier binding (mechanical, no hand constants)
- Snapshot/tree/parent + 12347/4150 + 8 States pins loaded at runtime from:
  `independent-snapshot-resolution-machine.json` (packet `independent-snapshot-resolution-20261204T015235Z/`).
- Inclusion 12298 rows loaded from candidate `review-data-retained/inclusion-inventory-20261204T012413Z.json`; length verified vs manifest counts.
- Git-only 45 loaded from candidate `review-data-retained/git-only-retained-inventory-20261204T013614Z.json`.
- No hardcoded SHA/counts in script; counts taken from manifests at runtime.
- Real module path recorded: `candidate-work/scripts/survey_human_gate_v2.py`.
- Exact child argv/cwd/env in launch JSONs; raw only under `raw-pending-W34/` / `raw-pending-SP/` (not created yet).

## Read-only API use (exact signatures)
- `_state_context(repo_root, cfg, state_path) -> (state, profile, source_root)`
- `_dm022_require_ready(repo_root, state_path) -> None` (active)
- `_validate_gate_pending(state, "ARCHITECTURE_REVIEW") -> None` (active)
- `_validate_pending_gate_surface(repo_root, cfg, state, profile, gate) -> artifacts`
  labelled supplemental operator read-only surface check, NOT direct approval, NOT invalidation; returns refs, no algorithm duplication.
- `_review_commit(repo_root, override=exp_head, work_branch, reviewed_state, artifacts) -> SHA`
  actual direct durable check for State+configured artifact bytes/reachability.
- `_require_expected_branch_head(repo_root, work_branch, exp_head) -> None`
  labelled operator stale-surface observation, NOT rewritten requirement.

No `record_architecture_approval`, approve/request-changes, invalidation writer, fake decision payload, or `validate_stage`.

## Child constraints (launcher enforces)
`setsid timeout --signal=TERM --kill-after=5 1200 env <scrubbed> python3 pending-verifier.py …`
Owned new session, TERM then 5s KILL, wait/reap, stdout/stderr/PID/UTC/wall/exit saved, output only packet raw.
Wrapper writes exclusive marker, uses mechanical pins, compares `status --no-renames` / `show-ref` / `HEAD` pre/post (must equal).
Any failure STOPs; root reviews this frozen plan before any child.

## Retention result (actual, not repeated old counts)
See `raw-retain-20261204T020541Z/summary.json` + push stderr/exit. Bare now holds both Profile branches at snapshot;
candidate holds locals + automatic `refs/remotes/origin/*` at snapshot; 12347/4150 zero-missing both DBs; retained-source/deaa unchanged.
Source/dossier/State unchanged; no new commit.

Tool deviation: `apply_patch` unavailable, used `edit/write` only, disclosed. Scratch `/tmp/opencode` for scripts; no subagents.
