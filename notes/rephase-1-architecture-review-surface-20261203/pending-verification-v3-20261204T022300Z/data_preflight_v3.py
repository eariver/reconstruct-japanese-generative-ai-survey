#!/usr/bin/env python3
"""DATA-ONLY preflight v3 (no project imports/APIs). Checks plan/directory admission
+ complete guard observation against actual snapshot. Uses separate data-preflight-*
raw, never consumes real child marker. Any failure STOPs, no retry.
"""
from __future__ import annotations
import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import content_guard as guard


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--raw-dir", required=True)
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve()
    raw = pathlib.Path(a.raw_dir)
    if raw.exists():
        print(f"RAW exists STOP {raw}", file=sys.stderr)
        sys.exit(2)
    raw.mkdir(parents=True, exist_ok=False)
    (raw / "exclusive-marker.txt").write_text(f"data-preflight pid={__import__('os').getpid()} utc={guard.utc_now()}\n")
    try:
        _run(plan_path, raw)
    except SystemExit:
        raise
    except Exception as exc:
        try:
            (raw / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
        except Exception:
            pass
        print(f"FAIL {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)


def _run(plan_path: pathlib.Path, raw: pathlib.Path) -> None:
    plan = json.loads(plan_path.read_text())
    for k in ["issue_id", "cwd", "argv", "env", "verifier", "guard", "parent",
              "raw_root", "repo_root", "bare_path", "indep_machine",
              "indep_sha256", "indep_bytes", "source_manifest",
              "source_manifest_sha256", "source_manifest_bytes", "timeout_sec"]:
        if k not in plan:
            print(f"plan missing {k} STOP", file=sys.stderr)
            sys.exit(2)
    (raw / "plan-path.txt").write_text(str(plan_path) + "\n")
    (raw / "plan-sha256.txt").write_text(guard.sha256_file(plan_path) + "\n")
    for key in ["verifier", "guard", "parent", "indep_machine", "source_manifest"]:
        p = pathlib.Path(plan[key])
        if not p.is_file() or p.is_symlink():
            print(f"plan path missing/alias {key} {p} STOP", file=sys.stderr)
            sys.exit(2)
    if guard.sha256_file(plan["verifier"]) != plan["verifier_sha256"]:
        print("verifier hash != plan STOP", file=sys.stderr)
        sys.exit(2)
    if guard.sha256_file(plan["guard"]) != plan["guard_sha256"]:
        print("guard hash != plan STOP", file=sys.stderr)
        sys.exit(2)
    if guard.sha256_file(plan["parent"]) != plan["parent_sha256"]:
        print("parent hash != plan STOP", file=sys.stderr)
        sys.exit(2)
    indep_p = pathlib.Path(plan["indep_machine"])
    srcm_p = pathlib.Path(plan["source_manifest"])
    if guard.sha256_file(indep_p) != plan["indep_sha256"] or indep_p.stat().st_size != plan["indep_bytes"]:
        print("indep hash/bytes != plan STOP", file=sys.stderr)
        sys.exit(2)
    if guard.sha256_file(srcm_p) != plan["source_manifest_sha256"] or srcm_p.stat().st_size != plan["source_manifest_bytes"]:
        print("src manifest hash/bytes != plan STOP", file=sys.stderr)
        sys.exit(2)
    repo_root = pathlib.Path(plan["repo_root"])
    bare_path = pathlib.Path(plan["bare_path"])
    raw_root = pathlib.Path(plan["raw_root"])
    if raw_root.exists():
        print(f"real raw_root already exists {raw_root} (preflight must not consume it) STOP", file=sys.stderr)
        sys.exit(2)
    if (repo_root / ".git").is_dir() is False:
        print("candidate .git missing STOP", file=sys.stderr)
        sys.exit(2)
    indep = json.loads(indep_p.read_text())
    new4 = indep["new4"]["four_paths"]
    incl_rel = [x for x in new4 if "inclusion-inventory" in x][0]
    gitonly_rel = [x for x in new4 if "git-only-retained" in x][0]
    incl = json.loads((repo_root / incl_rel).read_text())
    gitonly = json.loads((repo_root / gitonly_rel).read_text())
    srcm = json.loads(srcm_p.read_text())
    cfgd = json.loads((repo_root / "config/survey-production-v2.json").read_text())
    import os
    env = dict(os.environ)
    for k in list(env.keys()):
        if k.startswith("GIT_"):
            del env[k]
    env["GIT_NO_LAZY_FETCH"] = "1"
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    env["LC_ALL"] = "C"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    obs = guard.observe_full(repo_root, bare_path, indep, incl, gitonly, srcm, cfgd, env, raw, "data")
    (raw / "summary.json").write_text(json.dumps(
        {"issue": plan["issue_id"], "head": obs["head"], "total": obs["total"]}, indent=2) + "\n")
    (raw / "UTC-end.txt").write_text(guard.utc_now() + "\n")
    print(json.dumps({"issue": plan["issue_id"], "head": obs["head"], "total": obs["total"]}))


if __name__ == "__main__":
    main()
