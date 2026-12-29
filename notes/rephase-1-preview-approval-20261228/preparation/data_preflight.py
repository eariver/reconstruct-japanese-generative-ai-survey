#!/usr/bin/env python3
"""Pure stdlib DATA preflight and route/post verification for Preview r1 approval."""
from __future__ import annotations

import argparse
import ast
import copy
import datetime as dt
import hashlib
import json
import os
import pathlib
import stat
import sys
import zlib

sys.dont_write_bytecode = True

WS = pathlib.Path(__file__).resolve().parents[3]
PREP_DIR = pathlib.Path(__file__).resolve().parent
PLAN_PATH = PREP_DIR / "plan.json"
V5_BLOCK_PINS_EXPECTED_NAMES = (
    "PrepError",
    "utc",
    "s256_file",
    "write_json_x",
    "write_json_replace",
    "_proc_live_members",
    "_proc_group_members",
    "_observe_group_after_reap",
    "_observe_leader",
    "run_supervised",
)
EXPECTED_PREFLIGHT_SCHEMA = "rephase-1-preview-approval-data-preflight-v1"
FORBIDDEN_OLD_FUNCTIONS = (
    "run_sequence",
    "cmd_plan",
    "cmd_data_preflight",
    "cmd_smoke",
    "cmd_execute",
    "execute_plan",
    "verify_route_post",
    "verify_sp_data",
    "main",
)


class PreflightError(RuntimeError):
    pass


class CheckLog:
    def __init__(self) -> None:
        self.groups: dict[str, dict[str, int]] = {}
        self.total = 0
        self.failed = 0

    def check(self, group: str, condition: bool, message: str) -> None:
        g = self.groups.setdefault(group, {"passed": 0, "failed": 0})
        self.total += 1
        if condition:
            g["passed"] += 1
            return
        g["failed"] += 1
        self.failed += 1
        raise PreflightError(f"{group}: {message}")

    def equal(self, group: str, actual, expected, message: str) -> None:
        self.check(group, actual == expected, f"{message}: {actual!r} != {expected!r}")

    def summary(self) -> dict:
        return {
            "total": self.total,
            "passed": self.total - self.failed,
            "failed": self.failed,
            "groups": {k: dict(v) for k, v in sorted(self.groups.items())},
        }


def utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with pathlib.Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def jdigest(obj) -> str:
    return sha256_bytes(
        json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    )


def mode_str(mode: int) -> str:
    return oct(stat.S_IMODE(mode))


def strict_json_object(raw: bytes, label: str) -> dict:
    def no_dupes(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise PreflightError(f"duplicate JSON key in {label}: {key!r}")
            obj[key] = value
        return obj

    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=no_dupes)
    except PreflightError:
        raise
    except Exception as exc:
        raise PreflightError(f"{label} JSON invalid: {exc}") from exc
    if not isinstance(obj, dict):
        raise PreflightError(f"{label} is not a JSON object")
    return obj


def read_regular(path: pathlib.Path, label: str) -> bytes:
    p = pathlib.Path(path)
    try:
        st = os.lstat(p)
    except OSError as exc:
        raise PreflightError(f"{label} missing/unreadable: {p}: {exc}") from exc
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        raise PreflightError(f"{label} missing/symlink/nonregular: {p}")
    return p.read_bytes()


def read_json_regular(path: pathlib.Path, label: str) -> dict:
    return strict_json_object(read_regular(path, label), label)


def write_json_exclusive(path: pathlib.Path, obj: dict) -> dict:
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise PreflightError("short write")
            off += n
        os.fsync(fd)
    finally:
        os.close(fd)
    return {"path": str(p), "bytes": len(data), "sha256": sha256_bytes(data)}


def rel_to_ws(path: pathlib.Path) -> str:
    try:
        return path.resolve().relative_to(WS.resolve()).as_posix()
    except ValueError as exc:
        raise PreflightError(f"path outside workspace: {path}") from exc


def verify_path_pin(path: pathlib.Path, spec: dict, label: str) -> dict:
    p = pathlib.Path(path)
    st = os.lstat(p)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        raise PreflightError(f"{label} missing/symlink/nonregular: {p}")
    if int(st.st_nlink) != 1:
        raise PreflightError(f"{label} nlink != 1: {p} nlink={st.st_nlink}")
    if "mode" in spec and mode_str(st.st_mode) != spec["mode"]:
        raise PreflightError(f"{label} mode mismatch {p}: {mode_str(st.st_mode)} != {spec['mode']}")
    if "nlink" in spec and int(st.st_nlink) != int(spec["nlink"]):
        raise PreflightError(f"{label} nlink pin mismatch {p}")
    data = p.read_bytes()
    if len(data) != int(spec["bytes"]):
        raise PreflightError(f"{label} bytes mismatch {p}: {len(data)} != {spec['bytes']}")
    if sha256_bytes(data) != spec["sha256"]:
        raise PreflightError(f"{label} sha256 mismatch {p}")
    return {
        "path": str(p),
        "rel": rel_to_ws(p) if str(p).startswith(str(WS)) else str(p),
        "bytes": len(data),
        "sha256": sha256_bytes(data),
        "mode": mode_str(st.st_mode),
        "nlink": int(st.st_nlink),
    }


def pin_from_plan_file(plan: dict, key: str) -> dict:
    spec = plan[key]
    if not isinstance(spec, dict) or set(spec) < {"rel", "bytes", "sha256"}:
        raise PreflightError(f"plan {key} pin shape invalid")
    p = WS / spec["rel"]
    verify_path_pin(p, spec, key)
    return dict(spec)


def tree_summary(tree: dict) -> dict:
    return {
        "files": tree["count"],
        "dirs": tree["dir_count"],
        "bytes": tree["total_bytes"],
        "inventory_sha256": tree["inventory_sha256"],
        "content_digest": tree["content_digest"],
        "dirs_digest": tree["dirs_digest"],
        "nodes_meta_digest": tree["nodes_meta_digest"],
    }


def walk_tree(root: pathlib.Path, skip_root_git: bool = True) -> dict:
    root = pathlib.Path(root)
    st_root = os.lstat(root)
    if stat.S_ISLNK(st_root.st_mode) or not stat.S_ISDIR(st_root.st_mode):
        raise PreflightError(f"invalid inventory root: {root}")
    files: dict[str, dict] = {}
    dirs: list[str] = []
    dir_modes: dict[str, str] = {}
    nodes: dict[str, dict] = {}
    bad: list[str] = []
    total = 0
    nlink_not_1 = 0

    def rec(dp: pathlib.Path, pref: str) -> None:
        nonlocal total, nlink_not_1
        for entry in sorted(os.scandir(dp), key=lambda x: x.name):
            rel = entry.name if not pref else pref + "/" + entry.name
            if skip_root_git and not pref and entry.name == ".git":
                continue
            st = entry.stat(follow_symlinks=False)
            kind = (
                "dir"
                if stat.S_ISDIR(st.st_mode)
                else "file"
                if stat.S_ISREG(st.st_mode)
                else "link"
                if stat.S_ISLNK(st.st_mode)
                else "other"
            )
            mode = mode_str(st.st_mode)
            nodes[rel] = {
                "dev": int(st.st_dev),
                "ino": int(st.st_ino),
                "nlink": int(st.st_nlink),
                "mtime_ns": int(st.st_mtime_ns),
                "ctime_ns": int(st.st_ctime_ns),
                "mode": mode,
                "kind": kind,
            }
            if kind == "dir":
                dirs.append(rel)
                dir_modes[rel] = mode
                rec(pathlib.Path(entry.path), rel)
            elif kind == "file":
                data = pathlib.Path(entry.path).read_bytes()
                files[rel] = {
                    "bytes": len(data),
                    "sha256": sha256_bytes(data),
                    "mode": mode,
                    "nlink": int(st.st_nlink),
                }
                total += len(data)
                if int(st.st_nlink) != 1:
                    nlink_not_1 += 1
            else:
                bad.append(rel)

    rec(root, "")
    if bad:
        raise PreflightError(f"nonregular entries in inventory {root}: {bad[:5]}")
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
        "content_digest": jdigest(
            {"files": files, "dirs": sorted(dirs), "dir_modes": dir_modes}
        ),
        "dirs_digest": jdigest(sorted(dirs)),
        "nodes_meta_digest": jdigest(nodes),
    }


def compare_tree_to_pin(name: str, tree: dict, expected: dict, log: CheckLog) -> dict:
    summary = tree_summary(tree)
    for key in (
        "files",
        "dirs",
        "bytes",
        "inventory_sha256",
        "content_digest",
        "dirs_digest",
        "nodes_meta_digest",
    ):
        log.equal(f"inventory:{name}", summary[key], expected[key], f"{name} {key}")
    log.equal(f"inventory:{name}", tree["nlink_not_1"], 0, f"{name} nlink_not_1")
    return summary


def load_machine(plan: dict, log: CheckLog) -> dict:
    spec = plan["machine_pin"]
    p = WS / spec["rel"]
    verify_path_pin(p, spec, "independent retention machine")
    raw = p.read_bytes()
    machine = strict_json_object(raw, "independent retention machine")
    log.equal("machine", machine.get("verdict"), "INDEPENDENT_RETENTION_VERIFICATION_PASS", "machine verdict")
    log.equal("machine", (machine.get("checks") or {}).get("failed"), 0, "machine failed check count")
    log.check("machine", bool(machine.get("checks", {}).get("total", 0) > 0), "machine checks total missing")
    log.equal("machine", machine.get("reviewed_commit"), plan["expected_commit_sha"], "machine reviewed commit")
    log.equal("machine", machine.get("parent"), plan["expected_parent_sha"], "machine parent")
    log.equal("machine", (machine.get("tree") or {}).get("root_oid"), plan["expected_tree_oid"], "machine tree")
    machine["_pin"] = dict(spec)
    return machine


def verify_key_files(machine: dict, log: CheckLog) -> dict:
    pins = machine.get("key_file_pins")
    if not isinstance(pins, dict) or not pins:
        raise PreflightError("machine key_file_pins missing")
    count = 0
    for rel, spec in sorted(pins.items()):
        p = WS / rel
        verify_path_pin(p, spec, f"key file {rel}")
        count += 1
        log.check("machine_key_files", True, f"key file {rel}")
    return {"count": count, "all_match": True}


def verify_authority(plan: dict, log: CheckLog) -> dict:
    out = {}
    for key, spec in sorted(plan["authority_pins"].items()):
        p = WS / spec["rel"]
        meta = verify_path_pin(p, spec, f"authority {key}")
        out[key] = {"rel": spec["rel"], "bytes": meta["bytes"], "sha256": meta["sha256"]}
        log.check("authority_pins", True, f"authority pin {key}")
    decision = read_regular(WS / plan["memo_source"]["rel"], "human decision source")
    log.check(
        "authority_pins",
        "十分な出来です。どちらも承認します。".encode("utf-8") in decision,
        "human decision quote missing",
    )
    log.check(
        "authority_pins",
        plan["expected_commit_sha"].encode("ascii") in decision,
        "human decision reviewed SHA missing",
    )
    log.check(
        "authority_pins",
        plan["reviewed_by"] == "Human Owner (chat approval)",
        "reviewed_by must be Human Owner (chat approval)",
    )
    return out


def assert_plan_contract(plan: dict) -> None:
    if plan.get("schema") != "rephase-1-preview-approval-preparation-plan-v1":
        raise PreflightError("plan schema mismatch")
    if plan.get("expected_commit_sha") != "a7ed649f1e2cfdc947ebc74d87036a72239d2e0b":
        raise PreflightError("expected commit mismatch")
    if plan.get("expected_parent_sha") != "acde3d9f874bfe7e38babbbf38279c9b3049dcb8":
        raise PreflightError("expected parent mismatch")
    if plan.get("expected_tree_oid") != "dca843ff88923b095e12048fa1a250168dc5acec":
        raise PreflightError("expected tree mismatch")
    if plan.get("expected_revision") != 1:
        raise PreflightError("expected_revision must be 1")
    if plan.get("reviewed_by") != "Human Owner (chat approval)":
        raise PreflightError("reviewed_by mismatch")
    if plan.get("review_reference") != plan.get("memo_dest_rel"):
        raise PreflightError("review_reference must equal memo_dest_rel")
    if plan.get("review_reference") != "review-data-retained/human-decisions/publication-preview-approval-20261228.md":
        raise PreflightError("review_reference path mismatch")
    constraints = plan.get("constraints") or {}
    wanted = {
        "nice_increment": 10,
        "rlimit_as_bytes": 4294967296,
        "term_grace_sec": 5,
        "child_umask": "0o002",
        "serial": True,
        "retry_allowed": False,
        "cleanup_allowed": False,
        "network_allowed": False,
        "operator_git_commands_allowed": False,
        "timeouts_sec": {"SP": 1200, "W34": 2400},
    }
    if constraints != wanted:
        raise PreflightError(f"constraints mismatch: {constraints!r}")
    routes = plan.get("routes")
    if not isinstance(routes, list) or [r.get("short") for r in routes] != ["SP", "W34"]:
        raise PreflightError("route order must be SP then W34")
    if [r.get("issue_id") for r in routes] != ["SP-efficient-llm-2026", "2026-W34"]:
        raise PreflightError("route issue ids/order mismatch")
    if [r.get("timeout_sec") for r in routes] != [1200, 2400]:
        raise PreflightError("route timeout mismatch")
    if [r.get("work_branch") for r in routes] != [
        "special/efficient-llm-2026-work",
        "weekly/2026-W34-v2-work",
    ]:
        raise PreflightError("work branch mismatch")
    post = plan.get("expected_post") or {}
    if post != {
        "lifecycle_state": "RELEASE_CANDIDATE",
        "human_gates.publication_preview": "approved",
        "machine_checkpoints.publication_preview": "passed",
        "next_action": "stage:freeze",
        "terminal_reason": None,
        "review_gate": "PUBLICATION_PREVIEW",
        "review_revision": 1,
        "review_decision": "APPROVED",
    }:
        raise PreflightError("expected_post mismatch")


def verify_planned_paths_absent(plan: dict, log: CheckLog, expect_memo_absent: bool = True) -> dict:
    copy = WS / plan["candidate_work"]
    memo_dest = copy / plan["memo_dest_rel"]
    if expect_memo_absent:
        log.check("refusal", not os.path.lexists(memo_dest), f"memo dest already present: {memo_dest}")
    run_dir = WS / plan["run_dir_rel"]
    scratch = pathlib.Path(plan["scratch_path"])
    log.check("refusal", not os.path.lexists(run_dir), f"run dir already exists: {run_dir}")
    log.check("refusal", not os.path.lexists(scratch), f"scratch already exists: {scratch}")
    log.check(
        "refusal",
        str(scratch).startswith("/tmp/opencode/"),
        f"scratch outside /tmp/opencode: {scratch}",
    )
    return {
        "memo_dest_absent": not os.path.lexists(memo_dest) if expect_memo_absent else False,
        "run_dir_absent": not os.path.lexists(run_dir),
        "scratch_absent": not os.path.lexists(scratch),
        "memo_dest_rel": plan["memo_dest_rel"],
        "run_dir_rel": plan["run_dir_rel"],
        "scratch_path": str(scratch),
    }


def self_test_refusal_logic(plan: dict, log: CheckLog) -> dict:
    cases = []
    for name, mutate in [
        ("wrong_commit", lambda p: p.__setitem__("expected_commit_sha", "0" * 40)),
        ("wrong_reviewed_by", lambda p: p.__setitem__("reviewed_by", "script")),
        ("wrong_revision", lambda p: p.__setitem__("expected_revision", 2)),
        ("wrong_timeout", lambda p: p["routes"][0].__setitem__("timeout_sec", 9999)),
        ("wrong_order", lambda p: p.__setitem__("routes", list(reversed(p["routes"])))),
    ]:
        mutated = copy.deepcopy(plan)
        mutate(mutated)
        rejected = False
        try:
            assert_plan_contract(mutated)
        except PreflightError:
            rejected = True
        log.check("self_test_refusal", rejected, f"mutated plan not refused: {name}")
        cases.append({"case": name, "refused": True})
    return {"cases": cases, "all_refused": True}


def verify_helper_source(plan: dict, log: CheckLog) -> dict:
    spec = plan["helper_source"]
    p = WS / spec["rel"]
    meta = verify_path_pin(p, spec, "pure helper source")
    text = read_regular(p, "pure helper source").decode("utf-8")
    tree = ast.parse(text, filename=str(p))
    lines = text.splitlines()
    pins = plan["v5_block_pins"]
    found = {}
    selected = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            if node.name in pins:
                found[node.name] = sha256_bytes(
                    "\n".join(lines[node.lineno - 1 : node.end_lineno]).encode("utf-8")
                )
                selected.append(node)
    if set(found) != set(pins) or set(pins) != set(V5_BLOCK_PINS_EXPECTED_NAMES):
        raise PreflightError(f"v5 block set mismatch: found={sorted(found)}")
    for name, expected in pins.items():
        log.equal("helper_blocks", found[name], expected, f"v5 block {name}")
    log.check(
        "helper_blocks",
        set(pins) == set(V5_BLOCK_PINS_EXPECTED_NAMES),
        "v5 block pin names mismatch",
    )
    return {
        "rel": spec["rel"],
        "source_bytes": meta["bytes"],
        "source_sha256": meta["sha256"],
        "v5_blocks": dict(pins),
        "v5_blocks_verified": True,
        "pure_only": True,
    }


def verify_scripts(plan: dict, log: CheckLog) -> dict:
    out = {}
    for key in ("data_preflight", "adapter", "supervisor"):
        spec = plan["scripts"].get(key)
        if not isinstance(spec, dict) or set(spec) < {"rel", "bytes", "sha256"}:
            raise PreflightError(f"script pin missing: {key}")
        p = WS / spec["rel"]
        meta = verify_path_pin(p, spec, f"script {key}")
        source = p.read_bytes()
        compile(source, str(p), "exec")
        log.check("scripts", True, f"script {key} compile")
        out[key] = {
            "rel": spec["rel"],
            "bytes": meta["bytes"],
            "sha256": meta["sha256"],
            "compiled": True,
        }
    return out


def verify_module_pins(plan: dict, log: CheckLog, copy: pathlib.Path) -> dict:
    out = {}
    for rel, spec in sorted(plan["source_module_pins"].items()):
        p = copy / rel
        meta = verify_path_pin(p, spec, f"module {rel}")
        log.check("module_pins", True, f"module pin {rel}")
        out[rel] = {"bytes": meta["bytes"], "sha256": meta["sha256"]}
    cfg_spec = plan["config_pin"]
    cfg_path = copy / cfg_spec["rel"]
    verify_path_pin(cfg_path, cfg_spec, "config pin")
    out[cfg_spec["rel"]] = {"bytes": cfg_spec["bytes"], "sha256": cfg_spec["sha256"]}
    return out


def verify_config_and_route_plan(plan: dict, copy: pathlib.Path) -> tuple[dict, dict]:
    cfg = read_json_regular(copy / plan["config_pin"]["rel"], "production config")
    auth = cfg.get("state_authority") or {}
    stage = ((cfg.get("orchestration") or {}).get("stage_plan") or {}).get("RELEASE_CANDIDATE")
    if not isinstance(stage, dict):
        raise PreflightError("RELEASE_CANDIDATE stage missing")
    expected_post = plan["expected_post"]
    if stage.get("handler") != expected_post["next_action"]:
        raise PreflightError("config next_action handler mismatch")
    if expected_post["terminal_reason"] is not None:
        raise PreflightError("expected terminal_reason must be null")
    route_meta = {}
    for route in plan["routes"]:
        issue = route["issue_id"]
        source_rel = f"sources/{issue}"
        expected = {
            "approval_rel": f"{source_rel}/{auth['publication_preview_approval_path']}",
            "snapshot_rel": f"{source_rel}/{auth['human_review_dir']}/approvals/publication-r1.json",
            "record_rel": f"{source_rel}/{auth['human_review_dir']}/publication-r1.json",
            "index_rel": f"{source_rel}/{auth['human_review_index_path']}",
            "state_rel": f"{source_rel}/{auth['authoritative_filename']}",
            "profile_rel": f"{source_rel}/{auth['profile_filename']}",
        }
        for key, value in expected.items():
            if route.get(key) != value:
                raise PreflightError(f"route {route['short']} {key} != config-derived {value}")
        route_meta[route["short"]] = {
            "approval_rel": route["approval_rel"],
            "snapshot_rel": route["snapshot_rel"],
            "record_rel": route["record_rel"],
            "index_rel": route["index_rel"],
        }
    return cfg, route_meta


def verify_refs_and_head(plan: dict, machine: dict, copy: pathlib.Path, source: pathlib.Path, bare: pathlib.Path, log: CheckLog) -> dict:
    refs = machine["refs"]
    checks = []

    def ref_files(root: pathlib.Path) -> dict[str, str]:
        if not root.is_dir() or root.is_symlink():
            raise PreflightError(f"refs root invalid: {root}")
        out = {}
        for p in sorted(root.rglob("*")):
            if p.is_file():
                out["refs/" + p.relative_to(root).as_posix()] = p.read_text(encoding="utf-8").strip()
            elif not p.is_dir():
                raise PreflightError(f"unexpected ref node: {p}")
        return out

    for name, root, expected in (
        ("copy", copy / ".git/refs", refs["copy_heads_tracking"]),
        ("source", source / ".git/refs", refs["source_heads_tracking"]),
        ("bare", bare / "refs", refs["bare_heads"]),
    ):
        actual = ref_files(root)
        log.equal("refs", actual, expected, f"{name} refs exact")
        checks.append({"name": name, "refs": len(actual), "match": True})
    for name, packed in (
        ("copy", copy / ".git/packed-refs"),
        ("source", source / ".git/packed-refs"),
        ("bare", bare / "packed-refs"),
    ):
        log.check("refs", not os.path.lexists(packed), f"{name} packed-refs present")
    copy_head = read_regular(copy / ".git/HEAD", "copy HEAD")
    source_head = read_regular(source / ".git/HEAD", "source HEAD")
    bare_head = read_regular(bare / "HEAD", "bare HEAD")
    log.equal("refs", copy_head, (plan["expected_commit_sha"] + "\n").encode("ascii"), "copy HEAD raw")
    log.equal("refs", source_head, (refs["source_head"] + "\n").encode("ascii"), "source HEAD raw")
    log.equal(
        "refs",
        bare_head,
        ("ref: " + refs["bare_head_symbolic"] + "\n").encode("ascii"),
        "bare HEAD symbolic raw",
    )
    log.equal("refs", refs["copy_head"], plan["expected_commit_sha"], "copy head pin")
    log.equal("refs", refs["source_head"], plan["expected_parent_sha"], "source head pin")
    return {
        "copy_refs": refs["copy_heads_tracking"],
        "source_refs": refs["source_heads_tracking"],
        "bare_refs": refs["bare_heads"],
        "copy_head_raw": copy_head.decode("ascii"),
        "source_head_raw": source_head.decode("ascii"),
        "bare_head_raw": bare_head.decode("ascii"),
        "packed_refs_absent": True,
        "both_local_tracking_bare_profile_heads_match": True,
    }


def verify_commit_objects(plan: dict, machine: dict, copy: pathlib.Path, bare: pathlib.Path, log: CheckLog) -> dict:
    oid = plan["expected_commit_sha"]
    object_path = copy / ".git" / "objects" / oid[:2] / oid[2:]
    raw = zlib.decompress(read_regular(object_path, "copy commit loose object"))
    log.equal("objects", hashlib.sha1(raw).hexdigest(), oid, "copy commit sha1")
    header, body = raw.split(b"\0", 1)
    kind, size = header.decode("ascii").split()
    log.equal("objects", kind, "commit", "copy commit kind")
    log.equal("objects", int(size), len(body), "copy commit size")
    commit = machine["commit"]
    log.equal("objects", len(body), commit["raw_bytes"], "commit body bytes")
    log.equal("objects", sha256_bytes(body), commit["raw_sha256"], "commit body sha256")
    text = body.decode("utf-8")
    lines = text.splitlines()
    log.check("objects", f"tree {plan['expected_tree_oid']}" in lines, "commit tree line missing")
    log.check("objects", f"parent {plan['expected_parent_sha']}" in lines, "commit parent line missing")
    msg = text.split("\n\n", 1)[1]
    log.equal("objects", msg, commit["message"], "commit message")
    log.equal("objects", sha256_bytes(msg.encode("utf-8")), commit["message_sha256"], "commit message sha")
    tree_oid = plan["expected_tree_oid"]
    tree_path = copy / ".git" / "objects" / tree_oid[:2] / tree_oid[2:]
    tree_raw = zlib.decompress(read_regular(tree_path, "copy tree loose object"))
    log.equal("objects", hashlib.sha1(tree_raw).hexdigest(), tree_oid, "copy tree sha1")
    t_header, t_body = tree_raw.split(b"\0", 1)
    t_kind, t_size = t_header.decode("ascii").split()
    log.equal("objects", t_kind, "tree", "copy tree kind")
    log.equal("objects", int(t_size), len(t_body), "copy tree size")
    log.check("objects", (bare / "objects").is_dir(), "bare objects missing")
    return {
        "commit_oid": oid,
        "commit_raw_bytes": len(raw),
        "commit_body_bytes": len(body),
        "commit_body_sha256": sha256_bytes(body),
        "tree_oid": tree_oid,
        "tree_raw_bytes": len(tree_raw),
        "tree_sha1": hashlib.sha1(tree_raw).hexdigest(),
        "parent_oid": plan["expected_parent_sha"],
        "message_sha256": commit["message_sha256"],
        "copy_commit_tree_objects_verified": True,
    }


def verify_isolation(plan: dict, copy: pathlib.Path, source: pathlib.Path, bare: pathlib.Path, trees: dict, log: CheckLog) -> dict:
    base = copy.parent
    log.equal("isolation", sorted(os.listdir(base)), ["candidate-work"], "copy base entries")
    for label, p in (
        ("source alternates", source / ".git/objects/info/alternates"),
        ("copy alternates", copy / ".git/objects/info/alternates"),
        ("bare alternates", bare / "objects/info/alternates"),
        ("source commondir", source / ".git/commondir"),
        ("copy commondir", copy / ".git/commondir"),
        ("bare commondir", bare / "commondir"),
        ("copy sharedindex", copy / ".git/sharedindex"),
    ):
        log.check("isolation", not os.path.lexists(p), f"{label} present")
    inode_sets = {}
    for name, tree in trees.items():
        inode_sets[name] = {(n["dev"], n["ino"]) for n in tree["nodes"].values()}
    pairs = [("source_worktree", "copy_worktree"), ("source_worktree", "bare"), ("copy_worktree", "bare")]
    overlaps = {}
    for a, b in pairs:
        overlaps[f"{a}_vs_{b}"] = len(inode_sets[a] & inode_sets[b])
        log.equal("isolation", overlaps[f"{a}_vs_{b}"], 0, f"inode overlap {a}/{b}")
    log.equal(
        "isolation",
        trees["source_worktree"]["files"],
        trees["copy_worktree"]["files"],
        "source/copy worktree files content equal",
    )
    return {
        "copy_base_entries": ["candidate-work"],
        "alternates_commondir_sharedindex_absent": True,
        "inode_overlaps": overlaps,
        "source_copy_worktree_files_equal": True,
    }


def verify_display_and_original(
    plan: dict,
    machine: dict,
    copy: pathlib.Path,
    source: pathlib.Path,
    log: CheckLog,
    *,
    compare_copy: bool = True,
) -> dict:
    disp = machine["display_payloads"]
    pack = WS / disp["pack"]
    expected_files = sorted(disp["outputs_pack_files_exact"])
    actual_files = sorted(
        p.relative_to(pack).as_posix() for p in pack.rglob("*") if p.is_file()
    )
    log.equal("display", actual_files, expected_files, "display pack file set")
    payload_checks = []
    for row in disp["payloads"]:
        p = pack / row["display_path"]
        meta = verify_path_pin(p, {"bytes": row["bytes"], "sha256": row["sha256"]}, f"display {row['display_path']}")
        payload_checks.append(
            {
                "display_path": row["display_path"],
                "source_commit_path": row["source_commit_path"],
                "bytes": meta["bytes"],
                "sha256": meta["sha256"],
            }
        )
        if compare_copy:
            copy_p = copy / row["source_commit_path"]
            copy_meta = verify_path_pin(
                copy_p,
                {"bytes": row["bytes"], "sha256": row["sha256"]},
                f"copy payload {row['source_commit_path']}",
            )
            log.equal("display", meta["sha256"], copy_meta["sha256"], f"display equals copy {row['display_path']}")
            payload_checks[-1]["equals_copy"] = True
    readme = verify_path_pin(
        pack / "README.md",
        {"bytes": disp["readme_bytes"], "sha256": disp["readme_sha256"]},
        "display README",
    )
    manifest = verify_path_pin(
        pack / "manifest.json",
        {"bytes": disp["manifest_bytes"], "sha256": disp["manifest_sha256"]},
        "display manifest",
    )
    for short in ("SP", "W34"):
        m = machine["approval_state_pending"]["routes"][short]
        for key, rel in (
            ("state", m["state"]["path"]),
            ("candidate", m["candidate"]["path"]),
        ):
            pin = {"bytes": m[key]["bytes"], "sha256": m[key]["sha256"]}
            smeta = verify_path_pin(source / rel, pin, f"source original {short} {key}")
            drel = {
                "state": f"snapshot/{m['state']['path']}",
                "candidate": f"snapshot/{m['candidate']['path']}",
            }[key]
            dmeta = verify_path_pin(pack / drel, pin, f"display snapshot {short} {key}")
            log.equal("original_state", dmeta["sha256"], smeta["sha256"], f"{short} {key} display/source original")
            if compare_copy:
                cmeta = verify_path_pin(copy / rel, pin, f"copy {short} {key}")
                log.equal("original_state", cmeta["sha256"], smeta["sha256"], f"{short} {key} source/copy")
                log.equal("original_state", dmeta["sha256"], cmeta["sha256"], f"{short} {key} display/copy")
        pdf_rel = m["pdf"]["path"]
        pdf_pin = {"bytes": m["pdf"]["bytes"], "sha256": m["pdf"]["sha256"]}
        spdf = verify_path_pin(source / pdf_rel, pdf_pin, f"source original {short} PDF")
        dname = "SP.pdf" if short == "SP" else "W34.pdf"
        dpdf = verify_path_pin(pack / dname, pdf_pin, f"display {dname}")
        log.equal("original_state", dpdf["sha256"], spdf["sha256"], f"{short} PDF display/source original")
        if compare_copy:
            cpdf = verify_path_pin(copy / pdf_rel, pdf_pin, f"copy {short} PDF")
            log.equal("original_state", spdf["sha256"], cpdf["sha256"], f"{short} PDF source/copy")
            log.equal("original_state", dpdf["sha256"], cpdf["sha256"], f"{short} PDF display/copy")
    return {
        "pack": disp["pack"],
        "files": actual_files,
        "payload_checks": payload_checks,
        "readme": {"bytes": readme["bytes"], "sha256": readme["sha256"]},
        "manifest": {"bytes": manifest["bytes"], "sha256": manifest["sha256"]},
        "compare_copy": compare_copy,
        "original_source_display_pins_equal": True,
    }


def derive_route_meta(plan: dict, machine: dict, copy: pathlib.Path, log: CheckLog) -> dict:
    routes_machine = machine["approval_state_pending"]["routes"]
    out = {}
    for route in plan["routes"]:
        short = route["short"]
        issue = route["issue_id"]
        m = routes_machine.get(short)
        if not isinstance(m, dict):
            raise PreflightError(f"machine route missing: {short}")
        log.equal("route_pins", m.get("issue_id"), issue, f"{short} machine issue")
        for key in ("work_branch",):
            log.equal("route_pins", route[key], m[key], f"{short} {key}")
        log.equal("route_pins", route["state_rel"], m["state"]["path"], f"{short} state path")
        log.equal("route_pins", route["profile_rel"], m["profile"]["path"], f"{short} profile path")
        log.equal("route_pins", route["candidate_rel"], m["candidate"]["path"], f"{short} candidate path")
        log.equal("route_pins", route["pdf_rel"], m["pdf"]["path"], f"{short} pdf path")
        log.equal("route_pins", route["index_rel"], m["review_index"]["path"], f"{short} index path")
        out[short] = {
            "short": short,
            "issue_id": issue,
            "order": route["order"],
            "work_branch": route["work_branch"],
            "timeout_sec": route["timeout_sec"],
            "state_rel": route["state_rel"],
            "profile_rel": route["profile_rel"],
            "candidate_rel": route["candidate_rel"],
            "pdf_rel": route["pdf_rel"],
            "approval_rel": route["approval_rel"],
            "snapshot_rel": route["snapshot_rel"],
            "record_rel": route["record_rel"],
            "index_rel": route["index_rel"],
            "state_pin": {"bytes": m["state"]["bytes"], "sha256": m["state"]["sha256"]},
            "profile_pin": {
                "bytes": (copy / route["profile_rel"]).stat().st_size,
                "sha256": m["profile"]["sha256"],
            },
            "candidate_pin": {"bytes": m["candidate"]["bytes"], "sha256": m["candidate"]["sha256"]},
            "pdf_pin": {"bytes": m["pdf"]["bytes"], "sha256": m["pdf"]["sha256"]},
            "page_count": m["candidate"]["page_count"],
            "candidate_internal_sha": m["candidate"]["internal_sha256"],
            "candidate_artifacts": m["candidate_artifacts"],
            "review_index_pin": {"sha256": m["review_index"]["sha256"]},
            "review_index_rows": m["review_index"]["reviews"],
            "architecture_approval": m["architecture_approval"],
            "approval_copy": m["approval_copy"],
            "review_record": m["review_record"],
            "gates_listing": m["gates_listing"],
            "state_status": {
                "lifecycle_state": m["lifecycle_state"],
                "next_action": m["next_action"],
                "terminal_reason": m["terminal_reason"],
                "human_gates": m["human_gates"],
                "publication_preview_provenance": m["publication_preview_provenance"],
            },
        }
        for rel_key in ("approval_rel", "snapshot_rel", "record_rel", "index_rel"):
            parent = (copy / route[rel_key]).parent
            log.check(
                "route_pins",
                parent.is_dir() and not parent.is_symlink(),
                f"{short} output parent missing/alias: {parent}",
            )
    return out


def verify_prearchitecture_artifacts(meta: dict, copy: pathlib.Path, log: CheckLog) -> dict:
    rel = meta["state_rel"]
    src_root = f"sources/{meta['issue_id']}"
    state = read_json_regular(copy / rel, f"{meta['short']} State")
    prov = state["checkpoint_provenance"]
    triplet = [prov.get(k) for k in ("evidence", "materiality", "completeness")]
    log.check("prearch", all(isinstance(r, dict) and set(r) == {"path", "sha256"} for r in triplet), f"{meta['short']} triplet shape")
    log.check("prearch", len({(r["path"], r["sha256"]) for r in triplet}) == 1, f"{meta['short']} triplet same record")
    cp_rel = triplet[0]["path"]
    cp_sha = triplet[0]["sha256"]
    cp_bytes = read_regular(copy / cp_rel, f"{meta['short']} PREARCH checkpoint")
    log.equal("prearch", sha256_bytes(cp_bytes), cp_sha, f"{meta['short']} checkpoint hash")
    cp_doc = strict_json_object(cp_bytes, f"{meta['short']} PREARCH checkpoint")
    log.equal("prearch", cp_doc.get("kind"), "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1", f"{meta['short']} PREARCH kind")
    log.equal("prearch", cp_doc.get("reason"), "REVIEWED_ACCEPTED_UPSTREAM_CORRECTION", f"{meta['short']} PREARCH reason")
    rev_root = cp_doc.get("revision_root")
    log.check("prearch", isinstance(rev_root, str) and rev_root, f"{meta['short']} revision root missing")
    completion_rel = f"{rev_root.rstrip('/')}/completion/cleanup-completion.json"
    inventory_rel = f"{rev_root.rstrip('/')}/retention/inventory.json"
    copy_state_rel = f"{rev_root.rstrip('/')}/retention/state-before.json"
    for rr in (completion_rel, inventory_rel, copy_state_rel):
        log.check("prearch", (copy / rr).is_file() and not (copy / rr).is_symlink(), f"{meta['short']} missing {rr}")
    completion = read_json_regular(copy / completion_rel, f"{meta['short']} completion receipt")
    log.equal("prearch", completion.get("checkpoint", {}).get("sha256"), cp_sha, f"{meta['short']} receipt checkpoint sha")
    log.equal("prearch", completion.get("executor"), cp_doc.get("executor"), f"{meta['short']} receipt executor")
    inventory = read_json_regular(copy / inventory_rel, f"{meta['short']} retention inventory")
    log.equal("prearch", len(inventory.get("rows", [])), 7, f"{meta['short']} inventory rows")
    log.equal("prearch", len(cp_doc.get("artifacts", [])), 4, f"{meta['short']} four artifacts")
    guard = copy / src_root / "orchestration/v2/acceptance-revision.guard.json"
    log.check("prearch", not os.path.lexists(guard), f"{meta['short']} guard present")
    return {
        "checkpoint_rel": cp_rel,
        "checkpoint_sha256": cp_sha,
        "completion_rel": completion_rel,
        "completion_sha256": sha256_file(copy / completion_rel),
        "inventory_rows": len(inventory.get("rows", [])),
        "guard_absent": True,
        "four_artifacts": True,
    }


def verify_architecture_gate(meta: dict, copy: pathlib.Path, log: CheckLog) -> dict:
    ar = meta["architecture_approval"]
    ac = meta["approval_copy"]
    rr = meta["review_record"]
    ri = meta["review_index_pin"]
    appr_path = copy / ar["path"]
    copy_path = copy / ac["path"]
    rec_path = copy / rr["path"]
    index_path = copy / meta["index_rel"]
    verify_path_pin(appr_path, {"bytes": appr_path.stat().st_size, "sha256": ar["sha256"]}, f"{meta['short']} arch approval")
    verify_path_pin(copy_path, {"bytes": copy_path.stat().st_size, "sha256": ac["sha256"]}, f"{meta['short']} arch approval copy")
    verify_path_pin(rec_path, {"bytes": rec_path.stat().st_size, "sha256": rr["sha256"]}, f"{meta['short']} arch review record")
    verify_path_pin(index_path, {"bytes": index_path.stat().st_size, "sha256": ri["sha256"]}, f"{meta['short']} review index")
    log.equal("architecture", appr_path.read_bytes(), copy_path.read_bytes(), f"{meta['short']} approval equals snapshot")
    appr = read_json_regular(appr_path, f"{meta['short']} arch approval")
    log.equal("architecture", appr.get("issue_id"), meta["issue_id"], f"{meta['short']} arch approval issue")
    log.equal("architecture", appr.get("gate"), "ARCHITECTURE_REVIEW", f"{meta['short']} arch approval gate")
    log.equal("architecture", appr.get("decision"), "APPROVED", f"{meta['short']} arch approval decision")
    log.equal("architecture", appr.get("reviewed_by"), ar["reviewed_by"], f"{meta['short']} arch reviewed_by")
    log.equal("architecture", appr.get("reviewed_at"), ar["reviewed_at"], f"{meta['short']} arch reviewed_at")
    log.equal("architecture", appr.get("review_reference"), "review-data-retained/human-decisions/architecture-approval-20261205.md", f"{meta['short']} arch review_reference")
    rec = read_json_regular(rec_path, f"{meta['short']} arch record")
    log.equal("architecture", rec.get("gate"), "ARCHITECTURE_REVIEW", f"{meta['short']} record gate")
    log.equal("architecture", rec.get("revision"), 1, f"{meta['short']} record revision")
    log.equal("architecture", rec.get("decision"), "APPROVED", f"{meta['short']} record decision")
    log.equal("architecture", rec.get("reviewed_repository_commit_sha"), rr["reviewed_commit"], f"{meta['short']} record reviewed commit")
    log.equal("architecture", rec.get("reviewed_state", {}).get("sha256"), rr["reviewed_state_sha256"], f"{meta['short']} record reviewed state")
    log.equal("architecture", rec.get("reviewed_artifacts"), rr["reviewed_artifacts"], f"{meta['short']} record reviewed artifacts")
    log.equal("architecture", rec.get("approval", {}).get("sha256"), ac["sha256"], f"{meta['short']} record approval sha")
    index = read_json_regular(index_path, f"{meta['short']} review index")
    log.equal("architecture", index.get("issue_id"), meta["issue_id"], f"{meta['short']} index issue")
    log.equal("architecture", index.get("reviews"), meta["review_index_rows"], f"{meta['short']} index architecture rows")
    next_rev = 1 + sum(1 for row in index["reviews"] if row.get("gate") == "PUBLICATION_PREVIEW")
    log.equal("architecture", next_rev, 1, f"{meta['short']} next publication preview revision")
    return {
        "architecture_approval_sha256": ar["sha256"],
        "architecture_snapshot_sha256": ac["sha256"],
        "architecture_record_sha256": rr["sha256"],
        "review_index_sha256": ri["sha256"],
        "architecture_rows": len(index["reviews"]),
        "next_publication_preview_revision": next_rev,
    }


def verify_route_pending(
    plan: dict,
    meta: dict,
    copy: pathlib.Path,
    log: CheckLog,
    expect_memo_absent: bool = True,
) -> dict:
    g = f"route:{meta['short']}:pending"
    state_path = copy / meta["state_rel"]
    state_meta = verify_path_pin(state_path, meta["state_pin"], f"{meta['short']} State")
    state = strict_json_object(state_path.read_bytes(), f"{meta['short']} State")
    log.equal(g, state.get("issue_id"), meta["issue_id"], "issue_id")
    log.equal(g, state.get("lifecycle_state"), "RELEASE_CANDIDATE", "lifecycle_state")
    log.equal(g, state.get("next_action"), "PUBLICATION_PREVIEW", "next_action")
    log.equal(g, state.get("terminal_reason"), "HUMAN_GATE_REACHED", "terminal_reason")
    log.equal(
        g,
        state.get("human_gates"),
        {"architecture_review": "approved", "publication_preview": "pending"},
        "human_gates",
    )
    gate_prov = state.get("human_gate_provenance")
    log.check(g, isinstance(gate_prov, dict), "human_gate_provenance shape")
    log.equal(g, gate_prov.get("publication_preview"), None, "preview provenance null")
    log.equal(
        g,
        gate_prov.get("architecture_review"),
        {"path": meta["architecture_approval"]["path"], "sha256": meta["architecture_approval"]["sha256"]},
        "architecture provenance",
    )
    log.equal(g, state.get("exception_gate", {}).get("status"), "inactive", "exception inactive")
    mc = state.get("machine_checkpoints", {})
    log.equal(g, mc.get("publication_preview"), "pending", "checkpoint preview pending")
    log.equal(g, mc.get("freeze"), "pending", "checkpoint freeze pending")
    log.equal(g, mc.get("release"), "pending", "checkpoint release pending")
    log.equal(g, state.get("checkpoint_provenance", {}).get("publication_preview"), None, "preview provenance absent")
    log.check(g, state.get("publication_revalidation_provenance") in (None, {}), "unexpected revalidation provenance")
    profile_path = copy / meta["profile_rel"]
    profile_meta = verify_path_pin(profile_path, meta["profile_pin"], f"{meta['short']} Profile")
    profile = strict_json_object(profile_path.read_bytes(), f"{meta['short']} Profile")
    log.equal(g, state.get("profile"), {"path": meta["profile_rel"], "sha256": profile_meta["sha256"]}, "State profile authority")
    log.equal(g, profile.get("issue_id"), meta["issue_id"], "Profile issue")
    log.equal(g, profile.get("paths", {}).get("work_branch"), meta["work_branch"], "Profile work_branch")
    log.equal(g, profile.get("paths", {}).get("source_root"), f"sources/{meta['issue_id']}", "Profile source_root")
    cand_path = copy / meta["candidate_rel"]
    cand_meta = verify_path_pin(cand_path, meta["candidate_pin"], f"{meta['short']} Candidate")
    cand = strict_json_object(cand_path.read_bytes(), f"{meta['short']} Candidate")
    log.equal(g, cand.get("issue_id"), meta["issue_id"], "Candidate issue")
    log.equal(g, cand.get("status"), "READY_FOR_PUBLICATION_PREVIEW", "Candidate status")
    log.equal(g, cand.get("publication_profile"), profile.get("publication_profile"), "Candidate publication profile")
    log.equal(g, cand.get("candidate_sha256"), meta["candidate_internal_sha"], "Candidate internal digest pin")
    pdf_path = copy / meta["pdf_rel"]
    pdf_meta = verify_path_pin(pdf_path, meta["pdf_pin"], f"{meta['short']} PDF")
    cand_pdf = cand.get("pdf", {})
    log.equal(g, cand_pdf.get("storage"), "REPOSITORY_FILE", "Candidate PDF storage")
    log.equal(g, cand_pdf.get("path"), meta["pdf_rel"], "Candidate PDF path")
    log.equal(g, cand_pdf.get("sha256"), meta["pdf_pin"]["sha256"], "Candidate PDF sha")
    log.equal(g, cand_pdf.get("byte_count"), meta["pdf_pin"]["bytes"], "Candidate PDF bytes")
    log.equal(g, cand_pdf.get("page_count"), meta["page_count"], "Candidate PDF page_count")
    for name, ref in sorted(meta["candidate_artifacts"].items()):
        rel = ref["path"]
        pin = {"sha256": ref["sha256"]}
        p = copy / rel
        if not p.is_file():
            raise PreflightError(f"{meta['short']} candidate artifact missing: {rel}")
        log.equal(g, sha256_file(p), pin["sha256"], f"Candidate artifact {name}")
        if name != "pdf":
            log.equal(g, cand.get(name, {}).get("path"), rel, f"Candidate artifact ref path {name}")
            log.equal(g, cand.get(name, {}).get("sha256"), ref["sha256"], f"Candidate artifact ref sha {name}")
        else:
            log.equal(g, cand_pdf.get("path"), rel, "Candidate PDF ref path")
    arch = verify_architecture_gate(meta, copy, log)
    gate_dir = copy / f"sources/{meta['issue_id']}/gates"
    actual_gate_paths = sorted(p.relative_to(copy).as_posix() for p in gate_dir.rglob("*") if p.is_file())
    log.equal(g, actual_gate_paths, meta["gates_listing"], "gate listing")
    log.equal(g, sorted(os.listdir(gate_dir / "reviews")), ["approvals", "architecture-r1.json"], "reviews dir entries")
    log.equal(g, sorted(os.listdir(gate_dir / "reviews/approvals")), ["architecture-r1.json"], "approvals dir entries")
    for rel_key in ("approval_rel", "snapshot_rel", "record_rel"):
        log.check("refusal", not os.path.lexists(copy / meta[rel_key]), f"{meta['short']} output already present: {meta[rel_key]}")
    guard = copy / f"sources/{meta['issue_id']}/orchestration/v2/acceptance-revision.guard.json"
    log.check("refusal", not os.path.lexists(guard), f"{meta['short']} guard present")
    memo_dest = copy / plan["memo_dest_rel"]
    if expect_memo_absent:
        log.check("refusal", not os.path.lexists(memo_dest), "memo dest present before copy")
    else:
        memo_meta = verify_path_pin(
            memo_dest,
            {"bytes": plan["memo_source"]["bytes"], "sha256": plan["memo_source"]["sha256"]},
            "memo dest",
        )
        log.equal("refusal", memo_meta["sha256"], plan["memo_source"]["sha256"], "memo dest sha")
    prearch = verify_prearchitecture_artifacts(meta, copy, log)
    return {
        "short": meta["short"],
        "issue_id": meta["issue_id"],
        "state": {"path": meta["state_rel"], "bytes": state_meta["bytes"], "sha256": state_meta["sha256"]},
        "profile": {"path": meta["profile_rel"], "sha256": profile_meta["sha256"]},
        "candidate": {"path": meta["candidate_rel"], "bytes": cand_meta["bytes"], "sha256": cand_meta["sha256"]},
        "pdf": {"path": meta["pdf_rel"], "bytes": pdf_meta["bytes"], "sha256": pdf_meta["sha256"], "page_count": meta["page_count"]},
        "work_branch": meta["work_branch"],
        "human_gates": state["human_gates"],
        "publication_preview_provenance": None,
        "next_action": state["next_action"],
        "terminal_reason": state["terminal_reason"],
        "review_index": arch,
        "architecture_gate_files": meta["gates_listing"],
        "gate_outputs_absent_lexists": True,
        "guard_absent_lexists": True,
        "prearch": prearch,
    }


def verify_inventory_sets(plan: dict, machine: dict, copy: pathlib.Path, source: pathlib.Path, bare: pathlib.Path, log: CheckLog) -> dict:
    trees = {
        "source_worktree": walk_tree(source, True),
        "source_git": walk_tree(source / ".git", False),
        "copy_worktree": walk_tree(copy, True),
        "copy_git": walk_tree(copy / ".git", False),
        "bare": walk_tree(bare, True),
    }
    summaries = {}
    for name, tree in trees.items():
        summaries[name] = compare_tree_to_pin(name, tree, machine["inventories"][name], log)
    copy_index = copy / ".git/index"
    source_index = source / ".git/index"
    log.equal("index", sha256_file(copy_index), machine["index"]["copy"]["sha256"], "copy index sha")
    log.equal("index", copy_index.stat().st_size, machine["index"]["copy"]["bytes"], "copy index bytes")
    log.equal("index", sha256_file(source_index), machine["index"]["source"]["sha256"], "source index sha")
    log.equal("index", source_index.stat().st_size, machine["index"]["source"]["bytes"], "source index bytes")
    log.equal(
        "index",
        trees["source_worktree"]["files"],
        trees["copy_worktree"]["files"],
        "source/copy worktree file dict equal",
    )
    return {"trees": trees, "summaries": summaries, "index": {"copy": machine["index"]["copy"], "source": machine["index"]["source"]}}


def verify_post_worktree_change(
    pre_tree: dict,
    post_tree: dict,
    allowed_new: set[str],
    allowed_modified: set[str],
    log: CheckLog,
    group: str,
) -> dict:
    log.equal(group, post_tree["dirs"], pre_tree["dirs"], "directory set unchanged")
    log.equal(group, post_tree["dir_modes"], pre_tree["dir_modes"], "directory modes unchanged")
    log.equal(group, post_tree["nlink_not_1"], 0, "post nlink_not_1")
    pre_files = pre_tree["files"]
    post_files = post_tree["files"]
    log.equal(group, set(post_files), set(pre_files) | set(allowed_new), "exact file set delta")
    log.check(group, allowed_new.isdisjoint(pre_files), "new file was already present pre")
    log.check(group, allowed_modified <= set(pre_files), "modified paths not pre-existing")
    for rel in sorted(set(pre_files) - set(allowed_modified)):
        log.equal(group, post_files[rel], pre_files[rel], f"unaffected file bytes/mode {rel}")
        log.equal(group, post_tree["nodes"].get(rel), pre_tree["nodes"].get(rel), f"unaffected node metadata {rel}")
    for rel in sorted(allowed_new):
        row = post_files[rel]
        log.equal(group, row["mode"], "0o664", f"new mode {rel}")
        log.equal(group, row["nlink"], 1, f"new nlink {rel}")
        log.check(group, row["bytes"] > 0, f"new file empty {rel}")
        log.equal(group, post_tree["nodes"][rel]["kind"], "file", f"new kind {rel}")
    for rel in sorted(allowed_modified):
        log.equal(group, post_files[rel]["mode"], "0o664", f"modified mode {rel}")
        log.equal(group, post_files[rel]["nlink"], 1, f"modified nlink {rel}")
        log.check(group, post_files[rel] != pre_files[rel], f"modified path unchanged {rel}")
    for rel in sorted(allowed_new | allowed_modified):
        log.equal(group, post_tree["nodes"][rel]["kind"], "file", f"changed kind {rel}")
    return {
        "new_paths": sorted(allowed_new),
        "modified_paths": sorted(allowed_modified),
        "affected_count": len(allowed_new) + len(allowed_modified),
    }


def verify_post_git_unchanged(pre: dict, post: dict, log: CheckLog) -> dict:
    log.equal("post:git", post["copy_git"]["files"], pre["copy_git"]["files"], "copy .git files exact")
    log.equal("post:git", post["copy_git"]["dirs"], pre["copy_git"]["dirs"], "copy .git dirs exact")
    log.equal("post:git", post["copy_git"]["dir_modes"], pre["copy_git"]["dir_modes"], "copy .git dir modes exact")
    log.equal("post:git", post["copy_git"]["nodes"], pre["copy_git"]["nodes"], "copy .git node metadata exact")
    log.equal("post:git", post["copy_git"]["content_digest"], pre["copy_git"]["content_digest"], "copy .git content digest")
    log.equal("post:git", post["copy_git"]["nodes_meta_digest"], pre["copy_git"]["nodes_meta_digest"], "copy .git nodes digest")
    return {"copy_git_unchanged_exact": True, "index_sha256": pre["index"]["copy"]["sha256"]}


def canonical_utc_seconds(value: str) -> str:
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception as exc:
        raise PreflightError(f"UTC timestamp invalid: {value!r}: {exc}") from exc
    if parsed.tzinfo is None:
        raise PreflightError(f"UTC timestamp lacks timezone: {value!r}")
    return parsed.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def verify_route_post(
    plan: dict,
    meta: dict,
    copy: pathlib.Path,
    pre_state_bytes: bytes,
    pre_arch_bytes: dict[str, bytes],
    adapter_result: dict,
    log: CheckLog,
) -> dict:
    g = f"route:{meta['short']}:post"
    captured_utc = adapter_result.get("reviewed_at_captured_utc")
    log.check(g, isinstance(captured_utc, str), "adapter reviewed_at captured missing")
    captured_norm = canonical_utc_seconds(captured_utc)
    approval_path = copy / meta["approval_rel"]
    snapshot_path = copy / meta["snapshot_rel"]
    record_path = copy / meta["record_rel"]
    index_path = copy / meta["index_rel"]
    for label, p in (("approval", approval_path), ("snapshot", snapshot_path), ("record", record_path)):
        log.check(g, p.is_file() and not p.is_symlink(), f"{label} missing/symlink: {p}")
    log.equal(g, approval_path.read_bytes(), snapshot_path.read_bytes(), "snapshot equals canonical approval bytes")
    for repo_rel, pre_bytes in pre_arch_bytes.items():
        log.check(g, (copy / repo_rel).read_bytes() == pre_bytes, f"architecture preserved {repo_rel}")
    approval_meta = verify_path_pin(
        approval_path,
        {"bytes": approval_path.stat().st_size, "sha256": sha256_file(approval_path)},
        "post approval",
    )
    snapshot_meta = verify_path_pin(
        snapshot_path,
        {"bytes": snapshot_path.stat().st_size, "sha256": sha256_file(snapshot_path)},
        "post snapshot",
    )
    record_meta = verify_path_pin(
        record_path,
        {"bytes": record_path.stat().st_size, "sha256": sha256_file(record_path)},
        "post record",
    )
    index_meta = verify_path_pin(
        index_path,
        {"bytes": index_path.stat().st_size, "sha256": sha256_file(index_path)},
        "post index",
    )
    log.equal(g, snapshot_meta["sha256"], approval_meta["sha256"], "snapshot sha equals approval")
    approval = read_json_regular(approval_path, "post approval")
    expected_approval_fields = {
        "schema_version": "2.0-rc1",
        "issue_id": meta["issue_id"],
        "gate": "PUBLICATION_PREVIEW",
        "decision": "APPROVED",
        "publication_candidate_path": meta["candidate_rel"],
        "publication_candidate_sha256": meta["candidate_pin"]["sha256"],
        "pdf_path": meta["pdf_rel"],
        "pdf_sha256": meta["pdf_pin"]["sha256"],
        "page_count": meta["page_count"],
        "reviewed_by": plan["reviewed_by"],
        "reviewed_at": captured_norm,
        "review_reference": plan["review_reference"],
    }
    log.equal(g, set(approval), set(expected_approval_fields) | {"approval_id"}, "approval keys")
    for key, expected in expected_approval_fields.items():
        log.equal(g, approval.get(key), expected, f"approval.{key}")
    log.check(
        g,
        isinstance(approval.get("approval_id"), str)
        and approval["approval_id"].startswith(f"publication-preview:{meta['issue_id']}:")
        and len(approval["approval_id"]) > len(f"publication-preview:{meta['issue_id']}:"),
        "approval_id shape",
    )
    record = read_json_regular(record_path, "post record")
    expected_record_keys = {
        "schema_version",
        "review_id",
        "issue_id",
        "gate",
        "revision",
        "decision",
        "reviewed_state",
        "reviewed_artifacts",
        "reviewed_repository_commit_sha",
        "reviewed_by",
        "reviewed_at",
        "review_reference",
        "requested_changes",
        "regeneration_boundary",
        "approval",
    }
    log.equal(g, set(record), expected_record_keys, "record keys")
    expected_artifacts = [
        {"name": "publication-candidate", "path": meta["candidate_rel"], "sha256": meta["candidate_pin"]["sha256"]},
        {"name": "publication-pdf", "path": meta["pdf_rel"], "sha256": meta["pdf_pin"]["sha256"]},
    ]
    expected_record_fields = {
        "schema_version": "2.0-rc1",
        "issue_id": meta["issue_id"],
        "gate": "PUBLICATION_PREVIEW",
        "revision": 1,
        "decision": "APPROVED",
        "reviewed_state": {"path": meta["state_rel"], "sha256": sha256_bytes(pre_state_bytes)},
        "reviewed_artifacts": expected_artifacts,
        "reviewed_repository_commit_sha": plan["expected_commit_sha"],
        "reviewed_by": plan["reviewed_by"],
        "reviewed_at": captured_norm,
        "review_reference": plan["review_reference"],
        "requested_changes": None,
        "regeneration_boundary": None,
        "approval": {"path": meta["snapshot_rel"], "sha256": snapshot_meta["sha256"]},
    }
    for key, expected in expected_record_fields.items():
        log.equal(g, record.get(key), expected, f"record.{key}")
    log.check(
        g,
        isinstance(record.get("review_id"), str)
        and record["review_id"].startswith(f"review:{meta['issue_id']}:publication:r1:")
        and len(record["review_id"]) > len(f"review:{meta['issue_id']}:publication:r1:"),
        "review_id shape",
    )
    index = read_json_regular(index_path, "post index")
    log.equal(g, set(index), {"schema_version", "issue_id", "reviews"}, "index keys")
    log.equal(g, index.get("schema_version"), "2.0-rc1", "index schema_version")
    log.equal(g, index.get("issue_id"), meta["issue_id"], "index issue")
    expected_rows = list(meta["review_index_rows"]) + [{
        "gate": "PUBLICATION_PREVIEW",
        "revision": 1,
        "decision": "APPROVED",
        "record": {"path": meta["record_rel"], "sha256": record_meta["sha256"]},
    }]
    log.equal(g, index.get("reviews"), expected_rows, "index appended exact row")
    state_path = copy / meta["state_rel"]
    post_state_bytes = state_path.read_bytes()
    post_state = strict_json_object(post_state_bytes, "post State")
    pre_state = strict_json_object(pre_state_bytes, "pre State")
    allowed_state_keys = {
        "human_gates",
        "human_gate_provenance",
        "machine_checkpoints",
        "checkpoint_provenance",
        "next_action",
        "terminal_reason",
    }
    log.equal(g, set(post_state), set(pre_state), "State top-level key set unchanged")
    for key in pre_state:
        if key not in allowed_state_keys:
            log.equal(g, post_state.get(key), pre_state.get(key), f"State unchanged key {key}")
    post = plan["expected_post"]
    log.equal(g, post_state.get("lifecycle_state"), post["lifecycle_state"], "State lifecycle")
    log.equal(
        g,
        post_state.get("human_gates"),
        {"architecture_review": "approved", "publication_preview": post["human_gates.publication_preview"]},
        "State human_gates post",
    )
    gate_prov = post_state.get("human_gate_provenance", {})
    log.equal(
        g,
        gate_prov.get("architecture_review"),
        pre_state["human_gate_provenance"]["architecture_review"],
        "architecture provenance preserved",
    )
    approval_ref = {"path": meta["approval_rel"], "sha256": approval_meta["sha256"]}
    log.equal(g, gate_prov.get("publication_preview"), approval_ref, "preview human provenance")
    mc = post_state.get("machine_checkpoints", {})
    pre_mc = pre_state["machine_checkpoints"]
    log.equal(g, set(mc), set(pre_mc), "machine checkpoint key set")
    for key in pre_mc:
        if key == "publication_preview":
            log.equal(g, mc[key], post["machine_checkpoints.publication_preview"], "publication_preview checkpoint")
        else:
            log.equal(g, mc[key], pre_mc[key], f"machine checkpoint unchanged {key}")
    cp = post_state.get("checkpoint_provenance", {})
    pre_cp = pre_state["checkpoint_provenance"]
    log.equal(g, set(cp), set(pre_cp), "checkpoint provenance key set")
    for key in pre_cp:
        if key == "publication_preview":
            log.equal(g, cp[key], approval_ref, "publication_preview checkpoint provenance")
        else:
            log.equal(g, cp[key], pre_cp[key], f"checkpoint provenance unchanged {key}")
    log.equal(g, post_state.get("next_action"), post["next_action"], "State next_action")
    log.equal(g, post_state.get("terminal_reason"), post["terminal_reason"], "State terminal_reason")
    log.equal(g, post_state.get("publication_revalidation_provenance"), pre_state.get("publication_revalidation_provenance"), "revalidation pointer unchanged")
    log.check(g, not os.path.lexists(copy / f"sources/{meta['issue_id']}/orchestration/v2/acceptance-revision.guard.json"), "guard absent post")
    files = {
        "approval": {"path": meta["approval_rel"], "bytes": approval_meta["bytes"], "sha256": approval_meta["sha256"], "mode": approval_meta["mode"], "nlink": approval_meta["nlink"]},
        "snapshot": {"path": meta["snapshot_rel"], "bytes": snapshot_meta["bytes"], "sha256": snapshot_meta["sha256"], "mode": snapshot_meta["mode"], "nlink": snapshot_meta["nlink"]},
        "record": {"path": meta["record_rel"], "bytes": record_meta["bytes"], "sha256": record_meta["sha256"], "mode": record_meta["mode"], "nlink": record_meta["nlink"]},
        "index": {"path": meta["index_rel"], "bytes": index_meta["bytes"], "sha256": index_meta["sha256"], "mode": index_meta["mode"], "nlink": index_meta["nlink"]},
        "state": {"path": meta["state_rel"], "bytes": len(post_state_bytes), "sha256": sha256_bytes(post_state_bytes), "mode": mode_str(os.lstat(state_path).st_mode), "nlink": int(os.lstat(state_path).st_nlink)},
    }
    return {
        "short": meta["short"],
        "issue_id": meta["issue_id"],
        "reviewed_at": captured_norm,
        "files": files,
        "approval_id": approval["approval_id"],
        "review_id": record["review_id"],
        "reviewed_artifacts": expected_artifacts,
        "next_action": post_state["next_action"],
        "terminal_reason": post_state["terminal_reason"],
        "human_gates": post_state["human_gates"],
        "machine_checkpoints": post_state["machine_checkpoints"],
        "architecture_preserved": True,
        "snapshot_equals_approval": True,
        "review_index_appended_exact_row": True,
        "state_changed_keys_exact": sorted(allowed_state_keys),
    }


def capture_pre_context(plan: dict, machine: dict) -> dict:
    copy = WS / plan["candidate_work"]
    source = WS / plan["original_source"]
    bare = WS / plan["bare_origin"]
    trees = {
        "source_worktree": walk_tree(source, True),
        "source_git": walk_tree(source / ".git", False),
        "copy_worktree": walk_tree(copy, True),
        "copy_git": walk_tree(copy / ".git", False),
        "bare": walk_tree(bare, True),
    }
    routes = derive_route_meta(plan, machine, copy, CheckLog())
    return {
        "copy": copy,
        "source": source,
        "bare": bare,
        "trees": trees,
        "route_meta": routes,
        "pre_state_bytes": {short: (copy / m["state_rel"]).read_bytes() for short, m in routes.items()},
        "pre_arch_bytes": {
            short: {
                m["architecture_approval"]["path"]: (copy / m["architecture_approval"]["path"]).read_bytes(),
                m["approval_copy"]["path"]: (copy / m["approval_copy"]["path"]).read_bytes(),
                m["review_record"]["path"]: (copy / m["review_record"]["path"]).read_bytes(),
            }
            for short, m in routes.items()
        },
    }


def run_preflight(plan_path: pathlib.Path, expect_memo_absent: bool = True) -> tuple[dict, dict]:
    log = CheckLog()
    plan_bytes = read_regular(plan_path, "plan.json")
    plan = strict_json_object(plan_bytes, "plan.json")
    assert_plan_contract(plan)
    self_test = self_test_refusal_logic(plan, log)
    authority = verify_authority(plan, log)
    machine = load_machine(plan, log)
    key_files = verify_key_files(machine, log)
    copy = WS / plan["candidate_work"]
    source = WS / plan["original_source"]
    bare = WS / plan["bare_origin"]
    for label, root in (("candidate_work", copy), ("original_source", source), ("bare_origin", bare)):
        log.check("paths", root.is_dir() and not root.is_symlink(), f"{label} invalid: {root}")
    log.check("paths", copy.resolve() == copy, "candidate_work not resolved")
    log.check("paths", source.resolve() == source, "original_source not resolved")
    log.check("paths", bare.resolve() == bare, "bare_origin not resolved")
    cfg, route_plan = verify_config_and_route_plan(plan, copy)
    helper = verify_helper_source(plan, log)
    scripts = verify_scripts(plan, log)
    modules = verify_module_pins(plan, log, copy)
    inv = verify_inventory_sets(plan, machine, copy, source, bare, log)
    trees = inv["trees"]
    refs = verify_refs_and_head(plan, machine, copy, source, bare, log)
    objects = verify_commit_objects(plan, machine, copy, bare, log)
    isolation = verify_isolation(plan, copy, source, bare, trees, log)
    display = verify_display_and_original(plan, machine, copy, source, log)
    meta = derive_route_meta(plan, machine, copy, log)
    route_results = {}
    for route in plan["routes"]:
        route_results[route["short"]] = verify_route_pending(
            plan, meta[route["short"]], copy, log, expect_memo_absent=expect_memo_absent
        )
    paths = verify_planned_paths_absent(plan, log, expect_memo_absent=expect_memo_absent)
    memo_source = verify_path_pin(
        WS / plan["memo_source"]["rel"],
        {"bytes": plan["memo_source"]["bytes"], "sha256": plan["memo_source"]["sha256"]},
        "memo source",
    )
    summary = {
        "schema": EXPECTED_PREFLIGHT_SCHEMA,
        "verdict": "APPROVAL_PRECONDITION_PREFLIGHT_PASS",
        "generated_utc": utc(),
        "phase": "pre",
        "plan": {
            "path": str(plan_path),
            "rel": rel_to_ws(plan_path),
            "bytes": len(plan_bytes),
            "sha256": sha256_bytes(plan_bytes),
        },
        "authority_pins": authority,
        "machine": {
            "path": str(WS / plan["machine_pin"]["rel"]),
            "bytes": plan["machine_pin"]["bytes"],
            "sha256": plan["machine_pin"]["sha256"],
            "verdict": machine["verdict"],
            "machine_checks": machine["checks"],
            "key_files_verified": key_files,
        },
        "checks": log.summary(),
        "self_tests": self_test,
        "identity": {
            "expected_commit_sha": plan["expected_commit_sha"],
            "expected_parent_sha": plan["expected_parent_sha"],
            "expected_tree_oid": plan["expected_tree_oid"],
            "refs": refs,
            "objects": objects,
        },
        "inventories": inv["summaries"],
        "index": inv["index"],
        "isolation": isolation,
        "display": display,
        "routes": route_results,
        "route_meta": {
            short: {
                "issue_id": m["issue_id"],
                "work_branch": m["work_branch"],
                "timeout_sec": m["timeout_sec"],
                "state_rel": m["state_rel"],
                "candidate_rel": m["candidate_rel"],
                "pdf_rel": m["pdf_rel"],
                "approval_rel": m["approval_rel"],
                "snapshot_rel": m["snapshot_rel"],
                "record_rel": m["record_rel"],
                "index_rel": m["index_rel"],
                "expected_new_outputs": [m["approval_rel"], m["snapshot_rel"], m["record_rel"]],
                "preserved_files": [m["architecture_approval"]["path"], m["approval_copy"]["path"], m["review_record"]["path"]],
                "next_publication_preview_revision": 1,
            }
            for short, m in meta.items()
        },
        "paths": paths,
        "memo_source": {
            "rel": plan["memo_source"]["rel"],
            "bytes": memo_source["bytes"],
            "sha256": memo_source["sha256"],
            "dest_rel": plan["memo_dest_rel"],
            "dest_absent": expect_memo_absent,
        },
        "helper_source": helper,
        "scripts": scripts,
        "module_pins": modules,
        "config_pin": plan["config_pin"],
        "constraints": plan["constraints"],
        "estimate": plan["estimate"],
        "limits": [
            "no Git commands; stdlib filesystem/object-byte parsing only",
            "no project imports, real API calls or runtime writes in preflight",
            "partial/shallow history retained; no full-history or off-host claim",
            "preflight verifies stored retained bytes and pins; independent post-run check remains required",
        ],
    }
    pre_ctx = capture_pre_context(plan, machine)
    return summary, pre_ctx


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", default=str(PLAN_PATH))
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    plan_path = pathlib.Path(args.plan).resolve()
    out = pathlib.Path(args.output).resolve()
    packet = WS / "notes/rephase-1-preview-approval-20261228"
    if not (str(out).startswith(str(packet) + os.sep) or str(out).startswith("/tmp/opencode/")):
        print(f"output must be under approval packet or /tmp/opencode: {out}", file=sys.stderr)
        return 2
    try:
        summary, _ctx = run_preflight(plan_path, expect_memo_absent=True)
        ref = write_json_exclusive(out, summary)
        print(json.dumps({"status": summary["verdict"], "output": ref, "checks": summary["checks"]}, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except BaseException as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
