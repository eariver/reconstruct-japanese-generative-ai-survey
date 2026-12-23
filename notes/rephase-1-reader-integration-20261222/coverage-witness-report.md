# W34 / SP real-material coverage witness (DATA-only, 2026-12-22)

**Result: `DATA_BASED_COVERAGE_FIT_WITNESS_READY_FOR_PRECODE_CONFIRMATION` — not canonical approval, not implementation, not runtime/test/validator evidence.**

Observed **2026-12-22T13:39:13Z**. Packet: `notes/rephase-1-reader-integration-20261222/`. Mechanical companion: [`coverage-witness-machine.json`](coverage-witness-machine.json) — 168,602 bytes, SHA256 `c78b9c37383a46eede7ef41c6cd2f5cde913111a4727036d039b1afc4a63cba8` (full count shapes, card pins, all named exceptions and 15 fixtures).

Read as data/source only under [README.md](README.md): [prior closeout](../rephase-1-reader-publication-20261221/astra-closeout-resolution.md), [source-choice-check](../rephase-1-reader-publication-20261221/source-choice-check.md), [reader-compatibility](../rephase-1-reader-publication-20261221/reader-compatibility.md), [independent compatibility review](../rephase-1-reader-publication-20261221/independent-compatibility-review.md), [astra-resolution](../rephase-1-reader-publication-20261221/astra-resolution.md), W34/SP source maps and authored data, [SP erratum](../rephase-1-reader-publication-20261221/sp/r3-erratum.md), actual `W34.md`/`SP.md`, and accepted cards/Matrix/Ledger/Discovery/Architecture/Profile objects in `.rephase-1-editorial-runtime/draft-basis-scaling-real-20261213T172251Z/candidate-work` (`BASE` below). No Git/readback, project imports, runtime/tests, network, State/source/old-doc/manuscript edits or subagents. Only stdlib data processing; scratch in `/tmp/opencode/reader-integration-witness/`. Tool disclosure: `apply_patch` unavailable; new packet files were created with the write tool (report) and a deterministic stdlib generator written to a temporary file then copied into this new packet (machine). No existing file was edited.

## 0. Input pins and inventory stop gate

| input | bytes | SHA256 |
| --- | ---: | --- |
| `outputs/reader-publication-20261221/W34.md` | 46906 | `67e3990266c7a295682de58034eadc740b25aaa4c366fef01fc41a2d007a19dc` |
| `outputs/reader-publication-20261221/SP.md` | 199135 | `07072b3aac0bfff1f53df22e6d53b3b71b4820152fe41a7aeed446b32fdc49b6` |
| `notes/.../w34/authored.json` | 4633 | `e93eeae64dc56bccfab1c9a7c568d83c502b4b316b97a632ee14d4586811347a` |
| `notes/.../sp/authored-data.json` | 249737 | `8b6c6b94f34f26fdf996df77727f6e01ca0fe52d59b8de5d5694be1d2c95d280` |
| `notes/.../w34/source-map.json` | 326744 | `49920bd852bcc2aa8ffc8331a4e897e2813c49393f2ee4986338c044de3daf80` |
| `notes/.../sp/source-map.json` | 780407 | `2de60f347cc8e13f03e46c2b66e781b549c6224b91d79caa5d6161395f7e78c4` |
| `notes/.../sp/r3-erratum.md` | 6868 | `6324190141732d962a8d141e55b876b3c818014395d5b70ca48b068947c81743` |
| `notes/.../astra-closeout-resolution.md` | 8407 | `6ac481d6407b1b0edcb5880990b7c15bbfda4fb0918b367fd532d57ef14d90f2` |
| `notes/.../source-choice-check.md` | 9883 | `ed1c8235b0c70634dfaa2b3ddced2ea188a745cb71edd6647e961cd6405e2d16` |
| saved `raw-advance-SP/post-inventory.json` | 3246789 | `619648ea08a5b34bf6944f5a8a2cba01f8ccdde2f45900650a8ad70d50f26a16` |

Inventory recheck (before analysis): **12,354** physical files excluding `.git`; 0 missing / 0 extra / 0 SHA256 mismatch / 0 physical-mode mismatch / 0 symlinks / 0 nonregular / 0 `__pycache__`; canonical digest `d3be9564db2e4303590d7db957621930772446d438b9964c5c9be897a16f2dec` equals saved post-inventory. Stop gate satisfied; no drift. Accepted card pins: 45/45 W34 selected and 130/130 SP selected cards match both their Evidence acceptance row SHA and source-map SHA.

## 1. Text shapes and title/deck/body edits

| shape | `W34.md` | `SP.md` |
| --- | ---: | ---: |
| bytes / chars / lines | 46,906 / 21,348 / 184 | 199,135 / 101,848 / 1,853 |
| headings H1/H2/H3/H4 | 1 / 8 / 0 / 0 | 1 / 14 / 76 / 130 |
| Markdown tables / data rows | 5 / 22 | 19 / 65 (30 glance + 31 timeline + 4 cross) |
| bullet lines | 20 | 667 |
| links | 56 occurrences / 53 distinct URLs | 264 HTTP occurrences / 131 distinct URLs; 12 TOC/anchor links / 12 ids |

- **W34 authored/envelope parity:** `authored.json` has the exact six keys; cover headline/deck, frontmatter heading/lede, all 4 scope notes, final-summary heading and all 3 paragraphs (including exact `current_interpretation`) occur verbatim in `W34.md`. The polished body does not: Draft result has 51 blocks (46 authored archive + 5 `CLAIM_BOUNDARY`; types PARAGRAPH 24, BULLET_LIST 6, NOTE 6, HEADING 5, TABLE 5); **0 non-heading Draft blocks** are reproduced in `W34.md` (only 3 Draft HEADING strings occur as substrings of longer text). All 5 Draft package headlines occur only as section-heading prefixes with added proposal subtitles; **0/5 Draft decks** occur verbatim. `W34.md` adds 5 comparison tables / 22 rows, section cautions, decision examples and a community section.
- **SP authored/Draft edits:** `authored_payload` cover/frontmatter/final-summary match `SP.md`; 9/9 chapter headlines equal accepted Draft headlines; **8/9 chapter decks** equal Draft decks, with only p6 differing (display terminology correction below). Draft result has 70 blocks (61 archive + 9 `CLAIM_BOUNDARY`; PARAGRAPH 31, HEADING 9, TABLE 9, NOTE 9, BULLET_LIST 3, CLAIM_BOUNDARY 9); **0 non-heading Draft blocks** are reproduced as SP.md body; 4 Draft heading strings occur verbatim. SP.md has 9 package chapters + intro/TOC/cross-family/summary/references, 130 technical notes and 130 references; `authored_payload` shapes: 9 packages, 30 glance rows, 22 narrative sections/48 paragraphs, 31 timeline rows, 18 synthesis paragraphs, 14 claim-boundary paragraphs, 130 notes, 2 cross paragraphs, 4 cross rows, 3 summary paragraphs (Draft tables had 9 tables / 34 data rows; SP.md has 19 / 65).

## 2. Sourced links vs assigned 45/130; extra citations; shared URLs

**W34 (45 selected; all 45 have ≥1 W34.md link):**
- 53 distinct accepted URLs cited; 58 distinct accepted card source URLs exist (63 source-entry-to-DID pairs), so **5 accepted URLs are not cited** by `W34.md`: c017's `aws...bedrock-openai-gpt-56-sol-reduced-pricing`, c010's `aws...bedrock/agentcore/` and long AgentCore Payments blog URL, c011's `docs.anthropic.com/.../computer-use`, c023's `x.ai/news/grok-4-6`.
- **Extra citations beyond one-per-DID:** 10 selected DIDs have >1 distinct used URL via card sources (`c003, c010, c011, c012, c017, c018, c023, c030, c040, c102`); source-map `reader_links_used` has 57 URL-DID pairs (12 extra pairs beyond 45; 8 extra distinct URLs beyond 45). `c017` has 4 distinct card-source URLs via sharing (3 explicit in source-map reader links); counts depend on whether shared URLs are counted per DID.
- **Same URL across DIDs:** 5 used URLs each map to 2 selected DIDs — DeepSeek updates (`c022,c040`), OpenAI changelog (`c017,c045`), AWS cross-region announcement (`c017,c030`), OpenAI release notes (`c052,c096`), Alibaba Model Studio table (`gap-alibaba-kimi-k3`, `gap-alibaba-wan30`). All 5 are **within the same package**; 0 shared across packages (and 0 shared with SP). Via actual occurrence-to-card mapping: 56 link occurrences expand to 64 occurrence-DID pairs; 63 distinct URL-DID pairs.
- `c017` nuance: source-map `selected[].reader_links_used` excludes the AWS cross-region URL from c017, but c017's accepted card `sources` includes it; source-map `citations` lists both c017 and c030 for it. URL-only card mapping therefore gives c017 4 URLs and creates an extra shared URL beyond the 4 in `reader_links_used`.

**SP (130 selected; all 130 have ≥1 SP.md URL):**
- 132 accepted card source entries / 131 distinct URLs (128 single-source cards + 2 double-source); 131 distinct proposal primary+supporting URLs / 132 URL-DID pairs. All 131 SP.md URLs are in selected card sources and in proposal primary/supporting.
- 264 HTTP occurrences = 132 in technical-note sections (130 主URL + 2 関連URL) + 132 in references (130 主URL + 2 関連URL). **Extra citations beyond one-per-DID:** exactly 2 DIDs have 2 URLs: `EFF-D062` (`2308.16369` primary + `2403.02310` supporting) and `EFF-D093` (`2509.16941` primary + `2509.16941v2` supporting); 132 URL-DID pairs = 130+2. All other 128 DIDs have 1 URL.
- **Same URL across DIDs/packages:** exactly 1 URL, `https://github.com/QwenLM/Qwen3.8-Flash-Next`, shared by `EFF-D127` (`p4-attention-engram`) and `EFF-D145` (`p9-capstones-measurement`) — the only cross-package shared URL. Because of this share and the 2 related URLs, 130 DIDs produce 131 distinct URLs.
- **21 blocked records:** 109 selected have accepted entity URL == proposal primary; 21 have accepted canonical URL != proposal primary (19 single-source exact replacement + 2 editorial multi-source). Categories from existing check: 8 wrong-identity, 1 homepage/wrong-scope, 12 other URL variants/distinct locations (includes the 2 multi-source in wrong-identity count). Access dates: 115 on 2026-09-22, 12 on 2026-11-01, 3 on 2026-11-06; D030 is `2026-11-01T17:27:09Z` and must not be backdated.

## 3. W34 paragraphs/factual table rows not assignable by URL alone (do not guess)

- **8 paragraph/bullet units have URLs mapping to >1 selected DID** via accepted card sources: L22 (`c017,c045`), L24 (`c017,c030`; source-map reader-links gives only c030), L30 (`c022,c040`), L32 (`alibaba-kimi-k3,wan30`), L36 (`c022,c040`), L38 (`c017,c045`), L99 and L101 (`c052,c096`). URL alone cannot choose one DID for these units.
- **7 paragraphs have multiple URLs all mapping to one DID:** L26 `c023`, L28 `c018`, L60 `c010`, L62 `c011`, L64 `c012`, L109 `c102`, L157 `c003`. The DID is URL-unambiguous, but claim-to-source allocation is not encoded by URLs alone.
- **All 22 factual table data rows have zero inline URLs** (5 tables). Subjects by table: T1 `GPT-5.6 Solの期間値下げ`, `Grok 4.6のBedrock提供`, `BedrockのGPT-5.6広域推論`, `DeepSeek V4-Proの料金切替`; T2 `Alipayの商取引基盤`, `AgentCore Payments`, `Claude Platform`, `Slack Code`, `Mistral Agentic Search`; T3 `Computer History`, `Apple Messages連携`, `Copilotの3場面`, `Antigravityの企業対応`; T4 `ChatGPT for Teens`, `フロンティア開発の速度調整`, `ZDRとPrivate Safety Processing`, `RayのKEV追加`, `CoSnitch`; T5 `OpenRouterとStripe`, `PORTS-Pike`, `Fireflyの音声・音楽`, `Pika Audio`. Section URL context is also non-unique: Section 1 has 15 URLs / 12 DIDs including 4 shared-URL pairs; Section 2 has 17 URLs / 13 DIDs with multi-URL paragraphs; Section 3 has 8 URLs / 8 DIDs and a single release-notes URL used for both Computer History and Apple Messages (c052/c096), Copilot row spans c099/c100/c101, Antigravity has 2 URLs for c102; Section 4 has 8 URLs / 8 DIDs; Section 5 has 5 URLs / 4 DIDs. **No row-to-DID assignment is inferred from subject/order/position.**
- **No-link factual/derived paragraphs:** L5 (cover deck), L11 (front lede), L50 (table note), L52/L93/L122/L151/L172 (decision examples), L176 (community observation; saved X lead has no accepted reader URL), L180/L182/L184 (closing summary; L184 is mandated `current_interpretation`), plus scope bullets L13–16 and transitions L34/L74/L80/L103/L136. They cannot be assigned to a single reader URL without explicit binding.

## 4. SP p6 display/qualifier and D145 bibliographic title

**p6 (SP.md lines 965–969; erratum exact pins):**
- Accepted Draft headline (unchanged, also SP.md heading): `精度を落とさず軽く持つ`.
- Accepted Draft deck: `重みの量子化と活性の扱い、微調整と枝刈り、素朴な低ビットと型の定め、容れ物と実行環境が中心。手法と容れ物を混同せずに読む。`
- SP.md display deck (line 967): `重みの量子化と活性の扱い、微調整と枝刈り、ネイティブ低ビットと型の定め、容れ物と実行環境が中心。手法と容れ物を混同せずに読む。` Only `素朴な低ビット` → `ネイティブ低ビット` differs.
- p6 qualifier after erratum (line 969; equals `source-map.json /p6_scope_boundary`; absent from `authored-data.json`): `この見出しは設計目標の要約であり、量子化・低ビット・枝刈りがすべて無損失で精度を保つという主張ではない。BitNet b1.58の同等性は3B規模、GPTQでは重みを3〜4ビットに量子化した際のパープレキシティの悪化が小さかった、SparseGPTは非構造50〜60%の一発疎化、MXは8ビット未満学習で最小損失、GGUF品質は提供者測定という各報告の範囲であり、精度保持は手法・ビット幅・モデル規模・タスク・校正/評価条件に依存する。`
- Authored payload keeps a shorter glance row (`見出しは設計目標の要約であり、無損失を一律に主張しない。…`) and shorter claim-boundary text, not the full qualifier; current generated package rendering has no field for a standalone p6 qualifier paragraph.

**D145 (accepted card SHA `8f16062781936c1c38db70e91f2dd9076380988a9ea7ef64e416abd370c36b19`):**
- Accepted entity/artifact `canonical_name`: `Qwen N-gram vs Engram lineage assessment (Qwen3.8-Flash-Next repo)`.
- Accepted source `src-1`: title `Qwen N-gram vs Engram lineage assessment (PARALLEL_OR_UNRESOLVED_LINEAGE)`, URL `https://github.com/QwenLM/Qwen3.8-Flash-Next`, class `PRIMARY_REPOSITORY`, accessed `2026-09-22T15:00:00Z`, published `2026-08`.
- Proposal display title (SP.md note heading line 1532 and reference line 1839): `QwenLM/Qwen3.8-Flash-Next (GitHub repository)`; packet role metadata `supporting` (not an accepted card role rewrite). Current `_resolve_primary_entity` takes entity `canonical_name` for `record["title"]`, so current bibliography would emit the accepted entity title, not the proposal display title.
- Same pattern for D094 (accepted `Terminal-Bench: Benchmarking…` vs proposal `Terminal-Bench 2.0: Benchmarking…`) and D157 (SP.md reference title `Router-LLM fragility analysis（EACL 2026 Findings、要約範囲）` / author prefix `EACL 2026 Findings（会議録、著者情報は取得範囲外）` vs accepted entity `Router-LLM fragility analysis (EACL 2026 Findings)` / organization `EACL 2026`): 3 reference-title diffs and 1 reference-author diff against accepted entity fields.

## 5. Envelope fit: what a URL fix still does not solve

**Weekly:** current authored envelope is exactly `{schema_version, issue_id, runner, cover, frontmatter, final_summary}` (`survey_weekly_derivation_v2.py:190-223`); `build_reader_input` (:419-520) builds package blocks/headlines/decks from accepted Draft result/spec and rejects extra keys/body overrides. `W34.md` cover/frontmatter/final_summary are expressible; the polished body, 5 tables/22 rows, 20 bullet lines/cautions, community section, decision examples and section-heading subtitles are **not** expressible by `authored.json` or by fixing Discovery/URLs. `W34.md` is not generated-path output.

**Longform:** `authored_payload` shape matches current projection requirements (7 top-level keys, 4 `longform_revision` keys, 7 package-row keys, 6 technical-note keys), but even after the 21 URL mismatches are fixed, the following proposed content is not expressible in the current envelope/renderer:
- D062/D093 both-URL supporting citations and related-URL lines (note schema has one `primary_url`; SP.md 関連URL lines at note lines 1345/1503 and reference lines 1823/1835 are absent from authored payload);
- p6 display deck correction (package deck comes from accepted Draft result; `longform_revision` package row has no deck override) and the exact p6 qualifier paragraph (absent from authored payload; current generated renderer has no standalone package-intro field);
- D145/D094 bibliography display-title and D157 reference title/author annotations (current bibliography derives accepted entity `canonical_name`/`organization`; `record["title"]` at `survey_longform_derivation_v2.py:959`; bibliography schema fields only `title,author,url,urldate`; no published-date or related-URL field);
- structured multi-source selection metadata (`proposal_multi_source_selections`, `proposal_source_selection`, `evidence_bindings`) sits outside `authored_payload`;
- cross-family comparison rows carry only one row-level `discovery_ids` array; no per-family DID mapping exists in the schema.

## 6. Cross-family mapping and 15 requirements

- SP cross-family: 4 comparison rows (9, 9, 11, 12 DIDs; all selected; union 28) and 2 paragraphs (4, 6 DIDs; all selected). Package distribution: row1 all 9 in p4; row2 p2 2/p4 4/p9 3; row3 p2 1/p3 1/p4 3/p5 2/p6 1/p7 3; row4 p4 8/p9 4. Approved p9 purpose names four models non-ranked (`V4.1とQwen3.8-NextとKimiとGLM-5.3をランクなし4機として…`); schema row keys are `dimension,glm,qwen,deepseek,kimi,discovery_ids` (single row-level list). **No per-family DID mapping is invented from title/name similarity.**
- 15 obligations `EFF-O01…O15`: **2 SATISFIED** (`EFF-O01`,`EFF-O07`), **13 LIMITATION**. Architecture has the same 15 obligation IDs across 9 packages as 15 unique `(package_id, requirement)` pairs, covering all 15 profile-completeness obligations. All **130** selected DIDs occur in at least one obligation's selected union; unselected obligation references exist in profile completeness but are not cited (source-map selected lists exclude them). Selected-incident counts: O01 3, O02 19, O03 15, O04 31, O05 12, O06 19, O07 6, O08 26, O09 5, O10 3, O11 26, O12 15, O13 3, O14 4, O15 3 (per-obligation package coverage is in machine). No padding or evidence strengthening is required; this is coverage structure, not semantic PASS.
- W34: 10 Architecture must-cover requirements + 2 reader requirements (`FINAL_SYNTHESIS`, `WEEKLY_COMMUNITY_MOVEMENT`).

## 7. Actual counterexamples (compact)

- **C01–C05 W34 shared URLs:** c017/c030 cross-region, c052/c096 release notes, c022/c040 DeepSeek updates, c017/c045 OpenAI changelog, Alibaba kimi-k3/wan30 table — all URL-to-DID many-to-one; source-map `reader_links_used` vs accepted card sources differ for c017/c030.
- **C06 W34 time:** c096 `observed_at=2026-09-08T15:34:01Z`, source `accessed_at=2026-09-08T23:00:00Z`, `published_at=2026-08-20T00:00:00Z`; c040 updates source also accessed `23:00:00Z`. Preserve recorded access dates; no invented event precision.
- **C07 W34 invalid unselected entity URLs:** c092/c093 entity canonical URL is non-HTTP `sources/2026-W34/intake/working-set/sol-discovery-event-inventory-v0.2.md` while card sources are HTTP; unselected 364 (`PARTIAL=348, NEEDS_MORE=8, VERIFIED=8`; `CONTEXT=354, HOLD=10`).
- **C08 SP first refusal:** D094 accepted entity `https://arxiv.org/abs/2406.06750` vs sole accepted source `https://arxiv.org/abs/2601.11868` (`supplement-src-46c4106a61d8b9cb`, accessed 2026-09-22); matrix selected index 13; 21 blocked.
- **C09 SP multi-source:** D062 (`2308.16369` + `2403.02310`) and D093 (`2509.16941` + `2509.16941v2`), both source IDs in card, both accessed 2026-09-22T14:00:00Z; no structured primary; related lines only in SP.md/reference.
- **C10 SP D145 title:** accepted entity/source/proposal titles differ (see §4); source URL/ID/access unchanged.
- **C11 SP p6 display/qualifier:** accepted Draft deck vs SP.md display deck diff; full qualifier only in SP.md/source-map, not authored payload.
- **C12 SP shared GitHub URL** across D127 (p4) and D145 (p9); 131 unique for 130 DIDs; 264 occurrences.
- **C13 SP D157 reference annotation:** SP.md reference title/author annotations differ from accepted entity; current bibliography cannot emit them.
- **C14 citation extras:** W34 56 occurrences/53 distinct vs 45 DIDs (57 reader_links pairs/12 extra pairs; 5 unused accepted URLs); SP 2 supporting URLs (D062/D093) plus 1 shared URL across DIDs/packages.
- **C15 unselected guards:** W34 364 unselected (including c092/c093); SP 30 unselected (`PARTIAL=30`, `CONTEXT=24, MATERIAL=6`; includes D117 entity URL `2004.12918` vs source `2004.12993`); none promoted/cited/dropped.

## 8. Named fixtures for later pre-code confirmation

Full `input/evidence/expected/refusal` JSON is in the machine `fixtures[]`; compact names:

1. **F01 `inventory_no_drift`** — saved inventory/candidate-work; exact 12,354 match, canonical `d3be…`; expected proceed, refuse any drift/symlink/nonregular.
2. **F02 `w34_effective_root_and_selected_url_mapping`** — root 369 / effective 439 / matrix 409 / selected 45; 45/45 card entity URL present, 17 locator-equal vs 28 non-public (16 Drive + 12 local), c092/c093 invalid unselected; expected preserve both Discovery roles and selected provenance; refuse root replacement, intake-as-URL, unselected promotion.
3. **F03 `w34_url_sharing_blocks_url_only_assignment`** — 5 shared URLs + 8 ambiguous units; expected explicit claim/section binding; refuse one-URL-one-DID.
4. **F04 `w34_paragraph_and_table_url_alone_underdetermined`** — 5 tables/22 zero-URL rows, 8 ambiguous/no-link factual units; expected leave unresolved absent binding; refuse subject/order/position inference.
5. **F05 `w34_body_and_authored_envelope_gap`** — six-key authored vs W34.md body/tables/subtitles; cover/front/closing parity; expected separate body-carrying decision; refuse body override/extra keys/Draft rewrite.
6. **F06 `w34_time_precision_and_access_dates`** — c096/c040/c017/c022 cards; expected recorded access dates/date-only limits; refuse backdating/mirror authority/X lead as clock.
7. **F07 `sp_21_url_mismatch_exact_binding`** — 130 cards; 109 exact / 21 blocked (19 single exact + 2 multi); first D094; expected exact accepted source URL/source_id/accessed_at; refuse pattern/title/order/rewrite.
8. **F08 `sp_multi_source_d062_d093`** — both source IDs/URLs/dates; expected explicit authority primary/supporting; refuse one-element/order/title/sidecar/untracked proposal metadata.
9. **F09 `sp_p6_display_deck_and_qualifier`** — Draft deck vs SP.md display deck; exact qualifier; expected distinct records and no Draft rewrite; refuse losing qualifier/claiming envelope carries it.
10. **F10 `sp_d145_d094_d157_bibliography_title_author`** — accepted entity/source/proposal/reference differences; expected accepted entity bibliography fields unless explicit override; refuse title similarity/domain/role rewrite.
11. **F11 `sp_envelope_gaps_beyond_url_fix`** — supporting URLs, p6 deck/qualifier, bibliography titles/annotations, reference dates, multi-source metadata, per-family mapping; expected smallest explicit format decision; refuse passing proposal as valid authored/sidecar/cramming.
12. **F12 `sp_cross_family_and_15_obligations`** — 4 rows/2 paragraphs/28 union DIDs; 15 obligations/pairs, all 130 covered; expected non-ranked selected-union binding and exact pairs; refuse ranking/unselected/title-based family mapping.
13. **F13 `same_url_across_dids_and_extra_citations`** — W34 5 intra-package shared URLs/10 multi-URL DIDs/5 unused URLs; SP 1 shared URL across packages/2 supporting URLs; expected per-DID citations preserved; refuse collapse/drop.
14. **F14 `unselected_and_guard_integrity`** — W34 364 unselected + SP 30 unselected incl D117; expected selected-only projection with all-row integrity; refuse promote/drop/cite/repair accepted bytes.
15. **F15 `sp_access_date_and_temporal_boundary`** — D030 2026-11-01T17:27:09Z and date distribution 115/12/3; expected actual access date; refuse backdate to as_of/publication date.

## 9. Boundary

This report is a data-based coverage/fit witness for pre-code confirmation only. It does not approve a reader surface, decide the W34 body route, select D062/D093 authority, authorize schema/format changes, materialize TeX/PDF, run validators/writers/tests, edit accepted cards/State/Draft/old documents/manuscripts, or claim semantic/quality/audit/adoption/savings PASS. Preserve the saved 4daf working data and current proposals; stop for the next Human/pre-code decision.
