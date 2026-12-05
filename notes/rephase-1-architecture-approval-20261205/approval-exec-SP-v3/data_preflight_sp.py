#!/usr/bin/env python3
"""SP approval DATA-ONLY preflight v3 (no project imports/APIs).
Full snapshot/tree/source776/memo/exact45/output absences/pending/plan-code pins.
Separate raw dir; never consumes real marker. Any failure STOP, no retry.
"""
from __future__ import annotations
import argparse, hashlib, json, os, pathlib, stat, sys

def _load_plan_arg() -> pathlib.Path:
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--raw-dir", required=False, default="")
    a, _ = ap.parse_known_args()
    return pathlib.Path(a.plan).resolve()

_plan_path_early = _load_plan_arg()
_plan_early = json.loads(_plan_path_early.read_text())
_guard_path_early = pathlib.Path(_plan_early["guard_path"])
_exp_guard_sha = _plan_early["guard_sha256"]
_exp_guard_bytes = _plan_early.get("guard_bytes")
_h = hashlib.sha256()
with open(_guard_path_early, "rb") as _f:
    for _c in iter(lambda: _f.read(1048576), b""):
        _h.update(_c)
if _h.hexdigest() != _exp_guard_sha or (_exp_guard_bytes is not None and _guard_path_early.stat().st_size != _exp_guard_bytes):
    print(f"guard SHA/bytes != plan STOP {_guard_path_early}", file=sys.stderr)
    sys.exit(2)
sys.path.insert(0, str(_guard_path_early.parent))
import content_guard as guard

def die(raw: pathlib.Path, msg: str, code: int = 1):
    try: (raw / "failure.txt").write_text(msg + "\n")
    except Exception: pass
    print(f"FAIL: {msg}", file=sys.stderr); sys.exit(code)

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--raw-dir", required=True)
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve()
    raw = pathlib.Path(a.raw_dir)
    if raw.exists():
        print(f"RAW exists STOP {raw}", file=sys.stderr); sys.exit(2)
    raw.mkdir(parents=True, exist_ok=False)
    (raw / "exclusive-marker.txt").write_text(f"data-preflight-SP-v3 pid={os.getpid()} utc={guard.utc_now()}\n")
    try: _run(plan_path, raw)
    except SystemExit: raise
    except Exception as exc:
        try: (raw / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
        except Exception: pass
        print(f"FAIL {type(exc).__name__}: {exc}", file=sys.stderr); sys.exit(1)

def _run(plan_path: pathlib.Path, raw: pathlib.Path) -> None:
    plan = json.loads(plan_path.read_text())
    for k in ["repo_root","bare_path","guard_path","guard_sha256","guard_bytes",
              "indep_machine","indep_sha256","indep_bytes",
              "source_manifest","source_manifest_sha256","source_manifest_bytes",
              "gitonly_rel","gitonly_sha256","gitonly_bytes",
              "memo_rel","memo_sha256","memo_bytes","module_rel","module_sha256","module_bytes",
              "snapshot","state_rel","w34_state_rel","approval_rel","snapshot_rel","record_rel","index_rel",
              "expected_artifacts","reviewed_commit_sha","real_raw_root","timeout_sec"]:
        if k not in plan:
            print(f"plan missing {k} STOP", file=sys.stderr); sys.exit(2)
    if plan.get("issue_id", "SP-efficient-llm-2026") != "SP-efficient-llm-2026":
        print("plan issue must be SP STOP", file=sys.stderr); sys.exit(2)
    if plan["timeout_sec"] != 1200 or plan["snapshot"].get("remaining45") != 45:
        print("plan timeout/remaining45 != 1200/45 STOP", file=sys.stderr); sys.exit(2)
    repo_root = pathlib.Path(plan["repo_root"])
    bare_path = pathlib.Path(plan["bare_path"])
    if not repo_root.is_absolute() or not bare_path.is_absolute():
        print("repo/bare must be absolute STOP", file=sys.stderr); sys.exit(2)
    real_raw = pathlib.Path(plan["real_raw_root"])
    if not real_raw.is_absolute():
        real_raw = (pathlib.Path.cwd() / real_raw).resolve()
    if raw.resolve() == real_raw.resolve():
        print("preflight must not consume real marker STOP", file=sys.stderr); sys.exit(2)
    if real_raw.exists():
        print(f"real raw_root already exists STOP {real_raw}", file=sys.stderr); sys.exit(2)
    for key, shk, byk in [("indep_machine","indep_sha256","indep_bytes"),
                          ("source_manifest","source_manifest_sha256","source_manifest_bytes")]:
        p = pathlib.Path(plan[key])
        if not p.is_file() or p.is_symlink(): die(raw, f"pin path missing/alias {key}", 2)
        if guard.sha256_file(p) != plan[shk] or p.stat().st_size != plan[byk]:
            die(raw, f"pin hash/bytes mismatch {key}", 2)
    mod_abs = repo_root / plan["module_rel"]
    if not mod_abs.is_file() or mod_abs.is_symlink(): die(raw, "module missing/alias", 2)
    if guard.sha256_file(mod_abs) != plan["module_sha256"] or mod_abs.stat().st_size != plan["module_bytes"]:
        die(raw, "module hash/bytes != plan", 2)
    memo_abs = repo_root / plan["memo_rel"]
    if not memo_abs.is_file() or memo_abs.is_symlink(): die(raw, "memo missing/alias", 2)
    if guard.sha256_file(memo_abs) != plan["memo_sha256"] or memo_abs.stat().st_size != plan["memo_bytes"]:
        die(raw, "memo hash/bytes != plan", 2)
    gitonly_abs = repo_root / plan["gitonly_rel"]
    if guard.sha256_file(gitonly_abs) != plan["gitonly_sha256"] or gitonly_abs.stat().st_size != plan["gitonly_bytes"]:
        die(raw, "gitonly hash/bytes != plan", 2)
    env = dict(os.environ)
    for k in list(env.keys()):
        if k.startswith("GIT_"): del env[k]
    env.update({"GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1",
                "GIT_CONFIG_GLOBAL":"/dev/null","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1"})
    indep = json.loads(pathlib.Path(plan["indep_machine"]).read_text())
    if indep["boundaries"]["cand_HEAD"] != plan["snapshot"]["head"]: die(raw, "plan head != indep", 6)
    if indep["commit"]["tree"] != plan["snapshot"]["tree"]: die(raw, "plan tree != indep", 6)
    if indep["commit"]["parent"] != plan["snapshot"]["parent"]: die(raw, "plan parent != indep", 6)
    if indep["counts"]["tree_total"] != plan["snapshot"]["tree_total"]: die(raw, "plan total != indep", 6)
    if indep["batchcheck"]["distinct"] != plan["snapshot"]["distinct"]: die(raw, "plan distinct != indep", 6)
    if indep["remaining45"]["total"] != plan["snapshot"]["remaining45"]: die(raw, "plan remaining45 != indep", 6)
    exp_head = plan["snapshot"]["head"]
    if exp_head != plan["reviewed_commit_sha"]: die(raw, "reviewed SHA != plan head", 6)
    cand_git = repo_root / ".git"
    if not cand_git.is_dir() or cand_git.is_symlink(): die(raw, ".git not independent dir", 2)
    if (cand_git / "commondir").exists() or (cand_git / "objects/info/alternates").exists():
        die(raw, ".git has commondir/alternates", 2)
    if not bare_path.is_dir() or bare_path.is_symlink(): die(raw, "bare not independent dir", 2)
    if (bare_path / "objects/info/alternates").exists(): die(raw, "bare has alternates", 2)
    head = guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw, "001-HEAD").decode().strip()
    if head != exp_head: die(raw, f"HEAD {head} != expected", 6)
    tree = guard.git_run(["rev-parse","--verify","HEAD^{tree}"], repo_root, env, cand_git, repo_root, 60, raw, "002-tree").decode().strip()
    if tree != plan["snapshot"]["tree"]: die(raw, "tree mismatch", 6)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw, "003-cand-showref").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw, "004-bare-showref").decode()
    for br in ["refs/heads/weekly/2026-W34-v2-work","refs/heads/special/efficient-llm-2026-work"]:
        if f"{exp_head} {br}" not in cand_refs: die(raw, f"candidate missing {br}", 6)
        if f"{exp_head} {br}" not in bare_refs: die(raw, f"bare missing {br}", 6)
    for tr in ["refs/remotes/origin/weekly/2026-W34-v2-work","refs/remotes/origin/special/efficient-llm-2026-work"]:
        if tr not in cand_refs: die(raw, f"tracking absent {tr}", 6)
        rp = guard.git_run(["rev-parse","--verify",tr], repo_root, env, cand_git, repo_root, 60, raw, "005-track").decode().strip()
        if rp != exp_head: die(raw, f"tracking {tr} != snapshot", 6)
    if f"{plan['snapshot']['parent']} refs/heads/retained-source/deaa" not in bare_refs:
        die(raw, "bare retained-source/deaa mismatch", 6)
    cfg_txt = guard.git_run(["config","--local","--list"], repo_root, env, cand_git, repo_root, 60, raw, "006-config").decode()
    if f"remote.origin.url={bare_path}" not in cfg_txt: die(raw, "origin not absolute sibling bare", 6)
    cand_ls = guard.git_run(["ls-tree","-r","-z",exp_head], repo_root, env, cand_git, repo_root, 120, raw, "007-lstree-cand")
    bare_ls = guard.git_run(["ls-tree","-r","-z",exp_head], repo_root, env, bare_path, None, 120, raw, "008-lstree-bare")
    if cand_ls != bare_ls: die(raw, "ls-tree cand!=bare", 6)
    entries: dict[str,tuple[str,str]] = {}
    for e in cand_ls.split(b"\0"):
        if not e: continue
        meta, p = e.split(b"\t",1); mode, typ, oid = meta.decode("ascii").split()
        if typ != "blob" or mode not in ("100644","100755"): die(raw, "tree non-regular", 6)
        entries[p.decode("utf-8")] = (mode, oid)
    if len(entries) != plan["snapshot"]["tree_total"]: die(raw, "tree_total mismatch", 6)
    if len(set(o for _,o in entries.values())) != plan["snapshot"]["distinct"]: die(raw, "distinct mismatch", 6)
    srcm = json.loads(pathlib.Path(plan["source_manifest"]).read_text())
    if srcm.get("intended_files") != 776 or len(srcm.get("files",{})) != 776:
        die(raw, "source 776 shape invalid", 6)
    gitonly = json.loads((repo_root / plan["gitonly_rel"]).read_text())
    if gitonly.get("count") != 45 or len(gitonly.get("files",[])) != 45: die(raw, "gitonly 45 shape invalid", 6)
    gitonly_map = {}
    for r in gitonly["files"]:
        if set(r) < {"path","mode","oid"}: die(raw, "gitonly row shape", 6)
        gitonly_map[r["path"]] = (r["mode"], r["oid"])
    for pth, (md, oid) in gitonly_map.items():
        if pth not in entries or entries[pth] != (md, oid): die(raw, f"gitonly/tree mismatch {pth}", 6)
        if os.path.lexists(repo_root / pth): die(raw, f"gitonly present {pth}", 6)
    # full working walk pre
    found = 0
    for dirpath, dirnames, filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames: dirnames.remove(".git")
        for d in list(dirnames):
            full = pathlib.Path(dirpath)/d
            if full.is_symlink() or (os.path.lexists(full) and not full.is_dir()):
                die(raw, f"alias dir {full.relative_to(repo_root)}", 6)
        for fn in filenames:
            full = pathlib.Path(dirpath)/fn
            rel = full.relative_to(repo_root).as_posix()
            if full.is_symlink() or (os.path.lexists(full) and not full.is_file()):
                die(raw, f"alias file {rel}", 6)
            st = full.stat()
            if not stat.S_ISREG(st.st_mode): die(raw, f"non-regular {rel}", 6)
            data = full.read_bytes()
            if rel == plan["memo_rel"]:
                if guard.sha256_bytes(data) != plan["memo_sha256"]: die(raw, "memo bytes != plan", 6)
                found += 1; continue
            if rel not in entries: die(raw, f"extra file {rel}", 6)
            expmode, expoid = entries[rel]
            if guard.git_blob_oid(data) != expoid: die(raw, f"working != tree {rel}", 6)
            found += 1
    if found != plan["snapshot"]["tree_total"] - 45 + 1: die(raw, f"working count {found} != 12303", 6)
    absent = set(entries.keys()) - set([k for k in _list_working(repo_root) if k != plan["memo_rel"]])
    if absent != set(gitonly_map.keys()): die(raw, "absent set != exact45", 6)
    for rel in [plan["state_rel"], plan["w34_state_rel"], plan["memo_rel"]]:
        ap = repo_root / rel
        if not ap.is_file() or ap.is_symlink(): die(raw, f"required working missing {rel}", 6)
    for rel in [plan["approval_rel"], plan["snapshot_rel"], plan["record_rel"], plan["index_rel"]]:
        if os.path.lexists(repo_root / rel): die(raw, f"output present preflight {rel}", 7)
    for srel in [plan["state_rel"], plan["w34_state_rel"]]:
        st = json.loads((repo_root / srel).read_text())
        if st.get("lifecycle_state") != "ARCHITECTURE_ESTABLISHED": die(raw, f"lifecycle != ESTABLISHED {srel}", 7)
        if st.get("human_gates",{}).get("architecture_review") != "pending": die(raw, f"gate not pending {srel}", 7)
        if st.get("human_gate_provenance",{}).get("architecture_review") is not None: die(raw, f"provenance not null {srel}", 7)
    if len(plan["expected_artifacts"]) != 3: die(raw, "expected_artifacts != 3", 6)
    (raw / "summary.json").write_text(json.dumps({"issue":plan["issue_id"],"head":head,"tree":tree,"exact45":45,"memo_ok":True,"outputs_absent":True},indent=2)+"\n")
    (raw / "UTC-end.txt").write_text(guard.utc_now()+"\n")
    print(json.dumps({"issue":plan["issue_id"],"head":head,"preflight":"OK"}))

def _list_working(repo_root: pathlib.Path) -> list[str]:
    out = []
    for dirpath, dirnames, filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames: dirnames.remove(".git")
        for fn in filenames:
            out.append((pathlib.Path(dirpath)/fn).relative_to(repo_root).as_posix())
    return out

if __name__ == "__main__":
    main()
