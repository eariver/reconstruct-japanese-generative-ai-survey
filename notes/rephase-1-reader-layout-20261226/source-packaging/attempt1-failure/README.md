# Attempt 1 packaging failure (preserved)

- First attempt runtime: `.rephase-1-editorial-runtime/reader-layout-packaging-20261226T081251Z`.
- Preflight PASS 60/60; preserved GEN `.rephase-1-editorial-runtime/reader-layout-packaging-20261226T081251Z/gen-copy/candidate-partial-b40de60`.
- Attempt 1 `git add -- <782 literal paths>` exited 0 with empty stdout/stderr; `git write-tree` exited 0 with target tree `5f9af9a3610f9cf789794ea34f002fe74e2460a8` (stderr empty).
- Attempt 1 stopped at operator assertion that the target `ls-tree -r` entry count equalled 32155. The target logical path union is 32155 base paths + 93 added expected paths = 32248 entries, with no other path change.
- No patch, manifest, or evidence was written by attempt 1; the packet directory remained empty. No restaging or retry occurred in attempt 1.
- Preserved GEN worktree/tree and unused partial proof `.git` copy remain. Continuation per astra-resolution §7 uses the preserved GEN tree after read-only recheck with fresh PROOF and no restaging.
- First-attempt raw command files are copied under `raw/`; original scratch remains `/tmp/opencode/reader-layout-packaging-20261226T081251Z/`.
