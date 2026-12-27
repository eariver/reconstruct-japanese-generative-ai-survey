#!/usr/bin/env python3
"""Preparation/plan and DATA preflight for reader-validation initial-build-v2.

No project imports/execution, no Git commands, no network/subagents, no real
builder call. Uses only the confirmed weekly-02 pinned pure helper loader for
inventory/pin verification and the pinned weekly-02 helper module for the
supervisor self-check. Writes only plan.json/data-preflight-initial-build-v2.json.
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
INITIAL = PACKET / "initial-build-v2"
CODE_DIR = INITIAL / "code"
QUALITY_DIR = PACKET / "quality"
COPY = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
ADAPTER = CODE_DIR / "build_adapter.py"
SUPERVISOR = CODE_DIR / "build_supervisor.py"
PLANNER = pathlib.Path(__file__).resolve()
PLAN_PATH = INITIAL / "plan.json"
DATA_PATH = INITIAL / "data-preflight-initial-build-v2.json"
WEEKLY02 = WS / "notes/rephase-1-reader-layout-20261226/weekly-02/code/weekly_supervisor.py"
WEEKLY02_PIN = (18824, "9719fb8b476ae52d1960d2b1b6b06b95deaea7d8b23f82df646a9d9493e458c6")
TRANSFER_PATH = PACKET / "transfer.json"
TRANSFER_PIN = (40856, "377b36de8a0138bc55e51a6730049250fcf3777c93db28151106da073e31d034")
PLAN_SCHEMA = "rephase-1-reader-validation-initial-build-v2"
CONFIRM_SCHEMA = "rephase-1-reader-validation-initial-build-v2-confirmation-v1"
DATA_SCHEMA = "rephase-1-reader-validation-initial-build-v2-data-preflight-v1"
OPERATION = "run-initial-build-v2-01"
SCOPE = "SP_THEN_W34_MANUSCRIPT_RESULTS_BUNDLE_V2"
RUN_DIR_NAME = "run-initial-build-v2-01"
RUN_DIR_PARENT = INITIAL
SCRATCH_PATH = "/tmp/opencode/reader-validation-initial-build-v2-01"
SP_ID = "SP-efficient-llm-2026"
W34_ID = "2026-W34"

BASE_WT = {
    "files": 12382, "dirs": 282, "total_bytes": 352800443,
    "inventory_sha256": "6983b887d6f8046f7f647765def61b568cd766034b00ae7a1974f1e81c2874ef",
    "content_digest": "3c7753568719ca7bd4035a59f065b78f565fa0b147a36cbc2529b7192e776fca",
    "dirs_digest": "e4109828a05d15de55558eb245d198813b6ce34410530c65fa6b2ac219a48a68",
    "nodes_meta_digest": "9956368bebc8d9bcde78489ec94d86cdcc47c6c3e80523e70904693356833a01",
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
HEAD = "acde3d9f874bfe7e38babbbf38279c9b3049dcb8"
SHALLOW = "774dd39a951c9ac3818e83dfffd4c7666efb0a20"
RECORDED_AT = "2026-12-26T12:49:00Z"
AUTHORED_BY = "General Co-Worker reader-validation initial-build"
EXECUTOR = "General Co-Worker reader-validation deterministic measurement"
API_EXPECTED = {
    "build_manuscript_manifest": (
        ["repo_root", "issue_id", "production_profile_path", "architecture_path",
         "architecture_approval_path", "primary_source_path", "supporting_files",
         "architecture_coverage", "reader_requirements", "authored_by",
         "recorded_at", "output_path"],
        ["suppressions", "editorial_source", "renewal_source"]),
    "validate_manuscript_manifest": (
        ["repo_root", "path"], ["issue_id", "suppressions", "renewal_source_proof_ref"]),
    "build_bundle": (
        ["repo_root", "issue_id", "source_path", "pdf_path", "checks", "output_path",
         "pdf_authority"], ["production_profile_path", "renewal_source_proof_ref"]),
    "validate_bundle": (["repo_root", "path"], ["issue_id", "expected_proof_ref"]),
}


def _pin(rel, n, mode, h):
    return {"rel": rel, "bytes": n, "mode": mode, "sha256": h}


PRESERVED_PINS = {
    f"sources/{SP_ID}/production-profile.json": _pin(
        f"sources/{SP_ID}/production-profile.json", 13748, "0o664",
        "aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45"),
    f"sources/{SP_ID}/production-state.json": _pin(
        f"sources/{SP_ID}/production-state.json", 5623, "0o664",
        "6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed"),
    f"sources/{SP_ID}/architecture-v2.json": _pin(
        f"sources/{SP_ID}/architecture-v2.json", 33219, "0o664",
        "4af84ab37d60145407adf393a519077aeb5debaea33f0f8305fda636a858396c"),
    f"sources/{SP_ID}/gates/architecture-approval.json": _pin(
        f"sources/{SP_ID}/gates/architecture-approval.json", 700, "0o664",
        "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54"),
    "surveys/special/efficient-llm-2026/main.tex": _pin(
        "surveys/special/efficient-llm-2026/main.tex", 251038, "0o644",
        "be39d51810c060da3502fa4db4d85ac654ce76f6242177dfb9ca3f86b93680e3"),
    "surveys/special/efficient-llm-2026/references.bib": _pin(
        "surveys/special/efficient-llm-2026/references.bib", 28702, "0o644",
        "cc3917cb5f8532de75270bcad7dfa9928acf6a39fb98a8d39effb3d6b4679080"),
    "surveys/special/efficient-llm-2026/jgaisurvey.sty": _pin(
        "surveys/special/efficient-llm-2026/jgaisurvey.sty", 6620, "0o644",
        "b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11"),
    "surveys/special/efficient-llm-2026/main.pdf": _pin(
        "surveys/special/efficient-llm-2026/main.pdf", 748333, "0o664",
        "347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93"),
    "surveys/special/efficient-llm-2026/main.log": _pin(
        "surveys/special/efficient-llm-2026/main.log", 117542, "0o664",
        "19cc227d211685e065fe10de8bc29b631595cf7934e02d62d465f15ddf0f82cb"),
    "surveys/special/efficient-llm-2026/main.pdf.sha256": _pin(
        "surveys/special/efficient-llm-2026/main.pdf.sha256", 75, "0o644",
        "8381bd76ba4f24c2f93d8561a07b7f98da0d3f92907a010648ba5396b673b241"),
    f"sources/{SP_ID}/publication/v2/validated-source-manifest.json": _pin(
        f"sources/{SP_ID}/publication/v2/validated-source-manifest.json", 83597, "0o644",
        "e3980a5a3a7ea234ab61dbc48da58faa9d8a05e858f460c6062035c800f8ee40"),
    f"sources/{SP_ID}/publication/v2/reader-surface-semantic-review-v2.json": _pin(
        f"sources/{SP_ID}/publication/v2/reader-surface-semantic-review-v2.json", 24467, "0o664",
        "b4e26a0e70e93428a9625c3b47c9006fd6e7936f2ec4c1ae339edd6e289176f1"),
    f"sources/{SP_ID}/publication/v2/reader-surface-input-v2.json": _pin(
        f"sources/{SP_ID}/publication/v2/reader-surface-input-v2.json", 256796, "0o644",
        "28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411"),
    f"sources/{SP_ID}/publication/v2/interactive-semantic-publication-input.json": _pin(
        f"sources/{SP_ID}/publication/v2/interactive-semantic-publication-input.json", 224133, "0o644",
        "647c6e6125269a47e503d9397235188cb529b626274217b7f91a87ad176899aa"),
    f"sources/{W34_ID}/production-profile.json": _pin(
        f"sources/{W34_ID}/production-profile.json", 2371, "0o664",
        "2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1"),
    f"sources/{W34_ID}/production-state.json": _pin(
        f"sources/{W34_ID}/production-state.json", 5467, "0o664",
        "9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab"),
    f"sources/{W34_ID}/architecture-v2.json": _pin(
        f"sources/{W34_ID}/architecture-v2.json", 24447, "0o664",
        "9a76294ef05688c11fa6e114e96c98723e47c418522998ce835385c12a595615"),
    f"sources/{W34_ID}/gates/architecture-approval.json": _pin(
        f"sources/{W34_ID}/gates/architecture-approval.json", 674, "0o664",
        "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065"),
    "surveys/weekly/2026-W34/main.tex": _pin(
        "surveys/weekly/2026-W34/main.tex", 54260, "0o664",
        "72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19"),
    "surveys/weekly/2026-W34/references.bib": _pin(
        "surveys/weekly/2026-W34/references.bib", 12701, "0o664",
        "c5bdc3f950a73001dd55750541810bb380f009e28c7acd23a513c84919dcab46"),
    "surveys/weekly/2026-W34/jgaisurvey.sty": _pin(
        "surveys/weekly/2026-W34/jgaisurvey.sty", 6620, "0o664",
        "b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11"),
    "surveys/weekly/2026-W34/main.pdf": _pin(
        "surveys/weekly/2026-W34/main.pdf", 380581, "0o664",
        "ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b"),
    "surveys/weekly/2026-W34/main.log": _pin(
        "surveys/weekly/2026-W34/main.log", 99109, "0o664",
        "dc274d308e36d4a7dba395d4f361dd36761c1a653e16a8b83ea6e630ea0828e4"),
    "surveys/weekly/2026-W34/main.pdf.sha256": _pin(
        "surveys/weekly/2026-W34/main.pdf.sha256", 75, "0o644",
        "e42277b24f8fb3563eaa508d9155c244081ba44d086f8651019202c9f86fefc9"),
    f"sources/{W34_ID}/publication/v2/validated-source-manifest.json": _pin(
        f"sources/{W34_ID}/publication/v2/validated-source-manifest.json", 171490, "0o664",
        "fe6eec1a0f2faea532c30d54a4870a02b77e97328857c30bc9364fef7d7a5b1c"),
    f"sources/{W34_ID}/publication/v2/reader-surface-semantic-review-v2.json": _pin(
        f"sources/{W34_ID}/publication/v2/reader-surface-semantic-review-v2.json", 20769, "0o664",
        "f2e97dc28c93e819d552f4e37e0e54a1a934bd3df8372ebd437c59565141a195"),
    f"sources/{W34_ID}/publication/v2/reader-surface-input-v2.json": _pin(
        f"sources/{W34_ID}/publication/v2/reader-surface-input-v2.json", 101135, "0o664",
        "f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a"),
    f"sources/{W34_ID}/publication/v2/interactive-semantic-publication-input.json": _pin(
        f"sources/{W34_ID}/publication/v2/interactive-semantic-publication-input.json", 103352, "0o664",
        "e4c8d970c12f4f5684da86967fd17b2af3521c0fc66739601b3c97b5039266e6"),
    f"sources/{W34_ID}/publication/v2/quality/subject-entity-property-binding.json": _pin(
        f"sources/{W34_ID}/publication/v2/quality/subject-entity-property-binding.json", 14700, "0o664",
        "294cd00e09730ebd22a7c2c5b52aee3fae3af102b551ed718384df4dc00586de"),
}
QUALITY_FILES = {
    "measure_quality.py": (126264, "9875e871342064876023aa488d152f36ffee33c6e660cbdc40fdacdc8329467b", None),
    "SP-empty-wrapper-suppression.json": (7787, "a045ac0de54f5d3163d32c60ca05228209b4cc9d79e66753dc65956330a63f54", ("EMPTY_WRAPPER_SUPPRESSION", SP_ID)),
    "SP-identifier-preservation.json": (24689, "4acbf12e155a55a8dc9b8caba50b4ebca5e1b98c98bcde4f71bce738cd47fb4d", ("IDENTIFIER_PRESERVATION", SP_ID)),
    "SP-pdf-preflight.json": (7219, "42cc81554c2ee958d18e9e1f9bb8ec31ec8b8a8f3ecf04bf4c05e95f9716e729", ("PDF_PREFLIGHT", SP_ID)),
    "SP-subject-entity-property-binding.json": (254068, "9c1f2fa388db0e3433ac041db9a872c8dcc91670741d01aa15e4d4db77988b1e", ("SUBJECT_ENTITY_PROPERTY_BINDING", SP_ID)),
    "W34-identifier-preservation.json": (13906, "9cf52b3902ce1a8fc62a07f1532c1af91f98c75c90104ad603a5c4d2b203dcb8", ("IDENTIFIER_PRESERVATION", W34_ID)),
    "W34-pdf-preflight.json": (7085, "ebe852b3ef4ed4924a0e4c5f2aa96da0b58989cbe5429bcd817547d9cbbcaf6e", ("PDF_PREFLIGHT", W34_ID)),
    "W34-subject-entity-property-binding-verification.json": (46125, "bfe301597b65c72128b1d031ffe6d8b4adad1cd8a498e3209ca920052db6d4aa", ("W34_EXISTING_SUBJECT_ENTITY_PROPERTY_BINDING_VERIFICATION", W34_ID)),
}
QUALITY_CHECK_MAP = {
    SP_ID: {
        "EMPTY_WRAPPER_SUPPRESSION": ("SP-empty-wrapper-suppression.json",
            f"sources/{SP_ID}/publication/v2/quality/empty-wrapper-suppression.json"),
        "IDENTIFIER_PRESERVATION": ("SP-identifier-preservation.json",
            f"sources/{SP_ID}/publication/v2/quality/identifier-preservation.json"),
        "PDF_PREFLIGHT": ("SP-pdf-preflight.json",
            f"sources/{SP_ID}/publication/v2/quality/pdf-preflight.json"),
        "SUBJECT_ENTITY_PROPERTY_BINDING": ("SP-subject-entity-property-binding.json",
            f"sources/{SP_ID}/publication/v2/quality/subject-entity-property-binding.json"),
    },
    W34_ID: {
        "IDENTIFIER_PRESERVATION": ("W34-identifier-preservation.json",
            f"sources/{W34_ID}/publication/v2/quality/identifier-preservation.json"),
        "PDF_PREFLIGHT": ("W34-pdf-preflight.json",
            f"sources/{W34_ID}/publication/v2/quality/pdf-preflight.json"),
    },
}
COVERAGE_INFO = {
    SP_ID: {"rel": "notes/rephase-1-reader-validation-20261226/coverage-v3/SP.json",
            "bytes": 18801, "sha256": "7e8492b75941f8e2a232386753a7b3fd240514713a705bcf6f02aa2340be25f7",
            "coverage_rows": 15, "requirement_ids": ["FINAL_SYNTHESIS"]},
    W34_ID: {"rel": "notes/rephase-1-reader-validation-20261226/coverage-v2/W34.json",
             "bytes": 16556, "sha256": "bad7536cec544633f5a1a631efbb447a962d45d7eaac6ef2900617d2612ba2db",
             "coverage_rows": 10, "requirement_ids": ["FINAL_SYNTHESIS", "WEEKLY_COMMUNITY_MOVEMENT"]},
}
ROUTE_INFO = {
    SP_ID: {
        "short": "SP", "research_profile": "THEMATIC", "publication_profile": "LONGFORM_SPECIAL",
        "profile_rel": f"sources/{SP_ID}/production-profile.json",
        "state_rel": f"sources/{SP_ID}/production-state.json",
        "architecture_rel": f"sources/{SP_ID}/architecture-v2.json",
        "approval_rel": f"sources/{SP_ID}/gates/architecture-approval.json",
        "main_rel": "surveys/special/efficient-llm-2026/main.tex",
        "bib_rel": "surveys/special/efficient-llm-2026/references.bib",
        "style_rel": "surveys/special/efficient-llm-2026/jgaisurvey.sty",
        "pdf_rel": "surveys/special/efficient-llm-2026/main.pdf",
        "log_rel": "surveys/special/efficient-llm-2026/main.log",
        "pdf_sha_rel": "surveys/special/efficient-llm-2026/main.pdf.sha256",
        "manuscript_rel": f"sources/{SP_ID}/publication/v2/reader-manuscript-v2.json",
        "bundle_rel": f"sources/{SP_ID}/publication/v2/quality-regression-bundle-v2.json",
        "quality_dir_rel": f"sources/{SP_ID}/publication/v2/quality",
        "existing_subject_rel": None,
    },
    W34_ID: {
        "short": "W34", "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE",
        "profile_rel": f"sources/{W34_ID}/production-profile.json",
        "state_rel": f"sources/{W34_ID}/production-state.json",
        "architecture_rel": f"sources/{W34_ID}/architecture-v2.json",
        "approval_rel": f"sources/{W34_ID}/gates/architecture-approval.json",
        "main_rel": "surveys/weekly/2026-W34/main.tex",
        "bib_rel": "surveys/weekly/2026-W34/references.bib",
        "style_rel": "surveys/weekly/2026-W34/jgaisurvey.sty",
        "pdf_rel": "surveys/weekly/2026-W34/main.pdf",
        "log_rel": "surveys/weekly/2026-W34/main.log",
        "pdf_sha_rel": "surveys/weekly/2026-W34/main.pdf.sha256",
        "manuscript_rel": f"sources/{W34_ID}/publication/v2/reader-manuscript-v2.json",
        "bundle_rel": f"sources/{W34_ID}/publication/v2/quality-regression-bundle-v2.json",
        "quality_dir_rel": f"sources/{W34_ID}/publication/v2/quality",
        "existing_subject_rel": f"sources/{W34_ID}/publication/v2/quality/subject-entity-property-binding.json",
    },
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
        _LOADED["weekly02_info"] = info
    return _LOADED["weekly02"]


def _adapter_module():
    if "adapter" not in _LOADED:
        # Top-level adapter imports are stdlib-only; project APIs are lazy.
        text = ADAPTER.read_text(encoding="utf-8")
        tree = ast.parse(text)
        top_imports = []
        for node in tree.body:
            if isinstance(node, ast.Import):
                top_imports.extend(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                top_imports.append(node.module or "")
        allowed = {"__future__", "argparse", "datetime", "hashlib", "json", "os",
                   "pathlib", "stat", "sys"}
        if set(top_imports) - allowed:
            raise RuntimeError(f"adapter top-level non-stdlib imports: {sorted(set(top_imports) - allowed)}")
        mod = _load_pinned_module(ADAPTER, (ADAPTER.stat().st_size, _s256_file(ADAPTER)),
                                  "reader_validation_build_adapter")
        _LOADED["adapter"] = mod
        _LOADED["adapter_info"] = {"path": str(ADAPTER.relative_to(WS)),
                                   "bytes": ADAPTER.stat().st_size, "sha256": _s256_file(ADAPTER),
                                   "top_level_imports": sorted(top_imports)}
    return _LOADED["adapter"]


def _verify_file(path, pin, label):
    p = pathlib.Path(path)
    if p.is_symlink() or not p.is_file():
        raise RuntimeError(f"{label} missing/symlink: {p}")
    b = p.read_bytes()
    if (len(b), _sha_bytes(b)) != tuple(pin[:2]):
        raise RuntimeError(f"{label} pin mismatch: {p}")
    return b


def _resolve_packet_or_candidate(path_str):
    if path_str.startswith("notes/") or path_str.startswith(".rephase-1-editorial-runtime/"):
        return WS / path_str
    return COPY / path_str


def _verify_quality_inputs():
    file_pins = {}
    for name, (n, sha, meta) in QUALITY_FILES.items():
        p = QUALITY_DIR / name
        _verify_file(p, (n, sha), f"quality packet {name}")
        file_pins[name] = {"path": str(p.relative_to(WS)), "bytes": n, "sha256": sha}
    refs_checked = 0
    seen = {}
    for name, (n, sha, meta) in QUALITY_FILES.items():
        if name == "measure_quality.py":
            continue
        p = QUALITY_DIR / name
        doc = _strict_json(p.read_bytes(), name)
        if doc.get("schema_version") != "2.0-rc1" or doc.get("status") != "PASS":
            raise RuntimeError(f"{name} schema/status mismatch")
        if meta:
            expected_id, expected_issue = meta
            if doc.get("issue_id") != expected_issue:
                raise RuntimeError(f"{name} issue mismatch")
            if name.startswith("W34-subject-entity-property-binding-verification"):
                if doc.get("verification_id") != expected_id:
                    raise RuntimeError(f"{name} verification_id mismatch")
                er = doc.get("existing_result", {})
                sp = PRESERVED_PINS[ROUTE_INFO[W34_ID]["existing_subject_rel"]]
                if er.get("path") != ROUTE_INFO[W34_ID]["existing_subject_rel"] \
                        or er.get("recorded_pin") != {"bytes": sp["bytes"], "sha256": sp["sha256"]}:
                    raise RuntimeError(f"{name} existing_result pin mismatch")
            else:
                if doc.get("check_id") != expected_id:
                    raise RuntimeError(f"{name} check_id mismatch")
                if expected_id == "PDF_PREFLIGHT":
                    want_pages = 65 if expected_issue == SP_ID else 15
                    if doc.get("page_count") != want_pages:
                        raise RuntimeError(f"{name} page_count mismatch")
                if expected_id == "SUBJECT_ENTITY_PROPERTY_BINDING":
                    cnt = doc.get("cited_discovery_count")
                    bindings = doc.get("bindings")
                    if type(cnt) is not int or cnt < 1 or not isinstance(bindings, list) or len(bindings) != cnt:
                        raise RuntimeError(f"{name} subject count/bindings mismatch")
        env = doc.get("measurement_environment")
        if not isinstance(env, dict) or any(env.get(k) != v for k, v in {
            "dont_write_bytecode": True, "git_used": False, "network_used": False,
            "subagents_used": False, "runtime_writes": False, "nice": 10,
            "rlimit_as_soft_bytes": 4294967296, "rlimit_as_hard_bytes": 4294967296,
        }.items()):
            raise RuntimeError(f"{name} measurement_environment mismatch")
        def rec(x):
            nonlocal refs_checked
            if isinstance(x, dict):
                if isinstance(x.get("path"), str) and isinstance(x.get("sha256"), str):
                    refp = _resolve_packet_or_candidate(x["path"])
                    if refp not in seen:
                        if refp.is_symlink() or not refp.is_file():
                            raise RuntimeError(f"{name} input missing: {x['path']}")
                        b = refp.read_bytes()
                        seen[refp] = (len(b), _sha_bytes(b))
                    actual = seen[refp]
                    if actual[1] != x["sha256"] or ("bytes" in x and actual[0] != x["bytes"]):
                        raise RuntimeError(f"{name} input pin mismatch: {x['path']}")
                    refs_checked += 1
                for v in x.values():
                    rec(v)
            elif isinstance(x, list):
                for v in x:
                    rec(v)
        rec(doc)
    A = _adapter_module()
    measured_checks = []
    for route in (SP_ID, W34_ID):
        for cid, (src_name, _) in sorted(QUALITY_CHECK_MAP[route].items()):
            measured_checks.append(A.validate_measured_result_document(
                QUALITY_DIR / src_name, QUALITY_FILES[src_name][:2], cid, route,
                f"packet result {src_name}"))
    wrel = ROUTE_INFO[W34_ID]["existing_subject_rel"]
    wp = PRESERVED_PINS[wrel]
    legacy_summary = A.validate_preserved_weekly_subject_document(
        COPY / wrel, (wp["bytes"], wp["sha256"]),
        QUALITY_DIR / "W34-subject-entity-property-binding-verification.json",
        QUALITY_FILES["W34-subject-entity-property-binding-verification.json"][:2],
        expected_rel=wrel)
    validator_checks = {
        "measured_result_validator": {
            "function": "validate_measured_result_document",
            "format": "new_measured_result_v1",
            "measurement_environment_required": True,
            "count": len(measured_checks),
            "results": measured_checks,
            "all_pass": all(r.get("status") == "PASS" for r in measured_checks),
        },
        "preserved_weekly_subject_validator": {
            "function": "validate_preserved_weekly_subject_document",
            "format": "preserved_weekly_writer_strict_legacy_v1",
            "measurement_environment_required": False,
            "result": legacy_summary,
            "all_pass": legacy_summary.get("bindings_verified_against_independent_measurement") is True,
        },
        "both_formats_exercised": True,
        "distinction": ("six new measured results require measurement_environment; original strict "
                        "Weekly writer subject result is validated by exact legacy schema/hash/45 bindings "
                        "against the independent measurement without requiring measurement_environment or rewrite"),
    }
    return {
        "files": file_pins,
        "statuses": "all 7 quality JSON files PASS with expected check/verification ids and issues",
        "input_refs_verified": refs_checked,
        "measurement_environment": "nice10/RLIMIT_AS4GiB/noGit/noNetwork/noSubagents/noRuntimeWrites (new measurements/verification only)",
        "result_validator_checks": validator_checks,
        "result_ref_map": {
            route: {
                "copied": {
                    cid: {"source_name": src, "source_pin": list(QUALITY_FILES[src][:2]),
                          "target_rel": target}
                    for cid, (src, target) in QUALITY_CHECK_MAP[route].items()
                },
                "existing": ({"SUBJECT_ENTITY_PROPERTY_BINDING": {
                    "path": ROUTE_INFO[route]["existing_subject_rel"],
                    "pin": [wp["bytes"], wp["sha256"]],
                    "format": "preserved_weekly_writer_strict_legacy_v1",
                }} if route == W34_ID else {}),
            } for route in (SP_ID, W34_ID)
        },
        "w34_existing_subject": {
            **legacy_summary,
            "canonical_result_kept_unchanged": True,
        },
    }


def _verify_coverage():
    out = {}
    for issue in (SP_ID, W34_ID):
        info = COVERAGE_INFO[issue]
        p = WS / info["rel"]
        _verify_file(p, (info["bytes"], info["sha256"]), f"coverage {issue}")
        cov = _strict_json(p.read_bytes(), f"coverage {issue}")
        if set(cov) != {"architecture_coverage", "reader_requirements"}:
            raise RuntimeError(f"coverage {issue} top-level keys mismatch")
        ac, rr = cov["architecture_coverage"], cov["reader_requirements"]
        if len(ac) != info["coverage_rows"]:
            raise RuntimeError(f"coverage {issue} row count mismatch")
        if sorted(r["requirement_id"] for r in rr) != sorted(info["requirement_ids"]):
            raise RuntimeError(f"coverage {issue} requirement ids mismatch")
        if any(set(r) != {"package_id", "requirement", "status", "reader_locations", "detail"} for r in ac) \
                or any(set(r) != {"requirement_id", "status", "reader_locations", "detail"} for r in rr):
            raise RuntimeError(f"coverage {issue} row fields mismatch")
        for row in ac + rr:
            if row.get("status") != "FULFILLED":
                raise RuntimeError(f"coverage {issue} non-FULFILLED")
            locs = row.get("reader_locations")
            if (not isinstance(locs, list) or not locs or len(locs) != len(set(locs))
                    or any(not isinstance(x, str) or not x for x in locs)
                    or not isinstance(row.get("detail"), str) or not row["detail"]):
                raise RuntimeError(f"coverage {issue} location/detail invalid")
        arch_rel = ROUTE_INFO[issue]["architecture_rel"]
        arch = _strict_json((COPY / arch_rel).read_bytes(), f"architecture {issue}")
        expected = {(pkg["package_id"], req) for pkg in arch["packages"]
                    for req in pkg["must_cover_requirements"]}
        actual = {(row["package_id"], row["requirement"]) for row in ac}
        if actual != expected:
            raise RuntimeError(f"coverage {issue} pair set differs from architecture")
        out[issue] = {"path": info["rel"], "bytes": info["bytes"], "sha256": info["sha256"],
                      "coverage_rows": len(ac),
                      "architecture_pairs": len(expected),
                      "requirement_ids": [r["requirement_id"] for r in rr],
                      "exact_pairs_match": True, "row_fields_and_status_verified": True}
    return out


def _fn_info(source_text, filename, name):
    tree = ast.parse(source_text, filename=str(filename))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node, tree
    raise RuntimeError(f"function missing {filename}:{name}")


def _verify_api_surface():
    files = {
        "reader": COPY / "scripts/survey_reader_publication_v2.py",
        "quality": COPY / "scripts/survey_quality_v2.py",
        "production": COPY / "scripts/survey_production_v2.py",
    }
    data = {k: v.read_bytes() for k, v in files.items()}
    texts = {k: b.decode("utf-8") for k, b in data.items()}
    result = {}
    for key, names in (("reader", ("build_manuscript_manifest", "validate_manuscript_manifest")),
                       ("quality", ("build_bundle", "validate_bundle"))):
        result[key] = {"path": str(files[key].relative_to(WS)),
                       "bytes": len(data[key]), "sha256": _sha_bytes(data[key]), "functions": {}}
        for name in names:
            node, _ = _fn_info(texts[key], files[key], name)
            args = [a.arg for a in node.args.args]
            kw = [a.arg for a in node.args.kwonlyargs]
            kw_defs = [None if d is None else ast.unparse(d) for d in node.args.kw_defaults]
            exp_args, exp_kw = API_EXPECTED[name]
            if args != exp_args or kw != exp_kw:
                raise RuntimeError(f"API signature mismatch {name}: args={args} kwonly={kw}")
            if name == "build_manuscript_manifest" and (len(node.args.defaults) != 0 or kw_defs != ["None", "None", "None"]):
                raise RuntimeError("build_manuscript_manifest defaults mismatch")
            if name == "build_bundle" and ([ast.unparse(d) for d in node.args.defaults] != ["None"] or kw_defs != [None, "None"]):
                raise RuntimeError("build_bundle defaults mismatch")
            if name == "validate_manuscript_manifest" and (len(node.args.defaults) != 0 or kw_defs != ["None", "None", "None"]):
                raise RuntimeError("validate_manuscript_manifest defaults mismatch")
            if name == "validate_bundle" and (len(node.args.defaults) != 0 or kw_defs != ["None", "None"]):
                raise RuntimeError("validate_bundle defaults mismatch")
            result[key]["functions"][name] = {
                "args": args, "kwonly": kw, "kw_defaults": kw_defs,
                "signature": ast.unparse(node.args),
            }
    prod_text = texts["production"]
    for name, exp_args in (("load_json", ["path"]), ("write_json", ["path", "data"]),
                           ("sha256_object", ["value"])):
        node, _ = _fn_info(prod_text, files["production"], name)
        if [a.arg for a in node.args.args] != exp_args:
            raise RuntimeError(f"core signature mismatch {name}")
    strict_node, _ = _fn_info(prod_text, files["production"], "_strict_object_pairs")
    if "object_pairs_hook=_strict_object_pairs" not in prod_text or not strict_node:
        raise RuntimeError("actual strict JSON loader hook not found")
    result["production"] = {
        "path": str(files["production"].relative_to(WS)),
        "bytes": len(data["production"]), "sha256": _sha_bytes(data["production"]),
        "strict_loader": {"load_json": "uses object_pairs_hook=_strict_object_pairs",
                          "write_json": "writes core.json_bytes(data)",
                          "sha256_object": "canonical sorted compact sha256",
                          "verified": True},
    }
    return result


def _verify_schemas_and_config():
    ms_path = COPY / "schemas/reader-manuscript-v2.schema.json"
    qs_path = COPY / "schemas/quality-regression-bundle-v2.schema.json"
    ms_b, qs_b = ms_path.read_bytes(), qs_path.read_bytes()
    ms, qs = _strict_json(ms_b, "manuscript schema"), _strict_json(qs_b, "quality schema")
    if ms.get("additionalProperties") is not False or qs.get("additionalProperties") is not False:
        raise RuntimeError("schema additionalProperties not false")
    if set(ms.get("required", [])) != {
        "schema_version", "issue_id", "research_profile", "publication_profile", "status",
        "production_profile", "architecture", "architecture_approval", "primary_source",
        "supporting_files", "architecture_coverage", "reader_requirements", "authored_by",
        "recorded_at", "manifest_sha256",
    }:
        raise RuntimeError("manuscript schema required fields mismatch")
    roles = ms["properties"]["supporting_files"]["items"]["properties"]["role"]["enum"]
    if roles != ["BIBLIOGRAPHY", "STYLE", "SUPPORTING_SOURCE"] or not {"BIBLIOGRAPHY", "STYLE"} <= set(roles):
        raise RuntimeError("supporting role enum mismatch")
    cov_req = set(ms["properties"]["architecture_coverage"]["items"]["required"])
    rr_req = set(ms["properties"]["reader_requirements"]["items"]["required"])
    if cov_req != {"package_id", "requirement", "status", "reader_locations", "detail"} \
            or rr_req != {"requirement_id", "status", "reader_locations", "detail"}:
        raise RuntimeError("coverage/requirement schema fields mismatch")
    if set(qs.get("required", [])) != {
        "schema_version", "issue_id", "production_profile", "research_profile",
        "publication_profile", "source", "pdf", "checks", "status", "bundle_sha256",
    }:
        raise RuntimeError("quality schema required fields mismatch")
    chk_req = set(qs["properties"]["checks"]["items"]["required"])
    if chk_req != {"check_id", "kind", "status", "executor", "evidence",
                   "recorded_at", "result"}:
        raise RuntimeError("quality check required fields mismatch")
    cfg_path = COPY / "config/survey-production-v2.json"
    cfg_b = cfg_path.read_bytes()
    cfg = _strict_json(cfg_b, "production config")
    q = cfg["quality_review"]
    det = {}
    for issue, ri in ROUTE_INFO.items():
        rows = []
        rows.extend(q.get("core", []))
        rows.extend(q.get("research_profiles", {}).get(ri["research_profile"], []))
        rows.extend(q.get("publication_profiles", {}).get(ri["publication_profile"], []))
        det[issue] = sorted(r["check_id"] for r in rows if r.get("kind") == "DETERMINISTIC")
    expected_det = {
        SP_ID: ["EMPTY_WRAPPER_SUPPRESSION", "IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT",
                "SUBJECT_ENTITY_PROPERTY_BINDING"],
        W34_ID: ["IDENTIFIER_PRESERVATION", "PDF_PREFLIGHT", "SUBJECT_ENTITY_PROPERTY_BINDING"],
    }
    if det != expected_det:
        raise RuntimeError(f"deterministic check sets differ: {det}")
    return {
        "manuscript_schema": {"path": str(ms_path.relative_to(WS)), "bytes": len(ms_b),
                              "sha256": _sha_bytes(ms_b),
                              "required_fields": sorted(ms.get("required", [])),
                              "supporting_roles": roles,
                              "coverage_required": sorted(cov_req),
                              "reader_requirements_required": sorted(rr_req)},
        "quality_schema": {"path": str(qs_path.relative_to(WS)), "bytes": len(qs_b),
                           "sha256": _sha_bytes(qs_b),
                           "required_fields": sorted(qs.get("required", [])),
                           "check_required": sorted(chk_req)},
        "config": {"path": str(cfg_path.relative_to(WS)), "bytes": len(cfg_b),
                   "sha256": _sha_bytes(cfg_b),
                   "deterministic_check_ids": det,
                   "roles_used": ["BIBLIOGRAPHY", "STYLE"]},
    }


def _verify_baseline():
    H = _weekly02()
    wt = H.walk_tree(COPY, True)
    git = H.walk_tree(COPY / ".git", False)
    index_path = COPY / ".git/index"
    idx_b = index_path.read_bytes()
    idx_st = os.lstat(index_path)
    checks = {
        "worktree_transfer_post": all([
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
        "no_pycache": not any("__pycache__" in p.split("/") or p.endswith(".pyc") for p in wt["files"]),
        "no_commondir_alternates": not os.path.lexists(COPY / ".git/commondir")
        and not os.path.lexists(COPY / ".git/objects/info/alternates")
        and not os.path.lexists(COPY / ".git/worktrees"),
        "head_shallow": (COPY / ".git/HEAD").read_text() == HEAD + "\n"
        and (COPY / ".git/shallow").read_text().strip() == SHALLOW,
        "no_index_lock": not os.path.lexists(COPY / ".git/index.lock"),
    }
    if not all(checks.values()):
        raise RuntimeError(f"baseline checks failed: {[k for k, v in checks.items() if not v]}")
    tb = _verify_file(TRANSFER_PATH, TRANSFER_PIN, "transfer.json")
    t = _strict_json(tb, "transfer.json")
    if t.get("status") != "COMPLETE" or t.get("verdict") != "TRANSFER_PASS":
        raise RuntimeError("transfer status/verdict mismatch")
    pv = t.get("post_verification", {})
    if pv.get("worktree") != {
        "count": BASE_WT["files"], "dir_count": BASE_WT["dirs"],
        "total_bytes": BASE_WT["total_bytes"], "inventory_sha256": BASE_WT["inventory_sha256"],
        "content_digest": BASE_WT["content_digest"], "dirs_digest": BASE_WT["dirs_digest"],
        "nodes_meta_digest": BASE_WT["nodes_meta_digest"],
    }:
        raise RuntimeError("transfer worktree identities differ")
    if pv.get("git") != {
        "count": BASE_GIT["files"], "dir_count": BASE_GIT["dirs"],
        "total_bytes": BASE_GIT["total_bytes"], "inventory_sha256": BASE_GIT["inventory_sha256"],
        "content_digest": BASE_GIT["content_digest"], "dirs_digest": BASE_GIT["dirs_digest"],
        "nodes_meta_digest": BASE_GIT["nodes_meta_digest"],
    }:
        raise RuntimeError("transfer git identities differ")
    pins = H.verify_pin_list(COPY, PRESERVED_PINS)
    return wt, git, {"checks": checks, "preserved_pins_verified": len(pins),
                     "transfer": {"path": str(TRANSFER_PATH.relative_to(WS)),
                                  "bytes": TRANSFER_PIN[0], "sha256": TRANSFER_PIN[1],
                                  "status": t["status"], "verdict": t["verdict"],
                                  "post_identities_match": True}}


def _verify_adapter():
    A = _adapter_module()
    if A.REPO_ROOT.resolve() != COPY.resolve():
        raise RuntimeError("adapter REPO_ROOT mismatch")
    if (A.RECORDED_AT, A.AUTHORED_BY, A.EXECUTOR) != (RECORDED_AT, AUTHORED_BY, EXECUTOR):
        raise RuntimeError("adapter metadata constants mismatch")
    for route, rinfo in ROUTE_INFO.items():
        cfg = A.ROUTES.get(route)
        if not isinstance(cfg, dict):
            raise RuntimeError(f"adapter route missing {route}")
        for k in ("short", "research_profile", "publication_profile", "profile_rel",
                  "state_rel", "architecture_rel", "approval_rel", "main_rel", "bib_rel",
                  "style_rel", "pdf_rel", "log_rel", "pdf_sha_rel", "manuscript_rel",
                  "bundle_rel", "quality_dir_rel"):
            if cfg.get(k) != rinfo[k]:
                raise RuntimeError(f"adapter route mismatch {route}.{k}")
        for field, pin_key in (("profile_rel", None), ("state_rel", None), ("architecture_rel", None),
                               ("approval_rel", None), ("main_rel", None), ("bib_rel", None),
                               ("style_rel", None), ("pdf_rel", None), ("log_rel", None),
                               ("pdf_sha_rel", None)):
            rel = rinfo[field]
            p = PRESERVED_PINS[rel]
            if cfg.get(field.replace("_rel", "_pin")) != (p["bytes"], p["sha256"]):
                raise RuntimeError(f"adapter route pin mismatch {route}.{field}")
        cov = COVERAGE_INFO[route]
        if cfg.get("coverage_rel") != cov["rel"] or cfg.get("coverage_pin") != (cov["bytes"], cov["sha256"]):
            raise RuntimeError(f"adapter coverage pin mismatch {route}")
        if cfg.get("expected_coverage_rows") != cov["coverage_rows"] \
                or cfg.get("expected_requirement_ids") != cov["requirement_ids"]:
            raise RuntimeError(f"adapter coverage counts mismatch {route}")
        inputs = {r["check_id"]: r for r in cfg.get("result_inputs", [])}
        if set(inputs) != set(QUALITY_CHECK_MAP[route]):
            raise RuntimeError(f"adapter result input IDs mismatch {route}")
        for cid, (src_name, target_rel) in QUALITY_CHECK_MAP[route].items():
            row = inputs[cid]
            if row.get("source_name") != src_name or row.get("target_rel") != target_rel \
                    or row.get("source_pin") != QUALITY_FILES[src_name][:2]:
                raise RuntimeError(f"adapter result input mismatch {route}.{cid}")
        if route == W34_ID:
            if cfg.get("existing_subject_rel") != ROUTE_INFO[W34_ID]["existing_subject_rel"] \
                    or cfg.get("existing_subject_pin") != (14700, PRESERVED_PINS[ROUTE_INFO[W34_ID]["existing_subject_rel"]]["sha256"]) \
                    or cfg.get("verification_name") != "W34-subject-entity-property-binding-verification.json" \
                    or cfg.get("verification_pin") != (46125, QUALITY_FILES["W34-subject-entity-property-binding-verification.json"][1]):
                raise RuntimeError("adapter W34 existing subject config mismatch")
    if set(A.ACTIONS) != {"install-results", "build-manuscript", "build-bundle"}:
        raise RuntimeError("adapter action set mismatch")
    return {"path": str(ADAPTER.relative_to(WS)), "bytes": ADAPTER.stat().st_size,
            "sha256": _s256_file(ADAPTER), "routes": sorted(A.ROUTES),
            "actions": sorted(A.ACTIONS), "metadata": {"recorded_at": RECORDED_AT,
                                                       "authored_by": AUTHORED_BY,
                                                       "executor": EXECUTOR},
            "result_targets": {
                route: {cid: target for cid, (_, target) in QUALITY_CHECK_MAP[route].items()}
                for route in (SP_ID, W34_ID)},
            "existing_w34_subject_path": ROUTE_INFO[W34_ID]["existing_subject_rel"],
            "top_level_imports_stdlib_only": True}


def _allowed_dirs(route, step_action):
    if route == SP_ID:
        return [f"sources/{SP_ID}/publication/v2"]
    return [f"sources/{W34_ID}/publication/v2/quality"] if step_action == "install-results" \
        else [f"sources/{W34_ID}/publication/v2"]


def _route_required_present(route):
    ri = ROUTE_INFO[route]
    return [ri["profile_rel"], ri["state_rel"], ri["architecture_rel"], ri["approval_rel"],
            ri["main_rel"], ri["bib_rel"], ri["style_rel"], ri["pdf_rel"], ri["log_rel"],
            ri["pdf_sha_rel"],
            f"sources/{route}/publication/v2/validated-source-manifest.json",
            f"sources/{route}/publication/v2/reader-surface-semantic-review-v2.json",
            f"sources/{route}/publication/v2/reader-surface-input-v2.json",
            f"sources/{route}/publication/v2/interactive-semantic-publication-input.json"]


def _raw_files(prefix):
    return {"data": f"{prefix}-DATA.json", "marker": f"raw-marker-{prefix}.json",
            "real": f"{prefix}-REAL.json", "stdout": f"{prefix}.stdout.log",
            "stderr": f"{prefix}.stderr.log", "supervision": f"{prefix}-supervision.json",
            "post": f"{prefix}-post.json", "failure": f"{prefix}-failure.json"}


def _step_code(action, route):
    code = (
        "import runpy, sys\n"
        f"sys.argv = ['reader_validation_build_adapter', {action!r}, '--route', {route!r}]\n"
        f"runpy.run_path({str(ADAPTER)!r}, run_name='__main__')\n"
    )
    compile(code, "<planned-adapter-step>", "exec")
    return code


def _make_steps():
    steps = []
    defs = [
        ("SP_RESULTS_INSTALL", "install-results", SP_ID, "SP-results-install"),
        ("SP_MANUSCRIPT", "build-manuscript", SP_ID, "SP-manuscript"),
        ("SP_QUALITY_BUNDLE", "build-bundle", SP_ID, "SP-quality-bundle"),
        ("W34_RESULTS_INSTALL", "install-results", W34_ID, "W34-results-install"),
        ("W34_MANUSCRIPT", "build-manuscript", W34_ID, "W34-manuscript"),
        ("W34_QUALITY_BUNDLE", "build-bundle", W34_ID, "W34-quality-bundle"),
    ]
    for key, action, route, prefix in defs:
        ri = ROUTE_INFO[route]
        code = _step_code(action, route)
        new_files, new_dirs = [], []
        allowed = _allowed_dirs(route, action)
        present = _route_required_present(route)
        if route == W34_ID:
            present.append(ri["existing_subject_rel"])
        absent = []
        stdout = None
        output_json_check = None
        expected_check_ids = None
        if action == "install-results":
            for cid in sorted(QUALITY_CHECK_MAP[route]):
                src_name, target_rel = QUALITY_CHECK_MAP[route][cid]
                pin = QUALITY_FILES[src_name][:2]
                new_files.append({"rel": target_rel, "mode": "0o664", "nlink": 1,
                                  "bytes": pin[0], "sha256": pin[1],
                                  "nonempty": True, "json_object": True})
                absent.append(target_rel)
            if route == SP_ID:
                new_dirs.append({"rel": ri["quality_dir_rel"], "mode": "0o775"})
                absent.append(ri["quality_dir_rel"])
            expected_check_ids = sorted(QUALITY_CHECK_MAP[route])
            output_paths = {cid: QUALITY_CHECK_MAP[route][cid][1] for cid in expected_check_ids}
            stdout = {
                "keys": ["status", "route", "issue_id", "check_ids", "outputs"],
                "fixed": {"status": f"{ri['short']}_RESULTS_INSTALLED",
                          "route": ri["short"], "issue_id": route},
                "types": {"check_ids": "list[str]", "outputs": "outputs_map"},
                "list_rules": {"check_ids": {"min_items": len(expected_check_ids),
                                             "max_items": len(expected_check_ids),
                                             "unique": True, "all_nonempty_str": True}},
                "output_paths": output_paths,
            }
            delta = {"files": len(new_files), "dirs": len(new_dirs)}
        elif action == "build-manuscript":
            out_rel = ri["manuscript_rel"]
            new_files.append({"rel": out_rel, "mode": "0o664", "nlink": 1,
                              "bytes": None, "sha256": None, "nonempty": True, "json_object": True})
            absent.append(out_rel)
            stdout = {
                "keys": ["status", "route", "issue_id", "manifest_sha256",
                         "coverage_rows", "requirements_rows", "outputs"],
                "fixed": {"status": f"{ri['short']}_MANUSCRIPT_BUILT",
                          "route": ri["short"], "issue_id": route,
                          "coverage_rows": COVERAGE_INFO[route]["coverage_rows"],
                          "requirements_rows": len(COVERAGE_INFO[route]["requirement_ids"])},
                "types": {"manifest_sha256": "hex64", "coverage_rows": "int",
                          "requirements_rows": "int", "outputs": "outputs_map"},
                "output_paths": {"manuscript": out_rel},
            }
            output_json_check = {
                "rel": out_rel, "self_digest_key": "manifest_sha256",
                "fixed_fields": {"schema_version": "2.0-rc1",
                                 "status": "READER_FACING_AUTHORED",
                                 "issue_id": route,
                                 "research_profile": ri["research_profile"],
                                 "publication_profile": ri["publication_profile"]},
                "verify_manuscript_refs": True,
            }
            delta = {"files": 1, "dirs": 0}
        else:
            out_rel = ri["bundle_rel"]
            new_files.append({"rel": out_rel, "mode": "0o664", "nlink": 1,
                              "bytes": None, "sha256": None, "nonempty": True, "json_object": True})
            absent.append(out_rel)
            for cid in sorted(QUALITY_CHECK_MAP[route]):
                present.append(QUALITY_CHECK_MAP[route][cid][1])
            expected_check_ids = sorted(list(QUALITY_CHECK_MAP[route].keys()) +
                                        (["SUBJECT_ENTITY_PROPERTY_BINDING"] if route == W34_ID else []))
            stdout = {
                "keys": ["status", "route", "issue_id", "bundle_sha256",
                         "check_ids", "outputs"],
                "fixed": {"status": f"{ri['short']}_QUALITY_BUNDLE_BUILT",
                          "route": ri["short"], "issue_id": route},
                "types": {"bundle_sha256": "hex64", "check_ids": "list[str]",
                          "outputs": "outputs_map"},
                "list_rules": {"check_ids": {"min_items": len(expected_check_ids),
                                             "max_items": len(expected_check_ids),
                                             "unique": True, "all_nonempty_str": True}},
                "output_paths": {"bundle": out_rel},
            }
            output_json_check = {
                "rel": out_rel, "self_digest_key": "bundle_sha256",
                "fixed_fields": {"schema_version": "2.0-rc1", "status": "PASS",
                                 "issue_id": route},
                "verify_bundle_checks": True,
                "expected_check_ids": expected_check_ids,
            }
            delta = {"files": 1, "dirs": 0}
        steps.append({
            "key": key, "kind": "build_action", "action": action, "route": route,
            "issue_id": route, "raw_files": _raw_files(prefix),
            "command": {
                "argv": ["python3", "-B", "-c", code], "code": code,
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
                "timeout_sec": 1200, "term_grace_sec": 5, "child_umask": "0o002",
            },
            "stdout_spec": stdout,
            "readback_binding": None,
            "expected_new_files": new_files, "expected_new_dirs": new_dirs,
            "allowed_existing_dir_metadata_change": allowed,
            "required_absent_paths": absent,
            "required_present_paths": present,
            "expected_count_delta": delta,
            "expected_effect": (
                "Exclusive deterministic measured-result copies for SP; new quality dir; "
                "then SP manuscript and quality bundle via actual APIs."
                if route == SP_ID else
                "Exclusive deterministic measured-result copies for W34 reusing existing "
                "subject file untouched; then W34 manuscript and quality bundle via actual APIs."
            ) if action == "install-results" else (
                "Build canonical reader-manuscript-v2.json via build_manuscript_manifest + "
                "validate_manuscript_manifest readback; exclusive no overwrite."
                if action == "build-manuscript" else
                "Build canonical quality-regression-bundle-v2.json via build_bundle + "
                "validate_bundle readback; exact result refs incl W34 existing subject; no overwrite."
            ),
            "expected_check_ids": expected_check_ids,
            "output_json_check": output_json_check,
        })
    return steps


def _expected_outputs(steps):
    files, dirs = [], []
    for s in steps:
        for r in s["expected_new_files"]:
            files.append({"rel": r["rel"], "step": s["key"], "mode": r["mode"],
                          "bytes": r.get("bytes"), "sha256": r.get("sha256")})
        for r in s["expected_new_dirs"]:
            dirs.append({"rel": r["rel"], "step": s["key"], "mode": r["mode"]})
    return {"new_files": files, "new_dirs": dirs,
            "total_new_files": len(files), "total_new_dirs": len(dirs),
            "measured_result_copies": 6,
            "existing_w34_subject_preserved": ROUTE_INFO[W34_ID]["existing_subject_rel"]}


def _verify_all():
    wt, git, base = _verify_baseline()
    quality = _verify_quality_inputs()
    coverage = _verify_coverage()
    api = _verify_api_surface()
    schema = _verify_schemas_and_config()
    adapter = _verify_adapter()
    # Target slots absent / known existing only.
    absent_targets = []
    for route in (SP_ID, W34_ID):
        ri = ROUTE_INFO[route]
        absent_targets.extend([ri["manuscript_rel"], ri["bundle_rel"]])
        absent_targets.extend(target for _, target in QUALITY_CHECK_MAP[route].values())
        if route == SP_ID:
            absent_targets.append(ri["quality_dir_rel"])
    present = [p for p in absent_targets if os.path.lexists(COPY / p)]
    if present:
        raise RuntimeError(f"expected absent target(s) present: {present}")
    w34q = COPY / ROUTE_INFO[W34_ID]["quality_dir_rel"]
    if w34q.is_symlink() or not w34q.is_dir() or sorted(os.listdir(w34q)) != [
            "subject-entity-property-binding.json"]:
        raise RuntimeError("W34 existing quality dir differs from known subject-only baseline")
    if not (COPY / ROUTE_INFO[SP_ID]["quality_dir_rel"]).parent.is_dir():
        raise RuntimeError("SP publication/v2 parent missing")
    return {
        "baseline_checks": base["checks"],
        "preserved_pins_verified": base["preserved_pins_verified"],
        "transfer": base["transfer"],
        "quality": quality,
        "coverage": coverage,
        "api_surface": api,
        "schema_and_config": schema,
        "adapter": adapter,
        "target_absence": {"absent_verified": sorted(absent_targets),
                           "w34_existing_subject_present": ROUTE_INFO[W34_ID]["existing_subject_rel"],
                           "w34_quality_dir_children": ["subject-entity-property-binding.json"]},
    }


def _plan_base(evidence):
    sup_info = {"path": str(SUPERVISOR.relative_to(WS)),
                "bytes": SUPERVISOR.stat().st_size,
                "sha256": _s256_file(SUPERVISOR),
                "weekly_02_supervisor_source": {
                    "path": str(WEEKLY02.relative_to(WS)),
                    "bytes": WEEKLY02_PIN[0], "sha256": WEEKLY02_PIN[1]},
                "helpers_source": "confirmed weekly-02 load_reviewed_pure_helpers (v5 helpers only; old runner not loaded)",
                "old_runner_functions_absent": True}
    return {
        "controller": {"path": str(PLANNER.relative_to(WS)),
                       "bytes": PLANNER.stat().st_size, "sha256": _s256_file(PLANNER)},
        "supervisor": sup_info,
        "adapter": evidence["adapter"],
    }


def _verify_supervisor_selfcheck():
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    sc = pathlib.Path(f"/tmp/opencode/reader-validation-initial-build-v2-preflight-{stamp}")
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
        "spec=importlib.util.spec_from_file_location('initial_build_supervisor_selfcheck',sys.argv[1])\n"
        "mod=importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(mod)\n"
        "print(json.dumps(mod.verify_own_config(),sort_keys=True))\n"
    )
    cmd = ["python3", "-B", "-c", code, str(SUPERVISOR)]
    proc = subprocess.run(cmd, cwd=str(sc), env=env, capture_output=True, text=True,
                          timeout=60, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"supervisor self-check failed rc={proc.returncode} {proc.stderr[:500]!r}")
    res = json.loads(proc.stdout.strip())
    if not res.get("v5_blocks_verified") or not res.get("old_runner_functions_absent"):
        raise RuntimeError(f"supervisor self-check invalid: {res}")
    if any(os.listdir(sc / d) for d in ("iso-home", "iso-tmp", "iso-xdg")):
        raise RuntimeError("self-check isolated dirs not empty")
    if any(p.name == "__pycache__" or p.suffix == ".pyc" for p in CODE_DIR.rglob("*")):
        raise RuntimeError("self-check wrote bytecode in initial-build-v2 code")
    return {"method": "isolated python3 -B importlib load of build_supervisor.py + verify_own_config; loads only pinned weekly-02 pure helpers; no project import/writer/marker/child",
            "command": cmd, "cwd": str(sc), "returncode": proc.returncode,
            "stdout_bytes": len(proc.stdout.encode()),
            "stdout_sha256": _sha_bytes(proc.stdout.encode()),
            "stderr_bytes": len(proc.stderr.encode()),
            "result": res, "passed": True}


def build_plan():
    if PLAN_PATH.exists() or DATA_PATH.exists():
        raise RuntimeError("plan/data preflight already exists")
    if os.path.lexists(RUN_DIR_PARENT / RUN_DIR_NAME) or os.path.lexists(SCRATCH_PATH) \
            or os.path.lexists(INITIAL / "refusals") \
            or os.path.lexists(INITIAL / "independent-confirmation.json"):
        raise RuntimeError("fresh initial-build-v2 run/confirmation slots not absent")
    evidence = _verify_all()
    steps = _make_steps()
    meta = _plan_base(evidence)
    plan = {
        "schema": PLAN_SCHEMA,
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH",
        "operation": OPERATION, "scope": SCOPE,
        "paths": {
            "candidate_work": str(COPY), "initial_build": str(INITIAL),
            "packet": str(PACKET), "plan": str(PLAN_PATH.relative_to(WS)),
            "adapter": str(ADAPTER), "supervisor": str(SUPERVISOR),
            "quality_packet": str(QUALITY_DIR), "transfer": str(TRANSFER_PATH),
        },
        **meta,
        "baseline_worktree": BASE_WT, "baseline_git": BASE_GIT,
        "tool_epoch": {"head": HEAD, "shallow": SHALLOW},
        "transfer_identity": evidence["transfer"],
        "build_metadata": {"recorded_at": RECORDED_AT, "authored_by": AUTHORED_BY,
                           "executor": EXECUTOR},
        "preserved_pins": PRESERVED_PINS,
        "coverage_inputs": evidence["coverage"],
        "quality_inputs": evidence["quality"],
        "result_validator_checks": evidence["quality"]["result_validator_checks"],
        "api_surface": evidence["api_surface"],
        "schema_and_config": evidence["schema_and_config"],
        "adapter_verification": evidence["adapter"],
        "target_absence": evidence["target_absence"],
        "steps": steps,
        "step_order": [s["key"] for s in steps],
        "expected_outputs": _expected_outputs(steps),
        "execution_contract": {
            "order": [s["key"] for s in steps],
            "per_step_sequence": ["DATA check against exact previous verified post",
                                  "exclusive marker",
                                  "REAL preflight against same exact previous post",
                                  "child python3 -B -c cwd exact candidate",
                                  "post delta/DB/stdout/review-bind check",
                                  "record exact next post"],
            "child_form": "python3 -B -c <code>; cwd exactly candidate-work; no shell; adapter run via runpy",
            "independent_timeouts": {"per_child_timeout_sec": 1200,
                                     "term_grace_sec": 5, "child_umask": "0o002"},
            "low_priority_nice": 10,
            "inherited_rlimit_as_bytes": 4 * 1024 ** 3,
            "no_concurrent_heavy_work": True,
            "owned_child_process_group": True,
            "pure_stdlib_runner_supervision": "confirmed weekly-02 pinned pure helpers only; old runner not loaded/called",
            "no_retry": True, "no_cleanup": True, "preserve_partial_outputs": True,
            "exclusive_raw_files_per_step": True, "current_code_no_patches": True,
            "existing_authority_only": True, "no_state_or_gate_action": True,
            "no_real_builder_during_preparation": True,
            "data_real_checks_chained_from_exact_previous_post": True,
        },
        "run_paths": {"run_dir_parent": str(RUN_DIR_PARENT),
                      "run_dir_prefix": "run-", "expected_run_dir_name": RUN_DIR_NAME,
                      "scratch_path": SCRATCH_PATH, "fresh_only": True},
        "marker_and_raw": {
            "exclusive_markers": [s["raw_files"]["marker"] for s in steps],
            "raw_files": [s["raw_files"] for s in steps],
            "refusals": "notes/rephase-1-reader-validation-20261226/initial-build-v2/refusals/refusal-<stage>-<stamp>.json",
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
        "boundary": ("Prepared only; no real builder/adapter action, marker, child, project import, "
                     "State/Gate/review action or cleanup. Pending independent confirmation and root dispatch."),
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
            "operation": OPERATION, "scope": SCOPE,
            "step_order": plan["step_order"],
            "measured_result_copies": 6, "quality_bundles": 2}


def data_preflight():
    if DATA_PATH.exists():
        raise RuntimeError("data-preflight-initial-build-v2.json already exists")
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
    expected_keys = ["SP_RESULTS_INSTALL", "SP_MANUSCRIPT", "SP_QUALITY_BUNDLE",
                     "W34_RESULTS_INSTALL", "W34_MANUSCRIPT", "W34_QUALITY_BUNDLE"]
    if [s.get("key") for s in steps] != expected_keys:
        raise RuntimeError("plan step order mismatch")
    if plan.get("expected_outputs") != _expected_outputs(steps):
        raise RuntimeError("plan expected outputs mismatch")
    if plan.get("preserved_pins") != PRESERVED_PINS:
        raise RuntimeError("plan preserved pins mismatch")
    if plan.get("quality_inputs") != evidence["quality"] \
            or plan.get("result_validator_checks") != evidence["quality"]["result_validator_checks"] \
            or plan.get("coverage_inputs") != evidence["coverage"] \
            or plan.get("api_surface") != evidence["api_surface"] \
            or plan.get("schema_and_config") != evidence["schema_and_config"] \
            or plan.get("adapter_verification") != evidence["adapter"]:
        raise RuntimeError("plan verification facts differ from current DATA verification")
    summaries = []
    produced_so_far = set()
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
            if p in produced_so_far:
                continue
            if not (COPY / p).is_file() or (COPY / p).is_symlink():
                raise RuntimeError(f"required-present missing {p}")
        produced_so_far.update(r["rel"] for r in s["expected_new_files"])
        summaries.append({"key": s["key"], "action": s["action"], "route": s["route"],
                          "code_sha256": cmd["code_sha256"],
                          "expected_delta": s["expected_count_delta"],
                          "expected_new_files": [r["rel"] for r in s["expected_new_files"]],
                          "expected_new_dirs": [r["rel"] for r in s["expected_new_dirs"]],
                          "stdout_spec": s["stdout_spec"]})
    if plan.get("confirmation", {}).get("status") != "PENDING" \
            or plan.get("confirmation", {}).get("required_before_execute") is not True:
        raise RuntimeError("plan confirmation status mismatch")
    for name in (RUN_DIR_PARENT / RUN_DIR_NAME, INITIAL / "refusals",
                 INITIAL / "independent-confirmation.json"):
        if os.path.lexists(name):
            raise RuntimeError(f"unexpected existing initial-build-v2 artifact {name}")
    if os.path.lexists(SCRATCH_PATH):
        raise RuntimeError("initial-build-v2 scratch already exists")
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
        raise RuntimeError("copy changed during initial-build-v2 DATA preflight")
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
        "result_validator_checks": evidence["quality"]["result_validator_checks"],
        "executor_self_check": esc,
        "step_summaries": summaries,
        "markers_created": [], "children_launched": [], "project_imports": [],
        "network": False, "real_builder_executed": False,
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
        "boundary": ("Preparation/DATA preflight only; no real builder/adapter action, marker, child, "
                     "project import, State/Gate action, or confirmation. Pending independent confirmation/root dispatch."),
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
            "real_builder_executed": False}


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
