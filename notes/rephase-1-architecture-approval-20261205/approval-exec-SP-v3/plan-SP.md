# SP approval executable v3 — packet-only, preflight only, no child yet

Authority: root §5 + independent `independent-approval-plan-review.md` CHANGES_REQUIRED. Preserve v2 directory untouched; this v3 fixes all 4 load-bearing + hardening, no cosmetic edit.

## Fixes vs v2

1. **Guard bound before import.** Both `parent_approval_sp.py` and `data_preflight_sp.py` parse `--plan`, load JSON via stdlib, `hashlib.sha256` guard file vs `plan.guard_sha256/bytes`, exit 2 on drift, only then `sys.path.insert` + `import content_guard`. Plan pins `guard_path/sha256/bytes`.
2. **Genuine fields + artifact SHA.** Pre saves SP State bytes + 3 gate-input hashes (`architecture-v2.json`, `architecture-review-summary-v2.json`, `architecture-review-attention-v2.json`). Post requires `record.reviewed_by==plan.reviewed_by`, `record.review_reference==plan.ref`, `record.reviewed_at` normalized == `actual_utc` normalized, same for canonical approval, each `reviewed_artifacts[i].{name,path}` == expected order + `sha256==pre hash`, approval 3 hashes == pre hashes. Time is dashed seconds `datetime.now(timezone.utc).isoformat(timespec=seconds).replace(+00:00,Z)` captured once, compared via stdlib `norm_utc` (dashed + compact accepted), no `core` import, no raw string equality, no chat timestamp.
3. **Full post rehash.** Pre saves full inventory + SP/W34 State bytes + show-ref/config. Post re-walks every non-allowed file for byte/blob/mode equality, W34 bytes identical (still pending), HEAD/refs/config unchanged, source776 covered, absent set still exact45. `extra-only` walk removed; independent rehash is now fail-closed in wrapper.
4. **Exact45 + cross-check.** Load `git-only-retained-inventory` (45 `path/mode/oid`), verify vs tree + `lexists` false, require `absent == exact45 set` pre and post (count alone insufficient). Cross-check `plan.snapshot.{head,tree,parent,total,distinct,remaining45}` vs indep `boundaries.cand_HEAD/commit.tree,parent/counts.tree_total/batchcheck.distinct/remaining45.total`; assert `timeout_sec==1200`; require both work branches in cand+bare, tracking refs equal HEAD, `retained-source/deaa` in bare, origin == sibling bare.

## Normal writer (derived, no guess)

Config `state_authority` + `gate_inputs.ARCHITECTURE_REVIEW` (3) + schemas + `record_architecture_approval/_snapshot_approval/_write_review_record` + `agent.approve_architecture`: 4 outputs only (canonical, snapshot byte-equal, r1 record, index). State exactly 4 top keys (`human_gates/provenance/next_action/terminal`), nested `pending→approved`, `null→{approval_rel,SHA}`, preview unchanged, `next_action→stage:drafting-synthesis`, `terminal→null`, `target_gate` stays `ARCHITECTURE_REVIEW`, `history` 6 unchanged.

CLI: `python3 -m scripts.survey_human_gate_v2 --repo-root <ABS> record-architecture-approval --state <rel> --expected-revision "1" --reviewed-by 'Human Owner (chat approval)' --reviewed-at <dashed-UTC> --review-reference <memo> --reviewed-commit-sha 2454…` all strings, module hash proved, no shim, no fake payload.

## Execution discipline

One exclusive `raw-approval-SP/`, 1200s monotonic owned PG `TERM→5s→KILL/reap`, `real-argv.json/real-UTC.txt/child-classification.json` vs wrapper `post-observation-failure.txt` (exits `10/timeout/exit` vs `8/postfail`). Partial preserved, no retry, child0+postfail never rerun. Preflight separate `data-preflight-*`, never consumes real marker.

## Draft boundary (unchanged)

`next_action` Draft while `target_gate` unchanged. Internal Draft JSON (`draft/v2/...`) ≠ reader-facing source. SP 9 pkgs / 15 must_cover, W34 5/10. No blocker inferred.
