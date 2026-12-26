# Independent technical review — reader layout repair (2026-12-26)

Role: independent technical reviewer per the workspace `AGENTS.md` role contract and
[`astra-resolution.md`](astra-resolution.md) §2. Read-only review of the candidate
worktree; no Git commands, no project imports, no runtime edits, no network, no
subagents. Scratch-only TeX/PDF diagnostics were run under `/tmp/opencode`.

- Baseline (read-only): `.rephase-1-editorial-runtime/reader-source-r3-20261225T182841Z/candidate-work`
  (tool epoch `0ba0018d…`, 12,376 files).
- Reviewed candidate: `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/candidate-work`
  (12,365 files; independent `.git`).
- Packet: `notes/rephase-1-reader-layout-20261226/`.

**Verdict: `CHANGES_REQUIRED`.** Scope and intended-input development evidence are
substantially clean, but two general-layout/text-preservation blockers remain:
(1) Weekly table escaping drops visible whitespace after `/`, `_`, `／`; (2) Special
note head/tail boxes are unbreakable with no page-height or URL-width guard, so
unusually tall cards / long or numerous URLs can overflow instead of staying
breakable.

## 1. Exact scope and machine SHA-256

Stdlib inventory diff (excluding `.git`) found **exactly 5 modified paths, 0 added
paths, 11 removed paths** (`old 12,376 → new 12,365` files). The 11 removed files are
the verified prior R3 generated/output additions (W34 6: 3 under `sources/2026-W34/
publication/v2`, 3 under `surveys/weekly/2026-W34`; SP 5: 2 under `sources/SP-
efficient-llm-2026/publication/v2`, 3 under `surveys/special/efficient-llm-2026`),
matching `setup.md`; all remain intact in the read-only baseline copy.

All five changed paths are within the authorized scope (shared style, two existing
renderers, two focused tests); no generated files, receipts, surfaces, State,
authority, schemas, or new modules were edited. No new Python imports were added to
either renderer (the new Special test adds stdlib `re`).

| Path | Baseline SHA-256 (bytes) | Candidate SHA-256 (bytes) | Mode |
| --- | --- | --- | --- |
| `templates/survey/jgaisurvey.sty` | `035645caa06eb77e5416ae7a54bc1fb7b987e0b575a02bd4b512bccb5d683aec` (6,569) | `b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11` (6,620) | `0o664` |
| `scripts/survey_weekly_derivation_v2.py` | `03c37c60b37c2858dff0c4592ba92381cd8e23c0879a8d78be713e713fb4bd72` (144,876) | `e3ba287b3f4876e54cd8e449edd043313ac941b28dc4465063972d8c5fc29158` (146,361) | `0o664` |
| `scripts/survey_longform_generated_v2.py` | `3717c4f1c93a8cf1b6fe1f84e56235abbe8f381eda8951a8400dfd99cdf82312` (48,891) | `7ac6d7d25af48b71227ce69845162ff7dacd31e619457aa75003b35015589a31` (52,254) | `0o664` |
| `tests/test_reader_integration_weekly.py` | `eb555d3a863572ea9d087e8b013a5e8145739abbf8c68e8d60373f5413eaa176` (76,751) | `733d810030db73e62c200776cc9b9d6e027f6a6b656f7c137392978c2376c6b0` (84,709) | `0o664` |
| `tests/test_reader_integration_longform.py` | `9ec7b034beed6c30479dc51196b48b7883da28bd967a5788b6a3c4c3b510f7f7` (80,166) | `a733b03b850954b55be0f1efe621574ba0a86314ea1dbea2895b43844f958965` (82,650) | `0o664` |

These hashes match the values reported in `weekly.md` / `special.md` and the
candidate smoke `result.json` pins.

## 2. Actionable blockers

### B1 — Weekly table escaping swallows whitespace after `/`, `_`, `／` (BLOCKING)

Location: `scripts/survey_weekly_derivation_v2.py:2036-2040`
(`_escape_table_text`), used for table headers/cells at `:2066,:2080`.

`_escape_table_text` appends the control word plus a literal space
`/<control-word>`: `"/\\allowbreak "`, `"\\_\\allowbreak "`, `"／\\allowbreak "`.
In TeX, a control word such as `\allowbreak` consumes all following source spaces
during tokenization. Therefore valid cell text with whitespace immediately after
`/`, `_`, or `／` loses that visible space when typeset. The inserted space after
`\allowbreak` is not a separator; it is a control-word terminator and the original
following space is also skipped.

Independent isolated `lualatex` diagnostic (`/tmp/opencode/reader-layout-indep-review-20261226/tex-token-test`):

- `A/\allowbreak  B` → extracted PDF text `A/B`
- `A/\allowbreak{} B` → `A/ B` (preserves the space)
- `A\_\allowbreak  B` → `A_B`
- `A\_\allowbreak{} B` → `A_ B`

This is a text-preservation defect for valid reviewed surfaces (`validate_reader_input`
only requires non-empty cell strings; it does not forbid whitespace after `/` or `_`).
The intended W34 R3 input happens not to expose it: its 6 cells containing `/` or
`／` all have a non-whitespace next character (`Global/Geo`, `x402/MPP`,
`JetBrains／Slack`, `Standard/Plus`, etc.) and no `_` in cells, which is why the dev
smoke is clean.

The updated tests cannot catch this: they assert source text after
`main_text.replace("\\allowbreak ", "")` (`tests/test_reader_integration_weekly.py:459,1643-1645`)
and the synthetic fixtures use `"A/B_C & 50%"` (no whitespace), not rendered
extraction.

Required action: insert a break that does not consume following source whitespace,
e.g. `\allowbreak{}` (or emit a space-preserving equivalent), for `/`, `\_`, and
`／`; add regression cells with `"A/ B"`, `"A_ B"`, `"A／ B"` (plus newline/tab
variants where valid) and verify rendered/extracted text preserves the whitespace,
not just a stripped-source string check.

### B2 — Special head/tail boxes are unbreakable with no tall-card or arbitrary-URL guard (BLOCKING)

Location: `scripts/survey_longform_generated_v2.py:568-607` (note rendering),
with `_newsavebox` at `:460`.

The implementation wraps the head (chronology + all but the last point) in an
unbreakable `minipage{\linewidth}`, and the tail (last point + limitation +
primary/supporting URLs) in an unbreakable `\sbox{\SurveyTailBox}{minipage…}` used
via `\usebox`. The only branch condition is:

```tex
\ifdim\dimexpr\ht\SurveyTailBox+\dp\SurveyTailBox\relax<4.5\baselineskip
```

If the tail is smaller than 4.5 baselines, the entire note body is one unbreakable
head minipage containing the tail; otherwise the head minipage and tail box are
still separately unbreakable. There is no height cap or fallback to the original
breakable `technicalnote` layout:

- a note with many technical points / long chronology or limitation makes the head
  minipage taller than a page even when the tail is short or long;
- a tail with many supporting URLs, long limitation text, or a long URL makes the
  tail box taller than a page;
- the short-tail branch can make the whole card one unbreakable box.

TeX cannot split a minipage or `\sbox`/`\usebox` across pages; an over-tall box
produces `Overfull \vbox` and content beyond the page boundary. Independent
isolated diagnostic: a 220-line minipage produced `Overfull \vbox (1939.56992pt too
high) has occurred while \output is active`. This also conflicts with the contract's
longform policy that large cards stay breakable without large whitespace.

The actual SP R3 intended input does not exercise this: all 130 notes have exactly
2 technical points; maximum point 158 chars, limitation 138, chronology 69, maximum
URL 113; only 2 notes have a supporting bibliography row. Therefore `iter6`'s zero
overfull vbox/vbox logs prove only the intended input, not general card handling.

Arbitrary URLs inside the `\sbox` are also not width/height-guarded. Local
`xurl.sty` allows breaks after letters/digits and some punctuation (`\UrlBreaks`),
but not after all runs of characters such as `%`, `~`, `-`, etc.;
`_check_render_url` only rejects control chars, `{}` and `\`, and permits spaces.
A long URL or long unbreakable character run can overflow the minipage/sbox width,
and a long URL (or many supporting URLs) may make the tail box exceed page height.
The dev smoke's 131 unique real URLs (max 113 chars) do not cover arbitrary URL
stress.

Required action: make the tail grouping conditional on a real fit/height cap
(including head + tail / available page capacity, not only tail<4.5 lines), with a
fallback to breakable technical-note flow for oversized cards; ensure URLs that
pass validation have legal breaks or are refused rather than overflowing; add
rendered synthetic regressions for (a) many points/long limitation, (b) many
supporting URLs, (c) long URLs / long unbreakable runs, verifying zero overfull
hbox/vbox and all text/order/citations/notes/URLs preserved.

## 3. Code and intended-input assessment (non-blocking positives and residual risks)

### Weekly renderer (`survey_weekly_derivation_v2.py`, shared style)

- Intended W34 behavior matches the contract intent: 5 full-width non-floating
  `longtable` tables (22 rows), balanced `multicols` body, table regions outside
  columns, `\endhead` repeated headers, equal fractional `p{}` widths after
  `\tabcolsep`, no `\twocolumn`/`\onecolumn`, only cover `\clearpage`. Dev `v4`:
  15 pages, 0 overfull/underfull hbox/vbox, 0 missing chars/undefined refs, 57
  `@online` entries.
- Independent source comparison old R3 generated `main.tex` vs final `v4`:
  headings (8), labels (6), citation-key sequence (83) are identical; normalized
  token diff is exactly the removed layout tokens (`\clearpage` 3, `\onecolumn` 2,
  `\twocolumn` 1) and no lost content tokens; `references.bib` is byte-identical to
  the old R3 generated `references.bib`.
- Deviation/regression check: caller assertions in
  `test_reader_integration_weekly.py` were narrowed to the new structure (good),
  but the real-fixture classes that were updated were not executed in this no-Git
  boundary (see test rigor).
- Residual non-blocking layout edge: for a package whose first block is a table,
  the heading/deck opens a `multicols` block and then immediately closes before
  `\Needspace{0.20\textheight}` + `longtable`; if only between 0.28 and ~0.48 of
  page remains, the heading/deck may be orphaned above a page-broken table. The
  pure test only checks balanced/ordered source, not compiled placement. Verify or
  add a rendered table-first regression.
- Shared style: moving `xurl` after `biblatex` sets biblatex URL penalties (log
  shows `xurl: Set penalties for biblatex`); `\Urlmuskip=0mu`,
  `\biburlbigskip=0mu`, `\AtBeginBibliography{\raggedright}` eliminate URL glue
  stretch; both routes compile clean. This also changes bibliography ragged-right
  formatting beyond URL stretch; new visual review must cover it (dev smoke only).
  Legacy style consumers were not run, as expected for this boundary.

### Special renderer (`survey_longform_generated_v2.py`)

- Intended SP behavior: 130 notes, 260 `\usebox`, 130 `\sbox`, 130
  `\ifdim` branches; actual final `iter6` 63 pages, zero overfull/underfull,
  1,301 links / 274 URI / 0 zero-size / 0 outside MediaBox (baseline had 1,305 /
  278 / 4 zero); `B6` `\phantomsection` gives TOC/outline first target page 2
  (`section*.1` named destination; `main.toc` page 2).
- Independent old vs new `main.tex` check: headings (61), labels (10),
  citation-key sequence (547), `\url` sequence (132) are identical; all 1,104
  checked source fields were present (the single script listing match was a
  concatenated-list artifact for `cross_table_header`, whose cells are actually
  emitted with ` & `; no field was missing). For Weekly, 210/211 fields were
  present and the sole `claim_boundary` value is expectedly unused because the
  W34 surface has no CLAIM_BOUNDARY block (old main equally lacks it). Package
  note order/fields are preserved. Rendered branch order preserves original
  chronology → points → limitation → URLs because tail (last point + limitation +
  URLs) is placed after head points in both branches.
- `B3` `_chapter_guard_points` is a heuristic, not TeX-measured: hardcoded
  16.9 pt pitch, 40/49/10/38 capacity constants, placeholder `[64,…]` citation
  widths; test only checks `>160.0` and monotonic growth for one synthetic row. On
  intended SP input all 9 package headings/theme boxes are on the same page and
  max guard 418.5 pt is below `\textheight` 742.6 pt, so intended-input evidence is
  clean; arbitrary content could still under/over-guard. Add explicit limitation
  note/rendered check rather than claiming TeX-measured content guard.
- `B4` removes `\clearpage\onecolumn` before bibliography; summary splits p.56-57
  with References starting p.57; no forced blank page; acceptable per policy but
  remains a visual-review item (summary split + sparse final page).

## 4. Source-consumer and replay compatibility

- No new module/import or closure-membership change: both renderers keep their
  existing imports and G76 closure paths; `validate_generated_closure` passes in the
  dev smoke and tests. Weekly adds only `\usepackage{longtable}` to `main.tex`;
  local TinyTeX has `longtable.sty` (16,761 B; log clean), but cross-environment/
  CI availability is not proven here.
- Static consumer check: Longform `validate_generated_closure` calls
  `survey_reader_fidelity_v2.parse_longform_blocks`; headings retain
  `\section{...}`/`\subsection*{...}` syntax with unchanged titles and still parse;
  Weekly gate lexical scan masks structural macros and the new markup names
  (`longtable`, `multicols`, `allowbreak`, `SurveyTailBox`, `phantomsection`,
  `sbox`/`usebox`/`ifdim`/`dimexpr`, etc.) do not match `LEXICAL_PATTERNS` and are
  not reader-visible text. The packet's reported lexical-scan zero finding is not
  backed by a preserved raw scan artifact in the smoke `result.json`
  (`safety_scan` only checks forbidden commands/structure counts); re-run the real
  gate/fidelity checks on the new epoch.
- Replay hazard is expected and not falsely waived: changing shared style and both
  renderers changes all deterministic output bytes and tool-epoch pins. Old R3
  receipts cannot replay under these bytes; old R3 generated files/receipts/surfaces
  remain untouched in the read-only copy. A **new committed tool epoch with new
  source receipts, new output slots and fresh exact-PDF visual/semantic review** is
  required before any real source/writer/Gate/State operation. The new copy has
  restored the 12,365-file pre-source working set; no claim transfers old R3 visual
  or receipt authority.
- Shared style change affects other/legacy consumers (`xurl`/biblatex penalties and
  bibliography ragged-right); current-route dev smoke passes, legacy/non-current
  runners were not (and per contract should not) be replayed.

## 5. Development evidence on intended inputs — independent checks

Verified against preserved job artifacts under
`.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/`:

- Final jobs:
  - Weekly `smoke-weekly-v4-20261226T051100Z`: module `e3ba287b…`, style
    `b1f92004…`, input `f4f029ee…` (101,135 B), main `704ee44c…` (54,252 B), bib
    `c5bdc3f9…` (12,701 B), PDF `4b51d7f2…` (380,581 B), log `5ee16aea…`
    (99,109 B), 15 pages, 0 overfull/underfull/missing/undefined/rerun,
    `log_qa_status=PASS`, all 4 steps rc 0.
  - Special `smoke-special-iter6-20261226T0600Z`: module `7ac6d7d2…`, style
    `b1f92004…`, input `28b3b802…` (256,796 B), main `09905c94…` (257,401 B), bib
    `cc3917cb…` (28,702 B), PDF `ad1026b4…` (745,580 B), log `0780a120…`
    (117,413 B), 63 pages, 0 overfull/underfull/missing/undefined/rerun,
    `log_qa_status=PASS`, all 4 steps rc 0.
  - Both: `root_inputs_unchanged=true`, `data_real_identical=true`,
    `closure_validated=true`, shared cache digest unchanged
    (`530104a7…`), bytecode `-B` true, no `__pycache__`/`.pyc` in candidate-work;
    pinned hashes/sizes match files on disk and the docs.
- Baseline reproduction: Weekly baseline (module `03c37c60…`, style
  `b1f92004…`) 16 pages with 2 overfull hbox + 1 overfull vbox + 1 link outside
  page; Special baseline module `3717c4f1…` 63 pages with 4 zero-size URI
  annotations; all twelve preserved smoke jobs (weekly baseline/v1–v4, special
  baseline/iter1–iter6) are present with the disclosed defects. Baseline main
  hashes equal the old R3 generated main files.
- Independent PDF inspection (`pypdf`, read-only): Weekly final 230 link annots /
  63 URI / 0 outside (baseline 1 outside); Special final 1,301 link annots / 274
  URI / 0 zero / 0 outside (baseline 1,305 / 278 / 4 zero); Special first outline
  destination `section*.1` resolves to page 2. Output text/link geometry claims are
  consistent with artifacts; dev smoke explicitly disclaims State/writer/Gate/
  semantic/visual authority.
- Minor evidence discrepancy: `special.md` reports "normalized PDF text sequence
  identical to baseline (96,902 chars)"; my independent `pdftotext -raw`
  included TOC/page-number text and showed expected repagination/TOC page-number
  differences (first diff in TOC page numbers). Source-level heading/citation/
  label/URL sequences and all source fields are identical/preserved, so no content
  loss was found; the exact normalized-text metric is not reproduced from
  preserved artifacts.

### Test rigor

- Weekly: new pure layout class passed 2/2 per `weekly.md`; at review draft time
  the updated real R3/fixture and writer assertions were not reported as executed
  (they construct Git fixtures under the no-Git boundary; only checked against
  direct renderer output). A packet `tests/raw/` log appeared concurrently during
  review close from an external process (not authored or relied on here; in
  progress at close); even if green it does not cover whitespace-after-slash/
  underscore (B1), tall cards/URLs (B2), or rendered geometry/placements for the
  new `multicols`/`longtable` transitions.
- Special: `tests.test_reader_integration_longform` ran 15 tests, 11 pass + 4
  optional actual-R2 skips; optional real-R2 run 3/4 with one pre-existing
  environment failure at `tests/test_reader_integration_longform.py:1562`
  (`assertFalse((source_root/"publication").exists())`) because this R3-derived
  copy already contains `sources/SP-efficient-llm-2026/publication/v2` — line is
  unchanged from baseline and unrelated to layout edits, but disclosed as an
  ungreen optional test. New layout test checks counts/structure and a `>160`
  monotonic guard, not branch height behavior, tail/head order in rendered output,
  or tall/URL stress; no rendered regression test for B3/B4 geometry in repo tests.
- Required before accepting the next epoch: fix B1/B2 and add rendered/synthetic
  edge regressions (whitespace cells, tall note, long URL, many supporting URLs,
  table-first heading); run affected Weekly/Special suites plus real gate/fidelity
  checks in an environment that permits fixtures, preserving raw results, and then
  create the new tool epoch/fresh receipts/output slots with independent review.

## 6. Evidence-based scope conclusion

The candidate is a clean, narrow, reviewable five-path development repair on the
restored 12,365-file working set, with preserved iterative development jobs and
clean intended-input TeX logs/Pins for both R3 inputs. It is **not ready to
accept/commit as a tool epoch** until the two blockers above are repaired and their
edge regressions are executed; old R3 receipts/visual reviews cannot be reused.
Machine record: [`independent-code.json`](independent-code.json).
