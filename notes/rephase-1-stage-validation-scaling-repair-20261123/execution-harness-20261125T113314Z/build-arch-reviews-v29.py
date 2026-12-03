#!/usr/bin/env python3
"""Build Architecture r1 review-input files (SP+W34) per §29. Stdlib only.

Row0: deterministic, evidence TEXT from actual arch report bytes (hash checked
vs root full SHA, STOP on mismatch). Row1: AGENT_EDITORIAL reusing the genuine
R2 evidence text verbatim from the parser-accepted selection-r2 file (finding
unchanged; check_id carries the Architecture purpose). No status key, no agent
result_path. Exclusive creation; r1/selection inputs untouched.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

REPO = Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work")

EXP = {
    "SP-efficient-llm-2026": ("e39e89a5b988b7b2b73a32ff4d2940a623682fd64b215a5d4b19b4e922f2543f", 1953),
    "2026-W34": ("4fdb2b8df6f8c5594bf6e067e6ef8cbf9adaf7036f2e9d3a5ac8c19f8bedee94", 1875),
}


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
    for issue in ["SP-efficient-llm-2026", "2026-W34"]:
        sel_r2 = REPO / "sources" / issue / "orchestration" / "v2" / "stage-reviews" / "stage-validation-scaling-selection-r2.json"
        arch_r1 = REPO / "sources" / issue / "orchestration" / "v2" / "stage-reviews" / "stage-validation-scaling-architecture-r1.json"
        if os.path.lexists(str(arch_r1)):
            print(f"STOP target exists (no overwrite): {arch_r1}", file=sys.stderr)
            return 1
        r1_raw = sel_r2.read_bytes()
        r1 = json.loads(r1_raw.decode())
        assert [r["kind"] for r in r1["reviews"]] == ["DETERMINISTIC", "AGENT_EDITORIAL"]
        ag = r1["reviews"][1]
        assert isinstance(ag["evidence"], str) and "result_path" not in ag and "status" not in ag
        rel_report = f"sources/{issue}/orchestration/v2/stage-validation/stage-validation-scaling-architecture-r1.json"
        rep_path = REPO / rel_report
        rep_raw = rep_path.read_bytes()
        rep = json.loads(rep_raw.decode())
        esha, en = EXP[issue]
        if hashlib.sha256(rep_raw).hexdigest() != esha or len(rep_raw) != en:
            print(f"STOP arch report mismatch {issue}: got {hashlib.sha256(rep_raw).hexdigest()}/{len(rep_raw)} want {esha}/{en}", file=sys.stderr)
            return 1
        assert rep["issue_id"] == issue and rep["from_state"] == "SELECTION_COMPLETE" and rep["to_state"] == "ARCHITECTURE_ESTABLISHED"
        arts = " ".join(f"{a['name']} {a['path']} {a['sha256']}" for a in rep["artifacts"])
        ev_text = (
            "Architecture scaling normal CORE report (existing bytes, not rewritten): "
            f"path {rel_report} sha256 {esha} bytes {en} "
            f"from {rep['from_state']} to {rep['to_state']} implementation {rep['implementation_commit_sha']} "
            f"recorded {rep['recorded_at']} "
            f"production-state {rep['production_state']['path']} {rep['production_state']['sha256']} "
            f"production-profile {rep['production_profile']['path']} {rep['production_profile']['sha256']} "
            f"{arts}"
        )
        row0 = {
            "check_id": "CORE_STAGE_CONTRACT",
            "kind": "DETERMINISTIC",
            "executor": f"scripts.survey_stage_validation_v2@{rep['implementation_commit_sha']}",
            "evidence": ev_text,
            "result_path": rel_report,
        }
        row1 = {
            "check_id": f"INDEPENDENT_ARCHITECTURE_REVIEW_{issue}_R2",
            "kind": "AGENT_EDITORIAL",
            "executor": ag["executor"],
            "evidence": ag["evidence"],
        }
        out = (json.dumps({"reviews": [row0, row1]}, indent=2, sort_keys=True) + "\n").encode()
        fd = os.open(str(arch_r1), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        with os.fdopen(fd, "wb") as f:
            f.write(out)
        print(f"wrote {rel_report.replace('stage-validation-scaling-architecture', 'stage-reviews/stage-validation-scaling-architecture')} {len(out)}B sha={hashlib.sha256(out).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
