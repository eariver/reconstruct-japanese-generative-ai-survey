# Closeout doc check — bounded author verification (docs-only)

2026-12-05. Author doc-check only. Final independent documentary binding
follows these files/checks and is recorded in the final retention review/machine;
nothing here preclaims it.

## 1. Links

- Checked relative links in `draft-continuation-plan.md`,
  `closeout-evidence-index.md`, `outputs/architecture-approval-004269fb/README.md`.
- Result: 0 broken (all `snapshot/<original-path>`, packet, assessment,
  old `outputs/architecture-review-2454e54e/` targets resolve).
- New display links old pre-approval pack as unchanged display reference only;
  no `github/blob/2454` or `github/blob/004269` links created.

## 2. Counts

- New display `outputs/architecture-approval-004269fb/`: 11 files, 18965B
  (2 State + 8 Gate + 1 memo). `export-manifest.json` counts
  `{total 11, states 2, gates 8, memo 1, bytes 18965}` match filesystem.
- `verification-report-machine.json`: `verified_files 11`,
  `total_bytes 18965`, `all_bytes_oid_sha_size_mode_match true`,
  `no_extra_in_snapshot true`.
- Old pre-approval `outputs/architecture-review-2454e54e/` (75 files) untouched.
- No extra 5k files; no full code bundle.

## 3. Schema citation

- Compact input envelope cited as exactly
  `{schema_version, issue_id, draft_version, runner, packages, synthesis}`
  with `schema_version 2.0-rc1`; runner exactly
  `{provider, model, invocation, generated_at, run_reference}`.
  Matches `run_drafting_synthesis_v2_interactive.py` lines 200/202 and
  `survey_drafting_v2_base.py` runner checks (~982–991, ~1175–1185).
- Per-package `{package_id, headline, deck, deck_discovery_ids, blocks}`,
  `ref_mode` values, exact-once `citation_refs` resolution, single final
  empty-placement synthesis rule — all cited from checked source, no dummy
  execution inputs or fake `AGENT_PASS`.
- W34 5 pkgs / SELECTED 45 / must 10; SP 9 pkgs / SELECTED 130 /
  obligations 15 (O01–O15 mapping) cited from approved `architecture-v2.json`
  + `candidate-selection-v2.json` summaries. No HOLD promotion.
- Global CLI cited as `python3 -m scripts.survey_agent_control_v2 --repo-root
  <abs> <subcommand> --state …` (`--repo-root` BEFORE subcommand), per
  `survey_agent_control_v2.py` parser. No other CLI shape claimed.

## 4. Scope

- Docs/export only. No runtime writers/imports/tests, no State/ref/config
  modifications, no source/worktree old bound docs changed.
- Source Git read-only (`GIT_NO_LAZY_FETCH=1`, explicit `--git-dir` isolated
  bare, no reconstruct Git/network). Scratch only `/tmp/opencode`.
  No subagents, no index/Git writes.
- Prepend-only edits to packet README, AGENTS.md, handoff, implementation-plan,
  completion-roadmap, restart-context. Root README link left for root.
- `apply_patch` unavailable in prior worker reports; used `write`/`edit` +
  stdlib fresh read-only Git subprocess (disclosed).

## 5. Exact 11-copy source check (against mechanical pins)

- Pins taken from `independent-both-approval-review-machine.json`
  `retention_footprint_11` (no handwritten constants).
- For each of the 11 paths: `git show 004269:<path>` bytes == expected bytes,
  SHA256 == expected SHA, `ls-tree` OID/mode == copy OID/mode,
  copy bytes == original bytes. All 11 `original_matches_machine` and
  `copy_matches_original` true (see `export-manifest.json` /
  `verification-report-machine.json` rows).
- Any unexpected error policy: STOP and preserve partials, no delete/rerun —
  not triggered (all 11 OK first pass). No old files overwritten, no refetch.

## 6. Findings

- PASS (bounded author check, 2026-12-05 first pass): links 0 bad, counts 11/18965 exact,
  schema/scope citations match checked source, 11 copies byte/OID/mode/SHA
  exact, old exports/packets byte-exact preserved.
- No next-unit runtime. Final independent document binding later, not preclaimed.

## 7. Correction recheck addendum (root-edited current docs only, no source/runtime/Git rerun)

- Root changed ONLY current unbound docs after the first pass; this addendum
  rechecks those changed docs and new links only. Prior §6 claim is preserved
  as history and is not transferred as a fresh PASS over the corrected docs.
- Root `README.md`: new approved-result link
  (`outputs/architecture-approval-004269fb/README.md`) resolves; assessment and
  next-Draft-plan links resolve; old-75 pack links resolve. Old 75 copies are
  now explicitly qualified as pre-approval bytes (pending State text is the
  bytes at review time); reviewed snapshot / result commit / reconstruct
  publication commit are stated as distinct. No `github/blob/2454` or
  `github/blob/004269` links. Recheck: all sampled root-README links resolve.
- Assessment `outputs/rephase-1-architecture-approval-assessment.md`: new
  11-export entry link, next-Draft-plan link and evidence-index link all
  resolve (8/8 links in the reading-order section). Approval/result/transport
  identities and SP 154.16s / W34 887.170s / readback 19.569s / 107.353s
  figures are restated unchanged from the bound record.
- Current draft guide (root-corrected, author file untouched by this recheck):
  block types now read `HEADING/PARAGRAPH/BULLET_LIST/TABLE/CLAIM_BOUNDARY/NOTE`
  (no `HEADLINE`); input archive is stated as created BY the normal writer as
  part of generation BEFORE validation/advance, with Git commit AFTER the
  completed stage; `core.write_json` no longer appears as a
  reader-authority producer fallback (supported reader derivation / semantic
  publication / build-receipt / manuscript-quality-Gate operations with real
  predicates instead). All three corrections verified present by text search.
- Root closeout §5 new bullet (author check miss) is present: it discloses that
  the author doc-check had not caught those guidance errors and requires final
  binding to inspect the corrected guide rather than transfer the initial
  blanket source-match claim. This addendum is that re-inspection at author
  scope; final independent binding remains separate.
- Roles / Commit Point re-verified on current docs: SP 15 obligations
  (O01–O15 mapping) unchanged and active; General may propose bounded
  source-grounded prose, root owns substantive judgment, separate
  author-independent review required; ordinary reconstruct commit/push stays
  Human-owned and separately handled; no auto-Draft execution and no
  re-approval in this unit (assessment "Commit Point", closeout §§4/6 stop
  before actual Draft exec).

## 8. Refreshed final doc inventory (mechanical, self-hash excluded)

- New display still 11 files / 18965B (2 State + 8 Gate + 1 memo); every copy
  re-hashed against `export-manifest.json` mechanical rows (no handwritten
  constants): all bytes + SHA256 match, manifest `counts` and
  `verification-report-machine.json` (`verified_files 11`, `total_bytes 18965`,
  `all_bytes_oid_sha_size_mode_match true`, `no_extra_in_snapshot true`)
  unchanged. Remaining binding rows are reused, not recomputed.
- Old pre-approval pack unchanged: `snapshot/` still 75 files; top-level
  display files intact (81 present files total including snapshot).
- This checker update touches ONLY `closeout-check.md` + 
  `closeout-check-machine.json`. No old packet/reviews/source/State/export
  payload edits; no subagents/commit/push/network; scratch `/tmp/opencode`
  only. `apply_patch` preferred; fallback disclosed if unavailable.

## 9. Current verdict

- BOUNDED_AUTHOR_DOC_CHECK_PASS (correction recheck): changed-doc links 0 bad,
  guide corrections present, roles/CommitPoint/no-auto-Draft confirmed,
  11 export bytes untouched, old 75 unchanged.
- Provider/model/invocation/time truthfulness note (report only, guide NOT
  edited per instruction): the corrected guide requires the exact 5-field
  runner with timezone-aware `generated_at` and no fake `AGENT_PASS`/dummy
  inputs, but does not add one explicit sentence that provider/model/invocation
  must record the actual execution agent identity and `generated_at` the
  actual wall time (no invented or backdated run identity). Consistent with this
  unit's own recording-UTC-vs-chat-time discipline; root to decide whether to
  add it. Final independent binding next, separate.

Tool: `apply_patch` unavailable; used `write` for new doc-only files (disclosed).
