# Special final refinement — 2026-12-26 (root §4)

## Final verdict / selected layout

**Selected V1: macro refactor + current page flow (no inline-label/trailing-skip compaction).**
Three bounded SP variants were rendered and compared; V2/V3 compacted the note structure but shifted
chapter/page residues into larger or stress-failing gaps, so V1 is the best whole layout.

- `scripts/survey_longform_generated_v2.py` — SHA256 `e4e41418bba8beedf3a3909a049a8194edbd2bd076ba5528834e85b2b379cfc9`, 53,778 B.
- `tests/test_reader_integration_longform.py` — SHA256 `bc247524ea16767e3e647ffac44ace666e2f0acaf4be930bb114f4bf6897d881`, 84,385 B.
- `templates/survey/jgaisurvey.sty` — unchanged `b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11`.
- No other path edited. Tests: 15 tests, 11 pass + 4 optional actual-R2 skips (0.77 s).
- Refactor: repeated per-card TeX algorithm is now a single preamble `\newcommand{\SurveyFlushNote}{...}`; boxes are populated by raw URL-safe `\vbox\bgroup ... \egroup` per note, then consumed by the macro. Height checks simplified: small-tail path checks one combined `SurveyWholeBox`; normal path checks head/tail against the same `\textheight-4\baselineskip` cap and falls back to breakable `\unvbox` flow. Consumer-facing headings/labels/citations/URLs and source order are unchanged.
- URL policy: original single `^` is accepted and rendered raw (no new blanket restriction); only literal double-caret `^^` is refused as the actual `url.sty` hazard. `%`, `#`, `_` and tested punctuation remain raw/catcode-safe; `\appto\UrlBreaks{...}` extends legal punctuation breaks.

## Final normal SP smoke (V1)

- Job: `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/smoke-final-v1-20261226T1000Z`
- `PDF_ASSEMBLED`, `log_qa_status=PASS`; **65 pages**, PDF `6f22efc05eb6fff9e35e77dc7ecff02db60bc998fc02704f5fea7e923f4aa9f6`, 748,333 B.
- Pins: `main.tex` `be39d51810c060da3502fa4db4d85ac654ce76f6242177dfb9ca3f86b93680e3`; `references.bib` `cc3917cb5f8532de75270bcad7dfa9928acf6a39fb98a8d39effb3d6b4679080`; `main.log` `adb519149a1c9edfe36f14f8e2b3843800de9c8504b3763038a649ab983c59d9`; input `28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411`; renderer `e4e41418…`; style `b1f92004…`.
- Log: 0 overfull/underfull hbox/vbox, 0 missing characters, 0 undefined refs/citations, 0 biblatex rerun; surface-gate lexical scan of generated `main.tex`: 0 findings.
- Layout checks: normalized PDF text equals prior baseline (96,902 chars); 0 text outside MediaBox; 0 line collisions >3×3 pt; 1,301 links / 274 URI / 131 unique / 0 outside or bad targets; first TOC link and outline target page 2; 0 detached card-header page bottoms; all 9 chapter headings share page with theme block; 8 coherent page-top tails all ≥5 lines (no URL-only, ≤4-line, split-URL, or mid-sentence tails).
- **Global gap distribution (V1, pages 3–64):** max **180.5 pt** (p15), mean 57.8, median 59.8; sum gaps >80 pt = 2,394.6; counts >150/120/100/80 = **3/6/11/21**; p23 **9.5 pt** (was ~171), p47 **7.7 pt** (was ~170). Largest observed gaps: p15 180.5, p4 171.2, p9 164.2, p24 146.7, p12 146.6, p42 128.8, p55 113.0, p35 111.8, p20 109.3, p51 103.1.

## Variant comparison (all preserved)

| Variant | Job | Pages | Max gap | Mean/median | >150/120/100/80 | Outcome |
| --- | --- | ---: | ---: | --- | --- | --- |
| **V1 selected** | `smoke-final-v1-20261226T1000Z` | 65 | **180.5** | 57.8 / 59.8 | 3 / 6 / 11 / 21 | macro refactor, current flow; clean; p23/p47 fixed |
| V2 | `smoke-final-v2-20261226T1010Z` | 61 | 377.8 | 53.8 / 38.5 | 4 / 7 / 8 / 12 | inline `Technical points:` heading; concentrated chapter gaps (p31 377.8, p53 216.5, p26 195.3); rejected |
| V3 | `smoke-final-v3-20261226T1020Z` | 60 | 197.0 | 54.4 / 41.8 | 3 / 7 / 11 / 19 | inline heading + removed trailing note `\smallskip`; max gap worse than V1 and stress failed; rejected |

## Final stress boundary

- Earlier stress job on the same V1 page layout (before macro refactor): `smoke-special-stress6-20261226T0930Z` — 71 pages, 0 warnings, 30 stress points + 25 supporting rows/URLs present, raw `%#_` preserved, 1,677 links / 156 URIs / 0 outside.
- The single new final stress attempt (`smoke-final-stress-20261226T1030Z`, V3 with single-`^` URL added) `PDF_ASSEMBLED` 65 pp but **2 overfull vbox (6.38306 pt each)** at page 8 narrative `multicols`; V3 rejected. V1 was restored; no second stress job was run (limit 1 final stress).
- V1's single-`^` allowance and literal `^^` refusal are covered by the focused unit test; V1 normal smoke is clean.

## Limitations

- V1 retains whole-small-card/chapter gaps (max 180.5 pt, 6 pages >120 pt, 11 >100 pt); V2/V3 compacting reduced total pages/median gap but worsened max gap or failed stress multicols. No font shrink, filler, or style padding edit was used.
- The final stress result applies to rejected V3; V1 stress evidence is the earlier preserved `stress6` job on the same page layout, not a fresh post-refactor run. Stress is development-only (no formal source receipt/Gate/State/Candidate/Publication); no Git/network/subagents.
