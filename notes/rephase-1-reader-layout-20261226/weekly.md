# Weekly layout repair — development validation (2026-12-26)

Status: bounded Weekly renderer repair implemented and diagnostically exercised;
development smoke only (not a source output, visual acceptance, State/writer/Gate
run, or commit). Work confined to
`.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/candidate-work`:
`scripts/survey_weekly_derivation_v2.py` and
`tests/test_reader_integration_weekly.py`. Shared style was not edited.

## Changed files and pins

- Renderer: `scripts/survey_weekly_derivation_v2.py`
  SHA256 `e3ba287b3f4876e54cd8e449edd043313ac941b28dc4465063972d8c5fc29158`
  (baseline copy was `03c37c60b37c2858dff0c4592ba92381cd8e23c0879a8d78be713e713fb4bd72`).
- Tests: `tests/test_reader_integration_weekly.py`
  SHA256 `733d810030db73e62c200776cc9b9d6e027f6a6b656f7c137392978c2376c6b0`
  (baseline copy was `eb555d3a863572ea9d087e8b013a5e8145739abbf8c68e8d60373f5413eaa176`).
- Shared style (already changed by separate author before this work; untouched
  here): `templates/survey/jgaisurvey.sty` SHA256
  `b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11`, 6,620 B.
- R3 reader input exercised: `sources/2026-W34/publication/v2/reader-surface-input-v2.json`
  SHA256 `f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a`, 101,135 B.
- Separate-author concurrent change observed in the shared author root:
  `scripts/survey_longform_generated_v2.py` mtime 2026-12-26 13:55 JST (SHA256
  `dbe75ac5…`); it is outside this Weekly edit and not read/used by the Weekly
  smoke route. Weekly pins above remained unchanged after the final job.

## Renderer changes

- Weekly body is now balanced `multicols` two-column prose; structured tables
  are full-width (non-floating) `longtable` regions between column regions in
  original block/package order. Package headings/decks and non-table prose stay
  in the balanced column flow; prose resumes in columns after each table.
- `longtable` column widths are general equal fractions of `\linewidth` after
  inter-column `\tabcolsep`; `\endhead` repeats the header after a page break;
  booktabs rules preserved. `\usepackage{longtable}` is emitted in main.tex
  (local TinyTeX `longtable.sty` present, 16,761 B, SHA256
  `d1074f79197cd8dc8bc1bdc546d5844ec2cd876c206b2e5935ede4a2003d51b1`).
- Table cell text keeps `tex_escape` output and gains invisible legal break
  opportunities (`\allowbreak` after `/`, escaped `\_`, and full-width `／`);
  no visible text changed. Escaping is otherwise unchanged.
- Removed global `\twocolumn`/`\onecolumn` and non-cover `\clearpage`
  transitions (only the cover `\clearpage` remains). Front matter leads into the
  body columns; summary and one-column full References follow naturally. Local
  `\Needspace` guards: packages 0.28, tables 0.20, community 0.24,
  summary/References 0.18 `\textheight`. No font-size change, suppression,
  padding, or issue-specific branching.

## Development jobs (all preserved, fresh, under `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/`)

- `smoke-weekly-baseline-20261226T044550Z` (pre-change renderer, current style):
  16 pages, PDF SHA256 `55eecbaefcd885f065bb1d864ac62fbfa339200a6392f3d6ca0f038fc538bcad`,
  381,356 B; `overfull_hbox=2`, `overfull_vbox=1`,
  `layout_finding_count=3`, log status FAIL (B1/B2 reproduced).
- `smoke-weekly-v1-20261226T045500Z` (full-width tabularx only): 15 pages,
  PASS, PDF `a60c9181eef0785de06109a0a527c4346c2b8a44385dc9b431d51665eb878921`;
  remaining page-bottom gaps p3 186.9 pt, p9 221.7 pt, p11 145.5 pt.
- `smoke-weekly-v2-20261226T045900Z` (longtable without header repetition or
  table guard): 15 pages, PASS, PDF
  `f58f349990735daac9467357a02569e1f85feaa577bcf29ab41a15806343394a`;
  rejected defect: p7 ended with an orphaned table header and p8 rows had no
  repeated header.
- `smoke-weekly-v3-20261226T050500Z` (repeated header + 0.24 table guard):
  15 pages, PASS, PDF
  `64dd00ce9a44abc9a4df2099435c683562bf89e44c155d5ae9a0cfb428b9c267`;
  p3 still had 186.9 pt bottom gap before table page.
- **Final `smoke-weekly-v4-20261226T051100Z`** (0.20 table guard): 15 pages,
  PASS, 0 overfull/underfull hbox/vbox, 0 missing characters, 0 undefined
  references/citations, 0 biblatex rerun, `layout_finding_count=0`,
  `route_blocking_count=0`, `log_qa_status=PASS`, shared cache unchanged
  (`530104a7815cb96aa224212b7d0c5af9d1be5953fde396454cbd6922c3d30e06` pre/post),
  elapsed 57.138 s, all four steps rc 0. Pins from `summary.log`/`result.json`:
  module `e3ba287b…`, main `704ee44c0cc832c2c309143aa190349b6c504a20f51c830f1cd1a03446604f85`
  (54,252 B), bibliography `c5bdc3f950a73001dd55750541810bb380f009e28c7acd23a513c84919dcab46`,
  PDF `4b51d7f25b4300b0665442ed4dbd9942f72630fbf3794114fb50323cc62fc202`
  (380,581 B), main.log `5ee16aea49f6d546397bf20b7de6ea34db0c395573b84380732b652c33653df5`
  (99,109 B), bytecode launched `-B` true / no `__pycache__` observed.

### Final measured layout (v4)

- Page body bottoms (body limit ~797.7 pt): p1 744.6 (cover); p2 797.7;
  p3 756.8 (table header + first row; continues p4 with repeated header);
  p4 797.7; p5 797.7; p6 708.6 (chapter guard gap 89.1); p7 711.4 (table guard
  gap 86.3); p8 797.7; p9 755.8 (table header + first two rows; continues p10
  with repeated header); p10 797.7; p11 797.7; p12 774.2; p13 762.3; p14 779.5;
  p15 237.5 (end-of-references tail, normal final-page fill; not padded).
- Five whole tables occur across p3/p4 (package 1), p6 (package 2), p8
  (package 3), p9/p10 (package 4), p11 (package 5); all 22 rows and cells
  present. No overfull vbox/hbox; no words/links outside page; 0 significant
  word-box collisions outside the normal cover title metric.
- Coverage/links: all surface visible strings were checked against extracted
  text (whole-string mismatches are column/page-break extraction-order or
  normal TeX hyphenation artifacts; 5-char windows leave only 3 boundary
  windows); 0 missing table cells, 0 missing bibliography URLs;
  167 internal citation links = 167 source citation-key occurrences across 57
  entries, all resolve to named destinations on bibliography pages 12–15;
  63 URI link segments covering all 53 unique URLs match displayed URL text,
  0 URL annotation rects outside the page, 0 spaces inserted inside URL text.
  57 `@online{` entries preserved. Raw source gate lexical scan: 0 findings;
  `validate_reader_input` and `validate_generated_closure` pass; re-render is
  byte-identical.

## Shared style note

No shared style edit was made. The already-changed shared style (SHA above)
yielded clean URL extraction, annotation/text agreement, clickable targets and
zero URL spacing issues in v4; no additional Weekly shared-style fix is reported
needed from this scope. B3/URL behavior is therefore attributable to the
separate style change already present, not this weekly renderer edit.

## Case for changed tests

`tests/test_reader_integration_weekly.py` previously hard-coded
`\begin{tabularx}` counts/spec at the current-route assertions (R3 integration
lines ~439–442, fixture lines ~726/742, writer line ~1385). Because Weekly
structured tables are now full-width breakable `longtable` regions outside
balanced `multicols`, those literal assertions were replaced narrowly with
semantic checks: 5 tables/22 rows, 5 `longtable`/`endhead` pairs, balanced
multicols depth with every table outside columns and non-floating, no
`twocolumn`/`onecolumn`, only cover `\clearpage`, escaped header/cell content
preserved (after removing non-visible `\allowbreak`), row citation keys
present, and legacy/body table absence/presence by `longtable`. Two new pure
tests in `ReaderIntegrationWeeklyLayoutTests` cover balanced multicols, full
width fractional column spec, legal slash/underscore break opportunities with
escaping, content order, guards, deterministic re-render, and table-first
block transitions without empty multicols. The focused pure class passed:
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest -v tests.test_reader_integration_weekly.ReaderIntegrationWeeklyLayoutTests`
(2/2 OK). Real R3/fixture classes were not executed because they create Git
fixtures (no-Git boundary); their updated assertions were checked on direct
pure renderer output and passed. No other test files were edited.

## Limitations

Development renderer smoke only: no State, writer, receipt, Gate, architecture/
publication review, source materialization, Candidate/Preview/Release,
production or adoption claim; no Git command, network, subagent, install,
commit, or project workflow was used; no shared style edit. Local TinyTeX
TL2026 with `longtable.sty` only; not cross-environment proof. Iterative jobs
v1–v3 are preserved evidence with disclosed defects, not final outputs. Page
count 15 is measured development context (W34 planning target 15/max 16), not
acceptance; final page tail is intentionally not padded. No independent visual
or semantic review was performed here.
