# Independent combined test run — 2026-12-23 UTC

**Result: 55/55 tests ran together once on current candidate-work source; exit 0; 0 failures, 0 errors, 0 skipped. No test-only or product edits, no retry, no real workflow writes.**

## Execution identity

- Working copy cwd: `/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work`
- Driver PID/PPID: `1424821` / `1424820`
- UTC start/end: `2026-12-23T17:26:32Z` → `2026-12-23T17:30:52Z`
- Wall: `259.2955447830027s` (Python monotonic around loading+run); unittest reported `Ran 55 tests in 258.529s`
- Python: `3.14.4`; bytecode disabled (`-B`, `PYTHONDONTWRITEBYTECODE=1`, `sys.dont_write_bytecode=True`)
- `JGAS_READER_INTEGRATION_INPUTS`: absolute `notes/rephase-1-reader-integration-20261222`
- Clean env (`env -i`): `TMPDIR/TMP/TEMP=.rephase-1-editorial-runtime/reader-repair-tests-20261223T172507Z/tmp`, isolated `HOME=.../home`, `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`, no inherited `GIT_DIR`/`GIT_WORK_TREE`/`GIT_INDEX_FILE`/`GIT_OBJECT_DIRECTORY`/`GIT_ALTERNATE_OBJECT_DIRECTORIES`/`GIT_COMMON_DIR`
- Loaded paths: all 5 test modules and all 34 loaded `scripts.*` modules resolved under candidate-work; `scripts_loaded_outside_candidate={}`, `test_modules_loaded_outside_candidate={}`

## Actual methods executed

- `tests.test_reader_integration_live`: 11 (`ReaderLivePrearchFixtureTests` 10, `ReaderLiveSupplementFixtureTests` 1)
- `tests.test_reader_integration_longform`: 14 (`LongformActualR2Tests` 4, `LongformInertFixtureTests` 10)
- `tests.test_reader_integration_renewal`: 9 (`RenewalActualR2ParityTests` 3, `RenewalPortableSyntheticTests` 2, `RenewalSeedFixtureTests` 4)
- `tests.test_reader_integration_scanner`: 10 (`ReaderIntegrationScannerTests` 10)
- `tests.test_reader_integration_weekly`: 11 (`ReaderIntegrationWeeklyFixtureTests` 6, `ReaderIntegrationWeeklyR2Tests` 2, `ReaderIntegrationWeeklyWriterTests` 3)
- Full actual method list: ordered `methods` array in `combined-tests-meta-20261223T172507Z.json` and verbose method lines in `combined-tests-stderr-20261223T172507Z.log`. `combined-tests-stdout-20261223T172507Z.log` has only fixture-writer JSON for temp fixture issues `2026-W33`/`SP001`/`2026-W37` (not live W34/SP data writes).

## Fixture safety audit (pre-run, read-only)

Inspected the 5 modules and executed imported fixture helpers (`test_dm022_full_lifecycle_v2.py`, `test_dm022_supplement_carry_v2.py`, `test_survey_evidence_v2.py`, `test_survey_increment_b_weekly_derivation_v2.py`, `test_versioned_renewal_source_phase_s.py`, `dm022_lifecycle_fixture_v2.py`, `dm022_prearchitecture_fixtures_v2.py`):

- No fixture `git push`/`fetch`/`clone`/network path; origins are inert `example.invalid`. Weekly/Longform/Evidence/live helpers create fresh `git init` DBs in their temp fixture roots; renewal seeds copy the existing bootstrap fixture DB bytes into new scratch under `TMPDIR`, remove/re-add an inert origin, and commit there. Bootstrap `.git` has no alternates and is not symlinked.
- No `.git` sharing/alternates/hardlinks; candidate-work `.git` is not used as fixture DB. The weekly isolated fixture overrides the original `git ls-files` setup and reads source files read-only into temp. Actual-R2 tests are read-only helper/validation/rendering checks with no writes.
- All writes observed are under fixture roots in the new workspace `TMPDIR` (writer surface/materialization, drift mutations, renewal scratch). No unsafe fixture found; no safety-driven skip. All 55 methods ran.

## Initial/final state verification

- Snapshot files: `initial-source-782-and-live-verify.json`, `final-source-782-and-live-verify.json` (include full current SHA256/bytes/physical-mode map for all 782 source paths and non-source verification digests).
- Source set: **782 = 777 expected777 paths + 5 new tests**; all present. Source records and modes identical initial/final; digest `ee87425614c0f6355303526b3d14c3523f985f72c22229def2eb08404b2cbc80` both. Modes: 781×`0o664`, 1×`0o775` (`scripts/survey_core_execution_bridge_v2.py`).
- 11 author-edited source paths differ from the parent 777 manifest; the other 766 match. Edited: `schemas/longform-reader-input-v2.schema.json`, `schemas/reader-surface-input-v2.schema.json`, `scripts/survey_agent_control_v2.py`, `scripts/survey_evidence_v2.py`, `scripts/survey_longform_derivation_v2.py`, `scripts/survey_longform_generated_v2.py`, `scripts/survey_longform_semantic_publication_v2.py`, `scripts/survey_reader_surface_gate_v2.py`, `scripts/survey_versioned_renewal_source_v2.py`, `scripts/survey_weekly_derivation_v2.py`, `scripts/survey_weekly_semantic_publication_v2.py`. New 5: `tests/test_reader_integration_{live,longform,renewal,scanner,weekly}.py`.
- Non-source live files: **11,577** expected from saved SP post-Draft post-inventory; all SHA256/physical modes match both before and after; missing 0, mismatch 0, extra 0, missing expected 0. Initial and final actual digest both equal expected `41bc60d3afea92452b7c34eb483f1cff70d99a6439ceae5859d23b0271fa46d4`.
- Worktree nongit regular files: 12,359 initial and final; 0 symlinks, 0 nonregular, 0 unexpected/missing paths, 0 `__pycache__`, 0 `.pyc`. All paths stayed within candidate-work; no historical files checked out/reset/cleaned.

## Tested vs unexecuted

- Tested: the 5 new modules together in one environment/cwd, including optional actual-R2 helper parity/negatives and synthetic live PREARCH/supplement/writer fixtures, scanner, portable fixtures, and renewal seed/positive CURRENT proof tests.
- Not tested here: the broader/existing test suites and CI, actual live workflow writes on W34/SP working data, real PREARCH surface-only runs on working States, TeX/PDF build or visual/semantic review, and genuine Human approval/publication. This is final-execution evidence only, not a freeze/approval decision.

## Raw files

All paths under `notes/rephase-1-reader-repair-20261223/combined-tests/`:

- `combined-tests-exit-20261223T172507Z.txt` SHA256 `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa`
- `combined-tests-meta-20261223T172507Z.json` SHA256 `c5d9a157ea7292aaa1e2f8870f14e341e31d3050ef7e7be124fa077c4e8ef7cc`
- `combined-tests-stderr-20261223T172507Z.log` SHA256 `5cc93ad7022239325812e4491bd29858131cc7020c035a96066e1e1361c688de`
- `combined-tests-stdout-20261223T172507Z.log` SHA256 `d9116ac74279765268f2f35d33025844bb5665bf94a557ed0d3873c18363c716`
- `initial-source-782-and-live-verify.json` SHA256 `98465b978b5cd1613e49c673a2dbe90bd722199e339b0b5d6b1e4b7fe6980f8d`
- `final-source-782-and-live-verify.json` SHA256 `042681c6e26b1443848a451554a8d89861a0d19a9951c3825e2bd4b57226ce7c`
- `verification.md` (this file)

Tooling note: `apply_patch` is unavailable in this environment; the specialized `write` tool created the two scratch scripts in designated workspace `.rephase-1-editorial-runtime/reader-repair-tests-20261223T172507Z/` and the new raw/document files here. No existing packet/notes/product files were edited.
