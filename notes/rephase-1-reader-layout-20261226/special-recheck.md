# Special layout recheck — 2026-12-26 (root §3)

## Scope / edits (same SP files only)

- `scripts/survey_longform_generated_v2.py` — SHA256 `1f5ee7eb37aeb9eb0e4e5913dbe39749d44d6483df3bded510c8ba7bc8f9ef6b`, 54,906 B.
- `tests/test_reader_integration_longform.py` — SHA256 `d3435e9cb1912374af1ee2ee8569b016ee0094fb5a7c6cda4c1153a9fe633c1c` (focused layout test updated for measured `\vbox` boxes, guards, URL policy).
- `templates/survey/jgaisurvey.sty` untouched from separate shared-style change `b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11`.
- No generated file/State/receipt/review/surface/authority edit; no Git/network/subagents.

## Implementation

- Note chunks are now TeX-measured `\vbox` registers (`SurveyMetaBox`, `SurveyPointsBox`, `SurveyTailBox`, plus Head/Body/Whole boxes) built with `\vbox\bgroup ... \egroup`, never as a macro argument; raw URL `%`, `#`, `_`, `$`, `~`, `-`, parentheses/brackets are preserved through `\url{}` catcodes.
- Added `\appto\UrlBreaks{...}` for xurl-missing punctuation breaks (`- ~ % $ ( ) [ ] < > | * "`); `_check_render_url` refuses `^` (url.sty `^^` hazard) with the existing unsafe-URL refusal.
- Tail grouping is height-aware in TeX: a measured tail taller than `\textheight - 4\baselineskip` falls back to breakable unboxed flow; a measured whole body/head taller than the same page-fit cap also unboxes breakably; small-tail cards (`<4.5\baselineskip`) stay whole only when the measured whole card fits. Normal cards use an unbreakable head (chronology + points label + earlier points) and unbreakable substantive tail (last point + limitation + URLs); struts at chunk boundaries preserve natural baseline advance (registered no collisions; 184.1 pt reference card height matches baseline).
- No detached card headers: head and tail are each kept as blocks; small cards are never split header/body; chapter headings remain on the same page as their theme block. Synthesis multicols uses a `\Needspace{0.30\textheight}` guard to prevent mid-page multicols overflow seen in the stress variant.

## Final normal SP developmental smoke

- Job: `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/smoke-special-iter16-20261226T0940Z`
- `PDF_ASSEMBLED`, `log_qa_status=PASS`; **65 pages**, PDF SHA256 `b11dcc633174a3f9601412b931c940a4c9e2966db03d2c62714ba7c1965a085d`, 748,333 B.
- Pins: `main.tex` `36073a8f1653d97100bc7f183b54821b63d164dd1f372beeeeb9006512d988d9`; `references.bib` `cc3917cb5f8532de75270bcad7dfa9928acf6a39fb98a8d39effb3d6b4679080`; `main.log` `f1a42951c68157b28e59e3b196388ed163f46c00f810fb1873509fac0ec23059`; input `28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411`; renderer `1f5ee7eb…`; style `b1f92004…`.
- Log: 0 overfull/underfull hbox/vbox, 0 missing characters, 0 undefined refs/citations, 0 biblatex rerun. Surface-gate lexical scan of generated `main.tex`: 0 findings.
- Rendered checks: normalized text equals baseline (96,902 chars); 0 text outside MediaBox; 0 line collisions >3×3 pt; 1,301 links / 274 URI / 131 unique / 0 outside/bad targets; first TOC link and outline target page 2; all 9 chapter headings share page with their theme box; page bottoms with detached card header: 0.
- Page-top tails: 8 coherent continuations, all ≥5 lines (5–8 lines), all start with a bullet and include limitation/URL blocks; no URL-only, ≤4-line, URL-fragment, or mid-URL tails.
- Gap outcome: **p23 9.5 pt blank (was ~171 pt); p47 7.7 pt blank (was ~170 pt)**. Residual gaps remain at p15 ~181 pt, p4 ~171 pt, p9 ~164 pt, p24 ~147 pt, p12 ~147 pt (whole-small-card/chapter stays; see Limitations).
- Tests: `PYTHONPATH=…/candidate-work python3 -B -m unittest tests.test_reader_integration_longform -v` → 15 tests, 11 pass + 4 optional actual-R2 skips (0.76 s). New test covers anchors, chapter guard monotonicity, box/fallback markers, raw `%#_` URL preservation, and `^` refusal.

## Rendered stress variant (tall note + arbitrary URLs)

- Root: `/tmp/opencode/sp-layout-dev-20261226/stress-root` (disposable copied scripts/templates/schemas/config + modified R3 surface; input SHA256 `24d2021b2d3c74ac…`). Variant: 30 long technical points / long chronology+limitation note with raw `% # _ - ~ $` URLs and long `%`/`-` runs; small note with 25 supporting URLs mixing `% # _ ~ -` runs.
- Job: `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/smoke-special-stress6-20261226T0930Z`
- `PDF_ASSEMBLED`, `log_qa_status=PASS`; **71 pages**, PDF `47a24a0c852375b030788d2ed6428abe69fdd30d8a895ead5534066378954de4`, 774,220 B; `main.tex` `93918fa563f6af74fc243dfb51f567c875331b059996717d0b4d770003f75a22`; `references.bib` `ef9e67174f8203bfa59cead2a4afdd645d68e62c5fbba910a0ac9827b52acbe0`; `main.log` `8babf3b94b4eff93a4b6f61bff2568579495d10e88c8566a41034fecf01ba8e5`; renderer `1f5ee7eb…`.
- Log findings all 0 (overfull/underfull hbox/vbox, missing chars, undefined refs/citations, biblatex rerun). PDF contains raw `% # _`, all 30 stress points, all 25 supporting rows/URLs, 1,677 links / 156 URI / 0 outside/bad targets, 0 replacement/control chars; tall head/tail fallbacks exercised without overflow.

## Preserved jobs / rejected attempts

Iter7 (sbox/lrbox tail, gaps remained), iter8/9 (unboxed adjacent blocks compressed vertical advance; rejected), iter10 (small-card header/body split reduced gaps but detached card headers + 212 pt chapter gap; rejected), iter11 (compile failure `Extra \else`; preserved, never reused), iter12/13 (natural spacing; iter13 had synthesis multicols stress overflow; preserved), iter14 (head penalty insufficient against detached card mid-break), iter15 (head kept unbreakable; tall stress head unguarded initially exposed missing fallback; fixed), stress1–5 (stale script copy / intermediate variants; preserved), iter16 and stress6 are final clean jobs.

## Limitations

- Residual normal gaps: p15 ~181 pt, p4 ~171 pt, p9 ~164 pt, p24 ~147 pt, p12 ~147 pt remain from whole small-card/chapter block keeps; further reduction would require splitting small cards into detached headers or partial-sentence tails (rejected to preserve no-detached-headings and intact substantive ≥5-line tails) or changing style padding/type (forbidden).
- Stress is development evidence only (no formal source receipt/Gate/State/Candidate/Publication); `^` URLs are explicitly refused; `% # _` and tested punctuation are rendered raw and compile cleanly. No independent visual review performed in this unit.
