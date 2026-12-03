#!/usr/bin/env python3
"""Build SP+W34 Architecture validation report-only plans (auth FALSE) per §23/§24. Stdlib only.

Derives from W34 advance plan preserved 37 (re-verified vs disk, STOP on drift):
  + W34 current State + W34 new Selection CP -> 39 immutable, NO mutable key.
Absent 5 each: own fresh arch report + 2 guards + 2 future SELECTION CPs
(Selection EVIDENCE CPs exist -> preserved). Exact validator CLI, 3 artifacts.
All hashes computed from disk; §23 values only sanity-checked, never retyped.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work")
W34_PLAN = HERE / "exec-plans" / "advance-plans" / "W34-ADVANCE-20261130T000000Z.json"
V7_HARNESS = HERE / "operation-harness-v7.py"

EXP = {
    "head": "deaa75b0e10189334eb30583b5fcc3878ff3b701",
    "sp_state_sha": "db0eb0f1992bf3559ff7b626f8ea3e918679e54e449687abf14ea6956d24f2aa",
    "sp_state_bytes": 4655,
    "sp_cp_sha": "636e2c6c10e400fa4d26895c66b02bcefa174d91b24dc85ad7c898e73cf178c5",
    "sp_cp_bytes": 6680,
    "w34_state_sha": "6b52df06aa31c437e5ec05f8e0fcf8ccc226c1b5c6a612e7ac475c9610a6f4f5",
    "w34_state_bytes": 4538,
    "w34_cp_sha": "5d7fb813344a60697c01d751e40f30ba170a784412d813f139c62a9b849bf143",
    "w34_cp_bytes": 6075,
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
    raw = W34_PLAN.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "4ef425170ee506b1e5b3974026aa09743874a1c34cf699a12cdc71117e6a7311", "W34 plan sha mismatch"
    base = json.loads(raw.decode())
    assert base["authorized_for_real_execution"] is False
    assert base["source_expected"]["expected_head"] == EXP["head"]
    vh = hashlib.sha256(V7_HARNESS.read_bytes()).hexdigest()
    assert vh == "f8717902750da692077ea7fcc64d796c7d13caef7a007b46f52309e9c6dfebe3", vh
    preserved = list(base["material_expected"]["preserved_exact"])
    assert len(preserved) == 37, len(preserved)
    # Re-verify all 37 vs disk (STOP on any drift; no relax/reseal).
    for e in preserved:
        n3, h3 = sha256_file(Path(e["abs_path"]))
        if h3 != e["expected_sha256"] or n3 != e["byte_count"]:
            print(f"STOP reused pin mismatch {e['abs_path']}: got {h3}/{n3}", file=sys.stderr)
            return 1
    # Add W34 current State + W34 new Selection CP (computed; sanity vs §23).
    for rel, esha, en in [
        ("sources/2026-W34/production-state.json", EXP["w34_state_sha"], EXP["w34_state_bytes"]),
        ("sources/2026-W34/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json", EXP["w34_cp_sha"], EXP["w34_cp_bytes"]),
    ]:
        n2, h2 = sha256_file(REPO / rel)
        if h2 != esha or n2 != en:
            print(f"STOP new pin mismatch {rel}: got {h2}/{n2} want {esha}/{en}", file=sys.stderr)
            return 1
        assert not any(e["abs_path"] == str(REPO / rel) for e in preserved), f"duplicate {rel}"
        preserved.append({"abs_path": str(REPO / rel), "expected_sha256": h2, "byte_count": n2})
    # SP after-State + SP CP must already be present (from W34 plan derivation).
    for rel, esha, en in [
        ("sources/SP-efficient-llm-2026/production-state.json", EXP["sp_state_sha"], EXP["sp_state_bytes"]),
        ("sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json", EXP["sp_cp_sha"], EXP["sp_cp_bytes"]),
    ]:
        hit = [e for e in preserved if e["abs_path"] == str(REPO / rel)]
        assert len(hit) == 1 and hit[0]["expected_sha256"] == esha and hit[0]["byte_count"] == en, rel
    assert len(preserved) == 39, len(preserved)
    preserved = sorted(preserved, key=lambda e: e["abs_path"])
    guards = [
        str(REPO / "sources/SP-efficient-llm-2026/orchestration/v2/acceptance-revision.guard.json"),
        str(REPO / "sources/2026-W34/orchestration/v2/acceptance-revision.guard.json"),
    ]
    fut_spsel = str(REPO / "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/SELECTION_COMPLETE.json")
    fut_w34sel = str(REPO / "sources/2026-W34/orchestration/v2/checkpoints/SELECTION_COMPLETE.json")
    arch_sp = str(REPO / "sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-architecture-r1.json")
    arch_w34 = str(REPO / "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-architecture-r1.json")
    for ap in guards + [fut_spsel, fut_w34sel, arch_sp, arch_w34]:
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
    common = {
        "plan_kind": "EXECUTE", "authorized_for_real_execution": False,
        "allowed_ops": ["normalArchitectureReport"], "harness_sha256": vh,
        "source_manifest_sha256": base["source_manifest_sha256"],
        "source_expected": base["source_expected"],
        "material_expected": {"preserved_exact": preserved},
        "raw_parent": str(HERE / "raw"), "markers_dir": str(HERE / "markers"),
        "preflight_raw_parent": str(HERE / "preflight-raw"),
        "preflight_markers_dir": str(HERE / "preflight-markers"),
    }
    # Per-issue summaries (meaningful; SP references its own tokens).
    summaries = {
        "SP-efficient-llm-2026": ("Selection SP-efficient-llm-2026 SELECTION_COMPLETE→ARCHITECTURE: 130 selected, 9 packages, "
            "bounded R2 review, normal validator report CORE 09f843b53e04e1c6eb9a0ed7ac7c4a09f932bddd1bf46988c67cc187c4d65edf"),
        "2026-W34": ("Selection 2026-W34 SELECTION_COMPLETE→ARCHITECTURE: 45 selected, 5 packages, "
            "bounded R2 review, normal validator report CORE 63397a98bdf1febaab471bef1212c109e606778ed9b91a577b4b06d171649da3"),
    }
    out_ids = ["SP-ARCH-REPORT-20261130T000000Z", "W34-ARCH-REPORT-20261130T000000Z"]
    issues = ["SP-efficient-llm-2026", "2026-W34"]
    steps = ["SP-ARCH-REPORT", "W34-ARCH-REPORT"]
    ops = ["SP-stage-scaling-architecture-validation-r1", "W34-stage-scaling-architecture-validation-r1"]
    archs = [arch_sp, arch_w34]
    for tag, issue, pid, sid, op, arch in zip(("SP", "W34"), issues, out_ids, steps, ops, archs):
        others_arch = arch_w34 if issue.startswith("SP") else arch_sp
        absent = sorted(guards + [fut_spsel, fut_w34sel, arch])
        assert others_arch not in absent, "other edition report must not be required absent"
        plan = dict(common)
        plan["plan_id"] = pid
        plan["issue_id"] = issue
        mat = {"preserved_exact": preserved, "absent_targets": absent}
        plan["material_expected"] = mat
        plan["steps"] = [{
            "step_id": sid, "op_id": op, "issue_id": issue, "stage": tag,
            "op_kind": "normalArchitectureReport",
            "argv": [sys.executable, "-m", "scripts.survey_stage_validation_v2", "--repo-root", str(REPO),
                     "--state", f"sources/{issue}/production-state.json",
                     "--artifact", f"issue-architecture=sources/{issue}/architecture-v2.json",
                     "--artifact", f"architecture-review-summary=sources/{issue}/architecture-review-summary-v2.json",
                     "--artifact", f"architecture-review-attention=sources/{issue}/architecture-review-attention-v2.json",
                     "--output", f"sources/{issue}/orchestration/v2/stage-validation/stage-validation-scaling-architecture-r1.json"],
            "cwd": str(REPO), "deadline_s": 1200,
            "expected_report": arch,
        }]
        plan["notes"] = "Preparation ONLY (auth FALSE, no execute). Architecture validation report-only per §23/§24; no mutable State; no guessed after hashes."
        out = (json.dumps(plan, indent=2, sort_keys=True) + "\n").encode()
        dst = HERE / "exec-plans" / "advance-plans" / (pid + ".json")
        fd = os.open(str(dst), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        with os.fdopen(fd, "wb") as f:
            f.write(out)
        print(f"wrote {dst.name} {len(out)}B sha={hashlib.sha256(out).hexdigest()}")
    print(f"preserved=39 mutable=none absent=5 each harness={vh[:12]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
