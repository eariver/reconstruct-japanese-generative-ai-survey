# SP approval executable plan v2 — packet-only, no child yet

Authority: root `astra-operation-resolution.md` §4 correction. Prior `approval-preparation-plan.md`, `approval-preparation-machine.json`, `approval-launch-*.json` are REJECTED/narrowed history (timestamp placeholder, integer argv, target-gate mutation, description-only observer) and preserved untouched.

## Scope

SP first only. `repo_root=.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work`, `bare=.../review-origin.git`. No reconstruct Git/readback, network, source/State/config/ref/commit/push. No project imports during prep. Independent scoped review precedes separately authorized SP child. W34 binds actual SP results only after SP success; no guessed after-SHA.

## Pins (mechanical, from files)

- HEAD `2454e54e…`, tree `a5483f43…`, parent `deaa75b0…`, total 12347, distinct 4150, remaining45 45, source776 manifest `2d340788…`/188236B
- Memo `review-data-retained/human-decisions/architecture-approval-20261205.md` `be9672a2…`/2037B byte-exact
- Module `scripts/survey_human_gate_v2.py` `101792ad…`/74902B (manifest entry, no import)
- Guard `content_guard.py` `141f0093…`, indep `7f3313ee…`/39209B
- State `sources/SP-efficient-llm-2026/production-state.json` pending `ARCHITECTURE_ESTABLISHED`/`ARCHITECTURE_REVIEW`/`HUMAN_GATE_REACHED`

## Normal CLI (all argv strings, module mode)

`python3 -m scripts.survey_human_gate_v2 --repo-root <ABS> record-architecture-approval --state sources/SP-efficient-llm-2026/production-state.json --expected-revision 1 --reviewed-by 'Human Owner (chat approval)' --reviewed-at <captured-at-launch> --review-reference review-data-retained/human-decisions/architecture-approval-20261205.md --reviewed-commit-sha 2454e54e82d438d1398c863bfd9dd6e7bccd134a`

`--expected-revision` is string `"1"`. `--reviewed-at` is captured once via `guard.utc_now()` immediately before launch, saved in `real-argv.json`; plan carries policy only, no literal placeholder. `--repo-root` absolute new-copy. No `runpy` shim; module hash proof pre-child.

## Writer outputs (derived from actual source, no guessing)

From `config/survey-production-v2.json:state_authority` + `survey_human_gate_v2.{review_record_path,approval_snapshot_path,review_index_path,_write_review_record,_snapshot_approval}` + `survey_agent_control_v2.approve_architecture` + schemas:

1. `sources/SP-efficient-llm-2026/gates/architecture-approval.json` — canonical, schema `architecture-approval-record-v2` required: `schema_version,approval_id,issue_id,gate=ARCHITECTURE_REVIEW,decision=APPROVED,architecture_sha256,architecture_review_summary_sha256,architecture_review_attention_sha256,reviewed_by,reviewed_at,review_reference`
2. `sources/SP-efficient-llm-2026/gates/reviews/approvals/architecture-r1.json` — immutable snapshot, byte-equal canonical
3. `sources/SP-efficient-llm-2026/gates/reviews/architecture-r1.json` — record, schema `human-gate-review-record-v2` required: `schema_version,review_id,issue_id,gate,revision=1,decision=APPROVED,reviewed_state{path,sha256=pre-State},reviewed_artifacts[3]{name,path,sha256},reviewed_repository_commit_sha=2454,reviewed_by,reviewed_at,review_reference,requested_changes=null,regeneration_boundary=null,approval{path=snapshot,sha256}`
4. `sources/SP-efficient-llm-2026/gates/review-index.json` — index, schema `human-gate-review-index-v2` required: `schema_version,issue_id,reviews[{gate,revision=1,decision=APPROVED,record{path=record,sha256}}]`

Review artifacts are the 3 configured `gate_inputs.ARCHITECTURE_REVIEW`: `issue-architecture,architecture-review-summary,architecture-review-attention`.

## State window (direct API only, no legacy orchestrator)

`core.refresh_state_control` updates only `next_action/terminal_reason`; `agent.approve_architecture` changes only gate/provenance then refreshes. No `target_gate` or `history` mutation.

Allowed exactly 4 top keys, exact nested:

- `human_gates.architecture_review pending→approved`; `publication_preview` stays `pending`
- `human_gate_provenance.architecture_review null→{path=approval_rel,sha256}`; preview stays `null`
- `next_action ARCHITECTURE_REVIEW→stage:drafting-synthesis`
- `terminal_reason HUMAN_GATE_REACHED→null`

Unchanged: `lifecycle_state=ARCHITECTURE_ESTABLISHED`, `target_gate=ARCHITECTURE_REVIEW`, `history` 6 entries, `profile/contract/implementation/machine_checkpoints/checkpoint_provenance/legacy_compatibility/exception_gate` etc.

## Observer (packet-only)

Reuse `content_guard.run_supervised(new_session=True top, False nested Git),git_blob_oid,sha256_file,git_run`. Implement SP write-window: pre-save State bytes + show-ref + full walk (12302 + memo = 12303, gitonly45 absent, source776 SHA/bytes/gitmode/physical, memo SHA, outputs `lexists` false, State pending, batch-check strict). Post: HEAD/refs unchanged, State 4-key diff above, 4 outputs present, canonical==snapshot, record binds pre-State + 3 artifacts + 2454 + by/ref/time/decision r1, index binds record, all other bytes/modes/refs/config exact. `pre-state-bytes.bin` preserved. Child exit vs wrapper postcheck reported separately; child-fail never promoted; child0+postfail → exit 8, no rerun, persist partial and return.

Preflight `data_preflight_sp.py`: same DATA checks, separate raw dir, no project imports/APIs, never consumes `raw-approval-SP`.

Parent: 1 exclusive `raw-approval-SP/child/`, 1200s monotonic, owned PG TERM→5s→KILL/reap, real argv/cwd/env/PID/PGID/wall/numeric exit saved. Any plan/preflight/import/child/timeout/postcheck failure STOPs, no local retry/new wrapper/renormalize.

## Continuation (corrected trace)

Post-approval `next_action=stage:drafting-synthesis` while `target_gate` stays `ARCHITECTURE_REVIEW`; no hand-set `PUBLICATION_PREVIEW`. Resume is `stage:drafting-synthesis→DRAFT_COMPLETE→…→VALIDATED_DRAFT→publication-candidate→RELEASE_CANDIDATE→PUBLICATION_PREVIEW` via normal control, not inferred preview approval.

Draft entry (Weekly + Longform, same runner, no new code): `python3 scripts/run_drafting_synthesis_v2_interactive.py --repo-root . --state sources/<issue>/production-state.json --input <compact-input>.json` requires `ARCHITECTURE_ESTABLISHED` + approved + `validate_agent_state` clean + DM022 ready + PROPOSED + `READY_FOR_ARCHITECTURE_REVIEW` + SHA binds + approval provenance. Input envelope `{schema_version:2.0-rc1,issue_id,draft_version,runner,packages[{package_id,headline,deck,deck_discovery_ids,blocks}],synthesis:{profile_payload,publication_payload}}` must cover every `architecture-v2.json packages[]` exactly once. SP: 9 packages, 15 `must_cover` `EFF-O01…O15` (12 profile obligations + 3 architecture-added; not 12-only). W34: 5 packages, 10 must_cover. Reads: discovery/screening/evidence/views/ledger/completeness/matrix/selection/architecture/review/approval. Writes (refuse-if-exists): `sources/<issue>/draft/v2/packages/<pid>/{draft-package.json,draft-result.json}`, `draft/v2/profile-synthesis-{input,result}.json`, `draft/v2/interactive-drafting-synthesis-input.json`. Internal Draft JSON is not reader-facing source; reader-facing TeX/manuscript/PDF/QA/semantic/visual/Candidate come later. No Special blocker inferred from counts.
