# SP prose–source coverage r1 — readable paragraphs, exact citations, page balance

Packet `notes/rephase-1-drafting-synthesis-20261206/`, proposal `sp-draft-input-proposal-r1.json` (48111B `c21c4c0c…`), readable `sp-draft-readable-r1.md` (mechanical, no edit), read-scope `sp-authoring-read-scope-r1.json`.
Runtime `004269fbf09510942c0c510ed467c3af1b6651d8` parent `2454e54e…` source `deaa75b0…`, both `ARCHITECTURE_ESTABLISHED` approved pending/null `stage:drafting-synthesis`.
Active typed PREARCH `2a528ed5…`, evidence `7f04e9ad…`, views `45d60f9f…`, ledger `5cf81f8f…`, completeness `b4378609…`. 21 Draft slots ABSENT. No live writer yet.

Thesis: dense→compute/memory/generation/waste削減の co-design転換、PRIMARY editorial roles＋SUPPORTING background、universal measured-effect proofではない。116 backgroundは条件のみで未消費の式や図、数値を引用せず普遍の証明にしない。
Boundaries total 199 = p1 5 / p2 23 / p3 20 / p4 37 / p5 16 / p6 25 / p7 23 / p8 15 / p9 35. Writer auto `<package>-boundaries` never reused.
Lists use actual newlines with `- ` prefix (renderer `parse_bullets` splits lines). Tables use real markdown header + `---` separator + rows with newlines and `|` (renderer `parse_markdown_table` → `tabularx`). No layout claim before rendering.

## p1-bottleneck (0P+3S, must O01, 5 blocks: 1H+4 factual)

Deck claim-only, 3 DIDs `D001,D002,D003` for all named facts (scale law, Chinchilla allocation, Orca split). No limitation assertions in deck.

- `p1-heading` HEADING NONE [] — section title.
- `p1-scale-baseline` PARAGRAPH CLAIMS_AND_LIMITATIONS `[D001,D002]` D001 claims 1-2 (Kaplan power-law, framing) + lim 1 (coefficients outstanding); D002 claims 1-2 (~20 tok/param, token-reduction thread) + lim 1 (isoFLOP outstanding, headline only).
- `p1-scheduling-split` PARAGRAPH `[D003]` claims 1-2 (iteration-level, prefill/decode, SGLang ancestors) + lim 1 (scheduling details/throughput outstanding).
- `p1-compare` TABLE `[D001,D002,D003]` real markdown 3 cols, header+sep+3 rows, no numeric speedup quoted.
- `p1-limits` NOTE LIMITATIONS `[D001,D002,D003]` limitations only (full-body tables outstanding, headline only, no universal proof).

P1 must O01 → scale-baseline/scheduling/compare/deck; boundaries 5 key limits in prose, remainder via auto block.

## p2-scaling-adaptation (0P+19S, must O02+O09, 7 blocks: 1H+6 factual)

Deck claim-only, 6 DIDs `D005,D006,D007,D067,D101,D138` for named facts (FP8, V3, Muon, distillation, parallelism origin, dedup). Other deck-named items (adaptation/data) are generic without new proper names; all proper names (FP8/V3/Muon/Hinton/Megatron/dedup) are in deck set.

- `p2-fp8-train` PARAGRAPH `[D005,D006,D065,D038]` D005 claims 1-2 (E4M3/E5M2) + lim 1-2 (recipes outstanding, locator deferred); D006 claims 1-2 (671B FP8, MTP origin) + lim 1 (body outstanding); D065 claims 1-2 (fine-grained GEMM) + lim 1 (numerics outstanding); D038 claims 1-2 (MTP heads, self-speculative) + lim 1 (ablations structural).
- `p2-optimizer-data` PARAGRAPH `[D007,D009,D138,D139]` D007 claims 1-2 (Newton-Schulz, Qwen/V4 reported) + lim 1 (code/logs not audited); D009 claims 1-2 (3:1 GDN ancestor) + lim 1 (page not fetched, D008 corroboration); D138 claims 1-2 (61-word 60k dedup 10x) + lim 1 (tooling outstanding); D139 claims 1-3 (DoReMi 280M proxy 2.6x) + lim 1-2 (DRO outstanding, locator deferred).
- `p2-adapt` PARAGRAPH `[D067,D068,D069]` D067 claims 1-2 (soft targets) + lim 1 (temperature outstanding); D068 claims 1-2 (LoRA) + lim 1 (rank outstanding); D069 claims 1-2 (R1 RL + distill) + lim 1 (RL pipeline outstanding).
- `p2-parallel-list` BULLET_LIST `[D101,D102,D103,D104,D105,D106,D107,D108]` 8 items with newlines, each mechanism + limitation (comm/op/partition/volume/scheduling/graph/co-design/efficiency/overlap outstanding), no FLOP reduction claim.
- `p2-compare` TABLE `[D005,D006,D007,D069]` 3 cols, direction contrast, no benchmark numbers.
- `p2-limits` NOTE `[D005,D038,D069,D101]` limitations only (recipes/ablations/RL/comm outstanding, prices stale).

P2 musts O02 (scaling/FP8/Muon/refit/token-reduction) + O09 (distillation/R1/LoRA/pruning) → fp8-train/optimizer-data/adapt/parallel/compare/deck. Boundaries 23 key limits in prose.

## p3-moe (0P+15S, must O03, 7 blocks: 1H+6 factual)

Deck claim-only, 4 DIDs `D010,D014,D064,D115` for named facts (sparse gating origin, fine-grained shared, communication twin, depth participation). Other named items are generic family references without new versioned numbers.

- `p3-origin` PARAGRAPH `[D010,D011,D012]` D010 claims (top-k gating load-balance survey) + lim; D011 (expert parallelism sharding) + lim; D012 (top-1 tradeoff) + lim. No curves quoted.
- `p3-deepseek-family` PARAGRAPH `[D013,D014,D015,D016,D017]` D013 (8x7B inflection) + lim; D014 (fine-grained shared device-limited) + lim (granularity outstanding); D015 (236B/21B MLA) + lim (formulation outstanding); D016 (0.6B-235B breadth) + lim (no per-model numbers); D017 (284B/13B card) + lim (card not fetched, abstract corroboration only).
- `p3-systems` PARAGRAPH `[D051,D064,D133,D134]` D051 (heterogeneous CPU/GPU) + lim (repo not fetched); D064 (dispatch/combine) + lim (code/numbers outstanding); D133 (expert-choice fixed capacity) + lim (speedup outstanding); D134 (block-sparse 40%/2.4x vendor-reported as architecture record, not independent proof) + lim (kernel/speedup outstanding). No independent speedup claim.
- `p3-depth` PARAGRAPH `[D115,D116,D124]` D115 (top-k participation) + lim (capacity outstanding); D116 (dropout + self-speculation) + lim (schedule outstanding); D124 (§2 mHC/CSA+HCA + 1.6T/49B vendor-quarantined as section scope) + lim (formulations outstanding).
- `p3-compare` TABLE `[D010,D014,D133,D134]` 3 cols, routing taxonomy contrast.
- `p3-limits` NOTE `[D014,D015,D017,D124]` limitations only (ablations/formulation/card/version outstanding).

P3 must O03 → origin/family/systems/depth/compare/deck. No per-expert micro-benchmarks, MiniMax/gpt-oss watch not placed.

## p4-attention-engram (5P+22S, must O04+O13, 9 blocks: 1H+8 factual)

Deck claim-only, 5 DIDs `D008,D020,D027,D123,D143` for named facts (Qwen Next, FlashAttention exact, Kimi Linear, V4.1 CED, Engram). Other named items (MLA/GQA/SWA etc) are generic background without versioned numbers in deck.

- `p4-qwen` PARAGRAPH `[D008]` VENDOR claim-1 (Tab.11 14 benches, 1/3 tokens 1/9 FLOPs vendor-quarantined) + AUTHOR claims 2-3 (3-axis, 4-branch gate, loss/accuracy divergence) + lim 1 (ablations outstanding, ratios quarantined). No correctness beyond section scope.
- `p4-kimi` PARAGRAPH `[D027,D028,D029,D127,D132]` D027 (KDA 3:1, KV-75% 6x decode section scope) + lim (fair-comparison open); D028 (repo/checkpoints) + lim (code not audited); D029 (125B/6B +51B host, card quarantined) + lim (card not fetched, D008/D127 corroboration); D127 (preview vs production variant, runtime matrix) + lim (repo not fetched); D132 (FLA kernel deployability) + lim (numerics outstanding).
- `p4-sparse-global` PARAGRAPH `[D123,D125,D128,D031]` D123 (552B CED CSA2 FP4 global, scaffold appendix structural) + lim 1-2 (per-figure/scaffold outstanding, infra structural); D125 (DSA indexer, V3.2-Exp parity Speciale golds excerpt scope) + lim (warm-up/ablations outstanding); D128 (GLM-5 744B/40B DSA adoption, RULER link) + lim (DSA/RL/eval outstanding); D031 (552B 1/4 HBM 1/8 SSD launch, peak/off-peak) + lim (launch not fetched, report URL outstanding). All section/announcement scope.
- `p4-engram` PARAGRAPH `[D143,D144]` D143 (U-law, delta table, +3.4/+4.0/+1.8 etc AUTHOR_CLAIM quarantined, LogitLens) + lim (allocation/cost outstanding); D144 (repo/demo/figures existence) + lim (code/demo/figures not consumed). Parallel/unresolved with Qwen PLE stated as editorial interpretation, not established derivation.
- `p4-foundations-list` BULLET_LIST `[D018-D026]` 9 items: MQA/GQA/FA1/FA2/FA3/Mamba/GDN/SWA/NSA each mechanism + limitation (quality/up-training/IO/proof/partition/async/scan/gating/SWA/kernel outstanding). No numeric tradeoff quoted.
- `p4-cache-list` BULLET_LIST `[D109,D110,D111,D112,D114,D083]` 6 items: H2O/Sink/SnapKV/Pyramid/LMCache/GLM5-next-doc each + limitation (heavy-hitter/sink/voting/funneling/API/footnote outstanding, doc summary only).
- `p4-compare` TABLE `[D008,D027,D143,D020]` 3 cols, exact vs placement contrast, no efficacy ranking.
- `p4-limits` NOTE `[D008,D027,D123,D143]` limitations only (per-task/per-figure/scaffold/allocation outstanding, no repro/audit, no derivation/universal proof).

P4 musts O04 (MHA/MQA/GQA/FA/MLA/sparse/Mamba/GDN/KDA/DSA/hybrid/CED/SWA-replay, IO vs compute/storage split, V41/Kimi/Qwen section measured-effect) + O13 (Engram allocation/delta, kNN/RETRO boundaries implicit in retrieval precedent, Qwen-PLE parallel/unresolved, PLE parallel unresolved) → qwen/kimi/sparse/engram/foundations/cache/compare/deck. V41 per-figure/Qwen ablations/Kimi per-task outstanding preserved. O13 as LIMITATION, not universal proof.

## p5-decoding-testtime (5P+6S, must O05+O14, 6 blocks: 1H+5 factual)

Deck claim-only, 4 DIDs `D036,D148,D150,D039` for named facts (EAGLE, TTC allocation, ThinkPrune, vLLM MTP docs). s1/overthinking are generic test-time lanes covered in body.

- `p5-eagle` PARAGRAPH `[D033,D034,D035,D036,D037]` D033 (Leviathan draft-verify lossless) + lim (proofs outstanding); D034 (Chen acceptance formalism) + lim (proofs outstanding); D035 (Medusa heads/tree, greedy lossless qualified) + lim (tree/speedup outstanding); D036 VERIFIED (EAGLE feature-level 0.8 vs 0.6, 3x/2x/1.6x 160 tok/s lossless scope) + lim (ablations outstanding, batch sensitivity); D037 (EAGLE-2 dynamic 2.5-5x) + lim (acceptance outstanding). No independent speedup proof.
- `p5-reasoning` PARAGRAPH `[D148,D149,D150,D151]` D148 VERIFIED (4x+ TTC, 14x larger) + lim (verifier/revision outstanding); D149 VERIFIED (s1K 59K→1K, +27% AIME, 50%→57%, code open) + lim (quantity/diversity/difficulty structural); D150 VERIFIED (ThinkPrune 4k→3k, accuracy preserved length halves) + lim 1-2 (generalization beyond R1-Distill-1.5B outstanding, RL cost outstanding); D151 VERIFIED (peak-then-decline, 32x cost, early stopping) + lim (flip causality section scope). All section/table/headline scope + attribution/ablations limits.
- `p5-deploy` PARAGRAPH `[D039,D129]` D039 (target-native MTP docs scope) + lim (page not fetched, summary+corroboration); D129 (IndexShare 2.9x, MTP +20%, deployment matrix) + lim (repo not fetched, IndexPool unresolved cited for no fact).
- `p5-compare` TABLE `[D036,D148,D149,D150]` 3 cols, lane contrast, no cross-lane ranking.
- `p5-limits` NOTE `[D036,D148,D150,D039]` limitations only (tree/verifier/generalization/RL/docs outstanding, no repro).

P5 musts O05 (speculative/draft/target/EAGLE/Medusa-material/MTP/DSpark-or-verified/Qwen MTP, distribution/retraining/acceptance/latency/HW/batching/quality) + O14 (TTC allocation/budget forcing/ThinkPrune/overthinking/early stopping/adaptive taxonomy/effort-control) → eagle/reasoning/deploy/compare/deck. DSpark/Medusa/MTP per-body acceptance/HW/batching/quality outstanding preserved; Snell/s1/ThinkPrune/overthinking belong to O14, not O05 (separated). No universal measured proof.

## p6-precision-local (1P+14S, must O06+O07, 7 blocks: 1H+6 factual)

Deck claim-only, 5 DIDs `D041,D047,D048,D050,D165` for named facts (int8 origin, native 1-bit direction, GGUF format, llama.cpp reference, Qwen port existence). Other lanes generic.

- `p6-port` PARAGRAPH `[D165]` VERIFIED existence (PR 27742 65 commits merged 2026-08-27) + PR-reported numbers (ppl 4.0068/4.0126, 98% agreement, QSA/LogitLens/PLE/gaps) + lim 1-2 (no rebuild/measurement, host memory implementation-described). Category existence authority NOT correctness/rebuild.
- `p6-ptq` PARAGRAPH `[D041,D042,D043,D044]` int8/GPTQ/SmoothQuant/AWQ origins + lim (outlier/layer/smoothing/salience outstanding).
- `p6-native` PARAGRAPH `[D045,D046,D047,D135,D136,D137]` QLoRA/SparseGPT/BitNet/b1.58/MX/MX-paper + lim (optimizer/OBS/stability/scaling/deployment/spec/body outstanding). Industrial deployment open, not negative.
- `p6-local` PARAGRAPH `[D048,D050,D052,D164]` GGUF spec (format not algorithm) + lim (spec not fetched, D050/D164 corroboration); llama.cpp reference + lim (code not cloned, PR validation only); Ascend tutorial + lim (tutorial not fetched); Unsloth GGUF/MTP fork (1-bit 93GB/BF16 642GB, top-1/KLD Unsloth-measured, 3.3x vendor-measured, benchmark vendor harness-bound) + lim 1-2 (quality outstanding, fork not audited beyond docs).
- `p6-compare` TABLE `[D041,D045,D047,D048]` 3 cols, class contrast, GGUF not called algorithm.
- `p6-limits` NOTE `[D165,D047,D164,D050]` limitations only (correctness/rebuild outstanding, deployment open, quality/fork outstanding, codebase not audited). No correctness/rebuild claim.

P6 musts O06 (int8/GPTQ/SmoothQuant/AWQ/FP8/FP4-MXFP4/QLoRA/SparseGPT/BitNet, PTQ/QAT/native/weight-only/weight+activation/KV/optimizer/storage) + O07 (GGML/GGUF/llama.cpp/metadata/mmap/family/CPU/GPU/KTransformers/heterogeneous) → port/ptq/native/local/compare/deck. D165 narrow preserved.

## p7-serving-routing (1P+15S, must O08+O15, 7 blocks: 1H+6 factual)

Deck claim-only, 4 DIDs `D053,D056,D059,D154` for named facts (paged management, decode kernel, phase splitting, cascade origin).

- `p7-routing` PARAGRAPH `[D154,D155,D157]` D154 VERIFIED (FrugalGPT 50-98% Table3, price heterogeneity dataset-dependent) + lim (formulation outstanding, prices stale); D155 (RouteLLM 65K Arena +120K Nectar $700) + lim (savings/arch outstanding); D157 (fragility distribution shift) + lim (body summary). Savings conditional on alignment, not auto.
- `p7-memory` PARAGRAPH `[D053,D054,D055,D113]` Paged/Radix/programs/APC + lim (table/scheduler/repo/version outstanding).
- `p7-kernels` PARAGRAPH `[D056,D057,D058,D066,D078]` FlashMLA/ETAP/TRT-LLM/FlashInfer/vLLM-docs + lim (code/methodology/repo/version/docs outstanding, numbers not independently verified).
- `p7-disagg` PARAGRAPH `[D059,D060,D061,D062]` Splitwise/DistServe/Mooncake/SARATHI + lim (placement/cost/algorithms/bodies outstanding, locator deferred). Joint-reading only for Mooncake/SARATHI follow-ups.
- `p7-compare` TABLE `[D154,D053,D056,D059]` 3 cols, lane contrast, architecture alone does not decide cost/throughput.
- `p7-limits` NOTE `[D154,D057,D061,D062]` limitations only (formulation/prices/methodology/bodies outstanding, numbers not verified, fragility bounds routing gains).

P7 musts O08 (Orca/continuous/Paged/vLLM/prefix/Radix/SGLang/FlashMLA/TRT/Splitwise/DistServe/Mooncake/disagg/offload/chunked/SLO) + O15 (FrugalGPT/RouteLLM/survey/fragility) → routing/memory/kernels/disagg/compare/deck. Survey unifier secondary-by-design, D158 DROP preserved.

## p8-specialization-jev (0P+3S, must O10, 6 blocks: 1H+5 factual)

Deck claim-only, 3 DIDs `D070,D071,D141` for all named facts (stack/sampler, typed decisions, alias/limits). Rate limits as platform limits, not throughput.

- `p8-launch` PARAGRAPH `[D070]` VENDOR claims 1-3 (stack/sampler/RLCD name, 70-500ms, 193.6x/444.6x with bias admissions) + lim 1-3 (repro outstanding D073 leads only, RLCD undisclosed, historical BOUND 2026-09-21T03:30:22Z current retired).
- `p8-concepts` PARAGRAPH `[D071]` VENDOR claims 1-3 (System One, group calibration no per-answer guarantee, text-only) + lim 1-3 (behavioral/calibration untested, API contract belongs to D142, historical BOUND 2026-09-21T04:13:55Z 255-cardinality current-only).
- `p8-alias` PARAGRAPH `[D141]` VENDOR claims 1-3 (alias→versioned ID, 250k tok/s +1200 req/min platform limits, no customer-data tuning) + lim 1-3 (behavioral untested, CJK weaker test-on-own, historical BOUND 2026-09-20T20:50:53Z alias 1.13 fixed 1.14 drift post-cutoff not conflicting).
- `p8-compare` TABLE `[D070,D071,D141]` 3 cols, page scope contrast, no throughput claim.
- `p8-limits` NOTE `[D070,D071,D141]` limitations only (repro/RLCD/calibration/contract outstanding, vendor quarantine, summary-scope only, world absence not proved, no unpublished citations). O10 LIMITATION preserved, no auto SAT.

P8 must O10 → launch/concepts/alias/compare/deck. D142 NOT cited (HOLD UNKNOWN summary-scope, no citations published); API body unfetched preserved via D071 limitation. vLLM current-only / AIPerf open / social leads not promoted (not in package).

## p9-capstones-measurement (2P+19S, must O11+O12, 7 blocks: 1H+6 factual)

Deck claim-only, 4 DIDs `D030,D032,D093,D119` for named facts (V4.1 checkpoint, DSA debut, SWE-Pro validity, GenAI-Perf docs). Other capstones/metrics generic taxonomy without versioned numbers in deck.

- `p9-capstones` PARAGRAPH `[D030,D032,D081,D126]` D030 (552B+196B Engram CED CSA2 FP4 890B/tok SWA replay DSpark, MX bindings backend-conditional) + lim (README dba1be0 README-scope CONFIRMED current UNCONFIRMED per-figure outstanding); D032 VERIFIED (DSA debut V3.1-Terminus, 50%+ cut, HF/GitHub/TileLang/CUDA, homepage no authority D125 anchor) + lim 1-2 (announcement scope, V3.2 non-Exp excerpts only); D081 (4-aspect upgrade Muon scaling refit vendor framing) + lim (blog not fetched D008 corroboration); D126 (DSA debut price transmission 50%+ App/Web/API HF/report/kernels) + lim (pages excerpts only).
- `p9-qwen-glm` PARAGRAPH `[D145,D130,D131]` D145 (51B PLE host tables, no Engram derivation located, parallel/unresolved) + lim (exhaustive search not claimed); D130 (2602.15763 MIT fp8 glm5_next BF16 sibling, secondary language cited for no fact) + lim (card summary only); D131 (Z.ai -3.01x attention -4.44x KV docs ratios) + lim (docs not fetched conditions outstanding). No cross-face mixing.
- `p9-bench` PARAGRAPH `[D088,D089,D090,D091,D092,D093,D094]` MMLU-Pro/GPQA/HLE/LiveCodeBench/SWE-bench/SWE-Pro/Terminal-Bench taxonomy + validity (splits/windows/Verified/Pro/public-commercial-held-out/version rules) + lim (construction/curation/collection/release/task/body outstanding, locator deferred, figures never mixed). No new numbers quoted.
- `p9-metrics` PARAGRAPH `[D095,D096,D098,D118,D119,D121,D122]` BFCL/tau/RULER/MLPerf/GenAI-Perf/harness/HELM taxonomy + lim (repo/paper/spec not consumed, harness pins outstanding). D119 (throughput/TTFT/ITL/request throughput, phased out in favor of AIPerf, no standalone AIPerf located) + lim 1-2 (repo not cloned, AIPerf open preserved as LIMITATION, docs-only taxonomy use loadbearing-free).
- `p9-compare` TABLE `[D030,D032,D093,D119]` 3 cols, fact vs non-cite contrast.
- `p9-limits` NOTE `[D030,D032,D093,D119]` limitations only (README/version/indexer/parity/derivation/conditions/body/harness/scaffold outstanding, no ranking/cross-comparison, AIPerf open).

P9 musts O11 (V4.1/Qwen/Kimi/GLM capstones, MiniMax/gpt-oss watch held, no nationality selection) + O12 (seed/metrics taxonomy, model/version/benchmark/date/harness/scaffold/budget/sampling/limits/pass@k/hardware/authority binding, Verified/Pro first-class) → capstones/qwen-glm/bench/metrics/compare/deck. GLM abstract-only, vendor ratios conditional, harness/scaffold/version outstanding preserved.

## 15 obligations → blocks (substantive, not auto)

- O01 → p1-scale/scheduling/compare/deck.
- O02+O09 → p2-fp8/optimizer/adapt/parallel/compare/deck.
- O03 → p3-origin/family/systems/depth/compare/deck.
- O04+O13 → p4-qwen/kimi/sparse/engram/foundations/cache/compare/deck (O13 as LIMITATION).
- O05+O14 → p5-eagle/reasoning/deploy/compare/deck (O14 as LIMITATION, Snell/s1/ThinkPrune/overthinking in reasoning, not O05).
- O06+O07 → p6-port/ptq/native/local/compare/deck.
- O08+O15 → p7-routing/memory/kernels/disagg/compare/deck (O15 as LIMITATION).
- O10 → p8-launch/concepts/alias/compare/deck (LIMITATION, no auto SAT).
- O11+O12 → p9-capstones/qwen-glm/bench/metrics/compare/deck.

Auto `must_cover_coverage` will list all content block_ids; substantive map above is review proof, not auto proof. Boundary dispositions auto `EXPLICITLY_STATED`; prose states key limits explicitly, remainder via auto block. No autolabel proof.

## Page balance (60 target / 75 max, unrendered)

p1 3pp + p2 5pp + p3 4pp + p4 10pp + p5 9pp + p6 6pp + p7 5pp + p8 4pp + p9 9pp =55pp実質＋overhead 5pp =60pp target, max 75 slack for dense background. 14 PRIMARY ~1pp each (14pp) + 116 SUPPORTING ~0.3pp each (~35pp) + thesis/intro/method overhead ~11pp. Splits add readability, not pages. No layout claim before rendering. Counts or coverage labels are not quality/layout proof.

No HOLD promotion (30 HOLD/5 EXCLUDED uncited, no MLflow/KEV8 outside-matrix, no Jev wiki/hub/explainer, no DSpark bundle as-of, no MXFP4/Dynamo/vLLM-current as historical pin), no new DID/HOLD scope, no GA efficacy/repro, no unsupported publisher numeric scope/date/watermark strengthening, no silently excluded Special (Jev mandatory + capstones/measurement + major lanes preserved). All factual assertions have package-local cited support; repeated cites within same package legitimate.
