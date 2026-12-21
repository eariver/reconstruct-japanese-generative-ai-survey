# Independent final implementation review — bounded Draft basis + invocation-local reuse (§6)

Role: author-independent code/test reviewer, not implementer/test runner.
Scope: root `astra-repair-resolution.md` FULL §6, `final-corrected-evidence-20261213T130500Z/`
(README, INTERFACE-GAP, SYNTHESIS-CALLERS, CLOSURE-IMPACTS, file-pins, diffs,
full test + runner/base/v2/stage copies, test-raw, failed/passed subsets,
mechanical-hashes), live author copy
`.rephase-1-editorial-runtime/draft-basis-scaling-implementation-20261213T065500Z/candidate-work`
(HEAD still 004269 per `source-copy-identity.txt`), prior corrected review (preserved).
Method: read-only (`read` + `grep`, no project imports, no runtime/test exec,
no source/State/Git writes, no network/subagents/reconstructGit). Line cites are
final-evidence copies (= live per pins, spot-grep confirmed).

## Verdict

**GO_TO_SOURCE_EPOCH_AND_REAL_VALIDATION — complete bounded core.**

Prior C-a–f blockers are genuinely closed in code + oracles. 15/15 PASS
(322.573s wall, 322.136s unittest, UTC 2026-12-13T12:59:12–13:04:35, exit 0)
covers owned PREARCH both profiles end-to-end plus normal Draft-stage
validation + checkpoint/advance to DRAFT_COMPLETE both profiles, with original
validators active and no PASS stubs. No new module/schema/config/State.
Full delta is exactly 4 runtime + focused test as authorized §6.
Root may now freeze and dispatch source epoch / CURRENT / complete DIRECT409 /
guarded real continuation separately. No real W34 (13) / SP (21) success claimed
here; no full CURRENT proof / source-packaging claim here.

## 1. Identity / pins / 15 scope (no new Git exec)

- Author copy HEAD `004269fbf09510942c0c510ed467c3af1b6651d8`,
  parent `2454e54e82d438d1398c863bfd9dd6e7bccd134a`,
  tree `0b45d1fd10ef80b158546e0cd0b1c3b54ed9e7fc`.
- Final pins (`file-pins.json`, `mechanical-hashes.json` matched):
  `run_drafting_synthesis_v2_interactive.py` 61927B `2e55dd19d817889ad5ee5b3af22269e2eb5875d013e256522eba44fa949deeca`,
  `survey_drafting_v2.py` 23733B `73f85ef4a349cbe2f6f82668a8b61991794c53525279843e20a11aa39119a532`,
  `survey_drafting_v2_base.py` 63926B `48aec3ddbc6a5ac08b0420fb0c46b13f0965efb829ba344f0a4aabdcc4cbd271`,
  `survey_stage_validation_v2.py` 113110B `cd0fa5c8a6a0cf590fe01ce5e067936effef0a995241c5dedb8fd4229bf06c3c`,
  `test_draft_basis_scaling_repair_v2.py` 79055B `f4f804a16fb08c093542361761af7def170e3445bc075a79c2b6b521653af9cd`,
  all `100644`. Diffs vs HEAD004269: `runner.diff` 914 lines, `drafting-v2.diff` 229,
  `drafting-base.diff` 282, `stage-validation.diff` 29. No source commit.
- Prior snapshots preserved: `initial-implementation-snapshot-20261213T113441Z/`,
  `corrected-13test-snapshot-20261213T122311Z/`,
  `corrected-implementation-evidence-20261213T120800Z/` (+ failed subsets v1).
  Failed attempts preserved here: `failed-late-drift-tmpstate.txt`
  (State-bytes seam, fixed via tmp-State), `failed-stage-wrong-ref.txt`
  (validate returns list not raises, fixed to assert list); plus
  `passed-late-fixed/quick/writer-check.txt`. No lost raw, no `py_compile` cleanup.
- 15 actual (stderr + test-raw, no count transfer from old 10/13):
  `test_historical_pure_live_ordinary_defaults`,
  `test_input_path_compat_and_state_containment`,
  `test_late_drift_via_owned_phase`,
  `test_output_alias_ancestor_no_overwrite`,
  `test_owned_derive_vs_public_byte_equality`,
  `test_owned_interactive_writer_thematic`,
  `test_owned_interactive_writer_weekly`,
  `test_owned_phase_capture_and_build_once`,
  `test_owned_writer_plus_stage_to_draft_complete_thematic`,
  `test_owned_writer_plus_stage_to_draft_complete_weekly`,
  `test_phase_expiry_and_no_reuse_via_real_owner`,
  `test_pin_file_drift_and_head_real_git`,
  `test_pure_content_direct_and_negatives`,
  `test_pure_content_fix_derived_both_profiles`,
  `test_shared_pure_helpers_direct_and_cross`.

## 2. Prior blockers genuinely closed (load-bearing, not wording)

### C-a. Containment before open + safe no-follow dev/ino — CLOSED

- `_pin_file:218-254` + `_recheck:519-560` (final runner copy): lexical
  `relative_to(repo_abs)` first (no symlink follow), then
  `low._require_no_symlink_ancestors` lstat, then `low._safe_read_bytes`
  (`lstat + O_RDONLY|O_NOFOLLOW + fstat dev/ino match`, verified in live
  `survey_research_authority_v2.py:147-187`). No `read_bytes`-then-check.
  `allow_outside=True` only for `drafting input:272`; all other pins enforce inside
  (`238-240, ~540-548` recheck distinguishes input label only). Cards/views via
  `_pin_file` (explicit `results/...`, `views/view-...`), not bare `core.load_json`.
  Two remaining `ev_acc_abs.read_bytes()/vw_acc_raw.read_bytes()` (`435,451`)
  are post-pin re-reads of already-pinned files for same-bytes parse (pins already
  bound SHA/len + ancestors); safe pattern is pin-then-parse, and both are
  immediately followed by SHA-bound JSON checks — not authority reads. Acceptable;
  no required dep skipped.
- `_resolve_author_paths:197-214`: `repo_abs` resolved once; `state_abs/input_abs`
  built as `(repo_abs / arg)` + `os.path.abspath` (lexical, no `.resolve()` on
  state/input). Aliases/`..` preserved for pin-time refusal, not silently resolved
  away. `os.path.abspath` lexically collapses `..` without following symlinks —
  for non-symlink normal paths identical to original `(root/arg).resolve()`;
  for symlink/alias paths the new form refuses at pin lstat instead of resolving
  away (intended tightening per §6, documented `197-205`). No silent public-API
  narrowing: absolute outside-repo still `Path(repo)/absolute == absolute`,
  relative still repo-joined (CWD when `repo_root='.'`). Flagged compat risk is
  only the intended alias-refusal; no real compat break observed in tests
  (`test_input_path_compat:1081-1103` proves outside-input allowed, outside-cfg
  refused, relative preserved via actual `_resolve` + `_pin`, not Path mirror).

### C-b. Exclusive O_EXCL|NOFOLLOW publication — CLOSED

- New `_write_exclusive_json:828-879`: expected `core.json_bytes` before any IO,
  `_require_owned_ancestry` + parent `mkdir(exist_ok)` only + parent ancestor lstat,
  double `is_symlink|exists` fail-fast, then
  `os.open(O_CREAT|O_EXCL|O_WRONLY|O_NOFOLLOW, 0o644)`, full `os.write` loop,
  `fsync`, `close`, post-read via `_safe_read_bytes` + SHA compare. All owned
  writes use it (`_run_owned:929,935,945,958,961`). `_require_no_alias_no_overwrite:821-825`
  retained only as early fail-fast comment (`822-823` says exclusivity comes from
  open). Partials preserved on write/fsync/close/drift (no deletion/cleanup, no
  global CAS claim). Old check-then-`write_json` removed from owned path
  (LEGACY `_run_legacy` keeps ordinary writes by design, unchanged). Return path
  verifies growing owned set + readset + HEAD (`966-982`).

### C-c. Single DISTINCT union once, no double full facade — CLOSED

- `_build:566-731`: `_upstream:616` provides canonical resolution + full READY +
  Matrix/4-ref presence; then ONLY facade-distinct predicates (State-selected
  Profile path/SHA `628-637`, approval path/SHA `638-647`, passed checkpoints
  `648-653`, canonical locations `654-673`) plus pure content derivation via
  pre-captured `extras` (`676-697`: `_load_drafting_basis_content` with frozen
  expectations/root_records + shared `_build_evidence_inputs_*` + envelope).
  No second `validate_agent_state`/READY/four-ref/content pass. Comment
  `608-615, 704-715` explicitly states single union + no public compound re-entry.
  Public standalone (`derive_draft_package`, facade) still establishes full context
  independently (unchanged). Later `_derive:769-800` / `_build_synthesis:803-818`
  use pure validators only (`_build_package_envelope`, `validate_self_contained`,
  `validate_draft_result`, `build_synthesis_input` with explicit refs). Prior
  “both retained” wording replaced by split; code matches comment.

### C-d. Owner capture before validation + deep anchors + full readset — CLOSED

- Order in `_build:578-607`: frozen `low._safe_read_bytes` cfg/input (`578-588`)
  → `low._capture_selection_read_set` (`589`) → extras (`592`) → frozen-vs-pin
  compare (`593-601`) → `head_early` vs `extras.head` (`602-607`) → single union
  (`616-697`) → `low._recheck` + extras recheck (`706-707`) → `head_late` vs early
  (`708-713`). Capture before semantics, no new baseline after drift.
  Profile reused from frozen `_basis.profile` (`699`, `_derive:788`), not bare reload.
  Source HEAD (`602,708`), own-epoch (via `low._recheck:740` PREARCH batch),
  guard (`753`), completion (`756-763` via `_check_completion_slots_fresh` with
  both path+sha required `758-759`), full LOW + extras pins (`740-741`) checked
  at every write/return (`928,934,944,957,960,966`). Narrowed `except` only
  (`(OSError,ValueError)`, `(UnicodeDecodeError,json.JSONDecodeError,ValueError)`,
  `low.ResearchAuthorityError` re-raised, no `continue`, no `or False` fallback;
  `main:1058` LEGACY fallback on probe load failure is family-dispatch default,
  not required-dep skip — legacy path re-loads and fails closed). `up_evidence_path`
  dead helper removed (CLOSURE-IMPACTS §What changed).

### C-e. Public raw refs keyword-only, independent Evidence, canonical Matrix — CLOSED

- `survey_drafting_v2_base.build_synthesis_input(..., *, evidence_ref=None, matrix_ref=None)`
  (`drafting-base.diff:267-269`, copy `1255-1262`): old 6 positional unchanged,
  refs keyword-only, backward compatible. Owned callers updated to keywords
  (`runner:818,941`, test `815-818`).
- `survey_drafting_v2._historical_raw_authority_hashes` (`drafting-v2.diff:9-64`):
  explicit Evidence requires exact regular file + SHA + parsed + card bytes with
  NO unrelated inactive `evidence/v2/accepted` tree prerequisite (`49-55,70-76`
  independent mode); Matrix uses explicit raw path if given else canonical
  `source_root/candidate-matrix-v2.json` singleton, still exact raw SHA/parsed
  (`18-24,53-55`). No BOTH-refs gate. Wording corrected (`_ev_kind` explicit vs
  canonical, Matrix canonical-singleton comments). Not caller PASS: still
  `sha256_file==basis` + `raw==embedded` + per-card FILE sha + parsed equality;
  no verified-dict, no LIVE policy in historical pure. LEGACY/history 6-arg
  fallback preserved (no canonical-tree demand change when `evidence_ref is None`).
- Matrix is canonical singleton, NOT PREARCH 4-ref record (INTERFACE-GAP §8-10
  corrected; prior “versioned Matrix same record” withdrawn). `matrix_ref` means
  explicit raw Matrix path (same canonical bytes in owned/stage), not versioned
  record. Correct.

### C-f. Stage threading + callers closed — CLOSED

- `survey_stage_validation_v2.ARCHITECTURE_ESTABLISHED` (`stage-validation.diff:10-26`,
  copy `1690-1692` per SYNTHESIS-CALLERS): PREARCH threads validated State-selected
  Evidence (`agent.resolve_active_research_four_refs` strict 4-ref set check) +
  canonical Matrix (`profile.paths.source_root/candidate-matrix-v2.json` via
  `core.repo_local_path`) into `build_synthesis_input(..., evidence_ref=, matrix_ref=)`;
  else 6-arg fallback. Strict family (`_dm022_pinned_family`) + resolution, no
  heuristic filename/triplet, no unbound canonical lookup. Extra resolver full pass
  in normal stage is expected (stage re-validates); does not weaken owned
  invocation-local reuse (owned path has no per-write full passes). LEGACY/default/
  detached history 6-arg preserved.
- Handler `survey_handlers_v2:428-431` already `evidence_ref=_ev_ref, matrix_ref=None`
  retains correct canonical Matrix default after independent-resolution fix — no
  gratuitous “versioned matrix” change per §6 (INTERFACE-GAP §10, SYNTHESIS-CALLERS §10).
- Pure `validate_draft_result` callers unchanged (no R4): handlers 439/stage 1683/
  renewal 1365,1442/weekly 700,720/longform 1133,1159/`run_semantic...:175,181`/
  `finalize_special:541`. LEGACY/history 6-arg `build_synthesis_input` (CLI
  `synthesis-input`, `_run_legacy:1020`, renewal/history) unchanged by design.
  Full `SYNTHESIS-CALLERS.md` trace proves no unmapped PREARCH caller remains;
  keyword-only addition keeps old call sites valid.

## 3. Tests — 15 genuine, original validators, reached seams (no stubs)

- HIGH PREARCH both profiles: `_prearch_approved_chain` (real adopt/Selection/
  Architecture + `SYNTHETIC_FIXTURE_*` approval, `==[]` agent-state) reused by
  capture/build, derive-equality, both writers, both stage-to-DRAFT_COMPLETE,
  expiry, live-check. No mock (grep mock 0 hits except wrapping-original capture).
- Owned writers both profiles (`822,860`) + stage-to-DRAFT_COMPLETE both profiles
  (`1215,1282`): `_run_owned_interactive_phase` → `stage_mod.validate_stage`
  (`_ret==_report`, `status==PASS:1242`) → `_stage_reviews_for_draft`
  (fresh CORE report/read reviews, SYNTHETIC executor/evidence, never Human) →
  `build_stage_checkpoint` + `advance_with_checkpoint` → `DRAFT_COMPLETE:1247,1308`
  + `validate_agent_state==[]:1248,1309`. Wrong-ref (`1261-1262` returns errors list,
  asserted non-empty with seam words) + stale-canonical control (`1263-1280`:
  explicit refs pass with canonical moved aside, 6-arg refuses when missing) prove
  independent-Evidence semantics + preserved fallback.
- Late drift 13 categories via owned `_recheck` (not pin-helper only):
  input, State-tmp, approval, R, E-via-screening, cfg, code, HEAD (real commit),
  guard, completion-tmp, owned-output plant, ancestor-symlink, foreign
  (`877-1040`). Each mutates + asserts `ValueError` seam + restores before bytes
  + rechecks pass (no silent baseline). State/completion use tmp-State files
  (real file, no in-place State mutation); HEAD uses add-one-file commit then
  `reset --soft <phase.head>` + unstage + unlink (see §4). Approval/R/E/cfg/code
  use `read_bytes` + `+b` + `write_bytes` restore. Guard plants/unlinks.
  Ancestor/foreign use direct helpers where phase pins do not cover (correct scope).
- Expiry via real owner (`1042-1079`): wraps real `_build` to capture the actual
  factory object used by real `_run_owned` (`1051-1060` mock only wraps, never
  replaces validators), asserts same object invalidated (`1065`) + recheck
  `expired:1066-1067`; failure path builds real phase then tmp-State lifecycle
  mismatch (`1075-1078`). No hand-built `_valid=False` dict as proof (prior gap closed).
- Input compat (`1081-1103`): real `_resolve` (outside absolute `== outside.resolve`,
  relative) + real `_pin` (outside input allowed, outside cfg `escapes|outside not
  allowed`). Prompts copied before result with src-exists assert (prior drift fixed).
- Pin/HEAD real git (`1105-1132`): temp repo `git init` + inert remote, real commits,
  `bytes changed` + `HEAD moved` (no `0*40` stub). Old failures preserved as proof
  of iteration (`failed-late-drift-tmpstate.txt` tmp-State seam, `failed-stage-wrong-ref.txt`
  list-vs-raise), not hidden.

## 4. Fixture-restore deviation + mutation scope (recorded, no overclaim)

- HEAD late case (`941-959`): probe file `git add <probe-only>` + `commit`,
  assert `HEAD moved`, then `git reset --soft <phase.head>` + `git reset HEAD <probe>`
  + `unlink probe`, then recheck passes. This is a **soft reset in the isolated
  fixture DB only** (temp `TempDirectory` via `_prearch_approved_chain` helpers,
  process-scoped `GIT_*` env, inert remote, normal hooks). No original
  architecture-human-review runtime / bare / States / approvals / SP14 touched;
  no `candidate-work` source mutated by tests (owned outputs land under fixture
  `source_root/draft/v2`, not author copy); no `git clean`, no `--hard`, no amends.
  Root prohibits originals reset/clean — complied (originals byte-exact per §1).
  Isolated-test reset is recorded here as actual scope; evidence README makes no
  “no resets” claim. Acceptable for fault-injection restore; do not generalize to
  production reset policy.
- Data restore elsewhere is add-only + `write_bytes(before)` (no deletion of
  fixture history); tmp-State/completion-bad files unlinked after use. `/tmp/opencode`
  outside files are scratch only. No old-fixture/current-runtime mutation observed
  in test code (all fixture roots from helpers + `TemporaryDirectory(dir=/tmp/opencode)`).

## 5. Deltas / prohibitions

- Full delta exactly 4 runtime + test: runner, `survey_drafting_v2.py`,
  `survey_drafting_v2_base.py`, `survey_stage_validation_v2.py` (new 4th runtime,
  explicitly in scope §6) + `test_draft_basis_scaling_repair_v2.py`. No new module,
  no schema/config/source-material/State/approval edits (diff names prove scope).
- `OSError/ValueError` + `UnicodeDecodeError/JSONDecodeError` + `ResearchAuthorityError`
  narrowing only; no swallowed required dep, no `continue`, no `or False`.
- No real W34/SP writer, no source commit/CURRENT/packaging/real rehearsal in this
  dispatch (evidence README §21, test fixtures are small synthetic). Do not transfer
  15/15 to real-operation PASS.

(End of review)
