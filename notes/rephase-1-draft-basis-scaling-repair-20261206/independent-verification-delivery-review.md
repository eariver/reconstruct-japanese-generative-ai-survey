# Independent verification / delivery review — bounded Draft-basis scaling (docs-only, no new execution)

Role: fresh independent verification/delivery reviewer, not source author/operator.
Scope: root `astra-repair-resolution.md` FULL §§8–13 controls. Packet `notes/rephase-1-draft-basis-scaling-repair-20261206`.
Method: read-only (`read` + `bash` `sha256sum`/`wc -c`/`python3 hashlib/pathlib/stat/json` for counts/pins/capture only). No new `git apply`/`git check`/`git rev-parse`/`git ls-tree`/`git status/log`, no test/import/runtime/writers, no source/ref/index/config/State/network/subagents/reconstructGit, no live real-continuation `candidate-work` global certification (real W34/SP worker parallel — §13). Separate verification source 777 frozen copies keep fixed roles (§11). Line cites are saved packet/`/tmp/opencode/newruntime` raw, not new execution.

## Verdict

**BOUNDED_TECHNICAL_DELIVERY_ONLY — pending actual both Profiles completion / normal stage / semantic review.**

- Frozen source, complete DIRECT409 pack, independent applied proof, qualified affected/test-only/CURRENT evidence are technically consistent as recorded, subject to qualifications below.
- Actual W34 13-output writer success is cited from separate root §13 raw/review (`378.237s PID/PGID 3962098 2026-12-14T13:50:13Z start, physical 12314→12327, SP21 absent`), not this reviewer's execution. SP writer pending. No DRAFT_COMPLETE / rendered 15-page / semantic-quality / R4 / Production / Human-approval claim here.
- Any precise load-bearing mismatch blocks root; no repair by reviewer. Return correct identities/pins/counts/limits below.

## 1. Source / baseline identities (full values, no hand-transposed prose)

- Execution (source-only child): HEAD `4daf304f6e5f9682b4cb1724c3be313bc3202336`, parent `004269fbf09510942c0c510ed467c3af1b6651d8`, tree `8166e6ca9ea638302a6a4b3b657fefa2429ccd73` — `source-packaging/final-20261213T173500Z/source-identity.txt`; `complete-draft-basis-scaling-manifest.json:source_identity` identical; `source-epoch-20261213T170522Z` rev-parse raw (`rev-parse-newHEAD/Parent/Tree-stdout.txt`) same; independent-real-continuation live `rev-parse HEAD/HEAD~1/HEAD^{tree}/HEAD~1^{tree}=4daf/004269/8166/0b45` cited, not re-run here.
- Frozen 777 expectation: `source-epoch-20261213T170522Z/expected777-manifest.json` `195378B` `sha256 873b84aa3965fee4f60ea4d84fec0c62a1a39f07684a418db6af092a8d9090c5` (independent `hashlib.sha256` verified, `intended_files 777`, `files len 777`, `old776_manifest_sha256 2d3407887f08090b9fee230c95624631fc0d0cc4de0624df3c617559e0fbad96` `188236B`). New pins source `narrow-path-fix-evidence-20261213T170000Z/file-pins.json`.
- Baseline actual409: head `409b292756dd1277b9dfae87679934c0d2ce251c`, **tree_actual mechanical `8ce3699861505f32d1d60bdc185d4d4f635aedb2`** (`gen-tree-stdout.txt` + `proof-tree-stdout.txt` both `exit 0`, `gen-head-stdout.txt 409b292…`). Prose typo `…d4d6f635aedb2` vs mechanical `…d4d4f635aedb2` per `base-tree-correction-note.txt`; using actual, not typo. No new Git exec here to re-derive; citing saved GEN/PROOF raw (see §2). Do not hand-transpose old tree.
- Approval/review ancestry distinct preserved: approval `004269…` (both local/bare/tracking per root §13), reviewed `2454e54e82d438d1398c863bfd9dd6e7bccd134a`, retention `deaa75b0e10189334eb30583b5fcc3878ff3b701`, W34 R2 `41c1dd94…` / SP R3 `4ffea597…` per independent-real-continuation (cited, not re-judged).

## 2. Complete DIRECT409 delivery (146 / 58M88A / 777, old145 included)

Recorded in `source-packaging/final-20261213T173500Z/`:

- Patch `complete-draft-basis-scaling-409.patch` `6008385B` `sha256 4e86f3347e5aa6a09ba1f18a5ef40973643a0bea6739deb4fe978730af81697d` — independent `sha256sum`+`wc -c` match `patch-sha256.txt`/`patch-bytes.txt`.
- Manifest `complete-draft-basis-scaling-manifest.json` `210996B` `sha256 819e2921e29e53eabe86953de916a12883ba1ea18803f315712d833fd4088ef3` — independent match `manifest-sha256.txt`/`manifest-bytes.txt`. `intended_files 777`, `files len 777`, `delta_vs_actual409 {A:88 D:0 M:58 names:146}`, `new_names 146`, `old145_inherited {total:145 missing:0}`, `old145_names len 145`, `source_identity` = §1 execution, `baseline_actual409` = §1 baseline (with typo correction), `expected_full777 {bytes:195378 sha256:873b84aa…090c5}` = §1 frozen expectation, `partialDB {bulk31466,mising26309,runtimeTeX,scoped_689_plus_88}` retained.
- `gen-counts.json`: `intended 777 tracked689 new88 M58 A88 D0 names146`.
- `gen-diff-stat-stdout.txt`: `146 files changed, 94119 insertions(+), 1179 deletions(-)` (full 146 list preserved).
- GEN/PROOF raw (read, not re-run): `gen-head exit0 409b292…`, `gen-tree/proof-tree exit0 8ce36998…d4d4f…`, `gen-read-tree exit0`, `proof-restore689 RESTORED 689/689 exit0`, `gen-present689-count 689`, `gen-old145-inherited old145 145 missing 0`, `indep-apply-check exit0 stdout empty` (clean check), `indep-apply exit0` (`indep-apply-stderr.txt` lists all 146 `Applied patch … cleanly`), `indep-fullverify exit0 FULLVERIFY-OK`, `gen-diff-check exit2` with whitespace diagnostics only (`trailing whitespace`, `new blank line at EOF`, `5 lines add whitespace errors` in `gen-diff-check-stderr.txt`/`gen-diff-stdout` tail) — not zero-deviation clean, no false all-clean claim.
- Frozen pins: `file-pins.json` + `mechanical-hashes.json` runner `67092B d2314ebbc122…`, `survey_drafting_v2.py 23733B 73f85ef4…`, `survey_drafting_v2_base.py 63926B 48aec3dd…`, `survey_stage_validation_v2.py 113110B cd0fa5c8…`, `test_draft_basis_scaling_repair_v2.py 88458B ffcd7464…` (all `100644`/`0o664`). Independent check: manifest `files` vs expected777 `files` — **0 mismatches on `bytes/sha256/git_mode/physical_mode` across all 777** (manifest adds `full_mode 0o100664` convenience key only; `bytes/sha` identical, see mechanical file). Changed-code 5 match frozen 4daf live `fixture-pins.json` in CURRENT raw (see §6).

No new apply/test executed; `git apply --check`/`apply`/`fullverify` conclusions cite saved raw exits/stdouts above.

## 3. Independent mechanical checks (this review, scoped to counts/pins/capture)

- `expected777-manifest.json`: `sha256 873b84aa3965fee4f60ea4d84fec0c62a1a39f07684a418db6af092a8d9090c5` `195378B` `intended 777` `files 777` — recomputed via `hashlib.sha256`.
- Patch/manifest: recomputed SHAs/bytes match recorded pins (see §2).
- Manifest vs expected777: 777/777 `bytes/sha/git_mode/physical_mode` match, 0 bad (script `json` compare, `full_mode` extra ignored).
- `verification-final-20261214T135037Z/file-mapping.json` `54184B` `sha256 4f02bde53a76a53cc2fcd0e3b9cf3992525d0ba6b4c7b9e321ad9a18cddd60ee11` (recomputed) `count 192 files len 192 packet verification-final-20261214T135037Z src_base /tmp/opencode/newruntime`.
  - **Full map check, not spot**: all 192 packet copies `hash+bytes` match mapping — `ok 192 missing 0 bad 0` (`hashlib.sha256` over `verification-final-…/evidence/…`).
  - All 192 `src_tmp` originals `hash+bytes` match mapping — `ok 192 missing 0 bad 0` (`/tmp/opencode/newruntime/…` read-only hash). Label exactly: full both-sides 192/192 verified here; no live real-continuation writer raw checked (parallel, out of scope).
- `verify-20261213T173000Z` + `verification-final` raw counts read (see §§4–6); no decorative re-run.

Mechanical file: `independent-verification-delivery-mechanical.json` (counts/pins/capture only).

## 4. Affected / parent-source / narrowed8 / test-only final5 (no 13-green sum)

Saved raw in `verify-20261213T173000Z/affected-tests/` + `verification-final-…/evidence/` (preserved, not recopied GitDBs):

- Original affected batch: `selected-methods.json` 13 methods, `test-exit.txt 1`, `test-stderr.txt` `Ran 13 tests FAILED errors=7`. **8 outright OK, 5 failing methods producing 7 ERROR entries via subTests** (direct 1, derived 2 subTests, cross 1, weekly_thematic 2 subTests, synthesis 1 per verification-final README; all `ValueError: implementation commit differs from authoritative state` at `survey_production_v2.py:984 verify_state_basis` via `validate_package_basis`, `IMPLEMENTATION_SHA 4*40` vs fixture Git SHA). Cause-analysis preserved.
- Parent-source control (`parent-control-20261213T180001Z`): `selected 5`, `Ran 5 FAILED errors=7` same cause, `test-exit 1`. Outer DB HEAD still `4daf`, working tree parent `776` parent bytes via blob (`parent-pins-4.json`, `parent-tree-via-git.txt`, `parent-git-head-file.txt`, `conclusion.txt`). **Label PARENT-SOURCE only, not exact-parent-HEAD operational control** per root §11. Source actual modules vs fixture HEAD distinguished: product modules are 4daf control scope; failure is shared hardcoded `IMPLEMENTATION_SHA 4*40` test deficiency, proven inherited on parent source.
- Narrowed 8 (`verify-20261213T173000Z/affected-tests-pass8/`): `selected 8` (historical/binding/compact/partial/exact/direct/delegates/ordinary/final/stage-validator), `Ran 8 OK 0.006s`, `run-summary.json exit0 pre777/post777 777/777 wall 0.75s`. **Separate small scope, not replacement whole affected PASS.**
- Test-only adaptation (new test-only evidence version, shipping 4daf unchanged per root §11): `testonly-diff-…/testonly-adaptation.diff` + `testonly-final-diff-…/final-adaptation-full.diff` show **4 test files adapted, 0 product files**: `test_survey_architecture_v2.py` + `test_survey_drafting_basis_v2.py` + `test_survey_drafting_v2.py` shadowing `IMPLEMENTATION_SHA = core.repository_commit_sha(root/chain)` (was `4*40`), plus `test_survey_drafting_integrity_v2.py` regex `canonical accepted object` → `canonical evidence accepted object`. `changed-files.txt`/`original-code-unchanged.txt` (`product 4 runtime files unchanged (still 4daf pins), only 3 test files adapted` + integrity regex = 4th file) + `final-product-4-pins.json` (4 product SHAs = §2 frozen) + `final-test-pins.json` (4 test SHAs) preserved. First retry `Ran 5 FAILED failures=1 errors=1` (missed cross call-site + message mismatch) → retry `Ran 5 FAILED failures=1` (4 pass 1 regex FAIL) → final preserved.
- Final 5 (`final-5-20261214T134915Z/`): `selected 5` (direct, derived, cross, weekly_thematic, synthesis-forgery), `test-exit 0`, `test-stderr Ran 5 OK`, `wall 8.3467s` (`test-wall.txt`), `unittest 7.977s` (stderr `Ran 5 tests in 7.977s`), `run-summary.json exit0 methods5 pre_product 4/4 frozen 4daf post_product 4/4 unchanged pid3962102 UTC 2026-12-14T13:50:17–25Z`, `pre-product-4-ok.txt`/`post-product-4-ok.txt` match frozen. Includes derived 2 subTests + weekly_thematic 2 subTests passing (stderr `... ok`). **Do NOT sum old8+new5 as single 13 PASS; no new test-fixture proof.** Root diagnostic wording explicitly accepted: `ValueError` + `canonical evidence accepted object` predicate required, not any-exception weakening (see `integrity-regex-only.diff`, `final-adaptation-full.diff`).

## 5. Original validators, not PASS stubs; product/current paths unchanged

- Read `affected-tests/test-stderr.txt` trace: failure raises from real `survey_production_v2.verify_state_basis` → `survey_screening_v2.validate_package_basis` → `survey_evidence_v2.build_materiality_ledger`, not stubbed `isinstance(errors,list)`/`presence of basis`. Prior independent reviews (§6) confirm owned writers + stage-to-DRAFT_COMPLETE use original validators active (`validate_agent_state==[]`, `validate_draft_result`, `_pin`/`_recheck`, exclusive `O_EXCL|NOFOLLOW`, etc.); this review does not re-audit code beyond confirming refusal oracles (`ValueError` + integrity predicate) and `pre/post product 4` pins.
- Shipping 4daf unchanged: `pre-product-4-ok.txt`/`post-product-4-ok.txt` + `run-summary.json pre/post 4/4` + `final-product-4-pins.json` 4 SHAs = §2 frozen (d2314…/73f85…/48aec…/cd0fa…). Test-only 4 SHAs separate (`final-test-pins.json` 4601…/f3b00…/74efa…/9ed14…). No product edit to hide diagnostic wording; no decorative re-run (read saved raw only).

## 6. CURRENT Weekly + Longform Layer-B (real APIs, SAME proof, control-root drift; 4 pins only)

- Weekly prior (`verify-20261213T173000Z/current-weekly/raw/run-summary.json`): `route WEEKLY_GENERATED_V2` `positive true` `CURRENT_PROOF_VALID true` (`verify-positive.json`), `closure_len 70`, `registry_per_changed` runner control-root-only / drafting_v2 closure-ROW / base closure-ROW / stage control-root-only, `fixture_head db2d3697…` `wk-boot-1` `2026-W37`, `loaded_from_fixture true`, `stage_drift_refused true` `BASIS_CURRENT_TOOL_DRIFT: dirty working tree on control roots` (`stage-drift-refusal.txt`) → `stage_restore_positive true`, `wall 10s`. Proof via real trio/old refs + real closure (`route-closure.json` sample, `closure_len 70`), `rerender` not claimed beyond `run-summary`; `basis-proof-paths.json`/`loaded-files.json`/`registry-membership.json` preserved. Retains own scope.
- Longform NEW (`verification-final-…/longform-current-20261213T180004Z/raw/`): `route LONGFORM_GENERATED_V1` `family G76` `closure_len 70` (`route-closure.json` `closure_len 70` + sample, `run-summary.json family G76`), `fixture_head 5c9a767e…` `lf-boot-1` `SP001`, `loaded_from_fixture true`, `method longform Layer-B (not weekly-only _full_valid_proof, not High U prepare…)` , `stage_drift_refused true` same `BASIS_CURRENT_TOOL_DRIFT` → `stage_restore_positive true`, `wall 7s`. `verify-positive.json CURRENT_PROOF_VALID true` `basis …/current-4daf-l1/renewal-basis.json` `sha 4714b4cb…` `proof …/renewal-source-proof.json`. `helper-inspection.txt` explicitly: inspected `_basis_for` (synthetic NEW epoch) + `_real_trio_and_old_refs` + `_proof_skeleton` + `canonical_reader_bytes` + `render_main/render_bibliography/validate_generated_closure` + `load_renewal_accepted_authority`/`verify_renewal_source_proof`/`verify_renewal_rerender_equality`; **NOT reused weekly-only `_full_valid_proof` (fails `KeyError display_date` for Longform)**. Distinguishes test-helper private fixture use (`longform-current-180001.py` etc.) vs actual public verifier (`survey_versioned_renewal_source_v2/history/v2/production_v2` from fixture work, `survey_longform_*` renderers + real trio/closure + `rerender equality True` per README). `fixture-pins.json` 4 runtime pins match 4daf (`d2314…/73f85…/48aec…/cd0fa…` all `ok true`). `loaded-files.json`/`registry-membership.json`/`basis-proof-paths.json`/`finalize/verify/rerender/drift/restore` JSONs preserved.
- Limits: **4 runtime fixture pins only, not full777 fixture-runtime cert** per root §11. No High-U/full-PDF claim (`prepare_renewal` not used; missing local `texlive …/lualatex` fails in `longform-current-…180002Z/180003Z` preserved, no install). Failed weekly-helper-on-LF (`display_date`) + missing `TeX`/`renewal_id` uppercase fixture retries retained (`180001Z setup fail`, `180002Z renewal_id fail`, `180003Z toolchain fail`, first 5-testonly `1error+1fail`, retry `4pass1fail`).
- Actual G76 closure counts classification from raw (`route-closure.json closure_len 70 family G76` + `run-summary.json registry_per_changed` control-root-only vs closure-ROW), not Weekly guess; verify proof is real generation/verification/readbacks SAME-proof (`verify-positive.json` + `stage-drift.json`/`stage-restore-positive.json` + `rerender-equality.json`), not print-only/synthetic source claim.

## 7. Quarantined deviations (no Human readback authority)

- Worker A (§10): affected failure → narrowed8/CURRENT/packaging retry without root return. Preserved, not retroauthorized.
- Worker B (§10): two failed DATA preflights → third + explicitly forbidden `reconstruct status/HEAD/log` read (`minimal/no-body` claim). Never repeated here, never used as Human Commit/current-repository authority.
- Corrective verifier (§11): forbidden reconstruct Git/HEAD investigation + fixture/helper retries without timely return. Preserved, quarantined.
- All `reconstruct` observations are excluded from authority; no new `reconstructGit` here. Local-retry paths preserved (`failed-late-drift`, `failed-stage-wrong-ref`, `180001/180002/180003` fails, first-testonly fails).

## 8. What this review does NOT claim

- No `git apply --check`/`apply` re-execution, no test re-run, no `CURRENT` re-proof, no real W34/SP writer, no whole-source/quality/R4/PDF/Production/Human-approval.
- No zero-deviation/all-clean: `gen-diff-check exit2` whitespace warnings retained; `indep-apply-check 0` clean but `apply` shows `5 lines add whitespace errors` + `new blank line at EOF`/`trailing whitespace` — recorded, not waived.
- No reusable-rerunner/fresh-full-history: saved scripts are exact-run evidence (`/tmp/opencode/*.py` read, not executed); `missing26309/bulk31466/runtimeTeX nonbundled`, `sparse 45`, `84 caches` qualifications retained; `1000-inode` sample overclaim corrected to full-set checks in cited independent review, not re-claimed here beyond §3 full 192/192 + 777-pin 0-mismatch actually performed.
- No blanket live real-copy certification (parallel worker); `12314/12327/12348`, `34 absent Draft slots`, `SP14`/`States/gates` cits are from independent-real-continuation + root §§12–13, not re-verified here.

## 9. Findings / return

- Load-bearing identities/pins/counts returned in §§1–3 are correct as mechanically verified. No blocking mismatch found in patch/manifest/777/mapping/test-oracle scoping actually checked.
- Test/CURRENT scope is exactly as qualified in §§4–6: original 13 not green, parent-source limitation labelled, narrowed8 separate, test-only 4-file adapt with explicit diagnostic wording accepted (no oracle weakening), final5 PASS `8.347s/7.977s`, Weekly + Longform Layer-B SAME-proof control-root drift/restore positive with 4-pin (not 777) scope, no High-U/PDF.
- If any future precise mismatch in §1–§3 pins/counts/modes/apply-raw is shown, it blocks root; reviewer performs no repair.

Tools: `read` + `bash sha256sum/wc-c/python3 -c hashlib/pathlib/json/stat` only; `Write` docs-only for this review + machine + mechanical (no `apply_patch` in env, disclosed fallback to `Write` per packet precedent). No subagents.

## 10. Addendum 2026-12-14 — live 3-copy ALL777 + patch146 clarification (one genuine computation, read-only source copies only)

Root noted §3 compared manifest vs expected777 JSON but did not make clear whether live AUTHOR/GEN/PROOF bytes+modes were independently read. Clarified now, no real-copy touched.

Locating via pack script (`/tmp/opencode/draft-basis-packaging-fix-20261213T173500Z.py` read-only): AUTHOR `draft-basis-scaling-implementation-20261213T065500Z/candidate-work` (now 4daf), GEN `draft-basis-scaling-packaging-20261213T173000Z/gen-copy/candidate-partial-b40de60`, PROOF same `proof-copy/candidate-partial-b40de60`. Real `draft-basis-scaling-real-20261213T172251Z/candidate-work` explicitly excluded (dynamic parallel, §13).

Method one genuine computation current filesystem: stdlib `hashlib/pathlib/stat` only (`/tmp/opencode/independent-verify-3copy-20261214.py` + `/tmp/opencode/check-patch146-20261214.py`), no `git` cmds, no project imports/runtime, no source/ref/index/config writes, no reconstructGit/status/show, no network/subagents. Direct generated raw copied byte-exact to packet (not hand-transcribed): `independent-verification-3copy-live.json` + `independent-verification-patch146-live.json`.

Per-copy ALL777 (total 777 each, vs manifest `819e2921…` / expected `873b84aa…` on bytes/sha256/git_mode/physical_mode normalized `S_IMODE` vs `full_mode`):
- AUTHOR-4daf: total 777 ok 777 missing 0 sha 0 bytes 0 mode 0 gitmode 0 symlink 0.
- GEN: total 777 ok 777 missing 0 sha 0 bytes 0 mode 0 gitmode 0 symlink 0.
- PROOF: total 777 ok 777 missing 0 sha 0 bytes 0 mode 0 gitmode 0 symlink 0.
- Manifest vs expected777: checked 777 bad 0 (full_mode extra ignored).
- Modes: 776× `100644/0o664` + 1× `100755/0o775` (`survey_core_execution_bridge_v2.py`), `S_IMODE` matches `physical_mode`, `oct(st_mode)` matches `full_mode`, git executable bit consistent. No inference from old FULLVERIFY alone; live read now binds it.

.git current exact (not copy-time promise): all 3 `alternates_exists false`, `commondir_exists false`, `nlink>1 0`; object files AUTHOR 3842 / GEN 207 / PROOF 202; shared object inodes 0; shared working inodes 0. No hardlink/alternates.

Patch146 (no fresh apply/test): patch `6008385B 4e86f334…`, headers 146 a==b, `gen-diff-names` 146 unique 146, `namestatus M58 A88 D0` = manifest delta, `old145 src 145` missing-in-patch 0, headers-vs-names mismatch 0; base409 `gen-head 409b292…` + `gen-tree/proof-tree/manifest_tree_actual 8ce36998…d4d4f…` (actual, not prose typo); saved apply raw `check 0` (stdout 0B), `apply 0`, `fullverify FULLVERIFY-OK 0`, `diff-check 2` whitespace only. Correct actual base409 tree confirmed from saved raw + manifest, no new apply.

File existence: all 3 roots exist; 777 each present — no absence to rehydrate, no silent rehydrate performed.

Other scopes unchanged: affected original13 (8 pass +5/7 ERROR), narrowed8 separate, test-only 4-file adapt final5 PASS, parent-source outer DB HEAD 4daf limitation, CURRENT Weekly/Longform Layer-B 4 pins (not full777 cert). No full history/State cert.

(End of addendum — end of review)
