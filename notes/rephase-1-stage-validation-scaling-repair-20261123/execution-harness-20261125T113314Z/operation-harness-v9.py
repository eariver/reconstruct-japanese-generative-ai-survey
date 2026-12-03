#!/usr/bin/env python3
"""Packet-local one-shot forward-operation harness v9 (advance/report; validation retained for compat).

Scope / authority (read this first):
- External operation evidence only. NOT a public shipping module/schema/framework. No generic framework/performance code; reuse v3/v4 Popen/deadline/owned-group/marker/gate mechanics (timer code unchanged from v4).
- Stdlib only. MUST NOT import project source, MUST NOT invoke project validators/advance/Architecture validator (--help/import probe/runtime/test all forbidden in harness dev and READONLY-preflight). Real execution authorized only by separate future root dispatch with fully pinned EXECUTE plan. TEMPLATE/READONLY plans MUST fail closed for execute.
- Fixed forward allowlist (v5; v3 remains for stage-validation-report-only): normalSelectionAdvance EVIDENCE_REVIEWED→SELECTION_COMPLETE (normal agent CLI, State change allowed only via child), normalArchitectureReport SELECTION_COMPLETE→ARCHITECTURE (validator only, no State change; 3 artifacts, fresh ...architecture-r1.json), normalArchitectureAdvance SELECTION_COMPLETE→ARCHITECTURE_ESTABLISHED pending Human (normal agent CLI). No other stages/approve/exception/Draft/Release. v5 corrects v4 postcheck field/semantic gaps; v6 adds advance before-image capture; v7 corrects ONLY the forward module dispatch (report kind requires validator module, advance kinds require agent module; v6 wrongly required agent module for all). v8 corrects ONLY the report post-absence check (the one allowed new output — fresh report for report ops, checkpoint for advance — is excluded from must-stay-absent; child0 requires it present+parseable, nonzero child always FAILs). Timer/ownership/marker mechanics unchanged.
- Source actual deaa/e59/7aa frozen776 + material groups per plan (immutable preserved + one mutable State for advance + absent new checkpoint/report). Plan binds full hashes, no prefix/no skip. Source776 full gate always + full HEAD/parent/tree/toplevel/code input refs. Never synth State or rewrite by harness; child normal agent CLI only allowed State change.
- Advance postchecks (simple, no duplicated validator): v5 exact SelectionAdvance bindings — lifecycle_state EVIDENCE_REVIEWED→SELECTION_COMPLETE; machine_checkpoints.selection pending→passed; checkpoint_provenance.selection null→{path: expected EVIDENCE_REVIEWED.json repo-relative, sha256: ACTUAL new CP sha}; history exact prefix + one {from EVIDENCE_REVIEWED, to SELECTION_COMPLETE, recorded_at == new CP recorded_at, repository_commit_sha == expected_head deaa}; next_action stage:architecture; terminal_reason null; no other State field/mutable Source except one canonical new checkpoint (basename EVIDENCE_REVIEWED.json for Selection), no Human flags/provenance changes. v6 before-image fix ONLY: real advance execute captures the verified mutable before-State exact bytes into the operation raw dir BEFORE spawning the child; post-diff uses ONLY that captured snapshot, never the live before path; fresh-pin recheck immediately before launch refuses on drift. Observe checkpoint/report/review refs/diff only; never implement core semantic validator. Existing report validation code (CODE StageReport12 fields) left to project validator authority. On unknown post partially written State JSON preserve bytes/hash error STOP no rollback/retry/cleanup.
- No shell=True. Popen(start_new_session=True) monotonic deadline wait/communicate, owned-PGID-only TERM grace then KILL, wait/reap, distinct timeout/child-code/wrapper (never 124). KILL proven by v3 T6 (deadline 2s grace 5s); v4 reuses same code (no timer rerun needed; targeted selftests for advance admission/mutable-scope only, mocks DATA, no Fake CORE PASS, actual operations unexecuted).
- Exclusive op marker BEFORE mandatory gate (one actual operation), O_EXCL bound op/issue/stage/source+raw dir. Preflight-only uses separate markers/raw, NEVER consumes execution marker; execute repeats SAME gate AFTER marker (prior preflight never reusable).
- Env scrub + read-only Git gate (allowlisted, explicit dirs, NOSYSTEM/GLOBAL=/dev/null, lazy-fetch disabled), never reconstruct Git, never selftest Git.
- Agent argv exact: global --repo-root before literal advance-stage; args --state --artifact current2 (or3 arch) --reviews --summary nonempty, no impl override. Validator Arch has 3 artifacts not 2, report fresh basename ...architecture-r1.json. Future ARCH plans actual hashes after Selection advance must NOT fabricate; templates non-execute.
- Grace + postchecks below outer buffer. No auto advance/W34/ARCH. Interruption bound honest Q1 (best-effort, no crash-safe promise).
- Selftest --selftest uses ONLY harmless stdlib children + mocks DATA for advance gate (synthetic State JSON in scratch, no project imports, no real State). NEVER dummy CORE PASS. Prints SELFTEST status, no auth. Actual normal operations unexecuted in selftests.
- Preflight-only --preflight-only SAME gate, no marker/child. Any failure STOP, no local fix/retry.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path


HARNESS_VERSION = "20261125T113314Z-harness-v9"
ALLOWED_VALIDATION_MODULES = ["scripts.survey_stage_validation_v2"]
ALLOWED_AGENT_MODULES = ["scripts.survey_agent_control_v2"]
# Fixed forward allowlist (v5; v3 remains for stage-validation-report-only).
# normalSelectionAdvance EVIDENCE_REVIEWED→SELECTION_COMPLETE (normal agent CLI, State change allowed only via child).
# normalArchitectureReport SELECTION_COMPLETE→ARCHITECTURE (validator only, no State change; 3 artifacts, fresh ...architecture-r1.json).
# normalArchitectureAdvance SELECTION_COMPLETE→ARCHITECTURE_ESTABLISHED pending Human (normal agent CLI, State change allowed only via child).
# No other stages/approve/exception/Draft/Release. Existing stage-validation-report-only retained for compatibility (v3 gate), but v4 forward gates use groups below.
ALLOWED_FORWARD_OPS = ["normalSelectionAdvance", "normalArchitectureReport", "normalArchitectureAdvance"]
# Advance CLI module is intentionally NOT allowlisted. Future advance phase
# requires separate root dispatch with report + genuine R2 indep review inputs
# then normal agent CLI, no approve cmd / State write outside API. Any advance
# op_kind in a plan whose allowed_ops does not include it MUST refuse.
REAL_DEADLINE_S = 1200
DEFAULT_GRACE_S = 5.0
GIT_READONLY_TIMEOUT_S = 30.0
# Read-only Git allowlist: exact subcommands only, --no-pager, explicit
# --git-dir/--work-tree, no fetch/pull/checkout/commit/config/write.
GIT_ALLOWLIST = {"rev-parse", "log", "ls-files", "diff", "status"}

# Env vars that could redirect Git away from the intended real copy. Scrubbed.
GIT_SCRUB_VARS = [
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_COMMON_DIR",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_CEILING_DIRECTORIES",
    "GIT_DISCOVERY_ACROSS_FILESYSTEM",
    "GIT_CONFIG",
    "GIT_CONFIG_GLOBAL",
    "GIT_CONFIG_SYSTEM",
    "GIT_NAMESPACE",
    "GIT_PREFIX",
    "GIT_SUPER_PREFIX",
    "GIT_EXTERNAL_DIFF",
]


def utc_now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> tuple[int, str]:
    h = hashlib.sha256()
    n = 0
    with open(path, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
            n += len(chunk)
    return (n, h.hexdigest())


def is_hex(s: object, length: int) -> bool:
    if not isinstance(s, str):
        return False
    if len(s) != length:
        return False
    try:
        int(s, 16)
    except ValueError:
        return False
    # require lowercase hex canonical (fail closed on uppercase/prefix)
    if s != s.lower():
        return False
    if s.startswith("0x"):
        return False
    return True


def contains_tbd_placeholder(obj: object) -> bool:
    """Fail-closed TBD detector. Any string containing TBD or FUTURE_PIN
    in a required pin field causes refusal. Does not invent expected SHA."""
    if isinstance(obj, str):
        u = obj.upper()
        return ("TBD" in u) or ("FUTURE_PIN" in u)
    if isinstance(obj, dict):
        return any(contains_tbd_placeholder(k) or contains_tbd_placeholder(v) for k, v in obj.items())
    if isinstance(obj, (list, tuple)):
        return any(contains_tbd_placeholder(v) for v in obj)
    return False


def scrub_child_env(cwd_abs: str, preserve_home: str | None) -> dict[str, str]:
    env: dict[str, str] = dict(os.environ)
    for k in GIT_SCRUB_VARS:
        env.pop(k, None)
    # Explicit required settings.
    env["GIT_NO_LAZY_FETCH"] = "1"
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    # PYTHONPATH same as ABS real repo (exact, no inherited leakage).
    env["PYTHONPATH"] = cwd_abs
    # Preserve HOME, never write config. If HOME missing, keep missing (fail
    # in preflight rather than invent).
    if preserve_home is not None:
        env["HOME"] = preserve_home
    # Remove PYTHONHOME if present (could redirect stdlib); keep failure
    # visible rather than silent.
    env.pop("PYTHONHOME", None)
    # Ensure no lazy-fetch / alternates sneak via GIT_CONFIG_COUNT etc.
    for k in list(env.keys()):
        if k.startswith("GIT_CONFIG_") or k.startswith("GIT_REPLACE_"):
            # GIT_CONFIG_* could inject config; scrub except the two we set.
            if k not in ("GIT_NO_LAZY_FETCH", "GIT_OPTIONAL_LOCKS"):
                env.pop(k, None)
    return env


def scrub_git_readonly_env() -> dict[str, str]:
    """Scrubbed env for read-only Git gate: lazy-fetch disabled, root overrides
    scrubbed, no config/HOME writes (NOSYSTEM + GLOBAL=/dev/null)."""
    env: dict[str, str] = dict(os.environ)
    for k in GIT_SCRUB_VARS:
        env.pop(k, None)
    env["GIT_NO_LAZY_FETCH"] = "1"
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    home = os.environ.get("HOME")
    if home:
        env["HOME"] = home
    env.pop("PYTHONHOME", None)
    env.pop("PYTHONPATH", None)
    for k in list(env.keys()):
        if k.startswith("GIT_CONFIG_") and k not in (
            "GIT_CONFIG_NOSYSTEM",
            "GIT_CONFIG_GLOBAL",
        ):
            env.pop(k, None)
        if k.startswith("GIT_REPLACE_"):
            env.pop(k, None)
    # PYTHONPATH must not leak project source into Git helper (Git itself is
    # not Python, but guard anyway).
    return env


def run_readonly_git(repo_path: str, git_args: list[str], timeout_s: float = GIT_READONLY_TIMEOUT_S) -> tuple[int, str, str]:
    """Run one allowlisted read-only Git command on the explicit NEW repo.

    Safety: no shell, explicit --git-dir/--work-tree (no reliance on ambient
    GIT_DIR/WORK_TREE, which are scrubbed), --no-pager, allowlisted subcommand
    only (rev-parse/log/ls-files/diff/status), scrubbed env with lazy-fetch
    disabled + NOSYSTEM/GLOBAL=/dev/null, preserved HOME, never writes config.
    Any timeout/error/nonzero is a gate failure (FAIL-CLOSED, no fallback).
    """
    if not os.path.isabs(repo_path) or not os.path.isdir(repo_path):
        raise ValueError(f"repo_path must be ABS existing dir, got {repo_path!r}")
    if not git_args or not isinstance(git_args, list) or not all(isinstance(a, str) for a in git_args):
        raise ValueError("git_args must be non-empty list[str]")
    sub = git_args[0]
    if sub not in GIT_ALLOWLIST:
        raise ValueError(f"git subcommand {sub!r} not in allowlist {sorted(GIT_ALLOWLIST)}")
    # Forbid write-y flags even under allowlisted subcommands (fail closed).
    forbidden = ("--rebase", "--merge", "--pull", "--push", "--fetch", "--clone",
                 "--checkout", "--commit", "--amend", "--reset", "--clean",
                 "--config", "gc", "prune", "reflog", "update-ref")
    joined = " ".join(git_args)
    for f in forbidden:
        if f in joined:
            raise ValueError(f"git args contain forbidden token {f!r}: {git_args!r}")
    git_dir = os.path.join(repo_path, ".git")
    if not os.path.isdir(git_dir):
        raise ValueError(f".git dir missing in repo_path {repo_path!r} (no init here)")
    # Independence: refuse alternates/commondir (must be independent COPY).
    if os.path.exists(os.path.join(git_dir, "objects", "info", "alternates")):
        raise ValueError("refuse: .git/objects/info/alternates exists (not independent COPY)")
    if os.path.exists(os.path.join(git_dir, "commondir")):
        raise ValueError("refuse: .git/commondir exists (not independent COPY)")
    argv = ["git", "--no-pager", f"--git-dir={git_dir}", f"--work-tree={repo_path}"] + git_args
    env = scrub_git_readonly_env()
    try:
        proc = subprocess.run(
            argv,
            cwd=repo_path,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            stdin=subprocess.DEVNULL,
            shell=False,
            timeout=timeout_s,
            start_new_session=True,
            check=False,
            text=True,
        )
    except subprocess.TimeoutExpired as e:
        raise ValueError(f"git timeout after {timeout_s}s: {argv!r} partial={str(e)[:200]}")
    except OSError as e:
        raise ValueError(f"git spawn failed: {e!r} argv={argv!r}")
    return (proc.returncode, proc.stdout, proc.stderr)


def exclusive_write_bytes(path: Path, data: bytes) -> None:
    """Create path with O_CREAT|O_EXCL|O_WRONLY. Refuse if exists."""
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
    fd = os.open(str(path), flags, 0o644)
    try:
        # Single write loop; no overwrite, no append to existing.
        view = memoryview(data)
        while view:
            nw = os.write(fd, view)
            view = view[nw:]
    finally:
        os.close(fd)


def inventory_one_path(path_str: str) -> dict:
    """Stdlib-only inventory of one path. No follow for alias detection:
    lstat first; if symlink, record link target and refuse to follow."""
    rec: dict = {"path": path_str}
    try:
        st = os.lstat(path_str)
    except FileNotFoundError:
        rec.update({"exists": False})
        return rec
    except OSError as e:
        rec.update({"exists": None, "error": f"lstat-failed: {e!r}"})
        return rec
    import stat as statmod

    rec["exists"] = True
    if statmod.S_ISLNK(st.st_mode):
        try:
            target = os.readlink(path_str)
        except OSError as e:
            target = f"<readlink-failed: {e!r}>"
        rec.update({"is_symlink": True, "symlink_target": target, "is_file": False, "is_dir": False})
        return rec
    rec["is_symlink"] = False
    if statmod.S_ISDIR(st.st_mode):
        rec.update({"is_dir": True, "is_file": False})
        try:
            entries = sorted(os.listdir(path_str))
        except OSError as e:
            rec.update({"list_error": f"{e!r}"})
            return rec
        rec["entry_count"] = len(entries)
        rec["entries"] = entries[:200]
        rec["entries_truncated"] = len(entries) > 200
        return rec
    if statmod.S_ISREG(st.st_mode):
        rec.update({"is_file": True, "is_dir": False, "size": st.st_size})
        try:
            n, h = sha256_file(Path(path_str))
            rec.update({"sha256": h, "hashed_bytes": n})
        except OSError as e:
            rec.update({"hash_error": f"{e!r}"})
        return rec
    rec.update({"is_file": False, "is_dir": False, "other_kind": True, "mode": oct(st.st_mode)})
    return rec


def try_proc_snapshot(pid: int) -> dict | None:
    """Best-effort optional /proc snapshot. Failures return None (not fatal)."""
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as f:
            raw = f.read(4096)
        return {"cmdline_prefix_hex": raw[:256].hex(), "cmdline_len": len(raw)}
    except Exception:
        return None


def run_child_owned(
    argv: list[str],
    cwd: str,
    env: dict[str, str],
    deadline_s: float,
    grace_s: float,
    stdout_path: Path,
    stderr_path: Path,
) -> dict:
    """Run one child with actually enforced monotonic deadline, owned PGID only.

    No shell. start_new_session=True so child PID == PGID. wait/communicate
    with timeout=remaining (never external tool timeout). On expiry, signal
    ONLY owned PGID (verified pgid==pid), bounded TERM grace then KILL,
    wait/reap, collect output. Returns record dict.
    """
    if not isinstance(argv, list) or not argv or not all(isinstance(a, str) for a in argv):
        raise ValueError("argv must be non-empty list[str]")
    if not os.path.isabs(cwd) or not os.path.isdir(cwd):
        raise ValueError(f"cwd must be ABS existing dir, got {cwd!r}")
    if deadline_s <= 0 or grace_s < 0:
        raise ValueError("deadline_s>0 grace_s>=0 required")

    utc_start = utc_now_iso()
    mono_start = time.monotonic()
    # Exclusive stdout/stderr files (parent logs, not child writes outside).
    # Created by parent before spawn so child output is captured to files.
    out_fd = os.open(str(stdout_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    err_fd = os.open(str(stderr_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    # We use Popen with stdout=PIPE/stderr=PIPE then write to files ourselves
    # to keep exact bytes + hashes in memory-bounded way? For expected small
    # validator output this is fine; for large output PIPE could block, so we
    # use communicate() with files? Simpler robust: Popen(stdout=out_fd,
    # stderr=err_fd) then wait(). But then we cannot use communicate timeout
    # for output? wait(timeout) works the same. Use file descriptors directly
    # to avoid PIPE deadlock on large output.
    os.close(out_fd)
    os.close(err_fd)
    # Reopen for Popen (Popen will open them). Remove the empty files first?
    # We already created them exclusively; Popen with stdout=open(path,'ab')
    # would truncate? Avoid truncation: open in append? Actually Popen needs
    # file objects. Use explicit open in 'wb' after exclusive create would
    # truncate an existing file — but we just created empty, so truncate is
    # same as empty. To keep O_EXCL semantics, keep files and open 'ab'.
    out_f = open(str(stdout_path), "ab", buffering=0)
    err_f = open(str(stderr_path), "ab", buffering=0)
    try:
        proc = subprocess.Popen(
            argv,
            cwd=cwd,
            env=env,
            stdout=out_f,
            stderr=err_f,
            stdin=subprocess.DEVNULL,
            start_new_session=True,
            shell=False,
        )
    except Exception as e:
        out_f.close()
        err_f.close()
        mono_end = time.monotonic()
        return {
            "spawned": False,
            "pid": None,
            "pgid": None,
            "utc_start": utc_start,
            "utc_end": utc_now_iso(),
            "wall_s": mono_end - mono_start,
            "exit_code": None,
            "timed_out": False,
            "wrapper": "spawn-failed",
            "error": f"{e!r}",
        }
    pid = proc.pid
    try:
        pgid = os.getpgid(pid)
    except Exception as e:
        pgid = None
        proc.kill()
        proc.wait()
        out_f.close()
        err_f.close()
        mono_end = time.monotonic()
        return {
            "spawned": True,
            "pid": pid,
            "pgid": None,
            "utc_start": utc_start,
            "utc_end": utc_now_iso(),
            "wall_s": mono_end - mono_start,
            "exit_code": proc.returncode,
            "timed_out": False,
            "wrapper": "spawn-failed",
            "error": f"getpgid-failed: {e!r}",
        }
    owned = (pgid == pid)
    proc_snapshot = try_proc_snapshot(pid)
    # Deadline enforcement with monotonic clock.
    remaining = deadline_s - (time.monotonic() - mono_start)
    if remaining <= 0:
        remaining = 0.01
    timed_out = False
    term_sent_utc = None
    kill_sent_utc = None
    try:
        proc.wait(timeout=remaining)
    except subprocess.TimeoutExpired:
        timed_out = True
        # Verify ownership before any signal: pgid must still equal pid.
        try:
            cur_pgid = os.getpgid(pid)
        except Exception:
            cur_pgid = None
        if cur_pgid != pid or not owned:
            # Do NOT kill unrelated PGID. Record and wait without signal?
            # Still need to reap; try graceful wait then KILL only if owned.
            # Here ownership is unexpected -> STOP without signaling.
            out_f.close()
            err_f.close()
            # Best-effort reap with short wait (child may still run; we do NOT
            # kill unrelated group). Mark wrapper ownership-failed.
            try:
                proc.wait(timeout=grace_s)
            except subprocess.TimeoutExpired:
                pass
            mono_end = time.monotonic()
            return {
                "spawned": True,
                "pid": pid,
                "pgid": pgid,
                "proc_snapshot": proc_snapshot,
                "owned": False,
                "utc_start": utc_start,
                "utc_end": utc_now_iso(),
                "wall_s": mono_end - mono_start,
                "exit_code": proc.returncode,
                "timed_out": True,
                "wrapper": "ownership-failed-no-kill",
                "error": f"pgid mismatch: pgid={pgid} pid={pid} cur={cur_pgid}",
            }
        # Owned: TERM only owned PGID.
        term_sent_utc = utc_now_iso()
        try:
            os.killpg(pgid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        except Exception as e:
            out_f.close()
            err_f.close()
            mono_end = time.monotonic()
            return {
                "spawned": True,
                "pid": pid,
                "pgid": pgid,
                "owned": True,
                "utc_start": utc_start,
                "utc_end": utc_now_iso(),
                "wall_s": mono_end - mono_start,
                "exit_code": proc.returncode,
                "timed_out": True,
                "wrapper": "term-signal-failed",
                "term_sent_utc": term_sent_utc,
                "error": f"{e!r}",
            }
        try:
            proc.wait(timeout=grace_s)
        except subprocess.TimeoutExpired:
            kill_sent_utc = utc_now_iso()
            try:
                os.killpg(pgid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            # After KILL, reap (blocking but bounded: KILL should terminate
            # promptly; use short timeout then record if still alive).
            try:
                proc.wait(timeout=5.0)
            except subprocess.TimeoutExpired:
                out_f.close()
                err_f.close()
                mono_end = time.monotonic()
                return {
                    "spawned": True,
                    "pid": pid,
                    "pgid": pgid,
                    "owned": True,
                    "utc_start": utc_start,
                    "utc_end": utc_now_iso(),
                    "wall_s": mono_end - mono_start,
                    "exit_code": proc.returncode,
                    "timed_out": True,
                    "wrapper": "kill-still-alive",
                    "term_sent_utc": term_sent_utc,
                    "kill_sent_utc": kill_sent_utc,
                }
    # Reaped (either completed or TERM/KILLed).
    out_f.close()
    err_f.close()
    mono_end = time.monotonic()
    # Hash captured output files.
    try:
        out_n, out_h = sha256_file(stdout_path)
    except OSError as e:
        out_n, out_h = -1, f"<hash-failed: {e!r}>"
    try:
        err_n, err_h = sha256_file(stderr_path)
    except OSError as e:
        err_n, err_h = -1, f"<hash-failed: {e!r}>"
    if timed_out:
        if kill_sent_utc is not None:
            wrapper = "timeout-kill"
        else:
            wrapper = "timeout-term"
    else:
        if proc.returncode == 0:
            wrapper = "ok"
        else:
            wrapper = "child-nonzero"
    return {
        "spawned": True,
        "pid": pid,
        "pgid": pgid,
        "owned": True,
        "proc_snapshot": proc_snapshot,
        "utc_start": utc_start,
        "utc_end": utc_now_iso(),
        "wall_s": mono_end - mono_start,
        "exit_code": proc.returncode,
        "timed_out": timed_out,
        "wrapper": wrapper,
        "term_sent_utc": term_sent_utc,
        "kill_sent_utc": kill_sent_utc,
        "stdout_path": str(stdout_path),
        "stderr_path": str(stderr_path),
        "stdout_bytes": out_n,
        "stdout_sha256": out_h,
        "stderr_bytes": err_n,
        "stderr_sha256": err_h,
    }


def mandatory_source_material_gate(repo_path: str, source_expected: dict, material_expected: dict) -> dict:
    """ALWAYS-run mandatory read-only source/material gate (no skip flag, root §12).

    Source: explicit toplevel, full HEAD/parent/tree (==, never prefix/observed/
    missing-ok/fallback/rehash), intended FULL776 (count/pathset/duplicates/
    prefix rejection; NOT only parent diff), working files vs expected sha/bytes/
    modes + committed blob/mode vs worktree (status clean for non-sources +
    ls-files batch + stage/test blobs). .git regular independent dir checked
    before ANY Git (no parent reconstruct fallback), no alternates/commondir.
    Material: full hashes ONLY (no sized_prefix branch); 9+8+14=31 exact
    (States/Profiles/CPs/completions/old-SP + 8 refs + 14 outputs), modes,
    guard/forward/own-new-target absences (sequential: each plan owns own new
    target only). Any missing/error refuses (FAIL-CLOSED, no autorelax).
    Uses ONLY read-only Git (allowlisted) + stdlib. No marker/child here.
    Returns observations dict (actuals) on PASS.
    """
    if not isinstance(source_expected, dict) or not isinstance(material_expected, dict):
        raise fail_closed("source_expected/material_expected must be objects")
    if contains_tbd_placeholder(source_expected) or contains_tbd_placeholder(material_expected):
        raise fail_closed("source/material pins contain TBD/FUTURE_PIN (fill after root bind, never invent)")
    # Required source keys (FULL776, no optional skip).
    for k in ("expected_head", "expected_parent", "expected_tree", "intended_total", "expected_diff_name_only", "source_full776", "stage_git_blob", "test_git_blob"):
        if k not in source_expected:
            raise fail_closed(f"source_expected missing {k!r}")
    exp_head = source_expected["expected_head"]
    exp_parent = source_expected["expected_parent"]
    exp_tree = source_expected["expected_tree"]
    if not is_hex(exp_head, 40) or not is_hex(exp_parent, 40) or not is_hex(exp_tree, 40):
        raise fail_closed("source_expected head/parent/tree must be exact 40-char lowercase hex (no prefix)")
    # .git regular independent dir BEFORE any Git (no parent reconstruct fallback).
    git_dir = os.path.join(repo_path, ".git")
    try:
        st = os.lstat(git_dir)
    except FileNotFoundError:
        raise fail_closed(f".git missing in repo_path {repo_path!r} (no init here, no parent fallback)")
    import stat as _sm
    if not _sm.S_ISDIR(st.st_mode) or _sm.S_ISLNK(st.st_mode):
        raise fail_closed(f".git must be regular independent dir (not symlink/file): {git_dir!r}")
    if os.path.exists(os.path.join(git_dir, "objects", "info", "alternates")):
        raise fail_closed("refuse: .git/objects/info/alternates exists (not independent COPY)")
    if os.path.exists(os.path.join(git_dir, "commondir")):
        raise fail_closed("refuse: .git/commondir exists (not independent COPY)")
    obs: dict = {"repo_path": repo_path}
    # 1. Toplevel must equal explicit repo_path.
    rc, out, err = run_readonly_git(repo_path, ["rev-parse", "--show-toplevel"])
    if rc != 0:
        raise fail_closed(f"rev-parse --show-toplevel failed rc={rc} err={err[:300]!r}")
    toplevel = out.strip()
    obs["toplevel"] = toplevel
    if toplevel != repo_path:
        raise fail_closed(f"toplevel {toplevel!r} != repo_path {repo_path!r}")
    # 2. HEAD/parent/tree exact.
    rc, out, err = run_readonly_git(repo_path, ["rev-parse", "HEAD"])
    if rc != 0:
        raise fail_closed(f"rev-parse HEAD failed rc={rc} err={err[:300]!r}")
    actual_head = out.strip()
    obs["actual_head"] = actual_head
    if actual_head != exp_head:
        raise fail_closed(f"HEAD mismatch: actual {actual_head!r} != expected {exp_head!r}")
    if not is_hex(actual_head, 40):
        raise fail_closed(f"actual HEAD not 40-hex: {actual_head!r}")
    rc, out, err = run_readonly_git(repo_path, ["rev-parse", "HEAD^"])
    if rc != 0:
        raise fail_closed(f"rev-parse HEAD^ failed rc={rc} err={err[:300]!r} (single-parent expected)")
    actual_parent = out.strip()
    obs["actual_parent"] = actual_parent
    if actual_parent != exp_parent:
        raise fail_closed(f"parent mismatch: actual {actual_parent!r} != expected {exp_parent!r}")
    rc, out, err = run_readonly_git(repo_path, ["rev-parse", "HEAD^{tree}"])
    if rc != 0:
        raise fail_closed(f"rev-parse HEAD^{{tree}} failed rc={rc} err={err[:300]!r}")
    actual_tree = out.strip()
    obs["actual_tree"] = actual_tree
    if actual_tree != exp_tree:
        raise fail_closed(f"tree mismatch: actual {actual_tree!r} != expected {exp_tree!r}")
    # FULL776: count/pathset/duplicates/prefix rejection (NOT only parent diff).
    # source_full776 is list of 776 dicts {rel_path, sha256, bytes, git_mode, physical_mode}.
    # Paths repo-relative, translated to ABS via repo_path (no manual copy).
    try:
        intended_total = int(source_expected.get("intended_total", 776))
    except Exception:
        raise fail_closed(f"intended_total must be int, got {source_expected.get('intended_total')!r}")
    if intended_total != 776:
        raise fail_closed(f"intended_total must be 776, got {intended_total}")
    obs["intended_total"] = intended_total
    full776 = source_expected.get("source_full776")
    if not isinstance(full776, list) or len(full776) != 776:
        raise fail_closed(f"source_full776 must be list of 776 (got {len(full776) if isinstance(full776, list) else type(full776).__name__}); no optional skip")
    # Pathset uniqueness (reject duplicates/incomplete).
    rels = []
    for e in full776:
        if not isinstance(e, dict):
            raise fail_closed("source_full776 entry must be object")
        for k in ("rel_path", "sha256", "bytes", "git_mode", "physical_mode"):
            if k not in e:
                raise fail_closed(f"source_full776 entry missing {k!r}")
        rp = str(e["rel_path"])
        if contains_tbd_placeholder(rp) or contains_tbd_placeholder(str(e["sha256"])):
            raise fail_closed(f"source_full776 contains placeholder: {rp!r}")
        if not is_hex(str(e["sha256"]), 64):
            raise fail_closed(f"source_full776 {rp} sha must be 64-hex (no prefix), got {e['sha256']!r}")
        rels.append(rp)
    if len(set(rels)) != 776:
        raise fail_closed(f"source_full776 pathset duplicates/incomplete: unique {len(set(rels))} != 776")
    obs["source_full776_unique"] = 776
    # Diff name-only must equal expected (exact, but NOT only check).
    expected_diff = source_expected.get("expected_diff_name_only")
    if not isinstance(expected_diff, list) or contains_tbd_placeholder(expected_diff):
        raise fail_closed("expected_diff_name_only must be concrete list (no TBD, no skip)")
    rc, out, err = run_readonly_git(repo_path, ["diff", "--name-only", "HEAD^", "HEAD"])
    if rc != 0:
        raise fail_closed(f"diff --name-only failed rc={rc} err={err[:300]!r}")
    actual_diff = sorted([l for l in out.strip().splitlines() if l.strip() != ""])
    obs["actual_diff_name_only"] = actual_diff
    if sorted(expected_diff) != actual_diff:
        raise fail_closed(f"diff name-only mismatch: actual {actual_diff!r} != expected {sorted(expected_diff)!r}")
    # Working files vs expected (stdlib, exact, no symlink, within repo).
    for e in full776:
        rp = str(e["rel_path"])
        ap = os.path.join(repo_path, rp)
        exp_h = str(e["sha256"])
        exp_n = int(e["bytes"])
        exp_phys = str(e["physical_mode"])
        inv = inventory_one_path(ap)
        if not inv.get("exists") or not inv.get("is_file") or inv.get("is_symlink"):
            raise fail_closed(f"FULL776 missing/not-regular/symlink: {rp!r}")
        if inv.get("sha256") != exp_h or inv.get("size") != exp_n:
            raise fail_closed(f"FULL776 content mismatch {rp}: got {inv.get('sha256')}/{inv.get('size')} want {exp_h}/{exp_n}")
        # Physical mode exact (e.g., 0o664). inventory_one_path does not record mode; lstat here.
        try:
            st = os.lstat(ap)
            import stat as _sm2
            if _sm2.S_ISLNK(st.st_mode):
                raise fail_closed(f"FULL776 symlink {rp}")
            if oct(st.st_mode & 0o777) != exp_phys:
                raise fail_closed(f"FULL776 mode {rp} got {oct(st.st_mode & 0o777)} want {exp_phys}")
        except OSError as ex:
            raise fail_closed(f"FULL776 lstat failed {rp}: {ex!r}")
        # Git mode exact via batch map below (deferred); physical already checked.
    obs["full776_working_ok"] = 776
    # Committed blob+mode vs worktree: non-sources clean + ls-files batch + stage/test blobs.
    # Non-sources must be clean (776 has 0 sources/*, all clean => working==committed).
    rc, out, err = run_readonly_git(repo_path, ["status", "--porcelain", "--", ".", ":!sources/"])
    if rc != 0:
        raise fail_closed(f"status --porcelain failed rc={rc} err={err[:300]!r}")
    if out.strip() != "":
        raise fail_closed(f"non-sources not clean (776 must be clean): {out[:500]!r}")
    rc, out, err = run_readonly_git(repo_path, ["ls-files", "--stage"])
    if rc != 0:
        raise fail_closed(f"ls-files --stage failed rc={rc} err={err[:300]!r}")
    mode_map: dict[str, tuple[str, str]] = {}
    for line in out.splitlines():
        if not line.strip():
            continue
        try:
            meta, path = line.split("\t", 1)
            mode, blob, _ = meta.split()
            mode_map[path] = (mode, blob)
        except ValueError:
            raise fail_closed(f"ls-files parse failed: {line!r}")
    for e in full776:
        rp = str(e["rel_path"])
        if rp not in mode_map:
            raise fail_closed(f"ls-files missing {rp} (must be committed)")
        mode, _ = mode_map[rp]
        if mode != str(e["git_mode"]):
            raise fail_closed(f"git mode {rp} got {mode} want {e['git_mode']}")
    # Stage/test blobs exact (from source776manifest, bound in source_expected).
    for key, rel in (("stage_git_blob", "scripts/survey_stage_validation_v2.py"), ("test_git_blob", "tests/test_stage_validation_scaling_v2.py")):
        exp_blob = str(source_expected.get(key, ""))
        if not is_hex(exp_blob, 40):
            raise fail_closed(f"{key} must be 40-hex blob SHA1, got {exp_blob!r}")
        actual_blob = mode_map.get(rel, (None, None))[1]
        if actual_blob != exp_blob:
            raise fail_closed(f"blob mismatch {rel}: got {actual_blob} want {exp_blob}")
    obs["full776_committed_ok"] = 776
    # 6. Material groups for forward ops (v4, no hardcoded 31-preserved which cannot represent authorized State change).
    # Advance (State change): preserved_exact (immutable, no mutable State) + mutable_before_one_State (exactly 1, before hash must match current) + absent_targets (new checkpoint absent pre).
    # Report (validator only, no State change): preserved_exact (immutable, includes both States, no mutable) + absent_targets (new report absent pre); NO mutable_before_one_State.
    # Plan binds full hashes, no prefix/no skip. Never synth State or rewrite by harness; child normal agent CLI only allowed State change (advance) or no State change (report).
    if "sized_prefix_outputs" in material_expected or "must_be_absent" in material_expected:
        raise fail_closed("legacy v2/v3 material format removed for v4 forward ops (no sized_prefix, no must_be_absent); use groups (preserved_exact [+ mutable_before_one_State] + absent_targets)")
    preserved = material_expected.get("preserved_exact", [])
    if not isinstance(preserved, list) or not preserved:
        raise fail_closed("material_expected.preserved_exact must be non-empty list (full hashes, no prefix)")
    mutable_list = material_expected.get("mutable_before_one_State", [])
    # Advance ops require exactly 1 mutable State; report validator must have NO mutable (no State change).
    # Gate infers op type from presence of mutable_before_one_State (advance) vs absence (report). No TBD (bound plans must be exact; templates with PENDING/TBD correctly fail closed as non-execute).
    is_advance = isinstance(mutable_list, list) and len(mutable_list) == 1
    is_report = (not isinstance(mutable_list, list) or len(mutable_list) == 0) and "mutable_before_one_State" not in material_expected
    # Actually material_expected may contain mutable_before_one_State: [] (empty) for report? Enforce: report must NOT contain mutable_before_one_State key at all (to avoid confusion). Advance must contain exactly 1.
    if "mutable_before_one_State" in material_expected:
        if not isinstance(mutable_list, list) or len(mutable_list) != 1:
            raise fail_closed("material_expected.mutable_before_one_State must be list of exactly 1 for advance (the State being advanced); report validator must NOT contain mutable_before_one_State (no State change)")
        is_advance = True
        is_report = False
    else:
        # No mutable key => report validator (no State change).
        is_advance = False
        is_report = True
    absent_list = material_expected.get("absent_targets", [])
    if not isinstance(absent_list, list) or not absent_list:
        raise fail_closed("material_expected.absent_targets must be non-empty list (new checkpoint/report absent pre)")
    # Enforce preserved does NOT contain mutable State (advance only); report validator has no mutable (no State change).
    if is_advance:
        mutable_entry = mutable_list[0]
        if not isinstance(mutable_entry, dict) or "abs_path" not in mutable_entry or "expected_sha256" not in mutable_entry or "byte_count" not in mutable_entry:
            raise fail_closed("mutable_before_one_State entry must have abs_path/expected_sha256/byte_count")
        mutable_path = str(mutable_entry["abs_path"])
        mutable_exp_h = str(mutable_entry["expected_sha256"])
        mutable_exp_n = mutable_entry["byte_count"]
        if contains_tbd_placeholder(mutable_path) or contains_tbd_placeholder(mutable_exp_h):
            raise fail_closed(f"mutable_before contains placeholder (bound plans must be exact; templates with PENDING/TBD correctly fail closed as non-execute): {mutable_path!r}")
        if not is_hex(mutable_exp_h, 64):
            raise fail_closed(f"mutable_before sha must be 64-hex (before hash, no prefix, no future guess for after): {mutable_path}")
    else:
        # Report validator (no State change): no mutable State; preserved must stand alone (no mutable to exclude).
        mutable_path = ""
        mutable_exp_h = ""
        mutable_exp_n = 0
        mutable_entry = {}
    seen_mat: set[str] = set()
    for entry in preserved:
        if not isinstance(entry, dict):
            raise fail_closed("preserved_exact entry must be object")
        for k in ("abs_path", "expected_sha256", "byte_count"):
            if k not in entry:
                raise fail_closed(f"preserved_exact missing {k!r}")
        ap = str(entry["abs_path"])
        exp_h = str(entry["expected_sha256"])
        exp_n = entry["byte_count"]
        if contains_tbd_placeholder(ap) or contains_tbd_placeholder(exp_h):
            raise fail_closed(f"preserved_exact contains placeholder: {ap!r} (bound plans must be exact; templates with PENDING correctly fail closed)")
        if not is_hex(exp_h, 64):
            raise fail_closed(f"preserved_exact sha must be 64-hex (no prefix): {ap} got {exp_h!r}")
        if ap in seen_mat:
            raise fail_closed(f"preserved_exact duplicate path: {ap!r}")
        seen_mat.add(ap)
        if is_advance and ap == mutable_path:
            raise fail_closed(f"preserved_exact must NOT contain mutable State (use mutable_before_one_State): {mutable_path}")
        inv = inventory_one_path(ap)
        if not inv.get("exists") or not inv.get("is_file") or inv.get("is_symlink"):
            raise fail_closed(f"preserved file missing/not-regular/symlink: {ap!r}")
        if inv.get("sha256") != exp_h or inv.get("size") != exp_n:
            raise fail_closed(f"preserved mismatch {ap}: got {inv.get('sha256')}/{inv.get('size')} want {exp_h}/{exp_n}")
    if is_advance:
        if mutable_path in seen_mat:
            raise fail_closed(f"mutable State path collision (should not be in preserved): {mutable_path}")
        # Mutable before must match current (before hash, EVIDENCE for SelectionAdvance, SELECTION_COMPLETE for Architecture ops).
        inv_m = inventory_one_path(mutable_path)
        if not inv_m.get("exists") or not inv_m.get("is_file") or inv_m.get("is_symlink"):
            raise fail_closed(f"mutable State missing/not-regular/symlink pre: {mutable_path!r}")
        if inv_m.get("sha256") != mutable_exp_h or inv_m.get("size") != mutable_exp_n:
            raise fail_closed(f"mutable State before mismatch {mutable_path}: got {inv_m.get('sha256')}/{inv_m.get('size')} want {mutable_exp_h}/{mutable_exp_n} (before hash must match current; no rebaseline)")
        obs["preserved_exact_ok"] = len(preserved)
        obs["mutable_before_ok"] = mutable_path
    else:
        # Report validator (no State change): preserved includes both States (no mutable exclusion needed beyond above).
        obs["preserved_exact_ok"] = len(preserved)
        obs["mutable_before_ok"] = None
    # Absence-required targets (new checkpoint/report absent pre; guards/forward CPs absent as listed; no new-report absent for existing reports which are preserved, not absent).
    for ap_raw in absent_list:
        ap = str(ap_raw)
        if contains_tbd_placeholder(ap):
            raise fail_closed(f"absent_targets contains placeholder: {ap!r}")
        inv = inventory_one_path(ap)
        if inv.get("exists"):
            raise fail_closed(f"absent_targets exists (refuse overwrite, new checkpoint/report must be absent pre): {ap!r} inv={inv!r}")
        if inv.get("is_symlink"):
            raise fail_closed(f"absent_targets is symlink alias: {ap!r}")
    obs["absent_ok"] = len(absent_list)
    return obs


def capture_mutable_before_state(
    mutable_abs: str,
    expected_sha256: str,
    expected_bytes: int,
    dest_path: Path,
) -> dict:
    """v6 before-image capture (observer only, never a State writer).

    Reads the live mutable before-State, verifies exact expected SHA/bytes,
    then exclusively saves those exact bytes to dest_path (operation raw dir,
    `mutable-before-state.json`; never a rewrite of the State source path).
    Mismatch refuses FAIL-CLOSED (no fallback, no rebaseline, no retry).
    Returns the capture pin {capture_path, sha256, bytes}. Same helper is
    used by real execute and by the stdlib DATA regression (T9).
    """
    if not isinstance(mutable_abs, str) or not mutable_abs:
        raise fail_closed("capture: mutable before-State path required (canonical plan path)")
    if not is_hex(expected_sha256, 64):
        raise fail_closed("capture: expected before SHA must be 64-hex (no prefix, no future guess)")
    try:
        live_raw = Path(mutable_abs).read_bytes()
    except OSError as e:
        raise fail_closed(f"capture: before-State read failed {mutable_abs!r}: {e!r}")
    if len(live_raw) != int(expected_bytes) or sha256_bytes(live_raw) != expected_sha256:
        raise fail_closed(
            f"capture: live before-State mismatch (got {len(live_raw)}B sha={sha256_bytes(live_raw)} "
            f"want {expected_bytes}B sha={expected_sha256}); refuse, no rebaseline"
        )
    try:
        exclusive_write_bytes(dest_path, live_raw)
    except FileExistsError:
        raise fail_closed(f"capture: snapshot dest exists (no overwrite): {dest_path}")
    except OSError as e:
        raise fail_closed(f"capture: snapshot write failed {dest_path!r}: {e!r}")
    return {"capture_path": str(dest_path), "sha256": expected_sha256, "bytes": int(expected_bytes)}


def check_advance_post(
    repo_path: str,
    before_snapshot_abs: str,
    after_state_abs: str,
    new_checkpoint_abs: str | None,
    op_kind: str,
    expected_head: str | None = None,
    expected_before_sha: str | None = None,
    expected_before_n: int | None = None,
) -> dict:
    """Advance postchecks v5 exact (simple, no duplicated validator; observation only, no rollback).

    Compares before/after State JSON (stdlib, no project imports). Actual State
    field is `lifecycle_state` (v4 wrongly used `lifecycle`; corrected here).
    SelectionAdvance exact bindings (root §16):
    - lifecycle_state EVIDENCE_REVIEWED→SELECTION_COMPLETE.
    - machine_checkpoints.selection pending→passed; no other machine subkey changes.
    - checkpoint_provenance.selection null→{path: expected EVIDENCE_REVIEWED.json
      repo-relative, sha256: ACTUAL new CP sha}; existing entries identical.
    - history exact prefix + exactly one new {from EVIDENCE_REVIEWED,
      to SELECTION_COMPLETE, recorded_at == new CP recorded_at,
      repository_commit_sha == expected_head (deaa)}.
    - next_action == "stage:architecture"; terminal_reason is None.
    - new checkpoint basename must be EVIDENCE_REVIEWED.json (FROM-state file;
      SELECTION_COMPLETE.json is created only by future Architecture advance).
    - No other top-level State field changes; no Human flags/provenance changes.
    ArchitectureAdvance exact bindings (v9, §29/§30): BEFORE lifecycle_state
    SELECTION_COMPLETE, machine_checkpoints.architecture pending,
    checkpoint_provenance.architecture None; AFTER lifecycle_state
    ARCHITECTURE_ESTABLISHED, machine pending→passed, provenance null→{path:
    expected SELECTION_COMPLETE.json repo-relative, sha256: ACTUAL new CP sha};
    history exact prefix + one {from SELECTION_COMPLETE, to
    ARCHITECTURE_ESTABLISHED, recorded_at == new CP recorded_at,
    repository_commit_sha == expected_head}; next_action ARCHITECTURE_REVIEW;
    terminal_reason HUMAN_GATE_REACHED; no other State/Human changes.
    Report op must never call this function (no State change).
    Observe checkpoint/report/review refs/diff only; never implement core
    semantic validator. On parse fail preserve raw bytes/hash, STOP, no rollback.
    Returns observations dict on PASS, raises FAIL-CLOSED on mismatch.
    """
    # v6: before bytes come ONLY from the raw snapshot captured pre-child
    # (mutable-before-state.json). Never reread the live before path (the child
    # rewrites it in place). Missing/mutated snapshot fails; no live fallback.
    if not before_snapshot_abs:
        raise fail_closed("advance post: before snapshot path required (raw mutable-before-state.json); no live fallback")
    if not isinstance(expected_before_sha, str) or not is_hex(expected_before_sha, 64):
        raise fail_closed("advance post: expected before SHA required (64-hex, plan pin)")
    try:
        before_raw = Path(before_snapshot_abs).read_bytes()
    except OSError as e:
        raise fail_closed(f"advance post: before snapshot missing/unreadable {before_snapshot_abs!r} (no live fallback, STOP): {e!r}")
    if expected_before_n is None or len(before_raw) != int(expected_before_n) or sha256_bytes(before_raw) != expected_before_sha:
        raise fail_closed(
            f"advance post: before snapshot mismatch (got {len(before_raw)}B sha={sha256_bytes(before_raw)} "
            f"want {expected_before_n}B sha={expected_before_sha}); no live fallback, STOP"
        )
    try:
        after_raw = Path(after_state_abs).read_bytes()
    except OSError as e:
        raise fail_closed(f"advance post: after-State read failed {after_state_abs!r} (partial? preserve bytes, STOP, no rollback): {e!r}")
    # Parse JSON (stdlib, no project imports).
    try:
        before_doc = json.loads(before_raw.decode("utf-8"))
    except Exception as e:
        # Before-State parse fail = unexpected (before verified pre? Gate only hashed, not parsed. Preserve bytes/hash, STOP).
        raise fail_closed(f"advance post: before-State JSON parse failed (preserve {len(before_raw)}B sha={sha256_bytes(before_raw)}): {e!r}; no rollback")
    try:
        after_doc = json.loads(after_raw.decode("utf-8"))
    except Exception as e:
        raise fail_closed(f"advance post: after-State JSON parse failed (partial write? preserve {len(after_raw)}B sha={sha256_bytes(after_raw)}): {e!r}; no rollback/retry/cleanup")
    if not isinstance(before_doc, dict) or not isinstance(after_doc, dict):
        raise fail_closed("advance post: State top-level must be object (before and after)")
    # Allowed top-level changed keys (actual field is lifecycle_state).
    allowed_changed = {"machine_checkpoints", "checkpoint_provenance", "lifecycle_state", "history", "next_action", "terminal_reason"}
    before_keys, after_keys = set(before_doc.keys()), set(after_doc.keys())
    # No new top-level keys except allowed? Actually allowed changed keys may be new? No – allowed keys must exist before? History/next_action/terminal_reason may be new? Safer: changed keys (added/removed/modified) must be subset of allowed.
    changed_keys = {k for k in (before_keys | after_keys) if json.dumps(before_doc.get(k), sort_keys=True) != json.dumps(after_doc.get(k), sort_keys=True)}
    # Human flags: any new/changed key containing "human" (case-insensitive) refuses (no Human flags/provenance changes).
    for k in changed_keys:
        if "human" in k.lower():
            raise fail_closed(f"advance post: Human flag key changed (forbidden): {k!r}")
    # Check for human_approval true in after (forbidden – advance is normal, pending Human for ArchitectureAdvance means Human review pending, not approval).
    # Simple: if after_doc contains {"human_approval": true} (any nesting? Only top-level checked here; nested Human flags in checkpoint_provenance? Forbid any "human_approval": true in after State JSON text? Safer: string search for '"human_approval": true' (case-insensitive)? Hmm may false-positive? Simpler: check top-level "human_approval" not true; nested Human flags in new checkpoint? New checkpoint is separate file, not State. Good – check top-level only.
    if isinstance(after_doc.get("human_approval"), bool) and after_doc.get("human_approval") is True:
        raise fail_closed("advance post: human_approval true forbidden (no Human flags)")
    # Allowed changed keys must be subset of allowed (plus no other State field changes).
    # Note: new checkpoint file itself is separate Source file (not State field), checked below (exactly one new file).
    if not changed_keys <= allowed_changed:
        raise fail_closed(f"advance post: changed top-level keys {sorted(changed_keys)} not subset of allowed {sorted(allowed_changed)} (no other State field)")
    # Lifecycle_state must transition correctly. Report op must never call here.
    if op_kind == "normalSelectionAdvance":
        if before_doc.get("lifecycle_state") != "EVIDENCE_REVIEWED" or after_doc.get("lifecycle_state") != "SELECTION_COMPLETE":
            raise fail_closed(f"SelectionAdvance lifecycle_state must be EVIDENCE_REVIEWED→SELECTION_COMPLETE, got {before_doc.get('lifecycle_state')}→{after_doc.get('lifecycle_state')}")
    elif op_kind == "normalArchitectureAdvance":
        if before_doc.get("lifecycle_state") != "SELECTION_COMPLETE" or after_doc.get("lifecycle_state") != "ARCHITECTURE_ESTABLISHED":
            raise fail_closed(f"ArchitectureAdvance lifecycle_state must be SELECTION_COMPLETE→ARCHITECTURE_ESTABLISHED, got {before_doc.get('lifecycle_state')}→{after_doc.get('lifecycle_state')}")
    else:
        raise fail_closed(f"check_advance_post unknown op_kind {op_kind!r} (only Selection/ArchitectureAdvance, not Report)")
    # History: exact prefix + exactly one new record for each advance kind.
    bh, ah = before_doc.get("history", []), after_doc.get("history", [])
    if not isinstance(bh, list) or not isinstance(ah, list):
        raise fail_closed("advance post: history must be list (before and after)")
    if len(ah) < len(bh):
        raise fail_closed(f"advance post: history shrank {len(bh)}→{len(ah)} (must append-only, no rollback)")
    if ah[: len(bh)] != bh:
        raise fail_closed("advance post: history prefix changed (must append-only, old records identical)")
    if op_kind == "normalSelectionAdvance":
        if len(ah) != len(bh) + 1:
            raise fail_closed(f"SelectionAdvance history must append exactly one record, got {len(bh)}→{len(ah)}")
        rec = ah[len(bh)]
        if not isinstance(rec, dict):
            raise fail_closed(f"advance post: new history record must be object: {rec!r}")
        if rec.get("from") != "EVIDENCE_REVIEWED" or rec.get("to") != "SELECTION_COMPLETE":
            raise fail_closed(f"SelectionAdvance history new record from/to must be EVIDENCE_REVIEWED→SELECTION_COMPLETE, got {rec!r}")
        if not expected_head or not is_hex(str(expected_head), 40):
            raise fail_closed("SelectionAdvance post requires expected_head 40-hex (deaa) to bind history repository_commit_sha; no fabricated after SHA")
        if rec.get("repository_commit_sha") != expected_head:
            raise fail_closed(f"SelectionAdvance history repository_commit_sha must equal expected_head {expected_head}, got {rec.get('repository_commit_sha')}")
        # recorded_at equality vs new checkpoint is enforced below after reading CP.
    elif op_kind == "normalArchitectureAdvance":
        if len(ah) != len(bh) + 1:
            raise fail_closed(f"ArchitectureAdvance history must append exactly one record, got {len(bh)}→{len(ah)}")
        rec = ah[len(bh)]
        if not isinstance(rec, dict):
            raise fail_closed(f"advance post: new history record must be object: {rec!r}")
        if rec.get("from") != "SELECTION_COMPLETE" or rec.get("to") != "ARCHITECTURE_ESTABLISHED":
            raise fail_closed(f"ArchitectureAdvance history new record from/to must be SELECTION_COMPLETE→ARCHITECTURE_ESTABLISHED, got {rec!r}")
        if not expected_head or not is_hex(str(expected_head), 40):
            raise fail_closed("ArchitectureAdvance post requires expected_head 40-hex (deaa) to bind history repository_commit_sha; no fabricated after SHA")
        if rec.get("repository_commit_sha") != expected_head:
            raise fail_closed(f"ArchitectureAdvance history repository_commit_sha must equal expected_head {expected_head}, got {rec.get('repository_commit_sha')}")
        # recorded_at equality vs new checkpoint is enforced below after reading CP.
    else:
        raise fail_closed(f"check_advance_post unknown op_kind {op_kind!r} (only Selection/ArchitectureAdvance, not Report)")
    # machine_checkpoints / checkpoint_provenance exact per advance kind.
    bmc, amc = before_doc.get("machine_checkpoints", {}), after_doc.get("machine_checkpoints", {})
    bcp, acp = before_doc.get("checkpoint_provenance", {}), after_doc.get("checkpoint_provenance", {})
    if not isinstance(bmc, dict) or not isinstance(amc, dict):
        raise fail_closed("advance post: machine_checkpoints must be object (before and after)")
    if not isinstance(bcp, dict) or not isinstance(acp, dict):
        raise fail_closed("advance post: checkpoint_provenance must be object (before and after)")
    changed_mc = {k for k in (set(bmc.keys()) | set(amc.keys())) if json.dumps(bmc.get(k), sort_keys=True) != json.dumps(amc.get(k), sort_keys=True)}
    if op_kind == "normalSelectionAdvance":
        if changed_mc != {"selection"}:
            raise fail_closed(f"SelectionAdvance machine_checkpoints must change exactly {{selection}}, got {sorted(changed_mc)}")
        if bmc.get("selection") != "pending" or amc.get("selection") != "passed":
            raise fail_closed(f"SelectionAdvance machine_checkpoints.selection must be pending→passed, got {bmc.get('selection')!r}→{amc.get('selection')!r}")
        for k in bcp:
            if k == "selection":
                continue  # allowed null→exact transition, enforced below
            if json.dumps(bcp[k], sort_keys=True) != json.dumps(acp.get(k), sort_keys=True):
                raise fail_closed(f"advance post: checkpoint_provenance existing key changed (no provenance rewrites): {k!r}")
        if set(acp.keys()) - set(bcp.keys()) != set():
            raise fail_closed(f"SelectionAdvance checkpoint_provenance must not add new keys, got new {sorted(set(acp.keys()) - set(bcp.keys()))}")
        if bcp.get("selection") is not None:
            raise fail_closed(f"SelectionAdvance checkpoint_provenance.selection before must be null, got {bcp.get('selection')!r}")
        # After provenance exact is enforced below once ACTUAL new CP sha is known.
    elif op_kind == "normalArchitectureAdvance":
        if changed_mc != {"architecture"}:
            raise fail_closed(f"ArchitectureAdvance machine_checkpoints must change exactly {{architecture}}, got {sorted(changed_mc)}")
        if bmc.get("architecture") != "pending" or amc.get("architecture") != "passed":
            raise fail_closed(f"ArchitectureAdvance machine_checkpoints.architecture must be pending→passed, got {bmc.get('architecture')!r}→{amc.get('architecture')!r}")
        for k in bcp:
            if k == "architecture":
                continue  # allowed null→exact transition, enforced below
            if json.dumps(bcp[k], sort_keys=True) != json.dumps(acp.get(k), sort_keys=True):
                raise fail_closed(f"advance post: checkpoint_provenance existing key changed (no provenance rewrites): {k!r}")
        if set(acp.keys()) - set(bcp.keys()) != set():
            raise fail_closed(f"ArchitectureAdvance checkpoint_provenance must not add new keys, got new {sorted(set(acp.keys()) - set(bcp.keys()))}")
        if bcp.get("architecture") is not None:
            raise fail_closed(f"ArchitectureAdvance checkpoint_provenance.architecture before must be null, got {bcp.get('architecture')!r}")
        # After provenance exact is enforced below once ACTUAL new CP sha is known.
    else:
        raise fail_closed(f"check_advance_post unknown op_kind {op_kind!r} (only Selection/ArchitectureAdvance, not Report)")
    # next_action / terminal_reason exact per advance kind.
    if op_kind == "normalSelectionAdvance":
        if after_doc.get("next_action") != "stage:architecture":
            raise fail_closed(f"SelectionAdvance next_action must be stage:architecture, got {after_doc.get('next_action')!r}")
        if after_doc.get("terminal_reason") is not None:
            raise fail_closed(f"SelectionAdvance terminal_reason must be null, got {after_doc.get('terminal_reason')!r}")
    elif op_kind == "normalArchitectureAdvance":
        if after_doc.get("next_action") != "ARCHITECTURE_REVIEW":
            raise fail_closed(f"ArchitectureAdvance next_action must be ARCHITECTURE_REVIEW, got {after_doc.get('next_action')!r}")
        if after_doc.get("terminal_reason") != "HUMAN_GATE_REACHED":
            raise fail_closed(f"ArchitectureAdvance terminal_reason must be HUMAN_GATE_REACHED, got {after_doc.get('terminal_reason')!r}")
    else:
        raise fail_closed(f"check_advance_post unknown op_kind {op_kind!r} (only Selection/ArchitectureAdvance, not Report)")
    # New checkpoint: canonical FROM-state file; must exist post, regular, no symlink.
    if not new_checkpoint_abs:
        raise fail_closed("advance post: new_checkpoint_abs required (canonical new checkpoint path from plan)")
    if op_kind == "normalSelectionAdvance" and os.path.basename(new_checkpoint_abs) != "EVIDENCE_REVIEWED.json":
        raise fail_closed(f"SelectionAdvance new checkpoint basename must be EVIDENCE_REVIEWED.json (FROM-state file, not SELECTION_COMPLETE.json): {new_checkpoint_abs!r}")
    if op_kind == "normalArchitectureAdvance" and os.path.basename(new_checkpoint_abs) != "SELECTION_COMPLETE.json":
        raise fail_closed(f"ArchitectureAdvance new checkpoint basename must be SELECTION_COMPLETE.json: {new_checkpoint_abs!r}")
    inv_new = inventory_one_path(new_checkpoint_abs)
    if not inv_new.get("exists") or not inv_new.get("is_file") or inv_new.get("is_symlink"):
        raise fail_closed(f"advance post: new checkpoint missing/not-regular/symlink post: {new_checkpoint_abs!r}")
    # Read new checkpoint JSON (observation only): recorded_at binds history.
    try:
        cp_raw = Path(new_checkpoint_abs).read_bytes()
        cp_doc = json.loads(cp_raw.decode("utf-8"))
    except Exception as e:
        raise fail_closed(f"advance post: new checkpoint JSON parse failed (preserve {inv_new.get('sha256')}/{inv_new.get('size')}): {e!r}; no rollback")
    if not isinstance(cp_doc, dict):
        raise fail_closed("advance post: new checkpoint top-level must be object")
    if op_kind == "normalSelectionAdvance":
        if cp_doc.get("from_state") != "EVIDENCE_REVIEWED" or cp_doc.get("to_state") != "SELECTION_COMPLETE":
            raise fail_closed(f"SelectionAdvance new checkpoint from/to must be EVIDENCE_REVIEWED→SELECTION_COMPLETE, got {cp_doc.get('from_state')}→{cp_doc.get('to_state')}")
        cp_recorded = cp_doc.get("recorded_at")
        if not cp_recorded or rec.get("recorded_at") != cp_recorded:
            raise fail_closed(f"SelectionAdvance history recorded_at must equal new CP recorded_at {cp_recorded!r}, got {rec.get('recorded_at')!r}")
        # Provenance EXACT: path repo-relative + ACTUAL new CP sha (observed post, never fabricated pre).
        if not os.path.isabs(new_checkpoint_abs) or not repo_path or not new_checkpoint_abs.startswith(repo_path.rstrip("/") + "/"):
            raise fail_closed(f"advance post: new checkpoint must be ABS under repo_path: {new_checkpoint_abs!r} vs {repo_path!r}")
        expected_rel = new_checkpoint_abs[len(repo_path.rstrip("/")) + 1:]
        want_prov = {"path": expected_rel, "sha256": inv_new.get("sha256")}
        if acp.get("selection") != want_prov:
            raise fail_closed(f"SelectionAdvance checkpoint_provenance.selection must equal EXACT expected CP path+ACTUAL sha {want_prov}, got {acp.get('selection')!r}")
    elif op_kind == "normalArchitectureAdvance":
        if cp_doc.get("from_state") != "SELECTION_COMPLETE" or cp_doc.get("to_state") != "ARCHITECTURE_ESTABLISHED":
            raise fail_closed(f"ArchitectureAdvance new checkpoint from/to must be SELECTION_COMPLETE→ARCHITECTURE_ESTABLISHED, got {cp_doc.get('from_state')}→{cp_doc.get('to_state')}")
        cp_recorded = cp_doc.get("recorded_at")
        if not cp_recorded or rec.get("recorded_at") != cp_recorded:
            raise fail_closed(f"ArchitectureAdvance history recorded_at must equal new CP recorded_at {cp_recorded!r}, got {rec.get('recorded_at')!r}")
        # Provenance EXACT: path repo-relative + ACTUAL new CP sha (observed post, never fabricated pre).
        if not os.path.isabs(new_checkpoint_abs) or not repo_path or not new_checkpoint_abs.startswith(repo_path.rstrip("/") + "/"):
            raise fail_closed(f"advance post: new checkpoint must be ABS under repo_path: {new_checkpoint_abs!r} vs {repo_path!r}")
        expected_rel = new_checkpoint_abs[len(repo_path.rstrip("/")) + 1:]
        want_prov = {"path": expected_rel, "sha256": inv_new.get("sha256")}
        if acp.get("architecture") != want_prov:
            raise fail_closed(f"ArchitectureAdvance checkpoint_provenance.architecture must equal EXACT expected CP path+ACTUAL sha {want_prov}, got {acp.get('architecture')!r}")
    else:
        raise fail_closed(f"check_advance_post unknown op_kind {op_kind!r} (only Selection/ArchitectureAdvance, not Report)")
    # Other absent_targets still absent is verified by caller post-inventory
    # (new checkpoint excluded since it is expected to exist post).
    return {"before_sha": sha256_bytes(before_raw), "after_sha": sha256_bytes(after_raw), "new_checkpoint": new_checkpoint_abs, "new_checkpoint_sha": inv_new.get("sha256"), "new_checkpoint_bytes": inv_new.get("size"), "new_checkpoint_recorded_at": cp_doc.get("recorded_at"), "changed_top_keys": sorted(list(changed_keys))}


def validate_advance_plan_structure(plan: dict, step_id: str) -> dict:
    """Static advance plan review (no auth, no Git/child/marker; preparation ONLY).

    Checks pins/argv/groups/TBD, no auth required (auth FALSE/PENDING expected for preparation, not execute).
    For SP bound (no TBD): must pass structure (FULL776 776, groups non-empty, exact agent argv, no TBD, sequential absences own only).
    For W34 template PENDING (TBD for SP after): must fail ONLY due to TBD (PENDING, non-execute, expected), not pins mismatch.
    Returns step on structure PASS (no TBD, pins correct). Raises FAIL-CLOSED on structure mismatch (unexpected, STOP, do NOT relax).
    Does NOT check auth, does NOT run Git/child/marker. Actual RO preflight (gate, no child, no execute marker) separately verifies before-State/source/materials/absences vs current.
    """
    # Reuse validate_real_plan logic but allow auth FALSE/PENDING (preparation, not execute) and allow TBD ONLY for W34 template PENDING? No – static review must distinguish bound (no TBD) vs template (TBD expected).
    # For simplicity: call internal structure checks (same as validate_real_plan except auth + TBD handling).
    # Here: require plan_kind EXECUTE? Or PENDING? ADVANCE preparation plans have plan_kind EXECUTE with auth FALSE/PENDING? Or plan_kind PENDING? Task says "Include plan flag authFALSE or PENDING". Plan_kind should be EXECUTE? Or PENDING? For preparation (no execute), plan_kind could be EXECUTE with auth FALSE (to indicate future execute intent, but not authorized yet). Or plan_kind PENDING? Safer: plan_kind EXECUTE with auth FALSE/PENDING (as task says "plan flag authFALSE or PENDING", implying plan_kind EXECUTE with auth FALSE/PENDING, not plan_kind PENDING). Good.
    # Enforce plan_kind EXECUTE (future execute), auth FALSE or PENDING string? Actually authorized_for_real_execution is boolean? Task says "authFALSE or PENDING" – PENDING is not boolean. Hmm authorized_for_real_execution is boolean in v3 (True/False). PENDING could be string "PENDING"? Or plan_kind PENDING? Task ambiguous: "Include plan flag authFALSE or PENDING no exec before separate Root dispatch." Could mean authorized_for_real_execution = False, OR plan_kind = PENDING? Safer: authorized_for_real_execution = False (boolean, not True) for both SP bound and W34 template (no exec), plus for W34 template, preserved_exact contains TBD string "PENDING" for SP after? Actually W34 template PENDING means SP after hash TBD (explicit "PENDING" placeholder, not FUTURE_PIN_TBD? Task says "W34 template PENDING actual SP after sha until root accepts". So W34 template has SP after hash = "PENDING" (explicit, not TBD? But PENDING contains TBD? Our contains_tbd_placeholder checks for "TBD" or "FUTURE_PIN" – "PENDING" does NOT contain TBD, so wouldn't be caught as TBD. Need to treat "PENDING" as TBD-like (fail closed for execute, but expected for template)? Good – for W34 template, SP after hash = "PENDING" (explicit), validation should fail (since not 64-hex, fail closed) – expected for non-execute template. Good.
    # Implement structure checks (same as validate_real_plan but without auth True requirement, allowing auth False/PENDING).
    for k in ("plan_id", "plan_kind", "issue_id", "authorized_for_real_execution", "allowed_ops", "source_expected", "material_expected", "steps", "raw_parent", "markers_dir"):
        if k not in plan:
            raise fail_closed(f"advance plan missing required key {k!r}")
    if plan.get("plan_kind") != "EXECUTE":
        raise fail_closed(f"advance plan_kind must be EXECUTE (with auth FALSE/PENDING for preparation, no exec yet; got {plan.get('plan_kind')!r})")
    # Auth must be FALSE (bool) for preparation (no exec); PENDING is represented as TBD in SP-after hash (for W34 template), not as auth string. Enforce auth is False (not True).
    if plan.get("authorized_for_real_execution") is not False:
        # Allow True? No – preparation ONLY, no exec, so auth must be False. If True, that would authorize execute (not allowed now). Fail.
        raise fail_closed(f"advance preparation plan auth must be False (no exec before separate dispatch; got {plan.get('authorized_for_real_execution')!r})")
    # Rest same as validate_real_plan (op_kind forward, exact agent argv, FULL776, groups, sequential, harness/manifest binding, no TBD except W34 template PENDING? Actually W34 template contains "PENDING" (not TBD/FUTURE_PIN) for SP after – contains_tbd_placeholder won't catch "PENDING" (since it checks TBD/FUTURE_PIN). Good – need to explicitly allow "PENDING" for W34 template? No – "PENDING" is not 64-hex, so preserved_exact sha check (is_hex 64) will fail with "must be 64-hex" (FAIL-CLOSED) – expected for template (non-execute). Good – static review for W34 template should fail with 64-hex error (due to PENDING, not TBD), which is expected PENDING, not unexpected pins mismatch? Hmm need to distinguish: W34 template fails due to PENDING (expected, non-execute) vs fails due to pins mismatch (unexpected, STOP). How to distinguish? Check error message contains "PENDING"? Actually preserved_exact entry with expected_sha256="PENDING" will fail is_hex check ("must be 64-hex") – error message will contain "PENDING"? No, error says "must be 64-hex, got 'PENDING'". Good – static review for W34 template should expect failure with "PENDING" in error (or 64-hex failure due to PENDING). Good.
    # For SP bound (no PENDING/TBD), validation should PASS structure (no TBD, full hashes, exact argv, groups correct).
    # Delegate to validate_real_plan with temporary auth True? No – validate_real_plan requires auth True, but our plan has auth False (correct for preparation). To test pins without auth, temporarily set auth True in memory copy (not file), call validate_real_plan – if passes (except auth?), then pins correct. Actually validate_real_plan checks auth FIRST (fails fast if auth != True), before pins. So to test pins, need to bypass auth check. Simpler: duplicate validation logic here without auth check (copy from validate_real_plan but skip auth). Good – implement inline (reuse code, no duplication? Acceptable duplication for preparation review? Task says "don't duplication framework" – but static review duplicating validation logic is duplication. Better: call validate_real_plan with in-memory copy where auth=True (for test only, do NOT write file), and for W34 template with PENDING, expect failure due to PENDING/TBD (not auth). Good.
    import copy
    test_plan = copy.deepcopy(plan)
    test_plan["authorized_for_real_execution"] = True
    # Use validate_real_plan (which requires auth True, now satisfied in-memory) to check pins/argv/groups (no Git/child/marker).
    # Import? Already in same file – call directly (no Git/child, only plan structure).
    return validate_real_plan(test_plan, step_id)


def load_and_validate_plan(plan_path: Path) -> tuple[bytes, dict, str]:
    raw = plan_path.read_bytes()
    plan_sha = sha256_bytes(raw)
    try:
        plan = json.loads(raw.decode("utf-8"))
    except Exception as e:
        raise ValueError(f"plan JSON syntax invalid: {e!r}; raw preserved ({len(raw)}B sha={plan_sha})")
    if not isinstance(plan, dict):
        raise ValueError("plan top-level must be object")
    return (raw, plan, plan_sha)


def fail_closed(msg: str) -> ValueError:
    return ValueError(f"FAIL-CLOSED: {msg}")


def validate_real_plan(plan: dict, step_id: str) -> dict:
    """Validate EXECUTE plan (future §12 only). Raises on fail-closed."""
    for k in ("plan_id", "plan_kind", "issue_id", "authorized_for_real_execution", "allowed_ops", "source_expected", "material_expected", "steps", "raw_parent", "markers_dir"):
        if k not in plan:
            raise fail_closed(f"plan missing required key {k!r}")
    if plan.get("plan_kind") != "EXECUTE":
        raise fail_closed(f"plan_kind must be EXECUTE for execute mode (got {plan.get('plan_kind')!r}); READONLY-preflight plans use --preflight-only")
    if plan.get("authorized_for_real_execution") is not True:
        raise fail_closed("plan not authorized for real execution (authorized_for_real_execution must be true; TEMPLATE/READONLY is false)")
    allowed_ops = plan.get("allowed_ops")
    if not isinstance(allowed_ops, list) or not allowed_ops:
        raise fail_closed("allowed_ops must be non-empty list")
    steps = plan.get("steps")
    if not isinstance(steps, list) or not steps:
        raise fail_closed("steps must be non-empty list")
    step = None
    for s in steps:
        if isinstance(s, dict) and s.get("step_id") == step_id:
            step = s
            break
    if step is None:
        raise fail_closed(f"step_id {step_id!r} not found in plan")
    op_kind = step["op_kind"]
    if op_kind not in allowed_ops:
        raise fail_closed(f"op_kind {op_kind!r} not in allowed_ops {allowed_ops!r}")
    # v4 forward-only: normalSelectionAdvance / normalArchitectureReport / normalArchitectureAdvance.
    # v3 remains for stage-validation-report-only. No other stages/approve/exception/Draft/Release.
    if op_kind not in ALLOWED_FORWARD_OPS:
        raise fail_closed(f"v4 op_kind {op_kind!r} not in forward allowlist {ALLOWED_FORWARD_OPS} (v3 handles stage-validation-report-only; no other stages)")
    # Step required keys depend on op_kind (advance vs report).
    # Advance (Selection/ArchitectureAdvance, State change allowed only via child): require expected_new_checkpoint (ABS, absent pre), forbid expected_report (advance writes State/checkpoint, not report).
    # Report (ArchitectureReport validator only, no State change): require expected_report (...architecture-r1.json fresh, absent pre), forbid expected_new_checkpoint.
    if op_kind in ("normalSelectionAdvance", "normalArchitectureAdvance"):
        for k in ("op_id", "issue_id", "stage", "op_kind", "argv", "cwd", "deadline_s", "expected_new_checkpoint"):
            if k not in step:
                raise fail_closed(f"advance step {step_id!r} missing {k!r} (advance writes State/checkpoint, not report)")
        if "expected_report" in step:
            raise fail_closed(f"advance step {step_id!r} must NOT contain expected_report (advance writes State/checkpoint, not report)")
    elif op_kind == "normalArchitectureReport":
        for k in ("op_id", "issue_id", "stage", "op_kind", "argv", "cwd", "deadline_s", "expected_report"):
            if k not in step:
                raise fail_closed(f"report step {step_id!r} missing {k!r} (validator only, fresh ...architecture-r1.json)")
        if "expected_new_checkpoint" in step:
            raise fail_closed(f"report step {step_id!r} must NOT contain expected_new_checkpoint (validator only, no State change)")
    else:
        raise fail_closed(f"unknown forward op_kind {op_kind!r}")
    # Exact agent argv (no TBD, not from project import): global --repo-root before literal advance-stage (or validator report).
    # SelectionAdvance: [..., --repo-root, ABS, advance-stage, --state REL, --artifact x2, --reviews ..., --summary ...], no --implementation-sha, nonempty reviews/summary.
    # ArchitectureReport (validator only): [..., --repo-root, ABS, ... validator ... , --state REL, --artifact x3, --output ...architecture-r1.json], no --implementation-sha, no --reviews/--summary required (validator only).
    # ArchitectureAdvance: [..., --repo-root, ABS, advance-stage, --state REL, --artifact x3, --reviews ..., --summary ...], no --implementation-sha.
    argv = step["argv"]
    if not isinstance(argv, list) or len(argv) < 6:
        raise fail_closed("argv must be list with at least 6 elements (agent CLI, exact, no TBD)")
    if contains_tbd_placeholder(argv):
        raise fail_closed("argv contains TBD/FUTURE_PIN (exact agent args required, not from project import; no TBD)")
    # Agent argv exact shape v7 (no project --help/import probe; literal per root §16, dispatch corrected per §24):
    # argv[0]==sys.executable, argv[1]=="-m"; report kind requires the validator
    # module, advance kinds require the agent module. Wrong module/kind refuses.
    if argv[0] != sys.executable or argv[1] != "-m":
        raise fail_closed(f"forward argv must be [sys.executable, -m, <module>, ...], got {argv[:3]!r}")
    if op_kind == "normalArchitectureReport":
        if argv[2] not in ALLOWED_VALIDATION_MODULES:
            raise fail_closed(f"ArchitectureReport argv must use validator module {ALLOWED_VALIDATION_MODULES}, got {argv[2]!r}")
    elif argv[2] not in ALLOWED_AGENT_MODULES:
        raise fail_closed(f"advance argv must use agent module {ALLOWED_AGENT_MODULES}, got {argv[2]!r}")
    # Global --repo-root ABS before literal advance-stage (advance ops) or validator report (report op).
    # - normalSelectionAdvance: [..., --repo-root, ABS, advance-stage, --state REL, --artifact x2, --reviews ..., --summary ...], no --implementation-sha.
    # - normalArchitectureAdvance: same with --artifact x3.
    # - normalArchitectureReport (validator only): [..., --repo-root, ABS, ... validator ..., --state REL, --artifact x3, --output ...architecture-r1.json], no --implementation-sha.
    # Common: --repo-root ABS (global, before subcommand/report), --state REL nonempty, --artifact nonempty (2 or 3), no --implementation-sha/--impl override, no TBD, no approve/exception/Draft/Release.
    # For advance ops: --reviews nonempty + --summary nonempty required; no --output (advance writes State/checkpoint, not report). For report op: --output fresh ...architecture-r1.json required; --reviews/--summary NOT required (validator only).
    if "--repo-root" not in argv:
        raise fail_closed(f"argv missing global --repo-root: {argv!r}")
    rr_idx = argv.index("--repo-root")
    if rr_idx + 1 >= len(argv) or not os.path.isabs(argv[rr_idx + 1]):
        raise fail_closed(f"argv --repo-root must be followed by ABS repo: {argv!r}")
    # Literal subcommand/report marker after --repo-root <repo>.
    # Advance ops must contain literal "advance-stage" after --repo-root; report op must NOT (validator only, uses --output ...architecture-r1.json).
    has_advance = "advance-stage" in argv
    if op_kind in ("normalSelectionAdvance", "normalArchitectureAdvance"):
        if not has_advance:
            raise fail_closed(f"advance argv must contain literal advance-stage after global --repo-root: {argv!r}")
        # --repo-root <repo> advance-stage consecutive? Allow global before subcommand (repo value between, as literal per root: --repo-root ABS, advance-stage).
        # Enforce order: --repo-root index < advance-stage index.
        if argv.index("advance-stage") < rr_idx:
            raise fail_closed(f"argv global --repo-root must be before literal advance-stage: {argv!r}")
        if "--implementation-sha" in argv or "--impl" in " ".join(argv):
            raise fail_closed(f"argv must not contain --implementation-sha override: {argv!r}")
        for flag in ("--state", "--artifact", "--reviews", "--summary"):
            if flag not in argv:
                raise fail_closed(f"advance argv missing required flag {flag!r}: {argv!r}")
        # --artifact count: 2 for SelectionAdvance, 3 for ArchitectureAdvance.
        art_count = sum(1 for a in argv if a == "--artifact")
        # Count values: each --artifact takes a value (nonempty, no TBD already checked).
        if op_kind == "normalSelectionAdvance" and art_count != 2:
            raise fail_closed(f"SelectionAdvance argv must have exactly 2 --artifact (current2), got {art_count}: {argv!r}")
        if op_kind == "normalArchitectureAdvance" and art_count != 3:
            raise fail_closed(f"ArchitectureAdvance argv must have exactly 3 --artifact (or3 arch), got {art_count}: {argv!r}")
        # --reviews/--summary nonempty (values follow flags; check next token exists and nonempty).
        for flag in ("--reviews", "--summary", "--state"):
            idx = argv.index(flag)
            if idx + 1 >= len(argv) or not str(argv[idx + 1]).strip():
                raise fail_closed(f"advance argv {flag} must have nonempty value: {argv!r}")
        # Advance must NOT contain --output (writes State/checkpoint, not report) nor approve/exception/Draft/Release.
        if "--output" in argv:
            raise fail_closed(f"advance argv must not contain --output (advance writes State/checkpoint, not report): {argv!r}")
    elif op_kind == "normalArchitectureReport":
        if has_advance:
            raise fail_closed(f"ArchitectureReport (validator only) must NOT contain advance-stage (no State change): {argv!r}")
        for flag in ("--state", "--artifact", "--output"):
            if flag not in argv:
                raise fail_closed(f"ArchitectureReport argv missing required flag {flag!r}: {argv!r}")
        art_count = sum(1 for a in argv if a == "--artifact")
        if art_count != 3:
            raise fail_closed(f"ArchitectureReport validator Arch has 3 artifacts not 2, got {art_count}: {argv!r}")
        # Fresh report basename ...architecture-r1.json (no TBD already checked).
        out_idx = argv.index("--output")
        if out_idx + 1 >= len(argv) or not str(argv[out_idx + 1]).endswith("architecture-r1.json"):
            raise fail_closed(f"ArchitectureReport --output must be fresh basename ...architecture-r1.json: {argv!r}")
        if "--implementation-sha" in argv:
            raise fail_closed(f"argv must not contain --implementation-sha override: {argv!r}")
        # Validator only: no --reviews/--summary required (validator, no advance). Allow but not required? To keep minimal, forbid --reviews/--summary for validator only? Actually validator may not need reviews/summary. Safer: allow but not required? Task says args ... --reviews --summary nonempty for advance (not necessarily report). For report, do NOT require --reviews/--summary (validator only). Do NOT forbid either (to avoid over-constraining)? Safer to forbid --reviews/--summary for validator only? Hmm validator only should NOT need reviews/summary. But forbidding might reject valid future plans that include them? Safer to allow (not require) for report? Actually task says "args --state --artifact current2(or3 arch) --reviews --summary nonempty" – could apply to all forward ops (including report)? But report is validator only (no advance), why would it need reviews/summary? Possibly ArchitectureReport (validator) also takes --reviews/--summary? Unclear. To avoid over-constraining future valid plans, require --reviews/--summary only for advance ops (SelectionAdvance/ArchitectureAdvance), not for ArchitectureReport (validator only). Allow extra flags for report? No, be strict: for report, forbid --reviews/--summary/advance-stage (validator only, no State change, no reviews). Good – enforce: if op_kind == normalArchitectureReport and ("--reviews" in argv or "--summary" in argv):
        # Actually validator only should NOT take reviews/summary (no advance). Forbid to prevent State-change coupling? Hmm but what if validator needs reviews/summary as inputs (to validate report against reviews/summary)? Possibly. Safer to allow (not forbid) for report? Let's allow (not require, not forbid) for report to avoid over-constraining. Only enforce required flags + 3 artifacts + fresh report + no impl override + no TBD + no approve/exception/Draft/Release.
        pass
    else:
        raise fail_closed(f"unknown forward op_kind {op_kind!r}")
    if any(a in ("approve", "--approve", "exception", "--exception", "Draft", "Release", "--draft", "--release") for a in argv):
        raise fail_closed(f"argv must not contain approve/exception/Draft/Release: {argv!r}")
    # No --recorded-at/--config for agent? Agent advance uses --state/--artifact/--reviews/--summary, no --recorded-at/--config (use defaults). Forbid to match validation strictness? Task doesn't say, but to avoid impl override/config drift, forbid --recorded-at/--config/--implementation-sha for forward ops as well (use defaults/actual CLI UTC). Good.
    if "--recorded-at" in argv or "--config" in argv:
        raise fail_closed(f"forward argv must use defaults (no --recorded-at/--config): {argv!r}")
    cwd = step["cwd"]
    if not isinstance(cwd, str) or not os.path.isabs(cwd):
        raise fail_closed(f"cwd must be ABS path, got {cwd!r}")
    if not os.path.isdir(cwd):
        raise fail_closed(f"cwd does not exist or not dir: {cwd!r}")
    try:
        deadline = float(step["deadline_s"])
    except Exception:
        raise fail_closed(f"deadline_s must be numeric, got {step['deadline_s']!r}")
    if deadline != float(REAL_DEADLINE_S):
        raise fail_closed(f"real deadline_s must be exactly {REAL_DEADLINE_S}, got {deadline!r}")
    # Source pins: FULL776 mandatory, no TBD, exact, no prefix, no skip. Root §12:
    # thin source776manifest is BASE+DELTA summary NOT full enumeration; gate uses
    # EXPECTED FULL776 (776 unique paths, sha64/bytes/modes) + committed blob/mode.
    src = plan["source_expected"]
    if not isinstance(src, dict):
        raise fail_closed("source_expected must be object")
    if contains_tbd_placeholder(src):
        raise fail_closed("source_expected contains TBD/FUTURE_PIN placeholder; MUST be filled after root actual source epoch bind, not invented")
    for k in ("expected_head", "expected_parent", "expected_tree", "intended_total", "expected_diff_name_only", "source_full776", "stage_git_blob", "test_git_blob"):
        if k not in src:
            raise fail_closed(f"source_expected missing {k!r} (FULL776 mandatory, no skip)")
    for k in ("expected_head", "expected_parent", "expected_tree"):
        v = src.get(k)
        if not is_hex(v, 40):
            raise fail_closed(f"source_expected.{k} must be exact 40-char lowercase hex (no prefix), got {v!r}")
    if not isinstance(src["source_full776"], list) or len(src["source_full776"]) != 776:
        raise fail_closed(f"source_full776 must be list of 776 (no count/pathset incomplete/duplicates/prefix)")
    if "file_pins" in src:
        raise fail_closed("file_pins is legacy v2 (use source_full776); no fallback")
    if int(src.get("intended_total", 0)) != 776:
        raise fail_closed("intended_total must be 776")
    for k in ("raw_parent", "markers_dir"):
        v = plan.get(k)
        if not isinstance(v, str) or not os.path.isabs(v):
            raise fail_closed(f"plan {k} must be ABS path, got {v!r}")
        if contains_tbd_placeholder(v):
            raise fail_closed(f"plan {k} contains placeholder")
    # Material groups for forward ops v5 (no hardcoded 31-preserved which cannot represent authorized State change).
    # Advance (normalSelectionAdvance/normalArchitectureAdvance, State change allowed only via child):
    #   preserved_exact (immutable, no mutable State) + mutable_before_one_State (exactly 1) + absent_targets (new checkpoint absent pre + guards/forward CPs).
    # Validator-only report (normalArchitectureReport, no State change):
    #   preserved_exact (immutable, includes both States) + absent_targets (fresh ...architecture-r1.json absent pre); NO mutable_before_one_State key.
    mat = plan.get("material_expected")
    if not isinstance(mat, dict):
        raise fail_closed("material_expected must be object")
    if contains_tbd_placeholder(mat):
        raise fail_closed("material_expected contains TBD/FUTURE_PIN (bound plans must be exact; templates with PENDING/TBD correctly fail closed as non-execute)")
    if "preserved_exact" not in mat or not isinstance(mat["preserved_exact"], list) or not mat["preserved_exact"]:
        raise fail_closed("material_expected.preserved_exact must be non-empty list (full hashes, no prefix)")
    if "absent_targets" not in mat or not isinstance(mat["absent_targets"], list) or not mat["absent_targets"]:
        raise fail_closed("material_expected.absent_targets must be non-empty list (new checkpoint/report absent pre)")
    if "sized_prefix_outputs" in str(mat) or "material_inventory" in str(plan):
        raise fail_closed("legacy v1/v2/v3 material format removed for forward ops (no sized_prefix, no 31-preserved-only); use groups (preserved + mutable_before + absent)")
    is_advance = op_kind in ("normalSelectionAdvance", "normalArchitectureAdvance")
    is_report = op_kind == "normalArchitectureReport"
    if is_advance:
        if "mutable_before_one_State" not in mat or not isinstance(mat["mutable_before_one_State"], list) or len(mat["mutable_before_one_State"]) != 1:
            raise fail_closed("advance material_expected.mutable_before_one_State must be list of exactly 1 (the State being advanced)")
        mutable_entry = mat["mutable_before_one_State"][0]
        if not isinstance(mutable_entry, dict) or "abs_path" not in mutable_entry:
            raise fail_closed("mutable_before_one_State entry must have abs_path")
        mutable_path = str(mutable_entry["abs_path"])
        for e in mat["preserved_exact"]:
            if not isinstance(e, dict) or "abs_path" not in e or "expected_sha256" not in e or "byte_count" not in e:
                raise fail_closed("preserved_exact entry must have abs_path/expected_sha256/byte_count")
            if not is_hex(str(e["expected_sha256"]), 64):
                raise fail_closed(f"preserved_exact sha must be 64-hex (no prefix): {e.get('abs_path')}")
            if str(e["abs_path"]) == mutable_path:
                raise fail_closed(f"preserved_exact must NOT contain mutable State (use mutable_before_one_State): {mutable_path}")
        if not is_hex(str(mutable_entry.get("expected_sha256", "")), 64):
            raise fail_closed("mutable_before_one_State expected_sha256 must be 64-hex (before hash, no prefix, no future guess for after)")
    elif is_report:
        if "mutable_before_one_State" in mat:
            raise fail_closed("validator-only report must NOT contain mutable_before_one_State (no State change; preserved includes both States)")
        for e in mat["preserved_exact"]:
            if not isinstance(e, dict) or "abs_path" not in e or "expected_sha256" not in e or "byte_count" not in e:
                raise fail_closed("preserved_exact entry must have abs_path/expected_sha256/byte_count")
            if not is_hex(str(e["expected_sha256"]), 64):
                raise fail_closed(f"preserved_exact sha must be 64-hex (no prefix): {e.get('abs_path')}")
    # Sequential absences for advance (own new checkpoint absent pre; W34 must NOT require SP new checkpoint absent? SP new report exists (preserved), not absent. For advance, absent_targets are new checkpoint(s) absent pre, plus guards/forward CPs absent (same as validation, but without new reports (which exist, preserved)).
    # Enforce: absent_targets must contain guards (2) + own new checkpoint(s) absent; must NOT contain SP/W34 new Selection reports (which exist, preserved, not absent).
    absent_joined = " ".join(str(x) for x in mat["absent_targets"])
    if is_advance and "stage-validation-scaling-selection-r1.json" in absent_joined:
        raise fail_closed("advance absent_targets must NOT contain Selection new reports (which exist, preserved; only new checkpoint absent pre)")
    if is_report and "architecture-r1.json" not in absent_joined:
        raise fail_closed("ArchitectureReport absent_targets must contain fresh ...architecture-r1.json absent pre")
    # Harness + source manifest binding (actual after edits, no silent swap).
    if "harness_sha256" not in plan or not is_hex(plan["harness_sha256"], 64):
        raise fail_closed("plan harness_sha256 must be 64-hex (actual after edits)")
    if "source_manifest_sha256" not in plan or not is_hex(plan["source_manifest_sha256"], 64):
        raise fail_closed("plan source_manifest_sha256 must be 64-hex (FULL776 manifest)")
    if contains_tbd_placeholder(step.get("expected_report")):
        raise fail_closed("expected_report contains placeholder")
    if contains_tbd_placeholder(step.get("op_id")) or contains_tbd_placeholder(step.get("issue_id")):
        raise fail_closed("op_id/issue_id contains placeholder")
    # Harness binding: plan must record corrected harness SHA (no silent swap).
    if "harness_sha256" in plan and not is_hex(plan["harness_sha256"], 64):
        raise fail_closed("plan harness_sha256 must be 64-hex when present")
    return step


def validate_preflight_plan(plan: dict, step_id: str) -> dict:
    """Validate READONLY-preflight plan (root §11: preflight ONLY, not execute).

    Requires plan_kind=READONLY-preflight, authorized_for_real_execution is False,
    full source/material pins (no TBD), same mandatory gate inputs as EXECUTE.
    Never authorizes child execution. Raises FAIL-CLOSED otherwise.
    """
    for k in ("plan_id", "plan_kind", "issue_id", "authorized_for_real_execution", "allowed_ops", "source_expected", "material_expected", "steps", "preflight_raw_parent", "preflight_markers_dir"):
        if k not in plan:
            raise fail_closed(f"preflight plan missing required key {k!r}")
    if plan.get("plan_kind") != "READONLY-preflight":
        raise fail_closed(f"plan_kind must be READONLY-preflight for --preflight-only (got {plan.get('plan_kind')!r})")
    if plan.get("authorized_for_real_execution") is not False:
        raise fail_closed("READONLY-preflight plan must have authorized_for_real_execution=false (execute requires separate §12 EXECUTE artifact)")
    if plan.get("allowed_ops") != ["stage-validation-report-only"]:
        raise fail_closed(f"preflight allowed_ops must be exactly ['stage-validation-report-only'], got {plan.get('allowed_ops')!r}")
    steps = plan.get("steps")
    if not isinstance(steps, list) or not steps:
        raise fail_closed("steps must be non-empty list")
    step = None
    for s in steps:
        if isinstance(s, dict) and s.get("step_id") == step_id:
            step = s
            break
    if step is None:
        raise fail_closed(f"step_id {step_id!r} not found in plan")
    for k in ("op_id", "issue_id", "stage", "op_kind", "argv", "cwd", "deadline_s", "expected_report"):
        if k not in step:
            raise fail_closed(f"preflight step {step_id!r} missing {k!r} (exact argv required, no TBD/template)")
    if step.get("op_kind") != "stage-validation-report-only":
        raise fail_closed(f"preflight op_kind must be stage-validation-report-only, got {step.get('op_kind')!r}")
    # Exact argv (root §12 literal, no TBD, not produced by project import).
    # Preflight validates argv shape (not executed); EXECUTE repeats gate + runs child.
    argv = step.get("argv")
    if not isinstance(argv, list) or len(argv) < 6:
        raise fail_closed("preflight argv must be list with at least 6 elements")
    if argv[0] != sys.executable or argv[1] != "-m" or argv[2] not in ALLOWED_VALIDATION_MODULES:
        raise fail_closed(f"preflight argv must be [sys.executable, -m, scripts.survey_stage_validation_v2, ...], got {argv[:3]!r}")
    if contains_tbd_placeholder(argv):
        raise fail_closed("preflight argv contains TBD (root §12: exact CLI args, no TBD)")
    if "--recorded-at" in argv or "--config" in argv:
        raise fail_closed("preflight argv must use CLI UTC default + default cfg (no --recorded-at/--config)")
    cwd = step.get("cwd")
    if not isinstance(cwd, str) or not os.path.isabs(cwd) or not os.path.isdir(cwd):
        raise fail_closed(f"preflight cwd must be ABS existing dir, got {cwd!r}")
    try:
        deadline = float(step.get("deadline_s"))
    except Exception:
        raise fail_closed(f"preflight deadline_s numeric required, got {step.get('deadline_s')!r}")
    if deadline != float(REAL_DEADLINE_S):
        raise fail_closed(f"preflight deadline_s must be exactly {REAL_DEADLINE_S}, got {deadline!r}")
    src = plan.get("source_expected")
    mat = plan.get("material_expected")
    if not isinstance(src, dict) or not isinstance(mat, dict):
        raise fail_closed("source_expected/material_expected must be objects")
    if contains_tbd_placeholder(src) or contains_tbd_placeholder(mat) or contains_tbd_placeholder(step):
        raise fail_closed("preflight plan/step contains TBD/FUTURE_PIN (exact required, no template)")
    for k in ("expected_head", "expected_parent", "expected_tree", "intended_total", "expected_diff_name_only", "source_full776", "stage_git_blob", "test_git_blob"):
        if k not in src:
            raise fail_closed(f"preflight source_expected missing {k!r} (FULL776 mandatory)")
    if not isinstance(src["source_full776"], list) or len(src["source_full776"]) != 776:
        raise fail_closed("preflight source_full776 must be 776 (no incomplete/duplicates/prefix)")
    if "preserved_exact" not in mat or not isinstance(mat["preserved_exact"], list) or len(mat["preserved_exact"]) != 31:
        raise fail_closed("preflight material_expected.preserved_exact must be 31 (full hashes only, no sized_prefix)")
    if "sized_prefix_outputs" in mat:
        raise fail_closed("sized_prefix_outputs removed (full hashes only)")
    # Sequential absences (own new target only; W34 must NOT require SP absent).
    stage = step.get("stage")
    absent_joined = " ".join(str(x) for x in mat.get("must_be_absent", []))
    if stage == "SP" and "SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json" not in absent_joined:
        raise fail_closed("SP preflight must_be_absent must contain own SP new target")
    if stage == "W34":
        if "2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json" not in absent_joined:
            raise fail_closed("W34 preflight must_be_absent must contain own W34 new target")
        if "SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json" in absent_joined:
            raise fail_closed("W34 preflight must NOT require SP new target absent (sequential)")
    if "harness_sha256" not in plan or not is_hex(plan["harness_sha256"], 64):
        raise fail_closed("preflight plan harness_sha256 must be 64-hex (actual after edits)")
    if "source_manifest_sha256" not in plan or not is_hex(plan["source_manifest_sha256"], 64):
        raise fail_closed("preflight plan source_manifest_sha256 must be 64-hex (FULL776 manifest)")
    for k in ("preflight_raw_parent", "preflight_markers_dir"):
        v = plan.get(k)
        if not isinstance(v, str) or not os.path.isabs(v):
            raise fail_closed(f"preflight plan {k} must be ABS, got {v!r}")
    return step


def do_real_step(plan_path: Path, plan: dict, plan_sha: str, step: dict, grace_s: float) -> int:
    op_id = step["op_id"]
    issue_id = step["issue_id"]
    stage = step["stage"]
    op_kind = step["op_kind"]
    argv = list(step["argv"])
    cwd = step["cwd"]
    deadline_s = float(step["deadline_s"])
    # Advance ops (State change) use expected_new_checkpoint (no expected_report); validator Report uses expected_report (no State change, no new checkpoint).
    expected_report = str(step.get("expected_report", "")) if op_kind == "normalArchitectureReport" else ""
    expected_new_checkpoint = str(step.get("expected_new_checkpoint", "")) if op_kind in ("normalSelectionAdvance", "normalArchitectureAdvance") else ""
    if op_kind in ("normalSelectionAdvance", "normalArchitectureAdvance") and not expected_new_checkpoint:
        print(f"harness STOP advance step missing expected_new_checkpoint (canonical new checkpoint, no report): {step.get('step_id')}", file=sys.stderr)
        return 1
    if op_kind == "normalArchitectureReport" and not expected_report:
        print(f"harness STOP report step missing expected_report (...architecture-r1.json fresh): {step.get('step_id')}", file=sys.stderr)
        return 1
    raw_parent = Path(str(plan["raw_parent"]))
    markers_dir = Path(str(plan["markers_dir"]))
    src = dict(plan["source_expected"])
    mat_exp = dict(plan["material_expected"])

    # Markers dir must exist (packet-local, created at harness setup, not by
    # this run mutating unrelated paths). Raw parent must exist.
    for d, name in ((markers_dir, "markers_dir"), (raw_parent, "raw_parent")):
        if not d.is_dir():
            print(f"harness STOP preflight: {name} does not exist: {d}", file=sys.stderr)
            return 1
    # Exclusive marker O_EXCL bound to op/issue/stage/source + raw dir.
    marker_path = markers_dir / f"{op_id}.marker.json"
    marker_content = {
        "harness_version": HARNESS_VERSION,
        "op_id": op_id,
        "issue_id": issue_id,
        "stage": stage,
        "op_kind": step["op_kind"],
        "source_expected_head": src.get("expected_head"),
        "source_expected_tree": src.get("expected_tree"),
        "plan_id": plan.get("plan_id"),
        "plan_sha256": plan_sha,
        "utc": utc_now_iso(),
    }
    try:
        exclusive_write_bytes(marker_path, (json.dumps(marker_content, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    except FileExistsError:
        print(f"harness STOP exclusive-refusal: marker exists for op_id {op_id!r} at {marker_path} (no retry/overwrite even with fresh logdir; new root op_id required)", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"harness STOP marker-create-failed: {e!r}", file=sys.stderr)
        return 1

    # Unique raw directory: raw_parent / op_id ; must NOT exist.
    raw_dir = raw_parent / op_id
    try:
        raw_dir.mkdir(parents=False, exist_ok=False)
    except FileExistsError:
        print(f"harness STOP exclusive-refusal: raw_dir exists {raw_dir} (no overwrite)", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"harness STOP rawdir-create-failed: {e!r}", file=sys.stderr)
        return 1

    def raw_write(name: str, data: bytes) -> Path:
        p = raw_dir / name
        exclusive_write_bytes(p, data)
        return p

    # Preserve plan copy + argv/cwd/env + script identity.
    try:
        this_script = Path(__file__).resolve()
        try:
            script_n, script_h = sha256_file(this_script)
        except OSError:
            script_n, script_h = -1, "<unavailable>"
        raw_write("plan-copy.json", Path(str(plan_path)).read_bytes())
        raw_write("argv.json", (json.dumps({"argv": argv, "cwd": cwd, "deadline_s": deadline_s, "grace_s": grace_s, "expected_report": expected_report, "expected_new_checkpoint": expected_new_checkpoint}, indent=2, sort_keys=True) + "\n").encode())
        home = os.environ.get("HOME")
        if not home:
            print("harness STOP preflight: HOME missing (preserve HOME required, never write config)", file=sys.stderr)
            raw_write("RESULT.json", (json.dumps({"wrapper": "preflight-failed", "error": "HOME missing", "plan_sha256": plan_sha}, indent=2) + "\n").encode())
            return 1
        child_env = scrub_child_env(cwd, home)
        # Record scrubbed env (sorted keys) for evidence.
        raw_write("env.json", (json.dumps({k: child_env[k] for k in sorted(child_env)}, indent=2) + "\n").encode())
        raw_write("harness-meta.json", (json.dumps({"harness_version": HARNESS_VERSION, "script_path": str(this_script), "script_sha256": script_h, "script_bytes": script_n, "python": sys.executable, "plan_sha256": plan_sha, "op_id": op_id}, indent=2, sort_keys=True) + "\n").encode())
    except OSError as e:
        print(f"harness STOP raw-exclusive-write-failed: {e!r}", file=sys.stderr)
        return 1

    # Mandatory source/material gate AFTER O_EXCL marker (execute still repeats
    # the gate after acquiring its marker; a prior preflight PASS is never
    # reusable authority). No skip flag, no prefix, no missing-ok/fallback.
    try:
        gate_obs = mandatory_source_material_gate(cwd, src, mat_exp)
    except ValueError as e:
        try:
            raw_write("RESULT.json", (json.dumps({"wrapper": "preflight-failed", "error": str(e), "plan_sha256": plan_sha, "harness_version": HARNESS_VERSION}, indent=2) + "\n").encode())
            raw_write("mandatory-gate-error.json", (json.dumps({"error": str(e), "plan_sha256": plan_sha}, indent=2) + "\n").encode())
        except OSError:
            pass
        print(f"harness STOP mandatory-gate: {e}", file=sys.stderr)
        return 1
    # v6 before-image capture (advance execute only): read + verify the live
    # mutable before-State, exclusively save exact bytes in raw dir, record the
    # pin in mandatory-gate metadata. Never a State writer; no rebaseline.
    is_advance_step = op_kind in ("normalSelectionAdvance", "normalArchitectureAdvance")
    # v8: the one allowed new output (fresh report for report ops, new
    # checkpoint for advance) is inventoried but excluded from must-stay-absent.
    allowed_new_output = expected_new_checkpoint if is_advance_step else expected_report
    before_snapshot_abs = ""
    before_snapshot_bytes = b""
    if is_advance_step:
        try:
            ment = mat_exp["mutable_before_one_State"][0]
            cap = capture_mutable_before_state(
                str(ment["abs_path"]),
                str(ment["expected_sha256"]),
                int(ment["byte_count"]),
                raw_dir / "mutable-before-state.json",
            )
        except (ValueError, KeyError) as e:
            try:
                raw_write("RESULT.json", (json.dumps({"wrapper": "before-capture-failed", "error": str(e), "plan_sha256": plan_sha, "harness_version": HARNESS_VERSION}, indent=2) + "\n").encode())
            except OSError:
                pass
            print(f"harness STOP before-capture: {e}", file=sys.stderr)
            return 1
        gate_obs["mutable_before_capture"] = cap
        before_snapshot_abs = cap["capture_path"]
        before_snapshot_bytes = Path(before_snapshot_abs).read_bytes()
    try:
        raw_write("mandatory-gate.json", (json.dumps(gate_obs, indent=2, sort_keys=True) + "\n").encode())
    except OSError as e:
        print(f"harness STOP gate-write-failed: {e!r}", file=sys.stderr)
        return 1
    # Paths for post-inventory evidence. Advance ops observe State + new
    # checkpoint + preserved + other absents (no expected_report).
    # Validator-only report observes expected_report + preserved.
    paths_evidence: list[str] = []
    if is_advance_step:
        paths_evidence.append(expected_new_checkpoint)
        try:
            mutable_abs = str(mat_exp["mutable_before_one_State"][0]["abs_path"])
        except Exception:
            mutable_abs = ""
        if mutable_abs:
            paths_evidence.append(mutable_abs)
    else:
        paths_evidence.append(expected_report)
    for e in src.get("source_full776", []):
        if isinstance(e, dict) and isinstance(e.get("rel_path"), str):
            paths_evidence.append(os.path.join(cwd, str(e["rel_path"])))
    for entry in mat_exp.get("preserved_exact", []):
        if isinstance(entry, dict) and isinstance(entry.get("abs_path"), str):
            paths_evidence.append(str(entry["abs_path"]))
    for ap_raw in mat_exp.get("absent_targets", []):
        ap = str(ap_raw)
        if ap and ap == allowed_new_output:
            continue  # the one allowed new output is inventoried via its own slot
        paths_evidence.append(ap)

    # v6 fresh-pin recheck immediately before launch (advance only): the live
    # mutable State must still equal the captured snapshot bytes. Drift after
    # capture refuses with the marker consumed and no retry (no State writer).
    if is_advance_step:
        try:
            ment_now = mat_exp["mutable_before_one_State"][0]
            live_now = Path(str(ment_now["abs_path"])).read_bytes()
        except OSError as e:
            live_now = None
            live_err = f"{e!r}"
        else:
            live_err = ""
        if live_now != before_snapshot_bytes:
            try:
                raw_write("RESULT.json", (json.dumps({"wrapper": "before-changed-after-capture", "error": f"live before-State drifted after capture (read_err={live_err}); marker consumed, no retry", "plan_sha256": plan_sha, "harness_version": HARNESS_VERSION}, indent=2) + "\n").encode())
            except OSError:
                pass
            print("harness STOP before-changed-after-capture (marker consumed, no retry)", file=sys.stderr)
            return 1
    # Run child.
    stdout_path = raw_dir / "child-stdout.bin"
    stderr_path = raw_dir / "child-stderr.bin"
    child_rec = run_child_owned(argv, cwd, child_env, deadline_s, grace_s, stdout_path, stderr_path)
    # Post-inventory (including partial/absent; never delete).
    post: dict = {}
    for p in paths_evidence:
        if p:
            post[p] = inventory_one_path(p)
    try:
        raw_write("post-inventory.json", (json.dumps(post, indent=2, sort_keys=True) + "\n").encode())
        raw_write("child-record.json", (json.dumps(child_rec, indent=2, sort_keys=True) + "\n").encode())
    except OSError as e:
        print(f"harness STOP post-write-failed: {e!r} (partial preserved in {raw_dir})", file=sys.stderr)
        return 3
    # Preserved-paths must still match expected post (no mutation by child).
    preserved_ok = True
    preserved_err = None
    for entry in mat_exp.get("preserved_exact", []):
        ap = str(entry.get("abs_path", ""))
        exp_h = str(entry.get("expected_sha256", ""))
        exp_n = entry.get("byte_count")
        b = post.get(ap, {})
        if b.get("sha256") != exp_h or b.get("size") != exp_n or not b.get("exists"):
            preserved_ok = False
            preserved_err = f"preserved path mutated by child: {ap}"
            break
    # v8: only OTHER absent_targets must remain absent post; the one allowed
    # new output (fresh report / new checkpoint) is verified in its own branch.
    absent_ok = True
    absent_err = None
    for ap_raw in mat_exp.get("absent_targets", []):
        ap = str(ap_raw)
        if ap and ap == allowed_new_output:
            continue
        b = post.get(ap, {})
        if b.get("exists"):
            absent_ok = False
            absent_err = f"absent target created unexpectedly post: {ap}"
            break
    advance_post = None
    advance_post_error = None
    report_info: dict = {}
    report_fields = None
    report_parse_error = None
    rep_post: dict = {}
    if is_advance_step:
        report_info = {"advance_only_no_report": True, "expected_new_checkpoint": expected_new_checkpoint}
        # Advance postchecks run only when child completed without timeout and
        # preserved/other-absents still hold; otherwise preserve partial and STOP.
        if child_rec.get("spawned") and not child_rec.get("timed_out") and child_rec.get("exit_code") == 0 and preserved_ok and absent_ok:
            try:
                ment_post = mat_exp["mutable_before_one_State"][0]
                mutable_abs = str(ment_post["abs_path"])
                exp_before_sha = str(ment_post["expected_sha256"])
                exp_before_n = int(ment_post["byte_count"])
            except Exception:
                mutable_abs = ""
                exp_before_sha = ""
                exp_before_n = None
            try:
                # v6: post-diff uses the captured raw snapshot, never the live path.
                advance_post = check_advance_post(cwd, before_snapshot_abs, mutable_abs, expected_new_checkpoint, op_kind, str(src.get("expected_head")), exp_before_sha, exp_before_n)
                raw_write("advance-post.json", (json.dumps(advance_post, indent=2, sort_keys=True) + "\n").encode())
            except ValueError as e:
                advance_post_error = str(e)
                try:
                    raw_write("advance-post-error.json", (json.dumps({"error": advance_post_error}, indent=2) + "\n").encode())
                except OSError:
                    pass
        elif child_rec.get("spawned") and not child_rec.get("timed_out"):
            advance_post_error = None  # child nonzero: no postcheck, partial preserved, STOP below via child code
    else:
        # Report capture: exists/hash or absence; JSON parse failures preserve raw.
        rep_post = post.get(expected_report, {})
        report_info = {"expected_report": expected_report, "post": rep_post}
        if rep_post.get("exists") and rep_post.get("is_file") and not rep_post.get("is_symlink"):
            try:
                raw_bytes = Path(expected_report).read_bytes()
                report_info.update({"bytes": len(raw_bytes), "sha256": sha256_bytes(raw_bytes)})
                try:
                    doc = json.loads(raw_bytes.decode("utf-8"))
                    want = ["schema_version", "check_id", "status", "issue_id", "from_state", "to_state", "production_state", "production_profile", "implementation_commit_sha", "contract", "artifacts", "recorded_at"]
                    if isinstance(doc, dict):
                        report_fields = {k: doc.get(k) for k in want}
                        report_info["fields_present"] = [k for k in want if k in doc]
                    else:
                        report_parse_error = "report JSON top-level not object"
                except Exception as e:
                    report_parse_error = f"report JSON parse failed: {e!r}; raw preserved ({len(raw_bytes)}B)"
                    try:
                        raw_write("report-raw-preserved.bin", raw_bytes)
                    except OSError:
                        pass
            except OSError as e:
                report_parse_error = f"report read failed: {e!r}"
        else:
            report_info["absence"] = True
            if rep_post.get("is_symlink"):
                report_parse_error = "report is symlink alias post (refuse)"
            else:
                # v8: child0 must create the fresh report target; missing is FAIL.
                report_parse_error = "report missing post (refuse; child0 must create the fresh target)"

    result = {
        "harness_version": HARNESS_VERSION,
        "plan_id": plan.get("plan_id"),
        "plan_sha256": plan_sha,
        "op_id": op_id,
        "issue_id": issue_id,
        "stage": stage,
        "op_kind": step["op_kind"],
        "argv": argv,
        "cwd": cwd,
        "deadline_s": deadline_s,
        "grace_s": grace_s,
        "child": child_rec,
        "preserved_ok": preserved_ok,
        "preserved_error": preserved_err,
        "absent_ok": absent_ok,
        "absent_error": absent_err,
        "advance_post": advance_post,
        "advance_post_error": advance_post_error,
        "report": report_info,
        "report_fields": report_fields,
        "report_parse_error": report_parse_error,
        "raw_dir": str(raw_dir),
        "marker": str(marker_path),
    }
    # Wrapper classification for harness exit (distinct from child code).
    if not child_rec.get("spawned"):
        result["wrapper_final"] = "spawn-failed"
        exit_code = 3
    elif child_rec.get("wrapper") in ("ownership-failed-no-kill", "term-signal-failed", "kill-still-alive"):
        result["wrapper_final"] = child_rec["wrapper"]
        exit_code = 3
    elif child_rec.get("timed_out"):
        result["wrapper_final"] = child_rec["wrapper"]
        exit_code = 2
    elif not preserved_ok:
        result["wrapper_final"] = "preserved-mutated"
        exit_code = 3
    elif not absent_ok:
        result["wrapper_final"] = "absent-violated"
        exit_code = 3
    elif is_advance_step:
        if child_rec.get("exit_code") != 0:
            result["wrapper_final"] = "child-nonzero"
            exit_code = 3
        elif advance_post_error is not None:
            result["wrapper_final"] = "advance-post-failed"
            exit_code = 3
        elif advance_post is None:
            result["wrapper_final"] = "advance-post-missing"
            exit_code = 3
        else:
            result["wrapper_final"] = child_rec.get("wrapper", "ok")
            exit_code = 0
    elif not is_advance_step and child_rec.get("exit_code") != 0:
        # v8: nonzero report child is FAIL regardless of file presence.
        result["wrapper_final"] = "child-nonzero"
        exit_code = 3
    elif report_parse_error is not None:
        result["wrapper_final"] = "report-capture-failed"
        exit_code = 3
    else:
        result["wrapper_final"] = child_rec.get("wrapper", "ok")
        exit_code = 0
    # No auto advance: even on PASS, harness stops here; no W34/ARCH auto dispatch.
    result["advance"] = "NOT_ATTEMPTED (no auto advance/W34/ARCH; separate root dispatch required; no approve cmd / State write outside API)"
    try:
        raw_write("RESULT.json", (json.dumps(result, indent=2, sort_keys=True) + "\n").encode())
    except OSError as e:
        print(f"harness STOP result-write-failed: {e!r}", file=sys.stderr)
        return 3
    # Human-readable single line (no dummy CORE PASS).
    if is_advance_step:
        print(f"harness done op={op_id} wrapper={result['wrapper_final']} child_exit={child_rec.get('exit_code')} timed_out={child_rec.get('timed_out')} new_checkpoint={expected_new_checkpoint} raw={raw_dir}")
    else:
        print(f"harness done op={op_id} wrapper={result['wrapper_final']} child_exit={child_rec.get('exit_code')} timed_out={child_rec.get('timed_out')} report_exists={bool(rep_post.get('exists'))} raw={raw_dir}")
    return exit_code


def do_preflight_only(plan_path: Path, plan: dict, plan_sha: str, step: dict) -> int:
    """READONLY-preflight: SAME mandatory gate, no marker/child execution.

    Uses separate preflight-markers/preflight-raw (never consumes execution
    markers/ raw). Any gate failure STOPs with no local fix/retry. Returns
    0 for GO (gate passed), 1 for BLOCK. No project commands spawned.
    """
    op_id = step["op_id"]
    issue_id = step["issue_id"]
    stage = step["stage"]
    cwd = step["cwd"]
    src = dict(plan["source_expected"])
    mat_exp = dict(plan["material_expected"])
    pre_raw_parent = Path(str(plan["preflight_raw_parent"]))
    pre_mark_dir = Path(str(plan["preflight_markers_dir"]))
    for d, name in ((pre_mark_dir, "preflight_markers_dir"), (pre_raw_parent, "preflight_raw_parent")):
        if not d.is_dir():
            print(f"harness STOP preflight setup: {name} does not exist: {d}", file=sys.stderr)
            return 1
    # Preflight-exclusive marker (O_EXCL, separate from execution markers).
    pre_marker = pre_mark_dir / f"{op_id}.preflight.json"
    pre_content = {
        "harness_version": HARNESS_VERSION,
        "mode": "READONLY-preflight",
        "op_id": op_id,
        "issue_id": issue_id,
        "stage": stage,
        "plan_id": plan.get("plan_id"),
        "plan_sha256": plan_sha,
        "utc": utc_now_iso(),
    }
    try:
        exclusive_write_bytes(pre_marker, (json.dumps(pre_content, indent=2, sort_keys=True) + "\n").encode())
    except FileExistsError:
        print(f"harness STOP preflight exclusive-refusal: marker exists {pre_marker} (no retry)", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"harness STOP preflight marker-create-failed: {e!r}", file=sys.stderr)
        return 1
    pre_raw_dir = pre_raw_parent / op_id
    try:
        pre_raw_dir.mkdir(parents=False, exist_ok=False)
    except FileExistsError:
        print(f"harness STOP preflight exclusive-refusal: raw exists {pre_raw_dir}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"harness STOP preflight rawdir-create-failed: {e!r}", file=sys.stderr)
        return 1

    def pre_write(name: str, data: bytes) -> None:
        exclusive_write_bytes(pre_raw_dir / name, data)

    try:
        this_script = Path(__file__).resolve()
        try:
            sn, sh = sha256_file(this_script)
        except OSError:
            sn, sh = -1, "<unavailable>"
        pre_write("plan-copy.json", Path(str(plan_path)).read_bytes())
        pre_write("harness-meta.json", (json.dumps({"harness_version": HARNESS_VERSION, "script_sha256": sh, "script_bytes": sn, "plan_sha256": plan_sha, "op_id": op_id}, indent=2, sort_keys=True) + "\n").encode())
    except OSError as e:
        print(f"harness STOP preflight raw-write-failed: {e!r}", file=sys.stderr)
        return 1
    # SAME mandatory gate as execute (no child, no execution marker).
    try:
        gate_obs = mandatory_source_material_gate(cwd, src, mat_exp)
    except ValueError as e:
        try:
            pre_write("RESULT.json", (json.dumps({"mode": "READONLY-preflight", "verdict": "BLOCK", "error": str(e), "plan_sha256": plan_sha, "op_id": op_id}, indent=2) + "\n").encode())
        except OSError:
            pass
        print(f"harness preflight BLOCK op={op_id} stage={stage}: {e}", file=sys.stderr)
        return 1
    result = {
        "mode": "READONLY-preflight",
        "verdict": "GO",
        "harness_version": HARNESS_VERSION,
        "plan_id": plan.get("plan_id"),
        "plan_sha256": plan_sha,
        "op_id": op_id,
        "issue_id": issue_id,
        "stage": stage,
        "cwd": cwd,
        "gate": gate_obs,
        "preflight_marker": str(pre_marker),
        "preflight_raw": str(pre_raw_dir),
        "advance": "NOT_ATTEMPTED (preflight only; execute requires separate §12 EXECUTE dispatch)",
    }
    try:
        pre_write("mandatory-gate.json", (json.dumps(gate_obs, indent=2, sort_keys=True) + "\n").encode())
        pre_write("RESULT.json", (json.dumps(result, indent=2, sort_keys=True) + "\n").encode())
    except OSError as e:
        print(f"harness STOP preflight result-write-failed: {e!r}", file=sys.stderr)
        return 1
    print(f"harness preflight GO op={op_id} stage={stage} head={gate_obs.get('actual_head')} tree={gate_obs.get('actual_tree')} preflight_raw={pre_raw_dir}")
    return 0


def do_advance_preflight_only(plan_path: Path, plan: dict, plan_sha: str, step: dict) -> int:
    """Advance RO preflight: SAME mandatory gate (groups), no child, no execute marker.

    Uses separate preflight-markers/preflight-raw (never consumes execution markers/raw).
    Verifies before-State (mutable_before must match current EVIDENCE/SELECTION_COMPLETE) + FULL776 + HEAD/tree/toplevel/diff + preserved (immutable, full hashes) + absent_targets (new checkpoint/report absent pre).
    Any gate failure BLOCKs (STOP, no local fix/retry, no rollback). Returns 0 for GO, 1 for BLOCK. No project commands spawned.
    """
    op_id = step["op_id"]
    issue_id = step["issue_id"]
    stage = step["stage"]
    cwd = step["cwd"]
    src = dict(plan["source_expected"])
    mat_exp = dict(plan["material_expected"])
    # For ADVANCE preparation plans (auth FALSE/PENDING, no exec), preflight dirs are packet preflight-markers/raw (separate, no execute marker).
    # Plans for ADVANCE RO preflight (SP bound) should contain preflight_raw_parent/preflight_markers_dir (like validation preflight) OR raw_parent/markers_dir? To avoid consuming execute marker, use preflight dirs if present, else use raw_parent/markers_dir with preflight prefix? Simpler: require preflight_raw_parent/preflight_markers_dir for advance preflight (same as validation preflight), separate from execution markers/raw.
    # ADVANCE preparation plans (SP bound + W34 template) will contain preflight_raw_parent/preflight_markers_dir (packet preflight dirs) for RO preflight (no child, no execute marker).
    if "preflight_raw_parent" not in plan or "preflight_markers_dir" not in plan:
        # Fallback to execution dirs with preflight prefix? No – require explicit preflight dirs for RO preflight (no execute marker consumption). Fail closed if missing (plan must be explicit).
        print(f"harness STOP advance preflight setup: preflight_raw_parent/preflight_markers_dir required (separate, no execute marker consumption): {plan.get('plan_id')}", file=sys.stderr)
        return 1
    pre_raw_parent = Path(str(plan["preflight_raw_parent"]))
    pre_mark_dir = Path(str(plan["preflight_markers_dir"]))
    for d, name in ((pre_mark_dir, "preflight_markers_dir"), (pre_raw_parent, "preflight_raw_parent")):
        if not d.is_dir():
            print(f"harness STOP advance preflight setup: {name} does not exist: {d}", file=sys.stderr)
            return 1
    pre_marker = pre_mark_dir / f"{op_id}.advance-preflight.json"
    pre_content = {
        "harness_version": HARNESS_VERSION,
        "mode": "ADVANCE-RO-preflight (no child, no execute marker)",
        "op_id": op_id,
        "issue_id": issue_id,
        "stage": stage,
        "op_kind": step.get("op_kind"),
        "plan_id": plan.get("plan_id"),
        "plan_sha256": plan_sha,
        "utc": utc_now_iso(),
    }
    try:
        exclusive_write_bytes(pre_marker, (json.dumps(pre_content, indent=2, sort_keys=True) + "\n").encode())
    except FileExistsError:
        print(f"harness STOP advance preflight exclusive-refusal: marker exists {pre_marker} (no retry)", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"harness STOP advance preflight marker-create-failed: {e!r}", file=sys.stderr)
        return 1
    pre_raw_dir = pre_raw_parent / op_id
    try:
        pre_raw_dir.mkdir(parents=False, exist_ok=False)
    except FileExistsError:
        print(f"harness STOP advance preflight exclusive-refusal: raw exists {pre_raw_dir}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"harness STOP advance preflight rawdir-create-failed: {e!r}", file=sys.stderr)
        return 1

    def pre_write(name: str, data: bytes) -> None:
        exclusive_write_bytes(pre_raw_dir / name, data)

    try:
        this_script = Path(__file__).resolve()
        try:
            sn, sh = sha256_file(this_script)
        except OSError:
            sn, sh = -1, "<unavailable>"
        pre_write("plan-copy.json", Path(str(plan_path)).read_bytes())
        pre_write("harness-meta.json", (json.dumps({"harness_version": HARNESS_VERSION, "script_sha256": sh, "script_bytes": sn, "plan_sha256": plan_sha, "op_id": op_id}, indent=2, sort_keys=True) + "\n").encode())
    except OSError as e:
        print(f"harness STOP advance preflight raw-write-failed: {e!r}", file=sys.stderr)
        return 1
    # SAME mandatory gate as execute (groups, FULL776, HEAD/tree/toplevel/diff, preserved + mutable_before + absent_targets), no child, no execution marker.
    try:
        gate_obs = mandatory_source_material_gate(cwd, src, mat_exp)
    except ValueError as e:
        try:
            pre_write("RESULT.json", (json.dumps({"mode": "ADVANCE-RO-preflight", "verdict": "BLOCK", "error": str(e), "plan_sha256": plan_sha, "op_id": op_id}, indent=2) + "\n").encode())
        except OSError:
            pass
        print(f"harness advance preflight BLOCK op={op_id} stage={stage}: {e}", file=sys.stderr)
        return 1
    result = {
        "mode": "ADVANCE-RO-preflight",
        "verdict": "GO",
        "harness_version": HARNESS_VERSION,
        "plan_id": plan.get("plan_id"),
        "plan_sha256": plan_sha,
        "op_id": op_id,
        "issue_id": issue_id,
        "stage": stage,
        "op_kind": step.get("op_kind"),
        "cwd": cwd,
        "gate": gate_obs,
        "preflight_marker": str(pre_marker),
        "preflight_raw": str(pre_raw_dir),
        "advance": "NOT_ATTEMPTED (preflight only; execute requires separate root dispatch with exclusive execution marker, no preflight reuse)",
    }
    try:
        pre_write("mandatory-gate.json", (json.dumps(gate_obs, indent=2, sort_keys=True) + "\n").encode())
        pre_write("RESULT.json", (json.dumps(result, indent=2, sort_keys=True) + "\n").encode())
    except OSError as e:
        print(f"harness STOP advance preflight result-write-failed: {e!r}", file=sys.stderr)
        return 1
    print(f"harness advance preflight GO op={op_id} stage={stage} op_kind={step.get('op_kind')} head={gate_obs.get('actual_head')} tree={gate_obs.get('actual_tree')} preflight_raw={pre_raw_dir}")
    return 0


# ---------------- selftest (harmless stdlib-only) ----------------

def selftest_trial(
    name: str,
    argv: list[str],
    cwd: str,
    env_extra: dict[str, str] | None,
    deadline_s: float,
    grace_s: float,
    trial_raw_dir: Path,
    expect: dict,
) -> dict:
    trial_raw_dir.mkdir(parents=True, exist_ok=False)
    home = os.environ.get("HOME", "")
    base_env = dict(os.environ)
    if env_extra:
        base_env.update(env_extra)
    # Use scrub with cwd to prove scrub works, but allow test marker.
    child_env = scrub_child_env(cwd, home if home else None)
    # Ensure test does not inherit GIT overrides (prove scrub).
    child_env["SELFTEST_TRIAL"] = name
    stdout_path = trial_raw_dir / "child-stdout.bin"
    stderr_path = trial_raw_dir / "child-stderr.bin"
    # Record exact script SHA+metadata (no parent real mutation).
    try:
        script_p = Path(__file__).resolve()
        sn, sh = sha256_file(script_p)
    except OSError:
        script_p, sn, sh = Path(__file__), -1, "<unavailable>"
    rec = run_child_owned(argv, cwd, child_env, deadline_s, grace_s, stdout_path, stderr_path)
    # Read outputs for assertions (small, stdlib children only).
    try:
        out_text = stdout_path.read_bytes()[:8192].decode("utf-8", errors="replace")
    except OSError:
        out_text = "<unreadable>"
    try:
        err_text = stderr_path.read_bytes()[:8192].decode("utf-8", errors="replace")
    except OSError:
        err_text = "<unreadable>"
    ok = True
    notes: list[str] = []
    if "exit_code" in expect and rec.get("exit_code") != expect["exit_code"]:
        ok = False
        notes.append(f"exit_code got {rec.get('exit_code')} want {expect['exit_code']}")
    if "timed_out" in expect and rec.get("timed_out") != expect["timed_out"]:
        ok = False
        notes.append(f"timed_out got {rec.get('timed_out')} want {expect['timed_out']}")
    if "wrapper" in expect and rec.get("wrapper") != expect["wrapper"]:
        ok = False
        notes.append(f"wrapper got {rec.get('wrapper')} want {expect['wrapper']}")
    if "stdout_contains" in expect and expect["stdout_contains"] not in out_text:
        ok = False
        notes.append(f"stdout missing {expect['stdout_contains']!r}")
    if expect.get("reaped"):
        # Reaped means wait returned and /proc/<pid> absent (best-effort).
        pid = rec.get("pid")
        proc_exists = os.path.exists(f"/proc/{pid}") if isinstance(pid, int) else None
        if proc_exists:
            ok = False
            notes.append(f"pid {pid} still in /proc (not reaped)")
    # Ownership: PGID must equal PID for our owned session.
    if expect.get("owned"):
        if rec.get("pgid") != rec.get("pid"):
            ok = False
            notes.append(f"ownership pgid {rec.get('pgid')} != pid {rec.get('pid')}")
    summary = {
        "trial": name,
        "ok": ok,
        "notes": notes,
        "argv": argv,
        "cwd": cwd,
        "deadline_s": deadline_s,
        "grace_s": grace_s,
        "child": rec,
        "stdout_preview": out_text[:2000],
        "stderr_preview": err_text[:2000],
        "script_path": str(script_p),
        "script_sha256": sh,
        "script_bytes": sn,
        "harness_version": HARNESS_VERSION,
    }
    (trial_raw_dir / "trial-summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return summary


def run_selftests(log_dir: Path, scratch_parent: Path, grace_s: float) -> int:
    """Run harmless stdlib-only trials. Returns 0 if all pass, 1 otherwise.
    Preserves NEW unique logs in log_dir (packet). Trials' cwd/raw/markers in
    scratch_parent (owned). No project imports, no Git, no real execution."""
    log_dir.mkdir(parents=True, exist_ok=True)
    # Unique run prefix.
    run_id = f"selftest-{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    run_dir = log_dir / run_id
    run_dir.mkdir(parents=False, exist_ok=False)
    scratch_parent.mkdir(parents=True, exist_ok=True)
    scratch_run = scratch_parent / run_id
    scratch_run.mkdir(parents=False, exist_ok=False)
    child_cwd = scratch_run / "child-cwd"
    child_cwd.mkdir(parents=False, exist_ok=False)

    try:
        script_p = Path(__file__).resolve()
        script_n, script_h = sha256_file(script_p)
    except OSError:
        script_p, script_n, script_h = Path(__file__), -1, "<unavailable>"

    print(f"SELFTEST start (no auth, no real project attempt) run={run_id} harness={HARNESS_VERSION} script_sha={script_h}")
    summaries: list[dict] = []

    # T1: success stdout.
    t1_dir = scratch_run / "t1-success"
    s1 = selftest_trial(
        name="T1-success-stdout",
        argv=[sys.executable, "-c", "print('selftest-success-stdout')"],
        cwd=str(child_cwd),
        env_extra=None,
        deadline_s=10.0,
        grace_s=grace_s,
        trial_raw_dir=t1_dir,
        expect={"exit_code": 0, "timed_out": False, "wrapper": "ok", "stdout_contains": "selftest-success-stdout", "reaped": True, "owned": True},
    )
    summaries.append(s1)
    print(f"SELFTEST T1 {'PASS' if s1['ok'] else 'FAIL'} {s1['notes']}")

    # T2: nonzero exit.
    t2_dir = scratch_run / "t2-nonzero"
    s2 = selftest_trial(
        name="T2-nonzero-exit",
        argv=[sys.executable, "-c", "import sys; print('selftest-nonzero'); sys.exit(3)"],
        cwd=str(child_cwd),
        env_extra=None,
        deadline_s=10.0,
        grace_s=grace_s,
        trial_raw_dir=t2_dir,
        expect={"exit_code": 3, "timed_out": False, "wrapper": "child-nonzero", "stdout_contains": "selftest-nonzero", "reaped": True, "owned": True},
    )
    summaries.append(s2)
    print(f"SELFTEST T2 {'PASS' if s2['ok'] else 'FAIL'} {s2['notes']}")

    # T3: short timeout sleeping child + owned grandchild. Grandchild inherits
    # PGID (no new session) so killpg terminates both. No files outside scratch.
    sleep_py = (
        "import subprocess, sys, time; "
        "g = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)']); "
        "time.sleep(30)"
    )
    t3_dir = scratch_run / "t3-timeout"
    s3 = selftest_trial(
        name="T3-timeout-owned-group",
        argv=[sys.executable, "-c", sleep_py],
        cwd=str(child_cwd),
        env_extra=None,
        deadline_s=2.0,
        grace_s=min(grace_s, 2.0),
        trial_raw_dir=t3_dir,
        expect={"timed_out": True, "reaped": True, "owned": True},
    )
    # T3 wrapper must be timeout-term or timeout-kill (TERM grace may suffice).
    # Accept either, but must be timeout* and timed_out true and exit -15/-9.
    t3_ok_extra = True
    t3_notes_extra: list[str] = []
    if s3["child"].get("wrapper") not in ("timeout-term", "timeout-kill"):
        t3_ok_extra = False
        t3_notes_extra.append(f"wrapper got {s3['child'].get('wrapper')} want timeout-term/timeout-kill")
    if s3["child"].get("exit_code") not in (-15, -9):
        t3_ok_extra = False
        t3_notes_extra.append(f"exit_code got {s3['child'].get('exit_code')} want -15/-9")
    # Wall must be bounded: deadline + grace + small postcheck slack (< +10s).
    wall = float(s3["child"].get("wall_s", 1e9))
    if not (1.5 <= wall <= 2.0 + min(grace_s, 2.0) + 10.0):
        t3_ok_extra = False
        t3_notes_extra.append(f"wall {wall} outside expected bounded range")
    s3["ok"] = bool(s3["ok"] and t3_ok_extra)
    s3["notes"] = list(s3["notes"]) + t3_notes_extra
    # Rewrite summary file with corrected verdict.
    (t3_dir / "trial-summary.json").write_text(json.dumps(s3, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    # Fix 20261125: was summaries[-1]=s3 which dropped T2; must append (old buggy run preserved as selftest-20261125T113556Z).
    summaries.append(s3)
    print(f"SELFTEST T3 {'PASS' if s3['ok'] else 'FAIL'} {s3['notes']} wall={wall:.2f}s wrapper={s3['child'].get('wrapper')} exit={s3['child'].get('exit_code')}")

    # T4: exclusive attempt refusal (same op_id twice, second with fresh logdir
    # must still refuse). Uses scratch markers/raw only.
    markers_t4 = scratch_run / "t4-markers"
    markers_t4.mkdir(parents=False, exist_ok=False)
    raw_parent_t4 = scratch_run / "t4-raw"
    raw_parent_t4.mkdir(parents=False, exist_ok=False)
    op_t4 = f"SELFTEST-OP-{run_id}-T4"
    marker_t4 = markers_t4 / f"{op_t4}.marker.json"
    try:
        exclusive_write_bytes(marker_t4, b'{"op": "first"}\n')
        first_ok = True
    except OSError:
        first_ok = False
    second_refused = False
    try:
        fresh_logdir = scratch_run / "t4-fresh-logdir"
        fresh_logdir.mkdir(parents=False, exist_ok=False)
        # Attempt same op_id with fresh logdir: marker create must fail.
        exclusive_write_bytes(marker_t4, b'{"op": "second"}\n')
        second_refused = False
    except FileExistsError:
        second_refused = True
    except OSError:
        second_refused = False
    s4_ok = bool(first_ok and second_refused)
    s4 = {
        "trial": "T4-exclusive-refusal",
        "ok": s4_ok,
        "notes": [] if s4_ok else [f"first_ok={first_ok} second_refused={second_refused}"],
        "op_id": op_t4,
        "marker": str(marker_t4),
        "first_created": first_ok,
        "second_refused_despite_fresh_logdir": second_refused,
        "script_sha256": script_h,
        "harness_version": HARNESS_VERSION,
    }
    (scratch_run / "t4-summary.json").write_text(json.dumps(s4, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summaries.append(s4)
    print(f"SELFTEST T4 {'PASS' if s4_ok else 'FAIL'} (exclusive refusal even with fresh logdir)")

    # T5: TEMPLATE fail-closed (nonexecutable until full pins). Load the
    # packet TEMPLATE plan if present next to this script; it MUST refuse.
    s5_ok = False
    s5_notes: list[str] = []
    template_candidates = [Path(__file__).resolve().parent / "operation-plan-TEMPLATE.json", Path("operation-plan-TEMPLATE.json")]
    template_found = None
    for c in template_candidates:
        if c.is_file():
            template_found = c
            break
    if template_found is None:
        s5_notes.append("TEMPLATE file not found next to harness (expected operation-plan-TEMPLATE.json)")
    else:
        try:
            _, tplan, _ = load_and_validate_plan(template_found)
            try:
                # Any step should refuse (unauthorized + TBD).
                steps = tplan.get("steps", [])
                sid = steps[0].get("step_id") if steps and isinstance(steps[0], dict) else "MISSING"
                validate_real_plan(tplan, str(sid))
                s5_notes.append("TEMPLATE unexpectedly passed validation (MUST fail closed)")
            except ValueError as e:
                # Expected fail-closed.
                if "FAIL-CLOSED" in str(e):
                    s5_ok = True
                else:
                    s5_notes.append(f"TEMPLATE refused but without FAIL-CLOSED marker: {e!r}")
        except Exception as e:
            # Syntax failure also counts as fail-closed? No: TEMPLATE must be
            # valid JSON but unauthorized. Syntax error is a harness bug.
            s5_notes.append(f"TEMPLATE load failed: {e!r}")
    s5 = {"trial": "T5-template-fail-closed", "ok": s5_ok, "notes": s5_notes, "template": str(template_found) if template_found else None, "script_sha256": script_h, "harness_version": HARNESS_VERSION}
    summaries.append(s5)
    print(f"SELFTEST T5 {'PASS' if s5_ok else 'FAIL'} {s5_notes}")

    # T6: forced KILL fallback on deliberately SIGTERM-ignoring owned stdlib child.
    # No project import, no current repo, no grandchild (avoid zombie/nonchild
    # ambiguity; T3 already proves owned-group TERM). Deadline 2s, grace 5s
    # gives SIGKILL, parent wait/reap actual rc -9, timed_out true, wrapper
    # timeout-kill distinct. No unrelated kill (pgid==pid verified in runner).
    kill_py = "import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(30)"
    t6_dir = scratch_run / "t6-kill"
    s6 = selftest_trial(
        name="T6-kill-fallback",
        argv=[sys.executable, "-c", kill_py],
        cwd=str(child_cwd),
        env_extra=None,
        deadline_s=2.0,
        grace_s=5.0,
        trial_raw_dir=t6_dir,
        expect={"timed_out": True, "reaped": True, "owned": True},
    )
    t6_ok_extra = True
    t6_notes_extra: list[str] = []
    if s6["child"].get("wrapper") != "timeout-kill":
        t6_ok_extra = False
        t6_notes_extra.append(f"wrapper got {s6['child'].get('wrapper')} want timeout-kill")
    if s6["child"].get("exit_code") != -9:
        t6_ok_extra = False
        t6_notes_extra.append(f"exit_code got {s6['child'].get('exit_code')} want -9")
    wall6 = float(s6["child"].get("wall_s", 1e9))
    # Expected wall ~ deadline(2) + grace(5) = ~7s, bounded with slack.
    if not (6.0 <= wall6 <= 2.0 + 5.0 + 10.0):
        t6_ok_extra = False
        t6_notes_extra.append(f"wall {wall6} outside expected 6..17s range")
    if s6["child"].get("kill_sent_utc") is None:
        t6_ok_extra = False
        t6_notes_extra.append("kill_sent_utc missing (KILL branch not taken)")
    s6["ok"] = bool(s6["ok"] and t6_ok_extra)
    s6["notes"] = list(s6["notes"]) + t6_notes_extra
    (t6_dir / "trial-summary.json").write_text(json.dumps(s6, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summaries.append(s6)
    print(f"SELFTEST T6 {'PASS' if s6['ok'] else 'FAIL'} {s6['notes']} wall={wall6:.2f}s wrapper={s6['child'].get('wrapper')} exit={s6['child'].get('exit_code')}")

    # T7: advance plan admission (static, mocks DATA, no child, no Git, no real State, no Fake CORE PASS; actual normal operations unexecuted).
    # Valid SP SelectionAdvance (bound, no TBD, exact agent argv, groups, sequential own-target) must PASS structure (auth bypassed in-memory for test, file auth FALSE expected for preparation).
    # Invalid (wrong op_kind / missing --reviews / TBD) must FAIL closed.
    t7_dir = scratch_run / "t7-advance-admission"
    t7_dir.mkdir(parents=False, exist_ok=False)
    # Mock ADVANCE plan (synthetic, scratch paths, no project imports, no real State).
    mock_repo = str(child_cwd)
    mock_before_state = os.path.join(mock_repo, "mock-before-state.json")
    Path(mock_before_state).write_text(json.dumps({"lifecycle": "EVIDENCE_REVIEWED", "machine_checkpoints": {}, "checkpoint_provenance": {}, "history": [], "next_action": "none", "terminal_reason": "none"}, sort_keys=True), encoding="utf-8")
    # Minimal FULL776 mock? For admission test, use small source_full776 (not 776, to avoid heavy)? No – validate_advance_plan_structure requires source_full776 776 (exact). For targeted mock (no full 776 copy), use minimal plan that still passes structure? Actually validate_advance_plan_structure (via validate_real_plan) requires FULL776 776 (exact). Mocking 776 entries in scratch is heavy but doable? Simpler: T7 tests advance argv + groups + op_kind admission with minimal FULL776 mock of 776 synthetic entries? That's heavy (776 entries). Alternative: T7 tests advance plan admission with REAL FULL776 manifest (from packet, approved) + mock material groups (synthetic State in scratch, no real State)? That still requires FULL776 776 (real, from packet manifest – allowed? Reading packet manifest (approved) is allowed (root data files, no project). Good – use real FULL776 manifest (approved, 776 entries) + mock material groups (synthetic State + synthetic checkpoint absent in scratch, no real State). Good – no project imports, mocks DATA only (synthetic State JSON in scratch), actual operations unexecuted.
    try:
        # Load real FULL776 manifest (approved, packet, no project).
        import glob as _glob
        hdir_self = Path(__file__).resolve().parent
        cands = sorted(_glob.glob(str(hdir_self / "preflight-setup" / "full776-expected-manifest-*.json")))
        full776_doc = json.loads(Path(cands[-1]).read_text()) if cands else None
        full776_list = [{"rel_path": k, "sha256": v["sha256"], "bytes": v["bytes"], "git_mode": v.get("git_mode", "100644"), "physical_mode": v.get("physical_mode", "0o664")} for k, v in sorted(full776_doc["files"].items())] if full776_doc else []
        # Mock material groups (synthetic State in scratch, no real State).
        mock_state_path = os.path.join(mock_repo, "mock-production-state.json")
        Path(mock_state_path).write_text(json.dumps({"lifecycle": "EVIDENCE_REVIEWED", "machine_checkpoints": {}, "checkpoint_provenance": {}, "history": [], "next_action": "none", "terminal_reason": "none"}, sort_keys=True), encoding="utf-8")
        import hashlib as _hl
        mock_state_raw = Path(mock_state_path).read_bytes()
        mock_state_sha = _hl.sha256(mock_state_raw).hexdigest()
        mock_state_bytes = len(mock_state_raw)
        # Mock preserved (2 synthetic, no real State) + mutable_before (mock State EVIDENCE) + absent (mock new checkpoint absent in scratch).
        mock_preserved = [
            {"abs_path": os.path.join(mock_repo, "mock-preserved-1.json"), "expected_sha256": _hl.sha256(b"mock1").hexdigest(), "byte_count": 5},
            {"abs_path": os.path.join(mock_repo, "mock-preserved-2.json"), "expected_sha256": _hl.sha256(b"mock2").hexdigest(), "byte_count": 5},
        ]
        for mp in mock_preserved:
            # Create mock preserved files (DATA only, scratch, no project).
            Path(mp["abs_path"]).write_bytes(b"mock1" if "1.json" in mp["abs_path"] else b"mock2")
            # Recompute to match (mock1=5B, mock2=5B, sha as above? Actually b"mock1" sha != hardcoded? Compute actual and update expected to match (since mocks DATA, expected = actual, no rebaseline? For admission test, expected must match actual (since mocks, no approved pins). Good – set expected to actual to test admission logic (not pins correctness). Pins correctness tested separately via real FULL776 + entry-binding (preflight). Good.
            n2, h2 = sha256_file(Path(mp["abs_path"]))
            mp["expected_sha256"] = h2
            mp["byte_count"] = n2
        # Recompute mock State expected to actual (mocks DATA, no approved pins; admission tests structure, not pins).
        mock_state_n, mock_state_h = sha256_file(Path(mock_state_path))
        mock_absent = [os.path.join(mock_repo, "mock-new-checkpoint.json")]
        # Valid SP SelectionAdvance mock plan (bound, no TBD, exact agent argv, groups, sequential own-target, auth FALSE preparation).
        mock_plan_valid = {
            "plan_id": "SELFTEST-ADVANCE-VALID",
            "plan_kind": "EXECUTE",
            "issue_id": "SP-efficient-llm-2026",
            "authorized_for_real_execution": False,
            "allowed_ops": ["normalSelectionAdvance"],
            "harness_sha256": script_h,
            "source_manifest_sha256": "b0cc3104a34abdefc7317634e32699cc525da37b0b8111b23d10ce26ae036289",
            "source_expected": {
                "expected_head": "deaa75b0e10189334eb30583b5fcc3878ff3b701",
                "expected_parent": "e59fa9bc5f323a640fd922412de7757e60eb5944",
                "expected_tree": "7aa6859c75655495f406f6fb345151ae840b8295",
                "intended_total": 776,
                "expected_diff_name_only": ["scripts/survey_stage_validation_v2.py", "tests/test_stage_validation_scaling_v2.py"],
                "stage_git_blob": "2ecf8271f64e59cddf1b0e818e9caf75b8544079",
                "test_git_blob": "cd6dec38aaeeced61bcbd62f58fabf2b6ebbcc4f",
                "source_full776": full776_list[:776] if len(full776_list) >= 776 else [],
            },
            "material_expected": {
                "preserved_exact": mock_preserved,
                "mutable_before_one_State": [{"abs_path": mock_state_path, "expected_sha256": mock_state_h, "byte_count": mock_state_n}],
                "absent_targets": mock_absent,
            },
            "steps": [{
                "step_id": "SP-ADVANCE-TEST",
                "op_id": "SELFTEST-SP-ADVANCE-OP",
                "issue_id": "SP-efficient-llm-2026",
                "stage": "SP",
                "op_kind": "normalSelectionAdvance",
                "argv": [sys.executable, "-m", "scripts.survey_agent_control_v2", "--repo-root", mock_repo, "advance-stage", "--state", "sources/SP-efficient-llm-2026/production-state.json", "--artifact", "candidate-matrix=sources/SP-efficient-llm-2026/candidate-matrix-v2.json", "--artifact", "candidate-selection=sources/SP-efficient-llm-2026/candidate-selection-v2.json", "--reviews", "sources/SP-efficient-llm-2026/orchestration/v2/stage-reviews/stage-validation-scaling-selection-r1.json", "--summary", "sources/SP-efficient-llm-2026/architecture-review-summary-v2.json"],
                "cwd": mock_repo,
                "deadline_s": 1200,
                "expected_new_checkpoint": mock_absent[0],
            }],
            "raw_parent": str(scratch_run / "t7-raw"),
            "markers_dir": str(scratch_run / "t7-markers"),
            "preflight_raw_parent": str(scratch_run / "t7-pre-raw"),
            "preflight_markers_dir": str(scratch_run / "t7-pre-markers"),
        }
        # Static review: validate_advance_plan_structure with auth bypass (in-memory True) should PASS (pins correct, no TBD).
        import copy as _cp
        _tp = _cp.deepcopy(mock_plan_valid)
        _tp["authorized_for_real_execution"] = True
        try:
            validate_real_plan(_tp, "SP-ADVANCE-TEST")
            t7_valid_pass = True
            t7_valid_err = ""
        except ValueError as e:
            t7_valid_pass = False
            t7_valid_err = str(e)
        # Invalid: wrong op_kind (approve) must FAIL.
        _ti = _cp.deepcopy(mock_plan_valid)
        _ti["steps"][0]["op_kind"] = "approve"
        _ti["allowed_ops"] = ["approve"]
        _ti["authorized_for_real_execution"] = True
        try:
            validate_real_plan(_ti, "SP-ADVANCE-TEST")
            t7_invalid_fail = False
        except ValueError:
            t7_invalid_fail = True
        # Invalid: missing --reviews must FAIL.
        _tm = _cp.deepcopy(mock_plan_valid)
        _tm["steps"][0]["argv"] = [a for a in _tm["steps"][0]["argv"] if a != "--reviews"]
        _tm["authorized_for_real_execution"] = True
        try:
            validate_real_plan(_tm, "SP-ADVANCE-TEST")
            t7_missing_fail = False
        except ValueError:
            t7_missing_fail = True
        t7_ok = bool(t7_valid_pass and t7_invalid_fail and t7_missing_fail)
        t7_notes = []
        if not t7_valid_pass:
            t7_notes.append(f"valid advance plan failed: {t7_valid_err[:200]}")
        if not t7_invalid_fail:
            t7_notes.append("invalid op_kind approve unexpectedly passed (must fail)")
        if not t7_missing_fail:
            t7_notes.append("missing --reviews unexpectedly passed (must fail)")
        s7 = {"trial": "T7-advance-plan-admission", "ok": t7_ok, "notes": t7_notes, "valid_pass": t7_valid_pass, "invalid_op_rejected": t7_invalid_fail, "missing_reviews_rejected": t7_missing_fail, "script_sha256": script_h, "harness_version": HARNESS_VERSION, "note": "mocks DATA only (synthetic State/preserved in scratch, real FULL776 manifest for source pins); actual normal operations unexecuted; no project imports/Git/child."}
    except Exception as e:
        s7 = {"trial": "T7-advance-plan-admission", "ok": False, "notes": [f"exception: {e!r}"], "script_sha256": script_h, "harness_version": HARNESS_VERSION}
    (t7_dir / "trial-summary.json").write_text(json.dumps(s7, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summaries.append(s7)
    print(f"SELFTEST T7 {'PASS' if s7['ok'] else 'FAIL'} {s7['notes']} (advance admission, mocks DATA, no child, actual ops unexecuted)")

    # T8 v5 exact: SelectionAdvance lifecycle_state/history/machine/provenance/next_action/terminal_reason/new-CP bindings with mocks DATA (synthetic State + EVIDENCE_REVIEWED.json-named CP in scratch, no project imports, no real State, no child; actual ops unexecuted).
    # Allowed: lifecycle_state EVIDENCE_REVIEWED→SELECTION_COMPLETE; history exact prefix + one {from EVIDENCE, to SELECTION, recorded_at==CP.recorded_at, repo==expected_head}; mc.selection pending→passed; prov.selection null→{path repo-rel, sha ACTUAL}; next_action stage:architecture; terminal_reason null; CP basename EVIDENCE_REVIEWED.json with from/to EVIDENCE→SELECTION.
    # Disallowed: other-field change, Human-flag change, wrong CP basename, wrong history sha must FAIL; partial State JSON must preserve bytes/hash error STOP (no rollback).
    t8_dir = scratch_run / "t8-mutable-scope"
    t8_dir.mkdir(parents=False, exist_ok=False)
    try:
        _t8_head = "deaa75b0e10189334eb30583b5fcc3878ff3b701"
        _t8_recorded = "2026-11-25T00:00:00Z"
        before_doc = {"lifecycle_state": "EVIDENCE_REVIEWED", "machine_checkpoints": {"selection": "pending", "architecture": "pending"}, "checkpoint_provenance": {"selection": None, "architecture": None}, "history": [{"from": None, "to": "EVIDENCE_REVIEWED", "recorded_at": "2026-01-01T00:00:00Z", "repository_commit_sha": "aaa"}], "next_action": "stage:selection", "terminal_reason": None, "production_state": {"sha256": "keep"}, "other_field": "keep"}
        after_ok_doc = {"lifecycle_state": "SELECTION_COMPLETE", "machine_checkpoints": {"selection": "passed", "architecture": "pending"}, "checkpoint_provenance": {"selection": {"path": "MOCK-REL-PLACEHOLDER", "sha256": "MOCK-SHA-PLACEHOLDER"}, "architecture": None}, "history": [{"from": None, "to": "EVIDENCE_REVIEWED", "recorded_at": "2026-01-01T00:00:00Z", "repository_commit_sha": "aaa"}, {"from": "EVIDENCE_REVIEWED", "to": "SELECTION_COMPLETE", "recorded_at": _t8_recorded, "repository_commit_sha": _t8_head}], "next_action": "stage:architecture", "terminal_reason": None, "production_state": {"sha256": "keep"}, "other_field": "keep"}
        # New CP mock: basename MUST be EVIDENCE_REVIEWED.json (FROM-state file).
        new_cp_dir = Path(str(child_cwd)) / "mock-checkpoints"
        new_cp_dir.mkdir(parents=True, exist_ok=True)
        new_cp_path = os.path.join(str(new_cp_dir), "EVIDENCE_REVIEWED.json")
        Path(new_cp_path).write_text(json.dumps({"from_state": "EVIDENCE_REVIEWED", "to_state": "SELECTION_COMPLETE", "recorded_at": _t8_recorded}, sort_keys=True), encoding="utf-8")
        import hashlib as _t8hl
        _t8_cp_sha = _t8hl.sha256(Path(new_cp_path).read_bytes()).hexdigest()
        _t8_rel = os.path.relpath(new_cp_path, str(child_cwd))
        after_ok_doc["checkpoint_provenance"]["selection"] = {"path": _t8_rel, "sha256": _t8_cp_sha}
        after_bad_doc = json.loads(json.dumps(after_ok_doc))
        after_bad_doc["production_state"] = {"sha256": "CHANGED"}
        after_human_doc = json.loads(json.dumps(after_ok_doc))
        after_human_doc["next_action"] = "stage:architecture-human-approved"
        after_human_doc["human_approval"] = True
        after_wrongcp_doc = json.loads(json.dumps(after_ok_doc))
        after_wrongcp_doc["history"][1]["repository_commit_sha"] = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
        # Allowed diff must PASS.
        try:
            b_path = t8_dir / "before-state.json"
            a_path = t8_dir / "after-state-ok.json"
            b_path.write_bytes((json.dumps(before_doc, sort_keys=True) + "\n").encode())
            a_path.write_bytes((json.dumps(after_ok_doc, sort_keys=True) + "\n").encode())
            # v6: b_path is the captured snapshot; bind its hash/bytes explicitly.
            _t8_braw = b_path.read_bytes()
            _t8_bsha, _t8_bn = sha256_bytes(_t8_braw), len(_t8_braw)
            r_ok2 = check_advance_post(str(child_cwd), str(b_path), str(a_path), new_cp_path, "normalSelectionAdvance", _t8_head, _t8_bsha, _t8_bn)
            t8_allowed_pass = True
            t8_allowed_err = ""
        except ValueError as e:
            t8_allowed_pass = False
            t8_allowed_err = str(e)
        # Disallowed other-field change must FAIL.
        try:
            a_bad_path = t8_dir / "after-state-bad.json"
            a_bad_path.write_bytes((json.dumps(after_bad_doc, sort_keys=True) + "\n").encode())
            check_advance_post(str(child_cwd), str(b_path), str(a_bad_path), new_cp_path, "normalSelectionAdvance", _t8_head, _t8_bsha, _t8_bn)
            t8_disallowed_fail = False
        except ValueError:
            t8_disallowed_fail = True
        # Human-flag change must FAIL.
        try:
            a_human_path = t8_dir / "after-state-human.json"
            a_human_path.write_bytes((json.dumps(after_human_doc, sort_keys=True) + "\n").encode())
            check_advance_post(str(child_cwd), str(b_path), str(a_human_path), new_cp_path, "normalSelectionAdvance", _t8_head, _t8_bsha, _t8_bn)
            t8_human_fail = False
        except ValueError:
            t8_human_fail = True
        # Wrong history sha (not expected_head) must FAIL (no fabricated after SHA).
        try:
            a_wrong_path = t8_dir / "after-state-wrongcp.json"
            a_wrong_path.write_bytes((json.dumps(after_wrongcp_doc, sort_keys=True) + "\n").encode())
            check_advance_post(str(child_cwd), str(b_path), str(a_wrong_path), new_cp_path, "normalSelectionAdvance", _t8_head, _t8_bsha, _t8_bn)
            t8_wrong_fail = False
        except ValueError:
            t8_wrong_fail = True
        # Wrong CP basename must FAIL.
        try:
            wrong_cp_path = os.path.join(str(new_cp_dir), "SELECTION_COMPLETE.json")
            Path(wrong_cp_path).write_bytes(Path(new_cp_path).read_bytes())
            check_advance_post(str(child_cwd), str(b_path), str(a_path), wrong_cp_path, "normalSelectionAdvance", _t8_head, _t8_bsha, _t8_bn)
            t8_basename_fail = False
        except ValueError:
            t8_basename_fail = True
        # Partial State JSON must preserve bytes/hash error STOP (no rollback).
        try:
            a_part_path = t8_dir / "after-state-partial.json"
            a_part_path.write_bytes(b'{"lifecycle_state": "SELECTION_COMPLETE", "machine_checkpoints": ')
            check_advance_post(str(child_cwd), str(b_path), str(a_part_path), new_cp_path, "normalSelectionAdvance", _t8_head, _t8_bsha, _t8_bn)
            t8_partial_fail = False
            t8_partial_bytes_preserved = False
        except ValueError as e:
            t8_partial_fail = "preserve" in str(e).lower() or "JSON parse failed" in str(e) or "partial" in str(e).lower()
            t8_partial_bytes_preserved = a_part_path.is_file()
            t8_partial_fail = bool(t8_partial_fail and t8_partial_bytes_preserved)
        t8_ok = bool(t8_allowed_pass and t8_disallowed_fail and t8_human_fail and t8_wrong_fail and t8_basename_fail and t8_partial_fail)
        t8_notes = []
        if not t8_allowed_pass:
            t8_notes.append(f"allowed exact diff failed: {t8_allowed_err[:200]}")
        if not t8_disallowed_fail:
            t8_notes.append("disallowed other-field change unexpectedly passed (must fail)")
        if not t8_human_fail:
            t8_notes.append("Human-flag change unexpectedly passed (must fail)")
        if not t8_wrong_fail:
            t8_notes.append("wrong history sha unexpectedly passed (must fail, no fabricated after SHA)")
        if not t8_basename_fail:
            t8_notes.append("wrong CP basename SELECTION_COMPLETE.json unexpectedly passed (must fail; Selection creates EVIDENCE_REVIEWED.json)")
        if not t8_partial_fail:
            t8_notes.append("partial JSON did not preserve bytes/hash STOP as required")
        s8 = {"trial": "T8-mutable-scope-diff-v5-exact", "ok": t8_ok, "notes": t8_notes, "allowed_pass": t8_allowed_pass, "disallowed_rejected": t8_disallowed_fail, "human_rejected": t8_human_fail, "wrong_sha_rejected": t8_wrong_fail, "basename_rejected": t8_basename_fail, "partial_preserved_stop": t8_partial_fail, "script_sha256": script_h, "harness_version": HARNESS_VERSION, "note": "mocks DATA only (synthetic State/CP in scratch, no project imports, no real State, no child); actual normal operations unexecuted; no Fake CORE PASS."}
    except Exception as e:
        s8 = {"trial": "T8-mutable-scope-diff", "ok": False, "notes": [f"exception: {e!r}"], "script_sha256": script_h, "harness_version": HARNESS_VERSION}
    (t8_dir / "trial-summary.json").write_text(json.dumps(s8, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summaries.append(s8)
    print(f"SELFTEST T8 {'PASS' if s8['ok'] else 'FAIL'} {s8['notes']} (mutable-scope diff, mocks DATA, no child, actual ops unexecuted)")

    # T9 v6: before-image capture regression (observer DATA only; checkpoint
    # fixtures explicit, NOT a CORE PASS, actual ops unexecuted, no project).
    # SAME capture helper as real execute; no Git/project gate invocation.
    t9_dir = scratch_run / "t9-before-capture"
    t9_dir.mkdir(parents=False, exist_ok=False)
    try:
        _t9_head = "deaa75b0e10189334eb30583b5fcc3878ff3b701"
        _t9_rec = "2026-11-30T00:00:00Z"
        _t9_before = {"lifecycle_state": "EVIDENCE_REVIEWED", "machine_checkpoints": {"selection": "pending", "architecture": "pending"}, "checkpoint_provenance": {"selection": None, "architecture": None}, "history": [{"from": None, "to": "EVIDENCE_REVIEWED", "recorded_at": "2026-01-01T00:00:00Z", "repository_commit_sha": "aaa"}], "next_action": "stage:selection", "terminal_reason": None, "other_field": "keep"}
        _t9_live = t9_dir / "live-state.json"
        _t9_live.write_bytes((json.dumps(_t9_before, sort_keys=True) + "\n").encode())
        _t9_braw = _t9_live.read_bytes()
        _t9_bsha, _t9_bn = sha256_bytes(_t9_braw), len(_t9_braw)
        _t9_log = t9_dir / "capture-log"
        _t9_log.mkdir(parents=False, exist_ok=False)
        _t9_snap = _t9_log / "mutable-before-state.json"
        # SAME helper as execute: capture + pin stored.
        _t9_pin = capture_mutable_before_state(str(_t9_live), _t9_bsha, _t9_bn, _t9_snap)
        t9_pin_ok = bool(_t9_pin.get("sha256") == _t9_bsha and _t9_pin.get("bytes") == _t9_bn and _t9_snap.read_bytes() == _t9_braw)
        t9_notes: list[str] = []
        if not t9_pin_ok:
            t9_notes.append("capture pin/snapshot bytes mismatch")
        # Capture with wrong expected hash must refuse (source mismatch, no fallback).
        try:
            capture_mutable_before_state(str(_t9_live), "0" * 64, _t9_bn, t9_dir / "bad-snap.json")
            t9_caprefuse = False
        except ValueError:
            t9_caprefuse = True
        if not t9_caprefuse:
            t9_notes.append("wrong-hash capture unexpectedly passed (must refuse)")
        # New CP fixture (basename EVIDENCE_REVIEWED.json, FROM-state file).
        _t9_cpdir = Path(str(child_cwd)) / "t9-cp"
        _t9_cpdir.mkdir(parents=True, exist_ok=True)
        _t9_cp = os.path.join(str(_t9_cpdir), "EVIDENCE_REVIEWED.json")
        Path(_t9_cp).write_text(json.dumps({"from_state": "EVIDENCE_REVIEWED", "to_state": "SELECTION_COMPLETE", "recorded_at": _t9_rec}, sort_keys=True), encoding="utf-8")
        _t9_cpsha = sha256_bytes(Path(_t9_cp).read_bytes())
        _t9_rel = os.path.relpath(_t9_cp, str(child_cwd))
        # Overwrite LIVE with valid after BEFORE postcheck (simulates child write).
        _t9_after = {"lifecycle_state": "SELECTION_COMPLETE", "machine_checkpoints": {"selection": "passed", "architecture": "pending"}, "checkpoint_provenance": {"selection": {"path": _t9_rel, "sha256": _t9_cpsha}, "architecture": None}, "history": list(_t9_before["history"]) + [{"from": "EVIDENCE_REVIEWED", "to": "SELECTION_COMPLETE", "recorded_at": _t9_rec, "repository_commit_sha": _t9_head}], "next_action": "stage:architecture", "terminal_reason": None, "other_field": "keep"}
        _t9_live.write_bytes((json.dumps(_t9_after, sort_keys=True) + "\n").encode())
        t9_diverged = bool(_t9_live.read_bytes() != _t9_snap.read_bytes())
        if not t9_diverged:
            t9_notes.append("live/snapshot unexpectedly identical (overwrite failed)")
        try:
            check_advance_post(str(child_cwd), str(_t9_snap), str(_t9_live), _t9_cp, "normalSelectionAdvance", _t9_head, _t9_bsha, _t9_bn)
            t9_pass = True
            t9_pass_err = ""
        except ValueError as e:
            t9_pass = False
            t9_pass_err = str(e)
        if not t9_pass:
            t9_notes.append(f"captured-before valid transition failed: {t9_pass_err[:160]}")
        # Negatives on live-after variants (snapshot unchanged).
        def _t9_rejects(doc: dict, label: str) -> bool:
            p = t9_dir / f"after-{label}.json"
            p.write_bytes((json.dumps(doc, sort_keys=True) + "\n").encode())
            try:
                check_advance_post(str(child_cwd), str(_t9_snap), str(p), _t9_cp, "normalSelectionAdvance", _t9_head, _t9_bsha, _t9_bn)
                return False
            except ValueError:
                return True

        _t9_other = json.loads(json.dumps(_t9_after))
        _t9_other["other_field"] = "CHANGED"
        _t9_hum = json.loads(json.dumps(_t9_after))
        _t9_hum["next_action"] = "stage:architecture-human-approved"
        _t9_hum["human_approval"] = True
        _t9_prv = json.loads(json.dumps(_t9_after))
        _t9_prv["checkpoint_provenance"]["selection"] = {"path": _t9_rel, "sha256": "f" * 64}
        _t9_hst = json.loads(json.dumps(_t9_after))
        _t9_hst["history"][1]["repository_commit_sha"] = "b" * 40
        t9_neg = {"other": _t9_rejects(_t9_other, "other"), "human": _t9_rejects(_t9_hum, "human"), "prov": _t9_rejects(_t9_prv, "prov"), "history": _t9_rejects(_t9_hst, "history")}
        for k, v in t9_neg.items():
            if not v:
                t9_notes.append(f"invalid {k} unexpectedly passed (must reject)")
        # Snapshot deleted/mutated must NOT fall back to live.
        _t9_del = t9_dir / "gone-snap.json"
        try:
            check_advance_post(str(child_cwd), str(_t9_del), str(_t9_live), _t9_cp, "normalSelectionAdvance", _t9_head, _t9_bsha, _t9_bn)
            t9_nofallback = False
        except ValueError:
            t9_nofallback = True
        if not t9_nofallback:
            t9_notes.append("deleted snapshot unexpectedly passed (must fail, no live fallback)")
        _t9_mut = t9_dir / "mut-snap.json"
        _t9_mut.write_bytes(b'{"mutated": true}')
        try:
            check_advance_post(str(child_cwd), str(_t9_mut), str(_t9_live), _t9_cp, "normalSelectionAdvance", _t9_head, _t9_bsha, _t9_bn)
            t9_nomut = False
        except ValueError:
            t9_nomut = True
        if not t9_nomut:
            t9_notes.append("mutated snapshot unexpectedly passed (must fail)")
        t9_ok = bool(t9_pin_ok and t9_caprefuse and t9_diverged and t9_pass and all(t9_neg.values()) and t9_nofallback and t9_nomut)
        s9 = {"trial": "T9-before-image-capture-regression", "ok": t9_ok, "notes": t9_notes, "pin_stored": t9_pin_ok, "capture_mismatch_refused": t9_caprefuse, "live_overwritten_pre_postcheck": t9_diverged, "captured_before_pass": t9_pass, "negatives_rejected": t9_neg, "deleted_snapshot_no_fallback": t9_nofallback, "mutated_snapshot_rejected": t9_nomut, "script_sha256": script_h, "harness_version": HARNESS_VERSION, "note": "observer DATA only (own scratch State/CP fixtures, SAME capture/postcheck helpers, no project/Git/child); checkpoint fixtures explicit, NOT a CORE PASS; actual ops unexecuted."}
    except Exception as e:
        s9 = {"trial": "T9-before-image-capture-regression", "ok": False, "notes": [f"exception: {e!r}"], "script_sha256": script_h, "harness_version": HARNESS_VERSION}
    (t9_dir / "trial-summary.json").write_text(json.dumps(s9, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summaries.append(s9)
    print(f"SELFTEST T9 {'PASS' if s9['ok'] else 'FAIL'} {s9['notes']} (before-image capture, mocks DATA, no child, actual ops unexecuted)")

    # T10 v7: Architecture-report admission (DATA only, no child/project/Git).
    # Valid: validator module + 3 arch artifacts + fresh ...architecture-r1.json
    # output + report-mode groups (preserved, no mutable). Negatives must fail:
    # agent module, advance-stage command, 2 artifacts, missing expected_report.
    t10_dir = scratch_run / "t10-report-admission"
    t10_dir.mkdir(parents=False, exist_ok=False)
    try:
        import copy as _t10cp
        _t10_mk = os.path.join(str(child_cwd), "t10-fake-architecture-r1.json")
        _t10_base_argv = [sys.executable, "-m", "scripts.survey_stage_validation_v2", "--repo-root", str(child_cwd), "--state", "sources/SP-efficient-llm-2026/production-state.json", "--artifact", "issue-architecture=sources/SP-efficient-llm-2026/architecture-v2.json", "--artifact", "architecture-review-summary=sources/SP-efficient-llm-2026/architecture-review-summary-v2.json", "--artifact", "architecture-review-attention=sources/SP-efficient-llm-2026/architecture-review-attention-v2.json", "--output", "sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-architecture-r1.json"]
        _t10_plan = {
            "plan_id": "SELFTEST-REPORT-VALID", "plan_kind": "EXECUTE", "issue_id": "SP-efficient-llm-2026",
            "authorized_for_real_execution": False, "allowed_ops": ["normalArchitectureReport"],
            "harness_sha256": script_h, "source_manifest_sha256": "b0cc3104a34abdefc7317634e32699cc525da37b0b8111b23d10ce26ae036289",
            "source_expected": {"expected_head": "deaa75b0e10189334eb30583b5fcc3878ff3b701", "expected_parent": "e59fa9bc5f323a640fd922412de7757e60eb5944", "expected_tree": "7aa6859c75655495f406f6fb345151ae840b8295", "intended_total": 776, "expected_diff_name_only": ["a"], "stage_git_blob": "2ecf8271f64e59cddf1b0e818e9caf75b8544079", "test_git_blob": "cd6dec38aaeeced61bcbd62f58fabf2b6ebbcc4f", "source_full776": [{"rel_path": f"f{i:04d}", "sha256": "0" * 64, "bytes": 0, "git_mode": "100644", "physical_mode": "0o664"} for i in range(776)]},
            "material_expected": {"preserved_exact": [{"abs_path": os.path.join(str(child_cwd), "keep.json"), "expected_sha256": "0" * 64, "byte_count": 0}], "absent_targets": [_t10_mk]},
            "steps": [{"step_id": "RPT", "op_id": "SELFTEST-RPT", "issue_id": "SP-efficient-llm-2026", "stage": "SP", "op_kind": "normalArchitectureReport", "argv": _t10_base_argv, "cwd": str(child_cwd), "deadline_s": 1200, "expected_report": _t10_mk}],
            "raw_parent": str(scratch_run / "t10-raw"), "markers_dir": str(scratch_run / "t10-markers"),
        }
        _t10_tp = _t10cp.deepcopy(_t10_plan)
        _t10_tp["authorized_for_real_execution"] = True
        try:
            validate_real_plan(_t10_tp, "RPT")
            t10_valid, t10_valid_err = True, ""
        except ValueError as e:
            t10_valid, t10_valid_err = False, str(e)
        def _t10_neg(mutate: str) -> bool:
            _tq = _t10cp.deepcopy(_t10_plan)
            _tq["authorized_for_real_execution"] = True
            _av = list(_tq["steps"][0]["argv"])
            if mutate == "agent-module":
                _av[2] = "scripts.survey_agent_control_v2"
            elif mutate == "advance-command":
                _av.insert(4, "advance-stage")
            elif mutate == "two-artifacts":
                _ix = _av.index("--artifact")
                del _av[_ix:_ix + 2]
            elif mutate == "no-report-target":
                del _tq["steps"][0]["expected_report"]
            else:
                raise AssertionError(mutate)
            _tq["steps"][0]["argv"] = _av
            try:
                validate_real_plan(_tq, "RPT")
                return False
            except ValueError:
                return True
        t10_negs = {m: _t10_neg(m) for m in ("agent-module", "advance-command", "two-artifacts", "no-report-target")}
        t10_ok = bool(t10_valid and all(t10_negs.values()))
        t10_notes = []
        if not t10_valid:
            t10_notes.append(f"valid report plan failed: {t10_valid_err[:160]}")
        for m, v in t10_negs.items():
            if not v:
                t10_notes.append(f"negative {m} unexpectedly passed (must fail)")
        s10 = {"trial": "T10-report-module-admission", "ok": t10_ok, "notes": t10_notes, "valid_pass": t10_valid, "negatives_rejected": t10_negs, "script_sha256": script_h, "harness_version": HARNESS_VERSION, "note": "DATA only (static plan dicts, no child/project/Git); no Fake CORE PASS; actual ops unexecuted."}
    except Exception as e:
        s10 = {"trial": "T10-report-module-admission", "ok": False, "notes": [f"exception: {e!r}"], "script_sha256": script_h, "harness_version": HARNESS_VERSION}
    (t10_dir / "trial-summary.json").write_text(json.dumps(s10, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summaries.append(s10)
    print(f"SELFTEST T10 {'PASS' if s10['ok'] else 'FAIL'} {s10['notes']} (report admission, DATA only, no child, actual ops unexecuted)")

    # T11 v8: full execute-post sequence through the REAL do_real_step (gate
    # stubbed in-process; pre-absence asserted by hand; gate proven separately).
    # Real stdlib children only, scratch only, no project/Git/imports. Fixture
    # DATA outputs are explicit, never a CORE PASS. Covers: report ok (created
    # output), missing target, unexpected other path, nonzero child, plus an
    # advance full-transition (snapshot flow) and an advance no-op (still gated).
    t11_dir = scratch_run / "t11-post-sequence"
    t11_dir.mkdir(parents=False, exist_ok=False)
    try:
        _t11_repo = scratch_run / "t11-repo"
        _t11_repo.mkdir(parents=False, exist_ok=False)
        _t11_marks = t11_dir / "markers"
        _t11_rawp = t11_dir / "raw"
        _t11_marks.mkdir(parents=False, exist_ok=False)
        _t11_rawp.mkdir(parents=False, exist_ok=False)
        _t11_keep = _t11_repo / "keep.json"
        _t11_keep.write_bytes(b'{"keep": "t11-immutable"}\n')
        _t11_kn, _t11_kh = sha256_file(_t11_keep)
        _t11_other = str(_t11_repo / "other-absent.json")
        _t11_rpt = str(_t11_repo / "t11-fresh-architecture-r1.json")
        _t11_results: dict[str, bool] = {}
        _t11_notes: list[str] = []
        _orig_gate = mandatory_source_material_gate

        def _t11_stub_gate(repo_path: str, source_expected: dict, material_expected: dict) -> dict:
            return {"stub_gate": True, "repo_path": repo_path}

        def _t11_run(op: str, argv: list[str], mat: dict, exp_rpt: str, exp_cp: str, _cwd: str | None = None) -> tuple[int, dict]:
            _pid = f"T11-{op}"
            _pp = t11_dir / f"{_pid}-plan.json"
            _pl = {"plan_id": _pid, "plan_kind": "EXECUTE", "issue_id": "T11", "authorized_for_real_execution": True,
                   "allowed_ops": ["normalArchitectureReport" if exp_rpt else "normalSelectionAdvance"],
                   "source_expected": {"expected_head": "deaa75b0e10189334eb30583b5fcc3878ff3b701"}, "material_expected": mat,
                   "raw_parent": str(_t11_rawp), "markers_dir": str(_t11_marks)}
            _praw = (json.dumps(_pl, indent=2, sort_keys=True) + "\n").encode()
            _pp.write_bytes(_praw)
            _step = {"step_id": _pid, "op_id": _pid, "issue_id": "T11", "stage": "T11",
                     "op_kind": "normalArchitectureReport" if exp_rpt else "normalSelectionAdvance",
                     "argv": argv, "cwd": _cwd or str(_t11_repo), "deadline_s": 30.0,
                     "expected_report": exp_rpt, "expected_new_checkpoint": exp_cp}
            globals()["mandatory_source_material_gate"] = _t11_stub_gate
            try:
                _rc = do_real_step(_pp, _pl, sha256_bytes(_praw), _step, 1.0)
            finally:
                globals()["mandatory_source_material_gate"] = _orig_gate
            _res = json.loads((_t11_rawp / _pid / "RESULT.json").read_bytes().decode())
            return (_rc, _res)

        _t11_mat_r = {"preserved_exact": [{"abs_path": str(_t11_keep), "expected_sha256": _t11_kh, "byte_count": _t11_kn}],
                      "absent_targets": [_t11_rpt, _t11_other]}
        # Pre: all absent.
        assert not os.path.lexists(_t11_rpt) and not os.path.lexists(_t11_other)
        # Case ok: child creates valid JSON DATA output.
        _rc, _rs = _t11_run("RPT-OK", [sys.executable, "-c", "open(r'" + _t11_rpt + "', 'w').write('{\"t11\": \"probe-data\"}')"], _t11_mat_r, _t11_rpt, "")
        _t11_results["report-ok"] = bool(_rc == 0 and _rs.get("wrapper_final") == "ok")
        # Case missing: child writes nothing.
        _rpt2 = str(_t11_repo / "t11-missing-architecture-r1.json")
        _mat2 = {"preserved_exact": _t11_mat_r["preserved_exact"], "absent_targets": [_rpt2, _t11_other]}
        _rc, _rs = _t11_run("RPT-MISSING", [sys.executable, "-c", "print('nothing')"], _mat2, _rpt2, "")
        _t11_results["report-missing-refused"] = bool(_rc == 3 and _rs.get("wrapper_final") == "report-capture-failed")
        # Case other-path: child creates report AND unexpected file.
        _rc, _rs = _t11_run("RPT-OTHER", [sys.executable, "-c", "open(r'" + _t11_rpt + "', 'w').write('{\"t11\": 1}'); open(r'" + _t11_other + "', 'w').write('x')"], _t11_mat_r, _t11_rpt, "")
        try:
            os.remove(_t11_other)
        except OSError:
            pass
        try:
            os.remove(_t11_rpt)
        except OSError:
            pass
        _t11_results["report-other-refused"] = bool(_rc == 3 and _rs.get("wrapper_final") == "absent-violated")
        # Case nonzero: child creates report but exits 2.
        _rc, _rs = _t11_run("RPT-NONZERO", [sys.executable, "-c", "import sys; open(r'" + _t11_rpt + "', 'w').write('{\"t11\": 2}'); sys.exit(2)"], _t11_mat_r, _t11_rpt, "")
        try:
            os.remove(_t11_rpt)
        except OSError:
            pass
        _t11_results["report-nonzero-refused"] = bool(_rc == 3 and _rs.get("wrapper_final") == "child-nonzero")
        # Advance full-transition via REAL snapshot flow (child transforms live).
        _t11_head = "deaa75b0e10189334eb30583b5fcc3878ff3b701"
        _t11_arepo = scratch_run / "t11-adv-repo"
        _t11_arepo.mkdir(parents=False, exist_ok=False)
        _t11_alive = _t11_arepo / "live-state.json"
        _t11_acpdir = _t11_arepo / "cp"
        _t11_acpdir.mkdir(parents=False, exist_ok=False)
        _t11_acp = str(_t11_acpdir / "EVIDENCE_REVIEWED.json")
        _t11_arel = os.path.relpath(_t11_acp, str(_t11_arepo))
        _t11_before = {"lifecycle_state": "EVIDENCE_REVIEWED", "machine_checkpoints": {"selection": "pending", "architecture": "pending"}, "checkpoint_provenance": {"selection": None, "architecture": None}, "history": [{"from": None, "to": "EVIDENCE_REVIEWED", "recorded_at": "2026-01-01T00:00:00Z", "repository_commit_sha": "aaa"}], "next_action": "stage:selection", "terminal_reason": None, "other_field": "keep"}
        _t11_alive.write_bytes((json.dumps(_t11_before, sort_keys=True) + "\n").encode())
        _t11_ab, _t11_ah = sha256_file(_t11_alive)
        _t11_akeep = _t11_arepo / "keep.json"
        _t11_akeep.write_bytes(b'{"keep": "t11-adv"}\n')
        _t11_akn, _t11_akh = sha256_file(_t11_akeep)
        _t11_xform = ("import json,hashlib;live=r'" + str(_t11_alive) + "';cp=r'" + _t11_acp + "';"
                      "b=json.load(open(live));rec='2026-11-30T00:00:00Z';"
                      "open(cp,'w').write(json.dumps({'from_state':'EVIDENCE_REVIEWED','to_state':'SELECTION_COMPLETE','recorded_at':rec},sort_keys=True));"
                      "ch=hashlib.sha256(open(cp,'rb').read()).hexdigest();"
                      "a=dict(b);a['lifecycle_state']='SELECTION_COMPLETE';"
                      "amc=dict(b['machine_checkpoints']);amc['selection']='passed';a['machine_checkpoints']=amc;"
                      "a['checkpoint_provenance']={'selection':{'path':r'" + _t11_arel + "','sha256':ch},'architecture':None};"
                      "a['history']=list(b['history'])+[{'from':'EVIDENCE_REVIEWED','to':'SELECTION_COMPLETE','recorded_at':rec,'repository_commit_sha':r'" + _t11_head + "'}];"
                      "a['next_action']='stage:architecture';"
                      "open(live,'w').write(json.dumps(a,sort_keys=True)+'\\n')")
        _t11_mat_a = {"preserved_exact": [{"abs_path": str(_t11_akeep), "expected_sha256": _t11_akh, "byte_count": _t11_akn}],
                      "mutable_before_one_State": [{"abs_path": str(_t11_alive), "expected_sha256": _t11_ah, "byte_count": _t11_ab}],
                      "absent_targets": [_t11_acp, str(_t11_arepo / "other-absent.json")]}
        assert not os.path.lexists(_t11_acp)
        _rc, _rs = _t11_run("ADV-OK", [sys.executable, "-c", _t11_xform], _t11_mat_a, "", _t11_acp, str(_t11_arepo))
        _t11_results["advance-transition-ok"] = bool(_rc == 0 and _rs.get("wrapper_final") == "ok")
        for k, v in _t11_results.items():
            if not v:
                _t11_notes.append(f"{k} failed")
        s11 = {"trial": "T11-execute-post-sequence", "ok": bool(all(_t11_results.values())), "notes": _t11_notes, "cases": _t11_results, "script_sha256": script_h, "harness_version": HARNESS_VERSION, "note": "REAL do_real_step (gate stubbed, absence pre-asserted); real stdlib children, scratch only, no project/Git/imports; fixture DATA outputs explicit, NOT a CORE PASS."}
    except Exception as e:
        s11 = {"trial": "T11-execute-post-sequence", "ok": False, "notes": [f"exception: {e!r}"], "script_sha256": script_h, "harness_version": HARNESS_VERSION}
    (t11_dir / "trial-summary.json").write_text(json.dumps(s11, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summaries.append(s11)
    print(f"SELFTEST T11 {'PASS' if s11['ok'] else 'FAIL'} {s11['notes']} (execute post sequence, real do_real_step, scratch stdlib children only)")

    # T12 v9: exact Architecture transition on the REAL check_advance_post
    # (not mirror logic), real before-State SHAPE (prov.architecture None
    # present — no bypass of the null→ref check). Fixture DATA only, scratch,
    # no project/Git/child; checkpoint fixtures explicit, NOT a CORE PASS.
    t12_dir = scratch_run / "t12-arch-exact"
    t12_dir.mkdir(parents=False, exist_ok=False)
    try:
        _t12_head = "deaa75b0e10189334eb30583b5fcc3878ff3b701"
        _t12_rec = "2026-12-01T00:00:00Z"
        _t12_repo = scratch_run / "t12-repo"
        _t12_repo.mkdir(parents=False, exist_ok=False)
        _t12_live = _t12_repo / "live-state.json"
        _t12_before = {"lifecycle_state": "SELECTION_COMPLETE", "machine_checkpoints": {"selection": "passed", "architecture": "pending"}, "checkpoint_provenance": {"selection": {"path": "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json", "sha256": "636e2c6c10e400fa4d26895c66b02bcefa174d91b24dc85ad7c898e73cf178c5"}, "architecture": None}, "history": [{"from": "CANDIDATES_NORMALIZED", "to": "EVIDENCE_REVIEWED", "recorded_at": "2026-11-29T15:59:40Z", "repository_commit_sha": _t12_head}, {"from": "EVIDENCE_REVIEWED", "to": "SELECTION_COMPLETE", "recorded_at": "2026-11-29T15:59:40Z", "repository_commit_sha": _t12_head}], "next_action": "stage:architecture", "terminal_reason": None, "other_field": "keep"}
        _t12_live.write_bytes((json.dumps(_t12_before, sort_keys=True) + "\n").encode())
        _t12_braw = _t12_live.read_bytes()
        _t12_bsha, _t12_bn = sha256_bytes(_t12_braw), len(_t12_braw)
        _t12_log = t12_dir / "capture-log"
        _t12_log.mkdir(parents=False, exist_ok=False)
        _t12_snap = _t12_log / "mutable-before-state.json"
        _t12_pin = capture_mutable_before_state(str(_t12_live), _t12_bsha, _t12_bn, _t12_snap)
        t12_notes: list[str] = []
        t12_pin_ok = bool(_t12_pin.get("sha256") == _t12_bsha and _t12_snap.read_bytes() == _t12_braw)
        if not t12_pin_ok:
            t12_notes.append("capture pin/snapshot mismatch")
        _t12_cpv = _t12_repo / "cp"
        _t12_cpv.mkdir(parents=False, exist_ok=False)
        _t12_cp = str(_t12_cpv / "SELECTION_COMPLETE.json")
        Path(_t12_cp).write_text(json.dumps({"from_state": "SELECTION_COMPLETE", "to_state": "ARCHITECTURE_ESTABLISHED", "recorded_at": _t12_rec}, sort_keys=True), encoding="utf-8")
        _t12_cpsha = sha256_file(Path(_t12_cp))[1]
        _t12_rel = os.path.relpath(_t12_cp, str(_t12_repo))

        def _t12_after(**kw: object) -> dict:
            a = json.loads(json.dumps(_t12_before))
            a["lifecycle_state"] = "ARCHITECTURE_ESTABLISHED"
            a["machine_checkpoints"] = {"selection": "passed", "architecture": "passed"}
            a["checkpoint_provenance"] = {"selection": dict(_t12_before["checkpoint_provenance"]["selection"]), "architecture": {"path": _t12_rel, "sha256": _t12_cpsha}}
            a["history"] = list(_t12_before["history"]) + [{"from": "SELECTION_COMPLETE", "to": "ARCHITECTURE_ESTABLISHED", "recorded_at": _t12_rec, "repository_commit_sha": _t12_head}]
            a["next_action"] = "ARCHITECTURE_REVIEW"
            a["terminal_reason"] = "HUMAN_GATE_REACHED"
            for k, v in kw.items():
                a[k] = v
            return a

        def _t12_check(doc: dict, cp: str, snap: str, bsha: str, bn: int) -> bool:
            """True if postcheck PASSES (used to assert exact passes, negatives fail)."""
            p = t12_dir / f"after-{abs(hash(json.dumps(doc, sort_keys=True))) % 100000000:08d}.json"
            p.write_bytes((json.dumps(doc, sort_keys=True) + "\n").encode())
            try:
                check_advance_post(str(_t12_repo), snap, str(p), cp, "normalArchitectureAdvance", _t12_head, bsha, bn)
                return True
            except ValueError:
                return False

        # Exact transition: overwrite LIVE pre-postcheck (proves snapshot use), must PASS.
        _t12_live.write_bytes((json.dumps(_t12_after(), sort_keys=True) + "\n").encode())
        t12_exact = _t12_check(json.loads(_t12_live.read_bytes().decode()), _t12_cp, str(_t12_snap), _t12_bsha, _t12_bn)
        if not t12_exact:
            t12_notes.append("exact §29 transition unexpectedly failed")
        _t12_neg: dict[str, bool] = {}
        _t12_neg["wrong-next"] = not _t12_check(_t12_after(next_action="stage:architecture"), _t12_cp, str(_t12_snap), _t12_bsha, _t12_bn)
        _t12_neg["wrong-terminal"] = not _t12_check(_t12_after(terminal_reason=None), _t12_cp, str(_t12_snap), _t12_bsha, _t12_bn)
        _t12_neg["wrong-lifecycle"] = not _t12_check(dict(_t12_after(), lifecycle_state="ARCHITECTURE_FOO"), _t12_cp, str(_t12_snap), _t12_bsha, _t12_bn)
        _bad = _t12_after()
        _bad["checkpoint_provenance"] = {"selection": dict(_t12_before["checkpoint_provenance"]["selection"]), "architecture": {"path": _t12_rel, "sha256": "f" * 64}}
        _t12_neg["wrong-prov-sha"] = not _t12_check(_bad, _t12_cp, str(_t12_snap), _t12_bsha, _t12_bn)
        _bad2 = _t12_after()
        _bad2["history"] = list(_t12_before["history"]) + [{"from": "SELECTION_COMPLETE", "to": "ARCHITECTURE_ESTABLISHED", "recorded_at": _t12_rec, "repository_commit_sha": "b" * 40}]
        _t12_neg["wrong-history-sha"] = not _t12_check(_bad2, _t12_cp, str(_t12_snap), _t12_bsha, _t12_bn)
        _bad3 = _t12_after()
        _bad3["history"] = list(_t12_before["history"]) + [{"from": "SELECTION_COMPLETE", "to": "ARCHITECTURE_ESTABLISHED", "recorded_at": _t12_rec, "repository_commit_sha": _t12_head}, {"from": "ARCHITECTURE_ESTABLISHED", "to": "ARCHITECTURE_ESTABLISHED", "recorded_at": _t12_rec, "repository_commit_sha": _t12_head}]
        _t12_neg["double-history"] = not _t12_check(_bad3, _t12_cp, str(_t12_snap), _t12_bsha, _t12_bn)
        _bad4 = _t12_after()
        _bad4["human_gates"] = {"architecture_review": "approved", "publication_preview": "pending"}
        _t12_neg["human-change"] = not _t12_check(_bad4, _t12_cp, str(_t12_snap), _t12_bsha, _t12_bn)
        _bad5 = _t12_after()
        _bad5["other_field"] = "CHANGED"
        _t12_neg["extra-other-field"] = not _t12_check(_bad5, _t12_cp, str(_t12_snap), _t12_bsha, _t12_bn)
        _t12_badcp = str(_t12_cpv / "EVIDENCE_REVIEWED.json")
        Path(_t12_badcp).write_bytes(Path(_t12_cp).read_bytes())
        _t12_neg["wrong-cp-filename"] = not _t12_check(_t12_after(), _t12_badcp, str(_t12_snap), _t12_bsha, _t12_bn)
        _t12_neg["snapshot-deleted"] = not _t12_check(_t12_after(), _t12_cp, str(t12_dir / "gone-snap.json"), _t12_bsha, _t12_bn)
        for k, v in _t12_neg.items():
            if not v:
                t12_notes.append(f"negative {k} unexpectedly passed (must refuse)")
        t12_ok = bool(t12_pin_ok and t12_exact and all(_t12_neg.values()))
        s12 = {"trial": "T12-arch-exact-transition", "ok": t12_ok, "notes": t12_notes, "pin_stored": t12_pin_ok, "exact_pass": t12_exact, "negatives_refused": _t12_neg, "script_sha256": script_h, "harness_version": HARNESS_VERSION, "note": "REAL check_advance_post (not mirror), real before shape with prov None present, scratch DATA only, no project/Git/child; fixtures explicit, NOT a CORE PASS."}
    except Exception as e:
        s12 = {"trial": "T12-arch-exact-transition", "ok": False, "notes": [f"exception: {e!r}"], "script_sha256": script_h, "harness_version": HARNESS_VERSION}
    (t12_dir / "trial-summary.json").write_text(json.dumps(s12, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summaries.append(s12)
    print(f"SELFTEST T12 {'PASS' if s12['ok'] else 'FAIL'} {s12['notes']} (arch exact transition, real postcheck, scratch DATA only)")

    all_ok = all(bool(s.get("ok")) for s in summaries)
    overall = {
        "selftest": True,
        "no_auth": True,
        "no_real_project_attempt": True,
        "run_id": run_id,
        "utc": utc_now_iso(),
        "harness_version": HARNESS_VERSION,
        "script_path": str(script_p),
        "script_sha256": script_h,
        "script_bytes": script_n,
        "python": sys.executable,
        "scratch_parent": str(scratch_parent),
        "scratch_run": str(scratch_run),
        "child_cwd": str(child_cwd),
        "grace_s": grace_s,
        "trials": summaries,
        "all_ok": all_ok,
        "note": "SELFTEST status only; NOT a CORE PASS, no authority for real execution. Real SP/W34 validation requires separate future root dispatch with fully pinned plan.",
    }
    # Preserve NEW unique logs in packet log_dir/run_id (parent writes).
    (run_dir / "SELFTEST-SUMMARY.json").write_text(json.dumps(overall, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    # Copy trial summaries + child output hashes into run_dir for review.
    for idx, s in enumerate(summaries):
        (run_dir / f"trial-{idx+1:02d}-{s.get('trial','unknown')}.json").write_text(json.dumps(s, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    # Also copy scratch trial raw (stdout/stderr bytes) for T1-T3/T6? They are
    # small; copy bytes for evidence (parent copy, child did not write packet).
    for tname in ("t1-success", "t2-nonzero", "t3-timeout", "t6-kill"):
        src_d = scratch_run / tname
        if src_d.is_dir():
            for fn in ("child-stdout.bin", "child-stderr.bin", "trial-summary.json"):
                src_f = src_d / fn
                if src_f.is_file():
                    try:
                        data = src_f.read_bytes()[:65536]
                        (run_dir / f"{tname}-{fn}").write_bytes(data)
                    except OSError:
                        pass
    # Copy T4 marker evidence (small).
    try:
        (run_dir / "t4-summary.json").write_text((scratch_run / "t4-summary.json").read_text(encoding="utf-8"), encoding="utf-8")
    except OSError:
        pass
    print(f"SELFTEST done all_ok={all_ok} preserved={run_dir} (SELFTEST only, no auth)")
    return 0 if all_ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Packet-local one-shot stage-validation harness (stdlib only).")
    ap.add_argument("--plan", help="ABS path to operation plan JSON (execute or preflight mode)")
    ap.add_argument("--step-id", help="step_id to execute/preflight")
    ap.add_argument("--grace-s", type=float, default=DEFAULT_GRACE_S, help="bounded TERM grace seconds (default 5)")
    ap.add_argument("--preflight-only", action="store_true", help="READONLY-preflight: SAME mandatory gate, no marker/child (allowed now after setup auth)")
    ap.add_argument("--selftest", action="store_true", help="run harmless stdlib-only selftests (allowed now)")
    ap.add_argument("--selftest-log-dir", help="ABS packet raw-selftests dir for preserved logs (selftest mode)")
    ap.add_argument("--scratch-parent", help="ABS owned scratch parent e.g. /tmp/opencode/... (selftest mode)")
    args = ap.parse_args(argv)

    if args.selftest:
        if not args.selftest_log_dir or not args.scratch_parent:
            print("SELFTEST requires --selftest-log-dir and --scratch-parent (both ABS)", file=sys.stderr)
            return 1
        log_dir = Path(args.selftest_log_dir)
        scratch_parent = Path(args.scratch_parent)
        if not log_dir.is_absolute() or not scratch_parent.is_absolute():
            print("SELFTEST dirs must be ABS", file=sys.stderr)
            return 1
        # Safety: scratch_parent must be under /tmp/opencode or ignored runtime
        # scratch to prevent parent real mutation. Allow /tmp/opencode/* and
        # */.rephase-1-editorial-runtime/* (ignored). Refuse otherwise.
        sp = str(scratch_parent)
        allowed = ("/tmp/opencode" in sp) or (".rephase-1-editorial-runtime" in sp)
        if not allowed:
            print(f"SELFTEST scratch-parent must be owned /tmp/opencode or ignored runtime scratch, got {sp!r}", file=sys.stderr)
            return 1
        if args.grace_s < 0 or args.grace_s > 30:
            print("SELFTEST grace-s must be 0..30", file=sys.stderr)
            return 1
        return run_selftests(log_dir, scratch_parent, float(args.grace_s))

    # Real mode (execute future §12, or preflight-only §11 now).
    if not args.plan or not args.step_id:
        print("execute/preflight requires --plan and --step-id (TEMPLATE MUST refuse)", file=sys.stderr)
        return 1
    plan_path = Path(args.plan)
    if not plan_path.is_absolute():
        print("plan path must be ABS", file=sys.stderr)
        return 1
    if args.grace_s < 0 or args.grace_s > 30:
        print("grace-s must be 0..30", file=sys.stderr)
        return 1
    try:
        _, plan, plan_sha = load_and_validate_plan(plan_path)
    except ValueError as e:
        print(f"harness STOP plan-load-failed: {e}", file=sys.stderr)
        return 1
    # Dispatch on op_kind (find step without full validation to avoid auth/TBD blocking dispatch decision; full validation happens in per-op validators).
    # For preparation ONLY (no execute), use --preflight-only (RO preflight, no child, no execute marker) for bound SP ADVANCE; static review only for W34 template PENDING (TBD expected, non-execute).
    # Peek step op_kind (no validation yet).
    peek_step = None
    try:
        for s in plan.get("steps", []):
            if isinstance(s, dict) and s.get("step_id") == args.step_id:
                peek_step = s
                break
    except Exception:
        peek_step = None
    peek_op = peek_step.get("op_kind") if isinstance(peek_step, dict) else None
    if args.preflight_only:
        # v4 advance RO preflight (no child, no execute marker, preflight markers/raw separate).
        if peek_op in ALLOWED_FORWARD_OPS:
            # Static structure review first (no Git/child/marker; allows auth FALSE/PENDING for preparation, checks pins/argv/groups/TBD).
            # For SP bound (no TBD): must pass structure (pins correct). For W34 template PENDING (TBD for SP after): must fail with TBD/PENDING as expected non-execute (do NOT run preflight gate on TBD – skip to avoid false BLOCK; static review confirms PENDING correctly marked).
            try:
                # Use validate_advance_plan_structure which bypasses auth (in-memory auth True) to test pins; W34 template with TBD/PENDING will fail with TBD (expected).
                step = validate_advance_plan_structure(plan, args.step_id)
            except ValueError as e:
                msg = str(e)
                # W34 template PENDING expected failure: TBD/PENDING/64-hex (SP after TBD). Confirm PENDING, do NOT run preflight gate (non-execute template, no RO preflight).
                if "PENDING" in msg or "TBD" in msg or "64-hex" in msg:
                    print(f"harness static review PENDING (non-execute template, expected FAIL-CLOSED, no preflight gate): {e}", file=sys.stderr)
                    return 1
                print(f"harness STOP advance static-review: {e}", file=sys.stderr)
                return 1
            return do_advance_preflight_only(plan_path, plan, plan_sha, step)
        # v3 validation RO preflight (forward-only v4 rejects validation-report-only; v3 remains for validation).
        try:
            step = validate_preflight_plan(plan, args.step_id)
        except ValueError as e:
            print(f"harness STOP preflight-plan-validation: {e}", file=sys.stderr)
            return 1
        return do_preflight_only(plan_path, plan, plan_sha, step)
    # Execute mode (future §14-style dispatch only, not preparation now; v4 advance execute NOT authorized now – preparation ONLY).
    # For v4, execute requires op_kind in forward allowlist + auth True (future separate dispatch will provide EXECUTE artifact with auth True; current preparation plans have auth FALSE/PENDING, so execute will correctly fail closed now – do NOT spawn child during preparation).
    try:
        step = validate_real_plan(plan, args.step_id)
    except ValueError as e:
        print(f"harness STOP plan-validation: {e}", file=sys.stderr)
        return 1
    return do_real_step(plan_path, plan, plan_sha, step, float(args.grace_s))


if __name__ == "__main__":
    raise SystemExit(main())
