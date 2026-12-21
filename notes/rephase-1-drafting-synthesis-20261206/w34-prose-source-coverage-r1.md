# W34 prose–source coverage r1 — blocks to DIDs, requirements, boundaries

Packet `notes/rephase-1-drafting-synthesis-20261206/`, proposal `w34-draft-input-proposal-r1.json` (30833B `541d7cc4…`), read-scope `w34-authoring-read-scope-r1.json`.
Runtime `004269fbf09510942c0c510ed467c3af1b6651d8` parent `2454e54e…` source `deaa75b0…`, both States `ARCHITECTURE_ESTABLISHED` approved pending/null `stage:drafting-synthesis`.
Active typed PREARCH record `73ab28ea…`, evidence `eef77479…`, views `3727485a…`, ledger `066230f4…`, completeness `d869027a…`. Matrix binds both SHAs. 13 Draft slots ABSENT verified.
45 selected = PRIMARY 24 VERIFIED + SUPPORTING 21 (6 VERIFIED + 15 PARTIAL). No HOLD promotion. No inactive canonical fallback. No Raw fetch. No MLflow / KEV8 outside-matrix addition. Held 19534/21095/18591 unused.

Thesis governing: W34 distribution-and-governance week, VERIFIED first-party distribution/pricing/GA/safety/infra deltas as PRIMARY anchors with date-level and vendor-claim qualifiers, 4 AUTHOR_CLAIM papers as SUPPORTING Research-Notes background only, 11 PARTIAL boundary-date items + 4 new SUPPORTING-only date-level qualifiers, 364 HOLD negative space with per-DID reasons. Boundaries are Architecture package `boundaries` arrays (P1 29 / P2 24 / P3 16 / P4 18 / P5 10). Writer auto-appends `<package>-boundaries` CLAIM_BOUNDARY; proposal blocks never reuse those IDs.

## P1-frontier-distribution-pricing (7P+5S, must 2, boundaries 29)

Headline/Deck: Sol promo + Bedrock cross-region + Imagen migration. Deck DIDs `w34-event-c017`, `w34-event-c018`, `w34-event-c030` (all CLAIMS via default deck mode).

- `p1-heading` HEADING NONE [] — nonfactual section title, no refs.
- `p1-core-price` PARAGRAPH CLAIMS_AND_LIMITATIONS `[c017,c030,c023]`
  - c017 claims 1-3 (Sol $4/0.40/20, 20%/33%, through Nov 21, separate July 30 Terra/Luna) + lim 1-2 (post-promo rolling-out unconfirmed, Sep 3 mirror post-cutoff).
  - c030 claims 1-2 (Aug 17 Sol/Terra/Luna runtime + 3 APIs + Global/Geo, Aug 20 25+ regions cache/logging) + lim 1-2 (throughput/cost架构无测定, console check).
  - c023 claims 1-2 (Aug 19 Bedrock Grok 4.6 500K 4 efforts $2/$6) + lim 1-2 (Aug 12 pre-window only Bedrock delta, Bedrock benchmarks unpublished).
  - Covers must `weekly:current-relevance frontier distribution/pricing deltas with first-party dated bytes`.
- `p1-migration` PARAGRAPH CLAIMS_AND_LIMITATIONS `[c018,c040,kimi-k3,wan30]`
  - c018 claims 1-2 (Aug 17 Imagen 3 shutdown gemini-3.1-flash-image, Firebase breaking) + lim 1-2 (Vertex June 30 unresolved, UTC cutoff unspecified).
  - c040 claims 1-2 (Aug 13 V4-Pro GA background, Aug 16 16:00 UTC half-price switch, rate-card IDs) + lim 1-2 (tariff secondary not first-party, Aug 13 background).
  - kimi-k3 claim 1 (Aug 19 2.8T row vs Aug 07) + lim 1-2 (date-level only, Alibaba-stated).
  - wan30 claim 1 (Aug 20 high-speed vs Aug 06) + lim 1-2 (date-level only, Alibaba-stated).
  - Covers must `weekly:current-relevance` dating precision + part of buyer-caution.
- `p1-surfaces` BULLET_LIST CLAIMS_AND_LIMITATIONS `[c022,c039,c045,c066]`
  - c022 claims 1-2 (Aug 21 Exp multimodal parity model ID) + lim 1-2 (vendor-stated no method, Aug 21 date-only vs 22:00Z).
  - c039 claims 1-2 (Aug 14 Qwen3.8-27B HF/ModelScope standard) + lim 1-2 (time unresolved date-only, benchmarks elsewhere).
  - c045 claim 1 (Aug 21 regional prefixed domain Global key) + lim 1-2 (geography undetailed, date-only vs 22:00Z).
  - c066 claims 1-2 (Plus/Pro+/Teams vs Aug 11 beta, X 2026-08-21T17:29:36Z lead) + lim 1-2 (Aug 26 re-dated never Aug 21 authority, trial/Enterprise may post-edit).
- `p1-compare` TABLE CLAIMS_AND_LIMITATIONS `[c017,c023,c030,c040]` reuse for contrast; no new DIDs, reinforces pricing vs distribution tradeoff.
- `p1-buyer-note` NOTE CLAIMS_AND_LIMITATIONS `[arxiv-2608-16096]`
  - Paper claims 1-4 (retrieval premise, 13 embedders 8 makers HippoRAG-2 anchor floor, cost breakdown buyer checklist, code link) + lim 1-3 (maker-reported no repro, audit only no deployment, no first-priority).
  - Covers must `weekly:technical-significance buyer-caution for license/cost disclosure without deployment claim`. SUPPORTING PARTIAL never upgraded; AUTHOR_CLAIM kept background.

P1 boundaries: promo time-bounded, Sep 3 mirror, Vertex June 30 vs Aug 17, UTC unspecified, Grok Aug 12 pre-window, Bedrock benchmarks unpublished, routing architectural, console check, tariff secondary, Aug 13 background, tables date-level + Alibaba-stated, maker-reported no repro, audit only, parity vendor-stated, Aug 21 date-only vs 22:00Z (×3), Qwen time unresolved + benchmarks elsewhere, geography undetailed, Grok page Aug 26 re-dated + trial may post-edit. All 29 preserved in Architecture; prose states key limits explicitly, remainder via auto boundary block. No <package>-boundaries reuse.

## P2-agent-platform-GA (8P+5S, must 2, boundaries 24)

Deck DIDs `c007,c010,c011`.

- `p2-heading` HEADING NONE.
- `p2-pay` PARAGRAPH CLAIMS_AND_LIMITATIONS `[c007,c010]`
  - c007 claims 1-2 (Aug 17 Hangzhou Skills/MCP Ah Bao AHA) + lim 1-2 (adoption no method, implementation beyond announcement absent).
  - c010 claims 1-3 (Aug 18 GA 402 Privy x402/MPP upto budgets Identity/Observability) + lim 1-2 (region/fiat/ecosystem inexhaustive, safely-at-scale framing).
  - Covers must `weekly:current-relevance agent pay-and-collaborate GA with mechanism, outcomes not measured`.
- `p2-build` PARAGRAPH CLAIMS_AND_LIMITATIONS `[c011,c012,c019]`
  - c011 claims 1-3 (Aug 20 Computer Use multi-action browser-use Skills sandbox Files 1TB Foundry/Vertex) + lim 1-2 (latency vendor-stated, retention not in first-party).
  - c012 claims 1-2 (Aug 20 Code channels diffs/Block Kit/HTML Claude/Devin/Copilot/Vercel ChatGPT soon archive/audit) + lim 1-2 (rollout beyond live-today undetailed, quality framing).
  - c019 claims 1-3 (Aug 20 loop 5 tools turns/token/latency, FinanceBench/OfficeQA Pro default-stack) + lim 1-2 (Mistral-reported no repro, availability beyond post absent).
- `p2-govern` BULLET_LIST CLAIMS_AND_LIMITATIONS `[c031,c087,c104,c105]`
  - c031 claims 1-2 (Aug 20 NL-to-Cedar validation gateway deny-by-default) + lim 1-2 (Aug 06 background, completeness vendor-described).
  - c087 claims 1-2 (gateway-intercepted NL-to-Cedar CloudWatch temporal/session deny-by-default) + lim 1-2 (steady-state not launch, merge editorial).
  - c104 claims 1-2 (Cognito/IdP Identity binding) + lim 1 (sample scope).
  - c105 claim 1 (token callbacks direct durable no idle) + lim 1 (pattern-level no measured savings).
- `p2-run` PARAGRAPH CLAIMS_AND_LIMITATIONS `[c047,gap-memory]`
  - c047 claims 1-2 (Aug 20 All Plans list/open/tweak/run, no Wan claim) + lim 1 (quality undescribed).
  - gap-memory claims 1-2 (Aug 20 JSON 100KB 4 strategies all regions) + lim 1 (behavioral undescribed).
- `p2-compare` TABLE CLAIMS_AND_LIMITATIONS `[c007,c010,c011,c019]` reuse for pay vs build contrast.
- `p2-paper-agentic` NOTE CLAIMS_AND_LIMITATIONS `[arxiv-2608-15127]` claims 1-4 (shift to long-running, orchestrator Poisson/trace toolkit, 29-40%/4.5x/4.6x/35.2% 5/10 non-LLM 28GB 32x, code link) + lim 1-3 (maker-reported no repro, suite proposal no W34 deployment, HKUST/Alibaba/ByteDance attribution). AUTHOR_CLAIM background only.
- `p2-paper-robust` NOTE CLAIMS_AND_LIMITATIONS `[arxiv-2608-18389]` claims 1-4 (superficial variation fragility, 2 scaffolds 4 models SWE-bench paired 6.7pp 6/16 simpler robust rankings non-transfer, code link) + lim 1-3 (maker-reported, counterweight only no invalidation, no deployment). Covers must `weekly:technical-significance serving shift and scaffold-dependent robustness as AUTHOR_CLAIM background`.

P2 boundaries 24 all retained; prose states mechanism vs outcome, vendor-reported numbers with conditions, steady-state vs launch, sample scope, pattern-level no savings, maker-reported no repro/deployment. Auto block covers verbatim list.

## P3-enterprise-developer-surfaces (2P+6S, must 2, boundaries 16)

Deck DIDs `c052,c096`.

- `p3-heading` HEADING NONE.
- `p3-core` PARAGRAPH CLAIMS_AND_LIMITATIONS `[c052,c096]` c052 claims 1-2 (optional off events not screenshots EEA/CH/UK Pro) + lim 1-2 (Aug 14 date-only vs Aug 20 expansion, privacy untested); c096 claims 1-2 (Aug 20 Messages iMessage/SMS/RCS prepare/send approval-by-default persistent risks) + lim 1-2 (silicon/Work scope entry-bounded unresolved, no Apple endorsement secondary).
- `p3-snap` BULLET_LIST CLAIMS_AND_LIMITATIONS `[c099,c100,c101,c102]` c099 claims 1-2 (JetBrains managed marketplace allowed/denied OpenTelemetry permission) + lim 1-2 (Sep 8 capture changelog context, rollout beyond absent); c100 claims 1-2 (Slack public preview directable PRs dedicated channel diffs/HTML) + lim 1 (Sep 8 capture); c101 claims 1-2 (Teams collaborative AI credits admin approval Teams identity) + lim 1 (Sep 8 capture); c102 claims 1-2 (Aug 20 Standard/Plus enablement + Aug 21 Cloud IDE quotas caps audit sandbox/MCP/browser) + lim 1-2 (Aug 21 no-clock precision, edge console).
- `p3-tools` PARAGRAPH CLAIMS_AND_LIMITATIONS `[kimi-cli,replit]` kimi claims 1-2 (v0.38.0 Aug 20 WaitFor 13 sources + v0.37.0 Aug 18 multi-skill queue Done/Workspaces reload doctor Windows Bash) + lim 1 (behavioral undescribed); replit claims 1-2 (Aug 19 Free Mode Luna ideas-to-software capability/price-performance cuts) + lim 1-2 (eligibility/Luna undetailed, causality vendor narrative).
- `p3-compare` TABLE CLAIMS_AND_LIMITATIONS `[c052,c096,c099,c102]` reuse for enterprise surface contrast.
- `p3-scope` NOTE LIMITATIONS `[c099,c100,c101]` limitations only (Sep 8 capture dating, entry dating via changelog context, rollout beyond absent). Reinforces snapshot qualifier must.

Covers musts: enterprise snapshots with explicit snapshot/scope qualifiers; admin/IDE/chat integration without quality/limit overclaim. P3 trio-merge tightening retained (P3 2 pages).

## P4-safety-security-governance (4P+4S, must 2, boundaries 18)

Deck DIDs `c004,c006,c008`.

- `p4-heading` HEADING NONE.
- `p4-terms` PARAGRAPH CLAIMS_AND_LIMITATIONS `[c004,c008]` c004 claims 1-3 (under-18 auto 13-17 safeguards Study 12 parental Spec Blueprint prediction) + lim 1-2 (effectiveness vendor-described, date via Aug 18 observation); c008 claims 1-3 (ZDR eligible no retention + PSP preview narrow signals + Glean/Databricks/Abridge/Microsoft) + lim 1-2 (preview not GA white paper Sep 2026, boundaries policy not legal).
- `p4-frontier` PARAGRAPH CLAIMS_AND_LIMITATIONS `[c005,c006]` c005 claims 1-3 (Aug 18 pause ~2 weeks largest on hold, Astra preliminary Aug 07 sandbox/network red-team 30-min deeper) + lim 1-2 (Critical preliminary no scores, 20% estimate); c006 claims 1-2 (KEV CVE-2025-62593 Ray code-injection RCE dateAdded 08-17 due 08-20 BOD 26-04) + lim 1-2 (catalog only scope/fix need Ray/NVD, HTML 281297B shell uncaptured machine feed only, dateAdded is addition not occurrence).
- `p4-safety` BULLET_LIST CLAIMS_AND_LIMITATIONS `[arxiv-21100,c002,c055,defenders]` 21100 claims 1-4 (MLLM challenge, B.2 benchmarks RQ1-5 cases, 37.28→45.95 POPE/Math/Physics no loss Computer, code link) + lim 1-3 (maker-reported no repro, test-time only closed-source beyond author, no general resolution) AUTHOR_CLAIM background; c002 claims 1-3 (Aug 14 token-choice EU AI Act no quality impact no distinguishable, date Aug 14 no clock) + lim 1-2 (time vs 22:00Z unresolved date-only, robustness vendor-described); c055 claims 1-3 (Varonis Aug 18 3-flaw auto execution connected-app exfil memory poisoning, server-side Aug 18 consumer only no wild, CVE-2026-24301 8.8 CWE-77 researcher-stated MSRC uncaptured) + lim 1-2 (MSRC JS shell no CVE vendor wording researcher-attributed, exploitability untested) researcher-only; defenders claim 1 (Aug 17 Brockman watershed defender economics tech debt) + lim 1-2 (thesis not release vendor argument, RSS lead now consumed).
- `p4-compare` TABLE CLAIMS_AND_LIMITATIONS `[c004,c005,c008,c006]` reuse for terms contrast.
- `p4-caution` NOTE LIMITATIONS `[c002,c055]` researcher/vendor separation, catalog vs occurrence, no MLflow/KEV8 outside-matrix, dating not upgraded.

Covers musts: deployment terms with verbatim limits and researcher/vendor separation; safety-mechanism note as AUTHOR_CLAIM without closed-source proof. Ray catalog-addition ≠ occurrence; CoSnitch researcher-only; MLflow catalog-only peripheral excluded.

## P5-infra-economics-creative (3P+1S, must 2, boundaries 10)

Deck DIDs `c003,c026`.

- `p5-heading` HEADING NONE.
- `p5-deal` PARAGRAPH CLAIMS_AND_LIMITATIONS `[c003,c026]` c003 claims 1-2 (Aug 19 Stripe agrees acquire gateway continue same mission/name/product/roadmap 10T+/400+) + lim 1-2 (price $7-8B press not consumed, scale company-reported no method); c026 claims 1-2 (Aug 17 ~8GW-IT Pike County SB Energy NVIDIA DOE pay-as-completed, NVIDIA exclusive 4.25GW option 3.75GW $1.5B SB) + lim 1-2 (2028 800MW ratepayer $105B plans not completed, no training/model implications).
- `p5-creative` PARAGRAPH CLAIMS_AND_LIMITATIONS `[c091,c020]` c091 claims 1-2 (Aug 20 Music/Speech/SFX GA commercially safe licensed Adobe/ElevenLabs SFX action/timing/energy) + lim 1-2 (safe framing terms required, quality vendor-stated); c020 claims 1-2 (Aug 14 Soundtrack/SFX/Speech/Music $0.0002/$0.005/$0.01/$0.015 API Club) + lim 1-3 (multiples Pika-reported non-normalized unverified, Aug 18 follow-ups not 4 launches, Aug 14 date-only vs 22:00Z unresolved).
- `p5-compare` TABLE CLAIMS_AND_LIMITATIONS `[c003,c026,c091,c020]` capital/compute/creative contrast.
- `p5-mix` BULLET_LIST CLAIMS_AND_LIMITATIONS same 4 reuse for tradeoffs.
- `p5-note` NOTE LIMITATIONS same 4 (no measured-fact upgrade).

Covers musts: capital/compute/creative distribution deltas; business/technical mix kept without measured-fact upgrade.

## 10 requirements to blocks

- P1 R1 frontier/pricing dated bytes → `p1-core-price`, `p1-migration`, `p1-surfaces`, `p1-compare`, deck.
- P1 R2 buyer-caution no deployment → `p1-buyer-note`, `p1-core-price` limits.
- P2 R1 pay-collaborate GA mechanism outcomes unmeasured → `p2-pay`, `p2-build`, `p2-govern`, `p2-run`, `p2-compare`.
- P2 R2 serving shift + robustness AUTHOR_CLAIM → `p2-paper-agentic`, `p2-paper-robust`, `p2-compare` limits.
- P3 R1 enterprise snapshots snapshot/scope qualifiers → `p3-core`, `p3-snap`, `p3-scope`, `p3-compare`.
- P3 R2 admin/IDE/chat no overclaim → `p3-snap`, `p3-tools`, `p3-scope`.
- P4 R1 deployment terms verbatim researcher/vendor → `p4-terms`, `p4-frontier`, `p4-compare`, `p4-caution`.
- P4 R2 safety mechanism AUTHOR_CLAIM → `p4-safety` (21100), `p4-caution`.
- P5 R1 capital/compute/creative deltas → `p5-deal`, `p5-creative`, `p5-compare`, `p5-mix`.
- P5 R2 mix kept no measured upgrade → `p5-note`, `p5-mix` limits, deck.

Auto `must_cover_coverage` will list all content block_ids per requirement; substantive coverage above is not auto-label proof. Boundary dispositions auto `EXPLICITLY_STATED` via writer boundary block; prose already states key limits explicitly, remainder preserved verbatim in auto block.

## Page balance reasons (15 target / 16 max, unrendered)

Architecture page_plan P1 3 + P2 4 + P3 2 + P4 3 + P5 2 =14 base after P3 trio-merge tightening +1 Research-Notes box (P1 0.5 sidebar + P2/P4 0.5 notes, single box last in drafting order) =15 target; max 16 allows 0.5 overflow per package. No layout claim before rendering.

- P1 3pp: dense distribution/pricing/migration + 4 paper-adjacent PARTIAL + cost table + buyer audit note; sidebar 0.5 for 16096 inside P1.
- P2 4pp: largest (8P+5S + 2 papers); pay/build/govern/run + compare table + 2 paper notes; 0.5 Research-Notes share.
- P3 2pp: trio-merge tightening (Copilot 3 + Antigravity bundle as one snapshot logic); core + snapshot list + tools + compare; dating precision note compresses 16 boundaries.
- P4 3pp: terms + frontier + 4-item safety list + compare + caution; 0.5 Research-Notes share for ReFrame.
- P5 2pp: deal + creative + compare + mix + note; 4 DIDs allow tight contrast without overflow.
- Total 14 +1 box =15; 0.5 slack to 16 absorbs vendor-list length variance. Character counts or coverage labels are not quality/layout proof.

No HOLD 19534/21095/18591 used. No MLflow/KEV8 outside-matrix. No vendor numbers without attribution/conditions. No clock-time upgrades. No internal status/score/hash/DID pasted in public prose; DIDs only in JSON metadata outside text.
