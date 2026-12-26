# Independent formal pre-TeX review — SP R3 canonical surface

**Decision: `PASS` / `status: PASSED`.** Fresh independent substantive review of the actual materialized R3
surface. Reviewer identity: `opencode-go/deepseek-v4.1-flash (independent formal pre-TeX semantic/editorial
reviewer; fresh R3 review)`. Reviewed at `2026-12-25T18:58:42Z` (UTC). Review record:
`reader-surface-semantic-review-v2.json`, `review_sha256 = 24fb55821187c014e5348b2382e2097e4702139de4be3b45c350f0d0c67e1542`.

## Subject / output verified

- Actual canonical surface:
  `.rephase-1-editorial-runtime/reader-source-r3-20261225T182841Z/candidate-work/sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json`
  — **256,796 B, SHA256 `28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411`**, `0o644`, nlink 1;
  `reviewed_surface.path = sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json`.
- Output matches independent expected corrected surface and R3 input `647c6e…` (224,133 B). `run-sp-r3-01`
  stdout reports `SURFACE_MATERIALIZED` with exact path/hash; run-evidence post shows only this new file,
  zero changed/removed files, unchanged DB, preserved W34/R3 inputs. Actual surface vs old R2 surface
  (`a475848b…`) differs in exactly 22 mapped text leaves and nowhere else.
- Authority verified in this copy: State `6f4324f0…` DRAFT_COMPLETE/Architecture approved/Preview pending;
  Architecture `4af84ab3…`; Human Owner approval `472d89ba…` (2026-12-05); profile `aff05fd5…`; r2 evidence
  acceptance `7f04e9ad…` (160: 152 PARTIAL / 8 VERIFIED); completeness LIMITED 2 SATISFIED + 13 LIMITATION.

## Prior R2 findings F01–F07 resolved (changed paragraphs read in actual surface)

- **F01** p4 now names `「2026年型フラッグシップの配置と来歴」`; heading exists once in p9 and that section
  carries the Qwen/Engram parallel-unresolved lineage statement. Old `次章` gone.
- **F02** p6 now names `「低精度の型と学習目的」「系列混合と2026年の旗艦」「2026年型フラッグシップの配置と来歴」`;
  all three exist once in p2/p4/p9 and cover the FP8/precision, Qwen preview/production and V4.1 FP4/Engram
  topics. Old `前章・次章` gone.
- **F03/F04** both EFF-D151 passages now define `反転比（正解から誤答への変更回数÷誤答から正解への変更回数）`
  and label both 95% CIs (1.21–1.68; 0.71–1.05). Accepted D151 VERIFIED/MATERIAL claim and local raw PDF
  Tables 2–3 confirm negative/positive flip ratio, 8K point 1.42 [1.21,1.68], 6K 0.87 [0.71,1.05];
  no point estimates were added (1.42/0.87 absent).
- **F05** p9 narrative and EFF-D081 note use `4方面の改良のうち` for the three named aspects; no fourth
  item invented and no `4方面の改良として` remains; theme glance had no occurrence.
- **F06** 11 fields (p2 synthesis/claim boundary; limitations D005/D139/D112/D061/D062/D032/D093/D094/D098)
  now state unresolved URL-notation mismatch in reader-facing Japanese; accepted residual limitations
  (wrong-identity canonical locators; supplement authority) and D032 top-page-only detail are preserved.
  `書誌側`/`正規URL`/`修正を保留` are zero.
- **F07** 5 fields: `滑走`→`スライディングウィンドウ` (D026), `流れ作業の生成`→`ストリーミング生成` (D110),
  `処理系の振り分け`/`処理系`→`ディスパッチャ（実行系の割り当て）` (D106); old terms zero; meaning matches
  accepted descriptions.

## Overall checks (all PASS)

- **Reader independence:** no EFF/package IDs, State/Gate/Draft/Selection/Evidence-stage labels, internal
  paths, TODOs or pipeline state in reader prose; Japanese prose self-contained and terms explained.
- **Editorial/readability/quantities:** full read confirms coherent Japanese, exact heading quotes, clear
  D151 wording, no numeric changes in the 22 leaves; all 130 notes and quantities align with active evidence.
- **Obligations/limitations:** 15 obligations (2 SATISFIED EFF-O01/O07 + 13 LIMITATION), all 15 Architecture
  pairs represented; O13–O15 visible; residual limitations visible and not diluted by F06 wording.
- **Bindings/bibliography/risk cases:** 130 unique selected DIDs; 132 bibliography rows (130 primary + 2
  supporting D062/D093), 132 unique keys, 0 URL authority mismatches; all bindings/dids/roles/bibliography
  unchanged from R2; risk cases (D062/D093, D094/D145/D157, D142/D163 absent, D165
  merge-only, D030 historical README, D032/D126, D119, Jev platform caps/vendor quarantine/drift) and
  4×4 non-ranking comparison/final summary verified.
- **Retained nonblocking INFO:** prior SP-R2-F08 (shared template `Evidence chain`/English labels) and
  SP-R2-F09 (bibliography `Unknown`/D157 venue+title variant) remain nonblocking INFO findings; no blocking
  or warning issues.

## Limits

Pre-TeX semantic/editorial review only: no TeX/PDF/BibLaTeX/visual check, no URL liveness, no writer/import/
Git/network/subagent execution, no State/Gate/approval/publication change. No review installation or full
source pass was performed; the prior R2 negative review and record remain preserved.
