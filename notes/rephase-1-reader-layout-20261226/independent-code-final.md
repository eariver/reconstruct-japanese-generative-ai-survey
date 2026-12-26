# Independent technical final recheck — reader layout repair (2026-12-26, §4)

Role: independent technical reviewer per workspace `AGENTS.md` role contract and
[`astra-resolution.md`](astra-resolution.md) §4. Scope: final bounded recheck of the
author's layout repair in `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/candidate-work`,
including prior [`independent-code.md`](independent-code.md) blockers, latest
[`weekly-recheck.md`](weekly-recheck.md), [`special-recheck.md`](special-recheck.md),
[`special-final.md`](special-final.md), [`renewal.md`](renewal.md),
[`tests/README.md`](tests/README.md), and the current
[`tests-final/README.md`](tests-final/README.md)/raw/pins.

Boundaries observed: no Git commands, no project imports, no TeX runs, no network,
no subagents, no runtime/source edits; stdlib hashing/inventory/diff and read-only
PDF/log inspection only. Visual opinion is **kept separate** below; this review does
not provide visual acceptance.

**Verdict: `PASS_FOR_ISOLATED_TOOL_EPOCH` (qualified by the limits in §7).**
The two blocking findings from the first independent code review are resolved in
code and covered by fresh current-tree tests; exactly six authorized files differ
from `expected782`; all pins/raw snapshots verified; current external full-suite
evidence is 59/59 OK on a snapshot matching the final six-delta tree (minus the
documented fixture exclusions). Limits are explicit and do not transfer visual,
formal-source, Gate, State or Publication authority.

## 1. Six-delta and expected782 verification

`notes/rephase-1-reader-repair-20261223/source-epoch/expected782.json` is
**196,567 B**, SHA256 `23afb2afaefea1dc5aa9b6607659a1548f0f05b8f32919e48a0d227c1902195f`
(pin matches).

Independent stdlib comparison:

- Baseline `reader-source-r3-20261225T182841Z/candidate-work`: **782/782**
  expected782 rows match bytes/SHA256/physical mode; 0 missing.
- Candidate `reader-layout-20261226T042637Z/candidate-work`: **776/782** rows
  match expected782; exactly **6 mismatches**, and they are exactly the six
  authorized delta paths below; 0 missing. Worktree: **12,365 files / 276 dirs /
  350,497,515 B**, no symlinks/nonregular/`__pycache__`/`.pyc`; delta over the
  restored 12,365-file/350,468,565 B baseline is **+28,950 B**; the 11 prior R3
  output files remain omitted and untouched in the read-only baseline copy.
- All latest docs/pins agree: `weekly-recheck.md`, `special-final.md`, `renewal.md`,
  `tests-final/pins.json` `six_actual_pins`, and the current disk bytes/modes.

| Path | Baseline / expected782 (bytes, SHA256, mode) | Candidate (bytes, SHA256, mode) |
| --- | --- | --- |
| `templates/survey/jgaisurvey.sty` | 6,569; `035645caa06eb77e5416ae7a54bc1fb7b987e0b575a02bd4b512bccb5d683aec`; `0o664` | 6,620; `b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11`; `0o664` |
| `scripts/survey_weekly_derivation_v2.py` | 144,876; `03c37c60b37c2858dff0c4592ba92381cd8e23c0879a8d78be713e713fb4bd72`; `0o664` | 146,364; `6cd9736c2ef1de0b483f86d767bd3416e786ac536be2b2ad5166ff897751b884`; `0o664` |
| `scripts/survey_longform_generated_v2.py` | 48,891; `3717c4f1c93a8cf1b6fe1f84e56235abbe8f381eda8951a8400dfd99cdf82312`; `0o664` | 53,778; `e4e41418bba8beedf3a3909a049a8194edbd2bd076ba5528834e85b2b379cfc9`; `0o664` |
| `tests/test_reader_integration_weekly.py` | 76,751; `eb555d3a863572ea9d087e8b013a5e8145739abbf8c68e8d60373f5413eaa176`; `0o664` | 87,191; `67064416800c10fbad8e74c31e80214f8aabb8bf3ce34b29b9692d2252ee8e79`; `0o664` |
| `tests/test_reader_integration_longform.py` | 80,166; `9ec7b034beed6c30479dc51196b48b7883da28bd967a5788b6a3c4c3b510f7f7`; `0o664` | 84,385; `bc247524ea16767e3e647ffac44ace666e2f0acaf4be930bb114f4bf6897d881`; `0o664` |
| `tests/test_reader_integration_renewal.py` | 77,716; `c7151ece9f810cb6a0ae20a85b65ce0a4627edbcb714727f92a831baf3e1cc4a`; `0o664` | 85,581; `2c09257ab60b9713acbaf35692c0298cdca1240f32bc43e23ce76299dc1fe5eb`; `0o664` |

No renewal production checks, seeds, receipts, State, authority, schemas, style
beyond the authorized shared-style write, or generated files changed.

## 2. Prior independent-code blockers — resolved

### B1 Weekly table whitespace — resolved

Current `scripts/survey_weekly_derivation_v2.py:2036-2040` emits
`/\\allowbreak{}`, `\\_\\allowbreak{}`, and `／\\allowbreak{}` (braced control
word instead of control-word-plus-space). Tests updated:
`tests/test_reader_integration_weekly.py` checks explicit whitespace cases
(`A/ B`, `A_ B`, `A／ B`, doubled spaces, tab, newline, no-space controls), old
marker absence, and R2/fixture table content with marker stripping only after
positive whitespace assertions.

Verified evidence:

- `recheck-weekly-pure-20261226T061200Z/result.json` PASS: renderer `6cd9736c…`,
  main `72002cab…` (54,260 B), 8 `\allowbreak{}` / 0 old markers, 5 tables/22 rows,
  167 citation occurrences/57 keys, gate lexical 0 findings, replay equal.
- `recheck-weekly-tests-20261226T062200Z/result.json` PASS: layout 3/3, R2 2/2.
- `smoke-weekly-recheck-20261226T061200Z/result.json`: PDF_ASSEMBLED, 15 pp,
  PDF `9d3378f9…`, log `5ee16aea…`, module `6cd9736c…`, 0 warning counts, shared
  cache unchanged; independent pypdf 230 links / 63 URI / 0 outside.
- TeX space diagnostics: failed first assumption job `tex-space-after-20261226T061500Z`
  preserved; probe preserved; passing `tex-space-after-v2-20261226T062000Z`
  confirms source and extracted/geometric retention (`A/ B`, `C_ D`, `G/ H`,
  `I/ J`, fullwidth geometry matches plain controls; 0 log warnings).
- Baseline weekly/recheck/current main `citations` (83), headings (8), labels (6)
  sequences remain unchanged; bibliography `c5bdc3f9…` unchanged.

### B2 Special tall-card / arbitrary-URL boxes — resolved

Current `scripts/survey_longform_generated_v2.py` replaces the unguarded
`\sbox` styling with measured `\vbox` registers (`SurveyMetaBox`, `PointsBox`,
`HeadBox`, `TailBox`, `BodyBox`, `WholeBox`) and one preamble
`\newcommand{\SurveyFlushNote}`. Height checks now cap tail, head and whole-card
boxes against `\textheight-4\baselineskip` and fall back to `\unvbox` breakable
flow; normal and small-tail branches are both guarded. URL handling adds
`\appto\UrlBreaks{...}` punctuation breaks (including `- ~ % $ ( ) [ ] < > | * "`),
keeps raw `% # _ $ ~ -` through `\url{}` catcodes, accepts single `^`, and refuses
only literal `^^` as the actual `url.sty` TeX hazard.

Verified evidence:

- Final normal V1 (`smoke-final-v1-20261226T1000Z`, module `e4e41418…`, input
  `28b3b802…`): PDF_ASSEMBLED, **65 pp**, PDF `6f22efc0…` (748,333 B), main
  `be39d518…` (251,038 B), bib `cc3917cb…` (unchanged), log `adb51914…`,
  0 overfull/underfull/missing/undefined/rerun, closure validated, data/REAL
  byte-identical, root unchanged, shared cache unchanged; all 4 steps rc 0.
- Independent pypdf: 1,301 links / 274 URI / 131 unique / 0 zero-size / 0 outside
  MediaBox; first TOC/outline target `section*.1` = page 2; all 1,110 checked
  source fields present; note field/order check 0 missing; headings (61), labels
  (10), citations (547), URLs (132) sequences exactly equal prior R3 baseline;
  main contains 130 technical notes, 6 `\newsavebox`, 1 macro definition, 130
  per-note box sets and 130 `\SurveyFlushNote` calls, 1 `\appto\UrlBreaks`.
- Actual input URLs: 262 occurrences / 131 unique, none contain `^` or `^^`;
  maximum length 113; 130 notes all 2 points; intended-input stress is therefore
  not hidden by the normal smoke.
- Earlier stress evidence `smoke-special-stress6-20261226T0930Z` (module
  `1f5ee7eb…`, same V1 page flow before macro refactor): 71 pp, 0 warnings,
  30-point note + 25 supporting rows/URLs, raw `% # _ ~ - $` present, 1,677
  links / 156 unique URI / 0 outside; preserved. New final stress attempt
  `smoke-final-stress-20261226T1030Z` was V3 module `4d5d8b6f…` (rejected), 65 pp
  with 2 overfull vbox (layout_finding_count=2) and 4 zero-rect URI annotations;
  preserved, not used for V1. V1 normal final bytes and unit test URL policy are
  clean.

### Non-blocking residuals retained

- `_chapter_guard_points` remains a heuristic (16.9 pt pitch; 40/49/10/38
  capacities; `[64,…]` placeholders), not TeX-measured; intended SP input passes
  all 9 headings/theme blocks on same page (max guard 418.5 pt < textheight
  742.6 pt).
- Weekly table-first package heading/deck `Needspace` orphan edge from first
  review is not changed by the whitespace-only follow-up; still a compiled
  general-input check to add/verify if table-first layouts are exercised.
- `^^` refusal narrows the prior URL validation domain (single `^` accepted;
  actual surfaces contain neither); exotic allowed characters/spaces remain
  subject to `url.sty`/xurl behavior and were not stress-tested beyond the
  preserved synthetic URLs.
- `style` `\AtBeginBibliography{\raggedright}` / xurl-after-biblatex bibliography
  formatting remains a shared visible change; legacy/non-current consumers were
  not run (out of scope).

## 3. Latest special-final / weekly-recheck assessment

- `special-final.md` final V1 selection: macro refactor + current page flow;
  modules/style/tests pins match current disk. V2/V3 variant jobs are preserved
  with their reported defects (V2 61 pp max gap 377.8; V3 60 pp max gap 197.0 and
  stress failure 2 overfull vbox); chosen V1 normal smoke clean at 65 pp. Author
  reports gap distribution (V1 max 180.5 pt at p15; mean/median 57.8/59.8;
  >150/120/100/80 counts 3/6/11/21; p23 9.5 and p47 7.7 formerly ~171/170). These
  are **geometry/visual dev measurements reported by the author, not a visual
  opinion or acceptance from this reviewer**; see §7.
- `weekly-recheck.md` correction is narrowly scoped, actually tested, and
  retains failed v1 assumption job and prior historical reports. Prior `weekly.md`
  remains superseded only for the whitespace correction.

## 4. Renewal NEW_TARGETS vs stale-proof test

`tests/test_reader_integration_renewal.py` is the only renewal-related delta;
production checks, seeds, receipts and proofs are unchanged. Static diff and
read-through confirm:

- Old-seed `REUSED_TARGETS` path checks historical trio is stale against current
  style/render output, builds a real proof on a fixture, and explicitly asserts
  `RenewalSourceError` code `REUSE_TARGET_MISMATCH` with the style-mismatch
  message.
- A **separate fresh fixture** creates `RENDER_TARGETS` basis refs to real
  manuscript/toolchain specs, renders current surface/trio with actual route
  renderers + current style into the new renewal namespace, builds a
  `NEW_TARGETS` proof, and asserts `CURRENT_PROOF_VALID` for both routes.
- Same positive proof refuses a tampered dependency closure row
  (`BASIS_CURRENT_TOOL_DRIFT`), refuses real on-disk renderer drift
  (`BASIS_CURRENT_TOOL_DRIFT`), restores exact bytes and re-verifies valid.
- `tests-final` runs 9/9 renewal tests OK on the current final six-delta snapshot
  (including the 4 `RenewalSeedFixtureTests`), closing the earlier historical
  `tests/README.md` 2 errors and the earlier `renewal.md` snapshot that predated
  final longform `e4e41418`.

## 5. Current tests and evidence verification

All preserved evidence was independently read/hashed; no project test/import or
TeX execution was performed by this reviewer.

- **Current full run** (`tests-final/tests-20261226T073448Z.*` + `pins.json`,
  external run observed and verified): **59 tests, 59 ok, 0 failures, 0 errors,
  0 skipped**, exit 0, 300.172 s (wall 301.302 s). Modules: weekly 14, longform
  15, scanner 10, renewal 9, live 11; all 50 loaded code/test modules under the
  fixture; no Git/PhaseS overrides; `-B`/`PYTHONDONTWRITEBYTECODE=1`; clean env.
  Snapshot `.rephase-1-editorial-runtime/reader-layout-regression-20261226T073448Z/candidate-work`
  independently compared: exactly equal to current candidate **excluding** the
  documented 4 roots/6 files (`sources/*/publication`, `sources/*/execution/reader-repair`),
  12,359 files / 270 dirs / 349,766,863 B; six actual pins all match current
  candidate; raw exit/meta/stderr/stdout/final pins hashes verified; no outside
  scripts/tests. This run supersedes historical `tests/README.md` 56 ok + 2
  errors (stale renewal triple) and optional R2 fixture failure, both preserved.
  `tests-final/README.md`/`pins.json` record postflight PASS.
- Weekly recheck pure/tests/TeX-space jobs verified against their pins and result
  hashes; prior baseline/v4/iter jobs and failed assumptions preserved.
- Special final normal V1 and preserved variants/stress jobs verified against
  pins; `special-final.md` pins match disk.
- Development smokes are still development-only (no State/writer/receipt/Gate/
  approval/Candidate/Release/publication authority); old R3 generated artifacts
  remain in the read-only baseline copy and cannot be replayed under changed
  bytes.

## 6. Source-consumer / replay compatibility

- Six delta affects only shared style, two renderers and three focused tests; G76
  closure membership/imports unchanged; `validate_generated_closure` passes in
  current smokes/tests; Longform heading parser sees unchanged heading syntax;
  added `\appto\UrlBreaks`, six box registers and `\SurveyFlushNote` preamble
  definitions are structural/no reader-visible text and passed current scanner/
  writer/live/fixture tests.
- Changing shared style and both renderers changes all deterministic output bytes
  and tool-epoch pins; old R3 receipts cannot replay. A new committed tool epoch
  with fresh source receipts/output slots and fresh exact-PDF semantic/visual
  review remains required before real source/Gate/State/Publication operations.
  This isolated development tool epoch does not itself perform or authorize
  those operations.

## 7. Verdict on isolated tool epoch and justified limits

**Verdict: `PASS_FOR_ISOLATED_TOOL_EPOCH`.** For the bounded isolated development
tool-epoch candidate (exact six-delta tree, current tests 59/59, intended-input
normal dev smokes clean, pins/raw/snapshots verified), there are no remaining
blocking code findings from the first review or this final recheck. The following
limits are explicit and justified, not silently waived:

1. **Visual opinion is separate and not given.** Independent visual R1 was on
   older `weekly-v4`/`special-iter6` PDFs and returned `CHANGES_REQUIRED` for SP
   residual whitespace; final V1 bytes (`smoke-final-v1-20261226T1000Z`) have not
   been independently visually reviewed/accepted. Author-reported gap metrics are
   recorded as dev evidence only; fresh exact-PDF visual review is required
   separately.
2. **Post-refactor V1 stress boundary is not freshly proven.** Stress6 was
   pre-macro-refactor (`1f5ee7eb`, same reported page flow); final stress attempt
   was rejected V3 (`4d5d8b6f`) with 2 overfull vbox at narrative multicols.
   Normal final V1 smoke and unit tests are clean, but a post-refactor V1 stress
   run was not performed (author limit: single final stress).
3. **URL edge policy.** Single `^` is accepted/unit-tested and raw `% # _ $ ~ -`
   compiled in earlier stress; literal `^^` is refused, narrowing the prior
   validation domain. Exotic long unbreakable runs/space-containing URLs remain
   limited by `url.sty`/xurl and were not exhaustively stress-tested.
4. **Development/isolated scope only.** No formal source output, receipt, tool
   commit, Gate, State, architecture/publication review, Candidate, Preview or
   Release; no Git operations were performed by this reviewer. Old R3 receipts/
   visuals cannot be reused.
5. **Reviewer boundaries.** Current tests-final is observed external preserved raw
   evidence bound to a verified snapshot (not executed by this reviewer due
   no-project-import/no-Git/no-TeX boundaries); PDF/link checks used read-only
   pypdf artifact reading; visual judgment intentionally excluded.
6. **Non-blocking residual edges** from §2 (heuristic chapter guard, Weekly
   table-first heading edge, legacy consumers) remain reasonable follow-up checks,
   not blockers to the isolated tool-epoch code acceptance.

Machine record: [`independent-code-final.json`](independent-code-final.json).
