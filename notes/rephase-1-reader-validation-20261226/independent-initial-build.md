# Independent initial-build review — 2026-12-26

Read-only independent review per AGENTS §3 of the prepared initial-build plan/pins, coverage-v2/W34.json and coverage-v3/SP.json (three wording fixes), quality measurement script/results, API interfaces and baseline in `.rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work` (acde3d9f; baseline `6983b887…` worktree / `1ee96884…` Git / index `7ecf6296…`). No project import/execution, Git command, network, subagent or runtime edit; only this file written.

## Verdict: CHANGES_REQUIRED — no independent confirmation issued

## Blocking fact

- `initial-build/code/build_adapter.py` cannot execute the planned W34 steps. `_verify_quality_doc` (`build_adapter.py:199-209`) unconditionally calls `_check_quality_environment`, requiring `measurement_environment`; `_verify_existing_w34_subject` (`build_adapter.py:212-234`) passes the preserved canonical `sources/2026-W34/publication/v2/quality/subject-entity-property-binding.json` (14,700 B, `294cd00e…`) through that helper. That actual file's top-level keys are exactly `bindings, check_id, cited_discovery_count, issue_id, schema_version, status` — it has no `measurement_environment`. Therefore `action_install_results("2026-W34")` (`:290`) and `action_build_bundle("2026-W34")` (`:404`) raise `RuntimeError: existing W34 subject result measurement_environment missing` before writing W34 outputs, after the three SP steps have already written their six files; with `retry_allowed:false` the six-step plan cannot complete.

All other reviewed pins/checks (plan/adapter/supervisor/quality/coverage pins, transfer-post baseline, target absence, preserved pins, 317 result input refs, coverage exact pairs/SP locations/lexical scan, real PASS predicates, API signatures and readback controls) had no additional blocking finding. Repair the old-W34-subject verification path (do not apply the new-result measurement-environment predicate to the preserved legacy result) and re-review before dispatch.
