# Independent W34 writer-plan pre-execution review — operation only

Role: independent OPERATION pre-execution reviewer, not author/operator.
Scope: `notes/rephase-1-drafting-synthesis-20261206/drafting-exec-W34-v1/` executable
parent/plan/helper + DATA preflight raw vs reviewed R2 input and approved basis.
No editorial reapproval of Human Architecture approval; no stage/quality/Human approval.
Method: docs-only + read-only mechanical hashes; read packet R2, plan, parent,
helper, machine, DATA raw; read-only candidate source/schema/entry for post-shape
correspondence. No actual writer/validator/advance/test/Git writes/network/
reconstruct Git/subagents. No execution of `parent_drafting_w34.py` child.
Real project marker `raw-drafting-W34` remains absent; 13 canonical outputs absent.

Astra basis read: `astra-working-resolution.md` FULL §§1–5.
Reviewed input: `independent-w34-draft-review-r2.md` + machine
`d2074cec4579d6dafb48dfbf22ac838258aadc6d83e6b42f6c9a60d14471ff24`/2446
verdict `READY_FOR_NORMAL_WRITER-bounded-proposal-only` (proposal only, not
generated-result/stage/quality/Human approval). R1 preserved byte-exact, no edits.

## Verdict

**GO_FOR_EXACT_W34_DRAFT_WRITER**

The exact plan/parent/helper/DATA-preflight as pinned may proceed to one normal
writer execution under root dispatch. No changes required before child.
Any deviation from pinned hashes/paths/counts/slots/refs/config, any preflight/
import/child/timeout/postcheck failure, or any partial-output case stops with raw
preserved, no worker retry/new wrapper/cleanup/overwrite/State rollback/timeout
extension.

## 1. Input matches reviewed proposal exact

- Packet `w34-draft-input-proposal-r2.json`: 40708B
  `41c1dd94673b87c8fa29d4e890525ab53fac5abd459bafe59993798e1e148281`
- Runtime `sources/2026-W34/execution/drafting-synthesis-w34-r2-20261206/w34-draft-input-r2.json`
  in candidate-work: 40708B same SHA, `cmp` BYTE-EXACT-MATCH.
- Plan `input_mapping` pins both src/runtime to same bytes/SHA; verified match.
  Envelope read-only: `{schema_version,issue_id,draft_version,runner,packages,
  synthesis}`, `2.0-rc1`/`2026-W34`/`v1.0`, runner 5 fields
  `{provider,model,invocation,generated_at,run_reference}` with UNEXPOSED truthful,
  5 packages P1 10/P2 12/P3 8/P4 8/P5 8 blocks, synthesis
  `{profile_payload,publication_payload}`. Block types 5 HEADING + 24 PARAGRAPH +
  6 BULLET_LIST + 5 TABLE + 6 NOTE (independent r2 counts 5H+41F by factual grouping).
- R1 preserved pins verified byte-exact, no edits:
  `w34-draft-input-proposal-r1.json` 30833/`541d7cc4c36d59d0c7c7360e175b51612754b95553490501f17b8a3febc8d8b2`,
  `w34-authoring-read-scope-r1.json` 8930/`17b0431dc74b190defb4096bd8bc9e4f7f94904d6f278ddffe4d26a002f9bdd4`,
  `w34-prose-source-coverage-r1.md` 16460/`767a0c8548c4e082cd3f1d185727d0d16cdfa8e2e0c2cb93c79433cd971c8df5`,
  `w34-authoring-report-r1.md` 7676/`aeaf0826609b6040d1a5a186b38a48af05fae231e31cd73d9a059c36261870bb`,
  `w34-readable-r1.md` 29291/`5fa4b7eed7d8b708352f1d2d6ea643e86b256a6ae8f0eba503d5ed452bf729f1`.
- R2 full pins verified: readable 33099/`968a149e0a1fdc20bb105ce6b2b9c7e662d1df3f93116fa34664343ab75863f4`,
  coverage 16200/`9a3265b7c406d99870e99d7c129102ef6fe7a5eea1cfb88c59ffdd322a6ce779`,
  read-scope 10279/`2a5ca7626bab862b712a2e4d790905a905b6d5486b65133621dc653a42d55528`,
  change-notes 6743/`f38943452653044e3e329d235275f0bf7f21319850ddc7cb4506062526b82b13`,
  review md 6856/`7c5ff8d78d01bf372b46fb7b4fd0badeba7ff78b049116675cba3172b7fc22ed`.

## 2. Parent/plan/helper manifests, preimport, scrub, agent-first CLI

- Files verified: plan 10694/`3b8f67e20d7e166a18540e0c98608ce373049a907543379fa85c9304a9dd8824`,
  parent 25869/`ed4b49e50842261da763831450ea3100bb24560c2a700f09efb8806a3992ee88`,
  helper 7552/`1421e7bcb2344705ddc3e0584b7d6b9c4505abba5d07a8387a692f03530494f9`,
  guard `notes/rephase-1-architecture-review-surface-20261203/pending-verification-v3-20261204T022300Z/content_guard.py`
  19030/`141f0093a2956994bcb4d89a0ebcb51203e1de23edf3d5512131af568c88ae13`.
- Both scripts check guard SHA+bytes BEFORE `sys.path.insert` import. No project
  imports before/outside guard (`argparse,datetime,hashlib,json,os,pathlib,stat,sys`
  only + `content_guard`). `grep` shows no `import scripts/survey_/from scripts`
  in parent/helper; helper also reads wrapper/interactive paths read-only, no import.
- Env scrub in both: delete `GIT_*` + `PYTHONPATH/PYTHONHOME/PYTHONSTARTUP/
  PYTHONSAFEPATH/__PYVENV_LAUNCHER__`, set `GIT_NO_LAZY_FETCH=1`,
  `GIT_OPTIONAL_LOCKS=0`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`,
  `LC_ALL=C`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=<repo_root>`. No unbound env;
  same scrubbed `env` passed to all supervised/Git runs.
- Child argv exact strings:
  `["python3","-m","scripts.run_drafting_synthesis_v2_agent","--repo-root",
  "<ABS-candidate-work>","--state",
  "sources/2026-W34/production-state.json","--input",
  "sources/2026-W34/execution/drafting-synthesis-w34-r2-20261206/w34-draft-input-r2.json"]`.
  `--repo-root` absolute, `--state`/`--input` exact runtime rels. Source-only check:
  wrapper 27 lines 995B `9f889b97c62f0ec59f683142af05d69b275862663008e805360b4dc37686eab2`
  (`current_stage_basis_override` + `runpy` interactive, no bare fallback);
  interactive 255 lines 15263B `ad6cdea70a35d412cd5fb5973f02de8e2ae5dd445d080edfccd53a8a9eaabc7b`.
  No bare legacy dispatcher referenced in parent/plan/source (`grep` only agent wrapper
  → interactive target). Genuine agent-first normal CLI.

## 3. Genuine source correspondence (no made-up format/byte equality)

Read actual `run_drafting_synthesis_v2_interactive.py` 1–255 + `survey_drafting_v2*.py`
+ `survey_drafting_citation_refs_v2.py` + `survey_production_v2.py` source-only:

- Filenames: interactive writes `draft/v2/packages/<pid>/draft-package.json` +
  `draft-result.json` ×5 (refuses existing), `draft/v2/profile-synthesis-input.json`
  + `profile-synthesis-result.json`, `draft/v2/interactive-drafting-synthesis-input.json`.
  Matches plan `allowed_new_outputs` 13 exactly (5 pairs + synthesis pair + archive).
- Result shape: `schema_version 2.0-rc1`, `issue_id`, profiles, `package_id`,
  `draft_version`, `status ESTABLISHED`, `basis {draft_package_sha256,prompt_id
  article-drafting-v2,prompt_sha256}`, runner 5 exact from input, headline/deck/
  deck refs/blocks `{block_id,block_type,text,attribution_mode,evidence_refs}`,
  auto `<pid>-boundaries CLAIM_BOUNDARY` with approved boundaries verbatim,
  `must_cover_coverage` per requirement, `boundary_dispositions EXPLICITLY_STATED`,
  profile/publication extensions. Validated inside child by
  `drafting.validate_draft_result/validate_synthesis_result` (base 959/1147) —
  parent does NOT replace it.
- Citation: `citation_refs.refs` exact-one DiscoveryID→candidate via matrix rows
  `discovery_ids` inside same package, first-seen dedup on
  `(evidence_task_id,kind,evidence_id,subject_id,subject_role)`, raises if zero;
  deck default CLAIMS; factual `CLAIMS_AND_LIMITATIONS`/LIMITATIONS, HEADING NONE.
  Plan `producer_post_shape` describes this faithfully; parent postcheck does not
  invent a parallel citation validator.
- Runner/text/archive: parent checks `res.runner == input.runner` exact,
  headline/deck exact, input-block `text`/`block_type` verbatim, boundary id/type
  `"<pid>-boundaries"/CLAIM_BOUNDARY`, synthesis payloads exact, archive
  `arch_obj != input_obj` parsed equality via duplicate-key-refusing `_strict_load`
  (no project import). Correctly avoids byte-identical assumption;
  `core.write_json` is `indent2` pretty, so parsed-equal is the specified semantic.
- No copied project validator/stub/PASS records: parent contains no
  `survey_drafting/survey_production/advance` imports, no `validate_*` copy, no
  emitted stage `PASS`/fake report/checkpoint/review payload. Only
  `DATA_PREFLIGHT_PASS` stdout JSON in helper (DATA marker, not stage acceptance)
  and machine `PREPARATION_ONLY_NO_CHILD_EXECUTED_DATA_PREFLIGHT_PASS`.
- Expected core pins all verified in candidate-work:
  `article-drafting-v2.md` 1757/`b687313312a23025228c16c3f10cb68f669b910cd7215e41886d4dd91f44fe11`,
  `profile-synthesis-v2.md` 1374/`05b8e3bb5f8553581de0141506b8608c72936d16304114c7b3d7fc35d3687080`,
  `survey-production-v2.json` 19097/`95fe3c283f54b356c02ebcb4964eea02282c239c93d7c7e748f28001fb4d8dc8`,
  `draft-v2-package.schema.json` 3873/`64055e849ef7bb29927bdf529a029c7d781a8652ec8ef7111d057ce886f5e712`,
  `draft-v2-result.schema.json` 4670/`029f1e2f5a22a60a498512675154626677ee9cca41fe4d326c820441bf4be079`,
  `profile-synthesis-v2-input.schema.json` 2264/`ce95ea5657561dc50c8fb9e27b8934220ff28f82d2c2e0dbf6855a8846df9ef7`,
  `profile-synthesis-v2-result.schema.json` 1868/`aa2b2a2336dd5b4b331529ea43c2575ddeaab289753027e8bc503bf7a2f73277`,
  `survey_drafting_citation_refs_v2.py` 4032/`b6aa6d9b40e0b3cba299e2080ba9d05289ebe1680782e18e418e643e6d9e24e7`,
  `survey_drafting_v2.py` 26740/`4f332258b5801d02aa9d767191aac61069a7ff11b1af882744658baef6efce72`,
  `survey_drafting_v2_base.py` 63592/`2fad48283609c2dbd4fb7bd665ffa5a2fe28e2b63e09450713b2dbfad1bf27e1`.

## 4. Full preimage / exact after / unchanged / absent / epoch

- Snapshot: head `004269fbf09510942c0c510ed467c3af1b6651d8`, parent
  `2454e54e82d438d1398c863bfd9dd6e7bccd134a`, tree
  `0b45d1fd10ef80b158546e0cd0b1c3b54ed9e7fc`, `tree_total 12356`,
  `distinct 4157`, `remaining45 45`. Verified `rev-parse HEAD/tree`, `log %P %T`,
  `ls-tree` 12356/4157.
- Physical: candidate-work no-`.git` count 12312 = 12311 committed +1 runtime input.
  Matches `pre_expected_physical 12312`. Post expected 12325 (+13). Parent pre-walk
  `seen BEFORE skips`, checks extra/alias/non-regular, tree-OID, src776 bytes/sha/modes,
  `absent == exact45 gitonly`; post checks `seen == pre_set | allowed_new`,
  `absent == exact45`, no drift/mode change, `HEAD/refs/config` unchanged, no guessed
  after-hashes. No lost memo/allowed-set-union mistake.
- Source776: manifest `complete-stage-validation-scaling-manifest.json` 188236/
  `2d3407887f08090b9fee230c95624631fc0d0cc4de0624df3c617559e0fbad96` with 776 files;
  core 10 above exact. Full 776 rewalk is parent pre/post job, correctly not repeated here.
- States byte-exact approved/drafting-synthesis, `ARCHITECTURE_ESTABLISHED`/
  `approved`/`stage:drafting-synthesis`/`ARCHITECTURE_REVIEW`/history6:
  W34 5084/`e3fe8037e2396733386a8bbf4da899b02b268260bf7754c6a98292658d8c19b3`,
  SP 5227/`12f404a71ed269923b2a8e7c412f1220243eecd322a800f0a51ee9ae3b49012f`.
- Old Gates immutable pins verified: W34 approval 674/`55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065`
  (×2 approvals path), review-index 362/`c33cd6a2ef0a604dba35b8db22e7839851c0400fcef03b6bc10e2b9bd16f6486`,
  architecture-r1 1514/`d2c3e5e1fd23dcd5a809effa7e9928bccdf981861b1205548f74172eb744d326`;
  SP 4 Gates existence-checked in parent/datahelper.
- Git-only 45 absent: inventory `review-data-retained/git-only-retained-inventory-20261204T013614Z.json`
  12008/`e97f2b83a92b144e9564f4ac31b0c1774e731773f4dabdba4fb7de0e2d02d755`
  (`count 45 distinct 23`), 0 present in work.
- Refs/config stable: candidate + bare both have
  `weekly/2026-W34-v2-work` + `special/efficient-llm-2026-work` at 004269 with
  tracking refs at same; bare `retained-source/deaa` at deaa; origin absolute sibling
  bare. `ls-tree cand == bare` checked in parent.
- 13 outputs absent verified (0 present); real raw `raw-drafting-W34` absent.

## 5. Child control / marker / no-escape / unknown-fail

- Reuses proved `content_guard.run_supervised` (SHA checked preimport): monotonic
  `time.monotonic` deadline, `start_new_session True` for top child
  (`000-top-child`, 1200s, TERM→5s→KILL→reap), `False` for nested Git (60/120s).
  Writes `argv/cwd/env/pid/pgid/exit/timeout/killed/wall/meta/stdout/stderr/UTC`.
  Numeric exit vs observer failure separated: `child-classification.json`
  `{exit,timeout,killed,pid,pgid,wall}`; child timeout/nonzero → exit 10/exit-code
  STOP; child0 + postcheck fail → exit 8 fail-closed. No retry/new wrapper/cleanup/
  overwrite/State rollback/timeout extension.
- Unique actual marker/raw: `raw_root` absolute packet path, must be absent pre;
  creates `exclusive-marker.txt` (pid+utc), `plan-path.txt`, `plan-sha256.txt`,
  `real-argv.json` (all strings), `real-UTC.txt`, pre/post Git/State/inventory
  observations. DATA raw `data-preflight-W34-draft-01/` separate with own
  `exclusive-marker.txt`, `plan-sha256.txt` = plan SHA, `summary.json`.
  No collision with real marker (helper asserts real absent).
- No nested PG escape/unbound env/source helper: top `new_session True`,
  batchcheck/Git `False`; scrubbed `env` threaded everywhere; `PYTHONPATH=<repo_root>`
  only; `GIT_NO_LAZY_FETCH/OPTIONAL_LOCKS/CONFIG_*` set. No reconstruct Git
  (only `cand_git` + sibling `bare_path`).

## 6. DATA preflight actual0, stdlib only

Helper imports stdlib only + `content_guard`; no project imports (grep clean).
May read source/schema to verify post fields (wrapper/interactive existence,
`architecture-v2.json` 5 package IDs match plan) — allowed. Actual raw
`data-preflight-W34-draft-01/` has 5 Git runs each `exit 0`/`timeout 0`,
`summary.json {issue 2026-W34, head 004269…, physical 12312, input_ok true,
outputs_absent true, states_approved true, real_raw_absent true}`,
SHA `856ddbcf76bd1567a0a099abb2ef57b4e1184825cf20af50d63aee71102b5a24`
matches machine. `plan-sha256.txt` = plan SHA. No writer/validator/advance.

## 7. Prior-unit failure classes checked, no generic framework added

Checked and absent here: hand-transcribed digest typos (all hashes mechanical,
verified); byte-identical archive equality (uses parsed `!=`); per-file Git storms
(batchcheck only); copied validator/PASS (child owns validation, parent only
structural/text/archive semantic); generic testsuite/framework (reuses existing
proved supervisor, no repeat, no new framework); lost-memo/allowed-set errors
(exact set unions); nested PG escape; unbound `GIT_*`/lazy-fetch; source-helper
imports; premature advance (States pinned unchanged, no `advance-stage`).

## 8. Bounds

- Actual writer NOT executed; this review creates no candidate outputs, State
  changes, commits, or raw. Operation-only; no Human reapproval.
- Reused existing proved supervisor tests; no repeat run.
- Full hashes mechanical as above; no manual transcription.

## Next

Root may dispatch the exact pinned parent with exact pinned plan/input for one
W34 normal writer run (1200s, owned PG, preserved raw). After child, root/
independent checks actual rendered text in results vs reviewed input + accepted
claims before any stage report/advance.

## Correction addendum 2026-12-06 — plan-hash typo fixed

Prior version claimed `Full hashes mechanical, no manual typo`. That was an
overclaim: plan SHA was pinned as 63-char (missing one `3`) in this MD+machine.
Fixed mechanically to authoritative 64-char plan binding; source plan 10694B
unchanged, R2 unchanged, writer 0. See preserved snapshot
`independent-w34-writer-plan-review-orig-20261206T060000Z/` and
`independent-w34-writer-plan-review-correction-20261206.md` +
`-machine.json` + `w34-plan-pins-20261206.json`. Scope GO unchanged.
