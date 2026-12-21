#!/usr/bin/env python3
"""NEW source-complete independent PARENT004269 and CURRENT4daf verify copies.
Uses byte-copy independent .git from known verify DB (contains both commits),
materializes actual committed whitelist via Git blob + modes, no blind checkout.
All raw under /tmp/opencode/newruntime only. No reconstruct Git, no source edits.
"""
import hashlib, json, os, pathlib, shutil, subprocess, sys, datetime
TAG_NEW="20261213T180000Z"
WS=pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
SRC_GIT=WS/".rephase-1-editorial-runtime/draft-basis-scaling-verify-20261213T173000Z/candidate-work/.git"
EXPECTED=WS/"notes/rephase-1-draft-basis-scaling-repair-20261206/source-epoch-20261213T170522Z/expected777-manifest.json"
BASE_NEW=pathlib.Path("/tmp/opencode/newruntime")
PARENT_WORK=BASE_NEW/f"verify-parent-004269-{TAG_NEW}/candidate-work"
CURRENT_WORK=BASE_NEW/f"verify-current-4daf-{TAG_NEW}/candidate-work"
RAW_BASE=BASE_NEW/f"raw-verify-{TAG_NEW}"
PARENT_HEAD="004269fbf09510942c0c510ed467c3af1b6651d8"
PARENT_TREE="0b45d1fd10ef80b158546e0cd0b3b54ed9e7fc"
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
            # skip lock files? copy all but avoid sockets? just copy regular files
            if not s.is_file() or s.is_symlink():
                # if symlink, fail (no symlink in .git expected except? but check)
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
    print(f"TAG_NEW {TAG_NEW}")
    for p in [PARENT_WORK,CURRENT_WORK,RAW_BASE]:
        if p.exists():
            fail(f"already exists (no overwrite): {p}")
    RAW_BASE.mkdir(parents=True,exist_ok=False)
    # verify SRC_GIT HEADs via cat-file (no reconstruct git)
    r=run_git_src(["cat-file","-t",CURRENT_HEAD])
    if r.returncode!=0 or r.stdout.strip()!=b"commit":
        fail(f"src missing current {r.stderr[:500]}")
    r2=run_git_src(["cat-file","-t",PARENT_HEAD])
    if r2.returncode!=0 or r2.stdout.strip()!=b"commit":
        fail(f"src missing parent {r2.stderr[:500]}")
    print("src DB has both commits")
    # verify expected777
    exp_doc=json.loads(EXPECTED.read_text())
    intended=sorted(exp_doc["files"].keys())
    if len(intended)!=777:
        fail(f"expected len {len(intended)}")
    if sha_file(EXPECTED)!=EXPECTED_SHA or EXPECTED.stat().st_size!=EXPECTED_BYTES:
        fail("expected sha/bytes mismatch")
    print(f"expected777 777 OK {EXPECTED_SHA[:8]}...")
    # create work dirs, copy .git
    for dst in [PARENT_WORK,CURRENT_WORK]:
        dst.mkdir(parents=True,exist_ok=False)
        copy_git_no_hardlinks(SRC_GIT,dst)
        print(f"copied .git to {dst}/.git")
    # verify no alternates, check HEAD files (should be 4daf detached from src)
    for dst in [PARENT_WORK,CURRENT_WORK]:
        h=(dst/".git/HEAD").read_text().strip()
        if h!=CURRENT_HEAD:
            fail(f"{dst} HEAD not current after copy: {h}")
        print(f"{dst} HEAD copy OK current")
    # materialize whitelist via blob
    # For CURRENT: all 777 via CURRENT_HEAD
    # For PARENT: 776 (all except new test) via PARENT_HEAD
    NEW_TEST="tests/test_draft_basis_scaling_repair_v2.py"
    parent_list=[p for p in intended if p!=NEW_TEST]
    if len(parent_list)!=776:
        fail(f"parent list len {len(parent_list)}")
    print(f"parent whitelist 776 (excl new test), current 777")
    # get modes via ls-tree for each commit (single call)
    def get_modes(commit):
        r=run_git_src(["ls-tree","-r",commit])
        if r.returncode!=0:
            fail(f"ls-tree {commit} failed {r.stderr[:1000]}")
        modes={}
        for line in r.stdout.decode().splitlines():
            # format: <mode> <type> <sha>\t<path>
            try:
                meta,path=line.split("\t",1)
                mode,typ,sha=meta.split()
                modes[path]=(mode,sha)
            except Exception as ex:
                fail(f"parse ls-tree {line}: {ex}")
        return modes
    curr_modes=get_modes(CURRENT_HEAD)
    parent_modes=get_modes(PARENT_HEAD)
    # verify trees
    r=run_git_src(["rev-parse",f"{CURRENT_HEAD}^{{tree}}"])
    if r.stdout.decode().strip()!=CURRENT_TREE:
        fail(f"current tree mismatch {r.stdout}")
    r=run_git_src(["rev-parse",f"{PARENT_HEAD}^{{tree}}"])
    if r.stdout.decode().strip()!=PARENT_TREE:
        fail(f"parent tree mismatch {r.stdout}")
    print(f"trees OK current {CURRENT_TREE[:8]} parent {PARENT_TREE[:8]}")
    (RAW_BASE/"trees-ok.txt").write_text(f"current {CURRENT_TREE}\nparent {PARENT_TREE}\n",encoding="utf-8")
    # materialize CURRENT
    for rel in intended:
        if rel not in curr_modes:
            fail(f"current modes missing {rel}")
        mode,sha=curr_modes[rel]
        exp=exp_doc["files"][rel]
        # git mode check: expected git_mode should match ls-tree mode
        if mode!=exp["git_mode"]:
            fail(f"current mode mismatch {rel} {mode} vs exp {exp['git_mode']}")
        # cat-file blob
        r=run_git_src(["cat-file","-p",sha])
        if r.returncode!=0:
            fail(f"cat-file current {rel} {sha} failed")
        dst=CURRENT_WORK/rel
        dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_bytes(r.stdout)
        # set physical mode from expected physical_mode (0o664/0o775)
        perms=int(exp["physical_mode"],8)
        os.chmod(dst,perms)
    print("CURRENT materialized 777 via blob")
    # verify CURRENT 777 vs expected
    mism=[]
    for rel in intended:
        exp=exp_doc["files"][rel]
        pp=CURRENT_WORK/rel
        if sha_file(pp)!=exp["sha256"]:
            mism.append(f"sha {rel}")
        if pp.stat().st_size!=exp["bytes"]:
            mism.append(f"bytes {rel}")
        if oct(pp.stat().st_mode & 0o777)!=exp["physical_mode"]:
            mism.append(f"phys {rel} {oct(pp.stat().st_mode & 0o777)} vs {exp['physical_mode']}")
    if mism:
        (RAW_BASE/"current-mismatch.txt").write_text("\n".join(mism[:50]),encoding="utf-8")
        fail(f"CURRENT mismatch {len(mism)} {mism[:3]}")
    (RAW_BASE/"current-777-ok.txt").write_text("CURRENT 777/777 match expected777\n",encoding="utf-8")
    print("CURRENT 777/777 verified")
    # materialize PARENT (776)
    # need parent expected: for 4 changed files, parent sha differs; for others same? But verify via blob, not expected777.
    # For parent, we don't have expected776 manifest file, but we can verify: parent files should match parent commit blobs, and for unchanged files should match expected777 (except 4 changed).
    CHANGED4=["scripts/run_drafting_synthesis_v2_interactive.py","scripts/survey_drafting_v2.py","scripts/survey_drafting_v2_base.py","scripts/survey_stage_validation_v2.py"]
    for rel in parent_list:
        if rel not in parent_modes:
            fail(f"parent modes missing {rel}")
        mode,sha=parent_modes[rel]
        # for unchanged, mode should be 100644 (all parent? check)
        r=run_git_src(["cat-file","-p",sha])
        if r.returncode!=0:
            fail(f"cat-file parent {rel} failed")
        dst=PARENT_WORK/rel
        dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_bytes(r.stdout)
        # set mode: use ls-tree mode -> physical: 100644->0o664, 100755->0o775
        if mode=="100644":
            os.chmod(dst,0o664)
        elif mode=="100755":
            os.chmod(dst,0o775)
        else:
            fail(f"unexpected parent mode {rel} {mode}")
    print("PARENT materialized 776 via blob")
    # verify PARENT: new test absent, 776 present, 4 changed differ from current, others match expected777
    if (PARENT_WORK/NEW_TEST).exists():
        fail("parent should not have new test")
    # check 776 files exist
    for rel in parent_list:
        if not (PARENT_WORK/rel).is_file():
            fail(f"parent missing {rel}")
    # check 4 changed differ, others match expected777
    for rel in parent_list:
        cur_sha=sha_file(CURRENT_WORK/rel)
        par_sha=sha_file(PARENT_WORK/rel)
        exp_sha=exp_doc["files"][rel]["sha256"]
        if rel in CHANGED4:
            if par_sha==cur_sha:
                fail(f"parent changed {rel} should differ from current")
            if cur_sha!=exp_sha:
                fail(f"current {rel} should match expected")
            # parent should NOT match expected (since changed)
            if par_sha==exp_sha:
                fail(f"parent {rel} unexpectedly matches expected (should be old)")
        else:
            if par_sha!=exp_sha or cur_sha!=exp_sha:
                fail(f"unchanged {rel} mismatch parent {par_sha[:8]} current {cur_sha[:8]} exp {exp_sha[:8]}")
    (RAW_BASE/"parent-776-ok.txt").write_text("PARENT 776/776 present, new test absent, 4 changed differ, 772 match expected777\n",encoding="utf-8")
    print("PARENT 776 verified (4 differ, 772 match)")
    # inode separation
    for rel in CHANGED4+[NEW_TEST]:
        # NEW_TEST only in current
        if rel==NEW_TEST:
            continue
        if (PARENT_WORK/rel).stat().st_ino==(CURRENT_WORK/rel).stat().st_ino:
            fail(f"inode shared parent vs current {rel}")
        # also vs SRC? SRC working files are at 4daf? Check SRC work file inode? SRC work is verify copy candidate-work (has 777 files). Its inode should differ too (since new copy via blob write, not hardlink)
        src_work_file=WS/".rephase-1-editorial-runtime/draft-basis-scaling-verify-20261213T173000Z/candidate-work"/rel
        if src_work_file.exists():
            if src_work_file.stat().st_ino==(PARENT_WORK/rel).stat().st_ino or src_work_file.stat().st_ino==(CURRENT_WORK/rel).stat().st_ino:
                fail(f"inode shared src vs new {rel}")
    print("inode separation OK")
    # no hardlinks within? already copyfile, no link
    # no alternates/commondir
    for dst in [PARENT_WORK,CURRENT_WORK]:
        if (dst/".git/objects/info/alternates").exists() or (dst/".git/commondir").exists():
            fail(f"alternates in {dst}")
        # check .git is dir, not file
        if not (dst/".git").is_dir():
            fail(f".git not dir {dst}")
        # check no nested .git (except top)
        nested=list(dst.rglob(".git"))
        # rglob will find top .git dir itself? Actually .git is dir, rglob .git finds it plus any nested? Need to ensure only one
        # Count .git dirs: should be exactly 1 (top)
        git_dirs=[p for p in dst.rglob(".git") if p.is_dir() or p.is_file()]
        # rglob .git from dst will include dst/.git, but also dst/.git/...? No, .git contents are not named .git. So count should be 1.
        if len(git_dirs)!=1:
            fail(f"nested .git count {len(git_dirs)} in {dst}")
    print("git boundary OK, no alternates, single .git")
    # no __pycache__/*.pyc
    for dst in [PARENT_WORK,CURRENT_WORK]:
        if list(dst.rglob("__pycache__")) or list(dst.rglob("*.pyc")):
            fail(f"pycache in {dst}")
    print("no pycache OK")
    # record configs (read-only)
    for dst,label in [(PARENT_WORK,"parent"),(CURRENT_WORK,"current")]:
        cfg=(dst/".git/config").read_text()
        (RAW_BASE/f"config-{label}.txt").write_text(cfg,encoding="utf-8")
        if "alternates" in cfg.lower():
            fail("alternates in config")
    # record HEADs (should still be current detached, since we didn't checkout parent; parent work HEAD file still current, but working files are parent - need to handle HEAD mismatch?)
    # For parent copy, .git/HEAD still says CURRENT_HEAD, but working files are parent. That's intentional? Or should we set HEAD to parent?
    # To avoid confusion, record that HEAD file is still current, but working tree is parent whitelist via blob (not checkout). For parent control tests, implementation_sha check uses fixture HEAD (synthetic), not .git/HEAD of verify copy, so .git/HEAD of verify copy doesn't affect test. But to be precise, we should set parent .git/HEAD to parent commit (detached) without checkout, by writing HEAD file? However writing HEAD would be Git mutation. Safer to leave HEAD as is and document that working tree is parent via blob, .git contains both commits, HEAD file still current but not used for test (tests use fixture synthetic HEAD, not verify copy HEAD). Record this.
    for dst in [PARENT_WORK,CURRENT_WORK]:
        (RAW_BASE/f"head-{dst.name}.txt").write_text((dst/".git/HEAD").read_text(),encoding="utf-8")
    (RAW_BASE/"setup-ok.txt").write_text(f"NEW verify copies ready TAG {TAG_NEW}\nPARENT {PARENT_WORK} 776 via parent blob, new test absent\nCURRENT {CURRENT_WORK} 777 via current blob, matches expected777\nHEAD files both {CURRENT_HEAD} (detached current), working trees differ as documented, .git contains both commits, no checkout, no hardlinks\n",encoding="utf-8")
    print("setup OK")
if __name__=="__main__":
    main()
