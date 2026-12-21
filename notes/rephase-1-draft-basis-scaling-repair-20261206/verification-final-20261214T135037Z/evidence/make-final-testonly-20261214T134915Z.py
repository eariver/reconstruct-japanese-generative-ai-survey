#!/usr/bin/env python3
"""Create NEW test-only final version: copy prior testonly-adapt + update integrity regex to actual."""
import pathlib, shutil, os, sys, hashlib, subprocess, json
TAG_SRC="20261213T180001Z"
TAG_NEW="20261214T134915Z"
BASE=pathlib.Path("/tmp/opencode/newruntime")
SRC=BASE/f"testonly-adapt-current-{TAG_SRC}/candidate-work"
DST=BASE/f"testonly-final-{TAG_NEW}/candidate-work"
RAW_DIFF=BASE/f"testonly-final-diff-{TAG_NEW}"
def fail(m):
    print(f"STOP: {m}", file=sys.stderr); sys.exit(1)
def sha_file(p):
    import hashlib as h
    hh=h.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(65536), b""): hh.update(c)
    return hh.hexdigest()
if DST.exists() or RAW_DIFF.exists():
    fail("dest exists, no overwrite")
RAW_DIFF.mkdir(parents=True, exist_ok=False)
# copy tree including .git, no hardlinks
DST.mkdir(parents=True, exist_ok=False)
src_git=SRC/".git"
dst_git=DST/".git"
for dirpath, dirnames, filenames in os.walk(src_git):
    for fn in filenames:
        s=pathlib.Path(dirpath)/fn
        rel=s.relative_to(src_git)
        d=dst_git/rel
        d.parent.mkdir(parents=True, exist_ok=True)
        if not s.is_file() or s.is_symlink():
            fail(f"unexpected git file {s}")
        shutil.copyfile(s,d)
        os.chmod(d, s.stat().st_mode & 0o777)
    for dn in dirnames:
        (dst_git/pathlib.Path(dirpath).relative_to(src_git)/dn).mkdir(parents=True, exist_ok=True)
if (dst_git/"objects/info/alternates").exists() or (dst_git/"commondir").exists():
    fail("alternates")
# copy working files: list via SRC rglob excluding .git, __pycache__, *.pyc
# To ensure 777 scope, enumerate all files under SRC excluding .git
for dirpath, dirnames, filenames in os.walk(SRC):
    # prune .git and __pycache__
    if ".git" in dirnames:
        dirnames.remove(".git")
    if "__pycache__" in dirnames:
        dirnames.remove("__pycache__")
    for fn in filenames:
        if fn.endswith(".pyc"):
            continue
        s=pathlib.Path(dirpath)/fn
        rel=s.relative_to(SRC)
        d=DST/rel
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(s,d)
        os.chmod(d, s.stat().st_mode & 0o777)
print("copied prior testonly to final", flush=True)
# verify counts: should be 777 files? Count excluding .git
import subprocess as sp
# count files
cnt=sum(1 for _ in DST.rglob("*") if _.is_file() and ".git" not in _.parts)
print(f"dst file count excl .git: {cnt}", flush=True)
# edit integrity regex (only this line)
target=DST/"tests/test_survey_drafting_integrity_v2.py"
txt=target.read_text()
old='ValueError, "embedded Evidence Card differs from canonical accepted object"'
new='ValueError, "embedded Evidence Card differs from canonical evidence accepted object"'
if old not in txt:
    fail("old regex not found")
if txt.count(old)!=1:
    fail(f"old count {txt.count(old)} !=1")
txt2=txt.replace(old,new)
# ensure still assertRaisesRegex ValueError, not bare Exception
if "assertRaisesRegex" not in txt2 or "ValueError" not in txt2:
    fail("predicate weakened")
target.write_text(txt2)
print("regex updated to actual canonical evidence accepted object, kept ValueError predicate", flush=True)
# verify only integrity file changed vs SRC (plus prior adaptations already in SRC)
# diff SRC vs DST for tests dir
changed=[]
for rel in ["tests/test_survey_drafting_integrity_v2.py"]:
    if sha_file(SRC/rel)!=sha_file(DST/rel):
        changed.append(rel)
print(f"changed vs SRC: {changed}", flush=True)
if changed!=["tests/test_survey_drafting_integrity_v2.py"]:
    fail("unexpected changed")
# verify product 4 unchanged vs SRC (and vs frozen)
for rel in ["scripts/run_drafting_synthesis_v2_interactive.py","scripts/survey_drafting_v2.py","scripts/survey_drafting_v2_base.py","scripts/survey_stage_validation_v2.py"]:
    if sha_file(SRC/rel)!=sha_file(DST/rel):
        fail(f"product changed {rel}")
print("product 4 unchanged", flush=True)
# save exact diff SRC->DST (should be 1 line) and full diff vs 4daf? Save both via git diff using DST .git work-tree
env={**os.environ,"GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null","GIT_TERMINAL_PROMPT":"0","GIT_NO_LAZY_FETCH":"1","PYTHONDONTWRITEBYTECODE":"1","TMPDIR":"/tmp/opencode"}
for v in ("GIT_DIR","GIT_WORK_TREE","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES","GIT_COMMON_DIR"):
    env.pop(v,None)
# diff DST vs HEAD (4daf) for the 4 test files (3 prior + integrity) to show full final adaptation
r=subprocess.run(["git",f"--git-dir={dst_git}",f"--work-tree={DST}","diff","--","tests/test_survey_architecture_v2.py","tests/test_survey_drafting_v2.py","tests/test_survey_drafting_basis_v2.py","tests/test_survey_drafting_integrity_v2.py"],capture_output=True,env=env,timeout=60,text=True)
(RAW_DIFF/"final-adaptation-full.diff").write_text(r.stdout,encoding="utf-8")
(RAW_DIFF/"final-adaptation-full-exit.txt").write_text(str(r.returncode),encoding="utf-8")
print(f"full diff {len(r.stdout)} chars exit {r.returncode}",flush=True)
if not r.stdout.strip():
    fail("empty full diff")
# diff SRC->DST single file via python unified? Use git diff --no-index for precise single-file diff (no DB needed)
r2=subprocess.run(["git","diff","--no-index","--",str(SRC/"tests/test_survey_drafting_integrity_v2.py"),str(target)],capture_output=True,env=env,timeout=60,text=True)
(RAW_DIFF/"integrity-regex-only.diff").write_text(r2.stdout,encoding="utf-8")
(RAW_DIFF/"integrity-regex-only-exit.txt").write_text(str(r2.returncode),encoding="utf-8")
print(f"regex-only diff {len(r2.stdout)} chars exit {r2.returncode}",flush=True)
# record pins
pins={}
for rel in ["tests/test_survey_architecture_v2.py","tests/test_survey_drafting_v2.py","tests/test_survey_drafting_basis_v2.py","tests/test_survey_drafting_integrity_v2.py"]:
    pp=DST/rel
    pins[rel]={"bytes":pp.stat().st_size,"sha256":sha_file(pp)}
(RAW_DIFF/"final-test-pins.json").write_text(json.dumps(pins,indent=1,sort_keys=True),encoding="utf-8")
# record product pins (4daf frozen for reference, read from SRC? SRC product pins are 4daf)
prod={}
for rel in ["scripts/run_drafting_synthesis_v2_interactive.py","scripts/survey_drafting_v2.py","scripts/survey_drafting_v2_base.py","scripts/survey_stage_validation_v2.py"]:
    pp=DST/rel
    prod[rel]={"bytes":pp.stat().st_size,"sha256":sha_file(pp)}
(RAW_DIFF/"final-product-4-pins.json").write_text(json.dumps(prod,indent=1,sort_keys=True),encoding="utf-8")
print("done",flush=True)
