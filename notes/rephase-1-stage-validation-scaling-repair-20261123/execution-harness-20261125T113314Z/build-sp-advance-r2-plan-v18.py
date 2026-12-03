#!/usr/bin/env python3
"""Build SP advance-r2 plan (auth FALSE preparation) per §18. Stdlib only.

Reads reviewed r1 SP plan (73a3b4a6...), verifies source SHA, then:
  preserved 34 (kept unchanged, incl. both r1 reviews) + 2 NEW r2 review files = 36
  (actual bytes hashed from disk, never human-retyped)
  mutable SP State same, absent 6 same, argv --reviews -> r2 path,
  new op/step IDs (SP-ADVANCE-R2 / SP-stage-scaling-selection-advance-r2).
Saves r1->r2 review DATA diff alongside.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work")
R1_PLAN = HERE / "exec-plans" / "advance-plans" / "SP-ADVANCE-20261127T143000Z.json"
R1_SHA = "73a3b4a631bef8c8993ea7645261076e2d7c739d93a9ad5546e253517d78dbea"
V5_SHA = "85545194c725ba100e735adb56590131ca147246b823f8df20c20ef02a37da0f"

R2_RELS = [
    "sources/SP-efficient-llm-2026/orchestration/v2/stage-reviews/stage-validation-scaling-selection-r2.json",
    "sources/2026-W34/orchestration/v2/stage-reviews/stage-validation-scaling-selection-r2.json",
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
    raw = R1_PLAN.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "73a3b4a631bef8c8993ea7645261076e2d7c739d93a9ad5546e253517d78dbea", "r1 plan sha mismatch"
    plan = json.loads(raw.decode())
    assert plan["authorized_for_real_execution"] is False
    assert plan["harness_sha256"] == V5_SHA, plan["harness_sha256"]
    preserved = list(plan["material_expected"]["preserved_exact"])
    assert len(preserved) == 34, len(preserved)
    # Actual r2 hashes from disk (never retyped).
    for rel in R2_RELS:
        n, h = sha256_file(REPO / rel)
        preserved.append({"abs_path": str(REPO / rel), "expected_sha256": h, "byte_count": n})
        print(f"r2 pin {rel} {n}B {h}")
    assert len(preserved) == 36, len(preserved)
    # Verify every preserved pin actual now (STOP on mismatch).
    for e in preserved:
        n3, h3 = sha256_file(Path(e["abs_path"]))
        assert h3 == e["expected_sha256"] and n3 == e["byte_count"], f"mismatch {e['abs_path']}"
    # r1->r2 DATA diff (review files only).
    diff_dir = HERE / "exec-plans" / "advance-plans"
    for issue in ["SP-efficient-llm-2026", "2026-W34"]:
        r1 = (REPO / "sources" / issue / "orchestration" / "v2" / "stage-reviews" / "stage-validation-scaling-selection-r1.json").read_text().splitlines()
        r2 = (REPO / "sources" / issue / "orchestration" / "v2" / "stage-reviews" / "stage-validation-scaling-selection-r2.json").read_text().splitlines()
        diff = list(difflib.unified_diff(r1, r2, fromfile=f"{issue}/r1", tofile=f"{issue}/r2", lineterm=""))
        tag = "SP" if issue.startswith("SP") else "W34"
        (diff_dir / f"r1-to-r2-diff-{tag}-20261130T000000Z.txt").write_text("\n".join(diff) + "\n", encoding="utf-8")
        print(f"diff {tag}: {len(diff)} lines")
    # New plan: only bindings/argv/identity change.
    plan2 = json.loads(json.dumps(plan))
    plan2["plan_id"] = "SP-ADVANCE-R2-20261130T000000Z"
    plan2["material_expected"]["preserved_exact"] = sorted(preserved, key=lambda e: e["abs_path"])
    step = plan2["steps"][0]
    step["step_id"] = "SP-ADVANCE-R2"
    step["op_id"] = "SP-stage-scaling-selection-advance-r2"
    argv = list(step["argv"])
    ri = argv.index("--reviews")
    old_rev = argv[ri + 1]
    assert old_rev.endswith("stage-validation-scaling-selection-r1.json"), old_rev
    argv[ri + 1] = old_rev.replace("stage-validation-scaling-selection-r1.json", "stage-validation-scaling-selection-r2.json")
    step["argv"] = argv
    plan2["notes"] = "Preparation ONLY (auth FALSE, no execute). r2 DATA correction per §18; r1 reviews kept as immutable pins (36 total). EXECUTE copy requires separate root dispatch."
    out = (json.dumps(plan2, indent=2, sort_keys=True) + "\n").encode()
    dst = HERE / "exec-plans" / "advance-plans" / "SP-ADVANCE-R2-20261130T000000Z.json"
    fd = os.open(str(dst), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    with os.fdopen(fd, "wb") as f:
        f.write(out)
    print(f"wrote {dst.name} {len(out)}B sha={hashlib.sha256(out).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
