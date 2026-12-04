#!/usr/bin/env python3
"""Parent launcher v3: actual runnable supervisor (no commented launcher).
Parent raw root vs exclusively created child/ subdir. Binds input-manifest hashes
before child, launches one owned project group (new_session True top-level only).
Nested Git stays in group (new_session False). Postcheck fail-closed, never promotes.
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
    e["GIT_NO_LAZY_FETCH"] = "1"
    e["GIT_OPTIONAL_LOCKS"] = "0"
    e["GIT_CONFIG_NOSYSTEM"] = "1"
    e["GIT_CONFIG_GLOBAL"] = "/dev/null"
    e["LC_ALL"] = "C"
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    e["PYTHONPATH"] = str(repo_root)
    return e


def _req(d: dict, keys: list[str], label: str) -> None:
    for k in keys:
        if k not in d:
            print(f"plan {label} missing {k} STOP", file=sys.stderr)
            sys.exit(2)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve()
    plan = json.loads(plan_path.read_text())
    _req(plan, ["issue_id", "cwd", "argv", "env", "verifier", "guard", "parent",
                "verifier_sha256", "guard_sha256", "parent_sha256",
                "raw_root", "repo_root", "bare_path", "indep_machine",
                "indep_sha256", "indep_bytes", "source_manifest",
                "source_manifest_sha256", "source_manifest_bytes",
                "timeout_sec"], "plan")
    issue = plan["issue_id"]
    repo_root = pathlib.Path(plan["repo_root"])
    bare_path = pathlib.Path(plan["bare_path"])
    verifier = pathlib.Path(plan["verifier"])
    guard_p = pathlib.Path(plan["guard"])
    if not repo_root.is_absolute() or not bare_path.is_absolute():
        print("repo/bare must be absolute STOP", file=sys.stderr)
        sys.exit(2)
    if guard.sha256_file(verifier) != plan["verifier_sha256"]:
        print("verifier hash != plan STOP", file=sys.stderr)
        sys.exit(2)
    if guard.sha256_file(guard_p) != plan["guard_sha256"]:
        print("guard hash != plan STOP", file=sys.stderr)
        sys.exit(2)
    if guard.sha256_file(pathlib.Path(__file__).resolve()) != plan["parent_sha256"]:
        print("parent hash != plan STOP", file=sys.stderr)
        sys.exit(2)
    indep_p = pathlib.Path(plan["indep_machine"])
    srcm_p = pathlib.Path(plan["source_manifest"])
    if guard.sha256_file(indep_p) != plan["indep_sha256"]:
        print("indep manifest hash != plan STOP", file=sys.stderr)
        sys.exit(2)
    if indep_p.stat().st_size != plan["indep_bytes"]:
        print("indep bytes != plan STOP", file=sys.stderr)
        sys.exit(2)
    if guard.sha256_file(srcm_p) != plan["source_manifest_sha256"]:
        print("source manifest hash != plan STOP", file=sys.stderr)
        sys.exit(2)
    if srcm_p.stat().st_size != plan["source_manifest_bytes"]:
        print("source manifest bytes != plan STOP", file=sys.stderr)
        sys.exit(2)
    raw_root = pathlib.Path(plan["raw_root"])
    if raw_root.exists():
        print(f"RAW root exists STOP {raw_root}", file=sys.stderr)
        sys.exit(2)
    raw_root.mkdir(parents=True, exist_ok=False)
    (raw_root / "exclusive-marker.txt").write_text(
        f"parent-v3 issue={issue} pid={os.getpid()} utc={guard.utc_now()}\n")
    (raw_root / "plan-path.txt").write_text(str(plan_path) + "\n")
    (raw_root / "plan-sha256.txt").write_text(guard.sha256_file(plan_path) + "\n")
    (raw_root / "parent-argv.json").write_text(json.dumps(sys.argv, indent=2) + "\n")
    child_dir = raw_root / "child"
    if child_dir.exists():
        print(f"child dir preexists STOP {child_dir}", file=sys.stderr)
        sys.exit(2)
    cwd = pathlib.Path(plan["cwd"])
    if cwd.resolve() != repo_root.resolve():
        print("plan cwd must equal candidate STOP", file=sys.stderr)
        sys.exit(2)
    argv: list[str] = plan["argv"]
    if not (argv[0] == "python3" and str(verifier) in argv and issue in argv):
        print("plan argv shape invalid STOP", file=sys.stderr)
        sys.exit(2)
    if "--raw-dir" not in argv or str(child_dir) not in argv:
        print("plan argv must target child/ subdir STOP", file=sys.stderr)
        sys.exit(2)
    child_env = scrub_for_child(repo_root)
    for k in ["PYTHONDONTWRITEBYTECODE", "PYTHONPATH", "GIT_NO_LAZY_FETCH",
              "GIT_OPTIONAL_LOCKS", "GIT_CONFIG_NOSYSTEM", "GIT_CONFIG_GLOBAL"]:
        if plan["env"].get(k) != child_env.get(k):
            print(f"plan env {k} != scrubbed STOP", file=sys.stderr)
            sys.exit(2)
    if int(plan["timeout_sec"]) != 1200:
        print("timeout must be 1200 STOP", file=sys.stderr)
        sys.exit(2)
    r = guard.run_supervised(argv, cwd, child_env, 1200, raw_root, "000-top-child", 5, new_session=True)
    (raw_root / "child-classification.json").write_text(json.dumps(
        {"exit": r["exit"], "timeout": r["timeout"], "killed": r["killed"],
         "pid": r["pid"], "pgid": r["pgid"], "wall_sec": r["wall"]}, indent=2) + "\n")
    post_ok = True
    post_err = ""
    try:
        indep = json.loads(indep_p.read_text())
        new4 = indep["new4"]["four_paths"]
        incl_rel = [x for x in new4 if "inclusion-inventory" in x][0]
        gitonly_rel = [x for x in new4 if "git-only-retained" in x][0]
        incl = json.loads((repo_root / incl_rel).read_text())
        gitonly = json.loads((repo_root / gitonly_rel).read_text())
        srcm = json.loads(srcm_p.read_text())
        cfgd = json.loads((repo_root / "config/survey-production-v2.json").read_text())
        guard.observe_full(repo_root, bare_path, indep, incl, gitonly, srcm, cfgd,
                           child_env, raw_root, "post")
    except Exception as exc:
        post_ok = False
        post_err = f"{type(exc).__name__}: {exc}"
        try:
            (raw_root / "post-observation-failure.txt").write_text(post_err + "\n")
        except Exception:
            pass
    if r["timeout"] or r["exit"] != 0:
        print(f"child failed timeout={r['timeout']} exit={r['exit']} post_ok={post_ok} STOP (not promoted)",
              file=sys.stderr)
        sys.exit(10 if r["timeout"] else r["exit"] if isinstance(r["exit"], int) and r["exit"] != 0 else 10)
    if not post_ok:
        print(f"postcheck failed after child0 (fail-closed) {post_err} STOP", file=sys.stderr)
        sys.exit(8)
    print(json.dumps({"issue": issue, "child_exit": r["exit"], "pid": r["pid"], "pgid": r["pgid"], "post_ok": True}))
    (raw_root / "UTC-end.txt").write_text(guard.utc_now() + "\n")


if __name__ == "__main__":
    main()
