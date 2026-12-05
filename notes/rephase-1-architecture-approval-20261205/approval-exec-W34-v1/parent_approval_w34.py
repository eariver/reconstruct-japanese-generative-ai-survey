#!/usr/bin/env python3
"""W34 approval packet-only parent (executable, NOT executed here).
Reuses corrected actual-seen observer (v4) with issue/path plan parameters;
no hardcoded SP-issue checks in W34 run (SP only via plan sp_carry).
Pre: 12307 (tree-present + memo + 4 SP outputs, SP State override approved).
Post: 12311 (+4 W34), SP immutable, W34 4-key only.
1200s owned PG TERM5/KILL/reap, child rc vs observer separate, no retry.
Guard SHA verified before import. No project imports.
"""
from __future__ import annotations
import argparse, datetime, hashlib, json, os, pathlib, stat, sys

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
if _gh.hexdigest() != _pe["guard_sha256"] or (_pe.get("guard_bytes") is not None and _gp.stat().st_size != _pe["guard_bytes"]):
    print(f"guard SHA/bytes != plan STOP {_gp}", file=sys.stderr)
    sys.exit(2)
sys.path.insert(0, str(_gp.parent))
import content_guard as guard

ISSUE = "2026-W34"

def fail(raw, msg, code=1):
    try: (raw / "failure.txt").write_text(msg + "\n")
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

def utc_dashed():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")

def norm_utc(s):
    if not isinstance(s, str) or not s.endswith("Z"):
        raise ValueError(f"UTC must end with Z: {s!r}")
    core = s[:-1]
    dpart, tpart = core.split("T", 1)
    if "-" in dpart:
        return datetime.datetime.strptime(core, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc)
    return datetime.datetime.strptime(core, "%Y%m%dT%H%M%S").replace(tzinfo=datetime.timezone.utc)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve()
    plan = json.loads(plan_path.read_text())
    for k in ["repo_root","bare_path","guard_path","guard_sha256","indep_machine","indep_sha256",
              "source_manifest","source_manifest_sha256","gitonly_rel","gitonly_sha256",
              "memo_rel","memo_sha256","module_rel","module_sha256","snapshot",
              "state_rel","state_sha256","sp_state_rel","sp_state_sha256","sp_carry",
              "indep_sp_machine","indep_sp_sha256","approval_rel","snapshot_rel",
              "record_rel","index_rel","expected_artifacts","reviewed_by",
              "review_reference_rel","reviewed_commit_sha","real_raw_root","timeout_sec","issue_id"]:
        if k not in plan:
            print(f"plan missing {k} STOP", file=sys.stderr); sys.exit(2)
    if plan.get("issue_id", ISSUE) != ISSUE:
        print("plan issue must be W34 STOP", file=sys.stderr); sys.exit(2)
    if plan["timeout_sec"] != 1200 or plan["snapshot"].get("remaining45") != 45:
        print("plan timeout/remaining45 != 1200/45 STOP", file=sys.stderr); sys.exit(2)
    repo_root = pathlib.Path(plan["repo_root"])
    bare_path = pathlib.Path(plan["bare_path"])
    if not repo_root.is_absolute() or not bare_path.is_absolute():
        print("repo/bare must be absolute STOP", file=sys.stderr); sys.exit(2)
    for key, shk in [("indep_machine","indep_sha256"),("source_manifest","source_manifest_sha256"),
                     ("indep_sp_machine","indep_sp_sha256")]:
        p = pathlib.Path(plan[key])
        if guard.sha256_file(p) != plan[shk]:
            print(f"pin hash != plan {key} STOP", file=sys.stderr); sys.exit(2)
    if guard.sha256_file(repo_root / plan["memo_rel"]) != plan["memo_sha256"]:
        print("memo hash != plan STOP", file=sys.stderr); sys.exit(2)
    if guard.sha256_file(repo_root / plan["gitonly_rel"]) != plan["gitonly_sha256"]:
        print("gitonly hash != plan STOP", file=sys.stderr); sys.exit(2)
    if guard.sha256_file(repo_root / plan["module_rel"]) != plan["module_sha256"]:
        print("module hash != plan STOP", file=sys.stderr); sys.exit(2)
    raw_root = pathlib.Path(plan["real_raw_root"])
    if not raw_root.is_absolute():
        raw_root = (pathlib.Path.cwd() / raw_root).resolve()
    if raw_root.exists():
        print(f"RAW root exists STOP {raw_root}", file=sys.stderr); sys.exit(2)
    raw_root.mkdir(parents=True, exist_ok=False)
    (raw_root / "exclusive-marker.txt").write_text(f"parent-W34 pid={os.getpid()} utc={guard.utc_now()}\n")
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
    if not cand_git.is_dir() or cand_git.is_symlink():
        fail(raw_root, ".git not independent dir", 2)
    if (cand_git / "commondir").exists() or (cand_git / "objects/info/alternates").exists():
        fail(raw_root, ".git has commondir/alternates", 2)
    if not bare_path.is_dir() or bare_path.is_symlink():
        fail(raw_root, "bare not independent dir", 2)
    if (bare_path / "objects/info/alternates").exists():
        fail(raw_root, "bare has alternates", 2)
    indep = json.loads(pathlib.Path(plan["indep_machine"]).read_text())
    if indep["boundaries"]["cand_HEAD"] != plan["snapshot"]["head"]:
        fail(raw_root, "plan head != indep", 6)
    if indep["commit"]["tree"] != plan["snapshot"]["tree"]:
        fail(raw_root, "plan tree != indep", 6)
    if indep["commit"]["parent"] != plan["snapshot"]["parent"]:
        fail(raw_root, "plan parent != indep", 6)
    if indep["counts"]["tree_total"] != plan["snapshot"]["tree_total"]:
        fail(raw_root, "plan total != indep", 6)
    if indep["batchcheck"]["distinct"] != plan["snapshot"]["distinct"]:
        fail(raw_root, "plan distinct != indep", 6)
    if indep["remaining45"]["total"] != plan["snapshot"]["remaining45"]:
        fail(raw_root, "plan remaining45 != indep", 6)
    exp_head = plan["snapshot"]["head"]
    if exp_head != plan["reviewed_commit_sha"]:
        fail(raw_root, "reviewed SHA != plan head", 6)
    exp_tree = plan["snapshot"]["tree"]
    exp_parent = plan["snapshot"]["parent"]
    exp_total = plan["snapshot"]["tree_total"]
    exp_distinct = plan["snapshot"]["distinct"]
    head = guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-001-HEAD").decode().strip()
    if head != exp_head:
        fail(raw_root, f"HEAD {head} != expected", 6)
    tree = guard.git_run(["rev-parse","--verify","HEAD^{tree}"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-002-tree").decode().strip()
    if tree != exp_tree:
        fail(raw_root, "tree mismatch", 6)
    body = guard.git_run(["cat-file","-p","HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-003-catfile").decode()
    if f"tree {exp_tree}" not in body or f"parent {exp_parent}" not in body:
        fail(raw_root, "catfile parent/tree mismatch", 6)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-004-cand").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw_root, "pre-005-bare").decode()
    (raw_root / "pre-cand-showref.txt").write_text(cand_refs)
    (raw_root / "pre-bare-showref.txt").write_text(bare_refs)
    for br in ["refs/heads/weekly/2026-W34-v2-work","refs/heads/special/efficient-llm-2026-work"]:
        if f"{exp_head} {br}" not in cand_refs:
            fail(raw_root, f"candidate missing {br}", 6)
        if f"{exp_head} {br}" not in bare_refs:
            fail(raw_root, f"bare missing {br}", 6)
    for tr in ["refs/remotes/origin/weekly/2026-W34-v2-work","refs/remotes/origin/special/efficient-llm-2026-work"]:
        if tr not in cand_refs:
            fail(raw_root, f"tracking absent {tr}", 6)
        rp = guard.git_run(["rev-parse","--verify",tr], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-006-track").decode().strip()
        if rp != exp_head:
            fail(raw_root, f"tracking {tr} != snapshot", 6)
    if f"{exp_parent} refs/heads/retained-source/deaa" not in bare_refs:
        fail(raw_root, "bare retained-source/deaa mismatch", 6)
    cfg_txt = guard.git_run(["config","--local","--list"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-007-config").decode()
    if f"remote.origin.url={bare_path}" not in cfg_txt:
        fail(raw_root, "origin not absolute sibling bare", 6)
    (raw_root / "pre-config.txt").write_text(cfg_txt)
    cand_ls = guard.git_run(["ls-tree","-r","-z",exp_head], repo_root, env, cand_git, repo_root, 120, raw_root, "pre-008-lstree-cand")
    bare_ls = guard.git_run(["ls-tree","-r","-z",exp_head], repo_root, env, bare_path, None, 120, raw_root, "pre-009-lstree-bare")
    if cand_ls != bare_ls:
        fail(raw_root, "ls-tree cand!=bare", 6)
    entries = {}
    for e in cand_ls.split(b"\0"):
        if not e:
            continue
        meta, p = e.split(b"\t", 1)
        mode, typ, oid = meta.decode("ascii").split()
        if typ != "blob" or mode not in ("100644","100755"):
            fail(raw_root, "tree non-regular", 6)
        entries[p.decode("utf-8")] = (mode, oid)
    if len(entries) != exp_total or len(set(o for _,o in entries.values())) != exp_distinct:
        fail(raw_root, "tree total/distinct mismatch", 6)
    srcm = json.loads(pathlib.Path(plan["source_manifest"]).read_text())
    gitonly = json.loads((repo_root / plan["gitonly_rel"]).read_text())
    gitonly_map = {r["path"]: (r["mode"], r["oid"]) for r in gitonly["files"]}
    # SP carry immutable (from independent machine, verified above via file hashes vs plan)
    sp_bytes = (repo_root / plan["sp_state_rel"]).read_bytes()
    if guard.sha256_bytes(sp_bytes) != plan["sp_state_sha256"]:
        fail(raw_root, "SP State != carry pin", 7)
    for rel, shk in plan["sp_carry"].items():
        ap = repo_root / rel
        if not ap.is_file() or ap.is_symlink() or guard.sha256_file(ap) != shk:
            fail(raw_root, f"SP carry != pin {rel}", 7)
    # W34 pending pre + artifacts
    state_abs = repo_root / plan["state_rel"]
    pre_state_bytes = state_abs.read_bytes()
    if guard.sha256_bytes(pre_state_bytes) != plan["state_sha256"]:
        fail(raw_root, "W34 State != plan pin", 7)
    (raw_root / "pre-state-bytes.bin").write_bytes(pre_state_bytes)
    pre_state = json.loads(pre_state_bytes.decode("utf-8"))
    if pre_state.get("lifecycle_state") != "ARCHITECTURE_ESTABLISHED":
        fail(raw_root, "lifecycle != ESTABLISHED", 7)
    if pre_state.get("human_gates",{}).get("architecture_review") != "pending":
        fail(raw_root, "gate not pending", 7)
    if pre_state.get("human_gate_provenance",{}).get("architecture_review") is not None:
        fail(raw_root, "provenance not null", 7)
    if pre_state.get("target_gate") != "ARCHITECTURE_REVIEW" or pre_state.get("terminal_reason") != "HUMAN_GATE_REACHED":
        fail(raw_root, "target/terminal", 7)
    (raw_root / "pre-sp-state-bytes.bin").write_bytes(sp_bytes)
    exp_arts = plan["expected_artifacts"]
    pre_art_hash = {}
    for row in exp_arts:
        ap = repo_root / row["path"]
        if not ap.is_file() or ap.is_symlink():
            fail(raw_root, f"W34 artifact missing {row['path']}", 7)
        pre_art_hash[row["name"]] = guard.sha256_file(ap)
    (raw_root / "pre-artifacts.json").write_text(json.dumps({"hashes":pre_art_hash,"artifacts":exp_arts,"pre_state_sha256":guard.sha256_bytes(pre_state_bytes)}, indent=2, sort_keys=True)+"\n")
    for rel in [plan["approval_rel"], plan["snapshot_rel"], plan["record_rel"], plan["index_rel"]]:
        if os.path.lexists(repo_root / rel):
            fail(raw_root, f"W34 output present pre {rel}", 7)
    # full pre inventory: collect seen BEFORE skips inside walk below
    pre_inv = _walk_collect(repo_root, entries, srcm, plan, gitonly_map, raw_root, sp_bytes, pre_art_hash)
    (raw_root / "pre-inventory.json").write_text(json.dumps(pre_inv, indent=2, sort_keys=True)+"\n")
    if len(pre_inv) != 12307:
        fail(raw_root, f"pre seen {len(pre_inv)} != 12307", 6)
    absent = set(entries.keys()) - set(k for k in pre_inv.keys() if k in entries)
    if absent != set(gitonly_map.keys()):
        fail(raw_root, "absent != exact45", 6)
    _batchcheck(repo_root, cand_git, bare_path, entries, env, raw_root)
    actual_utc = utc_dashed()
    norm_utc(actual_utc)
    (raw_root / "real-UTC.txt").write_text(actual_utc+"\n")
    argv = ["python3","-m","scripts.survey_human_gate_v2","--repo-root",str(repo_root),
            "record-architecture-approval","--state",plan["state_rel"],
            "--expected-revision","1","--reviewed-by",plan["reviewed_by"],
            "--reviewed-at",actual_utc,"--review-reference",plan["review_reference_rel"],
            "--reviewed-commit-sha",plan["reviewed_commit_sha"]]
    for el in argv:
        if not isinstance(el, str):
            fail(raw_root, "argv element not string", 2)
    (raw_root / "real-argv.json").write_text(json.dumps(argv, indent=2)+"\n")
    r = guard.run_supervised(argv, repo_root, env, 1200, raw_root, "000-top-child", 5, new_session=True)
    (raw_root / "child-classification.json").write_text(json.dumps(
        {"exit":r["exit"],"timeout":r["timeout"],"killed":r["killed"],"pid":r["pid"],"pgid":r["pgid"],"wall_sec":r["wall"]}, indent=2)+"\n")
    post_ok = True
    post_err = ""
    try:
        _postcheck(plan, repo_root, bare_path, env, cand_git, entries, srcm, gitonly_map,
                   pre_state_bytes, pre_state, sp_bytes, pre_art_hash, exp_arts,
                   raw_root, cand_refs, bare_refs, cfg_txt, exp_head, actual_utc, pre_inv)
    except Exception as exc:
        post_ok = False
        post_err = f"{type(exc).__name__}: {exc}"
        try: (raw_root / "post-observation-failure.txt").write_text(post_err+"\n")
        except Exception: pass
    if r["timeout"] or r["exit"] != 0:
        print(f"child failed timeout={r['timeout']} exit={r['exit']} post_ok={post_ok} STOP (not promoted)", file=sys.stderr)
        sys.exit(10 if r["timeout"] else r["exit"] if isinstance(r["exit"], int) and r["exit"] != 0 else 10)
    if not post_ok:
        print(f"postcheck failed after child0 (fail-closed, no rerun) {post_err} STOP", file=sys.stderr)
        sys.exit(8)
    print(json.dumps({"issue":ISSUE,"child_exit":r["exit"],"pid":r["pid"],"pgid":r["pgid"],"post_ok":True}))
    (raw_root / "UTC-end.txt").write_text(guard.utc_now()+"\n")

def _walk_collect(repo_root, entries, srcm, plan, gitonly_map, raw_root, sp_bytes, pre_art_hash):
    sp_state_rel = plan["sp_state_rel"]
    sp_carry = dict(plan["sp_carry"])
    memo_rel = plan["memo_rel"]
    sp_state_sha = plan["sp_state_sha256"]
    found = {}
    for dirpath, dirnames, filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames:
            dirnames.remove(".git")
        for d in list(dirnames):
            full = pathlib.Path(dirpath) / d
            if full.is_symlink() or (os.path.lexists(full) and not full.is_dir()):
                fail(raw_root, f"alias dir {full.relative_to(repo_root)}", 6)
        for fn in filenames:
            full = pathlib.Path(dirpath) / fn
            rel = full.relative_to(repo_root).as_posix()
            if full.is_symlink() or (os.path.lexists(full) and not full.is_file()):
                fail(raw_root, f"alias file {rel}", 6)
            st = full.stat()
            if not stat.S_ISREG(st.st_mode):
                fail(raw_root, f"non-regular {rel}", 6)
            data = full.read_bytes()
            phys = oct(st.st_mode & 0o777)
            if rel == memo_rel:
                if guard.sha256_bytes(data) != plan["memo_sha256"]:
                    fail(raw_root, "memo bytes != plan", 6)
                found[rel] = {"sha256":guard.sha256_bytes(data),"git_mode":"extra","phys":phys}
                continue
            if rel == sp_state_rel:
                if guard.sha256_bytes(data) != sp_state_sha:
                    fail(raw_root, "SP State != carry pin", 6)
                found[rel] = {"sha256":guard.sha256_bytes(data),"git_mode":entries[rel][0],"phys":phys}
                continue
            if rel in sp_carry:
                if guard.sha256_bytes(data) != sp_carry[rel]:
                    fail(raw_root, f"SP carry != pin {rel}", 6)
                found[rel] = {"sha256":guard.sha256_bytes(data),"git_mode":"extra-carry","phys":phys}
                continue
            if rel not in entries:
                fail(raw_root, f"extra file {rel}", 6)
            expmode, expoid = entries[rel]
            if guard.git_blob_oid(data) != expoid:
                fail(raw_root, f"working != tree {rel}", 6)
            if rel in srcm["files"]:
                srow = srcm["files"][rel]
                if len(data) != srow["bytes"] or guard.sha256_bytes(data) != srow["sha256"]:
                    fail(raw_root, f"src bytes/sha {rel}", 6)
                if expmode != srow["git_mode"] or phys != srow["physical_mode"]:
                    fail(raw_root, f"src mode {rel}", 6)
            else:
                is_exec = (st.st_mode & 0o111) != 0
                if is_exec != (expmode == "100755"):
                    fail(raw_root, f"nonsource exec-bit {rel}", 6)
            found[rel] = {"sha256":guard.sha256_bytes(data),"git_mode":expmode,"phys":phys}
    return found

def _batchcheck(repo_root, cand_git, bare_path, entries, env, raw_root):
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
        (raw_root / f"pre-batch-{label}-exit.txt").write_text(str(ec)+"\n")
        if ec != 0:
            fail(raw_root, f"batch {label} exit {ec}", 6)

def _postcheck(plan, repo_root, bare_path, env, cand_git, entries, srcm, gitonly_map,
               pre_state_bytes, pre_state, sp_bytes, pre_art_hash, exp_arts,
               raw_root, pre_cand_refs, pre_bare_refs, pre_cfg, pre_head, actual_utc, pre_inv):
    head = guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "post-001-HEAD").decode().strip()
    if head != pre_head:
        fail(raw_root, "HEAD moved post", 8)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw_root, "post-002-cand").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw_root, "post-003-bare").decode()
    if cand_refs != pre_cand_refs or bare_refs != pre_bare_refs:
        fail(raw_root, "refs moved post", 8)
    cfg_txt = guard.git_run(["config","--local","--list"], repo_root, env, cand_git, repo_root, 60, raw_root, "post-004-config").decode()
    if cfg_txt != pre_cfg:
        fail(raw_root, "config changed post", 8)
    post = json.loads((repo_root / plan["state_rel"]).read_bytes().decode("utf-8"))
    if set(pre_state.keys()) != set(post.keys()):
        fail(raw_root, "State top keys changed", 8)
    changed = [k for k in pre_state if json.dumps(pre_state[k],sort_keys=True) != json.dumps(post.get(k),sort_keys=True)]
    if set(changed) != {"human_gates","human_gate_provenance","next_action","terminal_reason"}:
        fail(raw_root, f"State changed {changed} != 4 allowed", 8)
    if post["human_gates"].get("architecture_review") != "approved" or post["human_gates"].get("publication_preview") != "pending":
        fail(raw_root, "gate preview changed", 8)
    prov = post["human_gate_provenance"].get("architecture_review")
    if not isinstance(prov, dict) or set(prov) != {"path","sha256"} or prov["path"] != plan["approval_rel"]:
        fail(raw_root, "provenance shape/path", 8)
    if post["human_gate_provenance"].get("publication_preview") is not None:
        fail(raw_root, "preview provenance changed", 8)
    if post.get("next_action") != "stage:drafting-synthesis" or post.get("terminal_reason") is not None:
        fail(raw_root, "next/terminal", 8)
    for k in ["lifecycle_state","target_gate","history","profile","contract","implementation","machine_checkpoints","checkpoint_provenance","legacy_compatibility","exception_gate","schema_version","issue_id","research_profile","publication_profile"]:
        if k in pre_state and json.dumps(pre_state[k],sort_keys=True) != json.dumps(post.get(k),sort_keys=True):
            fail(raw_root, f"State forbidden change {k}", 8)
    if post.get("target_gate") != "ARCHITECTURE_REVIEW" or len(post.get("history",[])) != 6:
        fail(raw_root, "target/history", 8)
    for rel in [plan["approval_rel"], plan["snapshot_rel"], plan["record_rel"], plan["index_rel"]]:
        ap = repo_root / rel
        if not ap.is_file() or ap.is_symlink():
            fail(raw_root, f"output missing post {rel}", 8)
    appr_bytes = (repo_root / plan["approval_rel"]).read_bytes()
    snap_bytes = (repo_root / plan["snapshot_rel"]).read_bytes()
    if appr_bytes != snap_bytes:
        fail(raw_root, "canonical != snapshot", 8)
    appr = json.loads(appr_bytes.decode("utf-8"))
    rec = json.loads((repo_root / plan["record_rel"]).read_text())
    idx = json.loads((repo_root / plan["index_rel"]).read_text())
    for obj, nm in [(appr,"approval"),(rec,"record"),(idx,"index")]:
        if obj.get("issue_id") != ISSUE or obj.get("issue_id") != plan["issue_id"]:
            fail(raw_root, f"{nm} issue_id != plan issue", 8)
    for k in ["architecture_sha256","architecture_review_summary_sha256","architecture_review_attention_sha256","reviewed_by","reviewed_at","review_reference"]:
        if k not in appr:
            fail(raw_root, f"approval missing {k}", 8)
    if appr.get("gate") != "ARCHITECTURE_REVIEW" or appr.get("decision") != "APPROVED":
        fail(raw_root, "approval gate/decision", 8)
    if appr.get("reviewed_by") != plan["reviewed_by"] or appr.get("review_reference") != plan["review_reference_rel"]:
        fail(raw_root, "approval by/ref", 8)
    if norm_utc(appr.get("reviewed_at")) != norm_utc(actual_utc):
        fail(raw_root, "approval time != actual UTC", 8)
    name_to_key = {"issue-architecture":"architecture_sha256","architecture-review-summary":"architecture_review_summary_sha256","architecture-review-attention":"architecture_review_attention_sha256"}
    for row in exp_arts:
        if appr.get(name_to_key[row["name"]]) != pre_art_hash.get(row["name"]):
            fail(raw_root, f"approval hash != pre {row['name']}", 8)
    if prov["sha256"] != guard.sha256_bytes(appr_bytes):
        fail(raw_root, "provenance SHA != canonical", 8)
    if rec.get("gate") != "ARCHITECTURE_REVIEW" or rec.get("revision") != 1 or rec.get("decision") != "APPROVED":
        fail(raw_root, "record gate/rev/decision", 8)
    if rec.get("reviewed_repository_commit_sha") != plan["reviewed_commit_sha"]:
        fail(raw_root, "record commit != 2454", 8)
    if rec.get("requested_changes") is not None or rec.get("regeneration_boundary") is not None:
        fail(raw_root, "record nulls", 8)
    if rec.get("reviewed_by") != plan["reviewed_by"] or rec.get("review_reference") != plan["review_reference_rel"]:
        fail(raw_root, "record by/ref", 8)
    if norm_utc(rec.get("reviewed_at")) != norm_utc(actual_utc):
        fail(raw_root, "record time != actual UTC", 8)
    arts = rec.get("reviewed_artifacts")
    if not isinstance(arts, list) or len(arts) != 3:
        fail(raw_root, "record artifacts != 3", 8)
    for i, row in enumerate(arts):
        exp = exp_arts[i]
        if row["name"] != exp["name"] or row["path"] != exp["path"] or row["sha256"] != pre_art_hash.get(row["name"]):
            fail(raw_root, f"artifact != pre {i}", 8)
    if rec.get("reviewed_state") != {"path":plan["state_rel"],"sha256":guard.sha256_bytes(pre_state_bytes)}:
        fail(raw_root, "record reviewed_state != pre", 8)
    if rec.get("approval") != {"path":plan["snapshot_rel"],"sha256":guard.sha256_bytes(snap_bytes)}:
        fail(raw_root, "record approval != snapshot", 8)
    if set(idx.keys()) != {"schema_version","issue_id","reviews"} or len(idx["reviews"]) != 1:
        fail(raw_root, "index shape", 8)
    irow = idx["reviews"][0]
    if irow.get("gate") != "ARCHITECTURE_REVIEW" or irow.get("revision") != 1 or irow.get("decision") != "APPROVED":
        fail(raw_root, "index gate/rev/decision", 8)
    if irow["record"] != {"path":plan["record_rel"],"sha256":guard.sha256_file(repo_root / plan["record_rel"])}:
        fail(raw_root, "index record binding", 8)
    # SP immutable post
    if guard.sha256_bytes((repo_root / plan["sp_state_rel"]).read_bytes()) != guard.sha256_bytes(sp_bytes):
        fail(raw_root, "SP State changed post", 8)
    for rel in plan["sp_carry"].keys():
        if guard.sha256_file(repo_root / rel) != plan["sp_carry"][rel]:
            fail(raw_root, f"SP carry changed post {rel}", 8)
    # corrected full post walk: seen BEFORE skips, vs pre-set + 4 new
    seen = set()
    cur_data = {}
    cur_mode = {}
    for dirpath, dirnames, filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames:
            dirnames.remove(".git")
        for d in list(dirnames):
            full = pathlib.Path(dirpath) / d
            if full.is_symlink() or (os.path.lexists(full) and not full.is_dir()):
                fail(raw_root, f"alias dir post {full.relative_to(repo_root)}", 8)
        for fn in filenames:
            full = pathlib.Path(dirpath) / fn
            rel = full.relative_to(repo_root).as_posix()
            if full.is_symlink() or (os.path.lexists(full) and not full.is_file()):
                fail(raw_root, f"alias file post {rel}", 8)
            st = full.stat()
            if not stat.S_ISREG(st.st_mode):
                fail(raw_root, f"non-regular post {rel}", 8)
            seen.add(rel)
            data = full.read_bytes()
            cur_data[rel] = data
            cur_mode[rel] = oct(st.st_mode & 0o777)
    allowed_new = {plan["approval_rel"], plan["snapshot_rel"], plan["record_rel"], plan["index_rel"]}
    allowed_changed = {plan["state_rel"]}
    pre_set = set(pre_inv.keys())
    if seen != (pre_set | allowed_new):
        fail(raw_root, f"seen != pre-set+4new (seen={len(seen)} pre={len(pre_set)} new=4)", 8)
    if plan["memo_rel"] not in seen or guard.sha256_bytes(cur_data[plan["memo_rel"]]) != plan["memo_sha256"]:
        fail(raw_root, "memo absent/hash", 8)
    seen_tree = seen & set(entries.keys())
    # entries includes SP State (tree pending OID) but working SP State is approved override;
    # seen_tree still contains SP State path, so absent = entries - seen_tree must be gitonly
    gitonly = json.loads((repo_root / plan["gitonly_rel"]).read_text())
    gitonly_map = {r["path"]: (r["mode"], r["oid"]) for r in gitonly["files"]}
    for pth in gitonly_map.keys():
        if os.path.lexists(repo_root / pth):
            fail(raw_root, f"gitonly present {pth}", 8)
    if set(entries.keys()) - seen_tree != set(gitonly_map.keys()):
        fail(raw_root, "absent != exact45", 8)
    for rel in seen:
        if rel in allowed_new or rel in allowed_changed:
            continue
        if rel == plan["memo_rel"]:
            continue
        if rel == plan["sp_state_rel"]:
            if guard.sha256_bytes(cur_data[rel]) != plan["sp_state_sha256"]:
                fail(raw_root, "SP State drift", 8)
            continue
        if rel in plan["sp_carry"]:
            if guard.sha256_bytes(cur_data[rel]) != plan["sp_carry"][rel]:
                fail(raw_root, f"SP carry drift {rel}", 8)
            continue
        if rel not in pre_inv:
            fail(raw_root, f"seen not in pre {rel}", 8)
        expmode, expoid = entries.get(rel, (None, None))
        data = cur_data[rel]
        if rel in entries:
            if guard.git_blob_oid(data) != expoid:
                fail(raw_root, f"byte changed {rel}", 8)
        pre = pre_inv[rel]
        if pre["sha256"] != guard.sha256_bytes(data):
            fail(raw_root, f"drift vs pre {rel}", 8)

if __name__ == "__main__":
    main()
