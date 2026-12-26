# Special reader layout repair — concise results

Date: 2026-12-26 UTC. Scope: `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/candidate-work` only.

## Files edited (only these)

- `scripts/survey_longform_generated_v2.py` — SHA256 `7ac6d7d25af48b71227ce69845162ff7dacd31e619457aa75003b35015589a31` (52,254 B).
- `tests/test_reader_integration_longform.py` — SHA256 `a733b03b850954b55be0f1efe621574ba0a86314ea1dbea2895b43844f958965` (one focused layout test added).
- No shared-style edit. `templates/survey/jgaisurvey.sty` remained the separately changed `b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11` (6,620 B). B2/B5 checks on final PDF: 0 overfull hbox, 0 URL extra-space hits, 131 unique URI targets.
- No generated file, receipt, review, State, authority, or source surface edited.

## Implemented layout logic

- **B1:** each technical note's last point + limitation + primary/supporting URLs are typeset into a measured, unbreakable tail box (`\SurveyTailBox`). A content-measured `\ifdim` compares the tail height to `4.5\baselineskip`: tails at least 5 lines stay grouped as an unbreakable block after the head; smaller tails keep the entire note body in one unbreakable box. This removes URL-only/≤4-line page-top remnants and URL page splits without making every card unbreakable. In the final smoke, only six page tops contain a cohered last-point+limitation+URL block (5 lines each: pp. 10, 27, 37, 38, 47, 53); no URL-only or ≤4-line remnants remain.
- **B3:** package chapter guard is now content-derived (`_chapter_guard_points`) from headline/deck/qualifier/theme-row wrapping and theme-box height, instead of fixed `0.24\textheight`. All nine package headings and their theme boxes are on the same page in the final smoke.
- **B4:** summary guard reduced `0.28 -> 0.20\textheight`; removed the forced `\clearpage\onecolumn` before bibliography and added a `0.15\textheight` guard; References remain one-column globally. Final smoke is 63 pages; summary flows naturally from p.56 into p.57, References start p.57, and the final sparse page is only the last reference page (485.9 pt below text).
- **B6:** added `\phantomsection` before the front `\addcontentsline`; first TOC link and PDF outline now target p.2 (verified with PyMuPDF/pypdf).
- Added local `\Needspace{5\baselineskip}` before package narrative/synthesis `multicols` blocks after a late-page-start overfull-vbox experiment; final log has zero overfull/underfull hbox/vbox and zero missing characters/references.

## Development jobs (all preserved)

Base: `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/`

- `smoke-special-baseline-20261226T0443Z` — baseline script `3717c4f1…`, 63 pp, PDF `50cb371db29152fc…`, 746,937 B, clean log; reproduced B1/B3/B4/B6 baseline.
- `smoke-special-iter1-20261226T0500Z` — samepage-only tail attempt; failed to stop URL-only tops (63 pp, clean log).
- `smoke-special-iter2-20261226T0505Z` — unconditional two-minipage tail split; no URL-only tops but 2 `Overfull \vbox` (11.88 pt at p.6) and small tails.
- `smoke-special-iter3-20261226T0520Z` — Python-guess unbreakable cards; 67 pp, large whitespace.
- `smoke-special-iter4-20261226T0535Z` — conservative threshold; 65 pp, large whitespace (max 275.6 pt blank).
- `smoke-special-iter5-20261226T0545Z` — TeX-measured tail threshold; 63 pp, no URL-only/≤4 tails, but 2 `Overfull \vbox` (multicols start near page bottom).
- **Final: `smoke-special-iter6-20261226T0600Z`** — 63 pp, PDF `ad1026b408a703ca8b4d1fd02343e99284334ea49b1d8dbbf350bea3b8c0f8a8`, 745,580 B; `main.tex` `09905c94676d2f8e3bdf777e1ee4781d4ced4d5c536f5632ff803b7feae96859`; `references.bib` `cc3917cb5f8532de75270bcad7dfa9928acf6a39fb98a8d39effb3d6b4679080`; `main.log` `0780a1209e28c54d689ea399dde43b7d9c2643d97c3cce790390997f0ae4f532`; input snapshot SHA256 `28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411`; style `b1f92004…`. Metrics: 0 overfull/underfull hbox/vbox, 0 missing chars, 0 undefined refs/citations, 0 biblatex rerun, `log_qa_status=PASS`. Verification: normalized PDF text sequence identical to baseline (96,902 chars), 0 line collisions/text outside MediaBox, 1,301 links (274 URI, 131 unique; 0 outside/bad targets; baseline's 4 extra URI annotations were zero-size URL page-split artifacts), 17 embedded font subsets/0 raster images, all note/bibliography URLs resolvable, surface-gate lexical scan 0 findings.
- Tests: `PYTHONPATH=.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/candidate-work python3 -B -m unittest tests.test_reader_integration_longform -v` → 15 tests, 11 pass + 4 optional actual-R2 skips (0.75s); added `test_layout_anchor_guards_and_note_tail_policy`. Optional real-R2 env run: 3/4 pass; `test_p6_deck_qualifier_supporting_urls_and_grouped_render` fails at its pre-existing read-only assertion `assertFalse((source_root/"publication").exists())` because this R3-derived copy already contains `sources/SP-efficient-llm-2026/publication/v2/`; unrelated to layout edits, not modified.

## Limitations

- Development render smoke only: no source receipt/tool-epoch/State/Gate/review/Publication/Candidate/Release action; final PDF is not visually/independently accepted.
- Six coherent 5-line card-tail continuations remain at page tops (listed above) by the measured ≥5-line tail policy; they are complete last-point+limitation+URL blocks, not URL-only or partial-sentence tails. Raising the threshold to 6 lines was measured (iter4) to increase page count/whitespace substantially.
- Final Summary splits across pp.56–57 into References; p.55 ends ~155 pt above text bottom (section-10 guard), and the final reference page is naturally sparse.
- No shared-style change needed for Special; B2/B5 rely on the already-applied shared style `b1f92004…`. No Git, network, subagents, installs, or stale-runner execution were used.
