# Weekly layout recheck — independent-code whitespace fix (2026-12-26)

Status: correction complete; bounded pure/tests/development-TeX checks PASS.
Only the same Weekly files were edited:

- `scripts/survey_weekly_derivation_v2.py`:
  SHA256 `6cd9736c2ef1de0b483f86d767bd3416e786ac536be2b2ad5166ff897751b884`
  (146,364 B; prior `e3ba287b…`, 146,361 B).
- `tests/test_reader_integration_weekly.py`:
  SHA256 `67064416800c10fbad8e74c31e80214f8aabb8bf3ce34b29b9692d2252ee8e79`
  (87,191 B; prior `733d8100…`, 84,709 B).
- Shared style untouched: `templates/survey/jgaisurvey.sty` `b1f92004…`, 6,620 B.
- W34 input unchanged: `sources/2026-W34/publication/v2/reader-surface-input-v2.json`
  `f4f029ee…`, 101,135 B. No `__pycache__`/`.pyc` created.

## Fix and test update

`_escape_table_text` now inserts `\allowbreak{}` (braced control word) after
`/`, escaped `\_`, and `／`, instead of `\allowbreak ` (control word plus space).
The old form consumed the following source space during TeX tokenization;
`\allowbreak{}` preserves the original following space/tab/newline source bytes
verbatim and adds no visible spacing when no space was present.

Affected tests updated: both previous `replace("\\allowbreak ", "")` checks
(R2/fixture and pure layout), explicit negative assertion for the old marker,
new synthetic table cells with `"A/ B"`, `"Detail/A_ B"`, `"Q_ B"`, `"R／ S"`
and no-space controls, plus new
`test_weekly_table_break_marker_preserves_following_whitespace` cases for `/`,
`_`, `／`, doubled spaces, tab, newline, and no-space controls (exact source
retention and marker-free equality to `tex_escape`). R2 tests now assert the
real R2 render contains `\allowbreak{}` and contains no old `\allowbreak `
marker while preserving every table cell (marker stripped) and citation key.

Test job `recheck-weekly-tests-20261226T062200Z` (result SHA256
`8893f7db315b0d1490b9b6de26cd94cafec5f86c176556f431191d9651b45cee`, PASS;
Python `-B`, `PYTHONDONTWRITEBYTECODE=1`; no Git commands):

- `ReaderIntegrationWeeklyLayoutTests`: 3/3 OK in 0.001 s (stderr SHA
  `fdc2f9db59f054df8c5fc3088e61738594def99d9076e8c064b1ec50212b1c51`).
- `ReaderIntegrationWeeklyR2Tests` (with `JGAS_READER_INTEGRATION_INPUTS=notes/rephase-1-reader-integration-20261222`):
  2/2 OK in 14.634 s (stderr SHA `841e79149c8904289aa4abe8443f0d18020331b335dbf8b4c3d8db29a27da46f`).
  Git-based fixture/writer classes were not run per the no-Git boundary.

## W34 pure check

Job `recheck-weekly-pure-20261226T061200Z` (result SHA
`27be6dc794dca9a494880fae72c8efb047fa7b59446c0e24889b9c3c48c4d46d`,
status PASS): W34 main SHA `72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19`,
54,260 B; bibliography SHA `c5bdc3f9…`; deterministic render equal;
`validate_reader_input`/`validate_generated_closure` pass; gate lexical scan
0 findings/0 blocking. Marker count 8 = expected 8, old `\allowbreak ` count 0;
all 5 longtables/22 rows/5 `\endhead`; 167 citation occurrences in exact
source order across 57 unique keys; 57 `@online{` entries; 5/22 table cells
exact after removing `\allowbreak{}`; balanced multicols; 1 `\clearpage`;
no `tabularx`, `twocolumn`, `onecolumn`, or table/figure floats.

## W34 development renderer smoke

Job `smoke-weekly-recheck-20261226T061200Z` (result SHA
`c0d11dbda42cd5bd3f18f83d67b64f77090200d1847172cf296c33314170b938`):
`PDF_ASSEMBLED`, `STEPS_COMPLETED` 4/4 rc 0, 15 pages, log QA PASS, elapsed
68.166 s. PDF SHA `9d3378f951690ff0009d3871e19764d9f75c05baefffa46fea41df1e91d865b0`
(380,581 B); main SHA `72002cab…`; log SHA `5ee16aea…` (99,109 B); module SHA
`6cd9736c…`; shared cache unchanged `530104a7…` pre/post; 0 overfull/underfull
hbox/vbox, 0 missing chars, 0 undefined references/citations, 0 biblatex rerun,
`layout_finding_count=0`, `route_blocking_count=0`. Page bottoms match v4:
p2 797.7, p3 756.8, p6 708.6, p7 711.4, p9 755.8, p11/12 etc; p15 237.5 final
reference tail; 167 internal citation links, 63 URI segments/53 unique URLs,
0 outside page, 0 intra-URL spaces; `allowbreak` absent from PDF text; build
main.tex has 8 `\allowbreak{}` and 0 old markers.

## Actual TeX rendered space-after checks (separate jobs)

- Failed job retained: `tex-space-after-20261226T061500Z` (status FAIL, result
  SHA `dac5aedf…`; PDF `b7df22d2…`, 43,602 B; 2 pages; all 4 steps rc 0; log
  counts 0; slash/underscore/tab/newline checks true). Failure was the initial
  literal-extraction expectation for `E／ F`: luatexja renders fullwidth slash
  with automatic pre-slash spacing and extraction emits `E ／F` for both plain
  `E／ F` and `E／F`; source had correctly retained the space.
- Probe job `tex-space-after-probe-20261226T061800Z` (1-page PDF `7c2c118a…`):
  plain `E／ F`, `E／F`, `E／\allowbreak{} F`, `E／\allowbreak{}F` all extract
  `E ／F`; plain and marked slash/underscore preserve spaces (`A/ B`, `C_ D`).
- Passing job `tex-space-after-v2-20261226T062000Z` (status PASS, result SHA
  `e3d99a7257c65018b9d1a83e65d0eb5bd10cda047be3f7923ecdd1d9a0a45fd6`):
  2 pages, all 4 steps rc 0, log SHA `93330af4…` (85,943 B), all log counts 0.
  Synthetic main SHA `1100cf3db5d8935b052ccf2c84a56efaa1f0821b63751ffdeab9e45f1ff4c32d`;
  PDF SHA `b06647aabe0ed4164cba9786c9637ae3338d289fb339cf6d10f8ed89d07301c8`
  (43,903 B). Source checks all true (`A/\allowbreak{} B`,
  `C\_\allowbreak{} D`, `E／\allowbreak{} F`, `E／\allowbreak{}F`,
  `G/\allowbreak{}\tH`, `I/\allowbreak{}\nJ`, no old marker). Extracted PDF
  text contains `A/ B`, `A/B`, `C_ D`, `C_D`, `G/ H`, `I/ J`; fullwidth
  geometry matches plain controls: table space cell gap after `／` = 3.317 pt
  vs plain space 3.317 pt; table no-space cell 2.490 pt vs plain 2.491 pt
  (space is retained geometrically; luatexja extraction gives `E ／F`).

## Limitations

Development smoke/pure/TeX diagnostics only: no State, writer, receipt, Gate,
approval, source output or publication acceptance; no Git, network, subagent,
install or commit; local TinyTeX TL2026 only; shared style unchanged; failed
v1 assumption job and earlier v4/old marker evidence retained. Prior
`weekly.md` remains historical; this recheck supersedes only the whitespace
correction.
