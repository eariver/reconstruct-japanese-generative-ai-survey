# Independent author-separate route implementation review — 2026-12-24

**Verdict: `CHANGES_REQUIRED`.** The new reader surfaces, scanner, longform deck/qualifier and selection paths are substantially implemented and the reported focused synthetic tests pass, but there are concrete blockers before freeze/shipping: non-portable test dependencies on ignored reconstruct paths, a Weekly archive/draft exact-correspondence gap that the `reader_body` path still bypasses, and an Evidence content-bridge authority gap where caller-supplied `root_records` are validated without being bound to the accepted root JSONL path/SHA. Several lower-priority authority and evidence gaps are also recorded below.

## 1. Scope and boundary

Read-only, author-separate implementation review of the explicit source diff in
`.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work` against the preserved 4daf copy, limited to the agreed reader-repair surface:

- changed source: `schemas/reader-surface-input-v2.schema.json`, `schemas/longform-reader-input-v2.schema.json`, `scripts/survey_evidence_v2.py`, `scripts/survey_weekly_derivation_v2.py`, `scripts/survey_weekly_semantic_publication_v2.py`, `scripts/survey_longform_derivation_v2.py`, `scripts/survey_longform_generated_v2.py`, `scripts/survey_reader_surface_gate_v2.py`;
- new focused tests: `tests/test_reader_integration_weekly.py`, `tests/test_reader_integration_longform.py`, `tests/test_reader_integration_scanner.py`;
- controlling documents: `notes/rephase-1-reader-integration-20261222/astra-closeout-resolution.md`, `astra-integration-resolution.md`, `consumer-contract.md` (corrected 29,555-byte version), `independent-integration-review.md` WITH §7 correction, and `notes/rephase-1-reader-repair-20261223/astra-resolution.md`.

No project imports, test/runtime execution, TeX/PDF build, network, reconstruct Git, State/accepted-data edits, or new execution evidence were produced. Source/data checks used read-only source inspection, isolated candidate-work Git metadata, and stdlib JSON/AST reads; the actual-data scanner check in §4 is a static pattern check, not a test run. The parallel `scripts/survey_versioned_renewal_source_v2.py` edits were observed but deliberately not reviewed or rejected. One untracked `scripts/__pycache__` directory observed from parallel activity was removed during inspection; no tracked source file was changed.

Pinned inputs read (bytes/SHA256):

| input | bytes | SHA256 |
| --- | ---: | --- |
| `astra-closeout-resolution.md` | 6,448 | `b1dfa26667253e9d737a27a7960fab6b6c9a73e9b357aff1558c8afcc6714a78` |
| `astra-integration-resolution.md` | 14,999 | `4e5b38e95f36bf15ec74e9cd79224540e08b88bd51d71f80e8f9dfe6c164e841` |
| `consumer-contract.md` | 29,555 | `c098cce43fa57eb2682f863579a8fb9ce68f99ee625627fcd96ebafcffe2303d` |
| `independent-integration-review.md` | 21,938 | `6adc497aac9565965956ecdeb0284abd5d6c2454bfa9b98cab0dd5a57430284a` |
| `weekly-input-r2.json` | 103,295 | `f3fe96fea26d0786c7dd262654674dcb4a601db9d7cdc25167e39880c4e735fb` |
| `longform-input-r2.json` | 223,592 | `0947cf7ede5b067d9e74e1ad54e3e6b819564ed26b1041862451f48b54f95af8` |
| `setup.md` | 4,856 | `86c69f58eb66b3797c7ef4940e5d00a60c9393620c5baacae81bf29b4ea739e2` |
| `astra-resolution.md` (repair) | 2,269 | `2dae08cb0941eff5f338b17493a8dca14de416d33902f7a47c3f3cb4a8d7fbfb` |

Reviewed candidate-work source pins (bytes/SHA256):

| file | bytes | SHA256 |
| --- | ---: | --- |
| `schemas/reader-surface-input-v2.schema.json` | 7,192 | `cea487fe781e39d92ce652e44ae6eefcdb7d9eff7e171e1efcbe2536be7a2441` |
| `schemas/longform-reader-input-v2.schema.json` | 11,117 | `5ec24c97614c8fc2bf1a85b1d48fb68657fbf0d3cbc6a6a6f04d284a5df17de1` |
| `scripts/survey_evidence_v2.py` | 168,886 | `676264ca08ee3d97f80c2e10dd8e756fc9cf4c43bbca4ef7f06ca466d98fd4f4` |
| `scripts/survey_weekly_derivation_v2.py` | 115,297 | `2a6cb11521ce6838ce31f22169b9299f4cbfb81194eaf950f2be3a1c1c0951c2` |
| `scripts/survey_weekly_semantic_publication_v2.py` | 10,386 | `753147221d8f35add039d3a0476399633e8040430ac6492d677ff3fbd92ef92b` |
| `scripts/survey_longform_derivation_v2.py` | 101,673 | `fb85e9751dc1e0365c03f0edec4e0310227c32da5983cc4ecbefae861593a97b` |
| `scripts/survey_longform_generated_v2.py` | 48,833 | `545ed5f2db3257cdba21b3539e93968ab771343282343c8014157c57141ba9c1` |
| `scripts/survey_reader_surface_gate_v2.py` | 116,372 | `1fda4ed21405a21fb3d2dc5ff2529cca2d658debb993e8cf37591294ad612923` |
| `tests/test_reader_integration_weekly.py` | 41,303 | `8791683c984e930b2f18b66091d00c9b6b23baa101150e0784415849f59c7e6a` |
| `tests/test_reader_integration_longform.py` | 63,145 | `44a21d6682dc098180dc387120d0d4c8a855e35084df5bd87b8451e236ce629e` |
| `tests/test_reader_integration_scanner.py` | 22,203 | `041d204efef72c52abc2feb9b6f89e77c786b8245e7effcf53350e5583f3bc42` |

## 2. Findings requiring correction

### F1 — P1 blocker: focused tests depend on ignored reconstruct paths and are not a self-contained shipping test suite

- `tests/test_reader_integration_weekly.py:22-29` hardcodes the absolute author-workspace paths `/home/eariver/git/reconstruct-japanese-generative-ai-survey/notes/rephase-1-reader-integration-20261222/weekly-input-r2.json` and `.rephase-1-editorial-runtime/.../candidate-work`. `ACTIVE_W34` is unused, but `R2_PATH` is loaded at line 153.
- `ReaderIntegrationWeeklyR2Tests.setUpClass` (`:144-166`) skips only when `cls.src / "production-state.json"` is absent. The candidate-work checkout itself tracks `sources/2026-W34/production-state.json` (while `notes/` and `.rephase-1-editorial-runtime/` are ignored), so a normal checkout of the tracked source with the ignored `notes/` absent passes the skip check and then raises `FileNotFoundError` at `core.load_json(R2_PATH)` (or later missing working Draft files). A source-only checkout that excludes `sources/` silently skips the two actual-R2 tests instead of supplying fixture coverage.
- `tests/test_reader_integration_longform.py:874-880` derives `reconstruct = Path(__file__).resolve().parents[4]` and reads `notes/rephase-1-reader-integration-20261222/longform-input-r2.json`. On a shallow checkout `parents[4]` raises `IndexError`; on a normal checkout it either skips the actual-R2 class or reads an ignored external file, never a packaged fixture capability. The active draft/checkpoint/source files it then loads are likewise ignored working data.
- `_active_root()` (`tests/test_reader_integration_weekly.py:32-36`) uses `JGAS_READER_REPAIR_ACTIVE_ROOT` or the checkout root, assuming untracked working Draft data.

**Correction:** remove absolute user paths, `parents[4]`, and dependence on ignored `notes/`/`.rephase-1-editorial-runtime/` working data from the shipped tests. Put the R2 inputs/needed fixture data in an explicit test-owned fixture capability inside the delivered source tree (or generate equivalent synthetic fixtures), and gate actual-data checks with a clear declared capability that cannot raise on a normal clone. Add a collection/smoke check in a clean source-only checkout and verify every new test either runs or skips by an explicit fixture check, with no `IndexError`/`FileNotFoundError` and no silent loss of intended coverage.

### F2 — P1 blocker: Weekly `reader_body`/build path still bypasses exact Draft archive correspondence

Contract §1 requires complete Draft package/result/archive correspondence, rejecting missing, extra, duplicate, swapped and cross-package identities and rederiving original deck/block refs. Longform has `_validate_archive_authorization` (`scripts/survey_longform_derivation_v2.py:1069-1077`, called at `:1843`). Weekly has no equivalent and the reader-body route does not repair the gap:

- `scripts/survey_weekly_derivation_v2.py:1952-1954` builds `spec_by_id = {row["package_id"]: row ...}`; duplicate archive package IDs silently overwrite and archive-only packages are ignored.
- `:1960-1976` only looks up architecture packages in that map; there is no exact package/row count or set equality check.
- `:1523-1560` iterates only `result["blocks"]`, builds `spec_blocks` as an overwriting dict (`:1534`), checks result blocks against spec blocks, but never rejects archive-only extra blocks, duplicate archive block IDs, or runs `citation_refs.refs` over every archive block/deck. The `reader_body` branch at `:1568-1572` returns after this loop.
- The new actual-R2 negative tests (`tests/test_reader_integration_weekly.py:333-495`) cover result deck/block drift, package coverage, selection status and classifier failures, but not extra/duplicate archive package or block identities, or an archive-only cross-package block.

**Correction:** add a shared weekly archive authorization check before `build_reader_input` projection (both legacy and `reader_body` paths) mirroring longform: exact Architecture package set/count/no duplicate archive package; exact archive/result block set per package with unique block IDs and explicit CLAIM_BOUNDARY handling; `citation_refs.refs` validation for every archive deck/block and cross-package rejection; package identity agreement across plan/spec/package/result. Add negative tests for extra archive package, duplicate package ID, extra archive block, duplicate block ID, and archive-only cross-package DID; verify refusal before writes and unchanged legacy behavior for valid archives.

### F3 — P1 blocker: Evidence content bridge treats caller-supplied `root_records` as authority without binding them to the accepted root JSONL (and does not independently validate the accepted Discovery marker)

- `scripts/survey_evidence_v2.py:994-1055` (`resolve_evidence_screening_basis_content`) accepts `root_records` and `root_path` from the caller. It passes the caller list to `_validate_evidence_acceptance_content` (`:1015-1017`), to `screening._validate_screening_acceptance_content` (`:1025-1027`), and to `_normalize_screening_effective_basis` (`:1046-1048`). It compares only the `root_path` *path* to `bound_root` (`:1021-1024`); it never reads `bound_root` and never verifies `root_records` equal the JSONL records. `screening._resolve_effective_discovery_basis_content` validates expansion against the caller list and only uses `root_path` for path identity / DIRECT SHA, so a caller can supply altered self-consistent root records while pointing at the genuine accepted root file.
- `_bind_evidence_screening_artifacts` (`:846-904`) loads the canonical accepted Discovery marker (`:894-903`) and checks only `issue_id`, root path/root SHA and path equality; it does not verify marker schema, `records`, `graph_sha256`, or `x_source_intake` content, nor does it accept/check an expected marker SHA from a checkpoint/session. The live bridge (`resolve_evidence_screening_basis`, `:933-991`) gets root records from the resolver and screening validation stronger, but the detached content bridge does not establish the same accepted-root proof.
- The only new negative for this area (`tests/test_reader_integration_weekly.py:481-495`) removes one root record and expects an expansion error; it does not test forged self-consistent `root_records` against the genuine accepted root path, or altered marker/root proof.

**Correction:** after `_bind_evidence_screening_artifacts` returns `bound_root`, read and validate the accepted root JSONL from that bound path and require exact equality with caller-pinned records (or make the bridge read records itself), then pass those authoritative records to the content validators and return them; add an explicit session/checkpoint expected marker SHA or validate the marker with the existing state-free Discovery acceptance validator, failing closed on mismatch. Add negative tests for (a) self-consistent forged root records differing from the bound JSONL, (b) wrong/mismatched marker root path/SHA, and (c) altered marker content.

### F4 — P2: Longform base-source selection accepts non-task source IDs via URL/source-class fallback and binds incomplete metadata

`scripts/survey_longform_derivation_v2.py:492-534` (`_validate_selected_source`):

- For supplement sources the task-bound manifest/metadata checks are thorough.
- For base sources, `:519-525` checks only URL and `source_class` when `source_id` is a key in `evidence._discovery_task_sources(task)`, and `:526-534` accepts a card source whose `source_id` is **not** in that task map if its URL and `source_class` uniquely equal one task source. That fallback admits a card source ID that is not explicitly bound to the accepted task, contrary to contract §3 (“same accepted task, card, supplement and Raw, including its own metadata, source ID and supporting statements”). It also does not compare title/published/accessed metadata when present.
- Actual R2 selects only supplement sources (all 21 explicit selections are `supplement-src-*`), so this path is not triggered in the reported real-data tests, but it is a false-authority route for any future base-source mismatch selection.

**Correction:** require exact task membership (`source_id in base_sources` or task supplement IDs) with no URL/class fallback; compare the task-bound metadata fields required by the accepted source record; add negatives where a foreign/renamed source ID shares the primary URL/class and where a task source's metadata differs.

### F5 — P2: Longform surface validator is not in lockstep with new citation/qualifier shapes; Weekly validator allows uncited bibliography rows

- `scripts/survey_longform_derivation_v2.py:1589-1658` only checks bibliography global key uniqueness/primary-first/supporting-key pattern, label presence iff supporting rows, and unique nonempty `deck_qualifier.discovery_ids`. It does not verify qualifier IDs are a subset of that package's approved/selected DIDs, nor that package/note/cross/qualifier `discovery_ids` resolve to bibliography rows. `render_main` only fails on missing keys when `_cite` runs; a cross-package DID with an existing bibliography key can pass validation and render. Consumer contract §6 says validators/scanners/renderers/closure checks stay in lockstep; builder enforces allowed IDs, but the surface readback validator does not.
- `scripts/survey_weekly_derivation_v2.py:1600-1717` validates citations resolve to rows, but does not reject bibliography rows for uncited DIDs (no equality check between cited DIDs and bibliography DIDs), despite “an uncited row cannot generate a bibliography item”; it also does not enforce supporting row order beyond primary-first.

**Correction:** add derivation-context checks for qualifier IDs/package membership and citation resolution in longform validation (and/or keep the surface validator able to check cited ID membership); in Weekly track the union of cited IDs from deck/package/community blocks and require the bibliography DID set equals it (plus ordering rules already produced by the builder). Add positive/negative readback tests.

### F6 — P2: Weekly writer publication freshness check ignores `records`/accepted refs; subject and identifier outputs use pre-freshness records

`scripts/survey_weekly_semantic_publication_v2.py:177-182` re-derives `fresh_context` and compares only `fresh_context["surface"] != surface`. Later `subject = _subject_entity_binding(surface, context["records"])` (`:219`) and `_identifier_tokens(surface, context["records"])` (`:226`) still use the initial context's records. If accepted source/record fields used by the subject binder (`materiality`, `status`, `source_accessed_at`) or accepted refs drift while the projected surface bytes remain equal (the surface bibliography does not carry those fields), the freshness check passes and stale records are written. Contract §5 requires rechecking input/source freshness at publication.

**Correction:** compare `fresh_context["records"]`, `fresh_context["accepted_refs"]` (and relevant authored/state refs) with the initial context, use the fresh context for subject/identifier outputs, and add a drift test where record metadata changes while surface bytes remain identical, requiring refusal with zero publication writes.

### F7 — P2: Test-evidence coverage gaps for actual R2 scanner/live PREARCH paths

- New actual-R2 tests do not feed the generated surfaces through `survey_reader_surface_gate_v2.scan_structured_reader_surface`: Weekly actual test (`tests/test_reader_integration_weekly.py:244-331`) builds/renders/validates and checks subject/token counts but never scans; Longform actual test (`tests/test_reader_integration_longform.py:994-1194`) renders/validates/checks heading syntax but never scans. Scanner tests (`tests/test_reader_integration_scanner.py`) are synthetic payloads only. Static inspection of the actual R2 visible fields, Matrix titles, selected entity/source titles against the shipped lexical patterns found no blocking match (the only internal-path matches were unselected W34 c092/c093 entity URLs, correctly outside the projected selected union), so no concrete scanner refusal was found in current data, but the generated-surface scan regression is unexercised.
- No test exercises live `load_derivation` on the actual PREARCH W34/SP State. Weekly notes (`notes/rephase-1-reader-repair-20261223/weekly/integration-notes.md:87-88`) disclose that actual full live W34 load was not completed; the actual-R2 weekly test uses the content bridge/projection helpers and the live fixture tests use synthetic LEGACY states. Longform actual test uses `_longform_records_content`; its live fixture is not actual PREARCH. The PREARCH `accepted()`/resolver path is therefore unexecuted in this packet; static source tracing found the expected checkpoint artifact names present and the content/evidence SHAs matching, but that is not a live pass.
- Final reported test runs cover only the new files and a selected existing weekly set (weekly: 6 new + 29 existing with 2 skips; longform: 10 new; scanner: 10 new). No new-packet longform/scanner existing-regression run or actual live PREARCH run is claimed.
- New test files are untracked in the candidate-work copy and are not in the preserved 777-file manifest; ensure they are included in the next delivery manifest if the shipping suite is expected to run them.

**Correction:** add generated-surface scanner tests for both actual-R2/fixture surfaces (asserting no blocking findings or unresolved suppressions), add at least one bounded live PREARCH route test (or record an explicit time-bounded verification plan/limitation before freeze), and run the relevant existing longform/scanner regression suites with preserved raw evidence. Keep the existing failed/intermediate logs and failure qualifications.

### F8 — P3 nonblocking observations

- **D093 `<45%` title glyph:** `render_bibliography` escapes `%` via `tex_escape` but `tex_escape` does not map `<`/`>` (`scripts/render_article_draft_tex.py:32-45`); D093 supporting title contains `<45%`. This was already flagged by the integration review as a later visual/TeX check; no TeX/PDF execution was performed here. Confirm the rendered glyph/build with the authorized Japanese TeX toolchain before publication, or decide whether `<` is acceptable in that BibLaTeX field.
- **Longform `validate_heading_syntax`** was not extended for the new display strings; `deck_qualifier.text` and `note_supporting_url_label` are plain escaped text (not headings/optional args), so this is not an error in the current contract, but keep the check aligned if those fields ever enter heading/optional-argument positions.
- **Weekly `validate_reader_input`** does not re-validate structured-table/bock `attribution_mode` against refs/classes; the builder derives modes and the schema restricts enums, consistent with existing legacy validation behavior. Consider documenting that surface validation trusts builder-derived attribution or add a check if tampered-surface readback must catch it.

## 3. Positive checks performed (no fresh execution)

- Source diff is bounded to the expected eight source/schema files plus three new test files; no new module/schema/route family/config/Contract8 change; weekly AST import guard is reported passing in the packet.
- Reader-body authored envelopes use exact keys; proposal-only fields (e.g. `attribution_mode`, extra package/note fields, extra block/table keys) are rejected in code; weekly structured TABLE has no `text` and legacy literal TABLE path remains; community keys/blocks are schema-scanned/rendered; title/URL/TeX controls reject raw backslash/inline URLs/control chars and escape rendered text.
- Weekly source selection uses explicit DERIVED metadata classifiers (public exact match, Drive handoff, local inventory) rather than URL hostname/path selection, requires unique primary subject/URL and claim support, preserves c017 changelog and c096 access timestamp; deterministic primary and supporting bibliography keys follow the route key formulas; unselected URL failures are not projected; tests/static data checks agree with R2 counts 45 selected / 57 bibliography keys (45+12) / 22 table rows.
- Longform source selection validates exact task/card/supplement/Raw metadata for actual supplement sources, D062/D093 multi-source inclusion and sorted supporting keys, p6 qualifier placement after deck, `reference_title` limited to primary bibliography display, supporting authors source-specific/`Unknown`, and grouped DID→key citation expansion; actual R2 test assertions cover these.
- Scanner visibility coverage was extended to structured TABLE header/cells, Weekly community heading/blocks, Longform deck qualifier text, Longform supporting bibliography rows and new visible label; scanner controls and leakage negatives are present in the scanner test file.
- Evidence live bridge binds Evidence acceptance to accepted Screening/Discovery artifacts and re-resolves effective Discovery with `accepted_root_path`; weekly legacy projection/rendering remains structurally compatible; weekly writer now scans before publication directory creation/write and groups subject bindings/identifier tokens by unique primary DID; `_subject_entity_binding` preserves old output shape for old one-row surfaces.

## 4. Review conclusion

The implementation is a credible bounded repair and the reported synthetic/fixture checks cover many of the named cases. It is **not ready to freeze** as a shipping test/source unit until F1–F3 are corrected and F4–F7 are addressed or explicitly dispositioned by root. In particular, F2 and F3 are authority-correspondence issues in the actual reader/Evidence paths, and F1 makes the focused test suite non-portable outside the author workspace. No fresh runtime, TeX/PDF, semantic, publication, or Human approval is claimed by this review.
