#!/usr/bin/env python3
"""Bounded external adapter for publication-candidate build and stage validation.

Top-level imports are stdlib only; project modules are imported lazily inside
actions. This adapter never invokes Git itself (the normal stage-validation
CLI performs its own required commit lookup), never changes State, and never
gives a Gate/Preview decision.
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
CANDIDATE_STATUS = "READY_FOR_PUBLICATION_PREVIEW"

SOURCE_PINS = {
    "scripts/survey_publication_v2.py": (
        155658, "705bcee32557a634c229acbbb58c42d8b34babd90d331f442c158ed59a67482d", "0o664",
    ),
    "scripts/survey_stage_validation_v2.py": (
        113110, "cd0fa5c8a6a0cf590fe01ce5e067936effef0a995241c5dedb8fd4229bf06c3c", "0o664",
    ),
    "scripts/survey_production_v2.py": (
        58572, "cdc6474b3c46e42ba51559562f925a320f2b64aeefaa866602e218d7fc9052ce", "0o664",
    ),
    "scripts/survey_reader_publication_v2.py": (
        51361, "2713eec45e55e6126ef8642d0890beacc2fcf56f36831b165f5143ea0212aabc", "0o664",
    ),
    "scripts/survey_quality_v2.py": (
        14422, "9492deb010e0273a9b0c5b470b79de6f5fe2b906e4504bdcb67f7bf0add544b5", "0o664",
    ),
    "scripts/survey_schema_v2.py": (
        12381, "fb246e5187436860db6c43026d7fa92cce12326b62facb5ba556f642fba30153", "0o664",
    ),
    "scripts/survey_research_authority_v2.py": (
        309483, "fd788b7444e5c38988d9946eec2542e35c5b9671e1bfaf9cddac5420120e5bf1", "0o664",
    ),
    "config/survey-production-v2.json": (
        19097, "95fe3c283f54b356c02ebcb4964eea02282c239c93d7c7e748f28001fb4d8dc8", "0o664",
    ),
    "schemas/publication-candidate-v2.schema.json": (
        3301, "a3fe0bc8dc21f79668e7017914f1e14b8933e1fb1cd7826c3a6515e01b42ed59", "0o664",
    ),
}
CONFIG_REL = "config/survey-production-v2.json"

CLAUSE = {
    "pipeline_contract_version": "2.0-rc1",
    "pipeline_contract_sha256": "3adfbda22131eac4017ef867aef2ebb2f346f884731c4ea8343e9062392eabd5",
    "quality_contract_version": "2.0-rc1",
    "quality_contract_sha256": "b5b955d524fb438c0f1b2c9490bea1da2083e79028d67a55ca424bbfc20f2958",
}

ROUTES = {
    "SP-efficient-llm-2026": {
        "short": "SP",
        "research_profile": "THEMATIC",
        "publication_profile": "LONGFORM_SPECIAL",
        "page_count": 65,
        "source_root": "sources/SP-efficient-llm-2026",
        "survey_root": "surveys/special/efficient-llm-2026",
        "state_rel": "sources/SP-efficient-llm-2026/production-state.json",
        "state_pin": (5992, "a3c06fe2262f12a095a9f818b39fec846b99e376757b58ba5b11bf191390d63f", "0o664"),
        "state_pre_sha": "6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed",
        "profile_rel": "sources/SP-efficient-llm-2026/production-profile.json",
        "profile_pin": (13748, "aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45", "0o664"),
        "checkpoint_rel": "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/DRAFT_COMPLETE.json",
        "checkpoint_pin": (3865, "ca2fcb24be66ad65077356e609d8f013089ec3f3793c9f45a9c4772d5e9601ea", "0o664"),
        "checkpoint_recorded_at": "2026-12-26T18:41:50Z",
        "old_report_rel": "sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-post-build-v2-SP.json",
        "old_report_pin": (2782, "6cbdf56e3ee9b8caa44bc4dae90a6d5ccf01f3bbedf0539bc2e18d0d96588b5b", "0o664"),
        "old_report_recorded_at": "2026-12-26T17:55:57Z",
        "pre_tex_review_rel": "sources/SP-efficient-llm-2026/publication/v2/reader-surface-semantic-review-v2.json",
        "pre_tex_review_pin": (24467, "b4e26a0e70e93428a9625c3b47c9006fd6e7936f2ec4c1ae339edd6e289176f1", "0o664"),
        "pre_tex_surface_rel": "sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json",
        "pre_tex_surface_pin": (256796, "28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411", "0o644"),
        "receipt_rel": "sources/SP-efficient-llm-2026/publication/v2/validated-source-manifest.json",
        "receipt_pin": (83597, "e3980a5a3a7ea234ab61dbc48da58faa9d8a05e858f460c6062035c800f8ee40", "0o644"),
        "architecture_rel": "sources/SP-efficient-llm-2026/architecture-v2.json",
        "architecture_pin": (33219, "4af84ab37d60145407adf393a519077aeb5debaea33f0f8305fda636a858396c", "0o664"),
        "approval_rel": "sources/SP-efficient-llm-2026/gates/architecture-approval.json",
        "approval_pin": (700, "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54", "0o664"),
        "candidate_rel": "sources/SP-efficient-llm-2026/publication/v2/publication-candidate-v2.json",
        "validated_draft_checkpoint_rel": "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/VALIDATED_DRAFT.json",
        "preview_approval_rel": "sources/SP-efficient-llm-2026/gates/publication-preview-approval.json",
        "guard_rel": "sources/SP-efficient-llm-2026/orchestration/v2/acceptance-revision.guard.json",
        "report_rel": "sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-publication-candidate-SP.json",
        "artifacts": {
            "publication-pdf": {
                "rel": "surveys/special/efficient-llm-2026/main.pdf",
                "bytes": 748333, "sha256": "347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93", "mode": "0o664",
            },
            "quality-regression-bundle": {
                "rel": "sources/SP-efficient-llm-2026/publication/v2/quality-regression-bundle-v2.json",
                "bytes": 3531, "sha256": "6a53599fe88848836e480dac39251d52d8d5c2c8ce4ef4f33c18fd9df20f6a62", "mode": "0o664",
            },
            "reader-manuscript": {
                "rel": "sources/SP-efficient-llm-2026/publication/v2/reader-manuscript-v2.json",
                "bytes": 20387, "sha256": "1561b7a1c4e128607cc5634fe2f1a815dfeb1597619fb0558219a05d3044100e", "mode": "0o664",
            },
            "reader-surface-gate": {
                "rel": "sources/SP-efficient-llm-2026/publication/v2/reader-surface-gate-v2.json",
                "bytes": 7476, "sha256": "4a5019396d31373f6aabab8b36756c420451de3a51867adc4b9a577409417e7f", "mode": "0o664",
            },
            "semantic-review": {
                "rel": "sources/SP-efficient-llm-2026/publication/v2/semantic-editorial-review-v2.json",
                "bytes": 32716, "sha256": "37d9bcd0330fa51eb16a2ba65753cc9217ab9e4262d7be232067ee1726ba5ad0", "mode": "0o664",
            },
            "validated-source": {
                "rel": "surveys/special/efficient-llm-2026/main.tex",
                "bytes": 251038, "sha256": "be39d51810c060da3502fa4db4d85ac654ce76f6242177dfb9ca3f86b93680e3", "mode": "0o644",
            },
            "visual-review": {
                "rel": "sources/SP-efficient-llm-2026/publication/v2/visual-review-v2.json",
                "bytes": 11970, "sha256": "ceded8aef5893ad82f92fd0347c47b25fb8acedf00ce32b4dc2ab3cfe303a0d0", "mode": "0o664",
            },
        },
        "contract": {
            **CLAUSE,
            "research_profile_version": "2.0-rc1",
            "research_profile_sha256": "0f575e6d97caec72b2bf8b7f6b78a562d97ca67b2071193417b968ba3d73e6e8",
            "publication_profile_version": "2.0-rc1",
            "publication_profile_sha256": "a6859559dd1b9d42ab8fb4402b74b7bdd8611dbe65c8e02a7b022b545c20f4eb",
        },
        "prearch_record_path": "sources/SP-efficient-llm-2026/research/v2/acceptance-revisions/sp-repaired-20261112-r2/checkpoint/record.json",
        "prearch_record_sha": "2a528ed533010da6acc9efaef0e24fb59be62417724b00919e0c2f6983fec9f5",
    },
    "2026-W34": {
        "short": "W34",
        "research_profile": "WEEKLY",
        "publication_profile": "WEEKLY_MAGAZINE",
        "page_count": 15,
        "source_root": "sources/2026-W34",
        "survey_root": "surveys/weekly/2026-W34",
        "state_rel": "sources/2026-W34/production-state.json",
        "state_pin": (5823, "196c3bf82e5ab24383498e5d37abeb3ed37a017cb0492c81d7ffa47d4f4a5083", "0o664"),
        "state_pre_sha": "9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab",
        "profile_rel": "sources/2026-W34/production-profile.json",
        "profile_pin": (2371, "2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1", "0o664"),
        "checkpoint_rel": "sources/2026-W34/orchestration/v2/checkpoints/DRAFT_COMPLETE.json",
        "checkpoint_pin": (3715, "8d0925ddea0e9953f0f4358a4236be76bbcc21d96e1043e0ecc9609b034dbfdc", "0o664"),
        "checkpoint_recorded_at": "2026-12-26T18:43:42Z",
        "old_report_rel": "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-post-build-v2-W34.json",
        "old_report_pin": (2656, "fca07ec7c1ce9c71b7f9e1792b62985c8637f6784c318a14d186bd77cfcaa6eb", "0o664"),
        "old_report_recorded_at": "2026-12-26T18:09:52Z",
        "pre_tex_review_rel": "sources/2026-W34/publication/v2/reader-surface-semantic-review-v2.json",
        "pre_tex_review_pin": (20769, "f2e97dc28c93e819d552f4e37e0e54a1a934bd3df8372ebd437c59565141a195", "0o664"),
        "pre_tex_surface_rel": "sources/2026-W34/publication/v2/reader-surface-input-v2.json",
        "pre_tex_surface_pin": (101135, "f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a", "0o664"),
        "receipt_rel": "sources/2026-W34/publication/v2/validated-source-manifest.json",
        "receipt_pin": (171490, "fe6eec1a0f2faea532c30d54a4870a02b77e97328857c30bc9364fef7d7a5b1c", "0o664"),
        "architecture_rel": "sources/2026-W34/architecture-v2.json",
        "architecture_pin": (24447, "9a76294ef05688c11fa6e114e96c98723e47c418522998ce835385c12a595615", "0o664"),
        "approval_rel": "sources/2026-W34/gates/architecture-approval.json",
        "approval_pin": (674, "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065", "0o664"),
        "candidate_rel": "sources/2026-W34/publication/v2/publication-candidate-v2.json",
        "validated_draft_checkpoint_rel": "sources/2026-W34/orchestration/v2/checkpoints/VALIDATED_DRAFT.json",
        "preview_approval_rel": "sources/2026-W34/gates/publication-preview-approval.json",
        "guard_rel": "sources/2026-W34/orchestration/v2/acceptance-revision.guard.json",
        "report_rel": "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-publication-candidate-W34.json",
        "artifacts": {
            "publication-pdf": {
                "rel": "surveys/weekly/2026-W34/main.pdf",
                "bytes": 380581, "sha256": "ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b", "mode": "0o664",
            },
            "quality-regression-bundle": {
                "rel": "sources/2026-W34/publication/v2/quality-regression-bundle-v2.json",
                "bytes": 2729, "sha256": "cde895e877660aabc154fece4a4b3d3163f548e3165dc71a29af88e193ace6b1", "mode": "0o664",
            },
            "reader-manuscript": {
                "rel": "sources/2026-W34/publication/v2/reader-manuscript-v2.json",
                "bytes": 18053, "sha256": "06cea6777da59bf855b2861347e05d9f171e3ee29370c3777f623fbcdd2ba5a7", "mode": "0o664",
            },
            "reader-surface-gate": {
                "rel": "sources/2026-W34/publication/v2/reader-surface-gate-v2.json",
                "bytes": 11899, "sha256": "b671d1d83de137e7957021b84fd596aa92a59537f046c85e6079a3a764bf65b2", "mode": "0o664",
            },
            "semantic-review": {
                "rel": "sources/2026-W34/publication/v2/semantic-editorial-review-v2.json",
                "bytes": 20508, "sha256": "66b41c5b8058ab633ff27faaa335194e6d912fa645f0e8b04370b6fb30650b0b", "mode": "0o664",
            },
            "validated-source": {
                "rel": "surveys/weekly/2026-W34/main.tex",
                "bytes": 54260, "sha256": "72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19", "mode": "0o664",
            },
            "visual-review": {
                "rel": "sources/2026-W34/publication/v2/visual-review-v2.json",
                "bytes": 6623, "sha256": "2e8d74307a4f01625cb392d880498eddee16c07899f8e2fbffb8b0e4aa862203", "mode": "0o664",
            },
        },
        "contract": {
            **CLAUSE,
            "research_profile_version": "2.0-rc1",
            "research_profile_sha256": "666f8a064b190ffd35216e26d6fdf2dd0fa932cac7b1b0d6448e262ded77b9a8",
            "publication_profile_version": "2.0-rc1",
            "publication_profile_sha256": "99adff93ff443e02bdcce639ce5fc4d4c959ee45a804da70efc4277db57fdddb",
        },
        "prearch_record_path": "sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/checkpoint/record.json",
        "prearch_record_sha": "73ab28ea79da8bb13d7083d30eda7fa3188f060f0dbaa96a65e2407daae3ac48",
    },
}

CANDIDATE_KEYS = (
    "schema_version", "issue_id", "publication_profile", "status", "reader_manuscript",
    "source", "pdf", "quality_bundle", "semantic_review", "visual_review", "candidate_sha256",
)
REPORT_KEYS = (
    "schema_version", "check_id", "status", "issue_id", "from_state", "to_state",
    "production_state", "production_profile", "implementation_commit_sha", "contract",
    "artifacts", "recorded_at",
)
CHECKPOINT_REVIEW_KEYS = {"check_id", "kind", "status", "executor", "evidence", "result"}
CHECK_KEYS = {"check_id", "status", "detail", "evidence_locations"}


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _jdigest(obj):
    return _sha(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))


def _load_json_strict_bytes(data, label):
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
        raise RuntimeError(f"{label} not a JSON object")
    return obj


def _mode(st):
    return oct(stat.S_IMODE(st.st_mode))


def _verify_file(path, pin, label):
    p = pathlib.Path(path)
    try:
        st = os.lstat(p)
    except OSError as exc:
        raise RuntimeError(f"{label} missing/unreadable: {p}: {exc}") from exc
    if stat.S_ISLNK(st.st_mode):
        raise RuntimeError(f"{label} is a symlink: {p}")
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise RuntimeError(f"{label} not regular nlink-1: {p}")
    if pin is not None and len(pin) >= 3 and pin[2] is not None and _mode(st) != pin[2]:
        raise RuntimeError(f"{label} mode mismatch: {_mode(st)} != {pin[2]}")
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


def _require_regular_dir(path, label):
    p = pathlib.Path(path)
    st = os.lstat(p)
    if not stat.S_ISDIR(st.st_mode) or stat.S_ISLNK(st.st_mode) or _mode(st) != "0o775":
        raise RuntimeError(f"{label} parent not regular 0o775 dir: {p}")


def _check_cwd():
    if pathlib.Path.cwd().resolve() != CANDIDATE.resolve():
        raise RuntimeError("adapter cwd is not exact candidate-work")


def _iso_now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _parse_utc_seconds(value, label):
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


def _verify_sources():
    for rel, pin in SOURCE_PINS.items():
        _verify_file(CANDIDATE / rel, pin, f"runtime source {rel}")


def _core():
    if str(CANDIDATE) not in sys.path:
        sys.path.insert(0, str(CANDIDATE))
    from scripts import survey_production_v2 as core
    expected = (CANDIDATE / "scripts/survey_production_v2.py").resolve()
    if pathlib.Path(core.__file__).resolve() != expected:
        raise RuntimeError("survey_production_v2 module path mismatch")
    return core


def _load_module_source(rel, pin, label):
    b, _ = _verify_file(CANDIDATE / rel, pin, label)
    if _sha(b) != pin[1]:
        raise RuntimeError(f"{label} source pin mismatch")
    return b


def _artifact_ref(cfg, name):
    a = cfg["artifacts"][name]
    return {"path": a["rel"], "sha256": a["sha256"], "byte_count": a["bytes"]}


def _artifact_rows(cfg):
    return [
        {"name": name, "path": cfg["artifacts"][name]["rel"], "sha256": cfg["artifacts"][name]["sha256"]}
        for name in sorted(cfg["artifacts"])
    ]


def _verify_review_doc(cfg, route, name, kind, b):
    doc = _load_json_strict_bytes(b, f"{cfg['short']} {name}")
    if doc.get("issue_id") != route or doc.get("publication_profile") != cfg["publication_profile"]:
        raise RuntimeError(f"{cfg['short']} {name} identity/profile mismatch")
    if doc.get("status") != "PASSED" or doc.get("review_kind") != kind:
        raise RuntimeError(f"{cfg['short']} {name} status/kind mismatch")
    if doc.get("page_count") != cfg["page_count"]:
        raise RuntimeError(f"{cfg['short']} {name} page_count mismatch")
    if doc.get("source") != _artifact_ref(cfg, "validated-source"):
        raise RuntimeError(f"{cfg['short']} {name} source ref mismatch")
    if doc.get("pdf") != _artifact_ref(cfg, "publication-pdf"):
        raise RuntimeError(f"{cfg['short']} {name} pdf ref mismatch")
    expected_manuscript = {"path": cfg["artifacts"]["reader-manuscript"]["rel"],
                           "sha256": cfg["artifacts"]["reader-manuscript"]["sha256"]}
    if doc.get("reader_manuscript") != expected_manuscript:
        raise RuntimeError(f"{cfg['short']} {name} manuscript ref mismatch")
    checks = doc.get("checks")
    if not isinstance(checks, list) or not checks:
        raise RuntimeError(f"{cfg['short']} {name} checks missing")
    for row in checks:
        if not isinstance(row, dict) or set(row) != CHECK_KEYS or row.get("status") != "PASS":
            raise RuntimeError(f"{cfg['short']} {name} check row invalid")
    if doc.get("review_sha256") != _jdigest({k: v for k, v in doc.items() if k != "review_sha256"}):
        raise RuntimeError(f"{cfg['short']} {name} self digest mismatch")
    return doc


def _verify_route_baseline(cfg, route):
    state_b, _ = _verify_file(CANDIDATE / cfg["state_rel"], cfg["state_pin"], "state")
    profile_b, _ = _verify_file(CANDIDATE / cfg["profile_rel"], cfg["profile_pin"], "profile")
    checkpoint_b, _ = _verify_file(CANDIDATE / cfg["checkpoint_rel"], cfg["checkpoint_pin"], "DRAFT_COMPLETE checkpoint")
    old_report_b, _ = _verify_file(CANDIDATE / cfg["old_report_rel"], cfg["old_report_pin"], "prior stage report")
    state = _load_json_strict_bytes(state_b, f"{cfg['short']} state")
    profile = _load_json_strict_bytes(profile_b, f"{cfg['short']} profile")
    if profile.get("issue_id") != route:
        raise RuntimeError("profile issue mismatch")
    if profile.get("research_profile") != cfg["research_profile"] or profile.get("publication_profile") != cfg["publication_profile"]:
        raise RuntimeError("profile identity mismatch")
    if profile.get("paths", {}).get("source_root") != cfg["source_root"] or profile.get("paths", {}).get("survey_root") != cfg["survey_root"]:
        raise RuntimeError("profile roots mismatch")
    if state.get("schema_version") != "2.0-rc1" or state.get("issue_id") != route:
        raise RuntimeError("state schema/issue mismatch")
    if state.get("research_profile") != cfg["research_profile"] or state.get("publication_profile") != cfg["publication_profile"]:
        raise RuntimeError("state profile mismatch")
    if state.get("lifecycle_state") != "VALIDATED_DRAFT" or state.get("next_action") != "stage:publication-candidate":
        raise RuntimeError("state not at VALIDATED_DRAFT -> stage:publication-candidate")
    if state.get("terminal_reason") is not None:
        raise RuntimeError("state terminal_reason not null")
    impl = state.get("implementation", {})
    if impl.get("repository_commit_sha") != HISTORICAL_IMPLEMENTATION or impl.get("orchestrator_version") != ORCHESTRATOR_VERSION:
        raise RuntimeError("state historical implementation mismatch")
    if state.get("profile") != {"path": cfg["profile_rel"], "sha256": cfg["profile_pin"][1]}:
        raise RuntimeError("state profile ref mismatch")
    if state.get("contract") != cfg["contract"]:
        raise RuntimeError("state contract mismatch")
    if state.get("human_gates") != {"architecture_review": "approved", "publication_preview": "pending"}:
        raise RuntimeError("human gates mismatch")
    if state.get("human_gate_provenance", {}).get("architecture_review") != {
            "path": cfg["approval_rel"], "sha256": cfg["approval_pin"][1]}:
        raise RuntimeError("architecture approval provenance mismatch")
    if state.get("human_gate_provenance", {}).get("publication_preview") is not None:
        raise RuntimeError("preview provenance not null")
    if state.get("publication_revalidation_provenance") is not None:
        raise RuntimeError("publication_revalidation_provenance not null")
    prov = state.get("checkpoint_provenance", {})
    if prov.get("validation") != {"path": cfg["checkpoint_rel"], "sha256": cfg["checkpoint_pin"][1]}:
        raise RuntimeError("validation checkpoint provenance mismatch")
    for k in ("evidence", "materiality", "completeness"):
        if prov.get(k) != {"path": cfg["prearch_record_path"], "sha256": cfg["prearch_record_sha"]}:
            raise RuntimeError(f"PREARCH {k} provenance mismatch")
    if prov.get("publication_preview") is not None:
        raise RuntimeError("checkpoint provenance publication_preview not null")
    hist = state.get("history")
    expected_last = {
        "from": "DRAFT_COMPLETE", "to": "VALIDATED_DRAFT",
        "recorded_at": cfg["checkpoint_recorded_at"], "repository_commit_sha": EXPECTED_COMMIT_SHA,
    }
    if not isinstance(hist, list) or len(hist) != 8 or hist[-1] != expected_last:
        raise RuntimeError("state history mismatch")
    mc = state.get("machine_checkpoints", {})
    if mc.get("validation") != "passed" or mc.get("publication_preview") != "pending" or mc.get("freeze") != "pending" or mc.get("release") != "pending":
        raise RuntimeError("machine checkpoints mismatch")

    checkpoint = _load_json_strict_bytes(checkpoint_b, f"{cfg['short']} checkpoint")
    expected_checkpoint_keys = {"schema_version", "issue_id", "from_state", "to_state", "checkpoints",
                                "recorded_at", "implementation", "contract", "artifacts", "reviews", "summary"}
    if set(checkpoint) != expected_checkpoint_keys:
        raise RuntimeError("checkpoint keys mismatch")
    if (checkpoint.get("schema_version") != "2.0-rc1" or checkpoint.get("issue_id") != route
            or checkpoint.get("from_state") != "DRAFT_COMPLETE" or checkpoint.get("to_state") != "VALIDATED_DRAFT"
            or checkpoint.get("checkpoints") != ["validation"]
            or checkpoint.get("recorded_at") != cfg["checkpoint_recorded_at"]):
        raise RuntimeError("checkpoint identity/transition mismatch")
    if checkpoint.get("implementation") != {
            "repository_commit_sha": EXPECTED_COMMIT_SHA, "orchestrator_version": ORCHESTRATOR_VERSION}:
        raise RuntimeError("checkpoint implementation mismatch")
    if checkpoint.get("contract") != cfg["contract"]:
        raise RuntimeError("checkpoint contract mismatch")
    if checkpoint.get("artifacts") != _artifact_rows(cfg):
        raise RuntimeError("checkpoint artifact rows mismatch")
    reviews = checkpoint.get("reviews")
    if not isinstance(reviews, list) or len(reviews) != 1:
        raise RuntimeError("checkpoint reviews shape mismatch")
    rv = reviews[0]
    if set(rv) != CHECKPOINT_REVIEW_KEYS or rv.get("check_id") != "CORE_STAGE_CONTRACT" or rv.get("kind") != "DETERMINISTIC":
        raise RuntimeError("checkpoint review identity mismatch")
    if rv.get("status") != "PASS" or rv.get("executor") != f"scripts.survey_stage_validation_v2@{EXPECTED_COMMIT_SHA}":
        raise RuntimeError("checkpoint review status/executor mismatch")
    if rv.get("result") != {"path": cfg["old_report_rel"], "sha256": cfg["old_report_pin"][1]}:
        raise RuntimeError("checkpoint review result mismatch")
    if not isinstance(rv.get("evidence"), str) or not rv.get("evidence").strip():
        raise RuntimeError("checkpoint review evidence missing")
    if not isinstance(checkpoint.get("summary"), str) or not checkpoint.get("summary").strip():
        raise RuntimeError("checkpoint summary missing")

    old_report = _load_json_strict_bytes(old_report_b, f"{cfg['short']} old report")
    if set(old_report) != set(REPORT_KEYS):
        raise RuntimeError("old report keys mismatch")
    if (old_report.get("schema_version") != "2.0-rc1" or old_report.get("check_id") != "CORE_STAGE_CONTRACT"
            or old_report.get("status") != "PASS" or old_report.get("issue_id") != route
            or old_report.get("from_state") != "DRAFT_COMPLETE" or old_report.get("to_state") != "VALIDATED_DRAFT"):
        raise RuntimeError("old report identity mismatch")
    if old_report.get("production_state") != {"path": cfg["state_rel"], "sha256": cfg["state_pre_sha"]}:
        raise RuntimeError("old report production_state mismatch")
    if old_report.get("production_profile") != {"path": cfg["profile_rel"], "sha256": cfg["profile_pin"][1]}:
        raise RuntimeError("old report production_profile mismatch")
    if old_report.get("implementation_commit_sha") != EXPECTED_COMMIT_SHA:
        raise RuntimeError("old report implementation mismatch")
    if old_report.get("contract") != cfg["contract"] or old_report.get("artifacts") != _artifact_rows(cfg):
        raise RuntimeError("old report contract/artifacts mismatch")
    if old_report.get("recorded_at") != cfg["old_report_recorded_at"]:
        raise RuntimeError("old report recorded_at mismatch")

    artifact_bytes = {}
    for name, spec in cfg["artifacts"].items():
        b, _ = _verify_file(CANDIDATE / spec["rel"], (spec["bytes"], spec["sha256"], spec["mode"]), f"{cfg['short']} artifact {name}")
        artifact_bytes[name] = b
    _verify_review_doc(cfg, route, "semantic-review", "SEMANTIC_EDITORIAL", artifact_bytes["semantic-review"])
    _verify_review_doc(cfg, route, "visual-review", "VISUAL", artifact_bytes["visual-review"])
    gate = _load_json_strict_bytes(artifact_bytes["reader-surface-gate"], f"{cfg['short']} gate")
    if (gate.get("status") != "PASSED" or gate.get("issue_id") != route
            or gate.get("publication_profile") != cfg["publication_profile"]
            or gate.get("summary", {}).get("verdict") != "PASSED"):
        raise RuntimeError("reader-surface gate record mismatch")

    pretex_b, _ = _verify_file(CANDIDATE / cfg["pre_tex_review_rel"], cfg["pre_tex_review_pin"], "pre-TeX review")
    pretex = _load_json_strict_bytes(pretex_b, f"{cfg['short']} pre-TeX review")
    if (pretex.get("issue_id") != route or pretex.get("publication_profile") != cfg["publication_profile"]
            or pretex.get("decision") != "PASS" or pretex.get("status") != "PASSED"
            or pretex.get("review_kind") != "SEMANTIC_EDITORIAL"):
        raise RuntimeError("pre-TeX review identity/decision mismatch")
    _verify_file(CANDIDATE / cfg["pre_tex_surface_rel"], cfg["pre_tex_surface_pin"], "pre-TeX surface")
    receipt_b, _ = _verify_file(CANDIDATE / cfg["receipt_rel"], cfg["receipt_pin"], "receipt")
    receipt = _load_json_strict_bytes(receipt_b, f"{cfg['short']} receipt")
    if receipt.get("status") != "ESTABLISHED" or receipt.get("issue_id") != route:
        raise RuntimeError("receipt status/issue mismatch")
    arch_b, _ = _verify_file(CANDIDATE / cfg["architecture_rel"], cfg["architecture_pin"], "architecture")
    arch = _load_json_strict_bytes(arch_b, f"{cfg['short']} architecture")
    if arch.get("issue_id") != route or arch.get("research_profile") != cfg["research_profile"] or arch.get("publication_profile") != cfg["publication_profile"]:
        raise RuntimeError("architecture identity/profile mismatch")
    appr_b, _ = _verify_file(CANDIDATE / cfg["approval_rel"], cfg["approval_pin"], "architecture approval")
    appr = _load_json_strict_bytes(appr_b, f"{cfg['short']} architecture approval")
    if (appr.get("issue_id") != route or appr.get("gate") != "ARCHITECTURE_REVIEW"
            or appr.get("decision") != "APPROVED"
            or appr.get("architecture_sha256") != cfg["architecture_pin"][1]):
        raise RuntimeError("architecture approval fields mismatch")
    return state, checkpoint, old_report


def _verify_candidate_payload_and_file(cfg, payload, path):
    p = pathlib.Path(path)
    st = os.lstat(p)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise RuntimeError("candidate output is not regular nlink-1")
    if _mode(st) != "0o664":
        raise RuntimeError(f"candidate output mode mismatch: {_mode(st)}")
    data = p.read_bytes()
    file_sha = _sha(data)
    loaded = _load_json_strict_bytes(data, "candidate output")
    if loaded != payload:
        raise RuntimeError("validate_candidate payload differs from file JSON")
    if set(payload) != set(CANDIDATE_KEYS):
        raise RuntimeError("candidate keys mismatch")
    if (payload.get("schema_version") != "2.0-rc1" or payload.get("issue_id") != cfg["issue_id"]
            or payload.get("publication_profile") != cfg["publication_profile"]
            or payload.get("status") != CANDIDATE_STATUS):
        raise RuntimeError("candidate fixed fields mismatch")
    expected_refs = {
        "reader_manuscript": _artifact_ref(cfg, "reader-manuscript"),
        "source": _artifact_ref(cfg, "validated-source"),
        "pdf": {
            "storage": "REPOSITORY_FILE",
            **_artifact_ref(cfg, "publication-pdf"),
            "page_count": cfg["page_count"],
            "actions_artifact": None,
        },
        "quality_bundle": _artifact_ref(cfg, "quality-regression-bundle"),
        "semantic_review": _artifact_ref(cfg, "semantic-review"),
        "visual_review": _artifact_ref(cfg, "visual-review"),
    }
    for key, expected in expected_refs.items():
        if payload.get(key) != expected:
            raise RuntimeError(f"candidate {key} authority mismatch")
    base = {k: v for k, v in payload.items() if k != "candidate_sha256"}
    self_sha = payload.get("candidate_sha256")
    if self_sha != _jdigest(base):
        raise RuntimeError("candidate internal self digest mismatch")
    if self_sha == file_sha:
        raise RuntimeError("candidate file sha unexpectedly equals internal self digest")
    return file_sha, self_sha


def _verify_forbidden_absences(cfg):
    _require_absent(CANDIDATE / cfg["validated_draft_checkpoint_rel"], "VALIDATED_DRAFT checkpoint")
    _require_absent(CANDIDATE / cfg["preview_approval_rel"], "publication-preview approval")
    _require_absent(CANDIDATE / cfg["guard_rel"], "DM022 guard")


def _build_candidate_route(route):
    cfg = ROUTES[route]
    cfg = {**cfg, "issue_id": route}
    _check_cwd()
    _verify_sources()
    _verify_route_baseline(cfg, route)
    _verify_forbidden_absences(cfg)
    cand_path = CANDIDATE / cfg["candidate_rel"]
    report_path = CANDIDATE / cfg["report_rel"]
    _require_absent(cand_path, "candidate output")
    _require_absent(report_path, "future stage report")
    _require_regular_dir(cand_path.parent, "candidate parent")

    core = _core()
    del core  # import path verified; no direct core call needed in this action
    from scripts import survey_publication_v2 as pub
    if pathlib.Path(pub.__file__).resolve() != (CANDIDATE / "scripts/survey_publication_v2.py").resolve():
        raise RuntimeError("survey_publication_v2 module path mismatch")
    sig = inspect.signature(pub.build_candidate)
    expected_params = [
        "repo_root", "issue_id", "publication_profile", "reader_manuscript_path", "source_path",
        "pdf_path", "page_count", "quality_bundle_path", "semantic_review_path",
        "visual_review_path", "output_path", "renewal_source_proof_ref", "state_path",
    ]
    if list(sig.parameters) != expected_params:
        raise RuntimeError(f"build_candidate signature mismatch: {list(sig.parameters)}")
    for name in expected_params[:11]:
        if sig.parameters[name].kind != inspect.Parameter.POSITIONAL_OR_KEYWORD:
            raise RuntimeError(f"build_candidate parameter kind mismatch: {name}")
    for name in expected_params[11:]:
        if sig.parameters[name].kind != inspect.Parameter.KEYWORD_ONLY or sig.parameters[name].default is not None:
            raise RuntimeError(f"build_candidate kwonly/default mismatch: {name}")
    if hasattr(pub, "main"):
        raise RuntimeError("unexpected survey_publication_v2 CLI main")

    out = pub.build_candidate(
        CANDIDATE,
        route,
        cfg["publication_profile"],
        CANDIDATE / cfg["artifacts"]["reader-manuscript"]["rel"],
        CANDIDATE / cfg["artifacts"]["validated-source"]["rel"],
        CANDIDATE / cfg["artifacts"]["publication-pdf"]["rel"],
        cfg["page_count"],
        CANDIDATE / cfg["artifacts"]["quality-regression-bundle"]["rel"],
        CANDIDATE / cfg["artifacts"]["semantic-review"]["rel"],
        CANDIDATE / cfg["artifacts"]["visual-review"]["rel"],
        cand_path,
        state_path=CANDIDATE / cfg["state_rel"],
    )
    if pathlib.Path(out).resolve() != cand_path.resolve():
        raise RuntimeError("build_candidate returned unexpected output path")
    payload = pub.validate_candidate(CANDIDATE, cand_path, issue_id=route)
    file_sha, self_sha = _verify_candidate_payload_and_file(cfg, payload, cand_path)
    _verify_forbidden_absences(cfg)
    _verify_file(CANDIDATE / cfg["state_rel"], cfg["state_pin"], "state after candidate build")
    return {
        "status": f"{cfg['short']}_CANDIDATE_BUILT",
        "route": cfg["short"],
        "issue_id": route,
        "publication_profile": cfg["publication_profile"],
        "file_sha256": file_sha,
        "candidate_sha256": self_sha,
        "guard_absent": True,
        "state_unchanged": True,
        "outputs": {"candidate": {"path": cfg["candidate_rel"], "sha256": file_sha}},
    }


def _run_stage_validation_route(route):
    cfg = {**ROUTES[route], "issue_id": route}
    _check_cwd()
    _verify_sources()
    _verify_route_baseline(cfg, route)
    _verify_forbidden_absences(cfg)
    cand_path = CANDIDATE / cfg["candidate_rel"]
    report_path = CANDIDATE / cfg["report_rel"]
    if cand_path.is_symlink() or not cand_path.is_file():
        raise RuntimeError("candidate output missing/symlink before stage validation")
    _require_absent(report_path, "stage report")
    _require_regular_dir(report_path.parent, "stage report parent")

    core = _core()
    from scripts import survey_publication_v2 as pub
    payload = pub.validate_candidate(CANDIDATE, cand_path, issue_id=route)
    candidate_file_sha, _ = _verify_candidate_payload_and_file(cfg, payload, cand_path)

    argv = [
        sys.executable, "-B", "-m", "scripts.survey_stage_validation_v2",
        "--repo-root", str(CANDIDATE),
        "--config", CONFIG_REL,
        "--state", cfg["state_rel"],
        "--artifact", f"publication-candidate={cfg['candidate_rel']}",
        "--output", cfg["report_rel"],
    ]
    env = os.environ.copy()
    env["PYTHONPATH"] = "."
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    begin = _iso_now()
    proc = subprocess.run(argv, cwd=str(CANDIDATE), env=env, capture_output=True, text=True, check=False)
    end = _iso_now()
    if proc.returncode != 0:
        raise RuntimeError(f"stage_validation CLI failed rc={proc.returncode} stdout={proc.stdout!r} stderr={proc.stderr!r}")
    expected_stdout = str((CANDIDATE / cfg["report_rel"]).resolve())
    if proc.stdout != expected_stdout + "\n" or proc.stderr != "":
        raise RuntimeError(f"stage_validation CLI output mismatch stdout={proc.stdout!r} stderr={proc.stderr!r}")

    report_b, report_st = _verify_file(report_path, None, "stage report")
    if _mode(report_st) != "0o664" or report_st.st_nlink != 1:
        raise RuntimeError("stage report mode/nlink mismatch")
    report = _load_json_strict_bytes(report_b, "stage report")
    if set(report) != set(REPORT_KEYS):
        raise RuntimeError("stage report keys mismatch")
    if (report.get("schema_version") != "2.0-rc1" or report.get("check_id") != "CORE_STAGE_CONTRACT"
            or report.get("status") != "PASS" or report.get("issue_id") != route
            or report.get("from_state") != "VALIDATED_DRAFT" or report.get("to_state") != "RELEASE_CANDIDATE"):
        raise RuntimeError("stage report identity/transition mismatch")
    if report.get("production_state") != {"path": cfg["state_rel"], "sha256": cfg["state_pin"][1]}:
        raise RuntimeError("stage report production_state mismatch")
    if report.get("production_profile") != {"path": cfg["profile_rel"], "sha256": cfg["profile_pin"][1]}:
        raise RuntimeError("stage report production_profile mismatch")
    if report.get("implementation_commit_sha") != EXPECTED_COMMIT_SHA:
        raise RuntimeError("stage report implementation mismatch")
    if report.get("contract") != cfg["contract"]:
        raise RuntimeError("stage report contract mismatch")
    expected_artifacts = [{
        "name": "publication-candidate",
        "path": cfg["candidate_rel"],
        "sha256": candidate_file_sha,
    }]
    if report.get("artifacts") != expected_artifacts:
        raise RuntimeError("stage report artifact refs mismatch")
    rec_dt = _parse_utc_seconds(report.get("recorded_at"), "stage report recorded_at")
    begin_dt = _parse_utc_seconds(begin, "stage child begin")
    end_dt = _parse_utc_seconds(end, "stage child end")
    if not begin_dt <= rec_dt <= end_dt:
        raise RuntimeError("stage report recorded_at outside actual child begin/end UTC window")
    if report.get("recorded_at") == cfg["old_report_recorded_at"]:
        raise RuntimeError("stage report recorded_at equals fixed prior report time")

    _verify_forbidden_absences(cfg)
    _verify_file(CANDIDATE / cfg["state_rel"], cfg["state_pin"], "state after stage validation")
    payload2 = pub.validate_candidate(CANDIDATE, cand_path, issue_id=route)
    candidate_file_sha2, _ = _verify_candidate_payload_and_file(cfg, payload2, cand_path)
    if candidate_file_sha2 != candidate_file_sha:
        raise RuntimeError("candidate bytes changed during stage validation")
    file_sha = _sha(report_b)
    return {
        "status": f"{cfg['short']}_STAGE_VALIDATION_PASS",
        "route": cfg["short"],
        "issue_id": route,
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
        "outputs": {"report": {"path": cfg["report_rel"], "sha256": file_sha}},
    }


ACTIONS = {
    "build-candidate": _build_candidate_route,
    "run-stage-validation": _run_stage_validation_route,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=sorted(ACTIONS))
    ap.add_argument("--route", required=True, choices=sorted(ROUTES))
    args = ap.parse_args()
    try:
        out = ACTIONS[args.action](args.route)
    except BaseException as exc:
        print(json.dumps({"status": "FAILED", "action": args.action, "route": args.route,
                          "error": f"{type(exc).__name__}: {exc}"}, indent=2), file=sys.stderr)
        return 1
    print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
