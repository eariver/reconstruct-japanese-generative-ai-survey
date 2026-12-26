# Source sequence preparation v2 — source-operation-v2

**Status: `SOURCE_OPERATION_V2_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH`.** Plan/DATA-only revision of §4 per §5 and `independent-source-plan.md`; no review reinstall, no child, no execute, no Git command, no project import/writer, no network/subagents. Existing `source-operation/` evidence preserved byte-exact.

## §5 fix — separate review digests in both domains

- `review_file_sha256` (physical review file bytes SHA256) and `review_self_sha256` (review JSON internal self-digest over all fields except `review_sha256`) are now separate fields in `review_bindings`, both readback steps' `stdout_spec.fixed`/types, both `readback_binding`s, generated child code, and supervisor post validation.
- SP: `review_file_sha256 = b4e26a0e70e93428a9625c3b47c9006fd6e7936f2ec4c1ae339edd6e289176f1`; `review_self_sha256 = 24fb55821187c014e5348b2382e2097e4702139de4be3b45c350f0d0c67e1542`.
- W34: `review_file_sha256 = f2e97dc28c93e819d552f4e37e0e54a1a934bd3df8372ebd437c59565141a195`; `review_self_sha256 = da3b0d6cd25ecbb8d8b86cae902b38a39052996464b1ba1d210ba180682909dd`.
- Child readback code now checks: `review['review_sha256'] == review_self_sha256`; `sha256_file(review_path) == review_file_sha256`; `receipt['semantic_review'] == {'path': review_rel, 'sha256': review_file_sha256}`; output emits both fields explicitly. Supervisor post validation checks actual review file SHA against file digest, actual JSON self-digest recompute/value against self digest, and receipt/readback binding domains independently.
- Plan/DATA pin/check both domains separately; no ambiguous `review_sha256` output field remains in readback specs/bindings.

## Files and hashes

- `code/source_planner.py` 61,320 B `ca5996c685e0de4ec0624f5202f68549412a0e3dec3f4fd5b8186dc2a6f2c90f`.
- `code/source_supervisor.py` 53,462 B `ee776428e0bbfa20e01fdaf6ac2338a599ae2819cda6a8c400d5b4f9f6c76f66`; reuses exact 10 pinned v5 helper blocks from reviewed `sp-operation-v2` (`a7f35c64…`) / v5 source (`d410ad5a…`); self-check passed (`v5_blocks_verified`, `old_runner_functions_absent`).
- `plan.json` 64,073 B `1f94e2dff6443ad4c6b6a50f73fe04af5a428822c6f3458b900495d6425adbee`: operation `run-source-01`, scope `SOURCE_SEQUENCE_SP_THEN_W34`, status `PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH`, run dir fresh `source-operation-v2/run-source-01`, scratch `/tmp/opencode/reader-source-r3-source-run-source-01`.
- `data-preflight-source.json` 23,553 B `0cbc165307acaf430bfbf9e95e4858c396205efdd5a337d5be90107b4681550f`: `DATA_PREFLIGHT_PASS`, executor self-check passed, copy/Git pre-post unchanged, `markers_created: []`, `children_launched: []`, `project_imports: []`, `real_writer_executed: false`.
- Baseline (unchanged post-review copy): worktree 12,365 files / 276 dirs / 350,468,565 B, inventory `5ab4b88c…`, content `9b22c0fa…`, dirs `57d5af99…`, nodes `1952f08c…`; Git 3,897 files / 279 dirs / 84,020,076 B, inventory `9cc84856…`, content `94353275…`, index `c2b63385…`. `review-install-delta.json` is byte-identical copy (`13,052 B` `51a369a7…`); no reinstall performed.

## Sequence (unchanged additions/modes/stdout after domain fix)

SP_SOURCE (5 files `0o644`, 3 dirs `0o775`) → SP_RECEIPT_READBACK (no writes; explicit review reload + Longform `validate_receipt`, both digest domains) → W34_SOURCE (6 files `0o664`, 3 dirs `0o775`) → W34_RECEIPT_READBACK (no writes; explicit review reload + Weekly `validate_receipt`, both digest domains). Per-step DATA → exclusive marker → REAL preflight → pinned v5 owned-group child (`python3 -B -c`, cwd exact candidate, 1200 s/5 s) → post checks chained from exact previous verified post; raw logs/records/failures retained; no retry/cleanup; no PDF/State transition.

## Preserved restrictions

Old `source-operation/` files remain byte-exact (README 7,425 B `8d9d8bff…`; planner 59,727 B `dbee4ed4…`; supervisor 52,876 B `9f6d2108…`; plan 62,294 B `4bacc792…`; data 23,062 B `80684db5…`; review delta 13,052 B `51a369a7…`). No confirmation, marker, run dir, refusal, or pycache exists in v2; copy and reviews untouched; no Git/network/subagent/project-import/writer action.
