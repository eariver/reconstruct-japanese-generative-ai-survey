# Author coverage DATA v2 — evidence and reviewer map (2026-12-26)

Corrected per [independent-coverage.md](../independent-coverage.md) findings. Prepared for
`.rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work`
(tool epoch `acde3d9f…`). **v1 is preserved unchanged** at `coverage/W34.json`,
`coverage/SP.json` and `../evidence.md`; corrected files are:

- `coverage-v2/W34.json` — 10 Architecture coverage rows + 2 reader requirements
- `coverage-v2/SP.json` — 15 Architecture coverage rows + 1 reader requirement
- `coverage-v2/evidence.md` — this file

Each JSON is exactly `{"architecture_coverage": [...], "reader_requirements": [...]}`
with only schema fields `package_id/requirement/status/reader_locations/detail` and
`requirement_id/status/reader_locations/detail`. `status` is the schema-`const`
`FULFILLED` author accountability assertion, not machine proof or research satisfaction.
Limitations are recorded in `detail` because the schema forbids extra fields; no
internal unresolved Discovery IDs appear in lexical `detail`/locations. No project
module was imported or executed, no Git/network/subagent/activation was used, and no
`candidate-work`/runtime/State file was written. Only read-only stdlib JSON/hash/parser
mirrors and existing strict page facts were used. External notes below use only the
active typed acceptance-revision proof for profile completeness.

## 1. Exact identities (read-only recomputation)

| Item | Bytes | SHA-256 / pages |
|---|---:|---|
| W34 `surveys/weekly/2026-W34/main.tex` | 54,260 | `72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19` |
| W34 `main.pdf` | 380,581 | `ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b` (strict pypdf: 15 pp) |
| W34 `references.bib` / `jgaisurvey.sty` | 12,701 / 6,620 | `c5bdc3f9…` / `b1f92004…` |
| W34 `sources/2026-W34/architecture-v2.json` | 24,447 | `9a76294ef05688c11fa6e114e96c98723e47c418522998ce835385c12a595615` |
| W34 `gates/architecture-approval.json` | 674 | `55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065` (binds `9a76294e…`, APPROVED) |
| W34 `production-profile.json` | 2,371 | `2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1` |
| W34 accepted surface `reader-surface-input-v2.json` | 101,135 | `f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a` |
| W34 pre-TeX review `reader-surface-semantic-review-v2.json` | 20,769 | `f2e97dc28c93e819d552f4e37e0e54a1a934bd3df8372ebd437c59565141a195` |
| **W34 active typed revision** `sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/candidate/profile-completeness.json` | 71,532 | `d869027aefce95cde4478b875204c7f930755d66cc4d86e330b82b3835d5fdc6` (overall `LIMITED`: 2 LIMITATION + 1 SATISFIED) |
| **W34 active checkpoint record** `sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/checkpoint/record.json` | 6,054 | `73ab28ea79da8bb13d7083d30eda7fa3188f060f0dbaa96a65e2407daae3ac48` |
| SP `surveys/special/efficient-llm-2026/main.tex` | 251,038 | `be39d51810c060da3502fa4db4d85ac654ce76f6242177dfb9ca3f86b93680e3` |
| SP `main.pdf` | 748,333 | `347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93` (strict pypdf: 65 pp) |
| SP `references.bib` / `jgaisurvey.sty` | 28,702 / 6,620 | `cc3917cb…` / `b1f92004…` |
| SP `sources/SP-efficient-llm-2026/architecture-v2.json` | 33,219 | `4af84ab37d60145407adf393a519077aeb5debaea33f0f8305fda636a858396c` |
| SP `gates/architecture-approval.json` | 700 | `472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54` (binds `4af84ab3…`, APPROVED) |
| SP `production-profile.json` | 13,748 | `aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45` |
| SP accepted surface `reader-surface-input-v2.json` | 256,796 | `28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411` |
| SP pre-TeX review `reader-surface-semantic-review-v2.json` | 24,467 | `b4e26a0e70e93428a9625c3b47c9006fd6e7936f2ec4c1ae339edd6e289176f1` |
| **SP active typed revision** `sources/SP-efficient-llm-2026/research/v2/acceptance-revisions/sp-repaired-20261112-r2/candidate/profile-completeness.json` | 34,249 | `b43786099456346b2eaf6f6f63f9636b5407aeedb8ba2c77840bac9adc915757` (overall `LIMITED`: 2 SATISFIED + 13 LIMITATION) |
| **SP active checkpoint record** `sources/SP-efficient-llm-2026/research/v2/acceptance-revisions/sp-repaired-20261112-r2/checkpoint/record.json` | 6,300 | `2a528ed533010da6acc9efaef0e24fb59be62417724b00919e0c2f6983fec9f5` |

Only the active typed acceptance-revision profile-completeness and checkpoint proof
above is cited as profile-completeness authority here. Active EFF-O10 rationale includes: vendor-historical
Jev first-party core bound with CDX-match rows, vendor quarantine, RLCD name-only, no
independent benchmark; contract/calibration body unfetched; RLCD internals undisclosed;
independent calibration/reproduction outstanding (community leads, unresolved follow-up,
no calibration protocol); vLLM recipe and Dynamo dev current-only quarantined in
Appendix-A; current 1.14 model drift post-cutoff with no back-projection; architecture
attributed via V4.1 report §S2.4.3 + historical README `dba1be0`.

## 2. W34 — coverage mapping (pages/anchors for reviewers)

PDF facts: cover p1; frontmatter `今週の読み方 — 安い入口と、その先の権限` +
`Evidence / scope boundary` p2; Section 1 p2–4; Section 2 p4–6; Section 3 p7–8;
Section 4 p8–10; Section 5 p10–11; Section 6 community p11; Section 7 final
summary p11–12; references p12–15. W34 fidelity is `NOT_APPLICABLE`; locations are
real heading/block anchors, not parsed machine locations. Surface block IDs refer to
`sources/2026-W34/publication/v2/reader-surface-input-v2.json`.

| JSON row | PDF pages & anchors | Recorded limitations (detail) |
|---|---|---|
| P1 current-relevance | p2–4: Section 1 heading p2; Sol/Bedrock/Grok/Imagen p2, DeepSeek/Alibaba/peripheral p3; table p3–4 (`p1-compare`); decision p4 | Sol period stated as **少なくとも** 2026年11月21日まで; Vertex vs Gemini-API date discrepancy, date-only boundary items, secondary DeepSeek tariff figures not cited, Sep 3 AWS mirror out of period, console-only regional availability, no workload measurements/deployment claim |
| P1 buyer-caution | p3–4: `p1-buyer-paper` p3; table note `p1-table-note` p4; decision `p1-decision` p4 | The Commercial Tax is an author report without reproduction/significance/independent audit; license/cost disclosure audit only, not a product event/deployment; terms unresolved |
| P2 current-relevance | p4–6: Alipay/Payments/Claude p4, Slack/Mistral/Dogwood/Runway/Memory/control bullets p5; table p6; decision p6 | Vendor outcome framing not measured; merchant/ecosystem scale, retention scope, plan details, speed/quality/review-burden improvements unconfirmed |
| P2 tech significance | p5–6: paper intro p5; `From LLM Inference to Agentic Workloads` p5–6; `A Jagged Frontier` p6 | Both author-reported without independent reproduction/significance/held-out audit; no specific product deployment; affiliations attribution only; A Jagged Frontier does not invalidate specific deployments |
| P3 current-relevance | p7–8: History/Messages/Copilot/Antigravity/Kimi/Replit p7; table p8; decision p8 | Sep 8 capture snapshot dates vs W34 entry timing unresolved; secondary OS/work-use claims unverified; privacy beyond notes not independently tested; rollout/plan details missing |
| P3 tech significance | p7–8: Copilot JetBrains/Slack/Teams bullets p7; Antigravity/Kimi/Messages p7; table p8; decision p8 | Output quality/review burden, Luna capability, price-cut causality (Section 3 Replit only), plan/rollout specifics unmeasured or vendor narrative; no quality/limit overclaim |
| P4 current-relevance | p8–10: Teens/Astra/ZDR p8–9; KEV/supplements p9; table p9–10; decision p10 | Vendor estimates/preliminary status without external verification; ZDR boundaries/CSAM exception summarized not legal text; Private Safety Processing preview/whitepaper not proven; KEV listing only (no exploitation/fix completeness) |
| P4 tech significance | p8–10: Astra p8; ReFrame/Varonis/Defender's Window p9; table p10 | ReFrame author report only, no reproduction/significance/audit, test-time mechanism only and no closed-source retraining-free deployment proof; researcher attribution separated; monitoring compute is vendor estimate |
| P5 current-relevance | p10–11: OpenRouter/PORTS/Firefly/Pika p10; table p11; decision p11 | Deal terms absent; press transaction figures unused; 2028/ratepayer/financing plans not completed facts; mixed sec/min pricing not compared; Pika Aug 14 date-only boundary unresolved |
| P5 tech significance | p10–11: Pika/Firefly/PORTS paragraphs p10; table/decision p11 | Terms, quality/scope, provider claims/non-normalized multiples not verified; equipment/procurement separated from model performance/release; vendor economics not upgraded to measured facts; price-cut causality is not claimed here (only Section 3 Replit) |
| FINAL_SYNTHESIS | p11–12: Section 7 `今週の総括 — 分布と統治の週`, 3 paragraphs | Synthesis of reported deltas only; retains uncertainty and source limits; adds no independent verification |
| WEEKLY_COMMUNITY_MOVEMENT | p11 Section 6 `コミュニティの動き — 確認できた範囲` scope note (X-observation lead/refusal) + p3 Section 1 peripheral Grok Bot bullet (`p1-bullet-c066`: plan names, Aug-26 page re-dating, free-trial/Enterprise-waitlist caveat) | Section 6 itself records only the X-observation lead and refusal to use it as timing/content authority/reader link; plan names/page redating/waitlist detail lives in Section 1 peripheral bullet; no wider community trend claim |

## 3. SP — coverage mapping (numbered Section locations only)

PDF page starts: cover p1; frontmatter/TOC p2; Section 1 p3; S2 p5; S3 p13;
S4 p19; S5 p29; S6 p34; S7 p40; S8 p47; S9 p49; S10 p58; S11 p58; references
begin p59 (through p65). All SP subsection headings are starred (`\subsection*`)
and are **not** valid fidelity locations; every JSON location is an exact unstarred
`Section N — title` string. The standalone mirror confirmed all 11 sections resolve
with `visible_chars >= 1`; all 11 are used.

| JSON row | Pages & anchors (subsections / representative notes) | Recorded limitations (detail) |
|---|---|---|
| p1 / EFF-O01 | S1 p3–5: 規模拡大の出発点と配分の見直し p3; 生成の二相を分ける p3; timeline/見取り図 p4; Kaplan/Chinchilla/Orca notes p4–5 | Abstract-level scaling forms; coefficient/isoFLOP/scheduling details and throughput numbers not consumed; 20 tokens/param not universal; no ranking/measured speedup |
| p2 / EFF-O02 | S2 p5–12: 低精度の型と学習目的 p6; 更新・蒸留・適応 p6; データ配分と分散並列 p6; timeline/synthesis p7; FP8 p7, DeepSeek-V3/Muon/Hinton/LoRA p8, DoReMi p9, parallel notes p10–12 | FP8 scaling law/layer recipes, DeepGEMM code/numerics, DeepSeek-V3 infra/eval tables, Qwen3-Next blog body, communication analyses/tables unconsumed; FP8/DoReMi URL mismatch unresolved in prose; paper reports not independent reproduction |
| p2 / EFF-O09 | S2 p5–12 (`Hinton/LoRA/R1` notes p8–9) + S6 p34–40 (QLoRA p36, SparseGPT p37) | Mechanism/positioning only; temperature/rank-sweep/RL pipeline/distillation eval/pruning-retraining details and quantitative quality-capacity tradeoff unconfirmed; boundary-excluded extra items not covered; no generic tutorial |
| p3 / EFF-O03 | S3 p13–18: 条件付き計算の系譜 p13; 計算・通信・深さの条件付け p13; timeline/synthesis p14; Shazeer p14, GShard/DeepSeekMoE p15, Mixtral p16, V4/V4-Flash p17–18 | LayerSkip/early-exit present but no DeeBERT equivalent in S3; active acceptance has it supplement-bound identity-only, body outstanding; V4.1-specific MoE detail absent from S3; GLM MoE lineage, MiniMax and gpt-oss absent from reader text; gate equations/granularity/MLA/communication/capacity/dropout/card body/mirror pins unconsumed; no numeric comparison |
| p4 / EFF-O04 | S4 p19–29: KV共有と精密な注意 p19; 系列混合と2026年の旗艦 p19–20; 条件付き記憶 Engram p19–20; timeline/synthesis p21; FlashAttention/Kimi/KDA p22–24, V3.2/GLM-5 p24–25, KV-cache notes p28 | Per-figure/per-task/appendix tables, per-figure appendix pins/outstanding ablation/license pins (Kimi report non-commercial/no-modification distinguished from weight license), warm-up, allocation curves, kernel code/numbers/audit and independent reproduction unconsumed; vendor ratios quarantined; text does not use name “Causal Encoder–Decoder” (only 8B encoding / 16B decoding and CSA2/SWA) |
| p4 / EFF-O13 | S4 p19–29: 条件付き記憶 Engram p19–20; synthesis p21; Engram note p23; Engram repo p25 | **Reader vs upstream:** prose omits kNN-LM/RETRO names and Qwen-PLE parallel-lineage assessment and states search-precedent boundary/Qwen derivative evaluation out of scope; **active upstream Evidence** records kNN-LM/RETRO boundary precedents consumed and Qwen-PLE parallel/unresolved; reader-facing non-reflection is recorded as a gap, not satisfaction. Engram curves/learning-cost/code/demo/figures/independent reproduction unconsumed; static-lookup fusion/allocation-curve detail outstanding |
| p5 / EFF-O05 | S5 p29–34: 推測的復号の考え方と発展 p29; timeline/synthesis p30; EAGLE p31, vLLM MTP p32–33, Medusa p33 | Acceptance proofs/draft trees/acceptance tables/verifier training/batch sensitivity/lossless quality interaction/training cost unconsumed; DSpark and Qwen MTP individual verification absent from S5 (fragments elsewhere, e.g. S4 p20, S7 p41, S9 p50, S10 p58); active limitation: DSpark current-only pinned 2026-09-20 **UNVERIFIED** (topology-conditional, DSpark-only/MTP-dropped, AMD conditions), exact recipes-repo path unresolved for historical verified status; no independent confirmation |
| p5 / EFF-O14 | S5 p29–34: テスト時計算の配分と切り詰め p29; timeline/synthesis p30; Snell/ThinkPrune p31–32, Overthinking p32, s1 p33 | Verifier/revision ablations, generalization beyond specific models/math, training cost, reversal causality and full tables unconsumed; no independent reproduction; survey follow-ups deferred (2 upstream), absent from prose; effort-control only via serving-doc current-only mention (unconfirmed); adaptive-TTC taxonomy/production effort-control binding out of prose scope |
| p6 / EFF-O06 | S6 p34–40: 量子化の分け方 p34; 容れ物と実行環境 p34–35; timeline p35; synthesis p36; int8/QLoRA p36, SparseGPT/BitNet/GGUF/llama.cpp p37, GPTQ/SmoothQuant p38, AWQ/BitNet1.58/MX p39–40; + S2 FP8 p6–7, S4 FP4-KV p23, S9 V4.1 card p50 | Outlier/layer-error/smoothing/salience/optimizer/OBS/training-stability/spec/benchmark/code/rebuild/quantization-quality/adoption pins unconsumed; **quoted figures** (3–4-bit weights, 50–60% sparsification, 3B trit comparison etc.) remain conditioned paper/provider reports, never independent reproduction; Unsloth quality numbers vendor-measured; GGUF is container not algorithm |
| p6 / EFF-O07 | S6 p34–40: 容れ物と実行環境 p34–35; GGUF/llama.cpp p37; merged PR 27742 p38; vLLM Ascend/Unsloth p40; + S3 KTransformers p14/note p17 | Spec/repo code audit, correctness/performance of port, independent rebuild/measurement, GGUF quality verification, version pins, industrial adoption and full docs bodies unconsumed; Unsloth numbers vendor-measured |
| p7 / EFF-O08 | S7 p40–47: KV管理・再利用・カーネル p41; 前後段の分離とスケジューリング p41; ルーティングとカスケード p41; timeline/synthesis p42; PagedAttention p42, SGLang/FlashMLA/Splitwise p43, TensorRT/FlashInfer p45, DistServe/Mooncake/SARATHI p46; + S1 Orca p3–4/note p5 | Code/measurement/version/placement/goodput/eval/scheduler/kernel-speed tables unconsumed; Mooncake/SARATHI bodies abstract-scope upstream; TensorRT-LLM coverage scope limited; architecture alone does not determine cost/throughput; no independent verification |
| p7 / EFF-O15 | S7 p40–47: ルーティングとカスケード p41; timeline/synthesis p42; FrugalGPT p43, RouteLLM and router fragility p44 | Reader prose uses no 2026 secondary survey and leaves formulation/price staleness unresolved; fragility conditions retained; active upstream has survey secondary-by-design with deferred follow-ups, but reader prose has **no future-handling statement** (boundary-preservation gap recorded); savings/routing ablations/independent behavior verification unconfirmed; excluded candidate not covered |
| p8 / EFF-O10 | S8 p47–49: 生成を避けるという設計選択 p47; Jev 1.13の別名・利用上限・適用条件 p47; timeline/synthesis p48; Jev launch/concepts p48, models p49 | Provider announcement “新しいモデル構成” is provider claim; reader architecture description limited to sampler/output semantics. RLCD internals/calibration quality/non-English precision/API contract/contract-spec+calibration body/calibration measurements/independent benchmarks absent; **precedent/parallel specialization lineage not present in prose → uncovered reader gap**, not claimed out-of-scope; active limitations absent from prose include vLLM recipe + Dynamo dev current-only quarantine, contract/calibration body unfetched, V4.1-report/README architecture attribution; 1.13 historical vs 1.14 post-cutoff drift separated; no independent reproduction |
| p9 / EFF-O11 | S9 p49–58: flagship p50; benchmark taxonomy p50; efficiency measurement p50–51; timeline/synthesis p51; V4.1 card/V3.2 p52, Qwen p53–54, GLM p54–55; + S4 Kimi p19–20/p22/KDA p24; + S10 cross-family comparison p58 | V3.2-Exp explicitly **announcement-only** (mechanism/formula/equivalence not proved in prose; active limitation launch supplement-bound narrow); current card drift, per-figure numbers/scaffold/harness/version pins/measurement conditions/card and blog bodies/task sets/grading protocols unconsumed; MiniMax/gpt-oss watches not in prose; GLM abstract/card/docs scope; Kimi independent reproduction open; no cross-ranking |
| p9 / EFF-O12 | S9 p49–58: benchmark taxonomy p50; efficiency measurement p50–51; timeline/synthesis p51; SWE-Pro p52–53, GenAI-Perf p53, MMLU-Pro p55, GPQA p55–56, HLE/LiveCodeBench/SWE-bench p56, Terminal-Bench p56–57, BFCL/tau/RULER p57, MLPerf/HELM p57–58 | Full task sets/grading protocols/bodies, SWE-Pro section-level read, SWE-Bench Pro Verified addendum body, AIPerf standalone surface, harness/version/per-figure pins and complete benchmark history unconsumed; conditions bound; no cross-ranking |
| FINAL_SYNTHESIS | S11 p58–59: heading `この号の総括` p58; 3 paragraphs p58–59; references start p59 | Synthesizes the transition and source/limitation boundaries; adds no new verification; inherits each section/note limitation |

### Reader prose vs active upstream Evidence (do not conflate)

- **EFF-O13**: reader prose does not name kNN-LM/RETRO/Qwen-PLE and states search-
  precedent boundary/Qwen derivative evaluation out of scope; active upstream
  acceptance records kNN-LM/RETRO precedents consumed and Qwen-PLE parallel/unresolved.
  The reader gap is recorded as a gap, not satisfaction.
- **EFF-O10**: reader prose carries vendor announcements/saved docs and limited
  sampler/output description; active upstream Acceptance binds vendor-historical Jev
  core, records contract/calibration body unfetched, RLCD name-only, vLLM recipe/Dynamo
  dev current-only quarantine, independent calibration/reproduction absent, V4.1
  report/README architecture attribution, and 1.14 drift no-back-projection. Reader
  prose also does not cover precedent/parallel specialization lineage.
- **EFF-O03**: active acceptance has higher-level LayerSkip/early-exit core intact and a
  DeeBERT-equivalent item supplement-bound with body outstanding; reader §3 has
  LayerSkip/early exit but not that DeeBERT equivalent. V4.1-MoE/GLM/MiniMax/gpt-oss
  absences remain reader-gap facts.
- **EFF-O04**: active acceptance records section/appendix-map scope and outstanding
  per-figure/appendix/ablation/license pins (Kimi non-commercial/no-modification vs
  weight license); reader prose states the corresponding gaps/limited scope.
- **EFF-O05**: active acceptance records DSpark current-only pinned 2026-09-20
  UNVERIFIED with unresolved historical recipes-repo path; reader §5 lacks DSpark/Qwen
  MTP individual verification (only fragments elsewhere), no independent confirmation.
- **EFF-O14/O15**: active acceptance records deferred survey follow-ups and secondary
  survey design; reader prose states adaptive taxonomy/production effort-control out of
  scope (O14) and unused 2026 secondary survey with formulation/price staleness (O15),
  but has no future-handling statement for deferred O15 follow-ups (gap recorded).
- **EFF-O06/O11**: quoted figures remain conditioned paper/provider reports, not
  independent reproduction; V3.2-Exp remains announcement-only with mechanism not
  proved; active limitations are not upgraded to satisfaction.

## 4. Obligation mapping (active typed revision) including 13 SP limitations

W34 **active** profile completeness (`w34-repaired-20261112-r2/candidate/profile-completeness.json`,
`d869027a…`, 71,532 B; checkpoint `73ab28ea…`) is overall `LIMITED`: **2 LIMITATION +
1 SATISFIED**, plus 5 residual limitations. It is not closed satisfaction:
- `weekly:current-relevance` — **LIMITATION**: active rationale: in-window coverage is
  broad (434 identities screened; 409 evidenced) but long-tail community-signal items
  and date-precision boundaries leave residual uncertainty. Reader map: S1/frontmatter
  p2–4; residuals include SOCIAL-only/DailyX items and date-only boundary precision,
  not treated as closed.
- `weekly:technical-significance` — **LIMITATION**: active rationale: first-party
  bodies consumed for high-signal items; paper results stay maker-reported and
  provisional materiality awaits review. Reader map: Sections 1–5 buyer-caution and
  author-report placements; no independent measurement upgrade.
- `weekly:carry-over` — **SATISFIED** at research-profile level only (single inherited
  MiniMax recheck, no promotion; disposition in screening reconciliation); no
  reader-facing carry-over section exists; reader prose covers W34 deltas.
- W34 5 active residual limitations: (1) twelve arXiv items lack HTML full text (PDF
  text extraction instead), (2) several DailyX/sol-only items retain SOCIAL-only
  authority with bounded first-party gaps, (3) Grok Bot page re-dated Aug 26; Aug 21
  timing rests on DailyX X observation, not page bytes, (4) AWS Sol-pricing mirror is
  post-cutoff (Sep 3); pricing authority is OpenAI first-party only, (5) provisional
  materiality is execution-side only; semantic review required before Selection.

SP **active** profile completeness (`sp-repaired-20261112-r2/candidate/profile-completeness.json`,
`b4378609…`, 34,249 B; checkpoint `2a528ed5…`) is overall `LIMITED`, closure
`status=LIMITED`, open material obligations 0, **15 obligations = 2 SATISFIED + 13
LIMITATION**. The 13 LIMITATION rows are not upgraded to SATISFIED:
- SATISFIED: `EFF-O01` (S1; bottleneck-model core bound by Kaplan/Chinchilla origins,
  Orca split and Dynamo 2026 instance; body-level tables outstanding but no structural
  gap), `EFF-O07` (S6 + S3; GGUF boundary, llama.cpp, KTransformers/Ascend/Unsloth/port
  bound; code/spec/independent verification/version pins/adoption still open).
- **13 LIMITATION obligations**:
  1. `EFF-O02` — S2: FP8/DoReMi supplement-bound verified identities but bodies
     abstract-scope; accepted excluded item not covered; URL mismatch unresolved in
     prose; unconsumed bodies/tables; no independent reproduction.
  2. `EFF-O03` — S3: 15 KEEP core through DeepSeekMoE/Mixtral/MoD/LayerSkip/
     Expert-Choice/MegaBlocks; DeeBERT-equivalent supplement-bound body outstanding and
     absent from reader S3; V4.1 MoE detail/GLM MoE/MiniMax/gpt-oss absent; gate/
     ablation/kernel/card/mirror pins unconsumed.
  3. `EFF-O04` — S4: 31 KEEP core; reports section/appendix-map scope; per-figure B/C,
     ablation and license/pin gaps outstanding (Kimi report non-commercial/no-
     modification vs weight license; per-figure appendix pins); Causal Encoder–Decoder
     name absent; figures/ratios quarantined; independent reproduction open.
  4. `EFF-O05` — S5: EAGLE/Qwen/Medusa/MTP gaps; DSpark current-only pinned 2026-09-20
     UNVERIFIED (topology-conditional, DSpark-only/MTP-dropped, AMD conditions) and
     unresolved exact recipes-repo path; DSpark/Qwen MTP specifics absent from S5
     (fragments elsewhere); vendor self-comparison quarantine; no independent confirmation.
  5. `EFF-O06` — S6 + cross-sections S2/S4/S9: 21 KEEP core; quoted figures remain
     conditioned paper/provider reports, not independent reproduction; unconsumed
     outlier/error/smoothing/salience/solver/stability/spec/benchmark/code/rebuild/
     quality/adoption details; Unsloth vendor measurements; port merge existence only.
  6. `EFF-O08` — S7 + S1: 30 KEEP core; Mooncake/SARATHI bodies abstract-scope upstream;
     code/measurement/version/placement/goodput/eval/scheduler/kernel tables
     unconsumed; architecture alone not cost/throughput; TensorRT-LLM limited scope.
  7. `EFF-O09` — S2 + S6: Hinton/LoRA/QLoRA/SparseGPT/R1 core intact; accepted excluded
     extra work not covered; temperature/rank/RL/eval/pruning-retraining/tradeoff details
     and generalization unconsumed; no generic tutorial.
  8. `EFF-O10` — S8: active rationale binds vendor-historical Jev core with CDX matches,
     vendor quarantine, RLCD name-only, no independent benchmark; contract/calibration
     body unfetched; RLCD internals/calibration/non-English/API/calibration measurements
     absent; vLLM recipe + Dynamo dev current-only quarantine; V4.1 report §S2.4.3 +
     historical README `dba1be0` architecture attribution; 1.13 historical vs 1.14 drift
     no back-projection; reader prose lacks precedent/parallel lineage exploration
     (uncovered gap, not "out-of-scope" claim).
  9. `EFF-O11` — S9 + S4 + S10: 4 capstones section-level partial scope; V3.2-Exp
     announcement-only (mechanism not proved); GLM abstract-scope; MiniMax/gpt-oss
     watches held not in prose; current card/per-figure/scaffold/harness/version pins
     outstanding; no ranking.
  10. `EFF-O12` — S9: methodology core only; SWE-Pro section read/Verified addendum/
      AIPerf standalone/harness pins/full task sets/grading protocols unconsumed; no
      cross-ranking.
  11. `EFF-O13` — S4: Engram body-level allocation law/delta table, official repo
      release-level; active Evidence has kNN-LM/RETRO boundary precedents consumed and
      Qwen-PLE parallel/unresolved; reader prose omits names/boundary assessment and
      marks search-precedent boundary/Qwen derivative evaluation out of scope
      (reader-facing gap recorded, not satisfaction); static-lookup fusion/allocation-
      curve detail outstanding.
  12. `EFF-O14` — S5: Snell/s1/ThinkPrune/overthinking headline scope; effort-control
      only via vLLM current-only mention; survey follow-ups deferred (2 upstream) and
      absent from prose; per-table ablations outstanding; adaptive-TTC taxonomy and
      production effort-control binding out of prose scope.
  13. `EFF-O15` — S7: FrugalGPT/RouteLLM section scope; active upstream has survey
      secondary-by-design with deferred follow-ups; reader prose uses no 2026 secondary
      survey and leaves formulation/price staleness unresolved, with **no future-
      handling statement** (boundary-preservation gap recorded); fragility conditions
      retained; excluded item not covered; ablations unconfirmed.

SP active residual limitations (5): wrong-identity canonical locator bytes for several
Discovery records (frozen-validated supplement is citing authority; amendment deferred),
full-body section/ablation detail outstanding for most paper records, Jev independent
reproduction/evaluation thin with vendor claims quarantined, AIPerf standalone surface
and MiniMax/gpt-oss mechanism contributions unconsumed/unconfirmed, and per-figure/
harness/version pins outstanding.

## 5. Reviewer cautions

- `FULFILLED` is schema-forced author accountability, not research satisfaction or
  proof. The maps are truthful **limited reader coverage**; active upstream Evidence
  limitations and reader-prose gaps are distinguished above. Gaps are not hidden and
  must not be read as satisfied (notably EFF-O03/O04/O05/O10/O11/O13/O14/O15).
- No unresolved internal Discovery IDs appear in lexical JSON `detail`/locations; active
  proof references are in this external evidence file only. The only profile-completeness
  authority used here is the active typed acceptance-revision copy and its active
  checkpoint record.
- SP locations remain exact numbered `Section N — title` values (em dash U+2014);
  `Subsection N.M` is invalid because all SP subsections are starred. W34 locations are
  reviewer-readable anchors only and are not TeX-parsed.
- No canonical manifest/bundle/Gate/stage output was built or written; no State action;
  v1 packet files remain unchanged for audit comparison.
