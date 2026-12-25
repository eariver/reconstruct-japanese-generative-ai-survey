# CURRENT proof-v3 — STOPPED ON UNEXPECTED FAILURE (preserved, no retry)

## Outcome

**FAILED after dependency visibility check and weekly fixture setup, at the first `load_renewal_accepted_authority` call. No basis/proof construction, positive proof, drift refusal, or restore-positive was reached. No retry or harness alteration was performed after failure. Longform was not started. Prior `current-proof/` and `current-proof-v2/` failure evidence remain intact.**

## Run and failing condition

- Run tag: `20261224T152800Z`; isolated runtime scratch `.rephase-1-editorial-runtime/reader-current-v3-20261224T152800Z`.
- New-copy harness: `.rephase-1-editorial-runtime/reader-current-v3-20261224T152800Z/run_current_proof.py` 58328B SHA256 `915340fd58fcd85beee3e252615dc26c0e44e1781cc40866550667f1fb54c6c8`.
- Process env: `PYTHONUSERBASE=/home/eariver/.local`, no `PYTHONNOUSERSITE`; clean Git env with `GIT_NO_LAZY_FETCH=1`; bytecode-off `/usr/bin/python3 -B`; workspace v3 TMPDIR.
- Pre-operation visible dependencies confirmed (saved `raw/dependency-precheck.json`): `jsonschema` 4.23.0 and `pypdf` 6.16.2 imported/visible from `/home/eariver/.local/lib/python3.14/site-packages`; `fitz`/`pymupdf` also visible; no `PYTHONNOUSERSITE`.
- Weekly fixture setup succeeded: fresh independent fixture head `7228f6bcb767b294a5aae142848d5a039b7e6211` (seed `bootstrap-weekly`, 782 exact source paths, 126 changed, 782/782 expected782 matches, clean index/source, independent object DB/no alternates/no active hooks; process-scoped commit identity). Candidate-work precheck 782/782 expected782 match, no pycache.
- **Exact failure:** `RenewalSourceError` from `load_renewal_accepted_authority(fix.work, basis_rel)`:
  `BASIS_DIGEST_MISMATCH: renewal basis schema invalid: 'reader-current-proof-weekly-20261224T152800Z' does not match '^[a-z0-9][a-z0-9-]{0,63}$' at ['renewal_id']`
  The harness-generated `renewal_id` included uppercase timestamp characters (`T`, `Z`), violating the basis schema pattern. Failure occurred in `_session_from_basis` → `_load_basis_strict` basis schema validation, before any proof/session validation result.

## Preserved v3 raw evidence

Under `notes/rephase-1-reader-repair-20261223/current-proof-v3/raw/`:

- `dependency-precheck.json` 954B SHA256 `05cead8f9383c7ec4386e6462bf77b984d65278811d33bd515b4013c315a9ae6`
- `weekly-candidate-before.json` 370B SHA256 `573a5b80b7adf6f254a4182ddc7673f7bb89e10f0a91e2dec9cf54f7e1bfab56`
- `weekly-fixture.json` 8490B SHA256 `12e5a381e2ba2abb84ecdd50b47edb5936ca5550bd962a2726510fef0ef02716`
- `weekly-failure.json` 2759B SHA256 `1cf205930407de63fd3cdea065794ad7d16e222cc18fa0c6c967e7d4d21e4939`
- `weekly-run.log` 225B SHA256 `24e44364aa6f0b0c7b314424f9b9bd25b9e5e11ed192825efb6af9dfd0368d58`

`current-proof-v3/data/` is empty. No `weekly-summary.json`, closure classification, loaded-module confirmation, positive, drift, or restore files exist.

## Exact gaps

- Positive CURRENT proof: not obtained for either route.
- Changed-reader-derivation drift refusal with the SAME proof: not obtained for either route.
- Restore positive with the SAME proof: not obtained for either route.
- Closure-vs-expected782, module-path confirmation after positive, G76/control-root/pipeline/replay-row distinction, and synthetic-seed vs new-format authorship: not obtained from execution (fixture source/commit pins and dependency precheck only).
- No candidate-work data/State/Gate/publication mutation; no pycache; no reconstruct Git/readback, network, installs, subagents, config/HOME changes.
