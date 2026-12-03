# Independent SP Selection advance resolution — r2 child SUCCESS with observer before-image defect (read-only)

Reviewer: fresh independent actualState/operation reviewer, not source author/operator/root. No Sol/Astra/Human attribution, no model fabrication.

Scope: read-only. NO Git/project imports/runtime/tests/network/source-State writes/subagents. Stdlib `hashlib/json/pathlib/os/stat` only via `python3 -c` + Read. No reconstruct status/log/HEAD/Commit readback, no Git CLI. Raw unchanged; no replay/rollback/cleanup.

Read:

- `notes/rephase-1-stage-validation-scaling-repair-20261123/astra-repair-resolution.md` §§17–20 FULL
- Real frozen copy `.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work` (deaa/e59/7aa776, read-only)
- `execution-harness-20261125T113314Z/raw/SP-stage-scaling-selection-advance-r2/{mandatory-gate,argv,child-record,child-stdout.bin,child-stderr.bin,RESULT,advance-post-error,harness-meta,plan-copy,post-inventory}.json|bin` (gate before full 38a634…/4266, child stdout/RESULT post)
- Actual SP State `sources/SP-efficient-llm-2026/production-state.json` + actual CP `orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json`
- Retained identical before-State (read-only sources, not Git): `.../stage-validation-scaling-implementation-20261124T160500Z/candidate-work/.../production-state.json` + `.../prior-artifact-reader-real-20261122T065145Z/candidate-work/.../production-state.json` (both full before 38a634…, known prior R2)
- R2 inputs: `.../stage-reviews/stage-validation-scaling-selection-r2.json` 4839 d774…, CORE report `.../stage-validation/stage-validation-scaling-selection-r1.json` 1704 09f843…
- Harness `operation-harness-v5.py` 158218 85545194…, reviewed plan 222673 67363dda…, EXECUTE plan 222672 79856dd4…, FULL776 manifest `preflight-setup/full776-expected-manifest-20261125T121223Z.json` 195898 b0cc3104…

## Verdict

**NORMAL_SELECTION_ADVANCED_WITH_OBSERVER_DEFECT**

Meaning: normal `advance-stage` child succeeded (exit 0, 105.2s, canonical checkpoint + SELECTION_COMPLETE State with exact authorized delta); harness wrapper `advance-post-failed` is a distinct observer defect (read live State path as “before” after child). Preserve both: child SUCCESS, wrapper FAIL. NO replay/rollback/rerun. Only pending W34 report is noted; this is NOT Architecture HUMAN PASS, NOT R4/audit/adoption/savings, NOT Human approval.

No permission for next operation. W34/Architecture remain unexecuted.

## Child vs wrapper (distinct, both preserved)

- Child: `pid==pgid 2175927`, `exit_code 0`, `timed_out false`, `wrapper ok`, `wall_s 105.2086102059111`, `utc_start 2026-11-29T15:59:39.949306+00:00`, `utc_end 2026-11-29T16:01:25.158050+00:00`, `stdout_bytes 279 sha256 72d25939d724c458b4675464699378386a0b37c4d547f53dc215d98aed94dee2`, `stderr_bytes 0 sha256 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- Child stdout bytes (exact): `{"state": "sources/SP-efficient-llm-2026/production-state.json", "checkpoint": "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json", "lifecycle_state": "SELECTION_COMPLETE", "next_action": "stage:architecture", "terminal_reason": null}` + newline.
- Wrapper: `wrapper_final advance-post-failed`, `advance_post_error FAIL-CLOSED: SelectionAdvance lifecycle_state must be EVIDENCE_REVIEWED→SELECTION_COMPLETE, got SELECTION_COMPLETE→SELECTION_COMPLETE`. `preserved_ok true`, `absent_error null`, `report_fields null` (advance-only, no report). Marker `SP-stage-scaling-selection-advance-r2.marker.json` consumed and preserved; r1 marker untouched.
- Cause: harness read same mutable State path after child as both before and after. Gate `mutable_before_ok` was verified pre-child (38a634…/4266) but no exact before bytes were saved in raw dir; postcheck therefore compared after-vs-after. This is observer DATA defect, not child semantic failure. Independent reviewer confirms gap and does NOT pretend harness success.

## Gate-expected before image vs retained after-the-fact comparison (NOT contemporaneous raw new)

- Gate `mandatory-gate.json`: `actual_head deaa75b0e10189334eb30583b5fcc3878ff3b701`, `actual_parent e59fa9bc5f323a640fd922412de7757e60eb5944`, `actual_tree 7aa6859c75655495f406f6fb345151ae840b8295`, `full776_committed_ok 776`, `full776_working_ok 776`, `preserved_exact_ok 36`, `absent_ok 6`, `mutable_before_ok .../SP-efficient-llm-2026/production-state.json`, `toplevel .../stage-validation-scaling-real-20261125T120751Z/candidate-work`.
- Plan `material_expected.mutable_before_one_State[0]`: `38a6341107a401128d32537cda101321b42b5ec9088d07baba43b2adc4014bde /4266`.
- Retained identical before images (read-only, after-the-fact comparison, NOT contemporaneous raw new): both protected author copy and saved e59 real copy hash `38a6341107a401128d32537cda101321b42b5ec9088d07baba43b2adc4014bde /4266`, byte-identical (`before1==before2 True`). Required `before_image_hash == gate_expected` holds.
- Explicit limit: raw dir contains NO saved before-State bytes. Retained comparison honestly labels after-the-fact identity; it does not manufacture missing contemporaneous raw. Future harness must save exact before bytes exclusively in raw dir before spawn per §20.

## Actual SP State + CP header bindings (factual)

- Actual SP State now: `db0eb0f1992bf3559ff7b626f8ea3e918679e54e449687abf14ea6956d24f2aa /4655`, `lifecycle_state SELECTION_COMPLETE`, `next_action stage:architecture`, `terminal_reason null`, `target_gate ARCHITECTURE_REVIEW`.
- Actual new CP: `636e2c6c10e400fa4d26895c66b02bcefa174d91b24dc85ad7c898e73cf178c5 /6680`, path `sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json`.
- Source/header bindings: `repository_commit_sha deaa75b0e10189334eb30583b5fcc3878ff3b701` in both State history last row and CP `implementation.repository_commit_sha`; `orchestrator_version survey-production-core-v2/0.15-postintegration-transport-thematic`; contract `pipeline 3adfbda2…`, `quality b5b955d2…`, `research_profile 0f575e6d…`, `publication_profile a6859559…`.
- CP `recorded_at 2026-11-29T15:59:40Z` == State history last `recorded_at`; child `utc_start 15:59:39.949Z` immediately precedes it (normal clock order).

## Allowed State delta (exact, no other top change)

Top keys identical (18 keys). Changed 5, one null-held constant counted in allowed 6 per root:

1. `lifecycle_state`: `EVIDENCE_REVIEWED` → `SELECTION_COMPLETE`.
2. `machine_checkpoints.selection`: `pending` → `passed` (all other machines unchanged; architecture/draft/validation/publication_preview/freeze/release still `pending`).
3. `checkpoint_provenance.selection`: `null` → `{path sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json, sha256 636e2c6c…178c5}` (repo-relative CP + actual hash; all other roles null/unchanged).
4. `history`: prefix 4 unchanged + one exact `{from EVIDENCE_REVIEWED, to SELECTION_COMPLETE, recorded_at 2026-11-29T15:59:40Z==CP recorded_at, repository_commit_sha deaa75b0…3b701==expected_head}`.
5. `next_action`: `stage:selection` → `stage:architecture`.
6. `terminal_reason`: `null` held (allowed constant, no Human/exception change).

Unchanged: `human_gates {architecture_review pending, publication_preview pending}`, `human_gate_provenance {null,null}`, `profile aff05fd5…`, `contract`, `implementation.repository_commit_sha 48082356…` (execution identity, not source deaa), `issue_id/research_profile/publication_profile/schema_version/target_gate/legacy_compatibility`, all other `checkpoint_provenance` (discovery/screening/evidence/materiality/completeness exact, architecture/draft/validation/publication_preview/freeze/release null), full `history[0..3]`.

## CP parsed schema / report / review bindings (no new Human approval)

- CP `schema_version 2.0-rc1`, `issue_id SP-efficient-llm-2026`, `from_state EVIDENCE_REVIEWED`, `to_state SELECTION_COMPLETE`, `checkpoints [selection]`, `summary Selection SP-efficient-llm-2026 EVIDENCE_REVIEWED→SELECTION_COMPLETE: 130 selected, 9 packages, bounded R2 review, normal CORE report 09f843b53e04e1c6eb9a0ed7ac7c4a09f932bddd1bf46988c67cc187c4d65edf`.
- Artifacts exact: `candidate-matrix 2f62e2a82af38ce0d8d9eaa405399a1b24df5b70d62a9872f3d5aa8549d81a8b /239359`, `candidate-selection 4e6884d6bb8e8f5ca92b3344501687b686cd6355a65de69dfc98a9ab2e262a1f /76603` (both match working bytes + plan preserved + FULL776).
- Row0 `CORE_STAGE_CONTRACT/DETERMINISTIC/PASS`, `executor scripts.survey_stage_validation_v2@deaa…`, `result {path .../stage-validation-scaling-selection-r1.json, sha256 09f843b53e04e1c6eb9a0ed7ac7c4a09f932bddd1bf46988c67cc187c4d65edf}`; evidence text binds exact report path/sha/bytes 1704, from/to, implementation deaa, recorded 2026-11-25T17:42:25Z, State 38a634…, Profile aff05…, Matrix 2f62…, Selection 4e68…. Actual report verified `09f843…/1704` 12-field `CORE_STAGE_CONTRACT PASS`.
- Row1 `INDEPENDENT_SELECTION_REVIEW_SP-efficient-llm-2026_R2/AGENT_EDITORIAL/PASS`, `executor fresh-independent-substantive-reviewer-not-author-operator-root`, `result null` (correct agent row). Evidence is genuine R2 DATA only: cites `sp-substantive-review-r2.md 18822 83103d4c…`, `sp-substantive-review-r2-machine.json 10030 107095b6…`, `sp-architecture-dossier-ja-r2.md 11419 01b8a966…`, scope SP 65/50/15, D142 NOT_ACQUIRED-UNKNOWN, D165/D032 narrow, inputs/current14 same as R2 pins, corrigendum f591→d591 (`3231a0c2…3d591`), `verdict_bounds not_selection_pass/not_architecture_pass/not_human_approval/not_R4/...`, `no approval request`, `pending normal checkpoint/advance + Human architecture review`. R2 source input verified `d774e71bd624949fd16cb9d7ba9af40a557ac4cc768a3be6e3d504b50741fd2e /4839`.
- Input shape: actual r2 file has 2 rows, allowed 5-key contract, nonempty STRING `executor/evidence`, no caller `status`, agent row no `result_path`, deterministic row `result_path .../stage-validation-scaling-selection-r1.json`. Loader-normalized CP rows add `status PASS`; that PASS is checkpoint normalization, NOT new Human approval. Human gates remain `pending/null`; no `APPROVED`, no approval snapshot, no Human commit.

## Source/material preservation (code immutable)

- FULL776 vs `b0cc3104a34abdefc7317634e32699cc525da37b0b8111b23d10ce26ae036289 /195898`: 776/776 unique, 0 mismatches (full SHA/bytes/git-mode/physical-mode). `head deaa…`, `parent e59…`, `tree 7aa…`. `git_modes {100644,100755}`. Stage `c4176599c99eddef980638d9c769dc452cfb42b7a333b855c6c08bab44c1adc8 /111759`, test `b3543b7efc3dce1b9788d5608b29751a4f2df9a0f7993561d467f04e82b131fd /60784` match manifest.
- Preserved 36/36 exact: 0 mismatches (all `preserved_exact` full SHA/bytes match working bytes). Includes W34 State/Profile/reports/reviews/research 8 refs, SP Profile/Matrix/Selection/architecture/research 8 refs, old SP report `e42455130…/1704`, new SP `09f843…/1704`, W34 new `63397a98…/1639`, r1 reviews `18c7e7d8…/6186` + `5294b12e…/5625`, r2 reviews `d774…/4839` + `5ae5a177…/4291`, 14-output pins via FULL776 + preserved set. No source/harness/plan edit.
- W34 unchanged: `a8586351b096fda65793dfc20604fae9404f9e9ea06e164c3b9f9c72b576e47d /4162`, still `EVIDENCE_REVIEWED`, `selection null`, `next stage:selection`. No W34 `EVIDENCE_REVIEWED.json`/`SELECTION_COMPLETE.json` forward checkpoints.
- Guards absent (5/5 expected absent held): both `acceptance-revision.guard.json` absent, W34 both forward CPs absent, SP `SELECTION_COMPLETE.json` absent. Only authorized new file is SP `EVIDENCE_REVIEWED.json 636e…/6680`.
- No Source commit/Human readback: verified via gate head/parent/tree + FULL776 working match, not Git CLI; human fields unchanged; no new approval/commit claimed (current execution `eariver` inherited per root §10, NOT Human-authored).

## Necessary limits (root-bound)

- Before-image gap is independent finding, not harness success: no contemporaneous before bytes in raw; retained comparison is after-the-fact.
- Unknown full compute: child wall 105.2s is bounded observation, not speedup/savings proof.
- No W34 execution, no Architecture validation/advance, no Human Architecture approval, no R4/audit/adoption/savings claim.
- Harness correction (§20 new immutable version + stdlib overwrite/invalid-after regression) and W34 plan preparation require separate review/dispatch; not authorized here.

Whole NOT_READY/DM021+022OPEN/audit unstarted/quality-adoption-savings OPEN. Ordinary Commit/Push Human-owned. Human Commit Point — stop.
