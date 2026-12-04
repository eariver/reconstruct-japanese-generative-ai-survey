# Independent pending-verifier review — v3 FROZEN (READONLY, no project execution)

UTC: `20261204T022757Z`

Role: fresh independent reviewer, not code author/operator. No project import/validator/runtime/tests/network/subagents/source/State/Git writes/reconstruct Git. Read-only AST/text + isolated Git `show-ref/config/rev-parse` only; state/source full content already proved by prior snapshot resolution and v3 DATA preflights, not repeated here except branch/origin reuse qualification.

Authority: `astra-operation-resolution.md` §§11–14. V3 packet `pending-verification-v3-20261204T022300Z/` (FROZEN, DO NOT EXECUTE PROJECT CHILD per plan). V2 `pending-verification-v2-20261204T021600Z/` and retention draft `retention-20261204T020448Z/pending-verifier.py` preserved as failed/non-executed per §13–14, not reauthorized.

Counts/pins mechanical in `independent-pending-verifier-review-machine.json` + `raw/`; prose cites structure only, no hand hash inventories.

## Source safety — normal existing calls, no stub/fake/writer

- All four v3 files parse via `ast.parse` + memory `compile` shape (reviewer read-only, no `py_compile`, no execution). Imports stdlib only plus packet-local `content_guard`; `data_preflight_v3.py` has zero project imports. See `raw/00-*`, supervisor raw reuse.
- `pending_verifier_v3.py` calls real existing APIs only:
  - `_state_context(repo_root,cfg,state_path)`, `_dm022_require_ready(repo_root,state_path)`, `_validate_gate_pending(state,"ARCHITECTURE_REVIEW")` (active gating).
  - Supplemental ` _validate_pending_gate_surface(repo_root,cfg,state,profile,gate)` labelled operator read-only surface check, returns 3-row artifacts, NOT direct approval/invalidation, no algorithm duplication.
  - Actual direct ` _authority(repo_root,state_path)`, ` _review_commit(repo_root,override,work_branch,reviewed_state,artifacts)` for State+configured bytes/reachability, labelled ` _require_expected_branch_head(repo_root,work_branch,head)` stale-surface observation (NOT rewritten requirement).
  - Exact signatures verified via regex on source; all present with correct arity. See `raw/01-required-apis.json`, `raw/01-api-shapes.json`.
- Zero code calls to `record_architecture_approval`, `validate_architecture_approval`, `validate_stage`, `request_changes` in any v3 file (docstring prohibitions only). No fake decision payload, invalidation, writer, or `validate_stage` at Human Gate. See `raw/01-forbidden-*.json`.
- No `stub`/`fake`/`mock` logic; all mismatches `die` with nonzero, never return failed test PASS. `die` used for every guard/project/postcheck failure; `SystemExit` preserved, generic exceptions become exit 1 with `exception.txt`.

## Guard — full 12347/12302/45/source776, strict, before+after

Shared `content_guard.py` single `observe_full` (no duplicated logic):
- Independent HEAD/tree/parent, candidate/bare `ls-tree -r -z` equality, exact total/distinct, inclusion length vs counts, gitonly length/count vs remaining, new4 in tree, `12298+45+4` equals tree total.
- Source manifest shape `776` files, each with bytes/sha/gitmode/physical; tree mode equals frozen gitmode; working bytes vs tree OID via `git_blob_oid(read_bytes)` (SHA1 blob header, no 12302 Git processes); source bytes/sha/physical vs frozen; nonsource exec-bit semantics (`100755` ⇔ exec bits) plus pre/post preservation (not uniform 664).
- Physical set = inclusion + new4 (`tree-45` = `12302`); full worktree walk with `lexists` alias/dir/file detection (catches broken symlinks), extra/missing, non-regular, mode/OID mismatch all fail.
- Gitonly paths must be `lexists`-absent; batch `cat-file --batch-check` unique OIDs strict rows (`blob`, known OID, counts, no missing) in both DBs, `new_session=False` (stay in project group, bounded reap).
- Both States `ARCHITECTURE_ESTABLISHED`, gates pending, provenance null, terminal `HUMAN_GATE_REACHED`, profile `source_root`, approval `lexists`-absent. See `raw/02-guard-features.json`.
- Run before + after project calls in child; parent re-runs after child failure/timeout via same guard (reusable after timeout). Postcheck failure after child `0` makes wrapper nonzero (fail-closed, exit 8); child fail never promoted regardless of post. Parent failure post also preserved as failure. See `parent_launcher_v3.py`, `pending_verifier_v3.py` post sections.

## Loaded module identity + environment

- Child scrubs `GIT_*`/`PYTHONPATH` etc, sets `GIT_NO_LAZY_FETCH`, `OPTIONAL_LOCKS`, `NOSYSTEM`, `GLOBAL=/dev/null`, `LC_ALL=C`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=candidate`, `cwd=candidate`. Verifier enforces `PYTHONPATH==candidate`, `cwd==candidate`, `BYTECODE==1`, no inherited `GIT_*`, then `sys.path.insert(0,candidate)`.
- `hg.__file__`/`core.__file__` resolved paths + SHA asserted vs pinned frozen source manifest entries (not just logged). See verifier `hg-file/core-file/hg-sha/core-sha` raw (to be produced at execution).

## Parent supervision — owned group, no collision, strict

- Parent raw root exclusively created (`exist_ok=False`), `child/` subdir exclusively created; plan must target `child/`; verifier refuses preexisting raw. Numeric `000-top-child`, `pre-001-…`, `post-…` raw names (no truncated basenames). Real `raw-pending-*` absent now (checked), DATA preflights use separate `data-preflight-*`.
- `run_supervised(...,new_session=True)` only for top child/harmless controls; nested Git `new_session=False` with bounded `terminate/KILL` reap (no detached escape). `1200`s monotonic deadline, owned PG `TERM5/KILL/wait/reap`, saved argv/cwd/env/PID/PGID/UTC/wall/exit/timeout/killed. Success/nonzero/short-timeout/KILL controls re-tested same function.
- Parent binds code/plan/source hashes + bytes before child (verifier/guard/parent SHA, indep SHA+bytes, source manifest SHA+bytes, plan SHA), enforces `timeout==1200`, `cwd==candidate`, `argv` shape (`python3 …verifier …issue … --raw-dir …/child`), env equals scrubbed. Any mismatch STOP 2 before child.

## DATA-only preflights — both 0, no real markers

- `data_preflight_v3.py` checks plan hashes/bytes, `raw_root` not preexisting, real `raw_root` must NOT exist (preflight never consumes it), `.git` ordinary, then full `observe_full` + `summary.json` (`issue/head/total`). No project imports/APIs.
- Actual W34 + SP preflights exit `0`, `total 12302`, `head` equals snapshot, `173` files each, real `raw-pending-*` still absent. Separate `data-preflight-*` IDs, never real execution markers. See `raw/05-data-preflight-*.json`.
- Supervisor stdlib controls genuine via read-only raw reuse (no rerun needed): success `0`, nonzero `3`, short-timeout `TERM`, ignore-TERM `KILL killed=1 exit=-9`, nested `git --version` `new_session=False` `0`. See `raw/07-supervisor-readonly.json`.

## Origin / branches — normal push source retained

- Read-only `show-ref`: candidate + bare both hold both Profile branches at snapshot; candidate tracking `refs/remotes/origin/*` at snapshot; bare `retained-source/deaa` at starting source; origin absolute sibling bare. See `raw/06-*`.
- Known `12347` scope inherited ancestor partial (remaining unavailable ancestors declared in snapshot resolution); snapshot completeness is not whole-history hydration. State `20`/source `776` already full-guard tested in snapshot resolution + v3 DATA preflights; no independent full repeat here beyond branch/origin reuse qualification.

## Release boundary

- After two read-only children exit `0` with postchecks, surface can be thought ready for Human review presentation (binding snapshot + pending bytes), NOT approval. No `Draft`/PDF/R4/Production, no auto Gate PASS. Human Decision remains separate.

## Preservation

- V2 + retention draft preserved untouched, project child `NOT_EXECUTED`; failed `020237Z` wrapper expectation bug (peeled `^{commit}` 128 vs expected 1) corrected in `020541Z` atomic push, not recast as clean. Prior STOP deviations (renormalize, wrapper retry, mistyped hash, rename-status continuation, commit display 128) remain failures.
- No project execution by reviewer; exact pinned final plans are the two frozen `launch-*.json` in v3 packet (see machine `scope`, `launch_w34/launch_sp`). Independent review required before root authorizes real children.

## Verdict

**GO_FOR_EXACT_PENDING_VERIFICATION.**

V3 corrects all §14 gaps with strict fail-closed supervision; DATA preflights + controls + branch retention verify. Execute exactly the two frozen launch plans via parent launcher (one owned `1200`s child each), no code/plan edits, no additional harness.

Tool: read-only inspection + mechanical pins, scratch `/tmp/opencode` only, no subagents; no source/State/Git mutation.

(End — pins in `independent-pending-verifier-review-machine.json` + `raw/`.)
