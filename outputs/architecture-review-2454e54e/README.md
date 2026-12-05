# Architectureレビュー表示用エクスポート — 2454e54e（Remote閲覧用）

Human要請（Remoteで確認するためMain反映）による輸送パック。新しい意味判断・承認ではない。旧local bareのみでRemote不可だった選択バイトを通常追跡パスに複写した。

- レビュー対象 snapshot: `2454e54e82d438d1398c863bfd9dd6e7bccd134a`
- Snapshot tree: `a5483f43f7fcab28a983e83ccb703623bdcea4e3`
- 親 source epoch: `deaa75b0e10189334eb30583b5fcc3878ff3b701`
- 由来: isolated rehearsal bare `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/review-origin.git`（on-diskのみ、off-host backupではない）
- Branch: `weekly/2026-W34-v2-work`、`special/efficient-llm-2026-work`（両方同一snapshot）
- **注意: `2454` はこのreconstructリポジトリのGitHubコミットではない。`github/blob/2454`リンクは作らない。** 現行reconstruct公開コミットとは別物。将来のtransport/request/承認commitとも別。
- 状態: 両版 `ARCHITECTURE_ESTABLISHED`、Human gate pending/null、provenance nullのまま。承認・改訂・State変更・Draft/PDF/R4/Productionなし。source/dossierバイト不変。
- 範囲: **選択表示 75ファイル / 19910063 bytes**。完全な権威バンドル・フルsnapshot Gitバックアップ（12347件）・全Raw/HTML corpusではない。復元可能な完全bundleとしない。
- 旧docs内の相対パスはsource-originalのまま。閲覧パスは本README＋`export-manifest.json`の対応表を使う。
- 大きいJSON（例: `omission-inventory`約11.7MB）はGitHub Raw/downloadで開く。10MB超のinline描画は主張しない。

## 主入口（まずここ）

- 現行dossier（本パック内 exact copy）: [architecture-human-review-dossier-ja.md](snapshot/review-data-retained/notes/rephase-1-architecture-human-review-readiness-20261203/architecture-human-review-dossier-ja.md)
- 訂正authority: [durable-review-authority-resolution.md](snapshot/review-data-retained/notes/rephase-1-architecture-human-review-readiness-20261203/durable-review-authority-resolution.md)
- 既存main提示文（本パック外、追跡済み）: [architecture-review-presentation-ja.md](../../notes/rephase-1-architecture-review-surface-20261203/architecture-review-presentation-ja.md)
- 独立最終review＋FINAL-BINDING（本パック外、追跡済み）: [independent-final-surface-review.md](../../notes/rephase-1-architecture-review-surface-20261203/independent-final-surface-review-20261204T135124Z/independent-final-surface-review.md)
- 制御assessment: [rephase-1-architecture-review-surface-assessment.md](../rephase-1-architecture-review-surface-assessment.md)
- 根拠closeout: [astra-closeout-resolution.md](../../notes/rephase-1-architecture-review-surface-20261203/astra-closeout-resolution.md)
- 検証証拠: [export-manifest.json](export-manifest.json)、[verification-report.md](verification-report.md)、[verification-report-machine.json](verification-report-machine.json)、[独立コピー照合](independent-export-check.md)

## 版別 直接リンク（本パック内）

Core 8 Gateは★。State/Profileはpending確認用。Matrix/Selectionは製品表示。Input/Auditは対話入力。

### 2026-W34

| 用途 | ファイル |
|---|---|
| State | [production-state.json](snapshot/sources/2026-W34/production-state.json) ★ |
| Profile | [production-profile.json](snapshot/sources/2026-W34/production-profile.json) |
| Architecture | [architecture-v2.json](snapshot/sources/2026-W34/architecture-v2.json) ★ |
| Summary | [architecture-review-summary-v2.json](snapshot/sources/2026-W34/architecture-review-summary-v2.json) ★ |
| Attention | [architecture-review-attention-v2.json](snapshot/sources/2026-W34/architecture-review-attention-v2.json) ★ |
| Selection | [candidate-selection-v2.json](snapshot/sources/2026-W34/candidate-selection-v2.json) |
| Matrix | [candidate-matrix-v2.json](snapshot/sources/2026-W34/candidate-matrix-v2.json) |
| Input | [selection-architecture-input.json](snapshot/sources/2026-W34/orchestration/v2/interactive/selection-architecture-input.json) |
| Audit | [selection-architecture-audit.json](snapshot/sources/2026-W34/orchestration/v2/interactive/selection-architecture-audit.json) |

### SP-efficient-llm-2026

| 用途 | ファイル |
|---|---|
| State | [production-state.json](snapshot/sources/SP-efficient-llm-2026/production-state.json) ★ |
| Profile | [production-profile.json](snapshot/sources/SP-efficient-llm-2026/production-profile.json) |
| Architecture | [architecture-v2.json](snapshot/sources/SP-efficient-llm-2026/architecture-v2.json) ★ |
| Summary | [architecture-review-summary-v2.json](snapshot/sources/SP-efficient-llm-2026/architecture-review-summary-v2.json) ★ |
| Attention | [architecture-review-attention-v2.json](snapshot/sources/SP-efficient-llm-2026/architecture-review-attention-v2.json) ★ |
| Selection | [candidate-selection-v2.json](snapshot/sources/SP-efficient-llm-2026/candidate-selection-v2.json) |
| Matrix | [candidate-matrix-v2.json](snapshot/sources/SP-efficient-llm-2026/candidate-matrix-v2.json) |
| Input | [selection-architecture-input.json](snapshot/sources/SP-efficient-llm-2026/orchestration/v2/interactive/selection-architecture-input.json) |
| Audit | [selection-architecture-audit.json](snapshot/sources/SP-efficient-llm-2026/orchestration/v2/interactive/selection-architecture-audit.json) |

## 研究4記録＋CP＋検証報告（本パック内）

Stateのevidence/materiality/completeness tripletは同一path/hash（activeのみ、旧inactive代替なし）。

W34 active record: `sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/checkpoint/record.json`

- [record.json](snapshot/sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/checkpoint/record.json)
- [evidence-accepted.json](snapshot/sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/candidate/evidence-runs/2410e661f0e36c01354b4a395aa6bf1286affcb61f5c6b3cc949c08a0aaebbc8/evidence-accepted.json)
- [edition-views-accepted.json](snapshot/sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/candidate/views-runs/ad9eee7f863eb41145f4cd3ecc8874ec5a84a29fa670284e7fbd8570a739120f/edition-views-accepted.json)
- [materiality-ledger.json](snapshot/sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/candidate/materiality-ledger.json)
- [profile-completeness.json](snapshot/sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/candidate/profile-completeness.json)
- [EVIDENCE_REVIEWED.json](snapshot/sources/2026-W34/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json)
- [SELECTION_COMPLETE.json](snapshot/sources/2026-W34/orchestration/v2/checkpoints/SELECTION_COMPLETE.json)
- [stage-validation selection-r1](snapshot/sources/2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json)
- [stage-validation architecture-r1](snapshot/sources/2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-architecture-r1.json)
- [stage-review selection-r2](snapshot/sources/2026-W34/orchestration/v2/stage-reviews/stage-validation-scaling-selection-r2.json)
- [stage-review architecture-r1](snapshot/sources/2026-W34/orchestration/v2/stage-reviews/stage-validation-scaling-architecture-r1.json)

SP active record: `sources/SP-efficient-llm-2026/research/v2/acceptance-revisions/sp-repaired-20261112-r2/checkpoint/record.json`

- [record.json](snapshot/sources/SP-efficient-llm-2026/research/v2/acceptance-revisions/sp-repaired-20261112-r2/checkpoint/record.json)
- [evidence-accepted.json](snapshot/sources/SP-efficient-llm-2026/research/v2/acceptance-revisions/sp-repaired-20261112-r2/candidate/evidence-runs/dddee8c75d0247d21266adefde1c9e14c6043c90b9aaaaffba1f674ce3db7249/evidence-accepted.json)
- [edition-views-accepted.json](snapshot/sources/SP-efficient-llm-2026/research/v2/acceptance-revisions/sp-repaired-20261112-r2/candidate/views-runs/e307d78f6a34fc7a708821b3d62ad83db8e52ac716c5411c6383dd6f69aab038/edition-views-accepted.json)
- [materiality-ledger.json](snapshot/sources/SP-efficient-llm-2026/research/v2/acceptance-revisions/sp-repaired-20261112-r2/candidate/materiality-ledger.json)
- [profile-completeness.json](snapshot/sources/SP-efficient-llm-2026/research/v2/acceptance-revisions/sp-repaired-20261112-r2/candidate/profile-completeness.json)
- [EVIDENCE_REVIEWED.json](snapshot/sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json)
- [SELECTION_COMPLETE.json](snapshot/sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/SELECTION_COMPLETE.json)
- [stage-validation selection-r1](snapshot/sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json)
- [stage-validation architecture-r1](snapshot/sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-architecture-r1.json)
- [stage-review selection-r2](snapshot/sources/SP-efficient-llm-2026/orchestration/v2/stage-reviews/stage-validation-scaling-selection-r2.json)
- [stage-review architecture-r1](snapshot/sources/SP-efficient-llm-2026/orchestration/v2/stage-reviews/stage-validation-scaling-architecture-r1.json)

## 範囲・制限

- 35 retained（28 exact＋mapping/inventory/readme＋4 scope）はbyte不変。30921 omissionsは別途許可記録のみ輸送。
- 製品14（版別7×2）、CP 4、検証報告4、stage-review 4、PREARCH record 2＋研究4×2を含む計75。
- 全主張は実データのみ。新規編集判断なし。Human判断待ち。承認は求めない。
- Rootがroot READMEリンク＋commit/pushを扱う。本パック作成者はcommit/pushしない。

Tool: `apply_patch`優先も利用不可のためwrite/edit＋stdlib fresh read-only Git subprocess＋新規packのみexclusive writesで作成（fallback開示）。旧runner不実行、subagentsなし。
