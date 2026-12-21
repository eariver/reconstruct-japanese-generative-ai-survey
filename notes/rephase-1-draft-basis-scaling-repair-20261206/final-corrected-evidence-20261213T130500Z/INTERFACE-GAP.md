# Interface/caller decisions — closed per root §6 (no versioned-Matrix fiction)

## Fixed in owned private path (this dispatch)

- `run_drafting_synthesis_v2_interactive._pin_file/_recheck`: lexical containment + ancestor lstat BEFORE open, then safe `low._safe_read_bytes` (lstat + O_NOFOLLOW + dev/ino). Only explicit author input allows outside (`allow_outside=True`); all other pins enforce inside. Callers no longer `.resolve()` before pin (aliases refused, not silently resolved).
- `run_drafting_synthesis_v2_interactive._write_exclusive_json`: actual `O_CREAT|O_EXCL|O_NOFOLLOW` exclusive creation of already-serialized `core.json_bytes`, owned `mkdir` only + parent ancestor lstat, post-readback via safe nofollow + SHA compare. All package/result/synthesis/archive writes use it; partials preserved on failure, no global CAS. Old check-then-`write_json` removed from owned path (kept only as early fail-fast comment).
- `run_drafting_synthesis_v2_interactive._build_drafting_run_phase`: single DISTINCT predicate union once (raw path resolution + complete accepted validation: lifecycle/gates/agent-state/READY/Profile/approval/checkpoints/canonical/Matrix-binds/input-envelope/plan/content). No second full `validate_agent_state`/READY/four-ref/content pass; public standalone still establishes full context independently. First package built via pure `_load_drafting_basis_content` + shared pure helpers (no facade re-entry). Later `_derive/_build_synthesis` use pure validators only (no full compound re-entry).
- `survey_drafting_v2._historical_raw_authority_hashes`: independent Evidence resolve — explicit Evidence requires exact regular file, SHA equality with package basis, parsed equality + exact card bytes, with NO unrelated inactive canonical accepted-Evidence tree prerequisite. Matrix uses explicit raw ref if provided, otherwise canonical current singleton, still exact raw SHA/parsed equality. Do NOT require BOTH refs to switch inactive-tree off; Evidence None preserves old canonical/legacy fallback. RawPaths are not verified-dict cache; no LIVE special policy in historical pure. Wording corrected: Matrix is canonical singleton at `source_root/candidate-matrix-v2.json`, NOT a PREARCH 4-ref record; `matrix_ref` means explicit raw Matrix path (same canonical bytes), not “versioned Matrix”.
- `survey_drafting_v2_base.build_synthesis_input(..., *, evidence_ref=None, matrix_ref=None)`: optional raw refs are KEYWORD-ONLY; old 6 positional args/defaults unchanged. Owned callers updated to explicit keywords.
- `survey_stage_validation_v2.ARCHITECTURE_ESTABLISHED`: now explicitly in scope — threads validated State-selected PREARCH Evidence (via strict `agent.resolve_active_research_four_refs`) + canonical Matrix singleton (via `profile.paths.source_root`) into `build_synthesis_input(..., evidence_ref=, matrix_ref=)`. Preserves LEGACY/default/history 6-arg fallback. Handler (`survey_handlers_v2:421-431` already `evidence_ref` given/`matrix_ref=None`) needs no gratuitous change after independent resolution fix (correct canonical Matrix default).
- Pure `validate_draft_result` and LEGACY/history 6-arg `build_synthesis_input` callers unchanged (no new current-State policy).

## Traced synthesis callers (source proof, no unmapped expansion)

- `run_drafting_synthesis_v2_interactive._build_synthesis_from_phase:749` + `_run_owned:941` — explicit keywords (owned PREARCH, versioned Evidence + canonical Matrix).
- `survey_stage_validation_v2:1690-1692` — PREARCH explicit keywords via strict family/ref; else 6-arg fallback.
- `survey_drafting_v2_base:1298` CLI `synthesis-input`, `run_drafting_synthesis_v2_interactive:1020` LEGACY `_run_legacy_interactive`, renewal/history paths — 6-arg canonical fallbacks by design (detached history, no R4).
- `survey_handlers_v2:428-431` — already explicit Evidence, canonical Matrix default correct; no change.
- `validate_draft_result` callers (handlers 439/stage 1683/renewal 1365,1442/weekly 700,720/longform 1133,1159/run_semantic 175,181/finalize_special 541) — pure package+prompt binding, no R4; unchanged.
- `build_synthesis_input` 6-arg in tests/integrity/longform/increment — public defaults/LEGACY fixtures; unchanged (keyword-only addition backward compatible).

No new module/schema/config/family/bridge. No public bypass/verified dict/global cache/ContextVar. No LIVE special policy in historical pure.
