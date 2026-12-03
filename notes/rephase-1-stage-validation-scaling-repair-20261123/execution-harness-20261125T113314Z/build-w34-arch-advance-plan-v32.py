#!/usr/bin/env python3
"""Build W34 Architecture advance plan (auth FALSE) per §32. Stdlib only.

Base: SP arch advance plan 42 preserved (re-verified vs disk, STOP on drift).
Minus W34 State plus SP actual after-State + SP new CP (SHA from root §32,
bytes computed from disk, STOP on mismatch) -> 43. Mutable W34 only.
Absent 3: guards 2 + W34 new SELECTION_COMPLETE.json (SP's present/preserved).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work")
SP_ADV_PLAN = HERE / "exec-plans" / "advance-plans" / "SP-ARCH-ADVANCE-20261201T000000Z.json"
V9_HARNESS = HERE / "operation-harness-v9.py"

EXP = {
    "head": "deaa75b0e10189334eb30583b5fcc3878ff3b701",
    "w34_state_sha": "6b52df06aa31c437e5ec05f8e0fcf8ccc226c1b5c6a612e7ac475c9610a6f4f5",
    "w34_state_bytes": 4538,
    "sp_after_sha": "f8ca30cce4a76de33d730652bcee91d5e0b452fe4ec54fd62fb7b3d8b115336e",
    "sp_cp_sha": "02469e639e310fbe64de2686b0d349fa8d876bc33ff39d2af92c8bfb83e79e66",
    "sp_cp_bytes": 7187,
    "v9_sha": "3f4ea5e02e4883fd8b7151efe5bab79dc65145a9818e1c14812ee23d4ffc1e14",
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
    raw = SP_ADV_PLAN.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "2d7fceb8b062774eee8fd4523c20c9a8459789183789619a153909c82631635d", "SP arch advance plan sha mismatch"
    assert len(raw) == 224831, len(raw)
    base = json.loads(raw.decode())
    assert base["authorized_for_real_execution"] is False
    assert base["source_expected"]["expected_head"] == EXP["head"]
    vh = hashlib.sha256(V9_HARNESS.read_bytes()).hexdigest()
    if vh != EXP["v9_sha"]:
        print(f"STOP v9 sha mismatch: got {vh}", file=sys.stderr)
        return 1
    preserved = list(base["material_expected"]["preserved_exact"])
    assert len(preserved) == 42, len(preserved)
    for e in preserved:
        n3, h3 = sha256_file(Path(e["abs_path"]))
        if h3 != e["expected_sha256"] or n3 != e["byte_count"]:
            print(f"STOP reused pin mismatch {e['abs_path']}: got {h3}/{n3}", file=sys.stderr)
            return 1
    w34_state_abs = str(REPO / "sources/2026-W34/production-state.json")
    mut = [e for e in preserved if e["abs_path"] == w34_state_abs]
    assert len(mut) == 1 and mut[0]["expected_sha256"] == EXP["w34_state_sha"] and mut[0]["byte_count"] == EXP["w34_state_bytes"], mut
    preserved = [e for e in preserved if e["abs_path"] != w34_state_abs]
    for rel, esha, en in [
        ("sources/SP-efficient-llm-2026/production-state.json", EXP["sp_after_sha"], None),
        ("sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/SELECTION_COMPLETE.json", EXP["sp_cp_sha"], EXP["sp_cp_bytes"]),
    ]:
        n2, h2 = sha256_file(REPO / rel)
        if h2 != esha or (en is not None and n2 != en):
            print(f"STOP new pin mismatch {rel}: got {h2}/{n2} want {esha}/{en}", file=sys.stderr)
            return 1
        assert not any(e["abs_path"] == str(REPO / rel) for e in preserved), f"duplicate {rel}"
        preserved.append({"abs_path": str(REPO / rel), "expected_sha256": h2, "byte_count": n2})
        print(f"new pin {rel} {n2}B {h2}")
    assert len(preserved) == 43, len(preserved)
    guards = [
        str(REPO / "sources/SP-efficient-llm-2026/orchestration/v2/acceptance-revision.guard.json"),
        str(REPO / "sources/2026-W34/orchestration/v2/acceptance-revision.guard.json"),
    ]
    new_w34_sel = str(REPO / "sources/2026-W34/orchestration/v2/checkpoints/SELECTION_COMPLETE.json")
    absent = sorted(guards + [new_w34_sel])
    for ap in absent:
        if os.path.lexists(ap):
            print(f"STOP absent target exists pre: {ap}", file=sys.stderr)
            return 1
    if not os.path.isfile(str(REPO / "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/SELECTION_COMPLETE.json")):
        print("STOP SP SELECTION CP must exist (preserved)", file=sys.stderr)
        return 1
    summary = ("Architecture 2026-W34 SELECTION_COMPLETE→ARCHITECTURE_ESTABLISHED: 45 selected, 5 packages, "
               "bounded R2 review, normal validator report 4fdb2b8df6f8c5594bf6e067e6ef8cbf9adaf7036f2e9d3a5ac8c19f8bedee94, "
               "pending Human ARCHITECTURE_REVIEW, not approved")
    plan = {
        "plan_id": "W34-ARCH-ADVANCE-20261202T000000Z",
        "plan_kind": "EXECUTE",
        "issue_id": "2026-W34",
        "authorized_for_real_execution": False,
        "allowed_ops": ["normalArchitectureAdvance"],
        "harness_sha256": vh,
        "source_manifest_sha256": base["source_manifest_sha256"],
        "source_expected": base["source_expected"],
        "material_expected": {
            "preserved_exact": sorted(preserved, key=lambda e: e["abs_path"]),
            "mutable_before_one_State": [{"abs_path": w34_state_abs, "expected_sha256": EXP["w34_state_sha"], "byte_count": EXP["w34_state_bytes"]}],
            "absent_targets": absent,
        },
        "steps": [{
            "step_id": "W34-ARCH-ADVANCE", "op_id": "W34-stage-scaling-architecture-advance-r1", "issue_id": "2026-W34", "stage": "W34",
            "op_kind": "normalArchitectureAdvance",
            "argv": [sys.executable, "-m", "scripts.survey_agent_control_v2", "--repo-root", str(REPO), "advance-stage",
                     "--state", "sources/2026-W34/production-state.json",
                     "--artifact", "issue-architecture=sources/2026-W34/architecture-v2.json",
                     "--artifact", "architecture-review-summary=sources/2026-W34/architecture-review-summary-v2.json",
                     "--artifact", "architecture-review-attention=sources/2026-W34/architecture-review-attention-v2.json",
                     "--reviews", "sources/2026-W34/orchestration/v2/stage-reviews/stage-validation-scaling-architecture-r1.json",
                     "--summary", summary],
            "cwd": str(REPO), "deadline_s": 1200,
            "expected_new_checkpoint": new_w34_sel,
        }],
        "raw_parent": str(HERE / "raw"), "markers_dir": str(HERE / "markers"),
        "preflight_raw_parent": str(HERE / "preflight-raw"), "preflight_markers_dir": str(HERE / "preflight-markers"),
        "notes": "Preparation ONLY (auth FALSE, no execute). Final W34 Architecture advance per §32; v9 exact postcheck; SP after/CP verified from root §32 values + actual disk bytes.",
    }
    out = (json.dumps(plan, indent=2, sort_keys=True) + "\n").encode()
    dst = HERE / "exec-plans" / "advance-plans" / "W34-ARCH-ADVANCE-20261202T000000Z.json"
    fd = os.open(str(dst), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    with os.fdopen(fd, "wb") as f:
        f.write(out)
    print(f"wrote {dst.name} {len(out)}B sha={hashlib.sha256(out).hexdigest()}")
    print(f"preserved=43 mutable=1 absent=3 harness={vh[:12]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
