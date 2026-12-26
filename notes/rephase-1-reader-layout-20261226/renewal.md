# Reader layout renewal test update — 2026-12-26 UTC

**Status: PASS.** Focused isolated run of `tests.test_reader_integration_renewal`:
**9 tests, 9 ok, 0 failures, 0 errors, 0 skipped**, 74.235 s, exit 0.
Raw logs: `renewal-raw/tests-20261226T062800Z.*`; all pins: `renewal-pins.json`.

## Scope

- Author-tree change: **only** `tests/test_reader_integration_renewal.py`
  (`c7151ece9f810cb6a0ae20a85b65ce0a4627edbcb714727f92a831baf3e1cc4a`, 77,716 B
  → `2c09257ab60b9713acbaf35692c0298cdca1240f32bc43e23ce76299dc1fe5eb`, 85,581 B).
- No renderer, style, seed, receipt, State, proof, schema or product-data edit;
  historical checks and negative tests are preserved.
- Fresh isolated fixture snapshot
  `.rephase-1-editorial-runtime/reader-layout-renewal-20261226T062200Z/candidate-work`:
  worktree 12,359 files / 270 dirs / 349,763,755 B, manifest
  `60e65551…`; `.git` 3,897 / 279 / 84,020,076 B, manifest `0dc09b07…`,
  HEAD `0ba0018d…`, shallow `774dd39a…`, index `c2b63385…`; zero inode
  overlap with source, source before/after manifests unchanged, no
  symlinks/nonregular/bytecode. One earlier copy attempt detected a concurrent
  renderer edit during copy and was discarded; final snapshot verified PASS.
- Bootstrap fixtures validated before tests (independent inert DBs; no
  alternates/commondir/worktrees/locks; unchanged after) and R2 inputs pinned
  (`f3fe96fe…`, `0947cf7e…`).
- `env -i`; `/usr/bin/python3` 3.14.4 `-B`, `PYTHONDONTWRITEBYTECODE=1`;
  isolated HOME/TMPDIR/XDG; `PYTHONPATH=/home/eariver/.local/lib/python3.14/site-packages`;
  `JGAS_READER_INTEGRATION_INPUTS=notes/rephase-1-reader-integration-20261222`;
  `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, `GIT_CONFIG_NOSYSTEM=1`,
  `GIT_CONFIG_GLOBAL=/dev/null`; no Git overrides/aliases/fetch. All loaded
  scripts/tests resolved under the snapshot; scratch temp files cleaned after.
  No reconstruct Git command, network, or subagent was used.

## Test behavior

- **Old reuse refusal:** for each route, the old-seed historical trio is
  explicitly verified stale against current style/render output, then a real
  `REUSED_TARGETS` proof raises `REUSE_TARGET_MISMATCH` (“output trio style
  differs from CURRENT style template”).
- **Current NEW_TARGETS positive:** on a separate fixture, a `RENDER_TARGETS`
  basis (fixture manuscript/toolchain spec refs) renders the current surface
  with real route `render_main`/`render_bibliography` and current
  `jgaisurvey.sty` into derived `R/staged-source/{main.tex,references.bib,jgaisurvey.sty}`;
  normal `verify_renewal_source_proof` returns `CURRENT_PROOF_VALID` for both
  Weekly and Longform.
- **Drift refusal and restoration:** the same positive proof still refuses a
  tampered proof closure row (`BASIS_CURRENT_TOOL_DRIFT`, preserved historical
  negative); real on-disk renderer drift with the same proof also raises
  `BASIS_CURRENT_TOOL_DRIFT`, and exact byte restoration makes the same proof
  valid again. Existing malformed-archive, raw-drift, R2 parity and portable
  tests pass unchanged.
- New positive/refusal/restoration paths use real fixture content, loaders,
  renderers and verifier without stubbing or weakening; skip is only for a
  missing PhaseS fixture.

## Raw and pins

- `renewal-raw/tests-20261226T062800Z.exit.txt` — 2 B, `9a271f2a…`
- `renewal-raw/tests-20261226T062800Z.meta.json` — 15,576 B, `ed1ae9ad…`
- `renewal-raw/tests-20261226T062800Z.stderr.log` — 1,735 B, `b3373421…`
- `renewal-raw/tests-20261226T062800Z.stdout.log` — 0 B, `e3b0c442…`
- `renewal-pins.json` — 30,397 B, `655a9298…` (scope, fixture/bootstrap/R2
  pins, scripts, test meta and postflight checks)
