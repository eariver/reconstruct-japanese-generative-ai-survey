# Pending verification v3 — FROZEN FOR ROOT + INDEPENDENT REVIEW ONLY, DO NOT EXECUTE PROJECT CHILD

Packet: `notes/rephase-1-architecture-review-surface-20261203/pending-verification-v3-20261204T022300Z/`
Authority: `astra-operation-resolution.md` §14. V2 retained (`pending-verification-v2-20261204T021600Z/`), not executed. This v3 fixes ONLY §14 listed gaps.

## Frozen files (runnable code, not comments)

- `content_guard.py` SHA256 `141f0093a2956994bcb4d89a0ebcb51203e1de23edf3d5512131af568c88ae13` — shared stdlib guard: `run_supervised(..., new_session)` (top True, nested Git False, TERM vs proc.terminate/KILL vs proc.kill, reap, numeric rc/timeout, actual PID/PGID), `git_blob_oid` (SHA1 blob header from read bytes), `observe_full` (single reusable content/inventory/HEAD/ref/origin/absence check, strict shapes, no fallback, raises never swallows).
- `pending_verifier_v3.py` SHA256 `934a5455857701a384b321bb8fce1f121ba9141bfd1c4c326c8dd382a24f13d1` — child: parent-raw-root vs exclusive `child/` subdir, blob-SHA1 from read bytes (no 12302 Git), one strict batch, numeric raw names, source776 SHA256/bytes/gitmode/physical full, nonsource exec-bit + pre/post preservation (no uniform 664), module path+SHA assert, exact pre/post incl newfiles/both States/refs/config/origin/approval lexists, postcheck fail-closed, nested Git no-setsid.
- `parent_launcher_v3.py` SHA256 `6dc216033ef286409cc66d8d95fc4fed3eae74bf25ae2ef6712e9813b4d6e9d5` — actual parent: binds input-manifest hashes (verifier/guard/parent/indep/source-manifest SHA+bytes) before child, enforces code/plan/source identity, one owned project group (new_session True top only), post-observation via shared guard (reusable after timeout), child0+postcheck-fail → nonzero, child-fail never promoted.
- `data_preflight_v3.py` SHA256 `5d49f7b81a2a65a7052542b052e548245123d4195530bb4939e7970a17b00ed5` — DATA-ONLY preflight (no project imports/APIs), separate `data-preflight-*` raw, never consumes real marker.
- `launch-2026-W34.json` SHA256 `645aa2b5f54ab7729c0ebec05f33927c008c367aa818642de8a389f11e39373b` — immutable W34 plan (cwd=candidate, PYTHONPATH=candidate, bytecode disabled, argv→`child/`, raw_root bound, manifest hashes bound).
- `launch-SP-efficient-llm-2026.json` SHA256 `30ad84010a3925d4d1f24e48037365b0179aa9a8f66b99c100713eb62a6d9ea5` — immutable SP plan, same binding.
- `preparation-machine.json` — pins, metadata, control outcomes, data-preflight, issues.

No project child executed. Independent scoped review required before two real children; do not claim Gate validation.

## Binding (mechanical, no hand terminal list in code)

- Snapshot from `independent-snapshot-resolution-machine.json` at runtime: HEAD `2454e54e…`, tree `a5483f43…`, parent `deaa75b0…`, 12347/4150/45, new4 4. Code uses direct indexing, no `get(...,[])`, no `pass`, no dead loops.
- Full tree via Git-only verified bare/path `ls-tree -r -z`, cand==bare. 12298+45+4==12347. All 12302 physical bytes vs tree OID via `git_blob_oid(read_bytes)`; one strict `batch-check` unique OIDs both DBs (rows/type/blob/counts exact, no missing).
- Source776 vs frozen `complete-stage-validation-scaling-manifest.json` (`2d340788…`/188236B): SHA256+bytes+gitmode+physical all compared to working bytes/modes. Nonsource: Git exec-bit semantics (`100755`⇔exec bits) + pre/post exact preservation, not uniform 664. Byte baseline = trusted committed snapshot.
- Retained new4 match committed bytes before parsing (`git show HEAD:path` vs working SHA). `.git` independent before Git. HEAD/parent/tree, local/bare/tracking refs, `retained-source/deaa`, origin absolute sibling bare, config — all bound.
- Child env scrubbed (`GIT_*`/`PYTHONPATH` overrides removed), `PYTHONPATH=candidate`, `cwd=candidate`, `PYTHONDONTWRITEBYTECODE=1`. `hg.__file__`/`core.__file__` resolved paths + SHA asserted vs pinned source manifest (not just logged).
- Read-only APIs (actual signatures): `_state_context`, `_dm022_require_ready`, `_validate_gate_pending`, supplemental `_validate_pending_gate_surface` (labelled NOT direct approval), actual `_review_commit` with `_authority`, labelled `_require_expected_branch_head`. No writers/`validate_stage`. Both States pending + approval absence via `lexists` (catches broken aliases).

## Parent supervision (actual, not timeout flag)

- `run_supervised(..., new_session=True)` for top child/harmless controls only; nested Git `new_session=False` (stay in project group, bounded reap via terminate/kill). No sleep-polling. Exclusive `raw_root/` + `child/` (child creates exclusively; parent prechecks child absent). STDOUT/STDERR/PID/PGID/UTC/wall/argv/cwd/env saved. Post-observation via shared guard after failure/timeout; child-fail never promoted; child0+postcheck-fail → nonzero (fail-closed).

## Controls + DATA-ONLY preflight (no project imports)

- `ast.parse`+`compile()` memory-only ×4, JSON OK ×2, no `py_compile`.
- Changed supervisor re-tested same function: success 0, nonzero 3, short-timeout TERM, TERM-ignore KILL (`killed=1 exit=-9`), nested `git --version` with `new_session=False`. Raw `/tmp/opencode/pending-v3-supervisor-controls-20261204T022433Z/`, fixtures inspected before launch, no fake PASS.
- DATA-ONLY preflight actual (complete guard + plan/directory admission, no imports/APIs): W34 `data-preflight-2026-W34/summary.json` head `2454e54e…` total 12302 exit0; SP `data-preflight-SP-efficient-llm-2026/summary.json` same. Separate raw, real `raw-pending-*` not consumed (absent). See `preparation-machine.json`.
- Tool: `apply_patch` unavailable, used `edit`/`write`, disclosed. Scratch only `/tmp/opencode`. No subagents. V2 preserved. No source/State/ref/config/commit mutation, no network/reconstruct Git.

Independent review still required before real children.
