# Independent source results — 2026-12-25T19:52:53Z

## Scope and method

Read-only scoped review of the active
`.rephase-1-editorial-runtime/reader-source-r3-20261225T182841Z/candidate-work`
after `source-operation-v2/run-source-01`, per `astra-resolution.md` §§1–6.
Used only stdlib `python3 -B` inspection, hashing, JSON/TeX-source/structural
checks; **no Git commands, project imports, test runs, network, subagents,
runtime writes, or PDF/TeX execution**. Only this report and the machine
companion were written in the packet.

## Verdict

**BOUNDED_SOURCE_RESULTS_PASS.** No blocking defect found in the scoped source
results: full worktree and warmed Git DB bind to the recorded post state and
baseline, authority is unchanged, the SP R2 failure is preserved and the 22
R3 corrections are exact, all four source/readback steps passed under the
reviewed DATA/supervision chain, source outputs and receipts resolve, and TeX
source visibly preserves the reviewed surfaces and their risk cases, citations,
URLs and attribution. This is not PDF, visual, Gate, stage-validation, Human
approval, State-transition or commit acceptance.

## Full worktree and warmed DB binding

- Active worktree now: **12,376 files / 282 dirs / 351,387,578 B**, inventory
  `489c323e…`, content `867690cd…`, dirs `e4109828…`, nodes `aae2b59a…` —
  exact match to `run-evidence.json` final state.
- Removing only the 11 expected new source files and 6 new directories
  reconstructs the pre-run post-review baseline exactly: **12,365 files / 276
  dirs / 350,468,565 B**, inventory `5ab4b88c…`, content `9b22c0fa…`, dirs
  `57d5af99…` (all pre-existing files/modes unchanged).
- Warmed Git DB is byte-identical to baseline: **3,897 files / 279 dirs /
  84,020,076 B**, inventory `9cc84856…`, content `94353275…`, dirs
  `79eedc34…`, nodes `0c5b7f3f…`; index `c2b63385…` (2,658,670 B, `0o664`).
  Detached HEAD `0ba0018d…`, shallow `774dd39a…`, refs/config/sparse values
  unchanged, origin is the inert local review-origin path; no `commondir`,
  alternates, `worktrees`, index lock or packed-refs; no symlinks/nonregular
  files/`__pycache__`/`.pyc`; all nlink 1 and dirs `0o775`.
- One factual index/worktree observation: the expected new W34 style output
  `surveys/weekly/2026-W34/jgaisurvey.sty` (sha256 `035645…`) occupies one of
  the 45 historical git-only/skip-worktree paths, so **44/45** remain absent
  after the run. `.git` and its index remained unchanged (historical entry flag
  `S`, oid `94cbcdc…`); no Git status command was run, so no clean-index claim.

## Authority unchanged

Both editions remain **`DRAFT_COMPLETE`**, `next_action:
stage:reader-publication-validation`, `human_gates.architecture_review =
approved` (Human Owner approval `2026-12-05`), `publication_preview = pending`,
machine checkpoints through `draft` passed and `validation`/`publication_preview`/
`freeze`/`release` pending. All 17 plan preserved pins match bytes/modes/nlink
(States, profiles, architecture approvals, `ARCHITECTURE_ESTABLISHED` CPs,
reviews/surfaces/inputs/style, human decision), and all 782 expected782 rows
match. No State/Gate/approval/checkpoint file was added or changed — the only
new files are the 11 expected source outputs.

## Reviews, failure preservation and corrected SP R3

- **SP R2 failure preserved:** `sp-review/reader-surface-semantic-review-v2.json`
  is intact (`df83eea1…`, self `3e1b0623…`), decision **FAIL/FAILED**, with 4
  unresolved BLOCKING findings (`SP-R2-F01`–`F04`) plus warnings/info. R2 input
  `0947cf7e…` and surface `a475848b…` remain preserved in the baseline/snapshot;
  R2 was not replayed or installed as the active review.
- **SP R3 PASS review:** file `b4e26a0e…` / self `24fb5582…`; 8 checks PASS,
  no unresolved BLOCKING findings, 2 INFO findings; installed byte-identical at
  the canonical SP review path (`0o664`).
- **W34 R3 PASS review:** file `f2e97dc2…` / self `da3b0d6c…`; 8 checks PASS,
  no unresolved BLOCKING findings, 7 lingering WARNING/INFO findings; installed
  byte-identical at the canonical W34 review path (`0o664`).
- **Exactly 22 SP corrections:** independent recursive diff R2 input→R3 input
  and R2 surface→R3 surface both give exactly 22 leaf changes, zero
  additions/removals/other changes; all 22 match `sp-correction-machine.json`
  and map input/surface leaves identically. Applying those changes to the R2
  surface reproduces exact R3 surface bytes **256,796 B / `28b3b802…`**.
  Old tokens (`書誌側`, `修正を保留`, `次章で扱う`, `前章・次章`, `滑走`,
  `流れ作業`, `処理系`, `4方面の改良として`) are zero; D151 flip-ratio
  definition appears in both passages with no 1.42/0.87 point estimates;
  target headings exist exactly once; `4方面の改良のうち` appears twice.
- W34 R3's two corrections are visible in the surface/TeX: `2028年の800MW`
  and the non-transfer sentence for *A Jagged Frontier*.

## Supervision, DATA and source outputs

`run-source-01` completed all four steps in order with all raw-file hashes
matching `run-evidence.json`: SP source (56 s, exit 0), SP readback (29 s, exit
0), W34 source (373 s, exit 0), W34 readback (156 s, exit 0). Every step passed
DATA (`DATA_PASS`) from the exact previous verified post, exclusive marker,
REAL (`REAL_PREFLIGHT_PASS`), pinned child, and post check; all stderr 0 bytes;
no timeout/kill/term/retry/cleanup/failure file; all children reaped and groups
gone. Exact plan/supervisor/confirmation pins and all raw hashes verified.
Warmed DB remained unchanged after every step. SP v1 and setup failure evidence
remained preserved (old `source-operation/` byte-exact; setup KeyError partial
preserved).

Expected outputs only (11 files; 6 new dirs `0o775`):

| edition | file | bytes | mode | sha256 |
| --- | --- | ---: | --- | --- |
| SP | `main.tex` | 215,207 | 0644 | `53311a91…` |
| SP | `references.bib` | 28,702 | 0644 | `cc3917cb…` |
| SP | `jgaisurvey.sty` | 6,569 | 0644 | `035645ca…` |
| SP | archive input | 224,133 | 0644 | `647c6e61…` |
| SP | receipt | 83,597 | 0644 | `7d352573…` |
| W34 | `main.tex` | 51,993 | 0664 | `533ada08…` |
| W34 | `references.bib` | 12,701 | 0664 | `c5bdc3f9…` |
| W34 | `jgaisurvey.sty` | 6,569 | 0664 | `035645ca…` |
| W34 | archive input | 103,352 | 0664 | `e4c8d970…` |
| W34 | receipt | 171,490 | 0664 | `ae677b21…` |
| W34 | subject binding | 14,700 | 0664 | `294cd00e…` |

Subject binding is `PASS` with 45 unique cited DIDs matching the surface;
SP/W34 archives equal their exact canonical input bytes.

## Receipts, domains and all refs

- SP receipt self-digest `89f374ac…`, route `LONGFORM_GENERATED_V1`, status
  `ESTABLISHED`; W34 self-digest `ebe27eb6…`, route `WEEKLY_GENERATED_V2`,
  status `ESTABLISHED`. Both `semantic_review.sha256` are the **physical review
  file** SHA (`b4e26a0e…` / `f2e97dc2…`) — distinct from internal review self
  digests — while `reviewed_reader_input.sha256` equals actual surfaces
  (`28b3b802…` / `f4f029ee…`). Independent self-digest recomputation matches.
- All refs verified present, non-symlink, exact SHA and recorded modes: SP 186
  accepted (160 evidence cards + 26 others) + 2 authored; W34 427 accepted (409
  evidence cards + 18 others) + 2 authored; 0 mismatches. Closure members all
  match actual files (41 SP / 36 W34), independently recomputed contract
  identities match, and `repository_commit_sha` equals parsed HEAD `0ba0018d…`.
  Receipt outputs/surface/review/state-basis bindings all match actual bytes.
- Domain fix is effective: readback child and stdout explicitly carry separate
  `review_file_sha256` and `review_self_sha256`; SP/W34 readbacks passed.

## TeX visible fidelity, risk cases, citations/URLs/attribution

- **SP:** 11 sections, 49 subsections, 130 technical-note cards, 132 bibliography
  rows; all rendered surface strings present (0 missing), all 547 citation
  groups exactly match surface order/keys, 132 unique cited keys = 132 rows, 132
  `\url{}` occurrences for 130 primary + 2 supporting URLs (131 distinct; Qwen
  URL shared by D127/D145), all bibliography titles/authors/urls/urldates exact.
  Corrected F01–F07 wording, D151 flip-ratio passages, D062/D093 supporting URL
  lines, D157 venue/title disclosure, D165 merge-only scope, D030 historical
  README, D032/D126 split, D119 AIPerf-open and Jev caps/drift are visible;
  D142/D163 and EFF-D/package IDs are absent from visible TeX/Bib.
- **W34:** 7 sections, 5 tables, 61 blocks, 57 bibliography rows; all rendered
  surface strings present (only `visible_text.claim_boundary` is unused because
  W34 has no claim-boundary block), all 83 citation groups exact and all 57 keys
  cited, 57 bibliography entries exact; B1/B2 and risk-case sentences
  (Sol period/Sep 3 exclusion, Grok Bedrock-only, Imagen Vertex/API dates,
  DeepSeek secondary limit, c066 saved-X caveat, c055 MSRC/CVE boundary, KEV
  catalog-only, PORTS-Pike 2028/800MW plan limit, author-report limits) present.
  Surface-preserved nonblocking issue: all 57 bibliography authors are
  `Unknown`; 16 `BULLET_LIST` blocks contain surface text beginning `- ` and
  TeX renders them as literal `\noindent - …` paragraphs rather than an
  `itemize` environment.

## Residual gaps

- No PDF/TeX/BibLaTeX compile, pypdf strict parse, page-count/layout/glyph/
  overfull/underfull/log check or rendered visual review was performed (per
  instruction). TeX fidelity is source-level only.
- No project imports, official schema/validator execution, test suite, Git
  command, network or URL-liveness check; independent verification is static
  read-only plus reconstruction of digests/refs/citations/visible strings.
- No Gate/stage-validation/State transition, Candidate/Preview/Release, Human
  approval or ordinary Git commit; both editions remain `DRAFT_COMPLETE` with
  Preview pending. Residual nonblocking review findings (SP R3 2 INFO; W34 R3 4
  WARNING + 3 INFO) remain unresolved and visible; one skip-worktree historical
  path was legitimately materialized as the new W34 style output and warrants a
  future index/status reconciliation rather than a claim of 45/45 absence.
