# Independent scoped PRECODE map review — R2 + Root §16 (no new cycle)

Role: author-independent scoped reviewer, not author/operator/root.
Scope: root `astra-working-resolution.md` FULL §§15–16, `draft-repair-concrete-map-r2.md` + machine,
prior `independent-draft-basis-diagnosis-review.md` + `independent-real-draft-attempt-review.md` (+machines),
`draft-basis-failure-diagnosis.md/machine`, `draft-basis-integration-map.md`,
`draft-basis-scaling-integration-supplement.md/machine`.
Method: SOURCE/DATA readonly only (`read` + `grep` + stdlib `hashlib/json/pathlib` FILE bytes).
No code/fixtures/project imports/tests/runtime/profiling, no source/State/Git writes,
no network/subagents/reconstructGit. No new import cycle (no project import executed).
Preserve all prior raw/proposals/maps.

## Verdict

**GO_SCOPED_COMBINED_MAP**

R2 + Root §16 overriding literals together bound a scoped implementation:
existing-helper R→E correctness + normal PREARCH/ARCHITECTURE_ESTABLISHED multi-writer
invocation-local reuse, no new module/schema/family, no public verified-dict/cache,
no guard weakening, no hardcoded product constants. R2 presentation inaccuracies noted below
are overridden by Root and do NOT require an author restatement rewrite. No genuine
loadbearing gap blocks a bounded separate-copy implementation dispatch. Root dispatches
implementation only after this confirmation; no self-implementation here.

## 1. Owning factory — RAW3, runner-owned, no cycle (Root §16 + R2 §1 CLOSED as combined)

Verified actual responsibilities (readonly source reads):

- `survey_drafting_v2_base` top imports only `architecture, evidence, core, screening`;
  lazy `agent_mod` inside facade `:568`, `arch_base` inside content `:302`. No `runner` import
  (only `runner` dict-key strings). `run_drafting_synthesis_v2_interactive.py:17-21` imports
  `drafting, citation_refs, agent, core, low`. Factory in runner therefore introduces no
  `base→runner` cycle. R2 location `run_drafting_synthesis_v2_interactive.py private
  _run_owned_interactive_phase(repo_root: Path, state_path: Path, input_path: Path)->dict`
  + private `_build_drafting_run_phase(same RAW3)->dict` is RAW-only (three raw Paths,
  already absolute via `main:198`), no caller dict/flag/token/verified-cache/ContextVar/global.
- Combined contract (Root controls): owner holds `try/finally` in runner, builds private phase
  from RAW3 only, freezes cfg/input + LOW DATA + Draft extras BEFORE any full
  current-authority/semantic admission, runs complete initial predicates once, rechecks original
  pins before returning private phase, invalidates explicit phase-active flag on owner
  success/failure. No public API receives phase/cache. R2 wording “discard a dict” is
  superseded by Root flag literal; implementer follows flag, no rewrite needed.
- Fix independent of optimisation, same scope: `survey_drafting_v2_base.py:309-313`
  `derive_candidate_matrix_content(...,discovery_path=R,...)` → `effective_discovery` (E),
  `root_records/root_path=R` retained, guard `:1934-1941` unchanged. Live
  `run_selection_architecture:424` + `stage:950` already E; legacy `_load_drafting_basis:389-390`
  already E. Genuine standalone/preparation, LEGACY, detached historical/renewal keep defaults
  except this R→E argument wherever the pure helper is called. No LIVE/READY in any `_content`
  reader (signatures `(repo,paths…,expectations,root_records,root_path)` verified State-free).

## 2. Initial predicates — union, no extra first pass (combined CLOSED)

Actual union verified readonly:

- `_upstream:66-135`: `ARCHITECTURE_ESTABLISHED` + approved gate, `validate_agent_state:73`,
  `_dm022_require_ready:44→low.require_research_operation_ready:5188`,
  `_dm022_pinned_family:48→low.resolve_research_authority:94` (4 NamedRefs + live re-hash),
  canonical `candidate-matrix/selection/architecture/review` locations, matrix binds R4
  `evidence/views sha`, approval provenance `human_gate_provenance.architecture_review`.
- Facade `base:540-658`: strict State/canonical path, same `validate_agent_state:574`,
  `ARCHITECTURE_ESTABLISHED` + approved, exact State-selected Profile/approval/4-refs paths+sha,
  canonical source_root names, `machine_checkpoints evidence/materiality/completeness/selection/
  architecture==passed` + `checkpoint_provenance` dict shape, `expectations={issue_id,
  research_profile,canonical_state_path}`, `root_records=read_jsonl(R)/root_path=R`,
  historical `validate_discovery_set/expansion` via `_resolve_effective…:137-208`.
- Combined rule: union with redundant identical full passes consolidated. R2 order
  (`_upstream` then freeze then `validate_initial_once`) is overridden to Root order:
  freeze LOW+extras BEFORE semantic admission; `_upstream` must not perform an unbound first
  semantic pass followed by a newly chosen baseline. Implementer follows Root order.

## 3. Readset — LOW DATA + Draft extras, no walker/reseal (combined CLOSED)

- Reuse existing LOW `_SelectionReadSet:1128` DATA (`state/profile/checkpoint/4-artifacts/
  request/retention_plan/report/proof/decision/manifest/COPY/inventory/completion/DCP-SCP/
  profile/discovery/screening_refs`, `pins/dir_sets/own_epoch/is_prearch`) via
  `_capture_selection_read_set:1234` (`_pin_observed:1189`/`_pin_with_expected:1197`/
  `_require_no_symlink_ancestors:1160`, `_strict_parse`, no broad except, no generic recursion).
- Draft extras (R2 §2 explicit rel list, same helpers, no walker): input R2 `40708B` / R3
  `48299B`, `discovery-accepted→R+X-intake`, `attention→screening acceptance+package+batches/
  results`, 4-ref evidence/views/ledger/completeness + supplement/tasks/cards, matrix/selection/
  architecture/summary/attention, State-selected canonical approval + bound artifact paths,
  prompts/schemas/default cfg/owner code (runner + base, see §7) + authored input, Root/COPY/E/
  supplement Raw/tasks/cards/proofs + directory inventories (LOW `dir_sets` + explicit rels).
  No reseal: pins compared before each write/return.
- Honest tracking verified: canonical approval (`gates/architecture-approval.json` keys
  `approval_id/gate/decision/architecture_sha256/review_summary/attention_sha256/review_reference/
  reviewed_at/by`, NO `reviewed_repository_commit_sha/revision`) ≠ review record
  (`gates/reviews/architecture-r1.json` holds `reviewed_repository_commit_sha 2454`,
  `revision`, `regeneration_boundary`). R2 §2 parenthetical attribution of `2454/r1` to approval
  is superseded; implementer tracks approval FILE + optional present review record/index
  honestly, no new mandatory review-record presence rule. Do NOT claim COPY unconsumed when
  transitive `_verify_completion_full`/READY consumes it; R2 “drafting does NOT consume COPY”
  means drafting content does not take COPY as authority, while OwnEpoch COPY match stays in
  freshness — combined reading controls.
- No arbitrary `Path` walker, no swallowed dependency, no missing-field skip.

## 4. READY — expensive initial + once prepublish, cheap per-write (Root controls, R2 superseded)

Verified `require_research_operation_ready:5188-5240`: lstat guard + State/profile sha, then for
PREARCH same-record triplet → FULL completion verification (`EXACT receipt schema`,
COPY-derived recompute, retained-inventory 7-row bind, LIVE triplet + FULL adopted-graph,
seven_plan vs inventory vs lstat with legitimate-regeneration tolerance). Not “lstat+parse”.
R2 characterisation retained as freshness is overridden:

- Preserve full READY at initial admission + once before first publication, then original-pin
  comparison. Every actual write/outer-return preserves guard/completion-slot/State/source/HEAD/
  own-epoch + entire admitted readset + owned output identities via existing narrow
  guard/readset predicates (`_recheck_selection_read_set:2059` full pins+dir_sets+own-epoch pattern
  reduced to immutable captured facts + freshness; `_check_completion_slots_fresh:2124`
  lightweight seven-plan/inventory/expected_after), not entire graph 22×. If a required predicate
  cannot be reduced to captured facts + freshness, implementer returns gap rather than omits it.
- R2 retention of 22× full READY (`2×9+4`) is superseded; implementer follows Root cheap per-write.
  No numeric speedup promise. `890.121s` W34 wall-to-guard + `1200.107s` SP wall-to-TIMEOUT remain
  total-to-outcome, not per-function timing; no cache/timeout mandate.

## 5. Pure reuse — same algorithms, cross-package preserved (combined CLOSED)

- `_derive_package_from_phase(phase,pid)` + `_build_synthesis_from_phase(phase,pairs)` are private
  owner routes into shared extracted pure construction/validation. Public standalone APIs keep own
  full context. Preserve package/ref/attribution/result + synthesis/self-contained checks with same
  algorithms (`_derive_matrix_rows_content:183`, `_card_ref_index:888`, `_validate_refs:907`,
  `_validate_attribution:942`, `citation_refs.refs:45/ref_rows:8`, `core.json_bytes/write_bytes/
  sha256_file/sha256_object`, `validate_discovery_set/expansion`), including single final
  empty-placement cross-package case (`v2:43-84`, `_cross_package_reference_ids`,
  `_first_placed_package_id:459`, second `_base` call `:408`). Current W34 5/5 + SP 9/9 direct
  (observed set equality `spec==plan package_ids`, not hardcoded product constants) preserves path;
  empty path not exercised but preserved. No re-entry through public compound upstream in
  result/synthesis validation; extract common pure code, no second-algorithm copy. All written
  pairs verified at original expected bytes before synthesis reuse. No public verified-dict/flag/
  token, no ContextVar/global/epoch cache, no new module/schema/family.

## 6. Per-write guards — bytes/no-overwrite/alias/return/partial (combined CLOSED)

- Before writing retain original `exists()/is_symlink()` refuse (`interactive:217,224,230,244,248`)
  + logical path semantics + owned-target ancestry only (`draft/v2/packages/<pid>/draft-{package,
  result}.json`, `profile-synthesis-{in,out}.json`, `interactive-...-input.json`,
  `parent.mkdir(exist_ok)` via `core.write_json:150-152` indent2+`\n`), reject aliases/unsafe
  ancestors via `_require_no_symlink_ancestors` pattern for captured/output paths.
  Expected serialized bytes known before exclusive publication (`json_bytes` exact +
  `basis.{package/sha,prompt/sha,synthesis_input/sha}` binds `validate_draft_result:973-979` /
  `validate_synthesis_result:1166-1172`); compare owned files/readset before successful return.
  Partial failures keep prefix + refuse success (`seen!=pre+allowed→exit8`, TIMEOUT→preserve 14/0);
  no global CAS/resume. Small meaningful fixtures for regression, not 369/439/165-scale per test;
  real W34 13 + SP 21 + CURRENT/complete Direct409 delivery is separate final operational condition.

## 7. Callers Signatures + closure/digest — no new family, no schema edit (combined CLOSED)

Exact signatures verified readonly (no import):

- `_upstream(root: Path,state_path: Path)->dict[Path]:66`, `_dm022_require_ready:44`,
  `main()->int:192` (argv `--repo-root/--state/--input`, `resolve()` at `:198`).
- `base.derive_draft_package_from_accepted_state(...same+package_id: str):540` ←
  `v2.derive_draft_package_from_accepted_state:370` ← `interactive:215`;
  `_load_drafting_basis_content(...expectations,root_records,root_path)->dict:265` (fix `:310`);
  `arch.derive_candidate_matrix_content:155` ← `:310`; `_load_upstream_content:85` ← `:173` +
  `selection:611` + `stage:978`; `evidence._validate_screening_acceptance_content:1896` ← `:110`;
  `screening._resolve_effective_discovery_basis_content:1436` ← `base:168`/`evidence:1186/1931/2758`.
- `validate_draft_result:959` ← `interactive:221` + `base:1104/1265` + `handlers:439` +
  `weekly:720` + `longform:1159` + `renewal:1365/1442` + `stage:1683`;
  `build_synthesis_input:1076` ← `interactive:227` + `stage:1676`;
  `validate_synthesis_result:1147` ← `interactive:240` etc.;
  `validate_self_contained:748` ← `base:1098` + `handlers:428`;
  `citation_refs.refs:45` + `low.resolve_research_authority:2229` + `agent.validate_agent_state:919`
  + `low.require_research_operation_ready:5188`.
- Closure: G76 `37py+27schemas` (`_OLD_PY_30` incl `survey_drafting_v2*.py/architecture*/evidence/
  screening/completeness/citation`, `_FAMILY_PY_2`, `_NEW_PY_3`, `_NEW_DM022_MODULES_2`,
  route/staged/style/recipe + pipeline/quality) covers touched `survey_drafting_v2_base.py`
  (63592B). Changed runner `run_drafting_synthesis_v2_interactive.py` (15263B) is owner code
  outside G76 by design (control-root bound, pinned explicitly per LOW comment pattern);
  R2 vague “code” is closed by Root explicit “actual prompts/schemas/default cfg/owner code”
  pin — implementer pins runner + base FILE sha/bytes explicitly, no underspec carry-forward.
  Exact import/digest/closure/source-family deltas confirmed from actual source before final epoch;
  shipping changes only necessary existing runtime modules + focused tests. No schema/config/source-material
  edits merely because staging mentioned them; no permission granted.

## 8. Copies + tests (combined CLOSED)

- New author/test/continuation independent copies parent `004269`, preserve genuine `2454`
  Human approval/refs (`reviewed_repository_commit_sha 2454` in review record, branch reachability
  `weekly/2026-W34-v2-work` + `special/efficient-llm-2026-work` at `004269`, `retained-source/deaa`
  intact), original SP14 `2940925B` untouched (p1–p7 14 files, `seen12327`, inputs W34 R2 + SP R3,
  States/approvals `004269`), future copy-local exact-owned-unaccepted disposition only; root no
  rollback/repin/reapprove/cleanup/State-rollback/fake-REQUEST_CHANGES. Source-only child identity
  distinct from `2454` (75-file display) vs `004269` (11-path `2M9A` tree `0b45d1fd…`). Fresh CURRENT/
  complete Direct409 delivery + meaningful independent implementation review required, not R4.
- Tests: meaningful small fixtures true DERIVED R!=E (W34-like) vs DIRECT R==E (SP-like) both
  Profiles, public accepted-state vs State-free/historical paths, current (live session) +
  historical (`root_records/root_path=R` session root, not LIVE State) + pure
  (`sha256_object/FILE/dirname==digest/resolve()==`) + live (`validate_agent_state/require_ready/
  resolve_authority` once), multi-package→result→synthesis with shared real validators
  (`validate_selection/architecture/approval` + `validate_draft/result/synthesis/self_contained`,
  no PASS stubs), cross-package empty + direct shapes, late drift/root-foreign controls
  (wrong/swapped R/E, missing copy, digest mismatch, `expected!=session :1940`, approval/State/
  input/Raw/control-source/HEAD/guard/output-late, `HEAD` move must refuse, no write). Real both
  `13/21` + CURRENT/complete pack after implementation is end-to-end condition, not unit stub.

## 9. Non-loadbearing R2 presentation deltas (no rewrite required)

R2 freezes pins after `_upstream`, calls full READY “lstat+parse”, attributes `890/171s` to
unmeasured passes, conflates approval with review-record fields, omits explicit
selection/architecture checkpoint/result read domain. All superseded by §1–§8 Root literals above.
Implementer follows Root; author restatement not needed.

Preservation: all prior records unchanged. Tool: `read`/`grep` + stdlib FILE bytes only.

(End of file)
