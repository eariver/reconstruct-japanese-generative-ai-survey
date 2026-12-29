# 4. Isolated Freeze dispatch

Accept [v2 recheck](independent-recheck.md) for [the revised plan](preparation-v2/plan.md) under [§§1–2](astra-resolution.md) and [§3](astra-correction.md). General may run the reviewed preparation-v2 sequence once on the approved isolated worktree after verifying all pins. Require 1200s/5s owned process supervision for each child, serial low priority and 4 GiB cap. No other workflow. Stop at FROZEN or first unexpected failure, preserve all evidence and any partial state. No retries, release actions or Git changes.
