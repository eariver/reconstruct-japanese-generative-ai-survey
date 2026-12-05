#!/usr/bin/env python3
"""SP approval packet-only parent observer v3 (no project imports).
Fixes independent CHANGES_REQUIRED 1-4 (+5 hardening):
 guard SHA before import; genuine by/ref/time (dashed UTC, normalized) + 3 artifact SHA;
 full pre/post byte/mode rehash incl W34 pending/source776/refs/config/HEAD;
 exact45 set vs inventory; plan-vs-indep cross-check + timeout/branches/tracking.
1200s owned PG TERM5/KILL/reap, child rc vs observer separate, partial preserved no retry.
"""
from __future__ import annotations
import argparse, datetime, hashlib, json, os, pathlib, stat, sys

def _load_plan_arg() -> pathlib.Path:
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--plan", required=True)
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

ISSUE = "SP-efficient-llm-2026"

def fail(raw: pathlib.Path, msg: str, code: int = 1):
    try: (raw / "failure.txt").write_text(msg + "\n")
    except Exception: pass
    print(f"FAIL: {msg}", file=sys.stderr); sys.exit(code)

def scrub(repo_root: pathlib.Path) -> dict[str,str]:
    e = dict(os.environ)
    for k in list(e.keys()):
        if k.startswith("GIT_") or k in ("PYTHONPATH","PYTHONHOME","PYTHONSTARTUP","PYTHONSAFEPATH","__PYVENV_LAUNCHER__"):
            del e[k]
    e.update({"GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1",
              "GIT_CONFIG_GLOBAL":"/dev/null","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1",
              "PYTHONPATH":str(repo_root)})
    return e

def utc_dashed() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")

def norm_utc(s: str) -> datetime.datetime:
    if not isinstance(s, str) or not s.endswith("Z"):
        raise ValueError(f"UTC must end with Z: {s!r}")
    core = s[:-1]
    if "T" not in core:
        raise ValueError(f"UTC missing T: {s!r}")
    dpart, tpart = core.split("T",1)
    if "-" in dpart:
        # dashed YYYY-MM-DDTHH:MM:SS
        try:
            return datetime.datetime.strptime(core, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc)
        except ValueError:
            # allow fractional (should not occur, fail-closed via strict check below)
            return datetime.datetime.fromisoformat(core + "+00:00")
    else:
        # compact YYYYMMDDTHHMMSS (guard.utc_now)
        return datetime.datetime.strptime(core, "%Y%m%dT%H%M%S").replace(tzinfo=datetime.timezone.utc)

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve()
    plan = json.loads(plan_path.read_text())
    for k in ["repo_root","bare_path","guard_path","guard_sha256","guard_bytes",
              "indep_machine","indep_sha256","indep_bytes",
              "source_manifest","source_manifest_sha256","source_manifest_bytes",
              "gitonly_rel","gitonly_sha256","gitonly_bytes",
              "memo_rel","memo_sha256","memo_bytes","module_rel","module_sha256","module_bytes",
              "snapshot","state_rel","w34_state_rel","approval_rel","snapshot_rel","record_rel","index_rel",
              "expected_artifacts","reviewed_by","review_reference_rel","reviewed_commit_sha",
              "real_raw_root","timeout_sec"]:
        if k not in plan:
            print(f"plan missing {k} STOP", file=sys.stderr); sys.exit(2)
    if plan.get("issue_id", ISSUE) != ISSUE:
        print("plan issue must be SP STOP", file=sys.stderr); sys.exit(2)
    if plan["timeout_sec"] != 1200 or plan["snapshot"].get("remaining45") != 45:
        print("plan timeout/remaining45 != 1200/45 STOP", file=sys.stderr); sys.exit(2)
    repo_root = pathlib.Path(plan["repo_root"])
    bare_path = pathlib.Path(plan["bare_path"])
    if not repo_root.is_absolute() or not bare_path.is_absolute():
        print("repo/bare must be absolute STOP", file=sys.stderr); sys.exit(2)
    for key, shk, byk in [("indep_machine","indep_sha256","indep_bytes"),
                          ("source_manifest","source_manifest_sha256","source_manifest_bytes")]:
        p = pathlib.Path(plan[key])
        if guard.sha256_file(p) != plan[shk] or p.stat().st_size != plan[byk]:
            print(f"pin hash/bytes != plan {key} STOP", file=sys.stderr); sys.exit(2)
    mod_abs = repo_root / plan["module_rel"]
    if guard.sha256_file(mod_abs) != plan["module_sha256"] or mod_abs.stat().st_size != plan["module_bytes"]:
        print("module hash/bytes != plan STOP", file=sys.stderr); sys.exit(2)
    memo_abs = repo_root / plan["memo_rel"]
    if guard.sha256_file(memo_abs) != plan["memo_sha256"] or memo_abs.stat().st_size != plan["memo_bytes"]:
        print("memo hash/bytes != plan STOP", file=sys.stderr); sys.exit(2)
    gitonly_abs = repo_root / plan["gitonly_rel"]
    if guard.sha256_file(gitonly_abs) != plan["gitonly_sha256"] or gitonly_abs.stat().st_size != plan["gitonly_bytes"]:
        print("gitonly hash/bytes != plan STOP", file=sys.stderr); sys.exit(2)
    raw_root = pathlib.Path(plan["real_raw_root"])
    if not raw_root.is_absolute():
        raw_root = (pathlib.Path.cwd() / raw_root).resolve()
    if raw_root.exists():
        print(f"RAW root exists STOP {raw_root}", file=sys.stderr); sys.exit(2)
    raw_root.mkdir(parents=True, exist_ok=False)
    (raw_root / "exclusive-marker.txt").write_text(f"parent-SP-v3 pid={os.getpid()} utc={guard.utc_now()}\n")
    (raw_root / "plan-path.txt").write_text(str(plan_path)+"\n")
    (raw_root / "plan-sha256.txt").write_text(guard.sha256_file(plan_path)+"\n")
    env = scrub(repo_root)
    cand_git = repo_root / ".git"
    try:
        _pre_and_run(plan, plan_path, repo_root, bare_path, env, cand_git, raw_root)
    except SystemExit:
        raise
    except Exception as exc:
        try: (raw_root / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
        except Exception: pass
        print(f"FAIL exception {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)

def _pre_and_run(plan, plan_path, repo_root, bare_path, env, cand_git, raw_root):
    if not cand_git.is_dir() or cand_git.is_symlink(): fail(raw_root, ".git not independent dir", 2)
    if (cand_git/"commondir").exists() or (cand_git/"objects/info/alternates").exists():
        fail(raw_root, ".git has commondir/alternates", 2)
    if not bare_path.is_dir() or bare_path.is_symlink(): fail(raw_root, "bare not independent dir", 2)
    if (bare_path/"objects/info/alternates").exists(): fail(raw_root, "bare has alternates", 2)
    indep = json.loads(pathlib.Path(plan["indep_machine"]).read_text())
    # plan-vs-indep exact cross-check
    if indep["boundaries"]["cand_HEAD"] != plan["snapshot"]["head"]: fail(raw_root, "plan head != indep", 6)
    if indep["commit"]["tree"] != plan["snapshot"]["tree"]: fail(raw_root, "plan tree != indep", 6)
    if indep["commit"]["parent"] != plan["snapshot"]["parent"]: fail(raw_root, "plan parent != indep", 6)
    if indep["counts"]["tree_total"] != plan["snapshot"]["tree_total"]: fail(raw_root, "plan total != indep", 6)
    if indep["batchcheck"]["distinct"] != plan["snapshot"]["distinct"]: fail(raw_root, "plan distinct != indep", 6)
    if indep["remaining45"]["total"] != plan["snapshot"]["remaining45"]: fail(raw_root, "plan remaining45 != indep", 6)
    exp_head = plan["snapshot"]["head"]
    if exp_head != plan["reviewed_commit_sha"]: fail(raw_root, "reviewed SHA != plan head", 6)
    exp_tree = plan["snapshot"]["tree"]; exp_parent = plan["snapshot"]["parent"]
    exp_total = plan["snapshot"]["tree_total"]; exp_distinct = plan["snapshot"]["distinct"]
    head = guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-001-HEAD").decode().strip()
    if head != exp_head: fail(raw_root, f"HEAD {head} != expected", 6)
    tree = guard.git_run(["rev-parse","--verify","HEAD^{tree}"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-002-tree").decode().strip()
    if tree != exp_tree: fail(raw_root, "tree mismatch", 6)
    body = guard.git_run(["cat-file","-p","HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-003-catfile").decode()
    if f"tree {exp_tree}" not in body or f"parent {exp_parent}" not in body:
        fail(raw_root, "catfile parent/tree mismatch", 6)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-004-cand-showref").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw_root, "pre-005-bare-showref").decode()
    (raw_root / "pre-cand-showref.txt").write_text(cand_refs)
    (raw_root / "pre-bare-showref.txt").write_text(bare_refs)
    for br in ["refs/heads/weekly/2026-W34-v2-work","refs/heads/special/efficient-llm-2026-work"]:
        if f"{exp_head} {br}" not in cand_refs: fail(raw_root, f"candidate missing {br}", 6)
        if f"{exp_head} {br}" not in bare_refs: fail(raw_root, f"bare missing {br}", 6)
    for tr in ["refs/remotes/origin/weekly/2026-W34-v2-work","refs/remotes/origin/special/efficient-llm-2026-work"]:
        if tr not in cand_refs: fail(raw_root, f"tracking absent {tr}", 6)
        rp = guard.git_run(["rev-parse","--verify",tr], repo_root, env, cand_git, repo_root, 60, raw_root, f"pre-006-track-{tr.split('/')[-1]}").decode().strip()
        if rp != exp_head: fail(raw_root, f"tracking {tr} != snapshot", 6)
    if f"{exp_parent} refs/heads/retained-source/deaa" not in bare_refs:
        fail(raw_root, "bare retained-source/deaa mismatch", 6)
    cfg_txt = guard.git_run(["config","--local","--list"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-007-config").decode()
    if f"remote.origin.url={bare_path}" not in cfg_txt: fail(raw_root, "origin not absolute sibling bare", 6)
    (raw_root / "pre-config.txt").write_text(cfg_txt)
    cand_ls = guard.git_run(["ls-tree","-r","-z",exp_head], repo_root, env, cand_git, repo_root, 120, raw_root, "pre-008-lstree-cand")
    bare_ls = guard.git_run(["ls-tree","-r","-z",exp_head], repo_root, env, bare_path, None, 120, raw_root, "pre-009-lstree-bare")
    if cand_ls != bare_ls: fail(raw_root, "ls-tree cand!=bare", 6)
    entries: dict[str,tuple[str,str]] = {}
    for e in cand_ls.split(b"\0"):
        if not e: continue
        meta, p = e.split(b"\t",1); mode, typ, oid = meta.decode("ascii").split()
        if typ != "blob" or mode not in ("100644","100755"): fail(raw_root, "tree non-regular", 6)
        entries[p.decode("utf-8")] = (mode, oid)
    if len(entries) != exp_total: fail(raw_root, f"tree_total {len(entries)} != {exp_total}", 6)
    if len(set(o for _,o in entries.values())) != exp_distinct: fail(raw_root, "distinct mismatch", 6)
    srcm = json.loads(pathlib.Path(plan["source_manifest"]).read_text())
    if srcm.get("intended_files") != 776 or len(srcm.get("files",{})) != 776:
        fail(raw_root, "source 776 shape invalid", 6)
    gitonly = json.loads((repo_root / plan["gitonly_rel"]).read_text())
    if gitonly.get("count") != 45 or len(gitonly.get("files",[])) != 45:
        fail(raw_root, "gitonly 45 shape invalid", 6)
    gitonly_map: dict[str,tuple[str,str]] = {}
    for r in gitonly["files"]:
        if set(r) < {"path","mode","oid"}: fail(raw_root, "gitonly row shape", 6)
        if r["path"] in gitonly_map: fail(raw_root, "gitonly duplicate", 6)
        gitonly_map[r["path"]] = (r["mode"], r["oid"])
    for pth, (md, oid) in gitonly_map.items():
        if pth not in entries or entries[pth] != (md, oid):
            fail(raw_root, f"gitonly/tree mismatch {pth}", 6)
        if os.path.lexists(repo_root / pth): fail(raw_root, f"gitonly present {pth}", 6)
    pre_inv = _walk_and_check(repo_root, entries, srcm, plan["memo_rel"], plan["memo_sha256"], raw_root, gitonly_map)
    absent = set(entries.keys()) - set(k for k in pre_inv.keys() if k != plan["memo_rel"])
    if absent != set(gitonly_map.keys()):
        fail(raw_root, f"absent set != exact45 (absent={len(absent)} gitonly=45)", 6)
    (raw_root / "pre-inventory.json").write_text(json.dumps(pre_inv, indent=2, sort_keys=True)+"\n")
    state_rel = plan["state_rel"]
    state_abs = repo_root / state_rel
    if not state_abs.is_file() or state_abs.is_symlink(): fail(raw_root, "SP state missing", 7)
    pre_state_bytes = state_abs.read_bytes()
    (raw_root / "pre-state-bytes.bin").write_bytes(pre_state_bytes)
    pre_state = json.loads(pre_state_bytes.decode("utf-8"))
    _check_state_pending(pre_state, raw_root)
    w34_abs = repo_root / plan["w34_state_rel"]
    if not w34_abs.is_file() or w34_abs.is_symlink(): fail(raw_root, "W34 state missing", 7)
    pre_w34_bytes = w34_abs.read_bytes()
    (raw_root / "pre-w34-state-bytes.bin").write_bytes(pre_w34_bytes)
    (raw_root / "pre-w34-sha256.txt").write_text(guard.sha256_bytes(pre_w34_bytes)+"\n")
    pre_w34 = json.loads(pre_w34_bytes.decode("utf-8"))
    if pre_w34.get("lifecycle_state") != "ARCHITECTURE_ESTABLISHED" or pre_w34.get("human_gates",{}).get("architecture_review") != "pending":
        fail(raw_root, "W34 not pending pre", 7)
    for rel in [plan["approval_rel"], plan["snapshot_rel"], plan["record_rel"], plan["index_rel"]]:
        if os.path.lexists(repo_root / rel): fail(raw_root, f"output present pre {rel}", 7)
    # pre artifact hashes (3 gate inputs) for post binding
    exp_arts: list[dict] = plan["expected_artifacts"]
    if len(exp_arts) != 3: fail(raw_root, "expected_artifacts != 3", 6)
    pre_art_hash: dict[str,str] = {}
    for row in exp_arts:
        if set(row) != {"name","path"}: fail(raw_root, "expected artifact shape", 6)
        ap = repo_root / row["path"]
        if not ap.is_file() or ap.is_symlink(): fail(raw_root, f"artifact missing pre {row['path']}", 7)
        pre_art_hash[row["name"]] = guard.sha256_file(ap)
    (raw_root / "pre-artifacts.json").write_text(json.dumps(
        {"hashes":pre_art_hash,"artifacts":exp_arts,"pre_state_sha256":guard.sha256_bytes(pre_state_bytes)}, indent=2, sort_keys=True)+"\n")
    _batchcheck(repo_root, cand_git, bare_path, entries, env, raw_root, "pre")
    actual_utc = utc_dashed()
    try:
        norm_utc(actual_utc)
    except ValueError:
        fail(raw_root, "captured UTC unparseable", 2)
    (raw_root / "real-UTC.txt").write_text(actual_utc+"\n")
    argv = ["python3","-m","scripts.survey_human_gate_v2","--repo-root",str(repo_root),
            "record-architecture-approval","--state",state_rel,
            "--expected-revision","1","--reviewed-by",plan["reviewed_by"],
            "--reviewed-at",actual_utc,"--review-reference",plan["review_reference_rel"],
            "--reviewed-commit-sha",plan["reviewed_commit_sha"]]
    for el in argv:
        if not isinstance(el, str): fail(raw_root, "argv element not string", 2)
    (raw_root / "real-argv.json").write_text(json.dumps(argv,indent=2)+"\n")
    r = guard.run_supervised(argv, repo_root, env, 1200, raw_root, "000-top-child", 5, new_session=True)
    (raw_root / "child-classification.json").write_text(json.dumps(
        {"exit":r["exit"],"timeout":r["timeout"],"killed":r["killed"],"pid":r["pid"],"pgid":r["pgid"],"wall_sec":r["wall"]},indent=2)+"\n")
    post_ok = True; post_err = ""
    try:
        _postcheck(plan, repo_root, bare_path, env, cand_git, entries, srcm, gitonly_map,
                   pre_state_bytes, pre_state, pre_w34_bytes, pre_art_hash, exp_arts,
                   raw_root, cand_refs, bare_refs, cfg_txt, head, actual_utc, pre_inv)
    except Exception as exc:
        post_ok = False; post_err = f"{type(exc).__name__}: {exc}"
        try: (raw_root / "post-observation-failure.txt").write_text(post_err+"\n")
        except Exception: pass
    if r["timeout"] or r["exit"] != 0:
        print(f"child failed timeout={r['timeout']} exit={r['exit']} post_ok={post_ok} STOP (not promoted)", file=sys.stderr)
        sys.exit(10 if r["timeout"] else r["exit"] if isinstance(r["exit"],int) and r["exit"]!=0 else 10)
    if not post_ok:
        print(f"postcheck failed after child0 (fail-closed, no rerun) {post_err} STOP", file=sys.stderr)
        sys.exit(8)
    print(json.dumps({"issue":ISSUE,"child_exit":r["exit"],"pid":r["pid"],"pgid":r["pgid"],"post_ok":True}))
    (raw_root / "UTC-end.txt").write_text(guard.utc_now()+"\n")

def _walk_and_check(repo_root, entries, srcm, memo_rel, memo_sha, raw_root, gitonly_map) -> dict[str,dict]:
    found: dict[str,dict] = {}
    for dirpath, dirnames, filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames: dirnames.remove(".git")
        for d in list(dirnames):
            full = pathlib.Path(dirpath)/d
            if full.is_symlink() or (os.path.lexists(full) and not full.is_dir()):
                fail(raw_root, f"alias dir {full.relative_to(repo_root)}", 6)
        for fn in filenames:
            full = pathlib.Path(dirpath)/fn
            rel = full.relative_to(repo_root).as_posix()
            if full.is_symlink() or (os.path.lexists(full) and not full.is_file()):
                fail(raw_root, f"alias file {rel}", 6)
            st = full.stat()
            if not stat.S_ISREG(st.st_mode): fail(raw_root, f"non-regular {rel}", 6)
            data = full.read_bytes()
            if rel == memo_rel:
                if guard.sha256_bytes(data) != memo_sha: fail(raw_root, "memo bytes != plan", 6)
                found[rel] = {"sha256":guard.sha256_bytes(data),"git_mode":"extra","phys":oct(st.st_mode & 0o777)}
                continue
            if rel not in entries: fail(raw_root, f"extra file {rel}", 6)
            expmode, expoid = entries[rel]
            if guard.git_blob_oid(data) != expoid: fail(raw_root, f"working != tree {rel}", 6)
            phys = oct(st.st_mode & 0o777)
            if rel in srcm["files"]:
                srow = srcm["files"][rel]
                if len(data) != srow["bytes"] or guard.sha256_bytes(data) != srow["sha256"]:
                    fail(raw_root, f"src bytes/sha {rel}", 6)
                if expmode != srow["git_mode"] or phys != srow["physical_mode"]:
                    fail(raw_root, f"src mode {rel}", 6)
            else:
                is_exec = (st.st_mode & 0o111) != 0
                if is_exec != (expmode == "100755"): fail(raw_root, f"nonsource exec-bit {rel}", 6)
            found[rel] = {"sha256":guard.sha256_bytes(data),"git_mode":expmode,"phys":phys}
    return found

def _batchcheck(repo_root, cand_git, bare_path, entries, env, raw_root, prefix):
    import subprocess
    oids = sorted(set(o for _,o in entries.values()))
    blob_in = ("\n".join(oids)+"\n").encode()
    for label, gdir in [("cand",cand_git),("bare",bare_path)]:
        proc = subprocess.Popen(["git",f"--git-dir={gdir}","--literal-pathspecs","cat-file","--batch-check"],
                                cwd=str(repo_root),env=env,stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=False)
        try:
            out, err = proc.communicate(input=blob_in,timeout=120); ec = proc.returncode
        except Exception:
            try: proc.terminate()
            except Exception: pass
            out, err = proc.communicate(timeout=5); ec = proc.returncode
        (raw_root / f"{prefix}-batch-{label}-exit.txt").write_text(str(ec)+"\n")
        (raw_root / f"{prefix}-batch-{label}-stdout.bin").write_bytes(out or b"")
        (raw_root / f"{prefix}-batch-{label}-stderr.bin").write_bytes(err or b"")
        if ec != 0: fail(raw_root, f"batch {label} exit {ec}", 6)
        lines = (out or b"").decode(errors="replace").splitlines()
        if len(lines) != len(oids): fail(raw_root, f"batch {label} rows", 6)
        for line in lines:
            parts = line.split()
            if len(parts) != 3 or parts[1] != "blob" or parts[0] not in set(oids) or "missing" in line:
                fail(raw_root, f"batch {label} strict row", 6)

def _check_state_pending(st, raw_root):
    if st.get("lifecycle_state") != "ARCHITECTURE_ESTABLISHED": fail(raw_root, "lifecycle != ESTABLISHED", 7)
    if st.get("human_gates",{}).get("architecture_review") != "pending": fail(raw_root, "gate not pending", 7)
    if st.get("human_gate_provenance",{}).get("architecture_review") is not None: fail(raw_root, "provenance not null", 7)
    if st.get("target_gate") != "ARCHITECTURE_REVIEW": fail(raw_root, "target_gate mismatch pre", 7)
    if st.get("terminal_reason") != "HUMAN_GATE_REACHED": fail(raw_root, "terminal mismatch pre", 7)

def _postcheck(plan, repo_root, bare_path, env, cand_git, entries, srcm, gitonly_map,
               pre_state_bytes, pre_state, pre_w34_bytes, pre_art_hash, exp_arts,
               raw_root, pre_cand_refs, pre_bare_refs, pre_cfg, pre_head, actual_utc, pre_inv):
    head = guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "post-001-HEAD").decode().strip()
    if head != pre_head: fail(raw_root, "HEAD moved post", 8)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw_root, "post-002-cand-showref").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw_root, "post-003-bare-showref").decode()
    if cand_refs != pre_cand_refs or bare_refs != pre_bare_refs: fail(raw_root, "refs moved post", 8)
    cfg_txt = guard.git_run(["config","--local","--list"], repo_root, env, cand_git, repo_root, 60, raw_root, "post-004-config").decode()
    if cfg_txt != pre_cfg: fail(raw_root, "config changed post", 8)
    state_abs = repo_root / plan["state_rel"]
    post_bytes = state_abs.read_bytes()
    post = json.loads(post_bytes.decode("utf-8"))
    if set(pre_state.keys()) != set(post.keys()): fail(raw_root, "State top keys changed", 8)
    changed = [k for k in pre_state if json.dumps(pre_state[k],sort_keys=True) != json.dumps(post.get(k),sort_keys=True)]
    if set(changed) != {"human_gates","human_gate_provenance","next_action","terminal_reason"}:
        fail(raw_root, f"State changed keys {changed} != 4 allowed", 8)
    if post["human_gates"].get("architecture_review") != "approved": fail(raw_root, "gate not approved post", 8)
    if post["human_gates"].get("publication_preview") != "pending": fail(raw_root, "preview gate changed", 8)
    prov = post["human_gate_provenance"].get("architecture_review")
    if not isinstance(prov, dict) or set(prov) != {"path","sha256"}: fail(raw_root, "provenance shape", 8)
    if prov["path"] != plan["approval_rel"]: fail(raw_root, "provenance path != canonical", 8)
    if post["human_gate_provenance"].get("publication_preview") is not None: fail(raw_root, "preview provenance changed", 8)
    if post.get("next_action") != "stage:drafting-synthesis": fail(raw_root, "next_action != drafting-synthesis", 8)
    if post.get("terminal_reason") is not None: fail(raw_root, "terminal not null post", 8)
    for k in ["lifecycle_state","target_gate","history","profile","contract","implementation","machine_checkpoints","checkpoint_provenance","legacy_compatibility","exception_gate","schema_version","issue_id","research_profile","publication_profile"]:
        if k in pre_state and json.dumps(pre_state[k],sort_keys=True) != json.dumps(post.get(k),sort_keys=True):
            fail(raw_root, f"State forbidden change {k}", 8)
    if post.get("target_gate") != "ARCHITECTURE_REVIEW": fail(raw_root, "target_gate must stay ARCHITECTURE_REVIEW", 8)
    if len(post.get("history",[])) != 6: fail(raw_root, "history length != 6", 8)
    for rel in [plan["approval_rel"], plan["snapshot_rel"], plan["record_rel"], plan["index_rel"]]:
        ap = repo_root / rel
        if not ap.is_file() or ap.is_symlink(): fail(raw_root, f"output missing post {rel}", 8)
    appr_bytes = (repo_root / plan["approval_rel"]).read_bytes()
    snap_bytes = (repo_root / plan["snapshot_rel"]).read_bytes()
    if appr_bytes != snap_bytes: fail(raw_root, "canonical != snapshot bytes", 8)
    appr = json.loads(appr_bytes.decode("utf-8"))
    for k in ["schema_version","approval_id","issue_id","gate","decision","architecture_sha256","architecture_review_summary_sha256","architecture_review_attention_sha256","reviewed_by","reviewed_at","review_reference"]:
        if k not in appr: fail(raw_root, f"approval missing {k}", 8)
    if appr.get("gate") != "ARCHITECTURE_REVIEW" or appr.get("decision") != "APPROVED": fail(raw_root, "approval gate/decision", 8)
    if appr.get("reviewed_by") != plan["reviewed_by"]: fail(raw_root, "approval by mismatch", 8)
    if appr.get("review_reference") != plan["review_reference_rel"]: fail(raw_root, "approval ref mismatch", 8)
    try:
        if norm_utc(appr.get("reviewed_at")) != norm_utc(actual_utc): fail(raw_root, "approval time != actual UTC", 8)
    except ValueError:
        fail(raw_root, "approval time unparseable", 8)
    name_to_key = {"issue-architecture":"architecture_sha256","architecture-review-summary":"architecture_review_summary_sha256","architecture-review-attention":"architecture_review_attention_sha256"}
    for row in exp_arts:
        nm = row["name"]
        if nm not in name_to_key: fail(raw_root, f"unexpected artifact name {nm}", 8)
        if appr.get(name_to_key[nm]) != pre_art_hash.get(nm): fail(raw_root, f"approval hash != pre {nm}", 8)
    if prov["sha256"] != guard.sha256_bytes(appr_bytes): fail(raw_root, "provenance SHA != canonical", 8)
    rec = json.loads((repo_root / plan["record_rel"]).read_text())
    for k in ["schema_version","review_id","issue_id","gate","revision","decision","reviewed_state","reviewed_artifacts","reviewed_repository_commit_sha","reviewed_by","reviewed_at","review_reference","requested_changes","regeneration_boundary","approval"]:
        if k not in rec: fail(raw_root, f"record missing {k}", 8)
    if rec.get("gate") != "ARCHITECTURE_REVIEW" or rec.get("revision") != 1 or rec.get("decision") != "APPROVED":
        fail(raw_root, "record gate/rev/decision", 8)
    if rec.get("reviewed_repository_commit_sha") != plan["reviewed_commit_sha"]: fail(raw_root, "record commit != 2454", 8)
    if rec.get("requested_changes") is not None or rec.get("regeneration_boundary") is not None:
        fail(raw_root, "record must have null changes/boundary", 8)
    if rec.get("reviewed_by") != plan["reviewed_by"]: fail(raw_root, "record by mismatch", 8)
    if rec.get("review_reference") != plan["review_reference_rel"]: fail(raw_root, "record ref mismatch", 8)
    try:
        if norm_utc(rec.get("reviewed_at")) != norm_utc(actual_utc): fail(raw_root, "record time != actual UTC", 8)
    except ValueError:
        fail(raw_root, "record time unparseable", 8)
    arts = rec.get("reviewed_artifacts")
    if not isinstance(arts, list) or len(arts) != 3: fail(raw_root, "record artifacts != 3", 8)
    for i, row in enumerate(arts):
        if set(row) != {"name","path","sha256"}: fail(raw_root, "artifact row shape", 8)
        exp = exp_arts[i]
        if row["name"] != exp["name"] or row["path"] != exp["path"]:
            fail(raw_root, f"artifact name/path != expected {i}", 8)
        if row["sha256"] != pre_art_hash.get(row["name"]): fail(raw_root, f"artifact SHA != pre {row['name']}", 8)
    if rec.get("reviewed_state",{}).get("path") != plan["state_rel"]: fail(raw_root, "record state path != canonical", 8)
    if rec.get("reviewed_state",{}).get("sha256") != guard.sha256_bytes(pre_state_bytes):
        fail(raw_root, "record reviewed_state != pre-State hash", 8)
    if rec.get("approval",{}).get("sha256") != guard.sha256_bytes(snap_bytes) or rec["approval"].get("path") != plan["snapshot_rel"]:
        fail(raw_root, "record approval != snapshot", 8)
    idx = json.loads((repo_root / plan["index_rel"]).read_text())
    if set(idx) != {"schema_version","issue_id","reviews"}: fail(raw_root, "index shape", 8)
    if len(idx["reviews"]) != 1: fail(raw_root, "index reviews != 1", 8)
    irow = idx["reviews"][0]
    if set(irow) != {"gate","revision","decision","record"}: fail(raw_root, "index row shape", 8)
    if irow.get("gate") != "ARCHITECTURE_REVIEW" or irow.get("revision") != 1 or irow.get("decision") != "APPROVED":
        fail(raw_root, "index gate/rev/decision", 8)
    if irow["record"].get("path") != plan["record_rel"]: fail(raw_root, "index record path", 8)
    if irow["record"].get("sha256") != guard.sha256_file(repo_root / plan["record_rel"]):
        fail(raw_root, "index record SHA drift", 8)
    # W34 still pending exact
    w34_post = (repo_root / plan["w34_state_rel"]).read_bytes()
    if w34_post != pre_w34_bytes: fail(raw_root, "W34 State changed post", 8)
    # full rehash post: every non-allowed byte/mode identical
    _walk_post_full(repo_root, entries, srcm, gitonly_map, plan, raw_root, pre_inv, pre_state_bytes)

def _walk_post_full(repo_root, entries, srcm, gitonly_map, plan, raw_root, pre_inv, pre_state_bytes):
    allowed_new = {plan["approval_rel"], plan["snapshot_rel"], plan["record_rel"], plan["index_rel"]}
    allowed_changed = {plan["state_rel"]}
    cur: dict[str,dict] = {}
    for dirpath, dirnames, filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames: dirnames.remove(".git")
        for d in list(dirnames):
            full = pathlib.Path(dirpath)/d
            if full.is_symlink() or (os.path.lexists(full) and not full.is_dir()):
                fail(raw_root, f"alias dir post {full.relative_to(repo_root)}", 8)
        for fn in filenames:
            full = pathlib.Path(dirpath)/fn
            rel = full.relative_to(repo_root).as_posix()
            if full.is_symlink() or (os.path.lexists(full) and not full.is_file()):
                fail(raw_root, f"alias file post {rel}", 8)
            st = full.stat()
            if not stat.S_ISREG(st.st_mode): fail(raw_root, f"non-regular post {rel}", 8)
            data = full.read_bytes()
            if rel in allowed_new:
                continue
            if rel in allowed_changed:
                continue
            if rel == plan["memo_rel"]:
                if guard.sha256_bytes(data) != plan["memo_sha256"]: fail(raw_root, "memo changed post", 8)
                continue
            if rel not in entries: fail(raw_root, f"extra file post {rel}", 8)
            expmode, expoid = entries[rel]
            if guard.git_blob_oid(data) != expoid: fail(raw_root, f"byte changed post {rel}", 8)
            phys = oct(st.st_mode & 0o777)
            if rel in srcm["files"]:
                srow = srcm["files"][rel]
                if len(data) != srow["bytes"] or guard.sha256_bytes(data) != srow["sha256"]:
                    fail(raw_root, f"src bytes/sha changed post {rel}", 8)
                if expmode != srow["git_mode"] or phys != srow["physical_mode"]:
                    fail(raw_root, f"src mode changed post {rel}", 8)
            else:
                is_exec = (st.st_mode & 0o111) != 0
                if is_exec != (expmode == "100755"): fail(raw_root, f"exec-bit changed post {rel}", 8)
            pre = pre_inv.get(rel)
            if pre is None: fail(raw_root, f"missing pre inventory post {rel}", 8)
            if pre["sha256"] != guard.sha256_bytes(data) or pre["git_mode"] != expmode or pre["phys"] != phys:
                fail(raw_root, f"mode/bytes drift post {rel}", 8)
            cur[rel] = {"sha256":guard.sha256_bytes(data)}
    # absent set still exact45
    absent_post = set(entries.keys()) - set(k for k in cur.keys() + [plan["memo_rel"], plan["state_rel"]] if k in entries)
    # cur excludes allowed_new/changed/memo; rebuild expected present = entries - gitonly
    # simpler: every gitonly path must still lexists-false, every non-gitonly non-allowed must be in cur
    for pth in gitonly_map.keys():
        if os.path.lexists(repo_root / pth): fail(raw_root, f"gitonly present post {pth}", 8)
    expected_present = set(entries.keys()) - set(gitonly_map.keys())
    # cur holds non-allowed present excluding memo/state; add memo+state to compare
    present_post = set(cur.keys()) | {plan["memo_rel"], plan["state_rel"]}
    if present_post != expected_present:
        fail(raw_root, f"present set != expected post (got {len(present_post)} exp {len(expected_present)})", 8)

if __name__ == "__main__":
    main()
