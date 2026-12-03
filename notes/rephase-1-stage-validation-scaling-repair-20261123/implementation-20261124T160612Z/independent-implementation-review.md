# Independent scoped SOURCE/TEST review — stage-validation scaling implementation

Role: fresh independent reviewer, not author/root/operator. Read-only. No project imports/runtime/tests/Git/network/source-State writes/subagents. Stdlib hash/stat/line-count + source reads only. Raw evidence transcribed, not re-executed.

## Bound inputs

- Root FULL: `notes/rephase-1-stage-validation-scaling-repair-20261123/astra-repair-resolution.md` §§1–6. R2 `integration-supplement-r2.md` + machine where non-conflicting; root §5 literals prevail. Independent map `GO_SCOPED` addendum read.
- Packet: `implementation-20261124T160612Z/README.md`, `machine.json`, `raw/source-diff.patch` (622 lines), `raw/stderr.txt` (14/14 PASS), `raw/exit.txt 0`, `raw/wall.txt 166`, `raw-fail1/stderr.txt` (13/14 FAIL first attempt).
- Draft copy: `.rephase-1-editorial-runtime/stage-validation-scaling-implementation-20261124T160500Z/candidate-work`
  - `scripts/survey_stage_validation_v2.py` 83166B `087da0280237a2e1f92643e1ca37778569a0906b072c162771a38faa9d78545d` `0o664` 1562 lines (stdlib verified)
  - `tests/test_stage_validation_scaling_v2.py` 23248B `82bdd1cebe8643058f83d97d2800a523182517c089600dd38f81429fcaa942af` `0o664` 436 lines (stdlib verified)
  - Pre-change raw claims: `source-sha-pre.txt` lists different worktree hashes vs frozen `1e4c…`/51927B; post hashes above match packet. Scope is current draft binding only.

## Verdict: CHANGES_REQUIRED

Implementation follows selected shape (raw-only owner factory, shared cores, seam) but misses strictness literals and omits required pins/oracles. 14 green does not authorize commit or real W34/SP. Minimal correction in existing helpers/canonical phase only; no new module/whole framework; no code authorization here; real runs not allowed yet.

Genuine parts (do not re-litigate): raw-only `_build_stage_validated_phase(repo_root,state_path,cfg,supplied,output_path)` complies with root §5 B1; public `validate_stage` signature unchanged; `_validate_stage_semantics(...,*,_phase=None)` preserves diagnostic defaults and owner-only phase dispatch with repo/State/lifecycle/impl identity checks (`survey_stage_validation_v2.py:1109-1134`); no old compound `_evidence_basis/_selection_basis` extra pass; typed prior-reader repair unchanged (no edits to `_prior_artifacts:333-464`, `_profile`, `_current_artifacts`, `_merge_artifacts`); observer wrappers around ORIGINAL + actual write with must-fire probes, no stubbed PASS; Weekly/Thematic full public validate→advance→arch→advance pending Human and LEGACY no-phase control are genuine; `report_tamper` via actual `Path.write_bytes` wrapper proving post-write exact-bytes refusal + preservation is genuine.

## Blocking source findings (must fix)

### B1 — capture broad swallow/continue, silent omission

`_capture_stage_selection_pins:597-747`:

- Supplied JSON `616-618`: `except Exception: docs[...] = None`. DATA docs become None on any decode error; admission later uses original path/name/schema checks, but silent None hides malformed supplied bytes at capture. Must fail-closed or record explicit invalid.
- Evidence card rows `667-673`: non-dict `continue`, missing `filename/sha` `continue`. Unknown/malformed rows silently unpinned.
- Views `677-700`: `except Exception: continue` on whole `vdoc` parse `678-681`; per-row `continue` `684-690`; `view_filename` `except: continue` `691-694`; `_pin_expected_lexical` `except StageValidationError: continue` `696-699`. Unknown View rows or drifted views silently skipped, contrary to root §§2.1–2.2 “no best-effort omission, broad exception swallowing or arbitrary crawler.”
- Reviews `713-715`: `result_path` branch uses `_pin_observed_lexical` without expected SHA. Deterministic review result without pinned expected SHA is admitted as observed-only. Must require expected SHA or refuse.
- Redundancy note: LOW already pins research read-set + own-epoch + dir_sets. Stage card/view sub-enumeration duplicates that domain with weaker semantics. If stage extra is retained, it must be at least as strict as LOW, with byte-count + SHA + fail-closed. Current weaker duplicate does not strengthen proof.
- Raw-fail1 confirms fault-target risk: first attempt `raw-fail1/stderr.txt:11-23` `test_raw_task_card_view_copy_report_proof_late ... FAIL AssertionError: ValueError not raised`. Initial card path was wrong; fix used provenance-derived card + stage card/view sub-pins. That FAIL was missing-pin (no refusal), not `FileNotFoundError`. Actual v1 card/view bytes may be absent in some PREARCH sets; silent `continue` would repeat the same no-refusal. Must enumerate exactly or refuse with clear missing-pin, not skip.

Minimal fix: replace `continue` with `StageValidationError` for malformed/unknown card/view/review rows; remove whole-doc `continue` on views JSON error; require expected SHA for all deterministic review results; remove `.md` carve-out below.

### B2 — `.md` missing skip

`736-745`: `except StageValidationError: if rel2.endswith(".md"): continue`. Missing `.md` cfg/contract file is silently omitted. Root §5 requires pin of actually consumed `contract_files` + default config; “no new public policy” does not permit silent omission. Must refuse or prove file is never consumed and remove from list. Current README/machine do not disclose this carve-out.

### B3 — lexical pin weaker than LOW, containment-after-read

`_pin_observed_lexical:565-587`, `_require_no_symlink_lexical:548-562`, `_recheck_stage_selection_pins:750-765`:

- Containment `583-586` (`resolve().relative_to(repo)`) happens AFTER `578-579` `read_bytes`. Outside-repo bytes are read before refusal.
- Read uses ordinary `Path.read_bytes()` after `lstat` + `is_symlink` check. TOCTOU window between check and open. Existing LOW `_safe_read_bytes` (`survey_research_authority_v2.py:147-187`) uses `os.open(O_NOFOLLOW)` + `fstat` dev/ino match + checked close. Stage helper must be at least as strong.
- Recheck `758`: `abs_lex.is_symlink()` follows race differently from `lstat` mode check; use `S_ISLNK(lstat)` consistently and `O_NOFOLLOW` + dev/ino.

Minimal fix: containment-first (lexical + `repo_root` join, refuse `..`/absolute escape before IO); replace read with existing LOW safe helper or identical `O_NOFOLLOW` + `fstat` dev/ino equality; pin `st_dev/st_ino` at capture and require same at recheck or refuse on replacement.

### B4 — `_is_optimized_prearch_stage` swallows strict family

`1400-1407`: `except Exception: return False`. `_dm022_pinned_family:199-214` is specified fail-closed (“Malformed records raise, never fall back”). Swallowing any exception and returning `False` routes malformed PREARCH to LEGACY/original path instead of refusing. Contrary to strict family.

Minimal fix: let exception propagate as `StageValidationError`, or explicitly fail-closed; do not silent-fallback.

### B5 — output ancestry not rechecked after write, CWD divergence

`_lexical_output_precheck:973-996`, `validate_stage:1448-1468`, `_lexical_absolute:538-545`:

- Precheck checks target `lstat` missing vs exists and walks existing ancestors for symlink, but does not check parent is directory, does not pin existing ancestor dev/ino, does not recheck after write. Root §5 requires “Pin existing ancestors sufficiently to detect replacement ... then recheck safe ancestry and exact expected report bytes after write.” Draft does precheck before `mkdir:1449-1455` and pin recheck + `read_bytes` compare `1461-1467`, but no lexical target/parent recheck after write. Same-byte link replacement after write (target or parent swapped to same bytes) would still pass `actual == expected_bytes`.
- `_lexical_absolute` uses `os.getcwd()` for relative `output_path`. Later `output_path.write_bytes:1457` uses caller-relative path against possibly changed CWD. `phase.output_lex` vs actual write path can diverge. Parent `mkdir(parents=True,exist_ok=True):1451` is permitted ordinary meaning, but “no force” is not enforced beyond precheck (correct), yet without ancestor pins the allowed creation is indistinguishable from replacement.
- `_recheck_stage_validated_phase:892-920` does not touch `output_lex` at all.

Minimal fix: require absolute `output_path` or resolve against `repo_root` (not CWD) once and reuse same `Path` for precheck/mkdir/write/readback; pin existing ancestor `lstat` dev/ino at precheck and re-verify after `mkdir` and after write; refuse if target appears as symlink/broken-symlink at any stage; keep `exist_ok` only for operation-created absent parents.

### B6 — report built from post-recheck re-reads (rebaseline gap)

`validate_stage:1432-1446`: after `_dm022_require_ready:1432` + `_recheck_stage_validated_phase:1433`, report fields are built via `_rel` + `core.sha256_file` + `_authority:1441-1445`, each re-reading State/Profile/current files without comparing to entry pins. TOCTOU between recheck and build can rebaseline report metadata to drifted bytes. Post-write `_recheck:1461` would refuse return, but file already written with wrong hashes. Root §2.5: “Build report references from those checked bytes; later rehash must compare against the original expected pins, not establish a new baseline.” Outer `exists()` refusal alone does not prevent invalid report write; known partial-preserved-on-failure is allowed, wrong-metadata baseline is not.

Minimal fix: build `production_state/profile/artifacts` from `phase.stage_pins` expected SHA/len + checked bytes, or immediately compare each `sha256_file` to corresponding pin before `core.json_bytes`; refuse before `write_bytes` on any mismatch.

### B7 — phase missing active/lifetime binding

`_StageValidatedPhase:518-531`, `_build:768-889`, `_recheck:892-920`, `_validate_stage_semantics:1124-1134`:

- `active = resolve_active_screening_acceptance:820` computed but never stored or cross-checked. Effective `821-826` stored as paths only. No active-vs-effective same-root/cross-bind retained. Root §2.2 + §5 require both predicates on respectively bound inputs with captured impl SHA recheck; dropping `active` loses that proof.
- Phase binds `repo_root/state_path/state_doc/lifecycle/output_lex/current_impl` but not `recorded_at`, not full State bytes identity beyond `lifecycle` + triplet, not `output_lex` ancestry pins, not cfg-consumed file SHAs beyond `stage_pins` tuple (which is stored, good). `_validate...` checks repo/State/lifecycle/impl only; `_recheck` checks lifecycle + triplet + HEAD + cfg anchor, but not `state_doc` equality vs live State beyond triplet, not active/effective still bound.
- `supplied_frozen = dict(supplied):777` is shallow but values are `Path` (immutable) so adequate; however test vacuity below means isolation unproven for external dict replacement timing.

Minimal fix: store `active` dict + `effective` dict + `recorded_at` (or bind report instant to phase), cross-check `effective.accepted_root_path == root_discovery_path` and `active.impl == current_impl` at build and recheck; add explicit State-bytes vs `state_doc` pin (via LOW State pin) and `output_lex` ancestry pins to `_recheck`; or justify removal with root approval. Do not add cross-call reuse; keep invocation-local.

### B8 — extra full READY repeats (unselected cost)

- `_build:791` initial `READY`; `validate_stage:1432` explicit prepublish `READY`; `_recheck:900` `READY` inside each full recheck (prepublish `1433` + post-write `1461`). Total 4 heavy `require_research_operation_ready` (each does FULL completion verification per `survey_research_authority_v2.py:5188-5240`) vs original entry + prepublish = 2, vs map promise “one initial + one prepub, not new repeated full return.”
- Inside `_build:861-873` full LOW + stage recheck + triplet + lightweight slots check already re-proves pins; adding full `READY` inside every `_recheck` repeats AG work the scaling repair was meant to remove.

Root may choose: keep normal `READY` at entry + prepublish, helper uses pure guard-absence + slots freshness + full pin recheck with own proof. Minimal fix per instruction, preserving normal `READY` prepublish.

## Blocking test gaps (names overclaim)

All 14 PASS transcribed (`raw/stderr.txt:1-19` `Ran 14 tests in 165.462s OK`), first FAIL preserved (`raw-fail1`). Wrappers are genuine (wrap ORIGINAL, must-fire, immediate write-state before restore). Coverage actually proven is narrower than names:

- `test_raw_task_card_view_copy_report_proof_late:222-260` proves CARD only (`card_path` via provenance + matrix filename `229-243`). No task file, no View bytes, no COPY, no report/proof, no Discovery/X/supplement, no retained lineage. Name claims full raw family. BLOCKING missing.
- `test_prior_selection_cp_drift_after_advance:183-219` drifts prior matrix bytes referenced by selection record (`matrix_rel` `198-203`), not prior Selection checkpoint file itself nor its CORE report. No CP-file drift, no CORE-report drift. BLOCKING missing.
- `test_state_cfg_head_code_late:263-304` drifts `state_abs` + stage validator source. No HEAD move (no new commit, only `current_impl` equality check), no actual CFG file drift (`config/survey-production-v2.json` or consumed `contract_files`). Name claims HEAD/CFG. BLOCKING missing.
- `test_missing_extra_symlink:307-353` proves supplied-name missing/extra (`candidate-matrix` omit, `extra-x` add) + supplied symlink swap. No five exact `dir_sets` missing/extra, no output parent swap, no stale same-byte symlink return. BLOCKING missing per root “missing/extra/symlink, current-artifact + output-report drift.”
- `test_external_nested_mutation_cannot_alter_admitted:381-405` cfg nested mutation genuine (shared `cfg` object mutated inside wrapper, `cfg_deep` isolation holds). Supplied part vacuous: call passes `dict(supplied):400`, then wrapper mutates outer `supplied` dict, not the passed object. Does not prove internal `supplied_frozen` copy. Fix test to hold reference to passed dict and mutate it, or mutate `phase.supplied_frozen` source after capture. Non-code but BLOCKING for isolation claim.
- `test_matrix/selection/arch_summary_attention:123-180` genuine late drifts for matrix/selection/arch/summary/attention via `_validate_selection_complete_from_phase` wrapper. Keep.
- `test_report_tamper_after_write:356-378` genuine (`Path.write_bytes` tamper after actual write, expects `report bytes changed`, preserves owned file). Keep as good post-write oracle; extend to parent-swap/same-byte symlink return.
- `test_phase_kwarg_forwarded:408-432` genuine seam check (keyword-only, default None, optimized passes own phase). Keep.
- `test_typed_reader_and_direct_diagnostic:107-120` proves typed prior role-before-seen + `_prior_artifacts` diagnostic. Does not prove `_evidence_basis/_selection_basis` defaults untouched beyond not calling optimized branch. Rename or extend, non-blocking if renamed.
- True Weekly/Thematic public + LEGACY helpful but not all promised oracles: body/task/View/Discovery/X/supplement, retained COPY/lineage, State/Selection-CP/report/proof/decision, cfg/current-code/HEAD, five dirs, current-artifact full, output parent/return. Explicit missing list required before real validation.

No helper-stub comparisons or manual fake PASS found. Typed prior repair unchanged single-function public-sig genuine.

## Required minimal corrections (no new module/framework)

1. Tighten `_capture`: fail-closed on malformed card/view/review rows; require expected SHA for all deterministic results; drop `.md` skip; document card/view pin origin vs LOW or reuse LOW safe helper.
2. Replace stage file IO with LOW `O_NOFOLLOW` + dev/ino pattern (or call `_safe_read_bytes`); containment-before-read; pin dev/ino.
3. Make `_is_optimized_prearch_stage` fail-closed on record error.
4. Fix output policy: absolute/repo-bound lexical path reused end-to-end; ancestor dev/ino pins; ancestry + target recheck after `mkdir` and after write; no force/overwrite.
5. Build report from pinned bytes or pin-compare each rehash before `json_bytes`/`write_bytes`.
6. Store + recheck `active`/`effective` cross-bind + `recorded_at`/State identity + output ancestry in phase; remove dead `active` or bind it.
7. Reduce READY to entry + prepublish normal; helper uses pure guard + slots + pin proof (root to confirm).
8. Fix/extend tests: honest names; add body/task/View/COPY/report/proof/Discovery/X/supplement late faults; prior CP-file + CORE-report drift; HEAD move + actual CFG-file drift; five `dir_sets` missing/extra; output parent swap + same-byte symlink return; supplied-mutation with live reference. Preserve genuine Weekly/Thematic/LEGACY/report-tamper/seam tests.

No code authorization, no real runs yet. Return source diff + full pins/modes, exact executed test names + raw outcomes for root/independent review first. No W34/SP validation, writer regen, State/Profile repin, source-proof/packaging, advance yet.

## Durable evidence / policy

- Actual hashes verified: stage 83166 `087da028…` 1562 lines `0o664`; test 23248 `82bdd1ce…` 436 lines `0o664`.
- Packet scope: `README.md`, `machine.json` (14/14 PASS, wall 166, names list), `raw/` 29 files (rev-parse, status, diff, pids, env, exit 0), `raw-fail1/` 4 files preserving first card-path FAIL. `source-diff.patch` 622 lines shows only stage + test deltas per `git-diff-stat`; `status-scripts-tests.txt` unit delta `M scripts/...` + `?? tests/...`; other `M/?? sources/*` are inherited worktree-vs-HEAD real-material deltas, not test mutation.
- Policy: independent rsync -a no -H/hardlinks/alternates/commondir, inert origin, cache exclusion, `PYTHONDONTWRITEBYTECODE=1`, disclosed edit/write (apply_patch unavailable). No ordinary Commit/Push/Human readback/network/Production/approval/Draft/PDF/R4. Whole NOT_READY/DM021+022OPEN/audit unstarted/quality-adoption-savings OPEN.
