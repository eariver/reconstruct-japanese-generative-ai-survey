#!/usr/bin/env python3
"""W34 drafting DATA-only preflight (no project imports/APIs).
Isolated readonly Git only, lazy-fetch disabled, optional locks 0.
Separate marker/raw; real project marker must stay absent.
Any unexpected failure STOPs with raw preserved, no retry/delete.
"""
from __future__ import annotations
import argparse, hashlib, json, os, pathlib, stat, sys

def _plan_arg():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--plan", required=True)
    a, _ = ap.parse_known_args()
    return pathlib.Path(a.plan).resolve()

_pp = _plan_arg()
_pe = json.loads(_pp.read_text())
_gp = pathlib.Path(_pe["guard_path"])
_gh = hashlib.sha256()
with open(_gp, "rb") as _f:
    for _c in iter(lambda: _f.read(1048576), b""):
        _gh.update(_c)
if _gh.hexdigest() != _pe["guard_sha256"] or _gp.stat().st_size != _pe["guard_bytes"]:
    print(f"guard SHA/bytes != plan STOP {_gp}", file=sys.stderr)
    sys.exit(2)
sys.path.insert(0, str(_gp.parent))
import content_guard as guard

def fail(raw, msg, code=1):
    try: (raw / "failure.txt").write_text(msg+"\n")
    except Exception: pass
    print(f"FAIL: {msg}", file=sys.stderr); sys.exit(code)

def scrub(repo_root):
    e = dict(os.environ)
    for k in list(e.keys()):
        if k.startswith("GIT_") or k in ("PYTHONPATH","PYTHONHOME","PYTHONSTARTUP","PYTHONSAFEPATH","__PYVENV_LAUNCHER__"):
            del e[k]
    e.update({"GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1",
              "GIT_CONFIG_GLOBAL":"/dev/null","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1",
              "PYTHONPATH":str(repo_root)})
    return e

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--raw", required=True)
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve()
    plan = json.loads(plan_path.read_text())
    raw_dir = pathlib.Path(a.raw)
    if not raw_dir.is_absolute():
        raw_dir = (pathlib.Path.cwd() / raw_dir).resolve()
    # real project marker must stay absent
    real_raw = pathlib.Path(plan["real_raw_root"])
    if not real_raw.is_absolute():
        real_raw = (pathlib.Path.cwd() / real_raw).resolve()
    if real_raw.exists() or os.path.lexists(real_raw):
        print(f"real raw exists {real_raw} STOP (normal project marker must be absent)", file=sys.stderr); sys.exit(2)
    if raw_dir.exists():
        print(f"DATA raw exists STOP {raw_dir}", file=sys.stderr); sys.exit(2)
    raw_dir.mkdir(parents=True, exist_ok=False)
    (raw_dir / "exclusive-marker.txt").write_text(f"data-preflight-W34-draft pid={os.getpid()} utc={guard.utc_now()}\n")
    (raw_dir / "plan-sha256.txt").write_text(guard.sha256_file(plan_path)+"\n")
    repo_root = pathlib.Path(plan["repo_root"])
    bare_path = pathlib.Path(plan["bare_path"])
    env = scrub(repo_root)
    cand_git = repo_root / ".git"
    try:
        _run(plan, repo_root, bare_path, env, cand_git, raw_dir)
    except SystemExit:
        raise
    except Exception as exc:
        try: (raw_dir / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
        except Exception: pass
        print(f"FAIL exception {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)

def _run(plan, repo_root, bare_path, env, cand_git, raw_dir):
    if not cand_git.is_dir() or cand_git.is_symlink():
        fail(raw_dir, ".git not independent dir", 2)
    if (cand_git / "commondir").exists() or (cand_git / "objects/info/alternates").exists():
        fail(raw_dir, ".git has commondir/alternates", 2)
    if not bare_path.is_dir() or bare_path.is_symlink():
        fail(raw_dir, "bare not independent dir", 2)
    exp_head = plan["snapshot"]["head"]
    exp_tree = plan["snapshot"]["tree"]
    exp_parent = plan["snapshot"]["parent"]
    head = guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw_dir, "dpre-001-HEAD").decode().strip()
    if head != exp_head:
        fail(raw_dir, f"HEAD {head} !=004269", 6)
    tree = guard.git_run(["rev-parse","--verify","HEAD^{tree}"], repo_root, env, cand_git, repo_root, 60, raw_dir, "dpre-002-tree").decode().strip()
    if tree != exp_tree:
        fail(raw_dir, "tree !=0b45d1fd", 6)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw_dir, "dpre-003-cand").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw_dir, "dpre-004-bare").decode()
    (raw_dir / "dpre-cand-showref.txt").write_text(cand_refs)
    (raw_dir / "dpre-bare-showref.txt").write_text(bare_refs)
    for br in ["refs/heads/weekly/2026-W34-v2-work","refs/heads/special/efficient-llm-2026-work"]:
        if f"{exp_head} {br}" not in cand_refs or f"{exp_head} {br}" not in bare_refs:
            fail(raw_dir, f"branch missing {br}", 6)
    cfg_txt = guard.git_run(["config","--local","--list"], repo_root, env, cand_git, repo_root, 60, raw_dir, "dpre-005-config").decode()
    if f"remote.origin.url={bare_path}" not in cfg_txt:
        fail(raw_dir, "origin not sibling bare", 6)
    # States approved
    if guard.sha256_file(repo_root / plan["state_rel"]) != plan["state_sha256"]:
        fail(raw_dir, "W34 State != pin", 7)
    if guard.sha256_file(repo_root / plan["sp_state"]["rel"]) != plan["sp_state"]["sha256"]:
        fail(raw_dir, "SP State != pin", 7)
    # old Gates
    for rel, meta in plan["old_gate_w34"].items():
        if guard.sha256_file(repo_root / rel) != meta["sha256"]:
            fail(raw_dir, f"W34 Gate != pin {rel}", 7)
    # input copy byte-exact
    im = plan["input_mapping"]
    if guard.sha256_file(repo_root / im["input_rel"]) != im["runtime_sha256"]:
        fail(raw_dir, "runtime input != pin", 7)
    # 13 absent
    for rel in plan["allowed_new_outputs"]:
        if os.path.lexists(repo_root / rel):
            fail(raw_dir, f"output present {rel} (must be absent)", 7)
    # source manifest shape (776) - no re-hash of all 776 here, parent will do full walk; preflight checks manifest file itself
    if guard.sha256_file(pathlib.Path(plan["source_manifest"])) != plan["source_manifest_sha256"]:
        fail(raw_dir, "source manifest != pin", 6)
    # wrapper/interactive source-only shape (read, no import)
    for rel in ["scripts/run_drafting_synthesis_v2_agent.py","scripts/run_drafting_synthesis_v2_interactive.py"]:
        ap = repo_root / rel
        if not ap.is_file():
            fail(raw_dir, f"entry missing {rel}", 6)
    # package IDs from architecture (read, no import)
    arch = json.loads((repo_root / "sources/2026-W34/architecture-v2.json").read_text())
    pids = sorted([r["package_id"] for r in arch.get("packages",[])])
    if pids != sorted(plan["expected_package_ids"]):
        fail(raw_dir, f"arch packages !=5 expected {pids}", 6)
    # physical count 12312, gitonly 45 absent (light walk, no per-file Git processes)
    import pathlib as _pl
    count = 0
    for dirpath, dirnames, filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames:
            dirnames.remove(".git")
        count += len(filenames)
    if count != plan["pre_expected_physical"]:
        fail(raw_dir, f"physical {count} !=12312", 6)
    (raw_dir / "summary.json").write_text(json.dumps({"issue":"2026-W34","head":head,"physical":count,"input_ok":True,"outputs_absent":True,"states_approved":True,"real_raw_absent":True}, indent=2)+"\n")
    print(json.dumps({"DATA_PREFLIGHT_PASS":True,"physical":count,"head":head}))

if __name__ == "__main__":
    main()
