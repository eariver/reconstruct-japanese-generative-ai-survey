# Independent scoped exact PDF diagnostic — SP-efficient-llm-2026

**Verdict: `CHANGES_REQUIRED`** (visual/navigation blockers present; not accepted for visual readiness or copy to a later build).

Reviewed UTC `2026-12-25T20:28:37Z` by `opencode-go/deepseek-v4.1-flash` (worker self-report; independent read-only context, no candidate authorship). Scope: read-only diagnostic of the single exact SP build required by `astra-resolution.md` §8; no semantic/editorial re-review, no Gate/approval/State/Freeze/Production action.

## Exact artifact and binding checked

- Actual PDF: `.rephase-1-editorial-runtime/reader-pdf-SP-20261225T200324Z/build/main.pdf`
  — **752,413 B, 63 pages, SHA256 `ecb16a0b71f2d86ac4317d35abde8ed4edd6078c956307b0526a8255e78609f1`**, A4 595.276×841.890 pt, unencrypted, PDF 1.7, LuaTeX-1.24.0, CreationDate/ModDate `D:20261224143619Z`.
- Actual hash matches `pdf-operation-v2/SP-result.json` `outputs.publication_pdf_sha256`/`strict_pypdf.pdf_sha256`, `summary.json`, and `build/main.pdf.sha256`; `strict_pypdf_page_count=63` and byte count match. `pypdf` 6.16.2 strict open succeeds.
- Build inputs match recorded pins and the exact SP R3 source copy: `main.tex` `53311a915007dff69527395ebfa36b986a9007571d6f0a71bd78eed9909c51bd` (215,207 B), `references.bib` `cc3917cb5f8532de75270bcad7dfa9928acf6a39fb98a8d39effb3d6b4679080` (28,702 B), `jgaisurvey.sty` `035645caa06eb77e5416ae7a54bc1fb7b987e0b575a02bd4b512bccb5d683aec` (6,569 B), `main.log` `36e599e8f971a4b3b67b245320dab5d0d5b84caf12826c29b57730deeecd7829` (117,779 B). Active-source copies have the same style and generator (`survey_longform_generated_v2.py` `3717c4f1…`; SP surface `28b3b802…`).
- Fonts: 17 CID Type 0C subsets, all embedded/subset/unicode, no missing-glyph log entry. Vector/transparent drawings only; **0 raster images** (no illustration/figure objects to test for illustration legibility).
- Links: 1,362 annotations = 1,027 internal named links (citations/TOC) + 335 URI links over 131 unique URLs; all named destinations resolve, no link rect outside the page. All fonts/glyphs visually present; extraction has 0 replacement/control-character anomalies.

## Method and exact limits

- All 63 pages rendered offline with PyMuPDF 1.28.2 at 150 dpi and reviewed as four 4×4 contact sheets; additionally inspected 2×2 sheets, top/bottom strips and targeted high-resolution crops (up to 300–400 dpi) for flagged pages, D151/D093, the p.55 table, all reference URL anomalies, page-top card tails, TOC/cover, and p.38/p.55/p.56 breaks. Geometry, text/span extraction, raw character gaps, link targets and page metrics were computed for all 63 pages. Not every page was manually read glyph-by-glyph at 300 dpi; remaining pages were inspected in contact sheets plus geometry/extraction.
- Temporary work only under `/tmp/opencode/sp-visual-20261226`. No Git command, network, subagent, project import, runtime write, source edit, TeX rerun, or Gate was performed. No live-URL check, screen-reader test, GUI copy-paste test, or PDF/A check; copy behavior was checked only via PyMuPDF/pypdf text extraction. The reason the log has two warnings for one visible line was not instrumented (no TeX run).

## CI layout cross-check

`SP-ci-diagnostics.json`: log QA `PASS`, 0 undefined references/citations, 0 missing characters, 0 underfull, **2 overfull**; Special workflow log `PASS`, route blocking 0, `layout_finding_count=2`, `weekly_blocking_count=2` (Weekly log gate would fail on those warnings). Both warnings are identical: `Overfull \hbox (24.23203pt too wide) in paragraph at lines 1907--1907` for the Qwen URL, at `main.log` lines 1761/1766. In `main.tex`, line 1907 is `\printbibliography`; the URL is authored at `main.tex:272`, and `main.bbl:443,446` contains duplicate `urlraw`/`url` verb fields. Geometry confirms **one visible overflowing line on p.57** and a clean two-line wrap of the same URL on p.10. The duplicate log incidence is not matched by a second visible overfull location.

## Blockers

### B1 — Technical Notes cards leave URL-only / tiny card remnants at page tops (systemic; 20 pages)
Explicit checklist failures: “page does not begin with only a URL or a tiny remainder of the preceding Technical Notes card”; “limitation paragraph does not leave only its final line at top”; “Primary URL … stay together across page boundaries”.

- **URL-only page tops (8 pages):** p.5 (`Primary URL: https://arxiv.org/abs/2203.15556`), p.10 (`…/2404.19737`), p.24 (`…deepseek-v4-1-flash`), p.27 (`…/2404.14469`), p.47 (`…/concepts/system-one`), p.53 (`…/2501.14249`), plus p.50 and p.51 which begin with **bare URL continuation fragments**: p.49→50 splits `…/dba1be0a40aa45a94` / `ad051997016db3960a90277/README.md`, and p.50→51 splits `…/user-guide/doc` / `s/perf_analyzer/genai-perf/README.html`.
- **≤4-line card remnants (10 pages):** p.11 (3 lines; bullet tail + limitation + URL), p.12 (2), p.15 (3), p.17 (3), p.35 (3), **p.36 (2: the limitation paragraph’s final line `囲に限る。` + URL)**, p.37 (3), p.38 (3), p.52 (4), p.55 (4). Larger remnants: p.16 (5 lines), p.22 (6 lines).
- Correction: change technical-note pagination in the style/writer (not the generated PDF) so cards do not break leaving URL-only/tiny remnants; keep title→chronology→points→limitation→Primary URL coherent across page breaks, keep URLs unsplit across pages, and allow large cards to break only where a substantive block remains. Do not make all cards unbreakable or create new large whitespace.

### B2 — Reference URL overfull on p.57; right margin intruded
- p.57 entry **[14]** Qwen URL line bbox `x=71.5..568.4, y=562.9..576.2`; nominal text right edge `544.25` → **24.23 pt overfull** (log value; ~8.5 mm into the right margin), still 26.9 pt (~9.5 mm) from paper edge, not clipped, no overlap with footer/adjacent text. Link rect `[71.5,566.2,568.4,575.3]`.
- Body occurrence p.10 is cleanly wrapped inside its box (`x≤535.1`) and is not overfull. CI findings above correspond to this one visible line.
- Correction: enable legal breaks within that long query/token URL and/or use URL-safe ragged bibliography lines; re-run geometry/Overfull check and extraction after regeneration. Do not hand-edit generated `main.tex`.

### B3 — Orphaned section heading at bottom of p.38 (p.39 starts with the theme table)
- Section **7** `捌きと振り分けを整える` + kicker `THEMATIC LINEAGE 7/9 — ROUTING` + deck sit at p.38 `y≈566–650`; no body or theme table follows on p.38 (last text bbox bottom `649.8`; ~141 pt blank below to nominal text-area bottom `790.9`). p.39 begins with `Theme at a glance` without its chapter heading.
- Same keep-with-next weakness is visible less severely on p.32→33 (section 6 heading/kicker/deck/qualifier at p.32 bottom, Theme table on p.33; p.32 is filled to `y≈797`, so no large blank).
- Correction: strengthen the chapter-start `\Needspace`/keep-with-next guard (active generator `survey_longform_generated_v2.py:422` uses only `\Needspace{0.24\textheight}`) so the heading, kicker, deck and following theme block/initial body stay together; verify p.32/33 and p.38/39.

### B4 — Large final-page whitespace on p.55–56 (page balance)
- p.55 ends after the cross-family table at last text bbox `y≈586.5` → **~204 pt blank** below (~24% of page height; table box bottom a few pt lower). p.56 ends after the two-column summary at `y≈389.5` → **~401 pt blank** below (~48% of page height). The summary is pushed from p.55 by `\Needspace{0.28\textheight}` (`survey_longform_generated_v2.py:556`), and References are forced onto p.57 by `\clearpage` before `\onecolumn`/`\printbibliography` (`:566–568`).
- Fails the active layout/checklist expectations against large whitespace caused by guards/page-mode breaks and a sparse final synthesis→References transition.
- Correction: rebalance section-10/11 guards and the pre-bibliography page break while preserving one-column References; regenerate and recheck blank areas on pp.55–57.

### B5 — Reference URLs show visible injected spaces from justification stretch
- Seven entries visibly render spaced URL punctuation: **p.57 [6]**, **p.58 [26]**, **p.59 [47]**, **p.59 [53]**, **p.62 [127]**, **p.63 [130]**, **p.63 [132]** (e.g. `https : / / github . com /`, `https : / / arxiv . org / abs / 2310 . 06825`). Gaps are ~1.5–2.5 pt; PyMuPDF and pypdf text extraction reproduce spaces inside the URL. URLs remain clickable, but notation is visibly disrupted/unsafe to copy.
- Automated raw-character scan: 35 Reference lines on pp.57–63 have inter-character gaps ≥0.6 pt (plus one negligible 0.62 pt gap in a p.37 note); the seven above are the clearly visible ones.
- Likely source: `templates/survey/jgaisurvey.sty:54` `\Urlmuskip=0mu plus 1mu\relax`, stretched on justified bibliography lines at URL break points.
- Correction: remove positive stretch from URL break glue (e.g. `\Urlmuskip=0mu`) and/or set URL-safe ragged/justification handling for bibliography; re-render and verify no intra-URL gaps, clean extraction, and no new overfull line.

### B6 — First TOC entry and PDF bookmark jump to the cover (p.1), not the heading (p.2)
- Printed TOC p.2: `はじめに: 本号の読み方 … 2`; actual heading is on p.2. Its TOC link uses `Doc-Start` targeting **page 1** (`to=(51.024,786.881)`), and the PDF outline first entry also says **page 1**. All other 11 TOC links/outline entries and printed page numbers correct (3,5,12,18,28,32,38,45,47,55,56). All 1,027 named links resolve.
- Correction: provide a real hyperref anchor at the unnumbered front-section heading (e.g. `\phantomsection` before `\addcontentsline`, or proper bookmark/target) so TOC and outline both target p.2.

## Verified / non-blocking observations

- **D151:** p.29 (two-column narrative, columns split the `95%信頼区間` phrase naturally) and p.30 (technical-note bullet) show both flip-ratio passages: definition `反転比（正解から誤答への変更回数÷ 誤答から正解への変更回数）`, 8K CI `1.21 から1.68` and 6K CI `0.71 から1.05`; no point estimates 1.42/0.87 added; no clipping/overlap.
- **D093:** p.48 top-right says `45%未満` (wraps between `45%未` and `満`; reads correctly) and `70%超`; p.50 technical note has intact `45%未満`/`70%超`. Matches accepted EFF-D093 “below 45% … over 70%”. No `<` symbol missing from those prose passages. **p.62 [114]** bibliography title prints literal `frontier <45% Pass@1`; `<` is rendered correctly (not a wrong glyph). The p.48 compound wrap is a minor readability/typography observation, not clipping.
- **Tables/boxes:** no text-over-text collisions detected (0 line-bbox intersections >3×3 pt); no text outside MediaBox; no clipped box content; no split theme table. p.55 cross-family table (5 columns, 4 rows + header) fits its box; **216 spans at 6.97 pt** (smallest type in the PDF, only such page); legible at 300 dpi zoom but dense/small in print. Other theme tables/Technical Notes boxes are clean and fully framed.
- **Hanging punctuation:** jlreq line-edge punctuation reaches `x=549.23` right (≤+4.98 pt) on pp.3,12,13,19,28,29,48,49,56 and cover `548.74`; left reaches `x=46.04` on pp.7,19; all in normal narrative/cover lines, inside paper margins, no box collision/clipping. Not a defect.
- **Citations/navigation:** 0 undefined citations/references; blue citation numbers wrap cleanly (some bracket lists break across lines/columns, e.g. p.48, p.55 cells) with no clipping; citation destinations resolve. TOC is one page, 12 section-level entries, no repeated `Theme at a glance` entries; first-entry target bug is B6.
- **Cover/headers/footers:** cover title/headline/deck/metadata fit; no header/footer on cover; pp.2–63 have consistent running header and centered page number (last p.63 = 63). Minor: cover strapline joins `…編成するThematic Longform Special。` without a space before `Thematic`. No blank pages; p.63 ends references near top normally.
- **Other page-break observation:** p.32→33 section 6 opening (heading/kicker/deck/qualifier) sits at page bottom with Theme table on p.33; p.32 is full, so recorded with B3 as same guard weakness rather than a separate blank-page failure.

## Recommended correction order

1. Fix URL break/stretch handling in the style/bibliography (B2, B5) and verify p.57 [14] + all 131 URLs (widths and extraction).
2. Fix Technical Notes card pagination/URL splitting (B1), chapter keep-with-next (B3), and p.55–57 page balance (B4) in the active writer/style; regenerate the reviewed source output.
3. Add/fix front-section hyperlink anchor (B6).
4. Re-run the exact diagnostic PDF; independently re-check all blockers from exact new bytes. Preserve this PDF and packet as the failed diagnostic baseline; do not edit generated PDF/TeX by hand or treat this artifact as visually accepted.
