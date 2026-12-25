# real-prep-v3 — setup, plan, and W34 DATA preflight

**Status: `SETUP_COMPLETE` + `PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION` + `DATA_PREFLIGHT_PASS` (W34); SP full DATA `DEFERRED_PENDING_W34_POST`. No real writer, marker or child was launched.**

## Isolated operational copy (new)

- Author source (read-only): `.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work`
- New independent copy including `.git`:
  `.rephase-1-editorial-runtime/reader-real-20261224T153250Z/candidate-work`
- Worktree: **12,361** files, **350,064,800 B**; `.git`: 3,897 files
  (independent objects, no alternates/commondir, config pins, no shared
  inodes, all new files nlink 1).
- All **782** source files match pinned `expected782.json`; all **11,577**
  retained files (incl working Draft States) match post-inventory
  SHA256/mode; 45 Git-only absences; inputs placed byte-exact:
  - `sources/2026-W34/execution/reader-repair/weekly-input-r2.json`
    (103,295 B, `f3fe96fe…`)
  - `sources/SP-efficient-llm-2026/execution/reader-repair/longform-input-r2.json`
    (223,592 B, `0947cf7e…`)
- No reader outputs or `publication` dirs exist yet in the copy.
- Totals are derived (not stale literals): pinned 782 source rows
  **12,583,943 B** + 11,577 verified retained rows **337,153,970 B** =
  **349,737,913 B** pre-input; + 2 pinned inputs **326,887 B** =
  **350,064,800 B** operational baseline.
- Git anchors verified by direct `git cat-file commit <oid>` body-OID
  recomputation and parsed tree/parent (no `show/log/rev-list/merge-base`
  walks): `HEAD 0ba0018d… → 4daf… → 004269… → 2454… → deaa…`
  (trees `2be0686e…/8166e6ca…/0b45d1fd…/a5483f43…`), plus every 782
  committed blob equality via `ls-tree`. Recovery
  `refs/heads/codex/rephase-candidate-recovery = b40de600…` is a separate
  ref with **no ancestry assumption**.
- Old preserved raw ref names verified before start (74 identical ref dicts
  in old raw index). Prior `real-prep` and `real-prep-v2` attempts and v2
  partial copy are preserved unchanged.

## Planned runner (not executed)

- Plan: `plan.json` (23,387 B, SHA256
  `9f1286a5c16d92f195fc332625896fd4f79ccaf265a7d600c4702a768e9368bc`)
  and [plan.md](plan.md), status pending independent confirmation.
- W34 then SP one-shot commands, `--materialize-surface-only`, exact flags
  verified from source; isolated child env includes
  `PYTHONUSERBASE=/home/eariver/.local` (verified pypdf 6.16.2 visible
  before operation without product imports); 1200s timeout, 5s TERM grace then
  KILL/wait/reap owned process group; exclusive per-child marker before
  preflight; W34→SP only if W34 post verified.
- Expected post-modes from source under child umask `0o002`: W34 file
  `0o664`, SP file `0o644`, both new dirs `0o775`; allowed delta exactly one
  canonical `reader-surface-input-v2.json` plus `source_root/publication`
  and `.../v2` dirs per edition; all States/inputs/source/git unchanged.

## Actual DATA preflight

- `data-preflight-W34.json` (39,632 B, SHA256
  `601ca8e4f4acad694438b19af84f820596c64cfc5b081ed51b9243f8170ad1bb`)
  — W34 `DATA_PREFLIGHT_PASS` using the same preflight function as future
  execute; no markers (`[]`), no children (`[]`), no project imports, no
  writer; copy unchanged after preflight.
- SP full DATA is `DEFERRED_PENDING_W34_POST` (requires exact W34 post
  inventory including W34 surface SHA); static SP entrypoint/input/state/
  output/dir/mode checks recorded.
- Copy identity: `copy-identity.json` (`83e704cb…`); setup evidence:
  `setup-evidence.json` (`db42b598…`); inspection: `pre-run-inspection.json`
  (`fe915cca…`); baseline inventories under `inventories/`.

Independent confirmation is still required before `execute`; no real writer
has run.
