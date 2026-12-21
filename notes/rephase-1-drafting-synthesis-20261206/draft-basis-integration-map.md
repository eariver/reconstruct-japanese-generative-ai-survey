# Draft basis integration map — actual R/E callers (short, no generic B2/B4)

Scope: same bounded read-only as `draft-basis-failure-diagnosis.md`. Paths are repo-relative under candidate-work `004269fb…` unless noted; hashes are FILE sha via stdlib (not baseline re-cert). See diagnosis machine for full R/E pins.

## 1. True R+E ordering (W34 DERIVED; SP DIRECT same shape, R==E)

1. `_upstream` (`scripts/run_drafting_synthesis_v2_interactive.py:66-…`): loads State (must be `ARCHITECTURE_ESTABLISHED` approved), `validate_agent_state`, `require_research_operation_ready`, `_dm022_pinned_family==PREARCH` → resolves 4 refs via `resolve_research_authority`. Returns `discovery=R` (via `discovery/discovery-accepted-v2.json:discovery_path`), `screening` (via `architecture-review-attention-v2.json:basis.screening_acceptance_path`), `evidence/views/ledger/completeness` (via 4 refs), `matrix/selection/architecture/review/approval` (canonical `source_root` names).
2. `derive_draft_package_from_accepted_state` (accepted-authority facade, State-path threading, no State SHA): `survey_drafting_v2.py:370-404` → `survey_drafting_v2_base.py:540-666`. Validates State/Profile/approval/4 refs/canonical locations, builds `expectations={issue_id,research_profile,canonical_state_path}`, `root_records=read_jsonl(discovery R)`, `root_path=R`.
3. `_load_drafting_basis_content:265-352` (content Layer-A): validates contracts/Profile/matrix/selection/plan/review/approval; calls `_resolve_effective_screening_discovery_content:137-208` → validates caller R is `trusted_root` or `trusted_effective`, returns `E` (W34 `event-discovery…`, SP same as R). **Bug: `:309` discards E, `:310-313` passes R to matrix derivation.**
4. `derive_candidate_matrix_content:155-180` → `_load_upstream_content:85-152` (content Layer-A): calls `evidence._validate_screening_acceptance_content:1896-1953` with received `discovery_path`. That guard resolves `expected=E` via `screening_mod._resolve_effective_discovery_basis_content:1436-1483` (pure `validate_discovery_set` + `validate_discovery_expansion`, DIRECT vs DERIVED), then `resolve()==` check `:1934-1941`. W34 `R≠E` → raise; SP `R==E` → pass. Then evidence/views/ledger/completeness content validators, then pure matrix rows.
5. On success only: per-package `evidence_inputs` binding, `derive_draft_package` pure, `validate_draft_result`, synthesis `build_synthesis_input`/`validate_synthesis_result`, archive `interactive-drafting-synthesis-input.json` (parsed-equal, not pretty-byte-equal). Writer refuses existing artifacts, never advances State.

Guard/predicate ownership: Screening package basis + effective resolution owned by `survey_screening_v2` content (`_validate_screening_package_basis_content`, `_resolve_effective…`, `_check_batches_and_digest`); Screening acceptance effective check owned by `survey_evidence_v2._validate_screening_acceptance_content` (requires E path explicitly); upstream assembly owned by `survey_architecture_v2_base`; drafting basis owned by `survey_drafting_v2_base`; State/Profile/4-ref/canonical-path predicates owned by accepted-state facade (`validate_agent_state`, `resolve_active_research_four_refs`, exact 4 NamedRefs). Current-vs-history: live session files (current) + `root_records/root_path` from R (history session root, not LIVE State) + own-epoch COPY context for PREARCH; no `verify_state_basis`/`implementation_sha` in content path (§11.3). Public signatures: `_upstream()->dict[Path]`, facade `(repo,state,profile,discovery=R,screening,evidence,views,ledger,completeness,matrix,selection,architecture,review,approval,pid)`, content `(repo,…,expectations,root_records,root_path)`, evidence guard `(repo,screening_path,discovery_path=E,expectations,root_records,root_path)`. Oracles: FILE sha (`sha256_file`), content digest (`sha256_object`/`result_set_sha256`, dirname==digest), path identity (`resolve()` equality), `read_jsonl` + `validate_discovery_set/expansion`. Write/return partial: writer writes only 13 outputs + owned dirs (5 package/result pairs + synthesis in/out + archive); States/refs/source/config unchanged; HEAD stable; returns upstream dict + package/result JSON, never State mutation.

## 2. All direct/transitive callers of affected content/live helper

| Caller | File | Passes | Status |
|---|---|---|---|
| `run_drafting_synthesis_v2_interactive.main:215` | `scripts/run_drafting_synthesis_v2_interactive.py 15263B ad6cdea7…` | `up[discovery]=R`, `up[screening]` | Correct (facade expects R); fails downstream only on W34 |
| `survey_drafting_v2.derive_draft_package_from_accepted_state:399/408` | `scripts/survey_drafting_v2.py 26740B 4f332258…` | forwards R through (direct + cross-package synthesis via first pid) | Correct forward; affected transitively |
| `survey_drafting_v2_base.derive_draft_package_from_accepted_state:662` | `scripts/survey_drafting_v2_base.py 63592B 2fad4828…` | calls `_load_drafting_basis_content` with R | Correct; callee bug inside |
| `survey_drafting_v2_base._load_drafting_basis_content:310` **BUG** | same | passes R instead of validated E to `derive_candidate_matrix_content` | **Fix here: pass E** |
| `survey_architecture_v2_base.derive_candidate_matrix_content:173` | `scripts/survey_architecture_v2_base.py 51050B b3cd4a95…` | forwards received path to `_load_upstream_content` | No change (caller fix suffices) |
| `survey_architecture_v2_base._load_upstream_content:110` | same | calls `evidence._validate…(discovery_path)` | No change (guard stays, requires E) |
| `survey_evidence_v2._validate_screening_acceptance_content:1931-1941` | `scripts/survey_evidence_v2.py 158943B 48742538…` | requires `session==expected(E)` | No weakening; oracle stays |
| `survey_versioned_renewal_source_v2.py:1306 draft_basis` | `144597B b139f493…` | passes `disc_jsonl_path(R)` as both discovery+root to same buggy content | Benefits from same one-line fix; no separate change |
| `run_selection_architecture_v2_interactive.py:424/611` | `50865B b16c4759…` | `discovery_path=effective["path"](E)` → `_load_upstream_content` | Already correct; unchanged |
| `survey_stage_validation_v2.py:950/978` | `111759B c4176599…` | `discovery_path=effective["path"](E)` → `_load_upstream_content` | Already correct; true R+E ordering reference; unchanged |
| `survey_drafting_v2_base._load_drafting_basis:389` (legacy impl-SHA) | same base file | passes `E` to `validate_candidate_matrix` | Already correct; proves intended semantics |
| Reader `validate_draft_result`/`build_synthesis_input`, weekly/longform derivation | `survey_drafting_v2*.py`, `survey_weekly/longform_derivation_v2.py` | pure, no Discovery path | Unaffected; no refresh |

Package kind: W34 screening package `DIRECT-or-DERIVED` resolver returns `DERIVED_EXPANSION`; SP returns `DIRECT`. Direct callers above are package/result/synthesis writers; transitive are stage validation, selection/architecture, renewal source, reader surface.

## 3. Refresh vs unchanged after one-line E fix

- Refresh (exact bindings/closure/source-proof, no logic change): fixed `_load_drafting_basis_content` + its two facade forwards + interactive `_upstream` pins + renewal `disc_jsonl_path` binding; affected tests must re-prove R≠E DERIVED + R==E DIRECT, history/COPY, negatives.
- Unchanged: evidence/arch/screening validators, stage/selection callers (already E), `validate_draft_result`/synthesis/archive semantics, source776/`deaa`, States, 13-slot contract, 1200s owned supervision.

No generic precode cycle, no cache, cost UNKNOWN.
