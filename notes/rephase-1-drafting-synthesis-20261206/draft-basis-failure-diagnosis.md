# Draft basis failure diagnosis — W34-v2 read-only (no impl/test/retry)

Scope: `notes/rephase-1-drafting-synthesis-20261206/astra-working-resolution.md` §11 bounded General read-only. No project imports / API / validator / writer / profiling reruns, no source/State/Git writes, no network/subagents/tests/new fixtures. Old proposals/reviews/raw preserved; `Source` old paired capsule unchanged.

Read: working-resolution FULL (esp §11), `drafting-exec-W34-v2/parent_drafting_w34.py` (29999B), `plan-W34-draft-v2.json` (12063B), `machine-W34-draft-v2.json`, `raw-drafting-W34-v2/` (240 files), candidate source at `004269fbf09510942c0c510ed467c3af1b6651d8` read-only, approval control `outputs/rephase-1-architecture-approval-assessment.md` + retention packet.

## 1. Actual failure (saved evidence, not replay)

- Child: `python3 -m scripts.run_drafting_synthesis_v2_agent --repo-root <candidate-work> --state sources/2026-W34/production-state.json --input sources/2026-W34/execution/drafting-synthesis-w34-r2-20261206/w34-draft-input-r2.json`
- `000-top-child-exit.txt: 1`, `wall-sec: 890.121`, `timeout: 0`, `killed: 0`, PID/PGID `3306577`, `UTC-start 20261206T114925Z → UTC-end 20261206T120415Z`. Not timeout.
- `000-top-child-stderr.bin 4738B`: `run_drafting_synthesis_v2_interactive.py:215 → survey_drafting_v2.py:399 → survey_drafting_v2_base.py:662 → :310 → survey_architecture_v2_base.py:173 → :110 → survey_evidence_v2.py:1941 ValueError: Screening acceptance points at a different Discovery set`.
- `000-top-child-stdout.bin 0B`. Parent postcheck then `failure.txt: seen != pre-set+13new (seen=12312 pre=12312 new=13)` exit 8. Correct postcheck: 0 new outputs, not completed Draft. All 13 canonical W34 slots absent post-failure (verified §4). States/HEAD unchanged.
- Normal module agent wrapper was correct. No wrapper bug. Raw preserved at `drafting-exec-W34-v2/raw-drafting-W34-v2/`, no cleanup/retry/report/advance.

## 2. Invocation was correct (not cause)

- Wrapper: `scripts/run_drafting_synthesis_v2_agent.py 995B 9f889b97…` → `runpy` interactive `15263B ad6cdea7…` (pins match plan `entry_behavior`). No bare legacy dispatcher.
- Runtime input: `sources/2026-W34/execution/drafting-synthesis-w34-r2-20261206/w34-draft-input-r2.json 40708B 41c1dd94…` == packet `w34-draft-input-proposal-r2.json` same hash. Independent `READY_FOR_NORMAL_WRITER` bounded proposal only.
- Execution identity: HEAD `004269fb…`, parent `2454e54…`, tree `0b45d1fd…`, source retention `deaa75b0…` == manifest `source_identity.author_head`, manifest `2d340788…/188236B`. Source776 unchanged. Both States approved/`stage:drafting-synthesis` (`W34 e3fe8037…/5084B`, `SP 12f404a7…/5227B`) unchanged.
- `_upstream` contract: Drafting callers canonically supply Root Discovery path; callee must resolve Effective internally (`survey_drafting_v2_base._resolve_effective_screening_discovery` doc: “Drafting callers canonically supply the root Discovery path, while Candidate Matrix re-derivation requires the effective path”). Passing Root is correct invocation.

## 3. Data was correct (not drift) — actual R/E from saved records + stdlib FILE hash

Method: stdlib `hashlib.sha256` file bytes only, no project import. Distinguish: FILE sha (file bytes) vs content digest (`result_set_sha256` = `sha256_object({package_sha256,batches,decisions})`, dirname == digest) vs path identity (`Path.resolve()` equality). No baseline re-certification; observed equality only.

Active PREARCH refs (State `checkpoint_provenance.evidence/materiality/completeness`): W34 `sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/checkpoint/record.json 73ab28ea…`, SP `…/sp-repaired-20261112-r2/checkpoint/record.json 2a528ed5…`. Retain original `init 48082356…`, own-epoch histories, normal approval `reviewed 2454 → result 004269`. Four refs file-match matrix basis (W34 evidence `eef77479…`, views `3727485a…`, ledger `066230f4…`, completeness `d869027a…`; SP `7f04e9ad…`/`45d60f9f…`/`5cf81f8f…`/`b4378609…`).

| | W34 | SP |
|---|---|---|
| Root R (via `discovery/discovery-accepted-v2.json:discovery_path`) | `sources/2026-W34/discovery/discovery-v2.jsonl` FILE `e176326f…/963155B/369 lines` == acceptance `discovery_sha256`, `record_count 369` | `sources/SP-efficient-llm-2026/discovery/discovery-v2.jsonl` FILE `7074cef2…/173299B/165 lines` == acceptance `discovery_sha256`, `record_count 165` |
| Effective E (via screening `package.json:basis.discovery_path`) | `sources/2026-W34/screening/input/event-discovery-v2.jsonl` FILE `0a23be47…/1335444B/439 lines` == basis `discovery_sha256` | `sources/SP-efficient-llm-2026/discovery/discovery-v2.jsonl` FILE `7074cef2…` same as R |
| R==E path? / FILE? | No / No | Yes / Yes |
| Screening acceptance `record_count` | `439` == E lines, != R | `165` == both |
| Mode | `DERIVED_EXPANSION` (369→439) | `DIRECT` |
| Screening acceptance identity | `sources/2026-W34/screening/v2/accepted/e193ad05…/screening-accepted.json` FILE `b9d963d8…`, dirname==`result_set_sha256 e193ad05…`, `package_sha256 b992151c…` file-match | `sources/SP-…/screening/v2/accepted/9b979629…/screening-accepted.json` FILE `6ff524b0…`, dirname==`result_set_sha256`, `package_sha256 b094baca…` file-match |

W34 R≠E is expected DERIVED authority, not drift. SP R==E is expected DIRECT.

## 4. Code is the cause — discarded validated E, passed original R

Source at `004269` candidate-work (FILE sha observed, matches plan where pinned):

- `scripts/survey_drafting_v2_base.py 63592B 2fad4828…:303-305` computes `effective_discovery = _resolve_effective_screening_discovery_content(...)`; `:309 _ = effective_discovery` discards; `:310-313` passes original `discovery_path` (R) to `arch_base.derive_candidate_matrix_content`.
- `scripts/survey_architecture_v2_base.py 51050B b3cd4a95…:155-176` forwards that `discovery_path` to `_load_upstream_content:110`, which calls `evidence._validate_screening_acceptance_content(repo, screening_path, discovery_path, …)`.
- `scripts/survey_evidence_v2.py 158943B 48742538…:1931-1941` resolves `expected_discovery = effective["path"]` (E) via `screening_mod._resolve_effective_discovery_basis_content`, then `session_discovery = (repo/discovery_path).resolve()`; raises `different Discovery set` if `expected != session`. On W34 `E != R` → guaranteed raise. On SP `E == R` → passes.
- Correct reference: same file `:355-398 _load_drafting_basis` (impl-SHA legacy) uses `_resolve_effective_screening_discovery(...)` return (E) for `validate_candidate_matrix`, not R. Content version diverged.

Conclusion: **invocation correct, data correct (DERIVED R≠E), code integration bug**. Not material drift, not wrong input, not timeout, not wrapper.

## 5. SP applicability

Same function, different data shape. SP `R==E` (DIRECT, same FILE `7074cef2…`) would satisfy `expected==session` guard; no blanket fail claim. But SP writer never ran; SP r2 `READY_FOR_NORMAL_WRITER` is proposal DATA only. No SP live operation authorized here; decision after fix (§7). Do not auto-run SP.

## 6. Smallest repair candidate (no implementation yet)

Change only `survey_drafting_v2_base._load_drafting_basis_content:309-313` to pass already-validated `effective_discovery` (E) instead of original `discovery_path` (R) to `derive_candidate_matrix_content`, keeping:

- `root_records` + `root_path` (R, from `discovery_path` via `screening.read_jsonl` in `derive_draft_package_from_accepted_state:655-658`) unchanged for session-root validation;
- `discovery_path` param still validated as Root-or-Effective in `_resolve_effective…:189-207`;
- Evidence guard `:1934-1941` unchanged (no weakening, no hand-repin, no historical fake, no public bypass, no acceptance overwrite);
- `R root_records/root_path` preserved for `validate_discovery_expansion` accounting.

This aligns content path with legacy `_load_drafting_basis:389-390` (already uses E). No other file change selected. Full caller map in `draft-basis-integration-map.md`.

Related callers:

- Needs exact binding/closure refresh after fix: `derive_draft_package_from_accepted_state` (same file `:662`), `survey_drafting_v2.derive_draft_package_from_accepted_state` (forward, `:399/:408`), interactive `_upstream→main:215`, renewal `survey_versioned_renewal_source_v2.py:1306` (same buggy content call with `disc_jsonl_path` as both discovery+root). No signature change; re-proof via affected tests only.
- Unchanged assumptions (already pass E, no refresh): `run_selection_architecture_v2_interactive.py:424 discovery_path = effective["path"]`, `survey_stage_validation_v2.py:950 discovery_path = effective["path"]`, screening content validators, `validate_draft_result`/`build_synthesis_input` (pure, no Discovery path), reader weekly/longform derivation (uses validated packages, not basis loader).

## 7. Proof-test requirements (for future fix unit, not now)

- Actual different-R/E DERIVED PREARCH (W34-like 369→439) both profiles + ordinary `R==E` DIRECT (SP-like) in same run; current-history/live/pure source forms: live session files + historical own-epoch COPY + pure `sha256_object`/FILE/content-addressed checks; meaningful negatives (wrong R, wrong E, swapped R/E, missing package copy, digest mismatch must refuse, no write).
- Preserve existing real Human approval (`reviewed 2454 → result 004269`), no approval replay; source epoch transition `deaa` retained; real W34 normal resume on same 13 absent slots with new exclusive real raw, 1200s owned TERM5/KILL/reap.
- No cache/repair without measured need. Runtime cost UNKNOWN: `890.121s` is wall to guard failure, not per-function timing or timeout budget. No numeric finish promise.

## 8. Minimal next selected decision

Root + independent scoped confirmation of this diagnosis and the one-line E-for-R map before any shared-Core change; then bounded fix + affected tests + fresh DATA preflight + single W34 real retry, SP dispatch only after common-path understanding is recorded. No implementation authorization in this unit. Stop at Commit Point.

Preservation: all prior proposals/reviews/raw untouched; `Source` old paired capsule unchanged. Tool: stdlib `hashlib`/`json`/`pathlib` read-only + read-only Git (`--git-dir` explicit, `GIT_NO_LAZY_FETCH=1`, `OPTIONAL_LOCKS=0`, no reconstruct Git). No `apply_patch` needed; used `write` for 3 new packet files only.
