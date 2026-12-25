# Independent review — §14 weekly-correction plan (NOT CLEAN)

**Verdict: `NOT_CLEAN` — actionable execution-plan inconsistency; no independent confirmation JSON written.**

Read-only stdlib inspection only: no project imports, execution, writer, Git, network or subagents.

## Verified clean

- **R3 input** `notes/rephase-1-reader-repair-20261223/weekly-input-r3.json`: 103,352 B,
  SHA256 `e4c8d970c12f4f5684da86967fd17b2af3521c0fc66739601b3c97b5039266e6`; raw R2→R3 is
  byte-for-byte the two authorized `replace` operations only. Exact JSON diff is the two
  expected leaves (`/reader_body/packages[1]/blocks[14]/text`,
  `/reader_body/packages[4]/blocks[1]/text`); both old substrings occur once, no whitespace,
  ordering, key or other value changes. New B1 text matches accepted `w34-event-c026`
  limitation-1 (`first 800MW 2028`, no `初頭`); new B2 text matches accepted
  `w34-event-arxiv-2608-18389` claim-3 (`robustness rankings do not transfer across
  scaffolds/benchmarks`); no other changes.
- **Expected W34 output**: applying those two exact R3 replacements to run-01 W34 surface
  (`101,078 B`, `6c2dde6e…`) yields `101,135 B`, SHA256
  `f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a`; JSON leaf diff is
  exactly `/packages[1]/blocks[14]/text` and `/packages[4]/blocks[1]/text`; run-01 stdout
  recorded old hash `6c2dde6e…` and relative canonical path, while expected new output identity
  is `f4f029ee…` (not confused with earlier stdout).
- **Corrected copy** `.rephase-1-editorial-runtime/reader-corrected-20261225T125512Z/candidate-work`:
  worktree 12,362 files / 274 dirs / 350,321,112 B / `f5ee20c2…`; `.git` exactly equals v3
  baseline (3,897 files, `ace0a846…`, index `afa7d6e6…`); exact delta is add W34 R3
  (`103,352 B`, `e4c8d970…`, `0o664`), add SP surface (`256,255 B`, `a475848b…`, `0o644`,
  byte-identical to run-01 SP surface), remove W34 R2; SP R2 input and all other 12,360
  baseline files identical; SP dirs only (`0o775`); no W34 surface/publication dirs; all
  new nlink 1, no inode overlap, no pycache. `copy-evidence`/`copy-identity`/plan agree with
  actual copy; old pins and v5/run-01 evidence are unchanged.
- **DATA preflight**: `data-preflight-W34.json` `e5e0d6a5…` says PASS, markers `[]`, children
  `[]`, `real_writer_executed=false`, copy/git unchanged, W34-only, v5 `run_supervised`
  callable by verified bytes `d410ad5a…`, pypdf 6.16.2 visible in isolated env. W34 entrypoint,
  planned argv/env/modes/stdout keys and expected output/diff match actual source and plan.

## Actionable finding (blocking)

**Plan declares persistent refusal evidence that `weekly_correction.py` never implements.**
`weekly-correction/plan.json:287-299` (`failure_evidence.refusals`,
`weekly-correction/refusals/refusal-<stage>-<stamp>.json`; emitted by
`code/weekly_correction.py:626`), and
`plan.md:20-22` declare refusal files. But `code/weekly_correction.py` contains no refusal
writer or refusal path usage anywhere: pre-run failures in `cmd_execute` (plan/confirmation
checks, copy identity/baseline/entrypoint checks, invalid `run_dir`, `load_v5_module`,
run-dir/scratch creation) simply raise `PrepError` to `main()`, which prints `STOP` to stderr
and exits; no `weekly-correction/refusals/refusal-<stage>-<stamp>.json` is ever created and no
failure evidence is written for failures before the run directory/try block. This also conflicts
with `plan.md`'s "all evidence under fresh run dir" statement for the declared refusal path.
Implement persistent refusal evidence mirroring the verified v5 pattern (or align the plan/docs
to a truthful contract) and ensure failures after `run_dir.mkdir()` before the try block are
preserved.

**Secondary consistency gap:** `cmd_execute` line 800 accepts a child record even when
`residual_members_at_normal_exit` is set, whereas the reused v5 supervisor records that field
and v5's execute rejected it. If the reviewed v5 guard is intended for this W34-only path,
include that rejection (and likewise preserve/check the returned supervision record).

Until the refusal contract is implemented or corrected, this plan is not clean and no
`weekly-correction/independent-confirmation.json` is issued.
