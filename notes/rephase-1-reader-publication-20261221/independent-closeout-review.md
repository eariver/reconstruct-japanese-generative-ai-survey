# Independent documentary closeout review — reader proposals

2026-12-22. Read-only local documentary binding under AGENTS role separation. No Git/status/log/HEAD/readback, network/install, project imports/runtime/tests/live validators/writers, or subagents were used. Earlier evidence, links, source maps and manuscripts were not edited; only this review and its matching machine JSON were added under this packet.

**Verdict: `READER_PROPOSAL_DOCUMENTARY_CLOSEOUT_BOUNDED_PASS_WITH_ONE_HASH_PIN_DISCREPANCY / GENERATED_ROUTES_BLOCKED`.** The proposals, final pins, erratum scope and documented route/state blockers bind to the saved files, with one non-substantive pinned-hash transcription discrepancy in `reader-compatibility.md` (D1 below). This is not a formal generated-reader, semantic, editorial, visual or PDF approval; no stage advance or publication occurred.

## 1. Documents and method

Read the current entry top sections (2026-12-22 and 2026-12-21), `outputs/rephase-1-reader-publication-assessment.md`, `outputs/reader-publication-20261221/README.md`, `W34.md`, `SP.md`, full `notes/rephase-1-reader-publication-20261221/astra-closeout-resolution.md`, `astra-resolution.md`, `entry-check.md`, `reader-compatibility.md`, `independent-compatibility-review.md`, `source-choice-check.md`, W34/SP R3 reviews and machines, `sp/r3-erratum.md`, R1/R2 preservation and change logs, source maps, authored data, saved entry/source-choice machine records, saved post-inventory, and the external 4daf display pack pins. `candidate-work` was inspected read-only only for State values/checkpoint absence and a small set of documented file hashes; the 12,354-file worktree scan was not rerun. Mechanical checks used local file hashes/sizes, JSON/Markdown parsing and filesystem existence only; no external URLs were queried.

## 2. Final file identity and review pins

Verified actual sizes and SHA256 against the R3/erratum/source-map/closeout pins:

| artifact | bytes | SHA256 | pin status |
|---|---:|---|---|
| `outputs/reader-publication-20261221/W34.md` | 46,906 | `67e3990266c7a295682de58034eadc740b25aaa4c366fef01fc41a2d007a19dc` | W34 R3 + source-map match |
| `w34/authored.json` | 4,633 | `e93eeae64dc56bccfab1c9a7c568d83c502b4b316b97a632ee14d4586811347a` | W34 R3 + source-map match |
| `w34/source-map.json` | 326,744 | `49920bd852bcc2aa8ffc8331a4e897e2813c49393f2ee4986338c044de3daf80` | W34 R3 + source-map match |
| `w34/author-notes.md` | 19,177 | `3646646e5a1f1b6faae423d04c0c21bb275faad36341855b98a2e8d04a1b0433` | source-map match |
| `w34/r3-change-log.md` | 3,221 | `24a8b9ad83e6966408c89c006fd06f1ed7c7ac05a8ce5dcc47db1a70cdca01c1` | W34 R3 + source-map match |
| `outputs/reader-publication-20261221/SP.md` | 199,135 | `07072b3aac0bfff1f53df22e6d53b3b71b4820152fe41a7aeed446b32fdc49b6` | erratum final pin match |
| `sp/authored-data.json` | 249,737 | `8b6c6b94f34f26fdf996df77727f6e01ca0fe52d59b8de5d5694be1d2c95d280` | R3 machine + erratum final pin match |
| `sp/source-map.json` | 780,407 | `2de60f347cc8e13f03e46c2b66e781b549c6224b91d79caa5d6161395f7e78c4` | erratum final pin match |
| `sp/author-notes.md` | 7,914 | `c06e3eec90453ae525d32f2373d8c19a386abb58225019dd7f2e09e82dfc9a8b` | R3 machine + erratum final pin match |
| `sp/r3-change-log.md` | 4,293 | `c1b73af7b5097d00011c4d2100152b04d5016b14b9d2e61937ba6d7bef596e56` | R3 machine + erratum final pin match |
| `sp/r3-erratum.md` | 6,868 | `6324190141732d962a8d141e55b876b3c818014395d5b70ca48b068947c81743` | own hash not embedded; computed here |
| `outputs/reader-publication-20261221/README.md` | 1,556 | `43ab72beedac6ef621816f324209f6aaba62522d9109f581443f5adced5bc102` | no conflicting pin |
| `outputs/rephase-1-reader-publication-assessment.md` | 3,010 | `b9ff62239fe9a189a1e2c344d7f363a67b17b430b6f1616e9a480b05aa0291c9` | no conflicting pin |

All W34 R1/R2 and SP R1/R2 preserved snapshots match the hashes recorded in `source-map.json`, `author-notes.md`, change logs and the R2 machines. W34 R3 changed only the recorded scoped text lines (including HC-01/HC-02 and optional R2 fixes); its link count remains 56 occurrences/53 unique URLs with 0 added/removed versus R2. All packet Markdown local relative links check out; SP's 12 TOC anchors target the 12 explicit `<a id=...>` anchors in `SP.md`.

Other pins verified: `entry-check-machine.json` 57,842 bytes/`8e707b61...`; `source-choice-check-machine.json` 398,289 bytes/`21a82b1f...`; `reader-compatibility-dids.json` 554,882 bytes/`7e553174...`; saved post-inventory 3,246,789 bytes/`619648ea...`; external `verification.json` 25,676 bytes/`2282dbda...` and all external display-pack pins. Full machine hashes are in the matching JSON.

## 3. SP post-R3 GPTQ erratum

The post-R3 erratum resolves only R3-LOW-1 in two files: `SP.md` line 969 and `source-map.json` top-level `/p6_scope_boundary`. The old fragment `GPTQは3〜4ビット重みで小のパープレキシティ費用、` is absent (0 occurrences) and the after text is present once in each file. `SP.md` remains 1,853 lines and `source-map.json` 15,215 lines; each grew +42 bytes, matching the 42-byte replacement delta. `sp/authored-data.json`, `sp/author-notes.md`, `sp/r3-change-log.md`, `sp/r1/`, `sp/r2/` and the p6 accepted-Draft/deck distinction are unchanged. All five final erratum pins match actual files.

The SP R3 machine records pre-erratum pins for `SP.md` (`e31a62c1...`, 199,093 B) and `source-map.json` (`a84ae616...`, 780,365 B). Those are exactly the erratum's "before" pins and are superseded only for those two files by the exact erratum; `authored-data.json`, `author-notes.md` and `r3-change-log.md` still match the R3 machine. No pre-erratum R3 snapshot is retained in the packet, so byte-for-byte isolation rests on the erratum before pins, final pins, unchanged files and the +42/+42 delta; no pre-erratum R3 blobs exist to re-diff independently. The scoped R3 review's typo finding is thus corrected, but the erratum itself is an author check record, not a new independent semantic/formal PASS.

## 4. R1/R2 supersession and proposal-only status

R1/R2 reviews and machines are preserved historical/superseded scope: W34 R1 CHANGES_REQUIRED to R2 `PRIOR_FINDINGS_RESOLVED_WITH_HIGH_IMPACT_CORRECTIONS` to R3 HC-01/HC-02 resolved; SP R1 CHANGES_REQUIRED to R2 `R1_TEXT_AND_TRACE_CORRECTIONS_VERIFIED_RESIDUAL_BLOCKERS_OPEN` to R3 `R2-M1…M6 VERIFIED` with one low typo resolved by the erratum. None of the R1/R2/R3 machines or reviews claims formal reader/semantic/visual/PDF approval. The current entry and closeout correctly label R1/R2 as preserved history, not current verdicts.

## 5. Proposal counts and boundaries

- **W34:** source-map has 45 selected (24 primary / 21 supporting; 30 VERIFIED / 15 PARTIAL; all MATERIAL), 5 reader sections, 97 boundaries, 10 obligations and 2 Weekly requirements. All 53 unique Markdown URLs are among accepted source-map URLs (56 occurrences); no non-HTTP/non-card links; 5 accepted source URLs are not used in the reader. The active `W34.md` has zero occurrences of the previously corrected terms checked here (`データを置ける地域`, `週末`, raw byte counts, dollar figures, etc.). Full 409-row Matrix membership/status/materiality integrity checks remain distinct from bibliography scoping: only the 45 assigned/cited selected records require public reader provenance (17 effective-locator matches, 28 non-public locators: 16 Drive handoffs + 12 local inventory paths). Unselected 364 rows (including 23 entity-URL failures and C092/C093 non-HTTP entity paths) remain preserved/unpromoted; a path-only Discovery swap cannot resolve the 28 locators. W34 c017 locator-vs-entity distinction and c096 recorded access date/observation timing are documented consistently with source-choice-check.
- **SP:** 9 packages, 130 selected records (14 PRIMARY / 116 supporting), 130 technical notes and 130 references, 15 obligations (2 SATISFIED EFF-O01/EFF-O07, 13 LIMITATION), 5 residual limitations and 4 qualitative comparison dimensions. Source-choice evidence: 109 exact entity-URL matches, 19 single-source accepted-card URL replacements, and 2 multi-source cases (`EFF-D062`, `EFF-D093`) with explicit editorial primary/supporting choices. All 131 unique Markdown URLs are within source-map allowed URLs; the 21 old wrong canonical URLs are absent; both URLs for D062/D093 appear in each note and reference (lines 1344-1345/1823 and 1502-1503/1835). The 21 current-contract URL/provenance mismatches are real and stop before authored input (first `EFF-D094`); the 19+2 choices are proposal/editorial evidence only. `authored-data.json` keeps `proposal_multi_source_selections` outside `authored_payload`, marked proposal-only/not current accepted source change; it is not a valid current-contract authored input. The p6 display deck (`ネイティブ低ビット`) differs from the accepted Draft deck (`素朴な低ビット`) and remains explicitly distinguished; generated exact-deck compatibility is unresolved. No runtime Core authority or retroactive metadata change is implied.

## 6. FROM-state correction and no generated output/publication

`entry-check.md` §3 named `VALIDATED_DRAFT.json` as the validation checkpoint slot; `astra-closeout-resolution.md` §1 and `reader-compatibility.md` §1 explicitly correct the next FROM-state checkpoint to `DRAFT_COMPLETE.json` (derived from current `lifecycle_state`). Direct read-only stat confirms both `DRAFT_COMPLETE.json` and `VALIDATED_DRAFT.json` are absent on both routes, while `ARCHITECTURE_ESTABLISHED.json` is present; `publication/` and `surveys/` are absent. Both States are `DRAFT_COMPLETE`, history length 7, Architecture approved, Publication Preview pending, next `stage:reader-publication-validation`, with validation/publication_preview/freeze/release pending. No formal generated reader surface, TeX, PDF, reader Gate, stage advance or publication exists; there are no current reader anchors to overwrite. The preserved `entry-check.md` text was not edited; the correction lives in the later closeout/reader-compatibility/source-choice-check documents.

The saved 12,354-file post-inventory (3,246,789 bytes, SHA `619648ea...`, canonical `d3be9564...`) matches the 4daf external verification pack and both saved observation records; `entry-check-machine.json` records exact pre/post worktree sameness (0 missing/extra/SHA/phys mismatches) and `source-choice-check-machine.json` records the same post-check exact match. This review read those saved observations rather than rerunning a live inventory scan.

## 7. Discrepancies, limitations and blockers

**Documentary discrepancy (must be recorded):**
- **D1 — wrong machine SHA in `reader-compatibility.md:7`:** documented `ddb53dd114bd5c1aa4f00967773e087df768f0581d0295da70a7c7ec7d035347`; actual `reader-compatibility-machine.json` is 71,032 bytes, SHA256 `ddb53dd114bd5c1aa4f00967773e087df768f0581d0295da70a7c8ec7d035347` (one hex digit differs at position 53: `...a7c7...` vs `...a7c8...`). Size matches; no evidence the machine record was altered. This is a documentary pin discrepancy, not a source/manuscript/state defect; it prevents claiming every recorded pin is clean without an erratum.

**Expected/superseded pin caveats (not new defects):**
- SP R3 machine pins for `SP.md` and `source-map.json` are the pre-erratum R3 values; the erratum explicitly supersedes both and its final pins match actual. Pre-erratum R3 bytes are not retained for independent byte-diff.
- `entry-check.md` retains the old `VALIDATED_DRAFT.json` label; later documents and actual stat correct the FROM-state slot to `DRAFT_COMPLETE.json`.
- Preserved author-notes written before the independent R3 reviews contain temporal wording that independent review had not yet occurred; the R3 review/machine files now exist and match the active bytes listed above.

**Unchanged generated-route blockers (correctly reported, no next unit started):**
1. W34: Weekly projection accepts root Discovery (369 aggregate IDs disjoint from the 409 Matrix IDs) instead of the accepted effective Screening Discovery (439 event records); 28 selected locators are non-public intake paths; the Weekly authored envelope cannot emit the proposal body; wiring/registry names remain separate. Full Matrix checks are required, bibliography scope is the assigned/cited union only, and unselected failures must not be promoted or silently dropped.
2. SP: current Longform projection fails at `EFF-D094` and the 21 selected URL/provenance conflicts before authored input; D062/D093 have no structured accepted primary-source selector and their proposal choices are outside the accepted payload schema; p6 display-deck/text representation and reader-text integration remain contract work; no valid current-contract authored input exists.
3. TeX/PDF: LuaLaTeX, latexmk/Biber, TeX Live and HaranoAji are absent locally; no real PDF build, exact-PDF visual review, PDF/quality validation or TeX output is available without separate authorized toolchain work.
4. No formal generated reader, semantic/editorial PASS, Reader Gate, stage advance, Candidate/Preview/Freeze/Release or publication occurred; whole result remains NOT_READY with DM021/DM022, fresh R4 audit, quality/adoption/savings open as stated in the closeout.

## 8. Disposition

The closeout's bounded conclusion — proposals prepared at the pinned bytes, SP post-R3 erratum exact and bound, both DRAFT_COMPLETE States preserved, generated reader routes blocked by the recorded source/contract/toolchain findings — is supported by the documentary evidence. D1 is the sole pin mismatch found; with D1 recorded, this independent check binds the proposals as proposals only and records no new acceptance or next-unit action.

## 9. D1 narrow resolution and corrected pin (appended 2026-12-22)

The D1 record in §7 and the original matching machine JSON is preserved. Rechecked alone: `reader-compatibility-machine.json` is unchanged at 71,032 bytes, SHA256 `ddb53dd114bd5c1aa4f00967773e087df768f0581d0295da70a7c8ec7d035347`. Root-corrected `reader-compatibility.md:7` now records that exact SHA and the note `(transcription corrected per [independent check D1](independent-closeout-review.md); machine data unchanged)`; `reader-compatibility.md` is now 23,640 bytes, SHA256 `1cbdc888f26bb8ba0e9cc71c3f8705f9ac0ab61cd23f956f28b258c66dd74213` (prior review pin 23,531 bytes/`d84a4937...`). The D1 link target exists. All other prior pinned artifacts (40 of 41; reader proposals, source maps, authored data, erratum, reviews, closeout/state/inventory evidence) remain byte-identical. Final bounded verdict remains `READER_PROPOSAL_DOCUMENTARY_CLOSEOUT_BOUNDED_PASS_WITH_ONE_HASH_PIN_DISCREPANCY` (D1 transcription now corrected in the source document, original discrepancy record preserved) / `GENERATED_ROUTES_BLOCKED`; no formal generated reader, semantic/visual/PDF pass, stage advance or publication claim is added. Stop at Human Commit Point.
