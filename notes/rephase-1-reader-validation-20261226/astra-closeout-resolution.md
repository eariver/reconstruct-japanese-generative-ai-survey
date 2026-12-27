# Reader validation — 2026-12-27 JST / Human Commit Point

## 1. Decision and identities

Accept [independent terminal review](independent-terminal.md) and [machine pins](independent-terminal-machine.json) for both actual `DRAFT_COMPLETE → VALIDATED_DRAFT` transitions under [decisions §§1–10](astra-resolution.md). The last CLI completed 2026-12-26 18:53:43 UTC. Both validation checkpoints passed, history 7→8, terminal reason null, next `stage:publication-candidate`. Architecture approval remains active against 2454 (approval result 004269). Publication Preview remains pending with null provenance.

Continue only on `.rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work`, isolated tool `acde3d9f874bfe7e38babbbf38279c9b3049dcb8`. Working data is essential. Final 12,404 non-Git files / 283 dirs / 353,266,743 B; inventory `963c649ab1e5d18be35d55ee3388da643038688d3a215b1802fe29043f73e27c`; DB inventory `1ee96884…`, index `7ecf6296…`. State initialization `48082356…` remains historical. The [display pack](../../outputs/validated-draft-20261227/README.md) preserves 29 snapshots and both PDFs. It cannot reconstruct all active data or the partial DB.

| Issue | State file SHA prefix | `checkpoints/DRAFT_COMPLETE.json` SHA prefix | PDF |
|---|---|---|---|
| 2026-W34 | `196c3bf8` | `8d0925dd` | 15 pp, 380,581 B, `ac61e780…` |
| SP-efficient-llm-2026 | `a3c06fe2` | `ca2fcb24` | 65 pp, 748,333 B, `347e0dd1…` |

## 2. What was validated

[Exact transfer](transfer.md) installed the final PDF/log/digest for each edition. [Canonicity and builder contract](contract.md) is a pre-run inspection; the reviewed v2 and advance plans control time and artifact handling. [Coverage corrections](independent-coverage-v2.md) and [final recheck](independent-initial-recheck.md) bind only [Weekly v2](coverage-v2/W34.json) and [Special v3](coverage-v3/SP.json). Use the [corrected active evidence](coverage-v2/evidence.md), never the superseded v1 canonical completeness refs. Reader `FULFILLED` records where the approved treatment appears; 2 Weekly and 13 Special research limitations remain. No HOLD promotion or claim of complete research.

- [Initial sequence](initial-build-v2/run-initial-build-v2-01/run-evidence.json): six measured files, preserved Weekly subject binding, two manuscripts and two bundles. Normalized PDF text matches and exact link-URI comparisons are distinct checks. External measurement and orchestration were needed; this is not proof of unattended handler coverage.
- Fresh [Weekly](post/W34-semantic.md) and [Special](post/SP-semantic.md) semantic decisions and [both visual reviews](post/visual.md) on the installed bytes. The [post sequence](post-build-v2/run-post-build-v2-01/run-evidence.json) persisted four decisions, built both Reader-Surface Gates and ran both stage validators. Gates use prior pre-TeX review instants; the stage CLI used actual current UTC within each observed invocation. Zero blocking/suppressed Gate findings; Weekly four warnings + three informational, Special two informational. Post-render observations include a lone `[19]` and Special note pagination whitespace. All 57 Weekly author fields remain `Unknown`.
- [Reviewed advance](independent-advance-plan.md) and [execution](advance/run-advance-stage-01/run-evidence.json): only the normal CLI changed States and created the two FROM-state checkpoints. Each binds seven named artifacts and a real deterministic report verified against the exact pre-State. The report's pre-State SHA is historical after the advance. No hand-edit, replay or implementation override.

## 3. Costs and qualifications

Serial supervised sequence wall times were 203 s for initial build, 1,432 s for post-render recording/Gates/stage reports and 720 s for advances. Their 2,355 s sum excludes transfer, research, measurement, reviews, preparation, correction, supervision outside those runs and handoff. Whole NOT_READY; step4B3, DM021/022, fresh R4 audit, adoption and total savings remain open.

Keep [documented deviations](independent-terminal.md#deviations-and-preserved-qualifications): transfer formatter KeyError followed by finalization before return, unavailable formatter, reported invalid Git invocation by quality worker, preflight preparation errors, rejected v1 plans (legacy result shape, backdated timestamp), coverage corrections and worker editing-tool fallbacks. No success retroactively authorizes an exception. Terminal comparison is a point-in-time check, not continuous isolation or Git reachability proof. [Documentary binding](independent-documentary-binding.md) concerns the saved evidence.

## 4. Next after Human continuation

Verify the current working set and both canonical FROM-state checkpoints, then inspect and use the normal `stage:publication-candidate` route to bind the exact validated PDFs, sources, profiles, gates and review evidence. Check existing target slots and historical vs current State identities before operation. Preserve prior inputs, runtime, immutable approval history and all consumed markers. Keep serial low-priority execution with 4 GiB per process and supervised 1200 s child deadlines; stop on unexpected failures. No completed-stage replay, PDF rebuild, synthetic approval, network, Production or ordinary Git action. Candidate assembly, durable review retention and Human Preview decision are separate. Stop here for the Human commit.
