# Renewal consumer implementation notes — 2026-12-24

Scope: `.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work` only; owned source/test changes are `scripts/survey_versioned_renewal_source_v2.py` (modified) and `tests/test_reader_integration_renewal.py` (new). Evidence files are only under `notes/rephase-1-reader-repair-20261223/renewal/`. No reconstruct Git/status/log/HEAD, no root Git, no State/approval/Draft/source-authority bytes, no refs/config/network/subagents. Pycache is disabled for all final runs.

## 1. Verified existing helper signatures

- `survey_evidence_v2.resolve_evidence_screening_basis_content(repo_root, evidence_acceptance_path, expectations, *, accepted_screening_path, accepted_discovery_path, root_records, root_path)`
- `survey_weekly_derivation_v2.collect_weekly_reader_selected_ids(ordered, selection, issue_id)`
- `survey_weekly_derivation_v2.prepare_weekly_reader_content(*, root, matrix, ledger, discovery_acceptance, acceptance, acceptance_path, matrix_path, ledger_path, selected_ids, effective_basis, selection) -> (records, card_refs, reader_context)`
- `survey_weekly_derivation_v2.build_reader_input(issue_id, profile, architecture, authored, synthesis_result, ordered, records, *, reader_context)`
- `survey_longform_derivation_v2._longform_records_content(root, matrix, ledger, discovery, acceptance, acceptance_path, ledger_path, selected_ids, *, authored=None, source_selections=None)`

## 2. Implemented renewal consumer changes

`load_renewal_accepted_authority` now:

1. Resolves active typed checkpoint artifacts via `_locate_typed` for discovery/screening/evidence acceptance, candidate matrix and selection, views, ledger, completeness, architecture, synthesis and review summary. Where an `accepted_refs` row exists, it must equal the active typed path/SHA; `screening-acceptance` and `candidate-selection` are resolved from the typed graph even though they are not `accepted_refs` rows. Returned `accepted_refs`/`authored_refs` remain the original basis lists in original order, and no new sidecar is created.
2. Pins Discovery acceptance/root JSONL from the typed artifact and strict-parses it before validation; validates marker content with the existing State-free Discovery content validator and rechecks pinned bytes. It builds `root_records` from the pinned marker-declared root JSONL, not from a caller dict.
3. Resolves Screening acceptance from the typed graph, checks it equals the Evidence package basis path/SHA, pins Evidence acceptance/package/task/result/card paths and Screening acceptance/package/batch/result paths, and binds them to the session before the bridge. It calls `resolve_evidence_screening_basis_content` with the typed accepted Screening path, active Discovery marker path, pinned root records and pinned root path; after the bridge it reverifies every session-pinned read and checks the returned acceptance/package/screening acceptance/package, effective Discovery path/SHA/records and root records/path/SHA against pinned bytes. Thus the renewal consumer itself binds true R→E and active Screening/Discovery ownership rather than trusting caller-supplied root records; the broader shared helper finding F3 in the independent source review is not edited here.
4. Weekly route: validates authoring rows, builds `ordered`, derives selected/cited IDs with `collect_weekly_reader_selected_ids(ordered, selection_doc, issue_id)`, calls `prepare_weekly_reader_content(... effective_basis=screening_basis, selection=selection_doc)`, and calls `build_reader_input(... reader_context=reader_context)`. It passes `effective_basis` so unselected rows are not resolved; legacy surfaces stay canonical-byte identical on the bootstrap fixture.
5. Longform route: calls `_longform_records_content(... screening_basis, acceptance, ..., authored=authored_input)` so authored `source_selection` / display/reference metadata is validated by the existing content helper, then builds and validates the surface through the existing longform projector. For the fixture DIRECT route, the normalized bridge basis has the same records; the helper also accepts the normalized effective basis for future DERIVED shape validation.
6. Remains State-free/HEAD-free: no `agent.validate_agent_state`, `agent._validate_agent_state`, `core.repository_commit_sha`, live `validate_evidence_acceptance`, live `validate_screening_acceptance`, or live State file reads are used in the content pass. Fixture tests patch those calls to raise and confirm refusal/absence.

## 3. Test evidence

Pins of owned files, dependencies, inputs and logs are in `source-pins.json`; structured test evidence is in `test-evidence.json`; raw logs are in `logs/`.

- New suite final: 7 tests, `OK`, 41.370 s. Log `logs/renewal-tests-20261223T151501Z.log` (`81b915936df0c8d3a602c1e2221d70f38ee92fee5d9b5330067694389397cd32`).
- Actual R2 parity/negatives (read-only): Weekly DERIVED 369→439, 409 acceptance, 45 selected, 57 bibliography keys (45 primary + 12 supporting), 53 URLs, 5 tables / 22 rows, 1 community block; Longform DIRECT 165→165, 160 acceptance, 130 selected, 132 bibliography keys (130 primary + 2 supporting), 21 source selections (19 single + 2 multi). R2 input and working-data pin checks assert no mutation.
- Negative coverage: missing/drifted root JSONL and authored input, drifted Screening acceptance and Discovery marker, wrong marker/root path bridge calls, dropped effective records, omitted declared supplement supporting source, foreign source ID in longform selection and weekly binding, pinned helper-read mutation after bridge return, stale old-reader closure proof and wrong reader digest proof; healthy controls pass.
- Fresh fixtures: independent copies under `/tmp/opencode` of bootstrap weekly/longform plus current candidate source committed in each fixture's own Git history (no root Git). Both routes preserve exact prior reviewed reader bytes on legacy authored inputs; helper argument wiring is observed; accepted/authored ref order preserved.
- Existing focused renewal-source regressions via fresh `/tmp/opencode` monkeypatched scratch only (no test edits): `TestPhaseSScope`+`TestPhaseSCheckpoints` 8 tests `OK` (40.758 s), `TestPhaseSLayerB` 6 tests `OK` (39.870 s), `TestPhaseSFamilies` 1 test `OK` (2.688 s); logs pinned.
- Preserved failed log: `logs/renewal-tests-20261223T151346Z.log` (`6030834bab94cbd93165779ee67d73722c40b3f70eacff8ba0f194b2874f323d`) had one test-local variable-shadowing error (`marker` dict vs path) fixed in the test; preserved as failure evidence.

## 4. Qualifications / blockers

- No live actual 4daf renewal basis exists because 4daf is a working DRAFT_COMPLETE copy without a prior editorial publication predecessor; actual R2 coverage is pure content-helper parity/negative as requested. Fresh fixture coverage is legacy authored input. A new-format authored renewal fixture would require generating a new prior editorial publication set (setup/output creation outside this unit).
- The independent route review's F3 describes a shared `survey_evidence_v2.resolve_evidence_screening_basis_content` gap when external callers supply `root_records`; this renewal consumer compensates by validating/pinning the active typed Discovery marker and root JSONL before the bridge and rechecking bridge results after. Fixing the shared helper itself is outside owned files and was not attempted.
- No full live State validation, preprint/actual surface publication, TeX/PDF build, semantic/visual review, Quality, human approval, independent review, commit/push, or adoption is claimed. Existing frozen Author-S fixture tests were not rerun because they target the historical frozen snapshot rather than current integrated candidate source.
- Test file skips explicitly if the workspace R2 packet/bootstrap capability is absent rather than raising `FileNotFoundError` outside the author workspace; no new portable fixture dataset was added.
- First PhaseS Families scratch attempt hit `/tmp` quota from accumulated copies; scratch was cleaned and the recorded rerun passed.

## 5. Tool process disclosure

`apply_patch` was unavailable; used `edit`/`write` tools and one Python bulk text replacement for the owned test file. One early `python3 -m py_compile` accidentally created `candidate-work/scripts/__pycache__/survey_versioned_renewal_source_v2.cpython-314.pyc`; it was immediately removed, and all final test runs used `python3 -B` with `PYTHONDONTWRITEBYTECODE=1`. No other candidate-work files were intentionally modified.
