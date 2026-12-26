# Reader layout repair — bounded static contract

Status: read-only Co-worker analysis (2026-12-26), per
[astra-resolution](astra-resolution.md) §1 and the 2026-12-26 source closeout.
Source inspected: `.rephase-1-editorial-runtime/reader-source-r3-20261225T182841Z/candidate-work`
(tool epoch `0ba0018d…`); no project imports/execution, TeX, network, subagents
or Git commands. Only this file was written.

## 1. Actual rendering owners and consumers

- **Weekly renderer**: `scripts/survey_weekly_derivation_v2.py`
  - `render_main(surface)` `:2080-2125`, helpers `_render_surface_block` `:2067-2077`,
    `_render_structured_table` `:2036-2064`, `_cite` `:2032-2033`, shared
    `tex_escape` from `render_article_draft_tex.py:1`.
  - `render_bibliography(surface)` `:2128-2151`; closure guard
    `validate_generated_closure` `:2154-2162`.
  - `validate_reader_input` `:1885-2029`; current receipt replay
    `validate_receipt` `:2821-2868`; writer `survey_weekly_semantic_publication_v2.py:285-342`.
  - Tool closure `_CANON_WEEKLY_G76` `:39-81` (36 paths: G71 29 + DM022 7; includes
    renderer, publication, style `templates/survey/jgaisurvey.sty`, schemas,
    `.latexmkrc`, renewal modules). `_verify_head_bytes` `:2663-2717`.
- **Longform/Special renderer**: `scripts/survey_longform_generated_v2.py`
  - `render_main(surface)` `:344-572`; `_cite` `:243-257`; URL check `:260-265`;
    heading/optional-arg safety `:268-341`; `render_bibliography` `:575-607`;
    closure guard `:610-633`.
  - Receipt/tool validation: `verify_tool_basis` `:681-744`, `build_receipt`
    `:779-812`, `validate_receipt` `:838-931`; closure `:56-103` (G76 41 paths);
    writer `survey_longform_semantic_publication_v2.py:344-721` (pass1 surface-only,
    pass2 full source + receipt).
  - Surface projection/validation lives separately in
    `survey_longform_derivation_v2.py` (no rendering/writes; `validate_longform_reader_input`
    `:1745-1766`, `canonical_reader_bytes` `:1769-1771`).
- **Consumers that must keep working**:
  - `survey_reader_surface_gate_v2.py`: scans generated TeX/Bib after masking only
    a fixed structural-macro list `:526-567`; receipt/Gate route checks `:1404-1480`.
  - `survey_reader_fidelity_v2.py`: parses `\section`/`\subsection` headings with
    `[^{}]+` (`:23`, `:105-184`); computes visible chars/citations; enforces
    LONGFORM visual evidence markers `:410-446` and below-target density `:480-499`.
  - `survey_reader_publication_v2.py`: canonical manuscript primary must be
    `survey_root/main.tex` `:413-449`; strict PDF page-count/review authority.
  - `survey_editorial_staged_source_v2.py` (`:1050-1081`, `:2120-2160`),
    `survey_editorial_publication_v2.py` (`:1072-1202`, `:2235-2260`),
    `survey_versioned_renewal_source_v2.py` (`:2050-2130`),
    `survey_versioned_renewal_v2.py` (`:1399-1423`, `:3733-3743`),
    `survey_versioned_renewal_history_v2.py` (style/tool epoch pins),
    `survey_weekly_mechanical_refresh_v2.py` (`:1147-1259`) all replay or pin
    the current renderer + style template.
  - Legacy/non-current: `templates/survey/weekly-final-main.tex.in`,
    `weekly-article-smoke-main.tex.in`, `assemble_weekly_issue.py`,
    `finalize_weekly_issue.py`, `finalize_special_validated_draft.py`, many
    `revise_special_*` scripts include or assume the shared style; do not
    edit those or the legacy interactive base as a shortcut.

## 2. Weekly immutables (current generated route)

- Fixed document structure: A4/10pt `jlreq`; cover (`\surveycover`), page break,
  unnumbered front heading + lede + `claimboundary` scope notes, `\twocolumn`,
  each package `\section` + `\label{pkg:…}` + `\sectionkicker` + bold deck with
  citations + blocks, optional community section, `\clearpage\onecolumn` issue
  summary (`\label{sec:issue-summary}` + kicker), `\clearpage\onecolumn`
  `\printbibliography[title=…]`. Cover, front matter, synthesis and References
  are one-column; package body is the magazine two-column identity.
- Structured tables currently: `\noindent\begin{tabularx}{\linewidth}{@{}XXXX@{}}`,
  `\toprule/\midrule/\bottomrule`, all header/row cell text via `tex_escape`,
  row citations appended intact, then `\par\medskip`. Each row has nonempty cells
  and nonempty citations (`validate_reader_input` `:1970-2001`); all 5 W34 tables
  are structured. Ordinary blocks are `\noindent text \cite…\par\medskip` or
  `claimboundary`.
- Bibliography: one `@online{key, title, author, url, urldate}` per row; 57 rows
  in W34 (primary plus supporting keys); order/keys/URLs/urldates preserved;
  escaping and URL/brace validation in `render_bibliography` `:2132-2151`.
- All visible text, headings, decks, citations, URLs, order and claim boundaries
  are derived only from the reviewed reader object/surface; no post-review Draft
  reread, no issue-specific branching, no dropped/changed content.
- Visual blockers to repair are mechanical, not content: unbreakable tall
  `tabularx` overflow/collisions/half-empty columns (B1/B2/B4), `\Urlmuskip`
  stretch (B3, style `:54`), forced page-mode whitespace (B5). Preserve readable
  type size and current page budget context (W34 Architecture target 15/max 16;
  targets are planning signals, not quotas; never pad or shrink type).

## 3. SP/LONGFORM immutables (current generated route)

- Fixed document structure: A4/10pt `jlreq`; setup/cover metadata; `\surveycover`;
  front `\section*` + `\addcontentsline{toc}{section}` + lede + claimboundary;
  `\tableofcontents`; each package comment, `\section` (with `\label{pkg:…}`),
  kicker, deck (+ optional qualifier), `themeoverview` table, two-column
  `multicols` narrative, `wideflow` timeline table, two-column synthesis,
  `claimboundary`, `technical_notes` heading and per-note `technicalnote`
  (title, chronology, points, limitation, primary URL, optional supporting URLs);
  cross-family `\section` + kicker + comparison table with `\scriptsize`; final
  summary; `\printbibliography`. 132 bibliography rows in SP R3; 130 notes.
- Policy invariants (`docs/special-layout-policy.md`; enforced in
  `survey_reader_fidelity_v2.py:410-446`): default normal Special is **mixed
  layout** — full-width one-column chapter headings/front matter/wide tables/
  synthesis/Technical Notes, **two-column balanced narrative body**, **one-column
  References**. Normal two-column narrative cannot be replaced without the
  explicit Architecture extension; wide-surfaces-full-width and references-one-column
  remain mandatory. Visual review must still record exact PDF evidence.
- Page-transition/guard policy: do not use global `twocolumn -> clearpage ->
  onecolumn`; chapter starts adaptive; avoid aggressive `Needspace` inside
  `multicols`; Technical Notes must not start with unconditional `\clearpage`;
  a page must not begin with only a URL/tiny card remainder; limitation-final-line
  and Primary URL/at-least-first-URL must stay coherent; large cards stay
  breakable without recreating large whitespace; final synthesis → References
  should not leave an unnecessary sparse page; no padding/shrinking to chase
  page targets (SP Architecture: target 60 / max 75; below-target triggers
  `page-plan:<actual>/<target>` + density-review evidence, not automatic failure).
- Current blockers: technical-note tail/URL-only page tops (B1), reference URL
  overfull (B2), orphaned chapter heading from weak `\Needspace{0.24\textheight}`
  (B3), summary/References forced whitespace (B4), URL glue stretch (B5), and
  first TOC/outline targeting cover because `\addcontentsline` lacks an anchor
  (B6). Title order/fidelity, all text, citations, URLs and note fields must
  survive any markup change.

## 4. Shared style and generated-markup constraints

- Both writers copy `templates/survey/jgaisurvey.sty` byte-for-byte into
  `survey_root/jgaisurvey.sty` (Weekly `:319-323`; Longform `:610-642`).
  `survey_root` may contain only `main.tex`, `references.bib`, `jgaisurvey.sty`
  plus PDF outputs; no new local TeX/style/input files or assets.
- Closure guards require exactly one `\usepackage{jgaisurvey}` and one
  `\addbibresource{references.bib}`; forbid `\input`/`\include` (including
  unbraced) in generated main/style; Longform requires exactly one
  `\renewcommand{\contentsname}`. Style has no repository includes.
- `tex_escape` all surface values. Heading/syntax safety: `{}~^\` refused in
  headings; `[]`, newline/CR refused in optional-arg titles (`:268-341`).
  Generated markup must keep raw `\section{...}`/`\subsection*{...}` headings
  parseable by `_HEADING` (`[^{}]+`) and keep citation commands matching
  `_CITATION` (`\cite{...}`); keep `\label{pkg:...}`/`\label{sec:issue-summary}`
  and citation keys/order.
- Surface gate masks only fixed structural macros (label, cite, Needspace,
  documentclass/usepackage, bibliography, addbibresource, input/include,
  pagestyle, ref/pageref). New layout commands/options must not emit
  reader-visible or internal-token text that triggers lexical lint or changes
  reader text; add no non-surface prose. Comments are masked.
- Style changes are shared by Weekly and Special (and legacy template paths).
  Keep package loading compatible with offline TinyTeX 2026 and no shell escape/
  external files; verify any new package exists locally before using it. Avoid
  shrinking type or changing semantic boxes/labels; preserve `\Urlmuskip`
  handling for inline URLs and bibliography links. `xurl`/hyperref/biblatex
  behavior must keep all link annotations inside pages and link targets exact.
- Keep deterministic purity: no timestamps, ambient reads, randomness, network,
  issue-specific branches or log suppression; output must replay byte-exact.

## 5. Current / historical replay and tool-epoch hazards

- Changing `templates/survey/jgaisurvey.sty` or either renderer changes
  deterministic output bytes and **all** tool pinning. `validate_receipt`
  recomputes main/bib/style from the *current* renderer/template for both routes
  (Weekly `:2854-2867`; Longform `:917-930`) and compares exact bytes/hashes to
  the receipt. `_verify_head_bytes`/`verify_tool_basis` require recorded commit
  ancestor, unchanged control paths vs HEAD, clean worktree over control paths,
  and exact G76 closure bytes at recorded commit and HEAD.
- Therefore old R3 source receipts/outputs cannot be replayed under changed
  code/template; changing files must create a new committed tool epoch in the
  future isolated repair copy (not this read-only unit), with **new source
  receipts and new output slots**. Do not edit/overwrite old generated TeX,
  receipts, surfaces, reviews or PDFs; the old turn's R3 emission remains
  byte-bound history. Do not add new Python modules/imports (would require G76
  closure expansion/return to Astra); keep modifications to existing renderer
  paths + shared style (+ tests) unless separately authorized.
- Same-tool current proofs in `survey_versioned_renewal_source_v2.py:2050-2130`
  explicitly require trio style == current template and re-render main/bib; old
  renewal proofs/U/C targets become historical own-epoch evidence, not current
  tool basis. `survey_versioned_renewal_history_v2.py:2475-2500` verifies staged
  style at the producer commit, not live equality — preserve that distinction.
  `survey_weekly_mechanical_refresh_v2.py:1155-1205` allows only
  `scripts/survey_weekly_derivation_v2.py` as old→HEAD change; shared style or
  Longform changes make old mechanical refresh refuse.
- `survey_editorial_staged_source_v2` / `survey_editorial_publication_v2` pin
  staged source trio/tool bytes and replay current renderers; old staged
  proposals/publication receipts are not automatically compatible with a new
  renderer/style. Preserve old artifacts and produce new staged/source receipts.
- If reader-surface JSON bytes remain identical, old surface semantic reviews
  still bind those exact bytes, but they do not validate new generated TeX,
  receipts, PDFs or visual review. If any surface text/JSON changes, the R3
  semantic reviews are stale and require fresh semantic review. Always require
  fresh exact-PDF visual review for new bytes; never transfer prior visual
  verdicts or reuse failed diagnostic PDFs.
- Historical `survey_weekly_mechanical_refresh`, `survey_versioned_renewal_*`
  and legacy `revise_special_*` tests/scripts hardcode old marker strings and
  epochs; do not run old runners or use them as replay authority. Existing real
  W34/SP artifacts and level of review remain untouched.

## 6. Recommended minimal compatible repair directions

1. **Shared URL/style fix (W34 B3, SP B2/B5)**: remove positive stretch in
   `\Urlmuskip` (`style:54`); keep URL links clickable and extraction clean;
   ensure long query URLs can legally wrap without overfull lines (check
   `xurl`/biblatex URL break setup, optionally URL-safe ragged bibliography
   lines). Re-render and verify no intra-URL inserted spaces/overfull boxes and
   all URL annotations match visible text.
2. **General breakable table strategy (W34 B1/B2/B4)**: replace the single
   unbreakable `tabularx` block for structured Weekly tables with a general
   breakable row/panel construct or row-continuation scheme in the shared style/
   renderer; preserve 4-column header/rows/cells/citations/order and readable
   size. Add safe legal break opportunities for long slash/token cells (general
   cell rule, no issue-specific literal) and verify text extraction unchanged.
   Avoid per-issue hardcoding or type shrinking.
3. **Weekly page-mode balance (W34 B5)**: remove unnecessary forced `\clearpage`
   mode transitions; use balanced/local column flow or adaptive breaks so front
   matter, two-column body, one-column summary and References do not strand
   half-empty columns/pages. Keep the same section/block order and one-column
   references; check page count against planning envelope without padding.
4. **Longform chapter guard (SP B3)**: replace fixed weak `\Needspace{0.24…}`
   with a general heading/keep-with-next construct that keeps chapter
   heading/kicker/deck and opening theme overview together without aggressive
   `Needspace` inside `multicols` or large blank areas; test the p.32–33/p.38–39
   patterns on new bytes.
5. **Longform note tail policy (SP B1)**: keep `technicalnote` breakable but
   group reader-critical tail content (limitation tail + Primary URL/at least
   first URL, URL line not split/orphaned) using shared style/renderer logic;
   no unconditional `\clearpage`, no whole-card unbreakability, no huge guards.
   Verify no URL-only/tiny card page tops and no blank-page regression.
6. **Longform summary/References transition (SP B4)**: avoid unconditional
   `\clearpage`/mode switch after final synthesis; allow one-column References
   to follow naturally with adaptive space guard, keeping synthesis text and
   all bibliography entries intact. Note if page count falls below 60, review
   must record exact below-target density evidence rather than pad/shrink.
7. **TOC/first-anchor fix (SP B6)**: emit a real hyperref anchor (e.g.
   `\phantomsection` before the front `\addcontentsline`, or equivalent) so the
   first printed TOC link and PDF outline target the actual front heading page,
   not the cover; verify all other links unchanged.
8. **Keep boundaries**: modify only existing renderers + shared style and
   meaningful tests; no generated-file hand edits, no legacy revision-script or
   new module changes, no accepted record/State/approval edits, no runner replay
   or automatic commit/push.

## 7. Tests and hardcoded-test hazards

- Required regression scope (after authorized isolated implementation, using
  bytecode-off Python and disposable builds):
  - Pure renderer tests for deterministic replay, visible text/order/citations/
    URLs/labels preservation, closure/heading syntax, escaping, no dropped
    notes/rows (both actual R3 surfaces and synthetic edge fixtures).
  - Real rendered geometry/visual regression on new PDFs from both real R3
    inputs: zero overfull hbox/vbox (including vertical overflow/log patterns
    CI misses), no cell overlap, all link rects inside MediaBox, every URL
    annotation matches text, no spaces injected inside URLs, TOC/outline targets,
    note-tail/heading/orphan/blank-area checks, and preservation of all visible
    text, citations, notes, URLs and attribution. Verify content by extraction +
    geometry, not log cleanliness alone; repeat fresh independent visual review.
- Hardcoded current-route tests to update narrowly when markup changes:
  - `tests/test_reader_integration_weekly.py:439-442,726,742,1385` assert
    `\begin{tabularx}` count/empty-column spec; replace with semantic table/row/
    citation assertions where implementation changes.
  - `tests/test_reader_integration_longform.py:619,676,679-687,1466-1498`
    assert exact `themeoverview`/`\url`/`\cite`/`@online`/label counts/strings;
    keep content assertions; update only contract-irrelevant literal markup.
  - `tests/test_survey_longform_publication_integration_v2.py:884-895,1770-1771`
    assert exact `\renewcommand{\contentsname}`, URL/cite presence and closure.
  - `tests/test_survey_increment_b_weekly_derivation_v2.py:1084-1105` asserts
    exact bibliography escaping and closure declaration/include refusal.
  - `tests/test_survey_reader_fidelity_v2.py:307-382` and fixture tests
    (`test_survey_human_gate_v2.py:384-389`,
    `test_survey_publication_v2.py:234-240`,
    `test_survey_dm001_019_freeze_equivalence_v2.py:341-345`,
    `test_dm022_full_lifecycle_v2.py:2069-2072` etc.) pin required visual
    evidence markers; preserve marker semantics (do not weaken policy).
  - Many `tests/test_special_*` files hardcode legacy `technicalnote{Title}{role}`,
    `tabularx`, `Needspace`, `\clearpage`, `\printbibliography[title=…]`; these
    exercise legacy revision scripts, not the current generated reader route.
    Keep shared style syntactically compatible; do not rewrite those scripts or
    treat their old markup as current-route requirements.
- New tests should be added as targeted existing test modules (tests are not in
  tool closure/control roots); do not add a new script module/import into the
  renderer closure without restarting authority/closure review.

## 8. Stop boundary

Current R3 outputs, surfaces, reviews, receipts, failed PDFs and prior copies
stay intact. This unit is static analysis only; no implementation, commit,
push, preview, Gate, approval, State, Production or network action.
