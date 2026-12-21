# SP-efficient-llm-2026 内部Draft表示（SP R3生成結果・無編集）

[README.md](README.md) — 表示専用・内部Draftの生成結果。編集・承認・出版・読者/品質評価・TeX/PDF生成の主張ではない。

- 元ワークスペース: `.rephase-1-editorial-runtime/draft-basis-scaling-real-20261213T172251Z/candidate-work`
- 実行入力（SP R3）: [sp-draft-input-r3.json](snapshot/sources/SP-efficient-llm-2026/execution/drafting-synthesis-sp-r3-20261206/sp-draft-input-r3.json)
- Draft統合入力: [interactive-drafting-synthesis-input.json](snapshot/sources/SP-efficient-llm-2026/draft/v2/interactive-drafting-synthesis-input.json)
- Synthesis結果: [profile-synthesis-result.json](snapshot/sources/SP-efficient-llm-2026/draft/v2/profile-synthesis-result.json)
- パッケージは drafting order（入力 packages 順）。見出し・デッキ・本文ブロックは各 `draft-result.json` の文字列をそのまま表示する。
- 自動 `CLAIM_BOUNDARY` は本文から分離し、折りたたみ `<details>` 内に原文のまま表示する。表・箇条書きは元テキストの Markdown をそのまま表示する。

## パッケージ一覧

1. p1-bottleneck
2. p2-scaling-adaptation
3. p3-moe
4. p4-attention-engram
5. p5-decoding-testtime
6. p6-precision-local
7. p7-serving-routing
8. p8-specialization-jev
9. p9-capstones-measurement

## 1. p1-bottleneck

- 元JSON: [draft-result.json](snapshot/sources/SP-efficient-llm-2026/draft/v2/packages/p1-bottleneck/draft-result.json)

### 見出し

<!-- parity-begin package:p1-bottleneck:headline 42 6f552d61ed39a50b549abc72cd01c29d79f6eb8e0fe7ef8c2a113507921d785d -->
詰まりの場所を見分ける物差し
<!-- parity-end package:p1-bottleneck:headline -->

### デッキ

<!-- parity-begin package:p1-bottleneck:deck 180 a8ea9d47336e2aa66a9d5732adb404a2a0a104507a31e38a932594be0f0a7fac -->
学習の規模法則と計算資源の配分、生成時の前処理と復号の分離が中心。小さな工夫を全体の高速化と呼ばないための分け方を示す。
<!-- parity-end package:p1-bottleneck:deck -->

### 本文

#### 本文ブロック 1（見出し）

<!-- parity-begin package:p1-bottleneck:block:0:HEADING 24 89929b01de0a12383a644239f7f667668a7568c90068b56896dec2fb826ef01f -->
詰まりの見取り図
<!-- parity-end package:p1-bottleneck:block:0:HEADING -->

#### 本文ブロック 2（段落）

<!-- parity-begin package:p1-bottleneck:block:1:PARAGRAPH 546 96965d2b691c5fec362dd2c63fb1fd45a55ceebc5e0534041e5194551cc8d061 -->
高密度モデルを大きくするほど損失が下がる関係は、規模拡大の出発点として置く。後のChinchillaの見直しは、同じ計算量でもモデルと学習トークンの配分をほぼ均等に寄せる方が効率がよいと提案し、およそ20トークン毎パラメータという目安を示した。いずれも要旨段階の整理で、係数の細部や等計算量曲線の全体は読み込んでいない。ここでは量を増やす話と、どこに割くかの話を分けるために引く。
<!-- parity-end package:p1-bottleneck:block:1:PARAGRAPH -->

#### 本文ブロック 3（段落）

<!-- parity-begin package:p1-bottleneck:block:2:PARAGRAPH 476 2d13ce9267268ff453118b4e27a0df54f4336f83c82c8d8dedb5cbc71aa6c1e4 -->
生成の実行では、まとめて処理する方式から、要求ごとに細かく差し替える反復的な順序づけへの転換が要点になる。前処理と復号を分けて扱い、復号待ちの隙間を埋める考え方は、後の連続的なまとめ処理やPaged管理、前方共有の設計へつながる。仕組みの全体や速度の数値は一次情報の本文までは追っておらず、数値的な高速化としては引用しない。
<!-- parity-end package:p1-bottleneck:block:2:PARAGRAPH -->

#### 本文ブロック 4（表）

<!-- parity-begin package:p1-bottleneck:block:3:TABLE 494 9a99fe3b04ddcbbe0e0acf8d033bbb83046deb26f04fd8fc02e3b0fe6c78c40d -->
| 観点 | 内容 | 残る限定 |
| --- | --- | --- |
| 規模の法則 | 損失のべき乗則を出発点に、配分の見直しへ | 係数表や実験条件は未読、要旨の形のみ |
| 資源配分 | モデルとトークンの均等な伸ばし、約20トークンの目安 | 等計算量曲線の全体は未読、普遍の定数にしない |
| 実行順序 | 反復的な順序づけ、前処理と復号の分離 | 手順の細部や速度数値は未読、数値引用なし |
<!-- parity-end package:p1-bottleneck:block:3:TABLE -->

#### 本文ブロック 5（注記）

<!-- parity-begin package:p1-bottleneck:block:4:NOTE 264 4c3d3ccf712f59ea2231af307da3a39589ed8884e61add4ec6e3293e5a6f980c -->
読みの境界として、係数表や等計算量曲線、順序づけの詳細や速度表は本文まで読み込んでいない。比率や目安は報告の見出しとしての扱いに留め、普遍の定数や実測の高速化としては扱わない。
<!-- parity-end package:p1-bottleneck:block:4:NOTE -->

<details>
<summary>自動 CLAIM_BOUNDARY（折りたたみ・原文のまま）</summary>

<!-- parity-begin package:p1-bottleneck:block:5:CLAIM_BOUNDARY 516 7474cd94c74ba80a12cc1ef2510c4dcc7bae35706ce94be34c96729c2b821be1 -->
この節の読解上の境界: 係数表・isoFLOP曲線・スケジューリング詳細は扱わない / ベンダー横断ランキングを暗示しない / Full-body coefficient tables and experimental setup not consumed; claims scoped to abstract-level scaling form. / Full-body isoFLOP curves and ablation tables not consumed; ratio quoted as the paper's headline prescription, not a universal constant. / Full-body scheduling algorithm details and throughput numbers not consumed; no numeric speedup quoted.
<!-- parity-end package:p1-bottleneck:block:5:CLAIM_BOUNDARY -->

</details>

## 2. p2-scaling-adaptation

- 元JSON: [draft-result.json](snapshot/sources/SP-efficient-llm-2026/draft/v2/packages/p2-scaling-adaptation/draft-result.json)

### 見出し

<!-- parity-begin package:p2-scaling-adaptation:headline 39 c74dd1b7fba251bb1530f50d4ab99c9755199af76dad98a7503878742d8d89e9 -->
学びを安くし適応を軽くする
<!-- parity-end package:p2-scaling-adaptation:headline -->

### デッキ

<!-- parity-begin package:p2-scaling-adaptation:deck 228 a5683fe49dc47b63167702f6b270fe924e8704f0118c7740db652c3f5eb3dbb4 -->
低精度の型と大規模な混合精度学習、直交化による更新、蒸留と低ランク適応、分散の並列化、重複除去と混合比調整が中心。量を増やさずに学びを整える方向を示す。
<!-- parity-end package:p2-scaling-adaptation:deck -->

### 本文

#### 本文ブロック 1（見出し）

<!-- parity-begin package:p2-scaling-adaptation:block:0:HEADING 24 ce3a7e9cc559a4ef62db64513d5ca4a3c552076ba15d0ecba874f6eb48fd63f4 -->
規模と学習と適応
<!-- parity-end package:p2-scaling-adaptation:block:0:HEADING -->

#### 本文ブロック 2（段落）

<!-- parity-begin package:p2-scaling-adaptation:block:1:PARAGRAPH 511 23bbe0b364089d5da8e2f898d658ece51ba46d56c1f3693eaa2beb65b461f10d -->
8ビット浮動小数の型の定めは、後の大規模な混合精度学習の前提になる。DeepSeekのV3は671B級の混合専門家モデルを8ビット混合精度で学び、複数トークン予測を学習目的に入れた。細粒度の行列積や専門家並列の通信が支えるが、カーネルの数値解析や学習基盤の表全体は追っていない。複数トークン予測は後の推測的復号の再利用にもつながるが、表の数値としては引用しない。
<!-- parity-end package:p2-scaling-adaptation:block:1:PARAGRAPH -->

#### 本文ブロック 3（段落）

<!-- parity-begin package:p2-scaling-adaptation:block:2:PARAGRAPH 612 5779073f123846012c9610abddd95d5261e712f55430d631498f75261d6af30a -->
更新の直交化は、報告の段階では学習の安定や高い学習率を許す工夫として受け止める。実装の記録や実験記録までは確かめておらず、安定化の議論として扱わない。Qwen系の来歴では3対1の混合方向の告知の記録がある起点になり、後の世代へつながる。学習素地の側では、繰り返し文の除去が記憶の排出を減らし、混合比の調整が代理モデルでの領域重みづけで学習を速める。いずれも要旨と構造の範囲で、道具の細部や重み表の全体は追っていない。
<!-- parity-end package:p2-scaling-adaptation:block:2:PARAGRAPH -->

#### 本文ブロック 4（段落）

<!-- parity-begin package:p2-scaling-adaptation:block:3:PARAGRAPH 498 2a9470ca28db6b1605ce1b6523f901a20e22aa22ac71fad4513b75375c163daa -->
知識の蒸留は柔らかい教師信号で容量と品質の折り合いをつける出発点で、低ランク適応は重みを凍らせて小さな行列だけ学ぶことで微調整の記憶と保存を大きく減らす。推論の蒸留では大規模な強化学習で推論の型を育て、小さなモデルへ写す流れが現在の使い方の軸になる。温度実験や順位走査、学習管路の評価表の全体は追っておらず、仕組みの由来として置く。
<!-- parity-end package:p2-scaling-adaptation:block:3:PARAGRAPH -->

#### 本文ブロック 5（箇条書き）

<!-- parity-begin package:p2-scaling-adaptation:block:4:BULLET_LIST 1375 cfa8d84e9a3083e1888f33a37411dd02fd807e76bf653771af3d8919c7ac8beb -->
- テンソル並列は層内を分けて通信を抑え、大きなモデルを載せる方向で、計算量自体を減らす話ではない。通信設計の全体は追っていない。
- 管路並列は層を分けて微小な単位で流し、泡と記憶の折り合いが後の日程の起点になる。分割手順の全体は追っていない。
- ZeROは最適化状態や勾配、パラメータの重なりをほどいて装置数で学べる大きさを伸ばす。通信量の解析全体は追っていない。
- GPUからCPUへの退避は、帯域を意識した異種退避の考え方で、後のホスト側退避の理解につながる。日程設計の全体は追っていない。
- 活性の検査点化は記憶と計算の交換を明示する方向で、純粋な節約に読み替えない。図解析の全体は追っていない。
- 完全分散データ並列はZeRO系の細断を現在の処理系に載せた流れで、共同設計の細部は追っていない。
- 系列方向の分散は列の長さで分けて装置間で頭部を交換し、極端に長い系列の学習を届かせる。通信効率の解析全体は追っていない。
- 環状注意は区画ごとに注意と順伝播を環状に回し、通信と重ねて学べる文脈を装置数倍に伸ばす。重なり解析の全体は追っていない。
<!-- parity-end package:p2-scaling-adaptation:block:4:BULLET_LIST -->

#### 本文ブロック 6（表）

<!-- parity-begin package:p2-scaling-adaptation:block:5:TABLE 500 7b36050ff07929d37863c50510a86b56ff8ef88b8f79c6dcbf9b72282a3f1205 -->
| 方向 | すること | しないこと |
| --- | --- | --- |
| 低精度と学習 | 型の定めと大規模混合精度、予測の再利用 | 本文の表や数値は引用せず、条件のみ |
| 更新と素地 | 直交化の報告、重複除去と混合比 | 実装記録や道具細部は未確認 |
| 適応 | 蒸留と低ランク、推論の写し | 温度や順位の表全体は未読 |
| 並列 | 載せるための分け方、記憶との交換 | 通信や配置の全体は未読 |
<!-- parity-end package:p2-scaling-adaptation:block:5:TABLE -->

#### 本文ブロック 7（注記）

<!-- parity-begin package:p2-scaling-adaptation:block:6:NOTE 312 a0f4e8f838430ce8efa4a3b4e6e29c6995786aae06f045de13c5819ed0ef3cd8 -->
読みの境界として、低精度の細則や学習基盤の表、最適化の実装記録、蒸留や適応の表、並列の通信や配置、重複除去道具や混合の定式の全体は追っていない。価格の古さや定式の細部は未確定として残し、実測の証明にはしない。
<!-- parity-end package:p2-scaling-adaptation:block:6:NOTE -->

<details>
<summary>自動 CLAIM_BOUNDARY（折りたたみ・原文のまま）</summary>

<!-- parity-begin package:p2-scaling-adaptation:block:7:CLAIM_BOUNDARY 1508 92db9cead2269273c24c8c50e9f773767e762d9ca82525da44460ee162f29545 -->
この節の読解上の境界: prices stale、formulation詳細はoutstanding明記 / D159-161 EXCLUDEは扱わない / Full paper body (scaling laws for FP8, per-tensor scaling recipes) outstanding; format details at established level. / Canonical Discovery locator amendment deferred to Sol; supplement is the citing authority. / Full 2412.19437 body (training infra, evaluation tables) not consumed; no benchmark numbers quoted. / Repository code and experiment logs not audited; optimizer mathematics stated from community-established descriptions. / Announcement page body not fetched; claims scoped to Discovery summary with D008 corroboration. / Multi-epoch/scale ablations and appendix derivations at structural scope. / Kernel code and numerics analysis not consumed. / Full-body temperature experiments not consumed. / Full-body rank-sweep tables not consumed. / Full-body RL pipeline and distillation evaluation tables not consumed. / Full-body communication-op design not consumed. / Full-body partitioning algorithm not consumed. / Full-body communication-volume analysis not consumed. / Full-body scheduling design not consumed. / Full-body graph-analysis algorithm not consumed. / Full-body co-design details not consumed. / Full-body communication-efficiency analysis not consumed. / Full-body overlap analysis not consumed. / Full-body dedup-tooling analysis not consumed. / Full paper body (DRO formulation, domain-weight tables) outstanding. / Canonical locator amendment deferred to Sol.
<!-- parity-end package:p2-scaling-adaptation:block:7:CLAIM_BOUNDARY -->

</details>

## 3. p3-moe

- 元JSON: [draft-result.json](snapshot/sources/SP-efficient-llm-2026/draft/v2/packages/p3-moe/draft-result.json)

### 見出し

<!-- parity-begin package:p3-moe:headline 33 801aa592f6803ccf601ae760df9ac3906a8182062140a20d4473ff6eda03f5b8 -->
必要な部分だけ計算する
<!-- parity-end package:p3-moe:headline -->

### デッキ

<!-- parity-begin package:p3-moe:deck 216 bcc1f4443c1b3b4aefd9f9f3a5fb49993877e2d427cd3015ab6ebcc81beaced9 -->
まばらな扉付きの仕組みの出発点から、専門家並列と細粒度の共有専門家、通信の支え、深さ方向の条件づけまで。全体を動かさずに要所を動かす考えを示す。
<!-- parity-end package:p3-moe:deck -->

### 本文

#### 本文ブロック 1（見出し）

<!-- parity-begin package:p3-moe:block:0:HEADING 18 7e404ab541231063e17d895ea2521417d875c8af64d66eb559d72ac507a7e926 -->
条件付き計算
<!-- parity-end package:p3-moe:block:0:HEADING -->

#### 本文ブロック 2（段落）

<!-- parity-begin package:p3-moe:block:1:PARAGRAPH 360 39ba0bf266bf649919bf3132526df5bb77757a22d71addd1c0586f0bfc7b9768 -->
まばらな扉付きの出発点は、上位の専門家だけを選んで負荷を均す仕組みで、後の大規模な専門家並列の考えにつながる。細分化された送りや容量の係数は、通信と計算の折り合いとして読む。拡張曲線や多言語の表の全体は追っておらず、見出しの整理として置く。
<!-- parity-end package:p3-moe:block:1:PARAGRAPH -->

#### 本文ブロック 3（段落）

<!-- parity-begin package:p3-moe:block:2:PARAGRAPH 454 d744c1289f1eb47c9e38eb3b8f7d615344d08a4ab3db2dab6bdeecff45173454 -->
開放された重みの転換点や細粒度と共有専門家を持つ構成、潜在注意との結合、報告書の幅は、系譜の連続として押さえる。V4系の点検記録は精度の低い専門家や混合精度の記述を含むが、配置の頁本体までは読み込んでおらず、版や許諾の文字列は確定させない。V4構成の節ごとの定式や評価表も要旨の範囲に留め、数値は引用しない。
<!-- parity-end package:p3-moe:block:2:PARAGRAPH -->

#### 本文ブロック 4（段落）

<!-- parity-begin package:p3-moe:block:3:PARAGRAPH 366 1e30c0bc858c101a4e2070dbf172eef8b10d00f5206b32028c953610e257261a -->
異種配置での実行や高効率の送受信、疎行列としての定式、専門家の選択方式は、計算と通信の両輪として読む。専門家がトークンを選ぶ方式は、扉付きの三つ目の整理になる。リポジトリの実装や通信量、核設計の速度表の全体は追っておらず、仕組みの説明に留める。
<!-- parity-end package:p3-moe:block:3:PARAGRAPH -->

#### 本文ブロック 5（段落）

<!-- parity-begin package:p3-moe:block:4:PARAGRAPH 311 f348874ba4b17e61c8ad16ed89c5acff37741e2f4fccf5e2f1b732201bc3acbf -->
層ごとの参加上限や層脱落と早期終了による自己推測は、深さ方向の条件づけとして、専門家選択とは別の軸になる。容量配分や脱落日程の全体は追っておらず、構造の範囲で置く。V4構成の節の定式も同様に要旨の範囲に留める。
<!-- parity-end package:p3-moe:block:4:PARAGRAPH -->

#### 本文ブロック 6（表）

<!-- parity-begin package:p3-moe:block:5:TABLE 392 25f22db82d195e1e0fc67dc33400c256c85dcb9e885fe04c8dff5c4a76d9ef76 -->
| 仕組み | 要点 | 限定 |
| --- | --- | --- |
| 扉付きの起点 | 上位選択と負荷均し | 曲線や表全体は未読 |
| 細粒度と共有 | 装置で抑える送り、結合の分岐点 | 定式や表全体は未読 |
| 通信と計算 | 送受信と疎行列核 | 実装や数値は未読 |
| 深さの条件 | 参加上限と自己推測 | 配分や日程全体は未読 |
<!-- parity-end package:p3-moe:block:5:TABLE -->

#### 本文ブロック 7（注記）

<!-- parity-begin package:p3-moe:block:6:NOTE 252 eb7c565ea7dcf6ae2db306f1edd2fc976e363374449c721087a65841712e26e6 -->
読みの境界として、扉ごとの微小な評価や粒度走査、潜在の定式や評価表、精度や版の結びつけ、通信核や速度表の全体は追っていない。監視対象の扱いや版の特定は未確定として残す。
<!-- parity-end package:p3-moe:block:6:NOTE -->

<details>
<summary>自動 CLAIM_BOUNDARY（折りたたみ・原文のまま）</summary>

<!-- parity-begin package:p3-moe:block:7:CLAIM_BOUNDARY 1434 9a11990e72faa2fc6b46d0fc2ab1bbcda2b9d8302884120cf0f9d022b369a1c6 -->
この節の読解上の境界: per-expert micro-benchmarksは扱わない / MiniMax/gpt-ossはwatchとして言及のみ / Full-body gating equations and LSTM experimental tables not consumed; mechanism stated at survey level. / Full-body sharding annotations and translation-benchmark tables not consumed. / Full-body scaling curves and multilingual tables not consumed. / Full-body routing analyses and benchmark tables not consumed; active-param figure stated at established level. / Full-body ablation tables (expert granularity sweeps) not consumed. / Full-body MLA formulation and benchmark tables not consumed. / Full-body family benchmark tables not consumed; no per-model numbers quoted. / Card page body not fetched; figures corroborated only via the V4 report abstract. / license/precision variant binding: Per-mirror license/precision strings not pinned; retained as limitation, not cited. / Repository not fetched; mechanism details at description level. / version/content binding at Evidence: No version pin extracted. / Library code and benchmark numbers not consumed. / version binding at Evidence: No version pin extracted. / Full-body capacity/allocation analysis not consumed. / Full-body dropout-schedule and speedup tables not consumed. / Per-section formulations and evaluation tables outstanding. / Full-body pretraining-speedup analysis not consumed. / Full-body kernel design and speedup tables not consumed.
<!-- parity-end package:p3-moe:block:7:CLAIM_BOUNDARY -->

</details>

## 4. p4-attention-engram

- 元JSON: [draft-result.json](snapshot/sources/SP-efficient-llm-2026/draft/v2/packages/p4-attention-engram/draft-result.json)

### 見出し

<!-- parity-begin package:p4-attention-engram:headline 30 5834a55c61c310bb1ee8b39005b8c5f8a08d2b7c771ce0cfe569ab3a41cd4609 -->
注意と記憶を分け持つ
<!-- parity-end package:p4-attention-engram:headline -->

### デッキ

<!-- parity-begin package:p4-attention-engram:deck 177 f968e504e09e073f673fc89e656c2615ea614f723c02e6f1c3dd16ca8d6e0f92 -->
新型の注意と疎な注意、層をまたぐ共有、条件付き記憶の試みが中心。正確さを保つ計算と、置き場所を変える工夫を分けて読む。
<!-- parity-end package:p4-attention-engram:deck -->

### 本文

#### 本文ブロック 1（見出し）

<!-- parity-begin package:p4-attention-engram:block:0:HEADING 15 db981e570286c145ad3d6f25c599ba072a7c5d3156895c6d0755b0da27f5613d -->
注意と記憶
<!-- parity-end package:p4-attention-engram:block:0:HEADING -->

#### 本文ブロック 2（段落）

<!-- parity-begin package:p4-attention-engram:block:1:PARAGRAPH 476 c03df192a22c4611bac5e35d72b543c9181b77737807dba71346ccebb4e55c5a -->
Qwen系の新型は、3層の回帰側と1層の注意側の混合やホスト側の n 品目表、単一の複数トークン予測層を含む構成で、14の指標で先行する世代を上回ると報告される。損失と正答率がずれる振る舞いや三軸での評価の考えも示される。いずれも提供側や著者側の報告で、表ごとの分解や独立した再現はなく、比率は頒布側の比較条件つきとして受け止める。
<!-- parity-end package:p4-attention-engram:block:1:PARAGRAPH -->

#### 本文ブロック 3（段落）

<!-- parity-begin package:p4-attention-engram:block:2:PARAGRAPH 441 e5c9dbf793c5910560162585d2087276e6bf5af494925f961df74277aaeb3e87 -->
Kimi系の線形注意は、細かな扉づけを延ばした仕組みと区画ごとの手順、3対1の交互配置で全体の流れを保つ。完全な注意に対する勝ちや記憶の削減、復号の倍率は節の範囲の報告で、課題ごとの表や独立した再現は残る。リポジトリや記録、実行環境の対応は配置の事実として押さえ、核の数値や振る舞いの評価は引用しない。
<!-- parity-end package:p4-attention-engram:block:2:PARAGRAPH -->

#### 本文ブロック 4（段落）

<!-- parity-begin package:p4-attention-engram:block:3:PARAGRAPH 544 723a4e6f12e7378411934b23f3fc08bdb5cbb8a932b6354251ae93d4bfa28447 -->
V4.1系の疎な注意は、圧縮と索引と共有を組み合わせ、層をまたぐ再利用や有界の再生で鍵と値の置き場所を抑える。深い推論の索引や温め手順、学習基盤や素地作りの節は構造の範囲で、図ごとの数値や足場の細部は引用しない。GLM系での採用は別の研究室への広がりとして押さえるが、導入基盤や評価表の全体は追っていない。公開ページは告知の範囲で、索引の式や同等性の手順は別資料に属する。
<!-- parity-end package:p4-attention-engram:block:3:PARAGRAPH -->

#### 本文ブロック 5（段落）

<!-- parity-begin package:p4-attention-engram:block:4:PARAGRAPH 568 85cb8a0716f08671d9f53e9ac4a471abc7c4bb39223a242bb08ed6f2912bd26a -->
条件付き記憶の試みは、記号の埋め込みを圧縮と多重のハッシュ、文脈の扉づけ、分岐の統合で引き直し、疎な参照で計算と記憶を付け替える。配分の法則や差分の表、等規模での上回りは著者側の報告で、曲線の点や学習費用の洗い出しは残る。Qwen側のホスト表との由来関係は、並行して生じた別の応答として扱い、確立した派生とはしない。デモや図の公開は頁の存在として押さえ、中身の数値としては引用しない。
<!-- parity-end package:p4-attention-engram:block:4:PARAGRAPH -->

#### 本文ブロック 6（箇条書き）

<!-- parity-begin package:p4-attention-engram:block:5:BULLET_LIST 1322 a78b0a4d150a7d98aa8f06a78cd37f8f7d3619c191fe068c89e17c95d7284d6c -->
- 単一の頭で鍵と値を共有する方式は、記憶を頭数分だけ減らす出発点で、品質の折り合いの表全体は追っていない。
- 複数頭をまとめて共有する方式は、学習済みからの作り替えで広く使われる形で、作り替え費用の表全体は追っていない。
- 入出力に配慮した正確な注意は、近似を入れずに読み書きを減らす方向で、複雑さの証明や表全体は追っていない。
- 並列と分割を組み替えた続編は、等価性を保つ高速化として読み、分割の細部や表全体は追っていない。
- 機種依存の非同期や低精度の続編は、同じ式でも機種で効率が変わる例で、管路の細部や表全体は追っていない。
- 選択的な状態空間は、入力で選び分ける線形の系列混合で、走査の定式や表全体は追っていない。
- 扉付きの差分は、回帰側の直接の親になる工夫で、扉の分解の全体は追っていない。
- 滑走窓と共有の報告は、実用の局所注意の基準で、窓の分解の全体は追っていない。
- 階層的に圧縮して選ぶ疎な注意は、学習で育てる点で後付けの間引きと区別する。核の細部や速度表全体は追っていない。
<!-- parity-end package:p4-attention-engram:block:5:BULLET_LIST -->

#### 本文ブロック 7（箇条書き）

<!-- parity-begin package:p4-attention-engram:block:6:BULLET_LIST 860 6f24644c283a0e7ccb72e11d4c5aadfd4cc998671fa57742f87ef443a6dc0f4b -->
- ヘビーヒッターと近傍を残す方式は、ごく一部のトークンが注意を支配する観察に基づく。分析の全体は追っていない。
- 先頭の吸着と窓の組み合わせは、流れ作業の生成で窓の弱さを補う。生起の分析全体は追っていない。
- 末尾の窓から要点を選ぶ方式は、調整なしで圧縮して復号する。群の分析や長い文脈の表全体は追っていない。
- 層ごとに配分を変える方式は、層の違いを活かす。漏斗の本文や評価の全体は追っていない。
- 外付けの再利用や退避は、特定の処理系に寄らない共有の例で、接続や基盤の表全体は追っていない。
- 混合疎密の文書は、疎と密の混成と学習量を要旨で押さえる。頁本体までは読み込んでいない。
<!-- parity-end package:p4-attention-engram:block:6:BULLET_LIST -->

#### 本文ブロック 8（表）

<!-- parity-begin package:p4-attention-engram:block:7:TABLE 515 1c4d0114eab33c860087ce3cdb62e1e262a3f97bfa429056833b642406611b7b -->
| 区分 | 正確さを変えない工夫 | 置き場所を変える工夫 |
| --- | --- | --- |
| 新型の報告 | 三軸評価と混合、節範囲の勝ち | ホスト表や交互配置、版の限定 |
| 疎と共有 | 索引と選択、層またぎの再利用 | 図ごとの数値は引用せず構造のみ |
| 条件付き記憶 | 疎な参照と配分 | 曲線の点や費用は未確定、派生にしない |
| 基礎と退避 | 正確な注意と局所の基準 | 品質や速度の表全体は未読 |
<!-- parity-end package:p4-attention-engram:block:7:TABLE -->

#### 本文ブロック 9（注記）

<!-- parity-begin package:p4-attention-engram:block:8:NOTE 342 8ce4f08acfbf0f0cc8611662636360f12b737d6767c79fe8a0982c0d2ee6d756 -->
読みの境界として、表ごとの分解や課題ごとの表、図ごとの数値や足場、索引の温めや評価表、配分曲線や学習費用、核の数値や振る舞いは追っていない。比率や勝ちは報告条件つきで、独立した再現や監査はない。由来の断定や普遍の証明にはしない。
<!-- parity-end package:p4-attention-engram:block:8:NOTE -->

<details>
<summary>自動 CLAIM_BOUNDARY（折りたたみ・原文のまま）</summary>

<!-- parity-begin package:p4-attention-engram:block:9:CLAIM_BOUNDARY 2790 628cf7f399ebbdeb6b37840add96d1718215779d98824cd1f1ac0cc2db29a96c -->
この節の読解上の境界: V41 Appx per-figureとQwen ablationsとKimi per-task tablesは引用しない / Qwen-PLE lineageは並列未解決 / Per-ablation tables and QSA evaluation details outstanding; vendor ratios quarantined. / Fair-comparison per-task tables at section scope; independent reproduction open (D028). / Per-figure benchmark numbers and scaffold-config details outstanding; figures cited for no fact. / Training-infra (§3) and data-curation (§4) sections at structural scope. / scaffold/version binding: Appendix B/C per-figure pins not extracted; binding rule recorded, figures quarantined. Requires figure-level read if Selection needs pins. / Indexer warm-up protocol and benchmark tables at excerpt scope; full-body ablations outstanding. / Allocation-curve points and training-cost accounting outstanding. / Full-body quality-degradation tables not consumed; no numeric tradeoff quoted. / Full-body uptraining cost tables not consumed. / Full-body IO-complexity proofs and benchmark tables not consumed. / Full-body partitioning details and A100/H100 tables not consumed. / Full-body async-pipeline details and Hopper benchmark tables not consumed. / Full-body scan formulation and scaling tables not consumed. / Full-body gating ablations not consumed. / Full-body SWA ablation tables not consumed. / Full-body kernel details and speedup tables not consumed. / Codebase not cloned or audited; no independent reproduction executed this pass. / kernel/runtime version binding: Exact kernel/runtime commit pins not extracted; deferred to Sol gap-fill judgment. / Card page body not fetched; config facts corroborated via D008/D127 only. / Launch page body not fetched; technical-report URL outstanding at announcement level. / paper/benchmark identity: Launch-bound paper/benchmark URLs not pinned from this page; D123 report covers the technical leg. / Doc page not fetched; coverage facts scoped to Discovery summary. / Full-body heavy-hitter analysis and benchmark tables not consumed. / Full-body sink-emergence analysis not consumed. / Full-body voting-cluster analysis and LongBench tables not consumed. / Full paper body (funneling algorithm, evaluations) outstanding. / Canonical locator amendment deferred to Sol. / Repository not fetched; API/backend matrix outstanding. / version binding: No version pin extracted. / Repo not fetched; footnote text and runtime matrix outstanding. / bound/footnote verification: SWE-Pro footnote text not extracted; normalization claim unconfirmed. / Full-body DSA-adoption details, RL-infra design, and benchmark tables not consumed. / Kernel code, numerics, and perf numbers not consumed. / numerics/perf at Evidence: Numerics/perf unconsumed; no performance fact cited. / Repo code, demo, and figures not consumed.
<!-- parity-end package:p4-attention-engram:block:9:CLAIM_BOUNDARY -->

</details>

## 5. p5-decoding-testtime

- 元JSON: [draft-result.json](snapshot/sources/SP-efficient-llm-2026/draft/v2/packages/p5-decoding-testtime/draft-result.json)

### 見出し

<!-- parity-begin package:p5-decoding-testtime:headline 33 45c94931ab96e97bf186ba222e648a9fd0d99a30dd32225b705d5353c7b6f272 -->
推測で速め試行で整える
<!-- parity-end package:p5-decoding-testtime:headline -->

### デッキ

<!-- parity-begin package:p5-decoding-testtime:deck 174 1c98a91abd46895d6eadb457bf2edf864017f5302d08d27274c14ba56e09c2ae -->
草案と検証の推測的復号、計算量に見合う試行の配分、切り詰めと振り返りが中心。速さと質の折り合いを試行の側から整える。
<!-- parity-end package:p5-decoding-testtime:deck -->

### 本文

#### 本文ブロック 1（見出し）

<!-- parity-begin package:p5-decoding-testtime:block:0:HEADING 15 d1647d6bdbfddc2057f91c512eb133893e65317ed7956be54d98be5113796b0f -->
復号と試行
<!-- parity-end package:p5-decoding-testtime:block:0:HEADING -->

#### 本文ブロック 2（段落）

<!-- parity-begin package:p5-decoding-testtime:block:1:PARAGRAPH 453 c049918ac39715275b8f83c44fa531d5e589801b9eb30151eb24395396c8d3a6 -->
推測的復号の出発点は、草案が当たる割合で速さが決まり、分布を保つことを条件にする。軽い頭を足す方式や木構造の検証、機能段階での草案は、この枠の発展で、貪欲な場合の保全や木の作り、受容の表の全体は追っていない。報告される倍率は著者側の節の範囲で、バッチの大きさへの感じ方や品質との絡みは未確定として残す。
<!-- parity-end package:p5-decoding-testtime:block:1:PARAGRAPH -->

#### 本文ブロック 3（段落）

<!-- parity-begin package:p5-decoding-testtime:block:2:PARAGRAPH 747 35053601b9cacdf1241bd1a473fc61bfc76e09af723c5625dbbcd717822a8ed4 -->
試行の計算配分は、難しさに応じた探索と分布の直しで、基本の選び方より効率を上げると報告される。小さなモデルと試行の組み合わせが大きなモデルを上回る場合があるが、成功しうる条件つきの話である。問い集めの作りや予算強制、長く考える学習の切り詰め、考え過ぎの山と谷は、いずれも表や節の範囲の報告で、検証器の作りや数量の分解、特定のモデルや数学の種目を超える一般化、学習費用、仕組みの因果の全体は追っていない。費用を入れた効用では長い生成の割高さが示され、早止めの考えにつながるが、仕組みの証明にはしない。
<!-- parity-end package:p5-decoding-testtime:block:2:PARAGRAPH -->

#### 本文ブロック 4（段落）

<!-- parity-begin package:p5-decoding-testtime:block:3:PARAGRAPH 351 81b1f38413b47f3637b21c2c73a4ba3d0259371cf3f69896a87b5f5663a1ef82 -->
実装の側では、モデル自身の層で草案する文書化や、共有の記録にある受容の伸び、実行環境の対応表が配置の事実として置かれる。頁本体までは読み込んでおらず、数値の裏づけとしては引用しない。リポジトリ同一性など未解決の点は事実として扱わない。
<!-- parity-end package:p5-decoding-testtime:block:3:PARAGRAPH -->

#### 本文ブロック 5（表）

<!-- parity-begin package:p5-decoding-testtime:block:4:TABLE 455 ce46fe7d03e04e45c12de5ecfe383aa54d15a3e84b4d9337bbaa8d9eb2332b4f -->
| 方向 | 報告の要点 | 限定 |
| --- | --- | --- |
| 草案と検証 | 当たり割合で決まる速さ、分布の保全 | 受容や木の全体は未読 |
| 試行の配分 | 難しさ応じの探索と分布直し | 検証器や数量の分解は未読 |
| 切り詰め | 予算強制と学習による刈り込み | 特定種目超の一般化はしない |
| 振り返り | 山谷と早止め、費用の割高さ | 因果の全体は未読 |
<!-- parity-end package:p5-decoding-testtime:block:4:TABLE -->

#### 本文ブロック 6（注記）

<!-- parity-begin package:p5-decoding-testtime:block:5:NOTE 351 b2506d35f8e95c42306fa8596ce06772a1487f36fc4448fc9ad5341e9c46d515 -->
読みの境界として、木の作りや学習資料、検証器の作りや数量の分解、特定種目を超える一般化、学習費用、受容の仕組みの全体は追っていない。倍率や伸びは著者側の節や表の範囲で、独立した再現はない。推測の工夫を単体で費用や速さの確定にはしない。
<!-- parity-end package:p5-decoding-testtime:block:5:NOTE -->

<details>
<summary>自動 CLAIM_BOUNDARY（折りたたみ・原文のまま）</summary>

<!-- parity-begin package:p5-decoding-testtime:block:6:CLAIM_BOUNDARY 1292 479338581435f1dc112eb3c32ff0a8568db74e3c5111c84061e35a200b1ce820 -->
この節の読解上の境界: DSparkとMedusaとMTPのper-body acceptanceとHWとbatchingとqualityはoutstanding明記 / EAGLE ablationsとSnell appendicesとs1 ablationsはoutstanding / Ablation details (tree structure, training data) at section scope; batch-size sensitivity outstanding. / Verifier-training details (PRM/ORM appendices) and revision-model ablations outstanding. / Ablation tables (quantity/diversity/difficulty, forcing-vs-rejection-sampling) at structural scope. / Generalization beyond R1-Distill-1.5B/AIME24-class math outstanding. / RL training-cost accounting not extracted. / Flip-mechanism causal analysis at section scope; full ablations outstanding. / Full-body acceptance-criterion proofs and speedup tables not consumed. / Full-body proofs and benchmark tables not consumed. / Full-body tree-construction and speedup tables not consumed. / Full-body acceptance-model details and tables not consumed. / Docs page body not fetched; claims scoped to Discovery summary with downstream corroboration. / runtime version binding: Exact doc revision / supported-version floor not pinned from this page. / Repo not fetched; IndexShare/MTP figures unconfirmed beyond repo reporting. / IndexPool resolution: IndexPool identity unresolved; Sol judgment whether to pursue.
<!-- parity-end package:p5-decoding-testtime:block:6:CLAIM_BOUNDARY -->

</details>

## 6. p6-precision-local

- 元JSON: [draft-result.json](snapshot/sources/SP-efficient-llm-2026/draft/v2/packages/p6-precision-local/draft-result.json)

### 見出し

<!-- parity-begin package:p6-precision-local:headline 33 262dac7de94824de5c8d5b9076d5b043227ddbecaa7926bdb5f2f0b4e8a69b9b -->
精度を落とさず軽く持つ
<!-- parity-end package:p6-precision-local:headline -->

### デッキ

<!-- parity-begin package:p6-precision-local:deck 183 d601b30d424a7735465567ab8ec3c2d85941b6495651067e1cac375d6040856d -->
重みの量子化と活性の扱い、微調整と枝刈り、素朴な低ビットと型の定め、容れ物と実行環境が中心。手法と容れ物を混同せずに読む。
<!-- parity-end package:p6-precision-local:deck -->

### 本文

#### 本文ブロック 1（見出し）

<!-- parity-begin package:p6-precision-local:block:0:HEADING 15 d374b2ff5745a20ba8c15c5e49211081c035576c861653789fc1ff5e40dbfd56 -->
精度と配置
<!-- parity-end package:p6-precision-local:block:0:HEADING -->

#### 本文ブロック 2（段落）

<!-- parity-begin package:p6-precision-local:block:1:PARAGRAPH 488 0f82c405d2fb1cfd7927b60e17eb3d293bd76bc5285ba66500a5e5c726ca581f -->
実行環境への移植の存在は、結合要求の記録で確かめられる。65件の変更、8月27日の併合、変換器や混合の記述、検証の手順が報告される。パープレキシティのわずかな差や正答率の一致、行の一致、アーキテクチャ試験の通過は、頁で報告された検証の範囲で、独立した作り直しや測定は行っていない。ホスト側の表の振る舞いも実装の説明として受け止める。
<!-- parity-end package:p6-precision-local:block:1:PARAGRAPH -->

#### 本文ブロック 3（段落）

<!-- parity-begin package:p6-precision-local:block:2:PARAGRAPH 336 40bf364431a5a350de0e06f162819630c36a9e643c0beb508cb0d5cbb522124b -->
学習後の量子化は、突出した要素の分離、二次情報を用いた重みのみの整形、活性の難しさの移し替え、顕著さの保護という別々の道筋で読む。層ごとの誤差や平滑化の係数、顕著さの表や装置上の表の全体は追っておらず、要旨の区別として置く。
<!-- parity-end package:p6-precision-local:block:2:PARAGRAPH -->

#### 本文ブロック 4（段落）

<!-- parity-begin package:p6-precision-local:block:3:PARAGRAPH 357 f5c8e7636e7c1ed72b513bb955bc77edcefcdd0a56e831f4cace0e3aab6b2be9 -->
微調整と量子化の接点、刈り込みの一発処理、素朴な低ビットの育成は、方向の証拠として置く。工業的な普及の有無は開いたままで、否定にはしない。三値の重みや微小塊の定め、置換としての評価の全体は追っておらず、定めの水準や確立した役割として扱う。
<!-- parity-end package:p6-precision-local:block:3:PARAGRAPH -->

#### 本文ブロック 5（段落）

<!-- parity-begin package:p6-precision-local:block:4:PARAGRAPH 381 7570518530a6306fb69bd36d56c36b3f7f0307e2eb54026421f80c791f6eb761 -->
容れ物の仕様は、配置や読み込みの定めであって、手法そのものではない。実行環境の実装や異種の配置、量子化されたモデルの案内、利用側の計測は、頁や記録の範囲で押さえる。コードの実装の正確さや指南の版結び、表の品質の裏づけは、独立した確認がないものとして残す。
<!-- parity-end package:p6-precision-local:block:4:PARAGRAPH -->

#### 本文ブロック 6（表）

<!-- parity-begin package:p6-precision-local:block:5:TABLE 440 92a2423f34b705670117f8bf73418dde7bfa3a0fc15ab1a0a888e196af7b910e -->
| 区分 | 内容 | 限定 |
| --- | --- | --- |
| 移植の存在 | 結合要求の記録と報告された検証 | 正しさの作り直しはしない |
| 学習後の整形 | 分離と整形、移し替えと保護 | 細部の表全体は未読 |
| 素朴な低ビット | 育成の方向と型の定め | 普及や表全体は未確定 |
| 容れ物と実行 | 仕様と実装、案内と計測 | 実装の監査や裏づけは未了 |
<!-- parity-end package:p6-precision-local:block:5:TABLE -->

#### 本文ブロック 7（注記）

<!-- parity-begin package:p6-precision-local:block:6:NOTE 390 9c767a99cf259159f86bab3fb28ce724969e1581bcc44ecdfe84c934ecbb3066 -->
読みの境界として、突出の生起や層ごとの誤差、平滑化の係数、顕著さや最適化、求解や安定性、普及の有無、仕様書の細部、評価一式、品質の裏づけ、分岐先の内容の監査、版の結びつけ、表の条件の全体は追っていない。容れ物を手法と呼ばず、移植の正しさや速度の主張は行わない。
<!-- parity-end package:p6-precision-local:block:6:NOTE -->

<details>
<summary>自動 CLAIM_BOUNDARY（折りたたみ・原文のまま）</summary>

<!-- parity-begin package:p6-precision-local:block:7:CLAIM_BOUNDARY 2050 8f0d140bcfe68a19322ce74f4aad30d8e8db6b6d3a75b77fcbf98de111b20fda -->
この節の読解上の境界: GGUFを量子化algorithmと呼ばない / importance-matrixとmixed-quant詳細とoutlier監査とrebuildは扱わない / D165 correctnessとrebuildは主張しない / Port correctness rests on PR-reported validation; no independent rebuild or measurement performed. / Host-side PLE memory behavior (97.7GiB table, streaming converter, ~300GB RSS peak avoided) is implementation-described. / Full-body outlier-emergence analysis and benchmark tables not consumed. / Full-body layer-wise error analysis not consumed. / Full-body smoothing-factor derivations and tables not consumed. / Full-body salience analysis and on-device tables not consumed. / Full-body optimizer/memory analysis not consumed. / Full-body OBS solver derivations and perplexity tables not consumed. / Full-body training-stability analysis not consumed. / adoption status: Non-MSR industrial adoption not confirmed this pass; recorded as open, not as negative. / Spec page not fetched; claims scoped to established role + D050/D164 corroboration. / Codebase not cloned or audited; implementation-correctness claims rest on PR-page validation reports. / version/content binding at Evidence: No version pin extracted; project is continuously developed, binding deferred. / Tutorial page not fetched; claims scoped to Discovery summary with corroboration. / tutorial/model-version binding: Exact tutorial-to-checkpoint version pin not extracted. / Full-body scaling-law derivations not consumed; deployment status per D047 limitation. / deployment status: Industrial deployment beyond research open; consistent with D047. / Spec PDF not fetched; element/format details at established level. / Full-body benchmark suite (two dozen benchmarks) not consumed. / GGUF quality figures (top-1/KLD) are Unsloth-measured; independent quantization-quality verification outstanding. / llama.cpp fork PR contents not audited beyond the docs' description. / MTP claim independence: MTP speedup figures vendor-measured only; independent confirmation outstanding.
<!-- parity-end package:p6-precision-local:block:7:CLAIM_BOUNDARY -->

</details>

## 7. p7-serving-routing

- 元JSON: [draft-result.json](snapshot/sources/SP-efficient-llm-2026/draft/v2/packages/p7-serving-routing/draft-result.json)

### 見出し

<!-- parity-begin package:p7-serving-routing:headline 33 f03e84a9a081fd3240c6982ecc7725c900f77750b9f52165d79d03814f356885 -->
捌きと振り分けを整える
<!-- parity-end package:p7-serving-routing:headline -->

### デッキ

<!-- parity-begin package:p7-serving-routing:deck 186 c23d051b136fb6b219d666e986261527e246d0d4124b18b4621a972462d02e27 -->
溜め置きと接頭辞の再利用、核と実行基盤、前後段の分離とまとめ、連鎖と振り分けが中心。単体で費用や速さを決めない読み方を示す。
<!-- parity-end package:p7-serving-routing:deck -->

### 本文

#### 本文ブロック 1（見出し）

<!-- parity-begin package:p7-serving-routing:block:0:HEADING 21 52ebb16e020519dc42f7b2f9c6081c9cd8ff68aca79d5b43f6007880144cfc71 -->
提供と振り分け
<!-- parity-end package:p7-serving-routing:block:0:HEADING -->

#### 本文ブロック 2（段落）

<!-- parity-begin package:p7-serving-routing:block:1:PARAGRAPH 549 d6b039394f1e0708cef0ccd733e9c1c8788e2b5699b2d2ecda574ec15cf3ee4b -->
連鎖の出発点は、採点と止め手で強いモデルと弱いモデルを使い分け、資料によって数割からほぼ全部の節約を報告する。価格の並びは資料で変わり、古さは構造として残る。好み資料で学ぶ振り分けは、集め方や費用の記録とともに置かれるが、表の取り出しや構成の分解は追っていない。分布がずれると脆くなる報告は、振り分けの伸びに条件が要ることを示す反例で、本文の全体までは追っていない。
<!-- parity-end package:p7-serving-routing:block:1:PARAGRAPH -->

#### 本文ブロック 3（段落）

<!-- parity-begin package:p7-serving-routing:block:2:PARAGRAPH 333 e645d940024747b824802af7dd47275f0d447741b9008dc574714b8d5b1f05f3 -->
鍵と値の置き場は、区画で割って詰め替えを減らし、接頭辞の木や構造化された手順で要求をまたいで再利用する。粒度の違いは構造の違いとして読む。表設計や日程、実装の詳細、文書の版結びの全体は追っておらず、確立した役割として置く。
<!-- parity-end package:p7-serving-routing:block:2:PARAGRAPH -->

#### 本文ブロック 4（段落）

<!-- parity-begin package:p7-serving-routing:block:3:PARAGRAPH 309 aed676f761d334226ff0731f96db6d0a3e70865e4bd1d415df02243267d53be7 -->
復号の核や機種別の最適化、製品の基盤、共有の基盤、文書と処方の組み合わせは、配置の事実として押さえる。核のコードや計測の手順、対応版の細部、文書の版結びの全体は追っておらず、数値の裏づけとしては引用しない。
<!-- parity-end package:p7-serving-routing:block:3:PARAGRAPH -->

#### 本文ブロック 5（段落）

<!-- parity-begin package:p7-serving-routing:block:4:PARAGRAPH 351 2e7e3015c7e34447b69d038d0d4294fb2cce162dbf04a8d974cffbf0a3b6a6c6 -->
前処理と復号の分け置きや、締切を意識した良品率、溜めの共有、詰め込みとの同居は、分離と費用の折り合いとして読む。配置や良品率、取決めや評価の全体は追っておらず、要旨の範囲に留める。発見子のずれは上流の由来として残し、引用には使わない。
<!-- parity-end package:p7-serving-routing:block:4:PARAGRAPH -->

#### 本文ブロック 6（表）

<!-- parity-begin package:p7-serving-routing:block:5:TABLE 434 a2646d141b9bbf2227acb82975352b98b37c0601fd68061f2de0bff380f17483 -->
| 対象 | できること | 測られていない点 |
| --- | --- | --- |
| 連鎖と振り分け | 使い分けと止め手、条件つきの伸び | 定式や価格の古さは残る |
| 置き場と再利用 | 区画と接頭辞の共有 | 設計や版の全体は未読 |
| 核と基盤 | 復号の核と製品の支え | コードや計測は未読 |
| 分離 | 段の分け置きと共有 | 配置や評価の全体は未読 |
<!-- parity-end package:p7-serving-routing:block:5:TABLE -->

#### 本文ブロック 7（注記）

<!-- parity-begin package:p7-serving-routing:block:6:NOTE 345 0cc4bf48bb715d50ca48c1bf30079bde74006d995f16b1904e9fcf7211a259a5 -->
読みの境界として、連鎖の定式や価格の古さ、表設計や日程、核のコードや計測、対応版や配置、評価の全体は追っていない。速度や費用の数値は独立に確かめられておらず、構成単体で費用や速さを決めない。脆さの条件を外して伸びだけを引用しない。
<!-- parity-end package:p7-serving-routing:block:6:NOTE -->

<details>
<summary>自動 CLAIM_BOUNDARY（折りたたみ・原文のまま）</summary>

<!-- parity-begin package:p7-serving-routing:block:7:CLAIM_BOUNDARY 1525 fefbe655045062bc5da08ad8633f4ce5688c258d9b21e6b9c09ce3b8f24d6eee -->
この節の読解上の境界: D061とD062はabstract-scope / survey unifierは二次としてdeferred follow-ups明記 / Full cascade-optimization formulation outstanding; prices stale by construction. / Full-body block-table design and throughput tables not consumed. / Repository not fetched; mechanism details rest on the paper record D055. / version binding at Evidence: No version pin extracted. / Full-body scheduler design and speedup tables not consumed. / Kernel code and benchmark tables not consumed. / Full-body measurement methodology not consumed; number not independently verified. / Repository not fetched; supported-version details outstanding. / version/precision binding: Exact supported-version/precision matrix not pinned. / Full-body placement analysis and cost tables not consumed. / Full-body placement algorithms and goodput tables not consumed. / Full paper body (disaggregation protocol, evaluation) outstanding. / Canonical locator amendment deferred to Sol. / Full bodies (chunking algorithm, tradeoff analysis, evaluations) outstanding. / Kernel code and coverage matrix not consumed. / Docs page not fetched separately; claims rest on D163 consumption and Discovery summary. / version binding: Doc-to-release version pin not extracted. / Docs page not fetched; mechanism scoped to established role. / version binding: No version pin extracted. / Savings/results tables not extracted; router-architecture ablations outstanding. / Paper body not consumed; fragility conditions at summary level.
<!-- parity-end package:p7-serving-routing:block:7:CLAIM_BOUNDARY -->

</details>

## 8. p8-specialization-jev

- 元JSON: [draft-result.json](snapshot/sources/SP-efficient-llm-2026/draft/v2/packages/p8-specialization-jev/draft-result.json)

### 見出し

<!-- parity-begin package:p8-specialization-jev:headline 30 1b25df12e87d9c7b728767b515e0c926eff6287513535544cc6a854a0fae2592 -->
作らずに済ませる特化
<!-- parity-end package:p8-specialization-jev:headline -->

### デッキ

<!-- parity-begin package:p8-specialization-jev:deck 177 fb544c47196cfde3cfd9baad91aeee449f33d0333cb0aa26479c2748bc3aed8c -->
型付きの出力と並列の試し、応答の速さと価格の言い回し、別名と利用の上限が中心。生成を避ける選択肢として条件つきで読む。
<!-- parity-end package:p8-specialization-jev:deck -->

### 本文

#### 本文ブロック 1（見出し）

<!-- parity-begin package:p8-specialization-jev:block:0:HEADING 15 4b448036913f694fd2dfe2f171c423a3f896b70e988b54d45e7fe222eb486ab8 -->
生成の回避
<!-- parity-end package:p8-specialization-jev:block:0:HEADING -->

#### 本文ブロック 2（段落）

<!-- parity-begin package:p8-specialization-jev:block:1:PARAGRAPH 417 f14de2faeefb85058309e59ef33342e0e7c788a42c861095e9d2c52724bf657c -->
公開の記録は、新しい構成と並列の試し、較正付き決定という学習の名を掲げる。応答の速さや倍率、価格の言い回しは、頁の偏りを断った上での頒布側の主張で、独立した再現はない。履歴の版は9月21日の提供分に結びつけ、現在の版とは区別する。内部の手順は開示がなく、試しの意味以上には扱わない。
<!-- parity-end package:p8-specialization-jev:block:1:PARAGRAPH -->

#### 本文ブロック 3（段落）

<!-- parity-begin package:p8-specialization-jev:block:2:PARAGRAPH 408 b789e55821697fd595a71814c0bbeb59b6c2106a6bac12c24832761acc238dcc -->
概念の頁は、型付きで機械が直接使える決定や、群での較正は個の正しさを保証しないこと、文字入力のみの受け付けを示す。振る舞いや多言語の質は独立に確かめられておらず、契約の細部は別の資料に属する。履歴の版は9月21日の提供分に結びつけ、数え方の記載がない部分は現在の扱いに留める。
<!-- parity-end package:p8-specialization-jev:block:2:PARAGRAPH -->

#### 本文ブロック 4（段落）

<!-- parity-begin package:p8-specialization-jev:block:3:PARAGRAPH 476 157dd52e2201bd773f4583432d338826f1cd0a38ee73a8b92a4f18bec9b8e13a -->
別名の頁は、別名が版付きの識別子に解けることや、秒あたりのトークン数と分あたりの要求数の上限、顧客資料で調整しないことを示す。いずれも頁の説明で、処理能力の実測ではない。日本語を含む多言語の弱さや手元での試しの注意が記される。履歴の版は9月20日の提供分に結びつけ、1.13の扱いは確定済みで、後の1.14のずれを過去に投影しない。
<!-- parity-end package:p8-specialization-jev:block:3:PARAGRAPH -->

#### 本文ブロック 5（表）

<!-- parity-begin package:p8-specialization-jev:block:4:TABLE 405 fde5a24a47082532dbe289c4da50987edea7b013dd8b79aa6fc8b0012aa038f1 -->
| 頁 | 主張の範囲 | 限定 |
| --- | --- | --- |
| 公開 | 新構成と並列の試し、速さと価格の言い回し | 再現なし、内部は非開示 |
| 概念 | 型付きの決定と群での較正、文字入力のみ | 質の独立確認なし、契約は別資料 |
| 別名と上限 | 別名の解け方と利用の上限 | 実測でなく頁の説明、後のずれは投影しない |
<!-- parity-end package:p8-specialization-jev:block:4:TABLE -->

#### 本文ブロック 6（注記）

<!-- parity-begin package:p8-specialization-jev:block:5:NOTE 432 df72e239134c4b9b1f64cbce5e1a5823860e19a015f7fbb46e82204b8b112eaa -->
読みの境界として、遅延や価格、正確さの独立した再現はなく、内部の手順や較正の質、契約の細部は未確定のまま残す。速度や価格の言い回しを処理能力の実測に読み替えない。参照契約の本体は未取得で要旨の範囲に留まり、世界的な不存在の証明にはしない。引用は公開した頁の範囲で、未公開の引用は作らない。
<!-- parity-end package:p8-specialization-jev:block:5:NOTE -->

<details>
<summary>自動 CLAIM_BOUNDARY（折りたたみ・原文のまま）</summary>

<!-- parity-begin package:p8-specialization-jev:block:6:CLAIM_BOUNDARY 1568 0bf1fe218ab8aa30d9f1c7fa8cea841d3308bf97b3f9070cf90828b2c8095436 -->
この節の読解上の境界: vendor報告はvendorとしてlabelし独立再現と秘密RLCD推論なし / D071 255-cardinalityはarchive不在のためas-ofに使わない / D141 1.13歴史validでNov 1.14 driftはpost-cutoffで衝突なし / D142 schemaとconfidence mathとversionとdateとbody消費は主張しない / 独立benchmarkとcalibrationとpeer-review再現なし / Independent reproduction of latency/price/accuracy claims outstanding (D073 community leads only). / RLCD algorithm internals not disclosed on this page; architecture detail limited to sampler/output semantics. / Historical version BOUND to served 2026-09-21T03:30:22Z upon accepted revision (current 270966B retired; not current 11-01). / race/accuracy claims quarantine: Comparative 70-500ms/40-200x $0.042 193.6/444.6 laptop/adapters/OpenRouter nuance recorded strictly as vendor claims with page bias disclosures in archived revision; independent reproduction thin (D073 leads, F4 unresolved). / Behavioral calibration quality and non-English accuracy untested independently. / API-reference contract details belong to D142, not this page. / Historical version BOUND to served 2026-09-21T04:13:55Z upon accepted revision; 255-cardinality stays current-only (absent archived visible text). / Behavioral compliance with documented limits untested independently. / Non-English (incl. CJK) accuracy explicitly weaker; test-on-own-content warning recorded. / Historical version BOUND to served 2026-09-20T20:50:53Z upon accepted revision. Current 1.14 drift noted, no back-projection.
<!-- parity-end package:p8-specialization-jev:block:6:CLAIM_BOUNDARY -->

</details>

## 9. p9-capstones-measurement

- 元JSON: [draft-result.json](snapshot/sources/SP-efficient-llm-2026/draft/v2/packages/p9-capstones-measurement/draft-result.json)

### 見出し

<!-- parity-begin package:p9-capstones-measurement:headline 30 1cc7743950f3b5f3148ca5663ed8b587700ecb053736b47dfed2f0d26bfe6e0b -->
旗艦と計り方を整える
<!-- parity-end package:p9-capstones-measurement:headline -->

### デッキ

<!-- parity-begin package:p9-capstones-measurement:deck 154 0bc23b7a4836b7d8d01c93e8fe600ffd95fd7912c2407fc388a20d69ee7d211f -->
V4.1系の配置と来歴、種目別の指標と妥当性、計測の道具の使い分けが中心。順位づけでなく条件の読み方を示す。
<!-- parity-end package:p9-capstones-measurement:deck -->

### 本文

#### 本文ブロック 1（見出し）

<!-- parity-begin package:p9-capstones-measurement:block:0:HEADING 15 8448fb9a8b45272383d38354a385cb2743ab7ed35b362d86919e5e0f300d2884 -->
旗艦と計測
<!-- parity-end package:p9-capstones-measurement:block:0:HEADING -->

#### 本文ブロック 2（段落）

<!-- parity-begin package:p9-capstones-measurement:block:1:PARAGRAPH 573 72fab57805f98c0047300bb4f9202c9d1e8c88bec82433e43da9355f304acb2b -->
旗艦の記録は、疎な注意とホスト側の表、混合精度や再生、草案の組み合わせを配置の事実として押さえる。履歴の読み物は版の範囲での確定に留め、現在の頁のずれや図ごとの特定は未確定として残す。公開の記録は疎な注意の初出と価格の切り下げ、頒布物の所在を示す告知の範囲で、仕組みの式や同等性の手順は別資料に属する。公式の来歴説明や価格の受け渡しは、頒布側の枠組みとして受け止め、実証にはしない。
<!-- parity-end package:p9-capstones-measurement:block:1:PARAGRAPH -->

#### 本文ブロック 3（段落）

<!-- parity-begin package:p9-capstones-measurement:block:2:PARAGRAPH 382 17371bab1c6cb8ebc6c8af7a6e76accf102791c67f81ba6fd78c8ab80fa599dc -->
Qwen側のホスト表と条件付き記憶の由来は、並行して生じた応答として扱い、確立した派生とはしない。由来の言い切りは行わない。検査記録の同一性や許諾、版の扱い、文書側の比率は、頁や記録の範囲で押さえ、測定条件の全体は追っていない。異なる面の数値を混ぜて比べない。
<!-- parity-end package:p9-capstones-measurement:block:2:PARAGRAPH -->

#### 本文ブロック 4（段落）

<!-- parity-begin package:p9-capstones-measurement:block:3:PARAGRAPH 426 61781d9a1f7f33a15951c767738a03681145c859dcebdec39251ed48892dfa28 -->
知識や科学、試験、コード、課題解決の指標は、分類と妥当性の枠組みとして置く。改訂の別や分割、窓の指定、検証を経たものへの作り替え、版の区別は、数値を比べる前に結びつけるべき条件である。本文の作りや収集の手順の全体は追っておらず、数値の引用は行わない。公開と商用と秘蔵の数値を混ぜない。
<!-- parity-end package:p9-capstones-measurement:block:3:PARAGRAPH -->

#### 本文ブロック 5（段落）

<!-- parity-begin package:p9-capstones-measurement:block:4:PARAGRAPH 456 98adb389544f9bceeae3cfda5fcd27bf259dc000ac829ab7f5fe03e18537f3d2 -->
道具呼び出しや対話の安定性、長い文脈の効き、監査のある場面、生成の計測、評価のハーネス、透明性の報告は、いずれも条件づけの規則として読む。生成の計測は出力の速さや初動、間隔、要求の捌きを記し、後継の扱いは名指しに留めて単独の姿は未確定として残す。リポジトリや本文の全体は追っておらず、図の引用は行わない。
<!-- parity-end package:p9-capstones-measurement:block:4:PARAGRAPH -->

#### 本文ブロック 6（表）

<!-- parity-begin package:p9-capstones-measurement:block:5:TABLE 416 5511348cc5466954afbbd837fe5df0351c6516fe8cb5a32994f07d2aa5c898e6 -->
| 対象 | 配置の事実 | 引用しない点 |
| --- | --- | --- |
| 旗艦 | 疎な注意と表、告知と頒布 | 図ごとの数値や版の特定 |
| 由来 | 並行の応答、記録の同一性 | 派生の断定や条件の全体 |
| 指標 | 分類と妥当性の枠組み | 本文や手順の全体、数値 |
| 計測 | 条件づけの規則と道具の役割 | リポジトリや本文の全体、図 |
<!-- parity-end package:p9-capstones-measurement:block:5:TABLE -->

#### 本文ブロック 7（注記）

<!-- parity-begin package:p9-capstones-measurement:block:6:NOTE 363 1dcb240219ccc4bcf504ad433c070a6a69937f184b55fce714bd0c1d682149f7 -->
読みの境界として、履歴の版や図ごとの特定、索引の式や同等性の手順、由来の言い切り、測定条件、本文や手順、ハーネスの結びつけ、持続の特定の全体は追っていない。順位づけや横断の比較は行わず、条件の違いを混ぜない。後継の単独の姿は未確定のまま残す。
<!-- parity-end package:p9-capstones-measurement:block:6:NOTE -->

<details>
<summary>自動 CLAIM_BOUNDARY（折りたたみ・原文のまま）</summary>

<!-- parity-begin package:p9-capstones-measurement:block:7:CLAIM_BOUNDARY 2701 b4b32228f1bd26374cc0fd4dd58ba8e7619d29b3e0b8080ca2c14104296ac7fd -->
この節の読解上の境界: 4機目GLMはabstract-only明記 / vendor ratiosとspeedは条件付き / harnessとscaffoldとversion pinsはoutstanding / AIPerf standaloneはopenでGenAI-Perf docsは別claimとして利用 / Historical README dba1be0 CONFIRMED at README scope; current card UNCONFIRMED drift; per-figure/version pins outstanding. / spec/precision binding: MXFP4/MXFP8/FP4-KV bindings at README scope with B200-conditionality; historical VERIFIED for 09-21 revision requires README scope only, current card pin pending. D163 current-only + V4.1 section scope corroborate but still PENDING semantic PASS. / Launch page is announcement scope; indexer equations and parity protocols belong to D125. / V3.2 (non-Exp) page summarized from excerpts only; launch page is the bound authority. / Blog page not fetched; substance rests on D008 corroboration. / Full-body construction details and option-count tables not consumed. / version pin: No single version pinned for capstone citations; binding rule recorded instead. / Full-body curation protocol not consumed. / split/harness binding: Split/harness pins enforced as rule; no citation audited this pass. / Full-body question-collection protocol not consumed. / Full-body release protocol not consumed. / version pin: Window pins enforced as rule; no citation audited. / Full-body task-collection protocol not consumed. / Full-text section-level consumption outstanding (captured 597KB Raw available for Sol-directed follow-up). / Public vs commercial vs held-out figures must never be mixed; per-figure scaffold pins outstanding. / Canonical locator amendment deferred to Sol. / Full 2.0 body outstanding; v1 original ID unpinned. / Repo and paper not consumed; no figure cited. / paper counterpart; parser dependence: Paper counterpart not linked; parser-dependence audit outstanding. / Full-body simulator and task design not consumed. / Full paper body (task suite, grading protocol) outstanding. / Spec pages not fetched; scenario details at established level. / perf_analyzer repo itself not cloned; metric semantics rest on docs. / AIPerf product identity beyond the successor pointer remains open. / locate/confirm AIPerf product identity: Successor named only; standalone product surface not located. Limitation preserved, not closed by assertion. / Repo and task configs not consumed. / HELM repo and paper body not consumed. / Launch/API pages summarized from search excerpts; full pages not consumed. / Card page not fetched; identity facts scoped to summary. / Docs page not fetched; measurement conditions outstanding. / Exhaustive derivation-statement search not claimed; Qwen-side provenance docs may postdate this pass.
<!-- parity-end package:p9-capstones-measurement:block:7:CLAIM_BOUNDARY -->

</details>

## Synthesis（profile_payload）

- 元JSON: [profile-synthesis-result.json](snapshot/sources/SP-efficient-llm-2026/draft/v2/profile-synthesis-result.json)
- `publication_payload`: `{}`（表示テキストなし）

### profile_payload.branch_transition_synthesis

<!-- parity-begin synthesis:profile_payload.branch_transition_synthesis 475 9651708f805282a85850110fe1cd982f6ba67bf36a07c04a99076e3918c77344 -->
高密度の拡大から条件付きの計算へ、注意の共有と疎化へ、推測と試行へ、精度の扱いと容れ物へ、捌きと振り分けへという枝分かれを、来歴の連続として読む。QwenやDeepSeek、KimiやGLMの旗艦は、注意や精度、復号や提供の工夫を集めた節目の例で、単独の頂点ではない。蒸留や低ランク、並列や素地の整えは、量を足さずに整える脇の流れとして保つ。
<!-- parity-end synthesis:profile_payload.branch_transition_synthesis -->

### profile_payload.parallel_competing_relations

<!-- parity-begin synthesis:profile_payload.parallel_competing_relations 421 20f6a83d621c296a1b5fc93b40eedb1f3a6b681573855afcd579fdb05373cdf6 -->
疎な注意の複線や混合精度の複線、草案の複線、容れ物の複線は、競合ではなく並行する応答として置く。Qwen側のホスト表と条件付き記憶の試みは、由来を断定せず並行に扱う。連鎖と振り分けの伸びは、脆さの条件と対にして読む。価格や速度の言い回しは、頒布側の枠組みとして切り分け、実測とは分ける。
<!-- parity-end synthesis:profile_payload.parallel_competing_relations -->

### profile_payload.unresolved_lineage_questions

<!-- parity-begin synthesis:profile_payload.unresolved_lineage_questions 444 7ae8b7db7016707739ce0e52f0f18a893938220b0bedde6c514ce99e6bff6212 -->
粒度走査や混合の重み表、索引の温めや評価表、配分曲線や学習費用、核の数値や振る舞い、版や足場の特定、後継の単独の姿、参照契約の本体は、いずれも未確定として残す。由来の言い切りや普遍の証明は行わない。図ごとの数値や異なる面の数値の混合は避け、条件の結びつけが要るものは結びつけが揃うまで引用しない。
<!-- parity-end synthesis:profile_payload.unresolved_lineage_questions -->

### profile_payload.historical_attribution_boundaries

<!-- parity-begin synthesis:profile_payload.historical_attribution_boundaries 454 46190f254300738539449ae23f536c67cf2b89ea9a2457ff97a8fa5f21dd0b93 -->
9月21日時点の提供分に結びつけた版の扱いを保ち、現在のずれを過去に投影しない。別名の1.13の扱いは確定済みとして、後のずれを新たな欠けにしない。速度の上限は利用の上限として読み、処理能力の実測に読み替えない。参照契約の本体は未取得のまま要旨の範囲に留め、不存在の証明にはしない。引用は公開した頁の範囲で行う。
<!-- parity-end synthesis:profile_payload.historical_attribution_boundaries -->

