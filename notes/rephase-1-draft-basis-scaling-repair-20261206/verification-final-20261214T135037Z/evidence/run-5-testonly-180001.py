#!/usr/bin/env python3
"""Run 5 previously-failing methods on TESTONLY adapted copy, expect PASS (genuine, no stubs)."""
import datetime, hashlib, json, os, pathlib, subprocess, sys, time
TAG="20261213T180001Z"
BASE_NEW=pathlib.Path("/tmp/opencode/newruntime")
TESTONLY_WORK=BASE_NEW/f"testonly-adapt-current-{TAG}/candidate-work"
RAW=BASE_NEW/f"affected-5-testonly-{TAG}"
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
def main():
    if RAW.exists():
        fail(f"exists {RAW}")
    RAW.mkdir(parents=True,exist_ok=False)
    (RAW/"selected-methods.json").write_text(json.dumps(METHODS,indent=1),encoding="utf-8")
    exp_doc=json.loads(EXPECTED.read_text())
    # pre: product 4 must match expected, test 3 must differ (adapted)
    for rel in ["scripts/run_drafting_synthesis_v2_interactive.py","scripts/survey_drafting_v2.py","scripts/survey_drafting_v2_base.py","scripts/survey_stage_validation_v2.py"]:
        if sha_file(TESTONLY_WORK/rel)!=exp_doc["files"][rel]["sha256"]:
            fail(f"product pre mismatch {rel}")
    (RAW/"pre-product-4-ok.txt").write_text("product 4 match expected777 (original code unchanged)\n",encoding="utf-8")
    # record adapted test pins (differ from expected for 3? Actually expected777 has original test pins, adapted will differ - record)
    pins={}
    for rel in ["tests/test_survey_architecture_v2.py","tests/test_survey_drafting_v2.py","tests/test_survey_drafting_basis_v2.py"]:
        pp=TESTONLY_WORK/rel
        pins[rel]={"bytes":pp.stat().st_size,"sha256":sha_file(pp)}
    (RAW/"testonly-pins.json").write_text(json.dumps(pins,indent=1,sort_keys=True),encoding="utf-8")
    print("pre product OK, testonly pins recorded",flush=True)
    env_base={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null","GIT_TERMINAL_PROMPT":"0","TMPDIR":"/tmp/opencode"}
    for v in ("GIT_DIR","GIT_WORK_TREE","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES","GIT_COMMON_DIR"):
        env_base.pop(v,None)
    rbind=subprocess.run([sys.executable,"-c","import scripts.survey_drafting_v2 as a, scripts.survey_drafting_v2_base as b, scripts.survey_stage_validation_v2 as c; print(a.__file__); print(b.__file__); print(c.__file__)"],cwd=str(TESTONLY_WORK),env=env_base,capture_output=True,text=True,timeout=120)
    (RAW/"binding-check-stdout.txt").write_text(rbind.stdout,encoding="utf-8")
    (RAW/"binding-check-stderr.txt").write_text(rbind.stderr,encoding="utf-8")
    (RAW/"binding-check-exit.txt").write_text(str(rbind.returncode),encoding="utf-8")
    if rbind.returncode!=0:
        fail(f"binding failed {rbind.stderr[:1000]}")
    for line in rbind.stdout.splitlines():
        if line.strip() and not line.strip().startswith(str(TESTONLY_WORK)):
            fail(f"binding not from TESTONLY {line}")
    print("binding OK testonly",flush=True)
    utc_start=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    epoch_start=int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    (RAW/"test-utc-start.txt").write_text(utc_start,encoding="utf-8")
    (RAW/"test-epoch-start.txt").write_text(str(epoch_start),encoding="utf-8")
    argv=[sys.executable,"-m","unittest"]+METHODS+["-v"]
    (RAW/"test-argv.json").write_text(json.dumps(argv,indent=1),encoding="utf-8")
    (RAW/"test-cwd.txt").write_text(str(TESTONLY_WORK),encoding="utf-8")
    (RAW/"test-env.json").write_text(json.dumps({k:env_base.get(k,"") for k in ["PYTHONDONTWRITEBYTECODE","GIT_NO_LAZY_FETCH","GIT_OPTIONAL_LOCKS","GIT_CONFIG_NOSYSTEM","GIT_CONFIG_GLOBAL","GIT_TERMINAL_PROMPT","TMPDIR"]},indent=1,sort_keys=True),encoding="utf-8")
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
    epoch_end=int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    (RAW/"test-stdout.txt").write_text(out,encoding="utf-8")
    (RAW/"test-stderr.txt").write_text(err,encoding="utf-8")
    (RAW/"test-exit.txt").write_text(str(proc.returncode),encoding="utf-8")
    (RAW/"test-utc-end.txt").write_text(utc_end,encoding="utf-8")
    (RAW/"test-epoch-end.txt").write_text(str(epoch_end),encoding="utf-8")
    (RAW/"test-wall.txt").write_text(str(wall),encoding="utf-8")
    print(f"exit {proc.returncode} wall {wall:.3f}",flush=True)
    print(err[-3000:],flush=True)
    if proc.returncode!=0:
        fail(f"testonly 5 exit {proc.returncode}, preserved, STOP (no retry)")
    # post: product still unchanged
    for rel in ["scripts/run_drafting_synthesis_v2_interactive.py","scripts/survey_drafting_v2.py","scripts/survey_drafting_v2_base.py","scripts/survey_stage_validation_v2.py"]:
        if sha_file(TESTONLY_WORK/rel)!=exp_doc["files"][rel]["sha256"]:
            fail(f"post product changed {rel}")
    (RAW/"post-product-4-ok.txt").write_text(f"post product 4 unchanged, exit 0, wall {wall}\n",encoding="utf-8")
    print("post product OK",flush=True)
    (RAW/"run-summary.json").write_text(json.dumps({"methods":len(METHODS),"exit":proc.returncode,"wall":wall,"utc_start":utc_start,"utc_end":utc_end,"pid":proc.pid,"adaptation":"test-only current-epoch (3 test files, product unchanged)","binding":"TESTONLY_WORK"},indent=1,sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    main()
