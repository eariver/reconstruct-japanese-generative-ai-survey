# Independent source plan review — 2026-12-25T19:xxZ

## Scope

Read-only review of `notes/rephase-1-reader-source-20261226/source-operation` and the prepared source sequence: plan, planner, supervisor, baseline-warm/review-install delta, data-preflight, actual source writers and validators, and actual post-review copy state. Used only stdlib `python3 -B` read-only inspection/hashing/AST; no Git commands, project imports/execution, network, subagents, runner, marker, child, or runtime writes. Only this report was written; no confirmation file was created.

## Verdict

**NOT CLEAN — BLOCKED; independent confirmation NOT issued.** Both receipt-readback child steps contain a deterministic review-digest mismatch and will fail after the SP full writer succeeds (so the advertised four-step sequence cannot complete).

## Blocking finding — review file SHA vs internal `review_sha256` conflated

Actual installed review files have two distinct digests:

- SP review: file SHA256 `b4e26a0e70e93428a9625c3b47c9006fd6e7936f2ec4c1ae339edd6e289176f1`; internal `review_sha256` `24fb55821187c014e5348b2382e2097e4702139de4be3b45c350f0d0c67e1542`.
- W34 review: file SHA256 `f2e97dc28c93e819d552f4e37e0e54a1a934bd3df8372ebd437c59565141a195`; internal `review_sha256` `da3b0d6cd25ecbb8d8b86cae902b38a39052996464b1ba1d210ba180682909dd`.

`load_and_validate_reader_surface_semantic_review` returns `"review_sha256": raw["review_sha256"]` — the internal self-digest, not the file bytes SHA (`survey_reader_surface_gate_v2.py:1187-1196`). Actual receipt builders store `semantic_review.sha256` as `sha256_file(review_path)` — the file SHA (`survey_longform_generated_v2.py:798`, `survey_weekly_derivation_v2.py:2739`).

The generated readback commands (`source_planner.py:446-472`, repeated in plan steps `SP_RECEIPT_READBACK` and `W34_RECEIPT_READBACK`) use both meanings interchangeably:

1. `review['review_sha256'] != sha_file(review_path)` and comparison to the file-SHA constant (`b4e26a…`/`f2e97d…`) always raises `SystemExit('review file sha mismatch')`: `24fb… != b4e26…` and `da3b… != f2e97d…`.
2. `receipt.get('semantic_review') != {'path': review_rel, 'sha256': review['review_sha256']}` compares the receipt’s file SHA (`b4e26…`/`f2e97d…`) against the internal digest (`24fb…`/`da3b…`), so it would raise `receipt semantic review bind mismatch` even if check 1 were removed.
3. `out['review_sha256'] = review['review_sha256']` emits the internal digest, while plan `stdout_spec.fixed.review_sha256` and `readback_binding.review_sha256` expect the file SHA; stdout validation/binding would fail too.

Consequence: SP full CLI can succeed and create its 5 files, then `SP_RECEIPT_READBACK` fails before producing valid stdout; the sequence stops (no retry) and W34 never runs. The readback code/plan must distinguish file SHA from the review record’s internal `review_sha256` consistently (and be re-pinned/confirmed).

## Verified clean apart from that blocker

- **Supervisor/v5 helper load:** `source_supervisor.py` 52,876 B `9f6d2108…`; all 10 pinned v5 block hashes match both v5 source (92,819 B `d410ad5a…`) and reviewed helper source (47,574 B `a7f35c…`); static AST self-check yields no forbidden old runner/helper names (`forbidden == []`); recorded executed self-check stdout 464 B `4bca4d7b…` reconstructs exactly. Plan/data-preflight pin supervisor/controller; no run/marker/child/refusal/confirmation exists.
- **Baseline/reader records:** actual post-review copy matches plan exactly: worktree 12,365 files / 276 dirs / 350,468,565 B, inventory `5ab4b88c…`, content `9b22c0fa…`, dirs `57d5af99…`, nodes `1952f08c…`; Git 3,897 files / 279 dirs / 84,020,076 B, inventory `9cc84856…`, content `94353275…`, index `c2b63385…`; all 17 preserved pins match; required baseline paths absent; two-review delta matches `review-install-delta.json`. Strict review object digests (`24fb…`/`da3b…`) and surfaces (`28b3b802…`/`f4f029ee…`) are internally valid.
- **Writer products/modes/stdout/dirs:** actual SP full branch creates exactly 5 files all `0o644` (`surveys/special/efficient-llm-2026/{main.tex,references.bib,jgaisurvey.sty}`, `sources/SP-efficient-llm-2026/publication/v2/{interactive-semantic-publication-input.json,validated-source-manifest.json}`) and exactly 3 new dirs `0o775` (`surveys`, `surveys/special`, `surveys/special/efficient-llm-2026`), with only `sources/SP-efficient-llm-2026/publication/v2` existing-dir metadata allowed. Actual W34 full branch creates exactly 6 files all `0o664` (3 survey files, publication archive/receipt, `quality/subject-entity-property-binding.json`) and 3 new dirs `0o775` (`surveys/weekly`, `surveys/weekly/2026-W34`, `sources/2026-W34/publication/v2/quality`); shared existing `surveys` (created by SP) and `sources/2026-W34/publication/v2` are correctly allowed existing-dir metadata changes. Writer stdout keys/types/fixed paths, SP/W34 archive canonical bytes (`647c6e61…`/`e4c8d970…`), style pin (`035645…`), subject fields/count constraints, and identifier-token rules all match actual scripts. Chained per-step DATA/marker/REAL/child/post structure and warmed-DB equality checks are sound; the sequence is blocked solely by the readback digest/field linkage above.
