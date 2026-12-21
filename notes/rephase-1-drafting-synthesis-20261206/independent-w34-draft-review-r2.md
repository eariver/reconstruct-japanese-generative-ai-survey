# W34 Draft独立実質レビュー r2 — writer前、stage検証・Human承認ではない

対象: `w34-draft-input-proposal-r2.json`（40708B）/ readable r2（機械派生無改変）/ coverage r2 / read-scope r2 / change-notes r2
基盤: 004269承認コピー、両State ARCH承認Preview保留、ACTIVE typed PREARCH 4 refs。R1 4件 byte-exact保存。writer未実行。
方法: 最終R2全headline/deck/block/synthesisを45証拠cardのclaim/limitationと機械対照。card bodyはR1読替（scope明示、変更なし、新規fetchなし）。Git書込・project import・validator・writer・State・source・network・subagentsなし。

## 判定

**READY_FOR_NORMAL_WRITER（bounded proposalのみ）**

R1指摘＋root §4の6点は全てsource-groundedに是正。deck過小・内部meta・訳語・Pika/16096・list/table形式の実質missなし。通常stage/Quality/Human新規承認ではない。rootは受理後に通常writer dispatch可。fake PASS行なし。

## 実読範囲

- 45 cardsはR1 body読を再利用（read-scope r2で `r1_reused_for_r2_no_new_fetch` 明示、224433B相当）。変更なしのため再取得なし。
- core 28件はmetadata exact再利用＋新規2件のみ（interactive runner、render texのtable/bullets扱い）。SP130/full409/Raw/inactive canonicalは再読なし。
- 13/13 Draft slot ABSENT維持。R1 readableと差分はprose全面改稿、ID体系は維持。

## 件数（JSON実測、author返却値ではない）

- 全体46 = HEADING 5 + factual 41。P1 10（1H+9）、P2 12（1H+11）、P3 8（1H+7）、P4 8（1H+7）、P5 8（1H+7）。
- coverageの包別表記（1H+9/1H+11/1H+7/1H+7/1H+7）は実測と一致。「1H+45」の総括があれば数え誤りで、実は5H+41。binding自体は正しいためnon-blocker。
- 45 DIDは選択45と差分なし（missing/extra 0、HOLD重なり0、MLflow/KEV8/HOLD 3件なし）。

## deck支持（CLAIMS既定の確認）

- 全deck DIDにclaimあり（空解決なし）。P1 7/P2 5/P3 8/P4 8/P5 4で命名事実を全カバー。R1過小（P1 Grok/DeepSeek/Alibaba、P2 Slack/Mistral、P3 6件、P4/P5同様）を解消。
- P1 deckはSol/広域/Grok/Imagen/DeepSeek/Alibaba、P2はAlipay/決済/Claude/Slack/Mistral、P3は履歴/Messages/Copilot3/Antigravity/Kimi/Replit、P4は年齢/pace/保存/カタログ/透かし/研究者/論考/手法、P5は参画/電力/Firefly/Pika。いずれもclaim-onlyで限定断定なし。特定限定は本文blockに分離。envelopeにdeck_ref_mode追加なし。

## R1＋§4是正の確認

1. Grok単位: p1-grok/compareで「入力2ドル、出力6ドル（100万tokenあたり）」明示、日米削除。典拠c023 claim-2/claim-1/lim-1・2と整合。「同一料金」の残語は単位明示後の同一体系の意味で日米 parity ではない。
2. Pika写像: p5-pika/compareでSoundtrack秒0.005/SFX秒0.0002/Speech分0.01/Music分0.015をAPI Club経由で正対応。典拠c020 claim-2/lim-1〜3と整合。倍率は「単位の揃わない同社報告で未検証」、追補は別発売でない、日付のみを維持。曖昧listの有用化なし。
3. 16096: p1-buyer-noteで「13種類の埋め込みモデル（8つのメーカーによるもの）同一手順HippoRAG-2固定」。典拠claim-2の13 embedders/8 makers/protocol固定と整合。作者/vendor/生成器の憶測なし。
4. 自然日本語: 架构/模型/沙箱/符号/机上/渠道/市集/截取/網隔離/社区/載載/vigor/entry bounded/既定積み/箱内/束/截図/鏡面/検証済み/年少模型/青写真を除去。「根拠として確定できるのはGemini API側8月17日」、サンドボックス/コード/Mac上/チャネル/マーケットプレース/傍受/ネットワーク隔離/コミュニティ/掲載/勢い/確認できた範囲/標準設定/背景/中心/スクリーンショット/日付更新/転換点に置換。発表=独立実証にしない。
5. 内部meta除去: p4-cautionからMLflow/matrix外を全削除、未選択claimの公表なし。synthesisから41/VERIFIED/HOLD/MiniMax/LIMITED/hash-only/overflowを除去し読者文に（配り方・使い方の読みどころ、分からない点は分からないまま、発表と言葉と確認範囲の分離、持ち越し整理済み・日付精度注意）。MiniMax残語はモデル名M2.5のみで典拠内。
6. p4-cautionはLIMITATIONS `[c002,c055,c006]` で透かし/CoSnitch/KEVを各limit支持。KEVはカタログ掲載確認・追加日≠発生・HTML枠未使用・機械可読feedのみを維持。c002/c055も研究者/ vendor分離を維持。

## block/limit・未選択・効能の確認

- factualはCLAIMS_AND_LIMITATIONS、限定3（p3-scope/p4-caution/p5-note）はLIMITATIONSで各limitあり。HEADING 5はNONE空。
- Rayなど多主題blockは該当DIDを分割（teens/astra/zdr/kev）し、比較TABLEは再掲で効能順位付けなし。FinanceBench/OfficeQA・29-40%/4.5倍/4.6倍/35.2%/5/10/28GB/32倍・6.7pt/6/16・37.28→45.95は全て著者/ vendor報告・再現なしと明示。GA効能・再現・新規DID・HOLD昇格なし。Source-as-Proofなし。

## TABLE/list扱い（sourceのみ、runtimeなし）

- `render_article_draft_tex.py` の `parse_bullets`（`- /*•/番号`除去・行分割）と `parse_markdown_table`（`|` header＋`---`＋行・列数一致→tabularx、非適合はplain）を source読のみで確認。code repairなし。
- R2はBULLET_LISTを改行`- `（4/4/3/2/4件）、TABLEをheader＋`---`＋行（P1 4×4/P2 4×4/P3 4×4/P4 3×4/P5 4×4、列数一致・sep適合）で実測適合。R1単行pipe/中点はplain落ちを再現主張しない。PDFレイアウト認証はしない。

## 要件・境界

- 10要件は本文で実質対応（auto割付に依存しない）。97境界（29/24/16/18/10）は主要限定を本文明示＋残り自動block verbatim。auto EXPLICIT/全block割付を証明化しない。root post-writerは生成auto Blockを実物確認予定。
- 15/16maxは未render。P1 3/P2 4/P3 2/P4 3/P5 2+研究Notes1=15想定は妥当。文字数quota/page実証なし。圧縮/定型埋めなし。

## 残non-blocker

- 「同一料金」は単位明示済みのため許容。`pace調整`→ペース、`'upto'表記`（上限付き併記済み）、`保存済み入力`（cached）は現状許容。writer前に直してもよいが必須としない。

## 次

- rootは本r2受理後に通常 `run_drafting_synthesis_v2_agent.py` dispatch・report/advanceへ。本レビューは実行・承認ではない。入力/canonicalは不改変。

## 証跡・制限

- docs-only、機械対照、全文SHA手写しなし。新規source fetch禁止を遵守（Pika omit則は発動せず）。`apply_patch`不可のため `write` 新規2件のみ、scratch `/tmp/opencode` のみ。
