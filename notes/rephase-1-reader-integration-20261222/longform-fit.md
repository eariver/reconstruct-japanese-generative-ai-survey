# Longform integration fit — SP proposal (DATA-only, 2026-12-22)

**Status: author-side DATA proposal and evidence map only. Not a live accepted reader input, not current-contract valid, not semantic/quality/audit/adoption/savings PASS.** Existing 4daf working data, accepted cards/State/Draft, and all prior manuscripts/proposals are unchanged. Inputs: `astra-integration-resolution.md` §§1–5 (controlling), `coverage-witness-report.md`, `reader-authoring-map.md`, `authority-replay-map.md`, R3 `sp/authored-data.json`, `sp/source-map.json`, current `SP.md`, and `sp/r3-erratum.md`.

## Files / pins

- `longform-input-proposal.json` — seven-key R3 `authored_payload` with exact §3 additions. 223,551 B, SHA256 `2e100784cbe72c4f693cc0c15aa4db127e1942cc8a03b96a8f1f250dc614b1b8`.
- `longform-fit-machine.json` — full author-side verification and 16-cell comparison evidence map. 286,503 B, SHA256 `83f9a944deb0a3fda8718011c5fccb32919588094c23773ee5f985c81f3bab77`. No prior file edited.
- Boundary: stdlib data processing only; no Git/readback, project imports, runtime/tests, network, subagents, or product edits.

## Proposal additions (only selected §3 fields)

- **21 `technical_notes[].source_selection`** arrays built from bound accepted card/supplement source IDs, ordered `PRIMARY` then `SUPPORTING`: 19 exact single-source conflicts (one `PRIMARY` entry) plus `EFF-D062` and `EFF-D093`. D062 = PRIMARY `supplement-src-324833e48fd79d22` (SARATHI, `2308.16369`) + SUPPORTING `supplement-src-eef3e7d55c702106` (Sarathi-Serve, `2403.02310`); D093 = PRIMARY `supplement-src-2f561e2e32b9f5f6` (`2509.16941`) + SUPPORTING `supplement-src-da141b8265766ca3` (`html/2509.16941v2`). All 21 `primary_url` values equal the chosen PRIMARY source URL; roles are explicit editorial input, not proof of semantic correctness or live Core authority.
- **p6 package:** `display_deck` exact current `SP.md` line 967 (`素朴な`→`ネイティブ` correction only; accepted Draft deck remains unchanged verification input) and mandatory `deck_qualifier` `{text, discovery_ids}` with the exact current erratum/`SP.md` line 969 text. Qualifier `discovery_ids` = `[EFF-D042, EFF-D046, EFF-D135, EFF-D137, EFF-D164]` covering GPTQ, SparseGPT, BitNet b1.58, MX and provider-measured GGUF clauses.
- **`reference_title` only for EFF-D094, EFF-D145, EFF-D157**, matching the reviewed `SP.md` reference display titles. No author override field exists or is added. D157's `EACL 2026 Findings（会議録、著者情報は取得範囲外）` attribution limitation is moved into the D157 note `limitation`; D157 `reference_title` is `Router-LLM fragility analysis（EACL 2026 Findings、要約範囲）`.
- Diff against R3 authored payload: exactly 27 paths — 21 `source_selection` additions, 3 `reference_title` additions, p6 `display_deck` + `deck_qualifier`, and the single D157 `limitation` move. All other values (including comparison rows) are byte/value-identical in the proposal.

## Verification results

- **130/130 technical notes** present, unique, no missing/extra DIDs; per-package coverage matches source-map and accepted Draft archive (9 packages: 3/19/15/27/11/15/16/3/21). 14 PRIMARY / 116 SUPPORTING.
- **15/15 obligations** preserved (2 SATISFIED: O01/O07; 13 LIMITATION), all 130 selected DIDs in at least one obligation selected union; 15 unique Architecture `(package_id, requirement)` must-cover pairs match the 15 obligation IDs.
- **4 unranked comparison rows** (9/9/11/12 DIDs; all selected); row-only union **25**, whole cross-family synthesis union **28** (paragraphs add `EFF-D024`, `EFF-D143`, `EFF-D145`). The witness §6 wording “union 28” for rows alone is inaccurate; 28 includes paragraphs. p9 purpose and scope notes keep the four-family comparison non-ranked.
- **Source assignments:** 130 primary + 2 supporting = 132 exact accepted URL-DID pairs (131 distinct URLs; one shared URL across D127/D145). All source IDs occur in accepted card statements and all 21 conflict bindings match card/task/supplement/Raw pins. D062/D093 multi-source entries are both retained (no drop).
- **Dates:** all 130 note chronologies match accepted source publication and recorded access dates (0 mismatches); `urldate` is derived from actual `accessed_at`, not publication/event dates. D030 keeps `accessed_at=2026-11-01T17:27:09Z` / `urldate=2026-11-01` (not backdated); D032/D070 event/launch dates remain distinct from access dates. Access `urldate` distribution: 115×2026-09-22, 12×2026-11-01, 3×2026-11-06.
- **New fields only:** verified no package/note/root extra keys beyond the selected contract additions; no author override; comparison rows unchanged.

## Actual gaps — comparison family cells (author-side map in machine)

11/16 cells are fully supported by exact claim/limitation IDs from row DIDs. 5/16 are partial and need citation addition or narrow wording; **prior manuscript and authored rows are not edited here**:

1. **Row 1 DeepSeek — add `EFF-D124` (or narrow text).** `D123`/`D125` cover DSA, CSA2, shared global KV/indexer K, SWA Bounded Replay, FP4 KV. “CSA” and “圧縮KV” are only in selected `EFF-D124 claim-1` (`CSA+HCA hybrid (compressed KV, shared-KV MQA, ...)`), which is not in row1 DIDs. Proposed: add D124 to row1 `discovery_ids` (D124 `limitation-1` preserves per-section scope), or narrow to `DSA、CSA2、共有KV・SWA有界再生・FP4 KV...`.
2. **Row 1 Qwen — add `EFF-D024`+`EFF-D165` (or narrow terms).** Row DIDs support `3xGDN-to-1xQSA`, host n-gram and single MTP (`D029 claim-1`, `D008 claim-1`), but do not expand GDN to “gated delta network” or QSA to “sparse attention”. Expansions are in selected `EFF-D024 claim-2` and `EFF-D165 claim-1` (outside row1 DIDs). Proposed: add D024+D165, or replace expanded terms with `GDN`/`QSA`.
3. **Row 3 DeepSeek — add `EFF-D006` (or narrow text).** `D039 claim-2` says `GLM-5.3-Flash DeepSeek-style MTP serving`, and `D078 claim-1` says `DSpark speculative class`; no row3 DID states DeepSeek model MTP adoption. Selected `EFF-D006 claim-2` states V3 introduces MTP, later reused for target-native speculative decoding. Proposed: add D006, or narrow to `DSpark推測復号クラス`.
4. **Row 4 GLM — narrow wording.** “性能の独立確認はない” is not asserted verbatim; it is limitation-derived (`D128 limitation-1`, `D130 claim-2/limitation-1`, `D131 claim-2/limitation-1`). Proposed: `性能の独立確認は本稿の確認範囲にない`.
5. **Row 4 Qwen — narrow wording.** “独立追試は残る” is not in row4 DIDs; D029 `claim-2` only says `pending harness-bound verification`; D008/D127 limitations record outstanding details. Proposed: `検証は未了である` (do not borrow Kimi D027/D028 replication wording).

## Honest authority / blockers

The current contract still refuses before authored-input load at the 21 conflicted records (first `EFF-D094`) until isolated Core support is implemented and normally validated. New `source_selection`, `display_deck`, `deck_qualifier` and `reference_title` are proposed authored fields only; none is an accepted source/State change, semantic approval, or PASS. The 21 bindings validate membership/metadata, not the semantic correctness of role choices.
