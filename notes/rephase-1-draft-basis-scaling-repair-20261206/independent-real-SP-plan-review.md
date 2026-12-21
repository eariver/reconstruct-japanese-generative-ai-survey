# Independent real SP setup/plan review — exact SP retry (no child yet)

Role: author-independent setup/plan reviewer, not implementer/runner.
Scope: root `astra-repair-resolution.md` §§12–13 (W34 success + SP preparation),
SP packet `drafting-synthesis-20261206/drafting-exec-SP-real-20261214T140505Z/`
(`parent_drafting_sp_real.py` 36978B `99ac30a0…`, `plan-SP-draft-real.json` 16753B
`45f49d0d…`, `prep-SP-real-machine.json`, DATA `01` failed preserved + DATA `02`
pass, no `raw-drafting-SP-real`), W34 success (child 0/postOK 378.237s, 13 files,
physical now 12327) as immutable carry, frozen `expected777-manifest.json`
(195378B `873b84aa…`), NEW `draft-basis-scaling-real-20261213T172251Z/candidate-work`
(execution `4daf304f…`, parent `004269…`, tree `8166e6ca…`).
Method: read-only (`read` + `grep` + stdlib `hashlib/pathlib/stat/os` worktree bytes,
read-only `git --git-dir/--work-tree` on independent dirs only with
`GIT_CONFIG_NOSYSTEM=1/GLOBAL=/dev/null/OPTIONAL_LOCKS=0/NO_LAZY_FETCH=1`,
`workdir /tmp/opencode`). No project imports/writer/validator/tests, no Git writes,
no source/State/ref/config/network, no reconstruct `status/HEAD/log` (quarantined per
§10, never repeated/used as authority), no subagents.

## Verdict

**GO_EXACT_SP_REAL_RETRY — SP setup + plan + SAME-parent DATA 02 accept exactly one real SP writer.**

No SP child has run (`raw-drafting-SP-real` absent, no `000-top-child`, no UTC-end real).
Post-failure partial preservation, 1200s owned-PG/nested-inherit/no-child/exclusive-marker
rules, 21-write allowance (W34 13 immutable, States unchanged), and parsed return semantics
are plan-enforced and DATA-proved for preconditions. Functional runtime quality and Gate
success are NOT inferred here. Single SP dispatch only on root order. No Human reapproval,
no whole-source re-cert beyond the checks actually performed.

## 1. Execution / source / approval identities (distinct by design)

- Execution HEAD `4daf304f6e5f9682b4cb1724c3be313bc3202336`, parent
  `004269fbf09510942c0c510ed467c3af1b6651d8`, tree `8166e6ca9ea638302a6a4b3b657fefa2429ccd73`
  (live `rev-parse HEAD/HEAD~1/HEAD^{tree}/HEAD~1^{tree}` + `ls-tree -r HEAD --name-only | wc -l` = 12357).
  Source retention `deaa75b0…` (old776 `author_head`, NOT execution HEAD/parent/tree;
  parent enforces `snapshot.head/parent != source_retention_head`,
  `retention == old manifest author_head`, `new777.old776_manifest_sha256 == old manifest sha`).
  Approval refs stay at `004269` (NEW + bare `weekly/2026-W34-v2-work`,
  `special/efficient-llm-2026-work`, origin tracking at 004269; bare `retained-source/deaa`,
  `codex/rephase-candidate-recovery b40de60` preserved). Reviewed `2454e54e…` is ancestor of
  `004269` (live `merge-base --is-ancestor` true). Old bare lacks `4daf`
  (`cat-file -t 4daf` fatal — expected: current tree candidate-only).
  Execution HEAD is deliberately distinct from approval ref; do NOT require equality.
- Frozen manifests: old776 `2d340788…` (188236B), new777 `873b84aa…` (195378B, intended 777).
  New777 vs live worktree: **ALL 777 checked, 0 bad** (`stat.S_IMODE` vs manifest
  `physical_mode` covering 100644/0o664 and 100755/0o775, `len == bytes`, `sha256 == manifest`;
  not a weak string-prefix check). Changed pins match plan + live bytes:
  runner 67092 `d2314ebb…` (1167 lines), agent wrapper 995B `9f889b97…` (27 lines,
  `current_stage_basis_override + runpy interactive`, no bare legacy dispatcher),
  base 63926 `48aec3dd…`, v2 23733 `73f85ef4…`, stage 113110 `cd0fa5c8…`,
  test 88458 `ffcd74…`. New-test file is expected-test scope, not a shipped-code change.
  All 39 `sha256` strings in current plan are full 64-hex (`[0-9a-f]{64}`, 0 malformed —
  no hand-truncated hash/prefix as in the failed attempt).

## 2. Committed material: tree −45 +2 inputs +W34 13 → 12327; SP +21 → 12348

- NEW index `ls-files | wc -l` = 12357, `ls-files -v | grep -c ^S` = 45 skip-worktree,
  sparse-checkout cone lists the 8 top dirs; worktree physical (excluding `.git`,
  `find -type f`) = **12327** = 12357 −45 +2 inputs +13 W34 (pre-SP baseline).
  Post-SP allowance 12348 = 12327 +21. `find -type l` = 0 symlinks.
  45 skipped = `sources/2026-W34/…` (44) + `surveys/weekly/2026-W34/jgaisurvey.sty` (1),
  matching `gitonly e97f2b83…` (12008B inventory); `new_present45 = 0` (setup).
  No wrong-45 hydration (skipped paths are historical screening/prepared/raw + sty, not source).
- The 2 untracked files are exactly the reviewed inputs copied separately
  (`status --untracked-files=all | grep ^??` shows only these 2):
  W34 R2 40708 `41c1dd94…` (runtime == `w34-draft-input-proposal-r2.json`),
  SP R3 48299 `4ffea597…` (runtime == `sp-draft-input-proposal-r3.json`).
  No source rollback: original/author/bare byte-exact; exclusion applies ONLY to NEW copy.
- Old unaccepted SP14 (14 files, 2940925B per `sp-partial-prefix-manifest-20261206.json`
  + setup `present_14_count 14 / present_14_total_bytes 2940925 /
  states_draft_pending_null_no_checkpoint`) retained in old runtime/bare;
  `committed_has_no_prefix` true (14 never in 004269/4daf trees), `new_present14 = 0`
  (no `sources/SP-*/draft` dir in NEW copy). No State rollback (both States
  `ARCHITECTURE_ESTABLISHED/approved`, `draft: pending`, `next: stage:drafting-synthesis`,
  SP 5227 `12f404a7…` + W34 5084 `e3fe8037…`, verified live bytes).
- Authority retained: 2 States + 8 Gates (SP 700/700/1605/388 + W34 674/674/1514/362,
  all verified live) + memo `review-data-retained/human-decisions/architecture-approval-20261205.md`
  + approval refs + reviewed-2454 ancestry + 14 old arch products (per setup).
  CORRECTION to prior wording in this same review (“All 34 Draft slots absent” /
  “W34 13 verified 0/13 present at plan time”): the correct fact is **W34 13 PRESENT
  immutable / SP 21 ABSENT** at SP plan/DATA02 time. W34 13 were already present when the SP
  packet was prepared (W34 child 0/postOK 2026-12-14T13:50:13Z precedes SP prep);
  “0/13” was a prose error, contradicted by this review’s own §3 `w34_carry` 13/13
  live-match and worktree 12327 checks. No plan/code/data change; verification code
  correctly proved 13 present. SP 21 absent (no `sources/SP-efficient-llm-2026/draft`
  dir). Current worktree 12327 confirms W34 13 present + SP 21 still absent.

## 3. W34 carry 13 (immutable) + R2/R3 prose (no new quality finding)

- SP plan `w34_carry` 13/13 verified live against NEW worktree (regular file,
  `S_IMODE == 0o644`, `len == bytes`, `sha256 == plan`): archive 40708 `41c1dd94…`,
  P1-pkg 926437 `5baf14…` / P1-res 51298 `959d9b…`, P2-pkg 932478 `2026d4…` / P2-res
  49495 `e517fe…`, P3-pkg 893907 `635e5b…` / P3-res 35792 `e32cfc…`,
  P4-pkg 899831 `bd01b4…` / P4-res 43251 `25674e…`, P5-pkg 872651 `693ea7…` /
  P5-res 30754 `b3516b…`, syn-in 242882 `fa0c87…` / syn-res 2310 `6f017b…`.
  All `phys 0o644`, all hashes 64-hex. This matches the actual W34 child/postOK
  (exit 0, 378.237s, pid/pgid 3962098, 2026-12-14T13:50:13Z, 13 outputs, archive
  parsed == R2 input per `w34_real_proof`), not guessed future values.
  `indep-w34-generated13` binding is via these same produced-file bytes (plan
  `w34_carry` mechanically lists path/bytes/`phys`/sha256).
- R3 semantics unchanged: `sp_r3_counts` =
  `9pkg/61blocks(9H+52F:PARA31+BULLET3+TABLE9+NOTE9)/130DIDs-missing0-extra0-HOLD0/
  PRIMARY14(p4x5/p5x5/p6x1/p7x1/p9x2)/SUPPORTING116/15obligations-LIMITATIONS/
  199bounds(5/23/20/37/16/25/23/15/35)/deck8-8-5-5-5-7-5-4-4-3-3`;
  R2 proposal 48302 `e8808d32…`, R3 readable 36848 `7316aad6…`, R3 change-notes 4016
  `30e0a7bd…` all verified live (`sha256 == plan`, `len == bytes`).
  R3 vs R2 is the previously reviewed narrow prose-only diff (no DID/HOLD/claim change);
  no new quality finding is made here (prose bytes bound, not re-judged).

## 4. Git object separation (full sets) + tree identities

- NEW vs OLD-author `.git/objects`: `find -type f | wc -l` = 3842 / 3842; full
  `(st_dev,st_ino)` sets via `os.lstat` over ALL object files: **0 shared inodes**,
  0 `st_nlink>1` in either store. Not a 1000-sample claim. No `objects/info/alternates`,
  no `commondir`; `info/` holds only `exclude` + `sparse-checkout`. No symlinks in NEW worktree.
  Remotes: NEW `remote.origin.url` = saved real review bare (read-only tracking, no push).
- Current `8166` tree candidate-only (NEW `ls-tree` 12357 incl. skip entries; OLD bare,
  predating the epoch, has approved `0b45` 12356 but not `8166`/`4daf` — expected,
  not a gap). Approved `0b45` tree in BOTH new candidate and old bare
  (`approval_snapshot` 12356/0b45/parent 2454). No ref fabrication/old-bare push/origin change.

## 5. Guards / pins / wrapper / CLI (read, not executed)

- VCurrent plan pins guard `content_guard.py` 19030B `141f0093…`; parent checks
  `sha256 + bytes` BEFORE `sys.path` insert, then uses proved `run_supervised` only
  (`parent:24-33`). No project imports in parent (`grep import survey|from scripts` empty).
  `child_argv_shape` is normal agent-first unchanged
  (`python3 -m scripts.run_drafting_synthesis_v2_agent --repo-root <ABS>
  --state sources/SP-efficient-llm-2026/production-state.json
  --input sources/SP-efficient-llm-2026/execution/drafting-synthesis-sp-r3-20261206/sp-draft-input-r3.json`;
  all strings, absolute repo-root, relative state/input, wrapper 27 lines + interactive
  1167 lines checked source-only, no bare legacy dispatcher).
- SP variable surface vs proved W34 parent: 9 pkgs / 21 slots / 9 package_ids
  (`p1-bottleneck…p9-capstones-measurement`) / 130 DID / 15 obligations / 199 bounds
  replace W34's 5/13 with the same supervisor shape (1200s owned `Popen` TERM5/KILL/reap,
  nested metadata children in owned PG, `agent-first` 9-loop module, no `.get` fallback,
  complete pre source777/Root/inputs/W34-carry/nonallowed set, strict 64+size,
  old bare lacks 4daf so no marker bug). No fixed-source assumptions
  (all expected bytes come from frozen777 manifest + live plan pins, not an old 4-script list).

## 6. SAME-parent preflight DATA/REAL, 13-write allowance, deadline/marker/preservation

- SAME `parent_drafting_sp_real.py` serves DATA and later REAL via `--data-preflight`
  calling the SAME `parent_preflight` function then STOP with no child/project import;
  no divergent duplicate gates. DATA `02`
  (`data-preflight-SP-real-02/`, `mode.txt = DATA-PREFLIGHT-SAME-PREFLIGHT-NO-CHILD`,
  `summary.json` = `DATA-PREFLIGHT / head 4daf / physical 12327 / input_ok /
  outputs_absent / w34_carry_ok / states_approved / source_retention_ok / real_raw_absent`)
  covers complete code/state/ref identity categories (HEAD, tree, cat-file, reviewed-ancestor/type,
  candidate/approval ls-tree, bare refs/config/track, `009a-bare-has-4daf-check` correctly records
  bare-missing-4daf,   `009b-lstree-bare-approval`, batch + config + showref + state-bytes).
  DATA `01` failed preserved, DATA `02` pass (not “01/02 failures”); `02` does not
  erase `01`. Original setup-worker reconstruct `status/HEAD/log` + local preflight-retry
  deviations are quarantined per §10 (this review ran no reconstruct Git and cites them only
  as preserved failures, never as authority); no zero-worker-readback claim.
- 13-write W34 carry is immutable (verified §3; plan `w34_13_existing_protected`,
  post-SP writer must not touch W34 paths). 21-write SP allowance is exactly
  `allowed_new_outputs` (9 package/result pairs + synthesis pair + archive = 21,
  `allowed_new_outputs_count 21`); W34 State file not writable, SP States not advanced
  by writer (`sp_state_note`: `writer never advances State; pre==post byte-exact`).
  `seen == pre +21` (12348) with W34-13 unchanged, HEAD/refs/config/States/Gates/source
  unchanged, archive parsed == R3 input, per-pid `package_id/issue/runner/headline/deck/text/type`
  + trailing `CLAIM_BOUNDARY`, synthesis runner/profile/publication == input.
  Deadline 1200s proper owned PG (`pre-*-pgid/new-session`), nested inherit,
  per-check `deadline-sec/timeout` + UTC/wall logs, no child yet in DATA mode
  (no `000-top-child`, no real UTC-end), exclusive DATA marker
  (`data-preflight-SP-real-02/exclusive-marker.txt` `parent-drafting-SP-real DATA pid/utc`
  unique), `real_raw_root …/raw-drafting-SP-real` MUST_BE_ABSENT (verified `lexists` false).
  Post-failure partial preservation, no retries (failures retained, no rewind).

## 7. Honest failed-prep qualification (deviation NOT retroauthorized)

- DATA `01` failed correctly: `failure.txt` =
  `W34 carry sha != plan sources/2026-W34/draft/v2/packages/P5-infra-economics-creative/draft-package.json`
  (plan-typo 3 truncated W34-carry hashes 60/62/63 vs actual 64, per `prep-SP-real-machine.json`).
  Old `01` raw is fully preserved (219 entries incl. per-check argv/cwd/deadline/env/exit/killed/meta/
  new-session/pgid/pid/stderr/stdout/timeout/UTC/wall + `plan-path.txt` →
  `…/plan-SP-draft-real.json` + `plan-sha256.txt` = `4f494d79…` old plan).
- Author then locally corrected the same `plan-SP-draft-real.json` path in place to current
  16753B `45f49d0d…` and reran to DATA `02` pass **without root RETURN** — a STOP deviation
  (root §§9–10: any unexpected setup/plan failure stops for root before repair/retry; cf. §10
  quarantines). The later DATA `02` pass does NOT retroauthorize that retry.
- Consequence: old plan bytes are **lost as a file** (same path overwritten; only old sha
  `4f494d79…` retained in `01/plan-sha256.txt`). Report the loss plainly; current plan
  `45f49d0d…` is independently validated on its own merits below and is NOT justified by
  “the retry succeeded”. DATA `02` (`02/summary.json` exit-0 equivalent, `mode.txt`,
  `exclusive-marker.txt`, full per-check logs, `plan-sha256.txt` = `45f49d0d…` = live file)
  is genuine SAME-parent evidence for the CURRENT plan only.
- Current plan `45f49d0d…` stands on its own: all 39 `sha256` strings full 64-hex,
  W34 carry 13/13 live-match (§3), R2/R3/notes live-match, source777/States/Gates live-match,
  DATA `02` preconditions all pass. GO below authorizes the CURRENT plan file only.

## 8. Scope qualification (what this GO does not claim)

- Functional runtime quality and Gate success are NOT inferred (SP prose/refs bound, not judged;
  semantic review + normal validation + genuine Gate decision remain later).
- No Human reapproval (genuine approved 004269 + reviewed 2454 reused; execution 4daf distinct).
- No whole-source re-cert beyond ALL-777 + available-material checks performed
  (other committed bytes covered by tree counts + pre-inventory 12314, not per-file rehash here;
  complete applied-proof comparison is the separate delivery step).
- Single exact SP dispatch only on root order (1200s owned TERM5/KILL/reap, adequate outer buffer).

## 9. Correction addendum (own review only — no source/plan/data mutation, no rerun)

- Root correctly caught this review’s “34 slots absent (13+21)” / “0/13 present at plan time” /
  “01/02 failures” phrasing as contradicting the checked facts (W34 13 PRESENT immutable,
  SP 21 ABSENT; DATA 01 failed, DATA 02 passed). Corrected in §2/§6 above; the underlying
  verification code was already correct (`w34_carry` 13/13 live-match, worktree 12327,
  no-SP-draft-dir). This is a prose-count correction in the reviewer’s own file only:
  no plan/code/data change, no test rerun, no Git operation. GO remains bounded (same scope).
- If the verification code had actually checked “34 absent” contrary to DATA (i.e. asserted
  W34 outputs missing while DATA proves them present), that would be a blocker requiring a
  recheck, not a paper fix. That is not the case here: live `w34_carry` 13/13 + `ls`
  5 package dirs + physical 12327 all prove W34 13 present; SP 21 absent proved by missing
  `sources/SP-efficient-llm-2026/draft` dir. No blocker.
- No retrospective clean claim: author DATA 01 failed on 3 truncated W34-carry hashes
  (60/62/63 vs 64), the same `plan-SP-draft-real.json` path was overwritten in place to
  current 16753B `45f49d0d…`, old plan bytes are lost (only old sha `4f494d79…` retained in
  `01/plan-sha256.txt`), and the correct+rerun to DATA 02 happened without root RETURN —
  a STOP violation. Stated plainly, not retroauthorized by DATA 02’s pass.
- Exact counts (reaffirmed, unchanged): pre-SP baseline **12327** = 12357 −45 +2 inputs +W34 13;
  post-SP allowance **12348** = 12327 +21. Code/plan pins unchanged (mechanical file hashes,
  not hand copy): parent `parent_drafting_sp_real.py` 36978B
  `99ac30a0a1050fe72f8457cfff32d1d2eaeb825f7aa06ff57aae9862f4948c36`,
  plan `plan-SP-draft-real.json` 16753B
  `45f49d0d9a7398b1d804ac9c16db4431ad8aca229bc6d4cc7380c86d1cca217b`.

(End of review)
