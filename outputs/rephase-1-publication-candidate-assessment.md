# 公開候補の作成結果 — 2026-12-27

**WeeklyとSpecialはともに公開候補となり、プレビューの承認待ちに進みました。** 検証済みのPDFをそのまま使い、原稿、組版用ソース、品質検査、意味・編集レビュー、視覚レビューとの対応を確認しました。

| 公開候補 | ページ数 | PDFのSHA-256（先頭） | ステージ検証 | 状態遷移 |
|---|---:|---|---|---|
| [Weekly 2026-W34](publication-candidate-20261227/W34.pdf) | 15 | `ac61e780` | 合格 | 完了 |
| [Special efficient-llm-2026](publication-candidate-20261227/SP.pdf) | 65 | `347e0dd1` | 合格 | 完了 |

## 検証コストと残る制約

Specialのステージ検証は約9分22秒でした。Weeklyは初回に20分で停止しました。既存の出典照合がこの工程で繰り返されることを確認し、Weeklyの検証だけに60分の上限を設定しました。同じ公開候補と検証条件で約46分12秒かかりました。今後の工数削減では、この重複が改善対象です。

調査上の制約はWeeklyに2項目、Specialに13項目残ります。Weeklyの著者名が `Unknown` の書誌、単独の引用番号、Specialの技術ノート配置による余白などの所見は[検証記録](validated-draft-20261227/README.md)に残しています。

## 次の手順

正式なプレビュー提示には、両版のPDF・候補・状態・必要な検証記録を各版の指定ブランチに保存し、対象コミットから同じファイルを取得できることを確認する必要があります。承認判断は、そのコミットを明示した段階で行います。

[公開候補と全ハッシュ](publication-candidate-20261227/README.md) ｜ [終端の独立照合](../notes/rephase-1-publication-candidate-20261227/independent-terminal.md) ｜ [引き継ぎ](../notes/rephase-1-publication-candidate-20261227/astra-closeout-resolution.md)
