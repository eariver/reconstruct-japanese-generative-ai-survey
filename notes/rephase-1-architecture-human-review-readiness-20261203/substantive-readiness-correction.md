# 実質的 readiness 補正 — W34 saved-body semantic比較＋初期評価訂正（controlling）

2026-12-03。bounded分析・文書のみ。実行・承認・Gate-code trace・durable提示ではない。No new capture/network/Git/import/runtime/State/output edits/subagents。初期`substantive-readiness-assessment.md`＋machineは保存し改変・削除しない。本書＋machineがcontrolling。tool開示：`apply_patch`不在のため`write`で新規2点のみ作成。

Root `astra-working-resolution.md` §§1–2指示への応答：開示が未知をnonblockerにしない、Humanがwhole-corpus証明を求めるか否かにsufficiencyを条件付けしない、一括再読も要求しない。risk-directedな実質比較でplausibleな別packageを検証する。SP PRIMARYの編集role訂正、Human pendingの誤BLOCKING化の撤回、PDFは後段Preview要件として分離、現在loadbearingと将来optional detailを区別する。

## 1. 方法・カバレッジ記録（全文読了主張なし）

対象は保存済みprimary bodiesのみ。`Read`＋`bash python3 -c`（stdlib `re`、in-memory、read-only）で見出し・Abstract・該当節の意味部分を抜粋。parse/hashからの全文読了主張はしない。各bodyの全量ではなく下記節のみを新規に読んだ。

| 対象 | 保存path（deaa runtime内） | bytes | 新規に読んだ節（本unit） |
|---|---|---|---|
| 19534 AEGIS | `sources/2026-W34/execution/luna/w34-screening-evidence-after-sol-discovery-r2/evidence-bodies/arxiv/2608_19534.html` | 1046566 | Abstract、Contributions（triple-channel＋Theorems 1-3言明）、VI-B（ROUGE-1 ≥0.87→≤0.005、PPL、Table II ablation）、VII-B Limitations見出し＋future work（robust-PCA lower bound未証明、calibration coarse pilot）、Appendix G License Summary、コードlink不在の確認（github抽出0件） |
| 21095 TrustworthyRAG | `.../arxiv/2608_21095.html` | 197521 | Abstract、III-A/B/C（NLI＋5-signal＋Trust Index T式）、IV-V（TruthfulQA 91%/precision 100%/instruction-injection recall 100%、ROC-AUC 0.73-0.81、secure-coding F1 92%）、VI Discussion、VII Conclusion、コードlink `https://github.com/GPT-Laboratory/TrustworthyRAG`、ICSEA 2026 camera-ready一行、dedicated Limitations節なしの確認 |
| 18591 BudgetDoc/DRB | `.../arxiv/2608_18591.html` | 230313 | Abstract、3.1 BudgetDoc（360 base×25 configs＝9000 pairs）、3.2 DRB（SigLIP-2＋Qwen3-0.6B、F1 0.753）、4.3（9/15 configsでmatch/improve、upto 99% cost reductions）、5 Analysis、6 Conclusion、Limitations 3 bullets（新provider calibration要、document-only、latency overhead）、License CC BY-NC-SA 4.0 |
| 選定15127 | `.../arxiv/2608_15127.html` | 314048 | Abstract、§§1-3（AgentSysBench 10 apps＋instrumentation）、§§4-7（non-LLM dominance、28GB/session、32x heterogeneity、29-40% latency削減等）、dedicated Limitations見出しなしの確認、license行 |
| 選定16096 | `.../arxiv/2608_16096.html` | 414077 | Abstract、§§1-3（MuSiQue/HippoRAG-2、NV-Embed-v2 non-commercial、Tasks A-D、cost model）、§§4-6、§6 Limitationsあり、own code `Toryx-AI/commercial-tax-multihop-retrieval` |
| 選定18389 | `.../arxiv/2608_18389.html` | 388712 | Abstract、SPT catalog＋Experiments（2 scaffolds×4 models、max 6.7pp drop、6/16 significant、jagged frontier）、dedicated Limitations見出しなしの確認、own code `CSU-TrustLab/jagged-frontier` |
| 選定21100 | `.../arxiv/2608_21100.html` | 711224 | Abstract、§3（utility dominance＋reasoning inertia）、§4 ReFrame（evidence-generation＋rewrite-routing）、§5（defense/awareness/oversensitivity＋utility維持）、own Limitations記述の所在確認（existing-methods限界の図示＋本文限界言及、選定cardはAUTHOR_CLAIM維持）、License CC BY 4.0 |
| KEV HTML shell | `.../evidence-bodies/official/w34-event-c006__www-cisa-gov-known-exploited-vulnerabilities-catalog.html` | 281297 | 先頭JS bundle＋CSSのみ可読、catalog事実なし。CVE文字列85件はJS内に埋め込みのみ。feed事実の根拠に未使用 |
| KEV feed | `.../official/w34-event-c006__cisa-kev-feed.json` | 1696769 | `count 1695`、`dateReleased 2026-09-04`、`catalogVersion 2026.09.04`、W34 window内9件の日付・ID・vendor/product名のみ列挙（下記）。本文9件の詳細消費はしない |
| MSRC shell | `.../official/w34-event-c055__msrc-microsoft-com-update-guide-vulnerability-cve-2026-24301.html` | 2717 | `You need to enable JavaScript`のみ可読、CVE bytesなし。Varonis researcher body 265189Bは本unit再読せず、既存card消費（claim-1〜3 VERIFIED researcher、PARTIAL全体）を再利用 |

旧per-DID/readscopeの所在：`notes/rephase-1-selection-architecture-20261105/w34-read-scope-and-pins.json`＋`w34-r2-body-read-ledger.md`（26 bodiesのbytes/SHA/節列挙、ただしr2判断は汎用テンプレ）、evidence task/result JSONs（§2引用）。body不在・fetch欠落はない。全path実在を確認済みのため「absent blocker」なし。

## 2. Per-target grounded所見（推測・発明なし）

### 2.1 19534 AEGIS（score 17 KEEP、HOLD） vs 選定4

- 実質：federated LLM fine-tuningのgradient inversion防御。triple-channel（attention freeze＋embedding/MLP flooding）、Theorems 1-3形式保証、11 LLMs×6 benchmarks、Attack ROUGE-1 ≥0.87→≤0.005（≥99% reduction主張）、PPL維持、Table II ablation（AEGIS-2ch vs full、GPT-2-XLでChannel 3必要）。VII-Bでrobust-PCA lower bound・calibrationをfuture workに明示。コードlinkなし（limitation-1通り）。
- 選定比較：21100 ReFrameと同じsafety/securityだが脅威モデルが異なる（federated privacy vs multimodal jailbreak）。現HOLD理由「infra debate」は誤分類で、P4 safety-security-governanceが正しい対照先。21100もAUTHOR_CLAIM・no reproduction・no deploymentで、method-without-deploymentは両者に共通。形式保証・11モデル評価は21100のbenchmark報告と同等以上に具体的。コード不在は21100（コードなし確認ではgithub 0件だがcardはartifact言及なし）・15127と同列で、16096/18389/21095のown code有無だけで選別基準にできない。
- paperbox relevance：VERIFIED vendor核の置換ではなく、P4内のsecond safety noteまたはprivacyサブboxとしての追加がplausible。現dossierはgeneric「method-without-event」でHOLDにし、ReFrameとの実質差（federated vs test-time、formal guarantee有無、コード有無）を比較していない。
- 判定：**dossier gapとしてBLOCKING（提示前是正要）**。selection変更を命じないが、HOLD維持ならP4対照での具体的理由（例：federated privacyはW34統治thesisの周辺、formal保証は未独立検証、コード不在でDraft引用不可等）をdossierに追記するか、P4 note追加のいずれかをSolが選ぶこと。現状の汎用理由ではHumanは判断できない。

### 2.2 21095 TrustworthyRAG（score 16 KEEP、HOLD） vs 選定4

- 実質：RAG poisoning検出のEvaluation Agent（NLI＋5-signal＋Trust Index）。TruthfulQA 91%/precision 100%、instruction-injection recall 100%、in-place editはhard、ROC-AUC 0.73-0.81、secure-coding F1 92%。ICSEA 2026 camera-ready、own codeあり。dedicated Limitations節なし（parsing observation通り）。
- 選定比較：16096（retrieval cost license監査）と21100（multimodal safety）の中間に位置するRAG integrity。16096がP1 buyer-caution sidebar、21100がP4 safety noteとして選ばれているのに対し、21095は両方に触れるがどちらにも入っていない。AUTHOR_CLAIM・no reproduction・no deploymentは選定4と同一。コード・venueは選定4平均以上。現HOLD理由「method insight、not weekly event」は15127/16096の選定理由（background/contextualだが選定）と整合しない。
- paperbox relevance：P1/P2 cost debateのRAG信頼性sidebar、またはP4のRAG-poisoning noteとして、現4紙boxと並ぶ5紙目候補になり得る。VERIFIED核置換ではなくpaperbox拡張の問題であり、root指摘通り別paperbox relevanceとして評価すべき。
- 判定：**dossier gapとしてBLOCKING（提示前是正要）**。HOLD維持なら「なぜ16096/21100は選定で21095はHOLDか」の具体差（例：RAGAS/ARESとの差別化不足、cross-dataset generalisation要calibration、poisoned-context検出≠adoption阻止等）をdossierに明示すること。汎用「maker-reported」だけでは選別基準にならない。

### 2.3 18591 BudgetDoc/DRB（score 15 KEEP、HOLD） vs 選定4

- 実質：compute-optimal document inferenceの軽量estimator。BudgetDoc 3 tasks×2 families×可変budget、DRB 1Bでordinal 7-class F1 0.753、9/15 configsでmax-budgetと同等以上＋cost削減（upto 99%主張）、GPT極端削減、TAT-DQA最難。Limitations 3 bullets（新provider要calibration、document-only、latency overhead）を明示。License CC BY-NC-SA。
- 選定比較：P1 pricing/cost debateに最も直結する定量主張。15127（AgentSysBench 10 apps、29-40%削減等）がP2 mechanism backgroundとして選定、16096（license/cost監査）がP1 sidebarとして選定されているのに対し、18591は「overlaps P1 without displacing VERIFIED」でHOLD。定量性・Limitations明示・5 frontier models評価は選定2紙と同等以上。document-only限定は16096のMuSiQue限定・15127のbenchmark提案限定と同種のscope限定であり、単独で排除理由にならない。
- paperbox relevance：P1 sidebarの代替・追加、またはResearch-Notes box内のcost-estimation noteとしてplausible。VERIFIED delta置換ではなくpaperbox構成の問題。
- 判定：**dossier gapとしてBLOCKING（提示前是正要）**。HOLD維持ならscope差（document-centric vs general serving、estimatorのtransfer限界：Gemini transfer可・GPT large F1 loss・cross-family限界等）をP1/P2対照で明示すること。現状の「overlaps without displacing」は選定紙にも当てはまる汎用文言で選別になっていない。

### 2.4 KEV shell vs feed（c006）

- 実読：HTML 281KBはJS application shellでcatalog事実を含まない（captured-but-unconsumedのcard記載通り）。feedは機械可読で1695件、`dateReleased 2026-09-04`（W34 window後）、window内9件はCVE-2026-73570/72530/72529/64849/33824/59310/55040/65400＋CVE-2025-62593。消費済みはRay CVE-2025-62593（dateAdded 2026-08-17）のみで、VERIFIED exploitation/catalog deltaとして成立。残り8件はmatrixに個別DIDなし。
- 所見：shellの扱いは正確でnonblocker。残り8件のうちMLflow SSRF（CVE-2026-64849、2026-08-19、MLflow）はAI infraに近接し、P4 safetyの周辺候補としてSol判断が必要。VMware/SharePoint/macOS/IKE/Zimbra/TrueConfは生成AI thesisの周辺で、現thesisではHOLD相当だが、dossierに「feed内9件中1件消費・8件はmatrix外」の明示がない。
- 判定：**UNKNOWNとして残し、dossierに8件の存在と不採用理由の1行を追記する是正を要する（BLOCKINGはdossier追記で解消可、fetch不要）**。開示がnonblocker化するのではなく、Solがrisk-directedに「MLflowはP4 noteに値しない」旨を判断して記録すること。Humanに追加proofを求める構造にしない。

### 2.5 MSRC shell vs Varonis body（c055 CoSnitch CVE-2026-24301）

- 実読：MSRC 2717BはJS有効化文のみでCVE bytesなし。cardはMSRCをcaptured-but-unconsumed・vendor corroborationなしと正しく限定し、Varonis 265189Bのresearcher bodyでclaim-1〜3（one-click chain、Aug 18 patches、no exploitation、Personal vs M365 scope）をVERIFIED、全体PARTIALに留める。vendor severity/scopeはresearcher-attributedのまま。
- 判定：**nonblocker（bounded十分）**。shellを根拠に使わず、researcher/body消費とvendor未取得の区別ができている。追加fetch不要。

## 3. 初期評価の3点訂正（controlling）

1. SP thesis measured-effects過大表現の撤回：初期§2(6)/§3の「as-of一次資料で測定効果として確立」は撤回する。正しくは**editorial roleとしての配置**：D165はPR27742 existence（merged 65 commits/28 files、2026-08-27）のみでcorrectness/rebuildの証明ではない、D032はDSA debut・50%+値下げ・artifact identitiesのlaunch announcement narrow、他PRIMARYもsection/table/headline scope＋quarantine＋ablations outstanding、SUPPORTING 116はbackground/conditionsのみでequations/per-figure引用不可。測定数値はPR-reported/vendor-reported/section-scoped AUTHOR_CLAIMのまま。将来Draft boundary checkは現在loadbearingな不足（例：per-figure pins、AIPerf facts）を先送りしない。将来optional detail（visual QA、render頁、R4）は現Architecture判断の条件にしない。

2. Human pendingの誤BLOCKING化の撤回：`human_gates pending / provenance null`は**正しいreview前状態であり提示defectではない（nonblocker）**。初期§2(1)/§4-1の「Human pendingを提示BLOCKING」扱いは誤りとして訂正する。真の提示gapは別物：**canonical pushed/reachable reviewed snapshot・exact reviewed bytes・immutable snapshot・reachabilityの未成立**であり、durable exact-identity plan（Explore＋root §6.3-6.4）が別途要る。Human状態とdurable snapshot有無を混同しない。

3. PDFの位置づけ分離：頁未render（W34 15/16、SP 60/75）は**Architecture提示ではnonblocker（planとして十分）**、**Publication Preview提示でのみBLOCKING（想定通り）**。初期§2(8)の記載は後者を明示していたが、本補正で「現在loadbearing（package/order/boundaries/HOLD理由） vs 将来optional（render・visual QA・Draft引用check・R4）」を区別し、将来checkを現在の不足の言い訳にしない。

## 4. 修正後のcontrolling判定

- **W34実質：提示前dossier是正が要るため現状では条件付きBLOCKING**。欠陥は系統的捏造ではなく、3高score HOLDの選別理由が汎用テンプレで代替paperbox検討を欠く点にある。§2.1-2.3のいずれかでdossier追記（HOLD維持の具体差またはP1/P2/P4 note追加の選択）があればnonblockerに転じる。新規fetch・全corpus再読・HOLD→SELECTED自動昇格は要しない。
- **KEV：UNKNOWN残存＋dossier 1行追記で解消可（fetch不要）**。MSRC：nonblocker。
- **SP：thesis表現の訂正を条件に実質bounded維持（nonblocker）**。D142 UNKNOWN、vLLM pinned-09-20 NOT verified、AIPerf open、abstract over-citationはHOLD ceiling/Draft条件として維持。HOLD昇格には新規authorityが必要で現capturesでは不可。
- **旧`EDITORIAL_READY_FOR_NORMAL_STAGE`＋初期assessment単独ではHuman推奨に不十分**の点は維持し、本補正を付して初めて実質条件に近づく。machine PASS≠編集承認。`APPROVED/REQUEST_CHANGES`の事前要求・commit/push/Production/Draft/PDF/R4・新規generic review cycleなし。

## 5. 最小是正（fetch・再生成なし）

1. W34 dossierに3紙のP1/P2/P4対照表を追記：各紙の選定紙との具体差（19534 vs 21100 federated/test-time、21095 vs 16096/21100 RAG位置、18591 vs 15127/16096 cost/scope）とHOLD維持理由またはnote追加選択。汎用「no deployment/maker-reported」だけのHOLD文言を残さない。
2. KEV feed 9件の存在と8件matrix外の旨＋MLflow SSRFのSol判断1行をdossier negative-spaceに追記。
3. SP thesisのmeasured-effects文言を本書§3-1のeditorial-role文言に置換（初期文書は保存し本書が優先）。
4. Human pendingの扱いを本書§3-2に置換し、durable snapshot gapのみを提示gapとして残す。PDF未renderはPreview要件として分離記載。
5. 上記はdossier文書追記のみ。State/製品/Stage再実行・HOLD→SELECTED書換え・正準commit/pushの代行はしない。Root判断後のみ次へ進む。

## 必読リンク（初期文書は保存・本書優先）

- [本packet README](./README.md)、[Root working resolution FULL](./astra-working-resolution.md) §§1-2
- [初期assessment（保存・本書が優先）](./substantive-readiness-assessment.md)＋machine
- [Prior root closeout §6](../rephase-1-stage-validation-scaling-repair-20261123/astra-closeout-resolution.md)
- [R2 W34 substantive/dossier＋machines](../rephase-1-selection-architecture-resume-20261117/w34-substantive-review-r2.md)／[dossier](../rephase-1-selection-architecture-resume-20261117/w34-architecture-dossier-ja-r2.md)
- [旧readscope/pins](../rephase-1-selection-architecture-20261105/w34-read-scope-and-pins.json)／[26 body ledger](../rephase-1-selection-architecture-20261105/w34-r2-body-read-ledger.md)
- [保存body実体（deaa runtime）](/.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work/sources/2026-W34/execution/luna/w34-screening-evidence-after-sol-discovery-r2/evidence-bodies/arxiv/)（19534/21095/18591＋15127/16096/18389/21100）＋official shells
- [終端 CORRECTED v2](../rephase-1-stage-validation-scaling-repair-20261123/independent-terminal-stage-review.md)（権威はmechanical-generated-hashesのみ）

Whole NOT_READY／DM021+022 OPEN／audit未着手／quality-adoption-savings OPEN。通常Commit/PushはHuman所有。Human Commit Point — 停止。
