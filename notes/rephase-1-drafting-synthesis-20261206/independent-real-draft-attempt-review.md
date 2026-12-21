# Independent real SP Draft attempt review — read-only partial-outcome (no execution)

Role: author-independent OPERATION outcome reviewer, not author/operator/root.
Scope: root `astra-working-resolution.md` FULL §14, `drafting-exec-SP-r3/raw-drafting-SP-r3/` actual child/parent raw (240 files), frozen `plan-SP-draft-r2.json` (15951B corrected indep pin, code/input/argv/guards unchanged from reviewed `plan-SP-draft.json`), `parent_drafting_sp.py` (30635B), packet `sp-draft-input-proposal-r3.json` (48299B `4ffea597…`) + prior `independent-sp-writer-plan-review.md`/machine GO_EXACT, `independent-sp-draft-review-r2.md` READY, `independent-draft-basis-diagnosis-review.md` CONFIRMED_CODE_INTEGRATION_BUG + SP DIRECT static control.
Method: docs-only + read-only FILE bytes via `read` + stdlib `hashlib/json/pathlib/os/stat` (no hand transcription, all digests len 64 verified where cited), plus read-only source/interface shape reads for constraint check. No project imports/validator/writer/profiling reruns, no State/source/Git writes, no network/subagents/reconstruct Git, no new fixtures/tests. Never re-ran child; real raw preserved. Isolated read-only Git not needed beyond saved pre/post showref/config/ls-tree/batch artifacts (env scrub `GIT_NO_LAZY_FETCH=1`/`OPTIONAL_LOCKS=0` already in raw). `apply_patch` unavailable; used `write` for these 3 NEW packet files only (this review + machine + prefix manifest).

## Verdict

**PARTIAL_BLOCKED (W34 code-integration / SP budget)**

Actual SP DIRECT-path writer reached 14 normal files (p1–p7 package/result pairs) then hit enforced 1200s owned-group timeout before p8/p9/synthesis/archive. Parent correctly refused complete-output success; prefix preserved byte-exact, no non-allowed drift. This is partial prefix evidence only, not whole Draft acceptance, not DRAFT_COMPLETE, not stage/quality/Human approval, not rendered-page PASS. Both reviewed proposals (W34 R2 + SP R3) remain ready DATA; W34 v2 failure (exit1 890.121s `Screening acceptance points at a different Discovery set`) and SP timeout (exit-15 1200.107s `TIMEOUT`) are distinct normal failures with separate causes. No auto report/advance/retry/cleanup.

## 1. Actual child/parent (saved evidence, no replay)

- Child: `python3 -m scripts.run_drafting_synthesis_v2_agent --repo-root <ABS-candidate-work> --state sources/SP-efficient-llm-2026/production-state.json --input sources/SP-efficient-llm-2026/execution/drafting-synthesis-sp-r3-20261206/sp-draft-input-r3.json`
- `000-top-child-pid.txt 3378795`, `pgid.txt 3378795` (owned PG, `new-session 1`), `deadline-sec 1200`, `UTC-start 20261206T130439Z → UTC-end 20261206T132439Z`, `wall-sec 1200.107`, `exit -15`, `timeout 1`, `killed 0`. TERM sufficient, no KILL needed. `stdout.bin 0B`, `stderr.bin 9B` (`\nTIMEOUT\n` only, supervisor trailer). No project traceback, no function-level timing/profile; do not attribute to a specific function or claim per-function cost.
- `child-classification.json` matches: `exit -15, timeout true, killed false, pid/pgid 3378795, wall 1200.10688…`.
- Real argv exact 8 strings agent-first module CLI, absolute repo-root, relative state/input as planned; `real-UTC.txt 2026-12-06T13:04:39Z`, `mode.txt REAL-PREFLIGHT-THEN-CHILD`, `plan-path.txt …/plan-SP-draft-r2.json`, `plan-sha256.txt d18e62d7…` == actual r2 plan, `exclusive-marker.txt pid 3378782 utc 20261206T130436Z`.
- Parent postcheck then `failure.txt: seen != pre-set+21new (seen=12327 pre=12313 new=21)`, post exit 8 via postcheck path (child timeout already exit -15). Correct incomplete-success refusal: 14 new, not 21. `post-001-HEAD/002-cand/003-bare/004-config` each `exit 0`; HEAD still `004269fb…`, tree `0b45d1fd…`. No cleanup/overwrite/new wrapper/retry/timeout extension; operator stopped, no runtime STOP-violation auto-rerun.
- W34 still 0/13 outputs absent. Neither State advanced; both genuine Architecture approvals retained.

Tool-timeout distinction: 1200.107s is owned PG supervised child wall (deadline 1200 + supervisor reap margin), not this review tool timeout. This review ran in small stdlib reads, no 1200s wait, no timeout.

## 2. Frozen prefix — 14 present / 7 absent (mechanical NEW manifest)

NEW `sp-partial-prefix-manifest-20261206.json` (6986B `d43173b1…`) freezes exact path/bytes/sha256/phys/git_mode for present 14, plus absent 7, child/parent counts and input bindings. Total prefix bytes 2940925.

Present 14 (all `0o664`/`100644`, FILE sha len 64):
- p1 package 321167 `40eba105…`, result 13914 `2f2a695e…`
- p2 package 397880 `05b848e3…`, result 44667 `2c61a1aa…`
- p3 package 378259 `75b2f919…`, result 34157 `364e1a70…`
- p4 package 445227 `b246f255…`, result 60087 `6308bf4b…`
- p5 package 365431 `fd872e38…`, result 30883 `49612182…`
- p6 package 384068 `ddc82aa0…`, result 40173 `c75cf4cd…`
- p7 package 386406 `953033e0…`, result 38606 `ff68685d…`

Absent 7 (lexists false, protected): p8 pair, p9 pair, `profile-synthesis-input.json`, `profile-synthesis-result.json`, `interactive-drafting-synthesis-input.json`.

Counts: pre 12313 (12311 committed + W34 R2 + SP R3), current 12327 = 12313+14, post-expected full 12334 = 12313+21. `seen 12327` matches independent walk (pre_set 12313 + new 14). No extra files.

## 3. Every 14 vs reviewed SP R3 + allowed accepted package source (no project API revalidation)

Stdlib JSON only, no imports/validation rerun:

- Headline/deck/blocks/runner exact vs R3 for p1–p7: all `headline==spec`, `deck==spec`, `runner==R3 runner` (`UNEXPOSED/UNEXPOSED/general-authoring-proposal-sp-r3/2026-12-06T12:47:49Z/sp-proposal-r3-20261206`), zero missing block_ids, zero text/type mismatches. Result `nblocks` = spec blocks +1 auto boundary (p1 6, p2 8, p3 8, p4 10, p5 7, p6 8, p7 8). Trailing `CLAIM_BOUNDARY` id `<pid>-boundaries`, type `CLAIM_BOUNDARY`, text `この節の読解上の境界: …`.
- Citation/autoBoundary: `deck_evidence_refs` non-empty (p1 6 / p2 17 / p3 10 / p4 12 / p5 11 / p6 15 / p7 10), every factual non-HEADING/non-boundary block has non-empty `evidence_refs`, HEADING `NONE` empty, boundary refs from package `evidence_inputs` LIMITATIONS rows. `must_cover_coverage` lengths match architecture (p1 1 / p2 2 / p3 1 / p4 2 / p5 2 / p6 2 / p7 2), `boundary_dispositions EXPLICITLY_STATED`. Labels are transport, not semantic proof (per prior GO).
- Accepted package source binding: `draft-package.package.title/drafting_order/boundaries/must_cover` == architecture package for each pid (orders 1–7, boundary counts 5/23/20/37/16/25/23, must_cover as above, all approved boundaries verbatim in result boundary text, zero missing). `issue THEMATIC/LONGFORM_SPECIAL` profiles preserved, `package_id` match.
- `status ESTABLISHED` on all 7 results is normal per-package writer label, not whole Draft/Synthesis acceptance and not DRAFT_COMPLETE. Synthesis/archive absent, so no whole-synthesis claim. Partial prefix must not be force-accepted.

## 4. Full non-allowed preservation — 0 drift

Independent walk vs saved `pre-inventory.json` (12313): current 12327, new == exact present 14, `drift 0` (no missing, no byte/mode change on pre-set). Inputs unchanged: SP R3 `48299 4ffea597…` packet == runtime, W34 R2 `40708 41c1dd94…` packet == runtime. States unchanged: SP `5227 12f404a7…`, W34 `5084 e3fe8037…` (`ARCHITECTURE_ESTABLISHED` approved pending/null `stage:drafting-synthesis`, target `ARCHITECTURE_REVIEW`, history 6). Old gates SP 4 + W34 4 file-match plan; source776/manifest `188236 2d340788…` retention `deaa75b0…` unchanged; HEAD/parent/tree/refs/config unchanged per pre/post showref/config/ls-tree/batch (post exits 0, HEAD still 004269, `absent==exact45`, batch cand/bare 0). Reused prior approved 004 baseline/45 GitOnly only as same-observation equality, no fresh baseline recert.

R1/R2/R3 provenance kept: SP R1 48111 preserved, R2 48302 `e8808d32…` READY, R3 48299 `4ffea597…` narrow authorized polish actually executed; readable R3 36848 `7316aad6…`. No hand-repin, no history fake, no public bypass, no acceptance overwrite, no fake approval.

## 5. Honest parent vs independent + cause separation (no profiling/numeric claim)

- Parent postchecked before die: `seen 12327 vs pre+21` refusal with `failure.txt`, preserved prefix + both inputs, no State move. Independent after-observation (this review) re-walked same 12327/14/7/0-drift, re-checked 14 texts vs R3 and package source, re-checked inputs/States/gates/source/refs. Both agree; independent did not re-execute child or invent timing.
- Cause: SP timeout is budget/completion-cost evidence (7 packages in 1200s, p8 onward not reached), not W34 R/E defect. W34 `R369 vs E439 DERIVED_EXPANSION` code-integration bug (`_load_drafting_basis_content:309-313` passes R instead of validated E) is source-only, already diagnosed CONFIRMED, no Core change in this runtime. SP `R==E165 DIRECT` passed its guard for 7 packages; later-stage compatibility still unproved. No profiling, no per-function numeric claim (1200.107s is owned wall to supervisor TIMEOUT, not function timing; 890.121s W34 wall-to-guard similarly not per-function). No cache/repair mandate without measured need.
- No STOP violation: exclusive real raw created once, no retry/new wrapper/cleanup/State rollback/timeout extension; second dispatch would need new exclusive raw + root dispatch, not selected here.

## 6. Bounds

No writer/validator replay, no report/advance, no commit/push, no source/State/ref/config/index change beyond the 14 owned prefix files, no PDF/reader/R4/Production/network. New writes only this review + machine + prefix manifest under packet. Preserve failed W34 raw, SP DATA preflight, SP real raw + 14 prefix byte-exact; guarded disposition of owned-unaccepted prefix awaits later repaired continuation (explicit independent copy, no silent cleanup/State rollback/repin/fake REQUEST_CHANGES). Next bounded unit per root §14 is existing-helper correctness + invocation-cost repair planning (short supplement), not implementation or more timeout evidence.

(End of file)
