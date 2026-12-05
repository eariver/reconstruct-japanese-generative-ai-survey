# Independent bounded export check — outputs/architecture-review-2454e54e

Independent checker only. Not new semantic/R4. No approval.

- Source (isolated only): `2454e54e82d438d1398c863bfd9dd6e7bccd134a`, tree `a5483f43f7fcab28a983e83ccb703623bdcea4e3`, parent `deaa75b0e10189334eb30583b5fcc3878ff3b701`
- Bare: `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/review-origin.git` (on-disk only). Final verify: read-only `git --git-dir=<bare>` with `env -i GIT_NO_LAZY_FETCH=1 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_OPTIONAL_LOCKS=0`, cwd `/tmp/opencode`, no fetch. No reconstruct Git/status/log/HEAD, no Human readback/commit/push, no network/project imports/tests/State/source changes/subagents. Prior initial check used `GIT_LAZY_FETCH=0`, cwd `/tmp` — see Correction appendix; do not claim old env proved disabled fetch.
- Pack: `outputs/architecture-review-2454e54e/` — `README.md`, `export-manifest.json`, `verification-report.md`, `verification-report-machine.json`, `snapshot/` 75 files.
- Verdict: **PASS (bounded export integrity only)** — 75 / 19910063 bytes / blocker none.

## Mechanically computed result

- `snapshot/` inventory: 75 files, 19910063 bytes, matches `export-manifest.json` `total_files:75`, `total_bytes:19910063`.
- Split: 35 `review-data-retained` + 20 `2026-W34` + 20 `SP-efficient-llm-2026`, other 0. Categories: retained 35, product 14, checkpoint 4, stage-review 4, stage-validation-report 4, profile 2, state 2, research-evidence 2, research-materiality 2, research-completeness 2, research-views 2, prearch-record 2.
- `local_export_path` set == actual `snapshot/` set, no extra/missing. Modes all `100644`, 0 symlink, 0 `.git`/Gitlink/runtime, 0 executable-bit, regular files only.
- Committed-blob check (isolated bare): 75/75 `ls-tree` mode `100644` + blob OID match manifest, `cat-file blob` SHA256+bytes match manifest and exported file bytes, no mismatch. Full OIDs 40-hex, SHA256 64-hex. Snapshot SHA/tree/parent 40-hex valid.
- Core 8 Gates: manifest `core_gates` 8 == `exports is_core_gate` 8, SHA+bytes match files. 6/8 (W34/SP attention/summary/architecture) match `SELECTION_COMPLETE.json` artifacts SHA and file bytes. 2/2 production-state self-hash match manifest + `production-profile.json` SHA referenced in State matches file. `EVIDENCE_REVIEWED.json` matrix/selection artifacts match files (products).
- State: both `lifecycle_state: ARCHITECTURE_ESTABLISHED`, `human_gates: pending/pending`, `human_gate_provenance: null/null`. `triplet_same_path_hash` holds; `record.json` 4 typed refs SHA match active `w34-repaired-20261112-r2` / `sp-repaired-20261112-r2` files, paths contain active r2, no old inactive substitution.
- Full snapshot `ls-tree -r` 12347 entries; 75 original paths subset, confirming selected-display, not full snapshot backup/restorable bundle/full Raw/HTML.
- Links: pack `README.md` 49 markdown links, 49 total; 0 fail. No actual `github/blob/2454` URL (0). Disclaimer mentions prohibition only; large JSON Raw/download note kept. Root `README.md` new entry 4/4 resolve (`outputs/architecture-review-2454e54e/README.md`, `export-manifest.json`, `verification-report.md`, `outputs/rephase-1-architecture-review-surface-assessment.md`). Old copied-doc raw relative paths intentionally kept; mapping via `snapshot/review-data-retained/_mapping.json` (`original`→`retained`) + `_inventory.json`, per pack README.
- Scope: selected display 75/19910063, not complete authority bundle/full snapshot Git backup, not Human approval. Source 2454 distinct from reconstruct publication commit; no `github/blob/2454` assumption.
- Secrets: targeted scan for `PRIVATE KEY` header / `ghp_/gho_/xox/AKIA/AIza` patterns, 0 hits for those patterns only (values never printed). 0 `.git` entries observed. No blanket claim beyond scoped patterns.
- Hash-length validation: all 75 blob OIDs 40-hex, all 75 SHA256 64-hex, commit/tree/parent 40-hex, via computed bytes, not manual transcription.

## Author deviation / root qualification (recorded, not re-executed)

- Author reported 2 expected digest transcription errors corrected by source re-read, plus deletion/re-execution of new partial pack contrary to STOP; initial failed bytes lost. Recorded in `verification-report.md`, root-qualified. Final 75-file match supports current copy only, not clean-attempt or retroactive permission.
- Root fixed public README parent vs snapshot-tree distinction; `snapshot/` 75 bytes unedited. Independent check confirms tree `a5483f43...` vs parent `deaa...` separation in pack README/manifest.

## Tool / bounds

- `apply_patch` preferred but unavailable; used `write` + stdlib fresh read-only Git subprocess + new pack-only exclusive writes (fallback disclosed). Initial checks ran with cwd `/tmp`, no checker scratch files written to `/tmp/opencode` (existing `/tmp/opencode/*` are prior author/export artifacts, not checker writes); final 75-blob re-verify ran with explicit cwd `/tmp/opencode` and summary saved to `/tmp/opencode/independent-75-final-verify.json`. No old runner, no subagents.
- Existing files unedited. New files only: `independent-export-check.md`, `independent-export-check.json` in same pack. No self-hash, no excess raw thousands.
- Last prepublish check only. No broader audit, no old global entry cycle. Root commits/pushes afterward.

Return: 75 / 19910063 bytes / check files 2 / blockers none.

## Correction appendix (root request, 2026-12-05) — preserves prior, appends fix

- Prior tooling line claimed `GIT_LAZY_FETCH=0`, cwd `/tmp`. Correction: requested is `env -i GIT_NO_LAZY_FETCH=1 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_OPTIONAL_LOCKS=0`, explicit cwd `/tmp/opencode`. Do not claim old `GIT_LAZY_FETCH=0` proved disabled fetch.
- Actual cwd: initial 75 checks ran with cwd `/tmp`; no checker scratch files were written to `/tmp/opencode` (existing `/tmp/opencode/*` are prior author/export artifacts). Final 75-blob re-verify ran with explicit cwd `/tmp/opencode`, summary saved to `/tmp/opencode/independent-75-final-verify.json` only.
- Prior line 19 contained invented breakdown `(35 snapshot + 4 tracked outside + 3 pack meta + 7? counted as 49 total; 0 fail)`. Correction: keep mechanical `49 total; 0 fail` only (corrected above).
- Secrets: prior `0 hits` scoped to targeted patterns only; correction clarifies no blanket `secrets none` claim. Prior `No .git` meant 0 `.git` entries observed in `snapshot/`.
- Final re-verify (correct env, read-only explicit bare, no network/query-missing/root-git): 75/75 `ls-tree` mode/blob-OID + `cat-file` bytes + SHA256/size + exported-copy bytes match `export-manifest.json`. `bad_rows: []`. See `independent-export-check.json: final_verify_correct_env` (mechanically saved, no hand hashes).
- No new broad tests/semantic/R4/body review or extra exported files. No modifications other than these 2 check docs; root/pack README, exported 75, manifest, verification reports untouched. No subagents/commit/push; root publishes after.
