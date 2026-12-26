# Weekly-only recovery plan — run-weekly-02 (2026-12-26)

**Status: `PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH`; W34 DATA preflight `DATA_PREFLIGHT_PASS`.** No actual execution: no marker, child, real writer, State/PDF action, project import, Git command, network, subagent, old-file edit or cleanup. `source-operation/run-source-01` is spent and untouched (19 files preserved); candidate-work remains exactly at the verified SP receipt POST boundary.

## Artifacts

- `plan.json` 52,884 B `92f62fc19e846e255a93d00839b9c5d859d4d5644823a272bad6c12a16b14678`, operation `run-weekly-02`, scope `W34_SEQUENCE_FROM_SP_RECEIPT_POST`.
- `data-preflight-weekly.json` 25,137 B `3ba21aa6d486ed47b520ce08fd91629e0aea39f2c2f809cf2b27668854c98e4b`: SP post/prior W34 pins confirmed, all baseline checks true, 22 preserved pins, supervisor self-check passed, no markers/children/project imports/real writer, copy and Git unchanged.
- `code/weekly_planner.py` sha `cd34cfc884196830a80d8517e8e86ee38653a63735bff7c68ede1f8a3991de6e`; `code/weekly_supervisor.py` sha `9719fb8b476ae52d1960d2b1b6b06b95deaea7d8b23f82df646a9d9493e458c6`. Both reuse only checked-pinned pure AST blocks from the reviewed `source-operation` tools; old execute/runner functions are not loaded.
- Fresh run dir `weekly-02/run-weekly-02`; distinct scratch `/tmp/opencode/reader-layout-real-weekly-02` (both currently absent).

## Confirmed boundary and bound steps

- Candidate `.rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work` equals SP-receipt-readback POST and prior W34 DATA/REAL preflight state: worktree 12,370 files / 279 dirs / 351,091,605 B `757a35c7…`; Git 3,909 files / 279 dirs / 84,156,384 B `1ee96884…`; index `7ecf6296…` 2,658,670 B `0o664`. SP outputs/archive/receipt present and pinned; all W34 output slots/dirs absent.
- Only two steps bound, exactly the original planned CLI checks: `W34_SOURCE` (`d9293fea…`) then `W34_RECEIPT_READBACK` (`6519b7da…`), each 1200 s / 5 s grace, cwd exact candidate, umask `0o002`, reviewed pure supervision, DATA → exclusive marker → REAL preflight → child → post check chained from exact previous post.
- Sequential, one child at a time; supervisor lowers priority (`nice +10`) and sets inherited `RLIMIT_AS` 4 GiB before execution; timeout/partial evidence preserved, stop on unexpected failure, no retry/cleanup. No SP replay, no PDF, no State transition.

## Pending

Independent review and `weekly-02/independent-confirmation.json` (confirmation fields in `plan.json`) are required before root dispatch. Do not invoke the supervisor or create `run-weekly-02` until confirmation and dispatch. Old packet and all old evidence remain read-only.
