#!/usr/bin/env python3
"""Pure stdlib DATA preflight, predictions and post verification for isolated Freeze."""
from __future__ import annotations

import argparse
import ast
import copy
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import stat
import sys
import zlib

sys.dont_write_bytecode = True

WS = pathlib.Path(__file__).resolve().parents[3]
PREP_DIR = pathlib.Path(__file__).resolve().parent
PLAN_PATH = PREP_DIR / "plan.json"
EXPECTED_PREFLIGHT_SCHEMA = "rephase-1-freeze-weekly-02-data-preflight-v1"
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
V5_RUN_SUPERVISED_SIGNATURE = (
    "(argv, cwd, env, stdout_path, stderr_path, supervision_path, timeout_sec, grace_sec)"
)
FORBIDDEN_OLD_FUNCTIONS = (
    "s256_bytes",
    "jdigest",
    "mstr",
    "path_inside",
    "read_json_regular",
    "walk_tree",
    "verify_own_v5_blocks",
    "snapshot_state",
    "state_hashes",
    "states_equal",
    "validate_plan_confirmation",
    "validate_run_paths",
    "resolve_env",
    "verify_pin_list",
    "precondition_checks",
    "data_check",
    "real_preflight",
    "validate_stdout_spec",
    "validate_readback_binding",
    "verify_post_step",
    "raw_names",
    "write_refusal",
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
UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
FREEZE_STATIC_KEYS = (
    "schema_version",
    "issue_id",
    "status",
    "publication_candidate_path",
    "publication_candidate_sha256",
    "publication_preview_approval_path",
    "publication_preview_approval_sha256",
    "visual_review_path",
    "visual_review_sha256",
    "source_path",
    "source_sha256",
    "pdf_path",
    "pdf_sha256",
    "page_count",
)
MANIFEST_STATIC_KEYS = (
    "schema_version",
    "issue_id",
    "release_identity",
    "status",
    "freeze_record_path",
    "source_path",
    "source_sha256",
    "pdf_path",
    "pdf_sha256",
    "page_count",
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


def sha256_object(value) -> str:
    return sha256_bytes(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    )


def json_bytes(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def jdigest(obj) -> str:
    return sha256_bytes(
        json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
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


def write_json_exclusive(path: pathlib.Path, obj: dict, mode: int = 0o644) -> dict:
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    data = json_bytes(obj)
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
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
    return {"path": str(p), "bytes": len(data), "sha256": sha256_bytes(data), "mode": mode_str(mode)}


def write_bytes_exclusive_mode(path: pathlib.Path, data: bytes, mode: int) -> dict:
    p = pathlib.Path(path)
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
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
    return {"path": str(p), "bytes": len(data), "sha256": sha256_bytes(data), "mode": mode_str(mode)}


def rel_to_ws(path: pathlib.Path) -> str:
    try:
        return path.resolve().relative_to(WS.resolve()).as_posix()
    except ValueError as exc:
        raise PreflightError(f"path outside workspace: {path}") from exc


def verify_path_pin(path: pathlib.Path, spec: dict, label: str, *, allow_other_mode: bool = False) -> dict:
    p = pathlib.Path(path)
    try:
        st = os.lstat(p)
    except OSError as exc:
        raise PreflightError(f"{label} missing/unreadable: {p}: {exc}") from exc
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        raise PreflightError(f"{label} missing/symlink/nonregular: {p}")
    if int(st.st_nlink) != 1:
        raise PreflightError(f"{label} nlink != 1: {p} nlink={st.st_nlink}")
    if "mode" in spec and not allow_other_mode and mode_str(st.st_mode) != spec["mode"]:
        raise PreflightError(f"{label} mode mismatch {p}: {mode_str(st.st_mode)} != {spec['mode']}")
    data = p.read_bytes()
    if len(data) != int(spec["bytes"]):
        raise PreflightError(f"{label} bytes mismatch {p}: {len(data)} != {spec['bytes']}")
    if sha256_bytes(data) != spec["sha256"]:
        raise PreflightError(f"{label} sha256 mismatch {p}")
    return {
        "path": str(p),
        "rel": rel_to_ws(p),
        "bytes": len(data),
        "sha256": sha256_bytes(data),
        "mode": mode_str(st.st_mode),
        "nlink": int(st.st_nlink),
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
        "content_digest": jdigest({"files": files, "dirs": sorted(dirs), "dir_modes": dir_modes}),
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


def objects_summary(tree: dict) -> dict:
    subset = {
        rel: {"bytes": v["bytes"], "sha256": v["sha256"]}
        for rel, v in tree["files"].items()
        if rel.startswith("objects/")
    }
    return {
        "files": len(subset),
        "bytes": sum(v["bytes"] for v in subset.values()),
        "digest": jdigest(subset),
    }


def trees_equal(a: dict, b: dict) -> bool:
    return (
        a["files"] == b["files"]
        and a["dirs"] == b["dirs"]
        and a["dir_modes"] == b["dir_modes"]
        and a["nodes_meta_digest"] == b["nodes_meta_digest"]
    )


def verify_trees_equal(before: dict, after: dict, log: CheckLog, label: str) -> dict:
    log.equal(label, trees_equal(before, after), True, "full tree unchanged")
    return tree_summary(after)


def verify_step_delta(
    before: dict,
    after: dict,
    allowed_new: dict[str, str],
    allowed_modified: dict[str, str],
    log: CheckLog,
    label: str,
) -> dict:
    log.equal(label, after["dirs"], before["dirs"], "dirs unchanged")
    log.equal(label, after["dir_modes"], before["dir_modes"], "dir modes unchanged")
    before_files = before["files"]
    after_files = after["files"]
    expected_after = set(before_files) | set(allowed_new)
    extra = sorted(set(after_files) - expected_after)[:8]
    missing = sorted(expected_after - set(after_files))[:8]
    log.check(
        label,
        set(after_files) == expected_after,
        f"exact file path set mismatch extra={extra} missing={missing}",
    )
    log.check(label, not (set(allowed_new) & set(allowed_modified)), "new and modified sets disjoint")
    new_summary = {}
    modified_summary = {}
    for rel, mode in sorted(allowed_new.items()):
        log.check(label, rel not in before_files, f"allowed new absent before: {rel}")
        row = after_files.get(rel)
        log.check(label, isinstance(row, dict), f"allowed new present after: {rel}")
        log.equal(label, row.get("mode"), mode, f"allowed new mode {rel}")
        log.equal(label, row.get("nlink"), 1, f"allowed new nlink {rel}")
        log.check(label, row.get("bytes", 0) > 0, f"allowed new nonempty {rel}")
        new_summary[rel] = dict(row)
    for rel, mode in sorted(allowed_modified.items()):
        log.check(label, rel in before_files and rel in after_files, f"allowed modified present both: {rel}")
        before_row = before_files[rel]
        after_row = after_files[rel]
        log.equal(label, before_row.get("mode"), mode, f"allowed modified before mode {rel}")
        log.equal(label, after_row.get("mode"), mode, f"allowed modified after mode {rel}")
        log.equal(label, before_row.get("nlink"), 1, f"allowed modified before nlink {rel}")
        log.equal(label, after_row.get("nlink"), 1, f"allowed modified after nlink {rel}")
        modified_summary[rel] = {
            "before": dict(before_row),
            "after": dict(after_row),
        }
    for rel in sorted(set(before_files) - set(allowed_modified)):
        log.equal(label, after_files.get(rel), before_files[rel], f"unchanged file exact: {rel}")
    return {
        "new": new_summary,
        "modified": modified_summary,
        "deleted": [],
        "dirs_unchanged": True,
    }


def canonical_utc_seconds(value: str) -> str:
    if not isinstance(value, str) or not UTC_RE.fullmatch(value):
        raise PreflightError(f"UTC timestamp not canonical seconds: {value!r}")
    parsed = dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    if parsed.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") != value:
        raise PreflightError(f"UTC timestamp not canonical: {value!r}")
    return value


def parse_utc_seconds(value: str) -> dt.datetime:
    canonical_utc_seconds(value)
    return dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def verify_in_window(ts: str, start: str, end: str, log: CheckLog, label: str) -> None:
    t = parse_utc_seconds(ts)
    s = parse_utc_seconds(start)
    e = parse_utc_seconds(end)
    log.check(label, s <= t <= e, f"timestamp {ts} outside child window [{start}, {end}]")


def verify_helper_source(plan: dict) -> tuple[dict, dict]:
    spec = plan["helper_source"]
    helper_path = WS / spec["rel"]
    verify_path_pin(helper_path, spec, "helper source")
    raw = read_regular(helper_path, "helper source")
    text = raw.decode("utf-8")
    tree = ast.parse(text, filename=str(helper_path))
    lines = text.splitlines()
    pin_map = plan["v5_block_pins"]
    found = {}
    selected = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in pin_map:
            found[node.name] = sha256_bytes(
                "\n".join(lines[node.lineno - 1 : node.end_lineno]).encode("utf-8")
            )
            selected.append(node)
    if set(found) != set(pin_map) or set(pin_map) != set(V5_BLOCK_PINS_EXPECTED_NAMES):
        raise PreflightError(f"v5 block set mismatch: {sorted(found)}")
    for name, expected in pin_map.items():
        if found[name] != expected:
            raise PreflightError(f"v5 block hash mismatch: {name}")
    future = ast.ImportFrom(module="__future__", names=[ast.alias(name="annotations")], level=0)
    module = ast.Module(body=[future] + selected, type_ignores=[])
    ast.fix_missing_locations(module)
    namespace = {
        "__name__": "pinned_freeze_v5_blocks",
        "dt": dt,
        "hashlib": hashlib,
        "json": json,
        "os": os,
        "pathlib": pathlib,
        "signal": __import__("signal"),
        "stat": stat,
        "subprocess": __import__("subprocess"),
        "sys": sys,
        "time": __import__("time"),
        "traceback": __import__("traceback"),
    }
    exec(compile(module, str(helper_path), "exec"), namespace)
    for name in FORBIDDEN_OLD_FUNCTIONS:
        if name in namespace:
            raise PreflightError(f"forbidden old function loaded: {name}")
    run_supervised = namespace.get("run_supervised")
    if not callable(run_supervised):
        raise PreflightError("run_supervised not loaded")
    import inspect

    sig = str(inspect.signature(run_supervised))
    if sig != V5_RUN_SUPERVISED_SIGNATURE:
        raise PreflightError(f"run_supervised signature mismatch: {sig}")
    info = {
        "source_rel": spec["rel"],
        "source_bytes": len(raw),
        "source_sha256": sha256_bytes(raw),
        "v5_block_pins": dict(pin_map),
        "v5_blocks_verified": True,
        "old_runner_functions_absent": True,
        "run_supervised_signature": sig,
    }
    return namespace, info


def assert_plan_contract(plan: dict) -> None:
    if not isinstance(plan, dict):
        raise PreflightError("plan must be object")
    if plan.get("schema") != "rephase-1-freeze-weekly-02-plan-v1":
        raise PreflightError("plan schema mismatch")
    for key in (
        "workspace",
        "operation_id",
        "authority_pins",
        "reference_preparation_v2_plan",
        "candidate_work",
        "bare_origin",
        "expected_commit_sha",
        "expected_parent_sha",
        "expected_tree_oid",
        "expected_commit_content_bytes",
        "expected_commit_content_sha256",
        "helper_source",
        "v5_block_pins",
        "constraints",
        "run_dir_rel",
        "scratch_path",
        "baseline_pins",
        "baseline_sp_post",
        "source_module_pins",
        "config_pin",
        "schema_pins",
        "expected_signatures",
        "routes",
        "operations",
        "expected_final",
    ):
        if key not in plan:
            raise PreflightError(f"plan missing key: {key}")
    if plan["workspace"] != str(WS):
        raise PreflightError("plan workspace mismatch")
    c = plan["constraints"]
    if c.get("serial") is not True or c.get("nice_increment") != 10:
        raise PreflightError("constraints serial/nice mismatch")
    if c.get("rlimit_as_bytes") != 4294967296 or c.get("term_grace_sec") != 5:
        raise PreflightError("constraints rlimit/grace mismatch")
    if c.get("child_umask") != "0o002":
        raise PreflightError("constraints umask mismatch")
    if c.get("retry_allowed") is not False or c.get("cleanup_allowed") is not False:
        raise PreflightError("constraints retry/cleanup must be false")
    if c.get("network_allowed") is not False or c.get("operator_git_commands_allowed") is not False:
        raise PreflightError("constraints network/git must be false")
    if plan.get("operation_id") != "isolated-weekly-freeze-02":
        raise PreflightError("operation_id must be isolated-weekly-freeze-02")
    routes = plan["routes"]
    if [r.get("short") for r in routes] != ["W34"]:
        raise PreflightError("weekly-02 route must be W34 only")
    if [r.get("order") for r in routes] != [1]:
        raise PreflightError("route order number invalid")
    for r in routes:
        if r.get("timeout_sec") != 1200:
            raise PreflightError(f"route timeout must be 1200: {r.get('short')}")
    ops = plan["operations"]
    if [o.get("order") for o in ops] != [1, 2, 3]:
        raise PreflightError("operations order invalid")
    expected_pairs = [("W34", st) for st in ("FREEZE", "STAGE_VALIDATION", "ADVANCE")]
    if [(o.get("short"), o.get("step")) for o in ops] != expected_pairs:
        raise PreflightError("operations sequence invalid")
    for o in ops:
        if o.get("timeout_sec") != 1200:
            raise PreflightError("operation timeout must be 1200")
        argv_text = " ".join(o.get("argv_template", []))
        for forbidden in ("--recorded-at", "--implementation-sha", "--frozen-at"):
            if forbidden in argv_text:
                raise PreflightError(f"override flag forbidden in argv: {forbidden}")
    all_new = []
    for r in routes:
        np = r["new_paths"]
        for key in ("freeze_rel", "manifest_rel", "report_rel", "review_input_rel", "checkpoint_rel"):
            rel = np.get(key)
            if not isinstance(rel, str) or not rel:
                raise PreflightError(f"new path missing: {r['short']} {key}")
            all_new.append(rel)
            for seg in pathlib.Path(rel).parts:
                if seg in ("..", "") or "\\" in rel:
                    raise PreflightError(f"new path invalid: {rel}")
        if len(set(np.values())) != len(np):
            raise PreflightError(f"duplicate new path in route {r['short']}")
        expected_modes = {
            "freeze": "0o664",
            "manifest": "0o664",
            "report": "0o664",
            "review_input": "0o664",
            "checkpoint": "0o664",
            "state": "0o664",
        }
        if r.get("modes") != expected_modes:
            raise PreflightError(f"route modes mismatch: {r['short']}")
    if len(set(all_new)) != len(all_new):
        raise PreflightError("duplicate overall new path")


def verify_scripts_compiled(plan: dict, log: CheckLog) -> dict:
    out = {}
    for key in ("data_preflight", "adapter", "supervisor"):
        spec = plan["scripts"][key]
        p = WS / spec["rel"]
        verify_path_pin(p, spec, f"script {key}")
        raw = read_regular(p, f"script {key}")
        try:
            compile(raw, str(p), "exec")
        except SyntaxError as exc:
            raise PreflightError(f"script {key} compile failed: {exc}") from exc
        out[key] = {"bytes": len(raw), "sha256": sha256_bytes(raw), "compiled": True}
        log.check("scripts", True, f"script {key} pinned+compiled")
    return out


def aggregate_file_hash(root: pathlib.Path, rels: list[str]) -> str:
    digest = hashlib.sha256()
    for rel in sorted(rels):
        p = root / rel
        if not p.is_file():
            raise PreflightError(f"contract file missing: {rel}")
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        digest.update(p.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def compute_contract_identity(root: pathlib.Path, cfg: dict, research_profile: str, publication_profile: str) -> dict:
    research = cfg["research_profiles"].get(research_profile)
    publication = cfg["publication_profiles"].get(publication_profile)
    if research is None or publication is None:
        raise PreflightError("unknown profile for contract identity")
    pipeline_files = list(cfg["contract_files"]["pipeline"])
    pipeline_files.extend(
        [
            "config/survey-production-v2.json",
            "schemas/survey-production-profile.schema.json",
            "schemas/survey-production-state.schema.json",
        ]
    )
    return {
        "pipeline_contract_version": cfg["pipeline_contract_version"],
        "pipeline_contract_sha256": aggregate_file_hash(root, pipeline_files),
        "quality_contract_version": cfg["quality_contract_version"],
        "quality_contract_sha256": aggregate_file_hash(root, cfg["contract_files"]["quality"]),
        "research_profile_version": research["version"],
        "research_profile_sha256": sha256_object({"name": research_profile, "contract": research}),
        "publication_profile_version": publication["version"],
        "publication_profile_sha256": sha256_object({"name": publication_profile, "contract": publication}),
    }


def derive_release_identity(profile: dict) -> dict:
    survey_root = (profile.get("paths") or {}).get("survey_root")
    if not isinstance(survey_root, str) or not survey_root.strip():
        raise PreflightError("profile survey_root missing")
    slug = pathlib.Path(survey_root).name
    if not slug or slug in (".", "..") or "/" in slug or "\\" in slug:
        raise PreflightError("profile survey_root slug invalid")
    pp = profile.get("publication_profile")
    if pp == "WEEKLY_MAGAZINE":
        identity = f"weekly/{slug}"
    elif pp == "LONGFORM_SPECIAL":
        identity = f"special/{slug}"
    else:
        raise PreflightError(f"unsupported publication_profile: {pp}")
    return {"survey_root": survey_root, "slug": slug, "publication_profile": pp, "release_identity": identity}


def verify_route_inputs(
    plan: dict,
    route: dict,
    copy: pathlib.Path,
    log: CheckLog,
    *,
    check_targets_absent: bool,
    index_bytes: bytes | None = None,
) -> dict:
    short = route["short"]
    state_raw = read_regular(copy / route["state_rel"], f"{short} Production State")
    state = strict_json_object(state_raw, f"{short} Production State")
    log.equal(f"route:{short}:state", len(state_raw), route["state_bytes"], "state bytes")
    log.equal(f"route:{short}:state", sha256_bytes(state_raw), route["state_sha256"], "state sha256")
    log.equal(f"route:{short}:state", mode_str(os.lstat(copy / route["state_rel"]).st_mode), "0o664", "state mode")
    controls = route["pre_state_controls"]
    log.equal(f"route:{short}:state", state.get("lifecycle_state"), "RELEASE_CANDIDATE", "lifecycle")
    log.equal(f"route:{short}:state", state.get("next_action"), "stage:freeze", "next_action")
    log.equal(f"route:{short}:state", state.get("terminal_reason"), None, "terminal_reason")
    log.equal(f"route:{short}:state", state.get("human_gates"), controls["human_gates"], "human gates")
    log.equal(f"route:{short}:state", state.get("machine_checkpoints"), controls["machine_checkpoints"], "machine checkpoints")
    log.equal(f"route:{short}:state", "publication_revalidation_provenance" in state, False, "no revalidation pointer key")
    log.equal(f"route:{short}:state", state.get("issue_id"), route["issue_id"], "issue id")
    log.equal(f"route:{short}:state", state.get("research_profile"), route["research_profile"], "research profile")
    log.equal(f"route:{short}:state", state.get("publication_profile"), route["publication_profile"], "publication profile")
    log.equal(f"route:{short}:state", state.get("profile"), {"path": route["profile_rel"], "sha256": route["profile_sha256"]}, "state profile ref")
    log.equal(f"route:{short}:state", state.get("contract"), route["contract"], "state contract")
    log.equal(f"route:{short}:state", state.get("implementation", {}).get("repository_commit_sha"), route["implementation_historical"], "historical implementation")
    log.equal(f"route:{short}:state", state.get("history"), controls["history"], "state history exact")
    log.equal(f"route:{short}:state", len(state.get("history", [])), 9, "state history rows")
    log.equal(f"route:{short}:state", state.get("exception_gate"), {"status": "inactive", "reason": None}, "exception gate inactive")
    prov = state.get("checkpoint_provenance", {})
    log.equal(f"route:{short}:state", prov.get("freeze"), None, "freeze provenance pending")
    log.equal(f"route:{short}:state", prov.get("release"), None, "release provenance pending")
    log.equal(
        f"route:{short}:state",
        prov.get("publication_preview"),
        {"path": route["approval_rel"], "sha256": route["approval_sha256"]},
        "publication preview provenance",
    )
    triplet = [prov.get(k) for k in ("evidence", "materiality", "completeness")]
    expected_prearch_ref = {"path": route["prearch_record_rel"], "sha256": route["prearch_record_sha256"]}
    log.equal(f"route:{short}:prearch", triplet, [expected_prearch_ref] * 3, "prearch triplet same record")
    log.equal(
        f"route:{short}:state",
        prov.get("validation"),
        route["validation_provenance"],
        "validation provenance",
    )
    log.check(
        f"route:{short}:state",
        prov.get("validation", {}).get("path") != route["prior_validation_checkpoint_rel"],
        "validation provenance does not point at empty-checkpoints VALIDATED_DRAFT CP",
    )
    log.equal(
        f"route:{short}:state",
        state.get("human_gate_provenance", {}).get("publication_preview"),
        {"path": route["approval_rel"], "sha256": route["approval_sha256"]},
        "human gate publication preview",
    )
    log.equal(
        f"route:{short}:state",
        state.get("human_gate_provenance", {}).get("architecture_review"),
        {"path": route["architecture_approval_rel"], "sha256": route["architecture_approval_sha256"]},
        "human gate architecture review",
    )

    profile_raw = read_regular(copy / route["profile_rel"], f"{short} Profile")
    log.equal(f"route:{short}:profile", len(profile_raw), route["profile_bytes"], "profile bytes")
    log.equal(f"route:{short}:profile", sha256_bytes(profile_raw), route["profile_sha256"], "profile sha256")
    profile = strict_json_object(profile_raw, f"{short} Profile")
    log.equal(f"route:{short}:profile", profile.get("issue_id"), route["issue_id"], "profile issue")
    log.equal(f"route:{short}:profile", profile.get("research_profile"), route["research_profile"], "profile research")
    log.equal(f"route:{short}:profile", profile.get("publication_profile"), route["publication_profile"], "profile publication")
    ident = derive_release_identity(profile)
    log.equal(f"route:{short}:profile", ident, route["profile_identity"], "profile-derived identity")
    log.equal(f"route:{short}:profile", ident["release_identity"], route["release_identity"], "release identity")
    log.equal(f"route:{short}:profile", (profile.get("paths") or {}).get("source_root"), route["source_root"], "profile source_root")

    cfg = read_json_regular(copy / plan["config_pin"]["rel"], "config")
    computed_contract = compute_contract_identity(copy, cfg, route["research_profile"], route["publication_profile"])
    log.equal(f"route:{short}:contract", computed_contract, route["contract"], "computed contract matches state")
    log.equal(f"route:{short}:contract", state.get("contract"), computed_contract, "state contract matches current files")

    # Candidate
    candidate_raw = read_regular(copy / route["candidate_rel"], f"{short} Candidate")
    log.equal(f"route:{short}:candidate", len(candidate_raw), route["candidate_bytes"], "candidate bytes")
    log.equal(f"route:{short}:candidate", sha256_bytes(candidate_raw), route["candidate_sha256"], "candidate sha256")
    candidate = strict_json_object(candidate_raw, f"{short} Candidate")
    log.equal(f"route:{short}:candidate", "renewal_source_proof_ref" in candidate, False, "no renewal proof ref")
    log.equal(f"route:{short}:candidate", candidate.get("issue_id"), route["issue_id"], "candidate issue")
    log.equal(f"route:{short}:candidate", candidate.get("publication_profile"), route["publication_profile"], "candidate profile")
    log.equal(f"route:{short}:candidate", candidate.get("status"), "READY_FOR_PUBLICATION_PREVIEW", "candidate status")
    digest_fields = (
        "schema_version",
        "issue_id",
        "publication_profile",
        "status",
        "reader_manuscript",
        "source",
        "pdf",
        "quality_bundle",
        "semantic_review",
        "visual_review",
    )
    log.equal(f"route:{short}:candidate", set(digest_fields) <= set(candidate), True, "candidate digest fields present")
    base = {k: candidate[k] for k in digest_fields}
    log.equal(f"route:{short}:candidate", sha256_object(base), candidate.get("candidate_sha256"), "candidate internal digest recompute")
    log.equal(f"route:{short}:candidate", candidate.get("candidate_sha256"), route["candidate_internal_digest"], "candidate internal digest pin")
    linked = {
        "reader_manuscript": (route["reader_manuscript_rel"], route["reader_manuscript_sha256"], route["reader_manuscript_bytes"]),
        "source": (route["source_rel"], route["source_sha256"], route["source_bytes"]),
        "quality_bundle": (route["quality_bundle_rel"], route["quality_bundle_sha256"], route["quality_bundle_bytes"]),
        "semantic_review": (route["semantic_review_rel"], route["semantic_review_sha256"], route["semantic_review_bytes"]),
        "visual_review": (route["visual_review_rel"], route["visual_review_sha256"], route["visual_review_bytes"]),
    }
    for name, (rel, sha, nbytes) in linked.items():
        ref = candidate.get(name)
        log.equal(f"route:{short}:candidate", isinstance(ref, dict) and set(ref) == {"path", "sha256", "byte_count"}, True, f"{name} ref shape")
        log.equal(f"route:{short}:candidate", ref.get("path"), rel, f"{name} path")
        log.equal(f"route:{short}:candidate", ref.get("sha256"), sha, f"{name} sha")
        log.equal(f"route:{short}:candidate", ref.get("byte_count"), nbytes, f"{name} bytes")
        data = read_regular(copy / rel, f"{short} {name}")
        log.equal(f"route:{short}:candidate", len(data), nbytes, f"{name} file bytes")
        log.equal(f"route:{short}:candidate", sha256_bytes(data), sha, f"{name} file sha")
    pdf = candidate.get("pdf")
    log.equal(f"route:{short}:candidate", isinstance(pdf, dict) and pdf.get("storage"), "REPOSITORY_FILE", "pdf storage")
    log.equal(f"route:{short}:candidate", pdf.get("path"), route["pdf_rel"], "pdf path")
    log.equal(f"route:{short}:candidate", pdf.get("sha256"), route["pdf_sha256"], "pdf sha")
    log.equal(f"route:{short}:candidate", pdf.get("byte_count"), route["pdf_bytes"], "pdf bytes")
    log.equal(f"route:{short}:candidate", pdf.get("page_count"), route["pdf_page_count"], "pdf pages")
    log.equal(f"route:{short}:candidate", pdf.get("actions_artifact"), None, "pdf no actions artifact")
    pdf_data = read_regular(copy / route["pdf_rel"], f"{short} PDF")
    log.equal(f"route:{short}:candidate", len(pdf_data), route["pdf_bytes"], "pdf file bytes")
    log.equal(f"route:{short}:candidate", sha256_bytes(pdf_data), route["pdf_sha256"], "pdf file sha")
    log.equal(f"route:{short}:candidate", candidate.get("source", {}).get("path"), route["source_rel"], "source candidate path")
    log.equal(f"route:{short}:candidate", candidate.get("source", {}).get("sha256"), route["source_sha256"], "source candidate sha")
    bundle_doc = strict_json_object(read_regular(copy / route["quality_bundle_rel"], f"{short} quality bundle"), "quality bundle")
    log.equal(
        f"route:{short}:candidate",
        bundle_doc.get("production_profile"),
        {"path": route["profile_rel"], "sha256": route["profile_sha256"]},
        "bundle production profile pin",
    )
    log.equal(f"route:{short}:candidate", bundle_doc.get("issue_id"), route["issue_id"], "bundle issue id")
    log.equal(f"route:{short}:candidate", bundle_doc.get("publication_profile"), route["publication_profile"], "bundle publication profile")

    # Approval and records
    approval_raw = read_regular(copy / route["approval_rel"], f"{short} Approval")
    log.equal(f"route:{short}:approval", len(approval_raw), route["approval_bytes"], "approval bytes")
    log.equal(f"route:{short}:approval", sha256_bytes(approval_raw), route["approval_sha256"], "approval sha")
    approval = strict_json_object(approval_raw, f"{short} Approval")
    log.equal(
        f"route:{short}:approval",
        set(approval),
        {
            "schema_version",
            "approval_id",
            "issue_id",
            "gate",
            "decision",
            "publication_candidate_path",
            "publication_candidate_sha256",
            "pdf_path",
            "pdf_sha256",
            "page_count",
            "reviewed_by",
            "reviewed_at",
            "review_reference",
        },
        "approval keys",
    )
    log.equal(f"route:{short}:approval", approval.get("schema_version"), "2.0-rc1", "approval schema")
    log.equal(f"route:{short}:approval", approval.get("issue_id"), route["issue_id"], "approval issue")
    log.equal(f"route:{short}:approval", approval.get("gate"), "PUBLICATION_PREVIEW", "approval gate")
    log.equal(f"route:{short}:approval", approval.get("decision"), "APPROVED", "approval decision")
    log.equal(f"route:{short}:approval", approval.get("approval_id"), route["approval_id"], "approval id")
    log.equal(f"route:{short}:approval", approval.get("publication_candidate_path"), route["candidate_rel"], "approval candidate path")
    log.equal(f"route:{short}:approval", approval.get("publication_candidate_sha256"), route["candidate_sha256"], "approval candidate sha")
    log.equal(f"route:{short}:approval", approval.get("pdf_path"), route["pdf_rel"], "approval pdf path")
    log.equal(f"route:{short}:approval", approval.get("pdf_sha256"), route["pdf_sha256"], "approval pdf sha")
    log.equal(f"route:{short}:approval", approval.get("page_count"), route["pdf_page_count"], "approval pdf pages")
    log.equal(f"route:{short}:approval", approval.get("review_reference"), route["memo_rel"], "approval memo ref")
    log.equal(f"route:{short}:approval", approval.get("reviewed_by"), "Human Owner (chat approval)", "approval reviewed_by")
    snapshot_raw = read_regular(copy / route["snapshot_rel"], f"{short} approval snapshot")
    log.equal(f"route:{short}:approval", snapshot_raw, approval_raw, "approval snapshot bytes equal")
    log.equal(f"route:{short}:approval", sha256_bytes(snapshot_raw), route["snapshot_sha256"], "snapshot sha")

    review_raw = read_regular(copy / route["review_record_rel"], f"{short} review record")
    log.equal(f"route:{short}:review", len(review_raw), route["review_record_bytes"], "review record bytes")
    log.equal(f"route:{short}:review", sha256_bytes(review_raw), route["review_record_sha256"], "review record sha")
    review = strict_json_object(review_raw, f"{short} review record")
    log.equal(f"route:{short}:review", review.get("issue_id"), route["issue_id"], "review issue")
    log.equal(f"route:{short}:review", review.get("gate"), "PUBLICATION_PREVIEW", "review gate")
    log.equal(f"route:{short}:review", review.get("revision"), 1, "review revision")
    log.equal(f"route:{short}:review", review.get("decision"), "APPROVED", "review decision")
    log.equal(f"route:{short}:review", review.get("reviewed_state"), {"path": route["state_rel"], "sha256": route["reviewed_parent_state_sha256"]}, "review prior state")
    log.equal(f"route:{short}:review", review.get("reviewed_repository_commit_sha"), plan["expected_parent_sha"], "reviewed commit")
    log.equal(f"route:{short}:review", review.get("review_reference"), route["memo_rel"], "review memo")
    log.equal(f"route:{short}:review", review.get("reviewed_by"), "Human Owner (chat approval)", "review by")
    log.equal(
        f"route:{short}:review",
        review.get("approval"),
        {"path": route["snapshot_rel"], "sha256": route["approval_sha256"]},
        "review approval ref",
    )
    log.equal(
        f"route:{short}:review",
        sorted([(r.get("name"), r.get("path"), r.get("sha256")) for r in review.get("reviewed_artifacts", [])]),
        sorted(
            [
                ("publication-candidate", route["candidate_rel"], route["candidate_sha256"]),
                ("publication-pdf", route["pdf_rel"], route["pdf_sha256"]),
            ]
        ),
        "review artifacts exact",
    )
    index_raw = read_regular(copy / route["review_index_rel"], f"{short} review index")
    log.equal(f"route:{short}:review", len(index_raw), route["review_index_bytes"], "review index bytes")
    log.equal(f"route:{short}:review", sha256_bytes(index_raw), route["review_index_sha256"], "review index sha")
    index = strict_json_object(index_raw, f"{short} review index")
    log.equal(
        f"route:{short}:review",
        index.get("reviews"),
        [
            {
                "gate": "ARCHITECTURE_REVIEW",
                "revision": 1,
                "decision": "APPROVED",
                "record": {"path": route["architecture_review_record_rel"], "sha256": route["architecture_review_record_sha256"]},
            },
            {
                "gate": "PUBLICATION_PREVIEW",
                "revision": 1,
                "decision": "APPROVED",
                "record": {"path": route["review_record_rel"], "sha256": route["review_record_sha256"]},
            },
        ],
        "review index exact",
    )
    for rel, sha, nbytes, label in (
        (route["architecture_approval_rel"], route["architecture_approval_sha256"], route["architecture_approval_bytes"], "architecture approval"),
        (route["architecture_review_record_rel"], route["architecture_review_record_sha256"], route["architecture_review_record_bytes"], "architecture review record"),
        (route["memo_rel"], route["memo_sha256"], route["memo_bytes"], "decision memo"),
    ):
        data = read_regular(copy / rel, f"{short} {label}")
        log.equal(f"route:{short}:authority", len(data), nbytes, f"{label} bytes")
        log.equal(f"route:{short}:authority", sha256_bytes(data), sha, f"{label} sha")

    # PREARCH record + completion
    pre_raw = read_regular(copy / route["prearch_record_rel"], f"{short} PREARCH record")
    log.equal(f"route:{short}:prearch", len(pre_raw), route["prearch_record_bytes"], "prearch record bytes")
    log.equal(f"route:{short}:prearch", sha256_bytes(pre_raw), route["prearch_record_sha256"], "prearch record sha")
    record = strict_json_object(pre_raw, f"{short} PREARCH record")
    log.equal(f"route:{short}:prearch", record.get("kind"), "PREARCHITECTURE_ACCEPTANCE_SUPERSESSION_V1", "prearch kind")
    log.equal(f"route:{short}:prearch", record.get("issue_id"), route["issue_id"], "prearch issue")
    self_digest = sha256_object({k: v for k, v in record.items() if k != "supersession_checkpoint_sha256"})
    log.equal(f"route:{short}:prearch", record.get("supersession_checkpoint_sha256"), self_digest, "prearch self digest")
    for row in record.get("artifacts", []):
        data = read_regular(copy / row["path"], f"{short} prearch artifact {row['name']}")
        log.equal(f"route:{short}:prearch", sha256_bytes(data), row["sha256"], f"prearch artifact {row['name']}")
    completion_raw = read_regular(copy / route["prearch_completion_rel"], f"{short} completion")
    log.equal(f"route:{short}:prearch", len(completion_raw), route["prearch_completion_bytes"], "completion bytes")
    log.equal(f"route:{short}:prearch", sha256_bytes(completion_raw), route["prearch_completion_sha256"], "completion sha")
    completion = strict_json_object(completion_raw, f"{short} completion")
    log.equal(f"route:{short}:prearch", completion.get("issue_id"), route["issue_id"], "completion issue")
    log.equal(
        f"route:{short}:prearch",
        completion.get("checkpoint"),
        {
            "path": route["prearch_record_rel"],
            "sha256": route["prearch_record_sha256"],
            "byte_count": route["prearch_record_bytes"],
        },
        "completion binds checkpoint",
    )

    # Prior validation checkpoint facts (checkpoints: [])
    prior_raw = read_regular(copy / route["prior_validation_checkpoint_rel"], f"{short} VALIDATED_DRAFT checkpoint")
    log.equal(f"route:{short}:prior", len(prior_raw), route["prior_validation_checkpoint_bytes"], "prior checkpoint bytes")
    log.equal(f"route:{short}:prior", sha256_bytes(prior_raw), route["prior_validation_checkpoint_sha256"], "prior checkpoint sha")
    prior = strict_json_object(prior_raw, f"{short} VALIDATED_DRAFT checkpoint")
    log.equal(f"route:{short}:prior", prior.get("checkpoints"), [], "prior CP checkpoints empty")
    log.equal(
        f"route:{short}:prior",
        prior.get("artifacts"),
        [{"name": "publication-candidate", "path": route["candidate_rel"], "sha256": route["candidate_sha256"]}],
        "prior CP candidate artifact",
    )
    log.equal(f"route:{short}:prior", prior.get("from_state"), "VALIDATED_DRAFT", "prior CP from_state")
    log.equal(f"route:{short}:prior", prior.get("to_state"), "RELEASE_CANDIDATE", "prior CP to_state")
    log.check(
        f"route:{short}:prior",
        route["prior_validation_checkpoint_rel"] != state["checkpoint_provenance"]["validation"]["path"],
        "validation provenance not pointing at empty-checkpoint CP",
    )

    guard_path = copy / route["guard_rel"]
    log.equal(f"route:{short}:guard", os.path.lexists(guard_path), False, "DM022 guard absent")
    for key in ("freeze_rel", "manifest_rel", "report_rel", "review_input_rel", "checkpoint_rel"):
        rel = route["new_paths"][key]
        cursor = copy.resolve()
        for part in pathlib.Path(rel).parent.parts:
            cursor = cursor / part
            try:
                st = os.lstat(cursor)
            except OSError as exc:
                raise PreflightError(f"target parent missing: {short} {key} {cursor}: {exc}") from exc
            log.equal(
                f"route:{short}:parents",
                stat.S_ISDIR(st.st_mode) and not stat.S_ISLNK(st.st_mode),
                True,
                f"existing non-symlink parent dir {cursor}",
            )

    if check_targets_absent:
        for key in ("freeze_rel", "manifest_rel", "report_rel", "review_input_rel", "checkpoint_rel"):
            rel = route["new_paths"][key]
            log.equal(f"route:{short}:absent", os.path.lexists(copy / rel), False, f"target absent worktree: {rel}")
            if index_bytes is not None:
                log.equal(f"route:{short}:absent", rel.encode("utf-8") in index_bytes, False, f"target absent index: {rel}")
        for rel in route.get("absent_release_paths", []):
            log.equal(f"route:{short}:absent", os.path.lexists(copy / rel), False, f"absent release/freeze path: {rel}")
            if index_bytes is not None:
                log.equal(f"route:{short}:absent", rel.encode("utf-8") in index_bytes, False, f"absent release/freeze index: {rel}")
    return {
        "state": state,
        "state_raw": state_raw,
        "profile": profile,
        "identity": ident,
        "candidate": candidate,
        "approval": approval,
        "review_record": review,
        "review_index": index,
        "prior_checkpoint": prior,
        "prearch_record": record,
        "completion": completion,
    }


def verify_route_protected_files(plan: dict, route: dict, copy: pathlib.Path, log: CheckLog) -> dict:
    short = route["short"]
    pins = (
        ("profile", route["profile_rel"], route["profile_bytes"], route["profile_sha256"]),
        ("candidate", route["candidate_rel"], route["candidate_bytes"], route["candidate_sha256"]),
        ("approval", route["approval_rel"], route["approval_bytes"], route["approval_sha256"]),
        ("approval_snapshot", route["snapshot_rel"], route["snapshot_bytes"], route["snapshot_sha256"]),
        ("review_record", route["review_record_rel"], route["review_record_bytes"], route["review_record_sha256"]),
        ("review_index", route["review_index_rel"], route["review_index_bytes"], route["review_index_sha256"]),
        ("architecture_approval", route["architecture_approval_rel"], route["architecture_approval_bytes"], route["architecture_approval_sha256"]),
        ("architecture_review_record", route["architecture_review_record_rel"], route["architecture_review_record_bytes"], route["architecture_review_record_sha256"]),
        ("decision_memo", route["memo_rel"], route["memo_bytes"], route["memo_sha256"]),
        ("source", route["source_rel"], route["source_bytes"], route["source_sha256"]),
        ("pdf", route["pdf_rel"], route["pdf_bytes"], route["pdf_sha256"]),
        ("visual_review", route["visual_review_rel"], route["visual_review_bytes"], route["visual_review_sha256"]),
        ("reader_manuscript", route["reader_manuscript_rel"], route["reader_manuscript_bytes"], route["reader_manuscript_sha256"]),
        ("quality_bundle", route["quality_bundle_rel"], route["quality_bundle_bytes"], route["quality_bundle_sha256"]),
        ("semantic_review", route["semantic_review_rel"], route["semantic_review_bytes"], route["semantic_review_sha256"]),
        ("prearch_record", route["prearch_record_rel"], route["prearch_record_bytes"], route["prearch_record_sha256"]),
        ("prearch_completion", route["prearch_completion_rel"], route["prearch_completion_bytes"], route["prearch_completion_sha256"]),
        ("prior_validation_checkpoint", route["prior_validation_checkpoint_rel"], route["prior_validation_checkpoint_bytes"], route["prior_validation_checkpoint_sha256"]),
    )
    checked = {}
    for label, rel, nbytes, sha in pins:
        data = read_regular(copy / rel, f"{short} {label}")
        log.equal(f"protected:{short}", len(data), nbytes, f"{label} bytes")
        log.equal(f"protected:{short}", sha256_bytes(data), sha, f"{label} sha")
        checked[label] = {"rel": rel, "bytes": nbytes, "sha256": sha}
    rec = strict_json_object(read_regular(copy / route["prearch_record_rel"], f"{short} prearch record"), "prearch record")
    for row in rec.get("artifacts", []):
        data = read_regular(copy / row["path"], f"{short} prearch artifact {row['name']}")
        log.equal(f"protected:{short}", sha256_bytes(data), row["sha256"], f"prearch artifact {row['name']} sha")
        checked[f"prearch_artifact:{row['name']}"] = {"rel": row["path"], "sha256": row["sha256"]}
    log.equal(f"protected:{short}", os.path.lexists(copy / route["guard_rel"]), False, "guard absent")
    return {"checked": len(checked), "pins": checked}


def verify_baseline(plan: dict, log: CheckLog) -> dict:
    copy = WS / plan["candidate_work"]
    bare = WS / plan["bare_origin"]
    bp = plan["baseline_pins"]
    worktree = walk_tree(copy, True)
    copy_git = walk_tree(copy / ".git", False)
    bare_tree = walk_tree(bare, False)
    compare_tree_to_pin("candidate_worktree", worktree, bp["candidate_worktree"], log)
    compare_tree_to_pin("candidate_git", copy_git, bp["candidate_git"], log)
    compare_tree_to_pin("bare", bare_tree, bp["bare"], log)
    co = objects_summary(copy_git)
    bo = objects_summary(bare_tree)
    log.equal("inventory:copy_objects", co["files"], bp["candidate_objects"]["files"], "copy objects files")
    log.equal("inventory:copy_objects", co["bytes"], bp["candidate_objects"]["bytes"], "copy objects bytes")
    log.equal("inventory:copy_objects", co["digest"], bp["candidate_objects"]["digest"], "copy objects digest")
    log.equal("inventory:bare_objects", bo["files"], bp["bare_objects"]["files"], "bare objects files")
    log.equal("inventory:bare_objects", bo["bytes"], bp["bare_objects"]["bytes"], "bare objects bytes")
    log.equal("inventory:bare_objects", bo["digest"], bp["bare_objects"]["digest"], "bare objects digest")
    index_raw = read_regular(copy / ".git" / "index", "index")
    log.equal("index", len(index_raw), bp["index"]["bytes"], "index bytes")
    log.equal("index", sha256_bytes(index_raw), bp["index"]["sha256"], "index sha256")
    # refs/head via plain file reads (no git commands)
    rp = bp["refs"]
    log.equal("refs", read_regular(copy / ".git" / "HEAD", "copy HEAD").decode().strip(), rp["copy_head"], "copy HEAD")
    log.equal("refs", read_regular(bare / "HEAD", "bare HEAD").decode().strip(), rp["bare_head"], "bare HEAD")
    for rel, key in (
        ("refs/heads/weekly/2026-W34-v2-work", "copy_local_weekly"),
        ("refs/heads/special/efficient-llm-2026-work", "copy_local_special"),
        ("refs/remotes/origin/weekly/2026-W34-v2-work", "copy_tracking_weekly"),
        ("refs/remotes/origin/special/efficient-llm-2026-work", "copy_tracking_special"),
        ("refs/heads/codex/rephase-candidate-recovery", "copy_recovery"),
        ("shallow", "shallow_copy"),
    ):
        if key in rp:
            log.equal("refs", read_regular(copy / ".git" / rel, f"copy {rel}").decode().strip(), rp[key], f"copy {rel}")
    for rel, key in (
        ("refs/heads/weekly/2026-W34-v2-work", "bare_weekly"),
        ("refs/heads/special/efficient-llm-2026-work", "bare_special"),
        ("refs/heads/retained-source/deaa", "bare_retained_source_deaa"),
        ("refs/heads/codex/rephase-candidate-recovery", "bare_recovery"),
        ("shallow", "shallow_bare"),
    ):
        if key in rp:
            log.equal("refs", read_regular(bare / rel, f"bare {rel}").decode().strip(), rp[key], f"bare {rel}")
    for store, label in ((copy / ".git", "copy"), (bare, "bare")):
        for rel in ("packed-refs", "index.lock", "objects/info/alternates", "commondir"):
            log.equal("isolation", os.path.lexists(store / rel), False, f"{label} lacks {rel}")
        tags_dir = store / "refs" / "tags"
        if os.path.lexists(tags_dir):
            log.equal("isolation", tags_dir.is_dir() and not tags_dir.is_symlink() and len(list(os.scandir(tags_dir))) == 0, True, f"{label} refs/tags empty")
        else:
            log.check("isolation", True, f"{label} refs/tags absent")
    iso = bp.get("isolation_pins", {})
    for item in iso:
        store = copy if item["store"] == "copy" else bare
        verify_path_pin(store / item["rel"], item, f"isolation {item['store']}:{item['rel']}")
    # loose result commit object in both stores (zlib sha1 + content pin)
    for store, label in ((copy / ".git", "copy"), (bare, "bare")):
        obj_path = store / "objects" / plan["expected_commit_sha"][:2] / plan["expected_commit_sha"][2:]
        raw = read_regular(obj_path, f"{label} result commit object")
        obj = zlib.decompress(raw)
        header, body = obj.split(b"\0", 1)
        log.equal("objects", header, f"commit {len(body)}".encode(), f"{label} commit header")
        log.equal("objects", hashlib.sha1(obj).hexdigest(), plan["expected_commit_sha"], f"{label} commit oid")
        log.equal("objects", len(body), plan["expected_commit_content_bytes"], f"{label} commit content bytes")
        log.equal("objects", sha256_bytes(body), plan["expected_commit_content_sha256"], f"{label} commit content sha")
        text = body.decode("utf-8")
        log.equal("objects", f"tree {plan['expected_tree_oid']}" in text.splitlines()[:3], True, f"{label} commit tree line")
        log.equal("objects", f"parent {plan['expected_parent_sha']}" in text.splitlines()[:3], True, f"{label} commit parent line")
    log.equal("isolation", copy.resolve() != bare.resolve() and (copy / ".git").resolve() != bare.resolve(), True, "distinct copy/bare realpaths")
    cst = os.stat(copy / ".git" / "objects")
    bst = os.stat(bare / "objects")
    log.equal("isolation", (cst.st_dev, cst.st_ino) != (bst.st_dev, bst.st_ino), True, "distinct object directories/inodes")
    return {
        "copy": copy,
        "bare": bare,
        "worktree": worktree,
        "copy_git": copy_git,
        "bare_tree": bare_tree,
        "index_bytes": index_raw,
    }


def _func_def(tree: ast.Module, name: str) -> ast.FunctionDef | None:
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node
    return None


def _calls_in(node: ast.AST, name: str) -> int:
    count = 0
    for sub in ast.walk(node):
        if isinstance(sub, ast.Call):
            fn = sub.func
            if isinstance(fn, ast.Name) and fn.id == name:
                count += 1
            elif isinstance(fn, ast.Attribute) and fn.attr == name:
                count += 1
    return count


def _attr_calls_in(node: ast.AST) -> list[str]:
    out = []
    for sub in ast.walk(node):
        if isinstance(sub, ast.Call):
            fn = sub.func
            if isinstance(fn, ast.Attribute):
                out.append(fn.attr)
            elif isinstance(fn, ast.Name):
                out.append(fn.id)
    return out


def _param_names(node: ast.FunctionDef) -> list[str]:
    return [a.arg for a in node.args.posonlyargs + node.args.args + node.args.kwonlyargs]


def _dict_literal_keys(node: ast.AST) -> list[str] | None:
    if isinstance(node, ast.Dict):
        return [k.value for k in node.keys if isinstance(k, ast.Constant) and isinstance(k.value, str)]
    return None


def verify_source_constraints(plan: dict, copy: pathlib.Path, log: CheckLog) -> dict:
    facts: dict = {}
    pub_path = copy / "scripts/survey_publication_v2.py"
    prof_path = copy / "scripts/survey_profiled_freeze_v2.py"
    stage_path = copy / "scripts/survey_stage_validation_v2.py"
    agent_path = copy / "scripts/survey_agent_control_v2.py"
    low_path = copy / "scripts/survey_research_authority_v2.py"
    pub_src = pub_path.read_text()
    pub_tree = ast.parse(pub_src)
    prof_tree = ast.parse(prof_path.read_text())
    stage_tree = ast.parse(stage_path.read_text())
    agent_tree = ast.parse(agent_path.read_text())
    low_src = low_path.read_text()

    bf = _func_def(pub_tree, "build_freeze")
    log.check("source:publication", bf is not None, "build_freeze exists")
    log.equal("source:publication", _param_names(bf), ["repo_root", "candidate_path", "approval_path", "frozen_at", "freeze_path", "release_manifest_path"], "build_freeze params")
    log.equal("source:publication", len(bf.args.defaults) + len(bf.args.kw_defaults), 0, "build_freeze no defaults")
    log.equal("source:publication", _calls_in(bf, "_dm022_require_ready"), 2, "build_freeze two readiness calls")
    for name in ("_prepare_freeze_inputs", "_preflight_freeze_pair", "_install_freeze_pair", "validate_release_manifest", "profile_release_identity"):
        log.check("source:publication", _calls_in(bf, name) >= 1, f"build_freeze calls {name}")
    log.equal("source:publication", _calls_in(bf, "subprocess"), 0, "build_freeze no subprocess")
    log.equal("source:publication", _calls_in(bf, "urlopen"), 0, "build_freeze no network")
    facts["build_freeze"] = {
        "params": _param_names(bf),
        "readiness_calls": _calls_in(bf, "_dm022_require_ready"),
        "calls": sorted(set(_attr_calls_in(bf))),
    }
    # _install_owned_json os.open without mode -> default 0o777; adapter-local 0o113 window => 0o664
    inst = _func_def(pub_tree, "_install_owned_json")
    log.check("source:publication", inst is not None, "_install_owned_json exists")
    os_open_modes = []
    for sub in ast.walk(inst):
        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr == "open":
            os_open_modes.append((isinstance(sub.func.value, ast.Name) and sub.func.value.id == "os", len(sub.args)))
    log.check("source:publication", any(is_os and n == 2 for is_os, n in os_open_modes), "os.open called without mode (default 0o777)")
    flags_ok = "O_CREAT" in ast.unparse(inst) and "O_EXCL" in ast.unparse(inst) and "O_NOFOLLOW" in ast.unparse(inst) and "O_WRONLY" in ast.unparse(inst)
    log.check("source:publication", flags_ok, "install flags O_CREAT|O_EXCL|O_WRONLY|O_NOFOLLOW")
    # adapter-local 0o113 umask only around guarded build_freeze, restored in finally
    adapter_path = WS / plan["scripts"]["adapter"]["rel"]
    adapter_raw = read_regular(adapter_path, "adapter script")
    adapter_src = adapter_raw.decode("utf-8")
    adapter_tree = ast.parse(adapter_src, filename=str(adapter_path))
    adapter_main = _func_def(adapter_tree, "main")
    log.check("source:adapter", adapter_main is not None, "adapter main exists")
    umask_calls = 0
    umask_set_0113 = False
    for sub in ast.walk(adapter_main):
        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr == "umask":
            umask_calls += 1
            if sub.args and isinstance(sub.args[0], ast.Constant) and sub.args[0].value == 0o113:
                umask_set_0113 = True
    try_window_ok = False
    for sub in ast.walk(adapter_main):
        if isinstance(sub, ast.Try):
            has_build = any(
                isinstance(c, ast.Call)
                and isinstance(c.func, ast.Attribute)
                and c.func.attr == "build_freeze"
                for c in ast.walk(sub)
            )
            has_restore = any(
                isinstance(c, ast.Call)
                and isinstance(c.func, ast.Attribute)
                and c.func.attr == "umask"
                and c.args
                and isinstance(c.args[0], ast.Name)
                and c.args[0].id == "prior_umask"
                for stmt in sub.finalbody
                for c in ast.walk(stmt)
            )
            if has_build and has_restore:
                try_window_ok = True
    log.check(
        "source:adapter",
        umask_set_0113 and umask_calls == 2 and try_window_ok,
        "adapter sets 0o113 only around guarded build_freeze and restores prior umask in finally",
    )
    log.check("source:adapter", "parent missing/symlink" in adapter_src, "adapter ensures Freeze parent dirs exist non-symlink")
    facts["adapter_umask_window"] = {
        "adapter_rel": plan["scripts"]["adapter"]["rel"],
        "window_umask": "0o113",
        "umask_calls": umask_calls,
        "guarded_build_in_try": True,
        "restored_in_finally_to_prior_umask": True,
        "parent_dir_existence_checked": True,
    }
    facts["freeze_file_mode_prediction"] = {
        "os_open_default_mode": "0o777",
        "adapter_local_window_umask": "0o113",
        "expected_mode": "0o664",
        "supervisor_validation_advance_umask_stays": "0o002",
        "restored_in_finally": True,
    }
    # Payload key checks
    fp = _func_def(pub_tree, "_build_freeze_payload")
    mp = _func_def(pub_tree, "_build_manifest_payload")
    fkeys = None
    for sub in ast.walk(fp):
        if isinstance(sub, ast.Return) and isinstance(sub.value, ast.Dict):
            fkeys = [k.value for k in sub.value.keys if isinstance(k, ast.Constant)]
            break
    mkeys = None
    for sub in ast.walk(mp):
        if isinstance(sub, ast.Return) and isinstance(sub.value, ast.Dict):
            mkeys = [k.value for k in sub.value.keys if isinstance(k, ast.Constant)]
            break
    log.equal("source:publication", sorted(fkeys or []), sorted(list(FREEZE_STATIC_KEYS) + ["frozen_at"]), "freeze payload keys")
    log.equal("source:publication", sorted(mkeys or []), sorted(list(MANIFEST_STATIC_KEYS) + ["freeze_record_sha256"]), "manifest payload keys")
    log.check("source:publication", "release_identity" in _param_names(mp), "manifest payload takes release_identity")
    pri = _func_def(pub_tree, "profile_release_identity")
    pri_src = ast.unparse(pri)
    log.check("source:publication", "weekly/" in pri_src and "special/" in pri_src and "public_issue_slug_from_profile" in pri_src, "profile_release_identity mappings")
    slug_fn = _func_def(pub_tree, "public_issue_slug_from_profile")
    log.check("source:publication", "survey_root" in ast.unparse(slug_fn) and "name" in ast.unparse(slug_fn), "public slug from survey_root basename")
    req = _func_def(pub_tree, "_dm022_require_ready")
    log.check("source:publication", "require_research_operation_ready" in ast.unparse(req), "publication readiness delegates LOW")
    prep = _func_def(pub_tree, "_prepare_freeze_inputs")
    prep_src = ast.unparse(prep)
    for needle in ("validate_candidate", "validate_preview_approval", "visual_review", "validate_bundle", "validate_review_record", "snapshot"):
        log.check("source:publication", needle in prep_src, f"_prepare_freeze_inputs references {needle}")
    preflight = _func_def(pub_tree, "_preflight_freeze_pair")
    pre_src = ast.unparse(preflight)
    for needle in ("validate_instance", "_existing_compatible_bytes", "_recheck_snapshot", "must differ"):
        log.check("source:publication", needle in pre_src, f"_preflight_freeze_pair references {needle}")
    facts["publication"] = {"payload_keys_checked": True, "install_flags_nomode": True}

    # profiled _safe_state_profile
    ssp = _func_def(prof_tree, "_safe_state_profile")
    log.check("source:profiled", ssp is not None, "_safe_state_profile exists")
    log.equal("source:profiled", _param_names(ssp), ["repo_root", "cfg", "state_path"], "_safe_state_profile params")
    ssp_src = ast.unparse(ssp)
    for needle in ("validate_agent_state", "RELEASE_CANDIDATE", "publication_preview", "sha256_file", "profile", "source_root"):
        log.check("source:profiled", needle in ssp_src, f"_safe_state_profile references {needle}")
    log.check("source:profiled", "build_profiled_freeze" in ast.unparse(prof_tree), "profiled writer exists but not selected")
    facts["profiled_freeze"] = {"safe_state_profile_checked": True, "selected_by_plan": "survey_publication_v2.build_freeze"}

    # stage validation
    required = None
    for node in stage_tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "REQUIRED_CURRENT" for t in node.targets):
            required = ast.literal_eval(node.value)
            break
    log.check("source:stage", isinstance(required, dict), "REQUIRED_CURRENT parsed")
    log.equal("source:stage", required.get("RELEASE_CANDIDATE"), {"freeze-record", "release-manifest", "visual-review-record"}, "three required current artifacts")
    log.equal("source:stage", "visual-review-record" in required["RELEASE_CANDIDATE"], True, "visual-review-record required")
    cur = _func_def(stage_tree, "_current_artifacts")
    cur_src = ast.unparse(cur)
    log.check("source:stage", "missing" in cur_src and "unexpected current stage artifacts" in cur_src, "current artifacts rejects missing/extra")
    prior_fn = _func_def(stage_tree, "_prior_artifacts")
    prior_src = ast.unparse(prior_fn)
    log.check("source:stage", "_publication_approval_artifacts" in prior_src, "prior artifacts uses approval helper")
    pa = _func_def(stage_tree, "_publication_approval_artifacts")
    pa_src = ast.unparse(pa)
    log.check("source:stage", "human_gate_provenance" in pa_src and "validate_preview_approval" in pa_src and "publication-candidate" in pa_src, "approval helper resolves publication-candidate")
    log.check("source:stage", '"checkpoints"' not in pa_src and "'checkpoints'" not in pa_src, "approval helper does not use checkpoints array")
    vs = _func_def(stage_tree, "validate_stage")
    vs_src = ast.unparse(vs)
    log.check("source:stage", _calls_in(vs, "_dm022_require_ready") >= 2, "validate_stage readiness entry+prepublish")
    log.check("source:stage", "repository_commit_sha" in vs_src, "validate_stage captures HEAD")
    sem = _func_def(stage_tree, "_validate_stage_semantics")
    sem_src = ast.unparse(sem)
    for needle in ("RELEASE_CANDIDATE", "validate_preview_approval", "validate_candidate", "validate_release_manifest", "Candidate pre-preview Visual Review", "validate_review_record"):
        log.check("source:stage", needle in sem_src, f"release candidate semantics references {needle}")
    opt = _func_def(stage_tree, "_is_optimized_prearch_stage")
    opt_src = ast.unparse(opt)
    log.check(
        "source:stage",
        "EVIDENCE_REVIEWED" in opt_src
        and "SELECTION_COMPLETE" in opt_src
        and "PREARCH" in opt_src
        and "return False" in opt_src,
        "optimized branch restricted to EVIDENCE_REVIEWED/SELECTION_COMPLETE PREARCH",
    )
    log.check(
        "source:stage",
        "if output_path.exists():" in vs_src
        and "core.write_json(output_path, report)" in vs_src,
        "generic report branch uses exists refusal then core.write_json",
    )
    log.check("source:stage", _calls_in(vs, "write_json") >= 1, "generic report branch calls write_json")
    for route in plan["routes"]:
        log.equal(
            "source:stage",
            route["pre_state_controls"]["lifecycle_state"],
            "RELEASE_CANDIDATE",
            f"{route['short']} selects generic non-PREARCH branch",
        )
    ewr = _func_def(stage_tree, "_exclusive_write_report")
    ewr_src = ast.unparse(ewr)
    mode_ok = False
    for sub in ast.walk(ewr):
        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr == "open":
            if any(isinstance(a, ast.Constant) and a.value == 0o644 for a in sub.args):
                mode_ok = True
    log.check("source:stage", mode_ok and "O_EXCL" in ewr_src and "O_NOFOLLOW" in ewr_src, "optimized helper exists with 0o644 O_NOFOLLOW (not selected for RELEASE_CANDIDATE)")
    stage_main = _func_def(stage_tree, "main")
    stage_main_src = ast.unparse(stage_main)
    for needle in ("--repo-root", "--config", "--state", "--artifact", "--output", "--recorded-at"):
        log.check("source:stage", needle in stage_main_src, f"stage CLI arg {needle}")
    log.check("source:stage", "datetime.now(timezone.utc)" in stage_main_src, "stage CLI default actual UTC")
    facts["stage_validation"] = {
        "required_release_candidate": sorted(required["RELEASE_CANDIDATE"]),
        "prior_candidate_source": "publication_preview approval provenance",
        "optimized_branch_condition": "lifecycle in (EVIDENCE_REVIEWED, SELECTION_COMPLETE) and PREARCH",
        "selected_branch_for_release_candidate": "generic non-PREARCH branch",
        "generic_report_write": "core.write_json(output_path, report)",
        "generic_report_absence_check": "if output_path.exists(): raise; plus supervisor pre-launch worktree/index target absence",
        "generic_report_mode_expected": "0o664",
        "report_exclusive_creation": False,
        "optimized_helper_mode_unused": "0o644",
        "cli_defaults_utc": True,
    }

    # agent control
    lr = _func_def(agent_tree, "_load_reviews")
    lr_src = ast.unparse(lr)
    allowed_fields = None
    for sub in ast.walk(lr):
        if isinstance(sub, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "allowed" for t in sub.targets):
            if isinstance(sub.value, ast.Set):
                allowed_fields = {e.value for e in sub.value.elts if isinstance(e, ast.Constant)}
    log.equal("source:agent", allowed_fields, {"check_id", "kind", "executor", "evidence", "result_path"}, "review input allowed fields exact without status")
    for token in ("check_id", "kind", "executor", "evidence", "result_path"):
        log.check("source:agent", token in lr_src, f"review input accepts {token}")
    log.check("source:agent", "requires result_path" in lr_src and "must not claim deterministic result_path" in lr_src, "review kind/result rules")
    bsc = _func_def(agent_tree, "build_stage_checkpoint")
    bsc_src = ast.unparse(bsc)
    log.check("source:agent", _calls_in(bsc, "_require_dm022_ready") >= 2, "build checkpoint readiness entry+prepublish")
    log.check("source:agent", "core.write_json" in bsc_src or "write_json" in bsc_src, "checkpoint write via core.write_json")
    log.check("source:agent", "canonical_checkpoint_path" in bsc_src, "checkpoint canonical path")
    awc = _func_def(agent_tree, "advance_with_checkpoint")
    awc_src = ast.unparse(awc)
    for needle in ("machine_checkpoints", "checkpoint_provenance", "lifecycle_state", "history", "refresh_state_control", "validate_agent_state", "_require_dm022_ready", "write_json"):
        log.check("source:agent", needle in awc_src, f"advance references {needle}")
    log.check("source:agent", "stage[\"next_state\"]" in awc_src or "next_state" in awc_src, "advance uses stage next_state")
    vcsr = _func_def(agent_tree, "_validate_core_stage_report")
    vcsr_src = ast.unparse(vcsr)
    log.check("source:agent", "CORE_STAGE_CONTRACT" in vcsr_src and "artifacts differ from Stage Checkpoint artifacts" in vcsr_src, "report exact artifact map")
    log.check("source:agent", "schema_version" in vcsr_src and "required" in vcsr_src, "report exact fields")
    vsa = _func_def(agent_tree, "_validate_stage_artifacts")
    vsa_src = ast.unparse(vsa)
    log.check("source:agent", "missing configured canonical artifact" in vsa_src and "unexpected" not in vsa_src, "stage artifacts allows extra but requires configured")
    agent_main = _func_def(agent_tree, "main")
    agent_main_src = ast.unparse(agent_main)
    for needle in ("advance-stage", "--state", "--artifact", "--reviews", "--summary", "--recorded-at", "--implementation-sha"):
        log.check("source:agent", needle in agent_main_src, f"advance CLI arg {needle}")
    log.check("source:agent", "repository_commit_sha" in ast.unparse(_func_def(agent_tree, "build_stage_checkpoint")), "advance resolves HEAD by default")
    nowfn = _func_def(agent_tree, "_now")
    log.check("source:agent", "datetime.now(timezone.utc)" in ast.unparse(nowfn), "advance _now actual UTC")
    facts["agent_control"] = {
        "review_input_fields": ["check_id", "kind", "executor", "evidence", "result_path"],
        "caller_status_forbidden": True,
        "checkpoint_mode_default": "0o664",
        "cli_defaults_utc_and_head": True,
    }

    # config/state authority/schema constraints
    cfg = read_json_regular(copy / plan["config_pin"]["rel"], "config")
    rc_plan = cfg["orchestration"]["stage_plan"]["RELEASE_CANDIDATE"]
    log.equal("source:config", rc_plan.get("next_state"), "FROZEN", "stage next FROZEN")
    log.equal("source:config", rc_plan.get("checkpoints"), ["freeze"], "stage checkpoints freeze")
    log.equal("source:config", rc_plan.get("handler"), "stage:freeze", "stage handler")
    log.equal("source:config", [a["name"] for a in rc_plan.get("artifacts", [])], ["freeze-record", "release-manifest"], "config lists two artifacts (documented mismatch)")
    frozen_plan = cfg["orchestration"]["stage_plan"]["FROZEN"]
    log.equal("source:config", frozen_plan.get("action_kind"), "WORKFLOW_DISPATCH", "FROZEN release is workflow dispatch")
    log.equal("source:config", frozen_plan.get("handler"), "stage:release", "post FROZEN next_action")
    log.equal("source:config", cfg["orchestration"]["gate_at_state"].get("FROZEN"), None, "FROZEN not gate state")
    sa = cfg["state_authority"]
    log.equal("source:config", sa["publication_preview_approval_path"], "gates/publication-preview-approval.json", "approval path key")
    log.equal("source:config", sa["agent_checkpoint_dir"], "orchestration/v2/checkpoints", "checkpoint dir key")
    log.equal("source:config", sa["authoritative_filename"], "production-state.json", "state filename")
    schema_ckpt = read_json_regular(copy / "schemas/stage-checkpoint-v2.schema.json", "stage checkpoint schema")
    freeze_def = (schema_ckpt.get("$defs") or {}).get("freezeArtifacts") or {}
    then_artifacts = (((freeze_def.get("then") or {}).get("properties") or {}).get("artifacts") or {}).get("allOf") or []
    names = []
    for item in then_artifacts:
        try:
            names.append(item["contains"]["properties"]["name"]["const"])
        except Exception:
            pass
    log.equal("source:schema", sorted(names), ["freeze-record", "release-manifest", "visual-review-record"], "schema freezeArtifacts three names")
    for key in ("freeze-record-v2.schema.json", "release-manifest-v2.schema.json", "publication-preview-approval-v2.schema.json", "publication-candidate-v2.schema.json", "visual-review-record-v2.schema.json", "publication-review-record-v2.schema.json"):
        verify_path_pin(copy / "schemas" / key, plan["schema_pins"][f"schemas/{key}"], f"schema {key}")
    facts["config_stage_plan"] = {
        "next_state": rc_plan.get("next_state"),
        "checkpoints": rc_plan.get("checkpoints"),
        "configured_artifacts": [a["name"] for a in rc_plan.get("artifacts", [])],
        "schema_required_artifacts": sorted(names),
        "mismatch_documented": True,
        "frozen_next_action": "stage:release",
        "frozen_terminal_reason": None,
    }

    # LOW readiness guard path fact
    log.check("source:low", "acceptance-revision.guard.json" in low_src, "LOW guard filename present")
    log.check("source:low", "def require_research_operation_ready" in low_src, "LOW readiness entry exists")
    log.check("source:low", "_verify_completion_full" in low_src, "LOW full completion verifier referenced")
    facts["low_readiness"] = {"guard": "acceptance-revision.guard.json", "full_completion": True}
    return facts


def route_step_allowed(route: dict, step: str) -> tuple[dict[str, str], dict[str, str]]:
    np = route["new_paths"]
    m = route["modes"]
    if step == "FREEZE":
        return ({np["freeze_rel"]: m["freeze"], np["manifest_rel"]: m["manifest"]}, {})
    if step == "STAGE_VALIDATION":
        return ({np["report_rel"]: m["report"]}, {})
    if step == "ADVANCE":
        return (
            {np["review_input_rel"]: m["review_input"], np["checkpoint_rel"]: m["checkpoint"]},
            {route["state_rel"]: m["state"]},
        )
    raise PreflightError(f"unknown step: {step}")


def static_freeze_expected(route: dict, plan: dict, frozen_at: str) -> dict:
    return {
        "schema_version": "2.0-rc1",
        "issue_id": route["issue_id"],
        "status": "FROZEN",
        "publication_candidate_path": route["candidate_rel"],
        "publication_candidate_sha256": route["candidate_sha256"],
        "publication_preview_approval_path": route["approval_rel"],
        "publication_preview_approval_sha256": route["approval_sha256"],
        "visual_review_path": route["visual_review_rel"],
        "visual_review_sha256": route["visual_review_sha256"],
        "source_path": route["source_rel"],
        "source_sha256": route["source_sha256"],
        "pdf_path": route["pdf_rel"],
        "pdf_sha256": route["pdf_sha256"],
        "page_count": route["pdf_page_count"],
        "frozen_at": frozen_at,
    }


def static_manifest_expected(route: dict, plan: dict, freeze_raw: bytes) -> dict:
    return {
        "schema_version": "2.0-rc1",
        "issue_id": route["issue_id"],
        "release_identity": route["release_identity"],
        "status": "AUTHORIZED",
        "freeze_record_path": route["new_paths"]["freeze_rel"],
        "freeze_record_sha256": sha256_bytes(freeze_raw),
        "source_path": route["source_rel"],
        "source_sha256": route["source_sha256"],
        "pdf_path": route["pdf_rel"],
        "pdf_sha256": route["pdf_sha256"],
        "page_count": route["pdf_page_count"],
    }


def verify_freeze_files(
    plan: dict,
    route: dict,
    copy: pathlib.Path,
    *,
    frozen_at: str | None = None,
    log: CheckLog | None = None,
) -> dict:
    log = log or CheckLog()
    freeze_rel = route["new_paths"]["freeze_rel"]
    manifest_rel = route["new_paths"]["manifest_rel"]
    freeze_path = copy / freeze_rel
    manifest_path = copy / manifest_rel
    freeze_raw = read_regular(freeze_path, "Freeze record")
    manifest_raw = read_regular(manifest_path, "Release manifest")
    freeze_mode = mode_str(os.lstat(freeze_path).st_mode)
    manifest_mode = mode_str(os.lstat(manifest_path).st_mode)
    log.equal("post:freeze", freeze_mode, route["modes"]["freeze"], "freeze mode")
    log.equal("post:freeze", manifest_mode, route["modes"]["manifest"], "manifest mode")
    log.equal("post:freeze", os.lstat(freeze_path).st_nlink, 1, "freeze nlink")
    log.equal("post:freeze", os.lstat(manifest_path).st_nlink, 1, "manifest nlink")
    freeze = strict_json_object(freeze_raw, "Freeze record")
    manifest = strict_json_object(manifest_raw, "Release manifest")
    if frozen_at is None:
        frozen_at = freeze.get("frozen_at")
    canonical_utc_seconds(frozen_at)
    log.equal("post:freeze", freeze.get("frozen_at"), frozen_at, "freeze frozen_at matches captured")
    exp_freeze = static_freeze_expected(route, plan, frozen_at)
    log.equal("post:freeze", set(freeze), set(exp_freeze), "freeze keys exact")
    log.equal("post:freeze", freeze, exp_freeze, "freeze payload exact")
    log.equal("post:freeze", freeze_raw, json_bytes(exp_freeze), "freeze canonical predicted bytes")
    exp_manifest = static_manifest_expected(route, plan, freeze_raw)
    log.equal("post:freeze", set(manifest), set(exp_manifest), "manifest keys exact")
    log.equal("post:freeze", manifest, exp_manifest, "manifest payload exact")
    log.equal("post:freeze", manifest_raw, json_bytes(exp_manifest), "manifest canonical predicted bytes")
    return {
        "freeze": {
            "rel": freeze_rel,
            "path": str(freeze_path),
            "bytes": len(freeze_raw),
            "sha256": sha256_bytes(freeze_raw),
            "mode": freeze_mode,
            "json": freeze,
            "frozen_at": frozen_at,
        },
        "manifest": {
            "rel": manifest_rel,
            "path": str(manifest_path),
            "bytes": len(manifest_raw),
            "sha256": sha256_bytes(manifest_raw),
            "mode": manifest_mode,
            "json": manifest,
        },
        "frozen_at": frozen_at,
    }


def verify_stage_report(
    plan: dict,
    route: dict,
    copy: pathlib.Path,
    freeze_info: dict,
    *,
    report_rel: str | None = None,
    child_window: list[str] | None = None,
    log: CheckLog | None = None,
) -> dict:
    log = log or CheckLog()
    report_rel = report_rel or route["new_paths"]["report_rel"]
    report_path = copy / report_rel
    raw = read_regular(report_path, "stage validation report")
    mode = mode_str(os.lstat(report_path).st_mode)
    log.equal("post:report", mode, route["modes"]["report"], "report mode")
    log.equal("post:report", os.lstat(report_path).st_nlink, 1, "report nlink")
    report = strict_json_object(raw, "stage validation report")
    expected_static = {
        "schema_version": "2.0-rc1",
        "check_id": "CORE_STAGE_CONTRACT",
        "status": "PASS",
        "issue_id": route["issue_id"],
        "from_state": "RELEASE_CANDIDATE",
        "to_state": "FROZEN",
        "production_state": {"path": route["state_rel"], "sha256": route["state_sha256"]},
        "production_profile": {"path": route["profile_rel"], "sha256": route["profile_sha256"]},
        "implementation_commit_sha": plan["expected_commit_sha"],
        "contract": route["contract"],
        "artifacts": sorted(
            [
                {"name": "freeze-record", "path": route["new_paths"]["freeze_rel"], "sha256": freeze_info["freeze"]["sha256"]},
                {"name": "release-manifest", "path": route["new_paths"]["manifest_rel"], "sha256": freeze_info["manifest"]["sha256"]},
                {"name": "visual-review-record", "path": route["visual_review_rel"], "sha256": route["visual_review_sha256"]},
            ],
            key=lambda row: row["name"],
        ),
    }
    log.equal("post:report", set(report), set(expected_static) | {"recorded_at"}, "report keys exact")
    for key, value in expected_static.items():
        log.equal("post:report", report.get(key), value, f"report field {key}")
    recorded_at = canonical_utc_seconds(report.get("recorded_at"))
    if child_window is not None:
        verify_in_window(recorded_at, child_window[0], child_window[1], log, "report recorded_at")
    log.equal("post:report", raw, json_bytes(report), "report canonical bytes")
    return {
        "rel": report_rel,
        "path": str(report_path),
        "bytes": len(raw),
        "sha256": sha256_bytes(raw),
        "mode": mode,
        "json": report,
        "recorded_at": recorded_at,
        "freeze_sha256": freeze_info["freeze"]["sha256"],
        "manifest_sha256": freeze_info["manifest"]["sha256"],
    }


def build_review_input_obj(plan: dict, route: dict, report_info: dict) -> dict:
    report_rel = report_info["rel"]
    evidence = (
        f"Actual freeze CORE_STAGE_CONTRACT report {report_rel} {report_info['bytes']} B "
        f"sha256 {report_info['sha256']} recorded_at {report_info['recorded_at']} for "
        f"{route['issue_id']} RELEASE_CANDIDATE->FROZEN with three exact artifacts "
        f"(freeze-record, release-manifest, visual-review-record), State sha256 "
        f"{route['state_sha256']}, Profile sha256 {route['profile_sha256']}, implementation "
        f"{plan['expected_commit_sha']}; normal advance-stage review input without caller status."
    )
    return {
        "reviews": [
            {
                "check_id": "CORE_STAGE_CONTRACT",
                "kind": "DETERMINISTIC",
                "executor": f"scripts.survey_stage_validation_v2@{plan['expected_commit_sha']}",
                "evidence": evidence,
                "result_path": report_rel,
            }
        ]
    }


def install_review_input_exclusive(
    plan: dict,
    route: dict,
    copy: pathlib.Path,
    report_info: dict,
    log: CheckLog | None = None,
) -> dict:
    log = log or CheckLog()
    report_path = copy / report_info["rel"]
    raw_report = read_regular(report_path, "verified report before review input")
    log.equal("review_input", sha256_bytes(raw_report), report_info["sha256"], "report still pinned before review input")
    report = strict_json_object(raw_report, "verified report before review input")
    log.equal("review_input", report.get("check_id"), "CORE_STAGE_CONTRACT", "report check_id before install")
    log.equal("review_input", report.get("status"), "PASS", "report PASS before install")
    log.equal("review_input", report.get("issue_id"), route["issue_id"], "report issue before install")
    obj = build_review_input_obj(plan, route, report_info)
    data = json_bytes(obj)
    target_rel = route["new_paths"]["review_input_rel"]
    target = copy / target_rel
    log.equal("review_input", os.path.lexists(target), False, "review input absent before exclusive create")
    parent = target.parent
    cursor = copy.resolve()
    for part in pathlib.Path(target_rel).parent.parts:
        cursor = cursor / part
        st = os.lstat(cursor)
        log.equal("review_input", stat.S_ISDIR(st.st_mode) and not stat.S_ISLNK(st.st_mode), True, f"parent dir non-symlink {cursor}")
    mode = int(route["modes"]["review_input"], 8)
    ref = write_bytes_exclusive_mode(target, data, mode)
    log.equal("review_input", ref["mode"], route["modes"]["review_input"], "review input mode")
    log.equal("review_input", ref["bytes"], len(data), "review input bytes")
    log.equal("review_input", ref["sha256"], sha256_bytes(data), "review input sha")
    inst = {
        "rel": target_rel,
        "path": str(target),
        "bytes": len(data),
        "sha256": sha256_bytes(data),
        "mode": mode_str(os.lstat(target).st_mode),
        "json": obj,
        "created_after_report_pass": True,
    }
    # verify exact file bytes
    log.equal("review_input", read_regular(target, "installed review input"), data, "review input bytes exact")
    return inst


def verify_checkpoint(
    plan: dict,
    route: dict,
    copy: pathlib.Path,
    report_info: dict,
    review_input_info: dict,
    *,
    child_window: list[str],
    log: CheckLog | None = None,
) -> dict:
    log = log or CheckLog()
    cp_rel = route["new_paths"]["checkpoint_rel"]
    cp_path = copy / cp_rel
    raw = read_regular(cp_path, "RELEASE_CANDIDATE checkpoint")
    mode = mode_str(os.lstat(cp_path).st_mode)
    log.equal("post:checkpoint", mode, route["modes"]["checkpoint"], "checkpoint mode")
    log.equal("post:checkpoint", os.lstat(cp_path).st_nlink, 1, "checkpoint nlink")
    cp = strict_json_object(raw, "RELEASE_CANDIDATE checkpoint")
    recorded_at = canonical_utc_seconds(cp.get("recorded_at"))
    verify_in_window(recorded_at, child_window[0], child_window[1], log, "checkpoint recorded_at")
    expected = {
        "schema_version": "2.0-rc1",
        "issue_id": route["issue_id"],
        "from_state": "RELEASE_CANDIDATE",
        "to_state": "FROZEN",
        "checkpoints": ["freeze"],
        "recorded_at": recorded_at,
        "implementation": {
            "repository_commit_sha": plan["expected_commit_sha"],
            "orchestrator_version": route["orchestrator_version"],
        },
        "contract": route["contract"],
        "artifacts": report_info["json"]["artifacts"],
        "reviews": [
            {
                "check_id": "CORE_STAGE_CONTRACT",
                "kind": "DETERMINISTIC",
                "status": "PASS",
                "executor": f"scripts.survey_stage_validation_v2@{plan['expected_commit_sha']}",
                "evidence": review_input_info["json"]["reviews"][0]["evidence"],
                "result": {
                    "path": route["new_paths"]["report_rel"],
                    "sha256": report_info["sha256"],
                },
            }
        ],
        "summary": route["summary"],
    }
    log.equal("post:checkpoint", set(cp), set(expected), "checkpoint keys exact")
    log.equal("post:checkpoint", cp, expected, "checkpoint payload exact")
    log.equal("post:checkpoint", raw, json_bytes(expected), "checkpoint canonical predicted bytes")
    return {
        "rel": cp_rel,
        "path": str(cp_path),
        "bytes": len(raw),
        "sha256": sha256_bytes(raw),
        "mode": mode,
        "json": cp,
        "recorded_at": recorded_at,
        "authority_ref": {"path": cp_rel, "sha256": sha256_bytes(raw)},
    }


def predicted_post_state(pre_state_raw: bytes, route: dict, plan: dict, checkpoint_info: dict) -> tuple[dict, bytes]:
    pre_state = strict_json_object(pre_state_raw, "pre-state")
    expected = copy.deepcopy(pre_state)
    expected["machine_checkpoints"]["freeze"] = "passed"
    expected["checkpoint_provenance"]["freeze"] = {
        "path": route["new_paths"]["checkpoint_rel"],
        "sha256": checkpoint_info["sha256"],
    }
    expected["lifecycle_state"] = "FROZEN"
    expected["history"].append(
        {
            "from": "RELEASE_CANDIDATE",
            "to": "FROZEN",
            "recorded_at": checkpoint_info["recorded_at"],
            "repository_commit_sha": plan["expected_commit_sha"],
        }
    )
    expected["next_action"] = "stage:release"
    expected["terminal_reason"] = None
    return expected, json_bytes(expected)


def verify_post_state(
    plan: dict,
    route: dict,
    copy: pathlib.Path,
    pre_state_raw: bytes,
    checkpoint_info: dict,
    log: CheckLog | None = None,
) -> dict:
    log = log or CheckLog()
    expected, expected_raw = predicted_post_state(pre_state_raw, route, plan, checkpoint_info)
    state_path = copy / route["state_rel"]
    raw = read_regular(state_path, f"{route['short']} post State")
    mode = mode_str(os.lstat(state_path).st_mode)
    log.equal("post:state", mode, route["modes"]["state"], "post state mode")
    log.equal("post:state", os.lstat(state_path).st_nlink, 1, "post state nlink")
    log.equal("post:state", len(raw), len(expected_raw), "post state predicted bytes length")
    log.equal("post:state", raw, expected_raw, "post state exact predicted bytes")
    state = strict_json_object(raw, f"{route['short']} post State")
    log.equal("post:state", state, expected, "post state exact dict")
    log.equal("post:state", state.get("lifecycle_state"), "FROZEN", "lifecycle FROZEN")
    log.equal("post:state", state.get("next_action"), "stage:release", "next_action stage:release")
    log.equal("post:state", state.get("terminal_reason"), None, "terminal_reason null")
    log.equal("post:state", state.get("machine_checkpoints", {}).get("freeze"), "passed", "freeze checkpoint passed")
    log.equal("post:state", state.get("machine_checkpoints", {}).get("release"), "pending", "release checkpoint pending")
    log.equal(
        "post:state",
        state.get("checkpoint_provenance", {}).get("freeze"),
        {"path": route["new_paths"]["checkpoint_rel"], "sha256": checkpoint_info["sha256"]},
        "freeze provenance exact",
    )
    log.equal("post:state", state.get("checkpoint_provenance", {}).get("release"), None, "release provenance pending")
    log.equal("post:state", len(state.get("history", [])), 10, "history rows 10")
    log.equal(
        "post:state",
        state["history"][-1],
        {
            "from": "RELEASE_CANDIDATE",
            "to": "FROZEN",
            "recorded_at": checkpoint_info["recorded_at"],
            "repository_commit_sha": plan["expected_commit_sha"],
        },
        "history last row exact",
    )
    log.equal("post:state", state.get("human_gates"), route["pre_state_controls"]["human_gates"], "human gates preserved")
    log.equal("post:state", os.path.lexists(copy / route["guard_rel"]), False, "guard absent after advance")
    for rel in route.get("absent_release_paths", []):
        log.equal("post:state", os.path.lexists(copy / rel), False, f"release output absent after advance: {rel}")
    return {
        "rel": route["state_rel"],
        "path": str(state_path),
        "bytes": len(raw),
        "sha256": sha256_bytes(raw),
        "mode": mode,
        "json": state,
        "controls": {
            "lifecycle_state": state.get("lifecycle_state"),
            "next_action": state.get("next_action"),
            "terminal_reason": state.get("terminal_reason"),
            "human_gates": state.get("human_gates"),
            "machine_checkpoints": state.get("machine_checkpoints"),
            "freeze_provenance": state.get("checkpoint_provenance", {}).get("freeze"),
            "release_provenance": state.get("checkpoint_provenance", {}).get("release"),
            "history_rows": len(state.get("history", [])),
            "history_last": state["history"][-1],
        },
    }


def step_preconditions(
    plan: dict,
    route: dict,
    step: str,
    copy: pathlib.Path,
    pre_state_raw: bytes,
    prev_posts: dict,
    log: CheckLog,
) -> dict:
    short = route["short"]
    np = route["new_paths"]
    verify_route_inputs(plan, route, copy, log, check_targets_absent=False)
    log.equal(f"step:{short}:{step}", os.path.lexists(copy / route["guard_rel"]), False, "guard absent")
    allowed_new, allowed_modified = route_step_allowed(route, step)
    prediction: dict = {
        "step": step,
        "short": short,
        "route": route["issue_id"],
        "allowed_new": allowed_new,
        "allowed_modified": allowed_modified,
        "state_sha256": route["state_sha256"],
        "release_identity": route["release_identity"],
    }
    if step == "FREEZE":
        for key in ("freeze_rel", "manifest_rel", "report_rel", "review_input_rel", "checkpoint_rel"):
            rel = np[key]
            log.equal(f"step:{short}:{step}", os.path.lexists(copy / rel), False, f"target absent before freeze: {rel}")
        for rel in route.get("absent_release_paths", []):
            log.equal(f"step:{short}:{step}", os.path.lexists(copy / rel), False, f"release path absent before freeze: {rel}")
        prediction["freeze_static_fields"] = {
            k: v for k, v in static_freeze_expected(route, plan, "<actual-utc>").items() if k != "frozen_at"
        }
        prediction["manifest_static_fields"] = {
            k: v for k, v in static_manifest_expected(route, plan, b"<freeze-bytes>").items() if k != "freeze_record_sha256"
        }
        return prediction
    if step == "STAGE_VALIDATION":
        prev = prev_posts["FREEZE"]
        freeze_info = verify_freeze_files(plan, route, copy, frozen_at=prev["freeze"]["frozen_at"], log=log)
        log.equal(f"step:{short}:{step}", freeze_info["freeze"]["sha256"], prev["freeze"]["sha256"], "freeze bytes unchanged")
        log.equal(f"step:{short}:{step}", freeze_info["manifest"]["sha256"], prev["manifest"]["sha256"], "manifest bytes unchanged")
        log.equal(f"step:{short}:{step}", os.path.lexists(copy / np["report_rel"]), False, "report target absent")
        log.equal(f"step:{short}:{step}", os.path.lexists(copy / np["review_input_rel"]), False, "review input absent")
        log.equal(f"step:{short}:{step}", os.path.lexists(copy / np["checkpoint_rel"]), False, "checkpoint absent")
        prediction["freeze"] = {
            "freeze": {k: v for k, v in freeze_info["freeze"].items() if k != "json"},
            "manifest": {k: v for k, v in freeze_info["manifest"].items() if k != "json"},
        }
        prediction["report_static_fields"] = {
            "schema_version": "2.0-rc1",
            "check_id": "CORE_STAGE_CONTRACT",
            "status": "PASS",
            "issue_id": route["issue_id"],
            "from_state": "RELEASE_CANDIDATE",
            "to_state": "FROZEN",
            "production_state": {"path": route["state_rel"], "sha256": route["state_sha256"]},
            "production_profile": {"path": route["profile_rel"], "sha256": route["profile_sha256"]},
            "implementation_commit_sha": plan["expected_commit_sha"],
            "contract": route["contract"],
            "artifacts": sorted(
                [
                    {"name": "freeze-record", "path": np["freeze_rel"], "sha256": freeze_info["freeze"]["sha256"]},
                    {"name": "release-manifest", "path": np["manifest_rel"], "sha256": freeze_info["manifest"]["sha256"]},
                    {"name": "visual-review-record", "path": route["visual_review_rel"], "sha256": route["visual_review_sha256"]},
                ],
                key=lambda row: row["name"],
            ),
        }
        return prediction
    if step == "ADVANCE":
        prev_freeze = prev_posts["FREEZE"]
        prev_stage = prev_posts["STAGE_VALIDATION"]
        prev_report = prev_stage["report"]
        freeze_info = verify_freeze_files(plan, route, copy, frozen_at=prev_freeze["freeze"]["frozen_at"], log=log)
        log.equal(f"step:{short}:{step}", freeze_info["freeze"]["sha256"], prev_freeze["freeze"]["sha256"], "freeze bytes unchanged")
        log.equal(f"step:{short}:{step}", freeze_info["manifest"]["sha256"], prev_freeze["manifest"]["sha256"], "manifest bytes unchanged")
        report_info = verify_stage_report(
            plan,
            route,
            copy,
            freeze_info,
            report_rel=prev_report["rel"],
            child_window=prev_stage["child_window"],
            log=log,
        )
        log.equal(f"step:{short}:{step}", report_info["sha256"], prev_report["sha256"], "report bytes unchanged")
        log.equal(f"step:{short}:{step}", os.path.lexists(copy / np["review_input_rel"]), False, "review input target absent")
        log.equal(f"step:{short}:{step}", os.path.lexists(copy / np["checkpoint_rel"]), False, "checkpoint target absent")
        review_obj = build_review_input_obj(plan, route, report_info)
        review_bytes = json_bytes(review_obj)
        prediction["freeze"] = {
            "freeze": {k: v for k, v in freeze_info["freeze"].items() if k != "json"},
            "manifest": {k: v for k, v in freeze_info["manifest"].items() if k != "json"},
        }
        prediction["report"] = report_info
        prediction["report"]["child_window"] = prev_stage["child_window"]
        prediction["review_input_expected"] = {
            "rel": np["review_input_rel"],
            "obj": review_obj,
            "bytes": len(review_bytes),
            "sha256": sha256_bytes(review_bytes),
            "mode": route["modes"]["review_input"],
        }
        prediction["checkpoint_static_fields"] = {
            "schema_version": "2.0-rc1",
            "issue_id": route["issue_id"],
            "from_state": "RELEASE_CANDIDATE",
            "to_state": "FROZEN",
            "checkpoints": ["freeze"],
            "implementation": {
                "repository_commit_sha": plan["expected_commit_sha"],
                "orchestrator_version": route["orchestrator_version"],
            },
            "contract": route["contract"],
            "artifacts": report_info["json"]["artifacts"],
            "reviews": [
                {
                    "check_id": "CORE_STAGE_CONTRACT",
                    "kind": "DETERMINISTIC",
                    "status": "PASS",
                    "executor": f"scripts.survey_stage_validation_v2@{plan['expected_commit_sha']}",
                    "evidence": review_obj["reviews"][0]["evidence"],
                    "result": {"path": np["report_rel"], "sha256": report_info["sha256"]},
                }
            ],
            "summary": route["summary"],
            "recorded_at": "<actual-utc-at-child>",
        }
        prediction["post_state_controls"] = {
            "lifecycle_state": "FROZEN",
            "next_action": "stage:release",
            "terminal_reason": None,
            "machine_checkpoints.freeze": "passed",
            "machine_checkpoints.release": "pending",
            "history_rows": 10,
            "human_gates": route["pre_state_controls"]["human_gates"],
            "release_provenance": None,
        }
        return prediction
    raise PreflightError(f"unknown step: {step}")


def real_preconditions(
    plan: dict,
    route: dict,
    step: str,
    copy: pathlib.Path,
    prediction: dict,
    log: CheckLog,
) -> None:
    short = route["short"]
    np = route["new_paths"]
    verify_route_inputs(plan, route, copy, log, check_targets_absent=False)
    log.equal(f"real:{short}:{step}", os.path.lexists(copy / route["guard_rel"]), False, "guard absent")
    if step == "FREEZE":
        for key in ("freeze_rel", "manifest_rel", "report_rel", "review_input_rel", "checkpoint_rel"):
            log.equal(f"real:{short}:{step}", os.path.lexists(copy / np[key]), False, f"target still absent: {key}")
    elif step == "STAGE_VALIDATION":
        freeze_info = verify_freeze_files(plan, route, copy, frozen_at=prediction["freeze"]["freeze"]["frozen_at"], log=log)
        log.equal(f"real:{short}:{step}", freeze_info["freeze"]["sha256"], prediction["freeze"]["freeze"]["sha256"], "freeze pin")
        log.equal(f"real:{short}:{step}", freeze_info["manifest"]["sha256"], prediction["freeze"]["manifest"]["sha256"], "manifest pin")
        for key in ("report_rel", "review_input_rel", "checkpoint_rel"):
            log.equal(f"real:{short}:{step}", os.path.lexists(copy / np[key]), False, f"target still absent: {key}")
    elif step == "ADVANCE":
        freeze_info = verify_freeze_files(plan, route, copy, frozen_at=prediction["freeze"]["freeze"]["frozen_at"], log=log)
        log.equal(f"real:{short}:{step}", freeze_info["freeze"]["sha256"], prediction["freeze"]["freeze"]["sha256"], "freeze pin")
        log.equal(f"real:{short}:{step}", freeze_info["manifest"]["sha256"], prediction["freeze"]["manifest"]["sha256"], "manifest pin")
        report_info = verify_stage_report(
            plan,
            route,
            copy,
            freeze_info,
            report_rel=prediction["report"]["rel"],
            child_window=prediction["report"].get("child_window"),
            log=log,
        )
        log.equal(f"real:{short}:{step}", report_info["sha256"], prediction["report"]["sha256"], "report pin")
        review_obj = build_review_input_obj(plan, route, report_info)
        review_bytes = json_bytes(review_obj)
        log.equal(f"real:{short}:{step}", sha256_bytes(review_bytes), prediction["review_input_expected"]["sha256"], "predicted review input sha")
        for key in ("review_input_rel", "checkpoint_rel"):
            log.equal(f"real:{short}:{step}", os.path.lexists(copy / np[key]), False, f"target still absent: {key}")
    else:
        raise PreflightError(f"unknown step: {step}")


def verify_adapter_result(plan: dict, route: dict, plan_sha: str, copy: pathlib.Path, out: dict) -> None:
    short = route["short"]
    if out.get("schema") != "rephase-1-freeze-adapter-result-v1":
        raise PreflightError("adapter result schema mismatch")
    if out.get("status") != "FREEZE_PAIR_INSTALLED":
        raise PreflightError("adapter result status mismatch")
    if out.get("route") != route["issue_id"] or out.get("short") != short:
        raise PreflightError("adapter result route/short mismatch")
    if out.get("repo_root") != str(copy) or out.get("cwd") != str(copy):
        raise PreflightError("adapter result repo/cwd mismatch")
    if out.get("plan", {}).get("sha256") != plan_sha:
        raise PreflightError("adapter result plan sha mismatch")
    if out.get("signatures") != plan["expected_signatures"]:
        raise PreflightError("adapter result signatures mismatch")
    mods = out.get("module_paths", {})
    if not isinstance(mods, dict) or not {"publication", "profiled", "core", "agent", "low"} <= set(mods):
        raise PreflightError("adapter module_paths missing required modules")
    for name, row in mods.items():
        if not isinstance(row, dict):
            raise PreflightError(f"adapter module row invalid: {name}")
        pin = plan["source_module_pins"].get(row.get("rel"))
        if pin is None or pin["sha256"] != row.get("sha256") or pin["bytes"] != row.get("bytes"):
            raise PreflightError(f"adapter module pin mismatch: {name}")
    pre = out.get("preconditions", {})
    expected_flags = {
        "safe_state_profile": True,
        "state_sha256_before": route["state_sha256"],
        "profile_sha256": route["profile_sha256"],
        "candidate_sha256": route["candidate_sha256"],
        "approval_sha256": route["approval_sha256"],
        "visual_sha256": route["visual_review_sha256"],
        "pdf_sha256": route["pdf_sha256"],
        "canonical_candidate_path": route["candidate_rel"],
        "canonical_approval_path": route["approval_rel"],
        "release_identity": route["release_identity"],
        "no_pointer": True,
        "guard_absent": True,
        "targets_absent_before": True,
        "prior_cp_checkpoints_empty": True,
        "freeze_writer_umask_window_0o113_restored": True,
    }
    for key, value in expected_flags.items():
        if pre.get(key) != value:
            raise PreflightError(f"adapter precondition mismatch {key}: {pre.get(key)!r} != {value!r}")
    if out.get("umask_window") != {"window_umask": "0o113", "prior_umask": "0o002", "restored": True}:
        raise PreflightError(f"adapter umask window mismatch: {out.get('umask_window')!r}")
    captured = canonical_utc_seconds(out.get("frozen_at_captured_utc", ""))
    if not isinstance(out.get("frozen_at_captured_monotonic"), (int, float)):
        raise PreflightError("adapter frozen_at monotonic invalid")
    call = out.get("call", {})
    if call.get("function") != "survey_publication_v2.build_freeze" or call.get("overrides") is not None:
        raise PreflightError("adapter call function/overrides invalid")
    if call.get("args", {}).get("frozen_at_captured_utc") != captured:
        raise PreflightError("adapter call frozen_at mismatch")
    returned = out.get("returned", {})
    exp_freeze = str((copy / route["new_paths"]["freeze_rel"]).resolve())
    exp_manifest = str((copy / route["new_paths"]["manifest_rel"]).resolve())
    if returned.get("freeze_path") != exp_freeze or returned.get("manifest_path") != exp_manifest:
        raise PreflightError("adapter returned paths mismatch")
    if out.get("post_verification", {}).get("failed") != 0:
        raise PreflightError("adapter post verification failed")
    if not isinstance(out.get("elapsed_sec"), (int, float)) or out["elapsed_sec"] < 0:
        raise PreflightError("adapter elapsed invalid")


def verify_sp_post_baseline(plan: dict, copy: pathlib.Path, log: CheckLog) -> dict:
    sp = plan["baseline_sp_post"]
    state_rel = sp["state_rel"]
    state_raw = read_regular(copy / state_rel, "SP post State")
    log.equal("sp_baseline", len(state_raw), sp["state_bytes"], "SP state bytes")
    log.equal("sp_baseline", sha256_bytes(state_raw), sp["state_sha256"], "SP state sha256")
    log.equal("sp_baseline", mode_str(os.lstat(copy / state_rel).st_mode), sp["state_mode"], "SP state mode")
    state = strict_json_object(state_raw, "SP post State")
    controls = sp["state_controls"]
    log.equal("sp_baseline", state.get("lifecycle_state"), controls["lifecycle_state"], "SP lifecycle")
    log.equal("sp_baseline", state.get("next_action"), controls["next_action"], "SP next_action")
    log.equal("sp_baseline", state.get("terminal_reason"), controls["terminal_reason"], "SP terminal_reason")
    log.equal("sp_baseline", state.get("human_gates"), controls["human_gates"], "SP human gates")
    log.equal("sp_baseline", state.get("machine_checkpoints"), controls["machine_checkpoints"], "SP machine checkpoints")
    log.equal("sp_baseline", state.get("checkpoint_provenance", {}).get("freeze"), controls["freeze_provenance"], "SP freeze provenance")
    log.equal("sp_baseline", state.get("checkpoint_provenance", {}).get("release"), controls["release_provenance"], "SP release provenance")
    log.equal("sp_baseline", len(state.get("history", [])), controls["history_rows"], "SP history rows")
    log.equal("sp_baseline", state.get("history", [])[-1], controls["history_last"], "SP history last")
    log.equal("sp_baseline", state.get("lifecycle_state"), "FROZEN", "SP FROZEN")
    log.equal("sp_baseline", state.get("next_action"), "stage:release", "SP next stage:release")
    log.equal("sp_baseline", os.path.lexists(copy / sp["guard_rel"]), False, "SP guard absent")
    for rel in sp["absent_release_paths"]:
        log.equal("sp_baseline", os.path.lexists(copy / rel), False, f"SP release output absent: {rel}")
    for rel, pin in sorted(sp["files"].items()):
        verify_path_pin(copy / rel, pin, f"SP post file {rel}")
        log.check("sp_baseline", True, f"SP post file {rel}")
    return {
        "state_rel": state_rel,
        "state_sha256": sp["state_sha256"],
        "state_bytes": sp["state_bytes"],
        "files_count": len(sp["files"]),
        "guard_absent": True,
        "absent_release_paths": len(sp["absent_release_paths"]),
    }


def run_sp_post_tests(plan: dict, copy: pathlib.Path, worktree: dict, log: CheckLog) -> dict:
    """In-memory reconstruction/postcheck of actual SP evidence + negative controls."""
    ref_spec = plan["reference_preparation_v2_plan"]
    ref_path = WS / ref_spec["rel"]
    verify_path_pin(ref_path, ref_spec, "reference preparation-v2 plan")
    ref_plan = strict_json_object(read_regular(ref_path, "reference preparation-v2 plan"), "reference plan")
    sp_route = next((r for r in ref_plan.get("routes", []) if r.get("short") == "SP"), None)
    if not isinstance(sp_route, dict):
        raise PreflightError("reference plan lacks SP route")
    sp_base = plan["baseline_sp_post"]
    # 1. genuine SP pre-State blob from retained commit tree object (zlib object read, no Git command)
    pre_spec = sp_base["pre_state_blob"]
    oid = pre_spec["oid"]
    obj_path = copy / ".git" / "objects" / oid[:2] / oid[2:]
    raw_obj = read_regular(obj_path, "SP pre-State blob object")
    obj = zlib.decompress(raw_obj)
    header, body = obj.split(b"\0", 1)
    log.equal("sp_evidence", header, f"blob {len(body)}".encode(), "SP pre-State blob header")
    log.equal("sp_evidence", hashlib.sha1(obj).hexdigest(), oid, "SP pre-State blob oid")
    log.equal("sp_evidence", len(body), pre_spec["bytes"], "SP pre-State bytes")
    log.equal("sp_evidence", sha256_bytes(body), pre_spec["sha256"], "SP pre-State sha256")
    log.equal("sp_evidence", sha256_bytes(body), sp_route["state_sha256"], "SP pre-State matches route pre pin")
    pre_state_raw = body
    # 2. actual SP Freeze/manifest, report, review input, checkpoint, CLI stdout, State prediction
    sp_log = CheckLog()
    freeze_info = verify_freeze_files(ref_plan, sp_route, copy, log=sp_log)
    verify_in_window(
        freeze_info["frozen_at"],
        sp_base["windows"]["freeze"][0],
        sp_base["windows"]["freeze"][1],
        sp_log,
        "SP freeze frozen_at window",
    )
    report_info = verify_stage_report(
        ref_plan,
        sp_route,
        copy,
        freeze_info,
        child_window=sp_base["windows"]["stage_validation"],
        log=sp_log,
    )
    review_rel = sp_route["new_paths"]["review_input_rel"]
    review_raw = read_regular(copy / review_rel, "SP review input")
    log.equal("sp_evidence", mode_str(os.lstat(copy / review_rel).st_mode), "0o664", "SP review input mode")
    review_json = strict_json_object(review_raw, "SP review input")
    review_expected = build_review_input_obj(ref_plan, sp_route, report_info)
    log.equal("sp_evidence", review_json, review_expected, "SP review input exact content")
    log.equal("sp_evidence", review_raw, json_bytes(review_expected), "SP review input canonical bytes")
    log.equal("sp_evidence", sorted(review_json["reviews"][0]), ["check_id", "evidence", "executor", "kind", "result_path"], "SP review input no caller status")
    review_info = {
        "rel": review_rel,
        "path": str(copy / review_rel),
        "bytes": len(review_raw),
        "sha256": sha256_bytes(review_raw),
        "mode": "0o664",
        "json": review_json,
        "created_after_report_pass": True,
    }
    checkpoint_info = verify_checkpoint(
        ref_plan,
        sp_route,
        copy,
        report_info,
        review_info,
        child_window=sp_base["windows"]["advance"],
        log=sp_log,
    )
    log.equal("sp_evidence", checkpoint_info["sha256"], sp_base["files"][sp_route["new_paths"]["checkpoint_rel"]]["sha256"], "SP checkpoint pin")
    # CLI stdout from genuine run-freeze-01 log
    cli_spec = sp_base["sp_advance_stdout"]
    cli_raw = read_regular(WS / cli_spec["rel"], "SP advance CLI stdout")
    log.equal("sp_evidence", len(cli_raw), cli_spec["bytes"], "SP CLI stdout bytes")
    log.equal("sp_evidence", sha256_bytes(cli_raw), cli_spec["sha256"], "SP CLI stdout sha256")
    cli_obj = strict_json_object(cli_raw, "SP advance CLI stdout")
    expected_cli = {
        "state": sp_route["state_rel"],
        "checkpoint": sp_route["new_paths"]["checkpoint_rel"],
        "lifecycle_state": "FROZEN",
        "next_action": "stage:release",
        "terminal_reason": None,
    }
    log.equal("sp_evidence", cli_obj, expected_cli, "SP CLI stdout exact object")
    log.equal("sp_evidence", cli_raw.decode("utf-8"), json.dumps(expected_cli, indent=2) + "\n", "SP CLI stdout exact formatting/order")
    state_info = verify_post_state(ref_plan, sp_route, copy, pre_state_raw, checkpoint_info, log=sp_log)
    log.equal("sp_evidence", state_info["sha256"], sp_base["state_sha256"], "SP State pin")
    log.equal("sp_evidence", state_info["bytes"], sp_base["state_bytes"], "SP State bytes")
    log.equal("sp_evidence", state_info["mode"], sp_base["state_mode"], "SP State mode")
    # 3. in-memory tree reconstruction from genuine entry baseline + actual SP files
    actual_files = worktree["files"]
    sp_new_paths = [sp_route["new_paths"][k] for k in ("freeze_rel", "manifest_rel", "report_rel", "review_input_rel", "checkpoint_rel")]
    state_rel = sp_route["state_rel"]
    baseline_files = dict(actual_files)
    for rel in sp_new_paths:
        baseline_files.pop(rel)
    post_state_row = actual_files[state_rel]
    baseline_files[state_rel] = {
        "bytes": len(pre_state_raw),
        "sha256": sha256_bytes(pre_state_raw),
        "mode": post_state_row["mode"],
        "nlink": 1,
    }
    baseline_tree = {
        "files": baseline_files,
        "dirs": worktree["dirs"],
        "dir_modes": worktree["dir_modes"],
    }
    base_pin = ref_plan["baseline_pins"]["candidate_worktree"]
    recomputed_files_digest = jdigest(baseline_files)
    recomputed_content_digest = jdigest(
        {"files": baseline_files, "dirs": worktree["dirs"], "dir_modes": worktree["dir_modes"]}
    )
    recomputed_dirs_digest = jdigest(worktree["dirs"])
    recomputed_bytes = sum(row["bytes"] for row in baseline_files.values())
    log.equal("sp_reconstruct", len(baseline_files), base_pin["files"], "baseline file count")
    log.equal("sp_reconstruct", len(worktree["dirs"]), base_pin["dirs"], "baseline dir count")
    log.equal("sp_reconstruct", recomputed_bytes, base_pin["bytes"], "baseline bytes")
    log.equal("sp_reconstruct", recomputed_files_digest, base_pin["inventory_sha256"], "baseline files digest")
    log.equal("sp_reconstruct", recomputed_content_digest, base_pin["content_digest"], "baseline content digest")
    log.equal("sp_reconstruct", recomputed_dirs_digest, base_pin["dirs_digest"], "baseline dirs digest")
    # 4. corrected verify_step_delta on genuine SP transition steps and aggregate
    freeze_files = dict(baseline_files)
    for rel in sp_new_paths[:2]:
        freeze_files[rel] = actual_files[rel]
    freeze_tree = {"files": freeze_files, "dirs": worktree["dirs"], "dir_modes": worktree["dir_modes"]}
    an, am = route_step_allowed(sp_route, "FREEZE")
    d_freeze = verify_step_delta(baseline_tree, freeze_tree, an, am, sp_log, "sp-replay:FREEZE")
    stage_files = dict(freeze_files)
    stage_files[sp_route["new_paths"]["report_rel"]] = actual_files[sp_route["new_paths"]["report_rel"]]
    stage_tree = {"files": stage_files, "dirs": worktree["dirs"], "dir_modes": worktree["dir_modes"]}
    an, am = route_step_allowed(sp_route, "STAGE_VALIDATION")
    d_stage = verify_step_delta(freeze_tree, stage_tree, an, am, sp_log, "sp-replay:STAGE_VALIDATION")
    advance_files = dict(stage_files)
    for rel in (sp_route["new_paths"]["review_input_rel"], sp_route["new_paths"]["checkpoint_rel"]):
        advance_files[rel] = actual_files[rel]
    advance_files[state_rel] = actual_files[state_rel]
    advance_tree = {"files": advance_files, "dirs": worktree["dirs"], "dir_modes": worktree["dir_modes"]}
    an, am = route_step_allowed(sp_route, "ADVANCE")
    d_advance = verify_step_delta(stage_tree, advance_tree, an, am, sp_log, "sp-replay:ADVANCE")
    log.equal("sp_reconstruct", advance_tree["files"], actual_files, "reconstructed SP advance tree equals actual post tree")
    overall_new = {rel: "0o664" for rel in sp_new_paths}
    overall_mod = {state_rel: "0o664"}
    d_final = verify_step_delta(baseline_tree, worktree, overall_new, overall_mod, sp_log, "sp-replay:final-aggregate")
    log.equal("sp_reconstruct", sorted(d_final["new"].keys()), sorted(sp_new_paths), "final aggregate 5 new")
    log.equal("sp_reconstruct", sorted(d_final["modified"].keys()), [state_rel], "final aggregate 1 modified")
    log.equal("sp_reconstruct", d_final["deleted"], [], "final aggregate no deletion")
    # 5. negative controls (must reject)
    def expect_rejected(name: str, before_t: dict, after_files_dict: dict, allowed_n: dict, allowed_m: dict) -> dict:
        neg_log = CheckLog()
        after_t = {"files": after_files_dict, "dirs": before_t["dirs"], "dir_modes": before_t["dir_modes"]}
        try:
            verify_step_delta(before_t, after_t, allowed_n, allowed_m, neg_log, name)
        except PreflightError as exc:
            return {"name": name, "rejected": True, "error_type": "PreflightError", "detail": str(exc)[:200]}
        raise PreflightError(f"negative control was NOT rejected: {name}")

    an_adv, am_adv = route_step_allowed(sp_route, "ADVANCE")
    extra_files = dict(advance_files)
    extra_files["sources/SP-efficient-llm-2026/__unexpected_extra__.json"] = {
        "bytes": 1,
        "sha256": "0" * 64,
        "mode": "0o664",
        "nlink": 1,
    }
    n_extra = expect_rejected("sp-negative:extra", stage_tree, extra_files, an_adv, am_adv)
    missing_state_files = dict(advance_files)
    missing_state_files.pop(state_rel)
    n_missing_state = expect_rejected("sp-negative:missing-state", stage_tree, missing_state_files, an_adv, am_adv)
    drift_files = dict(advance_files)
    drift_rel = "sources/SP-efficient-llm-2026/production-profile.json"
    drift_files[drift_rel] = dict(drift_files[drift_rel])
    drift_files[drift_rel]["sha256"] = "f" * 64
    n_drift = expect_rejected("sp-negative:drift", stage_tree, drift_files, an_adv, am_adv)
    missing_cp_files = dict(advance_files)
    missing_cp_files.pop(sp_route["new_paths"]["checkpoint_rel"])
    n_missing_cp = expect_rejected("sp-negative:missing-cp", stage_tree, missing_cp_files, an_adv, am_adv)
    expected_state, expected_state_raw = predicted_post_state(pre_state_raw, sp_route, ref_plan, checkpoint_info)
    actual_state_raw = read_regular(copy / state_rel, "SP actual post State for drift check")
    log.equal("sp_evidence", expected_state_raw, actual_state_raw, "SP predicted post State bytes equal actual")
    mutated = dict(expected_state)
    mutated["next_action"] = "tampered"
    mutated_raw = json_bytes(mutated)
    log.check("sp_negative", mutated_raw != expected_state_raw, "State drift differs from predicted bytes (would be rejected by verify_post_state exact compare)")
    return {
        "status": "SP_POSTCHECK_IN_MEMORY_PASS",
        "reference_preparation_v2_plan": dict(ref_spec),
        "sp_evidence": {
            "pre_state_blob": dict(pre_spec),
            "freeze_record_sha256": freeze_info["freeze"]["sha256"],
            "freeze_record_bytes": freeze_info["freeze"]["bytes"],
            "manifest_sha256": freeze_info["manifest"]["sha256"],
            "manifest_bytes": freeze_info["manifest"]["bytes"],
            "frozen_at": freeze_info["frozen_at"],
            "report_sha256": report_info["sha256"],
            "report_bytes": report_info["bytes"],
            "report_recorded_at": report_info["recorded_at"],
            "review_input_sha256": review_info["sha256"],
            "review_input_bytes": review_info["bytes"],
            "checkpoint_sha256": checkpoint_info["sha256"],
            "checkpoint_bytes": checkpoint_info["bytes"],
            "checkpoint_recorded_at": checkpoint_info["recorded_at"],
            "state_sha256": state_info["sha256"],
            "state_bytes": state_info["bytes"],
            "state_controls": state_info["controls"],
            "cli_stdout_sha256": sha256_bytes(cli_raw),
            "cli_stdout_bytes": len(cli_raw),
            "cli_stdout_object": cli_obj,
        },
        "tree_reconstruction": {
            "baseline_files": base_pin["files"],
            "baseline_dirs": base_pin["dirs"],
            "baseline_bytes": base_pin["bytes"],
            "baseline_files_digest": recomputed_files_digest,
            "baseline_content_digest": recomputed_content_digest,
            "baseline_dirs_digest": recomputed_dirs_digest,
            "matches_entry_baseline_pins": True,
            "reconstructed_advance_equals_actual_post": True,
            "step_deltas": {
                "FREEZE": {"new": sorted(d_freeze["new"]), "modified": sorted(d_freeze["modified"])},
                "STAGE_VALIDATION": {"new": sorted(d_stage["new"]), "modified": sorted(d_stage["modified"])},
                "ADVANCE": {"new": sorted(d_advance["new"]), "modified": sorted(d_advance["modified"])},
            },
            "final_aggregate": {
                "status": "PASS",
                "new": sorted(d_final["new"]),
                "modified": sorted(d_final["modified"]),
                "deleted": d_final["deleted"],
            },
        },
        "negative_controls": {
            "extra_rejected": n_extra,
            "missing_state_rejected": n_missing_state,
            "drift_rejected": n_drift,
            "missing_cp_rejected": n_missing_cp,
            "state_content_drift_differs_from_prediction": True,
        },
        "checks": sp_log.summary(),
    }


def run_preflight(plan_path: pathlib.Path, *, keep_context: bool = True) -> tuple[dict, dict]:
    raw_plan = read_regular(plan_path, "plan.json")
    plan_sha = sha256_bytes(raw_plan)
    plan = strict_json_object(raw_plan, "plan.json")
    assert_plan_contract(plan)
    log = CheckLog()
    scripts_info = verify_scripts_compiled(plan, log)
    helper_ns, helper_info = verify_helper_source(plan)
    pre_ctx = verify_baseline(plan, log)
    copy = pre_ctx["copy"]
    bare = pre_ctx["bare"]
    for key in ("authority_pins",):
        for name, spec in sorted(plan[key].items()):
            verify_path_pin(WS / spec["rel"], spec, f"authority {name}")
            log.check("authority_pins", True, f"authority {name}")
    for rel, spec in sorted(plan["source_module_pins"].items()):
        verify_path_pin(copy / rel, spec, f"module {rel}")
        log.check("module_pins", True, f"module {rel}")
    verify_path_pin(copy / plan["config_pin"]["rel"], plan["config_pin"], "config pin")
    log.check("module_pins", True, "config pin")
    # signatures static check via AST (adapter compares actual inspect signatures at runtime)
    sigs = plan["expected_signatures"]
    if not isinstance(sigs, dict) or len(sigs) < 8:
        raise PreflightError("expected_signatures too small")
    log.check("signatures", True, "expected signature map present")
    # source constraints
    facts = verify_source_constraints(plan, copy, log)
    # SP post baseline and in-memory reconstructed SP postcheck + negative controls
    sp_baseline = verify_sp_post_baseline(plan, copy, log)
    sp_postcheck_tests = run_sp_post_tests(plan, copy, pre_ctx["worktree"], log)
    log.equal("sp_postcheck", sp_postcheck_tests["status"], "SP_POSTCHECK_IN_MEMORY_PASS", "SP in-memory postcheck pass")
    # route preconditions
    pre_states = {}
    route_context = {}
    for route in plan["routes"]:
        ctx = verify_route_inputs(plan, route, copy, log, check_targets_absent=True, index_bytes=pre_ctx["index_bytes"])
        pre_states[route["short"]] = {"raw": ctx["state_raw"], "json": ctx["state"]}
        route_context[route["short"]] = ctx
        log.check(f"route:{route['short']}:pending_prearr", True, "route preconditions verified")
    # explicit weekly-only per-phase mode expectations and SP post baseline disjointness
    route_by_short = {r["short"]: r for r in plan["routes"]}
    log.equal("expectations", list(route_by_short), ["W34"], "only W34 route in weekly-02 plan")
    w34 = route_by_short["W34"]
    log.equal("expectations", set(w34["modes"].values()), {"0o664"}, "W34 all target modes 0o664")
    ops_expected = []
    for step in ("FREEZE", "STAGE_VALIDATION", "ADVANCE"):
        an, am = route_step_allowed(w34, step)
        ops_expected.append(("W34", step, an, am))
    log.equal("expectations", len(plan["operations"]), 3, "three operations")
    for row, (short, step, an, am) in zip(plan["operations"], ops_expected):
        log.equal("expectations", (row["short"], row["step"]), (short, step), f"operation order {short}:{step}")
        log.equal("expectations", row["allowed_new"], an, f"{short}:{step} allowed new")
        log.equal("expectations", row["allowed_modified"], am, f"{short}:{step} allowed modified")
        log.equal("expectations", set(an.values()) | set(am.values()) <= {"0o664"}, True, f"{short}:{step} target modes")
    first_new, first_mod = route_step_allowed(w34, "FREEZE")
    log.equal(
        "expectations",
        first_new,
        {w34["new_paths"]["freeze_rel"]: "0o664", w34["new_paths"]["manifest_rel"]: "0o664"},
        "first W34 freeze post adds only Freeze pair mode 0o664",
    )
    log.equal("expectations", first_mod, {}, "first W34 freeze modifies nothing (State unchanged)")
    sp_baseline_paths = (
        set(plan["baseline_sp_post"]["files"])
        | {plan["baseline_sp_post"]["state_rel"], plan["baseline_sp_post"]["guard_rel"]}
        | set(plan["baseline_sp_post"]["absent_release_paths"])
    )
    w34_all_targets: set[str] = set()
    for row in plan["operations"]:
        w34_all_targets.update(row["allowed_new"])
        w34_all_targets.update(row["allowed_modified"])
    log.equal("expectations", w34_all_targets & sp_baseline_paths, set(), "W34 writes disjoint from SP post baseline pins")
    log.equal("expectations", plan["expected_final"].get("baseline_sp_post_unchanged"), True, "expected_final preserves SP post baseline")
    log.equal("expectations", set(plan["expected_final"]["new_files"].values()), {"0o664"}, "expected_final new modes all 0o664")
    log.equal("expectations", set(plan["expected_final"]["modified_files"].values()), {"0o664"}, "expected_final modified modes all 0o664")
    log.equal("expectations", plan["expected_final"]["new_files"], {rel: "0o664" for rel in w34["new_paths"].values()}, "expected_final new W34 file set")
    for route in plan["routes"]:
        short = route["short"]
        fake_cp = {"sha256": "0" * 64, "recorded_at": "2026-12-28T00:00:00Z"}
        expected_state, _expected_raw = predicted_post_state(pre_states[short]["raw"], route, plan, fake_cp)
        log.check(
            "predictions",
            expected_state.get("lifecycle_state") == "FROZEN"
            and expected_state.get("next_action") == "stage:release"
            and expected_state.get("terminal_reason") is None
            and expected_state.get("machine_checkpoints", {}).get("freeze") == "passed"
            and expected_state.get("checkpoint_provenance", {}).get("freeze", {}).get("sha256") == "0" * 64
            and len(expected_state.get("history", [])) == 10
            and expected_state["history"][-1]["from"] == "RELEASE_CANDIDATE"
            and expected_state["history"][-1]["to"] == "FROZEN",
            f"{short} post-state prediction controls",
        )
        fake_report = {
            "rel": route["new_paths"]["report_rel"],
            "bytes": 1,
            "sha256": "1" * 64,
            "recorded_at": "2026-12-28T00:00:00Z",
        }
        review_obj = build_review_input_obj(plan, route, fake_report)
        log.equal(
            "predictions",
            sorted(review_obj["reviews"][0]),
            ["check_id", "evidence", "executor", "kind", "result_path"],
            f"{short} review input has no caller status",
        )
    # planned run dir and scratch absent
    run_dir = WS / plan["run_dir_rel"]
    scratch = pathlib.Path(plan["scratch_path"])
    log.equal("paths", os.path.lexists(run_dir), False, "run_dir absent")
    log.equal("paths", os.path.lexists(scratch), False, "scratch absent")
    for protected in (copy, copy / ".git", bare, WS / ".git"):
        log.check(
            "paths",
            not (str(scratch).startswith(str(protected) + os.sep) or str(protected).startswith(str(scratch) + os.sep)),
            f"scratch does not overlap {protected}",
        )
    # plan prediction summary
    predictions = {}
    for route in plan["routes"]:
        frozen_placeholder = "<actual-utc-at-child>"
        predictions[route["short"]] = {
            "release_identity": route["release_identity"],
            "profile_identity": route["profile_identity"],
            "freeze_static_fields": {k: route[key] for k, key in (
                ("publication_candidate_path", "candidate_rel"),
                ("publication_candidate_sha256", "candidate_sha256"),
                ("publication_preview_approval_path", "approval_rel"),
                ("publication_preview_approval_sha256", "approval_sha256"),
                ("visual_review_path", "visual_review_rel"),
                ("visual_review_sha256", "visual_review_sha256"),
                ("source_path", "source_rel"),
                ("source_sha256", "source_sha256"),
                ("pdf_path", "pdf_rel"),
                ("pdf_sha256", "pdf_sha256"),
                ("page_count", "pdf_page_count"),
            )},
            "manifest_static_fields": {
                "issue_id": route["issue_id"],
                "release_identity": route["release_identity"],
                "status": "AUTHORIZED",
                "freeze_record_path": route["new_paths"]["freeze_rel"],
                "source_path": route["source_rel"],
                "source_sha256": route["source_sha256"],
                "pdf_path": route["pdf_rel"],
                "pdf_sha256": route["pdf_sha256"],
                "page_count": route["pdf_page_count"],
            },
            "report_static_fields": {
                "issue_id": route["issue_id"],
                "from_state": "RELEASE_CANDIDATE",
                "to_state": "FROZEN",
                "production_state": {"path": route["state_rel"], "sha256": route["state_sha256"]},
                "production_profile": {"path": route["profile_rel"], "sha256": route["profile_sha256"]},
                "implementation_commit_sha": plan["expected_commit_sha"],
                "contract": route["contract"],
                "artifacts": sorted(
                    [
                        {"name": "freeze-record", "path": route["new_paths"]["freeze_rel"], "sha256": "<actual-freeze-sha>"},
                        {"name": "release-manifest", "path": route["new_paths"]["manifest_rel"], "sha256": "<actual-manifest-sha>"},
                        {"name": "visual-review-record", "path": route["visual_review_rel"], "sha256": route["visual_review_sha256"]},
                    ],
                    key=lambda r: r["name"],
                ),
            },
            "post_state_controls": {
                "lifecycle_state": "FROZEN",
                "next_action": "stage:release",
                "terminal_reason": None,
                "machine_checkpoints.freeze": "passed",
                "machine_checkpoints.release": "pending",
                "history_rows": 10,
                "history_last": {
                    "from": "RELEASE_CANDIDATE",
                    "to": "FROZEN",
                    "recorded_at": "<actual-checkpoint-recorded-at>",
                    "repository_commit_sha": plan["expected_commit_sha"],
                },
                "checkpoint_provenance.freeze": {
                    "path": route["new_paths"]["checkpoint_rel"],
                    "sha256": "<actual-checkpoint-sha>",
                },
                "human_gates": route["pre_state_controls"]["human_gates"],
                "release_provenance": None,
            },
            "mutable_runtime_fields": [
                "freeze-record.frozen_at",
                "release-manifest.freeze_record_sha256",
                "report.recorded_at",
                "checkpoint.recorded_at",
                "state.history[9].recorded_at",
                "state.checkpoint_provenance.freeze.sha256",
            ],
            "allowed_new_modes": {
                "freeze": {"path": route["new_paths"]["freeze_rel"], "mode": route["modes"]["freeze"]},
                "manifest": {"path": route["new_paths"]["manifest_rel"], "mode": route["modes"]["manifest"]},
                "report": {"path": route["new_paths"]["report_rel"], "mode": route["modes"]["report"]},
                "review_input": {"path": route["new_paths"]["review_input_rel"], "mode": route["modes"]["review_input"]},
                "checkpoint": {"path": route["new_paths"]["checkpoint_rel"], "mode": route["modes"]["checkpoint"]},
                "state_modified": {"path": route["state_rel"], "mode": route["modes"]["state"]},
            },
            "write_branch_notes": {
                "freeze_pair": "adapter-process-local umask 0o113 only around guarded build_freeze; restored in finally; writer os.open default 0o777 -> 0o664; parents pre-existing checked",
                "report": "generic stage validate_stage core.write_json branch; supervisor checks absence before launch; CLI output_path.exists refusal; mode 0o664; not exclusive creation",
                "review_input": "supervisor exclusive O_EXCL/O_NOFOLLOW 0o664 only after report PASS",
                "checkpoint_state": "normal core.write_json under supervisor 0o002 -> 0o664; State existing 0o664 preserved",
            },
        }
    summary = {
        "schema": EXPECTED_PREFLIGHT_SCHEMA,
        "generated_utc": utc(),
        "status": "DATA_PREFLIGHT_PASS",
        "verdict": "FREEZE_WEEKLY_02_PREFLIGHT_PASS",
        "operation_id": plan["operation_id"],
        "plan": {"path": str(plan_path), "bytes": len(raw_plan), "sha256": plan_sha},
        "method": {
            "python": "stdlib only",
            "serial": True,
            "nice": 10,
            "rlimit_as_bytes": 4294967296,
            "project_imports": 0,
            "git_commands": 0,
            "network": False,
            "subagents": 0,
            "operational_writes": 0,
            "operator_writes": "preparation files only",
        },
        "checks": log.summary(),
        "scripts": scripts_info,
        "helper": helper_info,
        "static_source_facts": facts,
        "baseline_sp_post": sp_baseline,
        "sp_postcheck_tests": sp_postcheck_tests,
        "predictions": predictions,
        "route_order": ["W34"],
        "planned_operations": plan["operations"],
        "no_execution_performed": True,
        "markers_created": [],
        "children_launched": [],
        "project_imports": [],
        "operational_writes": [],
    }
    context = {
        "plan": plan,
        "plan_sha": plan_sha,
        "copy": copy,
        "bare": bare,
        "pre_worktree": pre_ctx["worktree"],
        "pre_copy_git": pre_ctx["copy_git"],
        "pre_bare": pre_ctx["bare_tree"],
        "index_bytes": pre_ctx["index_bytes"],
        "pre_states": pre_states,
        "route_context": route_context,
        "helper_ns": helper_ns if keep_context else None,
        "helper_info": helper_info,
        "scripts_info": scripts_info,
        "static_facts": facts,
        "predictions": predictions,
        "baseline_sp_post": sp_baseline,
        "sp_postcheck_tests": sp_postcheck_tests,
    }
    return summary, context


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", default=str(PLAN_PATH))
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    plan_path = pathlib.Path(args.plan).resolve()
    out = pathlib.Path(args.output).resolve()
    packet = PREP_DIR.resolve()
    if not (str(out).startswith(str(packet) + os.sep) or str(out).startswith("/tmp/opencode/")):
        print(f"output must be under freeze preparation or /tmp/opencode: {out}", file=sys.stderr)
        return 2
    try:
        summary, _ctx = run_preflight(plan_path, keep_context=False)
        ref = write_json_exclusive(out, summary)
        print(json.dumps({
            "status": summary["verdict"],
            "output": ref,
            "checks": summary["checks"],
        }, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except BaseException as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
