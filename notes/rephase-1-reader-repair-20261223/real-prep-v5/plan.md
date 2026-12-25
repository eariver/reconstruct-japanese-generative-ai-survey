# real-prep-v5 plan (pending independent confirmation)

- Plan `plan.json`: SHA256
  `0fd587da8f88fc5802c38b71f166f9f334e8167b55d2a55ffb43e2b70464fba2`;
  supervisor `code/real_supervisor_v5.py`: SHA256
  `d410ad5a7230ac743b3af52dde8bc74e87edd8ffff30f5abb0f717e66d8f3115`.
- Same verified v3 copy `.rephase-1-editorial-runtime/reader-real-20261224T153250Z/candidate-work`
  and reviewed baselines `5b1ef7a2…` / `cbeca422…`; no new setup.

## Delta from v4 (concise)

1. `run_supervised` returns `rec` after `finally`; exceptions still propagate.
2. Pre-run F1/F2/F4 execute refusals persist in
   `real-prep-v5/refusals/refusal-<stage>-<stamp>.json`.
3. Failure filenames fixed: `W34-failure.json`, `SP-failure.json`,
   `SP-DATA-failure.json`, `execute-failure.json`; W34/SP post/preflight
   exceptions are wrapped to route failure files; SP-DATA failure stays
   independent before SP marker.
4. No group signal after leader reap: `signal_group` refuses post-reap;
   post-reap check uses `/proc` observation only; timeout/normal cleanup
   TERM/KILL stay while leader unreaped.
5. Success path asserts inventory shape (incl. pre nodes), stdout shape,
   post shape, and SP equalities (files/dirs/nodes/inventory/count/total).
6. Smoke evidence records actual supervisor return for harmless stdlib child
   success and TERM-ignoring timeout (rc -9, KILL, reap, group gone).

## Planned order (not run)

Bind reviewed hashes before parse -> F2 fresh entrypoint match -> F4 fresh
run/scratch paths -> W34 marker -> W34 preflight/child/post -> separate SP
DATA on checked W34 post (`SP-DATA.json` or independent failure, before SP
marker) -> SP marker/preflight/child/post -> single fresh `real-prep-v5/run-*`
evidence dir; no marker/child on failure; no cleanup/retry.

W34 DATA only was exercised: `data-preflight-W34.json` PASS; no markers,
children or writer; SP DATA deferred as intended. Independent confirmation
schema `rephase-1-reader-real-prep-v5-independent-confirmation-v1` remains
pending.
