# Next publication prerequisites — bounded read-only check

Scope: read-only inspection of frozen scripts under `.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work` and the prepared `.rephase-1-editorial-runtime/reader-corrected-20261225T125512Z/candidate-work`; no project import, execution, Git command, network or subagent. Findings only.

## 1. Current materialized state and immediate conflict

The corrected copy exists and already contains:

- W34 input `sources/2026-W34/execution/reader-repair/weekly-input-r3.json` (103,352 B, SHA256 `e4c8d970c12f4f5684da86967fd17b2af3521c0fc66739601b3c97b5039266e6`). Against R2 it changes exactly the two reviewed strings (removes `初頭`; makes the benchmark-transfer sentence unambiguous). R2 is not in this copy.
- SP input `sources/SP-efficient-llm-2026/execution/reader-repair/longform-input-r2.json` (223,592 B, SHA256 `0947cf7ede5b067d9e74e1ad54e3e6b819564ed26b1041862451f48b54f95af8`).
- SP surface `sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json` (256,255 B, SHA256 `a475848ba0828a1d2398ed03889148390891b52a3fd7783e2415cbfb2be0b3b0`), byte-identical to run 01.
- No W34 `publication/` directory or W34 surface; no survey roots, receipts, manuscripts, reviews, Gates or PDFs.

The old run copy `.rephase-1-editorial-runtime/reader-real-20261224T153250Z/candidate-work` remains `REAL_SURFACE_ONLY_FAILED`. Its W34 surface is R2 (`6c2dde6e…`) with B1/B2 blockers and cannot be overwritten or reused with R3: the Weekly writer refuses any existing surface that differs from the current derivation, and the old copy carries the preserved `.git/index` stat-cache change.

Next W34 step (after the separately required W34-only plan/supervisor and independent confirmation; not executed here):

```bash
python3 -B -m scripts.survey_weekly_semantic_publication_v2 \
  --repo-root <corrected-copy-absolute> \
  --state sources/2026-W34/production-state.json \
  --input sources/2026-W34/execution/reader-repair/weekly-input-r3.json \
  --materialize-surface-only
```

Expected result: only `sources/2026-W34/publication/v2/reader-surface-input-v2.json` (and its new dirs), differing from run 01 only by those two text changes unless another derived field is proved necessary. Keep the SP surface unchanged; do not replay SP surface-only. Both full writers invoke Git (`_verify_head_bytes` for Weekly; `verify_tool_basis` for Longform), which previously refreshed `.git/index` during SP; future SP/W34 writer execution must address index-refresh explicitly if a strict unchanged-`.git` observer is used.

## 2. Exact post-surface order (semantic review vs source/receipt vs TeX)

1. **Pre-TeX surface semantic review** (required before any source/TeX write):
   - Record: `sources/<issue>/publication/v2/reader-surface-semantic-review-v2.json` (or explicit `--semantic-review <path>`).
   - Must match `schemas/reader-surface-semantic-review-v2.schema.json`: `review_kind="SEMANTIC_EDITORIAL"`, exact canonical `reviewed_surface.path` + file SHA256, required `READER_PIPELINE_INDEPENDENCE` check PASS, all checks PASS with nonempty detail/evidence_locations, `decision="PASS"`, `status="PASSED"`, no unresolved BLOCKING finding, `reviewed_by`, `reviewed_at`, and `review_sha256 = sha256_object(all fields except review_sha256)`.
   - No builder CLI exists in the frozen scripts; it is an independently authored record. The writer rejects missing/invalid review before materializing TeX/Bib/style. This is distinct from the post-render `semantic-editorial-review-v2.json`.

2. **Full source pass** (existing surface required; exact canonical bytes):
   - Weekly: same CLI as above with `--semantic-review sources/2026-W34/publication/v2/reader-surface-semantic-review-v2.json` (omit `--materialize-surface-only`).
   - Longform: `python3 -B -m scripts.survey_longform_semantic_publication_v2 --repo-root <copy> --state sources/SP-efficient-llm-2026/production-state.json --input sources/SP-efficient-llm-2026/execution/reader-repair/longform-input-r2.json --semantic-review sources/SP-efficient-llm-2026/publication/v2/reader-surface-semantic-review-v2.json`.
   - Outputs: `{survey_root}/{main.tex,references.bib,jgaisurvey.sty}`, `publication/v2/interactive-semantic-publication-input.json`, `publication/v2/validated-source-manifest.json`; Weekly also `publication/v2/quality/subject-entity-property-binding.json`. Longform pass 2 refuses if the surface is absent; it does not silently do pass 1. Neither route creates the manuscript, reviews, Gate, bundle or PDF.

3. **Receipt/replay check**: call `survey_weekly_derivation_v2.validate_receipt` or `survey_longform_generated_v2.validate_receipt` (no CLI main). Both verify receipt envelope, exact inputs, current committed tool closure/basis and deterministic output replay; Longform reloads the persisted pre-TeX review; Weekly's Gate validation reloads it. `current-proof-v4` is synthetic only, not real W34/SP replay.

4. **TeX/PDF build**: no normal local CLI exists for the initial route in these scripts (CI uses TeX Live 2026/latexmk; the test harness builds in a disposable directory with lualatex → biber → lualatex → lualatex and transfers exact PDF). Build from the exact three inputs in a disposable directory and transfer only `main.pdf` to `{survey_root}/main.pdf` (`main.log`/`main.pdf.sha256` are allowed; `.aux/.bbl/.toc` etc. are rejected by `validate_survey_build_directory`). Stage expects `publication-pdf` at `{survey_root}/main.pdf`. `.latexmkrc` is a fixed recipe but is not allowed in `{survey_root}`; copy it into the disposable directory if using latexmk.

5. **Reader manuscript, quality/reviews, Gate** (after source; post-render items need exact PDF/page count):
   - `reader-manuscript-v2.json` via `survey_reader_publication_v2.build_manuscript_manifest` (no CLI): binds exact `main.tex`, `references.bib`, `jgaisurvey.sty`, Profile/Architecture/approval, exact package coverage and reader requirements; runs fidelity/scan and READY checks. W34: 5 packages ×2 must-cover requirements, requirements `FINAL_SYNTHESIS` + `WEEKLY_COMMUNITY_MOVEMENT`. SP: 15 must-cover obligations, requirement `FINAL_SYNTHESIS`, with exact TeX block locations.
   - Deterministic results (Weekly subject binder already written; `IDENTIFIER_PRESERVATION`, `PDF_PREFLIGHT`, and SP `EMPTY_WRAPPER_SUPPRESSION` still need exact result artifacts) → `quality-regression-bundle-v2.json` via `survey_quality_v2.build_bundle`. The existing `survey_semantic_quality_v2.py` CLI is incompatible here (`stage:semantic-publication-validation` action and different PDF path).
   - Post-render `semantic-editorial-review-v2.json` and `visual-review-v2.json` via `survey_reader_publication_v2.build_review_record` (no CLI), binding manuscript/source/PDF/page_count and required check families; these are not the pre-TeX surface review.
   - `reader-surface-gate-v2.json` via `survey_reader_publication_v2.build_reader_surface_gate` using the pre-TeX semantic review; stage validation requires this seventh artifact although `config/survey-production-v2.json` DRAFT_COMPLETE `artifacts` lists only six.
   - Stage validation: `python3 -B -m scripts.survey_stage_validation_v2 --repo-root <copy> --state sources/<issue>/production-state.json --artifact <all 7 names>=<rel> --output sources/<issue>/orchestration/v2/stage-validation/<name>.json --recorded-at <UTC>` → `CORE_STAGE_CONTRACT` report; then `python3 -B -m scripts.survey_agent_control_v2 --repo-root <copy> advance-stage --state ... --artifact ... --reviews <reviews.json> --summary ... --recorded-at ...` → checkpoint `orchestration/v2/checkpoints/DRAFT_COMPLETE.json` and State `VALIDATED_DRAFT`.

## 3. Reader eligibility still unverified / open conflicts

- W34 R3 surface is not yet materialized or independently reviewed; the only W34 content review covers R2 and records B1/B2 blockers. SP has no blocking finding within its bounded content review, but neither route has a formal pre-TeX semantic PASS record.
- No real source materialization/receipt/readback, manuscript, post-render review, quality bundle, Gate, TeX/PDF build or visual inspection has run for W34 or SP. PDF layout/glyph risks remain unverified (including SP D093 `<45%`, long URLs and table layout), and no exact page counts exist.
- Config DRAFT_COMPLETE handler/validator `stage:reader-publication-validation` / `validate:reader-publication` are not registered in `survey_handlers_v2.register_handlers` (only `stage:semantic-publication-validation` / `validate:semantic-publication`). Direct stage-validation and `advance-stage` CLIs do not use that registry, but the normal orchestrator handler path is blocked.
- New Longform writer does not generate quality deterministic files (subject, empty-wrapper, PDF preflight); legacy `run_semantic_publication_v2_interactive_base.py` does but requires `stage:semantic-publication-validation` and a different input schema. Manuscript/review/Gate builders have no CLI entry point.
- States remain `DRAFT_COMPLETE` / `stage:reader-publication-validation`, Preview pending; no Validation checkpoint, Candidate, Approval, Freeze or Release. Completion receipts exist and no guard file was observed, but live READY/stage validation was not executed. Renewal/editorial replay on real data is also unverified; only synthetic current proof v4 exists.

## 4. Offline environment visibility (read-only; no TeX executed)

- `shutil.which` in current environment: none for `lualatex`, `latexmk`, `biber`, `kpsewhich`, `tlmgr`. PATH is `/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:...`.
- Known TinyTeX path `/home/eariver/.TinyTeX/bin/x86_64-linux` is present (TeX Live 2026) and holds `lualatex` → `luahbtex` (9,515,512 B), `latexmk` → `texmf-dist/scripts/latexmk/latexmk.pl` (565,813 B), `biber` (32,761,927 B), plus kpsewhich/tlmgr; `texmf-var/web2c/luahbtex/lualatex.fmt` exists. `/home/eariver/.local/bin` has lualatex/latexmk links but no biber, so TinyTeX's bin directory (or controlled PATH) is required. `/usr/bin/perl` exists for latexmk.
- HaranoAji fonts are visible under `/home/eariver/.TinyTeX/texmf-dist/fonts/opentype/public/haranoaji/`: Mincho Regular/Bold/Light and Gothic Regular/Bold/Medium/Heavy (7 OTF files), plus `tex/latex/haranoaji/{HaranoAjiGothic,HaranoAjiMincho}.fontspec`. `luatexja-preset.sty`'s `haranoaji` preset references exactly those filenames and all `deluxe` faces are present.
- Required TeX files are visible in TinyTeX: `jlreq.cls`, `luatexja.sty`, `luatexja-fontspec.sty`, `luatexja-preset.sty`, `fontspec.sty`, `geometry.sty`, `xcolor.sty`, `graphicx.sty`, `booktabs.sty`, `tabularx.sty`, `array.sty`, `multicol.sty`, `needspace.sty`, `rotating.sty` (under `tex/latex/graphics`), `enumitem.sty`, `tcolorbox.sty`, `fancyhdr.sty`, `xurl.sty`, `hyperref.sty`, `bookmark.sty`, `etoolbox.sty`, `biblatex.sty`, and `numeric.bbx`/`numeric.cbx`. This is filesystem visibility only; no TeX/format smoke test or installation was performed.
- Python 3.14.4 with `jsonschema` 4.23.0 and `pypdf` 6.16.2 is visible under `/home/eariver/.local/lib/python3.14/site-packages` (current `PYTHONUSERBASE` unset; prior proof used `/home/eariver/.local` explicitly).
