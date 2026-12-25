# Independent documentary binding — final reader repair closeout

**Verdict: `SCOPED_DOCUMENTARY_BINDING_CONFIRMED_WITH_QUALIFICATIONS`**

Scope: fresh read-only binding of [root closeout](astra-closeout-resolution.md) and
[decisions §§13–16](astra-resolution.md) to the saved delivery, CURRENT v4, combined-test,
post-review, final-surfaces, run, entry-pointer and display-pack records. No Git commands,
project imports/execution, runtime edits, network or subagents. Only this review pair was
written in the packet. Historical runs/tests/proofs are accepted as records, not rerun.

## Binding checks (all consistent)

- **Final working set and state.** Corrected copy has 12,363 non-Git files / 276 dirs /
  350,422,247 B, inventory SHA256 `837a5f70…` and content digest `82277e8b…`; pre-run
  reconstruction 12,362 / 274 / 350,321,112 B / `f5ee20c2…`. `.git` equals v3 baseline
  (3,897 files / 279 dirs / 84,020,076 B / `ace0a846…`, index `afa7d6e6…`). Both States remain
  exact `DRAFT_COMPLETE` / `stage:reader-publication-validation`, Architecture approved,
  Preview pending; 8 non-None checkpoint refs each match, 4 pending refs are null, guards
  absent; human-decision pin matches. 782/782 source rows match expected782.
- **Decisions §§13–16 and runs.** Run 01 remains `REAL_SURFACE_ONLY_FAILED` (failure stage SP,
  `.git changed during route`): W34 child 0 / ~299.77 s, W34 post passed; SP child 0 / ~54.89 s.
  Independent binary parse of saved index bytes confirms 12,362 entries, only 12,315
  ctime/inode stat-cache changes, 47 unchanged, zero oid/mode/path/flags/extension changes,
  identical TREE extension, valid checksum; baseline/run-01 `.git` differ only in `.git/index`
  (`afa7d6e6…` vs `0e215bf7…`). Corrected W34 R3 run is `REAL_SURFACE_ONLY_PASS_W34`, child 0 /
  297.848 s, post inventory equals actual, `.git` and SP surface unchanged. R2→R3 input and
  run-01→R3 surface leaf diffs are exactly the two recorded text paths; literal replacements
  reproduce R3 byte-exact (+57 B). SP surface is byte-identical to run 01 (`a475848b…` /
  256,255 B). No exact triggering Git command is claimed; post review preserves that limit.
- **Source epoch, delivery, tests and proof.** Commit object recomputed from saved raw body is
  `0ba0018d…` (parent `4daf…`, tree `2be0686e…`); 16-path delta 11M+5A (9 scripts, 2 schemas,
  5 tests). 782 manifest rows match expected782; 689 available actual 409 base paths →
  782 verified, 60M+93A. Patch `a55b2c75…` / 6,540,625 B and manifest `d628a26e…` / 258,515 B
  match; delivery/source/tests/partial-history/index-metadata/whitespace qualifications retained.
  Combined tests: 55/55, exit 0, 0 failures/errors/skips; source digest `ee874256…` and 11,577
  non-source digest `41bc60d3…` match initial/final records. CURRENT v4: both routes
  `CURRENT_PROOF_VALID` → drift refusal `BASIS_CURRENT_TOOL_DRIFT` → exact restore positive,
  proof file byte-unchanged; G76 pipeline 76, quality 3, renewal closure 70/route, union 73,
  receipt replay 36 weekly / 41 longform; 29/29 saved evidence pins match. Scope limits
  (synthetic seeds, no real R2 data/receipt replay/whole suite) remain explicit.
- **Reviews and no false PASS.** W34 R2 review retains B1/B2 and structural-only pass; SP
  review retains bounded no-blocker evidence-only result; R3 input review is `R3_INPUT_PASS`;
  final surfaces verdict is filesystem/content postcondition only
  (`FINAL_SURFACES_VERIFIED_PASS`), not semantic/schema/TeX/PDF/State approval. Closeout §1
  and §5 preserve those limits. No false PASS found.
- **Outputs assessment and display pack.** Pack manifest is 17,246 B / `93f6ab3f…`; all 7
  pack files and 16 evidence pins match. Four snapshots are byte-exact to the corrected copy
  and to their manifest pins/modes. W34.md (`3e4a25e9…` / 85,393 B) covers 1,081/1,081 scalar
  leaves; SP.md (`254afe16…` / 220,381 B) covers 2,663/2,663, both with no missing leaves.
  Projection/count claims match actual surfaces (W34 5 packages, 5 tables/22 rows,
  57 bib, 45 selected DIDs; SP 9 packages, 130 notes, 4×4=16 comparison cells, 15 obligations
  = 2 satisfied + 13 limitation, 132 bib). Assessment and README preserve display-only,
  failed-run-retained, and unperformed-TeX/PDF/semantic/approval caveats.
- **Entry pointers.** AGENTS, root README, handoff, roadmap, implementation-plan and
  restart-context point to existing closeout/§§13–16/post/final-surfaces/assessment/display
  files and agree on state/counts. Their binding-pending/root-writing wording predates this
  pair; not edited per packet-only scope. Closeout's binding link now resolves.

## Qualifications (non-blocking)

1. Closeout §4 reports a display worker's unauthorized read-only `git status`; no standalone
   persisted worker report was found in the packet. It is treated only as a root-reported
   disclosure; no pinned result relies on it and no reconstruct cleanliness is inferred.
2. "No ordinary commit/push" and "no Git readback" remain documentary assertions; this binding
   used no Git command.
3. Historical tests/runs/proofs were verified by saved bytes/pins and records only; this
   review performed no new runtime, runner, semantic, TeX/PDF, Gate or State validation.
4. Entry documents retain pre-binding pending/root-writing wording; no false PASS results.

**Human Commit Point.** Stop here; ordinary reconstruct commit/push remains Human-owned.
