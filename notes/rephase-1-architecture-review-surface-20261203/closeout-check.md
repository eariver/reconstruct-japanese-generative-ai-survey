# Closeout doc check — architecture review surface (author, corrected; not independent)

2026-12-04, corrected after root findings. Docs-only author/checker. No fresh
runtime/Git/State certification. Machine companion is `closeout-check-machine.json`
(mechanically generated doc inventory, no self hash). Independent documentary
FINAL-BINDING follows later in the final surface review; this check does not
preclaim it. Root closeout/assessment/operation/current dossier/independent
reviews/raw were never edited.

Supersession: the INITIAL `closeout-check.md`/machine (false PASS) and INITIAL
presentation are preserved byte-exact in `initial-presentation-check-20261204Z/`
(`cmp`-verified + README pointer). That snapshot is miss evidence, not authority.
This corrected check + the corrected `architecture-review-presentation-ja.md` are
current for author scope.

## Check miss (recorded)

- Initial author check returned PASS while presentation §2 W34 `architecture-v2.json`
  SHA was 58hex (dropped `1fa6e1` chunk vs operator 64hex). Root found it before
  FINAL-BINDING.
- During correction the mechanical recheck additionally caught a second
  hand-transcription error the author introduced in the SP summary SHA (63hex:
  dropped `f` and `a`). Both fixed by mechanical copy from operator/mech machines;
  full recheck now ALL-CHECK-OK (15 hex tokens: 3 Git 40hex snapshot/parent/tree +
  12 SHA256-64 all known in machines; 73 backticked repo paths all exist).
- Scripts used (scratch only): `/tmp/opencode/regen_gates_20261204.py` (regen) and
  `/tmp/opencode/recheck_presentation_20261204.py` (recheck). No project code,
  no Git writes, no state/network/subagents.

## Links — all exist

- Root `astra-closeout-resolution.md` FULL 6 sections: true
- Root `astra-operation-resolution.md` FULL §§1–15: true
- Control `outputs/rephase-1-architecture-review-surface-assessment.md`: true
- Corrected `architecture-review-presentation-ja.md`: true
- `closeout-evidence-index.md`: true (this unit)
- Independent final `independent-final-surface-review-20261204T135124Z/independent-final-surface-review.md` + machine: true
- Snapshot-internal dossier `review-data-retained/notes/.../architecture-human-review-dossier-ja.md`: true; workspace original `notes/...` mapped in §3
- Retained mapping `review-data-retained/_mapping.json` (28 rows): true

Presentation text was sourced by reading actual copies (current dossier FULL §§1–12 +
W34/SP R2 dossiers + substantive reviews + mapping + scope-permission doc), not by
hash presence alone. Identity/operation facts (SHA/ref/times/verdict) come from
current packet root/operation/raw + independent final review/machine, not from the
old retained dossier alone.

## Counts — match existing machines

- Snapshot `2454e54e82d438d1398c863bfd9dd6e7bccd134a` / parent `deaa…` / tree `a5483f43…`: matches closeout §2 + final machine
- Tree 12347 = 12302 physical + 45 Git-only; 4150 distinct blobs; 12346 mode100644 + 1 mode100755: matches final machine
- Source776 / present 11491 / review 35 (28 + inventory/mapping/readme + 4 scope) / Git-only 45: matches scope-permission doc + closeout §3
- Omission 30921 paths / 25801 distinct blobs; inclusion 12298 rows; Git-only 45 / 23 distinct: mechanically re-read, match presentation
- Mapping 28 rows; retained files incl inventories 35 (mechanical `rglob`): match
- Delta 11025A + 17M + 30921D = 41963: cited from closeout, not recomputed here
- Task-return correction: prior `720+116 overflow` was wrong — 116 is SP SUPPORTING
  background, not overflow. W34 overflow = 720; SP overflow = 15 (within HOLD30).
  Corrected presentation §4 row 2 states this explicitly.

## Source identity — distinct, no confusion

- Source `deaa75b0e10189334eb30583b5fcc3878ff3b701` vs review snapshot `2454…` vs tree `a5483f43…`: kept distinct
- Absolute work copy + absolute local bare + both Profile branches
  `weekly/2026-W34-v2-work` / `special/efficient-llm-2026-work` + `retained-source/deaa`:
  match closeout §§2/4 + final machine refs
- `reviewed_repository_commit_sha` candidate is `2454`; not a Human approval record
- Presentation §4 row 1 labels the old dossier authoring instance
  (`.../stage-validation-scaling-real-20261125T120751Z/candidate-work`) separately
  from the current `2454` review instance; Human reviews the latter

## Omission / permission — exact, qualified

- Literal Human permission + 30921 full path/mode/OID/reason committed in
  `review-data-retained/scope-permission-omission-20261204T012413Z.md` +
  `omission-inventory-20261204T012413Z.json`: exists in snapshot tree
- Static check only: critical 59 / ref 153 intersection 0 (limited static check),
  plus actual normal pending checks 2 × exit0 — not exhaustive all-future-consumer proof
- Local bare is on-disk reachability, not off-host; ignored runtime not reconstruct bundle

## Gate pending — exact, not stage timings

- 8 Gate SHAs regenerated mechanically: 6 from v3 child `operator-surface-artifacts.json`
  (64hex validated) + 2 production-state from `mechanical-generated-hashes.json`;
  bytes from snapshot stat (W34 4941/24447/314350/18437, SP 5071/33219/67700/15918)
- Children SP wall 39.883s PID/PGID 2794503 exit0 timeout false / W34 wall 184.301s
  PID/PGID 2796800 exit0 timeout false, postcheck pass: match final machine; pending
  review-surface checks, not Selection/Architecture stage timings or speedup
- States pending/null, `ARCHITECTURE_ESTABLISHED` / `HUMAN_GATE_REACHED`, approval absent
- Independent verdict `SCOPED_REVIEW_SURFACE_ESTABLISHED_PENDING_HUMAN`, final binding pending

## Findings / limits

- CORRECTED PASS (author scope only): links/counts/identity/omission/gate-pending all
  consistent with existing machines; presentation covers dossier 12 items (W34 window
  `[2026-08-14T22:00Z,2026-08-21T22:00Z)`, SP THEMATIC/LONGFORM_SPECIAL as_of
  2026-09-21T16:10:00Z, HOLD3/KEV/SP narrow/AIPerf/vLLM/u3/per-figure/abstract-citation
  limits, pages/render wording, no new `APPROVED`/quality claim).
- NOT covered here: fresh full776 proof, full ancestry hydration, shipping-candidate
  audit, semantic quality, adoption/savings, Human decision.
  Whole NOT_READY/DM021+022OPEN/audit unstarted/quality-adoption-savings OPEN.
- Stop before genuine Human Decision / current documentation Commit Point. No auto
  Draft/PDF/R4/Production/network/approve/reconstruct commit/push.

Tool: `apply_patch` preferred per instruction but unavailable in this environment;
used `read`/`write`/`edit` docs-only (disclosed); mechanical scripts confined to
`/tmp/opencode`; no subagents; no runtime/Git/State/ref/source/network writes.
