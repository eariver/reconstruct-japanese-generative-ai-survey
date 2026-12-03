#!/usr/bin/env python3
"""Build SP Architecture advance plan (auth FALSE) per §29/§30. Stdlib only.

Base: SP ARCH report plan 39 preserved (re-verified vs disk, STOP on drift).
Add SP+W34 arch reports + SP+W34 arch reviews (hashes computed from disk and
compared to root full SHAs) -> 43; remove mutable SP State -> 42 preserved.
No mutable key besides the one State; absent 4; exact agent CLI.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work")
SP_ARCH_PLAN = HERE / "exec-plans" / "advance-plans" / "SP-ARCH-REPORT-20261130T000000Z.json"
V9_HARNESS = HERE / "operation-harness-v9.py"

EXP = {
    "head": "deaa75b0e10189334eb30583b5fcc3878ff3b701",
    "sp_state_sha": "db0eb0f1992bf3559ff7b626f8ea3e918679e54e449687abf14ea6956d24f2aa",
    "sp_state_bytes": 4655,
    "sp_arch_sha": "e39e89a5b988b7b2b73a32ff4d2940a623682fd64b215a5d4b19b4e922f2543f",
    "sp_arch_bytes": 1953,
    "w34_arch_sha": "4fdb2b8df6f8c5594bf6e067e6ef8cbf9adaf7036f2e9d3a5ac8c19f8bedee94",
    "w34_arch_bytes": 1875,
    "sp_archrev_sha": "f1e910c15c2f0bbd46272f9daff2583dbe86b5fb93c041ec7e841e6145e5c289",
    "sp_archrev_bytes": 5035,
    "w34_archrev_sha": "937c7610fe97df0c0b7fbbd7c6de2ab1d02623d9289accf11188a4d3818e7a79",
    "w34_archrev_bytes": 4474,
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
    raw = SP_ARCH_PLAN.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "d566b9a9a740910d4bfc127248fbdd0347e7bc7a568093f80bb07b0494498ae6", "SP arch plan sha mismatch"
    base = json.loads(raw.decode())
    assert base["authorized_for_real_execution"] is False
    assert base["source_expected"]["expected_head"] == EXP["head"]
    assert "mutable_before_one_State" not in base["material_expected"]
    vh = hashlib.sha256(V9_HARNESS.read_bytes()).hexdigest()
    if vh != EXP["v9_sha"]:
        print(f"STOP v9 sha mismatch: got {vh}", file=sys.stderr)
        return 1
    preserved = list(base["material_expected"]["preserved_exact"])
    assert len(preserved) == 39, len(preserved)
    for e in preserved:
        n3, h3 = sha256_file(Path(e["abs_path"]))
        if h3 != e["expected_sha256"] or n3 != e["byte_count"]:
            print(f"STOP reused pin mismatch {e['abs_path']}: got {h3}/{n3}", file=sys.stderr)
            return 1
    for rel, esha, en in [
        ("sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-architecture-r1.json", EXP["sp_arch_sha"], EXP["sp_arch_bytes"]),
        ("sources/2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-architecture-r1.json", EXP["w34_arch_sha"], EXP["w34_arch_bytes"]),
        ("sources/SP-efficient-llm-2026/orchestration/v2/stage-reviews/stage-validation-scaling-architecture-r1.json", EXP["sp_archrev_sha"], EXP["sp_archrev_bytes"]),
        ("sources/2026-W34/orchestration/v2/stage-reviews/stage-validation-scaling-architecture-r1.json", EXP["w34_archrev_sha"], EXP["w34_archrev_bytes"]),
    ]:
        n2, h2 = sha256_file(REPO / rel)
        if h2 != esha or n2 != en:
            print(f"STOP new pin mismatch {rel}: got {h2}/{n2} want {esha}/{en}", file=sys.stderr)
            return 1
        assert not any(e["abs_path"] == str(REPO / rel) for e in preserved), f"duplicate {rel}"
        preserved.append({"abs_path": str(REPO / rel), "expected_sha256": h2, "byte_count": n2})
    assert len(preserved) == 43, len(preserved)
    sp_state_abs = str(REPO / "sources/SP-efficient-llm-2026/production-state.json")
    mut = [e for e in preserved if e["abs_path"] == sp_state_abs]
    assert len(mut) == 1 and mut[0]["expected_sha256"] == EXP["sp_state_sha"] and mut[0]["byte_count"] == EXP["sp_state_bytes"], mut
    preserved = [e for e in preserved if e["abs_path"] != sp_state_abs]
    assert len(preserved) == 42, len(preserved)
    guards = [
        str(REPO / "sources/SP-efficient-llm-2026/orchestration/v2/acceptance-revision.guard.json"),
        str(REPO / "sources/2026-W34/orchestration/v2/acceptance-revision.guard.json"),
    ]
    new_sp_sel = str(REPO / "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/SELECTION_COMPLETE.json")
    fut_w34_sel = str(REPO / "sources/2026-W34/orchestration/v2/checkpoints/SELECTION_COMPLETE.json")
    absent = sorted(guards + [new_sp_sel, fut_w34_sel])
    assert not any("architecture-r1.json" in a for a in absent)
    for ap in absent:
        if os.path.lexists(ap):
            print(f"STOP absent target exists pre: {ap}", file=sys.stderr)
            return 1
    for rel in [
        "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json",
        "sources/2026-W34/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json",
    ]:
        if not os.path.isfile(str(REPO / rel)):
            print(f"STOP Selection EVIDENCE CP must exist (preserved): {rel}", file=sys.stderr)
            return 1
    summary = ("Architecture SP-efficient-llm-2026 SELECTION_COMPLETE→ARCHITECTURE_ESTABLISHED: 130 selected, 9 packages, "
               "bounded R2 review, normal CORE report e39e89a5b988b7b2b73a32ff4d2940a623682fd64b215a5d4b19b4e922f2543f, "
               "pending Human ARCHITECTURE_REVIEW, not approved")
    plan = {
        "plan_id": "SP-ARCH-ADVANCE-20261201T000000Z",
        "plan_kind": "EXECUTE",
        "issue_id": "SP-efficient-llm-2026",
        "authorized_for_real_execution": False,
        "allowed_ops": ["normalArchitectureAdvance"],
        "harness_sha256": vh,
        "source_manifest_sha256": base["source_manifest_sha256"],
        "source_expected": base["source_expected"],
        "material_expected": {
            "preserved_exact": sorted(preserved, key=lambda e: e["abs_path"]),
            "mutable_before_one_State": [{"abs_path": sp_state_abs, "expected_sha256": EXP["sp_state_sha"], "byte_count": EXP["sp_state_bytes"]}],
            "absent_targets": absent,
        },
        "steps": [{
            "step_id": "SP-ARCH-ADVANCE", "op_id": "SP-stage-scaling-architecture-advance-r1", "issue_id": "SP-efficient-llm-2026", "stage": "SP",
            "op_kind": "normalArchitectureAdvance",
            "argv": [sys.executable, "-m", "scripts.survey_agent_control_v2", "--repo-root", str(REPO), "advance-stage",
                     "--state", "sources/SP-efficient-llm-2026/production-state.json",
                     "--artifact", "issue-architecture=sources/SP-efficient-llm-2026/architecture-v2.json",
                     "--artifact", "architecture-review-summary=sources/SP-efficient-llm-2026/architecture-review-summary-v2.json",
                     "--artifact", "architecture-review-attention=sources/SP-efficient-llm-2026/architecture-review-attention-v2.json",
                     "--reviews", "sources/SP-efficient-llm-2026/orchestration/v2/stage-reviews/stage-validation-scaling-architecture-r1.json",
                     "--summary", summary],
            "cwd": str(REPO), "deadline_s": 1200,
            "expected_new_checkpoint": new_sp_sel,
        }],
        "raw_parent": str(HERE / "raw"), "markers_dir": str(HERE / "markers"),
        "preflight_raw_parent": str(HERE / "preflight-raw"), "preflight_markers_dir": str(HERE / "preflight-markers"),
        "notes": "Preparation ONLY (auth FALSE, no execute). SP Architecture advance per §29/§30, v9 exact postcheck; W34 future plan pending SP after (not fabricated).",
    }
    out = (json.dumps(plan, indent=2, sort_keys=True) + "\n").encode()
    dst = HERE / "exec-plans" / "advance-plans" / "SP-ARCH-ADVANCE-20261201T000000Z.json"
    fd = os.open(str(dst), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    with os.fdopen(fd, "wb") as f:
        f.write(out)
    print(f"wrote {dst.name} {len(out)}B sha={hashlib.sha256(out).hexdigest()}")
    print(f"preserved=42 mutable=1 absent=4 harness={vh[:12]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
