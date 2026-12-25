# CURRENT proof verification — STOPPED ON FAILURE (preserved, no retry)

## Outcome

**FAILED before any fixture commit or proof execution. No positive, drift-refusal, or restore-positive coverage was obtained. No retry, harness edit, or second run was performed after the failure.**

## What ran

- Run tag: `20261224T145200Z`
- Isolated workspace runtime scratch: `.rephase-1-editorial-runtime/reader-current-20261224T145200Z`
- New harness source: `.rephase-1-editorial-runtime/reader-current-20261224T145200Z/run_current_proof.py` (57390B, SHA256 `da1ef0652b3bcb694df537283dda1b79eef4dec5ca27fcf250476192d5326f81`).
- Invocation: `python3 -B run_current_proof.py weekly <scratch> 20261224T145200Z` with bytecode-off env, `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`, workspace TMPDIR, no `GIT_*` root overrides. No reconstruct Git, no network, no installs, no subagents.
- Before the failing step, read-only candidate verification (`raw/weekly-candidate-before.json`) showed candidate-work source `782/782` matches `expected782.json`; no missing/mismatch; `pycache_or_pyc=[]`; both working State stats recorded.
- Fixture bootstrap copy was made under scratch `weekly/fixture-weekly-20261224T145200Z-qfcir1gl/work` and 782 exact source bytes were overlaid; the failure occurred inside the fixture Git-structure precheck (`verify_git_structure`), **before `git add`, before any fixture commit, before basis/proof construction, and before `verify_renewal_source_proof`**.

## Exact failure

```
RuntimeError: fixture git-dir mismatch: '.git\n' ''
```

Traceback location: `setup_fixture` → `verify_git_structure`, comparing:

```python
Path(gd.stdout.strip()).resolve() != gitdir.resolve()
```

`git rev-parse --git-dir` run with verified fixture cwd returned the normal relative `.git\n`; the harness resolved that relative string against the driver cwd instead of joining it to the fixture work directory. This is a harness comparison defect, not a source/product proof refusal. Per the instruction to preserve and stop before retry or alteration, it was **not** corrected or rerun.

## Preserved raw evidence

All under `notes/rephase-1-reader-repair-20261223/current-proof/raw/`:

- `weekly-candidate-before.json` 370B SHA256 `573a5b80b7adf6f254a4182ddc7673f7bb89e10f0a91e2dec9cf54f7e1bfab56`
- `weekly-failure.json` 1423B SHA256 `63b5b559bf3a10ebe19eeec4e9cb098f2e8508575dfbeb348cae5015b6e7bafc`
- `weekly-run.log` 97B SHA256 `e7d9b3f9089c596721251768770e14a5b0c74422e0bd6ae77925fa220ec1bff2`

No files exist in `current-proof/data/`; no `weekly-summary.json`, `weekly-fixture.json` committed-fixture pins, closure classification, loaded-module confirmation, drift outcome, or restore outcome were produced. Longform was not started because the required stop occurred on the first route failure.

## Exact gaps

- Positive CURRENT proof: not obtained for either route.
- Changed-reader-derivation drift refusal with the SAME proof: not obtained for either route.
- Restore positive with the SAME proof: not obtained for either route.
- Fixture meaningful commit, closure-vs-expected782 count/hash confirmation, module-path confirmation, and G76/control-root/pipeline/replay-row distinction: not obtained (harness stopped before fixture commit; only pre-run candidate 782 source check exists).
- No candidate-work data/State/Gate/publication mutation occurred; candidate source check was read-only and no `__pycache__`/`.pyc` was created in candidate-work.
