# 読者ソース・診断PDFディスプレイ — W34 R3 / SP R3（2026-12-26）

**両版ともレイアウト修正が必要です。** R3作業コピーの読者ソースと、組版が完了した診断PDFをそのまま収録しました。準備・初回組版の失敗を含む経緯は[作業記録](../../notes/rephase-1-reader-source-20261226/astra-closeout-resolution.md)にあります。ログ判定はローカルで各版のCI条件に照らした結果です。

## 診断PDF（byte-exact、合否ではありません）

- [W34.pdf](W34.pdf) — 384,188 B / 16ページ / SHA256 `2e28e94db4ba5567e2155204d394013ea0afeaa1f55f3dc1fcb60b42dd0d8462`
  - **ログQA FAIL**: `Overfull \hbox` 2件（10.14986pt too wide、`main.log` 1687/1692行目）。missing character / 未定義参照・引用 / underfull は0。
  - [独立視覚レビュー](../../notes/rephase-1-reader-source-20261226/independent-w34-visual.md)は **CHANGES_REQUIRED**。7ページの表が下端を越え、12ページでは隣のセルと文字が重なります。参考文献のURLの字間、段・ページの空白にも課題があります。
- [SP.pdf](SP.pdf) — 752,413 B / 63ページ / SHA256 `ecb16a0b71f2d86ac4317d35abde8ed4edd6078c956307b0526a8255e78609f1`
  - ログQAは PASS だが **レイアウト問題あり**: `Overfull \hbox` 2件（24.23203pt too wide、`main.log` 1761/1766行目。p.57 の Qwen 参考文献URL行）。
  - 独立視覚レビューは **CHANGES_REQUIRED**（B1–B6: Technical Notesカード末尾のURL単独/断片ページ頭、p.57 URLオーバーフル、p.38 見出し孤立、p.55–56 余白、URL内可視スペース、目次/ブックマーク先頭ジャンプ）。**ポストレンダー PASS なし。**

ログとダイジェスト: [logs/W34/main.log](logs/W34/main.log) / [logs/W34/main.pdf.sha256](logs/W34/main.pdf.sha256) / [logs/SP/main.log](logs/SP/main.log) / [logs/SP/main.pdf.sha256](logs/SP/main.pdf.sha256)

## 収録 snapshot（17ファイル、byte-exact）

`snapshot/<元の相対パス>` に `.rephase-1-editorial-runtime/reader-source-r3-20261225T182841Z/candidate-work` から以下を保持しました（詳細は [manifest.json](manifest.json)）:

- 両 R3 入力: W34 `weekly-input-r3.json`、SP `longform-input-r3.json`（2）
- canonical surface 入力: W34 / SP `reader-surface-input-v2.json`（2）
- 実際の pre-TeX PASS レビュー: W34 / SP `reader-surface-semantic-review-v2.json`（2）
- 実際のソース追加11ファイル: `main.tex` / `references.bib` / `jgaisurvey.sty` 各2、receipt（`validated-source-manifest.json`）2、archive入力（`interactive-semantic-publication-input.json`）2、W34 subject binding（`quality/subject-entity-property-binding.json`）1

## 検証

- PDF・ログ・ダイジェストはビルドディレクトリと packet の [W34-result.json](../../notes/rephase-1-reader-source-20261226/pdf-operation-v3/W34-result.json) / [SP-result.json](../../notes/rephase-1-reader-source-20261226/pdf-operation-v2/SP-result.json) の SHA256・バイト数・ページ数（16 / 63）に一致。
- snapshot 17ファイルは元ファイルおよび記録済み pin / run-evidence に byte-exact 一致。
- 両 production-state は packet result の preserved pin と一致し、パック作成前後で不変。**State/Gate/承認/チェックポイントの変更なし。**

## `.gitignore` 確認（テキスト読取のみ、Gitコマンドなし）

ルート `.gitignore` のみを読み取りました。`/.rephase-1-editorial-runtime/` は無視されますが、`outputs/reader-source-20261226/`、PDF、snapshot、logs、manifest、README を無視するパターンはありません。**Human がそのまま含められる状態で、ignore パターンの問題はありません。**

詳細: [manifest.json](manifest.json)
