#!/usr/bin/env python3
"""NEW source-complete PARENT004269 and CURRENT4daf verify copies - corrected trees."""
import hashlib, json, os, pathlib, shutil, subprocess, sys
TAG_NEW="20261213T180001Z"
WS=pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
SRC_GIT=WS/".rephase-1-editorial-runtime/draft-basis-scaling-verify-20261213T173000Z/candidate-work/.git"
EXPECTED=WS/"notes/rephase-1-draft-basis-scaling-repair-20261206/source-epoch-20261213T170522Z/expected777-manifest.json"
BASE_NEW=pathlib.Path("/tmp/opencode/newruntime")
PARENT_WORK=BASE_NEW/f"verify-parent-004269-{TAG_NEW}/candidate-work"
CURRENT_WORK=BASE_NEW/f"verify-current-4daf-{TAG_NEW}/candidate-work"
RAW_BASE=BASE_NEW/f"raw-verify-{TAG_NEW}"
PARENT_HEAD="004269fbf09510942c0c510ed467c3af1b6651d8"
PARENT_TREE="0b45d1fd10ef80b158546e0cd0b1c3b54ed9e7fc"
CURRENT_HEAD="4daf304f6e5f9682b4cb1724c3be313bc3202336"
CURRENT_TREE="8166e6ca9ea638302a6a4b3b657fefa2429ccd73"
EXPECTED_SHA="873b84aa3965fee4f60ea4d84fec0c62a1a39f07684a418db6af092a8d9090c5"
EXPECTED_BYTES=195378
def sha_file(p):
    h=hashlib.sha256()
    with p.open("rb") as fh:
        for c in iter(lambda: fh.read(65536), b""): h.update(c)
    return h.hexdigest()
def fail(m):
    print(f"STOP: {m}", file=sys.stderr)
    sys.exit(1)
def scrub_env():
    e={**os.environ,"GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null","GIT_TERMINAL_PROMPT":"0","GIT_NO_LAZY_FETCH":"1","PYTHONDONTWRITEBYTECODE":"1","TMPDIR":"/tmp/opencode"}
    for v in ("GIT_DIR","GIT_WORK_TREE","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES","GIT_COMMON_DIR"):
        e.pop(v,None)
    return e
def run_git_src(args):
    env=scrub_env()
    return subprocess.run(["git",f"--git-dir={SRC_GIT}"]+args,capture_output=True,env=env,timeout=120)
def copy_git_no_hardlinks(src_git,dst_work):
    dst_git=dst_work/".git"
    if dst_git.exists():
        fail(f"dst .git exists {dst_git}")
    for dirpath,dirnames,filenames in os.walk(src_git):
        for fn in filenames:
            s=pathlib.Path(dirpath)/fn
            rel=s.relative_to(src_git)
            if not s.is_file() or s.is_symlink():
                fail(f"unexpected symlink/file {s}")
            d=dst_git/rel
            d.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(s,d)
            try:
                os.chmod(d,s.stat().st_mode & 0o777)
            except Exception as ex:
                fail(f"chmod {d}: {ex}")
        for dn in dirnames:
            (dst_git/pathlib.Path(dirpath).relative_to(src_git)/dn).mkdir(parents=True,exist_ok=True)
    if (dst_git/"objects/info/alternates").exists():
        fail("alternates in dst")
    if (dst_git/"commondir").exists():
        fail("commondir in dst")
    return dst_git
def main():
    print(f"TAG_NEW {TAG_NEW}",flush=True)
    for p in [PARENT_WORK,CURRENT_WORK,RAW_BASE]:
        if p.exists():
            fail(f"already exists: {p}")
    RAW_BASE.mkdir(parents=True,exist_ok=False)
    r=run_git_src(["cat-file","-t",CURRENT_HEAD])
    if r.returncode!=0 or r.stdout.strip()!=b"commit":
        fail(f"src missing current {r.stderr[:500]}")
    r2=run_git_src(["cat-file","-t",PARENT_HEAD])
    if r2.returncode!=0 or r2.stdout.strip()!=b"commit":
        fail(f"src missing parent {r2.stderr[:500]}")
    print("src DB has both commits",flush=True)
    exp_doc=json.loads(EXPECTED.read_text())
    intended=sorted(exp_doc["files"].keys())
    if len(intended)!=777:
        fail(f"expected len {len(intended)}")
    if sha_file(EXPECTED)!=EXPECTED_SHA or EXPECTED.stat().st_size!=EXPECTED_BYTES:
        fail("expected sha/bytes mismatch")
    print(f"expected777 777 OK",flush=True)
    for dst in [PARENT_WORK,CURRENT_WORK]:
        dst.mkdir(parents=True,exist_ok=False)
        copy_git_no_hardlinks(SRC_GIT,dst)
        print(f"copied .git to {dst}",flush=True)
    for dst in [PARENT_WORK,CURRENT_WORK]:
        h=(dst/".git/HEAD").read_text().strip()
        if h!=CURRENT_HEAD:
            fail(f"{dst} HEAD not current after copy: {h}")
    print("HEAD copy OK",flush=True)
    NEW_TEST="tests/test_draft_basis_scaling_repair_v2.py"
    parent_list=[p for p in intended if p!=NEW_TEST]
    if len(parent_list)!=776:
        fail(f"parent list len {len(parent_list)}")
    print("whitelists 776/777",flush=True)
    def get_modes(commit):
        r=run_git_src(["ls-tree","-r",commit])
        if r.returncode!=0:
            fail(f"ls-tree {commit} failed {r.stderr[:1000]}")
        modes={}
        for line in r.stdout.decode().splitlines():
            try:
                meta,path=line.split("\t",1)
                mode,typ,sha=meta.split()
                modes[path]=(mode,sha)
            except Exception as ex:
                fail(f"parse ls-tree {line}: {ex}")
        return modes
    curr_modes=get_modes(CURRENT_HEAD)
    parent_modes=get_modes(PARENT_HEAD)
    print(f"modes fetched curr {len(curr_modes)} parent {len(parent_modes)}",flush=True)
    r=run_git_src(["rev-parse",f"{CURRENT_HEAD}^{{tree}}"])
    out_cur=r.stdout.decode().strip()
    if r.returncode!=0 or out_cur!=CURRENT_TREE:
        fail(f"current tree mismatch rc {r.returncode} got {repr(out_cur)} exp {repr(CURRENT_TREE)} err {r.stderr[:300]}")
    r=run_git_src(["rev-parse",f"{PARENT_HEAD}^{{tree}}"])
    out_par=r.stdout.decode().strip()
    if r.returncode!=0 or out_par!=PARENT_TREE:
        fail(f"parent tree mismatch rc {r.returncode} got {repr(out_par)} exp {repr(PARENT_TREE)} err {r.stderr[:300]}")
    print(f"trees OK",flush=True)
    (RAW_BASE/"trees-ok.txt").write_text(f"current {CURRENT_TREE}\nparent {PARENT_TREE}\n",encoding="utf-8")
    for rel in intended:
        if rel not in curr_modes:
            fail(f"current modes missing {rel}")
        mode,sha=curr_modes[rel]
        exp=exp_doc["files"][rel]
        if mode!=exp["git_mode"]:
            fail(f"current mode mismatch {rel} {mode} vs exp {exp['git_mode']}")
        r=run_git_src(["cat-file","-p",sha])
        if r.returncode!=0:
            fail(f"cat-file current {rel} failed")
        dst=CURRENT_WORK/rel
        dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_bytes(r.stdout)
        perms=int(exp["physical_mode"],8)
        os.chmod(dst,perms)
    print("CURRENT materialized 777",flush=True)
    mism=[]
    for rel in intended:
        exp=exp_doc["files"][rel]
        pp=CURRENT_WORK/rel
        if sha_file(pp)!=exp["sha256"]:
            mism.append(f"sha {rel}")
        if pp.stat().st_size!=exp["bytes"]:
            mism.append(f"bytes {rel}")
        if oct(pp.stat().st_mode & 0o777)!=exp["physical_mode"]:
            mism.append(f"phys {rel}")
    if mism:
        (RAW_BASE/"current-mismatch.txt").write_text("\n".join(mism[:50]),encoding="utf-8")
        fail(f"CURRENT mismatch {len(mism)} {mism[:3]}")
    (RAW_BASE/"current-777-ok.txt").write_text("CURRENT 777/777 match expected777\n",encoding="utf-8")
    print("CURRENT 777 verified",flush=True)
    CHANGED4=["scripts/run_drafting_synthesis_v2_interactive.py","scripts/survey_drafting_v2.py","scripts/survey_drafting_v2_base.py","scripts/survey_stage_validation_v2.py"]
    for rel in parent_list:
        if rel not in parent_modes:
            fail(f"parent modes missing {rel}")
        mode,sha=parent_modes[rel]
        r=run_git_src(["cat-file","-p",sha])
        if r.returncode!=0:
            fail(f"cat-file parent {rel} failed")
        dst=PARENT_WORK/rel
        dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_bytes(r.stdout)
        if mode=="100644":
            os.chmod(dst,0o664)
        elif mode=="100755":
            os.chmod(dst,0o775)
        else:
            fail(f"unexpected parent mode {rel} {mode}")
    print("PARENT materialized 776",flush=True)
    if (PARENT_WORK/NEW_TEST).exists():
        fail("parent should not have new test")
    for rel in parent_list:
        if not (PARENT_WORK/rel).is_file():
            fail(f"parent missing {rel}")
    for rel in parent_list:
        cur_sha=sha_file(CURRENT_WORK/rel)
        par_sha=sha_file(PARENT_WORK/rel)
        exp_sha=exp_doc["files"][rel]["sha256"]
        if rel in CHANGED4:
            if par_sha==cur_sha:
                fail(f"parent changed {rel} should differ")
            if cur_sha!=exp_sha:
                fail(f"current {rel} should match expected")
            if par_sha==exp_sha:
                fail(f"parent {rel} unexpectedly matches expected")
        else:
            if par_sha!=exp_sha or cur_sha!=exp_sha:
                fail(f"unchanged {rel} mismatch")
    (RAW_BASE/"parent-776-ok.txt").write_text("PARENT 776 present, new test absent, 4 differ, 772 match\n",encoding="utf-8")
    print("PARENT 776 verified",flush=True)
    for rel in CHANGED4:
        if (PARENT_WORK/rel).stat().st_ino==(CURRENT_WORK/rel).stat().st_ino:
            fail(f"inode shared {rel}")
        src_work_file=WS/".rephase-1-editorial-runtime/draft-basis-scaling-verify-20261213T173000Z/candidate-work"/rel
        if src_work_file.exists():
            if src_work_file.stat().st_ino==(PARENT_WORK/rel).stat().st_ino or src_work_file.stat().st_ino==(CURRENT_WORK/rel).stat().st_ino:
                fail(f"inode shared src vs new {rel}")
    print("inode OK",flush=True)
    for dst in [PARENT_WORK,CURRENT_WORK]:
        if (dst/".git/objects/info/alternates").exists() or (dst/".git/commondir").exists():
            fail(f"alternates in {dst}")
        if not (dst/".git").is_dir():
            fail(f".git not dir {dst}")
        git_dirs=[p for p in dst.rglob(".git")]
        if len(git_dirs)!=1:
            fail(f"nested .git count {len(git_dirs)} in {dst}")
    print("git boundary OK",flush=True)
    for dst in [PARENT_WORK,CURRENT_WORK]:
        if list(dst.rglob("__pycache__")) or list(dst.rglob("*.pyc")):
            fail(f"pycache in {dst}")
    print("no pycache",flush=True)
    for dst,label in [(PARENT_WORK,"parent"),(CURRENT_WORK,"current")]:
        cfg=(dst/".git/config").read_text()
        (RAW_BASE/f"config-{label}.txt").write_text(cfg,encoding="utf-8")
    for dst in [PARENT_WORK,CURRENT_WORK]:
        (RAW_BASE/f"head-{dst.parent.name}.txt").write_text((dst/".git/HEAD").read_text(),encoding="utf-8")
    (RAW_BASE/"setup-ok.txt").write_text(f"NEW verify copies ready TAG {TAG_NEW}\nPARENT {PARENT_WORK} 776\nCURRENT {CURRENT_WORK} 777\n",encoding="utf-8")
    print("setup OK",flush=True)
if __name__=="__main__":
    main()
