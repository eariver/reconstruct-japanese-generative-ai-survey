# W34 R3 独立テキスト確認 — bounded proposal text only

観察 2026-12-21T23:50:24Z。対象 active R3 `outputs/reader-publication-20261221/W34.md`、`w34/authored.json`、`w34/source-map.json`、`w34/r3-change-log.md`。R2 independent-review-r2 の HC-01/HC-02 と固定読みの保全を確認する短い独立チェックであり、formal generated route/Gate 承認、semantic/editorial PASS、reader surface/visual PASS、PDF 承認ではない。旧データ・原稿・packet は変更していない。

## 同一性・保全

- Active: W34.md SHA256 `67e3990266c7a295682de58034eadc740b25aaa4c366fef01fc41a2d007a19dc`、authored.json `e93eeae64dc56bccfab1c9a7c568d83c502b4b316b97a632ee14d4586811347a`、source-map.json `49920bd852bcc2aa8ffc8331a4e897e2813c49393f2ee4986338c044de3daf80`、r3-change-log.md `24a8b9ad83e6966408c89c006fd06f1ed7c7ac05a8ce5dcc47db1a70cdca01c1`。
- source-map `active_hashes` は active 4ファイル＋r2-change-log と一致。`r2_preserved` は `w34/r2/` の W34/author-notes/authored/source-map/r2-change-log と一致、`r1_preserved` も `w34/r1/` と一致。
- R2→R3 の原稿差分は対象箇所のみ（frontmatter lede の table guidance、The Commercial Tax の限定語、5節の判断例、KEV/MSRC の表示枠表現、表の2セル）。他行・リンクに差分なし。45 selected、97境界、10 obligations、2 Weekly requirements、56 link occurrences / 53 unique URL、HOLD/MLflow 除外は保全。

## HC-01 / HC-02 と前回任意項目

- **HC-01 line 52: RESOLVED**。`データを置ける地域` は削除され、「Global/Geoの推論経路を含む地域別の提供可否（データの保存場所を保証する記載ではない）」と「管理画面で確認できる地域別の提供可否」に修正。c030 の Global/Geo cross-Region inference・console availability、c045 の地域処理選択の範囲に収まり、data residency/storage 保証を含意しない。source-map `reader_relevance_additions` の data region も修正済み。
- **HC-02 line 122: RESOLVED**。Messages は既定の送信承認・受信者指定、Teams は「リポジトリ管理者がTeamsのCopilot連携名義のプルリクエストに、マージ前に追加の承認を求められる」、Slack は公開説明に同じ承認必須設定の記載がない、と限定。c096 claim-2、c101 claim-2、c100 の scoped 記述と整合し、三面への一般化はない。
- **O-R2-01〜04**: JS-shell wording は reader から除去され HTML/MSRC は内容確認に不使用とした表現に整理、The Commercial Tax に「有意性検定」を復元、5判断例の書き出しは多様化（定型「この表は…ために使う」なし）、source-map trace も更新。新しい scope 逸脱は見当たらない。

## 末尾・authored・機械照合

- closing heading `今週の総括 — 分布と統治の週` は Architecture と完全一致、最終行（line 184）は `profile_synthesis.current_interpretation` と完全一致。authored.json は6キー exact、summary heading・最終段落 exact、cover/frontmatter/scope_notes/final_summary 3段落すべて原稿と一致、cover headline は1回。
- 45 selected の source-map claims/limitations/URLs/source IDs/card SHA は active card と差分0（24 PRIMARY / 21 SUPPORTING、VERIFIED 30 / PARTIAL 15）。45すべてが採用リンクを持ち、reader の全リンクは accepted card URL/canonical_url のみ。R2 からの URL 追加・削除なし。
- header line 3 と scope note の開始・終了境界/UTC変換は R2 から不変で正しい。`0.66`/`1.98`、`50万トークンの入力`、`ドル連動`、raw byte 数、`12の言及`、`初回観察`、`RSS`、`週末`、`表示枠`、`データを置ける地域` は active W34.md に0件。

## 判定

**R3 bounded proposal text: HC-01/HC-02 corrected and no new scope error in the scoped changes.** これは提案テキストの限定確認のみであり、生成経路の完全導出、Gate、承認、semantic/editorial PASS、PDF/視覚レビューを意味しない。変更・確認範囲は R3 diff と保存 R2/R1 機械照合に限定。Git、project runtime/validator/writer、network、TeX/PDF、subagents はなし。`apply_patch` 不在のため Write tool で新規2ファイルのみ作成し、scratch は `/tmp/opencode`。
