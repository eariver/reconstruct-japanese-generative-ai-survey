# Controlling correction — supersedes prior diagnosis counts (READONLY)

Original `diagnosis-20261203T140659Z/report/machine/raw` preserved untouched; this `correction-20261203T141445Z/`
controls for all counts below. No Git write/index/ref/commit/config/source/State/network/test/import/tree-write
was executed; env fetch disabled, explicit isolated dirs only. All numbers below are program-generated here
with `-z` exact parsing and row-count asserts; prose contains no hand-transcribed hashes (see `raw/*.bin`,
`correction-machine.json`).

## What was wrong

Prior diagnosis mixed OID domains: `need_blobs` combined footprint INDEX OIDs plus footprint HEAD OIDs
(combined distinct 3386), while affected files counted INDEX-only. It then presented combined missing distinct
490 as footprint missing against 477 INDEX-affected files, which is impossible for a single domain
(distinct missing must be <= affected paths). Recovery text repeated the mismatch as
477 paths creating 490 distinct objects.

Disclosure like prior unit: old numbers were program-generated, not manually copied, but from a mixed domain
without a domain label. The presentation as INDEX missing was inaccurate and is withdrawn. Use corrected
INDEX-only numbers below as authoritative; HEAD-only and combined numbers are reported separately only to
explain the old 490.

## Exact method (new)

- `ls-files --stage -z` parsed on NUL/TAB with mode/OID/stage asserts; 43264 records, 0 parse fails, 0 dups.
- `ls-files -v -z` parsed on NUL with flag asserts; 43264 records.
- Footprint list read as bytes: 11522 newlines, 11522 splitlines, 0 empty, 0 whitespace/tab issues, 0 dups,
  11522 distinct; 0 absent in index.
- `ls-tree -r -z HEAD`: 32243 records, blob map built for HEAD domain separation.
- `hash-object` WITHOUT `-w` in 400-path arg batches: 11522/11522, each batch exit 0 with explicit
  `len(out)==len(in)` assert before any join; no `zip` silent truncation (lengths asserted, OIDs validated
  as 40-hex, positional mapping only).
- `cat-file --batch-check` for unique INDEX OIDs (footprint) and unique ALL-INDEX OIDs separately, plus
  HEAD-only and combined for explanation: each with `len(out)==len(in)` assert and per-row OID identifier
  mapping assert (`parts[0]==input OID`); unknown rows 0. No fetch, no writes.

Raw: `raw/01-ls-files-stage-z-*`, `02-ls-files-v-z-*`, `03-footprint-*`, `04-ls-tree-r-HEAD-z-*`,
`05-hash-batch-*` (29 batches) + `05-work-hashes.json`, `06-batch-check-foot-index-oids-*`,
`07-batch-check-foot-head-oids-*`, `08-batch-check-foot-combined-oids-*`,
`09-batch-check-all-index-oids-*`, `10-commit-stderr.bin` + `10-diff-before-stderr.bin` (verbatim copies
of execution labels for reference, not re-typed).

## Corrected authoritative counts

Footprint total 11522 (distinct 11522):

- Distinct footprint INDEX OIDs: 3369.
- Missing INDEX distinct: 473. Affected INDEX-missing paths: 477. Assert holds: 473 <= 477.
  (4 duplicate blobs among affected; see `foot-affected-index-missing.json` 477 entries.)
- Wrong (INDEX OID != worktree hash): 0. See `foot-wrong.json` empty.
- Absent in index: 0.
- Distinct footprint HEAD OIDs: 497. Missing HEAD distinct: 490 (explains old 490; HEAD domain only).
- Combined INDEX+HEAD distinct: 3386. Missing combined distinct: 490 (same HEAD-driven value).

Full index:

- Distinct ALL-INDEX OIDs: 29947. Missing distinct: 26274. Affected paths: 31407.
  Assert holds: 26274 <= 31407.
- By flag: H 477, S 30930. By top: `sources` 25490, `surveys` 5917.
- Footprint among missing: 477 (all H, all `sources`, all W34 per prior split; SP 0).
  Non-footprint among missing: 30930 (all S).
- Staged diff still 11038 per prior `diff --cached` (reused read-only; new correction did not need to rerun
  worktree diff); missing in staged: 0 (all staged blobs present). Missing all 31407 are unchanged
  (not in staged diff).

Two roots (unchanged from prior, now with exact keys):

- `sources/2026-W34`: head 3143, index 10618, foot 7975; head-absent-in-index 0, foot-absent-in-index 0.
- `sources/SP-efficient-llm-2026`: head 1, index 3516, foot 3516; absent 0/0.
- Absent sparse paths: 0 footprint-absent in index in either root. S domain remains 30930 entries
  outside footprint (other `sources` + `surveys`), still skip-worktree and sparse-absent by spec.

Top-level classification for root: corrected missing objects = 473 distinct / 477 paths footprint H
(all `sources`), plus 26274 distinct / 31407 paths full-index (H 477 + S 30930; tops `sources`/`surveys`).
Do not use unproved 490 for footprint INDEX missing; 490 is HEAD/combined domain only.

## Failing path status (no unsupported cause)

Discovery example path (failing label in `execution/.../commit-stderr.txt`):

- Current mechanical: in index yes, in HEAD yes, in worktree yes, flag H, INDEX==work==HEAD,
  blob status present (see `correction-machine.json` discovery block; OIDs not re-typed here).
- Initial error labels preserved verbatim in `raw/10-commit-stderr.bin` (commit invalid-object error,
  HEAD unchanged) and `raw/10-diff-before-stderr.bin` (pre-commit unreadable-object exit 128).
- Transition cause (why present now vs error then) is NOT established by readonly evidence here.
  No claim is made that renormalize/add created it, that stat-cache caused it, or that retry would succeed.
  Concrete current missing objects above plus concrete commit error suffice; no tree-write probe was
  executed per instructions (mutating probe prohibited).

## Qualified tree-write statement (replaces blanket claim)

Prior prose claimed any missing UNCHANGED entry necessarily blocks tree-write. That is withdrawn as
unproved full-tree proof. Correct qualification: Git commit can reuse valid cache-trees for unchanged
subtrees; whether a given missing blob blocks depends on current active index cache-tree validity/
invalidation, which was not probed here (probing via `write-tree`/commit would mutate and is prohibited).
What is established without such probe: (a) 31407 index entries reference missing objects (473 distinct
footprint H + 26274 distinct total), (b) prior normal commit failed with invalid-object error for the
footprint path noted above and left HEAD unchanged. Those concrete facts alone sustain STOP; no claim of
an executed failed full-tree proof is made.

## Why a scoped-retention snapshot needs explicit override (not blessed now)

Astra §4 prohibits staging sparse-absent deletions, missing-ok, forged blobs, fake ancestry, and partial-tree
silent deletion. A snapshot containing only the 11522 footprint bytes would omit 30930 S entries (plus other
HEAD content outside footprint) from the committed tree versus HEAD/index (32243 HEAD / 43264 index).
Committing such a tree would therefore constitute sparse-absent deletions by omission, even if footprint
blobs were all present after lawful `hash-object -w` + `update-index` for validated present bytes.

Hence a scoped-retention snapshot (footprint-only tree) would require explicit root override authorizing
those deletions/partial retention as a deliberate retention scope, with updated HEAD/tree expectations and
durable-State validation consequences. This correction does not bless such deletion and does not authorize
it; it only states the exact reason the override would be needed. Without that override, full-tree commit
remains blocked by the S missing domain which has no present worktree bytes to lawfully stage here.

Actual exits: `raw/*-exit.txt` (all 0 except none failing; `ls-files`/`ls-tree`/`hash`/`batch-check` all 0).
Original diagnosis preserved; this file + `correction-machine.json` + `raw/` control for counts.
