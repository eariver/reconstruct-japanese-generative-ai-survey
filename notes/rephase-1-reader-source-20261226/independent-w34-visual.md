# Independent scoped exact PDF diagnostic — W34 (2026-W34)

**Verdict: `CHANGES_REQUIRED`** (table overflow/collision, reference URL spacing, and large page-balance whitespace; not accepted for visual readiness or copy to a later build).

Reviewed UTC `2026-12-25T20:43:55Z` by `opencode-go/deepseek-v4.1-flash` (worker self-report; independent read-only context, no candidate authorship). Scope: read-only exact PDF diagnostic of the single W34 build requested by `astra-resolution.md` §8; no semantic/editorial re-review, no Gate/approval/State/Freeze/Production action.

## Exact artifact and binding checked

- Actual PDF: `.rephase-1-editorial-runtime/reader-pdf-W34-20261225T200703Z/build/main.pdf`
  — **384,188 B, 16 pages, SHA256 `2e28e94db4ba5567e2155204d394013ea0afeaa1f55f3dc1fcb60b42dd0d8462`**, A4 595.276×841.890 pt, unencrypted, PDF 1.7, LuaLaTeX / LuaTeX-1.24.0, CreationDate/ModDate `D:20261224143619Z` (matches marker `source_date_epoch=1798122979` = 2026-12-24T14:36:19Z).
- Hash/bytes/page count match `pdf-operation-v3/W34-result.json` (`outputs.publication_pdf_sha256`, `strict_pypdf.pdf_sha256`, `pdf_bytes=384188`, `page_count=16`), `W34-summary.log`, `build/main.pdf.sha256`, and `build/main.pdf` bytes. `ci_diagnostics_ref` SHA matches `pdf-operation-v3/W34-ci-diagnostics.json` (`afc63db3…`). `W34-result.json`: `status=PDF_ASSEMBLED`, `compilation_status=STEPS_COMPLETED`, `job_success=true`, `data_real_identical=true`, `log_qa_only_failure=true`, `log_qa_status=FAIL`, `editorial_acceptance=false`, `shared_cache_unchanged=true`, no unsafe commands/external resources.
- Build inputs match recorded pins and `source_operation.outputs`: `main.tex` `533ada0842685eb5bdb6f235bacacfd9c62bbc2d8c29a1f041bd716a031f2228` (51,993 B), `references.bib` `c5bdc3f950a73001dd55750541810bb380f009e28c7acd23a513c84919dcab46` (12,701 B), `jgaisurvey.sty` `035645caa06eb77e5416ae7a54bc1fb7b987e0b575a02bd4b512bccb5d683aec` (6,569 B), `main.log` `7a50c14238b2bab427930ace4d22ffa3da387ce83f1e46f024ea3da872630175` (98,929 B).
- Fonts: 14 CID Type 0C subsets (LMRoman/HaranoAji/LMSans/LMMono), all embedded (`FontFile3`) with Identity-H and ToUnicode; **0 raster images** (vector/text only; no figures to test).
- Links: 258 annotations = **167 internal named citation links + 91 URI link segments covering 53 unique URLs**. All 167 internal links resolve to the correct bibliography entry page, all 91 URI segments match their visible URL text, all 57 entries are linked; **1 annotation rect outside the page** (p.7 `[23]`, bottom beyond page edge) and 0 unresolved destinations. Outline: 7 entries → pp.3, 5, 7, 9, 11, 12, 13.

## Method and exact limits

- All 16 pages rendered offline with PyMuPDF 1.28.2 at 150 dpi and reviewed via four 2×2 contact sheets plus individual pages and targeted crops (140–500 dpi) for every flagged region (p.7 table bottom/full, p.12 table/collision, reference URLs on pp.14–16, p.2 box, p.4/p.8/p.10 tables, blank-column regions). Geometry, span/line extraction, raw character gaps, link targets/rects, table rules and fonts were computed for all 16 pages.
- Temporary work only under `/tmp/opencode/w34-visual-20261226`. No Git command, network, subagent, project import, runtime/source edit, TeX rerun, or Gate was performed. Not every page was read glyph-by-glyph at 300 dpi; unflagged pages were checked by 150 dpi renders, contact sheets and full extraction/geometry. No live URL check, screen-reader test, or GUI copy-paste test; copy behavior was checked only via PyMuPDF text extraction.

## CI layout cross-check

`W34-ci-diagnostics.json`: `log_qa_status=FAIL`, `layout_finding_count=2`, `route_blocking_count=2`, 0 undefined references/citations, 0 missing characters, 0 underfull. Both counted findings are the same `Overfull \hbox (10.14986pt too wide) in paragraph at lines 162--162` at `main.log:1687,1692` (duplicated log incidence; only **one** visible collision, p.12, confirmed by extraction/render). `main.log:1684` additionally has **`Overfull \vbox (45.534pt too high) has occurred while \output is active`** (p.7 table overflow), which the CI pattern set does not count; `main.log:1601` `Package epstopdf Warning` is unrelated. Thus the log gate under-reports the visible layout failures.

## Blockers

### B1 — p.7 §2 table overflows the bottom of the page; footer band intruded, bottom rule off-page

- **Visual:** the 4-column table in the p.7 left column (Alipay / AgentCore Payments / Claude Platform / Slack Code / Mistral Agentic Search; top rule y=55.4) runs to the paper bottom. The page number `7` sits alongside the last row’s `は未確認`, and `[23]` sits below the page-number baseline at the very bottom edge; the table’s closing rule is not visible.
- **Programmatic:** table bottom rule y=**844.8** vs page height 841.89 (**2.91 pt off-page**); `Overfull \vbox (45.534pt too high)` (`main.log:1684`). Last cell `は未確認` bbox y=809.20–823.51 (page number `7` y=810.25–822.98 at x=295.33–299.94; no direct glyph overlap but footer is inside the table’s last-row band; table right edge x=287.7). `[23]` bbox y=826.37–840.49 (only **1.40 pt above paper edge**) and its internal link rect `(234.43, 829.13, 246.38, 843.68)` extends **1.79 pt below the page**. All five rows/cells are present; this is overflow, not missing content. The table is very tall because four ~60 pt columns wrap tokens into many lines (body-size 9.96 pt).
- **Correction:** make tall tables breakable across columns/pages (e.g., longtable/row continuation) or split/rebalance this table so it fits with bottom rule and footer clear; avoid the unbreakable `tabularx` block. Regenerate and verify zero overfull vbox/hbox, all text/link rects inside the page, and footer clearance.

### B2 — p.12 §5 table cell collision: `Adobe/Eleven-` overlaps the next column

- **Visual:** in the Firefly row, column 3’s `Adobe/Eleven-` runs into column 4’s `現。約款・`, reading as the merged token `Adobe/Eleven現。` with the hyphen crossed by `現`.
- **Programmatic:** `Adobe/Eleven-` bbox `(172.11, 436.83, 237.29, 450.95)` overlaps `現。約款・` `(232.65, 436.60, 282.47, 450.91)` by **4.63×14.08 pt**; `Overfull \hbox (10.14986pt too wide) in paragraph at lines 162--162` (`main.log:1687,1692`). Next line continues `Labs、効果`. Source is `main.tex:159` (`Adobe/ElevenLabs`); duplicated warning corresponds to one visible collision location. Text extraction still contains both fragments, but the print is unusable at the junction.
- **Correction:** allow a legal break at the slash (`Adobe/\allowbreak ElevenLabs` or equivalent URL/tech-token break handling) and/or adjust column widths/ragged cell layout in the writer/style; regenerate and confirm no cell text crosses the next column and no overfull hbox remains.

### B3 — Reference URLs render with visible stretched letter spacing; some extract as spaces inside URLs

- **Visual:** many URL lines on pp.14–16 are visibly spread character-by-character (e.g., p.14 [2], [4], [7], [8], [10], [14], [17], [19], [20]; p.15 [22], [23], [25], [28], [31], [32], [37], [38], [40]; p.16 [43], [44], [45], [46], [47], [49], [50], [53], [55]). Example: `https : / / mistral . ai / news / agentic - search/`.
- **Programmatic:** PyMuPDF extraction inserts literal spaces inside URLs for **12 entries**: [4], [8], [10], [17], [23], [31], [32], [40], [43], [44], [45], [50]. Raw character scan finds **21 reference lines** with inter-character gaps ≥0.6 pt (two are negligible single `l`–`l` gaps in [21]/[26]); 15 further entries show visible stretched URLs only via gaps up to 1.49 pt ([2], [7], [14], [19], [20], [22], [25], [28], [37], [38], [46], [47], [49], [53], [55]). Total visibly affected: **27 of 57 reference entries**. Links remain clickable and match their target URIs (0 link/text mismatch).
- **Cause/fix:** shared style `jgaisurvey.sty:54` `\Urlmuskip=0mu plus 1mu\relax` stretches URL break glue on justified bibliography lines. Remove positive URL stretch (e.g., `\Urlmuskip=0mu`) and/or use URL-safe ragged bibliography lines; regenerate and recheck extraction has no spaces inside URLs, gaps stay small, and no new overfull line appears.

### B4 — Premature column breaks from unbreakable tall tables leave large blank column bottoms

- **Visual:** contact sheets show half-empty columns above/alongside tall tables: p.4 left column ends mid-page (table moved to right column top); p.6 right column ends mid-page (table moved to p.7 left where it overflows); p.10 left column ends mid-page (table moved to right column top); p.11 right column ends near the top quarter (table moved to p.12 left).
- **Programmatic:** content end y vs ~798 pt body bottom: **p.4L y=446.44 → ~352 pt blank**; **p.6R y=412.57 → ~385 pt blank**; **p.10L y=378.70 → ~419 pt blank**; **p.11R y=237.23 → ~561 pt blank** (~75% of the ~745 pt column). All are the four `tabularx` tables that cannot split (p.7’s over-tall table is B1). No content is missing, but page balance/readability fails.
- **Correction:** same breakable-table/row-continuation and layout strategy as B1; rebalance table placement/columns so columns are not left half blank, then regenerate and recheck blank extents.

### B5 — Large page-mode whitespace on pp.2, 12–13

- **Visual:** p.2 (intro) ends about halfway down the page; p.12 right column ends after §6 about one-third down; p.13 (single-column synthesis) ends about halfway down. Each is followed by a forced page-mode break (`\clearpage`/`\onecolumn` at `main.tex:26,167-168,175-176`).
- **Programmatic:** content end y vs ~798 pt body bottom: **p.2 y=385.04 → ~413 pt blank**; **p.12R y=294.01 → ~504 pt blank** (~68% of column); **p.13 y=383.48 → ~415 pt blank**. (p.16 end y=610.09 → ~188 pt blank is normal end-of-references and not flagged.) SP’s analogous p.55–56 blank-area findings were treated as blockers; these are larger.
- **Correction:** rebalance these page-mode transitions in the active writer/style (e.g., avoid unnecessary `\clearpage`/rebalance columns or let synthesis/references follow without half-empty pages) while preserving single-column references; regenerate and recheck page balance.

## Verified / non-blocking observations

- **No clipping/missing type:** 0 spans outside MediaBox; 0 missing characters; 0 replacement/control characters; no undefined references/citations; all fonts embedded with ToUnicode. Hanging punctuation reaches x=549.23 (+4.98 pt) / x=46.04, inside paper margins; not collisions. Line-box intersections only: p.12 collision above; p.1 title/deck box overlaps are normal font-metric descent overlaps with no visual glyph collision.
- **Tables (non-collision):** p.4, p.8, p.10, p.12 tables otherwise fit their columns/frames with 9.96 pt body-size text and complete rows matching `main.tex`; bottom rules at y=743.2, 607.7, 726.2, 726.2 respectively. Adjacent-cell gaps as tight as 0.77 pt exist on p.4/p.7/p.8/p.12 (no overlap except p.12 B2); right-edge hanging punctuation (`）`, `、`, `。`) protrudes ≤4.7 pt outside table rules without collision. p.7 table is very dense/narrow-column wrapped (readability strained even apart from overflow).
- **Navigation/links:** 167 internal citation links all resolve to the correct bibliography entry (entry page and vicinity verified); 91 URI segments match displayed URL text 0 mismatch; all 57 bibliography entries present (complete [1]–[57]) and each has URI links; 57 cited keys in `main.tex` match 57 `bbl` keys. Outline first entry correctly points p.3 (no cover-target bug); no printed TOC.
- **Pages/headers:** cover p.1, claim-boundary box p.2 (fits box; white-on-purple title legible), headers/rule/footers pp.2–16, all section headings (pp.3, 5, 7, 9, 11, 12, 13) and kickers render without clipping or orphaned-heading starts; no blank pages.
- **Source-driven observation:** every reference entry displays literal `Unknown.` as author (`references.bib` has `author={{Unknown}}` for all 57 entries). This matches the generated source/bib (not a PDF rendering fault), but it is visibly repetitive and may merit editorial/source cleanup outside this visual diagnostic.

## Recommended correction order

1. Fix table pagination/overflow in the active writer/style (B1, B2, B4): breakable long tables or row continuation, safe break at `Adobe/ElevenLabs`, rebalanced columns; verify zero overfull hbox/vbox, no cell collision, bottom rules/footers clear, link rects inside pages, no half-blank columns.
2. Fix URL stretch in the shared style/bibliography (B3) and the forced page-mode whitespace (B5); verify extraction has no spaces inside URLs and page balance is acceptable.
3. Re-run the exact diagnostic PDF build with the same fixed inputs/epoch; independently re-check the new exact bytes. Preserve this PDF and packet as the failed diagnostic baseline; do not hand-edit generated PDF/TeX.
