# 公開プレビュー第1版 承認結果 — Weekly 2026-W34 / Special efficient-llm-2026

隔離リハーサルにおける公開プレビュー第1版（r1）の承認結果、**11ファイル**の表示用コピーです。Human Owner の発言「十分な出来です。どちらも承認します。」に基づき、**`2026-W34` と `SP-efficient-llm-2026` の両版で `PUBLICATION_PREVIEW` 第1版が `APPROVED`** として記録されました（`reviewed_by = "Human Owner (chat approval)"`、`reviewed_repository_commit_sha = a7ed649f1e2cfdc947ebc74d87036a72239d2e0b`）。

## 重要な区分

- **承認済みなのは r1 の両版**です。後続の **Freeze はまだ pending** で、両版とも状態は `RELEASE_CANDIDATE`、`next_action = stage:freeze`、`terminal_reason = null`、`machine_checkpoints` は `publication_preview = passed` / `freeze = pending` / `release = pending`、freeze・release の provenance は `null` です。Freeze や Release は実行していません。
- **この11ファイルは隔離コピー内の未コミット変更**（7新規・4変更・0削除）です。レビュー対象コミット **`a7ed649f…` は承認前のスナップショット**であり、この11ファイルを含みません。commit・push は行っていません。
- 本パックは承認結果の**表示用コピー**であり、新しい承認・意味/視覚レビュー・Gate 変更・Freeze・Release・公開・Production 操作ではありません。全体は引き続き NOT_READY で、既存の調査上の制約（W34 2件 / SP 13件）や監査・採用・工数削減の未完了は変わりません。

## 承認結果の概要

| 版 | 判断 | 記録時刻 (UTC) | 承認ID | レビューID |
|---|---|---|---|---|
| Weekly 2026-W34 | r1 `APPROVED` | `2026-12-28T07:11:44Z` | `publication-preview:2026-W34:08022e60254158e09f4a` | `review:2026-W34:publication:r1:cbeb81056d9d3044` |
| Special SP-efficient-llm-2026 | r1 `APPROVED` | `2026-12-28T07:08:49Z` | `publication-preview:SP-efficient-llm-2026:afd35e40cdf0afe3f881` | `review:SP-efficient-llm-2026:publication:r1:5747f17111bb2128` |

- 承認/スナップショット SHA-256: W34 `aa0040d4692484d51872b2f5ecd6a6fa7e8880031ee64f4889a17552b0fbaa05`、SP `29ccdea704f358aae4c53ec9294f8345094fa5d19827e6b44cd93948ba9f4edc`（各承認と不変スナップショットはバイト一致）。
- レビュー記録 SHA-256: W34 `92655ee58f1b10fda36ca756f338ccbd735b7423b2bf53c402862d133c122e95`、SP `2b2baf286b65915e94ef9da496b7fcada76860ea9f5382fb2d7065e423cbb56a`。
- レビュー済み State（承認前）: W34 `ed7782721e812730531ad2f08fb0acf9401ea7abb22a27035bf8f396d360205c`、SP `8bde1d6a3e7b92a6ca150f988142d28996e1201d20324bf8d83a46e6c544c439`。
- レビュー済み候補: W34 `24dd3b1a87141be987472e7b06c193216d8c2dfd9abde1fb6e1ed60f6010da2c`、SP `040d75a3271d26484d084e1378c8158056b6c28d7736bc9d540547685408c495`。
- レビュー済み PDF: W34 `ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b`（15ページ）、SP `347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93`（65ページ）。

## レビュー済みPDF（承認前から不変・本パック外）

本パックの11ファイルは承認記録のみで、PDF は含みません。レビューされた PDF は兄弟ディレクトリの不変な承認前表示パックにそのままあります。

- Weekly: [W34.pdf（15ページ）](../publication-preview-a7ed649f/W34.pdf)
- Special: [SP.pdf（65ページ）](../publication-preview-a7ed649f/SP.pdf)
- 承認前レビュー表示パック: [../publication-preview-a7ed649f/README.md](../publication-preview-a7ed649f/README.md)

## 承認結果 11ファイル（`snapshot/` 以下）

共通メモ（Human 発言の運用者による転記。スクリプトが代筆した承認ではない）:

- [publication-preview-approval-20261228.md](snapshot/review-data-retained/human-decisions/publication-preview-approval-20261228.md) — 1,096 B、`f24539d65a05572b20556b5de05ab741a6fc70be88a080092df3c91ad474ada6`（新規）

### Weekly 2026-W34（5ファイル: 状態1 + Gate 4）

- [production-state.json](snapshot/sources/2026-W34/production-state.json)（変更）— 6,328 B、`74841395f23295795e7feed2da738ed2be4a1b699e7f221aa4df23283d83a9f7`
- [review-index.json](snapshot/sources/2026-W34/gates/review-index.json)（変更）— 644 B、`f3158563256ce3564a5ec51a1ac8c67173bca6cbee73eea43b7b259050f4db3c`
- [publication-preview-approval.json](snapshot/sources/2026-W34/gates/publication-preview-approval.json)（新規）— 734 B、`aa0040d4692484d51872b2f5ecd6a6fa7e8880031ee64f4889a17552b0fbaa05`
- [publication-r1.json（レビュー記録）](snapshot/sources/2026-W34/gates/reviews/publication-r1.json)（新規）— 1,299 B、`92655ee58f1b10fda36ca756f338ccbd735b7423b2bf53c402862d133c122e95`
- [publication-r1.json（承認スナップショット）](snapshot/sources/2026-W34/gates/reviews/approvals/publication-r1.json)（新規）— 734 B、`aa0040d4692484d51872b2f5ecd6a6fa7e8880031ee64f4889a17552b0fbaa05`

### Special SP-efficient-llm-2026（5ファイル: 状態1 + Gate 4）

- [production-state.json](snapshot/sources/SP-efficient-llm-2026/production-state.json)（変更）— 6,523 B、`ebe5703863660e015972d28633ccb0756b2cc9b7451defa74ca6a4bbda8c8325`
- [review-index.json](snapshot/sources/SP-efficient-llm-2026/gates/review-index.json)（変更）— 683 B、`b18e4d4d53f5d054f16d6825dd1386b41af80a7e8be339a76e94401b10e7563a`
- [publication-preview-approval.json](snapshot/sources/SP-efficient-llm-2026/gates/publication-preview-approval.json)（新規）— 784 B、`29ccdea704f358aae4c53ec9294f8345094fa5d19827e6b44cd93948ba9f4edc`
- [publication-r1.json（レビュー記録）](snapshot/sources/SP-efficient-llm-2026/gates/reviews/publication-r1.json)（新規）— 1,375 B、`2b2baf286b65915e94ef9da496b7fcada76860ea9f5382fb2d7065e423cbb56a`
- [publication-r1.json（承認スナップショット）](snapshot/sources/SP-efficient-llm-2026/gates/reviews/approvals/publication-r1.json)（新規）— 784 B、`29ccdea704f358aae4c53ec9294f8345094fa5d19827e6b44cd93948ba9f4edc`

変更内容: State は 6 個のトップレベルキーのみ変更（`publication_preview` 承認、正規承認 provenance、チェックポイント passed、`next_action = stage:freeze`、`terminal_reason = null`、Architecture と履歴は不変）。review-index は既存の Architecture r1 行を保持したまま `PUBLICATION_PREVIEW` r1 `APPROVED` 行を1行追加（次の公開プレビュー版は r2）。承認 JSON とスナップショットはバイト一致です。

## 同一性の確認方法

- 取得元: `.rephase-1-editorial-runtime/preview-retention-20261227T193224Z/candidate-work`（隔離コピー）。ランタイムは編集していません。
- ハッシュ根拠: [independent-terminal-machine.json](../../notes/rephase-1-preview-approval-20261228/independent-terminal-machine.json) の `live_delta.files`（11件の bytes/SHA-256/mode/nlink）と [independent-terminal.md](../../notes/rephase-1-preview-approval-20261228/independent-terminal.md) のハッシュ表記。11件すべてで取得元・コピー・両ハッシュ根拠が一致し、元ファイルもすべて一致しました。
- レビュー済みPDF（W34/SP）は human-decision 表および machine 記録の SHA-256 とバイト一致を確認（不変）。
- 独立最終検証の判定は `INDEPENDENT_APPROVAL_VERIFICATION_PASS`（240 assertions passed / 0 failed）。
- 本作業は Git コマンド（status/readback を含む）一切なし、runtime 編集なし、network なし、project import なし、subagent なし。serial `nice -n 10`、`RLIMIT_AS` 4 GiB、Python stdlib `-B` のみ。`apply_patch` は利用不可のため write 系フォールバックを使用（開示）。

## 主な入口

- [manifest.json](manifest.json)（11ファイルの対応表・ハッシュ・検証記録）
- [独立最終検証](../../notes/rephase-1-preview-approval-20261228/independent-terminal.md) / [machine](../../notes/rephase-1-preview-approval-20261228/independent-terminal-machine.json)
- [Human decision（転記メモ）](../../notes/rephase-1-preview-approval-20261228/human-decision.md)
- [Astra resolution](../../notes/rephase-1-preview-approval-20261228/astra-resolution.md) / [dispatch](../../notes/rephase-1-preview-approval-20261228/astra-dispatch.md)
- [実行証拠 (run-evidence.json)](../../notes/rephase-1-preview-approval-20261228/execution/run-approval-r1/run-evidence.json)
- [承認前レビュー表示（不変）](../publication-preview-a7ed649f/README.md)
- [承認前 pending 記録](../../notes/rephase-1-preview-retention-20261228/astra-closeout-resolution.md)

## 制限

- 独立検証は読み取り専用の文書・バイト・時刻検証であり、PDF の新しい意味/視覚レビューや新しい Human 同意ではありません。チャット発言には正確なタイムスタンプがないため、記録時刻は実際の UTC 記録時刻です。
- 履歴は `774dd39a…` で部分的/浅いままです。off-host バックアップや完全な履歴の主張はしません。
- Freeze 以降（凍結、Release、公開）は未実行・未承認です。
