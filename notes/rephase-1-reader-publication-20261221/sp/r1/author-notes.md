# SP reader-publication proposal — authoring notes

Packet: `notes/rephase-1-reader-publication-20261221/sp/`. Human readable proposal: `outputs/reader-publication-20261221/SP.md`.  
Authoritative work copy: `.rephase-1-editorial-runtime/draft-basis-scaling-real-20261213T172251Z/candidate-work` (saved Draft `DRAFT_COMPLETE`, architecture approved, publication preview pending). This work unit did not rerun Draft or open any runtime writer.

## 1. Bounds observed in this unit

- No Git command of any kind (including status/readback), no project imports/runtime validators/runtime writers, no network/install, no source or State edits, no subagents.
- No existing packet, Draft, State, Gate, checkpoint or source file was modified. Only these new files were created:
  - `outputs/reader-publication-20261221/SP.md`
  - `notes/rephase-1-reader-publication-20261221/sp/authored-data.json`
  - `notes/rephase-1-reader-publication-20261221/sp/source-map.json`
  - `notes/rephase-1-reader-publication-20261221/sp/author-notes.md`
- Read-only source inputs used: the active accepted Evidence run under `sources/SP-efficient-llm-2026/research/v2/acceptance-revisions/sp-repaired-20261112-r2/candidate/evidence-runs/dddee8c75d0247d21266adefde1c9e14c6043c90b9aaaaffba1f674ce3db7249/`, `candidate-matrix-v2.json`, `materiality-ledger.json` (revision candidate), `profile-completeness.json` (revision candidate), `candidate-selection-v2.json`, `architecture-v2.json`, `production-profile.json`, accepted Draft archive `draft/v2/interactive-drafting-synthesis-input.json` and Draft Results, plus static reading of `scripts/survey_longform_derivation_v2.py`, `scripts/survey_bibliography_access_provenance_v2.py`, `scripts/survey_longform_generated_v2.py`, `scripts/survey_longform_semantic_publication_v2.py`, `scripts/survey_reader_surface_gate_v2.py` and `schemas/longform-reader-input-v2.schema.json`.
- Static checks (not project runtime) were performed by stdlib-only code kept under `/tmp/opencode/sp-analysis/`: structural envelope check (0 errors), READER_TEXT lexical check using patterns extracted read-only from the actual surface-gate source plus derivation forbidden literals (0 hits in SP.md and in authored reader strings), ID ownership/coverage check (0 bad refs), heading-syntax check (0 issues).

## 2. Deliverables and counts

### SP.md (reader-facing proposal)

- 9 thematic sections in Drafting order, using the 9 accepted Draft headlines/decks verbatim as section titles/decks.
- 29 theme-at-a-glance rows, 22 narrative sections (48 paragraphs), 31 timeline rows, 9 synthesis blocks (18 paragraphs), 13 claim-boundary paragraphs.
- 130 Source-backed Technical Notes (one per assigned selected DID), each with title, chronology, two technical points, limitation, and a primary URL where the accepted source identification is consistent.
- 130 descriptive bibliography entries grouped by chapter, with reference dates from the accepted source access records.
- 4 qualitative, non-ranked cross-family dimensions for GLM / Qwen / DeepSeek / Kimi, each tied to selected Evidence; no numeric scores/wins, no invented lineage.
- 3-paragraph final summary (`この号の総括`).
- Coverage: 9 packages, 130 selected DIDs, **14 PRIMARY** and **116 supporting**, all 15 obligations substantively treated (2 SATISFIED: O01, O07; 13 LIMITATION), including limiting treatment for **O13, O14, O15** and the 5 residual limitations (wrong-locator amendment, full-body detail outstanding, Jev reproduction thin, AIPerf/watch models unconfirmed, per-figure/version pins outstanding).
- Public-text restrictions: no Discovery/Evidence IDs in prose, no internal stage/lifecycle/materiality/package labels, conditions and attribution attached at point of use. The reader-text scanner produced 0 BLOCKING lexical hits.

Per-package breakdown (selected DIDs in each package):

| package_id | headline | selected | PRIMARY | supporting | notes | must-cover obligations |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| p1-bottleneck | 詰まりの場所を見分ける物差し | 3 | 0 | 3 | 3 | O01 |
| p2-scaling-adaptation | 学びを安くし適応を軽くする | 19 | 0 | 19 | 19 | O02, O09 |
| p3-moe | 必要な部分だけ計算する | 15 | 0 | 15 | 15 | O03 |
| p4-attention-engram | 注意と記憶を分け持つ | 27 | 5 | 22 | 27 | O04, O13 |
| p5-decoding-testtime | 推測で速め試行で整える | 11 | 5 | 6 | 11 | O05, O14 |
| p6-precision-local | 精度を落とさず軽く持つ | 15 | 1 | 14 | 15 | O06, O07 |
| p7-serving-routing | 捌きと振り分けを整える | 16 | 1 | 15 | 16 | O08, O15 |
| p8-specialization-jev | 作らずに済ませる特化 | 3 | 0 | 3 | 3 | O10 |
| p9-capstones-measurement | 旗艦と計り方を整える | 21 | 2 | 19 | 21 | O11, O12 |
| **total** | | **130** | **14** | **116** | **130** | **15** |

PRIMARY DIDs by package (from Architecture `primary_candidate_ids`, matched via candidate-matrix):
- p4: EFF-D008, EFF-D027, EFF-D123, EFF-D125, EFF-D143
- p5: EFF-D036, EFF-D148, EFF-D149, EFF-D150, EFF-D151
- p6: EFF-D165
- p7: EFF-D154
- p9: EFF-D030, EFF-D032

Supporting DIDs are kept in their architecture role and never promoted to primary; packages without primary list use their assigned supporting/background sources as required by the approved structure.

### authored-data.json (NOT a valid `authored.json`)

- `authored-data.json` has `status: NOT_VALID_LONGFORM_REVISION_INPUT`, `not_claimed_valid: true`, an explicit blocking list, and an `authored_payload` shaped like the existing publication-authored longform revision input (`schema_version`, `issue_id`, non-empty `runner`, `cover`, `frontmatter`, `final_summary` with heading `この号の総括`, `longform_revision` with `review_reference`, `new_external_evidence: false`, 9 package rows, cross-family synthesis).
- It references every narrative/glance/timeline/technical-note Discovery ID within its assigned package (cross-family rows within the selected union); structural check reported 0 errors.
- It is **not** named `authored.json` and is not a fake valid file: see §4 for the exact unfillable/derivation constraints. The embedded payload is the strongest actually authorable structured data and can be extracted later only after the accepted-Evidence URL/provenance conflict or the contract is resolved by an authorized unit.

### source-map.json

- Source identity/hashes, method notes, counts; per-package coverage, PRIMARY/supporting roles, note counts, must-cover obligations, narrative headings.
- All 15 obligations with status/rationale, selected DIDs covering them, and unselected obligation-reference IDs recorded as not cited.
- Named O13–O15 limitations and the 5 residual limitations.
- The first incompatible predicate in matrix traversal order and the 21-record URL/provenance conflict table (accepted primary URL, source URLs, source IDs, public-URL withholding policy, card path/SHA, evidence status/materiality).
- Per-DID record table (130) and per-note authoring basis (title source, accepted URL, card path/claim count/limitation count, authored points/limitation/chronology, narrative reference paths, role).

## 3. New text vs reuse

**Reused verbatim from accepted sources:**
- 9 section headlines and 9 decks (18 strings) are the accepted Draft Result strings. They are bound by `survey_longform_derivation_v2` (`headline`/`deck` must equal the accepted Draft archive) and are not rewritten.
- Source titles, organization/author names, accepted canonical URLs and source access dates in technical notes/references come from accepted Evidence cards and matrix/record projection.
- Draft Result block paragraphs were **not** copied into SP.md; all proposal prose below the decks is newly written in natural Japanese.

**Newly authored for this packet:**
- Cover headline/deck/anchors, frontmatter heading/lede/scope notes, final summary (3 paragraphs).
- 29 glance rows, 22 narrative sections/48 paragraphs, 31 timeline rows, 9 synthesis blocks/18 paragraphs, 13 claim-boundary paragraphs.
- 130 technical notes (2 points + limitation each; chronology strings built from accepted event/published/access records or explicit special-date overrides) and the 130 bibliography lines.
- 4 cross-family comparison rows and its framing paragraphs (qualitative, non-ranked; no parameter/score numbers in the cross table).

**Technical-note support rule:**
- Each of the 130 notes has exactly 2 (or in a few cards, a second point that splits a card claim's two facts) technical points paraphrasing the accepted card's `claims`; limitations paraphrase the card's `limitations` and add only the explicit constraints below. No missing DID was dropped, no extra DID was added, no point was padded from outside the accepted card. `source-map.json` records the card path/SHA and claim/limitation counts per DID; original claim text remains in the accepted revision path.

## 4. Specific unfillable constraints (ID/evidence)

### 4.1 Exact route incompatibility: 21 selected DIDs fail accepted URL/provenance resolution

The first exact incompatible predicate in matrix traversal order is **EFF-D094** at selected-order index 13:
- `scripts/survey_longform_derivation_v2.py` `_project_longform_records_content` (function starts line 494) iterates matrix rows for selected IDs and at line 509 calls `provenance.resolve_source_access_provenance(entry["sources"], target_url, item, explicit_source_id=None)`.
- `target_url` comes from `_resolve_primary_entity` (line 324), which uses the accepted card primary entity `canonical_url` (line 341).
- `scripts/survey_bibliography_access_provenance_v2.py` requires exact URL equality: single source must equal canonical URL (error at line 95); multiple sources must have at least one URL match (error at line 102).
- Consumers blocked: `load_derivation` (needs `DRAFT_COMPLETE` / `stage:reader-publication-validation`), `build_longform_reader_input` (line 676+ never receives records), `survey_longform_generated_v2.build_receipt`/`render_main`, `survey_longform_semantic_publication_v2` two-pass materialization, and `survey_longform_publication_v2` wrapper.

All 21 affected selected DIDs (full URLs in `source-map.json` `unfillable_constraints` and `records`):

1. **Wrong-identity primary URLs (8)**:
   - EFF-D005: accepted primary `https://arxiv.org/abs/2206.06277` vs source `https://arxiv.org/abs/2209.05433` (FP8 formats)
   - EFF-D139: accepted `https://arxiv.org/abs/2308.01833` vs source `https://arxiv.org/abs/2305.10429` (DoReMi)
   - EFF-D112: accepted `https://arxiv.org/abs/2406.02032` vs source `https://arxiv.org/abs/2406.02069` (PyramidKV)
   - EFF-D061: accepted `https://arxiv.org/abs/2411.01181` vs source `https://arxiv.org/abs/2407.00079` (Mooncake)
   - EFF-D062: accepted `https://arxiv.org/abs/2308.16315` vs sources `https://arxiv.org/abs/2308.16369`, `https://arxiv.org/abs/2403.02310` (SARATHI / Sarathi-Serve)
   - EFF-D093: accepted `https://arxiv.org/abs/2503.01324` vs sources `https://arxiv.org/abs/2509.16941`, `https://arxiv.org/html/2509.16941v2` (SWE-Bench Pro)
   - EFF-D094: accepted `https://arxiv.org/abs/2406.06750` vs source `https://arxiv.org/abs/2601.11868` (Terminal-Bench 2.0)
   - EFF-D098: accepted `https://arxiv.org/abs/2404.18532` vs source `https://arxiv.org/abs/2404.06654` (RULER)
2. **Non-source official homepage (1)**:
   - EFF-D032: accepted `https://www.deepseek.com/` vs launch source `https://www.deepseek.com/en/news/v3-2-exp/`.
3. **Valid primary URL but source URL variant mismatch (12)**:
   - EFF-D008, EFF-D027, EFF-D123, EFF-D125, EFF-D036, EFF-D148, EFF-D150, EFF-D151, EFF-D149, EFF-D154 (arXiv abs landing page vs accepted PDF source URL); EFF-D030 (HF model page vs raw README at commit dba1be0); EFF-D119 (perf_analyzer repo URL vs NVIDIA docs URL).

Consequences:
- **No valid `authored.json` was emitted.** Under the existing validator no authored file can be derived while accepted Evidence records contain these URL mismatches; emitting a schema-shaped file named `authored.json` would misrepresent derivability. `authored-data.json` is explicitly marked NOT_VALID_LONGFORM_REVISION_INPUT and preserves the candidate data.
- In SP.md, the 9 wrong-identity/vague records (8 wrong-identity + EFF-D032) **withhold the primary URL** rather than presenting a false URL; their technical notes still give title, chronology, two supported points and limitation. The 12 variant-mismatch records keep the truthful accepted primary URL in the public note/reference; the trace records that the route rejects them.
- If authority later amends accepted Evidence locations or the contract admits equivalent abs/PDF/raw/docs URL forms, the `authored_payload` can be reconsidered by an authorized unit. This unit did not edit source, cards or State.

### 4.2 Named instruction constraints honored

- **EFF-D165 (PR 27742) — merged existence only**: note uses only merged existence/identity (merged 2026-08-27T19:32:31Z, 65 commits, title/scope adding Qwen3.8-Flash-Next qwen4exp implementation). It does not assert PR-reported validation, correctness, ppl/top-1/jaccard/logit-delta figures, independent rebuild or measurement.
- **EFF-D032 — launch only**: treated as 2025-09-29 V3.2-Exp official launch announcement (DSA debut, open release artifacts, API price cut); indexer equations/parity protocols are left to the body-consumed V3.2 report (EFF-D125). Accepted homepage URL is withheld; launch source URL is used only as descriptive source reference.
- **EFF-D141 (Jev alias/rate limits)**: chronology is 2026-09-20T20:50:53Z served archive (1.13.0-only; both historical aliases -> 1.13.0; later 1.14 drift post-cutoff not back-projected). 250,000 tokens/s and 1,200 requests/min are explicitly platform rate-limit caps, **not measured throughput**; no customer fine-tune/LoRA is a vendor-document statement; non-English/CJK weakness and test-on-own-content warning retained.
- **EFF-D070/EFF-D071 (Jev launch/concepts)**: 2026-09-21 served archives; vendor claims (70–500ms, 193.6x/444.6x, etc.) are labelled vendor claims with page bias admissions and no independent reproduction; RLCD internals undisclosed; group calibration does not guarantee an individual answer; text input only.
- **No API reference/calibration claims**: unselected/hold candidate D142 and community leads are not cited or quoted; calibration measurements are not asserted (only the vendor statement that group calibration is not an individual guarantee).
- **No HOLD sources cited**: all 30 non-SELECTED candidates are excluded from SP.md and technical notes. Obligation reference IDs outside the selected 130 (e.g., D004, D075, D117, D140, D142, D159–D161, etc.) are recorded in `source-map.json` as not cited; 8 wrong-locator DIDs in the selected 130 remain cited through their accepted source authority with URLs withheld where needed (D117 itself is unselected and not cited).
- **O13–O15 limitations retained**: O13 (Engram as complementary sparsity axis; Qwen-PLE relation parallel/unresolved; retrieval-precedent boundary not in selected edition), O14 (test-time compute allocation/pruning/overthinking; adaptive-TTC taxonomy and production effort-control binding not in selected edition), O15 (FrugalGPT/RouteLLM/fragility; secondary 2026 survey unification not in selected edition; formulation/pricing staleness outstanding).
- **Fixed visible-text constants**: `longform-reader-input-v2` fixes projected visible labels to English constants in `survey_longform_derivation_v2.VISIBLE_TEXT`; authored revision input cannot change them. SP.md uses natural Japanese headings as a proposal manuscript. A fully Japanese schema-projected chrome would require a contract decision outside this unit.

## 5. Remaining limitations for independent review

- Independent semantic/technical review is still required before this proposal is treated as reader-ready; this unit is author/checker side only. Reviewers should verify each technical note's two points against the cited accepted card claims, Japanese wording, condition/limitation placement, 14 PRIMARY vs 116 supporting role treatment, the qualitative unranked 4-family table, and source-reference accuracy.
- No project runtime validator/writer was executed (per instruction), so schema/derivation behavior is reported from static reading plus stdlib replication only; no PDF/TeX build was attempted (entry check records absent LuaLaTeX/HaranoAji/TeX Live), no Candidate/Preview/approval/State/Gate change occurred.
- The URL/provenance conflict (21 selected DIDs) blocks a valid derived reader input; the 9 wrong-identity/vague public URLs are withheld. This must be resolved by an authorized authority/contract decision before `authored.json` can be produced as a valid revision input.
- Technical coverage retains the original accepted limitations: full-body tables/ablations/figures/harness/version pins largely unconsumed; vendor/author claims not independently reproduced; Jev independent evaluation thin; AIPerf standalone surface unconsumed; watch models not covered; multiple soft sources remain at abstract/section/card/document scope.
