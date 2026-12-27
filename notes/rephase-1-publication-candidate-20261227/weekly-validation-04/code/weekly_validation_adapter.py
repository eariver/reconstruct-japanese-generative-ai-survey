#!/usr/bin/env python3
"""Small external wrapper for one fresh W34 stage-validation CLI child.

Top-level imports are stdlib only; project modules are imported lazily inside
the action. The wrapper invokes the actual unmodified stage-validation CLI via
the normal module entrypoint with one publication-candidate artifact and an
execution-time UTC window, then verifies the fresh report and unchanged tree.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import inspect
import json
import os
import pathlib
import stat
import subprocess
import sys

WS = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
CANDIDATE = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
EXPECTED_COMMIT_SHA = "acde3d9f874bfe7e38babbbf38279c9b3049dcb8"
ORCHESTRATOR_VERSION = "survey-production-core-v2/0.15-postintegration-transport-thematic"
HISTORICAL_IMPLEMENTATION = "480823560c0c26ed2e5baa18e0e79a22b2839a27"
ISSUE = "2026-W34"
SHORT = "W34"
RESEARCH_PROFILE = "WEEKLY"
PUBLICATION_PROFILE = "WEEKLY_MAGAZINE"
PAGE_COUNT = 15
STATE_REL = "sources/2026-W34/production-state.json"
STATE_PIN = (5823, "196c3bf82e5ab24383498e5d37abeb3ed37a017cb0492c81d7ffa47d4f4a5083", "0o664")
PROFILE_REL = "sources/2026-W34/production-profile.json"
PROFILE_PIN = (2371, "2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1", "0o664")
CHECKPOINT_REL = "sources/2026-W34/orchestration/v2/checkpoints/DRAFT_COMPLETE.json"
CHECKPOINT_PIN = (3715, "8d0925ddea0e9953f0f4358a4236be76bbcc21d96e1043e0ecc9609b034dbfdc", "0o664")
CANDIDATE_REL = "sources/2026-W34/publication/v2/publication-candidate-v2.json"
CANDIDATE_PIN = (1506, "24dd3b1a87141be987472e7b06c193216d8c2dfd9abde1fb6e1ed60f6010da2c", "0o664")
CANDIDATE_SELF_SHA = "a7e56cf09b14712328849819d6c1501592ec761207b64a81e601f07c013016a9"
REPORT_REL = "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-weekly-validation-04-W34.json"
OLD_FAILED_REPORT_REL = "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-publication-candidate-W34.json"
V02_REPORT_REL = "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-weekly-validation-02-W34.json"
V03_REPORT_REL = "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-weekly-validation-03-W34.json"
VALIDATED_DRAFT_CHECKPOINT_REL = "sources/2026-W34/orchestration/v2/checkpoints/VALIDATED_DRAFT.json"
PREVIEW_APPROVAL_REL = "sources/2026-W34/gates/publication-preview-approval.json"
GUARD_REL = "sources/2026-W34/orchestration/v2/acceptance-revision.guard.json"
OLD_REPORT_RECORDED_AT = "2026-12-26T18:09:52Z"
SP_REPORT_RECORDED_AT = "2026-12-27T02:29:47Z"
CONFIG_REL = "config/survey-production-v2.json"
SOURCE_PINS = {
    "scripts/survey_publication_v2.py": (155658, "705bcee32557a634c229acbbb58c42d8b34babd90d331f442c158ed59a67482d", "0o664"),
    "scripts/survey_stage_validation_v2.py": (113110, "cd0fa5c8a6a0cf590fe01ce5e067936effef0a995241c5dedb8fd4229bf06c3c", "0o664"),
    "scripts/survey_production_v2.py": (58572, "cdc6474b3c46e42ba51559562f925a320f2b64aeefaa866602e218d7fc9052ce", "0o664"),
    "scripts/survey_reader_publication_v2.py": (51361, "2713eec45e55e6126ef8642d0890beacc2fcf56f36831b165f5143ea0212aabc", "0o664"),
    "scripts/survey_quality_v2.py": (14422, "9492deb010e0273a9b0c5b470b79de6f5fe2b906e4504bdcb67f7bf0add544b5", "0o664"),
    "scripts/survey_schema_v2.py": (12381, "fb246e5187436860db6c43026d7fa92cce12326b62facb5ba556f642fba30153", "0o664"),
    "scripts/survey_research_authority_v2.py": (309483, "fd788b7444e5c38988d9946eec2542e35c5b9671e1bfaf9cddac5420120e5bf1", "0o664"),
    CONFIG_REL: (19097, "95fe3c283f54b356c02ebcb4964eea02282c239c93d7c7e748f28001fb4d8dc8", "0o664"),
    "schemas/publication-candidate-v2.schema.json": (3301, "a3fe0bc8dc21f79668e7017914f1e14b8933e1fb1cd7826c3a6515e01b42ed59", "0o664"),
}
ARTIFACTS = {
    "publication-pdf": {"rel": "surveys/weekly/2026-W34/main.pdf", "bytes": 380581, "sha256": "ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b", "mode": "0o664"},
    "quality-regression-bundle": {"rel": "sources/2026-W34/publication/v2/quality-regression-bundle-v2.json", "bytes": 2729, "sha256": "cde895e877660aabc154fece4a4b3d3163f548e3165dc71a29af88e193ace6b1", "mode": "0o664"},
    "reader-manuscript": {"rel": "sources/2026-W34/publication/v2/reader-manuscript-v2.json", "bytes": 18053, "sha256": "06cea6777da59bf855b2861347e05d9f171e3ee29370c3777f623fbcdd2ba5a7", "mode": "0o664"},
    "reader-surface-gate": {"rel": "sources/2026-W34/publication/v2/reader-surface-gate-v2.json", "bytes": 11899, "sha256": "b671d1d83de137e7957021b84fd596aa92a59537f046c85e6079a3a764bf65b2", "mode": "0o664"},
    "semantic-review": {"rel": "sources/2026-W34/publication/v2/semantic-editorial-review-v2.json", "bytes": 20508, "sha256": "66b41c5b8058ab633ff27faaa335194e6d912fa645f0e8b04370b6fb30650b0b", "mode": "0o664"},
    "validated-source": {"rel": "surveys/weekly/2026-W34/main.tex", "bytes": 54260, "sha256": "72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19", "mode": "0o664"},
    "visual-review": {"rel": "sources/2026-W34/publication/v2/visual-review-v2.json", "bytes": 6623, "sha256": "2e8d74307a4f01625cb392d880498eddee16c07899f8e2fbffb8b0e4aa862203", "mode": "0o664"},
}
CLAUSE = {
    "pipeline_contract_version": "2.0-rc1",
    "pipeline_contract_sha256": "3adfbda22131eac4017ef867aef2ebb2f346f884731c4ea8343e9062392eabd5",
    "quality_contract_version": "2.0-rc1",
    "quality_contract_sha256": "b5b955d524fb438c0f1b2c9490bea1da2083e79028d67a55ca424bbfc20f2958",
}
CONTRACT = {
    **CLAUSE,
    "research_profile_version": "2.0-rc1",
    "research_profile_sha256": "666f8a064b190ffd35216e26d6fdf2dd0fa932cac7b1b0d6448e262ded77b9a8",
    "publication_profile_version": "2.0-rc1",
    "publication_profile_sha256": "99adff93ff443e02bdcce639ce5fc4d4c959ee45a804da70efc4277db57fdddb",
}
PREARCH_RECORD_PATH = "sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/checkpoint/record.json"
PREARCH_RECORD_SHA = "73ab28ea79da8bb13d7083d30eda7fa3188f060f0dbaa96a65e2407daae3ac48"
CANDIDATE_KEYS = {"schema_version", "issue_id", "publication_profile", "status", "reader_manuscript",
                  "source", "pdf", "quality_bundle", "semantic_review", "visual_review", "candidate_sha256"}
REPORT_KEYS = {"schema_version", "check_id", "status", "issue_id", "from_state", "to_state",
               "production_state", "production_profile", "implementation_commit_sha", "contract",
               "artifacts", "recorded_at"}


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _jdigest(obj):
    return _sha(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))


def _load_json_strict(data, label):
    def hook(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise RuntimeError(f"{label} duplicate key {k!r}")
            out[k] = v
        return out
    try:
        obj = json.loads(data.decode("utf-8"), object_pairs_hook=hook)
    except Exception as exc:
        raise RuntimeError(f"{label} invalid JSON: {exc}") from exc
    if not isinstance(obj, dict):
        raise RuntimeError(f"{label} not JSON object")
    return obj


def _verify_file(path, pin, label):
    p = pathlib.Path(path)
    try:
        st = os.lstat(p)
    except OSError as exc:
        raise RuntimeError(f"{label} missing/unreadable: {p}: {exc}") from exc
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise RuntimeError(f"{label} not regular nlink-1: {p}")
    if pin is not None and pin[2] is not None and oct(stat.S_IMODE(st.st_mode)) != pin[2]:
        raise RuntimeError(f"{label} mode mismatch: {oct(stat.S_IMODE(st.st_mode))} != {pin[2]}")
    b = p.read_bytes()
    if pin is not None and (len(b) != pin[0] or _sha(b) != pin[1]):
        raise RuntimeError(f"{label} pin mismatch: {p}")
    return b, st


def _require_absent(path, label):
    p = pathlib.Path(path)
    if os.path.lexists(p):
        raise RuntimeError(f"{label} must be absent: {p}")
    if p.parent.is_symlink() or not p.parent.is_dir():
        raise RuntimeError(f"{label} parent missing/symlink: {p.parent}")


def _iso_now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _parse_sec(value, label):
    if not isinstance(value, str) or not value.endswith("Z"):
        raise RuntimeError(f"{label} not UTC Z: {value!r}")
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception as exc:
        raise RuntimeError(f"{label} invalid timestamp {value!r}: {exc}") from exc
    canonical = parsed.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    if canonical != value:
        raise RuntimeError(f"{label} not canonical UTC seconds: {value!r}")
    return parsed


def _core():
    if str(CANDIDATE) not in sys.path:
        sys.path.insert(0, str(CANDIDATE))
    from scripts import survey_production_v2 as core
    if pathlib.Path(core.__file__).resolve() != (CANDIDATE / "scripts/survey_production_v2.py").resolve():
        raise RuntimeError("survey_production_v2 module path mismatch")
    return core


def _artifact_ref(name):
    a = ARTIFACTS[name]
    return {"path": a["rel"], "sha256": a["sha256"], "byte_count": a["bytes"]}


def _verify_sources():
    for rel, pin in SOURCE_PINS.items():
        _verify_file(CANDIDATE / rel, pin, f"runtime source {rel}")


def _verify_candidate():
    cand_path = CANDIDATE / CANDIDATE_REL
    cand_b, cand_st = _verify_file(cand_path, CANDIDATE_PIN, "W34 candidate")
    cand = _load_json_strict(cand_b, "W34 candidate")
    if set(cand) != CANDIDATE_KEYS:
        raise RuntimeError("candidate keys mismatch")
    if (cand.get("schema_version") != "2.0-rc1" or cand.get("issue_id") != ISSUE
            or cand.get("publication_profile") != PUBLICATION_PROFILE
            or cand.get("status") != "READY_FOR_PUBLICATION_PREVIEW"):
        raise RuntimeError("candidate fixed fields mismatch")
    expected_refs = {
        "reader_manuscript": _artifact_ref("reader-manuscript"),
        "source": _artifact_ref("validated-source"),
        "pdf": {"storage": "REPOSITORY_FILE", **_artifact_ref("publication-pdf"),
                "page_count": PAGE_COUNT, "actions_artifact": None},
        "quality_bundle": _artifact_ref("quality-regression-bundle"),
        "semantic_review": _artifact_ref("semantic-review"),
        "visual_review": _artifact_ref("visual-review"),
    }
    for k, v in expected_refs.items():
        if cand.get(k) != v:
            raise RuntimeError(f"candidate {k} authority mismatch")
    base = {k: v for k, v in cand.items() if k != "candidate_sha256"}
    if cand.get("candidate_sha256") != CANDIDATE_SELF_SHA or cand.get("candidate_sha256") != _jdigest(base):
        raise RuntimeError("candidate internal self digest mismatch")
    if cand.get("candidate_sha256") == _sha(cand_b):
        raise RuntimeError("candidate file sha equals self digest")
    return _sha(cand_b), cand_st


def _verify_state():
    state_b, _ = _verify_file(CANDIDATE / STATE_REL, STATE_PIN, "W34 state")
    state = _load_json_strict(state_b, "W34 state")
    if (state.get("schema_version") != "2.0-rc1" or state.get("issue_id") != ISSUE
            or state.get("research_profile") != RESEARCH_PROFILE
            or state.get("publication_profile") != PUBLICATION_PROFILE):
        raise RuntimeError("state identity mismatch")
    if (state.get("lifecycle_state") != "VALIDATED_DRAFT"
            or state.get("next_action") != "stage:publication-candidate"
            or state.get("terminal_reason") is not None):
        raise RuntimeError("state transition fields mismatch")
    if state.get("implementation", {}).get("repository_commit_sha") != HISTORICAL_IMPLEMENTATION:
        raise RuntimeError("state historical implementation mismatch")
    if state.get("profile") != {"path": PROFILE_REL, "sha256": PROFILE_PIN[1]}:
        raise RuntimeError("state profile ref mismatch")
    if state.get("contract") != CONTRACT:
        raise RuntimeError("state contract mismatch")
    if state.get("human_gates") != {"architecture_review": "approved", "publication_preview": "pending"}:
        raise RuntimeError("state human gates mismatch")
    if state.get("publication_revalidation_provenance") is not None:
        raise RuntimeError("publication_revalidation_provenance not null")
    prov = state.get("checkpoint_provenance", {})
    if prov.get("validation") != {"path": CHECKPOINT_REL, "sha256": CHECKPOINT_PIN[1]}:
        raise RuntimeError("validation provenance mismatch")
    for k in ("evidence", "materiality", "completeness"):
        if prov.get(k) != {"path": PREARCH_RECORD_PATH, "sha256": PREARCH_RECORD_SHA}:
            raise RuntimeError(f"PREARCH {k} provenance mismatch")
    if prov.get("publication_preview") is not None:
        raise RuntimeError("publication_preview provenance not null")
    hist = state.get("history")
    expected_last = {"from": "DRAFT_COMPLETE", "to": "VALIDATED_DRAFT",
                     "recorded_at": "2026-12-26T18:43:42Z", "repository_commit_sha": EXPECTED_COMMIT_SHA}
    if not isinstance(hist, list) or len(hist) != 8 or hist[-1] != expected_last:
        raise RuntimeError("state history mismatch")
    mc = state.get("machine_checkpoints", {})
    if (mc.get("validation") != "passed" or mc.get("publication_preview") != "pending"
            or mc.get("freeze") != "pending" or mc.get("release") != "pending"):
        raise RuntimeError("state machine checkpoints mismatch")
    return state


def _verify_route_baseline():
    _verify_sources()
    _verify_file(CANDIDATE / PROFILE_REL, PROFILE_PIN, "W34 profile")
    _verify_file(CANDIDATE / CHECKPOINT_REL, CHECKPOINT_PIN, "W34 DRAFT_COMPLETE checkpoint")
    for name, spec in ARTIFACTS.items():
        _verify_file(CANDIDATE / spec["rel"], (spec["bytes"], spec["sha256"], spec["mode"]), f"W34 {name}")
    _verify_state()
    _verify_candidate()
    _require_absent(CANDIDATE / REPORT_REL, "fresh W34 stage report")
    _require_absent(CANDIDATE / OLD_FAILED_REPORT_REL, "old failed W34 stage report")
    _require_absent(CANDIDATE / V02_REPORT_REL, "unexecuted weekly-validation-02 report")
    _require_absent(CANDIDATE / V03_REPORT_REL, "failed-before-child weekly-validation-03 report")
    _require_absent(CANDIDATE / VALIDATED_DRAFT_CHECKPOINT_REL, "VALIDATED_DRAFT checkpoint")
    _require_absent(CANDIDATE / PREVIEW_APPROVAL_REL, "publication-preview approval")
    _require_absent(CANDIDATE / GUARD_REL, "DM022 guard")


def _verify_forbidden_absences():
    _require_absent(CANDIDATE / OLD_FAILED_REPORT_REL, "old failed W34 stage report")
    _require_absent(CANDIDATE / V02_REPORT_REL, "unexecuted weekly-validation-02 report")
    _require_absent(CANDIDATE / V03_REPORT_REL, "failed-before-child weekly-validation-03 report")
    _require_absent(CANDIDATE / VALIDATED_DRAFT_CHECKPOINT_REL, "VALIDATED_DRAFT checkpoint")
    _require_absent(CANDIDATE / PREVIEW_APPROVAL_REL, "publication-preview approval")
    _require_absent(CANDIDATE / GUARD_REL, "DM022 guard")


def action_run_stage_validation(_route):
    if pathlib.Path.cwd().resolve() != CANDIDATE.resolve():
        raise RuntimeError("adapter cwd is not exact candidate-work")
    _verify_route_baseline()
    _core()
    from scripts import survey_publication_v2 as pub
    if pathlib.Path(pub.__file__).resolve() != (CANDIDATE / "scripts/survey_publication_v2.py").resolve():
        raise RuntimeError("survey_publication_v2 module path mismatch")
    if list(inspect.signature(pub.validate_candidate).parameters) != ["repo_root", "path", "issue_id", "expected_proof_ref"]:
        raise RuntimeError("validate_candidate signature mismatch")
    cand_path = CANDIDATE / CANDIDATE_REL
    payload = pub.validate_candidate(CANDIDATE, cand_path, issue_id=ISSUE)
    if payload.get("candidate_sha256") != CANDIDATE_SELF_SHA:
        raise RuntimeError("validated candidate self digest mismatch")
    candidate_file_sha, _ = _verify_candidate()
    report_path = CANDIDATE / REPORT_REL
    _require_absent(report_path, "fresh W34 stage report")
    if report_path.parent.is_symlink() or not report_path.parent.is_dir():
        raise RuntimeError("fresh report parent missing/symlink")

    argv = [
        sys.executable, "-B", "-m", "scripts.survey_stage_validation_v2",
        "--repo-root", str(CANDIDATE),
        "--config", CONFIG_REL,
        "--state", STATE_REL,
        "--artifact", f"publication-candidate={CANDIDATE_REL}",
        "--output", REPORT_REL,
    ]
    env = os.environ.copy()
    env["PYTHONPATH"] = "."
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    begin = _iso_now()
    proc = subprocess.run(argv, cwd=str(CANDIDATE), env=env, capture_output=True, text=True, check=False)
    end = _iso_now()
    if proc.returncode != 0:
        raise RuntimeError(f"stage_validation CLI failed rc={proc.returncode} stdout={proc.stdout!r} stderr={proc.stderr!r}")
    expected_stdout = str((CANDIDATE / REPORT_REL).resolve())
    if proc.stdout != expected_stdout + "\n" or proc.stderr != "":
        raise RuntimeError(f"stage_validation CLI output mismatch stdout={proc.stdout!r} stderr={proc.stderr!r}")
    report_b, report_st = _verify_file(report_path, None, "fresh W34 stage report")
    if oct(stat.S_IMODE(report_st.st_mode)) != "0o664" or report_st.st_nlink != 1:
        raise RuntimeError("fresh W34 stage report mode/nlink mismatch")
    report = _load_json_strict(report_b, "fresh W34 stage report")
    if set(report) != REPORT_KEYS:
        raise RuntimeError("fresh W34 stage report keys mismatch")
    if (report.get("schema_version") != "2.0-rc1" or report.get("check_id") != "CORE_STAGE_CONTRACT"
            or report.get("status") != "PASS" or report.get("issue_id") != ISSUE
            or report.get("from_state") != "VALIDATED_DRAFT" or report.get("to_state") != "RELEASE_CANDIDATE"):
        raise RuntimeError("fresh W34 stage report identity/transition mismatch")
    if report.get("production_state") != {"path": STATE_REL, "sha256": STATE_PIN[1]}:
        raise RuntimeError("fresh W34 stage report production_state mismatch")
    if report.get("production_profile") != {"path": PROFILE_REL, "sha256": PROFILE_PIN[1]}:
        raise RuntimeError("fresh W34 stage report production_profile mismatch")
    if report.get("implementation_commit_sha") != EXPECTED_COMMIT_SHA:
        raise RuntimeError("fresh W34 stage report implementation mismatch")
    if report.get("contract") != CONTRACT:
        raise RuntimeError("fresh W34 stage report contract mismatch")
    expected_artifacts = [{"name": "publication-candidate", "path": CANDIDATE_REL, "sha256": candidate_file_sha}]
    if report.get("artifacts") != expected_artifacts:
        raise RuntimeError("fresh W34 stage report artifact refs mismatch")
    rec_dt = _parse_sec(report.get("recorded_at"), "fresh W34 report recorded_at")
    begin_dt = _parse_sec(begin, "stage child begin")
    end_dt = _parse_sec(end, "stage child end")
    if not begin_dt <= rec_dt <= end_dt:
        raise RuntimeError("fresh W34 report recorded_at outside actual stage child begin/end window")
    if report.get("recorded_at") in (OLD_REPORT_RECORDED_AT, SP_REPORT_RECORDED_AT):
        raise RuntimeError("fresh W34 report recorded_at equals a fixed prior report time")
    _verify_forbidden_absences()
    _verify_file(CANDIDATE / STATE_REL, STATE_PIN, "W34 state after stage validation")
    payload2 = pub.validate_candidate(CANDIDATE, cand_path, issue_id=ISSUE)
    if payload2 != payload or payload2.get("candidate_sha256") != CANDIDATE_SELF_SHA:
        raise RuntimeError("candidate changed during stage validation")
    _verify_file(cand_path, CANDIDATE_PIN, "W34 candidate unchanged after stage validation")
    file_sha = _sha(report_b)
    return {
        "status": "W34_STAGE_VALIDATION_PASS",
        "route": SHORT,
        "issue_id": ISSUE,
        "report_recorded_at": report["recorded_at"],
        "stage_child_begin_utc": begin,
        "stage_child_end_utc": end,
        "from_state": "VALIDATED_DRAFT",
        "to_state": "RELEASE_CANDIDATE",
        "check_id": "CORE_STAGE_CONTRACT",
        "implementation_commit_sha": EXPECTED_COMMIT_SHA,
        "artifact_names": ["publication-candidate"],
        "file_sha256": file_sha,
        "guard_absent": True,
        "state_unchanged": True,
        "outputs": {"report": {"path": REPORT_REL, "sha256": file_sha}},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["run-stage-validation"])
    ap.add_argument("--route", required=True, choices=[ISSUE])
    args = ap.parse_args()
    try:
        out = action_run_stage_validation(args.route)
    except BaseException as exc:
        print(json.dumps({"status": "FAILED", "action": args.action, "route": args.route,
                          "error": f"{type(exc).__name__}: {exc}"}, indent=2), file=sys.stderr)
        return 1
    print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
