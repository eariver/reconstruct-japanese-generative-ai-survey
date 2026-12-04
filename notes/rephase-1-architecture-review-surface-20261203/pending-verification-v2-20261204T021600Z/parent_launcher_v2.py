#!/usr/bin/env python3
"""Parent launcher v2: actual runnable supervisor (no commented launcher).
Popen(new session), 1200s monotonic deadline, TERM 5s then KILL, reap.
Exclusive raw+marker outside candidate; post-observation retained on failure without promoting it.
Reuses content_guard.run_supervised (same function exercised by harmless stdlib controls).
"""
from __future__ import annotations
import argparse
import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import content_guard as guard


def scrub_for_child(repo_root: pathlib.Path) -> dict[str, str]:
    e = dict(os.environ)
    for k in list(e.keys()):
        if k.startswith("GIT_") or k in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP",
                                         "PYTHONSAFEPATH", "__PYVENV_LAUNCHER__"):
            del e[k]
        if k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
                 "GIT_CEILING_DIRECTORIES"):
            e.pop(k, None)
    e["GIT_NO_LAZY_FETCH"] = "1"
    e["GIT_OPTIONAL_LOCKS"] = "0"
    e["GIT_CONFIG_NOSYSTEM"] = "1"
    e["GIT_CONFIG_GLOBAL"] = "/dev/null"
    e["LC_ALL"] = "C"
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    e["PYTHONPATH"] = str(repo_root)
    return e


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve()
    plan = json.loads(plan_path.read_text())
    for k in ["issue_id", "cwd", "argv", "env", "verifier", "guard",
              "verifier_sha256", "guard_sha256", "raw_dir",
              "repo_root", "bare_path", "timeout_sec"]:
        if k not in plan:
            print(f"plan missing {k} STOP", file=sys.stderr)
            sys.exit(2)
    issue = plan["issue_id"]
    repo_root = pathlib.Path(plan["repo_root"])
    # Resolve relative repo_root against workspace root (plan cwd parent logic).
    # Plan stores absolute paths; enforce absolute.
    if not repo_root.is_absolute():
        print("repo_root must be absolute STOP", file=sys.stderr)
        sys.exit(2)
    verifier = pathlib.Path(plan["verifier"])
    guard_p = pathlib.Path(plan["guard"])
    if guard.sha256_file(verifier) != plan["verifier_sha256"]:
        print("verifier hash != plan STOP", file=sys.stderr)
        sys.exit(2)
    if guard.sha256_file(guard_p) != plan["guard_sha256"]:
        print("guard hash != plan STOP", file=sys.stderr)
        sys.exit(2)
    # Parent own hash bound if present (mechanically recorded, not hand list).
    if "parent_sha256" in plan:
        if guard.sha256_file(pathlib.Path(__file__).resolve()) != plan["parent_sha256"]:
            print("parent hash != plan STOP", file=sys.stderr)
            sys.exit(2)
    raw_base = pathlib.Path(plan["raw_dir"])
    if raw_base.exists():
        print(f"RAW exists STOP {raw_base}", file=sys.stderr)
        sys.exit(2)
    raw_base.mkdir(parents=True, exist_ok=False)
    (raw_base / "exclusive-marker.txt").write_text(
        f"parent-v2 issue={issue} pid={os.getpid()} utc={guard.utc_now()}\n")
    (raw_base / "plan-path.txt").write_text(str(plan_path) + "\n")
    (raw_base / "plan-sha256.txt").write_text(guard.sha256_file(plan_path) + "\n")
    (raw_base / "parent-argv.json").write_text(json.dumps(sys.argv, indent=2) + "\n")
    (raw_base / "parent-pid.txt").write_text(str(os.getpid()) + "\n")

    cwd = pathlib.Path(plan["cwd"])
    if cwd.resolve() != repo_root.resolve():
        print(f"plan cwd must equal candidate {repo_root} STOP", file=sys.stderr)
        sys.exit(2)
    argv: list[str] = plan["argv"]
    # Mechanical argv sanity: first element python3, contains verifier path and issue.
    if not (argv[0] == "python3" and str(verifier) in argv and issue in argv):
        print("plan argv shape invalid STOP", file=sys.stderr)
        sys.exit(2)
    child_env = scrub_for_child(repo_root)
    # Verify plan env matches actual scrubbed bindings for bound keys.
    for k in ["PYTHONDONTWRITEBYTECODE", "PYTHONPATH", "GIT_NO_LAZY_FETCH",
              "GIT_OPTIONAL_LOCKS", "GIT_CONFIG_NOSYSTEM", "GIT_CONFIG_GLOBAL"]:
        if plan["env"].get(k) != child_env.get(k):
            print(f"plan env {k} != scrubbed STOP", file=sys.stderr)
            sys.exit(2)
    timeout_sec = int(plan["timeout_sec"])
    if timeout_sec != 1200:
        print("timeout must be 1200 STOP", file=sys.stderr)
        sys.exit(2)
    # Actual project child via shared supervisor (new session, TERM5/KILL, reap).
    r = guard.run_supervised(argv, cwd, child_env, timeout_sec, raw_base, "child", 5)
    (raw_base / "child-classification.json").write_text(json.dumps(
        {"exit": r["exit"], "timeout": r["timeout"], "killed": r["killed"],
         "pid": r["pid"], "pgid": r["pgid"], "wall_sec": r["wall"]}, indent=2) + "\n")
    # Post-observation retained even on failure, without promoting failure to success.
    try:
        import subprocess as sp
        cand_git = repo_root / ".git"
        post_env = dict(child_env)
        def ro(args: list[str], name: str, deadline: int = 60) -> None:
            rr = guard.run_supervised(args, cwd, post_env, deadline, raw_base, name, 5)
            if rr["timeout"] or rr["exit"] != 0:
                (raw_base / f"{name}-post-NONZERO.txt").write_text(str(rr["exit"]) + "\n")
        ro(["git", f"--git-dir={cand_git}", f"--work-tree={repo_root}",
            "--literal-pathspecs", "rev-parse", "--verify", "HEAD"], "post-HEAD")
        ro(["git", f"--git-dir={cand_git}", f"--work-tree={repo_root}",
            "--literal-pathspecs", "status", "--porcelain", "--no-renames"], "post-status")
    except Exception as exc:
        (raw_base / "post-observation-exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
    if r["timeout"] or r["exit"] != 0:
        print(f"child failed timeout={r['timeout']} exit={r['exit']} STOP (post-observed, not promoted)",
              file=sys.stderr)
        sys.exit(10 if r["timeout"] else r["exit"] if isinstance(r["exit"], int) and r["exit"] != 0 else 10)
    print(json.dumps({"issue": issue, "child_exit": r["exit"], "pid": r["pid"], "pgid": r["pgid"]}))
    (raw_base / "UTC-end.txt").write_text(guard.utc_now() + "\n")


if __name__ == "__main__":
    main()
