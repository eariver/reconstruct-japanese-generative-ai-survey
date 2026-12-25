# Reader live-cost implementation evidence — 2026-12-24

Scope: implementation in `.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work` only, existing owners plus new focused test file. No reconstruct Git/status/log/commit, no network, no TeX, no Production/approval/State/Draft data edits. `apply_patch` was unavailable in this environment; edits used the workspace specialized edit/write tools. All Python runs used `PYTHONDONTWRITEBYTECODE=1`, `-B`, `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, `GIT_CONFIG_NOSYSTEM=1`, scrubbed Git root overrides, isolated `HOME=/tmp/opencode/reader-live-home`, `TMPDIR=/tmp/opencode`, cwd candidate-work, PYTHONPATH `.:/home/eariver/.local/lib/python3.14/site-packages` (Python 3.14.4). No `__pycache__`/`.pyc` left under candidate-work.

## Changed source files (current pins in `changed-pins.json`)

- `scripts/survey_agent_control_v2.py`
  - Private `_resolve_checkpoint_artifacts_post_state` shared by existing single resolver and new private batch; preserves exact checkpoint/producer/artifact-map/path/SHA/versioned 7-role checks and public messages.
  - Private `_reader_request_precheck` and `_resolve_reader_checkpoint_artifacts_batch`: one strict `_validate_agent_state`, one active/pending revalidation resolve, one checkpoint record validation per distinct requested checkpoint, explicit names or all Draft rows (`None`); public single resolver keeps its signature and adds no prevalidated token/flag.
  - Private `_ReaderDependencyPins`, `_capture_reader_dependency_pins`, `_recheck_reader_dependency_pins`: reuses LOW `_capture_selection_read_set`/`_recheck_selection_read_set` DATA and adds explicit checkpoint/artifact/review-result, approval, Draft archive, authored input, current HEAD and current contract pins; no global cache.
- `scripts/survey_weekly_derivation_v2.py`
  - Private `_load_prearch_derivation_with_pins` selected only for PREARCH `DRAFT_COMPLETE` with `pending_basis is None`; one strict State batch validation, one LOW `resolve_research_authority`, existing content bridge `resolve_evidence_screening_basis_content` with actual marker/root/Screening/Evidence bytes and canonical State path, existing `prepare_weekly_reader_content` / `_records_from_authorities_content`, pin recheck before return.
  - Public `load_derivation` signature unchanged; legacy/pending old path unchanged. Private helpers `_is_prearch_draft_complete`, `_require_prearch_reader_ready`, `_recheck_reader_authority_pins`, `_validate_prearch_upstream_shape`.
- `scripts/survey_longform_derivation_v2.py`
  - Same private PREARCH `DRAFT_COMPLETE` fast loader for `load_derivation` and `load_derivation_for_readback` (readback checks preserved); one strict State batch + one LOW + content bridge + existing `_longform_records_content`; archive authorization before projection; pin recheck at return.
  - Public loader signatures unchanged; legacy/other lifecycle paths unchanged.
- `scripts/survey_weekly_semantic_publication_v2.py`, `scripts/survey_longform_semantic_publication_v2.py`
  - PREARCH writer path uses one loader-with-pins; PREARCH entry READY + prepublish READY via `low.require_research_operation_ready`, reader pin recheck before publication writes, original HEAD/source guards retained. Weekly PREARCH no longer doubles full graph rederivation; legacy writer path keeps its existing fresh `load_derivation`/drift behavior and old tests.
  - CLI signatures unchanged; no receipt/schema/closure change.
- `tests/test_reader_integration_live.py` (new, full-source genuine PREARCH fixtures under temp roots): covers both route positives (legacy+reader_body Weekly, Longform), call-count oracles (1 State validation, 1 LOW, 0 single-resolver calls, 1 batch), full publication + receipt validation, READY entry/prepublish and guard refusal, current contract binding, public single resolver/batch pending restriction, pin-recheck refusal for Screening/Selection/package/checkpoint and supplement Raw, zero-write writer drift snapshots, and Longform loader/writer drift.

## Actual test outcomes (raw logs in `logs/`)

- `tests.test_reader_integration_live`: **Ran 11 tests in 116.497s; OK** (`new-live-final3.log`).
- Existing reader integration suites together: **Ran 33 tests in 40.062s; OK (skipped=5)** (`final-existing-reader.log`; real R2 tests skipped without capability env; no hidden execution claim).
- Agent control + tool tests: **Ran 10 tests in 0.991s; OK** (`final-agent-tests.log`).
- Reader surface gate tests: **Ran 28 tests in 2.753s; OK** (`final-reader-surface-gate.log`).
- Longform derivation tests: all 31 methods observed OK across `final-longform-derivation.log` (27 then outer tool timeout during next test), `final-longform-derivation-unknown-org.log`, `final-longform-derivation-remaining.log`, `final-longform-derivation-valid.log`; no failure assertion, timeout is preserved as partial execution evidence. Weekly/longform import closure guards printed `WEEKLY_IMPORT_CLOSURE_OK` / `LONGFORM_IMPORT_CLOSURE_OK` (not saved as own log; command output in session).
- Development failures preserved: earlier `new-*` logs record fixture setup/constructor/supplement binding iterations. No existing invalid `.latexmkrc` fixture suite was rerun or weakened; new fixtures include tracked `.latexmkrc` and full source committed in independent temp Git DBs.

## Qualifications

- No actual W34/SP live read-only load or timing was run (optional 1200s controlled real-material probe not executed); actual data was not modified. No runtime speedup or real wall-time guarantee is claimed from these synthetic fixtures.
- No ordinary candidate commit/push, Production activation/approval, semantic/visual PDF, or real Human review is claimed.
