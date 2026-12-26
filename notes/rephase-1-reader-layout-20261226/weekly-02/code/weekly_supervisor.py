#!/usr/bin/env python3
"""Weekly-only recovery supervisor for fresh run-weekly-02.

Read-only preparation/self-check and later W34-only source/readback sequence.
Pure supervision helpers are loaded only from the reviewed, pinned
source-operation supervisor source as checked-pinned AST blocks; its old
run_sequence/main/execute functions are never loaded or executed.
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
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

WS = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
PACKET = WS / "notes/rephase-1-reader-layout-20261226"
WEEKLY = PACKET / "weekly-02"
CODE_DIR = WEEKLY / "code"
SCRIPT = pathlib.Path(__file__).resolve()
OLD_SUPERVISOR = PACKET / "source-operation/code/source_supervisor.py"
OLD_SUPERVISOR_PIN = (53467, "3ec11f40b9cfeea8ff11c459ae4e083226c44a1e454e3b6a62dcabbdcdc86b17")
SOOP = WEEKLY
PLAN_SCHEMA = "rephase-1-reader-weekly-recovery-v1"
CONFIRM_SCHEMA = "rephase-1-reader-weekly-recovery-confirmation-v1"
OPERATION = "run-weekly-02"
SCOPE = "W34_SEQUENCE_FROM_SP_RECEIPT_POST"
CHILD_UMASK = 0o002
PYTHONUSERBASE = "/home/eariver/.local"
LOW_PRIORITY_NICE = 10
RLIMIT_AS_BYTES = 4 * 1024 ** 3
V5_BLOCK_PINS = {
    "PrepError": "13e0635335c13d5dfc99245883c2e6146da90c920d7eccc07432dac4bf379f96",
    "utc": "998daeed48de9ebad96104713ab9a26b62528115d94e6a9726216631473736a7",
    "s256_file": "1ad5b51d93ca3b6e97275d987a958104a2408ddb87fe18724d5f694f968bbdd0",
    "write_json_x": "ba63268b80eb5f5bbb9f2b8163c9fc21e2c3341dfe508e650162161398fb220d",
    "write_json_replace": "ded3c6c66943e1ed851dc283d90272ece1f88e9c99200994bb67588dbc69bcb5",
    "_proc_live_members": "e8ef4b35c79a5f4cbb199d836366a577c6e3fce921b75a03e704132feb53dcab",
    "_proc_group_members": "5e2119c23a28a45b93e4b8d29d97ddf169443efa1d54c838d5d77c6618ef54e3",
    "_observe_group_after_reap": "45d3937e9f8816b45d89fe872d625ed024d99ac11b3213a2fb1dfdabc34ff797",
    "_observe_leader": "ccf46cce644598df0b5649253a91594d4143cf99f9b722c7b36a809d8594b27f",
    "run_supervised": "d016c4bff4328da3a3cf06c3656d672ed573b08d1be089fa2c80bcd476bd083e",
}
PURE_HELPER_WHITELIST = (
    "PrepError", "utc", "s256_file", "write_json_x", "write_json_replace",
    "_proc_live_members", "_proc_group_members", "_observe_group_after_reap",
    "_observe_leader", "run_supervised", "s256_bytes", "jdigest", "mstr",
    "path_inside", "read_json_regular", "walk_tree", "snapshot_state",
    "state_hashes", "states_equal", "validate_plan_confirmation",
    "validate_run_paths", "resolve_env", "verify_pin_list",
    "precondition_checks", "data_check", "real_preflight",
    "validate_stdout_spec", "validate_readback_binding", "verify_post_step",
    "raw_names", "write_refusal",
)
FORBIDDEN_OLD_FUNCTIONS = (
    "run_sequence", "cmd_plan", "cmd_data_preflight", "cmd_smoke",
    "cmd_execute", "execute_plan", "verify_route_post", "verify_sp_data",
)
HELPERS_LOADED = False


def _sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _read_pinned_file(path, pin, label):
    p = pathlib.Path(path)
    if p.is_symlink() or not p.is_file():
        raise RuntimeError(f"{label} missing/symlink: {p}")
    data = p.read_bytes()
    if (len(data), _sha_bytes(data)) != tuple(pin):
        raise RuntimeError(f"{label} pin mismatch: {p}")
    return data


def verify_reviewed_supervisor_source():
    data = _read_pinned_file(OLD_SUPERVISOR, OLD_SUPERVISOR_PIN, "reviewed old supervisor")
    text = data.decode("utf-8")
    tree = ast.parse(text, filename=str(OLD_SUPERVISOR))
    lines = text.splitlines()
    found = {}
    forbidden_selected = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            if node.name in V5_BLOCK_PINS:
                found[node.name] = _sha_bytes(
                    "\n".join(lines[node.lineno - 1:node.end_lineno]).encode("utf-8"))
            if node.name in PURE_HELPER_WHITELIST and node.name in FORBIDDEN_OLD_FUNCTIONS:
                forbidden_selected.append(node.name)
    if found != V5_BLOCK_PINS:
        raise RuntimeError(f"reviewed v5 block pins mismatch: {found}")
    if forbidden_selected:
        raise RuntimeError(f"forbidden old functions in whitelist: {forbidden_selected}")
    return {"source": str(OLD_SUPERVISOR.relative_to(WS)),
            "bytes": len(data), "sha256": _sha_bytes(data),
            "v5_blocks": found, "v5_blocks_verified": True}


def load_reviewed_pure_helpers():
    global HELPERS_LOADED
    info = verify_reviewed_supervisor_source()
    text = OLD_SUPERVISOR.read_text(encoding="utf-8")
    tree = ast.parse(text, filename=str(OLD_SUPERVISOR))
    selected = []
    names = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in PURE_HELPER_WHITELIST:
            selected.append(node)
            names.append(node.name)
    if sorted(names) != sorted(PURE_HELPER_WHITELIST):
        raise RuntimeError(f"reviewed pure helper whitelist incomplete: {sorted(set(PURE_HELPER_WHITELIST) - set(names))}")
    module = ast.Module(body=selected, type_ignores=[])
    ast.fix_missing_locations(module)
    code = compile(module, str(OLD_SUPERVISOR), "exec")
    exec(code, globals())
    for name in FORBIDDEN_OLD_FUNCTIONS:
        if name in globals():
            raise RuntimeError(f"forbidden old function loaded: {name}")
    HELPERS_LOADED = True
    return info


def verify_own_config():
    info = load_reviewed_pure_helpers()
    for name in FORBIDDEN_OLD_FUNCTIONS:
        if name in globals():
            raise RuntimeError(f"forbidden old function exposed: {name}")
    return {
        "status": "WEEKLY_SUPERVISOR_CONFIG_VERIFIED",
        "script": str(SCRIPT.relative_to(WS)),
        "script_bytes": SCRIPT.stat().st_size,
        "script_sha256": _sha_bytes(SCRIPT.read_bytes()),
        "operation": OPERATION,
        "scope": SCOPE,
        "reviewed_pure_helper_source": info,
        "loaded_pure_helpers": sorted(PURE_HELPER_WHITELIST),
        "v5_blocks_verified": True,
        "old_runner_functions_absent": True,
        "low_priority_nice": LOW_PRIORITY_NICE,
        "inherited_rlimit_as_bytes": RLIMIT_AS_BYTES,
        "no_concurrent_heavy_work": True,
    }


def apply_low_priority_and_rlimit():
    if not HELPERS_LOADED:
        load_reviewed_pure_helpers()
    try:
        before = os.nice(0)
        os.nice(LOW_PRIORITY_NICE)
        resource.setrlimit(resource.RLIMIT_AS, (RLIMIT_AS_BYTES, RLIMIT_AS_BYTES))
        after = os.nice(0)
        soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    except BaseException as exc:
        raise PrepError(f"low-priority/RLIMIT_AS setup failed: {exc}") from exc
    if soft != RLIMIT_AS_BYTES or hard != RLIMIT_AS_BYTES or after < before + LOW_PRIORITY_NICE:
        raise PrepError(f"low-priority/RLIMIT_AS verification failed nice={before}->{after} rlimit={(soft, hard)}")
    return {
        "nice_before": before,
        "nice_after": after,
        "requested_nice_increment": LOW_PRIORITY_NICE,
        "rlimit_as_soft_bytes": soft,
        "rlimit_as_hard_bytes": hard,
        "child_inherits_nice_and_rlimit_as": True,
        "no_concurrent_heavy_work": True,
    }


def run_weekly_sequence(plan_arg, confirmation_arg, run_dir_arg):
    try:
        load_reviewed_pure_helpers()
        constraints = apply_low_priority_and_rlimit()
    except BaseException as exc:
        print(json.dumps({"status": "FAILED", "stage": "pre-run-constraints",
                          "error": f"{type(exc).__name__}: {exc}"}, indent=2))
        return 1
    plan_path = pathlib.Path(plan_arg) if plan_arg else WEEKLY / "plan.json"
    conf_path = pathlib.Path(confirmation_arg)
    rd = sc = None
    plan = None
    stage = "pre-run"
    try:
        plan = read_json_regular(plan_path, "plan")
        confirm = read_json_regular(conf_path, "confirmation")
        validate_plan_confirmation(plan, confirm, plan_path, conf_path)
        rd, sc = validate_run_paths(plan, run_dir_arg)
        os.makedirs(sc)
        for d in ("iso-home", "iso-tmp", "iso-xdg"):
            os.mkdir(sc / d)
        os.mkdir(rd, 0o775)
    except BaseException as exc:
        try:
            write_refusal(stage, exc, {"plan": str(plan_path), "confirmation": str(conf_path),
                                       "run_dir": str(run_dir_arg)})
        except BaseException:
            pass
        print(json.dumps({"status": "REFUSED", "stage": stage,
                          "error": f"{type(exc).__name__}: {exc}"}, indent=2))
        return 1
    os.umask(CHILD_UMASK)
    copy = pathlib.Path(plan["paths"]["candidate_work"]).resolve()
    plan_sha = s256_file(plan_path)
    conf_sha = s256_file(conf_path)
    summary = {
        "schema": "rephase-1-reader-weekly-recovery-run-v1",
        "status": "RUNNING",
        "operation": OPERATION,
        "scope": SCOPE,
        "started_utc": utc(),
        "plan_sha256": plan_sha,
        "confirmation_sha256": conf_sha,
        "supervisor_sha256": s256_file(SCRIPT),
        "run_dir": str(rd),
        "scratch": str(sc),
        "child_umask": "0o002",
        "child_constraints": constraints,
        "steps": {},
        "completed_steps": [],
        "failures": [],
        "scope_note": "W34_SOURCE then W34_RECEIPT_READBACK only; no SP replay, PDF, State transition or concurrent heavy work",
    }

    def write_failure(step_key, stage_name, exc, extra=None):
        name = ("execute-failure.json" if step_key is None else
                next((s["raw_files"] for s in plan.get("steps", []) if s["key"] == step_key),
                     {}).get("failure", f"{step_key}-failure.json"))
        rec = {
            "schema": "rephase-1-reader-weekly-recovery-failure-v1",
            "status": "FAILED",
            "step_key": step_key,
            "stage": stage_name,
            "utc": utc(),
            "plan_sha256": plan_sha,
            "confirmation_sha256": conf_sha,
            "error": {"type": type(exc).__name__, "message": str(exc),
                      "traceback": traceback.format_exc()},
        }
        if extra:
            rec.update(extra)
        fp = rd / name
        if not fp.exists():
            try:
                write_json_x(fp, rec)
            except BaseException:
                pass
        summary.update({"status": "FAILED", "failure_step": step_key, "failure_stage": stage_name,
                        "failure_file": str(fp), "failure": rec["error"], "finished_utc": utc()})
        ep = rd / "run-evidence.json"
        if not ep.exists():
            try:
                write_json_x(ep, summary)
            except BaseException:
                pass
        print(json.dumps({"status": "FAILED", "step": step_key, "stage": stage_name,
                          "failure_file": str(fp),
                          "error": f"{type(exc).__name__}: {exc}"},
                         ensure_ascii=False, indent=2))
        return 1

    try:
        stage = "initial-baseline"
        prev_state = snapshot_state(copy)
        bw, bg = plan["baseline_worktree"], plan["baseline_git"]
        if not all([
            prev_state["worktree"]["count"] == bw["files"],
            prev_state["worktree"]["dir_count"] == bw["dirs"],
            prev_state["worktree"]["total_bytes"] == bw["total_bytes"],
            prev_state["worktree"]["inventory_sha256"] == bw["inventory_sha256"],
            prev_state["worktree"]["content_digest"] == bw["content_digest"],
            prev_state["worktree"]["dirs_digest"] == bw["dirs_digest"],
            prev_state["worktree"]["nodes_meta_digest"] == bw["nodes_meta_digest"],
            prev_state["git"]["count"] == bg["files"],
            prev_state["git"]["dir_count"] == bg["dirs"],
            prev_state["git"]["total_bytes"] == bg["total_bytes"],
            prev_state["git"]["inventory_sha256"] == bg["inventory_sha256"],
            prev_state["git"]["content_digest"] == bg["content_digest"],
            prev_state["git"]["dirs_digest"] == bg["dirs_digest"],
            prev_state["git"]["nodes_meta_digest"] == bg["nodes_meta_digest"],
            prev_state["index_sha256"] == bg["index_sha256"],
        ]):
            raise PrepError("initial copy does not match plan SP-receipt-post recovery baseline")
        verify_pin_list(copy, plan["preserved_pins"])
        summary["initial_state_hashes"] = state_hashes(prev_state)
        for step in plan["steps"]:
            key = step["key"]
            files = raw_names(step)
            step_summary = {"status": "RUNNING", "raw_files": files}
            summary["steps"][key] = step_summary
            try:
                stage = f"{key}:DATA"
                drec = data_check(plan, step, prev_state, copy)
                write_json_x(rd / files["data"], drec)
                step_summary["DATA"] = {"path": str(rd / files["data"]),
                                        "sha256": s256_file(rd / files["data"])}
                stage = f"{key}:marker"
                marker = rd / files["marker"]
                write_json_x(marker, {
                    "schema": "rephase-1-reader-weekly-recovery-marker-v1",
                    "step_key": key, "kind": step["kind"], "operation": OPERATION,
                    "created_utc": utc(), "plan_sha256": plan_sha,
                    "confirmation_sha256": conf_sha,
                    "code_sha256": step["command"]["code_sha256"],
                    "argv_prefix": step["command"]["argv"][:3],
                    "cwd": step["command"]["cwd"],
                    "timeout_sec": step["command"]["timeout_sec"],
                    "term_grace_sec": step["command"]["term_grace_sec"],
                    "child_constraints": constraints,
                    "previous_post_hashes": state_hashes(prev_state),
                    "exclusive": True,
                })
                step_summary["marker"] = {"path": str(marker), "bytes": marker.stat().st_size,
                                          "sha256": s256_file(marker)}
                stage = f"{key}:REAL"
                rrec = real_preflight(plan, step, prev_state, marker, copy)
                write_json_x(rd / files["real"], rrec)
                step_summary["REAL"] = {"path": str(rd / files["real"]),
                                        "sha256": s256_file(rd / files["real"])}
                stage = f"{key}:child"
                cmd = step["command"]
                env = resolve_env(cmd["env_template"], sc)
                stdout_path = rd / files["stdout"]
                stderr_path = rd / files["stderr"]
                supervision_path = rd / files["supervision"]
                child = run_supervised(cmd["argv"], pathlib.Path(cmd["cwd"]), env,
                                       str(stdout_path), str(stderr_path), str(supervision_path),
                                       cmd["timeout_sec"], cmd["term_grace_sec"])
                step_summary["child"] = child
                if (not isinstance(child, dict) or child.get("timed_out")
                        or child.get("returncode") != 0 or child.get("exception")
                        or not child.get("leader_reaped") or child.get("group_cleanup_failed")
                        or child.get("group_gone_after_reap") is not True
                        or child.get("residual_members_at_normal_exit")):
                    raise PrepError(
                        f"child supervision failure rc={child.get('returncode') if isinstance(child, dict) else 'non-dict'} "
                        f"timed_out={child.get('timed_out') if isinstance(child, dict) else None} "
                        f"cleanup_failed={child.get('group_cleanup_failed') if isinstance(child, dict) else None}")
                stdout_bytes = stdout_path.read_bytes()
                stderr_bytes = stderr_path.read_bytes()
                if stderr_bytes:
                    raise PrepError(f"child stderr nonempty bytes={len(stderr_bytes)}")
                step_summary["stdout"] = {"bytes": len(stdout_bytes), "sha256": s256_bytes(stdout_bytes)}
                step_summary["stderr"] = {"bytes": 0, "sha256": s256_bytes(b"")}
                stage = f"{key}:post"
                post_state = snapshot_state(copy)
                post_rec = verify_post_step(plan, step, prev_state, post_state, stdout_bytes, copy)
                write_json_x(rd / files["post"], {
                    "schema": "rephase-1-reader-weekly-recovery-step-post-v1",
                    "step_key": key, "utc": utc(), "post": post_rec,
                    "stdout_json": json.loads(stdout_bytes.decode("utf-8")),
                })
                step_summary.update({
                    "status": "PASS", "post": post_rec,
                    "post_file": {"path": str(rd / files["post"]),
                                  "sha256": s256_file(rd / files["post"])},
                    "post_state_hashes": state_hashes(post_state),
                })
                summary["completed_steps"].append(key)
                prev_state = post_state
            except BaseException as exc:
                extra = {
                    "marker_exists": (rd / files["marker"]).exists(),
                    "raw_files_present": [n for n in (files["stdout"], files["stderr"], files["supervision"])
                                          if (rd / n).exists()],
                }
                return write_failure(key, stage, exc, extra)
        summary.update({
            "status": "W34_SEQUENCE_PASS",
            "finished_utc": utc(),
            "final_state_hashes": state_hashes(prev_state),
            "note": "W34 full CLI -> W34 receipt readback recovery only; no SP replay, PDF or State transition",
        })
        write_json_x(rd / "run-evidence.json", summary)
        print(json.dumps({"status": summary["status"],
                          "run_evidence": str(rd / "run-evidence.json"),
                          "completed_steps": summary["completed_steps"],
                          "final_state_hashes": summary["final_state_hashes"]},
                         ensure_ascii=False, indent=2))
        return 0
    except BaseException as exc:
        return write_failure(None, stage, exc)


def main():
    ap = argparse.ArgumentParser(description="Weekly-only recovery supervisor using checked-pinned pure v5 blocks")
    ap.add_argument("--plan", default=None)
    ap.add_argument("--confirmation", required=True)
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    return run_weekly_sequence(args.plan, args.confirmation, args.run_dir)


if __name__ == "__main__":
    sys.exit(main())
