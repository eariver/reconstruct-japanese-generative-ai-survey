#!/usr/bin/env python3
"""Serial supervisor for publication-candidate normal advance-stage SP then W34.

Uses only checked-pinned pure supervision helpers loaded by the confirmed
weekly-02 supervisor module (pinned here). The old source-operation runner and
weekly-02 run_weekly_sequence/main are never called. The only child operation
is the prepared adapter running normal survey_agent_control_v2 advance-stage;
DATA/marker/REAL/pre-State/child/post raw evidence is exclusive and partials
preserved.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import importlib.util
import inspect
import json
import os
import pathlib
import resource
import stat
import sys
import time
import traceback

WS = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
PACKET = WS / "notes/rephase-1-publication-candidate-20261227"
INITIAL = PACKET / "advance-v3"
CODE_DIR = INITIAL / "code"
SCRIPT = pathlib.Path(__file__).resolve()
ADAPTER = CODE_DIR / "advance_adapter.py"
PLANNER = CODE_DIR / "advance_planner.py"
CANDIDATE = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
WEEKLY02 = WS / "notes/rephase-1-reader-layout-20261226/weekly-02/code/weekly_supervisor.py"
WEEKLY02_PIN = (18824, "9719fb8b476ae52d1960d2b1b6b06b95deaea7d8b23f82df646a9d9493e458c6")
OLD_SUPERVISOR = WS / "notes/rephase-1-reader-layout-20261226/source-operation/code/source_supervisor.py"
OLD_SUPERVISOR_PIN = (53467, "3ec11f40b9cfeea8ff11c459ae4e083226c44a1e454e3b6a62dcabbdcdc86b17")
PLAN_SCHEMA = "rephase-1-publication-candidate-advance-stage-v3"
CONFIRM_SCHEMA = "rephase-1-publication-candidate-advance-stage-v3-confirmation-v1"
OPERATION = "run-advance-stage-v3-01"
SCOPE = "SP_THEN_W34_NORMAL_ADVANCE_STAGE_VALIDATED_DRAFT_TO_RELEASE_CANDIDATE"
RUN_DIR_NAME = "run-advance-stage-v3-01"
RUN_DIR_PARENT = INITIAL
SCRATCH_PATH = "/tmp/opencode/publication-candidate-advance-stage-v3-01"
CHILD_UMASK = 0o002
SINGLE_TIMEOUT_SEC = 1200
TERM_GRACE_SEC = 5
CONTRACT_KEYS = (
    "pipeline_contract_version", "pipeline_contract_sha256",
    "quality_contract_version", "quality_contract_sha256",
    "research_profile_version", "research_profile_sha256",
    "publication_profile_version", "publication_profile_sha256",
)
REQUIRED_HELPERS = (
    "walk_tree", "snapshot_state", "state_hashes", "states_equal", "verify_pin_list",
    "run_supervised", "resolve_env", "validate_stdout_spec", "data_check",
    "real_preflight", "jdigest", "s256_file", "s256_bytes", "utc", "PrepError",
    "read_json_regular", "write_json_x", "write_json_replace",
    "apply_low_priority_and_rlimit",
)
OLD_RUNNER_NAMES = (
    "run_sequence", "cmd_plan", "cmd_data_preflight", "cmd_smoke", "cmd_execute",
    "execute_plan", "verify_route_post", "verify_sp_data",
)
PRECONDITION_GUARD_LINE = (
    '    if cmd.get("timeout_sec") != 1200 or cmd.get("term_grace_sec") != 5 '
    'or cmd.get("child_umask") != "0o002":'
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
    if mod.precondition_checks is not mod.data_check.__globals__.get("precondition_checks") \
            or mod.precondition_checks is not mod.real_preflight.__globals__.get("precondition_checks"):
        raise RuntimeError("runtime precondition_checks not shared by DATA/REAL")
    if mod.precondition_checks.__code__.co_filename != str(OLD_SUPERVISOR):
        raise RuntimeError("runtime precondition_checks source is not pinned old helper")
    src_text = inspect.getsource(mod.precondition_checks)
    if PRECONDITION_GUARD_LINE not in src_text or "expected_timeout" in src_text:
        raise RuntimeError("runtime precondition_checks 1200s/5s/umask guard text mismatch")
    old_b = OLD_SUPERVISOR.read_bytes()
    if (len(old_b), _sha_bytes(old_b)) != OLD_SUPERVISOR_PIN:
        raise RuntimeError("old source-operation supervisor pin mismatch")
    _LOADED = mod
    return mod


def verify_own_config():
    H = _load_weekly02()
    if H.precondition_checks is not H.data_check.__globals__.get("precondition_checks") \
            or H.precondition_checks is not H.real_preflight.__globals__.get("precondition_checks"):
        raise RuntimeError("runtime precondition guard inactive")
    return {
        "status": "PUBLICATION_CANDIDATE_ADVANCE_SUPERVISOR_CONFIG_VERIFIED",
        "script": str(SCRIPT.relative_to(WS)),
        "script_bytes": SCRIPT.stat().st_size,
        "script_sha256": _s256_file(SCRIPT),
        "weekly_02_supervisor_source": {
            "path": str(WEEKLY02.relative_to(WS)),
            "bytes": WEEKLY02_PIN[0], "sha256": WEEKLY02_PIN[1],
        },
        "pure_helper_source": {
            "path": str(OLD_SUPERVISOR.relative_to(WS)),
            "bytes": OLD_SUPERVISOR_PIN[0], "sha256": OLD_SUPERVISOR_PIN[1],
        },
        "helpers_source": "confirmed weekly-02 load_reviewed_pure_helpers (v5 pins verified)",
        "v5_blocks_verified": True,
        "old_runner_functions_absent": True,
        "loaded_helpers": sorted(REQUIRED_HELPERS),
        "low_priority_nice": 10,
        "inherited_rlimit_as_bytes": 4 * 1024 ** 3,
        "per_child_timeout_sec": SINGLE_TIMEOUT_SEC,
        "term_grace_sec": TERM_GRACE_SEC,
        "child_umask": "0o002",
        "precondition_checks_source": str(OLD_SUPERVISOR.relative_to(WS)),
        "precondition_checks_expected_timeout_sec": 1200,
        "precondition_checks_expected_term_grace_sec": 5,
        "precondition_checks_expected_child_umask": "0o002",
        "precondition_checks_shared_by_data_and_real": True,
        "no_concurrent_heavy_work": True,
    }


def _path_inside(child, parent):
    c, p = os.path.realpath(child), os.path.realpath(parent)
    return c == p or c.startswith(p + os.sep)


def _parse_utc_seconds(value, label):
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ValueError(f"{label} not UTC Z string")
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception as exc:
        raise ValueError(f"{label} invalid timestamp: {exc}") from exc
    if parsed.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z") != value:
        raise ValueError(f"{label} not canonical UTC seconds")
    return parsed


def _write_bytes_x(path, data):
    path = pathlib.Path(path)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise RuntimeError("short write raw bytes")
            off += n
    finally:
        os.close(fd)
    os.chmod(path, 0o644)


def _write_refusal(H, stage, exc, extra):
    d = INITIAL / "refusals"
    d.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    payload = {
        "schema": "rephase-1-publication-candidate-advance-stage-v3-refusal-v1",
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


def _verify_external_pins(plan):
    pins = plan.get("prior_evidence")
    if not isinstance(pins, dict) or not pins:
        raise RuntimeError("plan prior_evidence pins missing")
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


def _validate_plan_and_confirmation(H, plan, confirm, plan_path, conf_path):
    if (plan.get("schema") != PLAN_SCHEMA or plan.get("operation") != OPERATION
            or plan.get("scope") != SCOPE):
        raise RuntimeError("plan identity/schema mismatch")
    sup = plan.get("supervisor") or {}
    if (sup.get("path") != str(SCRIPT.relative_to(WS))
            or sup.get("sha256") != _s256_file(SCRIPT)
            or sup.get("bytes") != SCRIPT.stat().st_size):
        raise RuntimeError("plan supervisor pin mismatch")
    if sup.get("weekly_02_supervisor_source", {}).get("sha256") != WEEKLY02_PIN[1]:
        raise RuntimeError("plan weekly-02 source pin mismatch")
    if sup.get("pure_helper_source", {}).get("sha256") != OLD_SUPERVISOR_PIN[1]:
        raise RuntimeError("plan pure helper source pin mismatch")
    if (sup.get("per_child_timeout_sec") != SINGLE_TIMEOUT_SEC
            or sup.get("term_grace_sec") != TERM_GRACE_SEC
            or sup.get("child_umask") != "0o002"):
        raise RuntimeError("plan supervisor timeout/umask metadata mismatch")
    adapter = plan.get("adapter") or {}
    if (adapter.get("path") != str(ADAPTER.relative_to(WS))
            or adapter.get("sha256") != _s256_file(ADAPTER)
            or adapter.get("bytes") != ADAPTER.stat().st_size):
        raise RuntimeError("plan adapter pin mismatch")
    controller = plan.get("controller") or {}
    if (controller.get("path") != str(PLANNER.relative_to(WS))
            or controller.get("sha256") != _s256_file(PLANNER)
            or controller.get("bytes") != PLANNER.stat().st_size):
        raise RuntimeError("plan controller pin mismatch")
    req = plan.get("requirements") or {}
    for label, rel in (
            ("astra_advance", "notes/rephase-1-publication-candidate-20261227/astra-advance.md"),
            ("astra_resolution", "notes/rephase-1-publication-candidate-20261227/astra-resolution.md"),
            ("astra_continuation", "notes/rephase-1-publication-candidate-20261227/astra-continuation.md"),
            ("astra_advance_correction", "notes/rephase-1-publication-candidate-20261227/astra-advance-correction.md"),
            ("astra_advance_order", "notes/rephase-1-publication-candidate-20261227/astra-advance-order.md"),
            ("independent_advance_plan", "notes/rephase-1-publication-candidate-20261227/independent-advance-plan.md")):
        spec = req.get(label) or {}
        if spec.get("rel") != rel or spec.get("sha256") != _s256_file(WS / rel):
            raise RuntimeError(f"plan requirements pin mismatch {label}")
    if (plan.get("confirmation", {}).get("required_before_execute") is not True
            or plan.get("confirmation", {}).get("schema_version") != CONFIRM_SCHEMA):
        raise RuntimeError("plan confirmation rule mismatch")
    if not (plan.get("marker_and_raw", {}).get("retry_allowed") is False
            and plan.get("marker_and_raw", {}).get("cleanup_allowed") is False
            and plan.get("marker_and_raw", {}).get("partials_preserved") is True):
        raise RuntimeError("plan retry/cleanup boundary mismatch")
    ec = plan.get("execution_contract", {})
    if (ec.get("data_real_checks_chained_from_exact_previous_post") is not True
            or ec.get("w34_baseline_equals_exact_sp_post") is not True
            or ec.get("one_artifact_only") is not True
            or ec.get("validation_provenance_preserved") is not True
            or ec.get("preview_pending_preserved") is not True):
        raise RuntimeError("plan execution contract boundary mismatch")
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
    expected_control_names = [
        "publication-candidate", "publication-pdf", "quality-regression-bundle",
        "reader-manuscript", "reader-surface-gate", "semantic-review",
        "validated-source", "visual-review"]
    for route in ("SP-efficient-llm-2026", "2026-W34"):
        rf = (plan.get("route_facts") or {}).get(route) or {}
        arts = rf.get("artifacts", [])
        if sorted(a.get("name") for a in arts) != expected_control_names or len(arts) != 8:
            raise RuntimeError(f"plan route control artifacts mismatch {route}")
        for row in arts:
            rel = row.get("path")
            spec = (plan.get("preserved_pins") or {}).get(rel)
            if not isinstance(spec, dict) or spec.get("bytes") != row.get("bytes") \
                    or spec.get("sha256") != row.get("sha256") \
                    or spec.get("mode") != row.get("mode") or spec.get("rel") != rel:
                raise RuntimeError(f"plan control artifact pin not preserved {route}:{row.get('name')}")
    steps = plan.get("steps", [])
    if not isinstance(steps, list) or len(steps) != 2 \
            or [s.get("key") for s in steps] != ["SP_ADVANCE_STAGE", "W34_ADVANCE_STAGE"]:
        raise RuntimeError("plan steps invalid")
    for s in steps:
        cmd = s.get("command", {})
        code = cmd.get("code", "")
        if not isinstance(code, str) or cmd.get("argv") != ["python3", "-B", "-c", code] \
                or cmd.get("code_sha256") != H.s256_bytes(code.encode()) \
                or cmd.get("cwd") != str(CANDIDATE) \
                or cmd.get("timeout_sec") != SINGLE_TIMEOUT_SEC \
                or cmd.get("term_grace_sec") != TERM_GRACE_SEC \
                or cmd.get("child_umask") != "0o002":
            raise RuntimeError(f"step command/deadline pin mismatch {s.get('key')}")
        compile(code, f"<plan-{s.get('key')}>", "exec")
        H.resolve_env(cmd.get("env_template", {}), "/tmp/opencode/placeholder-check")
        if (not isinstance(s.get("expected_new_files"), list)
                or len(s["expected_new_files"]) != 2
                or not isinstance(s.get("expected_new_dirs"), list)
                or len(s.get("expected_changed_files", [])) != 1):
            raise RuntimeError(f"step expected specs invalid {s.get('key')}")
        raw = s.get("raw_files", {})
        if not isinstance(raw, dict) or set(raw) != {
                "marker", "stdout", "stderr", "supervision", "failure",
                "data", "real", "post", "pre_state"}:
            raise RuntimeError("step raw_files invalid")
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
        raise RuntimeError("run dir must be fresh run-advance-stage-v3-01 in advance-v3")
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


def _expected_checkpoint_bytes(rf, recorded_at):
    contract = {k: rf["contract"][k] for k in CONTRACT_KEYS}
    prior_expected = [
        "publication-pdf", "quality-regression-bundle", "reader-manuscript",
        "reader-surface-gate", "semantic-review", "validated-source", "visual-review"]
    candidate_rows = [row for row in rf.get("artifacts", [])
                      if row.get("name") == "publication-candidate"]
    prior_rows = sorted([row for row in rf.get("artifacts", [])
                         if row.get("name") != "publication-candidate"],
                        key=lambda r: r.get("name"))
    if len(rf.get("artifacts", [])) != 8 or len(candidate_rows) != 1 \
            or [row.get("name") for row in prior_rows] != prior_expected:
        raise RuntimeError("route_facts artifacts must be seven prior control pins plus one publication-candidate")
    artifacts = [{"name": row["name"], "path": row["path"], "sha256": row["sha256"]}
                 for row in candidate_rows]
    reviews = []
    for row in rf["normalized_reviews"]:
        reviews.append({
            "check_id": row["check_id"], "kind": row["kind"], "status": row["status"],
            "executor": row["executor"], "evidence": row["evidence"],
            "result": {"path": row["result"]["path"], "sha256": row["result"]["sha256"]},
        })
    payload = {
        "schema_version": "2.0-rc1",
        "issue_id": rf["issue_id"],
        "from_state": "VALIDATED_DRAFT",
        "to_state": rf["expected_post_control"]["lifecycle_state"],
        "checkpoints": [],
        "recorded_at": recorded_at,
        "implementation": {
            "repository_commit_sha": rf["expected_commit_sha"],
            "orchestrator_version": rf["orchestrator_version"],
        },
        "contract": contract,
        "artifacts": artifacts,
        "reviews": reviews,
        "summary": rf["summary"],
    }
    return (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _expected_state_bytes(rf, pre_state_bytes, recorded_at, checkpoint_bytes):
    state = json.loads(pre_state_bytes.decode("utf-8"))
    updated = copy.deepcopy(state)
    current = state["lifecycle_state"]
    updated["lifecycle_state"] = rf["expected_post_control"]["lifecycle_state"]
    updated["history"].append({
        "from": current,
        "to": rf["expected_post_control"]["lifecycle_state"],
        "recorded_at": recorded_at,
        "repository_commit_sha": rf["expected_commit_sha"],
    })
    updated["next_action"] = rf["expected_post_control"]["next_action"]
    updated["terminal_reason"] = rf["expected_post_control"]["terminal_reason"]
    return (json.dumps(updated, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _verify_advance_post(plan, step, prev_state, post_state, stdout_bytes,
                         copy, H, child, pre_state_bytes, pre_raw_path,
                         w34_baseline_ok):
    rf = plan["route_facts"][step["route"]]
    stdout_obj = H.validate_stdout_spec(step, stdout_bytes)
    begin = _parse_utc_seconds(stdout_obj.get("advance_child_begin_utc"), "stage_child_begin_utc")
    end = _parse_utc_seconds(stdout_obj.get("advance_child_end_utc"), "stage_child_end_utc")
    rec_str = stdout_obj.get("checkpoint_recorded_at")
    rec = _parse_utc_seconds(rec_str, "checkpoint_recorded_at")
    if not begin <= rec <= end:
        raise H.PrepError("checkpoint recorded_at outside actual advance CLI child begin/end")
    c_start = _parse_utc_seconds(child.get("started_utc"), "child.started_utc")
    c_end = _parse_utc_seconds(child.get("ended_utc"), "child.ended_utc")
    if not c_start <= begin <= end <= c_end:
        raise H.PrepError("advance child window outside supervisor child begin/end")
    if stdout_obj.get("cli_stdout_sha256") != rf["expected_cli_stdout_sha256"] \
            or stdout_obj.get("cli_stdout_bytes") != rf["expected_cli_stdout_bytes"]:
        raise H.PrepError("adapter CLI stdout digest/length mismatch")
    review_rel = rf["review_input"]["rel"]
    cp_rel = rf["checkpoint_rel"]
    state_rel = rf["state_rel"]
    inp_path = WS / rf["review_input_file"]["path"]
    inp_bytes = inp_path.read_bytes()
    if (len(inp_bytes), _sha_bytes(inp_bytes)) != (rf["review_input_file"]["bytes"],
                                                   rf["review_input_file"]["sha256"]):
        raise H.PrepError("prepared review input file pin mismatch")
    if (len(pre_state_bytes), _sha_bytes(pre_state_bytes)) != (rf["state_pin"][0], rf["state_pin"][1]):
        raise H.PrepError("pre-child State bytes pin mismatch")
    snap_path = WS / rf["before_state_file"]["path"]
    snap_bytes = snap_path.read_bytes()
    if snap_bytes != pre_state_bytes:
        raise H.PrepError("prepared before-State snapshot differs from actual pre-State")
    if pre_raw_path.read_bytes() != pre_state_bytes:
        raise H.PrepError("raw preserved pre-State bytes mismatch")
    review_path = copy / review_rel
    if not review_path.is_file() or review_path.is_symlink():
        raise H.PrepError("new review input missing/symlink")
    review_st = os.lstat(review_path)
    if not stat.S_ISREG(review_st.st_mode) or review_st.st_nlink != 1 \
            or oct(stat.S_IMODE(review_st.st_mode)) != "0o664":
        raise H.PrepError("new review input mode/type/nlink mismatch")
    review_bytes = review_path.read_bytes()
    if review_bytes != inp_bytes or (len(review_bytes), _sha_bytes(review_bytes)) != (
            rf["review_input"]["bytes"], rf["review_input"]["sha256"]):
        raise H.PrepError("installed review input bytes pin mismatch")
    pre_w, post_w = prev_state["worktree"], post_state["worktree"]
    pre_g, post_g = prev_state["git"], post_state["git"]
    exp_new = sorted([review_rel, cp_rel])
    exp_changed = [state_rel]
    new_files = sorted(set(post_w["files"]) - set(pre_w["files"]))
    gone_files = sorted(set(pre_w["files"]) - set(post_w["files"]))
    changed_files = sorted(p for p in set(pre_w["files"]) & set(post_w["files"])
                           if pre_w["files"][p] != post_w["files"][p])
    new_dirs = sorted(set(post_w["dirs"]) - set(pre_w["dirs"]))
    gone_dirs = sorted(set(pre_w["dirs"]) - set(post_w["dirs"]))
    if new_files != exp_new or gone_files or changed_files != exp_changed or new_dirs or gone_dirs:
        raise H.PrepError(f"file/dir delta mismatch new={new_files} gone={gone_files[:3]} "
                          f"changed={changed_files[:3]} new_dirs={new_dirs} gone_dirs={gone_dirs[:3]}")
    for rel in pre_w["files"]:
        if rel == state_rel:
            continue
        if post_w["files"].get(rel) != pre_w["files"][rel] \
                or post_w["nodes"].get(rel) != pre_w["nodes"][rel]:
            raise H.PrepError(f"pre-existing file changed outside allowed delta: {rel}")
    allowed_dirs = set(step.get("allowed_existing_dir_metadata_change", []))
    for d in pre_w["dirs"]:
        pn, qn = pre_w["nodes"][d], post_w["nodes"].get(d)
        if qn is None:
            raise H.PrepError(f"pre-existing dir missing {d}")
        if d in allowed_dirs:
            for k in ("dev", "ino", "mode", "kind"):
                if pn[k] != qn[k]:
                    raise H.PrepError(f"allowed dir changed {k} {d}")
        elif pn != qn:
            raise H.PrepError(f"unexpected existing dir metadata change {d}")
    cp_path = copy / cp_rel
    state_path = copy / state_rel
    for p, label in ((cp_path, "canonical checkpoint"), (state_path, "post-State")):
        st = os.lstat(p)
        if p.is_symlink() or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 \
                or oct(stat.S_IMODE(st.st_mode)) != "0o664":
            raise H.PrepError(f"{label} mode/type/nlink mismatch")
    cp_bytes = cp_path.read_bytes()
    cp_sha = _sha_bytes(cp_bytes)
    state_bytes = state_path.read_bytes()
    state_sha = _sha_bytes(state_bytes)
    if cp_sha != stdout_obj.get("checkpoint_sha256") or state_sha != stdout_obj.get("state_sha256"):
        raise H.PrepError("stdout summary output sha mismatch actual files")
    expected_outputs = {
        "review-input": {"path": review_rel, "sha256": rf["review_input"]["sha256"]},
        "checkpoint": {"path": cp_rel, "sha256": cp_sha},
        "state": {"path": state_rel, "sha256": state_sha},
    }
    if stdout_obj.get("outputs") != expected_outputs:
        raise H.PrepError("stdout outputs map mismatch actual outputs")
    expected_cp = _expected_checkpoint_bytes(rf, rec_str)
    if cp_bytes != expected_cp:
        raise H.PrepError("canonical checkpoint bytes differ from exact expected successor")
    cp_doc = json.loads(cp_bytes.decode("utf-8"))
    if cp_doc.get("checkpoints") != [] or cp_doc.get("from_state") != "VALIDATED_DRAFT" \
            or cp_doc.get("to_state") != "RELEASE_CANDIDATE" \
            or cp_doc.get("summary") != rf["summary"]:
        raise H.PrepError("canonical checkpoint control fields mismatch")
    if len(cp_doc.get("artifacts", [])) != 1 \
            or cp_doc["artifacts"][0]["name"] != "publication-candidate":
        raise H.PrepError("canonical checkpoint artifact set must be single publication-candidate")
    if state_bytes != _expected_state_bytes(rf, pre_state_bytes, rec_str, cp_bytes):
        raise H.PrepError("post-State bytes differ from exact expected successor")
    pre_doc = json.loads(pre_state_bytes.decode("utf-8"))
    post_doc = json.loads(state_bytes.decode("utf-8"))
    hist = post_doc.get("history")
    if not isinstance(hist, list) or len(hist) != len(pre_doc["history"]) + 1 \
            or hist[:-1] != pre_doc["history"]:
        raise H.PrepError("State history prefix/append mismatch")
    delta_row = hist[-1]
    if delta_row != {
            "from": "VALIDATED_DRAFT", "to": "RELEASE_CANDIDATE",
            "recorded_at": rec_str, "repository_commit_sha": rf["expected_commit_sha"]}:
        raise H.PrepError("State appended history row mismatch")
    if post_doc.get("checkpoint_provenance") != pre_doc.get("checkpoint_provenance"):
        raise H.PrepError("validation provenance changed unexpectedly")
    if post_doc.get("machine_checkpoints") != pre_doc.get("machine_checkpoints"):
        raise H.PrepError("machine checkpoints changed unexpectedly")
    if post_doc.get("human_gates") != {"architecture_review": "approved",
                                       "publication_preview": "pending"} \
            or post_doc.get("human_gate_provenance", {}).get("publication_preview") is not None:
        raise H.PrepError("Preview pending/approved gate state mismatch")
    val_prov = post_doc.get("checkpoint_provenance", {}).get("validation")
    if val_prov != {"path": rf["validation_checkpoint_rel"],
                    "sha256": rf["validation_checkpoint_pin"][1]}:
        raise H.PrepError("named validation provenance no longer binds DRAFT_COMPLETE checkpoint")
    if "VALIDATED_DRAFT" in post_doc.get("checkpoint_provenance", {}):
        raise H.PrepError("unexpected VALIDATED_DRAFT checkpoint_provenance entry")
    if post_doc.get("lifecycle_state") != "RELEASE_CANDIDATE" \
            or post_doc.get("next_action") != "PUBLICATION_PREVIEW" \
            or post_doc.get("terminal_reason") != "HUMAN_GATE_REACHED":
        raise H.PrepError("terminal Preview control mismatch")
    for rel in step.get("forbid_absent_after", []):
        if rel in post_w["files"] or rel in post_w["dirs"] or os.path.lexists(copy / rel):
            raise H.PrepError(f"forbidden path present after step: {rel}")
    if post_w["bad"] or post_g["bad"]:
        raise H.PrepError("post symlink/nonregular present")
    if any(r["nlink"] != 1 for r in post_w["files"].values()) \
            or any(r["nlink"] != 1 for r in post_g["files"].values()):
        raise H.PrepError("post nlink>1 present")
    if not all(m == "0o775" for m in post_w["dir_modes"].values()):
        raise H.PrepError("post dir mode not 0o775")
    if any("__pycache__" in p.split("/") or p.endswith(".pyc") for p in post_w["files"]):
        raise H.PrepError("post pycache/pyc present")
    preserved = H.verify_pin_list(copy, plan["preserved_pins"])
    if post_g != pre_g:
        raise H.PrepError("warmed Git DB changed during step")
    bg = plan["baseline_git"]
    if (post_g["inventory_sha256"], post_g["content_digest"], post_g["dirs_digest"],
            post_state["index_sha256"]) != (bg["inventory_sha256"], bg["content_digest"],
                                            bg["dirs_digest"], bg["index_sha256"]):
        raise H.PrepError("post Git DB differs plan baseline")
    if post_w["count"] != pre_w["count"] + 2 \
            or post_w["dir_count"] != pre_w["dir_count"]:
        raise H.PrepError("post count delta mismatch")
    return {
        "status": "ADVANCE_POST_PASS",
        "step_key": step["key"],
        "utc": H.utc(),
        "pre_state_hashes": H.state_hashes(prev_state),
        "post_state_hashes": H.state_hashes(post_state),
        "new_files": [
            {"rel": review_rel, "bytes": len(review_bytes), "sha256": _sha_bytes(review_bytes),
             "mode": "0o664", "nlink": 1},
            {"rel": cp_rel, "bytes": len(cp_bytes), "sha256": cp_sha,
             "mode": "0o664", "nlink": 1},
        ],
        "changed_files": [
            {"rel": state_rel, "pre_bytes": len(pre_state_bytes),
             "post_bytes": len(state_bytes),
             "pre_sha256": _sha_bytes(pre_state_bytes), "post_sha256": state_sha,
             "mode": "0o664", "nlink": 1},
        ],
        "gone_files": [],
        "new_dirs": [],
        "removed_dirs": [],
        "allowed_existing_dir_metadata_change": sorted(allowed_dirs),
        "preserved_pins": preserved,
        "git_db_unchanged": True,
        "counts": {"files": post_w["count"], "dirs": post_w["dir_count"],
                   "bytes": post_w["total_bytes"]},
        "stdout_spec_valid": True,
        "stdout_json": stdout_obj,
        "cli_stdout_exact_expected": True,
        "timestamp_binding": {
            "advance_child_begin_utc": stdout_obj["advance_child_begin_utc"],
            "advance_child_end_utc": stdout_obj["advance_child_end_utc"],
            "checkpoint_recorded_at": rec_str,
            "precision": "utc_seconds",
            "within_advance_child_window": True,
            "within_supervisor_child_window": True,
        },
        "checkpoint_exact_bytes_match": True,
        "state_exact_bytes_match": True,
        "checkpoint_checkpoints_empty": True,
        "checkpoint_artifact_set": ["publication-candidate"],
        "validation_provenance_unchanged": True,
        "preview_pending_preserved": True,
        "forbid_absent_after_verified": True,
        "history_delta": {
            "prefix_preserved": True,
            "length_before": len(pre_doc["history"]),
            "length_after": len(hist),
            "appended_entry": delta_row,
        },
        "review_report_binding": {
            "review_input_rel": review_rel,
            "review_input_sha256": rf["review_input"]["sha256"],
            "report_rel": rf["report_rel"],
            "report_sha256": rf["report_pin"][1],
            "report_recorded_at": rf["report_recorded_at"],
        },
        "pre_state_raw": {
            "path": str(pre_raw_path), "bytes": len(pre_state_bytes),
            "sha256": _sha_bytes(pre_state_bytes),
        },
        "w34_baseline_equals_exact_sp_post": w34_baseline_ok,
    }


def _write_failure(H, rd, plan, summary, step_key, stage_name, exc, extra=None):
    name = ("execute-failure.json" if step_key is None else
            next((s["raw_files"]["failure"] for s in plan.get("steps", []) if s["key"] == step_key),
                 f"{step_key}-failure.json"))
    rec = {
        "schema": "rephase-1-publication-candidate-advance-stage-v3-failure-v1",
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


def run_advance_sequence(plan_arg, confirmation_arg, run_dir_arg):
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
        "schema": "rephase-1-publication-candidate-advance-stage-v3-run-v1",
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
        "scope_note": "SP then W34 normal advance-stage VALIDATED_DRAFT->RELEASE_CANDIDATE only; validation provenance preserved, Preview pending; no Preview request/approval/Human decision/durable retention/network/publishing",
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
            raise H.PrepError("initial copy does not match plan weekly-validation-04 post baseline")
        H.verify_pin_list(copy, plan["preserved_pins"])
        summary["prior_evidence_verified"] = _verify_external_pins(plan)
        for route in ("SP-efficient-llm-2026", "2026-W34"):
            rf = plan["route_facts"][route]
            sb = (copy / rf["state_rel"]).read_bytes()
            if (len(sb), _sha_bytes(sb)) != (rf["state_pin"][0], rf["state_pin"][1]):
                raise H.PrepError(f"initial State pin mismatch {route}")
            snap = (WS / rf["before_state_file"]["path"]).read_bytes()
            if snap != sb or (len(snap), _sha_bytes(snap)) != (
                    rf["before_state_file"]["bytes"], rf["before_state_file"]["sha256"]):
                raise H.PrepError(f"initial before-State snapshot mismatch {route}")
        summary["initial_state_hashes"] = H.state_hashes(prev_state)
        step_post_states = {}
        for step in plan["steps"]:
            key = step["key"]
            files = step["raw_files"]
            rf = plan["route_facts"][step["route"]]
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
                    "schema": "rephase-1-publication-candidate-advance-stage-v3-marker-v1",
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
                stage = f"{key}:pre-state"
                pre_state_bytes = (copy / rf["state_rel"]).read_bytes()
                if (len(pre_state_bytes), _sha_bytes(pre_state_bytes)) != (
                        rf["state_pin"][0], rf["state_pin"][1]):
                    raise H.PrepError("actual pre-State bytes pin mismatch before child")
                pre_raw_path = rd / files["pre_state"]
                _write_bytes_x(pre_raw_path, pre_state_bytes)
                if pre_raw_path.read_bytes() != pre_state_bytes:
                    raise H.PrepError("raw pre-State readback mismatch")
                step_summary["pre_state"] = {
                    "path": str(pre_raw_path), "bytes": len(pre_state_bytes),
                    "sha256": _sha_bytes(pre_state_bytes),
                }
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
                w34_baseline_ok = True
                if key == "W34_ADVANCE_STAGE":
                    if "SP_ADVANCE_STAGE" not in step_post_states:
                        raise H.PrepError("W34 step lacks exact SP post baseline")
                    if H.state_hashes(prev_state) != step_post_states["SP_ADVANCE_STAGE"]:
                        raise H.PrepError("W34 baseline does not equal exact SP post")
                    w34_baseline_ok = True
                post_rec = _verify_advance_post(
                    plan, step, prev_state, post_state, stdout_bytes, copy, H,
                    child, pre_state_bytes, pre_raw_path, w34_baseline_ok)
                stdout_obj = json.loads(stdout_bytes.decode("utf-8"))
                H.write_json_x(rd / files["post"], {
                    "schema": "rephase-1-publication-candidate-advance-stage-v3-step-post-v1",
                    "step_key": key, "utc": H.utc(), "post": post_rec,
                    "stdout_json": stdout_obj,
                })
                step_summary.update({
                    "status": "PASS", "post": post_rec,
                    "post_file": {"path": str(rd / files["post"]),
                                  "sha256": H.s256_file(rd / files["post"])},
                    "post_state_hashes": H.state_hashes(post_state),
                })
                summary["completed_steps"].append(key)
                step_post_states[key] = H.state_hashes(post_state)
                prev_state = post_state
            except BaseException as exc:
                extra = {
                    "marker_exists": (rd / files["marker"]).exists(),
                    "raw_files_present": [n for n in (files["stdout"], files["stderr"],
                                                      files["supervision"], files["pre_state"])
                                          if (rd / n).exists()],
                }
                return _write_failure(H, rd, plan, summary, key, stage, exc, extra)
        exp_files = set()
        exp_changed = set()
        exp_dirs = set()
        for s in plan["steps"]:
            exp_files.update(r["rel"] for r in s["expected_new_files"])
            exp_changed.update(r["rel"] for r in s["expected_changed_files"])
            exp_dirs.update(r["rel"] for r in s["expected_new_dirs"])
        base_files = set(initial_state["worktree"]["files"])
        base_dirs = set(initial_state["worktree"]["dirs"])
        fin_files = set(prev_state["worktree"]["files"])
        fin_dirs = set(prev_state["worktree"]["dirs"])
        fin_changed = {p for p in base_files & fin_files
                       if initial_state["worktree"]["files"][p] != prev_state["worktree"]["files"][p]}
        if fin_files - base_files != exp_files or base_files - fin_files:
            raise H.PrepError("final file inventory delta differs from plan expected outputs")
        if fin_changed != exp_changed:
            raise H.PrepError("final changed file set differs from plan expected changes")
        if fin_dirs - base_dirs != exp_dirs or base_dirs - fin_dirs:
            raise H.PrepError("final directory inventory delta differs from plan expected outputs")
        summary["prior_evidence_verified_final"] = _verify_external_pins(plan)
        summary.update({
            "status": "ADVANCE_STAGE_SEQUENCE_PASS",
            "finished_utc": H.utc(),
            "final_state_hashes": H.state_hashes(prev_state),
            "expected_new_files": sorted(exp_files),
            "expected_changed_files": sorted(exp_changed),
            "expected_new_dirs": sorted(exp_dirs),
            "w34_baseline_equals_exact_sp_post": True,
            "note": "SP then W34 normal advance-stage VALIDATED_DRAFT->RELEASE_CANDIDATE only; canonical VALIDATED_DRAFT checkpoints with checkpoints [] and States created solely by CLI; validation provenance unchanged; Preview pending; no Preview approval, Human decision or publication action",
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
            or len(steps) != 2
            or [s.get("key") for s in steps] != ["SP_ADVANCE_STAGE", "W34_ADVANCE_STAGE"]):
        raise RuntimeError("preparation guard plan identity mismatch")
    copy_root = pathlib.Path(plan["paths"]["candidate_work"]).resolve()
    prev = H.snapshot_state(copy_root)
    dc_fn = H.data_check.__globals__.get("precondition_checks")
    rp_fn = H.real_preflight.__globals__.get("precondition_checks")
    if dc_fn is not rp_fn or dc_fn is not H.precondition_checks:
        raise RuntimeError("runtime precondition_checks not shared by DATA/REAL")
    if dc_fn.__code__.co_filename != str(OLD_SUPERVISOR):
        raise RuntimeError("runtime precondition_checks source mismatch")
    guard_src = inspect.getsource(dc_fn)
    if PRECONDITION_GUARD_LINE not in guard_src or "expected_timeout" in guard_src:
        raise RuntimeError("runtime precondition guard not exact 1200s/5s/umask old form")
    positives = []
    for step in steps:
        cmd = step.get("command", {})
        if (cmd.get("timeout_sec") != SINGLE_TIMEOUT_SEC
                or cmd.get("term_grace_sec") != TERM_GRACE_SEC
                or cmd.get("child_umask") != "0o002"):
            raise RuntimeError(f"plan step timeout/grace/umask mismatch {step.get('key')}")
        drec = H.data_check(plan, step, prev, copy_root)
        if drec.get("status") != "DATA_PASS" or drec.get("step_key") != step["key"]:
            raise RuntimeError(f"runtime DATA guard positive failed: {step.get('key')}: {drec}")
        positives.append({"step_key": step["key"], "data_check_status": drec["status"],
                          "data_check_preconditions": drec.get("preconditions")})
    missing_marker = pathlib.Path("/tmp/opencode") / (
        "advance-stage-missing-marker-" + str(os.getpid()) + "-" + str(time.monotonic_ns()))
    if os.path.lexists(missing_marker):
        raise RuntimeError("guard check missing marker path unexpectedly present")
    variants = [
        ("SP_ADVANCE_STAGE", "timeout_sec", 3600),
        ("SP_ADVANCE_STAGE", "timeout_sec", 1199),
        ("SP_ADVANCE_STAGE", "term_grace_sec", 4),
        ("SP_ADVANCE_STAGE", "term_grace_sec", 6),
        ("W34_ADVANCE_STAGE", "timeout_sec", 3600),
        ("W34_ADVANCE_STAGE", "term_grace_sec", 6),
    ]
    by_key = {s["key"]: s for s in steps}
    wrong_checks = []
    for key, field, value in variants:
        wrong_step = copy.deepcopy(by_key[key])
        wrong_step["command"][field] = value
        try:
            H.data_check(plan, wrong_step, prev, copy_root)
        except H.PrepError as exc:
            data_err = str(exc)
        else:
            raise RuntimeError(f"wrong {field}={value} not rejected by runtime DATA guard")
        if data_err != "step timeout/umask mismatch":
            raise RuntimeError(f"unexpected wrong {field}={value} DATA error: {data_err}")
        try:
            H.real_preflight(plan, wrong_step, prev, missing_marker, copy_root)
        except H.PrepError as exc:
            real_err = str(exc)
        else:
            raise RuntimeError(f"wrong {field}={value} not rejected by runtime REAL guard")
        if real_err != "step timeout/umask mismatch":
            raise RuntimeError(f"unexpected wrong {field}={value} REAL error: {real_err}")
        if os.path.lexists(missing_marker):
            raise RuntimeError(f"wrong {field}={value} created missing marker path")
        wrong_checks.append({"step_key": key, "field": field, "value": value,
                             "data_check_error": data_err, "real_preflight_error": real_err})
    real_missing = []
    for step in steps:
        try:
            H.real_preflight(plan, step, prev, missing_marker, copy_root)
        except H.PrepError as exc:
            marker_err = str(exc)
        else:
            raise RuntimeError(f"correct REAL step accepted without marker {step.get('key')}")
        if marker_err != "exclusive marker missing at real preflight":
            raise RuntimeError(f"unexpected correct REAL missing marker error: {marker_err}")
        if os.path.lexists(missing_marker):
            raise RuntimeError("correct real_preflight missing marker check created marker path")
        real_missing.append({"step_key": step["key"],
                             "real_preflight_error_after_precondition": marker_err})
    for p in (INITIAL / RUN_DIR_NAME, INITIAL / "refusals",
              INITIAL / "independent-confirmation.json", pathlib.Path(SCRATCH_PATH)):
        if os.path.lexists(p):
            raise RuntimeError(f"preparation guard path unexpectedly present: {p}")
    after = H.snapshot_state(copy_root)
    if not H.states_equal(prev, after):
        raise RuntimeError("candidate-work changed during preparation guard check")
    return {
        "status": "RUNTIME_DATA_REAL_GUARD_CHECK_PASS",
        "positive_data_checks": positives,
        "precondition_used_by_data_and_real": True,
        "precondition_source_old_helper": str(OLD_SUPERVISOR.relative_to(WS)),
        "precondition_expected_timeout_sec": 1200,
        "precondition_expected_term_grace_sec": 5,
        "precondition_expected_child_umask": "0o002",
        "plan_steps_timeout_grace": {"timeout_sec": SINGLE_TIMEOUT_SEC,
                                     "term_grace_sec": TERM_GRACE_SEC, "child_umask": "0o002"},
        "wrong_guard_checks": wrong_checks,
        "correct_real_missing_marker_checks": real_missing,
        "missing_marker_absent_before_after": True,
        "marker_created": False,
        "child_launched": False,
        "run_dir_absent": True,
        "refusals_absent": True,
        "confirmation_absent": True,
        "scratch_absent": True,
        "copy_unchanged": True,
        "process_nice": os.nice(0),
        "process_rlimit_as": list(resource.getrlimit(resource.RLIMIT_AS)),
    }


def main():
    ap = argparse.ArgumentParser(description="Publication-candidate advance-stage serial step supervisor")
    ap.add_argument("--plan", default=None)
    ap.add_argument("--confirmation", required=True)
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    return run_advance_sequence(args.plan, args.confirmation, args.run_dir)


if __name__ == "__main__":
    sys.exit(main())
