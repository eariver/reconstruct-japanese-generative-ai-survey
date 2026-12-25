# Longform correction evidence — 2026-12-24

Controlling: `notes/rephase-1-reader-repair-20261223/astra-resolution.md` §3 and
`notes/rephase-1-reader-repair-20261223/independent-route-review.md` F1/F4/F5/F7.
Only isolated Longform derivation/generated/schema/test files were edited;
`survey_longform_semantic_publication_v2.py` stayed unchanged.

## Optional actual-R2 environment

`JGAS_READER_INTEGRATION_INPUTS` must be the absolute packet directory containing
`longform-input-r2.json`, for example:

```sh
JGAS_READER_INTEGRATION_INPUTS=/home/eariver/git/reconstruct-japanese-generative-ai-survey/notes/rephase-1-reader-integration-20261222
```

Unset or missing working fixtures in a normal source clone produce clean skips
(no errors). Portable inert-fixture tests execute without this variable.

## Results

- Portable `tests.test_reader_integration_longform` (env unset): 14 tests,
  10 OK, 4 optional real-R2 clean skips. Log:
  `longform-portable-final-20261224T004000Z.log`.
- Actual R2 opt-in with `JGAS_READER_INTEGRATION_INPUTS` above: 14/14 OK.
  Log: `longform-actual-r2-final-20261224T004000Z.log`.
- Clean source-clone copy without ignored working data:
  - env unset: 10 OK, 4 clean skips. Log:
    `longform-clean-clone-portable-final-20261224T004500Z.log`.
  - env set but `sources/` absent: 10 OK, 4 clean missing-fixture skips. Log:
    `longform-clean-clone-missing-fixtures-final-20261224T004500Z.log`.
- Existing `tests.test_survey_longform_derivation_v2` (in `/tmp/opencode` copy):
  31/31 OK. Log: `existing-longform-derivation-final-20261224T004500Z.log`.
- Existing `tests.test_survey_reader_surface_gate_v2` + new
  `tests.test_reader_integration_scanner` (in `/tmp/opencode` copy): 38/38 OK.
  Log: `existing-reader-surface-gate-final-20261224T005500Z.log`.
- Existing `tests.test_survey_longform_publication_integration_v2` (in
  `/tmp/opencode` copy): 3 OK, 10 errors, all from the pre-existing fixture
  setup omitting `.latexmkrc` before `current_closure` (error preserved; no
  Longform source/test file was modified for it). Log:
  `existing-longform-publication-integration-final-20261224T005500Z.log`.

## Notes

- All Python runs used `PYTHONDONTWRITEBYTECODE=1`,
  `GIT_NO_LAZY_FETCH=1`, `TMPDIR=/tmp/opencode`, and scratch under
  `/tmp/opencode`; no reconstruct-root Git, network, production, or canonical
  State/source writes.
- Existing regression copy `/tmp/opencode/longform-regression-copy-20261224T001500Z`
  and clean clone `/tmp/opencode/longform-clean-clone-20261224T001500Z` are
  disposable scratch copies.
- Earlier development/failure logs in `notes/rephase-1-reader-repair-20261223/longform/`
  and failed correction logs are preserved. One accidental empty
  `candidate-work/notes/...` directory created by a wrong workdir was removed;
  no files were written there.
