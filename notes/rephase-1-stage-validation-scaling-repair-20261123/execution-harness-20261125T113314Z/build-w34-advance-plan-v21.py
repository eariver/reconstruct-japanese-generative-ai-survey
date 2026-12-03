#!/usr/bin/env python3
"""Build W34 advance plan (auth FALSE preparation) per §21. Stdlib only.

Derives from SP r2 plan preserved 36 (verified vs disk, STOP on mismatch):
  minus W34 mutable State -> 35, plus ACTUAL SP after-State + SP new CP -> 37.
Mutable W34 State one; absent 5 (guards 2 + W34 EVIDENCE + both SELECTION CPs;
SP EVIDENCE now exists -> preserved, not absent). No source rebaseline, no
guessed after hashes, no review writes. All hashes computed from disk.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work")
SP_R2_PLAN = HERE / "exec-plans" / "advance-plans" / "SP-ADVANCE-R2-20261130T000000Z.json"
V6_HARNESS = HERE / "operation-harness-v6.py"

EXP = {
    "head": "deaa75b0e10189334eb30583b5fcc3878ff3b701",
    "w34_state_sha": "a8586351b096fda65793dfc20604fae9404f9e9ea06e164c3b9f9c72b576e47d",
    "w34_state_bytes": 4162,
    "sp_after_sha": "db0eb0f1992bf3559ff7b626f8ea3e918679e54e449687abf14ea6956d24f2aa",
    "sp_after_bytes": 4655,
    "sp_cp_sha": "636e2c6c10e400fa4d26895c66b02bcefa174d91b24dc85ad7c898e73cf178c5",
    "sp_cp_bytes": 6680,
    "w34_report_sha": "63397a98bdf1febaab471bef1212c109e606778ed9b91a577b4b06d171649da3",
    "w34_report_bytes": 1639,
    "w34_r2_sha": "5ae5a1777434c64bcede6fcd24d7bbb1eabb65a4b123752cd7e572e1ecfb0357",
    "w34_r2_bytes": 4291,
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
    raw = SP_R2_PLAN.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "67363dda53f59b27c613356824ad4372c6413be278d90a10f026a1fea7e6a587", "SP r2 plan sha mismatch"
    base = json.loads(raw.decode())
    assert base["authorized_for_real_execution"] is False
    assert base["source_expected"]["expected_head"] == EXP["head"]
    preserved = list(base["material_expected"]["preserved_exact"])
    assert len(preserved) == 36, len(preserved)
    w34_state_abs = str(REPO / "sources/2026-W34/production-state.json")
    mut = [e for e in preserved if e["abs_path"] == w34_state_abs]
    assert len(mut) == 1, "W34 State must appear exactly once in SP r2 preserved"
    assert mut[0]["expected_sha256"] == EXP["w34_state_sha"] and mut[0]["byte_count"] == EXP["w34_state_bytes"], mut[0]
    preserved = [e for e in preserved if e["abs_path"] != w34_state_abs]
    assert len(preserved) == 35, len(preserved)
    # Re-verify all reused pins vs disk (STOP on any drift; no relax/reseal).
    for e in preserved:
        n3, h3 = sha256_file(Path(e["abs_path"]))
        if h3 != e["expected_sha256"] or n3 != e["byte_count"]:
            print(f"STOP reused pin mismatch {e['abs_path']}: got {h3}/{n3}", file=sys.stderr)
            return 1
    # New pins computed from disk (sanity vs independent resolution, never retyped).
    newsp = [
        ("sources/SP-efficient-llm-2026/production-state.json", EXP["sp_after_sha"], EXP["sp_after_bytes"]),
        ("sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json", EXP["sp_cp_sha"], EXP["sp_cp_bytes"]),
    ]
    for rel, esha, en in newsp:
        n2, h2 = sha256_file(REPO / rel)
        if h2 != esha or n2 != en:
            print(f"STOP new pin mismatch {rel}: got {h2}/{n2} want {esha}/{en}", file=sys.stderr)
            return 1
        preserved.append({"abs_path": str(REPO / rel), "expected_sha256": h2, "byte_count": n2})
    assert len(preserved) == 37, len(preserved)
    # Mutable W34 (computed; must equal gate-verified before).
    mn, mh = sha256_file(REPO / "sources/2026-W34/production-state.json")
    assert mh == EXP["w34_state_sha"] and mn == EXP["w34_state_bytes"], (mh, mn)
    # Absent 5: drop SP EVIDENCE CP (now exists, preserved).
    absent = [a for a in base["material_expected"]["absent_targets"] if not a.endswith("SP-efficient-llm-2026/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json")]
    assert len(absent) == 5, absent
    assert any("2026-W34" in a and a.endswith("checkpoints/EVIDENCE_REVIEWED.json") for a in absent)
    assert not any("stage-validation-scaling-selection-r1.json" in a for a in absent)
    for ap in absent:
        if os.path.lexists(ap):
            print(f"STOP absent target exists pre: {ap}", file=sys.stderr)
            return 1
    if not os.path.isfile(str(REPO / "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json")):
        print("STOP SP EVIDENCE CP must exist (preserved, not absent)", file=sys.stderr)
        return 1
    vh = hashlib.sha256(V6_HARNESS.read_bytes()).hexdigest()
    assert vh == "92b80a974ee55668e3dfa914bdc304856a5217f70d53f96b4939debdae1201f3", vh
    summary = ("Selection 2026-W34 EVIDENCE_REVIEWED→SELECTION_COMPLETE: 45 selected, 5 packages, "
               "bounded R2 review, normal CORE report 63397a98bdf1febaab471bef1212c109e606778ed9b91a577b4b06d171649da3")
    plan = {
        "plan_id": "W34-ADVANCE-20261130T000000Z",
        "plan_kind": "EXECUTE",
        "issue_id": "2026-W34",
        "authorized_for_real_execution": False,
        "allowed_ops": ["normalSelectionAdvance"],
        "harness_sha256": vh,
        "source_manifest_sha256": base["source_manifest_sha256"],
        "source_expected": base["source_expected"],
        "material_expected": {
            "preserved_exact": sorted(preserved, key=lambda e: e["abs_path"]),
            "mutable_before_one_State": [{"abs_path": w34_state_abs, "expected_sha256": mh, "byte_count": mn}],
            "absent_targets": sorted(absent),
        },
        "steps": [{
            "step_id": "W34-ADVANCE",
            "op_id": "W34-stage-scaling-selection-advance-r1",
            "issue_id": "2026-W34",
            "stage": "W34",
            "op_kind": "normalSelectionAdvance",
            "argv": [sys.executable, "-m", "scripts.survey_agent_control_v2", "--repo-root", str(REPO), "advance-stage",
                     "--state", "sources/2026-W34/production-state.json",
                     "--artifact", "candidate-matrix=sources/2026-W34/candidate-matrix-v2.json",
                     "--artifact", "candidate-selection=sources/2026-W34/candidate-selection-v2.json",
                     "--reviews", "sources/2026-W34/orchestration/v2/stage-reviews/stage-validation-scaling-selection-r2.json",
                     "--summary", summary],
            "cwd": str(REPO),
            "deadline_s": 1200,
            "grace_s": 5.0,
            "expected_new_checkpoint": str(REPO / "sources/2026-W34/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json"),
        }],
        "raw_parent": str(HERE / "raw"),
        "markers_dir": str(HERE / "markers"),
        "preflight_raw_parent": str(HERE / "preflight-raw"),
        "preflight_markers_dir": str(HERE / "preflight-markers"),
        "notes": "Preparation ONLY (auth FALSE, no execute). W34 r1 per §21; v6 observer; no guessed after hashes.",
    }
    out = (json.dumps(plan, indent=2, sort_keys=True) + "\n").encode()
    dst = HERE / "exec-plans" / "advance-plans" / "W34-ADVANCE-20261130T000000Z.json"
    fd = os.open(str(dst), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    with os.fdopen(fd, "wb") as f:
        f.write(out)
    print(f"wrote {dst.name} {len(out)}B sha={hashlib.sha256(out).hexdigest()}")
    print(f"preserved={len(preserved)} mutable=1 absent={len(absent)} harness={vh[:12]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
