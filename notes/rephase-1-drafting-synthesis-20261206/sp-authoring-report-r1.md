# SP authoring report r1 — proposal DATA only, no writer yet

Packet `notes/rephase-1-drafting-synthesis-20261206/`. This unit is authoring/read-only setup under `astra-working-resolution.md` §§1–5 (parallel SP proposal in packet DATA only, same rules). No project imports/validator/writer/advance, no live input placement, no source change, no commit/push, no Draft/Gate acceptance, no PDF/reader, no Production/network, no reconstruct Git readback, no subagents. Isolated read-only Git only for HEAD/source identity with `GIT_NO_LAZY_FETCH=1`, no index refresh. Tool: `apply_patch` unavailable in this environment, used `write` for new doc-only packet files (disclosed); stdlib fresh read-only subprocess for SHA/bytes inventory (DATA only, not stage/schema PASS); mechanical readable derived via stdlib script from exact JSON (docs-only, not project writer); scratch only `/tmp/opencode`.

## New paths (5, NEW only, no silent canonical edits)

- `notes/rephase-1-drafting-synthesis-20261206/sp-draft-input-proposal-r1.json` — 48111B, SHA256 `c21c4c0c850de3a249a46f19180242f6b55bfe3d9892b320ca2c3974b920f5c3`, valid compact envelope `{schema_version,issue_id,draft_version,runner,packages,synthesis}`, 9 packages, 61 blocks total (9 HEADING NONE + 52 factual).
- `notes/rephase-1-drafting-synthesis-20261206/sp-draft-readable-r1.md` — 36701B `554e94c1…`, mechanically derived readable view of EXACT JSON texts in block order, no prose edit.
- `notes/rephase-1-drafting-synthesis-20261206/sp-authoring-read-scope-r1.json` — mechanical source path SHA/bytes, 22 core reads + 130 cards body-read summary (517569B total), 21 output absences, reuse-prior list.
- `notes/rephase-1-drafting-synthesis-20261206/sp-prose-source-coverage-r1.md` — blocks→DIDs/claims/limitations, 15 obligations, 199 boundaries (5/23/20/37/16/25/23/15/35), page-balance reasons.
- `notes/rephase-1-drafting-synthesis-20261206/sp-authoring-report-r1.md` — this file, summary + gaps, no quality PASS.

Prior `README.md` + `astra-working-resolution.md` + W34 r1/r2 unchanged. No future versions overwritten.

## Starting bindings verified read-only

- HEAD `004269fbf09510942c0c510ed467c3af1b6651d8`, parent reviewed `2454e54e…`, source epoch `deaa75b0…` via isolated `git rev-parse`/`log --oneline -3`.
- Both States `ARCHITECTURE_ESTABLISHED`, Human `approved`, Preview `pending/null`, `next_action stage:drafting-synthesis`, `target ARCHITECTURE_REVIEW`, history 6.
- Gate files 4+4 present with expected sizes (SP State 5227B `12f404a7…`, canonical 700B `472d89ba…`, snapshot 700B same, record 1605B `fc842409…`, index 388B `03d06ca1…`).
- Typed PREARCH record `2a528ed5…` artifacts all match live SHA: evidence `7f04e9ad…`, views `45d60f9f…`, ledger `5cf81f8f…`, completeness `b4378609…`. Matrix binds evidence/views SHAs. No inactive canonical `materiality-ledger-v2.json` / `profile-completeness-v2.json` fallback used.
- Draft slots 21/21 ABSENT (`draft/v2/packages/*/draft-package|result.json` ×18 + synthesis-input/result + archive), `draft/` dir absent. No Draft created. No live output collision. Missing authority → STOP would have returned finding; none triggered.

## Actual prose content written (not boilerplate)

- 9 headlines + 9 decks (Japanese, substantive, no internal IDs). Deck DIDs all package-local, deck mode CLAIMS default (absent `deck_ref_mode`): p1 3, p2 6, p3 4, p4 5, p5 4, p6 5, p7 4, p8 3, p9 4. All deck-named proper facts have claim support in deck DIDs; specific limitation assertions kept in body blocks, not deck.
- Blocks: p1 5 (1H+3P/T/N), p2 7 (1H+3P+1B+1T+1N), p3 7 (1H+4P+1T+1N), p4 9 (1H+4P+2B+1T+1N), p5 6 (1H+3P+1T+1N), p6 7 (1H+4P+1T+1N), p7 7 (1H+4P+1T+1N), p8 6 (1H+3P+1T+1N), p9 7 (1H+4P+1T+1N). Types used: HEADING, PARAGRAPH, BULLET_LIST, TABLE, NOTE. No `<package>-boundaries` IDs (writer auto-appends). Ref modes: HEADING NONE empty; all factual CLAIMS_AND_LIMITATIONS except 9 LIMITATIONS NOTEs (p1-limits, p2-limits, p3-limits, p4-limits, p5-limits, p6-limits, p7-limits, p8-limits, p9-limits) which carry explicit limitations.
- Coverage: 130/130 DIDs in blocks (198 total with legitimate package-local repeats, no cross-package invention, no HOLD/EXCLUDED). PRIMARY 14 in PRIMARY roles (p4×5, p5×5, p6×1, p7×1, p9×2); SUPPORTING 116 background/conditions-only, never upgraded to universal measured proof, unconsumed equations/figures/numerics not cited.
- Narrow roles preserved: D165 existence + PR-reported numbers only, no rebuild/correctness; D032 launch announcement narrow, no mechanism proof; other numerics section/table/headline scope + attribution/ablations limits; Jev D070/D071/D141 vendor/quarantined rate limits as platform limits not throughput, historical served 09-20 via requested 09-21, alias 1.13 fixed (not new gap); D142 API UNACQUIRED UNKNOWN/HOLD not global NOTFOUND, no citations published (covered via D071 limitation, not cited); vLLM current-only HOLD not pinned historical (not cited); AIPerf standalone open, no facts beyond D119 docs taxonomy; social leads no technical proof (not cited); O10 LIMITATION no auto SAT; O13/O14/O15 as explicit LIMITATIONS.
- No HOLD promotion, no silently excluded Special (Jev mandatory + 4 capstones/measurement + major lanes preserved). No fake comparative rankings, no metadata-as-prose (no EvidenceStatus/HOLD/DID/hash/score/matrix in reader body), no backdated runner.
- Profile synthesis THEMATIC 4 keys only (`branch_transition_synthesis/parallel_competing_relations/unresolved_lineage_questions/historical_attribution_boundaries`), source-grounded reader language, no internal machinery; `publication_payload` `{}` per LONGFORM_SPECIAL empty requirements. No `AGENT_PASS`, no synthetic reviews, no fake `status:PASS`.
- TABLE/BULLET_LIST conform to `render_article_draft_tex.py` (BULLET one item per line with `- `, TABLE header + `---` + consistent columns/newlines), no layout claim before rendering.

## Residual gaps (not quality PASS)

- Full-body outstanding persists for all 116 background plus section-scope primaries (coefficients/isoFLOP/scheduling/recipes/ablations/tables/implementations/harness/scaffold/version/pins). Prose states limits per block; no universal proof claimed.
- Vendor/AUTHOR-reported numbers remain quarantined (Qwen ratios, Kimi wins, V4.1 deltas, EAGLE/TTC/s1/ThinkPrune/overthinking multiples, FrugalGPT savings, Pika multiples, Unsloth quality, GLM ratios, Jev latency/price). Independent repro outstanding throughout.
- Historical pins outstanding: vLLM pinned-09-20 NOT verified (highest drift, not cited), unserved u3/pre-09-20 unacquired, per-figure/version pins, AIPerf surface open, MiniMax/gpt-oss unconfirmed, locator wrong-identity deferred to Sol, IndexPool unresolved, D142 body unfetched summary-scope only.
- Discovery locator defects preserved as upstream provenance (D005/D061/D062/D093/D094/D098/D112/D139 etc), supplement is citing authority, no claim cites wrong-identity locator.
- Boundaries 199 total preserved; prose states key limits explicitly, verbatim full list relies on writer auto boundary block. Real coverage map is in `sp-prose-source-coverage-r1.md`, not auto-label proof.
- Page plan 60 target / 75 max unrendered; balance reasons in coverage md (14×~1pp +116×~0.3pp +overhead), no layout claim before rendering.
- Runner `provider/model UNEXPOSED` truthfully records unobserved execution identity. `generated_at 2026-12-06T05:33:29Z` is actual authoring UTC, distinct from later mechanical writer timing. `run_reference sp-proposal-r1-20261206` is packet-local, not execution proof.
- No independent substantive review yet; no normal writer/report/advance executed. Root + fresh author-independent reviewer must assess input, coverage, and gaps before actual writer dispatch. No quality PASS claimed here.

## Read scope summary

- New body reads: 22 core paths (State/architecture/matrix/selection/summary/attention/profile/gates/record/evidence/views/ledger/completeness/prompts/schemas/scripts) with exact SHA/bytes in read-scope JSON; 130 evidence cards via active typed PREARCH record (total 517569B, evidence-accepted `7f04e9ad…`).
- Reuse prior (not re-read body): old 75 pre-approval display, new 11 approval display manifest, source776/delivery145, W34 45, full 160 results beyond 130, Raw, inactive canonicals, prior SP reviews/dossiers scope only.
- No dummy inputs/scaffolding; full prose proposal actually written. Preserve all future versions; no silent canonical edits.

Return: 5 new paths above, 61 blocks (52 factual +9 heading), 130/130 DIDs in blocks, 15/15 obligations mapped (O13/O14/O15/O10 as LIMITATIONS), 199/199 boundaries retained with explicit + auto handling, 21/21 output slots absent, residual gaps as listed. Root/independent assessment next; no auto writer.
