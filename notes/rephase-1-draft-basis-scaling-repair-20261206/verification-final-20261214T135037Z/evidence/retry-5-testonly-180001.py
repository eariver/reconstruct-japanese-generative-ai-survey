#!/usr/bin/env python3
"""Retry 5 on TESTONLY after missed call-site fix (same fixture cause), new raw dir, preserve prior fail."""
import datetime, hashlib, json, os, pathlib, subprocess, sys, time
TAG="20261213T180001Z"
BASE_NEW=pathlib.Path("/tmp/opencode/newruntime")
TESTONLY_WORK=BASE_NEW/f"testonly-adapt-current-{TAG}/candidate-work"
RAW=BASE_NEW/f"affected-5-testonly-{TAG}-retry"
METHODS=[
 "tests.test_survey_drafting_basis_v2.DraftingEffectiveDiscoveryBasisTests.test_direct_basis_resolution_is_identity",
 "tests.test_survey_drafting_basis_v2.DraftingEffectiveDiscoveryBasisTests.test_derived_expansion_from_root_caller_passes",
 "tests.test_survey_drafting_basis_v2.DraftingEffectiveDiscoveryBasisTests.test_cross_package_synthesis_shares_effective_basis",
 "tests.test_survey_drafting_v2.SurveyDraftingV2Tests.test_weekly_and_thematic_share_generic_draft_contract_without_dummy_fields",
 "tests.test_survey_drafting_integrity_v2.SurveyDraftingIntegrityV2Tests.test_synthesis_rejects_forged_embedded_evidence_even_if_result_rebinds_to_package",
]
EXPECTED=pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/notes/rephase-1-draft-basis-scaling-repair-20261206/source-epoch-20261213T170522Z/expected777-manifest.json")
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
def main():
    if RAW.exists():
        fail(f"exists {RAW}")
    RAW.mkdir(parents=True,exist_ok=False)
    (RAW/"selected-methods.json").write_text(json.dumps(METHODS,indent=1),encoding="utf-8")
    exp_doc=json.loads(EXPECTED.read_text())
    for rel in ["scripts/run_drafting_synthesis_v2_interactive.py","scripts/survey_drafting_v2.py","scripts/survey_drafting_v2_base.py","scripts/survey_stage_validation_v2.py"]:
        if sha_file(TESTONLY_WORK/rel)!=exp_doc["files"][rel]["sha256"]:
            fail(f"product pre mismatch {rel}")
    (RAW/"pre-product-4-ok.txt").write_text("product 4 match\n",encoding="utf-8")
    env_base=scrub_env()
    # save updated diff
    r=subprocess.run(["git",f"--git-dir={TESTONLY_WORK/'.git'}",f"--work-tree={TESTONLY_WORK}","diff","--","tests/test_survey_architecture_v2.py","tests/test_survey_drafting_v2.py","tests/test_survey_drafting_basis_v2.py"],capture_output=True,env=env_base,timeout=60,text=True)
    (RAW/"testonly-adaptation-updated.diff").write_text(r.stdout,encoding="utf-8")
    (RAW/"testonly-adaptation-updated-exit.txt").write_text(str(r.returncode),encoding="utf-8")
    if not r.stdout.strip():
        fail("diff empty")
    print(f"updated diff {len(r.stdout)} chars",flush=True)
    rbind=subprocess.run([sys.executable,"-c","import scripts.survey_drafting_v2 as a; print(a.__file__)"],cwd=str(TESTONLY_WORK),env=env_base,capture_output=True,text=True,timeout=60)
    (RAW/"binding-check-stdout.txt").write_text(rbind.stdout,encoding="utf-8")
    (RAW/"binding-check-stderr.txt").write_text(rbind.stderr,encoding="utf-8")
    (RAW/"binding-check-exit.txt").write_text(str(rbind.returncode),encoding="utf-8")
    if rbind.returncode!=0:
        fail("binding failed")
    if not rbind.stdout.strip().startswith(str(TESTONLY_WORK)):
        fail(f"binding not from TESTONLY {rbind.stdout}")
    print("binding OK",flush=True)
    utc_start=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    (RAW/"test-utc-start.txt").write_text(utc_start,encoding="utf-8")
    argv=[sys.executable,"-m","unittest"]+METHODS+["-v"]
    (RAW/"test-argv.json").write_text(json.dumps(argv,indent=1),encoding="utf-8")
    (RAW/"test-cwd.txt").write_text(str(TESTONLY_WORK),encoding="utf-8")
    t0=time.time()
    proc=subprocess.Popen(argv,cwd=str(TESTONLY_WORK),env=env_base,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    (RAW/"test-pid.txt").write_text(str(proc.pid),encoding="utf-8")
    print(f"PID {proc.pid}",flush=True)
    try:
        out,err=proc.communicate(timeout=1200)
    except subprocess.TimeoutExpired:
        proc.kill()
        out,err=proc.communicate()
        (RAW/"test-stdout.txt").write_text(out,encoding="utf-8")
        (RAW/"test-stderr.txt").write_text(err,encoding="utf-8")
        (RAW/"test-exit.txt").write_text("TIMEOUT",encoding="utf-8")
        fail("timeout")
    wall=time.time()-t0
    utc_end=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    (RAW/"test-stdout.txt").write_text(out,encoding="utf-8")
    (RAW/"test-stderr.txt").write_text(err,encoding="utf-8")
    (RAW/"test-exit.txt").write_text(str(proc.returncode),encoding="utf-8")
    (RAW/"test-utc-end.txt").write_text(utc_end,encoding="utf-8")
    (RAW/"test-wall.txt").write_text(str(wall),encoding="utf-8")
    print(f"exit {proc.returncode} wall {wall:.3f}",flush=True)
    print(err[-4000:],flush=True)
    if proc.returncode!=0:
        fail(f"retry exit {proc.returncode}, preserved, STOP")
    (RAW/"run-summary.json").write_text(json.dumps({"methods":5,"exit":proc.returncode,"wall":wall,"utc_start":utc_start,"utc_end":utc_end,"pid":proc.pid},indent=1),encoding="utf-8")
if __name__=="__main__":
    main()
