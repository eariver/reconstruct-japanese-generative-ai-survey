# Independent corrected-implementation review — bounded Draft basis + invocation-local reuse

Role: author-independent code/test reviewer, not implementer/test runner.
Scope: root `astra-repair-resolution.md` FULL §5, `corrected-implementation-evidence-20261213T120800Z/`
(README, INTERFACE-GAP, file-pins, diffs, full test copies, test-raw, failed subsets,
mechanical-hashes), actual 3 runtime + test in author copy
`.rephase-1-editorial-runtime/draft-basis-scaling-implementation-20261213T065500Z/candidate-work`,
`initial-implementation-snapshot-20261213T113441Z/` preservation, prior
`independent-implementation-review.md` + machine CHANGES_REQUIRED (preserved, not overwritten).
Method: read-only (`read` + `grep`, no project imports, no runtime/test exec,
no source/State/Git writes, no network/subagents/reconstructGit). All line cites are
corrected-evidence copies (= live candidate-work per `file-pins.json` match, spot-grep confirmed).

## Verdict

**CHANGES_REQUIRED (narrowed) — private owned PREARCH functional path now proven, freeze still blocked.**

- Private functional correctness: **SCOPED_PASS**. Genuine small HIGH PREARCH fixtures
  through normal Selection/Architecture + explicit `SYNTHETIC_FIXTURE_*` approval,
  owned `_build/_run/_derive/_build_synthesis` both profiles, original validators
  active, `==[]` positives, owned-vs-public byte equivalence. Old mock/weak-oracle
  blocks are fixed.
- Freeze: **BLOCKED** by remaining safety/consolidation/test-completeness + public
  caller propagation gaps below. No `BOUNDED_COMPLETE`, no source epoch/CURRENT/
  DIRECT409, no real W34/SP. Root will close public caller gaps separately; no generic
  pre-code cycle requested here.

## 1. Identity / preservation / 13 scope (no new Git exec)

- Author copy unchanged HEAD `004269fbf09510942c0c510ed467c3af1b6651d8`,
  parent `2454e54e82d438d1398c863bfd9dd6e7bccd134a`, tree `0b45d1fd10ef80b158546e0cd0b1c3b54ed9e7fc`
  (`source-copy-identity.txt` corrected evidence = initial snapshot).
- Corrected pins (`file-pins.json`, `mechanical-hashes.json` matched):
  `run_drafting_synthesis_v2_interactive.py` 55085B `6e56b67ec9e4e2ec4b502c7b20213bcfd5cb0cda2105b3d4da7e7fc24251c9aa`,
  `survey_drafting_v2.py` 23383B `a1b3ef511803342415b48d06c3de9512b6900e849b33dec56b443bc5d088887e`,
  `survey_drafting_v2_base.py` 63919B `ad02100c8cf0815e2d695f36c412852f8088f859ec6ba0e0347f5a95c446e0a3`,
  `tests/test_draft_basis_scaling_repair_v2.py` 62086B `43913266583d17dd1e76a7b92afa4f5d04d4ef12c599d9477a59b1e876bf2ab3`,
  all `100644`. Diffs vs HEAD004269: `runner.diff` 777 lines, `drafting-v2.diff` 146,
  `drafting-base.diff` 281. No new module/schema/family; no `004269` string in changed scripts.
- Initial 4 files + diffs + 10-test raw + prior CHANGES_REQUIRED review preserved byte-exact in
  `initial-implementation-snapshot-20261213T113441Z/` (+ `mechanical-hashes.json`, `SNAPSHOT-README.md`).
  Failed attempts preserved as `failed-subset1-6.txt` (e.g. subset1 shows pre-R4-fix
  `canonical accepted Evidence authority is missing` on owned synthesis — the exact gap
  corrected by explicit R4 refs).
- Corrected run: `TMPDIR=/tmp/opencode PYTHONDONTWRITEBYTECODE=1 python3 -m unittest
  tests.test_draft_basis_scaling_repair_v2 -v`, cwd author candidate-work,
  UTC 2026-12-13T12:03:56.685024Z→12:08:42.394058Z, wall 285.700s (unittest 285.263s),
  exit 0, 13/13. Count only actually executed methods/version scopes; no full-raw count transfer.
- 13 actual names (stderr + test-raw, no summary substitution):
  `test_historical_pure_live_ordinary_defaults`,
  `test_input_path_compat_and_state_containment`,
  `test_late_drift_via_owned_phase`,
  `test_output_alias_ancestor_no_overwrite`,
  `test_owned_derive_vs_public_byte_equality`,
  `test_owned_interactive_writer_thematic`,
  `test_owned_interactive_writer_weekly`,
  `test_owned_phase_capture_and_build_once`,
  `test_phase_expiry_and_no_reuse_via_real_owner`,
  `test_pin_file_drift_and_head_real_git`,
  `test_pure_content_direct_and_negatives`,
  `test_pure_content_fix_derived_both_profiles`,
  `test_shared_pure_helpers_direct_and_cross`.

## 2. Fixed since initial CHANGES_REQUIRED (verified in corrected copies)

- Mock removed: no `mock.patch` in corrected test (grep 0 hits; only comments
  `No monkeypatch of Discovery authority`, `Genuine Discovery acceptance (no mock)`).
  `_real_discovery_acceptance:67-123` builds real X manifest (`build_manifest`/`record_result`)
  + `discovery_mod.build_acceptance` + `validate_acceptance:122` on 2+2 small chains.
  DERIVED (`_genuine_derived_chain:154-274`, asserts `DERIVED_EXPANSION:196`) and
  DIRECT (`_genuine_direct_chain:276-392`, asserts `DIRECT:313`, `root_path==derived_path:681`).
- Genuine HIGH PREARCH + Selection/Architecture + synthetic approval:
  `_prearch_approved_chain:542-567` reuses `test_prior_artifact_reader_repair_v2`
  `_adopted_prearch_with_outputs` + `_public_validate_selection` + `_advance_selection` +
  `_public_validate_and_advance_architecture`, asserts `ARCHITECTURE_ESTABLISHED:556` +
  `validate_agent_state==[]:557,566`, then `approve_architecture` with
  `SYNTHETIC_FIXTURE_REVIEWER-draft-basis-scaling` / `SYNTHETIC_FIXTURE_APPROVAL-...-test-data:559-564`
  (labelled test data, never real Human approval). Correct branch, real validators, no fake proofs.
- `==[]` real positives replace `isinstance`:
  `test_owned_interactive_writer_weekly:849-850,855` and `thematic:872,875`
  assert `validate_self_contained==[]`, `validate_draft_result==[]`,
  `validate_synthesis_result==[]` with versioned refs; `test_owned_derive_vs_public:813,819-820`
  asserts result/synthesis `==[]` + owned-vs-public `basis`/`drafts` equality;
  `test_historical:1043` asserts PREARCH `validate_agent_state==[]` (ordinary preparation
  `==[]` was already present). `test_shared:750-751` adds `basis` + `evidence_inputs`
  byte equality vs public `derive_draft_package` (fixes mirror-only oracle).
- Owned phase both profiles exercised via public execution:
  `test_owned_phase_capture_and_build_once:753-777` calls LOW capture + extras
  (`pins>20:766`, expectations/root_records/HEAD:767-769) + `_build_drafting_run_phase:770`
  (`_valid/_phase_active:771`, `upstream`/`validated:773-777`);
  `test_owned_derive_vs_public_byte_equality:779-820` asserts owned-vs-facade
  `basis`/`evidence_inputs`/`package_id` equality (800-802) + versioned-R4 synthesis equality;
  `test_owned_interactive_writer_weekly:830` + `thematic:867` drive
  `_run_owned_interactive_phase` end-to-end (1 pkg fixture) and validate every output
  file + prompt-SHA binding (849-858) with `low.resolve_research_authority==PREARCH:835-836`.
  `_copy_prompts_before_result:532-540` now asserts src exists + copies BEFORE result
  (fixes old copy-after drift); `up_evidence_path:1047-1058` helper is dead code (broad
  `except Exception:1056` swallowing) but unused by tests — remove, do not rely on.
- Narrow catches fixed: `_pin_file:61,73` catches `low.ResearchAuthorityError`
  separately from `(OSError,ValueError):73`; JSON parses narrowed to
  `(UnicodeDecodeError,json.JSONDecodeError,ValueError)` (e.g. `runner.diff:91,99,135,155,166,176,205,230,252,267`).
  `allow_outside` added (`_pin_file:49`, input `allow_outside=True:87` only);
  non-input outside refused (`test_input_path_compat:959-960` expects `escapes|outside not allowed`;
  code `64-68` enforces). `_recheck` ancestor similarly narrowed (`344,356`).
  Completion-ref shape fixed (`_recheck:489-490` requires `path`+`sha256` str, no `str(None)`).
  Frozen cfg/input consumed (`_build:389-396` compares `cfg_frozen_raw`/`input_frozen_raw`
  vs extras pins; `_recheck:469,496` rechecks cfg/input docs). Frozen profile reuse
  (`_derive:519` uses `validated["profile"]`, no bare reload). R4 refs in owned path
  (`_build_synthesis:542,549`, `_run_owned:629`, `build_synthesis_input:1100-1101,1117-1120`
  with `evidence_ref/matrix_ref=None` backward-compat default). Growing set explicit
  (`expected_owned:594,626-627,663-665` + inventory `671-683` + outer `_recheck:667`).
  `str(None)` completion, dead frozen/counter, profile reload, missing R4, outside-skip-all
  prior defects are fixed as far as written.

## 3. Remaining blocking issues before freeze

### C-a. Containment still after open (root §5.1) — BLOCKING safety

`_pin_file:50-61` does `abs_path.read_bytes()` BEFORE `low._require_no_symlink_ancestors:60`.
`_recheck:337-343` same pattern (read then ancestor). Root §5.1 requires repo-bound pins
enforce containment **before opening**. Current is open-then-check (TOCTOU: symlink swap
between read and lstat). `_require_no_symlink_ancestors` itself is lstat-based (correct),
but call order is wrong. Fix: lstat ancestors + `O_NOFOLLOW` open (or `low._safe_read_bytes`
equivalent) before read; do not `read_bytes` then check. Same for evidence cards/views
loaded via `core.sha256_file`/`core.load_json` in shared pure helpers (follow symlinks) —
those are post-pin re-validations, but initial pin must be no-follow. Author README claim
“containment before open for all pins” is false as written.

### C-b. Publication still check-then-ordinary-write, not exclusive O_EXCL (root §5.5) — BLOCKING safety

`_run_owned:606-611,617-623,635-639,651-656,659-662` pattern is
`_require_no_alias_no_overwrite` (`is_symlink() or exists():552-554`) then
`core.write_json` (`parent.mkdir` + `write_bytes`, follows symlinks, truncates).
No `O_CREAT|O_EXCL|O_NOFOLLOW`. Claim “exclusive/no-follow publication” (corrected README §7)
is false. TOCTOU between check and write allows alias/overwrite race. Fix: exclusive
create (`os.open(..., O_CREAT|O_EXCL|O_WRONLY|O_NOFOLLOW)`) + `mkdir` owned parents only +
`_require_owned_ancestry` before fd open + expected-bytes compare after fsync/close;
never claim atomicity from check-then-write. No global CAS required, but per-file
exclusivity is required by selected contract.

### C-c. Double full initial admission still present (root §5.3) — BLOCKING consolidation

`_build:409` `_upstream(repo_abs,state_abs)` (full READY + canonical-path + Matrix/4-ref +
historical/content checks) + `423-425` accepted-state facade `derive_draft_package_from_accepted_state`
for first package (full `validate_agent_state` + checkpoints + four refs + full content
derivation again). Author C9 comment (`366-374,403-408`: “both retained intentionally,
not claimed as single call”) documents but does not consolidate. Root §5.3: calling full
`_upstream` + full facade “is not ‘once’”; split/reuse while retaining every distinct
validation. Current is safe (no missing predicate) but pays 2× full admission per
invocation and contradicts the invocation-local reuse goal. Fix: split `_upstream`
canonical-path/READY vs facade content binding into shared subroutines, or make facade
accept already-resolved `_upstream` bindings (no second `validate_agent_state`/checkpoint/
four-ref/content pass). Wording change alone does not satisfy §5.3.

### C-d. Late-drift via owned phase incomplete — BLOCKING test completeness

`test_late_drift_via_owned_phase:877-907` only mutates input bytes (`888-889` expects
`input bytes changed|bytes changed|drift`) + foreign via fresh non-PREARCH chain
(`899-907`). Missing owned-phase late refusals with positive controls + reached-seam
asserts for: State lifecycle/approval bytes, Raw/R, COPY, E, cfg, current code/HEAD,
guard present, completion slots, owned-output pre-exist/alias, ancestor symlink,
source_root foreign. Required per astra §4 + corrected README §8 (“late/return refusals
for State/approval/Raw/COPY/E/cfg/input/code/HEAD/guard/output/ancestor…”). Current
proves input + foreign-content seams only. Add focused owned-phase mutations reusing
`_prearch_approved_chain` fixtures (small, failure preserved before fixture disposal).

### C-e. Phase-expiry reuse still synthetic — BLOCKING test exactness (narrow)

`test_phase_expiry_and_no_reuse_via_real_owner:909-936` does run owner to success
(`918`) — good — but reuse check uses hand-built `stale={"_valid":True,"_phase_active":False,...}:921`
and synthetic `fake_phase` with swapped `state_path:932-936`, not the actual phase object
invalidated by the successful `_run_owned...` finally (`685-691`). The code finally block
is correct (`_phase_active/_valid=False` on success/failure), but test does not capture
the internal owner phase to prove it. Fix: expose/capture the built phase (or assert via
second `_run_owned...` on same paths refusing `already exists` + explicit invalidated-flag
readback), not manually-False dict alone. Narrow, but required by §5.5 “explicit phase
expiry must be exercised through actual owner exit, not tested only by hand-setting a flag”
— currently half-met.

### C-f. Public caller propagation gaps (returned, not broadened here) — BLOCKING for normal downstream

Per `INTERFACE-GAP.md` (verified against live callers, read-only):

1. `survey_handlers_v2.py:421-431` — PREARCH passes `evidence_ref=_ev_ref` but
   `matrix_ref=None`. New `_historical_raw_authority_hashes:160-172` skips canonical
   `evidence/v2/accepted` tree **only if both refs** supplied; with one ref it still
   requires canonical matrix + accepted_root. On real PREARCH without canonical
   accepted tree this fails (`canonical accepted Evidence authority is missing` — exactly
   `failed-subset1` pre-fix error). Fix (separate dispatch): thread versioned matrix path
   through handoff inputs (currently handler has no matrix input; derive from
   `source_root/candidate-matrix-v2.json` canonical path as `matrix_ref`, or add explicit
   handoff field) + pass both refs. Do NOT weaken to single-ref skip without root review.
   Note: INTERFACE-GAP phrase “versioned matrix same typed record” is imprecise —
   `candidate-matrix-v2.json` is the canonical singleton at `source_root`, not one of the
   4 NamedRefs; `up["matrix"]` in owned phase is that canonical path passed as `matrix_ref`
   to skip the accepted-tree existence gate while still SHA + parsed-equality binding
   (semantics: not caller PASS, still `sha256_file==basis` + `raw==embedded` + card checks).
   Correct the wording in the follow-up; do not treat matrix as versioned R4 record.
2. `survey_stage_validation_v2.py:1676` — `ARCHITECTURE_ESTABLISHED` calls 6-arg
   `build_synthesis_input(repo,profile,arch,review,approval,pairs)` with no refs.
   On PREARCH this validates against canonical fallback, not versioned R4. Fix (separate
   dispatch): add optional `evidence_ref/matrix_ref` at stage caller + checkpoint plumbing
   from State four-refs + matrix path, preserving `None` fallback for LEGACY/standalone.
3. Later readers need **no** R4 change (already valid pure read-only, no extra args):
   `validate_draft_result` (handlers `439`, stage `1683`, renewal `1365/1442`,
   weekly `700/720`, longform `1133/1159`, `run_semantic_publication...:175,181`,
   `finalize_special...:541`) is pure package+prompt binding, no authority tree;
   `build_synthesis_input` 6-arg in `survey_drafting_v2_base:1297-1300` CLI
   `synthesis-input`, `_run_legacy_interactive:724`, renewal/history paths are
   LEGACY/detached-history canonical fallbacks by design. Do not broaden them.

Root will close C-f.1–2 with exact interface/caller deltas + independent review;
no generic pre-code cycle. Private freeze still requires C-a–e.

## 4. Semantics inspected (not caller PASS, history preserved)

- New `build_synthesis_input(..., evidence_ref=None, matrix_ref=None):1093-1102`
  forwards to `validate_self_contained(..., evidence_ref, matrix_ref):1117-1120`.
  `None` preserves public canonical fallback; `Some` enables versioned R4 mode.
  Backward-compatible, no public bypass/verified-dict/global/ContextVar/new schema.
- `_historical_raw_authority_hashes:139-172` — both-refs mode skips only the
  `accepted_root`/`matrix_exists` existence gate; still enforces
  `sha256_file==basis` + `raw==embedded` + `result_set` + per-card FILE sha + parsed
  equality (`174-204`). Single-ref still requires canonical (fail-closed). Not a
  caller PASS; history/public defaults (`164-172` early-return for isolated fixtures
  without either tree) unchanged. Cross-package synthesis wrapper
  (`survey_drafting_v2.py:395-422`) correctly threads refs through
  `_ORIGINAL_VALIDATE_SELF_CONTAINED` via `_run_with_authoritative_raw_hashes`.
  Global patch `_base.validate_self_contained=wrapper:508-509` is load-bearing
  (import-order dependent) — keep import of both `drafting` + `drafting_base` in
  runner/tests; document, do not duplicate algorithm.
- `Source CanonicalMatrix is canonical not PREARCH 4refs`: owned `up["matrix"]` is
  `source_root/candidate-matrix-v2.json` (canonical location, `runner _upstream:134`);
  passing it as `matrix_ref` does not make it versioned — it binds the same canonical
  bytes the Architecture authorized. Correct; fix INTERFACE-GAP wording, not code path.

## 5. To close (focused, no broader audit, no new runtime)

1. C-a: no-follow containment before open for all repo-bound pins (use lstat/`O_NOFOLLOW`
   open helpers; input outside-repo remains the sole `allow_outside` case).
2. C-b: `O_EXCL|O_NOFOLLOW` exclusive publication for package/result/synthesis/archive
   + owned-dir `mkdir` only + expected-bytes verify; drop “exclusive” claim until code does it.
3. C-c: split/reuse `_upstream` vs facade (single union, no two full passes) retaining every
   distinct predicate; update C9 comment to describe split, not “both retained”.
4. C-d: owned-phase late mutations for State/approval/Raw/COPY/E/cfg/code/HEAD/guard/
   completion/output/ancestor with `assertRaisesRegex` reached seams + partial preservation.
5. C-e: expiry via actual owner-invalidated phase object (capture internal phase or
   second-run `already exists` + flag readback), not synthetic dict alone.
6. C-f: separate root dispatch for handler `matrix_ref` + stage optional refs + plumbing;
   correct “versioned matrix” wording; leave pure `validate_draft_result` and
   LEGACY/history 6-arg callers unchanged.

(End of corrected review)
