#!/usr/bin/env python3
"""Small serial supervisor for one fresh W34 stage-validation child.

Uses only checked-pinned pure supervision helper blocks loaded by the
confirmed weekly-02 supervisor module. The old source-operation runner and
weekly-02 run_weekly_sequence/main are never called.
"""
from __future__ import annotations

import argparse
import ast
import copy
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
PACKET = WS / "notes/rephase-1-publication-candidate-20261227"
INITIAL = PACKET / "weekly-validation-04"
CODE_DIR = INITIAL / "code"
SCRIPT = pathlib.Path(__file__).resolve()
ADAPTER = CODE_DIR / "weekly_validation_adapter.py"
PLANNER = CODE_DIR / "weekly_validation_planner.py"
CORRECTED_HELPER = CODE_DIR / "corrected_precondition_checks.py"
CORRECTED_HELPER_PIN = (3008, "f47553074f51772927f7fc81fb96450e4a03a52378950599bab9186cd60d1388")
CANDIDATE = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
WEEKLY02 = WS / "notes/rephase-1-reader-layout-20261226/weekly-02/code/weekly_supervisor.py"
WEEKLY02_PIN = (18824, "9719fb8b476ae52d1960d2b1b6b06b95deaea7d8b23f82df646a9d9493e458c6")
PLAN_SCHEMA = "rephase-1-publication-candidate-weekly-validation-04-v1"
CONFIRM_SCHEMA = "rephase-1-publication-candidate-weekly-validation-04-confirmation-v1"
OPERATION = "run-weekly-validation-04"
SCOPE = "W34_STAGE_VALIDATION_ONLY_FROM_VERIFIED_CANDIDATE_POST"
RUN_DIR_NAME = "run-weekly-validation-04"
RUN_DIR_PARENT = INITIAL
SCRATCH_PATH = "/tmp/opencode/publication-candidate-weekly-validation-04"
CHILD_UMASK = 0o002
SINGLE_TIMEOUT_SEC = 3600
TERM_GRACE_SEC = 5
REQUIRED_HELPERS = (
    "walk_tree", "snapshot_state", "state_hashes", "states_equal", "verify_pin_list",
    "run_supervised", "resolve_env", "validate_stdout_spec", "data_check",
    "real_preflight", "verify_post_step", "jdigest", "s256_file", "s256_bytes",
    "utc", "PrepError", "read_json_regular", "write_json_x", "write_json_replace",
    "apply_low_priority_and_rlimit",
)
OLD_RUNNER_NAMES = (
    "run_sequence", "cmd_plan", "cmd_data_preflight",
    "cmd_smoke", "cmd_execute", "execute_plan", "verify_route_post", "verify_sp_data",
)
_LOADED = None
_CORRECTED_INFO = None


def _sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def _s256_file(p):
    h = hashlib.sha256()
    with pathlib.Path(p).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_corrected_precondition_checks(mod):
    global _CORRECTED_INFO
    p = CORRECTED_HELPER
    if p.is_symlink() or not p.is_file():
        raise RuntimeError(f"corrected precondition helper missing/symlink: {p}")
    b = p.read_bytes()
    if (len(b), _sha_bytes(b)) != CORRECTED_HELPER_PIN:
        raise RuntimeError("corrected precondition helper pin mismatch")
    tree = ast.parse(b.decode("utf-8"), filename=str(p))
    if len(tree.body) != 1 or not isinstance(tree.body[0], ast.FunctionDef) \
            or tree.body[0].name != "precondition_checks":
        raise RuntimeError("corrected helper must contain only precondition_checks")
    if [a.arg for a in tree.body[0].args.args] != ["plan", "step", "prev_state", "copy"]:
        raise RuntimeError("corrected helper argument mismatch")
    if any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in ast.walk(tree)):
        raise RuntimeError("corrected helper must not import")
    module = ast.Module(body=[tree.body[0]], type_ignores=[])
    ast.fix_missing_locations(module)
    exec(compile(module, str(p), "exec"), mod.__dict__)
    if mod.data_check.__globals__.get("precondition_checks") is not mod.precondition_checks:
        raise RuntimeError("data_check did not bind corrected precondition_checks")
    if mod.real_preflight.__globals__.get("precondition_checks") is not mod.precondition_checks:
        raise RuntimeError("real_preflight did not bind corrected precondition_checks")
    if mod.precondition_checks.__code__.co_filename != str(p):
        raise RuntimeError("corrected precondition_checks filename mismatch")
    _CORRECTED_INFO = {"path": str(p.relative_to(WS)), "bytes": len(b), "sha256": _sha_bytes(b),
                       "w34_expected_timeout_sec": 3600, "other_expected_timeout_sec": 1200}
    return _CORRECTED_INFO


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
    _load_corrected_precondition_checks(mod)
    _LOADED = mod
    return mod


def verify_own_config():
    H = _load_weekly02()
    if H.data_check.__globals__.get("precondition_checks") is not H.precondition_checks \
            or H.real_preflight.__globals__.get("precondition_checks") is not H.precondition_checks:
        raise RuntimeError("corrected precondition guard inactive")
    return {
        "status": "WEEKLY_VALIDATION_04_SUPERVISOR_CONFIG_VERIFIED",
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
        "single_child_timeout_sec": SINGLE_TIMEOUT_SEC,
        "term_grace_sec": TERM_GRACE_SEC,
        "corrected_helper_source": _CORRECTED_INFO,
        "corrected_precondition_checks_installed": True,
        "runtime_data_real_share_corrected_precondition": True,
        "w34_timeout_expected_sec": 3600,
        "other_timeout_expected_sec": 1200,
        "no_concurrent_heavy_work": True,
    }


def _path_inside(child, parent):
    c, p = os.path.realpath(child), os.path.realpath(parent)
    return c == p or c.startswith(p + os.sep)


def _verify_external_pins(plan):
    pins = plan.get("prior_failed_evidence")
    if not isinstance(pins, dict) or not pins:
        raise RuntimeError("plan prior_failed_evidence pins missing")
    preserved_absent = plan.get("preserved_absent_paths")
    if not isinstance(preserved_absent, list) or not preserved_absent:
        raise RuntimeError("plan preserved_absent_paths missing")
    for raw in preserved_absent:
        p = pathlib.Path(raw) if pathlib.Path(raw).is_absolute() else WS / raw
        if os.path.lexists(p):
            raise RuntimeError(f"preserved-absent path present: {raw}")
    out = {}
    for label, spec in pins.items():
        p = WS / spec["rel"]
        st = os.lstat(p)
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            raise RuntimeError(f"external preserved file type mismatch {label}")
        if oct(stat.S_IMODE(st.st_mode)) != spec["mode"]:
            raise RuntimeError(f"external preserved file mode mismatch {label}")
        b = p.read_bytes()
        if len(b) != spec["bytes"] or _sha_bytes(b) != spec["sha256"]:
            raise RuntimeError(f"external preserved file pin mismatch {label}")
        out[label] = {"rel": spec["rel"], "bytes": len(b), "sha256": _sha_bytes(b), "mode": spec["mode"]}
    return out


def _write_refusal(H, stage, exc, extra):
    d = INITIAL / "refusals"
    d.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    payload = {
        "schema": "rephase-1-publication-candidate-weekly-validation-04-refusal-v1",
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
        raise H.PrepError("plan identity/schema mismatch")
    sup = plan.get("supervisor") or {}
    if (sup.get("path") != str(SCRIPT.relative_to(WS))
            or sup.get("sha256") != _s256_file(SCRIPT)
            or sup.get("bytes") != SCRIPT.stat().st_size):
        raise H.PrepError("plan supervisor pin mismatch")
    if sup.get("weekly_02_supervisor_source", {}).get("sha256") != WEEKLY02_PIN[1]:
        raise H.PrepError("plan weekly-02 source pin mismatch")
    corrected = plan.get("corrected_helper_source") or {}
    if (corrected.get("path") != str(CORRECTED_HELPER.relative_to(WS))
            or corrected.get("bytes") != CORRECTED_HELPER_PIN[0]
            or corrected.get("sha256") != CORRECTED_HELPER_PIN[1]
            or corrected.get("w34_expected_timeout_sec") != 3600
            or corrected.get("other_expected_timeout_sec") != 1200):
        raise H.PrepError("plan corrected helper source pin mismatch")
    adapter = plan.get("adapter") or {}
    if (adapter.get("path") != str(ADAPTER.relative_to(WS))
            or adapter.get("sha256") != _s256_file(ADAPTER)
            or adapter.get("bytes") != ADAPTER.stat().st_size):
        raise H.PrepError("plan adapter pin mismatch")
    controller = plan.get("controller") or {}
    if (controller.get("path") != str(PLANNER.relative_to(WS))
            or controller.get("sha256") != _s256_file(PLANNER)
            or controller.get("bytes") != PLANNER.stat().st_size):
        raise H.PrepError("plan controller pin mismatch")
    nl = plan.get("weekly_validation_02_nonlaunch") or {}
    if (nl.get("status") != "UNEXECUTED_NONLAUNCH_PIN_BLOCKER"
            or nl.get("run_dir_absent") is not True or nl.get("refusals_absent") is not True
            or nl.get("scratch_absent") is not True):
        raise H.PrepError("plan weekly-validation-02 nonlaunch account mismatch")
    nl3 = plan.get("weekly_validation_03_failed_before_child") or {}
    if (nl3.get("status") != "FAILED_BEFORE_CHILD_NO_MARKER_NO_CHILD"
            or nl3.get("marker_exists") is not False or nl3.get("child_launched") is not False
            or nl3.get("completed_steps") != [] or nl3.get("report_absent") is not True):
        raise H.PrepError("plan weekly-validation-03 failed-before-child account mismatch")
    if plan.get("confirmation", {}).get("required_before_execute") is not True \
            or plan.get("confirmation", {}).get("schema_version") != CONFIRM_SCHEMA:
        raise H.PrepError("plan confirmation rule mismatch")
    if not (plan.get("marker_and_raw", {}).get("retry_allowed") is False
            and plan.get("marker_and_raw", {}).get("cleanup_allowed") is False
            and plan.get("marker_and_raw", {}).get("partials_preserved") is True):
        raise H.PrepError("plan retry/cleanup boundary mismatch")
    if plan.get("execution_contract", {}).get("data_real_checks_chained_from_exact_previous_post") is not True:
        raise H.PrepError("plan chained DATA/REAL boundary mismatch")
    plan_sha = H.s256_file(plan_path)
    conf_sha = H.s256_file(conf_path)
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
            raise H.PrepError(f"confirmation mismatch {k}")
    if not isinstance(confirm.get("confirmed_utc"), str) or not confirm["confirmed_utc"].endswith("Z"):
        raise H.PrepError("confirmation confirmed_utc invalid")
    steps = plan.get("steps", [])
    if not isinstance(steps, list) or len(steps) != 1 or steps[0].get("key") != "W34_STAGE_VALIDATION":
        raise H.PrepError("plan must contain exactly one W34_STAGE_VALIDATION step")
    s = steps[0]
    if s.get("kind") != "stage_validation" or s.get("action") != "run-stage-validation" or s.get("issue_id") != "2026-W34":
        raise H.PrepError("step kind/action/issue mismatch")
    cmd = s.get("command", {})
    code = cmd.get("code", "")
    if not isinstance(code, str) or cmd.get("argv") != ["python3", "-B", "-c", code] \
            or cmd.get("code_sha256") != H.s256_bytes(code.encode()) \
            or cmd.get("cwd") != str(CANDIDATE) \
            or cmd.get("timeout_sec") != SINGLE_TIMEOUT_SEC \
            or cmd.get("term_grace_sec") != TERM_GRACE_SEC \
            or cmd.get("child_umask") != "0o002":
        raise H.PrepError("step command/deadline pin mismatch")
    compile(code, "<plan-W34_STAGE_VALIDATION>", "exec")
    H.resolve_env(cmd.get("env_template", {}), "/tmp/opencode/placeholder-check")
    if not isinstance(s.get("expected_new_files"), list) or len(s["expected_new_files"]) != 1 \
            or not isinstance(s.get("expected_new_dirs"), list):
        raise H.PrepError("step expected specs invalid")
    raw = s.get("raw_files", {})
    if not isinstance(raw, dict) or set(raw) != {"marker", "stdout", "stderr", "supervision", "failure", "data", "real", "post"}:
        raise H.PrepError("step raw_files invalid")
    return {"plan_sha256": plan_sha, "confirmation_sha256": conf_sha,
            "supervisor_sha256": _s256_file(SCRIPT), "adapter_sha256": _s256_file(ADAPTER),
            "controller_sha256": _s256_file(PLANNER)}


def _validate_run_paths(plan, run_dir_arg):
    rp = plan["run_paths"]
    if pathlib.Path(rp["run_dir_parent"]).resolve() != RUN_DIR_PARENT.resolve() \
            or rp.get("expected_run_dir_name") != RUN_DIR_NAME \
            or rp.get("scratch_path") != SCRATCH_PATH:
        raise RuntimeError("plan run_paths mismatch")
    rd = pathlib.Path(run_dir_arg)
    if rd.is_symlink() or os.path.lexists(rd) or rd.parent.resolve() != RUN_DIR_PARENT.resolve() \
            or rd.name != RUN_DIR_NAME or not rd.name.startswith(rp.get("run_dir_prefix", "run-")):
        raise RuntimeError("run dir must be fresh expected run-weekly-validation-04 in weekly-validation-04")
    if os.path.realpath(rd) != str(rd.parent.resolve() / rd.name) or not _path_inside(rd, RUN_DIR_PARENT):
        raise RuntimeError("run dir realpath/containment invalid")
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


def _parse_sec(H, value, label):
    if not isinstance(value, str):
        raise H.PrepError(f"{label} not str")
    try:
        parsed = dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except Exception as exc:
        raise H.PrepError(f"{label} invalid UTC seconds: {value!r}") from exc
    if parsed.strftime("%Y-%m-%dT%H:%M:%SZ") != value:
        raise H.PrepError(f"{label} not canonical UTC seconds: {value!r}")
    return parsed


def _verify_outputs(H, step, stdout_obj, post_state, copy, child):
    outputs = stdout_obj.get("outputs")
    if not isinstance(outputs, dict) or not outputs:
        raise H.PrepError("stdout outputs map missing")
    new_rels = {r["rel"] for r in step["expected_new_files"]}
    files = post_state["worktree"]["files"]
    output_paths = set()
    for role, ref in outputs.items():
        if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
            raise H.PrepError(f"stdout output ref invalid: {role}")
        rel = ref.get("path")
        if rel not in new_rels or rel not in files:
            raise H.PrepError(f"stdout output not an expected new file: {role}")
        if files[rel]["sha256"] != ref.get("sha256"):
            raise H.PrepError(f"stdout output sha mismatch actual post file: {role}")
        output_paths.add(rel)
    if output_paths != new_rels:
        raise H.PrepError("stdout outputs do not cover all expected new files")
    spec = step.get("output_json_check")
    if not spec:
        return None
    rel = spec["rel"]
    if rel not in new_rels or rel not in files:
        raise H.PrepError(f"output json not expected new file: {rel}")
    p = copy / rel
    if p.is_symlink() or not p.is_file():
        raise H.PrepError(f"output json missing/symlink: {rel}")
    obj = H.read_json_regular(p, f"output json {rel}")
    if spec.get("expected_keys") is not None and set(obj) != set(spec["expected_keys"]):
        raise H.PrepError(f"output json keys mismatch: {rel}")
    for k, v in spec.get("fixed_fields", {}).items():
        if obj.get(k) != v:
            raise H.PrepError(f"output json fixed field mismatch {rel}.{k}")
    fsha = stdout_obj.get("file_sha256")
    if fsha != files[rel]["sha256"]:
        raise H.PrepError("stdout file_sha256 differs from actual post file")
    expected_name = spec.get("expected_artifact_name")
    if expected_name is not None:
        rows = obj.get("artifacts")
        art_rel = spec["expected_artifact_rel"]
        if art_rel not in files:
            raise H.PrepError("expected artifact file missing in post inventory")
        expected_row = {"name": expected_name, "path": art_rel, "sha256": files[art_rel]["sha256"]}
        if not isinstance(rows, list) or rows != [expected_row]:
            raise H.PrepError("stage report artifacts refs mismatch")
        if stdout_obj.get("artifact_names") != [expected_name]:
            raise H.PrepError("stdout artifact_names mismatch")
    for key in ("expected_production_state", "expected_production_profile"):
        if key in spec:
            ref = spec[key]
            if obj.get(key.replace("expected_", "")) != ref:
                raise H.PrepError(f"stage report {key} mismatch")
            if ref.get("path") not in files or files[ref["path"]]["sha256"] != ref.get("sha256"):
                raise H.PrepError(f"stage report {key} actual file mismatch")
    if "expected_contract" in spec and obj.get("contract") != spec["expected_contract"]:
        raise H.PrepError("stage report contract mismatch")
    timestamp_binding = None
    ts = spec.get("stage_timestamp_check")
    if ts:
        if "recorded_at" in spec.get("fixed_fields", {}):
            raise H.PrepError("stage output_json_check fixes recorded_at")
        s_begin = stdout_obj.get(ts["window_begin_field"])
        s_end = stdout_obj.get(ts["window_end_field"])
        s_rec = stdout_obj.get(ts["summary_field"])
        begin = _parse_sec(H, s_begin, "stage_child_begin_utc")
        end = _parse_sec(H, s_end, "stage_child_end_utc")
        rec = _parse_sec(H, s_rec, "report_recorded_at")
        rep = _parse_sec(H, obj.get(ts["report_field"]), "report recorded_at")
        if rec != rep:
            raise H.PrepError("stage summary report_recorded_at differs from report recorded_at")
        if not begin <= rec <= end:
            raise H.PrepError("stage report recorded_at outside actual stage child begin/end")
        if not isinstance(child, dict):
            raise H.PrepError("supervisor child record unavailable for stage time window")
        c_start = _parse_sec(H, child.get("started_utc"), "child.started_utc")
        c_end = _parse_sec(H, child.get("ended_utc"), "child.ended_utc")
        if not c_start <= begin <= end <= c_end:
            raise H.PrepError("stage child window outside supervisor child begin/end")
        for forbidden in ts.get("forbid_recorded_at", []):
            if obj.get(ts["report_field"]) == forbidden:
                raise H.PrepError("stage report recorded_at equals fixed prior value")
        timestamp_binding = {
            "report_recorded_at": s_rec,
            "stage_child_begin_utc": s_begin,
            "stage_child_end_utc": s_end,
            "precision": ts.get("precision"),
            "report_field_equals_summary": True,
            "recorded_within_stage_child_window": True,
            "within_supervisor_child_window": True,
        }
    for absent_rel in spec.get("forbid_absent_after", []):
        if os.path.lexists(copy / absent_rel):
            raise H.PrepError(f"forbidden path present after step: {absent_rel}")
    for absent_rel in step.get("forbid_absent_after", []):
        if os.path.lexists(copy / absent_rel):
            raise H.PrepError(f"forbidden path present after step: {absent_rel}")
    out = {"self_digest": None, "output_rel": rel}
    if timestamp_binding is not None:
        out["timestamp_binding"] = timestamp_binding
    return out


def _write_failure(H, rd, plan, summary, step_key, stage_name, exc, extra=None):
    name = ("execute-failure.json" if step_key is None else
            next((s["raw_files"]["failure"] for s in plan.get("steps", []) if s["key"] == step_key),
                 f"{step_key}-failure.json"))
    rec = {
        "schema": "rephase-1-publication-candidate-weekly-validation-04-failure-v1",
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
    if isinstance(summary, dict):
        summary.update({"status": "FAILED", "failure_step": step_key,
                        "failure_stage": stage_name, "failure_file": str(fp),
                        "failure": rec["error"], "finished_utc": H.utc()})
        ep = rd / "run-evidence.json"
        if not ep.exists():
            try:
                H.write_json_x(ep, summary)
            except BaseException:
                pass
    print(json.dumps({"status": "FAILED", "step": step_key, "stage": stage_name,
                      "failure_file": str(fp),
                      "error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False, indent=2))
    return 1


def run_weekly_validation_sequence(plan_arg, confirmation_arg, run_dir_arg):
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
        "schema": "rephase-1-publication-candidate-weekly-validation-04-run-v1",
        "status": "RUNNING", "operation": OPERATION, "scope": SCOPE,
        "started_utc": H.utc(), "plan_sha256": plan_sha,
        "confirmation_sha256": conf_sha,
        "supervisor_sha256": H.s256_file(SCRIPT),
        "adapter_sha256": H.s256_file(ADAPTER),
        "controller_sha256": H.s256_file(PLANNER),
        "run_dir": str(rd), "scratch": str(sc), "child_umask": "0o002",
        "child_timeout_sec": SINGLE_TIMEOUT_SEC, "term_grace_sec": TERM_GRACE_SEC,
        "child_constraints": constraints, "plan_ids": ids,
        "steps": {}, "completed_steps": [], "failures": [],
        "scope_note": "One fresh W34 stage-validation child only; no retry/rebuild/State advance/Preview/release",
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
            raise H.PrepError("initial copy does not match plan verified W34 candidate-post baseline")
        H.verify_pin_list(copy, plan["preserved_pins"])
        summary["prior_failed_evidence_verified"] = _verify_external_pins(plan)
        summary["initial_state_hashes"] = H.state_hashes(prev_state)
        step = plan["steps"][0]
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
                "schema": "rephase-1-publication-candidate-weekly-validation-04-marker-v1",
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
                    f"timed_out={child.get('timed_out') if isinstance(child, dict) else None} "
                    f"cleanup_failed={child.get('group_cleanup_failed') if isinstance(child, dict) else None}")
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
            output_check = _verify_outputs(H, step, stdout_obj, post_state, copy, child)
            H.write_json_x(rd / files["post"], {
                "schema": "rephase-1-publication-candidate-weekly-validation-04-step-post-v1",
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
                "raw_files_present": [n for n in (files["stdout"], files["stderr"], files["supervision"])
                                      if (rd / n).exists()],
            }
            return _write_failure(H, rd, plan, summary, key, stage, exc, extra)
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
        summary["prior_failed_evidence_verified_final"] = _verify_external_pins(plan)
        summary.update({
            "status": "WEEKLY_VALIDATION_04_PASS",
            "finished_utc": H.utc(),
            "final_state_hashes": H.state_hashes(prev_state),
            "expected_new_files": sorted(exp_files),
            "expected_new_dirs": sorted(exp_dirs),
            "note": "One fresh W34 stage validation report only; States/authorities/Git DB unchanged; no retry",
        })
        H.write_json_x(rd / "run-evidence.json", summary)
        print(json.dumps({"status": summary["status"],
                          "run_evidence": str(rd / "run-evidence.json"),
                          "completed_steps": summary["completed_steps"],
                          "final_state_hashes": summary["final_state_hashes"]},
                         ensure_ascii=False, indent=2))
        return 0
    except BaseException as exc:
        return _write_failure(H, rd, plan, summary, None, stage, exc)


def preparation_guard_checks(plan_path):
    H = _load_weekly02()
    plan = H.read_json_regular(plan_path, "plan")
    steps = plan.get("steps", [])
    if (plan.get("operation") != OPERATION or plan.get("scope") != SCOPE
            or len(steps) != 1 or steps[0].get("key") != "W34_STAGE_VALIDATION"):
        raise RuntimeError("preparation guard plan identity mismatch")
    step = steps[0]
    copy_root = pathlib.Path(plan["paths"]["candidate_work"]).resolve()
    prev = H.snapshot_state(copy_root)
    dc_fn = H.data_check.__globals__.get("precondition_checks")
    rp_fn = H.real_preflight.__globals__.get("precondition_checks")
    if dc_fn is not rp_fn or dc_fn is not H.precondition_checks:
        raise RuntimeError("corrected precondition_checks not shared by DATA/REAL")
    if dc_fn.__code__.co_filename != str(CORRECTED_HELPER):
        raise RuntimeError("corrected precondition_checks source mismatch")
    drec = H.data_check(plan, step, prev, copy_root)
    if drec.get("status") != "DATA_PASS" or drec.get("step_key") != "W34_STAGE_VALIDATION":
        raise RuntimeError(f"runtime DATA guard positive failed: {drec}")
    missing_marker = pathlib.Path("/tmp/opencode") / (
        "weekly-validation-04-missing-marker-" + str(os.getpid()) + "-" + str(time.monotonic_ns()))
    if os.path.lexists(missing_marker):
        raise RuntimeError("guard check missing marker path unexpectedly present")
    wrong_checks = []
    for wrong in (1200, 3601):
        wrong_step = copy.deepcopy(step)
        wrong_step["command"]["timeout_sec"] = wrong
        try:
            H.data_check(plan, wrong_step, prev, copy_root)
        except H.PrepError as exc:
            data_err = str(exc)
        else:
            raise RuntimeError(f"wrong deadline {wrong} not rejected by runtime DATA guard")
        if data_err != "step timeout/umask mismatch":
            raise RuntimeError(f"unexpected wrong deadline DATA error {wrong}: {data_err}")
        try:
            H.real_preflight(plan, wrong_step, prev, missing_marker, copy_root)
        except H.PrepError as exc:
            real_err = str(exc)
        else:
            raise RuntimeError(f"wrong deadline {wrong} not rejected by runtime REAL guard")
        if real_err != "step timeout/umask mismatch":
            raise RuntimeError(f"unexpected wrong deadline REAL error {wrong}: {real_err}")
        if os.path.lexists(missing_marker):
            raise RuntimeError("wrong deadline real_preflight created missing marker path")
        wrong_checks.append({"timeout_sec": wrong, "data_check_error": data_err,
                             "real_preflight_error": real_err})
    try:
        H.real_preflight(plan, step, prev, missing_marker, copy_root)
    except H.PrepError as exc:
        marker_err = str(exc)
    else:
        raise RuntimeError("correct REAL step accepted without marker")
    if marker_err != "exclusive marker missing at real preflight":
        raise RuntimeError(f"unexpected correct REAL missing marker error: {marker_err}")
    if os.path.lexists(missing_marker):
        raise RuntimeError("correct real_preflight missing marker check created marker path")
    if os.path.lexists(INITIAL / RUN_DIR_NAME):
        raise RuntimeError("run dir unexpectedly present during preparation guard check")
    after = H.snapshot_state(copy_root)
    if not H.states_equal(prev, after):
        raise RuntimeError("candidate-work changed during preparation guard check")
    return {
        "status": "RUNTIME_DATA_REAL_GUARD_CHECK_PASS",
        "data_check_status": drec["status"],
        "data_check_step_key": drec.get("step_key"),
        "data_check_preconditions": drec.get("preconditions"),
        "corrected_precondition_used_by_data_and_real": True,
        "corrected_helper_path": str(CORRECTED_HELPER.relative_to(WS)),
        "corrected_helper_sha256": CORRECTED_HELPER_PIN[1],
        "wrong_deadline_checks": wrong_checks,
        "real_preflight_correct_step_after_precondition_error": marker_err,
        "missing_marker_absent_before_after": True,
        "marker_created": False,
        "child_launched": False,
        "run_dir_absent": True,
        "copy_unchanged": True,
    }


def main():
    ap = argparse.ArgumentParser(description="W34-only fresh stage-validation supervisor")
    ap.add_argument("--plan", default=None)
    ap.add_argument("--confirmation", required=True)
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    return run_weekly_validation_sequence(args.plan, args.confirmation, args.run_dir)


if __name__ == "__main__":
    sys.exit(main())
