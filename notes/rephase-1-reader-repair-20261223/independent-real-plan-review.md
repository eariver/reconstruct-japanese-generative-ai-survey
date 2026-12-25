# Independent review — real-prep-v3 plan (NOT CLEAN)

**Verdict: `NOT_CLEAN` — actionable findings; `real-prep-v3/independent-confirmation.json` was NOT created.**

This review is independent of the plan author/implementer. It was read-only: stdlib-only inspection
(including zlib/loose+pack object parsing without invoking `git`), no project imports, no writer
execution, no network, no subagents, no reconstruct Git commands.

## Scope and inputs checked

- `notes/rephase-1-reader-repair-20261223/astra-resolution.md` §9 and §6–§8 context.
- `real-prep-v3/plan.md`, `plan.json`, `setup-evidence.json`, `pre-run-inspection.json`,
  `copy-identity.json`, `data-preflight-W34.json`, `README.md`, `STALE-ASSUMPTIONS.md`,
  `code/real_prep_v3.py`.
- Frozen `0ba0018d250c464823e4b35280742c005d290dfb` scripts in the operational copy:
  `scripts/survey_weekly_semantic_publication_v2.py` (SHA256
  `a6dd62a69e7071ff1ba008ff876cc72dd31138a468dee14127402b361326364c`),
  `scripts/survey_longform_semantic_publication_v2.py` (SHA256
  `386f30a558be8366d972738e410dc2bbc38c6bff2738fab46ea3ad50f3ce2a3e`),
  `scripts/survey_production_v2.py` (SHA256
  `cdc6474b3c46e42ba51559562f925a320f2b64aeefaa866602e218d7fc9052ce`), plus
  the materialize-surface-only call graph and its transitive reader/authority modules.
- Operational copy `.rephase-1-editorial-runtime/reader-real-20261224T153250Z/candidate-work`
  and its independent `.git`, plus source copy
  `.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work`.
- Git conclusions below were obtained by reading `.git` files and decoding loose/pack objects
  with stdlib only; no `git` command was executed.

## Verified clean facts

- Pinned file identities match on disk: `plan.json` 23,387 B / `9f1286a5…`, `real_prep_v3.py`
  83,210 B / `c93d8af6…`, `pre-run-inspection.json` 14,907 B / `fe915cca…`,
  `setup-evidence.json` 33,588 B / `db42b598…`, `data-preflight-W34.json` 39,632 B /
  `601ca8e4…`, baseline inventories 3,850,183 B / `5b1ef7a2…` and 826,214 B / `cbeca422…`;
  all prior real-prep/v2 files and the v2 partial copy are preserved.
- Operational copy currently equals its saved baseline exactly: worktree **12,361 files /
  350,064,800 B** (272 dirs), `.git` **3,897 files / 84,020,076 B**, all files `nlink == 1`, no
  symlinks/`__pycache__`/`.pyc`, no reader-surface outputs or `publication` dirs present.
  782 source files match `expected782`, 11,577 retained rows match post inventory sha/mode, both
  R2 inputs are byte-exact (`f3fe96fe…` / `0947cf7e…`) with mode `0o664`, 45 Git-only paths
  absent, and source/operational inode sets disjoint (`0` overlap).
- Git state independently matches the recorded anchors: HEAD `0ba0018d…` (parent `4daf…`,
  tree `2be0…`), bounded chain trees/parents, exact 5 refs, config hashes, hooks, shallow
  `774dd39a…`, no `commondir`/`alternates`, 782/782 committed blob equality, 45 tree-only
  paths equal the git-only inventory. All required closure blobs (41 longform / 36 weekly),
  control-path blobs and PREARCH own-epoch objects (`cc1c7fd1…` / `ae0dd1ee…`, config/contract
  inputs, historical profile, schema ids) are present and readable; recomputed Contract8 matches
  the recorded checkpoint/manifest contracts. Index matches HEAD tree (12,362 entries, modes/oids).
- State/data checks: both `production-state.json` are `DRAFT_COMPLETE`, issue IDs match, profile
  byte refs and `checkpoint_provenance` refs exist and match; `paths.source_root` is
  `sources/<issue>`; both R2 inputs are addressed to the matching issue/state; W34 preflight
  output records `DATA_PREFLIGHT_PASS`, no markers/children, copy unchanged; pypdf probe data
  is consistent.
- These genuinely match the frozen source expectations for the `--materialize-surface-only`
  commands (not just prose):
  - argv/flags: both CLI parsers accept `--repo-root --state --input --semantic-review` and
    `--materialize-surface-only` (`store_true`); both reject nothing needed by the planned argv.
  - stdout domain: both print exactly `issue_id`, `structured_surface` (repo-relative POSIX path
    `sources/<issue>/publication/v2/reader-surface-input-v2.json`), `surface_sha256` (SHA256 of
    the written file bytes) and `status="SURFACE_MATERIALIZED"`; runner compares the same domains.
  - output paths/modes/exact delta: weekly uses `core.write_json` → `Path.write_bytes` (0o666 &
    umask 0o002 = `0o664`); longform uses `_write_bytes_exclusive(..., 0o644)` (`0o644`); both
    create only `sources/<issue>/publication` and `.../v2` (mkdir parents, `0o775` under umask
    `0o002`) and write only `reader-surface-input-v2.json` before returning on the surface-only
    path. Modes were also re-tested with stdlib under umask `0o002` in `/tmp/opencode`.
  - dependencies/env: `/usr/bin/python3` is 3.14.4; planned env (`PYTHONUSERBASE=/home/eariver/.local`,
    scrubbed PATH/HOME/TMPDIR/LANG/LC_ALL, `PYTHONDONTWRITEBYTECODE=1`, Git guards) exposes
    installed `jsonschema 4.23.0` and `pypdf 6.16.2`; no product import needed for the check.
  - supervision structure, markers, and W34→SP transition generally follow §6: exclusive marker
    before W34 baseline preflight; SP marker/preflight only after W34 exit 0 + full W34 post
    verification; SP baseline compared to exact W34 post including nodes/inventory/SHA; route
    delta uses full pre/post file map, nodes/nlink/mode/dir checks, state/input/782-source and
    `.git` inventory checks; failures write run evidence and preserve partial state without
    cleanup/retry.

## Actionable findings

### F1 — `cmd_execute` does not verify the pinned baseline inventory files before trusting them

`notes/rephase-1-reader-repair-20261223/real-prep-v3/code/real_prep_v3.py:1164-1168` loads
`bw`/`bg` from `plan["baseline_worktree_inventory"]["rel"]` and
`plan["baseline_git_inventory"]["rel"]` and immediately derives `state_pins`/`input_map` and
passes `bw`/`bg` to preflight. It never checks that those files' bytes/sizes/hashes equal
`plan["baseline_*"]["sha256"]`/`bytes`, nor that their internal `inventory_sha256`/entry counts match.
`cmd_data_preflight` does enforce the file pins (`real_prep_v3.py:1015-1023`), and the
independent confirmation JSON itself pins:
`baseline_worktree_inventory_sha256 = 5b1ef7a20d22e699ec9384d5194136cf36e1cbd7adc17b2f4040891056ef41fa`,
`baseline_git_inventory_sha256 = cbeca4222b623ff1c6921c77af60a6cedc161b8777868c35e3f1d19ab1c15d04`.
At execute time, modifying either inventory JSON (or accepting a stale/corrupted file) would
not be detected; the confirmed baseline binding is not enforced. Nothing outside the copy
(`check_baseline_work`/`verify_git_readonly` still pin source782/retained/inputs/.git anchors)
protects the full `bw`/`bg` content or its directory/`.git` extra-file coverage.

**Required fix:** in `cmd_execute` (before `state_pins`/`input_map` construction), verify both
inventory files exist as regular non-symlink files with exact `bytes` and `sha256` from
`plan["baseline_*"]`, and verify each parsed inventory's internal `inventory_sha256` equals
`jdigest(files)` and its `count`/`entries`/`bytes` fields consistent. Refuse fail-closed before
marker/child on any mismatch, and include the check outcome in run evidence. (Simple to mirror
the existing `cmd_data_preflight` checks.)

### F2 — execute path ignores freshly inspected entrypoints and never compares them to the plan

`verify_operational_baseline` (called for W34 at `real_prep_v3.py:1187`) calls
`inspect_entrypoints(cp, pins)` and returns `{"entrypoints": ep, ...}` (line 1000), but
`cmd_execute` only reads `summ34["derived_totals"]` (line 1188) and stores a reduced preflight
summary (line 1190); `summ34["entrypoints"]` is discarded. `verify_plan_commands` (line 1166),
which validates the planned argv/modes/env/flags, is called against
`plan["entrypoints_verified_from_source"]`, i.e. the plan's stored inspection, not the freshly
inspected result. `cmd_data_preflight` does enforce this equality at
`real_prep_v3.py:1035-1036`; execute does not. Thus at execution time the plan's stored
entrypoint metadata is never checked against the actual frozen scripts (even though the scripts
themselves are separately pinned by expected782).

**Required fix:** in `cmd_execute`, after W34 preflight, assert
`summ34["entrypoints"] == plan["entrypoints_verified_from_source"]` (or at minimum compare
flags/store_true/canonical_output/markers/modes) and record it; alternatively pass actual
`summ34["entrypoints"]` into `verify_plan_commands` and reject mismatches. This closes the
same gate `cmd_data_preflight` already applies.

### F3 — timeout supervision can leave owned process-group descendants alive; `killpg` race is unhandled

`run_supervised` (`real_prep_v3.py:1088-1098`) sends `SIGTERM` to the owned `pgid`, waits up to
`grace_sec` only while `proc.poll() is None`, then sends `SIGKILL` **only if the main process
itself is still alive**. If the main Python process exits promptly on `SIGTERM` (normal default
handler) while any descendant in the process group ignored/delayed `SIGTERM` (e.g. a `git`
subprocess), the grace loop exits and no `SIGKILL` is sent to the remaining members; the
runner then reaps only the main process and continues. This does not meet the stated
"owned process group … 5 s TERM grace then KILL/wait" guarantee for the group. In addition,
`os.killpg(pgid, SIGTERM/SIGKILL)` is not wrapped for the benign `ProcessLookupError` race
where the group disappears between poll and signal, which would turn a normal timeout exit
into an unhandled failure.

**Required fix:** after the grace interval, check whether anything remains in the owned group
(e.g. `os.killpg(pgid, 0)` treating `ProcessLookupError` as gone; catch it on the TERM/KILL
calls too), send `SIGKILL` to the group if any member remains even when `proc.poll()` is not
None, then wait/reap the main process and record `kill_sent`/group-gone state. Optionally also
verify the group is gone on a normal child exit before declaring success, and preserve the
failure record if group cleanup/check itself fails.

### F4 — `run_dir` is not checked to be outside the operational copy before markers can be written

`cmd_execute` accepts any non-existing `--run-dir` whose basename starts with `run-`
(`real_prep_v3.py:1159-1161`), writes the W34 marker at `run_dir/raw-marker-W34.json`
(lines 1183-1184) and the SP marker at `run_dir/raw-marker-SP.json` (lines 1205-1206) before
W34 baseline preflight. If the caller supplies a path inside the operational copy (or its
`.git`), the marker write itself mutates the preserved baseline before preflight, contrary to
the plan's `markers.created_in_run_dir_not_copy: true` invariant, and the failed preflight
then leaves that marker in the copy. Fix by refusing any `run_dir` (and scratch) resolved inside
the operational copy or source copy before creating/marking anything (and recording the refusal
in a safe location outside the copy).

## Other checks with no findings

- Actual script flags, stdout contract, output path/name, hash domain, modes and exact one-file/
  two-directory deltas were verified against source and the planned copy.
- `W34→SP` ordering, exact W34 post handoff to SP baseline, failure preservation/no-retry/no-cleanup
  and pypdf/jsonschema/userbase visibility were verified as correct aside from F1–F4.

Because F1–F4 are actionable execution-gate/evidence defects, this review is **not clean** and
does **not** provide `real-prep-v3/independent-confirmation.json`.
