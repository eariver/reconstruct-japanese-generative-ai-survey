# Independent narrow confirmation — W34 stage-validation report v2 only (GO_FOR_EXACT_W34_DRAFT_REPORT_V2)

Scope: independent NEW-source narrow fix confirmation only, no new broad cycle. Docs-only; no runtime validator/API/import/tests/Git writes/source/State/network/subagents/reconstruct Git. Read-only source/JSON.

Retains without edit:
- prior `independent-draft-stage-plan-review.md` / machine (`CHANGES_REQUIRED` narrow timestamp defect) as history
- current prep source scope (`stage-validation-preparation.md` + machine + `current-baseline-inventory.json`, source777/old776, States/Gates)

Read for v2:
- `parent_stage_validation_w34_v2.py` 37828B `6ecddd3ff7f01cb418eaf01bb62dd3893deb2c6fec717f30d650ec093433ac05`
- `plan-W34-stage-validation-v2.json` 16429B `e8d687afd9f58f17c4ec59d1e7922c82b105c7111a62615fc082ed6639c53ea3`
- `data-preflight-W34-stage-validation-03/` DATA PASS (authoritative for v2), `data-preflight-W34-stage-validation-02/` intermediate history, `data-preflight-W34-stage-validation-01/` + old `parent_stage_validation_w34.py` 36738B `366a534a…` + old `plan-W34-stage-validation.json` 16355B `45a5dbc4…` preserved
- actual 4daf `survey_stage_validation_v2.py:2071-2098,2091,2051/1955` + guard `run_supervised`/`utc_now` read-only (prior review pins retained)

## Mechanical pins (computed, not hand-transcribed; all 64hex valid)

- `parent_stage_validation_w34_v2.py`: 37828B, sha256 `6ecddd3ff7f01cb418eaf01bb62dd3893deb2c6fec717f30d650ec093433ac05` == plan `parent_sha256`/`parent_bytes`.
- `plan-W34-stage-validation-v2.json`: 16429B, sha256 `e8d687afd9f58f17c4ec59d1e7922c82b105c7111a62615fc082ed6639c53ea3` == DATA03 `plan-sha256.txt`.
- Old preserved: parent v1 36738B `366a534a…`, plan v1 16355B `45a5dbc4…`; DATA01 summary PASS; DATA02 summary PASS but `plan-sha256.txt` `37bc4e00…` != current v2 `e8d687af…` → intermediate history, superseded by DATA03.
- No `recorded_at` key in v2 plan; only `recorded_at_example:2026-12-14T14:39:17Z` (format only) + `recorded_at_policy:RUNTIME_CAPTURED_AT_LAUNCH`.

## Narrow fix verified

- Actual timestamp captured ONCE before REAL Popen: v2 parent `412 launch_utc=utc_dashed()` → `416 argv=[… --recorded-at launch_utc]` → `420 real-argv.json` + `421 real-UTC.txt` + `422 real-UTC-captured.txt` saved before `423 guard.run_supervised(...)` (1200s/5s/new_session). `56-57 utc_dashed()` is ISO seconds `Z`, matching validator `parse_instant`/`iso_utc` serializer shape (`survey_stage_validation_v2:2091,2051/1955`).
- Plan example NEVER sent as actual: v2 parent requires `recorded_at_policy==RUNTIME_CAPTURED_AT_LAUNCH` (`85-87`), requires plan keys `recorded_at_policy`+`recorded_at_example` (`75`), never reads `plan[recorded_at]`; required-key list contains no `recorded_at`.
- Postcheck uses actual saved value: `_postcheck(...,launch_utc)` (`428,551`); loads `real-argv.json` + `real-UTC-captured.txt` (`632-636`), extracts saved `--recorded-at` (`637-641`), requires `saved_recorded==launch_utc` and `saved_utc==launch_utc` (`642-643`), then requires `report.recorded_at==launch_utc` (`644-645`) with explicit `not plan prepared time` message. Core `parse_instant` validity is enforced inside the normal validator child; equality to the single captured instant keeps serializer consistency.
- DATA mode SAME preflight, no time/child/marker consumption: DATA branch (`165-199`) checks `real_raw_root` absent + `data_raw_root` absent (`172-177`), runs only `parent_preflight`, writes `summary.json` + `UTC-end.txt`, returns before any `launch_utc`/child (`launch_utc` exists only in `_run_child_and_postcheck`). REAL branch requires `raw-stage-validation-W34-real-v2` absent before mkdir (`200-206`); verified absent (`ls` no such file). DATA03 `summary.json`: `DATA-PREFLIGHT` head `4daf…` physical 12348 `reports_absent/states_approved/source_retention_ok/real_raw_absent:true`; `mode.txt` `DATA-PREFLIGHT-SAME-PREFLIGHT-NO-CHILD`; `plan-path.txt` points to v2 plan.

## Invariants unchanged from prior review

- Plan diff v1→v2 is routing-only: `recorded_at`→`recorded_at_example`+`recorded_at_policy`, `data_raw_root` 01→03, `real_raw_root`→`-v2`, `parent_*`→v2 bytes/path/sha, `status`→`...V2_PENDING_INDEPENDENT_NARROW_GO_NO_CHILD_YET`, `version`→`...-v2`. All retained identical: approval 004269/reviewed 2454/snapshot 4daf parent 004269 tree 8166 12357/4158/45, repo/bare paths, guard 19030 `141f0093…`, source777 195378 `873b84aa…` / old776 188236 `2d340788…` + `old776_manifest_sha256` link, gitonly 12008 `e97f2b83…`, both inputs R2 `41c1dd94…`/R3 `4ffea597…`, 13 W34 + 21 SP outputs SHA/bytes/mode, States W34 5084 `e3fe8037…` + SP 5227 `12f404a7…` ARCH_ESTAB/approved/drafting-synthesis/history6, 8 Gates + memo `be9672a2…`, `artifact_map` 12 (5 PIDs + synthesis pair), `expected_package_ids` 5, `allowed_new_outputs` 1, `pre/post` 12348/12349, `timeout` 1200.
- Guard-before-import, scrubbed env, isolated read-only git, tree/batch, State/Gate/memo/34-output pins, refs/config same, only own fresh report + needed parent dirs allowed — byte-identical logic to v1 except timestamp plumbing.
- Report shape still exact 12 fields, `ARCHITECTURE_ESTABLISHED→DRAFT_COMPLETE`, `CORE_STAGE_CONTRACT/PASS`, issue `2026-W34`, HEAD 4daf, 12 artifact names/paths/live-SHA, SP report must stay absent post W34 (`659-661`).
- Both fresh reports + both canonical checkpoints absent pre; pre 12348, post 12349; 13+21 existing generated 34 present; no Draft checkpoint. W34 content semantic input remains prior READY reviews (truthful later use only, not report input). SP template still pending after actual W34 carry (out of scope for this W34-v2 GO).

## Verdict

**GO_FOR_EXACT_W34_DRAFT_REPORT_V2** — execute only `parent_stage_validation_w34_v2.py` + `plan-W34-stage-validation-v2.json` (DATA03 baseline) under Root dispatch. No SP child, no advance, no edits. Root dispatches actual report next; SP template after actual W34 carry binding.

Tool: `read` + read-only `sha256sum`/`python3 -c hashlib/json` for pins; `write` new v2 files only; no `apply_patch`, no project import, no repairs.
