#!/usr/bin/env python3
"""Fresh compact supervisor for read-only pending Preview predicates (SP then W34 once).

Loads only the reviewed pure v5 supervision block from the pinned, machine-hashed
source supervisor via AST block hashes, then executes the retained
scripts.survey_human_gate_v2 read-only pending-Preview predicates for SP then W34.
No operator Git commands, no mutators/CLI/rendering/network, no retry or cleanup.
Exclusive DATA/marker/REAL/logs/supervision/post records under the fresh pending
packet run directory; full pre/post filesystem/DB inventory pin checks.
"""
from __future__ import annotations

import argparse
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
import zlib

sys.dont_write_bytecode = True

WS = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
UNIT = WS / "notes/rephase-1-preview-retention-20261228"
PENDING = UNIT / "pending"
SCRIPT = pathlib.Path(__file__).resolve()
PLAN_PATH = PENDING / "plan.json"
CHILD_PATH = PENDING / "pending_child.py"

LOW_PRIORITY_NICE = 10
RLIMIT_AS_BYTES = 4 * 1024 ** 3
CHILD_UMASK = 0o002
PER_CHILD_TIMEOUT_SEC = 1200
TERM_GRACE_SEC = 5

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
FORBIDDEN_OLD_FUNCTIONS = (
    "run_sequence", "cmd_plan", "cmd_data_preflight", "cmd_smoke",
    "cmd_execute", "execute_plan", "verify_route_post", "verify_sp_data",
    "main",
)
FORBIDDEN_ENV = (
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_CEILING_DIRECTORIES",
    "GIT_CONFIG", "GIT_CONFIG_COUNT",
)


class PendingError(RuntimeError):
    pass


def utc():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with pathlib.Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def jdigest(obj) -> str:
    return sha256_bytes(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))


def mode_str(mode: int) -> str:
    return oct(stat.S_IMODE(mode))


def strict_json_object(raw: bytes, label: str) -> dict:
    def no_dupes(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise PendingError(f"duplicate JSON key in {label}: {key!r}")
            obj[key] = value
        return obj

    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=no_dupes)
    except PendingError:
        raise
    except Exception as exc:
        raise PendingError(f"{label} JSON invalid: {exc}") from exc
    if not isinstance(obj, dict):
        raise PendingError(f"{label} is not a JSON object")
    return obj


def read_file_regular(path, label: str) -> bytes:
    p = pathlib.Path(path)
    st = os.lstat(p)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        raise PendingError(f"{label} missing/symlink/nonregular: {p}")
    return p.read_bytes()


def read_json_regular(path, label: str) -> dict:
    return strict_json_object(read_file_regular(path, label), label)


def write_bytes_x(path, data: bytes) -> None:
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise PendingError("short write")
            off += n
        os.fsync(fd)
    finally:
        os.close(fd)


def write_json_x(path, obj) -> dict:
    data = (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    write_bytes_x(path, data)
    return {"path": str(path), "bytes": len(data), "sha256": sha256_bytes(data)}


def file_ref(path) -> dict:
    p = pathlib.Path(path)
    b = read_file_regular(p, f"file_ref {p}")
    return {"path": str(p), "bytes": len(b), "sha256": sha256_bytes(b)}


def verify_regular_pin(path, spec: dict, label: str) -> dict:
    p = pathlib.Path(path)
    st = os.lstat(p)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        raise PendingError(f"{label} missing/symlink/nonregular: {p}")
    b = p.read_bytes()
    if len(b) != spec["bytes"] or sha256_bytes(b) != spec["sha256"]:
        raise PendingError(f"{label} bytes/sha mismatch: {p}")
    if st.st_nlink != 1:
        raise PendingError(f"{label} nlink != 1: {p} nlink={st.st_nlink}")
    if "mode" in spec and mode_str(st.st_mode) != spec["mode"]:
        raise PendingError(f"{label} mode mismatch: {p} {mode_str(st.st_mode)} != {spec['mode']}")
    return {"path": str(p), "bytes": len(b), "sha256": sha256_bytes(b), "mode": mode_str(st.st_mode), "nlink": int(st.st_nlink)}


def walk_tree(root, skip_root_git: bool = True) -> dict:
    root = pathlib.Path(root)
    st_root = os.lstat(root)
    if stat.S_ISLNK(st_root.st_mode) or not stat.S_ISDIR(st_root.st_mode):
        raise PendingError(f"invalid inventory root: {root}")
    files, dirs, dir_modes, nodes, bad = {}, [], {}, {}, []
    total = 0
    nlink_not_1 = 0

    def rec(dp: pathlib.Path, pref: str) -> None:
        nonlocal total, nlink_not_1
        for entry in sorted(os.scandir(dp), key=lambda x: x.name):
            rel = entry.name if not pref else pref + "/" + entry.name
            if skip_root_git and not pref and entry.name == ".git":
                continue
            st = entry.stat(follow_symlinks=False)
            kind = ("dir" if stat.S_ISDIR(st.st_mode) else "file" if stat.S_ISREG(st.st_mode)
                    else "link" if stat.S_ISLNK(st.st_mode) else "other")
            mode = mode_str(st.st_mode)
            nodes[rel] = {
                "dev": int(st.st_dev), "ino": int(st.st_ino), "nlink": int(st.st_nlink),
                "mtime_ns": int(st.st_mtime_ns), "ctime_ns": int(st.st_ctime_ns),
                "mode": mode, "kind": kind,
            }
            if kind == "dir":
                dirs.append(rel)
                dir_modes[rel] = mode
                rec(pathlib.Path(entry.path), rel)
            elif kind == "file":
                b = pathlib.Path(entry.path).read_bytes()
                files[rel] = {"bytes": len(b), "sha256": sha256_bytes(b), "mode": mode, "nlink": int(st.st_nlink)}
                total += len(b)
                if int(st.st_nlink) != 1:
                    nlink_not_1 += 1
            else:
                bad.append(rel)

    rec(root, "")
    if bad:
        raise PendingError(f"nonregular entries in inventory {root}: {bad[:5]}")
    return {
        "files": files,
        "dirs": sorted(dirs),
        "dir_modes": dir_modes,
        "nodes": nodes,
        "bad": bad,
        "count": len(files),
        "dir_count": len(dirs),
        "total_bytes": total,
        "nlink_not_1": nlink_not_1,
        "inventory_sha256": jdigest(files),
        "content_digest": jdigest({"files": files, "dirs": sorted(dirs), "dir_modes": dir_modes}),
        "dirs_digest": jdigest(sorted(dirs)),
        "nodes_meta_digest": jdigest(nodes),
    }


def tree_summary(tree: dict) -> dict:
    return {
        "files": tree["count"],
        "dirs": tree["dir_count"],
        "bytes": tree["total_bytes"],
        "inventory_sha256": tree["inventory_sha256"],
        "content_digest": tree["content_digest"],
        "dirs_digest": tree["dirs_digest"],
        "nodes_meta_digest": tree["nodes_meta_digest"],
        "nlink_not_1": tree["nlink_not_1"],
    }


def summarize_root(root, skip_root_git: bool) -> dict:
    return tree_summary(walk_tree(root, skip_root_git))


def copy_snapshot(copy_root) -> dict:
    wt = summarize_root(copy_root, True)
    git = summarize_root(pathlib.Path(copy_root) / ".git", False)
    index_sha = sha256_file(pathlib.Path(copy_root) / ".git/index")
    return {"worktree": wt, "git": git, "index_sha256": index_sha}


def snapshot_summary(state: dict) -> dict:
    return {
        "worktree": {k: state["worktree"][k] for k in ("files", "dirs", "bytes", "inventory_sha256", "content_digest", "dirs_digest", "nodes_meta_digest")},
        "git": {k: state["git"][k] for k in ("files", "dirs", "bytes", "inventory_sha256", "content_digest", "dirs_digest", "nodes_meta_digest")},
        "index_sha256": state["index_sha256"],
    }


def all_root_summaries(paths: dict) -> dict:
    return {
        "source_worktree": summarize_root(paths["source"], True),
        "source_git": summarize_root(paths["source"] / ".git", False),
        "copy_worktree": summarize_root(paths["copy"], True),
        "copy_git": summarize_root(paths["copy"] / ".git", False),
        "bare": summarize_root(paths["bare"], True),
    }


def compare_inventory_to_pin(name: str, actual: dict, expected: dict) -> dict:
    keys = ("files", "dirs", "bytes", "inventory_sha256", "content_digest", "dirs_digest", "nodes_meta_digest")
    mismatches = {}
    for key in keys:
        if actual.get(key) != expected.get(key):
            mismatches[key] = {"actual": actual.get(key), "expected": expected.get(key)}
    if actual.get("nlink_not_1") != 0:
        mismatches["nlink_not_1"] = actual.get("nlink_not_1")
    if mismatches:
        raise PendingError(f"inventory pin mismatch {name}: {mismatches}")
    return {"matches_pin": True, "mismatches": {}}


def verify_helper_source(plan: dict, machine: dict) -> tuple[dict, dict]:
    helper_spec = plan["helper_source"]
    helper_path = WS / helper_spec["rel"]
    helper_bytes = read_file_regular(helper_path, "pinned helper source")
    if len(helper_bytes) != helper_spec["bytes"] or sha256_bytes(helper_bytes) != helper_spec["sha256"]:
        raise PendingError("helper source file pin mismatch")
    v5_pins = plan["v5_block_pins"]
    source_plan = machine["source_operation_plan"]
    weekly_plan = machine["weekly_02_plan"]
    advance_plan = machine["advance_v3_plan"]
    if source_plan.get("supervisor", {}).get("sha256") != helper_spec["sha256"]:
        raise PendingError("source-operation plan helper pin mismatch")
    if source_plan.get("supervisor", {}).get("v5_blocks") != v5_pins:
        raise PendingError("source-operation plan v5 block pins mismatch")
    if weekly_plan.get("supervisor", {}).get("v5_blocks") != v5_pins:
        raise PendingError("weekly-02 plan v5 block pins mismatch")
    if weekly_plan.get("supervisor", {}).get("old_supervisor_source", {}).get("sha256") != helper_spec["sha256"]:
        raise PendingError("weekly-02 plan old supervisor pin mismatch")
    if advance_plan.get("supervisor", {}).get("pure_helper_source", {}).get("sha256") != helper_spec["sha256"]:
        raise PendingError("advance-v3 plan pure helper source pin mismatch")
    if advance_plan.get("supervisor", {}).get("pure_helper_source", {}).get("bytes") != helper_spec["bytes"]:
        raise PendingError("advance-v3 plan pure helper source bytes mismatch")

    text = helper_bytes.decode("utf-8")
    tree = ast.parse(text, filename=str(helper_path))
    lines = text.splitlines()
    found = {}
    selected = []
    forbidden_present = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            if node.name in v5_pins:
                found[node.name] = sha256_bytes("\n".join(lines[node.lineno - 1:node.end_lineno]).encode("utf-8"))
                selected.append(node)
            if node.name in ("cmd_plan", "cmd_data_preflight", "cmd_smoke", "cmd_execute", "execute_plan", "verify_route_post", "verify_sp_data"):
                forbidden_present.append(node.name)
    if found != v5_pins or len(selected) != len(v5_pins):
        raise PendingError(f"v5 block pin mismatch: found={sorted(found)}")
    if forbidden_present:
        raise PendingError(f"forbidden old helper source present: {forbidden_present}")
    future = ast.ImportFrom(module="__future__", names=[ast.alias(name="annotations")], level=0)
    module = ast.Module(body=[future] + selected, type_ignores=[])
    ast.fix_missing_locations(module)
    namespace = {
        "__name__": "pinned_pending_v5_blocks",
        "dt": dt, "hashlib": hashlib, "json": json, "os": os, "pathlib": pathlib,
        "signal": signal, "stat": stat, "subprocess": subprocess, "sys": sys,
        "time": time, "traceback": traceback,
    }
    exec(compile(module, str(helper_path), "exec"), namespace)
    for name in FORBIDDEN_OLD_FUNCTIONS:
        if name in namespace:
            raise PendingError(f"forbidden old function loaded: {name}")
    run_supervised = namespace.get("run_supervised")
    if not callable(run_supervised):
        raise PendingError("run_supervised not loaded")
    sig = str(inspect.signature(run_supervised))
    expected_sig = "(argv, cwd, env, stdout_path, stderr_path, supervision_path, timeout_sec, grace_sec)"
    if sig != expected_sig:
        raise PendingError(f"run_supervised signature mismatch: {sig}")
    helper_info = {
        "source_rel": helper_spec["rel"],
        "source_bytes": len(helper_bytes),
        "source_sha256": sha256_bytes(helper_bytes),
        "v5_block_pins": v5_pins,
        "v5_blocks_verified": True,
        "loaded_helper_names": sorted(v5_pins),
        "old_runner_functions_loaded": False,
        "run_supervised_signature": sig,
        "source_operation_plan_sha256": machine["pin_file_hashes"]["source_operation_plan"],
        "weekly_02_plan_sha256": machine["pin_file_hashes"]["weekly_02_plan"],
        "advance_v3_plan_sha256": machine["pin_file_hashes"]["advance_v3_plan"],
    }
    return namespace, helper_info


def load_plan_and_machine_pins() -> tuple[dict, dict, dict, dict]:
    plan_bytes = read_file_regular(PLAN_PATH, "plan.json")
    plan = strict_json_object(plan_bytes, "plan.json")
    if plan.get("schema") != "rephase-1-preview-pending-readonly-plan-v1":
        raise PendingError("plan schema mismatch")
    if plan.get("operation") != "run-pending-preview-02" or plan.get("scope") != "SP_THEN_W34_READONLY_PENDING_PUBLICATION_PREVIEW_PREDICATES":
        raise PendingError("plan operation/scope mismatch")
    own_ref = plan["scripts"]["supervisor"]
    if own_ref["rel"] != str(SCRIPT.relative_to(WS)):
        raise PendingError("plan supervisor path mismatch")
    own_bytes = read_file_regular(SCRIPT, "supervisor")
    if len(own_bytes) != own_ref["bytes"] or sha256_bytes(own_bytes) != own_ref["sha256"]:
        raise PendingError("plan supervisor hash mismatch")
    child_ref = plan["scripts"]["child"]
    if child_ref["rel"] != str(CHILD_PATH.relative_to(WS)):
        raise PendingError("plan child path mismatch")
    child_bytes = read_file_regular(CHILD_PATH, "child")
    if len(child_bytes) != child_ref["bytes"] or sha256_bytes(child_bytes) != child_ref["sha256"]:
        raise PendingError("plan child hash mismatch")
    ast.parse(child_bytes.decode("utf-8"), filename=str(CHILD_PATH))
    compile(child_bytes, str(CHILD_PATH), "exec")
    if plan["constraints"] != {
        "nice_increment": 10, "rlimit_as_bytes": 4294967296, "timeout_sec": 1200,
        "term_grace_sec": 5, "child_umask": "0o002", "serial": True,
        "retry_allowed": False, "cleanup_allowed": False,
    }:
        raise PendingError("plan constraints mismatch")
    if plan["run_dir_rel"] != str((PENDING / "run-pending-preview-02").relative_to(WS)):
        raise PendingError("plan run_dir mismatch")

    machine = {"pin_file_hashes": {}}
    loaded = {}
    for key, spec in plan["machine_pin_files"].items():
        p = WS / spec["rel"]
        b = read_file_regular(p, f"machine pin file {key}")
        if len(b) != spec["bytes"] or sha256_bytes(b) != spec["sha256"]:
            raise PendingError(f"machine pin file mismatch {key}: {p}")
        obj = strict_json_object(b, f"machine pin file {key}")
        loaded[key] = obj
        machine["pin_file_hashes"][key] = sha256_bytes(b)
        machine[key] = obj

    push = loaded["push_v2"]
    setup = loaded["setup"]
    indep = loaded["independent_commit_machine"]
    if push.get("result") != "LOCAL_RETENTION_PUSH_COMPLETE" or push.get("verdict") != "LOCAL_RETENTION_PUSH_V2_PASS":
        raise PendingError("push-v2 result/verdict mismatch")
    if push.get("pin_sources", {}).get("setup_json", {}).get("sha256") != machine["pin_file_hashes"]["setup"]:
        raise PendingError("push-v2 setup pin mismatch")
    if push.get("pin_sources", {}).get("independent_commit_machine", {}).get("sha256") != machine["pin_file_hashes"]["independent_commit_machine"]:
        raise PendingError("push-v2 independent machine pin mismatch")
    if setup.get("verdict") != "PASS" or setup.get("status") != "SETUP_COMPLETE_RETURNED_BEFORE_GIT_OPERATIONS":
        raise PendingError("setup verdict/status mismatch")
    if indep.get("all_checks_pass") is not True or indep.get("checks_failed") != 0 or indep.get("verdict") != "INDEPENDENT_COMMIT_VERIFICATION_PASS_NO_FAST_FORWARD_BLOCKER":
        raise PendingError("independent commit machine verdict mismatch")
    expected_commit = plan["expected_commit_sha"]
    expected_tree = plan["expected_tree_oid"]
    if indep.get("commit", {}).get("oid") != expected_commit:
        raise PendingError("independent commit oid mismatch")
    if indep.get("commit", {}).get("tree") != expected_tree:
        raise PendingError("independent commit tree mismatch")
    if indep.get("new_tree", {}).get("root_oid") != expected_tree:
        raise PendingError("independent new_tree root mismatch")
    if push.get("commit", {}).get("tree") != expected_tree:
        raise PendingError("push-v2 tree mismatch")
    if push.get("scope", {}).get("new_candidate_work") != plan["candidate_work"]:
        raise PendingError("push-v2 candidate path mismatch")
    if setup.get("actual_paths", {}).get("new_candidate_work") != plan["candidate_work"]:
        raise PendingError("setup candidate path mismatch")
    if setup.get("actual_paths", {}).get("source_candidate_work") != plan["original_source"]:
        raise PendingError("setup source path mismatch")
    if setup.get("actual_paths", {}).get("bare_review_origin_git") != plan["bare_origin"]:
        raise PendingError("setup bare path mismatch")
    if push.get("commit", {}).get("parent") != plan["expected_parent_sha"]:
        raise PendingError("push-v2 parent mismatch")
    chain = indep.get("ancestry_chain_available") or []
    if not chain or chain[0].get("sha") != expected_commit or chain[1].get("sha") != plan["expected_parent_sha"]:
        raise PendingError("ancestry chain head mismatch")

    route_pins = {}
    for route in plan["routes"]:
        short = route["short"]
        issue_id = route["issue_id"]
        mroute = indep.get("routes", {}).get(short)
        if not isinstance(mroute, dict):
            raise PendingError(f"independent route missing: {short}")
        key_prefix = short
        state_pin = push["post"]["key_files"][f"{key_prefix}_state"]["copy"]
        cand_pin = push["post"]["key_files"][f"{key_prefix}_candidate"]["copy"]
        pdf_pin = push["post"]["key_files"][f"{key_prefix}_pdf"]["copy"]
        state_rel = route["state_rel"]
        profile_rel = route["profile_rel"]
        cand_rel = f"sources/{issue_id}/publication/v2/publication-candidate-v2.json"
        pdf_rel = push["post"]["key_files"][f"{key_prefix}_pdf"]["rel"]
        if mroute["pdf"]["sha256"] != pdf_pin["sha256"] or mroute["pdf"]["bytes"] != pdf_pin["bytes"]:
            raise PendingError(f"machine route PDF pin mismatch: {short}")
        gate_pin = push["post"]["gate_files"][f"sources/{issue_id}/gates/review-index.json"]
        review_record_pin = push["post"]["gate_files"][f"sources/{issue_id}/gates/reviews/architecture-r1.json"]
        approval_pin = push["post"]["gate_files"][f"sources/{issue_id}/gates/architecture-approval.json"]
        route_pins[short] = {
            "step_key": route["step_key"],
            "short": short,
            "issue_id": issue_id,
            "state_rel": state_rel,
            "profile_rel": profile_rel,
            "work_branch": route["work_branch"],
            "candidate_rel": cand_rel,
            "pdf_rel": pdf_rel,
            "state_pin": state_pin,
            "candidate_pin": cand_pin,
            "pdf_pin": pdf_pin,
            "review_index_pin": gate_pin,
            "review_record_pin": review_record_pin,
            "approval_pin": approval_pin,
            "machine_route": mroute,
            "push_state": push["post"]["states"][short],
            "push_gate_files": {k: v for k, v in push["post"]["gate_files"].items() if k.startswith(f"sources/{issue_id}/gates/")},
            "gate_listing_expected": sorted(indep["routes"][short]["gate"]["gates_paths"]),
        }
        if route_pins[short]["gate_listing_expected"] != sorted(push["pre"]["gate_listing"][short]):
            raise PendingError(f"gate listing expected mismatch: {short}")
    paths = {
        "copy": (WS / plan["candidate_work"]).resolve(),
        "source": (WS / plan["original_source"]).resolve(),
        "bare": (WS / plan["bare_origin"]).resolve(),
    }
    if str(paths["copy"]) != str(WS / plan["candidate_work"]):
        raise PendingError("candidate path resolution mismatch")
    pins = {
        "plan": plan,
        "plan_path": str(PLAN_PATH),
        "plan_bytes": len(plan_bytes),
        "plan_sha256": sha256_bytes(plan_bytes),
        "child_sha256": sha256_bytes(child_bytes),
        "child_bytes": len(child_bytes),
        "supervisor_sha256": sha256_bytes(own_bytes),
        "supervisor_bytes": len(own_bytes),
        "push": push,
        "setup": setup,
        "indep": indep,
        "machine_pin_file_hashes": machine["pin_file_hashes"],
        "expected_commit": expected_commit,
        "expected_tree": expected_tree,
        "expected_parent": plan["expected_parent_sha"],
        "route_pins": route_pins,
        "routes": plan["routes"],
        "paths": paths,
        "module_pin": plan["retained_module_pin"],
        "expected_signatures": plan["expected_signatures"],
    }
    return plan, pins, loaded, machine


def apply_constraints() -> dict:
    try:
        before = os.nice(0)
        os.nice(LOW_PRIORITY_NICE)
        resource.setrlimit(resource.RLIMIT_AS, (RLIMIT_AS_BYTES, RLIMIT_AS_BYTES))
        after = os.nice(0)
        soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    except BaseException as exc:
        raise PendingError(f"nice/RLIMIT_AS setup failed: {exc}") from exc
    if soft != RLIMIT_AS_BYTES or hard != RLIMIT_AS_BYTES or after < before + LOW_PRIORITY_NICE:
        raise PendingError(f"nice/RLIMIT_AS verification failed nice={before}->{after} rlimit={(soft, hard)}")
    return {
        "nice_before": before,
        "nice_after": after,
        "requested_nice_increment": LOW_PRIORITY_NICE,
        "rlimit_as_soft_bytes": soft,
        "rlimit_as_hard_bytes": hard,
        "child_inherits_nice_and_rlimit_as": True,
        "serial": True,
        "no_concurrent_heavy_work": True,
    }


def verify_commit_object(pins: dict) -> dict:
    copy = pins["paths"]["copy"]
    oid = pins["expected_commit"]
    obj_path = copy / ".git" / "objects" / oid[:2] / oid[2:]
    raw = zlib.decompress(read_file_regular(obj_path, "retained commit loose object"))
    sha1 = hashlib.sha1(raw).hexdigest()
    if sha1 != oid:
        raise PendingError(f"retained commit object sha1 mismatch: {sha1} != {oid}")
    try:
        header, body = raw.split(b"\0", 1)
        kind, size = header.decode("ascii").split()
    except Exception as exc:
        raise PendingError(f"retained commit object header invalid: {exc}") from exc
    if kind != "commit" or int(size) != len(body):
        raise PendingError("retained commit object type/size invalid")
    push_commit = pins["push"]["commit"]
    if len(body) != push_commit["raw_bytes"] or sha256_bytes(body) != push_commit["raw_sha256"]:
        raise PendingError("retained commit body bytes/sha mismatch with push-v2 pin")
    lines = body.decode("utf-8").splitlines()
    tree_line = next((l for l in lines if l.startswith("tree ")), None)
    parent_line = next((l for l in lines if l.startswith("parent ")), None)
    if tree_line != f"tree {pins['expected_tree']}":
        raise PendingError("retained commit tree line mismatch")
    if parent_line != f"parent {pins['expected_parent']}":
        raise PendingError("retained commit parent line mismatch")
    msg = body.decode("utf-8").split("\n\n", 1)[1]
    indep_commit = pins["indep"]["commit"]
    if msg != pins["push"]["commit"]["message"]:
        raise PendingError("retained commit message differs from push-v2 message pin")
    if sha256_bytes(msg.encode("utf-8")) != indep_commit["message_sha256"]:
        raise PendingError("retained commit message sha mismatch")
    tree_path = copy / ".git" / "objects" / pins["expected_tree"][:2] / pins["expected_tree"][2:]
    tree_raw = zlib.decompress(read_file_regular(tree_path, "retained tree loose object"))
    if hashlib.sha1(tree_raw).hexdigest() != pins["expected_tree"]:
        raise PendingError("retained tree object sha1 mismatch")
    tree_header, tree_body = tree_raw.split(b"\0", 1)
    tkind, tsize = tree_header.decode("ascii").split()
    if tkind != "tree" or int(tsize) != len(tree_body):
        raise PendingError("retained tree object type/size invalid")
    return {
        "commit_oid": oid,
        "commit_object_path": str(obj_path.relative_to(copy)),
        "commit_raw_bytes": len(raw),
        "commit_body_bytes": len(body),
        "commit_body_sha256": sha256_bytes(body),
        "commit_sha1": sha1,
        "tree_oid": pins["expected_tree"],
        "tree_object_path": str(tree_path.relative_to(copy)),
        "tree_raw_bytes": len(tree_raw),
        "tree_body_sha256": sha256_bytes(tree_body),
        "tree_sha1": hashlib.sha1(tree_raw).hexdigest(),
        "parent_oid": pins["expected_parent"],
        "message_sha256": indep_commit["message_sha256"],
    }


def verify_refs_and_heads(pins: dict) -> dict:
    copy = pins["paths"]["copy"]
    source = pins["paths"]["source"]
    bare = pins["paths"]["bare"]
    push = pins["push"]
    expected_copy = push["final_refs"]["copy"]
    expected_bare = push["final_refs"]["bare"]
    copy_refs_root = copy / ".git" / "refs"
    bare_refs_root = bare / "refs"
    for name, root, expected in (("copy", copy_refs_root, expected_copy), ("bare", bare_refs_root, expected_bare)):
        if (root.parent / "packed-refs").exists():
            raise PendingError(f"{name} packed-refs unexpectedly present")
        actual_files = sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())
        expected_files = sorted(rel[len("refs/"):] for rel in expected)
        if actual_files != expected_files:
            raise PendingError(f"{name} ref file set mismatch: {actual_files} != {expected_files}")
        for ref, sha in expected.items():
            rel = ref[len("refs/"):]
            p = root / rel
            b = read_file_regular(p, f"{name} ref {ref}")
            if b.decode("utf-8").strip() != sha:
                raise PendingError(f"{name} ref value mismatch {ref}")
    head_b = read_file_regular(copy / ".git/HEAD", "copy HEAD")
    if head_b != (pins["expected_commit"] + "\n").encode("ascii"):
        raise PendingError(f"copy HEAD raw bytes mismatch: {head_b!r}")
    source_head_b = read_file_regular(source / ".git/HEAD", "source HEAD")
    if source_head_b.decode("ascii").strip() != pins["expected_parent"]:
        raise PendingError(f"original source HEAD unexpected: {source_head_b!r}")
    bare_head_b = read_file_regular(bare / "HEAD", "bare HEAD")
    expected_bare_head = pins["indep"]["refs"]["bare_head"]["raw"].encode("utf-8")
    if bare_head_b != expected_bare_head:
        raise PendingError(f"bare HEAD symbolic mismatch: {bare_head_b!r}")
    return {
        "copy_refs": expected_copy,
        "bare_refs": expected_bare,
        "copy_head_raw": head_b.decode("ascii"),
        "source_head_raw": source_head_b.decode("ascii"),
        "bare_head_raw": bare_head_b.decode("ascii"),
        "packed_refs_absent": True,
        "direct_ref_files_match_machine_pins": True,
    }


def verify_pending_surface(pins: dict) -> dict:
    copy = pins["paths"]["copy"]
    route_facts = {}
    for route in pins["routes"]:
        short = route["short"]
        rp = pins["route_pins"][short]
        issue_id = rp["issue_id"]
        source_root = copy / f"sources/{issue_id}"
        state_path = copy / rp["state_rel"]
        profile_path = copy / rp["profile_rel"]
        state_meta = verify_regular_pin(state_path, rp["state_pin"], f"{short} State")
        state_bytes = read_file_regular(state_path, f"{short} State")
        if len(state_bytes) != rp["state_pin"]["bytes"] or sha256_bytes(state_bytes) != rp["state_pin"]["sha256"]:
            raise PendingError(f"{short} State pin mismatch")
        state = strict_json_object(state_bytes, f"{short} State")
        expected_state = rp["push_state"]
        if state.get("issue_id") != issue_id:
            raise PendingError(f"{short} State issue_id mismatch")
        for key in ("lifecycle_state", "next_action", "terminal_reason"):
            if state.get(key) != expected_state.get(key):
                raise PendingError(f"{short} State {key} mismatch")
        if state.get("human_gates") != expected_state.get("human_gates"):
            raise PendingError(f"{short} State human_gates mismatch")
        provenance = state.get("human_gate_provenance")
        if not isinstance(provenance, dict) or provenance.get("publication_preview") is not None:
            raise PendingError(f"{short} State publication preview provenance active")
        if provenance.get("architecture_review") != {
            "path": f"sources/{issue_id}/gates/architecture-approval.json",
            "sha256": rp["approval_pin"]["sha256"],
        }:
            raise PendingError(f"{short} State architecture provenance mismatch")
        profile_bytes = read_file_regular(profile_path, f"{short} Profile")
        if state.get("profile") != {"path": rp["profile_rel"], "sha256": sha256_bytes(profile_bytes)}:
            raise PendingError(f"{short} State profile authority mismatch")
        profile = strict_json_object(profile_bytes, f"{short} Profile")
        if profile.get("issue_id") != issue_id or profile.get("paths", {}).get("work_branch") != rp["work_branch"]:
            raise PendingError(f"{short} Profile identity/work_branch mismatch")
        if profile.get("paths", {}).get("source_root") != f"sources/{issue_id}":
            raise PendingError(f"{short} Profile source_root mismatch")
        cand_path = copy / rp["candidate_rel"]
        cand_meta = verify_regular_pin(cand_path, rp["candidate_pin"], f"{short} Candidate")
        cand_bytes = read_file_regular(cand_path, f"{short} Candidate")
        if len(cand_bytes) != rp["candidate_pin"]["bytes"] or sha256_bytes(cand_bytes) != rp["candidate_pin"]["sha256"]:
            raise PendingError(f"{short} Candidate pin mismatch")
        cand = strict_json_object(cand_bytes, f"{short} Candidate")
        if cand.get("issue_id") != issue_id or cand.get("status") != "READY_FOR_PUBLICATION_PREVIEW":
            raise PendingError(f"{short} Candidate identity/status mismatch")
        if cand.get("pdf", {}).get("path") != rp["pdf_rel"] or cand.get("pdf", {}).get("sha256") != rp["pdf_pin"]["sha256"] or cand.get("pdf", {}).get("byte_count") != rp["pdf_pin"]["bytes"]:
            raise PendingError(f"{short} Candidate PDF authority mismatch")
        pdf_path = copy / rp["pdf_rel"]
        pdf_meta = verify_regular_pin(pdf_path, rp["pdf_pin"], f"{short} PDF")
        if pdf_meta["sha256"] != rp["machine_route"]["pdf"]["sha256"]:
            raise PendingError(f"{short} PDF machine route pin mismatch")
        gate_files = {}
        gate_dir = source_root / "gates"
        actual_gate_paths = sorted(str(p.relative_to(copy)) for p in gate_dir.rglob("*") if p.is_file())
        if actual_gate_paths != rp["gate_listing_expected"]:
            raise PendingError(f"{short} gate listing mismatch: {actual_gate_paths}")
        for rel, spec in sorted(rp["push_gate_files"].items()):
            meta = verify_regular_pin(copy / rel, spec, f"{short} gate {rel}")
            gate_files[rel] = meta
        approval_path = source_root / "gates/publication-preview-approval.json"
        review_r1_path = source_root / "gates/reviews/publication-r1.json"
        if os.path.lexists(approval_path):
            raise PendingError(f"{short} publication-preview approval present")
        if os.path.lexists(review_r1_path):
            raise PendingError(f"{short} publication-preview r1 record present")
        review_dir_entries = sorted(os.listdir(source_root / "gates/reviews"))
        approvals_entries = sorted(os.listdir(source_root / "gates/reviews/approvals"))
        if review_dir_entries != ["approvals", "architecture-r1.json"] or approvals_entries != ["architecture-r1.json"]:
            raise PendingError(f"{short} gate review dir entries unexpected: {review_dir_entries}/{approvals_entries}")
        route_facts[short] = {
            "issue_id": issue_id,
            "state_sha256": sha256_bytes(state_bytes),
            "state": {
                "lifecycle_state": state.get("lifecycle_state"),
                "next_action": state.get("next_action"),
                "human_gates": state.get("human_gates"),
                "human_gate_provenance_publication_preview": provenance.get("publication_preview"),
                "terminal_reason": state.get("terminal_reason"),
            },
            "profile_sha256": sha256_bytes(profile_bytes),
            "work_branch": profile["paths"]["work_branch"],
            "candidate_sha256": sha256_bytes(cand_bytes),
            "pdf": pdf_meta,
            "gate_files": gate_files,
            "gate_listing": actual_gate_paths,
            "publication_preview_approval_absent_lexists": True,
            "publication_preview_r1_review_record_absent_lexists": True,
            "review_dir_entries": review_dir_entries,
            "approvals_entries": approvals_entries,
        }
    return route_facts


def verify_direct_roots(pins: dict) -> dict:
    roots = all_root_summaries(pins["paths"])
    push_post = pins["push"]["post"]["inventories"]
    for root_name in ("source_worktree", "source_git", "copy_worktree", "copy_git", "bare"):
        compare_inventory_to_pin(root_name, roots[root_name], push_post[root_name])
    index_sha = sha256_file(pins["paths"]["copy"] / ".git/index")
    if index_sha != pins["push"]["post"]["index"]["sha256"]:
        raise PendingError("copy index SHA mismatch with push-v2 post pin")
    if roots["copy_worktree"]["inventory_sha256"] != roots["source_worktree"]["inventory_sha256"]:
        raise PendingError("copy worktree inventory != source worktree inventory")
    refs = verify_refs_and_heads(pins)
    commit_obj = verify_commit_object(pins)
    surface = verify_pending_surface(pins)
    return {
        "roots": roots,
        "copy_index_sha256": index_sha,
        "refs": refs,
        "commit_object": commit_obj,
        "pending_surface": surface,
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
    for key in FORBIDDEN_ENV:
        if key in env:
            raise PendingError(f"forbidden env override generated: {key}")
    return env


def validate_env_for_child(env: dict, scratch: pathlib.Path) -> dict:
    checks = {
        "no_forbidden_git_overrides": all(k not in env for k in FORBIDDEN_ENV),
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
        raise PendingError(f"child env policy failed: {checks}")
    return checks


def child_command(pins: dict, route: dict) -> list[str]:
    return [
        "python3", "-B", str(CHILD_PATH),
        "--repo-root", str(pins["paths"]["copy"]),
        "--route", route["issue_id"],
        "--expected-commit-sha", pins["expected_commit"],
    ]


def execute_step(pins: dict, route: dict, prev_snapshot: dict, run_dir: pathlib.Path, scratch: pathlib.Path, env: dict, step_ctx: dict) -> tuple[dict, dict, dict]:
    short = route["short"]
    issue_id = route["issue_id"]
    rp = pins["route_pins"][short]
    prefix = short
    files = {
        "data": run_dir / f"{prefix}-DATA.json",
        "marker": run_dir / f"raw-marker-{prefix}-pending-preview.json",
        "real": run_dir / f"{prefix}-REAL.json",
        "stdout": run_dir / f"{prefix}-pending.stdout.log",
        "stderr": run_dir / f"{prefix}-pending.stderr.log",
        "supervision": run_dir / f"{prefix}-pending-supervision.json",
        "post": run_dir / f"{prefix}-post.json",
    }
    for key, p in files.items():
        if os.path.lexists(p):
            raise PendingError(f"raw path unexpectedly exists at {key}: {p}")
    argv = child_command(pins, route)
    expected_argv = [
        "python3", "-B", str(CHILD_PATH),
        "--repo-root", str(pins["paths"]["copy"]),
        "--route", issue_id,
        "--expected-commit-sha", pins["expected_commit"],
    ]
    if argv != expected_argv:
        raise PendingError(f"child argv mismatch: {argv} != {expected_argv}")
    if pathlib.Path(argv[4]).resolve() != pins["paths"]["copy"]:
        raise PendingError("child cwd argument mismatch")
    if argv[6] != issue_id or argv[8] != pins["expected_commit"]:
        raise PendingError("child route/commit argv mismatch")
    env_checks = validate_env_for_child(env, scratch)
    child_pin = verify_regular_pin(CHILD_PATH, {"bytes": pins["child_bytes"], "sha256": pins["child_sha256"]}, "child script")

    cur = copy_snapshot(pins["paths"]["copy"])
    if snapshot_summary(cur) != snapshot_summary(prev_snapshot):
        raise PendingError(f"copy state changed before DATA for {short}")

    data_rec = {
        "schema": "rephase-1-preview-pending-data-v1",
        "status": "DATA_PASS",
        "step_key": rp["step_key"],
        "route": issue_id,
        "issue_id": issue_id,
        "utc": utc(),
        "operation": "run-pending-preview-02",
        "plan_sha256": pins["plan_sha256"],
        "supervisor_sha256": pins["supervisor_sha256"],
        "child_sha256": pins["child_sha256"],
        "previous_post_hashes": snapshot_summary(prev_snapshot),
        "current_state_hashes": snapshot_summary(cur),
        "equals_exact_previous_post": True,
        "copy_index_sha256": cur["index_sha256"],
        "command_pinned": True,
        "command_argv": argv,
        "command_cwd": str(pins["paths"]["copy"]),
        "child_script": child_pin,
        "env_checks": env_checks,
        "env": env,
        "timeout_sec": PER_CHILD_TIMEOUT_SEC,
        "term_grace_sec": TERM_GRACE_SEC,
        "child_umask": oct(CHILD_UMASK),
        "route_pins_checked": {
            "state_sha256": rp["state_pin"]["sha256"],
            "candidate_sha256": rp["candidate_pin"]["sha256"],
            "pdf_sha256": rp["pdf_pin"]["sha256"],
            "review_index_sha256": rp["review_index_pin"]["sha256"],
            "work_branch": rp["work_branch"],
        },
    }
    data_ref = write_json_x(files["data"], data_rec)
    marker_payload = {
        "schema": "rephase-1-preview-pending-marker-v1",
        "step_key": rp["step_key"],
        "kind": "readonly_pending_preview_predicates",
        "operation": "run-pending-preview-02",
        "route": issue_id,
        "issue_id": issue_id,
        "created_utc": utc(),
        "plan_sha256": pins["plan_sha256"],
        "supervisor_sha256": pins["supervisor_sha256"],
        "child_sha256": pins["child_sha256"],
        "expected_commit_sha": pins["expected_commit"],
        "argv_prefix": argv[:3],
        "argv": argv,
        "cwd": str(pins["paths"]["copy"]),
        "timeout_sec": PER_CHILD_TIMEOUT_SEC,
        "term_grace_sec": TERM_GRACE_SEC,
        "child_umask": oct(CHILD_UMASK),
        "previous_post_hashes": snapshot_summary(prev_snapshot),
        "data": {"path": str(files["data"]), "bytes": data_ref["bytes"], "sha256": data_ref["sha256"]},
        "exclusive": True,
    }
    marker_ref = write_json_x(files["marker"], marker_payload)
    cur2 = copy_snapshot(pins["paths"]["copy"])
    if snapshot_summary(cur2) != snapshot_summary(prev_snapshot):
        raise PendingError(f"copy state changed before REAL for {short}")
    if not files["marker"].is_file() or files["marker"].is_symlink():
        raise PendingError("marker missing or symlink at REAL")
    marker_bytes = files["marker"].read_bytes()
    if len(marker_bytes) != marker_ref["bytes"] or sha256_bytes(marker_bytes) != marker_ref["sha256"]:
        raise PendingError("marker bytes changed before REAL")
    real_rec = {
        "schema": "rephase-1-preview-pending-real-v1",
        "status": "REAL_PREFLIGHT_PASS",
        "step_key": rp["step_key"],
        "route": issue_id,
        "issue_id": issue_id,
        "utc": utc(),
        "operation": "run-pending-preview-02",
        "plan_sha256": pins["plan_sha256"],
        "supervisor_sha256": pins["supervisor_sha256"],
        "child_sha256": pins["child_sha256"],
        "marker": {"path": str(files["marker"]), "bytes": marker_ref["bytes"], "sha256": marker_ref["sha256"]},
        "previous_post_hashes": snapshot_summary(prev_snapshot),
        "current_state_hashes": snapshot_summary(cur2),
        "equals_exact_previous_post": True,
        "env_checks": env_checks,
        "env": env,
        "command_argv": argv,
        "command_cwd": str(pins["paths"]["copy"]),
        "timeout_sec": PER_CHILD_TIMEOUT_SEC,
        "term_grace_sec": TERM_GRACE_SEC,
        "child_umask": oct(CHILD_UMASK),
    }
    real_ref = write_json_x(files["real"], real_rec)

    supervision = step_ctx["RUN"]["run_supervised"](
        argv, str(pins["paths"]["copy"]), env,
        str(files["stdout"]), str(files["stderr"]), str(files["supervision"]),
        PER_CHILD_TIMEOUT_SEC, TERM_GRACE_SEC,
    )
    if not isinstance(supervision, dict):
        raise PendingError("run_supervised did not return a record")
    sup_file_raw = read_file_regular(files["supervision"], "supervision record")
    sup_file = strict_json_object(sup_file_raw, "supervision record")
    if sup_file != supervision:
        raise PendingError("supervision file differs from returned record")
    if supervision.get("timeout_sec") != PER_CHILD_TIMEOUT_SEC or supervision.get("term_grace_sec") != TERM_GRACE_SEC:
        raise PendingError("supervision timeout/grace mismatch")
    if supervision.get("timed_out") is not False or supervision.get("term_sent") is not False or supervision.get("kill_sent") is not False:
        raise PendingError(f"child timed out or signalled: {supervision}")
    if supervision.get("exception") is not None:
        raise PendingError(f"child supervision exception: {supervision.get('exception')}")
    if supervision.get("returncode") != 0 or supervision.get("leader_reaped") is not True:
        raise PendingError(f"child failed rc={supervision.get('returncode')}")
    if supervision.get("group_cleanup_failed") is not False or supervision.get("group_gone_after_reap") is not True:
        raise PendingError("child process group cleanup/reap not clean")
    if supervision.get("residual_members_at_normal_exit"):
        raise PendingError("child residual group members observed")
    if supervision.get("stderr_bytes") != 0 or files["stderr"].stat().st_size != 0:
        raise PendingError(f"child stderr nonempty: {supervision.get('stderr_bytes')}")
    stdout_bytes = files["stdout"].read_bytes()
    if supervision.get("stdout_bytes") != len(stdout_bytes) or supervision.get("stdout_sha256") != sha256_bytes(stdout_bytes):
        raise PendingError("child stdout hash/size mismatch with supervision record")
    if supervision.get("stderr_sha256") != sha256_bytes(b""):
        raise PendingError("child stderr hash mismatch")
    stdout_obj = strict_json_object(stdout_bytes, f"{short} child stdout")

    if stdout_obj.get("schema") != "rephase-1-preview-pending-readonly-child-v1":
        raise PendingError("child output schema mismatch")
    if stdout_obj.get("status") != "PASS" or stdout_obj.get("route") != issue_id:
        raise PendingError("child output status/route mismatch")
    if stdout_obj.get("repo_root") != str(pins["paths"]["copy"]) or stdout_obj.get("cwd") != str(pins["paths"]["copy"]):
        raise PendingError("child output repo/cwd mismatch")
    expected_module = str((pins["paths"]["copy"] / "scripts/survey_human_gate_v2.py").resolve())
    if stdout_obj.get("module_path") != expected_module:
        raise PendingError("child loaded module path mismatch")
    if stdout_obj.get("module_sha256") != pins["module_pin"]["sha256"]:
        raise PendingError("child loaded module sha mismatch")
    actual_module_sha = sha256_file(expected_module)
    if actual_module_sha != pins["module_pin"]["sha256"]:
        raise PendingError("retained module actual sha mismatch")
    if sha256_bytes(read_file_regular(expected_module, "retained human gate module")) != pins["module_pin"]["sha256"]:
        raise PendingError("retained module bytes mismatch")
    if len(read_file_regular(expected_module, "retained human gate module")) != pins["module_pin"]["bytes"]:
        raise PendingError("retained module bytes length mismatch")
    if stdout_obj.get("signatures") != pins["expected_signatures"]:
        raise PendingError("child reported signatures mismatch")
    if stdout_obj.get("call_order") != list(PREDICATE_NAMES):
        raise PendingError(f"child predicate call_order mismatch: {stdout_obj.get('call_order')}")
    if stdout_obj.get("state_unchanged_after_predicates") is not True:
        raise PendingError("child did not confirm State unchanged after predicates")

    checks = stdout_obj.get("checks", {})
    sc = checks.get("state_context", {})
    expected_state = rp["push_state"]
    if sc.get("issue_id") != issue_id or sc.get("lifecycle_state") != expected_state["lifecycle_state"] \
            or sc.get("next_action") != expected_state["next_action"] \
            or sc.get("terminal_reason") != expected_state["terminal_reason"] \
            or sc.get("human_gates") != expected_state["human_gates"] \
            or sc.get("human_gate_provenance_publication_preview") is not None:
        raise PendingError("child state_context pin mismatch")
    if sc.get("state_path") != rp["state_rel"] or sc.get("state_sha256") != rp["state_pin"]["sha256"]:
        raise PendingError("child state path/sha mismatch")
    if sc.get("profile_path") != rp["profile_rel"] or sc.get("profile_sha256") != pins["verify_surface"]["pending_surface"][short]["profile_sha256"]:
        raise PendingError("child profile path/sha mismatch")
    if sc.get("source_root") != f"sources/{issue_id}" or sc.get("work_branch") != rp["work_branch"]:
        raise PendingError("child source_root/work_branch mismatch")
    if checks.get("dm022_require_ready") != "PASS":
        raise PendingError("child dm022_require_ready not PASS")
    if checks.get("validate_gate_pending") != {"gate": "PUBLICATION_PREVIEW", "result": "PASS"}:
        raise PendingError("child validate_gate_pending result mismatch")
    if checks.get("current_pending_gate") != "PUBLICATION_PREVIEW":
        raise PendingError("child current_pending_gate mismatch")
    cri = checks.get("load_review_index", {})
    expected_index_path = f"sources/{issue_id}/gates/review-index.json"
    expected_review_rows = [{
        "gate": "ARCHITECTURE_REVIEW",
        "revision": 1,
        "decision": "APPROVED",
        "record_path": f"sources/{issue_id}/gates/reviews/architecture-r1.json",
        "record_sha256": rp["review_record_pin"]["sha256"],
    }]
    if cri.get("path") != expected_index_path or cri.get("sha256") != rp["review_index_pin"]["sha256"] \
            or cri.get("reviews") != expected_review_rows:
        raise PendingError(f"child review index mismatch: {cri}")
    if checks.get("next_revision") != 1:
        raise PendingError("child next_revision not 1")
    if checks.get("authority") != {"path": rp["state_rel"], "sha256": rp["state_pin"]["sha256"]}:
        raise PendingError("child authority mismatch")
    expected_artifacts = [
        {"name": "publication-candidate", "path": rp["candidate_rel"], "sha256": rp["candidate_pin"]["sha256"]},
        {"name": "publication-pdf", "path": rp["pdf_rel"], "sha256": rp["pdf_pin"]["sha256"]},
    ]
    if checks.get("reviewed_artifacts") != expected_artifacts:
        raise PendingError(f"child reviewed_artifacts mismatch: {checks.get('reviewed_artifacts')}")
    if checks.get("require_expected_branch_head") != {
        "work_branch": rp["work_branch"], "expected_branch_head": pins["expected_commit"], "result": "PASS"
    }:
        raise PendingError("child require_expected_branch_head mismatch")
    if checks.get("review_commit") != {
        "commit_sha": pins["expected_commit"],
        "expected_commit_sha": pins["expected_commit"],
        "matches_expected": True,
        "reviewed_state": {"path": rp["state_rel"], "sha256": rp["state_pin"]["sha256"]},
        "reviewed_artifact_count": 2,
    }:
        raise PendingError(f"child review_commit mismatch: {checks.get('review_commit')}")
    pending_status = stdout_obj.get("pending_status", {})
    if pending_status.get("lifecycle_state") != expected_state["lifecycle_state"] \
            or pending_status.get("next_action") != expected_state["next_action"] \
            or pending_status.get("human_gates") != expected_state["human_gates"] \
            or pending_status.get("terminal_reason") != expected_state["terminal_reason"] \
            or pending_status.get("publication_preview_approval_absent_lexists") is not True \
            or pending_status.get("publication_preview_r1_review_record_absent_lexists") is not True:
        raise PendingError("child pending_status mismatch")
    if not isinstance(stdout_obj.get("elapsed_sec"), (int, float)) or stdout_obj["elapsed_sec"] < 0:
        raise PendingError("child elapsed_sec invalid")

    post_snapshot = copy_snapshot(pins["paths"]["copy"])
    if snapshot_summary(post_snapshot) != snapshot_summary(prev_snapshot):
        raise PendingError(f"copy worktree/DB changed during read-only step {short}")
    surface_after = verify_pending_surface(pins)
    if surface_after != pins["verify_surface"]["pending_surface"]:
        raise PendingError(f"pending surface changed during step {short}")
    if post_snapshot["index_sha256"] != prev_snapshot["index_sha256"]:
        raise PendingError("copy index changed during read-only step")

    post_rec = {
        "schema": "rephase-1-preview-pending-post-v1",
        "status": "POST_PASS",
        "step_key": rp["step_key"],
        "route": issue_id,
        "issue_id": issue_id,
        "utc": utc(),
        "operation": "run-pending-preview-02",
        "plan_sha256": pins["plan_sha256"],
        "supervisor_sha256": pins["supervisor_sha256"],
        "child_sha256": pins["child_sha256"],
        "data": {"path": str(files["data"]), "bytes": data_ref["bytes"], "sha256": data_ref["sha256"]},
        "marker": {"path": str(files["marker"]), "bytes": marker_ref["bytes"], "sha256": marker_ref["sha256"]},
        "real": {"path": str(files["real"]), "bytes": real_ref["bytes"], "sha256": real_ref["sha256"]},
        "stdout": {"path": str(files["stdout"]), "bytes": len(stdout_bytes), "sha256": sha256_bytes(stdout_bytes)},
        "stderr": {"path": str(files["stderr"]), "bytes": 0, "sha256": sha256_bytes(b"")},
        "supervision": {"path": str(files["supervision"]), "bytes": len(sup_file_raw), "sha256": sha256_bytes(sup_file_raw)},
        "child_supervision": supervision,
        "child_stdout_json": stdout_obj,
        "pre_state_hashes": snapshot_summary(prev_snapshot),
        "post_state_hashes": snapshot_summary(post_snapshot),
        "copy_worktree_git_index_unchanged": True,
        "pending_surface_unchanged": True,
        "pending_status": {
            "lifecycle_state": expected_state["lifecycle_state"],
            "human_gates": expected_state["human_gates"],
            "publication_preview_approval_absent_lexists": True,
            "publication_preview_r1_review_record_absent_lexists": True,
            "terminal_reason": expected_state["terminal_reason"],
        },
        "elapsed_sec": stdout_obj["elapsed_sec"],
    }
    post_ref = write_json_x(files["post"], post_rec)
    step_summary = {
        "status": "PASS",
        "step_key": rp["step_key"],
        "route": issue_id,
        "files": {
            "data": {"path": str(files["data"]), "bytes": data_ref["bytes"], "sha256": data_ref["sha256"]},
            "marker": {"path": str(files["marker"]), "bytes": marker_ref["bytes"], "sha256": marker_ref["sha256"]},
            "real": {"path": str(files["real"]), "bytes": real_ref["bytes"], "sha256": real_ref["sha256"]},
            "stdout": {"path": str(files["stdout"]), "bytes": len(stdout_bytes), "sha256": sha256_bytes(stdout_bytes)},
            "stderr": {"path": str(files["stderr"]), "bytes": 0, "sha256": sha256_bytes(b"")},
            "supervision": {"path": str(files["supervision"]), "bytes": len(sup_file_raw), "sha256": sha256_bytes(sup_file_raw)},
            "post": {"path": str(files["post"]), "bytes": post_ref["bytes"], "sha256": post_ref["sha256"]},
        },
        "child_returncode": supervision.get("returncode"),
        "child_elapsed_sec": stdout_obj["elapsed_sec"],
        "child_timeout_sec": PER_CHILD_TIMEOUT_SEC,
        "term_grace_sec": TERM_GRACE_SEC,
        "group_gone_after_reap": supervision.get("group_gone_after_reap"),
        "leader_reaped": supervision.get("leader_reaped"),
    }
    return post_snapshot, stdout_obj, step_summary


def write_failure(run_dir: pathlib.Path, stage: str, exc: BaseException, extra: dict | None = None) -> pathlib.Path:
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    payload = {
        "schema": "rephase-1-preview-pending-failure-v1",
        "status": "FAILED",
        "operation": "run-pending-preview-02",
        "stage": stage,
        "utc": utc(),
        "error": {
            "type": type(exc).__name__,
            "message": str(exc),
            "traceback": traceback.format_exc(),
        },
        "extra": extra or {},
    }
    path = run_dir / f"failure-{stage}-{stamp}.json"
    try:
        return pathlib.Path(write_json_x(path, payload)["path"])
    except FileExistsError:
        path = run_dir / f"failure-{stage}-{stamp}-pid{os.getpid()}.json"
        return pathlib.Path(write_json_x(path, payload)["path"])


def main() -> int:
    started_utc = utc()
    started_mono = time.monotonic()
    run_dir = PENDING / "run-pending-preview-02"
    scratch = None
    step_ctx = {}
    try:
        plan, pins, loaded, machine = load_plan_and_machine_pins()
        helper_ns, helper_info = verify_helper_source(plan, machine)
        constraints = apply_constraints()
        os.umask(CHILD_UMASK)
        run_dir = WS / plan["run_dir_rel"]
        if os.path.lexists(run_dir):
            raise PendingError(f"run dir already exists (fresh only): {run_dir}")
        scratch = pathlib.Path(plan["scratch_path"])
        if os.path.lexists(scratch):
            raise PendingError(f"scratch already exists (fresh only): {scratch}")
        if not str(scratch).startswith("/tmp/opencode/"):
            raise PendingError(f"scratch must be under /tmp/opencode: {scratch}")
        for protected in (pins["paths"]["copy"], pins["paths"]["copy"] / ".git", pins["paths"]["source"], pins["paths"]["bare"], WS / ".git"):
            if str(scratch).startswith(str(protected) + os.sep) or str(protected).startswith(str(scratch) + os.sep):
                raise PendingError(f"scratch overlaps protected path: {protected}")
        os.mkdir(run_dir, 0o775)
        os.makedirs(scratch, exist_ok=False)
        for name in ("iso-home", "iso-tmp", "iso-xdg", "iso-cache"):
            os.mkdir(scratch / name, 0o775)
        env = build_child_env(scratch)
        env_checks = validate_env_for_child(env, scratch)
        step_ctx["RUN"] = helper_ns

        pre = verify_direct_roots(pins)
        pins["verify_surface"] = pre
        pre_ref = write_json_x(run_dir / "pre-observation.json", {
            "schema": "rephase-1-preview-pending-pre-observation-v1",
            "status": "PRE_PASS",
            "utc": utc(),
            "operation": "run-pending-preview-02",
            "plan_sha256": pins["plan_sha256"],
            "supervisor_sha256": pins["supervisor_sha256"],
            "child_sha256": pins["child_sha256"],
            "root_inventories": pre["roots"],
            "push_post_inventory_pins": pins["push"]["post"]["inventories"],
            "copy_index_sha256": pre["copy_index_sha256"],
            "refs": pre["refs"],
            "commit_object": pre["commit_object"],
            "pending_surface": pre["pending_surface"],
            "all_match_push_v2_post_and_machine_pins": True,
        })
        start_rec = {
            "schema": "rephase-1-preview-pending-run-start-v1",
            "status": "RUNNING",
            "operation": "run-pending-preview-02",
            "scope": plan["scope"],
            "started_utc": started_utc,
            "plan": {"path": str(PLAN_PATH), "bytes": pins["plan_bytes"], "sha256": pins["plan_sha256"]},
            "supervisor": {"path": str(SCRIPT), "bytes": pins["supervisor_bytes"], "sha256": pins["supervisor_sha256"]},
            "child": {"path": str(CHILD_PATH), "bytes": pins["child_bytes"], "sha256": pins["child_sha256"]},
            "run_dir": str(run_dir),
            "scratch": str(scratch),
            "constraints": constraints,
            "helper": helper_info,
            "env_headers": env,
            "env_checks": env_checks,
            "pre_observation": {"path": str(run_dir / "pre-observation.json"), "bytes": pre_ref["bytes"], "sha256": pre_ref["sha256"]},
            "routes": [r["issue_id"] for r in plan["routes"]],
        }
        start_ref = write_json_x(run_dir / "run-start.json", start_rec)

        prev_snapshot = {
            "worktree": pre["roots"]["copy_worktree"],
            "git": pre["roots"]["copy_git"],
            "index_sha256": pre["copy_index_sha256"],
        }
        completed = []
        last_stdout = {}
        for route in plan["routes"]:
            try:
                new_prev, stdout_obj, step_summary = execute_step(pins, route, prev_snapshot, run_dir, scratch, env, step_ctx)
            except BaseException as exc:
                fail_path = write_failure(run_dir, f"{route['short']}-step", exc, {
                    "route": route["issue_id"],
                    "run_start": str(run_dir / "run-start.json"),
                    "completed_before_failure": completed,
                })
                print(json.dumps({"status": "FAILED", "stage": f"{route['short']}-step", "failure_file": str(fail_path), "error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False, indent=2))
                return 1
            prev_snapshot = new_prev
            last_stdout[route["short"]] = stdout_obj
            completed.append(step_summary)

        post = verify_direct_roots(pins)
        pre_obs = read_json_regular(run_dir / "pre-observation.json", "pre-observation")
        if post["roots"] != pre_obs["root_inventories"]:
            raise PendingError("post root inventories differ from pre")
        if post["refs"] != pre_obs["refs"] or post["commit_object"] != pre_obs["commit_object"]:
            raise PendingError("post refs/commit object differ from pre")
        if post["pending_surface"] != pre_obs["pending_surface"]:
            raise PendingError("post pending surface differs from pre")
        post_ref = write_json_x(run_dir / "post-observation.json", {
            "schema": "rephase-1-preview-pending-post-observation-v1",
            "status": "POST_ALL_PASS",
            "utc": utc(),
            "operation": "run-pending-preview-02",
            "plan_sha256": pins["plan_sha256"],
            "supervisor_sha256": pins["supervisor_sha256"],
            "child_sha256": pins["child_sha256"],
            "root_inventories": post["roots"],
            "push_post_inventory_pins": pins["push"]["post"]["inventories"],
            "copy_index_sha256": post["copy_index_sha256"],
            "refs": post["refs"],
            "commit_object": post["commit_object"],
            "pending_surface": post["pending_surface"],
            "pre_post_root_inventories_equal": True,
            "original_and_bare_unchanged": True,
            "copy_worktree_git_unchanged": True,
            "pending_status_unchanged": True,
        })
        ended_utc = utc()
        elapsed = time.monotonic() - started_mono
        evidence = {
            "schema": "rephase-1-preview-pending-run-evidence-v1",
            "status": "PENDING_PREVIEW_READONLY_PREDICATES_PASS",
            "operation": "run-pending-preview-02",
            "scope": plan["scope"],
            "started_utc": started_utc,
            "ended_utc": ended_utc,
            "elapsed_sec": elapsed,
            "run_dir": str(run_dir),
            "scratch": str(scratch),
            "plan": {"path": str(PLAN_PATH), "bytes": pins["plan_bytes"], "sha256": pins["plan_sha256"]},
            "supervisor": {"path": str(SCRIPT), "bytes": pins["supervisor_bytes"], "sha256": pins["supervisor_sha256"]},
            "child": {"path": str(CHILD_PATH), "bytes": pins["child_bytes"], "sha256": pins["child_sha256"]},
            "machine_pin_files": pins["machine_pin_file_hashes"],
            "helper": helper_info,
            "constraints": constraints,
            "env": env,
            "env_checks": env_checks,
            "run_start": {"path": str(run_dir / "run-start.json"), "bytes": start_ref["bytes"], "sha256": start_ref["sha256"]},
            "pre_observation": {"path": str(run_dir / "pre-observation.json"), "bytes": pre_ref["bytes"], "sha256": pre_ref["sha256"]},
            "post_observation": {"path": str(run_dir / "post-observation.json"), "bytes": post_ref["bytes"], "sha256": post_ref["sha256"]},
            "completed_steps": completed,
            "completed_route_count": len(completed),
            "expected_route_count": len(plan["routes"]),
            "step_order": [r["issue_id"] for r in plan["routes"]],
            "child_results": {
                short: {
                    "status": obj.get("status"),
                    "route": obj.get("route"),
                    "commit_sha": obj.get("checks", {}).get("review_commit", {}).get("commit_sha"),
                    "lifecycle_state": obj.get("checks", {}).get("state_context", {}).get("lifecycle_state"),
                    "current_pending_gate": obj.get("checks", {}).get("current_pending_gate"),
                    "next_revision": obj.get("checks", {}).get("next_revision"),
                    "reviewed_artifacts": obj.get("checks", {}).get("reviewed_artifacts"),
                    "elapsed_sec": obj.get("elapsed_sec"),
                }
                for short, obj in last_stdout.items()
            },
            "pre_post_root_inventories_equal": True,
            "original_and_bare_unchanged": True,
            "copy_worktree_git_index_unchanged": True,
            "pending_status_unchanged": True,
            "pending_status": {
                short: pins["verify_surface"]["pending_surface"][short]["state"]
                for short in ("SP", "W34")
            },
            "no_retry": True,
            "no_cleanup": True,
            "verdict": "PENDING_PREVIEW_READONLY_PREDICATES_PASS",
        }
        write_json_x(run_dir / "run-evidence.json", evidence)
        print(json.dumps({
            "status": evidence["verdict"],
            "route_results": evidence["child_results"],
            "run_evidence": str(run_dir / "run-evidence.json"),
            "completed_steps": [s["route"] for s in completed],
            "elapsed_sec": elapsed,
        }, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except BaseException as exc:
        if os.path.isdir(run_dir):
            try:
                fail_path = write_failure(run_dir, "supervisor", exc)
                print(json.dumps({"status": "FAILED", "stage": "supervisor", "failure_file": str(fail_path), "error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False, indent=2))
            except BaseException:
                traceback.print_exc(file=sys.stderr)
        else:
            traceback.print_exc(file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
