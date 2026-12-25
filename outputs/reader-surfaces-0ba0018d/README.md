# 読者面入力ディスプレイ — W34 R3 / SP R2（0ba0018d）

**表示専用パックです。公式版・正式原稿・検証合格・公開判断ではありません。** `.rephase-1-editorial-runtime/reader-corrected-20261225T125512Z/candidate-work` の選択4ファイルを byte-exact で保持し、編集を加えない読み取り投影を添えました。TeX/PDF組版、視覚確認、正式な semantic review、State/承認の更新は行っていません。

## 収録ファイル（snapshot は原文と byte-exact）

- W34 R3 入力: [sources/2026-W34/execution/reader-repair/weekly-input-r3.json](snapshot/sources/2026-W34/execution/reader-repair/weekly-input-r3.json) — 103352 B / `e4c8d970c12f4f5684da86967fd17b2af3521c0fc66739601b3c97b5039266e6`
- SP R2 入力: [sources/SP-efficient-llm-2026/execution/reader-repair/longform-input-r2.json](snapshot/sources/SP-efficient-llm-2026/execution/reader-repair/longform-input-r2.json) — 223592 B / `0947cf7ede5b067d9e74e1ad54e3e6b819564ed26b1041862451f48b54f95af8`
- W34 canonical surface: [sources/2026-W34/publication/v2/reader-surface-input-v2.json](snapshot/sources/2026-W34/publication/v2/reader-surface-input-v2.json) — 101135 B / `f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a`
- SP canonical surface: [sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json](snapshot/sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json) — 256255 B / `a475848ba0828a1d2398ed03889148390891b52a3fd7783e2415cbfb2be0b3b0`

## 読み取り投影（公式版ではありません）

- [W34.md](W34.md): W34 canonical surface の表・出典・URL・帰属を原文のまま読むための投影。フィールド被覆を機械確認済み。
- [SP.md](SP.md): SP canonical surface のテーマ概観・年表・技術ノート130件・関連URL・4系列比較表を原文のまま読むための投影。フィールド被覆を機械確認済み。

投影は canonical surface JSON の全 scalar 値を逐語的に含みます。見出し・メタデータ行は表示用の骨組みで、本文・表・注・URL・帰属の文章は追加・言い換えしていません。

## 編集上の注意と保持された実行状態

- **W34 修正**: W34 は独立レビュー B1/B2 を受けた R3 入力からの出力です。R2/run-01 面（101,078 B / `6c2dde6e…`）との差分は2つのテキスト葉のみ（`p5-ports-pike`: `2028年初頭` → `2028年`、`p2-bullet-arxiv18389`: ベンチマーク順位の非移転表現）で、独立比較と `run-w34-r3-01` の記録に一致します。実行結果は `REAL_SURFACE_ONLY_PASS_W34`、SP 面と `.git` は不変です。
- **SP run01 の観測失敗を保持**: run 01 全体は観測者の厳密 `.git` 比較により `REAL_SURFACE_ONLY_FAILED` のままです。独立 post 調査では `.git/index` のみが stat-cache（ctime/inode/checksum）で変化し、12,362 logical entries・Git authority・非出力 worktree bytes は不変と確認されています（index baseline `afa7d6e6…` → current `0e215bf7…`）。SP surface は run 01 の byte-exact 保持（再生成なし、`a475848b…` / 256,255 B）です。
- **未実施**: 正式な pre-TeX/post-render semantic review、PDF/TeX、視覚・glyph・表レイアウト確認（SP D093 の `<45%`、長い URL 等を含む）、公開・State・承認・監査判断。独立 SP 面レビューは限定範囲で blocking issue なし、独立 W34 面レビューは R2 面の B1/B2 を記録済みですが、いずれも正式 PASS ではありません。

## 根拠（主要記録）

- [独立 W34 R3 入力レビュー](../../notes/rephase-1-reader-repair-20261223/independent-w34-r3-input-review.md)
- [独立 W34 面レビュー（R2 B1/B2）](../../notes/rephase-1-reader-repair-20261223/independent-w34-surface-review.md)
- [独立 SP 面レビュー](../../notes/rephase-1-reader-repair-20261223/independent-sp-surface-review.md)
- [独立 SP post 調査](../../notes/rephase-1-reader-repair-20261223/independent-real-post-review.md)
- [W34 R3 run-evidence](../../notes/rephase-1-reader-repair-20261223/weekly-correction-v2/run-w34-r3-01/run-evidence.json)
- [run 01 evidence](../../notes/rephase-1-reader-repair-20261223/real-prep-v5/run-reader-r2-01/run-evidence.json)
- 詳細な pin・来歴・被覆結果は [manifest.json](manifest.json)
