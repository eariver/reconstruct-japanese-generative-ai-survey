#!/usr/bin/env python3
"""Shared stdlib-only guard + supervised-process helper (packet-specific, no project validator)."""
from __future__ import annotations
import datetime
import hashlib
import json
import os
import pathlib
import signal
import subprocess
import time


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def run_supervised(argv: list[str], cwd: pathlib.Path, env: dict[str, str],
                   deadline_sec: int, raw_dir: pathlib.Path, name: str,
                   kill_after_sec: int = 5) -> dict:
    """Run argv supervised: new session, monotonic deadline, TERM then KILL, reap.
    Saves exclusive argv/cwd/env/pid/pgid/UTC/wall/stdout/stderr/exit/timeout under raw_dir.
    No polling sleeps; uses communicate(timeout). Returns numeric classification dict.
    """
    raw_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()
    start_utc = utc_now()
    (raw_dir / f"{name}-argv.json").write_text(json.dumps(argv, indent=2) + "\n")
    (raw_dir / f"{name}-cwd.txt").write_text(str(cwd) + "\n")
    (raw_dir / f"{name}-UTC-start.txt").write_text(start_utc + "\n")
    (raw_dir / f"{name}-deadline-sec.txt").write_text(str(deadline_sec) + "\n")
    # Record scrubbed env subset + explicit bindings for audit (no secrets).
    keep = ["GIT_NO_LAZY_FETCH", "GIT_OPTIONAL_LOCKS", "GIT_CONFIG_NOSYSTEM",
            "GIT_CONFIG_GLOBAL", "LC_ALL", "PYTHONDONTWRITEBYTECODE", "PYTHONPATH"]
    (raw_dir / f"{name}-env.json").write_text(
        json.dumps({k: env.get(k) for k in keep}, indent=2) + "\n")
    proc = subprocess.Popen(argv, cwd=str(cwd), env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            stdin=subprocess.DEVNULL, start_new_session=True)
    pid = proc.pid
    try:
        pgid = os.getpgid(pid)
    except Exception:
        pgid = -1
    (raw_dir / f"{name}-pid.txt").write_text(str(pid) + "\n")
    (raw_dir / f"{name}-pgid.txt").write_text(str(pgid) + "\n")
    timed_out = False
    killed = False
    try:
        out, err = proc.communicate(timeout=deadline_sec)
        ec = proc.returncode
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(pid, signal.SIGTERM)
        except Exception:
            pass
        try:
            out, err = proc.communicate(timeout=kill_after_sec)
            ec = proc.returncode
        except subprocess.TimeoutExpired:
            killed = True
            try:
                os.killpg(pid, signal.SIGKILL)
            except Exception:
                pass
            out, err = proc.communicate()
            ec = proc.returncode
    end_utc = utc_now()
    wall = time.monotonic() - t0
    (raw_dir / f"{name}-stdout.bin").write_bytes(out or b"")
    suffix = b"\nTIMEOUT\n" if timed_out else b""
    (raw_dir / f"{name}-stderr.bin").write_bytes((err or b"") + suffix)
    (raw_dir / f"{name}-exit.txt").write_text(str(ec) + "\n")
    (raw_dir / f"{name}-UTC-end.txt").write_text(end_utc + "\n")
    (raw_dir / f"{name}-wall-sec.txt").write_text(f"{wall:.3f}\n")
    (raw_dir / f"{name}-timeout.txt").write_text(("1\n" if timed_out else "0\n"))
    (raw_dir / f"{name}-killed.txt").write_text(("1\n" if killed else "0\n"))
    meta = {"name": name, "argv": argv, "cwd": str(cwd), "pid": pid, "pgid": pgid,
            "deadline_sec": deadline_sec, "kill_after_sec": kill_after_sec,
            "exit": ec, "timeout": timed_out, "killed": killed,
            "start_utc": start_utc, "end_utc": end_utc, "wall_sec": wall}
    (raw_dir / f"{name}-meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    return {"exit": ec, "timeout": timed_out, "killed": killed, "stdout": out or b"",
            "stderr": err or b"", "pid": pid, "pgid": pgid, "wall": wall, "meta": meta}
