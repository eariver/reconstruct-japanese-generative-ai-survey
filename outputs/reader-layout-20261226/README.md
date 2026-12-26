# 読者レイアウト修正・診断PDFディスプレイ — W34 / SP（2026-12-26）

**診断PASS（正式なGate・承認・状態遷移ではありません）。** レイアウト修正後の読者ソース17ファイルと、確定済みの診断PDF・ログ・ダイジェストをそのまま収録しました。修正前は[読者ソース診断ディスプレイ](../reader-source-20261226/README.md)（W34 16ページ・SP 63ページ、レイアウト修正が必要）です。

## 診断PDF（byte-exact）

- [W34.pdf](W34.pdf) — 380,581 B / 15ページ / SHA256 `ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b`
  - ログQA PASS（overfull/underfull hbox・vbox、missing character、未定義参照/引用、rerunはいずれも0件）。
  - [独立PDF検査](../../notes/rephase-1-reader-layout-20261226/independent-pdf.md)は **PASS**。選択した開発ビルドと全15ページで内容・テキスト・リンク・図形が一致。
  - 非阻害観察: p4右段頭の`[19]`引用孤立行（リンク先は正しい）、surface上の未参照`Claim boundary`ラベル（描画内容の欠落なし）。
- [SP.pdf](SP.pdf) — 748,333 B / 65ページ / SHA256 `347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93`
  - ログQA PASS（同上0件）。
  - 独立PDF検査は **PASS**。選択した開発ビルドと全65ページで一致。
  - 非阻害観察: 小カード・章見出し等のまとめによるページ下部余白（最大p15 190.2pt、p4 180.9pt、p9 173.8pt）とp35の保守的ガードによる約115ptの余白。クリッピング・重なり・内容欠落・URL分断なし。
- 両PDFともPDFメタデータ日時のみ開発ビルドと相違（`source_date_epoch=1798272110`由来。ページ内容・画素・テキスト・リンク・版面は全ページ一致）。
- [独立配信検査](../../notes/rephase-1-reader-layout-20261226/independent-delivery.md)も **PASS**（source epoch `acde3d9f…`、DIRECT409 patch/manifest、AUTHOR/PROOF/GEN分離、SP→W34実行連鎖、17 pins、State不変を確認）。

ログとダイジェスト: [logs/W34/main.log](logs/W34/main.log) / [logs/W34/main.pdf.sha256](logs/W34/main.pdf.sha256) / [logs/SP/main.log](logs/SP/main.log) / [logs/SP/main.pdf.sha256](logs/SP/main.pdf.sha256)

## 収録 snapshot（17ファイル、byte-exact）

`snapshot/<元の相対パス>` に active candidate-work から保持（詳細は[manifest.json](manifest.json)）:

- 不変のR3入力・canonical surface・pre-TeX PASSレビュー（6）: W34/SPの`weekly-input-r3.json` / `longform-input-r3.json`、`reader-surface-input-v2.json`、`reader-surface-semantic-review-v2.json`
- 新規生成出力（11）: `main.tex` / `references.bib` / `jgaisurvey.sty` 各2、receipt（`validated-source-manifest.json`）2、archive入力（`interactive-semantic-publication-input.json`）2、W34 subject binding（`quality/subject-entity-property-binding.json`）1

## 検証

- PDF・ログ・ダイジェストはビルドディレクトリと packet の [W34-result.json](../../notes/rephase-1-reader-layout-20261226/pdf-operation/W34-result.json) / [SP-result.json](../../notes/rephase-1-reader-layout-20261226/pdf-operation/SP-result.json) のSHA256・バイト数・ページ数（15 / 65）に一致。
- snapshot 17ファイルは元ファイルおよび記録済み pin / 実行evidenceにbyte-exact一致。
- 両production-stateは`DRAFT_COMPLETE`のまま不変。**State/Gate/承認/チェックポイントの変更なし。** Gitコマンド・ネットワーク・プロジェクトimport・subagentなし。
- ルート`.gitignore`をテキスト確認済み。`outputs/reader-layout-20261226/`を無視するパターンはありません。
