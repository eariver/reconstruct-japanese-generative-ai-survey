#!/usr/bin/env python3
"""Meaningful affected 8 on NEW complete CURRENT4daf copy (original code, no adaptation)."""
import datetime, hashlib, json, os, pathlib, subprocess, sys, time
TAG="20261213T180001Z"
BASE_NEW=pathlib.Path("/tmp/opencode/newruntime")
CURRENT_WORK=BASE_NEW/f"verify-current-4daf-{TAG}/candidate-work"
RAW=BASE_NEW/f"affected-8-current-{TAG}"
METHODS=[
 "tests.test_survey_drafting_historical_json_binding_v2.DraftHistoricalJsonBindingV2Tests.test_compact_historical_bytes_bind_without_current_reserialization",
 "tests.test_survey_drafting_historical_json_binding_v2.DraftHistoricalJsonBindingV2Tests.test_partial_authority_missing_accepted_tree_fails_closed",
 "tests.test_survey_drafting_historical_json_binding_v2.DraftHistoricalJsonBindingV2Tests.test_exact_raw_card_byte_drift_fails_closed",
 "tests.test_survey_cross_package_synthesis_v2.CrossPackageSynthesisReferenceTests.test_direct_evidence_package_is_not_reclassified",
 "tests.test_survey_cross_package_synthesis_v2.CrossPackageSynthesisReferenceTests.test_direct_package_delegates_to_frozen_implementation",
 "tests.test_survey_interactive_drafting_cross_package_refs_v2.InteractiveDraftingCrossPackageRefsTests.test_ordinary_package_resolves_from_its_evidence_inputs",
 "tests.test_survey_interactive_drafting_cross_package_refs_v2.InteractiveDraftingCrossPackageRefsTests.test_final_cross_package_synthesis_resolves_supporting_evidence_inputs",
 "tests.test_survey_stage_validation_v2.SurveyStageValidationV2Tests.test_draft_stage_validator_requires_paired_package_and_result_authorities",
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
    # pre777 all777
    for rel in sorted(exp_doc["files"].keys()):
        pp=CURRENT_WORK/rel
        if not pp.is_file():
            fail(f"pre missing {rel}")
        if sha_file(pp)!=exp_doc["files"][rel]["sha256"]:
            fail(f"pre mismatch {rel}")
    (RAW/"pre777-ok.txt").write_text("pre777 777/777 match\n",encoding="utf-8")
    print("pre777 OK",flush=True)
    pins={}
    for rel in ["scripts/run_drafting_synthesis_v2_interactive.py","scripts/survey_drafting_v2.py","scripts/survey_drafting_v2_base.py","scripts/survey_stage_validation_v2.py","tests/test_draft_basis_scaling_repair_v2.py"]:
        pp=CURRENT_WORK/rel
        pins[rel]={"bytes":pp.stat().st_size,"sha256":sha_file(pp),"git_mode":"100644","physical_mode":oct(pp.stat().st_mode & 0o777),"file":str(pp)}
    (RAW/"source-bindings.json").write_text(json.dumps(pins,indent=1,sort_keys=True),encoding="utf-8")
    env_base={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null","GIT_TERMINAL_PROMPT":"0","TMPDIR":"/tmp/opencode"}
    for v in ("GIT_DIR","GIT_WORK_TREE","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES","GIT_COMMON_DIR"):
        env_base.pop(v,None)
    rbind=subprocess.run([sys.executable,"-c","import scripts.survey_drafting_v2 as a, scripts.survey_drafting_v2_base as b, scripts.survey_stage_validation_v2 as c, scripts.run_drafting_synthesis_v2_interactive as d; print(a.__file__); print(b.__file__); print(c.__file__); print(d.__file__)"],cwd=str(CURRENT_WORK),env=env_base,capture_output=True,text=True,timeout=120)
    (RAW/"binding-check-stdout.txt").write_text(rbind.stdout,encoding="utf-8")
    (RAW/"binding-check-stderr.txt").write_text(rbind.stderr,encoding="utf-8")
    (RAW/"binding-check-exit.txt").write_text(str(rbind.returncode),encoding="utf-8")
    if rbind.returncode!=0:
        fail(f"binding failed {rbind.stderr[:1000]}")
    for line in rbind.stdout.splitlines():
        if line.strip() and not line.strip().startswith(str(CURRENT_WORK)):
            fail(f"binding not from CURRENT {line}")
    print("binding OK",flush=True)
    utc_start=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    epoch_start=int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    (RAW/"test-utc-start.txt").write_text(utc_start,encoding="utf-8")
    (RAW/"test-epoch-start.txt").write_text(str(epoch_start),encoding="utf-8")
    argv=[sys.executable,"-m","unittest"]+METHODS+["-v"]
    (RAW/"test-argv.json").write_text(json.dumps(argv,indent=1),encoding="utf-8")
    (RAW/"test-cwd.txt").write_text(str(CURRENT_WORK),encoding="utf-8")
    (RAW/"test-env.json").write_text(json.dumps({k:env_base.get(k,"") for k in ["PYTHONDONTWRITEBYTECODE","GIT_NO_LAZY_FETCH","GIT_OPTIONAL_LOCKS","GIT_CONFIG_NOSYSTEM","GIT_CONFIG_GLOBAL","GIT_TERMINAL_PROMPT","TMPDIR"]},indent=1,sort_keys=True),encoding="utf-8")
    t0=time.time()
    proc=subprocess.Popen(argv,cwd=str(CURRENT_WORK),env=env_base,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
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
    print(err[-2000:],flush=True)
    if proc.returncode!=0:
        fail(f"affected 8 exit {proc.returncode}, preserved, STOP")
    for rel in sorted(exp_doc["files"].keys()):
        if sha_file(CURRENT_WORK/rel)!=exp_doc["files"][rel]["sha256"]:
            fail(f"post mismatch {rel}")
    (RAW/"post777-ok.txt").write_text(f"post777 777/777 match, exit 0, wall {wall}\n",encoding="utf-8")
    print("post777 OK",flush=True)
    (RAW/"run-summary.json").write_text(json.dumps({"methods":len(METHODS),"exit":proc.returncode,"wall":wall,"utc_start":utc_start,"utc_end":utc_end,"pid":proc.pid,"pre777":"777/777","post777":"777/777","binding":"CURRENT_WORK"},indent=1,sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    main()
