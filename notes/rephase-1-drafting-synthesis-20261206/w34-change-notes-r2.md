# W34 R1→R2 change notes — source-grounded numeric/citation decisions

R1 `w34-draft-input-proposal-r1.json` (30833B `541d7cc4…`, 32 blocks) preserved byte-exact. R2 `w34-draft-input-proposal-r2.json` (40708B `41c1dd94…`, 46 blocks) is new full prose, not three-word polish. No live writer/State/source/Git writes/network/subagents. `apply_patch` unavailable, used `write` + stdlib DATA inventory (disclosed), scratch `/tmp/opencode` only.

## Root §4 required 6 points — all corrected with accepted evidence

1. Grok $2/$6 + Pika mapping
- R1: “日米2ドル・6ドル”“2／6ドル”“秒・分単価 0.0002・0.005・0.01・0.015ドル” unlabeled.
- Accepted: `c023` claim-2 “identical $2/$6 pricing” = input 2 output 6 per million tokens (reviewer + root binding, claim-1 500K/4 efforts context); `c020` claim-2 explicit mapping SFX $0.0002/sec, Soundtrack $0.005/sec, Speech $0.01/min, Music $0.015/min via API Club; lim-1 multiples non-normalized unverified.
- R2: `p1-grok` + `p1-compare` state “入力2ドル、出力6ドル（100万トークンあたり）”, removed Japan/US parity; `p5-pika` + `p5-compare` bind each price to correct model and second/minute unit, table marks （単位非正規） for multiples, never label unlabeled list useful. No guessing beyond `c020`.

2. Natural Japanese, 16096 precision, no pipeline jargon
- R1 calques: 架构/模型/沙箱/符号/机上/渠道/市集統治/截取評価/網隔離/社区報告/載載/vigor/entry bounded/既定積み/箱内/束を担い/截図/鏡面/検証済みは/年少模型/青写真 etc.
- Accepted: `16096` claim-2 “13 embedders from 8 makers on one identical protocol (HippoRAG-2 fixed anchor)”; R1 “13埋込み8作者” guessed authors.
- R2: full rewrite, one concept per paragraph where possible (P1 sol/crossregion/grok/imagen/deepseek/alibaba split, P2 alipay/payments/claude/slack/mistral split, P3 history/messages split, P4 teens/astra/zdr/kev split, P5 openrouter/pike/firefly/pika split). Fixed to “13種類の埋め込みモデル（8つのメーカーによるもの）”, no authors/vendors/generator guess. Removed all listed calques → サンドボックス/コード/Mac上・デスクトップ/チャネル/マーケットプレース統治/傍受による評価/ネットワーク隔離/コミュニティ報告/掲載/勢いへの一致/確認できた範囲/標準設定/背景/中心となる/スクリーンショット/日付更新/転換点 etc. Source-confirmed announcements not presented as independent performance validation. Removed 鏡面/写し, entry bounded, 既定積み, 箱内 from reader text.

3. Deck DID support
- R1 decks cited 2-3 DIDs but named more facts: P1 named Grok/DeepSeek/Alibaba beyond 3 DIDs; P2 named Slack/Mistral beyond refs; P3 listed all tools but cited 2; P4/P5 similarly underbound. Deck mode CLAIMS-only cannot smuggle limitations.
- R2: expanded to support all named facts, claim-only text (no 未確定/要確認/格上げしない/限定付き/切り分け): P1 7 DIDs (c017,c030,c023,c018,c040,kimi,wan), P2 5 DIDs (c007,c010,c011,c012,c019), P3 8 DIDs (all P3), P4 8 DIDs (all P4), P5 4 DIDs (all P5). All decks have claims, empty resolution none. Specific limitations stay in properly cited body blocks.

4. Remove internal meta, fix p4-caution, cross-subject support
- R1 `p4-caution` contained “MLflowなどmatrix外の周辺は持ち込まない” (unselected claim to explain exclusion) + KEV sentence without c006 refs (only c002,c055). `current_interpretation` contained “41 vendor/5箱/VERIFIED/364 HOLD”, `carry_over_summary` contained MiniMax/LIMITED/hash-only/overflow.
- R2: removed MLflow clause entirely, no unselected claim published. `p4-caution` now LIMITATIONS `[c002,c055,c006]` supports watermark researcher-attributed, CoSnitch researcher-attributed, KEV catalog-only addition-not-occurrence. Synthesis rewritten reader-facing: `current_interpretation` is actual reader interpretation (where to use, distribution vs new model, unknown remains unknown, separate announcement vs confirmed scope), no counts; `carry_over_summary` is natural carryover scope (sorted, watch dates/scope, same lens), bookkeeping only in coverage DOC. All headline/deck/body/synthesis assertions have cited block or documented synthesis source; repeated cites within same package kept (not deduped).

5. Lists with newlines, real table treatment
- R1 BULLET_LIST single-line “・ … ・ …”, TABLE single-line pipe string would render as plain paragraph/single bullet (renderer `parse_bullets` splits lines with `-/*•`, R1 “・” unsupported; `parse_markdown_table` needs header+`---`+rows with newlines, R1 had 1 line → fallback plain text).
- Source read: `scripts/render_article_draft_tex.py` `parse_bullets` (lines, strips `-/*•`/number) + `parse_markdown_table` (lines with `|`, header+sep `---`+rows → `tabularx`) + `render_table` fallback plain text. No code repair.
- R2: BULLET_LIST uses actual newlines with “- ” prefix (4/4/3/2/4 items), TABLE uses real markdown header + `---` + rows with newlines (P1 4 cols 4 rows, P2 4×4, P3 4×4, P4 3×4, P5 4×4), verified parse: header counts match rows, sep ok. No pipe-filled single-line claim.

6. Preserve 5/45/24P21S/10req97 bounds, no autolabel proof, no strengthening
- 5 packages, 45 selected (24 PRIMARY VERIFIED in PRIMARY roles, 21 SUPPORTING 6 VERIFIED+15 PARTIAL in SUPPORTING roles, PARTIAL never upgraded), 10 requirements substantively mapped, 97 boundaries (29/24/16/18/10) key limits in prose + auto block verbatim. No fake claims/GA efficacy/repro/new DID/HOLD scope. No unsupported publisher numeric scope/date/watermark vs researcher strengthening (vendor numbers with conditions/dates, CoSnitch researcher-only, Ray dateAdded not occurrence).

## Provenance

- R2 runner `provider UNEXPOSED model UNEXPOSED invocation general-authoring-proposal-w34-r2 generated_at 2026-12-06T05:16:34Z run_reference w34-proposal-r2-20261206` — actual UTC, unexposed truthful, no future core pass/reviewer JSON.
- Source currently approved `004269` copy, 13 slots ABSENT read-only inventory, no expected runtime. No new fetch; any concrete accepted-evidence gap would return rather than fetch (none triggered; Pika mapping supported, omit rule not triggered).
- Independent R1 CHANGES_REQUIRED R1-R3 (Grok, translation, comparison units) all addressed plus root §4 broader deck/internal-meta/cross-subject/format points. R1 files preserved byte-exact for diff.

## Remaining blockers

- None blocking writer input from author side. Need fresh independent reassessment of R2 misses + entire prose before root selects normal writer execution. No quality PASS claimed here.
