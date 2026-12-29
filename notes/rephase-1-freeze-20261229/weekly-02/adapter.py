#!/usr/bin/env python3
"""Fresh normal-API adapter for one guarded survey_publication_v2.build_freeze call."""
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
    "publication.build_freeze": "(repo_root: 'Path', candidate_path: 'Path', approval_path: 'Path', frozen_at: 'datetime', freeze_path: 'Path', release_manifest_path: 'Path') -> 'tuple[Path, Path]'",
    "profiled._safe_state_profile": "(repo_root: 'Path', cfg: 'dict[str, Any]', state_path: 'Path') -> 'tuple[dict[str, Any], Path, dict[str, Any], Path]'",
    "publication.profile_release_identity": "(profile: 'dict[str, Any]') -> 'str'",
    "publication.validate_candidate": "(repo_root: 'Path', path: 'Path', *, issue_id: 'str | None' = None, expected_proof_ref: 'dict[str, Any] | None' = None) -> 'dict[str, Any]'",
    "publication.validate_preview_approval": "(repo_root: 'Path', path: 'Path', *, issue_id: 'str | None' = None) -> 'dict[str, Any]'",
    "publication.validate_release_manifest": "(repo_root: 'Path', path: 'Path') -> 'dict[str, Any]'",
    "agent.validate_agent_state": "(repo_root: 'Path', cfg: 'dict[str, Any]', state: 'dict[str, Any]') -> 'list[str]'",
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
    routes = [r for r in plan["routes"] if r["issue_id"] == args.route]
    if len(routes) != 1:
        fail(f"route not unique/found: {args.route}")
    route = routes[0]
    short = route["short"]
    if route["short"] not in ("SP", "W34"):
        fail("route short invalid")
    if plan.get("expected_signatures") != EXPECTED_SIGNATURES:
        fail("plan expected_signatures differs from adapter expected map")

    pre_log = dp.CheckLog()
    index_raw = dp.read_regular(repo_root / ".git" / "index", "index")
    pre_ctx = dp.verify_route_inputs(plan, route, repo_root, pre_log, check_targets_absent=True, index_bytes=index_raw)
    pre_state_raw = pre_ctx["state_raw"]
    if dp.sha256_bytes(pre_state_raw) != route["state_sha256"]:
        fail("pre-state pin mismatch")
    # exact targets absent before build
    for key in ("freeze_rel", "manifest_rel"):
        if os.path.lexists(repo_root / route["new_paths"][key]):
            fail(f"target unexpectedly present before Freeze: {route['new_paths'][key]}")

    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))
    import scripts.survey_publication_v2 as publication
    import scripts.survey_profiled_freeze_v2 as profiled
    import scripts.survey_production_v2 as core
    import scripts.survey_agent_control_v2 as agent
    import scripts.survey_research_authority_v2 as low

    module_objs = {
        "publication": publication,
        "profiled": profiled,
        "core": core,
        "agent": agent,
        "low": low,
    }
    module_paths = {}
    for mod_name, mod in sorted(sys.modules.items()):
        if mod_name != "scripts" and not mod_name.startswith("scripts."):
            continue
        mod_file = getattr(mod, "__file__", None)
        if not mod_file:
            continue
        mod_path = pathlib.Path(mod_file).resolve()
        try:
            rel = mod_path.relative_to(repo_root).as_posix()
        except ValueError:
            fail(f"loaded module outside repo_root: {mod_name} {mod_path}")
        pin = plan["source_module_pins"].get(rel)
        if pin is None:
            fail(f"loaded module not pinned: {mod_name} {rel}")
        if mod_path.stat().st_size != pin["bytes"] or sha256_file(mod_path) != pin["sha256"]:
            fail(f"loaded module pin mismatch: {mod_name} {rel}")
        module_paths[mod_name] = {
            "path": str(mod_path),
            "rel": rel,
            "bytes": pin["bytes"],
            "sha256": pin["sha256"],
        }
    for key, obj in module_objs.items():
        if getattr(obj, "__file__", None) is None:
            fail(f"required module missing __file__: {key}")
    # Ensure required short aliases exist and are pinned.
    alias_map = {
        "publication": "scripts.survey_publication_v2",
        "profiled": "scripts.survey_profiled_freeze_v2",
        "core": "scripts.survey_production_v2",
        "agent": "scripts.survey_agent_control_v2",
        "low": "scripts.survey_research_authority_v2",
    }
    for alias, fullname in alias_map.items():
        if fullname not in module_paths:
            fail(f"alias module not loaded: {fullname}")
        module_paths[alias] = dict(module_paths[fullname])

    actual_signatures = {
        "publication.build_freeze": str(inspect.signature(publication.build_freeze)),
        "profiled._safe_state_profile": str(inspect.signature(profiled._safe_state_profile)),
        "publication.profile_release_identity": str(inspect.signature(publication.profile_release_identity)),
        "publication.validate_candidate": str(inspect.signature(publication.validate_candidate)),
        "publication.validate_preview_approval": str(inspect.signature(publication.validate_preview_approval)),
        "publication.validate_release_manifest": str(inspect.signature(publication.validate_release_manifest)),
        "agent.validate_agent_state": str(inspect.signature(agent.validate_agent_state)),
        "low.require_research_operation_ready": str(inspect.signature(low.require_research_operation_ready)),
    }
    if actual_signatures != EXPECTED_SIGNATURES:
        fail(f"actual signatures differ from expected: {actual_signatures}")

    cfg_path = repo_root / plan["config_pin"]["rel"]
    cfg = core.load_json(cfg_path)
    state_path = repo_root / route["state_rel"]
    # guarded validated State/Profile before any write
    state, profile_path, profile, source_root = profiled._safe_state_profile(repo_root, cfg, state_path)
    if state != pre_ctx["state"] or dp.json_bytes(state) != pre_state_raw:
        fail("_safe_state_profile State differs from pinned pre-state bytes")
    if pathlib.Path(profile_path).resolve() != (repo_root / route["profile_rel"]).resolve():
        fail("_safe_state_profile profile path mismatch")
    if pathlib.Path(source_root).resolve() != (repo_root / route["source_root"]).resolve():
        fail("_safe_state_profile source_root mismatch")
    if sha256_file(profile_path) != route["profile_sha256"] or profile_path.stat().st_size != route["profile_bytes"]:
        fail("_safe_state_profile profile pin mismatch")
    if profile != pre_ctx["profile"]:
        fail("_safe_state_profile profile JSON mismatch")
    if state.get("publication_revalidation_provenance") is not None or "publication_revalidation_provenance" in state:
        fail("revalidation pointer present; canonical mode required")
    # canonical Candidate and approval resolution (canonical mode)
    canonical_candidate = (pathlib.Path(source_root) / "publication/v2/publication-candidate-v2.json").resolve()
    candidate_path = (repo_root / route["candidate_rel"]).resolve()
    if candidate_path != canonical_candidate:
        fail("canonical candidate path mismatch")
    if candidate_path.is_symlink() or not candidate_path.is_file():
        fail("canonical candidate missing/unsafe")
    approval_ref = state.get("human_gate_provenance", {}).get("publication_preview")
    if not isinstance(approval_ref, dict) or set(approval_ref) != {"path", "sha256"}:
        fail("approval provenance shape invalid")
    approval_path = (repo_root / route["approval_rel"]).resolve()
    canonical_approval = (pathlib.Path(source_root) / cfg["state_authority"]["publication_preview_approval_path"]).resolve()
    if approval_path != canonical_approval:
        fail("canonical approval path mismatch")
    if approval_ref.get("path") != route["approval_rel"] or approval_ref.get("sha256") != route["approval_sha256"]:
        fail("approval provenance pin mismatch")
    if sha256_file(approval_path) != route["approval_sha256"] or approval_path.stat().st_size != route["approval_bytes"]:
        fail("approval file pin mismatch")
    if sha256_file(candidate_path) != route["candidate_sha256"] or candidate_path.stat().st_size != route["candidate_bytes"]:
        fail("candidate file pin mismatch")
    visual_path = (repo_root / route["visual_review_rel"]).resolve()
    if visual_path != (repo_root / pre_ctx["candidate"]["visual_review"]["path"]).resolve():
        fail("visual review path is not candidate pre-preview visual")
    if sha256_file(visual_path) != route["visual_review_sha256"]:
        fail("visual review pin mismatch")
    release_identity = publication.profile_release_identity(profile)
    if release_identity != route["release_identity"]:
        fail(f"profile release identity mismatch: {release_identity}")
    if pre_ctx["prior_checkpoint"].get("checkpoints") != []:
        fail("prior VALIDATED_DRAFT checkpoint checkpoints not empty")
    if os.path.lexists(repo_root / route["guard_rel"]):
        fail("DM022 guard present")
    freeze_path = (repo_root / route["new_paths"]["freeze_rel"]).resolve()
    manifest_path = (repo_root / route["new_paths"]["manifest_rel"]).resolve()
    if os.path.lexists(freeze_path) or os.path.lexists(manifest_path):
        fail("Freeze pair targets present before call")
    for label, target in (("Freeze record", freeze_path), ("Release manifest", manifest_path)):
        parent = target.parent
        if not parent.is_dir() or parent.is_symlink():
            fail(f"{label} parent missing/symlink: {parent}")
        try:
            parent.resolve().relative_to(repo_root)
        except ValueError:
            fail(f"{label} parent outside repo: {parent}")

    frozen_dt = dt.datetime.now(dt.timezone.utc)
    captured_utc = frozen_dt.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    captured_mono = time.monotonic()
    call_started = time.monotonic()
    prior_umask = os.umask(0o113)
    try:
        ret = publication.build_freeze(
            repo_root,
            candidate_path,
            approval_path,
            frozen_dt,
            freeze_path,
            manifest_path,
        )
    finally:
        os.umask(prior_umask)
    elapsed = time.monotonic() - call_started
    umask_window = {
        "window_umask": "0o113",
        "prior_umask": f"0o{prior_umask:03o}",
        "restored": True,
    }
    if not isinstance(ret, tuple) or len(ret) != 2:
        fail("build_freeze return shape invalid")
    ret_freeze, ret_manifest = ret
    if pathlib.Path(ret_freeze).resolve() != freeze_path or pathlib.Path(ret_manifest).resolve() != manifest_path:
        fail(f"build_freeze returned path mismatch: {ret}")

    post_log = dp.CheckLog()
    freeze_info = dp.verify_freeze_files(plan, route, repo_root, frozen_at=captured_utc, log=post_log)
    dp.verify_route_inputs(plan, route, repo_root, post_log, check_targets_absent=False)
    if dp.read_regular(state_path, "post-freeze State") != pre_state_raw:
        fail("State bytes changed during Freeze")
    if os.path.lexists(repo_root / route["guard_rel"]):
        fail("DM022 guard created during Freeze")
    result = {
        "schema": "rephase-1-freeze-adapter-result-v1",
        "status": "FREEZE_PAIR_INSTALLED",
        "route": route["issue_id"],
        "short": short,
        "repo_root": str(repo_root),
        "cwd": str(pathlib.Path.cwd().resolve()),
        "env": env_info,
        "plan": {"path": str(plan_path), "bytes": len(plan_bytes), "sha256": args.plan_sha256},
        "module_paths": module_paths,
        "signatures": actual_signatures,
        "preconditions": {
            "safe_state_profile": True,
            "state_sha256_before": route["state_sha256"],
            "profile_sha256": route["profile_sha256"],
            "candidate_sha256": route["candidate_sha256"],
            "approval_sha256": route["approval_sha256"],
            "visual_sha256": route["visual_review_sha256"],
            "pdf_sha256": route["pdf_sha256"],
            "canonical_candidate_path": route["candidate_rel"],
            "canonical_approval_path": route["approval_rel"],
            "release_identity": release_identity,
            "no_pointer": True,
            "guard_absent": True,
            "targets_absent_before": True,
            "prior_cp_checkpoints_empty": True,
            "readiness_checked_inside_build_freeze": True,
            "freeze_writer_umask_window_0o113_restored": True,
        },
        "frozen_at_captured_utc": captured_utc,
        "frozen_at_captured_monotonic": captured_mono,
        "umask_window": umask_window,
        "call": {
            "function": "survey_publication_v2.build_freeze",
            "args": {
                "repo_root": str(repo_root),
                "candidate_path": str(candidate_path),
                "approval_path": str(approval_path),
                "frozen_at_captured_utc": captured_utc,
                "freeze_path": str(freeze_path),
                "release_manifest_path": str(manifest_path),
            },
            "overrides": None,
        },
        "returned": {
            "freeze_path": str(pathlib.Path(ret_freeze).resolve()),
            "manifest_path": str(pathlib.Path(ret_manifest).resolve()),
            "freeze_bytes": freeze_info["freeze"]["bytes"],
            "freeze_sha256": freeze_info["freeze"]["sha256"],
            "manifest_bytes": freeze_info["manifest"]["bytes"],
            "manifest_sha256": freeze_info["manifest"]["sha256"],
        },
        "elapsed_sec": elapsed,
        "post": {
            "freeze": {k: v for k, v in freeze_info["freeze"].items() if k != "json"},
            "manifest": {k: v for k, v in freeze_info["manifest"].items() if k != "json"},
            "frozen_at": captured_utc,
            "release_identity": release_identity,
            "state_unchanged_sha256": route["state_sha256"],
            "guard_absent": True,
        },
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
