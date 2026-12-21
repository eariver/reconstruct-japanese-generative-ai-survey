# SP Draft proposal r2 — readable view (mechanical, no prose edit)

Source: notes/rephase-1-drafting-synthesis-20261206/sp-draft-input-proposal-r2.json
This file is a mechanically derived readable view of EXACT unchanged JSON texts in block order: headline / deck / blocks / synthesis. BlockIDs and sourceDID metadata are separate from text. No prose editing. R1 preserved separately.

Envelope: schema_version=2.0-rc1 / issue_id=SP-efficient-llm-2026 / draft_version=v1.0
Runner: provider=UNEXPOSED model=UNEXPOSED invocation=general-authoring-proposal-sp-r2 generated_at=2026-12-06T05:52:55Z run_reference=sp-proposal-r2-20261206

## p1-bottleneck

headline: 詰まりの場所を見分ける物差し

deck: 学習の規模法則と計算資源の配分、生成時の前処理と復号の分離が中心。小さな工夫を全体の高速化と呼ばないための分け方を示す。

deck_discovery_ids: EFF-D001, EFF-D002, EFF-D003
deck_ref_mode: (absent, runner default CLAIMS)

### p1-heading [HEADING / NONE]

discovery_ids: (none)

詰まりの見取り図

### p1-scale-baseline [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D001, EFF-D002

高密度モデルを大きくするほど損失が下がる関係は、規模拡大の出発点として置く。後のChinchillaの見直しは、同じ計算量でもモデルと学習トークンの配分をほぼ均等に寄せる方が効率がよいと提案し、およそ20トークン毎パラメータという目安を示した。いずれも要旨段階の整理で、係数の細部や等計算量曲線の全体は読み込んでいない。ここでは量を増やす話と、どこに割くかの話を分けるために引く。

### p1-scheduling-split [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D003

生成の実行では、まとめて処理する方式から、要求ごとに細かく差し替える反復的な順序づけへの転換が要点になる。前処理と復号を分けて扱い、復号待ちの隙間を埋める考え方は、後の連続的なまとめ処理やPaged管理、前方共有の設計へつながる。仕組みの全体や速度の数値は一次情報の本文までは追っておらず、数値的な高速化としては引用しない。

### p1-compare [TABLE / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D001, EFF-D002, EFF-D003

| 観点 | 内容 | 残る限定 |
| --- | --- | --- |
| 規模の法則 | 損失のべき乗則を出発点に、配分の見直しへ | 係数表や実験条件は未読、要旨の形のみ |
| 資源配分 | モデルとトークンの均等な伸ばし、約20トークンの目安 | 等計算量曲線の全体は未読、普遍の定数にしない |
| 実行順序 | 反復的な順序づけ、前処理と復号の分離 | 手順の細部や速度数値は未読、数値引用なし |

### p1-limits [NOTE / LIMITATIONS]

discovery_ids: EFF-D001, EFF-D002, EFF-D003

読みの境界として、係数表や等計算量曲線、順序づけの詳細や速度表は本文まで読み込んでいない。比率や目安は報告の見出しとしての扱いに留め、普遍の定数や実測の高速化としては扱わない。

## p2-scaling-adaptation

headline: 学びを安くし適応を軽くする

deck: 低精度の型と大規模な混合精度学習、直交化による更新、蒸留と低ランク適応、分散の並列化、重複除去と混合比調整が中心。量を増やさずに学びを整える方向を示す。

deck_discovery_ids: EFF-D005, EFF-D006, EFF-D007, EFF-D067, EFF-D068, EFF-D101, EFF-D138, EFF-D139
deck_ref_mode: (absent, runner default CLAIMS)

### p2-heading [HEADING / NONE]

discovery_ids: (none)

規模と学習と適応

### p2-fp8-train [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D005, EFF-D006, EFF-D065, EFF-D038

8ビット浮動小数の型の定めは、後の大規模な混合精度学習の前提になる。DeepSeekのV3は671B級の混合専門家モデルを8ビット混合精度で学び、複数トークン予測を学習目的に入れた。細粒度の行列積や専門家並列の通信が支えるが、カーネルの数値解析や学習基盤の表全体は追っていない。複数トークン予測は後の推測的復号の再利用にもつながるが、表の数値としては引用しない。

### p2-optimizer-data [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D007, EFF-D009, EFF-D138, EFF-D139

更新の直交化は、報告の段階では学習の安定や高い学習率を許す工夫として受け止める。実装の記録や実験記録までは確かめておらず、安定化の議論として扱わない。Qwen系の来歴では3対1の混合方向の告知の記録がある起点の告知になり、後の世代へつながる。学習素地の側では、繰り返し文の除去が記憶の排出を減らし、混合比の調整が代理モデルでの領域重みづけで学習を速める。いずれも要旨と構造の範囲で、道具の細部や重み表の全体は追っていない。

### p2-adapt [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D067, EFF-D068, EFF-D069

知識の蒸留は柔らかい教師信号で容量と品質の折り合いをつける出発点で、低ランク適応は重みを凍らせて小さな行列だけ学ぶことで微調整の記憶と保存を大きく減らす。推論の蒸留では大規模な強化学習で推論の型を育て、小さなモデルへ写す流れが現在の使い方の軸になる。温度実験や順位走査、学習管路の評価表の全体は追っておらず、仕組みの由来として置く。

### p2-parallel-list [BULLET_LIST / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D101, EFF-D102, EFF-D103, EFF-D104, EFF-D105, EFF-D106, EFF-D107, EFF-D108

- テンソル並列は層内を分けて通信を抑え、大きなモデルを載せる方向で、計算量自体を減らす話ではない。通信設計の全体は追っていない。
- 管路並列は層を分けて微小な単位で流し、泡と記憶の折り合いが後の日程の起点になる。分割手順の全体は追っていない。
- ZeROは最適化状態や勾配、パラメータの重なりをほどいて装置数で学べる大きさを伸ばす。通信量の解析全体は追っていない。
- GPUからCPUへの退避は、帯域を意識した異種退避の考え方で、後のホスト側退避の理解につながる。日程設計の全体は追っていない。
- 活性の検査点化は記憶と計算の交換を明示する方向で、純粋な節約に読み替えない。図解析の全体は追っていない。
- 完全分散データ並列はZeRO系の細断を現在の処理系に載せた流れで、共同設計の細部は追っていない。
- 系列方向の分散は列の長さで分けて装置間で頭部を交換し、極端に長い系列の学習を届かせる。通信効率の解析全体は追っていない。
- 環状注意は区画ごとに注意と順伝播を環状に回し、通信と重ねて学べる文脈を装置数倍に伸ばす。重なり解析の全体は追っていない。

### p2-compare [TABLE / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D005, EFF-D006, EFF-D007, EFF-D069

| 方向 | すること | しないこと |
| --- | --- | --- |
| 低精度と学習 | 型の定めと大規模混合精度、予測の再利用 | 本文の表や数値は引用せず、条件のみ |
| 更新と素地 | 直交化の報告、重複除去と混合比 | 実装記録や道具細部は未確認 |
| 適応 | 蒸留と低ランク、推論の写し | 温度や順位の表全体は未読 |
| 並列 | 載せるための分け方、記憶との交換 | 通信や配置の全体は未読 |

### p2-limits [NOTE / LIMITATIONS]

discovery_ids: EFF-D005, EFF-D038, EFF-D069, EFF-D101

読みの境界として、低精度の細則や学習基盤の表、最適化の実装記録、蒸留や適応の表、並列の通信や配置、重複除去道具や混合の定式の全体は追っていない。価格の古さや定式の細部は未確定として残し、実測の証明にはしない。

## p3-moe

headline: 必要な部分だけ計算する

deck: まばらな扉付きの仕組みの出発点から、専門家並列と細粒度の共有専門家、通信の支え、深さ方向の条件づけまで。全体を動かさずに要所を動かす考えを示す。

deck_discovery_ids: EFF-D010, EFF-D011, EFF-D014, EFF-D064, EFF-D115
deck_ref_mode: (absent, runner default CLAIMS)

### p3-heading [HEADING / NONE]

discovery_ids: (none)

条件付き計算

### p3-origin [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D010, EFF-D011, EFF-D012

まばらな扉付きの出発点は、上位の専門家だけを選んで負荷を均す仕組みで、後の大規模な専門家並列の考えにつながる。細分化された送りや容量の係数は、通信と計算の折り合いとして読む。拡張曲線や多言語の表の全体は追っておらず、見出しの整理として置く。

### p3-deepseek-family [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D013, EFF-D014, EFF-D015, EFF-D016, EFF-D017

開放された重みの転換点や細粒度と共有専門家を持つ構成、潜在注意との結合、報告書の幅は、系譜の連続として押さえる。V4系の点検記録は精度の低い専門家や混合精度の記述を含むが、配置の頁本体までは読み込んでおらず、版や許諾の文字列は確定させない。V4構成の節ごとの定式や評価表も要旨の範囲に留め、数値は引用しない。

### p3-systems [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D051, EFF-D064, EFF-D133, EFF-D134

異種配置での実行や高効率の送受信、疎行列としての定式、専門家の選択方式は、計算と通信の両輪として読む。専門家が札を選ぶ方式は、扉付きの三つ目の整理になる。リポジトリの実装や通信量、核設計の速度表の全体は追っておらず、仕組みの説明に留める。

### p3-depth [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D115, EFF-D116, EFF-D124

層ごとの参加上限や層脱落と早期終了による自己推測は、深さ方向の条件づけとして、専門家選択とは別の軸になる。容量配分や脱落日程の全体は追っておらず、構造の範囲で置く。V4構成の節の定式も同様に要旨の範囲に留める。

### p3-compare [TABLE / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D010, EFF-D014, EFF-D133, EFF-D134

| 仕組み | 要点 | 限定 |
| --- | --- | --- |
| 扉付きの起点 | 上位選択と負荷均し | 曲線や表全体は未読 |
| 細粒度と共有 | 装置で抑える送り、結合の分岐点 | 定式や表全体は未読 |
| 通信と計算 | 送受信と疎行列核 | 実装や数値は未読 |
| 深さの条件 | 参加上限と自己推測 | 配分や日程全体は未読 |

### p3-limits [NOTE / LIMITATIONS]

discovery_ids: EFF-D014, EFF-D015, EFF-D017, EFF-D124

読みの境界として、扉ごとの微小な評価や粒度走査、潜在の定式や評価表、精度や版の結びつけ、通信核や速度表の全体は追っていない。監視対象の扱いや版の特定は未確定として残す。

## p4-attention-engram

headline: 注意と記憶を分け持つ

deck: 新型の注意と疎な注意、層をまたぐ共有、条件付き記憶の試みが中心。正確さを保つ計算と、置き場所を変える工夫を分けて読む。

deck_discovery_ids: EFF-D008, EFF-D020, EFF-D027, EFF-D123, EFF-D143
deck_ref_mode: (absent, runner default CLAIMS)

### p4-heading [HEADING / NONE]

discovery_ids: (none)

注意と記憶

### p4-qwen [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D008

Qwen系の新型は、3層の回帰側と1層の注意側の混合や ホスト側の n 品目表、単一の複数トークン予測層を含む構成で、14の指標で先行する世代を上回ると報告される。損失と正答率がずれる振る舞いや三軸での評価の考えも示される。いずれも提供側や著者側の報告で、表ごとの分解や独立した再現はなく、比率は頒布側の比較条件つきとして受け止める。

### p4-kimi [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D027, EFF-D028, EFF-D029, EFF-D127, EFF-D132

Kimi系の線形注意は、細かな扉づけを延ばした仕組みと区画ごとの手順、3対1の交互配置で全体の流れを保つ。完全な注意に対する勝ちや記憶の削減、復号の倍率は節の範囲の報告で、課題ごとの表や独立した再現は残る。リポジトリや記録、実行環境の対応は配置の事実として押さえ、核の数値や振る舞いの評価は引用しない。

### p4-sparse-global [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D123, EFF-D125, EFF-D128, EFF-D031

V4.1系の疎な注意は、圧縮と索引と共有を組み合わせ、層をまたぐ再利用や有界の再生で鍵と値の置き場所を抑える。深い推論の索引や温め手順、学習基盤や素地作りの節は構造の範囲で、図ごとの数値や足場の細部は引用しない。GLM系での採用は別の研究室への広がりとして押さえるが、導入基盤や評価表の全体は追っていない。公開ページは告知の範囲で、索引の式や同等性の手順は別資料に属する。

### p4-engram [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D143, EFF-D144

条件付き記憶の試みは、記号の埋め込みを圧縮と多重のハッシュ、文脈の扉づけ、分岐の統合で引き直し、疎な参照で計算と記憶を付け替える。配分の法則や差分の表、等規模での上回りは著者側の報告で、曲線の点や学習費用の洗い出しは残る。Qwen側のホスト表との由来関係は、並行して生じた別の応答として扱い、確立した派生とはしない。デモや図の公開は頁の存在として押さえ、中身の数値としては引用しない。

### p4-foundations-list [BULLET_LIST / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D018, EFF-D019, EFF-D020, EFF-D021, EFF-D022, EFF-D023, EFF-D024, EFF-D025, EFF-D026

- 単一の頭で鍵と値を共有する方式は、記憶を頭数分だけ減らす出発点で、品質の折り合いの表全体は追っていない。
- 複数頭をまとめて共有する方式は、学習済みからの作り替えで広く使われる形で、作り替え費用の表全体は追っていない。
- 入出力に配慮した正確な注意は、近似を入れずに読み書きを減らす方向で、複雑さの証明や表全体は追っていない。
- 並列と分割を組み替えた続編は、等価性を保つ高速化として読み、分割の細部や表全体は追っていない。
- 機種依存の非同期や低精度の続編は、同じ式でも機種で効率が変わる例で、管路の細部や表全体は追っていない。
- 選択的な状態空間は、入力で選び分ける線形の系列混合で、走査の定式や表全体は追っていない。
- 扉付きの差分は、回帰側の直接の親になる工夫で、扉の分解の全体は追っていない。
- 滑走窓と共有の報告は、実用の局所注意の基準で、窓の分解の全体は追っていない。
- 階層的に圧縮して選ぶ疎な注意は、学習で育てる点で後付けの間引きと区別する。核の細部や速度表全体は追っていない。

### p4-cache-list [BULLET_LIST / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D109, EFF-D110, EFF-D111, EFF-D112, EFF-D114, EFF-D083

- ヘビーヒッターと近傍を残す方式は、ごく一部のトークンが注意を支配する観察に基づく。分析の全体は追っていない。
- 先頭の吸着と窓の組み合わせは、流れ作業の生成で窓の弱さを補う。生起の分析全体は追っていない。
- 末尾の窓から要点を選ぶ方式は、調整なしで圧縮して復号する。群の分析や長い文脈の表全体は追っていない。
- 層ごとに配分を変える方式は、層の違いを活かす。漏斗の本文や評価の全体は追っていない。
- 外付けの再利用や退避は、特定の処理系に寄らない共有の例で、接続や基盤の表全体は追っていない。
- 混合疎密の文書は、疎と密の混成と学習量を要旨で押さえる。頁本体までは読み込んでいない。

### p4-compare [TABLE / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D008, EFF-D027, EFF-D143, EFF-D020

| 区分 | 正確さを変えない工夫 | 置き場所を変える工夫 |
| --- | --- | --- |
| 新型の報告 | 三軸評価と混合、節範囲の勝ち | ホスト表や交互配置、版の限定 |
| 疎と共有 | 索引と選択、層またぎの再利用 | 図ごとの数値は引用せず構造のみ |
| 条件付き記憶 | 疎な参照と配分 | 曲線の点や費用は未確定、派生にしない |
| 基礎と退避 | 正確な注意と局所の基準 | 品質や速度の表全体は未読 |

### p4-limits [NOTE / LIMITATIONS]

discovery_ids: EFF-D008, EFF-D027, EFF-D123, EFF-D143

読みの境界として、表ごとの分解や課題ごとの表、図ごとの数値や足場、索引の温めや評価表、配分曲線や学習費用、核の数値や振る舞いは追っていない。比率や勝ちは報告条件つきで、独立した再現や監査はない。由来の断定や普遍の証明にはしない。

## p5-decoding-testtime

headline: 推測で速め試行で整える

deck: 草案と検証の推測的復号、計算量に見合う試行の配分、切り詰めと振り返りが中心。速さと質の折り合いを試行の側から整える。

deck_discovery_ids: EFF-D036, EFF-D148, EFF-D150, EFF-D151, EFF-D039
deck_ref_mode: (absent, runner default CLAIMS)

### p5-heading [HEADING / NONE]

discovery_ids: (none)

復号と試行

### p5-eagle [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D033, EFF-D034, EFF-D035, EFF-D036, EFF-D037

推測的復号の出発点は、草案が当たる割合で速さが決まり、分布を保つことを条件にする。軽い頭を足す方式や木構造の検証、機能段階での草案は、この枠の発展で、貪欲な場合の保全や木の作り、受容の表の全体は追っていない。報告される倍率は著者側の節の範囲で、バッチの大きさへの感じ方や品質との絡みは未確定として残す。

### p5-reasoning [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D148, EFF-D149, EFF-D150, EFF-D151

試行の計算配分は、難しさに応じた探索と分布の直しで、基本の選び方より効率を上げると報告される。小さなモデルと試行の組み合わせが大きなモデルを上回る場合があるが、成功しうる条件つきの話である。問い集めの作りや予算強制、長く考える学習の切り詰め、考え過ぎの山と谷は、いずれも表や節の範囲の報告で、検証器の作りや数量の分解、特定のモデルや数学の種目を超える一般化、学習費用、仕組みの因果の全体は追っていない。費用を入れた効用では長い生成の割高さが示され、早止めの考えにつながるが、仕組みの証明にはしない。

### p5-deploy [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D039, EFF-D129

実装の側では、モデル自身の層で草案する文書化や、共有の記録にある受容の伸び、実行環境の対応表が配置の事実として置かれる。頁本体までは読み込んでおらず、数値の裏づけとしては引用しない。リポジトリ同一性など未解決の点は事実として扱わない。

### p5-compare [TABLE / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D036, EFF-D148, EFF-D149, EFF-D150

| 方向 | 報告の要点 | 限定 |
| --- | --- | --- |
| 草案と検証 | 当たり割合で決まる速さ、分布の保全 | 受容や木の全体は未読 |
| 試行の配分 | 難しさ応じの探索と分布直し | 検証器や数量の分解は未読 |
| 切り詰め | 予算強制と学習による刈り込み | 特定種目超の一般化はしない |
| 振り返り | 山谷と早止め、費用の割高さ | 因果の全体は未読 |

### p5-limits [NOTE / LIMITATIONS]

discovery_ids: EFF-D036, EFF-D148, EFF-D150, EFF-D039

読みの境界として、木の作りや学習資料、検証器の作りや数量の分解、特定種目を超える一般化、学習費用、受容の仕組みの全体は追っていない。倍率や伸びは著者側の節や表の範囲で、独立した再現はない。推測の工夫を単体で費用や速さの確定にはしない。

## p6-precision-local

headline: 精度を落とさず軽く持つ

deck: 重みの量子化と活性の扱い、微調整と枝刈り、素朴な低ビットと型の定め、容れ物と実行環境が中心。手法と容れ物を混同せずに読む。

deck_discovery_ids: EFF-D041, EFF-D045, EFF-D046, EFF-D047, EFF-D048, EFF-D050, EFF-D165
deck_ref_mode: (absent, runner default CLAIMS)

### p6-heading [HEADING / NONE]

discovery_ids: (none)

精度と配置

### p6-port [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D165

実行環境への移植の存在は、結合要求の記録で確かめられる。65件の変更、8月27日の併合、変換器や混合の記述、検証の手順が報告される。パープレキシティのわずかな差や正答率の一致、行の一致、アーキテクチャ試験の通過は、頁で報告された検証の範囲で、独立した作り直しや測定は行っていない。 ホスト側の表の振る舞いも実装の説明として受け止める。

### p6-ptq [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D041, EFF-D042, EFF-D043, EFF-D044

学習後の量子化は、突出した要素の分離、二次情報を用いた重みのみの整形、活性の難しさの移し替え、顕著さの保護という別々の道筋で読む。層ごとの誤差や平滑化の係数、顕著さの表や装置上の表の全体は追っておらず、要旨の区別として置く。

### p6-native [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D045, EFF-D046, EFF-D047, EFF-D135, EFF-D136, EFF-D137

微調整と量子化の接点、刈り込みの一発処理、素朴な低ビットの育成は、方向の証拠として置く。工業的な普及の有無は開いたままで、否定にはしない。三値の重みや微小塊の定め、置換としての評価の全体は追っておらず、定めの水準や確立した役割として扱う。

### p6-local [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D048, EFF-D050, EFF-D052, EFF-D164

容れ物の仕様は、配置や読み込みの定めであって、手法そのものではない。実行環境の実装や異種の配置、量子化されたモデルの案内、利用側の計測は、頁や記録の範囲で押さえる。コードの実装の正確さや指南の版結び、表の品質の裏づけは、独立した確認がないものとして残す。

### p6-compare [TABLE / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D041, EFF-D045, EFF-D047, EFF-D048

| 区分 | 内容 | 限定 |
| --- | --- | --- |
| 移植の存在 | 結合要求の記録と報告された検証 | 正しさの作り直しはしない |
| 学習後の整形 | 分離と整形、移し替えと保護 | 細部の表全体は未読 |
| 素朴な低ビット | 育成の方向と型の定め | 普及や表全体は未確定 |
| 容れ物と実行 | 仕様と実装、案内と計測 | 実装の監査や裏づけは未了 |

### p6-limits [NOTE / LIMITATIONS]

discovery_ids: EFF-D165, EFF-D047, EFF-D164, EFF-D050

読みの境界として、突出の生起や層ごとの誤差、平滑化の係数、顕著さや最適化、求解や安定性、普及の有無、仕様書の細部、評価一式、品質の裏づけ、分岐先の内容の監査、版の結びつけ、表の条件の全体は追っていない。容れ物を手法と呼ばず、移植の正しさや速度の主張は行わない。

## p7-serving-routing

headline: 捌きと振り分けを整える

deck: 溜め置きと接頭辞の再利用、核と実行基盤、前後段の分離とまとめ、連鎖と振り分けが中心。単体で費用や速さを決めない読み方を示す。

deck_discovery_ids: EFF-D053, EFF-D054, EFF-D056, EFF-D059, EFF-D154
deck_ref_mode: (absent, runner default CLAIMS)

### p7-heading [HEADING / NONE]

discovery_ids: (none)

提供と振り分け

### p7-routing [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D154, EFF-D155, EFF-D157

連鎖の出発点は、採点と止め手で強いモデルと弱いモデルを使い分け、資料によって数割からほぼ全部の節約を報告する。価格の並びは資料で変わり、古さは構造として残る。好み資料で学ぶ振り分けは、集め方や費用の記録とともに置かれるが、表の取り出しや構成の分解は追っていない。分布がずれると脆くなる報告は、振り分けの伸びに条件が要ることを示す反例で、本文の全体までは追っていない。

### p7-memory [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D053, EFF-D054, EFF-D055, EFF-D113

鍵と値の置き場は、区画で割って詰め替えを減らし、接頭辞の木や構造化された手順で要求をまたいで再利用する。粒度の違いは構造の違いとして読む。表設計や日程、実装の詳細、文書の版結びの全体は追っておらず、確立した役割として置く。

### p7-kernels [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D056, EFF-D057, EFF-D058, EFF-D066, EFF-D078

復号の核や機種別の最適化、製品の基盤、共有の基盤、文書と処方の組み合わせは、配置の事実として押さえる。核のコードや計測の手順、対応版の細部、文書の版結びの全体は追っておらず、数値の裏づけとしては引用しない。

### p7-disagg [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D059, EFF-D060, EFF-D061, EFF-D062

前処理と復号の分け置きや、締切を意識した良品率、溜めの共有、詰め込みとの同居は、分離と費用の折り合いとして読む。配置や良品率、取決めや評価の全体は追っておらず、要旨の範囲に留める。発見子のずれは上流の由来として残し、引用には使わない。

### p7-compare [TABLE / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D154, EFF-D053, EFF-D056, EFF-D059

| 対象 | できること | 測られていない点 |
| --- | --- | --- |
| 連鎖と振り分け | 使い分けと止め手、条件つきの伸び | 定式や価格の古さは残る |
| 置き場と再利用 | 区画と接頭辞の共有 | 設計や版の全体は未読 |
| 核と基盤 | 復号の核と製品の支え | コードや計測は未読 |
| 分離 | 段の分け置きと共有 | 配置や評価の全体は未読 |

### p7-limits [NOTE / LIMITATIONS]

discovery_ids: EFF-D154, EFF-D057, EFF-D061, EFF-D062

読みの境界として、連鎖の定式や価格の古さ、表設計や日程、核のコードや計測、対応版や配置、評価の全体は追っていない。速度や費用の数値は独立に確かめられておらず、構成単体で費用や速さを決めない。脆さの条件を外して伸びだけを引用しない。

## p8-specialization-jev

headline: 作らずに済ませる特化

deck: 型付きの出力と並列の試し、応答の速さと価格の言い回し、別名と利用の上限が中心。生成を避ける選択肢として条件つきで読む。

deck_discovery_ids: EFF-D070, EFF-D071, EFF-D141
deck_ref_mode: (absent, runner default CLAIMS)

### p8-heading [HEADING / NONE]

discovery_ids: (none)

生成の回避

### p8-launch [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D070

公開の記録は、新しい構成と並列の試し、較正付き決定という学習の名を掲げる。応答の速さや倍率、価格の言い回しは、頁の偏りを断った上での頒布側の主張で、独立した再現はない。履歴の版は9月21日の提供分に結びつけ、現在の版とは区別する。内部の手順は開示がなく、試しの意味以上には扱わない。

### p8-concepts [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D071

概念の頁は、型付きで機械が直接使える決定や、群での較正は個の正しさを保証しないこと、文字入力のみの受け付けを示す。振る舞いや多言語の質は独立に確かめられておらず、契約の細部は別の資料に属する。履歴の版は9月21日の提供分に結びつけ、数え方の記載がない部分は現在の扱いに留める。

### p8-alias [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D141

別名の頁は、別名が版付きの識別子に解けることや、秒あたりのトークン数と分あたりの要求数の上限、顧客資料で調整しないことを示す。いずれも頁の説明で、処理能力の実測ではない。日本語を含む多言語の弱さや手元での試しの注意が記される。履歴の版は9月20日の提供分に結びつけ、1.13の扱いは確定済みで、後の1.14のずれを過去に投影しない。

### p8-compare [TABLE / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D070, EFF-D071, EFF-D141

| 頁 | 主張の範囲 | 限定 |
| --- | --- | --- |
| 公開 | 新構成と並列の試し、速さと価格の言い回し | 再現なし、内部は非開示 |
| 概念 | 型付きの決定と群での較正、文字入力のみ | 質の独立確認なし、契約は別資料 |
| 別名と上限 | 別名の解け方と利用の上限 | 実測でなく頁の説明、後のずれは投影しない |

### p8-limits [NOTE / LIMITATIONS]

discovery_ids: EFF-D070, EFF-D071, EFF-D141

読みの境界として、遅延や価格、正確さの独立した再現はなく、内部の手順や較正の質、契約の細部は未確定のまま残す。速度や価格の言い回しを処理能力の実測に読み替えない。参照契約の本体は未取得で要旨の範囲に留まり、世界的な不存在の証明にはしない。引用は公開した頁の範囲で、未公開の引用は作らない。

## p9-capstones-measurement

headline: 旗艦と計り方を整える

deck: V4.1系の配置と来歴、種目別の指標と妥当性、計測の道具の使い分けが中心。順位づけでなく条件の読み方を示す。

deck_discovery_ids: EFF-D030, EFF-D032, EFF-D093, EFF-D119
deck_ref_mode: (absent, runner default CLAIMS)

### p9-heading [HEADING / NONE]

discovery_ids: (none)

旗艦と計測

### p9-capstones [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D030, EFF-D032, EFF-D081, EFF-D126

旗艦の記録は、疎な注意と ホスト側の表、混合精度や再生、草案の組み合わせを配置の事実として押さえる。履歴の読み物は版の範囲での確定に留め、現在の頁のずれや図ごとの特定は未確定として残す。公開の記録は疎な注意の初出と価格の切り下げ、頒布物の所在を示す告知の範囲で、仕組みの式や同等性の手順は別資料に属する。公式の来歴説明や価格の受け渡しは、頒布側の枠組みとして受け止め、実証にはしない。

### p9-qwen-glm [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D145, EFF-D130, EFF-D131

Qwen側のホスト表と条件付き記憶の由来は、並行して生じた応答として扱い、確立した派生とはしない。由来の言い切りは行わない。検査記録の同一性や許諾、版の扱い、文書側の比率は、頁や記録の範囲で押さえ、測定条件の全体は追っていない。異なる面の数値を混ぜて比べない。

### p9-bench [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D088, EFF-D089, EFF-D090, EFF-D091, EFF-D092, EFF-D093, EFF-D094

知識や科学、試験、コード、課題解決の指標は、分類と妥当性の枠組みとして置く。改訂の別や分割、窓の指定、検証を経たものへの作り替え、版の区別は、数値を比べる前に結びつけるべき条件である。本文の作りや収集の手順の全体は追っておらず、数値の引用は行わない。公開と商用と秘蔵の数値を混ぜない。

### p9-metrics [PARAGRAPH / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D095, EFF-D096, EFF-D098, EFF-D118, EFF-D119, EFF-D121, EFF-D122

道具呼び出しや対話の安定性、長い文脈の効き、監査のある場面、生成の計測、評価のハーネス、透明性の報告は、いずれも条件づけの規則として読む。生成の計測は出力の速さや初動、間隔、要求の捌きを記し、後継の扱いは名指しに留めて単独の姿は未確定として残す。リポジトリや本文の全体は追っておらず、図の引用は行わない。

### p9-compare [TABLE / CLAIMS_AND_LIMITATIONS]

discovery_ids: EFF-D030, EFF-D032, EFF-D093, EFF-D119

| 対象 | 配置の事実 | 引用しない点 |
| --- | --- | --- |
| 旗艦 | 疎な注意と表、告知と頒布 | 図ごとの数値や版の特定 |
| 由来 | 並行の応答、記録の同一性 | 派生の断定や条件の全体 |
| 指標 | 分類と妥当性の枠組み | 本文や手順の全体、数値 |
| 計測 | 条件づけの規則と道具の役割 | リポジトリや本文の全体、図 |

### p9-limits [NOTE / LIMITATIONS]

discovery_ids: EFF-D030, EFF-D032, EFF-D093, EFF-D119

読みの境界として、履歴の版や図ごとの特定、索引の式や同等性の手順、由来の言い切り、測定条件、本文や手順、ハーネスの結びつけ、持続の特定の全体は追っていない。順位づけや横断の比較は行わず、条件の違いを混ぜない。後継の単独の姿は未確定のまま残す。

## synthesis.profile_payload (THEMATIC 4 keys)

### branch_transition_synthesis

高密度の拡大から条件付きの計算へ、注意の共有と疎化へ、推測と試行へ、精度の扱いと容れ物へ、捌きと振り分けへという枝分かれを、来歴の連続として読む。QwenやDeepSeek、KimiやGLMの旗艦は、注意や精度、復号や提供の工夫を集めた節目の例で、単独の頂点ではない。蒸留や低ランク、並列や素地の整えは、量を足さずに整える脇の流れとして保つ。

### parallel_competing_relations

疎な注意の複線や混合精度の複線、草案の複線、容れ物の複線は、競合ではなく並行する応答として置く。Qwen側のホスト表と条件付き記憶の試みは、由来を断定せず並行に扱う。連鎖と振り分けの伸びは、脆さの条件と対にして読む。価格や速度の言い回しは、頒布側の枠組みとして切り分け、実測とは分ける。

### unresolved_lineage_questions

粒度走査や混合の重み表、索引の温めや評価表、配分曲線や学習費用、核の数値や振る舞い、版や足場の特定、後継の単独の姿、参照契約の本体は、いずれも未確定として残す。由来の言い切りや普遍の証明は行わない。図ごとの数値や異なる面の数値の混合は避け、条件の結びつけが要るものは結びつけが揃うまで引用しない。

### historical_attribution_boundaries

9月21日時点の提供分に結びつけた版の扱いを保ち、現在のずれを過去に投影しない。別名の1.13の扱いは確定済みとして、後のずれを新たな欠けにしない。速度の上限は利用の上限として読み、処理能力の実測に読み替えない。参照契約の本体は未取得のまま要旨の範囲に留め、不存在の証明にはしない。引用は公開した頁の範囲で行う。

## synthesis.publication_payload

{}
