# Independent real Selection validation review — SP + W34 report-only on deaa

Reviewer: fresh independent actual-outcome/source reviewer, not author/operator/root.
Scope: read-only. No project imports/runtime/validators/tests/network/source-State writes/subagents.
Stdlib hash/JSON only for independent recomputation. Readonly Git only in explicit new real repo
for HEAD/parent/tree/author (no reconstruct readback, no status/log of reconstruct HEAD).
No `ps` broad search; PIDs taken from recorded raw only (owned PGID==PID already recorded, no kill).
No Human readback.

Read:
- `astra-repair-resolution.md` §§14–16 FULL (§14 SP dispatch, §15 SP-received/W34 dispatch with 4162 prose qual, §16 both-received/forward-prep)
- `execution-harness-20261125T113314Z/independent-harness-review.md` + machine v3 `GO_TO_SEPARATE_ROOT_EXECUTE`
  (harness `a29ba856…/88665B`, manifest `b0cc3104…/195898B`, RO plans, GO2, KILL proven)
- `execution-harness-20261125T113314Z/exec-plans/SP-EXECUTE-20261125T173651Z.json`
  `49dc32049a1580716cbe7aee9c72506fb9a9195e0b2cb65b1e376476788d7904/220106B`
- `execution-harness-20261125T113314Z/exec-plans/W34-EXECUTE-20261125T173651Z.json`
  `469d8099243df46a3536cf214e48aee99e5ac28c08445f20b37bd29872e514cf/220006B`
- `exec-plans/SP-EXECUTION-RESULT-20261125T174600Z.md` + machine,
  `exec-plans/W34-EXECUTION-RESULT-20261125T180500Z.md` + machine
- `raw/SP-stage-scaling-selection-r1/{plan-copy,argv,env,harness-meta,mandatory-gate,child-record,post-inventory,RESULT}`
  + `child-stdout.bin 258B / child-stderr.bin 0B`
- `raw/W34-stage-scaling-selection-r1/{plan-copy,argv,env,harness-meta,mandatory-gate,child-record,post-inventory,RESULT}`
  + `child-stdout.bin 245B / child-stderr.bin 0B`
- `markers/SP-stage-scaling-selection-r1.marker.json`,
  `markers/W34-stage-scaling-selection-r1.marker.json` (2 total, no retry/fresh-logdir)
- `preflight-setup/full776-expected-manifest-20261125T121223Z.json`
  `b0cc3104a34abdefc7317634e32699cc525da37b0b8111b23d10ce26ae036289/195898B`
- `implementation-20261124T160612Z/final-full25-20261125T113138Z/{README,source776manifest.json,machine.json}`
- Actual new real `.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work`
  working bytes only (reports/States/Profiles/Matrix/Selection/14 products/old-SP report/source776 spot + full776 recompute)

## Verdict

**Reports VALID for normal checkpoint-advance preparation, pending genuine R2 review transport + root dispatch.
No real stage advance, no HUMAN PASS, no Production/R4/semantic-body approval.**

Both `stage-validation-scaling-selection-r1.json` reports are fresh normal `CORE_STAGE_CONTRACT PASS`
from `EVIDENCE_REVIEWED` toward `SELECTION_COMPLETE` on frozen deaa, with complete source/material gates,
exclusive markers, 1200s owned-group deadline, exit0/wrapper-ok/not-timed-out. They do not themselves
advance State, create checkpoints/guards, or constitute Human approval. Forward `advance-stage`
remains separate root dispatch after genuine R2 substantive review/dossier transport.

## 1. Frozen identity pins (independently recomputed, not copied)

- Real repo: `.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work`
- Source HEAD `deaa75b0e10189334eb30583b5fcc3878ff3b701`,
  parent `e59fa9bc5f323a640fd922412de7757e60eb5944`,
  tree `7aa6859c75655495f406f6fb345151ae840b8295`
  (readonly `git log -1` in real repo only; toplevel == real repo; no reconstruct readback)
- Source commit author/committer `eariver <yuahykw@gmail.com>` (inherited repo identity).
  Per root §10 the true operator actor is General, not Human approval. No amend/empty/bypass;
  no ordinary reconstruct Commit/Push implied. Do not label Human-authored/approved.
- Harness `operation-harness.py` `a29ba856906bc91152c48cb3574904472e54a316b3f67510f0c4c6272fa4a891/88665B`
  (`sha256sum` + `wc -c` match §§14–15 binding)
- FULL776 expectation `b0cc3104a34abdefc7317634e32699cc525da37b0b8111b23d10ce26ae036289/195898B/776 unique`
- SP EXECUTE plan `49dc32049a1580716cbe7aee9c72506fb9a9195e0b2cb65b1e376476788d7904/220106B`,
  W34 EXECUTE plan `469d8099243df46a3536cf214e48aee99e5ac28c08445f20b37bd29872e514cf/220006B`
- Stage `scripts/survey_stage_validation_v2.py` `c4176599c99eddef980638d9c769dc452cfb42b7a333b855c6c08bab44c1adc8/111759B`
  git blob `2ecf8271f64e59cddf1b0e818e9caf75b8544079/100644` (working `0o664`)
- Test `tests/test_stage_validation_scaling_v2.py` `b3543b7efc3dce1b9788d5608b29751a4f2df9a0f7993561d467f04e82b131fd/60784B`
  git blob `cd6dec38aaeeced61bcbd62f58fabf2b6ebbcc4f/100644` (working `0o664`)
- Expected chain: frozen 775 baseline `aa54944ff032450fc4cb5701668c6b5ad01a53b3000c73b078292ac27bcbdb15/187642B`
  + approved 2-file delta above = 776. `diff --name-only parent HEAD` exactly those 2 files.
  Correct `d591` corrigendum holds: e59 parent is `3231a0c280287411513bba359f4d3d2b6703d591`,
  not f591 prose. Old files preserved, no ref change on confirmed d591 HEAD.

## 2. Execution evidence — one attempt each, no retry

SP (`SP-stage-scaling-selection-r1`, step `SP-EVIDENCE-REPORT-ONLY`):
- Child argv exact normal `-m scripts.survey_stage_validation_v2 --repo-root <real> --state sources/SP-efficient-llm-2026/production-state.json --artifact candidate-matrix=… --artifact candidate-selection=… --output <real>/sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json`
  (ABS output resolves to same repo-local REL since cwd==repo-root; prior REL form same file; no `--config/--recorded-at/approve/advance`)
- cwd == real repo, `PYTHONPATH==cwd`, `PYTHONDONTWRITEBYTECODE=1/GIT_NO_LAZY_FETCH=1/GIT_OPTIONAL_LOCKS=0`,
  scrubbed `GIT_DIR/WORK_TREE`, `GIT_CONFIG_NOSYSTEM=1/GLOBAL=/dev/null` for gate; HOME preserved
- Child PID 1970835, PGID 1970835 (owned, pgid==pid), UTC 2026-11-25T17:42:25.130475Z → 2026-11-25T17:44:55.589799Z,
  wall 150.45920085604303s monotonic (1200s deadline, TERM 5s grace not needed, no KILL, always reaped)
- Child exit 0, `timed_out false`, wrapper `ok` (never 124). Stdout 258B (report path), stderr 0B.
  Proc snapshot `cmdline_len 717` matches argv. Harness wrapper exit 0 (completion only; PASS decided from report/fields).
- Mandatory gate AFTER exclusive O_EXCL marker: toplevel==repo, HEAD/parent/tree exact 40-hex, diff 2 files,
  FULL776 776 working + 776 committed modes match, `2ecf/cd6dec` blobs match, non-sources clean (`-- . :!sources/`),
  material 31 exact, absent 7 (2 guards + 4 forward CPs + own SP new target; W34 new NOT required).
  No missing-ok/fallback/prefix/rehash. RESULT `preserved_ok true`, `fields PASS`.

W34 (`W34-stage-scaling-selection-r1`, step `W34-EVIDENCE-REPORT-ONLY`):
- Child argv exact normal `-m … --state sources/2026-W34/production-state.json --artifact candidate-matrix=… --artifact candidate-selection=… --output <real>/sources/2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json`
- Same cwd/PYTHONPATH/env scrub/deadline 1200s/grace 5s, no overrides
- Child PID 1976963, PGID 1976963 (owned, pgid==pid), UTC 2026-11-25T17:49:00.048840Z → 2026-11-25T18:03:27.576516Z,
  wall 867.5275470810011s monotonic (<1200s, no KILL, reaped; outer tool 1400000ms buffer, not child deadline)
- Child exit 0, `timed_out false`, wrapper `ok`. Stdout 245B, stderr 0B. Proc `cmdline_len 665` matches argv.
- Mandatory gate AFTER marker: same FULL776/31/absent rule, own 7 absent (2 guards + 4 CPs + own W34 new target;
  SP new NOT required absent — SP new legitimately exists post-SP; correct sequential per §15).
  Pre-conditions verified: SP child0/wrapper-ok + SP new `09f843…` preserved pre-W34 (readonly, not edited into frozen plan);
  old SP e59 `e42455…` preserved. RESULT `preserved_ok true`.

Markers/raw:
- `markers/` exactly 2: `SP-stage-scaling-selection-r1.marker.json` + `W34-stage-scaling-selection-r1.marker.json`,
  each exclusive O_EXCL with matching plan SHA/head/tree. No duplicates, no fresh-logdir retry, no timeout extension.
- `raw/SP-…/` and `raw/W34-…/` each 10 files: `plan-copy/argv/env/harness-meta/mandatory-gate/child-stdout/child-stderr/child-record/post-inventory/RESULT.json`.
  `harness-meta` binds `a29ba856…/88665B` + plan SHA. `mandatory-gate` records `776/776/776/31/7` + `deaa/e59/7aa`.
  No network/source mutation beyond the one owned report + needed parent dirs per op.

## 3. Report validation — independently hashed, 12 fields each

SP new `sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json`:
`09f843b53e04e1c6eb9a0ed7ac7c4a09f932bddd1bf46988c67cc187c4d65edf/1704B`
(independent `hashlib.sha256` + `len` match RESULT `post.sha256/size/hashed_bytes`).

W34 new `sources/2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json`:
`63397a98bdf1febaab471bef1212c109e606778ed9b91a577b4b06d171649da3/1639B`
(independent match).

Each has exactly 12 fields (order-free set):
`schema_version/check_id/status/issue_id/from_state/to_state/production_state/production_profile/implementation_commit_sha/contract/artifacts/recorded_at`.

- `schema_version 2.0-rc1`, `check_id CORE_STAGE_CONTRACT`, `status PASS`
- `issue_id` SP `SP-efficient-llm-2026` / W34 `2026-W34`
- `from_state EVIDENCE_REVIEWED`, `to_state SELECTION_COMPLETE`
- `production_state` SP `38a6341107a401128d32537cda101321b42b5ec9088d07baba43b2adc4014bde`
  (working `4266B` match), W34 `a8586351b096fda65793dfc20604fae9404f9e9ea06e164c3b9f9c72b576e47d`
  (working `4162B` match); paths are repo-local `sources/…/production-state.json`
- `production_profile` SP `aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45/13748B`,
  W34 `2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1/2371B`
- `implementation_commit_sha deaa75b0e10189334eb30583b5fcc3878ff3b701` both
- `contract` 8 keys both: `pipeline_contract_version/sha + quality_contract_version/sha + research_profile_version/sha + publication_profile_version/sha`
  (SP pipeline `3adfbda2…`, quality `b5b955d5…`, research `0f575e6d…`, publication `a6859559…`;
   W34 pipeline same `3adfbda2…`, quality same `b5b955d5…`, research `666f8a06…`, publication `99adff93…`;
   per-issue research/publication divergence expected; no contract override/advance flag)
- `artifacts` exactly 2 both: `candidate-matrix` + `candidate-selection` with repo-local paths + full 64-hex SHAs
  SP matrix `2f62e2a82af38ce0d8d9eaa405399a1b24df5b70d62a9872f3d5aa8549d81a8b/239359B`,
  SP selection `4e6884d6bb8e8f5ca92b3344501687b686cd6355a65de69dfc98a9ab2e262a1f/76603B`,
  W34 matrix `f4469c85b819d8436d37eecbaac68e07551e4942f0d86f124e6b6469480261af/683098B`,
  W34 selection `f3a5000fe3c5370ae0768dc993f28fc3c64d9086ead566427728a1a6ff39a030/375063B`
  — each independently hashed working-file match and equal to `preserved_exact` expected rows from R2/current-root-derived plan
  (expected-vs-R2 authority rests on recorded setup derivation per v3 review; working-vs-expected verified here, not re-audited line-by-line)
- `recorded_at` SP `2026-11-25T17:42:25Z`, W34 `2026-11-25T17:49:00Z` (CLI UTC default, no `--recorded-at` flag; matches child UTC start second)

Operator prose correction: SP `production-state.json` is `4266B`, not the `4162B` mistakenly written in SP return prose.
W34 State is `4162B`. The reports themselves contain only `path/SHA`, no byte-count field, so report fields are unaffected.
Independently recomputed here; no typo copied. Root §15 qual stands.

No `status` invention, no Human approval, no checkpoint write in reports. Review text remains DATA until normal checkpoint validation/advance.

## 4. Preservation — no advance claimed

- Both States still `EVIDENCE_REVIEWED` (`lifecycle_state EVIDENCE_REVIEWED`, `target_gate ARCHITECTURE_REVIEW`,
  `next_action stage:selection`, `machine_checkpoints.selection pending/architecture pending`,
  `human_gates architecture_review/ publication_preview pending`): SP `38a634…/4266B`, W34 `a858…/4162B`
  independently hashed match before/after expected 31.
- No forward checkpoints: `…/checkpoints/EVIDENCE_REVIEWED.json` + `SELECTION_COMPLETE.json` absent for both issues (4 total).
  No guards: `…/acceptance-revision.guard.json` absent for both issues (2 total).
  Absent sets are sequential per-plan (own new target only), not coupled across SP/W34.
- 14 generated products unchanged (7 per issue: matrix/selection/architecture/summary/attention/input/audit):
  all 14 independently hashed match expected full 64-hex + byte counts (e.g. W34 matrix `f4469c…/683098`,
  SP matrix `2f62e2…/239359`, etc.; full list in machine `fourteen_ok`).
- Old SP e59 report `prior-reader-selection-r1.json` `e42455130c8c68f5ca8975e521d0b32e4e1b31a6eb7ef5bbf53dc5907e66bd4f/1704B`
  preserved unchanged (before/after match; distinct from new `09f843…/1704B`).
  SP new `09f843…` preserved unchanged through W34 (before/after match in W34 RESULT).
- Only new reports + needed parent dirs + packet logs written. No reviews/checkpoint/advance, no source/harness/plan edit,
  no State/Profile repin, no reseed, no Production/network/reconstruct readback.

## 5. Source FULL776 — actual vs expected (all, not just 2)

Independent stdlib recomputation over real worktree vs `full776-expected-manifest-20261125T121223Z.json`:
`776/776` working `sha256+bytes+physical_mode` match, 0 mismatch/missing.
`physical_mode 0o664` vs `git_mode 100644` consistent. Stage/test rows match §1 pins.
`intended_total 776`, `source_full776_unique 776`, `full776_working_ok 776`, `full776_committed_ok 776` in gates.
Committed-mode inference via `ls-files --stage` batch + `status --porcelain -- . :!sources/` clean
(sources/* deltas are inherited real-material `M/??`, correctly excluded from source gate per implementation README;
 material authority is working-hash vs expected, verified here).
Other 774 base files unchanged vs e59 except the approved 2 (per `final-full25` `other_774_unchanged` + `diff --name-only` 2 files).
`2ecf8271…/cd6dec38…` index blobs match working files.

Existing-code context: prior real-material context (e59 SP ~840s bounded PASS no advance; W34 ~1250s tool kill no report)
vs new deaa context (SP 150.459s, W34 867.527s both PASS) is a new-context source-completion observation only.
Not a controlled speedup/net-savings measurement, not an R4 audit, not a semantic body review.
`source21`/`AG`-era exact-timing guarantee is not claimed; report readonly, cause is bounded repair completion in new context.
NetSavings UNKNOWN, quality/semantic-body review OPEN.

## 6. Process / bounds

- Deadline code: `deadline_s 1200.0`, `grace_s 5.0` in argv/RESULT for both; walls 150.459s + 867.527s <1200s + gate/postchecks (<60s) < outer 1400s buffer.
  Outer allowance is not the child deadline. No timeout extension, no fallback invocation, no `shell=True`.
- PIDs/wrapper: SP 1970835 exit0/timed_out-false/wrapper-ok, W34 1976963 exit0/timed_out-false/wrapper-ok.
  `owned true`, `pgid==pid`, `kill_sent_utc null`, `term_sent_utc null`. No retry markers; `markers/` count 2.
- No project imports/runtime/validators/tests execution by reviewer; no network/source/State mutation except the two
  operator-owned reports already recorded.Reviewer performed stdlib `hashlib/json` reads + readonly `git log/ls-tree/status`
  in real repo only; no `git clean/reset/fetch`, no config/HOME change, no kill.
- Exact coverage: this review covers report-only validity + source/material/preservation/process gates for the two
  `stage-validation-scaling-selection-r1.json` reports. It does not cover forward `advance-stage`,
  Selection/Architecture substantive review transport, CURRENT proof, complete DIRECT409 packaging, affected regressions,
  or R4. Whole `NOT_READY/DM021+022OPEN/audit unstarted/quality-adoption-savings OPEN`.

Human Commit Point — stop; ordinary Commit/Push Human-owned. No automatic next step.
