# Independent SP stage-validation plan review + advance-template source comparison

Scope: independent, read-only review only. SP report plan/parent and its DATA
preflight are reviewed for a GO decision; the advance observer is reviewed as a
non-executed template pending authentic SP report/reviews binding. No reconstruct
Git/status/log, source/runtime/validator/advance child, import, test, State/ref/
source edit, network, subagent, review-payload creation, or approval action was
performed. New review files only: this document and its machine JSON.

Authority read: `notes/rephase-1-draft-basis-scaling-repair-20261206/astra-repair-resolution.md`
§§15–18; `stage-validation-preparation-20261220T160900Z/stage-validation-preparation.md`
+ machine + `stage-validation-preparation-machine.json`; actual candidate source at
`.rephase-1-editorial-runtime/draft-basis-scaling-real-20261213T172251Z/candidate-work`.

## Mechanical pins (computed from bytes, not hand-copied)

- `parent_stage_validation_sp_v2.py`: 39294B, sha256 `16d9e140ca1f5c56e98f72c334d9bed2455b6d1df7e38d2c08b8fd7ecd4be47e` == plan `parent_sha256`/`parent_bytes`.
- `plan-SP-stage-validation-v2.json`: 17899B, sha256 `bf8e58c4d93589bf1a0ae815c5b1ecb6b049d365dccebf1a2a982bd0c4b6da7d` == DATA-01 `plan-sha256.txt`; no `TBD`/`TEMPLATE` field; `status` `EXECUTABLE_PARENT_SP_STAGE_VALIDATION_V2_PENDING_INDEPENDENT_AND_ROOT_GO_NO_CHILD_YET`; `recorded_at_policy` `RUNTIME_CAPTURED_AT_LAUNCH`; no `recorded_at` key (format-only `recorded_at_example`).
- `advance-observer-template-W34-SP.py`: 31186B, sha256 `16faaad00201bd9b81908983618c5bad0670baa0d7b7bc20e9426b71b789db37`.
- `plan-template-advance-W34-SP.json`: 8673B, sha256 `87845f4c036cdf562aa96368a40e243a45276d3da73e109b9c3a3d660577e2a5`; status `TEMPLATE_PENDING_ACTUAL_SP_REPORT_AND_AUTHENTIC_REVIEWS`.
- Guard `content_guard.py`: 19030B, sha256 `141f0093a2956994bcb4d89a0ebcb51203e1de23edf3d5512131af568c88ae13`; parent verifies SHA/bytes before import.
- Source777 manifest 195378B `873b84aa3965fee4f60ea4d84fec0c62a1a39f07684a418db6af092a8d9090c5`; old776 manifest 188236B `2d3407887f08090b9fee230c95624631fc0d0cc4de0624df3c617559e0fbad96`; link `old776_manifest_sha256` and old `source_identity.author_head` `deaa75b0e10189334eb30583b5fcc3878ff3b701` verified; gitonly 12008B `e97f2b83a92b144e9564f4ac31b0c1774e731773f4dabdba4fb7de0e2d02d755`.
- W34 input 40708B `41c1dd94673b87c8fa29d4e890525ab53fac5abd459bafe59993798e1e148281`; SP input 48299B `4ffea5978e941f1dec4815dd8e6cd4e583b8baf091dbd21255588f3a01ac9376`; all 13 W34 + 21 SP draft outputs match plan SHA/bytes/mode.
- Actual W34 report carry: `sources/2026-W34/orchestration/v2/stage-validation/draft-basis-scaling-draft-r1.json`, 4212B, sha256 `c786e0bd67258fe8caa2c34263b021adc98faebfeadb23797a8ffd598fba5b6c`, mode `0o664`, `recorded_at` `2026-12-20T15:46:27Z`; report 12-field shape, 12 artifacts, `production_state`/`production_profile`/`contract` also match W34 pre State; plan `w34_report_carry` matches exactly.
- States: W34 5084B `e3fe8037e2396733386a8bbf4da899b02b268260bf7754c6a98292658d8c19b3`; SP 5227B `12f404a71ed269923b2a8e7c412f1220243eecd322a800f0a51ee9ae3b49012f`; both ARCHITECTURE_ESTABLISHED/approved/drafting-synthesis/history 6.
- DATA-01 `summary.json` 337B `1761398ee85a29c29af4324ef80abb4c5df1209b4d75bfb6c3edaf7c0ca7d9b2`; `pre-inventory.json` 3566828B `e38475874f0b1d95e3cdc87398aa51cb63da50ea4a4c0dc218ec396c65e1ca74`, 12349 entries; `exclusive-marker.txt` `parent-stage-validation-SP DATA pid=182346 utc=20261220T160949Z`; `mode.txt` `DATA-PREFLIGHT-SAME-PREFLIGHT-NO-CHILD`; no real-argv/real-UTC/child files; real raw root absent.
- Source-read pins: `scripts/survey_agent_control_v2.py` 199521B `d801feb679c99d2ed8e52b83ed5aca5253ad695ea69eef90feb2e6727dacfe88`; `scripts/survey_stage_validation_v2.py` 113110B `cd0fa5c8a6a0cf590fe01ce5e067936effef0a995241c5dedb8fd4229bf06c3c`; config 19097B `95fe3c283f54b356c02ebcb4964eea02282c239c93d7c7e748f28001fb4d8dc8`; checkpoint schema 11682B `a1b97759c36174bb86567952f86729e5d06d4727a9fa0d26afa452cc085a5573`; State schema 7557B `774e5fac94855e58f7e16d6d698d54d4fd37d83aea01c3bbe6eea687094ba8bd`.

## SP report verification (GO)

- Executable plan invariants: 20 report artifacts (synthesis-input/result + 9 paired `draft-package:`/`draft-result:` packages), expected package IDs p1…p9 all present in actual SP Architecture/draft results; 21 SP outputs include interactive input outside report map; 12 W34 report-carry matching actual report; 1 allowed new output = SP report only; pre expected 12349, post expected 12350; output and both canonical `ARCHITECTURE_ESTABLISHED.json` checkpoints absent; pre counts and absence verified in DATA-01 inventory (`pre-inventory.json` 12349, carry included, SP report/checkpoints absent).
- Shared preflight: DATA and REAL both call the same `parent_preflight` (no project import); DATA branch writes no child time/argv and verifies real raw absent; actual DATA-01 summary shows head `4daf…`, physical 12349, 34 outputs present, W34 carry ok, SP report absent, States approved, source retention ok, real raw absent. All pinned paths/hashes/bytes/modes, 8 Gates, memo, inputs, 34 outputs, Git refs/config/HEAD/tree counts and gitonly absence were checked in that shared preflight.
- Real launch UTC: `_run_child_and_postcheck` captures one `launch_utc = utc_dashed()` immediately before writing `real-argv.json` + `real-UTC.txt` + `real-UTC-captured.txt` and before the supervised Popen; postcheck requires saved `--recorded-at` == saved captured UTC == report `recorded_at` (plan prepared time is never sent). DATA branch never executes this code.
- Deadline/termination: parent invokes `guard.run_supervised(argv, repo_root, env, 1200, raw_root, "000-top-child", 5, new_session=True)`; guard creates an owned session/process group, waits 1200s, sends SIGTERM to the child PGID, waits 5s, then SIGKILLs the group and reaps; timeout/exit/pid/pgid/wall and raw stdout/stderr are persisted; any timeout/nonzero/postcheck failure stops preserving raw with no retry/repair/cleanup.
- Post comparison/write allowance: SP parent full pre/post walk verifies only `allowed_new_outputs` (SP report) appears post; all pre files (W34 report carry, 34 Draft outputs, both States, old Gates, memo, inputs, source files) retain same SHA/mode; exact 45 gitonly absent; HEAD/refs/config/bare unchanged; both checkpoints absent; child CLI is `python3 -m scripts.survey_stage_validation_v2 --repo-root <abs> --state <rel> --artifact NAME=PATH ×20 --output <SP report> --recorded-at <launch UTC>`; report shape exact 12 keys with `CORE_STAGE_CONTRACT`/`PASS`, ARCHITECTURE_ESTABLISHED→DRAFT_COMPLETE, issue/HEAD, 20 names/paths/live SHA, captured UTC.
- Non-blocking observations: parent report postcheck validates the exact 12-field key set and identity/from-to/head/recorded_at/artifacts, but does not separately assert the values of `production_state`, `production_profile`, or `contract` (normal validator generates these; bound advance template does verify them before advancing). The plan-status alert branch rejects only the legacy exact `TEMPLATE_PENDING_W34_REPORT` string; the current plan is already bound/executable with actual carry, so this does not block this GO.

**Verdict for SP report only: GO_FOR_EXACT_SP_DRAFT_REPORT_V2** — execute exactly
`parent_stage_validation_sp_v2.py` + `plan-SP-stage-validation-v2.json` after
Root dispatch; no advance/State/source/report carry change.

## Advance template comparison to actual CLI/schemas (pending binding, not executed)

- CLI parser check: template command places global `--repo-root` before literal
  `advance-stage`, passes `--state`, 12/20 `--artifact NAME=PATH`, `--reviews`,
  `--summary`, with no `--recorded-at` (actual CLI uses `_now()` UTC) and no
  `--implementation-sha` (actual uses `git rev-parse HEAD` on candidate-work, 4daf).
  Matches `survey_agent_control_v2.py:3461-3473,3509-3522`; summary nonempty and
  artifact parse root-relative filters align.
- Review loader check: template `KINDS` exactly matches actual `REVIEW_KINDS`
  (`DETERMINISTIC/AGENT_RESEARCH/AGENT_EDITORIAL/AGENT_VISUAL`); allowed fields,
  unique nonempty check_id, nonempty executor/evidence, deterministic required
  `result_path`, agent absent/None result_path, normalized `status: PASS`,
  deterministic `result {path,sha256}`, exactly one deterministic
  `CORE_STAGE_CONTRACT` pointing to the actual report, and summary match actual
  `_load_reviews` / `_validate_core_stage_report`. Note binding must use one of
  those four kinds (not `AGENT_SEMANTIC` from quality-review config) and no
  caller `status`; CORE `result_path` should be exact repo-relative `report_rel`.
- Report/checkpoint schema check: template verifies 12 report fields, issue/status/
  from/to/head, valid UTC Z recorded_at, pre State pin, profile/contract equality,
  12/20 exact name/path/live-SHA artifacts incl synthesis pair; checkpoint exact
  11 keys, identity, `checkpoints ["draft"]`, recorded_at ISO Z, implementation
  `{repository_commit_sha: 4daf, orchestrator_version: cfg}`, contract equality,
  artifacts == report rows, reviews == normalized input, summary match. Aligns
  with actual `build_stage_checkpoint`, checkpoint schema (`additionalProperties:false`,
  draft contains synthesis pair), and `_validate_core_stage_report`.
- State/history/control check: template requires pre State pin, pre optional
  provenance draft null, pre machine checkpoint draft pending; post State diff
  exactly `lifecycle_state DRAFT_COMPLETE`, `machine_checkpoints.draft passed`,
  `checkpoint_provenance.draft` = canonical checkpoint authority `{path,sha256}`,
  history +1 exact row from ARCHITECTURE_ESTABLISHED to DRAFT_COMPLETE with CP
  recorded_at + 4daf, `next_action` derived from config = 
  `stage:reader-publication-validation`, `terminal_reason` None, both Human gate
  fields unchanged approved/pending, and all other State keys/files unchanged.
  Matches actual `advance_with_checkpoint`, `refresh_state_control`, State schema,
  and `validate_agent_state` (note State.implementation remains initialization
  provenance `480…`, not changed by advance). W34-then-SP ordering check
  (both checkpoints absent pre-W34; W34 checkpoint present and SP absent pre-SP;
  each only its own State+checkpoint) matches separate normal transitions and
  other-edition preservation.
- Supervisor check: guard SHA/bytes pre-import; scrubbed env; independent
  `.git`/bare without commondir/alternates; read-only Git refs/config/HEAD/tree
  and gitonly absence; exclusive raw per edition; 1200s owned session TERM5/
  KILL/wait/reap via shared guard; full inventory pre/post; STOP/no retry.
- Needed changes before binding: template code is aligned with current CLI and
  State/history/CP schemas; no source/CLI/schema code change is required. Bind
  actual SP report bytes+sha256, authentic W34/SP review payload repo-relative
  paths+sha256 with valid rows (written inside candidate-work before dispatch and
  preserved by inventory), root summaries, and non-`TEMPLATE` plan status.
  Non-blocking hardening note: unlike the SP report parent, template's inventory
  verifies before/after equality plus pinned State/report/reviews/artifacts but
  does not re-anchor every pre-existing worktree file to source777/Git tree
  before the child; if strict baseline revalidation is required, add it or confirm
  candidate-work unchanged since SP report dispatch. No live review payload was
  created and template remains non-executable until bound.
