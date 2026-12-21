# Verification summary — outputs/draft-complete-4daf304f

- Result: **PASS**
- Pack: `outputs/draft-complete-4daf304f`
- Links: [README.md](README.md) / [W34.md](W34.md) / [SP.md](SP.md) / [manifest.json](manifest.json) / [verification.json](verification.json)
- tool HEAD: `4daf304f6e5f9682b4cb1724c3be313bc3202336`（parent `004269fbf09510942c0c510ed467c3af1b6651d8`）。**tool HEADでありデータcommitではない。GitHub SHAは主張しない。**

## Snapshot 44ファイル

- 44/44ファイル: `9378794` bytes。カテゴリ内訳: 承認済み入力 2、draft/v2 34、端末State 2、checkpoint 2、stage-validation 2、stage-review 2。
- 元ワークスペースとbyte完全一致: True、mode一致: True、余分なsnapshotファイルなし: True、全44 JSON parse成功: True。
- manifest照合: 44 entry（`manifest.json` sha256 `a7d45a3acd4adc622cecb6b3453b46b507e0e1bf61cd8ce0b2dc5c3c6d0552fc`、20312 bytes）。

## 保存済み最終 SP post-inventory 突合

- `notes/rephase-1-draft-basis-scaling-repair-20261206/stage-advance-preparation-20261220T163700Z/raw-advance-SP/post-inventory.json`: 3246789 bytes、sha256 `619648ea08a5b34bf6944f5a8a2cba01f8ccdde2f45900650a8ad70d50f26a16`、12354 entries、canonical sha256 `d3be9564db2e4303590d7db957621930772446d438b9964c5c9be897a16f2dec`（observation/advance-result記録値と一致: True）。
- 44/44 path存在: True、44/44 sha256一致: True、44/44 phys mode一致: True。
- chain: W34 post-inventory（3246586 bytes / 12353 entries / `8b8e8cc36997b5ecd3216e774f43c972a3c192c30d11ed89cac60775f37d6115`）は SP pre-inventory とbyte一致: True（canonical `f709e5a848462846813ab9e9e45de50116b31e9502e31f1ec28369df41eca338`）。

## Report / CP / State / Review pins

| issue | stage-validation report | ARCHITECTURE_ESTABLISHED checkpoint | production-state | stage-review |
| --- | --- | --- | --- | --- |
| 2026-W34 | 4212 bytes `c786e0bd67258fe8caa2c34263b021adc98faebfeadb23797a8ffd598fba5b6c` | 6784 bytes `a7c9b63170e97226b02206e97f264f6e46c718cbdf3c37a7c9ab22f5c5d85d04` | 5467 bytes `9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab` | 2345 bytes `59d3a62f539aa7627016d0334c0d128cfdbf4c8c023ac628146583d288d71230` |
| SP-efficient-llm-2026 | 6183 bytes `84170327a205d84dde5a928a07d3ad60a63e710bbf86530ab2d57417cbe2e9ab` | 8859 bytes `90f10ffab9843d4c8f970ee2f5586282bb34cfaef96ea141c53b37ff1844961c` | 5623 bytes `6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed` | 2476 bytes `337dc575a741a94811ef9b1423dc1f812148949b7d0840a35b773be4a24264e3` |

- 両issue terminal State: `DRAFT_COMPLETE` / `draft=passed` / next `stage:reader-publication-validation` / `architecture_review=approved` / `publication_preview=pending` / history last `4daf304f...`（plan・observation・snapshot一致）。
- W34 pre-inventory count 12352 → post 12353; SP pre 12353 → post 12354（plan expected_post_countと一致）。

## テキスト parity（無編集）

- 2026-W34（W34.md）: packages 5、headline 5、deck 5、authored blocks 46、CLAIM_BOUNDARY 5、synthesis texts 7、parity total 68、exact byte matches 68。
- SP-efficient-llm-2026（SP.md）: packages 9、headline 9、deck 9、authored blocks 61、CLAIM_BOUNDARY 9、synthesis texts 4、parity total 92、exact byte matches 92。
- 合計 160 parity texts（authored blocks 107 + CLAIM_BOUNDARY 14 を含む）。keys順序・一意性: 全viewでtrue。CLAIM_BOUNDARYは14件すべて折りたたみ `<details>` 内（details 14）、本文系テキストはdetails外。
- 元JSON文字列とのbyte完全一致を、生成ファイル内の隠しparityマーカーを解析して確認。編集・正規化・言い換えはしていない。

## 表示・検証ファイル

- `README.md`: 11787 bytes、sha256 `844a6053cdd3b98397fa42ec3a1b10a27b309b14b6b9881c8063dc8addc9a1ad`（入力と完了時Stateのラベル訂正後の値）
- `W34.md`: 60669 bytes、sha256 `14e30287fa233a3861f3810f3c60e651102cf04192e4e615ac704750eebb0920`
- `SP.md`: 69062 bytes、sha256 `924500898daeb843d2685312f33e0a833d50d639422382ee84add38b1fc17322`
- `manifest.json`: 20312 bytes、sha256 `a7d45a3acd4adc622cecb6b3453b46b507e0e1bf61cd8ce0b2dc5c3c6d0552fc`
- `verification.md`: 本ファイル（hashは `verification.json` の `pack_files.verification.md` に記録）。
- `verification.json`: 機械可読の詳細検証（`verification.md` と `verification.json` 以外の表示ファイルhash、snapshot/pin/parity詳細を含む）。

## 方法・制限

- 生成・検証は `/tmp/opencode/draft_complete_4daf304f_build.py`（stdlibのみ）で実施。project import、Git、network、runtime/test再実行、subagentなし。apply_patchは利用不可のためwrite toolでscratch script作成、新規packはexclusive writeで作成した。
- 本パックは表示専用であり、完全なGitバックアップ・全権威バンドル・出版/品質/読者評価ではない。
