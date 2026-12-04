# Closeout evidence index — architecture review surface (docs-only author inventory)

2026-12-04. Docs-only author/checker inventory. Not independent review. No invented filenames: below are only actually present packet paths (top files exact) plus mechanical per-directory file counts for large `raw/` sets. Full packet file total 3466 (mechanical `os.walk` count). Independent documentary FINAL-BINDING is performed after current presentation/entry/doc checks in the final surface review; this forward reference does not preclaim PASS.

Missing-ancestor qualification: this snapshot (`2454`, tree `a5483f43`) is a scoped review tree (12347 entries = 12302 materialized + 45 Git-only), not full-history hydration. Parent `deaa` history still references unavailable historical objects; the 30921 omitted sparse paths remain missing from the new tree by explicit Human permission. Old commits/evidence remain preserved, not silently hydrated.

## 1. Root / control / presentation (exact)

- `notes/rephase-1-architecture-review-surface-20261203/README.md`
- `notes/rephase-1-architecture-review-surface-20261203/astra-closeout-resolution.md` — FULL 6 sections, controlling
- `notes/rephase-1-architecture-review-surface-20261203/astra-operation-resolution.md` — FULL §§1–15, execution permissions/stops
- `notes/rephase-1-architecture-review-surface-20261203/architecture-review-presentation-ja.md` — NEW author presentation supplement (this unit)
- `notes/rephase-1-architecture-review-surface-20261203/closeout-evidence-index.md` — this file
- `notes/rephase-1-architecture-review-surface-20261203/closeout-check.md` + `closeout-check-machine.json` — NEW author DOC check (no self hash, no fresh runtime cert)
- Control: `outputs/rephase-1-architecture-review-surface-assessment.md`

## 2. Independent reviews (exact dirs, WITH later FINAL-BINDING)

- `independent-snapshot-resolution-20261204T015235Z/independent-snapshot-resolution.md` + `independent-snapshot-resolution-machine.json` + `raw/` (135 files) + `raw/preserved-scoped-attempt-20261204T014123Z/` (71 files) — GO_RETAIN_EXISTING_SNAPSHOT for `2454`, commit exit128 post-write distinction
- `independent-omission-plan-review-20261204T013614Z/independent-omission-plan-review.md` + `independent-omission-plan-review-machine.json` + `raw/` (4 files) — 30921-row plan read-only confirmation + retained45 supplement
- `independent-pending-verifier-review-20261204T022757Z/independent-pending-verifier-review.md` + `independent-pending-verifier-review-machine.json` + `raw/` (25 files) — GO_FOR_EXACT_PENDING_VERIFICATION for frozen v3
- `independent-final-surface-review-20261204T135124Z/independent-final-surface-review.md` + `independent-final-surface-review-machine.json` + `raw/` (9 files) — bounded `SCOPED_REVIEW_SURFACE_ESTABLISHED_PENDING_HUMAN`, final documentary binding pending (separate)

## 3. Operation records (exact top files + mechanical raw counts)

- `omission-preparation-20261204T012355Z/raw/` (218 files) — first wrapper attempt, `lexists` defect preserved, rerun without return (STOP deviation, root §5)
- `omission-preparation-20261204T012413Z/omission-report.md` + `omission-machine.json` + `omission-addendum.json` + `raw/` (234 files) — final 30921 plan, NUL pathspec, static dependency scan
- `pending-verification-v2-20261204T021600Z/` — `content_guard.py`, `launch-2026-W34.json`, `launch-SP-efficient-llm-2026.json`, `parent_launcher_v2.py`, `pending-verification-plan-v2.md`, `pending_verifier_v2.py`, `preparation-machine.json` (7 files) — rejected draft, retained, never executed as project
- `pending-verification-v3-20261204T022300Z/` — `content_guard.py`, `data_preflight_v3.py`, `launch-2026-W34.json`, `launch-SP-efficient-llm-2026.json`, `parent_launcher_v3.py`, `pending-verification-plan-v3.md`, `pending_verifier_v3.py`, `preparation-machine.json` (8 files) + `data-preflight-2026-W34/` (173) + `data-preflight-SP-efficient-llm-2026/` (173) + `raw-pending-2026-W34/` (190) + `raw-pending-2026-W34/child/` (417) + `raw-pending-SP-efficient-llm-2026/` (190) + `raw-pending-SP-efficient-llm-2026/child/` (417) — frozen v3, SP 39.883s PID 2794503 / W34 184.301s PID 2796800, both exit0/post-ok; child includes actually read `operator-surface-artifacts.json`, `mechanical-pins.json`, `before-count.txt`, `operator-branch-observation.txt`
- `retention-20261204T020448Z/` — `corrected-arch-retain-20261204T020448Z.py`, `launch-2026-W34.json`, `launch-2026-W34.sh`, `launch-SP-efficient-llm-2026.json`, `launch-SP-efficient-llm-2026.sh`, `pending-verifier-plan.md`, `pending-verifier.py`, `preserved-arch-retain-20261204T020800Z.py` (8 files) + `preserved-retain-snapshot-20261204T020237Z/` (128) + `raw-retain-20261204T020541Z/` (474) — retention wrapper expectation fix (peeled-commit 128 vs expected 1), then one normal atomic local push exit0 for both Profile branches
- `supplement-commit-r2-20261203T142746Z/STOP.json` + `raw/` (71 files) — bare-only `928ff2…` supplement STOP record
- `supplement-commit-r2-20261203T142928Z/STOP.json` + `raw/` (57 files) — unauthorized wrapper retry + second ordinary commit attempt record, source HEAD stayed `deaa`
- `execution-20261203T134658Z/` (51 files, incl. `00-setup-log.txt`, `01-copy-post-log.txt`, `02-git-facts-log.txt`, `bare-strategy.md`, `commit-stderr.txt`, `commit-stdout.txt`, `diff-before.txt`) — first setup/copy/commit attempt, normal commit failed, STOP deviations preserved
- `execution-r2-20261203T142342Z/STOP.json` + `raw/` (148 files) — R2 STOP record
- `diagnosis-20261203T140659Z/` — `diagnosis-report.md`, `diagnosis-machine.json`, `all-index-missing-files.json`, `all-index-missing-summary.json`, `foot-missing-blob.json`, `foot-not-in-diff.json`, `foot-not-in-index.json`, `foot-wrong.json` (8 files) + `raw/` (79 files) — missing-domain diagnosis, HEAD/combined vs index domain correction
- `correction-20261203T141445Z/` — `correction-report.md`, `correction-machine.json`, `foot-affected-index-missing.json`, `foot-wrong.json` (4 files) + `raw/` (149 files) — 477 present paths / 473 blobs materialization record

## 4. Proposed failures preserved (no cleanup, later success does not make whole clean)

Failures remain as files above, not overwritten: initial partialDB commit failure; setup renormalize/undispatched followup; R2 STOP; supplement STOP pair; second ordinary commit block on genuine sparse-absent crosswalk; retention peeled-expression 128; V1/V2 verifier rejection; v3 preflight-gated corrections; normal scoped commit exit128 with post-write display failure; rename-enabled status failure. See root §5 for full list. Authority: `astra-closeout-resolution.md` §5 + `astra-operation-resolution.md` §§5–15.

## 5. Committed scope / snapshot identity pointers (operation records, not approval)

- Snapshot `2454e54e82d438d1398c863bfd9dd6e7bccd134a`, parent `deaa75b0e10189334eb30583b5fcc3878ff3b701`, tree `a5483f43f7fcab28a983e83ccb703623bdcea4e3`
- Work copy `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work`, bare `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/review-origin.git`, branches `weekly/2026-W34-v2-work` + `special/efficient-llm-2026-work`
- `review-data-retained/scope-permission-omission-20261204T012413Z.md` (literal Human permission), `omission-inventory-20261204T012413Z.json` (30921), `inclusion-inventory-20261204T012413Z.json` (12298), `git-only-retained-inventory-20261204T013614Z.json` (45) live in snapshot tree, not in this reconstruct packet
