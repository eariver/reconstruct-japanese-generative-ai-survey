# Independent final plan check — real-prep-v5 (CLEAN)

**Verdict: `CLEAN` / `PASS` for plan/execution-supervision review only.**
Independent confirmation written to `real-prep-v5/independent-confirmation.json` (schema
`rephase-1-reader-real-prep-v5-independent-confirmation-v1`). No writer, project import,
network, subagent, or Git command was executed by this review.

## Verified

- Recheck findings resolved in v5: `run_supervised` returns `rec`
  (`real_supervisor_v5.py:1160`); pre-run F1/F2/F4 execute refusals persist under
  `real-prep-v5/refusals/refusal-<stage>-<stamp>.json`; per-route failure names align
  (`W34-failure.json`, `SP-failure.json`, `SP-DATA-failure.json`, `execute-failure.json`) and
  W34/SP post/preflight errors map to route failure files; post-reap group observation is
  `/proc`-only and `signal_group` refuses after leader reap (`real_supervisor_v5.py:948-958`).
- v5 hashes/sizes match docs: plan `0fd587da…` (36,777 B), supervisor `d410ad5a…` (92,819 B),
  data-preflight `7fadc2f2…` (33,325 B), smoke evidence `df980ad6…` (7,237 B). v3/v4 prior
  evidence and the operational copy/baseline remain unchanged: copy matches baseline exactly
  (12,361 files / 350,064,800 B; 3,897 `.git` files / 84,020,076 B; no outputs/pycache/nlink>1).
- Smoke evidence matches actual supervision files/logs and shows real returned records: success
  rc 0, no residual/cleanup failure, group gone after reap; TERM-ignoring timeout rc -9,
  TERM→grace→KILL→reap, group gone, and no signal events after `leader_reaped`. Shape helpers
  (`inventory_pre_nodes`, `stdout`, `post`) passed.
- W34 DATA is `DATA_PREFLIGHT_PASS` with F1 (baseline inventory file hashes verified before
  JSON parsing and internal consistency/plan equality) and F2 (fresh entrypoint inspection
  equals plan) true; pypdf 6.16.2 visible under isolated HOME/`PYTHONUSERBASE`; no markers,
  children, writer, or copy/git mutation; SP DATA correctly deferred.
- Final executable path for both routes was inspected against the frozen source and v5 plan:
  W34 argv/flags, exact stdout dict keys (`issue_id`, `structured_surface`, `surface_sha256`,
  `status`), relative canonical `structured_surface` paths, raw-file SHA-256 domain, output
  paths `sources/2026-W34/publication/v2/reader-surface-input-v2.json` (file `0o664`, dirs
  `0o775`) and `sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json`
  (file `0o644`, dirs `0o775`), and baseline comparisons (worktree/git inventory, derived
  totals, F1/F2, W34→SP exact post handoff, states/inputs/782 source/`.git` preservation) are
  all consistent with the frozen `0ba0018d…` scripts and preceding reviewed evidence.

No actionable findings. This is a plan/evidence review only; actual dispatch/execution remains
separately dispatched by root.
