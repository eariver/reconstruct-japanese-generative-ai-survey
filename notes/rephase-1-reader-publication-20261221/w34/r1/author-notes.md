# W34 reader manuscript — author notes and limitations

Status: **PROPOSED_READER_RENDITION / AUTHOR_NOTES_ONLY / NO_SEMANTIC_PASS / NO_PDF**. This packet contains an authored Japanese reading copy proposal and trace metadata only. It does not claim a project writer, reader-manuscript validation, semantic/editorial PASS, visual review, approval, or PDF generation.

## Files

- `outputs/reader-publication-20261221/W34.md` — proposed reader-facing Japanese rendition of the 2026-W34 Weekly edition (cover, frontmatter, five titled sections, community note, closing summary).
- `notes/rephase-1-reader-publication-20261221/w34/authored.json` — exact six-key Weekly publication authored input envelope accepted by the current `survey_weekly_derivation_v2._validate_authored_input` shape for cover/frontmatter/final_summary only. No schema change and no extra keys.
- `notes/rephase-1-reader-publication-20261221/w34/source-map.json` — trace of all 45 selected IDs/citations/roles/claims/limitations/uncertainty, all 97 Draft boundary dispositions, all 10 Architecture must-cover requirements, the two Weekly reader requirements, exact closing title/current_interpretation, source URLs, and blockers.
- `notes/rephase-1-reader-publication-20261221/w34/author-notes.md` — this file.

## Basis (read-only)

- Working copy: `.rephase-1-editorial-runtime/draft-basis-scaling-real-20261213T172251Z/candidate-work`.
- Tool HEAD: `4daf304f6e5f9682b4cb1724c3be313bc3202336` (tools, not a commit of the new Draft data).
- Architecture approval result snapshot: `004269fbf09510942c0c510ed467c3af1b6651d8`; reviewed snapshot: `2454e54e82d438d1398c863bfd9dd6e7bccd134a`.
- W34 State: `sources/2026-W34/production-state.json`, SHA256 `9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab`, `lifecycle_state=DRAFT_COMPLETE`, `next_action=stage:reader-publication-validation`, Architecture approved / Publication Preview pending.
- Approved Architecture: `sources/2026-W34/architecture-v2.json`, SHA256 `9a76294ef05688c11fa6e114e96c98723e47c418522998ce835385c12a595615`; closing heading `今週の総括 — 分布と統治の週`.
- Active Evidence acceptance: `sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/candidate/evidence-runs/2410e661f0e36c01354b4a395aa6bf1286affcb61f5c6b3cc949c08a0aaebbc8/evidence-accepted.json`, SHA256 `eef77479b8d9c003ee8daae7eb882ea2aa63063ea10aea3e43d1f951c747427d`; active cards are the `results/task-*.json` files in that run directory (selected card SHA matches checked against the acceptance rows and Draft package `evidence_inputs`).
- Active Materiality ledger: `sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/candidate/materiality-ledger.json`, SHA256 `066230f48ff3d29e714be35e86968a4ec834f9dacefb4590f4b64ac1fb73b320` (439 rows).
- Candidate Matrix: `sources/2026-W34/candidate-matrix-v2.json`, SHA256 `f4469c85b819d8436d37eecbaac68e07551e4942f0d86f124e6b6469480261af` (409 rows).
- Candidate Selection: `sources/2026-W34/candidate-selection-v2.json`, SHA256 `f3a5000fe3c5370ae0768dc993f28fc3c64d9086ead566427728a1a6ff39a030` (409 assignments: 45 SELECTED / 364 HOLD).
- Draft checkpoint: `sources/2026-W34/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json`, SHA256 `a7c9b63170e97226b02206e97f264f6e46c718cbdf3c37a7c9ab22f5c5d85d04`; 12 artifacts, 5 Draft package pairs, 5 packages, 45 selected, 10 must-cover requirements.
- Profile Synthesis result: `sources/2026-W34/draft/v2/profile-synthesis-result.json`, SHA256 `6f017b92f68b79a269d15940b0f19b43758baf25ceed14f9050b207020dae8c8`; `publication_payload={}`, `profile_payload.current_interpretation` used verbatim.

## Coverage and roles

- 45 selected: 24 primary (`WEEKLY_MAGAZINE:primary-story-anchor`) and 21 supporting (`WEEKLY_MAGAZINE:supporting-evidence`). All 24 primary are VERIFIED; supporting are 6 VERIFIED and 15 PARTIAL. All are `materiality=MATERIAL`.
- Exactly four selected items are papers, all supporting/PARTIAL: arXiv 2608.16096 (The Commercial Tax), 2608.15127 (From LLM Inference to Agentic Workloads), 2608.18389 (A Jagged Frontier), and 2608.21100 (ReFrame). They are written only as author-reported claims, with no independent reproduction/significance/held-out audit and no deployment proof. No other selected item is presented as an author claim.
- All 97 Draft `boundary_dispositions` (29 + 24 + 16 + 18 + 10) are retained in `source-map.json`; all were `EXPLICITLY_STATED` in the Draft Result. In `W34.md`, they are rendered as point-of-use Japanese cautions rather than the five long English `CLAIM_BOUNDARY` strings.
- All 10 Architecture `must_cover_requirements` (two per package) are traced to W34.md locations in `source-map.json`; both Weekly reader requirements (`FINAL_SYNTHESIS`, `WEEKLY_COMMUNITY_MOVEMENT`) are traced too.
- The closing summary heading is verbatim `今週の総括 — 分布と統治の週`, and its final paragraph is verbatim `profile_synthesis.current_interpretation`. `authored.json` has the same heading and three paragraphs including that exact paragraph.
- Excluded guards: HOLD items arXiv 2608.19534, 2608.21095, 2608.18591 are not cited or added as evidence; the omitted MLflow KEV row (CVE-2026-64849 in the captured CISA feed) is not cited or added. No new evidence/HOLD/omitted item was introduced.
- Community note is grounded only in selected material: the only direct social observation is the preserved X observation timestamped 2026-08-21T17:29:36Z concerning Grok Bot plan expansion; it is a lead only, not timing proof, and no public post URL is present in the captured material. No independent community reproduction or adoption is asserted.

## Material presentation differences and exact blockers

### 1. The current Weekly script cannot take body overrides

The current Weekly publication script builds the reader object from the accepted Draft results and drafting archive; the authored envelope has no body field.

- `scripts/survey_weekly_derivation_v2.py:190-223` (`_validate_authored_input`) requires exactly `{schema_version, issue_id, runner, cover, frontmatter, final_summary}`; `cover` is exactly `{headline, deck, anchors}`, `frontmatter` exactly `{heading, lede, scope_notes}`, and `final_summary` exactly `{heading, paragraphs}`.
- `scripts/survey_weekly_derivation_v2.py:419-513` (`build_reader_input`) constructs `packages` from `ordered` Draft results/specs (`headline`, `deck`, and every non-`CLAIM_BOUNDARY` block text/citations) and appends Draft `CLAIM_BOUNDARY` blocks as-is. It checks `result["headline"] == spec["headline"]`, `result["deck"] == spec["deck"]`, and block text equality; it never reads a body override from `authored`.
- `scripts/survey_weekly_semantic_publication_v2.py:139-145` renders `main.tex` from that derived surface via `weekly.render_main(surface)`.

Therefore `W34.md` is a **proposed reader rendition**, not a claim that the current generated path emitted it. If the current script were run with `w34/authored.json`, it would use the envelope's cover/frontmatter/final_summary but would render the Draft Result body (46 authored blocks + 5 `CLAIM_BOUNDARY` blocks; long English boundary text) rather than the polished W34.md body. Emitting the W34.md body through the supported generated path would require an upstream accepted Draft/archive change or a separately selected supported route/contract; none is made here. `authored.json` is nevertheless the exact current-shape envelope for future supported use (cover/frontmatter/final_summary) and contains no schema changes/extra keys.

### 2. Discovery binding blocker for future supported Weekly derivation

Read-only source inspection shows a concrete first incompatible predicate on this exact edition:

- `scripts/survey_weekly_derivation_v2.py:734-744` calls `accepted("discovery", "discovery-acceptance")`. The State's `checkpoint_provenance.discovery` points to `sources/2026-W34/orchestration/v2/checkpoints/ISSUE_INITIALIZED.json`, whose artifact `discovery-acceptance` is `sources/2026-W34/discovery/discovery-accepted-v2.json` (369 root records; IDs include `w34-gapfill-*`, not event IDs).
- `candidate-matrix-v2.json` has 409 rows whose `discovery_ids` are all event-level IDs (`w34-event-*`). The intersection of the 369 accepted root record IDs with the 409 matrix IDs is **0**.
- `scripts/survey_weekly_derivation_v2.py:328-330` (`_project_records_content`) raises `Candidate Matrix Discovery ID missing from accepted Discovery` when a matrix ID is absent from `discovery["records"]`. The first event ID would hit this before records/bibliography are built. `_records_from_authorities` also loops every matrix row, not only cited rows.
- The event-level file `sources/2026-W34/screening/input/event-discovery-v2.jsonl` has 439 records (all 409 matrix IDs are present) and is used by Screening/Evidence, but `load_derivation` does not read it as `discovery-acceptance`. No source edits or runtime diagnostics were performed here; this is documented as a **blocker** for future supported Weekly derivation on the current working copy.
- Additionally, even if event discovery were wired, its `source.locator` is a Google Drive handoff for 16 selected items and a local inventory path for 12 selected items (public URL for 17). `_project_records_content` (`:331-341`) uses `discovery_row.source_locator` as the bibliography URL, not the accepted Evidence card `canonical_url`/`sources[].url`. `W34.md` instead uses the actual accepted publisher URLs from active Evidence cards; `source-map.json` records both values and flags the non-public event locators.

### 3. Presentation changes from the Draft

- Draft W34.md shows five package sections with Draft headline/deck, 46 authored blocks, 5 long English `CLAIM_BOUNDARY` blocks, and a synthesis block. `W34.md` keeps the five packages in drafting order and all 45 roles, but rewrites into concise natural Japanese, adds a concrete deployment example, five unit-aware comparison tables, embedded Japanese cautions, a Weekly community note, and the required closing summary.
- `W34.md` is not a byte-for-byte Draft representation and not a `reader-manuscript-v2.json` manifest or TeX/PDF. It has no internal IDs/stage/status vocabulary in reader prose and does not claim approval or semantic PASS.

## URL/time provenance and inherited claims corrected or bounded

- All 56 Markdown links in `W34.md` (53 unique URLs) are from active Evidence card `sources[].url` or `artifact.canonical_url`; none is a Drive handoff or local inventory path. Every selected item has at least one accepted link. No URL or exact time was invented.
- Date/time limits preserved: date-only items (for example DeepSeek V4-Flash-Vision-Exp Aug 21, Qwen3.8-27B Aug 14, OpenAI API regional processing Aug 21, Grok Bot page re-dated Aug 26 with Aug 21 only as an X/secondary lead, Pika family Aug 14, Anthropic watermark Aug 14, Antigravity Cloud blog Aug 21 without clock, Copilot snapshots capture-dated Sep 8, ChatGPT for Teens no captured dateline, Computer History Aug 14 base vs Aug 20 expansion, Dogwood Aug 6 pre-window, DeepSeek V4-Pro Aug 13 GA background, Grok 4.6 Aug 12 pre-window) remain unresolved where the captured material does not fix a clock time.
- KEV: Aug 17 is the CISA catalog addition date, not occurrence/exploitation date; the captured feed confirms catalog status only, not exploitation scope or fix completeness. The HTML page was a 281,297-byte JS shell and was not used for catalog facts; the machine-readable feed is the sole basis. MLflow row was not added.
- CoSnitch: Varonis researcher account only; MSRC 2,717-byte JS shell is captured-but-unconsumed; vendor severity/product scope is researcher-attributed, not vendor-quoted; no observed in-the-wild exploitation is reported by the researcher; no independent exploitability test.
- Grok pricing is stated as input $2 / output $6 per 1M tokens with its conditions; Sol pricing as input $4 / cached input $0.40 / output $20 per 1M tokens with promotional conditions. No direct vendor ranking or "cheapest" claim is made.
- Pika rates retain explicit units (Soundtrack $0.005/sec, SFX $0.0002/sec, Speech $0.01/min, Music $0.015/min); the text and table warn that seconds/minutes are not directly comparable. Cost-multiple claims are non-normalized and unverified.
- Draft ambiguity corrections: Sol output reduction is stated as 33% per the active card (not "3割超"); "state offloading reduces memory by 4.6×" is rendered as memory use reduced to 1/4.6; "up to 6.7pp mean resolve-rate drop" is tied to the most affected condition; OpenRouter companion post is described as a simultaneous announcement; Pika units are explicit; Files retention scope is not claimed (first-party body lacks it; secondary ZDR-exclusion mention is bounded); Astra Critical-tier is preliminary and not confirmed; Private Safety Processing is preview, not GA; Apple Messages scope restrictions remain unresolved; Copilot entry dates remain unresolved; Antigravity Aug 21 addition timing remains unresolved; DeepSeek new tariff figures remain secondary-reported; Qwen/DeepSeek vision/OpenAI regional dates remain date-only boundaries.
- Four papers are kept as author-reported background only; no deployment/reproduction/first-priority proof is claimed.

## Limits of this packet

- No project writer, validation advance, approval, semantic/editorial review, visual review, TeX/PDF build, or Candidate/Preview/Production action was performed.
- No Git commands/status/HEAD/log/readback, source edits, network/install, or project runtime/writer/validator calls were performed; only stdlib JSON inspection/generation was used for the packet. Existing Draft/State/Architecture/Evidence files were not modified.
- Tooling note: `apply_patch` was not available in this environment; final Markdown/JSON notes were written with the provided write/edit tools, and `source-map.json` was generated with a stdlib script under `/tmp/opencode` and copied into the packet. No project code was executed.
- No independent review has yet accepted this proposed rendition or `authored.json`; `source-map.json` records author assertions and blockers, not machine proof.
- The current Weekly generated path still cannot emit the polished body without an upstream change, and its discovery input binding on this working copy is blocked as described above. `authored.json` is shape-valid for the current envelope but is not a claim that a full supported publication run can complete.
- No PDF/visual/layout verification is possible here; TeX toolchain remains unavailable per the entry check.
