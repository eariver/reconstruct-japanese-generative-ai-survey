# real-prep-v3 — pre-run inspection and corrections

**INSPECTION_PASS** before setup. Evidence:
`pre-run-inspection.json` (14,907 B, SHA256
`fe915cca19575ff5b55af048b05c0003c1ec5b29f1967d74257db6b58bcbc2e7`).
Code: `code/real_prep_v3.py` (83,210 B, SHA256
`c93d8af6859b1ebaac6b91208f16e7b408265ed30754f98642f623345afd99db`).
Prior `real-prep` and `real-prep-v2` attempts and v2 partial copy are preserved
byte-exact/present (checked; no cleanup).

## Verified before setup

- **Old preserved raw refs:** `source-epoch/raw-commands-index.json` contains
  74 identical ref dicts exactly:
  - `refs/heads/weekly/2026-W34-v2-work` = `004269fb…`
  - `refs/heads/special/efficient-llm-2026-work` = `004269fb…`
  - both `refs/remotes/origin/*` = `004269fb…`
  - `refs/heads/codex/rephase-candidate-recovery` = `b40de600…` (separate ref)
  - raw HEAD file = `0ba0018d…\n`; raw HEAD commit body recomputed to
    `0ba0018d…`; raw `ls-tree` 2,495,570 B present.
- **Totals derived from pinned rows (no stale literals):** expected782 782 rows
  **12,583,943 B** + 11,577 retained rows verified against post-inventory
  **337,153,970 B** = **349,737,913 B** pre-input; + pinned inputs
  **103,295 + 223,592 = 326,887 B** = **350,064,800 B** operational baseline;
  counts 12,359 / 12,361. Source actual matches derived values.
- **Git plan:** direct `cat-file commit` body-OID recompute for HEAD→4daf→
  004269→2454→deaa (exact trees/parents: 2be0686e/4daf, 8166e6ca/004269,
  0b45d1fd/2454, a5483f43/deaa); recovery separate ref with **no ancestry
  assumption**; direct `.git/HEAD` and loose-ref file reads; `ls-tree` for
  committed-blob equality. No `show`, `log`, `rev-list`, `merge-base`,
  `for-each-ref`, `symbolic-ref` or `rev-parse` walks.
- **pypdf visibility (no product imports):** planned isolated env with
  `HOME={scratch}/iso-home`, `PYTHONUSERBASE=/home/eariver/.local` imports
  `pypdf 6.16.2` from `/home/eariver/.local/lib/python3.14/site-packages`;
  visibility is PASS.
- **Entrypoint source checks:** both CLIs expose exactly `--repo-root`,
  `--state`, `--input`, `--semantic-review`, `--materialize-surface-only`
  (`store_true`). Source line markers verified for `publication/v2`,
  `publication_root.mkdir`, weekly `core.write_json(surface_path, surface)`
  (production `write_json` line 150–152), Longform `_write_bytes_exclusive`
  `os.open(..., 0o644)`, and stdout fields `structured_surface`,
  `surface_sha256`, `SURFACE_MATERIALIZED`.
- **Expected post-modes under child umask `0o002`:** W34 new file `0o664`,
  dirs `0o775`; SP new file `0o644`, dirs `0o775`; dirs are
  `sources/<issue>/publication` and `.../v2`.
- **Source/hashes/pins:** 782 expected rows, 11,577 retained rows, 45 Git-only
  absences, both DRAFT_COMPLETE State data observations, profiles
  `source_root=sources/<issue>`, R2 input hashes against independent binding.

No copy, writer, real marker, reconstruct Git, network, project import or
subagent was used for this inspection.
