# Independent SP approval resolution — child SUCCESS, observer DEFECT (read-only, no replay)

Scope: root §7 + `approval-exec-SP-v3/raw-approval-SP` (child exit 0 PID/PGID 2950499 wall 154.16s recording UTC 2026-12-05T11:29:46Z, wrapper exit 8 `TypeError dict_keys+list` at `_walk_post_full:473`; latent memo-union presence bug per §7). No SP replay, no project validator/import, no Git/state/ref writes, no network/reconstruct Git/subagents/tests/runtime. Stdlib + read-only filesystem + read-only Git (`--git-dir` explicit candidate/bare, `GIT_NO_LAZY_FETCH=1/GIT_OPTIONAL_LOCKS=0`, no old-copy side effects). Compared actual SP State + 4 Gate files vs captured `pre-state-bytes.bin` + `pre-inventory.json` + source776 + memo + 2454. Hashes derived mechanically below, not transcribed from author return.

## Disclosure

Pre-writer `GO_FOR_EXACT_SP_APPROVAL` (SP-v3) missed both observer defects: (a) `set(cur.keys() + [memo,state])` TypeError, (b) next `expected_present = entries-gitonly` omits memo while `present_post` unions it. Original GO was a scoped pre-execution prediction, preserved as history, not a retrospective observer PASS.

## Actual bindings (mechanically derived)

- Child: exit 0, timeout 0, killed 0, pid/pgid 2950499, wall 154.16s, `real-UTC.txt 2026-12-05T11:29:46Z`, `real-argv.json` exact `-m scripts.survey_human_gate_v2 … --expected-revision "1" … --reviewed-at 2026-12-05T11:29:46Z … 2454…`. Child stdout `ARCHITECTURE_ESTABLISHED/stage:drafting-synthesis/null`, record/index paths, `removed_paths []`; stderr empty.
- SP State post `5227B 12f404a71ed269923b2a8e7c412f1220243eecd322a800f0a51ee9ae3b49012f`: keys unchanged set, changed exactly `{human_gates, human_gate_provenance, next_action, terminal_reason}`; `architecture_review pending→approved`, `publication_preview` stays `pending`; provenance `null→{sources/SP-efficient-llm-2026/gates/architecture-approval.json, 472d89ba…}`; `next ARCHITECTURE_REVIEW→stage:drafting-synthesis`, `terminal HUMAN_GATE_REACHED→null`; `target_gate ARCHITECTURE_REVIEW`, `lifecycle ARCHITECTURE_ESTABLISHED`, `history` 6 byte-equal pre.
- Canonical `700B 472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54` == snapshot bytes (same SHA); approval `issue SP / ARCHITECTURE_REVIEW / APPROVED / Human Owner (chat approval) / memo ref / 2026-12-05T11:29:46Z`, 3 hashes `4af84ab…/d0092e13…/482f3c21…` == pre-artifact hashes.
- Record r1 `1605B fc842409cc96bf15a473584d82db751bbdbc4a44aa26ea3193783e37951bb035`: `SP / ARCHITECTURE_REVIEW / 1 / APPROVED / 2454… / Human Owner (chat approval) / memo ref / 2026-12-05T11:29:46Z`, `requested_changes null`, `regeneration_boundary null`, `reviewed_state {sources/SP-efficient-llm-2026/production-state.json, f8ca30cce4a76de33d730652bcee91d5e0b452fe4ec54fd62fb7b3d8b115336e}` == pre-State bytes, ordered 3 artifacts name/path/sha == pre, `approval {…/approvals/architecture-r1.json, 472d89ba…}`.
- Index `388B 03d06ca184cd944f75bea1f4bb90ba7f944ea9881512d767bf06dec7e6867938`: single row `ARCHITECTURE_REVIEW/1/APPROVED`, `record {…/reviews/architecture-r1.json, fc842409…}` == actual record file.
- Actor auth from actual Human memo `review-data-retained/human-decisions/architecture-approval-20261205.md 2037B be9672a2…` (byte-equal source `human-decision.md`), not fake proof; `reviewed_by` truthful chat-approval label, recording time actual UTC not chat timestamp.

## Preservation (full seen set, correct logic)

- Pre `12303` (`entries 12347 - gitonly 45 + memo`), post `12307` (`+4` new, SP State mutated). Zero non-allowed byte/mode drifts vs `pre-inventory.json`; zero extra files beyond pre+4new; memo present hash-equal; all 45 git-only `lexists` false; source776 all bytes/sha/mode exact; W34 State `4941B d858952e…` identical still pending; HEAD `2454…`, cand/bare show-ref both work branches + tracking `==2454`, bare `retained-source/deaa`, origin absolute sibling bare, config unchanged. Wrapper passed all these before line 473; independent re-walk confirms.

## Carry-forward for W34 (immutable)

SP after-State `12f404a7…/5227`, canonical/snapshot `472d89ba…/700`, record `fc842409…/1605`, index `03d06ca…/388`, memo `be9672a2…/2037`, pre-State `f8ca30cc…`, W34 pending `d858952e…/4941`, plus `pre-inventory.json` + `pre-artifacts.json` + `pre-w34-state-bytes.bin`. W34 is the only mutable State next; SP approval cannot be cleared/rewritten. V4 observer must snapshot actual seen set before skips, compare vs pre-set + 4, keep memo present (not unioned), drop dead expression.

## Verdict

**NORMAL_SP_APPROVAL_RECORDED_WITH_OBSERVER_DEFECT** — no replay, no rollback, no W34 yet. Observer incorrectness does not invalidate actual normal API outputs established above.

Tool: `apply_patch` unavailable; used `write` for new files only.
