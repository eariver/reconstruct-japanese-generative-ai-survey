# Source epoch — reader layout isolated test-tool epoch (authorized §5)

Isolated author copy `.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/candidate-work`.
Parent `0ba0018d250c464823e4b35280742c005d290dfb` (tree
`2be0686eccb2d5371c8b6727096a4f9ad922e4b4`) -> new HEAD
`acde3d9f874bfe7e38babbbf38279c9b3049dcb8`, tree
`c0d290270ffdbb87789a33c5e71e485f1fdbe97b`, detached HEAD, direct single
parent, no branch and no push.

Process-scoped identity only: author and committer
`OpenCode Layout Test Operator <layout-test@example.invalid>`, timestamp
`1798272110 +0900` (2026-12-26T08:01:50Z / 2026-12-26T17:01:50+09:00),
normal hooks, no config change, no `--no-verify`, no empty/amend/force/reset/
cleanup/bypass.

## Exact 6 modified paths (all Git 100644 / physical 0o664)

Staged literally with `git add -- <6 paths>` in the isolated worktree only
(no `add -A`, no directory/data paths, no State/authority/generated surface).
Old -> new blob OIDs and baseline -> working bytes/SHA256:

- M `templates/survey/jgaisurvey.sty` 6569B `035645caa06eb77e5416ae7a54bc1fb7b987e0b575a02bd4b512bccb5d683aec`
  -> 6620B `b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11`;
  blob `f8fa7d60a5b45e35ce673dc0828a5b40d280a2e6` -> `9471c3e5e1e1f18b00583ea40b89b4a61bf0bfda`
- M `scripts/survey_weekly_derivation_v2.py` 144876B `03c37c60b37c2858dff0c4592ba92381cd8e23c0879a8d78be713e713fb4bd72`
  -> 146364B `6cd9736c2ef1de0b483f86d767bd3416e786ac536be2b2ad5166ff897751b884`;
  blob `8640c2298ae27a8d209874bdd2c669f4125afdd1` -> `5daac87abed6ab73d799a7ddeafe62c6f591ad1e`
- M `scripts/survey_longform_generated_v2.py` 48891B `3717c4f1c93a8cf1b6fe1f84e56235abbe8f381eda8951a8400dfd99cdf82312`
  -> 53778B `e4e41418bba8beedf3a3909a049a8194edbd2bd076ba5528834e85b2b379cfc9`;
  blob `7b0bec08ef5c8b3e403fe5d97ec99971acb7b856` -> `2f53885216cb69d6458f269a01ae3e78fbf1eb03`
- M `tests/test_reader_integration_weekly.py` 76751B `eb555d3a863572ea9d087e8b013a5e8145739abbf8c68e8d60373f5413eaa176`
  -> 87191B `67064416800c10fbad8e74c31e80214f8aabb8bf3ce34b29b9692d2252ee8e79`;
  blob `e3ca3f75b63d44b5dc5f9e526b42e4f6afa7fd8e` -> `026d1a6e5d853ebd931935eb801db053c8ea0a46`
- M `tests/test_reader_integration_longform.py` 80166B `9ec7b034beed6c30479dc51196b48b7883da28bd967a5788b6a3c4c3b510f7f7`
  -> 84385B `bc247524ea16767e3e647ffac44ace666e2f0acaf4be930bb114f4bf6897d881`;
  blob `34a3ac269255a8f04a9427d6d9d5ccff59a672f2` -> `1f7cb4c04c32b6e929134a4982074e4a6789f4b0`
- M `tests/test_reader_integration_renewal.py` 77716B `c7151ece9f810cb6a0ae20a85b65ce0a4627edbcb714727f92a831baf3e1cc4a`
  -> 85581B `2c09257ab60b9713acbaf35692c0298cdca1240f32bc43e23ce76299dc1fe5eb`;
  blob `932cfebedd7e8a6b0c77e072987251865e5ed398` -> `eeafa28c1a4b24f416170aff9cdf6cd395e56024`

Two pre-existing unstaged working data modifications
(`sources/2026-W34/production-state.json`,
`sources/SP-efficient-llm-2026/production-state.json`) and 14 pre-existing
untracked retained trees remained unstaged and untouched before/after; status
decreased exactly by the six now-committed source paths.

## Expected782 manifest

Old expected782 `notes/rephase-1-reader-repair-20261223/source-epoch/expected782.json`
is 196567B SHA256 `23afb2afaefea1dc5aa9b6607659a1548f0f05b8f32919e48a0d227c1902195f`
(pin verified). The new `expected782.json` is mechanically built from verified
working bytes + committed tree modes (all 782 rows; `intended_files=782`):
**197117B**, SHA256 `87b0f0f4f6acf4d3896996a3d1a4ab9dd83f1bfd2223dd2316e47b9f40c08f25`.
776 rows unchanged vs old manifest; exactly the six delta paths updated. It
records previous/old782 manifest pin, `new_pins_source` (independent-code-final
+ tests-final pins), source-epoch head/parent/tree, and per-row `bytes`,
`git_mode`, `kind`, `physical_mode`, `sha256`.

## Pre-Git verification (no Git commands yet)

`pre-git-verification.json` and `env-gitdir-verification.json` PASS:

- Input pins verified: expected782 file pin, independent-code-final.json,
  setup.json PASS, tests-final pins.json (`d118a545…`/17986B) and raw
  exit/meta/stderr/stdout pins.
- Read-only baseline `.rephase-1-editorial-runtime/reader-source-r3-20261225T182841Z/candidate-work`
  unchanged: worktree 12376 files / 282 dirs / 351387578B and git 3897 / 279 /
  84020076B match setup pins; reconstructed post-review baseline after the
  verified 11 files/6 dirs omission is **12365 files / 276 dirs / 350468565B**,
  setup baseline digests `5ab4b88c…` inventory / `9b22c0fa…` content /
  `57d5af99…` dirs all match.
- Candidate before commit: **12365 files / 276 dirs / 350497515B** (+28950B);
  tests-final snapshot pins match (`bbc321bc…` file manifest / `9968cc9f…`
  dir manifest; git `0dc09b07…`/`0746e1f4…`; HEAD `0ba0018d…`, shallow
  `774dd39a…`, config `596bc2ef…`, config.worktree `bfefdfeb…`, sparse
  `795e39ab…`, index `c2b63385…` 2658670B).
- expected782 vs candidate: **776/782 match**, 0 missing, exactly **6
  mismatches** equal the authorized delta; baseline matches 782/782. The six
  match independent-code-final.json and tests-final six_actual_pins/key_pins.
- All **11583 non-source files** match the setup baseline byte/SHA/mode
  (`candidate_digest=1c8e47eff60cc7d545f5e01fd94c6c9703e9dc4c0467348e07ebedc14cec5f7c`);
  no symlinks/nonregular/other `.git`/`__pycache__`/`.pyc`; all files nlink=1,
  unique inodes. Omitted 11 R3 output files and 6 dirs absent.
- Isolated `.git` verified real directory not symlink, distinct from workspace
  `.git`; no commondir/alternates/http-alternates/worktrees/packed-refs/index.lock;
  5 expected refs; 14 sample hooks only, no active hooks; inode separation vs
  source copy: 16836 source nodes / 16819 candidate nodes, overlap **0**.
- Process env scrubbed: `env -i`; `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`,
  `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`; cwd
  `/tmp/opencode/reader-layout-source-epoch-20261226T075447Z/git-cwd`, explicit
  `--git-dir=<candidate>/.git` and `--work-tree=<candidate>`, `-C <candidate>`
  for path-resolving commands; no inherited GIT_DIR/GIT_WORK_TREE/etc.

## Staged verification

`staged-verification.json` PASS:

- `diff --cached` before staging empty; `diff --no-renames` before shows the
  six source paths plus the two pre-existing state paths; status before 22
  lines (8 modified + 14 untracked).
- After literal six-path `add`: exactly six staged `M` entries in index,
  `diff --cached --raw` shows `100644 -> 100644` old/new OIDs for exactly the
  six paths, staged blob OIDs equal computed Git-blob SHA1 of working bytes and
  old OIDs equal computed baseline blob SHA1; `ls-files --stage` stages all six
  at stage 0; `diff --worktree -- <6>` empty; stat 6 files changed, 673
  insertions(+), 72 deletions(-); status after add equals before minus exactly
  the six paths (the two state files remain ` M`, 14 untracked unchanged).
- `pre-commit-verification.json` re-scans the worktree: all 12365 file
  records and file/dir stat records equal pre-state; source baseline metadata
  unchanged; no symlinks/nonregular/bytecode.

## Commit and post-commit verification

`post-commit-verification.json` PASS:

- `commit-epoch` exit 0; normal hooks (none active); author/committer headers
  exact process identity; timestamp exactly `1798272110 +0900`;
  `commit-body-raw.txt` 2085B SHA256
  `71d450106567f6e8290f5d25fefd34057ae5421546cb00164aad851a2aac3c74`;
  message equals template (1819B, SHA256
  `b298aa85a1f15c57aff905d652a280b8aebd683c8b9e16f449c975f4221c875a`).
- Recomputing `SHA1("commit <len>\0" + body)` equals new HEAD
  `acde3d9f…`; single parent `0ba0018d…`; parent tree `2be0686e…`; new tree
  `c0d29027…`; detached `HEAD`; commit/parent/tree object types
  commit/commit/tree; commit-wrapper meta exit 0/postcheck ok/refs unchanged.
- `log --oneline -10` top two are new commit and `0ba0018…`.
- `ls-tree -r HEAD` 12362 entries, all blob, 12361×100644 + 1×100755; all
  **782** source blobs match working bytes via computed Git-blob SHA1 and
  expected modes (781×100644 + 1×100755); tree-only 45 paths exactly equal
  `review-data-retained/git-only-retained-inventory-20261204T013614Z.json`
  (`e97f2b83…`/12008B, 45 paths, 23 distinct OIDs); disk-only 48 retained
  untracked files remain; diff-tree `HEAD~1..HEAD` exactly six M paths with
  both modes 100644 and matching old/new OIDs; no add/delete/mode change.
- Status after commit equals before minus the six committed paths: 16 lines
  = 2 pre-existing modified production-state files + 14 untracked dirs;
  `diff --cached` after empty; `diff HEAD -- <6>` empty; `diff HEAD` shows only
  the two pre-existing production-state files.
- All 12365 worktree file content records and all file/dir stat records equal
  pre-commit pre-state (unchanged working set); non-source 11583 digest remains
  `1c8e47ef…`; all nlink=1; directory set/modes unchanged.
- Refs after unchanged; config/shallow unchanged; no active hooks; no push.
- Index SHA (stat cache): pre `c2b63385…`; after `diff-before` `58f300ae…`
  (stat-cache refresh; see deviations); after `add` `a5f35318…`; after commit
  `d3d808aa…`; staged content verified by `diff --cached` empty at each
  relevant point and tree verification.

## Evidence files

- `expected782.json` — new mechanically built 782-row manifest.
- `pre-git-verification.json`, `env-gitdir-verification.json` — pre-Git
  baseline/expected/tests/DB/inode/env verification.
- `staged-verification.json`, `pre-commit-verification.json`,
  `env-gitdir-verification-precommit.json` — exact six-path staging and
  pre-commit worktree/DB checks.
- `post-commit-verification.json`, `commit-message.txt`, `commit-body-raw.txt`,
  `commit-body-sha.txt`, `commit-timestamp.txt` — post-commit verification and
  raw commit evidence.
- `raw-commands-index.json` (37 wrapped Git commands with argv/cwd/pid/UTC/
  exit/env/stdout/stderr hashes, pre/post heads/refs/index, active hooks; the
  `diff-before` entry records `postcheck_ok=false` and index pin detail),
  `raw-command-rc.txt` (compact exit/byte/UTC summary), `raw/` (111 per-command
  meta/stdout/stderr files, 2,769,821B; includes the saved diff-before output),
  `verify-exits.txt` (author checker exit summary).
- Verification scripts remain in scratch
  `/tmp/opencode/reader-layout-source-epoch-20261226T075447Z/scripts/` only.

## Preserved tooling notes / limitations (no repository state damage)

- **diff-before index stat-cache refresh:** `git diff --no-renames` exited 0
  but refreshed `.git/index` stat cache from `c2b63385…` to `58f300ae…` even
  with `GIT_OPTIONAL_LOCKS=0`; the wrapper postcheck (which expected the
  original index pin) returned 97. It was **not retried**; no force/reset/
  cleanup/bypass. Its raw output is saved; `diff --cached` before was empty,
  and subsequent literal-six staging/verification proved no unintended staged
  changes. The original index bytes remain in the read-only baseline copy.
- Author-side verification script bugs (no Git/repo action): initial
  `pre_git_verify` invocation failed with `KeyError('key_pins')` before any Git
  command; initial `post_commit_verify` invocation failed its own
  refs assertion because the saved `diff-before` postcheck had aborted before
  returning post refs. Both raw first-run transcripts were overwritten by the
  corrected non-Git verification runs (disclosed limitation); corrected runs
  PASS. A wrapper invocation missing the `--` separator returned 2 before any
  precheck/Git execution and created no raw/index entry.
- `apply_patch` unavailable; scratch scripts/raw captures under `/tmp/opencode/
  reader-layout-source-epoch-20261226T075447Z/` then evidence copied here. No
  project imports, tests, TeX runs, network, subagents, reconstruct
  Git/status/readback, ordinary reconstruct commit/push, config changes,
  State/authority/publication writes or generated surface edits.
