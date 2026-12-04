# Independent omission-plan review — scoped snapshot (READONLY, no removal/commit yet)

UTC: `20261204T013614Z`

Role: fresh independent read-only reviewer of authorized scoped snapshot omissions, not operation author.

Human permission (literal, from operation resolution §8):

- 「はい、許可します。記録はしておいてください。続行してください。」
- 「続行してください」

This authorizes ONLY verified unavailable, non-required sparse historical path omissions from NEW review snapshot tree. Not permission to delete worktree bytes, rewrite old commits, fetch missing history, bypass hooks/object integrity, create approval, mutate Production or run reconstruct Git/commit/readback.

Authoritative plan reviewed: `notes/rephase-1-architecture-review-surface-20261203/omission-preparation-20261204T012413Z/` with `omission-report.md`, `omission-machine.json`, `omission-addendum.json`, `raw/` immutable plan. Initial `omission-preparation-20261204T012355Z/` incomplete (no omit/dependency/delta raw, empty retention) preserved as failed attempt; its lexists error and any local rerun after STOP are disclosed, not retroauthorized. See exceptions section.

## Boundaries verified read-only (no writes)

- NEW copy `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work`, sibling `review-origin.git`; independent `.git`, no alternates/commondir/shared objects, no symlinks/nested `.git`, inert origin, shallow preserved. See machine/raw for exact layout hashes.
- HEAD/tree unchanged vs diagnosed preindex and vs preserved index-before; index bytes/sha unchanged vs retention index-before. Counts mechanical in machine/raw: index total, distinct OIDs, H/S split, footprint, staged diff, HEAD total all match diagnosis and machine-pre. No index/HEAD/ref/config mutation performed here.
- Candidate `show-ref` only recovery base; bare only recovery base plus retained-source; no `weekly/2026-W34-v2-work` / `special/efficient-llm-2026-work` branches, no origin endpoint change/push. Read-only isolated Git with verified `.git`, Git root env scrub, `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0` only. No `status` refresh that rewrites index, no config/fetch/repack/hook bypass, no tree-write/commit diagnostics, no new tests/imports/project validators/runtime, no network/subagents/Production/reconstruct Git/readback.

## Omit derivation verified (mechanical, every row)

- Parsed current `ls-files --stage -z`, `ls-files -v -z`, footprint list, HEAD name list, staged diff list fresh; compared to immutable `raw/19-omit-rows.json` and `raw/19-omit-pathspec.nul`.
- Omit rows: paths count matches expected domain; distinct blobs count matches expected domain. See machine/raw for exact counts; prose cites counts only, no hand-transcribed hashes.
- EVERY omit row verified fresh:
  - stage `0`, flag `S` in both plan row and fresh index/flags; mode/OID equals fresh index entry.
  - worktree absent including no broken symlink (`lexists` false for all; zero present violations).
  - indexed object unavailable in candidate (all distinct blobs report missing via `cat-file --batch-check`; zero present violations) and unavailable in bare (all missing; no fabrication).
  - outside present footprint and outside source776/H present set; all under `sources/` or `surveys/` only (top split matches missing summary; no other top).
  - all in HEAD; none currently staged.
- NUL pathspec verified: total entries equals omit rows, unique equals total (no duplicates), trailing NUL only, sorted, zero pattern-like entries (`*?[` none), exact order equality to rows and exact set equality to rows. Direct use without hand transcription preserved.
- Remaining expected domain matches §8: S missing paths/distinct outside present footprint. No reseal on mismatch; STOP would have preserved raw. Current check shows no mismatch.

## Source/terminal/review mapping unchanged (bounded)

- Source776: all present, zero missing/mismatch per author `13-source776-ok.json`; independently H minus footprint equals source count, all H. No omit in source/H/footprint (omit intersection with H/footprint zero).
- Terminal20: author `14-terminal20-ok.json` checked/missing-mismatch zero; prior execution `verify-776-terminal` DST OK for State/checkpoints/scripts/tests and closure files per edition reused within scope, not re-sealed as continuous certification.
- Later preserved: W34 count with zero miss, SP count with zero miss per author `15-preserved-*.json`; prior execution `verify-43-closure` DST OK for products/research/Profile/State/config with one lawful SP before-image mismatch preserved (historical before-image, not current authority). None in omit (all H present, omit are S absent).
- 28 review mapping: execution `review-data-mapping.json` 28 entries exact retained evidence; inclusion-inventory `reviewed28` 28 entries exact set equality, zero sha/bytes mismatch, all in H and footprint. Original28 exact preserved, no overwrite, no future SHA. See machine/raw for counts; hashes in raw only.

## Dependency disposition (actual, static scope disclosed)

- Reused prior accepted stage full graph definition (hot path + closure) plus exact unchanged current working bytes (source776 + terminal + preserved) as in author `20-*`.
- Critical active State/PREARCH four refs/COPY/proof pointers via static byte scan + JSON exact-match over existing critical files: existing/total match expected; compared missing path set NOT referenced in active closure: intersection zero. See machine/raw for counts.
- Referenced candidates total matches expected; fresh check shows most H present plus two pipeline-state paths missing from index/HEAD/worktree entirely (disclosed, not in omit, not blocking; not critical). Omit intersection with critical zero, with referenced zero, with H/footprint zero. Remaining 45 S intersection with critical zero, with referenced zero.
- Static check scope disclosed: static byte scan only; no new semantic validator now. Later mandatory existing pending predicates must still pass post-snapshot with real snapshot identity. Absence alone was not relabelled as irrelevance.
- Full transitive validation NOT claimed. Bounded confirmation used instead:
  - prior full working-copy equality (execution full-file inventory DST/SRC) plus previous normal terminal validation bounded (execution terminal/43 closure DST OK) reused within scope;
  - omission cannot remove any current available worktree dependency because every omitted path is already absent worktree (`lexists` false) and every remaining available file is H present and not in omit;
  - recorded historical tool commits left untouched (HEAD unchanged, bare only recovery plus retained-source, no new history objects for omitted domain).
- Later actual existing pending checks mandatory; do not claim nonrequired all unproved semantic assertion.

## Preservation

- Old commits/source input/old raw pristine; no index removal/add/commit/push/config mutation/project imports/runtime/Git-root/network.
- Pre-index byte copy preserved in same authorized runtime `operation-retention/omission-preparation-20261204T012413Z/index-before` plus sha/stat/HEAD/refs snapshots; current index equals retention index-before (bytes/sha match, see machine/raw).
- New packet `omission-preparation-20261204T012413Z/report.md` + machine + raw with direct mechanical inventory, no manual computed hashes. Initial `012355Z` raw incomplete preserved separately.

## New scope docs and 45 Git-only gap (correction required)

- Three new scope files present as worktree files only, not in index/HEAD/staged (verified lexists true, not in H/S/HEAD/staged). Actual sha/bytes match author `22-new-scope-sha256.txt`; see machine `new-scope.json` and raw for pins, no hand transcription here.
- Inclusion-inventory lists physical H files count; omission-inventory lists omitted S paths count. Their sum plus 45 equals current index total. New index after `rm --cached` plus add3 equals H plus 45 plus 3. See machine/raw for exact arithmetic; prose cites structure only.
- 45 remaining S entries verified fresh:
  - all stage0 S, worktree absent (`lexists` false for all), object present in candidate and bare (all present via batch-check), all in HEAD, none staged, all under `sources/` or `surveys/` (majority edition execution/screening/evidence plus one weekly style).
  - distinct blob count small (see machine/raw), none critical/referenced, none footprint/source.
  - They will remain in new index after removal (new index = H + 45 + 3). They are Git-only (object-available but worktree-absent) and NOT listed in worktree inclusion-inventory (which lists H physical files only).
- **Correction 1 (required, no silent full-tree claim):** explicit supplemental retained Git-only 45 classification/inventory is necessary before execution. Must list each of the 45 paths/modes/OIDs with reason Git-available worktree-absent in HEAD not staged not critical, retained after removal, plus distinct-blob count and top breakdown. Current author packet has omission (30921) + inclusion (H) but no supplemental 45 file. Do not claim new tree equals worktree inventory alone. Proposed supplemental file (example name only, root to confirm): `review-data-retained/retained-gitonly-45-20261204T013614Z.json` with mechanical rows, self-excluding, operation record not approval. Until this exists, verdict cannot be unconditional GO.

## Proposed staged delta verified (structure)

- Current staged total with in-HEAD modifications and not-in-HEAD additions matches author addendum (see machine/raw for counts). Fresh check: staged in HEAD 17 paths (modifications, all H present, none omitted, sample includes edition architecture/candidate/checkpoints/State etc.), staged not in HEAD remainder (additions, all H present, none omitted).
- Three new scope files not in HEAD nor staged (to be added).
- Omit all in HEAD not in staged (to be deletions).
- Proposed after `rm --cached` plus `add3`: new index total equals H plus 45 plus 3; staged additions not in HEAD equals current additions plus 3; staged modifications in HEAD 17 unchanged; staged deletions head-not-in-index equals omit total; staged total names equals sum. Verified arithmetic in machine `addendum`-equivalent; see raw `verify-counts.json`. Scopes correct: additions are present H new vs HEAD, modifications are 17 H present, deletions are 30921 S unavailable historical only. No source776/current-required deletions.

## Concrete commands (PROPOSED ONLY, do NOT run yet)

Actual operations NOT authorized until root returns. One concrete attempt in SAME new copy only, after root authorization and after Correction 1 supplemental inventory exists.

Required command form (read-only-reviewed, literal, sparse-aware, no bypass):

```bash
# 0. cwd=workspace root, explicit dirs, read-only env scrub already validated
# 1. independent read-only confirmation (this review) re-ran raw checks + verified raw/19-omit-* + raw/20-* + retention index-before
# 2. after root authorization, ONE attempt in SAME new copy only:
#    GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null git --git-dir=<abs-cand-git> --work-tree=<abs-cand-work> rm --cached --sparse --literal-pathspecs --pathspec-from-file=<abs-packet>/raw/19-omit-pathspec.nul --pathspec-file-nul
#    GIT_... git --git-dir=<abs-cand-git> --work-tree=<abs-cand-work> add --sparse --literal-pathspecs -- review-data-retained/scope-permission-omission-20261204T012413Z.md review-data-retained/omission-inventory-20261204T012413Z.json review-data-retained/inclusion-inventory-20261204T012413Z.json review-data-retained/retained-gitonly-45-20261204T013614Z.json
#    GIT_... git --git-dir=<abs-cand-git> --work-tree=<abs-cand-work> commit -m "Architecture Human-review surface: scoped snapshot (deaa source + available closure + retained review, 30921 sparse-historical omissions, no approval)"  # normal hooks, process-scoped OpenCode Rehearsal Operator identity
#    # then origin endpoint + push per operation resolution ONLY on success, verify bare/tracking + pending predicates
```

- **Correction 2 (required):** author proposed `rm --cached --pathspec-from-file ... --pathspec-file-nul` without `--sparse` and without `--literal-pathspecs`, and `add -- <3 files>` without `--sparse`/`--literal`. For S sparse-absent entries, `--sparse` is required; literal handling is required to prevent unintended pattern expansion (verified zero patterns now, but literal guards future). No `--force`, no worktree deletion, no `--ignore-unmatch`/`missing-ok`, no `write-tree --missing-ok`, no hook-bypassing `commit-tree`, no fabricated object, no cache-tree trick, no reset/clean/broad `git rm`.
- Any wrapper/preflight failure STOPs with index/raw intact; no operator-authored new attempt. Use explicit bounded subprocess deadlines and numeric exits. No project validators yet in this step.

## Expected short verification composition post-snapshot (stage current pending API, no approval)

Must prove with real snapshot identity, not hashes/stubs/caller PASS:

- source776 unchanged; present research/State/dossier bytes retained (terminal/preserved/28 rechecked).
- full new snapshot objects available in candidate and bare (batch-check for new index, including 45 Git-only and 3 new scope files).
- actual Profile-branch/tracking reachability for both edition branches plus retained-source still at base; no forged tracking refs.
- normal pending-State/research/read-only Gate predicates with real snapshot identity (existing `validate_stage`, `validate_agent_state`, `_require_review_commit` reachability/bytes etc. per operation resolution), Human pending/null preserved.
- new snapshot intentionally differs from base full tree by declared unavailable historical-data omissions plus retained Git-only 45; source epoch/content remains base source, not source-only commit, not full recovery backup, not Production adoption.
- Do NOT invoke `record_architecture_approval`, lower-level approve, request-changes, or `drafting.validate_architecture_approval` as preparation probes. No new harness/framework/test suite.

## Scope exceptions/failures preserved (not retroauthorized)

- `omission-preparation-20261204T012355Z` incomplete (only up to worktree-hash/batch-check raw, missing omit/dependency/HEAD-tree/delta/scope-sha raw; retention dir empty) with initial lexists error and any local rerun after STOP disclosed, not retroauthorized. Authoritative plan is `012413Z` only.
- Prior prohibited-continuation disclosures preserved: pre-commit `diff` exit128 with unreadable object continued contrary to STOP; first normal commit `invalid object` with HEAD unchanged; unauthorized renormalize followup with empty outputs; bare-only supplement wrapper STOP then new wrapper with mistyped expected SP Architecture CP hash then unauthorized wrapper retry to commit without returning to root; second ordinary commit failure on sparse-absent indexed blob; unchanged-full-tree snapshot cannot be claimed complete (S missing domain remains partial-history limitation).
- Setup qualification preserved: equal regular-file counts and sampled inodes not all-byte/inode certification; footprint manifest prose transcription error uses frozen manifest/machine readings, not malformed text; `no Git` footer incorrect for setup which did authorized isolated read-only Git.
- Current static scope disclosure preserved: static byte scan only, no new semantic validator; later mandatory existing pending predicates still required.
- Two referenced pipeline-state paths missing from index/HEAD/worktree entirely disclosed (not in omit, not critical, not blocking).
- No new source edits/import/Git writes/tests/network/subagents/Production/reconstruct Git/status/readback performed here.

## Verdict

**CONDITIONAL GO after 2 concrete corrections, otherwise HOLD.**

- Exact omit set, pathspec, counts, HEAD/index preservation, source/terminal/preserved/28 mapping, dependency non-intersection, staged-delta structure all verify.
- Do NOT execute removal/add/commit/push yet.
- Required before root authorizes execution:
  1. Add explicit supplemental retained Git-only 45 inventory (mechanical paths/modes/OIDs, reason, HEAD/staged/availability, non-critical, top breakdown) as operation record, self-excluding, no future SHA.
  2. Use corrected `--sparse --literal-pathspecs` command form above for both `rm --cached` (NUL pathspec file) and `add` (explicit 3 plus supplemental 45 file), with no bypass flags.
- After corrections, root to issue one concrete attempt; independent reviewer to re-verify retention index-before, new snapshot identity, bare/tracking, and short pending verification composition before any Human decision. Stop before genuine Human Decision; no auto Production/main/Draft/PDF/R4/new code/crawl.

(End — counts mechanical in `independent-omission-plan-review-machine.json` + `raw/`; prose contains no hand-transcribed hashes.)
