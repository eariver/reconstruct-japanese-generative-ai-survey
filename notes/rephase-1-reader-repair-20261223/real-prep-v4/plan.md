# real-prep-v4 plan (pending independent confirmation)

- Plan JSON `plan.json`: 35,815 B, SHA256
  `58ecb5bbc6455112c92a3f8ff92bf7a8858c076281cead239c6ddde9aa2ae809`
- Supervisor `code/real_supervisor_v4.py`: 81,748 B, SHA256
  `e389982a69167788ccd4eb3161f8250ac3ac00686f8f83f16aec1eefadf17277`
- Same verified v3 copy:
  `.rephase-1-editorial-runtime/reader-real-20261224T153250Z/candidate-work`;
  reviewed baseline inventories `5b1ef7a2…` (3,850,183 B) and
  `cbeca422…` (826,214 B), bound before JSON parsing; no new setup.

## Planned one-shot commands (NOT RUN)

- W34:
  `python3 -m scripts.survey_weekly_semantic_publication_v2 --repo-root <copy> --state <copy>/sources/2026-W34/production-state.json --input <copy>/sources/2026-W34/execution/reader-repair/weekly-input-r2.json --materialize-surface-only`
- SP (only after W34 verified success + separate SP DATA pass):
  `python3 -m scripts.survey_longform_semantic_publication_v2 --repo-root <copy> --state <copy>/sources/SP-efficient-llm-2026/production-state.json --input <copy>/sources/SP-efficient-llm-2026/execution/reader-repair/longform-input-r2.json --materialize-surface-only`

Child env: scrubbed PATH/LANG/LC_ALL, `HOME={scratch}/iso-home`,
`TMPDIR={scratch}/iso-tmp`, `PYTHONDONTWRITEBYTECODE=1`,
`PYTHONUSERBASE=/home/eariver/.local`, Git guards/no lazy fetch; child umask
`0o002`. Output contract: stdout JSON keys `issue_id`, `structured_surface`,
`surface_sha256`, `status=SURFACE_MATERIALIZED`; exactly one canonical
`reader-surface-input-v2.json` plus `publication/` and `v2/` dirs per route;
W34 file `0o664`, SP file `0o644`, dirs `0o775`.

## Order and supervision (F1–F4, SP DATA)

1. Bind reviewed baseline inventory file hashes before parse; internal and
   plan consistency; fresh entrypoints match plan.
2. Create exclusive W34 marker in fresh `real-prep-v4/run-*`; W34 preflight
   (copy==baseline, F1/F2, direct cat-file/ls-tree Git checks, pypdf); launch
   once under owned process group: unreaped leader via
   `waitid(WEXITED|WNOHANG|WNOWAIT)`, monotonic remaining budget, 1200 s
   timeout, SIGTERM group + 5 s grace, then SIGKILL remaining group even if
   leader exited, disappearance handling, reap, post-reap group-gone check;
   full event/exit/partial supervision record in run dir; exception-safe
   owned-group cleanup.
3. Verify W34 post delta/modes/states/inputs/source/`.git`; save W34 post.
4. Run **separate SP DATA** against the checked W34 post and write
   `SP-DATA.json`; on failure write independent `SP-DATA-failure.json` and
   preserve W34 outputs/evidence; no SP marker/child.
5. Only after SP DATA PASS create exclusive SP marker, run SP preflight
   (exact W34 post + entrypoints match plan), launch SP with same supervision,
   verify SP post. Any failure stops immediately, writes route failure
   evidence, preserves partial outputs; no cleanup/retry.
6. All run evidence confined to one fresh run directory under
   `real-prep-v4/`; run/scratch paths inside operational/source copy or `.git`
   are refused before markers; refusal recorded outside copy.

Independent confirmation required before `execute`:
schema `rephase-1-reader-real-prep-v4-independent-confirmation-v1`,
`verdict=PASS`, independent flag true, plan/script/baseline hashes, approved
routes `["W34","SP"]`, `confirmed_utc`. No writer executed; W34 DATA only.
