# Independent draft-basis diagnosis review — read-only (no impl/tests)

Role: author-independent reviewer, not author/operator/root.
Scope: `notes/rephase-1-drafting-synthesis-20261206/astra-working-resolution.md` FULL §§11–12,
`draft-basis-failure-diagnosis.md` + machine, `draft-basis-integration-map.md`,
`drafting-exec-W34-v2/` parent/plan/machine + `raw-drafting-W34-v2/` actual child outputs.
Method: docs-only + read-only source/data reads via `read` + stdlib `hashlib/json/pathlib`
FILE bytes only. No project imports/validator/writer/profiling reruns, no source/State/Git
writes, no network/subagents/reconstructGit, no new fixtures/tests. All prior proposals/
reviews/raw preserved; `Source` old paired capsule untouched.

## Verdict

**CONFIRMED_CODE_INTEGRATION_BUG — REPAIR_PRECODE_READY_BOUNDED_ON_EXISTING_HELPER**

- Invocation correct, data/authority correct (DERIVED R!=E accepted, DIRECT R==E accepted).
  Failure is caller integration defect in `survey_drafting_v2_base._load_drafting_basis_content`,
  not wrong input, material drift, timeout, or wrapper.
- Smallest fix is one-line existing-helper correction: pass already-validated `effective_discovery`
  (E) instead of original `discovery_path` (R) to `derive_candidate_matrix_content`,
  retaining `root_records/root_path` (R), original guards, live-helper E pattern.
  No new feature/module/schema/family, no guard weakening, no hand-repin/history-fake/
  public-bypass/acceptance-overwrite, no cache/timeout change.
- Map omissions below (§5) are documentation closure gaps, not code unknowns. They must be
  folded into the precode map before any Core change, but do not block precode-ready status.
  Root chooses coherent maintenance boundary before any code change; no implementation
  authorized in this unit.

## 1. Actual failure (saved evidence, no replay)

- Child: `python3 -m scripts.run_drafting_synthesis_v2_agent --repo-root <candidate-work>
  --state sources/2026-W34/production-state.json
  --input sources/2026-W34/execution/drafting-synthesis-w34-r2-20261206/w34-draft-input-r2.json`
- `000-top-child-exit.txt: 1`, `wall-sec: 890.121`, `timeout: 0`, `killed: 0`,
  PID/PGID `3306577`, `UTC-start 20261206T114925Z → UTC-end 20261206T120415Z`. Not timeout.
- `000-top-child-stderr.bin 4738B`: `run_drafting_synthesis_v2_interactive.py:215 →
  survey_drafting_v2.py:399 → survey_drafting_v2_base.py:662 →
  :310 → survey_architecture_v2_base.py:173 → :110 →
  survey_evidence_v2.py:1941 ValueError: Screening acceptance points at a different Discovery set`.
  `000-top-child-stdout.bin 0B`.
- Parent postcheck `failure.txt: seen != pre-set+13new (seen=12312 pre=12312 new=13)`, exit 8.
  Correct postcheck: 0 new outputs, not completed Draft. All 13 W34 canonical slots absent
  post-failure (reverified §3). States/Human approvals/HEAD unchanged. Raw preserved at
  `drafting-exec-W34-v2/raw-drafting-W34-v2/` (240 files), no retry/cleanup/report/advance.

Cost: `890.121s` is wall to guard failure, not per-function timing or timeout budget.
Do not mandate cache/repair/timeout increase without actual measured cost need. UNKNOWN retained.

## 2. Code is the cause — exact lines reverified read-only

Candidate-work `004269fb…` (FILE sha observed, matches plan/machine where pinned):

- `scripts/survey_drafting_v2_base.py 63592B 2fad4828…:303-305` computes
  `effective_discovery = _resolve_effective_screening_discovery_content(...)`;
  `:309 _ = effective_discovery` discards; `:310-313` passes original `discovery_path` (R)
  to `arch_base.derive_candidate_matrix_content`.
- `scripts/survey_architecture_v2_base.py 51050B b3cd4a95…:155-176` forwards that
  `discovery_path` to `_load_upstream_content:85-152`, which calls
  `evidence._validate_screening_acceptance_content(repo, screening_path, discovery_path, …)` at `:110`.
- `scripts/survey_evidence_v2.py 158943B 48742538…:1931-1941` resolves
  `expected_discovery = effective["path"]` via `screening_mod._resolve_effective_discovery_basis_content:1436-1483`
  (pure `validate_discovery_set` + `validate_discovery_expansion`, DIRECT vs DERIVED),
  then `session_discovery = (repo/discovery_path).resolve()`; raises if `expected != session`.
  W34 `E != R` → guaranteed raise. SP `E == R` → passes.
- Correct reference in same file: `:355-398 _load_drafting_basis` (impl-SHA legacy) uses
  `_resolve_effective_screening_discovery(...)` return (E) at `:389-390` for
  `validate_candidate_matrix`. Content version diverged; legacy proves intended semantics.
- Live helpers already E (no change): `run_selection_architecture_v2_interactive.py:424`
  `discovery_path = effective["path"]`; `survey_stage_validation_v2.py:950` same;
  both → `_load_upstream_content`. Stage is true R+E ordering reference.

Preserve after fix: `root_records/root_path` (R, from `discovery_path` via `screening.read_jsonl`
in `derive_draft_package_from_accepted_state:655-658` / renewal pinned bytes) for session-root
validation + `validate_discovery_expansion` accounting; `discovery_path` param still validated
as Root-or-Effective in `_resolve_effective…:189-207`; evidence guard `:1934-1941` unchanged.

## 3. Data/authority/invocation correct — no drift (mechanical, FILE bytes only)

Distinguish FILE sha (file bytes) vs content digest (`result_set_sha256` = `sha256_object`,
dirname == digest) vs path identity (`resolve()` equality). Observed equality only, no baseline recert.

- W34 R: `sources/2026-W34/discovery/discovery-v2.jsonl` `963155B e176326f… 369 lines`
  == acceptance `discovery-accepted-v2.json:discovery_sha256/record_count 369`.
- W34 E: `sources/2026-W34/screening/input/event-discovery-v2.jsonl` `1335444B 0a23be47… 439 lines`
  == package `basis.discovery_sha256`, acceptance `record_count 439`.
  R!=E path/FILE, `r_eq_e false`, `DERIVED_EXPANSION 369→439` (dynamic via
  `validate_discovery_expansion`, not package `mode` field). Legitimate accepted DERIVED authority.
- SP R==E: `sources/SP-efficient-llm-2026/discovery/discovery-v2.jsonl` `173299B 7074cef2… 165 lines`
  == both acceptance `discovery_sha256` and package `basis.discovery_sha256`,
  acceptance `record_count 165`. Same actual path/bytes. `DIRECT`. Static control:
  same function with SP data would satisfy `expected==session` guard; no blanket fail claim.
  No SP writer ran; SP draft dir absent (§4).
- Screening acceptances: W34 `…/e193ad05…/screening-accepted.json 543880B b9d963d8…`,
  dirname == `result_set_sha256 e193ad05…`, `package_sha256 b992151c…` file-matches
  `package.json`; SP `…/9b979629…/screening-accepted.json 69226B 6ff524b0…`,
  dirname == `result_set_sha256`, `package_sha256 b094baca…` file-matches.
  `basis.discovery_path` binds E path in each case (W34 event-discovery, SP discovery).
- Invocation: wrapper `995B 9f889b9…` + interactive `15263B ad6cdea7…`, no bare legacy;
  runtime input `40708B 41c1dd94…` packet == live; execution HEAD `004269fb…`/parent `2454e54…`/
  tree `0b45d1fd…`, source retention `deaa75b0…` == manifest `source_identity.author_head`,
  manifest `188236B 2d340788…`; States `W34 5084B e3fe8037…` / `SP 5227B 12f404a7…`
  approved `stage:drafting-synthesis` unchanged. `_upstream` canonically supplies R; callee must
  resolve E internally (doc: “Drafting callers canonically supply the root … re-derivation
  requires the effective”). Passing R is correct invocation.

## 4. Scope preserved — 13 absences/States/approvals/source776/input

- All 13 `allowed_new_outputs` (5 package/result pairs + synthesis pair + archive) absent
  post-failure; `seen 12312` == `pre 12312`. No State/approval/source/ref change.
- W34 live input `40708B 41c1dd94…` packet == live, unchanged. Root W34 input still 40k scope.
- SP: packet `sp-draft-input-proposal-r2.json 48302B`, `r1 48111B`, `r3 48299B 4ffea597…`;
  live `sources/SP-efficient-llm-2026/execution/drafting-synthesis-sp-r3-20261206/sp-draft-input-r3.json
  48299B 4ffea597…` packet == live. SP `draft/` absent (no SP outputs). Live input copy is
  authorized preparation DATA, not live output write. No broad full-tree inventory performed;
  SP input prep may later be authorized but current live-output count is 0.
- Approvals: `sources/2026-W34/gates/architecture-approval.json 674B`,
  `sources/SP-…/gates/architecture-approval.json 700B`, reviewed `2454→result 004269` retained.
  Source776/manifest retained. No Human approval replay, no State repin.

## 5. Caller map — smallest fix vs new feature; concrete omissions in existing map

Existing `draft-basis-integration-map.md` correctly identifies bug site, R/E ordering,
guard ownership, and one-line E-for-R candidate. Independent caller sweep (grep, no import)
confirms no second R→E integration bug, but the map omits the following concrete bindings
that a bounded precode map must add (not a generic review cycle):

1. **Preparation vs accepted-state entry.** Map cites legacy `:389` as correct but does not list
   `survey_drafting_v2.py:297 _load_drafting_basis` + `survey_drafting_v2_base.py:444-465
   derive_draft_package` (preparation path, legacy E) vs `survey_drafting_v2_base.py:662 +
   survey_drafting_v2.py:399/408 accepted-state facade` (buggy content path).
   Precode must state: preparation callers unaffected; only accepted-state facade needs E fix.
2. **Cross-package synthesis double-facade.** `survey_drafting_v2.py:398-413`: direct packages
   single `_base` call; cross-package synthesis re-derives via `_base` for first pid then
   projects SUPPORTING inputs from already-validated authorities. Single fix covers both,
   but affected tests must include both direct and cross-package shapes; map lists forward
   only as “direct + cross-package via first pid” without the two-call binding.
3. **Downstream pure validators omitted.** `survey_handlers_v2.py:439`,
   `run_semantic_publication_v2_interactive_base.py:181`,
   `survey_weekly_derivation_v2.py:720` + `_records_from_authorities_content:346`
   (takes already-validated matrix/ledger/discovery, no R/E resolution),
   `survey_longform_derivation_v2.py:1159`, `survey_versioned_renewal_source_v2.py:1365/1442`,
   `survey_stage_validation_v2.py:1676 build_synthesis_input`,
   `survey_drafting_v2_base.py:959 validate_draft_result / :1076 build_synthesis_input`.
   All pure/no-Discovery-path, unaffected — must be explicitly closed, not lumped as “pure”.
4. **Screening acceptance content validators as E-pattern reference.** Map lists only evidence
   guard `:1934-1941` as oracle. Must also pin `survey_screening_v2.py:1436-1483`
   (`_resolve_effective…_content`, DIRECT vs DERIVED_EXPANSION via `validate_discovery_expansion`),
   `survey_evidence_v2.py:1179` + `:2746` + `survey_research_authority_v2.py:2700`
   (all correctly take `root_records/root_path`, resolve E internally). This is the pattern
   the fix aligns to; omitting them leaves the “already E” claim unclosed.
5. **Renewal ordering + pinned-root detail.** `survey_versioned_renewal_source_v2.py:1160-1169`
   `disc_jsonl_path` + `root_records` come from FD-bound pinned discovery-acceptance bytes
   (no `screening.read_jsonl` re-read); `:1192` evidence package basis then `:1306` drafting
   basis (same buggy content call, `disc_jsonl_path` as both discovery+root). Map says
   “benefits from same fix” but omits ordering (W34 DERIVED renewal would fail at `:1306`,
   not earlier) and that post-fix renewal root stays pinned R while discovery becomes E.
6. **Source-proof independence.** Map “Refresh (exact bindings/closure/source-proof…)” conflates.
   Source proof (manifest `2d340788…`, `author_head deaa`, execution `004269/2454/0b45`,
   `CURRENT_PROOF_VALID`/drift-refusal) is independent of Discovery R/E and needs no refresh;
   only exact bindings/closure/facade forwards + renewal `disc_jsonl_path` binding need re-proof.
   Precode must split these.

No new feature/schema selected. Fix stays in existing helper
`_load_drafting_basis_content:309-313` + exact binding/closure refresh of its two facade
forwards (`survey_drafting_v2_base.py:662`, `survey_drafting_v2.py:399/408`), interactive
`_upstream:215` pin, and renewal `:1306` binding. No signature change; evidence/arch/screening/
stage/selection validators, `validate_draft_result`/synthesis/archive semantics, source776/deaa,
States, 13/21-slot contracts, 1200s owned supervision unchanged.

## 6. Meaningful affected tests (for future fix unit, not now)

- True DERIVED R!=E PREARCH (W34-like 369→439) + ordinary DIRECT R==E (SP-like 165) in same run;
  live session files + historical own-epoch COPY + pure `sha256_object`/FILE/content-addressed checks.
- Meaningful negatives (must refuse, no write): wrong R, wrong E, swapped R/E, missing package copy,
  digest mismatch, foreign-path guard (`expected != session` at `:1940-1941` must raise, not weaken).
- Current/historical/State-free/live: live session vs `root_records/root_path` (R history session root,
  not LIVE State) vs own-epoch COPY; no `verify_state_basis`/`implementation_sha` in content path;
  `root_records/root_path` preserved R after fix.
- Real Human approvals preserved (`reviewed 2454 → result 004269`), no approval replay; source epoch
  `deaa` retained; new code epoch compatibility actual checks later on explicitly selected
  continuation copy only.
- Real W34 normal resume on same 13 absent slots with new exclusive real raw, 1200s owned
  TERM5/KILL/wait/reap; SP dispatch only after common-path understanding is recorded
  (SP DIRECT static pass does not prove later stages compatible).
- No cache/timeout mandate: `890.121s` wall-to-failure is not function timing; no numeric finish promise.

## 7. Minimal next

Root + independent scoped confirmation of this diagnosis and the one-line E-for-R map (with §5
closures) before any shared-Core change; then bounded fix + affected tests + fresh DATA preflight
with SAME parent preflight function + single W34 real retry, SP dispatch only after recorded
common-path decision. No implementation, no SP writer, no W34 replay in parallel in this unit.
Stop at Commit Point.

Preservation: all prior proposals/reviews/raw untouched. Tool: `read` + stdlib
`hashlib/json/pathlib` read-only + `grep` read-only; no `apply_patch`; used `write` for these
2 new packet files only.

(End of file)
