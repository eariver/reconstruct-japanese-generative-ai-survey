# Independent formal pre-TeX semantic/editorial review — SP R2 reader surface

**Decision: `FAIL` / `status: FAILED`** — 4 unresolved BLOCKING findings. Not a template PASS or Human approval.
Reviewer: `opencode-go/deepseek-v4.1-flash (independent formal pre-TeX semantic/editorial reviewer)`.
Reviewed at `2026-12-25T18:05:44Z` (UTC). Review record:
`reader-surface-semantic-review-v2.json`, `review_sha256 = 3e1b0623922d12427e3f9eaf94532802f8af5fcb11a795f46578a956f4414ff6`.

## Scope and identity

- Reviewed actual working-copy surface
  `.rephase-1-editorial-runtime/reader-corrected-20261225T125512Z/candidate-work/sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json`
  — **256,255 B; SHA256 `a475848ba0828a1d2398ed03889148390891b52a3fd7783e2415cbfb2be0b3b0`**; exact
  `reviewed_surface.path` is repo-relative `sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json`.
  Independent stdlib check: byte-identical to the previous `independent-final-surfaces` pin and the
  `outputs/reader-surfaces-0ba0018d` snapshot.
- Read the full Japanese reader text: cover, frontmatter/lede/scope notes, all visible labels, 9 package
  headlines/decks (including p6 `deck_qualifier`), 30 glance rows, 22 narrative sections/48 paragraphs,
  31 timeline rows, 18 synthesis paragraphs, 14 claim-boundary paragraphs, 130 technical-note cards
  (title/chronology/points/limitation/primary URL), 4x4 cross-family table, final summary, and all 132
  bibliography rows. Read accepted authority: active State `6f4324f0…` (DRAFT_COMPLETE / Architecture
  approved / Preview pending), Architecture `4af84ab3…`, Human Owner approval `472d89ba…` (reviewed commit
  `2454e54e…`), profile-completeness (15 obligations = 2 SATISFIED EFF-O01/O07 + 13 LIMITATION; overall
  LIMITED), r2 accepted Evidence (160 records: 152 PARTIAL / 8 VERIFIED), Discovery/supplements, and
  selected/obligation mappings. For EFF-D151 I inspected the local authoritative raw PDF table (Table 3).
- Own review only: no prior report substituted; no project imports/execution, no Git commands, no network,
  no runtime edits, no subagents. Only this `review.md` and the machine review JSON were written.

## Checks

PASS: `SURFACE_IDENTITY_AND_ACCEPTED_AUTHORITY`, `READER_PIPELINE_INDEPENDENCE` (no internal IDs/status/paths
in prose; only nonblocking legacy strapline/meta-wording notes), `MEANING_AND_ACCEPTED_EVIDENCE_FIDELITY`,
`LIMITATIONS_AND_OBLIGATION_VISIBILITY` (2 SAT + 13 LIMITATION reflected; O13–O15 visible),
`NAMED_RISK_CASES_AND_BOUNDARIES` (D062/D093, D094/D145/D157, D142/D163 absent, D165 merge-only,
D032/D126, D119, Jev/platform/ranking), `CROSS_FAMILY_NON_RANKING`, `BIBLIOGRAPHY_AND_URLS`,
`FINAL_SUMMARY_AND_SYNTHESIS_CONSISTENCY`.

FAIL: `JAPANESE_EDITORIAL_QUALITY_AND_NAVIGATION`, `READABILITY_AND_QUANTITATIVE_CLARITY`.

## Blocking findings (all UNRESOLVED; precise fixes in JSON)

1. **SP-R2-F01** — `packages[3]` p4/narrative_sections[2]/paragraphs[1]: 「Qwen側のn-gram表の系譜整理は次章で扱う。」
   The next chapter p5 (decoding/test-time) does not discuss it; the lineage summary is in chapter 9 (p9) and p4.
   Fix: 「第9章で扱う」 (or 「後章で扱う」).
2. **SP-R2-F02** — `packages[5]` p6/narrative_sections[0]/paragraphs[2]: Qwen preview/production and DeepSeek
   FP8 mixed-precision/FP4 global KV are said to be in 「前章・次章」; p5/p7 do not cover them (p2/p4/p9 do).
   Fix: 「第2章・第4章・第9章で扱う」.
3. **SP-R2-F03** — `packages[4]` p5/EFF-D151 technical point: 8K/6K 95% CIs (1.21–1.68, 0.71–1.05) given without
   naming the statistic. Source Table 3: bootstrap CIs for the **flip ratio** (negative/positive answer flips;
   8K 1.42, 6K 0.87). Fix: name 「反転比（負の反転÷正の反転）」 (optionally include point estimates).
4. **SP-R2-F04** — same unlabeled flip-ratio CI in p5/narrative_sections[1]/paragraphs[3]; fix both occurrences.

## Nonblocking findings

- **WARNING SP-R2-F05**: p9/D081 「4方面の改良」 names only three aspects (QSA, Muon, scaling-law refit) in three fields — use 「4方面の改良のうち…」 or 「複数方面の改良として…」.
- **WARNING SP-R2-F06**: repeated 「書誌側の正規URL…修正を保留」 meta-wording (p2 summaries + D005/D139/D112/D061/D062/D032/D093/D094/D098 limitations) refers to an unseen upstream catalogue; use a reader-facing residual-limitation phrasing.
- **WARNING SP-R2-F07**: 「滑走」 → 「スライディングウィンドウ」; 「流れ作業の生成」 → 「ストリーミング生成」; 「処理系の振り分け」 → 「ディスパッチャ（実行系の割り当て）」.
- **INFO SP-R2-F08**: shared template strapline 「検証可能なEvidence chain」/English visible labels (nonblocking; affects shared template).
- **INFO SP-R2-F09**: bibliography D062/D093 supporting authors `Unknown`, D157 venue author `EACL 2026` and Japanese parenthetical in title — deliberate/disclosed by note limitations, no invented authors.

## Limits

Pre-TeX semantic/editorial review only. No TeX/PDF/BibLaTeX build or visual/glyph/table-layout check, no URL
liveness check, no project validator/runner import, no State/Gate/approval/publication change, no Human
decision. Library/raw checks were stdlib-only; the D151 raw PDF was read locally for Table 3 semantics.
