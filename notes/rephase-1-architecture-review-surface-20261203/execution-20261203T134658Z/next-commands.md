# Intended snapshot paths + next minimal commands + read-only validation composition (PROPOSED, not executed)

## Intended snapshot paths (safe regular files only)
- Source `776`: exact manifest scope `689+87`, modes `775×100644->0o664 +1×100755->0o775`, no sparse-absent deletions, no unrelated `bulk31466`/`runtime-TeX`/`__pycache__` add. Staged file set = inventoried `776` + explicit closure below + review DATA below; no blind `git add -A`.
- Closure (active, ref-bound): per-edition `production-state.json` (6-row `480/480/480/e84/deaa/deaa`), `production-profile.json`, `config/survey-production-v2.json` (+ `gate_inputs`/`gate_at_state`/`state_authority`), `orchestration/v2/checkpoints/{ISSUE_INITIALIZED,DISCOVERY_COLLECTED,EVIDENCE_REVIEWED,SELECTION_COMPLETE}.json`, same-record triplet `research/v2/acceptance-revisions/*/checkpoint/record.json`, PREARCH `record.json` + `evidence-accepted.json` + `materiality-ledger.json` + `profile-completeness.json` + `edition-views-accepted.json` + `completion/cleanup-completion.json`, retained State `COPY`, `LOW.check_supersession_record_from_paths` 4-path chain, true root/effective `Discovery/Screening/X/supplement` Raw, `tasks/results/cards`, edition `Views`, `Materiality Ledger`, `Completeness`, `7+7` products (matrix/selection/architecture/summary/attention/input/audit per edition), current dossier `R2 + supplement`. Inactive history (old `e59/d591/author/shadow`, `SP v5/v7` wrapper FAIL raw, `packaging v1` loss, `terminal v1` snapshot) may be retained labelled `retained-history/` but never adopted as active.
- Review DATA (byteexact, `review-data-mapping.json` 28 entries, no new authorship/fake authority/circular future SHA): `review-data-retained/<originalpath>` e.g. `review-data-retained/notes/rephase-1-selection-architecture-resume-20261117/w34-substantive-review-r2.md` etc. (full list + `sha256/bytes` in mapping JSON). Files copied are exact retained evidence, not reauthored findings; future packet presentation can bind actual snapshot SHA without circular commit reference. Do not guess future reviewed SHA in content.

## Next minimal commands (after root authorizes sequence; isolated copy only)
```bash
# 0. cwd=/home/eariver/git/reconstruct-japanese-generative-ai-survey, explicit paths, no reconstruct Git
# 1. seeded bare (see bare-strategy.md):
git init --bare .rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/review-origin.git
cp -a .rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work/.git/objects/* .rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/review-origin.git/objects/
cp -a .rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work/.git/refs/* .rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/review-origin.git/refs/
cp .rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work/.git/shallow .rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/review-origin.git/shallow
# 2. repo-local review DATA copy (byteexact per mapping):
# python stdlib shutil.copy2 per mapping entry SRC->DST/review-data-retained/... (no reauthorship)
# 3. explicit snapshot add (safe set only, no sparse deletions):
GIT_NO_LAZY_FETCH=1 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null git --git-dir=.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work/.git --work-tree=.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work add <explicit 776+closure+review-data paths>
# 4. meaningful snapshot commit (normal hooks, process-scoped identity, no empty/amend/force/bypass):
GIT_NO_LAZY_FETCH=1 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null git --git-dir=... --work-tree=... commit -m "Architecture Human-review surface: deaa terminal + closure + dossier (rehearsal, no approval)"
# 5. origin config in NEW copy only + actual push (never reconstruct origin):
GIT_NO_LAZY_FETCH=1 ... git --git-dir=... config remote.origin.url <abs-bare-path>
GIT_NO_LAZY_FETCH=1 ... git --git-dir=... push origin weekly/2026-W34-v2-work special/efficient-llm-2026-work
```

## Read-only project validation composition (pending State only, no approval writers)
- No `record_architecture_approval` (`survey_human_gate_v2.py:702-767`), no lower-level `agent.approve_architecture`, no `request-changes`, no `drafting.validate_architecture_approval` as passing probe on pending Human.
- Use pending/durable read-only predicates only, each child with explicit `argv/cwd/env/source/snapshot` binding, `1200s` monotonic timeout, owned process group `TERM5/KILL/wait/reap`, saved `stdout/stderr/PID/UTC/wall/numeric exit`, post `material/source/State` unchanged checks. No new harness/framework.
- Composition (actual functions/signatures/sourcepaths in NEW copy):
  - `scripts/survey_human_gate_v2.py:83-96 _state_context(repo_root: Path, cfg: dict, state_path: Path)` → `agent.verify_agent_state_basis` + canonical State path.
  - `scripts/survey_human_gate_v2.py:454-458 _validate_gate_pending(state, gate)` only (pending `ARCHITECTURE_ESTABLISHED`), NOT `_current_pending_gate:461-506`, NOT `_validate_pending_gate_surface:1048-1094`, NOT `_require_expected_branch_head:579-606` (separate invalidation/operator path).
  - `scripts/survey_human_gate_v2.py:293-361 _reviewed_artifacts(repo_root, cfg, state, profile, gate)` → 1 State + exactly 3 `gate_inputs.ARCHITECTURE_REVIEW` = minimum-4.
  - `scripts/survey_human_gate_v2.py:528-539 _require_review_commit(repo_root, commit_sha)` (`cat-file -e <sha>^{commit}`) + `:542-551 _require_review_commit_reachable` via `:554-576 _work_branch_ref` (`refs/remotes/origin/<work_branch>` if origin configured else `refs/heads/<branch>`) + `:608-648 _committed_file_bytes` exact State+3 equality → durable existence+reachability+bytes.
  - `agent.validate_agent_state` → `_validate_checkpoint_record` + `_validate_core_stage_report` + `resolve_active_research_four_refs` (typed PREARCH four refs, not inactive canonical filenames), `review_attention.validate_attention`, DM022 `require_research_operation_ready` at entry/prepublish.
  - `config/survey-production-v2.json:223-280,403-415` (`gate_inputs`/`gate_at_state`/`state_authority`), `agent` control `919-1070,2377-2463`, `production` `718-890`.
- Later execution: `SP ~150/151/105s`, `W34 ~868/869/603s` within `1200s` per edition observed before; no speedup claim. Failed preflight/import/child/deadline/postcheck returns to root, no auto-retry/extension. Read-only composition must not replace validators with hashes/stubs/caller PASS.

Tool disclosure: `apply_patch` unavailable in prior units, used `edit`/`write` docs-only here; no tests/import/Git/network/active source edits/subagents. Scratch `/tmp/opencode` + new runtime/packet only. Stop before genuine Human decision.
