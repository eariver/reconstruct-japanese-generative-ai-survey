# real-prep-v3 runner plan (pending independent confirmation)

Plan JSON: `plan.json` SHA256
`9f1286a5c16d92f195fc332625896fd4f79ccaf265a7d600c4702a768e9368bc`;
code `code/real_prep_v3.py` SHA256
`c93d8af6859b1ebaac6b91208f16e7b408265ed30754f98642f623345afd99db`;
copy `.rephase-1-editorial-runtime/reader-real-20261224T153250Z/candidate-work`
(12,361 files / 350,064,800 B baseline).

## Exact future one-shot commands (NOT RUN)

Both use `cwd = <copy>` and `python3 -B` behavior via env
`PYTHONDONTWRITEBYTECODE=1`; argv exactly:

- W34 (then SP only on W34 verified success):
  `python3 -m scripts.survey_weekly_semantic_publication_v2 --repo-root <copy> --state <copy>/sources/2026-W34/production-state.json --input <copy>/sources/2026-W34/execution/reader-repair/weekly-input-r2.json --materialize-surface-only`
- SP:
  `python3 -m scripts.survey_longform_semantic_publication_v2 --repo-root <copy> --state <copy>/sources/SP-efficient-llm-2026/production-state.json --input <copy>/sources/SP-efficient-llm-2026/execution/reader-repair/longform-input-r2.json --materialize-surface-only`

Child env template: scrubbed PATH/LANG/LC_ALL, `HOME={run_scratch}/iso-home`,
`TMPDIR={run_scratch}/iso-tmp`, `PYTHONDONTWRITEBYTECODE=1`,
**`PYTHONUSERBASE=/home/eariver/.local`**, `GIT_NO_LAZY_FETCH=1`,
`GIT_OPTIONAL_LOCKS=0`, `GIT_CONFIG_NOSYSTEM=1`,
`GIT_CONFIG_GLOBAL=/dev/null`. `pypdf 6.16.2` is visible from the installed
userbase under this isolated env (pre-operation check PASS; no product
imports).

## Supervision, markers, checks

- Each child gets an exclusive marker in the run evidence dir **before** its
  preflight (`raw-marker-W34.json`; SP only after exact W34 post).
- `Popen(start_new_session=True)`; owned pgid; monotonic timeout **1200 s**;
  SIGTERM then **5 s** grace then SIGKILL; wait/reap only owned group. Stop on
  any preflight/child/post failure, preserve partial outputs/evidence, no
  retry or cleanup.
- W34 post must equal baseline + exactly one canonical
  `sources/2026-W34/publication/v2/reader-surface-input-v2.json` plus new dirs
  `sources/2026-W34/publication`, `.../v2` (modes file `0o664`, dirs `0o775`
  under child umask `0o002`); stdout JSON keys `issue_id`,
  `structured_surface`, `surface_sha256`, `status=SURFACE_MATERIALIZED`
  binding file hash. SP baseline = exact W34 post; SP delta similarly exactly
  `sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json`
  plus its two dirs (file mode `0o644`, dirs `0o775`).
- All preexisting files (States, inputs, 782 source, retained data) and `.git`
  HEAD/refs/objects inventory must remain unchanged; no symlinks/hardlink
  aliases; full before/after relative file SHA/bytes/mode/nlink/inode checks;
  capture argv/cwd/env/PID/exit/UTC/log hashes.

## Independent confirmation gate

`execute` requires a JSON confirmation with:
`schema_version="rephase-1-reader-real-v3-independent-confirmation-v1"`,
`verdict="PASS"`, `independent_of_author_and_implementer=true`,
`plan_sha256=9f1286a5c16d92f195fc332625896fd4f79ccaf265a7d600c4702a768e9368bc`,
`script_sha256=c93d8af6859b1ebaac6b91208f16e7b408265ed30754f98642f623345afd99db`,
baseline worktree inventory sha256
`5b1ef7a20d22e699ec9384d5194136cf36e1cbd7adc17b2f4040891056ef41fa`,
baseline Git inventory sha256
`cbeca4222b623ff1c6921c77af60a6cedc161b8777868c35e3f1d19ab1c15d04`,
`approved_routes=["W34","SP"]`, `confirmed_utc` ending `Z`.

W34 DATA preflight: PASS (`data-preflight-W34.json`). SP full DATA preflight
deferred until exact W34 post exists. No real writer, marker or child was run.
