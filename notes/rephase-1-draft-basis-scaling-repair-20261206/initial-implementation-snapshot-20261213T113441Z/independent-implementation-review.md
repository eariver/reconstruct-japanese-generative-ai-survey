# Independent implementation review — bounded Draft basis + invocation-local reuse

Role: author-independent code/test reviewer, not implementer/test runner.
Scope: `notes/rephase-1-draft-basis-scaling-repair-20261206/{README,astra-repair-resolution}.md` FULL,
binding prior `notes/rephase-1-drafting-synthesis-20261206/astra-working-resolution.md` §§15–16
(overrides R2 map), `independent-draft-repair-map-review.md` + machine GO_SCOPED_COMBINED_MAP.
Method: read-only (`read` + `grep` + stdlib file bytes via evidence). No project imports,
no runtime/test exec, no source/State/Git writes, no network/subagents/reconstruct Git,
no new fixtures. All `read` below is candidate-work file content + implementation-evidence raw,
not author claims.

## Verdict

**CHANGES_REQUIRED — BOUNDED_IMPLEMENTATION_NOT_ACCEPTED**

Pure R→E argument fix and shared pure helpers are genuinely useful and correctly
shaped, but the required owned PREARCH phase (`_build_drafting_run_phase` /
`_run_owned_interactive_phase` / `_derive_package_from_phase` /
`_build_synthesis_from_phase` with full READY/approved authority and 13/21 normal
writer path) was never exercised end-to-end. Author admits preparation-path only.
Tests use a monkeypatched Root Discovery authority, weak `isinstance(list)`
oracles, and fake phase-expiry. Code has narrow but load-bearing defects
(broad `except Exception`, dead frozen/pre-count, completion-ref shape,
profile reload vs frozen reuse, missing versioned R4 refs in synthesis
validation, outside-repo ancestor skip). Full implementation acceptance stays
blocked until genuine small HIGH adopt + Selection/Architecture + approved
normal writer both routes with original validators active.

Author claim "all code implemented" is implementation existence, not proof.
No code freeze, no source epoch, no CURRENT/complete DIRECT409, no real W34/SP
continuation on this packet.

## 1. Identity / preservation (as evidenced, no new Git exec)

- Author copy: `.rephase-1-editorial-runtime/draft-basis-scaling-implementation-20261213T065500Z/candidate-work`
- `implementation-evidence/source-copy-identity.txt`: HEAD `004269fbf09510942c0c510ed467c3af1b6651d8`,
  parent `2454e54e82d438d1398c863bfd9dd6e7bccd134a`, tree `0b45d1fd10ef80b158546e0cd0b1c3b54ed9e7fc`.
- `implementation-evidence/file-pins.json` (author-measured, read here verbatim):
  - `scripts/survey_drafting_v2_base.py`: 63810B, `100644`, sha256 `70aa5668286e794120c7d3c25c4e2ec3505b0888905bafbdbc4b6d6c0db`
  - `scripts/survey_drafting_v2.py`: 23103B, `100644`, sha256 `3f7282fe720eb920ec2e1e984d55e0fe704337891c7751ce517f61fc30be7c13`
  - `scripts/run_drafting_synthesis_v2_interactive.py`: 50641B, `100644`, sha256 `575e60e94a195d8da6f1861fd5806c4e42e7a379820f7fdc0d17c062c42a1a9c`
  - `tests/test_draft_basis_scaling_repair_v2.py`: 35873B, `100644`, sha256 `0b54d7337758182fe710412215018d700e189d9828b180ce20baff727d60943a`
- Diffs read: `runner.diff` (715 lines), `drafting-v2.diff` (118 lines), `drafting-base.diff` (262 lines).
- Original runtime dir still present: `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/{candidate-work,operation-retention,review-origin.git}`.
  No source commit in author copy per astra §2 (no new HEAD created in evidence).
- `test-raw.json`: `TMPDIR=/tmp/opencode PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_draft_basis_scaling_repair_v2 -v`,
  cwd author candidate-work, UTC 2026-12-13T07:10:51.947848Z→07:11:03.267849Z, wall 11.32157s (unittest 10.939s), exit 0, 10 tests.
- `test-cwd.txt`: `/home/eariver/git/reconstruct-japanese-generative-ai-survey` (workspace root, tests ran with cwd override to candidate-work per raw).
- No new module/schema/family/config observed in pins/diffs. No `004269`/`2454e54e`/`0b45d1fd` string in changed `scripts/*.py` (grep 0 hits).
- No reconstruct Git/status/log/HEAD executed here.

## 2. What author changed (3 runtime M + 1 test A)

- `survey_drafting_v2_base.py:305-314`: `_load_drafting_basis_content` now passes
  `effective_discovery` (E) to `arch_base.derive_candidate_matrix_content`, retains
  `root_records/root_path=R`. Correct direction for W34 DERIVED R!=E; SP DIRECT R==E unaffected.
- `survey_drafting_v2_base.py:445-573`: extracted shared pure `_build_evidence_inputs_direct`,
  `_build_evidence_inputs_cross`, `_build_package_envelope`; `derive_draft_package` (146-181)
  and `derive_draft_package_from_accepted_state` (749-754) delegate to them. No caller-verified
  dict, no hidden upstream, same matrix_by_id/evidence_by_task/card FILE sha checks.
- `survey_drafting_v2.py:72-80,114-115,307-313,366-380`: direct/cross wrappers delegate to
  same base helpers; cross-package synthesis preserves single final empty-placement rule via
  `_cross_package_reference_ids:43-84` + `_first_placed_package_id:383-387`.
- `run_drafting_synthesis_v2_interactive.py:33-692`: new private owned-phase:
  `_resolve_author_paths:195`, `_pin_file:211`, `_capture_drafting_extras:233`,
  `_recheck_drafting_extras:489`, `_build_drafting_run_phase:514`, `_recheck_drafting_phase:591`,
  `_derive_package_from_phase:626`, `_build_synthesis_from_phase:658`,
  `_require_no_alias_no_overwrite:675`, `_require_owned_ancestry:680`,
  `_run_owned_interactive_phase:695`, `_run_legacy_interactive:794`, `main:847`
  dispatches PREARCH→owned, else LEGACY.
- `tests/test_draft_basis_scaling_repair_v2.py:28-628`: 10 tests (names in §5).

Helper existence/signature spot-check (read-only grep, no import):
`low._require_no_symlink_ancestors/ _capture_selection_read_set/ _recheck_selection_read_set/
_check_completion_slots_fresh/ load_typed_checkpoint_record/ resolve_research_authority/
require_research_operation_ready/ require_no_active_guard`, `core.repository_commit_sha/
DEFAULT_CONFIG/ json_bytes/ write_json/ sha256_file/ load_json/ repo_local_path`,
`screening.read_jsonl/ prepare_package/ accept_results/ resolve_effective_discovery_basis`,
`drafting_base.build_synthesis_input/ validate_draft_result/ validate_self_contained_draft_package/
derive_draft_package_from_accepted_state` all exist with call-compatible arity.
No NONEXISTING helper called. Wrong-signature risk is in §6 narrow call-shape items,
not missing symbols.

## 3. Useful positive (keep, not sufficient for acceptance)

- R→E fix is correct as far as it goes. `test_pure_content_fix_derived_both_profiles`
  exercises `_load_drafting_basis_content` with genuine DERIVED R!=E small fixtures
  (THEMATIC + WEEKLY, 2+2 records) and asserts `matrix`+`evidence` present. This is real
  pure positive for the W34-class bug.
- `test_pure_content_direct_and_negatives` usefully asserts wrong-R refuses
  (`does not match validated Screening`) and E-as-discovery passes. Negative seams fire.
- `test_shared_pure_helpers_direct_and_cross` usefully exercises shared direct/cross
  input builders + envelope on both profiles (len 2, SUPPORTING-only, package_id).
  Tautology risk remains (calls the same helpers it proves) but placement/binding
  checks are real.
- `test_late_drift_and_foreign_refusals`, `test_output_alias_ancestor_no_overwrite`,
  `test_pin_file_drift_and_head` hit intended refusal strings (`basis drift|does not
  match|discovery|changed`, `refusing existing`, `outside draft root`, `bytes changed`).
  These are narrow but genuine guard/pin positives.

Distinguish: the above prove pure content + helper + guard fragments. They do not
prove the owned PREARCH invocation-local reuse path.

## 4. Blocking gap — owned PREARCH 13/21 path never exercised

Author admits (prompt-recorded) real `_build_drafting_run_phase` + PREARCH
approved/READY + owned 13/21 path never exercised end-to-end; only preparation
path (`derive_draft_package` with `implementation_sha=head`) ran.

Confirmed by test code:

- Fixture State from `helper.init_profile` is `ISSUE_INITIALIZED`, not
  `ARCHITECTURE_ESTABLISHED`; lacks `human_gate_provenance.architecture_review`,
  `checkpoint_provenance.{evidence,selection,architecture}`, PREARCH four refs,
  `machine_checkpoints.{evidence,materiality,completeness,selection,architecture}==passed`.
  Hence `_capture_drafting_extras:348-460` (requires PREARCH checkpoint with exactly 4
  artifacts, approval provenance, selection/architecture records) and
  `_build_drafting_run_phase:524-527` (`is_prearch` gate + `_upstream:69-138` requiring
  ARCHITECTURE_ESTABLISHED + approved + READY) cannot pass on these fixtures.
  No test calls them — grep shows zero calls to `_build_drafting_run_phase`,
  `_run_owned_interactive_phase`, `_derive_package_from_phase`,
  `_build_synthesis_from_phase`, `_capture_drafting_extras` (except trivial
  `_pin_file`/`_recheck`/`_resolve_author_paths` unit probes).
- `test_public_multipkg_writer_result_synthesis_archive:453-501` uses public
  preparation `derive_draft_package(..., head)` on both profiles, then
  `helper.valid_result` + `validate_draft_result==[]`. It never touches accepted-state
  facade, `_upstream`, READY, or owned phase. Synthesis check only asserts
  `production_profile_sha256 in sinput.basis` (line 501), not full pair+synthesis+archive
  with original validators on PREARCH.
- `test_historical_pure_live_ordinary_defaults:522-551` reuses preparation path;
  live check is `assertIsInstance(errs, list)` (line 540), not `==[]`.
- Real W34 13 / SP 21 completion under repaired source remains the separate final
  operational condition per root §16. Small-fixture PREARCH writer proof is the
  minimum before code freeze; `real W34 forbidden` is not an excuse — required
  fixtures are small and distinct from real.

Therefore full implementation acceptance is blocked. This alone forces
CHANGES_REQUIRED.

## 5. Oracle weaknesses (exact locations)

All in `tests/test_draft_basis_scaling_repair_v2.py`:

1. ` _patch_root_acceptance:53-69` — `mock.patch.object(discovery, "validate_acceptance",
   side_effect=fake_root_acceptance)` returns fabricated `records=normalized` with
   caller-supplied `discovery_path/sha`. This stubs Root Discovery authority to PASS,
   bypassing real acceptance (parent_refs/research_pass/obligation binding).
   Violates astra §4 "no stubbing authority PASS; original validators active".
   Must be removed; build genuine small acceptance via real `validate_acceptance`
   (or explicit narrow reason why fake is isolated to non-authority shape, which it is not).
2. `test_public_multipkg_writer_result_synthesis_archive:490-493` —
   `serrs = validate_self_contained_draft_package(...); assertIsInstance(serrs, list)`.
   Isolated fixtures without canonical accepted tree return `[]` by frozen-compat
   early return; real drift would also be `list`. Only `isinstance` claimed as
   "live positive". Must assert `==[]` on PREARCH fixtures with canonical/R4 tree,
   or assert exact expected error set.
3. `test_historical_pure_live_ordinary_defaults:539-540` —
   `errs = validate_agent_state(...); assertIsInstance(errs, list)`.
   Fixture State is not ARCHITECTURE_ESTABLISHED; test claims "Live ... passes once"
   while only proving type. Must assert `==[]` on a genuine PREARCH ESTABLISHED State,
   or drop live-PASS claim.
4. `test_shared_pure_helpers_direct_and_cross:435-451` — asserts `len(inputs)==2`,
   `SUPPORTING`, `package_id`, `len==2`. Mirrors implementation helpers; does not
   verify basis SHAs, Matrix/Evidence binding, card bytes, or envelope equality
   vs public defaults on same bytes. Add byte/basis equality vs `derive_draft_package`
   on identical small chain.
5. `test_phase_expiry_and_no_reuse:514-520` — fake dict with manually cleared
   `_phase_active=False`, expects `expired`. Does not prove owner try/finally
   invalidation (`_run_owned_interactive_phase:623-629`, `784-791`). Must drive real
   `_build_drafting_run_phase` (or minimal owned factory) then mutate COPY/input/HEAD
   and assert refusal + `_valid/_phase_active==False` after success/failure.
6. `test_resolve_author_paths_preserves_absolute:503-512` — mirrors `Path.resolve`
   semantics only. Does not prove State containment later or input outside-repo
   SHA/len + ancestor-skip boundary. Needs PREARCH case with outside-repo input
   pinned + State inside enforced by facade.
7. `test_pin_file_drift_and_head:614-627` — uses fake `head="0"*40`, never real
   `repository_commit_sha`. Does not prove HEAD-move refusal on real fixture DB.
   Needs small git fixture with real HEAD + commit advance → `HEAD moved`.
8. Prompt copy drift (`473-483`): `valid_result` computed before `shutil.copy` of
   prompts into fixture root; later `validate_draft_result==[]` passes only because
   sandbox already had identical prompts. Copy is dead but hides prompt-pinning
   intent. Freeze prompts before result construction and assert prompt SHA binding.
9. `shutil.copytree(evidence_acceptance.parent, accepted_dir)` (`145-150`) materializes
   canonical accepted tree only for evidence path; screening/views canonical trees
   rely on sandbox layout. Fine, but self-contained validation scope must be explicit
   per test (which tree present, which fallback allowed).

## 6. Code defects requiring correction (exact lines)

All in `scripts/run_drafting_synthesis_v2_interactive.py` unless noted:

1. Broad `except Exception` (fail-closed type laundering, swallowed programming errors):
   `222-229` (`_pin_file` ancestor), `246`/`254`/`290`/`310`/`321`/`331` (JSON parses),
   `360`/`385`/`407`/`423` (checkpoint/record parses), `499-505` (`_recheck` ancestor),
   `687-692` (`_require_owned_ancestry`). Narrow to `(OSError, ValueError,
   ResearchAuthorityError)` for pin/ancestor paths and `(UnicodeDecodeError,
   json.JSONDecodeError, ValueError)` for JSON parses; preserve `ResearchAuthorityError`
   vs `ValueError` boundary instead of re-wrapping all as `ValueError`.
2. Dead frozen bytes: `_build_drafting_run_phase:522-523` reads `cfg_frozen_raw` /
   `input_frozen_raw` then never compares. Either compare against extras pins or delete.
   Current form is unused-copy drift.
3. Dead growing-output check: `_run_owned_interactive_phase:549-554` computes `pre_count`
   via `source_root.rglob("*")` then never uses it. Growing owned-output identity is not
   verified before outer return (`620-624` only rechecks phase). Remove walker or implement
   explicit owned-output set comparison (expected 13/21 rels, no extra files). `rglob`
   is also the only weak recursive walker in new code — do not extend it to authority.
4. Completion-ref shape: `_recheck_drafting_phase:652-658` builds
   `{"path": str(ev.get("path")), "sha256": str(ev.get("sha256"))}` after only checking
   `isinstance(ev.get("path"), str)`. If `sha256` missing/non-str, `str(None)` masks
   missing-field as drift later. Require both `isinstance(..., str)` with explicit
   `completion slots evidence ref missing` refusal.
5. Profile reload vs frozen reuse: `_derive_package_from_phase:643` does
   `profile_doc = _load(up["profile"])` after `_recheck`. TOCTOU vs pinned bytes;
   phase already carries frozen `validated.profile` + extras pins. Reuse frozen docs
   (or reload + immediate sha-vs-pin compare), do not bare-reload.
6. Synthesis validation missing versioned R4 refs:
   `_build_synthesis_from_phase:663-671` and `_derive` envelope path call
   `validate_self_contained_draft_package(pkg, profile, arch, review, approval)`
   with 4 args (defaults `evidence_ref=None, matrix_ref=None`). On PREARCH with real
   canonical tree, wrapper falls back to canonical singleton, not the versioned R4
   bound by `up`. Pass explicit `evidence_ref=up["evidence"]`,
   `matrix_ref=up["matrix"]` (or documented equivalent from phase) so historical raw
   authority is versioned, not canonical-fallback. Same for `build_synthesis_input`
   path which internally calls 4-arg validation (`survey_drafting_v2_base.py:1115-1116`).
7. Outside-repo ancestor skip is too broad: `_pin_file:221-229` skips alias check for
   any path resolving outside repo. Only `drafting input` is allowed outside per
   docstring; cfg/prompts/schemas/owner code, R/E, batches, 4 artifacts, tasks/cards/
   views, matrix/selection/arch/summary/approval, checkpoint records must be enforced
   inside. Add `allow_outside: bool` param (True only for input) and enforce inside otherwise.
8. Exception-type change in owned-ancestry: `_require_owned_ancestry:685-692`
   catches `Exception` from `low._require_no_symlink_ancestors` (which raises
   `ResearchAuthorityError`) then raises `ValueError`. Callers/`_recheck` expect
   fail-closed but type change hides LOW contract. Catch `ResearchAuthorityError`
   explicitly and chain (`from exc`) without masking.
9. Duplicate full admission: `_build_drafting_run_phase:535` (`_upstream`) +
   `549-550` (accepted-state facade for first package) perform two full
   current/historical validations back-to-back. Root §16 allows facade-once to bind
   authority but requires redundant identical passes consolidated. Document which
   predicates are intentionally repeated vs consolidated, or consolidate to one
   facade binding + narrow rechecks. At minimum, do not claim "once" in comment
   `534` while executing twice.
10. `survey_drafting_v2_base.py:484` error string uses `plan_package.get('package_id')`
    (None-safe) while all other branches require exact match — trivial inconsistency,
    keep exact `package_id` param in message to avoid masked identity.

No hardcoded `004269` current-SHA logic, no new schema/family, no public skip flag,
no ContextVar/global/epoch cache, no caller-verified dict observed in new code.
`_derive_package_from_phase`/`_build_synthesis_from_phase` correctly take private
`phase` only; no public API receives phase/cache. Per-write alias/no-overwrite,
expected-bytes-before-publication, synthesis-input/result/archive ordering, and
try/finally invalidation shapes are correct as far as written — untested, not wrong.

## 7. Required focused cases before code freeze (not broader audit, not pre-code cycle)

In NEW small genuine fixtures (independent fixture DBs, process-scoped OpenCode Test
Operator identity, normal hooks, no empty/amend/bypass; synthetic data labelled test
data, never real Human approval):

1. DERIVED R!=E + DIRECT R==E through `_load_drafting_basis_content` without mocks
   (keep existing positives, drop `_patch_root_acceptance` mock; use real
   `validate_acceptance` on 2+2 small chains for both WEEKLY + THEMATIC).
2. Genuine small PREARCH HIGH adopt + Selection/Architecture on same small chain,
   then `_capture_drafting_extras` + `_build_drafting_run_phase` + `_upstream` +
   facade succeed once with original validators active (no stubs). Assert full pin
   set non-empty, `is_prearch==True`, HEAD bound, expectations/root_records bound.
3. Same PREARCH fixture through `_derive_package_from_phase` (placed package) +
   `_build_synthesis_from_phase` (placed pairs) vs public
   `derive_draft_package_from_accepted_state` byte-equality on identical inputs
   (proves union without duplicate-algorithm drift, includes single final empty
   cross-package synthesis shape).
4. Same PREARCH fixture through `_run_owned_interactive_phase` end-to-end for one
   profile (writer + result + synthesis + archive, original `validate_draft_result`/
   `validate_synthesis_result` active, no stubbed PASS). Assert exact owned output
   rels, expected-bytes-before-write, no-overwrite/alias refusals, outer-return
   freshness. Second profile may reuse same shape with fewer packages but must still
   drive owned phase (preparation-path-only is not sufficient).
5. Late-drift refusals via owned phase (not just content loader): mutate COPY,
   State lifecycle, approval bytes, Raw/E, config, input, code/HEAD, guard present,
   completion slots, owned output pre-existing, ancestor symlink, foreign root —
   each must refuse with intended seam before write/return; partials preserved,
   no cleanup/retry.
6. Phase-expiry/no-reuse via real owner: after successful `_run_owned...`, reuse of
   returned phase dict refuses `expired`; failure path also invalidates
   (`_valid/_phase_active==False`). Manually-False fake alone is insufficient.
7. Input path compat: absolute outside-repo authored input allowed (SHA/len bound,
   ancestor skipped only there) + CWD-relative + repo-relative all preserve original
   `root/state/input` resolve semantics; State outside still refused by facade
   canonical checks.

Count only actually executed methods/version scopes. Preserve failure/partial outputs
in new packet paths; save exact command/cwd/env/source pins/loaded paths/PID/UTC/
wall/exit/stdout/stderr + pre/post source/material evidence. Bytecode disabled,
`ast`/in-memory only. Scratch `/tmp/opencode` or authorized runtime/packet only.

## 8. Limits / non-claims

- 10/10 passed in 11.32s proves only the 10 listed scopes; owned PREARCH writer,
  full READY-once-prepublish + per-write narrow freshness union, and real 13/21
  completion remain unproved.
- Real W34 13 + SP 21 + CURRENT/complete DIRECT409 delivery + fresh CURRENT proof +
  independent real continuation remain separate explicit dispatches. No R4, no PDF,
  no Production, no Human approval replay on this packet.
- No ordinary reconstruct commit/push/readback authorized here.

(End of review)
