#!/usr/bin/env python3
"""Concise SP-source -> SP-readback -> W34-source -> W34-readback sequence supervisor.

Stdlib-only wrapper over the pinned v5 run_supervised helper blocks reused from
the reviewed sp-operation-v2 supervisor. Each step is chained from the exact
previous verified post: DATA check -> exclusive marker -> REAL preflight ->
owned-group child -> post delta/DB/stdout/review-bind check. No project imports
at preparation time; no retries or cleanup; partial/raw/failure evidence kept.
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import json
import os
import pathlib
import signal
import stat
import subprocess
import sys
import time
import traceback

WS = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
PACKET = WS / "notes/rephase-1-reader-layout-20261226"
SOOP = PACKET / "source-operation"
SCRIPT = pathlib.Path(__file__).resolve()
PLAN_SCHEMA = "rephase-1-reader-source-sequence-v1"
CONFIRM_SCHEMA = "rephase-1-reader-source-sequence-confirmation-v1"
OPERATION = "run-source-01"
SCOPE = "SOURCE_SEQUENCE_SP_THEN_W34"
CHILD_UMASK = 0o002
PYTHONUSERBASE = "/home/eariver/.local"
HELPER_SOURCE = {"rel": "notes/rephase-1-reader-source-20261226/source-operation-v2/code/source_supervisor.py",
                 "bytes": 53462,
                 "sha256": "ee776428e0bbfa20e01fdaf6ac2338a599ae2819cda6a8c400d5b4f9f6c76f66"}
V5_SOURCE = {"rel": "notes/rephase-1-reader-repair-20261223/real-prep-v5/code/real_supervisor_v5.py",
             "bytes": 92819,
             "sha256": "d410ad5a7230ac743b3af52dde8bc74e87edd8ffff30f5abb0f717e66d8f3115"}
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

class PrepError(RuntimeError):
    pass

def utc():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def s256_file(p):
    h = hashlib.sha256()
    with pathlib.Path(p).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def write_json_x(path, obj):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise PrepError("short write")
            off += n
    finally:
        os.close(fd)
    os.chmod(path, 0o644)

def write_json_replace(path, obj):
    path = pathlib.Path(path)
    data = (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    tmp = path.with_name(path.name + f".tmp.{os.getpid()}.{time.monotonic_ns()}")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise PrepError("short write")
            off += n
    finally:
        os.close(fd)
    os.replace(tmp, path)

def _proc_live_members(pgid):
    live = []
    try:
        names = os.listdir("/proc")
    except OSError:
        return None
    for name in names:
        if not name.isdigit():
            continue
        try:
            text = pathlib.Path("/proc", name, "stat").read_text()
            after = text[text.rfind(")") + 2:].split()
            state, pgrp = after[0], int(after[2])
        except (OSError, ValueError, IndexError):
            continue
        if pgrp == pgid and state != "Z":
            live.append(int(name))
    return live

def _proc_group_members(pgid):
    members = []
    try:
        names = os.listdir("/proc")
    except OSError:
        return None
    for name in names:
        if not name.isdigit():
            continue
        try:
            text = pathlib.Path("/proc", name, "stat").read_text()
            after = text[text.rfind(")") + 2:].split()
            pgrp = int(after[2])
        except (OSError, ValueError, IndexError):
            continue
        if pgrp == pgid:
            members.append(int(name))
    return members

def _observe_group_after_reap(pgid, grace_sec, rec, ev):
    """Observe-only post-reap group check: never signal after leader reap."""
    kd = time.monotonic() + grace_sec
    while True:
        members = _proc_group_members(pgid)
        if members == []:
            rec["group_gone_after_reap"] = True
            ev("group_observed_gone_after_reap")
            return True
        if members is None:
            rec["group_gone_after_reap"] = False
            rec["group_cleanup_failed"] = True
            rec["group_observation_failed"] = True
            ev("group_observation_failed_after_reap")
            return False
        if time.monotonic() >= kd:
            rec["group_gone_after_reap"] = False
            rec["group_cleanup_failed"] = True
            rec["remaining_members_after_reap_observed"] = members
            ev("group_members_observed_after_reap", members=members)
            return False
        time.sleep(min(0.05, max(0.0, kd - time.monotonic())))

def _observe_leader(pid):
    """Return (state, info): 'running', 'exited' (with siginfo summary) or
    'missing'. Uses waitid WNOWAIT so the leader remains unreaped."""
    try:
        si = os.waitid(os.P_PID, pid, os.WEXITED | os.WNOHANG | os.WNOWAIT)
    except ChildProcessError as exc:
        return "missing", {"error": str(exc)}
    if si is None:
        return "running", None
    return "exited", {"si_code": int(si.si_code), "si_status": int(si.si_status), "si_pid": int(si.si_pid)}

def run_supervised(argv, cwd, env, stdout_path, stderr_path, supervision_path, timeout_sec, grace_sec):
    """Owned-group supervision with unreaped leader retention, monotonic
    remaining budgets, TERM grace forced group SIGKILL, reap, event record and
    exception-safe cleanup. Always attempts to write supervision_path."""
    rec = {"argv": argv, "cwd": str(cwd), "env": env, "timeout_sec": timeout_sec, "term_grace_sec": grace_sec, "pid": None, "pgid": None, "started_utc": utc(), "events": [], "timed_out": False, "term_sent": False, "term_disappeared": False, "kill_sent": False, "kill_disappeared": False, "leader_exit_observed": False, "leader_exit_info": None, "leader_reaped": False, "exit_status": None, "returncode": None, "group_gone_after_reap": None, "group_cleanup_failed": False, "exception": None, "stdout_bytes": None, "stderr_bytes": None, "stdout_sha256": None, "stderr_sha256": None}
    out_f = err_f = None
    proc = None

    def ev(name, **kw):
        e = {"event": name, "utc": utc(), "mono": time.monotonic()}
        e.update(kw)
        rec["events"].append(e)

    def signal_group(sig, name):
        if rec.get("leader_reaped"):
            ev("signal_refused_after_reap", name=name)
            raise PrepError("refusing to signal group after leader reap")
        try:
            os.killpg(rec["pgid"], sig)
            ev(name, signal=int(sig), delivered=True)
            return True
        except ProcessLookupError:
            ev(name, signal=int(sig), delivered=False, disappeared=True)
            return False

    def reap_leader():
        if rec["leader_reaped"] or proc is None:
            return
        try:
            pid, status = os.waitpid(rec["pid"], 0)
        except ChildProcessError as exc:
            ev("waitpid_child_process_error", error=str(exc))
            rec["leader_reaped"] = True
            return
        rc = os.waitstatus_to_exitcode(status) if hasattr(os, "waitstatus_to_exitcode") else (os.WTERMSIG(status) if os.WIFSIGNALED(status) else os.WEXITSTATUS(status))
        proc.returncode = rc
        rec.update({"leader_reaped": True, "exit_status": int(status), "returncode": rc})
        ev("leader_reaped", returncode=rc, wait_status=int(status))

    def cleanup_owned(reason, allow_grace=True):
        if proc is None or rec["pgid"] is None:
            return
        if rec["leader_reaped"]:
            if rec["group_gone_after_reap"] is None:
                _observe_group_after_reap(rec["pgid"], rec["term_grace_sec"], rec, ev)
            return
        if not rec["leader_exit_observed"]:
            st, info = _observe_leader(rec["pid"])
            if st == "exited":
                rec["leader_exit_observed"] = True
                rec["leader_exit_info"] = info
                ev("leader_exit_observed", reason=reason, **info)
        live = _proc_live_members(rec["pgid"])
        if live is None or live:
            rec.setdefault("members_in_cleanup", []).append({"utc": utc(), "members": live, "reason": reason})
            signal_group(signal.SIGTERM, "cleanup_term")
            if allow_grace:
                gd = time.monotonic() + rec["term_grace_sec"]
                while True:
                    if not rec["leader_exit_observed"]:
                        st, info = _observe_leader(rec["pid"])
                        if st == "exited":
                            rec["leader_exit_observed"] = True
                            rec["leader_exit_info"] = info
                            ev("leader_exit_observed", reason=reason, **info)
                    live = _proc_live_members(rec["pgid"])
                    if rec["leader_exit_observed"] and not live:
                        break
                    rem = gd - time.monotonic()
                    if rem <= 0:
                        break
                    time.sleep(min(0.05, rem))
            live = _proc_live_members(rec["pgid"])
            if live is None or live or (not rec["leader_exit_observed"]):
                if signal_group(signal.SIGKILL, "cleanup_kill"):
                    rec["kill_sent"] = True
        else:
            ev("cleanup_no_live_members", reason=reason)
        reap_leader()
        if rec["pgid"] is not None:
            _observe_group_after_reap(rec["pgid"], rec["term_grace_sec"], rec, ev)

    try:
        out_f = pathlib.Path(stdout_path).open("xb")
        err_f = pathlib.Path(stderr_path).open("xb")
        ev("starting")
        proc = subprocess.Popen(argv, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL, stdout=out_f, stderr=err_f, start_new_session=True, close_fds=True)
        rec["pid"] = proc.pid
        rec["pgid"] = proc.pid
        try:
            rec["pgid"] = os.getpgid(proc.pid)
        except ProcessLookupError:
            rec["pgid"] = proc.pid
        ev("spawned", pid=rec["pid"], pgid=rec["pgid"])
        if rec["pgid"] != rec["pid"]:
            raise PrepError(f"child group ownership mismatch pid={rec['pid']} pgid={rec['pgid']}")
        start_mono = time.monotonic()
        deadline = start_mono + timeout_sec
        leader_exited = False
        timed_out = False
        while True:
            st, info = _observe_leader(rec["pid"])
            if st == "exited":
                leader_exited = True
                rec["leader_exit_observed"] = True
                rec["leader_exit_info"] = info
                ev("leader_exit_observed", **info)
                break
            if st == "missing":
                ev("leader_missing", **(info or {}))
                raise PrepError("leader disappeared before observation/reap")
            rem = deadline - time.monotonic()
            if rem <= 0:
                timed_out = True
                rec["timed_out"] = True
                ev("timeout_reached", remaining=rem, deadline_mono=deadline)
                break
            time.sleep(min(0.05, rem))
        if timed_out:
            term_deadline = time.monotonic() + grace_sec
            if signal_group(signal.SIGTERM, "term_to_group"):
                rec["term_sent"] = True
            else:
                rec["term_disappeared"] = True
            while True:
                if not rec["leader_exit_observed"]:
                    st, info = _observe_leader(rec["pid"])
                    if st == "exited":
                        rec["leader_exit_observed"] = True
                        rec["leader_exit_info"] = info
                        ev("leader_exit_observed_during_grace", **info)
                    elif st == "missing":
                        ev("leader_missing_during_grace")
                live = _proc_live_members(rec["pgid"])
                if rec["leader_exit_observed"] and live == []:
                    break
                rem = term_deadline - time.monotonic()
                if rem <= 0:
                    ev("term_grace_expired", remaining=rem)
                    break
                time.sleep(min(0.05, rem))
            live = _proc_live_members(rec["pgid"])
            if live is None or live or not rec["leader_exit_observed"]:
                if signal_group(signal.SIGKILL, "kill_remaining_group"):
                    rec["kill_sent"] = True
                else:
                    rec["kill_disappeared"] = True
            else:
                ev("group_empty_at_grace_end_no_kill")
            # Keep leader unreaped through all group TERM/KILL signals above; now reap.
            if not rec["leader_exit_observed"]:
                # wait briefly for unreaped leader exit observation after KILL; still no reap yet
                kd = time.monotonic() + grace_sec
                while not rec["leader_exit_observed"] and time.monotonic() < kd:
                    st, info = _observe_leader(rec["pid"])
                    if st == "exited":
                        rec["leader_exit_observed"] = True
                        rec["leader_exit_info"] = info
                        ev("leader_exit_observed_after_kill", **info)
                        break
                    if st == "missing":
                        ev("leader_missing_after_kill")
                        break
                    time.sleep(0.05)
            reap_leader()
            if rec["pgid"] is not None:
                _observe_group_after_reap(rec["pgid"], grace_sec, rec, ev)
        else:
            # Leader exited before timeout while still unreaped; clean any live descendants first.
            live = _proc_live_members(rec["pgid"])
            if live is None or live:
                rec["residual_members_at_normal_exit"] = list(live or [])
                ev("residual_members_after_leader_exit", members=live)
                signal_group(signal.SIGTERM, "normal_exit_residual_term")
                gd = time.monotonic() + grace_sec
                while True:
                    live = _proc_live_members(rec["pgid"])
                    if not live or time.monotonic() >= gd:
                        break
                    time.sleep(min(0.05, max(0.0, gd - time.monotonic())))
                if live:
                    signal_group(signal.SIGKILL, "normal_exit_residual_kill")
                    rec["kill_sent"] = True
            reap_leader()
            if rec["pgid"] is not None:
                _observe_group_after_reap(rec["pgid"], grace_sec, rec, ev)
        rec["ended_utc"] = utc()
    except BaseException as exc:
        rec["exception"] = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc(), "utc": utc()}
        ev("exception", type=type(exc).__name__, message=str(exc))
        try:
            cleanup_owned("exception-safe ownership cleanup", allow_grace=True)
        except BaseException as cexc:
            rec["cleanup_exception"] = {"type": type(cexc).__name__, "message": str(cexc), "traceback": traceback.format_exc()}
            ev("cleanup_exception", message=str(cexc))
        rec["ended_utc"] = utc()
        raise
    finally:
        if out_f is not None:
            try:
                out_f.close()
            except Exception:
                pass
        if err_f is not None:
            try:
                err_f.close()
            except Exception:
                pass
        for key, p in (("stdout", stdout_path), ("stderr", stderr_path)):
            pp = pathlib.Path(p)
            if pp.exists():
                rec[f"{key}_bytes"] = pp.stat().st_size
                rec[f"{key}_sha256"] = s256_file(pp)
        # Preserve partial/full supervision record; never overwrite an earlier one.
        sp = pathlib.Path(supervision_path)
        if not sp.exists():
            try:
                write_json_x(sp, rec)
            except Exception as wexc:
                rec["record_write_error"] = str(wexc)
        else:
            try:
                write_json_replace(sp, rec)
            except Exception as wexc:
                rec["record_write_error"] = str(wexc)
    return rec


def s256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def jdigest(obj):
    return s256_bytes(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))


def mstr(mode):
    return oct(stat.S_IMODE(mode))


def path_inside(child, parent):
    c, p = os.path.realpath(child), os.path.realpath(parent)
    return c == p or c.startswith(p + os.sep)


def read_json_regular(path, label):
    p = pathlib.Path(path)
    if p.is_symlink() or not p.is_file():
        raise PrepError(f"{label} missing/symlink: {p}")
    try:
        obj = json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:
        raise PrepError(f"{label} JSON invalid: {exc}") from exc
    if not isinstance(obj, dict):
        raise PrepError(f"{label} not object")
    return obj


def walk_tree(root, skip_root_git=True):
    root = pathlib.Path(root)
    if root.is_symlink() or not root.is_dir():
        raise PrepError(f"invalid inventory root {root}")
    files, dirs, dir_modes, nodes, bad = {}, [], {}, {}, []
    total = 0

    def rec(dp, pref):
        nonlocal total
        for e in sorted(os.scandir(dp), key=lambda x: x.name):
            rel = e.name if not pref else pref + "/" + e.name
            if skip_root_git and not pref and e.name == ".git":
                continue
            st = e.stat(follow_symlinks=False)
            kind = ("dir" if stat.S_ISDIR(st.st_mode) else "file" if stat.S_ISREG(st.st_mode)
                    else "link" if stat.S_ISLNK(st.st_mode) else "other")
            mode = mstr(st.st_mode)
            nodes[rel] = {"dev": int(st.st_dev), "ino": int(st.st_ino), "nlink": int(st.st_nlink),
                          "mtime_ns": int(st.st_mtime_ns), "ctime_ns": int(st.st_ctime_ns),
                          "mode": mode, "kind": kind}
            if kind == "dir":
                dirs.append(rel)
                dir_modes[rel] = mode
                rec(pathlib.Path(e.path), rel)
            elif kind == "file":
                b = pathlib.Path(e.path).read_bytes()
                files[rel] = {"bytes": len(b), "sha256": s256_bytes(b), "mode": mode, "nlink": int(st.st_nlink)}
                total += len(b)
            else:
                bad.append(rel)

    rec(root, "")
    return {
        "files": files, "dirs": sorted(dirs), "dir_modes": dir_modes, "nodes": nodes, "bad": bad,
        "count": len(files), "dir_count": len(dirs), "total_bytes": total,
        "inventory_sha256": jdigest(files),
        "content_digest": jdigest({"files": files, "dirs": sorted(dirs), "dir_modes": dir_modes}),
        "dirs_digest": jdigest(sorted(dirs)),
        "nodes_meta_digest": jdigest(nodes),
    }


def verify_own_v5_blocks():
    text = SCRIPT.read_text(encoding="utf-8")
    tree = ast.parse(text)
    lines = text.splitlines()
    found = {}
    forbidden = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            name = node.name
            if name in V5_BLOCK_PINS:
                found[name] = s256_bytes("\n".join(lines[node.lineno - 1:node.end_lineno]).encode())
            if name in ("cmd_plan", "cmd_data_preflight", "cmd_smoke", "cmd_execute",
                        "execute_plan", "verify_route_post", "verify_sp_data"):
                forbidden.append(name)
    if found != V5_BLOCK_PINS:
        raise PrepError(f"pinned v5 blocks mismatch: {found}")
    if forbidden:
        raise PrepError(f"old runner/helper functions present: {forbidden}")
    return {"v5_source": V5_SOURCE, "helper_source": HELPER_SOURCE,
            "v5_blocks_verified": True, "old_runner_functions_absent": True}


def snapshot_state(copy):
    return {"worktree": walk_tree(copy, True), "git": walk_tree(copy / ".git", False),
            "index_sha256": s256_file(copy / ".git/index")}


def state_hashes(state):
    return {
        "worktree": {k: state["worktree"][k] for k in ("count", "dir_count", "total_bytes", "inventory_sha256",
                                                       "content_digest", "dirs_digest", "nodes_meta_digest")},
        "git": {k: state["git"][k] for k in ("count", "dir_count", "total_bytes", "inventory_sha256",
                                             "content_digest", "dirs_digest", "nodes_meta_digest")},
        "index_sha256": state["index_sha256"],
    }


def states_equal(a, b):
    keys = ("files", "dirs", "dir_modes", "nodes", "bad", "count", "dir_count", "total_bytes",
            "inventory_sha256", "content_digest", "dirs_digest", "nodes_meta_digest")
    return a.get("index_sha256") == b.get("index_sha256") and all(
        a["worktree"][k] == b["worktree"][k] and a["git"][k] == b["git"][k] for k in keys
    )


def validate_plan_confirmation(plan, confirm, plan_path, conf_path):
    if plan.get("schema") != PLAN_SCHEMA or plan.get("operation") != OPERATION or plan.get("scope") != SCOPE:
        raise PrepError("plan identity/schema mismatch")
    sup = plan.get("supervisor") or {}
    if sup.get("path") != str(SCRIPT.relative_to(WS)) or sup.get("sha256") != s256_file(SCRIPT):
        raise PrepError("plan supervisor pin mismatch")
    req = {
        "schema_version": CONFIRM_SCHEMA, "verdict": "PASS", "independent_of_author_and_implementer": True,
        "plan_sha256": s256_file(plan_path), "supervisor_sha256": s256_file(SCRIPT),
        "baseline_worktree_inventory_sha256": plan["baseline_worktree"]["inventory_sha256"],
        "baseline_git_inventory_sha256": plan["baseline_git"]["inventory_sha256"],
        "approved_scope": SCOPE, "approved_operation": OPERATION,
    }
    for k, v in req.items():
        if confirm.get(k) != v:
            raise PrepError(f"confirmation mismatch {k}")
    if not isinstance(confirm.get("confirmed_utc"), str) or not confirm["confirmed_utc"].endswith("Z"):
        raise PrepError("confirmation confirmed_utc invalid")
    if plan.get("confirmation", {}).get("required_before_execute") is not True \
            or plan.get("confirmation", {}).get("schema_version") != CONFIRM_SCHEMA:
        raise PrepError("plan confirmation rule mismatch")
    if not (plan.get("marker_and_raw", {}).get("retry_allowed") is False
            and plan.get("marker_and_raw", {}).get("cleanup_allowed") is False
            and plan.get("execution_contract", {}).get("data_real_checks_chained_from_exact_previous_post") is True):
        raise PrepError("plan boundary fields mismatch")
    return {"plan_sha256": s256_file(plan_path), "confirmation_sha256": s256_file(conf_path),
            "supervisor_sha256": s256_file(SCRIPT)}


def validate_run_paths(plan, run_dir_arg):
    rp = plan["run_paths"]
    if pathlib.Path(rp["run_dir_parent"]).resolve() != SOOP.resolve():
        raise PrepError("run_dir_parent is not source-operation")
    rd = pathlib.Path(run_dir_arg)
    if rd.is_symlink() or os.path.lexists(rd) or rd.parent.resolve() != SOOP.resolve() \
            or rd.name != rp.get("expected_run_dir_name") or not rd.name.startswith(rp.get("run_dir_prefix", "run-")):
        raise PrepError("run_dir must be fresh expected run-source-01 direct child of source-operation")
    copy = pathlib.Path(plan["paths"]["candidate_work"])
    for f in (copy, copy / ".git", WS / ".git"):
        if path_inside(rd, f):
            raise PrepError(f"run_dir inside forbidden path {f}")
    if os.path.realpath(rd) != str(rd.parent.resolve() / rd.name) or not path_inside(rd, SOOP):
        raise PrepError("run_dir realpath/containment invalid")
    sc = pathlib.Path(rp["scratch_path"])
    if os.path.lexists(sc) or sc.is_symlink() or not path_inside(sc, "/tmp/opencode"):
        raise PrepError("scratch must be fresh under /tmp/opencode")
    for f in (copy, copy / ".git", WS / ".git", SOOP, WS, PACKET):
        if path_inside(sc, f):
            raise PrepError(f"scratch inside forbidden path {f}")
    return rd, sc


def resolve_env(template, scratch):
    out = {k: (v.replace("{scratch}", str(scratch)) if isinstance(v, str) else v) for k, v in template.items()}
    for bad in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
                "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_CEILING_DIRECTORIES"):
        if bad in out:
            raise PrepError(f"forbidden env override {bad}")
    checks = {
        "HOME": path_inside(out.get("HOME", ""), scratch) and out.get("HOME") != str(scratch),
        "TMPDIR": path_inside(out.get("TMPDIR", ""), scratch) and out.get("TMPDIR") != str(scratch),
        "XDG": path_inside(out.get("XDG_CONFIG_HOME", ""), scratch) and out.get("XDG_CONFIG_HOME") != str(scratch),
        "PYTHONUSERBASE": out.get("PYTHONUSERBASE") == PYTHONUSERBASE,
        "PYTHONDONTWRITEBYTECODE": out.get("PYTHONDONTWRITEBYTECODE") == "1",
        "GIT_NO_LAZY_FETCH": out.get("GIT_NO_LAZY_FETCH") == "1",
        "GIT_OPTIONAL_LOCKS": out.get("GIT_OPTIONAL_LOCKS") == "0",
        "GIT_CONFIG_NOSYSTEM": out.get("GIT_CONFIG_NOSYSTEM") == "1",
        "GIT_CONFIG_GLOBAL": out.get("GIT_CONFIG_GLOBAL") == "/dev/null",
        "GIT_CONFIG_SYSTEM": out.get("GIT_CONFIG_SYSTEM") == "/dev/null",
    }
    if not all(checks.values()):
        raise PrepError(f"env isolation invalid: {checks}")
    return out


def verify_pin_list(copy, preserved):
    out = {}
    for label, spec in preserved.items():
        p = copy / spec["rel"]
        if not p.is_file() or p.is_symlink():
            raise PrepError(f"preserved missing/symlink {label}: {spec['rel']}")
        b = p.read_bytes()
        st = os.lstat(p)
        if (spec.get("bytes") is not None and len(b) != spec["bytes"]) or s256_bytes(b) != spec["sha256"] \
                or st.st_nlink != 1 or (spec.get("mode") and mstr(st.st_mode) != spec["mode"]):
            raise PrepError(f"preserved pin mismatch {label}: {spec['rel']}")
        out[label] = {"rel": spec["rel"], "bytes": len(b), "sha256": s256_bytes(b), "mode": mstr(st.st_mode)}
    return out


def precondition_checks(plan, step, prev_state, copy):
    cur = snapshot_state(copy)
    if not states_equal(cur, prev_state):
        raise PrepError(f"current copy does not equal exact previous verified post for {step['key']}")
    checks = {"equals_exact_previous_post": True}
    wt = cur["worktree"]
    if wt["bad"] or cur["git"]["bad"]:
        raise PrepError("symlink/nonregular present")
    if any(r["nlink"] != 1 for r in wt["files"].values()) or any(r["nlink"] != 1 for r in cur["git"]["files"].values()):
        raise PrepError("nlink>1 present")
    if any("__pycache__" in p.split("/") or p.endswith(".pyc") for p in wt["files"]):
        raise PrepError("pycache/pyc present")
    if not all(m == "0o775" for m in wt["dir_modes"].values()) or not all(m == "0o775" for m in cur["git"]["dir_modes"].values()):
        raise PrepError("unexpected dir mode")
    bg = plan["baseline_git"]
    if (cur["git"]["inventory_sha256"], cur["git"]["content_digest"], cur["git"]["dirs_digest"],
        cur["index_sha256"]) != (bg["inventory_sha256"], bg["content_digest"], bg["dirs_digest"], bg["index_sha256"]):
        raise PrepError("current warmed Git DB differs from plan baseline")
    for rel in step.get("required_present_paths", []):
        if rel not in wt["files"] or rel not in wt["nodes"] or wt["nodes"][rel]["kind"] != "file":
            raise PrepError(f"required present path missing {rel}")
        if not os.path.lexists(copy / rel) or (copy / rel).is_symlink():
            raise PrepError(f"required present path alias/missing {rel}")
    for rel in step.get("required_absent_paths", []):
        if rel in wt["files"] or rel in wt["dirs"] or os.path.lexists(copy / rel):
            raise PrepError(f"required absent path present {rel}")
    preserved = verify_pin_list(copy, plan["preserved_pins"])
    cmd = step["command"]
    if cmd.get("argv") != ["python3", "-B", "-c", cmd.get("code")] or cmd.get("code_sha256") != s256_bytes(cmd.get("code", "").encode()):
        raise PrepError("step command form/code pin mismatch")
    if pathlib.Path(cmd.get("cwd", "")).resolve() != copy.resolve():
        raise PrepError("step cwd not exact candidate")
    if cmd.get("timeout_sec") != 1200 or cmd.get("term_grace_sec") != 5 or cmd.get("child_umask") != "0o002":
        raise PrepError("step timeout/umask mismatch")
    compile(cmd["code"], f"<plan-{step['key']}>", "exec")
    return cur, {"state_hashes": state_hashes(cur), "preconditions": checks, "preserved_pins": preserved,
                 "required_present_count": len(step.get("required_present_paths", [])),
                 "required_absent_count": len(step.get("required_absent_paths", [])),
                 "git_baseline_match": True, "command_pinned": True}


def data_check(plan, step, prev_state, copy):
    cur, rec = precondition_checks(plan, step, prev_state, copy)
    rec.update({"status": "DATA_PASS", "step_key": step["key"], "utc": utc(),
                "previous_post_hashes": state_hashes(prev_state)})
    return rec


def real_preflight(plan, step, prev_state, marker_path, copy):
    cur, rec = precondition_checks(plan, step, prev_state, copy)
    if not marker_path.is_file() or marker_path.is_symlink():
        raise PrepError("exclusive marker missing at real preflight")
    rec.update({"status": "REAL_PREFLIGHT_PASS", "step_key": step["key"], "utc": utc(),
                "marker": {"path": str(marker_path), "bytes": marker_path.stat().st_size,
                           "sha256": s256_file(marker_path)},
                "previous_post_hashes": state_hashes(prev_state)})
    return rec


def validate_stdout_spec(step, stdout_bytes):
    try:
        obj = json.loads(stdout_bytes.decode("utf-8"))
    except Exception as exc:
        raise PrepError(f"stdout invalid JSON: {exc}") from exc
    spec = step["stdout_spec"]
    if not isinstance(obj, dict) or sorted(obj.keys()) != sorted(spec["keys"]):
        raise PrepError(f"stdout keys mismatch: {sorted(obj.keys()) if isinstance(obj, dict) else type(obj)}")
    for k, v in spec.get("fixed", {}).items():
        if obj.get(k) != v:
            raise PrepError(f"stdout fixed mismatch {k}: {obj.get(k)!r} != {v!r}")
    for k, t in spec.get("types", {}).items():
        v = obj.get(k)
        if t == "str" and not isinstance(v, str):
            raise PrepError(f"stdout type {k} not str")
        if t == "int" and type(v) is not int:
            raise PrepError(f"stdout type {k} not int")
        if t == "hex64" and (not isinstance(v, str) or len(v) != 64 or any(c not in "0123456789abcdef" for c in v)):
            raise PrepError(f"stdout type {k} not hex64")
        if t == "list[str]" and (not isinstance(v, list) or any(not isinstance(x, str) for x in v)):
            raise PrepError(f"stdout type {k} not list[str]")
        if t == "outputs_map":
            if not isinstance(v, dict) or sorted(v.keys()) != sorted(spec.get("output_paths", {})):
                raise PrepError(f"stdout outputs_map shape invalid {k}")
            for role, expected_path in spec.get("output_paths", {}).items():
                rv = v.get(role)
                if not isinstance(rv, dict) or set(rv) != {"path", "sha256"} or rv.get("path") != expected_path \
                        or not isinstance(rv.get("sha256"), str) or len(rv["sha256"]) != 64 \
                        or any(c not in "0123456789abcdef" for c in rv["sha256"]):
                    raise PrepError(f"stdout outputs_map[{role}] invalid")
    for k, mn in spec.get("int_min", {}).items():
        if type(obj.get(k)) is not int or obj[k] < mn:
            raise PrepError(f"stdout int_min failed {k}")
    for k, rule in spec.get("list_rules", {}).items():
        arr = obj.get(k)
        if not isinstance(arr, list) or not (rule.get("min_items", 0) <= len(arr) <= rule.get("max_items", 10**9)):
            raise PrepError(f"stdout list length invalid {k}")
        if rule.get("unique") and len(arr) != len(set(arr)):
            raise PrepError(f"stdout list not unique {k}")
        if rule.get("all_nonempty_str") and any(not isinstance(x, str) or not x for x in arr):
            raise PrepError(f"stdout list nonstring/empty {k}")
        if "first" in rule and (not arr or arr[0] != rule["first"]):
            raise PrepError(f"stdout list first token mismatch {k}")
    return obj


def validate_readback_binding(step, obj, post_state, copy):
    binding = step.get("readback_binding")
    if binding is None:
        return None
    files = post_state["worktree"]["files"]
    receipt_rel = binding["receipt_rel"]
    review_rel = binding["review_rel"]
    surface_rel = binding["surface_rel"]
    if obj.get("receipt_file_sha256") != files.get(receipt_rel, {}).get("sha256"):
        raise PrepError("readback receipt_file_sha256 does not match actual receipt file")
    if obj.get("receipt_sha256") != json.loads((copy / receipt_rel).read_text())["receipt_sha256"]:
        raise PrepError("readback receipt_sha256 does not match receipt self-digest")
    if obj.get("review_file_sha256") != binding["review_file_sha256"] or files.get(review_rel, {}).get("sha256") != binding["review_file_sha256"]:
        raise PrepError("readback review physical file sha bind mismatch")
    if obj.get("review_self_sha256") != binding["review_self_sha256"]:
        raise PrepError("readback review internal self-digest bind mismatch")
    review_obj = json.loads((copy / review_rel).read_text(encoding="utf-8"))
    if review_obj.get("review_sha256") != binding["review_self_sha256"]:
        raise PrepError("actual review internal self-digest mismatch")
    if jdigest({k: v for k, v in review_obj.items() if k != "review_sha256"}) != binding["review_self_sha256"]:
        raise PrepError("actual review self-digest recompute mismatch")
    if obj.get("surface_sha256") != binding["surface_sha256"] or files.get(surface_rel, {}).get("sha256") != binding["surface_sha256"]:
        raise PrepError("readback surface sha bind mismatch")
    for role, rel in binding["output_rels"].items():
        if obj["outputs"][role]["path"] != rel or obj["outputs"][role]["sha256"] != files.get(rel, {}).get("sha256"):
            raise PrepError(f"readback output binding mismatch {role}")
    return {"receipt_rel": receipt_rel, "review_rel": review_rel, "surface_rel": surface_rel,
            "output_rels": binding["output_rels"], "all_bindings_match": True}


def verify_post_step(plan, step, prev_state, post_state, stdout_bytes, copy):
    if step.get("command", {}).get("cwd") != str(copy):
        raise PrepError("step cwd pin mismatch in post")
    stdout_obj = validate_stdout_spec(step, stdout_bytes)
    readback_ok = validate_readback_binding(step, stdout_obj, post_state, copy)
    pre_w, post_w = prev_state["worktree"], post_state["worktree"]
    pre_g, post_g = prev_state["git"], post_state["git"]
    exp_files = {r["rel"]: r for r in step["expected_new_files"]}
    exp_dirs = {r["rel"]: r for r in step["expected_new_dirs"]}
    new_files = sorted(set(post_w["files"]) - set(pre_w["files"]))
    gone_files = sorted(set(pre_w["files"]) - set(post_w["files"]))
    changed_files = sorted(p for p in set(pre_w["files"]) & set(post_w["files"]) if pre_w["files"][p] != post_w["files"][p])
    new_dirs = sorted(set(post_w["dirs"]) - set(pre_w["dirs"]))
    gone_dirs = sorted(set(pre_w["dirs"]) - set(post_w["dirs"]))
    if new_files != sorted(exp_files) or gone_files or changed_files:
        raise PrepError(f"file delta mismatch new={new_files} gone={gone_files[:3]} changed={changed_files[:3]}")
    if new_dirs != sorted(exp_dirs) or gone_dirs:
        raise PrepError(f"dir delta mismatch new={new_dirs} expected={sorted(exp_dirs)} gone={gone_dirs[:3]}")
    observed_new = []
    for rel, spec in exp_files.items():
        row = post_w["files"][rel]
        if row["mode"] != spec["mode"] or row["nlink"] != 1:
            raise PrepError(f"new file mode/nlink mismatch {rel}: {row}")
        if spec.get("bytes") is not None and row["bytes"] != spec["bytes"]:
            raise PrepError(f"new file bytes pin mismatch {rel}: {row['bytes']} != {spec['bytes']}")
        if spec.get("sha256") is not None and row["sha256"] != spec["sha256"]:
            raise PrepError(f"new file sha pin mismatch {rel}: {row['sha256']} != {spec['sha256']}")
        if spec.get("nonempty") and row["bytes"] <= 0:
            raise PrepError(f"new file empty {rel}")
        p = copy / rel
        if p.is_symlink() or not p.is_file() or p.stat().st_nlink != 1:
            raise PrepError(f"new file alias/type {rel}")
        if spec.get("json_object"):
            try:
                obj = json.loads(p.read_text(encoding="utf-8"))
            except Exception as exc:
                raise PrepError(f"new json invalid {rel}: {exc}") from exc
            if not isinstance(obj, dict):
                raise PrepError(f"new json not object {rel}")
            for k, v in spec.get("json_fixed_fields", {}).items():
                if obj.get(k) != v:
                    raise PrepError(f"new json fixed field mismatch {rel}.{k}")
            jca = spec.get("json_count_array")
            if jca:
                cnt = obj.get(jca["count_field"])
                arr = obj.get(jca["array_field"])
                if type(cnt) is not int or cnt < jca.get("min_count", 0) or not isinstance(arr, list) or len(arr) != cnt:
                    raise PrepError(f"new json count/array mismatch {rel}")
        observed_new.append({"rel": rel, "bytes": row["bytes"], "sha256": row["sha256"],
                             "mode": row["mode"], "nlink": row["nlink"]})
    for rel, spec in exp_dirs.items():
        n = post_w["nodes"].get(rel)
        if n is None or n["kind"] != "dir" or post_w["dir_modes"].get(rel) != spec["mode"]:
            raise PrepError(f"new dir node/mode mismatch {rel}: {n}")
    for rel in pre_w["files"]:
        if post_w["files"].get(rel) != pre_w["files"][rel]:
            raise PrepError(f"pre-existing file row changed {rel}")
        if post_w["nodes"].get(rel) != pre_w["nodes"][rel]:
            raise PrepError(f"pre-existing file node changed {rel}")
    allowed = set(step.get("allowed_existing_dir_metadata_change", []))
    for d in pre_w["dirs"]:
        if post_w["nodes"].get(d) is None:
            raise PrepError(f"pre-existing dir missing {d}")
        pn, qn = pre_w["nodes"][d], post_w["nodes"][d]
        if d in allowed:
            for k in ("dev", "ino", "mode", "kind"):
                if pn[k] != qn[k]:
                    raise PrepError(f"allowed dir changed {k} {d}")
        else:
            if pn != qn:
                raise PrepError(f"unexpected existing dir metadata change {d}")
    if post_w["bad"] or post_g["bad"]:
        raise PrepError("post symlink/nonregular present")
    if any(r["nlink"] != 1 for r in post_w["files"].values()) or any(r["nlink"] != 1 for r in post_g["files"].values()):
        raise PrepError("post nlink>1")
    if not all(m == "0o775" for m in post_w["dir_modes"].values()):
        raise PrepError("post dir mode not 0o775")
    if any("__pycache__" in p.split("/") or p.endswith(".pyc") for p in post_w["files"]):
        raise PrepError("post pycache/pyc present")
    preserved = verify_pin_list(copy, plan["preserved_pins"])
    if post_g != pre_g:
        raise PrepError("warmed Git DB changed during step")
    bg = plan["baseline_git"]
    if (post_g["inventory_sha256"], post_g["content_digest"], post_g["dirs_digest"],
        post_state["index_sha256"]) != (bg["inventory_sha256"], bg["content_digest"], bg["dirs_digest"], bg["index_sha256"]):
        raise PrepError("post Git DB differs plan baseline")
    delta = step["expected_count_delta"]
    if post_w["count"] != pre_w["count"] + delta["files"] or post_w["dir_count"] != pre_w["dir_count"] + delta["dirs"]:
        raise PrepError("post count delta mismatch")
    return {
        "status": "POST_PASS", "step_key": step["key"], "utc": utc(),
        "pre_state_hashes": state_hashes(prev_state), "post_state_hashes": state_hashes(post_state),
        "new_files": observed_new, "new_dirs": sorted(exp_dirs),
        "gone_files": [], "changed_existing_files": [], "removed_dirs": [],
        "allowed_existing_dir_metadata_change": sorted(allowed),
        "git_db_unchanged": True, "preserved_pins": preserved,
        "stdout_spec_valid": True, "stdout_json": stdout_obj,
        "readback_binding": readback_ok,
        "counts": {"files": post_w["count"], "dirs": post_w["dir_count"], "bytes": post_w["total_bytes"]},
    }


def raw_names(step):
    r = step["raw_files"]
    return r


def write_refusal(stage, exc, extra):
    d = SOOP / "refusals"
    d.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    payload = {"schema": "rephase-1-reader-source-sequence-refusal-v1", "utc": utc(), "stage": stage,
               "error": {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()},
               "extra": extra}
    for i in range(1000):
        name = f"refusal-{stage}-{stamp}.json" if i == 0 else f"refusal-{stage}-{stamp}-{i}.json"
        p = d / name
        if p.exists():
            continue
        try:
            write_json_x(p, payload)
            return p
        except FileExistsError:
            continue
    raise PrepError("could not write unique refusal")


def run_sequence(plan_arg, confirmation_arg, run_dir_arg):
    plan_path = pathlib.Path(plan_arg) if plan_arg else SOOP / "plan.json"
    conf_path = pathlib.Path(confirmation_arg)
    rd = sc = None
    plan = None
    stage = "pre-run"
    try:
        plan = read_json_regular(plan_path, "plan")
        confirm = read_json_regular(conf_path, "confirmation")
        verify_own_v5_blocks()
        ids = validate_plan_confirmation(plan, confirm, plan_path, conf_path)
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
        print(json.dumps({"status": "REFUSED", "stage": stage, "error": f"{type(exc).__name__}: {exc}"}, indent=2))
        return 1
    os.umask(CHILD_UMASK)
    copy = pathlib.Path(plan["paths"]["candidate_work"]).resolve()
    plan_sha = s256_file(plan_path)
    conf_sha = s256_file(conf_path)
    run_dir_real = rd.resolve()
    summary = {
        "schema": "rephase-1-reader-source-sequence-run-v1", "status": "RUNNING",
        "operation": OPERATION, "scope": SCOPE, "started_utc": utc(),
        "plan_sha256": plan_sha, "confirmation_sha256": conf_sha,
        "supervisor_sha256": s256_file(SCRIPT), "run_dir": str(rd), "scratch": str(sc),
        "child_umask": "0o002", "steps": {}, "completed_steps": [], "failures": [],
    }

    def write_failure(step_key, stage_name, exc, extra=None):
        name = ("execute-failure.json" if step_key is None else
                next((s["raw_files"] for s in plan.get("steps", []) if s["key"] == step_key), {}).get("failure", f"{step_key}-failure.json"))
        rec = {"schema": "rephase-1-reader-source-sequence-failure-v1", "status": "FAILED",
               "step_key": step_key, "stage": stage_name, "utc": utc(),
               "plan_sha256": plan_sha, "confirmation_sha256": conf_sha,
               "error": {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}}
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
                          "failure_file": str(fp), "error": f"{type(exc).__name__}: {exc}"},
                         ensure_ascii=False, indent=2))
        return 1

    try:
        stage = "initial-baseline"
        prev_state = snapshot_state(copy)
        bw, bg = plan["baseline_worktree"], plan["baseline_git"]
        if not all([
            prev_state["worktree"]["count"] == bw["files"], prev_state["worktree"]["dir_count"] == bw["dirs"],
            prev_state["worktree"]["total_bytes"] == bw["total_bytes"],
            prev_state["worktree"]["inventory_sha256"] == bw["inventory_sha256"],
            prev_state["worktree"]["content_digest"] == bw["content_digest"],
            prev_state["worktree"]["dirs_digest"] == bw["dirs_digest"],
            prev_state["worktree"]["nodes_meta_digest"] == bw["nodes_meta_digest"],
            prev_state["git"]["count"] == bg["files"], prev_state["git"]["dir_count"] == bg["dirs"],
            prev_state["git"]["total_bytes"] == bg["total_bytes"],
            prev_state["git"]["inventory_sha256"] == bg["inventory_sha256"],
            prev_state["git"]["content_digest"] == bg["content_digest"],
            prev_state["git"]["dirs_digest"] == bg["dirs_digest"],
            prev_state["index_sha256"] == bg["index_sha256"],
        ]):
            raise PrepError("initial copy does not match plan post-review baseline")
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
                step_summary["DATA"] = {"path": str(rd / files["data"]), "sha256": s256_file(rd / files["data"])}
                stage = f"{key}:marker"
                marker = rd / files["marker"]
                write_json_x(marker, {"schema": "rephase-1-reader-source-sequence-marker-v1",
                                      "step_key": key, "kind": step["kind"], "operation": OPERATION,
                                      "created_utc": utc(), "plan_sha256": plan_sha,
                                      "confirmation_sha256": conf_sha,
                                      "code_sha256": step["command"]["code_sha256"],
                                      "argv_prefix": step["command"]["argv"][:3],
                                      "cwd": step["command"]["cwd"],
                                      "timeout_sec": step["command"]["timeout_sec"],
                                      "term_grace_sec": step["command"]["term_grace_sec"],
                                      "previous_post_hashes": state_hashes(prev_state),
                                      "exclusive": True})
                step_summary["marker"] = {"path": str(marker), "bytes": marker.stat().st_size,
                                          "sha256": s256_file(marker)}
                stage = f"{key}:REAL"
                rrec = real_preflight(plan, step, prev_state, marker, copy)
                write_json_x(rd / files["real"], rrec)
                step_summary["REAL"] = {"path": str(rd / files["real"]), "sha256": s256_file(rd / files["real"])}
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
                if (not isinstance(child, dict) or child.get("timed_out") or child.get("returncode") != 0
                        or child.get("exception") or not child.get("leader_reaped")
                        or child.get("group_cleanup_failed") or child.get("group_gone_after_reap") is not True
                        or child.get("residual_members_at_normal_exit")):
                    raise PrepError(f"child supervision failure rc={child.get('returncode') if isinstance(child, dict) else 'non-dict'} "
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
                    "schema": "rephase-1-reader-source-sequence-step-post-v1",
                    "step_key": key, "utc": utc(), "post": post_rec,
                    "stdout_json": json.loads(stdout_bytes.decode("utf-8")),
                })
                step_summary.update({"status": "PASS", "post": post_rec,
                                     "post_file": {"path": str(rd / files["post"]),
                                                   "sha256": s256_file(rd / files["post"])},
                                     "post_state_hashes": state_hashes(post_state)})
                summary["completed_steps"].append(key)
                prev_state = post_state
            except BaseException as exc:
                extra = {"marker_exists": (rd / files["marker"]).exists(),
                         "raw_files_present": [n for n in (files["stdout"], files["stderr"], files["supervision"])
                                               if (rd / n).exists()]}
                return write_failure(key, stage, exc, extra)
        summary.update({"status": "SOURCE_SEQUENCE_PASS", "finished_utc": utc(),
                        "final_state_hashes": state_hashes(prev_state),
                        "note": "SP full CLI -> SP receipt readback -> W34 full CLI -> W34 receipt readback; no PDF or State transition"})
        write_json_x(rd / "run-evidence.json", summary)
        print(json.dumps({"status": summary["status"], "run_evidence": str(rd / "run-evidence.json"),
                          "completed_steps": summary["completed_steps"],
                          "final_state_hashes": summary["final_state_hashes"]}, ensure_ascii=False, indent=2))
        return 0
    except BaseException as exc:
        return write_failure(None, stage, exc)


def main():
    ap = argparse.ArgumentParser(description="Source sequence supervisor using pinned v5 run_supervised blocks only")
    ap.add_argument("--plan", default=None)
    ap.add_argument("--confirmation", required=True)
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    return run_sequence(args.plan, args.confirmation, args.run_dir)


if __name__ == "__main__":
    sys.exit(main())
