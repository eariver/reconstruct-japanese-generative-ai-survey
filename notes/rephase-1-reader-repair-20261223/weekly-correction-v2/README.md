# weekly-correction-v2 — §15 two-fix plan/supervisor (W34-only)

**Status: `PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION`; W34 `DATA_PREFLIGHT_PASS`; no execute/writer/markers/children; verified corrected copy reused; no setup; all 19 old pins unchanged.**

Only the two `independent-weekly-correction-plan.md` fixes were applied in this new packet:

1. **Persistent refusal evidence:** `write_refusal_persistent` writes
   `weekly-correction-v2/refusals/refusal-<stage>-<stamp>.json` for all
   pre-run plan/confirmation/reused-copy/entrypoint/run-path/v5-load
   refusals; failures after `run_dir.mkdir()` write in-run
   `execute-failure.json`/`run-evidence.json` (no gap before try).
2. **Residual group rejection + supervision record:** W34 child acceptance
   now rejects `residual_members_at_normal_exit` (as v5) and checks the
   returned supervision dict equals `W34-supervision.json` on disk.

## Reused verified copy (no setup)

- `.rephase-1-editorial-runtime/reader-corrected-20261225T125512Z/candidate-work`
  (12,362 files / 350,321,112 B, worktree `f5ee20c2…`; `.git` baseline
  `ace0a846…` / index `afa7d6e6…`), identity reused from pinned
  `weekly-correction/copy-identity.json` (`352cf6f0…`); old evidence pins
  unchanged (copy-evidence `af575c54…`, sp provenance `938ed550…`, expected
  diff `9098deb2…`, legacy plan/data/code, R3 `e4c8d970…`, v5/run-01 pins).
- W34 R3 input and SP retained surface unchanged; no W34 publication dirs;
  expected W34 output still `f4f029ee…` (101,135 B, 0o664), exactly two text
  leaf changes vs run-01 surface.

## New packet files

- Code `code/weekly_correction_v2.py` — 58,555 B,
  SHA256 `1833cb01bddc5962b1b96ec26acc0733971827989a640862c72bca8cc7b67b7c`
- Plan `plan.json` — 14,543 B,
  SHA256 `7ae3cd4a4161eb10d9f925a9402b35eb7638e1c7f29a1d3389b9cc7ff7aa1d7d`;
  `plan.md`
- W34 DATA `data-preflight-W34.json` — 13,963 B,
  SHA256 `61b9f87cca6f3c3572f2d94f711c7cca6bbb68a9f0e132c90f0897c0009357da`;
  `markers_created=[]`, `children_launched=[]`, `real_writer_executed=false`;
  W34-only; pypdf visible; v5 `run_supervised` verified/callable
  (`d410ad5a…`); strict `.git` unchanged; copy unchanged after preflight.

No execute was run. Independent confirmation remains required.
