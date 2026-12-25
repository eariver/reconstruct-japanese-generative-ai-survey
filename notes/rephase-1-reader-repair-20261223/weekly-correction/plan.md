# weekly-correction plan (W34-only, pending independent confirmation)

- Plan `plan.json`: 14,424 B, SHA256
  `79a355887a342eab8abc84aea50ea242062fbc2bebb9fa7455ef600c0f118d19`.
- Code `code/weekly_correction.py`: 53,018 B, SHA256
  `b62f983d554fccd6efd36e15ed70f6bb4cd3b0e96cdb6cfefa9928824f648fcf`.
- Copy: `.rephase-1-editorial-runtime/reader-corrected-20261225T125512Z/candidate-work`;
  v3 baseline pins `5b1ef7a2…` / `cbeca422…`; exact deltas as in README.
- W34-only command (not run):
  `python3 -m scripts.survey_weekly_semantic_publication_v2 --repo-root <copy> --state <copy>/sources/2026-W34/production-state.json --input <copy>/sources/2026-W34/execution/reader-repair/weekly-input-r3.json --materialize-surface-only`
- Env: isolated HOME/TMPDIR, `PYTHONUSERBASE=/home/eariver/.local`,
  `PYTHONDONTWRITEBYTECODE=1`, Git guards; umask `0o002`; timeout 1200 s,
  TERM/5 s/KILL/reap via pinned v5 `run_supervised` (`d410ad5a…`).
- Expected output: `sources/2026-W34/publication/v2/reader-surface-input-v2.json`,
  **101,135 B `f4f029ee…`**, mode `0o664`; new dirs only
  `sources/2026-W34/publication`, `.../v2` (0o775); exactly two text-changed
  JSON leaves vs run-01 surface; strict `.git` equal v3 baseline (no Git
  commands/index refresh); SP retained surface `a475848b…` unchanged; no SP
  writer.
- Failure evidence names: `refusals/refusal-<stage>-<stamp>.json`,
  `W34-failure.json`, `execute-failure.json`; no retry/cleanup; all evidence
  under fresh run dir; preserve partial outputs.
- Independent confirmation schema `rephase-1-reader-weekly-correction-v1`
  requires PASS, independent flag, plan/script/baseline hashes, approved
  routes `["W34"]`, confirmed UTC; status `PENDING`. No execute performed.
