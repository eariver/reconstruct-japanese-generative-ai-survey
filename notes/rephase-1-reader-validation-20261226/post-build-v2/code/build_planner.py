#!/usr/bin/env python3
"""Preparation/plan and DATA preflight for reader-validation post-build-v2.

No project imports/execution, no Git commands, no network/subagents, no real
review/Gate/stage action. Uses confirmed weekly-02 pure helpers and verifies
actual candidate source time/CLI handling plus independent post payloads.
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
INITIAL = PACKET / "post-build-v2"
CODE_DIR = INITIAL / "code"
COPY = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
ADAPTER = CODE_DIR / "build_adapter.py"
SUPERVISOR = CODE_DIR / "build_supervisor.py"
PLANNER = pathlib.Path(__file__).resolve()
PLAN_PATH = INITIAL / "plan.json"
DATA_PATH = INITIAL / "data-preflight-post-build-v2.json"
WEEKLY02 = WS / "notes/rephase-1-reader-layout-20261226/weekly-02/code/weekly_supervisor.py"
WEEKLY02_PIN = (18824, "9719fb8b476ae52d1960d2b1b6b06b95deaea7d8b23f82df646a9d9493e458c6")
POST_DIR = PACKET / "post"
INIT_RUN = PACKET / "initial-build-v2/run-initial-build-v2-01/run-evidence.json"
INIT_RUN_PIN = (120914, "d29fd4ad256d6d2f680014c71fe6069c29e0066ec907ab6cc8fa8b50c813cf62")
EXPECTED_COMMIT_SHA = "acde3d9f874bfe7e38babbbf38279c9b3049dcb8"
PLAN_SCHEMA = "rephase-1-reader-validation-post-build-v2"
CONFIRM_SCHEMA = "rephase-1-reader-validation-post-build-v2-confirmation-v1"
DATA_SCHEMA = "rephase-1-reader-validation-post-build-v2-data-preflight-v1"
OPERATION = "run-post-build-v2-01"
SCOPE = "SP_THEN_W34_POST_REVIEWS_GATE_STAGE_VALIDATION"
RUN_DIR_NAME = "run-post-build-v2-01"
RUN_DIR_PARENT = INITIAL
SCRATCH_PATH = "/tmp/opencode/reader-validation-post-build-v2-01"
SP_ID = "SP-efficient-llm-2026"
W34_ID = "2026-W34"

BASE_WT = {
    "files": 12392, "dirs": 283, "total_bytes": 353159897,
    "inventory_sha256": "7b375e037ca602ba3c2245b05d0e8c169dd915d4e85e9f94f40d89f391e61aa0",
    "content_digest": "cc7e481b0f418cf95ebd420a5ede8c4b2c0df41d5408dd731e9a0b72abd67586",
    "dirs_digest": "28bc5bd205295e2fe0671d3de8bf522d36e015dfbdff94ec08915a12f7f6ac35",
    "nodes_meta_digest": "f2780fc2e2cf0120e502c8e98d4142b8e98de6dbd99a7f49632ae1b57c5c2c23",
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
POST_INPUT_PINS = {
    (SP_ID, "SEMANTIC_EDITORIAL"): ("SP-semantic.json", 31949,
        "21636be53bdd5ee7d53fece40a0102273e31a058424cbd8db2a4044aebc7b3f9"),
    (SP_ID, "VISUAL"): ("SP-visual.json", 11203,
        "0c7bd7a2cbadaa600cac2d84eb05126657f1c29d94b66db8883272e660cbaeb1"),
    (W34_ID, "SEMANTIC_EDITORIAL"): ("W34-semantic.json", 19793,
        "903a131d514190c1eb10edf3d3bd7e0f9f0e899dbfe7960a060d2512fd539e83"),
    (W34_ID, "VISUAL"): ("W34-visual.json", 5908,
        "4b8e42729b5ec0dd242764809e36cd4fe3465c5ddbeb26a01aef849bee385b84"),
}
EXPECTED_STAGE_REPORT = {
    SP_ID: (f"sources/{SP_ID}/orchestration/v2/stage-validation/"
            "stage-validation-post-build-v2-SP.json"),
    W34_ID: (f"sources/{W34_ID}/orchestration/v2/stage-validation/"
             "stage-validation-post-build-v2-W34.json"),
}


def _pin(rel, n, mode, h):
    return {"rel": rel, "bytes": n, "mode": mode, "sha256": h}


PRESERVED_PINS = {
    # existing frozen source/state/profile/receipt/pre-TeX/PDF authorities
    f"sources/{SP_ID}/production-profile.json": _pin(f"sources/{SP_ID}/production-profile.json", 13748, "0o664", "aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45"),
    f"sources/{SP_ID}/production-state.json": _pin(f"sources/{SP_ID}/production-state.json", 5623, "0o664", "6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed"),
    f"sources/{SP_ID}/architecture-v2.json": _pin(f"sources/{SP_ID}/architecture-v2.json", 33219, "0o664", "4af84ab37d60145407adf393a519077aeb5debaea33f0f8305fda636a858396c"),
    f"sources/{SP_ID}/gates/architecture-approval.json": _pin(f"sources/{SP_ID}/gates/architecture-approval.json", 700, "0o664", "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54"),
    "surveys/special/efficient-llm-2026/main.tex": _pin("surveys/special/efficient-llm-2026/main.tex", 251038, "0o644", "be39d51810c060da3502fa4db4d85ac654ce76f6242177dfb9ca3f86b93680e3"),
    "surveys/special/efficient-llm-2026/references.bib": _pin("surveys/special/efficient-llm-2026/references.bib", 28702, "0o644", "cc3917cb5f8532de75270bcad7dfa9928acf6a39fb98a8d39effb3d6b4679080"),
    "surveys/special/efficient-llm-2026/jgaisurvey.sty": _pin("surveys/special/efficient-llm-2026/jgaisurvey.sty", 6620, "0o644", "b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11"),
    "surveys/special/efficient-llm-2026/main.pdf": _pin("surveys/special/efficient-llm-2026/main.pdf", 748333, "0o664", "347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93"),
    "surveys/special/efficient-llm-2026/main.log": _pin("surveys/special/efficient-llm-2026/main.log", 117542, "0o664", "19cc227d211685e065fe10de8bc29b631595cf7934e02d62d465f15ddf0f82cb"),
    "surveys/special/efficient-llm-2026/main.pdf.sha256": _pin("surveys/special/efficient-llm-2026/main.pdf.sha256", 75, "0o644", "8381bd76ba4f24c2f93d8561a07b7f98da0d3f92907a010648ba5396b673b241"),
    f"sources/{SP_ID}/publication/v2/validated-source-manifest.json": _pin(f"sources/{SP_ID}/publication/v2/validated-source-manifest.json", 83597, "0o644", "e3980a5a3a7ea234ab61dbc48da58faa9d8a05e858f460c6062035c800f8ee40"),
    f"sources/{SP_ID}/publication/v2/reader-surface-semantic-review-v2.json": _pin(f"sources/{SP_ID}/publication/v2/reader-surface-semantic-review-v2.json", 24467, "0o664", "b4e26a0e70e93428a9625c3b47c9006fd6e7936f2ec4c1ae339edd6e289176f1"),
    f"sources/{SP_ID}/publication/v2/reader-surface-input-v2.json": _pin(f"sources/{SP_ID}/publication/v2/reader-surface-input-v2.json", 256796, "0o644", "28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411"),
    f"sources/{SP_ID}/publication/v2/interactive-semantic-publication-input.json": _pin(f"sources/{SP_ID}/publication/v2/interactive-semantic-publication-input.json", 224133, "0o644", "647c6e6125269a47e503d9397235188cb529b626274217b7f91a87ad176899aa"),
    f"sources/{W34_ID}/production-profile.json": _pin(f"sources/{W34_ID}/production-profile.json", 2371, "0o664", "2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1"),
    f"sources/{W34_ID}/production-state.json": _pin(f"sources/{W34_ID}/production-state.json", 5467, "0o664", "9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab"),
    f"sources/{W34_ID}/architecture-v2.json": _pin(f"sources/{W34_ID}/architecture-v2.json", 24447, "0o664", "9a76294ef05688c11fa6e114e96c98723e47c418522998ce835385c12a595615"),
    f"sources/{W34_ID}/gates/architecture-approval.json": _pin(f"sources/{W34_ID}/gates/architecture-approval.json", 674, "0o664", "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065"),
    "surveys/weekly/2026-W34/main.tex": _pin("surveys/weekly/2026-W34/main.tex", 54260, "0o664", "72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19"),
    "surveys/weekly/2026-W34/references.bib": _pin("surveys/weekly/2026-W34/references.bib", 12701, "0o664", "c5bdc3f950a73001dd55750541810bb380f009e28c7acd23a513c84919dcab46"),
    "surveys/weekly/2026-W34/jgaisurvey.sty": _pin("surveys/weekly/2026-W34/jgaisurvey.sty", 6620, "0o664", "b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11"),
    "surveys/weekly/2026-W34/main.pdf": _pin("surveys/weekly/2026-W34/main.pdf", 380581, "0o664", "ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b"),
    "surveys/weekly/2026-W34/main.log": _pin("surveys/weekly/2026-W34/main.log", 99109, "0o664", "dc274d308e36d4a7dba395d4f361dd36761c1a653e16a8b83ea6e630ea0828e4"),
    "surveys/weekly/2026-W34/main.pdf.sha256": _pin("surveys/weekly/2026-W34/main.pdf.sha256", 75, "0o644", "e42277b24f8fb3563eaa508d9155c244081ba44d086f8651019202c9f86fefc9"),
    f"sources/{W34_ID}/publication/v2/validated-source-manifest.json": _pin(f"sources/{W34_ID}/publication/v2/validated-source-manifest.json", 171490, "0o664", "fe6eec1a0f2faea532c30d54a4870a02b77e97328857c30bc9364fef7d7a5b1c"),
    f"sources/{W34_ID}/publication/v2/reader-surface-semantic-review-v2.json": _pin(f"sources/{W34_ID}/publication/v2/reader-surface-semantic-review-v2.json", 20769, "0o664", "f2e97dc28c93e819d552f4e37e0e54a1a934bd3df8372ebd437c59565141a195"),
    f"sources/{W34_ID}/publication/v2/reader-surface-input-v2.json": _pin(f"sources/{W34_ID}/publication/v2/reader-surface-input-v2.json", 101135, "0o664", "f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a"),
    f"sources/{W34_ID}/publication/v2/interactive-semantic-publication-input.json": _pin(f"sources/{W34_ID}/publication/v2/interactive-semantic-publication-input.json", 103352, "0o664", "e4c8d970c12f4f5684da86967fd17b2af3521c0fc66739601b3c97b5039266e6"),
    f"sources/{W34_ID}/publication/v2/quality/subject-entity-property-binding.json": _pin(f"sources/{W34_ID}/publication/v2/quality/subject-entity-property-binding.json", 14700, "0o664", "294cd00e09730ebd22a7c2c5b52aee3fae3af102b551ed718384df4dc00586de"),
    # initial-build-v2 current artifacts
    "sources/SP-efficient-llm-2026/publication/v2/reader-manuscript-v2.json": _pin("sources/SP-efficient-llm-2026/publication/v2/reader-manuscript-v2.json", 20387, "0o664", "1561b7a1c4e128607cc5634fe2f1a815dfeb1597619fb0558219a05d3044100e"),
    "sources/SP-efficient-llm-2026/publication/v2/quality-regression-bundle-v2.json": _pin("sources/SP-efficient-llm-2026/publication/v2/quality-regression-bundle-v2.json", 3531, "0o664", "6a53599fe88848836e480dac39251d52d8d5c2c8ce4ef4f33c18fd9df20f6a62"),
    "sources/SP-efficient-llm-2026/publication/v2/quality/empty-wrapper-suppression.json": _pin("sources/SP-efficient-llm-2026/publication/v2/quality/empty-wrapper-suppression.json", 7787, "0o664", "a045ac0de54f5d3163d32c60ca05228209b4cc9d79e66753dc65956330a63f54"),
    "sources/SP-efficient-llm-2026/publication/v2/quality/identifier-preservation.json": _pin("sources/SP-efficient-llm-2026/publication/v2/quality/identifier-preservation.json", 24689, "0o664", "4acbf12e155a55a8dc9b8caba50b4ebca5e1b98c98bcde4f71bce738cd47fb4d"),
    "sources/SP-efficient-llm-2026/publication/v2/quality/pdf-preflight.json": _pin("sources/SP-efficient-llm-2026/publication/v2/quality/pdf-preflight.json", 7219, "0o664", "42cc81554c2ee958d18e9e1f9bb8ec31ec8b8a8f3ecf04bf4c05e95f9716e729"),
    "sources/SP-efficient-llm-2026/publication/v2/quality/subject-entity-property-binding.json": _pin("sources/SP-efficient-llm-2026/publication/v2/quality/subject-entity-property-binding.json", 254068, "0o664", "9c1f2fa388db0e3433ac041db9a872c8dcc91670741d01aa15e4d4db77988b1e"),
    "sources/2026-W34/publication/v2/reader-manuscript-v2.json": _pin("sources/2026-W34/publication/v2/reader-manuscript-v2.json", 18053, "0o664", "06cea6777da59bf855b2861347e05d9f171e3ee29370c3777f623fbcdd2ba5a7"),
    "sources/2026-W34/publication/v2/quality-regression-bundle-v2.json": _pin("sources/2026-W34/publication/v2/quality-regression-bundle-v2.json", 2729, "0o664", "cde895e877660aabc154fece4a4b3d3163f548e3165dc71a29af88e193ace6b1"),
    "sources/2026-W34/publication/v2/quality/identifier-preservation.json": _pin("sources/2026-W34/publication/v2/quality/identifier-preservation.json", 13906, "0o664", "9cf52b3902ce1a8fc62a07f1532c1af91f98c75c90104ad603a5c4d2b203dcb8"),
    "sources/2026-W34/publication/v2/quality/pdf-preflight.json": _pin("sources/2026-W34/publication/v2/quality/pdf-preflight.json", 7085, "0o664", "ebe852b3ef4ed4924a0e4c5f2aa96da0b58989cbe5429bcd817547d9cbbcaf6e"),
}
EXPECTED_SIGS = {
    "build_review_record": (["repo_root", "manuscript_path", "pdf_path", "page_count",
                             "review_kind", "checks", "reviewed_by", "recorded_at",
                             "output_path"],
                            ["renewal_source_proof_ref", "state_path"]),
    "validate_review_record": (["repo_root", "path"],
                               ["issue_id", "expected_kind", "renewal_source_proof_ref"]),
    "build_reader_surface_gate": (["repo_root", "manuscript_path", "semantic_review_path"],
                                  ["suppressions_path", "output_path", "evaluated_by",
                                   "recorded_at", "state_path"]),
    "validate_reader_surface_gate": (["repo_root", "path"],
                                     ["issue_id", "publication_profile",
                                      "expected_manuscript_path", "state_path",
                                      "expected_proof_ref", "expected_receipt_ref"]),
    "validate_stage": (["repo_root", "cfg", "state_path", "supplied", "output_path",
                        "recorded_at"], []),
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
        allowed = {"__future__", "argparse", "datetime", "hashlib", "json", "os",
                   "pathlib", "stat", "subprocess", "sys"}
        if set(top_imports) - allowed:
            raise RuntimeError(f"adapter top-level non-stdlib imports: {sorted(set(top_imports) - allowed)}")
        mod = _load_pinned_module(ADAPTER, (ADAPTER.stat().st_size, _s256_file(ADAPTER)),
                                  "reader_validation_post_adapter")
        _LOADED["adapter"] = mod
        _LOADED["adapter_info"] = {"path": str(ADAPTER.relative_to(WS)),
                                   "bytes": ADAPTER.stat().st_size,
                                   "sha256": _s256_file(ADAPTER),
                                   "top_level_imports": sorted(top_imports)}
    return _LOADED["adapter"]


def _verify_baseline():
    H = _weekly02()
    wt = H.walk_tree(COPY, True)
    git = H.walk_tree(COPY / ".git", False)
    idx = COPY / ".git/index"
    idx_b = idx.read_bytes()
    idx_st = os.lstat(idx)
    checks = {
        "worktree_initial_build_v2_post": all([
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
    irb = INIT_RUN.read_bytes()
    if (len(irb), _sha_bytes(irb)) != INIT_RUN_PIN:
        raise RuntimeError("initial-build-v2 run-evidence pin mismatch")
    ir = _strict_json(irb, "initial-build-v2 run-evidence")
    if ir.get("status") != "INITIAL_BUILD_SEQUENCE_PASS":
        raise RuntimeError("initial-build-v2 run status mismatch")
    fsh = ir.get("final_state_hashes", {})
    if fsh.get("worktree") != {
            "count": BASE_WT["files"], "dir_count": BASE_WT["dirs"],
            "total_bytes": BASE_WT["total_bytes"],
            "inventory_sha256": BASE_WT["inventory_sha256"],
            "content_digest": BASE_WT["content_digest"],
            "dirs_digest": BASE_WT["dirs_digest"],
            "nodes_meta_digest": BASE_WT["nodes_meta_digest"]} \
            or fsh.get("git") != {
            "count": BASE_GIT["files"], "dir_count": BASE_GIT["dirs"],
            "total_bytes": BASE_GIT["total_bytes"],
            "inventory_sha256": BASE_GIT["inventory_sha256"],
            "content_digest": BASE_GIT["content_digest"],
            "dirs_digest": BASE_GIT["dirs_digest"],
            "nodes_meta_digest": BASE_GIT["nodes_meta_digest"]} \
            or fsh.get("index_sha256") != BASE_GIT["index_sha256"]:
        raise RuntimeError("initial-build-v2 final state differs from post baseline")
    pins = H.verify_pin_list(COPY, PRESERVED_PINS)
    return wt, git, {
        "checks": checks, "preserved_pins_verified": len(pins),
        "initial_build_v2_run": {
            "path": str(INIT_RUN.relative_to(WS)), "bytes": INIT_RUN_PIN[0],
            "sha256": INIT_RUN_PIN[1], "status": ir["status"],
            "final_state_matches_baseline": True,
        },
    }


def _expected_review_ids(route, review_kind, cfg, review_contract, profile):
    rp = profile["research_profile"]
    pp = profile["publication_profile"]
    rows = list(cfg["quality_review"]["core"]) \
        + list(cfg["quality_review"]["research_profiles"].get(rp, [])) \
        + list(cfg["quality_review"]["publication_profiles"].get(pp, []))
    want = "AGENT_SEMANTIC" if review_kind == "SEMANTIC_EDITORIAL" else "AGENT_VISUAL"
    lane = "semantic" if review_kind == "SEMANTIC_EDITORIAL" else "visual"
    ids = {r["check_id"] for r in rows if r["kind"] == want}
    for section in (review_contract.get("core", {}),
                    review_contract.get("research_profiles", {}).get(rp, {}),
                    review_contract.get("publication_profiles", {}).get(pp, {})):
        ids.update(section.get(lane, []))
    return sorted(ids), rp, pp


def _verify_route_and_post(A, wt):
    cfg = _strict_json((COPY / "config/survey-production-v2.json").read_bytes(),
                       "production config")
    rev = _strict_json((COPY / "config/publication-review-v2.json").read_bytes(),
                       "review contract")
    if A.REPO_ROOT.resolve() != COPY.resolve() or A.WS.resolve() != WS.resolve() \
            or A.PACKET.resolve() != PACKET.resolve() or A.POST_DIR.resolve() != POST_DIR.resolve():
        raise RuntimeError("adapter path constants mismatch")
    adapter_text = ADAPTER.read_text(encoding="utf-8")
    if (hasattr(A, "STAGE_RECORDED_AT") or A.EXPECTED_COMMIT_SHA != EXPECTED_COMMIT_SHA
            or "STAGE_RECORDED_AT" in adapter_text or ("--recorded" + "-at") in adapter_text):
        raise RuntimeError("adapter global constants mismatch or fixed stage timestamp present")
    if set(A.ROUTES) != {SP_ID, W34_ID} or set(A.ACTIONS) != {
            "build-review-record", "build-reader-surface-gate", "run-stage-validation"}:
        raise RuntimeError("adapter route/action set mismatch")
    route_facts = {}
    post_summaries = []
    marker_checks = {}
    pre_tex_summaries = {}
    for route in (SP_ID, W34_ID):
        r = A.ROUTES[route]
        short = "SP" if route == SP_ID else "W34"
        if r["short"] != short:
            raise RuntimeError("adapter short route mismatch")
        profile = _strict_json((COPY / r["profile_rel"]).read_bytes(), f"{route} profile")
        if (profile["issue_id"] != route or profile["research_profile"] != r["research_profile"]
                or profile["publication_profile"] != r["publication_profile"]):
            raise RuntimeError("adapter/profile identity mismatch")
        pins = {}
        for k in ("profile_rel", "state_rel", "manuscript_rel", "main_rel", "pdf_rel",
                  "bundle_rel", "receipt_rel", "pre_tex_review_rel", "pre_tex_surface_rel"):
            pk = k.replace("_rel", "_pin")
            b = (COPY / r[k]).read_bytes()
            if r[pk] != (len(b), _sha_bytes(b)):
                raise RuntimeError(f"adapter {route} {k} pin differs from actual file")
            pins[k] = {"path": r[k], "bytes": len(b), "sha256": _sha_bytes(b)}
        # canonical paths for route outputs
        expected_paths = {
            "gate_rel": f"sources/{route}/publication/v2/reader-surface-gate-v2.json",
            "stage_report_rel": EXPECTED_STAGE_REPORT[route],
            "SEMANTIC_EDITORIAL": f"sources/{route}/publication/v2/semantic-editorial-review-v2.json",
            "VISUAL": f"sources/{route}/publication/v2/visual-review-v2.json",
        }
        if r["gate_rel"] != expected_paths["gate_rel"] \
                or r["stage_report_rel"] != expected_paths["stage_report_rel"]:
            raise RuntimeError("adapter gate/stage output path mismatch")
        expected_deriv = (
            ("LONGFORM_GENERATED_V1", "LONGFORM_MAIN_BIB_STYLE")
            if profile["publication_profile"] == "LONGFORM_SPECIAL"
            else ("WEEKLY_GENERATED_V2", "WEEKLY_MAIN_BIB_STYLE"))
        if (r["gate_derivation_route"], r["gate_derivation_scope"]) != expected_deriv:
            raise RuntimeError("adapter Gate derivation expectation mismatch")
        # pre-TeX review timing/files
        pre_path = COPY / r["pre_tex_review_rel"]
        pre_doc = _strict_json(pre_path.read_bytes(), "pre-TeX review")
        if (pre_doc.get("issue_id") != route or pre_doc.get("publication_profile") != r["publication_profile"]
                or pre_doc.get("decision") != "PASS" or pre_doc.get("status") != "PASSED"
                or pre_doc.get("recorded_at") != r["pre_tex_recorded_at"]
                or pre_doc.get("reviewed_at") != r["pre_tex_reviewed_at"]
                or pre_doc.get("review_sha256") != r["pre_tex_review_sha"]
                or pre_doc.get("reviewed_surface") != {
                    "path": r["pre_tex_surface_rel"], "sha256": r["pre_tex_surface_pin"][1]}):
            raise RuntimeError("pre-TeX review time/identity/surface mismatch")
        pre_tex_summaries[route] = {
            "path": r["pre_tex_review_rel"], "bytes": r["pre_tex_review_pin"][0],
            "sha256": r["pre_tex_review_pin"][1],
            "recorded_at": pre_doc["recorded_at"], "reviewed_at": pre_doc["reviewed_at"],
            "reviewed_by": pre_doc["reviewed_by"], "review_sha256": pre_doc["review_sha256"],
            "surface_path": r["pre_tex_surface_rel"],
            "surface_sha256": r["pre_tex_surface_pin"][1],
            "gate_expected_recorded_at": pre_doc["recorded_at"],
            "gate_expected_semantic_authority_recorded_at": pre_doc["recorded_at"],
            "gate_expected_semantic_authority_reviewed_at": pre_doc["reviewed_at"],
            "recorded_at_equals_reviewed_at": pre_doc["recorded_at"] == pre_doc["reviewed_at"],
        }
        review_summaries = {}
        docs = {}
        for kind in ("SEMANTIC_EDITORIAL", "VISUAL"):
            spec = r["reviews"][kind]
            fname, n, h = POST_INPUT_PINS[(route, kind)]
            p = POST_DIR / fname
            b = p.read_bytes()
            if (len(b), _sha_bytes(b)) != (n, h):
                raise RuntimeError(f"post input pin mismatch {route} {kind}")
            if spec["packet_rel"] != f"notes/rephase-1-reader-validation-20261226/post/{fname}" \
                    or spec["packet_pin"] != (n, h) \
                    or spec["output_rel"] != expected_paths[kind]:
                raise RuntimeError(f"adapter post spec path/pin mismatch {route} {kind}")
            doc = _strict_json(b, f"post {route} {kind}")
            exp_ids, rp, pp = _expected_review_ids(route, kind, cfg, rev, profile)
            if (rp != r["research_profile"] or pp != r["publication_profile"]):
                raise RuntimeError("profile identity mismatch in expected review IDs")
            if (doc.get("issue_id") != route or doc.get("review_kind") != kind
                    or doc.get("decision") != "PASS" or doc.get("page_count") != spec["page_count"]
                    or doc.get("reviewed_at") != spec["reviewed_at"]
                    or doc.get("reviewed_by") != spec["reviewed_by"]
                    or doc.get("manuscript_sha256") != r["manuscript_pin"][1]
                    or doc.get("pdf_sha256") != r["pdf_pin"][1]
                    or sorted(spec["expected_check_ids"]) != exp_ids):
                raise RuntimeError(f"post payload/adapter mismatch {route} {kind}")
            if set(doc) != {"issue_id", "review_kind", "reviewed_by", "reviewed_at",
                            "manuscript_sha256", "pdf_sha256", "page_count",
                            "decision", "checks"}:
                raise RuntimeError(f"post top-level keys mismatch {route} {kind}")
            checks = doc["checks"]
            if not isinstance(checks, list) or [c["check_id"] for c in checks] != sorted(
                    [c["check_id"] for c in checks]):
                raise RuntimeError("post checks not sorted list")
            if sorted(c["check_id"] for c in checks) != exp_ids \
                    or any(set(c) != {"check_id", "status", "detail", "evidence_locations"}
                           or c["status"] != "PASS" or not c["detail"]
                           or not isinstance(c["evidence_locations"], list)
                           or not c["evidence_locations"]
                           or len(c["evidence_locations"]) != len(set(c["evidence_locations"]))
                           or any(not isinstance(x, str) or not x for x in c["evidence_locations"])
                           for c in checks):
                raise RuntimeError(f"post checks invalid {route} {kind}")
            val_summary, _ = A.validate_post_review_payload(route, kind)
            review_summaries[kind] = {
                "packet_path": spec["packet_rel"], "packet_bytes": n, "packet_sha256": h,
                "output_rel": spec["output_rel"], "reviewed_at": doc["reviewed_at"],
                "reviewed_by": doc["reviewed_by"], "page_count": doc["page_count"],
                "expected_check_ids": exp_ids, "check_count": len(checks),
                "adapter_validator": val_summary,
                "record_output_recorded_at_expected": doc["reviewed_at"],
            }
            docs[kind] = doc
            post_summaries.append(review_summaries[kind])
        # marker checks using actual manuscript/architecture/candidate source contract
        manuscript = _strict_json((COPY / r["manuscript_rel"]).read_bytes(), "manuscript")
        arch_ref = manuscript.get("architecture", {})
        arch_path = COPY / str(arch_ref.get("path", ""))
        if not arch_ref or arch_path.is_symlink() or not arch_path.is_file() \
                or _s256_file(arch_path) != arch_ref.get("sha256"):
            raise RuntimeError("manuscript architecture ref mismatch")
        arch = _strict_json(arch_path.read_bytes(), "architecture")
        mchecks = {"required_markers_verified": True, "kind": profile["publication_profile"]}
        if profile["publication_profile"] == "LONGFORM_SPECIAL":
            sem = docs["SEMANTIC_EDITORIAL"]
            vis = docs["VISUAL"]
            by_sem = {c["check_id"]: set(c["evidence_locations"]) for c in sem["checks"]}
            by_vis = {c["check_id"]: set(c["evidence_locations"]) for c in vis["checks"]}
            pkg_ids = [p["package_id"] for p in arch["packages"]]
            pkg_markers = {f"package:{x}" for x in pkg_ids}
            cov_locs = {loc for row in manuscript["architecture_coverage"]
                        for loc in row["reader_locations"]}
            fin_locs = {loc for row in manuscript["reader_requirements"]
                        if row["requirement_id"] == "FINAL_SYNTHESIS"
                        for loc in row["reader_locations"]}
            max_order = max(p["drafting_order"] for p in arch["packages"])
            finalists = [p["package_id"] for p in arch["packages"]
                         if p["drafting_order"] == max_order]
            if len(finalists) != 1:
                raise RuntimeError("final package ambiguous")
            final_markers = fin_locs | {"reader-role:final-synthesis",
                                        f"package:{finalists[0]}"}
            if (not pkg_markers | cov_locs <= by_sem.get("ARCHITECTURE_CONTENT_FIDELITY", set())
                    or not pkg_markers | cov_locs <= by_sem.get("LONGFORM_TECHNICAL_DEPTH", set())
                    or not final_markers <= by_sem.get("FINAL_SYNTHESIS_QUALITY", set())):
                raise RuntimeError("SP semantic markers missing")
            mixed = {"reader-layout:wide-surfaces-full-width",
                     "reader-layout:references-one-column",
                     "reader-layout:balanced-two-column-narrative"}
            if not mixed <= by_vis.get("LONGFORM_MIXED_LAYOUT", set()):
                raise RuntimeError("SP visual mixed-layout markers missing")
            target = arch.get("page_plan", {}).get("target_pages")
            if not isinstance(target, (int, float)) or isinstance(target, bool) \
                    or sem["page_count"] < target:
                raise RuntimeError("SP page target/marker condition changed")
            mchecks.update({
                "package_markers": sorted(pkg_markers), "coverage_locations": sorted(cov_locs),
                "final_locations": sorted(fin_locs), "final_package": finalists[0],
                "semantic_architecture_fidelity_markers_present": True,
                "semantic_longform_depth_markers_present": True,
                "semantic_final_synthesis_markers_present": True,
                "visual_mixed_layout_markers": sorted(mixed),
                "visual_mixed_layout_markers_present": True,
                "page_count": sem["page_count"], "page_target": target,
                "below_target_markers_required": sem["page_count"] < target,
            })
        else:
            mchecks["note"] = "WEEKLY_MAGAZINE requires no LONGFORM depth/layout markers"
        marker_checks[route] = mchecks
        route_facts[route] = {
            "short": short, "research_profile": r["research_profile"],
            "publication_profile": r["publication_profile"],
            "profile_rel": r["profile_rel"], "profile_pin": list(r["profile_pin"]),
            "state_rel": r["state_rel"], "state_pin": list(r["state_pin"]),
            "manuscript_rel": r["manuscript_rel"], "manuscript_pin": list(r["manuscript_pin"]),
            "architecture_rel": arch_ref["path"],
            "main_rel": r["main_rel"], "main_pin": list(r["main_pin"]),
            "pdf_rel": r["pdf_rel"], "pdf_pin": list(r["pdf_pin"]),
            "bundle_rel": r["bundle_rel"], "bundle_pin": list(r["bundle_pin"]),
            "receipt_rel": r["receipt_rel"], "receipt_pin": list(r["receipt_pin"]),
            "pre_tex_review_rel": r["pre_tex_review_rel"],
            "pre_tex_review_pin": list(r["pre_tex_review_pin"]),
            "pre_tex_recorded_at": r["pre_tex_recorded_at"],
            "pre_tex_reviewed_at": r["pre_tex_reviewed_at"],
            "pre_tex_review_sha": r["pre_tex_review_sha"],
            "pre_tex_surface_rel": r["pre_tex_surface_rel"],
            "pre_tex_surface_pin": list(r["pre_tex_surface_pin"]),
            "gate_rel": r["gate_rel"],
            "gate_derivation_route": r["gate_derivation_route"],
            "gate_derivation_scope": r["gate_derivation_scope"],
            "stage_report_rel": r["stage_report_rel"],
            "reviews": review_summaries,
            "artifact_refs": {
                "reader-manuscript": r["manuscript_rel"],
                "validated-source": r["main_rel"],
                "publication-pdf": r["pdf_rel"],
                "quality-regression-bundle": r["bundle_rel"],
                "semantic-review": expected_paths["SEMANTIC_EDITORIAL"],
                "visual-review": expected_paths["VISUAL"],
                "reader-surface-gate": r["gate_rel"],
            },
        }
    return route_facts, post_summaries, pre_tex_summaries, marker_checks


def _fn_sig(path, name):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    tree = ast.parse(text, filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return ([a.arg for a in node.args.args], [a.arg for a in node.args.kwonlyargs],
                    ast.unparse(node.args))
    raise RuntimeError(f"function missing {path}:{name}")


def _verify_source_facts():
    files = {
        "reader": COPY / "scripts/survey_reader_publication_v2.py",
        "gate": COPY / "scripts/survey_reader_surface_gate_v2.py",
        "stage": COPY / "scripts/survey_stage_validation_v2.py",
        "production": COPY / "scripts/survey_production_v2.py",
    }
    data = {k: v.read_bytes() for k, v in files.items()}
    text = {k: b.decode("utf-8") for k, b in data.items()}
    sigs = {}
    for modkey, names in (("reader", ("build_review_record", "validate_review_record",
                                      "build_reader_surface_gate")),
                          ("gate", ("validate_reader_surface_gate",)),
                          ("stage", ("validate_stage",))):
        for name in names:
            args, kw, sig = _fn_sig(files[modkey], name)
            exp_args, exp_kw = EXPECTED_SIGS[name]
            if args != exp_args or kw != exp_kw:
                raise RuntimeError(f"API signature mismatch {name}: args={args} kwonly={kw}")
            sigs[name] = {"module": modkey, "args": args, "kwonly": kw, "signature": sig}
    facts = {
        "review_record_self_digest": 'payload["review_sha256"] = core.sha256_object(base)' in text["reader"],
        "review_record_recorded_at": '"recorded_at": core.iso_utc(recorded_at)' in text["reader"],
        "review_record_calls_validator": "validate_review_record(" in text["reader"],
        "build_gate_overwrites_recorded_at_from_pre_tex":
            'recorded_at = validated_sem["recorded_at"]' in text["reader"],
        "build_gate_passes_recorded_at_to_evaluate":
            "recorded_at=recorded_at or datetime.now(timezone.utc)" in text["reader"],
        "gate_ts_from_recorded_at": "ts_str = _iso_or_now(recorded_at)" in text["gate"],
        "gate_semantic_recorded_at": '"recorded_at": str(sem_auth_input.get("recorded_at", ts_str))' in text["gate"],
        "gate_semantic_reviewed_at": '"reviewed_at": str(sem_auth_input.get("reviewed_at", validated_sem.get("reviewed_at", ts_str)))' in text["gate"],
        "gate_self_digest": 'report["gate_sha256"] = core.sha256_object(base)' in text["gate"],
        "stage_cli_prints_path": "print(path)" in text["stage"],
        "stage_cli_error_code_2": "return 2" in text["stage"],
        "stage_cli_artifact_append": 'parser.add_argument("--artifact", action="append", default=[])' in text["stage"],
        "stage_cli_required_args_present": all(x in text["stage"] for x in (
            'parser.add_argument("--repo-root"', 'parser.add_argument("--state"',
            'parser.add_argument("--output"')),
        "stage_cli_now_fallback":
            "now = core.parse_instant(args.recorded_at) if args.recorded_at else datetime.now(timezone.utc)" in text["stage"],
        "stage_serializer_utc_seconds":
            'return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")' in text["production"],
        "stage_report_check_id": '"check_id": "CORE_STAGE_CONTRACT"' in text["stage"],
        "stage_report_status": '"status": "PASS"' in text["stage"],
        "stage_report_from_state": '"from_state": state["lifecycle_state"]' in text["stage"],
        "stage_report_to_state": '"to_state": cfg["orchestration"]["stage_plan"][state["lifecycle_state"]]["next_state"]' in text["stage"],
        "stage_report_impl_from_repo_head": "current_impl = core.repository_commit_sha(repo_root)" in text["stage"],
        "stage_report_recorded_at": '"recorded_at": core.iso_utc(recorded_at)' in text["stage"],
        "stage_cli_json_error_rc": "json.JSONDecodeError" in text["stage"],
    }
    if not all(facts.values()):
        raise RuntimeError(f"actual source semantics facts failed: {[k for k, v in facts.items() if not v]}")
    return {
        "files": {k: {"path": str(v.relative_to(WS)), "bytes": len(data[k]),
                      "sha256": _sha_bytes(data[k])} for k, v in files.items()},
        "signatures": sigs, "source_facts": facts,
        "stage_report_expected_keys": sorted([
            "schema_version", "check_id", "status", "issue_id", "from_state", "to_state",
            "production_state", "production_profile", "implementation_commit_sha",
            "contract", "artifacts", "recorded_at"]),
        "stage_report_expected_contract_keys": sorted([
            "pipeline_contract_version", "pipeline_contract_sha256",
            "quality_contract_version", "quality_contract_sha256",
            "research_profile_version", "research_profile_sha256",
            "publication_profile_version", "publication_profile_sha256"]),
        "cli_output_expected": "stdout exact absolute report path + newline; stderr empty; rc0 on success",
    }


def _verify_all():
    H = _weekly02()
    A = _adapter()
    wt, git, base = _verify_baseline()
    route_facts, post_summaries, pre_tex, marker_checks = _verify_route_and_post(A, wt)
    srcfacts = _verify_source_facts()
    # target absence + frozen state conditions
    absent = []
    for route in (SP_ID, W34_ID):
        r = route_facts[route]
        absent.extend([r["reviews"]["SEMANTIC_EDITORIAL"]["output_rel"],
                       r["reviews"]["VISUAL"]["output_rel"], r["gate_rel"],
                       r["stage_report_rel"],
                       f"sources/{route}/orchestration/v2/checkpoints/DRAFT_COMPLETE.json",
                       f"sources/{route}/orchestration/v2/acceptance-revision.guard.json"])
        # ensure no suppression file auto-discovered
        absent.append(f"sources/{route}/publication/v2/reader-surface-suppressions-v2.json")
    present = [p for p in absent if os.path.lexists(COPY / p)]
    if present:
        raise RuntimeError(f"expected absent post-build target(s) present: {present}")
    for route in (SP_ID, W34_ID):
        for d in (f"sources/{route}/publication/v2",
                  f"sources/{route}/orchestration/v2/stage-validation"):
            p = COPY / d
            if p.is_symlink() or not p.is_dir():
                raise RuntimeError(f"expected existing directory missing/alias: {d}")
        st = _strict_json((COPY / route_facts[route]["state_rel"]).read_bytes(), "state")
        if st.get("lifecycle_state") != "DRAFT_COMPLETE" \
                or st.get("next_action") != "stage:reader-publication-validation" \
                or st.get("terminal_reason") is not None \
                or st.get("machine_checkpoints", {}).get("validation") != "pending" \
                or st.get("checkpoint_provenance", {}).get("validation") is not None:
            raise RuntimeError(f"State not frozen DRAFT_COMPLETE/pending for {route}")
    time_handling = {
        route: {
            "pre_tex_recorded_at": pre_tex[route]["recorded_at"],
            "pre_tex_reviewed_at": pre_tex[route]["reviewed_at"],
            "gate_recorded_at_expected": pre_tex[route]["recorded_at"],
            "gate_semantic_authority_recorded_at_expected": pre_tex[route]["recorded_at"],
            "gate_semantic_authority_reviewed_at_expected": pre_tex[route]["reviewed_at"],
            "post_review_to_record_recorded_at": {
                kind: route_facts[route]["reviews"][kind]["reviewed_at"]
                for kind in ("SEMANTIC_EDITORIAL", "VISUAL")
            },
            "stage_validation_cli_recorded_at": "CLI_DETERMINED_AT_EXECUTION",
        } for route in (SP_ID, W34_ID)
    }
    stage_validation_time_binding = {
        "fixed_value": None,
        "cli_recorded_at_argument_supplied": False,
        "recorded_at_source": "stage CLI datetime.now(timezone.utc) at execution",
        "serializer": "core.iso_utc astimezone UTC isoformat timespec=seconds Z",
        "precision": "UTC seconds",
        "report_field": "recorded_at",
        "summary_fields": ["report_recorded_at", "stage_child_begin_utc", "stage_child_end_utc"],
        "binding": ("report recorded_at equals summary report_recorded_at and lies within "
                    "actual stage CLI child begin/end and supervisor child started_utc/ended_utc "
                    "at UTC-second precision"),
        "report_names_operation_specific_timestamp_free": {
            route: route_facts[route]["stage_report_rel"] for route in (SP_ID, W34_ID)
        },
    }
    return {
        "baseline_checks": base["checks"],
        "preserved_pins_verified": base["preserved_pins_verified"],
        "initial_build_v2_run": base["initial_build_v2_run"],
        "route_facts": route_facts,
        "post_inputs": post_summaries,
        "pre_tex_reviews": pre_tex,
        "marker_checks": marker_checks,
        "pre_tex_time_handling": time_handling,
        "stage_validation_time_binding": stage_validation_time_binding,
        "source_api_and_cli": srcfacts,
        "adapter_config": {
            **_LOADED["adapter_info"],
            "routes": sorted(route_facts),
            "actions": sorted(A.ACTIONS),
            "post_payload_validator_exercised": True,
        },
        "target_absence": {"absent_verified": sorted(absent),
                           "states_frozen_DRAFT_COMPLETE_pending": True,
                           "no_state_advance_targets_absent": True},
    }


def _route_present_list(r):
    return [r["profile_rel"], r["state_rel"], r["manuscript_rel"], r["main_rel"],
            r["pdf_rel"], r["bundle_rel"], r["receipt_rel"], r["pre_tex_review_rel"],
            r["pre_tex_surface_rel"]]


def _raw_files(prefix):
    return {"data": f"{prefix}-DATA.json", "marker": f"raw-marker-{prefix}.json",
            "real": f"{prefix}-REAL.json", "stdout": f"{prefix}.stdout.log",
            "stderr": f"{prefix}.stderr.log", "supervision": f"{prefix}-supervision.json",
            "post": f"{prefix}-post.json", "failure": f"{prefix}-failure.json"}


def _step_code(action, route, kind):
    args = ["reader_validation_post_adapter", action, "--route", route]
    if kind:
        args += ["--kind", kind]
    code = (
        "import runpy, sys\n"
        f"sys.argv = {args!r}\n"
        f"runpy.run_path({str(ADAPTER)!r}, run_name='__main__')\n"
    )
    compile(code, "<planned-post-step>", "exec")
    return code


def _make_steps(route_facts, srcfacts):
    defs = [
        ("SP_SEMANTIC_REVIEW", "build-review-record", SP_ID, "semantic", "SP-semantic-review"),
        ("SP_VISUAL_REVIEW", "build-review-record", SP_ID, "visual", "SP-visual-review"),
        ("SP_READER_SURFACE_GATE", "build-reader-surface-gate", SP_ID, None, "SP-reader-surface-gate"),
        ("SP_STAGE_VALIDATION", "run-stage-validation", SP_ID, None, "SP-stage-validation"),
        ("W34_SEMANTIC_REVIEW", "build-review-record", W34_ID, "semantic", "W34-semantic-review"),
        ("W34_VISUAL_REVIEW", "build-review-record", W34_ID, "visual", "W34-visual-review"),
        ("W34_READER_SURFACE_GATE", "build-reader-surface-gate", W34_ID, None, "W34-reader-surface-gate"),
        ("W34_STAGE_VALIDATION", "run-stage-validation", W34_ID, None, "W34-stage-validation"),
    ]
    steps = []
    for key, action, route, kind_arg, prefix in defs:
        r = route_facts[route]
        code = _step_code(action, route, kind_arg)
        allowed = []
        present = _route_present_list(r)
        absent = []
        out_file = None
        stdout = None
        out_check = None
        expected_check_ids = None
        if action == "build-review-record":
            kind = "SEMANTIC_EDITORIAL" if kind_arg == "semantic" else "VISUAL"
            rs = r["reviews"][kind]
            out_rel = rs["output_rel"]
            out_file = {"rel": out_rel, "mode": "0o664", "nlink": 1, "bytes": None,
                        "sha256": None, "nonempty": True, "json_object": True}
            absent = [out_rel]
            allowed = [f"sources/{route}/publication/v2"]
            expected_check_ids = rs["expected_check_ids"]
            tag = "SEMANTIC" if kind == "SEMANTIC_EDITORIAL" else "VISUAL"
            stdout = {
                "keys": ["status", "route", "issue_id", "review_kind", "reviewed_at",
                         "recorded_at", "file_sha256", "review_sha256", "check_ids", "outputs"],
                "fixed": {"status": f"{r['short']}_{tag}_REVIEW_RECORDED",
                          "route": r["short"], "issue_id": route,
                          "review_kind": kind, "reviewed_at": rs["reviewed_at"],
                          "recorded_at": rs["reviewed_at"]},
                "types": {"reviewed_at": "str", "recorded_at": "str",
                          "file_sha256": "hex64", "review_sha256": "hex64",
                          "check_ids": "list[str]", "outputs": "outputs_map"},
                "list_rules": {"check_ids": {"min_items": len(expected_check_ids),
                                             "max_items": len(expected_check_ids),
                                             "unique": True, "all_nonempty_str": True}},
                "output_paths": {"review": out_rel},
            }
            out_check = {
                "rel": out_rel, "self_digest_key": "review_sha256",
                "fixed_fields": {"schema_version": "2.0-rc1", "issue_id": route,
                                 "research_profile": r["research_profile"],
                                 "publication_profile": r["publication_profile"],
                                 "review_kind": kind, "status": "PASSED",
                                 "reviewed_by": rs["reviewed_by"],
                                 "recorded_at": rs["reviewed_at"]},
                "require_distinct_file_and_self_sha": True,
                "verify_review_refs": True,
                "expected_check_ids": expected_check_ids,
            }
            delta = {"files": 1, "dirs": 0}
        elif action == "build-reader-surface-gate":
            out_rel = r["gate_rel"]
            out_file = {"rel": out_rel, "mode": "0o664", "nlink": 1, "bytes": None,
                        "sha256": None, "nonempty": True, "json_object": True}
            absent = [out_rel]
            allowed = [f"sources/{route}/publication/v2"]
            present += [rel for name, rel in r["artifact_refs"].items()
                        if name != "reader-surface-gate"]
            stdout = {
                "keys": ["status", "route", "issue_id", "gate_status",
                         "pre_tex_recorded_at", "pre_tex_reviewed_at", "gate_recorded_at",
                         "semantic_authority_recorded_at", "semantic_authority_reviewed_at",
                         "gate_sha256", "file_sha256", "outputs"],
                "fixed": {"status": f"{r['short']}_READER_SURFACE_GATE_BUILT",
                          "route": r["short"], "issue_id": route, "gate_status": "PASSED",
                          "pre_tex_recorded_at": r["pre_tex_recorded_at"],
                          "pre_tex_reviewed_at": r["pre_tex_reviewed_at"],
                          "gate_recorded_at": r["pre_tex_recorded_at"],
                          "semantic_authority_recorded_at": r["pre_tex_recorded_at"],
                          "semantic_authority_reviewed_at": r["pre_tex_reviewed_at"]},
                "types": {"gate_sha256": "hex64", "file_sha256": "hex64",
                          "outputs": "outputs_map"},
                "output_paths": {"gate": out_rel},
            }
            out_check = {
                "rel": out_rel, "self_digest_key": "gate_sha256",
                "fixed_fields": {"schema_version": "2.0-rc1", "issue_id": route,
                                 "publication_profile": r["publication_profile"],
                                 "status": "PASSED", "recorded_at": r["pre_tex_recorded_at"]},
                "nested_fixed_fields": {
                    "semantic_authority.recorded_at": r["pre_tex_recorded_at"],
                    "semantic_authority.reviewed_at": r["pre_tex_reviewed_at"],
                    "semantic_authority.review_path": r["pre_tex_review_rel"],
                    "semantic_authority.review_sha256": r["pre_tex_review_sha"],
                    "semantic_authority.surface_path": r["pre_tex_surface_rel"],
                    "semantic_authority.surface_sha256": r["pre_tex_surface_pin"][1],
                    "derivation.route": r["gate_derivation_route"],
                    "derivation.scope": r["gate_derivation_scope"],
                    "derivation.receipt.path": r["receipt_rel"],
                    "derivation.receipt.sha256": r["receipt_pin"][1],
                },
                "require_distinct_file_and_self_sha": True,
                "verify_gate_report": True,
            }
            delta = {"files": 1, "dirs": 0}
        else:
            out_rel = r["stage_report_rel"]
            out_file = {"rel": out_rel, "mode": "0o664", "nlink": 1, "bytes": None,
                        "sha256": None, "nonempty": True, "json_object": True}
            absent = [out_rel]
            allowed = [f"sources/{route}/orchestration/v2/stage-validation"]
            present = _route_present_list(r) + list(r["artifact_refs"].values())
            stdout = {
                "keys": ["status", "route", "issue_id", "report_recorded_at",
                         "stage_child_begin_utc", "stage_child_end_utc",
                         "implementation_commit_sha", "from_state", "to_state", "check_id",
                         "artifact_names", "cli_output_path", "file_sha256", "outputs"],
                "fixed": {"status": f"{r['short']}_STAGE_VALIDATION_PASS",
                          "route": r["short"], "issue_id": route,
                          "implementation_commit_sha": EXPECTED_COMMIT_SHA,
                          "from_state": "DRAFT_COMPLETE", "to_state": "VALIDATED_DRAFT",
                          "check_id": "CORE_STAGE_CONTRACT",
                          "cli_output_path": str(COPY / out_rel)},
                "types": {"report_recorded_at": "str",
                          "stage_child_begin_utc": "str", "stage_child_end_utc": "str",
                          "artifact_names": "list[str]", "file_sha256": "hex64",
                          "outputs": "outputs_map"},
                "list_rules": {"artifact_names": {"min_items": 7, "max_items": 7,
                                                  "unique": True, "all_nonempty_str": True}},
                "output_paths": {"report": out_rel},
            }
            out_check = {
                "rel": out_rel,
                "fixed_fields": {"schema_version": "2.0-rc1", "check_id": "CORE_STAGE_CONTRACT",
                                 "status": "PASS", "issue_id": route,
                                 "from_state": "DRAFT_COMPLETE", "to_state": "VALIDATED_DRAFT",
                                 "implementation_commit_sha": EXPECTED_COMMIT_SHA},
                "verify_stage_report": True,
                "stage_timestamp_check": {
                    "report_field": "recorded_at",
                    "summary_field": "report_recorded_at",
                    "window_begin_field": "stage_child_begin_utc",
                    "window_end_field": "stage_child_end_utc",
                    "precision": "utc_seconds",
                    "require_within_supervisor_child_window": True,
                },
                "expected_artifact_refs": r["artifact_refs"],
                "expected_contract_keys": srcfacts["stage_report_expected_contract_keys"],
            }
            delta = {"files": 1, "dirs": 0}
        steps.append({
            "key": key, "kind": "post_build_action", "action": action, "route": route,
            "issue_id": route, "kind_arg": kind_arg,
            "raw_files": _raw_files(prefix),
            "command": {"argv": ["python3", "-B", "-c", code], "code": code,
                        "code_sha256": _sha_bytes(code.encode()), "cwd": str(COPY),
                        "env_template": {
                            "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
                            "HOME": "{scratch}/iso-home", "TMPDIR": "{scratch}/iso-tmp",
                            "XDG_CONFIG_HOME": "{scratch}/iso-xdg", "LANG": "C", "LC_ALL": "C",
                            "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": "/home/eariver/.local",
                            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
                            "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_NO_LAZY_FETCH": "1",
                            "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
                            "GIT_ASKPASS": "/bin/false", "GIT_SSH_COMMAND": "/bin/false",
                        },
                        "timeout_sec": 1200, "term_grace_sec": 5, "child_umask": "0o002"},
            "stdout_spec": stdout, "readback_binding": None,
            "expected_new_files": [out_file], "expected_new_dirs": [],
            "allowed_existing_dir_metadata_change": allowed,
            "required_absent_paths": absent, "required_present_paths": present,
            "expected_count_delta": delta,
            "expected_effect": {
                "build-review-record": "Persist exact independent post review via build_review_record + validate_review_record; recorded_at maps post reviewed_at; self/file SHA distinct.",
                "build-reader-surface-gate": "Build Reader-Surface Gate from canonical pre-TeX review; Gate recorded_at/semantic times bind pre-TeX recorded_at/reviewed_at.",
                "run-stage-validation": "Run normal stage_validation CLI on seven canonical artifacts; CLI determines its own UTC recorded_at at execution; fresh CORE_STAGE_CONTRACT report with actual stage-child begin/end window binding; no State advance.",
            }[action],
            "expected_check_ids": expected_check_ids,
            "output_json_check": out_check,
        })
    return steps


def _expected_outputs(steps):
    files = []
    for s in steps:
        for r in s["expected_new_files"]:
            files.append({"rel": r["rel"], "step": s["key"], "mode": r["mode"],
                          "bytes": r.get("bytes"), "sha256": r.get("sha256")})
    return {"new_files": files, "new_dirs": [], "total_new_files": len(files),
            "total_new_dirs": 0, "steps": len(steps),
            "note": "4 post-build-v2 steps per issue, SP then W34; 8 new JSON reports/files; no State advance"}


def _verify_supervisor_selfcheck():
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    sc = pathlib.Path(f"/tmp/opencode/reader-validation-post-build-v2-preflight-{stamp}")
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
        "spec=importlib.util.spec_from_file_location('post_build_supervisor_selfcheck',sys.argv[1])\n"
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
        raise RuntimeError("self-check wrote bytecode in post-build-v2 code")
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
        raise RuntimeError("fresh post-build run/confirmation slots not absent")
    evidence = _verify_all()
    steps = _make_steps(evidence["route_facts"], evidence["source_api_and_cli"])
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
        "paths": {"candidate_work": str(COPY), "post_build": str(INITIAL),
                  "packet": str(PACKET), "plan": str(PLAN_PATH.relative_to(WS)),
                  "adapter": str(ADAPTER), "supervisor": str(SUPERVISOR),
                  "post_inputs": str(POST_DIR), "initial_build_v2_run": str(INIT_RUN)},
        **meta,
        "baseline_worktree": BASE_WT, "baseline_git": BASE_GIT,
        "initial_build_v2_run": evidence["initial_build_v2_run"],
        "build_metadata": {
            "expected_implementation_commit_sha": EXPECTED_COMMIT_SHA,
            "stage_validation_recorded_at_policy": "CLI-determined at execution; bound within actual stage child begin/end UTC seconds",
            "stage_report_filename_policy": "operation-specific timestamp-free",
        },
        "preserved_pins": PRESERVED_PINS,
        "route_facts": evidence["route_facts"],
        "post_inputs": evidence["post_inputs"],
        "pre_tex_reviews": evidence["pre_tex_reviews"],
        "marker_checks": evidence["marker_checks"],
        "pre_tex_time_handling": evidence["pre_tex_time_handling"],
        "stage_validation_time_binding": evidence["stage_validation_time_binding"],
        "source_api_and_cli": evidence["source_api_and_cli"],
        "target_absence": evidence["target_absence"],
        "steps": steps, "step_order": [s["key"] for s in steps],
        "expected_outputs": _expected_outputs(steps),
        "execution_contract": {
            "order": [s["key"] for s in steps],
            "per_step_sequence": ["DATA check against exact previous verified post",
                                  "exclusive marker",
                                  "REAL preflight against same exact previous post",
                                  "child python3 -B -c cwd exact candidate",
                                  "post delta/DB/stdout/output-json check",
                                  "record exact next post"],
            "child_form": "python3 -B -c <code>; cwd exactly candidate-work; no shell; adapter via runpy",
            "independent_timeouts": {"per_child_timeout_sec": 1200,
                                     "term_grace_sec": 5, "child_umask": "0o002"},
            "low_priority_nice": 10,
            "inherited_rlimit_as_bytes": 4 * 1024 ** 3,
            "no_concurrent_heavy_work": True, "owned_child_process_group": True,
            "pure_stdlib_runner_supervision": "confirmed weekly-02 pinned pure helpers only; old runner not loaded/called",
            "no_retry": True, "no_cleanup": True, "preserve_partial_outputs": True,
            "exclusive_raw_files_per_step": True, "current_code_no_patches": True,
            "existing_authority_only": True, "no_state_advance": True,
            "no_direct_state_write": True,
            "no_real_action_during_preparation": True,
            "data_real_checks_chained_from_exact_previous_post": True,
        },
        "run_paths": {"run_dir_parent": str(RUN_DIR_PARENT),
                      "run_dir_prefix": "run-", "expected_run_dir_name": RUN_DIR_NAME,
                      "scratch_path": SCRATCH_PATH, "fresh_only": True},
        "marker_and_raw": {
            "exclusive_markers": [s["raw_files"]["marker"] for s in steps],
            "raw_files": [s["raw_files"] for s in steps],
            "refusals": "notes/rephase-1-reader-validation-20261226/post-build-v2/refusals/refusal-<stage>-<stamp>.json",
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
        "boundary": ("Prepared only; no project execution/action, no State advance, no real review/Gate/stage "
                     "report, no project import, marker, child, network, Git command or cleanup. Pending independent confirmation and root dispatch."),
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
            "new_files": 8, "state_advance": False}


def data_preflight():
    if DATA_PATH.exists():
        raise RuntimeError("data-preflight-post-build-v2.json already exists")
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
    expected_keys = [
        "SP_SEMANTIC_REVIEW", "SP_VISUAL_REVIEW", "SP_READER_SURFACE_GATE", "SP_STAGE_VALIDATION",
        "W34_SEMANTIC_REVIEW", "W34_VISUAL_REVIEW", "W34_READER_SURFACE_GATE", "W34_STAGE_VALIDATION",
    ]
    if [s.get("key") for s in steps] != expected_keys:
        raise RuntimeError("plan step order mismatch")
    if plan.get("expected_outputs") != _expected_outputs(steps):
        raise RuntimeError("plan expected outputs mismatch")
    if plan.get("preserved_pins") != PRESERVED_PINS:
        raise RuntimeError("plan preserved pins mismatch")
    if plan.get("route_facts") != evidence["route_facts"] \
            or plan.get("post_inputs") != evidence["post_inputs"] \
            or plan.get("pre_tex_reviews") != evidence["pre_tex_reviews"] \
            or plan.get("marker_checks") != evidence["marker_checks"] \
            or plan.get("pre_tex_time_handling") != evidence["pre_tex_time_handling"] \
            or plan.get("stage_validation_time_binding") != evidence["stage_validation_time_binding"] \
            or plan.get("source_api_and_cli") != evidence["source_api_and_cli"] \
            or plan.get("adapter", {}) != evidence["adapter_config"]:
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
        summaries.append({"key": s["key"], "action": s["action"], "route": s["route"],
                          "code_sha256": cmd["code_sha256"],
                          "expected_delta": s["expected_count_delta"],
                          "expected_output": s["expected_new_files"][0]["rel"],
                          "stdout_spec": s["stdout_spec"]})
    if plan.get("confirmation", {}).get("status") != "PENDING" \
            or plan.get("confirmation", {}).get("required_before_execute") is not True:
        raise RuntimeError("plan confirmation status mismatch")
    for name in (RUN_DIR_PARENT / RUN_DIR_NAME, INITIAL / "refusals",
                 INITIAL / "independent-confirmation.json"):
        if os.path.lexists(name):
            raise RuntimeError(f"unexpected existing post-build artifact {name}")
    if os.path.lexists(SCRATCH_PATH):
        raise RuntimeError("post-build scratch already exists")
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
        raise RuntimeError("copy changed during post-build DATA preflight")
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
        "network": False, "real_action_executed": False, "state_advanced": False,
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
        "boundary": ("Preparation/DATA preflight only; no real review/Gate/stage CLI action, State advance, "
                     "marker, child, project import or confirmation. Pending independent confirmation/root dispatch."),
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
            "real_action_executed": False, "state_advanced": False}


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
