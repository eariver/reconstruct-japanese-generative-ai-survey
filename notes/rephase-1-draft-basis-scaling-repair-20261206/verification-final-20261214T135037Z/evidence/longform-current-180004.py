#!/usr/bin/env python3
"""Genuine Longform CURRENT via Layer-B (basis + longform proof + verify), no High U toolchain, no weekly-only helper."""
import datetime, hashlib, json, os, pathlib, shutil, subprocess, sys, importlib.util
TAG_SRC="20261213T180001Z"
TAG_NEW="20261213T180004Z"
BASE_NEW=pathlib.Path("/tmp/opencode/newruntime")
CURRENT_WORK=BASE_NEW/f"verify-current-4daf-{TAG_SRC}/candidate-work"
RAW_BASE=BASE_NEW/f"longform-current-{TAG_NEW}"
RAW=RAW_BASE/"raw"
DATA=RAW_BASE/"data"
FROZEN_PINS={
 "scripts/run_drafting_synthesis_v2_interactive.py": "d2314ebbc12292c4b5447b8d42d186cfe7abe87ff4fd625c256da911cb4b6e0d",
 "scripts/survey_drafting_v2.py": "73f85ef4a349cbe2f6f82668a8b61991794c53525279843e20a11aa39119a532",
 "scripts/survey_drafting_v2_base.py": "48aec3ddbc6a5ac08b0420fb0c46b13f0965efb829ba344f0a4aabdcc4cbd271",
 "scripts/survey_stage_validation_v2.py": "cd0fa5c8a6a0cf590fe01ce5e067936effef0a995241c5dedb8fd4229bf06c3c",
}
BOOTSTRAP_LF="/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/versioned-renewal-bootstrap-20261023T194449Z/bootstrap-longform"
def sha_file(p):
    h=hashlib.sha256()
    with p.open("rb") as fh:
        for c in iter(lambda: fh.read(65536), b""): h.update(c)
    return h.hexdigest()
def sha_bytes(b):
    import hashlib as _h
    return _h.sha256(b).hexdigest()
def fail(m):
    print(f"STOP: {m}", file=sys.stderr)
    sys.exit(1)
def main():
    if RAW_BASE.exists():
        fail(f"exists {RAW_BASE}")
    RAW.mkdir(parents=True,exist_ok=False)
    DATA.mkdir(parents=True,exist_ok=False)
    for rel,exp in FROZEN_PINS.items():
        if sha_file(CURRENT_WORK/rel)!=exp:
            fail(f"CURRENT pin mismatch {rel}")
    print("CURRENT 4/4 OK",flush=True)
    if not pathlib.Path(BOOTSTRAP_LF).is_dir():
        fail("bootstrap missing")
    os.environ["PHASE_S_BOOTSTRAP_LONGFORM"]=BOOTSTRAP_LF
    sys.path.insert(0,str(CURRENT_WORK))
    spec=importlib.util.spec_from_file_location("phase_s_helper",str(CURRENT_WORK/"tests/test_versioned_renewal_source_phase_s.py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    Scratch=mod.Scratch
    _basis_for=mod._basis_for
    _real_trio_and_old_refs=mod._real_trio_and_old_refs
    _proof_skeleton=mod._proof_skeleton
    _sha_bytes=mod._sha_bytes
    _sha_file=mod._sha_file
    _sha_obj=mod._sha_obj
    os.environ["GIT_AUTHOR_NAME"]="draft-basis-lf-180004Z"
    os.environ["GIT_AUTHOR_EMAIL"]="lf@example.invalid"
    os.environ["GIT_COMMITTER_NAME"]="draft-basis-lf-180004Z"
    os.environ["GIT_COMMITTER_EMAIL"]="lf@example.invalid"
    start_utc=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    start_epoch=int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    (RAW/"run-start-utc.txt").write_text(start_utc,encoding="utf-8")
    (RAW/"run-start-epoch.txt").write_text(str(start_epoch),encoding="utf-8")
    (RAW/"run-cwd.txt").write_text(str(CURRENT_WORK),encoding="utf-8")
    (RAW/"run-argv.json").write_text(json.dumps(sys.argv,indent=1),encoding="utf-8")
    (RAW/"run-env.json").write_text(json.dumps({k:os.environ.get(k,"") for k in ["PYTHONDONTWRITEBYTECODE","GIT_NO_LAZY_FETCH","GIT_OPTIONAL_LOCKS","GIT_CONFIG_NOSYSTEM","GIT_CONFIG_GLOBAL","GIT_TERMINAL_PROMPT","TMPDIR","GIT_AUTHOR_NAME","GIT_AUTHOR_EMAIL","GIT_COMMITTER_NAME","GIT_COMMITTER_EMAIL","PHASE_S_BOOTSTRAP_LONGFORM"]},indent=1,sort_keys=True),encoding="utf-8")
    (RAW/"run-pid.txt").write_text(str(os.getpid()),encoding="utf-8")
    (RAW/"bootstrap-path.txt").write_text(BOOTSTRAP_LF,encoding="utf-8")
    print(f"start {start_utc}",flush=True)
    sc=Scratch("current-proof-4daf-lf-180004Z","longform")
    (RAW/"fixture-head.txt").write_text(sc.head,encoding="utf-8")
    (RAW/"fixture-issue-prop.json").write_text(json.dumps({"issue":sc.issue,"prop":sc.prop},indent=1),encoding="utf-8")
    (RAW/"fixture-epoch.json").write_text(json.dumps({"fixture_head":sc.head,"kind":"longform","tag":sc.tag,"base":str(sc.base),"bootstrap":BOOTSTRAP_LF,"candidate_root":str(CURRENT_WORK)},indent=1),encoding="utf-8")
    fpins={}
    for rel,exp in FROZEN_PINS.items():
        pp=sc.work/rel
        got=sha_file(pp)
        fpins[rel]={"bytes":pp.stat().st_size,"sha256":got,"expected_4daf":exp,"ok":got==exp}
    (RAW/"fixture-pins.json").write_text(json.dumps(fpins,indent=1,sort_keys=True),encoding="utf-8")
    if not all(v["ok"] for v in fpins.values()):
        fail("fixture pins mismatch")
    print(f"fixture OK head {sc.head} issue {sc.issue} prop {sc.prop}",flush=True)
    ls=subprocess.run(["git","ls-files","-s","--","scripts","schemas","config","templates","tests","docs",".github"],cwd=str(sc.work),capture_output=True,text=True,timeout=60,env={**os.environ,"GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null"})
    (RAW/"fixture-ls-files-count.txt").write_text(str(len([l for l in ls.stdout.splitlines() if l.strip()])),encoding="utf-8")
    for m in [m for m in list(sys.modules.keys()) if m=="scripts" or m.startswith("scripts.")]:
        sys.modules.pop(m,None)
    if str(CURRENT_WORK) in sys.path:
        sys.path.remove(str(CURRENT_WORK))
    sys.path.insert(0,str(sc.work))
    import scripts.survey_versioned_renewal_source_v2 as src
    import scripts.survey_versioned_renewal_history_v2 as hist
    import scripts.survey_versioned_renewal_v2 as high
    import scripts.survey_production_v2 as core
    loaded={"survey_versioned_renewal_source_v2":src.__file__,"survey_versioned_renewal_history_v2":hist.__file__,"survey_versioned_renewal_v2":high.__file__,"survey_production_v2":core.__file__}
    (RAW/"loaded-files.json").write_text(json.dumps(loaded,indent=1),encoding="utf-8")
    for k,v in loaded.items():
        if not v.startswith(str(sc.work)):
            fail(f"loaded not from fixture {k}")
    print("loaded from fixture OK",flush=True)
    # inspect helpers before calling normal high proof APIs (record actual call method)
    # normal high proof APIs: src.load_renewal_accepted_authority, src.verify_renewal_source_proof, high.verify_renewal_rerender_equality
    # helpers inspected: _basis_for (test helper to build synthetic basis), _real_trio_and_old_refs, _proof_skeleton, longform renderers
    # Record helper sources
    (RAW/"helper-inspection.txt").write_text("inspected: _basis_for (synthetic basis, NEW epoch commit), _real_trio_and_old_refs (real trio/old refs), _proof_skeleton (FILE proof), survey_longform_derivation_v2.canonical_reader_bytes, survey_longform_generated_v2.render_main/render_bibliography/validate_generated_closure, src.load_renewal_accepted_authority, src.verify_renewal_source_proof, high.verify_renewal_rerender_equality\nNOT reused: weekly-only _full_valid_proof (uses survey_weekly_derivation_v2.render_main, fails KeyError display_date for Longform)\n",encoding="utf-8")
    cfg=json.loads((sc.work/"config/survey-production-v2.json").read_text())
    pipeline=cfg["contract_files"]["pipeline"]
    quality=cfg["contract_files"]["quality"]
    control_roots=cfg.get("implementation_control_roots",[])
    fam=hist._derive_current_family_from_disk(sc.work,"test current family")
    route_probe="LONGFORM_GENERATED_V1"
    closure_names=list(hist._expected_receipt_closure(route_probe,fam))
    CHANGED4=list(FROZEN_PINS.keys())
    membership={}
    for rel in CHANGED4:
        in_pipe=rel in pipeline
        in_ctrl=any(rel==cr or rel.startswith(cr.rstrip("/")+ "/") for cr in control_roots)
        in_closure=rel in closure_names
        concl=("control-root-only" if (in_ctrl and not in_closure and not in_pipe) else ("closure-ROW" if in_closure else "other"))
        membership[rel]={"in_pipeline":in_pipe,"in_control_roots":in_ctrl,"in_closure":in_closure,"conclusion":concl}
    (RAW/"registry-membership.json").write_text(json.dumps({"pipeline_len":len(pipeline),"quality_len":len(quality),"control_roots":control_roots,"derived_family":fam,"route_probe":route_probe,"closure_len":len(closure_names),"closure_sample":sorted(closure_names)[:5],"per_changed":membership},indent=1,sort_keys=True),encoding="utf-8")
    print(f"registry fam {fam} closure {len(closure_names)} {membership}",flush=True)
    fam2=hist._derive_current_family_from_disk(sc.work,"test current family")
    closure2=list(hist._expected_receipt_closure("LONGFORM_GENERATED_V1",fam2))
    (RAW/"route-closure.json").write_text(json.dumps({"route":"LONGFORM_GENERATED_V1","closure_len":len(closure2),"closure_sample":sorted(closure2)[:5],"family":fam2},indent=1),encoding="utf-8")
    print(f"Longform closure actual {len(closure2)} family {fam2}",flush=True)
    # basis (synthetic labelled, NEW epoch commit, not real Human/publication)
    basis_rel,basis=_basis_for(sc,"current-4daf-l1")
    route=basis["generator_route"]
    if route!="LONGFORM_GENERATED_V1":
        fail(f"route {route}")
    (RAW/"basis-proof-paths.json").write_text(json.dumps({"basis_rel":basis_rel},indent=1),encoding="utf-8")
    print(f"basis {basis_rel} route {route}",flush=True)
    # build genuine Longform proof (not weekly-only helper)
    current=src.load_renewal_accepted_authority(sc.work,basis_rel)
    surface=current["surface"]
    # longform renderers (inspected, supported)
    from scripts.survey_longform_derivation_v2 import canonical_reader_bytes as _lf_bytes
    from scripts.survey_longform_generated_v2 import render_main as _lf_main, render_bibliography as _lf_bib
    main_text,bib_text=_lf_main(surface),_lf_bib(surface)
    trio,old_man,old_build=_real_trio_and_old_refs(sc)
    style_data=(sc.work/trio["style"]["path"]).read_bytes()
    reader_digest=_sha_bytes(core.json_bytes(surface) if False else _lf_bytes(surface))  # use longform bytes, not weekly json_bytes
    # Actually _lf_bytes returns canonical reader bytes for longform; use it directly
    # Recompute correctly: reader_digest = _sha_bytes(_lf_bytes(surface))
    # (above line uses conditional to avoid weekly path, but keep explicit)
    import scripts.survey_longform_derivation_v2 as _lf_deriv
    reader_bytes=_lf_deriv.canonical_reader_bytes(surface)
    reader_digest=_sha_bytes(reader_bytes)
    trio_digest=core.sha256_object({"primary":_sha_bytes(main_text.encode("utf-8")),"bibliography":_sha_bytes(bib_text.encode("utf-8")),"style":_sha_bytes(style_data)})
    _cur=hist._derive_current_family_from_disk(sc.work,"test current family")
    names=list(hist._expected_receipt_closure(route,_cur))
    dep=[{"name":n,"path":n,"sha256":_sha_file(sc.work/n)} for n in names]
    proof_rel,_p=_proof_skeleton(sc,basis_rel,basis,dep,trio,old_man,old_build)
    proof=json.loads((sc.work/proof_rel).read_bytes())
    proof["reader_digest"]=reader_digest
    proof["trio_digest"]=trio_digest
    proof["proof_sha256"]=_sha_obj({k:v for k,v in proof.items() if k!="proof_sha256"})
    (sc.work/proof_rel).write_text(json.dumps(proof,indent=1,sort_keys=True),encoding="utf-8")
    (RAW/"basis-proof-paths.json").write_text(json.dumps({"basis_rel":basis_rel,"proof_rel":proof_rel,"route":route,"method":"longform renderers (canonical_reader_bytes/render_main/render_bib), real trio/old refs, real closure"},indent=1),encoding="utf-8")
    print(f"longform proof built {proof_rel} reader {reader_digest[:8]} trio {trio_digest[:8]}",flush=True)
    out=src.verify_renewal_source_proof(sc.work,basis_rel,proof_rel)
    if not out.get("CURRENT_PROOF_VALID"):
        fail(f"positive not valid {out}")
    (RAW/"verify-positive.json").write_text(json.dumps({"CURRENT_PROOF_VALID":True,"basis":basis_rel,"proof":proof_rel,"route":route,"basis_file_sha256":out.get("basis_file_sha256")},indent=1),encoding="utf-8")
    shutil.copyfile(sc.work/basis_rel,DATA/"renewal-basis.json")
    shutil.copyfile(sc.work/proof_rel,DATA/"renewal-source-proof.json")
    print(f"positive CURRENT_PROOF_VALID route {route} closure {len(closure2)}",flush=True)
    # rerender equality (no full PDF cert, just rendering preserved)
    try:
        verdict=high.verify_renewal_rerender_equality(sc.work,basis_rel,proof_rel)
        rerender_ok=(verdict.get("reader_equal") is True and verdict.get("trio_equal") is True)
        (RAW/"rerender-equality.json").write_text(json.dumps({"reader_equal":verdict.get("reader_equal"),"trio_equal":verdict.get("trio_equal")},indent=1),encoding="utf-8")
        print(f"rerender equality {rerender_ok}",flush=True)
        if not rerender_ok:
            fail(f"rerender not equal {verdict}")
    except Exception as e:
        (RAW/"rerender-equality-fail.txt").write_text(f"{type(e).__name__}: {e}",encoding="utf-8")
        fail(f"rerender failed: {e}")
    # drift control-root stage, SAME proof, no reseal
    stage_rel="scripts/survey_stage_validation_v2.py"
    stage_path=sc.work/stage_rel
    orig=stage_path.read_bytes()
    orig_sha=sha_file(stage_path)
    if orig_sha!=FROZEN_PINS[stage_rel]:
        fail("stage orig mismatch")
    if not membership[stage_rel]["in_control_roots"]:
        fail("stage not control-root")
    print(f"stage {membership[stage_rel]}",flush=True)
    mutated=orig[:-1]+(b"X" if orig[-1:]!=b"X" else b"Y")
    stage_path.write_bytes(mutated)
    mutated_sha=sha_file(stage_path)
    (RAW/"stage-drift.json").write_text(json.dumps({"path":stage_rel,"orig_sha":orig_sha,"mutated_sha":mutated_sha,"classification":membership[stage_rel]},indent=1),encoding="utf-8")
    try:
        src.verify_renewal_source_proof(sc.work,basis_rel,proof_rel)
        refused=False
        msg="UNEXPECTED PASS"
    except Exception as e:
        refused=True
        msg=f"{getattr(e,'code',type(e).__name__)}: {e}"
    (RAW/"stage-drift-refusal.txt").write_text(msg,encoding="utf-8")
    if not (refused and ("BASIS_CURRENT_TOOL_DRIFT" in msg or "dirty working tree on control roots" in msg)):
        fail(f"drift must refuse, got {msg[:1000]}")
    print("drift refusal OK",flush=True)
    stage_path.write_bytes(orig)
    if sha_file(stage_path)!=orig_sha:
        fail("restore mismatch")
    out2=src.verify_renewal_source_proof(sc.work,basis_rel,proof_rel)
    if not out2.get("CURRENT_PROOF_VALID"):
        fail("restore not valid")
    (RAW/"stage-restore-positive.json").write_text(json.dumps({"CURRENT_PROOF_VALID":True,"restored_sha":orig_sha},indent=1),encoding="utf-8")
    print("restore OK",flush=True)
    end_utc=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    end_epoch=int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    (RAW/"run-end-utc.txt").write_text(end_utc,encoding="utf-8")
    (RAW/"run-end-epoch.txt").write_text(str(end_epoch),encoding="utf-8")
    summary={"route":route,"closure_len":len(closure2),"family":fam2,"fixture_head":sc.head,"issue":sc.issue,"prop":sc.prop,"positive":True,"stage_drift_refused":refused,"stage_refusal_detail":msg[:500],"stage_restore_positive":True,"registry_per_changed":membership,"loaded_from_fixture":True,"pid":os.getpid(),"wall_s":end_epoch-start_epoch,"method":"longform Layer-B (not weekly-only _full_valid_proof, not High U prepare due to missing texlive toolchain in this env - documented limitation)"}
    (RAW/"run-summary.json").write_text(json.dumps(summary,indent=1,sort_keys=True),encoding="utf-8")
    print(json.dumps(summary,indent=1),flush=True)
if __name__=="__main__":
    main()
