# Independent operation-harness review v3 — preflight COMPLETE, execute NOT authorized here

Reviewer: fresh independent OPERATION-HARNESS reviewer, not author/root.
Scope: read-only. No Git execution, no runtime/project imports/network/source
changes/subagents by reviewer. Stdlib-readable JSON/hash comparison only via
read/grep of recorded files. No project execution by reviewer. Prior v1
BLOCKED review (B1/B2) preserved as history below; this v3 review assesses
§§11–12 corrections only.

Read:

- `../astra-repair-resolution.md` §§9–12 FULL (esp §12 FULL776 + full material + sequential + exact argv)
- `operation-harness.py` v3 1790 lines / 88665B / `a29ba856906bc91152c48cb3574904472e54a316b3f67510f0c4c6272fa4a891` (v1 1229/55106/d8f417 in `snapshot-v1-*/`)
- `preflight-setup/full776-expected-manifest-20261125T121223Z.json` 195898B / `b0cc3104a34abdefc7317634e32699cc525da37b0b8111b23d10ce26ae036289` (776 unique)
- `preflight-plans/SP-READONLY-preflight-20261125T123110Z.json` 220190B / `3c66dcae2db19dfbca389984cb22fa5f5143a8b2addc2dcc549dd3b97309d6a6`
- `preflight-plans/W34-READONLY-preflight-20261125T123110Z.json` 220090B / `01d019260578957532c0f6a7bcef51b5b4cb28101a95bcc546a1918a0a8dc919`
- `preflight-raw/preflight-sp-r1-20261125T123110Z/{RESULT,mandatory-gate,harness-meta,plan-copy}.json` GO
- `preflight-raw/preflight-w34-r1-20261125T123110Z/RESULT.json` GO
- `preflight-markers/*.preflight.json` (2 v3 GO; no 123038Z marker — admission refusal, correct)
- `raw-selftests/selftest-20261125T122807Z/SELFTEST-SUMMARY.json` 6/6 authority (T1 ok/0, T2 3, T3 term/-15 ~2s, T4 refusal, T5 fail-closed, T6 kill/-9 ~7s)
- `markers/` empty (0 entries — no execution consumed)
- `operation-harness-machine.json`, `preflight-setup/setup-identity-20261125T121223Z.json`, `operation-plan-TEMPLATE.json`

Approved epoch (bound, real copy exists, no project exec yet):

- source `deaa75b0e10189334eb30583b5fcc3878ff3f701`, parent `e59fa9bc5f323a640fd922412de7757e60eb5944`, tree `7aa6859c75655495f406f6fb345151ae840b8295`
- new real path `.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work`
- stage `c4176599c99eddef980638d9c769dc452cfb42b7a333b855c6c08bab44c1adc8`/111759, test `b3543b7efc3dce1b9788d5608b29751a4f2df9a0f7993561d467f04e82b131fd`/60784

## Verdict

No blockers in v3 scope. Preflight COMPLETE.

**GO_TO_SEPARATE_ROOT_EXECUTE — after immutable EXECUTE plans prepared + root review. YOU (reviewer) do NOT authorize project execution.**

Meaning: harness v3 + FULL776 + full-31 + sequential + exact-argv gates and actual RO preflight GO2 are confirmed. Real `python -m` SP/W34 execution requires a separate immutable §12 EXECUTE artifact (plan_kind EXECUTE, authorized true, same gate) plus root review/dispatch. No project command is authorized by this review.

## B1 closure — mandatory full gate implemented, no prefix/skip

- `mandatory_source_material_gate` is ALWAYS-run, no skip flag. Requires explicit toplevel, full 40-hex HEAD/parent/tree `==` (never prefix/observed-as-expected/missing-ok/fallback/rehash), `intended_total==776`, `source_full776` 776 unique 64-hex sha/bytes/git-mode/physical-mode, `expected_diff_name_only` exact 2 files, working 776 sha/bytes/physical + symlink refusal, non-sources clean, `ls-files --stage` batch modes, stage/test blobs (`2ecf8271…`/`cd6dec38…`), material `preserved_exact` 31 full 64-hex, `must_be_absent` list. Any `sized_prefix_outputs`/`material_inventory`/`file_pins`/TBD refuses. Verified by read of gate code + grep (no `sized_prefix` branch left in real/preflight; old v2 `sized_prefix` only in superseded history).
- `.git` regular independent dir (`lstat`, not symlink, no `alternates`/`commondir`) checked BEFORE any Git; toplevel `==` explicit repo path prevents reconstruct fallback. Read-only Git allowlist (`rev-parse/log/ls-files/diff/status`, `--no-pager`, explicit `--git-dir/--work-tree`, 30s timeout, `GIT_CONFIG_NOSYSTEM=1`, `GLOBAL=/dev/null`, lazy-fetch disabled, scrubbed overrides). No source/real-copy mutation, no config/HOME writes.
- FULL776 chain: working 776 fresh stdlib hash (direct) + committed modes via `ls-files --stage` batch + stage/test blob SHAs + `status --porcelain -- . :!sources/` clean (776 has 0 `sources/*`, so working==committed for all 776) + HEAD/parent/tree/toplevel binding + parent 775 baseline (`aa54944…`/187642B) + diff 2 files. This is a sufficient chain given known full HEAD/parent/tree and bound parent-775 baseline. Qualification: committed bytes are inferred via clean + tree binding (not per-blob `cat-file` rehash); working bytes are direct fresh. Record as inferred-vs-direct, not a blocker.
- Material 31 NOW full hash: 9 (States 2 + Profiles 2 + CPs 2 + completions 2 + old SP report 1704 `e42455…`) + 8 research refs (evidence/views/ledger/profile-completeness) + 14 products (matrix/selection/architecture/summary/attention/input/audit). Observed plan entries all 64-hex + byte counts, no prefix/TBD, 8/14 groups complete. Expected values from approved R2/verified parent refs per setup derivation (no rebaseline; malformed 67-char prose corrected to entry-binding 64-char). Working-vs-expected verified by gate + GO2; expected-vs-R2 authority rests on recorded setup derivation, noted here not re-audited line-by-line.
- Sequential absences correct: SP owns 7 absent (2 guards + 4 forward CPs + own SP new target); W34 owns 7 absent (2 guards + 4 forward CPs + own W34 new target, NOT SP new target). So W34 does not require SP r1 absent after SP success. Both forward CPs/guards absent, States/14-products/old SP preserved (report-only, no State writes).
- Mismatch STOPs, never prefix. Preflight and execute share the SAME gate; execute repeats it AFTER O_EXCL marker, so prior GO is never reusable authority. No auto-advance, no W34 spawn from SP.

## B2 closure — KILL proven, TERM group proven

- v3 selftest `122807Z` 6/6, script `a29ba856…`/88665: T1 `ok/0`, T2 `child-nonzero/3`, T3 `timeout-term/-15` wall ~2.00s (sleep + owned grandchild, same PGID group kill), T4 exclusive refusal despite fresh logdir, T5 TEMPLATE fail-closed, T6 `timeout-kill/-9` wall ~7.00s (`deadline 2s + grace 5s`, SIGTERM-ignoring owned stdlib-only child, `kill_sent_utc` set, owned `pgid==pid`, reaped, no unrelated kill). No project import/current-repo in probes, no dummy CORE report, no `--help`/import probe.

## Process controls (unchanged, still PASS)

- Operation type allowlist `stage-validation-report-only` only; `argv[0]==sys.executable`, `-m`, `scripts.survey_stage_validation_v2` allowlist, exact `--repo-root ABS --state REL --artifact x2 --output` (no `--config`/`--recorded-at`/approve/advance), cwd ABS real repo, `PYTHONPATH==cwd`, deadline exactly 1200, TERM grace 5. `shell=False` only. Env scrub + HOME preserved, never writes config.
- Exclusive marker/raw (`markers/<op_id>.marker.json` + `raw/<op_id>/` O_EXCL) and separate preflight marker/raw; same-code refusal, no retry/fallback/version-migration/timeout-extension. Preflight fails consume only preflight attempt; execution markers remain 0. `markers/` empty confirms no execution.
- Monotonic deadline, owned-PGID-only TERM then KILL, always reap, actual rc vs timeout separate, never 124, raw stdout/stderr preserved, missing-report/partial preserved, no cleanup/State rollback.
- Honest interruption bound retained (parent SIGINT/tool-timeout may prevent full RESULT capture; raw/marker best-effort, no global crash-safe promise).
- Operator harness does not duplicate stage semantic validator; no framework/dashboards/approval flow; direct CLI, existing CLI unmodified.

## v3 plan admission vs real preflight retry (123038Z → 123110Z)

- `123038Z` (exact FULL776 + full 31 but argv with `--config`) was refused at plan admission (`--config` forbidden, default cfg required) BEFORE marker/source/Git gate — no `123038Z` preflight marker/raw exists, correct. This is development plan-shape refusal, not a real-copy gate failure.
- `123110Z` (same pins, `--config` removed, exact normal CLI args, `authorized FALSE`, `plan_kind READONLY-preflight`, no TBD) is therefore NOT a prohibited local retry of a failed real gate under root §11. Prior v2 `121223Z` partial GO (2 pins + prefix14) is preserved history, explicitly annotated NOT full entry PASS per root §12; v3 `123110Z` is the complete authority. No fake claim.

## Exact identities for root record

- harness `a29ba856906bc91152c48cb3574904472e54a316b3f67510f0c4c6272fa4a891` / 88665B / 1790 lines
- FULL776 manifest `b0cc3104a34abdefc7317634e32699cc525da37b0b8111b23d10ce26ae036289` / 195898B / 776 unique
- SP RO plan `3c66dcae2db19dfbca389984cb22fa5f5143a8b2addc2dcc549dd3b97309d6a6` / 220190B, `authorized FALSE`, exact argv (no TBD)
- W34 RO plan `01d019260578957532c0f6a7bcef51b5b4cb28101a95bcc546a1918a0a8dc919` / 220090B, `authorized FALSE`, exact argv (no TBD)
- preflight GO2: SP `GO` (776 working + 776 committed, 31 preserved, 7 absent, head/parent/tree/toplevel/diff), W34 `GO` (same gate, own target only); `markers/` 0
- selftest authority `122807Z` 6/6; history runs preserved (113556Z buggy, 113643Z 5/5, 120716Z/120838Z/121207Z 6/6 v2)

## History preserved

- v1 review BLOCKED (B1 git_precheck disabled+unimplemented, B2 KILL untested) — closed by v3 corrections above. v1 files snapshotted (`snapshot-v1-*/`); prior buggy selftest preserved. No old-history sweep, no speculative framework extra.

Whole NOT_READY/DM021+022OPEN/audit unstarted.
