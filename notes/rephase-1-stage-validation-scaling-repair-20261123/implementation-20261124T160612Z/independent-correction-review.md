# Independent correction review — stage-validation scaling (22 PASS)

Role: fresh independent reviewer, not author/root/operator. Read-only. No project imports/runtime/tests/Git/network/subagents. Stdlib hash/stat only + source reads. Raw transcribed, not re-executed.

## Bound inputs

- Root FULL `astra-repair-resolution.md` §§1–7 ( §7 corrective dispatch controls). Prior `independent-implementation-review.md` CHANGES_REQUIRED B1–B8.
- Snapshot `snapshot-pre-correction-20261124T164056Z/` stage 83166 `087da028…` + test 23248 `82bdd1ce…` preserved.
- Draft corrected: `.rephase-1-editorial-runtime/stage-validation-scaling-implementation-20261124T160500Z/candidate-work`
  - `scripts/survey_stage_validation_v2.py` 104144B `76e8cf950ac018b2903556d7147a197ce4b3794d36a76c3ae5b3e9d6fe1a9af5` `0o664` (stdlib verified)
  - `tests/test_stage_validation_scaling_v2.py` 50201B `31fd393df3b8dc745d56fc7b89cfc29c1b333acb75de33628f3ae25cf737bb98` `0o664` (stdlib verified)
- Raw `raw-correction-20261124T170309Z/` exit 0 wall 256 `Ran 22 tests OK`, `stderr.txt` 22 names, `stdout.txt` category logs, `rev-parse.txt` e59, `source-pins-*.json` both new hashes, `diff-stat.txt` 1 file 927 insertions (diff vs e59 base), status inherited real-material deltas only.

## Verdict: CHANGES_REQUIRED (narrow public-compat only)

All prior strictness blockings B1–B8 are corrected. No new strictness gap except public output-argument compatibility. 22 green is strong partial evidence but does not yet authorize commit/rehearsal. No real operation yet.

Genuine corrections verified by read (no re-execution):

- Capture fail-closed: supplied JSON invalid refuses `659-668`, provenance/artifact shape + escapes refuse, no card/View duplicate enumerator `714-716` with LOW authoritative, reviews require expected SHA `251-270` with `result_path` refused not observed, cfg `contract_files` strict shape + string entries + no `.md` skip `277-298`.
- Safe IO: `_stage_safe_read:568-625` containment BEFORE open `581-586`, lstat non-symlink regular, `O_NOFOLLOW`, fstat dev/ino match, post-read ancestry recheck. Pins 6-tuple dev/ino, recheck dev/ino `302-312`, current_frozen safe re-read vs pins `559-578`.
- No fallback: `_is_optimized:830-837` propagates family errors, `False` only for non-PREARCH lifecycle or LEGACY family. Test `TestScalingOtherBranchesNoNewRequirements:866-881` proves False for other lifecycles + raises for malformed PREARCH.
- Lifetime: `_StageValidatedPhase` adds `active,effective,recorded_at,_valid:529-532`. Factory binds HEAD early/late + move check `359-389`, active/effective impl SHA + root/path cross-bind `410-444`, stores both. `_recheck:518-578` checks `_valid`, cfg anchor, LOW+stage pins, HEAD, active binding, lifecycle/triplet, pure guard `low.require_no_active_guard` + slots fresh, no duplicate full READY. `_validate..._phase:799-822` checks `_valid`, repo/State/state_doc/profile/cfg/current/artifacts/lifecycle/impl. `validate_stage:1744-1822` binds `recorded_at`, `try/finally` invalidates `_valid`. Factory failure publishes no phase — no outside reuse.
- READY dedup: factory initial `374` + ONE prepublish `1754` only; `_recheck` uses guard+slots, no full AG repeat.
- Report from pins: `_report_state_profile_refs:840-867` from LOW `state_pin/profile_pin` + lexical match, `_report_artifact_ref:870-878` from stage pins, no rebaseline. Expected bytes before write, exclusive `O_EXCL|O_NOFOLLOW:1232-1261`, ancestry pins + post-mkdir/post-write rechecks + dev/ino + readback equality `1777-1812`, per-file protection only, no global CAS claim, preserves owned output on failure.
- Mapping: initial authority via exact shared helpers `_profile/_current/_prior/_merge/_discovery/package basis/active/effective/true-R/E/upstream` `379-477`, full pin recheck before phase, no weakened producer. Preserves diagnostic defaults `_phase=None` + old `*args/**kwargs` wrapper pattern (tests wrap ORIGINAL with `*a/**k` and assert `_phase` forwarding `51-76,789-796,845-858`).
- LOW coverage: `_assert_low_covers_required:315-343` requires task/card/view/Discovery/Raw/manifest/package prefixes, X task/raw pair only if any X run (allows 0-run THEMATIC NOT_REQUIRED), supplement only if request wants it, no forced optional X/no-supp, empty reviews `[]` allowed (loop zero), artifacts missing still refused. No missed valid empty report row.
- No source-family/tool-proof expansion: stage validator control-root pin only, historical own-epoch distinct, no Contract8/member change.
- Tests actual public, no stubs: genuine HIGH-adopt Weekly/Thematic fixtures + 7 outputs, public validate→advance→arch pending Human; fault wrappers around ORIGINAL must-fire + immediate restore; targeted true prior CP file + CORE report drift `210-258` vs prior matrix; task/card/view via LOW prefixes `261-302`; Discovery/X/supplement via genuine supplemented fixture `305-352`; own-epoch batched `355-392`; dir_sets 5 exact missing/extra/symlink `395-457`; State/CFG-file/CODE/HEAD-meaningful-commit `460-553` (new fixture DB commit via `_git_env` + `add/commit`, `HEAD_MOVED` logged, no empty/bypass/config); supplied same-object mutation `742-772` (passes `supplied` direct, mutates same dict, asserts admitted SHA unchanged); report tamper/leaf-swap/ancestor-replace `606-739`; seam expiry/misbound + parent prepublish forwards-phase-then-guard `775-864`.

## Blocking: public output-argument compatibility

Worker returns frozen `output_lex` repo-bound, never CWD, returns `output_lex`. Root §5 preserves existing output-arg ordinary meaning + public signature. Original `validate_stage:1867-1870` writes literal `output_path` via `write_json` and returns SAME `output_path`. CLI joins relative to root `1901-1903`, but direct API may pass CWD-relative or outside-repo abs.

Actual new code:

- Factory `output_lex = _lexical_absolute(output_path, repo_root):540-548,659, ~809` rebases CWD-relative to repo. CWD-relative `Path("out.json")` becomes `repo/out.json`, not `CWD/out.json`. Wrong rebase.
- `_pin_output_ancestors:1110-1162`, `_lexical_output_precheck:1205-1229`, `_stage_safe_read:568-586` for readback all require `out.relative_to(repo)`. Outside-repo abs `/tmp/out.json` refused solely by helper containment. No forced output repo-only policy was selected.
- Returns `output_lex:1816`, not original `output_path`. Even inside-repo absolute, normed value differs from passed lexical; relative/outside cases diverge in location + identity. Tests assert `Path(str(ret))==Path(str(out)):73,124` but all outs are absolute inside fixture, so break is hidden.
- Related: `repo_root/state_path` stored as-passed, no CWD normalization. `_report_state_profile_refs:847-854` joins relative `state_path` to `repo_root`, not CWD — wrong when `repo_root != CWD` and `state_path` is CWD-relative. Original `_rel` uses `resolve()` (CWD-aware). Same class of break.

Fix required before GO (narrow, no broad source rework):

- Separate target-safe IO from repository-input safe IO. Keep `_stage_safe_read` repo-bound for inputs. Add target helpers with no `relative_to(repo)` requirement: absolute via CWD (`absolute = path if absolute else CWD/path`, normpath), lstat/no-follow/`O_NOFOLLOW`/`O_EXCL`, dev/ino + ancestry pins for its own location, allow outside-repo.
- Do not rebase relative output to repo. Resolve relative against CWD for IO, preserve original `output_path` value for return. Return SAME `output_path` passed (same lexical), not frozen repo-bound lex.
- Normalize `repo_root` internally to absolute (CWD-resolved once) for pinning/identity, accept relative inputs, store normalized for `==` checks or compare resolved forms. Same for `state_path` in report-ref comparison (CWD-resolved, not repo-joined).
- Existing per-file dev/ino + exclusive + ancestry logic stays; only containment scope changes for target.

Tests missing (ask targeted minimal tests, not broad fixes):

- CWD-relative output parity: with `repo_root` = fixture tmp, `CWD` = isolated tmp, `output_path=Path("rel-out.json")` must write `CWD/rel-out.json` (not repo) and return SAME relative Path.
- Outside-repo abs parity: `output_path=/tmp/outside-.../r.json` must write there and return SAME abs, with same-byte alias/ancestor refusal still enforced via target-safe pins.
- Optional: relative `repo_root` + relative `state_path` with `CWD != repo` still binds correct State/Profile pins and returns original output lexical.

No other blocking gap. Preserve all 22 passing oracles; add only the 2–3 parity cases.

## Durable scope / policy

- Hashes verified, modes `0o664`, `source-diff.patch` 976 lines vs e59 base (stage only in diff-stat; test new file untracked per status).
- Raw 22 names cover all promised categories with explicit `print` presence logs (`LOW_PINS`, `CURRENT_SUBCASE`, `PRIOR_SUBCASE`, `RAW_SUBCASES`, `SUPP_RAW_SUBCASES`, `OWNEPOCH_*`, `DIRSET*`, `REPORT_SUBCASE`, `PHASE_SUBCASE`, `STATE/CFG/CODE/HEAD_MOVED`). HEAD moved via meaningful fixture commit `67a0dcf->fd4dc61b`.
- Policy: NEW independent fixture DBs, process-scoped Git identity, `PYTHONDONTWRITEBYTECODE=1`, no author commit/real W34-SP/CURRENT/pack/advance. Whole NOT_READY/DM021+022OPEN/audit unstarted/quality-adoption-savings OPEN.
