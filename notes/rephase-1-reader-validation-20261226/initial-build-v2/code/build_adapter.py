#!/usr/bin/env python3
"""Bounded external adapter for reader-validation initial-build steps.

Preparation-safe: top-level imports are stdlib only; project APIs are imported
lazily inside the manuscript/bundle actions. Current actions cover SP/W34
deterministic result installation, manuscript build and quality bundle build.
Actions are dispatched by name so a later reviewed plan can reuse the same
step/supervision handling for review/Gate/validation without changing this
adapter's installed shapes. No Git/network/subagent action.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import stat
import sys

WS = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
PACKET = WS / "notes/rephase-1-reader-validation-20261226"
QUALITY_DIR = PACKET / "quality"
REPO_ROOT = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
RECORDED_AT = "2026-12-26T12:49:00Z"
AUTHORED_BY = "General Co-Worker reader-validation initial-build"
EXECUTOR = "General Co-Worker reader-validation deterministic measurement"
SP_ID = "SP-efficient-llm-2026"
W34_ID = "2026-W34"

ROUTES = {
    SP_ID: {
        "short": "SP",
        "research_profile": "THEMATIC",
        "publication_profile": "LONGFORM_SPECIAL",
        "profile_rel": "sources/SP-efficient-llm-2026/production-profile.json",
        "profile_pin": (13748, "aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45"),
        "state_rel": "sources/SP-efficient-llm-2026/production-state.json",
        "state_pin": (5623, "6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed"),
        "architecture_rel": "sources/SP-efficient-llm-2026/architecture-v2.json",
        "architecture_pin": (33219, "4af84ab37d60145407adf393a519077aeb5debaea33f0f8305fda636a858396c"),
        "approval_rel": "sources/SP-efficient-llm-2026/gates/architecture-approval.json",
        "approval_pin": (700, "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54"),
        "main_rel": "surveys/special/efficient-llm-2026/main.tex",
        "main_pin": (251038, "be39d51810c060da3502fa4db4d85ac654ce76f6242177dfb9ca3f86b93680e3"),
        "bib_rel": "surveys/special/efficient-llm-2026/references.bib",
        "bib_pin": (28702, "cc3917cb5f8532de75270bcad7dfa9928acf6a39fb98a8d39effb3d6b4679080"),
        "style_rel": "surveys/special/efficient-llm-2026/jgaisurvey.sty",
        "style_pin": (6620, "b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11"),
        "pdf_rel": "surveys/special/efficient-llm-2026/main.pdf",
        "pdf_pin": (748333, "347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93"),
        "log_rel": "surveys/special/efficient-llm-2026/main.log",
        "log_pin": (117542, "19cc227d211685e065fe10de8bc29b631595cf7934e02d62d465f15ddf0f82cb"),
        "pdf_sha_rel": "surveys/special/efficient-llm-2026/main.pdf.sha256",
        "pdf_sha_pin": (75, "8381bd76ba4f24c2f93d8561a07b7f98da0d3f92907a010648ba5396b673b241"),
        "coverage_rel": "notes/rephase-1-reader-validation-20261226/coverage-v3/SP.json",
        "coverage_pin": (18801, "7e8492b75941f8e2a232386753a7b3fd240514713a705bcf6f02aa2340be25f7"),
        "expected_coverage_rows": 15,
        "expected_requirement_ids": ["FINAL_SYNTHESIS"],
        "manuscript_rel": "sources/SP-efficient-llm-2026/publication/v2/reader-manuscript-v2.json",
        "bundle_rel": "sources/SP-efficient-llm-2026/publication/v2/quality-regression-bundle-v2.json",
        "quality_dir_rel": "sources/SP-efficient-llm-2026/publication/v2/quality",
        "quality_dir_exists": False,
        "result_inputs": [
            {
                "check_id": "EMPTY_WRAPPER_SUPPRESSION",
                "source_name": "SP-empty-wrapper-suppression.json",
                "source_pin": (7787, "a045ac0de54f5d3163d32c60ca05228209b4cc9d79e66753dc65956330a63f54"),
                "target_rel": "sources/SP-efficient-llm-2026/publication/v2/quality/empty-wrapper-suppression.json",
            },
            {
                "check_id": "IDENTIFIER_PRESERVATION",
                "source_name": "SP-identifier-preservation.json",
                "source_pin": (24689, "4acbf12e155a55a8dc9b8caba50b4ebca5e1b98c98bcde4f71bce738cd47fb4d"),
                "target_rel": "sources/SP-efficient-llm-2026/publication/v2/quality/identifier-preservation.json",
            },
            {
                "check_id": "PDF_PREFLIGHT",
                "source_name": "SP-pdf-preflight.json",
                "source_pin": (7219, "42cc81554c2ee958d18e9e1f9bb8ec31ec8b8a8f3ecf04bf4c05e95f9716e729"),
                "target_rel": "sources/SP-efficient-llm-2026/publication/v2/quality/pdf-preflight.json",
            },
            {
                "check_id": "SUBJECT_ENTITY_PROPERTY_BINDING",
                "source_name": "SP-subject-entity-property-binding.json",
                "source_pin": (254068, "9c1f2fa388db0e3433ac041db9a872c8dcc91670741d01aa15e4d4db77988b1e"),
                "target_rel": "sources/SP-efficient-llm-2026/publication/v2/quality/subject-entity-property-binding.json",
            },
        ],
        "existing_subject_rel": None,
        "existing_subject_pin": None,
        "verification_name": None,
        "verification_pin": None,
    },
    W34_ID: {
        "short": "W34",
        "research_profile": "WEEKLY",
        "publication_profile": "WEEKLY_MAGAZINE",
        "profile_rel": "sources/2026-W34/production-profile.json",
        "profile_pin": (2371, "2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1"),
        "state_rel": "sources/2026-W34/production-state.json",
        "state_pin": (5467, "9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab"),
        "architecture_rel": "sources/2026-W34/architecture-v2.json",
        "architecture_pin": (24447, "9a76294ef05688c11fa6e114e96c98723e47c418522998ce835385c12a595615"),
        "approval_rel": "sources/2026-W34/gates/architecture-approval.json",
        "approval_pin": (674, "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065"),
        "main_rel": "surveys/weekly/2026-W34/main.tex",
        "main_pin": (54260, "72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19"),
        "bib_rel": "surveys/weekly/2026-W34/references.bib",
        "bib_pin": (12701, "c5bdc3f950a73001dd55750541810bb380f009e28c7acd23a513c84919dcab46"),
        "style_rel": "surveys/weekly/2026-W34/jgaisurvey.sty",
        "style_pin": (6620, "b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11"),
        "pdf_rel": "surveys/weekly/2026-W34/main.pdf",
        "pdf_pin": (380581, "ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b"),
        "log_rel": "surveys/weekly/2026-W34/main.log",
        "log_pin": (99109, "dc274d308e36d4a7dba395d4f361dd36761c1a653e16a8b83ea6e630ea0828e4"),
        "pdf_sha_rel": "surveys/weekly/2026-W34/main.pdf.sha256",
        "pdf_sha_pin": (75, "e42277b24f8fb3563eaa508d9155c244081ba44d086f8651019202c9f86fefc9"),
        "coverage_rel": "notes/rephase-1-reader-validation-20261226/coverage-v2/W34.json",
        "coverage_pin": (16556, "bad7536cec544633f5a1a631efbb447a962d45d7eaac6ef2900617d2612ba2db"),
        "expected_coverage_rows": 10,
        "expected_requirement_ids": ["FINAL_SYNTHESIS", "WEEKLY_COMMUNITY_MOVEMENT"],
        "manuscript_rel": "sources/2026-W34/publication/v2/reader-manuscript-v2.json",
        "bundle_rel": "sources/2026-W34/publication/v2/quality-regression-bundle-v2.json",
        "quality_dir_rel": "sources/2026-W34/publication/v2/quality",
        "quality_dir_exists": True,
        "result_inputs": [
            {
                "check_id": "IDENTIFIER_PRESERVATION",
                "source_name": "W34-identifier-preservation.json",
                "source_pin": (13906, "9cf52b3902ce1a8fc62a07f1532c1af91f98c75c90104ad603a5c4d2b203dcb8"),
                "target_rel": "sources/2026-W34/publication/v2/quality/identifier-preservation.json",
            },
            {
                "check_id": "PDF_PREFLIGHT",
                "source_name": "W34-pdf-preflight.json",
                "source_pin": (7085, "ebe852b3ef4ed4924a0e4c5f2aa96da0b58989cbe5429bcd817547d9cbbcaf6e"),
                "target_rel": "sources/2026-W34/publication/v2/quality/pdf-preflight.json",
            },
        ],
        "existing_subject_rel": "sources/2026-W34/publication/v2/quality/subject-entity-property-binding.json",
        "existing_subject_pin": (14700, "294cd00e09730ebd22a7c2c5b52aee3fae3af102b551ed718384df4dc00586de"),
        "verification_name": "W34-subject-entity-property-binding-verification.json",
        "verification_pin": (46125, "bfe301597b65c72128b1d031ffe6d8b4adad1cd8a498e3209ca920052db6d4aa"),
    },
}


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _resolve(rel_or_path):
    p = pathlib.Path(rel_or_path)
    if p.is_absolute():
        return p
    if str(rel_or_path).startswith("notes/"):
        return WS / p
    return REPO_ROOT / p


def _verify_file(path, pin, label):
    p = pathlib.Path(path)
    if p.is_symlink() or not p.is_file():
        raise RuntimeError(f"{label} missing/symlink: {p}")
    b = p.read_bytes()
    if (len(b), _sha(b)) != tuple(pin[:2]):
        raise RuntimeError(f"{label} pin mismatch: {p}")
    return b


def _core():
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    from scripts import survey_production_v2 as core
    return core


def _check_quality_environment(doc, label):
    env = doc.get("measurement_environment")
    if not isinstance(env, dict):
        raise RuntimeError(f"{label} measurement_environment missing")
    expected = {
        "dont_write_bytecode": True,
        "git_used": False,
        "network_used": False,
        "subagents_used": False,
        "runtime_writes": False,
        "nice": 10,
        "rlimit_as_soft_bytes": 4294967296,
        "rlimit_as_hard_bytes": 4294967296,
    }
    for k, v in expected.items():
        if env.get(k) != v:
            raise RuntimeError(f"{label} measurement_environment {k} mismatch")


def _load_json_strict(path, label):
    def hook(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj:
                raise RuntimeError(f"{label} duplicate key {k!r}")
            obj[k] = v
        return obj
    try:
        obj = json.loads(pathlib.Path(path).read_text(encoding="utf-8"), object_pairs_hook=hook)
    except Exception as exc:
        raise RuntimeError(f"{label} invalid JSON: {exc}") from exc
    if not isinstance(obj, dict):
        raise RuntimeError(f"{label} not JSON object")
    return obj


def validate_measured_result_document(path, pin, expected_check, issue_id, label=None, core=None):
    """New measured result format: requires measurement_environment etc."""
    label = label or f"measured result {path}"
    _verify_file(path, pin, label)
    doc = _load_json_strict(path, label)
    _check_quality_environment(doc, label)
    if doc.get("schema_version") != "2.0-rc1" or doc.get("issue_id") != issue_id:
        raise RuntimeError(f"{label} schema/issue mismatch")
    if doc.get("status") != "PASS":
        raise RuntimeError(f"{label} status not PASS")
    if doc.get("check_id") != expected_check:
        raise RuntimeError(f"{label} check_id mismatch")
    if expected_check == "PDF_PREFLIGHT":
        want_pages = 65 if issue_id == SP_ID else 15
        if doc.get("page_count") != want_pages:
            raise RuntimeError(f"{label} page_count mismatch")
    if expected_check == "SUBJECT_ENTITY_PROPERTY_BINDING":
        cnt = doc.get("cited_discovery_count")
        bindings = doc.get("bindings")
        if type(cnt) is not int or cnt < 1 or not isinstance(bindings, list) \
                or len(bindings) != cnt:
            raise RuntimeError(f"{label} subject count/bindings mismatch")
    return {
        "validator": "validate_measured_result_document",
        "format": "new_measured_result_v1",
        "measurement_environment_required": True,
        "path": str(path),
        "bytes": pin[0], "sha256": pin[1],
        "check_id": expected_check, "issue_id": issue_id, "status": "PASS",
        "measurement_environment_verified": True,
    }


def validate_preserved_weekly_subject_document(path, pin, verification_path, verification_pin,
                                                expected_rel=None):
    """Preserved strict Weekly writer output: exact legacy schema, 45 bindings,
    cross-checked against the independent measurement file; no environment key
    required and no rewrite."""
    rel = pathlib.Path(path).resolve().relative_to(REPO_ROOT.resolve()).as_posix()
    if expected_rel is not None and rel != expected_rel:
        raise RuntimeError("existing W34 subject path differs from expected rel")
    _verify_file(path, pin, "existing W34 subject result")
    doc = _load_json_strict(path, "existing W34 subject result")
    keys = {"bindings", "check_id", "cited_discovery_count", "issue_id",
            "schema_version", "status"}
    if set(doc) != keys:
        raise RuntimeError("existing W34 subject top-level fields mismatch")
    if (doc.get("schema_version") != "2.0-rc1" or doc.get("check_id") != "SUBJECT_ENTITY_PROPERTY_BINDING"
            or doc.get("issue_id") != W34_ID or doc.get("status") != "PASS"):
        raise RuntimeError("existing W34 subject identity/status mismatch")
    cnt = doc.get("cited_discovery_count")
    bindings = doc.get("bindings")
    if type(cnt) is not int or cnt != 45 or not isinstance(bindings, list) or len(bindings) != 45:
        raise RuntimeError("existing W34 subject count/bindings mismatch")
    bkeys = {"discovery_id", "canonical_name", "canonical_url", "materiality",
             "status", "source_accessed_at"}
    dids = []
    for b in bindings:
        if not isinstance(b, dict) or set(b) != bkeys:
            raise RuntimeError("existing W34 subject binding fields mismatch")
        if any(not isinstance(b.get(k), str) or not b[k] for k in bkeys):
            raise RuntimeError("existing W34 subject binding empty/non-str field")
        dids.append(b["discovery_id"])
    if len(set(dids)) != 45:
        raise RuntimeError("existing W34 subject discovery ids not unique")
    _verify_file(verification_path, verification_pin, "W34 subject verification")
    vdoc = _load_json_strict(verification_path, "W34 subject verification")
    _check_quality_environment(vdoc, "W34 subject verification")
    if (vdoc.get("schema_version") != "2.0-rc1" or vdoc.get("issue_id") != W34_ID
            or vdoc.get("status") != "PASS"
            or vdoc.get("verification_id") != "W34_EXISTING_SUBJECT_ENTITY_PROPERTY_BINDING_VERIFICATION"):
        raise RuntimeError("W34 verification identity/status mismatch")
    if vdoc.get("problems") != []:
        raise RuntimeError("W34 verification problems not empty")
    er = vdoc.get("existing_result", {})
    declared = {
        "check_id": doc["check_id"],
        "cited_discovery_count": doc["cited_discovery_count"],
        "issue_id": doc["issue_id"],
        "schema_version": doc["schema_version"],
        "status": doc["status"],
    }
    if (er.get("path") != rel or er.get("bytes") != pin[0] or er.get("sha256") != pin[1]
            or er.get("recorded_pin") != {"bytes": pin[0], "sha256": pin[1]}
            or er.get("matches_recorded_pin") is not True
            or er.get("mode") != "0o664"
            or er.get("declared_identity") != declared
            or sorted(er.get("top_level_keys", [])) != sorted(keys)):
        raise RuntimeError("W34 verification existing_result binding mismatch")
    fr = vdoc.get("fresh_recomputation", {})
    if (fr.get("binding_count") != 45 or fr.get("binding_detail_count") != 45
            or fr.get("binding_unique_dids") != 45
            or fr.get("binding_order_matches_primary_bibliography_order") is not True
            or not isinstance(fr.get("binding_details"), list)
            or len(fr.get("binding_details")) != 45):
        raise RuntimeError("W34 verification fresh binding count mismatch")
    from collections import Counter
    if dict(Counter(b["materiality"] for b in bindings)) != fr.get("materiality_counts"):
        raise RuntimeError("W34 verification materiality counts mismatch")
    if dict(Counter(b["status"] for b in bindings)) != fr.get("status_counts"):
        raise RuntimeError("W34 verification status counts mismatch")
    flag_keys = ("canonical_name_matches_primary_bibliography",
                 "canonical_url_matches_primary_bibliography",
                 "source_accessed_at_matches_accepted_card_source",
                 "source_has_claim_support", "source_has_verification_support",
                 "urldate_matches_accepted_source_access_date")
    for b, detail in zip(bindings, fr["binding_details"]):
        if (detail.get("discovery_id") != b["discovery_id"]
                or detail.get("materiality") != b["materiality"]
                or detail.get("status") != b["status"]
                or detail.get("source_accessed_at") != b["source_accessed_at"]
                or any(detail.get(k) is not True for k in flag_keys)):
            raise RuntimeError(f"W34 verification binding detail mismatch {b['discovery_id']}")
    return {
        "validator": "validate_preserved_weekly_subject_document",
        "format": "preserved_weekly_writer_strict_legacy_v1",
        "measurement_environment_required": False,
        "path": str(path), "rel": rel, "bytes": pin[0], "sha256": pin[1],
        "check_id": doc["check_id"], "issue_id": doc["issue_id"],
        "schema_version": doc["schema_version"], "status": doc["status"],
        "top_level_keys_exact": True, "cited_discovery_count": 45,
        "binding_count": 45, "binding_fields_exact": True,
        "bindings_verified_against_independent_measurement": True,
        "verification": {
            "path": str(verification_path), "bytes": verification_pin[0],
            "sha256": verification_pin[1], "status": vdoc["status"],
            "verification_id": vdoc["verification_id"],
            "problems_empty": True, "recorded_pin_matches": True,
        },
        "canonical_result_rewritten": False,
    }


def _verify_existing_w34_subject(cfg, core=None):
    rel = cfg["existing_subject_rel"]
    if rel is None:
        return None
    return validate_preserved_weekly_subject_document(
        REPO_ROOT / rel, cfg["existing_subject_pin"],
        QUALITY_DIR / cfg["verification_name"], cfg["verification_pin"],
        expected_rel=rel)


def _verify_route_inputs(cfg, core):
    for label, rel_key, pin_key in (
        ("profile", "profile_rel", "profile_pin"),
        ("state", "state_rel", "state_pin"),
        ("architecture", "architecture_rel", "architecture_pin"),
        ("approval", "approval_rel", "approval_pin"),
        ("main", "main_rel", "main_pin"),
        ("bib", "bib_rel", "bib_pin"),
        ("style", "style_rel", "style_pin"),
        ("pdf", "pdf_rel", "pdf_pin"),
        ("log", "log_rel", "log_pin"),
        ("pdf_sha", "pdf_sha_rel", "pdf_sha_pin"),
    ):
        _verify_file(REPO_ROOT / cfg[rel_key], cfg[pin_key], f"{cfg['short']} {label}")


def _write_exclusive(path, data, mode, label):
    p = pathlib.Path(path)
    if os.path.lexists(p):
        raise RuntimeError(f"{label} target exists: {p}")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(p, flags, mode)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise RuntimeError(f"{label} short write")
            off += n
        os.fsync(fd)
    finally:
        os.close(fd)
    st = os.lstat(p)
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or stat.S_IMODE(st.st_mode) != mode:
        raise RuntimeError(f"{label} post mode/nlink mismatch: {oct(stat.S_IMODE(st.st_mode))} nlink={st.st_nlink}")
    b = p.read_bytes()
    if b != data:
        raise RuntimeError(f"{label} readback mismatch")
    return {"path": str(p.relative_to(REPO_ROOT)).replace(os.sep, "/"),
            "sha256": _sha(b), "bytes": len(b), "mode": oct(stat.S_IMODE(st.st_mode))}


def action_install_results(route):
    if pathlib.Path.cwd().resolve() != REPO_ROOT.resolve():
        raise RuntimeError("adapter cwd is not exact candidate-work")
    cfg = ROUTES[route]
    core = _core()
    qdir = REPO_ROOT / cfg["quality_dir_rel"]
    if cfg["quality_dir_exists"]:
        if qdir.is_symlink() or not qdir.is_dir():
            raise RuntimeError("existing quality dir missing/symlink")
        if sorted(os.listdir(qdir)) != ["subject-entity-property-binding.json"]:
            raise RuntimeError("existing W34 quality dir contents differ from known baseline")
        _verify_existing_w34_subject(cfg, core)
    else:
        if os.path.lexists(qdir):
            raise RuntimeError("SP quality dir unexpectedly exists")
        if qdir.parent.is_symlink() or not qdir.parent.is_dir():
            raise RuntimeError("SP publication v2 parent missing/symlink")
        os.mkdir(qdir, 0o777)
        if stat.S_IMODE(os.lstat(qdir).st_mode) != 0o775:
            raise RuntimeError("SP quality dir mode mismatch")
    docs = []
    for spec in cfg["result_inputs"]:
        target = REPO_ROOT / spec["target_rel"]
        target_parent = target.parent
        if target_parent.is_symlink() or not target_parent.is_dir():
            raise RuntimeError(f"target parent missing/symlink: {target_parent}")
        if os.path.lexists(target):
            raise RuntimeError(f"refusing overwrite: {spec['target_rel']}")
        src = QUALITY_DIR / spec["source_name"]
        validate_measured_result_document(src, spec["source_pin"], spec["check_id"], route,
                                          f"packet result {spec['source_name']}")
        docs.append((spec, src.read_bytes()))
    outputs = {}
    for spec, data in docs:
        rec = _write_exclusive(REPO_ROOT / spec["target_rel"], data, 0o664,
                               f"install {spec['target_rel']}")
        outputs[spec["check_id"]] = {"path": rec["path"], "sha256": rec["sha256"]}
    return {
        "status": f"{cfg['short']}_RESULTS_INSTALLED",
        "route": cfg["short"],
        "issue_id": route,
        "check_ids": sorted(outputs),
        "outputs": outputs,
    }


def action_build_manuscript(route):
    if pathlib.Path.cwd().resolve() != REPO_ROOT.resolve():
        raise RuntimeError("adapter cwd is not exact candidate-work")
    cfg = ROUTES[route]
    core = _core()
    from scripts import survey_reader_publication_v2 as pub
    _verify_route_inputs(cfg, core)
    coverage_path = _resolve(cfg["coverage_rel"])
    _verify_file(coverage_path, cfg["coverage_pin"], f"{cfg['short']} coverage map")
    coverage = core.load_json(coverage_path)
    if set(coverage) != {"architecture_coverage", "reader_requirements"}:
        raise RuntimeError("coverage map keys mismatch")
    ac = coverage["architecture_coverage"]
    rr = coverage["reader_requirements"]
    if len(ac) != cfg["expected_coverage_rows"]:
        raise RuntimeError("coverage row count mismatch")
    if sorted(r["requirement_id"] for r in rr) != sorted(cfg["expected_requirement_ids"]):
        raise RuntimeError("reader requirement ids mismatch")
    if any(r.get("status") != "FULFILLED" for r in ac + rr):
        raise RuntimeError("coverage map non-FULFILLED row")
    out_path = REPO_ROOT / cfg["manuscript_rel"]
    if os.path.lexists(out_path):
        raise RuntimeError(f"refusing overwrite manuscript: {cfg['manuscript_rel']}")
    recorded = dt.datetime.fromisoformat(RECORDED_AT.replace("Z", "+00:00"))
    supporting = [
        {"role": "BIBLIOGRAPHY", "path": cfg["bib_rel"]},
        {"role": "STYLE", "path": cfg["style_rel"]},
    ]
    pub.build_manuscript_manifest(
        REPO_ROOT, route, REPO_ROOT / cfg["profile_rel"],
        REPO_ROOT / cfg["architecture_rel"], REPO_ROOT / cfg["approval_rel"],
        REPO_ROOT / cfg["main_rel"], supporting, ac, rr,
        AUTHORED_BY, recorded, out_path,
    )
    payload = pub.validate_manuscript_manifest(REPO_ROOT, out_path, issue_id=route)
    st = os.lstat(out_path)
    if out_path.is_symlink() or not out_path.is_file() or st.st_nlink != 1 \
            or stat.S_IMODE(st.st_mode) != 0o664:
        raise RuntimeError("manuscript output mode/type mismatch")
    base = {k: v for k, v in payload.items() if k != "manifest_sha256"}
    if payload.get("manifest_sha256") != core.sha256_object(base):
        raise RuntimeError("manuscript self digest mismatch after readback")
    if (payload.get("schema_version") != "2.0-rc1"
            or payload.get("status") != "READER_FACING_AUTHORED"
            or payload.get("issue_id") != route
            or payload.get("research_profile") != cfg["research_profile"]
            or payload.get("publication_profile") != cfg["publication_profile"]
            or len(payload.get("architecture_coverage", [])) != cfg["expected_coverage_rows"]
            or sorted(r["requirement_id"] for r in payload.get("reader_requirements", []))
            != sorted(cfg["expected_requirement_ids"])
            or [r["role"] for r in payload.get("supporting_files", [])]
            != ["BIBLIOGRAPHY", "STYLE"]):
        raise RuntimeError("manuscript readback fields mismatch")
    file_b = out_path.read_bytes()
    return {
        "status": f"{cfg['short']}_MANUSCRIPT_BUILT",
        "route": cfg["short"],
        "issue_id": route,
        "manifest_sha256": payload["manifest_sha256"],
        "coverage_rows": len(payload["architecture_coverage"]),
        "requirements_rows": len(payload["reader_requirements"]),
        "outputs": {"manuscript": {"path": cfg["manuscript_rel"], "sha256": _sha(file_b)}},
    }


def action_build_bundle(route):
    if pathlib.Path.cwd().resolve() != REPO_ROOT.resolve():
        raise RuntimeError("adapter cwd is not exact candidate-work")
    cfg = ROUTES[route]
    core = _core()
    from scripts import survey_quality_v2 as quality
    _verify_route_inputs(cfg, core)
    result_refs = {}
    for spec in cfg["result_inputs"]:
        validate_measured_result_document(
            REPO_ROOT / spec["target_rel"], spec["source_pin"],
            spec["check_id"], route, f"canonical result {spec['target_rel']}")
        result_refs[spec["check_id"]] = {
            "path": spec["target_rel"], "sha256": spec["source_pin"][1]}
    if cfg["existing_subject_rel"]:
        _verify_existing_w34_subject(cfg, core)
        result_refs["SUBJECT_ENTITY_PROPERTY_BINDING"] = {
            "path": cfg["existing_subject_rel"], "sha256": cfg["existing_subject_pin"][1]}
    expected_ids = sorted(result_refs)
    checks = []
    for cid in expected_ids:
        ref = result_refs[cid]
        checks.append({
            "check_id": cid,
            "kind": "DETERMINISTIC",
            "status": "PASS",
            "executor": EXECUTOR,
            "evidence": f"Measured deterministic result {ref['path']} verified sha256 {ref['sha256']}",
            "recorded_at": RECORDED_AT,
            "result": dict(ref),
        })
    out_path = REPO_ROOT / cfg["bundle_rel"]
    if os.path.lexists(out_path):
        raise RuntimeError(f"refusing overwrite quality bundle: {cfg['bundle_rel']}")
    quality.build_bundle(
        REPO_ROOT, route, REPO_ROOT / cfg["main_rel"], REPO_ROOT / cfg["pdf_rel"],
        checks, out_path, production_profile_path=REPO_ROOT / cfg["profile_rel"],
    )
    payload = quality.validate_bundle(REPO_ROOT, out_path, issue_id=route)
    st = os.lstat(out_path)
    if out_path.is_symlink() or not out_path.is_file() or st.st_nlink != 1 \
            or stat.S_IMODE(st.st_mode) != 0o664:
        raise RuntimeError("bundle output mode/type mismatch")
    base = {k: v for k, v in payload.items() if k != "bundle_sha256"}
    if payload.get("bundle_sha256") != core.sha256_object(base):
        raise RuntimeError("bundle self digest mismatch after readback")
    if (payload.get("schema_version") != "2.0-rc1" or payload.get("status") != "PASS"
            or payload.get("issue_id") != route
            or payload.get("research_profile") != cfg["research_profile"]
            or payload.get("publication_profile") != cfg["publication_profile"]
            or payload.get("source") != {"path": cfg["main_rel"], "sha256": cfg["main_pin"][1]}
            or payload.get("pdf", {}).get("path") != cfg["pdf_rel"]
            or payload.get("pdf", {}).get("sha256") != cfg["pdf_pin"][1]
            or payload.get("pdf", {}).get("byte_count") != cfg["pdf_pin"][0]
            or payload.get("pdf", {}).get("storage") != "REPOSITORY_FILE"
            or payload.get("pdf", {}).get("actions_artifact") is not None
            or [row.get("check_id") for row in payload.get("checks", [])] != expected_ids
            or any(row.get("kind") != "DETERMINISTIC" or row.get("status") != "PASS"
                   or row.get("result") != result_refs[row["check_id"]]
                   for row in payload["checks"])):
        raise RuntimeError("bundle readback fields mismatch")
    file_b = out_path.read_bytes()
    return {
        "status": f"{cfg['short']}_QUALITY_BUNDLE_BUILT",
        "route": cfg["short"],
        "issue_id": route,
        "bundle_sha256": payload["bundle_sha256"],
        "check_ids": expected_ids,
        "outputs": {"bundle": {"path": cfg["bundle_rel"], "sha256": _sha(file_b)}},
    }


ACTIONS = {
    "install-results": action_install_results,
    "build-manuscript": action_build_manuscript,
    "build-bundle": action_build_bundle,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=sorted(ACTIONS))
    ap.add_argument("--route", required=True, choices=sorted(ROUTES))
    args = ap.parse_args()
    try:
        out = ACTIONS[args.action](args.route)
    except BaseException as exc:
        print(json.dumps({"status": "FAILED", "action": args.action,
                          "route": args.route,
                          "error": f"{type(exc).__name__}: {exc}"}, indent=2), file=sys.stderr)
        return 1
    print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
