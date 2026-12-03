#!/usr/bin/env python3
"""Build NEW W34 Architecture report plan under v8 (auth FALSE) per §26. Stdlib only.

Base: previous W34 arch plan (37f03cc0.../222975) preserved 39 re-verified vs
disk; ADD SP new arch report e39e89a5.../1953 (full SHA from root, compare
actual exact, STOP on mismatch) -> 40. No mutable key. Absent 5 unchanged
(own W34 fresh + 2 guards + 2 future SELECTION CPs; SP report preserved).
Same step/op IDs (execution marker unclaimed); new plan_id/file. v8 binding.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work")
OLD_PLAN = HERE / "exec-plans" / "advance-plans" / "W34-ARCH-REPORT-20261130T000000Z.json"
V8_HARNESS = HERE / "operation-harness-v8.py"

EXP = {
    "sp_arch_sha": "e39e89a5b988b7b2b73a32ff4d2940a623682fd64b215a5d4b19b4e922f2543f",
    "sp_arch_bytes": 1953,
    "v8_sha": "a5ce38ae1348940b3d5890b87c643aab28c88518c20c19709e53673c4f76f61e",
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
    raw = OLD_PLAN.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "37f03cc09a92f5ef34608260c08beee2ac58236db70483062cb8595126a3aa3f", "old W34 plan sha mismatch"
    assert len(raw) == 222975, len(raw)
    base = json.loads(raw.decode())
    assert base["authorized_for_real_execution"] is False
    assert "mutable_before_one_State" not in base["material_expected"], "report mode must have no mutable key"
    vh = hashlib.sha256(V8_HARNESS.read_bytes()).hexdigest()
    if vh != EXP["v8_sha"]:
        print(f"STOP v8 sha mismatch: got {vh} want {EXP['v8_sha']}", file=sys.stderr)
        return 1
    preserved = list(base["material_expected"]["preserved_exact"])
    assert len(preserved) == 39, len(preserved)
    for e in preserved:
        n3, h3 = sha256_file(Path(e["abs_path"]))
        if h3 != e["expected_sha256"] or n3 != e["byte_count"]:
            print(f"STOP reused pin mismatch {e['abs_path']}: got {h3}/{n3}", file=sys.stderr)
            return 1
    # ADD SP new arch report: hash actual, compare to root full SHA exact.
    rel = "sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-architecture-r1.json"
    n2, h2 = sha256_file(REPO / rel)
    if h2 != EXP["sp_arch_sha"] or n2 != EXP["sp_arch_bytes"]:
        print(f"STOP SP arch report mismatch: got {h2}/{n2} want {EXP['sp_arch_sha']}/{EXP['sp_arch_bytes']}", file=sys.stderr)
        return 1
    assert not any(e["abs_path"] == str(REPO / rel) for e in preserved)
    preserved.append({"abs_path": str(REPO / rel), "expected_sha256": h2, "byte_count": n2})
    assert len(preserved) == 40, len(preserved)
    # Absent 5 must be byte-identical to old plan (own fresh + guards + future SELECTION).
    old_absent = list(base["material_expected"]["absent_targets"])
    assert len(old_absent) == 5, old_absent
    assert not any("SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-architecture-r1.json" in a for a in old_absent), "SP report must not be required absent"
    for ap in old_absent:
        if os.path.lexists(ap):
            print(f"STOP absent target exists pre: {ap}", file=sys.stderr)
            return 1
    plan = dict(base)
    plan["plan_id"] = "W34-ARCH-REPORT-20261201T000000Z"
    plan["harness_sha256"] = vh
    plan["material_expected"] = {"preserved_exact": sorted(preserved, key=lambda e: e["abs_path"]),
                                 "absent_targets": sorted(old_absent)}
    plan["notes"] = "NEW W34 Architecture report plan per §26 (v8 observer; SP report e39e89a5 now 40th preserved input). Auth FALSE preparation only; same step/op IDs (execution marker unclaimed)."
    out = (json.dumps(plan, indent=2, sort_keys=True) + "\n").encode()
    dst = HERE / "exec-plans" / "advance-plans" / "W34-ARCH-REPORT-20261201T000000Z.json"
    fd = os.open(str(dst), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    with os.fdopen(fd, "wb") as f:
        f.write(out)
    print(f"wrote {dst.name} {len(out)}B sha={hashlib.sha256(out).hexdigest()}")
    print(f"preserved=40 mutable=none absent=5 harness={vh[:12]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
