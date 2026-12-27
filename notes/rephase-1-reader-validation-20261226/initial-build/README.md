# Reader-validation initial-build plan (2026-12-26)

**Status: `PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH`; DATA preflight `DATA_PREFLIGHT_PASS`.** No real builder execution: no adapter action, project import, marker, child, network, Git command, subagent, runtime edit or cleanup.

## Plan and DATA

- `plan.json` 73,551 B `e80943180c4df6a20542e20e1e3fe04a44b911da4dc8eddb1bd8970e63c35c65`, operation `run-initial-build-01`, scope `SP_THEN_W34_MANUSCRIPT_RESULTS_BUNDLE`.
- `data-preflight-initial-build.json` 29,551 B `54ce4d56792242288865671e6910f9568b38e1df94a1be83a27149bc62efbd5b`: transfer-post baseline confirmed, 29 preserved pins, 7 quality JSON files (`status PASS`, input refs verified 317), coverage maps exact (SP 15 / W34 10), actual API signatures + strict loader + schemas/roles/config verified, supervisor self-check passed, no markers/children/project imports/real builder; copy/Git unchanged.
- `code/build_adapter.py` `68890175de91941303139a3de9d57f580e5582aaa4d31be15a0e4da209acdb29`; `code/build_supervisor.py` `1b6e371f023dd19855f96fb183748dbab712d4f2de746464b8ca2e32231dc62d`; `code/build_planner.py` `17606869ad59f967fd7374e934742ba68ba1dde40b00f6fb50001ecf53e6083c`. Supervisor uses only the confirmed weekly-02 pinned pure helpers; old runner is not loaded/called.

## Current §3 steps only

1. `SP_RESULTS_INSTALL`: four exclusive measured-result copies into new `sources/SP-efficient-llm-2026/publication/v2/quality/` (dir `0o775`, files `0o664`).
2. `SP_MANUSCRIPT`: `build_manuscript_manifest` + `validate_manuscript_manifest` readback → `sources/SP-efficient-llm-2026/publication/v2/reader-manuscript-v2.json`.
3. `SP_QUALITY_BUNDLE`: `build_bundle` + `validate_bundle` readback → `sources/SP-efficient-llm-2026/publication/v2/quality-regression-bundle-v2.json` (4 deterministic refs, including new SP results).
4. `W34_RESULTS_INSTALL`: two exclusive copies into existing quality dir; existing `subject-entity-property-binding.json` kept untouched and used as the bundle's third deterministic result alongside two new copies.
5. `W34_MANUSCRIPT`: canonical manuscript.
6. `W34_QUALITY_BUNDLE`: canonical bundle (3 deterministic refs incl existing W34 subject).

Total exact delta: 10 new files, 1 new dir; no overwrite/other effects. `recorded_at=2026-12-26T12:49:00Z`; coverage inputs `coverage-v3/SP.json` and `coverage-v2/W34.json`; actual transfer post baseline `6983b887…` worktree / `1ee96884…` Git / index `7ecf6296…`.

## Pending / failure note

Pending independent review, `initial-build/independent-confirmation.json`, and root dispatch. `attempt-01/plan.json` preserves the first preflight-failed plan; see `preparation-failures.md`. No execution occurred.
