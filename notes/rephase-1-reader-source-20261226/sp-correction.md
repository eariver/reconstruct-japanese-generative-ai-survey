# SP R2 reader correction packet (R3 authored input)

**Status: `AUTHORED_R3_PACKET_PENDING_INDEPENDENT_REVIEW`.** Editorial data packet only; not a review PASS, approval, State/Evidence change, or publication execution. Full paths, exact before/after strings and supporting evidence are in `sp-correction-machine.json`.

## Pins

| item | bytes | SHA256 |
| --- | ---: | --- |
| source `notes/rephase-1-reader-integration-20261222/longform-input-r2.json` | 223,592 | `0947cf7ede5b067d9e74e1ad54e3e6b819564ed26b1041862451f48b54f95af8` |
| packet `notes/rephase-1-reader-source-20261226/longform-input-r3.json` | 224,133 | `647c6e6125269a47e503d9397235188cb529b626274217b7f91a87ad176899aa` |
| baseline surface `.rephase-1-editorial-runtime/reader-corrected-20261225T125512Z/candidate-work/sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json` | 256,255 | `a475848ba0828a1d2398ed03889148390891b52a3fd7783e2415cbfb2be0b3b0` |
| **expected corrected surface** (exact 22-leaf replacement from baseline, canonical `core.json_bytes` equivalent: `json.dumps(obj, ensure_ascii=False, indent=2) + "\n"`, UTF-8; not written) | 256,796 | `28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411` |
| D151 local PDF `.../external/evidence-supplement/raw/sp17-overthinking-v1.pdf` | 531,162 | `c4254e531f3ab61bc5979357f6d8f0988f5c413f8d96f8d906ababb2c7e7ad3d` |
| accepted revision input `.../research/v2/acceptance-revision-inputs/sp-repaired-20261112-r2.json` | 389,945 | `1587dbb7930ffcb0aef4c3aa62fa0ee3b8b91463b1366233a58a711785955c7c` |

## Corrections (22 leaf changes across 7 findings; only author-editable Japanese prose)

- **SP-R2-F01 (blocking):** `packages[3].narrative_sections[2].paragraphs[1].text` — removed `次章`; named the actual destination heading `「2026年型フラッグシップの配置と来歴」`.
- **SP-R2-F02 (blocking):** `packages[5].narrative_sections[0].paragraphs[2].text` — replaced `前章・次章` with the actual destination headings `「低精度の型と学習目的」「系列混合と2026年の旗艦」「2026年型フラッグシップの配置と来歴」`.
- **SP-R2-F03/F04 (blocking):** `packages[4].technical_notes[3].technical_points[0]` and `packages[4].narrative_sections[1].paragraphs[3].text` — named `反転比（正解から誤答への変更回数÷誤答から正解への変更回数）` for both 95% confidence interval passages. Confirmed against D151 local PDF Table 3 (`Bootstrap confidence intervals for flip ratios`; ratio of negative to positive answer flips) and accepted D151 claim (`VERIFIED`/`MATERIAL`; CIs above/straddling 1.0). **No point estimates included.**
- **SP-R2-F05 (warning):** `packages[8].narrative_sections[0].paragraphs[2].text` and `packages[8].technical_notes[4].technical_points[0]` — changed `4方面の改良として` to partial-enumeration `4方面の改良のうち`; no fourth aspect invented. No `4方面` occurrence exists in `theme_at_a_glance[0].text`.
- **SP-R2-F06 (warning, 11 changes):** p2 synthesis + claim boundary and note limitations EFF-D005/D139, D112, D061/D062, D032, D093/D094/D098 — replaced unseen-catalogue meta wording (`書誌側の正規URL…修正を保留`) with reader-facing residual-limitation phrasing; D032 preserves its top-page-only detail.
- **SP-R2-F07 (warning, 5 changes):** `滑走` → `スライディングウィンドウ`; `流れ作業の生成` → `ストリーミング生成` (narrative + EFF-D110 note); `処理系の振り分け`/`処理系` → `ディスパッチャ（実行系の割り当て）` (EFF-D106 note + matching narrative).
- **Not edited:** SP-R2-F08 (INFO, shared template strapline/English labels) and SP-R2-F09 (INFO, deliberate bibliography metadata notes). Non-reader `runner`/`review_reference` preserved.

## Checks and limits

- Exact `r2 -> r3` diff = 22 leaf paths; baseline surface -> expected surface diff = the same 22 mapped paths, no other differences. All old wording tokens checked zero after correction; both D151 passages contain the ratio definition and no point estimates.
- Schema/consumer checked read-only: actual consumer `scripts/survey_longform_derivation_v2.py::build_longform_reader_input:1151` / `validate_longform_reader_input:1745`, canonical serializer `scripts/survey_production_v2.py::json_bytes:146`, surface schema `schemas/longform-reader-input-v2.schema.json`. Authored envelope/optional-key sets verified; no schema change, no new fields.
- No project imports/real writer, runtime or State edits, Git commands, network, or subagents. `apply_patch` was unavailable; one scratch script under `/tmp/opencode` was written with the file tool and run with `python3 -B` (initial self-check predicate bug disclosed in machine; corrected rerun completed). Corrected bytes require fresh independent review and separate writer authority.
