# Reader layout final regression tests — 2026-12-26 UTC

**Result: PASS (exit 0).** One independent run executed **59 tests: 59 ok, 0 failures, 0 errors, 0 skipped** in 300.172 s (wall 301.302 s). No retry, test/source edit, or prior-evidence change.

## Six actual author pins

| Path | Bytes | SHA256 |
|---|---:|---|
| `templates/survey/jgaisurvey.sty` | 6,620 | `b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11` |
| `scripts/survey_weekly_derivation_v2.py` | 146,364 | `6cd9736c2ef1de0b483f86d767bd3416e786ac536be2b2ad5166ff897751b884` |
| `scripts/survey_longform_generated_v2.py` | 53,778 | `e4e41418bba8beedf3a3909a049a8194edbd2bd076ba5528834e85b2b379cfc9` |
| `tests/test_reader_integration_weekly.py` | 87,191 | `67064416800c10fbad8e74c31e80214f8aabb8bf3ce34b29b9692d2252ee8e79` |
| `tests/test_reader_integration_longform.py` | 84,385 | `bc247524ea16767e3e647ffac44ace666e2f0acaf4be930bb114f4bf6897d881` |
| `tests/test_reader_integration_renewal.py` | 85,581 | `2c09257ab60b9713acbaf35692c0298cdca1240f32bc43e23ce76299dc1fe5eb` |

All six pins were actual source-tree observations and remained unchanged after the run (`tests-final/pins.json`).

## Fixture and isolation

- Fresh physically copied, unlinked fixture + `.git`: `.rephase-1-editorial-runtime/reader-layout-regression-20261226T073448Z/candidate-work` (source: `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/candidate-work`).
- Copy verified PASS: worktree **12,359 files / 270 dirs / 349,766,863 B**, manifest `55b50f06c1b0c67a97d1874497037206139238a3761d5c617e58c38240e27f5f`; `.git` **3,897 / 279 / 84,020,076 B**, manifest `0dc09b073ce787e18e06112cc3f2cc9e1a186e4cddd291a340cef08c3f665cbe`; combined 16,256 files; zero inode overlap, all new files `nlink=1`, no symlinks/nonregular/bytecode.
- `.git` copied intact: HEAD `0ba0018d250c464823e4b35280742c005d290dfb`, shallow `774dd39a951c9ac3818e83dfffd4c7666efb0a20`, index `c2b63385b4c13ead045a8c39839266c5b99cc7ff0ad5af29f6bbd47641eaa580`, no alternates/commondir/worktrees/packed-refs/locks.
- Same copy-time exclusions (4 roots / 6 files): both `sources/.../publication/v2` subtrees and both `sources/.../execution/reader-repair` trees; excluded paths absent in fixture; source/fixture/bootstrap unchanged after run.
- Real R2 opt-in active: `JGAS_READER_INTEGRATION_INPUTS=notes/rephase-1-reader-integration-20261222`; `weekly-input-r2.json` `f3fe96fe…` (103,295 B), `longform-input-r2.json` `0947cf7e…` (223,592 B).
- Clean `env -i`: Python `3.14.4` `-B`, `PYTHONDONTWRITEBYTECODE=1`; scratch `HOME`/`TMPDIR`/`PYTHONUSERBASE`/XDG under base `scratch/`; `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`; no Git/PhaseS overrides; `PYTHONPATH` read-only dependencies only; all 50 loaded modules under fixture; scratch `tmp`/aux empty after tests. No reconstruct Git command (not even status) was run by prep/driver/postflight; legitimate test Git fixtures were isolated under scratch `TMPDIR`.

## Result by module

| Module | Methods | Result |
|---|---:|---|
| `tests.test_reader_integration_weekly` | 14 | all ok |
| `tests.test_reader_integration_longform` | 15 | all ok |
| `tests.test_reader_integration_scanner` | 10 | all ok |
| `tests.test_reader_integration_renewal` | 9 | all ok (includes `NEW_TARGETS` seed proofs and stale-triple refusal) |
| `tests.test_reader_integration_live` | 11 | all ok |

## Preserved prior evidence

- All 27 existing packet files (including prior `tests/` and `renewal-*` evidence) matched pre-run pins byte-for-byte after the run.
- Prior regression base `.rephase-1-editorial-runtime/reader-layout-regression-20261226T054048Z` was not modified.

## Raw files and machine pins

Under `notes/rephase-1-reader-layout-20261226/tests-final/`:

- `tests-20261226T073448Z.exit.txt` (2 B) `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa`
- `tests-20261226T073448Z.meta.json` (41,692 B) `3f2ce9120cb813c71b045bd8a7929aac299aba54662dfba9d6c7883bc936e1ba`
- `tests-20261226T073448Z.stderr.log` (10,990 B) `86be6e1530602826d95366b7b6ca18d39f92935b33356c48a47b6e2175d836bc`
- `tests-20261226T073448Z.stdout.log` (2,845 B) `b86a0bc3ff9d9b19e477b88dda6c9fb5368c472d581d42fba34cae14c0b059ff`
- `pins.json` (17,986 B) `d118a545231f3519d7425a23183d1b8d40049d1be2befcc1e643ed3426d3333e`

Fresh baseline/prep/runner/postflight artifacts are preserved under `.rephase-1-editorial-runtime/reader-layout-regression-20261226T073448Z/code/` and `scratch/logs/`; `pins.json` records postflight PASS across 21 checks.
