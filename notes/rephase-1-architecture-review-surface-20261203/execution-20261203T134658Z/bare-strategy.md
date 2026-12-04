# Local-bare strategy — PROPOSED ONLY (no push/bare yet)

Facts (read-only, see `00-setup-log.txt`, `01-copy-post-log.txt`, `verify-*.txt`):
- Input/new `.git` partialDB: `shallow` `774dd39a…`, 2 promisor packs (`pack-78d27… 55K promisor`, `pack-b2d830… 82B promisor`), missing `26309` blobs / `bulk31466` per prior closeout, full tree `32243` names (`ls-tree deaa`) vs scoped delivery `776`. `rev-list --count HEAD` `20`, `cat-file -e` OK for `deaa/e59/d591/774/409/b40/480`.
- Origin inert `https://invalid.invalid/inert.git`, no fetch, `GIT_NO_LAZY_FETCH=1` enforced. No `alternates`, no `commondir`, no hardlinks, inode-separated copy. Existing ref only `refs/heads/codex/rephase-candidate-recovery → b40de60…`; `packed-refs` absent; HEAD detached `deaa`.
- Empty bare `git init --bare` + direct `push deaa` would require unavailable unrelated ancestral/bulk blobs for full `32243` tree; with lazy-fetch disabled and no network, predictably incomplete. Do not attempt and hide failure. No `missing-ok`, no fake ancestry, no forged review refs, no origin removal to bypass checks.

## Proposed seeded bare (after root authorization, not now)
1. `git init --bare .rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/review-origin.git`
2. Byte-copy actual objects/refs/shallow with no hardlinks (preserve promisor domain exactly):
   - `cp -a candidate-work/.git/objects/* review-origin.git/objects/` (verify no `--link`, `find -links +1` empty, inodes differ)
   - `cp -a candidate-work/.git/refs/* review-origin.git/refs/` (preserves real `b40` ref only)
   - `cp candidate-work/.git/shallow review-origin.git/shallow` + `cp candidate-work/.git/HEAD` as reference (bare HEAD stays unborn `ref: refs/heads/main` or detached? Keep inert, do not forge `weekly`/`special` refs)
   - Copy `.promisor`/`.rev`/`.idx` alongside packs; declare missing domain `26309` + `bulk31466` + `runtime-TeX` nonbundled in bare README.
3. In NEW copy only (never reconstruct): `git config remote.origin.url <local-bare-abs-path>` + `git config remote.origin.fetch +refs/heads/*:refs/remotes/origin/*` (explicit cwd, verified independent `.git`, `GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null`, no `--global`, no system change, normal hooks, process-scoped identity).
4. Meaningful artifact-only snapshot commit(s) in NEW copy (normal identity, no `--allow-empty`, no amend/force/bypass/cleanup/reset), then actual `git push origin weekly/2026-W34-v2-work special/efficient-llm-2026-work` to create Profile branch refs via authorized push (never manual `refs/remotes/origin/*` fabrication).
5. Read-only verification in new copy + bare: `_require_review_commit` (`cat-file -e <sha>^{commit}`), `_require_review_commit_reachable` via `_work_branch_ref` (`refs/remotes/origin/<branch>` if origin configured else `refs/heads/<branch>`), `_committed_file_bytes` exact State+3 equality, plus dependency proofs. Stop before genuine Human decision.

## Why seeded, not empty
- Preserves real recorded source refs/objects (`deaa/e59/d591/774/409/b40/480/e84/cc1c/ae0` chain, `7aa` tree, `776` delivery) without inventing history.
- Declares missing-object domain instead of claiming full backup. Byte-copied partial DB is not full backup.
- New Profile refs result from actual push, satisfying durable `_work_branch_ref` predicate without forge/remove-origin bypass.

No bare/push/ref/config executed in this dispatch. Awaiting root inspection + explicit sequence authorization without new design cycle.
