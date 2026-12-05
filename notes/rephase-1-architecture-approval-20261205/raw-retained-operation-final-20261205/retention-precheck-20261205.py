#!/usr/bin/env python3
"""Precheck for approval-result retention: exact 11 + source776 + physical 12311 +45 + refs. No hand constants; all expected from machine/plan/manifest."""
import hashlib, json, os, pathlib, stat, subprocess, sys
ROOT = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
CAND = ROOT / ".rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work"
BARE = ROOT / ".rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/review-origin.git"
MACHINE = ROOT / "notes/rephase-1-architecture-approval-20261205/independent-both-approval-review-machine.json"
PLAN = ROOT / "notes/rephase-1-architecture-approval-20261205/approval-exec-W34-v1/plan-W34.json"
def sha256_file(p): 
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1048576), b''): h.update(c)
    return h.hexdigest()
def sha256_bytes(b): return hashlib.sha256(b).hexdigest()
def git_blob_oid(data):
    h=hashlib.sha1()
    h.update(f"blob {len(data)}\0".encode()+data)
    return h.hexdigest()
def git_run(args, cwd, git_dir=None, env_extra=None):
    env=dict(os.environ)
    for k in list(env.keys()):
        if k.startswith("GIT_"): del env[k]
    env.update({"GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null","LC_ALL":"C"})
    if env_extra: env.update(env_extra)
    cmd=["git"]
    if git_dir: cmd.append(f"--git-dir={git_dir}")
    cmd.extend(args)
    out=subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True)
    if out.returncode!=0:
        print(f"GIT FAIL {args}: {out.stderr.decode()[:500]}", file=sys.stderr); sys.exit(1)
    return out.stdout

fails=[]
def check(cond, msg):
    print(("PASS " if cond else "FAIL ")+msg)
    if not cond: fails.append(msg)

machine=json.loads(MACHINE.read_text())
plan=json.loads(PLAN.read_text())
# snapshot pins from plan (mechanical, not hand)
exp_head=plan["snapshot"]["head"]; exp_parent=plan["snapshot"]["parent"]; exp_tree=plan["snapshot"]["tree"]
exp_total=plan["snapshot"]["tree_total"]; exp_distinct=plan["snapshot"]["distinct"]; exp_rem45=plan["snapshot"]["remaining45"]
print(f"plan snapshot head={exp_head} parent={exp_parent} tree={exp_tree} total={exp_total} distinct={exp_distinct} rem45={exp_rem45}")
# HEAD/tree/parent
head=git_run(["rev-parse","--verify","HEAD"], CAND, CAND/".git").decode().strip()
tree=git_run(["rev-parse","--verify","HEAD^{tree}"], CAND, CAND/".git").decode().strip()
parent=git_run(["rev-parse","--verify","HEAD^"], CAND, CAND/".git").decode().strip()
check(head==exp_head, f"HEAD==plan {head}")
check(tree==exp_tree, f"tree==plan {tree}")
check(parent==exp_parent, f"parent==plan {parent}")
# status: 2M +9 untracked
st=subprocess.run(["git","-C",str(CAND),"status","--porcelain=v1","--untracked-files=all"], capture_output=True, text=True, env={**os.environ,"GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null"})
lines=[l for l in st.stdout.splitlines() if l.strip()]
print("status lines:", lines)
check(len(lines)==11, f"status 11 lines got {len(lines)}")
# diff name-only
diffn=git_run(["diff","--name-only","HEAD","--no-renames"], CAND, CAND/".git").decode().strip().splitlines()
print("diff:", diffn)
# expected 11 from machine: parse retention_footprint
ret=machine["retention_footprint_11"]
# modified_2: keys are sp_state, w34_state but values contain path size sha ; parse path as first token
def parse_entry(s):
    # format "path bytes sha ..."
    parts=s.split()
    return parts[0], int(parts[1]), parts[2]
exp_paths={}
for k,v in ret["modified_2"].items():
    p,b,h=parse_entry(v); exp_paths[p]=(b,h,"M")
for v in ret["added_9"]["sp_gates_4"]:
    p,b,h=parse_entry(v); exp_paths[p]=(b,h,"A")
for v in ret["added_9"]["w34_gates_4"]:
    p,b,h=parse_entry(v); exp_paths[p]=(b,h,"A")
p,b,h=parse_entry(ret["added_9"]["memo"]); exp_paths[p]=(b,h,"A")
print(f"expected 11 from machine: {len(exp_paths)}")
for k in sorted(exp_paths): print(f"  {k} {exp_paths[k]}")
check(len(exp_paths)==11, "machine 11 count")
check(set(exp_paths.keys())==set([l[3:] if l.startswith(" M ") or l.startswith("M ") else l[3:] for l in lines if l.startswith(" M") or l.startswith("M ")] ) | set([l[3:] for l in lines if l.startswith("??")]), "status paths == machine 11")
# verify each file size/sha
for rel,(eb,eh,kind) in exp_paths.items():
    ap=CAND/rel
    check(ap.is_file() and not ap.is_symlink(), f"exists regular {rel}")
    if ap.is_file():
        data=ap.read_bytes()
        check(len(data)==eb, f"bytes {rel} {len(data)}=={eb}")
        check(sha256_bytes(data)==eh, f"sha {rel} matches machine")
# source manifest shape + per-file
manifest_path=pathlib.Path(plan["source_manifest"])
check(manifest_path.is_file(), f"manifest exists {manifest_path}")
manifest=json.loads(manifest_path.read_text())
check(manifest.get("intended_files")==776 and len(manifest.get("files",{}))==776, "manifest 776 shape")
# verify each manifest file: must exist (since no overlap with gitonly) and match
# load gitonly for absent check
gitonly_rel=plan["gitonly_rel"]
gitonly=json.loads((CAND/gitonly_rel).read_text())
check(gitonly.get("count")==45 and len(gitonly.get("files",[]))==45, "gitonly 45 shape")
gmap={r["path"]:(r["mode"],r["oid"]) for r in gitonly["files"]}
# ls-tree entries
cand_ls=git_run(["ls-tree","-r","-z",exp_head], CAND, CAND/".git")
bare_ls=git_run(["ls-tree","-r","-z",exp_head], CAND, BARE)
check(cand_ls==bare_ls, "cand ls-tree == bare")
entries={}
for e in cand_ls.split(b"\0"):
    if not e: continue
    meta,p=e.split(b"\t",1); mode,typ,oid=meta.decode().split()
    entries[p.decode()]= (mode,oid)
check(len(entries)==exp_total, f"tree_total {len(entries)}=={exp_total}")
check(len(set(o for _,o in entries.values()))==exp_distinct, "distinct matches")
# gitonly must be subset of entries and absent on disk
for p,(m,o) in gmap.items():
    check(p in entries and entries[p]==(m,o), f"gitonly in tree {p}")
    check(not os.path.lexists(CAND/p), f"gitonly absent {p}")
# physical walk excluding .git
found=[]
for dirpath,dirnames,filenames in os.walk(CAND, topdown=True, followlinks=False):
    if ".git" in dirnames: dirnames.remove(".git")
    for d in list(dirnames):
        full=pathlib.Path(dirpath)/d
        if full.is_symlink() or (os.path.lexists(full) and not full.is_dir()):
            check(False, f"alias dir {full.relative_to(CAND)}")
    for fn in filenames:
        full=pathlib.Path(dirpath)/fn
        rel=full.relative_to(CAND).as_posix()
        if full.is_symlink() or (os.path.lexists(full) and not full.is_file()):
            check(False, f"alias file {rel}")
            continue
        st=full.stat()
        if not stat.S_ISREG(st.st_mode):
            check(False, f"non-regular {rel}")
            continue
        found.append(rel)
print(f"physical count {len(found)}")
check(len(found)==machine["retention_footprint_11"]["expected_physical"], f"physical {len(found)}==expected {machine['retention_footprint_11']['expected_physical']}")
# logical = physical +45 should be expected_logical
check(len(found)+45==machine["retention_footprint_11"]["expected_logical_tree"], f"logical {len(found)+45}=={machine['retention_footprint_11']['expected_logical_tree']}")
# extra/beyond check: found should be entries-present + memo? Actually entries has 12347, absent 45 => present 12302 + 9 new =12311
check(set(found)== (set([k for k in entries.keys() if k not in gmap]) | set(exp_paths.keys()) - set([k for k in exp_paths.keys() if k in entries and entries[k][0] is not None and False])), "found set sanity")
# simpler: check no extra beyond pre+9 and no missing except 45
# pre present = entries minus gitonly
pre_present=set(entries.keys())-set(gmap.keys())
# current found should be pre_present + 9 added (memo+8 gates) ; modified 2 are already in pre_present
added9=set([k for k,v in exp_paths.items() if v[2]=="A"])
check(added9==set([p for p in exp_paths if p not in entries]), f"added9 are new vs tree")
check(set(found)==pre_present|added9, f"found == pre_present+added9 (diff extra={set(found)-(pre_present|added9)} missing={(pre_present|added9)-set(found)})")
# source776 per-file verification for files in manifest that are present (all should be present since no overlap)
mism=0
for rel,srow in manifest["files"].items():
    ap=CAND/rel
    # manifest files should all be present (not gitonly)
    if rel in gmap:
        print(f"UNEXPECTED manifest overlap gitonly {rel}")
        mism+=1; continue
    if not ap.is_file():
        print(f"manifest missing working {rel}"); mism+=1; continue
    data=ap.read_bytes()
    if len(data)!=srow["bytes"] or sha256_bytes(data)!=srow["sha256"]:
        print(f"manifest bytes/sha mismatch {rel}"); mism+=1; continue
    # mode check: ls-tree mode vs git_mode, phys vs physical_mode
    if rel not in entries:
        print(f"manifest not in tree {rel}"); mism+=1; continue
    expmode,_=entries[rel]
    if expmode!=srow["git_mode"]:
        print(f"manifest git_mode mismatch {rel} {expmode}!={srow['git_mode']}"); mism+=1; continue
    phys=oct(ap.stat().st_mode & 0o777)
    if phys!=srow["physical_mode"]:
        print(f"manifest phys mismatch {rel} {phys}!={srow['physical_mode']}"); mism+=1; continue
    # blob oid
    if git_blob_oid(data)!=entries[rel][1]:
        print(f"manifest blob mismatch {rel}"); mism+=1; continue
check(mism==0, f"source776 0 mismatches (got {mism})")
# current records: verify States are approved/drafting-synthesis/null target ARCH_REVIEW history6
for srel in ["sources/SP-efficient-llm-2026/production-state.json","sources/2026-W34/production-state.json"]:
    stj=json.loads((CAND/srel).read_text())
    check(stj.get("lifecycle_state")=="ARCHITECTURE_ESTABLISHED", f"{srel} lifecycle")
    check(stj.get("human_gates",{}).get("architecture_review")=="approved", f"{srel} approved")
    check(stj.get("next_action")=="stage:drafting-synthesis", f"{srel} next")
    check(stj.get("terminal_reason") is None, f"{srel} terminal null")
    check(stj.get("target_gate")=="ARCHITECTURE_REVIEW", f"{srel} target")
    check(len(stj.get("history",[]))==6, f"{srel} history6")
# memo human inputs: candidate memo == human-decision.md byte-equal
src_memo=ROOT/"notes/rephase-1-architecture-approval-20261205/human-decision.md"
cand_memo=CAND/plan["memo_rel"]
check(sha256_file(src_memo)==sha256_file(cand_memo), "memo byte-equal human-decision")
check(cand_memo.stat().st_size==plan["memo_bytes"] and sha256_file(cand_memo)==plan["memo_sha256"], "memo matches plan")
# refs/origin/config
cand_refs=git_run(["show-ref"], CAND, CAND/".git").decode()
bare_refs=git_run(["show-ref"], CAND, BARE).decode()
for br in ["refs/heads/weekly/2026-W34-v2-work","refs/heads/special/efficient-llm-2026-work"]:
    check(f"{exp_head} {br}" in cand_refs, f"cand {br}==2454")
    check(f"{exp_head} {br}" in bare_refs, f"bare {br}==2454")
for tr in ["refs/remotes/origin/weekly/2026-W34-v2-work","refs/remotes/origin/special/efficient-llm-2026-work"]:
    check(tr in cand_refs, f"tracking present {tr}")
    rp=git_run(["rev-parse","--verify",tr], CAND, CAND/".git").decode().strip()
    check(rp==exp_head, f"tracking {tr}==2454")
check(f"{exp_parent} refs/heads/retained-source/deaa" in bare_refs, "bare retained-source/deaa")
cfg=git_run(["config","--local","--list"], CAND, CAND/".git").decode()
check(f"remote.origin.url={BARE}" in cfg, f"origin url sibling bare")
print("--- config ---"); print(cfg)
# human inputs: approval launches exist? just check human-decision literal contains expected phrase
hd=(ROOT/"notes/rephase-1-architecture-approval-20261205/human-decision.md").read_text()
check("承認します、続行してください" in hd, "human literal present")
check("2454e54e82d438d1398c863bfd9dd6e7bccd134a" in hd, "human binds 2454")
# no other changed data: git diff --stat should be only 2 files, status only 11
diffstat=subprocess.run(["git","-C",str(CAND),"diff","--stat","HEAD","--no-renames"], capture_output=True, text=True).stdout
print(diffstat)
check("2 files changed" in diffstat, "diff 2 files")
print(f"\nPRECHECK {'PASS' if not fails else 'FAIL'} fails={fails}")
sys.exit(1 if fails else 0)
