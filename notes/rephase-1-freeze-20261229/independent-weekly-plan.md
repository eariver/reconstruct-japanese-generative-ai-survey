# Independent weekly-only plan confirmation — weekly-02 (2026-12-29 JST)

**Verdict: CONFIRMED for weekly-02 dispatch — execution plan/Data/scripts clean; one non-blocking preparation-metadata pin typo noted below.** Confirmation covers this preparation only; a separate explicit launch message is still required and no runtime action was taken.

Generated UTC: 2026-12-28T20:34:39Z. Read-only stdlib `python3 -B`, serial `nice -n 10`, `RLIMIT_AS` 4 GiB; no Git commands, project/runner imports or execution, network, subagents or runtime edits (only this new review file written).

## Actual script/plan pins verified

- `weekly-02/adapter.py` 17,371 B `57be64d2cee94c954a0bd9507a81aa0ada7311ce808568a12c622afefb2cdae4` (`0o664`, identical to v2)
- `weekly-02/supervisor.py` 47,682 B `1a0cf03517d0423e7295b9b2583d70b9b0d987d82d9bc6e3574f9d8c139c7e57` (`0o664`)
- `weekly-02/data_preflight.py` 138,885 B `dd4fb6ef5cad427f81fd4816bac0ba155419f8330b4d0e467e21b985aa632bf0` (`0o664`)
- `weekly-02/plan.json` 35,931 B `c5629c95d7ead27e3c3da9cfec5e6cef4f76f7e44ada06d3fd43c68941f21d24` (`0o664`)
- `weekly-02/plan.md` 5,824 B `0bec63e116fee4f4bed125860de0ec753a89e5f8cbe440b4afcce1d4f130f1fe` (`0o664`)
- `weekly-02/preparation.json` 17,237 B `13a64026148741f03655a8a363114d47dd1572e5368c40e03d0bb86171580ddf` (`0o664`)
- `weekly-02/data-preflight.json` 25,273 B `0982dbf533a1a1216f3c9a63c65e3a9d93aa757e87104365b94ac2468724ad3f` (`0o644`)

All 12 authority pins, 42 source-module pins + config, 6 schema pins, helper source `3ec11f40…`/10 v5 block hashes, and plan-vs-preparation script pins match actual bytes. New operation ID `isolated-weekly-freeze-02`, run dir `execution/run-freeze-02` and scratch `/tmp/opencode/freeze-weekly-02-20261228T202500Z` are absent. Old `run-freeze-01` raw files (24) match independent SP post pins; prior `preparation-v2` files match preserved pins.

## SP post consumption, observer fix and tests

Plan routes **W34 only** (3 operations: FREEZE → STAGE_VALIDATION → ADVANCE) and consumes the confirmed SP post: SP State `cb31e7f4…`/6,886 B `FROZEN` (`stage:release`, freeze passed/release pending, history 10), SP 5 new pins `6a46bbc3…`/1,071 B, `fe9342b1…`/655 B, `fe4af697…`/1,928 B, `a89f4b82…`/1,003 B, `0ef56917…`/3,062 B, guard/release absent; pre-State blob `f752f47d…`/6,523 B `ebe57038…`; SP windows/CLI stdout pin match. Worktree baseline 12,424 files/283 dirs/353,296,678 B `83eeaf0d…`/content `5b7cd108…`/dirs `28bc5bd2…`/nodes `64e6befe…`; copy `.git`, bare, objects and index `03630e0b…` match; no SP replay.

`data_preflight.py:418` is corrected to `expected_after = set(before_files) | set(allowed_new)`, with new/modified disjointness, modified before+after exact mode/nlink checks, unchanged-file exact checks, and bounded extra/missing path-set error. The in-memory SP reconstruction uses the genuine pre-State blob and actual SP files/State/CLI stdout; it verifies report fields/UTC/contract/windows, checkpoint bytes/artifact/review map, predicted post-State exact bytes/controls, step deltas (+2/+1/+2+1 modified) and final aggregate (5 new/1 modified). Negative controls extra, missing State, unchanged-file drift and missing checkpoint are rejected; State drift differs from exact prediction. Data preflight records 512/512 checks and 49,808/49,808 SP postcheck checks passing. No SP operations/routes appear in the plan.

## W34-only scope, preconditions, supervision and partial preservation

W34 pins match actual files: State `74841395…`/6,328 B `RELEASE_CANDIDATE` (history 9, contract/profile refs, validation provenance, Human gates/checkpoints), profile, candidate/internal digest, approval/snapshot, review record/index, architecture approval/record, memo, source, PDF `ac61e780…`/380,581 B/15 pp, visual/manuscript/bundle/semantic, PREARCH record/completion, prior `VALIDATED_DRAFT` checkpoints `[]`; all 18 protected pins match. W34 target files, guard, FROZEN/release paths and parent-dir conditions verified absent/existing; run dirs/scratch absent. Supervisor retains pinned v5 supervision, serial nice/RLIMIT/umask, timeouts 1200s/5s, isolated env, failure preservation, partial observations for W34 new paths/State, no retry/cleanup, and final SP baseline + copy `.git`/bare/protected-input verification; writer/CLI branch assertions remain source-verified.

**Qualification (metadata only, non-blocking):** `weekly-02/preparation.json` `old_plans_raw_preserved` lists the old `run-freeze-01` failure JSON hash truncated to `a4bb771c9c2d1b99`; actual full SHA-256 is `a4bb771c9c2d1b99a544bb48aa48fec51095e9fcc9291e7a74714fa315948eb8` (7,532,598 B; file itself preserved unchanged, prefix matches). This field is not referenced by plan/Data/execution pins; correct the metadata typo if desired. No execution-affecting blocker found.
