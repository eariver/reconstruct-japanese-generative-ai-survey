# real-prep-v5 — §11 observer/supervision corrections

**Status: `PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION`; supervisor smoke PASS; W34 `DATA_PREFLIGHT_PASS`; SP DATA `DEFERRED_PENDING_W34_POST`. No writer, marker, child writer or project import; no Git outside isolated copy.**

Same verified v3 operational copy/baseline; no setup; v3/v4 evidence unchanged.

## Paths

- Code: `code/real_supervisor_v5.py` (92,819 B, SHA256
  `d410ad5a7230ac743b3af52dde8bc74e87edd8ffff30f5abb0f717e66d8f3115`)
- Plan: `plan.json` (36,777 B, SHA256
  `0fd587da8f88fc5802c38b71f166f9f334e8167b55d2a55ffb43e2b70464fba2`)
  and [plan.md](plan.md)
- W34 DATA: `data-preflight-W34.json` (33,325 B, SHA256
  `7fadc2f28a87e08a045277155ca6f0bee8567a99efda2600590fa3826de15424`)
  + `raw-git-data-preflight/`
- Supervisor smoke: `smoke/smoke-evidence.json` (`df980ad6…`) with
  `success-*` and `timeout-*` logs/supervision records; actual harmless
  stdlib child `python3 -B -c` in `/tmp/opencode/reader-real-v5-smoke-*`
  scratch, no project imports/Git/writer/markers.

## §11 / recheck corrections

- **Return:** `run_supervised` now returns its full `rec`; exceptions still
  propagate after partial record write. Actual smoke verified return is a
  dict, matches the written supervision JSON, success rc0 and timeout
  TERM-grace-KILL rc -9 with `group_gone_after_reap=true`.
- **Refusal persistence:** pre-run/F1/F2/F4 execute refusals write
  `real-prep-v5/refusals/refusal-<stage>-<stamp>.json` before raising
  (outside copy); no refusal occurred in this successful unit.
- **Filenames:** aligned across plan/code/docs: `W34-failure.json`,
  `SP-failure.json`, `SP-DATA-failure.json`, `execute-failure.json`;
  route post/SP-preflight exceptions now map to W34/SP failure files instead
  of `execute-failure.json`; `SP-DATA` failure writes `SP-DATA-failure.json`
  with no SP marker.
- **Post-reap signals removed:** `signal_group` refuses if leader already
  reaped; all TERM/KILL calls occur while leader is unreaped; post-reap group
  state is `/proc` observation only (`group_observed_gone_after_reap`), no
  `post_reap_kill_sent`; smoke confirms no signal events after `leader_reaped`.
- **Success-path shapes:** explicit `assert_inventory_shape` (including pre
  nodes), `assert_stdout_shape` (exact keys/status/64-hex SHA),
  `assert_post_shape` (count/bytes/output/post_obj) and SP equality checks
  (`files/dirs/nodes/inventory_sha256/count/total_bytes` equal checked W34
  post) are enforced; smoke checks shape helpers (`inventory_pre_nodes`,
  `stdout`, `post` all true).
- **W34 DATA result:** F1 true (reviewed inventory hashes bound before
  parse), F2 true (fresh entrypoints match plan), pypdf 6.16.2 visible under
  isolated HOME with `PYTHONUSERBASE=/home/eariver/.local`;
  `markers_created=[]`, `children_launched=[]`, `real_writer_executed=false`;
  copy/git unchanged after preflight. SP DATA remains deferred until exact
  checked W34 post and still precedes SP marker/preflight.
