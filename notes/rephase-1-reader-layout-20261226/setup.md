# Reader layout setup — 2026-12-26 (UTC 20261226T042637Z)

**Status: `PASS`.** Fresh independent author copy prepared from the read-only
`reader-source-r3-20261225T182841Z/candidate-work` with `.git`, omitting only
the verified 11 source-output files and 6 new directories from
`source-operation-v2/run-source-01`.

## Actual path

- Base: `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z`
- Candidate: `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/candidate-work`

## Source and baseline verification

- Source worktree matched machine/run-source-01 final pins exactly:
  **12,376 files / 282 dirs / 351,387,578 B**, inventory
  `489c323e…`, content `867690cd…`, dirs `e4109828…`, nodes
  `aae2b59a…`.
- Source Git matched baseline/run-source-01 pins exactly: **3,897 files /
  279 dirs / 84,020,076 B**, inventory `9cc84856…`, content
  `94353275…`, dirs `79eedc34…`, nodes `0c5b7f3f…`; index
  `c2b63385…` (2,658,670 B, `0o664`); HEAD raw
  `0ba0018d…`, shallow `774dd39a…`, refs/config/sparse unchanged.
- Evidence pins verified: `plan.json` `1f94e2df…`, `run-evidence.json`
  `5433b0e1…`, planner `ca5996c6…`, supervisor `ee776428…`,
  confirmation `f6c6a2a1…`, review-install delta `51a369a7…`, machine
  `9126aab2…`; 24 referenced raw run hashes, 17 preserved pins, 782
  expected rows, and source authority fields all match with zero mismatches.
- In-memory removal of the 11 files/6 dirs reconstructed the exact post-review
  baseline: **12,365 files / 276 dirs / 350,468,565 B**, inventory
  `5ab4b88c…`, content `9b22c0fa…`, dirs `57d5af99…`.

## New independent copy

- Verified omissions: 11 files with exact bytes/modes/SHA256 (`SP` 5,
  `W34` 6) and 6 dirs mode `0o775`; omitted-subtree contents exactly match.
- Physical copy including `.git`: **16,262 files / 556 dirs below base /
  434,488,641 B**; copy worktree matches baseline pins (12,365 / 276 /
  350,468,565 B; `5ab4b88c…` / `9b22c0fa…` / `57d5af99…`), copy Git
  matches baseline pins (`9cc84856…` / `94353275…` / `79eedc34…`,
  index `c2b63385…`), combined content `5d32344c…`.
- Independent `.git`: zero inode overlap with source (`0` across 16,836
  source / 16,819 new nodes), new files `nlink=1`, all dirs `0o775`, no
  symlinks/nonregular/`__pycache__`/`.pyc`, no commondir/alternates/
  worktrees/index lock/packed-refs; config/config.worktree/sparse-checkout
  byte-equal source; all 45 historical git-only sparse slots absent; only
  `candidate-work` under base. Source unchanged after copy; all 17 preserved
  pins, 782 expected rows and authority fields verified again in the copy.

## Boundaries and tooling

- `python3 -B` stdlib only; **0 Git commands**, 0 project imports, no network,
  no subagents, no source edits, no retry, no entry update.
- Scratch script/result: `/tmp/opencode/reader-layout-setup-20261226T042637Z/`
  (`prepare_copy.py` 42,616 B `707702ba…`; `result.json` 13,469 B
  `6a793b24…`). Packet files written: `setup.json`, `setup.md` only.
