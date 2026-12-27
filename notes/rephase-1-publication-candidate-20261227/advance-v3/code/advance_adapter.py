#!/usr/bin/env python3
"""Bounded external adapter for publication-candidate normal advance-stage.

Installs one exclusive local review input inside the existing candidate
stage-reviews directory, runs the normal survey_agent_control_v2 advance-stage
CLI (which alone writes the canonical checkpoint and State), verifies exact CLI
stdout and exact successor bytes, and returns a compact summary. No Git
invocation by this adapter, no network, no direct State/checkpoint write.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import os
import pathlib
import stat
import subprocess
import sys

WS = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
PACKET = WS / "notes/rephase-1-publication-candidate-20261227"
ADVANCE_DIR = PACKET / "advance-v3"
INPUTS_DIR = ADVANCE_DIR / "inputs"
REPO_ROOT = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
EXPECTED_COMMIT_SHA = "acde3d9f874bfe7e38babbbf38279c9b3049dcb8"
HISTORICAL_IMPLEMENTATION_SHA = "480823560c0c26ed2e5baa18e0e79a22b2839a27"
SP_ID = "SP-efficient-llm-2026"
W34_ID = "2026-W34"
OLD_FAILED_W34_REPORT = (
    "sources/2026-W34/orchestration/v2/stage-validation/"
    "stage-validation-publication-candidate-W34.json"
)
W34_V02_REPORT = (
    "sources/2026-W34/orchestration/v2/stage-validation/"
    "stage-validation-weekly-validation-02-W34.json"
)
W34_V03_REPORT = (
    "sources/2026-W34/orchestration/v2/stage-validation/"
    "stage-validation-weekly-validation-03-W34.json"
)

SP_CONTRACT = {
    "pipeline_contract_version": "2.0-rc1",
    "pipeline_contract_sha256": "3adfbda22131eac4017ef867aef2ebb2f346f884731c4ea8343e9062392eabd5",
    "quality_contract_version": "2.0-rc1",
    "quality_contract_sha256": "b5b955d524fb438c0f1b2c9490bea1da2083e79028d67a55ca424bbfc20f2958",
    "research_profile_version": "2.0-rc1",
    "research_profile_sha256": "0f575e6d97caec72b2bf8b7f6b78a562d97ca67b2071193417b968ba3d73e6e8",
    "publication_profile_version": "2.0-rc1",
    "publication_profile_sha256": "a6859559dd1b9d42ab8fb4402b74b7bdd8611dbe65c8e02a7b022b545c20f4eb",
}
W34_CONTRACT = {
    "pipeline_contract_version": "2.0-rc1",
    "pipeline_contract_sha256": "3adfbda22131eac4017ef867aef2ebb2f346f884731c4ea8343e9062392eabd5",
    "quality_contract_version": "2.0-rc1",
    "quality_contract_sha256": "b5b955d524fb438c0f1b2c9490bea1da2083e79028d67a55ca424bbfc20f2958",
    "research_profile_version": "2.0-rc1",
    "research_profile_sha256": "666f8a064b190ffd35216e26d6fdf2dd0fa932cac7b1b0d6448e262ded77b9a8",
    "publication_profile_version": "2.0-rc1",
    "publication_profile_sha256": "99adff93ff443e02bdcce639ce5fc4d4c959ee45a804da70efc4277db57fdddb",
}

ROUTES = {
    SP_ID: {
        "short": "SP",
        "research_profile": "THEMATIC",
        "publication_profile": "LONGFORM_SPECIAL",
        "page_count": 65,
        "profile_rel": f"sources/{SP_ID}/production-profile.json",
        "profile_pin": (13748, "aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45"),
        "profile_mode": "0o664",
        "state_rel": f"sources/{SP_ID}/production-state.json",
        "state_pin": (5992, "a3c06fe2262f12a095a9f818b39fec846b99e376757b58ba5b11bf191390d63f"),
        "state_mode": "0o664",
        "before_state_file_rel": "notes/rephase-1-publication-candidate-20261227/advance-v3/inputs/SP-before-state.json",
        "before_state_file_pin": (5992, "a3c06fe2262f12a095a9f818b39fec846b99e376757b58ba5b11bf191390d63f"),
        "review_input_file_rel": "notes/rephase-1-publication-candidate-20261227/advance-v3/inputs/SP-reviews.json",
        "review_input_file_pin": (1023, "4bd921bc19c2e5cadfb20298764167b46325db1b810c18536afab1fdf28d2ab4"),
        "review_input_rel": f"sources/{SP_ID}/orchestration/v2/stage-reviews/publication-candidate-advance-stage-SP.json",
        "review_input_bytes": 1023,
        "review_input_sha256": "4bd921bc19c2e5cadfb20298764167b46325db1b810c18536afab1fdf28d2ab4",
        "review_input_mode": "0o664",
        "report_rel": f"sources/{SP_ID}/orchestration/v2/stage-validation/stage-validation-publication-candidate-SP.json",
        "report_pin": (1518, "3a51ba8d64d531d1f99c501a0487492292a66864888e4398346d242db72cbbdd"),
        "report_recorded_at": "2026-12-27T02:29:47Z",
        "validation_checkpoint_rel": f"sources/{SP_ID}/orchestration/v2/checkpoints/DRAFT_COMPLETE.json",
        "validation_checkpoint_pin": (3865, "ca2fcb24be66ad65077356e609d8f013089ec3f3793c9f45a9c4772d5e9601ea"),
        "validation_checkpoint_recorded_at": "2026-12-26T18:41:50Z",
        "prearch_record_rel": f"sources/{SP_ID}/research/v2/acceptance-revisions/sp-repaired-20261112-r2/checkpoint/record.json",
        "prearch_record_sha": "2a528ed533010da6acc9efaef0e24fb59be62417724b00919e0c2f6983fec9f5",
        "artifact_refs": {
            "publication-candidate": {
                "path": f"sources/{SP_ID}/publication/v2/publication-candidate-v2.json",
                "bytes": 1596,
                "sha256": "040d75a3271d26484d084e1378c8158056b6c28d7736bc9d540547685408c495",
                "mode": "0o664",
            },
        },
        "contract": SP_CONTRACT,
        "orchestrator_version": "survey-production-core-v2/0.15-postintegration-transport-thematic",
        "checkpoint_rel": f"sources/{SP_ID}/orchestration/v2/checkpoints/VALIDATED_DRAFT.json",
        "guard_rel": f"sources/{SP_ID}/orchestration/v2/acceptance-revision.guard.json",
        "preview_approval_rel": f"sources/{SP_ID}/gates/publication-preview-approval.json",
        "summary": "SP-efficient-llm-2026 VALIDATED_DRAFT->RELEASE_CANDIDATE: normal advance-stage from actual publication-candidate CORE_STAGE_CONTRACT report with one exact publication-candidate artifact; validation provenance preserved and Preview pending; no Preview approval, Human decision or publication action.",
        "expected_control": {
            "lifecycle_state": "RELEASE_CANDIDATE",
            "next_action": "PUBLICATION_PREVIEW",
            "terminal_reason": "HUMAN_GATE_REACHED",
        },
        "approval_pins": {
            f"sources/{SP_ID}/gates/architecture-approval.json": (700, "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54"),
            f"sources/{SP_ID}/gates/review-index.json": (388, "03d06ca184cd944f75bea1f4bb90ba7f944ea9881512d767bf06dec7e6867938"),
            f"sources/{SP_ID}/gates/reviews/architecture-r1.json": (1605, "fc842409cc96bf15a473584d82db751bbdbc4a44aa26ea3193783e37951bb035"),
            f"sources/{SP_ID}/gates/reviews/approvals/architecture-r1.json": (700, "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54"),
        },
    },
    W34_ID: {
        "short": "W34",
        "research_profile": "WEEKLY",
        "publication_profile": "WEEKLY_MAGAZINE",
        "page_count": 15,
        "profile_rel": f"sources/{W34_ID}/production-profile.json",
        "profile_pin": (2371, "2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1"),
        "profile_mode": "0o664",
        "state_rel": f"sources/{W34_ID}/production-state.json",
        "state_pin": (5823, "196c3bf82e5ab24383498e5d37abeb3ed37a017cb0492c81d7ffa47d4f4a5083"),
        "state_mode": "0o664",
        "before_state_file_rel": "notes/rephase-1-publication-candidate-20261227/advance-v3/inputs/W34-before-state.json",
        "before_state_file_pin": (5823, "196c3bf82e5ab24383498e5d37abeb3ed37a017cb0492c81d7ffa47d4f4a5083"),
        "review_input_file_rel": "notes/rephase-1-publication-candidate-20261227/advance-v3/inputs/W34-reviews.json",
        "review_input_file_pin": (983, "e6bec9e2ddc01bab0eb98dd6a1d1700493ef1bf248df9202881b60e67b18d7b3"),
        "review_input_rel": f"sources/{W34_ID}/orchestration/v2/stage-reviews/publication-candidate-advance-stage-W34.json",
        "review_input_bytes": 983,
        "review_input_sha256": "e6bec9e2ddc01bab0eb98dd6a1d1700493ef1bf248df9202881b60e67b18d7b3",
        "review_input_mode": "0o664",
        "report_rel": f"sources/{W34_ID}/orchestration/v2/stage-validation/stage-validation-weekly-validation-04-W34.json",
        "report_pin": (1466, "4d32b1205c696560de3bf9fcb651056a3d8c8585bef0ea2d112f74994878b585"),
        "report_recorded_at": "2026-12-27T03:48:39Z",
        "validation_checkpoint_rel": f"sources/{W34_ID}/orchestration/v2/checkpoints/DRAFT_COMPLETE.json",
        "validation_checkpoint_pin": (3715, "8d0925ddea0e9953f0f4358a4236be76bbcc21d96e1043e0ecc9609b034dbfdc"),
        "validation_checkpoint_recorded_at": "2026-12-26T18:43:42Z",
        "prearch_record_rel": f"sources/{W34_ID}/research/v2/acceptance-revisions/w34-repaired-20261112-r2/checkpoint/record.json",
        "prearch_record_sha": "73ab28ea79da8bb13d7083d30eda7fa3188f060f0dbaa96a65e2407daae3ac48",
        "artifact_refs": {
            "publication-candidate": {
                "path": f"sources/{W34_ID}/publication/v2/publication-candidate-v2.json",
                "bytes": 1506,
                "sha256": "24dd3b1a87141be987472e7b06c193216d8c2dfd9abde1fb6e1ed60f6010da2c",
                "mode": "0o664",
            },
        },
        "contract": W34_CONTRACT,
        "orchestrator_version": "survey-production-core-v2/0.15-postintegration-transport-thematic",
        "checkpoint_rel": f"sources/{W34_ID}/orchestration/v2/checkpoints/VALIDATED_DRAFT.json",
        "guard_rel": f"sources/{W34_ID}/orchestration/v2/acceptance-revision.guard.json",
        "preview_approval_rel": f"sources/{W34_ID}/gates/publication-preview-approval.json",
        "summary": "2026-W34 VALIDATED_DRAFT->RELEASE_CANDIDATE: normal advance-stage from actual weekly-validation-04 CORE_STAGE_CONTRACT report with one exact publication-candidate artifact; validation provenance preserved and Preview pending; no Preview approval, Human decision or publication action.",
        "expected_control": {
            "lifecycle_state": "RELEASE_CANDIDATE",
            "next_action": "PUBLICATION_PREVIEW",
            "terminal_reason": "HUMAN_GATE_REACHED",
        },
        "approval_pins": {
            f"sources/{W34_ID}/gates/architecture-approval.json": (674, "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065"),
            f"sources/{W34_ID}/gates/review-index.json": (362, "c33cd6a2ef0a604dba35b8db22e7839851c0400fcef03b6bc10e2b9bd16f6486"),
            f"sources/{W34_ID}/gates/reviews/architecture-r1.json": (1514, "d2c3e5e1fd23dcd5a809effa7e9928bccdf981861b1205548f74172eb744d326"),
            f"sources/{W34_ID}/gates/reviews/approvals/architecture-r1.json": (674, "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065"),
        },
    },
}


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _jdigest(obj):
    return _sha(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))


def _load_json_strict(path, label):
    def hook(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj:
                raise RuntimeError(f"{label} duplicate key {k!r}")
            obj[k] = v
        return obj
    try:
        obj = json.loads(pathlib.Path(path).read_text(encoding="utf-8"), object_pairs_hook=hook)
    except Exception as exc:
        raise RuntimeError(f"{label} invalid JSON: {exc}") from exc
    if not isinstance(obj, dict):
        raise RuntimeError(f"{label} not JSON object")
    return obj


def _verify_file(path, pin, label):
    p = pathlib.Path(path)
    if p.is_symlink() or not p.is_file():
        raise RuntimeError(f"{label} missing/symlink: {p}")
    b = p.read_bytes()
    if (len(b), _sha(b)) != tuple(pin):
        raise RuntimeError(f"{label} pin mismatch: {p}")
    return b


def _verify_regular_mode(path, mode, label):
    p = pathlib.Path(path)
    st = os.lstat(p)
    if p.is_symlink() or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 \
            or oct(stat.S_IMODE(st.st_mode)) != mode:
        raise RuntimeError(f"{label} mode/type/nlink mismatch: {p}")
    return st


def _iso_utc_seconds(value):
    return value.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _parse_utc(s):
    if not isinstance(s, str) or not s.endswith("Z"):
        raise RuntimeError(f"timestamp must end in Z: {s!r}")
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception as exc:
        raise RuntimeError(f"invalid timestamp {s!r}: {exc}") from exc


def _parse_utc_seconds(s):
    value = _parse_utc(s)
    if _iso_utc_seconds(value) != s:
        raise RuntimeError(f"timestamp not canonical UTC seconds: {s!r}")
    return value


def _artifact_rows(cfg):
    return [{"name": name, "path": cfg["artifact_refs"][name]["path"],
             "sha256": cfg["artifact_refs"][name]["sha256"]}
            for name in sorted(cfg["artifact_refs"])]


def expected_cli_stdout_obj(route):
    cfg = ROUTES[route]
    return {
        "state": cfg["state_rel"],
        "checkpoint": cfg["checkpoint_rel"],
        "lifecycle_state": cfg["expected_control"]["lifecycle_state"],
        "next_action": cfg["expected_control"]["next_action"],
        "terminal_reason": cfg["expected_control"]["terminal_reason"],
    }


def expected_cli_stdout_bytes(route):
    return (json.dumps(expected_cli_stdout_obj(route), indent=2) + "\n").encode("utf-8")


def validate_report(route):
    cfg = ROUTES[route]
    p = REPO_ROOT / cfg["report_rel"]
    b = _verify_file(p, cfg["report_pin"], f"{cfg['short']} stage report")
    doc = _load_json_strict(p, f"{cfg['short']} stage report")
    keys = {"schema_version", "check_id", "status", "issue_id", "from_state", "to_state",
            "production_state", "production_profile", "implementation_commit_sha",
            "contract", "artifacts", "recorded_at"}
    if set(doc) != keys:
        raise RuntimeError("stage report keys mismatch")
    _parse_utc_seconds(doc.get("recorded_at"))
    if (doc.get("schema_version") != "2.0-rc1" or doc.get("check_id") != "CORE_STAGE_CONTRACT"
            or doc.get("status") != "PASS" or doc.get("issue_id") != route
            or doc.get("from_state") != "VALIDATED_DRAFT" or doc.get("to_state") != "RELEASE_CANDIDATE"
            or doc.get("production_state") != {"path": cfg["state_rel"], "sha256": cfg["state_pin"][1]}
            or doc.get("production_profile") != {"path": cfg["profile_rel"], "sha256": cfg["profile_pin"][1]}
            or doc.get("implementation_commit_sha") != EXPECTED_COMMIT_SHA
            or doc.get("contract") != cfg["contract"]
            or doc.get("artifacts") != _artifact_rows(cfg)
            or doc.get("recorded_at") != cfg["report_recorded_at"]):
        raise RuntimeError("stage report fields/identity/artifacts mismatch")
    return {"path": cfg["report_rel"], "bytes": len(b), "sha256": _sha(b),
            "recorded_at": doc["recorded_at"]}, doc


def validate_review_input(route):
    cfg = ROUTES[route]
    src = WS / cfg["review_input_file_rel"]
    b = _verify_file(src, cfg["review_input_file_pin"], f"{cfg['short']} review input file")
    doc = _load_json_strict(src, f"{cfg['short']} review input file")
    if set(doc) != {"reviews"} or not isinstance(doc["reviews"], list) or len(doc["reviews"]) != 1:
        raise RuntimeError("review input top-level shape mismatch")
    row = doc["reviews"][0]
    allowed = {"check_id", "kind", "executor", "evidence", "result_path"}
    if not isinstance(row, dict) or set(row) != allowed:
        raise RuntimeError("review input row fields mismatch")
    if (row.get("check_id") != "CORE_STAGE_CONTRACT" or row.get("kind") != "DETERMINISTIC"
            or not isinstance(row.get("executor"), str) or not row["executor"].strip()
            or not isinstance(row.get("evidence"), str) or not row["evidence"].strip()
            or row.get("result_path") != cfg["report_rel"]):
        raise RuntimeError("review input values mismatch")
    if (len(b), _sha(b)) != (cfg["review_input_bytes"], cfg["review_input_sha256"]):
        raise RuntimeError("review input installed pin mismatch")
    normalized = [{
        "check_id": row["check_id"], "kind": row["kind"], "status": "PASS",
        "executor": row["executor"], "evidence": row["evidence"],
        "result": {"path": cfg["report_rel"], "sha256": cfg["report_pin"][1]},
    }]
    return normalized, doc, b


def expected_checkpoint_bytes(route, recorded_at, normalized):
    cfg = ROUTES[route]
    contract_order = (
        "pipeline_contract_version", "pipeline_contract_sha256",
        "quality_contract_version", "quality_contract_sha256",
        "research_profile_version", "research_profile_sha256",
        "publication_profile_version", "publication_profile_sha256")
    canonical_reviews = []
    for row in normalized:
        result = row["result"]
        canonical_reviews.append({
            "check_id": row["check_id"],
            "kind": row["kind"],
            "status": row["status"],
            "executor": row["executor"],
            "evidence": row["evidence"],
            "result": {"path": result["path"], "sha256": result["sha256"]},
        })
    payload = {
        "schema_version": "2.0-rc1",
        "issue_id": route,
        "from_state": "VALIDATED_DRAFT",
        "to_state": "RELEASE_CANDIDATE",
        "checkpoints": [],
        "recorded_at": recorded_at,
        "implementation": {
            "repository_commit_sha": EXPECTED_COMMIT_SHA,
            "orchestrator_version": cfg["orchestrator_version"],
        },
        "contract": {k: cfg["contract"][k] for k in contract_order},
        "artifacts": _artifact_rows(cfg),
        "reviews": canonical_reviews,
        "summary": cfg["summary"],
    }
    return (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def expected_state_bytes(route, before_bytes, recorded_at, checkpoint_bytes):
    cfg = ROUTES[route]
    state = json.loads(before_bytes.decode("utf-8"))
    updated = copy.deepcopy(state)
    current = state["lifecycle_state"]
    updated["lifecycle_state"] = cfg["expected_control"]["lifecycle_state"]
    updated["history"].append({
        "from": current,
        "to": cfg["expected_control"]["lifecycle_state"],
        "recorded_at": recorded_at,
        "repository_commit_sha": EXPECTED_COMMIT_SHA,
    })
    updated["next_action"] = cfg["expected_control"]["next_action"]
    updated["terminal_reason"] = cfg["expected_control"]["terminal_reason"]
    return (json.dumps(updated, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _verify_candidate(route):
    cfg = ROUTES[route]
    spec = cfg["artifact_refs"]["publication-candidate"]
    p = REPO_ROOT / spec["path"]
    _verify_regular_mode(p, spec["mode"], "publication candidate")
    b = _verify_file(p, (spec["bytes"], spec["sha256"]), "publication candidate")
    cand = _load_json_strict(p, "publication candidate")
    expected_keys = {"schema_version", "issue_id", "publication_profile", "status",
                     "reader_manuscript", "source", "pdf", "quality_bundle",
                     "semantic_review", "visual_review", "candidate_sha256"}
    if set(cand) != expected_keys:
        raise RuntimeError("candidate keys mismatch")
    if (cand.get("schema_version") != "2.0-rc1" or cand.get("issue_id") != route
            or cand.get("publication_profile") != cfg["publication_profile"]
            or cand.get("status") != "READY_FOR_PUBLICATION_PREVIEW"):
        raise RuntimeError("candidate fixed fields mismatch")
    base = {k: v for k, v in cand.items() if k != "candidate_sha256"}
    if cand.get("candidate_sha256") != _jdigest(base):
        raise RuntimeError("candidate internal self digest mismatch")
    if cand.get("candidate_sha256") == cfg["artifact_refs"]["publication-candidate"]["sha256"]:
        raise RuntimeError("candidate file sha equals self digest")
    return cand, b


def _verify_preconditions(route):
    cfg = ROUTES[route]
    _verify_regular_mode(REPO_ROOT / cfg["profile_rel"], cfg["profile_mode"], f"{cfg['short']} profile")
    _verify_file(REPO_ROOT / cfg["profile_rel"], cfg["profile_pin"], f"{cfg['short']} profile")
    _verify_regular_mode(REPO_ROOT / cfg["state_rel"], cfg["state_mode"], f"{cfg['short']} state")
    _verify_file(REPO_ROOT / cfg["state_rel"], cfg["state_pin"], f"{cfg['short']} state")
    state_path = REPO_ROOT / cfg["state_rel"]
    state_bytes = state_path.read_bytes()
    snapshot = _verify_file(WS / cfg["before_state_file_rel"], cfg["before_state_file_pin"],
                            f"{cfg['short']} before-state snapshot")
    if snapshot != state_bytes:
        raise RuntimeError("actual before-State bytes differ from prepared snapshot")
    state = json.loads(state_bytes.decode("utf-8"))
    if (state.get("schema_version") != "2.0-rc1" or state.get("issue_id") != route
            or state.get("research_profile") != cfg["research_profile"]
            or state.get("publication_profile") != cfg["publication_profile"]):
        raise RuntimeError("pre-State identity mismatch")
    if (state.get("lifecycle_state") != "VALIDATED_DRAFT"
            or state.get("next_action") != "stage:publication-candidate"
            or state.get("terminal_reason") is not None):
        raise RuntimeError("pre-State transition fields mismatch")
    if state.get("profile") != {"path": cfg["profile_rel"], "sha256": cfg["profile_pin"][1]}:
        raise RuntimeError("pre-State profile ref mismatch")
    if state.get("contract") != cfg["contract"]:
        raise RuntimeError("pre-State contract mismatch")
    if state.get("implementation") != {
            "repository_commit_sha": HISTORICAL_IMPLEMENTATION_SHA,
            "orchestrator_version": cfg["orchestrator_version"]}:
        raise RuntimeError("pre-State historical implementation mismatch")
    if state.get("human_gates") != {"architecture_review": "approved",
                                    "publication_preview": "pending"}:
        raise RuntimeError("pre-State Human gates mismatch")
    approval_rel = f"sources/{route}/gates/architecture-approval.json"
    approval_pin = cfg["approval_pins"][approval_rel]
    if state.get("human_gate_provenance") != {
            "architecture_review": {"path": approval_rel, "sha256": approval_pin[1]},
            "publication_preview": None}:
        raise RuntimeError("pre-State Human gate provenance mismatch")
    if state.get("target_gate") != "ARCHITECTURE_REVIEW":
        raise RuntimeError("pre-State target_gate mismatch")
    if state.get("exception_gate") != {"status": "inactive", "reason": None}:
        raise RuntimeError("pre-State exception gate mismatch")
    if state.get("publication_revalidation_provenance") is not None:
        raise RuntimeError("pre-State publication_revalidation_provenance not null")
    mc = state.get("machine_checkpoints", {})
    expected_mc = {
        "discovery": "passed", "screening": "passed", "evidence": "passed",
        "materiality": "passed", "completeness": "passed", "selection": "passed",
        "architecture": "passed", "draft": "passed", "validation": "passed",
        "publication_preview": "pending", "freeze": "pending", "release": "pending"}
    if mc != expected_mc:
        raise RuntimeError("pre-State machine_checkpoints mismatch")
    prov = state.get("checkpoint_provenance", {})
    if prov.get("validation") != {"path": cfg["validation_checkpoint_rel"],
                                  "sha256": cfg["validation_checkpoint_pin"][1]}:
        raise RuntimeError("pre-State validation provenance mismatch")
    for key in ("evidence", "materiality", "completeness"):
        if prov.get(key) != {"path": cfg["prearch_record_rel"],
                             "sha256": cfg["prearch_record_sha"]}:
            raise RuntimeError(f"pre-State {key} provenance mismatch")
    if prov.get("publication_preview") is not None or prov.get("freeze") is not None \
            or prov.get("release") is not None:
        raise RuntimeError("pre-State preview/freeze/release provenance not null")
    if "VALIDATED_DRAFT" in prov or "validated_draft" in prov:
        raise RuntimeError("pre-State unexpected validated_draft provenance")
    hist = state.get("history")
    expected_last = {
        "from": "DRAFT_COMPLETE", "to": "VALIDATED_DRAFT",
        "recorded_at": cfg["validation_checkpoint_recorded_at"],
        "repository_commit_sha": EXPECTED_COMMIT_SHA}
    if not isinstance(hist, list) or len(hist) != 8 or hist[-1] != expected_last:
        raise RuntimeError("pre-State history mismatch")
    for rel, pin in cfg["approval_pins"].items():
        _verify_regular_mode(REPO_ROOT / rel, "0o664", f"{cfg['short']} approval authority")
        _verify_file(REPO_ROOT / rel, pin, f"{cfg['short']} approval authority")
    _verify_regular_mode(REPO_ROOT / cfg["validation_checkpoint_rel"], "0o664",
                         f"{cfg['short']} validation checkpoint")
    _verify_file(REPO_ROOT / cfg["validation_checkpoint_rel"], cfg["validation_checkpoint_pin"],
                 f"{cfg['short']} validation checkpoint")
    report_summary, report_doc = validate_report(route)
    _verify_candidate(route)
    normalized, review_doc, review_bytes = validate_review_input(route)
    target = REPO_ROOT / cfg["review_input_rel"]
    if os.path.lexists(target) or target.is_symlink():
        raise RuntimeError(f"refusing existing review input: {cfg['review_input_rel']}")
    parent = target.parent
    st = os.lstat(parent)
    if parent.is_symlink() or not stat.S_ISDIR(st.st_mode) \
            or oct(stat.S_IMODE(st.st_mode)) != "0o775":
        raise RuntimeError("review input parent missing/symlink/wrong mode")
    checkpoint = REPO_ROOT / cfg["checkpoint_rel"]
    if os.path.lexists(checkpoint) or checkpoint.is_symlink():
        raise RuntimeError(f"refusing existing checkpoint: {cfg['checkpoint_rel']}")
    pst = os.lstat(checkpoint.parent)
    if checkpoint.parent.is_symlink() or not stat.S_ISDIR(pst.st_mode) \
            or oct(stat.S_IMODE(pst.st_mode)) != "0o775":
        raise RuntimeError("checkpoint parent missing/symlink/wrong mode")
    guard = REPO_ROOT / cfg["guard_rel"]
    if os.path.lexists(guard) or guard.is_symlink():
        raise RuntimeError("DM022 guard unexpectedly present")
    preview = REPO_ROOT / cfg["preview_approval_rel"]
    if os.path.lexists(preview) or preview.is_symlink():
        raise RuntimeError("publication preview approval unexpectedly present")
    for other in ROUTES:
        ocfg = ROUTES[other]
        if os.path.lexists(REPO_ROOT / ocfg["guard_rel"]) or os.path.lexists(REPO_ROOT / ocfg["preview_approval_rel"]):
            raise RuntimeError("other route guard/preview approval unexpectedly present")
        if route == SP_ID:
            if os.path.lexists(REPO_ROOT / ocfg["checkpoint_rel"]) \
                    or os.path.lexists(REPO_ROOT / ocfg["review_input_rel"]):
                raise RuntimeError("route checkpoint/review input unexpectedly present before SP")
    for rel in (OLD_FAILED_W34_REPORT, W34_V02_REPORT, W34_V03_REPORT):
        if os.path.lexists(REPO_ROOT / rel):
            raise RuntimeError(f"old absent report slot unexpectedly present: {rel}")
    return {"state_bytes": state_bytes, "state": state, "normalized": normalized,
            "review_bytes": review_bytes, "review_doc": review_doc,
            "report": report_summary, "report_doc": report_doc}


def _write_exclusive(path, data, mode, label):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, int(mode, 8))
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise RuntimeError(f"short write {label}")
            off += n
    finally:
        os.close(fd)
    os.chmod(path, int(mode, 8))


def action_advance_stage(route):
    if pathlib.Path.cwd().resolve() != REPO_ROOT.resolve():
        raise RuntimeError("adapter cwd is not exact candidate-work")
    cfg = ROUTES[route]
    pre = _verify_preconditions(route)
    target = REPO_ROOT / cfg["review_input_rel"]
    _write_exclusive(target, pre["review_bytes"], cfg["review_input_mode"], "review input")
    _verify_regular_mode(target, cfg["review_input_mode"], "installed review input")
    if target.read_bytes() != pre["review_bytes"] or _sha(target.read_bytes()) != cfg["review_input_sha256"]:
        raise RuntimeError("installed review input readback mismatch")
    argv = [sys.executable, "-B", "-m", "scripts.survey_agent_control_v2",
            "--repo-root", str(REPO_ROOT), "--config", "config/survey-production-v2.json",
            "advance-stage", "--state", cfg["state_rel"]]
    for name in sorted(cfg["artifact_refs"]):
        argv.extend(["--artifact", f"{name}={cfg['artifact_refs'][name]['path']}"])
    argv.extend(["--reviews", cfg["review_input_rel"], "--summary", cfg["summary"]])
    env = os.environ.copy()
    env["PYTHONPATH"] = "."
    begin = _iso_utc_seconds(dt.datetime.now(dt.timezone.utc))
    proc = subprocess.run(argv, cwd=str(REPO_ROOT), env=env, capture_output=True,
                          text=False, check=False)
    end = _iso_utc_seconds(dt.datetime.now(dt.timezone.utc))
    expected_stdout = expected_cli_stdout_bytes(route)
    if proc.returncode != 0:
        raise RuntimeError(f"advance-stage CLI failed rc={proc.returncode} "
                           f"stdout={proc.stdout[:400]!r} stderr={proc.stderr[:400]!r}")
    if proc.stderr != b"":
        raise RuntimeError(f"advance-stage CLI wrote stderr bytes={len(proc.stderr)}")
    if proc.stdout != expected_stdout:
        raise RuntimeError("advance-stage CLI stdout differs from exact expected output")
    checkpoint_path = REPO_ROOT / cfg["checkpoint_rel"]
    state_path = REPO_ROOT / cfg["state_rel"]
    _verify_regular_mode(checkpoint_path, "0o664", "canonical checkpoint")
    _verify_regular_mode(state_path, "0o664", "post-State")
    cp_bytes = checkpoint_path.read_bytes()
    cp_doc = _load_json_strict(checkpoint_path, "canonical checkpoint")
    recorded_at = cp_doc.get("recorded_at")
    recorded_dt = _parse_utc_seconds(recorded_at)
    begin_dt = _parse_utc_seconds(begin)
    end_dt = _parse_utc_seconds(end)
    if not begin_dt <= recorded_dt <= end_dt:
        raise RuntimeError("checkpoint recorded_at outside actual advance CLI child UTC-second window")
    expected_cp = expected_checkpoint_bytes(route, recorded_at, pre["normalized"])
    if cp_bytes != expected_cp:
        raise RuntimeError("canonical checkpoint bytes differ from exact expected successor")
    state_bytes = state_path.read_bytes()
    expected_state = expected_state_bytes(route, pre["state_bytes"], recorded_at, cp_bytes)
    if state_bytes != expected_state:
        raise RuntimeError("post-State bytes differ from exact expected successor")
    post_doc = json.loads(state_bytes.decode("utf-8"))
    if cp_doc.get("checkpoints") != [] or cp_doc.get("from_state") != "VALIDATED_DRAFT" \
            or cp_doc.get("to_state") != "RELEASE_CANDIDATE" \
            or cp_doc.get("summary") != cfg["summary"]:
        raise RuntimeError("checkpoint fields mismatch")
    if post_doc.get("checkpoint_provenance") != pre["state"].get("checkpoint_provenance"):
        raise RuntimeError("validation provenance changed unexpectedly")
    if post_doc.get("machine_checkpoints") != pre["state"].get("machine_checkpoints"):
        raise RuntimeError("machine checkpoints changed unexpectedly")
    if post_doc.get("human_gates") != pre["state"].get("human_gates") \
            or post_doc.get("human_gate_provenance") != pre["state"].get("human_gate_provenance"):
        raise RuntimeError("Human gate fields changed unexpectedly")
    for rel in (OLD_FAILED_W34_REPORT, W34_V02_REPORT, W34_V03_REPORT):
        if os.path.lexists(REPO_ROOT / rel):
            raise RuntimeError(f"old absent report slot present after step: {rel}")
    for other in ROUTES:
        ocfg = ROUTES[other]
        for rel in (ocfg["guard_rel"], ocfg["preview_approval_rel"]):
            if os.path.lexists(REPO_ROOT / rel):
                raise RuntimeError(f"forbidden path present after step: {rel}")
    cp_sha = _sha(cp_bytes)
    state_sha = _sha(state_bytes)
    return {
        "status": f"{cfg['short']}_ADVANCE_STAGE_PASS",
        "route": cfg["short"],
        "issue_id": route,
        "review_input_rel": cfg["review_input_rel"],
        "review_input_sha256": cfg["review_input_sha256"],
        "review_input_bytes": cfg["review_input_bytes"],
        "advance_child_begin_utc": begin,
        "advance_child_end_utc": end,
        "checkpoint_rel": cfg["checkpoint_rel"],
        "checkpoint_recorded_at": recorded_at,
        "checkpoint_sha256": cp_sha,
        "state_rel": cfg["state_rel"],
        "state_sha256": state_sha,
        "cli_stdout_sha256": _sha(proc.stdout),
        "cli_stdout_bytes": len(proc.stdout),
        "cli_returncode": proc.returncode,
        "cli_stderr_bytes": len(proc.stderr),
        "outputs": {
            "review-input": {"path": cfg["review_input_rel"], "sha256": cfg["review_input_sha256"]},
            "checkpoint": {"path": cfg["checkpoint_rel"], "sha256": cp_sha},
            "state": {"path": cfg["state_rel"], "sha256": state_sha},
        },
    }


ACTIONS = {"advance-stage": action_advance_stage}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=sorted(ACTIONS))
    ap.add_argument("--route", required=True, choices=sorted(ROUTES))
    args = ap.parse_args()
    try:
        out = ACTIONS[args.action](args.route)
    except BaseException as exc:
        print(json.dumps({"status": "FAILED", "action": args.action, "route": args.route,
                          "error": f"{type(exc).__name__}: {exc}"}, indent=2),
              file=sys.stderr)
        return 1
    print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
