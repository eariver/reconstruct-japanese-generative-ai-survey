# Independent real postcondition review — SP observer failure

**Verdict: `POST_FAILURE_INVESTIGATION_COMPLETE_REAL_SURFACE_ONLY_FAILED_CONFIRMED`.**

Read-only stdlib investigation (`python3 -B`; no project/runner imports, no Git commands at all, no
network, no subagents, no rerun/cleanup/restoration). Only the two new review files were written in
this packet; no runtime or prior packet file was edited.

## Exact `.git` change (all `.git` paths compared)

- Current `.git`: **3,897 files / 279 dirs / 84,020,076 B**; all file `nlink == 1`, no
  symlinks/nonregular files; all dirs `0o775`; no inode sharing with author `.git`, workspace
  `.git`, or non-Git worktree files.
- Path and directory sets equal baseline; **3,896/3,897 files byte/ SHA256 / mode / nlink
  identical**. The only byte-different path is **`.git/index`**:
  - baseline (author copy exact, SHA256 matches baseline) `afa7d6e6…`, 2,658,670 B, `0o664`, nlink 1;
  - current `0e215bf7…`, same 2,658,670 B / `0o664` / nlink 1; inode 26118155, mtime
    `2026-12-25T12:21:06.829606Z`, ctime `12:21:06.830867Z`;
  - index v3, 12,362 entries: **12,315 changed entries only in `ctime_s`/`ctime_n`/`ino`**, set to
    current operational-copy worktree lstat values; 47 unchanged (45 absent extended/`skip-worktree`
    Git-only entries + 2 working `production-state.json` entries whose bytes differ from the index
    entry); **0** changes to paths, oids, modes, flags, uid/gid, mtime, size, dev; TREE extension
    identical; trailing index SHA-1 valid.
  - Therefore this is a **stat-cache-only Git index refresh**, not an add/commit/content/ref change.
    HEAD, refs, config, objects, logs, shallow, hooks, etc. are all byte-identical to baseline.

## Verified intact content (non-Git worktree)

- Final non-Git inventory: **12,363 files / 276 dirs / 350,422,133 B**, files digest
  `f057ed6d77604293ac00cfe1309fb29c2957c0139008ee78f4a28a11cd9e5bbf`; combined worktree+`.git`
  full identity: **16,260 files / 555 dirs / 434,442,209 B**;
  combined files digest `7c52ff771c97f95104c8e3f3a4145aede6d831e48740028b16e1daafde6cf8c3`.
- Against baseline: exactly two added files and four added dirs, **no changed or missing** baseline
  files/dirs; all other bytes/modes/sets intact.
  - W34 output `sources/2026-W34/publication/v2/reader-surface-input-v2.json`: 101,078 B,
    `6c2dde6e…`, `0o664`, nlink 1.
  - SP output `sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json`: 256,255 B,
    `a475848b…`, `0o644`, nlink 1.
- W34 post inventory is internally consistent (`53ca458b…`, 12,362 files, 350,165,878 B, 274 dirs,
  12,636 nodes) and equals current minus the two SP dirs + output for files/dirs/count/bytes/hash.
  Its nodes differ only for parent `sources/SP-efficient-llm-2026` (mtime/nlink 12→13 after SP
  created `publication`); expected directory metadata from the new subtree.
- Both stdout JSON files match plan/actual output contract (issue/profile/path/status/hash,
  canonical `core.json_bytes` serialization, parseable, no forbidden metadata patterns hit);
  stderr empty. Content checked as evidence only; no semantic/schema-gate acceptance.
- SP-DATA (`SP_DATA_PASS`, `dbac4df1…`) matches W34 post, actual W34 output, planned argv; markers
  and run-evidence hashes match.
- Both States remain `DRAFT_COMPLETE` / `stage:reader-publication-validation`; profiles, 8
  checkpoint-provenance rows each, approval gates and human decision match pins; acceptance-revision
  guard files are absent.

## Supervision and failure

- W34: rc/exit 0, 299.77 s monotonic, no timeout/TERM/KILL, group gone after reap; SP: rc/exit 0,
  54.89 s, same clean group outcome; event order strict; W34/SP stdout/stderr sizes/hashes match
  supervision records. Time ordering verified: W34 marker 12:15:15 → W34 12:15:19–12:20:19 → SP
  DATA 12:20:23 → SP marker/start 12:20:23–12:20:25 → SP end 12:21:19 → failure 12:21:21Z.
- Failure is exactly supervisor `verify_route_post` lines 1397–1399: `.git changed during route`,
  `REAL_SURFACE_ONLY_FAILED`, preserved `SP-failure.json`, all DB/markers/outputs.

## Cause, inference, authority

- **Supported cause:** index mtime falls inside the SP child window; W34 surface-only returns at
  `survey_weekly_semantic_publication_v2.py:254` before `_verify_head_bytes` (line 281), while SP
  Longform calls `generated.verify_tool_basis` at `survey_longform_semantic_publication_v2.py:375`
  before output write (lines 453–455). That routine runs read-only Git `cat-file`/`merge-base`/
  `diff`/`ls-files`/`show` subprocesses; the existing frozen test comment at
  `tests/test_survey_gate_cli_persisted_review_v2.py:173` notes read-only Git invocations may
  refresh the index. Index stat values match the copy's current lstat; SP output was written ~13 s
  later. This strongly supports a read-only Git index-refresh side effect in the SP path.
- **Inference / not isolated:** exact triggering Git subcommand (most likely worktree
  `diff --quiet HEAD` or `ls-files`) and why inherited `GIT_OPTIONAL_LOCKS=0` did not suppress the
  rewrite are not experimentally proven (no Git execution/syscall trace permitted).
- **Authority/scope:** strict observer failure is valid for its equality rule; the index rewrite is
  derived cache metadata inside `.git` (outside the planned output-only delta) but changes no
  source/State/CP/gate/ref/object/HEAD content. Do not cleanup, restore, retry, accept as semantic
  authority, or silently repin; root/Human must disposition.

## Actionable residuals

1. Decide disposition of preserved `REAL_SURFACE_ONLY_FAILED` and the stat-only `.git/index`
   change; no retry/restore is authorized by this review.
2. Before any new run, isolate the exact Git read command in scratch and prevent or explicitly
   guard index stat-cache writes (do not weaken `.git` checks without a reviewed rule).
3. Treat both outputs as evidence only pending independent content/semantic review; no State/CP/gate
   advancement, PDF, publication, or semantic record.
4. If the index refresh is accepted, retain the exact baseline/current index hashes and stat-only
   proof plus re-verified immutable Git files; never silently repin.
