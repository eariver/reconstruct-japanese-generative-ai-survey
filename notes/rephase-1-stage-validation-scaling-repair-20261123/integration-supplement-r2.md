# R2 supplement — corrected optimized sequence (MAP-ONLY, no code)

Supersedes `integration-map.md` §3 Step B (keep-first compound full) and §3 outer-return-unchanged per `astra-repair-resolution.md` §§1–4. Initial map remains scoped inventory only.

## 1. Optimized branch scope

PUBLIC `validate_stage(repo_root: Path, cfg: dict, state_path: Path, supplied: dict[str,Path], output_path: Path, recorded_at: datetime) -> Path` unchanged.
Only PREARCH `EVIDENCE_REVIEWED` + `SELECTION_COMPLETE` take the optimized branch. LEGACY and all other lifecycles keep original path byte-for-byte. Existing `_evidence_basis -> dict`, `_selection_basis -> dict`, `_validate_stage_semantics(...) -> None` keep default diagnostic semantics (guard-free where guard-free); optimized branch does NOT call old compound `_evidence_basis/_selection_basis` as an extra first pass. `_validate_stage_semantics` returns None — never upstream; held upstream comes only from `base._load_upstream_content(...) -> dict`.

## 2. Selected sequence

1. Family/stage from actual State + typed refs. Capture BEFORE semantics: LOW `low._capture_selection_read_set(repo_root, state_path) -> _SelectionReadSet` (DATA) + stage-owned extra pins (below). Same captured bytes parsed for traversal; strict ref/path/pin helpers; no random `path` recursion.
2. Original initial authority once: strict LIVE `agent.validate_agent_state`, entry READY/completion, Profile/current/typed `_prior_artifacts` full record proof (role-before-dedup, collisions, publication projection intact), same-record selection, actual `HEAD=core.repository_commit_sha`, `Contract8=core.contract_identity`. Original `screening.validate_package_basis` + `evidence.validate_evidence_package_basis` ONCE under unchanged `runtime_tool.current_stage_basis_override()` historical facade with exact accepted package/sibling binding. Active Screening via `screening.resolve_active_screening_acceptance(repo_root, state_path, impl) -> {path,acceptance,...}` (checkpoint-selected, State-bound) vs effective Discovery via `screening.resolve_effective_discovery_basis(repo_root, package_path, impl, accepted_root_path=root_discovery) -> {mode,path,root_path,root_records,...}` (DIRECT vs DERIVED_EXPANSION, bound to accepted Stage Discovery authority). Preserve both current + historical predicates; no shape-only substitute or weaker copy.
3. Shared CONTENT upstream ONCE with true R/E: `base._load_upstream_content(repo_root, profile_path, discovery_path, screening_path, evidence_path, views_path, ledger_path, completeness_path, expectations, root_records, root_path) -> dict{profile,discoveries,screening,evidence,views,ledger,completeness}` where `expectations={issue_id,research_profile,canonical_state_path}` from bound COPY-derived `derive_ordinary_root_effective_context` (true R), `effective` separate (never R-as-E). Then recheck FULL original dependency set before constructing phase.
4. Phase semantics via same existing cores: matrix via `base._derive_matrix_rows_content(repo_root, upstream, profile_path, completeness_path, ledger_path, evidence_path, views_path) -> dict` + `matrix==expected` else fail; Selection via `validate_selection(repo_root, selection, profile_path, matrix_path, completeness_path, ledger_path) -> list[str]`; Arch at SELECTION_COMPLETE via plan schema + `validate_architecture(...) -> list[str]` + `base._build_architecture_review_summary_with_upstream(repo_root, profile_path, discovery_path, screening_path, evidence_path, views_path, ledger_path, completeness_path, matrix_path, selection_path, architecture_path, upstream) -> dict` (held upstream only, P-only `_validate_candidate_matrix_against_upstream(...) -> list[str]` + shared `_summarize_review_contents`, no `implementation_sha`/`_load_upstream`) + `review==expected` + `review_attention.validate_attention`. Report keeps exact 12 fields, canonical names/current-path selection, payload equality.
5. Prepublish: normal READY + full pins + `cfg` deep-snapshot + HEAD unchanged. `cfg` arg semantics preserved; `copy.deepcopy(cfg)` frozen for phase, never replaced by freshly loaded default; actual consumed config/contract files bound via pinned bytes. Freeze `supplied/current/prior` maps (copy) so external mutation cannot change admitted inputs. Build `report.artifacts` from checked current bytes; later rehash compares to original expected pins.
6. Report return (new, not old guarantee): lexical no-follow check of `output_path` + parent BEFORE `resolve()` (alias refusal), `exists()` no-overwrite refusal, `core.write_json`, capture expected serialized bytes BEFORE write; AFTER write recheck full input/source/guard/own-epoch domain + exact expected report bytes BEFORE `return output_path`. Failure after write preserves owned output, refuses return; no cleanup/rollback/atomicity.

## 3. New owner helpers (stage file only)

```python
def _capture_stage_selection_pins(repo_root: Path, state_doc: dict, supplied: dict[str,Path], cfg_raw: bytes) -> tuple[tuple, ...]: ...
# DATA only: observed (label, abs, sha, len) + same-bytes parsed docs. Returns data. No validation.

def _build_stage_validated_phase(repo_root: Path, state_path: Path, state_doc: dict, cfg_frozen: dict, profile_path: Path, profile_doc: dict, current: dict[str,Path], prior: dict[str,Path], current_impl: str, read_set: _SelectionReadSet, stage_pins: tuple, upstream: dict, expectations: dict, root_records: list, root_path: Path) -> _StageValidatedPhase: ...
# Runs §2 steps 2–4 in order, rechecks, returns validated phase object (frozen cfg copy, pinned maps, upstream, matrix/selection/arch expectations). Owner-constructed inside validate_stage only. Returns data.

def _recheck_stage_validated_phase(repo_root: Path, phase: _StageValidatedPhase) -> None: ...
# Full pin recheck (all stage_pins + LOW recheck + slots + guard/State-triplet/HEAD/cfg-frozen/current-maps/report-target lexical) at prepublish and before return. Returns None.

def _validate_selection_complete_from_phase(repo_root: Path, phase: _StageValidatedPhase) -> None: ...
# Matrix/Selection/Arch/summary/attention via §2.4 shared cores only. Returns None (raises StageValidationError).
```

`_StageValidatedPhase` (new, stage-owned): frozen `cfg_deep`, `state_doc`, `profile_doc`, `supplied_frozen/current/prior` maps, `read_set` (LOW DATA ref, not copy), `stage_pins`, `upstream`, `expectations/root_records/root_path`, `current_impl`, `contract`, expected matrix/selection/arch/summary bytes. No LOW new code if extras fit here; LOW `_SelectionReadSet{state_abs/pin/doc, checkpoint_abs/pin/doc, profile_abs/pin/doc, source_root, expectations, pins, dir_sets, own_epoch, is_prearch}` stays DATA — extend only if a genuinely shared consumer dependency is missing (justify then).

## 4. Pin/ref enumeration (no arbitrary dict authority)

- Enum ONLY: `state.checkpoint_provenance` each key's `{path,sha256}` record + each record `artifacts[]` NamedRefs + DETERMINISTIC `reviews[].result` refs; publication `human_gate_provenance.publication_preview` approval kept SEPARATE (only non-optimized or non-EVIDENCE/SELECTION states; NEVER prior in EVIDENCE/SELECTION — State validator refuses Human prior there). No crawling of arbitrary `path` string fields.
- Supplied/current: `candidate-matrix/candidate-selection` (EVIDENCE) + `issue-architecture/architecture-review-summary/architecture-review-attention` (SELECTION) + prior Selection checkpoint/report + Matrix/Selection bytes at SELECTION_COMPLETE (LOW set alone insufficient). Supplied NAME=PATH lexical no-follow pinned pre-capture.
- Tool/config: stage `scripts/survey_stage_validation_v2.py` live bytes (control-root-only, not G76 row/pipeline76/closure70-73/DM022-7), `config/survey-production-v2.json` raw + actually consumed contract/schema/prompt files. Historical own-epoch objects distinct from live pins. Future child commit gives new body-hash identity; real init480 + cc1c/ae0 preserved.
- Report: lexical output check before resolve; expected serialized bytes known before write; full recheck before return.

## 5. Tests + scope + stop

Fixtures: actual `tests/test_prior_artifact_reader_repair_v2.py` full two routes (Weekly/Thematic PREARCH) as base pattern; negatives as observer wrappers around ORIGINAL validators (inject fault at first-write/late/return boundary, never stub PASS): body/task/card/View/Raw/Discovery/X/supplement, retained COPY/lineage, State/Selection-CP/report/proof/decision, cfg/current-code/HEAD, missing/extra/symlink, current-artifact + output-report drift. LEGACY + other-stage affected controls separate. Report timing/child-deadline enforcement is implementation/launcher review scope — stop here, not decided.
Scope: likely `scripts/survey_stage_validation_v2.py` + new focused test; LOW change only with missing-shared-dependency justification. New import edge `scripts.survey_architecture_v2_base` is explicit (stage currently imports `survey_architecture_v2` wrapper which owns `base as _base`; direct base import is new edge, allowed by closure map). No code before independent scoped confirmation. R2 ready for indep; no implementation claim.
