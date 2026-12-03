#!/usr/bin/env python3
"""Read-only _load_reviews parser precheck on actual r2 files (§18).

Imports the selected deaa agent module ONLY to call _load_reviews (parser).
No build/advance/checkpoint/approve/validate. Records pre/post inventory.
Run with: PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<real-root> cwd=<real-root>.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path.cwd()
FILES = [
    "sources/SP-efficient-llm-2026/orchestration/v2/stage-reviews/stage-validation-scaling-selection-r2.json",
    "sources/2026-W34/orchestration/v2/stage-reviews/stage-validation-scaling-selection-r2.json",
    "sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json",
    "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json",
    "sources/SP-efficient-llm-2026/production-state.json",
    "sources/2026-W34/production-state.json",
    "scripts/survey_agent_control_v2.py",
]


def inv() -> dict:
    out = {}
    for rel in FILES:
        raw = (REPO / rel).read_bytes()
        out[rel] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    return out


def main() -> int:
    pre = inv()
    import scripts.survey_agent_control_v2 as agent

    loaded_file = getattr(agent, "__file__", "<unknown>")
    print(f"loaded_module_file={loaded_file}")
    assert "stage-validation-scaling-real-20261125T120751Z" in str(loaded_file), loaded_file
    summary = {}
    for rel in FILES[:2]:
        rows = agent._load_reviews(REPO, Path(rel))
        info = []
        for r in rows:
            res = r.get("result")
            info.append({
                "check_id": r.get("check_id"),
                "kind": r.get("kind"),
                "status": r.get("status"),
                "executor": r.get("executor"),
                "evidence_type": type(r.get("evidence")).__name__,
                "evidence_len": len(r.get("evidence", "")),
                "result_ref": res,
            })
        summary[rel] = info
        print(f"--- {rel}: {len(rows)} rows")
        for i in info:
            print(json.dumps(i, sort_keys=True))
    post = inv()
    assert pre == post, "parser precheck mutated inputs (refuse)"
    print("pre_post_inventory_identical=true")
    print(json.dumps({"module": str(loaded_file), "rows": summary, "inventory": post}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
