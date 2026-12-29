# Independent terminal verification — both frozen sets (2026-12-29 JST)

**Verdict: `BOTH_FROZEN_SETS_CONFIRMED__BOTH_SUPERVISORS_FAILED_PRESERVED`.** Both isolated frozen sets in `.rephase-1-editorial-runtime/preview-retention-20261227T193224Z/candidate-work` are complete and valid for the Freeze Commit Point. Both prior supervisor failure records remain `FAILED` and are preserved unchanged; they are execution-accounting failures after successful children, not product failures. No unresolved predicate. Machine companion: [independent-terminal-machine.json](independent-terminal-machine.json).

Generated UTC: 2026-12-29T01:20:48Z. Read-only stdlib `python3 -B`, serial, `nice` value 10, `RLIMIT_AS` 4 GiB (soft/hard); no Git command/subprocess, no project/runner import or execution, no network, no subagents, no runtime or prior evidence edits. Only the two new report files were written in this packet.

## Supervisor failures kept distinct from actual outcomes

- `execution/run-freeze-01/failure-supervisor-20261228T201018Z.json` (7,532,598 B `a4bb771c9c2d1b99a544bb48aa48fec51095e9fcc9291e7a74714fa315948eb8`): `FAILED`/`supervisor` at 2026-12-28T20:10:18Z, `PreflightError` `post:SP:ADVANCE:worktree: exact file path set:`. `preparation-v2/data_preflight.py:418` computes `expected_after = set(before_files) - set(allowed_modified) | set(allowed_new)`, dropping the modified State from the expected set; line 419 then rejects the actual present State. All three SP children returned 0. `SP-ADVANCE-post.json`, `post-observation.json` and `run-evidence.json` are absent as expected; no W34 raw files exist in this run.
- `execution/run-freeze-02/failure-supervisor-20261228T205516Z.json` (13,507 B `4ad5fa204087b0b9297e8f9a8efce24443853aefbf34b30e290fb2661f241c37`): `FAILED`/`supervisor` at 2026-12-28T20:55:16Z, `KeyError: 'freeze_rel'` at `weekly-02/supervisor.py:868`. Line 842 `sp = route_posts[short]["ADVANCE"]` in the W34-only loop is the **W34** ADVANCE post (variable name `sp` is misleading); line 866 iterates `("freeze_rel", "manifest_rel")` path keys and line 868 indexes the post record with them instead of `freeze`/`manifest`. All three W34 per-step posts and children completed. `post-observation.json` and `run-evidence.json` are absent.

All missed final aggregate predicates were independently recomputed and PASS: exact W34 delta vs SP post baseline (5 new + 1 modified State, modes `0o664`, unchanged files/dirs exact), final copy `.git`/bare unchanged, both routes' protected inputs, SP post baseline preserved, both final-route records, and corrected freeze/manifest/report/review-input/checkpoint file pin checks. Full details in the machine JSON.

## Frozen sets, transitions, reports and checkpoints

- Commit `7b58f2810d91f38cc1006a619b40a091fa1d2e4b` (346 B content `cc25b024f5c49e66086833cb7ac9c28bb938d7da91d89135d93e0029c3cb062d`, tree `541b1df45c0049b836d2df16d8ad788a3dea1718`, parent `a7ed649f1e2cfdc947ebc74d87036a72239d2e0b`, parent tree `dca843ff88923b095e12048fa1a250168dc5acec`) verified in copy and bare; 27-commit available first-parent chain to shallow `774dd39a951c9ac3818e83dfffd4c7666efb0a20`; parent→result delta 7 added/4 modified/0 deleted, 12,463 leaves vs 12,456 parent leaves, 271 unique trees/312 occurrences.
- Pre-states from committed tree `7b58f281`: SP blob `f752f47d…` 6,523 B `ebe57038…`; W34 blob `ead5926d…` 6,328 B `74841395…`. Reviewed parent `a7ed649f` state blobs: SP 6,200 B `8bde1d6a3e7b92a6ca150f988142d28996e1201d20324bf8d83a46e6c544c439`; W34 6,031 B `ed7782721e812730531ad2f08fb0acf9401ea7abb22a27035bf8f396d360205c`. Review records pin reviewed commit `a7ed649f…` and those exact reviewed-state hashes.
- Both post-States are byte-exact reconstructions from the committed pre-state plus the transition only: `machine_checkpoints.freeze="passed"`, `checkpoint_provenance.freeze` exact checkpoint ref, `lifecycle_state="FROZEN"`, history append `RELEASE_CANDIDATE→FROZEN` at the checkpoint `recorded_at` with commit `7b58f281…`, `next_action="stage:release"`, `terminal_reason=null`, history 10 rows, Human gates preserved, release pending/null.
  - SP: `cb31e7f43683a7384bc7462939b98c97b66a21843e00b359612cd305c2a00e1b` 6,886 B, checkpoint `0ef56917…` recorded 2026-12-28T20:08:28Z.
  - W34: `d957a3ba50e432ab3dbbac268cf4b6e0936030d7ba3172219ed3ec406a722e21` 6,678 B, checkpoint `7915cd75…` recorded 2026-12-28T20:45:13Z.
- Both stage reports and both checkpoints have **exactly 3 artifact rows** in order `freeze-record`, `release-manifest`, `visual-review-record`, exact paths/hashes matching actual files (visual = candidate's immutable pre-preview `publication/v2/visual-review-v2.json`), plus exact `CORE_STAGE_CONTRACT` PASS fields, contract, implementation `7b58f281…`, pre-State/Profile refs, exact report-verification result in checkpoint, and deterministic review input with no caller status. Checkpoint `recorded_at` falls in its advance child window; report `recorded_at` in its stage-validation window.
- Approvals/Candidates/PDF/source/Gate bindings verified for both routes: approval JSON keys/fields and approval ID, approval snapshot bytes = approval bytes, publication review record (reviewed commit/state, artifacts), review index, architecture approval/record/memo pins, snapshots/candidate internal digest recomputed, linked manuscript/source/PDF/quality bundle/semantic/visual refs with sizes/hashes, PDF 65 pp (`347e0dd1…`/748,333 B) and 15 pp (`ac61e780…`/380,581 B) by decompressed PDF page objects, contract hashes recomputed from actual config/contract files, profile-derived identities `special/efficient-llm-2026` / `weekly/2026-W34`, prearch record self-digest/artifact/completion bindings, guard absent. Freeze records and manifests are exact canonical payloads; isolated `AUTHORIZED` manifest is not release authority.

## Six real children, supervision and UTC

All six children: returncode/exit_status 0, `leader_reaped=true`, `group_gone_after_reap=true`, `group_cleanup_failed=false`, `exception=null`, `timed_out/term_sent/kill_sent=false`, empty stderr, stdout bytes/hash matching supervision, exact argv/env/isolation, correct DATA→marker→REAL→child→post chain. Serial order is non-overlapping; all product mtimes and recorded timestamps fall in their child windows.

| Child | Window (UTC) | Wall (s) | Key recorded timestamp |
|---|---|---:|---|
| SP FREEZE | 20:06:33–20:07:23 | 50 | `frozen_at` 20:06:54Z |
| SP STAGE_VALIDATION | 20:07:26–20:08:24 | 58 | report `recorded_at` 20:07:27Z |
| SP ADVANCE | 20:08:27–20:10:16 | 109 | checkpoint `recorded_at` 20:08:28Z (no post JSON due supervisor post-check failure) |
| W34 FREEZE | 20:36:14–20:40:22 | 248 | `frozen_at` 20:38:01Z |
| W34 STAGE_VALIDATION | 20:40:25–20:45:09 | 284 | report `recorded_at` 20:40:26Z |
| W34 ADVANCE | 20:45:12–20:55:12 | 600 | checkpoint `recorded_at` 20:45:13Z |

Review input was created after verified report PASS and before advance: mtimes report < review input < checkpoint < State; install UTC equals advance start; install checks all pass. Run 1 failure (20:10:18Z) precedes the separate W34 run start; run 2 failure (20:55:16Z) follows W34 advance end. Failure partial observations: run 1 matches 5 SP new + SP final State + historical W34 pre-State (6,328 B `74841395…`); run 2 matches all 6 W34 paths.

## Delta, inventories, Git stores and release absence

- Final worktree: **12,429 files / 283 dirs / 353,304,397 B**, inventory `065f108bab77ede5364b3c05177c422445fd3c96cc76cf9c00aee1f302bb3e2a`, content `44d26b24b73b251b44d374fb53fe76704eab0dd9a11243ffb8b14e1563a11cc8`, dirs `28bc5bd2…`, nodes `622e52e3…`, `nlink_not_1=0`, no nonregular entries.
- Reconstructed base (remove 10 new + restore two committed pre-State blobs) matches entry pins exactly: **12,419 files / 283 dirs / 353,288,596 B**, inventory `356ec041…`, content `5afa40da…`, dirs `28bc5bd2…`.
- Reconstructed intermediate SP post (remove W34 5 new + restore W34 pre-State) matches plan/independent-SP pins exactly: **12,424 files / 283 dirs / 353,296,678 B**, inventory `83eeaf0d…`, content `5b7cd108…`, dirs `28bc5bd2…`.
- Exact delta vs base: **12 paths = 10 new + 2 modified State, 0 deleted** (SP 6 + W34 6). W34 delta vs intermediate SP post: **6 paths = 5 new + 1 modified State, 0 deleted**; SP baseline preserved. All 12,463 base tree leaves match index; 44 absent files equal 44 skip-worktree paths; no other worktree changes.
- Copy `.git`: 4,075 files/279 dirs/87,597,299 B inventory `7622cf09…`, content `ba5f1fff…`, dirs `79eedc34…`, nodes `4d8dc63a…`; objects 4,041/84,888,290 B digest `217d8055…`. Bare: 3,692/268/101,991,778 B inventory `7a9ff41e…`, content `42c65ce8…`, dirs `8cdd01b7…`, nodes `b61c9cee…`; objects 3,669/101,965,330 B digest `39d998e8…`. All match entry/plan pins; index 2,674,098 B `03630e0ba93178e9b0f7b19e1f928258b39dd126adc912d93db780085b6dc798` unchanged (v3, 12,463 entries, `TREE` root `541b1df4…`, 12,462×`0o100644` + 1×`0o100755`, 44 skip-worktree); refs/HEAD/shallow/isolation pins unchanged; copy/bare distinct stores with no alternates/packed-refs/locks/tags/shared-index.
- Release absence: for both routes guard `acceptance-revision.guard.json`, `merge-verification-v2.json`, `release-record-v2.json`, and checkpoints `FROZEN.json` are absent from worktree, index and base tree; no `FROZEN.json`/`release-record-v2.json`/`merge-verification-v2.json`/guard paths anywhere in worktree; both States have release checkpoint `pending`, provenance `null`. No Release workflow was performed.

## Actual full pins — all 12 exported paths

| Route / change | Path | Bytes | Mode | SHA-256 |
|---|---|---:|---|---|
| W34 new | `sources/2026-W34/publication/v2/freeze-record-v2.json` | 997 | `0o664` | `679d76d6510050bec7b741b3c9104c23cd183ed7e6f8d0937c92823cfabd9379` |
| W34 new | `sources/2026-W34/publication/v2/release-manifest-v2.json` | 596 | `0o664` | `1ac1fd14a6c9129a37647b081b7264fc1d8097b316ed09d2ac0fb470ab613cef` |
| W34 new | `sources/2026-W34/orchestration/v2/stage-validation/stage-validation-freeze-W34.json` | 1,850 | `0o664` | `3723202dd03a939e85ed9a6d46284a9f9be2985b44fb00311d5af9564f6b8cbd` |
| W34 new | `sources/2026-W34/orchestration/v2/stage-reviews/freeze-advance-stage-W34.json` | 966 | `0o664` | `f1faafb538ef59377fa24730100ea5a53954640cef1e82c319a8e6fa3031c822` |
| W34 new | `sources/2026-W34/orchestration/v2/checkpoints/RELEASE_CANDIDATE.json` | 2,960 | `0o664` | `7915cd75eb757bb3c1c0bc75beef16a7888154ce7096f06bcd1ad9ba2efecf6a` |
| W34 modified | `sources/2026-W34/production-state.json` | 6,678 | `0o664` | `d957a3ba50e432ab3dbbac268cf4b6e0936030d7ba3172219ed3ec406a722e21` |
| SP new | `sources/SP-efficient-llm-2026/publication/v2/freeze-record-v2.json` | 1,071 | `0o664` | `6a46bbc3a2b4db53a461b5ce8328f045a02f51d0b319ba0ad4fd92e9343097db` |
| SP new | `sources/SP-efficient-llm-2026/publication/v2/release-manifest-v2.json` | 655 | `0o664` | `fe9342b1f1a7d7ee8860a380a70228f8f33a20d8e00ce4c850ed321e695cf336` |
| SP new | `sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-freeze-SP.json` | 1,928 | `0o664` | `fe4af6979b09cf0686fe1939fde217516fdb6267820c95499a3a27b73a58cb76` |
| SP new | `sources/SP-efficient-llm-2026/orchestration/v2/stage-reviews/freeze-advance-stage-SP.json` | 1,003 | `0o664` | `a89f4b820ca98016aa2b401d9c15cbc26704a25e82ff14041588a664c89f8984` |
| SP new | `sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/RELEASE_CANDIDATE.json` | 3,062 | `0o664` | `0ef56917bfd768acc3b0f8bf9999fe7a6b3531be0f2b2baccfcd15ff640a5189` |
| SP modified | `sources/SP-efficient-llm-2026/production-state.json` | 6,886 | `0o664` | `cb31e7f43683a7384bc7462939b98c97b66a21843e00b359612cd305c2a00e1b` |

Machine JSON includes all 12 pins with nlink, mtime ns/UTC, worktree Git blob OID, before-base blob/sha/bytes for modified State paths, plus raw run file pins, child supervision details, final route records, inventories and known limits.

## Checks, timing, limits

- **2050/2050 independent checks passed; 0 failures; unresolved predicates: none.** Verification run UTC 2026-12-29T01:20:44Z–01:20:48Z, elapsed **3.736 s** (phases: worktree inventory/delta 2.052 s, Git inventories/index 0.890 s, Git objects/trees 0.075 s, routes 0.075 s, children 0.016 s, step trees/final aggregate 0.464 s, entry-machine bindings 0.007 s, other phases ≤0.079 s).
- **Known limits:** read-only filesystem/stdlib only; no new semantic/visual review, Human consent or publication acceptance; no Git command or project/runner execution/replay; full `.git`/bare byte/metadata equality with entry carries its prior closure verification (tree/commit/relevant State blobs re-parsed directly); custom read-only pack reader; timestamps compared at canonical second granularity with full ns pins recorded; supervisor failures retained and no aggregate post record fabricated; local-only evidence, no off-host backup or release.
- **Nonblocking metadata notes:** `weekly-02/preparation.json` `old_plans_raw_preserved` truncates the old run-freeze-01 failure hash to `a4bb771c9c2d1b99` (file itself preserved with full hash above). Entry-machine object-digest labels `7332e5df…`/`8f777579…` differ from preparation-v2 objects_summary digest `217d8055…`/`39d998e8…`; full `.git`/bare inventories match entry and plan exactly.
