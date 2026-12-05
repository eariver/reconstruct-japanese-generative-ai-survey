# Independent SP-v3 recheck — GO_FOR_EXACT_SP_APPROVAL (pre-writer, docs-only)

Scope: root §5 + v3 `approval-exec-SP-v3/{parent_approval_sp.py 32895B,data_preflight_sp.py 13327B,plan-SP.json,plan-SP.md,machine-SP.json}` + actual `data-preflight-SP-v3-01` exit 0. Old v2 + prior `independent-approval-plan-review.md/machine.json` (CHANGES_REQUIRED) preserved untouched. No project import/runtime/mutator/test/network/Git writes/reconstruct Git/subagents. Stdlib hash/JSON/source read only; reused read source/context, no broad audit. Genuine Human input already authorized (`human-decision.md`「承認します、続行してください。」both editions, 2454 not f835); no new semantic decision.

## v2 findings closed

1. **Guard bound before import:** both v3 files parse `--plan` via stdlib, `hashlib.sha256` guard file vs `plan.guard_sha256/bytes`, exit 2 on drift, only then `sys.path.insert` + `import content_guard`. Plan pins `guard_path/sha256/bytes`.
2. **Full byte/mode + exact45 + cross-checks:** pre saves full worktree byte/blob/mode vs tree + source776 + memo, `absent==exact45 set` vs `git-only-retained-inventory` (45 path/mode/oid, `lexists` false) pre and post; plan-vs-indep head/tree/parent/total/distinct/remaining45, `timeout_sec==1200`, 2 branches cand+bare, tracking `==HEAD`, `retained-source/deaa` in bare, origin `==sibling bare`, config saved. Post re-walks every non-allowed file (byte/blob/mode + `pre_inv` equality), W34 bytes identical still pending, HEAD/refs/config unchanged, source776 covered. Extra-only walk removed.
3. **W34/source/control unchanged:** W34 pre bytes saved + pending checked, post `w34_post==pre_w34_bytes` fail-closed; SP State exact 4 keys (`human_gates/provenance/next_action/terminal_reason`) + nested/architecture approved/preview pending/`stage:drafting-synthesis`/`null`, `target_gate` stays `ARCHITECTURE_REVIEW`, `history` 6 + all other top keys exact.
4. **Canonical/record/index + time normalized:** canonical bytes `==` snapshot; approval `by/ref` + `reviewed_at` normalized + 3 hashes `==pre`; record `by/ref/time` normalized + `gate/rev1/APPROVED/2454/nulls` + `reviewed_state==pre-State` + ordered 3 artifact name/path/sha `==pre` + `approval==snapshot`; index single row path/sha binding. Time is dashed `datetime.now(timezone.utc).isoformat(seconds).Z` captured once, `norm_utc` stdlib (dashed+compact accepted, no `core` import, no raw `compact==dashed`, no chat timestamp).

CLI all strings `-m scripts.survey_human_gate_v2 … --expected-revision "1" … --reviewed-at <dashed> … 2454`, module hash proved, 1200s owned PG TERM5/KILL/reap, exclusive `raw-approval-SP` (absent confirmed), child rc vs post separate (10/timeout/exit vs 8/postfail), partial preserved no retry/cleanup. Preflight separate raw, never consumes real marker, `real_raw` absent preflight enforced. No `scripts` imports, no fake payload.

## Data-preflight actual

`data-preflight-SP-v3-01` 131 files, no `failure.txt`/`exception.txt`, `summary.json` `{issue SP, head 2454…, tree a5483f43…, exact45 45, memo_ok true, outputs_absent true}` SHA `6942092b0e55ca8e0dd08f09a9eb8978f7554c91f112f01cbcc08346ebf1c088`, exit 0 recorded in `machine-SP.json`. `raw-approval-SP` absent — no approval child yet, v2 never executed.

## Verdict

**GO_FOR_EXACT_SP_APPROVAL** scoped strictly to v3 mechanical pins + plan (below). Retains prior v2 CHANGES_REQUIRED as history. Root may dispatch single SP actual API once, then record real results; W34 separate later. Remaining limits: isolated rehearsal only (not Production/R4/adoption/publication-preview approval), source776/145 + 12347/30921-omission bounds unchanged, no commit/push yet.

Tool: `apply_patch` unavailable; used `write` for new files only, no author/root edits, scratch only stdlib reads (no `/tmp/opencode` writes needed).
