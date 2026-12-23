# Reader publication entry check — 2026-12-21

Result: **ENTRY_CHECK_PIN_MATCH_STOP_BEFORE_OPERATION**

Observed 2026-12-21T14:13:54Z. Read-only entry check under [README.md](README.md) and [Draft closeout §5](../rephase-1-draft-basis-scaling-repair-20261206/astra-closeout-resolution.md): no project imports or runners, no Git commands/status/HEAD/log/readback, no network/install/home changes, no candidate or existing-workspace mutations. Scratch only in `/tmp/opencode/reader-publication-entry-20261221/`. Only this packet was written. Machine: [entry-check-machine.json](entry-check-machine.json) — 57,842 bytes, SHA256 `8e707b612a0f4c4de190c957112dbdefab556e7be69bf56b6b4955858a11c540`.

## Inventory and expected digest

- Candidate worktree `.rephase-1-editorial-runtime/draft-basis-scaling-real-20261213T172251Z/candidate-work`, excluding `.git`: **12,354 physical files** scanned (`sha256` + `phys`). Exact match to `notes/rephase-1-draft-basis-scaling-repair-20261206/stage-advance-preparation-20261220T163700Z/raw-advance-SP/post-inventory.json`: 0 missing, 0 extra, 0 SHA256 mismatches, 0 phys mismatches, 0 symlinks/aliases/nonregular files.
- Saved post-inventory: 3,246,789 bytes, file SHA256 `619648ea08a5b34bf6944f5a8a2cba01f8ccdde2f45900650a8ad70d50f26a16`, canonical digest `d3be9564db2e4303590d7db957621930772446d438b9964c5c9be897a16f2dec`.
- Original external `outputs/draft-complete-4daf304f/verification.json` (25,676 bytes, actual SHA256 `2282dbda9853cae585015c59afd6dbddb2473dbdeff1d45d841213a26c62564a`, `status=PASS`, `display_only=true`): `final_sp_post_inventory` expected bytes/SHA256/count/canonical digest match both the saved post-inventory and the current worktree; canonical digest recorded in observation and advance-result matches `d3be9564…`. External pack file pins (README, W34, SP, manifest, verification.md) all match.
- Advance chain: W34 pre 12,352 canonical `7c68e451d1767c6e72b5f4912dc5ead0323a2c565d74825c40e2d4139f1f3b31`; W34 post = SP pre **byte-identical** 3,246,586 bytes SHA256 `8b8e8cc36997b5ecd3216e774f43c972a3c192c30d11ed89cac60775f37d6115` canonical `f709e5a848462846813ab9e9e45de50116b31e9502e31f1ec28369df41eca338`; SP post 12,354 canonical `d3be9564…`. All recorded `advance_chain` fields match actual files/outputs.
- Snapshot manifest (`outputs/draft-complete-4daf304f/manifest.json`, 20,312 bytes SHA256 `a7d45a3acd4adc622cecb6b3453b46b507e0e1bf61cd8ce0b2dc5c3c6d0552fc`): **44/44** rows match live worktree and 44/44 snapshot copies (bytes/SHA256/mode); total 9,378,794 bytes. Categories: approved_input 2, draft_v2 34, production_state 2, architecture_checkpoint 2, stage_validation 2, stage_review 2. Issue totals: 2026-W34 18, SP-efficient-llm-2026 26.

## Source 777 and 45 Git-only

- `expected777-manifest.json` 195,378 bytes SHA256 `873b84aa3965fee4f60ea4d84fec0c62a1a39f07684a418db6af092a8d9090c5` matches plan pin; `intended_files=777`. **777/777** files present and match bytes/SHA256/phys mode and post-inventory. Prior old776 manifest pin (`2d340788…`, 188,236 bytes) matches; `new_pins_source` exists (1,130 bytes SHA256 `028828f8…`).
- Git-only retained inventory `review-data-retained/git-only-retained-inventory-20261204T013614Z.json`: 12,008 bytes SHA256 `e97f2b83a92b144e9564f4ac31b0c1774e731773f4dabdba4fb7de0e2d02d755` matches plan pin; **45/45 absent** (0 present, 0 in post-inventory), 23 distinct OIDs; prefixes `sources/2026-W34` 44 and `surveys/weekly` 1.

## Both routes — State / Gates / CP / Draft

| Element | 2026-W34 | SP-efficient-llm-2026 |
|---|---|---|
| State | 5,467 B, `9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab` | 5,623 B, `6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed` |
| State facts | DRAFT_COMPLETE; next `stage:reader-publication-validation`; terminal null; history 7; draft=passed, validation/publication_preview/freeze/release pending; Architecture approved, Preview pending/provenance null | same |
| Pre→post State delta | Exactly 5 keys (`checkpoint_provenance`, `history`, `lifecycle_state`, `machine_checkpoints`, `next_action`); history prefix preserved +1; only draft checkpoint pending→passed; saved pre-state 5,084 B `e3fe8037…` | Same 5 keys; saved pre-state 5,227 B `12f404a7…` |
| Checkpoint provenance | 8 non-null path/SHA pins verified; validation null | 8 non-null pins verified; validation null |
| Architecture Gate | approval 674 B `55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065`, APPROVED; review record 1,514 B `d2c3e5e1…`; memo 2,037 B `be9672a2…`; no publication-preview gate file | approval 700 B `472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54`, APPROVED; review record 1,605 B `fc842409…`; memo `be9672a2…`; no preview gate file |
| Draft checkpoint | `ARCHITECTURE_ESTABLISHED.json` 6,784 B `a7c9b63170e97226b02206e97f264f6e46c718cbdf3c37a7c9ab22f5c5d85d04`; from ARCHITECTURE_ESTABLISHED→DRAFT_COMPLETE; checkpoints `["draft"]`; recorded 2026-12-20T16:49:03Z; 12/12 artifacts verified; 2 PASS reviews; `VALIDATED_DRAFT.json` absent | `ARCHITECTURE_ESTABLISHED.json` 8,859 B `90f10ffab9843d4c8f970ee2f5586282bb34cfaef96ea141c53b37ff1844961c`; recorded 2026-12-20T16:59:33Z; 20/20 artifacts verified; 2 PASS reviews; `VALIDATED_DRAFT.json` absent |
| Draft report | 4,212 B `c786e0bd67258fe8caa2c34263b021adc98faebfeadb23797a8ffd598fba5b6c`, PASS, 12 artifacts; pre-state SHA matches | 6,183 B `84170327a205d84dde5a928a07d3ad60a63e710bbf86530ab2d57417cbe2e9ab`, PASS, 20 artifacts; pre-state SHA matches |
| Stage review | 2,345 B `59d3a62f…`, 2 review rows (CORE_STAGE_CONTRACT, INDEPENDENT_W34_GENERATED_DRAFT_REVIEW_R2); independent review doc/machine pins match | 2,476 B `337dc575…`, 2 review rows (CORE_STAGE_CONTRACT, INDEPENDENT_SP_GENERATED_DRAFT_REVIEW_R3); pins match |
| Draft v2 | 13 files, 5 complete package pairs, all JSON parse; matches snapshot manifest | 21 files, 9 complete package pairs, all JSON parse; matches snapshot manifest |
| Writer plan / input | plan and input pins match (`d9124ed8…` / `41c1dd94…`) | plan and input pins match (`45f49d0d…` / `4ffea597…`) |

All State/Gate/CP/Draft pins match external `verification.json`; no mismatches.

## Live output slots — all absent for both routes

Stage `DRAFT_COMPLETE → VALIDATED_DRAFT`, handler `stage:reader-publication-validation`, validator `validate:reader-publication`. For each route `source_root` = `sources/<issue>`, `survey_root` = `surveys/weekly/2026-W34` (W34) or `surveys/special/efficient-llm-2026` (SP):

- 6 configured stage artifacts: `{source_root}/publication/v2/reader-manuscript-v2.json`, `{source_root}/publication/v2/quality-regression-bundle-v2.json`, `{source_root}/publication/v2/semantic-editorial-review-v2.json`, `{source_root}/publication/v2/visual-review-v2.json`, `{survey_root}/main.tex`, `{survey_root}/main.pdf`.
- Canonical Reader Gate slot: `{source_root}/publication/v2/reader-surface-gate-v2.json`; validation checkpoint: `{source_root}/orchestration/v2/checkpoints/VALIDATED_DRAFT.json`.
- Route materialization auxiliary slots (`reader-surface-input-v2.json`, `reader-surface-semantic-review-v2.json`, `validated-source-manifest.json`, `interactive-semantic-publication-input.json`, `quality/*`, `main.tex`, `references.bib`, `jgaisurvey.sty`, `main.log`, `main.pdf.sha256`) also absent.
- Directories `sources/<issue>/publication`, both `survey_root`s, and `surveys` are absent; 0 post-inventory entries under `publication/` or `surveys/`.

## Offline build dependencies

- `command -v`: **ABSENT** `lualatex`, `latexmk`, `biber`, `bibtex`, `xelatex`, `pdflatex`, `luatex`, `tex`, `kpsewhich`, `tlmgr`. **PRESENT** `/usr/bin/python3` (3.14.4), `/usr/bin/perl` (5.40.1), `/usr/bin/pdftoppm`, `/usr/bin/pdfinfo`, `/usr/bin/pdftotext`, `/usr/bin/pdffonts`, `/usr/bin/pdfimages`, `/usr/bin/pdftocairo` (Poppler 26.01.0), `/usr/bin/gs` (10.06.0), `/usr/bin/fc-list`, `/usr/bin/fc-match` (fontconfig 2.17.1). Absent `qpdf`, `mutool`, `magick`, `convert`, `pdfcairo`.
- Exact documented prior TeX path `/tmp/opencode/jgas-texlive-20261019T133205Z/texlive/bin/x86_64-linux/lualatex`: **absent** (root and bin directory absent; `lualatex`/`latexmk`/`biber`/`xelatex`/`pdflatex`/`kpsewhich` companions absent). `/usr/local/texlive`, `/opt/texlive`, `/usr/share/texlive` absent.
- Fonts: `fc-list` 563 total, 81 Japanese-capable, **0 HaranoAji** matches (HaranoAji Mincho/Gothic unmatched); Noto Sans/Serif CJK JP present locally. `templates/survey/README.md` requires `jlreq` + LuaTeX-ja + TeX Live HaranoAji preset — not satisfiable offline here.
- Configs: `.latexmkrc` 218 B SHA256 `18199fd8…` markers (`$pdf_mode = 4`, `$lualatex`, `$biber`, `$max_repeat = 5`) present; `jgaisurvey.sty` 6,569 B `035645ca…`; `build-weekly-survey.yml` `82840cf5…` and `build-special-pdf.yml` `8c779e60…` both use `xu-cheng/latex-action@v4`, `texlive_version: 2026`, `latexmk_use_lualatex: true` (CI action, not offline). Requirements `jsonschema==4.23.0`, `pypdf==6.16.2` installed at exact pinned versions. Editorial publication recipes require `lualatex` with `biber` or `latexmk` companion in the same bin directory.

## Mismatches and stop

- Inventory/source/snapshot/State/Gate/CP/Draft pin mismatches: **none** (`mismatches: []`).
- Offline toolchain gaps: TeX binaries absent from PATH; documented prior TeX path absent; HaranoAji fonts absent and TeX Live absent. No installation/network attempted.
- **STOPPED_BEFORE_ANY_READER_PUBLICATION_OPERATION.** No reader source, PDF, State, Gate, CP, or Draft data was changed; no operation started.
