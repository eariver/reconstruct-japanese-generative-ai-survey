# Independent final approval-retention review — both recorded & retained (read-only, no runtime)

Scope: root §10 authority. Result `004269fbf09510942c0c510ed467c3af1b6651d8`, tree `0b45d1fd10ef80b158546e0cd0b1c3b54ed9e7fc`, direct parent reviewed `2454e54e82d438d1398c863bfd9dd6e7bccd134a`. No mutation/replay/approval; read-only current candidate/bare Git via explicit `--git-dir`/env scrub/lazy-fetch-disabled/`OPTIONAL_LOCKS=0`; no reconstruct Git/Human readback/project imports/tests/validators/network/subagents.

## Preserved evidence (NEW packet copies, byte-exact)

`raw-retained-operation-final-20261205/` self-contained: `validate-SP-20261205T000000Z/` (229 files), `validate-W34-20261205T000000Z/` (229 files), `retention-precheck-20261205.py de31d9e5…`, `validate-state-wrapper.py 2cd17924…`, `result-sha/tree/parent.txt`, `retention-commit-msg.txt`, `RETAINED-MAPPING.json`. Counts + sampled `summary/real-argv/exit` hashes match `/tmp/opencode` originals; no old raw edited/deleted. Commit/push live outputs were tool-observed only with no saved raw — qualified honestly below, not reconstructed.

## Result commit (post-hoc read-only, not live witness)

- Body SHA `004269fb…`, tree `0b45d1fd…`, parent `2454…` (direct child), actor `OpenCode Rehearsal Operator <opencode-rehearsal@example.invalid>`; message genuine Human APPROVED both editions on reviewed 2454, delta 11, rehearsal-only.
- `diff --name-status 2454…004269fb…`: exactly 2M+9A = 11 paths from `independent-both-approval-review-machine.json` (2 States modified + 8 Gate new + 1 memo). `status --porcelain` clean. Committed `ls-tree` 12356, distinct 4157; physical worktree 12311; Git-only 45 absent on disk; source776 0 mismatches.
- 11 committed bytes == working bytes == prior both-machine pins: SP State `5227 12f404a7…`, W34 State `5084 e3fe8037…`, SP `700 472d89ba…` ×2 / `1605 fc842409…` / `388 03d06ca…`, W34 `674 55b39bc1…` ×2 / `1514 d2c3e5e1…` / `362 c33cd6a2…`, memo `2037 be9672a2…`.
- Both records still `reviewed_repository_commit_sha 2454…` (not result): SP `f8ca30cc…` + 3 arts `4af84ab…/d0092e13…/482f3c21…`, W34 `d858952e…` + 3 arts `9a76294e…/1b7f6076…/d68b5f31…`; `by Human Owner (chat approval)/ref memo/time` (SP `11:29:46Z`, W34 `11:50:57Z`), r1 APPROVED, canonical==snapshot, index binds actual record. Current States both `approved/pending/null/stage:drafting-synthesis`, `target ARCHITECTURE_REVIEW`, `lifecycle ARCHITECTURE_ESTABLISHED`.

## Refs / history limits

- Candidate + bare + tracking all fast-forward to `004269fb…` on both Profile branches; `retained-source/deaa` same; `2454…` reachable; `codex/rephase-candidate-recovery` untouched. Shallow at baseline `774dd39…`; 30921 sparse-historical omissions + 45 git-only retained per snapshot limits — old history partial, not full re-certification.

## Readbacks (operator-stored, verified read-only)

- `validate-SP …/summary.json`: HEAD `004269fb…`, `valid true`, exit 0, wall 19.569s, PID/PGID 3052246; argv `python3 -m scripts.survey_agent_control_v2 … validate-state --state sources/SP…`; env scrubbed (`PYTHONPATH=candidate`, `BYTECODE=1`, `GIT_*` scrubbed), deadline 1200, stdout `valid/lifecycle/next/terminal` exact.
- `validate-W34 …`: HEAD same, `valid true`, exit 0, wall 107.353s, PID/PGID 3052654; same CLI shape for W34 State. Before/after APPROVED content/State/ref comparisons per wrapper; postguards scope is read-only `validate-state`, not a new approval/stage advance. Independent did not supervise live execution — contents verified from preserved raw only.

## Capture gaps (honest)

- Commit/push: no saved subprocess raw; verified post-hoc (HEAD/refs/ancestry/diff/tree/bytes). No live commit/push witness claim.
- Validate runs + precheck: operator-executed; preserved byte-exact but not live-supervised. `retention-precheck` run output not saved (script only).
- No Draft/reader quality, R4, adoption, Production, or final document binding — separate after root closeout.

## Preserved history

SP observer defect (child 0 / wrapper 8 `dict_keys+list` + memo-union) remains resolved read-only, never retro PASS. Initial `target_gate→PUBLICATION_PREVIEW` false claim remains corrected (`ARCHITECTURE_REVIEW` unchanged).

## Verdict

**BOTH_ARCHITECTURE_APPROVALS_RECORDED_AND_RETAINED_NEXT_DRAFT_READY** — genuine both-Human approvals, exact 11-path retention, readbacks valid. Footprint: logical tree `12356` / physical `12311` (verify later). No Draft-complete/reader/R4/adoption/Production claim.

Tool: `apply_patch` unavailable; used `write` for new files, `cp -a` for binary-exact raw preservation (disclosed).

## FINAL-BINDING (documentary only, no new approval proof)

Scope: root §10 + closeout FULL 6 + operation FULL §§1–11 + human-decision + assessment + draft plan + evidence index + check/addendum + entry docs + root README link + export payload. No runtime/writer/validator/tests/network/subagents/Git writes; payloads unmodified. Prior verdict preserved above, not re-PASSed.

- Bound docs (mechanical bytes/SHA, self-hash excluded): closeout `12782 cca625c8…`, operation `24411 4a765bdb…`, human-decision `2037 be9672a2…`, assessment `3994 2a5c1e44…`, draft guide `9779 04369502…`, evidence-index `6959 132e0d36…`, check `8274 f6354cd4…` + machine `3798 5f46b959…`, packet README `2393 827f6950…`, handoff `111556 bcee0b15…`, impl-plan `80755 ce29be49…`, roadmap `45548 e5d6dcb1…`, export README `5762 8503a47a…`, export-manifest `6501 762708a4…`, verification-report-machine `6708 23a40a17…`.
- Guide narrow delta binds current `9779B 04369502…`: HEADING (no HEADLINE), writer archive BEFORE validation vs Git commit AFTER stage, no `core.write_json` authority fallback, ACTIVE typed PREARCH 4ref SP15 O01–O15, General-propose/Root-judge/separate-review, labels-not-proof, runner exact 5 fields. Author first-pass predates root provenance-note edit; addendum re-inspected via text search, no invisible re-pass.
- Display: new `11/18965B (2M9A)` vs old 75 unchanged (snapshot 75, pack 81 total; new pack 14 files). 11 copies bytes/SHA/OID match manifest rows + both-machine pins (fs umask 664 vs git 644 immaterial); verification `11/18965/all_match true/no_extra true`.
- Identities: reviewed Snapshot `2454e54e…` (not code source; code source `deaa75b0…`); result `004269fb…` tree `0b45d1fd…` direct parent 2454; reconstruct publication `f83504c5` distinct. Human chat timestamp unavailable; API recording UTC SP `11:29:46Z` / W34 `11:50:57Z`.
- Entry docs all CURRENT 2026-12-05 BOUNDED_AUTHOR_COMPLETE/NEXT_DRAFT_READY docs-only; root README new link + assessment 8/8 links resolve.
- Gaps (unchanged): commit/push tool-observed not live-saved raw; precheck stdout missing script-only; validation raws byte-exact preserved not live-supervised; shallow `774dd39` + 30921 omissions + 45 git-only partial history; SP observerFAIL-resolved-readonly never retroPASS; initial targetgate false claim corrected.
- No Draft artifact/publication approval/Production/R4/quality-adoption-savings; target/history unchanged next `stage:drafting-synthesis`; ordinary reconstruct commit/push NOT auto-granted; stop at Commit Point before actual Draft.

**BOUNDED_FINAL_BINDING_PASS_DOCS_ONLY**
