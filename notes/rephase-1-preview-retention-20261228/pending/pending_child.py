#!/usr/bin/env python3
"""Read-only pending Publication Preview predicate child for one retained edition.

Executes only the listed retained scripts.survey_human_gate_v2 read-only
pending-Preview predicates and their internal read-only calls. No mutator,
approval, rejection, invalidation, recording, stage validation, CLI, renderer,
file write, operator Git command or network call. Intended to run once per
route under the fresh pending supervisor with cwd=verified candidate-work.
"""
from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import os
import pathlib
import sys
import time
import traceback

sys.dont_write_bytecode = True

ALLOWED_ROUTES = ("SP-efficient-llm-2026", "2026-W34")
PREDICATE_NAMES = (
    "_state_context",
    "_dm022_require_ready",
    "_validate_gate_pending",
    "_current_pending_gate",
    "_load_review_index",
    "_next_revision",
    "_authority",
    "_reviewed_artifacts",
    "_require_expected_branch_head",
    "_review_commit",
)
EXPECTED_SIGNATURES = {
    "_state_context": "(repo_root: 'Path', cfg: 'dict[str, Any]', state_path: 'Path') -> 'tuple[dict[str, Any], dict[str, Any], Path]'",
    "_dm022_require_ready": "(repo_root: 'Path', state_path: 'Path') -> 'None'",
    "_validate_gate_pending": "(state: 'dict[str, Any]', gate: 'str') -> 'None'",
    "_current_pending_gate": "(cfg: 'dict[str, Any]', state: 'dict[str, Any]', *, requested_gate: 'str | None' = None) -> 'str'",
    "_load_review_index": "(repo_root: 'Path', cfg: 'dict[str, Any]', source_root: 'Path', issue_id: 'str') -> 'dict[str, Any]'",
    "_next_revision": "(index: 'dict[str, Any]', gate: 'str', expected_revision: 'int | None') -> 'int'",
    "_authority": "(repo_root: 'Path', path: 'Path') -> 'dict[str, str]'",
    "_reviewed_artifacts": "(repo_root: 'Path', cfg: 'dict[str, Any]', state: 'dict[str, Any]', profile: 'dict[str, Any]', gate: 'str', *, require_current_candidate_validity: 'bool' = True) -> 'list[dict[str, str]]'",
    "_require_expected_branch_head": "(repo_root: 'Path', work_branch: 'str', expected_branch_head: 'str') -> 'None'",
    "_review_commit": "(repo_root: 'Path', override: 'str | None', work_branch: 'str', reviewed_state: 'dict[str, str]', reviewed_artifacts: 'list[dict[str, str]]') -> 'str'",
}
EXPECTED_ENV = {
    "PYTHONDONTWRITEBYTECODE": "1",
    "PYTHONUSERBASE": "/home/eariver/.local",
    "GIT_NO_LAZY_FETCH": "1",
    "GIT_OPTIONAL_LOCKS": "0",
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": "/dev/null",
    "GIT_CONFIG_SYSTEM": "/dev/null",
    "GIT_ALLOW_PROTOCOL": "file",
    "GIT_TERMINAL_PROMPT": "0",
    "GIT_ASKPASS": "/bin/false",
    "GIT_SSH_COMMAND": "/bin/false",
    "LC_ALL": "C",
    "LANG": "C",
    "TZ": "UTC",
}
FORBIDDEN_ENV = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_COMMON_DIR",
    "GIT_CEILING_DIRECTORIES",
    "GIT_CONFIG",
    "GIT_CONFIG_COUNT",
)


def fail(message: str, code: int = 1) -> None:
    print(f"CHILD_FAIL: {message}", file=sys.stderr)
    sys.exit(code)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def strict_json_object(raw: bytes, label: str) -> dict:
    def no_dupes(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError(f"duplicate JSON key in {label}: {key!r}")
            obj[key] = value
        return obj

    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=no_dupes)
    if not isinstance(obj, dict):
        raise ValueError(f"{label} is not a JSON object")
    return obj


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", required=True)
    ap.add_argument("--route", required=True)
    ap.add_argument("--expected-commit-sha", required=True)
    args = ap.parse_args()

    repo_root = pathlib.Path(args.repo_root).resolve()
    if pathlib.Path.cwd().resolve() != repo_root:
        fail("cwd is not the verified candidate-work root")
    if args.route not in ALLOWED_ROUTES:
        fail(f"unknown route {args.route!r}")
    expected_commit = args.expected_commit_sha
    if len(expected_commit) != 40 or any(c not in "0123456789abcdef" for c in expected_commit):
        fail("expected commit SHA is not lowercase 40-hex")

    for key in FORBIDDEN_ENV:
        if key in os.environ:
            fail(f"forbidden inherited env override present: {key}")
    for key, expected in EXPECTED_ENV.items():
        if os.environ.get(key) != expected:
            fail(f"env isolation mismatch {key}: {os.environ.get(key)!r} != {expected!r}")
    for key in ("HOME", "TMPDIR", "XDG_CONFIG_HOME", "XDG_CACHE_HOME"):
        value = os.environ.get(key, "")
        if not value.startswith("/tmp/opencode/"):
            fail(f"{key} is not isolated under /tmp/opencode: {value!r}")
        if not pathlib.Path(value).is_dir():
            fail(f"{key} isolated directory missing: {value}")

    sys.path.insert(0, str(repo_root))
    import scripts.survey_human_gate_v2 as hg  # noqa: PLC0415

    module_path = pathlib.Path(hg.__file__).resolve()
    expected_module = (repo_root / "scripts/survey_human_gate_v2.py").resolve()
    if module_path != expected_module:
        fail(f"loaded human-gate module is not retained source: {module_path}")

    signatures = {}
    for name in PREDICATE_NAMES:
        fn = getattr(hg, name, None)
        if not callable(fn):
            fail(f"required read-only predicate missing/not callable: {name}")
        signatures[name] = str(inspect.signature(fn))
    if signatures != EXPECTED_SIGNATURES:
        differing = {
            k: {"expected": EXPECTED_SIGNATURES[k], "actual": signatures.get(k)}
            for k in PREDICATE_NAMES
            if signatures.get(k) != EXPECTED_SIGNATURES[k]
        }
        fail(f"read-only predicate signatures differ: {differing}")

    cfg_path = repo_root / "config/survey-production-v2.json"
    cfg = strict_json_object(cfg_path.read_bytes(), "config/survey-production-v2.json")
    state_path = repo_root / f"sources/{args.route}/production-state.json"
    if not os.path.lexists(state_path) or state_path.is_symlink() or not state_path.is_file():
        fail("canonical Production State missing or unsafe")

    started = time.monotonic()
    call_order = []

    call_order.append("_state_context")
    state, profile, source_root = hg._state_context(repo_root, cfg, state_path)
    if not isinstance(state, dict) or not isinstance(profile, dict) or not isinstance(source_root, pathlib.Path):
        fail("_state_context return shapes invalid")
    if state.get("issue_id") != args.route or profile.get("issue_id") != args.route:
        fail("State/Profile issue identity mismatch")
    if state.get("lifecycle_state") != "RELEASE_CANDIDATE":
        fail("State lifecycle is not RELEASE_CANDIDATE")
    if state.get("next_action") != "PUBLICATION_PREVIEW":
        fail("State next_action is not PUBLICATION_PREVIEW")
    human_gates = state.get("human_gates")
    if not isinstance(human_gates, dict) or human_gates.get("architecture_review") != "approved" \
            or human_gates.get("publication_preview") != "pending":
        fail("State human_gates does not show approved Architecture + pending Preview")
    provenance = state.get("human_gate_provenance")
    if not isinstance(provenance, dict) or provenance.get("publication_preview") is not None:
        fail("pending Preview carries active provenance")
    if state.get("terminal_reason") != "HUMAN_GATE_REACHED":
        fail("State terminal_reason is not HUMAN_GATE_REACHED")
    if source_root.resolve() != (repo_root / f"sources/{args.route}").resolve():
        fail("Profile source_root is not canonical edition source root")
    profile_ref = state.get("profile")
    if not isinstance(profile_ref, dict) or set(profile_ref) != {"path", "sha256"}:
        fail("State profile authority shape invalid")
    profile_path = (repo_root / profile_ref["path"]).resolve()
    if not profile_path.is_file() or profile_path.is_symlink():
        fail("Production Profile missing or unsafe")
    profile_sha = sha256_bytes(profile_path.read_bytes())
    if profile_sha != profile_ref["sha256"]:
        fail("Production Profile SHA differs from State authority")

    call_order.append("_dm022_require_ready")
    hg._dm022_require_ready(repo_root, state_path)

    call_order.append("_validate_gate_pending")
    hg._validate_gate_pending(state, "PUBLICATION_PREVIEW")

    call_order.append("_current_pending_gate")
    current_gate = hg._current_pending_gate(cfg, state, requested_gate="PUBLICATION_PREVIEW")
    if current_gate != "PUBLICATION_PREVIEW":
        fail(f"current pending Gate is not PUBLICATION_PREVIEW: {current_gate!r}")

    call_order.append("_load_review_index")
    index = hg._load_review_index(repo_root, cfg, source_root, state["issue_id"])
    if not isinstance(index, dict) or index.get("issue_id") != args.route or not isinstance(index.get("reviews"), list):
        fail("review index shape/identity invalid")

    call_order.append("_next_revision")
    next_revision = hg._next_revision(index, "PUBLICATION_PREVIEW", None)
    if next_revision != 1:
        fail(f"next PUBLICATION_PREVIEW revision is not 1: {next_revision!r}")

    call_order.append("_authority")
    reviewed_state = hg._authority(repo_root, state_path)
    if not isinstance(reviewed_state, dict) or set(reviewed_state) != {"path", "sha256"}:
        fail("state authority shape invalid")
    if reviewed_state.get("sha256") != sha256_bytes(state_path.read_bytes()):
        fail("state authority SHA does not match State bytes")

    call_order.append("_reviewed_artifacts")
    artifacts = hg._reviewed_artifacts(
        repo_root, cfg, state, profile, "PUBLICATION_PREVIEW",
        require_current_candidate_validity=True,
    )
    if not isinstance(artifacts, list) or len(artifacts) != 2:
        fail(f"PUBLICATION_PREVIEW reviewed artifacts shape invalid: {type(artifacts).__name__} len={len(artifacts) if isinstance(artifacts, list) else None}")
    artifact_names = []
    for row in artifacts:
        if not isinstance(row, dict) or set(row) != {"name", "path", "sha256"}:
            fail(f"reviewed artifact row shape invalid: {row!r}")
        artifact_names.append(row["name"])
    if artifact_names != ["publication-candidate", "publication-pdf"]:
        fail(f"reviewed artifact names/order unexpected: {artifact_names!r}")

    work_branch = profile["paths"]["work_branch"]
    call_order.append("_require_expected_branch_head")
    hg._require_expected_branch_head(repo_root, work_branch, expected_commit)

    call_order.append("_review_commit")
    commit_sha = hg._review_commit(
        repo_root,
        expected_commit,
        work_branch,
        reviewed_state,
        artifacts,
    )
    if commit_sha != expected_commit:
        fail(f"_review_commit returned {commit_sha!r} != exact expected {expected_commit!r}")

    approval_path = source_root / cfg["state_authority"]["publication_preview_approval_path"]
    review_dir = source_root / cfg["state_authority"]["human_review_dir"]
    review_r1_path = review_dir / "publication-r1.json"
    approval_absent = not os.path.lexists(approval_path)
    review_record_absent = not os.path.lexists(review_r1_path)
    if not approval_absent:
        fail(f"publication-preview approval unexpectedly present: {approval_path}")
    if not review_record_absent:
        fail(f"publication-preview r1 review record unexpectedly present: {review_r1_path}")

    review_index_path = source_root / cfg["state_authority"]["human_review_index_path"]
    index_sha = sha256_bytes(review_index_path.read_bytes())
    review_rows = []
    for row in index["reviews"]:
        record_ref = row.get("record") if isinstance(row, dict) else None
        review_rows.append({
            "gate": row.get("gate"),
            "revision": row.get("revision"),
            "decision": row.get("decision"),
            "record_path": record_ref.get("path") if isinstance(record_ref, dict) else None,
            "record_sha256": record_ref.get("sha256") if isinstance(record_ref, dict) else None,
        })

    state_bytes_after = state_path.read_bytes()
    if sha256_bytes(state_bytes_after) != reviewed_state["sha256"]:
        fail("State bytes changed during read-only predicates")
    reloaded_state = strict_json_object(state_bytes_after, "production-state re-read")
    if reloaded_state != state:
        fail("State object changed during read-only predicates")

    elapsed = time.monotonic() - started
    output = {
        "schema": "rephase-1-preview-pending-readonly-child-v1",
        "route": args.route,
        "status": "PASS",
        "repo_root": str(repo_root),
        "cwd": str(pathlib.Path.cwd().resolve()),
        "module_path": str(module_path),
        "module_sha256": sha256_bytes(module_path.read_bytes()),
        "signatures": signatures,
        "call_order": call_order,
        "env_policy": {"required": EXPECTED_ENV, "forbidden_present": []},
        "checks": {
            "state_context": {
                "issue_id": state.get("issue_id"),
                "lifecycle_state": state.get("lifecycle_state"),
                "next_action": state.get("next_action"),
                "human_gates": human_gates,
                "human_gate_provenance_publication_preview": provenance.get("publication_preview"),
                "terminal_reason": state.get("terminal_reason"),
                "state_path": f"sources/{args.route}/production-state.json",
                "state_sha256": reviewed_state["sha256"],
                "profile_path": profile_ref["path"],
                "profile_sha256": profile_sha,
                "source_root": source_root.resolve().relative_to(repo_root).as_posix(),
                "work_branch": work_branch,
            },
            "dm022_require_ready": "PASS",
            "validate_gate_pending": {"gate": "PUBLICATION_PREVIEW", "result": "PASS"},
            "current_pending_gate": current_gate,
            "load_review_index": {
                "path": review_index_path.resolve().relative_to(repo_root).as_posix(),
                "sha256": index_sha,
                "reviews": review_rows,
            },
            "next_revision": next_revision,
            "authority": reviewed_state,
            "reviewed_artifacts": artifacts,
            "require_expected_branch_head": {
                "work_branch": work_branch,
                "expected_branch_head": expected_commit,
                "result": "PASS",
            },
            "review_commit": {
                "commit_sha": commit_sha,
                "expected_commit_sha": expected_commit,
                "matches_expected": commit_sha == expected_commit,
                "reviewed_state": reviewed_state,
                "reviewed_artifact_count": len(artifacts),
            },
        },
        "pending_status": {
            "lifecycle_state": state.get("lifecycle_state"),
            "next_action": state.get("next_action"),
            "human_gates": human_gates,
            "human_gate_provenance": state.get("human_gate_provenance"),
            "terminal_reason": state.get("terminal_reason"),
            "publication_preview_approval_absent_lexists": approval_absent,
            "publication_preview_r1_review_record_absent_lexists": review_record_absent,
        },
        "state_unchanged_after_predicates": True,
        "elapsed_sec": elapsed,
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except BaseException:
        traceback.print_exc(file=sys.stderr)
        sys.exit(1)
