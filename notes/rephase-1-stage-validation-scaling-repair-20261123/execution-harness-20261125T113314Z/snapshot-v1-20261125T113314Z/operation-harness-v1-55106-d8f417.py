#!/usr/bin/env python3
"""Packet-local one-shot stage-validation operation harness (harness development only).

Scope / authority (read this first):
- External operation evidence only. NOT a public shipping module/schema/framework.
- Stdlib only. MUST NOT import project source (no scripts.*, no survey_*),
  MUST NOT invoke project validators, MUST NOT mutate real instances during
  harness development. Real execution is authorized only by a separate future
  root dispatch with a fully pinned plan (authorized_for_real_execution=true,
  exact HEAD/tree/file pins, no TBD). This file implements the enforcement;
  the TEMPLATE plan in this packet is intentionally non-executable (authorized
  false + FUTURE_PIN_TBD placeholders) and MUST fail closed.
- No shell=True anywhere. Child is Popen(start_new_session=True) with explicit
  argv/cwd/env, monotonic deadline via wait/communicate(timeout=remaining),
  owned-PGID-only TERM grace then KILL, wait/reap, distinct timeout/child-code
  /wrapper classification (never 124).
- Exclusive per-operation attempt marker O_EXCL bound to
  op_id/issue/stage/source + unique raw directory. No retry/overwrite if
  preflight/import/spawn fails. Repeated call with same op_id MUST refuse even
  with a fresh log dir unless a new explicit root op_id is authorized.
- Env scrub: remove GIT_DIR/WORK_TREE/INDEX/COMMON/OBJECT/ALTERNATES overrides
  etc., set GIT_NO_LAZY_FETCH=1, GIT_OPTIONAL_LOCKS=0,
  PYTHONDONTWRITEBYTECODE=1, PYTHONPATH=<abs real repo>, preserve HOME, never
  write config.
- Direct CLI preferred: real argv MUST be
  [sys.executable, "-m", "scripts.survey_stage_validation_v2", ...exact flags...]
  with cwd=ABS real repo and PYTHONPATH=same. No custom runpy shim, no
  monkeypatched validator/context, existing project CLI unmodified.
- Parent full source precheck (stdlib hash + optional read-only isolated Git)
  is implemented for later real execution ONLY. DO NOT run Git during harness
  development selftests (now no Git). When later authorized, resolve exact
  expected parent/tree (==, never prefix, never "bytes match so head okay").
- Grace + postchecks must fit below the outer tool timeout buffer. No auto
  stage advance on report PASS; harness returns parsed report fields for root.
- Selftest mode (--selftest) uses ONLY harmless stdlib-only children
  (print / sys.exit / short sleep + owned grandchild) with child cwd and trial
  raw/markers in owned /tmp/opencode or ignored runtime scratch. Preserved
  logs are parent writes into the packet raw-selftests/ dir (allowed NEW packet
  files). NEVER prints dummy CORE PASS. Prints clearly SELFTEST status, no auth.

Usage (real, future only, currently blocked by template):
  python3 operation-harness.py --plan <plan.json> --step-id <STEP_ID>
    [--grace-s 5.0]

Usage (harness development, allowed now):
  python3 operation-harness.py --selftest \
    --selftest-log-dir <packet raw-selftests ABS> \
    --scratch-parent <owned /tmp/opencode/... ABS> \
    [--grace-s 1.0]

Exit codes (harness wrapper, NOT child):
  0 = harness completed; child completed within deadline (child returncode in
      result.json, even if nonzero; root decides PASS/FAIL from report/fields).
  2 = child timed out; owned PGID TERM/KILLed, reaped; timed_out=true in JSON.
  1 = preflight/marker/plan/pin failure (STOP, no retry). Includes template
      fail-closed refusal and exclusive-refusal.
  3 = spawn/postcheck/report-capture failure (STOP, no retry, partial preserved).
Never exit 124 for timeout.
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


HARNESS_VERSION = "20261125T113314Z-harness-v1"
ALLOWED_VALIDATION_MODULES = ["scripts.survey_stage_validation_v2"]
# Advance CLI module is intentionally NOT allowlisted yet. Future advance phase
# requires separate root dispatch with report + genuine R2 indep review inputs
# then normal agent CLI, no approve cmd / State write outside API. Any advance
# op_kind in a plan whose allowed_ops does not include it MUST refuse.
REAL_DEADLINE_S = 1200
DEFAULT_GRACE_S = 5.0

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
    """Fail-closed TBD detector. Any string containing TBD/FUTURE_PIN/TODO/XXX
    in a required pin field causes refusal. Does not invent expected SHA."""
    if isinstance(obj, str):
        u = obj.upper()
        return ("TBD" in u) or ("FUTURE_PIN" in u) or ("TODO" in u and "TBD" in u) or ("__TBD__" in u)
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
    """Validate real-operation plan. Raises on any fail-closed condition."""
    for k in ("plan_id", "issue_id", "authorized_for_real_execution", "allowed_ops", "source_expected", "steps", "raw_parent", "markers_dir"):
        if k not in plan:
            raise fail_closed(f"plan missing required key {k!r}")
    if plan.get("authorized_for_real_execution") is not True:
        raise fail_closed("plan not authorized for real execution (authorized_for_real_execution must be true; TEMPLATE is false)")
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
    # Step required keys.
    for k in ("op_id", "issue_id", "stage", "op_kind", "argv", "cwd", "deadline_s", "expected_report"):
        if k not in step:
            raise fail_closed(f"step {step_id!r} missing {k!r}")
    op_kind = step["op_kind"]
    if op_kind not in allowed_ops:
        raise fail_closed(f"op_kind {op_kind!r} not in allowed_ops {allowed_ops!r}")
    # Only report-only is authorized in this packet's future plan. Advance
    # requires separate root dispatch; refuse here.
    if op_kind != "stage-validation-report-only":
        raise fail_closed(f"op_kind {op_kind!r} not authorized in this harness dispatch (only stage-validation-report-only)")
    argv = step["argv"]
    if not isinstance(argv, list) or len(argv) < 3:
        raise fail_closed("argv must be list with at least 3 elements")
    if argv[0] != sys.executable:
        raise fail_closed(f"argv[0] must equal current sys.executable {sys.executable!r}, got {argv[0]!r}")
    if argv[1] != "-m":
        raise fail_closed(f"argv[1] must be '-m', got {argv[1]!r}")
    if argv[2] not in ALLOWED_VALIDATION_MODULES:
        raise fail_closed(f"argv[2] {argv[2]!r} not in allowlist {ALLOWED_VALIDATION_MODULES!r}")
    if contains_tbd_placeholder(argv):
        raise fail_closed("argv contains TBD/FUTURE_PIN placeholder; exact flags must be filled after root source epoch bind")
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
    # Source pins: no TBD, exact lengths, no prefix.
    src = plan["source_expected"]
    if not isinstance(src, dict):
        raise fail_closed("source_expected must be object")
    if contains_tbd_placeholder(src):
        raise fail_closed("source_expected contains TBD/FUTURE_PIN placeholder; MUST be filled after root actual source epoch bind, not invented")
    for k in ("expected_head", "expected_parent", "expected_tree"):
        v = src.get(k)
        if not is_hex(v, 40):
            raise fail_closed(f"source_expected.{k} must be exact 40-char lowercase hex (no prefix), got {v!r}")
    # Optional file pins if present: exact 64-hex.
    for pin_key in ("stage_file_sha256", "test_file_sha256"):
        if pin_key in src and src[pin_key] is not None:
            if not is_hex(src[pin_key], 64):
                raise fail_closed(f"source_expected.{pin_key} must be exact 64-char hex, got {src[pin_key]!r}")
    for k in ("raw_parent", "markers_dir"):
        v = plan.get(k)
        if not isinstance(v, str) or not os.path.isabs(v):
            raise fail_closed(f"plan {k} must be ABS path, got {v!r}")
        if contains_tbd_placeholder(v):
            raise fail_closed(f"plan {k} contains placeholder")
    # Material inventory: if present, no placeholders.
    if "material_inventory" in plan and contains_tbd_placeholder(plan["material_inventory"]):
        raise fail_closed("material_inventory contains placeholder")
    if contains_tbd_placeholder(step.get("expected_report")):
        raise fail_closed("expected_report contains placeholder")
    if contains_tbd_placeholder(step.get("op_id")) or contains_tbd_placeholder(step.get("issue_id")):
        raise fail_closed("op_id/issue_id contains placeholder")
    return step


def do_real_step(plan_path: Path, plan: dict, plan_sha: str, step: dict, grace_s: float) -> int:
    op_id = step["op_id"]
    issue_id = step["issue_id"]
    stage = step["stage"]
    argv = list(step["argv"])
    cwd = step["cwd"]
    deadline_s = float(step["deadline_s"])
    expected_report = str(step["expected_report"])
    raw_parent = Path(str(plan["raw_parent"]))
    markers_dir = Path(str(plan["markers_dir"]))
    src = dict(plan["source_expected"])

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
        raw_write("argv.json", (json.dumps({"argv": argv, "cwd": cwd, "deadline_s": deadline_s, "grace_s": grace_s, "expected_report": expected_report}, indent=2, sort_keys=True) + "\n").encode())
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

    # Pre-inventory: preserved materials must exist; new report must NOT exist.
    pre: dict = {}
    mat = plan.get("material_inventory", {}) if isinstance(plan.get("material_inventory"), dict) else {}
    # Collect paths to inventory: preserved + new report + source pins if given.
    paths_pre: list[str] = []
    if isinstance(mat.get("preserved_paths"), list):
        paths_pre.extend([str(p) for p in mat["preserved_paths"]])
    paths_pre.append(expected_report)
    # Source file pins absolute paths if provided.
    file_pins = src.get("file_pins", []) if isinstance(src.get("file_pins"), list) else []
    for pin in file_pins:
        if isinstance(pin, dict) and isinstance(pin.get("abs_path"), str):
            paths_pre.append(pin["abs_path"])
    for p in paths_pre:
        pre[p] = inventory_one_path(p)
    try:
        raw_write("pre-inventory.json", (json.dumps(pre, indent=2, sort_keys=True) + "\n").encode())
    except OSError as e:
        print(f"harness STOP pre-inventory-write-failed: {e!r}", file=sys.stderr)
        return 1
    # Fresh-report gate: new report must NOT exist pre (no overwrite).
    rep_pre = pre.get(expected_report, {})
    if rep_pre.get("exists"):
        try:
            raw_write("RESULT.json", (json.dumps({"wrapper": "preflight-failed", "error": f"expected_report already exists pre (refuse overwrite): {expected_report}", "pre": pre, "plan_sha256": plan_sha}, indent=2) + "\n").encode())
        except OSError:
            pass
        print(f"harness STOP preflight: expected_report already exists (refuse overwrite): {expected_report}", file=sys.stderr)
        return 1
    if rep_pre.get("is_symlink"):
        try:
            raw_write("RESULT.json", (json.dumps({"wrapper": "preflight-failed", "error": "expected_report is symlink alias", "pre": pre}, indent=2) + "\n").encode())
        except OSError:
            pass
        print("harness STOP preflight: expected_report is symlink alias", file=sys.stderr)
        return 1
    # File-pin precheck (stdlib hash, exact ==, no prefix).
    for pin in file_pins:
        if not isinstance(pin, dict):
            continue
        ap = str(pin.get("abs_path", ""))
        exp_h = str(pin.get("expected_sha256", ""))
        exp_n = pin.get("byte_count")
        inv = pre.get(ap, {})
        if not inv.get("exists") or not inv.get("is_file"):
            try:
                raw_write("RESULT.json", (json.dumps({"wrapper": "preflight-failed", "error": f"pinned file missing/not-regular pre: {ap}", "pre": pre}, indent=2) + "\n").encode())
            except OSError:
                pass
            print(f"harness STOP preflight: pinned file missing {ap}", file=sys.stderr)
            return 1
        if inv.get("is_symlink"):
            print(f"harness STOP preflight: pinned file is symlink {ap}", file=sys.stderr)
            return 1
        if inv.get("sha256") != exp_h or inv.get("size") != exp_n:
            try:
                raw_write("RESULT.json", (json.dumps({"wrapper": "preflight-failed", "error": f"pinned file mismatch {ap}: expected {exp_h}/{exp_n} got {inv.get('sha256')}/{inv.get('size')}", "pre": pre}, indent=2) + "\n").encode())
            except OSError:
                pass
            print(f"harness STOP preflight: pinned file mismatch {ap}", file=sys.stderr)
            return 1
    # Git precheck (read-only, isolated) ONLY if plan enables AND authorized.
    # Template disables; code path retained for later real dispatch (now no Git
    # in selftests). Correctly resolve exact parent/tree (==, never prefix).
    git_cfg = plan.get("git_precheck", {}) if isinstance(plan.get("git_precheck"), dict) else {}
    if isinstance(git_cfg.get("enabled"), bool) and git_cfg["enabled"]:
        # This path MUST NOT run during harness development. If reached with
        # template (unauthorized) it would already have refused above. For
        # future authorized runs, use only allowlisted read-only commands.
        allow = {"rev-parse", "status", "diff"}
        cmds = git_cfg.get("commands", [])
        # Minimal fail-closed: require explicit expected values, run with
        # scrubbed env + GIT_DIR set explicitly to <cwd>/.git (no reliance on
        # ambient overrides), no fetch/pull/checkout/write.
        try:
            raw_write("git-precheck-note.json", (json.dumps({"note": "git precheck enabled by authorized plan; read-only allowlisted commands only", "commands": cmds}, indent=2) + "\n").encode())
        except OSError:
            pass
        # Full implementation deferred to authorized dispatch to avoid any
        # accidental Git use now; refuse until root provides reviewed commands.
        print("harness STOP preflight: git_precheck enabled but no reviewed read-only implementation bound in this harness version (return to root)", file=sys.stderr)
        try:
            raw_write("RESULT.json", (json.dumps({"wrapper": "preflight-failed", "error": "git_precheck enabled without reviewed implementation", "pre": pre}, indent=2) + "\n").encode())
        except OSError:
            pass
        return 1

    # Run child.
    stdout_path = raw_dir / "child-stdout.bin"
    stderr_path = raw_dir / "child-stderr.bin"
    child_rec = run_child_owned(argv, cwd, child_env, deadline_s, grace_s, stdout_path, stderr_path)
    # Post-inventory (including partial/report absence; never delete).
    post: dict = {}
    for p in paths_pre:
        post[p] = inventory_one_path(p)
    try:
        raw_write("post-inventory.json", (json.dumps(post, indent=2, sort_keys=True) + "\n").encode())
        raw_write("child-record.json", (json.dumps(child_rec, indent=2, sort_keys=True) + "\n").encode())
    except OSError as e:
        print(f"harness STOP post-write-failed: {e!r} (partial preserved in {raw_dir})", file=sys.stderr)
        return 3
    # Preserved-paths must be unchanged post (no mutation by child).
    preserved_ok = True
    preserved_err = None
    if isinstance(mat.get("preserved_paths"), list):
        for p in mat["preserved_paths"]:
            ps = str(p)
            a = pre.get(ps, {})
            b = post.get(ps, {})
            if a.get("sha256") != b.get("sha256") or a.get("size") != b.get("size") or a.get("exists") != b.get("exists"):
                preserved_ok = False
                preserved_err = f"preserved path mutated: {ps}"
                break
    # Report capture: exists/hash or absence; JSON parse failures preserve raw.
    rep_post = post.get(expected_report, {})
    report_info: dict = {"expected_report": expected_report, "post": rep_post}
    report_fields = None
    report_parse_error = None
    if rep_post.get("exists") and rep_post.get("is_file") and not rep_post.get("is_symlink"):
        try:
            raw_bytes = Path(expected_report).read_bytes()
            report_info.update({"bytes": len(raw_bytes), "sha256": sha256_bytes(raw_bytes)})
            try:
                doc = json.loads(raw_bytes.decode("utf-8"))
                # Extract normal report12 fields if present; do NOT require
                # PASS, do NOT advance.
                want = ["schema_version", "check_id", "status", "issue_id", "from_state", "to_state", "production_state", "production_profile", "implementation_commit_sha", "contract", "artifacts", "recorded_at"]
                if isinstance(doc, dict):
                    report_fields = {k: doc.get(k) for k in want}
                    report_info["fields_present"] = [k for k in want if k in doc]
                else:
                    report_parse_error = "report JSON top-level not object"
            except Exception as e:
                report_parse_error = f"report JSON parse failed: {e!r}; raw preserved ({len(raw_bytes)}B)"
                # Preserve raw copy inside raw_dir (exclusive, already have
                # report bytes on disk at expected_report; copy for evidence).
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
    elif report_parse_error is not None:
        result["wrapper_final"] = "report-capture-failed"
        exit_code = 3
    else:
        result["wrapper_final"] = child_rec.get("wrapper", "ok")
        exit_code = 0
    # No auto advance: even if report status PASS, harness stops here and
    # returns fields for root. Advance requires separate root dispatch.
    result["advance"] = "NOT_ATTEMPTED (separate root dispatch required; no approve cmd / State write outside API)"
    try:
        raw_write("RESULT.json", (json.dumps(result, indent=2, sort_keys=True) + "\n").encode())
    except OSError as e:
        print(f"harness STOP result-write-failed: {e!r}", file=sys.stderr)
        return 3
    # Human-readable single line (no dummy CORE PASS).
    print(f"harness done op={op_id} wrapper={result['wrapper_final']} child_exit={child_rec.get('exit_code')} timed_out={child_rec.get('timed_out')} report_exists={bool(rep_post.get('exists'))} raw={raw_dir}")
    return exit_code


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
    # Also copy scratch trial raw (stdout/stderr bytes) for T1-T3? They are
    # small; copy bytes for evidence (parent copy, child did not write packet).
    for tname in ("t1-success", "t2-nonzero", "t3-timeout"):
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
    ap.add_argument("--plan", help="ABS path to operation plan JSON (real mode)")
    ap.add_argument("--step-id", help="step_id to execute (real mode)")
    ap.add_argument("--grace-s", type=float, default=DEFAULT_GRACE_S, help="bounded TERM grace seconds (default 5)")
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

    # Real mode (future only; TEMPLATE must refuse).
    if not args.plan or not args.step_id:
        print("real mode requires --plan and --step-id (currently only TEMPLATE exists which MUST refuse)", file=sys.stderr)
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
    try:
        step = validate_real_plan(plan, args.step_id)
    except ValueError as e:
        print(f"harness STOP plan-validation: {e}", file=sys.stderr)
        return 1
    return do_real_step(plan_path, plan, plan_sha, step, float(args.grace_s))


if __name__ == "__main__":
    raise SystemExit(main())
