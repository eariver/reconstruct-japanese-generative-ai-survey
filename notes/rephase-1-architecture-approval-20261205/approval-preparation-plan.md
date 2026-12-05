# Approval preparation plan — docs-only, no approval child yet

Authority: `notes/rephase-1-architecture-approval-20261205/{README,human-decision,astra-operation-resolution}.md` §2 first dispatch ONLY.
Selected runtime (existing, no new copy): `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work`
Retention sibling bare: `.../review-origin.git`. No reconstruct Git/Human readback, no network, no source/State/ref/config/commit/push yet.

## Snapshot / State identity (read-only, from frozen pins)

- HEAD `2454e54e82d438d1398c863bfd9dd6e7bccd134a`, parent `deaa75b0e10189334eb30583b5fcc3878ff3b701`, tree `a5483f43f7fcab28a983e83ccb703623bdcea4e3`
- tree_total 12347, distinct 4150, remaining45 45, new4 4 (inclusion/omission/git-only/scope-permission), source776 vs `complete-stage-validation-scaling-manifest.json` (`2d340788…`/188236B)
- Both States `ARCHITECTURE_ESTABLISHED`, `human_gates.architecture_review=pending`, `provenance=null`, `target_gate=ARCHITECTURE_REVIEW`, `next_action=ARCHITECTURE_REVIEW`, `terminal=HUMAN_GATE_REACHED`
- Both Profile branches local+bare tracking same HEAD: `weekly/2026-W34-v2-work`, `special/efficient-llm-2026-work`
- Gates absent: no `sources/<issue>/gates/` dir in either edition → review-index absent → next revision 1, approval `lexists` false

## Human memo byte-exact copy (only allowed working-tree write in this prep)

- Source: `notes/rephase-1-architecture-approval-20261205/human-decision.md`
- Dest (new input after snapshot): `review-data-retained/human-decisions/architecture-approval-20261205.md` inside candidate-work
- SHA256 `be9672a2b1e6a2ecce10e17fa3f5a9f891bd97d69e76ec0e49ba2170d8ac9423`, bytes 2037, `cmp` OK
- All reviewed State+3 bytes unchanged; only this memo + this packet plans added during prep

## Exact normal write paths (from `config/survey-production-v2.json` `state_authority`)

Per edition (`sources/2026-W34`, `sources/SP-efficient-llm-2026`):
- `production-state.json` (canonical State, mutated selected fields only)
- `gates/architecture-approval.json` (canonical approval, via `agent.approve_architecture`)
- `gates/reviews/approvals/architecture-r1.json` (immutable snapshot, byte copy of canonical)
- `gates/reviews/architecture-r1.json` (review record)
- `gates/review-index.json` (index, created `{"reviews":[]}` → append APPROVED r1)

Config read: `config/survey-production-v2.json` `state_authority={authoritative_filename, architecture_approval_path=gates/architecture-approval.json, human_review_dir=gates/reviews, human_review_index_path=gates/review-index.json}`.

## Immutable per-edition CLI (normal API only, SP first)

CWD=`candidate-work`, `PYTHONPATH=candidate-work`, `PYTHONDONTWRITEBYTECODE=1`, scrubbed `GIT_*`, `GIT_NO_LAZY_FETCH=1`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`.

SP (first):
`python3 scripts/survey_human_gate_v2.py record-architecture-approval --state sources/SP-efficient-llm-2026/production-state.json --expected-revision 1 --reviewed-by 'Human Owner (chat approval)' --reviewed-at <actual-recording-UTC> --review-reference review-data-retained/human-decisions/architecture-approval-20261205.md --reviewed-commit-sha 2454e54e82d438d1398c863bfd9dd6e7bccd134a`

W34 (second, baseline only after actual SP success, never guessed future SHA):
`python3 scripts/survey_human_gate_v2.py record-architecture-approval --state sources/2026-W34/production-state.json --expected-revision 1 --reviewed-by 'Human Owner (chat approval)' --reviewed-at <actual-recording-UTC> --review-reference review-data-retained/human-decisions/architecture-approval-20261205.md --reviewed-commit-sha 2454e54e82d438d1398c863bfd9dd6e7bccd134a`

`--reviewed-at`: actual child recording UTC (`core.iso_utc`), NOT fabricated chat date (transport exposes no timestamp). `--review-reference`: stable memo path above. `--reviewed-commit-sha`: reviewed snapshot only, not publication `f835`.

## Before-State capture / allowed delta (prechild vs postchild)

- Prechild: byte copy both `production-state.json` + full `observe_full` (12302 physical + explicit memo = 12303 working files, gitonly45 absent, new4 committed==working, source776 SHA/bytes/gitmode/physical vs frozen manifest, HEAD/tree/parent, cand==bare `ls-tree`, batch-check, refs/config/origin, approval `lexists` false, index absent).
- Allowed State fields (via `survey_agent_control_v2.approve_architecture` + `survey_human_gate_v2.record_architecture_approval` only): `human_gates.architecture_review pending→approved`, `human_gate_provenance.architecture_review null→{path,sha256}`, `target_gate ARCHITECTURE_REVIEW→PUBLICATION_PREVIEW`, `next_action→stage:drafting-synthesis`, `terminal_reason HUMAN_GATE_REACHED→null` (via `refresh_state_control`/`derive_control_fields`), plus history/derived control only as API writes.
- Allowed new files: 4 per edition above (canonical approval + snapshot + record + index; index created if absent). All other State/source776/material/dossier/old-review bytes, refs/config/origin/history exactly preserved.
- Postchild: `observe_full`-adapted diff must show only those deltas; any other byte/ref/HEAD move → fail-closed STOP.

## Supervisor reuse + guard adaptation (prior v3 ONLY)

Reuse (no new wrapper logic): `content_guard.run_supervised(..., new_session=True top, False nested Git)`, `git_blob_oid` (SHA1 from read bytes), `observe_full`, `git_run`, `parent_launcher_v3.scrub_for_child + 1200s TERM5/KILL/reap/raw argv/cwd/env/loaded-paths/numeric-exit vs wrapper classification`, exclusive `raw_root/child/` markers separate per SP/W34.
Adapt required (old immutable-whole guard cannot be reused unchanged for legitimate approval write):
- Prechild working set = snapshot12302 + explicit memo (12303); outputs absent, no fake approval payload/stub test.
- Postchild allow-list = prechild set + per-edition 4 approval outputs + State selected-field mutation; every other byte/State/history/source/artifact unchanged.
- One exclusive attempt per edition, 1200s monotonic, owned new PG TERM→5s→KILL/reap, actual argv/cwd/env/`hg.__file__`+`core.__file__`+SHA vs frozen manifest, UTC/PID/PGID/wall/numeric exit saved; child-fail never promoted, child0+postcheck-fail → nonzero.
- Second edition baseline only after actual SP success bytes observed, not guessed SHA. Any plan/preflight/import/child/timeout/postcheck failure STOPs to root, no local retry/new wrapper/renormalize/rollback/cleanup/repair.

## Target-gate continuation (traced, not hand-edited)

- `survey_production_v2.derive_control_fields` (`gate_at_state ARCHITECTURE_ESTABLISHED→ARCHITECTURE_REVIEW`): pending→`ARCHITECTURE_REVIEW/HUMAN_GATE_REACHED`; after approved→falls through to `stage_plan ARCHITECTURE_ESTABLISHED.handler=stage:drafting-synthesis`.
- `survey_agent_control_v2.approve_architecture` + `survey_orchestrator_v2.apply_architecture_approval`: `target_gate ARCHITECTURE_REVIEW→PUBLICATION_PREVIEW` (lines 880-881), then `refresh_state_control`.
- No `TARGET_GATE_COMPLETED` hand edit; resume is `stage:drafting-synthesis → DRAFT_COMPLETE → … → VALIDATED_DRAFT → publication-candidate → RELEASE_CANDIDATE → PUBLICATION_PREVIEW`. Do not infer Publication Preview approval.

## Next Draft authoring path (Weekly + Longform, same CLI, no new code)

Gate: `ARCHITECTURE_ESTABLISHED` + `architecture_review=approved` + `validate_agent_state` clean + DM022 ready + PROPOSED Architecture + `READY_FOR_ARCHITECTURE_REVIEW` + SHA binds + approval provenance.
Runner: `python3 scripts/run_drafting_synthesis_v2_interactive.py --repo-root . --state sources/<issue>/production-state.json --input <compact-agent-input>.json` (outside repo or scratch; never advances State itself).
Input envelope: `{schema_version:2.0-rc1, issue_id, draft_version, runner, packages[{package_id, headline, deck, deck_discovery_ids, blocks[{block_id, block_type, text}]}], synthesis:{profile_payload, publication_payload}}` must cover every `architecture-v2.json packages[]` exactly once, Discovery-ID addressed, ja, `raw_sources_forbidden`.
Reads: discovery/screening/evidence/views/ledger/completeness/matrix/selection/architecture/review/approval (approval via State provenance).
Writes (refuse-if-exists): `sources/<issue>/draft/v2/packages/<pid>/{draft-package.json,draft-result.json}`, `draft/v2/profile-synthesis-{input,result}.json`, `draft/v2/interactive-drafting-synthesis-input.json`.
Weekly (`WEEKLY/WEEKLY_MAGAZINE`) vs Longform (`THEMATIC/LONGFORM_SPECIAL`, SP 12 obligations/D01-D12 + capstones) differ only by profile/packages; capability blocker: none beyond approval + exact input coverage + deterministic QA/semantic/visual before Candidate.
