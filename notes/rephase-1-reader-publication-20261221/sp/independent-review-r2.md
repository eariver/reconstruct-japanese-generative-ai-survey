# SP reader-publication r2 — author-independent reassessment

Packet: `notes/rephase-1-reader-publication-20261221/sp/`  
Reviewed route: **SP-efficient-llm-2026 only**. R1 preserved under `sp/r1/` (hashes match prior independent review); W34 out of scope.  
**Scoped verdict: `BOUNDED_R2_REVIEW — R1 TEXT/TRACE CORRECTIONS VERIFIED; RESIDUAL BLOCKERS OPEN; NOT READER-READY / NOT A FORMAL PASS`.**

This is a bounded author-independent reassessment, not runtime validation, approval, or a formal PASS payload. No manuscript, earlier evidence, packet evidence file, card, State, or source was edited. Only `independent-review-r2.md` and `independent-review-r2-machine.json` were added under `sp/`.

## 1. Exact bytes inspected vs checks

### Exact revised bytes inspected

- `outputs/reader-publication-20261221/SP.md` — 1,853 lines, 199,775 bytes, SHA256 `8a68dacef9bb0b4e234aedc0b140547427f701c08da905c92b32636bfd124ed1` (full R2 text; diffed conceptually against R1 and read targeted changed sections; no wholesale re-read of unchanged irrelevant evidence).
- `notes/rephase-1-reader-publication-20261221/sp/authored-data.json` — SHA256 `ac785b832f69dd02f218ffe399bfca5b88b09d0cbe3e88195398cd17a8f9a5e3`.
- `notes/rephase-1-reader-publication-20261221/sp/source-map.json` — SHA256 `ef7eb4b1e5d137807c97ca08d74aa70853a849e4580a6321556b6e0ea7a8756c`.
- `notes/rephase-1-reader-publication-20261221/sp/author-notes.md` — SHA256 `ccd075e5ac742c05e34227f76e0d8d8da9e9f4361f8c8a5b3edda4242b752b29`.
- `notes/rephase-1-reader-publication-20261221/sp/r2-change-log.md` — SHA256 `c057f9a009e33d28d2da2c4e877bce7794ab250953dc3d878501009da72dd82f`.
- `notes/rephase-1-reader-publication-20261221/astra-resolution.md` §3 (editorial corrections/bibliography choices) — SHA256 `883a45df1a76eabb8d845f91d6911d448d20ad0cef15ff2a32996d27ba992b78`.
- `sp/r1/` preserved files: all four SHA256 values match the prior independent review/R2 `r1_sha256`.
- Accepted 130 card JSONs at `source-map.json` records' `card_path`; 21 `evidence_bindings` source entries; their 21 task JSONs; the supplement manifest and all 30 manifest Raw rows; 11 task `source_records` raw paths. All were inspected read-only at their actual candidate-work paths.

### Read-only stdlib checks (no project imports)

- All 130 card paths exist and card SHA256 values match accepted Evidence results (0 mismatches).
- 130 notes/130 references; titles/points/limitations/chronologies in SP.md match `authored-data.json` and `source-map.technical_note_basis` (0 mismatches); bibliography URLs/dates match all 130 records (0 mismatches); 260 points/130 limitations unique.
- Roles/statuses/obligations unchanged: 9 packages, **14 PRIMARY / 116 supporting** (matches Architecture via candidate-matrix), 15 obligations = **2 SATISFIED (EFF-O01, EFF-O07) + 13 LIMITATION**, 5 residual limitations unchanged and equal R1/accepted completeness.
- **21 evidence bindings verified real:** 21 entries = 19 `EXACT_ACCEPTED_SOURCE_URL` + 2 `EDITORIAL_MULTI_SOURCE_PRIMARY` (D062, D093); 23 source entries; all card source IDs/URLs/publication+access dates match card sources; all 21 task files exist and task SHA matches both package task SHA and card `basis.task_sha256`; task discovery IDs and authority supplement source IDs match; manifest SHA matches `source_identity.supplement_manifest_sha256`; **30/30 manifest Raws** exist with matching SHA/byte count; **23/23 binding Raws** match; 11/11 task source-record raw paths exist.
- **Rendered links/dates verified:** all 21 exact primary URLs (+ both supporting URLs for D062/D093) appear in the corresponding note and bibliography line; source-specific publication/access dates appear for each source entry (where `published_at` is null, no invented publication date). Zero old wrong canonical URLs rendered (D005 `2206.06277`, D139 `2308.01833`, D112 `2406.02032`, D061 `2411.01181`, D094 `2406.06750`, D098 `2404.18532`, D062 `2308.16315`, D093 `2503.01324` all absent); D032 homepage URL not promoted as source.
- Removed R1 terminology/boilerplate phrases: 0 occurrences of `群ドロップアウト`, `勾配付き`, `学習前の効率`, `素朴な低ビット`, `雷のような索引器`, `非侵襲`, `滑走窓`, `吸着トークン`, `検査点化`, `良品率`, `足場`, `実況付き`, `日程`, `監視対象`, `現在の版に留め`, `参照URLはPDFで`, `参照した書誌情報のURLは別資料`, `書誌同定の確認待ち`, `書誌同定の確認中`, `16B/8B`, `8B/16B`, `OVERULING`.
- **p6 deck drift verified:** all 9 headlines remain exact Draft strings; 8/9 decks are exact Draft decks; p6 only is changed from accepted `素朴な低ビットと型の定め` to display `ネイティブ低ビットと型の定め`. `source-map.packages[p6].accepted_draft_deck` preserves the original, `sp_md_display_deck` holds the display text, `deck_reused_verbatim_from_draft_result: false`, `sp_md_deck_author_side_terminology_correction: true`; `author-notes.md` §§0/1/3 and `r2-change-log.md` explicitly disclose it; preserved r1 files carry the original bytes. Other 8 packages show `deck_reused_verbatim_from_draft_result: true` and accepted==display.
- `authored-data.json` remains non-valid proposal data: `status: PROPOSAL_FOR_FUTURE_SOURCE_SELECTION_NOT_VALID_UNDER_CURRENT_CONTRACT`, `not_claimed_valid: true`, `proposal_only: true`, `current_accepted_source_change: false`.

**Not executed / not inspected:** raw publisher PDFs/HTML/supplement bodies beyond the manifest/Raw hashes and accepted card claims already read; project runtime/imports/validators/writers; Git status/log/HEAD or any Git command; network; TeX/PDF; live State/Gate/Preview/Freeze/Release; subagents. No fake validation/approval. `astra-resolution.md` §4 contract refusals remain separate from this proposal review.

## 2. R1 finding disposition (bounded)

| R1 finding | R2 status | R2 evidence / residual |
| --- | --- | --- |
| F1 D032/D126 launch vs excerpts | **Corrected** | D032 note/narrative now describes Raw-confirmed announcement scope, qualifies DeepSeek DSA debut, cites exact launch URL + 2026-09-22; D126 remains search-excerpt/API-doc supplementary; D032 “本文未取得” removed. Minor: reader prose uses internal-sounding `Raw` 3 times (see R2-M4). |
| F2 CED prefill/decode order | **Corrected** | All four places now “符号化（前処理）8B・復号（デコード）16B”; no `16B/8B` or `8B/16B` bare forms remain. |
| F3 terminology / H2O category | **Corrected** | All prior mistranslations absent (`Group DRO（分布ロバスト最適化）`, `採点用（評価用）プロンプト`, `事前学習（pretraining）`, `ネイティブ低ビット`, `Lightning Indexer（稲妻型索引器）`, non-intrusive wording, H2O eviction category, glossary terms, `スケジューリング`). Minor reader-facing `選択外` 3 times (R2-M4). |
| F4 D145 title/source | **Corrected** | D145 title/bibliography now `QwenLM/Qwen3.8-Flash-Next (GitHub repository)`; lineage labeled `本稿の系譜整理`, searched-negative/non-exhaustive limitation retained; accepted card title remains in source-map. |
| F5 D030/D119 exact URL | **Corrected** | D030 raw README URL + `dba1be0` + 2026-09-10/2026-11-01; D119 NVIDIA docs URL + 2026-09-22; bibliography matches; old landing/repo URLs not displayed. |
| F6 21 URL cases | **Corrected at proposal/rendered level** | 8 wrong-identity + 1 homepage + 12 variants all use exact accepted source URLs with source-specific dates and source_ids/task/Raw bindings; no withheld URLs or canonical substitutions; old canonical URLs absent from reader text. Current-contract blocker remains (see §4). |
| F7 D062/D093 multi-source | **Corrected per Astra §3** | D062 primary SARATHI (2308.16369) + supporting Sarathi-Serve (2403.02310), both URLs/dates in note+ref; D093 primary abs identity (2509.16941) + v2 full text HTML, both URLs/dates; Pro Verified named with body outside acquired scope. Residual authored-data payload field gap (R2-M6). |
| F8 D154/D150/D151/D131 | **Corrected** | OVERRULING with GPT-4 baseline; Qwen2.5-Math harness + temp/top-p/N/max tokens; comparable + λ=1.0; D131 hedge + named HF transformers doc. Minor D123/D125 unit/eval wording (R2-M1/M2). |
| F9 primary context/D165 | **Corrected** | D008 baselines/2.6 bound; D027 48B/3B; D123 45T/1-of-4/1-of-8; D125 Gemini-3.0-Pro/2025-11-10; D164 B200/n=2; D165 labelled merged-existence/change-range only. Minor R2-M1/M2/M3. |
| F10 cross table | **Corrected** | GLM row now `大規模モデル（744B総・40B活性）`; DeepSeek row lists per-document mechanisms; still 4 qualitative non-ranked dimensions with selected-union IDs and no scores/wins. |
| F11 p6 absolute headline/bounds | **Corrected in text; deck drift disclosed** | Headline retained (Draft-bound) and scope paragraph added after deck + glance row + claim boundary, with concrete bounds; p6 display deck drift is explicitly separated from preserved accepted deck in source-map/notes/r1 (see §3 and blocker §4). |
| F12/F13/F14 generic points/boilerplate/minor | **Substantially corrected** | 56 generic P2s rewritten/split or labeled `本稿の整理`/`本稿の系譜整理`; old URL boilerplate/withheld phrases zero; D054/D157/D036/D094/D002/Scale AI period corrected. Residual low-severity wording notes R2-M1–M5. |

## 3. p6 deck drift and archive distinction (verified)

- `notes/.../sp/r1/SP.md` and all r1 files are byte-identical to R1 (hashes match); accepted authorizing archive is not overwritten. `source-map.json` records the original authorized Draft deck verbatim (`accepted_draft_deck`) and the manuscript display deck separately (`sp_md_display_deck`), with explicit false verbatim / true author-side-correction flags. `author-notes.md` §1 and §3 and `r2-change-log.md` state the proposal Markdown is intentionally not a byte-identical Draft-deck projection.
- **No hidden drift found in the other 8 packages**: their accepted decks equal SP.md display decks verbatim; only p6 differs by the single disclosed term `素朴な`→`ネイティブ`.
- **Residual contract blocker:** if the future generated reader surface requires exact equality to the authorized Draft deck, this display correction cannot be derived unchanged; a contract decision or an authorized route must decide whether the manuscript display variant is allowed. This is explicitly recorded, not silently passed as archive equality.

## 4. Residual blockers (not resolved by R2 text corrections)

1. **Current contract still fails on the 21 provenance records before loading authored input.** First refusal remains EFF-D094 (`survey_longform_derivation_v2.py:509` → `resolve_source_access_provenance` lines 95/102 exact URL equality); 19 single-source proposals and 2 multi-source choices are reader-proposal selections, not live Core authority or accepted Evidence changes. No valid `authored.json` exists or is claimed; a future supported reader source-selection change (and explicit authority selection/route decision for D062/D093) is required.
2. **p6 display-deck drift vs exact authorized Draft-deck binding** (§3): accepted original preserved and distinguished, but generated projection compatibility is unresolved.
3. **Authored-data multi-source handoff gap (R2-M6):** `authored-data.json` technical notes carry only `primary_url` (plus textual arXiv IDs); D062/D093 supporting URLs, source_ids and dates live in `source-map.proposal_supporting_urls`/`evidence_bindings` and are correctly rendered in SP.md/bibliography. A future renderer consuming only the authored payload's `primary_url` would drop the second link/date; it must consume the source-map bindings or the contract must extend the payload field. Not a current manuscript-rendering failure, but a real integration requirement before generated output.
4. **No runtime validation/approval/TeX/PDF/State/Preview change** occurred; residual source-scope limitations (card/abstract/section scope, per-figure/harness/version pins, vendor non-reproduction, Jev thin evaluation, AIPerf/watch out-of-scope, canonical locator amendment deferred) remain as stated. This is not a formal PASS or reader-ready certification.

## 5. New low-severity issues found in R2 (none block the R1 corrections)

- **R2-M1 (D123 unit ambiguity, `SP.md:602`):** `890B/tokをV4-Flash比1/4` reproduces the card's ambiguous `890B/tok` notation; D030 says `890バイト/トークン`. Safe fix: write `890バイト/トークン（カード/TB表記は890B/tok）` consistently; avoid implying 890 billion tokens.
- **R2-M2 (D125 eval attribution, `SP.md:656`):** `高計算の変種Specialeは同じ評価でGemini-3.0-Proと同等と主張する` — card claim says V3.2-Exp Elo parity with V3.1-Terminus (2025-11-10 evals) and Speciale reaches Gemini-3.0-Pro parity with 2025 IMO/IOI/ICPC/CMO golds (high-compute variant); “同じ評価” is not explicit for Speciale. Safe fix: `高計算の変種SpecialeはGemini-3.0-Proと同等と主張する（2025年IMO/IOI/ICPC/CMO金メダル水準）`, or state the exact shared eval only if pinned.
- **R2-M3 (D039 source-attribution nuance, `SP.md:905`):** `配備経路として文書化されている` slightly attributes to the vLLM docs page whose body card limitation says not fetched; limitation already hedges downstream corroboration. Safe fix: `本稿では…配備経路として位置づける（文書頁本文は未取得、下流記録で補強）`.
- **R2-M4 (reader Japanese usability, `SP.md:1439,1488,1490` and `1364/1388/1409`):** `Raw` (3 occurrences) and `選択外` (3 occurrences) are internal/editorial terms in reader-facing prose. Replace `Raw` with `公式発表の告知本文/保存本文`, and `選択外` with `本稿では扱わない`/`本稿の対象外`.
- **R2-M5 (minor duplication/passive wording):** p6 scope caution is repeated nearly verbatim in three places (after deck, glance row `見出しの範囲`, claim boundary); optional consolidation to one main paragraph plus short boundary cross-reference. `AIPerfの単独製品としての姿は確認されていない` (`SP.md:1510`) can read as existence-negative; card says “no standalone product surface was located”; safer `本稿の参照範囲では確認できていない`. Source-map D093 `selection_note` contains the combined D062/D093 wording mentioning SARATHI; `editorial_multi_source_choices` is clear, but `selection_note` could be per-DID clean.
- **R2-M6 (handoff/integration, see blocker 3):** authored payload lacks structured supporting URLs/source_ids for D062/D093; source-map/evidence_bindings/SP.md are correct and complete.

## 6. Obligations / cards / role verification (R2)

- **All 130 cards** still covered by 130 notes (one per assigned DID), 130 bibliography entries, all card paths/SHA verified; no selected DID dropped/added; notes/points/limitations/chronologies match authored-data and source-map basis. 14 PRIMARY / 116 supporting unchanged and matching Architecture; matrix/status/materiality unchanged.
- **All 15 obligations** remain represented: 2 SATISFIED (EFF-O01, EFF-O07), 13 LIMITATION; descriptions/statuses match accepted profile completeness; residual 5 unchanged; O10 (Jev) and O13/O14/O15 limitations remain present in reader text. No new obligation or card has been added/removed.
- Source-level limitations remain truthfully stated; no new raw acquisition or independent reproduction is implied.

## 7. Scope boundaries

No Git command, network, project import/runtime, live State/Gate/Preview/Freeze/Release mutation, approval, TeX/PDF, subagent, or manuscript/earlier-evidence edit occurred. All checks are static text/card/hash/binding comparisons; card-level only for publisher claims. This review does **not** issue a formal PASS payload; R2 corrections are verified within the stated proposal/card/hash scope, and the blockers in §4 remain for an authorized follow-up.
