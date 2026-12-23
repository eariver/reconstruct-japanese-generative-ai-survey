# W34 reader manuscript — R3 final proposal change log

Status: **R3_FINAL_PROPOSAL_PASS_APPLIED / AUTHOR_NOTES_ONLY / NO_SEMANTIC_PASS / NO_PDF**. R3 is a bounded proposal text correction; prose is not generated-path output, accepted inputs remain fixed, and original generated-path blockers remain.

## Preserved R2 bytes

- `w34/r2/W34.md` — `765ece6cdebfbf61cfccb6eead9a05e30a0d554e13694af1b385057d739a8263`.
- `w34/r2/author-notes.md` — `e5e61ea5f00c7829543c25841bde09d697b6259d03c6ea0098a47e629b23840a`.
- `w34/r2/authored.json` — `e3a4243edc045271c99427414c57fda30bc8105bf5b4feba222e0fa82948e54d`.
- `w34/r2/source-map.json` — `f8d503e81007f8dcb557da255e62ed9af13aa1b3e62ec4bdc6dd0e0e1cfae3cd`.
- `w34/r2/r2-change-log.md` — `6a994fbffe73be070ab2d0b57a17531546f0c9755ca6ebb80804d4d4ca436fb0`.

R1 under `w34/r1/` remains byte-exact as well. No Draft/Architecture/State/Evidence input, source/runtime, Git, or external acquisition was changed or called.

## HC corrections

- **HC-01 section 1 decision**: removed `データを置ける地域`. The decision now compares `Global/Geoの推論経路を含む地域別の提供可否（データの保存場所を保証する記載ではない）` and `管理画面で確認できる地域別の提供可否`; it does not imply data residency or storage-location guarantees.
- **HC-02 section 3 decision**: separated Messages sending consent/recipient selection from Teams PR approval. Teams now states repository administrators can require additional approval before merge for pull requests attributed to the Teams Copilot integration identity. Slack is explicitly described as having no such approval-required setting in captured material; the paragraph no longer generalizes an approval-required setting across the three surfaces.

## Optional O-R2 and flow fixes

- **O-R2-01**: removed remaining JS-shell wording from reader prose; KEV HTML page is simply not used for content verification, and MSRC document is not used for content verification.
- **O-R2-02**: restored `有意性検定` to The Commercial Tax limitation (`独立した再現、有意性検定、別の監査はない（著者報告）`).
- **O-R2-03**: varied the five section decision paragraphs and removed repetitive `この表は…ために使う` framing; individual source limits retained. Frontmatter now says each table is a reading aid, not a formulaic instruction.
- **O-R2-04**: source-map `reader_relevance_additions` updated for HC-01/HC-02; active hashes and R2 preservation added; author-notes updated to R3.

## Coverage, parity, and status

- All 45 selected IDs, roles, attributions, limitations, 97 boundary traces, 10 obligations, and 2 Weekly requirements remain; 56 Markdown link occurrences / 53 unique URLs remain accepted Evidence-card URLs; no links added or removed; no unselected URLs added.
- Closing heading `今週の総括 — 分布と統治の週` and final paragraph `profile_synthesis.current_interpretation` remain verbatim; authored.json remains exact 6-key envelope with cover/frontmatter/final_summary matching W34.md.
- Active manifest hashes in source-map match active files; R1/R2 preserved hashes match. No other scope changes were made.
