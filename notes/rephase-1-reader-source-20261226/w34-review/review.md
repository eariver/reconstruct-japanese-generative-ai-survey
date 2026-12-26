# Fresh independent pre-TeX semantic/editorial review — W34 R3

**Decision: `PASS` / status `PASSED`** for the exact reader-surface input recorded in
`reader-surface-semantic-review-v2.json` (`review_sha256`
`da3b0d6cd25ecbb8d8b86cae902b38a39052996464b1ba1d210ba180682909dd`).
Reviewer: `opencode-go/deepseek-v4.1-flash` (fresh independent pre-TeX
semantic/editorial reviewer, not Human). Reviewed at `2026-12-25T18:01:10Z`.

## Scope and method

Read-only stdlib `python3 -B` inspection only; no project imports, Git commands,
network, runtime edits, subagents or execution of renderers/writers/validators.
Only this review packet (`w34-review/reader-surface-semantic-review-v2.json` and
`review.md`) was written. This is a pre-TeX semantic/editorial record, not TeX/PDF,
visual, Gate, approval or Production acceptance.

Subject: `sources/2026-W34/publication/v2/reader-surface-input-v2.json` in
`.rephase-1-editorial-runtime/reader-corrected-20261225T125512Z/candidate-work`.
Identity independently rechecked: **101,135 bytes**, mode `0o664`, nlink 1,
SHA256 **`f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a`** —
exact match to `notes/rephase-1-reader-repair-20261223/independent-final-surfaces.md`
and the R3 expected pin. The R3 input (`execution/reader-repair/weekly-input-r3.json`,
SHA256 `e4c8d970…`) differs from R2 only at the two published text leaves
(`p2-bullet-arxiv18389`, `p5-ports-pike`).

Read and assessed the actual Japanese text and visible fields: issue metadata
(window/display date), line labels/strapline/cover, cover headline/deck/anchors,
frontmatter heading/lede/4 scope notes, closing synthesis, final summary (3
paragraphs), 5 package headlines/decks, 61 blocks (40 PARAGRAPH, 16 BULLET_LIST,
5 TABLE), all table headers/rows/cells, community note, and 57 bibliography rows.
Checked active accepted data: Evidence acceptance revision
`w34-repaired-20261112-r2` (`evidence-accepted.json` SHA256 `eef77479…`; 409
results), authored R3 bindings/claims/limitations, Architecture `9a76294e…`, active
Architecture approval `55b39bc1…`, and `production-state.json` (`DRAFT_COMPLETE`,
Architecture approved, Preview pending, `stage:reader-publication-validation`).

## Evidence summary

- **Identity/coverage:** 5 packages in approved order with exact IDs/section_labels;
  60 package blocks + 1 community block; 5 tables = 22 rows / 88 nonempty cells /
  35 row citations; 167 citation entries including 32 deck citations; 57 bibliography
  rows / 57 unique keys / 53 unique URLs / 45 DIDs; 102 authored block bindings;
  all 45 cited DIDs occur in the active Evidence acceptance (30 VERIFIED, 15
  PARTIAL; 0 HOLD/NEEDS_MORE); 88/88 limitations referenced at least once.
  `closing_synthesis` equals `final_summary.paragraphs[2]` and the approved Profile
  interpretation; final summary heading matches the approved closing summary heading.
- **B1/B2 and risk cases:** R3 `p5-ports-pike` now says 「2028年の800MW」 matching
  `w34-event-c026` limitation-1 (`first 800MW 2028`; plans/coverage, not completed
  facts) with no unsupported 「初頭」. R3 `p2-bullet-arxiv18389` now states that
  robustness rankings on one scaffold/benchmark do not transfer as-is to another,
  matching `w34-event-arxiv-2608-18389` claim-3 and retaining the author-report
  hedge. Sol pricing/dates and Sep 3 AWS mirror exclusion; Grok pre-window/Bedrock-only delta;
  Imagen Vertex vs Gemini API dates; DeepSeek secondary tariff limit; Alibaba
  date-only/Alibaba-stated; c022/c039/c045/c066/c002/c099-c102 boundary caveats;
  c055 researcher-only CVE/MSRC-unused; KEV catalog/feed-only; ZDR/PSP preview/legal
  limits; PORTS-Pike plan-not-completed; Pika units/follow-up; OpenRouter press
  amount excluded; Firefly vendor framing; and all four papers' author-report/no-
  reproduction limits were rechecked and match active accepted data.
- **Reader pipeline independence:** a full scan of rendered fields found no internal
  pipeline vocabulary, stage enums, internal package/Discovery IDs, repository/tmp
  paths, raw evidence tags or JSON metadata in visible prose/tables/bibliography.
  Matches for citation IDs occur only in non-visible `citations`/`discovery_id`
  metadata. Editorial labels (`編集上の整理/注意/判断/確認範囲`, `著者報告`) are
  reader-facing transparency, not hidden pipeline instructions; the prose is
  comprehensible without pipeline knowledge. The strapline `Evidence chain` and label
  `Evidence / scope boundary` are reader-facing framing.
- **Nonblocking findings recorded (WARNING/INFO, no BLOCKING):** all 57 bibliography
  authors are `Unknown` despite accepted entity organizations; P4 deck uses mixed
  `開発の pace 調整`; the c066/community note uses meta phrasing (`保存されたX観測記録`,
  `時刻の権威`, `読者向けリンクとしては採用せず`); P5 Pika table cell says
  `比較不能` (stronger than non-normalized-unit limitation); minor wording notes
  on c100 `クラウドエージェントのセッション`, c007 `本人確認`, and final-summary
  `どの支払い方法で`. Exact locators and proposed wording are in the JSON findings;
  all are nonblocking and do not negate PASS.

## Limits

No project schema engine, writer, renderer, TeX/PDF build, visual inspection,
source-body reread, network/URL liveness check, or Git/status/HEAD readback was
performed. Schema/digest/consumer semantics were checked manually and with stdlib
`python3 -B` against the inspected schema and `core.sha256_object` convention.
Semantic judgment is bounded to the exact surface and retained accepted data listed
above; no approval, PDF readiness, or Publication Preview state is inferred.
