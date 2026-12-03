# W34 Selection validation execution — one attempt, PASS (report-only, no advance)

Root §15 binding (W34 ONLY, one attempt): harness `a29ba856906bc91152c48cb3574904472e54a316b3f67510f0c4c6272fa4a891 /88665B`,
plan `exec-plans/W34-EXECUTE-20261125T173651Z.json` `469d8099243df46a3536cf214e48aee99e5ac28c08445f20b37bd29872e514cf /220006B`,
manifest `b0cc3104a34abdefc7317634e32699cc525da37b0b8111b23d10ce26ae036289 /195898B`,
real repo `.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work`
(deaa75b0e10189334eb30583b5fcc3878ff3b701 / e59 / 7aa6859c...).
Step `W34-EVIDENCE-REPORT-ONLY`, op `W34-stage-scaling-selection-r1` (exclusive marker, one attempt, no duplicates, no retry/fresh-opID).

Pre-conditions verified (stdlib, no project spawn, separate from frozen plan):
- 3 artifact hashes match §15 (harness/plan/manifest above).
- SP child finished (exit 0/wrapper ok, 150.459s) + new SP report `09f843b53e04e1c6eb9a0ed7ac7c4a09f932bddd1bf46988c67cc187c4d65edf /1704B` preserved pre-W34 (readonly observation, separate from frozen plan; do NOT edit plan to include 09f).
- Old SP e59 report `e42455.../1704B` preserved. SP State 4266B (not 4162B operator prose in SP return; report path/SHA itself correct, no State byte-count field, no edit bound SP plan/harness).
- New real copy deaa/e59/7aa same (harness gate re-verified). W34 plan requires only own new target absent (7: guards 2 + forward CPs 4 + own W34 new target), NOT SP new target (SP new exists legitimate prior authorized output — correct sequential).

Invocation (exact, no overrides, no project spawn besides harness child):
`/usr/bin/python3 <harness> --plan <W34-plan> --step-id W34-EVIDENCE-REPORT-ONLY`
- Child argv (exact normal `-m`, cwd==repo-root, PYTHONPATH same, no --recorded-at/--config, no approve/advance; not from project import):
  `['/usr/bin/python3', '-m', 'scripts.survey_stage_validation_v2', '--repo-root', '<real>', '--state', 'sources/2026-W34/production-state.json', '--artifact', 'candidate-matrix=sources/2026-W34/candidate-matrix-v2.json', '--artifact', 'candidate-selection=sources/2026-W34/candidate-selection-v2.json', '--output', '<real>/sources/2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json']`
  (Note: argv --output is ABS (repo + REL) resolving to same target as root literal REL `sources/...` since cwd==repo-root; prior pattern used REL form, same file. Exact, no TBD.)
- Child env (scrubbed, no overrides): `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=<real>`, `HOME` preserved, `GIT_DIR/...` scrubbed + `GIT_CONFIG_NOSYSTEM=1/GLOBAL=/dev/null` for Git gate.
- Child PID 1976963, PGID 1976963 (owned, pgid==pid, no unrelated kill), UTC start 2026-11-25T17:49:00.048840Z, UTC end 2026-11-25T18:03:27.576516Z, wall 867.5275470810011s monotonic (1200s deadline, TERM grace 5s not needed, no KILL, always reaped; outer tool 1400000ms buffer, not child deadline).
- Child exit 0, timed_out False, wrapper ok (never 124). Stdout 245B (report path), stderr 0B. Proc cmdline 717B matches argv.
- Harness wrapper exit 0 (completed; root decides PASS from report/fields).

Mandatory gate (AFTER marker, complete FULL776 + full 31, no skip/prefix/fallback):
- Toplevel==repo (.git regular independent dir, no alternates/commondir, no parent reconstruct fallback), HEAD deaa / parent e59 / tree 7aa (exact 40-hex), diff name-only 2 files, FULL776 776 unique paths sha64/bytes/modes match, non-sources clean (working==committed), ls-files batch modes + stage 2ecf.../test cd6dec... blobs match.
- Materials 31 exact (States/Profiles/CPs/completions/old SP + 8 refs + 14 outputs, all 64-hex, modes; SP-Profile correct 64-char, NOT malformed 67-char).
- Absences 7 own (guards 2 + forward CPs 4 + own W34 new target); SP new target NOT required absent (exists legitimate). No missing-ok/fallback/rehash.
- Any mismatch would STOP (none; GO).

Report (new, fresh, machine-generated full hash, NOT prefix):
- Path `sources/2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json` (plus needed parent dirs, no other writes).
- Full SHA256 `63397a98bdf1febaab471bef1212c109e606778ed9b91a577b4b06d171649da3` / 1639B.
- 12 fields PASS: `schema_version 2.0-rc1, check_id CORE_STAGE_CONTRACT, status PASS, issue_id 2026-W34, from_state EVIDENCE_REVIEWED, to_state SELECTION_COMPLETE, production_state a8586351.../4162 (W34 State correct 4162B), production_profile 2a8c.../2371, implementation_commit_sha deaa..., contract 8 keys (pipeline/quality/research/publication versions+sha), artifacts matrix f4469c85.../683098 + selection f3a5000f.../375063 (actual full, match 14 outputs, not prefix), recorded_at 2026-11-25T17:49:00Z (CLI UTC default)`.
- Matches read-only checks (State/Profile/impl/artifacts/contract) + entry-binding full rows.

Preservation (no State advance claimed, no checkbox/advance):
- Both States (W34 a858.../4162, SP 38a.../4266, still EVIDENCE_REVIEWED), Profiles, PREARCH CPs/completions, 8 refs, 14 products, old SP e59 report e424.../1704 + new SP 09f.../1704 all unchanged post (preserved_exact 31 post match + new SP 09f before/after match, separate from frozen plan; preserved_ok True). No reviews/checkpoint/advance, no source/harness/plan edit, no retry/fresh-opID/timeout extension, no HumanGate/SourceCommit/Network/Production/reconstruct readback.
- Source post: FULL776 776/776 working match (no prefix, exact 64-hex) — actual 775 + new test 776, expected count, no prefix. Non-sources clean. No regular Data modification.
- Only W34 new report + parents + raw logs written (SP new report pre-existed legitimate, unchanged).

Scope (CPU/IO, no disk/speedup totals):
- Wall 867.527s monotonic (child) + gate/postchecks (<60s) < outer 1400s buffer. Prior W34 blocked >1200s (tool kill 1250s, exit 124) with old code; new bounded wall 867s is actual observation, NOT controlled speedup/net-savings measurement (label snapshots only, no disk/speedup totals).
- CPU/IO ranges: only snapshots available (proc cmdline, stdout/stderr bytes, wall monotonic); no disk/throughput totals.

Raw evidence (unique, preserved even on SOURCE error — none here, PASS):
- Marker `markers/W34-stage-scaling-selection-r1.marker.json` (exclusive O_EXCL, one attempt) + `markers/SP-stage-scaling-selection-r1.marker.json` (prior SP, preserved, no W34 coupling).
- Raw dir `raw/W34-stage-scaling-selection-r1/` (10 files): plan-copy, argv, env, harness-meta, mandatory-gate, child-stdout/stderr, child-record, post-inventory, RESULT.json (wrapper ok, child 0, timed_out False, report_exists True, preserved_ok True, fields PASS).
- SP marker/raw preserved (no overwrite, no fresh logdir pretend-genuine).

No automatic next action. W34 prepared plan was authorized by this §15 dispatch only; no further dispatch implied. Return root; NO next actions.

Whole NOT_READY/DM021+022OPEN/audit unstarted/quality-adoption-savings OPEN.
