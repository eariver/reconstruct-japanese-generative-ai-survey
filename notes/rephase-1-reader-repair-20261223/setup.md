# Reader repair setup — 2026-12-23

**SETUP_COMPLETE / PASS.** No discrepancies in source, copy, Git identity, or preservation.

## Copy

- Source preserved: `.rephase-1-editorial-runtime/draft-basis-scaling-real-20261213T172251Z/candidate-work`
- New independent copy: `.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work`
- Full regular-file byte copy including `.git`: 12,354 worktree files (349,249,197 B) + 3,876 `.git` files (83,647,382 B); new files/dirs and new inodes only; no symlinks/special files copied; no commondir, no alternates, no links.
- Absolute copy path: `/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work`
- Mechanical record: [setup.json](setup.json).

## Checks before/after

- Saved SP post-inventory (`notes/rephase-1-draft-basis-scaling-repair-20261206/stage-advance-preparation-20261220T163700Z/raw-advance-SP/post-inventory.json`, 3,246,789 B, SHA256 `619648ea08a5b34bf6944f5a8a2cba01f8ccdde2f45900650a8ad70d50f26a16`): 12,354 entries; 0 missing, 0 extra, 0 SHA256 mismatches, 0 physical-mode mismatches; no `.git` key; no symlinks/nonregular files.
- Source 777 manifest (`notes/rephase-1-draft-basis-scaling-repair-20261206/source-epoch-20261213T170522Z/expected777-manifest.json`, 195,378 B, SHA256 `873b84aa3965fee4f60ea4d84fec0c62a1a39f07684a418db6af092a8d9090c5`): 777/777 present with matching bytes, SHA256 and physical mode; all in post-inventory.
- Git-only retained inventory (`review-data-retained/git-only-retained-inventory-20261204T013614Z.json`, 12,008 B, SHA256 `e97f2b83a92b144e9564f4ac31b0c1774e731773f4dabdba4fb7de0e2d02d755`): 45/45 unique paths absent (44 `sources/2026-W34`, 1 `surveys/weekly`; 23 OIDs); 0 present on disk, 0 in post-inventory, 0 in 777 manifest.
- New copy worktree inventory matches source, post-inventory and 777 subset exactly: 12,354 files, 349,249,197 B, inventory SHA256 `c2a2ca42386643da74f31a8f90a4077f5606e0d5de7f8986a2b9353cc52c2aae`. New `.git` is byte-identical to source `.git`: 3,876 files, inventory SHA256 `21d8e71b8131eff844b6f05cf0737883398a0b5300629e9e436f29ccf52261b1`; 3,842 object files (80,954,840 B, inventory SHA256 `8c3f6ef6cf608fbef5bd29b645534db1909749103455956737e6a9b8aee378f3`); `.git/config` `596bc2ef…` and `config.worktree` `bfefdfeb…` byte-identical to source; `realpath` equals path; no commondir/alternates.
- Inode separation: source vs new all-file overlap **0**, worktree overlap **0**, `.git` overlap **0**, objects overlap **0**; new file `nlink>1` count **0**.
- Preservation: source worktree, source `.git` (inventory and inode sets), source config, and real HOME `~/.gitconfig` (231 B, SHA256 `d3608fe8…`) unchanged before/after; R2 inputs unchanged: weekly `103,295 B f3fe96fe…735fb`, longform `223,592 B 0947cf7e…95af8`. Key working data preserved in copy: both `production-state.json` (`9c105141…` / `6f4324f0…`), both `ARCHITECTURE_ESTABLISHED.json` checkpoints (`a7c9b631…` / `90f10ffa…`), approval gates (`55b39bc1…` / `472d89ba…`), approval memo `be9672a2…`, draft/v2 13+21=34 files (`c18945e2…` / `2a3dd08a…`), review-data-retained 36 files.

## Isolated Git verification (new copy only)

Only read-only Git commands were run with explicit `--git-dir=<new .git> --work-tree=<new candidate-work>`, isolated cwd `/tmp/opencode/reader-repair-setup-20261223T135116Z/git-cwd`, scrubbed explicit env (`GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, `GIT_CONFIG_NOSYSTEM=1`, isolated empty HOME), no reconstruct Git, no Human readback, no remote/network, no commit/config/checkout/push.

- HEAD: `4daf304f6e5f9682b4cb1724c3be313bc3202336`, tree: `8166e6ca9ea638302a6a4b3b657fefa2429ccd73`, detached (`HEAD` file raw equals commit + newline).
- Parents: `4daf304f…` → `004269fbf09510942c0c510ed467c3af1b6651d8` → `2454e54e82d438d1398c863bfd9dd6e7bccd134a`; `2454e54e…`, `004269fb…` and recovery branch target `b40de600…` are ancestors of HEAD.
- Retained refs exact: `refs/heads/weekly/2026-W34-v2-work` = `004269fb…`, `refs/heads/special/efficient-llm-2026-work` = `004269fb…`, both `refs/remotes/origin/*` work refs = `004269fb…`, `refs/heads/codex/rephase-candidate-recovery` = `b40de600…`.
- New copy unchanged after Git readbacks; source unchanged. No code/tests/runtime/operational runs; no subagents; scratch only `/tmp/opencode`; only packet files written are `setup.md` and `setup.json`.

## Discrepancies

- Actual data/integrity discrepancies: **none**.
- Verifier note: the first read-only verifier pass falsely flagged two bookkeeping comparisons (777 subset treated non-subset files as extras; config pin comparison included distinct inode numbers). The comparator was corrected without touching the copy/source; full read-only verification and Git checks reran PASS.
