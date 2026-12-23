# 読者向け原稿と出典をつなぐ入力設計 — 2026-12-23

W34と特集について、本文・比較表・書誌の対応を明示した**実装用の入力案**を作成し、独立レビューで確認しました。対象資料ごとに出典を識別するため、複数の候補が同じURLを参照していても、根拠を取り違えずに扱える設計です。

| 版 | 実データで照合した範囲 | 実装用データ |
|---|---|---|
| W34 | 45件、5表22行、主出典45件と補足12件 | [入力案](../notes/rephase-1-reader-integration-20261222/weekly-input-r2.json)・[根拠と修正点](../notes/rephase-1-reader-integration-20261222/weekly-fit-r2.md) |
| 効率化特集 | 130件の技術ノート、15の調査項目、4系列の比較表16セル、主出典130件と補足2件 | [入力案](../notes/rephase-1-reader-integration-20261222/longform-input-r2.json)・[比較表の根拠](../notes/rephase-1-reader-integration-20261222/longform-fit-r2.md) |

W34では、単位と内訳を十分に裏付けられない料金の表示を絞り、比較表の各行に該当する出典を指定しました。特集では5セルの根拠や表現を修正し、原論文と後続研究がある場合に両者の書誌情報を残す方式を定めました。以前の[読者向け原稿案](reader-publication-20261221/README.md)との差分は上表の資料から確認できます。

両版とも現在は `DRAFT_COMPLETE` です。次は既存の生成処理にこの入力形式を実装し、出典の取り違えや欠落を拒否できることと、生成した本文を再現できることを確認します。PDF生成には別途TeX環境の準備が必要です。

[結論と次工程](../notes/rephase-1-reader-integration-20261222/astra-closeout-resolution.md) · [設計判断](../notes/rephase-1-reader-integration-20261222/astra-integration-resolution.md) · [独立レビューと訂正](../notes/rephase-1-reader-integration-20261222/independent-integration-review.md)
