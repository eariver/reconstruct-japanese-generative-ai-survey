# SP Draft独立実質レビュー r1 — writer前、stage検証・Human承認ではない

対象: `sp-draft-input-proposal-r1.json`（48111B）/ readable r1（36701B、機械派生無改変）/ `sp-prose-source-coverage-r1.md` / `sp-authoring-read-scope-r1.json` / `sp-authoring-report-r1.md`
基盤: 承認コピー `004269fbf09510942c0c510ed467c3af1b6651d8`（parent reviewed `2454e54e`、source `deaa75b0`）、両State `ARCHITECTURE_ESTABLISHED` approved Preview pending/null `stage:drafting-synthesis`。ACTIVE typed PREARCH 4 refs（`2a528ed5` checkpoint + evidence `7f04e9ad` + views + ledger `5cf81f8f` + completeness `b4378609`）。writer未実行、live input配置なし。
方法: 最終全9pkg 61blocks（9H+52F）headline/deck/synthesis全文を130証拠cardのclaims/metrics/limitationsと機械対照。card bodyはactive PREARCH経由の新規DATA読み（下記実読範囲）。Git書込・project import・validator・writer・State・source・network・fetch・subagents・reconstruct Gitなし。stdlib読込のみ。`apply_patch`不可のため `write` 新規2件のみ、scratch `/tmp/opencode` のみ。

## 判定

**CHANGES_REQUIRED（scoped proposalのみ、最小prose-only修正後に再確認）**

deck過小绑定7件 + 訳語/単位のloadbearing誤り複数が残る。counts/包覆盖/狭役割/境界/HOLD扱いは概ね正しいが、命名事実の支持と読者日本語がwriter投入水準にない。通常stage/Quality/Human新規承認ではない。fake PASS行なし。author入力/canonical不改変。

## 実読範囲（新規 vs 再利用、hash数えを読書にしない）

- 新規body読: 提案JSON全文61blocks + readable全文 + coverage全文 + report全文 + working-resolution §§1–5全文 + 本レビュー用の130 card claims/limitations/metrics全文（active evidence-accepted `7f04e9ad` 配下 `results/task-*.json` 130件をstdlibで開き statement_id単位で読む、517569B相当の集計はauthor返却値の転記でなく今回のDATA走査で再確認）。core 22件（State/architecture/matrix/selection/summary/attention/profile/gates/record/evidence/views/ledger/completeness/prompts/schemas/scripts）は path/SHA/bytesの機械inventory + 必要部の本文読み（全文hash暗記はしない）。
- 再利用（本文再読なし、scopeのみ）: 旧75 pre-approval display、新11 approval display manifest、source776/delivery145、W34 45件、full 160のうち130外30件、Raw、inactive canonical `materiality-ledger-v2.json` / `profile-completeness-v2.json`、旧SP dossier類。30 HOLD / 5 EXCLUDED（内D158）は引用なしを確認のみで本文取得なし。
- 21/21 Draft slot ABSENTはread-scope記載と一致（本レビューはslot存在確認の再実行をしない、authorのDATA申告を前提にwriter可否のみ判断）。

## 件数（JSON実測、author返却値ではない）

- 全体61 = HEADING 9 NONE空 + factual 52（PARAGRAPH 34 + BULLET_LIST 5 + TABLE 9 + NOTE 9 LIMITATIONS）。内訳 p1 5（1H+4）、p2 7（1H+6）、p3 7（1H+6）、p4 9（1H+8）、p5 6（1H+5）、p6 7（1H+6）、p7 7（1H+6）、p8 6（1H+5）、p9 7（1H+6）。
- 130/130 DIDsがblocksに引用（missing 0 / extra 0 / HOLD 30混入0 / D158混入0 / D158はmatrix 160に不在でEXCLUDED扱い正しい）。重複込198（包内正当な繰返し、cross-package発明0、全deck DIDsは同包blocksの部分集合で包local正当）。
- PRIMARY 14は各PRIMARY役割に配置（p4×5、p5×5、p6×1、p7×1、p9×2）を確認。SUPPORTING 116は背景/条件のみで普遍証明にしない記述。

## deck支持（CLAIMS既定の確認 — 要修正）

全deckは `deck_ref_mode` 欠落→CLAIMS既定で限定断定なしは正しい。空解決DIDなし。しかし命名事実のカバーが7包で不足（W34 r1と同型）。「all130 cited」は「all covered」ではない。

- p2 deck 6DIDs `D005,D006,D007,D067,D101,D138` で「蒸留と低ランク適応、重複除去と混合比調整」と命名。低ランク適応はD068（LoRA freeze+低ランク行列、lim rank表未読）、混合比調整はD139（DoReMi 280M proxy 2.6x、lim DRO定式未読）で、deck集合に不在。本文 `p2-adapt` / `p2-optimizer-data` にはあるがdeck命名の支持にならない。fix: deckに `D068,D139` を追加（同包割当済み、claim支持あり）か、deck文を「蒸留と適応、素地の整え」に狭める。
- p3 deck 4DIDs `D010,D014,D064,D115` で「専門家並列」と命名。専門家並列はD011（expert parallelism sharding、lim未読）でdeck不在。fix: deckに `D011` 追加か「扉付きの起点」に狭める。
- p4 deck 5DIDs `D008,D020,D027,D123,D143` で「蒸留された効率化」と命名。5DIDsはいずれも蒸留機構でなく（D008 Qwen、D020 FA exact、D027 Kimi、D123 V4.1、D143 Engram）、蒸留効率化はD069（R1 RL+distill、lim管路未読）に対応。fix: 該当語を削るか `D069` をdeckに追加（同包割当、正当な繰返し）。
- p5 deck 4DIDs `D036,D148,D150,D039` で「切り詰めと振り返り」と命名。振り返り（overthinking山谷・早止め因果）はD151（peak-then-decline 32x cost、lim因果未読）でdeck不在。s1 D149もdeck不在だが「試行の配分」D148で代表可の余地あり、振り返りは不可。fix: deckに `D151` 追加（同包）か「切り詰め」に狭める。
- p6 deck 5DIDs `D041,D047,D048,D050,D165` で「微調整と枝刈り」と命名。微調整接点はD045（QLoRA）、枝刈り一発はD046（SparseGPT）でdeck不在。fix: deckに `D045,D046` 追加か「素朴な低ビットと型の定め」に狭める。
- p7 deck 4DIDs `D053,D056,D059,D154` で「接頭辞の再利用」と命名。接頭辞木・構造化手順の再利用はD054（Radix/prefix木、lim表設計未読）でdeck不在。fix: deckに `D054` 追加か該当語を削る。
- p9 deck 4DIDs `D030,D032,D093,D119` で「四つの旗艦」と命名。旗艦4は文脈上 V4.1/Qwen/Kimi/GLMだがdeckはD030（V4.1 card）+D032（V3.2-Exp launch）のみで、D008（Qwen Next Tab.11）、D027（Kimi Linear）、D128（GLM-5 DSA採用）を欠く。本文 `p9-capstones` / `p9-qwen-glm` にはあるがdeck命名の支持にならない。fix: deckに `D008,D027,D128` 等の同包旗艦DIDsを追加か「旗艦の配置と来歴」を「V4.1系の配置と来歴」に狭める。
- p1 deck 3DIDs `D001,D002,D003`（scale法則/Chinchilla配分/Orca前処理復号分離）は命名全カバーでPASS。「小さな工夫を全体の高速化と呼ばない」はeditorial解釈で限定断定なし、許容。
- p8 deck 3DIDs `D070,D071,D141`（stack/sampler・型付き決定・別名/上限）は命名全カバーでPASS。速度上限を処理能力実測にしない限定が本文と整合。

## body LIMITATIONS vs CLAIMS（概ねPASS、1件要修正）

- factualはCLAIMS_AND_LIMITATIONS、9 NOTESはLIMITATIONSで各limitあり、HEADING 9はNONE空。形式正当。
- 各blockは「本文まで追っていない/未読/未確定/報告条件つき/独立再現なし」を明示し、普遍証明・横断順位・単体費用速さ確定を避ける。O10/O13/O14/O15はLIMITATIONS NOTE + 本文限定で実質対応（auto SATでない）。
- 要修正1件: `p6-port`「65件の変更と28件の触れた資料」はclaim超過。D165 claim-1は「65 commits」のみで「28 files」はverification所見（65/65 commits + 144/144 comments等のchronology corroboration、staged authorityでない）。28件をPR報告事実として書かない。fix: 「65件の変更」に削る（+訳語修正と一体）。

## 狭役割（14 PRIMARY / 116 SUPPORTING、おおむねPASS）

- D165存在+PR報告数値のみで正しさ作り直しなし: `p6-port` / `p6-limits` が「独立した作り直しや測定は行っていない」「正しさの作り直しはしない」と限定、正しい（上記28件を除く）。
- D032 launchのみ: `p9-capstones` が「疎な注意の初出と価格切下げ、頒布物所在を示す告知の範囲」「式や同等性手順は別資料」と限定、正しい。
- Jev platform limits: `p8-alias` が「秒あたりの札数→要修正」「分あたり要求数上限」「頁の説明で処理能力実測でない」「利用上限として」と限定、vendor帰属（頒布側主張/頁説明）・履歴BOUND（9-21提供分、1.13確定済、1.14ずれ不投影）正しい。単位表記のみ要修正（下記）。
- D142 UNKNOWN: 不引用正しい。`p8-limits` + synthesisが「参照契約本体未取得で要旨範囲」「世界的な不存在証明にしない」「未公開引用作らない」とし、global NOTFOUND・数値calibrationの出版なし。正しい。
- D153/D163 current-only HOLD: 不引用正しい（selected 130に不在）。historical pin未検証を本文が「版や足場未確定」「同一性は事実にしない」で保持、正しい。
- D119 taxonomy docsのみ: `p9-metrics` / `p9-limits` が「後継は名指しに留め単独姿未確定」「AIPerf openをLIMITATION」で単独製品確立なし、正しい。
- unconsumed式/図/倍率/scale winなし: 本文は数値引用を避け（EAGLE 3x/2x、TTC 4x/14x、Frugal 50-98%、Pika倍率、Unsloth品質、GLM比率、Jev遅延価格等は条件つき言い回しに留め再現なし明示）、TABLEは方向対照で効能順位づけなし。正しい。
- D158 survey EXCLUDED: 不引用正しい。D158はmatrix不在でDROP扱い、本文・synthesisにsmuggleなし。
- s1/ThinkPrune/overthinkingはO14に分離（`p5-reasoning`）しO05に混ぜない。正しい。

## TABLE/list扱い（sourceのみ、runtimeなし — 1件要修正）

- `render_article_draft_tex.py` の `parse_bullets`（`- `行分割）/`parse_markdown_table`（`|` header + `---` + 列数一致→tabularx、非適合plain）をsource読のみで確認。code repairなし。
- 9 TABLEはheader + `---` + rowsで列数一致（p1 3×3/p2 3×4/p3 3×4/p4 3×4/p5 3×4/p6 3×4/p7 3×4/p8 3×3/p9 3×4）、BULLETは改行`- `（p2 8/p4 9+6）で形式適合。layout claimなしで正しい。
- 要修正: `p5-compare` header `|  lane |` は英語・先頭空白で他8表の日本語headerと不整合。fix: `| 方向 |` 等の日本語headerに置換（例: `| 方向 | 報告の要点 | 限定 |`）。renderer列数は不変。

## 要件・境界（実質対応、auto証明化なし — PASS）

- 15 obligationsは本文で実質対応（O01→p1、O02+O09→p2、O03→p3、O04+O13→p4、O05+O14→p5、O06+O07→p6、O08+O15→p7、O10→p8、O11+O12→p9）。`must_cover_coverage` auto割付・boundary auto `EXPLICITLY_STATED` を証明化せず、coverage mdの実質mapが正しい。
- 199 boundaries（5/23/20/37/16/25/23/15/35）は主要限定を本文明示＋残り自動block verbatim方針で、proseがkey limitsを実際に述べる。W34の97件数と混同なし。

## 自然日本語・単位・時間provenance（要修正複数）

引用は原文ママ（太字なし）。いずれも同包DIDsのclaim/lim範囲で直せるprose-only修正で、新規Raw不要。

1. [必須] `p2-optimizer-data`: 「Qwen系の来歴では3対1の混合方向の告知が dated な起点になり」 — 英語 `dated` 残存。D009 claim-2はdated ancestor statement。fix例: 「日付のある起点の告知になり」。
2. [必須] `p6-port`: 「65件の変更と28件の触れた資料、8月27日の併合」「困惑度のわずかな差や正答率の一致、行の一致、建築試験の通過」 — `触れた資料`不自然 + 28件claim超過（上記）+ `建築試験`はtest-llama-archs（126 archs green、D165 claim-2）の誤訳（建築物でなくアーキテクチャ）。fix例: 「65件の変更、8月27日の併合」「パープレキシティのわずかな差や正答率の一致、行の一致、アーキテクチャ試験の通過」。
3. [必須] `p4-engram`: 「試演や図の実装は頁の存在として押さえ」 — D144 claim-1はdemo/paper/figuresの公開。`試演`（上演リハーサル）は誤訳。fix: 「デモや図」。
4. [必須] `p8-alias` + `p8-concepts`/`p8-limits`: 「秒あたりの札数と分あたりの要求数の上限」 — D141 claim-2は250k tok/s + 1200 req/minのPLATFORM RATE LIMIT。`札数`（切符）はtoken誤訳で単位loadbearing。fix: 「秒あたりのトークン数」。`p8-limits`「速度や価格の言い回し」もトークン/要求数と対応させ維持。
5. [必須] `p4-cache-list`: 「重い打者と近傍を残す方式は」 — H2O heavy-hitter観察（D109 claim）の誤訳（野球の打者）。fix: 「ヘビーヒッター」。
6. [必須] `p2-parallel-list`: 「単一画像処理装置での中央処理装置への退避は」 — GPU→CPU退避（D104 claim、帯域意識の異種退避）の逐語訳で難読。fix例: 「GPUからCPUへの退避は」。
7. [必須] `p4-sparse-global`: 「発売頁は告知の範囲で」 — D031 launch pageは告知scope。`発売`（物品販売）は不自然。fix: 「公開ページは」。
8. [必須] `p4-cache-list`/`p4-kimi`/`p9-metrics`: 「貯蔵庫」「貯蔵」 — repo（D028/D050/D129等のrepo/not fetched）は標準「リポジトリ」。fix: リポジトリに置換（例: 「貯蔵庫や記録」→「リポジトリや記録」、「貯蔵の同一性」→「リポジトリ同一性（IndexPool未解決は事実にしない）」はD129 claim-2のno-fact扱いを維持）。
9. [必須] `p9-metrics`/`p9-limits`: 「評価の harness、」「harness の結びつけ」 — 英語残存。fix: 「ハーネス」。
10. [必須] `p6-local`/`p9-qwen-glm`等: 「host 側」「host 表」半角空白小文字の繰返し（D008/D030/D165等のhost-side PLE）。fix: 「ホスト側」「ホスト表」に機械置換（意味不変、6件程度）。

## 残nonblocker（writer前に直してもよいが必須としない）

- 「困惑度」→「パープレキシティ（困惑度）」の併記が親切だが現状許容（D165 claim-2 wikitext-2 ppl）。
- 「Qwen系3対1混合方向」→「Gated-DeltaNetと注意機構の3対1混合方向」と補うとD009 claim-1に近づくが現状で誤りでない。
- 「吸着」「漏斗」「頁本体」等は分野・文脈で通じるため現状許容。将来の用語統一は別unit。
- Page 60 target/75 maxは未render想定（14×~1pp +116×~0.3pp +overhead）でquota/page実証なしは正しい。圧縮/fillerの実害なし（thesisのco-design分岐 + 対照TABLEが説明的で、130抄録の羅列でない）。

## 次

- rootは本r1を受理せず、authorが上記必須のprose-only r2（版保存、DIDは同包割当済みの追加/狭めのみ、新規証拠・HOLD昇格・live配置なし）を作り、fresh独立者がdeck+訳語の特定missを再確認後に通常writer dispatchへ。本レビューは実行・承認・render品質ではない。入力/canonical不改変。

## 証跡・制限

- docs-only、機械対照、全文SHA手写しなし。新規source fetch禁止を遵守（omit則発動なし）。`apply_patch`不可のため `write` 新規2件のみ、scratch `/tmp/opencode` のみ。subagents・project import・validator・writer・State/source/Git書込・network・reconstruct Gitなし。
- 将来longform technical notesは不足accepted factsを自動充填しない。当面のloadbearing gap（deck支持・単位・訳語）は本Draftで塞ぐものとし、post-writer deferにしない。
