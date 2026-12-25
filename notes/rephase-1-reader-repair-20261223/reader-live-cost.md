# Reader live cost — bounded analysis (2026-12-24)

**Status: `ANALYSIS_ONLY / NO_PROJECT_CALLS`.** This unit wrote only this packet file. It made no project imports/calls/tests, no runtime/probe rerun, no Git/network/subagent, no State/Profile/data/source edit, and no cleanup. Source facts below are read-only inspection of the current author copy `.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work` plus stdlib file/hash/JSON reading of the preserved working data and existing notes. No new runtime acceptance, speedup, or READY approval is claimed.

## 1. Actual prior original vs current immutable file coverage

Content comparison (read-only, excluding `.git`/bytecode; no Git command used):

- Preserved 4daf source copy `.rephase-1-editorial-runtime/draft-basis-scaling-real-20261213T172251Z/candidate-work`: **12,354** regular files (same count as saved setup inventory).
- Current reader-repair copy: **12,358** regular files. Relative to 4daf: **9 changed, 4 added, 0 missing**; all other **12,345** files are byte-identical.
- Current changed/added files and bytes/SHA256:

| Path | 4daf bytes → current bytes | Current SHA256 |
| --- | ---: | --- |
| `scripts/survey_evidence_v2.py` | 158,943 → 172,426 | `7485767dae4e51d4a1a78c2b71fe09930697e68c1ab268fc4a16be2da62a1638` |
| `scripts/survey_weekly_derivation_v2.py` | 57,323 → 131,109 | `a2c86ba2b8616a15e38d36f00d8c86dac8c4c36cd6289263cdb079bd521bd62a` |
| `scripts/survey_weekly_semantic_publication_v2.py` | 8,233 → 14,046 | `caf9b4691431cfbcbae5103c77e9a54c6c84e18c7ef3f19d9a89714181767a6c` |
| `scripts/survey_longform_derivation_v2.py` | 70,866 → 107,106 | `fdf5a2b54cf6788cfa18ef653fa4f37bf0d66e2e11fa4aa80f9007e9426f368c` |
| `scripts/survey_longform_generated_v2.py` | 44,642 → 48,891 | `3717c4f1c93a8cf1b6fe1f84e56235abbe8f381eda8951a8400dfd99cdf82312` |
| `scripts/survey_reader_surface_gate_v2.py` | 114,436 → 116,372 | `1fda4ed21405a21fb3d2dc5ff2529cca2d658debb993e8cf37591294ad612923` |
| `scripts/survey_versioned_renewal_source_v2.py` | 144,597 → 144,916 | `dbfba349d680c8a1e5b93a5b0d210ed4d3c49a97dd5ac987c31ba0f071982146` |
| `schemas/reader-surface-input-v2.schema.json` | 5,676 → 7,192 | `cea487fe781e39d92ce652e44ae6eefcdb7d9eff7e171e1efcbe2536be7a2441` |
| `schemas/longform-reader-input-v2.schema.json` | 10,624 → 11,117 | `5ec24c97614c8fc2bf1a85b1d48fb68657fbf0d3cbc6a6a6f04d284a5df17de1` |
| `tests/test_reader_integration_weekly.py` | new → 76,751 | `eb555d3a863572ea9d087e8b013a5e8145739abbf8c68e8d60373f5413eaa176` |
| `tests/test_reader_integration_longform.py` | new → 80,166 | `9ec7b034beed6c30479dc51196b48b7883da28bd967a5788b6a3c4c3b510f7f7` |
| `tests/test_reader_integration_scanner.py` | new → 22,203 | `041d204efef72c52abc2feb9b6f89e77c786b8245e7effcf53350e5583f3bc42` |
| `tests/test_reader_integration_renewal.py` | new → 95,535 | `3826ce7f9e66728b19613c522eade6dd45cf05b9577b220b0adad182f17d4a8a` |

Coverage qualifications:

- Weekly correction pins (`weekly/correction/changed-pins.json`) match current bytes for its five files; Longform correction pins (`longform/correction/pins.json`) match current bytes for its five files; scanner source/test current hashes match the independent route review pins.
- **Current renewal source/test bytes do not match** `renewal/source-pins.json` (`survey_versioned_renewal_source_v2.py` recorded 144,716 B / `956a6129…`, current 144,916 B / `dbfba349…`; `test_reader_integration_renewal.py` recorded 50,692 B / `41aba6a3…`, current 95,535 B / `3826ce7f…`). Those later edits are outside the recorded renewal packet and outside this cost plan.
- `independent-route-review.md` is `CHANGES_REQUIRED` on the earlier pins (F1–F7). The current Weekly/Longform correction bytes are post-review and have no final independent source-review binding here.
- Saved 4daf original, both DRAFT_COMPLETE States, accepted archives/approvals/reviews, and all other working data are unchanged by this unit. This file-content comparison is not a fresh Git/DB/inode certification.

## 2. Exact repeat trace in the current copy

Actual data (read-only): W34 is `DRAFT_COMPLETE`, PREARCH triplet record `sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/checkpoint/record.json` (`73ab28ea…`), 5 architecture packages; Evidence acceptance 409 results, Screening 439 records / 12 batches, Discovery root 369 / effective 439. SP is `DRAFT_COMPLETE`, PREARCH record `…/sp-repaired-20261112-r2/checkpoint/record.json` (`2a528ed5…`), 9 packages / 130 selected / 132 bib keys; Evidence 160 results, Screening 165 / 4 batches, Discovery root/effective 165.

### 2.1 One `weekly.load_derivation` call — 22 full State validations

`scripts/survey_weekly_derivation_v2.py:2165-2355`:

1. `agent.validate_agent_state` at `:2177` — **1** (the `:2172` call is only for pending `VALIDATED_DRAFT` path; skipped for DRAFT_COMPLETE).
2. `low.resolve_research_authority` at `:2190` — **1** full PREARCH graph proof (does not call agent State validation).
3. `accepted()` at `:2225-2249`. For actual PREARCH data, `evidence`/`materiality` roles use `_low_artifacts`; the remaining calls each invoke `agent.resolve_checkpoint_artifact` (or `_resolve_checkpoint_artifact` with pending_basis) and therefore each repeats **full `_validate_agent_state`**:
   - architecture 1; draft synthesis-input/result 2; 5 packages × (draft-package + draft-result) = 10; selection candidate-matrix 1; discovery 1; reader_body screening 1; reader_body selection candidate-selection 1 → **17**.
4. `resolve_evidence_screening_basis` in `with runtime_tool.current_stage_basis_override()` at `:2308-2315`. Under the override (`survey_agent_tool_v2.py:42-152`), patched `core.verify_state_basis` calls `agent.validate_agent_state` on every nested package-basis validation:
   - `validate_evidence_acceptance` → `validate_evidence_package_basis` (patched core + nested patched `screening.validate_package_basis`) **2**, then its direct `validate_screening_acceptance` **1**; plus bridge's direct `validate_screening_acceptance` **1** → **4**.
5. Total per actual W34 `load_derivation`: **22 `_validate_agent_state`**. Each loops the three PREARCH checkpoints (`evidence`, `materiality`, `completeness`) over the same record, and `_validate_checkpoint_record` (`survey_agent_control_v2.py:770-916`) calls `_validate_prearchitecture_core_proof` → `low.check_supersession_record_from_paths` → `_verify_adopted_graph_full` for each name. So one loader call executes **66 full PREARCH graph proofs** inside State validation, plus the **1** explicit LOW resolver = **67**, and **110** legacy checkpoint validations (22 × 5: discovery/screening/selection/architecture/draft).

The Weekly semantic-publication pass calls `load_derivation` twice — initial `:185` and freshness re-derive `:211` in `survey_weekly_semantic_publication_v2.py` — so the observed ≈**44 full State validations per Weekly writer pass** are exactly **22 × 2** (before any READY/receipt/readback work).

### 2.2 One `longform.load_derivation` / readback call — 27 full State validations

`scripts/survey_longform_derivation_v2.py:2001-2082`, `_derive_authority_context` `:1777-1998`:

1. One initial `agent.validate_agent_state` at `:2019` (or `:2063` for readback).
2. `low.resolve_research_authority` at `:1804` — 1 graph proof.
3. `accepted()` at `:1846-1875`: architecture 1 + synthesis-input/result 2 + 9 packages × 2 = 18 + selection candidate-matrix 1 + discovery 1 → **23** per-artifact agent calls (evidence/materiality use LOW).
4. `_longform_records_core` at `:992-1042` enters `current_stage_basis_override()` at `:1018` and calls live `validate_evidence_acceptance` (`:1019`): evidence package basis → 1 State, nested screening package basis → 1 State, then its direct `validate_screening_acceptance` → 1 State = **3**.
5. Total **27 `_validate_agent_state` per Longform load/readback** = **81** internal PREARCH full graph proofs + **1** explicit LOW = **82**, and **135** legacy checkpoint validations (27 × 5). The Longform publication path calls `load_derivation` once (`survey_longform_semantic_publication_v2.py:291`), matching the observed ≈**27 per Longform pass**; receipt replay via `survey_longform_generated_v2.py:871` uses `load_derivation_for_readback` and pays another 27.

### 2.3 Where the time actually is

- Per-artifact `agent.resolve_checkpoint_artifact` repeats the **whole** `_validate_agent_state` (State schema/profile/legacy compatibility/history/approval/controller, all passed checkpoint validations, all 3 PREARCH full proofs, revalidation resolution) instead of only resolving one artifact.
- Each `_validate_agent_state` itself re-proves the **same** PREARCH record three times because evidence/materiality/completeness share the same path+SHA. It also performs `resolve_active_publication_revalidation` (cheap here because pointer is null on actual DRAFT_COMPLETE).
- `current_stage_basis_override` turns every nested package-basis check into another full State validation. Actual W34/SP package bases retain historical `basis.state_sha256` values (W34 evidence `d7ac…` vs current State `9c105…`, screening `6994…`; SP evidence `180d…` vs State `6f43…`, screening `c680…`), so the historical wrappers do trigger; that allowance must be preserved through the existing content predicates, not suppressed.
- Saved timing observations (not new measurements): `agent.validate_agent_state` alone **98.204 s** (0 errors, saved diagnostic); next `resolve_checkpoint_artifact('screening')` did not complete within the remaining 180 s-probe budget; earlier 300 s live probe never reached checkpoint completion. Prior SP READY diagnostic completed in **27.98 s**; W34 READY diagnostic hit its **85 s internal alarm** (exit 124 under 90 s outer timeout; not a completed timing). No standalone timing exists for one `resolve_research_authority` or one content bridge; no extrapolated wall guarantee is made.

## 3. Shortest proposed scope (existing owners only)

No new module/schema/family/closure/config/Contract8 edit; no global cache, no pass object, no verified dict/flag. Keep public `agent.resolve_checkpoint_artifact`/`validate_agent_state` and LOW `resolve_research_authority` behavior unchanged for all existing callers.

### 3.1 Bulk resolver in `survey_agent_control_v2.py` only

Add one private bulk helper (e.g. `_resolve_checkpoint_artifacts_bulk(repo_root, cfg, state, requests, pending_basis=None)`) and factor the existing post-State tail of `_resolve_checkpoint_artifact` (`:1159-1326`) so single and bulk resolution share the same per-checkpoint/artifact code. It must:

1. Run strict `_validate_agent_state(repo_root, cfg, state, pending_basis)` **once** (same function/errors as today).
2. Resolve active/pending revalidation **once** (`_resolve_publication_revalidation(..., live=True)` when pending_basis is None, else `live=False`), same error surface as the single resolver.
3. Group requests by checkpoint. For each distinct requested **non-PREARCH** checkpoint:
   - keep the generic PREARCH role gate (`validation`/`freeze`/`release`/`publication_preview` pinned to a PREARCH record refuses `DM022_WRONG_FAMILY`), unknown checkpoint refusal, pending-validation-output-upstream refusal, and `core.CHECKPOINTS` membership;
   - run existing `_validate_checkpoint_record(...)` **once** with the same `active_revalidation` and `pending_basis` arguments (preserving pending replacement semantics/error text);
   - load the strict checkpoint record once, preserve producer/checkpoint-set/`_artifact_map`/unique artifact/`_revalidation_row_path`/live rehash/versioned active projection (`validation` + 7 active roles) checks; return the same per-artifact envelope keys (`checkpoint`, `checkpoint_path`, `checkpoint_authority`, `checkpoint_record`, `artifact`, `artifact_path`).
4. **Never** route PREARCH checkpoint/role requests through this legacy bulk tail; readers obtain PREARCH artifacts only from the single verified LOW result. If a PREARCH record is present under a wrong role, keep the same wrong-family refusal (no fallback).
5. Returned map/list is plain local data for this invocation only; no module-level state, no token accepted by any public API, no caller-supplied verification.

For the reader batch, static requests are enough: `architecture` (`issue-architecture`), `draft` (its declared synthesis/package/result artifacts, or exact names derived from architecture after resolving; resolving all draft rows avoids a second State pass), `selection` (`candidate-matrix`, plus `candidate-selection` only where used), `discovery` (`discovery-acceptance`), `screening` (`screening-acceptance`). No per-artifact State validation.

### 3.2 Both readers: one strict State + one LOW + bulk legacy resolution

`scripts/survey_weekly_derivation_v2.py::load_derivation` and `scripts/survey_longform_derivation_v2.py::load_derivation` / `load_derivation_for_readback`:

- Execute strict State validation once per loader invocation via the bulk path (pending path in Weekly keeps its exact `_PendingPublicationBasis` discovery/build sequence; pending/versioned semantics unchanged).
- Execute `_low.resolve_research_authority(root, state_path)` once; keep its full proof and the readers' existing strict return-shape checks (kind/reason/exact 3 checkpoints/4 NamedRefs/parsed artifacts/lineage triplet/checkpoint_path), artifact path containment and live SHA re-hash. Use its parsed artifacts for PREARCH evidence/materiality/completeness/edition-views and remove the per-package legacy resolver loop's repeated State validation.
- Resolve legacy checkpoint artifacts (architecture, draft, selection, discovery, screening as needed) through the one bulk call. Preserve artifact envelope values/names exactly so `accepted_refs` and surface outputs remain byte-identical.
- Do not call `agent.resolve_checkpoint_artifact` or `agent._resolve_checkpoint_artifact` per artifact inside readers; leave the public single resolver unchanged for other consumers.
- Keep exact current behavior for LEGACY family: its evidence/materiality/etc. are legacy checkpoints resolved by bulk; the content path below must pass the existing legacy fixture tests unchanged.

### 3.3 Replace recursive live package validation with existing content cores

After strict LIVE State once and LOW once, the accepted upstream graph is already admitted. Do not run `validate_evidence_acceptance`/`validate_screening_acceptance`/`resolve_evidence_screening_basis` live again, and do not use `current_stage_basis_override` in the readers. Use the existing State-free shared content functions:

- Root/effective context: resolve legacy `discovery-acceptance` and `screening-acceptance` through the bulk/checkpoint artifacts; read the pinned Discovery marker via existing `discovery.validate_acceptance_content` (existing F3 correction); read/pin the marker-declared root JSONL and derive `root_records`/`root_path`; derive canonical State path from validated Profile `paths.source_root` + config `state_authority.authoritative_filename` (same existing rule used by LOW/renewal); set expectations `{issue_id, research_profile, canonical_state_path}`.
- Call existing `evidence.resolve_evidence_screening_basis_content(...)` **once** per reader with the checkpoint-bound `accepted_screening_path`, `accepted_discovery_path`, the declared checkpoint marker SHA (`accepted_discovery_sha256`), pinned root records/path, and the pinned Evidence acceptance path. This is the same State-free function already used by renewal and already enforces: Evidence acceptance/package pins and SHA binds, package fields/files/contract/prompt checks, Screening acceptance/package digest/counts/identity, marker schema/records/graph/X, root JSONL exactness, DIRECT/DERIVED effective basis/expansion, canonical State path identity (`basis.state_path == expectations.canonical_state_path`), and every Evidence task/result/card and View closure. It preserves the historical package-state-SHA allowance via path identity + acceptance/package SHA binds (the old override wrapper's allowance) without calling `agent.validate_agent_state` or current HEAD/State recursion. No historical predicate is dropped.
- Weekly:
  - `reader_body`: feed bridge `acceptance` and normalized `screening_basis` into existing `prepare_weekly_reader_content` (already calls existing matrix/card/projection content checks) exactly as today; no live `resolve_evidence_screening_basis`.
  - legacy/no `reader_body`: feed bridge `acceptance` into existing `_records_from_authorities_content` (all-row legacy projection) with the same matrix/ledger/discovery docs; keep legacy bytes identical.
- Longform:
  - Feed bridge `acceptance` into existing `_longform_records_content` (the renewal-shared State-free core) with parsed matrix/ledger/discovery and authored input; it preserves package/task/selection/matrix integrity, `_preflight_evidence_tree`, archive authorization, and the F4/F5 predicates. Keep `_longform_records_core` public/private behavior for any other caller unchanged if not routed by readers.
- This removes **all** reader-path `current_stage_basis_override` nested State validations; historical package validation remains **one** content pass per loader (the content bridge internally runs its existing evidence/screening/effective checks), not suppressed.

### 3.4 Freeze pins before validation and before return/write

- At reader entry, after lexical containment checks, capture DATA pins `(label, lexical/path, expected_SHA/byte_count where declared, observed bytes SHA/size)` for the files the reader will trust: State file, Profile, authored input; all State-referenced checkpoint record files/declared artifact+review-result refs used; PREARCH record's declared request/report/proof/decision/retention-plan/profile/parent/anchors plus fixed `revision_root/retention/state-before.json` / `revision-manifest.json`; Discovery acceptance marker/root JSONL; Screening acceptance/package (and package-declared batches/results); Evidence acceptance/package/tasks/results/cards/views/supplement manifest+Raw closure as already enumerated/pinned by the existing content core. Reuse existing `_capture_phase_pins`/`_recheck_phase_pins`/ancestor checks where appropriate; no arbitrary recursive `path` crawler and no rebaselining.
- Parse from pinned bytes where already done by existing helpers; after all validation and before returning context, recheck the reader pin set and the returned content sources (no drift between State validation, LOW, bulk resolution, content bridge, and record projection). Preserve existing content-helper internal pins/rechecks for package/raw closure.
- Writers: extend the existing Weekly `_capture_authority_pins`/`_verify_authority_pins` and Longform `_snapshot_inputs`/`_recheck_snapshot` to include the new resolved reader authority/input files that are not in `accepted_refs` (without changing receipt schema/accepted_refs public shape). Keep the existing two-load Weekly freshness re-derive and Longform pre-write snapshot/scan-before-mkdir/write checks; any drift refuses before any write and preserves partial evidence per existing rules.

### 3.5 Current / LEGACY / pending preservation and admission boundaries

- Current PREARCH DRAFT_COMPLETE: strict State once + one LOW + one content bridge, no role weakening; exact same artifact/approved bytes and surface outputs.
- LEGACY family: LOW returns `LEGACY` shape; bulk resolves legacy checkpoints; content bridge validates the same accepted package/screening/discovery graph; keep legacy byte-identical surface/item behavior and `accepted_refs`.
- Pending `VALIDATED_DRAFT`: retain the Full `_PendingPublicationBasis` creation/recheck, `_validate_agent_state(..., pending_basis)` live=False revalidation, pending validation artifact not upstream authority refusal, and pending row replacement semantics. Do not cache/reuse pending basis across calls.
- Versioned/editorial active projection remains in the public agent resolver (`resolve_checkpoint_artifact`/`_resolve_checkpoint_artifact`); bulk shares its post-State code and must retain the 7-role projection and PREARCH wrong-family refusals for regression callers. No reader route accepts a pending publication as active authority.
- No new import edge beyond existing route modules unless already allowed by the current closures (`survey_agent_control_v2` already imported by both derivations; `survey_evidence_v2`/`survey_screening_v2`/`survey_discovery_v2` already used or control-bound); check both G76 import guards/closure sets and return to root if an actual new edge appears.

### 3.6 Proper READY gate and source-ready gate

- Runtime: the normal writer READY gate is `low.require_research_operation_ready(repo_root, state_path)` (strict PREARCH completion + guard absence; never a reader load result, never a hash-only/shape-only substitute). Existing normal writer paths keep entry and prepublish/pre-first-write calls (`survey_reader_surface_gate_v2.evaluate_reader_surface_gate` when writing, `survey_reader_publication_v2`, `run_semantic_publication_v2_interactive_base` entry/prepublish). Note for root: current new `survey_weekly_semantic_publication_v2.py` and `survey_longform_semantic_publication_v2.py` do not call this READY gate; if they are the active writer route, that is a separate writer-admission gap to close in their owner, not something this cost plan silently treats as covered, and reader loaders themselves remain read-only. Do not use the optimized one-time reader validation as a READY substitute.
- Source/implementation readiness: the current packet's independent route review is `CHANGES_REQUIRED`; the corrected current pins (section 1) require a fresh independent bounded source/test review and pin freeze before any implementation or actual live PREARCH run. This analysis does not grant that gate.
- No live probe/run is authorized or performed here; earlier 300 s probe remains historical evidence only.

## 4. Distinctive predicate preservation (no suppression)

| Distinctive predicate | Preserved by planned path |
| --- | --- |
| Strict State schema/lifecycle/profile/history/approval/controller/pending-basis binding; strict LEGACY/PREARCH role classification | One unchanged `_validate_agent_state` call in bulk resolver |
| PASSED checkpoint record, producer/checkpoint set, artifact map uniqueness/path/SHA/review result, versioned 7-role projection | Shared bulk post-State tail + one `_validate_checkpoint_record` per requested legacy checkpoint; public single resolver stays strict |
| PREARCH same-record triplet, kind/reason/operation/boundary, exact 4 artifacts, lineage, SELF/proof/report/decision/request/retention/COPY/manifest, own-epoch commit/Contract8/root D+S/screening expansion/content | Single unchanged LOW `resolve_research_authority` + existing reader strict result checks/live rehash; no second LOW and no PREARCH fallback |
| Evidence/Views/Materiality/Completeness full content, package contracts/tasks/results/cards/views, supplement manifest+Raw closure, Screening batch/digest/coverage, DIRECT/DERIVED expansion, Discovery marker/root X graph | Existing State-free content bridge (`resolve_evidence_screening_basis_content`) and existing `prepare_weekly_reader_content`/`_records_from_authorities_content`/`_longform_records_content`; same content cores already shared by renewal |
| Historical accepted package state-SHA drift allowance | Content cores enforce canonical State **path** identity + acceptance/package copy SHA binds (same effective allowance as the existing wrapper); no live State/HEAD recursive check, no state-SHA equality suppression beyond that explicit historical basis semantics |
| F3 genuine marker SHA/root JSONL pinning and forged-root refusal | Content bridge required `accepted_discovery_sha256`/root records/path + marker/root revalidation retained |
| F2/F4/F5 archive/draft correspondence, exact source membership, qualifier/coverage closure | Existing reader validation/content helpers retained unchanged |
| Authored/input/State/checkpoint/package freshness before return and write | Reader pin capture/recheck + existing writer freshness/pin/snapshot checks extended to resolved inputs |

## 5. Counts after change and timeout assessment

Per normal `load_derivation` / readback after the shortest plan (actual W34/SP):

| Measure | W34 Weekly current → planned | SP Longform current → planned |
| --- | ---: | ---: |
| `_validate_agent_state` calls | 22 → **1** | 27 → **1** |
| PREARCH `_verify_adopted_graph_full` via State triple loop | 66 → **3** (unchanged 3 inside one State) | 81 → **3** |
| Detached LOW full graph proofs | 1 → **1** | 1 → **1** |
| Per-artifact agent resolver calls | 17 → **0** | 23 → **0** |
| Bulk legacy distinct checkpoint rechecks | 0 → **5** (max; State also validates them once internally) | 0 → **5** (max) |
| Override nested live package State validations | 4 → **0** | 3 → **0** |
| State-free content validations | existing override calls → **1 bridge + reader content checks** | existing override calls → **1 bridge + content checks** |
| Weekly writer pass (2 loader calls) | 44 → **2 State + 2 LOW** plus artifacts/content | N/A |
| Longform writer pass (1 loader call) | N/A | 27 → **1 State + 1 LOW** plus content |

Optional second bounded step only if measurement requires it: dedupe the identical same-record PREARCH triplet proof **inside one `_validate_agent_state` invocation** (local per-call map keyed by `(path, sha256)`; all three roles still checked, same content/proof result) — would reduce the 3 internal full-graph proofs to 1 (State call ≈ one-third of its current PREARCH work). Do not add this unless needed/approved because it touches global state validation repeat semantics; pin recheck before return/write must remain. No global cache/token.

Timeout honesty with actual counts/observations (no guarantee):

- The saved one-call `validate_agent_state` cost is **98.204 s**. The new plan keeps one such full State validation per loader call (unless the optional triplet dedupe is separately selected), adds one LOW full proof and one content pass; standalone LOW timing is unmeasured, so a single planned loader cannot be promised under 300 s from current measurements, though its call count drops by ~22×/27×.
- **Weekly semantic-publication pass calls `load_derivation` twice** (freshness): after the plan it still pays 2 × (one State + one LOW + content), i.e. at least 2 × ~98 s State work plus LOW/content/scans/writes before any READY gate. The normal READY gate separately measured SP 27.98 s and W34 did not complete within its 85 s alarm. Therefore a Weekly writer run under the existing 300 s timeout is **not demonstrated/likely infeasible** by count alone; even single-load read-only W34 needs a real bounded measurement after implementation. This is a count/honesty assessment, not a new wall prediction. Longform writer has one loader call in this route, but receipt/readback/replay adds another load and READY gate, so each operation must be measured separately.
- Do not rerun the historical 300 s probe to settle this; future validation requires a separately authorized bounded operation after source review/gate.

## 6. Regression oracles for a later authorized implementation unit (not executed here)

1. **Actual R2 parity (real accepted W34/SP data, isolated copy, no root writes):** W34 loader surface/records/accepted_refs exactly match current content-helper witness (45 selected, 57 bib keys 45+12, 5 packages, 60+1 blocks, 5 tables/22 rows, root 369/effective 439, acceptance 409, c017/c096 URLs/dates); SP loader surface exactly matches (9 packages, 130 selected, 132 bib keys 130+2, 160 acceptance, root/effective 165, 21 selections, p6 qualifier); scanner clean on generated surfaces; legacy six-key Weekly and legacy Longform outputs byte-identical; `load_derivation_for_readback`/receipt replay exact.
2. **Repeat-count oracle (behavior + real counters, not mocks passing):** instrument actual calls during one loader invocation on real W34/SP fixture: 1 `_validate_agent_state`, 1 `low.resolve_research_authority`, 0 per-artifact agent resolver calls, 0 reader `current_stage_basis_override` calls, 0 live `validate_evidence_acceptance`/`validate_screening_acceptance`/`resolve_evidence_screening_basis` calls; one content bridge; actual returned values have real validated bytes. Also assert two sequential loads perform fresh validation (no global cache/cross-call reuse).
3. **State/checkpoint admission negatives:** invalid/guarded/pending State; lifecycle/profile/history/approval/controller drift; missing/extra/duplicate checkpoint/artifact/review; PREARCH wrong-role at validation/freeze/release; PREARCH triplet mismatch/4th ref missing/proof/report/request/retention/COPY/manifest/own-epoch drift; versioned active projection regression; pending-validation output as upstream refusal; LEGACY family control with exact old semantics.
4. **Content/admission negatives:** forged root_records vs accepted root JSONL; wrong marker SHA/path/bytes; Screening/Evidence acceptance/package/task/result/card/View/supplement Raw/effective expansion tamper; matrix/ledger/selection/architecture/archive correspondence; unselected/HOLD promotion refusal; all existing F2/F4/F5/F6/F7 negatives and clean controls.
5. **Pin/freshness negatives (no writes):** mutate each reader pin category after validation before return (State/Profile/authored, checkpoint record/artifact/review, PREARCH request/report/proof/decision/retention/COPY/manifest, Discovery marker/root, Screening package/batches, Evidence tasks/results/cards/views/supplement Raw, selection/archive) → refuse with no context return/write; mutate between initial and fresh Weekly re-derive or before Longform pre-write snapshot → refuse, no new files, pre-existing outputs/bytes preserved; missing/aliased/symlink targets refused.
6. **Writer/scanner/receipt oracles:** scan-before-mkdir and scan-before-first-write; existing-surface mismatch/refusal preserves pre-call file set; materialize-surface-only vs full publication; subject/identifier grouping by primary DID; receipt validation/replay; generated Longform source receipt; README/closure/source pins before/after; no new module/import/closure/schema/config.
7. **READY gate:** real `low.require_research_operation_ready` entry and prepublish refusal for guard/incomplete completion on writer paths; read-only reader path never treated as write permission; no stub PASS.
8. **Immutability:** compare pre/post hashes of saved 4daf data, State/Profile/approvals/Draft/archives/reviews and tested source pins; preserve failures/partial evidence.

## 7. Return points before code

- Confirm the exact source scope: `survey_agent_control_v2.py` (private bulk resolver + shared post-State tail), `survey_weekly_derivation_v2.py`, `survey_longform_derivation_v2.py` (loaders/content path/pins), and writer pin hooks in `survey_weekly_semantic_publication_v2.py`/`survey_longform_semantic_publication_v2.py`; tests in the existing new test files. If any required caller/dependency cannot be covered without a new import/schema/closure or a reader-local weaker validator, return to root before code.
- Confirm whether the optional local same-triplet PREARCH dedupe inside one `_validate_agent_state` is included after the first real timing; not presumed here.
- Confirm the writer READY-gate ownership/placement for the new Weekly/Longform semantic publication routes if they are used as normal writers; do not treat reader validation as READY authority.
- Any future live PREARCH verification requires the source-review/READY gate above and a separately authorized bounded operation; no probe/test/implementation is started by this packet.
