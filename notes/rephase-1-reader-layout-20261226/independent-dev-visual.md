# Independent development-PDF visual diagnostic — reader layout repair (2026-12-26)

**Overall verdict: `CHANGES_REQUIRED`** (SP still has material intermediate-page whitespace). W34 has no remaining blocker on the exact PDFs checked; SP resolves the original B1–B6 symptoms but leaves a residual page-balance blocker. This is a visual/layout diagnostic only, not visual acceptance, semantic approval, or Gate/State/Publication authority.

Reviewed UTC `2026-12-26T06:04:58Z` by `opencode-go/deepseek-v4.1-flash` (worker self-report; independent read-only context, no candidate authorship). Scope: fresh diagnostic of the two exact development PDFs under `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z`, compared with the exact prior failed PDFs and the reviewed R3 surfaces.

## Exact artifacts and bindings

| Route | Exact new PDF | Bytes / pages / SHA256 | Prior exact PDF compared |
| --- | --- | --- | --- |
| W34 | `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/smoke-weekly-v4-20261226T051100Z/build/main.pdf` | 380,581 B / 15 pp / `4b51d7f25b4300b0665442ed4dbd9942f72630fbf3794114fb50323cc62fc202` | `.rephase-1-editorial-runtime/reader-pdf-W34-20261225T200703Z/build/main.pdf` — 384,188 B / 16 pp / `2e28e94db4ba5567e2155204d394013ea0afeaa1f55f3dc1fcb60b42dd0d8462` |
| SP | `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/smoke-special-iter6-20261226T0600Z/build/main.pdf` | 745,580 B / 63 pp / `ad1026b408a703ca8b4d1fd02343e99284334ea49b1d8dbbf350bea3b8c0f8a8` | `.rephase-1-editorial-runtime/reader-pdf-SP-20261225T200324Z/build/main.pdf` — 752,413 B / 63 pp / `ecb16a0b71f2d86ac4317d35abde8ed4edd6078c956307b0526a8255e78609f1` |

- Both new PDFs are A4 595.276×841.890 pt, PDF 1.7, unencrypted, LuaLaTeX / LuaTeX-1.24.0, generated with source date epoch `D:20261224143619Z`; 0 raster images; W34 14 embedded font subsets, SP 17.
- Both build results report `status=PDF_ASSEMBLED`, `compilation_status=STEPS_COMPLETED`, `job_success=true`, `closure_validated=true`, `data_real_identical=true`, `root_inputs_unchanged=true`, `log_qa_status=PASS`, `editorial_acceptance=false`, and unchanged shared cache (`530104a7…`). This confirms diagnostic provenance only, not publication readiness.
- W34 build pins: `main.tex` `704ee44c0cc832c2c309143aa190349b6c504a20f51c830f1cd1a03446604f85` (54,252 B), `references.bib` `c5bdc3f950a73001dd55750541810bb380f009e28c7acd23a513c84919dcab46`, style `b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11` (6,620 B), `main.log` `5ee16aea49f6d546397bf20b7de6ea34db0c395573b84380732b652c33653df5`; R3 surface `f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a` captured at build time.
- SP build pins: `main.tex` `09905c94676d2f8e3bdf777e1ee4781d4ced4d5c536f5632ff803b7feae96859`, `references.bib` `cc3917cb5f8532de75270bcad7dfa9928acf6a39fb98a8d39effb3d6b4679080`, style `b1f92004…` (same 6,620 B), `main.log` `0780a1209e28c54d689ea399dde43b7d9c2643d97c3cce790390997f0ae4f532`; R3 surface `28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411` captured at build time.

## Method and limits

- Offline scratch under `/tmp/opencode/reader-layout-visual-20261226`: PyMuPDF 1.28.2 rendering, contact sheets/crops read visually, and geometry/text/link extraction for all pages of both new PDFs plus targeted old/new comparisons (`w34-new-metrics.json`, `w34-old-metrics.json`, `sp-new-metrics.json`, `sp-old-metrics.json`, `layout-checks.txt`, `link-content-check.txt`).
- Checked page bounds, text-span collisions, font embedding, raw character gaps, link rectangles and destinations, TOC/outline targets, table rows/cells/headers, chapter/theme blocks, technical-note completeness/tails, and bottom whitespace.
- No Git command, network access, subagent, project import, TeX regeneration, runtime/source edit, or Gate/State action. No live-URL check, screen-reader test, GUI copy-paste check, PDF/A or accessibility certification; copy behavior assessed only through extraction. Semantic/editorial truth and general-input code robustness remain separate reviews.

## Prior blockers rechecked

### W34 — all original B1–B5 symptoms resolved on the exact new PDF

- **B1/B4 tables and columns:** 0 overfull h/vboxes, 0 spans outside page, 0 line collisions, 0 URL rects outside page. All 5 tables / 22 rows / 88 cells are present and readable; table 1 flows p3→p4 and table 4 p9→p10 with repeated headers, other tables are whole on p6/p8/p11. No cell crosses a column or overlaps a footer. Only moderate guard gaps remain: p6 89.1 pt, p7 86.3 pt.
- **B2 cell collision:** absent; all table cells, including long slash terms, stay within columns with no overlap.
- **B3 URL spacing:** 0 spaces inserted inside URLs, raw character gap max 0, all URL line ends ≤544.25 pt. 63 URI annotations across 53 unique URLs reconstruct all 57 URL occurrences exactly; every target URI matches the surface. All 230 links resolve; 167 citation links target the correct bibliography entry/page/insertion point (max ~5.7 pt above entry top); all 57 bibliography keys are cited and present (pp. 12–15).
- **B5 page-mode whitespace:** forced half-empty pages removed; 15 pages total. Package pages/headings are [2,4,7,8,10,11]; summary flows p11–12 into one-column References p12–15. Page fills are 797.7 (p2), 774.2 (p12), 762.3 (p13), 779.5 (p14); p15 is the natural final-page tail.
- **Navigation/order:** 7 outline entries target correct pages [2,4,7,8,10,11,11]; headings/decks/order and all table content are preserved. New-vs-old extraction shows body text unchanged apart from expected repeated table headers and line-break hyphenation. Old p7 overflow, old p12 `Adobe/Eleven-` collision, old p14 URL stretching and old half-empty page breaks are gone.

### SP — all original B1–B6 symptoms resolved on the exact new PDF

- **B1 note tails:** 0 URL-only or ≤4-line page-top remnants, and 0 URLs split across pages. Exactly six page tops (p10, p27, p37, p38, p47, p53) are coherent 5-line tails (last point + limitation + Primary URL); all 130 technical notes remain present. p38's wrapped `.html` stays within the same card/page.
- **B2/B5 URL overflow/spacing:** 0 overfull h/vboxes, 0 URL display whitespace, raw character gap max 0.498 pt (no ≥0.6 pt stretches), all URL lines within 544.25 pt. 274 URI annotations across 131 unique URLs reconstruct 264 occurrences with 0 problems (262 surface URL fields plus 2 repeated inline “関連URL” occurrences); every displayed URL matches its target.
- **B3 chapter starts:** all 9 chapter headings and `Theme at a glance` blocks share a page (`[3,5,12,18,28,33,39,45,48]`); all 9 timeline tables are complete on the same page as their heading/body (`[4,6,13,20,29,34,40,46,49]`); no orphaned heading. The cross-family table and summary heading share p56 with all comparison cells present.
- **B4 summary/References transition:** summary flows p56–57, References start p57 and run one-column pp. 57–63; all 132 entries are present. p63 is the natural sparse final reference page.
- **B6 navigation:** first TOC link and first outline entry now target p2. All 12 TOC links and 12 outline entries target the actual pages `[2,3,5,12,18,28,33,39,45,48,56,56]`; all 1,027 internal named links (1,015 citations + 12 TOC) resolve, with all 1,015 citations matching the correct bibliography entry/page/insertion point (max ~5.7 pt above entry top) and 132 keys cited.
- **Content comparison:** excluding the updated TOC page numbers, extracted body text matches the prior PDF apart from one hyphenation artifact; all table cells, timeline cycles, technical-note fields and bibliography URLs are preserved. Old p5/p10/p24/p27/p47/p53 URL-only tops, p50/p51 split URLs, p38 orphan chapter, p55/56 whitespace and p57 `[14]` overflow are gone.

## Residual blocker

### R1 (SP) — large intermediate-page whitespace recreated by unbreakable note blocks and the chapter guard

- **p23:** body content ends at y=626.31, leaving **171.4 pt blank** to the nominal 797.7 pt body bottom (~20% of page height). The next note starts at the top of p24; the built `main.tex:1329-1350` wraps that small note's whole body in one minipage (`<4.5\baselineskip` tail branch), so it cannot use the remaining p23 space. p23 was full in the prior PDF.
- **p47:** body content ends at y=627.74, leaving **170.0 pt blank**. Chapter 8's last note ends there; the chapter-9 heading/theme guard pushes chapter 9 to p48. This trades the old orphan heading for a large bottom gap.
- **Systemic extent:** seven further intermediate pages exceed 100 pt blank: p10 107.3, p19 112.2, p21 120.6, p35 101.3, p38 123.1, p43 107.5, p55 110.5. p2 (174.2 pt after the TOC) and p63 (441.7 pt on the final reference page) are natural and excluded. W34's largest gaps are only 89.1/86.3 pt.
- **Why blocking:** this recreates the large guard/card whitespace the repair contract requires avoiding (“large cards stay breakable without recreating large whitespace”), and is comparable in magnitude to the previously blocking SP B4 whitespace. The six coherent 5-line tails are acceptable, but the 170 pt holes are not.
- **Correction direction:** revise technical-note pagination/tail grouping so small and tall cards can break without whole-card jumps and ~170 pt holes; rebalance the chapter-start guard where a full ~170 pt blank results while still keeping heading + theme block together. Preserve the B1 fixes (no URL-only/tiny tails, no URL splits), all content and type size. Re-render fresh bytes and independently recheck; do not hand-edit generated TeX/PDF.

## Other non-blocking observations

- **W34 p4:** a lone `[19]` citation (closing the Ant-group paragraph) sits at the top of the right column (y≈503.2) after that paragraph's final line at the bottom of the left column. It remains clickable and resolves correctly, but is visually an orphaned citation line; minor typographic polish only.
- **SP tables/type:** the p56 cross-family comparison table still uses ~6.97 pt text (dense, legible at zoom, same as before); no clipping/overlap. No text outside MediaBox and no line-bbox collisions in either PDF.
- **SP split tails:** six 5-line page-top tails are complete semantic blocks (not URL-only or partial-sentence remnants); acceptable under the stated threshold policy, though they should not be used to justify the larger R1 gaps.
- **Natural whitespace:** W34 p15 and SP p63 are sparse only because they are final reference pages; SP p2 ends after the TOC. Not defects.

## Recommended next check

1. Address R1 in the active renderer/style: make note cards/tail policy height-aware and breakable where needed, and reduce chapter-guard-induced blanks while keeping heading + theme table together.
2. Produce a fresh exact development PDF set and preserve this reviewed pair as diagnostic history.
3. Independently rerun this visual/layout diagnostic on the new exact SP bytes (and regression-check W34 if shared behavior changes), including whitespace thresholds, page-top tails, URL preservation, table/orphan checks and navigation.
