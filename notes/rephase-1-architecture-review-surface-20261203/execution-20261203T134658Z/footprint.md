# Footprint — architecture-human-review-20261203T134658Z (first dispatch, no commit/push/bare yet)

UTC: `20261203T134658Z`
- NEW worktree: `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work`
- Packet raw: `notes/rephase-1-architecture-review-surface-20261203/execution-20261203T134658Z/`
- Input: `.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work`
- Method: `cp -a SRC/. DST/` (no `--link`, no hardlinks, no alternates, no shared objects). Parent `ls` before `mkdir -p`, `ls` before copy. Empty DST pre-checked, post `ls` confirms 12 top entries inc `.git`. No cleaning/deletion of any old copy. Cache exclusion deliberate inventory only: `__pycache__` 0 dirs, `*.pyc` 0 files, no symlinks, no nested `.git` beyond top.

## File counts
- `find -type f | wc -l`: SRC `12545`, DST `12545` (exact bytecopy, includes `.git` objects + worktree).
- `sources/2026-W34` files: `7975` both; `sources/SP-efficient-llm-2026` files: `3516` both.
- `sources/2026-W34/research` `4937`, `sources/SP-efficient-llm-2026/research` `1949` both.
- Checkpoints: `5` each edition both; stage-reviews `6` each both; stage-validation `5` W34 / `6` SP both.

## Source identity (unchanged)
- HEAD detached `deaa75b0e10189334eb30583b5fcc3878ff3b701` both (cat + `rev-parse HEAD` with `GIT_NO_LAZY_FETCH=1 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null`).
- Parent `e59fa9bc5f323a640fd922412de7757e60eb5944`, tree `7aa6859c75655495f406f6fb345151ae840b8295` (frozen, d591 corrigendum holds).
- Delivery: patch `9ab22fe5c34383b8568b833e3470e27715438895963f0aaa21a263e46adb0070`/5849189B, manifest `2d3407887f08090b9fee230c95624631fc0dcc4de0624df3c617559e0fbad96`/188236B, complete145 `58M87A`/776.
- `complete-stage-validation-scaling-manifest.json`: SRC `776/776` 0 missing/mismatch/mode, DST same. Stage `c4176599…/111759B 0o664`, test `b3543b7e…/60784B 0o664`, bridge `100755->0o775` preserved.

## Terminal / protected materials (before=after, SRC=DST)
- Mechanical `mechanical-generated-hashes.json`: runtime `20/20`, packet `8/8` both 0 missing/mismatch.
- Explicit: SP State `f8ca30…/5071B`, W34 State `d85895…/4941B`, SP CP `02469e63…/7187B`, W34 CP `8e2142a7…/6561B`, Selection CPs `636e2c6c…/6680B` + `5d7fb813…/6075B`, stage/test frozen — all `OK` both.
- W34 `preserved_exact` `43/43` both `missing=0 mismatch=0` (14 outputs + States/Profiles/CPs/reports/reviews/research/old SP report).
- SP `preserved_exact` `42` both show 1 lawful mismatch: `sources/2026-W34/production-state.json` exp `6b52df06…/4538B` (mutable-before at SP advance) vs got `d85895…/4941B` terminal. Same in SRC and DST, proves copy fidelity; delta is lawful later W34 arch advance `2026-12-02T11:21:31Z` after SP `2026-12-02T11:14:29Z`, not a copy failure. W34 plan (later) already contains SP terminal `f8ca30…` as preserved.
- Closure: 7+7 products per edition `OK` both, PREARCH `record.json` + `evidence-accepted.json` + `materiality-ledger.json` + `profile-completeness.json` + `cleanup-completion.json` + `edition-views-accepted.json` all `OK` both, Profiles/State/config exist both.

## Object / inode / config observations
- `.git/HEAD` inodes `25456804` vs `25596805` different; stage inodes `25457591` vs `25597304` different, modes `664` preserved. No hardlinks (`-links +1` empty both).
- No `objects/info/alternates`, no `commondir`, no shared objects. `objects/pack/`: `dm004-32`, `successor-20`, `w1-7` + `pack-78d27d…` + `pack-b2d830…` with `.promisor` files (partialDB). Loose objects `252`. `shallow` `774dd39a…` both. `packed-refs` absent. `refs/heads/codex/rephase-candidate-recovery` `b40de60…` both. `logs/HEAD` 20-line chain `774→b40→409→480→e84→cc1c→ae0→d591→e59→deaa` preserved.
- Origin `https://invalid.invalid/inert.git` inert both, `remote.origin.fetch=+refs/heads/*:refs/remotes/origin/*`, no lazy-fetch config, env `GIT_*` empty pre-check, isolated commands use `GIT_NO_LAZY_FETCH=1 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null`, no reconstruct Git/status/log/HEAD/readback. Sparse `config.worktree` `sparseCheckout=true cone=true`, `info/sparse-checkout` lists `/* !/*/ .github config docs schemas specials templates tests` (sources/ absent yet present `11491` files) — recorded as finding, not traversed blindly. No symlinks, no nested `.git`.

## Source unchanged
Input worktree/mode/ref/config untouched; only new copy + packet exec dir created. `find` counts equal, hashes equal. On any copy/identity/source/material failure STOP preserve partials no retry — no failure occurred, no retry, no delete/reseal.
