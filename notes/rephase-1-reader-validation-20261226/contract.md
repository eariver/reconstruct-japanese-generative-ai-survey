# Reader validation — actual interface contract (2026-12-26)

Status: read-only General Co-Worker analysis per
[astra-resolution](astra-resolution.md) §1. Source inspected:
`.rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work`
(tool epoch `acde3d9f874bfe7e38babbbf38279c9b3049dcb8`). No project module
import/execution, no Git command, no TeX/PDF execution, no network, no
subagents, no runtime write. Only this file was written. Verified facts below
come from read-only stdlib file hashing/walking, JSON inspection and a
method disclosure (static regex mirror, not Gate execution) where noted.

## 1. Verified boundary and transfer reconciliation

- Worktree: **12,382 files / 282 dirs / 352,800,443 B** excluding `.git`;
  inventory `6983b887…`, content `3c775356…`, dirs `e4109828…`, nodes
  `9956368b…`. All four digests were independently recomputed from current
  files and exactly equal `transfer.json` `post_verification.worktree`.
  `.git` independently recomputed: **3,909 files / 279 dirs / 84,156,384 B**,
  digests `1ee96884…` / `e117c2ac…` / `79eedc34…` / `39a57126…`, index
  `2658670 B` `7ecf6296…` — equal to transfer pre/post identity pins.
  `.git/HEAD` contains `acde3d9f…` (read as file; no Git command).
- Both routes remain `DRAFT_COMPLETE`, `next_action` =
  `stage:reader-publication-validation`, `terminal_reason` null,
  Architecture approved / Preview pending. Production States:
  W34 `9c105141…` (5,467 B), SP `6f4324f0…` (5,623 B). Pending
  `validation`/`preview`/`freeze`/`release` provenance are null.
- Present source/output anchors (hashes recomputed):
  - W34 `surveys/weekly/2026-W34/{main.tex,references.bib,jgaisurvey.sty}`;
    receipt `sources/2026-W34/publication/v2/validated-source-manifest.json`
    (171,490 B, file `fe6eec1a…`, self `d4384239…`).
    Pre-TeX review `reader-surface-semantic-review-v2.json` (20,769 B,
    `f2e97dc2…`, self `da3b0d6c…`); surface `reader-surface-input-v2.json`
    (101,135 B, `f4f029ee…`).
  - SP `surveys/special/efficient-llm-2026/{main.tex,references.bib,jgaisurvey.sty}`;
    receipt (83,597 B, file `e3980a5a…`, self `4a6d81f6…`).
    Pre-TeX review (24,467 B, `b4e26a0e…`, self `24fb5582…`); surface
    (256,796 B, `28b3b802…`, `route=LONGFORM_GENERATED_V1`).
  - Review self-digests recompute from canonical JSON (excluding
    `review_sha256`), reviewed-surface SHA matches current surface file.
- Transferred exact PDF trios exist, are regular nlink-1, byte-equal to
  `.rephase-1-editorial-runtime/reader-layout-pdf-{W34-20261226T093609Z,SP-20261226T093413Z}/build/`
  and match `transfer.json` target pins:
  - W34 `main.pdf` 380,581 B `ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b`
    (0o664), `main.log` 99,109 B `dc274d308e36d4a7dba395d4f361dd36761c1a653e16a8b83ea6e630ea0828e4`,
    `main.pdf.sha256` 75 B `e42277b2…` containing
    `ac61e780…  main.pdf\n`.
  - SP `main.pdf` 748,333 B `347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93`
    (0o664), `main.log` 117,542 B `19cc227d211685e065fe10de8bc29b631595cf7934e02d62d465f15ddf0f82cb`,
    `main.pdf.sha256` 75 B `8381bd76…` containing `347e0dd1…  main.pdf\n`.
  - Saved strict-pypdf evidence records 15 pp / 65 pp; not re-parsed here.
  - Each survey root contains only the three source files plus these three
    build files (6 files); candidate-work grew 12,376→12,382 files only by
    these six additions.
- Evidence-writer incident reconciliation: preserved
  `transfer-initial-failure.json` 5,066 B `0e4f5c55…` and `.md` 152 B
  `4b049148…` match their recorded pins; final `transfer.json` 40,856 B
  `377b36de…` matches its pin. Initial `transferred[6]` equals final
  `transfers.files[6]` on all common fields, and current target inode/mtime/
  mode still equal the initial-failure values (created once, not retried).
  Initial failure stage `post_inventory` / `KeyError: 'receipt_self_sha256'`
  occurred after transfers/post-checks: final `receipts.SP/W34` keys are
  `receipt_sha256` / `receipt_file_sha256` / `review_self_sha256` (no
  `receipt_self_sha256`); that key name exists in
  `independent-delivery-machine.json` and the failure string. The failing
  formatter source is not preserved, so a key-name mismatch is consistent
  but cannot be re-executed. No transfer loss or receipt drift observed.

## 2. Required DRAFT_COMPLETE→VALIDATED_DRAFT artifacts

`config/survey-production-v2.json` `stage_plan.DRAFT_COMPLETE` names six
artifacts and next state `VALIDATED_DRAFT` with checkpoint `validation`.
`survey_stage_validation_v2.REQUIRED_CURRENT["DRAFT_COMPLETE"]` additionally
requires a seventh, `reader-surface-gate`. Supply **exactly these seven**
names to both stage validation and `advance-stage` (missing/extra fails
`_current_artifacts`; stage checkpoint requires the six configured paths
canonical and accepts the seventh extra):

| artifact name | canonical path (must exist) | current state |
|---|---|---|
| `reader-manuscript` | `sources/<issue>/publication/v2/reader-manuscript-v2.json` | absent |
| `validated-source` | `surveys/.../main.tex` | present |
| `publication-pdf` | `surveys/.../main.pdf` | present |
| `quality-regression-bundle` | `sources/<issue>/publication/v2/quality-regression-bundle-v2.json` | absent |
| `semantic-review` | `sources/<issue>/publication/v2/semantic-editorial-review-v2.json` | absent |
| `visual-review` | `sources/<issue>/publication/v2/visual-review-v2.json` | absent |
| `reader-surface-gate` | `sources/<issue>/publication/v2/reader-surface-gate-v2.json` | absent |

Also absent: `sources/<issue>/orchestration/v2/checkpoints/DRAFT_COMPLETE.json`
and `sources/<issue>/orchestration/v2/acceptance-revision.guard.json` (guard
must stay absent).

## 3. Builder / validator interfaces (no CLI for library steps)

There is no CLI main for manuscript/review/Gate/quality-build steps and no
deterministic-result generator in current Core. Use a new external runner
script (not a runtime edit) importing the modules with `PYTHONPATH` set to
candidate-work/CWD candidate-work; keep the saved source-operation env
(`PYTHONUSERBASE=/home/eariver/.local`, bytecode off). Pass absolute paths or
run with CWD=candidate-work (`_safe` resolves relative paths against CWD).
Exact signatures:

- `scripts.survey_reader_publication_v2.build_manuscript_manifest(repo_root, issue_id, production_profile_path, architecture_path, architecture_approval_path, primary_source_path, supporting_files, architecture_coverage, reader_requirements, authored_by, recorded_at, output_path, *, suppressions=None, editorial_source=None, renewal_source=None) -> Path`
  - `supporting_files`: exactly `[{"role":"BIBLIOGRAPHY","path":"surveys/.../references.bib"},{"role":"STYLE","path":"surveys/.../jgaisurvey.sty"}]` (Gate derivation rejects other closure; style/other roles not lexically scanned).
  - `architecture_path` `sources/<issue>/architecture-v2.json`;
    approval `sources/<issue>/gates/architecture-approval.json` (both bind
    current Architecture SHA).
  - `reader_requirements`: W34 exactly `{FINAL_SYNTHESIS,
    WEEKLY_COMMUNITY_MOVEMENT}`; SP exactly `{FINAL_SYNTHESIS}`. Each row
    `{requirement_id,status:"FULFILLED",reader_locations:[nonempty unique
    strings],detail:nonempty string}`.
  - `architecture_coverage`: exact set of Architecture
    `(package_id,must_cover_requirements)` pairs — **W34 10 rows / 5
    packages; SP 15 rows / 9 packages** (load pairs from
    `architecture-v2.json`; do not abbreviate). Each row
    `{package_id,requirement,status:"FULFILLED",reader_locations,detail}`.
    Every SP location must be an exact parseable reader block (§4).
  - `authored_by` nonempty; `recorded_at` timezone-aware instant. Builder
    validates full semantics, LONGFORM location resolution, READY checks,
    runs manifest surface lexical scan, computes `manifest_sha256`, then
    writes; refuses existing `output_path` (no overwrite/temp/atomic
    replace). No CLI; no caller-supplied `manifest_sha256`.
- `scripts.survey_quality_v2.build_bundle(repo_root, issue_id, source_path, pdf_path, checks, output_path, pdf_authority=None, *, production_profile_path, renewal_source_proof_ref=None) -> Path`
  - Call with source `surveys/.../main.tex`, PDF `surveys/.../main.pdf`,
    `production_profile_path=sources/<issue>/production-profile.json`.
  - `checks` rows exactly `{check_id,kind:"DETERMINISTIC",status:"PASS",
    executor,evidence,recorded_at,result:{path,sha256}}`; `result` has no
    `byte_count`; referenced result file must exist repo-local and hash.
    Bundle sorts checks by `check_id`, writes self-digest; refuses existing
    output. It does **not** parse result payloads or bind State.
  - Required deterministic sets: W34 = `IDENTIFIER_PRESERVATION`,
    `PDF_PREFLIGHT`, `SUBJECT_ENTITY_PROPERTY_BINDING`; SP adds
    `EMPTY_WRAPPER_SUPPRESSION` (4).
- `scripts.survey_reader_publication_v2.build_review_record(repo_root, manuscript_path, pdf_path, page_count, review_kind, checks, reviewed_by, recorded_at, output_path, *, renewal_source_proof_ref=None, state_path=None) -> Path`
  - `review_kind` `SEMANTIC_EDITORIAL` or `VISUAL`; `page_count` must equal
    exact PDF page count from pypdf strict inspection (**use 15 for W34, 65
    for SP**, from saved strict-pypdf evidence). Pass `state_path` explicit
    for readiness.
  - `checks` rows exactly `{check_id,status:"PASS",detail:nonempty,
    evidence_locations:[nonempty unique strings]}`; exact required ID sets
    (§4). Builder validates manuscript, PDF bytes/page count, expected IDs,
    LONGFORM depth markers, writes then reloads/validates; refuses existing
    output.
- `scripts.survey_reader_publication_v2.build_reader_surface_gate(repo_root, manuscript_path, semantic_review_path, *, suppressions_path=None, output_path=None, evaluated_by="Core v2 Pre-Publication Reader-Surface Gate", recorded_at=None, state_path=None) -> Path`
  - `semantic_review_path` is the **pre-TeX** review
    `sources/<issue>/publication/v2/reader-surface-semantic-review-v2.json`,
    not the post-render semantic review. Default output is canonical
    `sources/<issue>/publication/v2/reader-surface-gate-v2.json`; pass it
    explicitly and ensure absent. Pass `state_path` explicitly. `recorded_at`
    arg is overwritten by the semantic review's `recorded_at`.
  - It validates manifest, loads pre-TeX review strictly, scans primary TeX,
    bibliography, manifest coverage details and structured surface, then
    calls the generated-route derivation (`weekly.validate_receipt` or
    `longform_generated.validate_receipt`) including full renderer replay.
    Gate report has self `gate_sha256`; no overwrite refusal in
    `evaluate_reader_surface_gate` (it calls plain `write_json`), so run
    once/preflight absence.
- Existing pre-TeX reviews both `PASSED/PASS`, 8 checks each including
  `READER_PIPELINE_INDEPENDENCE`; unresolved findings are W34 4×WARNING +
  3×INFO and SP 2×INFO (no BLOCKING). Gate/loader only counts unresolved
  BLOCKING; do not rewrite reviews. `reader-surface-suppressions-v2.json`
  is absent for both routes.

### Stage validation and advance CLI (run against candidate-work)

The compact path does not use `survey_handlers_v2` registry. `DRAFT_COMPLETE`
configured handler/validator names `stage:reader-publication-validation` /
`validate:reader-publication` are **not registered** (registry has
`stage:semantic-publication-validation` / `validate:semantic-publication`);
`survey_orchestrator_v2.py advance-to-gate` would fail handler lookup. Use:

```bash
# from candidate-work; unique new report path; --implementation-sha not accepted
PYTHONPATH=. PYTHONUSERBASE=/home/eariver/.local python3 -B -m scripts.survey_stage_validation_v2 \
  --repo-root "$PWD" --state sources/<issue>/production-state.json \
  --artifact reader-manuscript=sources/<issue>/publication/v2/reader-manuscript-v2.json \
  --artifact validated-source=surveys/.../main.tex \
  --artifact publication-pdf=surveys/.../main.pdf \
  --artifact quality-regression-bundle=sources/<issue>/publication/v2/quality-regression-bundle-v2.json \
  --artifact semantic-review=sources/<issue>/publication/v2/semantic-editorial-review-v2.json \
  --artifact visual-review=sources/<issue>/publication/v2/visual-review-v2.json \
  --artifact reader-surface-gate=sources/<issue>/publication/v2/reader-surface-gate-v2.json \
  --output sources/<issue>/orchestration/v2/stage-validation/<unique-new-report>.json \
  --recorded-at <UTC>
```

- Stage validation computes `implementation_commit_sha` via real Git HEAD
  (must resolve to `acde3d9f…`; no override flag). It requires the seven
  artifact names/paths, runs `agent.validate_agent_state`, READY twice,
  validates manuscript/bundle/both review records/Gate, and writes a
  `CORE_STAGE_CONTRACT` report (fields: schema_version, check_id, status,
  issue_id, from_state, to_state, production_state, production_profile,
  implementation_commit_sha, contract, artifacts, recorded_at). Refuses
  existing output; exit 2 on errors. Do not alter state/artifacts between
  this report and advance.
- Prepare a new repository-local reviews JSON (must be inside candidate-work;
  `load_json_strict_abs` rejects outside paths), containing exactly:

```json
{"reviews":[{"check_id":"CORE_STAGE_CONTRACT","kind":"DETERMINISTIC","executor":"...","evidence":"...","result_path":"sources/<issue>/orchestration/v2/stage-validation/<unique-new-report>.json"}]}
```

  `_load_reviews` allows only these five fields (no `status` field); it sets
  `status:PASS` and resolves `result_path` into `{path,sha256}`. Then run:

```bash
PYTHONPATH=. PYTHONUSERBASE=/home/eariver/.local python3 -B -m scripts.survey_agent_control_v2 \
  --repo-root "$PWD" advance-stage \
  --state sources/<issue>/production-state.json \
  --artifact <name>=<path> [seven times, same relative paths] \
  --reviews <repo-local-new-reviews.json> \
  --summary "<nonempty>" --recorded-at <UTC>
```

  `--implementation-sha` may be omitted; if supplied it must equal actual
  Git HEAD (advance compares against `repository_commit_sha(repo_root)`).
  `advance-stage` builds canonical
  `sources/<issue>/orchestration/v2/checkpoints/DRAFT_COMPLETE.json`
  (refuses divergent existing file), advances State to `VALIDATED_DRAFT`
  with `machine_checkpoints.validation="passed"`,
  `checkpoint_provenance.validation` = checkpoint ref, history appended;
  `next_action` becomes `stage:publication-candidate`; terminal_reason stays
  null. Builders do not change State; only this command does. No rollback if
  checkpoint written then State write fails; preserve partial outputs.

## 4. Deterministic predicates and realistic blockers

- **Manifest identity/requirements**: exact Profile/Architecture identity;
  primary source must be canonical `survey_root/main.tex`; supporting files
  exactly two canonical sources; architecture coverage exact set equality
  (10 W34 / 15 SP); requirement set exact by research profile (above);
  unique requirements; every `detail`/location nonempty; recorded_at valid.
  W34 has no location-to-TeX parsing (`fidelity` returns NOT_APPLICABLE).
- **SP LONGFORM traceability (hard blocker)**: `fidelity.validate_reader_fidelity`
  parses rendered `main.tex` headings matching `\\(section|subsection)\*?\{[^{}]+\}`
  and counts **unnumbered/starred sections excluded**. Current SP `main.tex`
  has one starred front heading, **11 numbered sections**, and only starred
  subsections (`\subsection*`, 49); therefore **no numbered Subsection
  block exists** and any `Subsection N.M — ...` claim fails. Valid canonical
  strings are exactly the 11 numbered `Section N — title` values below
  (em dash U+2014; title normalized whitespace/casefold; block must have
  `visible_chars >= 1`, where comments/headings/labels/cites/macros/braces
  are stripped):
  1 `Section 1 — 詰まりの場所を見分ける物差し`;
  2 `Section 2 — 学びを安くし適応を軽くする`;
  3 `Section 3 — 必要な部分だけ計算する`;
  4 `Section 4 — 注意と記憶を分け持つ`;
  5 `Section 5 — 推測で速め試行で整える`;
  6 `Section 6 — 精度を落とさず軽く持つ`;
  7 `Section 7 — 捌きと振り分けを整える`;
  8 `Section 8 — 作らずに済ませる特化`;
  9 `Section 9 — 旗艦と計り方を整える`;
  10 `Section 10 — 4系列の設計判断を条件つきで並べる`;
  11 `Section 11 — この号の総括`.
  Coverage rows must map the 15 `(package_id,requirement)` pairs
  (`p1-bottleneck`.EFF-O01; `p2-scaling-adaptation`.EFF-O02/EFF-O09;
  `p3-moe`.EFF-O03; `p4-attention-engram`.EFF-O04/EFF-O13;
  `p5-decoding-testtime`.EFF-O05/EFF-O14; `p6-precision-local`.EFF-O06/EFF-O07;
  `p7-serving-routing`.EFF-O08/EFF-O15; `p8-specialization-jev`.EFF-O10;
  `p9-capstones-measurement`.EFF-O11/EFF-O12) to one or more of those
  exact strings. `FINAL_SYNTHESIS` must use the final summary block
  (`Section 11 — この号の総括`). Semantic adequacy is review, not machine
  proof.
- **Headings/character floors**: no general min-character threshold beyond
  schema `minLength:1` and SP block `visible_chars>=1`. Fixed SP final
  summary heading `この号の総括`; schema `paragraphs` minItems 3; package
  `theme_at_a_glance`≥2, `narrative_sections`≥2, `timeline`≥2,
  `technical_points`≥2, `comparison_rows`≥3, packages/notes/paragraphs/
  bibliography nonempty. Weekly `final_summary.paragraphs`≥3, blocks/
  packages/bibliography nonempty. Current actual data satisfies these
  (SP 9 packages, 130 notes/130 cited DIDs/132 bib rows; W34 5 packages,
  45 cited DIDs/57 bib rows).
- **Forbidden phrases / lexical gate**: `LEXICAL_PATTERNS` has 49 regexes
  under 10 rules (`RSG-LEX-CORE-VOCAB`, `-SELECTION-SCREENING`,
  `-DISCOVERY-INTAKE`, `-VERIFICATION-MATERIALITY`, `-INTERNAL-IDENTIFIERS`,
  `-STAGE-LIFECYCLE`, `-INTERNAL-PATHS`, `-BIBLIOGRAPHY-LEAKAGE`,
  `-EDITORIAL-PROCESS`, `-REVIEW-RATIONALE-COP-OUT`) plus semantic rule
  `RSG-SEM-PROCESS-LEAKAGE`. Examples include `Core v2`, `Evidence Card`,
  `Candidate Selection`, `Selection rN`, `Screening ...`, `DROP ...`,
  `HOLD_OUT`/`SOCIAL_OBSERVATION`, `Discovery observation/sources/ID`,
  `materiality:`, `Verify ...`, `Package N`, internal `-D###` IDs,
  `/tmp/...`, `sources/...`, `surveys/...`, `Evidence tags:`, certain
  Japanese meta phrases. TeX/bib scans mask comments and structural macros
  (`label`, `cite*`, `Needspace`, documentclass/usepackage/bibliography/
  addbibresource/input/include/pagestyle/thispagestyle/bibliographystyle/
  ref/pageref`). **Static mirror check (not project execution) found 0 hits**
  in both current `main.tex`, `references.bib`, and the extracted structured
  surface visible fields (W34 440 fields, SP 1,633 fields). New coverage
  `detail` strings in the manifest ARE scanned; keep them free of these
  patterns (no suppression file exists). Longform derivation additionally
  rejects 9 `FORBIDDEN_READER_PATTERNS` (`Core v2 Evidence:`, `materiality:`,
  `Selection済みEvidence`, `normalized claim`, `Source-bound record`,
  `This retained evidence note`, `The bound `, `Evidence pass`, `本Evidence`),
  `\bVerify\b`, `-D###`, TeX input/include, raw control chars/backslash/inline
  URL in authored reader fields; these already passed source generation.
- **Quality deterministic inputs**: W34 has only
  `sources/2026-W34/publication/v2/quality/subject-entity-property-binding.json`
  (14,700 B `294cd00e…`, `cited_discovery_count:45`, matching 45 unique
  surface bibliography DIDs); SP has no deterministic result files or
  `quality/` dir. Missing to author/exclusively create: W34
  `IDENTIFIER_PRESERVATION`, `PDF_PREFLIGHT`; SP all four. No current
  generator exists for these (legacy `run_semantic_publication_v2_interactive_base.py`
  writes only older route and requires `stage:semantic-publication-validation`;
  `survey_semantic_quality_v2.py` CLI also requires that legacy action and
  different preview path). Result payloads are not schema-validated by
  `quality.build_bundle`; at minimum use JSON with `check_id` and
  `status:"PASS"` plus measured evidence (W34 subject file is an existing
  exact sha-bound artifact; W34 source stdout recorded identifier tokens
  `2026-W34` + 7 material titles). Do not invent payload data.
- **Review requirements**:
  - W34 expected check sets: SEMANTIC_EDITORIAL (11) =
    `ARCHITECTURE_CONTENT_FIDELITY`, `BIBLIOGRAPHY_METADATA`,
    `FINAL_SYNTHESIS_QUALITY`, `POST_TRANSFORM_SEMANTIC_REVALIDATION`,
    `PUBLICATION_BOUNDARY`, `SOURCE_SPECIFIC_FAIL_CLOSED_NOTES`,
    `WEEKLY_CARRY_OVER_DISPOSITION`, `WEEKLY_COMMUNITY_MOVEMENT`,
    `WEEKLY_LATE_BREAKING_SINGLE_HOME`, `WEEKLY_WATCHLIST_READER_SEMANTICS`,
    `WEEKLY_WHY_THIS_ISSUE`; VISUAL (2) = `EXACT_PDF_VISUAL_REVIEW`,
    `WEEKLY_RENDERED_PAGE_REVIEW`. No extra depth markers.
  - SP SEMANTIC_EDITORIAL (9) = `ARCHITECTURE_CONTENT_FIDELITY`,
    `BIBLIOGRAPHY_METADATA`, `FINAL_SYNTHESIS_QUALITY`,
    `LONGFORM_TECHNICAL_DEPTH`, `POST_TRANSFORM_SEMANTIC_REVALIDATION`,
    `PUBLICATION_BOUNDARY`, `SOURCE_SPECIFIC_FAIL_CLOSED_NOTES`,
    `THEMATIC_HISTORICAL_ATTRIBUTION`, `THEMATIC_RESEARCH_CLOSURE`; VISUAL
    (5) = `EXACT_PDF_VISUAL_REVIEW`, `LONGFORM_MIXED_LAYOUT`,
    `LONGFORM_PAGE_BALANCE`, `TECHNICAL_NOTES_TAIL_NEEDSPACE`,
    `TOC_HIERARCHY`.
  - SP LONGFORM depth markers enforced: `ARCHITECTURE_CONTENT_FIDELITY` and
    `LONGFORM_TECHNICAL_DEPTH` evidence_locations must contain all 9
    `package:<package_id>` markers plus every string used in
    `architecture_coverage.reader_locations`; `FINAL_SYNTHESIS_QUALITY`
    must contain final locations + `reader-role:final-synthesis` +
    `package:p9-capstones-measurement`; `LONGFORM_MIXED_LAYOUT` must contain
    `reader-layout:wide-surfaces-full-width`,
    `reader-layout:references-one-column`, and
    `reader-layout:balanced-two-column-narrative` (Architecture has no
    extension). SP page_count 65 ≥ target 60, so no
    `page-plan:65/60` / density marker required; if later <60 they become
    mandatory. W34 has no LONGFORM marker requirements.
  - These builders only enforce shape/bindings/markers. Substantive
    semantic/editorial/visual judgment and reviewer independence remain
    externally authored; no JSON field proves genuine inspection. Gate
    requires pre-TeX review's `READER_PIPELINE_INDEPENDENCE` PASS; post-render
    reviews do not carry that check id. Do not substitute synthetic PASS.

## 5. PREARCH support and redundant validation cost

- Both States are PREARCH (`kind=PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1`;
  same-record triplet evidence/materiality/completeness in
  `research/v2/acceptance-revisions/<rev>/checkpoint/record.json`; completion
  `cleanup-completion.json` present; guard absent; seven research slots were
  `absent_legitimate` in completion inventory and are now present as
  legitimate regeneration). `require_research_operation_ready` therefore
  requires guard absence plus full `_verify_completion_full` (COPY-derived
  expected_after, retention inventory, LIVE State graph, seven-slot lstat
  rules; two `_verify_adopted_graph_full` calls per readiness check).
- Configured normal mutators each call readiness at **entry and prepublish**:
  manuscript 2, each review record 2 (×2 = 4), Gate build 2, stage validation
  2, checkpoint build 2, advance 2 → at least **14 PREARCH full completion
  checks** across one full build+advance sequence, plus
  `validate_agent_state` (3 PREARCH core proofs per call) in stage
  validation, checkpoint build and both advance checks, plus prior checkpoint
  artifact hashing. Stage validation also revalidates prior checkpoints,
  manuscript (3× including inside review validation), both review records,
  Gate derivation, and receipt replay; `build_reader_surface_gate` and
  `validate_reader_surface_gate` each invoke full source receipt replay
  (renderer re-run + derivation reload) once. Plan serial execution with
  generous timeout; do not add redundant pre-validations or retries; no
  timing measured here.
- `validate_stage` computes current implementation from real Git HEAD; it
  has no implementation override. `advance-stage` checkpoint pins actual
  HEAD (`acde3d9f…`); State `implementation` remains `48082356…` historical
  initialization provenance (allowed; State.contract equals Profile contract
  and current pipeline contract hash `3adfbda2…`; no rebaseline).
- Gaps/risks not resolved by static analysis: no actual Gate/stage/advance
  execution; ready/completion live pass not executed; missing six builder
  artifacts; no deterministic result payload schema/generator; legacy
  `survey_semantic_quality_v2` / interactive base incompatible;
  `survey_handlers_v2` registry mismatch blocks orchestrator route;
  `build_reader_surface_gate` write is not exclusive; new artifacts after
  advance may make the PREARCH seven slots/regenerated outputs relevant to
  later consumers; full actual review independence/quality remains a
  separate obligation. No State/approval/Production action is authorized by
  this contract. Stop after review/dispatch.

## 6. Next-step ordering (for a separately authorized runner)

1. Independently prepare exact W34/SP artifact inputs and the missing
   route-specific deterministic result files (preserve existing bytes).
2. Build W34 then SP (or serial one route at a time): manuscript →
   deterministic bundle → post-render reviews → Gate; verify each result
   with its validator readback before writing next.
3. Stage validation and advance-stage per §3 on each route only after all
   seven artifacts are final and preflight shows all target paths absent;
   preserve failures; no retry without fresh evidence.
