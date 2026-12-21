# Independent W34 writer-plan review v2 — narrow diff, SAME preflight

Role: independent OPERATION pre-execution reviewer, not author/operator.
Scope: root §9 + v1 raw failure + NEW v2 parent/plan/machine/DATA raw narrow diff
only. No broad code/semantic re-review of unchanged R2/writer contract.
Method: docs-only + read-only mechanical hashes/source reads. No project
writer/import/validator/test/Git writes/network/subagents/reconstructGit.
Never executed child. Apply_patch unavailable; used bash-mechanical + read/write.

## Verdict

**GO_EXACT_W34_WRITER_V2**

Root may invoke exactly one v2 parent with v2 plan on the same 13 absent slots.
No other change authorized.

## 1. What v1 did, and v2 narrow fix

- v1 `drafting-exec-W34-v1/raw-drafting-W34/failure.txt` = `bare retained-source/deaa mismatch`,
  exit6 preflight, no `000-top-child`/PID, 13 absent, States unchanged, raw preserved.
  Bare was correct; v1 code line140 compared `retained-source/deaa` to execution
  snapshot parent `2454e54e82d438d1398c863bfd9dd6e7bccd134a` instead of code source.
- v2 fixes only that identity + new raw paths: `source_retention_head`
  `deaa75b0e10189334eb30583b5fcc3878ff3b701` (40hex, pinned manifest `source_identity.author_head`, mechanical)
  distinct from execution parent 2454. Execution kept:
  HEAD `004269fbf09510942c0c510ed467c3af1b6651d8` / parent 2454… / tree
  `0b45d1fd10ef80b158546e0cd0b1c3b54ed9e7fc` separate. Plan guards
  `head==source_head` and `parent==source_head` as STOP, plus
  `plan source_retention_head == manifest author_head` preimport and
  `manifest author_head == plan source head` in preflight. No guard relaxation.

Authoritative v2 (mechanical, cross-checked machine + DATA plan-sha):
- plan `notes/rephase-1-drafting-synthesis-20261206/drafting-exec-W34-v2/plan-W34-draft-v2.json`
  12063B `d1bc53ca4b67b15a58351c21bfee595a33e0b33e720d19fd1498bc5eb9eaac14` len 64
- parent `notes/rephase-1-drafting-synthesis-20261206/drafting-exec-W34-v2/parent_drafting_w34.py`
  29999B `567160bd3e6d87390854b03f900a08fcb714e7c304d7b84225b225acb031ce55` len 64
- manifest `188236B `2d3407887f08090b9fee230c95624631fc0d0cc4de0624df3c617559e0fbad96` author_head `deaa75b0e10189334eb30583b5fcc3878ff3b701`.
- DATA summary `260B `f890205c22d0f9f89bbb263f7355387df8fda1399330d3e8565dc8b08355fb46`.

## 2. Unchanged: CLI / R2 input / 13 slots

- Normal CLI exact strings (v1==v2): `python3 -m scripts.run_drafting_synthesis_v2_agent
  --repo-root <ABS-candidate-work> --state sources/2026-W34/production-state.json
  --input sources/2026-W34/execution/drafting-synthesis-w34-r2-20261206/w34-draft-input-r2.json`.
  Agent-first wrapper 995/`9f889b9...` + interactive 15263/`ad6cdea...`; no bare legacy.
- R2 input byte-exact 40708 `41c1dd94...1281` packet vs runtime; `input_mapping`,
  13 `allowed_new_outputs`, 5 package IDs, core 10 files, old Gates, States
  (`e3fe803...`/`12f404a...`), 12312 pre / 12325 post, timeout 1200 all v1==v2.

## 3. SAME parent_preflight in both modes

Single `def parent_preflight()` used by `--data-preflight` and real path; no
divergent copy. DATA mode: exclusive
`drafting-exec-W34-v2/data-preflight-W34-v2-01`, asserts v2 real raw absent,
calls SAME preflight, writes `mode.txt/DATA-PREFLIGHT-SAME-PREFLIGHT-NO-CHILD`,
`summary.json`, returns before child, no project import. Real mode: exclusive
`drafting-exec-W34-v2/raw-drafting-W34-v2`, calls SAME preflight then
`_run_child_and_postcheck`. All original gates still run in real mode.

DATA actual exit0, complete current guards: pre-001-HEAD/002-tree/003-catfile/
004-cand/005-bare/006-track/007-config/008-009-lstree (each exit0/timeout0) +
batchcheck 0/0 + `pre-inventory.json` + State bytes + 13-absent; no
`failure.txt`/`exception.txt`. `mode.txt`, `exclusive-marker` unique DATA PID,
`plan-sha256` = v2 plan, `summary.json` head 004269/physical 12312/input_ok/
outputs_absent/states_approved/source_retention_ok/real_raw_absent.
Real v2 raw `raw-drafting-W34-v2` absent; v1 raw preserved untouched.
No source/ref baseline change (HEAD/tree/parent, manifest, States, Gates, 12312).

## 4. Pins mechanical, prior typo preserved, no manual digits

All file SHA256 len64/bytes verified actual vs machine/DATA (script
`/tmp/opencode/make-v2-review-20261206.py`, no hand copy). Prior 63-char plan
typo snapshot `independent-w34-writer-plan-review-orig-20261206T060000Z/` +
correction files unchanged and still disclosed.

## 5. Retained v1 scope, no new defects

Corrected v1 postcontent preserved: filenames-13, result attrs, runner/text/
boundary id-type, synthesis payloads, parsed archive equality (not byte-identical),
States/refs/config unchanged, 1200s owned PG TERM5/KILL (`000-top-child` 5,
nested Git False), `_strict_load`, no copied validator/PASS. Diff adds only
retention identity, `data_raw_root`/`source_retention_head` required keys,
conflation guards, unified `parent_preflight` + `--data-preflight` split and
`_run_child_and_postcheck` extraction. No deadline/framework/semantic change.

## 6. Disclosure

v1 independent GO missed the code-vs-prose retained-ref mismatch (prose deaa
correct, v1 code 2454 wrong). Disclosed here; not a retrospective pass. v1 raw
failure is the evidence. This v2 GO covers only the narrow fix + SAME-preflight
binding.

## 7. Bounds

Actual writer NOT executed. No stage/quality/Human approval. Reused proved
supervisor; no repeat, no generic framework.

Root can invoke immediately: one `parent_drafting_w34.py --plan plan-W34-draft-v2.json`
(real mode), then `--data-preflight` already passed; on any failure STOP preserve
partials, no retry/cleanup/advance.
