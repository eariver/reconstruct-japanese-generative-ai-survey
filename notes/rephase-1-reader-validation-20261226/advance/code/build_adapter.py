#!/usr/bin/env python3
"""Bounded external adapter for reader-validation normal advance-stage.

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
PACKET = WS / "notes/rephase-1-reader-validation-20261226"
ADVANCE_DIR = PACKET / "advance"
INPUTS_DIR = ADVANCE_DIR / "inputs"
REPO_ROOT = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
EXPECTED_COMMIT_SHA = "acde3d9f874bfe7e38babbbf38279c9b3049dcb8"
SP_ID = "SP-efficient-llm-2026"
W34_ID = "2026-W34"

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
        "profile_rel": f"sources/{SP_ID}/production-profile.json",
        "profile_pin": (13748, "aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45"),
        "profile_mode": "0o664",
        "state_rel": f"sources/{SP_ID}/production-state.json",
        "state_pin": (5623, "6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed"),
        "state_mode": "0o664",
        "before_state_file_rel": "notes/rephase-1-reader-validation-20261226/advance/inputs/SP-before-state.json",
        "before_state_file_pin": (5623, "6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed"),
        "review_input_file_rel": "notes/rephase-1-reader-validation-20261226/advance/inputs/SP-reviews.json",
        "review_input_file_pin": (974, "eaf288e5895fb74c57e572913920fce173123e460b6c58916dbc0f2ab41463a6"),
        "review_input_rel": f"sources/{SP_ID}/orchestration/v2/stage-reviews/reader-validation-advance-stage-SP.json",
        "review_input_bytes": 974,
        "review_input_sha256": "eaf288e5895fb74c57e572913920fce173123e460b6c58916dbc0f2ab41463a6",
        "review_input_mode": "0o664",
        "report_rel": f"sources/{SP_ID}/orchestration/v2/stage-validation/stage-validation-post-build-v2-SP.json",
        "report_pin": (2782, "6cbdf56e3ee9b8caa44bc4dae90a6d5ccf01f3bbedf0539bc2e18d0d96588b5b"),
        "artifact_refs": {
            "publication-pdf": {"path": "surveys/special/efficient-llm-2026/main.pdf", "bytes": 748333, "sha256": "347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93", "mode": "0o664"},
            "quality-regression-bundle": {"path": f"sources/{SP_ID}/publication/v2/quality-regression-bundle-v2.json", "bytes": 3531, "sha256": "6a53599fe88848836e480dac39251d52d8d5c2c8ce4ef4f33c18fd9df20f6a62", "mode": "0o664"},
            "reader-manuscript": {"path": f"sources/{SP_ID}/publication/v2/reader-manuscript-v2.json", "bytes": 20387, "sha256": "1561b7a1c4e128607cc5634fe2f1a815dfeb1597619fb0558219a05d3044100e", "mode": "0o664"},
            "reader-surface-gate": {"path": f"sources/{SP_ID}/publication/v2/reader-surface-gate-v2.json", "bytes": 7476, "sha256": "4a5019396d31373f6aabab8b36756c420451de3a51867adc4b9a577409417e7f", "mode": "0o664"},
            "semantic-review": {"path": f"sources/{SP_ID}/publication/v2/semantic-editorial-review-v2.json", "bytes": 32716, "sha256": "37d9bcd0330fa51eb16a2ba65753cc9217ab9e4262d7be232067ee1726ba5ad0", "mode": "0o664"},
            "validated-source": {"path": "surveys/special/efficient-llm-2026/main.tex", "bytes": 251038, "sha256": "be39d51810c060da3502fa4db4d85ac654ce76f6242177dfb9ca3f86b93680e3", "mode": "0o644"},
            "visual-review": {"path": f"sources/{SP_ID}/publication/v2/visual-review-v2.json", "bytes": 11970, "sha256": "ceded8aef5893ad82f92fd0347c47b25fb8acedf00ce32b4dc2ab3cfe303a0d0", "mode": "0o664"},
        },
        "contract": SP_CONTRACT,
        "orchestrator_version": "survey-production-core-v2/0.15-postintegration-transport-thematic",
        "checkpoint_rel": f"sources/{SP_ID}/orchestration/v2/checkpoints/DRAFT_COMPLETE.json",
        "guard_rel": f"sources/{SP_ID}/orchestration/v2/acceptance-revision.guard.json",
        "summary": "SP-efficient-llm-2026 DRAFT_COMPLETE->VALIDATED_DRAFT: normal advance-stage from actual post-build-v2 CORE_STAGE_CONTRACT report with seven exact artifacts; no Candidate, Preview, Human decision or publication action.",
        "expected_control": {"lifecycle_state": "VALIDATED_DRAFT", "next_action": "stage:publication-candidate", "terminal_reason": None},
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
        "profile_rel": f"sources/{W34_ID}/production-profile.json",
        "profile_pin": (2371, "2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1"),
        "profile_mode": "0o664",
        "state_rel": f"sources/{W34_ID}/production-state.json",
        "state_pin": (5467, "9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab"),
        "state_mode": "0o664",
        "before_state_file_rel": "notes/rephase-1-reader-validation-20261226/advance/inputs/W34-before-state.json",
        "before_state_file_pin": (5467, "9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab"),
        "review_input_file_rel": "notes/rephase-1-reader-validation-20261226/advance/inputs/W34-reviews.json",
        "review_input_file_pin": (937, "0b074a841817b740b5a9192b66186a329cdd1e72d194302e3f7673394092506f"),
        "review_input_rel": f"sources/{W34_ID}/orchestration/v2/stage-reviews/reader-validation-advance-stage-W34.json",
        "review_input_bytes": 937,
        "review_input_sha256": "0b074a841817b740b5a9192b66186a329cdd1e72d194302e3f7673394092506f",
        "review_input_mode": "0o664",
        "report_rel": f"sources/{W34_ID}/orchestration/v2/stage-validation/stage-validation-post-build-v2-W34.json",
        "report_pin": (2656, "fca07ec7c1ce9c71b7f9e1792b62985c8637f6784c318a14d186bd77cfcaa6eb"),
        "artifact_refs": {
            "publication-pdf": {"path": "surveys/weekly/2026-W34/main.pdf", "bytes": 380581, "sha256": "ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b", "mode": "0o664"},
            "quality-regression-bundle": {"path": f"sources/{W34_ID}/publication/v2/quality-regression-bundle-v2.json", "bytes": 2729, "sha256": "cde895e877660aabc154fece4a4b3d3163f548e3165dc71a29af88e193ace6b1", "mode": "0o664"},
            "reader-manuscript": {"path": f"sources/{W34_ID}/publication/v2/reader-manuscript-v2.json", "bytes": 18053, "sha256": "06cea6777da59bf855b2861347e05d9f171e3ee29370c3777f623fbcdd2ba5a7", "mode": "0o664"},
            "reader-surface-gate": {"path": f"sources/{W34_ID}/publication/v2/reader-surface-gate-v2.json", "bytes": 11899, "sha256": "b671d1d83de137e7957021b84fd596aa92a59537f046c85e6079a3a764bf65b2", "mode": "0o664"},
            "semantic-review": {"path": f"sources/{W34_ID}/publication/v2/semantic-editorial-review-v2.json", "bytes": 20508, "sha256": "66b41c5b8058ab633ff27faaa335194e6d912fa645f0e8b04370b6fb30650b0b", "mode": "0o664"},
            "validated-source": {"path": "surveys/weekly/2026-W34/main.tex", "bytes": 54260, "sha256": "72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19", "mode": "0o664"},
            "visual-review": {"path": f"sources/{W34_ID}/publication/v2/visual-review-v2.json", "bytes": 6623, "sha256": "2e8d74307a4f01625cb392d880498eddee16c07899f8e2fbffb8b0e4aa862203", "mode": "0o664"},
        },
        "contract": W34_CONTRACT,
        "orchestrator_version": "survey-production-core-v2/0.15-postintegration-transport-thematic",
        "checkpoint_rel": f"sources/{W34_ID}/orchestration/v2/checkpoints/DRAFT_COMPLETE.json",
        "guard_rel": f"sources/{W34_ID}/orchestration/v2/acceptance-revision.guard.json",
        "summary": "2026-W34 DRAFT_COMPLETE->VALIDATED_DRAFT: normal advance-stage from actual post-build-v2 CORE_STAGE_CONTRACT report with seven exact artifacts; no Candidate, Preview, Human decision or publication action.",
        "expected_control": {"lifecycle_state": "VALIDATED_DRAFT", "next_action": "stage:publication-candidate", "terminal_reason": None},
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
            or doc.get("from_state") != "DRAFT_COMPLETE" or doc.get("to_state") != "VALIDATED_DRAFT"
            or doc.get("production_state") != {"path": cfg["state_rel"], "sha256": cfg["state_pin"][1]}
            or doc.get("production_profile") != {"path": cfg["profile_rel"], "sha256": cfg["profile_pin"][1]}
            or doc.get("implementation_commit_sha") != EXPECTED_COMMIT_SHA
            or doc.get("contract") != cfg["contract"]
            or doc.get("artifacts") != _artifact_rows(cfg)):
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
    payload = {
        "schema_version": "2.0-rc1",
        "issue_id": route,
        "from_state": "DRAFT_COMPLETE",
        "to_state": "VALIDATED_DRAFT",
        "checkpoints": ["validation"],
        "recorded_at": recorded_at,
        "implementation": {
            "repository_commit_sha": EXPECTED_COMMIT_SHA,
            "orchestrator_version": cfg["orchestrator_version"],
        },
        "contract": {k: cfg["contract"][k] for k in contract_order},
        "artifacts": _artifact_rows(cfg),
        "reviews": normalized,
        "summary": cfg["summary"],
    }
    return (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def expected_state_bytes(route, before_bytes, recorded_at, checkpoint_bytes):
    cfg = ROUTES[route]
    state = json.loads(before_bytes.decode("utf-8"))
    updated = copy.deepcopy(state)
    updated["machine_checkpoints"]["validation"] = "passed"
    updated["checkpoint_provenance"]["validation"] = {
        "path": cfg["checkpoint_rel"], "sha256": _sha(checkpoint_bytes)}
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


def _verify_preconditions(route):
    cfg = ROUTES[route]
    audit = {"profile": None, "party": []}
    for rel_key, pin_key, mode_key in (("profile_rel", "profile_pin", "profile_mode"),
                                       ("state_rel", "state_pin", "state_mode")):
        p = REPO_ROOT / cfg[rel_key]
        _verify_regular_mode(p, cfg[mode_key], f"{cfg['short']} {rel_key}")
        _verify_file(p, cfg[pin_key], f"{cfg['short']} {rel_key}")
    state_path = REPO_ROOT / cfg["state_rel"]
    state_bytes = state_path.read_bytes()
    snapshot = _verify_file(WS / cfg["before_state_file_rel"], cfg["before_state_file_pin"],
                            f"{cfg['short']} before-state snapshot")
    if snapshot != state_bytes:
        raise RuntimeError("actual before-State bytes differ from prepared snapshot")
    state = json.loads(state_bytes.decode("utf-8"))
    if (state.get("lifecycle_state") != "DRAFT_COMPLETE"
            or state.get("next_action") != "stage:reader-publication-validation"
            or state.get("terminal_reason") is not None
            or state.get("machine_checkpoints", {}).get("validation") != "pending"
            or state.get("checkpoint_provenance", {}).get("validation") is not None
            or state.get("contract") != cfg["contract"]
            or state.get("profile") != {"path": cfg["profile_rel"], "sha256": cfg["profile_pin"][1]}):
        raise RuntimeError("pre-State basis mismatch")
    if state.get("human_gates") != {"architecture_review": "approved", "publication_preview": "pending"}:
        raise RuntimeError("pre-State Human gates mismatch")
    for rel, pin in cfg["approval_pins"].items():
        _verify_regular_mode(REPO_ROOT / rel, "0o664", f"{cfg['short']} approval authority")
        _verify_file(REPO_ROOT / rel, pin, f"{cfg['short']} approval authority")
    report_summary, report_doc = validate_report(route)
    for name, spec in cfg["artifact_refs"].items():
        p = REPO_ROOT / spec["path"]
        _verify_regular_mode(p, spec["mode"], f"{cfg['short']} artifact {name}")
        b = _verify_file(p, (spec["bytes"], spec["sha256"]), f"{cfg['short']} artifact {name}")
        if _sha(b) != spec["sha256"]:
            raise RuntimeError(f"artifact sha mismatch {name}")
    normalized, review_doc, review_bytes = validate_review_input(route)
    target = REPO_ROOT / cfg["review_input_rel"]
    if os.path.lexists(target) or target.is_symlink():
        raise RuntimeError(f"refusing existing review input: {cfg['review_input_rel']}")
    parent = target.parent
    if parent.is_symlink() or not parent.is_dir():
        raise RuntimeError("review input parent missing/symlink")
    checkpoint = REPO_ROOT / cfg["checkpoint_rel"]
    if os.path.lexists(checkpoint) or checkpoint.is_symlink():
        raise RuntimeError(f"refusing existing checkpoint: {cfg['checkpoint_rel']}")
    if checkpoint.parent.is_symlink() or not checkpoint.parent.is_dir():
        raise RuntimeError("checkpoint parent missing/symlink")
    guard = REPO_ROOT / cfg["guard_rel"]
    if os.path.lexists(guard) or guard.is_symlink():
        raise RuntimeError("DM022 guard unexpectedly present")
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
    _write_exclusive(target, pre["review_bytes"], cfg["review_input_mode"],
                     "review input")
    _verify_regular_mode(target, cfg["review_input_mode"], "installed review input")
    if target.read_bytes() != pre["review_bytes"] or _sha(target.read_bytes()) != cfg["review_input_sha256"]:
        raise RuntimeError("installed review input readback mismatch")
    argv = [sys.executable, "-B", "-m", "scripts.survey_agent_control_v2",
            "--repo-root", str(REPO_ROOT), "advance-stage",
            "--state", cfg["state_rel"]]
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
