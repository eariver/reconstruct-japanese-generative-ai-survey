#!/usr/bin/env python3
"""Compact serial supervisor for W34-only weekly-02 Freeze, stage validation and advance at SP post baseline."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import resource
import stat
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
FORBIDDEN_FLAGS = ("--recorded-at", "--implementation-sha", "--frozen-at")


class SupervisorError(RuntimeError):
    pass


def sha256_file(path: pathlib.Path) -> str:
    return dp.sha256_file(path)


def load_plan() -> tuple[dict, bytes, str]:
    raw = dp.read_regular(PLAN_PATH, "plan.json")
    plan = dp.strict_json_object(raw, "plan.json")
    dp.assert_plan_contract(plan)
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
        "schema": "rephase-1-freeze-failure-v1",
        "status": "FAILED",
        "operation": "isolated-weekly-freeze-02",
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


def step_argv(plan: dict, plan_sha: str, route: dict, step: str, copy: pathlib.Path) -> list[str]:
    np = route["new_paths"]
    if step == "FREEZE":
        argv = [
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
        ]
    elif step == "STAGE_VALIDATION":
        argv = [
            "python3",
            "-B",
            "-m",
            "scripts.survey_stage_validation_v2",
            "--repo-root",
            str(copy),
            "--state",
            route["state_rel"],
            "--artifact",
            f"freeze-record={np['freeze_rel']}",
            "--artifact",
            f"release-manifest={np['manifest_rel']}",
            "--artifact",
            f"visual-review-record={route['visual_review_rel']}",
            "--output",
            np["report_rel"],
        ]
    elif step == "ADVANCE":
        argv = [
            "python3",
            "-B",
            "-m",
            "scripts.survey_agent_control_v2",
            "--repo-root",
            str(copy),
            "advance-stage",
            "--state",
            route["state_rel"],
            "--artifact",
            f"freeze-record={np['freeze_rel']}",
            "--artifact",
            f"release-manifest={np['manifest_rel']}",
            "--artifact",
            f"visual-review-record={route['visual_review_rel']}",
            "--reviews",
            np["review_input_rel"],
            "--summary",
            route["summary"],
        ]
    else:
        raise SupervisorError(f"unknown step: {step}")
    if any(flag in argv for flag in FORBIDDEN_FLAGS):
        raise SupervisorError("forbidden override flag in argv")
    return argv


def verify_supervision(
    supervision: dict,
    supervision_path: pathlib.Path,
    stdout_path: pathlib.Path,
    stderr_path: pathlib.Path,
    timeout_sec: int,
    grace_sec: int,
) -> bytes:
    sup_raw = dp.read_regular(supervision_path, "supervision record")
    sup_file = dp.strict_json_object(sup_raw, "supervision record")
    if sup_file != supervision:
        raise SupervisorError("supervision file differs from returned record")
    if supervision.get("timeout_sec") != timeout_sec or supervision.get("term_grace_sec") != grace_sec:
        raise SupervisorError("child supervision timeout/grace mismatch")
    if supervision.get("timed_out") is not False or supervision.get("term_sent") is not False or supervision.get("kill_sent") is not False:
        raise SupervisorError(f"child timed out/signalled: {supervision.get('events')}")
    if supervision.get("exception") is not None:
        raise SupervisorError(f"child supervision exception: {supervision.get('exception')}")
    if supervision.get("returncode") != 0 or supervision.get("leader_reaped") is not True:
        raise SupervisorError(f"child failed rc={supervision.get('returncode')} leader_reaped={supervision.get('leader_reaped')}")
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
    return stdout_bytes


def verify_stage_cli_stdout(route: dict, copy: pathlib.Path, stdout_bytes: bytes) -> None:
    expected = (str(copy.resolve() / route["new_paths"]["report_rel"]) + "\n").encode("utf-8")
    if stdout_bytes != expected:
        raise SupervisorError(f"stage validation stdout mismatch: {stdout_bytes!r} != {expected!r}")


def verify_advance_cli_stdout(route: dict, stdout_bytes: bytes) -> dict:
    try:
        text = stdout_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SupervisorError(f"advance stdout not utf-8: {exc}") from exc
    obj = dp.strict_json_object(stdout_bytes, "advance-stage stdout")
    expected = {
        "state": route["state_rel"],
        "checkpoint": route["new_paths"]["checkpoint_rel"],
        "lifecycle_state": "FROZEN",
        "next_action": "stage:release",
        "terminal_reason": None,
    }
    if obj != expected:
        raise SupervisorError(f"advance-stage stdout mismatch: {obj}")
    if text != json.dumps(expected, indent=2) + "\n":
        raise SupervisorError("advance-stage stdout formatting mismatch")
    return obj


def partial_observations(plan: dict, copy: pathlib.Path) -> dict:
    out = {}
    for route in plan["routes"]:
        for key, rel in list(route["new_paths"].items()) + [("state", route["state_rel"])]:
            p = copy / rel
            if os.path.lexists(p):
                st = os.lstat(p)
                if stat.S_ISREG(st.st_mode):
                    out[rel] = {
                        "bytes": st.st_size,
                        "sha256": sha256_file(p),
                        "mode": dp.mode_str(st.st_mode),
                        "nlink": int(st.st_nlink),
                    }
                else:
                    out[rel] = {"nonregular": True}
    return out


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
        constraints = apply_constraints(plan)
        pre_summary, pre_ctx = dp.run_preflight(PLAN_PATH, keep_context=True)
        helper_ns = pre_ctx["helper_ns"]
        helper_info = pre_ctx["helper_info"]
        copy = pre_ctx["copy"]
        bare = pre_ctx["bare"]
        pre_worktree = pre_ctx["pre_worktree"]
        pre_copy_git = pre_ctx["pre_copy_git"]
        pre_bare = pre_ctx["pre_bare"]
        route_posts: dict[str, dict] = {}
        route_context = pre_ctx["route_context"]

        run_dir = WORKSPACE / plan["run_dir_rel"]
        scratch = pathlib.Path(plan["scratch_path"])
        if os.path.lexists(run_dir):
            raise SupervisorError(f"run dir already exists: {run_dir}")
        if os.path.lexists(scratch):
            raise SupervisorError(f"scratch already exists: {scratch}")
        if not str(scratch).startswith("/tmp/opencode/"):
            raise SupervisorError("scratch not under /tmp/opencode")
        for protected in (copy, copy / ".git", bare, WORKSPACE / ".git"):
            if str(scratch).startswith(str(protected) + os.sep) or str(protected).startswith(str(scratch) + os.sep):
                raise SupervisorError(f"scratch overlaps protected {protected}")
        run_dir.parent.mkdir(parents=True, exist_ok=True)
        os.mkdir(run_dir, 0o775)
        os.makedirs(scratch, exist_ok=False)
        for name in ("iso-home", "iso-tmp", "iso-xdg", "iso-cache"):
            os.mkdir(scratch / name, 0o775)
        env = build_child_env(scratch)
        env_checks = validate_child_env(env, scratch)

        pre_ref = dp.write_json_exclusive(
            run_dir / "pre-observation.json",
            {
                "schema": "rephase-1-freeze-pre-observation-v1",
                "status": "PRE_PASS",
                "utc": dp.utc(),
                "operation": "isolated-weekly-freeze-02",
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
                "schema": "rephase-1-freeze-run-start-v1",
                "status": "RUNNING",
                "operation": "isolated-weekly-freeze-02",
                "scope": "W34_ONLY_FREEZE_STAGE_AND_ADVANCE_TO_FROZEN_AT_SP_POST_BASELINE",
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
                "step_order": [f"{o['short']}:{o['step']}" for o in plan["operations"]],
            },
        )

        prev_tree = pre_worktree
        for route in plan["routes"]:
            short = route["short"]
            issue = route["issue_id"]
            route_posts[short] = {}
            for step in ("FREEZE", "STAGE_VALIDATION", "ADVANCE"):
                step_key = f"{short}_{step}"
                timeout_sec = int(route["timeout_sec"])
                grace = int(plan["constraints"]["term_grace_sec"])
                cur_tree = dp.walk_tree(copy, True)
                eq_log = dp.CheckLog()
                eq_log.equal(
                    f"chain:{short}:{step}",
                    dp.trees_equal(prev_tree, cur_tree),
                    True,
                    "worktree equals previous verified post",
                )
                data_log = dp.CheckLog()
                prediction = dp.step_preconditions(
                    plan,
                    route,
                    step,
                    copy,
                    pre_ctx["pre_states"][short]["raw"],
                    route_posts[short],
                    data_log,
                )
                argv = step_argv(plan, plan_sha, route, step, copy)
                step_files = {
                    "data": run_dir / f"{short}-{step}-DATA.json",
                    "marker": run_dir / f"raw-marker-{short}-{step.lower()}.json",
                    "real": run_dir / f"{short}-{step}-REAL.json",
                    "stdout": run_dir / f"{short}-{step.lower()}.stdout.log",
                    "stderr": run_dir / f"{short}-{step.lower()}.stderr.log",
                    "supervision": run_dir / f"{short}-{step.lower()}-supervision.json",
                    "post": run_dir / f"{short}-{step}-post.json",
                    "review_install": run_dir / f"{short}-review-input-install.json",
                }
                for p in step_files.values():
                    if os.path.lexists(p):
                        raise SupervisorError(f"run output path unexpectedly present: {p}")
                data_record = {
                    "schema": "rephase-1-freeze-data-v1",
                    "status": "DATA_PASS",
                    "step_key": step_key,
                    "route": issue,
                    "short": short,
                    "step": step,
                    "utc": dp.utc(),
                    "plan_sha256": plan_sha,
                    "supervisor_sha256": plan["scripts"]["supervisor"]["sha256"],
                    "adapter_sha256": plan["scripts"]["adapter"]["sha256"],
                    "data_preflight_sha256": plan["scripts"]["data_preflight"]["sha256"],
                    "previous_tree_summary": dp.tree_summary(prev_tree),
                    "current_tree_summary": dp.tree_summary(cur_tree),
                    "previous_equals_current": True,
                    "step_preconditions": data_log.summary(),
                    "predictions": prediction,
                    "command_argv": argv,
                    "command_cwd": str(copy),
                    "timeout_sec": timeout_sec,
                    "term_grace_sec": grace,
                    "child_umask": plan["constraints"]["child_umask"],
                    "env_checks": env_checks,
                    "env": env,
                }
                data_ref = dp.write_json_exclusive(step_files["data"], data_record)
                marker_payload = {
                    "schema": "rephase-1-freeze-marker-v1",
                    "step_key": step_key,
                    "kind": f"isolated_freeze_{step.lower()}",
                    "operation": "isolated-weekly-freeze-02",
                    "route": issue,
                    "short": short,
                    "step": step,
                    "created_utc": dp.utc(),
                    "plan_sha256": plan_sha,
                    "supervisor_sha256": plan["scripts"]["supervisor"]["sha256"],
                    "adapter_sha256": plan["scripts"]["adapter"]["sha256"],
                    "data_preflight_sha256": plan["scripts"]["data_preflight"]["sha256"],
                    "argv": argv,
                    "cwd": str(copy),
                    "timeout_sec": timeout_sec,
                    "term_grace_sec": grace,
                    "child_umask": plan["constraints"]["child_umask"],
                    "data": data_ref,
                    "exclusive": True,
                }
                marker_ref = dp.write_json_exclusive(step_files["marker"], marker_payload)
                if os.path.lexists(step_files["real"]) or not step_files["marker"].is_file() or step_files["marker"].is_symlink():
                    raise SupervisorError("REAL precondition marker missing/alias")
                marker_bytes = step_files["marker"].read_bytes()
                if len(marker_bytes) != marker_ref["bytes"] or hashlib.sha256(marker_bytes).hexdigest() != marker_ref["sha256"]:
                    raise SupervisorError("marker bytes changed before REAL")
                real_log = dp.CheckLog()
                dp.real_preconditions(plan, route, step, copy, prediction, real_log)
                real_record = {
                    "schema": "rephase-1-freeze-real-v1",
                    "status": "REAL_PREFLIGHT_PASS",
                    "step_key": step_key,
                    "route": issue,
                    "short": short,
                    "step": step,
                    "utc": dp.utc(),
                    "plan_sha256": plan_sha,
                    "data": data_ref,
                    "marker": marker_ref,
                    "real_preconditions": real_log.summary(),
                    "predictions": prediction,
                    "command_argv": argv,
                    "command_cwd": str(copy),
                    "timeout_sec": timeout_sec,
                    "term_grace_sec": grace,
                    "child_umask": plan["constraints"]["child_umask"],
                }
                real_ref = dp.write_json_exclusive(step_files["real"], real_record)
                extra_ctx = {
                    "route": short,
                    "step": step,
                    "run_dir": str(run_dir),
                    "data": data_ref,
                    "marker": marker_ref,
                    "real": real_ref,
                }
                review_install = None
                review_install_ref = None
                if step == "ADVANCE":
                    install_log = dp.CheckLog()
                    review_install = dp.install_review_input_exclusive(
                        plan, route, copy, prediction["report"], install_log
                    )
                    if review_install["sha256"] != prediction["review_input_expected"]["sha256"]:
                        raise SupervisorError("installed review input differs from prediction")
                    review_install_ref = dp.write_json_exclusive(
                        step_files["review_install"],
                        {
                            "schema": "rephase-1-freeze-review-input-install-v1",
                            "status": "REVIEW_INPUT_INSTALLED_EXCLUSIVE_AFTER_REPORT_PASS",
                            "step_key": step_key,
                            "route": issue,
                            "short": short,
                            "utc": dp.utc(),
                            "plan_sha256": plan_sha,
                            "report": {
                                "rel": prediction["report"]["rel"],
                                "bytes": prediction["report"]["bytes"],
                                "sha256": prediction["report"]["sha256"],
                                "recorded_at": prediction["report"]["recorded_at"],
                            },
                            "installed": review_install,
                            "checks": install_log.summary(),
                        },
                    )
                step_start_utc = dp.utc()
                step_start_mono = time.monotonic()
                extra_ctx["child_started_utc"] = step_start_utc
                supervision = helper_ns["run_supervised"](
                    argv,
                    str(copy),
                    env,
                    str(step_files["stdout"]),
                    str(step_files["stderr"]),
                    str(step_files["supervision"]),
                    timeout_sec,
                    grace,
                )
                if not isinstance(supervision, dict):
                    raise SupervisorError("run_supervised returned non-dict")
                step_end_utc = dp.utc()
                step_end_mono = time.monotonic()
                child_window = [step_start_utc, step_end_utc]
                stdout_bytes = verify_supervision(
                    supervision,
                    step_files["supervision"],
                    step_files["stdout"],
                    step_files["stderr"],
                    timeout_sec,
                    grace,
                )
                child_result: dict
                if step == "FREEZE":
                    child_out = dp.strict_json_object(stdout_bytes, "freeze adapter stdout")
                    dp.verify_adapter_result(plan, route, plan_sha, copy, child_out)
                    frozen_at = dp.canonical_utc_seconds(child_out["frozen_at_captured_utc"])
                    dp.verify_in_window(frozen_at, child_window[0], child_window[1], dp.CheckLog(), "freeze frozen_at")
                    # explicit window assertion (CheckLog above would raise on failure)
                    child_result = {"kind": "ADAPTER", "result": child_out}
                elif step == "STAGE_VALIDATION":
                    verify_stage_cli_stdout(route, copy, stdout_bytes)
                    child_result = {"kind": "CLI", "stdout_exact_path": str(copy.resolve() / route["new_paths"]["report_rel"])}
                else:
                    adv_out = verify_advance_cli_stdout(route, stdout_bytes)
                    child_result = {"kind": "CLI", "result": adv_out}

                post_log = dp.CheckLog()
                post_tree = dp.walk_tree(copy, True)
                dp.verify_route_protected_files(plan, route, copy, post_log)
                allowed_new, allowed_modified = dp.route_step_allowed(route, step)
                delta = dp.verify_step_delta(
                    prev_tree,
                    post_tree,
                    allowed_new,
                    allowed_modified,
                    post_log,
                    f"post:{short}:{step}:worktree",
                )
                post_git = dp.walk_tree(copy / ".git", False)
                git_log = dp.CheckLog()
                git_log.equal(
                    f"post:{short}:{step}:git",
                    dp.trees_equal(pre_copy_git, post_git),
                    True,
                    "copy .git unchanged exact",
                )
                if step == "FREEZE":
                    frozen_at = dp.canonical_utc_seconds(child_out["frozen_at_captured_utc"])
                    dp.verify_in_window(frozen_at, child_window[0], child_window[1], post_log, "freeze frozen_at")
                    freeze_info = dp.verify_freeze_files(plan, route, copy, frozen_at=frozen_at, log=post_log)
                    post_log.equal(
                        f"post:{short}:{step}",
                        child_out["returned"]["freeze_sha256"],
                        freeze_info["freeze"]["sha256"],
                        "adapter returned freeze sha matches file",
                    )
                    post_log.equal(
                        f"post:{short}:{step}",
                        child_out["returned"]["freeze_bytes"],
                        freeze_info["freeze"]["bytes"],
                        "adapter returned freeze bytes match file",
                    )
                    post_log.equal(
                        f"post:{short}:{step}",
                        child_out["returned"]["manifest_sha256"],
                        freeze_info["manifest"]["sha256"],
                        "adapter returned manifest sha matches file",
                    )
                    post_log.equal(
                        f"post:{short}:{step}",
                        child_out["returned"]["manifest_bytes"],
                        freeze_info["manifest"]["bytes"],
                        "adapter returned manifest bytes match file",
                    )
                    if dp.read_regular(copy / route["state_rel"], "post-freeze State") != pre_ctx["pre_states"][short]["raw"]:
                        raise SupervisorError("State bytes changed during Freeze")
                    if os.path.lexists(copy / route["guard_rel"]):
                        raise SupervisorError("guard present after Freeze")
                    step_post = {
                        "freeze": freeze_info["freeze"],
                        "manifest": freeze_info["manifest"],
                        "frozen_at": frozen_at,
                        "child_window": child_window,
                        "state_unchanged_sha256": route["state_sha256"],
                        "guard_absent": True,
                    }
                elif step == "STAGE_VALIDATION":
                    prev_freeze = route_posts[short]["FREEZE"]
                    freeze_info = dp.verify_freeze_files(plan, route, copy, frozen_at=prev_freeze["frozen_at"], log=post_log)
                    post_log.equal(f"post:{short}:{step}", freeze_info["freeze"]["sha256"], prev_freeze["freeze"]["sha256"], "freeze unchanged")
                    post_log.equal(f"post:{short}:{step}", freeze_info["manifest"]["sha256"], prev_freeze["manifest"]["sha256"], "manifest unchanged")
                    report_info = dp.verify_stage_report(plan, route, copy, freeze_info, child_window=child_window, log=post_log)
                    if dp.read_regular(copy / route["state_rel"], "post-validation State") != pre_ctx["pre_states"][short]["raw"]:
                        raise SupervisorError("State bytes changed during stage validation")
                    step_post = {
                        "freeze": freeze_info["freeze"],
                        "manifest": freeze_info["manifest"],
                        "report": report_info,
                        "child_window": child_window,
                        "state_unchanged_sha256": route["state_sha256"],
                    }
                else:
                    prev_freeze = route_posts[short]["FREEZE"]
                    prev_report = route_posts[short]["STAGE_VALIDATION"]
                    freeze_info = dp.verify_freeze_files(plan, route, copy, frozen_at=prev_freeze["frozen_at"], log=post_log)
                    post_log.equal(f"post:{short}:{step}", freeze_info["freeze"]["sha256"], prev_freeze["freeze"]["sha256"], "freeze unchanged")
                    post_log.equal(f"post:{short}:{step}", freeze_info["manifest"]["sha256"], prev_freeze["manifest"]["sha256"], "manifest unchanged")
                    report_info = dp.verify_stage_report(
                        plan,
                        route,
                        copy,
                        freeze_info,
                        child_window=prev_report["child_window"],
                        log=post_log,
                    )
                    post_log.equal(f"post:{short}:{step}", report_info["sha256"], prev_report["report"]["sha256"], "report unchanged")
                    review_bytes = dp.read_regular(copy / route["new_paths"]["review_input_rel"], "installed review input")
                    post_log.equal(f"post:{short}:{step}", dp.sha256_bytes(review_bytes), review_install["sha256"], "review input bytes unchanged")
                    post_log.equal(f"post:{short}:{step}", dp.mode_str(os.lstat(copy / route["new_paths"]["review_input_rel"]).st_mode), route["modes"]["review_input"], "review input mode")
                    checkpoint_info = dp.verify_checkpoint(
                        plan,
                        route,
                        copy,
                        report_info,
                        review_install,
                        child_window=child_window,
                        log=post_log,
                    )
                    state_info = dp.verify_post_state(
                        plan,
                        route,
                        copy,
                        pre_ctx["pre_states"][short]["raw"],
                        checkpoint_info,
                        log=post_log,
                    )
                    step_post = {
                        "freeze": freeze_info["freeze"],
                        "manifest": freeze_info["manifest"],
                        "report": report_info,
                        "review_input": review_install,
                        "checkpoint": checkpoint_info,
                        "state": state_info,
                        "child_window": child_window,
                        "controls": state_info["controls"],
                        "guard_absent": True,
                    }
                post_record = {
                    "schema": "rephase-1-freeze-post-v1",
                    "status": "POST_PASS",
                    "step_key": step_key,
                    "route": issue,
                    "short": short,
                    "step": step,
                    "utc": dp.utc(),
                    "plan_sha256": plan_sha,
                    "supervisor_sha256": plan["scripts"]["supervisor"]["sha256"],
                    "adapter_sha256": plan["scripts"]["adapter"]["sha256"],
                    "data_preflight_sha256": plan["scripts"]["data_preflight"]["sha256"],
                    "data": data_ref,
                    "marker": marker_ref,
                    "real": real_ref,
                    "review_input_install": review_install_ref,
                    "stdout": {
                        "path": str(step_files["stdout"]),
                        "bytes": len(stdout_bytes),
                        "sha256": hashlib.sha256(stdout_bytes).hexdigest(),
                    },
                    "stderr": {"path": str(step_files["stderr"]), "bytes": 0, "sha256": hashlib.sha256(b"").hexdigest()},
                    "supervision": {
                        "path": str(step_files["supervision"]),
                        "bytes": step_files["supervision"].stat().st_size,
                        "sha256": sha256_file(step_files["supervision"]),
                    },
                    "child_supervision": supervision,
                    "child_result": child_result,
                    "child_window": child_window,
                    "child_wall_elapsed_sec": step_end_mono - step_start_mono,
                    "worktree_delta": delta,
                    "worktree_post_checks": post_log.summary(),
                    "copy_git_unchanged": True,
                    "copy_git_checks": git_log.summary(),
                    "step_post": step_post,
                    "post_tree_summary": dp.tree_summary(post_tree),
                    "runtime_writes_exact": True,
                }
                post_ref = dp.write_json_exclusive(step_files["post"], post_record)
                route_posts[short][step] = step_post
                step_summary = {
                    "status": "PASS",
                    "step_key": step_key,
                    "route": issue,
                    "short": short,
                    "step": step,
                    "timeout_sec": timeout_sec,
                    "term_grace_sec": grace,
                    "child_wall_elapsed_sec": step_end_mono - step_start_mono,
                    "child_window": child_window,
                    "files": {
                        "data": data_ref,
                        "marker": marker_ref,
                        "real": real_ref,
                        "stdout": {
                            "path": str(step_files["stdout"]),
                            "bytes": len(stdout_bytes),
                            "sha256": hashlib.sha256(stdout_bytes).hexdigest(),
                        },
                        "stderr": {"path": str(step_files["stderr"]), "bytes": 0, "sha256": hashlib.sha256(b"").hexdigest()},
                        "supervision": {
                            "path": str(step_files["supervision"]),
                            "bytes": step_files["supervision"].stat().st_size,
                            "sha256": sha256_file(step_files["supervision"]),
                        },
                        "post": post_ref,
                        "review_input_install": review_install_ref,
                    },
                    "post_summary": {
                        "state_sha256": step_post.get("state", {}).get("sha256")
                        or step_post.get("state_unchanged_sha256"),
                        "freeze_sha256": step_post["freeze"]["sha256"],
                        "manifest_sha256": step_post["manifest"]["sha256"],
                        "report_sha256": step_post.get("report", {}).get("sha256"),
                        "checkpoint_sha256": step_post.get("checkpoint", {}).get("sha256"),
                        "review_input_sha256": step_post.get("review_input", {}).get("sha256"),
                    },
                }
                completed.append(step_summary)
                prev_tree = post_tree

        final_tree = dp.walk_tree(copy, True)
        final_log = dp.CheckLog()
        all_new: dict[str, str] = {}
        all_mod: dict[str, str] = {}
        for route in plan["routes"]:
            np = route["new_paths"]
            m = route["modes"]
            all_new.update(
                {
                    np["freeze_rel"]: m["freeze"],
                    np["manifest_rel"]: m["manifest"],
                    np["report_rel"]: m["report"],
                    np["review_input_rel"]: m["review_input"],
                    np["checkpoint_rel"]: m["checkpoint"],
                }
            )
            all_mod[route["state_rel"]] = m["state"]
        final_delta = dp.verify_step_delta(
            pre_worktree, final_tree, all_new, all_mod, final_log, "final:all:worktree"
        )
        final_git = dp.walk_tree(copy / ".git", False)
        final_git_log = dp.CheckLog()
        final_git_log.equal("final:git", dp.trees_equal(pre_copy_git, final_git), True, "copy .git unchanged exact")
        final_bare = dp.walk_tree(bare, False)
        final_bare_log = dp.CheckLog()
        final_bare_log.equal("final:bare", dp.trees_equal(pre_bare, final_bare), True, "bare unchanged exact")
        final_protected_log = dp.CheckLog()
        for route in plan["routes"]:
            dp.verify_route_protected_files(plan, route, copy, final_protected_log)
        sp_baseline_log = dp.CheckLog()
        sp_baseline_final = dp.verify_sp_post_baseline(plan, copy, sp_baseline_log)
        final_routes = {}
        for route in plan["routes"]:
            short = route["short"]
            sp = route_posts[short]["ADVANCE"]
            state_raw = dp.read_regular(copy / route["state_rel"], f"final {short} State")
            state = dp.strict_json_object(state_raw, f"final {short} State")
            final_log.equal(f"final:{short}", dp.sha256_bytes(state_raw), sp["state"]["sha256"], "final state matches post pin")
            final_log.equal(f"final:{short}", state.get("lifecycle_state"), "FROZEN", "final lifecycle FROZEN")
            final_log.equal(f"final:{short}", state.get("next_action"), "stage:release", "final next_action")
            final_log.equal(f"final:{short}", state.get("terminal_reason"), None, "final terminal_reason")
            final_log.equal(f"final:{short}", state.get("machine_checkpoints", {}).get("freeze"), "passed", "final freeze checkpoint")
            final_log.equal(f"final:{short}", state.get("machine_checkpoints", {}).get("release"), "pending", "final release checkpoint")
            final_log.equal(
                f"final:{short}",
                state.get("checkpoint_provenance", {}).get("freeze"),
                {"path": route["new_paths"]["checkpoint_rel"], "sha256": sp["checkpoint"]["sha256"]},
                "final freeze provenance",
            )
            final_log.equal(f"final:{short}", len(state.get("history", [])), 10, "final history length")
            final_log.equal(f"final:{short}", state["history"][-1]["from"], "RELEASE_CANDIDATE", "final history from")
            final_log.equal(f"final:{short}", state["history"][-1]["to"], "FROZEN", "final history to")
            final_log.equal(f"final:{short}", state["history"][-1]["recorded_at"], sp["checkpoint"]["recorded_at"], "final history recorded_at")
            final_log.equal(f"final:{short}", state["history"][-1]["repository_commit_sha"], plan["expected_commit_sha"], "final history implementation")
            final_log.equal(f"final:{short}", state.get("human_gates"), route["pre_state_controls"]["human_gates"], "final human gates")
            final_log.equal(f"final:{short}", os.path.lexists(copy / route["guard_rel"]), False, "final guard absent")
            for rel in route.get("absent_release_paths", []):
                final_log.equal(f"final:{short}", os.path.lexists(copy / rel), False, f"final release output absent: {rel}")
            for key in ("freeze_rel", "manifest_rel"):
                pin_file = dp.read_regular(copy / route["new_paths"][key], f"final {key}")
                final_log.equal(f"final:{short}", dp.sha256_bytes(pin_file), sp[key]["sha256"], f"final {key} pin unchanged")
            report_final = dp.read_regular(copy / route["new_paths"]["report_rel"], "final report")
            final_log.equal(f"final:{short}", dp.sha256_bytes(report_final), sp["report"]["sha256"], "final report pin unchanged")
            review_final = dp.read_regular(copy / route["new_paths"]["review_input_rel"], "final review input")
            final_log.equal(f"final:{short}", dp.sha256_bytes(review_final), sp["review_input"]["sha256"], "final review input pin unchanged")
            cp_final = dp.read_regular(copy / route["new_paths"]["checkpoint_rel"], "final checkpoint")
            final_log.equal(f"final:{short}", dp.sha256_bytes(cp_final), sp["checkpoint"]["sha256"], "final checkpoint pin unchanged")
            final_routes[short] = {
                "state_sha256": sp["state"]["sha256"],
                "freeze_sha256": sp["freeze"]["sha256"],
                "manifest_sha256": sp["manifest"]["sha256"],
                "report_sha256": sp["report"]["sha256"],
                "review_input_sha256": sp["review_input"]["sha256"],
                "checkpoint_sha256": sp["checkpoint"]["sha256"],
                "checkpoint_recorded_at": sp["checkpoint"]["recorded_at"],
                "frozen_at": sp["freeze"]["frozen_at"],
                "report_recorded_at": sp["report"]["recorded_at"],
                "release_identity": route["release_identity"],
                "lifecycle_state": "FROZEN",
                "next_action": "stage:release",
                "terminal_reason": None,
                "human_gates": state.get("human_gates"),
                "machine_checkpoints": state.get("machine_checkpoints"),
                "history_rows": 10,
            }
        post_ob_ref = dp.write_json_exclusive(
            run_dir / "post-observation.json",
            {
                "schema": "rephase-1-freeze-post-observation-v1",
                "status": "POST_ALL_PASS",
                "utc": dp.utc(),
                "plan_sha256": plan_sha,
                "final_worktree_delta": final_delta,
                "final_worktree_checks": final_log.summary(),
                "copy_git_unchanged": True,
                "copy_git_checks": final_git_log.summary(),
                "bare_unchanged": True,
                "bare_checks": final_bare_log.summary(),
                "protected_inputs_unchanged": True,
                "protected_input_checks": final_protected_log.summary(),
                "sp_post_baseline_preserved": True,
                "sp_post_baseline_checks": sp_baseline_log.summary(),
                "sp_post_baseline": sp_baseline_final,
                "final_routes": final_routes,
            },
        )
        ended_utc = dp.utc()
        elapsed = time.monotonic() - started_mono
        evidence = {
            "schema": "rephase-1-freeze-run-evidence-v1",
            "status": "WEEKLY_02_FREEZE_TO_FROZEN_PASS",
            "verdict": "WEEKLY_02_FREEZE_ADVANCE_TO_FROZEN_PASS_PENDING_INDEPENDENT_CHECK",
            "operation": "isolated-weekly-freeze-02",
            "scope": "W34_ONLY_GUARDED_FREEZE_STAGE_VALIDATION_ADVANCE_TO_FROZEN_AT_SP_POST_BASELINE",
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
            "completed_steps": completed,
            "completed_step_count": len(completed),
            "expected_step_count": 3,
            "step_order": [f"{o['short']}:{o['step']}" for o in plan["operations"]],
            "post_observation": post_ob_ref,
            "final_worktree_delta": final_delta,
            "sp_post_baseline_preserved": True,
            "sp_post_baseline_checks": sp_baseline_log.summary(),
            "final_routes": final_routes,
            "no_retry": True,
            "no_cleanup": True,
            "no_release_workflow": True,
            "no_commit_push_network_production": True,
            "independent_post_check_required": True,
        }
        ev_ref = dp.write_json_exclusive(run_dir / "run-evidence.json", evidence)
        print(json.dumps({
            "status": evidence["verdict"],
            "run_evidence": ev_ref,
            "completed_steps": [s["step_key"] for s in completed],
            "elapsed_sec": elapsed,
            "final_routes": final_routes,
        }, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except BaseException as exc:
        if run_dir is not None and os.path.isdir(run_dir):
            partial = partial_observations(plan, pre_ctx["copy"]) if plan is not None and pre_ctx is not None else {}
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
