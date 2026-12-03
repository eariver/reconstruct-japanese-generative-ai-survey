# Independent public-compat resolution — stage-validation scaling

Role: fresh independent reviewer, not author/root/operator. Read-only. No Git/runtime/import/tests/network/source writes/subagents. Stdlib hash/stat only + source reads. Raw transcribed, not re-executed. Preserves `independent-implementation-review.md` CHANGES_REQUIRED and `independent-correction-review.md` CHANGES_REQUIRED (narrow output compat); this file resolves only §8.

## Bound inputs

- Root FULL `astra-repair-resolution.md` §§1–8 (§8 narrow compat dispatch controls).
- Snapshot pre-public-compat `snapshot-pre-public-compat-20261125T110509Z/`: stage 104144 `76e8cf95…`, test 50201 `31fd393d…`, source_head `e59fa9bc5f323a640fd922412de7757e60eb5944`.
- Corrected: `.rephase-1-editorial-runtime/stage-validation-scaling-implementation-20261124T160500Z/candidate-work`
  - `scripts/survey_stage_validation_v2.py` 111759B `c4176599c99eddef980638d9c769dc452cfb42b7a333b855c6c08bab44c1adc8` `0o664` (stdlib verified)
  - `tests/test_stage_validation_scaling_v2.py` 60784B `b3543b7efc3dce1b9788d5608b29751a4f2df9a0f7993561d467f04e82b131fd` `0o664` 25 tests (stdlib verified)
- Raw `raw-public-compat-20261125T111540Z/`: argv targeted 12, exit 0, wall file 128, run `Ran 12 tests in 120.950s OK`, rev-parse `e59…`, source-pins pre/post both new hashes, status inherited real-material deltas only, cwd workspace.

## Verdict: GO_TO_SOURCE_COMMIT_AND_REAL_REHEARSAL

All blocking closed. No new blocking gap. Prior strictness still holds (no regression sampled). Remaining before commit: one full final25 single run (common output path changed, justified once); no performance estimate. Real harness only after reviewed enforced deadline + stop-on-first-failure; CURRENT PACK after code frozen. No real operation yet.

## Public compat verified (actual code, no mock PASS)

- Relative CWD, not repo: `_lexical_absolute:540-550` ignores `base` for relative, CWD-joins; `_normalize_repo_root:562-568` CWD-absolute; factory `repo_abs/state_abs_cwd/output_abs_cwd:855-861` CWD-absolute once, no double repo rebase; `output_lex=output_abs_cwd`. Test `test_cwd_relative_output…:885-920` chdirs to isolated tmp (CWD!=repo), passes `Path("rel-out-test1.json")`, asserts return SAME relative `==rel_out` non-absolute, writes `CWD/rel` not `repo/rel`, checks report `CORE_STAGE_CONTRACT/EVIDENCE_REVIEWED`, State/Profile/matrix SHAs pinned. Genuine public authority, no mock.
- External abs allowed: target helpers `_pin_output_ancestors:1228-1278`, `_lexical_output_precheck:1321-1346`, `_target_safe_read:1349-1397` have NO `relative_to(repo)` containment; docstring states repo arg signature-only. Input reader `_stage_safe_read:588-606` retains repo containment before open — input containment not weakened. Test `test_outside_absolute…:922-1020` writes outside tmp, returns SAME abs, checks planted-symlink-before refusal, leaf-swap-after same-byte refusal (via `_exclusive_write_report` fault wrapper calling orig then swapping, must-fire), dotdot `a/../r` with `a->/tmp` symlink refuses via pre-collapse check and does not write normalized `r-dotdot`. Genuine.
- Normalized repo/state CWD-consistent: factory normalizes once, passes absolute to LOW so LOW repo-join not taken `862`; `_recheck:1026-1032` normalizes caller repo and compares to `phase.repo_root`; `_validate…:1097-…` same; `_report_state_profile_refs` lexical match. Test `test_relative_repo_and_state…:1022-1053` uses `../` rel repo/state from sibling CWD, asserts same `out_abs`, lifecycle unchanged, issue binding. Genuine.
- Original lexical prefix before collapse: `_check_original_target_alias:1153-1226` walks original components (abs + CWD-anchored relative, `..`/`.` preserved) with lstat no-follow, refuses symlink that normpath would erase; `_lexical_output_precheck:1330` calls it before normpath. Dotdot case above proves it.
- Exclusive/no-follow/devino/ancestor valid: `O_EXCL|O_NOFOLLOW:1400-1404`, fstat regular + dev/ino `1417-1423`, `output_abs.parent.mkdir(parents=True):1948` allows missing parents, existing dev/ino pinned `1253-1278`, recheck post-mkdir `1952` + post-write `1967`, lstat still-missing `1954-1961`, leaf dev/ino equality `1976`, target readback via `_target_safe_read` dev/ino equality `1978-1980`, exact bytes `1981-1982`. Missing parents not false-refused; existing target/symlink refused `1336-1344`. Root per-file protection, no global CAS claimed.
- Return ORIGINAL: `validate_stage:1986` returns `output_path` (same lexical), not `output_abs`; non-optimized `2040` same. Tests assert `Path(str(ret))==rel_out/out_abs/out_abs` respectively.

## Previous still correct (sampled, no repeat)

Phase/cfg/supplied pins, HEAD early/late + active/effective cross-bind, shared-core semantics, expected-bytes-from-pins, `_valid` finally invalidate, READY entry + ONE prepublish only (recheck guard+slots), LOW conditional coverage, no family expansion, diagnostic defaults. 9 existing in 12-run reuse same orig callbacks: weekly full, legacy, 3× outer-return, missing/extra/symlink, 2× seam, matrix drift. 25-test file = old22 + 3 parity; 12-run is targeted subset, not full25 claim. Source parent actual `e59fa9bc5f323a640fd922412de7757e60eb5944` full (no prefix), no f591. SP old report + 14 outputs untouched per status (only inherited `M/?? sources/*` worktree deltas, no new real reports; fixtures under /tmp).

## Remaining before commit

One full final25 single run on frozen code (common target path changed, justified once). Do not decorate counts; report exact names/raw. Then source commit + CURRENT PACK, then reviewed launcher with enforced child deadline + stop-on-first-failure before any real W34/SP.
