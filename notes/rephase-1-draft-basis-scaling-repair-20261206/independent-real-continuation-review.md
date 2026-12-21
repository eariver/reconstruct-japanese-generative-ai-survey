# Independent real-continuation setup/plan review — exact W34 real retry (no writer yet)

Role: author-independent setup/plan reviewer, not implementer/runner.
Scope: root `astra-repair-resolution.md` FULL §§9–10, frozen `source-epoch-20261213T170522Z/expected777-manifest.json`
(195378B, `873b84aa…`), NEW real `draft-basis-scaling-real-20261213T172251Z/candidate-work`
(execution `4daf304f…`, parent `004269…`, tree `8166e6ca…`), repair packet
`drafting-synthesis-20261206/drafting-exec-W34-real-20261213T172251Z/`
(`parent_drafting_w34.py` 35330B `55b0325a…`, `plan-W34-draft-real-v3.json` 10220B
`d9124ed8…`, SAME actual parent DATA `03` exit 0; `01/02` failed preserved),
`real-setup-evidence.json`, DATA `03` raw (`summary.json`, `pre-inventory.json` 12314,
`mode.txt`, `exclusive-marker.txt`, per-check `pre-*-exit/stdout/stderr`).
Method: read-only (`read` + `grep` + stdlib `hashlib/pathlib/stat/os` worktree bytes,
read-only `git --git-dir/--work-tree` on independent dirs only with
`GIT_CONFIG_NOSYSTEM=1/GLOBAL=/dev/null/OPTIONAL_LOCKS=0/NO_LAZY_FETCH=1`,
`workdir /tmp/opencode`). No project imports/writer/validator/tests,
no Git writes, no source/State/ref/config/network, no reconstruct
`status/HEAD/log` read (quarantined per §10, never repeated/used as authority),
no subagents. Line cites are packet/live copies (= pins).

## Verdict

**GO_FOR_EXACT_W34_REAL_RETRY — setup + V3 plan + SAME-parent DATA preflight accept exactly one real W34 writer.**

No writer has run. `raw-drafting-W34-real` is absent as required before dispatch.
Post-failure partial preservation, 1200s owned-PG/nested-inherit/no-child/exclusive-marker
rules, 13-write allowance (W34 state unchanged, SP 21 protected), and parsed
return semantics are plan-enforced and DATA-proved for preconditions. Functional
regression/CURRENT gaps are parallel-verifier scope and are NOT claimed resolved
here. Normal real run remains limited to root dispatch after this GO. No Human
reapproval, no whole-source re-cert beyond the frozen 777 + available-material
checks actually performed.

## 1. Source epoch / execution identities (distinct, no conflation)

- Execution: HEAD `4daf304f6e5f9682b4cb1724c3be313bc3202336`,
  parent `004269fbf09510942c0c510ed467c3af1b6651d8`,
  tree `8166e6ca9ea638302a6a4b3b657fefa2429ccd73`,
  tree_total 12357, distinct 4158, worktree files 12314, pre_expected 12314,
  post_expected 12327 (+13 W34 only). Verified live:
  `rev-parse HEAD/HEAD~1/HEAD^{tree}/HEAD~1^{tree}` = 4daf/004269/8166/0b45,
  `ls-tree -r HEAD --name-only | wc -l` = 12357.
- Code source retention is `deaa75b0e10189334eb30583b5fcc3878ff3b701` (old776
  `author_head` via manifest `source_identity`), NOT execution HEAD/parent/tree.
  Parent script enforces: `snapshot.head != source_retention_head`,
  `snapshot.parent != source_retention_head`, `source_retention_head == old manifest
  author_head`, `new777.old776_manifest_sha256 == old manifest sha`
  (`parent_drafting_w34.py:75-103`). Wrong bare-4daf compare refused by design.
- Approval refs stay at `004269` (NEW + bare `weekly/2026-W34-v2-work`,
  `special/efficient-llm-2026-work`, origin tracking at 004269; bare
  `retained-source/deaa`, `codex/rephase-candidate-recovery b40de60` preserved).
  Reviewed `2454e54e…` is ancestor of `004269` (live `merge-base --is-ancestor` true).
  Old bare has 004269, missing 4daf (`cat-file -t 4daf` fatal — expected:
  current tree is candidate-only). Execution HEAD is deliberately distinct from
  approval ref; do NOT require `execution HEAD == approval ref`.
- Old776 manifest `2d340788…` (188236B) + new777 `873b84aa…` (195378B, intended 777)
  pinned in plan (`old_source_manifest*`, `source_manifest*`). New777 links old via
  `old776_manifest_sha256` (mechanical, no hand pin).

## 2. Frozen 777 vs new-copy worktree (ALL 777, S_IMODE, no weak prefix)

Independent full check (stdlib only, all 777 entries, not sample):
every `expected777.files[rel]` present as regular file, `stat.S_IMODE == manifest
physical_mode` (covers 100644/0o664 and 100755/0o775, e.g.
`survey_core_execution_bridge_v2.py` 100755/0o775 — earlier 0o664-only comparison
was reviewer error, corrected here), `len == bytes` and `sha256 == manifest`.
Result: **777 checked, 0 bad**. Modes use `S_IMODE`, not string prefix.

Changed-code pins match frozen manifest and live worktree (independent bytes):
runner 67092 `d2314ebb…`, base 63926 `48aec3dd…`, v2 23733 `73f85ef4…`,
stage 113110 `cd0fa5c8…`, test 88458 `ffcd74…`, agent wrapper 995B
`9f889b97…` (27 lines). Pipeline R2 prose input unchanged:
W34 R2 40708 `41c1dd94…` (`w34-draft-input-r2.json` == proposal `w34-draft-input-proposal-r2.json`),
SP R3 48299 `4ffea597…`; no new quality finding (prose bytes identical, not re-judged).

## 3. Available committed material: tree −45 +2 inputs, SP14 excluded only from new copy

- NEW index `ls-files | wc -l` = 12357, `ls-files -v | grep -c ^S` = 45 skip-worktree,
  sparse-checkout cone lists 8 top dirs; worktree physical (excluding `.git`,
  `find -type f`) = 12314 = 12357 −45 +2, `find -type l` = 0 symlinks.
  45 skipped paths are `sources/2026-W34/…` (44) + `surveys/weekly/2026-W34/jgaisurvey.sty`
  (1), matching `gitonly e97f2b83…` (12008B inventory). No wrong 45 hydration:
  `new_present45 = 0` (setup), worktree has no draft outputs to hydrate into.
- The 2 untracked files are exactly the reviewed inputs copied separately:
  `sources/2026-W34/execution/drafting-synthesis-w34-r2-20261206/w34-draft-input-r2.json`
  + `sources/SP-efficient-llm-2026/execution/drafting-synthesis-sp-r3-20261206/sp-draft-input-r3.json`
  (`status --untracked-files=all | grep ^??` shows only these 2).
  No source rollback: original/author/bare byte-exact; exclusion applies ONLY to NEW copy.
- Original SP14 (14 files, 2940925B per `sp-partial-prefix-manifest-20261206.json`
  + setup `present_14_count 14 / present_14_total_bytes 2940925 /
  states_draft_pending_null_no_checkpoint`) preserved in old runtime/bare;
  `committed_has_no_prefix` true (14 never committed in 004269/4daf),
  `new_present14 = 0` (new copy has no `sources/*/draft` dirs at all).
  No State rollback (both States remain `ARCHITECTURE_ESTABLISHED`,
  `draft: pending`, `next: stage:drafting-synthesis`, W34 5084 `e3fe80…`,
  SP 5227 `12f404…`, verified live bytes).
- Genuine authority retained: 2 States + 8 Gate outputs (W34 4 + SP 4, all `sha256`
  verified live, e.g. W34 `architecture-approval.json` 674 `55b39bc1…`) + memo
  `review-data-retained/human-decisions/architecture-approval-20261205.md` +
  source/approval ref bindings + 14 old arch products (per setup `present_14`).
  All 34 Draft slots absent: 13 W34 (`*_present 0/13`, no `sources/2026-W34/draft`
  dir) + 21 SP (`sources/SP-efficient-llm-2026/draft` absent).

## 4. Git object separation (full sets, no hardlinks/alternates/commondir)

- NEW vs OLD-author `.git/objects`: `find -type f | wc -l` = 3842 / 3842;
  full `(st_dev,st_ino)` sets via `os.lstat` over ALL object files:
  **0 shared inodes**, 0 `st_nlink>1` in either store. Not a 1000-sample claim.
- No `objects/info/alternates`, no `commondir` in either DB; `info/` holds only
  `exclude` + `sparse-checkout`; no symlinks in new worktree (0).
  Remotes: NEW `remote.origin.url` = saved real review bare (read-only tracking,
  no push); no `commondir`/alternates/object sharing with old DB.
- Current-tree `4daf` absent in old bare is expected (old bare predates source epoch;
  §10). Verified approved `004269` tree in BOTH new candidate and old bare
  (`ls-tree` 12356/0b45 context per plan `approval_snapshot`), current `8166`
  tree candidate-only. No ref fabrication/old-bare push/origin change.

## 5. Guards / pins / wrapper / prose (read, not executed)

- V3 plan pins guard `content_guard.py` 19030B `141f0093…`; parent checks
  `sha256 + bytes` BEFORE `sys.path` import (`parent:24-33`), then uses proved
  `run_supervised` only. No project imports in parent.
- Interactive runner 67092 `d2314ebb…` (1167 lines) + agent wrapper 995B
  `9f889b97…` (27 lines, `current_stage_basis_override + runpy interactive`,
  no bare legacy dispatcher) match plan `entry_behavior_source_only`;
  worktree bytes verified live (§2). No new quality finding on R2 prose.
- `child_argv_shape` is agent-first unchanged
  (`python3 -m scripts.run_drafting_synthesis_v2_agent --repo-root <ABS>
  --state sources/2026-W34/production-state.json
  --input sources/2026-W34/execution/drafting-synthesis-w34-r2-20261206/w34-draft-input-r2.json`).

## 6. SAME-parent preflight DATA/REAL, 13-write allowance, deadline/marker/preservation

- SAME parent (`parent_drafting_w34.py` 35330B `55b0325a…`) serves DATA and REAL via
  `same parent_preflight function` + `--data-preflight` switch; no divergent gates.
  DATA `03` (`data-preflight-W34-real-03/`): `mode.txt` =
  `DATA-PREFLIGHT-SAME-PREFLIGHT-NO-CHILD`, `summary.json` =
  `DATA-PREFLIGHT / head 4daf / physical 12314 / input_ok / outputs_absent /
  states_approved / source_retention_ok / real_raw_absent`, `exit 0`.
  Covers complete code/state/ref identity categories (HEAD, tree, cat-file,
  reviewed-ancestor/type, candidate/approval ls-tree, bare refs/config/track,
  `009a-bare-has-4daf-check` correctly records bare-missing-4daf, not a wrong
  bare-4daf compare). `01/02` failed preserved (`failure.txt` /
  `data-preflight-W34-real-02/failure.txt` + `v1/v2` parents/plans), never reused
  as authority; original setup-worker reconstruct `status/HEAD/log` + local
  preflight-retry deviations are quarantined per §10 (this review ran no
  reconstruct Git and cites them only as preserved failures).
- 13-write allowance is exactly `allowed_new_outputs` (5 package/result pairs +
  synthesis pair + archive = 13, `allowed_new_outputs_count 13`); W34 State file
  itself is not in the write set (state unchanged), SP 21 protected
  (`seen before +13`, post_expected 12327 = 12314 +13; SP draft absent).
  Return semantics are parsed source-writer outputs (runner text / `validate_draft_result` /
  archived parsed content per plan `interactive_runner.summary`), not operator PASS.
- Deadline 1200s with proper owned PG (`pre-*-pgid/new-session`), nested inherit,
  per-check `*-deadline-sec/timeout` + `UTC-start/end/wall-sec`, no child yet in
  DATA mode (`NO-CHILD`), exclusive marker `data-preflight-W34-real-03/exclusive-marker.txt`
  (`parent-drafting-W34-real DATA pid=…`), `real_raw_root` MUST_BE_ABSENT
  (verified absent: no `raw-drafting-W34-real` dir). Post-failure partial preservation,
  no retries (failed `01/02` + `v1/v2` kept intact).

## 7. Scope qualification (what this GO does not claim)

- Functional regression / CURRENT gaps are parallel-verifier scope; this GO covers
  setup + V3 plan + SAME-parent DATA preflight only and claims none of that resolved.
- No Human reapproval (genuine approved 004269 + reviewed 2454 reused, execution 4daf
  distinct by design); no fake whole-source cert beyond ALL-777 + available-material
  checks above (other committed bytes covered by tree counts + pre-inventory 12314,
  not per-file rehash here — full applied-proof comparison is the later delivery step).
- Source packaging final independent preview is separate (per §10: complete source
  delivery 146paths58M88A/777 + patch/manifest + applied proof require independent
  final confirmation; mistyped base-tree value and first-pathing failures stay distinct).
- Real run limited to single exact W34 writer on root dispatch (1200s owned
  TERM5/KILL/reap, adequate outer buffer); SP writer, PDF/reader, R4, Production,
  ordinary Commit/Push remain ungranted here.

(End of review)
