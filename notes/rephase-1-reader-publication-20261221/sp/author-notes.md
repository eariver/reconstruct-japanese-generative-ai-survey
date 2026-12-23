# SP reader-publication proposal r3 final pass — authoring notes (proposal only)

Packet: `notes/rephase-1-reader-publication-20261221/sp/`. Human-readable proposal: `outputs/reader-publication-20261221/SP.md`.  
Status: **PROPOSAL_ONLY — NOT READY FOR SELF-APPROVAL, NOT A VALID CURRENT-CONTRACT READER INPUT, NO ACCEPTED SOURCE CHANGE.** This is a narrow author-side final prose/structure pass per astra-resolution §5 and `independent-review-r2.md` §5; independent review of exact revised bytes remains outside this unit.

## 0. R1 / R2 preservation pins

R1 is preserved byte-identical under `sp/r1/`; R2 is preserved byte-identical under `sp/r2/` before this pass:

| preserved file | SHA256 |
| --- | --- |
| `r1/SP.md` | `38047cb8a19894394472bab4f243fd3d96eba0a36c7ff1a4bf4250f8515c340d` |
| `r1/authored-data.json` | `1129784bf6f26bdc5f6b3c360b435cb5caed16a010b9f83b60d76a6b205d5a4e` |
| `r1/source-map.json` | `3aa989274c3a7e52e4fd26e13c2be706cd9597ad61f65a126de33cdf971acfb7` |
| `r1/author-notes.md` | `ec61b118ec565057f54366b7809c486582a29969f5f4f89422007557758571b7` |
| `r2/SP.md` | `8a68dacef9bb0b4e234aedc0b140547427f701c08da905c92b32636bfd124ed1` |
| `r2/authored-data.json` | `ac785b832f69dd02f218ffe399bfca5b88b09d0cbe3e88195398cd17a8f9a5e3` |
| `r2/source-map.json` | `ef7eb4b1e5d137807c97ca08d74aa70853a849e4580a6321556b6e0ea7a8756c` |
| `r2/author-notes.md` | `ccd075e5ac742c05e34227f76e0d8d8da9e9f4361f8c8a5b3edda4242b752b29` |
| `r2/r2-change-log.md` | `c057f9a009e33d28d2da2c4e877bce7794ab250953dc3d878501009da72dd82f` |

No accepted Evidence card, Evidence/Views/Completeness/Ledger/Matrix/Selection/Draft/State/Gate/checkpoint or source file was modified. No Git/readback, project runtime/import/writer, network, TeX build, or subagent was used; scratch stayed under `/tmp/opencode/sp-analysis/` (stdlib only).

## 1. R3 narrow fixes (astra-resolution §5 / independent-review-r2 §5)

- **R2-M1 D123 unit ambiguity**: dropped unclear `890B/tok` value from D123 narrative/note; it now states only accepted relative `V4-Flash比1/4` for global KV. D030 keeps accepted card wording `トークン当たり890バイト` (accepted D030 claim says 890 bytes/token), so no unclear unit is carried and no cross-card equivalence is assumed.
- **R2-M2 D125 parity**: removed unsupported `同じ評価`; note now separates (a) V3.2-Exp Elo parity with V3.1-Terminus at 2025-11-10 evaluation from (b) high-compute Speciale claim of Gemini-3.0-Pro parity at 2025 IMO/IOI/ICPC/CMO gold-medal level. No shared-eval claim.
- **R2-M3 D039 deployment evidence**: note now phrases the GLM-5.3-Flash MTP serving path as `本稿では…配備経路として位置づける（文書頁本文は未取得で、下流記録により補強）`; no asserted source-doc fact beyond limited evidence.
- **R2-M4 process wording**: all `Raw` occurrences replaced by `告知本文`/`告知本文の日付`; all `選択外` occurrences removed (`本稿の対象外`/scope wording). Actual source URLs retained unchanged.
- **R2-M5 AIPerf and p6 duplication**: AIPerf wording changed to `本稿の参照範囲ではAIPerfの単独製品面を確認できていない` (no existence-negative). p6 scope reduced: one concise paragraph after §6 deck (keeps per-method bounds), one short theme-overview row, one short claim-boundary sentence; no triple verbatim repetition. Draft-bound headline remains `精度を落とさず軽く持つ` as design goal; accepted Draft deck vs display deck distinction retained in source-map/notes/r1/r2.
- **R2-M6 structured multi-source proposal evidence OUTSIDE payload schema**: `sp/authored-data.json` now has top-level `proposal_multi_source_selections` **outside** `authored_payload` (existing schema payload unchanged in shape), marked proposal evidence only / not runtime authority / not current accepted source change. It carries D062 and D093 structured primary + supporting entries:
  - D062 primary `supplement-src-324833e48fd79d22` PRIMARY `https://arxiv.org/abs/2308.16369` (2023-08-31T00:03:02Z / 2026-09-22T14:00:00Z); supporting `supplement-src-eef3e7d55c702106` SUPPORTING `https://arxiv.org/abs/2403.02310` (2024-03-04T18:47:08Z / 2026-09-22T14:00:00Z).
  - D093 primary `supplement-src-2f561e2e32b9f5f6` PRIMARY `https://arxiv.org/abs/2509.16941` (2025-09-21T06:28:17Z / 2026-09-22T14:00:00Z); supporting `supplement-src-da141b8265766ca3` SUPPORTING `https://arxiv.org/html/2509.16941v2` (2025-09-21T06:28:17Z / 2026-09-22T14:00:00Z).
  - Rendered verification in both `authored-data.json` and `source-map.json` confirms source IDs, PRIMARY/SUPPORTING roles, exact URLs, and publication/access dates in both the note and bibliography line for each; all checks true.
- **Per-record selection notes**: `source-map.json` records `selection_notes` for all 130 records (per-DID clean wording for D062/D093; exact single-source/current-contract notice for other 19; accepted exact match for the remaining 109), and evidence bindings carry per-DID `selection_note`/`selection_notes`.
- **Other r2 corrections retained**: all F1–F14 fixes from r2 remain in place (D032/D126 separation, CED 8B/16B order, terminology/H2O eviction, D145 repo title, D030/D119 exact URLs, all 21 exact source URLs/dates, both multi-source links, D154 OVERRULING, D150 harness/N, D151 comparable/λ, D131 hedge, primary context/D165 existence-only, cross-table overstatements removed, p6 bounds, substantive second points, boilerplate removal, citation/attribution fixes, linked TOC anchors).

## 2. Current counts and verification

- 9 packages; 130 selected DIDs; **14 PRIMARY / 116 supporting**; 130 technical notes; 130 bibliography entries; 15 obligations (2 SATISFIED: O01/O07; 13 LIMITATION incl O13–O15); 5 residual limitations retained; 4 qualitative non-ranked cross-family dimensions.
- 30 glance rows; 22 narrative sections / 48 paragraphs; 31 timeline rows; 18 synthesis paragraphs; 14 claim-boundary paragraphs; 3 final-summary paragraphs; linked TOC/anchors present.
- 21 current-contract URL/provenance blocking records (19 exact single-source proposal selections + 2 editorial multi-source choices); 21 evidence bindings with card/task/source-ID/supplement/Raw pins verified (21/21 card SHA & task SHA; 30/30 supplement Raws present/SHA-matched); 23/23 binding Raws matched.
- `authored-data.json` remains `PROPOSAL_FOR_FUTURE_SOURCE_SELECTION_NOT_VALID_UNDER_CURRENT_CONTRACT`, `not_claimed_valid: true`, `proposal_only: true`, `current_accepted_source_change: false`; no `authored.json`.
- Static reader-text lexical scan against the actual surface-gate patterns: 0 violations in `SP.md`; structural proposal-shape check: 0 errors. This is not runtime validation or approval.

## 3. Remaining blockers / limitations

- Current contract still fails closed before authored load on the 21 records (first EFF-D094 at `survey_longform_derivation_v2.py:509` → provenance lines 95/102 exact URL equality). 19 single-source selections await a supported future reader source-selection change; D062/D093 remain Astra §3/§5 editorial proposal choices only, not live Core authority or accepted source change.
- p6 headline remains Draft-bound `精度を落とさず軽く持つ`; p6 SP.md display deck has the disclosed author-side `素朴な`→`ネイティブ` term correction, accepted Draft deck preserved separately in source-map/r1/r2; generated Draft-deck equality remains unresolved contract work.
- Residual accepted limits remain: card/abstract/section scope for most claims; per-figure/harness/version pins outstanding; vendor/author claims not independently reproduced; Jev independent evaluation thin/RLCD internals undisclosed; AIPerf standalone and watch models out of scope; canonical locator amendment deferred.
- Independent review of exact R3 bytes, any runtime validation, TeX/PDF build, Candidate/Preview/approval/State changes remain outside this unit.
