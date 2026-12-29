# Independent SP post reconstruction — run-freeze-01 (2026-12-29 JST)

**Verdict: `SP_POST_RECONSTRUCTION_CONFIRMED` — the failed supervisor run is valid up to the false negative; the actual SP post is complete and trustworthy for W34-only planning, but the preparation-v2 observer defect must be corrected and tested first.** No SP stage/earlier rerun is needed or authorized here. Machine companion: [independent-sp-machine.json](independent-sp-machine.json).

Generated UTC: 2026-12-28T20:21:42Z. Read-only stdlib `python3 -B`, serial `nice -n 10`, `RLIMIT_AS` 4 GiB; no Git commands, project/runner imports or replays, network, subagents or runtime writes (only the two new report files).

## Confirmed actual SP post

All three children returned 0 with clean supervision, no timeout/TERM/KILL, empty stderr, matching stdout pins, and exact DATA→marker→REAL evidence. Windows: Freeze `20:06:33–20:07:23Z` (frozen_at `20:06:54Z`), stage validation `20:07:26–20:08:24Z` (report recorded_at `20:07:27Z`), advance `20:08:27–20:10:16Z` (checkpoint recorded_at `20:08:28Z`). All file mtimes fall in their windows; review input was installed after verified report PASS and before advance.

| SP post path (under `sources/SP-efficient-llm-2026/`) | bytes | sha256 | mode |
|---|---:|---|---|
| `publication/v2/freeze-record-v2.json` (new) | 1071 | `6a46bbc3a2b4db53a461b5ce8328f045a02f51d0b319ba0ad4fd92e9343097db` | `0o664` |
| `publication/v2/release-manifest-v2.json` (new) | 655 | `fe9342b1f1a7d7ee8860a380a70228f8f33a20d8e00ce4c850ed321e695cf336` | `0o664` |
| `orchestration/v2/stage-validation/stage-validation-freeze-SP.json` (new) | 1928 | `fe4af6979b09cf0686fe1939fde217516fdb6267820c95499a3a27b73a58cb76` | `0o664` |
| `orchestration/v2/stage-reviews/freeze-advance-stage-SP.json` (new) | 1003 | `a89f4b820ca98016aa2b401d9c15cbc26704a25e82ff14041588a664c89f8984` | `0o664` |
| `orchestration/v2/checkpoints/RELEASE_CANDIDATE.json` (new) | 3062 | `0ef56917bfd768acc3b0f8bf9999fe7a6b3531be0f2b2baccfcd15ff640a5189` | `0o664` |
| `production-state.json` (modified) | 6886 | `cb31e7f43683a7384bc7462939b98c97b66a21843e00b359612cd305c2a00e1b` | `0o664` |

All `nlink=1`. Independently reconstructed bytes match exactly: Freeze payload (FROZEN, `frozen_at`/page_count 65/profile-derived `special/efficient-llm-2026`), Manifest (`AUTHORIZED`, freeze sha), report (`CORE_STAGE_CONTRACT` PASS, `RELEASE_CANDIDATE→FROZEN`, implementation `7b58f2810d91f38cc1006a619b40a091fa1d2e4b`, pre-State `ebe57038…`, profile `aff05fd5…`, three exact artifacts), review input (no caller status), checkpoint (exact bytes/artifact/review map), and advance CLI stdout (exact FROZEN/`stage:release`/null).

State transition was reconstructed from the retained commit `7b58f281…` tree blob for SP (`f752f47d…`, 6523 B `ebe57038…`): exact bytes equal pre-State plus `machine_checkpoints.freeze=passed`, `checkpoint_provenance.freeze` checkpoint ref, `lifecycle_state=FROZEN`, appended history row `RELEASE_CANDIDATE→FROZEN @ 2026-12-28T20:08:28Z` (10 rows total), `next_action=stage:release`, `terminal_reason=null`, Human gates preserved, release pending/null.

**Upstream approved PDF/references:** SP PDF `surveys/special/efficient-llm-2026/main.pdf` is 748,333 B `347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93`, 65 pages (confirmed by decompressed PDF page objects/root count), PDF 1.7. Approval snapshot equals approval bytes; candidate/approval/review/index/visual/source/manuscript/bundle/semantic/architecture/memo/prearch/prior-checkpoint pins and cross-references all match; review record binds parent commit `a7ed649f…` and reviewed parent State `8bde1d6a…` (6200 B). Freeze/manifest/report/checkpoint/State all reference the same PDF/source/candidate hashes.

## Inventories / exact delta / Weekly absence

Worktree post: **12,424 files / 283 dirs / 353,296,678 B**; inventory `83eeaf0d945000d0d666d20c58bf27290993e7a7b08288e612eff11f3922cf3e`, content `5b7cd108ca8aebb0875919cadc2412b1c696a79247ce67d1d02c773e135f6fb0`, dirs `28bc5bd2…`, nodes-meta `64e6befe73590f9d48cba8e9825a425fa32621f774b05c687a5ee3f954777756`, all file nlink 1, no nonregular entries. Removing exactly the 5 SP new files and restoring the commit pre-State blob reproduces the entry baseline **exactly**: 12,419 files/283 dirs/353,288,596 B, inventory `356ec041…`, content `5afa40da…`, dirs `28bc5bd2…`. This proves no other worktree (including any Weekly) changes.

Copy `.git` and bare are byte/metadata identical to entry: copy `.git` 4,075/279/87,597,299 B `7622cf09…` / content `ba5f1fff…` / dirs `79eedc34…` / nodes `4d8dc63a…`; bare 3,692/268/101,991,778 B `7a9ff41e…` / content `42c65ce8…` / dirs `8cdd01b7…` / nodes `b61c9cee…`; all refs/HEAD/shallow/index (`2,674,098 B 03630e0b…`) match entry. No W34 target, release/FROZEN/guard output exists; W34 State remains `74841395f23295795e7feed2da738ed2be4a1b699e7f221aa4df23283d83a9f7` (6328 B), profile/PDF (`ac61e780…`, 15 pp) and all protected pins match; W34 parent State reviewed blob is `ed778272…` (6031 B). No W34 run files were created.

## Failure observer and remaining deterministic postcheck defect

Failure observer [failure-supervisor-20261228T201018Z.json](execution/run-freeze-01/failure-supervisor-20261228T201018Z.json) (7,532,598 B `a4bb771c…`, UTC `2026-12-28T20:10:18Z`, stage `supervisor`, `PreflightError`) correctly records `post:SP:ADVANCE:worktree: exact file path set` after both SP post files and the modified State were present; its `partial_observations` match all seven actual SP/W34 State pins. `SP-ADVANCE-post.json`, `post-observation.json`, `run-evidence.json` and all W34 artifacts are absent as expected.

- **Observed defect:** `preparation-v2/data_preflight.py:418` computes `expected_after = set(before_files) - set(allowed_modified) | set(allowed_new)`, which parses as `(before − modified) | new`, illegally removing the modified SP State from the expected path set; line 430 then requires it. This is the sole failure cause.
- **Additional deterministic failures that would have run after this false negative:** the same helper is called at `supervisor.py:609` for `post:W34:ADVANCE:worktree` (W34 State is allowed modified) and at `supervisor.py:825` for `final:all:worktree` (both States are allowed modified), so both would deterministically fail the same line even if only SP were bypassed. No other deterministic mismatch was found in the remaining SP ADVANCE checks: with a corrected path-set predicate, allowed new/modified modes/nlink, unchanged files, copy `.git`, freeze/manifest/report/review/checkpoint and post-State exact bytes/all controls all match actual files. Fix must retain all baseline paths plus new files and validate modifications separately, then be tested on the in-memory reconstructed SP transition plus negative controls before any W34 run.

Nonblocking notes: the failure JSON embeds both ~12.4k-path sets in message and traceback (hence 7.5 MB); `entry.md`/`entry-machine` label object-store digests `7332e5df…`/`8f777579…`, whereas preparation-v2 `data_preflight.objects_summary` (and plan pins) gives `217d8055f73dbb08a2393e6c687ee3b27f4cfd992f5612c250d82d329b771ac9` / `39d998e873b718cdd8b8ba2659194944b4efa5b27950c2a25e3608077f29006b`; full `.git`/bare inventory hashes match entry exactly, so stores are unchanged. Use plan/preparation-v2 or full-inventory pins. W34-only preparation, corrected-observer review/confirmation and separate dispatch remain required; no release action.
