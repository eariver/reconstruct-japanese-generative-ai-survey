# Approval retention — §4 atomic local push and Profile branch advance

**Status: `PUSHED_ATOMIC_AND_LOCAL_HEADS_ADVANCED` (`PUSH_AND_BRANCH_UPDATE_PASS`), checks 165/165, raw Git commands 65/65 exit 0.**

Per [astra-push.md](astra-push.md) and the Human permission covering the 11-path approval-result commit plus isolated branch updates/local push, General verified the isolated active copy `.rephase-1-editorial-runtime/preview-retention-20261227T193224Z/candidate-work`, performed one atomic local file-protocol push to the verified origin `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/review-origin.git`, then advanced both local Profile heads with one expected-old `git update-ref --stdin` transaction. Execution used explicit `--git-dir`/`--work-tree` (copy) or `--git-dir` (bare), cwd fixed to the active copy, scrubbed environment with `GIT_ALLOW_PROTOCOL=file`, `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_TERMINAL_PROMPT=0`, process-only `-c user.name=OpenCode Preview Retention Operator -c user.email=preview-retention@example.invalid` on the two writing commands, serial `nice -n 10`, 4 GiB `RLIMIT_AS`. No reconstruct Git command/readback, other Git DB, network, config edit, additional commit, reapproval, cleanup, sparse reapply, Freeze, Release, Production operation or subagent.

## Pre-push identity and isolation

- Inputs verified: `readiness.json` 23,268 B `4d12d7e0…`; `commit-machine.json` 9,152 B `d428e8ae…`; `independent-commit.md` 11,154 B `a69af2f0…`.
- Copy `HEAD` detached at result **`7b58f2810d91f38cc1006a619b40a091fa1d2e4b`**; commit content 346 B `cc25b024…`, tree **`541b1df45c0049b836d2df16d8ad788a3dea1718`**, single parent **`a7ed649f1e2cfdc947ebc74d87036a72239d2e0b`** (parent tree `dca843ff…`). `rev-list --parents --all HEAD` confirmed result is the single child of the reviewed parent; `2454e54e…` remains an ancestor; delta exact 7A 4M 0D (all `100644`), 12,463 result leaves vs 12,456 parent leaves.
- All **six Profile tips** at reviewed parent before push: copy local heads and `refs/remotes/origin/` tracking heads for `weekly/2026-W34-v2-work` and `special/efficient-llm-2026-work`, and both local bare heads. Other refs unchanged: copy/bare `codex/rephase-candidate-recovery` `b40de600…`; bare `retained-source/deaa` `deaa75b0…`; bare symbolic HEAD `refs/heads/retained-source/deaa`.
- Origin URL and config verified exact local bare path with no pushurl/user/hooksPath/signing config; config pins unchanged: copy config 348 B `596bc2ef…`, config.worktree 57 B `bfefdfeb…`, sparse-checkout 85 B `795e39ab…`, info/exclude 240 B `6671fe83…`, `.gitignore` 272 B `af74bb16…`, bare config 66 B `dd548269…`. Both hooks dirs 14 sample files and 0 non-sample. No alternates/http-alternates/commondir/worktrees/packed-refs/locks/sharedindex; distinct realpaths and object-directory inodes; 2 inherited promisor markers each.
- Index exact 2,674,098 B `03630e0b…` (12,463 entries, 44 skip-worktree); worktree 12,419 files / 283 dirs / 353,288,596 B digest `18257143…`, all nlink 1, no non-regular files. Copy/bare object stores hashed before and after; copy object store unchanged (4,041 files / 84,888,290 B), bare added exactly 22 new loose objects (result commit + 12 trees + 9 unique blobs; 3,647→3,669 files), no deletions/changes.

## Push and local head transaction

```
/usr/bin/git --git-dir=<copy>/.git --work-tree=<copy> -c user.name=... -c user.email=... \
  push --atomic --no-follow-tags origin \
  7b58f2810d91f38cc1006a619b40a091fa1d2e4b:refs/heads/weekly/2026-W34-v2-work \
  7b58f2810d91f38cc1006a619b40a091fa1d2e4b:refs/heads/special/efficient-llm-2026-work
```

Exit 0; Git reported fast-forward updates to both local bare heads (`a7ed649..7b58f28`). No force or tags. Post-push, both tracking refs and both bare heads were result; both local heads remained parent. Then one expected-old transaction:

```
git update-ref --stdin  (start / 2x update <result> <parent> / prepare / commit)
```

Exit 0 (`start: ok`, `prepare: ok`, `commit: ok`). Final all six Profile tips = result; other refs, bare symbolic HEAD, config/hooks/sparse, isolation (no locks/packed-refs), index and worktree unchanged. Result reachable in copy and bare; both DBs verified exact result commit/tree, 22 objects, 15 tree paths and all 13 blobs (9 approval/delta unique blobs + 2 candidates + 2 PDFs) against pins; both DBs independently returned matching SHA-256/bytes.

## Evidence

- Machine: [push-machine.json](push-machine.json)
- Raw commands/exits: [push-raw/commands.json](push-raw/commands.json) (65 commands, all exit 0; compact outputs; binary batch stdout recorded by size/SHA-256)
- Check detail: [push-raw/verification.json](push-raw/verification.json)

No further action taken. Shallow partial history at `774dd39a951c9ac3818e83dfffd4c7666efb0a20`; local-only retention, not off-host backup. Stop at the retention Commit Point.
