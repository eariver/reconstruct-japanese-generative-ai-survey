# Closeout evidence index — Architecture approval retention (docs-only)

2026-12-05. Bounded author index. No new runtime, no retroactive PASS.
Read root `astra-closeout-resolution.md` FULL + `astra-operation-resolution.md`
§§1–11 + `human-decision.md` + independent final retention review WITH later
FINAL-BINDING + this index + `draft-continuation-plan.md`.
Assessment control: `outputs/rephase-1-architecture-approval-assessment.md`.

## 1. Decision input (Human authority, not worker PASS)

- `notes/rephase-1-architecture-approval-20261205/human-decision.md`
  Verbatim 「承認します、続行してください。」, scope both W34+SP on reviewed
  `2454e54e82d438d1398c863bfd9dd6e7bccd134a`, transport reconstruct/main
  `f83504c5`, runtime
  `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work`
  + bare `review-origin.git`, branches `weekly/2026-W34-v2-work` /
  `special/efficient-llm-2026-work`. Operator transcription only.

## 2. Root authority (must read FULL)

- `notes/rephase-1-architecture-approval-20261205/astra-closeout-resolution.md`
  FULL 6 sections. Result `004269fbf09510942c0c510ed467c3af1b6651d8`,
  tree `0b45d1fd10ef80b158546e0cd0b1c3b54ed9e7fc`, parent reviewed 2454.
  Delta 11 paths = 2M9A (2 States + 8 Gate + 1 memo). Tree 12356 / physical
  12311 / distinct 4157. Source776 / delivery145 unchanged.
- `notes/rephase-1-architecture-approval-20261205/astra-operation-resolution.md`
  FULL §§1–11. Preparation correction, SP single dispatch, observer-defect
  no-replay, W34 preparation, single W34 dispatch, retention + readback,
  bounded continuation (§11).

## 3. Normal API executions (observed, not re-run here)

- SP durable approval: child PID/PGID 2950496?/2950499, 154.16s, exit 0,
  recording UTC 2026-12-05T11:29:46Z. Normal module CLI
  `scripts.survey_human_gate_v2 record-architecture-approval`.
  Wrapper postcheck FAILED (`dict_keys + list` + memo-union); child success
  preserved, no replay.
  Exec: `notes/rephase-1-architecture-approval-20261205/approval-exec-SP-v3/`
  (`parent_approval_sp.py`, `plan-SP.json`, `data_preflight_sp.py`,
  `raw-approval-SP/`); corrected observer
  `notes/rephase-1-architecture-approval-20261205/approval-exec-SP-v4/`
  (`post_observer_sp_v4.py`, `raw-sp-postfix-v4-01/`).
- W34 durable approval: child PID/PGID 2988827, 887.170s, exit 0,
  recording UTC 2026-12-05T11:50:57Z, corrected postcheck OK.
  Exec: `notes/rephase-1-architecture-approval-20261205/approval-exec-W34-v1/`
  (`parent_approval_w34.py`, `plan-W34.json`, `data_preflight_w34.py`,
  `raw-approval-W34/`).
- Earlier non-executable history preserved (not authority):
  `approval-exec-SP-v2/`, `approval-preparation-plan.md`,
  `approval-preparation-machine.json`,
  `approval-launch-SP-efficient-llm-2026.json`,
  `approval-launch-2026-W34.json`.
- Result retention: meaningful decision-result commit + normal atomic local
  push on the same designated candidate/bare, both Profile refs
  fast-forwarded to 004269; reviewed 2454 stays reachable.
  `result-sha.txt 004269fb…`, `result-tree.txt 0b45d1fd…`,
  `result-parent.txt 2454e54e…` retained under `raw-retained-operation-final-20261205/`.
- Result readbacks (normal `survey_agent_control_v2 validate-state`,
  read-only, no advance):
  SP PID/PGID 3052246, 19.569s, exit 0, valid true, State unchanged;
  W34 PID/PGID 3052654, 107.353s, exit 0, valid true, State unchanged.

## 4. Independent reviews (read WITH later FINAL-BINDING, not preclaimed)

- `independent-approval-plan-review.md` + `-machine.json` (initial plan).
- `independent-approval-plan-review-SP-v3.md` + `-machine.json`
  (`GO_FOR_EXACT_SP_APPROVAL` for corrected v3).
- `independent-SP-approval-resolution.md` + `-machine.json`
  (`NORMAL_SP_APPROVAL_RECORDED_WITH_OBSERVER_DEFECT`).
- `independent-W34-approval-plan-review.md` + `-machine.json`
  (`GO_FOR_EXACT_W34_APPROVAL`).
- `independent-both-approval-review.md` +
  `independent-both-approval-review-machine.json`
  (`BOTH_ARCHITECTURE_APPROVALS_RECORDED`; 11-path pins, W34 child 887.17s,
  SP observer FAIL preserved; source of the 11-path display manifest).
- `independent-final-approval-retention-review.md` +
  `independent-final-approval-retention-review-machine.json`
  (`BOTH_ARCHITECTURE_APPROVALS_RECORDED_AND_RETAINED_NEXT_DRAFT_READY`;
  commit/body/parent/tree, exact 11 bytes, refs/ancestry, readbacks,
  honest capture gaps). Later documentary binding is a separate actual
  record, not preclaimed here.

## 5. Preserved raw (byte-exact packet copies, mapping included)

- `notes/rephase-1-architecture-approval-20261205/raw-retained-operation-final-20261205/`
  - `RETAINED-MAPPING.json` (8 entries: 2 validate dirs + 6 files)
  - `validate-SP-20261205T000000Z/` (229 files: summary/real-argv/exit/env/CWD)
  - `validate-W34-20261205T000000Z/` (229 files, same shape)
  - `retention-precheck-20261205.py` (12188B)
  - `validate-state-wrapper.py` (12435B)
  - `result-sha.txt` (41B) / `result-tree.txt` (41B) / `result-parent.txt` (41B)
  - `retention-commit-msg.txt` (685B)
  - Originals in `/tmp/opencode/` (`validate-SP-…`, `validate-W34-…`,
    `retention-precheck-20261205.py`, `validate-state-wrapper.py`,
    `result-sha/tree/parent.txt`, `retention-commit-msg.txt`);
    counts + sampled hashes match; no old raw edited/deleted.

## 6. Capture gaps (honest, no retroactive PASS)

- Commit/push live outputs were tool-observed only, no saved raw.
  Corroborated post-hoc by HEAD/refs/ancestry/diff/tree/bytes checks.
- Validate runs + precheck were operator-executed and packet-preserved
  byte-exact, but not live-supervised by the independent reviewer.
  Precheck run output was not saved (script only).
- 30921 sparse-historical omissions + 45 Git-only paths persist per snapshot
  limits; shallow baseline `774dd39…`; no full-history re-certification.
- No Draft/reader quality, R4, adoption, Production, or final document
  binding claim in this unit. Final independent documentary binding follows
  these final files/checks.

## 7. Display outputs (this unit, uncommitted)

- Pre-approval Remote review pack (unchanged, 75 files):
  `outputs/architecture-review-2454e54e/` (README, export-manifest.json,
  verification-report-machine.json + snapshot/).
- New approval-result display (selected 11, not a full bundle):
  `outputs/architecture-approval-004269fb/` (README, export-manifest.json,
  verification-report-machine.json + `snapshot/<original-path>` ×11).
- Next Draft guide: `draft-continuation-plan.md` (this packet, no Draft artifact).
- Doc check: `closeout-check.md` + `closeout-check-machine.json` (inventory
  only, self-hash excluded; final independent binding later, not preclaimed).

Tool: `apply_patch` unavailable in prior worker reports; used `write` for this
new doc-only file (disclosed). Scratch only `/tmp/opencode`. No subagents,
no Git/index writes, no runtime/import/tests/State/ref/config modifications.
