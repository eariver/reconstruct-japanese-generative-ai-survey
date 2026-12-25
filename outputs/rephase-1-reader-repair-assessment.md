# 2026-12-25　Weekly・Special 読者向け原稿の生成結果

**両版とも、実資料から生成した本文・表・書誌を確認できます。** [Weekly W34](reader-surfaces-0ba0018d/W34.md) ｜ [Special：効率的なLLM](reader-surfaces-0ba0018d/SP.md) ｜ [入力・出力の原文JSONと照合記録](reader-surfaces-0ba0018d/README.md)

| 版 | 内容 | 独立確認の結果 |
|---|---|---|
| Weekly R3 | 5企画、選定45件、表5点・22行、書誌57件 | 年の記述と研究結果の解釈を修正。最初の出力との差は本文2か所のみ。 |
| Special R2 | 9企画、技術ノート130件、書誌132件 | 比較表16セル、必須15項目（充足2、制約明示13）を確認。今回の内容点検範囲で公開を妨げる指摘なし。 |

Weeklyでは、根拠が年までのため「2028年初頭」を「2028年」に修正しました。また、ある実験条件で得た堅牢性の順位を別の条件にそのまま当てはめられないという研究結果を明示しました。形式検査だけではこの2点を見落とします。

初回の生成処理はWeekly約300秒、Special約55秒で正常終了しました。ただしSpecialの事後検査では隔離環境のGitインデックスの差分を検出し、初回全体を失敗として保存しました。[独立調査](../notes/rephase-1-reader-repair-20261223/independent-real-post-review.md)でファイル時刻・inodeのキャッシュとチェックサムのみの変化と確認し、Specialの出力をそのまま保持しました。修正版Weeklyは別の隔離コピーで約298秒、事後検査も通過しました。[最終照合](../notes/rephase-1-reader-repair-20261223/independent-final-surfaces.md)で両版の出力と承認・作業データの保存を確認しました。

修正版 `0ba0018d` は対象テスト55件に全件成功。配送用パッチからの復元結果も全782ファイルで一致しました。準備や修復に要した工程を含めた総工数削減は未測定です。[処理範囲・逸脱・引き継ぎ](../notes/rephase-1-reader-repair-20261223/astra-closeout-resolution.md)

**現在は両版とも `DRAFT_COMPLETE`。** Architecture承認済み、Publication Previewは保留中です。次は原文JSONを対象に正式な意味・編集レビューを行い、組版用ソースの生成と再検証、PDFの作成・目視確認へ進みます。TinyTeXと日本語フォントはローカルで所在を確認しました。ビルドは未実施です。
