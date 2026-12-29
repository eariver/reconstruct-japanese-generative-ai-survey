# Independent recheck — Publication Preview r1 approval preparation

Verdict: **CLEAN — blocker B1 resolved; preparation ready for the separate execution check/run.**
Read-only recheck; no Git command, project/runner import/execution, runtime edit, network, subagent or scratch write. Only this file was written.

## Recheck plan and result

- Inspect `notes/rephase-1-preview-approval-20261228/execution/`: exists mode `0775`, contains only `README.md` (348 B, SHA256 `f42d861e7a71db2bfd5955a463f18f24a25fbf7d0df4d7fa547e918dc7402ab8`); `run-approval-r1` remains absent (`lexists=false`). Scratch `/tmp/opencode/preview-approval-20261228T064300Z` absent. Memo destination and all three per-route outputs and guards remain absent. Blocker B1 from `independent-plan.md` is resolved without changing supervisor behavior or pinned files.
- All plan pins unchanged:
  - `plan.json` SHA256 `cc366052cecb17c304b640086cbbaf5baed80c8c510ffa1f0f8cae2e8a66c81f` (11,465 B), equal to `preparation.json` `preflight.plan_sha256`; `preparation.json` itself remains `4d7b7a0d2b9ba9ecff3a65cffd06dfdeb8e661e5d651dd59a611e76549f5fb21` (6,164 B).
  - Script pins: `adapter.py` `dd0a06be55cde5bfd5ec4b2791283b6b75f40e0f273e1e0b8713336f7fbb84e7` (12,956 B); `data_preflight.py` `16f306f2290a3c36e16ab0053921093879d74caf09a96c0dea49492227b33da1` (70,580 B); `supervisor.py` `307bab2fbb085eda87916c91810964cf7939449aadc00daf64bfee5961a10a8a` (44,363 B). `plan.md`, `preflight-observation.json`, all preparation files match `preparation.json` pins.
  - Authority pins unchanged: `astra-resolution.md` `8a1f2e96…`, `human-decision.md` `f24539d6…`, display `README.md` `aae8bda0…`, `manifest.json` `2bf656a0…`, `pending.md` `4684bfe5…`, machine pin `09be32e4…`, memo source `f24539d6…` (1,096 B).
  - Helper source `3ec11f40…` (53,467 B) unchanged, so all 10 v5 block pins remain verified; all 12 `source_module_pins` and config pin in candidate-work unchanged; route SP/W34 State, Candidate, PDF, review-index and Profile pins unchanged.
- Prior independent files preserved: `independent-plan.md` (7,676 B, SHA256 `0ad64d375813fb2c5de0d5ff122219520d2dd2cfead174cc6222b437724917f5`), `independent-confirmation.json` (15,944 B, SHA256 `6ea95dbc9eabbe79c3a1806e3d2fc65684ae5c5facaf9f1f1356709bd2c88e50`).

## Execution status

- No runtime/API/memo/evidence-run write performed by this recheck. The earlier substantive confirmations (identity, consent binding, expected 5-per-route+1 memo writes, timestamps, API returns/post shapes, SP→W34 chaining, scope/deadlines/marker/helper safety, no preview replay) remain unchanged from `independent-plan.md`; the single blocker is cleared.
- Non-blocking estimate note remains as previously recorded (9 readiness calls / 27 nested full checks vs stated 8/25; deadlines retain large headroom). Execution still requires its separate authorization/check.
