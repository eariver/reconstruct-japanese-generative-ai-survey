#!/usr/bin/env python3
"""Genuine applicable Longform CURRENT via High U (prepare/finalize) on NEW CURRENT4daf, not weekly-only helper."""
import datetime, hashlib, json, os, pathlib, shutil, subprocess, sys, time, importlib.util
TAG="20261213T180001Z"
BASE_NEW=pathlib.Path("/tmp/opencode/newruntime")
CURRENT_WORK=BASE_NEW/f"verify-current-4daf-{TAG}/candidate-work"
RAW_BASE=BASE_NEW/f"longform-current-{TAG}"
RAW=RAW_BASE/"raw"
DATA=RAW_BASE/"data"
FROZEN_PINS={
 "scripts/run_drafting_synthesis_v2_interactive.py": "d2314ebbc12292c4b5447b8d42d186cfe7abe87ff4fd625c256da911cb4b6e0d",
 "scripts/survey_drafting_v2.py": "73f85ef4a349cbe2f6f82668a8b61991794c53525279843e20a11aa39119a532",
 "scripts/survey_drafting_v2_base.py": "48aec3ddbc6a5ac08b0420fb0c46b13f0965efb829ba344f0a4aabdcc4cbd271",
 "scripts/survey_stage_validation_v2.py": "cd0fa5c8a6a0cf590fe01ce5e067936effef0a995241c5dedb8fd4229bf06c3c",
}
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
    if RAW_BASE.exists():
        fail(f"exists {RAW_BASE}")
    RAW.mkdir(parents=True,exist_ok=False)
    DATA.mkdir(parents=True,exist_ok=False)
    for rel,exp in FROZEN_PINS.items():
        if sha_file(CURRENT_WORK/rel)!=exp:
            fail(f"CURRENT pin mismatch {rel}")
    print("CURRENT 4/4 frozen OK",flush=True)
    # import helper from CURRENT_WORK (ensures _candidate_root=CURRENT_WORK)
    sys.path.insert(0,str(CURRENT_WORK))
    spec=importlib.util.spec_from_file_location("phase_s_helper",str(CURRENT_WORK/"tests/test_versioned_renewal_source_phase_s.py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    Scratch=mod.Scratch
    _basis_for=mod._basis_for
    # for High U, need _fresh_checks_for_u, high, src
    # Scratch creates NEW independent fixture DB (inert origin, normal hooks, no empty, no global config)
    env=scrub_env()
    os.environ["GIT_AUTHOR_NAME"]="draft-basis-longform-current-180001Z"
    os.environ["GIT_AUTHOR_EMAIL"]="longform-current@example.invalid"
    os.environ["GIT_COMMITTER_NAME"]="draft-basis-longform-current-180001Z"
    os.environ["GIT_COMMITTER_EMAIL"]="longform-current@example.invalid"
    start_utc=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    start_epoch=int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    (RAW/"run-start-utc.txt").write_text(start_utc,encoding="utf-8")
    (RAW/"run-start-epoch.txt").write_text(str(start_epoch),encoding="utf-8")
    (RAW/"run-cwd.txt").write_text(str(CURRENT_WORK),encoding="utf-8")
    (RAW/"run-argv.json").write_text(json.dumps(sys.argv,indent=1),encoding="utf-8")
    (RAW/"run-env.json").write_text(json.dumps({k:os.environ.get(k,"") for k in ["PYTHONDONTWRITEBYTECODE","GIT_NO_LAZY_FETCH","GIT_OPTIONAL_LOCKS","GIT_CONFIG_NOSYSTEM","GIT_CONFIG_GLOBAL","GIT_TERMINAL_PROMPT","TMPDIR","GIT_AUTHOR_NAME","GIT_AUTHOR_EMAIL","GIT_COMMITTER_NAME","GIT_COMMITTER_EMAIL"]},indent=1,sort_keys=True),encoding="utf-8")
    (RAW/"run-pid.txt").write_text(str(os.getpid()),encoding="utf-8")
    print(f"longform start {start_utc} PID {os.getpid()}",flush=True)
    sc=Scratch("current-proof-4daf-lf-180001Z","longform")
    (RAW/"fixture-head.txt").write_text(sc.head,encoding="utf-8")
    (RAW/"fixture-issue-prop.json").write_text(json.dumps({"issue":sc.issue,"prop":sc.prop},indent=1),encoding="utf-8")
    (RAW/"fixture-epoch.json").write_text(json.dumps({"fixture_head":sc.head,"kind":"longform","tag":sc.tag,"base":str(sc.base)},indent=1),encoding="utf-8")
    # verify 4 pins in fixture (copied from CURRENT via _copy_tree_no_git)
    fpins={}
    for rel,exp in FROZEN_PINS.items():
        pp=sc.work/rel
        got=sha_file(pp)
        fpins[rel]={"bytes":pp.stat().st_size,"sha256":got,"expected_4daf":exp,"ok":got==exp,"physical_mode":oct(pp.stat().st_mode & 0o777),"full_mode":oct(pp.stat().st_mode)}
    (RAW/"fixture-pins.json").write_text(json.dumps(fpins,indent=1,sort_keys=True),encoding="utf-8")
    if not all(v["ok"] for v in fpins.values()):
        fail(f"fixture pins mismatch {fpins}")
    print(f"fixture 4/4 OK head {sc.head} issue {sc.issue} prop {sc.prop}",flush=True)
    # ls-files count
    ls=subprocess.run(["git","ls-files","-s","--","scripts","schemas","config","templates","tests","docs",".github"],cwd=str(sc.work),capture_output=True,text=True,timeout=60,env={**os.environ,"GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null"})
    (RAW/"fixture-ls-files-count.txt").write_text(str(len([l for l in ls.stdout.splitlines() if l.strip()])),encoding="utf-8")
    # loaded files must be from fixture work
    for m in [m for m in list(sys.modules.keys()) if m=="scripts" or m.startswith("scripts.")]:
        sys.modules.pop(m,None)
    if str(CURRENT_WORK) in sys.path:
        sys.path.remove(str(CURRENT_WORK))
    sys.path.insert(0,str(sc.work))
    import scripts.survey_versioned_renewal_source_v2 as src
    import scripts.survey_versioned_renewal_history_v2 as hist
    import scripts.survey_versioned_renewal_v2 as high
    loaded={"survey_versioned_renewal_source_v2":src.__file__,"survey_versioned_renewal_history_v2":hist.__file__,"survey_versioned_renewal_v2":high.__file__}
    (RAW/"loaded-files.json").write_text(json.dumps(loaded,indent=1),encoding="utf-8")
    for k,v in loaded.items():
        if not v.startswith(str(sc.work)):
            fail(f"loaded not from fixture {k}: {v}")
    print("loaded from fixture OK",flush=True)
    # registry membership actual (not guess)
    cfg=json.loads((sc.work/"config/survey-production-v2.json").read_text())
    pipeline=cfg["contract_files"]["pipeline"]
    quality=cfg["contract_files"]["quality"]
    control_roots=cfg.get("implementation_control_roots",[])
    try:
        fam=hist._derive_current_family_from_disk(sc.work,"test current family")
    except Exception as e:
        fail(f"derive family failed: {e}")
    route_probe="LONGFORM_GENERATED_V1"
    try:
        closure_names=list(hist._expected_receipt_closure(route_probe,fam))
    except Exception as e:
        fail(f"closure derive failed: {e}")
    CHANGED4=list(FROZEN_PINS.keys())
    membership={}
    for rel in CHANGED4:
        in_pipe=rel in pipeline
        in_ctrl=any(rel==cr or rel.startswith(cr.rstrip("/")+ "/") for cr in control_roots)
        in_closure=rel in closure_names
        concl=("control-root-only" if (in_ctrl and not in_closure and not in_pipe) else ("closure-ROW" if in_closure else "other"))
        membership[rel]={"in_pipeline":in_pipe,"in_control_roots":in_ctrl,"in_closure":in_closure,"conclusion":concl}
    registry_report={"pipeline_len":len(pipeline),"quality_len":len(quality),"control_roots":control_roots,"derived_family":fam,"route_probe":route_probe,"closure_len":len(closure_names),"closure_sample":sorted(closure_names)[:5],"per_changed":membership}
    (RAW/"registry-membership.json").write_text(json.dumps(registry_report,indent=1,sort_keys=True),encoding="utf-8")
    print(f"registry fam {fam} closure_len {len(closure_names)} membership {membership}",flush=True)
    # route closure actual (not Weekly70 guess)
    try:
        fam2=hist._derive_current_family_from_disk(sc.work,"test current family")
        closure2=list(hist._expected_receipt_closure("LONGFORM_GENERATED_V1",fam2))
    except Exception as e:
        fail(f"route closure failed: {e}")
    (RAW/"route-closure.json").write_text(json.dumps({"route":"LONGFORM_GENERATED_V1","closure_len":len(closure2),"closure_sample":sorted(closure2)[:5],"family":fam2},indent=1),encoding="utf-8")
    print(f"Longform closure_len actual {len(closure2)} family {fam2} (not Weekly70 guess)",flush=True)
    # High U: prepare + fresh checks + finalize (genuine applicable Longform, synthetic labelled, no Human/publication quality)
    # Use _fresh_checks_for_u from helper (requires deterministic-checks.json, etc.)
    # Replicate _run_u("longform") but with explicit raw recording
    # Ensure sys.path has fixture work for high/src (already)
    state_rel=f"sources/{sc.issue}/production-state.json"
    live_before=sha_file(sc.work/state_rel)
    mspec_rel=f"sources/{sc.issue}/publication/v2/editorial-corrections/{sc.prop}/manuscript-spec.json"
    rid="high-u1-lf-180001Z-s"
    # prepare_renewal signature: prepare_renewal(root, state_path, renewal_id, "REUSE_TARGETS", mspec_rel, None, executor, recorded_at)
    prep=high.prepare_renewal(sc.work,state_rel,rid,"REUSE_TARGETS",mspec_rel,None,"phase-S-test (synthetic, non-genuine)","2026-10-24T14:00:00+00:00")
    basis_rel=prep["basis_path"]
    (RAW/"basis-proof-paths.json").write_text(json.dumps({"basis_rel":basis_rel},indent=1),encoding="utf-8")
    print(f"prepare basis {basis_rel}",flush=True)
    # fresh checks
    fresh_rel=mod._fresh_checks_for_u(sc)
    (RAW/"fresh-checks-rel.txt").write_text(fresh_rel,encoding="utf-8")
    print(f"fresh checks {fresh_rel}",flush=True)
    proof_rel=basis_rel.replace("renewal-basis.json","renewal-source-proof.json")
    fin=high.finalize_renewal(sc.work,state_rel,basis_rel,fresh_rel,None,None,"phase-S-test (synthetic, non-genuine)","2026-10-24T15:00:00+00:00")
    # verify finalize returned expected keys and files exist
    for key in ("receipt_path","build_record_path","bundle_path","gate_path","candidate_path","set_path","proof_path"):
        if key not in fin:
            fail(f"finalize missing {key}")
        if not (sc.work/fin[key]).is_file():
            fail(f"finalize artifact missing {key}: {fin[key]}")
    (RAW/"finalize-return.json").write_text(json.dumps({k:fin[k] for k in ("receipt_path","build_record_path","bundle_path","gate_path","candidate_path","set_path","proof_path")},indent=1,sort_keys=True),encoding="utf-8")
    print(f"finalize OK proof {fin['proof_path']}",flush=True)
    # verify proof path equals expected proof_rel? Should be same (finalize creates proof at proof_rel)
    if fin["proof_path"]!=proof_rel:
        # record but not fail if different? Actually should be same; if different, record and use fin's
        (RAW/"proof-path-note.txt").write_text(f"fin proof {fin['proof_path']} vs expected {proof_rel}\n",encoding="utf-8")
        proof_rel=fin["proof_path"]
    # update basis-proof paths with both
    basis_doc=json.loads((sc.work/basis_rel).read_bytes())
    route=basis_doc["generator_route"]
    if route!="LONGFORM_GENERATED_V1":
        fail(f"route not longform {route}")
    (RAW/"basis-proof-paths.json").write_text(json.dumps({"basis_rel":basis_rel,"proof_rel":proof_rel,"route":route},indent=1),encoding="utf-8")
    out=src.verify_renewal_source_proof(sc.work,basis_rel,proof_rel)
    if not out.get("CURRENT_PROOF_VALID"):
        fail(f"positive not CURRENT_PROOF_VALID: {out}")
    (RAW/"verify-positive.json").write_text(json.dumps({"CURRENT_PROOF_VALID":True,"basis":basis_rel,"proof":proof_rel,"route":route,"basis_file_sha256":out.get("basis_file_sha256"),"basis_self_sha256":out.get("basis_self_sha256")},indent=1),encoding="utf-8")
    shutil.copyfile(sc.work/basis_rel,DATA/"renewal-basis.json")
    shutil.copyfile(sc.work/proof_rel,DATA/"renewal-source-proof.json")
    print(f"positive CURRENT_PROOF_VALID route {route} closure {len(closure2)}",flush=True)
    # rerender equality (U viable, no full PDF cert)
    verdict=high.verify_renewal_rerender_equality(sc.work,basis_rel,proof_rel)
    if not (verdict.get("reader_equal") is True and verdict.get("trio_equal") is True):
        fail(f"rerender not equal: {verdict}")
    (RAW/"rerender-equality.json").write_text(json.dumps({"reader_equal":verdict.get("reader_equal"),"trio_equal":verdict.get("trio_equal"),"trio_digest":verdict.get("trio_digest")},indent=1),encoding="utf-8")
    print("rerender equality OK",flush=True)
    # drift: mutate control-root stage file (control-root-only, not closure-ROW per membership), SAME proof must refuse, no reseal
    stage_rel="scripts/survey_stage_validation_v2.py"
    stage_path=sc.work/stage_rel
    orig=stage_path.read_bytes()
    orig_sha=sha_file(stage_path)
    if orig_sha!=FROZEN_PINS[stage_rel]:
        fail(f"stage orig mismatch {orig_sha}")
    # confirm classification: should be control-root-only (not in closure) for Longform as well? Record actual, but require control-root true
    if not membership[stage_rel]["in_control_roots"]:
        fail(f"stage not in control_roots, cannot use as control-root drift")
    print(f"stage classification {membership[stage_rel]} (control-root drift, SAME proof)",flush=True)
    mutated=orig[:-1]+(b"X" if orig[-1:]!=b"X" else b"Y")
    stage_path.write_bytes(mutated)
    mutated_sha=sha_file(stage_path)
    (RAW/"stage-drift.json").write_text(json.dumps({"path":stage_rel,"orig_sha":orig_sha,"mutated_sha":mutated_sha,"note":membership[stage_rel]["conclusion"],"bytes":len(orig),"classification":membership[stage_rel]},indent=1),encoding="utf-8")
    try:
        src.verify_renewal_source_proof(sc.work,basis_rel,proof_rel)
        refused=False
        msg="UNEXPECTED PASS after stage drift (must refuse)"
    except Exception as e:
        refused=True
        msg=f"{getattr(e,'code',type(e).__name__)}: {e}"
    (RAW/"stage-drift-refusal.txt").write_text(msg,encoding="utf-8")
    if not (refused and ("BASIS_CURRENT_TOOL_DRIFT" in msg or "dirty working tree on control roots" in msg)):
        fail(f"drift must refuse BASIS_CURRENT_TOOL_DRIFT, got: {msg[:1000]}")
    print(f"drift refusal OK: {msg[:200]}",flush=True)
    # restore
    stage_path.write_bytes(orig)
    if sha_file(stage_path)!=orig_sha:
        fail("restore mismatch")
    out2=src.verify_renewal_source_proof(sc.work,basis_rel,proof_rel)
    if not out2.get("CURRENT_PROOF_VALID"):
        fail(f"restore not CURRENT_PROOF_VALID: {out2}")
    (RAW/"stage-restore-positive.json").write_text(json.dumps({"CURRENT_PROOF_VALID":True,"restored_sha":orig_sha},indent=1),encoding="utf-8")
    print("restore positive OK",flush=True)
    # ensure live State not mutated by finalize (U must not mutate live State)
    if sha_file(sc.work/state_rel)!=live_before:
        fail("finalize mutated live State")
    (RAW/"live-state-unchanged.txt").write_text("live State unchanged by finalize\n",encoding="utf-8")
    end_utc=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    end_epoch=int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    (RAW/"run-end-utc.txt").write_text(end_utc,encoding="utf-8")
    (RAW/"run-end-epoch.txt").write_text(str(end_epoch),encoding="utf-8")
    summary={"route":route,"closure_len":len(closure2),"family":fam2,"fixture_head":sc.head,"issue":sc.issue,"prop":sc.prop,"positive":True,"stage_drift_refused":refused,"stage_refusal_detail":msg[:500],"stage_restore_positive":True,"registry_per_changed":membership,"loaded_from_fixture":True,"pid":os.getpid(),"wall_s":end_epoch-start_epoch,"rerender_equal":True,"live_state_unchanged":True}
    (RAW/"run-summary.json").write_text(json.dumps(summary,indent=1,sort_keys=True),encoding="utf-8")
    print(json.dumps(summary,indent=1),flush=True)
    print("Longform CURRENT OK via High U, no reseal, no weekly-only helper, no full PDF cert",flush=True)
if __name__=="__main__":
    main()
