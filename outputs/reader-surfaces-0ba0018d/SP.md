# SP 読者面入力 v2 — 読み取り投影

> 表示専用パックの読み取り投影です。公式版・正式原稿・検証合格・公開判断ではありません。本文・表・注・URL・帰属は `reader-surface-input-v2.json` の各フィールドをそのまま投影し、投影用の見出し・メタデータ行以外の文章は追加していません。

## トップレベル・メタデータ（原文）
- schema_version: `2.0-rc1`
- route: `LONGFORM_GENERATED_V1`
- format: `THEMATIC_FOUR_FAMILY_LINEAGE_V1`
- issue_id: `SP-efficient-llm-2026`
- research_profile: `THEMATIC`
- publication_profile: `LONGFORM_SPECIAL`
- issue_metadata.title: Japanese Generative AI Technical Survey Special
- issue_metadata.display_as_of: 2026-09-21 16:10:00 UTC

## visible_text（原文の表示ラベル・固定文）
- visible_text.frontmatter_boundary: Scope / attribution boundary
- visible_text.claim_boundary: Claim boundary
- visible_text.theme_overview_title: Theme at a glance
- visible_text.timeline_heading: Transition timeline
- visible_text.technical_notes_heading: Source-backed Technical Notes
- visible_text.note_chronology_label: Chronology:
- visible_text.note_points_label: Technical points:
- visible_text.note_limitation_label: Limitation / attribution:
- visible_text.note_url_label: Primary URL:
- visible_text.cross_family_kicker: CROSS-FAMILY SYNTHESIS
- visible_text.cross_comparison_title: Cross-family comparison
- visible_text.cross_table_header: 観点 / GLM / Qwen / DeepSeek / Kimi
- visible_text.issue_summary_kicker: ISSUE SYNTHESIS
- visible_text.references_title: References / Source Notes
- visible_text.edition_descriptor: Thematic Longform Special
- visible_text.toc_title: 目次
- visible_text.cover_cutoff_label: Editorial cutoff
- visible_text.cover_repository_label: Repository
- visible_text.cover_build_label: Build
- visible_text.repository_value: eariver/japanese-generative-ai-survey
- visible_text.build_value: LuaLaTeX / jlreq / LuaTeX-ja
- visible_text.strapline: 一次情報・論文・OSS・X上の技術反応を分離し、検証可能なEvidence chainとして編成する
- visible_text.date_history_prefix: Thematic history / as of 
- visible_text.date_boundary_prefix: As-of boundary: 
- visible_text.note_supporting_url_label: 関連URL:

## 表紙 — 効率化の設計地図 — 計算・記憶・復号・精度・提供・生成回避
denseな拡大から条件付きの実行へ至る2026年時点の技術サーベイ。9つの主題を、原典の条件と限界つきで読み解く。
- 計算と記憶のボトルネック
- 条件付き計算と注意設計
- 復号・精度・提供・計測

## はじめに: 本号の読み方
大規模言語モデルの効率化は、計算量を一律に減らす物差しではなく、どの資源をどの局面で節約するかの設計判断の集まりである。本号は、学習と推論のボトルネック、条件付き計算、注意とKV記憶、復号とテスト時計算、精度とローカル実行、サービングと振り分け、生成を避ける特化、そして2026年型旗艦と計測方法を9つの主題に分けて整理する。

- 対象時点は2026年9月21日16時10分UTCであり、原典の公開日・配信日・参照日を各技術ノートに記す。Jevについては2026年9月20日と9月21日の保存版を歴史的な提供版として扱い、後日の版ずれを過去へ投影しない。
- 主張は論文・報告・モデルカード・リポジトリ・提供者文書の記述範囲に限定し、要旨・節・告知・身元情報のどこまでを確認したかを各主題の境界と技術ノートに記す。提供者側の速度・価格・精度の主張は独立検証のない報告として切り分ける。
- 4系列の横断比較は定性・非順位づけであり、条件の異なる数値を点数化して勝敗を決めない。係数表、図ごとの数値、評価スキャフォールド設定、ハーネスや版の結びつけなど未確認の項目は、確認済みの主張に読み替えない。

## パッケージ 1: 詰まりの場所を見分ける物差し
- package_id: `p1-bottleneck`
- drafting_order: 1
- kicker: THEMATIC LINEAGE 1/9 — bottleneck
- deck: 学習の規模法則と計算資源の配分、生成時の前処理と復号の分離が中心。小さな工夫を全体の高速化と呼ばないための分け方を示す。
- deck_discovery_ids: EFF-D001, EFF-D002, EFF-D003

### Theme at a glance（theme_at_a_glance）
| label | text | discovery_ids |
| --- | --- | --- |
| 学習側の物差し | 損失がモデル規模・データ・計算量にどう応えるかという規模法則と、モデルと学習トークンの配分を分けて見る。要旨段階の整理として扱い、係数や等計算量曲線の細部は使わない。 | EFF-D001, EFF-D002 |
| 推論側の物差し | 生成は前処理と復号で性格が異なる。反復的な順序づけと位相の分離を軸に、計算・記憶帯域・通信・遅延・スループットを別々に測る。 | EFF-D003 |
| 費用の分け方 | トークン単価とタスク完了までの総費用、総パラメータと活性パラメータ、KVキャッシュと重みの占有量を混同しない。 | EFF-D001, EFF-D002, EFF-D003 |

### narrative_sections
#### 規模拡大の出発点と配分の見直し
大規模言語モデルの設計では、損失がモデル規模・データ量・計算量に対してべき乗則で下がるという見方が出発点になる。Kaplanらの論文はこの関係を要旨の水準で提示し、高密度モデルを大きくする路線の基準線を作った。後年のChinchillaの研究は、同程度の計算予算でもモデル規模と学習トークン数をほぼ均等に伸ばす方が効率がよいと論じ、従来の大型モデルは学習不足だったと見直した。ここで示された「およそ20トークン毎パラメータ」という目安は論文の見出しの処方であり、普遍の定数ではない。

- discovery_ids: EFF-D001, EFF-D002

この見直しは、単にパラメータを増やすのではなく、限られた計算予算を学習データとモデル容量のどちらへ配分するかという問いを前景化した。同じ計算量で得られる損失を比べる際は、モデル規模だけでなく学習トークン数とデータの質を見る必要がある。係数表や等計算量曲線の全体は本稿では確認しておらず、ここでの整理は要旨段階の主張に限る。

- discovery_ids: EFF-D001, EFF-D002

#### 生成の二相を分ける
推論側では、要求をまとめて最後まで処理する方式から、要求ごとに処理を差し替える反復的な順序づけへの転換が大きい。Orcaは生成モデル向けの分散サービングで、反復レベルの連続的なスケジューリングを導入し、前処理フェーズと復号フェーズのスケジューリングを分ける枠組みを示した。その後のvLLMやSGLangのスケジューラ設計へつながる系譜として位置づけられているが、手順の詳細やスループットの数値は本稿では確認しておらず、数値的な高速化としては引用しない。

- discovery_ids: EFF-D003

効率を議論する前に、どの資源が詰まっているのかを見分ける必要がある。学習と推論、前処理と復号、計算律速と記憶帯域・通信律速、遅延とスループット、計算量と記憶移動量、総パラメータと活性パラメータ、KVキャッシュと重みの占有量、エネルギーと利用率、トークン単価とタスク完了費用は、それぞれ別の物差しで測る。小さな工夫を一律に全体の高速化と呼ばないための共通言語がここにある。

- discovery_ids: EFF-D001, EFF-D002, EFF-D003

### Transition timeline（timeline）
| label | text | discovery_ids |
| --- | --- | --- |
| 2020年 | 規模法則の基準線が提示され、モデル規模・データ・計算量に対する損失のべき乗則が要旨水準で整理される。 | EFF-D001 |
| 2022年 | 計算最適な学習配分の見直しが入り、モデルと学習トークンをほぼ均等に伸ばす処方が示される。 | EFF-D002 |
| 2022年 | 生成サービングで反復的な順序づけと前処理・復号の分離が提示される。 | EFF-D003 |

### 詰まりの見取り図（synthesis）
本節は、学習側の規模と配分、推論側の前処理と復号の分離、そして資源ごとの物差しを分けて置く。損失のべき乗則と配分の見直しは、モデル容量とデータ量の選択を扱う。Orcaの反復的な順序づけは、生成の待ち時間とスループットを別の構造で捉える。この三つを混ぜると、ある工夫がどの資源を減らしたのかが見えなくなる。

- discovery_ids: EFF-D001, EFF-D002, EFF-D003

条件として、Kaplanの係数表と実験条件、Chinchillaの等計算量曲線とアブレーション、Orcaのスケジューリング詳細と速度表は確認していない。比率や目安は論文の見出しであり、普遍の定数や実測の高速化として扱わない。

- discovery_ids: EFF-D001, EFF-D002, EFF-D003

### Claim boundary（reader_claim_boundary）
本節の記述は要旨・告知段階の整理に限定される。規模法則の係数表や実験条件、等計算量曲線の全体、スケジューリング手順やスループットの数値は確認していない。約20トークン毎パラメータは論文の見出しの処方であり、普遍の定数ではない。

- discovery_ids: EFF-D001, EFF-D002, EFF-D003

### Source-backed Technical Notes（technical_notes）
#### Scaling Laws for Neural Language Models (Kaplan et al., 2020)
- discovery_id: `EFF-D001`
- Chronology: 2020年1月23日 公開（参照記録: 2026年9月22日）
- Technical points:
  - モデル規模・データ量・計算量に対して損失がべき乗則で下がる関係を、高密度モデルのスケーリング法則として提示した。
  - 規模拡大だけでは推論時に生じるボトルネック費用を解消しないという問題意識を示した（本稿の整理）。
- Limitation / attribution: 係数表や実験条件の本文は確認しておらず、要旨水準の整理に限る。
- Primary URL: [https://arxiv.org/abs/2001.08361](https://arxiv.org/abs/2001.08361)

#### Training Compute-Optimal Large Language Models / Chinchilla (Hoffmann et al., 2022)
- discovery_id: `EFF-D002`
- Chronology: 2022年3月29日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 従来の大型モデルは学習不足であり、計算予算に対してモデル規模と学習トークン数をほぼ均等に伸ばす方が効率がよいと見直した。
  - モデルと学習トークンの配分目安として、およそ20トークン毎パラメータという見出しを示した。
- Limitation / attribution: 等計算量曲線やアブレーション表の全体は確認しておらず、比率は論文の処方であって普遍の定数ではない。
- Primary URL: [https://arxiv.org/abs/2203.15556](https://arxiv.org/abs/2203.15556)

#### Orca: A Distributed Serving System for Transformer Generative Models (OSDI'22)
- discovery_id: `EFF-D003`
- Chronology: 2022年7月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 生成モデル向けの分散サービングで、要求をまとめて最後まで処理する方式に代えて、反復レベルの連続的な順序づけを導入した。
  - 前処理フェーズと復号フェーズでスケジューリングを分け、生成の局面ごとに処理を制御する枠組みを示した。
- Limitation / attribution: スケジューリング手順の詳細とスループット数値は確認しておらず、数値的な高速化としては引用しない。
- Primary URL: [https://www.usenix.org/conference/osdi22/presentation/yu](https://www.usenix.org/conference/osdi22/presentation/yu)

## パッケージ 2: 学びを安くし適応を軽くする
- package_id: `p2-scaling-adaptation`
- drafting_order: 2
- kicker: THEMATIC LINEAGE 2/9 — adaptation
- deck: 低精度の型と大規模な混合精度学習、直交化による更新、蒸留と低ランク適応、分散の並列化、重複除去と混合比調整が中心。量を増やさずに学びを整える方向を示す。
- deck_discovery_ids: EFF-D005, EFF-D006, EFF-D007, EFF-D067, EFF-D068, EFF-D101, EFF-D138, EFF-D139

### Theme at a glance（theme_at_a_glance）
| label | text | discovery_ids |
| --- | --- | --- |
| 低精度の型と学習 | 8ビット浮動小数の型の定義と、大規模混合専門家モデルでの混合精度学習、細粒度の行列積カーネル、複数トークン予測の補助目的を並べる。 | EFF-D005, EFF-D006, EFF-D065, EFF-D038 |
| 更新とデータ配分 | 直交化による更新、繰り返し文の除去、代理モデルによる混合比の調整、系列ハイブリッドの告知を、それぞれ別の効率化として扱う。 | EFF-D007, EFF-D138, EFF-D139, EFF-D009 |
| 蒸留と適応 | 柔らかい教師信号による蒸留、重みを凍らせた低ランク適応、強化学習で育てた推論を小さなモデルへ写す流れを置く。 | EFF-D067, EFF-D068, EFF-D069 |
| 分散と記憶 | テンソル・管路・完全分散の並列、CPU退避、活性チェックポインティング、系列方向の分散と環状注意を、載せるための工夫と記憶の交換として読む。 | EFF-D101, EFF-D102, EFF-D103, EFF-D104, EFF-D105, EFF-D106, EFF-D107, EFF-D108 |

### narrative_sections
#### 低精度の型と学習目的
8ビット浮動小数（FP8）の型は、後の大規模な混合精度学習の前提になる。FP8の論文はE4M3とE5M2の二つの形式を定義し、混合精度の手法を提示したと記録される。DeepSeek-V3は671B級の混合専門家モデルをFP8混合精度で学習し、細粒度の量子化とDeepGEMM・DeepEPのスタックを支えにしたと報告される。DeepGEMMは細粒度のFP8行列積を実装するカーネルであり、ブロック単位のスケーリングが大規模FP8学習を数値的に成立させる要素として位置づけられる。ただしFP8論文のスケーリング則本文や層別レシピ、DeepGEMMのコードと数値解析は確認しておらず、ここでは型と実装の関係を要旨・記録の水準で整理する。

- discovery_ids: EFF-D005, EFF-D006, EFF-D065

DeepSeek-V3は学習目的にも工夫を入れ、共有の基幹の上に独立した複数の出力頭を置く複数トークン予測を予備学習に使ったと報告される。元になった研究では、複数トークン予測が学習時の追加負荷を抑えつつサンプル効率を高め、規模が大きいほど効果が伸びるという主張と、自己推測復号への応用可能性が示されている。ただし累代・規模別のアブレーションや付録の導出は本稿では確認しておらず、性能の数値を独立に再現したものでもない。

- discovery_ids: EFF-D006, EFF-D038

#### 更新・蒸留・適応
更新規則では、勾配更新にNewton-Schulz法による直交化を施すMuonが、Qwen3.8-Flash-NextやDeepSeek-V4系の報告で学習の安定化と高い学習率の許容に役立つと報告されている。参照実装はコミュニティのリポジトリであり、論文ではないため収束定理をそこに帰属させない。蒸留の出発点には、柔らかくした教師の出力を目標にする知識蒸留があり、品質と容量のトレードオフを枠づけた。低ランク適応では、学習済みの重みを凍結し、小さな低ランク分解行列だけを学習することで、微調整の記憶と保存量を大きく減らす。DeepSeek-R1は大規模な強化学習で推論能力を育て、その推論の型を小さな高密度モデルへ蒸留する流れを示した。いずれも温度実験・順位走査・学習管路の評価表の全体は確認しておらず、仕組みの由来と位置づけに留める。

- discovery_ids: EFF-D007, EFF-D067, EFF-D068, EFF-D069

Qwen系では、Qwen3-Nextの告知がゲート付き差分ネットワークと注意を3対1で混ぜる系列ハイブリッドの方向を掲げ、その後のQwen3.5から3.8へ続く系譜の起点として記録されている。ただし告知本文は取得しておらず、記述は要約と後続のQwen3.8系の報告による裏づけの範囲に限られる。この流れは、学習と推論の両方の効率を同時に狙う設計として、後章の注意機構の議論へ接続する。

- discovery_ids: EFF-D009

#### データ配分と分散並列
学習データの側では、繰り返しの除去と混合比の調整が効率を変える。重複除去の研究は、61語の文が6万回繰り返される例を挙げ、重複を除くことで記憶した文の再生が10分の1になり、同じかより良い精度に少ない学習段階で達し、検証データの4%以上に影響する学習・検証の重なりも減ると報告する。DoReMiは280Mの代理モデルと参照モデルをGroup DRO（分布ロバスト最適化）で学習して領域ごとの混合重みを決め、その重みで30倍大きい8Bモデルを学習すると、基準精度まで2.6倍速く達し、Pile上の少数例学習が6.5ポイント改善したと報告する。いずれも論文の報告範囲であり、重複除去の道具の詳細やGroup DRO（分布ロバスト最適化）の定式・領域重み表の全体は確認していない。

- discovery_ids: EFF-D138, EFF-D139

分散学習の工夫は、計算量自体を減らすより、大きなモデルを装置に載せ、記憶と通信の制約をやり繰りする。Megatron-LMは層内を分けるテンソル並列で8.3Bモデルを512台で学習し、15.1ペタフロップスと76%の拡張効率を報告した。GPipeは層の列を微小バッチに分けて流し、活性の再計算と引き換えに記憶を抑える。ZeROは最適化状態・勾配・パラメータを細断して装置数に応じて学習可能な大きさを伸ばし、ZeRO-OffloadはCPUへデータと計算を退避して単一GPUで13B以上の学習を狙う。活性チェックポインティングは記憶をn層に対して平方根程度に抑える代わりに順伝播を1回余分に行い、FSDPは完全細断データ並列を処理系とメモリ割り当てに合わせて製品化した。系列方向では、DeepSpeed-Ulyssesが列方向に分けて頭部を全対全交換し、Ring Attentionが区画ごとの注意と順伝播を環状に回してKV区画の通信を重ね、学習可能な文脈を装置数倍に伸ばす。いずれも通信や配置の解析・表の全体は確認しておらず、仕組みの説明に留める。

- discovery_ids: EFF-D101, EFF-D102, EFF-D103, EFF-D104, EFF-D105, EFF-D106, EFF-D107, EFF-D108

### Transition timeline（timeline）
| label | text | discovery_ids |
| --- | --- | --- |
| 2015–2016年 | 柔らかい教師信号による蒸留と、活性チェックポインティングによる記憶と計算の交換が提示される。 | EFF-D067, EFF-D105 |
| 2018–2021年 | 管路並列、テンソル並列、ZeRO、CPU退避、低ランク適応、重複除去が相次いで整備される。 | EFF-D102, EFF-D101, EFF-D103, EFF-D104, EFF-D068, EFF-D138 |
| 2022–2024年 | FP8形式の定義、混合比の最適化、強化学習による推論蒸留、複数トークン予測、大規模FP8学習が報告される。 | EFF-D005, EFF-D139, EFF-D069, EFF-D038, EFF-D006 |

### 規模だけを増やさない学習の整え方（synthesis）
低精度の型、更新規則、データの重複除去と混合比、蒸留と低ランク適応、分散並列は、それぞれ別の資源と制約に効く。FP8は演算と数値表現を変え、データ配分は同じ計算予算の使い方を変え、並列化は装置に載せるための分割を変える。これらを一括して「学習の高速化」と呼ぶと、何がどれだけ変わったのかが失われる。

- discovery_ids: EFF-D005, EFF-D006, EFF-D138, EFF-D139, EFF-D101, EFF-D103

条件として、FP8形式とDoReMiの書誌側の正規URLは別資料を指すため、本稿では参照した原典のURLと日付を各技術ノート・出典一覧に示し、書誌側の修正は保留する。低精度の層別レシピ、カーネルの数値解析、Qwen3-Nextの告知本文、蒸留・適応・並列の表や通信解析は確認していない。数値は各論文の報告として扱い、独立した再現や普遍的な短縮率としては扱わない。

- discovery_ids: EFF-D005, EFF-D139, EFF-D009, EFF-D038, EFF-D101

### Claim boundary（reader_claim_boundary）
本節は要旨・節・告知の範囲で、低精度学習、更新、蒸留、適応、データ配分、分散並列の役割を分ける。FP8論文のスケーリング則や層別レシピ、DeepGEMMのコード、DeepSeek-V3の学習基盤と評価表、Qwen3-Nextの告知本文、各並列手法の通信解析や表の全体は確認していない。数値は論文の報告であり、独立再現ではない。

- discovery_ids: EFF-D005, EFF-D006, EFF-D065, EFF-D009, EFF-D101

FP8形式とDoReMiの書誌側の正規URLは別資料を指すため、本稿では参照した原典のURLと日付を各技術ノート・出典一覧に示し、書誌側の修正は保留する。原典の要旨・身元記録の範囲で内容を扱い、URLの誤りを過去の主張に投影しない。

- discovery_ids: EFF-D005, EFF-D139

### Source-backed Technical Notes（technical_notes）
#### FP8 Formats for Deep Learning (Micikevicius et al., 2022)
- discovery_id: `EFF-D005`
- Chronology: 2022年9月12日 公開（参照記録: 2026年9月22日）
- Technical points:
  - FP8の二つの形式E4M3とE5M2を定義し、深層学習向けの混合精度手法を提示した。
  - その形式と手法はDeepSeek V系の学習やMXFP4・MXFP8の配信経路で採用されたものとして記録されている。
- Limitation / attribution: スケーリング則や層別レシピの本文は確認しておらず、要旨・身元記録の範囲に限る。掲載URLは本稿が参照した原典のURLであり、書誌側の正規URLが別資料を指す件は修正を保留している。
- Primary URL: [https://arxiv.org/abs/2209.05433](https://arxiv.org/abs/2209.05433)

#### DeepSeek-V3 Technical Report (2024)
- discovery_id: `EFF-D006`
- Chronology: 2024年12月27日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 671B級の混合専門家モデルをFP8混合精度で学習し、細粒度の量子化とDeepGEMM・DeepEPのスタックを用いたと報告する。
  - 共有基幹に複数の独立出力頭を置く複数トークン予測を、予備学習の目的に導入した。
- Limitation / attribution: 学習基盤や評価表の全体は確認しておらず、ベンチマーク数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2412.19437](https://arxiv.org/abs/2412.19437)

#### Muon optimizer reference implementation (Keller Jordan)
- discovery_id: `EFF-D007`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - 勾配更新にNewton-Schulz法による直交化を施し、その更新則が学習を安定させ高い学習率を許すと報告されている。
  - Qwen3.8-Flash-NextやDeepSeek-V4系の報告が、この更新則を参照している。
- Limitation / attribution: 参照実装はコミュニティのリポジトリで論文ではなく、コードや実験記録は監査していない。収束定理はこの記録に帰属させない。
- Primary URL: [https://github.com/KellerJordan/Muon](https://github.com/KellerJordan/Muon)

#### Distilling the Knowledge in a Neural Network (Hinton et al., 2015)
- discovery_id: `EFF-D067`
- Chronology: 2015年3月9日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 柔らかくした教師の出力を目標とする知識蒸留を導入した。
  - 蒸留をモデルの品質と容量のトレードオフとして提示し、小さなモデルへ知識を写す枠組みを与えた。
- Limitation / attribution: 温度実験の本文は確認しておらず、後続の蒸留評価をこの記録だけで代表させない。
- Primary URL: [https://arxiv.org/abs/1503.02531](https://arxiv.org/abs/1503.02531)

#### LoRA: Low-Rank Adaptation of Large Language Models (Hu et al., 2021)
- discovery_id: `EFF-D068`
- Chronology: 2021年6月17日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 学習済みの重みを凍結し、低ランク分解の小さな学習可能行列だけを加える適応法を提示した。
  - 微調整の記憶と保存量を桁単位で減らし、微調整の効率を事前学習（pretraining）や推論の効率と区別して扱う枠を作った。
- Limitation / attribution: 順位走査の表の全体は確認しておらず、他の微調整手法との普遍的な優劣は主張しない。
- Primary URL: [https://arxiv.org/abs/2106.09685](https://arxiv.org/abs/2106.09685)

#### Megatron-LM: Training Multi-Billion Parameter Language Models Using Model Parallelism (Shoeybi et al., 2019)
- discovery_id: `EFF-D101`
- Chronology: 2019年8月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 層内を分けるテンソル並列を最小限の通信操作で導入した。
  - 8.3Bモデルを512台のGPUで学習し、15.1ペタフロップスと76%の拡張効率を報告した。
- Limitation / attribution: 通信操作の設計や実験条件の本文は確認しておらず、数値は論文の報告である。
- Primary URL: [https://arxiv.org/abs/1909.08053](https://arxiv.org/abs/1909.08053)

#### Deduplicating Training Data Makes Language Models Better (Lee et al., 2021)
- discovery_id: `EFF-D138`
- Chronology: 2021年7月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 学習データの重複を除くと、61語の文が6万回繰り返される例では記憶した文の再生が10分の1になり、同じかより良い精度に少ない段階で達すると報告した。
  - 重複除去により学習と検証の重なりも減り、検証データの4%以上に影響する重なりが抑えられると報告した。
- Limitation / attribution: 重複除去道具の解析の全体は確認しておらず、数値は論文の報告に限る。
- Primary URL: [https://arxiv.org/abs/2107.06499](https://arxiv.org/abs/2107.06499)

#### DoReMi: Optimizing Data Mixtures Speeds Up Language Model Pretraining (Xie et al., 2023)
- discovery_id: `EFF-D139`
- Chronology: 2023年5月17日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 280Mの代理モデルと参照モデルをGroup DRO（分布ロバスト最適化）で学習し、下流課題の知識なしに領域ごとの混合重みを決める方法を提案した。
  - その重みで30倍大きい8Bモデルを学習すると基準精度まで2.6倍速く達し、Pileの少数例学習が6.5ポイント改善したと報告した。
- Limitation / attribution: Group DRO（分布ロバスト最適化）の定式や領域重み表の全体は確認しておらず、要旨・身元記録の範囲に限る。掲載URLは本稿が参照した原典のURLであり、書誌側の正規URLが別資料を指す件は修正を保留している。
- Primary URL: [https://arxiv.org/abs/2305.10429](https://arxiv.org/abs/2305.10429)

#### DeepGEMM (DeepSeek FP8 GEMM library)
- discovery_id: `EFF-D065`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - 細粒度のFP8行列積を実装し、DeepSeek-V3のFP8学習のカーネル側を担う。
  - ブロック単位のFP8スケーリングをカーネルで扱うことが、大規模FP8学習を数値的に成立させる要素になる（本稿の整理）。
- Limitation / attribution: カーネルコードや数値解析は確認しておらず、性能や精度の独立検証はない。
- Primary URL: [https://github.com/deepseek-ai/DeepGEMM](https://github.com/deepseek-ai/DeepGEMM)

#### Better & Faster Large Language Models via Multi-token Prediction (Gloeckle et al., 2024)
- discovery_id: `EFF-D038`
- Chronology: 2024年4月18日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 共有の基幹に独立した複数の出力頭を置く複数トークン予測を補助目的として提案し、規模が大きいほどサンプル効率の改善が伸びると報告した。
  - 自己推測復号への応用と情報理論的な分析を節と付録で示し、2026年型旗艦の復号再利用へつながる経路を準備した。
- Limitation / attribution: 累代・規模別のアブレーションと付録の導出は構造の範囲で、本文の数値は独立確認していない。
- Primary URL: [https://arxiv.org/abs/2404.19737](https://arxiv.org/abs/2404.19737)

#### Qwen3-Next: Towards Ultimate Training & Inference Efficiency (Qwen blog)
- discovery_id: `EFF-D009`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - ゲート付き差分ネットワークと注意を3対1で混ぜる系列ハイブリッドの方向を告知した。
  - 告知ではこのハイブリッドを、学習と推論の両面の効率化に向けた設計方向として掲げている（告知本文の範囲）。
- Limitation / attribution: 告知本文は取得しておらず、要約と後続報告による裏づけの範囲に限る。
- Primary URL: [https://qwen.ai/blog?from=research.latest-advancements-list&id=4074cca80393150c248e508aa62983f9cb7d27cd](https://qwen.ai/blog?from=research.latest-advancements-list&id=4074cca80393150c248e508aa62983f9cb7d27cd)

#### DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning (2025)
- discovery_id: `EFF-D069`
- Chronology: 2025年1月22日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 大規模な強化学習によって推論能力を育てる手法を示した。
  - 獲得した推論の型を小さな高密度学生モデルへ蒸留するR1-Distill系を示した。
- Limitation / attribution: 強化学習の管路と蒸留評価表の全体は確認しておらず、現在の蒸留利用をこの記録だけで代表させない。
- Primary URL: [https://arxiv.org/abs/2501.12948](https://arxiv.org/abs/2501.12948)

#### GPipe: Efficient Training of Giant Neural Networks using Pipeline Parallelism (Huang et al., 2018)
- discovery_id: `EFF-D102`
- Chronology: 2018年11月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 層の列を複数の加速器に分け、微小バッチに分けて流す管路並列を提案した。
  - ほぼ線形の速度向上と活性再計算による記憶削減を報告し、管路の泡と記憶削減のトレードオフを示した。
- Limitation / attribution: 分割アルゴリズムの本文は確認しておらず、通信やスケジューリングの詳細は扱わない。
- Primary URL: [https://arxiv.org/abs/1811.06965](https://arxiv.org/abs/1811.06965)

#### ZeRO: Memory Optimizations Toward Training Trillion Parameter Models (Rajbhandari et al., 2019)
- discovery_id: `EFF-D103`
- Chronology: 2019年10月 公開（参照記録: 2026年9月22日）
- Technical points:
  - データ並列とモデル並列に残る記憶の冗長性を、最適化状態・勾配・パラメータの細断で取り除いた。
  - 装置数に応じて学習可能なモデル規模を伸ばし、本稿の系譜整理ではFSDPへ続く完全細断データ並列の土台として扱う。
- Limitation / attribution: 通信量の解析の全体は確認しておらず、実装や性能の独立確認はない。
- Primary URL: [https://arxiv.org/abs/1910.02054](https://arxiv.org/abs/1910.02054)

#### ZeRO-Offload: Democratizing Billion-Scale Model Training (Ren et al., 2021)
- discovery_id: `EFF-D104`
- Chronology: 2021年1月 公開（参照記録: 2026年9月22日）
- Technical points:
  - データと計算をCPUへ退避し、データ移動を抑えることで、単一GPUで13B以上のモデルを学習する構成を示した。
  - V100で10Bモデルを学習した際に毎GPU40テラフロップスを報告した。
- Limitation / attribution: スケジューリング設計の本文は確認しておらず、数値は論文の報告に限る。
- Primary URL: [https://arxiv.org/abs/2101.06840](https://arxiv.org/abs/2101.06840)

#### Training Deep Nets with Sublinear Memory Cost (Chen et al., 2016)
- discovery_id: `EFF-D105`
- Chronology: 2016年4月 公開（参照記録: 2026年9月22日）
- Technical points:
  - n層のネットワークで活性の保存を平方根程度に抑えるため、グラフ解析とその場での共有を用いる方法を示した。
  - 記憶削減の代わりにバッチ当たり順伝播を1回余分に行う計算交換を明示し、活性チェックポインティングを単純な節約として読まない枠を与えた。
- Limitation / attribution: グラフ解析アルゴリズムの本文は確認しておらず、一般的な削減率は主張しない。
- Primary URL: [https://arxiv.org/abs/1604.06174](https://arxiv.org/abs/1604.06174)

#### PyTorch FSDP: Experiences on Scaling Fully Sharded Data Parallel (Zhao et al., 2023)
- discovery_id: `EFF-D106`
- Chronology: 2023年4月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 完全細断データ並列を、処理系の振り分けとCUDAのキャッシュ割り当てに合わせて製品化した。
  - 既存実装への変更を抑えて大規模学習を扱えるよう共同設計した。
- Limitation / attribution: 共同設計の詳細は確認しておらず、実装の性能や他手法との比較は扱わない。
- Primary URL: [https://arxiv.org/abs/2304.11277](https://arxiv.org/abs/2304.11277)

#### DeepSpeed-Ulysses: System Optimizations for Enabling Training of Extreme Long Sequence Transformer Models (Jacobs et al., 2023)
- discovery_id: `EFF-D107`
- Chronology: 2023年9月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 系列の次元に沿って分割し、頭部を全対全で交換する系列並列を提案した。
  - バッチ・テンソル・管路並列が届かない極端に長い系列の学習を可能にする。
- Limitation / attribution: 通信効率の解析の全体は確認しておらず、本文の数値は独立確認していない。
- Primary URL: [https://arxiv.org/abs/2309.14509](https://arxiv.org/abs/2309.14509)

#### Ring Attention with Blockwise Transformers for Near-Infinite Context (Liu et al., 2023)
- discovery_id: `EFF-D108`
- Chronology: 2023年10月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 区画ごとの注意と順伝播を装置の環状配置で分散する。
  - KV区画の通信を計算と重ねることで、学習可能な文脈を装置数倍に伸ばす。
- Limitation / attribution: 重なり解析の全体は確認しておらず、実装や性能の独立確認はない。
- Primary URL: [https://arxiv.org/abs/2310.01889](https://arxiv.org/abs/2310.01889)

## パッケージ 3: 必要な部分だけ計算する
- package_id: `p3-moe`
- drafting_order: 3
- kicker: THEMATIC LINEAGE 3/9 — moe
- deck: まばらな扉付きの仕組みの出発点から、専門家並列と細粒度の共有専門家、通信の支え、深さ方向の条件づけまで。全体を動かさずに要所を動かす考えを示す。
- deck_discovery_ids: EFF-D010, EFF-D011, EFF-D014, EFF-D064, EFF-D115

### Theme at a glance（theme_at_a_glance）
| label | text | discovery_ids |
| --- | --- | --- |
| 疎なゲートの出発点 | 上位の専門家だけを選ぶ学習と負荷を均す損失、専門家並列と容量係数、上位1件選択への単純化を分けて読む。 | EFF-D010, EFF-D011, EFF-D012 |
| 細粒度・共有・現行系譜 | 開放重みの混合専門家、細粒度と共有専門家、潜在注意との結合、Qwen系の幅、V4系の報告とカードを、系譜と報告範囲つきで置く。 | EFF-D013, EFF-D014, EFF-D015, EFF-D016, EFF-D017, EFF-D124 |
| 通信・計算・深さ方向 | 専門家並列の送受信、異種CPU/GPU配置、専門家がトークンを選ぶ方式、区画疎行列カーネル、層ごとの参加上限と早期終了を並べる。 | EFF-D064, EFF-D051, EFF-D133, EFF-D134, EFF-D115, EFF-D116 |

### narrative_sections
#### 条件付き計算の系譜
混合専門家の出発点は、トークンごとに一部の専門家だけを選ぶまばらなゲートと、負荷を均す補助損失にある。Shazeerらは学習される上位1件・上位k件のゲートを導入し、パラメータ容量とトークン当たり計算量を分離した。GShardは専門家並列と細断された送受信で単一装置の記憶を超えて拡張し、トークン溢れを扱う容量係数の仕組みを持ち込んだ。Switch Transformerは上位1件の選択に単純化して通信と振り分けを簡素化する代わりに、ゲートの表現力を絞る選択を示した。いずれもゲート式や学習表の全体は確認しておらず、仕組みの整理に留める。

- discovery_ids: EFF-D010, EFF-D011, EFF-D012

その後の展開では、開放重みのMixtralが8つの専門家から上位2件を選び、トークン当たりおよそ13Bを活性化する構成を示した。DeepSeekMoEは専門家を細粒度の特化家と共通知識を担う共有専門家に分け、装置数を制限した経路で通信を抑える。DeepSeek-V2はこの細粒度・共有の設計に多頭潜在注意を組み合わせ、236B総パラメータ・21B活性パラメータとし、KV圧縮と疎な計算を同時に掲げた。Qwen3の報告は高密度と混合専門家を含む0.6Bから235B級の幅を示し、Qwen3-Next以降の効率重視のハイブリッドへ連続する系譜として読まれる。V4-Flashのモデルカードは284B総・13B活性の混合専門家に圧縮注意とハイブリッド注意、多様体制約付き超接続、FP4専門家とFP8の混合精度を記すが、カード本文は取得しておらず、記述は要旨と報告の補強に限る。DeepSeek-V4の技術報告はMoEと複数トークン予測の継承、多様体制約付き超接続、圧縮・疎な注意のハイブリッド、直交化更新、細粒度の専門家並列を節の構造として記すが、節ごとの定式と評価表は確認していない。

- discovery_ids: EFF-D013, EFF-D014, EFF-D015, EFF-D016, EFF-D017, EFF-D124

#### 計算・通信・深さの条件付け
専門家の選択を支えるのは、通信と計算カーネルの両面である。DeepEPは学習と推論のための専門家並列の送受信ライブラリとして、DeepSeek規模の振り分けと統合を担う。MegaBlocksは混合専門家をブロック疎行列として定式化し、専用のGPUカーネルでトークンを落とさず処理し、比較対象に対して40%の学習短縮や2.4倍の速度を報告する。両者は通信と計算の相補的な要素として読めるが、ライブラリのコードやベンチマーク数値は確認していない。

- discovery_ids: EFF-D064, EFF-D134

ルーティングの対象を変える発想もある。Expert Choiceはトークンが専門家を選ぶのではなく、専門家が上位k件のトークンを選ぶ方式で、各専門家の容量を固定しつつトークンごとの専門家数を可変にする。Mixture-of-Depthsは層ごとに参加するトークン数を上位k件で絞り、静的な計算グラフのまま系列方向と深さ方向に計算量を不均等配分する。これは専門家選択とは別の軸であり、名前の近さだけで混同しない。LayerSkipは層の脱落と早期終了損失で早い層の終了精度を高め、早い層の草案を残りの層で検証する自己推測復号につなげる。異種配置では、KTransformersがCPUとGPUに専門家を置き分けてオフロードし、総パラメータが大きく活性の小さい混合専門家の重み記憶問題に対応する。これらも容量配分・脱落スケジュール・詳細表の全体は確認しておらず、仕組みの水準に留める。

- discovery_ids: EFF-D133, EFF-D115, EFF-D116, EFF-D051

### Transition timeline（timeline）
| label | text | discovery_ids |
| --- | --- | --- |
| 2017–2021年 | まばらなゲート、専門家並列と容量係数、上位1件選択への単純化が提示される。 | EFF-D010, EFF-D011, EFF-D012 |
| 2022年 | 専門家がトークンを選ぶ方式と、区画疎行列による混合専門家の計算カーネルが示される。 | EFF-D133, EFF-D134 |
| 2024年 | 細粒度・共有専門家、開放重み混合専門家、潜在注意との結合、深さ方向の条件付け、層脱落が並ぶ。 | EFF-D014, EFF-D013, EFF-D015, EFF-D115, EFF-D116 |
| 2026年 | V4系のモデルカードと技術報告が、注意・精度・更新・並列を含む構成を記述する。 | EFF-D017, EFF-D124 |

### 必要な部分だけ動かす工夫の読み分け（synthesis）
混合専門家、深さ方向の参加制限、早期終了、異種配置は、いずれも全体を動かさずに要所だけを動かす発想だが、選ぶ対象と支払うコストが違う。専門家選択はパラメータ容量とトークン当たり計算を分け、深さ方向の制限は計算グラフを保ったまま層ごとの参加を変え、早期終了は層を飛ばし、異種配置は重みの置き場所を変える。総パラメータ、活性パラメータ、記憶占有、通信量、振り分けの負荷を分けて見る必要がある。

- discovery_ids: EFF-D010, EFF-D014, EFF-D115, EFF-D116, EFF-D051

条件として、専門家ごとの微小評価や粒度走査、ゲート式、潜在注意の定式と評価表、通信カーネルの速度表、容量配分や脱落スケジュールの全体は確認していない。V4-Flashのカード本文は取得しておらず、V4報告も節の構造と要旨の範囲に留まる。本版で扱わない他系統の機構は対象外であり、数値の比較は行わない。

- discovery_ids: EFF-D014, EFF-D015, EFF-D017, EFF-D124

### Claim boundary（reader_claim_boundary）
本節の記述は要旨・節・カードの範囲に限定される。ゲート式、粒度走査やアブレーション、潜在注意の定式と評価表、通信カーネルや速度表、容量配分・脱落スケジュールの全体は確認していない。モデルカードの本文が未取得の項目は要約と他報告による補強に留める。

- discovery_ids: EFF-D010, EFF-D014, EFF-D017, EFF-D124, EFF-D051

### Source-backed Technical Notes（technical_notes）
#### Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer (Shazeer et al., 2017)
- discovery_id: `EFF-D010`
- Chronology: 2017年1月23日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 学習される上位1件・上位k件のまばらなゲートと、負荷を均す補助損失を導入し、パラメータ容量とトークン当たり計算量を分離した。
  - このゲートと負荷均衡の定式が、GShardやSwitchをはじめとする後続の上位k経路の仕組みの祖先になった。
- Limitation / attribution: ゲート式やLSTM実験表の全体は確認しておらず、仕組みの整理に留める。
- Primary URL: [https://arxiv.org/abs/1701.06538](https://arxiv.org/abs/1701.06538)

#### GShard: Scaling Giant Models with Conditional Computation and Automatic Sharding (Lepikhin et al., 2020)
- discovery_id: `EFF-D011`
- Chronology: 2020年6月30日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 専門家並列と細断された送受信で、単一装置の記憶を超えて混合専門家を拡張し、トークン溢れを扱う容量係数の仕組みを持ち込んだ。
  - 著者らは、自動細断がまばらな拡張をコンパイラで扱えるようにし、その後の大規模混合専門家学習の前提になると述べる。
- Limitation / attribution: 細断注釈や翻訳ベンチマーク表の全体は確認しておらず、数値は扱わない。
- Primary URL: [https://arxiv.org/abs/2006.16668](https://arxiv.org/abs/2006.16668)

#### DeepSeekMoE: Towards the Ultimate Specialist Lexicon (DeepSeek-AI, 2024)
- discovery_id: `EFF-D014`
- Chronology: 2024年1月11日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 専門家を細粒度の特化家と、共通の知識を担う共有専門家に分ける設計を提案した。
  - 装置数を制限した経路で通信を抑え、本稿の系譜整理ではこの設計をDeepSeek-V2・V3からV4系へ引き継がれた機構として扱う。
- Limitation / attribution: 専門家粒度の走査を含むアブレーション表の全体は確認しておらず、数値は扱わない。
- Primary URL: [https://arxiv.org/abs/2401.06066](https://arxiv.org/abs/2401.06066)

#### DeepEP (DeepSeek expert-parallel communication library)
- discovery_id: `EFF-D064`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - 学習と推論のための専門家並列の送受信ライブラリとして、DeepSeek規模の振り分けと統合を担う。
  - 本稿の整理では、計算側のMegaBlocksに対する通信側のライブラリとして対比する。
- Limitation / attribution: ライブラリのコードとベンチマーク数値は確認しておらず、性能を独立に確認したものではない。
- Primary URL: [https://github.com/deepseek-ai/DeepEP](https://github.com/deepseek-ai/DeepEP)

#### Mixture-of-Depths: Dynamically allocating compute in transformer-based language models (Raposo et al., 2024)
- discovery_id: `EFF-D115`
- Chronology: 2024年4月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 層ごとに参加するトークン数を上位k件の経路で上限づけ、静的な計算グラフのまま系列方向と深さ方向に計算量を不均等配分する方法を提案した。
  - 経路の対象が専門家選択ではなく深さ方向の参加である点で、混合専門家とは別の条件付き計算として区別される。
- Limitation / attribution: 容量配分の分析の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2404.02258](https://arxiv.org/abs/2404.02258)

#### Switch Transformers: Scaling to Trillion Parameter Models (Fedus et al., 2021)
- discovery_id: `EFF-D012`
- Chronology: 2021年1月11日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 混合専門家の経路を上位1件の専門家選択に単純化し、負荷均衡損失と組み合わせた。
  - ルーティングの表現力を絞る代わりに、通信と振り分けを簡素にする設計を示した。
- Limitation / attribution: 拡張曲線や多言語表の全体は確認しておらず、性能の数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2101.03961](https://arxiv.org/abs/2101.03961)

#### Mixtral of Experts (Jiang et al., 2024)
- discovery_id: `EFF-D013`
- Chronology: 2024年1月8日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 8つの専門家から上位2件を選ぶ開放重みの混合専門家で、大規模閉鎖研究室の外でも競争力のあるまばらな活性化の品質を示した。
  - トークン当たりおよそ13Bのパラメータを活性化する構成を採り、専門家の常駐・オフロード・経路の費用をコミュニティで議論する契機になった。
- Limitation / attribution: 経路分析やベンチマーク表の全体は確認しておらず、活性パラメータの数は確立された水準の記述に限る。
- Primary URL: [https://arxiv.org/abs/2401.04088](https://arxiv.org/abs/2401.04088)

#### DeepSeek-V2: A Strong, Economical, and Efficient Mixture-of-Experts Language Model (2024)
- discovery_id: `EFF-D015`
- Chronology: 2024年5月7日 公開（参照記録: 2026年9月22日）
- Technical points:
  - DeepSeekMoEと多頭潜在注意を組み合わせ、236B総パラメータ・21B活性パラメータの混合専門家モデルを提示した。
  - KV圧縮とまばらな計算を同時に第一級の主張とし、MLAがDeepSeek系のKV設計へ入る分岐点になった。
- Limitation / attribution: MLAの定式やベンチマーク表の全体は確認しておらず、性能数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2405.04434](https://arxiv.org/abs/2405.04434)

#### Qwen3 Technical Report (Qwen Team, 2025)
- discovery_id: `EFF-D016`
- Chronology: 2025年5月14日 公開（参照記録: 2026年9月22日）
- Technical points:
  - Qwen3の報告は高密度と混合専門家を含む0.6Bから235B級のモデル群の幅を記録する。
  - 本稿の系譜整理では、この幅が効率重視のQwen3-Next以降のハイブリッドへ続く前段として置かれる。
- Limitation / attribution: モデル群のベンチマーク表の全体は確認しておらず、個別モデルの数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2505.09388](https://arxiv.org/abs/2505.09388)

#### DeepSeek-V4-Flash model card (Hugging Face)
- discovery_id: `EFF-D017`
- Chronology: 2026年4月23日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 284B総・13B活性の混合専門家チェックポイントに、圧縮注意とハイブリッド注意、多様体制約付きの超接続を記す。
  - FP4専門家とFP8の混合精度を採用する構成として記録される。
- Limitation / attribution: モデルカードの本文は取得しておらず、記述は要旨とV4報告による補強の範囲に限る。精度の変種や各ミラーの許諾文字列は版の結びつけが未確認で、確定値として引用しない。
- Primary URL: [https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash](https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash)

#### KTransformers (heterogeneous CPU/GPU MoE execution)
- discovery_id: `EFF-D051`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - 混合専門家をCPUとGPUに異種配置し、専門家をオフロードする。
  - 総パラメータが大きく活性の小さいモデルの重み記憶問題を扱う。本稿では重み容量と活性計算を分ける配置として整理する。
- Limitation / attribution: リポジトリは取得しておらず、仕組みの記述の水準に留める。
- Primary URL: [https://github.com/kvcache-ai/ktransformers](https://github.com/kvcache-ai/ktransformers)

#### Mixture-of-Experts with Expert Choice Routing (Zhou et al., 2022)
- discovery_id: `EFF-D133`
- Chronology: 2022年2月 公開（参照記録: 2026年9月22日）
- Technical points:
  - トークンが専門家を選ぶのではなく、専門家が上位k件のトークンを選ぶ方式を提案する。
  - 各専門家の容量を固定しつつ、トークンごとの専門家数を可変にする。
- Limitation / attribution: 学習短縮の分析の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2202.09368](https://arxiv.org/abs/2202.09368)

#### MegaBlocks: Efficient Sparse Training with Mixture-of-Experts (Gale et al., 2022)
- discovery_id: `EFF-D134`
- Chronology: 2022年11月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 混合専門家をブロック疎行列として定式化し、専用のGPUカーネルでトークンを落とさず処理する。
  - 比較対象に対して40%の学習短縮と、Megatron-LMの密な実装に対して2.4倍の速度を報告した。
- Limitation / attribution: カーネル設計や速度表の全体は確認しておらず、数値は独立確認していない。
- Primary URL: [https://arxiv.org/abs/2211.15841](https://arxiv.org/abs/2211.15841)

#### LayerSkip: Enabling Early Exit Inference and Self-Speculative Decoding (Elhoushi et al., 2024)
- discovery_id: `EFF-D116`
- Chronology: 2024年4月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 層の脱落と早期終了損失で学習し、早い層が精度よく終了できるようにしたうえで、早い層の草案を残りの層で検証する自己推測復号を行う。
  - 別の草案モデルを要さずに条件付き深さと復号加速を結ぶ点で、二つの系統を橋渡しする。
- Limitation / attribution: 脱落スケジューリングや速度表の全体は確認しておらず、数値は独立確認していない。
- Primary URL: [https://arxiv.org/abs/2404.16710](https://arxiv.org/abs/2404.16710)

#### DeepSeek-V4 technical report (2026)
- discovery_id: `EFF-D124`
- Chronology: 2026年4月26日 公開（参照記録: 2026年9月22日）
- Technical points:
  - V3からMoEと複数トークン予測を継承しつつ、多様体制約付き超接続、圧縮と疎な注意のハイブリッド、直交化更新、細粒度の専門家並列を記す。
  - 1.6T総・49B活性のProと284B総・13B活性のFlashを32T超のトークンで学習し、Pro-Maxや100万文脈での計算・KV削減を報告する節構成を持つ。
- Limitation / attribution: 節ごとの定式と評価表は未確認であり、数値は要旨・節の報告として扱う。
- Primary URL: [https://arxiv.org/abs/2606.19348](https://arxiv.org/abs/2606.19348)

## パッケージ 4: 注意と記憶を分け持つ
- package_id: `p4-attention-engram`
- drafting_order: 4
- kicker: THEMATIC LINEAGE 4/9 — engram
- deck: 新型の注意と疎な注意、層をまたぐ共有、条件付き記憶の試みが中心。正確さを保つ計算と、置き場所を変える工夫を分けて読む。
- deck_discovery_ids: EFF-D008, EFF-D020, EFF-D027, EFF-D123, EFF-D143

### Theme at a glance（theme_at_a_glance）
| label | text | discovery_ids |
| --- | --- | --- |
| 共有と精密計算 | 頭を共有してKVを減らす方式、近似せず読み書きを減らす注意、機種依存の並列・低精度最適化、局所窓と学習型の疎注意を並べる。 | EFF-D018, EFF-D019, EFF-D020, EFF-D021, EFF-D022, EFF-D025, EFF-D026 |
| 系列混合の設計変更 | 選択的状態空間、ゲート付き差分、Qwen系の3対1ハイブリッド、Kimi系の細粒度ゲート付き線形注意を、計算・記憶の置き場所を変える設計として扱う。 | EFF-D023, EFF-D024, EFF-D008, EFF-D027 |
| 疎な注意とKV管理 | DeepSeek系の疎な注意とKV圧縮、GLM系の採用、KVキャッシュの選択・追い出し・オフロード・外部化を、報告条件つきで置く。 | EFF-D123, EFF-D125, EFF-D031, EFF-D128, EFF-D083, EFF-D109, EFF-D110, EFF-D111, EFF-D112, EFF-D114 |
| 条件付き記憶 | Engramの疎な参照による条件付き記憶と、Qwen側のホストn-gram表との関係を、派生の断定を避けて並行・未解決として読む。 | EFF-D143, EFF-D144 |

### narrative_sections
#### KV共有と精密な注意
注意機構のメモリ削減は、鍵と値の頭を共有する方向から始まった。MQAは全クエリ頭で単一の鍵・値頭を共有し、KVキャッシュの占有量を頭数分の1程度に減らすが、品質のコストを伴う。GQAはクエリ頭をグループ化して共有KV頭を参照し、学習済みのMHAチェックポイントからの再学習で到達できるため、MLA以前の標準的なKV削減として広がった。KV占有の漸近的な性質はこれら共有方式や疎注意で変わり、後述の精密な注意カーネルはそこを変えない。

- discovery_ids: EFF-D018, EFF-D019

もう一つの方向は、近似を入れずに記憶の読み書きを減らすIO効率の工夫である。FlashAttentionはタイリングとオンラインsoftmaxで正確な注意を計算し、HBMの読み書きを抑えて大きな実時間短縮を得る。FlashAttention-2は並列性と作業分割を組み替えて初代の約2倍を報告し、FlashAttention-3はHopper世代の非同期実行とFP8経路を活かす。同じ数式でも機種世代で実現効率が変わる点が重要であり、KVの漸近的な削減とは区別する。局所注意では、Mistral 7BのスライディングウィンドウとGQAの組み合わせが実用の基準になり、NSAは圧縮・選択・滑走を階層的に組み合わせる疎注意をハードウェアに寄り添うカーネルで端から端まで学習する。これらの複雑さの証明、分割の詳細、ベンチマーク表の全体は確認していない。

- discovery_ids: EFF-D020, EFF-D021, EFF-D022, EFF-D025, EFF-D026

#### 系列混合と2026年の旗艦
系列混合の側では、入力に応じて状態を選ぶMambaの選択的状態空間が線形時間の混合を提示し、ゲート付き差分ネットワークは差分更新則にスカラーのゲートを加えて再帰側の記憶制御を改善した。Qwen3.8-Flash-Nextの報告は、3層のゲート付き差分ネットと1層の注意を交互に置くハイブリッドに、ホスト側に置く51Bのn-gram表と単一の複数トークン予測層を組み合わせる構成を記す。125B総・6B活性に51Bのホストn-gram表を加える構成で、Qwen3.8-27B-Baseに対して14指標すべて、Qwen3.7-Plus-Baseに対して8/14で優位に立ち、残りも2.6ポイント以内に収まると報告される。条件は約3分の1の活性パラメータ・学習トークン・約9分の1のFLOPsであり、提供側・著者側の報告で表ごとの分解や独立再現はない。評価は損失と指標、学習・前処理・復号の費用、ハイパーパラメータと安定性の3軸で行い、n-gram語彙を増やすと損失は単調に下がる一方で正答率は飽和する乖離も報告されている。

- discovery_ids: EFF-D008, EFF-D023, EFF-D024, EFF-D029

Kimi Linearは、ゲート付き差分ネットワークを細かいゲートで拡張したKDAを、区画単位のDPLR変形アルゴリズムで計算し、KDAと完全注意を3対1で交互配置して全体の流れを保つ。同一条件の比較で完全な多頭潜在注意に対してKVを75%削減し、100万トークンで復号を6倍にすると報告するが、課題ごとの表は節の範囲で独立再現は残る。KDAカーネル、vLLM経路、モデルチェックポイントは公開されており、第三者の追試を可能にする面がある一方、コードの監査やカーネルの数値・性能は確認していない。報告書の許諾は非商用・改変不可であり、モデル重みの許諾とは区別して扱う必要がある。Qwen側の実行環境文書はプレビュー版の262K文脈と本番API版の1M文脈・道具呼び出しを区別し、SGLang・vLLM・TokenSpeed・KTransformersの対応行列を示すが、行列や脚注の本文は未確認である。

- discovery_ids: EFF-D027, EFF-D028, EFF-D132, EFF-D127

DeepSeek系では、V3.2の報告がLightning Indexer（稲妻型索引器）と細粒度の上位k選択を多頭潜在注意のMQAモードの下で使い、V3.1-Terminusからの継続学習で唯一の構成変更とする疎な注意を述べる。索引器の式は少数の頭でFP8実装可能な形とされ、疎な注意を入れてもV3.1-Terminusと同等のEloを保つと報告される。V4.1-Flashの報告は552Bのマルチモーダル混合専門家、100万文脈、符号化（前処理）8B・復号（デコード）16Bを活性化する構成、Full・Reindex・Reuseの3モードが大域KVと索引器のKを共有するCSA2、学習時のFP4大域KV、SWAの有界再生による永続記憶の削減を記す。ただし図ごとのベンチマーク数値や評価スキャフォールド設定は未確認であり、図を根拠にした数値は引用しない。告知頁は552B構成とHBM・SSD上のKV削減、API提供と価格を告知の範囲で示すが、本文は取得しておらず技術報告の所在も告知水準に留まる。GLM-5の報告は744B総・40B活性でDeepSeek由来の疎な注意をMLA・SimpleGDNとともに採用し、非同期強化学習基盤を記す。他研究室への採用は機構の広がりを示すが、導入詳細や評価表の全体は確認していない。

- discovery_ids: EFF-D123, EFF-D125, EFF-D031, EFF-D128, EFF-D083

KVキャッシュの管理では、H2Oが少数の重いトークンと直近のトークンを残す観察、StreamingLLMが先頭のアテンションシンク（吸着）トークンとスライディングウィンドウを保つことで流れ作業の生成を補うこと、SnapKVがプロンプト末尾の観察窓から頭ごとの重要位置を選んで微調整なしで圧縮KVを使うことを示した。PyramidKVは層ごとにKV予算を変える。LMCacheはKVの再利用・オフロード・分離を特定の実行基盤から外へ出す層として位置づけられる。いずれも本文の分析や評価表の全体は確認していない。

- discovery_ids: EFF-D109, EFF-D110, EFF-D111, EFF-D112, EFF-D114

#### 条件付き記憶 Engram
Engramは、記号の埋め込みをトークナイザ圧縮・多頭ハッシュ・文脈付きゲート・多分岐統合で引き直し、O(1)参照で静的記憶と計算を付け替える条件付き記憶の試みである。混合専門家の計算と静的記憶の配分を入れ替えるスパース配分則を提案し、同規模・同FLOPsの混合専門家に対して27Bモデルで複数指標の改善を著者側が報告する。配分曲線の点や学習費用の会計は未確認であり、数値は著者報告として扱う。公式リポジトリはデモ、論文PDF、評価図を公開するが、コード・デモ・図の中身は確認していない。

- discovery_ids: EFF-D143, EFF-D144

条件付き記憶は、混合専門家による条件付き計算と相補的な疎性の軸として読める。ただしEngramとQwen側のホストn-gram表の間に確立した派生関係があるとは言えず、両者は計算と記憶の圧力に対する並行した応答として扱う。Qwen側のn-gram表の系譜整理は次章で扱う。

- discovery_ids: EFF-D143

### Transition timeline（timeline）
| label | text | discovery_ids |
| --- | --- | --- |
| 2019–2023年 | KV共有（MQA・GQA）、IO効率の正確な注意、選択的状態空間、局所窓とGQAの組み合わせ、KVの追い出し・保持の工夫が並ぶ。 | EFF-D018, EFF-D019, EFF-D020, EFF-D023, EFF-D025, EFF-D109, EFF-D110 |
| 2024–2025年 | 精密注意の並列化と低精度化、ゲート付き差分、学習型の疎注意、KV選択の観察窓、V3.2の疎注意報告、Kimi Linearの提案が続く。 | EFF-D021, EFF-D022, EFF-D024, EFF-D026, EFF-D111, EFF-D125, EFF-D027 |
| 2026年 | Qwen3.8、V4.1、Engram、GLM系の報告と文書が、注意・記憶・精度・再生を組み合わせた構成を記す。 | EFF-D008, EFF-D123, EFF-D143, EFF-D128, EFF-D083 |

### 注意と記憶の置き場所を分けて読む（synthesis）
ここでは、正確さを保ったままIOを減らす注意、計算や記憶の漸近を変える疎注意・線形系列混合、KVキャッシュの選択と追い出し・オフロード、条件付き記憶を分けて扱う。MQAやGQAはKVの頭数を減らし、FlashAttentionは演算を近似せず読み書きを減らし、Mambaやゲート付き差分は系列混合の構造を変え、CSA2やSWA有界再生は大域KVと永続記憶の置き場所を変える。Engramは静的記憶を疎に参照する別の軸であり、混合専門家の計算配分とは相補的だが、Qwen側のn-gram表との派生関係は未解決である。

- discovery_ids: EFF-D018, EFF-D020, EFF-D023, EFF-D027, EFF-D123, EFF-D143

条件として、提供側・著者側の比率や勝ちは報告条件つきで、表ごとの分解、課題ごとの表、図ごとの数値と評価スキャフォールド、配分曲線や学習費用、カーネルの数値と振る舞いは確認していない。独立した再現や監査はなく、由来の断定や普遍の証明にはしない。Engramの節では、検索の先行例の境界やQwen側の派生関係の評価は本稿の対象外であり、並行・未解決という限定を保つ。

- discovery_ids: EFF-D008, EFF-D027, EFF-D123, EFF-D143

### Claim boundary（reader_claim_boundary）
本節は要旨・節・告知・モデルカードの範囲で注意と記憶の設計を整理する。表ごとの分解、課題ごとの表、図ごとの数値や評価スキャフォールド、索引の温め手順、配分曲線や学習費用、カーネルの数値と振る舞いは確認していない。提供側・著者側の比率や比較は条件つきで、独立再現や監査は行っていない。

- discovery_ids: EFF-D008, EFF-D027, EFF-D123, EFF-D143, EFF-D125

条件付き記憶については、Engramを混合専門家と相補的な疎性の軸として扱い、Qwen側のn-gram表との派生関係は並行・未解決のままにする。検索先行例の境界評価は本稿の対象外である。

- discovery_ids: EFF-D143, EFF-D144

### Source-backed Technical Notes（technical_notes）
#### On the Design of Qwen3.8-Next Architecture (Qwen Team, 2026)
- discovery_id: `EFF-D008`
- Chronology: 2026年8月31日 公開（参照記録: 2026年11月1日）
- Technical points:
  - 125B総・6B活性に51Bのホストn-gram表を加える構成で、Qwen3.8-27B-Baseに対して14指標すべて、Qwen3.7-Plus-Baseに対して8/14で優位に立ち、残りも2.6ポイント以内に収まると著者側が報告する。条件は約3分の1の活性パラメータ・学習トークン・約9分の1のFLOPsである。
  - 損失と指標、学習・前処理・復号の費用、ハイパーパラメータと安定性の3軸で評価し、4分岐と要素ごとのゲートを持つ残余接続や、n-gram語彙の増加で損失は下がるが正答率が飽和する乖離を報告する。
- Limitation / attribution: 表ごとの分解や疎な注意の評価詳細は確認しておらず、提供側・著者側の比率は条件付きとして扱う。
- Primary URL: [https://arxiv.org/pdf/2608.30320v1](https://arxiv.org/pdf/2608.30320v1)

#### FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness (Dao et al., 2022)
- discovery_id: `EFF-D020`
- Chronology: 2022年5月27日 公開（参照記録: 2026年9月22日）
- Technical points:
  - タイル化とオンラインsoftmaxで正確な注意を計算し、HBMの読み書きを抑える。
  - 近似を入れずに大きな実時間短縮を得て、IO効率を狙う工夫と計算・記憶の漸近を変える方式を区別する軸になる。
- Limitation / attribution: IO複雑さの証明やベンチマーク表の全体は確認しておらず、数値は独立確認していない。
- Primary URL: [https://arxiv.org/abs/2205.14135](https://arxiv.org/abs/2205.14135)

#### Kimi Linear: An Expressive, Efficient Attention Architecture (Moonshot AI, 2025)
- discovery_id: `EFF-D027`
- Chronology: 2025年11月1日 公開（参照記録: 2026年11月1日）
- Technical points:
  - ゲート付き差分ネットワークを細かいゲートで拡張したKDAを区画単位の変形アルゴリズムで計算し、KDAと完全注意を3対1で交互配置して全体の流れを保つ。
  - 48B総・3B活性の構成で、同一条件の比較において完全な多頭潜在注意に対してKVを75%削減し、100万文脈で復号を6倍にすると報告する。KDAカーネル、推論基盤経路、チェックポイントも公開されている。
- Limitation / attribution: 課題ごとの表は節の範囲で、独立した再現は未了である。カーネルの数値と性能、リポジトリのコードは確認していない。報告書の許諾は非商用・改変不可で、重みの許諾とは区別する。
- Primary URL: [https://arxiv.org/pdf/2510.26692v2](https://arxiv.org/pdf/2510.26692v2)

#### DeepSeek-V4.1-Flash technical report (2026)
- discovery_id: `EFF-D123`
- Chronology: 2026年9月17日 公開（参照記録: 2026年11月1日）
- Technical points:
  - 552Bのマルチモーダル混合専門家、100万文脈、符号化（前処理）8B・復号（デコード）16Bを活性化する構成を示す。
  - Full・Reindex・Reuseの3モードが大域KVと索引器のKを共有するCSA2、学習時のFP4大域KV（V4-Flash比1/4）、SWA有界再生（永続記憶1/8）、45Tトークンのマルチモーダル事前学習を記す。
- Limitation / attribution: 図ごとのベンチマーク数値や評価スキャフォールド設定は未確認で、図を根拠に数値を引用しない。学習基盤とデータ整備の節は構造の範囲に留める。
- Primary URL: [https://arxiv.org/pdf/2609.19969v1](https://arxiv.org/pdf/2609.19969v1)

#### Conditional Memory via Scalable Lookup / Engram (Cheng et al., 2026)
- discovery_id: `EFF-D143`
- Chronology: 2026年1月12日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 記号の埋め込みをトークナイザ圧縮、多頭ハッシュ、文脈付きゲート、多分岐統合で引き直し、O(1)参照で静的な記憶と計算を付け替える条件付き記憶を提案する。
  - 混合専門家の計算と静的記憶の配分を入れ替える配分則を提案し、同規模・同FLOPsの混合専門家に対して27Bモデルで複数指標の改善を著者側が報告する。
- Limitation / attribution: 配分曲線の点や学習費用の会計は未確認であり、数値は著者報告で独立再現はない。
- Primary URL: [https://arxiv.org/abs/2601.07372](https://arxiv.org/abs/2601.07372)

#### MoonshotAI/Kimi-Linear (GitHub)
- discovery_id: `EFF-D028`
- Chronology: 2025年10月29日 公開（参照記録: 2026年9月22日）
- Technical points:
  - KDAカーネル、推論基盤への統合経路、モデルチェックポイントを公開する。
  - 本稿の評価では、公開チェックポイントが第三者による追試を可能にする一方、独立した追試はまだ欠けていると整理する。
- Limitation / attribution: コードの取得や監査、独立した再現は行っていない。
- Primary URL: [https://github.com/MoonshotAI/Kimi-Linear](https://github.com/MoonshotAI/Kimi-Linear)

#### Qwen/Qwen3.8-Flash-Next README (Hugging Face)
- discovery_id: `EFF-D029`
- Chronology: 2026年8月26日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 125B総・6B活性に51Bのホスト退避n-gram表を加える構成を固定する。
  - 3層のゲート付き差分ネットに1層の疎な注意を置く層パターンと、単一の複数トークン予測層を記す。
- Limitation / attribution: カード本文は取得しておらず、構成の事実は後続報告による補強の範囲に限る。カード上の自己報告ベンチマーク値は提供者側の主張として隔離する。
- Primary URL: [https://huggingface.co/Qwen/Qwen3.8-Flash-Next](https://huggingface.co/Qwen/Qwen3.8-Flash-Next)

#### QwenLM/Qwen3.8-Flash-Next GitHub (report + README source of truth)
- discovery_id: `EFF-D127`
- Chronology: 2026年8月 公開（参照記録: 2026年9月22日）
- Technical points:
  - プレビュー版の262K文脈と本番API版の1M文脈・道具呼び出しを区別し、版をまたいだ数値の混用を防ぐ。
  - SGLang・vLLM・TokenSpeed・KTransformersの実行行列と、課題の脚注にある正規化の扱いをリポジトリ水準で記す。
- Limitation / attribution: リポジトリは取得しておらず、脚注の本文と実行行列の詳細は未確認である。
- Primary URL: [https://github.com/QwenLM/Qwen3.8-Flash-Next](https://github.com/QwenLM/Qwen3.8-Flash-Next)

#### KDA kernel implementation (FLA) + vLLM path
- discovery_id: `EFF-D132`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - FLAのKDAカーネルを第三者が実行できる実装として提供する。
  - KDAカーネルとvLLM経路がKimi Linearの配備可能性を論文の外へ広げる。
- Limitation / attribution: カーネルのコード、数値、性能は確認しておらず、独立した実行も行っていない。
- Primary URL: [https://github.com/fla-org/flash-linear-attention/tree/main/fla/ops/kda](https://github.com/fla-org/flash-linear-attention/tree/main/fla/ops/kda)

#### DeepSeek-V3.2 report (2025)
- discovery_id: `EFF-D125`
- Chronology: 2025年12月2日 公開（参照記録: 2026年11月1日）
- Technical points:
  - 少数の頭でFP8実装可能なLightning Indexer（稲妻型索引器）と細粒度の上位kトークン選択を、多頭潜在注意のMQAモードの下で使い、V3.1-Terminusからの継続学習で唯一の構成変更とする疎な注意を述べる。
  - 疎な注意を入れても2025年11月10日評価でV3.1-Terminusと同等のEloを保つと報告する。高計算の変種Specialeは2025年IMO/IOI/ICPC/CMO金メダル水準でGemini-3.0-Proと同等と主張する。
- Limitation / attribution: 索引器の温め手順とベンチマーク表は抜粋の範囲で、本文のアブレーション全体は確認していない。
- Primary URL: [https://arxiv.org/pdf/2512.02556v1](https://arxiv.org/pdf/2512.02556v1)

#### GLM-5 technical report (Z.ai, 2026)
- discovery_id: `EFF-D128`
- Chronology: 2026年2月17日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 744B総・40B活性の基盤モデルとして、DeepSeek由来の疎な注意を多頭潜在注意と簡素なゲート付き差分ネットワークとともに採用し、エージェント型コーディング向けの非同期強化学習基盤で学習したと記す。
  - 報告内のRULERアブレーションが、長文脈の忠実度測定と注意効率の主張を結びつける。
- Limitation / attribution: 疎な注意採用の詳細、強化学習基盤の設計、ベンチマーク表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2602.15763](https://arxiv.org/abs/2602.15763)

#### Introducing DeepSeek-V4.1-Flash (DeepSeek official launch)
- discovery_id: `EFF-D031`
- Chronology: 2026年9月10日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 552Bの混合専門家で、HBM上で4分の1、SSD上で8分の1のKV削減を告知する。
  - API提供と時間帯別の価格を告知する。
- Limitation / attribution: 告知頁の本文は取得しておらず、技術報告のURLは未確認である。数値や価格は告知の範囲として扱う。
- Primary URL: [https://www.deepseek.com/en/news/deepseek-v4-1-flash](https://www.deepseek.com/en/news/deepseek-v4-1-flash)

#### deepseek-ai/Engram official implementation
- discovery_id: `EFF-D144`
- Chronology: 2026年1月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 公式リポジトリがデモ、論文PDF、評価図を公開する。
  - 本稿の整理では、デモと評価図がホストオフロードとアドレス指定の振る舞いを論文外で確認できる資料となる。
- Limitation / attribution: リポジトリのコード、デモ、図の中身は確認しておらず、性能や正しさの独立確認はない。
- Primary URL: [https://github.com/deepseek-ai/Engram](https://github.com/deepseek-ai/Engram)

#### Fast Transformer Decoding: One Write-Head Is All You Need / MQA (Shazeer, 2019)
- discovery_id: `EFF-D018`
- Chronology: 2019年11月12日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 全クエリ頭で単一の鍵・値頭を共有する。
  - KVキャッシュの占有量を頭数分の1程度に減らすが、品質のコストを伴う。
- Limitation / attribution: 品質低下の表の全体は確認しておらず、数値のトレードオフは引用しない。
- Primary URL: [https://arxiv.org/abs/1911.02150](https://arxiv.org/abs/1911.02150)

#### GQA: Training Generalized Multi-Query Transformers from Multi-Head Checkpoints (Ainslie et al., 2023)
- discovery_id: `EFF-D019`
- Chronology: 2023年5月31日 公開（参照記録: 2026年9月22日）
- Technical points:
  - クエリ頭をグループ化して共有KV頭を参照する。
  - MHAチェックポイントからの再学習で到達できるため、完全な再学習なしに配備でき、MLA以前の標準的なKV削減として広がった。
- Limitation / attribution: 再学習費用の表の全体は確認しておらず、性能の数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2305.13245](https://arxiv.org/abs/2305.13245)

#### FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning (Dao, 2023)
- discovery_id: `EFF-D021`
- Chronology: 2023年7月17日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 並列性と作業分割を組み替え、初代の正確な注意と等価なまま、およそ2倍の高速化を報告する。
  - KVキャッシュの漸近的な性質は変えず、記憶容量の緩和はMQA・GQA・MLA・疎注意の系統が担うと区別する（本稿の整理）。
- Limitation / attribution: 分割の詳細やA100・H100の表の全体は確認しておらず、数値は独立確認していない。
- Primary URL: [https://arxiv.org/abs/2307.08691](https://arxiv.org/abs/2307.08691)

#### FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision (Shah et al., 2024)
- discovery_id: `EFF-D022`
- Chronology: 2024年7月10日 公開（参照記録: 2026年9月22日）
- Technical points:
  - Hopper世代の非同期実行を活かして注意の高速化を図る。
  - FP8の低精度経路を用い、精度を保ちつつさらなる高速化を図る。
- Limitation / attribution: 非同期管路の細部やHopperのベンチマーク表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2407.08608](https://arxiv.org/abs/2407.08608)

#### Mamba: Linear-Time Sequence Modeling with Selective State Spaces (Gu & Dao, 2023)
- discovery_id: `EFF-D023`
- Chronology: 2023年12月1日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 入力に応じた選択性を状態空間モデルへ導入する。
  - ハードウェアに配慮した並列走査で、Transformerと競合する線形時間の系列混合を大規模に示す。
- Limitation / attribution: 走査の定式やスケーリング表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2312.00752](https://arxiv.org/abs/2312.00752)

#### Gated DeltaNet (Yang et al., 2024)
- discovery_id: `EFF-D024`
- Chronology: 2024年12月12日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 差分更新則にスカラーのゲートを加える。
  - 差分則による記憶制御でMamba2型の再帰を改善し、Kimiの差分注意やQwen3.8-Flash-Nextの3対1ハイブリッドにもつながる。
- Limitation / attribution: ゲートのアブレーション表の全体は確認しておらず、性能数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2412.06464](https://arxiv.org/abs/2412.06464)

#### Mistral 7B (Jiang et al., 2023)
- discovery_id: `EFF-D025`
- Chronology: 2023年10月10日 公開（参照記録: 2026年9月22日）
- Technical points:
  - Mistral 7Bの報告はスライディングウィンドウ注意を提示する。
  - GQAと組み合わせて実用の局所注意の基準を確立した。
- Limitation / attribution: スライディングウィンドウのアブレーション表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2310.06825](https://arxiv.org/abs/2310.06825)

#### Native Sparse Attention: Hardware-Aligned and Natively Trainable Sparse Attention (Yuan et al., 2025)
- discovery_id: `EFF-D026`
- Chronology: 2025年2月17日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 圧縮・選択・スライディングウィンドウを階層的に組み合わせる疎な注意を、端から端まで学習する。
  - ハードウェアに寄り添うカーネルを備え、推論時だけの間引きと区別する。
- Limitation / attribution: カーネルの詳細や速度表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2502.11089](https://arxiv.org/abs/2502.11089)

#### H2O: Heavy-Hitter Oracle for Efficient Generative Inference of Large Language Models (Zhang et al., 2023)
- discovery_id: `EFF-D109`
- Chronology: 2023年6月 公開（参照記録: 2026年9月22日）
- Technical points:
  - ごく一部のトークンが注意の値の大半を占めるという観察に基づき、重いトークンと直近のトークンをKVキャッシュとして残す。
  - KVキャッシュの追い出し（eviction）類型に置かれ、トークン選択（NSA/DSA）・配置（ページ/基数木）・オフロード（退避）とは別に扱う。
- Limitation / attribution: 重いトークンの分析やベンチマーク表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2306.14048](https://arxiv.org/abs/2306.14048)

#### Efficient Streaming Language Models with Attention Sinks (Xiao et al., 2023)
- discovery_id: `EFF-D110`
- Chronology: 2023年9月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 先頭のアテンションシンク（吸着）に対応するKVとスライディングウィンドウを保つことで、流れ作業の生成で窓だけの注意の性能を取り戻す。
  - アテンションシンクの現象は、KVを追い出すどの方式もシンクを勘定に入れなければ性能を落とすという制約を与える。
- Limitation / attribution: アテンションシンク（吸着）の生起に関する分析の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2309.17453](https://arxiv.org/abs/2309.17453)

#### SnapKV: LLM Knows What You Are Looking for Before Generation (Li et al., 2024)
- discovery_id: `EFF-D111`
- Chronology: 2024年4月 公開（参照記録: 2026年9月22日）
- Technical points:
  - プロンプト末尾の観察窓から頭ごとの重要なKV位置を選ぶ。
  - 微調整なしで圧縮したキャッシュに対して復号する。
- Limitation / attribution: 投票クラスタの分析や長文脈の表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2404.14469](https://arxiv.org/abs/2404.14469)

#### PyramidKV: Dynamic KV Cache Compression based on Pyramidal Information Funneling (Cai et al., 2024)
- discovery_id: `EFF-D112`
- Chronology: 2024年6月4日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 層ごとに注意の性質が異なることを利用し、KVキャッシュの予算を層に沿ってピラミッド状に配分する。
  - 本稿の整理では、層ごとの予算配分をV4.1の層をまたぐ共有の分析にも文脈づける。
- Limitation / attribution: 論文本文の漏斗アルゴリズムや評価の全体は確認しておらず、要旨・身元記録の範囲に限る。掲載URLは本稿が参照した原典のURLであり、書誌側の正規URLが別資料を指す件は修正を保留している。
- Primary URL: [https://arxiv.org/abs/2406.02069](https://arxiv.org/abs/2406.02069)

#### LMCache (external KV-cache layer)
- discovery_id: `EFF-D114`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - KVキャッシュの再利用、オフロード、分離を特定の推論基盤から外へ出す層として、複数の実行系にまたがる共有を狙う。
  - Mooncake級のバックエンドを持ち、実行基盤からの独立した再利用とオフロードを一つの構成で組み合わせる。
- Limitation / attribution: リポジトリは取得しておらず、対応する実行基盤の行列や細部は未確認である。
- Primary URL: [https://github.com/LMCache/LMCache](https://github.com/LMCache/LMCache)

#### HF transformers GLM5-next doc (hybrid sparse+linear, mHC, 30T)
- discovery_id: `EFF-D083`
- Chronology: 2026年8月26日 公開（参照記録: 2026年9月22日）
- Technical points:
  - GLM5-nextのハイブリッドな疎注意と線形注意、多様体制約付き超接続の構成を、30Tトークンでの学習として記す。
  - この実装は複数トークン予測の層を含まないため、複数トークン予測による受容の利得はこの移植にはそのまま移らない。
- Limitation / attribution: 文書頁は取得しておらず、記述は要約の範囲に限られる。
- Primary URL: [https://raw.githubusercontent.com/huggingface/transformers/main/docs/source/en/model_doc/glm5_next.md](https://raw.githubusercontent.com/huggingface/transformers/main/docs/source/en/model_doc/glm5_next.md)

## パッケージ 5: 推測で速め試行で整える
- package_id: `p5-decoding-testtime`
- drafting_order: 5
- kicker: THEMATIC LINEAGE 5/9 — testtime
- deck: 草案と検証の推測的復号、計算量に見合う試行の配分、切り詰めと振り返りが中心。速さと質の折り合いを試行の側から整える。
- deck_discovery_ids: EFF-D036, EFF-D148, EFF-D150, EFF-D151, EFF-D039

### Theme at a glance（theme_at_a_glance）
| label | text | discovery_ids |
| --- | --- | --- |
| 草案と検証 | 草案と検証の推測的復号、受容基準、多頭・特徴・動的木の草案、モデル自身の層で草案する文書を、分布を保つ条件とともに並べる。 | EFF-D033, EFF-D034, EFF-D035, EFF-D036, EFF-D037, EFF-D039 |
| 試行の配分と切り詰め | 難しさに応じた探索と分布の修正、単純な問い集めと予算強制、学習による長い思考の切り詰めを、条件つきの報告として読む。 | EFF-D148, EFF-D149, EFF-D150 |
| 振り返りと費用 | 考え過ぎによる山と谷、費用を入れた効用と早期停止、リポジトリが記す共有索引と複数トークン予測の報告を置く。 | EFF-D151, EFF-D129 |

### narrative_sections
#### 推測的復号の考え方と発展
推測的復号は、軽い草案が先に複数トークンを出し、本体がまとめて検証する方式である。LeviathanらとChenらの研究は、草案と検証の手順が対象モデルの分布を保つことを受容基準つきで定式化し、草案の受容率が速度を左右するという枠組みを作った。対象モデルを再学習せずに分布を保てる点が特徴だが、受容基準の証明や速度表の全体は確認していない。

- discovery_ids: EFF-D033, EFF-D034

その後は草案の作り方が分化した。Medusaは凍結した基幹に軽い複数の出力頭を足し、木構造の検証で候補をまとめて確かめる。EAGLEは特徴の水準で草案を作り、木構造の注意で候補を扱う。基幹を微調整しないため出力分布を保つ範囲が保たれ、量子化やコンパイルと組み合わせられる。EAGLE-2は文脈に応じた受容モデルで草案の木を動的に変え、2.5倍から5倍の短縮を報告する。いずれも貪欲生成での無損失性や木の作り・受容表の全体は確認しておらず、報告倍率は著者側の節の範囲で、バッチの大きさへの敏感性や品質との絡みは未確定である。vLLMの文書は、モデル自身の複数トークン予測層が草案を担い、別の草案モデルを必要としない対象モデル内蔵型の経路を記す。本文は取得しておらず、記述は要約と後続の実行記録による補強に限る。

- discovery_ids: EFF-D035, EFF-D036, EFF-D037, EFF-D039

#### テスト時計算の配分と切り詰め
推論時にどれだけ計算を使うかも、効率の軸になる。Snellらの研究は、難易度に応じて検証器による探索と分布の修正を配分する計算最適な方法が、単純なベスト・オブ・エヌより探索効率を4倍以上改善すると報告し、FLOPsを揃えた比較では、基礎モデルが非自明な成功率を持つ領域で、小さいモデルにテスト時計算を足す方が14倍大きいモデルを上回る場合を示した。検証器の学習詳細や修正モデルのアブレーションは確認していない。

- discovery_ids: EFF-D148

s1は、約5万9千件の問いから約1千件を選ぶ問い集めと、思考を途中で切るか「Wait」を足して延ばす予算強制を提案する。Qwen2.5-32B-Instructを問い集めで教師あり微調整し、予算強制を組み合わせたs1-32Bは、競技数学でo1-previewを最大27%上回り、テスト時計算の延長でAIME24が50%から57%へ伸びたと報告する。モデル・データ・コードは公開されているが、アブレーション表は構造の範囲で確認していない。

- discovery_ids: EFF-D149

ThinkPruneは、長く考えるモデルを強化学習で訓練し、厳しいトークン上限を超えた出力を報酬計算の前に捨て、たとえ正解でも報酬を0にする。上限を4千から3千へ段階的に絞り、AIME22/23で相対的な正答率低下が10%以内の地点を選ぶ。R1-Distill-Qwen-1.5Bでは、予算を変えても精度を保ちながら生成長がおよそ半分になると報告する。特定のモデルと数学の種目を超える一般化や強化学習の費用計算は未確認である。

- discovery_ids: EFF-D150

逆に、長く考えるほど精度が下がる局面もある。考え過ぎの研究は、延長された推論で精度が山を作った後に下がり、正解を捨てる反転が起きることを示す。8千トークン条件の95%信頼区間は1.21から1.68で1を上回り、6千トークン条件は0.71から1.05で1をまたぐ。費用を入れた効用では、1万6千トークンの費用が500トークンの32倍になり、費用に敏感な設定では早期停止が同程度（comparable）の精度で大きな節約をもたらすと報告する。反転機構の因果分析や全体のアブレーションは未確認である。

- discovery_ids: EFF-D151

### Transition timeline（timeline）
| label | text | discovery_ids |
| --- | --- | --- |
| 2022–2023年 | 分布を保つ推測的復号と受容基準の定式化が提示される。 | EFF-D033, EFF-D034 |
| 2024年 | 多頭草案と木構造検証、特徴水準の草案、動的な草案木、計算最適なテスト時計算の配分が報告される。 | EFF-D035, EFF-D036, EFF-D037, EFF-D148 |
| 2025年 | 問い集めと予算強制による単純なテスト時拡張、学習による長い思考の切り詰めが報告される。 | EFF-D149, EFF-D150 |
| 2026年 | 考え過ぎによる精度低下と費用を意識した早期停止が報告される。 | EFF-D151 |

### 速さと質を試行の側から調整する（synthesis）
推測的復号は、本体の分布を保つ受容基準の下で、草案の当たりやすさによって復号の待ち時間を減らす。テスト時計算は、生成量そのものを増減させて精度と費用の折り合いを取る。両者は同じ「生成を速く・効率的にする」話に見えても、制御する対象が違う。対象モデル内蔵型の複数トークン予測は前者に、予算強制や早期停止は後者に属する。

- discovery_ids: EFF-D033, EFF-D036, EFF-D149, EFF-D151

条件として、木の作りや受容表、検証器の学習詳細、特定モデルを超える一般化、学習費用、反転機構の因果分析は確認していない。受容率や倍率は著者側の報告範囲で、独立再現はない。適応的なテスト時計算の分類や実運用での努力量制御の結びつけは本稿の対象外であり、未確認のまま残す。

- discovery_ids: EFF-D036, EFF-D148, EFF-D150, EFF-D039

### Claim boundary（reader_claim_boundary）
本節は要旨・節・文書の範囲で、推測的復号とテスト時計算の違いを整理する。木の作り、受容表、検証器の学習詳細、特定のモデルや数学種目を超える一般化、学習費用、反転機構の因果分析、アブレーション表の全体は確認していない。倍率や成績は著者側の報告であり、独立再現ではない。

- discovery_ids: EFF-D036, EFF-D148, EFF-D150, EFF-D151, EFF-D039

### Source-backed Technical Notes（technical_notes）
#### EAGLE: Speculative Sampling Requires Rethinking Feature Uncertainty (ICML'24)
- discovery_id: `EFF-D036`
- Chronology: 2025年3月4日公開（v3 PDF、題名はICML'24表記、参照記録: 2026年11月1日）
- Technical points:
  - 特徴の水準で単一の復号層による草案を作り、木構造の注意で候補を検証する。
  - 草案精度およそ0.8対Medusaの0.6、貪欲MT-benchで3倍（13B/70B）、Lookahead比2倍、Medusa比1.6倍、システムスループット2倍、RTX 3090上のLLaMA2-Chat 13Bで160 tok/s対HF基準24 tok/sを報告する。
- Limitation / attribution: 題名はICML'24表記だが、参照したPDFはv3（2025-03-04公開、2026-11-01参照）。木の構造や学習データのアブレーションは節の範囲で、バッチサイズへの敏感性は未確認である。
- Primary URL: [https://arxiv.org/pdf/2401.15077v3](https://arxiv.org/pdf/2401.15077v3)

#### Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters (Snell et al., 2024)
- discovery_id: `EFF-D148`
- Chronology: 2024年8月6日 公開（参照記録: 2026年11月1日）
- Technical points:
  - 難易度に応じて検証器による探索と分布の修正を配分する計算最適な方法が、単純なベスト・オブ・エヌより探索効率を4倍以上改善すると報告する。
  - FLOPsを揃えた比較で、基礎モデルが非自明な成功率を持つ領域では、小さいモデルにテスト時計算を足す方が14倍大きいモデルを上回る場合を示す。
- Limitation / attribution: 検証器の学習詳細や修正モデルのアブレーションは未確認である。
- Primary URL: [https://arxiv.org/pdf/2408.03314v1](https://arxiv.org/pdf/2408.03314v1)

#### ThinkPrune: Pruning Long Chain-of-Thought of LLMs via Reinforcement Learning (Hou et al., 2025)
- discovery_id: `EFF-D150`
- Chronology: 2025年4月2日 公開（参照記録: 2026年11月1日）
- Technical points:
  - 強化学習で長く考えるモデルを訓練し、厳しいトークン上限を超えた出力を報酬計算の前に捨て、正解でも報酬を0にする。上限を4千から3千へ段階的に絞り、AIME22/23で相対正答率の低下が10%以内の地点を選ぶ。
  - R1-Distill-Qwen-1.5Bでは、予算を変えても数学の精度を保ちながら生成長がおよそ半分になると報告する。評価はQwen2.5-Mathハーネス、温度0.6、top-p 0.95、試行数がAIME/AMCで64、MATH/OlympiadBenchで16、最大32768トークンである。
- Limitation / attribution: 特定のモデルと数学種目を超える一般化や強化学習の費用計算は未確認である。
- Primary URL: [https://arxiv.org/pdf/2504.01296v1](https://arxiv.org/pdf/2504.01296v1)

#### When More Thinking Hurts: Overthinking in LLM Test-Time Compute Scaling (2026)
- discovery_id: `EFF-D151`
- Chronology: 2026年4月12日 公開（参照記録: 2026年11月1日）
- Technical points:
  - 延長された推論では精度が山を作った後に下がり、正解を捨てる反転が起こると報告する。8千トークン条件の95%信頼区間は1.21から1.68で1を上回り、6千トークン条件は0.71から1.05で1をまたぐ。
  - 費用を入れた効用は計算量を罰し、1万6千トークンの費用が500トークンの32倍になる。費用に敏感なλ=1.0の設定では、同程度（comparable）の精度で早期停止が大きな節約をもたらすと報告する。
- Limitation / attribution: 反転機構の因果分析は節の範囲で、全体のアブレーションは未確認である。
- Primary URL: [https://arxiv.org/pdf/2604.10739v1](https://arxiv.org/pdf/2604.10739v1)

#### vLLM speculative decoding with Multi-Token Prediction (documentation)
- discovery_id: `EFF-D039`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - モデル自身の複数トークン予測層が草案を担う対象モデル内蔵型の推測復号を記す。
  - 本稿では、vLLM文書が記す対象モデル内蔵型の経路を、GLM-5.3-FlashのDeepSeek型複数トークン予測を提供する配備経路として位置づける（文書頁本文は未取得で、下流記録により補強）。
- Limitation / attribution: 文書頁の本文は取得しておらず、記述は要約と後続の実行記録による補強の範囲に限る。
- Primary URL: [https://docs.vllm.ai/en/latest/features/speculative_decoding/mtp](https://docs.vllm.ai/en/latest/features/speculative_decoding/mtp)

#### Fast Inference from Transformers via Speculative Decoding (Leviathan et al., 2023)
- discovery_id: `EFF-D033`
- Chronology: 2022年11月28日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 草案を作って検証する推測的復号を定式化し、対象モデルを再学習せずに分布を保つ手法を示した。
  - 速度は草案の受容率が左右する。
- Limitation / attribution: 受容基準の証明や速度表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2211.17192](https://arxiv.org/abs/2211.17192)

#### Accelerating Large Language Model Decoding with Speculative Sampling (Chen et al., 2023)
- discovery_id: `EFF-D034`
- Chronology: 2023年2月2日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 受容基準を含む推測的サンプリングを定式化した。
  - 受容基準が対象分布の保存を保証することを示し、別の研究とともに分野の共同の起点となった。
- Limitation / attribution: 証明やベンチマーク表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2302.01318](https://arxiv.org/abs/2302.01318)

#### Medusa: Simple LLM Inference Acceleration Framework with Multiple Decoding Heads (Cai et al., 2024)
- discovery_id: `EFF-D035`
- Chronology: 2024年1月13日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 凍結した基幹モデルに軽い複数の草案出力頭を加える。
  - 木構造の検証で候補をまとめて確かめ、別の草案モデルを不要にし、貪欲生成では無損失性を保つ。
- Limitation / attribution: 木の構成や速度表の全体は確認しておらず、数値は引用しない。非貪欲生成の品質は論文の限定的な範囲に従い、一律の無損失性を主張しない。
- Primary URL: [https://arxiv.org/abs/2401.10774](https://arxiv.org/abs/2401.10774)

#### EAGLE-2: Faster Inference with Dynamic Draft Trees (2024)
- discovery_id: `EFF-D037`
- Chronology: 2024年6月13日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 文脈に依存する受容のモデル化で草案の木を動的に変える。
  - 2.5倍から5倍の短縮を報告する。
- Limitation / attribution: 受容モデルの詳細や表の全体は確認しておらず、数値は独立確認していない。
- Primary URL: [https://arxiv.org/abs/2406.16858](https://arxiv.org/abs/2406.16858)

#### s1: Simple test-time scaling (Muennighoff et al., 2025)
- discovery_id: `EFF-D149`
- Chronology: 2025年3月1日 公開（参照記録: 2026年11月1日）
- Technical points:
  - 約5万9千件の問いから約1千件を、難易度・多様性・品質の基準と採点用（評価用）プロンプトで選び、予算強制によって思考を途中で切るか「Wait」を足して延ばす方法を提案する。
  - Qwen2.5-32B-Instructを問い集めで教師あり微調整し、予算強制を組み合わせたモデルは競技数学でo1-previewを最大27%上回り、テスト時計算の延長でAIME24が50%から57%へ伸びたと報告する。
- Limitation / attribution: アブレーション表は構造の範囲で確認していない。
- Primary URL: [https://arxiv.org/pdf/2501.19393v3](https://arxiv.org/pdf/2501.19393v3)

#### zai-org/GLM-5 GitHub (IndexShare, MTP, deployment matrix)
- discovery_id: `EFF-D129`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - リポジトリは共有索引（IndexShare）の計算削減と複数トークン予測の受容改善（+20%）を報告する。
  - SGLang・vLLM・KTransformers・Ascendを含む配備行列を記す（いずれもリポジトリの報告範囲）。
- Limitation / attribution: リポジトリは取得しておらず、共有索引や複数トークン予測の数値はリポジトリ報告を超えて確認していない。IndexPoolの解決は未確認であり、性能の事実としては引用しない。
- Primary URL: [https://github.com/zai-org/GLM-5](https://github.com/zai-org/GLM-5)

## パッケージ 6: 精度を落とさず軽く持つ
- package_id: `p6-precision-local`
- drafting_order: 6
- kicker: THEMATIC LINEAGE 6/9 — local
- deck: 重みの量子化と活性の扱い、微調整と枝刈り、ネイティブ低ビットと型の定め、容れ物と実行環境が中心。手法と容れ物を混同せずに読む。
- deck_discovery_ids: EFF-D041, EFF-D045, EFF-D046, EFF-D047, EFF-D048, EFF-D050, EFF-D165
- deck_qualifier: この見出しは設計目標の要約であり、量子化・低ビット・枝刈りがすべて無損失で精度を保つという主張ではない。BitNet b1.58の同等性は3B規模、GPTQでは重みを3〜4ビットに量子化した際のパープレキシティの悪化が小さかった、SparseGPTは非構造50〜60%の一発疎化、MXは8ビット未満学習で最小損失、GGUF品質は提供者測定という各報告の範囲であり、精度保持は手法・ビット幅・モデル規模・タスク・校正/評価条件に依存する。
- deck_qualifier.discovery_ids: EFF-D042, EFF-D046, EFF-D135, EFF-D137, EFF-D164

### Theme at a glance（theme_at_a_glance）
| label | text | discovery_ids |
| --- | --- | --- |
| 学習後量子化 | 突出要素の分離、二次情報による重みのみの整形、活性の難しさの移し替え、顕著さの保護を、別々の道筋として置く。 | EFF-D041, EFF-D042, EFF-D043, EFF-D044 |
| 微調整・刈り込み・低ビット | 量子化モデルの低ランク微調整、一発の疎化、1ビット・三値重みのネイティブ低ビット学習、微小塊の数値形式を並べる。 | EFF-D045, EFF-D046, EFF-D047, EFF-D135, EFF-D136, EFF-D137 |
| 容れ物と実行環境 | GGUFは容れ物であり量子化手法ではないこと、ローカル実行基盤、マージ済み移植の存在、異種実行（第3章参照）の文書、ローカル量子化の案内を扱う。 | EFF-D048, EFF-D050, EFF-D165, EFF-D052, EFF-D164 |
| 見出しの範囲 | 見出しは設計目標の要約であり、無損失を一律に主張しない。精度保持は手法・ビット幅・モデル規模・タスク・校正/評価条件に依存する（詳細は各技術ノートと主張の境界）。 | EFF-D041, EFF-D042, EFF-D045, EFF-D046, EFF-D047, EFF-D135, EFF-D137, EFF-D164 |

### narrative_sections
#### 量子化の分け方
学習後の量子化は、何をどれだけ低精度にするかで分かれる。LLM.int8()は、推論時に現れる外れ値の特徴次元をFP16のまま残し、残りをINT8で計算して、限られた記憶で100B以上の推論を可能にした。GPTQは近似二次情報を用いて重みだけを一度に量子化し、小さなパープレキシティのコストで3ビットから4ビットの重みを実現する。SmoothQuantは活性の量子化の難しさを層ごとの平滑化で重みへ移し、再学習なしでINT8の重みと活性の両方を扱う。AWQは活性統計から顕著な重みを保護し、小さな校正集合で4ビットの重みのみの量子化を行う。いずれも層ごとの誤差、平滑化係数、顕著さや端末上の表の全体は確認していない。

- discovery_ids: EFF-D041, EFF-D042, EFF-D043, EFF-D044

量子化と学習・適応の接点も別の系統である。QLoRAは凍結した基幹モデルを4ビットのNormalFloat形式で持ち、低ランクの適応行列だけを学習することで、大きなモデルの微調整を単一GPUで行いやすくする。SparseGPTは最適脳外科医法の系統で、再学習なしに一度の処理で50%から60%の非構造疎化を行う。BitNetは二値の重みを持つTransformerを端から端まで学習し、高精度と競合するスケーリングを報告してネイティブ低ビット学習の方向を開いた。BitNet b1.58は三値の重み{-1, 0, 1}を使い、3B規模でFP16・BF16と同等のパープレキシティとタスク性能を保ちつつ、遅延・記憶・スループット・エネルギーで利点があると報告する。産業的な普及が研究を超えて進んでいるかは未確認であり、方向の証拠として扱う。

- discovery_ids: EFF-D045, EFF-D046, EFF-D047, EFF-D135

数値形式の側では、Open Compute Projectのマイクロスケーリング仕様1.0が、32要素のブロックごとにE8M0の共有スケールを置く形式を標準化し、MXFP4は4.25実効ビットのE2M1要素を表す。マイクロスケーリングの論文は、ブロックごとのスケールを持つ狭い形式を、推論と学習の双方でFP32の置き換えとして評価し、8ビット未満の生成モデル学習でも精度低下を小さく抑えると報告する。MX形式と、学習後に当てはめる量子化形式は区別して扱う。仕様書の細部や包括的なベンチマーク一式は確認していない。並行して、Qwen系のプレビュー版と本番版の区別、およびDeepSeek V4系のFP8混合精度学習とFP4大域KVは、精度と形式が配置条件に直結する例として前章・次章で扱う。

- discovery_ids: EFF-D136, EFF-D137

#### 容れ物と実行環境
GGUFは量子化アルゴリズムではなく、テンソルの配置、メタデータのスキーマ、メモリマップ可能な読み込みを定める容れ物の仕様である。GGUFに格納されるk量子化などの一族は、テンソルに適用されるアルゴリズムであり、容れ物そのものの性質ではない。llama.cppはGGMLの来歴、GGUFの実行系、k量子化の一族、CPUとGPUへの分割実行を担う参照実装として位置づけられる。そのQwen3.8-Flash-Next向け実装のマージされた変更（PR 27742）は、2026年8月27日に65件のコミットで取り込まれた存在が記録されている。ここではマージ存在・変更範囲の確認のみを扱い、検証結果の正しさや性能、独立した再構築・測定は主張しない。

- discovery_ids: EFF-D048, EFF-D050, EFF-D165

実行環境の側では、vLLMのAscend向け文書が、量子化されたGLM-5.3-Flash（320B総・18B活性）をMTPの推測設定と道具・推論の解析器つきで動かす手順を記す。NPU基盤への対応は配備経路がCUDA以外にも広がることを示すが、文書本文は取得しておらず要約の範囲に留める。UnslothのGLM-5.3-Flash向け案内は、UD-IQ1_Sの1ビットで93.09GBからBF16の約642GBまでのGGUFが利用可能で、量子化ごとの正答率とKLの表、1ビットで約100GB、3ビットで128から150GBの記憶目安、llama.cppとUnsloth Desktopの経路を示す。数値はUnsloth側の測定であり、独立した量子化品質の検証はない。同案内はUnslothのllama.cpp分岐でMTPを実装し、ベンダー測定で3.3倍高速と主張するが、こちらも独立確認待ちである。

- discovery_ids: EFF-D052, EFF-D164

### Transition timeline（timeline）
| label | text | discovery_ids |
| --- | --- | --- |
| 2022年 | 8ビット推論の外れ値分離、重みのみの学習後量子化、活性難易度の移し替えが報告される。 | EFF-D041, EFF-D042, EFF-D043 |
| 2023年 | 顕著さ保護、量子化モデルの低ランク微調整、一発の疎化、1ビット学習、微小塊形式の仕様と評価が並ぶ。 | EFF-D044, EFF-D045, EFF-D046, EFF-D047, EFF-D136, EFF-D137 |
| 2024年 | 三値重みの1.58ビット形式が報告される。 | EFF-D135 |
| 2026年 | NPU向け配備文書と、Qwen3.8対応のマージ済み移植の記録が現れる。 | EFF-D052, EFF-D165 |

### 手法と容れ物を混同しない（synthesis）
量子化は、学習後の重みのみか、重みと活性の両方か、量子化に対応した学習か、ネイティブ低ビット学習かで分かれる。さらに、数値形式の標準、ファイルの容れ物、実行時のカーネルと配置は別の層である。GGUFは容れ物、k量子化はテンソルに施す算法、llama.cppは実行環境、vLLMやAscendはサービング経路、というように層を分けると、何が軽くなったのかを見失わない。

- discovery_ids: EFF-D041, EFF-D048, EFF-D050, EFF-D136, EFF-D164

条件として、コードの監査、独立した再構築・測定、量子化品質の独立検証、工業的普及の有無、仕様書や評価表の全体は確認していない。Qwen3.8の移植はマージされた存在だけを扱い、正しさや性能を主張しない。UnslothやvLLM Ascendの記述は提供者側の文書に基づき、数値は独立確認のない報告として扱う。

- discovery_ids: EFF-D165, EFF-D164, EFF-D052, EFF-D047

### Claim boundary（reader_claim_boundary）
本節は要旨・仕様・提供者文書の範囲で、量子化とローカル実行の層を分ける。外れ値の生起、層ごとの誤差、平滑化係数、顕著さ、最適化解法、訓練安定性、普及の有無、仕様書の細部、評価一式、実装監査、版の結びつけ、表の条件の全体は確認していない。容れ物を量子化手法と呼ばず、移植の正しさや速度は主張しない。

- discovery_ids: EFF-D041, EFF-D047, EFF-D048, EFF-D164, EFF-D165

見出し「精度を落とさず軽く持つ」は設計目標の要約であり、無損失を一律に主張しない。精度保持の条件と限界は各技術ノートに記す。

- discovery_ids: EFF-D041, EFF-D042, EFF-D046, EFF-D135, EFF-D137, EFF-D164

### Source-backed Technical Notes（technical_notes）
#### LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale (Dettmers et al., 2022)
- discovery_id: `EFF-D041`
- Chronology: 2022年8月15日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 推論時に現れる外れ値の特徴次元をFP16のまま分離する。
  - 残りをINT8で計算して、限られた記憶で100B以上の推論を可能にする。
- Limitation / attribution: 外れ値の生起に関する分析やベンチマーク表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2208.07339](https://arxiv.org/abs/2208.07339)

#### QLoRA: Efficient Finetuning of Quantized LLMs (Dettmers et al., 2023)
- discovery_id: `EFF-D045`
- Chronology: 2023年5月23日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 凍結した基幹モデルを4ビットのNormalFloat形式で量子化する。
  - 低ランクの適応行列と組み合わせて、大きなモデルの微調整を単一GPUで行いやすくする。
- Limitation / attribution: 最適化や記憶の分析の全体は確認しておらず、性能数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2305.14314](https://arxiv.org/abs/2305.14314)

#### SparseGPT: Massive Language Models Can Be Accurately Pruned in One-Shot (Frantar & Alistarh, 2023)
- discovery_id: `EFF-D046`
- Chronology: 2023年1月3日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 最適脳外科医法の系統を用いて、再学習なしに一度の処理で50%から60%の非構造疎化を行う。
  - 再学習なしの半分の範囲を定める一方、疎化後の再学習による回復の側は本稿の取得範囲で薄い。
- Limitation / attribution: 解法の導出やパープレキシティ表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2301.00774](https://arxiv.org/abs/2301.00774)

#### BitNet: Scaling 1-bit Transformers for Large Language Models (Wang et al., 2023)
- discovery_id: `EFF-D047`
- Chronology: 2023年10月17日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 二値の重みを持つTransformerを端から端までネイティブに学習する。
  - 高精度と競合するスケーリングの振る舞いを示し、ネイティブ低ビット学習の方向を開いた。
- Limitation / attribution: 学習安定性の分析の全体は確認しておらず、研究を超えた産業的な配備の有無は未確認である。
- Primary URL: [https://arxiv.org/abs/2310.11453](https://arxiv.org/abs/2310.11453)

#### GGUF specification (ggml project)
- discovery_id: `EFF-D048`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - テンソルの配置、メタデータのスキーマ、メモリマップ可能な読み込みを定める容れ物の仕様を示す。
  - 本稿の整理では、GGUFに格納されるk量子化等はテンソルに適用される算法であり、容れ物そのものの性質ではない。
- Limitation / attribution: 仕様頁は取得しておらず、記述は確立された役割と関連記録による補強の範囲に限る。
- Primary URL: [https://github.com/ggerganov/ggml/blob/master/docs/gguf.md](https://github.com/ggerganov/ggml/blob/master/docs/gguf.md)

#### llama.cpp (GGML history, GGUF runtime, k-quants, CPU/GPU split)
- discovery_id: `EFF-D050`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - GGMLの来歴、GGUFの実行系、k量子化の一族、CPUとGPUへの分割実行を担う参照実装として位置づけられる。
  - Qwen3.8の移植PRやGLM向けの分岐が示すように、2026年の混合専門家モデルをローカルで動かす初期の担い手として記録される。
- Limitation / attribution: コードの取得や監査は行っておらず、実装の正しさは移植頁の検証報告に依存する。
- Primary URL: [https://github.com/ggerganov/llama.cpp](https://github.com/ggerganov/llama.cpp)

#### llama.cpp Qwen3.8-Flash-Next implementation port (merged PR 27742)
- discovery_id: `EFF-D165`
- Chronology: 2026年8月27日 公開（参照記録: 2026年11月1日）
- Technical points:
  - llama.cppの変更PR 27742は、Unsloth側の寄稿により2026年8月27日19時32分31秒UTCに65件のコミットでマージされた。
  - マージされた変更の表題と範囲は、Qwen3.8-Flash-Next向けのqwen4exp実装を追加するものと記録されている。
- Limitation / attribution: ここではマージ存在・変更範囲の確認のみを扱い、検証結果の正しさや性能は独立に確認せず主張しない。提供者側の検証報告は事実として採用していない。
- Primary URL: [https://github.com/ggml-org/llama.cpp/pull/27742](https://github.com/ggml-org/llama.cpp/pull/27742)

#### GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers (Frantar et al., 2022)
- discovery_id: `EFF-D042`
- Chronology: 2022年10月4日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 近似二次情報を用いて重みだけを一度に学習後量子化する。
  - 小さなパープレキシティのコストで3ビットから4ビットの重みを実現する。
- Limitation / attribution: 層ごとの誤差分析の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2210.17323](https://arxiv.org/abs/2210.17323)

#### SmoothQuant: Accurate and Efficient Post-Training Quantization for Large Language Models (Xiao et al., 2022)
- discovery_id: `EFF-D043`
- Chronology: 2022年11月8日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 層ごとの平滑化で活性の量子化の難しさを重みへ移す。
  - 再学習なしにINT8の重みと活性の両方を扱う。
- Limitation / attribution: 平滑化係数の導出や表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2211.10438](https://arxiv.org/abs/2211.10438)

#### AWQ: Activation-aware Weight Quantization for On-Device LLM Compression and Acceleration (Lin et al., 2023)
- discovery_id: `EFF-D044`
- Chronology: 2023年6月1日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 活性統計から特定した顕著な重みを保護する。
  - 小さな校正集合から強い4ビットの重みのみの量子化を行う。
- Limitation / attribution: 顕著さの分析や端末上の表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2306.00978](https://arxiv.org/abs/2306.00978)

#### The Era of 1-bit LLMs: All Large Language Models are in 1.58 Bits (Ma et al., 2024)
- discovery_id: `EFF-D135`
- Chronology: 2024年2月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 三値の重み{-1, 0, 1}を使い、3B規模でFP16・BF16と同等のパープレキシティとタスク性能を保ちつつ、遅延・記憶・スループット・エネルギーで利点があると報告する。
  - 1.58ビットのスケーリング則と学習法を定め、学習後に当てはめる4ビット未満の方式に対するネイティブ低ビットの対応物となる。
- Limitation / attribution: スケーリング則の導出は未確認で、研究を超えた産業配備の有無も未確認である。
- Primary URL: [https://arxiv.org/abs/2402.17764](https://arxiv.org/abs/2402.17764)

#### OCP Microscaling (MX) Specification v1.0
- discovery_id: `EFF-D136`
- Chronology: 2023年9月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 32要素ブロックのマイクロスケーリングとE8M0の共有スケールを標準化する。
  - MXFP4が4.25実効ビットのE2M1要素を表すことを定める。
- Limitation / attribution: 仕様PDFは取得しておらず、要素や形式の詳細は確立された水準の記述に限る。
- Primary URL: [https://www.opencompute.org/documents/ocp-microscaling-formats-mx-v1-0-spec-final-pdf](https://www.opencompute.org/documents/ocp-microscaling-formats-mx-v1-0-spec-final-pdf)

#### Microscaling Data Formats for Deep Learning (Rouhani et al., 2023)
- discovery_id: `EFF-D137`
- Chronology: 2023年10月 公開（参照記録: 2026年9月22日）
- Technical points:
  - ブロックごとのスケールを持つ狭い形式を、推論と学習の双方でFP32の置き換えとして評価する。
  - 8ビット未満の生成モデル学習でも精度低下を小さく抑えると報告する。
- Limitation / attribution: 包括的なベンチマーク一式の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2310.10537](https://arxiv.org/abs/2310.10537)

#### vLLM Ascend GLM-5.3-Flash deployment tutorial
- discovery_id: `EFF-D052`
- Chronology: 2026年8月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 量子化されたGLM-5.3-Flash（320B総・18B活性）を、複数トークン予測の推測設定つきで動かす手順を記す。
  - 道具と推論の解析器を備え、NPU基盤への対応がCUDA以外の配備経路を示す（本稿の整理）。
- Limitation / attribution: 手順頁は取得しておらず、記述は要約と補強の範囲に限る。
- Primary URL: [https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/GLM5.3-Flash.html](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/GLM5.3-Flash.html)

#### Unsloth GLM-5.3-Flash local quantization authority (GGUF table, memory-fit guidance)
- discovery_id: `EFF-D164`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - UD-IQ1_Sの93.09GBからBF16の約642GBまでGGUFが利用可能で、量子化ごとの正答率とKLの表、1ビット約100GB・3ビット128から150GBの記憶目安、llama.cppと専用アプリの経路を示す。
  - 専用のllama.cpp分岐で複数トークン予測を実装し、ベンダー測定（B200、UD-IQ1_S、n=2の複数トークン予測最良値）で3.3倍高速と主張するが、独立確認待ちであり、ベンチマーク表は事実として引用しない。
- Limitation / attribution: GGUFの品質数値は提供者側の測定で独立検証がなく、分岐の変更内容も文書の説明を超えて監査していない。
- Primary URL: [https://unsloth.ai/docs/models/glm-5.3-flash](https://unsloth.ai/docs/models/glm-5.3-flash)

## パッケージ 7: 捌きと振り分けを整える
- package_id: `p7-serving-routing`
- drafting_order: 7
- kicker: THEMATIC LINEAGE 7/9 — routing
- deck: 溜め置きと接頭辞の再利用、核と実行基盤、前後段の分離とまとめ、連鎖と振り分けが中心。単体で費用や速さを決めない読み方を示す。
- deck_discovery_ids: EFF-D053, EFF-D054, EFF-D056, EFF-D059, EFF-D154

### Theme at a glance（theme_at_a_glance）
| label | text | discovery_ids |
| --- | --- | --- |
| KVの置き場と再利用 | 区画単位のKV記憶管理、接頭辞の木構造と再利用、要求をまたぐブロック単位の共有を、粒度の違いとして読む。 | EFF-D053, EFF-D054, EFF-D055, EFF-D113 |
| カーネルと基盤 | 復号カーネル、機種向け最適化、製品の実行基盤、共有カーネル、旗艦モデル向け文書を配置の事実として置く。 | EFF-D056, EFF-D057, EFF-D058, EFF-D066, EFF-D078 |
| 前後段の分離とスケジューリング | 前処理と復号の分け置き、グッドプット（遅延制約を満たす処理量）、KVの共有プール、チャンク化した前処理と復号の同居を、費用と遅延の折り合いとして扱う。 | EFF-D059, EFF-D060, EFF-D061, EFF-D062 |
| 連鎖と振り分け | 連鎖と止め手による使い分け、好みデータで学ぶ振り分け、分布ずれによる脆さを、条件と反例つきで並べる。 | EFF-D154, EFF-D155, EFF-D157 |

### narrative_sections
#### KV管理・再利用・カーネル
KVキャッシュの置き方は、サービングのスループットと遅延を大きく左右する。PagedAttentionはKVを非連続のブロックで管理し、断片化を減らして連続バッチ処理を可能にした。ブロック単位の管理は、その後の接頭辞キャッシュ、分離、オフロードの土台になる。vLLMの自動接頭辞キャッシュはブロックのハッシュで要求をまたいでKVを再利用し、SGLangのRadixAttentionは接頭辞を木構造で整理して複数の呼び出しをまたいで共有する。SGLangの論文は、構造化された複数回呼び出しのプログラムで接頭辞を再利用する仕組みと、制約付き生成のための圧縮有限状態機械を提示する。ブロックハッシュと木構造は粒度と管理方法が異なり、一方が他方を包含するわけではない。設計やスケジューリング、実装の詳細、文書の版結びは確認していない。

- discovery_ids: EFF-D053, EFF-D054, EFF-D055, EFF-D113

カーネルと実行基盤の側では、FlashMLAが多頭潜在注意に最適化した復号カーネルであり、V4.1系向けに疎なバックエンドの変種がvLLMで使われる。DeepSeek-ecosystemのFlashMLA-ETAPはH20上でFlashMLA比2.78倍を報告し、安定性を勘定した報告の型を示すが、測定方法の全体は確認しておらず数値は独立検証されていない。TensorRT-LLMはNVIDIAの製品カーネルスタックとしてQwen3.8-Flash-Nextへの対応を記し、FlashInferはページ管理・潜在注意・疎注意・推測復号を覆う共有カーネル基盤を提供する。vLLMのDeepSeek V4.1向け文書は、疎なFlashMLAバックエンド、専門家のFP8送受信経路、DSparkの推測復号クラスを記す。いずれもリポジトリや文書の本文、コード、計測手順、対応版の細部は確認していない。

- discovery_ids: EFF-D056, EFF-D057, EFF-D058, EFF-D066, EFF-D078

#### 前後段の分離とスケジューリング
前処理と復号では計算と記憶の性格が違うため、両者を別の機械プールに分ける発想が生まれる。Splitwiseは前処理と復号を異なる機械群に分け、各段の計算・記憶特性に合うハードウェアへ割り当てる。段を分けるとKVの移転が必要になり、その費用はDistServeやMooncakeなどの分離設計が支払う。DistServeは締切を意識した配置でグッドプットを最適化し、生のスループットではなく遅延制約を満たす処理量を重視する。MooncakeはKVをCPU・DRAM・SSDにまたがる共有プールとして扱い、RDMAで移す分散アーキテクチャを提案する。SARATHIは復号の段をチャンク化した前処理と同居させ、前処理が復号の遅延を押し上げないようにしてパイプラインの泡を埋める。続編のSarathi-Serve（2024年3月4日公開、arXiv:2403.02310）はスループットと遅延のトレードオフへ話を広げる。配置・グッドプット・取決め・評価の全体は確認していない。

- discovery_ids: EFF-D059, EFF-D060, EFF-D061, EFF-D062

#### ルーティングとカスケード
生成そのものを一律に行わない選択肢として、モデルの連鎖と振り分けがある。FrugalGPTは、採点、経路選択、停止判定を組み合わせ、プロンプトの調整や近似、複数モデルの連鎖を使い分ける。論文の表ではデータセットに応じて精度を揃えつつ50%から98%の費用削減を報告し、例としてOVERRULINGでGPT-4比で精度を1%上げつつ費用を73%下げたとされる（表のデータセット条件つき）。価格は入力無料・出力従量のモデルと入出力双方従量のモデルで異なり、価格順位はデータセット依存であるため、古い価格のまま普遍化できない。RouteLLMは、強モデルと弱モデルの間を、好みデータから学んだ勝率予測で振り分ける。6万5千件のArena対比較と12万件のNectar由来の判定データを集め、MMLU・MT-Bench・GSM8Kで評価し、データ汚染の確認も行うが、節約表や経路設計の詳細は未確認である。振り分けの脆さを扱う研究は、分布がずれると好みベースの経路が脆くなり、経路の利得は経路と課題の整合に条件づけられると示す。本稿の対象では、2026年の二次的な統一解説は用いておらず、定式や価格の古さは未確定として残す。

- discovery_ids: EFF-D154, EFF-D155, EFF-D157

### Transition timeline（timeline）
| label | text | discovery_ids |
| --- | --- | --- |
| 2023年 | ページ単位のKV管理、構造化プログラムの接頭辞再利用、前後段の分離、連鎖による費用削減が提示される。 | EFF-D053, EFF-D055, EFF-D059, EFF-D154 |
| 2024年 | グッドプットを意識した分離、KV共有プール、チャンク前処理と復号の同居、好みデータによる振り分けが報告される。 | EFF-D060, EFF-D061, EFF-D062, EFF-D155 |
| 2025年 | MLA復号カーネルの機種別最適化の報告が加わる。 | EFF-D057 |
| 2026年 | 経路の脆さを扱う分析が示される。 | EFF-D157 |

### 単体で費用や速さを決めない（synthesis）
サービングの効率は、KVの記憶管理、接頭辞の再利用、復号カーネル、前後段の分離、スケジューリング、モデルの振り分けが重なって決まる。ページ管理や接頭辞共有は記憶の断片化と重複を減らし、分離は段ごとの特性に装置を合わせる代わりにKV移転の費用を生む。連鎖や振り分けは生成を減らすが、価格の古さと分布のずれに弱い。どれか一つを「高速化」や「費用削減」の代表として扱わない。

- discovery_ids: EFF-D053, EFF-D059, EFF-D154, EFF-D157

条件として、KV設計やスケジューリング、カーネルのコードと計測、対応版、配置・グッドプット・評価の全体、連鎖の定式や価格の古さ、振り分けの節約表は確認していない。速度や費用の数値は独立確認がなく、構成単体で費用や速さを決めない。脆さの条件を外して利得だけを引用しない。

- discovery_ids: EFF-D057, EFF-D061, EFF-D062, EFF-D154

### Claim boundary（reader_claim_boundary）
本節は要旨・文書・リポジトリ記述の範囲で、KV管理、カーネル、分離、振り分けの役割を分ける。コードや計測手順、版の結びつけ、配置・グッドプット・評価表の全体、連鎖の定式や価格の古さ、振り分けの節約表は確認していない。速度や費用の数値は独立確認のない報告であり、単体で速さや費用を決めない。

- discovery_ids: EFF-D053, EFF-D057, EFF-D061, EFF-D062, EFF-D154

### Source-backed Technical Notes（technical_notes）
#### Efficient Memory Management for LLM Serving with PagedAttention (Kwon et al., SOSP'23)
- discovery_id: `EFF-D053`
- Chronology: 2023年9月12日 公開（参照記録: 2026年9月22日）
- Technical points:
  - KVキャッシュを非連続のブロックで管理し、断片化を減らす。
  - 連続バッチ処理を高いスループットで可能にする。
- Limitation / attribution: ブロック表の設計やスループット表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2309.06180](https://arxiv.org/abs/2309.06180)

#### SGLang + RadixAttention (sgl-project)
- discovery_id: `EFF-D054`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - KVの接頭辞を基数木で整理して複数の要求をまたいで再利用し、ページ管理を接頭辞対応の共有へ拡張する。
  - Qwen3.8-Flash-NextやV4.1系の配備経路で初期から使われる実行基盤として記録される。
- Limitation / attribution: リポジトリは取得しておらず、仕組みの記述はSGLang論文（Zhengら、2023年、arXiv:2312.07104）の範囲に限る。
- Primary URL: [https://github.com/sgl-project/sglang](https://github.com/sgl-project/sglang)

#### FlashMLA (DeepSeek MLA decode kernel)
- discovery_id: `EFF-D056`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - 多頭潜在注意に最適化した復号カーネルとして、注意の仕組みと対になるカーネル側を担う。
  - 疎なバックエンドの変種が、V4.1系の復号を推論基盤上で支える。
- Limitation / attribution: カーネルのコードやベンチマーク表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://github.com/deepseek-ai/FlashMLA](https://github.com/deepseek-ai/FlashMLA)

#### Splitwise: Efficient Generative LLM Inference Using Phase Splitting (Patel et al., 2023)
- discovery_id: `EFF-D059`
- Chronology: 2023年11月29日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 前処理と復号を異なる機械群に分ける。
  - 各段の計算と記憶の性格に合うハードウェアへ割り当て、段間のKV移転を伴う。
- Limitation / attribution: 配置の分析や費用表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2311.18677](https://arxiv.org/abs/2311.18677)

#### FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance (Chen et al., 2023)
- discovery_id: `EFF-D154`
- Chronology: 2023年5月9日 公開（参照記録: 2026年11月1日）
- Technical points:
  - 採点、経路選択、停止判定を組み合わせ、プロンプトの調整や近似、複数モデルの連鎖を使い分ける。論文の表では、精度を揃えつつデータセットに応じて50%から98%の費用削減を報告し、OVERRULINGでGPT-4比で精度を1%上げつつ費用を73%下げた例を示す。
  - 入力無料・出力従量と入出力双方従量で価格構造が異なり、予算制約がなくてもモデル選択が効くこと、価格順位がデータセット依存であることを示す。
- Limitation / attribution: 連鎖の最適化の定式は未確認で、価格は構成上古くなる。
- Primary URL: [https://arxiv.org/pdf/2305.05176v1](https://arxiv.org/pdf/2305.05176v1)

#### RouteLLM: Learning to Route LLMs with Preference Data (Ong et al., 2024)
- discovery_id: `EFF-D155`
- Chronology: 2024年6月26日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 強モデル（GPT-4）と弱モデル（Mixtral-8x7B）の間を、好みデータから学んだ Bradley-Terry の勝率予測で問いごとに振り分ける。
  - 6万5千件のArena対比較（64モデル）と12万件のNectar由来GPT-4判定データ（収集費用700ドル）で訓練し、MMLU・MT-Bench・GSM8Kで評価し、データ汚染の確認も行う。
- Limitation / attribution: 節約や結果の表は未抽出で、経路設計のアブレーションも未確認である。好みデータの古さが経路の一般化を制限する点を残す。
- Primary URL: [https://arxiv.org/abs/2406.18665](https://arxiv.org/abs/2406.18665)

#### Router-LLM fragility analysis (EACL 2026 Findings)
- discovery_id: `EFF-D157`
- Chronology: 2026年3月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 好みに基づく経路は分布がずれると脆くなる。
  - 振り分けの利得は経路と課題の整合に条件づけられる。
- Limitation / attribution: 会議録（EACL 2026 Findings）の要約範囲であり、掲載先は個別著者名ではなく、著者情報は取得範囲外で確認していない。本文の全体も確認していない。脆さの条件は要約の範囲に限る。
- Primary URL: [https://aclanthology.org/2026.findings-acl.1199.pdf](https://aclanthology.org/2026.findings-acl.1199.pdf)

#### SGLang: Efficient Execution of Structured Language Model Programs (Zheng et al., 2023)
- discovery_id: `EFF-D055`
- Chronology: 2023年12月18日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 構造化された複数回呼び出しのプログラムで接頭辞を再利用する基数注意と、制約付き生成のための圧縮有限状態機械を導入する。
  - プログラム水準の再利用が、エージェント型の複数呼び出しで生じる提供の無駄に直接働く。
- Limitation / attribution: スケジューラ設計や速度表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2312.07104](https://arxiv.org/abs/2312.07104)

#### vLLM Automatic Prefix Caching (documentation)
- discovery_id: `EFF-D113`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - ブロックのハッシュを通じて要求をまたいでKVブロックを再利用する、ブロック粒度の接頭辞共有を記す。
  - ハッシュによるブロック粒度は、基数木による接頭辞管理と構造が異なり、どちらかが他方を包含しない。
- Limitation / attribution: 文書頁は取得しておらず、仕組みの記述は確立された役割の範囲に限る。
- Primary URL: [https://docs.vllm.ai/en/latest/features/automatic_prefix_caching/](https://docs.vllm.ai/en/latest/features/automatic_prefix_caching/)

#### FlashMLA-ETAP: MLA inference on H20 (2025)
- discovery_id: `EFF-D057`
- Chronology: 2025年6月19日 公開（参照記録: 2026年9月22日）
- Technical points:
  - H20上での多頭潜在注意の推論で、FlashMLA比2.78倍を報告する。
  - 安定性を勘定に入れた報告の型を、提供者に近い数値が比較される際の基準として提示する（本稿の整理）。
- Limitation / attribution: 測定方法の全体は確認しておらず、数値は独立検証されていない。
- Primary URL: [https://arxiv.org/abs/2506.01969](https://arxiv.org/abs/2506.01969)

#### TensorRT-LLM (NVIDIA production kernel stack)
- discovery_id: `EFF-D058`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - NVIDIAの製品カーネルスタックとして、Qwen3.8-Flash-Nextへの初期対応を提供する。
  - vLLMやSGLangの経路と並ぶQwen系の配備可能性の一翼を担う。
- Limitation / attribution: リポジトリは取得しておらず、対応版の詳細は未確認である。
- Primary URL: [https://github.com/NVIDIA/TensorRT-LLM](https://github.com/NVIDIA/TensorRT-LLM)

#### FlashInfer (AI kernels for LLM serving)
- discovery_id: `EFF-D066`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - ページ管理、多頭潜在注意、疎注意、推測復号の経路を覆う共有カーネル基盤を提供する。
  - 共有基盤が、複数のサービング技法を一つのスタックで組み合わせる理由を説明する。
- Limitation / attribution: カーネルのコードや対応範囲の行列は確認しておらず、性能数値は引用しない。
- Primary URL: [https://github.com/flashinfer-ai/FlashInfer](https://github.com/flashinfer-ai/FlashInfer)

#### vLLM deepseek_v41 model code docs
- discovery_id: `EFF-D078`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - FlashMLAの疎なバックエンドと専門家のFP8送受信経路を記す。
  - DSparkの推測復号クラスをV4.1系のサービング向けに記す。
- Limitation / attribution: 文書頁は別途取得しておらず、記述は処方の記録と要約による補強の範囲に限る。
- Primary URL: [https://docs.vllm.ai/en/latest/api/vllm/models/deepseek_v41/](https://docs.vllm.ai/en/latest/api/vllm/models/deepseek_v41/)

#### DistServe: Disaggregating Prefill and Decoding for Goodput-optimized LLM Serving (Zhong et al., 2024)
- discovery_id: `EFF-D060`
- Chronology: 2024年1月18日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 前処理と復号を分離する。
  - 遅延の制約を意識した配置で、生のスループットではなくグッドプット（遅延制約を満たす処理量）を最適化する。
- Limitation / attribution: 配置のアルゴリズムやグッドプットの表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2401.09670](https://arxiv.org/abs/2401.09670)

#### Mooncake: A KVCache-centric Disaggregated Architecture for LLM Serving (Qin et al., 2024)
- discovery_id: `EFF-D061`
- Chronology: 2024年6月24日 公開（参照記録: 2026年9月22日）
- Technical points:
  - KVキャッシュをCPU・DRAM・SSDにまたがる共有プールへ分離し、RDMAで移す。
  - KVを分散資源として扱う。
- Limitation / attribution: 分離の手順や評価の本文全体は確認しておらず、要旨・身元記録の範囲に限る。掲載URLは本稿が参照した原典のURLであり、書誌側の正規URLが別資料を指す件は修正を保留している。
- Primary URL: [https://arxiv.org/abs/2407.00079](https://arxiv.org/abs/2407.00079)

#### SARATHI: Efficient LLM Inference by Piggybacking Decodes with Chunked Prefills (Agrawal et al., 2023)
- discovery_id: `EFF-D062`
- Chronology: 2023年8月31日（SARATHI）と2024年3月4日（Sarathi-Serve）公開（参照記録: 2026年9月22日）
- Technical points:
  - SARATHIは復号の段をチャンク化した前処理と同居させ、前処理が復号の遅延を押し上げないようにしてパイプラインの泡を埋める。
  - 続編のSarathi-Serve（2024年3月4日公開、arXiv:2403.02310）が、サービングのスループットと遅延のトレードオフへ議論を広げる。
- Limitation / attribution: チャンク化のアルゴリズムやトレードオフ分析、評価の本文全体は確認しておらず、要旨・身元記録の範囲に限る。掲載URLは本稿が参照した原典（SARATHI）のURLであり、書誌側の正規URLが別資料を指す件は修正を保留している。
- Primary URL: [https://arxiv.org/abs/2308.16369](https://arxiv.org/abs/2308.16369)
- 関連URL:
  - [Taming Throughput-Latency Tradeoff in LLM Inference with Sarathi-Serve (Agrawal et al.)](https://arxiv.org/abs/2403.02310) — Unknown — 2026-09-22 — key: `s64123ef7892ed4046e6d2cbef0ef350f0285eee4fe0826508a8060ccaf8e0d77` / discovery_id: `EFF-D062`

## パッケージ 8: 作らずに済ませる特化
- package_id: `p8-specialization-jev`
- drafting_order: 8
- kicker: THEMATIC LINEAGE 8/9 — jev
- deck: 型付きの出力と並列の試し、応答の速さと価格の言い回し、別名と利用の上限が中心。生成を避ける選択肢として条件つきで読む。
- deck_discovery_ids: EFF-D070, EFF-D071, EFF-D141

### Theme at a glance（theme_at_a_glance）
| label | text | discovery_ids |
| --- | --- | --- |
| 特化という選択 | すべてを生成で解かず、型付きの決定を直接返す特化モデルの考え方を、提供者の説明と限界つきで置く。 | EFF-D070, EFF-D071 |
| 名称と上限の読み方 | 別名が版付き識別子に解けること、履歴上の1.13系の配信版、利用上限と学習への扱いを、実測と混同せずに読む。 | EFF-D141 |

### narrative_sections
#### 生成を避けるという設計選択
すべての課題を自由な文章生成で解くのではなく、機械が直接使える型付きの決定を返す特化モデルという選択肢がある。TypeSafeの公開告知は、自動化に焦点を当てた新しいスタックとして、新しいモデル構成、効率のための並列サンプラ、Reinforcement Learning for Calibrated Decisions（RLCD）と呼ぶ学習法を掲げる。しかしRLCDの内部手順は開示されておらず、構成の詳細はサンプラと出力の意味の範囲に限られる。告知は応答時間70から500ミリ秒、ホームページ上の193.6倍高速・444.6倍安価といった提供者側の主張を示すが、ページ自身が上位の利得や評価環境、比較対象の偏りに関する注意を記しており、独立した再現はない。これらは提供者の表明として扱い、実測の性能や価格として引用しない。

- discovery_ids: EFF-D070

概念の文書は、System Oneモデルをソフトウェアが直接使える速く構造化された決定を作るモデル群と説明し、較正は予測群の単位で測られ、個々の回答の正しさを保証しないと注意する。またJevが受け付ける入力はテキストのみと記される。これらは提供者文書の記述であり、振る舞いの較正品質や日本語を含む多言語の精度を独立に確かめたものではない。API仕様の詳細と較正の実測は本稿の対象外であり、保存版にない項目は現在版・過去へ投影しない。

- discovery_ids: EFF-D071

#### Jev 1.13の別名・利用上限・適用条件
Jevの公式モデルページは、2026年9月20日20時50分53秒UTCに配信された保存版では1.13.0のみを示し、二つの別名がいずれも1.13.0に解ける。別名は版付きモデル識別子に解決される名前である。参照記録日（2026年11月6日）には1.14.0へのずれが観測されるが、これは対象時点の後であり、過去の配信版へ投影しない。

- discovery_ids: EFF-D141

同じページの利用上限は、毎秒25万トークン・毎分1200リクエストというプラットフォーム側の上限であり、測定された処理能力ではない。またJevは顧客データで微調整やLoRA適応を行わず、共有の重みを使い、領域の違いは状態で扱うと記される。振る舞いが文書の上限を守るかは独立に確認されておらず、非英語やCJKでは精度が明示的に弱く、自前の内容で試すよう注意されている。

- discovery_ids: EFF-D141

### Transition timeline（timeline）
| label | text | discovery_ids |
| --- | --- | --- |
| 2026年9月15日 | System OneモデルとJevの公開告知が出される。 | EFF-D070 |
| 2026年9月20日 | Jev 1.13.0のみのモデルページ配信版が記録され、別名はいずれも1.13.0に解ける。 | EFF-D141 |
| 2026年9月21日 | 概念文書と公開告知の保存版が配信される。 | EFF-D071, EFF-D070 |

### 条件つきで読む特化（synthesis）
特化モデルは、分類・経路選択・構造化された確率的決定のように、トークン生成を必要としない課題を切り出す選択肢になる。ただし提供者の速度・価格・精度の主張は独立に再現されておらず、RLCDの内部も非開示である。Jev 1.13の別名と利用上限は提供者文書の記述で、上限は処理能力の実測ではない。非英語の弱さ、較正の群単位の注意、API仕様や較正実測の未取得を条件として保つ。

- discovery_ids: EFF-D070, EFF-D071, EFF-D141

本稿では、公開された提供者文書の範囲を超えて性能や適用範囲を一般化しない。現在の版のずれを過去の記述に混ぜず、未取得の契約や較正の内容を推測で補わない。

- discovery_ids: EFF-D070, EFF-D071, EFF-D141

### Claim boundary（reader_claim_boundary）
本節は提供者文書の保存版と公開告知の範囲に限定される。速度・価格・精度の独立再現はなく、RLCDの内部手順は非開示である。較正の品質や非英語の精度は独立に確認されておらず、API仕様の詳細と較正の実測は本稿の対象外であり、保存版にない項目は現在版・過去へ投影しない。

- discovery_ids: EFF-D070, EFF-D071, EFF-D141

Jevの別名と版の記述は2026年9月20日に配信された1.13.0のみの保存版に基づき、参照記録日（2026年11月6日）の1.14.0へのずれは対象時点の後であり、過去に投影しない。毎秒25万トークン・毎分1200リクエストはプラットフォームの利用上限であり、処理能力の実測ではない。

- discovery_ids: EFF-D141

### Source-backed Technical Notes（technical_notes）
#### Introducing System One Models & Jev (TypeSafe launch, 2026-09-15)
- discovery_id: `EFF-D070`
- Chronology: 2026年9月15日の公開告知に基づく提供者ブログの2026年9月21日03時30分22秒UTC配信版（参照記録: 2026年11月6日）
- Technical points:
  - 自動化に焦点を当てた新しいスタックとして、新しいモデル構成、効率のための並列サンプラ、Reinforcement Learning for Calibrated Decisions（RLCD）と呼ぶ学習法を掲げる。RLCDの内部手順は開示されておらず、名前だけが示される。
  - 応答時間70から500ミリ秒、ホームページ上の193.6倍高速・444.6倍安価などの提供者側の主張を示す。ページ自身が上位の利得、評価環境、比較対象の偏りに関する注意を記している。
- Limitation / attribution: 速度・価格・正確さの独立した再現はなく、RLCDの内部は非開示である。2026年9月21日の保存版（公開告知は9月15日）に基づく提示であり、その後の版へ投影しない。
- Primary URL: [https://typesafe.ai/blog/introducing-system-one-models-and-jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev)

#### TypeSafe docs: System One concepts + Introduction
- discovery_id: `EFF-D071`
- Chronology: 2026年9月21日04時13分55秒UTC配信の提供者文書の保存版（文書更新日は2026年9月17日、参照記録: 2026年11月6日）
- Technical points:
  - System Oneモデルを、ソフトウェアが直接使える速く構造化された決定を作るモデル群と説明する。
  - 較正は予測群の単位で測られ、個々の回答が正しいことを保証しないと注意する。Jevが受け付ける入力はテキストのみと記す。
- Limitation / attribution: 振る舞いの較正品質や非英語の精度は独立に確認されていない。API仕様の詳細と較正の実測は本稿の対象外であり、保存版に現れない項目は現在版・過去へ投影しない。
- Primary URL: [https://docs.typesafe.ai/concepts/system-one](https://docs.typesafe.ai/concepts/system-one)

#### Jev 1.13 official Models page (docs.typesafe.ai/models)
- discovery_id: `EFF-D141`
- Chronology: 2026年9月20日20時50分53秒UTC配信の提供者モデルページ保存版（1.13.0のみの時期、参照記録: 2026年11月6日）
- Technical points:
  - 別名は版付きのモデル識別子に解決される名前である。保存版の時期は1.13.0のみで、二つの別名はいずれも1.13.0に解ける。参照記録日（2026年11月6日）には1.14.0へのずれが観測されるが、対象時点の後であり過去へ投影しない。
  - 毎秒25万トークン・毎分1200リクエストはプラットフォーム側の利用上限であり、測定された処理能力ではない。Jevは顧客データで微調整やLoRA適応を行わず、共有の重みを使い、領域の違いは状態で扱うと記す。
- Limitation / attribution: 文書の上限を守る振る舞いは独立に確認されておらず、非英語やCJKでは精度が明示的に弱く、自前の内容で試すよう注意されている。2026年9月20日の配信版（1.13.0のみ）に限定し、参照記録日（2026年11月6日）の1.14.0へのずれは対象時点の後として過去へ投影しない。
- Primary URL: [https://docs.typesafe.ai/models](https://docs.typesafe.ai/models)

## パッケージ 9: 旗艦と計り方を整える
- package_id: `p9-capstones-measurement`
- drafting_order: 9
- kicker: THEMATIC LINEAGE 9/9 — measurement
- deck: V4.1系の配置と来歴、種目別の指標と妥当性、計測の道具の使い分けが中心。順位づけでなく条件の読み方を示す。
- deck_discovery_ids: EFF-D030, EFF-D032, EFF-D093, EFF-D119

### Theme at a glance（theme_at_a_glance）
| label | text | discovery_ids |
| --- | --- | --- |
| 旗艦の配置と来歴 | V4.1系モデルカード、V3.2の発表、Qwenのブログとn-gram表、GLMのカードと文書を、版と条件つきで並べる。 | EFF-D030, EFF-D032, EFF-D081, EFF-D126, EFF-D145, EFF-D130, EFF-D131 |
| ベンチマークの分類と妥当性 | 広い知識、科学、試験、コード、課題解決、道具呼び出し、対話、長文脈の指標を、分割・版・評価スキャフォールド・検証の条件とともに読む。 | EFF-D088, EFF-D089, EFF-D090, EFF-D091, EFF-D092, EFF-D093, EFF-D094, EFF-D095, EFF-D096, EFF-D098 |
| 効率計測の型 | シナリオと到着過程、遅延境界、出力速度・初動・間隔・要求処理、評価ハーネス、透明性報告を、数値を比べる前提として置く。 | EFF-D118, EFF-D119, EFF-D121, EFF-D122 |

### narrative_sections
#### 2026年型フラッグシップの配置と来歴
DeepSeek-V4.1-Flashのモデルカードは、552Bの基幹に196BのEngram表を加える構成、符号化（前処理）8B・復号（デコード）16Bを活性化する方式、CSA2の疎な注意、FP4のKVをトークン当たり890バイトで持つ設計、SWAの有界再生、DSparkの草案を記す。MXFP4の専門家、MXFP8、FP4 KVといった精度・形式の結びつけは配信要件を決め、B200級の装置条件に依存する。ただし履歴上のREADME範囲で確認された内容であり、現在のカードのずれや図ごとの特定は未確定である。

- discovery_ids: EFF-D030

V3.2-Expの公式発表の告知本文は2025年9月29日の日付と告知内容の範囲で確認され、V3.1-Terminusを土台としてDeepSeekのDSAを初採用し、長文脈の学習と推論を速く効率化すると告知した。アプリ・ウェブ・APIで提供され、オープンな公開としてHugging Faceの重み、GitHubの技術報告、TileLangとCUDAのカーネルを記し、API価格を50%以上下げたことも示す。ここでは発表の告知範囲だけを扱い、索引器の式や同等性の検証手順は別の技術報告に属する。別系統のV3.2-Exp告知・API文書は検索要約の範囲で、本文は確認していない補足記録として扱う。

- discovery_ids: EFF-D032, EFF-D126

Qwen側では、公式ブログが4方面の改良として微小ブロックの疎な注意、Muonの割り当て、スケーリング則の再調整を掲げるが、ブログ本文は取得しておらず、提供者の枠組みとして扱う。リポジトリが示すn-gram表は層ごとに51Bの表をホスト側でハッシュして参照するものである。本稿の系譜整理ではEngramからの派生を述べた記述は探索範囲で見つかっていないとし、両者を計算と記憶の圧力への並行・未解決の応答として扱う（網羅的な探索は主張しない）。GLM-5.3-Flashのモデルカードは2602.15763系のタグ、MIT許諾、fp8版のglm5_next構成タグとBF16版を示すが、カード本文は取得しておらず、性能・改良の文言は二次情報として数値に使わない。Z.aiの開発者文書はGLM-5.3比で注意計算を3.01分の1、KVを4.44分の1と記すが、測定条件は未取得であり、Hugging Faceのtransformers GLM5-next文書にある同種の提供者相対値（3.0倍・4.4倍）とは同一測定条件か未確認として併記するに留める。

- discovery_ids: EFF-D081, EFF-D145, EFF-D130, EFF-D131

#### ベンチマークの分類と妥当性
評価の土台として、まず知識・科学・試験・コード・課題解決の指標を整理する。MMLU-Proは選択肢を増やして推論を重視する方向へ改訂され、GPQAは専門家が作る科学の問題集でDiamond・Main・Extendedの分割を持つ。Humanity's Last Examは既存試験の飽和への応答として作られ、公開・非公開の試験設計を採る。LiveCodeBenchは時系列窓つきで問題を継続的に集め、コード生成・修正・実行を覆う。SWE-benchは実在するGitHub課題をPythonリポジトリで解かせ、テストで検証するが、課題の破損や仕様不足といった妥当性の限界が、検証済み版やPro版の再設計を動機づけた。

- discovery_ids: EFF-D088, EFF-D089, EFF-D090, EFF-D091, EFF-D092

新しい課題集では、飽和と汚染への対処が前面に出る。SWE-bench Proは41リポジトリにまたがる1865問を人手で検証し、公開・商用・非公開の分割と汚染対策を備える。論文（v2全文HTMLを参照）は公開セットで最先端モデルの正答率が45%未満にとどまり、SWE-bench Verifiedの70%超と差が出ることを報告し、追補のSWE-Bench Pro Verified（arXiv:2609.08149）は731問で改ざん対策と機械支援のふるい分けを加えるとされるが、本文は本稿の取得範囲外である。Terminal-Bench 2.0は最終コンテナ状態を結果重視のテストで確かめる89問の端末課題を持ち、最先端モデルでも65%未満と報告する。名前が同じでも版が違えば契約が違うという例である。BFCLは道具・関数呼び出しをライブ更新の順位表で測り、解析器依存が測定対象の一部になる。tau-benchは道具・モデル・利用者の相互作用を反復試行のpass^k一貫性で測る。RULERは検索・多段・集約・質問応答を伸びる文脈長で評価し、公称の文脈長と実効文脈長を区別する。いずれも本文・課題集・採点手順の全体は確認していない。

- discovery_ids: EFF-D093, EFF-D094, EFF-D095, EFF-D096, EFF-D098

#### 効率計測と報告の型
効率の数値を比べるには、モデル名だけでなく、シナリオと到着過程、遅延境界、システム構成、ハーネス、版を結びつける必要がある。MLPerf Inferenceはサーバ・単一ストリーム・複数ストリーム・オフラインの監査対象シナリオを定め、到着過程と遅延境界、システム同一性の規則を持つ。シナリオの結びつけがなければ、二つの推論数値は比較できない。

- discovery_ids: EFF-D118

生成の計測では、GenAI-Perfが出力トークンのスループット、初回トークンまでの時間、トークン間遅延、要求スループットを、指定した同時数や負荷の下で測り、画面の表に加えてCSVやJSONで記録する。文書はGenAI-Perfを新しい計測のためにAIPerfへ置き換える途上にあるとし、本稿の参照範囲ではAIPerfの単独製品面を確認できていない。精度側の評価では、EleutherAIの評価ハーネスが課題を標準化し、ハーネスの同一性を数値の一部にする。HELMはシナリオと指標と適応の透明な報告を重ね、広い主張の再現性の錨にする。いずれもリポジトリや課題設定の全体、計測手順の細部は確認していない。

- discovery_ids: EFF-D119, EFF-D121, EFF-D122

### Transition timeline（timeline）
| label | text | discovery_ids |
| --- | --- | --- |
| 2023–2024年 | 科学・コード・実務課題の評価セットが再設計され、分割・時系列窓・検証済み版の考え方が整う。 | EFF-D089, EFF-D092, EFF-D088, EFF-D091, EFF-D090, EFF-D096, EFF-D098, EFF-D122 |
| 2025年 | V3.2-Expの発表とAPI価格の引き下げ、SWE-bench Proの提案が示される。 | EFF-D032, EFF-D126, EFF-D093 |
| 2026年 | V4.1系カード、QwenとGLMの告知・文書、Terminal-Bench 2.0などが並ぶ。 | EFF-D030, EFF-D081, EFF-D145, EFF-D130, EFF-D131, EFF-D094 |

### 順位ではなく条件を読む（synthesis）
2026年型の旗艦は、注意、精度、復号、提供の工夫を集めた実装であり、単独の頂点ではない。V4.1系のモデルカード、V3.2の発表、Qwenのブログとn-gram表、GLMのカードと文書は、それぞれ異なる文書面と条件で記述されている。比較する際は、報告の範囲、版、精度形式、評価スキャフォールド、分割、ハーネスを揃え、公開・商用・非公開の数値を混ぜない。横断的な順位づけや条件を無視した比較は行わない。

- discovery_ids: EFF-D030, EFF-D032, EFF-D081, EFF-D130

条件として、旗艦の報告は要旨やモデルカード、文書の範囲に留まり、図ごとの数値、評価スキャフォールド設定、ハーネスや版の結びつけは未確認である。評価セットの本文・課題集・採点手順の全体も確認しておらず、数値の比較は行わない。計測道具の後継の単独の姿や、提供者相対の比率の測定条件も未確定として残す。

- discovery_ids: EFF-D030, EFF-D093, EFF-D119, EFF-D131

### Claim boundary（reader_claim_boundary）
本節はモデルカード、発表、ブログ、開発者文書、論文の要旨・節の範囲に限定される。履歴READMEや図ごとの特定、評価スキャフォールド・ハーネス・版の結びつけ、測定条件、課題集や採点手順の全体は確認していない。公開・商用・非公開の数値を混ぜず、横断的な順位づけは行わない。

- discovery_ids: EFF-D030, EFF-D032, EFF-D093, EFF-D119

V3.2-Expの発表は告知の範囲で扱い、索引器の式や同等性の検証手順は別資料に属する。SWE-bench Pro、Terminal-Bench、RULER等の原典URLは出典一覧のとおり参照した版を用いる。後継の計測道具の単独の姿は未確認のまま残す。本版で扱わない他系統のモデルは機構の寄与が未確認のため対象外とする。

- discovery_ids: EFF-D032, EFF-D093, EFF-D094, EFF-D098, EFF-D119

### Source-backed Technical Notes（technical_notes）
#### deepseek-ai/DeepSeek-V4.1-Flash model card (Hugging Face)
- discovery_id: `EFF-D030`
- Chronology: 2026年9月10日公開（履歴README、commit dba1be0、参照記録: 2026年11月1日）
- Technical points:
  - 552Bの基幹に196BのEngram表を加えるチェックポイントとして、符号化（前処理）8B・復号（デコード）16Bを活性化する構成、CSA2の疎な注意、トークン当たり890バイトのFP4 KV、SWAの有界再生、DSparkの草案を記す。
  - MXFP4の専門家、MXFP8、FP4 KVといった精度・形式の結びつけが配備要件を決め、FP4経路ではB200級の装置条件に依存する。
- Limitation / attribution: 履歴上のREADME（commit dba1be0）の範囲で確認された内容で、現在のカードのずれや図ごとの特定は未確認である。
- Primary URL: [https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/raw/dba1be0a40aa45a94ad051997016db3960a90277/README.md](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/raw/dba1be0a40aa45a94ad051997016db3960a90277/README.md)

#### Introducing DeepSeek-V3.2-Exp (DeepSeek official launch, 2025-09-29)
- discovery_id: `EFF-D032`
- Chronology: 2025年9月29日の公式発表（告知本文の日付、参照記録: 2026年9月22日）
- Technical points:
  - 公式発表の告知本文は2025年9月29日の告知として、V3.1-Terminusを土台にDeepSeekのDSAを初採用し、長文脈の学習と推論を効率化すると記す。アプリ・ウェブ・APIで提供される。
  - オープンな公開としてHugging Faceの重み、GitHubの技術報告、TileLangとCUDAのカーネルを記し、API価格を50%以上下げたことを示す。
- Limitation / attribution: 発表の告知範囲だけを扱い、索引器の式や同等性の検証手順は別の技術報告に属する。掲載URLは公式発表頁のURLであり、書誌側の正規URLがトップページのみの件は修正を保留している。
- Primary URL: [https://www.deepseek.com/en/news/v3-2-exp/](https://www.deepseek.com/en/news/v3-2-exp/)

#### SWE-Bench Pro: Can AI Agents Solve Long-Horizon Software Engineering Tasks? (Deng et al.)
- discovery_id: `EFF-D093`
- Chronology: 2025年9月21日公開（書誌同定はarXiv:2509.16941、本文はv2全文HTML、参照記録: 2026年9月22日）
- Technical points:
  - 41リポジトリにまたがる1865問を人手で検証し、公開・商用・非公開の分割と汚染対策、人手による補強を備える課題集を提案する。
  - 論文（v2全文HTMLを参照）は公開セットで最先端モデルの正答率が45%未満、SWE-bench Verifiedで70%超と報告する。追補のSWE-Bench Pro Verified（arXiv:2609.08149）は731問で改ざん対策と機械支援のふるい分けを加えるとされるが、本文は本稿の取得範囲外である。
- Limitation / attribution: 本文の節単位の確認は未了で、公開・商用・非公開の数値を混ぜてはならず、図ごとの評価スキャフォールドの特定も未確認である。掲載URLは本稿が参照した原典（書誌同定）のURLであり、書誌側の正規URLが別資料を指す件は修正を保留している。
- Primary URL: [https://arxiv.org/abs/2509.16941](https://arxiv.org/abs/2509.16941)
- 関連URL:
  - [SWE-Bench Pro full text v2 (results: public/commercial splits, frontier <45% Pass@1)](https://arxiv.org/html/2509.16941v2) — Unknown — 2026-09-22 — key: `s91fd769ecc16a3feed2be1473383dbf383506e3aae075ad42df40caebf04345b` / discovery_id: `EFF-D093`

#### GenAI-Perf — NVIDIA Triton Inference Server (tooling docs)
- discovery_id: `EFF-D119`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - 出力トークンのスループット、初回トークンまでの時間、トークン間遅延、要求スループットを、指定した同時数や負荷の下で測り、画面の表に加えてCSVやJSONで記録する。
  - 取得した文書はGenAI-Perfを新しい計測のためにAIPerfへ置き換える途上にあり、本稿の参照範囲ではAIPerfの単独製品面を確認できていない。
- Limitation / attribution: リポジトリの取得や複製は行っておらず、指標の意味は文書に依存する。後継製品の同一性は未確認である。
- Primary URL: [https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/perf_analyzer/genai-perf/README.html](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/perf_analyzer/genai-perf/README.html)

#### Qwen3.8-Flash-Next official blog (Qwen)
- discovery_id: `EFF-D081`
- Chronology: 2026年8月 公開（参照記録: 2026年9月22日）
- Technical points:
  - 公式ブログは4方面の改良として、微小ブロックの疎な注意を掲げる。
  - 同じブログは直交化更新の割り当てとスケーリング則の再調整も掲げる（提供者のブログ記述、本文未取得）。
- Limitation / attribution: ブログ本文は取得しておらず、記述は要約と後続の技術報告による補強の範囲に限る。提供者の改良表現は測定事実として引用しない。
- Primary URL: [https://qwen.ai/blog?id=qwen3.8-flash-next](https://qwen.ai/blog?id=qwen3.8-flash-next)

#### DeepSeek-V3.2-Exp launch + API docs (DSA debut, 50%+ price cut)
- discovery_id: `EFF-D126`
- Chronology: 2025年9月29日 公開（参照記録: 2026年9月22日）
- Technical points:
  - V3.2-Expの発表は、疎な注意（DSA）の採用、API価格の50%以上の引き下げ、アプリ・ウェブ・APIでの提供を告知する。
  - Hugging Faceの重み、GitHubの技術報告、TileLangとCUDAのカーネルのオープンな公開を記す。
- Limitation / attribution: 発表とAPI文書は検索の要約の範囲で、本文は確認していない。数値や価格は告知・要約の水準として扱う。
- Primary URL: [https://deepseek.com/en/news/v3-2-exp](https://deepseek.com/en/news/v3-2-exp)

#### QwenLM/Qwen3.8-Flash-Next (GitHub repository)
- discovery_id: `EFF-D145`
- Chronology: 2026年8月 公開（参照記録: 2026年9月22日）
- Technical points:
  - Qwen3.8-Flash-Nextは層ごとに51Bのn-gram表をホスト側ハッシュで参照する（構成は技術報告と移植範囲で裏づけ）。
  - 本稿の系譜整理では、Engramからの派生を述べた記述は探索範囲で見つかっておらず、両者を並行・未解決の応答として扱う。
- Limitation / attribution: 網羅的な派生記述の探索は主張せず、Qwen側の由来文書は対象時点の後に現れる可能性がある。リポジトリは取得していない。
- Primary URL: [https://github.com/QwenLM/Qwen3.8-Flash-Next](https://github.com/QwenLM/Qwen3.8-Flash-Next)

#### zai-org/GLM-5.3-Flash model card (Hugging Face)
- discovery_id: `EFF-D130`
- Chronology: 2026年8月 公開（参照記録: 2026年9月22日）
- Technical points:
  - チェックポイントの同一性として、2602.15763系の来歴タグと、glm5_next構成タグを持つfp8版を固定する。
  - MIT許諾とBF16版の兄弟を記す。
- Limitation / attribution: カード頁は取得しておらず、同一性の事実は要約の範囲に限る。カード上の改良やベンチマークの文言は二次情報として扱い、事実としては引用しない。
- Primary URL: [https://huggingface.co/zai-org/GLM-5.3-Flash](https://huggingface.co/zai-org/GLM-5.3-Flash)

#### Z.ai developer docs: GLM-5.3-Flash overview
- discovery_id: `EFF-D131`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - Z.aiの開発者文書は、GLM-5.3-FlashについてGLM-5.3比で注意計算を3.01分の1、KVを4.44分の1と記す。
  - Hugging Faceのtransformers GLM5-next文書にある3.0倍・4.4倍の同種の提供者相対値とは、同一測定条件か未確認として併記する。
- Limitation / attribution: 文書頁は取得しておらず、測定条件は未確認である。数値は提供者相対の比率として扱う。
- Primary URL: [https://docs.z.ai/guides/vlm/glm-5.3-flash](https://docs.z.ai/guides/vlm/glm-5.3-flash)

#### MMLU-Pro (Wang et al., 2024)
- discovery_id: `EFF-D088`
- Chronology: 2024年6月13日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 選択肢を増やして推論を重視する方向へMMLUを改訂する。
  - 広い知識の種目として設計されたベンチマークである。
- Limitation / attribution: 課題の作製詳細や選択肢数の表の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2406.01574](https://arxiv.org/abs/2406.01574)

#### GPQA: A Graduate-Level Google-Proof Q&A Benchmark (Rein et al., 2023)
- discovery_id: `EFF-D089`
- Chronology: 2023年11月29日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 専門家が作る科学の質問集である。
  - Diamond・Main・Extendedの分割を持ち、分割ごとに作製の厳しさが異なる。
- Limitation / attribution: 作製手順の本文は確認しておらず、数値は引用しない。分割とハーネスを明記しない点数は比較できない。
- Primary URL: [https://arxiv.org/abs/2311.12022](https://arxiv.org/abs/2311.12022)

#### Humanity's Last Exam (Phan et al., 2025)
- discovery_id: `EFF-D090`
- Chronology: 2025年1月24日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 既存の試験が飽和した後の受け皿として作られた先端向けの試験である。
  - 公開・非公開の試験設計を採る。
- Limitation / attribution: 質問収集の手順の本文は確認しておらず、本稿では数値を引用しない。
- Primary URL: [https://arxiv.org/abs/2501.14249](https://arxiv.org/abs/2501.14249)

#### LiveCodeBench: Holistic and Contamination Free Evaluation of LLMs for Code (Jain et al., 2024)
- discovery_id: `EFF-D091`
- Chronology: 2024年3月15日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 時系列の窓つきで問題を継続的に集め、汚染に対抗する。
  - コード生成・修正・実行を覆い、引用には時系列窓の固定を要する。
- Limitation / attribution: 公開手順の本文は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2403.07974](https://arxiv.org/abs/2403.07974)

#### SWE-bench: Can Language Models Resolve Real-World GitHub Issues? (Jimenez et al., 2023)
- discovery_id: `EFF-D092`
- Chronology: 2023年10月10日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 実在するGitHubの課題をPythonリポジトリで解かせ、テストに基づく検証で評価する。
  - 課題の破損や仕様不足といった基礎セットの妥当性の限界が、検証済み版やPro版の再設計を動機づける。
- Limitation / attribution: 課題収集の手順の本文は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2310.06770](https://arxiv.org/abs/2310.06770)

#### Terminal-Bench 2.0: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces (Merrill et al.)
- discovery_id: `EFF-D094`
- Chronology: 2026年1月17日 公開（参照記録: 2026年9月22日）
- Technical points:
  - Terminal-Bench 2.0は、最終コンテナ状態を結果重視のテストで確かめる89問の難しい端末課題でエージェントを評価する。
  - 最先端モデルでも正答率は65%未満と報告する（論文要旨・身元記録の範囲）。
- Limitation / attribution: 2.0の本文全体と1.x系の元のIDは未確認である。名前が同じでも版が違えば契約が異なるため、版の区別を保つ。掲載URLは本稿が参照した原典のURLであり、書誌側の正規URLが別資料を指す件は修正を保留している。
- Primary URL: [https://arxiv.org/abs/2601.11868](https://arxiv.org/abs/2601.11868)

#### BFCL / Berkeley Function-Calling Leaderboard (Gorilla repo)
- discovery_id: `EFF-D095`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - 道具・関数呼び出しをライブ更新の順位表で評価する。
  - 解析器への依存が測定対象の一部になる。
- Limitation / attribution: リポジトリと論文は確認しておらず、数値は引用しない。
- Primary URL: [https://github.com/ShishirPatil/gorilla](https://github.com/ShishirPatil/gorilla)

#### tau-bench: A Benchmark for Tool-Agent-User Interaction (Yao et al., 2024)
- discovery_id: `EFF-D096`
- Chronology: 2024年6月20日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 道具・エージェント・利用者の相互作用を測る。
  - 反復試行にわたるpass^kの一貫性の意味論を用いる。
- Limitation / attribution: シミュレータや課題設計の全体は確認しておらず、数値は引用しない。
- Primary URL: [https://arxiv.org/abs/2406.12045](https://arxiv.org/abs/2406.12045)

#### RULER: What is the Real Context Size of Your Long-Context Language Models? (Hsieh et al., 2024)
- discovery_id: `EFF-D098`
- Chronology: 2024年4月9日 公開（参照記録: 2026年9月22日）
- Technical points:
  - 検索、多段、集約、質問応答を伸びる文脈長で評価する。
  - 公称の文脈長と実効の文脈長を区別する。
- Limitation / attribution: 課題群や採点手順の本文全体は確認しておらず、要旨・身元記録の範囲に限る。掲載URLは本稿が参照した原典のURLであり、書誌側の正規URLが別資料を指す件は修正を保留している。
- Primary URL: [https://arxiv.org/abs/2404.06654](https://arxiv.org/abs/2404.06654)

#### MLPerf Inference (MLCommons LLM methodology)
- discovery_id: `EFF-D118`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - サーバ、単一ストリーム、複数ストリーム、オフラインの監査対象シナリオを定める。
  - 到着過程、遅延境界、システム同一性の規則を持ち、二つの推論数値を比較する前提になる。
- Limitation / attribution: 仕様頁は取得しておらず、シナリオの詳細は確立された水準の記述に限る。
- Primary URL: [https://mlcommons.org/benchmarks/inference/](https://mlcommons.org/benchmarks/inference/)

#### EleutherAI lm-evaluation-harness
- discovery_id: `EFF-D121`
- Chronology: 公開日は特定されていない（参照記録: 2026年9月22日）
- Technical points:
  - 精度側の評価課題を標準化する。
  - ハーネスの同一性を報告されるすべての数値の一部にする。
- Limitation / attribution: リポジトリや課題設定は確認しておらず、数値は引用しない。
- Primary URL: [https://github.com/EleutherAI/lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness)

#### HELM (Stanford CRFM holistic evaluation)
- discovery_id: `EFF-D122`
- Chronology: 2022年11月 公開（参照記録: 2026年9月22日）
- Technical points:
  - シナリオをまたいで複数の指標を透明に報告する。
  - 本稿の整理では、シナリオ・指標・適応の三つを明示する報告を、提供者のベンチマーク表にも求める基準とする。
- Limitation / attribution: リポジトリや論文本文は確認しておらず、数値は引用しない。
- Primary URL: [https://github.com/stanford-crfm/helm](https://github.com/stanford-crfm/helm)

## 4系列の設計判断を条件つきで並べる（cross_family_synthesis）
ここではGLM、Qwen、DeepSeek、Kimiの4系統を、注意とKV削減、学習と精度、推論加速とサービング経路、公開と計測の条件という4つの観点で並べる。いずれも順位づけや点数化を目的にせず、報告されている設計判断と文書の性格を対比する。条件の異なる数値を直接比較して勝敗を決めることはしない。

- discovery_ids: EFF-D128, EFF-D008, EFF-D123, EFF-D027

系譜については、KimiのKDAがゲート付き差分ネットワークを拡張したものとして説明され、Qwen3.8-Flash-Nextがゲート付き差分ネットと疎な注意を交互に混ぜ、GLM-5がDeepSeek由来の疎な注意を採用したと報告される一方、Qwen側のホストn-gram表とEngramの間には派生を述べた記述が見つかっていない。機構の広がりと由来の断定を分け、未解決の関係は並行として扱う。

- discovery_ids: EFF-D024, EFF-D027, EFF-D008, EFF-D128, EFF-D143, EFF-D145

### Cross-family comparison
| 観点 | GLM | Qwen | DeepSeek | Kimi |
| --- | --- | --- | --- | --- |
| 注意とKV削減の設計 | 疎な注意と潜在注意、簡素なゲート付き差分を組み合わせ、ハイブリッドな疎・線形構成の文書も整備する（報告・文書の範囲） | GDNとQSAを交互に混ぜ、ホスト側n-gram表と単一の複数トークン予測層を併用する（報告範囲） | DSA、CSA/CSA2、圧縮KV・共有・SWA有界再生・FP4 KVを各文書の範囲で並べる（報告範囲） | KDAと完全注意を交互配置し、区画アルゴリズムと専用カーネルを公開する（論文・リポジトリ範囲） |
| 学習・精度・最適化の設計 | 報告は大規模モデル（744B総・40B活性）で疎な注意・潜在注意・簡素なゲート付き差分と非同期強化学習基盤を記し、カードはfp8版とBF16版、許諾を記す（要旨・カード範囲） | ホスト側のn-gram表を加えた構成で、直交化更新の割り当てとスケーリング則の再調整、3軸評価を報告する（著者報告） | 大規模混合専門家をFP8混合精度で学習し、FP4大域KV学習と符号化・復号構成へ拡張、更新に直交化手法を用いたと報告する（要旨・節範囲） | KDAを差分ネットワークの拡張として提示し、同一条件の比較でKV削減と復号短縮を報告する。報告書の許諾は非商用・改変不可（節範囲） |
| 推論加速とサービング経路 | リポジトリが共有索引と複数トークン予測の報告、実行基盤の配備行列を記し、Ascend向け文書が量子化モデルの動かし方を示す（未取得文書・提供者報告） | リポジトリが複数の実行基盤の対応行列を記し、製品カーネル基盤が対応を表明する（文書・リポジトリ範囲） | 復号カーネル、FP8行列積、専門家並列通信、推論基盤のモデル文書、V3報告の複数トークン予測がそれぞれ経路を記す（コード未監査） | KDAカーネルと推論基盤の経路、公開チェックポイントをリポジトリが提供する（数値・実装監査は未実施） |
| 公開・計測・再利用の条件 | 報告は要旨範囲、モデルカードは身元情報、開発者文書の比率は測定条件未取得で、性能の独立確認は本稿の確認範囲にない | 著者報告の比率は条件付きで隔離し、カード本文や実行行列の脚注は未取得、検証は未了である | モデルカードは履歴README範囲、技術報告は図ごとの特定が未抽出、発表頁は告知範囲に限定される | 課題ごとの表は節範囲で独立追試は未了、リポジトリとカーネルの数値・実装は未確認である |

- row 1 discovery_ids: EFF-D128, EFF-D083, EFF-D008, EFF-D029, EFF-D123, EFF-D124, EFF-D125, EFF-D027, EFF-D028, EFF-D132
- row 2 discovery_ids: EFF-D128, EFF-D130, EFF-D131, EFF-D008, EFF-D081, EFF-D006, EFF-D007, EFF-D123, EFF-D027
- row 3 discovery_ids: EFF-D129, EFF-D052, EFF-D127, EFF-D058, EFF-D056, EFF-D065, EFF-D064, EFF-D078, EFF-D039, EFF-D006, EFF-D028, EFF-D132
- row 4 discovery_ids: EFF-D128, EFF-D130, EFF-D131, EFF-D008, EFF-D029, EFF-D127, EFF-D030, EFF-D032, EFF-D123, EFF-D027, EFF-D028, EFF-D132

## この号の総括（final_summary）
本号を貫く転換は、高密度モデルと完全注意を単純に巨大化する発想から、必要な計算だけを行い、必要な記憶だけを保持し、生成と提供の無駄を削り、必要なら生成そのものを避ける設計へ移ったことである。学習側ではモデルとデータの配分、低精度の型、更新規則、蒸留と適応、分散並列が別々の資源を扱う。推論側では前処理と復号の分離、KV共有と圧縮、疎な注意や線形系列混合、推測的復号、テスト時計算、量子化と実行環境、KV管理と振り分けが重なる。これらを一括して高速化と呼ばず、遅延・スループット・記憶・通信・費用のどこを変えるのかを分けて読む必要がある。

原典の性格も一様ではない。多くは論文の要旨や節、提供者の告知、モデルカード、リポジトリ文書の範囲で確認したもので、図ごとの数値や評価スキャフォールド・ハーネス・版の結びつけは未確認のまま残る。Jevの文書は提供者の保存版であり、独立した再現や内部手順の開示はない。Qwen3.8の移植記録はマージされた存在だけを扱い、正しさや性能は主張しない。条件付き記憶、テスト時計算の分類と実運用、振り分けの定式と価格の鮮度にも未確定の論点が残る。

実務で効率を比べる際は、対象のワークロードで前処理と復号のどちらが重いか、記憶占有と帯域がどこで詰まるか、数値形式と実行環境が揃っているか、計測のシナリオとハーネスが同じかを先に確かめる。公開・商用・非公開のベンチマークを混ぜず、提供者の数値を独立検証済みとして扱わず、単一の倍率を普遍の短縮率にしない。本号の各技術ノートは、その確認のための条件と限界を原典ごとに記している。

- placement: `END_OF_PUBLICATION_BEFORE_REFERENCES_OR_END_MATTER`

## References / Source Notes（bibliography）
<a id="ref-sp001effd001"></a>
- `sp001effd001` / `EFF-D001` — Scaling Laws for Neural Language Models (Kaplan et al., 2020) — OpenAI/Johns Hopkins — 2026-09-22 — [https://arxiv.org/abs/2001.08361](https://arxiv.org/abs/2001.08361)
<a id="ref-sp001effd002"></a>
- `sp001effd002` / `EFF-D002` — Training Compute-Optimal Large Language Models / Chinchilla (Hoffmann et al., 2022) — DeepMind — 2026-09-22 — [https://arxiv.org/abs/2203.15556](https://arxiv.org/abs/2203.15556)
<a id="ref-sp001effd003"></a>
- `sp001effd003` / `EFF-D003` — Orca: A Distributed Serving System for Transformer Generative Models (OSDI'22) — Microsoft Research — 2026-09-22 — [https://www.usenix.org/conference/osdi22/presentation/yu](https://www.usenix.org/conference/osdi22/presentation/yu)
<a id="ref-sp001effd005"></a>
- `sp001effd005` / `EFF-D005` — FP8 Formats for Deep Learning (Micikevicius et al., 2022) — NVIDIA/ARM/Intel — 2026-09-22 — [https://arxiv.org/abs/2209.05433](https://arxiv.org/abs/2209.05433)
<a id="ref-sp001effd006"></a>
- `sp001effd006` / `EFF-D006` — DeepSeek-V3 Technical Report (2024) — DeepSeek-AI — 2026-09-22 — [https://arxiv.org/abs/2412.19437](https://arxiv.org/abs/2412.19437)
<a id="ref-sp001effd007"></a>
- `sp001effd007` / `EFF-D007` — Muon optimizer reference implementation (Keller Jordan) — Community (Keller Jordan) — 2026-09-22 — [https://github.com/KellerJordan/Muon](https://github.com/KellerJordan/Muon)
<a id="ref-sp001effd067"></a>
- `sp001effd067` / `EFF-D067` — Distilling the Knowledge in a Neural Network (Hinton et al., 2015) — Google — 2026-09-22 — [https://arxiv.org/abs/1503.02531](https://arxiv.org/abs/1503.02531)
<a id="ref-sp001effd068"></a>
- `sp001effd068` / `EFF-D068` — LoRA: Low-Rank Adaptation of Large Language Models (Hu et al., 2021) — Microsoft Research — 2026-09-22 — [https://arxiv.org/abs/2106.09685](https://arxiv.org/abs/2106.09685)
<a id="ref-sp001effd101"></a>
- `sp001effd101` / `EFF-D101` — Megatron-LM: Training Multi-Billion Parameter Language Models Using Model Parallelism (Shoeybi et al., 2019) — NVIDIA — 2026-09-22 — [https://arxiv.org/abs/1909.08053](https://arxiv.org/abs/1909.08053)
<a id="ref-sp001effd138"></a>
- `sp001effd138` / `EFF-D138` — Deduplicating Training Data Makes Language Models Better (Lee et al., 2021) — Google Research — 2026-09-22 — [https://arxiv.org/abs/2107.06499](https://arxiv.org/abs/2107.06499)
<a id="ref-sp001effd139"></a>
- `sp001effd139` / `EFF-D139` — DoReMi: Optimizing Data Mixtures Speeds Up Language Model Pretraining (Xie et al., 2023) — Google/Stanford — 2026-09-22 — [https://arxiv.org/abs/2305.10429](https://arxiv.org/abs/2305.10429)
<a id="ref-sp001effd065"></a>
- `sp001effd065` / `EFF-D065` — DeepGEMM (DeepSeek FP8 GEMM library) — DeepSeek-AI — 2026-09-22 — [https://github.com/deepseek-ai/DeepGEMM](https://github.com/deepseek-ai/DeepGEMM)
<a id="ref-sp001effd038"></a>
- `sp001effd038` / `EFF-D038` — Better & Faster Large Language Models via Multi-token Prediction (Gloeckle et al., 2024) — Meta FAIR — 2026-09-22 — [https://arxiv.org/abs/2404.19737](https://arxiv.org/abs/2404.19737)
<a id="ref-sp001effd009"></a>
- `sp001effd009` / `EFF-D009` — Qwen3-Next: Towards Ultimate Training & Inference Efficiency (Qwen blog) — Alibaba Qwen — 2026-09-22 — [https://qwen.ai/blog?from=research.latest-advancements-list&id=4074cca80393150c248e508aa62983f9cb7d27cd](https://qwen.ai/blog?from=research.latest-advancements-list&id=4074cca80393150c248e508aa62983f9cb7d27cd)
<a id="ref-sp001effd069"></a>
- `sp001effd069` / `EFF-D069` — DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning (2025) — DeepSeek-AI — 2026-09-22 — [https://arxiv.org/abs/2501.12948](https://arxiv.org/abs/2501.12948)
<a id="ref-sp001effd102"></a>
- `sp001effd102` / `EFF-D102` — GPipe: Efficient Training of Giant Neural Networks using Pipeline Parallelism (Huang et al., 2018) — Google — 2026-09-22 — [https://arxiv.org/abs/1811.06965](https://arxiv.org/abs/1811.06965)
<a id="ref-sp001effd103"></a>
- `sp001effd103` / `EFF-D103` — ZeRO: Memory Optimizations Toward Training Trillion Parameter Models (Rajbhandari et al., 2019) — Microsoft Research — 2026-09-22 — [https://arxiv.org/abs/1910.02054](https://arxiv.org/abs/1910.02054)
<a id="ref-sp001effd104"></a>
- `sp001effd104` / `EFF-D104` — ZeRO-Offload: Democratizing Billion-Scale Model Training (Ren et al., 2021) — Microsoft Research — 2026-09-22 — [https://arxiv.org/abs/2101.06840](https://arxiv.org/abs/2101.06840)
<a id="ref-sp001effd105"></a>
- `sp001effd105` / `EFF-D105` — Training Deep Nets with Sublinear Memory Cost (Chen et al., 2016) — Cornell/IBM — 2026-09-22 — [https://arxiv.org/abs/1604.06174](https://arxiv.org/abs/1604.06174)
<a id="ref-sp001effd106"></a>
- `sp001effd106` / `EFF-D106` — PyTorch FSDP: Experiences on Scaling Fully Sharded Data Parallel (Zhao et al., 2023) — Meta — 2026-09-22 — [https://arxiv.org/abs/2304.11277](https://arxiv.org/abs/2304.11277)
<a id="ref-sp001effd107"></a>
- `sp001effd107` / `EFF-D107` — DeepSpeed-Ulysses: System Optimizations for Enabling Training of Extreme Long Sequence Transformer Models (Jacobs et al., 2023) — Microsoft Research — 2026-09-22 — [https://arxiv.org/abs/2309.14509](https://arxiv.org/abs/2309.14509)
<a id="ref-sp001effd108"></a>
- `sp001effd108` / `EFF-D108` — Ring Attention with Blockwise Transformers for Near-Infinite Context (Liu et al., 2023) — UC Berkeley/Google — 2026-09-22 — [https://arxiv.org/abs/2310.01889](https://arxiv.org/abs/2310.01889)
<a id="ref-sp001effd010"></a>
- `sp001effd010` / `EFF-D010` — Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer (Shazeer et al., 2017) — Google — 2026-09-22 — [https://arxiv.org/abs/1701.06538](https://arxiv.org/abs/1701.06538)
<a id="ref-sp001effd011"></a>
- `sp001effd011` / `EFF-D011` — GShard: Scaling Giant Models with Conditional Computation and Automatic Sharding (Lepikhin et al., 2020) — Google — 2026-09-22 — [https://arxiv.org/abs/2006.16668](https://arxiv.org/abs/2006.16668)
<a id="ref-sp001effd014"></a>
- `sp001effd014` / `EFF-D014` — DeepSeekMoE: Towards the Ultimate Specialist Lexicon (DeepSeek-AI, 2024) — DeepSeek-AI — 2026-09-22 — [https://arxiv.org/abs/2401.06066](https://arxiv.org/abs/2401.06066)
<a id="ref-sp001effd064"></a>
- `sp001effd064` / `EFF-D064` — DeepEP (DeepSeek expert-parallel communication library) — DeepSeek-AI — 2026-09-22 — [https://github.com/deepseek-ai/DeepEP](https://github.com/deepseek-ai/DeepEP)
<a id="ref-sp001effd115"></a>
- `sp001effd115` / `EFF-D115` — Mixture-of-Depths: Dynamically allocating compute in transformer-based language models (Raposo et al., 2024) — Google DeepMind — 2026-09-22 — [https://arxiv.org/abs/2404.02258](https://arxiv.org/abs/2404.02258)
<a id="ref-sp001effd012"></a>
- `sp001effd012` / `EFF-D012` — Switch Transformers: Scaling to Trillion Parameter Models (Fedus et al., 2021) — Google — 2026-09-22 — [https://arxiv.org/abs/2101.03961](https://arxiv.org/abs/2101.03961)
<a id="ref-sp001effd013"></a>
- `sp001effd013` / `EFF-D013` — Mixtral of Experts (Jiang et al., 2024) — Mistral AI — 2026-09-22 — [https://arxiv.org/abs/2401.04088](https://arxiv.org/abs/2401.04088)
<a id="ref-sp001effd015"></a>
- `sp001effd015` / `EFF-D015` — DeepSeek-V2: A Strong, Economical, and Efficient Mixture-of-Experts Language Model (2024) — DeepSeek-AI — 2026-09-22 — [https://arxiv.org/abs/2405.04434](https://arxiv.org/abs/2405.04434)
<a id="ref-sp001effd016"></a>
- `sp001effd016` / `EFF-D016` — Qwen3 Technical Report (Qwen Team, 2025) — Alibaba Qwen — 2026-09-22 — [https://arxiv.org/abs/2505.09388](https://arxiv.org/abs/2505.09388)
<a id="ref-sp001effd017"></a>
- `sp001effd017` / `EFF-D017` — DeepSeek-V4-Flash model card (Hugging Face) — DeepSeek-AI — 2026-09-22 — [https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash](https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash)
<a id="ref-sp001effd051"></a>
- `sp001effd051` / `EFF-D051` — KTransformers (heterogeneous CPU/GPU MoE execution) — kvcache-ai community — 2026-09-22 — [https://github.com/kvcache-ai/ktransformers](https://github.com/kvcache-ai/ktransformers)
<a id="ref-sp001effd133"></a>
- `sp001effd133` / `EFF-D133` — Mixture-of-Experts with Expert Choice Routing (Zhou et al., 2022) — Google — 2026-09-22 — [https://arxiv.org/abs/2202.09368](https://arxiv.org/abs/2202.09368)
<a id="ref-sp001effd134"></a>
- `sp001effd134` / `EFF-D134` — MegaBlocks: Efficient Sparse Training with Mixture-of-Experts (Gale et al., 2022) — Stanford/NVIDIA — 2026-09-22 — [https://arxiv.org/abs/2211.15841](https://arxiv.org/abs/2211.15841)
<a id="ref-sp001effd116"></a>
- `sp001effd116` / `EFF-D116` — LayerSkip: Enabling Early Exit Inference and Self-Speculative Decoding (Elhoushi et al., 2024) — Apple/Meta — 2026-09-22 — [https://arxiv.org/abs/2404.16710](https://arxiv.org/abs/2404.16710)
<a id="ref-sp001effd124"></a>
- `sp001effd124` / `EFF-D124` — DeepSeek-V4 technical report (2026) — DeepSeek-AI — 2026-09-22 — [https://arxiv.org/abs/2606.19348](https://arxiv.org/abs/2606.19348)
<a id="ref-sp001effd008"></a>
- `sp001effd008` / `EFF-D008` — On the Design of Qwen3.8-Next Architecture (Qwen Team, 2026) — Alibaba Qwen — 2026-11-01 — [https://arxiv.org/pdf/2608.30320v1](https://arxiv.org/pdf/2608.30320v1)
<a id="ref-sp001effd020"></a>
- `sp001effd020` / `EFF-D020` — FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness (Dao et al., 2022) — Stanford — 2026-09-22 — [https://arxiv.org/abs/2205.14135](https://arxiv.org/abs/2205.14135)
<a id="ref-sp001effd027"></a>
- `sp001effd027` / `EFF-D027` — Kimi Linear: An Expressive, Efficient Attention Architecture (Moonshot AI, 2025) — Moonshot AI — 2026-11-01 — [https://arxiv.org/pdf/2510.26692v2](https://arxiv.org/pdf/2510.26692v2)
<a id="ref-sp001effd123"></a>
- `sp001effd123` / `EFF-D123` — DeepSeek-V4.1-Flash technical report (2026) — DeepSeek-AI — 2026-11-01 — [https://arxiv.org/pdf/2609.19969v1](https://arxiv.org/pdf/2609.19969v1)
<a id="ref-sp001effd143"></a>
- `sp001effd143` / `EFF-D143` — Conditional Memory via Scalable Lookup / Engram (Cheng et al., 2026) — DeepSeek-AI — 2026-09-22 — [https://arxiv.org/abs/2601.07372](https://arxiv.org/abs/2601.07372)
<a id="ref-sp001effd028"></a>
- `sp001effd028` / `EFF-D028` — MoonshotAI/Kimi-Linear (GitHub) — Moonshot AI — 2026-09-22 — [https://github.com/MoonshotAI/Kimi-Linear](https://github.com/MoonshotAI/Kimi-Linear)
<a id="ref-sp001effd029"></a>
- `sp001effd029` / `EFF-D029` — Qwen/Qwen3.8-Flash-Next README (Hugging Face) — Alibaba Qwen — 2026-09-22 — [https://huggingface.co/Qwen/Qwen3.8-Flash-Next](https://huggingface.co/Qwen/Qwen3.8-Flash-Next)
<a id="ref-sp001effd127"></a>
- `sp001effd127` / `EFF-D127` — QwenLM/Qwen3.8-Flash-Next GitHub (report + README source of truth) — Alibaba Qwen — 2026-09-22 — [https://github.com/QwenLM/Qwen3.8-Flash-Next](https://github.com/QwenLM/Qwen3.8-Flash-Next)
<a id="ref-sp001effd132"></a>
- `sp001effd132` / `EFF-D132` — KDA kernel implementation (FLA) + vLLM path — fla-org/Moonshot AI — 2026-09-22 — [https://github.com/fla-org/flash-linear-attention/tree/main/fla/ops/kda](https://github.com/fla-org/flash-linear-attention/tree/main/fla/ops/kda)
<a id="ref-sp001effd125"></a>
- `sp001effd125` / `EFF-D125` — DeepSeek-V3.2 report (2025) — DeepSeek-AI — 2026-11-01 — [https://arxiv.org/pdf/2512.02556v1](https://arxiv.org/pdf/2512.02556v1)
<a id="ref-sp001effd128"></a>
- `sp001effd128` / `EFF-D128` — GLM-5 technical report (Z.ai, 2026) — Z.ai — 2026-09-22 — [https://arxiv.org/abs/2602.15763](https://arxiv.org/abs/2602.15763)
<a id="ref-sp001effd031"></a>
- `sp001effd031` / `EFF-D031` — Introducing DeepSeek-V4.1-Flash (DeepSeek official launch) — DeepSeek-AI — 2026-09-22 — [https://www.deepseek.com/en/news/deepseek-v4-1-flash](https://www.deepseek.com/en/news/deepseek-v4-1-flash)
<a id="ref-sp001effd144"></a>
- `sp001effd144` / `EFF-D144` — deepseek-ai/Engram official implementation — DeepSeek-AI — 2026-09-22 — [https://github.com/deepseek-ai/Engram](https://github.com/deepseek-ai/Engram)
<a id="ref-sp001effd018"></a>
- `sp001effd018` / `EFF-D018` — Fast Transformer Decoding: One Write-Head Is All You Need / MQA (Shazeer, 2019) — Google — 2026-09-22 — [https://arxiv.org/abs/1911.02150](https://arxiv.org/abs/1911.02150)
<a id="ref-sp001effd019"></a>
- `sp001effd019` / `EFF-D019` — GQA: Training Generalized Multi-Query Transformers from Multi-Head Checkpoints (Ainslie et al., 2023) — Google — 2026-09-22 — [https://arxiv.org/abs/2305.13245](https://arxiv.org/abs/2305.13245)
<a id="ref-sp001effd021"></a>
- `sp001effd021` / `EFF-D021` — FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning (Dao, 2023) — Princeton — 2026-09-22 — [https://arxiv.org/abs/2307.08691](https://arxiv.org/abs/2307.08691)
<a id="ref-sp001effd022"></a>
- `sp001effd022` / `EFF-D022` — FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision (Shah et al., 2024) — Princeton/Columbia/NVIDIA — 2026-09-22 — [https://arxiv.org/abs/2407.08608](https://arxiv.org/abs/2407.08608)
<a id="ref-sp001effd023"></a>
- `sp001effd023` / `EFF-D023` — Mamba: Linear-Time Sequence Modeling with Selective State Spaces (Gu & Dao, 2023) — CMU/Princeton — 2026-09-22 — [https://arxiv.org/abs/2312.00752](https://arxiv.org/abs/2312.00752)
<a id="ref-sp001effd024"></a>
- `sp001effd024` / `EFF-D024` — Gated DeltaNet (Yang et al., 2024) — Microsoft Research — 2026-09-22 — [https://arxiv.org/abs/2412.06464](https://arxiv.org/abs/2412.06464)
<a id="ref-sp001effd025"></a>
- `sp001effd025` / `EFF-D025` — Mistral 7B (Jiang et al., 2023) — Mistral AI — 2026-09-22 — [https://arxiv.org/abs/2310.06825](https://arxiv.org/abs/2310.06825)
<a id="ref-sp001effd026"></a>
- `sp001effd026` / `EFF-D026` — Native Sparse Attention: Hardware-Aligned and Natively Trainable Sparse Attention (Yuan et al., 2025) — DeepSeek-AI/Univ. of Washington — 2026-09-22 — [https://arxiv.org/abs/2502.11089](https://arxiv.org/abs/2502.11089)
<a id="ref-sp001effd109"></a>
- `sp001effd109` / `EFF-D109` — H2O: Heavy-Hitter Oracle for Efficient Generative Inference of Large Language Models (Zhang et al., 2023) — Princeton — 2026-09-22 — [https://arxiv.org/abs/2306.14048](https://arxiv.org/abs/2306.14048)
<a id="ref-sp001effd110"></a>
- `sp001effd110` / `EFF-D110` — Efficient Streaming Language Models with Attention Sinks (Xiao et al., 2023) — MIT/Harvard — 2026-09-22 — [https://arxiv.org/abs/2309.17453](https://arxiv.org/abs/2309.17453)
<a id="ref-sp001effd111"></a>
- `sp001effd111` / `EFF-D111` — SnapKV: LLM Knows What You Are Looking for Before Generation (Li et al., 2024) — Microsoft Research — 2026-09-22 — [https://arxiv.org/abs/2404.14469](https://arxiv.org/abs/2404.14469)
<a id="ref-sp001effd112"></a>
- `sp001effd112` / `EFF-D112` — PyramidKV: Dynamic KV Cache Compression based on Pyramidal Information Funneling (Cai et al., 2024) — Independent — 2026-09-22 — [https://arxiv.org/abs/2406.02069](https://arxiv.org/abs/2406.02069)
<a id="ref-sp001effd114"></a>
- `sp001effd114` / `EFF-D114` — LMCache (external KV-cache layer) — LMCache community — 2026-09-22 — [https://github.com/LMCache/LMCache](https://github.com/LMCache/LMCache)
<a id="ref-sp001effd083"></a>
- `sp001effd083` / `EFF-D083` — HF transformers GLM5-next doc (hybrid sparse+linear, mHC, 30T) — Hugging Face — 2026-09-22 — [https://raw.githubusercontent.com/huggingface/transformers/main/docs/source/en/model_doc/glm5_next.md](https://raw.githubusercontent.com/huggingface/transformers/main/docs/source/en/model_doc/glm5_next.md)
<a id="ref-sp001effd036"></a>
- `sp001effd036` / `EFF-D036` — EAGLE: Speculative Sampling Requires Rethinking Feature Uncertainty (ICML'24) — Independent/SJTU — 2026-11-01 — [https://arxiv.org/pdf/2401.15077v3](https://arxiv.org/pdf/2401.15077v3)
<a id="ref-sp001effd148"></a>
- `sp001effd148` / `EFF-D148` — Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters (Snell et al., 2024) — Berkeley/Google DeepMind — 2026-11-01 — [https://arxiv.org/pdf/2408.03314v1](https://arxiv.org/pdf/2408.03314v1)
<a id="ref-sp001effd150"></a>
- `sp001effd150` / `EFF-D150` — ThinkPrune: Pruning Long Chain-of-Thought of LLMs via Reinforcement Learning (Hou et al., 2025) — UCSB — 2026-11-01 — [https://arxiv.org/pdf/2504.01296v1](https://arxiv.org/pdf/2504.01296v1)
<a id="ref-sp001effd151"></a>
- `sp001effd151` / `EFF-D151` — When More Thinking Hurts: Overthinking in LLM Test-Time Compute Scaling (2026) — Independent — 2026-11-01 — [https://arxiv.org/pdf/2604.10739v1](https://arxiv.org/pdf/2604.10739v1)
<a id="ref-sp001effd039"></a>
- `sp001effd039` / `EFF-D039` — vLLM speculative decoding with Multi-Token Prediction (documentation) — vLLM Project — 2026-09-22 — [https://docs.vllm.ai/en/latest/features/speculative_decoding/mtp](https://docs.vllm.ai/en/latest/features/speculative_decoding/mtp)
<a id="ref-sp001effd033"></a>
- `sp001effd033` / `EFF-D033` — Fast Inference from Transformers via Speculative Decoding (Leviathan et al., 2023) — Google — 2026-09-22 — [https://arxiv.org/abs/2211.17192](https://arxiv.org/abs/2211.17192)
<a id="ref-sp001effd034"></a>
- `sp001effd034` / `EFF-D034` — Accelerating Large Language Model Decoding with Speculative Sampling (Chen et al., 2023) — Google DeepMind — 2026-09-22 — [https://arxiv.org/abs/2302.01318](https://arxiv.org/abs/2302.01318)
<a id="ref-sp001effd035"></a>
- `sp001effd035` / `EFF-D035` — Medusa: Simple LLM Inference Acceleration Framework with Multiple Decoding Heads (Cai et al., 2024) — Princeton/UIUC — 2026-09-22 — [https://arxiv.org/abs/2401.10774](https://arxiv.org/abs/2401.10774)
<a id="ref-sp001effd037"></a>
- `sp001effd037` / `EFF-D037` — EAGLE-2: Faster Inference with Dynamic Draft Trees (2024) — Independent/SJTU — 2026-09-22 — [https://arxiv.org/abs/2406.16858](https://arxiv.org/abs/2406.16858)
<a id="ref-sp001effd149"></a>
- `sp001effd149` / `EFF-D149` — s1: Simple test-time scaling (Muennighoff et al., 2025) — Stanford — 2026-11-01 — [https://arxiv.org/pdf/2501.19393v3](https://arxiv.org/pdf/2501.19393v3)
<a id="ref-sp001effd129"></a>
- `sp001effd129` / `EFF-D129` — zai-org/GLM-5 GitHub (IndexShare, MTP, deployment matrix) — Z.ai — 2026-09-22 — [https://github.com/zai-org/GLM-5](https://github.com/zai-org/GLM-5)
<a id="ref-sp001effd041"></a>
- `sp001effd041` / `EFF-D041` — LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale (Dettmers et al., 2022) — University of Washington — 2026-09-22 — [https://arxiv.org/abs/2208.07339](https://arxiv.org/abs/2208.07339)
<a id="ref-sp001effd045"></a>
- `sp001effd045` / `EFF-D045` — QLoRA: Efficient Finetuning of Quantized LLMs (Dettmers et al., 2023) — University of Washington — 2026-09-22 — [https://arxiv.org/abs/2305.14314](https://arxiv.org/abs/2305.14314)
<a id="ref-sp001effd046"></a>
- `sp001effd046` / `EFF-D046` — SparseGPT: Massive Language Models Can Be Accurately Pruned in One-Shot (Frantar & Alistarh, 2023) — IST Austria — 2026-09-22 — [https://arxiv.org/abs/2301.00774](https://arxiv.org/abs/2301.00774)
<a id="ref-sp001effd047"></a>
- `sp001effd047` / `EFF-D047` — BitNet: Scaling 1-bit Transformers for Large Language Models (Wang et al., 2023) — Microsoft Research — 2026-09-22 — [https://arxiv.org/abs/2310.11453](https://arxiv.org/abs/2310.11453)
<a id="ref-sp001effd048"></a>
- `sp001effd048` / `EFF-D048` — GGUF specification (ggml project) — ggml/llama.cpp project — 2026-09-22 — [https://github.com/ggerganov/ggml/blob/master/docs/gguf.md](https://github.com/ggerganov/ggml/blob/master/docs/gguf.md)
<a id="ref-sp001effd050"></a>
- `sp001effd050` / `EFF-D050` — llama.cpp (GGML history, GGUF runtime, k-quants, CPU/GPU split) — ggml-org community — 2026-09-22 — [https://github.com/ggerganov/llama.cpp](https://github.com/ggerganov/llama.cpp)
<a id="ref-sp001effd165"></a>
- `sp001effd165` / `EFF-D165` — llama.cpp Qwen3.8-Flash-Next implementation port (merged PR 27742) — ggml-org/Unsloth — 2026-11-01 — [https://github.com/ggml-org/llama.cpp/pull/27742](https://github.com/ggml-org/llama.cpp/pull/27742)
<a id="ref-sp001effd042"></a>
- `sp001effd042` / `EFF-D042` — GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers (Frantar et al., 2022) — IST Austria — 2026-09-22 — [https://arxiv.org/abs/2210.17323](https://arxiv.org/abs/2210.17323)
<a id="ref-sp001effd043"></a>
- `sp001effd043` / `EFF-D043` — SmoothQuant: Accurate and Efficient Post-Training Quantization for Large Language Models (Xiao et al., 2022) — MIT/Hugging Face — 2026-09-22 — [https://arxiv.org/abs/2211.10438](https://arxiv.org/abs/2211.10438)
<a id="ref-sp001effd044"></a>
- `sp001effd044` / `EFF-D044` — AWQ: Activation-aware Weight Quantization for On-Device LLM Compression and Acceleration (Lin et al., 2023) — MIT — 2026-09-22 — [https://arxiv.org/abs/2306.00978](https://arxiv.org/abs/2306.00978)
<a id="ref-sp001effd135"></a>
- `sp001effd135` / `EFF-D135` — The Era of 1-bit LLMs: All Large Language Models are in 1.58 Bits (Ma et al., 2024) — Microsoft Research — 2026-09-22 — [https://arxiv.org/abs/2402.17764](https://arxiv.org/abs/2402.17764)
<a id="ref-sp001effd136"></a>
- `sp001effd136` / `EFF-D136` — OCP Microscaling (MX) Specification v1.0 — Open Compute Project — 2026-09-22 — [https://www.opencompute.org/documents/ocp-microscaling-formats-mx-v1-0-spec-final-pdf](https://www.opencompute.org/documents/ocp-microscaling-formats-mx-v1-0-spec-final-pdf)
<a id="ref-sp001effd137"></a>
- `sp001effd137` / `EFF-D137` — Microscaling Data Formats for Deep Learning (Rouhani et al., 2023) — Microsoft — 2026-09-22 — [https://arxiv.org/abs/2310.10537](https://arxiv.org/abs/2310.10537)
<a id="ref-sp001effd052"></a>
- `sp001effd052` / `EFF-D052` — vLLM Ascend GLM-5.3-Flash deployment tutorial — vLLM Ascend project — 2026-09-22 — [https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/GLM5.3-Flash.html](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/GLM5.3-Flash.html)
<a id="ref-sp001effd164"></a>
- `sp001effd164` / `EFF-D164` — Unsloth GLM-5.3-Flash local quantization authority (GGUF table, memory-fit guidance) — Unsloth — 2026-09-22 — [https://unsloth.ai/docs/models/glm-5.3-flash](https://unsloth.ai/docs/models/glm-5.3-flash)
<a id="ref-sp001effd053"></a>
- `sp001effd053` / `EFF-D053` — Efficient Memory Management for LLM Serving with PagedAttention (Kwon et al., SOSP'23) — Berkeley/Sky Lab — 2026-09-22 — [https://arxiv.org/abs/2309.06180](https://arxiv.org/abs/2309.06180)
<a id="ref-sp001effd054"></a>
- `sp001effd054` / `EFF-D054` — SGLang + RadixAttention (sgl-project) — sgl-project community — 2026-09-22 — [https://github.com/sgl-project/sglang](https://github.com/sgl-project/sglang)
<a id="ref-sp001effd056"></a>
- `sp001effd056` / `EFF-D056` — FlashMLA (DeepSeek MLA decode kernel) — DeepSeek-AI — 2026-09-22 — [https://github.com/deepseek-ai/FlashMLA](https://github.com/deepseek-ai/FlashMLA)
<a id="ref-sp001effd059"></a>
- `sp001effd059` / `EFF-D059` — Splitwise: Efficient Generative LLM Inference Using Phase Splitting (Patel et al., 2023) — Microsoft Research — 2026-09-22 — [https://arxiv.org/abs/2311.18677](https://arxiv.org/abs/2311.18677)
<a id="ref-sp001effd154"></a>
- `sp001effd154` / `EFF-D154` — FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance (Chen et al., 2023) — Stanford — 2026-11-01 — [https://arxiv.org/pdf/2305.05176v1](https://arxiv.org/pdf/2305.05176v1)
<a id="ref-sp001effd155"></a>
- `sp001effd155` / `EFF-D155` — RouteLLM: Learning to Route LLMs with Preference Data (Ong et al., 2024) — Berkeley/LMSYS — 2026-09-22 — [https://arxiv.org/abs/2406.18665](https://arxiv.org/abs/2406.18665)
<a id="ref-sp001effd157"></a>
- `sp001effd157` / `EFF-D157` — Router-LLM fragility analysis（EACL 2026 Findings、要約範囲） — EACL 2026 — 2026-09-22 — [https://aclanthology.org/2026.findings-acl.1199.pdf](https://aclanthology.org/2026.findings-acl.1199.pdf)
<a id="ref-sp001effd055"></a>
- `sp001effd055` / `EFF-D055` — SGLang: Efficient Execution of Structured Language Model Programs (Zheng et al., 2023) — Berkeley — 2026-09-22 — [https://arxiv.org/abs/2312.07104](https://arxiv.org/abs/2312.07104)
<a id="ref-sp001effd113"></a>
- `sp001effd113` / `EFF-D113` — vLLM Automatic Prefix Caching (documentation) — vLLM Project — 2026-09-22 — [https://docs.vllm.ai/en/latest/features/automatic_prefix_caching/](https://docs.vllm.ai/en/latest/features/automatic_prefix_caching/)
<a id="ref-sp001effd057"></a>
- `sp001effd057` / `EFF-D057` — FlashMLA-ETAP: MLA inference on H20 (2025) — Community/DeepSeek-ecosystem — 2026-09-22 — [https://arxiv.org/abs/2506.01969](https://arxiv.org/abs/2506.01969)
<a id="ref-sp001effd058"></a>
- `sp001effd058` / `EFF-D058` — TensorRT-LLM (NVIDIA production kernel stack) — NVIDIA — 2026-09-22 — [https://github.com/NVIDIA/TensorRT-LLM](https://github.com/NVIDIA/TensorRT-LLM)
<a id="ref-sp001effd066"></a>
- `sp001effd066` / `EFF-D066` — FlashInfer (AI kernels for LLM serving) — flashinfer-ai community — 2026-09-22 — [https://github.com/flashinfer-ai/FlashInfer](https://github.com/flashinfer-ai/FlashInfer)
<a id="ref-sp001effd078"></a>
- `sp001effd078` / `EFF-D078` — vLLM deepseek_v41 model code docs — vLLM Project — 2026-09-22 — [https://docs.vllm.ai/en/latest/api/vllm/models/deepseek_v41/](https://docs.vllm.ai/en/latest/api/vllm/models/deepseek_v41/)
<a id="ref-sp001effd060"></a>
- `sp001effd060` / `EFF-D060` — DistServe: Disaggregating Prefill and Decoding for Goodput-optimized LLM Serving (Zhong et al., 2024) — Chicago/Michigan — 2026-09-22 — [https://arxiv.org/abs/2401.09670](https://arxiv.org/abs/2401.09670)
<a id="ref-sp001effd061"></a>
- `sp001effd061` / `EFF-D061` — Mooncake: A KVCache-centric Disaggregated Architecture for LLM Serving (Qin et al., 2024) — Moonshot AI-affiliated — 2026-09-22 — [https://arxiv.org/abs/2407.00079](https://arxiv.org/abs/2407.00079)
<a id="ref-sp001effd062"></a>
- `sp001effd062` / `EFF-D062` — SARATHI: Efficient LLM Inference by Piggybacking Decodes with Chunked Prefills (Agrawal et al., 2023) — Microsoft Research — 2026-09-22 — [https://arxiv.org/abs/2308.16369](https://arxiv.org/abs/2308.16369)
<a id="ref-s64123ef7892ed4046e6d2cbef0ef350f0285eee4fe0826508a8060ccaf8e0d77"></a>
- `s64123ef7892ed4046e6d2cbef0ef350f0285eee4fe0826508a8060ccaf8e0d77` / `EFF-D062` — Taming Throughput-Latency Tradeoff in LLM Inference with Sarathi-Serve (Agrawal et al.) — Unknown — 2026-09-22 — [https://arxiv.org/abs/2403.02310](https://arxiv.org/abs/2403.02310)
<a id="ref-sp001effd070"></a>
- `sp001effd070` / `EFF-D070` — Introducing System One Models & Jev (TypeSafe launch, 2026-09-15) — TypeSafe AI — 2026-11-06 — [https://typesafe.ai/blog/introducing-system-one-models-and-jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev)
<a id="ref-sp001effd071"></a>
- `sp001effd071` / `EFF-D071` — TypeSafe docs: System One concepts + Introduction — TypeSafe AI — 2026-11-06 — [https://docs.typesafe.ai/concepts/system-one](https://docs.typesafe.ai/concepts/system-one)
<a id="ref-sp001effd141"></a>
- `sp001effd141` / `EFF-D141` — Jev 1.13 official Models page (docs.typesafe.ai/models) — TypeSafe AI — 2026-11-06 — [https://docs.typesafe.ai/models](https://docs.typesafe.ai/models)
<a id="ref-sp001effd030"></a>
- `sp001effd030` / `EFF-D030` — deepseek-ai/DeepSeek-V4.1-Flash model card (Hugging Face) — DeepSeek-AI — 2026-11-01 — [https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/raw/dba1be0a40aa45a94ad051997016db3960a90277/README.md](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/raw/dba1be0a40aa45a94ad051997016db3960a90277/README.md)
<a id="ref-sp001effd032"></a>
- `sp001effd032` / `EFF-D032` — Introducing DeepSeek-V3.2-Exp (DeepSeek official launch, 2025-09-29) — DeepSeek-AI — 2026-09-22 — [https://www.deepseek.com/en/news/v3-2-exp/](https://www.deepseek.com/en/news/v3-2-exp/)
<a id="ref-sp001effd093"></a>
- `sp001effd093` / `EFF-D093` — SWE-Bench Pro: Can AI Agents Solve Long-Horizon Software Engineering Tasks? (Deng et al.) — Scale AI et al. — 2026-09-22 — [https://arxiv.org/abs/2509.16941](https://arxiv.org/abs/2509.16941)
<a id="ref-s91fd769ecc16a3feed2be1473383dbf383506e3aae075ad42df40caebf04345b"></a>
- `s91fd769ecc16a3feed2be1473383dbf383506e3aae075ad42df40caebf04345b` / `EFF-D093` — SWE-Bench Pro full text v2 (results: public/commercial splits, frontier <45% Pass@1) — Unknown — 2026-09-22 — [https://arxiv.org/html/2509.16941v2](https://arxiv.org/html/2509.16941v2)
<a id="ref-sp001effd119"></a>
- `sp001effd119` / `EFF-D119` — GenAI-Perf — NVIDIA Triton Inference Server (tooling docs) — NVIDIA — 2026-09-22 — [https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/perf_analyzer/genai-perf/README.html](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/perf_analyzer/genai-perf/README.html)
<a id="ref-sp001effd081"></a>
- `sp001effd081` / `EFF-D081` — Qwen3.8-Flash-Next official blog (Qwen) — Alibaba Qwen — 2026-09-22 — [https://qwen.ai/blog?id=qwen3.8-flash-next](https://qwen.ai/blog?id=qwen3.8-flash-next)
<a id="ref-sp001effd126"></a>
- `sp001effd126` / `EFF-D126` — DeepSeek-V3.2-Exp launch + API docs (DSA debut, 50%+ price cut) — DeepSeek-AI — 2026-09-22 — [https://deepseek.com/en/news/v3-2-exp](https://deepseek.com/en/news/v3-2-exp)
<a id="ref-sp001effd145"></a>
- `sp001effd145` / `EFF-D145` — QwenLM/Qwen3.8-Flash-Next (GitHub repository) — Alibaba Qwen — 2026-09-22 — [https://github.com/QwenLM/Qwen3.8-Flash-Next](https://github.com/QwenLM/Qwen3.8-Flash-Next)
<a id="ref-sp001effd130"></a>
- `sp001effd130` / `EFF-D130` — zai-org/GLM-5.3-Flash model card (Hugging Face) — Z.ai — 2026-09-22 — [https://huggingface.co/zai-org/GLM-5.3-Flash](https://huggingface.co/zai-org/GLM-5.3-Flash)
<a id="ref-sp001effd131"></a>
- `sp001effd131` / `EFF-D131` — Z.ai developer docs: GLM-5.3-Flash overview — Z.ai — 2026-09-22 — [https://docs.z.ai/guides/vlm/glm-5.3-flash](https://docs.z.ai/guides/vlm/glm-5.3-flash)
<a id="ref-sp001effd088"></a>
- `sp001effd088` / `EFF-D088` — MMLU-Pro (Wang et al., 2024) — Independent — 2026-09-22 — [https://arxiv.org/abs/2406.01574](https://arxiv.org/abs/2406.01574)
<a id="ref-sp001effd089"></a>
- `sp001effd089` / `EFF-D089` — GPQA: A Graduate-Level Google-Proof Q&A Benchmark (Rein et al., 2023) — NYU/Anthropic — 2026-09-22 — [https://arxiv.org/abs/2311.12022](https://arxiv.org/abs/2311.12022)
<a id="ref-sp001effd090"></a>
- `sp001effd090` / `EFF-D090` — Humanity's Last Exam (Phan et al., 2025) — CAIS/Scale AI — 2026-09-22 — [https://arxiv.org/abs/2501.14249](https://arxiv.org/abs/2501.14249)
<a id="ref-sp001effd091"></a>
- `sp001effd091` / `EFF-D091` — LiveCodeBench: Holistic and Contamination Free Evaluation of LLMs for Code (Jain et al., 2024) — Berkeley/MIT — 2026-09-22 — [https://arxiv.org/abs/2403.07974](https://arxiv.org/abs/2403.07974)
<a id="ref-sp001effd092"></a>
- `sp001effd092` / `EFF-D092` — SWE-bench: Can Language Models Resolve Real-World GitHub Issues? (Jimenez et al., 2023) — Princeton — 2026-09-22 — [https://arxiv.org/abs/2310.06770](https://arxiv.org/abs/2310.06770)
<a id="ref-sp001effd094"></a>
- `sp001effd094` / `EFF-D094` — Terminal-Bench 2.0: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces (Merrill et al.) — Stanford/Harbor — 2026-09-22 — [https://arxiv.org/abs/2601.11868](https://arxiv.org/abs/2601.11868)
<a id="ref-sp001effd095"></a>
- `sp001effd095` / `EFF-D095` — BFCL / Berkeley Function-Calling Leaderboard (Gorilla repo) — Berkeley — 2026-09-22 — [https://github.com/ShishirPatil/gorilla](https://github.com/ShishirPatil/gorilla)
<a id="ref-sp001effd096"></a>
- `sp001effd096` / `EFF-D096` — tau-bench: A Benchmark for Tool-Agent-User Interaction (Yao et al., 2024) — Sierra/Stanford — 2026-09-22 — [https://arxiv.org/abs/2406.12045](https://arxiv.org/abs/2406.12045)
<a id="ref-sp001effd098"></a>
- `sp001effd098` / `EFF-D098` — RULER: What is the Real Context Size of Your Long-Context Language Models? (Hsieh et al., 2024) — NVIDIA/UIUC — 2026-09-22 — [https://arxiv.org/abs/2404.06654](https://arxiv.org/abs/2404.06654)
<a id="ref-sp001effd118"></a>
- `sp001effd118` / `EFF-D118` — MLPerf Inference (MLCommons LLM methodology) — MLCommons — 2026-09-22 — [https://mlcommons.org/benchmarks/inference/](https://mlcommons.org/benchmarks/inference/)
<a id="ref-sp001effd121"></a>
- `sp001effd121` / `EFF-D121` — EleutherAI lm-evaluation-harness — EleutherAI — 2026-09-22 — [https://github.com/EleutherAI/lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness)
<a id="ref-sp001effd122"></a>
- `sp001effd122` / `EFF-D122` — HELM (Stanford CRFM holistic evaluation) — Stanford CRFM — 2026-09-22 — [https://github.com/stanford-crfm/helm](https://github.com/stanford-crfm/helm)
