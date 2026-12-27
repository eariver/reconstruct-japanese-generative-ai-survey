# 出版候補ディスプレイ — W34 / SP（2026-12-27 Human Commit Point）

**状態: 両ルート `RELEASE_CANDIDATE` / `next_action = PUBLICATION_PREVIEW` / `terminal_reason = HUMAN_GATE_REACHED`。** Architecture approval は active/unchanged、Publication Preview は pending（provenance `null`）。本パックは active `candidate-work` の byte-exact 表示（PDF・候補・終端検証記録）であり、正式なPreview提示・Preview承認・Human approval・出版判断ではありません。**正式なPreview提示の前に、両Profile branch（`weekly/2026-W34-v2-work`、`special/efficient-llm-2026-work`）への durable retained review snapshot が必要で、本パックはそれを代行せず、Gitコマンドも実行していません。** [§9](../../notes/rephase-1-publication-candidate-20261227/astra-advance.md) / [§10](../../notes/rephase-1-publication-candidate-20261227/astra-advance-correction.md) / [§11](../../notes/rephase-1-publication-candidate-20261227/astra-advance-order.md) / [独立終端レビュー](../../notes/rephase-1-publication-candidate-20261227/independent-terminal.md) / [machine](../../notes/rephase-1-publication-candidate-20261227/independent-terminal-machine.json)

## 収録PDF（byte-exact）

- [W34.pdf](W34.pdf) — 380,581 B / 15ページ / ファイルSHA256 `ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b`
- [SP.pdf](SP.pdf) — 748,333 B / 65ページ / ファイルSHA256 `347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93`

active candidate-work の `surveys/weekly/2026-W34/main.pdf` / `surveys/special/efficient-llm-2026/main.pdf` の完全コピー。Candidate の `pdf.sha256`、独立終端 machine、既存 [validated-draft-20261227](../validated-draft-20261227/README.md) の PDF pin と一致します。

## 検証記録スナップショット（10ファイル、`snapshot/<元相対パス>`）

| 区分 | W34 | SP |
|---|---|---|
| 終端 State | [production-state.json](snapshot/sources/2026-W34/production-state.json) | [production-state.json](snapshot/sources/SP-efficient-llm-2026/production-state.json) |
| publication-candidate-v2.json | [Candidate](snapshot/sources/2026-W34/publication/v2/publication-candidate-v2.json) | [Candidate](snapshot/sources/SP-efficient-llm-2026/publication/v2/publication-candidate-v2.json) |
| VALIDATED_DRAFT.json | [checkpoint](snapshot/sources/2026-W34/orchestration/v2/checkpoints/VALIDATED_DRAFT.json) | [checkpoint](snapshot/sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/VALIDATED_DRAFT.json) |
| stage report（actual） | [stage-validation-weekly-validation-04-W34.json](snapshot/sources/2026-W34/orchestration/v2/stage-validation/stage-validation-weekly-validation-04-W34.json) | [stage-validation-publication-candidate-SP.json](snapshot/sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-publication-candidate-SP.json) |
| stage review input | [publication-candidate-advance-stage-W34.json](snapshot/sources/2026-W34/orchestration/v2/stage-reviews/publication-candidate-advance-stage-W34.json) | [publication-candidate-advance-stage-SP.json](snapshot/sources/SP-efficient-llm-2026/orchestration/v2/stage-reviews/publication-candidate-advance-stage-SP.json) |

| pin（ファイルSHA256 / bytes） | W34 | SP |
|---|---|---|
| 終端 State | `ed7782721e812730531ad2f08fb0acf9401ea7abb22a27035bf8f396d360205c` / 6,031 B | `8bde1d6a3e7b92a6ca150f988142d28996e1201d20324bf8d83a46e6c544c439` / 6,200 B |
| publication-candidate-v2.json（file） | `24dd3b1a87141be987472e7b06c193216d8c2dfd9abde1fb6e1ed60f6010da2c` / 1,506 B | `040d75a3271d26484d084e1378c8158056b6c28d7736bc9d540547685408c495` / 1,596 B |
| VALIDATED_DRAFT.json | `433c921fd7e6a8d5c76adf6893e1bcde1db287ee6fb1381cf90a199c5501311f` / 2,631 B | `b9fc61cf8cfaf7e5ba5c9e2ca4e6988388d6cebc1d9fcb0b53554300bb7df10f` / 2,711 B |
| stage report | `4d32b1205c696560de3bf9fcb651056a3d8c8585bef0ea2d112f74994878b585` / 1,466 B | `3a51ba8d64d531d1f99c501a0487492292a66864888e4398346d242db72cbbdd` / 1,518 B |
| stage review input | `e6bec9e2ddc01bab0eb98dd6a1d1700493ef1bf248df9202881b60e67b18d7b3` / 983 B | `4bd921bc19c2e5cadfb20298764167b46325db1b810c18536afab1fdf28d2ab4` / 1,023 B |

## ファイルSHA256と内部digestの区別

- **ファイルSHA256**: ファイル生バイトのSHA256（PDF/JSONの同一性確認用）。
- **内部digest（Candidate `candidate_sha256`）**: `candidate_sha256` を除くbase objectのcanonical JSON（UTF-8 / `sort_keys` / separators `,` `:`）のSHA256。独立終端 machine どおり再計算一致し、ファイルSHA256とは別値です。
  - W34: file SHA `24dd3b1a…` / internal `a7e56cf09b14712328849819d6c1501592ec761207b64a81e601f07c013016a9`
  - SP: file SHA `040d75a3…` / internal `7310162545df8720013ba49733b163d9ad63cb3d17a34799034fbddb6f401afd`
- 既存の reader / review / Gate / receipt の self-digest もファイルSHAではなく内部digestで、[既存 validated-draft 表示](../validated-draft-20261227/README.md)の検証済みpinをそのまま参照しています。

## 検証

- 12ペイロード（PDF 2 + snapshot 10）を candidate-work から byte-exact copyし、readback一致。独立終端 [machine](../../notes/rephase-1-publication-candidate-20261227/independent-terminal-machine.json) の State / Candidate / VALIDATED_DRAFT checkpoint / stage report / review input / PDF pins と一致します。
- [既存 validated-draft manifest](../validated-draft-20261227/manifest.json) の不変な source/reader/review refs 6件/route（reader manuscript、`main.tex`、PDF、quality bundle、semantic review、visual review）、PDF、`DRAFT_COMPLETE.json` validation provenance と一致。既存 pack・README・manifest は未変更です。
- Candidate → checkpoint（artifactは `publication-candidate` 1件のみ）→ stage report → review input のpath/SHA、pre-advance State hash、終端 State の履歴append・`RELEASE_CANDIDATE`、`validation` provenance保持、Preview pending/provenance nullを確認。Candidate内部digest再計算一致。

## 条件・限界

- 表示専用です（2 PDF + 10 snapshot + README/manifest = 14ファイル）。formal Gate、Preview提示/承認、Human decision、durable retention、freeze/release/publication、Git履歴監査、意味・編集・視覚再レビューではありません。
- 作業条件: Gitコマンド（status/readback含む）・project import/runner rerun・network・subagent・runtime編集なし。serial `nice -n 10`、4 GiB上限、`python3 -B`。点計測であり連続無ドリフト/globalCASは主張しません。
- 詳細・全pin・出典は [manifest.json](manifest.json) と [独立終端レビュー](../../notes/rephase-1-publication-candidate-20261227/independent-terminal.md)、[既存 validated-draft 表示](../validated-draft-20261227/README.md)、[reader-layout 表示](../reader-layout-20261226/README.md) を参照してください。
