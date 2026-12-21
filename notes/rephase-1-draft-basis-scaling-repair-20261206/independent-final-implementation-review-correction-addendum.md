# Addendum — §7 narrow lexical path fix (correction to prior GO)

Prior `independent-final-implementation-review.md` GO accepted “aliases refused later,
no silent narrowing”. Root §7 correctly found this incomplete: `os.path.abspath`
collapses `..` before later ancestor checks, so raw `link/../input.json` could
silently select the normalized alternative. Prior GO miss is disclosed and preserved;
historical 13-test / 15-test snapshots and separate focused-3 run are preserved,
no forced count sum. This addendum reviews only the §7 narrow fix.

## Verdict

**GO_TO_SOURCE_EPOCH_AND_REAL_VALIDATION — §7 narrow fix complete, prior bounded core retained.**

Changed delta is exactly runner + focused test; other 4-runtime interfaces/guards from
accepted review retain bounded-only. Root may freeze and dispatch source epoch /
CURRENT / real validation after this.

## 1. Code — raw symlink-before-`..` refused BEFORE abspath

`run_drafting_synthesis_v2_interactive.py` (final pins below):

- `_refuse_alias_before_norm(lex_abs,label):35-70` walks lexical parts from `/`,
  lstat-ing each prefix, handling `.`/`..` on a lexical stack, refusing any symlink
  component including before `..`. `link/../input.json` refuses at `link`, never
  reads the normalized alternative. No alternate valid JSON chosen.
- `_resolve_author_paths:109-132` joins lexically `(repo_abs / arg)`, calls
  `_refuse_alias_before_norm` on `_state_lex` and `_input_lex` BEFORE
  `os.path.abspath`. Safe: aliases already refused, so collapsing `..` cannot hide
  one. `repo_abs` alone is resolved; state/input are not `.resolve()`d, preserving
  aliases for refusal. Original absolute/outside-repo + CWD-relative semantics kept
  (`Path(root)/absolute == absolute`, relative joined); only alias inputs refuse
  (selected tightening, not silent read of another file).
- `_check_no_alias_filesystem_rooted:73-106` provides separate no-follow ancestry
  rooted at filesystem path for outside input (lstat each component, `..` in
  normalized pinned path refused, leaf symlink also refused early; open
  `O_NOFOLLOW` is second gate). `_pin_file:135-186` outside branch calls it at
  entry (`157-162`), not skipped; `_recheck:445-495` calls it for outside input
  (`464-470`), so late parent alias is detected. Repo-bound pins enforce
  `relative_to(repo_abs)` + `low._require_no_symlink_ancestors` BEFORE
  `low._safe_read_bytes` (dev/ino checked). No leaf-NOFOLLOW-only gap.
- `_build:509-512` re-checks alias before any frozen read, so trap cannot reach
  frozen capture. State remains repo-canonical (`_refuse` + later `relative_to`
  + canonical checks); outside policy applies to author input only.
- `main:1144-1163` routing unchanged: probe `_load(state_abs)` (now alias-safe) →
  `_dm022_pinned_family` → PREARCH owned else LEGACY. Global `_resolve` tightening
  refuses aliases for both branches, but ordinary relative/absolute non-alias
  LEGACY inputs still succeed (positive controls below); no unselected LEGACY
  narrowing beyond selected alias refusal. Do not assert LEGACY alias inputs
  unchanged — they are now refused by design.

Narrowed `except` retained (`UnicodeDecodeError/JSONDecodeError/ValueError`,
`OSError/ValueError`, `ResearchAuthorityError` re-raised); no `continue`,
no `or False` fallback swallowing required deps.

## 2. Tests — 3 genuine, oracles honest about _build vs full run

Full single run: 18/18 PASS, `test-raw.json` UTC 2026-12-13T16:47:13–16:53:48,
wall 394.498s (unittest 394.035s), exit 0, cwd author candidate-work,
`TMPDIR=/tmp/opencode ... -v`. `final-full-stderr.txt` lists all 18 Ran 18 OK.
Author statement “old15 + 3 new” describes composition, not a sum of two runs:
authoritative evidence is the single 18-test process; historical 13/15 snapshots
preserved separately; `focused-new3-pass.txt` (73.572s, Ran 3 OK) is a speed
subset, not a replacement. No forced count sum.

- `test_symlink_before_dotdot_refuses_not_wrong_json:1311-1380` — two valid JSONs
  (repo WRONG headline vs outside good), symlink `linktrap→outside`,
  trap `linktrap/../<wrong rel>` refuses at `_resolve:1351-1352`,
  `_pin:1355-1356`, `_build:1360-1361` (alias seams, never reads wrong).
  Output scan (`1364-1368`) is secondary: if no draft outputs exist the loop is
  vacuous, but the three refusal asserts are the primary oracle (not vacuous).
  Positive control builds phase for genuine relative input (`1372-1374`,
  `_valid/_phase_active`), proving no narrowing for ordinary inputs.
  Honest scope: `_build` refusal, not full `_run_owned` with trap (correct —
  trap must refuse before outputs).
- `test_outside_and_relative_positive_controls_via_owned_run:1382-1404` —
  name overstates “via_owned_run”: actual coverage is `_resolve` + `_pin` +
  `_build_drafting_run_phase` for relative (`1391-1393`) and explicit outside
  absolute (`1397-1404`), original validators, `==` SHA, `_valid`. No full
  `_run_owned_interactive_phase` with outside input. Honest if read as
  _build-level positive controls (which is what path compat needs); do not cite
  as full-writer outside proof. Existing 15 already prove full writers with
  inside inputs both profiles.
- `test_late_outside_parent_alias_recheck_refuses:1406-1458` — outside input valid
  → `_build` → parent dir replaced with symlink to evil `{"evil":true}` →
  `_recheck_drafting_phase` refuses (`1437-1438` filesystem-ancestry seam).
  Evil-output scan (`1441-1447`) is secondary (vacuous if no outputs ran —
  phase never ran writer, correctly); primary oracle is the recheck refusal.
  Restore renames backup back; no fixture pollution.

Late-drift comprehensive 13-category owned `_recheck` from prior 15 retained;
stage-to-DRAFT_COMPLETE both profiles retained; real-owner expiry retained.
Old failures (`final-corrected-evidence/failed-*`) preserved; no lost raw.

## 3. Pins / scope (mechanically generated, no hand list)

From `narrow-path-fix-evidence-20261213T170000Z/file-pins.json` +
`mechanical-hashes.json` (verbatim):

- `scripts/run_drafting_synthesis_v2_interactive.py`: 67092B,
  `d2314ebbc12292c4b5447b8d42d186cfe7abe87ff4fd625c256da911cb4b6e0d`
- `scripts/survey_drafting_v2.py`: 23733B,
  `73f85ef4a349cbe2f6f82668a8b61991794c53525279843e20a11aa39119a532` (unchanged)
- `scripts/survey_drafting_v2_base.py`: 63926B,
  `48aec3ddbc6a5ac08b0420fb0c46b13f0965efb829ba344f0a4aabdcc4cbd271` (unchanged)
- `scripts/survey_stage_validation_v2.py`: 113110B,
  `cd0fa5c8a6a0cf590fe01ce5e067936effef0a995241c5dedb8fd4229bf06c3c` (unchanged)
- `tests/test_draft_basis_scaling_repair_v2.py`: 88458B,
  `ffcd7464dcde757074ae2d02433b9a5dc895efd18f352069521879e6f591a7b7`

Delta is runner + test only, as authorized §7. Other 4-runtime guards from
accepted review unchanged and bounded-only. HEAD still
`004269fbf09510942c0c510ed467c3af1b6651d8` / parent `2454e54e` / tree `0b45d1fd`
(`source-copy-identity.txt`). No real W34/SP, no source commit/CURRENT/pack claimed.

## 4. Residual (non-blocking)

- `test_outside...` name vs `_build`-only coverage (noted above); outside full-writer
  end-to-end not required for path-compat gate (inside full writers + outside
  `_build` + prior outside `_pin` suffice).
- Output-absence scans are secondary by construction; refusals are primary.
- Fixture `git reset --soft`-style restoration from prior late-HEAD test remains
  isolated-fixture only (recorded in prior review); §7 tests use rename/symlink
  restore, no reset.

(End of addendum)
