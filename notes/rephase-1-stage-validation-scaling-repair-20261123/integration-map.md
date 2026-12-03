# Stage validation scaling — integration map (MAP-ONLY, no code)

Source actual readonly: `.rephase-1-editorial-runtime/prior-artifact-reader-real-20261122T065145Z/candidate-work`.
Actual `e59fa9bc5f323a640fd922412de7757e60eb5944`, parent full `3231a0c280287411513bba359f4d3d2b6703d591` (d591 corrigendum binds), tree `e5e888cbb285dc32c60b422a41b24acc044378e6`.
Frozen final144/775 patch `f03209…`/5724474B + manifest `aa549…`/187642B unchanged.
Stage file actual `scripts/survey_stage_validation_v2.py` `1e4c818b…`/51927B/989 lines verified by read (not rehashed here).
Both States EVIDENCE_REVIEWED, own-epoch PREARCH unchanged, 14 outputs preserved; SP Selection report ~840s PASS no advance; W34 ~1250s tool kill no report (not deadlock). No unchanged W34 rerun.
No Git/import/runtime/tests/fixtures/network/source-State writes/subagents in this map.

## 1. Chosen strategy (smallest coherent)

Optimize ONLY PREARCH `EVIDENCE_REVIEWED` + `SELECTION_COMPLETE` inside PUBLIC `validate_stage` (`survey_stage_validation_v2.py:888-943`) with an internal owner-constructed invocation-local validated phase.
All other lifecycles + LEGACY keep original normal path byte-for-byte.
Writer `_CheckedSelection` (`run_selection_architecture_v2_interactive.py:300-315`) is EVIDENCE-only external input, never public authority: do NOT accept it, do NOT call its hardcoded lifecycle factory from `validate_stage`.
Instead reuse internally: existing LOW `_capture_selection_read_set` CONTENT DATA + ORIGINAL public package/facade/history validators once + shared content-core assembly (`survey_architecture_v2_base`) for reuse.
No new module/schema/family/global/ContextVar cache/public skip/verified-dict/third validator/generic reader. New private helper params allowed, but owner (`validate_stage`) constructs them from captured bytes, never operator-passed validated dict.

## 2. Actual hot path verified on e59 (why 45AG/90AG repeats)

- `validate_stage:888-921`: strict `agent.validate_agent_state` + `_dm022_require_ready` entry + `_profile` + `_current_artifacts` + `_dm022_verify_current_r4` + `_prior_artifacts` (typed PREARCH repair) + `_merge_artifacts` + `current_impl=repository_commit_sha` + `runtime_tool.current_stage_basis_override()` wrapping `_validate_stage_semantics`.
- `_validate_stage_semantics:648-692`: `EVIDENCE_REVIEWED` calls `_selection_basis`; `SELECTION_COMPLETE` calls `_selection_basis` again + arch plan/summary/attention.
- `_selection_basis:578-608` calls `_evidence_basis:512-575` fully (discovery + screening effective + evidence/views/ledger/completeness), then matrix + selection.
- `_evidence_basis` re-enters screening `resolve_effective_discovery_basis` + `validate_screening_acceptance` + `validate_evidence_acceptance` + views + ledger + completeness; each reloads Raw/card/View/ledger bytes.
- `SELECTION_COMPLETE:675-688` then calls public `build_architecture_review_summary` (`base:1090-1151`) which calls `_load_upstream` again + `validate_candidate_matrix` again + `validate_selection` + `validate_architecture` — third upstream load.
- Prior packet stacks (`_evidence_basis/_selection_basis/_validate_stage_semantics` + nested strict-State/PREARCH/Evidence/supplement) confirm repetition beyond repaired `_prior_artifacts`; no exact count/deadlock/savings claimed.

## 3. Exact private reuse shape (no weaker predicate copy)

Keep FULL original first pass unskipped: strict LIVE State, guard READY, `_profile`, `_current_artifacts`, R4, typed `_prior_artifacts` full record proof (PREARCH `agent._validate_checkpoint_record` PREARCH branch + LEGACY + active7 overlay unchanged), ORIGINAL `validate_package_basis`/`validate_evidence_package_basis` under `current_stage_basis_override` historical wrappers (accepted historical State-SHA allowance), `HEAD` (`repository_commit_sha`), `Contract8` (`contract_identity`), duplicate family/role/artifact-conflict + prior active publication overlay (`_require_active_candidate_binding`, `_merge_artifacts` replace-refusal) unchanged.

New invocation-local phase in `survey_stage_validation_v2.py` only (plus LOW pin extension, no other file):

- `validate_stage` owns: `repo_root:Path`, `state_path:Path`, `state:dict` (fresh `core.load_json`), `cfg:dict` snapshot (loaded from `DEFAULT_CONFIG`, copied `dict(cfg)` for phase; raw bytes pinned), `supplied:dict[str,Path]` (CLI `--artifact` map), `current:dict[str,Path]` (from `_current_artifacts`), `prior:dict[str,Path]` (from `_prior_artifacts`), `current_impl:str`.
- Step A capture BEFORE full validation: `read_set=low._capture_selection_read_set(repo_root,state_path)` (returns `_SelectionReadSet` DATA) + `_capture_stage_selection_pins(...)` returns data (new, see §4). No validation here.
- Step B ORIGINAL full validation once (above predicates + first `_evidence_basis`/`_selection_basis`/arch as today).
- Step C recheck BEFORE reuse: `low._recheck_selection_read_set(...)` returns None + `_recheck_stage_selection_pins(...)` returns None + `_check_completion_slots_fresh` (returns None) for PREARCH + guard/State-triplet/HEAD/input-freshness as in runner `_check_selection_boundary:492-549` pattern but with stage vars.
- Step D private reuse ONLY this invocation: second/third semantic uses held validated upstream via ONE shared canonical code `base._build_architecture_review_summary_with_upstream` (held upstream+paths only, no LIVE re-entry; calls `_validate_candidate_matrix_against_upstream` P-only + `validate_selection` + `validate_architecture` + shared `_summarize_review_contents`) and shared `_derive_matrix_rows_content` for matrix row projection. No private weaker predicate copy; public summary helper uses same function.
- `_selection_basis` stays strict: matrix must equal exact validated row projection (`_derive_matrix_rows_content` shared) + `validate_selection` errors empty; arch must check full plan (`issue-architecture` schema + `validate_architecture`), expected summary equality (`review==expected`), `validate_attention`. Reports keep 12 fields (`schema_version/check_id/status/issue_id/from_state/to_state/production_state/production_profile/implementation_commit_sha/contract/artifacts/recorded_at`), no new schema.
- Prepublish + outer return unchanged: second `_dm022_require_ready`, `contract` recompute, `_authority` per current (preserve cfg semantics/current-path canonical report metadata; do NOT rehash drift into report), `output.exists()` no-overwrite refusal, `core.write_json` captures expected serialized bytes. Recheck guard+State+HEAD+current-tool+own-epoch+full material pins at prepublish/return; no silent State rollback/report overwrite; no recovery/prefix limits.

## 4. Read-pin coverage (beyond LOW set)

LOW already pins: state/profile, research checkpoint + 4 artifacts + checkpoint profile + request/retention_plan/report/proof/decision + before_state + manifest/COPY/inventory/completion + DCP/SCP artifacts + DETERMINISTIC review results + request profile/discovery/screening SizedRefs + 30 static schemas/config/prompts + CODE closure union (G76 WEEKLY/LONGFORM 73) + runner + pipeline76/quality3. Field-vs-byte distinctions retained; new private set uses explicit SizedRefs already capturing actual bytes.

Stage extension must pin (observed, same-bytes parse for next refs; recheck SHA+len+ancestors):

- Every `checkpoint_provenance` distinct record file beyond selected research checkpoint (discovery/screening/evidence/materiality/completeness/selection/architecture as present) + each record `artifacts[]` live bytes + each DETERMINISTIC `reviews[].result` bytes.
- Current artifacts supplied paths: `EVIDENCE_REVIEWED`: `candidate-matrix`, `candidate-selection`; `SELECTION_COMPLETE`: plus `issue-architecture`, `architecture-review-summary`, `architecture-review-attention`. Plus new selection CP at `SELECTION_COMPLETE` (prior selection record already in provenance set).
- Tool pins actual stage validator: `scripts/survey_stage_validation_v2.py` live bytes (control-root, NOT G76 row/pipeline76/closure70/73; historical DM022 7 no add) + `config/survey-production-v2.json` + stage schemas/prompts already in LOW static set (do NOT redeclare as closure rows). Include current owner stage live pin distinct from historical own-Git body hash; future meaningful commit gives actual body-hash identity.
- Report outer: expected serialized report bytes pin + no-overwrite path + State/HEAD/tool/own-epoch pins at return.

## 5. Import edges + returns (do not invent)

Existing returns verified: `_evidence_basis`→`dict`, `_selection_basis`→`dict`, `_validate_stage_semantics`→None, `_prior_artifacts`→`dict`, `_current_artifacts`→`dict`, `_merge_artifacts`→`dict`, `validate_stage`→`Path`, `low._capture_selection_read_set`→`_SelectionReadSet`, `low._recheck_selection_read_set`→None, `low._check_completion_slots_fresh`→None, runner `_prepare_checked_selection`→`_CheckedSelection`, `_check_selection_boundary`→None, `base._load_upstream_content`→`dict`, `_derive_matrix_rows_content`→`dict`, `_build_architecture_review_summary_with_upstream`→`dict`, `build_architecture_review_summary`→`dict`, `current_stage_basis_override` context yields None.
New helpers live in `survey_stage_validation_v2.py` importing only existing `low,agent,screening,evidence,completeness,architecture,architecture_base,core,schema_gate,runtime_tool` (no new file except LOW pin-extension + new focused test). Likely surface: stage file + LOW data-pin extension + one new test file; no arbitrary cap.
Normal build/advance stays separate PUBLIC strict checks; no cache transfer, cost bounded per call.
Parent d591 / source e59 / record epoch preserved through new child; real State init `480…` unmodified; future changed source needs fresh unique report paths, never repin saved SP report.

## 6. Oracles + stop rule (no code yet)

Positive: genuine synthetic PREARCH both routes (Weekly/Thematic) × both stages PUBLIC `validate_stage` (EVIDENCE→SELECTION + SELECTION→ARCH) → normal build/advance to `ARCHITECTURE_ESTABLISHED` pending Human, proving no skipped predicate and no cache transfer. Not ISSUE-only/private unit.
Negatives (each with ORIGINAL validation executed, then drift at prepublish/outer return): body/task/card/View/Raw/X/retained-COPY/report/proof/decision/supplement/State/previous-selection-CP/report-bytes drift, missing/extra/symlink, output-report-bytes drift → no next write; LEGACY same-triplet + all other lifecycles unchanged (existing tests + typed prior fix role-before-seen preserved).
Real rehearsal later: NEW independent copies, proper child deadline actually enforced, parent std launcher precheck separate, stop on import error/timeout with no autofix; harness not coded here.
Stop on any new gap (missing pin, predicate divergence, closure mismatch) — not premature implementation-ready. No code before root + independent scoped confirmation.

## 7. Chosen reuse vs unknowns

Reuse: LOW read-set + recheck + slots-fresh + runner boundary pattern + original package/facade/strict-State/guard/prior-proof/HEAD/Contract8 + shared `base` content cores (`_load_upstream_content`/`_derive_matrix_rows_content`/`_build_..._with_upstream`).
Unknowns: exact stage-pin tuple size on e59 provenance sets; per-file call-count saving (only bounded, no net-benefit claim); whether arch summary equality stays byte-exact under held upstream (must prove, not assume).
