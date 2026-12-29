#!/usr/bin/env python3
"""Fresh compact supervisor for memo copy then SP and W34 Preview r1 approval recording."""
from __future__ import annotations

import ast
import datetime as dt
import hashlib
import inspect
import json
import os
import pathlib
import resource
import signal
import stat
import subprocess
import sys
import time
import traceback

sys.dont_write_bytecode = True

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import data_preflight as dp

SCRIPT = pathlib.Path(__file__).resolve()
PLAN_PATH = HERE / "plan.json"
ADAPTER_PATH = HERE / "adapter.py"
PREFLIGHT_PATH = HERE / "data_preflight.py"
WORKSPACE = dp.WS
V5_BLOCK_PINS_NAMES = dp.V5_BLOCK_PINS_EXPECTED_NAMES
FORBIDDEN_OLD_FUNCTIONS = dp.FORBIDDEN_OLD_FUNCTIONS


class SupervisorError(RuntimeError):
    pass


def sha256_file(path: pathlib.Path) -> str:
    return dp.sha256_file(path)


def load_plan() -> tuple[dict, bytes, str]:
    raw = dp.read_regular(PLAN_PATH, "plan.json")
    plan = dp.strict_json_object(raw, "plan.json")
    dp.assert_plan_contract(plan)
    own_pin = plan["scripts"]["supervisor"]
    if dp.rel_to_ws(SCRIPT) != own_pin["rel"]:
        raise SupervisorError("supervisor script path != plan")
    for key, path in (
        ("supervisor", SCRIPT),
        ("adapter", ADAPTER_PATH),
        ("data_preflight", PREFLIGHT_PATH),
    ):
        spec = plan["scripts"][key]
        if dp.rel_to_ws(path) != spec["rel"]:
            raise SupervisorError(f"{key} path != plan")
        if path.stat().st_size != spec["bytes"] or sha256_file(path) != spec["sha256"]:
            raise SupervisorError(f"{key} pin mismatch")
    return plan, raw, hashlib.sha256(raw).hexdigest()


def verify_helper_source(plan: dict) -> tuple[dict, dict]:
    spec = plan["helper_source"]
    helper_path = WORKSPACE / spec["rel"]
    dp.verify_path_pin(helper_path, spec, "helper source")
    raw = dp.read_regular(helper_path, "helper source")
    text = raw.decode("utf-8")
    tree = ast.parse(text, filename=str(helper_path))
    lines = text.splitlines()
    pin_map = plan["v5_block_pins"]
    found = {}
    selected = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            if node.name in pin_map:
                found[node.name] = hashlib.sha256(
                    "\n".join(lines[node.lineno - 1 : node.end_lineno]).encode("utf-8")
                ).hexdigest()
                selected.append(node)
    if set(found) != set(pin_map) or set(pin_map) != set(V5_BLOCK_PINS_NAMES):
        raise SupervisorError(f"v5 block set mismatch: {sorted(found)}")
    for name, expected in pin_map.items():
        if found[name] != expected:
            raise SupervisorError(f"v5 block hash mismatch: {name}")
    future = ast.ImportFrom(
        module="__future__", names=[ast.alias(name="annotations")], level=0
    )
    module = ast.Module(body=[future] + selected, type_ignores=[])
    ast.fix_missing_locations(module)
    namespace = {
        "__name__": "pinned_approval_v5_blocks",
        "dt": dt,
        "hashlib": hashlib,
        "json": json,
        "os": os,
        "pathlib": pathlib,
        "signal": signal,
        "stat": stat,
        "subprocess": subprocess,
        "sys": sys,
        "time": time,
        "traceback": traceback,
    }
    exec(compile(module, str(helper_path), "exec"), namespace)
    for name in FORBIDDEN_OLD_FUNCTIONS:
        if name in namespace:
            raise SupervisorError(f"forbidden old function loaded: {name}")
    run_supervised = namespace.get("run_supervised")
    if not callable(run_supervised):
        raise SupervisorError("run_supervised not loaded")
    sig = str(inspect.signature(run_supervised))
    expected_sig = "(argv, cwd, env, stdout_path, stderr_path, supervision_path, timeout_sec, grace_sec)"
    if sig != expected_sig:
        raise SupervisorError(f"run_supervised signature mismatch: {sig}")
    info = {
        "source_rel": spec["rel"],
        "source_bytes": len(raw),
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "v5_block_pins": dict(pin_map),
        "v5_blocks_verified": True,
        "loaded_helper_names": sorted(pin_map),
        "old_runner_functions_loaded": False,
        "run_supervised_signature": sig,
    }
    return namespace, info


def apply_constraints(plan: dict) -> dict:
    constraints = plan["constraints"]
    before = os.nice(0)
    os.nice(int(constraints["nice_increment"]))
    resource.setrlimit(
        resource.RLIMIT_AS,
        (int(constraints["rlimit_as_bytes"]), int(constraints["rlimit_as_bytes"])),
    )
    after = os.nice(0)
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    if soft != int(constraints["rlimit_as_bytes"]) or hard != int(constraints["rlimit_as_bytes"]):
        raise SupervisorError(f"RLIMIT_AS mismatch: {(soft, hard)}")
    if after < before + int(constraints["nice_increment"]):
        raise SupervisorError(f"nice increment mismatch: {before}->{after}")
    os.umask(int(constraints["child_umask"], 8))
    return {
        "nice_before": before,
        "nice_after": after,
        "requested_nice_increment": int(constraints["nice_increment"]),
        "rlimit_as_soft_bytes": soft,
        "rlimit_as_hard_bytes": hard,
        "child_umask": constraints["child_umask"],
        "serial": True,
        "retry_allowed": False,
        "cleanup_allowed": False,
    }


def build_child_env(scratch: pathlib.Path) -> dict:
    env = {
        "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
        "HOME": str(scratch / "iso-home"),
        "TMPDIR": str(scratch / "iso-tmp"),
        "XDG_CONFIG_HOME": str(scratch / "iso-xdg"),
        "XDG_CACHE_HOME": str(scratch / "iso-cache"),
        "LANG": "C",
        "LC_ALL": "C",
        "TZ": "UTC",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONUSERBASE": "/home/eariver/.local",
        "GIT_ASKPASS": "/bin/false",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_SYSTEM": "/dev/null",
        "GIT_NO_LAZY_FETCH": "1",
        "GIT_OPTIONAL_LOCKS": "0",
        "GIT_SSH_COMMAND": "/bin/false",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_ALLOW_PROTOCOL": "file",
    }
    for key in (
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
    ):
        if key in env:
            raise SupervisorError(f"forbidden env generated: {key}")
    return env


def validate_child_env(env: dict, scratch: pathlib.Path) -> dict:
    checks = {
        "no_forbidden_git_or_pythonpath": not any(
            k
            in (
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
            for k in env
        ),
        "isolated_home": env.get("HOME") == str(scratch / "iso-home") and pathlib.Path(env["HOME"]).is_dir() and not pathlib.Path(env["HOME"]).is_symlink(),
        "isolated_tmp": env.get("TMPDIR") == str(scratch / "iso-tmp") and pathlib.Path(env["TMPDIR"]).is_dir() and not pathlib.Path(env["TMPDIR"]).is_symlink(),
        "isolated_xdg": env.get("XDG_CONFIG_HOME") == str(scratch / "iso-xdg") and pathlib.Path(env["XDG_CONFIG_HOME"]).is_dir() and not pathlib.Path(env["XDG_CONFIG_HOME"]).is_symlink(),
        "isolated_cache": env.get("XDG_CACHE_HOME") == str(scratch / "iso-cache") and pathlib.Path(env["XDG_CACHE_HOME"]).is_dir() and not pathlib.Path(env["XDG_CACHE_HOME"]).is_symlink(),
        "pythonuserbase": env.get("PYTHONUSERBASE") == "/home/eariver/.local",
        "bytecode_disabled": env.get("PYTHONDONTWRITEBYTECODE") == "1",
        "no_lazy_fetch": env.get("GIT_NO_LAZY_FETCH") == "1",
        "optional_locks_disabled": env.get("GIT_OPTIONAL_LOCKS") == "0",
        "no_system_config": env.get("GIT_CONFIG_NOSYSTEM") == "1",
        "no_global_config": env.get("GIT_CONFIG_GLOBAL") == "/dev/null",
        "no_external_config": env.get("GIT_CONFIG_SYSTEM") == "/dev/null",
        "file_transport_only": env.get("GIT_ALLOW_PROTOCOL") == "file",
        "terminal_prompt_disabled": env.get("GIT_TERMINAL_PROMPT") == "0",
    }
    if not all(checks.values()):
        raise SupervisorError(f"child env policy failed: {checks}")
    return checks


def write_failure(run_dir: pathlib.Path, stage: str, exc: BaseException, extra: dict | None = None) -> pathlib.Path | None:
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    payload = {
        "schema": "rephase-1-preview-approval-failure-v1",
        "status": "FAILED",
        "operation": "record-publication-preview-r1",
        "stage": stage,
        "utc": dp.utc(),
        "error": {
            "type": type(exc).__name__,
            "message": str(exc),
            "traceback": traceback.format_exc(),
        },
        "extra": extra or {},
    }
    path = run_dir / f"failure-{stage}-{stamp}.json"
    try:
        if not os.path.lexists(path):
            return pathlib.Path(dp.write_json_exclusive(path, payload)["path"])
        path = run_dir / f"failure-{stage}-{stamp}-pid{os.getpid()}.json"
        return pathlib.Path(dp.write_json_exclusive(path, payload)["path"])
    except BaseException:
        return None


def copy_memo_exclusive(plan: dict, copy: pathlib.Path, run_dir: pathlib.Path, plan_sha: str) -> dict:
    src_rel = plan["memo_source"]["rel"]
    src = WORKSPACE / src_rel
    src_meta = dp.verify_path_pin(
        src,
        {"bytes": plan["memo_source"]["bytes"], "sha256": plan["memo_source"]["sha256"]},
        "memo source",
    )
    dest = copy / plan["memo_dest_rel"]
    parent = dest.parent
    if not parent.is_dir() or parent.is_symlink():
        raise SupervisorError(f"memo destination parent invalid: {parent}")
    if os.path.lexists(dest):
        raise SupervisorError(f"memo destination already present: {dest}")
    data = dp.read_regular(src, "memo source")
    if len(data) != src_meta["bytes"] or hashlib.sha256(data).hexdigest() != src_meta["sha256"]:
        raise SupervisorError("memo source changed before exclusive copy")
    fd = os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o664)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise SupervisorError("short memo write")
            off += n
        os.fsync(fd)
    finally:
        os.close(fd)
    dest_meta = dp.verify_path_pin(
        dest,
        {"bytes": plan["memo_source"]["bytes"], "sha256": plan["memo_source"]["sha256"]},
        "memo destination",
    )
    if dest_meta["mode"] != "0o664":
        dest_meta = {"mode": dest_meta["mode"]}
        raise SupervisorError(f"memo destination mode unexpected: {dest_meta}")
    record = {
        "schema": "rephase-1-preview-approval-memo-copy-v1",
        "status": "MEMO_COPIED_EXCLUSIVE",
        "utc": dp.utc(),
        "plan_sha256": plan_sha,
        "source": {"rel": src_rel, "bytes": src_meta["bytes"], "sha256": src_meta["sha256"]},
        "destination": {
            "rel": plan["memo_dest_rel"],
            "bytes": dest_meta["bytes"],
            "sha256": dest_meta["sha256"],
            "mode": dest_meta["mode"],
            "nlink": dest_meta["nlink"],
        },
        "exclusive_create": True,
        "bytes_equal": True,
        "one_copy_only": True,
    }
    ref = dp.write_json_exclusive(run_dir / "memo-copy.json", record)
    return {"record": record, "pin": ref}


def build_adapter_argv(plan: dict, plan_sha: str, route: dict, copy: pathlib.Path) -> list[str]:
    return [
        "python3",
        "-B",
        str(ADAPTER_PATH),
        "--repo-root",
        str(copy),
        "--plan",
        str(PLAN_PATH),
        "--plan-sha256",
        plan_sha,
        "--route",
        route["issue_id"],
        "--expected-commit-sha",
        plan["expected_commit_sha"],
        "--expected-revision",
        str(plan["expected_revision"]),
        "--reviewed-by",
        plan["reviewed_by"],
        "--review-reference",
        plan["review_reference"],
        "--memo-sha256",
        plan["memo_source"]["sha256"],
        "--memo-bytes",
        str(plan["memo_source"]["bytes"]),
    ]


def verify_adapter_stdout(plan: dict, route: dict, copy: pathlib.Path, plan_sha: str, out: dict, plan_meta: dict) -> None:
    if out.get("schema") != "rephase-1-preview-approval-adapter-result-v1":
        raise SupervisorError("adapter result schema mismatch")
    if out.get("status") != "APPROVAL_RECORDED" or out.get("route") != route["issue_id"] or out.get("short") != route["short"]:
        raise SupervisorError("adapter result status/route mismatch")
    if out.get("repo_root") != str(copy) or out.get("cwd") != str(copy):
        raise SupervisorError("adapter result repo/cwd mismatch")
    if out.get("plan", {}).get("sha256") != plan_sha:
        raise SupervisorError("adapter result plan sha mismatch")
    if out.get("signatures") != plan["expected_signatures"]:
        raise SupervisorError("adapter result signatures mismatch")
    mods = out.get("module_paths", {})
    for name in ("hg", "core", "agent", "publication", "low"):
        row = mods.get(name)
        if not isinstance(row, dict):
            raise SupervisorError(f"adapter module path missing: {name}")
        rel = row.get("rel")
        if rel not in plan["source_module_pins"]:
            raise SupervisorError(f"adapter module not pinned: {name} {rel}")
        pin = plan["source_module_pins"][rel]
        if row.get("sha256") != pin["sha256"] or row.get("bytes") != pin["bytes"]:
            raise SupervisorError(f"adapter module pin mismatch: {name}")
    pre = out.get("preconditions", {})
    if not (
        pre.get("memo_destination_verified") is True
        and pre.get("route_pending_verified") is True
        and pre.get("guard_absent") is True
        and pre.get("outputs_absent_before") is True
        and pre.get("state_sha256_before") == plan_meta["state_pin"]["sha256"]
        and pre.get("candidate_sha256_before") == plan_meta["candidate_pin"]["sha256"]
        and pre.get("pdf_sha256_before") == plan_meta["pdf_pin"]["sha256"]
    ):
        raise SupervisorError(f"adapter precondition flags/hashes mismatch: {pre}")
    captured = dp.canonical_utc_seconds(out.get("reviewed_at_captured_utc", ""))
    if captured != out.get("reviewed_at_captured_utc"):
        raise SupervisorError("adapter captured UTC not canonical seconds")
    call = out.get("call", {})
    if call != {
        "expected_revision": plan["expected_revision"],
        "reviewed_commit_sha": plan["expected_commit_sha"],
        "reviewed_by": plan["reviewed_by"],
        "review_reference": plan["review_reference"],
    }:
        raise SupervisorError("adapter call binding mismatch")
    returned = out.get("returned", {})
    if returned.get("state_path") != str(copy / plan_meta["state_rel"]):
        raise SupervisorError("adapter returned state path mismatch")
    if pathlib.Path(returned.get("record_path", "")).resolve() != (copy / plan_meta["record_rel"]).resolve():
        raise SupervisorError("adapter returned record path mismatch")
    if pathlib.Path(returned.get("index_path", "")).resolve() != (copy / plan_meta["index_rel"]).resolve():
        raise SupervisorError("adapter returned index path mismatch")
    if returned.get("updated_state_matches_disk") is not True:
        raise SupervisorError("adapter returned state disk mismatch")
    if not isinstance(out.get("elapsed_sec"), (int, float)) or out["elapsed_sec"] < 0:
        raise SupervisorError("adapter elapsed invalid")
    if out.get("post_verification", {}).get("failed") != 0:
        raise SupervisorError("adapter post verification failed")


def main() -> int:
    started_utc = dp.utc()
    started_mono = time.monotonic()
    run_dir: pathlib.Path | None = None
    scratch: pathlib.Path | None = None
    completed: list[dict] = []
    extra_ctx: dict = {}
    plan = None
    pre_ctx = None
    try:
        plan, plan_bytes, plan_sha = load_plan()
        helper_ns, helper_info = verify_helper_source(plan)
        constraints = apply_constraints(plan)

        pre_summary, pre_ctx = dp.run_preflight(PLAN_PATH, expect_memo_absent=True)
        copy = pre_ctx["copy"]
        source = pre_ctx["source"]
        bare = pre_ctx["bare"]
        meta = pre_ctx["route_meta"]
        pre_trees = pre_ctx["trees"]

        run_dir = WORKSPACE / plan["run_dir_rel"]
        scratch = pathlib.Path(plan["scratch_path"])
        if os.path.lexists(run_dir):
            raise SupervisorError(f"run dir already exists: {run_dir}")
        if os.path.lexists(scratch):
            raise SupervisorError(f"scratch already exists: {scratch}")
        if not str(scratch).startswith("/tmp/opencode/"):
            raise SupervisorError("scratch not under /tmp/opencode")
        for protected in (copy, copy / ".git", source, bare, WORKSPACE / ".git"):
            if str(scratch).startswith(str(protected) + os.sep) or str(protected).startswith(str(scratch) + os.sep):
                raise SupervisorError(f"scratch overlaps protected {protected}")
        os.mkdir(run_dir, 0o775)
        os.makedirs(scratch, exist_ok=False)
        for name in ("iso-home", "iso-tmp", "iso-xdg", "iso-cache"):
            os.mkdir(scratch / name, 0o775)
        env = build_child_env(scratch)
        env_checks = validate_child_env(env, scratch)

        pre_ref = dp.write_json_exclusive(
            run_dir / "pre-observation.json",
            {
                "schema": "rephase-1-preview-approval-pre-observation-v1",
                "status": "PRE_PASS",
                "utc": dp.utc(),
                "operation": "record-publication-preview-r1",
                "plan": {"path": str(PLAN_PATH), "bytes": len(plan_bytes), "sha256": plan_sha},
                "supervisor": plan["scripts"]["supervisor"],
                "adapter": plan["scripts"]["adapter"],
                "data_preflight": plan["scripts"]["data_preflight"],
                "helper": helper_info,
                "constraints": constraints,
                "preflight": pre_summary,
                "env": env,
                "env_checks": env_checks,
            },
        )
        start_ref = dp.write_json_exclusive(
            run_dir / "run-start.json",
            {
                "schema": "rephase-1-preview-approval-run-start-v1",
                "status": "RUNNING",
                "operation": "record-publication-preview-r1",
                "scope": "MEMO_THEN_SP_THEN_W34_PREVIEW_R1_APPROVAL_RECORDING",
                "started_utc": started_utc,
                "plan": {"path": str(PLAN_PATH), "bytes": len(plan_bytes), "sha256": plan_sha},
                "supervisor": plan["scripts"]["supervisor"],
                "adapter": plan["scripts"]["adapter"],
                "data_preflight": plan["scripts"]["data_preflight"],
                "helper": helper_info,
                "constraints": constraints,
                "env": env,
                "env_checks": env_checks,
                "pre_observation": pre_ref,
                "route_order": [r["short"] for r in plan["routes"]],
            },
        )
        refusal_ref = dp.write_json_exclusive(
            run_dir / "refusal-data-test.json",
            {
                "schema": "rephase-1-preview-approval-refusal-data-test-v1",
                "status": "PRE_OPERATION_CHECKS_PASS",
                "utc": dp.utc(),
                "plan_sha256": plan_sha,
                "preflight_verdict": pre_summary["verdict"],
                "preflight_checks": pre_summary["checks"],
                "refusal_self_tests": pre_summary["self_tests"],
                "preflight_script_compiled": pre_summary["scripts"]["data_preflight"]["compiled"],
                "adapter_script_compiled": pre_summary["scripts"]["adapter"]["compiled"],
                "supervisor_script_compiled": pre_summary["scripts"]["supervisor"]["compiled"],
                "helper_blocks_verified": helper_info["v5_blocks_verified"],
                "expected_signatures_count": len(plan["expected_signatures"]),
                "memo_destination_absent": pre_summary["paths"]["memo_dest_absent"],
                "run_dir_absent_before_create": pre_summary["paths"]["run_dir_absent"],
                "scratch_absent_before_create": pre_summary["paths"]["scratch_absent"],
                "guards_absent": {s: pre_summary["routes"][s]["guard_absent_lexists"] for s in ("SP", "W34")},
                "outputs_absent": {s: pre_summary["routes"][s]["gate_outputs_absent_lexists"] for s in ("SP", "W34")},
                "next_publication_preview_revision": {s: pre_summary["routes"][s]["review_index"]["next_publication_preview_revision"] for s in ("SP", "W34")},
                "pre_observation": pre_ref,
                "run_start": start_ref,
                "no_api_call_or_runtime_write_before_this_record": True,
            },
        )

        memo_result = copy_memo_exclusive(plan, copy, run_dir, plan_sha)
        memo_path = copy / plan["memo_dest_rel"]
        memo_text = memo_path.read_bytes()
        if memo_text != dp.read_regular(WORKSPACE / plan["memo_source"]["rel"], "memo source"):
            raise SupervisorError("memo destination != source after exclusive copy")
        memo_tree = dp.walk_tree(copy, True)
        memo_log = dp.CheckLog()
        memo_delta = dp.verify_post_worktree_change(
            pre_trees["copy_worktree"],
            memo_tree,
            {plan["memo_dest_rel"]},
            set(),
            memo_log,
            "post:memo",
        )
        prev_tree = memo_tree
        memo_checks = memo_log.summary()

        results: dict[str, dict] = {}
        for route in plan["routes"]:
            short = route["short"]
            issue = route["issue_id"]
            rmeta = meta[short]
            timeout_sec = int(route["timeout_sec"])
            if timeout_sec != plan["constraints"]["timeouts_sec"][short]:
                raise SupervisorError(f"timeout mismatch {short}")
            grace = int(plan["constraints"]["term_grace_sec"])
            pre_log = dp.CheckLog()
            dp.verify_route_pending(plan, rmeta, copy, pre_log, expect_memo_absent=False)
            for other_short in ("SP", "W34"):
                if other_short == short:
                    continue
                if other_short not in results:
                    dp.verify_route_pending(plan, meta[other_short], copy, pre_log, expect_memo_absent=False)
            cur_tree = dp.walk_tree(copy, True)
            if cur_tree["files"] != prev_tree["files"]:
                raise SupervisorError(f"copy worktree changed unexpectedly before {short}")
            data_path = run_dir / f"{short}-DATA.json"
            marker_path = run_dir / f"raw-marker-{short}-approval.json"
            real_path = run_dir / f"{short}-REAL.json"
            stdout_path = run_dir / f"{short}-approval.stdout.log"
            stderr_path = run_dir / f"{short}-approval.stderr.log"
            supervision_path = run_dir / f"{short}-approval-supervision.json"
            post_path = run_dir / f"{short}-post.json"
            for p in (data_path, marker_path, real_path, stdout_path, stderr_path, supervision_path, post_path):
                if os.path.lexists(p):
                    raise SupervisorError(f"run output path unexpectedly present: {p}")
            argv = build_adapter_argv(plan, plan_sha, route, copy)
            data_record = {
                "schema": "rephase-1-preview-approval-data-v1",
                "status": "DATA_PASS",
                "step_key": f"{short}_APPROVAL",
                "route": issue,
                "short": short,
                "utc": dp.utc(),
                "plan_sha256": plan_sha,
                "supervisor_sha256": plan["scripts"]["supervisor"]["sha256"],
                "adapter_sha256": plan["scripts"]["adapter"]["sha256"],
                "previous_tree_summary": dp.tree_summary(prev_tree),
                "current_tree_summary": dp.tree_summary(cur_tree),
                "previous_equals_current": True,
                "memo_copy_pin": memo_result["pin"],
                "memo_dest_pin": memo_result["record"]["destination"],
                "route_pins_checked": {
                    "state_sha256": rmeta["state_pin"]["sha256"],
                    "candidate_sha256": rmeta["candidate_pin"]["sha256"],
                    "pdf_sha256": rmeta["pdf_pin"]["sha256"],
                    "review_index_sha256": rmeta["review_index_pin"]["sha256"],
                    "work_branch": rmeta["work_branch"],
                    "next_publication_preview_revision": 1,
                },
                "command_argv": argv,
                "command_cwd": str(copy),
                "timeout_sec": timeout_sec,
                "term_grace_sec": grace,
                "child_umask": plan["constraints"]["child_umask"],
                "env_checks": env_checks,
                "env": env,
                "pending_recheck": pre_log.summary(),
            }
            data_ref = dp.write_json_exclusive(data_path, data_record)
            marker_payload = {
                "schema": "rephase-1-preview-approval-marker-v1",
                "step_key": f"{short}_APPROVAL",
                "kind": "human_preview_r1_approval_recording",
                "operation": "record-publication-preview-r1",
                "route": issue,
                "short": short,
                "created_utc": dp.utc(),
                "plan_sha256": plan_sha,
                "supervisor_sha256": plan["scripts"]["supervisor"]["sha256"],
                "adapter_sha256": plan["scripts"]["adapter"]["sha256"],
                "expected_commit_sha": plan["expected_commit_sha"],
                "reviewed_by": plan["reviewed_by"],
                "review_reference": plan["review_reference"],
                "expected_revision": plan["expected_revision"],
                "argv": argv,
                "cwd": str(copy),
                "timeout_sec": timeout_sec,
                "term_grace_sec": grace,
                "child_umask": plan["constraints"]["child_umask"],
                "data": data_ref,
                "exclusive": True,
            }
            marker_ref = dp.write_json_exclusive(marker_path, marker_payload)
            if os.path.lexists(real_path) or not marker_path.is_file() or marker_path.is_symlink():
                raise SupervisorError("REAL precondition marker missing/alias")
            marker_bytes = marker_path.read_bytes()
            if len(marker_bytes) != marker_ref["bytes"] or hashlib.sha256(marker_bytes).hexdigest() != marker_ref["sha256"]:
                raise SupervisorError("marker bytes changed before REAL")
            real_record = {
                "schema": "rephase-1-preview-approval-real-v1",
                "status": "REAL_PREFLIGHT_PASS",
                "step_key": f"{short}_APPROVAL",
                "route": issue,
                "short": short,
                "utc": dp.utc(),
                "plan_sha256": plan_sha,
                "preflight_verdict": pre_summary["verdict"],
                "data": data_ref,
                "marker": marker_ref,
                "pending_recheck": pre_log.summary(),
                "command_argv": argv,
                "command_cwd": str(copy),
                "timeout_sec": timeout_sec,
                "term_grace_sec": grace,
                "child_umask": plan["constraints"]["child_umask"],
            }
            real_ref = dp.write_json_exclusive(real_path, real_record)
            extra_ctx = {"route": short, "run_dir": str(run_dir), "real": real_ref, "marker": marker_ref}
            supervision = helper_ns["run_supervised"](
                argv,
                str(copy),
                env,
                str(stdout_path),
                str(stderr_path),
                str(supervision_path),
                timeout_sec,
                grace,
            )
            if not isinstance(supervision, dict):
                raise SupervisorError("run_supervised returned non-dict")
            sup_raw = dp.read_regular(supervision_path, "supervision record")
            sup_file = dp.strict_json_object(sup_raw, "supervision record")
            if sup_file != supervision:
                raise SupervisorError("supervision file differs from returned record")
            if supervision.get("timeout_sec") != timeout_sec or supervision.get("term_grace_sec") != grace:
                raise SupervisorError("child supervision timeout/grace mismatch")
            if supervision.get("timed_out") is not False or supervision.get("term_sent") is not False or supervision.get("kill_sent") is not False:
                raise SupervisorError(f"child timed out/signalled: {supervision}")
            if supervision.get("exception") is not None:
                raise SupervisorError(f"child supervision exception: {supervision.get('exception')}")
            if supervision.get("returncode") != 0 or supervision.get("leader_reaped") is not True:
                raise SupervisorError(f"child failed rc={supervision.get('returncode')}")
            if supervision.get("group_cleanup_failed") is not False or supervision.get("group_gone_after_reap") is not True:
                raise SupervisorError("child process group not cleanly gone")
            if supervision.get("residual_members_at_normal_exit"):
                raise SupervisorError("child residual group members observed")
            if supervision.get("stderr_bytes") != 0 or stderr_path.stat().st_size != 0:
                raise SupervisorError("child stderr nonempty")
            stdout_bytes = stdout_path.read_bytes()
            if supervision.get("stdout_bytes") != len(stdout_bytes) or supervision.get("stdout_sha256") != hashlib.sha256(stdout_bytes).hexdigest():
                raise SupervisorError("child stdout pin mismatch with supervision")
            if supervision.get("stderr_sha256") != hashlib.sha256(b"").hexdigest():
                raise SupervisorError("child stderr sha mismatch")
            child_out = dp.strict_json_object(stdout_bytes, f"{short} adapter stdout")
            verify_adapter_stdout(plan, route, copy, plan_sha, child_out, rmeta)

            post_tree = dp.walk_tree(copy, True)
            delta_log = dp.CheckLog()
            allowed_new = {
                rmeta["approval_rel"],
                rmeta["snapshot_rel"],
                rmeta["record_rel"],
            }
            allowed_modified = {rmeta["state_rel"], rmeta["index_rel"]}
            route_delta = dp.verify_post_worktree_change(
                prev_tree, post_tree, allowed_new, allowed_modified, delta_log, f"post:{short}:worktree"
            )
            post_git = dp.walk_tree(copy / ".git", False)
            git_log = dp.CheckLog()
            git_delta = dp.verify_post_git_unchanged(
                {"copy_git": pre_trees["copy_git"], "index": {"copy": pre_summary["index"]["copy"]}},
                {"copy_git": post_git, "index": {"copy": pre_summary["index"]["copy"]}},
                git_log,
            )
            post_log = dp.CheckLog()
            post_summary = dp.verify_route_post(
                plan,
                rmeta,
                copy,
                pre_ctx["pre_state_bytes"][short],
                pre_ctx["pre_arch_bytes"][short],
                child_out,
                post_log,
            )
            if short == "SP":
                other_log = dp.CheckLog()
                dp.verify_route_pending(plan, meta["W34"], copy, other_log, expect_memo_absent=False)
                other_check = {"W34_pending_after_SP": other_log.summary()}
            else:
                other_log = dp.CheckLog()
                sp_post = dp.verify_route_post(
                    plan,
                    meta["SP"],
                    copy,
                    pre_ctx["pre_state_bytes"]["SP"],
                    pre_ctx["pre_arch_bytes"]["SP"],
                    results["SP"]["child_out"],
                    other_log,
                )
                other_check = {"SP_post_still_valid_after_W34": sp_post, "checks": other_log.summary()}
            post_record = {
                "schema": "rephase-1-preview-approval-post-v1",
                "status": "POST_PASS",
                "step_key": f"{short}_APPROVAL",
                "route": issue,
                "short": short,
                "utc": dp.utc(),
                "plan_sha256": plan_sha,
                "supervisor_sha256": plan["scripts"]["supervisor"]["sha256"],
                "adapter_sha256": plan["scripts"]["adapter"]["sha256"],
                "data": data_ref,
                "marker": marker_ref,
                "real": real_ref,
                "stdout": {"path": str(stdout_path), "bytes": len(stdout_bytes), "sha256": hashlib.sha256(stdout_bytes).hexdigest()},
                "stderr": {"path": str(stderr_path), "bytes": 0, "sha256": hashlib.sha256(b"").hexdigest()},
                "supervision": {"path": str(supervision_path), "bytes": len(sup_raw), "sha256": hashlib.sha256(sup_raw).hexdigest()},
                "child_supervision": supervision,
                "child_result": child_out,
                "worktree_delta": route_delta,
                "worktree_delta_checks": delta_log.summary(),
                "copy_git_unchanged": git_delta,
                "copy_git_checks": git_log.summary(),
                "route_post": post_summary,
                "route_post_checks": post_log.summary(),
                "other_route_checks": other_check,
                "post_tree_summary": dp.tree_summary(post_tree),
                "guard_absent_after": True,
                "runtime_writes_exact": True,
            }
            post_ref = dp.write_json_exclusive(post_path, post_record)
            step_summary = {
                "status": "PASS",
                "step_key": f"{short}_APPROVAL",
                "route": issue,
                "short": short,
                "timeout_sec": timeout_sec,
                "term_grace_sec": grace,
                "child_elapsed_sec": child_out["elapsed_sec"],
                "reviewed_at": child_out["reviewed_at_captured_utc"],
                "state_sha256": post_summary["files"]["state"]["sha256"],
                "approval_sha256": post_summary["files"]["approval"]["sha256"],
                "snapshot_sha256": post_summary["files"]["snapshot"]["sha256"],
                "record_sha256": post_summary["files"]["record"]["sha256"],
                "index_sha256": post_summary["files"]["index"]["sha256"],
                "files": {
                    "data": data_ref,
                    "marker": marker_ref,
                    "real": real_ref,
                    "stdout": {"path": str(stdout_path), "bytes": len(stdout_bytes), "sha256": hashlib.sha256(stdout_bytes).hexdigest()},
                    "stderr": {"path": str(stderr_path), "bytes": 0, "sha256": hashlib.sha256(b"").hexdigest()},
                    "supervision": {"path": str(supervision_path), "bytes": len(sup_raw), "sha256": hashlib.sha256(sup_raw).hexdigest()},
                    "post": post_ref,
                },
            }
            results[short] = {
                "child_out": child_out,
                "post_summary": post_summary,
                "summary": step_summary,
                "post_tree": post_tree,
            }
            completed.append(step_summary)
            prev_tree = post_tree

        final_tree = dp.walk_tree(copy, True)
        final_log = dp.CheckLog()
        all_new = {plan["memo_dest_rel"]}
        all_modified: set[str] = set()
        for route in plan["routes"]:
            m = meta[route["short"]]
            all_new.update({m["approval_rel"], m["snapshot_rel"], m["record_rel"]})
            all_modified.update({m["state_rel"], m["index_rel"]})
        all_delta = dp.verify_post_worktree_change(
            pre_trees["copy_worktree"], final_tree, all_new, all_modified, final_log, "post:all:worktree"
        )
        final_git = dp.walk_tree(copy / ".git", False)
        git_log = dp.CheckLog()
        final_git_delta = dp.verify_post_git_unchanged(
            {"copy_git": pre_trees["copy_git"], "index": {"copy": pre_summary["index"]["copy"]}},
            {"copy_git": final_git, "index": {"copy": pre_summary["index"]["copy"]}},
            git_log,
        )
        source_worktree_final = dp.walk_tree(source, True)
        source_git_final = dp.walk_tree(source / ".git", False)
        bare_final = dp.walk_tree(bare, True)
        final_log.equal("post:all:source", source_worktree_final, pre_trees["source_worktree"], "source worktree unchanged exact")
        final_log.equal("post:all:source", source_git_final, pre_trees["source_git"], "source git unchanged exact")
        final_log.equal("post:all:bare", bare_final, pre_trees["bare"], "bare unchanged exact")
        display_log = dp.CheckLog()
        machine = dp.load_machine(plan, display_log)
        dp.verify_key_files(machine, display_log)
        dp.verify_display_and_original(plan, machine, copy, source, display_log, compare_copy=False)
        dp.verify_authority(plan, display_log)
        final_post_log = dp.CheckLog()
        final_post = {}
        for short in ("SP", "W34"):
            m = meta[short]
            final_post[short] = dp.verify_route_post(
                plan,
                m,
                copy,
                pre_ctx["pre_state_bytes"][short],
                pre_ctx["pre_arch_bytes"][short],
                results[short]["child_out"],
                final_post_log,
            )
        for short in ("SP", "W34"):
            final_post_log.equal(
                "final",
                (copy / meta[short]["state_rel"]).exists(),
                True,
                f"{short} state exists",
            )
            final_post_log.equal(
                "final",
                hashlib.sha256((copy / meta[short]["state_rel"]).read_bytes()).hexdigest(),
                final_post[short]["files"]["state"]["sha256"],
                f"{short} final state stable",
            )
        post_ob_ref = dp.write_json_exclusive(
            run_dir / "post-observation.json",
            {
                "schema": "rephase-1-preview-approval-post-observation-v1",
                "status": "POST_ALL_PASS",
                "utc": dp.utc(),
                "plan_sha256": plan_sha,
                "all_worktree_delta": all_delta,
                "all_worktree_checks": final_log.summary(),
                "copy_git_unchanged": final_git_delta,
                "copy_git_checks": git_log.summary(),
                "original_source_and_bare_unchanged": True,
                "display_key_authority_unchanged": display_log.summary(),
                "both_routes_post": final_post,
                "both_routes_post_checks": final_post_log.summary(),
                "memo_copy": memo_result,
                "memo_delta_checks": memo_checks,
            },
        )
        ended_utc = dp.utc()
        elapsed = time.monotonic() - started_mono
        evidence = {
            "schema": "rephase-1-preview-approval-run-evidence-v1",
            "status": "PUBLICATION_PREVIEW_R1_APPROVAL_RECORDED_PASS",
            "verdict": "PUBLICATION_PREVIEW_R1_APPROVAL_RECORDED_PASS_PENDING_INDEPENDENT_CHECK",
            "operation": "record-publication-preview-r1",
            "scope": "ONE_MEMO_THEN_SP_THEN_W34_PREVIEW_R1_APPROVAL_RECORDING",
            "started_utc": started_utc,
            "ended_utc": ended_utc,
            "elapsed_sec": elapsed,
            "run_dir": str(run_dir),
            "scratch": str(scratch),
            "plan": {"path": str(PLAN_PATH), "bytes": len(plan_bytes), "sha256": plan_sha},
            "supervisor": plan["scripts"]["supervisor"],
            "adapter": plan["scripts"]["adapter"],
            "data_preflight": plan["scripts"]["data_preflight"],
            "helper": helper_info,
            "constraints": constraints,
            "env": env,
            "env_checks": env_checks,
            "pre_observation": pre_ref,
            "run_start": start_ref,
            "refusal_data_test": refusal_ref,
            "memo_copy": memo_result,
            "completed_steps": completed,
            "completed_step_count": len(completed),
            "expected_step_count": len(plan["routes"]),
            "step_order": [r["short"] for r in plan["routes"]],
            "post_observation": post_ob_ref,
            "final_worktree_delta": all_delta,
            "final_routes": {
                s: {
                    "reviewed_at": results[s]["child_out"]["reviewed_at_captured_utc"],
                    "state_sha256": final_post[s]["files"]["state"]["sha256"],
                    "approval_sha256": final_post[s]["files"]["approval"]["sha256"],
                    "snapshot_sha256": final_post[s]["files"]["snapshot"]["sha256"],
                    "record_sha256": final_post[s]["files"]["record"]["sha256"],
                    "index_sha256": final_post[s]["files"]["index"]["sha256"],
                    "next_action": final_post[s]["next_action"],
                    "terminal_reason": final_post[s]["terminal_reason"],
                    "human_gates": final_post[s]["human_gates"],
                    "machine_checkpoints": final_post[s]["machine_checkpoints"],
                }
                for s in ("SP", "W34")
            },
            "no_retry": True,
            "no_cleanup": True,
            "no_commit_push_network_production": True,
            "independent_post_check_required": True,
        }
        ev_ref = dp.write_json_exclusive(run_dir / "run-evidence.json", evidence)
        print(json.dumps({
            "status": evidence["verdict"],
            "run_evidence": ev_ref,
            "completed_steps": [s["short"] for s in completed],
            "elapsed_sec": elapsed,
            "final_routes": evidence["final_routes"],
        }, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except BaseException as exc:
        if run_dir is not None and os.path.isdir(run_dir):
            partial = {}
            if plan is not None and pre_ctx is not None:
                copy = pre_ctx["copy"]
                paths = [copy / plan["memo_dest_rel"]]
                for route in plan["routes"]:
                    m = pre_ctx["route_meta"][route["short"]]
                    paths.extend(
                        copy / m[key]
                        for key in ("approval_rel", "snapshot_rel", "record_rel", "state_rel", "index_rel")
                    )
                for p in paths:
                    if os.path.lexists(p):
                        st = os.lstat(p)
                        if stat.S_ISREG(st.st_mode):
                            partial[dp.rel_to_ws(p)] = {
                                "bytes": st.st_size,
                                "sha256": sha256_file(p),
                                "mode": dp.mode_str(st.st_mode),
                                "nlink": int(st.st_nlink),
                            }
                        else:
                            partial[dp.rel_to_ws(p)] = {"nonregular": True}
            fail_ref = write_failure(run_dir, "supervisor", exc, {
                **extra_ctx,
                "completed_steps": completed,
                "partial_observations": partial,
            })
            if fail_ref is not None:
                print(json.dumps({"status": "FAILED", "failure_file": str(fail_ref), "error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False, indent=2), file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
