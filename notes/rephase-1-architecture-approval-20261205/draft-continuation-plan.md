# Draft continuation plan — concrete source-checked next normal Draft guide (no Draft artifact yet)

2026-12-05. Docs-only author plan. No Draft execution, no State/ref/config change,
no runtime cost claim, no new code/cache. Source checked at approved runtime
`004269fbf09510942c0c510ed467c3af1b6651d8` read-only. If source facts differ,
return to root; do not invent.

## 1. Approved starting point

- Result `004269fb`, tree `0b45d1fd…`, direct parent reviewed `2454e54e82…`.
  Code source parent `deaa75b0…`, source776 / delivery145 unchanged.
- Both States `ARCHITECTURE_ESTABLISHED`, Human `approved`, Preview `pending/null`,
  `next_action: stage:drafting-synthesis`, `target_gate: ARCHITECTURE_REVIEW`,
  history6, lifecycle unchanged.
- Next is normal Draft/Synthesis, W34 first then SP, on this approved instance.
  Do not re-request Architecture approval. Do not commit midway and transfer
  reports to another tool epoch.

## 2. Agent-first wrapper (not bare fallback)

- Normal entry is `scripts/run_drafting_synthesis_v2_agent.py` (27 lines):
  `current_stage_basis_override()` + `runpy` of the interactive runner.
  It gives the interactive Draft generator the same reviewed historical-basis
  validation as the agent-first stage validator, without weakening
  package-content hash checks.
- Do not call a bare unsupported dispatcher. The compact writer alone without
  the wrapper is not the selected route.

## 3. Actual compact input envelope (exact, no dummy execution inputs)

Interactive `scripts/run_drafting_synthesis_v2_interactive.py` (255 lines) requires:

- Top envelope exactly
  `{schema_version, issue_id, draft_version, runner, packages, synthesis}`.
  `schema_version == "2.0-rc1"`, `issue_id` equals State `issue_id`.
- `runner` exactly 5 fields
  `{provider, model, invocation, generated_at, run_reference}`.
  `generated_at` timezone-aware ISO-8601; `run_reference` non-empty or null.
  Same shape is validated for Draft Result and Synthesis Result in
  `scripts/survey_drafting_v2_base.py` (~lines 982–991, 1175–1185).
  No fake `AGENT_PASS`, no dummy execution inputs.
  Record truthful generation provenance: actual provider/model/invocation when
  exposed, otherwise explicitly record the unexposed identity rather than
  guessing it. Use the actual authoring/generation time, not a placeholder or
  backdated timestamp; keep that distinct from later mechanical writer timing.
- `packages`: must cover every Architecture `packages` entry exactly once
  (set equality on `package_id`). Per-package fields exactly
  `{package_id, headline, deck, deck_discovery_ids, blocks}`.
  Each block needs `block_id/block_type/text` plus `ref_mode`
  (`CLAIMS` / `CLAIMS_AND_LIMITATIONS` / `LIMITATIONS` / `NONE`) and
  `discovery_ids` (empty only when `NONE`).
- `synthesis` exactly `{profile_payload, publication_payload}`.
- Prompts/schemas (must exist, read-only):
  `config/prompts/article-drafting-v2.md`,
  `config/prompts/profile-synthesis-v2.md`,
  `schemas/draft-v2-package.schema.json`, `schemas/draft-v2-result.schema.json`,
  `schemas/profile-synthesis-v2-input.schema.json`,
  `schemas/profile-synthesis-v2-result.schema.json`.
- Writer creates only (refuses if exists, no overwrite):
  `draft/v2/packages/<pid>/draft-package.json`,
  `draft/v2/packages/<pid>/draft-result.json`,
  `draft/v2/profile-synthesis-input.json`,
  `draft/v2/profile-synthesis-result.json`,
  `draft/v2/interactive-drafting-synthesis-input.json` (archive).
  It never advances Production State.
- `HEADING/PARAGRAPH/BULLET_LIST/TABLE/CLAIM_BOUNDARY/NOTE` block types;
  `deck_attribution_mode` / per-block `attribution_mode` derived from
  `citation_refs` classes (`NONE/FACTUAL/ATTRIBUTED/SOCIAL/INFERENCE/MIXED`).
  Auto `must_cover_coverage` (content block_ids per requirement) and
  `boundary_dispositions` (`EXPLICITLY_STATED`, boundary block id, rationale
  preserving approved boundary) are labels, not semantic proof.
  Read and assess actual text before any semantic review claim.

## 4. Citation exactness

`scripts/survey_drafting_citation_refs_v2.py` (92 lines):

- `ref_mode NONE` must carry no `discovery_ids`, else raises.
- Each `discovery_id` must resolve to exactly one `candidate_id` inside the
  same package via `candidate_matrix.rows[].discovery_ids`; first-seen
  ordered dedup on `(evidence_task_id,kind,evidence_id,subject_id,subject_role)`;
  raises if zero refs. No cross-package invention.
- `survey_drafting_v2.py` wrapper permits exactly one final empty-placement
  cross-package synthesis package: no direct PRIMARY/SUPPORTING candidates,
  last `drafting_order`, cites only already-placed candidates, no second
  Architecture destination. All other packages delegate to frozen base.

## 5. Package scope that must be covered (measured, not inferred)

Checked at approved runtime:

- W34: 5 packages `P1..P5` (drafting_order 1..5). Selection
  `candidate_count 409, SELECTED 45 (PRIMARY 24 / SUPPORTING 21 / HOLD 364)`.
  `must_cover` 10 total, 2 per package (frontier-pricing, agent-GA,
  enterprise-surfaces, safety-governance, infra-economics-creative).
  Each package `boundaries` 29/24/16/18/10 (informational; prose must state
  them explicitly via boundary block).
- SP: 9 packages `p1..p9`. Selection
  `candidate_count 160, SELECTED 130 (PRIMARY 14 / SUPPORTING 116 / HOLD 30)`.
  `must_cover` 15 obligations `EFF-O01..O15` mapped:
  p1 O01; p2 O02+O09; p3 O03; p4 O04+O13; p5 O05+O14; p6 O06+O07;
  p7 O08+O15; p8 O10; p9 O11+O12.
- No HOLD promotion, no unaccepted stronger claims, no metadata-as-prose,
  no empty/placeholder coverage. Keep confirmed 3-paper HOLD, KEV omission
  choices, SP PR/launch/author/vendor/background distinctions, reader
  citation limits. Named O13–O15 limitations must be covered as explicit
  limitations, not upgraded to measured facts.

## 6. Authority refs (ACTIVE typed PREARCH four, not inactive canonical)

- `_upstream` requires `lifecycle ARCHITECTURE_ESTABLISHED` + approved gate +
  `validate_agent_state` + `require_research_operation_ready`, then branches
  on `_dm022_pinned_family`.
- Both approved States carry the same typed checkpoint triplet:
  W34 `…/w34-repaired-20261112-r2/checkpoint/record.json 73ab28ea…`,
  SP `…/sp-repaired-20261112-r2/checkpoint/record.json 2a528ed5…`
  for evidence/materiality/completeness.
- Continued authority must use ACTIVE typed PREARCH four refs from
  `resolve_research_authority`:
  `evidence-acceptance / edition-views-acceptance / materiality-ledger /
  profile-completeness` (same checkpoint SHA, live re-hash, FULL adopted-graph
  validation). Matrix must bind `evidence_acceptance_sha256` /
  `edition_views_acceptance_sha256` against those resolved R4 bytes.
- Do NOT use inactive canonical `materiality-ledger-v2.json` /
  `profile-completeness-v2.json` fallback for this continuation.
  The old exploratory note that cited an inactive canonical completeness
  path for some SP obligation context is source-analysis only, not authority.
  This is Root §11 precision: exploratory path/hash inventory and example
  commands are notes, not runtime proof or literal execution authorization.

## 7. Authorship roles

- General may propose bounded source-grounded prose under root's explicit
  editorial choices. Root owns substantive judgment; author-independent
  review must remain separate. There is no "only root can type" rule.
- Execution-agent output is not automatic semantic acceptance. All
  auto-generated must-cover/boundary labels need substantive read-through;
  counts are not fidelity.

## 8. Later normal validation + advance (not this unit)

- After actual content review only: normal deterministic stage validation,
  truthful review transport, local `advance-stage` creating FROM-state
  `ARCHITECTURE_ESTABLISHED.json` checkpoint and advancing to `DRAFT_COMPLETE`.
- Correct global CLI shape is
  `python3 -m scripts.survey_agent_control_v2 --repo-root <abs-new-copy>
  <subcommand> --state …`
  with `--repo-root` BEFORE the subcommand (global parser option).
  The normal writer creates its input archive as part of generation, before
  validation/advance. Do not defer that required archive. Keep Git HEAD stable
  between generation/report/advance; commit the completed stage afterward.
- Observe real 1200s owned-process deadlines/partial retention; no unreviewed
  retry/overwrite/cleanup. Source analysis suggests repeated package-basis
  cost, but no new scaling repair is selected without an actual concrete blocker.

## 9. Reader boundary (no new feature inference)

- Internal Draft/Synthesis files + input archive are not reader-facing Source.
  Published Weekly body is derived from Draft, but internal JSON is not
  automatically prose.
- Missing a monolithic CLI or legacy registry entry alone does not establish
  a new reader capability defect. Reuse the actual supported reader derivation,
  semantic publication, build/receipt, manuscript/quality/Gate operations from
  prior integration work with their real predicates and applicable Profile
  constraints. A low-level JSON write utility is not an authority-producing
  substitute; do not hand-build accepted artifacts or force an inapplicable
  reader shape merely to pass a schema. Confirm actual suitability when that
  reader stage is selected, without declaring it complete from this Draft guide.
  No automatic generic reader / pre-code cycle / Production migration /
  new crawl / silent Special narrowing. A genuinely missing material or
  capability returns to root before broadening.

Tool: `apply_patch` unavailable in prior worker reports; used `write` for this
new doc-only file, stdlib fresh read-only subprocess for source checks
(disclosed). Scratch only `/tmp/opencode`. No subagents, no Git writes.
