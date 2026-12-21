# W34 Draft独立実質レビュー r1 — writer前、 stage検証・Human承認ではない

対象: `notes/rephase-1-drafting-synthesis-20261206/w34-draft-input-proposal-r1.json`
 readable: `w34-draft-readable-r1.md`（機械的派生、原文無改変）
承認基盤: `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work` HEAD 004269 / 両State ARCH承認済 Preview保留 / next drafting-synthesis
方法: compact入力JSON全5包32block（見出し5+本文27）・deck5・synthesisを、ACTIVE typed PREARCH 4 refs経由の45証拠カードclaim/limitationと機械対照。inactive root canonical不採用。Git書込・project import・validator・writer・advance・State・source・network・新規Raw取得・subagents・reconstruct Gitなし。原文日本語の事実・数値・日付・帰属・条件・参照と比較対照の公平性を重点に確認。countsからの品質認証はしない。

## 判定

**CHANGES_REQUIRED（scoped、writer投入不可）**

事実骨格・帰属分離・日付精度・HOLD/MLflow/CoSnitch/Rayの扱いは概ね source-grounded で、45/45 package-local exact-once・10要件の実質対応は確認できる。ただし下記必須の数値・訳語・断定表現がwriter verbatim継承で読者文になるため、source-groundedなprose修正のみで是正して再確認が必要。新規取得は不要。

## 実読範囲

- 新規body読: 28 core（State/arch/matrix/selection/summary/attention/gates/record/evidence/views/ledger/completeness/scripts/schemas/prompts/config）+ 45 cards body（evidence-accepted経由、224433B相当）をACTIVE recordで確認。inactive `materiality-ledger-v2.json` / `profile-completeness-v2.json`不使用。
- 再利用（body再読なし）: 旧75表示・新11承認表示・source776/delivery145・SP130・full409・Raw。hash-title走査をbody読としない。
- 著者28core+45cards読・新旧区分は読 scope JSONと一致。欠番・占有slotなし（13/13 ABSENT）は維持。

## 入力envelope・参照整合（機械）

- envelopeは `schema_version/issue_id/draft_version/runner/packages/synthesis` のみ。各packageは `package_id/headline/deck/deck_discovery_ids/blocks` のみ。余分なstatus/PASS・合成review・受理ファイルなし。
- HEADING 5は全て `NONE + []`。事実27は `CLAIMS_AND_LIMITATIONS`、限定強調3（p3-scope/p4-caution/p5-note）は `LIMITATIONS`。deckは `deck_ref_mode`欠でrunner既定 `CLAIMS` に落ち、全deck DID（P1 3/P2 3/P3 2/P4 3/P5 2）にclaimあり空解決なし。
- IDは全てpackage-local。P1 12/P2 13/P3 8/P4 8/P5 4 =45で、Architecture配置の期待DID集合と差分なし（missing/extra 0）。PRIMARY 24はPRIMARY役割、SUPPORTING 21（6 VERIFIED+15 PARTIAL）はSUPPORTING役割で、PARTIALの昇格なし。
- block種別は HEADING/PARAGRAPH/BULLET_LIST/TABLE/NOTEのみ。writer自動付加 `<package>-boundaries` と重複なし。TABLE/BULLET_LISTは単一text pipe/中点形式でschema上許容、構造parseはしない（runtimeなし）。

## 必須修正（writer前、proseのみ）

R1 日米料金の誤読 — p1-core-price / p1-compare
- 現文: 「日米2ドル・6ドルの同一料金」「2／6ドル」
- 典拠 `w34-event-c023` claim-2: “identical $2/$6 pricing” は入力2ドル・出力6ドル（100万tokenあたり）の意味で、日米 geography の同一性ではない。claim-1の500K・4労力と対応。
- 修正: 「入力2ドル・出力6ドル（100万tokenあたり）」に統一し「日米」を削除。TABLEも「2／6ドル」→「入力2／出力6ドル」。

R2 中国語訳語の混入 — verbatim継承で読者文になるため一括置換
- `架构主張`（p1-compare）→「アーキテクチャ上の主張」。典拠 `w34-event-c030` limitation-1 “architectural claims without workload measurements”。
- `模型`（p1-core-price/p1-migration表記含む/p1-surfaces/p1-compare表/p2-paper-robust/p4-terms年少模型/p5-deal/p5-creative 4模型）→「モデル」。典拠は model。
- `鏡面`（p1-core-price/p1-compare）→「ミラー写し」。典拠 `w34-event-c017` limitation-2 “mirror … not as W34 authority”。本文既存「写し」と統一。
- `検証済みは…`（p1-migration）→「典拠として確定できるのはGemini API側8月17日…」等。典拠 `w34-event-c018` lim-1/2はVertex 6月30日未確定・UTC時刻不特定。VERIFIEDは証拠検証状態で独立性能証明ではない。
- その他読者文として必須: `沙箱`→サンドボックス、`符号`（符号外/符号agent/符号化模型/符号渠道/符号注入）→コード（Rayは「コード注入」）、`截図`→スクリーンショット、`机上`→Mac上/デスクトップ、`渠道`→チャネル、`市集統治`→マーケットプレース統治、`截取評価`→傍受/インターセプト評価、`網隔離`→ネットワーク隔離、`社区報告`→コミュニティ報告、`載載`→掲載、`vigor合致`→エネルギーへの一致、`entry bounded`→取得範囲内、`束を担い`→中心を担い。いずれも意味変更なしの訳語修正で新規典拠不要。

R3 比較の単位明示 — p1-compare / p5-compare
- Pika「9・20・10・2倍」は典拠 `w34-event-c020` lim-1の非正規単位の同社報告。現文は「非正規単位の同社報告で未検証」と正しく留めるが、TABLEは倍率のみで単位非正規が落ちる。TABLE行に「（単位非正規）」を付す等、本文既存限定の繰返しに留める。

いずれも既存45内の言換えで、新規Raw・追加DID・包外参照は要しない。

## 非ブロッカー所見

- TABLE/BULLET_LISTが単行pipe/中点 textで高密度（特にp1-compare/p2-compare）。事実誤りではなく、Draftレビューでは許容。将来PDFレイアウトで折返し・表組の可読性は別途判断。DraftレビューとPDFレイアウトを混同しない。
- writer自動97境界block（P1 29/P2 24/P3 16/P4 18/P5 10を `/ `結合）はSOURCEとしてのみ注記。P1 29件結合は単一段落で読難いが、writer仕様固定のため今回のprose修正対象にしない。`must_cover_coverage`自動全block割付・`EXPLICITLY_STATED`自動付与を実質カバレッジ証明としない（実質mapは別途本レビューで確認）。
- 15target/16maxは未render。P1 3/P2 4/P3 2/P4 3/P5 2+研究Notes 1の配分理由は妥当で、文字数quotaやpage実証はない。EXTREME COMPRESSION・メタデータ埋めの旧失敗はなし。対比TABLE・p5-mixのDID再利用は冗長ではなく用途・条件対照で実用性あり。
- 細部: `upto動的価格`は典拠の `'upto'` 引用で許容（上限付きと読めるよう初出で補足が望ましいが必須としない）、`overhead 2割`→オーバーヘッド表記統一は任意、`consumerのみ`等は現状許容。

## 要件・境界の実質評価

- 10要件はblock本文で実質対応（auto割付に依存しない）: P1 R1→core/migration/surfaces/compare、R2→buyer-note+core限定、P2 R1→pay/build/govern/run/compare、R2→2紙NOTE+compare限定、P3 R1→core/snap/scope/compare、R2→snap/tools/scope、P4 R1→terms/frontier/compare/caution、R2→safety+caution、P5 R1→deal/creative/compare/mix、R2→note/mix限定。24 PRIMARYは核配置、21 SUPPORTINGは背景・限定付き配置でDID添付のみに終わらない。
- 97境界は本文で主要限定を明示し、残りはwriter自動境界に委ねる構成を明示。auto EXPLICITを根拠にしない点は著者coverageと一致。
- 比較の公平性: 価格・配布・機構の対照で性能順位付けなし。FinanceBench/OfficeQA Pro・task適応29-40%/4.5倍/4.6倍/35.2%/5/10/28GB/32倍・6.7pt/6/16・37.28→45.95等は全て著者報告・vendor-stated・独立再現なしと明示し、配備・測定済み効果に格上げしない。臨床内部語の断定・Source as Proofなし。
- Root承認事項遵守: HOLD 3（19534/21095/18591）不使用、MLflow・KEV8外不持込、CoSnitchは研究者帰属（MSRC 2717B殻のみ・vendor引用なし）、RayはdateAdded 08-17/期限08-20/BOD対応の載録確認に留め追加日を発生日としない。透かし頑健性・保持・ detector 等は独立試験なしと明示。

## 次の最小修正

1. 上記R1–R3のprose置換のみを新規版proposalとして保存（既存r1不改変、版増）。新規DID・envelope変更・再取得なし。
2. rootが本レビューと差分を確認後、通常writer/report/advanceへ別途dispatch。本レビューはwriter実行・承認ではない。
3. 将来PDF時にTABLE pipe・自動境界長文の組版のみ検討。今回のgeneric repairはしない。

## 証跡・制限

- 本レビューはdocs-onlyで、project import/実行・検証・State・Git書込なし。数値・日付・帰属は機械対照で確認し、全文SHAの手写し inventory は作らない。
- Tool: `apply_patch` 不可のため `write` で新規2件のみ作成（readableは機械派生原文無改変）。scratchは `/tmp/opencode` のみ。
- 未読残: ~293 hash-only・720 overflow・lifecycle UNKNOWNは prior closeout の限定を継承し、本Draftの充足に読み替えない。SPは本unit対象外。

 verdict: CHANGES_REQUIRED — 上記R1–R3のsource-grounded prose修正後に通常writer可
