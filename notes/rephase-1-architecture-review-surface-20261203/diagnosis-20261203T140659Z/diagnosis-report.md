# Fresh independent Git/content diagnosis — READONLY (no repair)

Scope: `notes/rephase-1-architecture-review-surface-20261203/astra-operation-resolution.md` §§1–4 only.
Human authorized new isolated copy commit/push only; existing source/reconstruct/Production readonly.
This diagnosis performed no commit/hash-write/update-index/touch/ref mutation, no config change/fetch/repack/hook bypass,
no tree-write/commit diagnostics, no new tests/runtime imports/project source changes/network/subagents/reconstruct Git.
Commands: explicit `--git-dir` new copy/bare (and input read-only where noted), root env scrub,
`GIT_NO_LAZY_FETCH=1`, read-only `cat-file --batch-check`/`ls-files`/`diff`/`hash-object` (WITHOUT `-w`).
All hashes/bytes/exits are mechanical in `raw/` + `diagnosis-machine.json`; this prose cites counts/paths only,
no hand-transcribed hash raw. Prior bound packet/execution preserved.

## Starting point preserved

- New copy HEAD unchanged (see `raw/01-rev-parse-HEAD-stdout.txt`, exit `raw/01-rev-parse-HEAD-exit.txt`).
  Parent/tree from prior frozen authority unchanged; input worktree/mode/ref/config untouched.
- Index mtime/ino/size unchanged after diagnosis (stat before/after matches `23:00:41` generation;
  see diagnosis script stdout in packet log; no `status` refresh that rewrites index was used).
- Bare `review-origin.git` already initialized same parent: `show-ref` contains only recovery base +
  new root-authorized retained-source ref (see `raw/03-bare-show-ref-stdout.txt`); Profile branches absent,
  no origin change/push. Bare and candidate both contain starting commit (see `raw/04-*`, `raw/05-*`, exits 0).
- Full available file inventory from prior execution (`execution-20261203T134658Z/`) reused as input;
  no new full-copy inventory taken here beyond explicit footprint/index/HEAD/worktree comparison.

## Index flags / stat-cache / current vs committed

- `ls-files --stage` total 43264 entries (see `raw/07-*`); `ls-files -v` flags H 12298 / S 30966
  (see `raw/08-*`). No other flag letters observed in summary.
- `sparse-checkout list` returns 8 dirs only (see `raw/10-*`); `config --list --local` shows inert origin only
  (see `raw/11-*`). Sparse spec file lists `/*`, `!/*/` plus those 8 dirs; `sources/` absent by design.
  S domain top counts: `sources` + `surveys` only (see machine `sparse_S_top`).
  H domain top: dotfiles + `config/docs/schemas/scripts/specials/templates/tests` + `sources` 11491 +
  `review-data-retained` 31 (see machine `H_top`). All footprint paths are H (see below).
- Single-path example `sources/2026-W34/discovery/discovery-v2.jsonl` (representative failing path in prior commit):
  - `ls-files --stage` shows mode 100644 stage 0 (see `raw/16-*`, exit 0).
  - `ls-files -v` flag H (see prior shell observation; full flags in `raw/08-*`).
  - `ls-files --debug` shows size matching current file size, ino matching current `stat` ino,
    ctime/mtime matching copy time / original mtime (see `raw/15-*`); current `stat` confirms same ino/size
    (diagnosis log). Stat-cache clean, not dirty.
  - `ls-tree HEAD` shows same mode/blob as index (see `raw/17-*`, exit 0).
  - `hash-object` WITHOUT `-w` on absolute worktree path matches index blob (see `raw/18-work-hashes.json`
    entry for this path; batch errors 0, see `raw/18-hash-object-footprint-count.txt`).
  - `ls-files --eol` reports index `lf`, worktree empty marker, no attributes (see `raw/14-*`);
    file bytes are LF-only with no CRLF (checked via read-only python count, no conversion).
    No renormalize was executed here.
  - `cat-file -e` / `--batch-check` for its indexed blob reports present with matching byte length
    (see `raw/20-batch-check-two-stdout.txt`, exit 0 for this entry).
  - Loose object for this blob exists on disk with compressed size consistent with raw length
    (observed via read-only `ls`, mtime at add time; not re-hashed here).
  - Task prompt cited a truncated `e176...` worktree blob vs indexed blob for this path.
    No full 40-char `e176...` object was provided and none was observed in current mechanical outputs:
    worktree (`hash-object` WITHOUT `-w`), index (`ls-files --stage`), and HEAD (`ls-tree`) all agree
    for this path in both new copy and input copy (input checked read-only, same result).
    Do not retroauthorize the truncated claim; see raw files above for authoritative bytes.
    Prior `add --sparse` (empty stdout/stderr, see execution) plus unauthorized renormalize followup
    (empty stdout/stderr, see execution) did not change flags for footprint (all H now);
    inherited skip-worktree/stat-cache no longer applies to footprint, but does apply to S domain below.

## Footprint vs staged vs HEAD

Inputs: `execution-20261203T134658Z/footprint-list.txt` (11522 = 11491 edition + 31 retained),
`staged-names.txt` (11038), current `diff --cached --name-only` (11038, see `raw/09-*`, exit 0).

Mechanical comparison (see `diagnosis-machine.json` counts + `foot-*.json` lists):

- Footprint in index: 11522/11522 (absent 0; see `foot-not-in-index.json` empty).
- Footprint flags: all H (11522 H; see machine `foot_flags`).
- Current staged diff: 11038, all H, exact match to historic staged list length;
  footprint not in diff: 484, all H (see `foot-not-in-diff.json`, machine `unchanged_*`).
  Samples are carryover/collectors and related inactive history retained as labelled history,
  plus 7 present-blobs (including discovery path + 2 production-profiles + 4 evidence html).
- Footprint HEAD presence: 501 in HEAD (776 source? Actually 11522-11021 new = 501 in HEAD?),
  absent 11021 (new review-data + new evidence/tasks). See machine `foot_not_in_head` 11021.
  All HEAD entries under both issue roots present in index (absent 0; see below).
- Worktree hashes (WITHOUT `-w`, batched, 11522/11522, 0 errors; see `raw/18-work-hashes.json`):
  wrong (index blob != worktree hash): 0 (see `foot-wrong.json` empty).
- Indexed blob existence (`cat-file --batch-check` for 3386 distinct footprint blobs;
  see `raw/19-*`): present 2896 distinct, missing 490 distinct.
  Files affected: 477 files (see `foot-missing-blob.json`), all within unchanged 484, 0 within staged 11038.
  Overlap computed mechanically: missing ∩ unchanged = 477, missing ∩ staged = 0.
  Remaining 7 unchanged have present blobs (list in diagnosis log; includes discovery path).

Two issue roots (required tree unchanged):

- `sources/2026-W34`: footprint 7975, index 10618, HEAD 3143.
  HEAD absent in index: 0. Footprint absent in index: 0.
- `sources/SP-efficient-llm-2026`: footprint 3516, index 3516, HEAD 1.
  HEAD absent in index: 0. Footprint absent in index: 0.
- See machine counts; full HEAD/index sets in `raw/12-*`, `raw/13-*`, `raw/07-*`.

Sparse cached-tree domain:

- S 30966 = `sources` 25048 + `surveys` 5918. H 12298 as above.
- Footprint contributes `sources` 11491 H (7975 + 3516) + retained 31 H; no footprint S.
- Staged diff contributes H 11038 only; no S.
- Unchanged footprint 484 H only; no S.
- Therefore explicit `add --sparse` did materialize H for the enumerated safe set;
  residual S is outside footprint (inactive history/bulk/surveys), still skip-worktree and sparse-absent.

Is staged footprint complete/necessary?

- No. Staged diff 11038 is not the full required tree. Commit builds full tree from index (43264 entries),
  not from diff alone. The 484 unchanged footprint files (including 7 present + 477 missing) are still required.
  Any missing UNCHANGED index entry still blocks tree-write. Current precise blockers below.

## Prior prohibited-continuation disclosures (not retroauthorized)

- Pre-commit `diff` exit 128 with unreadable object (see `execution-20261203T134658Z/diff-before-stderr.txt`).
  Current `cat-file -e` for that object exits 1 with no output (see `raw/06-*`); `--batch-check` reports
  `missing` (see `raw/20-*`). Operator CONTINUED after this prohibited failure; this diagnosis discloses
  and does not retroauthorize. No `diff` requiring that object was retried here beyond read-only `ls-tree`
  top-level (which succeeds without recursing into missing subtree) and `diff --cached` (index vs HEAD,
  exit 0, no worktree traversal into missing domain).
- Prior commit `invalid object` for discovery path (see `execution-20261203T134658Z/commit-stderr.txt`, HEAD unchanged).
  Current mechanical shows that path present/clean/H as above. The error site is preserved as evidence;
  current blockers are broader (see below). No commit/tree-write was retried here per instructions.
- Unauthorized renormalize followup (empty outputs in execution) is disclosed as operator deviation;
  no renormalize, no `update-index`, no `hash-object -w`, no sparse-rule change was executed here.

## Full-index missing domain (precise blockers for tree-write)

Read-only `cat-file --batch-check` for all 29947 distinct index blobs (see `raw/21-*` + `all-index-missing-*.json`):

- Distinct blobs: present 3673, missing 26274 (see `all-index-missing-summary.json`).
- Affected index entries: 31407 files (see `all-index-missing-files.json`).
  By flag: H 477 (all footprint unchanged as above), S 30930.
  By top: `sources` 25490, `surveys` 5917.
  By footprint: footprint 477, non-footprint 30930.
  By root: `sources/2026-W34` 3085 entries, `sources/SP-efficient-llm-2026` 0 entries.
  By staged: in staged diff 0, not in diff (unchanged) 31407.
- Therefore staged 11038 blobs are all present, but 31407 unchanged entries lack objects and would still
  block `write-tree`/commit. Domains blocking: H footprint history/collectors (477, all W34, 0 SP) plus
  S sparse-absent `sources` (other years/issues/bulk) and `surveys` (5918).
  No missing-ok, forged blob, fake ancestry, or partial-tree silent deletion is proposed.

## Minimal lawful recovery (PROPOSED ONLY, not executed)

If root authorizes a repair dispatch (separate context, same isolated copy/bare only):

1. Programmatically validate PRESENT explicit 11522 real bytes (already validated here: 11522/11522 hashed
   WITHOUT `-w`, 0 errors; see `raw/18-*`). Re-validate at repair time with same read-only method; do not trust
   this diagnosis as authority to skip validation.
2. For the 477 H footprint paths whose indexed blobs are missing but worktree bytes are present and match
   index (`wrong` 0), run `git hash-object -w` on those explicit absolute paths only (creates the 490 distinct
   missing blobs for footprint; preserves all other bytes), then `git update-index --index-info` for those
   477 paths only with mode/blob/path from validated data. Preserve all other index entries (including all
   30930 S sparse-absent) unchanged; do not change sparse rules, do not drop missing files, do not forge blobs,
   do not invent ancestry, do not touch HEAD/refs/config/origin. Record actual `hash-object -w` stdout (new blob IDs)
   + `update-index` exit/raw + before/after `ls-files --stage` for those paths.
3. Ordinary commit with normal hooks and process-scoped `OpenCode Rehearsal Operator` identity (no empty/amend/force/
   bypass/cleanup/reset) on the new copy only, parent actual starting commit, meaningful pending-only message.
   Verify exact committed inventory/source bytes and no outside-scope delta; save full HEAD/parent/tree.
4. Only after footprint blobs are present AND full-index missing domain is resolved or lawfully scoped by root
   (S domain has no present worktree bytes to hash; cannot be fixed by `hash-object -w` without inventing bytes),
   proceed to bare seeding/push per `astra-operation-resolution.md` §4. Current S missing (30930 entries,
   `sources` + `surveys`) has no validated present bytes in this worktree and therefore cannot be lawfully
   staged here. Pushing a partial tree by omitting S or substituting forged blobs is prohibited.
5. Stop before genuine Human Decision; no Production/main/Draft/PDF/R4/new code/crawl.

Why this preserves safety: it stages only validated present bytes already inventoried, leaves sparse-absent
untouched, uses normal hooks, and does not hide the remaining S missing domain. If S cannot be lawfully
provided from available ancestry, full-tree commit remains blocked by design.

## Data authority / next safe option

- All current data auth remains refs/State validate later; no artificial Git objects were created in root repo
  (no `hash-object -w`, no `update-index`, index mtime/HEAD unchanged; see above).
- Next safe option: STOP. Return this dossier to root. Precise blockers for any commit attempt now:
  (a) 477 H footprint unchanged files with missing blobs (fixable via above lawful staging if re-validated),
  (b) 30930 S sparse-absent entries with missing blobs and no present worktree bytes (not fixable here),
  (c) unreadable tree object blocking pre-commit `diff` traversal (see `raw/06-*`, execution `diff-before-stderr.txt`),
  (d) Profile branches still absent, origin still inert, no push performed.
- Do not retry commit, do not attempt `write-tree`/commit diagnostics, do not run renormalize/sparse-change/
  fetch/repack, do not start project validation children. Await root scope decision on S domain and missing-tree
  domain before any repair dispatch.

Actual command exits: all in `raw/*-exit.txt` (0 unless noted: `06-cand-cat-b797-exit.txt` = 1).
No hand-transcribed hashes in this prose; see `raw/` + `diagnosis-machine.json` + `all-index-missing-*.json`.
