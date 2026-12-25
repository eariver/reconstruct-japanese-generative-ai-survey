# CURRENT proof v4 — both routes (offline, isolated fixtures)

**Result: both routes executed once in fresh isolated fixtures; positive `CURRENT_PROOF_VALID` → same-proof drift refusal of an actual changed reader-derivation byte (`BASIS_CURRENT_TOOL_DRIFT`) → exact restore → same-proof positive. No proof reseal, no retry, no unexpected failure.** Candidate-work remained unchanged and no pycache was created. Prior `current-proof/`, `current-proof-v2/`, `current-proof-v3/` failures were preserved.

## Scope and environment

- Authorization: `notes/rephase-1-reader-repair-20261223/astra-resolution.md` §9 with §7/§8 controls.
- Frozen source: isolated author copy `.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work` checked read-only against `source-epoch/expected782.json` (782 rows, SHA256 `23afb2afaefea1dc5aa9b6607659a1548f0f05b8f32919e48a0d227c1902195f`; 782/782 match; no pycache/pyc).
- Runtime scratch: `.rephase-1-editorial-runtime/reader-current-v4-20261225t112000z` (workspace-local TMPDIR; bytecode-off; isolated fixture copies only).
- Process env: `PYTHONUSERBASE=/home/eariver/.local`, no `PYTHONNOUSERSITE`; Python 3.14.4 (`/usr/bin/python3 -B`); `PYTHONDONTWRITEBYTECODE=1`, `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`; no Git root overrides, network, installs, subagents, config/HOME changes. Verified v3 dependencies visible (`jsonschema` 4.23.0, `pypdf` 6.16.2).
- New v4 harness and read-only static preflight are in scratch (`run_current_proof.py` `e1505da6…`; `preflight_static.py` `d4ad41e2…`); static preflight confirmed closure/membership/counts and generated lowercase IDs before execution.

## Fresh fixtures (each route separate, normal process-scoped identity)

| | Weekly | Longform |
|---|---|---|
| Boot seed | `versioned-renewal-bootstrap-20261023T194449Z/bootstrap-weekly` | `.../bootstrap-longform` |
| Issue / prior prop | `2026-W37` / `wk-boot-1` | `SP001` / `lf-boot-1` |
| Parent | `721a04d85532d7855f3e54cc411f5847c787726e` | `721a04d85532d7855f3e54cc411f5847c787726e` |
| Fixture HEAD | `37198863be858f875fd34f421077371eb3630321` | `bb2645a5d49129cbc5fcc20552ea8c85f0d28ca4` |
| Tree | `75e88b111a18e99d08a9d8e58d4fc5177171c154` | `75e88b111a18e99d08a9d8e58d4fc5177171c154` |
| Source paths / changed | 782 / 126 | 782 / 126 |
| Generated renewal_id | `reader-current-proof-weekly-20261225t112000z` | `reader-current-proof-longform-20261225t112000z` |

Commit was meaningful (126 source changes), normal hooks/sample-only (0 active), no amend/empty/bypass/cleanup; fixture `.git` is a real independent copy with 0 object inodes shared with seed, 0 link count >1, no alternates/commondir/config.worktree, inert origin, verified fixture toplevel/git-dir cwd.

## Actual proof results

| | Weekly (`WEEKLY_GENERATED_V2`) | Longform (`LONGFORM_GENERATED_V1`) |
|---|---|---|
| Basis (path relative to fixture work) | `sources/2026-W37/publication/v2/editorial-corrections/wk-boot-1/renewals/reader-current-proof-weekly-20261225t112000z/renewal-basis.json` | `sources/SP001/publication/v2/editorial-corrections/lf-boot-1/renewals/reader-current-proof-longform-20261225t112000z/renewal-basis.json` |
| Basis file SHA256 / bytes | `4ad4bacbf017efe0d96cc75f1ca419f966c248640376064717c76fdfb729af1c` / 26874 | `3f880413bb653cfd1c3e2c3d0e2286a47cbde3f99213138f2b79179409d991df` / 26766 |
| Proof path (relative to fixture work) | same renewal dir `/renewal-source-proof.json` | same renewal dir `/renewal-source-proof.json` |
| Proof file SHA256 / bytes | `d735f1308ad44389fea09ec4e76de7cd6bc83f1d614aa10db2065d7e5f371447` / 25745 | `8d9e8adf0a1abff9e1c8687d6435848ec5fd68be29597ed0e4a0cd6279a3c275` / 25654 |
| Positive | `CURRENT_PROOF_VALID=true`, closure 70 | `CURRENT_PROOF_VALID=true`, closure 70 |
| Canonical reader digest | `b5c52c4083e07d275298a332b9de6db6f7d5e65925d560f54a580f980a40f6f5` | `e5105b317d65fb7d805520a3dbfe9b973141f241c02cb70c3a9e3dbd9a1a5c12` |
| Drift mutant (same proof) | `scripts/survey_weekly_derivation_v2.py` SHA `03c37c60…`→`74438750…`; refused `BASIS_CURRENT_TOOL_DRIFT: proof closure drift: scripts/survey_weekly_derivation_v2.py` | `scripts/survey_longform_derivation_v2.py` SHA `4171b5ea…`→`2b9f28ce…`; refused `BASIS_CURRENT_TOOL_DRIFT: proof closure drift: scripts/survey_longform_derivation_v2.py` |
| Restore | original exact SHA restored; same proof file SHA unchanged; `CURRENT_PROOF_VALID=true` | original exact SHA restored; same proof file SHA unchanged; `CURRENT_PROOF_VALID=true` |

Proof file was byte-unchanged across positive → drift refusal → restore positive (no reseal); basis file unchanged. Session checks: reviewed-reader bytes matched canonical surface bytes, all 11 accepted refs and 2 authored refs equal basis; defaults `REUSED_TARGETS`; 70 dependency/closure rows sorted; `basis.current_tool_epoch.closure == proof.dependency_closure` (70). All 36 loaded `scripts.*` modules resolved under the fixture worktree (0 outside); namespace path only fixture `scripts`; candidate-work was never loaded.

## Path bindings, closure scope and negatives

- Manifest binding: all 782 fixture source paths match `expected782` bytes/SHA/modes; `782×100644` + `1×100755` (`scripts/survey_core_execution_bridge_v2.py`); post-run candidate source and both working State stats unchanged.
- Seed authorship is synthetic legacy inert (`seed_authoring_input_bytes` 634 weekly / 5348 longform; keys no `reader_body`; hashes `6cde6624…` weekly, `62112934…` longform). It is **not** new-format R2 authorship; R2 operational inputs were not read/consumed (`new_format_authorship_exercised_by_seed=false`), and no real W34/SP data, publication, State or Gate was touched.
- Closure family `G76`: pipeline contract files 76 exact unique paths; quality files 3. Renewal closure 70/route, union 73; all 70/route and 73/union rows match `expected782` bytes/SHA; route totals 3,678,929B weekly / 3,705,154B longform / 3,730,437B union. Freeze-changed paths in closure matched expected782 (including modified reader schemas `cea487fe…` / `5ec24c97…`, weekly/longform derivation & semantic publication, agent control, evidence, renewal source, reader gate).
- Distinctions: control roots are 85 literal paths (4 directory roots `config`,`schemas`,`scripts`,`.github/workflows` + 81 file paths; all 81 in expected782); **pipeline** is 76 contract paths; **renewal closure** is 70/route (73 union); **staged replay** `_route_code_deps` is 70/route and set-equal to renewal closure; **route receipt replay** closures are 36 weekly / 41 longform. These were not conflated.
- Post-run: fixture source 782 still matches `expected782`, source status clean, fixture HEAD unchanged, fixture/candidate pycache empty, prior failure evidence files untouched.
- Limits: no reconstruct Git/status/log/HEAD/readback, no network, no installs/subagents, no old script execution; no TeX/PDF build, semantic/visual review, genuine Human approval, writer dispatch, or adoption. Raw logs/outcomes and synthetic basis/proof copies are under `raw/` and `data/`; compact machine summary with evidence hashes is `machine.json`; static preflight is `raw/preflight-static.json`.
