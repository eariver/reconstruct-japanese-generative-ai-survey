# Independent W34 R3 input recheck — 2026-12-25

**Scope:** §14 of [astra-resolution.md](astra-resolution.md). Read-only stdlib `-B` data inspection only; no project imports, execution, network, Git, subagents, runtime/source/State edits or semantic record. Only this review was written.

## 1. Input identity and exact delta

- Integration-packet R2: `notes/rephase-1-reader-integration-20261222/weekly-input-r2.json` — 103,295 B, SHA256 `f3fe96fea26d0786c7dd262654674dcb4a601db9d7cdc25167e39880c4e735fb`.
- Packet R3: `notes/rephase-1-reader-repair-20261223/weekly-input-r3.json` — 103,352 B, SHA256 `e4c8d970c12f4f5684da86967fd17b2af3521c0fc66739601b3c97b5039266e6`. Corrected-copy R3 also matches these bytes/SHA.
- Recursive JSON leaf diff R2→R3 is **exactly 2 values and no other change**:
  1. `/reader_body/packages[1]/blocks[14]/text` (`p2-bullet-arxiv18389`, package `P2-agent-platform-GA`).
  2. `/reader_body/packages[4]/blocks[1]/text` (`p5-ports-pike`, package `P5-infra-economics-creative`).
- Each old substring occurs exactly once in R2 raw text; literal replacement of the two substrings reproduces R3 byte-for-byte (no whitespace/key-order/other-field changes). Both target paths/block IDs match the R2 surface.

## 2. B1/B2 against accepted statements

- **B1 PASS.** R3 `2028年の800MW` matches accepted `w34-event-c026` limitation-1: `Capacity timelines (first 800MW 2028), ... stated plans/coverage, not completed facts.` It removes the unsupported `初頭` and aligns with the existing table cell `2028年の800MW`; retained DailyX line supports only `reported ~800 MW by 2028`. No added detail.
- **B2 PASS.** R3 `ある土台やベンチマークでの堅牢性の順位は、別の土台やベンチマークにはそのまま当てはめられないという` matches accepted `w34-event-arxiv-2608-18389` claim-3: `robustness rankings do not transfer across scaffolds/benchmarks.` It states non-transfer/not-applicable-as-is, avoiding the prior “ranking does not move” ambiguity; the `という` author-report hedge is retained. No new or lost claim.

## 3. Expected corrected surface identity (from run-01 bytes)

- Previous run-01 surface: 101,078 B, SHA256 `6c2dde6e754b52c052d63f54c72dff7493ac96b50c9ac79fa4aa2b79d3bf7ff1`; each old substring occurs exactly once.
- Applying the two R3 text replacements to the previous surface bytes yields **101,135 B, SHA256 `f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a`**.
- Full JSON leaf diff of that expected surface versus run-01 surface is exactly the two text paths `/packages[1]/blocks[14]/text` and `/packages[4]/blocks[1]/text`; no other visible, derived, binding, citation, bibliography or structural field changes. No corrected W34 surface file exists in the corrected copy at review time; this is an expected identity only.

## 4. Verdict and limits

**Verdict: `R3_INPUT_PASS` — exactly the two ordered changes, both faithful to bound accepted statements; no other changes.** Prior context says expected output differs only by those two text changes unless another derived field is proved necessary; independent leaf diff found no such need. No execution/writer/renderer/PDF/semantic review, no actual corrected surface materialization, no Git/network, no semantic record or approval.
