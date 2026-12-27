# Publication candidate entry — 2026-12-27

Result: **ENTRY_PINS_MATCH_READY_FOR_SEPARATE_PREPARATION**. No candidate operation, Gate decision, CLI, runner, project import, Git command, network action or runtime edit was performed. Observed 2026-12-27T01:51:57Z. Only `entry.md` and [entry-machine.json](entry-machine.json) were written in this packet.

## Verified entry boundary

- Active worktree: `.rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work`. Full stdlib inventory excluding `.git`: **12,404 files / 283 dirs / 353,266,743 B**, `inventory_sha256 963c649ab1e5d18be35d55ee3388da643038688d3a215b1802fe29043f73e27c`, content `74b1d147351aa88b6bbc684311b67af1670af016983cc7ed105b7c4428011cb9`, dirs `28bc5bd205295e2fe0671d3de8bf522d36e015dfbdff94ec08915a12f7f6ac35`, nodes `729371bca69002efd487170d6aad65077356d795024e9298a19cec1c747e1706`.
- `.git` filesystem inventory: **3,909 files / 279 dirs / 84,156,384 B**, `inventory_sha256 1ee968847d2db0d0f4d6453779cae1144bfe0946775747e163ca9336b9e0b3bf`, content `e117c2ac07a2327cb81d345fb447382bba0edaa1abd250bc9ef4e237d0e5b162`, dirs `79eedc342b380c9aaf55a4f9b5f13ee9d596cc0ed9553b2e52f9d517cbca8933`, nodes `39a571263cc18e43e4312f151fde8c4cd56d4b58f92abc73416fe297f710491d`; `.git/index` 2,658,670 B, mode `0o664`, SHA256 `7ecf629611a7bc27ae9d7e6a282b0930fc85382328e33daf5a83e8ea40edd54a`. Zero bad/nonregular entries; all exactly equal `advance/run-advance-stage-01/run-evidence.json` `final_state_hashes` and [independent-terminal-machine.json](../rephase-1-reader-validation-20261226/independent-terminal-machine.json).
- `.git/HEAD` file content is `acde3d9f874bfe7e38babbbf38279c9b3049dcb8\n` (tool epoch). Git refs/reachability/object graph were not queried (no Git commands); this is filesystem/HEAD/index-byte observation only.

## Both routes — validated-draft pre/post pins

| | 2026-W34 | SP-efficient-llm-2026 |
|---|---|---|
| State post (VALIDATED_DRAFT) | 5,823 B `196c3bf82e5ab24383498e5d37abeb3ed37a017cb0492c81d7ffa47d4f4a5083` | 5,992 B `a3c06fe2262f12a095a9f818b39fec846b99e376757b58ba5b11bf191390d63f` |
| State pre snapshot | 5,467 B `9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab` | 5,623 B `6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed` |
| `checkpoints/DRAFT_COMPLETE.json` | 3,715 B `8d0925ddea0e9953f0f4358a4236be76bbcc21d96e1043e0ecc9609b034dbfdc`; recorded `2026-12-26T18:43:42Z` | 3,865 B `ca2fcb24be66ad65077356e609d8f013089ec3f3793c9f45a9c4772d5e9601ea`; recorded `2026-12-26T18:41:50Z` |
| Stage report `stage-validation-post-build-v2-*.json` | 2,656 B `fca07ec7c1ce9c71b7f9e1792b62985c8637f6784c318a14d186bd77cfcaa6eb`; recorded `2026-12-26T18:09:52Z` | 2,782 B `6cbdf56e3ee9b8caa44bc4dae90a6d5ccf01f3bbedf0539bc2e18d0d96588b5b`; recorded `2026-12-26T17:55:57Z` |
| Advance review input `stage-reviews/reader-validation-advance-stage-*.json` | 937 B `0b074a841817b740b5a9192b66186a329cdd1e72d194302e3f7673394092506f` | 974 B `eaf288e5895fb74c57e572913920fce173123e460b6c58916dbc0f2ab41463a6` |
| Architecture approval | 674 B `55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065` | 700 B `472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54` |
| PDF | 380,581 B, 15 pp `ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b` | 748,333 B, 65 pp `347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93` |

- Both States: `VALIDATED_DRAFT`, `next_action stage:publication-candidate`, `terminal_reason null`, history length 8 with exact recorded appended row (commit `acde3d9f…`), `validation` provenance pointing at `DRAFT_COMPLETE.json` (SHA above), `publication_revalidation_provenance null`, Architecture approved / Preview pending with null Preview provenance. Historical `implementation.repository_commit_sha 48082356…` preserved. Computed current contract identity (from unchanged config/docs/schemas) exactly equals State, checkpoint, stage-report and receipt `current_tools.contract` for each route.
- Both `DRAFT_COMPLETE.json` files: from `DRAFT_COMPLETE` → `VALIDATED_DRAFT`, checkpoints `["validation"]`, implementation `acde3d9f…`, 7 artifacts, one `CORE_STAGE_CONTRACT` deterministic PASS review whose result path/SHA equals the stage report. Stage reports bind the exact **pre-advance** State hashes and current profile/implementation/contract; their seven artifact rows equal checkpoint rows. Review inputs contain the allowed five fields only, no `status`, result_path = stage report.
- Pre-state files `advance/inputs/{SP,W34}-before-state.json` and `advance/run-advance-stage-01/{SP,W34}-advance-pre-state.json` match the pre-state pins; post States match `run-evidence.json` and the machine. `advance` run-evidence final inventory equals current inventory above.
- All seven named artifacts per route (manuscript, source, PDF, quality bundle, semantic/visual reviews, Reader-Surface Gate) are regular nlink-1 files with exact bytes/modes/SHA pins. PDF log/digest trios match saved pins; `main.pdf.sha256` contains the exact PDF digest line and `main.log` contains the exact `Output written on main.pdf (15 pages, 380581 bytes)` / `(65 pages, 748333 bytes)` lines. Manuscript, semantic review, visual review and Gate self-digests were independently recomputed and match the machine. Reader-surface input, pre-TeX review, receipt file, Architecture and profile hashes also match.
- Approval authority: both `architecture-approval.json` are `APPROVED` and bind current exact Architecture, review-summary and attention bytes; `review-index.json`, `reviews/architecture-r1.json` and its approval copy match their pins. No `publication-preview-approval.json` exists. All approvals are immutable/unchanged; no new Gate decision exists or is requested here.

## Absent target slots (all six+ checked absent)

For each issue (`source_root` = `sources/<issue>`, `survey_root` = `surveys/weekly/2026-W34` or `surveys/special/efficient-llm-2026`):

- `sources/<issue>/publication/v2/publication-candidate-v2.json` — **absent** (canonical Candidate output).
- `sources/<issue>/orchestration/v2/checkpoints/VALIDATED_DRAFT.json` — **absent** (normal advance CLI writes it even though stage `checkpoints: []`).
- `sources/<issue>/gates/publication-preview-approval.json` — **absent** (Human Preview gate later).
- `sources/<issue>/orchestration/v2/acceptance-revision.guard.json` — **absent** (DM022 guard must stay absent).
- No new candidate-stage local review JSON or stage-validation report exists; existing files are prior-stage reports/reviews only. Parents of all targets are regular non-symlink directories (mode `0o775`). Worktree-wide filename search found zero `publication-candidate-v2.json`, `VALIDATED_DRAFT.json` or `publication-preview-approval.json`.

## Actual candidate interface map

### Stage plan and lifecycle contract

- `config/survey-production-v2.json` `orchestration.stage_plan.VALIDATED_DRAFT`: `LOCAL_SCRIPT`, handler `stage:publication-candidate`, validator `validate:publication-candidate`, version `2.0-rc1`, `handoff_required false`, `next_state RELEASE_CANDIDATE`, **`checkpoints: []`**, and exactly one configured artifact `publication-candidate` at `{source_root}/publication/v2/publication-candidate-v2.json`.
- `state_authority` paths: authoritative State `production-state.json`; checkpoints `orchestration/v2/checkpoints`; architecture approval `gates/architecture-approval.json`; publication preview approval `gates/publication-preview-approval.json`.
- `survey_stage_validation_v2.REQUIRED_CURRENT["VALIDATED_DRAFT"] = {"publication-candidate"}`. Both stage validation and advance-stage must receive **exactly one** `--artifact publication-candidate=…` row; extra artifacts fail (stage validation `_current_artifacts` rejects extras; advance checkpoint/report artifact-map comparison fails). Prior seven DRAFT_COMPLETE artifacts are loaded internally from the validation checkpoint.
- Normal `advance-stage` still writes canonical `sources/<issue>/orchestration/v2/checkpoints/VALIDATED_DRAFT.json` (path derives from current lifecycle), whose schema permits `checkpoints: []`. Because the stage checkpoint list is empty, the successor State does **not** mark a new machine checkpoint or add `checkpoint_provenance` for `VALIDATED_DRAFT`; validation provenance remains on `DRAFT_COMPLETE.json`. After advance: `lifecycle_state RELEASE_CANDIDATE`, history length 9 with appended `VALIDATED_DRAFT → RELEASE_CANDIDATE`, `next_action PUBLICATION_PREVIEW`, `terminal_reason HUMAN_GATE_REACHED` (derived because `gate_at_state.RELEASE_CANDIDATE = PUBLICATION_PREVIEW` and Preview is pending). No freeze/release slot is touched.

### Candidate builder — library only (no CLI)

`scripts.survey_publication_v2.build_candidate(repo_root, issue_id, publication_profile, reader_manuscript_path, source_path, pdf_path, page_count, quality_bundle_path, semantic_review_path, visual_review_path, output_path, *, renewal_source_proof_ref=None, state_path=None) -> Path`

- Pass `repo_root=candidate-work` (or absolute repo root), issue id, publication profile (`WEEKLY_MAGAZINE` / `LONGFORM_SPECIAL`), exact seven-artifact inputs, `page_count` **15 (W34) / 65 (SP)**, canonical `output_path` `sources/<issue>/publication/v2/publication-candidate-v2.json`, and preferably exact `state_path=sources/<issue>/production-state.json`; omit `renewal_source_proof_ref` (canonical mode, State pointer null). If `state_path` omitted it derives canonical State from the manuscript's bound Profile/source_root.
- Validates manuscript, quality bundle (`REPOSITORY_FILE` PDF, `actions_artifact null`), both post-render reviews (including exact PDF page count), exact source/PDF/manuscript bindings and Profile equality; computes `status READY_FOR_PUBLICATION_PREVIEW` and `candidate_sha256` base digest; schema-validates; performs DM022 READY entry + prepublish calls. Output uses `_write_immutable`: existing identical JSON returns, divergent existing refuses (currently absent; preflight should still require absent). It writes only `output_path` (parent exists).
- No CLI/main; future runner must use a bounded external adapter importing the module with CWD=candidate-work/PYTHONPATH, not a runtime edit.

### Stage validation CLI

From `candidate-work` (recommended env: `PYTHONPATH=.`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONUSERBASE=/home/eariver/.local`):

```
python3 -B -m scripts.survey_stage_validation_v2 \
  --repo-root <candidate-work> --config config/survey-production-v2.json \
  --state sources/<issue>/production-state.json \
  --artifact publication-candidate=sources/<issue>/publication/v2/publication-candidate-v2.json \
  --output sources/<issue>/orchestration/v2/stage-validation/<new-unique-absent-report>.json \
  [--recorded-at <UTC with explicit offset/Z>]
```

- No `--implementation-sha` argument; `validate_stage` resolves `implementation_commit_sha` via internal `git rev-parse HEAD` (must be `acde3d9f…`). `--recorded-at` optional; omitted uses execution-time UTC, supplied value is parsed as instant and serialized canonical UTC.
- `--output` must be absent; prechecks lexical/parent aliases and symlinks, exclusively creates the report, performs post-write readback; failed owned report is preserved (no auto cleanup). It writes **only** the report (parent exists). It validates State, DM022 READY entry+prepublish, prior PREARCH checkpoint + prior artifact hashes, Candidate/manuscript/bundle/both reviews, and calls `validate_reader_surface_gate` which replays the generated receipt/derivation (and internally invokes Git checks); no State/checkpoint/artifact writes. Terminal `HUMAN_GATE_REACHED` is refused, so do not rerun at RELEASE_CANDIDATE while awaiting Preview.
- Report fields: `CORE_STAGE_CONTRACT`, `PASS`, issue, `from_state VALIDATED_DRAFT`, `to_state RELEASE_CANDIDATE`, `production_state` (exact pre-advance State), `production_profile`, `implementation_commit_sha`, computed current `contract`, artifacts `[publication-candidate]`, `recorded_at`.

### Advance-stage CLI

```
python3 -B -m scripts.survey_agent_control_v2 \
  --repo-root <candidate-work> --config config/survey-production-v2.json \
  advance-stage --state sources/<issue>/production-state.json \
  --artifact publication-candidate=sources/<issue>/publication/v2/publication-candidate-v2.json \
  --reviews <new repo-local reviews JSON> --summary "<nonempty>" \
  [--recorded-at <UTC with explicit offset/Z>] [--implementation-sha <40-hex>]
```

- `--reviews` is required in practice (empty reviews fail). A fresh review JSON must be installed **inside candidate-work** (repo-local; `load_json_strict_abs` refuses outside paths), exclusively, with exactly `{"reviews":[{"check_id":"CORE_STAGE_CONTRACT","kind":"DETERMINISTIC","executor":"…","evidence":"…","result_path":"sources/<issue>/orchestration/v2/stage-validation/<report>.json"}]}` — only those five row fields, **no `status`**; `result_path` must be the exact stage report. Use a new unique filename; existing old `reader-validation-advance-stage-*.json` files are prior-stage inputs and must not be reused/overwritten.
- Omit `--recorded-at` to let the normal CLI record its own execution UTC (prior reviewed pattern); if supplied it must be an explicit-offset/Z instant, canonicalized to UTC. `--implementation-sha` is optional and must match actual Git HEAD (advance also resolves HEAD via Git internally); no override is needed.
- CLI writes canonical `sources/<issue>/orchestration/v2/checkpoints/VALIDATED_DRAFT.json` (refuses divergent existing, accepts identical existing) and updates `production-state.json` after state validation/readiness. No write rollback: checkpoint partial remains if State write fails; preserve partials. CLI stdout reports state, checkpoint, lifecycle_state, next_action, terminal_reason. It does not create the review JSON itself (external adapter/supervisor does; no caller status).

### Gate boundary, authority and reachability notes

- Publication Preview is a Human Gate at **RELEASE_CANDIDATE**, not VALIDATED_DRAFT. Candidate assembly must not call `approve-publication-preview`, create preview approval or claim Preview approval. `approve-publication-preview` requires State RELEASE_CANDIDATE + pending Preview and writes `gates/publication-preview-approval.json`/State; that is a later, separate Human-authorized step. Current Preview pending/provenance null and approval file absent must be preserved.
- Architecture approval is active against current architecture/review/attention bytes (pins verified); no new Human/Architecture authority is needed for candidate assembly. No network, Production, reconstruct readback, re-render or regeneration is needed: all source/PDF/review/Gate/profile/approval inputs are live and exact in candidate-work.
- Stage validation/Gate receipt replay/advance invoke Git subprocesses internally (`rev-parse HEAD`, `cat-file`, `merge-base`, `diff`, `ls-files`, `show`) to verify tool/HEAD `acde3d9f…`, clean control paths and closure. Operator Git commands remain prohibited; no Git query was run here. Existing `.git/HEAD` file is `acde3d9f…` and DB inventory/index match pins; refs/reachability/cleanliness were not re-queried and must be checked only by the normal supervised runtime operation when separately authorized. Runtime/source/config edits would break receipt replay/contract pins.

### PREARCH repeated-call cost and likely blockers/risks

- Both States are PREARCH (`checkpoints` evidence/materiality/completeness share one research record path/SHA; no active guard). Every normal mutating readiness call performs full completion verification (guard absence + full completion/retained graph/slot checks).
- Minimum full PREARCH readiness calls per route across this candidate unit: **2** in `build_candidate` (entry + prepublish) + **2** in stage validation (entry + prepublish) + **4** in `advance-stage` (checkpoint build entry/prepublish + advance entry/prepublish) = **8**. Additional strict `validate_agent_state`/prior PREARCH checkpoint proof calls occur in stage validation (1) and advance (3), plus prior artifact hashing and one full generated-receipt Gate replay in stage validation. Prior saved advance for W34 took 600 s and stage validation 437 s (within 1200 s); this unit repeats comparable/heavy work. Use serial low-priority supervised children with 1200 s deadline, no redundant prevalidation and no retry; exact new timing is unmeasured here.
- Concrete contract traps: stage checkpoints list is empty yet `VALIDATED_DRAFT.json` is written and absent before; only one artifact allowed in stage validation/advance; report/checkpoint must bind the pre-advance State and actual Git HEAD; review JSON must be repo-local without caller `status`; report/checkpoint/State target writes are not rolled back on partial failure; candidate builder's `_write_immutable` tolerates identical existing file (preflight absence still required). Candidate build/regulation also requires runtime `pypdf` exact page validation via existing review validation (15/65) and unchanged runtime/config closure for receipt replay.
- No actual correctness blocker was found in live inputs or absent slots. Unmeasured operational risks are the repeated PREARCH readiness cost/timeout and internal Git/receipt replay assumptions; preserve failures/partials and stop on unexpected failure. No candidate operation was started; dispatch awaits separate Human continuation/preparation per closeout §4.

## Limits and preserved deviations

- Read-only stdlib filesystem/JSON/hash/zlib inspection only; no Git commands (including status/readback), no project imports, no runner/CLI execution, no network, no installs, no subagents, no runtime edits. Point-in-time recomputation matches recorded pins; no continuous no-drift/crash-atomicity/global-CAS claim. No semantic/editorial/visual/quality re-review; page counts rely on saved strict-pypdf/machine pins corroborated by exact log Output lines and digest files (pypdf not imported).
- Full inventory/hash and final pin verification ran serial under `nice +10` and `RLIMIT_AS` 4 GiB. Some early small read-only JSON/shell metadata reads were not explicitly wrapped that way. Two local standard-library verification drafts failed in-process on a wrong filename and an absent optional key before writing any file or emitting a result; the corrected final check produced no actual pin mismatches (only key-name normalization `count`/`files`, `dir_count`/`dirs` when comparing run-evidence to the independent machine). No project operation was attempted or retried.
- Existing [reader-validation closeout](../rephase-1-reader-validation-20261226/astra-closeout-resolution.md) and [independent terminal review](../rephase-1-reader-validation-20261226/independent-terminal.md) qualifications remain in force; this entry adds no approval, audit, Production or ordinary Git authority.
