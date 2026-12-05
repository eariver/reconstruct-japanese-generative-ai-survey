# Independent W34 approval-plan review — GO_FOR_EXACT_W34_APPROVAL (pre-writer, docs-only)

Scope: root §§7–8, SP-v4 corrected observer + `raw-sp-postfix-v4-01` (seen 12307 = pre 12303 + 4, post_ok true), independent SP resolution + machine (NORMAL_SP_RECORDED_WITH_OBSERVER_DEFECT), W34-v1 `{parent 29721B, preflight 8772B, plan 4740B, machine, data-preflight-W34-v1-01 exit 0}`. No imports/project runtime/writer/retests/Git writes/source/state/network/subagents/reconstruct Git. Scoped source/data review only; reused SP actual post data, no new fake approval. Preserves v3 GO miss disclosure (dict_keys+list + memo-union); no broadened audit.

## V4 observer (corrected, actual evidence)

- `post_observer_sp_v4.py 15926B 38294544…`: guard SHA before import, `seen` collected BEFORE any skip, `seen == pre_set | allowed_new`, memo actually present/hash-equal (not unioned), 45 absent exact, SHA/mode nonmutable exactly pre, source776/refs/config/HEAD unchanged, SP 4-key + by/ref/time normalized + preState/3 SHA + canonical==snapshot + index binding, issue IDs == plan issue. No `dict_keys+list`, no memo-union. `raw-sp-postfix-v4-01/summary.json` post_ok true, `seen 12307/pre 12303/new 4`, `actual_utc 2026-12-05T11:29:46Z`, SP hashes `12f404a7…/472d89ba…/fc842409…/03d06ca…` match independent SP resolution + own reads.
- V4 `data-preflight-W34-v4-01` + W34-v1 `data-preflight-W34-v1-01` both exit 0 (W34 pending, SP approved carry, outputs absent).

## W34-v1 plan/pins (mechanical)

- Snapshot `2454…/a5483f43…/deaa…/12347/4150/45`, source `2d340788…/188236`, guard `141f0093…/19030`, module `101792ad…/74902`, memo `be9672a2…/2037`, gitonly `e97f2b83…/12008`, indep snapshot `7f3313ee…/39209` — all match actual files. `indep_sp 88d589bd…/3018` == actual `independent-SP-approval-resolution-machine.json`.
- SP carry (immutable, from independent md + own reads): State `12f404a7…/5227` approved, canonical/snapshot `472d89ba…/700`, record `fc842409…/1605`, index `03d06ca…/388`. W34 pending `d858952e…/4941`, W34 artifacts `9a76294e…/1b7f6076…/d68b5f31…` == actual W34 `architecture-v2.json/summary/attention` in gate_inputs order. Files: parent `1dc8961c…/29721`, preflight `74c8d5a8…/8772`, plan `9d3a8ca0…/4740`.
- HEAD still `2454…` (no commit), `real_raw_root raw-approval-W34` absent — no W34 child yet.

## W34 parent (actual post expressions inspected)

- Guard SHA/bytes before import (both files); CLI `python3 -m scripts.survey_human_gate_v2 … --state sources/2026-W34/… --expected-revision "1" … --reviewed-at <captured-once-dashed> … 2454` all strings; `timeout 1200`, owned PG `TERM5/KILL/reap` (`new_session True` top / `False` nested Git), `cwd` repo_root, scrubbed `GIT_*/PYTHON*`, exclusive marker, `real-argv.json/real-UTC.txt` vs `child-classification.json` vs `post-observation-failure.txt` (10 vs 8), no retry/cleanup. No `scripts` imports, no `dict_keys+list`, `seen==pre_set|allowed_new` with `pre 12307/post 12311`, memo present/hash, `absent==exact45`, SP State + 4 carry immutable, full SHA/mode vs pre + blob/tree/source776, refs both branches + tracking `==2454` + `retained-source/deaa` + origin sibling + config unchanged.
- W34 State exactly 4 keys, `pending→approved`, `null→{w34_approval_rel,SHA}`, preview unchanged, `next→stage:drafting-synthesis`, `terminal→null`, `target ARCH_REVIEW`/`history 6` unchanged. Four new W34 outputs only, canonical==snapshot, r1 record `2026-W34/APPROVED/1/2454` + pre-State + 3 actual W34 art SHA + `by Human Owner/ref memo/time normalized`, index binds actual record. All `issue_id==2026-W34`; SP only via plan `sp_carry`, no hardcoded SP-issue gate check. Preflight exit 0 is DATA-only, not project PASS.

## Verdict

**GO_FOR_EXACT_W34_APPROVAL** scoped strictly to W34-v1 pins + plan above. Root may dispatch single W34 mutator once; retain SP immutability, stop on any pre/child/post failure with partial preserved and no retry.

Tool: `apply_patch` unavailable; used `write` for new files only.
