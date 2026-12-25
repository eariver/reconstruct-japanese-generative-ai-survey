# Source epoch — generated reader integration repair (authorized §5)

Isolated author copy `.rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work`.
Parent `4daf304f6e5f9682b4cb1724c3be313bc3202336` → new HEAD
`0ba0018d250c464823e4b35280742c005d290dfb`, direct single parent, tree
`2be0686eccb2d5371c8b6727096a4f9ad922e4b4`, detached HEAD, no branch, no push.
Parent tree was `8166e6ca9ea638302a6a4b3b657fefa2429ccd73`.

Process-scoped identity only: author and committer
`OpenCode Reader Repair Operator <opencode-reader-repair@example.invalid>`,
timestamp `1798122979 +0900` (2026-12-24T14:36:19Z), normal hooks, no config
change, no `--no-verify`, no empty/amend/bypass/force/reset/cleanup.

## Exact 16 paths (11M + 5A, all Git 100644 / physical 0o664)

Staged literally with `git add -- <16 paths>` (no `add -A`, no directory/data
paths). Data working files `sources/2026-W34/production-state.json` and
`sources/SP-efficient-llm-2026/production-state.json` remained unstaged
modified (` M`) before and after the commit; retained untracked data remained
untracked.

- M `schemas/longform-reader-input-v2.schema.json` 11117B `5ec24c97614c8fc2bf1a85b1d48fb68657fbf0d3cbc6a6a6f04d284a5df17de1`
- M `schemas/reader-surface-input-v2.schema.json` 7192B `cea487fe781e39d92ce652e44ae6eefcdb7d9eff7e171e1efcbe2536be7a2441`
- M `scripts/survey_agent_control_v2.py` 212639B `1d168549035bc232fde7732525e4d292163ce89a14fb2ac6ca6aa9fd009c5be3`
- M `scripts/survey_evidence_v2.py` 172426B `7485767dae4e51d4a1a78c2b71fe09930697e68c1ab268fc4a16be2da62a1638`
- M `scripts/survey_longform_derivation_v2.py` 124524B `4171b5ea5a0611d9e3a24dacc533cb61d09838b6fc9ce9146409bb34f8237a0d`
- M `scripts/survey_longform_generated_v2.py` 48891B `3717c4f1c93a8cf1b6fe1f84e56235abbe8f381eda8951a8400dfd99cdf82312`
- M `scripts/survey_longform_semantic_publication_v2.py` 37671B `386f30a558be8366d972738e410dc2bbc38c6bff2738fab46ea3ad50f3ce2a3e`
- M `scripts/survey_reader_surface_gate_v2.py` 116372B `1fda4ed21405a21fb3d2dc5ff2529cca2d658debb993e8cf37591294ad612923`
- M `scripts/survey_versioned_renewal_source_v2.py` 156491B `747e536b2af9d0e7cee51d2bd4f0910cdd49fa36f1b43dfa3c155d638a4b0863`
- M `scripts/survey_weekly_derivation_v2.py` 144876B `03c37c60b37c2858dff0c4592ba92381cd8e23c0879a8d78be713e713fb4bd72`
- M `scripts/survey_weekly_semantic_publication_v2.py` 15377B `a6dd62a69e7071ff1ba008ff876cc72dd31138a468dee14127402b361326364c`
- A `tests/test_reader_integration_live.py` 35389B `cb2f74f791c14dd3103abc7ba25d6bfe28972fd3317c61e2278df73ec9d208fb`
- A `tests/test_reader_integration_longform.py` 80166B `9ec7b034beed6c30479dc51196b48b7883da28bd967a5788b6a3c4c3b510f7f7`
- A `tests/test_reader_integration_renewal.py` 77716B `c7151ece9f810cb6a0ae20a85b65ce0a4627edbcb714727f92a831baf3e1cc4a`
- A `tests/test_reader_integration_scanner.py` 22203B `041d204efef72c52abc2feb9b6f89e77c786b8245e7effcf53350e5583f3bc42`
- A `tests/test_reader_integration_weekly.py` 76751B `eb555d3a863572ea9d087e8b013a5e8145739abbf8c68e8d60373f5413eaa176`

## Expected782 manifest

Old expected777 manifest `873b84aa3965fee4f60ea4d84fec0c62a1a39f07684a418db6af092a8d9090c5`/195378B
=> `expected782.json` mechanically built from verified working bytes + committed
tree modes + the 16 freeze pins: 782 rows, 196567B,
`23afb2afaefea1dc5aa9b6607659a1548f0f05b8f32919e48a0d227c1902195f`.
Structure matches expected777 (`intended_files`, `old777_manifest_sha256`,
`old777_manifest_bytes`, `new_pins_source`, `files`), with every row's
`bytes`, `git_mode`, `kind`, `physical_mode`, `sha256`; unchanged 766 rows
verified equal to expected777.

## Input verification before commit

- `pre-git-verification.json` and `pre-commit-verification.json` both PASS:
  782/782 source records equal `combined-tests/final-source-782-and-live-verify.json`
  (file SHA256 `042681c6e26b1443848a451554a8d89861a0d19a9951c3825e2bd4b57226ce7c`),
  source-set digest `ee87425614c0f6355303526b3d14c3523f985f72c22229def2eb08404b2cbc80`;
  11 changed vs expected777 + 766 unchanged + 5 new; all 16 freeze-machine
  `scope.source_pins` bytes/SHA256 match.
- 11,577/11,577 non-source files match prior terminal SP post-inventory
  `619648ea08a5b34bf6944f5a8a2cba01f8ccdde2f45900650a8ad70d50f26a16`/3246789B,
  actual digest `41bc60d3afea92452b7c34eb483f1cff70d99a6439ceae5859d23b0271fa46d4`;
  12,359 nongit regular files, 0 missing, 0 unexpected, 0 symlinks,
  0 nonregular, 0 pycache/pyc.
- Git-only retained inventory `e97f2b83a92b144e9564f4ac31b0c1774e731773f4dabdba4fb7de0e2d02d755`/12008B:
  45/45 paths absent from disk, not in post-inventory or expected777; 23 OIDs.
- Independent `.git` prechecked before every Git command: real directory not
  symlink, realpath distinct from workspace `.git`, exact config
  (inert local `review-origin.git`), `config.worktree`, shallow `774dd39a…`,
  no `commondir`, no alternates, only sample hooks, no active hooks.
- All Git commands used scrubbed `env -i` (`GIT_NO_LAZY_FETCH=1`,
  `GIT_OPTIONAL_LOCKS=0`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`),
  process cwd `/tmp/opencode/reader-repair-source-epoch-20261224T143013Z/git-cwd`,
  explicit `--git-dir`/`--work-tree` pointing only at the isolated copy, and
  explicit `-C <isolated candidate-work>` for path-resolving commands; no
  inherited Git root overrides, no network.
- Isolated status before: 11 modified source paths, 2 modified real working
  data States, 5 untracked new tests, 10 untracked retained data paths.
  Raw `diff --no-renames` showed 13 tracked files (11 source + 2 data States);
  log10 top was `4daf304`. After staging: exact 11M+5A staged entries, all
  mode 100644; staged OIDs equal working Git-blob SHA1; no unstaged diff on
  the 16 paths; 2 data States remain unstaged.

## Commit and post-commit verification

`commit-epoch` exit 0; `commit-body-raw.txt` 3298B, SHA256
`4d53fff9bde1d2471d0b845b7a2251f4eca3c0e3a5091ba4738837bbaf869bc8`;
recomputed Git commit-object SHA1 (`commit <len>\0` + body) equals new HEAD
`0ba0018d…`; raw body author/committer identity exact; message equals template.
`post-commit-verification.json` PASS:

- parent `4daf304f…` only; parent tree `8166e6ca…`; new tree `2be0686e…`;
  delta vs parent exactly 16 paths (11M+5A), stat
  `16 files changed, 10592 insertions(+), 362 deletions(-)`, no data path.
- All 782 committed tree OIDs/Git modes match working files: blob type,
  mode from physical mode/expected777 (`781×100644`, `1×100755` for
  `scripts/survey_core_execution_bridge_v2.py`), committed OID equals
  computed Git-blob SHA1 of working bytes; staged OIDs match committed.
- Tree has 12,362 entries; tree-only paths exactly the 45 Git-only retained
  inventory paths; 42 disk-only untracked retained data files remain
  untracked. Worktree still has 12,359 files.
- All 12,359 worktree file content records and inode/mtime_ns/mode stat
  records unchanged pre→post commit; all 11,577 non-source records still match
  the terminal digest pin `41bc60d3…`; 2 data States still unstaged ` M`;
  status after equals status before minus the 16 staged paths.
- Index clean vs HEAD (`diff --cached` empty); 16 source paths clean vs HEAD;
  worktree vs HEAD shows only the 2 pre-existing data States. Refs
  `refs/heads/*` and `refs/remotes/origin/*` unchanged (`004269fb…`, recovery
  `b40de600…`); HEAD detached at new commit; config/shallow/no alternates
  unchanged; no active hooks; no push/network.

## Preserved failure and tooling note

- Auxiliary read-only `hash-object-before-16` exited **128**: `git hash-object`
  opens its relative path arguments from the process cwd (the explicit scratch
  cwd outside the worktree), returning `fatal: could not open
  'schemas/longform-reader-input-v2.schema.json' for reading: No such file or
  directory`. It was not retried. Its raw meta/stdout/stderr are preserved in
  `raw/hash-object-before-16-*`; staged/committed blob OIDs were mechanically
  verified against Python-computed Git-blob SHA1 of the working bytes instead.
  No repository state changed by the failed read-only command.
- A `git --version` version probe was run in workspace cwd before the wrapped
  evidence sequence (after isolated `.git` structural precheck); it performed
  no repository readback/write. Every repository Git command after that used
  the isolated wrapper described above.
- `apply_patch` was unavailable; scratch scripts and raw captures were written
  under `/tmp/opencode/reader-repair-source-epoch-20261224T143013Z/`, then
  evidence copied here. No project imports, subagents, reconstruct Git
  status/HEAD/log/readback, ordinary reconstruct commit or push.

## Evidence files

- `expected782.json` — full mechanical manifest (782 rows).
- `pre-git-verification.json`, `pre-commit-verification.json` — full input
  verification (source 782 / non-source 11,577 / pins / git-only).
- `env-gitdir-verification.json`, `env-gitdir-verification-precommit.json` —
  direct isolated `.git`/config/hooks/refs/object checks.
- `staged-verification.json` — exact staged set/modes/OIDs vs working bytes.
- `post-commit-verification.json` — full post-commit verification including
  all 782 committed source OIDs/modes and tree-only/disk-only sets.
- `commit-message.txt`, `commit-body-raw.txt`, `commit-body-sha.txt`.
- `raw-commands-index.json` (37 wrapped Git commands with argv/cwd/pid/UTC/exit/
  env/stdout/stderr hashes, pre/post HEAD, refs and hook checks),
  `raw-command-rc.txt` (compact exit/byte summary), and `raw/` (111 per-command
  meta/stdout/stderr files, including the preserved failed command).
- Verification scripts and pre-state snapshots remain in scratch
  `/tmp/opencode/reader-repair-source-epoch-20261224T143013Z/` only; no
  operational reader run or surface/PDF build was performed.
