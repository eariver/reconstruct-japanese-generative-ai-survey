# SP prose–source coverage r2 — readable paragraphs, exact citations, page balance

Packet `notes/rephase-1-drafting-synthesis-20261206/`, proposal `sp-draft-input-proposal-r2.json` (48302B `e8808d32…`), readable `sp-draft-readable-r2.md` (mechanical, no edit), read-scope `sp-authoring-read-scope-r2.json`. R1 five files preserved byte-exact.
Runtime `004269fbf09510942c0c510ed467c3af1b6651d8` parent `2454e54e…` source `deaa75b0…`, both `ARCHITECTURE_ESTABLISHED` approved pending/null `stage:drafting-synthesis`.
Active typed PREARCH `2a528ed5…`, evidence `7f04e9ad…`, views `45d60f9f…`, ledger `5cf81f8f…`, completeness `b4378609…`. 21 Draft slots ABSENT. No live writer yet.

Thesis unchanged: dense→compute/memory/generation/waste削減の co-design転換、PRIMARY editorial roles＋SUPPORTING background、universal measured-effect proofではない。116 backgroundは条件のみで未消費の式や図、数値を引用せず普遍の証明にしない。
Boundaries total 199 = p1 5 / p2 23 / p3 20 / p4 37 / p5 16 / p6 25 / p7 23 / p8 15 / p9 35. Writer auto `<package>-boundaries` never reused.
Lists use actual newlines with `- ` prefix (renderer `parse_bullets` splits lines). Tables use real markdown header + `---` + rows with newlines and `|` (renderer `parse_markdown_table` → `tabularx`). p5 header fixed to Japanese `| 方向 |`. No layout claim before rendering.

## p1-bottleneck (0P+3S, must O01, 5 blocks: 1H+4 factual) — R1 PASS, no change

Deck claim-only, 3 DIDs `D001,D002,D003` for all named facts. No limitation assertions in deck.

- `p1-heading` HEADING NONE [].
- `p1-scale-baseline` PARAGRAPH `[D001,D002]` power-law + ~20 tok/param headline only, coefficients/isoFLOP outstanding.
- `p1-scheduling-split` PARAGRAPH `[D003]` iteration-level prefill/decode, scheduling details/throughput outstanding.
- `p1-compare` TABLE `[D001,D002,D003]` 3 cols, no numeric speedup.
- `p1-limits` NOTE `[D001,D002,D003]` limitations only.

P1 must O01 → scale/scheduling/compare/deck. Boundaries 5 key limits in prose.

## p2-scaling-adaptation (0P+19S, must O02+O09, 7 blocks) — R2 FIXED deck + 2 prose fixes

Deck claim-only, R2 8 DIDs `D005,D006,D007,D067,D068,D101,D138,D139` (R1 6 + `D068` LoRA freeze/low-rank + `D139` DoReMi 280M proxy 2.6x, both same-package CLAIMS support). Deck text unchanged „蒸留と低ランク適応、重複除去と混合比調整“ now fully supported by deck refs, not body-only refs. No `deck_ref_mode` key added (CLAIMS default).

- `p2-fp8-train` PARAGRAPH `[D005,D006,D065,D038]` unchanged R1 (E4M3/E5M2, 671B FP8, fine GEMM, MTP heads, recipes/ablations outstanding).
- `p2-optimizer-data` PARAGRAPH `[D007,D009,D138,D139]` R2 Japanese fix: „dated な起点“ → „の記録がある起点の告知になり“ (D009 claim-2 dated ancestor statement, natural Japanese, no English residue). Content unchanged (Newton-Schulz, 3:1 GDN ancestor, dedup 61-word 60k 10x, DoReMi 280M proxy).
- `p2-adapt` PARAGRAPH `[D067,D068,D069]` unchanged (soft targets, LoRA, R1 RL+distill).
- `p2-parallel-list` BULLET_LIST `[D101-D108]` R2 fix: „単一画像処理装置での中央処理装置への退避は“ → „GPUからCPUへの退避は“ (D104 bandwidth-aware heterogeneous offload, natural Japanese, GPU/CPU proper names preserved). 8 items newline `- `, no FLOP reduction claim.
- `p2-compare` TABLE `[D005,D006,D007,D069]` 3 cols unchanged.
- `p2-limits` NOTE `[D005,D038,D069,D101]` limitations only unchanged.

P2 musts O02+O09 → fp8/optimizer/adapt/parallel/compare/deck. Boundaries 23 key limits in prose.

## p3-moe (0P+15S, must O03, 7 blocks) — R2 FIXED deck

Deck claim-only, R2 5 DIDs `D010,D011,D014,D064,D115` (R1 4 + `D011` expert parallelism sharding, same-package CLAIMS support). Deck text „専門家並列“ now supported. No other text change (origin/family/systems/depth/compare/limits unchanged R1, per-expert micro-benchmarks not cited, MiniMax/gpt-oss watch not placed).

- `p3-origin` `[D010,D011,D012]`, `p3-deepseek-family` `[D013-D017]`, `p3-systems` `[D051,D064,D133,D134]` (R2 repo wording: „貯蔵庫の実装“ → „リポジトリの実装“ for D051/D064 repo/library, natural Japanese, technical names preserved), `p3-depth` `[D115,D116,D124]`, `p3-compare` TABLE 3 cols, `p3-limits` NOTE.

P3 must O03 → origin/family/systems/depth/compare/deck. Boundaries 20.

## p4-attention-engram (5P+22S, must O04+O13, 9 blocks) — R2 FIXED deck + 5 prose fixes

Deck R2 narrowed: „新型の注意と疎な注意、層をまたぐ共有、条件付き記憶の試みが中心。“ (removed „蒸留された効率化“ which had no same-package support; D069 is p2, cross-package invention forbidden). Deck DIDs unchanged 5 `D008,D020,D027,D123,D143`, now fully supports all named deck facts.

- `p4-qwen` `[D008]` R2 host fix: „host 側の n 品目表“ → „ホスト側の n 品目表“ (host-side PLE, katakana, meaning unchanged).
- `p4-kimi` `[D027,D028,D029,D127,D132]` R2 repo fix: „貯蔵庫や記録“ → „リポジトリや記録“ (repo-side KDA path, standard term).
- `p4-sparse-global` `[D123,D125,D128,D031]` R2 launch-page fix: „発売頁は告知の範囲で“ → „公開ページは告知の範囲で“ (launch page announcement scope, proper term, D031 launch authority unchanged).
- `p4-engram` `[D143,D144]` R2 demo fix: „試演や図の実装は頁の存在として押さえ“ → „デモや図の公開は頁の存在として押さえ“ (D144 demo/paper/figures existence, rehearsal mistranslation removed) + R2 host fix „Qwen側の host 表“ → „Qwen側のホスト表“ (parallel/unresolved lineage preserved, no established derivation).
- `p4-foundations-list` BULLET `[D018-D026]` unchanged (MQA/GQA/FA1-3/Mamba/GDN/SWA/NSA, no numeric tradeoff).
- `p4-cache-list` BULLET `[D109,D110,D111,D112,D114,D083]` R2 heavy-hitter fix: „重い打者と近傍“ → „ヘビーヒッターと近傍“ (D109 H2O observation, baseball mistranslation removed) + „ごく一部の札“ → „ごく一部のトークン“ (token unit, loadbearing). Sink/funnel/page terms retained per nonblocker (review allows).
- `p4-compare` TABLE `[D008,D027,D143,D020]` R2 host fix in cell: „host 表や交互配置“ → „ホスト表や交互配置“.
- `p4-limits` NOTE `[D008,D027,D123,D143]` limitations only unchanged (per-task/per-figure/scaffold/allocation outstanding, no repro/audit, no derivation/universal proof).

P4 musts O04+O13 → qwen/kimi/sparse/engram/foundations/cache/compare/deck (O13 as LIMITATION). Boundaries 37.

## p5-decoding-testtime (5P+6S, must O05+O14, 6 blocks) — R2 FIXED deck + 1 header fix

Deck claim-only, R2 5 DIDs `D036,D148,D150,D151,D039` (R1 4 + `D151` overthinking peak-then-decline 32x cost early stopping, same-package CLAIMS support). Deck text „切り詰めと振り返り“ now fully supported. s1 D149 remains body-only but „試行の配分“ is representatively covered by D148 (review allows).

- `p5-eagle` `[D033,D034,D035,D036,D037]`, `p5-reasoning` `[D148,D149,D150,D151]`, `p5-deploy` `[D039,D129]` (R2 repo fix already in R1? „リポジトリ同一性“ — R2 carries „リポジトリ同一性など未解決の点は事実として扱わない“ for D129 IndexPool no-fact, preserved).
- `p5-compare` TABLE `[D036,D148,D149,D150]` R2 header fix: „|  lane |“ → „| 方向 |“ (Japanese header consistency, renderer column count unchanged 3 cols).
- `p5-limits` NOTE `[D036,D148,D150,D039]` limitations only unchanged.

P5 musts O05+O14 → eagle/reasoning/deploy/compare/deck (O14 separated, not mixed into O05). Boundaries 16.

## p6-precision-local (1P+14S, must O06+O07, 7 blocks) — R2 FIXED deck + 28-file + 4 prose fixes

Deck claim-only, R2 7 DIDs `D041,D045,D046,D047,D048,D050,D165` (R1 5 + `D045` QLoRA quantized finetuning + `D046` SparseGPT one-shot pruning, both same-package CLAIMS support). Deck text „微調整と枝刈り“ now fully supported.

- `p6-port` `[D165]` R2 source-grounded fix (not just translation): „65件の変更と28件の触れた資料、8月27日の併合“ → „65件の変更、8月27日の併合“ (D165 claim-1 is „65 commits“ only; „28 files“ is verification chronology corroboration, not staged authority, must not be written as PR-reported fact). Plus „困惑度のわずかな差や正答率の一致、行の一致、建築試験の通過“ → „パープレキシティのわずかな差や正答率の一致、行の一致、アーキテクチャ試験の通過“ (wikitext-2 ppl, test-llama-archs 126 green, architecture not building) + „host 側の表“ → „ホスト側の表“.
- `p6-ptq` `[D041-D044]`, `p6-native` `[D045,D046,D047,D135,D136,D137]`, `p6-local` `[D048,D050,D052,D164]` (R2 „コードの実装“ already from R1 符号 fix, preserved; „分岐先の内容の監査“ for fork contents, preserved) unchanged except host already fixed.
- `p6-compare` TABLE `[D041,D045,D047,D048]` 3 cols (GGUF not called algorithm) unchanged.
- `p6-limits` NOTE `[D165,D047,D164,D050]` limitations only unchanged (no rebuild/correctness, deployment open, quality/fork outstanding).

P6 musts O06+O07 → port/ptq/native/local/compare/deck. D165 narrow preserved (existence + PR numbers only).

## p7-serving-routing (1P+15S, must O08+O15, 7 blocks) — R2 FIXED deck + 1 repo fix

Deck claim-only, R2 5 DIDs `D053,D054,D056,D059,D154` (R1 4 + `D054` SGLang RadixAttention prefix tree, same-package CLAIMS support). Deck text „接頭辞の再利用“ now fully supported.

- `p7-routing` `[D154,D155,D157]`, `p7-kernels` `[D056-D058,D066,D078]`, `p7-disagg` `[D059-D062]` unchanged (FrugalGPT 50-98% Table3 prices stale, RouteLLM pipeline, fragility counterexample, disagg/Mooncake/SARATHI joint-reading).
- `p7-memory` `[D053,D054,D055,D113]` R2 repo wording: „貯蔵の実装“ → „実装の詳細“ (table/schedule/implementation/docs outstanding, no version pin).
- `p7-compare` TABLE `[D154,D053,D056,D059]` 3 cols unchanged (architecture alone does not decide cost/throughput).
- `p7-limits` NOTE `[D154,D057,D061,D062]` limitations only unchanged.

P7 musts O08+O15 → routing/memory/kernels/disagg/compare/deck (O15 as LIMITATION). Boundaries 23.

## p8-specialization-jev (0P+3S, must O10, 6 blocks) — R2 FIXED units, no deck change (R1 PASS)

Deck 3 DIDs `D070,D071,D141` already fully covers stack/sampler, typed decisions, alias/limits. No change.

- `p8-launch` `[D070]`, `p8-concepts` `[D071]` unchanged except token consistency.
- `p8-alias` `[D141]` R2 unit fix: „秒あたりの札数と分あたりの要求数の上限“ → „秒あたりのトークン数と分あたりの要求数の上限“ (D141 claim-2 250k tok/s + 1200 req/min PLATFORM RATE LIMITS, ticket mistranslation loadbearing, not throughput). History BOUND 09-20, alias 1.13 fixed, 1.14 drift post-cutoff preserved.
- `p8-compare` TABLE `[D070,D071,D141]` 3 cols unchanged (page scope contrast, no throughput claim).
- `p8-limits` NOTE `[D070,D071,D141]` limitations only unchanged (repro/RLCD/calibration/contract outstanding, vendor quarantine, summary-scope only, world absence not proved, no unpublished citations). O10 LIMITATION preserved, no auto SAT.

P8 must O10 → launch/concepts/alias/compare/deck. D142 UNKNOWN not cited (held via D071 limitation), vLLM/AIPerf/social not promoted.

## p9-capstones-measurement (2P+19S, must O11+O12, 7 blocks) — R2 FIXED deck + 3 prose fixes

Deck R2 narrowed: „V4.1系の配置と来歴、種目別の指標と妥当性、計測の道具の使い分けが中心。“ (removed „四つの旗艦“ which implied Qwen/Kimi/GLM in other packages D008/D027/D128, cross-package invention forbidden). Deck DIDs unchanged 4 `D030,D032,D093,D119`, now fully supports narrowed V4.1 scope (D030 V4.1 card + D032 V3.2-Exp DSA debut lineage). No `deck_ref_mode` key added.

- `p9-capstones` `[D030,D032,D081,D126]` R2 host fix: „host 側の表“ → „ホスト側の表“ (MX bindings backend-conditional, README dba1be0 README-scope CONFIRMED current UNCONFIRMED preserved).
- `p9-qwen-glm` `[D145,D130,D131]` R2 host fix: „Qwen側の host 表“ → „Qwen側のホスト表“ (51B PLE, parallel/unresolved, no established derivation, no cross-face mixing).
- `p9-bench` `[D088-D094]` unchanged (MMLU-Pro/GPQA/HLE/LiveCodeBench/SWE-bench/Pro/Terminal-Bench taxonomy + validity, no new numbers, public/commercial/held-out never mixed, „検証を経たものへの作り替え“ preserved from R1).
- `p9-metrics` `[D095,D096,D098,D118,D119,D121,D122]` R2 harness fix: „評価の harness、“ → „評価のハーネス、“ (GenAI-Perf docs-only taxonomy, AIPerf open as LIMITATION, loadbearing-free preserved) + R2 repo fix „貯蔵や本文“ → „リポジトリや本文“.
- `p9-compare` TABLE `[D030,D032,D093,D119]` unchanged 3 cols.
- `p9-limits` NOTE `[D030,D032,D093,D119]` R2 harness fix: „harness の結びつけ“ → „ハーネスの結びつけ“ (README/version/indexer/parity/derivation/conditions/body/harness outstanding, no ranking/cross-comparison).

P9 musts O11+O12 → capstones/qwen-glm/bench/metrics/compare/deck. GLM abstract-only, vendor ratios conditional, harness/scaffold/version outstanding preserved.

## 15 obligations → blocks (substantive, not auto) — unchanged R1 mapping, R2 deck support fixed

- O01 → p1-scale/scheduling/compare/deck.
- O02+O09 → p2-fp8/optimizer/adapt/parallel/compare/deck.
- O03 → p3-origin/family/systems/depth/compare/deck.
- O04+O13 → p4-qwen/kimi/sparse/engram/foundations/cache/compare/deck (O13 as LIMITATION).
- O05+O14 → p5-eagle/reasoning/deploy/compare/deck (O14 separated).
- O06+O07 → p6-port/ptq/native/local/compare/deck.
- O08+O15 → p7-routing/memory/kernels/disagg/compare/deck (O15 as LIMITATION).
- O10 → p8-launch/concepts/alias/compare/deck (LIMITATION, no auto SAT).
- O11+O12 → p9-capstones/qwen-glm/bench/metrics/compare/deck.

Auto `must_cover_coverage` will list all content block_ids; substantive map above is review proof, not auto proof. Boundary dispositions auto `EXPLICITLY_STATED`; prose states key limits explicitly, remainder via auto block. No autolabel proof.

## Page balance (60 target / 75 max, unrendered) — unchanged

p1 3pp + p2 5pp + p3 4pp + p4 10pp + p5 9pp + p6 6pp + p7 5pp + p8 4pp + p9 9pp =55pp＋overhead 5pp =60pp target, max 75 slack for dense background. 14 PRIMARY ~1pp each (14pp) + 116 SUPPORTING ~0.3pp each (~35pp) + thesis/intro/method overhead ~11pp. No layout claim before rendering. Counts or coverage labels are not quality/layout proof.

No HOLD promotion (30 HOLD/5 EXCLUDED uncited, D142/D163/D004 etc remain HOLD ceiling, no MLflow/KEV8 outside-matrix, no Jev wiki/hub/explainer, no DSpark as-of, no MXFP4/Dynamo/vLLM-current as historical pin), no new DID/HOLD scope, no GA efficacy/repro, no unsupported publisher numeric scope/date/watermark strengthening, no silently excluded Special. All factual assertions have package-local cited support; repeated cites within same package legitimate.
