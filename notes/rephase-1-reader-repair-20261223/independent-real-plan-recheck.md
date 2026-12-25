# Independent recheck — real-prep-v4 corrections (NOT CLEAN)

**Verdict: `NOT_CLEAN`. No `real-prep-v4/independent-confirmation.json` written.**

Read-only stdlib review (no execution, no Git commands, no network, no project imports, no subagents).
Verified unchanged v3 evidence/baseline/copy and W34 DATA:
- v3 baseline inventories `5b1ef7a2…` (3,850,183 B) / `cbeca422…` (826,214 B), copy identity,
  setup/inspection/plan/data-preflight, and v3 supervisor are unchanged; current copy still
  equals baseline exactly: 12,361 worktree files / 350,064,800 B, 3,897 `.git` files /
  84,020,076 B, no outputs/markers/pycache/nlink>1.
- v4 file hashes match `plan.md`/README: plan `58ecb5bb…`, supervisor `e389982a…`,
  data-preflight `865b91bb…`; plan/data entrypoint inspection matches actual frozen scripts
  (flags/markers/modes/stdout/argv), W34 DATA preflight is PASS with no markers/children/writer,
  and `SP DATA` is deferred as intended. F1/F2/F3/F4 structural corrections are present and
  the reviewed inventory files are SHA-verified before JSON parsing in plan/data/execute.

## Actionable findings

1. **Fatal: `run_supervised` never returns its supervision record.**
   `notes/rephase-1-reader-repair-20261223/real-prep-v4/code/real_supervisor_v4.py:1074-1102`
   ends after the `finally` block with no `return rec`. `cmd_execute`
   (`real_supervisor_v4.py:1173-1180`, and SP similarly `1210-1217`) assigns the result to
   `child34`/`childsp` and immediately calls `.get(...)`, so every actual W34 (or SP) child
   completion produces `AttributeError: 'NoneType' object has no attribute 'get'`; the outer
   `except` turns it into `execute-failure.json` and SP can never run. Add `return rec` after
   the `finally` block (exceptions must still propagate) and exercise the execute path.

2. **SP-DATA failure filename contract mismatch.**
   `real_supervisor_v4.py:1141-1147` builds `rd / f"{stage}-failure.json"`, and line 1193 calls
   `failure("SP-DATA", ...)`, producing `SP-DATA-failure.json`. `plan.json`
   (`sp_data_rule` and `failure_evidence.per_route_files_in_run_dir`) declares
   `SP-DATA-FAILURE.json` (uppercase), while `plan.md:41` and `README.md:46` say lowercase.
   Align the plan/code contract and test the failure path; likewise route post/SP-preflight
   exceptions outside the inner child try blocks fall through to `execute-failure.json` rather
   than the declared `W34-failure.json`/`SP-failure.json` names.

3. **F1/F2 execute failures are fail-closed but not recorded in persistent run evidence.**
   `real_supervisor_v4.py:1105-1137` verifies plan/confirmation, reviewed pins, baseline
   hashes and fresh entrypoints before creating the run directory or any failure record; a
   refusal at those steps only raises to `main()` (`STOP` stderr), with no packet/run evidence
   file, despite the README F1 claim that failure is recorded in plan/data/execute evidence.
   Either record these refusals in a new fresh evidence location outside the copy (or an
   explicit `refusal-*.json` as already done for F4) or narrow the evidence claim.

The F1/F2/F3/F4 implementation otherwise matches the stated corrections, but finding 1 blocks
actual execution and must be fixed and rechecked before any independent confirmation.
