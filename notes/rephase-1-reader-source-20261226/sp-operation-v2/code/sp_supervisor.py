#!/usr/bin/env python3
"""Small reusable SP plan executor: pinned v5 run_supervised function only.

Pinned blocks below are copied byte-identically from real-prep-v5/code/real_supervisor_v5.py
(no old planner/data/execute/smoke runner imported or executed). Generic single-child
execution uses plan-declared command/timeout/expected deltas so later source/receipt scope
can supply a new plan without changing supervision. No project imports, no reconstruct Git,
no network, no retries or cleanup.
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
SPOP = WS / "notes/rephase-1-reader-source-20261226/sp-operation-v2"
SCRIPT = pathlib.Path(__file__).resolve()
PLAN_SCHEMA = "rephase-1-reader-source-sp-execution-plan-v1"
CONFIRM_SCHEMA = "rephase-1-reader-source-sp-confirmation-v1"
CHILD_UMASK = 0o002
PYTHONUSERBASE = "/home/eariver/.local"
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
        raise PrepError(f"{label} not JSON object")
    return obj


def walk_tree(root, skip_root_git=True):
    root = pathlib.Path(root)
    if root.is_symlink() or not root.is_dir():
        raise PrepError(f"inventory root invalid {root}")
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
                sz = int(st.st_size)
                files[rel] = {"bytes": sz, "sha256": s256_file(pathlib.Path(e.path)),
                              "mode": mode, "nlink": int(st.st_nlink)}
                total += sz
            else:
                bad.append(rel)

    rec(root, "")
    return {
        "files": files, "dirs": sorted(dirs), "dir_modes": dir_modes, "nodes": nodes,
        "bad": bad, "count": len(files), "dir_count": len(dirs), "total_bytes": total,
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
                        "verify_route_post", "verify_sp_data"):
                forbidden.append(name)
    if found != V5_BLOCK_PINS:
        raise PrepError(f"pinned v5 blocks mismatch: {found}")
    if forbidden:
        raise PrepError(f"old v5 runner functions present: {forbidden}")
    return {"v5_source": V5_SOURCE, "v5_blocks_verified": True,
            "old_runner_functions_absent": True}


def validate_plan_and_confirmation(plan, confirm, plan_path, conf_path):
    if plan.get("schema") != PLAN_SCHEMA:
        raise PrepError(f"plan schema mismatch: {plan.get('schema')!r}")
    if plan.get("scope") != confirm.get("approved_scope"):
        raise PrepError("confirmation approved_scope mismatch")
    if not isinstance(plan.get("scope"), str) or not plan["scope"].startswith("SP_"):
        raise PrepError(f"unsupported plan scope: {plan.get('scope')!r}")
    sup = plan.get("supervisor") or {}
    if sup.get("path") != str(SCRIPT.relative_to(WS)) or sup.get("sha256") != s256_file(SCRIPT):
        raise PrepError("plan supervisor script path/hash mismatch")
    required = {
        "schema_version": CONFIRM_SCHEMA,
        "verdict": "PASS",
        "independent_of_author_and_implementer": True,
        "plan_sha256": s256_file(plan_path),
        "supervisor_sha256": s256_file(SCRIPT),
        "baseline_worktree_inventory_sha256": plan["baseline_worktree"]["inventory_sha256"],
        "baseline_git_inventory_sha256": plan["baseline_git"]["inventory_sha256"],
        "approved_scope": plan["scope"],
    }
    for k, v in required.items():
        if confirm.get(k) != v:
            raise PrepError(f"confirmation mismatch {k}")
    if not isinstance(confirm.get("confirmed_utc"), str) or not confirm["confirmed_utc"].endswith("Z"):
        raise PrepError("confirmation confirmed_utc invalid")
    if plan.get("confirmation", {}).get("required_before_execute") is not True or \
            plan.get("confirmation", {}).get("schema_version") != CONFIRM_SCHEMA:
        raise PrepError("plan confirmation rule mismatch")
    if not (plan.get("marker_and_raw", {}).get("marker", {}).get("exclusive") is True
            and plan.get("marker_and_raw", {}).get("retry_allowed") is False
            and plan.get("marker_and_raw", {}).get("cleanup_allowed") is False):
        raise PrepError("plan marker/failure rule mismatch")
    return {"plan_sha256": s256_file(plan_path), "confirmation_sha256": s256_file(conf_path),
            "supervisor_sha256": s256_file(SCRIPT)}


def validate_run_paths(plan, run_dir_arg):
    rp = plan["run_paths"]
    rd = pathlib.Path(run_dir_arg)
    parent = pathlib.Path(rp["run_dir_parent"])
    if parent.resolve() != SPOP.resolve():
        raise PrepError("plan run_dir_parent is not sp-operation")
    prefix = rp["run_dir_prefix"]
    if rd.is_symlink() or os.path.lexists(rd) or rd.parent.resolve() != SPOP.resolve() or not rd.name.startswith(prefix):
        raise PrepError(f"run_dir must be fresh direct child {prefix}* of sp-operation")
    forbidden = [pathlib.Path(plan["paths"]["candidate_work"]),
                 pathlib.Path(plan["paths"]["source_corrected_copy"]),
                 pathlib.Path(plan["paths"]["candidate_work"]) / ".git",
                 pathlib.Path(plan["paths"]["source_corrected_copy"]) / ".git",
                 WS / ".git"]
    for f in forbidden:
        if path_inside(rd, f):
            raise PrepError(f"run_dir inside forbidden path {f}")
    rd_real = os.path.realpath(rd)
    if rd_real != str(rd.parent.resolve() / rd.name) or not path_inside(rd_real, SPOP):
        raise PrepError("run_dir realpath/containment invalid")
    suffix = rd.name[len(prefix):] if rd.name.startswith(prefix) else rd.name
    scratch = pathlib.Path(rp["scratch_template"].replace("{suffix}", suffix))
    if os.path.lexists(scratch) or scratch.is_symlink() or not path_inside(scratch, "/tmp/opencode"):
        raise PrepError("scratch must be fresh under /tmp/opencode")
    for f in forbidden + [SPOP, WS]:
        if path_inside(scratch, f):
            raise PrepError(f"scratch inside forbidden path {f}")
    if path_inside(scratch, plan["paths"]["packet"]):
        raise PrepError("scratch inside packet")
    return rd, scratch


def resolve_env(template, scratch, plan):
    out = {}
    for k, v in template.items():
        if isinstance(v, str):
            out[k] = v.replace("{scratch}", str(scratch))
        else:
            out[k] = v
    for bad in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
                "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_CEILING_DIRECTORIES"):
        if bad in out:
            raise PrepError(f"forbidden env override present: {bad}")
    checks = {
        "HOME_isolated": path_inside(out.get("HOME", ""), scratch) and out.get("HOME") != str(scratch),
        "TMPDIR_isolated": path_inside(out.get("TMPDIR", ""), scratch) and out.get("TMPDIR") != str(scratch),
        "XDG_isolated": path_inside(out.get("XDG_CONFIG_HOME", ""), scratch) and out.get("XDG_CONFIG_HOME") != str(scratch),
        "PYTHONUSERBASE": out.get("PYTHONUSERBASE") == PYTHONUSERBASE,
        "PYTHONDONTWRITEBYTECODE": out.get("PYTHONDONTWRITEBYTECODE") == "1",
        "GIT_NO_LAZY_FETCH": out.get("GIT_NO_LAZY_FETCH") == "1",
        "GIT_OPTIONAL_LOCKS": out.get("GIT_OPTIONAL_LOCKS") == "0",
        "GIT_CONFIG_NOSYSTEM": out.get("GIT_CONFIG_NOSYSTEM") == "1",
        "GIT_CONFIG_GLOBAL": out.get("GIT_CONFIG_GLOBAL") == "/dev/null",
        "GIT_CONFIG_SYSTEM": out.get("GIT_CONFIG_SYSTEM") == "/dev/null",
    }
    if not all(checks.values()):
        raise PrepError(f"env isolation template invalid: {checks}")
    return out


def verify_pin_list(copy, pins):
    out = {}
    for label, spec in pins.items():
        rel = spec["rel"]
        p = copy / rel
        if not p.is_file() or p.is_symlink():
            raise PrepError(f"preserved path missing/symlink {label}: {rel}")
        st = os.lstat(p)
        b = p.read_bytes()
        if len(b) != spec["bytes"] or s256_bytes(b) != spec["sha256"] or st.st_nlink != 1:
            raise PrepError(f"preserved pin mismatch {label}: {rel}")
        if "mode" in spec and mstr(st.st_mode) != spec["mode"]:
            raise PrepError(f"preserved pin mode mismatch {label}: {rel}")
        out[label] = {"rel": rel, "bytes": len(b), "sha256": s256_bytes(b), "mode": mstr(st.st_mode)}
    return out


def verify_preconditions(plan, pre_wt, pre_git):
    cp = pathlib.Path(plan["paths"]["candidate_work"])
    if os.path.realpath(cp) != str(cp):
        raise PrepError("candidate copy realpath mismatch")
    gd = cp / ".git"
    if os.path.lexists(gd / "commondir") or os.path.lexists(gd / "objects/info/alternates") or os.path.lexists(gd / "worktrees"):
        raise PrepError("commondir/alternates/worktrees present")
    if os.path.lexists(gd / "index.lock"):
        raise PrepError("index.lock present")
    if (gd / "HEAD").read_text() != "0ba0018d250c464823e4b35280742c005d290dfb\n":
        raise PrepError("HEAD raw mismatch")
    if (gd / "shallow").read_text().strip() != "774dd39a951c9ac3818e83dfffd4c7666efb0a20":
        raise PrepError("shallow mismatch")
    bw = plan["baseline_worktree"]
    bg = plan["baseline_git"]
    checks = {
        "worktree_baseline_exact": all([
            pre_wt["count"] == bw["files"], pre_wt["dir_count"] == bw["dirs"],
            pre_wt["total_bytes"] == bw["total_bytes"], pre_wt["inventory_sha256"] == bw["inventory_sha256"],
            pre_wt["content_digest"] == bw["content_digest"], pre_wt["dirs_digest"] == bw["dirs_digest"],
            pre_wt["nodes_meta_digest"] == bw["nodes_meta_digest"],
        ]),
        "git_baseline_exact": all([
            pre_git["count"] == bg["files"], pre_git["dir_count"] == bg["dirs"],
            pre_git["total_bytes"] == bg["total_bytes"], pre_git["inventory_sha256"] == bg["inventory_sha256"],
            pre_git["content_digest"] == bg["content_digest"], pre_git["dirs_digest"] == bg["dirs_digest"],
        ]),
        "index_pin": (s256_file(gd / "index") == bg["index_sha256"]
                      and (gd / "index").stat().st_size == bg["index_bytes"]
                      and mstr(os.lstat(gd / "index").st_mode) == bg["index_mode"]),
        "no_bad_or_pycache": len(pre_wt["bad"]) == 0 and len(pre_git["bad"]) == 0
        and not any("__pycache__" in p.split("/") or p.endswith(".pyc") for p in pre_wt["files"]),
        "all_nlink_one": all(r["nlink"] == 1 for r in pre_wt["files"].values())
        and all(r["nlink"] == 1 for r in pre_git["files"].values()),
        "dirs_mode_0o775": all(m == "0o775" for m in pre_wt["dir_modes"].values())
        and all(m == "0o775" for m in pre_git["dir_modes"].values()),
        "required_absent": all(not os.path.lexists(cp / p) for p in plan["required_absent_paths"]),
        "kept_dirs": all((cp / d).is_dir() and not (cp / d).is_symlink()
                         and mstr(os.lstat(cp / d).st_mode) == plan["pins"]["intact_sp_publication_dirs_mode"]
                         for d in plan["pins"]["kept_existing_dirs"]),
        "output_absent": not os.path.lexists(cp / plan["route"]["output"]),
        "input_state_exist": (cp / plan["route"]["input"]).is_file()
        and (cp / plan["route"]["state"]).is_file(),
        "entrypoint_pin": s256_file(cp / plan["route"]["script"]) == plan["route"]["script_sha256"]
        and s256_file(cp / plan["route"]["script"]) == plan["entrypoint"]["sha256"],
        "baseline_warm_pin": (lambda p: p.is_file() and not p.is_symlink()
                              and p.stat().st_size == plan["pins"]["baseline_warm"]["bytes"]
                              and s256_file(p) == plan["pins"]["baseline_warm"]["sha256"])(
                              WS / plan["paths"]["baseline_warm"]),
        "sp_machine_pin": (lambda p: p.is_file() and not p.is_symlink()
                           and p.stat().st_size == plan["pins"]["sp_machine"]["bytes"]
                           and s256_file(p) == plan["pins"]["sp_machine"]["sha256"])(
                           WS / plan["pins"]["sp_machine"]["path"]),
    }
    preserved = verify_pin_list(cp, plan["preserved_pins"])
    git_only_path = cp / "review-data-retained/git-only-retained-inventory-20261204T013614Z.json"
    if not git_only_path.is_file() or git_only_path.is_symlink():
        raise PrepError("git-only inventory missing")
    go = json.loads(git_only_path.read_text())
    go_paths = [r["path"] for r in go["files"]]
    checks["git_only_45_absent"] = len(go_paths) == 45 and sum(1 for p in go_paths if not os.path.lexists(cp / p)) == 45
    if not all(checks.values()):
        raise PrepError(f"preflight baseline check failed: {[k for k, v in checks.items() if not v]}")
    return {"baseline_checks": checks, "preserved_pins": preserved,
            "baseline_worktree": {k: pre_wt[k] for k in ("count", "dir_count", "total_bytes", "inventory_sha256",
                                                         "content_digest", "dirs_digest", "nodes_meta_digest")},
            "baseline_git": {k: pre_git[k] for k in ("count", "dir_count", "total_bytes", "inventory_sha256",
                                                     "content_digest", "dirs_digest")},
            "index_sha256": s256_file(gd / "index")}


def verify_stdout(stdout_bytes, plan, stderr_bytes):
    if len(stderr_bytes) != plan["command"].get("expected_stderr_bytes", 0):
        raise PrepError(f"child stderr bytes {len(stderr_bytes)} != expected {plan['command'].get('expected_stderr_bytes', 0)}")
    try:
        obj = json.loads(stdout_bytes.decode("utf-8"))
    except Exception as exc:
        raise PrepError(f"child stdout invalid JSON: {exc}") from exc
    expected = plan["command"]["expected_stdout_json"]
    keys = plan["command"]["expected_stdout_keys"]
    if not isinstance(obj, dict) or sorted(obj.keys()) != sorted(keys) or obj != expected:
        raise PrepError(f"child stdout JSON contract mismatch: {obj!r}")
    return obj


def check_child_record(child):
    if not isinstance(child, dict):
        raise PrepError("run_supervised returned non-dict")
    if (child.get("timed_out") or child.get("returncode") != 0 or child.get("exception")
            or not child.get("leader_reaped") or child.get("group_cleanup_failed")
            or child.get("group_gone_after_reap") is not True
            or child.get("residual_members_at_normal_exit")):
        raise PrepError(f"child supervision failed: rc={child.get('returncode')!r} timed_out={child.get('timed_out')!r} "
                        f"cleanup_failed={child.get('group_cleanup_failed')!r} group_gone={child.get('group_gone_after_reap')!r} "
                        f"reaped={child.get('leader_reaped')!r} residual={child.get('residual_members_at_normal_exit')!r} "
                        f"exception={child.get('exception')!r}")
    return True


def verify_post(plan, pre_wt, post_wt, pre_git, post_git, stdout_bytes):
    cp = pathlib.Path(plan["paths"]["candidate_work"])
    new_files = sorted(set(post_wt["files"]) - set(pre_wt["files"]))
    gone_files = sorted(set(pre_wt["files"]) - set(post_wt["files"]))
    changed_files = sorted(p for p in set(pre_wt["files"]) & set(post_wt["files"])
                           if pre_wt["files"][p] != post_wt["files"][p])
    new_dirs = sorted(set(post_wt["dirs"]) - set(pre_wt["dirs"]))
    gone_dirs = sorted(set(pre_wt["dirs"]) - set(post_wt["dirs"]))
    exp_new = sorted(plan["expected_delta"]["new_files"], key=lambda r: r["rel"])
    exp_new_dirs = sorted(plan["expected_delta"].get("new_dirs", []))
    if new_files != [r["rel"] for r in exp_new]:
        raise PrepError(f"new files mismatch: {new_files} != {[r['rel'] for r in exp_new]}")
    if gone_files or changed_files:
        raise PrepError(f"unexpected removed/changed files: gone={gone_files[:3]} changed={changed_files[:3]}")
    if new_dirs != exp_new_dirs or gone_dirs:
        raise PrepError(f"dir delta mismatch new={new_dirs} expected={exp_new_dirs} gone={gone_dirs[:3]}")
    out_rows = {}
    for row in exp_new:
        rel = row["rel"]
        actual = post_wt["files"][rel]
        expected_row = {"bytes": row["bytes"], "sha256": row["sha256"], "mode": row["mode"], "nlink": 1}
        if actual != expected_row:
            raise PrepError(f"new file pin mismatch {rel}: {actual} != {expected_row}")
        p = cp / rel
        if p.is_symlink() or not p.is_file() or p.stat().st_nlink != 1:
            raise PrepError(f"new file alias/type mismatch {rel}")
        out_rows[rel] = actual
    # pre-existing file rows and nodes exact
    for rel in pre_wt["files"]:
        if post_wt["files"].get(rel) != pre_wt["files"][rel]:
            raise PrepError(f"pre-existing file content/mode changed {rel}")
        if post_wt["nodes"].get(rel) != pre_wt["nodes"][rel]:
            raise PrepError(f"pre-existing file node metadata changed {rel}")
    # allowed metadata-changed dirs = immediate parents of new files/new dirs
    allowed_meta_dirs = set()
    for rel in new_files + new_dirs:
        par = str(pathlib.PurePosixPath(rel).parent)
        if par != "." and par in pre_wt["dirs"]:
            allowed_meta_dirs.add(par)
    plan_allowed = set(plan.get("metadata_changed_dirs_allowed_derived", []))
    if allowed_meta_dirs != plan_allowed:
        raise PrepError(f"allowed dir metadata set mismatch: {sorted(allowed_meta_dirs)} != {sorted(plan_allowed)}")
    for d in pre_wt["dirs"]:
        if post_wt["nodes"].get(d) is None:
            raise PrepError(f"pre-existing dir missing {d}")
        pn, qn = pre_wt["nodes"][d], post_wt["nodes"][d]
        if d in allowed_meta_dirs:
            for k in ("dev", "ino", "mode", "kind"):
                if pn[k] != qn[k]:
                    raise PrepError(f"allowed-meta dir changed {k} {d}")
        else:
            if pn != qn:
                raise PrepError(f"unexpected dir node metadata change {d}")
    for d in new_dirs:
        n = post_wt["nodes"].get(d)
        if n is None or n["kind"] != "dir":
            raise PrepError(f"new dir invalid {d}")
        if plan.get("expected_delta", {}).get("new_dir_modes"):
            want = plan["expected_delta"]["new_dir_modes"].get(d)
            if want and n["mode"] != want:
                raise PrepError(f"new dir mode mismatch {d}")
    if len(post_wt["bad"]) or any(r["nlink"] != 1 for r in post_wt["files"].values()):
        raise PrepError("post worktree bad/alises")
    if any("__pycache__" in p.split("/") or p.endswith(".pyc") for p in post_wt["files"]):
        raise PrepError("post pycache/pyc present")
    # Required absent + preserved pins + output
    for rel in plan["required_absent_paths"]:
        if os.path.lexists(cp / rel):
            raise PrepError(f"required absent path present after child: {rel}")
    preserved = verify_pin_list(cp, plan["preserved_pins"])
    for rel, row in out_rows.items():
        p = cp / rel
        if len(p.read_bytes()) != row["bytes"] or s256_file(p) != row["sha256"]:
            raise PrepError(f"post output bytes mismatch {rel}")
    for d in plan["pins"]["kept_existing_dirs"]:
        if not (cp / d).is_dir() or (cp / d).is_symlink():
            raise PrepError(f"kept dir missing after child {d}")
    # Git DB exact equality including metadata
    git_equal = (post_git["files"] == pre_git["files"] and post_git["dirs"] == pre_git["dirs"]
                 and post_git["dir_modes"] == pre_git["dir_modes"]
                 and post_git["inventory_sha256"] == pre_git["inventory_sha256"]
                 and post_git["content_digest"] == pre_git["content_digest"]
                 and post_git["dirs_digest"] == pre_git["dirs_digest"]
                 and post_git["nodes_meta_digest"] == pre_git["nodes_meta_digest"])
    if not git_equal:
        raise PrepError("warmed .git DB changed during child/post")
    if plan["expected_delta"].get("expected_post_counts"):
        expc = plan["expected_delta"]["expected_post_counts"]
        if (post_wt["count"], post_wt["dir_count"], post_wt["total_bytes"]) != (
                expc["files"], expc["dirs"], expc["total_bytes"]):
            raise PrepError("post counts/bytes differ from expected")
    return {
        "new_files": new_files, "new_dirs": new_dirs, "gone_files": [], "gone_dirs": [],
        "changed_existing_files": [],
        "allowed_metadata_changed_dirs": sorted(allowed_meta_dirs),
        "preserved_pins": preserved,
        "worktree": {k: post_wt[k] for k in ("count", "dir_count", "total_bytes", "inventory_sha256",
                                             "content_digest", "dirs_digest", "nodes_meta_digest")},
        "git": {k: post_git[k] for k in ("count", "dir_count", "total_bytes", "inventory_sha256",
                                         "content_digest", "dirs_digest")} | {
            "index_sha256": s256_file(cp / ".git/index"),
            "index_bytes": (cp / ".git/index").stat().st_size,
            "git_db_equal_to_pre": True,
        },
        "output": out_rows,
    }


def raw_names(plan):
    raw = plan["marker_and_raw"]["raw_files"]
    def find(suffix):
        hits = [n for n in raw if n.endswith(suffix)]
        if len(hits) != 1:
            raise PrepError(f"plan raw file suffix mismatch {suffix}: {hits}")
        return hits[0]
    return {
        "stdout": find(".stdout.log"), "stderr": find(".stderr.log"),
        "supervision": find("-supervision.json"), "failure": find("-failure.json"),
        "run_evidence": "run-evidence.json",
        "marker": plan["marker_and_raw"]["marker"]["name"],
    }


def write_refusal(stage, exc, extra):
    d = SPOP / "refusals"
    d.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    payload = {"schema": "rephase-1-reader-source-sp-refusal-v1", "utc": utc(), "stage": stage,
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
    raise PrepError("could not write unique refusal evidence")


def execute_plan(plan_arg, confirmation_arg, run_dir_arg):
    plan_path = pathlib.Path(plan_arg) if plan_arg else SPOP / "plan.json"
    conf_path = pathlib.Path(confirmation_arg)
    rd = sc = None
    plan = None
    stage = "pre-run"
    try:
        plan = read_json_regular(plan_path, "plan")
        confirm = read_json_regular(conf_path, "confirmation")
        verify_own_v5_blocks()
        ids = validate_plan_and_confirmation(plan, confirm, plan_path, conf_path)
        names = raw_names(plan)
        rd, sc = validate_run_paths(plan, run_dir_arg)
        os.makedirs(sc)
        for d in ("git-cwd", "iso-home", "iso-tmp", "iso-xdg"):
            os.mkdir(sc / d)
        os.mkdir(rd, 0o775)
    except BaseException as exc:
        try:
            write_refusal(stage, exc, {"plan": str(plan_path), "confirmation": str(conf_path),
                                       "run_dir": str(run_dir_arg)})
        except BaseException:
            pass
        print(json.dumps({"status": "REFUSED", "stage": stage, "error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False, indent=2))
        return 1
    os.umask(CHILD_UMASK)
    plan_sha = s256_file(plan_path)
    conf_sha = s256_file(conf_path)
    summary = {
        "schema": "rephase-1-reader-source-sp-run-evidence-v1",
        "status": "RUNNING", "scope": plan["scope"], "route_key": plan["route_key"],
        "started_utc": utc(), "plan_sha256": plan_sha, "confirmation_sha256": conf_sha,
        "supervisor_sha256": s256_file(SCRIPT), "run_dir": str(rd), "scratch": str(sc),
        "child_umask": "0o002", "marker": None, "preflight": None, "child": None,
        "stdout": None, "stderr": None, "post": None,
        "raw_paths": {"stdout": str(rd / names["stdout"]), "stderr": str(rd / names["stderr"]),
                      "supervision": str(rd / names["supervision"]), "failure": str(rd / names["failure"]),
                      "run_evidence": str(rd / names["run_evidence"]), "marker": str(rd / names["marker"])},
    }

    def failure(stage_name, exc, extra=None):
        rec = {"schema": "rephase-1-reader-source-sp-failure-v1", "status": "FAILED",
               "stage": stage_name, "utc": utc(), "plan_sha256": plan_sha,
               "confirmation_sha256": conf_sha,
               "error": {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}}
        if extra:
            rec.update(extra)
        fp = rd / names["failure"]
        if not fp.exists():
            try:
                write_json_x(fp, rec)
            except BaseException:
                pass
        summary.update({"status": "FAILED", "failure_stage": stage_name, "failure_file": str(fp),
                        "failure": rec["error"], "finished_utc": utc()})
        ep = rd / names["run_evidence"]
        if not ep.exists():
            try:
                write_json_x(ep, summary)
            except BaseException:
                pass
        print(json.dumps({"status": "FAILED", "stage": stage_name, "failure_file": str(fp),
                          "error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False, indent=2))
        return 1

    try:
        # Exclusive marker created BEFORE preflight and child.
        marker = rd / names["marker"]
        write_json_x(marker, {"schema": "rephase-1-reader-source-sp-marker-v1",
                              "route_key": plan["route_key"], "scope": plan["scope"],
                              "created_utc": utc(), "plan_sha256": plan_sha,
                              "confirmation_sha256": conf_sha, "argv": plan["command"]["argv"],
                              "cwd": plan["command"]["cwd"],
                              "timeout_sec": plan["command"]["timeout_sec"],
                              "term_grace_sec": plan["command"]["term_grace_sec"],
                              "exclusive": True})
        summary["marker"] = {"path": str(marker), "bytes": marker.stat().st_size, "sha256": s256_file(marker)}
        stage = "preflight"
        cp = pathlib.Path(plan["paths"]["candidate_work"])
        pre_wt = walk_tree(cp, True)
        pre_git = walk_tree(cp / ".git", False)
        summary["preflight"] = verify_preconditions(plan, pre_wt, pre_git)
        stage = "child"
        cmd = plan["command"]
        env = resolve_env(cmd["env_template"], sc, plan)
        stdout_path = rd / names["stdout"]
        stderr_path = rd / names["stderr"]
        supervision_path = rd / names["supervision"]
        child = run_supervised(cmd["argv"], pathlib.Path(cmd["cwd"]), env, str(stdout_path),
                               str(stderr_path), str(supervision_path), cmd["timeout_sec"],
                               cmd["term_grace_sec"])
        summary["child"] = child
        check_child_record(child)
        stdout_bytes = stdout_path.read_bytes()
        stderr_bytes = stderr_path.read_bytes()
        summary["stdout"] = {"path": str(stdout_path), "bytes": len(stdout_bytes), "sha256": s256_bytes(stdout_bytes)}
        summary["stderr"] = {"path": str(stderr_path), "bytes": len(stderr_bytes), "sha256": s256_bytes(stderr_bytes)}
        summary["child_stdout_json"] = verify_stdout(stdout_bytes, plan, stderr_bytes)
        stage = "post"
        post_wt = walk_tree(cp, True)
        post_git = walk_tree(cp / ".git", False)
        # verify_post also re-verifies stdout using stderr bytes handled above.
        post_summary = verify_post(plan, pre_wt, post_wt, pre_git, post_git, stdout_bytes)
        summary["post"] = post_summary
        summary.update({"status": "PLANNED_SINGLE_CHILD_PASS", "finished_utc": utc(),
                        "note": "plan-declared single child completed under pinned v5 run_supervised; no retry/cleanup"})
        write_json_x(rd / names["run_evidence"], summary)
        print(json.dumps({"status": summary["status"], "run_evidence": str(rd / names["run_evidence"]),
                          "marker": summary["marker"], "post": post_summary["worktree"]}, ensure_ascii=False, indent=2))
        return 0
    except BaseException as exc:
        extra = {"marker": summary.get("marker"),
                 "raw_files_present": [n for n in (names["stdout"], names["stderr"], names["supervision"])
                                       if (rd / n).exists()]}
        return failure(stage, exc, extra)


def main():
    ap = argparse.ArgumentParser(description="Plan-declared single-child supervisor using pinned v5 run_supervised only")
    ap.add_argument("--plan", default=None)
    ap.add_argument("--confirmation", required=True)
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    return execute_plan(args.plan, args.confirmation, args.run_dir)


if __name__ == "__main__":
    sys.exit(main())
