# Reader repair regression control — 2026-12-23/24

Test-only verification. Read-only inputs:

- Parent: `.rephase-1-editorial-runtime/draft-basis-scaling-real-20261213T172251Z/candidate-work`
- Repaired: `.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work`

No source originals were edited. No product change, no real reader/State run,
no reconstruct Git/status/log/readback, no network or subagents. Scratch clones
are new byte copies under:
`/tmp/opencode/reader-regression-control-20261223T160751Z/`

## Clones and adaptation

- `parent-original/`, `repaired-original/`: unchanged original test copies.
- `parent-corrected/`, `repaired-corrected/`: fixture-only test edits only.
- Only the two test files below differ between original and corrected clones;
  corrected `.git` indexes and all other bytes are identical to the originals.
- All four clones have independent inodes: 0 overlap with either source for
  worktree or `.git` objects, 0 `nlink>1`, no alternates. Bytecode disabled
  (`PYTHONDONTWRITEBYTECODE=1`, `python3 -B`); 0 `__pycache__`/`.pyc` in cloned
  or source paths after runs.
- No commits were made in source clones or workspace; no amend/empty/reset/hook
  bypass. Fixture repositories were created by the unchanged test code in
  temp dirs (Longform uses process-scoped `git -c`; IncrementB unchanged code
  uses temp-dir local config).

Adaptation diffs:

- `adaptation/increment-b-parent-corrected.diff`
- `adaptation/increment-b-repaired-corrected.diff`
- `adaptation/longform-parent-corrected.diff`
- `adaptation/longform-repaired-corrected.diff`

Precise fixture-only changes:

1. `tests/test_survey_increment_b_weekly_derivation_v2.py`
   - Add tracked root `.latexmkrc` to the fixture's `git ls-files` copy list
     (the test omitted it while `CURRENT_CLOSURE` includes it).
   - `test_historical_visible_omission_projection_matrix`: replace the
     synthetic result-only `result-only-claim-boundary` (`INFERENCE`, empty
     refs) with the authentic automatic Draft boundary shape
     `f"{package_id}-boundaries"`, `attribution_mode="NONE"`, empty refs, last;
     update the baseline block-id assertion accordingly.
   - `test_weekly_closing_source_must_be_exact_accepted_profile_value`:
     replace the empty-`ordered` shortcut `[]` with the actual accepted
     Architecture/archive/package/result package row, retaining the same
     synthesis error assertions.
2. `tests/test_survey_longform_publication_integration_v2.py`
   - Add tracked root `.latexmkrc` to the fixture's `git ls-files` copy list.

Pins and log hashes: `pins.json`.

## Raw outcomes (all exact unittest logs in `logs/`)

| Run | Command target | Raw result | Log |
|---|---|---|---|
| parent original claim | `tests...test_historical_visible_omission_projection_matrix` | exit 0; `Ran 1 test in 11.788s; OK` | `orig-parent-claim.log` |
| repaired original claim | same | exit 1; `ERROR` -> `ValueError: Draft Result has non-authentic result-only CLAIM_BOUNDARY block for pkg-001: result-only-claim-boundary` | `orig-repaired-claim.log` |
| parent original IncrementB | `tests.test_survey_increment_b_weekly_derivation_v2` | exit 1; `Ran 8 tests in 44.021s; FAILED (errors=2)`; both `.latexmkrc missing or unsafe` (`two_pass_publication`, `receipt_basis_controls`); claim test ok | `orig-parent-increment-b.log` |
| repaired original IncrementB | same | exit 1; `Ran 8 tests in 48.878s; FAILED (failures=1, errors=3)`; same 2 `.latexmkrc` errors, same claim error, plus closing-source `FAIL`: `Draft ordered package projection must be non-empty` vs expected `lacks current_interpretation` | `orig-repaired-increment-b.log` |
| parent corrected IncrementB | same | exit 0; `Ran 8 tests in 103.362s; OK` | `corrected-parent-increment-b.log` |
| repaired corrected IncrementB | same | exit 0; `Ran 8 tests in 109.218s; OK` | `corrected-repaired-increment-b.log` |
| parent original Longform | `tests.test_survey_longform_publication_integration_v2` | exit 1; `Ran 13 tests in 158.794s; FAILED (errors=10)`; all 10 `.latexmkrc missing or unsafe` before `current_closure` | `orig-parent-longform-integration.log` |
| repaired original Longform | same | exit 1; `Ran 13 tests in 159.171s; FAILED (errors=10)`; same 10 `.latexmkrc` errors | `orig-repaired-longform-integration.log` |
| parent corrected Longform | same | exit 0; `Ran 13 tests in 288.247s; OK` | `corrected-parent-longform-integration.log` |
| repaired corrected Longform | same | exit 0; `Ran 13 tests in 291.388s; OK` | `corrected-repaired-longform-integration.log` |

Environment: `env -i PATH=/usr/bin:/bin`, isolated per-run `HOME`/`TMPDIR`,
`PYTHONPATH=/home/eariver/.local/lib/python3.14/site-packages`,
`PYTHONDONTWRITEBYTECODE=1`, `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`,
`GIT_CONFIG_NOSYSTEM=1`. Python 3.14.4, pypdf 6.16.2.
The first dry attempt without `PYTHONPATH` failed `ModuleNotFoundError: pypdf`;
its logs are preserved as `setup-missing-pypdf-*.log` (setup only, not source
test results).

## Cause analysis and regression verdict

### `.latexmkrc` errors: pre-existing fixture omission, not regression

Unchanged `test_survey_increment_b_weekly_derivation_v2.py` and
`test_survey_longform_publication_integration_v2.py` copy only paths selected by
`git ls-files -- config schemas scripts templates prompts docs data` plus their
explicit overlay lists. Root `.latexmkrc` is tracked but excluded, whereas
both parent and repaired `CURRENT_CLOSURE` include `.latexmkrc`. Consequently
parent and repaired fail identically on the unchanged tests (IncrementB: same
2 errors; Longform: same 10 errors). After the fixture-only one-line copy fix,
both parent and repaired pass every test (8/8 and 13/13). No source behavior
difference.

### Synthetic `CLAIM_BOUNDARY`: invalid synthetic mutation, not legitimate evidence

The legacy test appends an in-memory result-only block
`{"block_id": "result-only-claim-boundary", "block_type": "CLAIM_BOUNDARY",
"attribution_mode": "INFERENCE", "evidence_refs": []}` after a valid chain.
It is absent from the archive, has a non-authentic boundary ID, and is not a
Draft Result producer output (and would not pass Draft Result attribution/ref
rules). Parent's old projection ignored `CLAIM_BOUNDARY` archive/ref checks and
therefore accepted it. Repaired `validate_weekly_archive_authorization`
deliberately permits only the authentic automatic `<package_id>-boundaries`
block (last, valid refs/attribution) and rejects the fake block.

Read-only static audit (`static-saved-draft-audit.json`): all 14 saved W34/SP
Draft results conform to the authentic automatic-boundary shape (boundary last,
`<package_id>-boundaries`, regular block set matches archive; boundary refs
present), and all 28 JSON `CLAIM_BOUNDARY` occurrences in saved sources use
`-boundaries` IDs; 0 non-authentic saved source IDs. The authentic-boundary
fixture passes on both parent and repaired. Verdict: the test fixture is
invalid against the Draft producer contract; no legitimate previously valid
saved evidence was rejected in checked scope.

### Additional discovered failure: empty-`ordered` shortcut in closing-source test

Unchanged `test_weekly_closing_source_must_be_exact_accepted_profile_value`
calls `weekly.build_reader_input(..., [], {})` with a valid Architecture package
but an empty `ordered` list, expecting the synthesis error first. Parent does
not inspect `ordered` until after synthesis validation; repaired validates the
non-empty ordered package projection first, raising
`Draft ordered package projection must be non-empty`. A valid Weekly
Architecture is non-empty (`_ordered_architecture_packages` requires packages),
so empty `ordered` is not legitimate ready evidence; this is an error-order
change on an invalid unit-test shortcut. With the actual accepted package row,
both parent and repaired raise the original synthesis errors and both pass.
No legitimate evidence regression found here either.

## Conclusion

- No changed real behavior was found rejecting legitimate previously valid
  evidence in the checked Weekly/Longform scope.
- Original failures are preserved in `logs/orig-*`.
- Corrected-fixture runs show parent/repaired parity for all 21 tests.
- `logs/`, `adaptation/`, `pins.json`, and `static-saved-draft-audit.json` are
  the evidence for this isolated verification; no product/source change applied.
