# Independent final surfaces post-check — W34 R3 / SP R2

**Verdict: `FINAL_SURFACES_VERIFIED_PASS`** (filesystem/content postcondition only; not a formal
semantic/schema/TeX/PDF/State approval). Read-only stdlib `python3 -B`; no project/runner imports,
no execution, no Git commands, no network, no subagents. No runtime, old-copy or prior-packet edits.

## Final surfaces and byte-exact relation

- **W34 R3 input** `sources/2026-W34/execution/reader-repair/weekly-input-r3.json` — 103,352 B,
  SHA256 `e4c8d970c12f4f5684da86967fd17b2af3521c0fc66739601b3c97b5039266e6`, `0o664`, nlink 1
  (equals packet R3 pin; old copy retains R2 `f3fe96fe…`, corrected copy has R2 absent).
- **SP R2 input** `sources/SP-efficient-llm-2026/execution/reader-repair/longform-input-r2.json` —
  223,592 B, SHA256 `0947cf7ede5b067d9e74e1ad54e3e6b819564ed26b1041862451f48b54f95af8`, `0o664`,
  nlink 1.
- **W34 final surface** `sources/2026-W34/publication/v2/reader-surface-input-v2.json` —
  **101,135 B**, SHA256 **`f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a`**,
  `0o664`, nlink 1. Previous run-01 surface (`reader-real-20261224…`) is 101,078 B / `6c2dde6e…`.
  Each old substring occurs exactly once; literal byte replacement of both reproduces final W34
  surface byte-for-byte exactly (`+57 B`):
  - `2028年初頭の800MW` → `2028年の800MW` (21→15 B);
  - `土台やベンチマークを変えると堅牢性の順位は移らないという` → `ある土台やベンチマークでの堅牢性の順位は、別の土台やベンチマークにはそのまま当てはめられないという`
    (84→147 B).
  Full JSON leaf diff is exactly `/packages[1]/blocks[14]/text` and `/packages[4]/blocks[1]/text`;
  no other value changed; both canonical `core.json_bytes` serializations round-trip; stdout JSON
  (`241 B`, `8368bbfd…`) matches final file hash/path/issue/status.
- **SP surface** `sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json` —
  **256,255 B**, SHA256 **`a475848ba0828a1d2398ed03889148390891b52a3fd7783e2415cbfb2be0b3b0`**,
  `0o644`, nlink 1; **byte-identical to old run-01 SP surface** (same size/hash/mode); no SP
  regeneration or change. SP publication/v2 dirs are retained `0o775`.
- W34 R2→R3 input leaf diff is exactly the matching two `/reader_body/packages[...]/blocks[...]/text`
  values; R3 input is exact byte replacement of old R2 input.

## Full sets, modes, Git and source/State

- Final non-Git worktree: **12,363 files / 276 dirs / 350,422,247 B**, files identity
  `837a5f705c2bb54dc2a123d88203d0ad8bf3e30c95995292848b106c1eb932fd` (equals run-evidence post).
  Compact forward digest `82277e8b2d35276b5f9bc43c21315268ab4032de9518cabc0e7ff92dab7b8833`
  (`jdigest({"files": files-with-bytes/sha256/mode/nlink, "dirs": sorted dirs, "dir_modes":
  dir-modes})`, compact sorted UTF-8 JSON). Pre-run reconstruction (minus W34 output/dirs):
  12,362 files / 274 dirs / 350,321,112 B / `f5ee20c2…`, matching pinned copy identity.
- Against v3 baseline (`12,361 / 272 / 350,064,800 B / 961f5827…`): added R3 input, W34 final
  surface, SP surface; removed W34 R2 input; added W34 and SP `publication` + `publication/v2`
  dirs; **all other 12,360 baseline files byte/mode/nlink-identical; no other added/changed/gone
  paths; no gone dirs**. All files `nlink == 1`, modes preserved/expected, all dirs `0o775`, no
  symlinks/nonregular files, no `__pycache__`/`.pyc`.
- `.git` strictly equals v3 baseline: **3,897 files / 279 dirs / 84,020,076 B /
  `ace0a846…`**, index unchanged `afa7d6e6…` (2,658,670 B, `0o664`), all modes/nlink identical;
  no new/gone paths; no alternate/commondir; no inode overlap with old copy, author source,
  workspace `.git` or worktree. Old run copy and its failed `.git/index` (`0e215bf7…`) are preserved.
- Source/State: all **782/782** source rows match pinned `expected782.json`; both States remain
  exact `DRAFT_COMPLETE` / `stage:reader-publication-validation` pins (`9c105141…` 5,467 B and
  `6f4324f0…` 5,623 B), profiles `2a8c3089…` / `aff05fd5…`, approval gates `55b39bc1…` /
  `472d89ba…`, human decision `be9672a2…`; each State's 8 non-None checkpoint-provenance refs
  match actual files, 4 pending refs remain None, and both
  `orchestration/v2/acceptance-revision.guard.json` are absent.
- Run `weekly-correction-v2/run-w34-r3-01`: `REAL_SURFACE_ONLY_PASS_W34`; child rc/exit 0,
  297.85 s monotonic (< 1200 s), no timeout/TERM/KILL/residuals, group gone after reap; stdout
  matches actual output; stderr 0; post count/bytes/inventory hash matches actual; marker and
  run-evidence hashes match; argv/cwd/env match plan; no failure/refusal files.
- Existing display pack `outputs/reader-surfaces-0ba0018d` was observed with all 4 snapshot files
  byte-exact to these final inputs/surfaces (manifest 17,246 B / `93f6ab3f…`); not modified here.

## Qualifications

Filesystem/content postcondition only: no project schema/gate import or validator, no semantic or
visual review, no TeX/PDF build, no State/approval/publication/audit advancement. Baseline stored
inventories lack inode/mtime; live inode separation and current node digest are observations, not
historical baseline fields. Forward stable identity is the compact content digest + baseline pin
formula above; `nodes_digest` is not required for content equality across copies. W34 old copy
remains `REAL_SURFACE_ONLY_FAILED`; only corrected W34 R3 run passed its postcondition.
