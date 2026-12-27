#!/usr/bin/env python3
"""Preparation/plan and DATA preflight for reader-validation advance-stage.

No project imports/execution, no Git commands, no network/subagents, no runtime
writes. Uses confirmed weekly-02 pure helpers, verifies actual candidate source
facts, post-build-v2 success baseline, both reports/artifacts/States, prepared
review inputs and before-State snapshots.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import importlib.util
import json
import os
import pathlib
import stat
import subprocess
import sys
import time

WS = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
PACKET = WS / "notes/rephase-1-reader-validation-20261226"
INITIAL = PACKET / "advance"
INPUTS_DIR = INITIAL / "inputs"
CODE_DIR = INITIAL / "code"
COPY = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
ADAPTER = CODE_DIR / "build_adapter.py"
SUPERVISOR = CODE_DIR / "build_supervisor.py"
PLANNER = pathlib.Path(__file__).resolve()
PLAN_PATH = INITIAL / "plan.json"
DATA_PATH = INITIAL / "data-preflight-advance-stage.json"
WEEKLY02 = WS / "notes/rephase-1-reader-layout-20261226/weekly-02/code/weekly_supervisor.py"
WEEKLY02_PIN = (18824, "9719fb8b476ae52d1960d2b1b6b06b95deaea7d8b23f82df646a9d9493e458c6")
POST_BUILD_RUN = PACKET / "post-build-v2/run-post-build-v2-01/run-evidence.json"
POST_BUILD_RUN_PIN = (189506, "0715ba642ff2ec57ec57579717feb2ed61ea02167bc61d75685e8b3803456d7b")
EXPECTED_COMMIT_SHA = "acde3d9f874bfe7e38babbbf38279c9b3049dcb8"
PLAN_SCHEMA = "rephase-1-reader-validation-advance-stage-v1"
CONFIRM_SCHEMA = "rephase-1-reader-validation-advance-stage-confirmation-v1"
DATA_SCHEMA = "rephase-1-reader-validation-advance-stage-data-preflight-v1"
OPERATION = "run-advance-stage-01"
SCOPE = "SP_THEN_W34_NORMAL_ADVANCE_STAGE_DRAFT_COMPLETE_TO_VALIDATED_DRAFT"
RUN_DIR_NAME = "run-advance-stage-01"
RUN_DIR_PARENT = INITIAL
SCRATCH_PATH = "/tmp/opencode/reader-validation-advance-stage-01"
SP_ID = "SP-efficient-llm-2026"
W34_ID = "2026-W34"
SOURCE_ROUTES = (SP_ID, W34_ID)
CONTRACT_KEYS = (
    "pipeline_contract_version", "pipeline_contract_sha256",
    "quality_contract_version", "quality_contract_sha256",
    "research_profile_version", "research_profile_sha256",
    "publication_profile_version", "publication_profile_sha256",
)
BASE_WT = {
    "files": 12400, "dirs": 283, "total_bytes": 353256527,
    "inventory_sha256": "8c10c7c660f6fe395dbec4b58c7bae4b36331dcce2861d57fb8fd914658e9a78",
    "content_digest": "20ffa863ba11f7a91120e0dbb39ee19d18ec2bd0c76f0fbc403442a674735ff1",
    "dirs_digest": "28bc5bd205295e2fe0671d3de8bf522d36e015dfbdff94ec08915a12f7f6ac35",
    "nodes_meta_digest": "9cca2deb572ba43762220b54cdc29ad9494b1182fe2dc2516760fff489fa2d57",
}
BASE_GIT = {
    "files": 3909, "dirs": 279, "total_bytes": 84156384,
    "inventory_sha256": "1ee968847d2db0d0f4d6453779cae1144bfe0946775747e163ca9336b9e0b3bf",
    "content_digest": "e117c2ac07a2327cb81d345fb447382bba0edaa1abd250bc9ef4e237d0e5b162",
    "dirs_digest": "79eedc342b380c9aaf55a4f9b5f13ee9d596cc0ed9553b2e52f9d517cbca8933",
    "nodes_meta_digest": "39a571263cc18e43e4312f151fde8c4cd56d4b58f92abc73416fe297f710491d",
    "index_sha256": "7ecf629611a7bc27ae9d7e6a282b0930fc85382328e33daf5a83e8ea40edd54a",
    "index_bytes": 2658670, "index_mode": "0o664",
}
EXPECTED_SIGS = {
    "build_stage_checkpoint": (["repo_root", "cfg", "state_path", "artifacts", "reviews_path",
                               "summary", "recorded_at", "implementation_sha"], []),
    "advance_with_checkpoint": (["repo_root", "cfg", "state_path", "checkpoint_path"], []),
    "_load_reviews": (["repo_root", "path"], []),
    "validate_agent_state": (["repo_root", "cfg", "state"], []),
    "derive_control_fields": (["state", "cfg"], []),
    "refresh_state_control": (["state", "cfg"], []),
}
_LOADED = {}


def _sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def _s256_file(p):
    h = hashlib.sha256()
    with pathlib.Path(p).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _strict_json(data, label):
    def hook(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj:
                raise RuntimeError(f"{label}: duplicate key {k!r}")
            obj[k] = v
        return obj
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=hook)
    except Exception as exc:
        raise RuntimeError(f"{label}: invalid JSON {exc}") from exc


def _load_pinned_module(path, pin, name):
    p = pathlib.Path(path)
    if p.is_symlink() or not p.is_file():
        raise RuntimeError(f"pinned module missing/symlink: {p}")
    b = p.read_bytes()
    if (len(b), _sha_bytes(b)) != tuple(pin):
        raise RuntimeError(f"pinned module mismatch: {p}")
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _weekly02():
    if "weekly02" not in _LOADED:
        mod = _load_pinned_module(WEEKLY02, WEEKLY02_PIN, "confirmed_weekly02_supervisor")
        info = mod.verify_own_config()
        if not info.get("v5_blocks_verified") or not info.get("old_runner_functions_absent"):
            raise RuntimeError("weekly-02 helper verification failed")
        _LOADED["weekly02"] = mod
    return _LOADED["weekly02"]


def _adapter():
    if "adapter" not in _LOADED:
        text = ADAPTER.read_text(encoding="utf-8")
        tree = ast.parse(text)
        top_imports = []
        for node in tree.body:
            if isinstance(node, ast.Import):
                top_imports.extend(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                top_imports.append(node.module or "")
        allowed = {"__future__", "argparse", "copy", "datetime", "hashlib", "json",
                   "os", "pathlib", "stat", "subprocess", "sys"}
        if set(top_imports) - allowed:
            raise RuntimeError(f"adapter top-level non-stdlib imports: {sorted(set(top_imports) - allowed)}")
        if ("--recorded" + "-at") in text or ("--implementation" + "-sha") in text:
            raise RuntimeError("adapter must not supply fixed CLI timestamp/implementation flags")
        mod = _load_pinned_module(ADAPTER, (ADAPTER.stat().st_size, _s256_file(ADAPTER)),
                                  "reader_validation_advance_adapter")
        _LOADED["adapter"] = mod
        _LOADED["adapter_info"] = {
            "path": str(ADAPTER.relative_to(WS)),
            "bytes": ADAPTER.stat().st_size, "sha256": _s256_file(ADAPTER),
            "top_level_imports": sorted(top_imports),
        }
    return _LOADED["adapter"]


def _aggregate_file_hash(root, paths):
    digest = hashlib.sha256()
    for rel in sorted(paths):
        p = root / rel
        if p.is_symlink() or not p.is_file():
            raise RuntimeError(f"contract file missing/symlink: {rel}")
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        digest.update(p.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def _sha256_object(value):
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return _sha_bytes(payload)


def _contract_identity(root, cfg, research_profile, publication_profile):
    research = cfg["research_profiles"].get(research_profile)
    publication = cfg["publication_profiles"].get(publication_profile)
    if research is None or publication is None:
        raise RuntimeError("unknown profile in contract computation")
    pipeline = list(cfg["contract_files"]["pipeline"])
    pipeline.extend(["config/survey-production-v2.json",
                     "schemas/survey-production-profile.schema.json",
                     "schemas/survey-production-state.schema.json"])
    return {
        "pipeline_contract_version": cfg["pipeline_contract_version"],
        "pipeline_contract_sha256": _aggregate_file_hash(root, pipeline),
        "quality_contract_version": cfg["quality_contract_version"],
        "quality_contract_sha256": _aggregate_file_hash(root, cfg["contract_files"]["quality"]),
        "research_profile_version": research["version"],
        "research_profile_sha256": _sha256_object({"name": research_profile, "contract": research}),
        "publication_profile_version": publication["version"],
        "publication_profile_sha256": _sha256_object({"name": publication_profile, "contract": publication}),
    }


def _fn_sig(path, name):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    tree = ast.parse(text, filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return ([a.arg for a in node.args.args], [a.arg for a in node.args.kwonlyargs],
                    ast.unparse(node.args))
    raise RuntimeError(f"function missing {path}:{name}")


def _preserved_rel_set():
    rels = set()
    for issue, short, survey in (
            (SP_ID, "SP", "surveys/special/efficient-llm-2026"),
            (W34_ID, "W34", "surveys/weekly/2026-W34")):
        source = f"sources/{issue}"
        rels.update([
            f"{source}/production-profile.json",
            f"{source}/architecture-v2.json",
            f"{source}/architecture-review-summary-v2.json",
            f"{source}/architecture-review-attention-v2.json",
            f"{source}/gates/architecture-approval.json",
            f"{source}/gates/review-index.json",
            f"{source}/gates/reviews/architecture-r1.json",
            f"{source}/gates/reviews/approvals/architecture-r1.json",
            f"{source}/publication/v2/interactive-semantic-publication-input.json",
            f"{source}/publication/v2/validated-source-manifest.json",
            f"{source}/publication/v2/reader-surface-semantic-review-v2.json",
            f"{source}/publication/v2/reader-surface-input-v2.json",
            f"{source}/publication/v2/reader-manuscript-v2.json",
            f"{source}/publication/v2/quality-regression-bundle-v2.json",
            f"{source}/publication/v2/semantic-editorial-review-v2.json",
            f"{source}/publication/v2/visual-review-v2.json",
            f"{source}/publication/v2/reader-surface-gate-v2.json",
            f"{source}/orchestration/v2/stage-validation/stage-validation-post-build-v2-{short}.json",
            f"{survey}/main.tex", f"{survey}/references.bib", f"{survey}/jgaisurvey.sty",
            f"{survey}/main.pdf", f"{survey}/main.log", f"{survey}/main.pdf.sha256",
        ])
        quality_dir = COPY / f"{source}/publication/v2/quality"
        if quality_dir.is_symlink() or not quality_dir.is_dir():
            raise RuntimeError(f"quality dir missing/symlink: {quality_dir}")
        for p in sorted(quality_dir.iterdir()):
            if p.is_symlink() or not p.is_file():
                raise RuntimeError(f"unexpected quality entry: {p}")
            rels.add(str(p.relative_to(COPY)))
    return sorted(rels)


def _compute_preserved_pins():
    pins = {}
    for rel in _preserved_rel_set():
        p = COPY / rel
        st = os.lstat(p)
        b = p.read_bytes()
        if p.is_symlink() or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            raise RuntimeError(f"preserved pin source mode/type mismatch: {rel}")
        pins[rel] = {"rel": rel, "bytes": len(b), "mode": oct(stat.S_IMODE(st.st_mode)),
                     "sha256": _sha_bytes(b)}
    return pins


def _verify_baseline(H, A):
    wt = H.walk_tree(COPY, True)
    git = H.walk_tree(COPY / ".git", False)
    idx = COPY / ".git/index"
    idx_b = idx.read_bytes()
    idx_st = os.lstat(idx)
    checks = {
        "worktree_post_build_v2": all([
            wt["count"] == BASE_WT["files"], wt["dir_count"] == BASE_WT["dirs"],
            wt["total_bytes"] == BASE_WT["total_bytes"],
            wt["inventory_sha256"] == BASE_WT["inventory_sha256"],
            wt["content_digest"] == BASE_WT["content_digest"],
            wt["dirs_digest"] == BASE_WT["dirs_digest"],
            wt["nodes_meta_digest"] == BASE_WT["nodes_meta_digest"],
        ]),
        "git_transfer_post": all([
            git["count"] == BASE_GIT["files"], git["dir_count"] == BASE_GIT["dirs"],
            git["total_bytes"] == BASE_GIT["total_bytes"],
            git["inventory_sha256"] == BASE_GIT["inventory_sha256"],
            git["content_digest"] == BASE_GIT["content_digest"],
            git["dirs_digest"] == BASE_GIT["dirs_digest"],
            git["nodes_meta_digest"] == BASE_GIT["nodes_meta_digest"],
        ]),
        "git_index": (_sha_bytes(idx_b) == BASE_GIT["index_sha256"]
                      and len(idx_b) == BASE_GIT["index_bytes"]
                      and oct(stat.S_IMODE(idx_st.st_mode)) == BASE_GIT["index_mode"]
                      and idx_st.st_nlink == 1),
        "no_bad": not wt["bad"] and not git["bad"],
        "nlink1": all(r["nlink"] == 1 for r in wt["files"].values())
                   and all(r["nlink"] == 1 for r in git["files"].values()),
        "dirs_775": all(m == "0o775" for m in wt["dir_modes"].values())
                    and all(m == "0o775" for m in git["dir_modes"].values()),
        "no_pycache": not any("__pycache__" in p.split("/") or p.endswith(".pyc")
                              for p in wt["files"]),
        "no_commondir_alternates": not os.path.lexists(COPY / ".git/commondir")
        and not os.path.lexists(COPY / ".git/objects/info/alternates")
        and not os.path.lexists(COPY / ".git/worktrees"),
        "no_index_lock": not os.path.lexists(COPY / ".git/index.lock"),
        "head_expected": (COPY / ".git/HEAD").read_text() == EXPECTED_COMMIT_SHA + "\n",
    }
    if not all(checks.values()):
        raise RuntimeError(f"baseline checks failed: {[k for k, v in checks.items() if not v]}")
    run_b = POST_BUILD_RUN.read_bytes()
    if (len(run_b), _sha_bytes(run_b)) != POST_BUILD_RUN_PIN:
        raise RuntimeError("post-build-v2 run-evidence pin mismatch")
    run_doc = _strict_json(run_b, "post-build-v2 run-evidence")
    if run_doc.get("status") != "POST_BUILD_SEQUENCE_PASS":
        raise RuntimeError("post-build-v2 run status mismatch")
    fsh = run_doc.get("final_state_hashes", {})
    expected_wt = {"count": BASE_WT["files"], "dir_count": BASE_WT["dirs"],
                   "total_bytes": BASE_WT["total_bytes"],
                   "inventory_sha256": BASE_WT["inventory_sha256"],
                   "content_digest": BASE_WT["content_digest"],
                   "dirs_digest": BASE_WT["dirs_digest"],
                   "nodes_meta_digest": BASE_WT["nodes_meta_digest"]}
    expected_git = {"count": BASE_GIT["files"], "dir_count": BASE_GIT["dirs"],
                    "total_bytes": BASE_GIT["total_bytes"],
                    "inventory_sha256": BASE_GIT["inventory_sha256"],
                    "content_digest": BASE_GIT["content_digest"],
                    "dirs_digest": BASE_GIT["dirs_digest"],
                    "nodes_meta_digest": BASE_GIT["nodes_meta_digest"]}
    if fsh.get("worktree") != expected_wt or fsh.get("git") != expected_git \
            or fsh.get("index_sha256") != BASE_GIT["index_sha256"]:
        raise RuntimeError("post-build-v2 final state differs from baseline")
    output_files = {}
    for step_key in run_doc.get("completed_steps", []):
        step = run_doc["steps"][step_key]
        for nf in step["post"]["new_files"]:
            rel = nf["rel"]
            p = COPY / rel
            st = os.lstat(p)
            b = p.read_bytes()
            if p.is_symlink() or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 \
                    or oct(stat.S_IMODE(st.st_mode)) != nf["mode"] \
                    or len(b) != nf["bytes"] or _sha_bytes(b) != nf["sha256"]:
                raise RuntimeError(f"post-build-v2 output file differs from run evidence: {rel}")
            output_files[rel] = {"path": rel, "bytes": len(b), "mode": nf["mode"],
                                 "sha256": _sha_bytes(b)}
    if len(output_files) != 8:
        raise RuntimeError("post-build-v2 run evidence did not list eight expected outputs")
    preserved = _compute_preserved_pins()
    H.verify_pin_list(COPY, preserved)
    return wt, git, {
        "checks": checks, "preserved_pins_verified": len(preserved),
        "preserved_pins": preserved,
        "post_build_v2_run": {
            "path": str(POST_BUILD_RUN.relative_to(WS)), "bytes": POST_BUILD_RUN_PIN[0],
            "sha256": POST_BUILD_RUN_PIN[1], "status": run_doc["status"],
            "final_state_matches_baseline": True,
            "outputs": output_files,
        },
    }


def _verify_source_facts():
    agent_f = COPY / "scripts/survey_agent_control_v2.py"
    prod_f = COPY / "scripts/survey_production_v2.py"
    stage_f = COPY / "scripts/survey_stage_validation_v2.py"
    cfg_f = COPY / "config/survey-production-v2.json"
    files = {"agent": agent_f, "production": prod_f, "stage": stage_f, "config": cfg_f}
    data = {k: v.read_bytes() for k, v in files.items()}
    text = {k: b.decode("utf-8") for k, b in data.items()}
    cfg = _strict_json(data["config"], "production config")
    sigs = {}
    for name, (exp_args, exp_kw) in EXPECTED_SIGS.items():
        f = agent_f if name not in ("derive_control_fields", "refresh_state_control") else prod_f
        args, kw, sig = _fn_sig(f, name)
        if args != exp_args or kw != exp_kw:
            raise RuntimeError(f"API signature mismatch {name}: args={args} kwonly={kw}")
        sigs[name] = {"module": "agent" if f == agent_f else "production",
                      "args": args, "kwonly": kw, "signature": sig}
    facts = {
        "agent_now_utc": "def _now() -> datetime:\n    return datetime.now(timezone.utc)" in text["agent"],
        "agent_cli_actual_now_fallback":
            "core.parse_instant(args.recorded_at) if args.recorded_at else _now()" in text["agent"],
        "agent_checkpoint_recorded_at": '"recorded_at": core.iso_utc(recorded_at)' in text["agent"],
        "agent_checkpoint_write": "core.write_json(path, payload)" in text["agent"],
        "agent_state_write": "core.write_json(state_path, updated)" in text["agent"],
        "agent_history_append": 'updated["history"].append({' in text["agent"],
        "agent_history_row_fields": all(x in text["agent"] for x in (
            '"from": current,', '"to": stage["next_state"],',
            '"recorded_at": record["recorded_at"],',
            '"repository_commit_sha": current_impl,')),
        "agent_review_allowed_fields":
            'allowed = {"check_id", "kind", "executor", "evidence", "result_path"}' in text["agent"],
        "agent_review_rejects_unsupported": "if set(row) - allowed:" in text["agent"],
        "agent_review_status_pass": '"status": "PASS",' in text["agent"],
        "agent_cli_stdout_state": '"state": str(state_path.relative_to(root))' in text["agent"],
        "agent_cli_stdout_checkpoint": '"checkpoint": str(checkpoint.relative_to(root))' in text["agent"],
        "agent_cli_stdout_lifecycle": '"lifecycle_state": state["lifecycle_state"]' in text["agent"],
        "agent_cli_stdout_next_action": '"next_action": state["next_action"]' in text["agent"],
        "agent_cli_stdout_terminal": '"terminal_reason": state["terminal_reason"]' in text["agent"],
        "agent_cli_stdout_indent2": "}, indent=2))" in text["agent"],
        "production_iso_utc_seconds":
            'return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")' in text["production"],
        "production_json_bytes":
            'return (json.dumps(data, ensure_ascii=False, indent=2) + "\\n").encode("utf-8")' in text["production"],
        "production_write_json": "path.write_bytes(json_bytes(data))" in text["production"],
        "production_derive_stage_handler": 'return stage["handler"], None' in text["production"],
        "stage_report_check_id": '"check_id": "CORE_STAGE_CONTRACT"' in text["stage"],
        "stage_report_status": '"status": "PASS"' in text["stage"],
        "stage_report_from_state": '"from_state": state["lifecycle_state"]' in text["stage"],
        "stage_report_to_state": '"to_state": cfg["orchestration"]["stage_plan"][state["lifecycle_state"]]["next_state"]' in text["stage"],
        "stage_report_impl_from_repo_head": "current_impl = core.repository_commit_sha(repo_root)" in text["stage"],
        "stage_report_recorded_at": '"recorded_at": core.iso_utc(recorded_at)' in text["stage"],
        "stage_cli_json_error_rc": "json.JSONDecodeError" in text["stage"],
    }
    stage_cfg = cfg["orchestration"]["stage_plan"].get("DRAFT_COMPLETE", {})
    config_facts = {
        "orchestrator_version": cfg["orchestrator_version"],
        "draft_complete_next_state": stage_cfg.get("next_state"),
        "draft_complete_checkpoints": stage_cfg.get("checkpoints"),
        "draft_complete_configured_artifact_names": [r["name"] for r in stage_cfg.get("artifacts", [])],
        "validated_draft_handler": cfg["orchestration"]["stage_plan"].get("VALIDATED_DRAFT", {}).get("handler"),
        "validated_draft_gate": cfg["orchestration"]["gate_at_state"].get("VALIDATED_DRAFT"),
        "status": "checked",
    }
    if not all(facts.values()):
        raise RuntimeError(f"actual source semantics facts failed: {[k for k, v in facts.items() if not v]}")
    if (config_facts["draft_complete_next_state"] != "VALIDATED_DRAFT"
            or config_facts["draft_complete_checkpoints"] != ["validation"]
            or config_facts["validated_draft_handler"] != "stage:publication-candidate"
            or config_facts["validated_draft_gate"] is not None
            or config_facts["draft_complete_configured_artifact_names"] != [
                "reader-manuscript", "validated-source", "publication-pdf",
                "quality-regression-bundle", "semantic-review", "visual-review"]):
        raise RuntimeError("production config stage-plan facts mismatch")
    return {
        "files": {k: {"path": str(v.relative_to(WS)), "bytes": len(data[k]),
                      "sha256": _sha_bytes(data[k])} for k, v in files.items()},
        "signatures": sigs, "source_facts": facts, "config_facts": config_facts,
    }


def _verify_routes(A, wt):
    cfg_doc = _strict_json((COPY / "config/survey-production-v2.json").read_bytes(),
                           "production config")
    if A.REPO_ROOT.resolve() != COPY.resolve() or A.WS.resolve() != WS.resolve() \
            or A.PACKET.resolve() != PACKET.resolve() or A.ADVANCE_DIR.resolve() != INITIAL.resolve() \
            or A.INPUTS_DIR.resolve() != INPUTS_DIR.resolve():
        raise RuntimeError("adapter path constants mismatch")
    if A.EXPECTED_COMMIT_SHA != EXPECTED_COMMIT_SHA \
            or set(A.ROUTES) != {SP_ID, W34_ID} or set(A.ACTIONS) != {"advance-stage"}:
        raise RuntimeError("adapter global constants/route/action mismatch")
    route_facts = {}
    for route in SOURCE_ROUTES:
        cfg = A.ROUTES[route]
        short = "SP" if route == SP_ID else "W34"
        if cfg["short"] != short:
            raise RuntimeError("adapter short route mismatch")
        profile = _strict_json((COPY / cfg["profile_rel"]).read_bytes(), f"{route} profile")
        if (profile.get("issue_id") != route
                or profile.get("research_profile") != cfg["research_profile"]
                or profile.get("publication_profile") != cfg["publication_profile"]):
            raise RuntimeError(f"profile identity mismatch {route}")
        p_b = (COPY / cfg["profile_rel"]).read_bytes()
        p_st = os.lstat(COPY / cfg["profile_rel"])
        if cfg["profile_pin"] != (len(p_b), _sha_bytes(p_b)) \
                or oct(stat.S_IMODE(p_st.st_mode)) != cfg["profile_mode"] \
                or p_st.st_nlink != 1 or (COPY / cfg["profile_rel"]).is_symlink():
            raise RuntimeError(f"profile pin/mode mismatch {route}")
        state_b = (COPY / cfg["state_rel"]).read_bytes()
        state_st = os.lstat(COPY / cfg["state_rel"])
        if cfg["state_pin"] != (len(state_b), _sha_bytes(state_b)) \
                or oct(stat.S_IMODE(state_st.st_mode)) != cfg["state_mode"] \
                or state_st.st_nlink != 1 or (COPY / cfg["state_rel"]).is_symlink():
            raise RuntimeError(f"State pin/mode mismatch {route}")
        state = _strict_json(state_b, "Production State")
        if (state.get("lifecycle_state") != "DRAFT_COMPLETE"
                or state.get("next_action") != "stage:reader-publication-validation"
                or state.get("terminal_reason") is not None
                or state.get("machine_checkpoints", {}).get("validation") != "pending"
                or state.get("checkpoint_provenance", {}).get("validation") is not None
                or state.get("human_gates") != {"architecture_review": "approved",
                                                "publication_preview": "pending"}
                or state.get("profile") != {"path": cfg["profile_rel"],
                                            "sha256": cfg["profile_pin"][1]}
                or not isinstance(state.get("history"), list)
                or len(state["history"]) != 7
                or state["history"][-1].get("to") != "DRAFT_COMPLETE"):
            raise RuntimeError(f"pre-State basis mismatch {route}")
        snap_p = WS / cfg["before_state_file_rel"]
        snap_b = snap_p.read_bytes()
        if snap_p.is_symlink() or not snap_p.is_file() \
                or (len(snap_b), _sha_bytes(snap_b)) != cfg["before_state_file_pin"] \
                or snap_b != state_b:
            raise RuntimeError(f"before-State snapshot mismatch {route}")
        for rel, pin in cfg["approval_pins"].items():
            p = COPY / rel
            st = os.lstat(p)
            b = p.read_bytes()
            if p.is_symlink() or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 \
                    or oct(stat.S_IMODE(st.st_mode)) != "0o664" \
                    or (len(b), _sha_bytes(b)) != pin:
                raise RuntimeError(f"approval authority pin mismatch {route}: {rel}")
        contract = _contract_identity(COPY, cfg_doc, cfg["research_profile"], cfg["publication_profile"])
        if contract != cfg["contract"] or state.get("contract") != contract:
            raise RuntimeError(f"contract identity mismatch {route}")
        report_summary, report_doc = A.validate_report(route)
        if report_doc.get("contract") != contract \
                or report_doc.get("recorded_at") == "":
            raise RuntimeError(f"report contract mismatch {route}")
        artifacts = []
        for name in sorted(cfg["artifact_refs"]):
            spec = cfg["artifact_refs"][name]
            p = COPY / spec["path"]
            st = os.lstat(p)
            b = p.read_bytes()
            if p.is_symlink() or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 \
                    or oct(stat.S_IMODE(st.st_mode)) != spec["mode"] \
                    or len(b) != spec["bytes"] or _sha_bytes(b) != spec["sha256"]:
                raise RuntimeError(f"artifact pin/mode mismatch {route}:{name}")
            artifacts.append({"name": name, "path": spec["path"], "bytes": len(b),
                              "sha256": _sha_bytes(b), "mode": spec["mode"]})
        input_file_p = WS / cfg["review_input_file_rel"]
        input_file_b = input_file_p.read_bytes()
        if input_file_p.is_symlink() or (len(input_file_b), _sha_bytes(input_file_b)) != cfg["review_input_file_pin"]:
            raise RuntimeError(f"review input file pin mismatch {route}")
        normalized, review_doc, review_bytes = A.validate_review_input(route)
        if len(review_bytes) != cfg["review_input_bytes"] \
                or _sha_bytes(review_bytes) != cfg["review_input_sha256"]:
            raise RuntimeError(f"review input values mismatch {route}")
        target = COPY / cfg["review_input_rel"]
        if os.path.lexists(target):
            raise RuntimeError(f"review input target already present {route}: {cfg['review_input_rel']}")
        parent = target.parent
        if parent.is_symlink() or not parent.is_dir():
            raise RuntimeError(f"review input parent missing/symlink {route}")
        checkpoint = COPY / cfg["checkpoint_rel"]
        if os.path.lexists(checkpoint):
            raise RuntimeError(f"canonical checkpoint already present {route}")
        if checkpoint.parent.is_symlink() or not checkpoint.parent.is_dir():
            raise RuntimeError(f"checkpoint parent missing/symlink {route}")
        if os.path.lexists(COPY / cfg["guard_rel"]):
            raise RuntimeError(f"DM022 guard present {route}")
        if cfg["orchestrator_version"] != cfg_doc["orchestrator_version"] or not cfg["summary"].strip():
            raise RuntimeError(f"summary/orchestrator mismatch {route}")
        expected_stdout_obj = A.expected_cli_stdout_obj(route)
        expected_stdout_b = A.expected_cli_stdout_bytes(route)
        expected_stdout_expected = {
            "state": cfg["state_rel"], "checkpoint": cfg["checkpoint_rel"],
            "lifecycle_state": cfg["expected_control"]["lifecycle_state"],
            "next_action": cfg["expected_control"]["next_action"],
            "terminal_reason": cfg["expected_control"]["terminal_reason"],
        }
        if expected_stdout_obj != expected_stdout_expected:
            raise RuntimeError(f"expected stdout object mismatch {route}")
        route_facts[route] = {
            "issue_id": route, "short": short,
            "research_profile": cfg["research_profile"],
            "publication_profile": cfg["publication_profile"],
            "profile_rel": cfg["profile_rel"], "profile_pin": list(cfg["profile_pin"]),
            "profile_mode": cfg["profile_mode"],
            "state_rel": cfg["state_rel"], "state_pin": list(cfg["state_pin"]),
            "state_mode": cfg["state_mode"],
            "before_state_file": {"path": cfg["before_state_file_rel"],
                                  "bytes": len(snap_b), "sha256": _sha_bytes(snap_b)},
            "review_input_file": {"path": cfg["review_input_file_rel"],
                                  "bytes": len(input_file_b), "sha256": _sha_bytes(input_file_b)},
            "review_input": {"rel": cfg["review_input_rel"], "bytes": len(review_bytes),
                             "sha256": cfg["review_input_sha256"],
                             "mode": cfg["review_input_mode"]},
            "normalized_reviews": normalized,
            "report_rel": cfg["report_rel"], "report_pin": list(cfg["report_pin"]),
            "report_recorded_at": report_doc["recorded_at"],
            "artifacts": artifacts,
            "contract": {k: contract[k] for k in CONTRACT_KEYS},
            "expected_commit_sha": A.EXPECTED_COMMIT_SHA,
            "orchestrator_version": cfg["orchestrator_version"],
            "checkpoint_rel": cfg["checkpoint_rel"],
            "guard_rel": cfg["guard_rel"],
            "summary": cfg["summary"],
            "expected_post_control": cfg["expected_control"],
            "expected_cli_stdout": expected_stdout_obj,
            "expected_cli_stdout_bytes": len(expected_stdout_b),
            "expected_cli_stdout_sha256": _sha_bytes(expected_stdout_b),
            "expected_history_entry": {
                "from": "DRAFT_COMPLETE", "to": "VALIDATED_DRAFT",
                "recorded_at_source": "checkpoint.recorded_at",
                "repository_commit_sha": A.EXPECTED_COMMIT_SHA,
            },
            "approval_pins": {rel: list(pin) for rel, pin in sorted(cfg["approval_pins"].items())},
        }
    return route_facts, {
        "production_config": {
            "path": str((COPY / "config/survey-production-v2.json").relative_to(WS)),
            "bytes": len((COPY / "config/survey-production-v2.json").read_bytes()),
            "sha256": _sha256_file(COPY / "config/survey-production-v2.json"),
            "orchestrator_version": cfg_doc["orchestrator_version"],
        },
    }


def _sha256_file(p):
    return _sha_bytes(pathlib.Path(p).read_bytes())


def _verify_all():
    H = _weekly02()
    A = _adapter()
    wt, git, base = _verify_baseline(H, A)
    route_facts, config_facts = _verify_routes(A, wt)
    srcfacts = _verify_source_facts()
    absent = []
    for route in SOURCE_ROUTES:
        rf = route_facts[route]
        absent.extend([rf["review_input"]["rel"], rf["checkpoint_rel"], rf["guard_rel"]])
    present = [p for p in absent if os.path.lexists(COPY / p)]
    if present:
        raise RuntimeError(f"expected absent advance-stage target(s) present: {present}")
    time_policy = {
        "advance_stage_recorded_at": "CLI _now() actual UTC at execution; checkpoint recorded_at is canonical UTC seconds verified within actual advance CLI child begin/end and supervisor child window",
        "cli_supplied_recorded_at": False,
        "cli_supplied_implementation_sha": False,
        "fixed_timestamp": None,
        "checkpoint_history_source": "advance_with_checkpoint appends exact history row with checkpoint recorded_at and current HEAD commit",
        "stdout_source": "exact CLI print(json.dumps({state, checkpoint, lifecycle_state, next_action, terminal_reason}, indent=2))",
        "review_input_policy": "exclusive new JSON installed by adapter inside existing candidate stage-reviews directory pointing at actual deterministic report, without caller status",
    }
    return {
        "baseline_checks": base["checks"],
        "preserved_pins_verified": base["preserved_pins_verified"],
        "preserved_pins": base["preserved_pins"],
        "post_build_v2_run": base["post_build_v2_run"],
        "route_facts": route_facts,
        "production_config": config_facts["production_config"],
        "source_api_and_cli": srcfacts,
        "time_and_stdout_policy": time_policy,
        "adapter_config": {
            **_LOADED["adapter_info"],
            "routes": sorted(route_facts),
            "actions": sorted(A.ACTIONS),
            "pure_validators_exercised": ["validate_report", "validate_review_input",
                                          "expected_cli_stdout_obj", "expected_cli_stdout_bytes"],
        },
        "target_absence": {"absent_verified": sorted(absent),
                           "review_parents_existing_non_symlink": True,
                           "checkpoint_parents_existing_non_symlink": True,
                           "states_pre_DRAFT_COMPLETE_validation_pending": True},
    }


def _raw_files(prefix):
    return {"data": f"{prefix}-DATA.json", "marker": f"raw-marker-{prefix}.json",
            "real": f"{prefix}-REAL.json", "pre_state": f"{prefix}-pre-state.json",
            "stdout": f"{prefix}.stdout.log", "stderr": f"{prefix}.stderr.log",
            "supervision": f"{prefix}-supervision.json", "post": f"{prefix}-post.json",
            "failure": f"{prefix}-failure.json"}


def _step_code(route):
    args = ["reader_validation_advance_adapter", "advance-stage", "--route", route]
    code = (
        "import runpy, sys\n"
        f"sys.argv = {args!r}\n"
        f"runpy.run_path({str(ADAPTER)!r}, run_name='__main__')\n"
    )
    compile(code, "<planned-advance-step>", "exec")
    return code


def _make_steps(route_facts):
    defs = [("SP_ADVANCE_STAGE", SP_ID, "SP-advance"),
            ("W34_ADVANCE_STAGE", W34_ID, "W34-advance")]
    steps = []
    for key, route, prefix in defs:
        r = route_facts[route]
        code = _step_code(route)
        review_rel = r["review_input"]["rel"]
        checkpoint_rel = r["checkpoint_rel"]
        state_rel = r["state_rel"]
        absent = [review_rel, checkpoint_rel, r["guard_rel"]]
        if route == SP_ID:
            for other in SOURCE_ROUTES:
                ro = route_facts[other]
                absent.extend([ro["review_input"]["rel"], ro["checkpoint_rel"], ro["guard_rel"]])
            absent = sorted(set(absent))
        present = [r["profile_rel"], r["state_rel"], r["report_rel"]] \
            + [a["path"] for a in r["artifacts"]] + sorted(r["approval_pins"])
        stdout = {
            "keys": ["status", "route", "issue_id", "review_input_rel",
                     "review_input_sha256", "review_input_bytes",
                     "advance_child_begin_utc", "advance_child_end_utc",
                     "checkpoint_rel", "checkpoint_recorded_at", "checkpoint_sha256",
                     "state_rel", "state_sha256", "cli_stdout_sha256", "cli_stdout_bytes",
                     "cli_returncode", "cli_stderr_bytes", "outputs"],
            "fixed": {
                "status": f"{r['short']}_ADVANCE_STAGE_PASS",
                "route": r["short"], "issue_id": route,
                "review_input_rel": review_rel,
                "review_input_sha256": r["review_input"]["sha256"],
                "review_input_bytes": r["review_input"]["bytes"],
                "checkpoint_rel": checkpoint_rel, "state_rel": state_rel,
                "cli_stdout_sha256": r["expected_cli_stdout_sha256"],
                "cli_stdout_bytes": r["expected_cli_stdout_bytes"],
                "cli_returncode": 0, "cli_stderr_bytes": 0,
            },
            "types": {
                "advance_child_begin_utc": "str", "advance_child_end_utc": "str",
                "checkpoint_recorded_at": "str", "checkpoint_sha256": "hex64",
                "state_sha256": "hex64", "outputs": "outputs_map",
            },
            "output_paths": {"review-input": review_rel, "checkpoint": checkpoint_rel,
                             "state": state_rel},
        }
        step = {
            "key": key, "kind": "advance_stage", "action": "advance-stage",
            "route": route, "issue_id": route, "short": r["short"],
            "raw_files": _raw_files(prefix),
            "command": {
                "argv": ["python3", "-B", "-c", code], "code": code,
                "code_sha256": _sha_bytes(code.encode()), "cwd": str(COPY),
                "env_template": {
                    "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
                    "HOME": "{scratch}/iso-home", "TMPDIR": "{scratch}/iso-tmp",
                    "XDG_CONFIG_HOME": "{scratch}/iso-xdg", "LANG": "C", "LC_ALL": "C",
                    "PYTHONDONTWRITEBYTECODE": "1",
                    "PYTHONUSERBASE": "/home/eariver/.local",
                    "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
                    "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_NO_LAZY_FETCH": "1",
                    "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
                    "GIT_ASKPASS": "/bin/false", "GIT_SSH_COMMAND": "/bin/false",
                },
                "timeout_sec": 1200, "term_grace_sec": 5, "child_umask": "0o002",
            },
            "stdout_spec": stdout, "readback_binding": None,
            "expected_new_files": [
                {"rel": review_rel, "mode": "0o664", "nlink": 1,
                 "bytes": r["review_input"]["bytes"],
                 "sha256": r["review_input"]["sha256"],
                 "nonempty": True, "json_object": True},
                {"rel": checkpoint_rel, "mode": "0o664", "nlink": 1,
                 "bytes": None, "sha256": None, "nonempty": True, "json_object": True},
            ],
            "expected_changed_files": [
                {"rel": state_rel, "mode": "0o664", "nlink": 1,
                 "nonempty": True, "json_object": True},
            ],
            "expected_new_dirs": [],
            "allowed_existing_dir_metadata_change": [
                f"sources/{route}/orchestration/v2/stage-reviews",
                f"sources/{route}/orchestration/v2/checkpoints",
            ],
            "required_absent_paths": absent,
            "required_present_paths": present,
            "expected_count_delta": {"files": 2, "dirs": 0},
            "pre_state": {"rel": state_rel, "bytes": r["state_pin"][0],
                          "sha256": r["state_pin"][1],
                          "snapshot_path": r["before_state_file"]["path"],
                          "raw_files_key": "pre_state"},
            "review_input": r["review_input"],
            "expected_checkpoint": {
                "rel": checkpoint_rel,
                "schema_version": "2.0-rc1", "issue_id": route,
                "from_state": "DRAFT_COMPLETE", "to_state": "VALIDATED_DRAFT",
                "checkpoints": ["validation"],
                "implementation": {"repository_commit_sha": r["expected_commit_sha"],
                                   "orchestrator_version": r["orchestrator_version"]},
                "contract": r["contract"], "artifacts": [
                    {"name": a["name"], "path": a["path"], "sha256": a["sha256"]}
                    for a in sorted(r["artifacts"], key=lambda x: x["name"])],
                "reviews": r["normalized_reviews"], "summary": r["summary"],
                "recorded_at_source": "actual advance CLI child UTC now serialized core.iso_utc seconds",
            },
            "expected_history_entry": r["expected_history_entry"],
            "expected_post_control": r["expected_post_control"],
            "expected_effect": (
                "Install exclusive local reviews input pointing at actual deterministic report; "
                "run normal survey_agent_control_v2 advance-stage CLI with seven exact artifacts; "
                "CLI alone writes canonical DRAFT_COMPLETE checkpoint and updates State; verify exact "
                "CLI stdout, checkpoint/State bytes, history delta, approvals and all other bytes/modes."),
        }
        if key == "W34_ADVANCE_STAGE":
            step["weekly_baseline_equals_post_of"] = "SP_ADVANCE_STAGE"
        steps.append(step)
    return steps


def _expected_outputs(steps):
    new_files = []
    changed_files = []
    new_dirs = []
    for s in steps:
        for r in s["expected_new_files"]:
            new_files.append({"rel": r["rel"], "step": s["key"], "mode": r["mode"],
                              "bytes": r.get("bytes"), "sha256": r.get("sha256")})
        for r in s["expected_changed_files"]:
            changed_files.append({"rel": r["rel"], "step": s["key"], "mode": r["mode"]})
        new_dirs.extend({"rel": r["rel"], "step": s["key"]} for r in s["expected_new_dirs"])
    return {"new_files": new_files, "changed_files": changed_files, "new_dirs": new_dirs,
            "total_new_files": len(new_files), "total_changed_files": len(changed_files),
            "total_new_dirs": len(new_dirs), "steps": len(steps),
            "note": "2 normal advance-stage steps SP then W34; 4 new files (2 review inputs + 2 canonical checkpoints), 2 changed States; no other runtime changes"}


def _verify_supervisor_selfcheck():
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    sc = pathlib.Path(f"/tmp/opencode/reader-validation-advance-stage-preflight-{stamp}")
    if sc.exists():
        raise RuntimeError("preflight scratch exists")
    os.makedirs(sc)
    for d in ("iso-home", "iso-tmp", "iso-xdg"):
        os.mkdir(sc / d)
    env = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
           "HOME": str(sc / "iso-home"), "TMPDIR": str(sc / "iso-tmp"),
           "XDG_CONFIG_HOME": str(sc / "iso-xdg"), "LANG": "C", "LC_ALL": "C",
           "PYTHONDONTWRITEBYTECODE": "1"}
    code = (
        "import importlib.util,json,sys\n"
        "spec=importlib.util.spec_from_file_location('advance_supervisor_selfcheck',sys.argv[1])\n"
        "mod=importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(mod)\n"
        "print(json.dumps(mod.verify_own_config(),sort_keys=True))\n"
    )
    proc = subprocess.run(["python3", "-B", "-c", code, str(SUPERVISOR)],
                          cwd=str(sc), env=env, capture_output=True, text=True,
                          timeout=60, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"supervisor self-check failed rc={proc.returncode} {proc.stderr[:500]!r}")
    res = json.loads(proc.stdout.strip())
    if not res.get("v5_blocks_verified") or not res.get("old_runner_functions_absent"):
        raise RuntimeError(f"supervisor self-check invalid: {res}")
    if any(os.listdir(sc / d) for d in ("iso-home", "iso-tmp", "iso-xdg")):
        raise RuntimeError("self-check isolated dirs not empty")
    if any(p.name == "__pycache__" or p.suffix == ".pyc" for p in CODE_DIR.rglob("*")):
        raise RuntimeError("self-check wrote bytecode in advance code")
    return {"method": "isolated python3 -B importlib load of build_supervisor.py + verify_own_config; pinned weekly-02 pure helpers only; no project import/writer/marker",
            "command": ["python3", "-B", "-c", code, str(SUPERVISOR)], "cwd": str(sc),
            "returncode": proc.returncode, "stdout_bytes": len(proc.stdout.encode()),
            "stdout_sha256": _sha_bytes(proc.stdout.encode()),
            "stderr_bytes": len(proc.stderr.encode()), "result": res, "passed": True}


def build_plan():
    if PLAN_PATH.exists() or DATA_PATH.exists():
        raise RuntimeError("plan/data preflight already exists")
    if os.path.lexists(RUN_DIR_PARENT / RUN_DIR_NAME) or os.path.lexists(SCRATCH_PATH) \
            or os.path.lexists(INITIAL / "refusals") \
            or os.path.lexists(INITIAL / "independent-confirmation.json"):
        raise RuntimeError("fresh advance-stage run/confirmation slots not absent")
    evidence = _verify_all()
    steps = _make_steps(evidence["route_facts"])
    meta = {
        "controller": {"path": str(PLANNER.relative_to(WS)),
                       "bytes": PLANNER.stat().st_size, "sha256": _s256_file(PLANNER)},
        "supervisor": {"path": str(SUPERVISOR.relative_to(WS)),
                       "bytes": SUPERVISOR.stat().st_size, "sha256": _s256_file(SUPERVISOR),
                       "weekly_02_supervisor_source": {
                           "path": str(WEEKLY02.relative_to(WS)),
                           "bytes": WEEKLY02_PIN[0], "sha256": WEEKLY02_PIN[1]},
                       "helpers_source": "confirmed weekly-02 load_reviewed_pure_helpers (v5 helpers only; old runner not loaded)",
                       "old_runner_functions_absent": True},
        "adapter": evidence["adapter_config"],
    }
    plan = {
        "schema": PLAN_SCHEMA,
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH",
        "operation": OPERATION, "scope": SCOPE,
        "paths": {"candidate_work": str(COPY), "advance": str(INITIAL),
                  "packet": str(PACKET), "plan": str(PLAN_PATH.relative_to(WS)),
                  "adapter": str(ADAPTER), "supervisor": str(SUPERVISOR),
                  "inputs": str(INPUTS_DIR),
                  "post_build_v2_run": str(POST_BUILD_RUN.relative_to(WS))},
        **meta,
        "baseline_worktree": BASE_WT, "baseline_git": BASE_GIT,
        "post_build_v2_run": evidence["post_build_v2_run"],
        "preserved_pins": evidence["preserved_pins"],
        "route_facts": evidence["route_facts"],
        "production_config": evidence["production_config"],
        "source_api_and_cli": evidence["source_api_and_cli"],
        "time_and_stdout_policy": evidence["time_and_stdout_policy"],
        "target_absence": evidence["target_absence"],
        "steps": steps, "step_order": [s["key"] for s in steps],
        "expected_outputs": _expected_outputs(steps),
        "execution_contract": {
            "order": [s["key"] for s in steps],
            "per_step_sequence": ["DATA check against exact previous verified post",
                                  "exclusive marker",
                                  "REAL preflight against same exact previous post",
                                  "preserve actual pre-State raw bytes exclusively before child",
                                  "child python3 -B -c cwd exact candidate (adapter installs exclusive reviews then normal CLI)",
                                  "post exact delta/DB/stdout/checkpoint/State/history/approval check",
                                  "record exact next post"],
            "child_form": "python3 -B -c <code>; cwd exactly candidate-work; no shell; adapter via runpy; normal CLI via python3 -B -m",
            "independent_timeouts": {"per_child_timeout_sec": 1200,
                                     "term_grace_sec": 5, "child_umask": "0o002"},
            "low_priority_nice": 10,
            "inherited_rlimit_as_bytes": 4 * 1024 ** 3,
            "no_concurrent_heavy_work": True, "owned_child_process_group": True,
            "pure_stdlib_runner_supervision": "confirmed weekly-02 pinned pure helpers only; old runner not loaded/called",
            "no_retry": True, "no_cleanup": True, "preserve_partial_outputs": True,
            "exclusive_raw_files_per_step": True, "current_code_no_patches": True,
            "existing_authority_only": True, "no_state_advance_direct_write": True,
            "no_candidate_or_preview_or_human_or_publication_action": True,
            "no_real_action_during_preparation": True,
            "data_real_checks_chained_from_exact_previous_post": True,
            "weekly_baseline_equals_exact_sp_post": True,
        },
        "run_paths": {"run_dir_parent": str(RUN_DIR_PARENT),
                      "run_dir_prefix": "run-", "expected_run_dir_name": RUN_DIR_NAME,
                      "scratch_path": SCRATCH_PATH, "fresh_only": True},
        "marker_and_raw": {
            "exclusive_markers": [s["raw_files"]["marker"] for s in steps],
            "raw_files": [s["raw_files"] for s in steps],
            "refusals": "notes/rephase-1-reader-validation-20261226/advance/refusals/refusal-<stage>-<stamp>.json",
            "partials_preserved": True, "cleanup_allowed": False, "retry_allowed": False,
        },
        "confirmation": {
            "required_before_execute": True, "schema_version": CONFIRM_SCHEMA,
            "status": "PENDING",
            "required_fields": {
                "schema_version": CONFIRM_SCHEMA, "verdict": "PASS",
                "independent_of_author_and_implementer": True,
                "plan_sha256": "<sha256 plan.json>",
                "supervisor_sha256": meta["supervisor"]["sha256"],
                "baseline_worktree_inventory_sha256": BASE_WT["inventory_sha256"],
                "baseline_git_inventory_sha256": BASE_GIT["inventory_sha256"],
                "approved_scope": SCOPE, "approved_operation": OPERATION,
                "confirmed_utc": "<UTC ending Z>",
            },
        },
        "boundary": ("Prepared only; no project execution/import/action, no runtime writes, no State/checkpoint "
                     "creation, no Git command, network, subagent, marker or child. Pending independent "
                     "confirmation and root dispatch."),
    }
    data = (json.dumps(plan, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    fd = os.open(PLAN_PATH, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o664)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise RuntimeError("short write plan")
            off += n
    finally:
        os.close(fd)
    os.chmod(PLAN_PATH, 0o664)
    return {"status": plan["status"], "plan_path": str(PLAN_PATH.relative_to(WS)),
            "plan_bytes": len(data), "plan_sha256": _sha_bytes(data),
            "planner_sha256": _s256_file(PLANNER),
            "supervisor_sha256": meta["supervisor"]["sha256"],
            "adapter_sha256": meta["adapter"]["sha256"],
            "operation": OPERATION, "scope": SCOPE, "step_order": plan["step_order"],
            "new_files": 4, "changed_files": 2, "state_advance": "pending_later_dispatch"}


def data_preflight():
    if DATA_PATH.exists():
        raise RuntimeError("data-preflight-advance-stage.json already exists")
    plan_b = PLAN_PATH.read_bytes()
    plan = _strict_json(plan_b, "plan")
    if (plan.get("schema") != PLAN_SCHEMA or plan.get("operation") != OPERATION
            or plan.get("scope") != SCOPE):
        raise RuntimeError("plan identity/schema mismatch")
    plan_sha = _sha_bytes(plan_b)
    if plan.get("controller", {}).get("sha256") != _s256_file(PLANNER):
        raise RuntimeError("plan controller pin mismatch")
    if plan.get("supervisor", {}).get("sha256") != _s256_file(SUPERVISOR):
        raise RuntimeError("plan supervisor pin mismatch")
    if plan.get("adapter", {}).get("sha256") != _s256_file(ADAPTER):
        raise RuntimeError("plan adapter pin mismatch")
    if plan.get("baseline_worktree") != BASE_WT or plan.get("baseline_git") != BASE_GIT:
        raise RuntimeError("plan baseline pins mismatch")
    evidence = _verify_all()
    steps = plan.get("steps", [])
    if [s.get("key") for s in steps] != ["SP_ADVANCE_STAGE", "W34_ADVANCE_STAGE"]:
        raise RuntimeError("plan step order mismatch")
    if plan.get("expected_outputs") != _expected_outputs(steps):
        raise RuntimeError("plan expected outputs mismatch")
    if plan.get("preserved_pins") != evidence["preserved_pins"]:
        raise RuntimeError("plan preserved pins mismatch")
    if plan.get("route_facts") != evidence["route_facts"] \
            or plan.get("production_config") != evidence["production_config"] \
            or plan.get("source_api_and_cli") != evidence["source_api_and_cli"] \
            or plan.get("time_and_stdout_policy") != evidence["time_and_stdout_policy"] \
            or plan.get("adapter", {}) != evidence["adapter_config"] \
            or plan.get("target_absence") != evidence["target_absence"] \
            or plan.get("post_build_v2_run") != evidence["post_build_v2_run"]:
        raise RuntimeError("plan verification facts differ from DATA verification")
    summaries = []
    produced = set()
    for s in steps:
        cmd = s.get("command", {})
        code = cmd.get("code", "")
        if not isinstance(code, str) or cmd.get("argv") != ["python3", "-B", "-c", code] \
                or cmd.get("code_sha256") != _sha_bytes(code.encode()) \
                or cmd.get("cwd") != str(COPY) or cmd.get("timeout_sec") != 1200 \
                or cmd.get("term_grace_sec") != 5 or cmd.get("child_umask") != "0o002":
            raise RuntimeError(f"step command pin mismatch {s.get('key')}")
        compile(code, f"<plan-{s.get('key')}>", "exec")
        for p in s.get("required_absent_paths", []):
            if os.path.lexists(COPY / p):
                raise RuntimeError(f"required-absent present {p}")
        for p in s.get("required_present_paths", []):
            if p in produced:
                continue
            if not (COPY / p).is_file() or (COPY / p).is_symlink():
                raise RuntimeError(f"required-present missing {p}")
        produced.update(r["rel"] for r in s["expected_new_files"])
        produced.update(r["rel"] for r in s["expected_changed_files"])
        summaries.append({"key": s["key"], "action": s["action"], "route": s["route"],
                          "code_sha256": cmd["code_sha256"],
                          "expected_delta": s["expected_count_delta"],
                          "expected_new_files": s["expected_new_files"],
                          "expected_changed_files": s["expected_changed_files"],
                          "pre_state": s["pre_state"],
                          "expected_history_entry": s["expected_history_entry"],
                          "stdout_spec": s["stdout_spec"]})
    if plan.get("confirmation", {}).get("status") != "PENDING" \
            or plan.get("confirmation", {}).get("required_before_execute") is not True:
        raise RuntimeError("plan confirmation status mismatch")
    for name in (RUN_DIR_PARENT / RUN_DIR_NAME, INITIAL / "refusals",
                 INITIAL / "independent-confirmation.json"):
        if os.path.lexists(name):
            raise RuntimeError(f"unexpected existing advance-stage artifact {name}")
    if os.path.lexists(SCRATCH_PATH):
        raise RuntimeError("advance-stage scratch already exists")
    esc = _verify_supervisor_selfcheck()
    H = _weekly02()
    wt2, git2 = H.walk_tree(COPY, True), H.walk_tree(COPY / ".git", False)
    if wt2["inventory_sha256"] != BASE_WT["inventory_sha256"] \
            or wt2["content_digest"] != BASE_WT["content_digest"] \
            or wt2["nodes_meta_digest"] != BASE_WT["nodes_meta_digest"] \
            or git2["inventory_sha256"] != BASE_GIT["inventory_sha256"] \
            or git2["content_digest"] != BASE_GIT["content_digest"] \
            or git2["nodes_meta_digest"] != BASE_GIT["nodes_meta_digest"] \
            or _s256_file(COPY / ".git/index") != BASE_GIT["index_sha256"]:
        raise RuntimeError("copy changed during advance-stage DATA preflight")
    out = {
        "schema": DATA_SCHEMA, "status": "DATA_PREFLIGHT_PASS",
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "plan_path": str(PLAN_PATH.relative_to(WS)), "plan_sha256": plan_sha,
        "planner_sha256": _s256_file(PLANNER),
        "supervisor_sha256": _s256_file(SUPERVISOR),
        "adapter_sha256": _s256_file(ADAPTER),
        "operation": OPERATION, "scope": SCOPE, "copy": str(COPY),
        "baseline_worktree": BASE_WT, "baseline_git": BASE_GIT,
        **evidence,
        "executor_self_check": esc,
        "step_summaries": summaries,
        "markers_created": [], "children_launched": [], "project_imports": [],
        "network": False, "real_action_executed": False, "runtime_writes": False,
        "state_advanced": False,
        "copy_unchanged_after_data_preflight": True,
        "git_unchanged_after_data_preflight": True,
        "pre_post_hashes": {
            "worktree_inventory_sha256": wt2["inventory_sha256"],
            "worktree_content_digest": wt2["content_digest"],
            "worktree_nodes_meta_digest": wt2["nodes_meta_digest"],
            "git_inventory_sha256": git2["inventory_sha256"],
            "git_content_digest": git2["content_digest"],
            "index_sha256": _s256_file(COPY / ".git/index"),
        },
        "boundary": ("Preparation/DATA preflight only; no real advance-stage CLI action, State/checkpoint write, "
                     "runtime write, marker, child, project import, Git command, network or confirmation. "
                     "Pending independent confirmation and root dispatch."),
    }
    data = (json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    fd = os.open(DATA_PATH, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o664)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise RuntimeError("short write data preflight")
            off += n
    finally:
        os.close(fd)
    os.chmod(DATA_PATH, 0o664)
    return {"status": "DATA_PREFLIGHT_PASS", "out": str(DATA_PATH.relative_to(WS)),
            "bytes": len(data), "sha256": _sha_bytes(data), "plan_sha256": plan_sha,
            "executor_self_check_passed": esc["passed"],
            "markers_created": [], "children_launched": [], "project_imports": [],
            "real_action_executed": False, "runtime_writes": False,
            "state_advanced": False}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    sub.add_parser("data-preflight")
    args = ap.parse_args()
    try:
        out = build_plan() if args.cmd == "plan" else data_preflight()
        print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "STOP_UNEXPECTED_ERROR",
                          "error": f"{type(exc).__name__}: {exc}",
                          "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
                         indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
