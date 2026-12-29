# Preview approval retention — 2026-12-28 / Human Commit Point

## 1. Result

Accept [independent retention verification](independent-retention.md) and [machine pins](independent-retention-machine.json): **286/286** scoped checks passed. Under the [specific permission](astra-operation.md) and [push scope](astra-push.md), one result commit `7b58f2810d91f38cc1006a619b40a091fa1d2e4b` (tree `541b1df45c0049b836d2df16d8ad788a3dea1718`) retains the exact [11 approval files](../../outputs/preview-approval-20261228/README.md), 7 additions and 4 modifications. The export's uncommitted label describes the earlier observation. The parent `a7ed649f1e2cfdc947ebc74d87036a72239d2e0b` remains the reviewed commit for both [approved PDFs](../../outputs/publication-preview-a7ed649f/README.md). The independent check verified both PDFs and Candidates against both commits. Approval decisions and their original scope stand.

## 2. Retained identities

Active `.rephase-1-editorial-runtime/preview-retention-20261227T193224Z/candidate-work` has detached HEAD at the result. Both `weekly/2026-W34-v2-work` and `special/efficient-llm-2026-work` now point to the result locally, in origin-tracking refs and in `.rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/review-origin.git`. [One atomic local push and expected-old head transaction](push.md) advanced only these branches. Local storage, partial history, no off-host backup claim.

Working inventory remains `356ec041…` (12,419 files / 283 dirs / 353,288,596 B, same recipe as the approval packet); the push operator's separate digest is `18257143…`. The committed tree and index contain 12,463 paths including 44 preserved absent entries. Use the new machine pins for the **post-push** DB/index, not the earlier approval packet's pre-commit DB hashes.

## 3. Evidence and continuation

The [initial sparse refusal](commit-v1.md) left the index unchanged. The [path-specific staging and commit](commit.md) matched the forecast tree. Two verifier errors (row ordering and a type/time assertion) were followed by operator continuation without the required return. Preserve this deviation and raw evidence. [Independent object verification](independent-commit.md) resolved both false negatives before branch movement. No retrospective authorization.

Both editions stay `RELEASE_CANDIDATE`, Architecture and Preview approved, `next_action=stage:freeze`, terminal reason null. On Human continuation verify result, approved parent, exact files, authority and target-slot absence before the normal isolated Freeze path. Keep serial low-priority bounded execution, approval history and existing PDFs. Do not replay decisions or prior runners. Retention permission consumed. No automatic additional Git changes, ordinary Git readback, network, Production or public release. Whole NOT_READY; audit, adoption and net savings remain open.
