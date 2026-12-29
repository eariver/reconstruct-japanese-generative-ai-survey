# Approval retention commit v2 — 2026-12-28

**Status: `COMMITTED_DETACHED_V2` — single detached commit created; branches/push not moved.**

- Pre-v2 baseline matched the preserved v1 post-failure inventory exactly (`commit-raw-v2/baseline-check.json` PASS; v1 evidence untouched, reports archived as `commit-v1.md` / `commit-v1-machine.json`).
- Scoped staging used only `git add --sparse -- <literal 11 paths>` in the active isolated copy with explicit cwd, `--git-dir`/`--work-tree`, scrubbed `GIT_*` overrides and the required five settings. Staged delta exact: **7A 4M 0D**; all 44 absent skip-worktree entries and flags preserved; index 12,463 entries / 2,674,098 B / `03630e0b…`, 44 extended/skip, 0 stage/intent-to-add/assume-valid; no secret markers; `git write-tree` = **`541b1df45c0049b836d2df16d8ad788a3dea1718`** (staged verification PASS 16/16).
- One normal commit created (exit 0), exact identity:

  **`7b58f2810d91f38cc1006a619b40a091fa1d2e4b`**

  - tree `541b1df45c0049b836d2df16d8ad788a3dea1718`
  - single parent `a7ed649f1e2cfdc947ebc74d87036a72239d2e0b`
  - author/committer `OpenCode Preview Retention Operator <preview-retention@example.invalid>`, timestamp `1798462296 +0900` = actual `2026-12-28T12:51:36Z` (matches HEAD/logs/COMMIT_EDITMSG mtime)
  - message `Retain Weekly and Special publication preview approvals`; commit object type `commit`, content 346 B `cc25b024…`, raw 357 B
  - diff `7A 4M 0D`, 12,463 tree leaves; all 11 files byte-equal to terminal pins/readiness/outputs; 44 absent entries unchanged.

- Post-commit verification PASS 25/25 (`commit-raw-v2/post-commit-verification.json`): `HEAD` detached at new commit; index equals new tree; worktree inventory unchanged from baseline (12,419 files / 283 dirs / 353,288,596 B `356ec041…`; no locks); copy `.git` 4,075 files (+22 expected objects/trees/commit), `bare` inventory unchanged; **all local/tracking/bare Profile refs remain `a7ed649f…`**; other refs/config/sparse/hooks unchanged; no branch update or push. Two in-packet checker false-negative files (name-status line-sort comparison; commit type/time expectation) are preserved as `*-checker-error.json`; corrected by read-only verification with no Git command rerun and no workspace defect.

Stop before any branch update or push. No approval repeat, Freeze or Release; no ordinary reconstruct Git/readback, network, config edit, cleanup, sparse reapply, runner or subagent. Raw evidence: `commit-raw-v2/commands.json` (all commands exit 0), `commit-raw-v2/baseline-check.json`, `staged-verification.json`, `post-commit-verification.json`; first-attempt evidence preserved under `commit-raw/`.
