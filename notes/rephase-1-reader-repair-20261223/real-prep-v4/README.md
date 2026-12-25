# real-prep-v4 — F1–F4 supervisor corrections (W34 DATA only)

**Status: `PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION`; W34 `DATA_PREFLIGHT_PASS`; SP DATA `DEFERRED_PENDING_W34_POST`. No writer, marker, child or project import was run.**

Reuses the verified v3 operational copy
`.rephase-1-editorial-runtime/reader-real-20261224T153250Z/candidate-work` and
its reviewed baseline inventories; no new setup and no prior file edits.

## Paths for independent recheck

- Supervisor/plan code: `code/real_supervisor_v4.py` (81,748 B,
  SHA256 `e389982a69167788ccd4eb3161f8250ac3ac00686f8f83f16aec1eefadf17277`)
- Plan: `plan.json` (35,815 B, SHA256
  `58ecb5bbc6455112c92a3f8ff92bf7a8858c076281cead239c6ddde9aa2ae809`)
  and [plan.md](plan.md)
- W34 DATA evidence: `data-preflight-W34.json` (33,325 B, SHA256
  `865b91bba2dfe3e32439ccb119b398244626dd87c0e138ce685a6bdf9cf7bc9f`)
  plus `raw-git-data-preflight/` inside this packet.
- Reviewed v3 baseline/evidence hashes were rechecked unchanged:
  worktree inventory 3,850,183 B `5b1ef7a2…`, git inventory 826,214 B
  `cbeca422…`, and v3 setup/plan/preflight/copy-identity/script pins.

## F1–F4 addressed

- **F1:** both reviewed baseline inventory files are size/SHA256-verified
  before parsing, internal `inventory_sha256 == jdigest(files)`, count/bytes/
  dirs consistency checked, and plan pins compared before use; failure is
  fail-closed before marker/child and recorded in plan/data/execute evidence.
- **F2:** fresh entrypoint inspection (AST flags, source markers, stdout,
  dirs, post-modes) is compared to `plan.entrypoints_verified_from_source`
  at plan, W34 DATA, execute W34 preflight, SP DATA and SP preflight;
  mismatch refuses before child.
- **F3:** supervisor uses `os.waitid(..., WEXITED|WNOHANG|WNOWAIT)` on the
  unreaped leader, keeps ownership through the monotonic TERM grace, then
  sends group SIGKILL even if the leader already exited; handles
  ProcessLookupError disappearance, reaps leader only after group cleanup,
  checks group gone after reap, records full event/exit/partial supervision
  JSON, and performs exception-safe owned-group TERM/KILL/reap cleanup.
- **F4:** run_dir must be a fresh direct `run-*` child of `real-prep-v4`
  outside operational/source copy and `.git`; scratch must be fresh under
  `/tmp/opencode` outside those paths; all run evidence stays in one fresh
  run packet dir; refusals recorded outside the copy.
- **SP DATA:** future execute runs separate SP DATA against the checked W34
  post (exact inventory/nodes plus W34 output SHA, SP absence, state/input/
  source/`.git` preservation, fresh entrypoint/plan match, pypdf), writes
  `SP-DATA.json` or independent `SP-DATA-failure.json`, and only then creates
  the SP marker/preflight. `plan.json` records this order.

## Actual W34 DATA result (only)

- `DATA_PREFLIGHT_PASS`; F1 true, F2 true, baseline copy unchanged exactly;
  pypdf 6.16.2 visible under isolated HOME with
  `PYTHONUSERBASE=/home/eariver/.local`; W34 command flags/dirs/stdout/modes
  verified from source (`0o664` file / `0o775` dirs).
- `markers_created: []`, `children_launched: []`, `real_writer_executed:
  false`, `project_imports: []`; SP full DATA deferred pending W34 post.
- Scratch (non-evidence) under `/tmp/opencode`; all packet evidence under
  this fresh `real-prep-v4/` directory.
