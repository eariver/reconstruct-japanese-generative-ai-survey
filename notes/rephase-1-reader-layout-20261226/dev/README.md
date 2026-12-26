# Fresh renderer smoke development tool

Status: development-only tool preparation (2026-12-26). No project import, writer,
TeX execution, or job was run while preparing this packet. Only these `dev/` files
were written.

## Tool

- `render_smoke.py` — single-file stdlib/`pypdf` fresh TeX renderer smoke.
- Baseline inspected read-only at
  `.rephase-1-editorial-runtime/reader-source-r3-20261225T182841Z/candidate-work`:
  - Weekly `scripts/survey_weekly_derivation_v2.py`:
    `render_main(surface: dict[str, Any]) -> str`,
    `render_bibliography(surface: dict[str, Any]) -> str`,
    `validate_generated_closure(main_text: str, style_text: str) -> None`.
  - Special `scripts/survey_longform_generated_v2.py`: same three public pure
    render/closure signatures.
  - Canonical complete reader surface inputs:
    `sources/2026-W34/publication/v2/reader-surface-input-v2.json` and
    `sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json`.
  - Style source: `templates/survey/jgaisurvey.sty` (baseline SHA-256
    `035645caa06eb77e5416ae7a54bc1fb7b987e0b575a02bd4b512bccb5d683aec`); BibLaTeX
    bytes come from `render_bibliography(surface)`, not from existing generated
    `surveys/.../references.bib`.

## Invocation

Use a new isolated author root (not the read-only baseline) and a fresh job path
under `.rephase-1-editorial-runtime` whose parent already exists. The prepared
author root from `setup.md` is
`.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/candidate-work`:

```bash
python3 -B notes/rephase-1-reader-layout-20261226/dev/render_smoke.py \
  --root /home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/candidate-work \
  --route weekly \
  --job /home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/smoke-weekly-<UTC>

python3 -B notes/rephase-1-reader-layout-20261226/dev/render_smoke.py \
  --root /home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/candidate-work \
  --route special \
  --job /home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/reader-layout-20261226T042637Z/smoke-special-<UTC>
```

`--route` accepts `weekly`/`W34` and `special`/`SP`. Root must be an existing real
dir; job must not exist and must not be inside the root, a Git worktree/candidate
root, or outside `.rephase-1-editorial-runtime`.

## What the job records

```text
<job>/
  inputs/reader-surface-input-v2.json       exact canonical input snapshot
  records/DATA.json, REAL.json, marker.json, ci-diagnostics.json
  records/00-lualatex.{stdout.log,stderr.log,-supervision.json}
  records/01-biber.* ... 03-lualatex.*
  build/main.tex, references.bib, jgaisurvey.sty
  build/home, tmp, xdg-cache, xdg-config, texmfhome, texmfvar, texmfconfig, texcache
  build/main.pdf, main.log, main.pdf.sha256, TeX auxiliaries
  result.json                                full result/pins/effective argv/steps/metrics
  summary.log                                compact console summary
```

The script:

- Sets bytecode off before project imports (`python3 -B`; also checks no new
  `scripts/**/*.pyc` or `__pycache__` under root).
- Imports only `scripts.survey_weekly_derivation_v2` or
  `scripts.survey_longform_generated_v2` from the specified root; checks all loaded
  `scripts.*` origins, module/function actual origin (`__file__`,
  `co_filename`, `getsourcefile`) and exact public signatures.
- Calls only `render_main`, `render_bibliography`, `validate_generated_closure`;
  copies the root `templates/survey/jgaisurvey.sty`; scans main/Bib/style for
  external/resource/shell-escape hazards. No State, writer, receipt, review,
  Gate, surface materialization or generated `surveys/...` input is read.
- Requires identical DATA/REAL preflight and re-rendered bytes; writes an
  exclusive marker and stages only rendered `main.tex`, `references.bib`,
  `jgaisurvey.sty`.
- Reuses the already verified supervisor helper block from
  `notes/rephase-1-reader-source-20261226/source-operation-v2/code/source_supervisor.py`
  only after checking file SHA-256
  `ee776428e0bbfa20e01fdaf6ac2338a599ae2819cda6a8c400d5b4f9f6c76f66` and all ten
  v5 block SHA-256 pins; it never executes the old planner/controller/executors.
- Runs the fixed direct four-step recipe
  `lualatex -> biber -> lualatex -> lualatex` (1200 s / 5 s grace per child),
  no shell, `shell_escape=f`, `openout_any=p`, isolated job-relative
  HOME/TMP/XDG/TEXMF/cache paths, fixed `SOURCE_DATE_EPOCH=1798122979`
  (tool timestamp `2026-12-24T14:36:19Z`), no network or package installs,
  and pre/post shared TinyTeX/home cache digest equality.
- Records effective argv/env/cwd, step results/log paths/hashes, strict `pypdf`
  page count/encryption/bytes/SHA, final log page count, and log counts for
  overfull/underfull `hbox` and `vbox`, missing characters, undefined
  references/citations, biblatex rerun warnings, editorial fatal patterns, route
  CI log status and fatal-pattern hits. Full samples are in
  `records/ci-diagnostics.json`.
- Stops on first failure with no retry/cleanup; job logs and partial steps are
  preserved. Job paths are single-use; use a new fresh job path per experiment.

## Reuse

For renderer/layout iterations, edit the renderer modules or shared style in a new
isolated author root, then run a new job path for the route. Each run re-renders
from the root's exact canonical JSON snapshot and records the current module/style
hashes and origins, so successive jobs compare fresh renderer outputs. Do not edit
or reuse a prior job directory, and do not feed a past generated `surveys/...`
surface into this tool.

## Expected authority gaps

- Development renderer smoke only: no State validation, writer execution, source
  receipt, semantic review, Gate, Architecture approval, Candidate, Preview,
  Publication, Release or in-place survey edits.
- Not a source-operation runner: it does not create new canonical source slots,
  receipts, review bindings or tool-basis/Git epoch proof, and it does not imply
  prior review transfer, replay acceptance or commit readiness.
- Diagnostic PDF/metrics only: strict `pypdf` checks parse/encryption/page count;
  log counts are local CI-pattern diagnostics, can duplicate lines and do not
  replace visual/geometry/link/glyph inspection. Layout warnings are not
  editorial or visual acceptance.
- Local TinyTeX TL2026 environment only; no remote CI equivalence, network,
  installs or guarantee of cross-environment reproducibility. `SOURCE_DATE_EPOCH`
  is the fixed prior tool timestamp, not a new root commit time.
