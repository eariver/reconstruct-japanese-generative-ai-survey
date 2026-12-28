# Attempt-01 harness error (preserved, no child spawned)

- Operation: `run-pending-preview-01`
- Stage: `SP-step`
- Error: `AttributeError: 'dict' object has no attribute 'run_supervised'` at `step_ctx["RUN"].run_supervised(...)` after DATA/marker/REAL writes, before any child process spawn.
- Child processes spawned: 0. Child stdout/stderr/supervision: absent.
- Candidate-work/source/bare: unchanged (pre/post full inventory pins matched push-v2 post; verified in attempt-02 pre-observation and final).
- Preserved files here: original `pending_supervisor.py` (`446effbf…`, 67329 B), `plan.json` (`94d7fcf7…`, 7289 B), `preparation.json` (`6ac188ef…`, 16884 B).
- Raw attempt directory preserved unchanged: `../run-pending-preview-01/` (failure JSON, pre-observation, run-start, SP-DATA, SP marker, SP-REAL).
- Scratch preserved unchanged: `/tmp/opencode/preview-pending-20261227T202600Z/`.
- Correction: call the loaded pure helper namespace by key (`["run_supervised"]`) in fresh attempt-02; predicates executed once per route, no predicate retry.
