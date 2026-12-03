#!/usr/bin/env python3
"""Build SP-bound Selection advance plan for harness v5 (stdlib only, no project import, no child, no Git).

Reads v3 SP READONLY preflight plan (FULL776 + 31 + absent) and constructs:
  preserved_exact 34 = base31 minus SP State + SP/W34 new reports + SP/W34 review inputs
  mutable_before_one_State 1 = SP production-state 38a634.../4266
  absent_targets 6 = guards 2 + 4 forward checkpoints (SP EVIDENCE new + others remain absent)
Auth FALSE preparation (no execute). Any mismatch STOPs (no relax, no adjust-to-force).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKET = HERE
REPO = Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work")
V3_SP = HERE / "preflight-plans" / "SP-READONLY-preflight-20261125T123110Z.json"
V5_HARNESS = HERE / "operation-harness-v5.py"
MANIFEST = HERE / "preflight-setup" / "full776-expected-manifest-20261125T121223Z.json"

EXPECTED = {
    "head": "deaa75b0e10189334eb30583b5fcc3878ff3b701",
    "parent": "e59fa9bc5f323a640fd922412de7757e60eb5944",
    "tree": "7aa6859c75655495f406f6fb345151ae840b8295",
    "sp_state_sha": "38a6341107a401128d32537cda101321b42b5ec9088d07baba43b2adc4014bde",
    "sp_state_bytes": 4266,
    "sp_report_sha": "09f843b53e04e1c6eb9a0ed7ac7c4a09f932bddd1bf46988c67cc187c4d65edf",
    "w34_report_sha": "63397a98bdf1febaab471bef1212c109e606778ed9b91a577b4b06d171649da3",
    "sp_review_sha": "18c7e7d82caed5eb106ae66f66ab84a88c2385b034176ee3dfe056c3a6257d8b",
    "w34_review_sha": "5294b12ebbe9cedbe5f7547a7c8ef60e03495f22107d1ee1537b7b577849128a",
}

NEW_ENTRIES = [
    ("sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json", EXPECTED["sp_report_sha"], None),
    ("sources/2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json", EXPECTED["w34_report_sha"], None),
    ("sources/SP-efficient-llm-2026/orchestration/v2/stage-reviews/stage-validation-scaling-selection-r1.json", EXPECTED["sp_review_sha"], None),
    ("sources/2026-W34/orchestration/v2/stage-reviews/stage-validation-scaling-selection-r1.json", EXPECTED["w34_review_sha"], None),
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
    v3 = json.loads(V3_SP.read_bytes().decode())
    src = v3["source_expected"]
    assert src["expected_head"] == EXPECTED["head"], src["expected_head"]
    assert src["expected_parent"] == EXPECTED["parent"]
    assert src["expected_tree"] == EXPECTED["tree"]
    assert len(src["source_full776"]) == 776
    base31 = v3["material_expected"]["preserved_exact"]
    assert len(base31) == 31, len(base31)
    v3_absent = list(v3["material_expected"]["must_be_absent"])
    # Guards + 4 CPs (drop own SP selection report absent; advance keeps reports preserved).
    absent6 = [a for a in v3_absent if "stage-validation-scaling-selection-r1.json" not in a]
    assert len(absent6) == 6, absent6
    assert any(a.endswith("checkpoints/EVIDENCE_REVIEWED.json") and "SP-efficient" in a for a in absent6)
    # Split base31: SP State -> mutable; rest preserved.
    sp_state_abs = str(REPO / "sources/SP-efficient-llm-2026/production-state.json")
    mutable = [e for e in base31 if e["abs_path"] == sp_state_abs]
    assert len(mutable) == 1, "SP State must appear exactly once in base31"
    assert mutable[0]["expected_sha256"] == EXPECTED["sp_state_sha"], mutable[0]
    assert mutable[0]["byte_count"] == EXPECTED["sp_state_bytes"], mutable[0]
    preserved = [e for e in base31 if e["abs_path"] != sp_state_abs]
    assert len(preserved) == 30, len(preserved)
    # Verify actual SP State bytes now (read-only, stdlib).
    n, h = sha256_file(Path(sp_state_abs))
    if h != EXPECTED["sp_state_sha"] or n != EXPECTED["sp_state_bytes"]:
        print(f"STOP mutable SP State mismatch: got {h}/{n}", file=sys.stderr)
        return 1
    # Add 4 new preserved entries (verify actual bytes now; byte counts observed, not forced).
    for rel, exp_sha, _ in NEW_ENTRIES:
        ap = str(REPO / rel)
        n2, h2 = sha256_file(Path(ap))
        if h2 != exp_sha:
            print(f"STOP new preserved sha mismatch {rel}: got {h2} want {exp_sha}", file=sys.stderr)
            return 1
        preserved.append({"abs_path": ap, "expected_sha256": h2, "byte_count": n2})
    # Verify every preserved entry actual now (read-only); STOP on mismatch (no relax).
    for e in preserved:
        p = Path(e["abs_path"])
        n3, h3 = sha256_file(p)
        if h3 != e["expected_sha256"] or n3 != e["byte_count"]:
            print(f"STOP preserved mismatch {e['abs_path']}: got {h3}/{n3} want {e['expected_sha256']}/{e['byte_count']}", file=sys.stderr)
            return 1
    if len(preserved) != 34:
        print(f"STOP preserved count {len(preserved)} != 34 (do not adjust to force)", file=sys.stderr)
        return 1
    # Verify absent set now (must be absent; SP EVIDENCE new checkpoint absent pre).
    for ap in absent6:
        if os.path.lexists(ap):
            print(f"STOP absent target exists pre: {ap}", file=sys.stderr)
            return 1
    # Harness + manifest SHAs (actual after edits).
    vh = hashlib.sha256(V5_HARNESS.read_bytes()).hexdigest()
    mh = hashlib.sha256(MANIFEST.read_bytes()).hexdigest()
    assert mh == "b0cc3104a34abdefc7317634e32699cc525da37b0b8111b23d10ce26ae036289", mh
    summary = ("Selection SP-efficient-llm-2026 EVIDENCE_REVIEWED→SELECTION_COMPLETE: 130 selected, 9 packages, "
               "bounded R2 review, normal CORE report 09f843b53e04e1c6eb9a0ed7ac7c4a09f932bddd1bf46988c67cc187c4d65edf")
    plan = {
        "plan_id": "SP-ADVANCE-20261127T143000Z",
        "plan_kind": "EXECUTE",
        "issue_id": "SP-efficient-llm-2026",
        "authorized_for_real_execution": False,
        "allowed_ops": ["normalSelectionAdvance"],
        "harness_sha256": vh,
        "source_manifest_sha256": mh,
        "source_expected": src,
        "material_expected": {
            "preserved_exact": sorted(preserved, key=lambda e: e["abs_path"]),
            "mutable_before_one_State": [{"abs_path": sp_state_abs, "expected_sha256": EXPECTED["sp_state_sha"], "byte_count": EXPECTED["sp_state_bytes"]}],
            "absent_targets": sorted(absent6),
        },
        "steps": [{
            "step_id": "SP-ADVANCE",
            "op_id": "SP-stage-scaling-selection-advance-r1",
            "issue_id": "SP-efficient-llm-2026",
            "stage": "SP",
            "op_kind": "normalSelectionAdvance",
            "argv": [sys.executable, "-m", "scripts.survey_agent_control_v2", "--repo-root", str(REPO), "advance-stage",
                     "--state", "sources/SP-efficient-llm-2026/production-state.json",
                     "--artifact", "candidate-matrix=sources/SP-efficient-llm-2026/candidate-matrix-v2.json",
                     "--artifact", "candidate-selection=sources/SP-efficient-llm-2026/candidate-selection-v2.json",
                     "--reviews", "sources/SP-efficient-llm-2026/orchestration/v2/stage-reviews/stage-validation-scaling-selection-r1.json",
                     "--summary", summary],
            "cwd": str(REPO),
            "deadline_s": 1200,
            "grace_s": 5.0,
            "expected_new_checkpoint": str(REPO / "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json"),
        }],
        "raw_parent": str(PACKET / "raw"),
        "markers_dir": str(PACKET / "markers"),
        "preflight_raw_parent": str(PACKET / "preflight-raw"),
        "preflight_markers_dir": str(PACKET / "preflight-markers"),
        "notes": "Preparation ONLY (auth FALSE, no execute). EXECUTE requires separate root dispatch with exclusive execution marker; prior preflight never reusable.",
    }
    out_dir = PACKET / "exec-plans" / "advance-plans"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "SP-ADVANCE-20261127T143000Z.json"
    if out.exists():
        print(f"STOP refuse overwrite {out}", file=sys.stderr)
        return 1
    raw = (json.dumps(plan, indent=2, sort_keys=True) + "\n").encode()
    fd = os.open(str(out), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    with os.fdopen(fd, "wb") as f:
        f.write(raw)
    print(f"wrote {out} {len(raw)}B sha={hashlib.sha256(raw).hexdigest()}")
    print(f"preserved={len(preserved)} mutable=1 absent={len(absent6)} harness={vh[:12]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
