# CURRENT proof-v2 — STOPPED ON UNEXPECTED FAILURE (preserved, no retry)

## Outcome

**FAILED after fixture setup succeeded, before basis/proof construction and before any `verify_renewal_source_proof` call. No positive, drift-refusal, or restore-positive coverage was obtained. No retry or harness alteration was performed after this failure. Longform was not started. Old `current-proof/` failure evidence was left intact.**

## Run and failure

- Run tag: `20261224T150800Z`; isolated runtime scratch `.rephase-1-editorial-runtime/reader-current-v2-20261224T150800Z`.
- New-copy harness: `.rephase-1-editorial-runtime/reader-current-v2-20261224T150800Z/run_current_proof.py` 58191B SHA256 `eb26b59695b6adb71ce95bc22334204b627c095ed91afcacac06a08561ddaea0` (copy of prior harness with corrections only in this new copy).
- Corrections reviewed/applied before start: relative `git rev-parse --git-dir`/toplevel paths resolved against verified fixture cwd; namespace `scripts` package checked via `__path__` (no `__init__.py`); R2 operational inputs not read; evidence root switched to `current-proof-v2`; summary compacted; staged-path list reduced to count+hash.
- Weekly fixture succeeded and was preserved: seed `bootstrap-weekly`, fixture head `391ccd2bb1a029bf875baae9265b60c78e949024`, parent `721a04d85532d7855f3e54cc411f5847c787726e`, tree `75e88b111a18e99d08a9d8e58d4fc5177171c154`; 782 exact source paths, 126 changed, 782/782 expected782 matches, index modes/OIDs match, source clean, 0 shared object inodes/links with seed, 0 active hooks, toplevel/git-dir verified relative to fixture cwd. Fixture commit used process-scoped identity only, normal hooks/no bypass/no amend/no empty.
- Candidate-work read-only precheck: 782/782 expected782 match; no missing/mismatch; no pycache/pyc; both working State stats recorded.

**Exact failure:** `ModuleNotFoundError: No module named 'pypdf'` on the first product import:

```
run_current_proof.py:604 from scripts import survey_weekly_derivation_v2 as weekly_mod
 -> scripts/survey_weekly_derivation_v2.py:18 from scripts import survey_agent_control_v2 as agent
 -> scripts/survey_agent_control_v2.py:34 from scripts import survey_publication_v2 as publication
 -> scripts/survey_publication_v2.py:23 from scripts import survey_reader_publication_v2 as reader
 -> scripts/survey_reader_publication_v2.py:17 from pypdf import PdfReader
```

Diagnosis (read-only after failure): `pypdf` 6.16.2 exists at `/home/eariver/.local/lib/python3.14/site-packages/pypdf` and is visible to normal `/usr/bin/python3` (`find_spec` returns that path), but the new harness environment set `PYTHONNOUSERSITE=1`, which hid that pre-existing user-site package (`find_spec` returns `None` with `PYTHONNOUSERSITE=1`). No install or retry was attempted.

## Preserved raw evidence

Under `notes/rephase-1-reader-repair-20261223/current-proof-v2/raw/`:

- `weekly-candidate-before.json` 370B SHA256 `573a5b80b7adf6f254a4182ddc7673f7bb89e10f0a91e2dec9cf54f7e1bfab56`
- `weekly-fixture.json` 8490B SHA256 `c5d89893f1ed0abe90c289e83205712c8e06e645a211b29a957c27dc47bdc022`
- `weekly-failure.json` 1992B SHA256 `01a32f457cdd1cd748bf76fbd01d08a488d8fd6fd91626a3528708d31ff159ef`
- `weekly-run.log` 89B SHA256 `832d703d34b8e72afd171df560c882823fd7caf404dfdd943915ec1bf0102f7e`

`current-proof-v2/data/` is empty. Old `current-proof/` (FAILURE.md, raw weekly failure) remains unchanged.

## Exact gaps

- Positive CURRENT proof: not obtained for either route.
- Changed-reader-derivation drift refusal with SAME proof: not obtained for either route.
- Restore positive with SAME proof: not obtained for either route.
- Closure-vs-expected782 and module-path confirmation after basis/proof: not obtained (closure classification never ran).
- G76/control-root/pipeline/replay-row distinction: not obtained from harness run (only fixture source/commit pins exist).
- Synthetic-seed vs new-format authorship distinction: not reached beyond fixture pins.
- No candidate-work data/State/Gate/publication mutation; no pycache created; no reconstruct Git/readback, network, installs, subagents, config/HOME changes.
