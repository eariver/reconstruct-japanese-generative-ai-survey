# Omission preparation — scoped snapshot plan (READONLY, no removal/commit yet)

UTC: `20261204T012413Z`

Human permission (literal, §8):

- 「はい、許可します。記録はしておいてください。続行してください。」
- 「続行してください」

This authorizes ONLY verified unavailable, non-required sparse historical paths omission from NEW review snapshot tree. Not permission to delete worktree bytes, rewrite old commits, fetch missing history, bypass hooks/object integrity, create approval, mutate Production or run reconstruct Git/commit/readback.

## Boundaries verified read-only

- NEW copy `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work`, sibling `review-origin.git`; independent `.git`, no alternates/commondir/shared objects, no symlinks/nested `.git`, inert origin, shallow preserved.
- HEAD/tree unchanged vs prior diagnosis mechanical (see `raw/01-*`, `raw/02-*`, `omission-machine.json` for exact values; no hand-transcribed hashes here).
- Candidate `show-ref` only recovery base; bare only recovery base + retained-source; no `weekly/2026-W34-v2-work` / `special/efficient-llm-2026-work` branches, no origin endpoint change/push.
- Index total 43264, footprint 11522 (11491 edition +31 retained), staged diff 11038, source776 all present, terminal20 + preserved 43/42 all present (SP lawful before-image excluded). See machine/raw for mechanical counts.

## Omit derivation (exact, mechanical)

- Parsed `ls-files --stage -z` 43264 records, `ls-files -v -z` flags, footprint 11522, source776 manifest, `cat-file --batch-check` distinct 29947 (candidate + bare), `hash-object` WITHOUT `-w` 11522 worktree hashes.
- Each omitted entry is stage0, flag S, worktree absent including no broken symlink (`lexists` false), indexed object unavailable in candidate, outside present11522 footprint and source776, under `sources/` or `surveys/`.
- Omit rows: 30921 paths, 25801 distinct blobs, all `sources/` or `surveys/`. Full rows in `raw/19-omit-rows.json`, NUL pathspec in `raw/19-omit-pathspec.nul` for direct use without hand transcription.
- Remaining expected domain matches §8: 30921 S missing paths /25801 distinct outside present footprint. No reseal on mismatch; STOP would have preserved raw.

## Dependency disposition (actual, not absent-thus-nonrequired)

- Reused prior accepted stage full graph definition (integration-map hot path + closure: State/Profile/config/checkpoints/typed PREARCH records/COPY/proof/decision/completion/true root/effective Discovery/Screening/X/supplements/tasks/results/cards/Views/Ledger/completeness/7+7 products/dossier) + exact unchanged current working bytes (source776 + terminal20 + preserved43 verified above).
- Resolved critical active State/PREARCH four refs/COPY/proof pointers via static byte scan + JSON exact-match over existing critical files (State/Profile/config/checkpoints/PREARCH/COPY/proof/products). Compared missing path set NOT referenced in active closure: intersection 0 (see `raw/20-intersection.json`, `raw/20-referenced.json`, `raw/20-dependency-disposition.json`).
- Static check scope disclosed: no new semantic validator now; later mandatory existing pending predicates (`validate_stage`, `validate_agent_state`, `_require_review_commit` reachability/bytes etc.) must still pass post-snapshot with real snapshot identity. Absence alone was not relabelled as irrelevance.

## Preservation

- Old commits/source input/old raw pristine; no index removal/add/commit/push/config mutation/project imports/runtime/tests/Git-root/network.
- Pre-index byte copy preserved in same authorized runtime `operation-retention/omission-preparation-20261204T012413Z/index-before` + sha + stat + HEAD/refs/config snapshots.
- New packet `notes/rephase-1-architecture-review-surface-20261203/omission-preparation-20261204T012413Z/report.md` + `omission-machine.json` + `raw/` with direct mechanical inventory, no manual computed hashes.

## New scope docs (allowed new data only)

- Added under `review-data-retained/` in current new copy only (original28 exact preserved, no overwrite, no future SHA): scope-permission + self-excluding omitted/included inventories (see next section). They are operation records, not independent editorial approval.
- Proposed staged delta (for independent read-only confirmation BEFORE execution): current staged 11038 new-file additions (footprint new vs HEAD) + 3 new scope docs as additions; plus 30921 staged deletions (omit S entries vs HEAD) after authorized `git rm --cached` on ONLY NUL pathspec paths. No source776/current-required deletions. Exact row list + NUL pathspec in raw; do NOT execute yet.

## Concrete commands (PROPOSED ONLY, do NOT run yet)

```bash
# 0. cwd=workspace root, explicit dirs, read-only env scrub already validated
# 1. independent read-only confirmation (root reviewer) re-runs this preparation script's raw checks + verifies raw/19-omit-* + raw/20-* + retention index-before
# 2. after root authorization, ONE attempt in SAME new copy only:
#    GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null git --git-dir=<cand-git> --work-tree=<cand-work> rm --cached --pathspec-from-file=<packet>/raw/19-omit-pathspec.nul --pathspec-file-nul
#    GIT_... git --git-dir=<cand-git> --work-tree=<cand-work> add -- <3 new scope files explicit paths>
#    GIT_... git --git-dir=<cand-git> --work-tree=<cand-work> commit -m "Architecture Human-review surface: scoped snapshot (deaa source + available closure + retained review, 30921 sparse-historical omissions, no approval)"  # normal hooks, process-scoped OpenCode Rehearsal Operator identity
#    # then origin endpoint + push per §4.5 ONLY on success, verify bare/tracking + pending predicates
```

Any wrapper/preflight failure STOPs with index/raw intact; no operator-authored new attempt, no `write-tree --missing-ok`, no hook-bypassing `commit-tree`, no fabricated object, no cache-tree trick, no reset/clean/broad `git rm`.

(End — counts mechanical in `omission-machine.json` + `raw/`; prose contains no hand-transcribed hashes.)
