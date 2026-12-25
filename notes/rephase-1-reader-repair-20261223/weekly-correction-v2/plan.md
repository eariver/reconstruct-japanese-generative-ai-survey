# weekly-correction-v2 plan (W34-only)

- Plan `plan.json`: 14,543 B, SHA256
  `7ae3cd4a4161eb10d9f925a9402b35eb7638e1c7f29a1d3389b9cc7ff7aa1d7d`;
  code `code/weekly_correction_v2.py`: 58,555 B, SHA256
  `1833cb01bddc5962b1b96ec26acc0733971827989a640862c72bca8cc7b67b7c`.
- Reuses `.rephase-1-editorial-runtime/reader-corrected-20261225T125512Z/candidate-work`
  and pinned old copy identity/evidence (`352cf6f0…`, `af575c54…`, `938ed550…`,
  `9098deb2…`); no setup/new copy; no old file edits.
- W34-only command (not run) uses R3 input, isolated env with
  `PYTHONUSERBASE=/home/eariver/.local`, child umask 0002, pinned v5
  `run_supervised` by verified bytes `d410ad5a…`, timeout 1200s / TERM 5s /
  KILL/reap; strict `.git` equals v3 baseline; expected output
  `f4f029ee…` (101,135 B, 0o664) with exactly two text-leaf changes vs run-01;
  new dirs only W34 publication/v2 (0o775); SP retained surface unchanged.
- Fixes vs v1: persistent refusal files under
  `weekly-correction-v2/refusals/refusal-<stage>-<stamp>.json` and
  in-run failure evidence after `run_dir.mkdir()` for pre-try errors;
  W34 child rejects `residual_members_at_normal_exit` and verifies returned
  record matches `W34-supervision.json`.
- DATA preflight PASS (W34 only); no markers/children/writer; execute awaits
  independent confirmation (`rephase-1-reader-weekly-correction-v1`, approved
  routes `["W34"]`).
