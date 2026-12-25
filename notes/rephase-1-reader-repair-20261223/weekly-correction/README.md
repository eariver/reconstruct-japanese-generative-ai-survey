# weekly-correction — §14 preparation (W34-only)

**Status: `PREPARE_PASS`; `PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION`; W34 `DATA_PREFLIGHT_PASS`. No execute, writer, marker or child; SP surface retained static from run 01.**

## Corrected operational copy

- Output from author `0ba0018d` working copy:
  `.rephase-1-editorial-runtime/reader-corrected-20261225T125512Z/candidate-work`
- Worktree **12,362 files / 274 dirs / 350,321,112 B**, inventory SHA256
  `f5ee20c2b50f99088d8b7604ac5df9e24eb361516af88ec2cd6c63e8dcca8af7`;
  `.git` **3,897 files / 84,020,076 B**, identical to v3 baseline
  (`ace0a846…`, index `afa7d6e6…`), no alternates/commondir, fresh inodes.
- Exact deltas vs v3 baseline (`5b1ef7a2…`/`cbeca422…`):
  - added files: `sources/2026-W34/execution/reader-repair/weekly-input-r3.json`
    (103,352 B `e4c8d970…`), `sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json`
    (256,255 B `a475848b…`, mode `0o644`)
  - removed file: `sources/2026-W34/execution/reader-repair/weekly-input-r2.json`
  - unchanged baseline files: 12,360 (incl. `sources/SP-efficient-llm-2026/execution/reader-repair/longform-input-r2.json`)
  - added dirs: `sources/SP-efficient-llm-2026/publication`, `.../v2` (0o775)
  - no W34 surface or publication dirs; all 3,897 baseline Git files/dirs identical.
- No old file edits; old pins all unchanged; inode overlap 0 with author/v3/
  workspace Git/source files; all new files nlink 1.

## Weekly input correction

- `notes/rephase-1-reader-repair-20261223/weekly-input-r3.json` —
  **103,352 B, SHA256 `e4c8d970c12f4f5684da86967fd17b2af3521c0fc66739601b3c97b5039266e6`**
- Exactly two substitutions from R2; JSON leaf diff exactly
  `/reader_body/packages[1]/blocks[14]/text` and
  `/reader_body/packages[4]/blocks[1]/text`; no other changes.

## SP provenance

- Retained byte-identical run-01 surface: `a475848b…` (256,255 B, 0o644);
  linked to `run-reader-r2-01` via `sp-provenance.json`
  (`938ed550a5a9da824c18359617ca0e9de21497020f2b5c2b6595f22f2c0661dc`).

## Plan and DATA preflight (W34-only)

- Code `code/weekly_correction.py` (53,018 B,
  `b62f983d554fccd6efd36e15ed70f6bb4cd3b0e96cdb6cfefa9928824f648fcf`);
  reuses pinned v5 `run_supervised` by verified bytes `d410ad5a…`
  (callable; no v5 execute/setup called).
- `plan.json` (`79a35588…`) + `plan.md`; `copy-evidence.json`
  (`af575c54…`), `copy-identity.json` (`352cf6f0…`),
  `sp-provenance.json`, `expected-w34-surface-diff.json` (`9098deb2…`).
- Expected W34 output from run-01 surface differs by exactly the two named
  text changes only: **101,135 B, SHA256
  `f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a`**,
  leaf diffs `/packages[1]/blocks[14]/text` and
  `/packages[4]/blocks[1]/text`.
- `data-preflight-W34.json` (`e5e0d6a5…`): PASS; W34-only, strict `.git`
  unchanged, no W34 output/dirs present, pypdf 6.16.2 visible in isolated env
  with `PYTHONUSERBASE=/home/eariver/.local`; markers `[]`, children `[]`,
  `real_writer_executed=false`; no project imports/network/reconstruct Git.
- Execute remains unrun pending independent confirmation.
