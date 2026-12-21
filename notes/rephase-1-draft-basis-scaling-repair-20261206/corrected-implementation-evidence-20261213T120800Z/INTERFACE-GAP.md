# Exact interface/caller gap — returned before unmapped public caller expansion

Corrective implementer/tester return per astra-repair-resolution §5.4 + root §16.

## Fixed in owned private path (this dispatch)

- `run_drafting_synthesis_v2_interactive._build_synthesis_from_phase` now passes explicit versioned R4 `evidence_ref=up["evidence"]`, `matrix_ref=up["matrix"]` to `validate_self_contained_draft_package` and to `build_synthesis_input(..., up["evidence"], up["matrix"])`.
- `survey_drafting_v2_base.build_synthesis_input(..., evidence_ref=None, matrix_ref=None)` now forwards optional versioned refs to `validate_self_contained_draft_package` (backward-compatible: `None` preserves public canonical fallback).
- `survey_drafting_v2._historical_raw_authority_hashes` now allows versioned R4 mode (`evidence_ref and matrix_ref` both supplied) without requiring canonical `evidence/v2/accepted` tree; canonical still required for public 4-arg fallback.

## Unchanged public/normal stage/reader callers (EXACT GAP, not broadened here)

1. `scripts/survey_handlers_v2.py:428-431` — PREARCH branch passes `evidence_ref=_ev_ref` but `matrix_ref=None`. Matrix still binds canonical singleton, not versioned R4. Requires separate dispatch to thread versioned matrix ref through handoff inputs; not changed here (outside expected `3 runtime + focused test` owners).
2. `scripts/survey_stage_validation_v2.py:1676` — `ARCHITECTURE_ESTABLISHED` branch calls `drafting.build_synthesis_input(repo_root, profile_path, architecture_path, review_path, approval_path, draft_pairs)` with 6 args (no refs). On PREARCH with real canonical tree it validates against canonical, not versioned R4. Requires separate interface decision to add optional refs at stage caller + checkpoint plumbing; not broadened here.
3. `scripts/survey_versioned_renewal_source_v2.py:1365,1442`, `survey_weekly_derivation_v2.py:700,720`, `survey_longform_derivation_v2.py:1133,1159`, `run_semantic_publication_v2_interactive_base.py:175,181`, `finalize_special_validated_draft.py:541` — all call `validate_draft_result` (pure, no R4) or `build_synthesis_input` without refs. No change here.
4. `survey_drafting_v2_base.build_synthesis_input` public callers (CLI `synthesis-input`, legacy `_run_legacy_interactive`) continue 6-arg canonical fallback by design (LEGACY/standalone defaults preserved).

## Why not fixed here

Root §5.4: “If an existing interface truly lacks a needed raw-reference argument, return that precise interface/caller delta before broadening rather than only fixing private writer success and leaving normal downstream consumption broken.” Owned private writer now proves versioned path end-to-end (13/13 PASS with explicit R4, original validators active). Normal downstream (handlers/stage) still uses canonical fallback and must be addressed in a separate explicit contract/implementation dispatch with root + independent review. No public bypass/verified dict/global cache/ContextVar added; no new module/schema/family.

Tool disclosure: `apply_patch` unavailable; used `edit`/`write` fallback + `bash` read-only hashing/copying to `/tmp/opencode` or authorized copy/packet only; no py_compile cache cleanup, no subagents/network/install/Production/R4/PDF/approval replay/reconstruct Git/Human commit readback.
