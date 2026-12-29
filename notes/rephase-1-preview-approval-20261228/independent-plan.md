# Independent check — Publication Preview r1 approval preparation

Verdict: **BLOCKED — one actionable preparation defect; no runtime mutation was attempted.**
All semantic, identity, consent, write-shape, timestamp, API-return, chaining, deadline, marker/helper and no-replay checks match the retained source; execution as currently written fails safely before any write.

## Actionable blocker (1)

- `supervisor.py:424-435` assumes the parent of `run_dir` exists. `plan.json:170` sets
  `run_dir_rel = "notes/rephase-1-preview-approval-20261228/execution/run-approval-r1"`, but
  `notes/rephase-1-preview-approval-20261228/execution` is absent now (verified with `os.path.isdir`/`lexists`).
  `run_preflight` does not check the parent, then `os.mkdir(run_dir, 0o775)` raises `FileNotFoundError`
  before `scratch`/evidence/memo/API; no candidate-work or DB write occurs, but the run cannot start.
  Remedy: either pre-create `notes/rephase-1-preview-approval-20261228/execution` (mode 0775) while
  leaving `run-approval-r1` absent, or minimal supervisor correction to `os.makedirs(run_dir, exist_ok=False)`
  with updated preparation/plan pins. Do not execute before one of these is done.

## Confirmed against actual retained candidate-work

1. **Target/pending identity**
   - Only `.rephase-1-editorial-runtime/preview-retention-20261227T193224Z/candidate-work`; HEAD raw `a7ed649f1e2cfdc947ebc74d87036a72239d2e0b\n`; parent `acde3d9f874bfe7e38babbbf38279c9b3049dcb8`; tree `dca843ff88923b095e12048fa1a250168dc5acec`; loose commit/tree parsed with sha1 checks, commit body SHA256 `7bacfb25…`, message SHA256 `e0af3310…`, tree raw 543 B.
   - Both local and `origin/` tracking Profile heads and both bare origin heads equal `a7ed649f…`; no `packed-refs`; original source HEAD remains `acde3d9f…`; bare HEAD symbolic `ref: refs/heads/retained-source/deaa\n`; copy base entries exactly `["candidate-work"]`; no alternates/commondir/sharedindex; preflight isolation/inode overlap checks match.
   - Full inventories independently recomputed and match `preflight-observation.json`: copy worktree 12,412 files / 283 dirs / 353,280,593 B content `81d30fb7…`, copy `.git` 4,053 files / 87,584,048 B `39d3dd02…`, copy index `74a94a02…`; source worktree/git and bare also match their pinned digests; no drift since preflight observation.
   - Both States pending exactly as pinned (SP `8bde1d6a…`, W34 `ed778272…`), lifecycle `RELEASE_CANDIDATE`, next `PUBLICATION_PREVIEW`, terminal `HUMAN_GATE_REACHED`, `human_gates` architecture approved / preview pending, preview provenance null, machine preview/freeze/release pending, review-index hashes `03d06ca1…` (SP) / `c33cd6a2…` (W34) with one `ARCHITECTURE_REVIEW` r1 APPROVED row and next publication revision 1. Candidate/PDF pins (`040d75a3…`/`347e0dd1…`, 65 pp; `24dd3b1a…`/`ac61e780…`, 15 pp), profiles, and both manuscripts match. Guard, all three per-route outputs, memo destination, run dir and scratch are absent. No later decisions.
   - Reviewed commit loose tree blobs for both States, candidates, PDFs, review indexes, architecture records/approvals, profiles and manuscripts byte-equal the current worktree, so `_review_commit`'s literal byte/reachability checks will pass (`origin/<work_branch>` refs exist at the same commit). No Git command was run by the reviewer.

2. **Consent binding**
   - `human-decision.md` contains the exact quote 「十分な出来です。どちらも承認します。」, reviewed commit `a7ed649f…`, revision 1, both issues, and candidate/PDF SHA table equal to actual bytes and Preview README/manifest (`f24539d6…`, `8a1f2e96…`, `aae8bda0…`, `2bf656a0…`). Display PDFs/snapshots equal candidate-work/source-original/manifest pins. No timestamp exists in the transport; actual UTC recording per call is required.

3. **Expected writes, API returns and post-check shape**
   - `survey_human_gate_v2.record_publication_preview_approval` actual signature matches expected; downstream `_state_context` → `_dm022_require_ready` → `_validate_gate_pending` → `_load_review_index`/`_next_revision` → `_reviewed_artifacts`/`_review_commit` → `agent.approve_publication_preview` (prepublish/build/validate/State write) → `_snapshot_approval` → `_write_review_record` matches source order.
   - Exactly 5 candidate-work paths per route + exclusive memo: new approval JSON, new snapshot (byte-equal), new record JSON, modified review index (append exact PUBLICATION_PREVIEW r1 APPROVED record authority, preserving architecture row), modified State (only `human_gates.publication_preview=approved`, `human_gate_provenance.publication_preview` and `checkpoint_provenance.publication_preview` = canonical approval authority, `machine_checkpoints.publication_preview=passed`, `next_action=stage:freeze`, `terminal_reason=null`; history, lifecycle, architecture and all other keys unchanged). No deletions, no DB/ref/index change, no guard, no PDF/TeX preview replay/rebuild.
   - Post checks in `data_preflight.py` predict the actual writer shapes: schemas/keys for approval/record/index/State, snapshot byte equality, `reviewed_state` = pre-State SHA, artifacts order candidate then pdf, `reviewed_at` both files equal captured UTC seconds (`core.iso_utc` truncation matches adapter), record `approval` = snapshot authority, index appended row path/SHA, State allowed-key delta exact, modes 0o664/nlink 1, `reviewed_repository_commit_sha` override, record/index State return paths and returned State equals disk. State validation (`validate_agent_state` and `validate_preview_approval`) is satisfied by this shape; later `_dm022_require_ready` calls after the State write still pass because the PREARCH triplet/retained completion is unchanged (no seven-slot overlap).
   - State `RELEASE_CANDIDATE` history is intentionally unchanged by a Human Gate approval; the pending→approved gate transition is in State fields/index/gate files, not a lifecycle history transition.

4. **SP→W34 chaining / scope / control**
   - Serial memo→SP→W34; both pending checked before SP; SP post checks W34 still pending and exact tree; W34 pre checks its pending; after W34 re-verifies SP post; final all-delta checks memo+10 exact and source/bare/display/key/authority unchanged. Failure stops without retry/cleanup and preserves partial files; no preview replay/commit/push/network/Production.
   - Constraints match plan: nice +10, RLIMIT_AS 4 GiB, umask 002, isolated HOME/TMPDIR/XDG, offline Git env, fresh DATA→marker→REAL, exclusive owned-group child with monotonic deadlines 1,200 s SP / 2,400 s W34, TERM→5 s grace→KILL/reap/group-gone checks. Helper source `3ec11f40…` and all 10 pinned v5 blocks verified; old runner functions absent; marker pinned before REAL; no preview replay.
   - Deadlines retain ample headroom vs pinned pending timings (SP 32.385 s, W34 175.812 s). Non-blocking estimate nuance: actual approval path performs 9 `_dm022_require_ready` calls (not 8) because `build_preview_approval` has no threaded `state_path` and executes both derive/ready checks, plus hg/agent/write-record calls; with 3 State validations this is 27 nested full adopted-graph checks (not 25), still far below 1,200/2,400 s deadlines. This does not change safety; no mid-write timeout is predicted.

Only read-only stdlib Python (`python3 -B`, `ulimit -v 4 GiB`, `nice -n 10` for inventory work), file reads and direct `.git` object parsing were used; no Git command, project/runner import/execution, network or subagent was used. Writes were limited to this approval packet (`independent-plan.md`, `independent-confirmation.json`).
