# W34 Weekly authored input R2 fit — DATA handoff (2026-12-22)

**Status: DATA PROPOSAL ONLY (R2) — not a live validation, approval, semantic/editorial PASS, visual/PDF review, or generated reader.** New R2 files preserve R1 (`weekly-input-proposal.json`, `weekly-fit.md`, `weekly-fit-machine.json`) byte-exact. No project code/validators/writers/tests/builds, no Git/status/HEAD/log/readback, no network, no State/source/manuscript edits, no subagents. `apply_patch` unavailable; stdlib Python generator under `/tmp/opencode/w34proposal-r2` wrote only new R2 files.

## 1. Pins and preserved R1

- R1 preserved: `weekly-input-proposal.json` 109994B SHA256 `f2565e52e6bd76222551917012385f13239c3f5f9e2a6aa20e5572be33d10c24`; `weekly-fit.md` SHA256 `1d4324a750e5dc10eac2df5f3f153a6a9b58d2629c8bad2295d0641c2ab8e8d1`; `weekly-fit-machine.json` SHA256 `85026ab92dfc27b9acc4a63914cb7d49ad8e2c6f4013eb449445b90b72e3c6dc`.
- R2 proposal `weekly-input-r2.json`: 103295B SHA256 `f3fe96fea26d0786c7dd262654674dcb4a601db9d7cdc25167e39880c4e735fb`. Six existing keys equal active `authored.json`/R1; only reader_body proposal differs.
- Effective Discovery actual file: 439 records, SHA256 `0a23be47dad8ddaf4f0a9c3261d97cc0006ac942bfd2321be2487289a34da31e` equals accepted Screening package basis; normalized accepted root `discovery-accepted-v2.json`: 369 records SHA256 `255fb12d71cf463e78b9be74fbb57d35d3beea2dbb47fa27cbd36b442133f22b`; effective shapes {'(False, True)': 439}; root shapes {'(True, False)': 369}; conflicting locator shapes 0.
- Draft spec `w34-draft-input-r2.json`: SHA256 `41c1dd94673b87c8fa29d4e890525ab53fac5abd459bafe59993798e1e148281`; 5 decks/headlines equal accepted Draft results; 72/72 deck refs rederived exact.
- Approved Architecture `9a76294ef05688c11fa6e114e96c98723e47c418522998ce835385c12a595615` closing heading and profile synthesis `6f017b92f68b79a269d15940b0f19b43758baf25ceed14f9050b207020dae8c8` current_interpretation equal R2/R1 six keys verbatim.

## 2. Actual final counts and structural validation

- packages 5; selected DIDs 45; package-local cited 45/45; package-local primary present 45/45; tables 5; rows 22.
- blocks 61 ({'PARAGRAPH': 40, 'BULLET_LIST': 16, 'TABLE': 5}); binding objects 103; cited source_id rows 57 / distinct URLs 53.
- claims referenced 97/102 (unused: 5 = four paper claim-4 artifact-link mentions + c16096 claim-1); limitations referenced 88/88.
- malformed fields 0; binding ID/membership errors 0 (every cited source appears in at least one listed statement source_ids: 0 errors; every listed statement has at least one cited source: 0 errors); card limitations without source_ids 0; text marker/raw URL/TeX hits 0; authored attribution_mode 0; visible editorial-labelled blocks 18 (all include at least one limitation ID).
- Selection/acceptance/matrix/ledger/card SHA/package evidence inputs checks: 45/45 each; acceptance 409, selection 409 assignments/45 SELECTED, matrix 409 rows, ledger 439 rows, package evidence inputs 45/45.

## 3. GAP-01..16 disposition (concise)

| GAP | R1 issue | R2 disposition |
|---|---|---|
| GAP-01 | c030 unbound date-only/no-clock assertion rendered as factual paragraph detail | RESOLVED_REMOVED: Removed from p1-crossregion; c030 claims 1/2 and limitations 1/2 remain; no unbound date-precession claim. |
| GAP-02 | Grok price sentence/row published input/output directions, per-1M unit, unlabeled $2/$6; table note generalized per-1M | RESOLVED_NARROWED: p1-grok and p1-compare row2 now state only claim-2 identical pricing (no amounts/directions/unit); table note says only Sol display unit is per 1M (c017 claim-1); Sol sources/units unchanged. |
| GAP-03 | c066 original 今週分 week-eligibility phrase conflicts c066 limitation-1 | RESOLVED_NARROWED_RETAINED: R1 narrowing kept: no 今週分; p1-bullet-c066 states distinct-from-Aug-11-beta (claim-1), Aug26 page/limitation-1, X lead scope labelled editorial caution; no absence-of-response claim. |
| GAP-04 | saved DailyX public-URL description and Anthropic watermark X-discussion lacked claim/limitation IDs | RESOLVED_REMOVED: Both omitted; no X/DailyX URL or unaccepted social observation cited. Community uses only c066 claim-2 + limitation-1 scoped social lead and no broad absence. |
| GAP-05 | c087 paragraph carried c104/c105 sample/cost caveats not in c087 card; release-negative wording | RESOLVED_REMOVED_REWORDED: c104/c105 caveats removed from c087; remaining c087 paragraph is steady-state docs scope example with c087 lim1/lim2 and visible editorial labels; c104/c105 caveats remain in their own bullets with labels. |
| GAP-06 | c104 本人確認 exceeded claim-2 AgentCore Identity binding | RESOLVED_CORRECTED: p2-bullet-c104 uses Cognito/外部ID claims + AgentCore Identity binding (claim-2), not identity verification; scope sentence labelled. |
| GAP-07 | c15127 AgentSysBench name and 10-app count only in verification target/raw abstract, not claim/limitation statement IDs | RESOLVED_REMOVED_NARROWED: Removed benchmark name and representative-app count; first sentence now uses claim-2 controlled deployments/production traces/workload generator/measurement toolkit; claim-3 figures and limitations remain. |
| GAP-08 | c087/c104/c105 overall transition claimed not dated new-product releases without statements for c104/c105 | RESOLVED_REWORDED: p2-control-intro and bullets no longer make release-negative claims; they scope as documentation/how-to/pattern descriptions with visible editorial labels, aligned to c087 lim1, c104 lim1, c105 lim1. |
| GAP-09 | Copilot row merged three deployments and generalized plan/quality/review-burden unconfirmed points | RESOLVED_NARROWED_SEPARATED: p3-copilot-intro and p3-compare row3 separate JetBrains/Slack/Teams; unconfirmed cell is only JetBrains plan details (c099 lim2); quality/review-burden removed; c100/c101 have capture-date limitation only. |
| GAP-10 | Slack no-approval-setting absence unsupported by c100 statements | RESOLVED_REMOVED: Sentence removed from p3-decision; decision is labelled editorial and covers Messages default approval (c096 claim-2 + lim1/2) and Teams repo-admin PR approval (c101 claims1/2 + lim1); c100 removed from that block. |
| GAP-11 | community paragraph asserted broad absence of independent community reproduction/adoption and had 20-card limitation network | RESOLVED_REMOVED_REWRITTEN: Broad absence/author-report network removed; community now only c066 claim-2+lim1 scoped X social lead with visible editorial confirmation/attention labels; no broad community absence claim. |
| GAP-12 | cover/frontmatter/final_summary outside reader_body had no content-to-source trace | RESOLVED_TRACED_DATA_ONLY: Separate content-to-source trace recorded in weekly-fit-r2.md/machine covering cover, frontmatter, final_summary clauses; six existing keys unchanged; approved closing heading and exact current_interpretation verified; no new live file/schema. |
| GAP-13 | package headline/deck/section_label display boundary; empty deck_bindings needed justification | RESOLVED_TRACED_EXACT_DECK: All 5 decks equal accepted spec/result verbatim; deck_bindings=[] allowed only for exact unchanged deck; 72/72 inherited deck citations rederived from spec deck_discovery_ids and exact result deck_evidence_refs; all package content covers assigned DIDs; headline/section_label rule recorded. |
| GAP-14 | p4-kev occurrence/exploitation-date negative caution unlabelled | RESOLVED_LABELLED: Caution retained with visible （編集上の注意）, aligned to c006 claim-1 dateAdded and limitation-1 catalog-status-only. |
| GAP-15 | p1-decision data-residency non-guarantee caution editorial not visibly scoped | RESOLVED_LABELLED: Decision headed （編集上の判断）; non-guarantee parenthetical carries （編集上の注意）, aligned to c030 limitations 1/2; no data-residency claim. |
| GAP-16 | local claim-1/limitation-1 IDs repeat across cards; binding identity is (discovery_id,id) | RETAINED_STRUCTURAL_VALIDATED: All IDs remain card-local with discovery_id scope; no global IDs; 0 missing/foreign/duplicate membership errors; each binding primary-first source contains deterministic primary. |

**True reader_body coverage gaps: none after R2 validation. Malformed fields: 0.** Residual boundary: the existing six-key cover/frontmatter/final-summary fields remain outside reader_body by design; their scope is traced in §6 rather than schema-bound.

## 4. Deterministic primary verification (consumer §4, actual effective metadata)

- Applied exact DATA classifier to all 45 selected DIDs against effective raw JSONL and card/entity/source metadata: 17 PUBLIC_EXACT_MATCH (16 entity URL matches locator; c017 locator=changelog), 28 INTAKE_PRIMARY (16 Drive handoff, 12 local inventory); 0 refusals/ambiguities/conflicts.
- All 45 selected DIDs are cited package-locally in their assigned package blocks and each has its deterministic primary source in those bindings. All 57 source_id rows cited across the proposal use accepted card source rows; no unselected source/URL added.
- c017 independent source roles retained: PRIMARY `supplement-src-484167ecfcf7d422` (changelog); SUPPORTING `supplement-src-072cdb8b71b5fa0e` (pricing) and `supplement-src-abef8da865c1b169` (model page). Accepted mirror/cross-region source rows are not cited for c017. c096 keeps actual access timestamp 2026-09-08T23:00:00Z -> date 2026-09-08.

**Role summary (non-primary rows are supporting on that DID; source IDs are primary-first per binding):**

| DID | primary source_id | supporting source_ids | rule |
|---|---|---|---|
| w34-event-c017 | supplement-src-484167ecfcf7d422 | supplement-src-072cdb8b71b5fa0e, supplement-src-abef8da865c1b169 | PUBLIC_EXACT_MATCH |
| w34-event-c018 | supplement-src-8606358595e424dd | supplement-src-1d937617eccb3ba4 | INTAKE_PRIMARY/local_inventory |
| w34-event-c023 | supplement-src-3e49dc2851c5c819 | supplement-src-fb7abb38d492c9a8 | INTAKE_PRIMARY/drive_handoff |
| w34-event-c030 | supplement-src-c655de93da9bc7de | supplement-src-340c16ffcff5019c | INTAKE_PRIMARY/local_inventory |
| w34-event-c040 | supplement-src-1ba9085af736ba4b | supplement-src-e2ec024294d68253 | INTAKE_PRIMARY/drive_handoff |
| w34-event-gap-alibaba-kimi-k3-model-studio | supplement-src-ac6bb92c54483cde | — | PUBLIC_EXACT_MATCH |
| w34-event-gap-alibaba-wan30-model-studio | supplement-src-d2bb6c0d0da37129 | — | PUBLIC_EXACT_MATCH |
| w34-event-arxiv-2608-16096 | supplement-src-c980beaaa7c4448a | — | PUBLIC_EXACT_MATCH |
| w34-event-c022 | supplement-src-44487524db08ab26 | — | PUBLIC_EXACT_MATCH |
| w34-event-c039 | supplement-src-184094c85f6de8b6 | — | PUBLIC_EXACT_MATCH |
| w34-event-c045 | supplement-src-7d4a82599a431b6b | — | PUBLIC_EXACT_MATCH |
| w34-event-c066 | supplement-src-6b3ce48a6c75d42b | — | INTAKE_PRIMARY/drive_handoff |
| w34-event-c007 | supplement-src-ecf3a0d429dc79c1 | — | INTAKE_PRIMARY/drive_handoff |
| w34-event-c010 | supplement-src-8c8229a09f50f402 | supplement-src-8dce9acedb449fa4 | INTAKE_PRIMARY/drive_handoff |
| w34-event-c011 | supplement-src-1c4dd5d0cb317710 | supplement-src-54b52eb251742684, supplement-src-d6a80af7764ee03b | INTAKE_PRIMARY/drive_handoff |
| w34-event-c012 | supplement-src-71435359f103a21a | supplement-src-a4b473ae266da038 | INTAKE_PRIMARY/drive_handoff |
| w34-event-c019 | supplement-src-fda465f3cb8a4488 | — | PUBLIC_EXACT_MATCH |
| w34-event-c031 | supplement-src-f9fd7d2028fa37d3 | — | INTAKE_PRIMARY/local_inventory |
| w34-event-c047 | supplement-src-e1b4053303504ce3 | — | PUBLIC_EXACT_MATCH |
| w34-event-gap-aws-agentcore-memory-json | supplement-src-3be071fbc85f9159 | — | PUBLIC_EXACT_MATCH |
| w34-event-arxiv-2608-15127 | supplement-src-6f78fb828e6ec113 | — | PUBLIC_EXACT_MATCH |
| w34-event-arxiv-2608-18389 | supplement-src-c54d707262dc6b1b | — | PUBLIC_EXACT_MATCH |
| w34-event-c087 | supplement-src-1c25c5643865db39 | — | INTAKE_PRIMARY/local_inventory |
| w34-event-c104 | supplement-src-9dd925b654d5e1da | — | INTAKE_PRIMARY/local_inventory |
| w34-event-c105 | supplement-src-078288c51d39b907 | — | INTAKE_PRIMARY/local_inventory |
| w34-event-c052 | supplement-src-4adb47d7859f6b51 | — | PUBLIC_EXACT_MATCH |
| w34-event-c096 | supplement-src-40875f5b03808f54 | — | INTAKE_PRIMARY/local_inventory |
| w34-event-c099 | supplement-src-1cc7d280cc00096e | — | INTAKE_PRIMARY/local_inventory |
| w34-event-c100 | supplement-src-f1762d7cb63e8331 | — | INTAKE_PRIMARY/local_inventory |
| w34-event-c101 | supplement-src-c369118d9050c84a | — | INTAKE_PRIMARY/local_inventory |
| w34-event-c102 | supplement-src-f0cefc151b8ae04f | supplement-src-2dab60a397c0613b | INTAKE_PRIMARY/local_inventory |
| w34-event-refresh-kimi-code-cli-v038-v037 | supplement-src-4b815e1106c0b771 | — | PUBLIC_EXACT_MATCH |
| w34-event-refresh-openai-replit-gpt56-luna | supplement-src-485b9b4c75157dec | — | PUBLIC_EXACT_MATCH |
| w34-event-c004 | supplement-src-e8560ee482105592 | — | INTAKE_PRIMARY/drive_handoff |
| w34-event-c005 | supplement-src-04338bfe509479f8 | — | INTAKE_PRIMARY/drive_handoff |
| w34-event-c006 | supplement-src-4d2cb3db49666f68 | — | INTAKE_PRIMARY/drive_handoff |
| w34-event-c008 | supplement-src-dc9fb8c084a87a39 | — | INTAKE_PRIMARY/drive_handoff |
| w34-event-arxiv-2608-21100 | supplement-src-70c044a81cc5695d | — | PUBLIC_EXACT_MATCH |
| w34-event-c002 | supplement-src-e7063b0f48a3b58b | — | INTAKE_PRIMARY/drive_handoff |
| w34-event-c055 | supplement-src-d0c044832ca72006 | — | INTAKE_PRIMARY/drive_handoff |
| w34-event-refresh-openai-defenders-window | supplement-src-e0d705c234bfb764 | — | PUBLIC_EXACT_MATCH |
| w34-event-c003 | supplement-src-f4e265faad45f3c9 | supplement-src-e0c17bab514e1ccf | INTAKE_PRIMARY/drive_handoff |
| w34-event-c026 | supplement-src-12fa41dcc763f925 | — | INTAKE_PRIMARY/drive_handoff |
| w34-event-c091 | supplement-src-b659d9fb546963fe | — | INTAKE_PRIMARY/local_inventory |
| w34-event-c020 | supplement-src-aae5c77e8e6ab89b | — | INTAKE_PRIMARY/drive_handoff |

## 5. Deck / inherited citation trace (empty deck_bindings)

- Empty `deck_bindings` is used for all 5 only because each authored `deck` equals accepted Draft result/spec deck verbatim. No deck is corrected. Each package content independently cites all assigned DIDs package-locally (not relying on deck citations).
- Rederived original archive citations from `w34-draft-input-r2.json` deck_discovery_ids -> all claims on those DIDs -> matched `draft-result.json` deck_evidence_refs exactly (72/72).

| package | deck DIDs (claim count) | deck ref count | exact result match |
|---|---|---:|---|
| P1-frontier-distribution-pricing | w34-event-c017 (3); w34-event-c030 (2); w34-event-c023 (2); w34-event-c018 (2); w34-event-c040 (2); w34-event-gap-alibaba-kimi-k3-model-studio (1); w34-event-gap-alibaba-wan30-model-studio (1) | 13 | True |
| P2-agent-platform-GA | w34-event-c007 (2); w34-event-c010 (3); w34-event-c011 (3); w34-event-c012 (2); w34-event-c019 (3) | 13 | True |
| P3-enterprise-developer-surfaces | w34-event-c052 (2); w34-event-c096 (2); w34-event-c099 (2); w34-event-c100 (2); w34-event-c101 (2); w34-event-c102 (2); w34-event-refresh-kimi-code-cli-v038-v037 (2); w34-event-refresh-openai-replit-gpt56-luna (2) | 16 | True |
| P4-safety-security-governance | w34-event-c004 (3); w34-event-c005 (3); w34-event-c008 (3); w34-event-c006 (2); w34-event-c002 (3); w34-event-c055 (3); w34-event-refresh-openai-defenders-window (1); w34-event-arxiv-2608-21100 (4) | 22 | True |
| P5-infra-economics-creative | w34-event-c003 (2); w34-event-c026 (2); w34-event-c091 (2); w34-event-c020 (2) | 8 | True |

## 6. Envelope content-to-source trace (unchanged six keys)

- Six keys are exact R1/authored.json; heading line 178 equals Architecture closing heading; line 184 equals approved profile_synthesis.current_interpretation exactly; W34.md envelope parity all true. Full clause/source trace is in `weekly-fit-r2-machine.json` -> `envelope_trace`.
- Existing fields are not schema-bound in reader_body; trace distinguishes claim synthesis, limitation-scoped cautions, and editorial framing/inferences (cover deck/lede/summary sentences) so scope is reviewable without a second live file/schema.

| field | scope kinds / key trace |
|---|---|
| cover.headline | editorial title (no card statement) |
| cover.deck | sentence 1 editorial synthesis over selected packages (representative claims, 45-DID package coverage in reader_body); sentence 2 editorial inference tied to 16 limitation groups |
| cover.anchors | 5 package labels mapped to approved package order |
| frontmatter.heading/lede | title; hypothetical scenario; editorial inference from c017/c040/c020 rates/limits; editorial questions traced to mechanisms; table/decision reading aid |
| scope_notes 1–4 | approved temporal policy profile; 16 limitation groups; four-paper author-report + price condition trace; unresolved-fields editorial caution with limitation trace |
| final_summary heading | approved Architecture closing_summary.heading exact |
| final_summary ¶1 | package synthesis; specifics c017/c023/c030/c040; editorial price-comparison inference from limitations |
| final_summary ¶2 | four clause syntheses over P2/P3/P4/P5 claims+limitations (provider/researcher scope separated) |
| final_summary ¶3 | exact approved current_interpretation; editorial summary/lens/caution clauses traced; normative text not claimed as card assertion |

## 7. R2 text/binding corrections actually applied

- 1. `p1-crossregion` — Remove unbound c030 date-only/no-clock assertion (no c030 claim/limitation); c030 claims 1/2 and limitations 1/2 remain.
- 2. `p1-grok` — Narrow c023 price sentence to claim-2 supported identical pricing; remove unsupported input/output directions, unit labels, and unlabeled $2/$6; Sol paragraph untouched.
- 3. `p1-peripheral-intro` — Visible editorial label; editorial framing tied to item date/scope limitations.
- 4. `p1-bullet-c066` — Visible editorial scope label; align negative scope to c066 claim-2/limitation-1; no absence-of-community claim, no X source.
- 5. `p1-buyer-paper` — Visible editorial caution label aligned to author claim/limitations.
- 6. `p1-compare row2 cell3` — Narrow Grok row; remove unsupported amounts/directions/unit; keep claim-2 identical pricing.
- 7. `p1-table-note` — Unit applies only to Sol (c017 claim-1); remove generalized table unit; visible editorial scope label.
- 8. `p1-decision` — Visible editorial judgment label; label data-residency non-guarantee caution aligned to c030 limitation-2.
- 9. `p2-control-intro` — Scope examples not release negatives; visible editorial label; align to c087/c104/c105 limitations.
- 10. `p2-bullet-c087` — Replace release-negative wording with steady-state scope example and visible editorial labels aligned c087 lim1/2.
- 11. `p2-bullet-c104` — Visible scope label aligned c104 limitation-1.
- 12. `p2-bullet-c105` — Visible scope label aligned c105 limitation-1.
- 13. `p2-papers-intro` — Visible editorial transition label; aligns both paper limitations.
- 14. `p2-bullet-arxiv15127` — Remove AgentSysBench benchmark name and 10-representative-applications count outside statement IDs; narrow first sentence to claim-2 evaluation wording; keep claim-2/3 figures and limitations.
- 15. `p2-decision` — Visible editorial judgment label.
- 16. `p3-copilot-intro` — Separate three Copilot deployments in meaning (JetBrains/Slack/Teams); claims/date limits unchanged.
- 17. `p3-compare row3` — Separate deployments; restrict plan-detail limitation to JetBrains (only c099 limitation-2); c100/c101 have date limitation only.
- 18. `p3-decision` — Visible editorial label; remove unsupported Slack absence; restrict decision examples to Messages and Teams.
- 19. `p3-decision bindings` — Remove Slack c100 from decision after deleting unsupported Slack absence; align Messages scope limits.
- 20. `p4-kev` — Visible editorial caution label aligned to c006 limitation-1/claim-1.
- 21. `p4-supp-intro` — Visible editorial transition label; aligns to limits.
- 22. `p4-decision` — Visible editorial judgment label.
- 23. `p5-pika` — Visible editorial caution label aligned to c020 limitation-1/claim-2.
- 24. `p5-decision` — Visible editorial judgment label.
- 25. `community-note` — Root §6: no broad community absence; cite c066 only for scoped social lead; no X source/unaccepted observation.

## 8. Verification boundary

All checks are stdlib DATA checks of actual files/hashes/fields/membership/coverage. No project runtime/validator/writer/test/render/receipt/Gate/renewal execution, no Git, no network, no State/source/old-manuscript/R1 edits, no subagents. Proposal remains subject to independent semantic/editorial confirmation and Human/root decisions; no live acceptance or approval is claimed.

