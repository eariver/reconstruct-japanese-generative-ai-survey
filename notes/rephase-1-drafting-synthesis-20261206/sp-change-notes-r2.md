# SP r1→r2 change notes — prose-only, no new evidence/subjects

Basis: `independent-sp-draft-review-r1.md` FULL + machine + root `astra-working-resolution.md` §7 (CHANGES_REQUIRED, preserve R1, packet DATA only, no runtime edits while W34 writer runs). R1 five files preserved byte-exact (proposal 48111B `c21c4c0c…`, readable 36701B `554e94c1…`, coverage 21053B, read-scope 10786B, report 8820B). R2 is NEW versioned packet only: proposal 48302B `e8808d32…`, readable 36848B `d2cb7e6d…`, coverage-r2, read-scope-r2, this file. No live input placement/validator/import/Git writes/network/subagents/source/runtime edits.

## Deck support (7 underbound, same-package CLAIMS refs or narrow, no `deck_ref_mode` key)

- p2: deck 6→8 DIDs, add `D068` (LoRA freeze/low-rank, lim rank outstanding) + `D139` (DoReMi 280M proxy 2.6x, lim DRO outstanding) for „低ランク適応“ + „混合比調整“. Deck text unchanged, now fully supported by deck refs, not body refs.
- p3: deck 4→5 DIDs, add `D011` (expert parallelism sharding) for „専門家並列“. Text unchanged.
- p4: deck text narrowed, remove „蒸留された効率化“ (no same-package support; D069 is p2, cross-package forbidden). DIDs unchanged 5. Editorial distillation interpretation removed, not smuggled via body refs.
- p5: deck 4→5 DIDs, add `D151` (overthinking peak-then-decline 32x cost early stopping, lim causality section scope) for „振り返り“. s1 D149 remains body-only; „試行の配分“ representatively covered by D148 per review.
- p6: deck 5→7 DIDs, add `D045` (QLoRA) + `D046` (SparseGPT one-shot) for „微調整と枝刈り“. Text unchanged.
- p7: deck 4→5 DIDs, add `D054` (SGLang Radix prefix tree) for „接頭辞の再利用“. Text unchanged.
- p9: deck text narrowed, „四つの旗艦の配置と来歴“ → „V4.1系の配置と来歴“ (Qwen/Kimi/GLM D008/D027/D128 are p4, cross-package forbidden). DIDs unchanged 4 `D030,D032,D093,D119`, now fully supports narrowed V4.1 scope (D030 card + D032 launch lineage).

Counts unchanged: 9 pkgs, 61 blocks (9H+52F), 130/130 DIDs in blocks (missing/extra/HOLD 0), PRIMARY 14 placed, SUPPORTING 116 background-only, 15 obligations, 199 bounds.

## Unsupported wording (D165 28-file, source conditions, not just translation)

- `p6-port`: „65件の変更と28件の触れた資料“ → „65件の変更“ (D165 claim-1 is „65 commits“ only; „28 files“ is verification chronology „65/65 commits + 144/144 comments“, not staged authority, must not be written as PR-reported fact). Decision preserved in coverage-r2. No correctness/rebuild claim added; limits „独立した作り直しや測定は行っていない“ retained.

## Natural Japanese + units (same-package claim/lim range, technical names preserved)

- `p2-optimizer-data`: „dated な起点“ → „の記録がある起点の告知になり“ (D009 claim-2 dated ancestor statement).
- `p6-port`: „触れた資料“ removed with 28-file fix; „困惑度のわずかな差“ → „パープレキシティのわずかな差“ (D165 claim-2 wikitext-2 ppl, gloss helpful, not new number); „建築試験の通過“ → „アーキテクチャ試験の通過“ (test-llama-archs 126 green, building mistranslation).
- `p4-engram`: „試演や図の実装は頁の存在として押さえ“ → „デモや図の公開は頁の存在として押さえ“ (D144 demo/paper/figures existence).
- `p8-alias`: „秒あたりの札数と分あたりの要求数の上限“ → „秒あたりのトークン数と分あたりの要求数の上限“ (D141 claim-2 250k tok/s + 1200 req/min PLATFORM LIMITS, ticket mistranslation loadbearing, not throughput). `p8-limits` „速度や価格の言い回し“ retained with token/req correspondence.
- `p4-cache-list`: „重い打者と近傍“ → „ヘビーヒッターと近傍“ (D109 H2O heavy-hitter) + „ごく一部の札が“ → „ごく一部のトークンが“ (token unit).
- `p2-parallel-list`: „単一画像処理装置での中央処理装置への退避は“ → „GPUからCPUへの退避は“ (D104 heterogeneous offload, proper names, readable).
- `p4-sparse-global`: „発売頁は告知の範囲で“ → „公開ページは告知の範囲で“ (D031 launch page announcement scope).
- Repo: „貯蔵庫や記録“ → „リポジトリや記録“ (p4-kimi D028), „貯蔵の同一性“ → „リポジトリ同一性“ (p5-deploy D129 IndexPool no-fact preserved), „貯蔵や本文“ + table „貯蔵や本文の全体“ → „リポジトリや本文“ (p9-metrics/compare), „貯蔵庫の実装“ → „リポジトリの実装“ (p3-systems), „貯蔵の実装“ → „実装の詳細“ (p7-memory). Standard term, meaning unchanged.
- Harness: „評価の harness、“ → „評価のハーネス、“ (p9-metrics), „harness の結びつけ“ → „ハーネスの結びつけ“ (p9-limits).
- Host: „host 側/表“ (6 places: p4-qwen, p4-engram, p6-port, p9-capstones, p9-qwen-glm, p4-compare table, synthesis) → „ホスト側/表“ (katakana, meaning unchanged, proper names preserved).
- `p5-compare` header: „|  lane |“ → „| 方向 |“ (Japanese header consistency, renderer column count unchanged).

Remaining nonblockers preserved per review (perplexity gloss already applied above as helpful, Qwen 3:1 expansion optional not taken, sink/funnel/page terms allowed, page 60/75 unrendered).

## Internal meta / ratios / units / dates (rechecked all 9 headlines/decks/61 blocks/synthesis)

- No internal `VERIFIED/PARTIAL/HOLD/EFF-D/DID/hash/matrix/MLflow/364 HOLD/AGENT_PASS/status:PASS/44f84ab/2a528ed/004269/2454/deaa/O01…` in reader prose (bookkeeping stays in coverage/read-scope only).
- No unsupported new ratios/results (EAGLE 3x/2x, TTC 4x/14x, s1 27%/50%→57%, ThinkPrune halves, overthinking 32x, Frugal 50-98%, Pika multiples, Unsloth quality, GLM ratios, Jev latency/price all vendor/author-quarantined with no-repro/outstanding limits, TABLEs are direction contrasts, no efficacy ranking).
- Numeric units/dates/asof/source-role strengths preserved (per-million tok input/output, tok/s + req/min as platform limits not throughput, 9-21 served bounds with 1.13 fixed 1.14 drift post-cutoff, D032 launch announcement scope, V41 historical README-scope CONFIRMED current UNCONFIRMED, D119 docs-only AIPerf open, D142 UNKNOWN summary-scope no global proof/no unpublished citations, per-figure/version outstanding, prices stale, locators deferred to Sol supplement).

## Provenance

- Runner R2 truthful UNEXPOSED (no exposed provider/model): `general-authoring-proposal-sp-r2`, `generated_at 2026-12-06T05:52:55Z` (actual authoring UTC, not backdated, distinct from later mechanical writer timing), `run_reference sp-proposal-r2-20261206` (packet-local, not execution proof). No fake author/root review row, no `deck_ref_mode` invented key, no `status:PASS`.
- Reader format: TABLE column matching + BULLET one-item-per-line newlines per `render_article_draft_tex.py` source only, no PDF/layout claim. Auto `must_cover`/`boundary` labels not proof (coverage-r2 substantive map governs).
- No new DID/HOLD promotion/acquisition/source/runtime files/live placement/validator/import/Git/network/subagents. W34 writer running in parallel untouched (no shared files, no HEAD movement).

## Remaining gap for independent rereview

- Fresh independent complete-prose check must reassess the 7 deck supports + 28-file + 10 translation/unit items plus final entire prose before any SP live input/writer dispatch. This packet claims no quality/stage/render PASS.
- Unexpected prep failure would have STOP-returned to root with no silent overwrite/retry; none triggered (all same-package resolutions succeeded, no missing authority, no occupied slots touched).
