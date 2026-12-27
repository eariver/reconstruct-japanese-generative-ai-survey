#!/usr/bin/env python3
"""Generic serial step supervisor for reader-validation post-build-v2.

Uses only the checked-pinned pure supervision helpers loaded by the confirmed
weekly-02 supervisor module (pinned here). The old source-operation runner and
weekly-02 run_weekly_sequence/main are never called. Steps are plan-driven for
review records, Reader-Surface Gate and stage validation only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import pathlib
import stat
import sys
import time
import traceback

WS = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
PACKET = WS / "notes/rephase-1-reader-validation-20261226"
INITIAL = PACKET / "post-build-v2"
CODE_DIR = INITIAL / "code"
SCRIPT = pathlib.Path(__file__).resolve()
ADAPTER = CODE_DIR / "build_adapter.py"
CANDIDATE = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
WEEKLY02 = WS / "notes/rephase-1-reader-layout-20261226/weekly-02/code/weekly_supervisor.py"
WEEKLY02_PIN = (18824, "9719fb8b476ae52d1960d2b1b6b06b95deaea7d8b23f82df646a9d9493e458c6")
PLAN_SCHEMA = "rephase-1-reader-validation-post-build-v2"
CONFIRM_SCHEMA = "rephase-1-reader-validation-post-build-v2-confirmation-v1"
OPERATION = "run-post-build-v2-01"
SCOPE = "SP_THEN_W34_POST_REVIEWS_GATE_STAGE_VALIDATION"
RUN_DIR_NAME = "run-post-build-v2-01"
RUN_DIR_PARENT = INITIAL
SCRATCH_PATH = "/tmp/opencode/reader-validation-post-build-v2-01"
CHILD_UMASK = 0o002
REQUIRED_HELPERS = (
    "walk_tree", "snapshot_state", "state_hashes", "states_equal", "verify_pin_list",
    "run_supervised", "resolve_env", "validate_stdout_spec", "data_check",
    "real_preflight", "verify_post_step", "jdigest", "s256_file", "s256_bytes",
    "utc", "PrepError", "read_json_regular", "write_json_x", "write_json_replace",
    "apply_low_priority_and_rlimit",
)
OLD_RUNNER_NAMES = (
    "run_sequence", "cmd_plan", "cmd_data_preflight", "cmd_smoke", "cmd_execute",
    "execute_plan", "verify_route_post", "verify_sp_data",
)
_LOADED = None


def _sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def _s256_file(p):
    h = hashlib.sha256()
    with pathlib.Path(p).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_weekly02():
    global _LOADED
    if _LOADED is not None:
        return _LOADED
    p = WEEKLY02
    if p.is_symlink() or not p.is_file():
        raise RuntimeError(f"pinned weekly-02 supervisor missing/symlink: {p}")
    b = p.read_bytes()
    if (len(b), _sha_bytes(b)) != WEEKLY02_PIN:
        raise RuntimeError("weekly-02 supervisor pin mismatch")
    spec = importlib.util.spec_from_file_location("confirmed_weekly02_supervisor", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    info = mod.verify_own_config()
    if not info.get("v5_blocks_verified") or not info.get("old_runner_functions_absent"):
        raise RuntimeError(f"weekly-02 helper verification failed: {info}")
    for name in REQUIRED_HELPERS:
        if not hasattr(mod, name):
            raise RuntimeError(f"weekly-02 helper missing: {name}")
    for name in OLD_RUNNER_NAMES:
        if hasattr(mod, name):
            raise RuntimeError(f"old runner helper unexpectedly present: {name}")
    _LOADED = mod
    return mod


def verify_own_config():
    H = _load_weekly02()
    return {
        "status": "POST_BUILD_SUPERVISOR_CONFIG_VERIFIED",
        "script": str(SCRIPT.relative_to(WS)),
        "script_bytes": SCRIPT.stat().st_size,
        "script_sha256": _s256_file(SCRIPT),
        "weekly_02_supervisor_source": {
            "path": str(WEEKLY02.relative_to(WS)),
            "bytes": WEEKLY02_PIN[0], "sha256": WEEKLY02_PIN[1],
        },
        "helpers_source": "confirmed weekly-02 load_reviewed_pure_helpers (v5 pins verified)",
        "v5_blocks_verified": True,
        "old_runner_functions_absent": True,
        "loaded_helpers": sorted(REQUIRED_HELPERS),
        "low_priority_nice": 10,
        "inherited_rlimit_as_bytes": 4 * 1024 ** 3,
        "no_concurrent_heavy_work": True,
    }


def _path_inside(child, parent):
    c, p = os.path.realpath(child), os.path.realpath(parent)
    return c == p or c.startswith(p + os.sep)


def _write_refusal(H, stage, exc, extra):
    d = INITIAL / "refusals"
    d.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    payload = {
        "schema": "rephase-1-reader-validation-post-build-v2-refusal-v1",
        "utc": H.utc(), "stage": stage,
        "error": {"type": type(exc).__name__, "message": str(exc),
                  "traceback": traceback.format_exc()},
        "extra": extra,
    }
    for i in range(1000):
        name = f"refusal-{stage}-{stamp}.json" if i == 0 else f"refusal-{stage}-{stamp}-{i}.json"
        p = d / name
        if p.exists():
            continue
        try:
            H.write_json_x(p, payload)
            return p
        except FileExistsError:
            continue
    raise RuntimeError("could not write unique refusal")


def _validate_plan_and_confirmation(H, plan, confirm, plan_path, conf_path):
    if (plan.get("schema") != PLAN_SCHEMA or plan.get("operation") != OPERATION
            or plan.get("scope") != SCOPE):
        raise RuntimeError("plan identity/schema mismatch")
    sup = plan.get("supervisor") or {}
    if sup.get("path") != str(SCRIPT.relative_to(WS)) or sup.get("sha256") != _s256_file(SCRIPT) \
            or sup.get("bytes") != SCRIPT.stat().st_size:
        raise RuntimeError("plan supervisor pin mismatch")
    if sup.get("weekly_02_supervisor_source", {}).get("sha256") != WEEKLY02_PIN[1]:
        raise RuntimeError("plan weekly-02 source pin mismatch")
    adapter = plan.get("adapter") or {}
    if adapter.get("path") != str(ADAPTER.relative_to(WS)) \
            or adapter.get("sha256") != _s256_file(ADAPTER) \
            or adapter.get("bytes") != ADAPTER.stat().st_size:
        raise RuntimeError("plan adapter pin mismatch")
    if plan.get("confirmation", {}).get("required_before_execute") is not True \
            or plan.get("confirmation", {}).get("schema_version") != CONFIRM_SCHEMA:
        raise RuntimeError("plan confirmation rule mismatch")
    if not (plan.get("marker_and_raw", {}).get("retry_allowed") is False
            and plan.get("marker_and_raw", {}).get("cleanup_allowed") is False
            and plan.get("marker_and_raw", {}).get("partials_preserved") is True):
        raise RuntimeError("plan retry/cleanup boundary mismatch")
    if plan.get("execution_contract", {}).get("data_real_checks_chained_from_exact_previous_post") is not True:
        raise RuntimeError("plan chained DATA/REAL boundary mismatch")
    plan_sha = _s256_file(plan_path)
    conf_sha = _s256_file(conf_path)
    required = {
        "schema_version": CONFIRM_SCHEMA,
        "verdict": "PASS",
        "independent_of_author_and_implementer": True,
        "plan_sha256": plan_sha,
        "supervisor_sha256": _s256_file(SCRIPT),
        "baseline_worktree_inventory_sha256": plan["baseline_worktree"]["inventory_sha256"],
        "baseline_git_inventory_sha256": plan["baseline_git"]["inventory_sha256"],
        "approved_scope": SCOPE,
        "approved_operation": OPERATION,
    }
    for k, v in required.items():
        if confirm.get(k) != v:
            raise RuntimeError(f"confirmation mismatch {k}")
    if not isinstance(confirm.get("confirmed_utc"), str) or not confirm["confirmed_utc"].endswith("Z"):
        raise RuntimeError("confirmation confirmed_utc invalid")
    steps = plan.get("steps", [])
    if not isinstance(steps, list) or not steps or len({s.get("key") for s in steps}) != len(steps):
        raise RuntimeError("plan steps invalid/duplicate")
    for s in steps:
        cmd = s.get("command", {})
        code = cmd.get("code", "")
        if not isinstance(code, str) or cmd.get("argv") != ["python3", "-B", "-c", code] \
                or cmd.get("code_sha256") != H.s256_bytes(code.encode()) \
                or cmd.get("cwd") != str(CANDIDATE) \
                or cmd.get("timeout_sec") != 1200 or cmd.get("term_grace_sec") != 5 \
                or cmd.get("child_umask") != "0o002":
            raise RuntimeError(f"step command pin mismatch {s.get('key')}")
        compile(code, f"<plan-{s.get('key')}>", "exec")
        if not isinstance(s.get("expected_new_files"), list) or not isinstance(s.get("expected_new_dirs"), list):
            raise RuntimeError(f"step expected specs invalid {s.get('key')}")
    return {"plan_sha256": plan_sha, "confirmation_sha256": conf_sha,
            "supervisor_sha256": _s256_file(SCRIPT), "adapter_sha256": _s256_file(ADAPTER)}


def _validate_run_paths(plan, run_dir_arg):
    rp = plan["run_paths"]
    if pathlib.Path(rp["run_dir_parent"]).resolve() != RUN_DIR_PARENT.resolve() \
            or rp.get("expected_run_dir_name") != RUN_DIR_NAME \
            or rp.get("scratch_path") != SCRATCH_PATH:
        raise RuntimeError("plan run_paths mismatch")
    rd = pathlib.Path(run_dir_arg)
    if rd.is_symlink() or os.path.lexists(rd) or rd.parent.resolve() != RUN_DIR_PARENT.resolve() \
            or rd.name != RUN_DIR_NAME:
        raise RuntimeError("run dir must be fresh run-post-build-v2-01 in post-build-v2")
    sc = pathlib.Path(SCRATCH_PATH)
    if os.path.lexists(sc) or sc.is_symlink() or not _path_inside(sc, "/tmp/opencode"):
        raise RuntimeError("scratch must be fresh under /tmp/opencode")
    for f in (CANDIDATE, CANDIDATE / ".git", WS / ".git"):
        if _path_inside(rd, f):
            raise RuntimeError(f"run dir inside forbidden path {f}")
    for f in (CANDIDATE, CANDIDATE / ".git", WS / ".git", INITIAL, WS, PACKET):
        if _path_inside(sc, f):
            raise RuntimeError(f"scratch inside forbidden path {f}")
    return rd, sc


def _nested_get(obj, path):
    cur = obj
    for key in path.split("."):
        if not isinstance(cur, dict) or key not in cur:
            raise KeyError(path)
        cur = cur[key]
    return cur


def _verify_outputs(step, stdout_obj, post_state, copy, H, child=None):
    if step.get("expected_check_ids") is not None and stdout_obj.get("check_ids") != step["expected_check_ids"]:
        raise H.PrepError("stdout check_ids differ from plan expected")
    outputs = stdout_obj.get("outputs")
    if not isinstance(outputs, dict) or not outputs:
        raise H.PrepError("stdout outputs map missing")
    new_rels = {r["rel"] for r in step["expected_new_files"]}
    files = post_state["worktree"]["files"]
    for role, ref in outputs.items():
        rel = ref.get("path")
        if rel not in new_rels or rel not in files:
            raise H.PrepError(f"stdout output not a new expected file: {role}")
        if files[rel]["sha256"] != ref.get("sha256"):
            raise H.PrepError(f"stdout output sha mismatch actual post file: {role}")
    spec = step.get("output_json_check")
    if not spec:
        return None
    rel = spec["rel"]
    p = copy / rel
    if p.is_symlink() or not p.is_file():
        raise H.PrepError(f"output json missing/symlink: {rel}")
    obj = json.loads(p.read_text(encoding="utf-8"))
    for k, v in spec.get("fixed_fields", {}).items():
        if obj.get(k) != v:
            raise H.PrepError(f"output json fixed field mismatch {rel}.{k}")
    for dotted, v in spec.get("nested_fixed_fields", {}).items():
        try:
            actual = _nested_get(obj, dotted)
        except KeyError as exc:
            raise H.PrepError(f"output json nested field missing {rel}.{dotted}") from exc
        if actual != v:
            raise H.PrepError(f"output json nested fixed field mismatch {rel}.{dotted}")
    dk = spec.get("self_digest_key")
    if dk:
        base = {k: v for k, v in obj.items() if k != dk}
        if obj.get(dk) != H.jdigest(base) or stdout_obj.get(dk) != obj.get(dk):
            raise H.PrepError(f"output json self digest mismatch {rel}")
    if spec.get("require_distinct_file_and_self_sha"):
        fsha = stdout_obj.get("file_sha256")
        if fsha == obj.get(dk) or fsha is None:
            raise H.PrepError("file sha/self digest domain not distinct or missing")
        for role, ref in outputs.items():
            if ref.get("path") == rel and ref.get("sha256") != fsha:
                raise H.PrepError("stdout file_sha256 differs from outputs map")
    if spec.get("verify_review_refs"):
        expected_ids = spec.get("expected_check_ids")
        checks = obj.get("checks", [])
        if [r.get("check_id") for r in checks] != expected_ids \
                or any(r.get("status") != "PASS" for r in checks):
            raise H.PrepError("review check IDs/status mismatch")
        for refname in ("production_profile", "reader_manuscript", "source", "pdf"):
            ref = obj.get(refname, {})
            if ref.get("path") not in files or files[ref["path"]]["sha256"] != ref.get("sha256"):
                raise H.PrepError(f"review ref mismatch {refname}")
            if "byte_count" in ref and files[ref["path"]]["bytes"] != ref["byte_count"]:
                raise H.PrepError(f"review ref byte_count mismatch {refname}")
    if spec.get("verify_gate_report"):
        if obj.get("summary", {}).get("verdict") != "PASSED" or \
                obj.get("summary", {}).get("blocking_findings") != 0:
            raise H.PrepError("gate summary not PASSED/0-blocking")
        deriv = obj.get("derivation", {})
        receipt = deriv.get("receipt", {})
        if receipt.get("path") not in files or files[receipt["path"]]["sha256"] != receipt.get("sha256"):
            raise H.PrepError("gate derivation receipt ref mismatch")
        for surf in obj.get("scanned_surfaces", []):
            sp = surf.get("path")
            if sp not in files or files[sp]["sha256"] != surf.get("sha256") \
                    or files[sp]["bytes"] != surf.get("byte_count"):
                raise H.PrepError(f"gate scanned surface mismatch {sp}")
    if spec.get("verify_stage_report"):
        expected_refs = spec.get("expected_artifact_refs", {})
        expected_names = sorted(expected_refs)
        rows = obj.get("artifacts", [])
        if [r.get("name") for r in rows] != expected_names:
            raise H.PrepError("stage report artifact names mismatch")
        if stdout_obj.get("artifact_names") != expected_names:
            raise H.PrepError("stdout artifact_names mismatch")
        for row in rows:
            relp = expected_refs[row["name"]]
            if row.get("path") != relp or relp not in files \
                    or files[relp]["sha256"] != row.get("sha256"):
                raise H.PrepError(f"stage report artifact ref mismatch {row['name']}")
        for key in ("production_state", "production_profile"):
            ref = obj.get(key, {})
            if ref.get("path") not in files or files[ref["path"]]["sha256"] != ref.get("sha256"):
                raise H.PrepError(f"stage report {key} ref mismatch")
        ckeys = set(spec.get("expected_contract_keys", []))
        if set(obj.get("contract", {})) != ckeys:
            raise H.PrepError("stage report contract keys mismatch")
    timestamp_binding = None
    ts = spec.get("stage_timestamp_check")
    if ts:
        if "recorded_at" in spec.get("fixed_fields", {}):
            raise H.PrepError("stage output_json_check fixes recorded_at")
        def _psec(label, value):
            if not isinstance(value, str):
                raise H.PrepError(f"{label} not str")
            try:
                parsed = dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
            except Exception as exc:
                raise H.PrepError(f"{label} invalid UTC seconds: {value!r}") from exc
            if parsed.strftime("%Y-%m-%dT%H:%M:%SZ") != value:
                raise H.PrepError(f"{label} not canonical UTC seconds: {value!r}")
            return parsed
        s_begin = stdout_obj.get(ts["window_begin_field"])
        s_end = stdout_obj.get(ts["window_end_field"])
        s_rec = stdout_obj.get(ts["summary_field"])
        begin = _psec("stage_child_begin_utc", s_begin)
        end = _psec("stage_child_end_utc", s_end)
        rec = _psec("report_recorded_at", s_rec)
        rep = _psec("recorded_at", obj.get(ts["report_field"]))
        if rec != rep:
            raise H.PrepError("stage summary report_recorded_at differs from report recorded_at")
        if not begin <= rec <= end:
            raise H.PrepError("stage report recorded_at outside actual stage child begin/end")
        within_supervisor = None
        if ts.get("require_within_supervisor_child_window"):
            if not isinstance(child, dict):
                raise H.PrepError("supervisor child record unavailable for stage time window")
            c_start = _psec("child.started_utc", child.get("started_utc"))
            c_end = _psec("child.ended_utc", child.get("ended_utc"))
            if not c_start <= begin <= end <= c_end:
                raise H.PrepError("stage child window outside supervisor child begin/end")
            within_supervisor = True
        timestamp_binding = {
            "report_recorded_at": s_rec,
            "stage_child_begin_utc": s_begin,
            "stage_child_end_utc": s_end,
            "precision": ts.get("precision"),
            "report_field_equals_summary": True,
            "recorded_within_stage_child_window": True,
            "within_supervisor_child_window": within_supervisor,
        }
    out = {"self_digest": obj.get(dk) if dk else None, "output_rel": rel}
    if timestamp_binding is not None:
        out["timestamp_binding"] = timestamp_binding
    return out


def _write_failure(H, rd, plan, step_key, stage_name, exc, extra=None):
    name = ("execute-failure.json" if step_key is None else
            next((s["raw_files"] for s in plan.get("steps", []) if s["key"] == step_key),
                 {}).get("failure", f"{step_key}-failure.json"))
    rec = {
        "schema": "rephase-1-reader-validation-post-build-v2-failure-v1",
        "status": "FAILED", "step_key": step_key, "stage": stage_name,
        "utc": H.utc(),
        "error": {"type": type(exc).__name__, "message": str(exc),
                  "traceback": traceback.format_exc()},
    }
    if extra:
        rec.update(extra)
    fp = rd / name
    if not fp.exists():
        try:
            H.write_json_x(fp, rec)
        except BaseException:
            pass
    ep = rd / "run-evidence.json"
    if not ep.exists():
        try:
            H.write_json_x(ep, {"status": "FAILED", "step_key": step_key,
                                "stage": stage_name, "failure_file": str(fp),
                                "utc": H.utc()})
        except BaseException:
            pass
    print(json.dumps({"status": "FAILED", "step": step_key, "stage": stage_name,
                      "failure_file": str(fp),
                      "error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False, indent=2))
    return 1


def run_post_build_sequence(plan_arg, confirmation_arg, run_dir_arg):
    H = _load_weekly02()
    try:
        constraints = H.apply_low_priority_and_rlimit()
    except BaseException as exc:
        print(json.dumps({"status": "FAILED", "stage": "pre-run-constraints",
                          "error": f"{type(exc).__name__}: {exc}"}, indent=2))
        return 1
    plan_path = pathlib.Path(plan_arg) if plan_arg else INITIAL / "plan.json"
    conf_path = pathlib.Path(confirmation_arg)
    rd = sc = None
    plan = None
    stage = "pre-run"
    try:
        plan = H.read_json_regular(plan_path, "plan")
        confirm = H.read_json_regular(conf_path, "confirmation")
        ids = _validate_plan_and_confirmation(H, plan, confirm, plan_path, conf_path)
        rd, sc = _validate_run_paths(plan, run_dir_arg)
        os.makedirs(sc)
        for d in ("iso-home", "iso-tmp", "iso-xdg"):
            os.mkdir(sc / d)
        os.mkdir(rd, 0o775)
    except BaseException as exc:
        try:
            _write_refusal(H, stage, exc, {"plan": str(plan_path), "confirmation": str(conf_path),
                                           "run_dir": str(run_dir_arg)})
        except BaseException:
            pass
        print(json.dumps({"status": "REFUSED", "stage": stage,
                          "error": f"{type(exc).__name__}: {exc}"}, indent=2))
        return 1
    os.umask(CHILD_UMASK)
    copy = pathlib.Path(plan["paths"]["candidate_work"]).resolve()
    plan_sha = H.s256_file(plan_path)
    conf_sha = H.s256_file(conf_path)
    summary = {
        "schema": "rephase-1-reader-validation-post-build-v2-run-v1",
        "status": "RUNNING", "operation": OPERATION, "scope": SCOPE,
        "started_utc": H.utc(), "plan_sha256": plan_sha,
        "confirmation_sha256": conf_sha,
        "supervisor_sha256": H.s256_file(SCRIPT),
        "adapter_sha256": H.s256_file(ADAPTER),
        "run_dir": str(rd), "scratch": str(sc), "child_umask": "0o002",
        "child_constraints": constraints, "steps": {}, "completed_steps": [],
        "failures": [],
    }
    try:
        stage = "initial-baseline"
        initial_state = H.snapshot_state(copy)
        prev_state = initial_state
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
            raise H.PrepError("initial copy does not match plan transfer-post baseline")
        H.verify_pin_list(copy, plan["preserved_pins"])
        summary["initial_state_hashes"] = H.state_hashes(prev_state)
        for step in plan["steps"]:
            key = step["key"]
            files = step["raw_files"]
            step_summary = {"status": "RUNNING", "raw_files": files}
            summary["steps"][key] = step_summary
            try:
                stage = f"{key}:DATA"
                drec = H.data_check(plan, step, prev_state, copy)
                H.write_json_x(rd / files["data"], drec)
                step_summary["DATA"] = {"path": str(rd / files["data"]),
                                        "sha256": H.s256_file(rd / files["data"])}
                stage = f"{key}:marker"
                marker = rd / files["marker"]
                H.write_json_x(marker, {
                    "schema": "rephase-1-reader-validation-post-build-v2-marker-v1",
                    "step_key": key, "kind": step["kind"], "action": step["action"],
                    "route": step["route"], "issue_id": step["issue_id"],
                    "operation": OPERATION, "created_utc": H.utc(),
                    "plan_sha256": plan_sha, "confirmation_sha256": conf_sha,
                    "code_sha256": step["command"]["code_sha256"],
                    "argv_prefix": step["command"]["argv"][:3],
                    "cwd": step["command"]["cwd"],
                    "timeout_sec": step["command"]["timeout_sec"],
                    "term_grace_sec": step["command"]["term_grace_sec"],
                    "child_constraints": constraints,
                    "previous_post_hashes": H.state_hashes(prev_state),
                    "exclusive": True,
                })
                step_summary["marker"] = {"path": str(marker), "bytes": marker.stat().st_size,
                                          "sha256": H.s256_file(marker)}
                stage = f"{key}:REAL"
                rrec = H.real_preflight(plan, step, prev_state, marker, copy)
                H.write_json_x(rd / files["real"], rrec)
                step_summary["REAL"] = {"path": str(rd / files["real"]),
                                        "sha256": H.s256_file(rd / files["real"])}
                stage = f"{key}:child"
                cmd = step["command"]
                env = H.resolve_env(cmd["env_template"], sc)
                stdout_path = rd / files["stdout"]
                stderr_path = rd / files["stderr"]
                supervision_path = rd / files["supervision"]
                child = H.run_supervised(
                    cmd["argv"], pathlib.Path(cmd["cwd"]), env,
                    str(stdout_path), str(stderr_path), str(supervision_path),
                    cmd["timeout_sec"], cmd["term_grace_sec"])
                step_summary["child"] = child
                if (not isinstance(child, dict) or child.get("timed_out")
                        or child.get("returncode") != 0 or child.get("exception")
                        or not child.get("leader_reaped") or child.get("group_cleanup_failed")
                        or child.get("group_gone_after_reap") is not True
                        or child.get("residual_members_at_normal_exit")):
                    raise H.PrepError(
                        f"child supervision failure rc={child.get('returncode') if isinstance(child, dict) else 'non-dict'} "
                        f"timed_out={child.get('timed_out') if isinstance(child, dict) else None}")
                stdout_bytes = stdout_path.read_bytes()
                stderr_bytes = stderr_path.read_bytes()
                if stderr_bytes:
                    raise H.PrepError(f"child stderr nonempty bytes={len(stderr_bytes)}")
                step_summary["stdout"] = {"bytes": len(stdout_bytes),
                                          "sha256": H.s256_bytes(stdout_bytes)}
                step_summary["stderr"] = {"bytes": 0, "sha256": H.s256_bytes(b"")}
                stage = f"{key}:post"
                post_state = H.snapshot_state(copy)
                post_rec = H.verify_post_step(plan, step, prev_state, post_state, stdout_bytes, copy)
                stdout_obj = json.loads(stdout_bytes.decode("utf-8"))
                output_check = _verify_outputs(step, stdout_obj, post_state, copy, H, child)
                H.write_json_x(rd / files["post"], {
                    "schema": "rephase-1-reader-validation-post-build-v2-step-post-v1",
                    "step_key": key, "utc": H.utc(), "post": post_rec,
                    "stdout_json": stdout_obj, "output_json_check": output_check,
                })
                step_summary.update({
                    "status": "PASS", "post": post_rec,
                    "output_json_check": output_check,
                    "post_file": {"path": str(rd / files["post"]),
                                  "sha256": H.s256_file(rd / files["post"])},
                    "post_state_hashes": H.state_hashes(post_state),
                })
                summary["completed_steps"].append(key)
                prev_state = post_state
            except BaseException as exc:
                extra = {
                    "marker_exists": (rd / files["marker"]).exists(),
                    "raw_files_present": [n for n in (files["stdout"], files["stderr"],
                                                      files["supervision"])
                                          if (rd / n).exists()],
                }
                return _write_failure(H, rd, plan, key, stage, exc, extra)
        exp_files = set()
        exp_dirs = set()
        for s in plan["steps"]:
            exp_files.update(r["rel"] for r in s["expected_new_files"])
            exp_dirs.update(r["rel"] for r in s["expected_new_dirs"])
        base_files = set(initial_state["worktree"]["files"])
        base_dirs = set(initial_state["worktree"]["dirs"])
        fin_files = set(prev_state["worktree"]["files"])
        fin_dirs = set(prev_state["worktree"]["dirs"])
        if fin_files - base_files != exp_files or base_files - fin_files:
            raise H.PrepError("final file inventory delta differs from plan expected outputs")
        if fin_dirs - base_dirs != exp_dirs or base_dirs - fin_dirs:
            raise H.PrepError("final directory inventory delta differs from plan expected outputs")
        summary.update({
            "status": "POST_BUILD_SEQUENCE_PASS",
            "finished_utc": H.utc(),
            "final_state_hashes": H.state_hashes(prev_state),
            "expected_new_files": sorted(exp_files),
            "expected_new_dirs": sorted(exp_dirs),
            "note": "SP then W34 post review records, Reader-Surface Gate and stage validation only; no State advance",
        })
        H.write_json_x(rd / "run-evidence.json", summary)
        print(json.dumps({"status": summary["status"],
                          "run_evidence": str(rd / "run-evidence.json"),
                          "completed_steps": summary["completed_steps"],
                          "final_state_hashes": summary["final_state_hashes"]},
                         ensure_ascii=False, indent=2))
        return 0
    except BaseException as exc:
        return _write_failure(H, rd, plan, None, stage, exc)


def main():
    ap = argparse.ArgumentParser(description="Reader-validation post-build-v2 serial step supervisor")
    ap.add_argument("--plan", default=None)
    ap.add_argument("--confirmation", required=True)
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    return run_post_build_sequence(args.plan, args.confirmation, args.run_dir)


if __name__ == "__main__":
    sys.exit(main())
