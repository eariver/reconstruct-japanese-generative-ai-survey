#!/usr/bin/env python3
"""W34 DATA-ONLY preflight v1 final (no project imports, no mutator).
Baseline: snapshot2454 + memo + SP approved carry immutable; W34 pending;
4 W34 outputs absent. Separate DATA raw; never real W34 marker.
Guard SHA verified before import.
"""
from __future__ import annotations
import argparse, hashlib, json, os, pathlib, stat, sys

def _plan_arg():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--raw-dir", required=False, default="")
    a, _ = ap.parse_known_args()
    return pathlib.Path(a.plan).resolve()

_pp = _plan_arg()
_pe = json.loads(_pp.read_text())
_gp = pathlib.Path(_pe["guard_path"])
_gh = hashlib.sha256()
with open(_gp, "rb") as _f:
    for _c in iter(lambda: _f.read(1048576), b""):
        _gh.update(_c)
if _gh.hexdigest() != _pe["guard_sha256"] or (_pe.get("guard_bytes") is not None and _gp.stat().st_size != _pe["guard_bytes"]):
    print(f"guard SHA/bytes != plan STOP {_gp}", file=sys.stderr)
    sys.exit(2)
sys.path.insert(0, str(_gp.parent))
import content_guard as guard

ISSUE = "2026-W34"

def die(raw, msg, code=1):
    try: (raw / "failure.txt").write_text(msg + "\n")
    except Exception: pass
    print(f"FAIL: {msg}", file=sys.stderr); sys.exit(code)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--raw-dir", required=True)
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve()
    raw = pathlib.Path(a.raw_dir)
    if raw.exists():
        print(f"RAW exists STOP {raw}", file=sys.stderr); sys.exit(2)
    raw.mkdir(parents=True, exist_ok=False)
    (raw / "exclusive-marker.txt").write_text(f"data-preflight-W34-v1 pid={os.getpid()} utc={guard.utc_now()}\n")
    try:
        _run(plan_path, raw)
    except SystemExit:
        raise
    except Exception as exc:
        try: (raw / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
        except Exception: pass
        print(f"FAIL {type(exc).__name__}: {exc}", file=sys.stderr); sys.exit(1)

def _run(plan_path, raw):
    plan = json.loads(plan_path.read_text())
    for k in ["repo_root","bare_path","guard_path","guard_sha256","indep_machine","indep_sha256",
              "source_manifest","source_manifest_sha256","gitonly_rel","gitonly_sha256",
              "memo_rel","memo_sha256","module_rel","module_sha256","snapshot",
              "state_rel","state_sha256","sp_state_rel","sp_state_sha256","sp_carry",
              "indep_sp_machine","indep_sp_sha256","approval_rel","snapshot_rel",
              "record_rel","index_rel","expected_artifacts","reviewed_commit_sha",
              "real_raw_root","timeout_sec","issue_id"]:
        if k not in plan:
            print(f"plan missing {k} STOP", file=sys.stderr); sys.exit(2)
    if plan.get("issue_id", ISSUE) != ISSUE:
        print("plan issue must be W34 STOP", file=sys.stderr); sys.exit(2)
    if plan["timeout_sec"] != 1200:
        print("timeout != 1200 STOP", file=sys.stderr); sys.exit(2)
    repo_root = pathlib.Path(plan["repo_root"])
    bare_path = pathlib.Path(plan["bare_path"])
    real_raw = pathlib.Path(plan["real_raw_root"])
    if not real_raw.is_absolute():
        real_raw = (pathlib.Path.cwd() / real_raw).resolve()
    if raw.resolve() == real_raw.resolve():
        print("preflight must not consume real marker STOP", file=sys.stderr); sys.exit(2)
    if real_raw.exists():
        print(f"real raw exists STOP {real_raw}", file=sys.stderr); sys.exit(2)
    for key, shk in [("indep_machine","indep_sha256"),("source_manifest","source_manifest_sha256"),
                     ("indep_sp_machine","indep_sp_sha256")]:
        p = pathlib.Path(plan[key])
        if guard.sha256_file(p) != plan[shk]:
            die(raw, f"pin hash != plan {key}", 2)
    if guard.sha256_file(repo_root / plan["memo_rel"]) != plan["memo_sha256"]:
        die(raw, "memo hash != plan", 2)
    if guard.sha256_file(repo_root / plan["gitonly_rel"]) != plan["gitonly_sha256"]:
        die(raw, "gitonly hash != plan", 2)
    if guard.sha256_file(repo_root / plan["module_rel"]) != plan["module_sha256"]:
        die(raw, "module hash != plan", 2)
    env = dict(os.environ)
    for k in list(env.keys()):
        if k.startswith("GIT_"):
            del env[k]
    env.update({"GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1",
                "GIT_CONFIG_GLOBAL":"/dev/null","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1"})
    indep = json.loads(pathlib.Path(plan["indep_machine"]).read_text())
    exp_head = plan["snapshot"]["head"]
    if indep["boundaries"]["cand_HEAD"] != exp_head or exp_head != plan["reviewed_commit_sha"]:
        die(raw, "head pin mismatch", 6)
    if indep["commit"]["tree"] != plan["snapshot"]["tree"] or indep["commit"]["parent"] != plan["snapshot"]["parent"]:
        die(raw, "tree/parent != indep", 6)
    if indep["counts"]["tree_total"] != plan["snapshot"]["tree_total"] or indep["batchcheck"]["distinct"] != plan["snapshot"]["distinct"]:
        die(raw, "total/distinct != indep", 6)
    cand_git = repo_root / ".git"
    head = guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw, "001-HEAD").decode().strip()
    if head != exp_head:
        die(raw, "HEAD != 2454", 6)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw, "002-cand").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw, "003-bare").decode()
    for br in ["refs/heads/weekly/2026-W34-v2-work","refs/heads/special/efficient-llm-2026-work"]:
        if f"{exp_head} {br}" not in cand_refs or f"{exp_head} {br}" not in bare_refs:
            die(raw, f"branch missing {br}", 6)
    for tr in ["refs/remotes/origin/weekly/2026-W34-v2-work","refs/remotes/origin/special/efficient-llm-2026-work"]:
        if tr not in cand_refs:
            die(raw, f"tracking absent {tr}", 6)
    if f"{plan['snapshot']['parent']} refs/heads/retained-source/deaa" not in bare_refs:
        die(raw, "bare retained-source/deaa mismatch", 6)
    cfg_txt = guard.git_run(["config","--local","--list"], repo_root, env, cand_git, repo_root, 60, raw, "004-config").decode()
    if f"remote.origin.url={bare_path}" not in cfg_txt:
        die(raw, "origin != sibling bare", 6)
    w34_bytes = (repo_root / plan["state_rel"]).read_bytes()
    if guard.sha256_bytes(w34_bytes) != plan["state_sha256"]:
        die(raw, "W34 State hash != plan", 7)
    w34 = json.loads(w34_bytes.decode("utf-8"))
    if w34.get("lifecycle_state") != "ARCHITECTURE_ESTABLISHED" or w34.get("human_gates",{}).get("architecture_review") != "pending":
        die(raw, "W34 not pending", 7)
    if w34.get("target_gate") != "ARCHITECTURE_REVIEW" or w34.get("terminal_reason") != "HUMAN_GATE_REACHED":
        die(raw, "W34 target/terminal", 7)
    sp_bytes = (repo_root / plan["sp_state_rel"]).read_bytes()
    if guard.sha256_bytes(sp_bytes) != plan["sp_state_sha256"]:
        die(raw, "SP State != carry pin", 7)
    sp = json.loads(sp_bytes.decode("utf-8"))
    if sp.get("human_gates",{}).get("architecture_review") != "approved" or sp.get("next_action") != "stage:drafting-synthesis":
        die(raw, "SP not approved carry", 7)
    for rel, shk in plan["sp_carry"].items():
        ap = repo_root / rel
        if not ap.is_file() or ap.is_symlink() or guard.sha256_file(ap) != shk:
            die(raw, f"SP carry != pin {rel}", 7)
    for rel in [plan["approval_rel"], plan["snapshot_rel"], plan["record_rel"], plan["index_rel"]]:
        if os.path.lexists(repo_root / rel):
            die(raw, f"W34 output present {rel}", 7)
    for row in plan["expected_artifacts"]:
        ap = repo_root / row["path"]
        if not ap.is_file() or ap.is_symlink():
            die(raw, f"W34 artifact missing {row['path']}", 7)
    # full source/tree/gitonly/memo configuration check (no full walk byte rehash here; parent pre does full 12307)
    cand_ls = guard.git_run(["ls-tree","-r","-z",exp_head], repo_root, env, cand_git, repo_root, 120, raw, "005-lstree-cand")
    bare_ls = guard.git_run(["ls-tree","-r","-z",exp_head], repo_root, env, bare_path, None, 120, raw, "006-lstree-bare")
    if cand_ls != bare_ls:
        die(raw, "ls-tree cand!=bare", 6)
    if len([e for e in cand_ls.split(b"\0") if e]) != plan["snapshot"]["tree_total"]:
        die(raw, "tree_total mismatch", 6)
    (raw / "summary.json").write_text(json.dumps({"issue":ISSUE,"head":head,"w34_pending":True,"sp_carry_ok":True,"w34_outputs_absent":True}, indent=2)+"\n")
    (raw / "UTC-end.txt").write_text(guard.utc_now()+"\n")
    print(json.dumps({"issue":ISSUE,"head":head,"preflight":"OK"}))

if __name__ == "__main__":
    main()
