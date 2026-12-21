#!/usr/bin/env python3
"""Run final 5 adapted methods ONCE on NEW test-only final version."""
import datetime, hashlib, json, os, pathlib, subprocess, sys, time
TAG_NEW="20261214T134915Z"
BASE=pathlib.Path("/tmp/opencode/newruntime")
WORK=BASE/f"testonly-final-{TAG_NEW}/candidate-work"
RAW=BASE/f"final-5-{TAG_NEW}"
METHODS=[
 "tests.test_survey_drafting_basis_v2.DraftingEffectiveDiscoveryBasisTests.test_direct_basis_resolution_is_identity",
 "tests.test_survey_drafting_basis_v2.DraftingEffectiveDiscoveryBasisTests.test_derived_expansion_from_root_caller_passes",
 "tests.test_survey_drafting_basis_v2.DraftingEffectiveDiscoveryBasisTests.test_cross_package_synthesis_shares_effective_basis",
 "tests.test_survey_drafting_v2.SurveyDraftingV2Tests.test_weekly_and_thematic_share_generic_draft_contract_without_dummy_fields",
 "tests.test_survey_drafting_integrity_v2.SurveyDraftingIntegrityV2Tests.test_synthesis_rejects_forged_embedded_evidence_even_if_result_rebinds_to_package",
]
EXPECTED_FROZEN={
 "scripts/run_drafting_synthesis_v2_interactive.py": "d2314ebbc12292c4b5447b8d42d186cfe7abe87ff4fd625c256da911cb4b6e0d",
 "scripts/survey_drafting_v2.py": "73f85ef4a349cbe2f6f82668a8b61991794c53525279843e20a11aa39119a532",
 "scripts/survey_drafting_v2_base.py": "48aec3ddbc6a5ac08b0420fb0c46b13f0965efb829ba344f0a4aabdcc4cbd271",
 "scripts/survey_stage_validation_v2.py": "cd0fa5c8a6a0cf590fe01ce5e067936effef0a995241c5dedb8fd4229bf06c3c",
}
def sha_file(p):
    import hashlib as h
    hh=h.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(65536), b""): hh.update(c)
    return hh.hexdigest()
def fail(m):
    print(f"STOP: {m}", file=sys.stderr); sys.exit(1)
if RAW.exists():
    fail("RAW exists")
RAW.mkdir(parents=True, exist_ok=False)
(RAW/"selected-methods.json").write_text(json.dumps(METHODS,indent=1),encoding="utf-8")
# pre: product 4 must match frozen 4daf (shipping unchanged)
for rel,exp in EXPECTED_FROZEN.items():
    got=sha_file(WORK/rel)
    if got!=exp:
        fail(f"pre product mismatch {rel} {got} vs {exp}")
(RAW/"pre-product-4-ok.txt").write_text("pre product 4 match frozen 4daf (shipping unchanged)\n",encoding="utf-8")
# pre: test 4 pins (3 fixture-HEAD + integrity regex) record
test_pins={}
for rel in ["tests/test_survey_architecture_v2.py","tests/test_survey_drafting_v2.py","tests/test_survey_drafting_basis_v2.py","tests/test_survey_drafting_integrity_v2.py"]:
    pp=WORK/rel
    test_pins[rel]={"bytes":pp.stat().st_size,"sha256":sha_file(pp)}
(RAW/"pre-test-4-pins.json").write_text(json.dumps(test_pins,indent=1,sort_keys=True),encoding="utf-8")
print("pre pins recorded",flush=True)
env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null","GIT_TERMINAL_PROMPT":"0","TMPDIR":"/tmp/opencode"}
for v in ("GIT_DIR","GIT_WORK_TREE","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES","GIT_COMMON_DIR"):
    env.pop(v,None)
# binding check: loaded modules must be from WORK
rbind=subprocess.run([sys.executable,"-c","import scripts.survey_drafting_v2 as a, scripts.survey_drafting_v2_base as b, scripts.survey_stage_validation_v2 as c, scripts.run_drafting_synthesis_v2_interactive as d; print(a.__file__); print(b.__file__); print(c.__file__); print(d.__file__)"],cwd=str(WORK),env=env,capture_output=True,text=True,timeout=120)
(RAW/"binding-check-stdout.txt").write_text(rbind.stdout,encoding="utf-8")
(RAW/"binding-check-stderr.txt").write_text(rbind.stderr,encoding="utf-8")
(RAW/"binding-check-exit.txt").write_text(str(rbind.returncode),encoding="utf-8")
if rbind.returncode!=0:
    fail(f"binding failed {rbind.stderr[:1000]}")
for line in rbind.stdout.splitlines():
    if line.strip() and not line.strip().startswith(str(WORK)):
        fail(f"binding not from WORK {line}")
print("binding OK from final testonly WORK",flush=True)
utc_start=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
epoch_start=int(datetime.datetime.now(datetime.timezone.utc).timestamp())
(RAW/"test-utc-start.txt").write_text(utc_start,encoding="utf-8")
(RAW/"test-epoch-start.txt").write_text(str(epoch_start),encoding="utf-8")
argv=[sys.executable,"-m","unittest"]+METHODS+["-v"]
(RAW/"test-argv.json").write_text(json.dumps(argv,indent=1),encoding="utf-8")
(RAW/"test-cwd.txt").write_text(str(WORK),encoding="utf-8")
(RAW/"test-env.json").write_text(json.dumps({k:env.get(k,"") for k in ["PYTHONDONTWRITEBYTECODE","GIT_NO_LAZY_FETCH","GIT_OPTIONAL_LOCKS","GIT_CONFIG_NOSYSTEM","GIT_CONFIG_GLOBAL","GIT_TERMINAL_PROMPT","TMPDIR"]},indent=1,sort_keys=True),encoding="utf-8")
t0=time.time()
proc=subprocess.Popen(argv,cwd=str(WORK),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
(RAW/"test-pid.txt").write_text(str(proc.pid),encoding="utf-8")
print(f"PID {proc.pid} UTC {utc_start}",flush=True)
try:
    out,err=proc.communicate(timeout=1200)
except subprocess.TimeoutExpired:
    proc.kill()
    out,err=proc.communicate()
    (RAW/"test-stdout.txt").write_text(out,encoding="utf-8")
    (RAW/"test-stderr.txt").write_text(err,encoding="utf-8")
    (RAW/"test-exit.txt").write_text("TIMEOUT",encoding="utf-8")
    fail("timeout, preserved STOP")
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
# numeric reporting required: parse Ran X tests, OK/FAILED
# do not invent; record actual
if proc.returncode!=0:
    fail(f"final 5 exit {proc.returncode}, preserved STOP no further retry")
# post: product still unchanged, test pins unchanged (no mutation by tests)
for rel,exp in EXPECTED_FROZEN.items():
    if sha_file(WORK/rel)!=exp:
        fail(f"post product mutated {rel}")
(RAW/"post-product-4-ok.txt").write_text(f"post product 4 unchanged, exit 0, wall {wall}\n",encoding="utf-8")
post_test={}
for rel in ["tests/test_survey_architecture_v2.py","tests/test_survey_drafting_v2.py","tests/test_survey_drafting_basis_v2.py","tests/test_survey_drafting_integrity_v2.py"]:
    post_test[rel]=sha_file(WORK/rel)
    if post_test[rel]!=test_pins[rel]["sha256"]:
        fail(f"post test mutated {rel}")
(RAW/"post-test-4-ok.txt").write_text("post test 4 unchanged (no mutation by tests)\n",encoding="utf-8")
print("post pins OK",flush=True)
(RAW/"run-summary.json").write_text(json.dumps({"methods":METHODS,"exit":proc.returncode,"wall":wall,"utc_start":utc_start,"utc_end":utc_end,"pid":proc.pid,"pre_product":"4/4 frozen 4daf","post_product":"4/4 unchanged","binding":"WORK"},indent=1,sort_keys=True),encoding="utf-8")
