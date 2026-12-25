# real-prep-v2 — pre-run stale-assumption inspection

**INSPECTION_PASS** before copying or writing operational evidence. Evidence:
`pre-run-inspection.json` (11,141 B, SHA256
`216666769ffcb265c1f019326b74f6967a84962cdc25a7737c2a9bae4e137f31`).
Script: `code/real_prep_v2.py` (79,152 B, SHA256
`4c46f8e7675de5d67b421012dc57407d51abea30cbe429b71f16d423186322ae`).
Old failed `real-prep/` evidence is preserved and unchanged.

## Fixed stale totals (derived, not observed oracle)

Old `real-prep` hardcoded two stale byte totals from 4daf before the source-epoch
11 modified source rows and 5 new tests:

| field | old stale literal | fixed derivation |
| --- | ---: | --- |
| source pre-input worktree bytes | 349,249,197 | pinned expected782 782 row bytes **12,583,943** + 11,577 retained rows verified against post-inventory (row bytes **337,153,970**) = **349,737,913** |
| operational with-inputs baseline bytes | 349,576,084 | pre-input derived **349,737,913** + two R2 input pins **103,295 + 223,592 = 326,887** = **350,064,800** |

Counts are also derived: 782 source + 11,577 retained = **12,359** pre-input;
plus 2 inputs = **12,361** operational baseline. No observed total is used as
the expected oracle; source row bytes come from pinned `expected782.json`,
retained rows are checked against pinned `post-inventory.json` SHA256/mode,
and input bytes come from the two pinned R2 files / independent binding.
Git object/file counts are dynamic inventories, not hardcoded.

## Other stale-assumption checks

- `expected782.json` pin: 196,567 B `23afb2af…` (782 rows); old777 777 rows
  195,378 B `873b84aa…`; post-inventory 12,354 entries 3,246,789 B `619648ea…`;
  Git-only inventory 45 rows/23 OIDs 12,008 B `e97f2b83…`.
- Source count/bytes observed during inspection equal the **derived** values
  (12,359 / 349,737,913), not a hardcoded literal; source HEAD raw is
  `0ba0018d…\n`; both working States are `DRAFT_COMPLETE` data observations,
  both profiles point to `sources/<issue_id>`.
- Independent R2 binding (documentary machine + recheck machine) confirms
  `weekly-input-r2.json` `f3fe96fe…` (103,295 B) and
  `longform-input-r2.json` `0947cf7e…` (223,592 B).
- Actual entrypoints inspected from source (stdlib AST/text, no project imports):
  - W34 `scripts/survey_weekly_semantic_publication_v2.py` 15,377 B `a6dd62a6…`
  - SP `scripts/survey_longform_semantic_publication_v2.py` 37,671 B `386f30a5…`
  - Both expose exactly `--repo-root`, `--state`, `--input`,
    `--semantic-review`, `--materialize-surface-only` (`action=store_true`),
    and source contains `reader-surface-input-v2.json`,
    `structured_surface`, `surface_sha256`, `SURFACE_MATERIALIZED`,
    `publication`.
- Planned canonical outputs and absent dirs observed:
  `sources/2026-W34/publication/v2/reader-surface-input-v2.json`,
  `sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json`;
  no `publication` dirs or surface-named files exist in source; source lacks
  the two new execution/reader-repair inputs (to be added only in new copy).
- Old failure preserved: `real-prep/setup-evidence.json` `96914353…`,
  `real-prep/code/operational_setup.py` `f8952b4a…`,
  `real-prep/STOP-FAILURE.md` `8a8b3636…`.

No writer, copy, marker, reconstruct Git, network, project import or subagent
was used for this inspection. Next authorized step: one `setup` run.
