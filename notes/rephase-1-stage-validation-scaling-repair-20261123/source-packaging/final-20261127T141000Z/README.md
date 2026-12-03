# COMPLETE DIRECT409 packaging — final-20261127T141000Z (delivery-bound source/run composite)

Source: `deaa75b0e10189334eb30583b5fcc3878ff3b701` parent `e59fa9bc5f323a640fd922412de7757e60eb5944` tree `7aa6859c75655495f406f6fb345151ae840b8295` (full, no prefix, no f591). Base actual409 head `409b292756dd1277b9dfae87679934c0d2ce251c` tree `8ce3699861505f32d1d60bdc185d4d4f635aedb2` (genuine prior proof DB, read-only copy, no fake root). No reconstruct Git/status/log/HEAD/readback, no ordinary commit/push, no network/Production/configHOME/source edits. SOURCE FROZEN.

## Freeze + isolation (ignored runtime, fresh DBs)

- GEN `.rephase-1-editorial-runtime/stage-validation-scaling-packaging-20261127T141000Z/gen-copy/candidate-partial-b40de60`: base `.git` byte-copied `rsync -a` (no `-H`, no hardlinks) + intended776 only (`shutil.copyfile` + `chmod` from CAND, no `__pycache__`/`*.pyc`, no bulk/sources/material/DBs). Inodes differ vs CAND/BASE, no `alternates`/`commondir`, inert origin preserved (no set-url/config), `gen-index` TEMP outside packet. HEAD `409b292...`/tree `8ce36998...` verified. GEN==CAND 776/776 (full776 rows OK), 0 mismatch.
- PROOF `.rephase-1-editorial-runtime/stage-validation-scaling-packaging-20261127T141000Z/proof-copy/candidate-partial-b40de60`: separate base `.git` byte-copy, NEW fail-closed restore via `git show HEAD:<path>` for 689 (`proof-restore689-exit.txt` 0, `RESTORED 689/689`), correct physical modes (775 bridge `survey_core_execution_bridge_v2.py`, else 664) BEFORE check. Before: 689 present, 87 new absent, `vs HEAD` mismatch 0.

## Qualification (harness correction, no source change, no retry of source)

- Initial `run_packaging.py` v1 derived `present689` via `git ls-tree -r --name-only HEAD` in base DB, yielding 32155 (full HEAD including `sources/*` bulk) instead of scoped 689, assertion failed before patch (`base689 len 32155`). Root cause: operator harness used full HEAD, not scoped `gen-present689.txt` (689) which defines intended source scope vs bulk. Corrected harness v2 to load scoped 689 from `notes/rephase-1-supplement-carry-repair-20261106/.../gen-present689.txt`, verified subset of intended776 (689) + new87 (87) =776, 0 missing. Reran once with corrected harness; GEN/PROOF overwritten via `rmtree` (no source change, no reconstruct writes). No source/test/harness retry of project validators, no adapter/selected replacement. Preserved here as operator harness bug, not source defect.

## Measured actuals (computed, not assumed)

- Intended **776** = 689 tracked + 87 new. Worktree intended 776, missing 0, extra 0 (scoped, not hydrated/tree-clean).
- Delta **58M+87A=145** (`diff --cached --name-status HEAD`: 87A/58M/0D/R exit 0, `names` 145). Prior144 (58M+86A) preserved +1A new test `tests/test_stage_validation_scaling_v2.py` + stage update within existing M (`survey_stage_validation_v2.py` `1e4c818b.../51927B` → `c4176599.../111759B`, still M). Unchanged inherited: all old144 in new145 (0 missing). Base689: scoped `gen-present689.txt` 689, `cat-file -e` 0 missing. Bulk missing26309/bulk31466/runtimeTeX nonbundled qualified. No `.tmp`/`*~`. Git 775×`100644`→`0o664` +1×`100755`→`0o775`, 0 mismatch. Physical 0/776 mismatch.
- Harness `run_packaging.py` NEW via Write only (no shell text editing), executed with `PYTHONDONTWRITEBYTECODE=1 GIT_NO_LAZY_FETCH=1`, cleaned `GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null`.

## Delivery artifacts (NEW unique packet, old intact)

- `complete-stage-validation-scaling-409.patch` — SHA256 `9ab22fe5c34383b8568b833e3470e27715438895963f0aaa21a263e46adb0070` /5849189B. ONE complete actual409-relative full-index binary DIRECT409 patch (`git diff --cached --full-index --binary HEAD` temp index): 145 files. Covers ALL current deltas INCLUDING inherited old144 + stage `c417...` + new test `b354...`; 0 missing; no incremental layer, no old overlay.
- `complete-stage-validation-scaling-manifest.json` — SHA256 `2d3407887f08090b9fee230c95624631fc0d0cc4de0624df3c617559e0fbad96` /188236B. All 776 intended `{SHA256, bytes, git_mode, physical_mode, kind}` + delta (`diff_M` 58, `new_A` 87). Full 64-char, no typos. Source identity `deaa.../e59.../7aa...` from observed Git (no hand typo/prefix). Expected full776 `b0cc3104...`/195898B bound.
- Raw: `gen-*`, `proof-*`, `indep-*`, `patch-*`, `manifest-*`, `gen-counts.json`, `source-identity.txt`, `gen-old144-inherited.txt`, `inode-*.txt`. No Git DB in packet.

## Independent proof (NEW separate DB, clean 689, correct mode BEFORE check)

- `RESTORED 689/689` exit 0. Before: 689, new87 absent87/87, `vs HEAD` mismatch 0.
- `apply --check` exit 0 0B/0B clean, actual `apply --verbose` ONCE exit 0 with whitespace preserved (`trailing whitespace` + `new blank line at EOF` + verbose checking, see `indep-apply-stderr.txt`). No `no warnings` claim. `gen-diff-check` exit 2 with whitespace (`trailing whitespace` + `new blank line at EOF`, same family as prior, preserved not normalized). No mode-warning repeat (correct 775 BEFORE check, no `--whitespace=fix`, no `--reject`). Correct cwd `proof-copy/...` for all apply calls (no wrong-cwd).
- Full 776+145: proof776, manifest776, missing 0, unexpected 0; content 0/776 CAND/GEN/PROOF/manifest/expected776; physical0/776; gitmode1×755 rest644; delta M58 A87 `delta_ok True`; `FULLVERIFY-OK`:
```
CAND 776 GEN 776 PROOF 776 MANIFEST 776
only_c 0 only_g 0 only_p 0
mismatch CG 0 CP 0 CM 0 PM 0 EM 0
old144 inherited 144/144 missing 0
delta M 58 A 87 delta_ok True
FULLVERIFY-OK
```
- DB/inode: `cand776/gen776/proof83` (base 83), overlap 0/0/0 `INODE-SEPARATION-OK`. No symlinks, no `160000` gitlinks in SOURCEPACK (scoped check, not whole packet/history), no alternates/commondir, inert origin, no `git config`. No reconstruct HEAD/status/log/readback.

## Exclusions/limits/failures

- PartialDB `26309`/bulk `31466`/runtimeTeX unbundled; scoped `689+87` only (staged `32240?` vs materialized `776`), not hydrated/tree-clean. No tests/build/import/runtime, no adoption/semantic/production, no migration/audit, no certified rerunner/globalCAS/crash-atomicity, no suite-count decoration. No driver scripts shipped (`gen-index` in WORKROOT). No reapply. Source stable.
- `diff-check` exit 2 + `apply` whitespace preserved (trailing + blank-EOF, same family as prior). No mode-warning repeat (correct 775 BEFORE check). No wrong-cwd failure. No old PASS transferred; affected 22/22 + CURRENT proof separate, no behavioral tests here. Available FINAL applied path: `.rephase-1-editorial-runtime/stage-validation-scaling-packaging-20261127T141000Z/proof-copy/candidate-partial-b40de60` (776 files, check0 + apply0). Old prefinal/final139/773/774/775 preserved, not overwritten.
- No blind copy of author untracked files (only intended776). Excluded old temporary runners/test fixtures/materials. States/Profiles real untouched.
- Verification 22/22 STOP respected, CURRENT proof control-root-only; this packaging does not claim verification PASS; independent final review will judge bounded repair separately from real W34/SP still EVIDENCE_REVIEWED (new reports, no advance).

## Scope

Checked: 2-file final deltas (stage `c4176599...` + test `b3543b7e...`) + other774 identical to old774 except stage; saved patch/manifest FULL hash+bytes (64-char); before HEAD/tree/689/87new/clean; numeric `check0 + apply0` + whitespace retained; all144+1/145+776 byte-exact CAND/GEN/PROOF; inherited old144 inclusion; DB/inode/alternates/origin/index/packet guards. Whole NOT_READY/step4B3OPEN/auditunstarted/DM021+022OPEN; quality-adoption-savings OPEN.

ProofDB: `.rephase-1-editorial-runtime/stage-validation-scaling-packaging-20261127T141000Z/proof-copy/candidate-partial-b40de60` (83-file `.git` +776). Patch `9ab22fe5.../5849189B`, manifest `2d340788.../188236B`.

(End of file)
