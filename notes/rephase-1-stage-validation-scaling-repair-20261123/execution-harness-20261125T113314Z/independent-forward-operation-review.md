# Independent forward-operation review — SP Selection advance preparation ONLY (no execute)

Reviewer: fresh independent forward-operation reviewer, not author/operator/root.
Scope: read-only. No execution/Git/project imports/tests/network/source-State writes/subagents.
Stdlib hash/AST/JSON read only via read/grep + `python3 -c hashlib/json/ast/pathlib` (no project import, no child, no Git write, no State mutation).
No Human approval, no new Selection/Architecture PASS, no R4/audit/adoption/savings claim. No Sol/Astra attribution.

Read:

- `../astra-repair-resolution.md` §16 FULL (both reports received, forward preparation authorized, no execute yet)
- `operation-harness-v5.py` 158218B `85545194c725ba100e735adb56590131ca147246b823f8df20c20ef02a37da0f`
- `exec-plans/advance-plans/SP-ADVANCE-20261127T143000Z.json` 221826B `73a3b4a631bef8c8993ea7645261076e2d7c739d93a9ad5546e253517d78dbea`, `authorized_for_real_execution:false`, `plan_kind:EXECUTE`
- `build-sp-advance-plan-v5.py` (stdlib-only plan builder, verified read-only)
- `exec-plans/build-review-inputs-v16.py` (two exclusive review-input writes, verified)
- `raw-selftests-v4/selftest-20261127T143749Z/SELFTEST-SUMMARY.json` `all_ok:true`, 8/8 T1–T8, script `85545194…`/158218, `no_auth:true`, `no_real_project_attempt:true`
- `preflight-raw/SP-stage-scaling-selection-advance-r1/{RESULT,mandatory-gate,harness-meta,plan-copy}.json` ADVANCE-RO-preflight `GO`
- `preflight-markers/SP-stage-scaling-selection-advance-r1.advance-preflight.json` (separate preflight marker, no execution marker consumed)
- `markers/` 2 report markers only (`SP-stage-scaling-selection-r1`, `W34-stage-scaling-selection-r1`), advance execution 0
- Real copy `.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work` (read-only observed):
  SP-review 6186 `18c7e7d82caed5eb106ae66f66ab84a88c2385b034176ee3dfe056c3a6257d8b`
  W34-review 5625 `5294b12ebbe9cedbe5f7547a7c8ef60e03495f22107d1ee1537b7b577849128a`
  SP-report 1704 `09f843b53e04e1c6eb9a0ed7ac7c4a09f932bddd1bf46988c67cc187c4d65edf`
  W34-report 1639 `63397a98bdf1febaab471bef1212c109e606778ed9b91a577b4b06d171649da3`
  SP-State 4266 `38a6341107a401128d32537cda101321b42b5ec9088d07baba43b2adc4014bde`
  W34-State 4162 `a8586351b096fda65793dfc20604fae9404f9e9ea06e164c3b9f9c72b576e47d`

## Verdict

**GO_FOR_EXACT_SELECTION_ADVANCE_PREPARATION**

Meaning: v5 harness + SP bound advance plan + read-only advance preflight GO + two genuine review inputs are confirmed for preparation ONLY. No project execution authorized by this review. Later root must bind actual EXECUTE artifact hashes then dispatch exactly one SP `advance-stage` with exclusive execution marker; prior preflight is never reusable authority.

No blockers. If any pre-execute recheck mismatches, STOP (no retry/cleanup/rollback).

## Actual source/material bindings (factual, for root EXECUTE preparation)

- Source: `expected_head deaa75b0e10189334eb30583b5fcc3878ff3b701`, `expected_parent e59fa9bc5f323a640fd922412de7757e60eb5944`, `expected_tree 7aa6859c75655495f406f6fb345151ae840b8295`, `intended_total 776`, `source_full776 776` unique 64-hex sha/bytes/git-mode/physical-mode, `expected_diff_name_only [scripts/survey_stage_validation_v2.py, tests/test_stage_validation_scaling_v2.py]`, `stage_git_blob 2ecf8271f64e59cddf1b0e818e9caf75b8544079`, `test_git_blob cd6dec38aaeeced61bcbd62f58fabf2b6ebbcc4f`, `source_manifest_sha256 b0cc3104a34abdefc7317634e32699cc525da37b0b8111b23d10ce26ae036289`.
- Real repo toplevel `.../stage-validation-scaling-real-20261125T120751Z/candidate-work`, verified separate from reconstruct repo (preflight GO `actual_head/tree/parent/toplevel`, `full776_working_ok 776`, `full776_committed_ok 776`).
- Material `preserved_exact 34` = base31 minus mutable SP-State + 2 new reports + 2 review inputs (all full 64-hex, observed actual now, no prefix/TBD). `mutable_before_one_State 1` = SP-State `38a634…/4266` exact before. `absent_targets 6` = 2 guards + SP `EVIDENCE_REVIEWED.json` new + 3 other forward CPs (`W34 EVIDENCE/SELECTION`, `SP SELECTION`), all absent pre verified. No `sized_prefix`, no `must_be_absent`, no hardcoded 31-only.
- Both States still `EVIDENCE_REVIEWED` (SP 4266, W34 4162 observed). Both normal reports `PASS` (SP 1704, W34 1639, `implementation_commit_sha deaa`, 12-field `CORE_STAGE_CONTRACT`). No checkpoint/advance yet (6 absent GO).
- New canonical checkpoint for SP advance: `.../sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json` (FROM-state file, correct; NOT `SELECTION_COMPLETE.json` which is future Architecture advance output).

## v5 changed advance code — actual, not claims

Compared `operation-harness-v4.py` vs `operation-harness-v5.py` by read/AST:

- v4 `check_advance_post` used wrong top-level `lifecycle`, `allowed_changed {…, lifecycle, …}`, history `{timestamp,head}`, loose machine/provenance, and `do_real_step` never called it (dead code, report-only path only). Confirmed by grep/read of v4 `do_real_step` (no `check_advance_post(` call) and v4 field strings.
- v5 corrects to actual field `lifecycle_state`, `allowed_changed {machine_checkpoints, checkpoint_provenance, lifecycle_state, history, next_action, terminal_reason}`, exact Selection bindings: `lifecycle_state EVIDENCE_REVIEWED→SELECTION_COMPLETE`, `machine_checkpoints.selection pending→passed` only, `checkpoint_provenance.selection null→{path repo-relative EVIDENCE_REVIEWED.json, sha256 ACTUAL new CP sha}`, `history` exact prefix + one `{from EVIDENCE_REVIEWED, to SELECTION_COMPLETE, recorded_at==new CP recorded_at, repository_commit_sha==expected_head deaa}`, `next_action stage:architecture`, `terminal_reason null`, no other top-level changes, no Human flags, new CP basename must be `EVIDENCE_REVIEWED.json` (Selection) / `SELECTION_COMPLETE.json` (Architecture only), provenance path must be ABS-under-repo then repo-relative, ACTUAL observed sha (never fabricated future State hash).
- v5 `do_real_step` advance branch CALLS `check_advance_post(cwd, mutable_abs, mutable_abs, expected_new_checkpoint, op_kind, expected_head)` only when child `exit 0` + preserved/absent hold; otherwise preserves partial and STOPs. Verified lines 1543–1562. No second CORE semantic validator: inspector is structural diff + ref-hash observation only; all semantic checks remain in project `survey_agent_control_v2` child.
- Timer/ownership/marker mechanics unchanged from v3 verified authority: `REAL_DEADLINE_S 1200`, `start_new_session=True`, owned-PGID-only TERM grace 5s then KILL, `wait/reap`, distinct `timeout/child-code/wrapper` (never 124), `O_EXCL` marker BEFORE gate, unique raw dir, `shell=False`, scrubbed env (`GIT_NO_LAZY_FETCH=1`, `NOSYSTEM/GLOBAL=/dev/null`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH==cwd`), read-only Git allowlist, no auto W34/Architecture.
- v5 selftest mocks with `lifecycle` (T7) are scratch DATA only for plan-admission (which does not call postcheck); T8 postcheck mocks correctly use `lifecycle_state` + `EVIDENCE_REVIEWED.json` basename. No project PASS invented. T3/T6 remain genuine owned stdlib children with separate provenance (T3 `timeout-term/-15` wall ~2s group TERM, T6 `timeout-kill/-9` wall ~7s KILL, `kill_sent_utc` set, `pgid==pid`, reaped). T7/T8 DATA-only (synthetic State/CP in scratch, real FULL776 manifest for pins, no project imports/Git/child, no Fake CORE PASS). `143749Z` 8/8 `all_ok:true`.

## SP advance plan — exact normal agent CLI, no overrides

- `allowed_ops [normalSelectionAdvance]` only, `op_kind normalSelectionAdvance`, `op_id SP-stage-scaling-selection-advance-r1`, `stage SP`, `step SP-ADVANCE`, `cwd` ABS real copy, `deadline_s 1200`, `grace_s 5.0`.
- `argv [sys.executable, -m, scripts.survey_agent_control_v2, --repo-root ABS, advance-stage, --state REL, --artifact x2, --reviews REL, --summary meaningful]`:
  global `--repo-root` before literal `advance-stage` (correct order), `--state sources/SP-efficient-llm-2026/production-state.json` REL, `--artifact candidate-matrix=…/candidate-matrix-v2.json` + `candidate-selection=…/candidate-selection-v2.json` (exactly 2), `--reviews …/stage-reviews/stage-validation-scaling-selection-r1.json` REL nonempty, `--summary 'Selection SP-efficient-llm-2026 EVIDENCE_REVIEWED→SELECTION_COMPLETE: 130 selected, 9 packages, bounded R2 review, normal CORE report 09f843…'` (meaningful actual stage, not just path). No `--implementation-sha/--impl`, no `--output` (advance writes State/checkpoint, not report), no `--recorded-at/--config`, no `approve/exception/Draft/Release`.
- `expected_new_checkpoint` ABS SP `checkpoints/EVIDENCE_REVIEWED.json` (correct canonical FROM-state). No `expected_report` in advance step (correct). `harness_sha256 85545194…` matches actual v5 bytes, `source_manifest_sha256 b0cc3104…` matches FULL776 manifest. `authorized_for_real_execution false` (preparation ONLY, execute must fail closed now). No TBD/`FUTURE_PIN`/`PENDING` (bound SP, no template).

## Two review inputs — genuine bounded reuse, not new approval

- Both files `{"reviews": [DETERMINISTIC, AGENT_EDITORIAL]}` only, no top-level `status` in input rows (verified `status in row == False` for both rows both issues).
- Row0 `DETERMINISTIC CORE_STAGE_CONTRACT`, `executor scripts.survey_stage_validation_v2@deaa…`, `evidence {report 12 fields (status PASS bound), report_sha256/bytes/path}`, `result_path` correct repo-local new report (`SP …/stage-validation/stage-validation-scaling-selection-r1.json`, `W34 …`). `result_path == evidence.report_path`, `report_sha/bytes` match actual reports (SP 09f…/1704, W34 63397…/1639), `implementation_commit_sha deaa`, `from EVIDENCE_REVIEWED to SELECTION_COMPLETE`.
- Row1 `AGENT_EDITORIAL`, no `result_path` (correct, agent row), `executor` file-literal reviewer scope (SP `fresh-independent-substantive-reviewer-not-author-operator-root`, W34 `fresh-independent-substantive-W34-no-prior-author-operator-root`) — matches actual R2 reviewer identity scope, not verbatim personal names, no false Sol/Astra/Human/model claim. Serving model unknown, no fabrication.
- Evidence text DATA only: cites R2 md+machine+dossier full SHA64/bytes (SP `83103d4c…/18822`, `107095b6…/10030`, `01b8a966…/11419`; W34 `2241088d…/19512`, `e8e1537d…/6630`, `b692256a…/5751`), corrigendum `f591→d591` qualified (`3231a0c280287411513bba359f4d3d2b6703d591`, parent `ae0dd1ee…`, tree `ff01b73…`, no global drift claim), current `deaa` inherited `eariver` identity per root §10 disclosed NOT Human approval/commit, scope limits retained (W34 14 tasks / 4-paper spans / 770 total-50-shown-720-overflow, not full corpus; SP 65 total-50-shown-15-overflow / D142 `NOT_ACQUIRED-UNINSPECTED-UNKNOWN` / D165/D032 narrow / limits, whole `NOT_READY/DM021+022OPEN/audit unstarted`). Inputs/current14 hash same as R2 verified pins + entry-binding full rows, all match current copy. No invented new PASS, no Human approval, no `status` field.
- Authorized scope §16: exactly 2 new real files (`stage-reviews/…selection-r1.json` SP+W34), exclusive `O_EXCL` creation via `build-review-inputs-v16.py`, verified serialized bytes/hash after write, source 776 + 14 outputs + States/Profiles/CPs/completions/old SP preserved post-write. No source edits, no other real writes.

## Preflight / markers / failure semantics

- ADVANCE-RO-preflight `GO` (`SP-stage-scaling-selection-advance-r1`, `VERDICT GO`, `preserved_exact_ok 34`, `mutable_before_ok SP-State`, `absent_ok 6`, `actual_head deaa/parent e59/tree 7aa`, `full776 776/776`, `toplevel==repo`). Separate `preflight-markers/*.advance-preflight.json` + `preflight-raw/…` (never consumes execution `markers/raw`). `authFalse` preflight spawned no child/project import (preflight-only code path, no `Popen`, verified by read).
- `markers/` 2 report markers only, advance execution 0 — no repeat IDs, no logdir reuse, no auto W34/Architecture. Future execute must acquire exclusive execution marker BEFORE gate; prior preflight never reusable (code enforces `do_real_step` gate repeat after `O_EXCL`).
- Wrong stages/commands/TBD correctly fail closed: `allowed_ops` gate, `ALLOWED_FORWARD_OPS` (`normalSelectionAdvance/normalArchitectureReport/normalArchitectureAdvance` only), `contains_tbd_placeholder` (TBD/`FUTURE_PIN`), 64-hex enforcement (PENDING/template fails as non-execute), `advance-stage` literal order, artifact counts (2 Selection / 3 Architecture), fresh `…architecture-r1.json` for report, `SELECTION_COMPLETE.json` forbidden for Selection advance.
- Post: only new SP `EVIDENCE_REVIEWED.json` checkpoint + SP State allowed to change with 6 narrow top-level diffs above; all other fields/materials/source must remain identical, Human flags forbidden. Failed partial checkpoint/State JSON preserves bytes/hash error STOP, no rollback/cleanup/retry (code `preserve … no rollback` paths verified).
- No compiled cache cleanup performed by reviewer; worker-reported `py_compile` during v4 preparation not observed here (no execution), recorded as limit not evidence.

## Conditions for root (exact EXECUTE preparation then one SP dispatch)

1. Root re-verifies actual `operation-harness-v5.py 158218 85545194…`, `SP-ADVANCE-… 221826 73a3b4a…`, review inputs (SP 6186 18c7…, W34 5625 5294…), reports (SP 09f…/1704, W34 63397…/1639), States (SP 38a634…/4266 EVIDENCE, W34 a858…/4162 EVIDENCE), source `deaa/e59/7aa` + FULL776 `b0cc3104…` before binding EXECUTE hashes.
2. Root prepares immutable EXECUTE artifact (same pins, `authorized true`, exclusive execution `markers/raw`, no source/harness/plan edits, no W34 auto-dispatch) and binds its actual hash in dispatch.
3. Authorize exactly one `python3 operation-harness-v5.py --plan <SP-EXECUTE> --step-id SP-ADVANCE` with outer buffer >1300s (child 1200s + grace/logging). On any plan/preflight/import/child-timeout/postcheck failure STOP with marker/raw intact, return to root (no local retry, no fresh logdir, no W34/Architecture auto).

Whole `NOT_READY/DM021+022OPEN/audit unstarted/quality-adoption-savings OPEN`. No ordinary Commit/Push/Human readback.

## Correction §18 — retract prior r1 schema GO, R2 DATA-only verification (appended, prior history preserved)

Prior `GO_FOR_EXACT_SELECTION_ADVANCE_PREPARATION` is preserved below as history but its schema claim for r1 review-input shape was wrong and is explicitly retracted for r1.

Miss: r1 row0 actual `evidence` is OBJECT (`{report:{...12 fields}, report_sha256/bytes/path}`) while actual current agent `survey_agent_control_v2.py d801feb679c99d2ed8e52b83ed5aca5253ad695ea69eef90feb2e6727dacfe88` `_load_reviews` lines 2182–2224 requires non-empty STRING for `executor`/`evidence` (`if not isinstance(executor,str)... or not isinstance(evidence_text,str)...: raise AgentControlError(f"reviews[{index}] executor/evidence required")`), allowed keys exactly `{check_id,kind,executor,evidence,result_path}` (5 keys), DETERMINISTIC requires `result_path`, AGENT must not claim `result_path`. Real r1 advance `exit2` after 31.69s, `stderr 38B 1c4e9de699ae6e19ea7bead7abb3a247c1ff81f6f3dbda34a36dca778ee50588` text `reviews[0] executor/evidence required`, `wrapper_final child-nonzero`, no checkpoint/State writes, `preserved_ok true/absent_ok true`, marker/raw preserved, no rollback/retry. Root §18 correctly diagnoses writer + independent preparation miss, not a source-validator defect; no `_load_reviews` weakening. This correction does not require a whole-project test rerun for the DATA-only shape fix.

R2 exclusive files (actual new real, §18 authorized 2 writes, r1 kept):
- SP `stage-validation-scaling-selection-r2.json 4839B d774e71bd624949fd16cb9d7ba9af40a557ac4cc768a3be6e3d504b50741fd2e`
- W34 `stage-validation-scaling-selection-r2.json 4291B 5ae5a1777434c64bcede6fcd24d7bbb1eabb65a4b123752cd7e572e1ecfb0357`

Verified read-only (stdlib hash/diff/JSON, no project imports/Git/runtime/network/source-State writes/subagents):
- Both r2 `{"reviews":[DETERMINISTIC,AGENT_EDITORIAL]}` only; allowed 5-key contract, nonempty STRING typed ALL rows (`evidence` str 947/3309 SP, 882/2847 W34; `executor` str nonempty), no caller `status` key, agent row no `result_path`, deterministic row `result_path` correct repo-local r1 report.
- Row0 is truthful TEXT only, not rewritten report bytes: SP text binds `path .../SP.../stage-validation-scaling-selection-r1.json sha256 09f843b53e04e1c6eb9a0ed7ac7c4a09f932bddd1bf46988c67cc187c4d65edf bytes 1704 from EVIDENCE_REVIEWED to SELECTION_COMPLETE implementation deaa75b0e10189334eb30583b5fcc3878ff3b701 recorded 2026-11-25T17:42:25Z` + actual production-state `38a634...`, production-profile `aff05fd5...`, matrix `2f62e2a8...`, selection `4e6884d6...`; W34 text binds `63397a98.../1639 ...17:49:00Z` + `a8586351...`, `2a8c3089...`, `f4469c85...`, `f3a5000f...`. Copied report root semantic metadata unchanged vs actual r1 reports (12-field PASS reports intact, `implementation deaa`, from/to, recorded, refs). Full field diff `r1-to-r2-diff-SP/W34-20261130T000000Z.txt` shows only row0 object→text + AGENT filename hyphen fixes (`spsubstantive→sp-substantive`, `sparchitecture→sp-architecture`, `w34substantive→w34-substantive`, `w34architecture→w34-architecture`), existing actual R2 hashes/bytes unchanged, no new review approval, no `status` invention.
- Parser precheck `preflight-raw/parser-r2-20261130T000000Z/{parser-stdout,parser-stderr}.txt` is the root-authorized read-only `_load_reviews` call only (module `.../stage-validation-scaling-real-.../candidate-work/scripts/survey_agent_control_v2.py`, `PYTHONDONTWRITEBYTECODE=1`, pre/post inventory identical, `exit0`): both r2 normalize to 2 rows, `evidence_type str`, `result_ref {path,sha256}` exact actual reports (`09f843...`, `63397...`), `result_ref null` for AGENT rows, loader-generated `status PASS` is normalization NOT stage PASS/semantic review. Source/State/reports unmodified (inventory `d801`, both reports, both States `38a634.../4266`, `a858.../4162` identical pre/post).
- Plan `exec-plans/advance-plans/SP-ADVANCE-R2-20261130T000000Z.json 222673B 67363dda53f59b27c613356824ad4372c6413be278d90a10f026a1fea7e6a587`, `plan_kind EXECUTE`, `authorized_for_real_execution false`, harness `85545194...` same v5, `source_manifest b0cc3104...` same, source `deaa/e59/7aa 776` same, mutable SP before `38a634.../4266` same, `preserved_exact 36` = old 34 KEPT (both r1 reviews `18c7e7d8.../6186`, `5294b12e.../5625` plus reports/States) + 2 new r2, `absent_targets 6` same (guards 2 + SP `EVIDENCE_REVIEWED` new + 3 forward), `expected_new_checkpoint .../SP/.../checkpoints/EVIDENCE_REVIEWED.json` correct FROM-state, `argv --reviews .../stage-validation-scaling-selection-r2.json`, `opID SP-stage-scaling-selection-advance-r2`, `step SP-ADVANCE-R2`. Changed-only expected fields (IDs/reviews/pins/notes); no source/harness/deadline/argv-shape weakening.
- Full RO preflight `preflight-raw/SP-stage-scaling-selection-advance-r2/RESULT.json GO` (`preserved_exact_ok 36`, `mutable_before_ok SP-State`, `absent_ok 6`, `actual_head deaa/parent e59/tree 7aa`, `full776 776/776`, `toplevel==repo`), separate preflight marker, no child, no r2 execution marker consumed (`markers/` still only r1 advance + 2 reports). Failed r1 raw inspected, no retry/rollback, checkpoint still absent, States still EVIDENCE.

Reviewer attribution: same fresh independent forward-operation reviewer, not author/operator/root; no Sol/Human/model fabrication; no fake fresh semantic PASS (R2 reuse of actual R2 md+machine+dossier with corrigendum/scope limits retained).

## R2 verdict

**GO_FOR_EXACT_R2_SELECTION_ADVANCE**

Meaning: r2 DATA correction + loader acceptance + r2 plan + RO preflight GO verified for preparation ONLY. No execution authorized by this review. Root must issue a new separate dispatch for `SP-stage-scaling-selection-advance-r2` (new exclusive execution marker, prior preflight never reusable, no actor auto-execute, no W34/Architecture).

## Correction §§20-21 — retract v5 postcheck completeness claim, v6 temporal before-image fix (appended, all prior history preserved)

Prior `GO_FOR_EXACT_SELECTION_ADVANCE_PREPARATION` and `GO_FOR_EXACT_R2_SELECTION_ADVANCE` are preserved above as history. Their v5 postcheck completeness claim is explicitly retracted in one respect and annotated here.

Miss: v5 `do_real_step`/`check_advance_post` read the same live mutable State path after the child as both before and after. Gate verified `mutable_before 38a634.../4266` pre-child, but no exact before bytes were saved in the raw dir; post-diff therefore compared after-vs-after. My prior review verified field names (`lifecycle_state` fix) and that `check_advance_post` is CALLED, but missed the temporal before-image dataflow. Real SP r2 proves it: child `exit 0` in 105.2s, canonical CP `636e2c6c10e400fa4d26895c66b02bcefa174d91b24dc85ad7c898e73cf178c5/6680`, actual State `db0eb0f1992bf3559ff7b626f8ea3e918679e54e449687abf14ea6956d24f2aa/4655` SELECTION_COMPLETE with exact authorized delta, yet wrapper `advance-post-failed: SelectionAdvance lifecycle_state must be EVIDENCE_REVIEWED→SELECTION_COMPLETE, got SELECTION_COMPLETE→SELECTION_COMPLETE`. This matches the independent `independent-sp-selection-advance-resolution.md` (`NORMAL_SELECTION_ADVANCED_WITH_OBSERVER_DEFECT`, read as separate actual assessment, not source certification). No rerun/rollback of SP is authorized or needed; both results are preserved.

v6 verified read-only (stdlib hash/AST/JSON/diff, no runtime/project imports/Git/network/source-State writes/subagents):
- `operation-harness-v6.py 171570B 92b80a974ee55668e3dfa914bdc304856a5217f70d53f96b4939debdae1201f3`, `HARNESS_VERSION ...harness-v6`. Targeted `v5-to-v6-diff-20261130T000000Z.txt 357 lines`: new helper `capture_mutable_before_state` + advance-execute capture/pin/recheck + `check_advance_post` snapshot signature + T8 call-site binding update + new T9 only. Existing timer/process-group/marker/env/Git-gate counts unchanged (`REAL_DEADLINE_S 1200` 1/1, `start_new_session` 4/4, `O_EXCL` 9/9, `shell=False` 2/2). v5 `158218B 85545194...` frozen preserved, no source artifact change.
- Actual call ordering in `do_real_step` (verified by read): exclusive execution marker → mandatory source/material gate → `capture_mutable_before_state(live mutable, expected SHA/size)` → `exclusive_write_bytes(raw_dir/mutable-before-state.json)` → `gate_obs[mutable_before_capture]=pin` → `raw_write(mandatory-gate.json)` (capture pin persisted) → fresh-pin recheck (live bytes must still equal snapshot bytes, else `before-changed-after-capture` STOP with marker consumed, no retry) → `Popen` child → post-inventory → `check_advance_post(cwd, before_snapshot_abs, mutable_abs, new_checkpoint, op_kind, expected_head, expected_before_sha, expected_before_n)`. First `mandatory-gate.json` write therefore already contains the capture pin; capture itself is before that write and before `Popen`. On missing/mutated snapshot `FAIL-CLOSED` (`before snapshot missing/unreadable`, `before snapshot mismatch`, no live fallback); no success is possible from readonly gate metadata alone because postcheck rereads snapshot bytes and rechecks full hash/size.
- `check_advance_post` now takes only snapshot raw bytes/full hash/size plus after path; never rereads live before path. Exact 6-field delta/CP/history/provenance/next/terminal logic unchanged from v5 (6 top keys, FROM-state CP basename, ACTUAL CP SHA binding, history prefix+one `recorded_at==CP`, `head==deaa`, `from/to`, `stage:architecture`, `null`).
- Selftests `raw-selftests-v4/selftest-20261130T134955Z/SELFTEST-SUMMARY.json all_ok true 9/9`, script `92b80a.../171570`, `harness-v6`, `no_auth/no_real_project_attempt`: T1 `ok/0`, T2 `child-nonzero/3`, T3 `timeout-term/-15 ~2s`, T4 refusal, T5 fail-closed, T6 `timeout-kill/-9 ~7s`, T7 admission DATA, T8 exact diff (updated to pass snapshot SHA/bytes explicitly), T9 `T9-before-image-capture-regression` uses SAME `capture_mutable_before_state`/`check_advance_post` helpers, overwrites live mutable path after capture before postcheck (simulates child write), valid transition passes using old snapshot bytes, invalid other-field/Human/prov/history negatives reject, deleted/mutated snapshot refuses with no live fallback. No synthetic CORE PASS, no project/Git/child, actual ops unexecuted.
- Timer/process-group/marker/source gate code otherwise identical to reviewed v5; no harness behavior widening beyond the before-image fix.

Reviewer scope: same fresh independent forward-operation reviewer, not author/operator/root; no Sol/Human/model attribution; no fake fresh semantic PASS (SP transition facts cite the separate independent resolution; this review is scoped harness/plan/ordering evidence only).

## v6 verdict

**GO_SCOPED_FOR_FORWARD_OPERATIONS**

Meaning: v6 temporal before-image correction + preserved v5 exact checks + 9/9 selftests are sound for future forward operations, pending actual W34 plan/read-only preflight. No execution permission granted by this review; no W34/Architecture auto; root must separately dispatch any next operation with a new exclusive marker. No source/harness fixes made by reviewer.

## Correction §§23-24 — v7 validator dispatch + SP/W34 Architecture report plans (appended, all prior history preserved)

Prior `GO_FOR_EXACT_SELECTION_ADVANCE_PREPARATION`, `GO_FOR_EXACT_R2_SELECTION_ADVANCE`, `GO_SCOPED_FOR_FORWARD_OPERATIONS` preserved above. v6 frozen `171570B 92b80a...` untouched.

v7 `operation-harness-v7.py 177214B f8717902750da692077ea7fcc64d796c7d13caef7a007b46f52309e9c6dfebe3`, `HARNESS_VERSION ...harness-v7`. Actual diff v6→v7 (107 unified lines, read): docstring dispatch note + version bump + ONLY `validate_real_plan` module gate — report kind `normalArchitectureReport` requires validator `scripts.survey_stage_validation_v2`, advance kinds require agent `scripts.survey_agent_control_v2`; wrong module/kind refuses. v6 wrongly required agent module for all and statically refused the correct report plan before child with STOP preserved (no project command ran). No Popen/deadline/mutable-capture/exclusive-marker/env/Git-gate change (counts identical: `REAL_DEADLINE_S 1200`, `start_new_session`, `O_EXCL`, `shell=False`, capture helper + fresh-pin recheck + snapshot postcheck unchanged). No unknown ops/approval surface.

Selftest `raw-selftests-v4/selftest-20261130T141526Z/SELFTEST-SUMMARY.json all_ok true 10/10`, script `f87179.../177214`, `harness-v7`: T1–T9 same as v6 authority plus T10 `T10-report-module-admission` DATA-only — valid validator 3-artifact report passes, negatives `agent-module`/`advance-command`/`two-artifacts`/`no-report-target` all refuse. No child/project/Git, no fake CORE PASS, actual ops unexecuted.

Plans (auth FALSE preparation, computed full SHA myself via stdlib):
- SP `exec-plans/advance-plans/SP-ARCH-REPORT-20261130T000000Z.json 223088B d566b9a9a740910d4bfc127248fbdd0347e7bc7a568093f80bb07b0494498ae6`, `plan_id SP-ARCH-REPORT-20261130T000000Z`, `allowed_ops [normalArchitectureReport]`, step `SP-ARCH-REPORT`, op `SP-stage-scaling-architecture-validation-r1`
- W34 `exec-plans/advance-plans/W34-ARCH-REPORT-20261130T000000Z.json 222975B 37f03cc09a92f5ef34608260c08beee2ac58236db70483062cb8595126a3aa3f`, `plan_id W34-ARCH-REPORT-20261130T000000Z`, step `W34-ARCH-REPORT`, op `W34-stage-scaling-architecture-validation-r1`
- Both harness `f87179...`, manifest `b0cc3104...`, source `deaa/e59/7aa 776`, deadline `1200` grace `5`, cwd ABS real copy.
- Current States SELECTION_COMPLETE (root §23 actual post, verified live read-only): SP `db0eb0f1992bf3559ff7b626f8ea3e918679e54e449687abf14ea6956d24f2aa/4655` CP `636e2c6c10e400fa4d26895c66b02bcefa174d91b24dc85ad7c898e73cf178c5/6680`, W34 `6b52df06aa31c437e5ec05f8e0fcf8ccc226c1b5c6a612e7ac475c9610a6f4f5/4538` CP `5d7fb813344a60697c01d751e40f30ba170a784412d813f139c62a9b849bf143/6075`.
- Immutable `preserved_exact 39` (full sources reports/r1+r2 reviews past CPs 14products+research, no prefix), NO `mutable_before_one_State` for report mode (validator only, no State change). Absent `5` = own fresh `.../stage-validation-scaling-architecture-r1.json` + guards 2 + future `SELECTION_COMPLETE.json` 2; both `EVIDENCE_REVIEWED.json` exist preserved; W34 does not require SP new arch report absent (own-target only, sequential correct).
- Exact CLI validator: `[/usr/bin/python3, -m, scripts.survey_stage_validation_v2, --repo-root ABS, --state REL, --artifact issue-architecture=.../architecture-v2.json, --artifact architecture-review-summary=.../architecture-review-summary-v2.json, --artifact architecture-review-attention=.../architecture-review-attention-v2.json, --output .../stage-validation-scaling-architecture-r1.json]` (3 arch artifacts, fresh report basename, no `--implementation-sha/--config/--recorded-at`, no `advance-stage/approve`). From SELECTION to ARCH report, no State advance.
- RO preflight GO2: SP `preserved 39 / mutable none / absent 5`, W34 same, `actual_head deaa/parent e59/tree 7aa`, `full776 776/776`, `toplevel==repo`, no child, no exec marker consumed (`markers/` only selection/report history, `raw/*arch*` absent). Source/data unchanged.

Upcoming `normalArchitectureAdvance` postcheck branch inspected statically (no execution): requires new CP basename `SELECTION_COMPLETE.json`, `machine/prov.architecture` only change, generic history append-only, `lifecycle_state SELECTION_COMPLETE→ARCHITECTURE*`, no Human-flag new provenance; exact `after lifecycle/next_action` values NOT fabricated (generic `ARCHITECTURE*` gate, not hardcoded Selection values). No hardcoded Selection bug; exact `next_action ARCHITECTURE_REVIEW / terminal HUMAN_GATE_REACHED / Human pending` bindings remain for root's future plan dispatch, not authorized here. Do not authorize advance yet.

Deviation note: prior packet `__pycache__` creation/removal is described tooling deviation, not project/source certification; no cleanup performed as procedure here.

Reviewer: same fresh independent forward-operation reviewer, not author/operator/root; no Sol/Human/model fabrication; no fake semantic PASS.

## v7 verdict

**GO_FOR_EXACT_ARCHITECTURE_REPORTS**

Meaning: v7 dispatch fix + SP/W34 report plans + GO2 preflights verified for preparation ONLY. No execution authorization from this review; root must separately dispatch SP first with new exclusive marker.

## Correction §§26-27 — retract v7 post-report own-output claim, v8 observer fix (appended, all prior history preserved)

Prior `GO_FOR_EXACT_ARCHITECTURE_REPORTS` preserved above. Its v7 post-report completeness claim is explicitly retracted in one respect and annotated here, not rewritten.

Miss: v7 required every `absent_targets` entry to remain absent post-success, including its own allowed new output. Real SP Architecture proves the gap: child `0` in 150.72s, actual fresh report `e39e89a5b988b7b2b73a32ff4d2940a623682fd64b215a5d4b19b4e922f2543f/1953B` CORE_STAGE_CONTRACT PASS SELECTION_COMPLETE→ARCHITECTURE_ESTABLISHED, yet wrapper `absent-violated` on that same expected report path. Cause confirmed with actual `independent-sp-architecture-validation-resolution.md` (`NORMAL_ARCH_REPORT_VALID_WITH_OBSERVER_DEFECT`, read as separate actual assessment, not source certification). Preserve both child SUCCESS and wrapper FAIL; no SP rerun/report overwrite/retroactive harness PASS.

v8 `operation-harness-v8.py 186978B a5ce38ae1348940b3d5890b87c643aab28c88518c20c19709e53673c4f76f61e`, `HARNESS_VERSION ...harness-v8`. v7 frozen `177214B f87179...` kept. Targeted `v7-to-v8-diff-20261130T000000Z.txt` (208 unified lines, read): one `allowed_new_output` (fresh report for report ops, checkpoint for advance), post-inventory/post-absence exclusion of ONLY that path, child0 requires new target present+parseable capture (`report missing post` FAIL), other absences still protected, nonzero child always `child-nonzero` FAIL even if file exists. Real `mandatory_source_material_gate`/`capture_mutable_before_state`/exclusive-marker/deadlines/owned-group unchanged (`gate_same True 17992B`, `REAL_DEADLINE_S 1200`, `start_new_session`, `O_EXCL`, `shell=False` counts unchanged); no stub leaks real operation — `mandatory gate stub ONLY SELFTEST DATA` (`_t11_stub_gate`, restored in `finally`), real gate proven separately by GO preflights.

T11 `raw-selftests-v4/selftest-20261201T132328Z/SELFTEST-SUMMARY.json all_ok true 11/11`, script `a5ce38.../186978`, `harness-v8`: T1–T10 preserved plus `T11-execute-post-sequence` through REAL `do_real_step` with gate stubbed in-process (pre-absence hand-asserted): stdlib children create explicit dummy JSON (never CORE report); cases `report-ok` created, `report-missing-refused`, `report-other-refused`, `report-nonzero-refused` (exit2 with output still `child-nonzero`), `advance-transition-ok` via REAL snapshot flow, `advance no-op` gated. All scratch/own children, no project/Git/imports, no fake PASS, actual ops unexecuted.

W34 parallel: old W34 arch preflight marker exists (`W34-stage-scaling-architecture-validation-r1.advance-preflight.json`) with no actual child/raw/exec marker (preserved, exclusivity kept); NEW `W34-ARCH-REPORT-R2-20261201T000000Z.json 223529B e72f235bb07d...` (+ prior `W34-ARCH-REPORT-20261201T000000Z.json 223435B 06f77773...` history) with fresh preflight ID `W34-stage-scaling-architecture-validation-r2` GO (`preserved 40 / absent 5`). Immutable `40` = prior 39 + SP actual report `e39e89.../1953B` (not requiring SP report absent). Source/State unchanged (`deaa/e59/7aa`, both SELECTION_COMPLETE), no SP rerun.

Reviewer: same fresh independent forward-operation reviewer, not author/operator/root; no Sol/Human/model fabrication; no fake semantic PASS; no source/harness fixes.

## v8 verdict

**GO_FOR_REPORT_OPERATION**

Meaning: v8 expected-output exclusion + T11 post-sequence + SP actual preserved with independent resolution are exact; W34 r2 plan/preflight bindings sound pending root plan-hash review separately. No execution authorization from this review; root separately dispatches. Prior wrapper failure preserved, no retroactive PASS.

## Correction §§29-30 — retract v8/generic Architecture claim, v9 exact Architecture postcheck (appended, all prior history preserved)

Prior `GO_FOR_REPORT_OPERATION` and generic Architecture-advance note preserved above. The generic Architecture branch claim (exact after values NOT fabricated, ArchitectureAdvance keeps generic bindings) is explicitly retracted where wrong and annotated here, not rewritten.

Defect proved by `arch-advance-branch-probe-20261201T000000Z.txt` + `arch-advance-branch-probe-v2-20261201T000000Z.txt` (read): v8 generic branch rejects correct `checkpoint_provenance.architecture:null→ref` (`existing key changed: architecture` preemptor) and, when isolated, accepts wrong lifecycle/Gate/history/hash values. No Architecture advance ran. This is observer defect, not source validator defect.

v9 `operation-harness-v9.py 198827B 3f4ea5e02e4883fd8b7151efe5bab79dc65145a9818e1c14812ee23d4ffc1e14`, `HARNESS_VERSION ...harness-v9`. v8 frozen `186978B a5ce38ae...` kept. Targeted `v8-to-v9-diff-20261201T000000Z.txt` (read): exact §29/§30 Architecture contract — BEFORE `lifecycle SELECTION_COMPLETE / machine architecture pending / prov architecture None`; AFTER `lifecycle ARCHITECTURE_ESTABLISHED / machine pending→passed / prov null→{path expected SELECTION_COMPLETE.json repo-relative, sha256 ACTUAL new CP sha}`; history exact prefix+1 `{from SELECTION_COMPLETE, to ARCHITECTURE_ESTABLISHED, recorded_at==new CP recorded_at, repository_commit_sha==expected_head deaa}`; `next_action ARCHITECTURE_REVIEW`; `terminal_reason HUMAN_GATE_REACHED`; no other State/Human changes. CP `from SELECTION_COMPLETE→to ARCHITECTURE_ESTABLISHED`, basename `SELECTION_COMPLETE.json` enforced. Capture/deadline/marker/report-postfix unchanged; no new operation kind, no source mutation.

T12 `raw-selftests-v4/selftest-20261201T135817Z/SELFTEST-SUMMARY.json all_ok true 12/12`, script `3f4ea5.../198827`, `harness-v9`: `T12-arch-exact-transition` uses REAL `check_advance_post` (not mirror) with REAL before SHAPE (`prov.architecture None` present, no bypass); capture pin stored, live overwritten pre-postcheck proves snapshot use. Positive exact passes; negatives `wrong-lifecycle/next/terminal/prov-sha/history-sha/double-history/Human-change/wrong-CP/snapshot-deleted/snapshot-mutated/extra-other-field` all refuse. DATA fixtures explicit, scratch only, no project/Git/child, no fake CORE PASS, actual ops unexecuted.

SP advance plan (auth FALSE, computed full SHA myself via stdlib):
- `exec-plans/advance-plans/SP-ARCH-ADVANCE-20261201T000000Z.json 224831B 2d7fceb8b062774eee8fd4523c20c9a8459789183789619a153909c82631635d`, `plan_id SP-ARCH-ADVANCE-20261201T000000Z`, `allowed_ops [normalArchitectureAdvance]`, step `SP-ARCH-ADVANCE`, op `SP-stage-scaling-architecture-advance-r1`
- Harness `3f4ea5...`, manifest `b0cc3104...`, source `deaa/e59/7aa 776`, deadline `1200` grace `5`, cwd ABS real.
- SP before `db0eb0f1992bf3559ff7b626f8ea3e918679e54e449687abf14ea6956d24f2aa/4655` mutable one; actual Arch reports SP `e39e89.../1953` W34 `4fdb2b8.../1875` + reviews SP `5035B f1e910c15c2f0bbd46272f9daff2583dbe86b5fb93c041ec7e841e6145e5c289` W34 `4474B 937c7610fe97df0c0b7fbbd7c6de2ab1d02623d9289accf11188a4d3818e7a79` (computed myself, parser-accepted nonempty STRING, no status, agent no result_path); plan `preserved 42` = all39 +2 arch reports +2 arch reviews − SP State; `absent 4` guards2 + SP new + W34 future SELECTION CP; both Selection EVIDENCE CPs `636e.../6680`, `5d7f.../6075` present preserved.
- Exact agent CLI `[/usr/bin/python3, -m, scripts.survey_agent_control_v2, --repo-root ABS, advance-stage, --state .../production-state.json, --artifact issue-architecture/architecture-review-summary/architecture-review-attention (3 arch args), --reviews .../stage-validation-scaling-architecture-r1.json, --summary 'Architecture SP ... SELECTION_COMPLETE→ARCHITECTURE_ESTABLISHED ... pending Human ARCHITECTURE_REVIEW, not approved']`; no `--implementation-sha`, no approve, report/prod permissions frozen. New CP `.../checkpoints/SELECTION_COMPLETE.json` correct FROM-state.
- Full RO preflight `preflight-raw/SP-stage-scaling-architecture-advance-r1/RESULT.json GO` (`preserved 42 / mutable SP / absent 4`, `actual_head deaa/parent e59/tree 7aa`, `full776 776/776`), no child, no exec marker consumed.

Builder note: operator builder manual hash constants had 2 mismatches, fixed programmatically from disk bytes (preparation DATA writer failure, STOP-and-recompute, not actual gate mismatch, not project retry). No material drift; recorded as scope, not excuse. No root return needed for that writer correction; gate itself unchanged.

Reviewer: same fresh independent forward-operation reviewer, not author/operator/root; no Sol/Human/model fabrication; no fake semantic PASS; no source/harness fixes.

## v9 verdict

**GO_FOR_EXACT_SP_ARCHITECTURE_ADVANCE**

Meaning: v9 exact Architecture postcheck + T12 + SP advance plan/preflight bindings verified for preparation ONLY. No execution authorization from this review; root separately dispatches. Exact conditions: use pinned v9/plan hashes, exclusive marker, `SELECTION_COMPLETE.json` + SP State only writes, Human pending/null unchanged.
