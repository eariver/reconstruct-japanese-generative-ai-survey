# SP Selection validation execution — one attempt, PASS (report-only, no advance)

Root §14 binding: harness `a29ba856906bc91152c48cb3574904472e54a316b3f67510f0c4c6272fa4a891 /88665B`,
plan `exec-plans/SP-EXECUTE-20261125T173651Z.json` `49dc32049a1580716cbe7aee9c72506fb9a9195e0b2cb65b1e376476788d7904 /220106B`,
manifest `b0cc3104a34abdefc7317634e32699cc525da37b0b8111b23d10ce26ae036289 /195898B`,
real repo `.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work`
(deaa75b0e10189334eb30583b5fcc3878ff3b701 / e59 / 7aa6859c...).
Step `SP-EVIDENCE-REPORT-ONLY`, op `SP-stage-scaling-selection-r1` (exclusive marker, one attempt, no duplicates).

Invocation (exact, no overrides, no project spawn besides harness child):
`/usr/bin/python3 <harness> --plan <SP-plan> --step-id SP-EVIDENCE-REPORT-ONLY`
- Child argv (exact normal `-m`, cwd==repo-root, PYTHONPATH same, no --recorded-at/--config, no approve/advance):
  `['/usr/bin/python3', '-m', 'scripts.survey_stage_validation_v2', '--repo-root', '<real>', '--state', 'sources/SP-efficient-llm-2026/production-state.json', '--artifact', 'candidate-matrix=sources/SP-efficient-llm-2026/candidate-matrix-v2.json', '--artifact', 'candidate-selection=sources/SP-efficient-llm-2026/candidate-selection-v2.json', '--output', '<real>/sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json']`
  (Note: argv --output is ABS (repo + REL) resolving to same target as root literal REL `sources/.../stage-validation-scaling-selection-r1.json` since cwd==repo-root; prior SP PASS used REL form, same file. No TBD, exact module args, not from project import.)
- Child env (scrubbed): `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=<real>`, `HOME` preserved, `GIT_DIR/WORK_TREE/...` scrubbed, `GIT_CONFIG_NOSYSTEM=1/GLOBAL=/dev/null` for Git gate (child env per plan, no overrides).
- Child PID 1970835, PGID 1970835 (owned, pgid==pid, no unrelated kill), UTC start 2026-11-25T17:42:25.130475Z, UTC end 2026-11-25T17:44:55.589799Z, wall 150.45920085604303s monotonic (1200s deadline, TERM grace 5s not needed, no KILL, always reaped).
- Child exit 0, timed_out False, wrapper ok (never 124). Stdout 258B (report path), stderr 0B. Proc snapshot cmdline 717B matches argv (no unrelated).
- Harness wrapper exit 0 (completed; root decides PASS from report/fields, not harness exit alone).

Mandatory gate (AFTER marker, complete FULL776 + full 31, no skip/prefix/fallback):
- Toplevel == repo, HEAD deaa / parent e59 / tree 7aa (exact 40-hex, no prefix), diff name-only 2 files (stage + test), FULL776 776 unique paths sha64/bytes/modes match, non-sources clean (working==committed), ls-files batch modes + stage 2ecf.../test cd6dec... blobs match.
- Materials 31 exact (States/Profiles/CPs/completions/old SP + 8 refs + 14 outputs, all 64-hex, modes; SP-Profile uses entry-binding correct 64-char, NOT malformed 67-char R1 prose).
- Absences (own only, sequential): guards 2 + forward CPs 4 + own SP new target (7 total) absent pre; W34 new target NOT required (separate dispatch, no auto W34).
- No missing-ok/fallback/rehash-into-baseline. Any mismatch would STOP (none; GO).

Report (new, fresh, NOT re-pinned old e59):
- Path `sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json` (plus needed parent dirs, no other writes).
- Full SHA256 `09f843b53e04e1c6eb9a0ed7ac7c4a09f932bddd1bf46988c67cc187c4d65edf` / 1704B (old e59 SP report `e42455.../1704B` preserved unchanged, distinct).
- 12 fields PASS: `schema_version 2.0-rc1, check_id CORE_STAGE_CONTRACT, status PASS, issue_id SP-efficient-llm-2026, from_state EVIDENCE_REVIEWED, to_state SELECTION_COMPLETE, production_state 38a634... (4162B), production_profile aff05... (13748B correct 64-char), implementation_commit_sha deaa..., contract 8 keys (pipeline/quality/research/publication versions+sha), artifacts matrix 2f62... (239359B) / selection 4e68... (76603B), recorded_at 2026-11-25T17:42:25Z (CLI UTC default, no --recorded-at flag)`.
- Matches read-only checks (State/Profile/impl/artifacts/contract) + entry-binding full rows (audit_inner_match: audit declares 5 outputs+input, all match).

Preservation (no State advance claimed):
- Both States (W34 a858.../4162, SP 38a.../4266, still EVIDENCE_REVIEWED), Profiles, PREARCH CPs/completions, 8 refs, 14 products, old SP e59 report e424... all unchanged post (preserved_exact 31 post match, preserved_ok True). No reviews/checkpoint/advance, no source/harness edit, no W34 child (W34 new report absent), no source commit/network/Production/Human approval/reconstruct readback.
- Source post: FULL776 776/776 working match (no prefix, exact 64-hex) — actual source 775 + new test 776, expected count, no prefix. Non-sources clean (working==committed). No regular Data modification.

Scope (CPU/IO, no disk/speedup totals):
- Wall 150.459s monotonic (child) + gate/postchecks (<60s) < outer 1400s buffer (tool timeout, not child deadline). CPU/IO ranges: only snapshots available (proc cmdline 717B, stdout/stderr bytes, wall monotonic); no disk/throughput/speedup totals claimed (label snapshots only, no disk/speedup).

Raw evidence (unique, preserved even on SOURCE error — none here, PASS):
- Marker `markers/SP-stage-scaling-selection-r1.marker.json` (exclusive O_EXCL, one attempt, no retry/fresh-logdir).
- Raw dir `raw/SP-stage-scaling-selection-r1/` (10 files): `plan-copy.json`, `argv.json`, `env.json`, `harness-meta.json`, `mandatory-gate.json`, `child-stdout.bin` (258B), `child-stderr.bin` (0B), `child-record.json`, `post-inventory.json`, `RESULT.json` (wrapper ok, child 0, timed_out False, report_exists True, preserved_ok True, fields PASS).

No automatic next step. W34 prepared plan NOT authorized by this SP dispatch. Return root before ANY next.

Whole NOT_READY/DM021+022OPEN/audit unstarted/quality-adoption-savings OPEN.
