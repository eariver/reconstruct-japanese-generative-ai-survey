# Source epoch — single source-only commit (authorized §8)

Author copy `.rephase-1-editorial-runtime/draft-basis-scaling-implementation-20261213T065500Z/candidate-work`
parent `004269fbf09510942c0c510ed467c3af1b6651d8` → new HEAD `4daf304f6e5f9682b4cb1724c3be313bc3202336`,
tree `8166e6ca9ea638302a6a4b3b657fefa2429ccd73`, direct single parent, detached HEAD, no branch, no push.

Exact 5 paths literal, no `add -A`, no schema/config/State/material edits:
- `scripts/run_drafting_synthesis_v2_interactive.py` 67092B `d2314ebbc12292c4b5447b8d42d186cfe7abe87ff4fd625c256da911cb4b6e0d`
- `scripts/survey_drafting_v2.py` 23733B `73f85ef4a349cbe2f6f82668a8b61991794c53525279843e20a11aa39119a532`
- `scripts/survey_drafting_v2_base.py` 63926B `48aec3ddbc6a5ac08b0420fb0c46b13f0965efb829ba344f0a4aabdcc4cbd271`
- `scripts/survey_stage_validation_v2.py` 113110B `cd0fa5c8a6a0cf590fe01ce5e067936effef0a995241c5dedb8fd4229bf06c3c`
- `tests/test_draft_basis_scaling_repair_v2.py` 88458B `ffcd7464dcde757074ae2d02433b9a5dc895efd18f352069521879e6f591a7b7`

All pins mechanical from `narrow-path-fix-evidence-20261213T170000Z/file-pins.json`,
verified worktree bytes/sha/phys before commit, HEAD blobs matched old776
(`ad6cdea…/4f332…/2fad48…/c41765…`), new test absent in HEAD. Old776 frozen
`2d3407887f08090b9fee230c95624631fc0d0cc4de0624df3c617559e0fbad96`/188236
=> expected777 `expected777-manifest.json` 777 rows (772 unchanged +4 replacements +1 new),
`873b84aa3965fee4f60ea4d84fec0c62a1a39f07684a418db6af092a8d9090c5`/195378B,
complete enumerated mechanical, not thin base+delta. `pins-verification.json`
`43188b460a90efba725193eb1bcc163e8056ad5a4d5c015ad20db5d891b0992f`/2273B,
`all777-worktree-verification.json` 777/777 match.

Original real runtime/bare/refs/config/States/approvals + SP14 `2940925B`
(`d43173b10422e013f547fdf9dd405a9fe64a9fece72fb12c2c0785fa21967e06213`/6986B manifest)
+ W34 R2 `40708B 41c1dd…` + SP R3 `48299B 4ffea5…` + genuine 8 Gate + memo + 2 States
byte-exact in both orig/author (`preservation-verification.json`
`a7715c780fef9a57a28322f1e3d48b158e1dfc98e813f7098e770bb623c062da`/6336B).
Shallow `774dd39a…` partial ancestors intact, 45 Git-only not hydrated, no push
(bare both branches still `004269…`, author detached, no branch). Current author
untracked 3 real inputs/SP14/evidence excluded preserved (`status-*.txt` 8→5→3 lines).

Isolated Git with explicit `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, independent
`.git` (no commondir/alternates, origin read-only local bare), env roots scrubbed,
`HOME` unchanged, normal hooks, process-scoped `OpenCode Core Repair Operator
<opencode-core-repair@example.invalid>`, no empty/amend/bypass/force/reset/config.
Normal `timeout 120` per command, no exit assumptions. Any failure would STOP with
index/raw intact (none occurred). Full raw argv/cwd/PID/UTC/exit/stdout/stderr per
command + commit BODY `commit-body-raw.txt` + recompute match
(`commit-body-recompute-stdout.txt` == new HEAD). `git diff HEAD` and `diff --cached`
empty after commit, `ls-files --stage` new blobs match `hash-object` worktree,
`diff HEAD~1 HEAD` exactly 4M1A, no outside change.

No reconstruct Git/Human readback, no network/subagents, no real W34/SP/controller/
CURRENT/pack/test imports. Tools: `edit`/`write` docs-only disclosed, `apply_patch`
unavailable, scratch `/tmp/opencode` only. Next: fresh CURRENT/affected/complete
DIRECT409 + continuation copy with exact prefix disposition + real validation
(separate dispatch).
