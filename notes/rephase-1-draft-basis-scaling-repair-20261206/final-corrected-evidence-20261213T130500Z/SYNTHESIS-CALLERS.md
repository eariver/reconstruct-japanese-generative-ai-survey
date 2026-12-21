# Synthesis caller trace — source proof after keyword-only change

Method: `grep -rn build_synthesis_input` in author copy (read-only, no imports).

- `scripts/run_drafting_synthesis_v2_interactive.py:818` (`_build_synthesis_from_phase`): `build_synthesis_input(..., pairs, evidence_ref=up["evidence"], matrix_ref=up["matrix"])` — owned PREARCH, explicit keywords, versioned Evidence + canonical Matrix singleton. Updated from positional to keywords per §6.
- `scripts/run_drafting_synthesis_v2_interactive.py:941` (`_run_owned_interactive_phase`): same explicit keywords. Updated.
- `scripts/survey_stage_validation_v2.py:1690-1692` (`ARCHITECTURE_ESTABLISHED`): PREARCH `evidence_ref=ev_path, matrix_ref=mx_path` via strict `_dm022_pinned_family` + `agent.resolve_active_research_four_refs`; else 6-arg fallback. Newly in scope per §6, preserves LEGACY/default/history.
- `scripts/survey_drafting_v2_base.py:1298` (`synthesis-input` CLI): 6-arg, canonical fallback by design (detached/LEGACY).
- `scripts/run_drafting_synthesis_v2_interactive.py:1020` (`_run_legacy_interactive`): 6-arg `drafting.build_synthesis_input(...)`, LEGACY defaults preserved.
- `scripts/survey_handlers_v2.py:428-431`: `validate_self_contained(..., evidence_ref=_ev_ref, matrix_ref=None)` — already explicit Evidence, canonical Matrix default correct; no change per §6 (do not invent versioned-matrix requirement).
- `tests/test_draft_basis_scaling_repair_v2.py:815-818`: updated to keywords (`evidence_ref=, matrix_ref=`).
- Other `build_synthesis_input` 6-arg in `test_survey_drafting_integrity_v2`, `test_survey_drafting_v2`, `test_survey_increment_b_weekly_derivation_v2`, `test_survey_longform_derivation_v2`, `finalize_special_validated_draft:541`, renewal/weekly/longform derivation — public defaults/LEGACY/history canonical fallbacks; unchanged, still valid (keyword-only addition backward compatible).

`validate_draft_result` callers unchanged (pure, no R4): handlers 439, stage 1683, renewal 1365/1442, weekly 700/720, longform 1133/1159, `run_semantic_publication_v2_interactive_base:175,181`, `finalize_special:541`.

No unmapped public caller expansion; remaining PREARCH caller (stage) now threaded; handler needs no change. Real public defaults unchanged unless concrete need returns to root.
