# SP R3 revision independent recheck — 2026-12-26

**Verdict: `RECHECK_PASS_MATERIALIZATION_PENDING`.** Independent pre-materialization check of the authored
`longform-input-r3.json` and the expected corrected SP surface derived in memory. This is **not** a formal
semantic review, approval, State/Gate change, or publication execution. R2 surface and its failed review are
retained; R3 must still be materialized and receive a fresh formal pre-TeX review against actual new bytes.

Method/scope: read-only `stdlib python3 -B` inspection of actual pinned files; no project imports/execution,
no writer, no Git commands, no network, no subagents, no runtime/source edits. Only this `sp-revision-recheck.md`
was written. Formal review record intentionally not authored.

## Pins independently verified

| item | bytes | SHA256 |
| --- | ---: | --- |
| R2 input `notes/rephase-1-reader-integration-20261222/longform-input-r2.json` (also candidate-work `execution/reader-repair/longform-input-r2.json`, byte-identical) | 223,592 | `0947cf7ede5b067d9e74e1ad54e3e6b819564ed26b1041862451f48b54f95af8` |
| **R3 input** `notes/rephase-1-reader-source-20261226/longform-input-r3.json` | 224,133 | `647c6e6125269a47e503d9397235188cb529b626274217b7f91a87ad176899aa` |
| baseline surface candidate-work `sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json` | 256,255 | `a475848ba0828a1d2398ed03889148390891b52a3fd7783e2415cbfb2be0b3b0` |
| **expected corrected surface** (in-memory only; not written) | 256,796 | `28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411` |
| D151 local PDF `.../external/evidence-supplement/raw/sp17-overthinking-v1.pdf` | 531,162 | `c4254e531f3ab61bc5979357f6d8f0988f5c413f8d96f8d906ababb2c7e7ad3d` |
| accepted revision input `.../research/v2/acceptance-revision-inputs/sp-repaired-20261112-r2.json` | 389,945 | `1587dbb7930ffcb0aef4c3aa62fa0ee3b8b91463b1366233a58a711785955c7c` |
| accepted r2 candidate completeness `.../sp-repaired-20261112-r2/candidate/profile-completeness.json` | 34,249 | `b43786099456346b2eaf6f6f63f9636b5407aeedb8ba2c77840bac9adc915757` |

Both R2 and R3 input files round-trip exactly through `json.dumps(obj, ensure_ascii=False, indent=2) + "\n"`
(UTF-8); applying the 22 packet substring replacements to parsed R2 reproduces parsed R3 and its exact bytes
`647c6e…`. R3 is not present in candidate-work; baseline SP surface is still `a475848b…` (256,255 B); no
expected corrected surface file exists in the workspace.

## All 22 R3 changes — exact diff and F01–07 evidence

Actual recursive leaf diff R2 → R3 is **exactly 22 leaf paths**, no additions/removals/other changes; every
change is a single exact substring replacement with `before_full`/`after_full` matching packet
`sp-correction-machine.json` and mapping to the same leaf under `packages...` on the surface. Grouping:

- **F01 (1 change, `F01-a`)** `packages[3].narrative_sections[2].paragraphs[1].text`:
  `次章` → `「2026年型フラッグシップの配置と来歴」`. Exact heading exists once in p9
  (`packages[8].narrative_sections[0].heading`), and that section's paragraph 2/EFF-D145 carries the Qwen
  n-gram/Engram lineage statement; p4's pointer now lands on the actual topic. PASS.
- **F02 (1 change, `F02-a`)** `packages[5].narrative_sections[0].paragraphs[2].text`:
  `前章・次章` → `「低精度の型と学習目的」「系列混合と2026年の旗艦」「2026年型フラッグシップの配置と来歴」`.
  All three headings exist exactly once in p2/p4/p9 respectively: p2 section 0 covers FP8 formats and
  DeepSeek-V3 FP8 mixed precision (EFF-D005/D006); p4 section 1 covers the Qwen preview/production
  distinction and V4.1 learned FP4 global KV (EFF-D127/D123); p9 section 0 covers the V4.1 card's 552B+196B
  Engram/MXFP4/MXFP8/FP4 KV and the Qwen n-gram lineage (EFF-D030/D145). Navigation now points to actual
  destination topics. PASS.
- **F03/F04 (2 changes, `F03-a`, `F04-a`)** `packages[4].technical_notes[3].technical_points[0]` and
  `packages[4].narrative_sections[1].paragraphs[3].text`: both confidence-interval passages now say
  `反転比（正解から誤答への変更回数÷誤答から正解への変更回数）の95%信頼区間` (and repeat `反転比` for 6K).
  Exact accepted EFF-D151 record is VERIFIED/MATERIAL and states 8K 95% CI [1.21,1.68] above 1.0 and 6K CI
  [0.71,1.05] straddling; local raw PDF Table 3 (`Bootstrap confidence intervals for flip ratios`) gives 8K
  1.42 [1.21,1.68] and 6K 0.87 [0.71,1.05], Table 2 defines the ratio as negative/positive flips
  (correct→incorrect ÷ incorrect→correct), matching the new wording. Both fields contain the label; no point
  estimates are added (1.42 and 0.87 occur nowhere in R3/expected surface); no other 95% CI passage remains
  unlabeled. PASS.
- **F05 (2 changes, `F05-a`, `F05-b`)** p9 `narrative_sections[0].paragraphs[2].text` and EFF-D081
  `technical_notes[4].technical_points[0]`: `4方面の改良として` → `4方面の改良のうち`. Accepted EFF-D081
  says "four-aspect upgrade with micro-block QSA, Muon optimizer assignment, and a scaling-law refit";
  the three named items are unchanged and no fourth item is invented. No `4方面` occurrence exists in
  `theme_at_a_glance[0].text` (confirmed against baseline); the two changes are the only actual occurrences.
  Note: the earlier R2 review's F05 mention of theme_at_a_glance did not correspond to baseline text; the
  packet correctly changed only the two actual fields. PASS.
- **F06 (11 changes, `F06-a`…`F06-k`)** p2 synthesis + claim boundary + limitations for EFF-D005, D139, D112,
  D061, D062, D032, D093, D094, D098. Accepted r2 completeness residual limitation states canonical Discovery
  locators for D005/D061/D062/D093/D094/D098/D112/D117/D139 remain wrong-identity bytes (supplement is citing
  authority; amendment deferred); accepted D032 says the bound homepage locator carries no technical authority
  and cites nothing, and its launch page is the authority. New reader-facing wording (`URL表記が別資料を指す
  不一致が残る件は未解消である`, plus p2 synthesis/boundary, and D032's top-page-only detail retained) keeps the
  unresolved mismatch limitation, removes the unseen `書誌側の正規URL`/`修正を保留` meta phrasing, and weakens
  no accepted constraint. All 11 target fields changed; no accepted Evidence/DID/URL/bibliography change.
  PASS.
- **F07 (5 changes, `F07-a`…`F07-e`)** `滑走` → `スライディングウィンドウ` (p4 narrative; accepted EFF-D026
  compress-select-slide and note's existing term); `流れ作業の生成` → `ストリーミング生成` (p4 narrative and
  EFF-D110 note; accepted D110 "streaming generation"); `処理系の振り分け` / `処理系` → `ディスパッチャ
  （実行系の割り当て）` (EFF-D106 note and matching p2 narrative; accepted D106 "co-designed with the
  dispatcher and CUDA caching allocator"). Meaning/attribution preserved. PASS.
- **F08/F09 not edited:** shared cover strapline/English visible labels and bibliography metadata remain
  unchanged; actual diff contains no such fields. PASS.

## Full alternate precision / term scan

Occurrence counts (substring occurrences in all strings; "strings" in parentheses for the multi-occurrence
`書誌側` case = 11 strings, 13 occurrences):

| term | R2 input | R3 input | expected surface |
| --- | ---: | ---: | ---: |
| `書誌側` | 13 | 0 | 0 |
| `修正を保留` | 9 | 0 | 0 |
| `正規URL` | 11 | 0 | 0 |
| `次章で扱う` / `前章・次章` | 2 / 1 | 0 / 0 | 0 / 0 |
| `4方面の改良として` | 2 | 0 | 0 |
| `4方面` | 2 | 2 (`4方面の改良のうち`) | 2 (`4方面の改良のうち`) |
| `滑走` | 1 | 0 | 0 |
| `流れ作業` | 2 | 0 | 0 |
| `処理系の振り分け` / bare `処理系` | 1 / 2 | 0 / 0 | 0 / 0 |
| `反転比` | 0 | 2 strings (both D151 fields) | 2 strings |
| `1.42` / `0.87` | 0 / 0 | 0 / 0 | 0 / 0 |

Remaining `章` occurrences are not broken navigation: p2 `後章の注意機構` points later to p4 attention;
p6 `異種実行（第3章参照）` retains an accurate chapter-3/p3-moe reference for KTransformers (not one of
F01–F07; unchanged); other hits are `文章生成`. No `前章`/`次章` remain. `正規` remains only in `正規化`
(unrelated normalization footnote wording). `保留` zero. New terms `スライディングウィンドウ` (6),
`ストリーミング生成` (2), `ディスパッチャ（実行系の割り当て）` (2), and `4方面の改良のうち` (2) are present
without alternate old tokens.

## Unchanged bindings / structure / envelope

- R2→R3 leaf diff contains exactly the 22 text leaves above; no package IDs/order, discovery_ids,
  deck_discovery_ids, theme/timeline/synthesis/claim-boundary bindings, roles, bibliography, URLs, authors,
  or structure changed. Package order (`p1…p9`), 9 packages/22 narrative sections/130 technical notes
  identical; note-DID sequence hash identical (`96ae4c57…`); cover/frontmatter/final_summary identical
  (surface final_summary keeps its existing `placement` key; heading/paragraphs equal R3 input).
- Non-reader envelope preserved: `runner=packet-only-sp-reader-publication-r2-20261221`,
  `longform_revision.review_reference=pending-independent-review-sp-reader-publication-r2-20261221`,
  `new_external_evidence=false`; `schema_version=2.0-rc1`, `issue_id=SP-efficient-llm-2026`.
- Baseline surface → expected surface leaf diff is exactly the same 22 mapped paths; all 22 expected
  surface leaves equal their R3 input leaves; all other baseline surface leaves (including bibliography,
  visible_text, cover/frontmatter/final_summary, IDs/keys/bindings) are unchanged. No unexpected fields.
- R2 input remains unchanged in candidate-work (`0947cf…`); baseline R2 surface remains `a475848b…`; R3
  input is only in the notes packet; expected corrected surface was not written.

## Expected new hash against old

Baseline surface bytes `json.loads` round-trip exactly to `a475848b…` / 256,255 B via
`json.dumps(obj, ensure_ascii=False, indent=2) + "\n"` (UTF-8). Applying exactly the 22 mapped substring
replacements to the baseline surface object in memory and serializing with the same canonical serializer
gives **256,796 B / `28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411`** (+541 B), matching
the packet pin; leaf diff is exactly 22 and no non-target differences exist. Input R2→R3 likewise
223,592 → 224,133 B (+541 B), `0947cf…` → `647c6e…`. The old surface hash is unchanged on disk; expected new
hash is independently reproduced, not materialized.

## Limits / next required step

No formal semantic review was authored (surface not materialized). No TeX/PDF/visual or writer execution, no
project imports/consumer run, no Git/network/subagents, no State/Gate/approval or Evidence change. A future
authorized materialization in the new independent operational copy must produce exact
`28b3b802…`-class corrected bytes (subject to writer receipt/serialization), then a fresh independent formal
pre-TeX review against those actual bytes is required before full publication work.
