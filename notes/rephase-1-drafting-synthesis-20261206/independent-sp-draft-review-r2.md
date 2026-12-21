# SP Draft独立実質レビュー r2 — writer前、stage検証・Human承認ではない

対象: `sp-draft-input-proposal-r2.json`（48302B `e8808d32…`）/ readable r2（36848B `d2cb7e6d…`、機械派生無改変）/ `sp-prose-source-coverage-r2.md` / `sp-authoring-read-scope-r2.json` / `sp-change-notes-r2.md`
基盤: 承認コピー `004269fbf09510942c0c510ed467c3af1b6651d8`（parent reviewed `2454e54e`、source `deaa75b0`）、両State `ARCHITECTURE_ESTABLISHED` approved Preview pending/null `stage:drafting-synthesis`。ACTIVE typed PREARCH 4 refs（`2a528ed5` + evidence `7f04e9ad` + ledger `5cf81f8f` + completeness `b4378609`）。R1 5件 byte-exact保存、r2はNEW版packetのみ。writer未実行、SP live input配置なし。W34 writer並列実行中につき全 inventory/State hash再取得なし（SP packet + 承認copyのDATAのみ）。
方法: 最終全9pkg 61blocks（9H+52F内訳下記）headline/deck/synthesis全文を130証拠cardのclaims/metrics/limitationsと機械対照。card bodyはR1新規読みの再利用（scope明示、変更なし、新規fetchなし）。Git書込・project import・validator・writer・State・source・network・fetch・subagents・reconstruct Gitなし。stdlib読込のみ。`apply_patch`不可のため `write` 新規2件のみ、scratch `/tmp/opencode` のみ（実際はtemp書込なし）。

## 判定

**READY_FOR_NORMAL_WRITER（bounded proposalのみ）**

r1指摘7 deck + D165 28件 + JP/単位10群はすべてsource-groundedに是正。P4蒸留・P9四旗艦は他包D008/D027/D128借用でなく包内CLAIMS/狭めで解決。残りはtypo級nonblocker 3点のみでwriterを止めない。通常stage/Quality/Human新規承認ではない。fake PASS行なし。入力/canonical不改変。

## 実読範囲（新規 vs 再利用、hash数えを読書にしない）

- R2新規: 提案JSON全文61blocks + readable全文 + coverage-r2全文 + read-scope-r2 + change-notes-r2 + working-resolution §§7–8全文。R1→R2差分はdeck 7件・p6-port 28件・JP/単位群・header 1件のprose-only修正で、新規DID/HOLD/証拠なしを確認。
- R1再利用（本文再取得なし、scope明示）: 130 card claims/limitations/metrics全文（active PREARCH `2a528ed5` record 4 refs経由、517569B相当）。core 22件はmetadata exact再利用。旧75 display・新11 approval manifest・source776/delivery145・W34 45件・full 160のうち130外30件・Raw・inactive canonicalは本文再読なし。
- 21/21 Draft slot ABSENTはr2 read-scope申告と一致（並列W34 writerの新規Draft生成と混同せず、SP slotの有無判断に全 inventory/State再取得を使わない）。

## 件数（JSON実測、author返却値ではない）

- 全体61 = HEADING 9 NONE空 + factual 52（PARAGRAPH 31 + BULLET_LIST 3 + TABLE 9 + NOTE 9 LIMITATIONS）。包別 p1 5（1H+4）/ p2 7（1H+6）/ p3 7（1H+6）/ p4 9（1H+8）/ p5 6（1H+5）/ p6 7（1H+6）/ p7 7（1H+6）/ p8 6（1H+5）/ p9 7（1H+6）。
- 130/130 DIDsがblocksに引用（missing 0 / extra 0 / HOLD 30混入0 / D158混入0）。重複込の包内正当繰返し、cross-package発明0、全deck DIDsは同包blocksの部分集合で包local正当。PRIMARY 14は各PRIMARY役割に配置（p4×5/p5×5/p6×1/p7×1/p9×2）。
- ref_mode: 43x CLAIMS_AND_LIMITATIONS + 9x LIMITATIONS + 9x HEADING-NONE。factualがCLAIMSのみのblockなし。

## deck支持（7件すべて閉鎖、CLAIMS既定の確認）

- p2 deck 8DIDs `D005,D006,D007,D067,D068,D101,D138,D139`（R1 6 + `D068` LoRA freeze/low-rank lim rank未読 + `D139` DoReMi 280M proxy 2.6x lim DRO未読、同包CLAIMS支持）。deck文「蒸留と低ランク適応、重複除去と混合比調整」全命名をdeck refsで支持。body refs借用でない。PASS。
- p3 deck 5DIDs `D010,D011,D014,D064,D115`（R1 4 + `D011` expert parallelism sharding、同包）。「専門家並列」支持。PASS。
- p4 deck文狭め「新型の注意と疎な注意、層をまたぐ共有、条件付き記憶の試みが中心。」（「蒸留された効率化」削除、D069はp2でcross-package借用禁止の遵守）。DIDs不変5 `D008,D020,D027,D123,D143` で全命名支持（新型D008 Qwen Next Tab.11 / 疎D020 FA exact+D027 Kimi+D123 V4.1 sparse / 共有D123 SWA bounded replay+global KV / 記憶D143 Engram）。PASS。
- p5 deck 5DIDs `D036,D148,D150,D151,D039`（R1 4 + `D151` overthinking peak-then-decline 32x cost early stopping、同包）。「切り詰めと振り返り」支持（切詰D150 ThinkPrune 4k→3k / 振返D151）。s1 D149はbody-onlyだが「試行配分」はD148 compute-optimal 4x+で代表、許容。PASS。
- p6 deck 7DIDs `D041,D045,D046,D047,D048,D050,D165`（R1 5 + `D045` QLoRA + `D046` SparseGPT one-shot、同包）。「微調整と枝刈り」支持。PASS。
- p7 deck 5DIDs `D053,D054,D056,D059,D154`（R1 4 + `D054` SGLang Radix prefix tree、同包）。「接頭辞の再利用」支持。PASS。
- p9 deck文狭め「V4.1系の配置と来歴、種目別の指標と妥当性、計測の道具の使い分けが中心。」（「四つの旗艦」削除、Qwen/Kimi/GLMのD008/D027/D128はp4で借用禁止の遵守）。DIDs不変4 `D030,D032,D093,D119` で全支持（V4.1系D030 card +D032 V3.2-Exp DSA debut lineage / 指標妥当D093 SWE-Pro validity / 計測D119 GenAI-Perf docs）。PASS。
- p1 deck 3DIDs `D001,D002,D003`、p8 deck 3DIDs `D070,D071,D141`はR1 PASS維持（p8は速度上限を利用上限として実測化しない限定と整合）。
- 全deckは `deck_ref_mode` 欠落→CLAIMS既定で限定断定なし、空解決DIDなし。

## D165 28件の除去（source条件、訳語でない — PASS）

- `p6-port`: 「65件の変更と28件の触れた資料」→「65件の変更」に是正。D165 claim-1は「65 commits」のみで「28 files」はverification chronology（65/65 commits + 144/144 commentsのreview context、staged authorityでない）でPR報告事実に書けない。r2 coverageが決定保存。正しさ作り直しなし・測定なしの限定維持で、PR存在+報告数値のみのnarrow role正しい。

## 自然日本語・単位（10群すべて是正、残りnonblocker — PASS）

- `p2-optimizer-data`: `dated` 残存なし。「の記録がある起点の告知になり」（D009 claim-2 dated ancestor）。PASS（重複「告知」表現は下記nonblocker）。
- `p6-port`: 「触れた資料」除去（28件と一体）、「困惑度」→「パープレキシティ」（D165 claim-2 wikitext-2 ppl）、「建築試験」→「アーキテクチャ試験」（test-llama-archs 126 green）。PASS。
- `p4-engram`: 「試演」→「デモや図の公開」（D144 demo/paper/figures）。PASS。
- `p8-alias`: 「札数」→「トークン数」（D141 claim-2 250k tok/s + 1200 req/min PLATFORM RATE LIMITS、処理能力実測でない限定維持）。PASS。
- `p4-cache-list`: 「重い打者」→「ヘビーヒッター」（D109 H2O）、「ごく一部の札」→「ごく一部のトークン」。PASS。
- `p2-parallel-list`: 「単一画像処理装置での中央処理装置への退避」→「GPUからCPUへの退避」（D104 heterogeneous offload）。PASS。
- `p4-sparse-global`: 「発売頁」→「公開ページ」（D031 launch announcement scope）。PASS。
- repo群: 「貯蔵庫/貯蔵」→「リポジトリ/実装の詳細」（D028/D129/D051/D083等のrepo/not fetched、IndexPool no-fact維持）。5 places PASS。
- harness群: 「harness」→「ハーネス」（p9-metrics/limits）。PASS。
- host群: 「host 側/表」→「ホスト側/表」8 places（D008/D030/D165等のhost-side PLE、意味不変）。PASS。
- `p5-compare` header: `|  lane |` → `| 方向 |`（列数不変、他8表と一致）。PASS。

## body LIMITATIONS/狭役割/境界（実質対応、auto証明化なし — PASS）

- factualはCLAIMS_AND_LIMITATIONS、9 NOTESはLIMITATIONSで各limitあり。O10/O13/O14/O15はNOTE + 本文限定で実質対応（auto SATでない）。15 obligations→blocks実質mapはr1維持でr2 deck支持が追加固定。
- 14 PRIMARYは節範囲・vendor/author quarantined・表分解/再現なし明示で普遍証明にしない。116 SUPPORTINGは背景/条件のみでunconsumed式/図/数値を引用せず、TABLEは方向対照で効能順位づけなし。D032 launch告知範囲、Jev vendor帰属+9-21 BOUND+1.13確定1.14不投影、D142不引用UNKNOWN要旨+global NOTFOUNDなし+未公開引用なし、D153/D163 HOLD不引用、D119 docs-only AIPerf open、D158 EXCLUDED不引用、価格古さ/locator Sol委譲/版足場未確定を維持。
- 199 boundaries（5/23/20/37/16/25/23/15/35）は主要限定を本文明示＋残り自動block verbatim方針で、proseがkey limitsを実際に述べる。auto `must_cover`/`EXPLICITLY_STATED` を証明化しない。Page 60/75は未render想定でquota/page実証なしは正しい（圧縮/fillerの実害なし、co-design分岐+対照TABLEが説明的）。

## TABLE/list扱い（sourceのみ、runtimeなし — PASS）

- `render_article_draft_tex.py` の `parse_bullets`（`- `行分割）/`parse_markdown_table`（header + `---` + 列数一致→tabularx）をsource読のみで確認、code repairなし。
- 9 TABLEはheader + `---` + rowsで列数一致（p1 3×3/p2 3×4/p3 3×4/p4 3×4/p5 3×4/p6 3×4/p7 3×4/p8 3×3/p9 3×4）、BULLETは改行`- `（p2 8/p4 9+6）で形式適合。layout claimなしで正しい。

## 内部meta/W34教訓のdata filter（PASS）

- 読者proseに `VERIFIED/PARTIAL/HOLD/EFF-D/DID/hash/matrix/MLflow/364 HOLD/AGENT_PASS/status:PASS/O01…/004269/2454/deaa/2a528ed` 等のbookkeepingなし（coverage/read-scopeのみ）。
- HOLD主張・negative entity leakなし（D142/D153/D163/D004等はHOLD ceiling維持、IndexPoolはno-fact扱い、世界不存在の断定なし、未公開引用なし）。

## 残nonblocker（writer前に直してもよいが必須としない）

- `p3-systems`「専門家が札を選ぶ方式は」1 placeの `札`（token-choice/expert-choiceの札=トークン、D133/D134機構支持はある）。r2の `札数`→`トークン数` と同類だが数値/帰属に影響なく、単語一致性のみ。例: 「専門家がトークンを選ぶ方式は」。
- `p4-qwen`「や ホスト側」/`p9-capstones`「と ホスト側」/`p6-port`「。 ホスト側」の半角空白残り（host→ホスト置換の継承）。意味不変。例: 空白削除。
- `p2-optimizer-data`「告知の記録がある起点の告知になり」の「告知」重複（D009 dated ancestorの意味は正しい）。例: 「告知の記録がある起点になり」。
- いずれも同包claim/lim範囲のprose-only polishで、新規証拠・HOLD昇格・live配置を要しない。

## 次

- rootは本r2受理後に通常 `run_drafting_synthesis_v2_agent.py` dispatch・report/advanceへ。本レビューは実行・承認・render品質ではない。入力/canonical不改変。

## 証跡・制限

- docs-only、機械対照、全文SHA手写しなし。新規source fetch禁止を遵守。`apply_patch`不可のため `write` 新規2件のみ、scratch `/tmp/opencode` のみ（temp書込なし）。subagents・project import・validator・writer・State/source/Git書込・network・reconstruct Gitなし。W34並列writerと共有ファイルなし、SP source/evidenceのみ読み。
- 将来longform technical notesは不足accepted factsを自動充填しない。当面のloadbearing gap（deck・28件・単位・訳語）は本Draftで塞いだものとし、post-writer deferにしない。
