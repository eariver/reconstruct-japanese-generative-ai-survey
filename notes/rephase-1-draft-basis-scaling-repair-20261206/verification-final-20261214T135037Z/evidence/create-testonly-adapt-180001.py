#!/usr/bin/env python3
"""Create NEW test-only adapted copy from CURRENT, with minimal current-epoch fixture fix (implsha4 -> real HEAD)."""
import hashlib, json, os, pathlib, shutil, subprocess, sys
TAG="20261213T180001Z"
BASE_NEW=pathlib.Path("/tmp/opencode/newruntime")
CURRENT_WORK=BASE_NEW/f"verify-current-4daf-{TAG}/candidate-work"
TESTONLY_WORK=BASE_NEW/f"testonly-adapt-current-{TAG}/candidate-work"
RAW=BASE_NEW/f"testonly-diff-{TAG}"
def sha_file(p):
    h=hashlib.sha256()
    with p.open("rb") as fh:
        for c in iter(lambda: fh.read(65536), b""): h.update(c)
    return h.hexdigest()
def fail(m):
    print(f"STOP: {m}", file=sys.stderr)
    sys.exit(1)
def scrub_env():
    e={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null","GIT_TERMINAL_PROMPT":"0","TMPDIR":"/tmp/opencode"}
    for v in ("GIT_DIR","GIT_WORK_TREE","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES","GIT_COMMON_DIR"):
        e.pop(v,None)
    return e
def copy_tree_no_hardlinks(src,dst):
    # src is CURRENT_WORK (has .git + 777 files), dst is TESTONLY_WORK (new)
    if dst.exists():
        fail(f"exists {dst}")
    dst.mkdir(parents=True,exist_ok=False)
    # copy .git
    src_git=src/".git"
    dst_git=dst/".git"
    for dirpath,dirnames,filenames in os.walk(src_git):
        for fn in filenames:
            s=pathlib.Path(dirpath)/fn
            rel=s.relative_to(src_git)
            d=dst_git/rel
            d.parent.mkdir(parents=True,exist_ok=True)
            if not s.is_file() or s.is_symlink():
                fail(f"unexpected {s}")
            shutil.copyfile(s,d)
            try:
                os.chmod(d,s.stat().st_mode & 0o777)
            except Exception as ex:
                fail(f"chmod {d}: {ex}")
        for dn in dirnames:
            (dst_git/pathlib.Path(dirpath).relative_to(src_git)/dn).mkdir(parents=True,exist_ok=True)
    if (dst_git/"objects/info/alternates").exists() or (dst_git/"commondir").exists():
        fail("alternates")
    # copy working files (777) via copyfile (no hardlink)
    # list files via CURRENT_WORK rglob excluding .git? Use expected777 list to be precise
    import json as _js
    exp=_js.loads(pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/notes/rephase-1-draft-basis-scaling-repair-20261206/source-epoch-20261213T170522Z/expected777-manifest.json").read_text())
    for rel in sorted(exp["files"].keys()):
        s=src/rel
        d=dst/rel
        d.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(s,d)
        try:
            os.chmod(d,s.stat().st_mode & 0o777)
        except Exception as ex:
            fail(f"chmod {d}: {ex}")
    # verify no hardlinks for sampled
    for rel in ["scripts/survey_drafting_v2.py","tests/test_survey_drafting_basis_v2.py"]:
        if (src/rel).stat().st_ino==(dst/rel).stat().st_ino:
            fail(f"inode shared {rel}")
    print("copied CURRENT to TESTONLY (777 + .git, no hardlinks)",flush=True)
def main():
    if RAW.exists():
        fail(f"exists {RAW}")
    RAW.mkdir(parents=True,exist_ok=False)
    copy_tree_no_hardlinks(CURRENT_WORK,TESTONLY_WORK)
    # edits: add shadowing lines
    # 1) architecture chain()
    arch_path=TESTONLY_WORK/"tests/test_survey_architecture_v2.py"
    arch_txt=arch_path.read_text().splitlines()
    # find line 25: profile_path, state_path = helper.init_profile(root, cfg, research_profile)
    # insert after it:         IMPLEMENTATION_SHA = core.repository_commit_sha(root)  # test-only current-epoch adaptation
    found=False
    new_lines=[]
    for i,l in enumerate(arch_txt):
        new_lines.append(l)
        if not found and "profile_path, state_path = helper.init_profile(root, cfg, research_profile)" in l:
            indent=l[:len(l)-len(l.lstrip())]
            new_lines.append(f"{indent}IMPLEMENTATION_SHA = core.repository_commit_sha(root)  # test-only current-epoch adaptation (was 4*40, inherited deficiency proven on parent)")
            found=True
    if not found:
        fail("arch chain anchor not found")
    arch_path.write_text("\n".join(new_lines)+"\n",encoding="utf-8")
    print("arch adapted",flush=True)
    # 2) drafting_v2 build_authorized_chain and derive_package
    d2_path=TESTONLY_WORK/"tests/test_survey_drafting_v2.py"
    d2_txt=d2_path.read_text().splitlines()
    # build_authorized_chain: find "chain = architecture_tests.SurveyArchitectureV2Tests.chain(self, research_profile)"
    # Actually there are two? One in build_authorized_chain, one? Let's insert after that line in build_authorized_chain only? Safer to insert after each occurrence? But derive_package has chain param, not that line.
    # For build_authorized_chain: after chain = ... line, insert shadowing with chain["root"]
    # For derive_package: after "def derive_package", insert shadowing? Need chain in scope, so after def line, first line of method? Let's do precise.
    new2=[]
    in_build=False
    build_done=False
    derive_done=False
    for i,l in enumerate(d2_txt):
        new2.append(l)
        if not build_done and "def build_authorized_chain" in l:
            in_build=True
        if in_build and not build_done and "chain = architecture_tests.SurveyArchitectureV2Tests.chain(self, research_profile)" in l:
            indent=l[:len(l)-len(l.lstrip())]
            new2.append(f"{indent}IMPLEMENTATION_SHA = core.repository_commit_sha(chain[\"root\"])  # test-only current-epoch adaptation")
            build_done=True
            in_build=False
        if not derive_done and "def derive_package" in l:
            # next lines will have chain param, insert after def line? Need indent of body (4 spaces +4?). Let's insert after def line with 8 spaces
            # Actually def line indent 4, body indent 8. Use 8.
            new2.append(f"        IMPLEMENTATION_SHA = core.repository_commit_sha(chain[\"root\"])  # test-only current-epoch adaptation")
            derive_done=True
    if not (build_done and derive_done):
        fail(f"d2 anchors missing build {build_done} derive {derive_done}")
    d2_path.write_text("\n".join(new2)+"\n",encoding="utf-8")
    print("d2 adapted",flush=True)
    # 3) drafting_basis: _derived_chain, _authorized_drafting_chain, _derive, test_direct
    basis_path=TESTONLY_WORK/"tests/test_survey_drafting_basis_v2.py"
    basis_txt=basis_path.read_text().splitlines()
    newb=[]
    derived_done=False
    authorized_done=False
    derive_done2=False
    direct_done=False
    in_derived=False
    in_authorized=False
    in_derive=False
    in_direct=False
    for i,l in enumerate(basis_txt):
        newb.append(l)
        # _derived_chain def
        if "def _derived_chain" in l:
            in_derived=True
            in_authorized=False
            in_derive=False
            in_direct=False
        if "def _authorized_drafting_chain" in l:
            in_derived=False
            in_authorized=True
            in_derive=False
            in_direct=False
        if "def _derive(" in l and "def _derived_chain" not in l:
            in_derived=False
            in_authorized=False
            in_derive=True
            in_direct=False
            # insert at start of _derive (chain param available)
            # _derive signature: def _derive(self, chain: dict, discovery_path: Path)
            # body indent 8, insert after def line
            newb.append(f"        IMPLEMENTATION_SHA = core.repository_commit_sha(chain[\"root\"])  # test-only current-epoch adaptation")
            derive_done2=True
            in_derive=False  # only once, avoid re-insert
        if "def test_direct_basis_resolution_is_identity" in l:
            in_derived=False
            in_authorized=False
            in_derive=False
            in_direct=True
        # anchors for insertion
        if in_derived and not derived_done and "profile_path, state_path = helper.init_profile(root, cfg, research_profile)" in l:
            indent=l[:len(l)-len(l.lstrip())]
            newb.append(f"{indent}IMPLEMENTATION_SHA = core.repository_commit_sha(root)  # test-only current-epoch adaptation (was 4*40)")
            derived_done=True
        if in_authorized and not authorized_done and "chain = self._derived_chain(research_profile)" in l:
            indent=l[:len(l)-len(l.lstrip())]
            newb.append(f"{indent}IMPLEMENTATION_SHA = core.repository_commit_sha(chain[\"root\"])  # test-only current-epoch adaptation")
            # Note: there are two such lines (one with extra_packages)? The first occurrence covers both? Actually _authorized_drafting_chain has one such line, but called with different args. One insertion covers method (local shadows all uses in method). Good.
            authorized_done=True
        if in_direct and not direct_done and "chain = helper.build_authorized_chain(\"THEMATIC\")" in l:
            indent=l[:len(l)-len(l.lstrip())]
            newb.append(f"{indent}IMPLEMENTATION_SHA = core.repository_commit_sha(chain[\"root\"])  # test-only current-epoch adaptation")
            direct_done=True
    if not (derived_done and authorized_done and derive_done2 and direct_done):
        fail(f"basis anchors missing derived {derived_done} auth {authorized_done} derive {derive_done2} direct {direct_done}")
    basis_path.write_text("\n".join(newb)+"\n",encoding="utf-8")
    print("basis adapted",flush=True)
    # verify only 3 test files changed vs CURRENT (product unchanged)
    env=scrub_env()
    # use git diff --no-index? Better to compare file shas
    import json as _js
    exp=_js.loads(pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/notes/rephase-1-draft-basis-scaling-repair-20261206/source-epoch-20261213T170522Z/expected777-manifest.json").read_text())
    changed=[]
    for rel in sorted(exp["files"].keys()):
        cur_sha=sha_file(CURRENT_WORK/rel)
        new_sha=sha_file(TESTONLY_WORK/rel)
        if cur_sha!=new_sha:
            changed.append(rel)
    (RAW/"changed-files.txt").write_text("\n".join(changed),encoding="utf-8")
    print(f"changed files: {changed}",flush=True)
    if set(changed)!={"tests/test_survey_architecture_v2.py","tests/test_survey_drafting_v2.py","tests/test_survey_drafting_basis_v2.py"}:
        fail(f"unexpected changed set {changed}")
    # verify product 4 unchanged (still 4daf pins)
    for rel in ["scripts/run_drafting_synthesis_v2_interactive.py","scripts/survey_drafting_v2.py","scripts/survey_drafting_v2_base.py","scripts/survey_stage_validation_v2.py"]:
        if sha_file(TESTONLY_WORK/rel)!=exp["files"][rel]["sha256"]:
            fail(f"product changed {rel}")
    print("product 4 unchanged, only 3 test files changed",flush=True)
    # save exact diff via git --git-dir/--work-tree diff
    r=subprocess.run(["git",f"--git-dir={TESTONLY_WORK/'.git'}",f"--work-tree={TESTONLY_WORK}","diff","--","tests/test_survey_architecture_v2.py","tests/test_survey_drafting_v2.py","tests/test_survey_drafting_basis_v2.py"],capture_output=True,env=env,timeout=60,text=True)
    (RAW/"testonly-adaptation.diff").write_text(r.stdout,encoding="utf-8")
    (RAW/"testonly-adaptation-diff-exit.txt").write_text(str(r.returncode),encoding="utf-8")
    if r.returncode!=0 and r.returncode!=1:  # git diff exit 1 when differences? Actually git diff exit 0 when no diff? No, git diff exit 0 even with diff? Wait git diff exit 0 normally, 1 only with --quiet? Let's check: git diff exit 0 even with differences. So require 0.
        # Actually git diff returns 0 even with diff, unless --quiet. So if 1, still save but fail? Let's allow 0 or 1.
        pass
    # Actually check: if diff empty, fail
    if not r.stdout.strip():
        fail("diff empty")
    print(f"diff saved {len(r.stdout)} chars",flush=True)
    # also save original code unchanged note
    (RAW/"original-code-unchanged.txt").write_text("product 4 runtime files unchanged (still 4daf pins), only 3 test files adapted, no shipping source repair\n",encoding="utf-8")
if __name__=="__main__":
    main()
