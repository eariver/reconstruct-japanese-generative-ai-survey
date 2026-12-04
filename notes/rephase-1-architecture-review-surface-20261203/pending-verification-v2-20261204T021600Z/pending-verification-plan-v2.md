# Pending verification v2 — FROZEN FOR ROOT + INDEPENDENT REVIEW ONLY, DO NOT EXECUTE PROJECT CHILD

Packet: `notes/rephase-1-architecture-review-surface-20261203/pending-verification-v2-20261204T021600Z/`
Authority: `astra-operation-resolution.md` §§11–13. Old `retention-20261204T020448Z/pending-verifier.py` + commented launch scaffolding REJECTED, preserved unchanged, not executed.

## Frozen files (this packet, runnable code not comments)

- `content_guard.py` SHA256 `a46db8823c03c0ac0fac64b444215855b612b2cdc0e5310ad863265ae3f0486d` — shared stdlib-only guard + `run_supervised` (new session, 1200s monotonic, TERM5/KILL, reap, numeric exit/timeout, exclusive raw). No project validator, no generic framework.
- `pending_verifier_v2.py` SHA256 `9c053c07dd8267fac5e5a892b654a3a6a76ece23ec3b1fbaab79010aad9af8d4` — packet-specific child verifier, read-only.
- `parent_launcher_v2.py` SHA256 `0f9d25db156506067674bf29e60a39fc31887c27e043a324f302e15a7ebc3218` — actual runnable parent supervisor (Popen new session, 1200s, TERM5/KILL, exclusive raw outside candidate, post-observation without promoting failure).
- `launch-2026-W34.json` SHA256 `0b851ca40135a0cd7e0446ec531279b6dbea544fc2a525aa66e41d79b0e126ee` — immutable W34 plan (cwd=candidate, explicit PYTHONPATH=candidate, bytecode disabled, argv/env/snapshot bound).
- `launch-SP-efficient-llm-2026.json` SHA256 `029ce96b4acdeca6bd71729391fcc71199c7f1aba915e092802ab67e966eec04` — immutable SP plan, same supervisor binding.
- `preparation-machine.json` — machine pins, full metadata, control outcomes, issues (mechanical, no hand terminal list).

No project child has been executed from this packet. Independent scoped source review required before any actual 1200s child.

## Binding (mechanical, no hand-transcribed terminal constants in code)

- Expected snapshot loaded at runtime from `independent-snapshot-resolution-machine.json`: HEAD `2454e54e…`, tree `a5483f43…`, parent `deaa75b0…`, tree_total 12347, distinct 4150, remaining45 45. Code uses direct indexing, no `get(...,[])` fallback, no `pass` on mismatch. Launch JSONs record the same snapshot for traceability; child re-loads mechanically.
- Full 12347 tree OIDs/modes from actual `2454` via Git-only verified bare/path (`ls-tree -r -z`), cand==bare required. Inclusion 12298 + Git-only 45 + new4 4 == 12347 checked.
- All 12302 physical bytes (12298 + 4) checked against Git blob hashes before+after via `hash-object` vs tree OID + `sha256` before/after equality. 45 Git-only paths verified absent via `lexists` + blobs available both DBs via `batch-check`. No extra/alias/caches: `os.walk` set must equal expected 12302 set; `.git` excluded, symlinks are STOP.
- Source776 expected SHA/modes from frozen `complete-stage-validation-scaling-manifest.json` SHA256 `2d3407887f08090b9fee230c95624631fc0d0cc4de0624df3c617559e0fbad96`/188236B, strict schema (`files`/`intended_files`/per-row `bytes`/`git_mode`/`kind`/`physical_mode`/`sha256`, no fallback). Physical `0o664`/`0o775` vs frozen manifest for source, `0o664` for 100644 else `0o775` otherwise. Baseline modes from prior inclusion data, not runtime fresh rebaseline.
- Retained inventories match committed bytes before parsing: `git show HEAD:<new4>` vs working bytes SHA equality, then parse. Full before/after content (not status-only). `.git` independent ordinary dir validated before any Git; HEAD/parent/tree, local/bare/tracking refs (`weekly/2026-W34-v2-work`, `special/efficient-llm-2026-work`, `origin/*` at snapshot, `retained-source/deaa` at parent), origin endpoint absolute sibling bare — all bound.
- Child env scrubbed: no `GIT_*`/`PYTHONPATH` overrides inherited; `PYTHONPATH=candidate`, `cwd=candidate`, `PYTHONDONTWRITEBYTECODE=1`. `hg.__file__`/`core.__file__` resolved paths + SHA logged after import, not desired-string.

## Read-only API use (actual signatures)

- `hg._state_context(repo_root, cfg, state_path)` → `(state, profile, source_root)`
- `hg._dm022_require_ready(repo_root, state_path)` → `None`
- `hg._validate_gate_pending(state, "ARCHITECTURE_REVIEW")` → `None`
- supplemental operator read-only `hg._validate_pending_gate_surface(repo_root, cfg, state, profile, gate)` → artifacts (labelled NOT direct approval, NOT invalidation)
- actual direct `hg._review_commit(repo_root, exp_head, work_branch, reviewed_state via _authority, artifacts)` → SHA must equal snapshot
- labelled `hg._require_expected_branch_head(repo_root, work_branch, exp_head)` (operator stale-surface observation, NOT rewritten requirement)

No `record_architecture_approval`/approve/request-changes/invalidation writers, no fake payloads, no `validate_stage`, no `drafting.validate_architecture_approval`.

## Parent supervision (actual, not `timeout` flag)

- `content_guard.run_supervised` via `subprocess.Popen(start_new_session=True)`, `communicate(timeout=1200)`, owned-group `TERM` then 5s `KILL`, wait/reap, numeric child rc vs wrapper/timeout, actual PID/PGID logged. No sleep-polling loop. Exclusive `raw-pending-<issue>/` + marker outside candidate; stdout/stderr/PID/PGID/UTC/wall/argv/cwd/env saved. Post-observation (`HEAD`, `status --no-renames`) retained after failure without promoting it to success.

## Controls done (harmless stdlib only, same supervisor, no project import)

- `ast.parse` + `compile()` memory-only for all 3 py files (no `py_compile`); JSON parses for both launches.
- Same `run_supervised` exercised in `/tmp/opencode/pending-v2-supervisor-controls-20261204T021651Z/`: success exit0, nonzero exit3, short-timeout TERM, TERM-ignore KILL (exit -9, `killed=1`). Unique raw saved, fixtures inspected before launch (see `preparation-machine.json`). No fake project PASS, no project import.
- Tool deviation: `apply_patch` unavailable, used `edit`/`write` only, disclosed. Scratch only `/tmp/opencode`. No subagents. Old retention draft preserved unchanged.

## Return contract

Independent review before any actual project child. Any unexpected script error/gate failure STOPs to root; no local retry/new attempt/overwrite. See `preparation-machine.json` for exact paths, pins, metadata, outcomes, issues.
