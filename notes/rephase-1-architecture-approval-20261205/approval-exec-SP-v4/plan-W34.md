# W34 Architecture approval PLAN ONLY — no child, pending independent review

Authority: root §7 + independent `independent-SP-approval-resolution.md` (child SUCCESS, observer DEFECT; SP after-State `12f404a7…/5227`, canonical/snapshot `472d89ba…/700`, record `fc842409…/1605`, index `03d06ca…/388`, memo `be9672a2…/2037`, pre-State `f8ca30cc…`, W34 pending `d858952e…/4941`). Independent machine JSON pending; carry hashes below are actual filesystem reads that match independent md pins — not guessed. No W34 mutator yet.

## Baseline (immutable carry + mutable W34)

- Snapshot `2454e54e…/a5483f43…/deaa…/12347/4150/45`, source776 `2d340788…`, memo `be9672a2…/2037B` present/hash.
- SP after-State `12f404a7…/5227` approved (`stage:drafting-synthesis/null`), 4 SP outputs present/hash-equal carry (`472d89ba…`, `fc842409…`, `03d06ca…`). SP cannot be cleared/rewritten; W34 is only mutable State.
- W34 State `d858952e…/4941` pending (`ARCHITECTURE_ESTABLISHED/pending/null/ARCHITECTURE_REVIEW/HUMAN_GATE_REACHED`), `target_gate` stays `ARCHITECTURE_REVIEW`, `history` 6.
- HEAD `2454…`, refs both branches + tracking `==2454`, bare `retained-source/deaa`, origin sibling bare, config unchanged.

## Normal CLI (future launch only, all strings)

`python3 -m scripts.survey_human_gate_v2 --repo-root <ABS> record-architecture-approval --state sources/2026-W34/production-state.json --expected-revision "1" --reviewed-by 'Human Owner (chat approval)' --reviewed-at <future-dashed-UTC> --review-reference review-data-retained/human-decisions/architecture-approval-20261205.md --reviewed-commit-sha 2454e54e82d438d1398c863bfd9dd6e7bccd134a`

Timestamp policy: future parent captures `datetime.now(timezone.utc).isoformat(seconds).Z` once, saves `real-argv.json`; plan carries no value. Module hash `101792ad…` proved pre-child; 1200s owned PG `TERM→5s→KILL/reap`; exclusive `raw-approval-W34/`; child rc vs observer separate; partial preserved, no retry.

## Write window (W34 only)

Exactly 4 top keys (`human_gates/provenance/next_action/terminal`), nested `pending→approved`, `null→{w34_approval_rel,SHA}`, preview unchanged, `next→stage:drafting-synthesis`, `terminal→null`; `target_gate` stays, `history` 6, all else exact. Four new W34 outputs only (canonical/snapshot byte-equal, r1 record binds pre-State + 3 W34 artifacts + 2454 + by/ref/time, index binds record). All `issue_id` must equal `2026-W34`; W34 artifacts are `architecture-v2.json 9a76294e…`, `summary 1b7f6076…`, `attention d68b5f31…` (observed, future parent re-verifies pre).

## Evidence now (read-only)

- `data-preflight-W34-v4-01` exit 0: W34 pending, SP approved carry, memo, W34 outputs absent, snapshot/refs/origin exact.
- v4 SP post observer `raw-sp-postfix-v4-01` proves corrected seen-set logic (12307 = 12303 + 4) without replay.

No GO for W34 child; independent scoped confirmation of v4 + W34 plan required first.
