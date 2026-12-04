# Independent snapshot resolution — scoped review snapshot (READONLY, no new commit)

UTC: `20261204T015235Z`

Role: fresh author-independent read-only reviewer, not operation author. No source/candidate mutation, no commit/branch/push/config, no project import/validator, no network/reconstruct Git/subagents.

Human permission (literal, from operation §8):

- 「はい、許可します。記録はしておいてください。続行してください。」
- 「続行してください」

This authorizes ONLY verified unavailable non-required sparse-historical omissions from the NEW review snapshot tree, with full omission inventory, retained available closure, then normal commit/local push. Not permission to delete worktree bytes, rewrite old commits, fetch missing history, bypass hooks/object integrity, create approval, mutate Production or run ordinary reconstruct Git/commit/readback.

Authoritative operation: `notes/rephase-1-architecture-review-surface-20261203/astra-operation-resolution.md` FULL §§8–10, esp §10. Actual scoped attempt: runtime `operation-retention/scoped-snapshot-attempt-20261204T014123Z`, preserved byte-exact under this packet `raw/preserved-scoped-attempt-20261204T014123Z/` with mapping `raw/08-preserved-logs-mapping.json`. Originals untouched.

## Boundaries verified read-only

- NEW copy `candidate-work`, sibling `review-origin.git`; independent `.git`, no alternates/commondir/shared objects, no symlinks/nested `.git`, inert origin, shallow preserved. See `raw/00-env-gitcheck.json` and `raw/00-*` for exact layout/config.
- Root env scrub: no `GIT_*` in original env; all Git via explicit `--git-dir/--work-tree`, `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`. No lazy fetch, no optional locks.
- No mutating commands: only `rev-parse`, `cat-file`, `ls-tree`, `ls-files`, `diff --raw --no-renames`, `diff-index --cached`, `show-ref`, `config --local --list`, `show <commit>:<path>`, `log`. No `rm/add/commit/branch/push/config/fetch/repack`, no `write-tree --missing-ok`/`commit-tree`, no import/tests/validator/network/reconstruct Git/subagents.
- Candidate `show-ref` only recovery base; bare only recovery base plus retained-source at starting source; no `weekly/2026-W34-v2-work` / `special/efficient-llm-2026-work` branches, no origin endpoint change/push. Snapshot object absent in bare (expected, no push yet). See `raw/07-bare-verify.json`.
- Pre-index `8319978` bytes hash matches omission-preparation retained `index-before`; current index smaller matching new tree (expected after authorized `rm --cached` + `add`). No index reset/clean.

Counts mechanical in `independent-snapshot-resolution-machine.json` + `raw/`; prose cites counts only, no hand hash inventories.

## Commit object verified (recompute + preserved logs + hook/error stage)

- Actual HEAD advanced to new snapshot despite normal commit exit `128` with partial stdout `[detached HEAD ` and stderr `fatal: unable to read` omitted W32 README blob (which is among authorized `30921` omissions, `S` sparse-absent, unavailable in both DBs, present in starting tree). Preserved `commit-exit.txt`, `commit-stdout.txt`, `commit-stderr.txt`, `commit-argv.txt/cwd`, `final-HEAD-after-failure.txt` copied byte-exact; see mapping.
- Fresh `cat-file -p` body SHA recompute (`commit <len>\\0` + body) equals actual HEAD; type `commit`; parent is starting source; tree is new scoped tree; author/committer is process-scoped `OpenCode Rehearsal Operator <opencode-rehearsal@example.invalid>`; message discloses scoped snapshot with historical omissions and no approval. See `raw/01-commit-verify.json`.
- No active hooks in candidate or bare (only `*.sample` present). Hook failure excluded; do not assume all hooks certified and do not claim a clean command. See `raw/00-env-gitcheck.json`.
- Error stage is post-write display rename lookup, not object creation:
  - `diff --raw --no-renames` starting vs snapshot succeeds with zero stderr, exact `11025A + 17M + 30921D` total.
  - `diff --raw` (rename-enabled default) fails exit `128` with zero stdout lines and same `fatal: unable to read` omitted blob in stderr. See `raw/02-diff-norenames*`, `raw/02-diff-renames*`, `raw/02-rename-proof.json`.
  - Preserved `status-before-commit.stderr` shows same rename-enabled failure; `status-norenames-before-commit.stderr` empty. Operator continued after rename-enabled `status` failure contrary to STOP; recorded as additional STOP violation, not retroauthorized. Later readback proves only stated current scope.
- Index matches new tree: `diff-index --cached` empty, `ls-files --stage` count equals `ls-tree -r` count, all mode/OID entries equal with zero mismatch. See `raw/02-diffindex.json`, `raw/03-*`.

Do not rerun/amend the commit or label the command exit `0`. A post-write display failure is plausible and now independently proved; object itself is correct and retained.

## Tree contents verified (all available, regular only)

- New tree total `12347` entries; modes `12346` regular plus `1` executable, zero submodules (`160000`), zero symlinks (`120000`). See `raw/03-tree-modes.json`.
- All `12347` blobs available in candidate via `cat-file --batch-check` with zero missing; distinct count mechanical. See `raw/03-batchcheck-cand.json`.
- This is fresh snapshot-object availability, not whole-history hydration, not R4/semantic-quality proof.

## Exact delta verified (raw/no-renames avoids old missing content)

- `diff --raw --no-renames` vs starting source: `11025` additions, `17` modifications, `30921` deletions, total `41963` changed paths, zero stderr. See `raw/02-diff-counts.json`.
- Deletion set equals authorized omission set exactly (set equality, no extra deletions). All omitted paths absent from new tree and present in starting tree; no other deletions. See `raw/04-omit-verify.json`.
- Source `776` paths: zero in diff, all present in new tree, zero mode/OID mismatch vs starting tree. See `raw/04-source776-verify.json`. Source epoch/content remains starting source; this is not a source-only commit, full recovery backup, or Production adoption.
- Original present footprint `11522` paths: all present in new tree, zero missing, zero intersection with omissions. See `raw/04-footprint-verify.json`.
- `45` Git-only historical entries: all in new tree with exact mode/OID, worktree absent (`lexists` false for all), objects present in candidate, none critical/referenced/footprint/source. Distinct count mechanical. See `raw/05-remaining45-verify.json`.
- New `4` scope files: all in new tree, `git show` equals worktree bytes; supplemental Git-only inventory byte-exact equals independent `remaining45.json` source (same bytes). See `raw/05-new4-verify.json`.
- `28` review DATA copies: all in new tree, `git show` bytes/sha equal execution `review-data-mapping.json` expectations with zero mismatch; exact retained evidence, no reauthored findings or future SHA. See `raw/05-review28-verify.json`.
- `11522` original present pins plus new `4` scope files match prepared snapshots; `45` Git-only preserved known objects; `30921` omitted manifest true and no other deletions; `28` review exact mapping.

## Pending States verified (reused scope, current authority only)

- Both editions `production-state.json` + `production-profile.json` plus `EVIDENCE_REVIEWED.json` + `SELECTION_COMPLETE.json` via `git show <snapshot>:<path>` match frozen mechanical pins (bytes/sha, zero mismatch). See `raw/06-states-verify.json`.
- Both States: `lifecycle_state ARCHITECTURE_ESTABLISHED`, `human_gates architecture_review pending / publication_preview pending`, `human_gate_provenance null/null`, `target/next ARCHITECTURE_REVIEW`. Human pending/null preserved.
- Terminal `20` and later `43` source-proof evidence reused within scope (prior `13-source776-ok`, `14-terminal20-ok`, `15-preserved-*-ok` with lawful SP before-image mismatch preserved); actual post-snapshot pending bytes rechecked above. Historical SP W34 before-image hash excluded (not same current), not reclaimed as current authority.
- No approval/revision writers, no `validate_stage` at this surface, no Draft/PDF/R4 invoked here.

## Bare / push state

- Bare refs only recovery base plus retained-source at starting source; no Profile branches; snapshot object absent in bare (`cat-file -e` exit non-zero, expected). Candidate refs only recovery base; origin inert. See `raw/07-bare-verify.json`.
- No push has occurred. Snapshot may not present in bare until authorized push.

## Preservation / failures (no retroauth, no second commit)

- Prior STOP deviations preserved, not retroauthorized: pre-commit `diff` exit `128` continuation, first normal commit invalid-object with HEAD unchanged plus undispatched renormalize, bare-only supplement wrapper mistyped expected hash plus unauthorized wrapper retry to commit, second ordinary commit sparse-absent refusal, omission-preparation initial wrapper `lexists` defect plus rerun without root return, and this attempt rename-enabled `status` failure continuation to commit.
- This attempt `commit` exit `128` with HEAD advance preserved; no second commit/amend/reset/force/hook-bypass to hide failure. Candidate log shows single new commit after starting source.
- Unique `scoped-snapshot-attempt-20261204T014123Z` logs/marker and all earlier failed states preserved; durable packet copies under `raw/preserved-scoped-attempt-20261204T014123Z/` are byte-exact (71 files, mapping with sha/bytes), originals untouched in ignored runtime.

## Verdict

**GO_RETAIN_EXISTING_SNAPSHOT.**

All `12347` snapshot blobs/modes/contents actually available, regular only, index-tree equal; exact `11025A/17M/30921D` vs starting source with `no-renames` (rename-enabled correctly refuses on omitted old content); source `776` unchanged; footprint `11522` retained; `45` Git-only retained; `30921` omissions exact with no other deletions; new `4` scope plus `28` review exact; both States pending/null/arch-established with expected bytes; bare still source-only with no Profile branches.

Root may separately authorize retaining **this same commit** by normal local push (create both Profile-named local branches at this snapshot, change only new-copy origin URL to absolute sibling bare, one normal push, then verify bare/tracking branches plus `12347` blob availability in bare and pending predicates). No second commit/amend to hide the display failure; no auto Production/main/Draft/PDF/R4/new code/crawl; no authoring of final binding here. Ordinary Commit/Push Human-owned; stop before genuine Human Decision.

Tool: read-only Git + mechanical PythonInventory, scratch `/tmp/opencode` only, no subagents; docs `write` for this packet only, no source/runtime/tests/Git mutation.

(End — counts/pins mechanical in `independent-snapshot-resolution-machine.json` + `raw/`.)
