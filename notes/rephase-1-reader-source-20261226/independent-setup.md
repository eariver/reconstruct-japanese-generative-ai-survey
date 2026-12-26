# Independent setup reconciliation — 2026-12-25T18:20Z

## Scope

Read-only independent review of `notes/rephase-1-reader-source-20261226/setup.md` and `setup.json` against the pinned scratch partial output, scratch scripts, baseline/copy summaries, source scripts/config, and the actual two `candidate-work` directories (`reader-corrected-20261225T125512Z` source; `reader-source-20261225T175558Z` new copy). Used only stdlib `python3 -B` for stat/hash/index parsing; no Git commands, project imports/execution, network, subagents, or runtime/source writes. Only this review file was added.

Reviewed packet state: `setup.md` 7,820 B `f252c45d…`; `setup.json` 109,143 B `11c2f402…`; scratch `probe_summary.json` 83,777 B `191105f9…` (matches setup.json pin); all four scratch script pins match.

## Verdict

**PASS — setup execution and partial evidence reconciled, with two documentary errors in `setup.md` (not affecting the underlying evidence).**

- Baseline verification, independent physical copy, and scoped probe outcomes are substantiated. The scratch driver's `KeyError('pass2')` was only final aggregation after all commands and after-probe checks; no probe retry is needed for reconciliation.
- The actual index transition is stat-cache-only, pass 2 was stable, and isolated detached HEAD, direct parent, and refs are confirmed identical to the corrected source.

## KeyError and setup.json reconciliation

- Raw `probe_summary.json` has `status: STOP_UNEXPECTED_ERROR`, `error: KeyError: 'pass2'`, both `passes.pass1` and `passes.pass2_stable_recheck`, `after_probe`, `index_change_analysis`, and `derived`, but no top-level `verification`. `probe_git.py:942-946` indexes `result["passes"]["pass2"]` while the stored key is `pass2_stable_recheck`; this raises while constructing the final verification block, after all command iterations and post-probe checks completed. The exception handler printed the completed partial result.
- `setup.json` `probe` fields (`baseline_before_probe`, both pass sections, `index_change_analysis`, `after_probe`, `derived`) match the raw output exactly except deliberate pass compaction: raw `commands` → `main_commands`, raw `show_all_*` booleans → `show_summary`; command records and show records are byte-value identical. `observed_checks_from_partial_output.probe_script_top_level_verification_emitted: false` is accurate.

## Commands and stable outcome

- Each pass ran 82 isolated commands (5 main + 77 `show`), all rc 0: `rev-parse HEAD`; `cat-file -e 0ba0018d…^{commit}`; `diff --quiet <commit=HEAD> <head=HEAD> -- <85 control paths>`; `diff --quiet HEAD -- <85 control paths>`; `ls-files --others --exclude-standard -- <85 control paths>`; `show <0ba0018d…>:<closure path>` for Longform 41 and Weekly 36. The `merge-base --is-ancestor` walk was excluded as stated in setup.md/§1. Command forms match the inspected source tool-basis sites (`survey_production_v2.py:189-207`, `survey_longform_generated_v2.py:681-744`, `survey_weekly_derivation_v2.py:2663-2717`).
- Executed with explicit new-copy `--git-dir`/`--work-tree`, isolated cwd/HOME/XDG/TMPDIR, scrubbed `GIT_*`, disabled global/system config, lazy fetch, optional locks, prompt/askpass/ssh; no remote/config/network command. Origin URL remained the inert local review-origin path.
- Derived values verified from actual files: 85 control paths, jdigest `4598a2f8…`; show sets equal Longform G71 34 + DM022 7 = 41 and Weekly 29 + 7 = 36 (union 45), closure hashes and script SHA256s match worktree files.
- Pass 1: seqs 1-3 and 5 changed no index/DB; seq 4 (`diff --quiet HEAD -- <control_paths>`) alone changed index `afa7d6e6…` → `7a3b639d…`, DB content only `index`, plus `.git` root metadata. All 77 show commands then changed nothing. Pass 2 (repeat on refreshed copy) produced zero index/DB/worktree changes. Raw probe window `18:07:56Z`–`18:09:14Z`.

## Actual filesystem check (read-only)

- Current state matches raw `after_probe`: source index remains `afa7d6e6…` (2,658,670 B); new index is `7a3b639d…` (2,658,670 B, `0o664`); current new index lstat equals raw final stat (same ino/ctime/mtime).
- Independent index parse: both v3, 12,362 entries, same path/order, valid trailing SHA1; TREE extension bytes identical (`25fd2fa7…`); exactly 12,315 entries changed, only `ctime_s`, `ctime_n`, `ino`; 0 oid/mode/flags/ext-flags changes. 47 unchanged = 45 absent skip-worktree git-only paths + 2 working `production-state.json` files. All 12,315 changed entries' stat fields equal current new-worktree lstat (0 mismatches); the 2 unchanged state entries remain stale, as expected.
- Worktree: 12,363 files / 276 dirs / 350,422,247 B in both copies; all file bytes, modes and mtimes equal; digests match `837a5f70…` inventory, `82277e8b…` content, `57d5af99…` dirs, combined `64d13b0c…`. No symlinks/nonregular/pycache/pyc; all nlink 1; all dirs `0o775`; 16,817 unique nodes per copy, 0 inode overlap.
- Git DB: 3,897 files / 279 dirs / 84,020,076 B in both; all 3,896 non-index files byte/mode identical and directory set identical (only `.git/index` differs). Config, config.worktree, sparse-checkout, HEAD, refs identical. No commondir/alternates/worktrees dir. 45 git-only paths remain absent.
- Isolated identity: detached `.git/HEAD` = `0ba0018d250c464823e4b35280742c005d290dfb` (raw file and commit object identical in both); commit has single direct parent `4daf304f6e5f9682b4cb1724c3be313bc3202336` (object present/identical); no packed-refs; heads/remotes identical (`weekly/2026-W34-v2-work` and `special/efficient-llm-2026-work` → `004269fbf09510942c0c510ed467c3af1b6651d8`; `codex/rephase-candidate-recovery` → `b40de600e9ed1f80cb278213ccf17aa5f3cd9de3`); shallow file = `774dd39a951c9ac3818e83dfffd4c7666efb0a20`.
- Source baseline summary files (`baseline_before/after_copy/after_probe.json`) are byte-identical (`40b5de5c…`); current source worktree/Git still match machine pins; surfaces/inputs pins verified.

## Inaccurate claims and notes

1. **`setup.md` line 22 — wrong production config digest.** `config/survey-production-v2.json` is 19,097 B, SHA256 `95fe3c283f54b356c02ebcb4964eea02282c239c93d7c7e748f28001fb4d8dc8`. The cited `596bc2ef…` is `.git/config` (348 B), already correctly cited on line 16. `setup.json` `derived_inputs.config_sha256` and raw `derived.config_sha256` are correct (`95fe3c28…`), and the 85-path list/digest was verified from the actual config, so this is prose-only.
2. **`setup.md` line 16 — copy check count.** Copy verification has **27** checks (all true), not 26, in both raw `copy_summary.json` and `setup.json` `new_copy.checks`.
3. **Packet currency note (not a setup execution error):** `setup.json` pins `astra-resolution.md` as 1,671 B `7a7160b0…`; current file is 3,555 B `5e954e06…` after root added §2 at 03:13:40 local, after setup packet write at 03:12:02. The setup packet itself did not modify it.
4. The disclosed pre-copy `git --version` checks version only (no repository/DB access) and is outside the scoped repository command list; no effect or authority change.

No other material discrepancy found in setup.md/setup.json against raw partial output or actual filesystem state.
