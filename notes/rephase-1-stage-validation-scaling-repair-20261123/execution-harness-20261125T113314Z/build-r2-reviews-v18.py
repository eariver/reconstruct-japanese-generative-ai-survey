#!/usr/bin/env python3
"""Build r2 review-input files (SP+W34) per §18. Stdlib only, no project import, no child.

Reads actual r1 + report bytes (recomputes hashes, no human retype), writes
NEW r2 files exclusive (O_EXCL). Row0 evidence becomes truthful TEXT; row1
reuses genuine R2 text with only missing-hyphen filename prose fixed.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

REPO = Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work")

ISSUES = ["SP-efficient-llm-2026", "2026-W34"]

# Prose-only filename fixes (hashes/bytes verified unchanged against actual files).
FIXES = [
    ("spsubstantive-review-r2.md", "sp-substantive-review-r2.md"),
    ("spsubstantive-review-r2-machine.json", "sp-substantive-review-r2-machine.json"),
    ("sparchitecture-dossier-ja-r2.md", "sp-architecture-dossier-ja-r2.md"),
    ("w34substantive-review-r2.md", "w34-substantive-review-r2.md"),
    ("w34substantive-review-r2-machine.json", "w34-substantive-review-r2-machine.json"),
    ("w34architecture-dossier-ja-r2.md", "w34-architecture-dossier-ja-r2.md"),
]


def sha256_file(p: Path) -> tuple[int, str]:
    h = hashlib.sha256()
    n = 0
    with open(p, "rb") as f:
        while True:
            c = f.read(65536)
            if not c:
                break
            h.update(c)
            n += len(c)
    return (n, h.hexdigest())


def main() -> int:
    for issue in ISSUES:
        r1_path = REPO / "sources" / issue / "orchestration" / "v2" / "stage-reviews" / "stage-validation-scaling-selection-r1.json"
        r2_path = REPO / "sources" / issue / "orchestration" / "v2" / "stage-reviews" / "stage-validation-scaling-selection-r2.json"
        r1_raw = r1_path.read_bytes()
        r1 = json.loads(r1_raw.decode())
        rows = r1["reviews"]
        assert len(rows) == 2, rows
        det, ag = rows
        assert det["kind"] == "DETERMINISTIC" and ag["kind"] == "AGENT_EDITORIAL"
        assert isinstance(det["evidence"], dict), "r1 row0 must be object (the §18 defect)"
        assert isinstance(ag["evidence"], str)
        assert "result_path" not in ag
        assert "status" not in det and "status" not in ag
        rel_report = det["result_path"]
        rep_path = REPO / rel_report
        rep_raw = rep_path.read_bytes()
        rep = json.loads(rep_raw.decode())
        rep_n, rep_h = len(rep_raw), hashlib.sha256(rep_raw).hexdigest()
        assert rep["issue_id"] == issue
        assert rep["from_state"] == "EVIDENCE_REVIEWED" and rep["to_state"] == "SELECTION_COMPLETE"
        impl = rep["implementation_commit_sha"]
        assert impl == "deaa75b0e10189334eb30583b5fcc3878ff3b701", impl
        arts = " ".join(f"{a['name']} {a['path']} {a['sha256']}" for a in rep["artifacts"])
        ev_text = (
            "Selection scaling normal CORE report (existing bytes, not rewritten): "
            f"path {rel_report} sha256 {rep_h} bytes {rep_n} "
            f"from {rep['from_state']} to {rep['to_state']} implementation {impl} "
            f"recorded {rep['recorded_at']} "
            f"production-state {rep['production_state']['path']} {rep['production_state']['sha256']} "
            f"production-profile {rep['production_profile']['path']} {rep['production_profile']['sha256']} "
            f"{arts}"
        )
        row0 = {
            "check_id": det["check_id"],
            "kind": "DETERMINISTIC",
            "executor": det["executor"],
            "evidence": ev_text,
            "result_path": rel_report,
        }
        ev1 = ag["evidence"]
        for bad, good in FIXES:
            ev1 = ev1.replace(bad, good)
        assert ev1 != ag["evidence"], "expected at least one prose filename fix"
        # Confirm no other change: re-apply check by removing fixes.
        back = ev1
        for bad, good in FIXES:
            back = back.replace(good, bad)
        assert back == ag["evidence"], "r2 row1 must differ ONLY by filename hyphen fixes"
        row1 = {
            "check_id": ag["check_id"],
            "kind": ag["kind"],
            "executor": ag["executor"],
            "evidence": ev1,
        }
        doc = {"reviews": [row0, row1]}
        out = (json.dumps(doc, indent=2, sort_keys=True) + "\n").encode()
        fd = os.open(str(r2_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        with os.fdopen(fd, "wb") as f:
            f.write(out)
        print(f"wrote {r2_path.relative_to(REPO)} {len(out)}B sha={hashlib.sha256(out).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
