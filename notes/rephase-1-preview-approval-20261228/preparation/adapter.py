#!/usr/bin/env python3
"""Fresh normal-API adapter for one Publication Preview r1 approval recording."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import inspect
import json
import os
import pathlib
import sys
import time
import traceback

sys.dont_write_bytecode = True

PREP_DIR = pathlib.Path(__file__).resolve().parent
if str(PREP_DIR) not in sys.path:
    sys.path.insert(0, str(PREP_DIR))
import data_preflight as dp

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
    "PYTHONPATH",
)
EXPECTED_SIGNATURES = {
    "hg.record_publication_preview_approval": "(repo_root: 'Path', cfg: 'dict[str, Any]', state_path: 'Path', reviewed_by: 'str', reviewed_at: 'datetime', review_reference: 'str', *, expected_revision: 'int | None' = None, reviewed_commit_sha: 'str | None' = None) -> 'tuple[dict[str, Any], Path, Path]'",
    "agent.approve_publication_preview": "(repo_root: 'Path', cfg: 'dict[str, Any]', state_path: 'Path', reviewed_by: 'str', reviewed_at: 'datetime', review_reference: 'str') -> 'dict[str, Any]'",
    "agent.validate_agent_state": "(repo_root: 'Path', cfg: 'dict[str, Any]', state: 'dict[str, Any]') -> 'list[str]'",
    "agent.verify_agent_state_basis": "(repo_root: 'Path', cfg: 'dict[str, Any]', state: 'dict[str, Any]') -> 'None'",
    "publication.validate_candidate": "(repo_root: 'Path', path: 'Path', *, issue_id: 'str | None' = None, expected_proof_ref: 'dict[str, Any] | None' = None) -> 'dict[str, Any]'",
    "publication.build_preview_approval": "(repo_root: 'Path', candidate_path: 'Path', output_path: 'Path', reviewed_by: 'str', reviewed_at: 'datetime', review_reference: 'str', *, state_path: 'Path | None' = None) -> 'Path'",
    "publication.validate_preview_approval": "(repo_root: 'Path', path: 'Path', *, issue_id: 'str | None' = None) -> 'dict[str, Any]'",
    "low.require_research_operation_ready": "(repo_root: 'Path', state_path: 'Path') -> 'None'",
}


def fail(message: str) -> None:
    print(f"ADAPTER_FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with pathlib.Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_env() -> dict:
    for key in FORBIDDEN_ENV:
        if key in os.environ:
            fail(f"forbidden env present: {key}")
    for key, expected in EXPECTED_ENV.items():
        if os.environ.get(key) != expected:
            fail(f"env mismatch {key}: {os.environ.get(key)!r} != {expected!r}")
    for key in ("HOME", "TMPDIR", "XDG_CONFIG_HOME", "XDG_CACHE_HOME"):
        value = os.environ.get(key, "")
        if not value.startswith("/tmp/opencode/"):
            fail(f"{key} is not isolated under /tmp/opencode: {value!r}")
        if not pathlib.Path(value).is_dir() or pathlib.Path(value).is_symlink():
            fail(f"{key} isolated dir missing/alias: {value}")
    return {"required": EXPECTED_ENV, "forbidden_present": [], "isolated_paths_ok": True}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", required=True)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--plan-sha256", required=True)
    ap.add_argument("--route", required=True)
    ap.add_argument("--expected-commit-sha", required=True)
    ap.add_argument("--expected-revision", required=True, type=int)
    ap.add_argument("--reviewed-by", required=True)
    ap.add_argument("--review-reference", required=True)
    ap.add_argument("--memo-sha256", required=True)
    ap.add_argument("--memo-bytes", required=True, type=int)
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    env_info = verify_env()
    repo_root = pathlib.Path(args.repo_root).resolve()
    if pathlib.Path.cwd().resolve() != repo_root:
        fail("cwd is not verified repo_root")
    plan_path = pathlib.Path(args.plan)
    plan_bytes = dp.read_regular(plan_path, "plan.json")
    if hashlib.sha256(plan_bytes).hexdigest() != args.plan_sha256:
        fail("plan sha256 arg mismatch")
    plan = dp.strict_json_object(plan_bytes, "plan.json")
    dp.assert_plan_contract(plan)
    expected_copy = (dp.WS / plan["candidate_work"]).resolve()
    if repo_root != expected_copy:
        fail("repo_root is not exact candidate-work")
    if args.expected_commit_sha != plan["expected_commit_sha"]:
        fail("expected commit arg mismatch")
    if args.expected_revision != plan["expected_revision"]:
        fail("expected revision arg mismatch")
    if args.reviewed_by != plan["reviewed_by"]:
        fail("reviewed_by arg mismatch")
    if args.review_reference != plan["review_reference"]:
        fail("review_reference arg mismatch")
    if not args.expected_commit_sha or len(args.expected_commit_sha) != 40:
        fail("expected commit shape invalid")
    if any(c not in "0123456789abcdef" for c in args.expected_commit_sha):
        fail("expected commit not lowercase hex")
    routes = [r for r in plan["routes"] if r["issue_id"] == args.route]
    if len(routes) != 1:
        fail(f"route not unique/found: {args.route}")
    route = routes[0]
    short = route["short"]
    if plan["memo_source"]["sha256"] != args.memo_sha256 or plan["memo_source"]["bytes"] != args.memo_bytes:
        fail("memo arg pin mismatch")
    memo_path = repo_root / plan["review_reference"]
    dp.verify_path_pin(
        memo_path,
        {"bytes": plan["memo_source"]["bytes"], "sha256": plan["memo_source"]["sha256"]},
        "memo destination",
    )
    log = dp.CheckLog()
    machine = dp.load_machine(plan, log)
    dp.verify_config_and_route_plan(plan, repo_root)
    dp.verify_module_pins(plan, log, repo_root)
    meta = dp.derive_route_meta(plan, machine, repo_root, log)
    pending = dp.verify_route_pending(plan, meta[short], repo_root, log, expect_memo_absent=False)
    pre_state_bytes = (repo_root / meta[short]["state_rel"]).read_bytes()
    pre_arch_bytes = {
        rel: (repo_root / rel).read_bytes()
        for rel in (
            meta[short]["architecture_approval"]["path"],
            meta[short]["approval_copy"]["path"],
            meta[short]["review_record"]["path"],
        )
    }
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))
    import scripts.survey_human_gate_v2 as hg
    import scripts.survey_production_v2 as core
    import scripts.survey_agent_control_v2 as agent
    import scripts.survey_publication_v2 as publication
    import scripts.survey_research_authority_v2 as low

    module_objs = {"hg": hg, "core": core, "agent": agent, "publication": publication, "low": low}
    module_paths = {}
    for name, obj in module_objs.items():
        mod_path = pathlib.Path(obj.__file__).resolve()
        rel = mod_path.relative_to(repo_root).as_posix()
        pin = plan["source_module_pins"].get(rel)
        if pin is None:
            fail(f"loaded module not pinned: {name} {rel}")
        actual_sha = sha256_file(mod_path)
        if actual_sha != pin["sha256"] or mod_path.stat().st_size != pin["bytes"]:
            fail(f"loaded module pin mismatch: {name} {rel}")
        module_paths[name] = {"path": str(mod_path), "rel": rel, "sha256": actual_sha, "bytes": pin["bytes"]}
    actual_signatures = {
        "hg.record_publication_preview_approval": str(inspect.signature(hg.record_publication_preview_approval)),
        "agent.approve_publication_preview": str(inspect.signature(agent.approve_publication_preview)),
        "agent.validate_agent_state": str(inspect.signature(agent.validate_agent_state)),
        "agent.verify_agent_state_basis": str(inspect.signature(agent.verify_agent_state_basis)),
        "publication.validate_candidate": str(inspect.signature(publication.validate_candidate)),
        "publication.build_preview_approval": str(inspect.signature(publication.build_preview_approval)),
        "publication.validate_preview_approval": str(inspect.signature(publication.validate_preview_approval)),
        "low.require_research_operation_ready": str(inspect.signature(low.require_research_operation_ready)),
    }
    if actual_signatures != EXPECTED_SIGNATURES:
        fail(f"actual signatures differ from expected: {actual_signatures}")
    if plan.get("expected_signatures") != EXPECTED_SIGNATURES:
        fail("plan expected_signatures differs from adapter expected map")
    cfg_path = repo_root / plan["config_pin"]["rel"]
    cfg = core.load_json(cfg_path)
    state_path = repo_root / meta[short]["state_rel"]
    captured_dt = dt.datetime.now(dt.timezone.utc)
    captured_utc = captured_dt.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    captured_mono = time.monotonic()
    call_started = time.monotonic()
    updated, record_path, index_path = hg.record_publication_preview_approval(
        repo_root,
        cfg,
        state_path,
        args.reviewed_by,
        captured_dt,
        args.review_reference,
        expected_revision=args.expected_revision,
        reviewed_commit_sha=args.expected_commit_sha,
    )
    elapsed = time.monotonic() - call_started
    if not isinstance(updated, dict):
        fail("API did not return updated State dict")
    expected_record = (repo_root / meta[short]["record_rel"]).resolve()
    expected_index = (repo_root / meta[short]["index_rel"]).resolve()
    if pathlib.Path(record_path).resolve() != expected_record:
        fail(f"returned record path mismatch: {record_path}")
    if pathlib.Path(index_path).resolve() != expected_index:
        fail(f"returned index path mismatch: {index_path}")
    post_log = dp.CheckLog()
    post_summary = dp.verify_route_post(
        plan,
        meta[short],
        repo_root,
        pre_state_bytes,
        pre_arch_bytes,
        {"reviewed_at_captured_utc": captured_utc},
        post_log,
    )
    on_disk_state = dp.read_json_regular(state_path, "updated State")
    if on_disk_state != updated:
        fail("returned updated State differs from on-disk State")
    result = {
        "schema": "rephase-1-preview-approval-adapter-result-v1",
        "status": "APPROVAL_RECORDED",
        "route": args.route,
        "short": short,
        "repo_root": str(repo_root),
        "cwd": str(pathlib.Path.cwd().resolve()),
        "env": env_info,
        "plan": {"path": str(plan_path), "bytes": len(plan_bytes), "sha256": args.plan_sha256},
        "module_paths": module_paths,
        "signatures": actual_signatures,
        "preconditions": {
            "memo_destination_verified": True,
            "memo_sha256": plan["memo_source"]["sha256"],
            "memo_bytes": plan["memo_source"]["bytes"],
            "route_pending_verified": True,
            "guard_absent": pending["guard_absent_lexists"],
            "outputs_absent_before": pending["gate_outputs_absent_lexists"],
            "state_sha256_before": pending["state"]["sha256"],
            "candidate_sha256_before": pending["candidate"]["sha256"],
            "pdf_sha256_before": pending["pdf"]["sha256"],
        },
        "reviewed_at_captured_utc": captured_utc,
        "reviewed_at_captured_monotonic": captured_mono,
        "call": {
            "expected_revision": args.expected_revision,
            "reviewed_commit_sha": args.expected_commit_sha,
            "reviewed_by": args.reviewed_by,
            "review_reference": args.review_reference,
        },
        "returned": {
            "state_path": str(state_path),
            "record_path": str(record_path),
            "index_path": str(index_path),
            "updated_state_sha256": dp.sha256_file(state_path),
            "updated_state_bytes": state_path.stat().st_size,
            "updated_state_matches_disk": True,
        },
        "elapsed_sec": elapsed,
        "post": post_summary,
        "post_verification": post_log.summary(),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except BaseException as exc:
        traceback.print_exc(file=sys.stderr)
        print(f"ADAPTER_EXCEPTION: {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)
