# Affected regression verification — 20261127T140000Z (bounded, no source edits, frozen)

Root: `notes/rephase-1-stage-validation-scaling-repair-20261123/astra-repair-resolution.md` FULL §§6–16, §16 dispatch. Source frozen `deaa75b0e10189334eb30583b5fcc3878ff3b701` parent `e59fa9bc5f323a640fd922412de7757e60eb5944` tree `7aa6859c75655495f406f6fb345151ae840b8295`; stage `c4176599c99eddef980638d9c769dc452cfb42b7a333b855c6c08bab44c1adc8`/111759B + test `b3543b7efc3dce1b9788d5608b29751a4f2df9a0f7993561d467f04e82b131fd`/60784B; full776 expected `b0cc3104a34abdefc7317634e32699cc525da37b0b8111b23d10ce26ae036289`/195898B. No reconstruct Git/status/log/HEAD/readback, no network/install/Production/configHOME/source edits/subagents. SOURCE FROZEN.

## Workspaces (NEW independent, ignored runtime)

- VERIF copy `.rephase-1-editorial-runtime/stage-validation-scaling-verification-20261127T140000Z/work` via `rsync -a --exclude=.git --exclude=__pycache__ --exclude=*.pyc` worktree + `rsync -a` `.git` (no `-H`, no hardlinks). Inodes differ author vs verif (stage file 25444507 vs 25559652), no `objects/info/alternates`, no `commondir`, inert origin `https://invalid.invalid/inert.git` preserved (no set-url/config). Harness `run_affected.py` NEW via Write only, executed with `PYTHONDONTWRITEBYTECODE=1 GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null TMPDIR=/tmp/opencode`.
- Real copy `.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work` untouched (OPERATION ACTIVE, no worktree read as unchanged, no source edits).
- Fixture helpers inspected before use: `tests/test_versioned_renewal_source_phase_s.py:Scratch` reused only for CURRENT, not here; here direct `unittest` with cwd VERIF_WORK ensures actual loaded modules from deaa copy. Historical runners not executed. No pycompile/cache cleanup.

## Source binding (776 pre/post/author, full rows)

- `source776-pre.json` / `source776-post.json` each 776/776 OK vs full776 expected rows (bytes+SHA+phys mode, 0 mismatch); `source776-pre-full.json` / `source776-post-full.json` 776 rows durable; `author776-check-full.json` 776/776 OK. Physical `0o664` (775×`100644`) + `0o775` bridge, git modes match, 0 mismatch. Committed worktree matches manifest; HEAD `deaa...`/parent `e59...`/tree `7aa...` verified via VERIF copy (no reconstruct readback). `full776-manifest-check.json` 776 OK (`b0cc3104...`/195898B).
- `loaded-paths-stdout.txt` proves `survey_stage_validation_v2.py` + `survey_research_authority_v2.py` loaded from VERIF_WORK (actual working code, not old copies).

## Batches (durable unique raw, no aggregation)

- **batch-affected-22pass** (`raw/batch-affected-22pass/`): corrected SELECTED 22 (all `unittest.TestCase` methods, no plain funcs, avoids prior TypeError). Result **22/22 PASS, exit0, wall133s, PID 2035874** (`run-summary.json` pre_ok/post_ok/author_ok true). Raw `run-argv/cwd/env/pid/start-utc/start-epoch/end-utc/end-epoch/exit/stdout/stderr/wall`, `source776-pre/post-full.json`, `author776-check-full.json`, `loaded-paths-*` durable unique.
  - PASS 22: prior reader full10 (public2 Weekly/Thematic + legacy1 + negatives5 + late1 + direct1); stage3 legacy/diagnostic/other; publication active7 (Seal2 + Revalidation2 + Digest2 + Raw1); seam2 (`_phase` kwarg forwarded not linenum + parent wrapper forwards phase, real opt, not injection).
  - No stale `test_selection_matrix_late_guard` or `freezeStageCheckpoint`-message cases (already parent-controlled in prior unit, code untouched, not recounted). No full R3 PDF build. No full25 recount (final-full25 already 25/25 PASS 292.342s frozen, verified via frozen bindings here).
  - Existing tests used as-is, no adaptation pending root permission; errors would STOP (none here). Loaded modules actual via cwd VERIF_WORK.

## STOP rule respected (source unchanged)

Per dispatch SOURCE FROZEN rule, any unexpected test/harness/import error would STOP this workstream before fix/retries/adapters/selected replacement without dispatch. Here 22/22 PASS, source pins pre/post/author OK, so other independent streams (CURRENT, packaging) may proceed in parallel (source unchanged). No parent-control additional runs, no source/test edits, no retries. No real validation retry/advance/current output writer attempted. Whole NOT_READY/DM021+022OPEN/audit unstarted/quality-adoption-savings OPEN.

## Limits

- 22/22 PASS provides bounded prior-reader public2+late2 (full10), stage legacy/source-basis (3), publication active7, seam forwarding (2) evidence on frozen deaa; other lifecycles unaffected per `_is_optimized_prearch_stage` other-branch test. Full25 not recounted (already 25/25 PASS 292.342s). PartialDB missing26309/bulk31466/runtimeTeX nonbundled carry. No suite-count decoration.

(End of file)
