# Independent recheck — corrected Preview readiness (2026-12-27)

**Scoped verdict: `BOUNDED_RECHECK_PASS`.** Reviewed only corrected `astra-resolution.md` §§2–3 and `outputs/rephase-1-preview-readiness-20261227.md` against `independent-readiness.md` findings and the unchanged snapshot map. Read-only filesystem/hash/link checks only; no Git command, project import/execution, runtime edit, network, subagent, or changes to original evidence. Only this file was written.

## Exact reviewed document hashes

- `notes/rephase-1-preview-readiness-20261227/astra-resolution.md`: 4,909 B, SHA256 `6ab42b77bc5744c43f41c6c434dcee3aabd56762b3dfb31e0ada63ce63b48350`
- `outputs/rephase-1-preview-readiness-20261227.md`: 5,398 B, SHA256 `11961accbac5a42ebe4f264b68f8c19f59d1c907079e2f4a103fdca832f76eef`
- Unchanged map evidence: `snapshot-map.md` 37,947 B `2430450c…`; `snapshot-map.json` 189,557 B `5e8eed9f…`; prior `independent-readiness.md` `a30c3dbe…` and machine `df17bbf6…` unchanged.

## Resolution of prior findings

- **I1 resolved:** §2 line 13 distinguishes `_review_commit`'s committed State/Candidate/PDF check from full Gate validation (Profile, checkpoint, seven prior artifacts, source, quality, reviews, transitive dependencies), and requires verification of all 97 path changes and the entire retained tree, Gate dependencies, previously approved bytes and pending state. Dossier line 12 no longer limits pre-presentation checking to three files; it adds all saved files and manuscript/validation/approval-history connections.
- **I2 resolved:** §3 requires all later Preview checks and decisions to use the new verified snapshot copy and keeps the original at `acde3d9f` with old tracking refs, not an approval workspace; dossier line 20 states the same for future Preview confirmation.
- **I3 resolved:** SP now says 11 numbered sections, 9 technical-explanatory sections; the whitespace note correctly names pages 4, 9, 12, 15, 24, 42 and the cause (next note head moved to next page), separate from p58. Non-blocking label-only note: line 33 retains “第5章と第8章” while the document consistently uses “節”; content/pointers remain correct.
- **I4 resolved:** Dossier line 16 qualifies available local history with known old-history gaps and states all current save targets are local; line 20 separates off-PC backup; §3 states no implicit full-history claim or off-host backup. Verification wording covers the full saved set.
- **I5 resolved:** §3 adds pre-write original/bare inventory/ref pins; independent regular files with no shared inodes, hardlinks, alternates, commondir or worktree links; hooks/config checks, inherited Git-override scrubbing, lazy fetch disabled; no sparse reapply/checkout/blanket add/cleanup; process-only author/committer and message; post-push checks that original is unchanged and all retained objects/refs/bytes verify in both new copy and local bare, approval reachability and unrelated refs unchanged.
- **I6 resolved/retained:** §2 line 9 keeps the 93 comparison-only warning, sparse-style/index warning, bare-not-complete warning and §6-read-with-§2 instruction; dossier links resolve to the map section file.
- **I7 resolved:** §3 requires an explicit permitted regeneration boundary for later change requests; dossier line 37 adds choosing the restart stage in addition to location/desired changes.

No blocking residual issue found; the only residual is the non-blocking 章/節 label inconsistency in dossier line 33. All dossier/resolution links resolve.
