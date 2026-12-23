# W34 reader manuscript — R2 change log

Status: **R2_CORRECTIONS_APPLIED_TO_PROPOSED_RENDITION / AUTHOR_NOTES_ONLY / NO_SEMANTIC_PASS / NO_PDF**. The prose is still a proposed reader rendition, not output of the generated Weekly path. Original accepted Draft/Architecture/Evidence/State inputs are fixed and unchanged; the current generated path blockers remain. R1 initial files are preserved byte-exact under `w34/r1/`.

## Preserved R1 inputs

- `w34/r1/W34.md` — SHA256 `ccc2692d044cacce2bacf21758cf183f4db3833189119b4b51abf815192d9384`.
- `w34/r1/author-notes.md` — SHA256 `7efdb0b61304f1670af279e763ea5c148913a5966bbc27534241897bc237064c`.
- `w34/r1/authored.json` — SHA256 `ffe90ff9b8912676618ae17310241dc6a5d06c2fffecd3552660d706a4f99e66`.
- `w34/r1/source-map.json` — SHA256 `4e2f80e0dc3e01d7e3da21b98912f713cce42a0d6da57e8f5d9c8e8017a766c4`.

## Source provenance scope

- Corrections are based on the active 4daf working copy, active Evidence acceptance/cards (45 selected), Draft results/Architecture, and the saved captures/source observations reviewed in `w34/independent-review.md` and root §3–4.
- No new source acquisition, network call, project import/runtime/writer/validator call, Git command/readback, TeX/PDF build, or accepted-input edit occurred.
- No unselected URL was added to `W34.md`. Links remain only active Evidence card `sources[].url` / `artifact.canonical_url`; 56 link occurrences / 53 unique URLs.
- Saved DailyX/X records are noted only as source-observation context in notes; they are not accepted card source URLs and were not linked. Social observations are leads only: they prove neither adoption nor absence of reaction.
- Source-map trace retains original card limitations/boundary wording (including original raw byte counts for trace only); raw byte counts and internal acquisition metadata were removed from `W34.md` reader prose.

## Blocker corrections

- **B-01 c040 DeepSeek unconfirmed dollars**: removed `$0.66/$1.98` from W34.md; text now says concrete figures are not shown and not first-party verified. Retained first-party-confirmed half-peak statement and table row without dollar figures.
- **B-02 c023 Grok context vs input**: changed `50万トークンの入力` to `50万トークンのコンテキスト（文脈長）`; table now says `50万トークンのコンテキスト`. Pricing remains input $2 / output $6 per 1M tokens as active claim, not exhaustive tariff list.
- **B-03 c010 stablecoin / identity**: replaced `ドル連動資産の財布` with `ステーブルコイン対応ウォレット`; replaced `本人確認の分離`/`ID分離` with `認証情報の分離（AgentCore Identity）`; fiat/regional scope remains unconfirmed.
- **B-04 c011 Files retention**: removed secondary ZDR assertion and blanket absence claim from reader prose/table; text now says retention is not asserted here and provider documentation must be checked. Source-map retains original accepted limitation as trace; captured docs conflict noted in author notes, not reader text.
- **B-05 internal processing metadata/raw bytes**: removed raw byte counts (KEV HTML shell and MSRC shell), internal mention count (`12の言及`), `初回観察`, RSS-process wording, and acquisition wording from reader prose; table cells reworded for readers. Trace may retain original boundary wording.
- **B-06 community note**: removed absolute `唯一`, `公開URLも確認できない`, and blanket no-reaction framing. Scope is manuscript material; saved X observation includes a public URL description but is not an accepted card URL, not linked, and is a lead only; cannot prove adoption or no reaction. Author notes and source-map community grounding updated.
- **B-07 weekly cutoffs/weekend**: removed `週末22時UTC`. Boundary-near items use actual cutoffs: end 2026-08-21 22:00 UTC (18:00 EDT), start 2026-08-14 22:00 UTC (18:00 EDT), correctly assigned per item. Interior dates (e.g., Aug 17) are date-level only and no unsupported Aug 17 UTC boundary is asserted. Header/frontmatter state start/end boundaries.

## Optional and clarity corrections

- **O-01 terminology**: c010 credential isolation now separated from identity proof/verification (`認証情報の分離`), and stablecoin support separated from fiat currency claims.
- **O-02 cover repetition**: removed duplicated cover headline label and cover blockquote labels; headline appears once, deck is subtitle paragraph, anchors are main points.
- **O-03 repeated disclaimers**: reduced repeated generic no-reproduction/guarantee phrasing; kept item-specific limits and consolidated general scope notes.
- **O-04 paper wording**: changed defensive `論文は4本だけ` phrasing to `本稿で扱う論文は4本` while keeping all four as author-reported background only.
- **O-05 metadata**: simplified Defender's Window RSS/acquisition wording; reader-facing table wording avoids internal shell/byte metadata; raw counts remain only in trace.
- **O-06 wording precision**: DeepSeek Vision is `マルチモーダル画像理解`; Claude Foundry wording no longer asserts simultaneity; Antigravity IDE extensions note preview status; ZDR exception says `CSAM（児童性的虐待素材）報告の例外`.
- **O-07 table/trace**: table note now says `表に示した単価は100万トークンあたり`; per-card `reader_links_used` trace preserved/recomputed against accepted URLs; raw bytes remain trace-only.
- **Reader relevance**: added table-use guidance in frontmatter and one concrete deployment-decision paragraph per section, each supported by the section's claims; all 45 roles and attributions retained.

## 6-key input parity and status guards

- `w34/authored.json` remains exact six-key envelope: `{schema_version, issue_id, runner, cover, frontmatter, final_summary}`; `cover` = `{headline, deck, anchors}`, `frontmatter` = `{heading, lede, scope_notes}`, `final_summary` = `{heading, paragraphs}`; no extra keys.
- `final_summary.heading` remains verbatim `今週の総括 — 分布と統治の週`; final paragraph remains verbatim `profile_synthesis.current_interpretation`; three paragraphs total; cover/frontmatter/final_summary text matches W34.md.
- Status guards: prose is not yet the generated Weekly path output; the authored envelope cannot override body; original accepted inputs are fixed; Weekly discovery binding and 28 intake locators remain blockers; no semantic PASS, approval, PDF, visual review, Stage/State advance, or publication.
- No project runtime calls were made; read-only JSON validation used stdlib/jq only. `apply_patch` was unavailable; write/edit tools and a stdlib generator under `/tmp/opencode` were used, with tooling disclosed in `author-notes.md`.
