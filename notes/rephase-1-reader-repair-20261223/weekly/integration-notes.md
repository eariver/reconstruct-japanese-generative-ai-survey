# Weekly reader integration implementation notes — 2026-12-24

Scope: actual Weekly implementation in `.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work`; no reconstruct Git; no real data or existing fixture edits; new evidence only in this directory. Existing candidate-work Longform/scanner edits by the parallel worker were left untouched and used as-is (the updated scanner was exercised by the writer tests).

## Implemented paths (changed pins in `changed-pins.json`)

- `scripts/survey_weekly_derivation_v2.py`
  - Optional exact `reader_body` envelope (`packages` exact sequence, optional display `headline`/`deck`, `deck_bindings`, blocks; `community {heading,blocks}`). Existing six-key legacy projection/render bytes remain unchanged.
  - Consumer §2 variant A structured `TABLE {block_id,block_type,header,rows:[{cells,citations}],attribution_mode}` (no `text`), ordinary block union, derived attribution through `survey_drafting_v2_base._validate_attribution`; no authored `attribution_mode`.
  - Local statement/source membership checks per exact card; every listed source must support a listed statement; nonempty cited source intersection; sourceless limitations cannot stand in for support; package-local authorization and explicit Candidate Selection `SELECTED`/usage checks; package-block coverage of all package-assigned DIDs; community restricted to the selected union.
  - Corrected bibliography: one primary row per cited DID via `_key(issue_id,did)`; supporting rows only for cited non-primary `(did,source_id)` keys `"s"+core.sha256_object([issue_id,did,source_id])`, after primary sorted by source id; global key uniqueness and citation resolution validated; no uncited sources; supporting row title remains Matrix title and author `Unknown`.
  - DERIVED R369→E439 via existing allowed `survey_evidence_v2` bridge (no new scripts import): accepted Screening checkpoint artifact + canonical accepted Discovery marker/root JSONL bound and passed as `accepted_root_path`; all Matrix rows checked for membership/status/materiality/card presence; only archive-cited + package-assigned selected union projects URLs/access dates; unselected rows (including URL failures) are never resolved/promoted.
  - Fail-closed exact intake classifier only in DERIVED mode: public exact match first (c017 changelog preserved), else Drive handoff and local inventory structured metadata; unique primary-subject entity/URL/claim support required; public conflicts refused; DIRECT legacy resolution preserved.
  - Strict original Draft archive/result/deck/block/citation checks still run unconditionally before corrected body projection.
  - Added `render_main` structured `tabularx`/rule table rendering and community section after packages before final summary; old literal TABLE branch unchanged. `render_bibliography` now enforces global key uniqueness.
  - `validate_reader_input` schema + code checks for structured table rectangularity/nonempty citations, community, unique global bibliography keys, primary/supporting key shape/order and citation resolution.

- `scripts/survey_weekly_semantic_publication_v2.py`
  - Derives/schema-validates prospective surface, validates/scans exact existing surface to reuse, and scans **before** any publication directory creation or file write (including existing-surface mismatch/refusal); only after scan passes creates/writes.
  - Rechecks exact surface bytes/review SHA and fresh derivation before publication outputs; retains existing head/guard/build-directory checks.
  - Subject binder and `_identifier_tokens` group by unique DID with primary row selected by legacy key equality; no supporting-row duplication/count inflation; old one-row output unchanged.

- `scripts/survey_evidence_v2.py`
  - Optional `accepted_root_path` keyword on `validate_screening_acceptance` (threaded to existing screening resolver; old callers unchanged).
  - `resolve_evidence_screening_basis(...)` live bridge and `resolve_evidence_screening_basis_content(...)` detached bridge: bind Evidence package basis to accepted Screening artifact and canonical accepted Discovery marker/root JSONL, validate exact Evidence basis and DERIVED expansion, return effective basis (`mode`, `path`, `sha256`, `records`, `root_path`, `root_sha256`, `root_records`) plus validated acceptance/package.

- `schemas/reader-surface-input-v2.schema.json`
  - Optional top-level `community`; block `oneOf` ordinary existing exact fields / structured TABLE exact fields with row cells/citations; old required set and old literal TABLE preserved.

- `tests/test_reader_integration_weekly.py`
  - New actual-R2 pure read-only tests; isolated temp-fixture live/legacy tests; derived/public/foreign/unselected/binding/shape/archive negatives; writer scan-before-mkdir/reuse/mismatch and full publication + subject-binder tests.

## Precise detached-call signatures for later renewal worker

```python
# scripts/survey_evidence_v2.py
bridge = evidence.resolve_evidence_screening_basis_content(
    repo_root,
    evidence_acceptance_path,
    expectations,  # {"issue_id", "research_profile", "canonical_state_path"}
    *,
    accepted_screening_path=...,
    accepted_discovery_path=...,
    root_records=...,  # session-pinned root JSONL records
    root_path=...,     # session-pinned root JSONL path
)
# returns {"acceptance", "package", "screening_acceptance", "screening_package",
#          "screening_basis": {"mode", "path", "sha256", "records",
#                              "root_path", "root_sha256", "root_records"}}

# scripts/survey_weekly_derivation_v2.py
selected_ids = weekly.collect_weekly_reader_selected_ids(ordered, selection_doc, issue_id)
records, card_refs, reader_context = weekly.prepare_weekly_reader_content(
    root=root,
    matrix=matrix_doc,
    ledger=ledger_doc,
    discovery_acceptance=disc_acceptance,
    acceptance=bridge["acceptance"],
    acceptance_path=evidence_acceptance_path,
    matrix_path=matrix_path,
    ledger_path=ledger_path,
    selected_ids=selected_ids,
    effective_basis=bridge["screening_basis"],
    selection=selection_doc,
)
surface = weekly.build_reader_input(
    issue_id, profile, architecture, authored_input, synthesis_result, ordered, records,
    reader_context=reader_context,
)
weekly.validate_reader_input(repo_root, surface)
```

Legacy `_records_from_authorities_content(8 positional args)` remains compatible (all-row DIRECT legacy); extended optional keywords `selected_ids=`, `effective_basis=` are also accepted. Live path uses `evidence.resolve_evidence_screening_basis(...)` inside `runtime_tool.current_stage_basis_override(pending_basis)`.

## Verified tests / R2 counts

- Actual R2 pure read-only (content bridge on saved active data): mode `DERIVED_EXPANSION`, root 369, effective 439, accepted 409; selected 45; records 45; primary source IDs 45; bibliography 57 keys = 45 primary + 12 supporting; 53 distinct URLs; 5 packages; 60 package blocks + 1 community block = 61; 5 structured tables / 22 rows. c017 primary `supplement-src-484167ecfcf7d422`; c096 `urldate 2026-09-08` / accessed `2026-09-08T23:00:00Z`; subject binder unique DID count 45 (not 57). Render validated with committed weekly style closure; 5 tabularx blocks; community before final summary; bibliography 57 entries.
- New suite final: `Ran 6 tests ... OK` (log `logs/unittest-weekly-final-20261224T005500Z.log`).
- Existing focused suite final: `Ran 29 tests ... OK (skipped=2)` (log `logs/unittest-existing-final-20261224T004700Z.log`).
- Import closure: `WEEKLY_IMPORT_CLOSURE_OK` (log `logs/import-closure-20261224T004900Z.log`).
- Detailed argv/exit/log hashes in `test-evidence.json`; failed developer logs preserved (not deleted).

## Blockers / qualifications

- No contract expansion required in owned scope; no new module/config/registry/accepted data changes.
- Parallel workers own Longform, scanner, and renewal; renewal still needs to call the detached signatures above to consume `reader_body`/DERIVED basis (not edited here).
- Existing unchanged `tests/test_survey_increment_b_weekly_derivation_v2.py` fixture copies tracked directories only and omits root `.latexmkrc` in our temp-workspace reproduction, so its two receipt/full-publication cases error at `current_closure` (`.latexmkrc missing`); this is a pre-existing fixture-copy limitation unrelated to these owned changes (log `logs/unittest-increment-b-weekly-20261223T235700Z.log` preserved). Our own isolated writer full-publication test includes `.latexmkrc` and passes.
- Full live actual-W34 `load_derivation` (State/checkpoint path) was not completed in this unit: actual State validation alone took ~98s per call and the probe exceeded 300s before checkpoint resolution; actual R2 was verified with pure content-bridge/projection calls as requested, and the new live loader path was verified end-to-end on the isolated accepted fixture. No real surface was written.
