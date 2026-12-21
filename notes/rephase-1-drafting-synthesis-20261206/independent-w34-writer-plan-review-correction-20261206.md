# Correction — W34 writer-plan review plan-hash typo (operation binding only)

Original snapshot preserved before correction:
`notes/rephase-1-drafting-synthesis-20261206/independent-w34-writer-plan-review-orig-20261206T060000Z/`
(`independent-w34-writer-plan-review.md` + `-machine.json`, original typo bytes preserved).

Finding: independent review MD+machine pinned plan SHA as 63-char typo
`3b8f67e20d7e166a18540e0c98608ce373049a90754379fa85c9304a9dd8824` (len 63, missing one `3` near `75433`), vs authoritative 64-char:
`3b8f67e20d7e166a18540e0c98608ce373049a907543379fa85c9304a9dd8824` (len 64, 10694B).

Authoritative source (mechanical, not manual copy, operator prose not relied on):
- plan path `notes/rephase-1-drafting-synthesis-20261206/drafting-exec-W34-v1/plan-W34-draft.json`, 10694B, SHA `3b8f67e20d7e166a18540e0c98608ce373049a907543379fa85c9304a9dd8824`
- preparation `drafting-exec-W34-v1/machine-W34-draft.json` plan pin matches actual (64)
- DATA raw `drafting-exec-W34-v1/data-preflight-W34-draft-01/plan-sha256.txt` matches actual (64)
- actual `sha256sum` + `wc -c` recomputed; `/tmp/opencode/w34-plan-pins-20261206.json` automatic.

Correction applied mechanically via `/tmp/opencode/fix-w34-plan-pin-20261206.py`
(read actual file, assert prep/dpre match, replace old→actual in both review files).
No manual hash transcription for the fix.

Disclosure: prior review claim `Full hashes mechanical, no manual typo` was an
overclaim. The 63-char plan pin was a hand-transcription error in independent
review output only. Source plan bytes unchanged (10694B), R2 input unchanged
(40708B `41c1dd94673b87c8fa29d4e890525ab53fac5abd459bafe59993798e1e148281`),
actual writer still 0 (real raw `raw-drafting-W34` absent, 13 outputs absent).

All pinned file SHA+size rechecked actual across current review machine (see
correction machine + `w34-plan-pins-20261206.json`): plan/parent/helper/guard/
packet_r2 all 64-char, bytes+SHA match. Exact raw basename `raw-drafting-W34`
matches plan `real_raw_root`; DATA raw `data-preflight-W34-draft-01` distinct.
No optional/default keys in plan; no source-baseline refresh (manifest
`2d3407887f08090b9fee230c95624631fc0d0cc4de0624df3c617559e0fbad96`/188236 unchanged).

Scope GO unchanged: source unchanged, binding now exact. If mismatch had been
source-side (not review typo), would have STOPped root before reapprove; not the
case here. No whole-pipeline rerun/precode cycle authorized — binding correction only.

Tool: `apply_patch` unavailable in this environment; used `bash` mechanical script
+ `read`/`write` only, disclosed. No project writer/import/validator/test/Git
write/network/subagent/reconstructGit. Write-only own review/machine + this
correction evidence + automatic pins.

GO_FOR_EXACT_W34_DRAFT_WRITER remains, with corrected authoritative plan binding.
