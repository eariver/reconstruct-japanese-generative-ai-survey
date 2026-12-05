#!/usr/bin/env python3
"""Validate-state readback SP then W34 on retained result HEAD. Read-only, no replay.
Uses prior reviewed content_guard.run_supervised with SHA verified BEFORE import.
1200s owned PG TERM5/KILL/reap, cwd=candidate, PYTHONPATH=candidate, bytecode off,
Git env scrub + lazy-fetch/no-system/global-devnull. Before/after APPROVED checks.
Raw outside candidate, unique marker per child. SP first, W34 only if SP success.
"""
import argparse, hashlib, json, os, pathlib, stat, subprocess, sys, time, datetime

def _plan_arg():
    ap=argparse.ArgumentParser(add_help=False)
    ap.add_argument("--plan", required=True)
    a,_=ap.parse_known_args()
    return pathlib.Path(a.plan).resolve()

_pp=_plan_arg()
_pe=json.loads(_pp.read_text())
_gp=pathlib.Path(_pe["guard_path"])
_h=hashlib.sha256()
with open(_gp,"rb") as f:
    for c in iter(lambda: f.read(1048576), b""): _h.update(c)
if _h.hexdigest()!=_pe["guard_sha256"] or (_pe.get("guard_bytes") is not None and _gp.stat().st_size!=_pe["guard_bytes"]):
    print(f"guard SHA/bytes != plan STOP {_gp}", file=sys.stderr); sys.exit(2)
sys.path.insert(0, str(_gp.parent))
import content_guard as guard

def fail(raw,msg,code=1):
    try: (raw/"failure.txt").write_text(msg+"\n")
    except: pass
    print(f"FAIL: {msg}", file=sys.stderr); sys.exit(code)

def scrub(repo_root):
    e=dict(os.environ)
    for k in list(e.keys()):
        if k.startswith("GIT_") or k in ("PYTHONPATH","PYTHONHOME","PYTHONSTARTUP","PYTHONSAFEPATH","__PYVENV_LAUNCHER__"):
            del e[k]
    e.update({"GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1","PYTHONPATH":str(repo_root)})
    return e

def sha256_bytes(b): return hashlib.sha256(b).hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--raw-dir", required=True)
    ap.add_argument("--issue", required=True)
    ap.add_argument("--state-rel", required=True)
    a=ap.parse_args()
    plan=json.loads(pathlib.Path(a.plan).resolve().read_text())
    raw=pathlib.Path(a.raw_dir)
    if raw.exists():
        print(f"RAW exists STOP {raw}", file=sys.stderr); sys.exit(2)
    raw.mkdir(parents=True, exist_ok=False)
    # unique immutable marker
    marker=f"validate-{a.issue} pid={os.getpid()} utc={datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')}\n"
    (raw/"exclusive-marker.txt").write_text(marker)
    repo_root=pathlib.Path(plan["repo_root"])
    bare_path=pathlib.Path(plan["bare_path"])
    result_sha=pathlib.Path("/tmp/opencode/result-sha.txt").read_text().strip()
    result_tree=pathlib.Path("/tmp/opencode/result-tree.txt").read_text().strip()
    # load machine for expected 11
    machine=json.loads(pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/notes/rephase-1-architecture-approval-20261205/independent-both-approval-review-machine.json").read_text())
    ret=machine["retention_footprint_11"]
    exp={}
    def parse(s):
        parts=s.split()
        return parts[0], int(parts[1]), parts[2]
    for v in ret["modified_2"].values():
        p,b,h=parse(v); exp[p]=(b,h)
    for v in ret["added_9"]["sp_gates_4"]:
        p,b,h=parse(v); exp[p]=(b,h)
    for v in ret["added_9"]["w34_gates_4"]:
        p,b,h=parse(v); exp[p]=(b,h)
    p,b,h=parse(ret["added_9"]["memo"]); exp[p]=(b,h)
    # before checks: HEAD==result, tree count, physical, gitonly, source776, APPROVED, refs, config
    env=scrub(repo_root)
    cand_git=repo_root/".git"
    # HEAD
    head=guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw, "pre-001-HEAD").decode().strip()
    if head!=result_sha:
        fail(raw, f"HEAD {head} != result {result_sha}")
    tree=guard.git_run(["rev-parse","--verify","HEAD^{tree}"], repo_root, env, cand_git, repo_root, 60, raw, "pre-002-tree").decode().strip()
    if tree!=result_tree:
        fail(raw, f"tree {tree} != result {result_tree}")
    # ls-tree count
    cand_ls=guard.git_run(["ls-tree","-r","-z",result_sha], repo_root, env, cand_git, repo_root, 120, raw, "pre-003-lstree-cand")
    bare_ls=guard.git_run(["ls-tree","-r","-z",result_sha], repo_root, env, bare_path, None, 120, raw, "pre-004-lstree-bare")
    if cand_ls!=bare_ls:
        fail(raw, "ls-tree cand!=bare")
    entries={}
    for e in cand_ls.split(b"\0"):
        if not e: continue
        meta,p=e.split(b"\t",1); mode,typ,oid=meta.decode().split()
        entries[p.decode()]=(mode,oid)
    if len(entries)!=12356:
        fail(raw, f"tree_total {len(entries)} !=12356")
    if len(set(o for _,o in entries.values()))!=4157:
        fail(raw, "distinct !=4157")
    # refs at new
    cand_refs=guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw, "pre-005-candrefs").decode()
    bare_refs=guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw, "pre-006-barerefs").decode()
    for br in ["refs/heads/weekly/2026-W34-v2-work","refs/heads/special/efficient-llm-2026-work"]:
        if f"{result_sha} {br}" not in cand_refs:
            fail(raw, f"cand {br} != result")
        if f"{result_sha} {br}" not in bare_refs:
            fail(raw, f"bare {br} != result")
    for tr in ["refs/remotes/origin/weekly/2026-W34-v2-work","refs/remotes/origin/special/efficient-llm-2026-work"]:
        if tr not in cand_refs:
            fail(raw, f"tracking absent {tr}")
        rp=guard.git_run(["rev-parse","--verify",tr], repo_root, env, cand_git, repo_root, 60, raw, f"pre-007-track-{tr.split('/')[-1]}").decode().strip()
        if rp!=result_sha:
            fail(raw, f"tracking {tr} != result")
    cfg_txt=guard.git_run(["config","--local","--list"], repo_root, env, cand_git, repo_root, 60, raw, "pre-008-config").decode()
    if f"remote.origin.url={bare_path}" not in cfg_txt:
        fail(raw, "origin not sibling bare")
    # gitonly 45 absent
    gitonly=json.loads((repo_root/plan["gitonly_rel"]).read_text())
    gmap={r["path"]:(r["mode"],r["oid"]) for r in gitonly["files"]}
    for p,(m,o) in gmap.items():
        if p not in entries or entries[p]!=(m,o):
            fail(raw, f"gitonly/tree mismatch {p}")
        if os.path.lexists(repo_root/p):
            fail(raw, f"gitonly present {p}")
    # physical 12311
    found={}
    for dirpath,dirnames,filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames: dirnames.remove(".git")
        for d in list(dirnames):
            full=pathlib.Path(dirpath)/d
            if full.is_symlink() or (os.path.lexists(full) and not full.is_dir()):
                fail(raw, f"alias dir {full.relative_to(repo_root)}")
        for fn in filenames:
            full=pathlib.Path(dirpath)/fn
            rel=full.relative_to(repo_root).as_posix()
            if full.is_symlink() or (os.path.lexists(full) and not full.is_file()):
                fail(raw, f"alias file {rel}")
            st=full.stat()
            if not stat.S_ISREG(st.st_mode):
                fail(raw, f"non-regular {rel}")
            data=full.read_bytes()
            found[rel]=data
    if len(found)!=12311:
        fail(raw, f"physical {len(found)} !=12311")
    # 11 bytes match machine + committed blob
    for rel,(eb,eh) in exp.items():
        if rel not in found:
            fail(raw, f"expected 11 missing working {rel}")
        if len(found[rel])!=eb or sha256_bytes(found[rel])!=eh:
            fail(raw, f"expected 11 bytes/sha {rel}")
        if guard.git_blob_oid(found[rel])!=entries[rel][1]:
            fail(raw, f"expected 11 blob {rel}")
    # source776 exact
    srcm=json.loads(pathlib.Path(plan["source_manifest"]).read_text())
    if srcm.get("intended_files")!=776 or len(srcm.get("files",{}))!=776:
        fail(raw, "manifest 776 shape")
    for rel,srow in srcm["files"].items():
        if rel not in found:
            fail(raw, f"src missing {rel}")
        if len(found[rel])!=srow["bytes"] or sha256_bytes(found[rel])!=srow["sha256"]:
            fail(raw, f"src bytes/sha {rel}")
    # States APPROVED (both, since retention has both approved)
    for srel in ["sources/SP-efficient-llm-2026/production-state.json","sources/2026-W34/production-state.json"]:
        st=json.loads(found[srel].decode())
        if st.get("lifecycle_state")!="ARCHITECTURE_ESTABLISHED":
            fail(raw, f"{srel} lifecycle")
        if st.get("human_gates",{}).get("architecture_review")!="approved":
            fail(raw, f"{srel} not approved")
        if st.get("next_action")!="stage:drafting-synthesis" or st.get("terminal_reason") is not None or st.get("target_gate")!="ARCHITECTURE_REVIEW" or len(st.get("history",[]))!=6:
            fail(raw, f"{srel} control/history")
    # save before State bytes for after comparison
    before_state_bytes={s:(repo_root/s).read_bytes() for s in ["sources/SP-efficient-llm-2026/production-state.json","sources/2026-W34/production-state.json"]}
    before_gate={rel:found[rel] for rel in exp.keys()}
    (raw/"before-head.txt").write_text(head+"\n")
    (raw/"before-tree.txt").write_text(tree+"\n")
    # child: exact CLI from parser: python3 -m scripts.survey_agent_control_v2 --repo-root ABS validate-state --state <canonical rel>
    argv=["python3","-m","scripts.survey_agent_control_v2","--repo-root",str(repo_root),"validate-state","--state",a.state_rel]
    (raw/"real-argv.json").write_text(json.dumps(argv,indent=2)+"\n")
    r=guard.run_supervised(argv, repo_root, env, 1200, raw, "000-top-child", 5, new_session=True)
    # check child success: exit 0, no timeout/killed, stdout JSON valid True
    if r["timeout"] or r["killed"]:
        fail(raw, f"child timeout/killed timeout={r['timeout']} killed={r['killed']}")
    if r["exit"]!=0:
        fail(raw, f"child exit {r['exit']} stderr={r['stderr'][:2000]!r}")
    try:
        outj=json.loads(r["stdout"].decode())
    except Exception as e:
        fail(raw, f"child stdout not JSON {e} stdout={r['stdout'][:2000]!r}")
    if outj.get("valid") is not True:
        fail(raw, f"child valid != True {outj}")
    if outj.get("state")!=a.state_rel:
        fail(raw, f"child state {outj.get('state')} != {a.state_rel}")
    if outj.get("lifecycle_state")!="ARCHITECTURE_ESTABLISHED" or outj.get("next_action")!="stage:drafting-synthesis" or outj.get("terminal_reason") is not None:
        fail(raw, f"child lifecycle/next/terminal {outj}")
    # after checks: HEAD/refs/config unchanged, content set unchanged, no mutation
    head2=guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw, "post-001-HEAD").decode().strip()
    if head2!=result_sha:
        fail(raw, "HEAD moved post")
    cand_refs2=guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw, "post-002-candrefs").decode()
    bare_refs2=guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw, "post-003-barerefs").decode()
    if cand_refs2!=cand_refs or bare_refs2!=bare_refs:
        fail(raw, "refs moved post")
    cfg2=guard.git_run(["config","--local","--list"], repo_root, env, cand_git, repo_root, 60, raw, "post-004-config").decode()
    if cfg2!=cfg_txt:
        fail(raw, "config changed post")
    for s,before in before_state_bytes.items():
        after=(repo_root/s).read_bytes()
        if after!=before:
            fail(raw, f"State mutated post {s}")
    for rel,before in before_gate.items():
        after=(repo_root/rel).read_bytes()
        if after!=before:
            fail(raw, f"Gate/memo mutated post {rel}")
    # physical still 12311, gitonly still absent
    found2=[]
    for dirpath,dirnames,filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames: dirnames.remove(".git")
        for fn in filenames:
            found2.append((pathlib.Path(dirpath)/fn).relative_to(repo_root).as_posix())
    if len(found2)!=12311:
        fail(raw, f"post physical {len(found2)} !=12311")
    for p in gmap.keys():
        if os.path.lexists(repo_root/p):
            fail(raw, f"post gitonly present {p}")
    (raw/"summary.json").write_text(json.dumps({"issue":a.issue,"state":a.state_rel,"head":head,"valid":True,"exit":0,"wall":r["wall"],"pid":r["pid"],"pgid":r["pgid"]},indent=2)+"\n")
    print(json.dumps({"issue":a.issue,"valid":True,"head":head}))

if __name__=="__main__":
    main()
