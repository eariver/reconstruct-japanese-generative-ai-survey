# Durable review authority plan — Architecture Human-review (bounded)

2026-12-03. Bounded source-analysis/plan only. No Git/runtime/import/test/network/ref/config/commit/State/source mutation/subagents. Read fixed source/docs/Profile + saved raw only. This file + machine are NEW; no old bound-doc edits. Tool disclosure: `apply_patch` is not available in this environment; used `write` for 2 new files only, no existing edits, no scratch. Root reviews before independent final; no execution, no approval request, no next unit.

Controls: this packet `README.md`, `astra-working-resolution.md` FULL esp. §3, prior root closeout `../rephase-1-stage-validation-scaling-repair-20261123/astra-closeout-resolution.md` §6 (with `architecture-terminal-status-ja.md`).

## 0. Source epoch (do not misstate)

- Selected real instance: `.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work`, source `deaa75b0e10189334eb30583b5fcc3878ff3b701` (parent e59, tree 7aa). Prior corrigendum d591 binds ancestry; f591 metadata is wrong and preserved as history.
- `deaa` is the source epoch that reached `ARCHITECTURE_ESTABLISHED / ARCHITECTURE_REVIEW / HUMAN_GATE_REACHED` (both pending/null). It is NOT a terminal data snapshot.
- 14 products (7+7) were produced on d591 Nov16 and carried unchanged. Dec02 advances changed only States/checkpoints (exactly six allowed top-level State keys, captured before bytes). Do NOT say products were newly generated Dec02. Profiles/Contract8/research unchanged. See closeout §4 + status supplement §§1–2.

## 1. Verified durable predicates (direct route)

All refs are fixed deaa worktree source, read-only.

- `_state_context` (`scripts/survey_human_gate_v2.py:83-96`): loads State, calls `agent.verify_agent_state_basis`, resolves Profile `state["profile"]["path"]`, derives `source_root` from `profile["paths"]["source_root"]`, refuses unless `state_path` is the canonical Production State path. Canonical-path + profile/state/contract identity enforced before any Gate logic.
- Gate config (`config/survey-production-v2.json:228-241,403-415`): `gate_at_state.ARCHITECTURE_ESTABLISHED=ARCHITECTURE_REVIEW`; `gate_inputs.ARCHITECTURE_REVIEW` = exactly 3 rows (`issue-architecture` / `architecture-review-summary` / `architecture-review-attention` with `{source_root}` templates); `state_authority` binds `production-state.json`, `production-profile.json`, `architecture_approval_path=gates/architecture-approval.json`, `human_review_dir=gates/reviews`.
- `_reviewed_artifacts` (`survey_human_gate_v2.py:293-361`): State-aware resolver `resolve_gate_path` (`:265-275` via `survey_publication_set_v2.resolve_stage_artifact_path`) per Gate input; for ARCHITECTURE returns exactly 3 named authorities. Machine-minimum durable surface = 1 State + 3 Gate artifacts = 4 file byte-equalities. `PUBLICATION_PREVIEW` additionally binds Candidate-bound PDF (`:332-360`); not required for Architecture.
- `_validate_gate_pending` (`:454-458`) + `_current_pending_gate` (`:461-506`): requires `lifecycle_state=ARCHITECTURE_ESTABLISHED`, `human_gates.architecture_review=pending`, `human_gate_provenance.architecture_review=null`, `terminal_reason=HUMAN_GATE_REACHED`. Both terminal States satisfy this shape (`sources/2026-W34/production-state.json:6,25-35`; `sources/SP-efficient-llm-2026/production-state.json:6,25-35`). Pending/null is correct pre-review state, not a defect.
- `_require_review_commit` (`:528-539`): `git cat-file -e <sha>^{commit}` must exist.
- `_work_branch_ref` (`:554-576`): validates branch name, then selects `refs/remotes/origin/<work_branch>` when `git config --get remote.origin.url` succeeds, else `refs/heads/<work_branch>`. This is a ref-selection rule only; it does NOT authenticate the URL as Production.
- `_require_review_commit_reachable` (`:542-551`), `_require_expected_branch_head` (`:579-606`), `_committed_file_bytes` (`:608-648`), `_review_commit` (`:651-676`): `commit_sha` (from `core.repository_commit_sha`, override allowed only as 40-hex) must exist, must be ancestor of the canonical work-branch ref, and every reviewed ref (State + 3 artifacts) must byte-match the committed blob (`sha256_bytes(committed)==ref.sha256`, regular files 100644/100755 only).
- `record_architecture_approval` (`:702-767`): DM022 ready → `_validate_gate_pending` → index/revision (`_load_review_index`, `_next_revision`) → `reviewed_state=_authority(state_path)` → `_reviewed_artifacts` → `_review_commit` → `agent.approve_architecture` → approval snapshot (`_snapshot_approval :679-699`) → review record payload (`:364-408`) → DM022 prepublish → `_write_review_record` (`:411-451`). `_validate_pending_gate_surface` (`:1048-1094`) additionally requires Architecture PROPOSED for this issue, Summary `READY_FOR_ARCHITECTURE_REVIEW`, Summary basis `architecture_sha256` binds exact Architecture bytes, and `validate_attention` passes.
- Profiles (read-only): W34 `sources/2026-W34/production-profile.json:44-48` → `work_branch=weekly/2026-W34-v2-work`; SP `sources/SP-efficient-llm-2026/production-profile.json:116-120` → `work_branch=special/efficient-llm-2026-work`. These names feed `_review_commit` reachability; no commit/branch is established by reading them.

## 2. What cannot substitute

- Lower-level `agent.approve_architecture` (`scripts/survey_agent_control_v2.py:2377-2463`): validates pending `ARCHITECTURE_ESTABLISHED`, passed `architecture` checkpoint, live Architecture/Summary/Attention bytes and DM022 readiness, then writes approval + State. It takes NO `reviewed_commit_sha`, performs NO `_require_review_commit` / reachability / branch-head / committed-byte checks, and records NO durable review history. It is a live-file mutator, not durable review. Must not be called as a Gate substitute.
- Docs-only opinion (this plan, `substantive-readiness-assessment.md`): not a formal Gate, cannot unlock Draft execution (working-resolution §3). Machine `ARCHITECTURE_ESTABLISHED` / `EDITORIAL_READY` is stage dispatch, not Human approval.

## 3. Legacy `core.validate_state_semantics` trace — no new defect, no repair

- Legacy rule (`scripts/survey_production_v2.py:718-890`): history length must equal lifecycle position, history path canonical, and `history[i].repository_commit_sha == state.implementation.repository_commit_sha` (`:772-773`), plus `next_action`/`terminal_reason` derivation.
- Callers of legacy rule: `core.verify_state_basis` / `initial_state` / `transition_state` (`:953,993,1008,1045,1112`) and orchestrator `apply_*_approval` (`scripts/survey_orchestrator_v2.py:883,963`). This is the historical/orchestrator-local path.
- Current strict durable-Gate route uses `agent.validate_agent_state` (`scripts/survey_agent_control_v2.py:919-1070`) via `agent.verify_agent_state_basis` (`:1465-1468`), called from `survey_human_gate_v2._state_context:89` and all Human-Gate write paths (`:1042,1399,1532`). Its history check (`:1000-1021`) verifies lifecycle path, 40-hex shape, and monotonic timestamps only — NOT SHA equality to `state.implementation`. Checkpoint authority is verified via `_validate_checkpoint_record` / `_validate_core_stage_report` / same-record PREARCH triplet, not via history-SHA pinning.
- Terminal States carry `implementation.repository_commit_sha=480823560c0c26ed2e5baa18e0e79a22b2839a27` with history `480/480/480/e84/deaa/deaa` (W34 `:95-132`; SP `:95-132`). Under the legacy predicate this diverges; under the current strict-agent predicate it is the intentionally preserved own-epoch chain (init480 vs PREARCH own-epochs cc1c/ae0 vs e84 vs deaa), already covered by prior own-epoch repairs. Explore's static mismatch is therefore a properly historical route distinction, not a current defect. No source repair or State repin is selected on that observation alone.

## 4. Retention beyond machine-minimum 4

Minimum-4 equality (State + 3 Arch artifacts) is necessary but NOT sufficient to preserve research/source dependencies or present a substantive dossier. An artifact-only successor that keeps only 4 hashes loses authority to reuse.

Retain byte-identical, with exact paths/SHAs bound by State provenance (no new hash inventory here; authority is existing manifests + `terminal-comparison-20261202T120000Z/mechanical-generated-hashes.json` only):

- Production Profiles + `contract` + `state_authority` filenames (canonical State path, `gates/architecture-approval.json`, `gates/reviews/*`, `review-index.json`).
- Checkpoint provenance chain: `orchestration/v2/checkpoints/ISSUE_INITIALIZED.json`, `DISCOVERY_COLLECTED.json`, same-record evidence/materiality/completeness triplet (`research/v2/acceptance-revisions/*/checkpoint/record.json`), `EVIDENCE_REVIEWED.json` (Selection FROM-state), `SELECTION_COMPLETE.json` (Architecture FROM-state / checkpoint). Histories must stay 6 rows; do not infer checkpoint names from TO-state.
- 14 carried products (7 per edition) + research/Profile/Contract8 as carried from d591; R2 substantive reviews/dossiers + machines + `architecture-terminal-status-ja.md` + prior closeout §§4–5 deviation/qualification records.
- Source proof: delivery patch/manifest SHAs (`9ab22fe5…/5849189B`, `2d340788…/188236B`) + `source-identity.txt` + d591 corrigendum chain. Source proof is ancestry/delivery binding, not a substitute for the 4-byte live equality at review time.

Actual validator predicates that must keep passing on retained bytes (cite, do not reimplement): `_state_context`, `_reviewed_artifacts`, `_validate_gate_pending` / `_current_pending_gate`, `_require_review_commit` / `_work_branch_ref` / `_require_review_commit_reachable` / `_require_expected_branch_head` / `_committed_file_bytes` / `_review_commit`, `_validate_pending_gate_surface`, `agent.validate_agent_state` → `_validate_checkpoint_record` / `_validate_core_stage_report` / `resolve_active_research_four_refs` (+ `LOW.check_supersession_record_from_paths` for PREARCH proof), `drafting.validate_architecture_approval`, `review_attention.validate_attention`, plus DM022 `require_research_operation_ready` at every entry/prepublish. A successor that cannot run these predicates against retained bytes is not review-ready.

## 5. Existing real instance status

Per bound: inert origin/localDB, no canonical reviewed snapshot established. Uninspected refs remain UNKNOWN; no fresh Git-tree inventory is needed to infer absence of a canonical reviewed snapshot. Never manufacture refs, never remove `origin` to force the `refs/heads` fallback, never forge a remote-tracking ref, never label a fixture commit canonical, never fake an approval.

## 6. Options (explicit future; no execution now)

### R — Minimal lawful dedicated Human-designated independent durable rehearsal review repo (evaluate as future option)

Genuine Human decision can govern rehearsal without Production adoption. Technical refs alone do not create authority.

- Missing Human authorization (all required before any write): (a) designate the exact rehearsal repo (not Production); (b) designate its canonical work branch and who may commit/push there; (c) authorize creating one commit containing exact current State + 3 Gate artifacts and pushing/retaining it as that branch head; (d) designate what counts as the rehearsal Human decision (and that it must never be relabelled as Production `APPROVED`).
- Then only: commit exact bytes → push/retain on that rehearsal canonical branch → use that SHA as `reviewed_repository_commit_sha` → `_review_commit` reachability + 4-byte equality → present those bytes for rehearsal review. Same predicates as §1, scoped to the designated repo. No Production writes, no R4/adoption required for rehearsal scope.
- STOP: if any of (a)–(d) is absent, stop. No synthetic fixture approval, no `expected_branch_head` bypass, no stale-surface presentation.

### P — Production canonical route (ungranted; do NOT prematurely recommend)

Requires additional ungranted authority beyond R: Production commit/push/branch writes (Human-owned), canonical reviewed commit + reachable branch establishment in Production, independent R4 audit, Human limited adoption, and workbranch/source authority per root §6. Whole `NOT_READY / DM021+022OPEN / audit unstarted / quality-adoption-savings OPEN` remains.

Do NOT push the deaa candidate into Production merely to satisfy the branch predicate. Branch reachability is a durability property of an authorized Production snapshot, not a reason to create one.

### Connector bridge (not authorized or preferred here)

Adds `reviewed == request-only parent`, exact current origin head, `main` ancestry of reviewed-main, protected-source equality, authorized association/actor, same-repo PR targeting `main` with reserved prefix, lease-bound push, trusted-runtime materialization (bridge docs §§5–8; session-bootstrap §6; backlog `Current connector-safe execution contract`). Valid transport only, not a Human Gate. When a lawful direct route (R or P) would suffice, do not choose connector transport. Not selected in this unit.

## 7. Unavoidable choice + STOP points

Unavoidable choice for Human (after Root review, before independent final): **R vs P vs pause**. No `APPROVED`/`REQUEST_CHANGES` presentation until a genuine durable commit exists, is reachable from the Human-designated canonical branch, and byte-binds State + 3 artifacts. Pending/null today is correct; do not request a decision to create durability.

STOP unconditionally on: no reachable commit; `origin` removed/forged to satisfy predicate; stale `expected_branch_head`; `HUMAN_GATE_REACHED` absent; DM022 guard held; docs-only opinion offered as Gate; any attempt to auto-advance to Draft/PDF/R4/Production; any relabelling of rehearsal/synthetic evidence as genuine Production approval.

## 8. Unknowns (honest)

Origin URL authenticity (no URL/auth check exists in `_work_branch_ref`); uninspected refs/full-tree beyond 776; missing26309/bulk31466/runtime/TeX scope; net work/savings; whole-corpus alternative from unread individual bodies (scoped nonblocker per substantive assessment, UNKNOWN universal); HOLD-promotion authority (D142/vLLM/ablation/c001-time) absent and not fetched here.

## Links

- `README.md`, `astra-working-resolution.md`, `substantive-readiness-assessment.md` (+machine)
- `../rephase-1-stage-validation-scaling-repair-20261123/astra-closeout-resolution.md` §6, `architecture-terminal-status-ja.md`
- Fixed deaa docs: `docs/survey-production-core-v2-sol-luna-review-governance.md` §§4/6/8, `docs/survey-production-core-v2-operator-execution-bridge.md` §§5–8, `docs/survey-production-core-v2-session-bootstrap.md` §6
- Fixed deaa source: `scripts/survey_human_gate_v2.py`, `scripts/survey_agent_control_v2.py:919-1070,1465-1468,2377-2463`, `scripts/survey_production_v2.py:718-890,959-1048`, `config/survey-production-v2.json:223-280,403-415`, `sources/*/production-profile.json`, `sources/*/production-state.json`

Whole NOT_READY / DM021+022OPEN / audit unstarted / quality-adoption-savings OPEN. Ordinary Commit/Push Human-owned. Stop; Root review next, then independent final.
