# SP r2→r3 change notes — minor prose-only, no new claims/IDs

Basis: root `astra-working-resolution.md` §12 + independent SP R2 `READY_FOR_NORMAL_WRITER` (no fresh full 130 reread needed for spelling fix) + W34 failure diagnosis SP DIRECT R==E so exact W34 mismatch not applicable. R2 preserved byte-exact (proposal 48302B `e8808d32…`, readable 36848B `d2cb7e6d…`). R3 is NEW versioned packet only: proposal 48299B `4ffea597…`, readable 36848B `7316aad6…`, this file. No new DID/HOLD/acquisition/source/runtime/live placement/validator/import/Git writes/network/subagents. Do NOT repair Core or run W34.

## Exact JSON diff (allowable text/prov only)

Runner provenance truthful R3 (no fake author/root review row):
- R2 `general-authoring-proposal-sp-r2` / `2026-12-06T05:52:55Z` / `sp-proposal-r2-20261206`
- R3 `general-authoring-proposal-sp-r3` / `2026-12-06T12:47:49Z` / `sp-proposal-r3-20261206`
- Provider/model UNEXPOSED unchanged (no exposed identity invented).

Block text only (5 blocks, same IDs/modes/DIDs/types, no new claims):
- `p3-moe/p3-systems` PARAGRAPH: „専門家が札を選ぶ方式は“ → „専門家がトークンを選ぶ方式は“ (D133/D134 Expert Choice token-choice, token unit spelling, claim/lim unchanged, same-package support already in R2 deck/body).
- `p2-scaling-adaptation/p2-optimizer-data` PARAGRAPH: „告知の記録がある起点の告知になり“ → „告知の記録がある起点になり“ (remove duplicate 告知, D009 dated ancestor meaning unchanged).
- `p4-attention-engram/p4-qwen` PARAGRAPH: „混合や ホスト側の n 品目表“ → „混合やホスト側の n 品目表“ (remove half-width space, host→ホスト already katakana from R2, meaning unchanged).
- `p6-precision-local/p6-port` PARAGRAPH: „行っていない。 ホスト側の表“ → „行っていない。ホスト側の表“ (remove half-width space after 。, meaning unchanged).
- `p9-capstones-measurement/p9-capstones` PARAGRAPH: „疎な注意と ホスト側の表“ → „疎な注意とホスト側の表“ (remove half-width space, meaning unchanged).

No deck/headline/synthesis/ID/mode/type changes. Deck DIDs unchanged (p2 8 / p3 5 / p4 5 / p5 5 / p6 7 / p7 5 / p9 4 + p1 3 / p8 3). Headlines unchanged 9. Synthesis THEMATIC 4 keys unchanged, `publication_payload {}` unchanged. No `deck_ref_mode` key added (CLAIMS default preserved).

## Counters (actual paths, no hand typos)

- Packet: `notes/rephase-1-drafting-synthesis-20261206/sp-draft-input-proposal-r3.json` 48299B `4ffea5978e941f1dec4815dd8e6cd4e583b8baf091dbd21255588f3a01ac9376`
- Readable: `notes/rephase-1-drafting-synthesis-20261206/sp-draft-readable-r3.md` 36848B `7316aad6a47c4645674b0687dab733c5730f8271ae0169147f44ee6af0a2ef2a` (mechanical, R1/R2 preserved)
- R2 preserved: proposal 48302B `e8808d32…` / readable 36848B `d2cb7e6d…` / coverage-r2 / read-scope-r2 / change-notes-r2 (no edits)
- R1 preserved: proposal 48111B `c21c4c0c…` / readable 36701B `554e94c1…` / coverage 21053B / read-scope 10786B / report 8820B (no edits)
- Kept: 9 pkgs / 61 blocks (9H+52F) / 130 DIDs in blocks (missing/extra/HOLD 0, PRIMARY 14 placed p4×5/p5×5/p6×1/p7×1/p9×2, SUPPORTING 116 background-only) / 15 obligations (O10/O13/O14/O15 as LIMITATIONS, no autoSAT) / 199 bounds (5/23/20/37/16/25/23/15/35)

Tool: `apply_patch` unavailable, used stdlib exact derivation for R3 JSON + mechanical readable (docs-only, not project writer), `write` for this file (disclosed); scratch `/tmp/opencode/sp-r3.json` only. No Core repair, no W34 replay.

## Remaining for independent scope review

Fresh complete-prose reread not needed for this spelling fix per root §12 + SP R2 review nonblockers (same claim/lim ranges, natural Japanese preserved, proper technical names preserved). Operation preparation (live copy + parent/plan + SAME DATA preflight) is separate packet/runtime work below; no actual writer child until root + independent scoped plan review dispatch.
