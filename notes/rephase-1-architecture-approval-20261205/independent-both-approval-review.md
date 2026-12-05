# Independent BOTH-approval resolution — SP + W34 recorded (read-only, no replay)

Scope: root §9, `approval-exec-W34-v1/raw-approval-W34` (child exit 0 PID/PGID 2988827 wall 887.17s real UTC 2026-12-05T11:50:57Z, no `post-observation-failure.txt` → parent post_ok true), W34 State + 4 Gate files vs `pre-state-bytes.bin`/`pre-inventory.json`/`real-argv.json`/classification/post observer. Reuses SP `independent-SP-approval-resolution.md` (child 0 / observer FAIL, never retro PASS) + v4 corrected read-only post. No writer/validator/project import/tests/network/Git writes/reconstruct/subagents. Read-only Git current ref on existing copy/bare only (`GIT_NO_LAZY_FETCH=1/OPTIONAL_LOCKS=0`). Hashes mechanically derived, not manual return.

## W34 child (actual)

- `real-argv.json`: `-m scripts.survey_human_gate_v2 … --state sources/2026-W34/production-state.json --expected-revision "1" --reviewed-by 'Human Owner (chat approval)' --reviewed-at 2026-12-05T11:50:57Z --review-reference memo --reviewed-commit-sha 2454…` all strings; `real-UTC.txt` same; stdout `ARCHITECTURE_ESTABLISHED/stage:drafting-synthesis/null`, record/index paths, `removed []`; stderr empty.

## W34 bindings (mechanical)

- State post `5084B e3fe8037e2396733386a8bbf4da899b02b268260bf7754c6a98292658d8c19b3`: keys unchanged, changed exactly `{human_gates, human_gate_provenance, next_action, terminal_reason}`; `approved/pending`, provenance `{sources/2026-W34/gates/architecture-approval.json, 55b39bc1…}`, `next stage:drafting-synthesis`, `terminal null`, `target ARCHITECTURE_REVIEW`, `lifecycle ARCHITECTURE_ESTABLISHED`, `history 6` byte-equal pre.
- Canonical `674B 55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065` == snapshot bytes; approval `2026-W34/ARCHITECTURE_REVIEW/APPROVED/Human Owner (chat approval)/memo-ref/2026-12-05T11:50:57Z`, 3 hashes `9a76294e…/1b7f6076…/d68b5f31…` == pre artifacts.
- Record r1 `1514B d2c3e5e1fd23dcd5a809effa7e9928bccdf981861b1205548f74172eb744d326`: `2026-W34/ARCHITECTURE_REVIEW/1/APPROVED/2454…/Human Owner/memo-ref/2026-12-05T11:50:57Z`, `reviewed_state {sources/2026-W34/production-state.json, d858952e…}` == pre-State, ordered 3 name/path/sha == pre, `approval {…/approvals/architecture-r1.json, 55b39bc1…}`, nulls null.
- Index `362B c33cd6a2ef0a604dba35b8db22e7839851c0400fcef03b6bc10e2b9bd16f6486`: single row `ARCHITECTURE_REVIEW/1/APPROVED`, `record {…/reviews/architecture-r1.json, d2c3e5e1…}` == actual file.

## Preservation

- Seen `12307→12311` (+4 W34 only), zero extra, zero non-allowed drifts vs `pre-inventory.json` (W34 State allowed-mutated only). SP State `12f404a7…` + 4 SP outputs (`472d89ba…/472d89ba…/fc842409…/03d06ca…`) immutable; memo `be9672a2…/2037` present/hash; source776 0 mismatches; 45 git-only absent; HEAD `2454…`, refs both branches + tracking `==2454`, bare `retained-source/deaa`, origin sibling, config unchanged. Outputs currently uncommitted working files — no durability/Draft claim.

## BOTH synthesis

SP (child 0, observer FAIL preserved as FAIL) + W34 (child 0, post_ok true) are each genuine Human `「承認します、続行してください。」` records bound to reviewed `2454…` (not publication `f835`), `Human Owner (chat approval)`/memo/time. Distinguish reviewed `2454…` from any future approval-result commit (not yet created).

## Retention footprint (allowed only, to verify later)

11 paths (2M+9A): 2 States modified (SP `5227B 12f404a7…`, W34 `5084B e3fe8037…`); 9 added = 8 Gate new + memo `2037B be9672a2…`:
SP `700B 472d89ba…` ×2, `1605B fc842409…`, `388B 03d06ca…`; W34 `674B 55b39bc1…` ×2, `1514B d2c3e5e1…`, `362B c33cd6a2…`. Logical tree `12356` (12347 + memo + 8), physical `12311` (12307 + 4). No final document binding yet.

Tool: `apply_patch` unavailable; `write` new files only.
