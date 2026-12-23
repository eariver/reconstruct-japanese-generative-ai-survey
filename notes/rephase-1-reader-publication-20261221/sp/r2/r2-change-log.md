# SP reader-publication r2 change log

Scope: author-side proposal correction only. No Git/readback, runtime imports/writers, network, source/State edits, approval, or TeX build. r1 preserved under `sp/r1/` unchanged (hashes in `author-notes.md` §0 and `source-map.json` `r1_sha256`).

Changed active files:
- `outputs/reader-publication-20261221/SP.md`
- `notes/rephase-1-reader-publication-20261221/sp/authored-data.json`
- `notes/rephase-1-reader-publication-20261221/sp/source-map.json`
- `notes/rephase-1-reader-publication-20261221/sp/author-notes.md`
- `notes/rephase-1-reader-publication-20261221/sp/r2-change-log.md` (new)

## Findings disposed in r2

| Finding | r2 disposition | Evidence location |
| --- | --- | --- |
| F1 D032 vs D126 / launch scope | D032 accepted Raw-confirmed launch scope (2025-09-29 Raw date, DSA debut, open release, API price cut, app/web/API); D126 kept as search-excerpt/API-doc supplement; removed D032 "本文は取得しておらず"; qualified DSA debut; exact launch URL/source date 2026-09-22. | SP.md D032/D126 notes, refs, p9 narrative/boundary; source-map evidence_bindings D032 notes |
| F2 CED order | Standardized prefill 8B / decode 16B everywhere (D123/D030 narrative + notes). | SP.md p4/p9; source-map technical_note_basis |
| F3 terminology | Group DRO（分布ロバスト最適化）, 採点用（評価用）プロンプト, 事前学習（pretraining）・推論, ネイティブ低ビット, Lightning Indexer（稲妻型索引器）, FSDP wording, H2O eviction category separate from selection/placement/offload, スライディングウィンドウ, アテンションシンク（吸着）, 活性チェックポインティング, グッドプット（遅延制約を満たす処理量）, 評価スキャフォールド, スケジューリング, ライブ更新の順位表, watch/current-edition wording. | SP.md full scan; author-notes §1 F3 |
| F4 D145 source/title | Reader/display title + bibliography use `QwenLM/Qwen3.8-Flash-Next (GitHub repository)`; lineage stated as 本稿の系譜整理 with searched-negative/non-exhaustive limitation; accepted card internal assessment title preserved in source-map. | SP.md D145 note/ref; source-map records/technical_note_basis/notes |
| F5 D030/D119 exact source | D030 exact commit-pinned README raw URL + `dba1be0` + 2026-09-10/2026-11-01; D119 exact NVIDIA/Triton GenAI-Perf docs URL + 2026-09-22 (pub date not stated). Removed landing/repo substitution and URL-conflict boilerplate. | SP.md D030/D119 notes/refs; source-map evidence_bindings |
| F6 all 21 discrepant URLs | All 21 note+reference entries use exact accepted card source URLs with source-level publication/access dates; old canonical/homepage locators not promoted; 8 wrong-identity + D032 get concise identity note; no withheld URLs; no silent normalization. | SP.md notes+refs; source-map records/evidence_bindings; author-notes §1/F6 |
| F7 D062/D093 multi-source | D062 primary SARATHI `2308.16369` + supporting Sarathi-Serve `2403.02310`; D093 primary abs identity `2509.16941` + supporting v2 full text `/html/2509.16941v2`; both links/source dates in note+ref; editorial choice per astra §3, not live authority; bound to card/task/supplement/Raw pins. D093 follow-up Pro Verified named with body outside scope. | SP.md D062/D093 notes/refs; source-map evidence_bindings; authored-data editorial_multi_source_choices |
| F8 D154/D150/D151/D131 | OVERRULING fixed with dataset/GPT-4 context; D150 Qwen2.5-Math harness/temp 0.6/top-p 0.95/N=64 AIME-AMC and N=16 MATH-OlympiadBench/max 32768; D151 同程度（comparable） + λ=1.0; D131 同種の提供者相対値（同一測定条件か未確認）+ named HF transformers GLM5-next doc. | SP.md notes/p7-p9; source-map technical_note_basis |
| F9 primary context/D165 | D008 27B 14/14 + 3.7-Plus 8/14 remainder 2.6 pts; D027 48B/3B; D123 45T/1/4/1/8; D125 Speciale/Gemini-3.0-Pro/2025-11-10; D164 B200/n=2; D165 labelled マージ存在・変更範囲の確認のみ. | SP.md primary notes/narrative; source-map notes |
| F10 cross table overstatements | GLM row2 大規模モデル（744B総・40B活性）; DeepSeek row1 lists per-document mechanisms, not progressive lineage; still 4 qualitative non-ranked dimensions. | SP.md cross table; authored-data cross rows |
| F11 p6 headline bounds | Retained Draft-bound headline as framing; added scope paragraph after §6 deck, theme-overview row, claim-boundary paragraph with concrete per-method bounds. | SP.md §6; source-map p6_scope_boundary; author-notes |
| F12 substantive second points / inference labels | Rewrote generic P2s into concrete card-derived points or explicitly labelled 本稿の整理/系譜整理; updated coverage wording to 130 assigned-DID notes (not 260 independent findings); depth variance recorded (D165 existence-only, D032 launch-only, D130/D119 identity/docs-only). | source-map technical_note_basis; author-notes |
| F13 boilerplate / Jev wording | Removed repeated URL-bookkeeping and withheld-locator sentences; one source-specific limitation per note retained; p8 distinguishes D070/D071/D141 archived versions; 1.14 drift treated as reference-date post-cutoff observation; API/calibration out-of-scope wording corrected; p9 watch wording replaced. | SP.md §8 notes/claim boundary; author-notes |
| F14 minor citation/attribution | D054 names SGLang paper; D157 bibliography labelled EACL 2026 Findings conference/summary scope with author info not acquired; D036 ICML'24 title vs v3 PDF clarified; D094 title includes Terminal-Bench 2.0; Scale AI double period fixed; D002 card verification-date discrepancy recorded only in source-map. | SP.md relevant notes/refs; source-map notes |
| Navigation | Linked TOC to explicit HTML section anchors (`#sec-1`…`#sec-9`, `#cross-family`, `#summary`, `#references`). | SP.md TOC/anchors |

## Counts after r2

- 9 packages; 130 selected DIDs; 14 PRIMARY / 116 supporting; 130 technical notes; 130 references.
- 15 obligations (2 SATISFIED: O01/O07; 13 LIMITATION); O13–O15 limitations + 5 residual limitations retained.
- 30 glance rows; 22 narrative sections / 48 paragraphs; 31 timeline rows; 18 synthesis paragraphs; 14 claim-boundary paragraphs; 4 cross dimensions; 3 final-summary paragraphs.
- 21 current-contract source URL/provenance blockers: 19 exact single-source selections + 2 editorial multi-source choices. `source-map.json` has 21 complete `evidence_bindings`; all card SHA, task SHA, claim/limitation source IDs, supplement entries and Raw pins checked matching (30 supplement Raws total present/hash-matched).
- `authored-data.json`: `PROPOSAL_FOR_FUTURE_SOURCE_SELECTION_NOT_VALID_UNDER_CURRENT_CONTRACT`, `not_claimed_valid: true`, `current_accepted_source_change: false`; no `authored.json`.

## Still open / not claimed

- Current contract still fails closed at 21 records before authored input (first EFF-D094 at `survey_longform_derivation_v2.py:509` -> provenance lines 95/102). No accepted source changed or repinned. 19 single-source selections need a supported future reader source-selection change; D062/D093 need explicit authority selection or separate route decision.
- p6 headline remains Draft-bound with scope boundary; p6 SP.md display deck changes one term (`素朴な`→`ネイティブ`) as disclosed author-side correction, while accepted Draft deck remains in source-map. This proposal Markdown is not a byte-identical Draft-deck projection.
- No runtime validation/import, TeX/PDF, approval, or independent acceptance in this unit. Independent review of the exact revised bytes remains required; residual source-scope limitations (card/abstract/section, per-figure/harness/version pins, vendor non-reproduction, Jev thin independent evaluation, AIPerf/watch out-of-scope) remain.
