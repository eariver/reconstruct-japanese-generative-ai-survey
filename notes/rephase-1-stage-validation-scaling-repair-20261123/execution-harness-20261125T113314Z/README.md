# Execution harness v3 (packet-local; COMPLETE READONLY-preflight GO, no execute yet)

Harness dir: `execution-harness-20261125T113314Z/` (this dir). Harness v3:
`operation-harness.py` 1790/88665 /
`a29ba856906bc91152c48cb3574904472e54a316b3f67510f0c4c6272fa4a891`
(v1 1229/55106/d8f417 preserved in `snapshot-v1-.../`; v2 1698-1703/a397.../0c72... preserved in `raw-selftests/` + old plans as history).

Mandatory roots: `../astra-repair-resolution.md` §§9–12 FULL (esp §12 FULL776 + full material + sequential + exact argv, B1/B2 CLOSED, Q1 honest). Independent harness re-review pending BEFORE any §12 execute. No Human Commit readback.

> Old v2 preflight GO 121223Z (preserved as history) checked ONLY 2 source pins (stage/test) + prefix14 (sizes+prefix), NOT FULL776 + full 31 — annotated partial, NOT full entry PASS (root §12 NOT ACCEPTED, no lucky preserved). v3 123110Z is COMPLETE authority (FULL776 776 + full 31 + exact argv + sequential).

## What is here (and what is NOT)

- `operation-harness.py` — stdlib-only one-shot harness v2 (external operation
  evidence only, NOT a public shipping module/schema/framework). No project
  imports, no `scripts.*`, no Git in selftests, no `shell=True`. Implements:
  - plan file SHA/syntax check, allowed-ops, unique ID/issue, exact
    HEAD/tree/file-pin gate (`==`, never prefix, never “bytes match so head
    okay”), authorized flag, plan_kind (EXECUTE vs READONLY-preflight), TBD
    fail-closed;
  - explicit `argv/cwd/env` (direct `sys.executable -m
    scripts.survey_stage_validation_v2`, `cwd=ABS real repo`,
    `PYTHONPATH=same`; existing CLI unmodified, no monkeypatch);
  - env scrub (`GIT_DIR/WORK_TREE/INDEX/COMMON/OBJECT/ALTERNATES` etc. removed;
    `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`,
    `PYTHONDONTWRITEBYTECODE=1`; preserve `HOME`, never write config) plus
    read-only Git env (`GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`,
    explicit `--git-dir/--work-tree`, allowlisted `rev-parse/log/ls-files/
    diff/status`, 30s timeout);
  - mandatory source/material gate ALWAYS (no skip flag): explicit toplevel,
    full HEAD/parent/tree, diff name-only, stage/test pins, approved
    State/Profile/CP/completion/old-SP-report (exact) + 14 outputs
    (sizes+prefix, full recorded) + guard/forward/new-target absence; missing/
    fallback/prefix/rehash-into-baseline refused;
  - preflight-only mode (`--preflight-only`, SAME gate, separate
    `preflight-markers/preflight-raw`, NEVER consumes execution `markers/`;
    execute repeats gate AFTER O_EXCL marker, prior GO never reusable);
  - exclusive `O_EXCL` markers (`markers/<op_id>.marker.json` execute,
    `preflight-markers/<op_id>.preflight.json` preflight); no retry/overwrite;
  - actual monotonic child deadline `Popen(start_new_session=True, cwd, env)`,
    `wait(timeout=remaining)`; owned-PGID-only TERM grace (default 5s) then
    KILL, wait/reap, `-15/-9`, `timed_out/wrapper` distinct (never `124`);
    T6 proves KILL fallback (TERM-ignoring owned child, deadline 2s grace 5s
    → `timeout-kill/-9`, wall ~7s);
  - raw `argv/cwd/env/PID/UTC/wall/exit/stdout/stderr` exclusive, report
    exists/hash/absence, JSON parse failures preserve raw; error STOP;
  - grace + postchecks below outer buffer; no auto advance (returns report12).
  - Interruption bound (Q1, honest): parent SIGINT/tool-timeout may prevent
    RESULT/post-inventory completion; raw stdout/stderr/marker + already-written
    files best-effort preserved; no global crash-safe promise.
  - direct CLI preferred; no runpy shim; `/proc` best-effort optional.
- `operation-plan-TEMPLATE.json` — NON-EXECUTABLE until full pins.
  `authorized_for_real_execution=false` + `FUTURE_PIN_TBD` placeholders MUST
  fail closed (harness `validate_real_plan` refuses). Future final `c417`
  stage (`c41765…/111759B`) / `b354` test (`b3543b…/60784B`) file SHAs noted;
  commit HEAD/tree NOT yet committed → TBD, never invented. Future plan filled
  only after root actual source epoch bind (meaningful isolated 776 commit,
  exact HEAD/parent/tree, 14 outputs + old SP report preserved, fresh
  `stage-validation-scaling-selection-r1.json` per edition, sequential SP then
  W34 each 1200s, advance-phase only by separate root dispatch with report +
  genuine R2 indep review inputs then normal agent CLI, no approve cmd / State
  write outside API).
- `operation-harness-machine.json` — machine summary for independent review.
- `raw-selftests/` — preserved selftest logs (NEW unique per run). Harmless
  stdlib-only children only; child cwd/trial raw/markers in owned
  `/tmp/opencode` or ignored runtime scratch; preserved logs are parent writes
  here (allowed NEW packet files).
- `markers/` — execution markers, EMPTY (0) after preflight-only (no execute
  consumed; future §12 EXECUTE will create `<op_id>.marker.json` O_EXCL here).
- `preflight-markers/` + `preflight-raw/` — READONLY-preflight evidence (2 GO:
  SP + W34, 20261125T121223Z; separate markers/raw, never execution markers).
- `preflight-plans/` — immutable SP/W34 READONLY-preflight plans
  (machine-generated, harness SHA-bound, exact source/material pins, fresh
  per-edition reports absent-verified; `plan_kind=READONLY-preflight`,
  `authorized=false`; EXECUTE requires separate §12 artifact, never preclaimed).
- `preflight-setup/` — `build-preflight-plans.py` (stdlib-only generator) +
  `setup-identity-*.json` (machine-generated actuals vs approved, no manual
  copy; SP-Profile uses entry-binding correct 64-char, NOT malformed 67-char
  prose in independent-review machine/md).
- `snapshot-v1-20261125T113314Z/` — v1 harness 55106/d8f417 + TEMPLATE preserved
  before v2 edits (selftest history preserved in `raw-selftests/`).

## Allowed now vs forbidden now (root §11: preflight ONLY, no execute)

Allowed: NEW packet files here; harmless stdlib-only selftests in owned
`/tmp/opencode` scratch (T1–T6, no project/files outside scratch); Git readonly
ONLY on explicit NEW real copy
(`.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work`,
HEAD deaa/parent e59/tree 7aa, 776); root data files setup (machine-generated
plans/setup, no manual hash copy); READONLY-preflight (`--preflight-only`,
no project commands, no marker consumption).

Forbidden now: project imports/`--help`/runtime validator/tests/source edits/
commits, network, Production, subagents, reconstruct Git, Human Commit readback,
actual SP/W34 `python -m` execute/advance (future §12 only), State/guard/report
writes, old real/source/proof writes, config/HOME writes. Saved e59 parent +
frozen author preserved read-only except NEW real copy (independent rsync -a,
no -H, no hardlinks/alternates/commondir, inert origin, cache exclusion).
Do NOT execute project commands now.

## Allowed now vs forbidden now

Allowed: NEW files in this dir; harmless stdlib-only child selftests in owned
`/tmp/opencode` or ignored runtime scratch (`python -c "print…"`,
`sys.exit`, short sleep + owned grandchild; no project imports/files outside
owned scratch); `apply_patch`/specialized write (no `cat/sed` shell edits).

Forbidden now: project imports/runtime/validators/tests/source edits, Git
(including read-only precheck), copy/real-instance mutation, network,
Production, commit/config/HOME writes, subagents, Human Commit readback,
actual SP/W34 `python -m` execution. Saved parent
`.rephase-1-editorial-runtime/prior-artifact-reader-real-20261122T065145Z/candidate-work`
(e59) protected read-only — no actual data action. Do NOT execute project
commands now.

## Selftests (v2: T1–T6, prior runs preserved, no fake CORE PASS)

Selftests do NOT authorize real execution (not real-exec STOP rule). They prove:

- T1 success stdout (`exit 0`, `wrapper=ok`, owned, reaped);
- T2 nonzero exit (`exit 3`, `wrapper=child-nonzero`);
- T3 TERM timeout (sleep+grandchild, same PGID, `timed_out`, `timeout-term/-15`,
  wall ~2s, reaped, no unrelated kill);
- T4 exclusive refusal (same `op_id` refuses despite fresh logdir);
- T5 TEMPLATE fail-closed (`FAIL-CLOSED`);
- T6 KILL fallback (SIGTERM-ignoring owned child, deadline 2s grace 5s →
  `timeout-kill/-9`, wall ~7s, `kill_sent_utc` set, reaped, no unrelated kill;
  single child, no grandchild zombie ambiguity — T3 already proves group TERM).

Preserved runs: `selftest-20261125T113556Z` (v1 buggy summary, T2 files present),
`selftest-20261125T113643Z` (v1 fixed 5/5), `selftest-20261125T120716Z` (v2 6/6,
pre-lsfix), `selftest-20261125T120838Z` (v2 6/6, post-lsfix), `selftest-20261125T121207Z`
(v2 6/6, post-preflight-validation fix, current authority).

Plus: enforced deadlines via harness monotonic clock (not external tool),
ownership (`pgid==pid`) / reaping (`/proc/<pid>` absent) verification,
exact script SHA+metadata capture, no parent real mutation.

Run (allowed now):

```
python3 operation-harness.py --selftest \
  --selftest-log-dir <ABS>/notes/.../execution-harness-20261125T113314Z/raw-selftests \
  --scratch-parent /tmp/opencode/stage-val-harness-selftest-20261125T113314Z \
  [--grace-s 1.0]
```

NEVER prints dummy CORE PASS. Prints `SELFTEST … (no auth, no real project
attempt)`. Failures preserved as NEW unique logs; fix harness bugs with new
logs (never overwrite).

## Future real dispatch (NOT now — for root only)

1. Root binds actual source epoch: meaningful isolated source commit (exactly
   2 paths: stage `c417…` + test `b354…`), verifies full e59 parent/tree,
   all 776 intended blobs/modes vs working bytes, saves actual HEAD/parent/
   tree + raw commit-body SHA recompute. Fills TEMPLATE copy (new unique
   `plan_id/op_id/issue`, `authorized=true`, exact HEAD/tree/pins, ABS
   `raw_parent/markers_dir/cwd`, exact `argv` from isolated `--help`, fresh
   per-edition reports, preserved 14 + old SP report).
2. Root issues precise real-copy/report-only dispatch (sequential SP then W34,
   1200s child deadlines, outer buffer >1300s). Harness runs ONE step per
   invocation (`--plan <filled> --step-id <SP|W34>`), O_EXCL marker + unique
   raw dir, pre/post inventory, report capture, RESULT.json for root.
3. Advance-phase ONLY by separate root dispatch after report + genuine R2
   indep review inputs, then normal agent CLI (no approve cmd / State write
   outside API). This harness never auto-advances.

Return for independent review BEFORE any real attempt: actual selftest
counts/issues + harness source counts (see machine JSON + raw-selftests/).
No real attempt, no Human readback.

Whole NOT_READY/DM021+022OPEN/audit unstarted/quality-adoption-savings OPEN.
