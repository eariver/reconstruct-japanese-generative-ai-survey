#!/usr/bin/env python3
"""Parent control on NEW complete PARENT004269 copy: run 5 failing methods, prove inherited implsha4 vs Git hash."""
import datetime, hashlib, json, os, pathlib, subprocess, sys, time
TAG="20261213T180001Z"
BASE_NEW=pathlib.Path("/tmp/opencode/newruntime")
PARENT_WORK=BASE_NEW/f"verify-parent-004269-{TAG}/candidate-work"
RAW=BASE_NEW/f"parent-control-{TAG}"
METHODS=[
 "tests.test_survey_drafting_basis_v2.DraftingEffectiveDiscoveryBasisTests.test_direct_basis_resolution_is_identity",
 "tests.test_survey_drafting_basis_v2.DraftingEffectiveDiscoveryBasisTests.test_derived_expansion_from_root_caller_passes",
 "tests.test_survey_drafting_basis_v2.DraftingEffectiveDiscoveryBasisTests.test_cross_package_synthesis_shares_effective_basis",
 "tests.test_survey_drafting_v2.SurveyDraftingV2Tests.test_weekly_and_thematic_share_generic_draft_contract_without_dummy_fields",
 "tests.test_survey_drafting_integrity_v2.SurveyDraftingIntegrityV2Tests.test_synthesis_rejects_forged_embedded_evidence_even_if_result_rebinds_to_package",
]
def sha_file(p):
    h=hashlib.sha256()
    with p.open("rb") as fh:
        for c in iter(lambda: fh.read(65536), b""): h.update(c)
    return h.hexdigest()
def fail(m):
    print(f"STOP: {m}", file=sys.stderr)
    sys.exit(1)
def main():
    if RAW.exists():
        fail(f"exists {RAW}")
    RAW.mkdir(parents=True,exist_ok=False)
    (RAW/"selected-methods.json").write_text(json.dumps(METHODS,indent=1),encoding="utf-8")
    # verify parent work has 776, new test absent
    if (PARENT_WORK/"tests/test_draft_basis_scaling_repair_v2.py").exists():
        fail("parent should not have new test")
    # source bindings for 4 + check parent vs current diff scope
    # load expected777 for comparison of unchanged? Just record parent pins
    pins={}
    for rel in ["scripts/run_drafting_synthesis_v2_interactive.py","scripts/survey_drafting_v2.py","scripts/survey_drafting_v2_base.py","scripts/survey_stage_validation_v2.py"]:
        pp=PARENT_WORK/rel
        pins[rel]={"bytes":pp.stat().st_size,"sha256":sha_file(pp),"physical_mode":oct(pp.stat().st_mode & 0o777)}
    (RAW/"parent-pins-4.json").write_text(json.dumps(pins,indent=1,sort_keys=True),encoding="utf-8")
    # verify parent HEAD commit via --git-dir (new DB, not reconstruct)
    env_base={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null","GIT_TERMINAL_PROMPT":"0","TMPDIR":"/tmp/opencode"}
    for v in ("GIT_DIR","GIT_WORK_TREE","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES","GIT_COMMON_DIR"):
        env_base.pop(v,None)
    # check .git/HEAD still current (since we didn't checkout), but working tree is parent via blob - document
    head_txt=(PARENT_WORK/".git/HEAD").read_text().strip()
    (RAW/"parent-git-head-file.txt").write_text(head_txt,encoding="utf-8")
    # get parent commit tree via git --git-dir
    r=subprocess.run(["git",f"--git-dir={PARENT_WORK/'.git'}","rev-parse","004269fbf09510942c0c510ed467c3af1b6651d8^{tree}"],capture_output=True,env=env_base,timeout=60)
    (RAW/"parent-tree-via-git.txt").write_text(r.stdout.decode(),encoding="utf-8")
    if r.stdout.decode().strip()!="0b45d1fd10ef80b158546e0cd0b1c3b54ed9e7fc":
        fail(f"parent tree mismatch {r.stdout}")
    # binding check: loaded modules must be from PARENT_WORK
    rbind=subprocess.run([sys.executable,"-c","import scripts.survey_drafting_v2 as a, scripts.survey_drafting_v2_base as b, scripts.survey_stage_validation_v2 as c; print(a.__file__); print(b.__file__); print(c.__file__)"],cwd=str(PARENT_WORK),env=env_base,capture_output=True,text=True,timeout=120)
    (RAW/"binding-check-stdout.txt").write_text(rbind.stdout,encoding="utf-8")
    (RAW/"binding-check-stderr.txt").write_text(rbind.stderr,encoding="utf-8")
    (RAW/"binding-check-exit.txt").write_text(str(rbind.returncode),encoding="utf-8")
    if rbind.returncode!=0:
        fail(f"binding failed {rbind.stderr[:1000]}")
    for line in rbind.stdout.splitlines():
        if line.strip() and not line.strip().startswith(str(PARENT_WORK)):
            fail(f"binding not from PARENT_WORK: {line}")
    print("binding OK parent",flush=True)
    # run 5 methods
    utc_start=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    epoch_start=int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    (RAW/"test-utc-start.txt").write_text(utc_start,encoding="utf-8")
    (RAW/"test-epoch-start.txt").write_text(str(epoch_start),encoding="utf-8")
    argv=[sys.executable,"-m","unittest"]+METHODS+["-v"]
    (RAW/"test-argv.json").write_text(json.dumps(argv,indent=1),encoding="utf-8")
    (RAW/"test-cwd.txt").write_text(str(PARENT_WORK),encoding="utf-8")
    (RAW/"test-env.json").write_text(json.dumps({k:env_base.get(k,"") for k in ["PYTHONDONTWRITEBYTECODE","GIT_NO_LAZY_FETCH","GIT_OPTIONAL_LOCKS","GIT_CONFIG_NOSYSTEM","GIT_CONFIG_GLOBAL","GIT_TERMINAL_PROMPT","TMPDIR"]},indent=1,sort_keys=True),encoding="utf-8")
    t0=time.time()
    proc=subprocess.Popen(argv,cwd=str(PARENT_WORK),env=env_base,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    (RAW/"test-pid.txt").write_text(str(proc.pid),encoding="utf-8")
    print(f"parent test PID {proc.pid}",flush=True)
    try:
        out,err=proc.communicate(timeout=1200)
    except subprocess.TimeoutExpired:
        proc.kill()
        out,err=proc.communicate()
        (RAW/"test-stdout.txt").write_text(out,encoding="utf-8")
        (RAW/"test-stderr.txt").write_text(err,encoding="utf-8")
        (RAW/"test-exit.txt").write_text("TIMEOUT",encoding="utf-8")
        fail("timeout, preserved")
    wall=time.time()-t0
    utc_end=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    epoch_end=int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    (RAW/"test-stdout.txt").write_text(out,encoding="utf-8")
    (RAW/"test-stderr.txt").write_text(err,encoding="utf-8")
    (RAW/"test-exit.txt").write_text(str(proc.returncode),encoding="utf-8")
    (RAW/"test-utc-end.txt").write_text(utc_end,encoding="utf-8")
    (RAW/"test-epoch-end.txt").write_text(str(epoch_end),encoding="utf-8")
    (RAW/"test-wall.txt").write_text(str(wall),encoding="utf-8")
    print(f"exit {proc.returncode} wall {wall:.3f}",flush=True)
    print(err[-4000:],flush=True)
    # analyze: count methods, subtests, errors, check same cause
    # unittest output: "Ran X tests" and "FAILED (errors=Y)" or "OK"
    # Record exact scope, no guessing
    same_cause = "implementation commit differs from authoritative state" in err
    implsha4_present = 'IMPLEMENTATION_SHA = "4" * 40' in (PARENT_WORK/"tests/test_survey_drafting_basis_v2.py").read_text()
    # check product files untouched: production/screening/evidence not in CHANGED4
    changed4 = ["scripts/run_drafting_synthesis_v2_interactive.py","scripts/survey_drafting_v2.py","scripts/survey_drafting_v2_base.py","scripts/survey_stage_validation_v2.py"]
    prod_files = ["scripts/survey_production_v2.py","scripts/survey_screening_v2.py","scripts/survey_evidence_v2.py"]
    prod_untouched_note = f"CHANGED4={changed4}, prod/screening/evidence not in CHANGED4, parent vs current 772 match (verified in setup)"
    (RAW/"cause-analysis.json").write_text(json.dumps({"exit":proc.returncode,"wall":wall,"same_implementation_commit_differs":same_cause,"implsha4_in_test":implsha4_present,"prod_untouched_note":prod_untouched_note,"methods":len(METHODS)},indent=1,sort_keys=True),encoding="utf-8")
    if proc.returncode==0:
        (RAW/"conclusion.txt").write_text("UNEXPECTED parent PASS, stale claim refuted, STOP for root\n",encoding="utf-8")
        fail("parent unexpectedly PASS, STOP for root")
    else:
        if same_cause:
            (RAW/"conclusion.txt").write_text("parent SAME failure (implementation commit differs), inherited fixture deficiency confirmed (implsha4 vs actual Git hash), not caused by 4-file delta (runner/drafting/base/stage only, not production/screening/evidence HEAD logic)\n",encoding="utf-8")
            print("parent SAME failure confirmed",flush=True)
        else:
            (RAW/"conclusion.txt").write_text(f"parent failed differently, needs root review\n",encoding="utf-8")
            print("parent failed differently",flush=True)
    (RAW/"run-summary.json").write_text(json.dumps({"methods":METHODS,"exit":proc.returncode,"wall":wall,"utc_start":utc_start,"utc_end":utc_end,"pid":proc.pid,"same_cause":same_cause},indent=1,sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    main()
