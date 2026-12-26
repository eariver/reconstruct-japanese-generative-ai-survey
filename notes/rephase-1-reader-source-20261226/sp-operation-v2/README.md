# SP R3 operational preparation v2 — sp-operation-v2

**Status: `REVISED_SP_OPERATION_V2_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH`.** Prepared only against the unchanged warmed copy `.rephase-1-editorial-runtime/reader-source-r3-20261225T182841Z/candidate-work`; no confirmation file, marker, child, run dir, refusal, or real writer execution. All old `sp-operation/` evidence is preserved byte-exact.

## Minimal revision from sp-operation

- **Supervisor fix** (`code/sp_supervisor.py`, 47,574 B, `a7f35c647d815ff363ebcf3b3d4056883d19b994c2e5e27df0207975f553a81c`): only path root moved to `sp-operation-v2` and the forbidden old-v5-runner tuple corrected from own `execute_plan` to actual old v5 runner name `cmd_execute` (`cmd_plan`, `cmd_data_preflight`, `cmd_smoke`, `cmd_execute`, `verify_route_post`, `verify_sp_data`). Own entry point `execute_plan` is no longer forbidden. All 10 pinned v5 blocks remain byte-identical to `real-prep-v5/code/real_supervisor_v5.py` (92,819 B `d410ad5a…`), including `run_supervised` `d016c4bf…`; no old v5 runner functions present/imported.
- **Planner/preflight v2** (`code/sp_planner.py`, 47,729 B, `711ae7b2e56330d6f5a61c6853209cce7839bb029117d8c3a86a8371b060635c`): path root moved to `sp-operation-v2`; removed no baseline/output checks (same one SP output 256,796 B `28b3b802…` `0o644`, same 12,362-file/276-dir baseline, same warmed Git DB and 782/key pins); added **executed executor self-check** inside `data-preflight`.
- **Executed self-check result** (in `data-preflight-SP.json`): isolated `python3 -B` importlib load of `code/sp_supervisor.py` and call `verify_own_v5_blocks()` (no `execute_plan`/marker/child; `PYTHONDONTWRITEBYTECODE=1`); rc 0, stderr 0, stdout 264 B `313b27a0…`, result `{"v5_blocks_verified": true, "old_runner_functions_absent": true, "v5_source": {…}}`; passed true. Scratch `reader-source-r3-sp-preflight-20261225T185045Z` isolated dirs empty, no bytecode written.
- **Plan v2** (`plan.json`, 25,157 B, `2afe96aad574d737ce0820d4ad0764ccd77b94d9b761e5e696686f818457d32a`): `PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH`; same single SP surface-only command, output expected 256,796 B `28b3b802…` `0o644`, no new dirs, only new file, no changed/removed files, warmed DB exact, no Weekly/other changes; records `executor_self_check_executed_in_data_preflight: true`; controller/supervisor pins above.
- **DATA preflight v2** (`data-preflight-SP.json`, 13,326 B, `f968b2dffb0e86027e7979a07d73169945716ccaa978215177c81a504b85baf7`): `DATA_PREFLIGHT_PASS`; pypdf 6.16.2 visible under isolated `/home/eariver/.local`; copy/worktree `7051f93d…`/`0a8a70cd…`, Git `9cc84856…`/`94353275…`, index `c2b63385…` unchanged pre/post; `markers_created: []`, `children_launched: []`, `real_writer_executed: false`; executor self-check passed as above.
- **Baseline-warm copy** (`baseline-warm.json`, 27,991 B, `0a07fe54…`) is byte-identical to the old `sp-operation/baseline-warm.json`; `r3-delta-binding.json` (new) re-binds `sp-revision-recheck.md` 11,220 B `020c58a4…` (`RECHECK_PASS_MATERIALIZATION_PENDING`) to plan v2.

## Preserved old evidence (not modified)

Old `sp-operation/` remains: README 6,860 B `d0a6970e…`; baseline-warm 27,991 B `0a07fe54…`; planner 45,483 B `5dd3fba6…`; supervisor 47,572 B `e963c452…`; plan 25,082 B `ad56f5dd…`; data-preflight 11,571 B `bfb64846…`; r3-delta-binding 1,892 B `e7163d5c…`. The old supervisor/plan remain undispatched and unexecuted.

## Boundaries / next

No execute, confirmation, marker, child, run dir, refusal, real writer, cleanup, rebuild, reconstruct Git, network, or subagents in this revision. The warmed R3 copy and its Git DB were read-only verified (pre/post unchanged); no Git commands were run. Next: independent review/confirmation of exact v2 plan/supervisor bytes and root dispatch before any execute; only then may one `run-sp-r3-01` be run under the verified plan/supervisor.
