# SP R3 typographical erratum

Scope: narrow typo fix per `independent-review-r3.md` R3-low-1 only. No other prose, structure, mappings, cards, State, source, runtime, Git, network, or prior review files changed. Title/approved deck distinction is intact.

## Before (R3) pins

| file | SHA256 | bytes |
| --- | --- | --- |
| `outputs/reader-publication-20261221/SP.md` | `e31a62c18295077b3fb216e7e287e3fb76166ad464eb94e1b82a46e16d265668` | 199093 |
| `sp/authored-data.json` | `8b6c6b94f34f26fdf996df77727f6e01ca0fe52d59b8de5d5694be1d2c95d280` | 249737 |
| `sp/source-map.json` | `a84ae616257f3aa1c9f4ed83acc89521dc7b706972d9869505f687d7b5d94d0d` | 780365 |
| `sp/author-notes.md` | `c06e3eec90453ae525d32f2373d8c19a386abb58225019dd7f2e09e82dfc9a8b` | 7914 |
| `sp/r3-change-log.md` | `c1b73af7b5097d00011c4d2100152b04d5016b14b9d2e61937ba6d7bef596e56` | 4293 |

Preserved R1/R2 pins (`r1_sha256`, `r2_sha256`) were not modified:
- R1: SP `38047cb8…`, authored `1129784b…`, source-map `3aa98927…`, author-notes `ec61b118…`.
- R2: SP `8a68dace…`, authored `ac785b83…`, source-map `ef7eb4b1…`, author-notes `ccd075e5…`, r2-change-log `c057f9a0…`.

## Exact changed keys / before-after text

Changed files: **2**
- `outputs/reader-publication-20261221/SP.md` — line 969 paragraph.
- `notes/rephase-1-reader-publication-20261221/sp/source-map.json` — top-level key `/p6_scope_boundary` only (1 line changed; 15215 lines before/after).

Unchanged: `sp/authored-data.json` (0 occurrences of the typo; its concise p6 `theme_at_a_glance` row `見出しの範囲` already reads `見出しは設計目標の要約であり、無損失を一律に主張しない。…` and was not edited), `sp/author-notes.md`, `sp/r3-change-log.md`, `sp/r1/`, `sp/r2/`.

Diff (SP.md):

```diff
@@ -968,3 +968,3 @@
-この見出しは設計目標の要約であり、量子化・低ビット・枝刈りがすべて無損失で精度を保つという主張ではない。BitNet b1.58の同等性は3B規模、GPTQは3〜4ビット重みで小のパープレキシティ費用、SparseGPTは非構造50〜60%の一発疎化、MXは8ビット未満学習で最小損失、GGUF品質は提供者測定という各報告の範囲であり、精度保持は手法・ビット幅・モデル規模・タスク・校正/評価条件に依存する。
+この見出しは設計目標の要約であり、量子化・低ビット・枝刈りがすべて無損失で精度を保つという主張ではない。BitNet b1.58の同等性は3B規模、GPTQでは重みを3〜4ビットに量子化した際のパープレキシティの悪化が小さかった、SparseGPTは非構造50〜60%の一発疎化、MXは8ビット未満学習で最小損失、GGUF品質は提供者測定という各報告の範囲であり、精度保持は手法・ビット幅・モデル規模・タスク・校正/評価条件に依存する。
```

Exact `source-map.json` `/p6_scope_boundary`:

- Before: `この見出しは設計目標の要約であり、量子化・低ビット・枝刈りがすべて無損失で精度を保つという主張ではない。BitNet b1.58の同等性は3B規模、GPTQは3〜4ビット重みで小のパープレキシティ費用、SparseGPTは非構造50〜60%の一発疎化、MXは8ビット未満学習で最小損失、GGUF品質は提供者測定という各報告の範囲であり、精度保持は手法・ビット幅・モデル規模・タスク・校正/評価条件に依存する。`
- After: `この見出しは設計目標の要約であり、量子化・低ビット・枝刈りがすべて無損失で精度を保つという主張ではない。BitNet b1.58の同等性は3B規模、GPTQでは重みを3〜4ビットに量子化した際のパープレキシティの悪化が小さかった、SparseGPTは非構造50〜60%の一発疎化、MXは8ビット未満学習で最小損失、GGUF品質は提供者測定という各報告の範囲であり、精度保持は手法・ビット幅・モデル規模・タスク・校正/評価条件に依存する。`

Only the fragment `GPTQは3〜4ビット重みで小のパープレキシティ費用、` → `GPTQでは重みを3〜4ビットに量子化した際のパープレキシティの悪化が小さかった、` changed; reporting scope (`各報告の範囲`) unchanged.

## Title / approved deck distinction (intact)

`source-map.json` p6 package remains:
- `accepted_draft_headline_reused_in_sp_md_verbatim: true` (Draft-bound headline `精度を落とさず軽く持つ`)
- `accepted_draft_deck: 重みの量子化と活性の扱い、微調整と枝刈り、素朴な低ビットと型の定め、容れ物と実行環境が中心。手法と容れ物を混同せずに読む。`
- `sp_md_display_deck: 重みの量子化と活性の扱い、微調整と枝刈り、ネイティブ低ビットと型の定め、容れ物と実行環境が中心。手法と容れ物を混同せずに読む。`
- `deck_reused_verbatim_from_draft_result: false`
- `sp_md_deck_author_side_terminology_correction: true`

Accepted Draft history not rewritten; other 8 packages unchanged.

## Checks

- Typo `小のパープレキシティ費用`: 0 occurrences in SP.md, authored-data.json, source-map.json, author-notes.md, r3-change-log.md after fix.
- Reader-surface lexical scan (actual gate patterns): 0 violations.
- Hyperlinks: 12 anchors / 12 TOC links valid (subset true); 131 unique URLs identical before/after; no malformed URLs / no stale hyperlink changes.
- Counts unchanged: 9 packages, 130 selected (14 PRIMARY / 116 supporting), 130 notes/references, 15 obligations (2 SATISFIED, 13 LIMITATION), 21 current-contract blockers; no other changes.
- No embedded current-output hash fields existed in changed files to update; preserved R1/R2 pins untouched. No runtime/Git/network/project calls/subagents; scratch only in `/tmp/opencode`.

## Exact final pins for final checker

| file | SHA256 | bytes |
| --- | --- | --- |
| `outputs/reader-publication-20261221/SP.md` | `07072b3aac0bfff1f53df22e6d53b3b71b4820152fe41a7aeed446b32fdc49b6` | 199135 |
| `notes/rephase-1-reader-publication-20261221/sp/source-map.json` | `2de60f347cc8e13f03e46c2b66e781b549c6224b91d79caa5d6161395f7e78c4` | 780407 |
| `notes/rephase-1-reader-publication-20261221/sp/authored-data.json` | `8b6c6b94f34f26fdf996df77727f6e01ca0fe52d59b8de5d5694be1d2c95d280` | 249737 (unchanged) |
| `notes/rephase-1-reader-publication-20261221/sp/author-notes.md` | `c06e3eec90453ae525d32f2373d8c19a386abb58225019dd7f2e09e82dfc9a8b` | 7914 (unchanged) |
| `notes/rephase-1-reader-publication-20261221/sp/r3-change-log.md` | `c1b73af7b5097d00011c4d2100152b04d5016b14b9d2e61937ba6d7bef596e56` | 4293 (unchanged) |

(This erratum file's own hash is intentionally not embedded; compute it separately for final pin verification.)
