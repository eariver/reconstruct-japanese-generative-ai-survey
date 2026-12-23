# W34 読者出版原稿 R2 独立再評価

観察 2026-12-21T23:40:15Z。対象は active R2 `outputs/reader-publication-20261221/W34.md`（184行、47,156 bytes、SHA256 `765ece6cdebfbf61cfccb6eead9a05e30a0d554e13694af1b385057d739a8263`）と active packet `notes/rephase-1-reader-publication-20261221/w34/`。本レビューは不改変の bounded proposal text assessment であり、formal approval、reader surface/visual PASS、PDF 承認、semantic/editorial PASS、Stage/State 変更ではない。原稿・旧R1データ・canonical source は一切変更していない。

## 判定

**PRIOR FINDINGS RESOLVED / HIGH-IMPACT DECISION-PARAGRAPH CORRECTIONS 2件（任意改善 4件）。R2 は R1 の blocking B-01〜B-07、O-01、Astra §3 の主要要求をすべて満たし、読者向けの改善も実質的。ただし新規追加の判断例のうち2箇所に、scoped source を超える適用範囲表現が残る。**

正式承認・PASS payload は生成しない。R2 bytes を独立に検証した結果として、上記2件の高影響修正と任意改善を列挙する。

## 対象同一性・読取範囲

- Active R2 原稿: `outputs/reader-publication-20261221/W34.md` SHA256 `765ece6c...`。
- Active packet: `w34/author-notes.md` `e5e61ea5...`（17,423 B）、`w34/authored.json` `e3a4243e...`（4,621 B）、`w34/source-map.json` `f8d503e8...`（323,074 B）、`w34/r2-change-log.md` `6a994fbf...`（6,731 B）。`astra-resolution.md` `883a45df...` を確認。
- 旧 R1 保全: `w34/r1/W34.md` `ccc2692d...`、`r1/author-notes.md` `7efdb0b6...`、`r1/authored.json` `ffe90ff9...`、`r1/source-map.json` `4e2f80e0...` がすべて旧 hash と一致。`source-map.active_hashes` も active 4ファイルと一致。
- 読取は前回 independent review の45 active card 読取を再利用し、active R2 原稿・packet・source-map 全量、4daf candidate-work の Architecture/State/selection/matrix/acceptance、Draft results、45 selected card の claims/limitations/source IDs/URLs/card SHA を機械対照した。保存キャプチャの追加調査や新規取得は行っていない。プロジェクト import/runtime/validator/writer、Git（status/log含む）、network/install、TeX/PDF、subagent は一切実行していない。

## 前回 B-01〜B-07・O-01・Astra §3 の照合

- **B-01 c040 dollar amounts: RESOLVED**。line 30 は具体的金額を記載せず「二次情報の段階で、一次情報からは確認できていないため、本稿では具体的な金額を示さず、一次情報で確認した数字としては扱わない。」とし、表 line 48 も数値なし。`$0.66`・`$1.98`・`0.66`・`1.98` は原稿に0件。半額の一次情報記載は保持。
- **B-02 c023 context/input: RESOLVED**。line 26「50万トークンのコンテキスト（文脈長）」、表 line 46「50万トークンのコンテキスト」。`50万トークンの入力` は0件。
- **B-03 c010 stablecoin/identity: RESOLVED**。line 60/88 は「ステーブルコイン対応ウォレット」「認証情報の分離（AgentCore Identity）」「地域や法定通貨への対応」に修正。`ドル連動`0件。O-01 も同一箇所で解消。
- **B-04 c011 Files retention: RESOLVED**。line 62/89 は「ファイルの保持範囲は本稿では断定せず、提供元の文書で条件を確認する必要がある」「ファイル保持範囲は本稿では断定しない」とし、二次情報のZDR主張・文書が沈黙しているという断定はない。source-map/author-notes は captured docs との conflict を trace 側に記録し、reader には新たな retention claim を入れていない。Astra §3 の要求どおり。
- **B-05 raw bytes/internal metadata: RESOLVED in reader prose**。`281,297`・`2,717`・`バイト`・`12の言及`・`初回観察`・`RSS` は W34.md に0件。line 128 は「8月18日に確認したページ内容に基づく週内の位置づけ」、line 134/139 は byte 数なし、line 141 は「公開された論考本文を確認した」、表148/149は reader 向け表現に修正。raw byte は source-map trace にのみ残る。
- **B-06 community/social phrasing: RESOLVED**。line 176 は「本稿で採り上げた資料の範囲では」「本稿ではその投稿を時刻・内容の権威や読者向けリンクとしては採用せず、告知の手掛かりに留める」「観測記録があることは導入の証明にならず、記録がないことも反応がなかった証明にはならない」「本稿で採り上げた資料の範囲で確認できたことだけを記す」に修正。`唯一`・`公開URLも確認できない`は0件。line 39 も保存X観測を手掛かりに限定。保存X記録に公開URLの記載があることは保持しつつ、accepted card URLでないためリンクしていない。author-notes と source-map community_perspective も更新済み。誤った social phrasing は見当たらない。
- **B-07 weekly cutoffs/weekday: RESOLVED**。line 3 に開始・終了境界、line 13 に UTC 22時換算、line 36/38/109 は終了境界 8/21 22:00 UTC、line 37/138/163 は開始境界 8/14 22:00 UTC。`週末`0件。line 24/28 の8月17日は日付のみで時刻未確認としており、未確認の8月17日UTC境界を主張していない。line 30 の8月16日16時UTC、line 39 のX時刻17:29:36Zは scoped source と整合。
- **Astra §3 の W34 要求**: 未確認二次価格削除、context/input区別、credential/identity区別、stablecoin通貨主張分離、実cutoff使用、Files retention未確定維持、social observationとadoption分離・唯一/URL不在の否定、raw byte/pipeline/cover label除去は上記のとおり addressed。ただし追加判断例の2表現は下記 HC として残る。

## 45候補・表・末尾・header・reader quality の確認

- **45候補 references**: active source-map selected 45（24 PRIMARY / 21 SUPPORTING、VERIFIED 30 / PARTIAL 15、全 MATERIAL）、全 selected の claims/limitations/URLs/source IDs/card SHA が active Evidence card と一致（差分0）。原稿のリンクは 56 occurrences / 53 unique URL で R1 から追加・削除なし、すべて active card の採用 URL/canonical_url、Drive/intake locator なし。45 selected すべてが少なくとも1本の採用リンクを持つ。4論文（2608.16096、2608.15127、2608.18389、2608.21100）は引き続き supporting/PARTIAL の著者報告で、bulk verification への格上げなし。HOLD 3件・MLflow省略行は混入なし。
- **境界・要件**: 97 boundary は source-map で全件 EXPLICITLY_STATED、Architecture 境界と一致。10 must-cover requirements・Weekly 2要件は trace され、今回の判断例追加後も source-map の reader_locations が各節の判断例を覆う。
- **末尾・header**: closing heading `今週の総括 — 分布と統治の週` は Architecture と完全一致し、最終段落（line 184）は `profile_synthesis.current_interpretation` と完全一致。`authored.json` は6キー exact、cover/frontmatter/scope_notes/final_summary 3段落は原稿に完全一致。header line 3 は「2026-W34 — 対象期間：2026年8月14日18時（開始境界）〜8月21日18時（終了境界）、米国東部時間」で、二重見出しなし。cover headline は1回、deck は副題、anchors は主な論点として配置され、旧 cover duplication は解消。
- **reader quality**: R1 より読みやすく、表の使い方・未確認範囲・判断例が追加され、単なる要約以上の適用可能性を提供している。5つの追加判断段落（line 52、93、122、151、172）はいずれも節の表・accepted claims/limitations に対応する実質的な内容で、製品能力の無根拠な格上げや新製品主張はない。ただし下記 HC-01/02 は scoped source を超える表現なので修正を要する。定型の「この表は…ために使う。例えば…」の反復と一般的注意書きの一部重複は残るが非blocking（O-R2-03/O-R2-01参照）。line 41 の The Commercial Tax は「有意性検定」が R1 から落ちたため、accepted limitation-1 の完全な限定を維持するなら復元が望ましい（optional）。

## HIGH-IMPACT CORRECTIONS

### HC-01 line 52「データを置ける地域」— scoped source にない data residency の含意

- 現文: 「①プロモーション終了後の価格条件、②データを置ける地域、③管理画面で使える地域を確認してから、短期の評価環境と本番環境を分けるか決める。」
- 根拠: c030 の accepted claim-1 は Global/Geo の cross-Region inference、limitation-2 は「Region-by-region availability must be checked in-console; not exhaustively listed in captured bytes.」、c045 は prefixed domain と Global-geography project API key による処理地域選択。いずれもデータの保存・所在（data residency）を保証・説明していない。「データを置ける地域」は読者にデータ保管場所の確認・保証と受け取られる可能性があり、導入判断の説明として scoped source を超える。
- 修正文（例）: 「②Global/Geoの推論経路を含む地域別の提供可否（データの保存場所を保証する記載ではない）、③管理画面で使える地域を確認してから…」または「②推論を実行できる地域、③管理画面で確認できる地域別の提供可否」。`source-map.json` の `reader_relevance_additions.section_decisions[0]` の「data region」も同様に修正する。

### HC-02 line 122「Teamsは管理者が追加承認を求められる／承認必須の設定」— 承認対象と主体の過一般化

- 現文: 「Messagesは既定で送信の承認と受信者の指定が必要で、Teamsは管理者が追加承認を求められるため、まず承認必須の設定で試し、記録を残す範囲と対象者を確認してから広げる。」
- 根拠: c096 の Messages は送信時の利用者承認と受信者指定（既定）；c101 の Teams は「repository administrators can require an additional approval for pull requests attributed to the Teams Copilot integration identity before merge」であり、承認は**リポジトリ管理者が Teams 連携名義のプルリクエストに求める追加承認**に限定される。Slack（c100）には承認必須設定の記載がない。現文は Teams 全体・全操作に追加承認があるように読め、「承認必須の設定」を3場面へ一般化している。
- 修正文（例）: 「Messagesは既定で送信の承認と受信者の指定が必要で、Teamsではリポジトリ管理者がTeams連携名義のプルリクエストに追加承認を求められるため、まずMessagesの送信承認やTeamsのPR追加承認など、承認を置ける場面から試し、記録を残す範囲と対象者を確認してから広げる。」source-map の `reader_relevance_additions` の該当説明も同様に PR 限定へ揃える。

## OPTIONAL / NON-BLOCKING

- **O-R2-01（line 134/139/148/149の表示枠表現）**: raw byte 数は消えたが「HTMLページはJavaScriptアプリケーションの表示枠」「MSRCの文書はJavaScriptの表示枠」は取得物の技術的説明としてまだやや工程寄り。Astra §3 の「pipeline descriptions」を厳格に読むなら、「HTMLページは内容確認に使わず、機械可読フィードのみを根拠にする」「MSRCの文書は内容確認に不使用」に簡素化できる。accepted limitation の具体性は保持できる。非blocking。
- **O-R2-02（line 41 の限定語）**: The Commercial Tax の「独立した再現や監査はない」は accepted limitation-1 の「独立した再現、有意性検定、別の監査」から「有意性検定」を落としている。他論文（line 80/140）と揃え「独立した再現、有意性検定、別の監査はない」に戻すと限定が完全。非blocking。
- **O-R2-03（定型反復・免責）**: 5判断段落が同じ「この表は…ために使う。例えば…」型でやや定型、かつ「提供元の説明」等の一般注意が複数回残る。内容は各表に対応しており実質的だが、表現を少し変えると reader flow が向上。一般免責の削減をさらに進めても、個別の未確認条件は削らないこと。非blocking。
- **O-R2-04（trace精度）**: source-map の `reader_relevance_additions` の HC-01/HC-02 該当記述、および `r2_corrections`/`author-notes` の説明は、上記 HC 修正に合わせて更新すると trace と本文が一致する。R1 hash 保全・active hash は一致しており、trace の raw byte 保持は reader 非混入の限り可。

## 制限

- 本レビューは bounded proposal text assessment のみ。formal approval、semantic/editorial PASS、reader surface PASS、PDF/visual review、Stage/State advance、Canonical source 変更ではない。
- Prior review の45 card読取を再利用し、active R2 packet と差分・hash・links・closing/header を確認した。新規 source acquisition、全 raw body の再読、project runtime/validator/writer、Git、network、TeX/PDF、subagents はなし。
- 作成ファイルは `notes/rephase-1-reader-publication-20261221/w34/independent-review-r2.md` と同 `independent-review-r2-machine.json` のみ。旧 R1・旧 independent-review・原稿・author-notes/authored/source-map/r2-change-log は無変更。`apply_patch` 不在のため Write tool で新規作成し、scratch は `/tmp/opencode` のみ。
