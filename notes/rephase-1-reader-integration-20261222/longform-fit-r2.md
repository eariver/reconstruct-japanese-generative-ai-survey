# Longform integration fit R2 — SP proposal (DATA-only, 2026-12-22)

**Status: author-side DATA R2 proposal and mechanical evidence map only. Not a live accepted input, not current-contract valid, not semantic/quality/audit/adoption/savings PASS.** Controlling `astra-integration-resolution.md` §6 applied; §§1–5 and `consumer-contract.md` §§2–6 read (with §6 controlling). R1 files and all manuscripts/source/State/Draft are byte-intact. No Git, network, project imports, runtime/tests, subagents, product edits or role/archival changes.

## Pins

- Preserved R1: `longform-input-proposal.json` 223,551 B `2e100784cbe72c4f693cc0c15aa4db127e1942cc8a03b96a8f1f250dc614b1b8`; `longform-fit.md` 7,268 B `a5ad24a9480ff9ec7adf6c535903cc9ca8dc7d4796965c7399efb31d6d2b0f18`; `longform-fit-machine.json` 286,503 B `83f9a944deb0a3fda8718011c5fccb32919588094c23773ee5f985c81f3bab77`.
- New R2: `longform-input-r2.json` 223,592 B `0947cf7ede5b067d9e74e1ad54e3e6b819564ed26b1041862451f48b54f95af8`; `longform-fit-r2-machine.json` 118,084 B `2b9f8b6317e0e22423716efd41f4ee5847175001682a364f101925bbe61172c1`.

## Explicit R2 diff (6 paths / 5 cells; nothing else changed)

1. Row 1 Qwen text: `ゲート付き差分ネットと疎な注意` → `GDNとQSA` (use acronyms where row sources do not expand them).
2. Row 1 DeepSeek `discovery_ids`: insert `EFF-D124` after `EFF-D123` (adds exact CSA/compressed-KV/shared-KV MQA evidence; text unchanged).
3. Row 3 DeepSeek text: `複数トークン予測の文書` → `V3報告の複数トークン予測` (proper V3 attribution).
4. Row 3 DeepSeek `discovery_ids`: insert `EFF-D006` after `EFF-D039` (selected V3 MTP evidence).
5. Row 4 GLM text: `性能の独立確認はない` → `性能の独立確認は本稿の確認範囲にない` (limitation-scoped narrowing).
6. Row 4 Qwen text: `独立追試は残る` → `検証は未了である` (matches pending-verification statement; avoids borrowed Kimi replication language).

## Preserved controls (rechecked on R2)

- 130/130 technical notes identical to R1; 15/15 obligations (2 SATISFIED O01/O07, 13 LIMITATION; all 130 selected covered; 15 unique Architecture must-cover pairs).
- 21 `source_selection` arrays preserved (19 exact single; D062 PRIMARY `supplement-src-324833e48fd79d22` + SUPPORTING `supplement-src-eef3e7d55c702106`; D093 PRIMARY `supplement-src-2f561e2e32b9f5f6` + SUPPORTING `supplement-src-da141b8265766ca3`).
- p6 `display_deck` equals current `SP.md` line 967; `deck_qualifier` text equals exact current erratum/`SP.md` line 969 and source-map `p6_scope_boundary`, discovery_ids `[EFF-D042,EFF-D046,EFF-D135,EFF-D137,EFF-D164]`.
- `reference_title` only D094/D145/D157 preserved; D157 attribution limitation remains in note limitation; no author override field.
- All 130 source/date/chronology checks re-pass (0 issues; actual access dates vs publication/event dates preserved, including D030 2026-11-01).

## Row sizes and comparison unions before → after

- Row sizes: `[9, 9, 11, 12]` → `[10, 9, 12, 12]`.
- Row-only union: **25 → 26** (adds EFF-D124; EFF-D006 was already in row 2, so it does not increase the union).
- Whole comparison union (4 rows + 2 paragraphs): **28 → 29** (adds EFF-D124; paragraph-only DIDs remain EFF-D024/EFF-D143/EFF-D145).
- Added to rows: EFF-D006, EFF-D124; no row DIDs removed.

## All 16 cells checked (explicit map in machine)

All **16/16 FULLY_SUPPORTED** against actual selected statements, with positive claims and limitations separated (machine has exact `discovery_id:statement_id`, evidence class, source IDs and text for every cell). Corrected five:

- **Row 1 Qwen:** positive `EFF-D008:claim-1` (51B host n-gram), `EFF-D029:claim-1` (3xGDN-to-1xQSA, host-offloaded n-gram, single MTP layer); limitations `EFF-D008:limitation-1`, `EFF-D029:limitation-1`.
- **Row 1 DeepSeek:** positive `EFF-D125:claim-1` (DSA), `EFF-D124:claim-1` (CSA+HCA, compressed KV, shared-KV MQA, SWA branch), `EFF-D123:claim-1` (CSA2, shared global KV/indexer K, SWA Bounded Replay, FP4 KV); limitations `EFF-D125:limitation-1`, `EFF-D124:limitation-1`, `EFF-D123:limitation-1/2`.
- **Row 3 DeepSeek:** positive `EFF-D056:claim-1/2`, `EFF-D065:claim-1`, `EFF-D064:claim-1`, `EFF-D078:claim-1`, `EFF-D039:claim-1/2`, `EFF-D006:claim-2`; limitations `EFF-D056/D065/D064/D078/D039/D006 limitation-1`. D006 claim-2 is PRIMARY_FACT with subject `deepseek-v3-report`; R2 text attributes MTP to V3 report. D039 claim-2 remains scoped to GLM-5.3-Flash DeepSeek-style MTP serving; no all-DeepSeek claim.
- **Row 4 GLM:** positive `EFF-D128:claim-1`, `EFF-D130:claim-1/2`, `EFF-D131:claim-1/2`; limitations `EFF-D128:limitation-1`, `EFF-D130:limitation-1`, `EFF-D131:limitation-1`; narrowed wording is limitation-scoped (no positive claim treated as proving absence).
- **Row 4 Qwen:** positive `EFF-D008:claim-1`, `EFF-D029:claim-2`, `EFF-D127:claim-2`; limitations `EFF-D008:limitation-1`, `EFF-D029:limitation-1`, `EFF-D127:limitation-1`; `検証は未了` supported by D029 claim-2 pending harness-bound verification plus limitations.

Other 11 cells unchanged from R1 and rechecked fully supported (explicit maps in machine).

## Supporting rows / rendering / dates / material conflicts

- **D062 supporting:** title `Taming Throughput-Latency Tradeoff in LLM Inference with Sarathi-Serve (Agrawal et al.)` — no controls/backslash/braces/raw URL, no `tex_escape` mapped chars; safe under existing `render_bibliography` prechecks. Dates preserved: published `2024-03-04T18:47:08Z`, accessed `2026-09-22T14:00:00Z`, urldate `2026-09-22`; chronology retains both 2023-08-31 and 2024-03-04.
- **D093 supporting:** title `SWE-Bench Pro full text v2 (results: public/commercial splits, frontier <45% Pass@1)` — no controls/backslash/braces/raw URL; `%` is escaped by existing `tex_escape`; literal `<` is not mapped (not a TeX control sequence; font rendering not runtime-tested); passes existing prechecks. Dates preserved: published `2025-09-21T06:28:17Z`, accessed `2026-09-22T14:00:00Z`, urldate `2026-09-22`; chronology retains both identity/v2 and access.
- **Material conflict (§6 vs consumer line 109):** controlling §6 forbids inheriting the primary entity organization for related works. D062/D093 accepted source entries have no verified source-specific organization field; supporting bibliography author must be `Unknown` unless verified source-specific attribution is supplied later — do not inherit `Microsoft Research` / `Scale AI et al.`. No authored author override field added.
- **Surface note visibility:** supporting sources must appear once each in bibliography and visibly in their note via consumer §3.2 variant B (`note_supporting_url_label` only extended surface); this DATA packet does not change surface/schema.
- No remaining cell gaps or unsupported sources/claims. Current contract still fails closed on the 21 mismatch records until isolated Core implementation/validation; this R2 packet is DATA only, not accepted input/PASS.
