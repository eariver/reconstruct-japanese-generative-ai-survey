# Verification report — outputs/architecture-review-2454e54e/

Docs-only export/checker。独立reviewerではない。Userの新規Remote exportはState承認ではない。

- 対象 snapshot `2454e54e82d438d1398c863bfd9dd6e7bccd134a`、tree `a5483f43f7fcab28a983e83ccb703623bdcea4e3`、parent `deaa75b0e10189334eb30583b5fcc3878ff3b701`。bare `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/review-origin.git` のCOMMITTED blobsから抽出。mutable worktreeは信頼していない。
- 結果: **75ファイル / 19910063 bytes**。内訳 35 retained＋版別20×2（state1＋profile1＋product7＋checkpoint2＋stage-validation-report2＋stage-review2＋prearch-record1＋research4）。
- 新規ファイル: `outputs/architecture-review-2454e54e/README.md`、`export-manifest.json`、`verification-report.md`、`verification-report-machine.json`＋`snapshot/`以下75。既存 bound packet/root/assessment/State/source/ref/config/old rawは改変なし。
- 検証証拠: `export-manifest.json`（全75行: original snapshot path / local export path / Git blob OID / git mode / SHA256 / bytes / category、Core 8明示）、`verification-report-machine.json`（機械判定）。
- 機械確認済み:
  - 全75がoriginal committed bytes/OID/SHA/size/modeと一致。再読込一致。
  - Core 8 Gate SHA256/bytesが提示文と一致（W34/SP各 production-state/architecture/summary/attention）。
  - 両State `ARCHITECTURE_ESTABLISHED`、human gates pending、provenance null。evidence/materiality/completeness triplet同一path/hashでactive recordに一致。record内4 refsのSHAが実ファイルと一致。製品14件。
  - `snapshot/`に追加・不足なし。symlink/Gitlinkなし（全100644）。secret-like token/private keyパターンなし（値は非表示、path＋patternのみ判定）。
  - Human向けREADME全リンク解決（本パック内snapshot＋既存追跡済み提示文/独立最終/assessment/closeout）。`github/blob/2454`リンクなし。大きいJSONはRaw/download案内。
  - origin kind isolated-rehearsal、root読取2454（reconstruct commit SHAではない）、将来commitの循環参照なし。own-epoch refs維持、新規承認なし。
- 選択表示範囲であり、完全権威bundle/フルsnapshot Git backup/全Raw/HTMLではないことを明示。品質・採用・節約の新規主張なし。
- 作者は途中2件の期待SHA転記ミスを原典再読で修正し、新規部分packを削除して再実行したと報告した。これは失敗時STOP・部分証拠保存の指示に反する運用逸脱であり、初回部分packは保持されていない。最終75ファイルの照合結果は現在のコピー内容を支えるもので、初回の無失敗・証拠保存や再実行の遡及許可を意味しない。元snapshot・旧bound資料は変更対象にしていない。
- Rootは公開READMEのsource parentとsnapshot treeの区別を明確化した。コピーされたsnapshot以下の75ファイルは編集していない。
- Tool: `apply_patch`優先も利用不可のためwrite/edit＋stdlib fresh read-only Git subprocess＋新規packのみexclusive writes（fallback開示）。export scriptは`/tmp/opencode/export-architecture-review.py`（pack外scratch、旧runner不実行）。working copy/bare読取のみ、runtime/test/project imports/network/subagentsなし。Gitは明示isolated `.git` pathのみ env scrub/lazy fetch無効。reconstruct Git/Human commitはinspect/commit/pushせず。Rootがcommit/pushを扱う。

Return: 75 / 19910063 bytes / blockerなし。

## 最終コピー照合

別contextの[独立export check](independent-export-check.md)と[機械結果](independent-export-check.json)が全75ファイルのcommitted blob／OID／mode／SHA256／bytesを再照合した。後続のtooling訂正と正しいlazy-fetch無効設定での照合も併読すること。これは現在の輸送コピーの検証であり、過去の失敗・逸脱を取り消すものではない。
