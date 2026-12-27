# Independent terminal review — 2026-12-26

**Verdict: `TERMINAL_REVIEW_PASS` (bounded terminal review; no blocking fact found).**
Fresh independent terminal reviewer per AGENTS Role contract and
[astra-resolution](astra-resolution.md) §§1–10. This is a read-only terminal
state/inventory/binding/timing review, not a new semantic/editorial/visual
acceptance or a Git-history audit.

## Method and exact limits

- Read-only stdlib filesystem walk/hash/JSON/zlib inspection, serial, `nice -n 10`,
  `RLIMIT_AS` 4 GiB. **No Git commands (including status), no network, no
  subagents, no project imports, no runner/script replay, no runtime edits.**
  Only this file and `independent-terminal-machine.json` were written in this
  packet. No test/build/TeX/PDF execution.
- Git DB identity is filesystem inventory, `.git/HEAD` file content
  (`acde3d9f874bfe7e38babbbf38279c9b3049dcb8`), index bytes and recorded pins;
  refs/reachability/object graph were not queried. No reconstruct readback.
- PDF page counts were corroborated without pypdf import: stdlib
  zlib-decompressed PDF streams contain 15 and 65 `/Type /Page` objects and
  `main.log` records `Output written on main.pdf (15 pages, 380581 bytes)` /
  `(65 pages, 748333 bytes)`; recorded strict-pypdf evidence also says 15/65.
  Exact PDF bytes/log/digest trios match source build and transfer pins.
- No continuous no-drift/crash-atomicity/globalCAS claim; checks are
  point-in-time recomputations matching the recorded hash chain and delta.
- Substantive post-render semantic/visual judgments were not redone; recorded
  reviewer payloads/decisions, exact byte bindings, preserved limitations and
  Gate findings were verified.

## Terminal state and inventory

Active worktree `.rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work`,
tool epoch/HEAD file `acde3d9f874bfe7e38babbbf38279c9b3049dcb8`.

- Independently recomputed terminal inventory: **12,404 files / 283 dirs /
  353,266,743 B**, inventory `963c649a…`, content `74b1d147…`, dirs
  `28bc5bd2…`, nodes `729371bc…`; `.git` **3,909 files / 279 dirs / 84,156,384 B**,
  `1ee96884…` / `e117c2ac…` / `79eedc34…` / `39a57126…`; index 2,658,670 B
  `7ecf6296…`. All exactly equal `advance/run-advance-stage-01/run-evidence.json`
  `final_state_hashes`; current recomputation found zero bad entries.
- Exact chain: transfer post 12,382 / `6983b887…` = initial-build-v2 initial;
  initial-build-v2 final 12,392 / `7b375e03…` (+10 files, +1 dir, 0 changed) =
  post-build-v2 initial; post-build-v2 final 12,400 / `8c10c7c6…` (+8 files,
  0 changed) = advance initial; advance final 12,404 / `963c649a…` (+4 new files,
  +2 changed States, 0 gone, 0 new dirs). Git DB and index unchanged across all
  three runs. Only 24 worktree files have mtime since transfer end, all accounted
  for (10 initial + 8 post + 4 advance new + 2 States); no `scripts/` or
  `config/` files changed.
- Both terminal States are **`VALIDATED_DRAFT`**, `next_action =
  stage:publication-candidate`, `terminal_reason = null`, `exception_gate`
  inactive. `human_gates` remain Architecture **approved** / Publication Preview
  **pending**; approval files bind current Architecture and Preview provenance is
  null. Histories end at `VALIDATED_DRAFT`; no state/checkpoint beyond it.
  `State.implementation.repository_commit_sha` remains historical initialization
  `48082356…`; checkpoint/report implementation binds current tool epoch
  `acde3d9f…` (expected per contract §5).
- Seven named artifacts per route exist with exact hashes/modes from report,
  checkpoint, plan and live files; all stage-report/checkpoint/State/review/Gate
  self-digests recomputed and matched (pins in machine JSON). Manifests bind
  exact Profile/Architecture/approval/source/supporting files and use only
  `coverage-v2/W34.json` (10 rows/5 packages, 2 reader requirements) and
  `coverage-v3/SP.json` (15 rows/9 packages, `FINAL_SYNTHESIS`); `FULFILLED` is
  limited-treatment accountability, not research satisfaction.
- Quality results are real measured packet/runtime copies (hash-equal) with
  `status: PASS`, empty problems/failures and recorded measurement environment
  (`nice 10`, 4 GiB, no project imports/Git/network/runtime writes). W34 preserved
  strict-writer `subject-entity-property-binding.json` is byte-exact unchanged
  (14,700 B `294cd00e…`, mtime 2026-12-26T09:16:33Z before transfer); independent
  verification `bfe30159…` shows 45 bindings/45 detail flags all true and problems
  empty; new W34 identifier/pdf checks match measured stdout/PDF evidence. SP has
  all four new measured results (`empty-wrapper-suppression`, identifier,
  pdf-preflight, subject binding).

## Exact advance and timestamps

- Pre-States preserved raw before each child: SP `6f4324f0…` (5,623 B) and W34
  `9c105141…` (5,467 B), matching `advance/inputs/*-before-state.json` and stage
  reports' `production_state` hashes. Independently reconstructed expected
  checkpoint bytes and post-State bytes exactly matched live bytes: validation
  passed, provenance path/hash set, State `DRAFT_COMPLETE→VALIDATED_DRAFT`,
  history 7→8 with exact preserved prefix and appended row
  (`from DRAFT_COMPLETE`, `to VALIDATED_DRAFT`, `recorded_at` = checkpoint
  `recorded_at`, commit `acde3d9f…`), `next_action` and terminal reason set;
  only the five expected State keys changed.
- SP then W34 serial; W34 pre-State hashes exactly equal SP post-State hashes
  (`weekly_baseline_equals_exact_sp_post = true`).
- Stage reports self-determined by CLI at actual execution: SP `recorded_at`
  `2026-12-26T17:55:57Z` inside child `17:55:56–17:57:17Z` (81 s); W34
  `2026-12-26T18:09:52Z` inside child `18:09:51–18:17:08Z` (437 s). Advance
  checkpoints: SP `18:41:50Z` inside child `18:41:49–18:43:35Z` (106 s); W34
  `18:43:42Z` inside child `18:43:41–18:53:41Z` (600 s). All child windows
  serial, inside supervisor run bounds, `timeout_sec 1200`, `term_grace 5`,
  owned/reaped groups, stderr empty; nice recorded 0→10 and RLIMIT_AS 4 GiB.
- Pre-TeX review/Gate times remain `W34 2026-12-25T18:01:10Z`, `SP
  2026-12-25T18:58:42Z`; Gate recorded_at equals pre-TeX review time. Post-render
  review payloads/records match exactly: `W34 sem 13:34:19Z`, `W34 vis
  14:09:54Z`, `SP sem 13:51:04Z`, `SP vis 14:09:54Z` on 2026-12-26. Transfer
  `11:09:12–11:11:52Z`; initial-build-v2 `13:18:07–13:21:30Z`; post-build-v2
  `17:53:18–18:17:10Z`; advance `18:41:43–18:53:43Z`.
- Note: advance checkpoint file mtime is later than `recorded_at` within the same
  child (CLI writes after validation: SP write 18:42:33Z, W34 18:47:48Z); this is
  CLI action-instant vs write-time, both inside the child window and exact-byte
  verified.

## No bypass / boundary

The advance adapter wrote only the exclusive local review-input JSON (exact
packet bytes, allowed five fields, no caller `status`) and invoked the unmodified
normal CLI `scripts/survey_agent_control_v2 advance-stage` with seven named
artifacts and the local reviews input; no `--recorded-at`, no
`--implementation-sha`, no direct State/checkpoint write. The CLI alone created
canonical `checkpoints/DRAFT_COMPLETE.json` and updated State. Supervisor writes
were confined to packet run evidence/refusals. Both DM022 guards remain absent;
no Candidate, Preview request, new Human decision, Freeze, Release, publication
or post-VALIDATED_DRAFT action occurred.

## Deviations and preserved qualifications

1. **Transfer formatter stop (known deviation, accepted §2):** single transfer
   invocation created all six targets exclusively and verified post-state in
   memory, then its summary formatter raised `KeyError: 'receipt_self_sha256'` at
   `post_inventory` (2026-12-26T11:09:17Z) before success evidence; failure
   evidence is preserved (`transfer-initial-failure.json` 5,066 B `0e4f5c55…`,
   `.md` 152 B `4b049148…`). Final `transfer.json` (40,856 B `377b36de…`) was
   written by read-only finalization without the required clean return; formatter
   source is unavailable and the key-name mismatch cannot be re-executed. No
   retry: current targets' dev/ino/mtime/ctime/mode equal initial-failure values
   and final common fields; six target hashes match source build; post baseline
   equals initial-build-v2 baseline; no transfer loss/drift observed.
2. **Quality worker invalid Git invocation (disclosed §3):** resolution reports
   `git -C .status` despite instructions; no output relied on it. No raw trace of
   that invocation is in this packet; `measure_quality.py` has no git/subprocess
   call and all measured results declare `git_used: false`; not repeated here.
3. **Initial-build v1 not executed:** independent review blocked v1 because the
   preserved W34 strict-writer result lacks `measurement_environment`; v1 files
   preserved without confirmation/run. `initial-build-v2` separated legacy
   validation from six new measured results, got independent confirmation
   (`13:17:00Z`) and ran once; W34 existing subject result untouched.
4. **Post-build v1 not executed:** independent review blocked v1's fixed/backdated
   `2026-12-26T14:20:00Z` stage instant and timestamped report paths; v1 preserved
   without confirmation/run. `post-build-v2` uses operation-specific
   timestamp-free report names and CLI execution UTC bounded by child windows
   (verified above), got independent confirmation (`17:51:37Z`) and ran once.
5. **Coverage review cycles:** v1/v2 findings corrected in packet DATA before
   build; only `coverage-v2/W34.json` and `coverage-v3/SP.json` (three wording
   fixes) used, matching manifests exactly. Active SP `2 SATISFIED + 13
   LIMITATION` and W34 `2 LIMITATION + 1 SATISFIED` remain disclosed.
6. **Open nonblocking editorial observations:** W34 `Unknown` authors (57
   references), date/scope limits, isolated `[19]`, mid-word heading wraps, thin
   community note; SP note-pagination whitespace, citation wraps and research
   limits persist as reviewer/Gate findings (W34 Gate 4 WARNING + 3 INFO, SP 2
   INFO; 0 BLOCKING/0 suppressed). They are accepted limited-scope observations,
   not hidden or resolved.
7. Earlier `initial-build` preparation failures (stdlib allowlist, preflight
   produced-path check) remain preserved in `initial-build/preparation-failures.md`;
   no runtime action occurred in v1.

## Essential next-step caveats

- **Stop at the validated-draft work-unit / Human commit boundary.** Next normal
  action is `stage:publication-candidate`; Publication Preview remains pending;
  Architecture approval remains active/unchanged. No Candidate, Preview request,
  new Human decision, Freeze, Release or publication action is authorized by
  this review.
- Open editorial observations and limited coverage (W34 overall LIMITED; SP 13
  LIMITATION obligations) remain material; do not present VALIDATED_DRAFT or
  `FULFILLED` maps as research closure, full publication readiness or Human
  approval.
- Preserve all packets/runs/reviews/failure evidence and the untouched runtime;
  do not rerun successful transfer/build/post/advance operations or use Git
  operator commands without separate authorization. This terminal review is not
  adoption approval and does not replace the required future independent
  preview/publication checks.

Machine pins: [independent-terminal-machine.json](independent-terminal-machine.json)
(40,266 B). It records terminal inventory, chain hashes, route artifact/self-digest
pins, PDF/quality pins, run pins, deviations, limits and input pins.
