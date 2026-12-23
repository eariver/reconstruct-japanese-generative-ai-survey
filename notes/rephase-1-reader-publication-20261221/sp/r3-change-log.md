# SP reader-publication r3 final pass — change log

Narrow final prose/structure pass per `astra-resolution.md` §5 and `sp/independent-review-r2.md` §5. Proposal only; no runtime authority, no accepted source change, no approval.

## Preserved R2 (and R1) pins

R2 copied byte-identical to `sp/r2/` before edits:
- `r2/SP.md` `8a68dacef9bb0b4e234aedc0b140547427f701c08da905c92b32636bfd124ed1`
- `r2/authored-data.json` `ac785b832f69dd02f218ffe399bfca5b88b09d0cbe3e88195398cd17a8f9a5e3`
- `r2/source-map.json` `ef7eb4b1e5d137807c97ca08d74aa70853a849e4580a6321556b6e0ea7a8756c`
- `r2/author-notes.md` `ccd075e5ac742c05e34227f76e0d8d8da9e9f4361f8c8a5b3edda4242b752b29`
- `r2/r2-change-log.md` `c057f9a009e33d28d2da2c4e877bce7794ab250953dc3d878501009da72dd82f`

R1 remains preserved under `sp/r1/` unchanged (hashes in `source-map.json` `r1_sha256`, `author-notes.md` §0).

## R3 fixes

- D123: ambiguous `890B/tok` dropped from note/narrative; only accepted relative `V4-Flash比1/4` remains. D030 keeps accepted card `890バイト/トークン`; no cross-card unit equivalence asserted.
- D125: unsupported `同じ評価` removed; V3.2-Exp Elo parity (2025-11-10 evaluation) separated from high-compute Speciale Gemini-3.0-Pro parity claim (2025 IMO/IOI/ICPC/CMO gold-medal level).
- D039: deployment path phrased as `本稿では…位置づける` with limited/editorial evidence note (docs page body unfetched; downstream records corroborate).
- Process wording: `Raw` → `告知本文`/`告知本文の日付`; `選択外` removed. Actual source URLs retained.
- AIPerf: wording changed to `本稿の参照範囲ではAIPerfの単独製品面を確認できていない` (avoids existence-negative).
- p6 scope: consolidated to one concise paragraph after §6 deck + short theme row + short claim-boundary sentence; Draft-bound headline and report bounds retained.
- Draft-vs-display deck: distinction preserved explicitly in `source-map.json` (`accepted_draft_deck` vs `sp_md_display_deck`, flags), `author-notes.md`, and preserved r1/r2. Accepted Draft history not rewritten.
- Multi-source structured proposal evidence outside schema payload: `authored-data.json` top-level `proposal_multi_source_selections` (outside `authored_payload`) carries D062/D093 structured primary+supporting selections with source IDs, roles PRIMARY/SUPPORTING, exact URLs, publication/access timestamps, and rendered note/reference URL+date verification all true. Marked proposal evidence only, not runtime authority, not current accepted source change.
- Per-record `selection_notes`: added/corrected for all 130 records in `source-map.json` records and 21 evidence bindings (D062/D093 per-DID clean; 19 exact single-source; 109 accepted exact match).
- Synced `outputs/reader-publication-20261221/SP.md`, `sp/authored-data.json`, `sp/source-map.json`, `sp/author-notes.md`, and this change log; added `r2_sha256` pins to source-map and authored-data.

## Counts / checks

- 9 packages; 130 selected (14 PRIMARY / 116 supporting); 130 notes; 130 references; 15 obligations (2 SATISFIED, 13 LIMITATION incl O13–O15); 5 residual limitations; 4 cross-family dimensions.
- 30 glance rows; 22 narrative sections / 48 paragraphs; 31 timeline rows; 18 synthesis paragraphs; 14 claim-boundary paragraphs; 3 final-summary paragraphs; linked TOC anchors valid.
- 21 current-contract blockers unchanged (first EFF-D094 at `survey_longform_derivation_v2.py:509` → provenance lines 95/102). 21 evidence bindings; 23 supporting/source entries; 30/30 manifest Raws verified; 21/21 card/task SHAs verified; D062/D093 rendered URL+date checks all pass.
- `authored-data.json` remains `PROPOSAL_FOR_FUTURE_SOURCE_SELECTION_NOT_VALID_UNDER_CURRENT_CONTRACT`, `not_claimed_valid: true`, `current_accepted_source_change: false`; no `authored.json`.

## Remaining issues

Current contract still fails closed on 21 records before authored load; 19 selections await future supported reader source selection and D062/D093 remain proposal-only editorial choices (not live authority). p6 display deck differs from accepted Draft deck by disclosed term; generated compatibility unresolved. No runtime/project validation, Git, network, TeX/PDF, approval, or State change; independent review of exact R3 bytes remains required.
