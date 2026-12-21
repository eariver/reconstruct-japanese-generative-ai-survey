# Initial implementation snapshot — preserved before corrective dispatch

Corrective implementer/tester preservation per astra-repair-resolution §5.

- Author copy: `.rephase-1-editorial-runtime/draft-basis-scaling-implementation-20261213T065500Z/candidate-work` HEAD `004269fbf09510942c0c510ed467c3af1b6651d8` (verified `git rev-parse HEAD`, parent `2454e54e`, tree `0b45d1fd` per source-copy-identity.txt; no source commit).
- Contents: byte-exact copies of initial 4 files (`run_drafting_synthesis_v2_interactive.py` 50641B `575e60…`, `survey_drafting_v2.py` 23103B `3f7282…`, `survey_drafting_v2_base.py` 63810B `70aa56…`, `test_draft_basis_scaling_repair_v2.py` 35873B `0b54d7…`), 3 diffs (`runner.diff` 715 lines, `drafting-v2.diff` 118 lines, `drafting-base.diff` 262 lines), `file-pins.json`, `source-copy-identity.txt`, exact run evidence (`test-raw.json` 10/10 PASS wall 11.32157s UTC 2026-12-13T07:10:51–07:11:03Z `TMPDIR=/tmp/opencode PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_draft_basis_scaling_repair_v2 -v` cwd author candidate-work, `test-cmd/cwd/env/UTC.txt`), and independent `CHANGES_REQUIRED` review + machine.
- Mechanical hashes: `mechanical-hashes.json` (sha256 + bytes, computed via stdlib `hashlib`, no failed raw lost).
- Original runtime dir still present per review §1; no real W34/SP/prefix/source commit at preservation time.
- Tool disclosure: `apply_patch` unavailable in this environment; used `edit`/`write` docs-only fallback + `bash` only for read-only hashing/copying to `/tmp/opencode` or authorized new copy/packet; no py_compile cache cleanup, no subagents/network/install/Production/R4/PDF/approval replay/reconstruct Git/Human commit readback.
