# Independent coverage recheck v2 — 2026-12-26

Recheck of `coverage-v2/W34.json`, `coverage-v2/SP.json` and `coverage-v2/evidence.md` against `independent-coverage.md`, the exact `acde3d9f` candidate worktree, approved Architecture, Human dossier/decision, active typed supersession evidence, Draft and actual TeX/PDF. Read-only; no project import, Git, network, subagent, runtime edit or State action. Only this file written.

## Verification

- Exact source identities unchanged: W34 TeX `72002cab…` / PDF `ac61e780…` (15 pp); SP TeX `be39d518…` / PDF `347e0dd1…` (65 pp). Strict pypdf page facts remain consistent.
- Active typed supersession authority now correctly cited: W34 `.../w34-repaired-20261112-r2/candidate/profile-completeness.json` `d869027a…` (71,532 B; 2 LIMITATION + 1 SATISFIED; checkpoint `73ab28ea…`); SP `.../sp-repaired-20261112-r2/candidate/profile-completeness.json` `b4378609…` (34,249 B; 2 SATISFIED + 13 LIMITATION; checkpoint `2a528ed5…`). `coverage-v2/evidence.md` no longer cites inactive canonical profile-completeness hashes; active SP EFF-O10 rationale included.
- Structural check: W34 10/10 exact `(package_id, must_cover_requirement)` pairs + 2 reader requirements; SP 15/15 exact pairs + 1 requirement; schema fields exact; no duplicate locations/pairs; SP locations remain exact 11 numbered `Section N — title` strings; no internal unresolved Discovery-ID/lexical-pattern hits found.
- `FULFILLED` remains schema-const accountability only; the 13 SP LIMITATION rows and W34 LIMITATION/residuals are disclosed, not upgraded. No fabricated research satisfaction.

## W34 — verdict: PASS

All three v1 findings resolved: P1 adds `少なくとも`; P5 removes Section-3 `値下げ因果`; WEEKLY_COMMUNITY_MOVEMENT now distinguishes Section 6's X-lead-only text from Section 1's plan/Aug-26/waitlist bullet and adds the Section 1 location. Active profile paths/hashes, 2 LIMITATION + 1 SATISFIED, and residues are correctly recorded. Limited coverage is truthful and matches actual TeX/PDF.

## SP — verdict: CHANGES_REQUIRED (wording-only; all v1 substantive findings resolved)

All nine v1 detail corrections are present (EFF-O03 DeeBERT/D117 omission; EFF-O04 license pins; EFF-O05 DSpark current-only/UNVERIFIED; EFF-O06 conditioned figures; EFF-O10 precedent as uncovered gap plus architecture/current-only provenance; EFF-O11 V3.2 announcement-only; EFF-O13 reader-vs-upstream distinction; EFF-O14 deferred surveys; EFF-O15 no reader future-handling statement). Three wording corrections remain before manifest/Gate use:

1. `SP.json:47` EFF-O04 still places `Kimi報告書の非商用/改変不可ライセンスと重み許諾の区別` inside the `…は未確認` list. That distinction **is** stated in `main.tex:942`; only its version/conditions pins are outstanding. Replace with e.g. `図ごとの付録ピン留め・報告書/重み許諾条件の版・詳細ピン留め（本文はKimi報告書の非商用・改変不可と重み許諾の区別を明記）…は未確認`.
2. `SP.json:124` EFF-O10 says vLLM recipe/Dynamo dev are `対象時点限定の隔離資料`; active rationale says **current-only** (post-as-of) quarantined documents, not target-time-limited authority. Change to `current-only（as-of対象時点外）の隔離資料` or equivalent.
3. Optional clarity: `SP.json:74` EFF-O14 should mark `サービング文書の現行版への言及` as upstream/current-only evidence mention (reader prose only states effort-control binding is out of scope), e.g. `上流の受理記録では…現行版文書への言及に留まり独立確認がなく、本文では…対象外`.

Subject to these wording fixes, SP limited coverage is truthful; structural coverage, active authority, 13 LIMITATION rows and O13–O15 disclosures are sound.
