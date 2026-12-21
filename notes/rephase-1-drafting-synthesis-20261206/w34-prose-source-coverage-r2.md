# W34 prose–source coverage r2 — readable paragraphs, exact citations, page balance

Packet `notes/rephase-1-drafting-synthesis-20261206/`, proposal `w34-draft-input-proposal-r2.json` (40708B `41c1dd94…`), readable `w34-draft-readable-r2.md` (mechanical, no edit), read-scope `w34-authoring-read-scope-r2.json`.
Runtime `004269fbf09510942c0c510ed467c3af1b6651d8` parent `2454e54e…` source `deaa75b0…`, both `ARCHITECTURE_ESTABLISHED` approved pending/null `stage:drafting-synthesis`.
Active typed PREARCH `73ab28ea…`, evidence `eef77479…`, views `3727485a…`, ledger `066230f4…`, completeness `d869027a…`. 13 Draft slots ABSENT. R1 four files preserved, no edits.

Thesis: distribution-and-governance week, VERIFIED first-party deltas as PRIMARY anchors with date/vendor qualifiers, 4 AUTHOR_CLAIM papers as SUPPORTING background only, HOLD negative space. Boundaries P1 29 / P2 24 / P3 16 / P4 18 / P5 10. Writer auto `<package>-boundaries` never reused.

Lists use actual newlines with `- ` prefix (renderer `parse_bullets` splits lines). Tables use real markdown header + `---` separator + rows with newlines and `|` (renderer `parse_markdown_table` → `tabularx`). R1 single-line pipe/middle-dot forms would have rendered as plain paragraph/single bullet; R2 fixes to supported treatment, no renderer/code change.

## P1 (7P+5S, must 2, 10 blocks: 1H+9 factual)

Deck claim-only, 7 DIDs `c017,c030,c023,c018,c040,kimi-k3,wan30` for all named facts (Sol, cross-region, Grok, Imagen, DeepSeek, Alibaba). No limitation assertions in deck; bounds stay in body.

- `p1-heading` HEADING NONE [] — section title.
- `p1-sol` PARAGRAPH CLAIMS_AND_LIMITATIONS `[c017]` claims 1-3 (Sol $4/0.40/20, 20%/33%, through Nov 21, separate July 30 Terra/Luna) + lim 1-2 (post-promo rolling-out unconfirmed, Sep 3 AWS案内期限後).
- `p1-crossregion` PARAGRAPH `[c030]` claims 1-2 (Aug 17 Sol/Terra/Luna + 3 APIs + Global/Geo, Aug 20 25+ regions/cache/logging) + lim 1-2 (architectural without workload, console check).
- `p1-grok` PARAGRAPH `[c023]` claims 1-2 (Aug 19 Bedrock 500K/4 efforts, identical $2/$6) + lim 1-2 (Aug 12 pre-window only Bedrock delta, benchmarks unpublished). Fixed: input 2 output 6 per million tokens, removed Japan/US parity. Directions+units explicit in prose and table.
- `p1-imagen` PARAGRAPH `[c018]` claims 1-2 (Aug 17 Imagen 3 shutdown gemini-3.1-flash-image, Firebase breaking) + lim 1-2 (Vertex June 30 unresolved, UTC unspecified). Phrase “根拠として確定できるのはGemini API側8月17日” avoids VERIFIED-as-performance-proof.
- `p1-deepseek-price` PARAGRAPH `[c040]` claims 1-2 (Aug 13 GA background, Aug 16 16:00 UTC half-price switch, rate-card IDs) + lim 1-2 (tariff secondary not first-party, Aug 13 background).
- `p1-alibaba` PARAGRAPH `[kimi-k3,wan30]` kimi claim 1 (Aug 19 2.8T row vs Aug 07) + lim 1-2 (date-level only, Alibaba-stated); wan claim 1 (Aug 20 high-speed vs Aug 06) + lim 1-2 (date-level only, Alibaba-stated).
- `p1-surfaces-list` BULLET_LIST `[c022,c039,c045,c066]` 4 items with newlines: c022 claims 1-2 (Aug 21 Exp experimental parity model ID) + lim 1-2 (vendor-stated no method, Aug 21 date-only vs 22:00Z); c039 claims 1-2 (Aug 14 Qwen3.8-27B HF/ModelScope standard) + lim 1-2 (time unresolved date-only, benchmarks elsewhere); c045 claim 1 (Aug 21 regional prefixed Global key) + lim 1-2 (geography undetailed, date-only vs 22:00Z); c066 claims 1-2 (Plus/Pro+/Teams vs Aug 11 beta, X 2026-08-21T17:29:36Z lead) + lim 1-2 (Aug 26 re-dated never Aug 21 authority, trial/Enterprise may post-edit).
- `p1-compare` TABLE `[c017,c023,c030,c040]` real markdown 4 cols, header+sep+4 rows, units explicit (Sol input/output per million, Grok input/output per million, cross-region APIs, DeepSeek switch). No unlabeled price list; multiples not in P1.
- `p1-buyer-note` NOTE `[16096]` claims 1-4 (retrieval premise, 13 embedders from 8 makers HippoRAG-2 anchor floor, cost breakdown buyer checklist, code link) + lim 1-3 (maker-reported no repro, audit only no deployment, no first-priority). Fixed: “13種類の埋め込みモデル（8つのメーカーによるもの）”, no authors/vendors/guess. SUPPORTING PARTIAL never upgraded.

P1 musts: R1 frontier/pricing dated bytes → sol/crossregion/grok/imagen/deepseek/alibaba/surfaces/compare/deck; R2 buyer-caution → buyer-note + limits. Boundaries 29 key limits in prose, remainder via auto block.

## P2 (8P+5S, must 2, 12 blocks: 1H+11 factual)

Deck claim-only, 5 DIDs `c007,c010,c011,c012,c019` for all named facts (Alipay, Payments, Claude, Slack, Mistral). Slack/Mistral added vs R1.

- `p2-heading` HEADING NONE.
- `p2-alipay` PARAGRAPH `[c007]` claims 1-2 (Aug 17 Hangzhou Skills/MCP Ah Bao AHA) + lim 1-2 (adoption no method, implementation beyond announcement absent).
- `p2-payments` PARAGRAPH `[c010]` claims 1-3 (Aug 18 GA 402 Privy x402/MPP upto budgets Identity/Observability) + lim 1-2 (region/fiat/ecosystem inexhaustive, safely-at-scale framing). ‘upto’ quoted with 上限付き.
- `p2-claude` PARAGRAPH `[c011]` claims 1-3 (Aug 20 Computer Use multi-action browser-use Skills sandbox Files 1TB Foundry/Vertex) + lim 1-2 (latency vendor-stated no benchmarks, retention not in first-party).
- `p2-slack` PARAGRAPH `[c012]` claims 1-2 (Aug 20 Code channels diffs/Block Kit/HTML/canvas Claude/Devin/Copilot/Vercel ChatGPT soon archive/audit) + lim 1-2 (rollout beyond live-today undetailed, quality framing).
- `p2-mistral` PARAGRAPH `[c019]` claims 1-3 (Aug 20 loop 5 tools turns/token/latency, FinanceBench/OfficeQA Pro default-stack) + lim 1-2 (Mistral-reported no repro, availability beyond post absent). One concept per paragraph.
- `p2-govern-list` BULLET_LIST `[c031,c087,c104,c105]` 4 items: c031 claims 1-2 (Aug 20 NL-to-Cedar validation gateway deny-by-default) + lim 1-2 (Aug 06 background, completeness vendor-described); c087 claims 1-2 (gateway-intercepted NL-to-Cedar CloudWatch temporal/session deny-by-default) + lim 1-2 (steady-state not launch, merge editorial); c104 claims 1-2 (Cognito/IdP Identity binding) + lim 1 (sample scope); c105 claim 1 (token callbacks direct durable-function no idle) + lim 1 (pattern-level no measured savings). Natural “コードの外”“隔離環境”“継続処理” etc.
- `p2-runway` PARAGRAPH `[c047]` claims 1-2 (Aug 20 All Plans list/open/tweak/run, no Wan claim) + lim 1 (quality undescribed).
- `p2-memory` PARAGRAPH `[gap-memory]` claims 1-2 (Aug 20 JSON 100KB 4 strategies all regions) + lim 1 (behavioral undescribed).
- `p2-compare` TABLE `[c007,c010,c011,c019]` real markdown 4 cols, pay vs build contrast, no efficacy ranking.
- `p2-paper-agentic` NOTE `[15127]` claims 1-4 (shift to long-running, orchestrator Poisson/trace toolkit, 29-40%/4.5x/4.6x/35.2% 5/10 non-LLM 28GB 32x divergence, code link) + lim 1-3 (maker-reported no repro, suite proposal no W34 deployment, HKUST/Alibaba/ByteDance attribution). AUTHOR_CLAIM background only, percents with conditions.
- `p2-paper-robust` NOTE `[18389]` claims 1-4 (superficial variation fragility, 2 scaffolds mini-SWE/OpenCode 4 frontier models SWE-bench paired 6.7pt 6/16 simpler robust rankings non-transfer, code link) + lim 1-3 (maker-reported, counterweight only no invalidation, no deployment).

P2 musts: R1 pay-collaborate GA mechanism outcomes unmeasured → alipay/payments/claude/slack/mistral/govern/runway/memory/compare/deck; R2 serving shift + robustness AUTHOR_CLAIM → 2 paper NOTEs + limits.

## P3 (2P+6S, must 2, 8 blocks: 1H+7 factual)

Deck claim-only, 8 DIDs (all P3) for all tool items. R1 cited only 2; R2 adds 6.

- `p3-heading` HEADING NONE.
- `p3-history` PARAGRAPH `[c052]` claims 1-2 (optional off events not screenshots/audio EEA/CH/UK Pro) + lim 1-2 (Aug 14 date-only vs Aug 20 expansion, privacy untested). “Mac上”“デスクトップアプリ” natural.
- `p3-messages` PARAGRAPH `[c096]` claims 1-2 (Aug 20 iMessage/SMS/RCS search/prepare/send approval-by-default persistent risks) + lim 1-2 (silicon/Work scope entry-bounded unresolved → “確認できた範囲では未確定”, no Apple endorsement secondary).
- `p3-copilot-list` BULLET_LIST `[c099,c100,c101]` 3 items: c099 claims 1-2 (JetBrains managed marketplace allowed/denied OpenTelemetry permission) + lim 1-2 (Sep 8 capture changelog context, rollout beyond absent); c100 claims 1-2 (Slack public preview directable PRs dedicated code channel diffs/HTML) + lim 1 (Sep 8 capture); c101 claims 1-2 (Teams collaborative AI credits admin approval Teams identity) + lim 1 (Sep 8 capture). “マーケットプレース統治”“コードチャネル” natural.
- `p3-antigravity` PARAGRAPH `[c102]` claims 1-2 (Aug 20 Standard/Plus enablement + Aug 21 Cloud IDE quotas caps audit sandbox/MCP/browser) + lim 1-2 (Aug 21 no-clock precision, edge console). “8月20日のブログが内容の中心” fixed calque.
- `p3-tools-list` BULLET_LIST `[kimi,replit]` 2 items: kimi claims 1-2 (v0.38.0 Aug 20 WaitFor 13 sources + v0.37.0 Aug 18 multi-skill queue Done/Workspaces reload doctor Windows Bash) + lim 1 (behavioral undescribed); replit claims 1-2 (Aug 19 Free Mode Luna ideas-to-software capability/price-performance cuts) + lim 1-2 (eligibility/Luna undetailed, causality vendor narrative).
- `p3-compare` TABLE `[c052,c096,c099,c102]` real markdown 4 cols, enterprise contrast, no quality overclaim.
- `p3-scope` NOTE LIMITATIONS `[c099,c100,c101]` limitations only (Sep 8 capture dating, entry dating via changelog context, rollout beyond absent). Dating precision, no upgrade.

P3 musts: snapshots with snapshot/scope qualifiers; admin/IDE/chat without quality/limit overclaim. P3 trio-merge tightening retained (Copilot 3 + Antigravity as one snapshot logic).

## P4 (4P+4S, must 2, 8 blocks: 1H+7 factual)

Deck claim-only, 8 DIDs (all P4) for Astra/other/creative. R1 cited 3; R2 adds 5.

- `p4-heading` HEADING NONE.
- `p4-teens` PARAGRAPH `[c004]` claims 1-3 (under-18 auto 13-17 safeguards Study 12 parental Spec Blueprint prediction) + lim 1-2 (effectiveness vendor-described, date via Aug 18 observation). “18歳未満向けモデル”“基本計画” natural, no 年少模型/青写真.
- `p4-astra` PARAGRAPH `[c005]` claims 1-3 (Aug 18 pause ~2 weeks largest on hold, preliminary Critical Aug 07 sandbox/network isolation red-team 30-min deeper) + lim 1-2 (Critical preliminary no scores, 20% estimate). “サンドボックス”“ネットワーク隔離” natural.
- `p4-zdr` PARAGRAPH `[c008]` claims 1-3 (ZDR eligible no retention + PSP preview narrow signals + Glean/Databricks/Abridge/Microsoft) + lim 1-2 (preview not GA white paper Sep 2026, boundaries policy not legal). “種類と深刻度だけを示す” for narrow.
- `p4-kev` PARAGRAPH `[c006]` claims 1-2 (KEV CVE-2025-62593 Ray code-injection RCE dateAdded 08-17 due 08-20 BOD 26-04) + lim 1-2 (catalog only scope/fix need Ray/NVD, HTML 281297B shell uncaptured machine feed only, dateAdded is addition not occurrence). “コード注入”“掲載”“表示枠” natural, no 載載/殻/写し jargon.
- `p4-safety-list` BULLET_LIST `[21100,c002,c055,defenders]` 4 items: 21100 claims 1-4 (MLLM challenge, B.2 benchmarks RQ1-5 cases, 37.28→45.95 POPE/Math/Physics no loss Computer, code link) + lim 1-3 (maker-reported no repro, test-time only closed-source beyond author, no general resolution) AUTHOR_CLAIM background; c002 claims 1-3 (Aug 14 token-choice EU AI Act no quality impact no distinguishable, date Aug 14 no clock) + lim 1-2 (time vs 22:00Z unresolved date-only, robustness vendor-described) vendor vs researcher separated; c055 claims 1-3 (Varonis Aug 18 3-flaw auto execution connected-app exfil memory poisoning, server-side Aug 18 consumer only no wild, CVE-2026-24301 8.8 CWE-77 researcher-stated MSRC uncaptured) + lim 1-2 (MSRC JS shell no CVE vendor wording researcher-attributed, exploitability untested) researcher-only; defenders claim 1 (Aug 17 Brockman watershed →転換点 defender economics tech debt) + lim 1-2 (thesis not release vendor argument, RSS lead now consumed).
- `p4-compare` TABLE `[c004,c005,c008,c006]` real markdown 3 cols, terms contrast.
- `p4-caution` NOTE LIMITATIONS `[c002,c055,c006]` limitations only (watermark robustness vendor-described no test, CoSnitch researcher-attributed no vendor quote, KEV catalog only addition-not-occurrence, dating not upgraded). Fixed: added c006 with LIMITATIONS supporting catalog-only, removed MLflow/matrix外 clause entirely. No unselected claim published.

P4 musts: deployment terms verbatim researcher/vendor separation; safety-mechanism AUTHOR_CLAIM without closed-source proof. Ray catalog-addition ≠ occurrence; CoSnitch researcher-only; watermark vendor-described.

## P5 (3P+1S, must 2, 8 blocks: 1H+7 factual)

Deck claim-only, 4 DIDs (all P5) for creative. R1 cited 2; R2 adds 2.

- `p5-heading` HEADING NONE.
- `p5-openrouter` PARAGRAPH `[c003]` claims 1-2 (Aug 19 Stripe agrees acquire gateway continue same mission/name/product/roadmap 10T+/400+) + lim 1-2 (price $7-8B press not consumed → “70億から80億ドル規模とされる報道値は一次情報として使っていない”, scale company-reported no method).
- `p5-pike` PARAGRAPH `[c026]` claims 1-2 (Aug 17 ~8GW-IT Pike County SB Energy NVIDIA DOE pay-as-completed, NVIDIA exclusive 4.25GW option 3.75GW $1.5B SB) + lim 1-2 (2028 800MW ratepayer $105B plans not completed → “1050億ドル規模は計画や報道で既成ではなく”, no training/model implications → “モデルの発表につながるものではない”).
- `p5-firefly` PARAGRAPH `[c091]` claims 1-2 (Aug 20 Music/Speech/SFX GA commercially safe licensed Adobe/ElevenLabs SFX action/timing/energy) + lim 1-2 (safe framing terms required, quality vendor-stated). “商用に安全とされる”“勢いへの一致” natural.
- `p5-pika` PARAGRAPH `[c020]` claims 1-2 (Aug 14 Soundtrack/SFX/Speech/Music) + lim 1-3 (multiples non-normalized unverified, Aug 18 follow-ups not 4 launches, Aug 14 date-only vs 22:00Z unresolved). Fixed mapping: Soundtrack秒0.005, SFX秒0.0002, Speech分0.01, Music分0.015 via API Club. Omitted ambiguous unlabeled list; multiples marked （単位非正規） in table, no independent comparison.
- `p5-compare` TABLE `[c003,c026,c091,c020]` real markdown 4 cols, Pika row includes mapped prices + （単位非正規）.
- `p5-mix-list` BULLET_LIST same 4 DIDs, tradeoffs, no measured-fact upgrade.
- `p5-note` NOTE LIMITATIONS same 4 (no measured-fact upgrade, date-only not clock proof, non-normalized units caution, business ≠ technical fact).

P5 musts: capital/compute/creative deltas; business/technical mix kept without measured-fact upgrade.

## 10 requirements → blocks (substantive, not auto)

- P1 R1 → sol/crossregion/grok/imagen/deepseek/alibaba/surfaces/compare/deck; R2 → buyer-note + limits.
- P2 R1 → alipay/payments/claude/slack/mistral/govern/runway/memory/compare/deck; R2 → 2 paper NOTEs + limits.
- P3 R1 → history/messages/copilot/antigravity/tools/compare/scope/deck; R2 → snap/tools/scope.
- P4 R1 → teens/astra/zdr/kev/compare/caution/deck; R2 → safety-list/caution.
- P5 R1 → openrouter/pike/firefly/pika/compare/mix/deck; R2 → note/mix limits.

Auto `must_cover_coverage` will list all content block_ids; substantive map above is review proof, not auto proof. Boundary dispositions auto `EXPLICITLY_STATED`; prose states key limits explicitly, remainder via auto block. No autolabel proof.

## Page balance (15 target / 16 max, unrendered)

P1 3 + P2 4 + P3 2 + P4 3 + P5 2 =14 base after P3 trio-merge tightening +1 Research-Notes box (P1 0.5 sidebar + P2/P4 0.5 notes, single box last in drafting order) =15 target; max 16 allows 0.5 overflow per package. Splits add readability, not pages. No layout claim before rendering. Counts or coverage labels are not quality/layout proof.

No HOLD 19534/21095/18591, no MLflow/KEV8 outside-matrix, no new DID/HOLD scope, no GA efficacy/repro, no unsupported publisher numeric scope/date/watermark strengthening. All factual assertions have package-local cited support; repeated cites within same package legitimate.
