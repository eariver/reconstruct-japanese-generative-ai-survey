# Independent final development-PDF visual diagnostic — reader layout repair (2026-12-26)

**Verdict: `PASS`** — no remaining visual/layout blocker found on the two exact final development PDFs. W34 is clean except for one minor orphan-citation observation; SP retains several visible page-bottom whitespace gaps, but each large gap is a specific keep/tradeoff and none clips, reorders, fragments, or obscures content. This is a visual/layout diagnostic only, not publication visual acceptance, semantic approval, or Gate/State authority.

Reviewed UTC `2026-12-26T07:43:06Z` by `opencode-go/deepseek-v4.1-flash` (self-report; independent read-only context, no candidate authorship). Authority/context: `weekly-recheck.md`, `special-final.md`, `weekly.md`, `special-recheck.md`, `special.md`, `contract.md`, `setup.md`.

## Exact artifacts and bindings

| Route | Actual final PDF | Bytes / pages / SHA256 | Prior build compared |
| --- | --- | --- | --- |
| W34 | `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/smoke-weekly-recheck-20261226T061200Z/build/main.pdf` | 380,581 B / 15 pp / `9d3378f951690ff0009d3871e19764d9f75c05baefffa46fea41df1e91d865b0` | `smoke-weekly-v4-20261226T051100Z/build/main.pdf` — 380,581 B / 15 pp / `4b51d7f25b4300b0665442ed4dbd9942f72630fbf3794114fb50323cc62fc202` |
| SP | `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/smoke-final-v1-20261226T1000Z/build/main.pdf` | 748,333 B / 65 pp / `6f22efc05eb6fff9e35e77dc7ecff02db60bc998fc02704f5fea7e923f4aa9f6` | Previously reviewed 63-page SP build `smoke-special-iter6-20261226T0600Z/build/main.pdf` — `ad1026b4…` |

- Both are A4 595.276×841.890 pt, PDF 1.7, unencrypted, LuaLaTeX / LuaTeX-1.24.0, 0 raster images; W34 14 embedded fonts, SP 17. Both result JSONs and strict pypdf checks agree on bytes/pages/hash; `PDF_ASSEMBLED`, `STEPS_COMPLETED`, `job_success=true`, `closure_validated=true`, `data_real_identical=true`, `root_inputs_unchanged=true`, `log_qa_status=PASS`, `editorial_acceptance=false`, shared cache unchanged.
- Both logs independently recounted: 0 overfull/underfull hbox/vbox, 0 missing characters, 0 undefined references/citations, 0 rerun warnings.
- Pins: W34 main `72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19`, bib `c5bdc3f9…`, style `b1f92004…` (6,620 B), log `5ee16aea…`, surface `f4f029ee…`, renderer `6cd9736c…`. SP main `be39d51810c060da3502fa4db4d85ac654ce76f6242177dfb9ca3f86b93680e3`, bib `cc3917cb…`, style `b1f92004…`, log `adb51914…`, surface `28b3b802…`, renderer `e4e41418…`.
- W34 exact final geometry/text is identical to the previously inspected v4 build (all line texts/bboxes and normalized text equal); its only source change is the invisible `\allowbreak{}` whitespace fix. SP normalised body text (excluding cover/TOC/headers/footers) is identical to the prior 63-page build (94,689 normalized chars), confirming no content lost or altered; pagination changed 63→65 pp.

## Method and limits

- Rendered and visually inspected all W34 pages via contact sheet plus targeted p4 crop, and all 65 SP pages via four contact sheets plus targeted full-page/gap/reference samples. All geometry, text, URL reconstruction, link targets, tables and gaps were extracted with PyMuPDF 1.28.2 under `/tmp/opencode/reader-layout-final-visual-20261226` (`final_checks.py`, `final-checks.txt`, `visuals/`).
- No Git, network, subagent, project import, TeX rerun, runtime/source edit, or Gate/State action. No live-URL check, screen-reader/PDF-A/accessibility test, or GUI copy-paste test. Semantic/editorial truth and general-input code robustness are separate reviews.
- Blank measurements below are from the last text bbox to the nominal ~797.7 pt body bottom; tcolorbox borders extend ~6 pt below text, so visual blank is slightly smaller. The author's ~788 pt box baseline runs ~10 pt lower; rankings/root causes agree.

## Prior visual issues rechecked

### W34 — all prior blockers remain fixed; one minor observation remains

- **B1/B2/B4 tables/collisions:** exact geometry equals v4: 5 tables / 22 rows / 88 cells complete; table 1 p3→p4 and table 4 p9→p10 with repeated headers; other tables whole on p6/p8/p11; no cell overflow/collision, 0 out-of-page text/spans, 0 line overlaps, 0 overfull boxes. Moderate guard gaps remain only p6 89.1 pt and p7 86.2 pt.
- **B3/B5 URLs/page balance:** 0 intra-URL spaces, 0 URL annotation boxes outside page, 0 unresolved links. 230 links = 167 internal citation links + 63 URI segments / 53 unique URLs; all 57 URL occurrences reconstruct exactly, all 167 citations target the correct bibliography entry/page (max insertion offset 5.71 pt), all 57 keys cited/present pp. 12–15; outline 7 entries target [2,4,7,8,10,11,11]. 15 pages; sections/headings [2,4,7,8,10,11], summary p11–12, References p12–15, p15 natural final tail.
- **Minor observation (non-blocking):** W34 p4 still has a lone `[19]` closing the Ant-group paragraph at top of the right column (y≈503) after its final text line in the left column. It is clickable and correctly resolves; visually an orphaned citation line, polish only.

### SP — all prior B1–B6 and prior R1 are resolved

- **B1 note tails:** 0 URL-only or ≤4-line page-top remnants, 0 URLs split across pages, 0 detached card headers. Eight coherent page-top tails on pp. 12, 17, 28, 34, 38, 49, 53, 54 are 5–8 lines each, start with a complete bullet, and include limitation + Primary URL (p53 also 関連URL). All 130 technical notes / 130 chronologies / 130 Primary URLs are present.
- **B2/B5 URLs/overflow:** 0 overfull/underfull boxes, 0 spans outside MediaBox, 0 line overlaps, 0 URL whitespace, 0 URL gaps ≥0.6 pt. 1,301 links = 1,027 named (1,015 citations + 12 TOC) + 274 URI annotations over 131 unique URLs; all displayed URLs match targets and reconstruct 264 occurrences with 0 problems (262 surface URL fields plus 2 repeated inline related URLs). All 1,015 citations target correct entry pages (max 5.71 pt); 132 bibliography entries all cited, pp. 59–65.
- **B3 orphan headings/table integrity:** all 9 chapters share page with their `Theme at a glance` block: pp. 3, 5, 13, 19, 29, 34, 40, 47, 49. All 9 timeline tables are complete on single pages: pp. 4, 7, 14, 21, 30, 35, 42, 47, 51. Cross-family comparison table (p58, 5 columns) and summary fit with no clipping/overlap; summary runs pp. 58–59 into one-column References pp. 59–65; p65 is the natural sparse final page.
- **B4/B6 summary/navigation:** summary→References transition is natural (no forced sparse page); first TOC link and first outline entry target p2. All 12 TOC links and 12 outline entries target actual pages `[2,3,5,13,19,29,34,40,47,49,58,58]`; printed TOC page numbers match.
- **Prior R1 whitespace regression:** p23 and p47 are now essentially full: last text bottom y=778.68 and y=787.29 (≤19 pt and ≤10 pt to 797.7 pt body bottom; author-reported ~9.5/7.7 pt on box baseline). No clipping, missing content, or expanded sparsity remains there.

## Residual SP gaps — specific cause, meaning and severity

The verdict is not based on an arbitrary gap cutoff. Each >100 pt gap (author ~788 pt baseline; our ~797.7 pt text-bottom list is ~10 pt larger) was traced to the block that moved:

| Page | Last text y | Blank to 797.7 pt | Next block / root cause | Severity |
| ---: | ---: | ---: | --- | --- |
| 15 | 607.5 | 190.2 | p16 `Mixture-of-Depths` card kept whole: its tail is 4 lines (<4.5-baseline whole-card branch); whole card ~184 pt | Moderate page-bottom whitespace; card integrity keep, non-blocking |
| 4 | 616.8 | 180.9 | p5 Chinchilla card kept whole (4-line tail, ~167 pt card) | Same; non-blocking |
| 9 | 623.9 | 173.8 | p10 DeepGEMM card kept whole (4-line tail) | Same; non-blocking |
| 24 | 641.4 | 156.3 | p25 `Introducing DeepSeek-V4.1-Flash` card kept whole (4-line tail) | Same; non-blocking |
| 12 | 641.5 | 156.2 | p13 chapter 3 heading + theme block kept together via content-derived `\Needspace{260.0pt}` chapter guard | Chapter integrity keep; non-blocking |
| 42 | 659.2 | 138.5 | p43 SGLang+RadixAttention card kept whole (4-line tail) | Card keep; non-blocking |
| 55 | 675.0 | 122.7 | p56 SWE-bench card kept whole (4-line tail) | Card keep; non-blocking |
| 35 | 683.0 | 114.7 | After chapter-6 timeline table, synthesis multicols starts p36 under fixed `\Needspace{0.30\textheight}` guard | Conservative/avoidable guard; isolated, modest; non-blocking |
| 52 | 683.4 | 114.3 | p53 starts the substantive 8-line tail block of SWE-Bench Pro note (points continuation + limitation + Primary URL + 関連URL); kept intact | Coherent tail keep; non-blocking |
| 51 | 684.4 | 113.3 | p52 `Source-backed Technical Notes` heading plus first model-card (~230 pt) moves together | Heading+card keep; non-blocking |
| 20 | 685.5 | 112.2 | p21 chapter-4 Transition timeline table (`wideflow`) cannot fit in remaining space; stays whole | Table keep; non-blocking |

Six of these eleven are whole-small-card keeps. That is the deliberate consequence of keeping tail <4.5-line cards intact so they never produce the prior ≤4-line/detached or URL-only page tops; the cards themselves are only 150–184 pt tall, so they nearly fit, but cannot without splitting the substantive tail or shrinking padding/type (not allowed). They leave about one-fifth to one-quarter of the page bottom blank on a few pages, which is visually noticeable but does not harm reading order, clarity, or printability; page content above remains complete and cleanly framed. Chapter/heading/table/tail keeps are standard keep-with-next behavior. Only p35 is an over-conservative guard; its ~115 pt blank occurs once and prevents multicols start instability, so it is not blocking.

A further modest tier exists: p45 106.8, p38 104.4, p49 104.1, p17 103.9, p46 103.5, p22 103.5, p36 97.4 (mostly whole-card or chapter keeps), and p57 90.7 (cross-family synthesis guard); p35/p49/p57 are guard-related, the rest card/chapter keeps. p2 (TOC, 174.2 pt blank) and p65 (final refs, 441.7 pt) are natural structural page ends, not defects. None of these pages shows clipping, overlap, orphan heading, detached card header, URL-only tail, or split URL.

## Overall flow / readability conclusion

- W34 reads cleanly from cover/front matter into balanced two-column packages, breakable tables with repeated headers, summary, and one-column references; no new visual regression on the exact recheck PDF.
- SP flows cleanly through all nine chapters, with chapter/theme coherence, intact timelines, dense-but-legible cross-family table, coherent technical-note tails, and natural summary→References flow. The remaining bottom whitespace is uneven page color, not broken content or blocked readability; no remaining blocker is evidenced.
- Optional future polish only (non-blocking): tune whole-small-card spacing/keep breakpoints, and consider replacing p35's fixed 30% multicols guard with a content-derived/tighter guard. Any such change requires fresh exact-PDF review.
