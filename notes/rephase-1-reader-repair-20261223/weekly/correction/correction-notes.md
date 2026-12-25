# Weekly correction notes — 2026-12-24 (F1–F7)

Source edits only in the isolated `reader-repair-20261223T135441Z` candidate-work, Weekly-owned paths: `scripts/survey_weekly_derivation_v2.py`, `scripts/survey_weekly_semantic_publication_v2.py`, `scripts/survey_evidence_v2.py`, `schemas/reader-surface-input-v2.schema.json`, `tests/test_reader_integration_weekly.py`. No reconstruct Git, no real-workspace writes, no commits/installs/network, no project live load on actual repo, no cache cleanup. Pins in `changed-pins.json`.

## Corrections

- **F1 portable tests/capability:** removed all absolute author paths, `JGAS_READER_REPAIR_ACTIVE_ROOT`, `parents[...]`, ignored `notes/`/`.rephase-1-editorial-runtime/` path dependence. Real R2 tests require `JGAS_READER_INTEGRATION_INPUTS` pointing to an absolute packet folder containing the approved `weekly-input-r2.json` (SHA `f3fe96fe…`) AND approved W34 working data at cwd; all required checkpoint artifacts are checked before loading; absent capability skips cleanly with no `IndexError`/`FileNotFoundError`. Portable synthetic fixture tests run on a source-only copy without `notes/`/`.rephase`/`sources/` and without the R2 env.
- **F2 shared exact archive/Draft guard:** new reusable `validate_weekly_archive_authorization(architecture, archive, ordered, issue_id=None)` checks Architecture/archive/ordered package order/count/uniqueness/no extra/duplicate; plan/spec/package/result identities (package_id, issue/profile, plan equality, package metadata); archive/result deck and block sets, unique block IDs, archive-only/result-only refusal, text/type/citation-ref equality; `citation_refs.refs` for every archive deck/block (cross-package/foreign DID refusal); only one legitimate automatic Draft boundary block `<package_id>-boundaries` type `CLAIM_BOUNDARY`, last, with valid Draft refs/attribution. Called unconditionally in live `load_derivation` and at start of `build_reader_input` (legacy + reader_body). Handles legacy archives without `block_type` and zero-placement/cross-package package shapes.
- **F3 content bridge binding:** `evidence.resolve_evidence_screening_basis_content` now requires keyword-only `accepted_discovery_sha256` (genuine pinned marker SHA), validates marker schema/records/graph/X via state-free `survey_discovery_v2.validate_acceptance_content`, reads the bound accepted root JSONL from disk, requires caller `root_records` exact equality with those bytes, and uses the authoritative parsed records for every content validator/return. Negative tests cover forged self-consistent root records vs real root file, wrong marker SHA, wrong marker path, altered marker content, and altered marker root SHA.
- **F5 readback closure:** `validate_reader_input` now requires bibliography DID/key pair set exactly equals cited pair set (no uncited DID/key/primary rows), contiguous primary-then-supporting DID groups, primary row before supports, unique global keys and citation resolution; builder explicitly checks expected bibliography key/group order and supporting rows sorted by source ID where source IDs are available.
- **F6 writer freshness:** writer captures initial authority pins (authored/state/archive/profile + all accepted_refs file SHAs), performs fresh derivation before any directory/file write, compares surface, records, accepted_refs, state, profile and relevant paths against initial context, rechecks authority pins, uses fresh context for receipt/subject/identifier outputs, and rechecks pins before publication outputs. Tests cover metadata-only records drift, accepted_refs drift, state drift, and archive tamper with zero publication writes.
- **F7 scanner/prewrite/controls:** generated actual-R2 corrected surface and synthetic fixture surfaces run through `scan_structured_reader_surface` with no BLOCKING UNRESOLVED; table-cell/community scanner negative controls included; writer scan-before-mkdir/reuse/mismatch and full publication controls retained. Live actual PREARCH load is NOT run per dispatch; bounded real PREARCH verification is deferred to the separately authorized run.

## Signatures for renewal worker (changed/unchanged)

```python
# CHANGED required keyword accepted_discovery_sha256 (from genuine pinned marker/checkpoint/session)
evidence.resolve_evidence_screening_basis_content(
    repo_root,
    evidence_acceptance_path,
    expectations,
    *,
    accepted_screening_path,
    accepted_discovery_path,
    accepted_discovery_sha256: str,
    root_records,
    root_path,
)

# NEW reusable shared Weekly validator
weekly.validate_weekly_archive_authorization(
    architecture: dict,
    archive: dict,
    ordered: list[dict],
    issue_id: str | None = None,
) -> None

# Unchanged detached call surface
weekly.collect_weekly_reader_selected_ids(ordered, selection, issue_id)
weekly.prepare_weekly_reader_content(
    *, root, matrix, ledger, discovery_acceptance, acceptance,
    acceptance_path, matrix_path, ledger_path, selected_ids,
    effective_basis, selection,
) -> (records, card_refs, reader_context)
weekly.build_reader_input(
    issue_id, profile, architecture, authored, synthesis_result,
    ordered, records, *, reader_context=None,
)
```

## Verified tests (logs under `correction/logs/`)

- Source-only portable suite: `Ran 9 tests in 43.444s; OK (skipped=1)` (`source-only-correction-20261224T015000Z.log`). Synthetic tests exercise new Weekly path, archive guard, portable DERIVED classifier success/failures, content bridge binding/forgery, readback closure/scanner, writer scan/prewrite/full-freshness.
- Actual R2 pure read-only: `Ran 2 tests in 13.999s; OK` (`r2-correction-20261224T014200Z.log`): 45 selected / 57 bib keys (45 primary + 12 supporting, 53 URLs), 5 packages, 60+1 blocks, 5 tables/22 rows; c017 primary `supplement-src-484167ecfcf7d422`; c096 `2026-09-08`/`2026-09-08T23:00:00Z`; corrected surface scanner clean; actual legacy six-key surface still validates/renders; forged-root/wrong-marker-SHA negatives refuse.
- Import closure: `IMPORT_CLOSURE_OK`.

## Earlier live 300s probe disclosure (not repeated)

- Prior unit created an independent 452M filesystem copy `/tmp/opencode/reader-live-w34-copy-20261224T001500Z` (candidate-work + `.git`) and copied R2 JSON inside it; probe cwd `/tmp/opencode/reader-live-run-20261224T001500Z`, env `PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/opencode GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 GIT_CONFIG_NOSYSTEM=1`, argv `python3 -B probe_live.py`.
- Shell tool timeout 300000 ms killed the command after ~300s with no buffered output; coverage before kill was not observable. Follow-up diagnostic `timeout 180 python3 -B probe_steps.py` showed `agent.validate_agent_state` alone took 98.204 s (0 errors), then was killed (exit 124) during the next `resolve_checkpoint_artifact('screening')`; no complete checkpoint/bridge/projection/surface/render coverage was obtained. No actual reconstruct repo or saved candidate-work was modified by that probe.
- No live PREARCH actual-repo load was run in this correction unit; bounded real PREARCH verification remains for separately approved continuation.

## Qualifications / remaining coordination

- Renewal worker in candidate-work currently calls `resolve_evidence_screening_basis_content` without `accepted_discovery_sha256`; it must adapt to the new required keyword (and may call `validate_weekly_archive_authorization` if it builds projection inputs directly).
- Earlier independent review reported deleting one untracked `scripts/__pycache__` during its inspection; this correction made no cache cleanup and does not describe prior inspection as strictly write-free.
- Unchanged synthetic legacy test `tests/test_survey_increment_b_weekly_derivation_v2.py::test_historical_visible_omission_projection_matrix` appends a non-authentic `result-only-claim-boundary` block with `attribution_mode=INFERENCE`/empty refs; under the new F2 rule only the legitimate automatic `<package_id>-boundaries` block is accepted, so that old synthetic expectation needs root disposition/update if rerun (existing fixtures/tests were not edited here).
