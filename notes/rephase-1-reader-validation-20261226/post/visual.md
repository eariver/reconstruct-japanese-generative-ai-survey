# Independent post-render VISUAL decisions — 2026-12-26

**Decisions: both PASS** — W34 all 2/2 and SP all 5/5 required VISUAL checks PASS, with explicit nonblocking limitations recorded below. These are fresh author-independent visual reviewer inputs on the exact installed PDFs, not a runtime/approval record and not a substitute for the separate semantic reviews, Gate, stage validation or Human decision.

## Exact scope and method

- Worktree: `.rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work` (tool epoch `acde3d9f…`).
- **W34**: reader manuscript `sources/2026-W34/publication/v2/reader-manuscript-v2.json` file SHA256 `06cea6777da59bf855b2861347e05d9f171e3ee29370c3777f623fbcdd2ba5a7` (18,053 B; internal `manifest_sha256` `088155bf…`); installed `surveys/weekly/2026-W34/main.pdf` SHA256 `ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b` (380,581 B, **15 pages**); actual `main.tex` `72002cab…`.
- **SP**: reader manuscript `sources/SP-efficient-llm-2026/publication/v2/reader-manuscript-v2.json` file SHA256 `1561b7a1c4e128607cc5634fe2f1a815dfeb1597619fb0558219a05d3044100e` (20,387 B; internal `manifest_sha256` `804ffdf4…`); installed `surveys/special/efficient-llm-2026/main.pdf` SHA256 `347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93` (748,333 B, **65 pages**); actual `main.tex` `be39d518…`.
- Method: offline PyMuPDF 1.28.2 fresh page-by-page renders (all W34 15 pages and all SP 65 pages sequentially at 130 dpi), generated in fresh scratch `/tmp/opencode/visual-review-20261226`; then actual visual inspection via full-page images and salient detailed crops at 200–260 dpi (covers, frontmatter, scope boxes, TOC, section openings, theme/claim boxes, tables, card breaks/continuations, references, tails). Geometry/page-size/font/link checks used PyMuPDF read-only; file hashes used stdlib hashing. All renders were performed with `nice -n 10` and 4 GiB virtual-memory cap. No Git command, network, subagent, project execution/import, TeX rebuild or runtime/worktree write was used. Only this file and `post/W34-visual.json`, `post/SP-visual.json` were written in the packet.

## W34 — decision PASS (2/2 checks)

Checks in `post/W34-visual.json`: `EXACT_PDF_VISUAL_REVIEW`, `WEEKLY_RENDERED_PAGE_REVIEW` (both PASS).

Verified: 15 pages visually complete; cover metadata/headline/deck/anchors/strapline; running headers/footers; frontmatter and scope box p2; Sections 1–7 at pp.2,4,7,8,10,11,11; five full-width tables (pp.3-4, 6, 8, 9-10, 11; repeated headers on p4/p10; no split row/clipping/overlap); two-column body; full-width Section 7 synthesis; one-column references [1]–[57] pp.12–15; 14 embedded subset fonts; 230 links (167 named + 63 URI/53 unique URLs) resolve; 7 PDF bookmarks match sections. No blocking visual defect.

Recorded nonblocking limitations:

- Cover headline p1 breaks as `…止 / めるのか` (short second line); narrow-column section headings split words at line end (p4 `エージェン / ト`, p8 `使わ / せる`, p10 `利用 / 料`, p11 `確認でき / た`).
- p4 right column top has standalone citation `[19]` at y≈503 pt, visually detached from the Ant Group paragraph ending at the left-column bottom and sitting directly above the AWS paragraph (readable, content/link intact).
- p11 Section 6 is a short two-column region: left column holds heading + two lines while the right column begins the continuation `を記す。Grok Bot…` at the top beside the heading (awkward but not overlapping).
- Citation groups can break between numbers across lines (e.g. pp.4,5,7,8,10).
- p15 holds only references [53]–[57] with ~560 pt blank bottom (natural end-of-bibliography tail, not a structural blank page).

## SP — decision PASS (5/5 checks)

Checks in `post/SP-visual.json`: `EXACT_PDF_VISUAL_REVIEW`, `LONGFORM_MIXED_LAYOUT`, `LONGFORM_PAGE_BALANCE`, `TECHNICAL_NOTES_TAIL_NEEDSPACE`, `TOC_HIERARCHY` (all PASS).

Verified: all 65 pages visually complete; cover p1; frontmatter/scope box/TOC p2; 11 numbered sections (pp.3,5,13,19,29,34,40,47,49,58) and 9 package openings; 9 Theme at a glance boxes, 9 Claim boundary boxes, 9 Transition timelines (all full width ~x=51–544 pt); 130 Technical Notes cards; p58 4x4 Cross-family comparison table; pp.58–59 Section 11 synthesis; pp.59–65 one-column references [1]–[132]; 17 subset fonts; 1,301 links (1,027 named + 274 URI/131 unique URLs) resolve; 12 level-1 bookmarks match TOC. Wide surfaces full-width, narrative two-column balanced (left ~51–288 pt, right ~308–544 pt, ~19.9 pt gutter), references one-column; all three required markers recorded in `LONGFORM_MIXED_LAYOUT`. TOC 12 top-level entries with aligned leaders/page numbers (2,3,5,13,19,29,34,40,47,49,58,58) and 12 verified named links/targets. Technical Note cards break only at the macro seam (p11→12, p16→17, p27→28, p33→34, p37→38, p48→49, p52→53, p53→54); every continuation page starts with substantive bullet + limitation + URL(s) in a clean bordered card, never URL-only/tiny tail; long URLs wrap inside cards without overflow.

Recorded nonblocking limitations:

- Several Technical Notes pages have 131–183 pt (~18–25% of the ~744 pt body height) unused bottom space before the next card head moves to the next page: p4 ~173 pt, p9 ~166 pt, p12 ~149 pt, p15 ~183 pt, p24 ~149 pt, p42 ~131 pt. These are keep-together/card-break whitespace, not blank pages, isolated boxes, frozen columns or padding. p2 TOC has natural ~174 pt bottom margin; p65 natural ~441 pt tail after references [124]–[132].
- Citation groups wrap/split across lines in dense card/table text (e.g. pp.3,5,6,7,14,19,20,29,34,42,49,50,51,58); citation-only lines at bullet/card ends are common but remain attached to their sentence.
- p58 cross-family table uses small but legible type; cells wrap without overlap/clipping. Very long URLs wrap across lines inside cards (e.g. p10 Qwen3-Next, pp.61–64 references).

## Inspection limits

- Visual judgment is on rasterized fresh page renders and crops of the exact installed PDF bytes; no print proof, color-managed/ICC check, accessibility/PDF-UA tagging audit or pixel-diff against a previous build was performed.
- No TeX rebuild, project module import/execution, Gate/stage validation, deterministic quality re-execution, Git command, network fetch, subagent or runtime/State/Production write was performed. Semantic/editorial sufficiency and review independence beyond visual/layout evidence are out of scope for this record.
- Nonblocking limitations above are disclosed rather than suppressed; if a strict zero-blemish typographic standard is required, the p4 orphan citation and heading mid-word wraps in W34 are the first items to polish.
