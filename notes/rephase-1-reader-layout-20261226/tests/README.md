# Reader layout regression tests — 2026-12-26 UTC

**Verdict: FAIL (exit 1).** One independent run executed **58 tests: 56 ok, 2 errors, 0 failures, 0 skipped** in 273.438 s. No retry, no test/source edit.

## Fixture and baseline

- Source: `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/candidate-work`.
- New physically copied, unlinked fixture + `.git`: `.rephase-1-editorial-runtime/reader-layout-regression-20261226T054048Z/candidate-work` (code/scripts/scratch under sibling `code/`, `scratch/`).
- Copy verified PASS: worktree **12,359 files / 270 dirs / 349,753,254 B**; `.git` **3,897 / 279 / 84,020,076 B**; combined 16,256 files. Zero inode overlap with source, all new files `nlink=1`, no symlinks/nonregular, no `__pycache__`/`.pyc`.
- Fixture `.git` pins match source: HEAD `0ba0018d250c464823e4b35280742c005d290dfb`, shallow `774dd39a951c9ac3818e83dfffd4c7666efb0a20`, index `c2b63385b4c13ead045a8c39839266c5b99cc7ff0ad5af29f6bbd47641eaa580`; no alternates/commondir/worktrees/packed-refs/locks.
- Copy-time exclusions (4 roots / 6 files): `sources/2026-W34/publication`, `sources/SP-efficient-llm-2026/publication`, `sources/2026-W34/execution/reader-repair`, `sources/SP-efficient-llm-2026/execution/reader-repair`; both `publication` parents and excluded subtrees absent in fixture.
- Baseline pins PASS: source worktree 12,365/276/350,483,906 B and `.git` 3,897/279/84,020,076 B; layout key pins matched `weekly.md`/`special.md` (weekly renderer `e3ba287b…`, longform renderer `7ac6d7d25…`, style `b1f92004…`, weekly test `733d8100…`, longform test `a733b03b…`). Source, fixture, bootstrap fixtures and `.rephase-1-editorial-runtime/versioned-renewal-test-scratch` top count were unchanged after the run.
- Actual R2 inputs: `JGAS_READER_INTEGRATION_INPUTS=notes/rephase-1-reader-integration-20261222`; `weekly-input-r2.json` `f3fe96fea26d0786c7dd262654674dcb4a601db9d7cdc25167e39880c4e735fb` (103,295 B), `longform-input-r2.json` `0947cf7ede5b067d9e74e1ad54e3e6b819564ed26b1041862451f48b54f95af8` (223,592 B).

## Execution

- `env -i` clean env; cwd = fixture `candidate-work`; Python `3.14.4` `/usr/bin/python3`; `-B`, `PYTHONDONTWRITEBYTECODE=1`, `sys.dont_write_bytecode=True`; scratch `HOME`/`TMPDIR`/`PYTHONUSERBASE`/XDG under base `scratch/`.
- Git disabling env: `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`; no `GIT_DIR`/worktree/index/object/alternates/common-dir/config-parameter overrides, no `PHASE_S_*` override. `PYTHONPATH` is the read-only dependency directory `/home/eariver/.local/lib/python3.14/site-packages` only; fixture inserted first on `sys.path`.
- All 50 loaded modules resolved under the fixture (`scripts` 36, `tests` 14; outside sets empty). `PHASE_S` bootstrap fixtures were read-only default inputs; test scratch under `TMPDIR` was empty after test cleanup.
- No reconstruct Git command (not even status) was run. Baseline tool inventory queried `/usr/bin/git --version` once (binary version only, no repository operation); legitimate test Git repositories were isolated under scratch `TMPDIR`.

## Result by module

| Module | Methods |
|---|---:|
| `tests.test_reader_integration_weekly` | 13 |
| `tests.test_reader_integration_longform` | 15 |
| `tests.test_reader_integration_scanner` | 10 |
| `tests.test_reader_integration_renewal` | 9 |
| `tests.test_reader_integration_live` | 11 |

## Exact errors (2)

Both `tests.test_reader_integration_renewal.RenewalSeedFixtureTests` methods ended with the same `RenewalSourceError`:

- `test_seed_longform_session_and_current_proof` — `tests/test_reader_integration_renewal.py:1437` → `work/scripts/survey_versioned_renewal_source_v2.py:2120`: `scripts.survey_versioned_renewal_source_v2.RenewalSourceError: REUSE_TARGET_MISMATCH: output trio style differs from CURRENT style template`
- `test_seed_weekly_session_and_current_proof` — `tests/test_reader_integration_renewal.py:1437` → `work/scripts/survey_versioned_renewal_source_v2.py:2083`: `scripts.survey_versioned_renewal_source_v2.RenewalSourceError: REUSE_TARGET_MISMATCH: output trio style differs from CURRENT style template`

Full raw traceback: `raw/tests-20261226T054048Z.stderr.log` and `raw/tests-20261226T054048Z.meta.json`. Not retried or edited.

## Raw files and pins

Under `notes/rephase-1-reader-layout-20261226/tests/`:

- `raw/tests-20261226T054048Z.exit.txt` (2 B) `4355a46b19d348dc2f57c046f8ef63d4538ebb936000f3c9ee954a27460dd865`
- `raw/tests-20261226T054048Z.meta.json` (44,984 B) `3a9c7ed95a4bcbf71e0f35a3fd02f01f18156df01a62833eb0e3186b5ddbd20e`
- `raw/tests-20261226T054048Z.stdout.log` (2,845 B) `b86a0bc3ff9d9b19e477b88dda6c9fb5368c472d581d42fba34cae14c0b059ff`
- `raw/tests-20261226T054048Z.stderr.log` (14,498 B) `d31377c227af6360c821efa7ff194d590f0ddf9e3c2fd90fc62567cbef31cae0`
- `pins.json` (16,791 B) `c30b3a4a199349419f241be3f40213bc5993571b12d0231122c2e6d6a006da2c`

Fresh baseline/prep/runner/postflight scripts and JSONs are preserved under `.rephase-1-editorial-runtime/reader-layout-regression-20261226T054048Z/code/` and `scratch/logs/`; script hashes are in `pins.json`.
