#!/usr/bin/env python3
"""Bounded external adapter for reader-validation post-build steps.

Top-level imports are stdlib only; project APIs are imported lazily inside
actions. Actions implement review-record persistence, Reader-Surface Gate
build/readback and the normal stage-validation CLI with report readback.
No State advance, no Git invocation by this adapter (the normal stage CLI
performs its own required commit lookup), no network.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import stat
import subprocess
import sys

WS = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
PACKET = WS / "notes/rephase-1-reader-validation-20261226"
POST_DIR = PACKET / "post"
REPO_ROOT = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
EXPECTED_COMMIT_SHA = "acde3d9f874bfe7e38babbbf38279c9b3049dcb8"
SP_ID = "SP-efficient-llm-2026"
W34_ID = "2026-W34"

SP_SEM_IDS = [
    "ARCHITECTURE_CONTENT_FIDELITY", "BIBLIOGRAPHY_METADATA", "FINAL_SYNTHESIS_QUALITY",
    "LONGFORM_TECHNICAL_DEPTH", "POST_TRANSFORM_SEMANTIC_REVALIDATION",
    "PUBLICATION_BOUNDARY", "SOURCE_SPECIFIC_FAIL_CLOSED_NOTES",
    "THEMATIC_HISTORICAL_ATTRIBUTION", "THEMATIC_RESEARCH_CLOSURE",
]
SP_VIS_IDS = [
    "EXACT_PDF_VISUAL_REVIEW", "LONGFORM_MIXED_LAYOUT", "LONGFORM_PAGE_BALANCE",
    "TECHNICAL_NOTES_TAIL_NEEDSPACE", "TOC_HIERARCHY",
]
W34_SEM_IDS = [
    "ARCHITECTURE_CONTENT_FIDELITY", "BIBLIOGRAPHY_METADATA", "FINAL_SYNTHESIS_QUALITY",
    "POST_TRANSFORM_SEMANTIC_REVALIDATION", "PUBLICATION_BOUNDARY",
    "SOURCE_SPECIFIC_FAIL_CLOSED_NOTES", "WEEKLY_CARRY_OVER_DISPOSITION",
    "WEEKLY_COMMUNITY_MOVEMENT", "WEEKLY_LATE_BREAKING_SINGLE_HOME",
    "WEEKLY_WATCHLIST_READER_SEMANTICS", "WEEKLY_WHY_THIS_ISSUE",
]
W34_VIS_IDS = ["EXACT_PDF_VISUAL_REVIEW", "WEEKLY_RENDERED_PAGE_REVIEW"]

ROUTES = {
    SP_ID: {
        "short": "SP",
        "research_profile": "THEMATIC",
        "publication_profile": "LONGFORM_SPECIAL",
        "profile_rel": f"sources/{SP_ID}/production-profile.json",
        "profile_pin": (13748, "aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45"),
        "state_rel": f"sources/{SP_ID}/production-state.json",
        "state_pin": (5623, "6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed"),
        "manuscript_rel": f"sources/{SP_ID}/publication/v2/reader-manuscript-v2.json",
        "manuscript_pin": (20387, "1561b7a1c4e128607cc5634fe2f1a815dfeb1597619fb0558219a05d3044100e"),
        "main_rel": "surveys/special/efficient-llm-2026/main.tex",
        "main_pin": (251038, "be39d51810c060da3502fa4db4d85ac654ce76f6242177dfb9ca3f86b93680e3"),
        "pdf_rel": "surveys/special/efficient-llm-2026/main.pdf",
        "pdf_pin": (748333, "347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93"),
        "bundle_rel": f"sources/{SP_ID}/publication/v2/quality-regression-bundle-v2.json",
        "bundle_pin": (3531, "6a53599fe88848836e480dac39251d52d8d5c2c8ce4ef4f33c18fd9df20f6a62"),
        "receipt_rel": f"sources/{SP_ID}/publication/v2/validated-source-manifest.json",
        "receipt_pin": (83597, "e3980a5a3a7ea234ab61dbc48da58faa9d8a05e858f460c6062035c800f8ee40"),
        "pre_tex_review_rel": f"sources/{SP_ID}/publication/v2/reader-surface-semantic-review-v2.json",
        "pre_tex_review_pin": (24467, "b4e26a0e70e93428a9625c3b47c9006fd6e7936f2ec4c1ae339edd6e289176f1"),
        "pre_tex_recorded_at": "2026-12-25T18:58:42Z",
        "pre_tex_reviewed_at": "2026-12-25T18:58:42Z",
        "pre_tex_review_sha": "24fb55821187c014e5348b2382e2097e4702139de4be3b45c350f0d0c67e1542",
        "pre_tex_surface_rel": f"sources/{SP_ID}/publication/v2/reader-surface-input-v2.json",
        "pre_tex_surface_pin": (256796, "28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411"),
        "gate_rel": f"sources/{SP_ID}/publication/v2/reader-surface-gate-v2.json",
        "gate_derivation_route": "LONGFORM_GENERATED_V1",
        "gate_derivation_scope": "LONGFORM_MAIN_BIB_STYLE",
        "stage_report_rel": (f"sources/{SP_ID}/orchestration/v2/stage-validation/"
                             "stage-validation-post-build-v2-SP.json"),
        "reviews": {
            "SEMANTIC_EDITORIAL": {
                "kind_arg": "semantic",
                "packet_rel": "notes/rephase-1-reader-validation-20261226/post/SP-semantic.json",
                "packet_pin": (31949, "21636be53bdd5ee7d53fece40a0102273e31a058424cbd8db2a4044aebc7b3f9"),
                "output_rel": f"sources/{SP_ID}/publication/v2/semantic-editorial-review-v2.json",
                "reviewed_at": "2026-12-26T13:51:04Z",
                "reviewed_by": "opencode-go/deepseek-v4.1-flash (fresh independent post-render SEMANTIC_EDITORIAL reviewer)",
                "page_count": 65,
                "expected_check_ids": SP_SEM_IDS,
            },
            "VISUAL": {
                "kind_arg": "visual",
                "packet_rel": "notes/rephase-1-reader-validation-20261226/post/SP-visual.json",
                "packet_pin": (11203, "0c7bd7a2cbadaa600cac2d84eb05126657f1c29d94b66db8883272e660cbaeb1"),
                "output_rel": f"sources/{SP_ID}/publication/v2/visual-review-v2.json",
                "reviewed_at": "2026-12-26T14:09:54Z",
                "reviewed_by": "opencode-go/deepseek-v4.1-flash (fresh author-independent post-render VISUAL reviewer)",
                "page_count": 65,
                "expected_check_ids": SP_VIS_IDS,
            },
        },
    },
    W34_ID: {
        "short": "W34",
        "research_profile": "WEEKLY",
        "publication_profile": "WEEKLY_MAGAZINE",
        "profile_rel": f"sources/{W34_ID}/production-profile.json",
        "profile_pin": (2371, "2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1"),
        "state_rel": f"sources/{W34_ID}/production-state.json",
        "state_pin": (5467, "9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab"),
        "manuscript_rel": f"sources/{W34_ID}/publication/v2/reader-manuscript-v2.json",
        "manuscript_pin": (18053, "06cea6777da59bf855b2861347e05d9f171e3ee29370c3777f623fbcdd2ba5a7"),
        "main_rel": "surveys/weekly/2026-W34/main.tex",
        "main_pin": (54260, "72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19"),
        "pdf_rel": "surveys/weekly/2026-W34/main.pdf",
        "pdf_pin": (380581, "ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b"),
        "bundle_rel": f"sources/{W34_ID}/publication/v2/quality-regression-bundle-v2.json",
        "bundle_pin": (2729, "cde895e877660aabc154fece4a4b3d3163f548e3165dc71a29af88e193ace6b1"),
        "receipt_rel": f"sources/{W34_ID}/publication/v2/validated-source-manifest.json",
        "receipt_pin": (171490, "fe6eec1a0f2faea532c30d54a4870a02b77e97328857c30bc9364fef7d7a5b1c"),
        "pre_tex_review_rel": f"sources/{W34_ID}/publication/v2/reader-surface-semantic-review-v2.json",
        "pre_tex_review_pin": (20769, "f2e97dc28c93e819d552f4e37e0e54a1a934bd3df8372ebd437c59565141a195"),
        "pre_tex_recorded_at": "2026-12-25T18:01:10Z",
        "pre_tex_reviewed_at": "2026-12-25T18:01:10Z",
        "pre_tex_review_sha": "da3b0d6cd25ecbb8d8b86cae902b38a39052996464b1ba1d210ba180682909dd",
        "pre_tex_surface_rel": f"sources/{W34_ID}/publication/v2/reader-surface-input-v2.json",
        "pre_tex_surface_pin": (101135, "f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a"),
        "gate_rel": f"sources/{W34_ID}/publication/v2/reader-surface-gate-v2.json",
        "gate_derivation_route": "WEEKLY_GENERATED_V2",
        "gate_derivation_scope": "WEEKLY_MAIN_BIB_STYLE",
        "stage_report_rel": (f"sources/{W34_ID}/orchestration/v2/stage-validation/"
                             "stage-validation-post-build-v2-W34.json"),
        "reviews": {
            "SEMANTIC_EDITORIAL": {
                "kind_arg": "semantic",
                "packet_rel": "notes/rephase-1-reader-validation-20261226/post/W34-semantic.json",
                "packet_pin": (19793, "903a131d514190c1eb10edf3d3bd7e0f9f0e899dbfe7960a060d2512fd539e83"),
                "output_rel": f"sources/{W34_ID}/publication/v2/semantic-editorial-review-v2.json",
                "reviewed_at": "2026-12-26T13:34:19Z",
                "reviewed_by": "opencode-go/deepseek-v4.1-flash (fresh independent post-render SEMANTIC_EDITORIAL reviewer)",
                "page_count": 15,
                "expected_check_ids": W34_SEM_IDS,
            },
            "VISUAL": {
                "kind_arg": "visual",
                "packet_rel": "notes/rephase-1-reader-validation-20261226/post/W34-visual.json",
                "packet_pin": (5908, "4b8e42729b5ec0dd242764809e36cd4fe3465c5ddbeb26a01aef849bee385b84"),
                "output_rel": f"sources/{W34_ID}/publication/v2/visual-review-v2.json",
                "reviewed_at": "2026-12-26T14:09:54Z",
                "reviewed_by": "opencode-go/deepseek-v4.1-flash (fresh author-independent post-render VISUAL reviewer)",
                "page_count": 15,
                "expected_check_ids": W34_VIS_IDS,
            },
        },
    },
}


def _sha(data):
    return hashlib.sha256(data).hexdigest()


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


def _parse_utc(s):
    if not isinstance(s, str) or not s.endswith("Z"):
        raise RuntimeError(f"timestamp must end in Z: {s!r}")
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception as exc:
        raise RuntimeError(f"invalid timestamp {s!r}: {exc}") from exc


def _iso_utc_seconds(value):
    return value.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _parse_utc_seconds(s):
    value = _parse_utc(s)
    if _iso_utc_seconds(value) != s:
        raise RuntimeError(f"timestamp not canonical UTC seconds: {s!r}")
    return value


def validate_post_review_payload(route, review_kind):
    """Pure stdlib validator for one independent post review input payload."""
    cfg = ROUTES[route]
    spec = cfg["reviews"][review_kind]
    p = WS / spec["packet_rel"]
    b = _verify_file(p, spec["packet_pin"], f"{cfg['short']} {review_kind} post payload")
    doc = _load_json_strict(p, f"{cfg['short']} {review_kind} post payload")
    keys = {"issue_id", "review_kind", "reviewed_by", "reviewed_at",
            "manuscript_sha256", "pdf_sha256", "page_count", "decision", "checks"}
    if set(doc) != keys:
        raise RuntimeError("post payload top-level keys mismatch")
    if (doc["issue_id"] != route or doc["review_kind"] != review_kind
            or doc["decision"] != "PASS" or doc["page_count"] != spec["page_count"]
            or doc["reviewed_at"] != spec["reviewed_at"]
            or doc["reviewed_by"] != spec["reviewed_by"]):
        raise RuntimeError("post payload identity/time/decision mismatch")
    _parse_utc(doc["reviewed_at"])
    if doc["manuscript_sha256"] != cfg["manuscript_pin"][1] \
            or doc["pdf_sha256"] != cfg["pdf_pin"][1]:
        raise RuntimeError("post payload manuscript/pdf sha mismatch")
    checks = doc["checks"]
    if not isinstance(checks, list) or len(checks) != len(spec["expected_check_ids"]):
        raise RuntimeError("post checks length mismatch")
    ckeys = {"check_id", "status", "detail", "evidence_locations"}
    seen = []
    for row in checks:
        if not isinstance(row, dict) or set(row) != ckeys:
            raise RuntimeError("post check fields mismatch")
        if row["status"] != "PASS" or not isinstance(row["detail"], str) or not row["detail"]:
            raise RuntimeError("post check status/detail invalid")
        locs = row["evidence_locations"]
        if (not isinstance(locs, list) or not locs or len(locs) != len(set(locs))
                or any(not isinstance(x, str) or not x for x in locs)):
            raise RuntimeError("post check evidence_locations invalid")
        seen.append(row["check_id"])
    if sorted(seen) != list(spec["expected_check_ids"]):
        raise RuntimeError("post check IDs differ from expected review family")
    return {
        "validator": "validate_post_review_payload",
        "path": spec["packet_rel"], "bytes": len(b), "sha256": _sha(b),
        "issue_id": route, "review_kind": review_kind, "decision": "PASS",
        "reviewed_at": doc["reviewed_at"], "reviewed_by": doc["reviewed_by"],
        "page_count": doc["page_count"], "check_ids": sorted(seen),
        "check_count": len(seen),
    }, doc


def _verify_pre_tex_review(cfg, route):
    p = REPO_ROOT / cfg["pre_tex_review_rel"]
    _verify_file(p, cfg["pre_tex_review_pin"], "pre-TeX semantic review")
    doc = _load_json_strict(p, "pre-TeX semantic review")
    if doc.get("issue_id") != route:
        raise RuntimeError("pre-TeX review issue mismatch")
    if doc.get("publication_profile") != cfg["publication_profile"] \
            or doc.get("decision") != "PASS" or doc.get("status") != "PASSED" \
            or doc.get("review_kind") != "SEMANTIC_EDITORIAL":
        raise RuntimeError("pre-TeX review decision/status/profile mismatch")
    if doc.get("recorded_at") != cfg["pre_tex_recorded_at"] \
            or doc.get("reviewed_at") != cfg["pre_tex_reviewed_at"]:
        raise RuntimeError("pre-TeX review recorded_at/reviewed_at mismatch")
    _parse_utc(doc["recorded_at"])
    _parse_utc(doc["reviewed_at"])
    if doc.get("review_sha256") != cfg["pre_tex_review_sha"]:
        raise RuntimeError("pre-TeX review sha mismatch")
    if doc.get("reviewed_surface") != {"path": cfg["pre_tex_surface_rel"],
                                       "sha256": cfg["pre_tex_surface_pin"][1]}:
        raise RuntimeError("pre-TeX reviewed surface binding mismatch")
    _verify_file(REPO_ROOT / cfg["pre_tex_surface_rel"], cfg["pre_tex_surface_pin"],
                 "pre-TeX reader surface")
    return doc


def action_build_review_record(route, kind_arg):
    if pathlib.Path.cwd().resolve() != REPO_ROOT.resolve():
        raise RuntimeError("adapter cwd is not exact candidate-work")
    review_kind = {"semantic": "SEMANTIC_EDITORIAL", "visual": "VISUAL"}[kind_arg]
    cfg = ROUTES[route]
    spec = cfg["reviews"][review_kind]
    summary, post = validate_post_review_payload(route, review_kind)
    core = _core()
    from scripts import survey_reader_publication_v2 as pub
    for rel_key, pin_key in (("profile_rel", "profile_pin"), ("state_rel", "state_pin"),
                             ("manuscript_rel", "manuscript_pin"), ("pdf_rel", "pdf_pin"),
                             ("main_rel", "main_pin")):
        _verify_file(REPO_ROOT / cfg[rel_key], cfg[pin_key], f"{cfg['short']} {rel_key}")
    out_rel = spec["output_rel"]
    out_path = REPO_ROOT / out_rel
    if os.path.lexists(out_path):
        raise RuntimeError(f"refusing existing review output: {out_rel}")
    if out_path.parent.is_symlink() or not out_path.parent.is_dir():
        raise RuntimeError("review output parent missing/symlink")
    recorded_at = _parse_utc(post["reviewed_at"])
    pub.build_review_record(
        REPO_ROOT, REPO_ROOT / cfg["manuscript_rel"], REPO_ROOT / cfg["pdf_rel"],
        post["page_count"], review_kind, post["checks"], post["reviewed_by"],
        recorded_at, out_path, state_path=REPO_ROOT / cfg["state_rel"],
    )
    payload = pub.validate_review_record(
        REPO_ROOT, out_path, issue_id=route, expected_kind=review_kind,
    )
    st = os.lstat(out_path)
    if out_path.is_symlink() or not out_path.is_file() or st.st_nlink != 1 \
            or stat.S_IMODE(st.st_mode) != 0o664:
        raise RuntimeError("review output mode/type mismatch")
    keys = {"schema_version", "issue_id", "research_profile", "publication_profile",
            "review_kind", "status", "production_profile", "reader_manuscript",
            "source", "pdf", "page_count", "checks", "reviewed_by", "recorded_at",
            "review_sha256"}
    if set(payload) != keys:
        raise RuntimeError("review record keys mismatch")
    base = {k: v for k, v in payload.items() if k != "review_sha256"}
    recomputed = core.sha256_object(base)
    file_b = out_path.read_bytes()
    file_sha = _sha(file_b)
    if (payload.get("schema_version") != "2.0-rc1" or payload.get("issue_id") != route
            or payload.get("review_kind") != review_kind or payload.get("status") != "PASSED"
            or payload.get("research_profile") != cfg["research_profile"]
            or payload.get("publication_profile") != cfg["publication_profile"]
            or payload.get("page_count") != post["page_count"]
            or payload.get("checks") != post["checks"]
            or payload.get("reviewed_by") != post["reviewed_by"]
            or payload.get("recorded_at") != post["reviewed_at"]
            or payload.get("review_sha256") != recomputed
            or payload.get("reader_manuscript") != {"path": cfg["manuscript_rel"],
                                                    "sha256": cfg["manuscript_pin"][1]}
            or payload.get("source") != {"path": cfg["main_rel"], "sha256": cfg["main_pin"][1],
                                         "byte_count": cfg["main_pin"][0]}
            or payload.get("pdf") != {"path": cfg["pdf_rel"], "sha256": cfg["pdf_pin"][1],
                                      "byte_count": cfg["pdf_pin"][0]}
            or payload.get("production_profile") != {"path": cfg["profile_rel"],
                                                     "sha256": cfg["profile_pin"][1]}):
        raise RuntimeError("review record readback fields mismatch")
    if file_sha == recomputed:
        raise RuntimeError("review self digest unexpectedly equals file SHA")
    return {
        "status": f"{cfg['short']}_{'SEMANTIC' if review_kind == 'SEMANTIC_EDITORIAL' else 'VISUAL'}_REVIEW_RECORDED",
        "route": cfg["short"],
        "issue_id": route,
        "review_kind": review_kind,
        "reviewed_at": post["reviewed_at"],
        "recorded_at": payload["recorded_at"],
        "file_sha256": file_sha,
        "review_sha256": payload["review_sha256"],
        "check_ids": sorted(r["check_id"] for r in payload["checks"]),
        "outputs": {"review": {"path": out_rel, "sha256": file_sha}},
    }


def action_build_reader_surface_gate(route):
    if pathlib.Path.cwd().resolve() != REPO_ROOT.resolve():
        raise RuntimeError("adapter cwd is not exact candidate-work")
    cfg = ROUTES[route]
    core = _core()
    from scripts import survey_reader_publication_v2 as pub
    from scripts import survey_reader_surface_gate_v2 as surface_gate
    for rel_key, pin_key in (("profile_rel", "profile_pin"), ("state_rel", "state_pin"),
                             ("manuscript_rel", "manuscript_pin"),
                             ("pre_tex_review_rel", "pre_tex_review_pin"),
                             ("pre_tex_surface_rel", "pre_tex_surface_pin"),
                             ("receipt_rel", "receipt_pin")):
        _verify_file(REPO_ROOT / cfg[rel_key], cfg[pin_key], f"{cfg['short']} {rel_key}")
    pre = _verify_pre_tex_review(cfg, route)
    out_path = REPO_ROOT / cfg["gate_rel"]
    if os.path.lexists(out_path):
        raise RuntimeError(f"refusing existing Gate output: {cfg['gate_rel']}")
    if out_path.parent.is_symlink() or not out_path.parent.is_dir():
        raise RuntimeError("Gate output parent missing/symlink")
    pub.build_reader_surface_gate(
        REPO_ROOT, REPO_ROOT / cfg["manuscript_rel"],
        REPO_ROOT / cfg["pre_tex_review_rel"], output_path=out_path,
        recorded_at=_parse_utc(cfg["pre_tex_recorded_at"]),
        state_path=REPO_ROOT / cfg["state_rel"],
    )
    payload = surface_gate.validate_reader_surface_gate(
        REPO_ROOT, out_path, issue_id=route,
        publication_profile=cfg["publication_profile"],
        expected_manuscript_path=REPO_ROOT / cfg["manuscript_rel"],
        state_path=REPO_ROOT / cfg["state_rel"],
    )
    st = os.lstat(out_path)
    if out_path.is_symlink() or not out_path.is_file() or st.st_nlink != 1 \
            or stat.S_IMODE(st.st_mode) != 0o664:
        raise RuntimeError("Gate output mode/type mismatch")
    keys = {"schema_version", "issue_id", "publication_profile", "status",
            "scanned_surfaces", "rules_checked", "suppressions", "findings",
            "summary", "evaluated_by", "recorded_at", "semantic_authority",
            "derivation", "gate_sha256"}
    if set(payload) != keys:
        raise RuntimeError("Gate record keys mismatch")
    base = {k: v for k, v in payload.items() if k != "gate_sha256"}
    recomputed = core.sha256_object(base)
    file_b = out_path.read_bytes()
    file_sha = _sha(file_b)
    sa = payload.get("semantic_authority", {})
    expected_derivation = {
        "route": cfg["gate_derivation_route"], "scope": cfg["gate_derivation_scope"],
        "receipt": {"path": cfg["receipt_rel"], "sha256": cfg["receipt_pin"][1]},
    }
    if (payload.get("schema_version") != "2.0-rc1" or payload.get("issue_id") != route
            or payload.get("publication_profile") != cfg["publication_profile"]
            or payload.get("status") != "PASSED"
            or payload.get("summary", {}).get("verdict") != "PASSED"
            or payload.get("summary", {}).get("blocking_findings") != 0
            or payload.get("recorded_at") != cfg["pre_tex_recorded_at"]
            or payload.get("derivation") != expected_derivation
            or payload.get("gate_sha256") != recomputed
            or sa.get("status") != "PASSED" or sa.get("decision") != "PASS"
            or sa.get("reviewed_by") != pre["reviewed_by"]
            or sa.get("surface_path") != cfg["pre_tex_surface_rel"]
            or sa.get("surface_sha256") != cfg["pre_tex_surface_pin"][1]
            or sa.get("recorded_at") != cfg["pre_tex_recorded_at"]
            or sa.get("reviewed_at") != cfg["pre_tex_reviewed_at"]
            or sa.get("review_path") != cfg["pre_tex_review_rel"]
            or sa.get("review_sha256") != cfg["pre_tex_review_sha"]):
        raise RuntimeError("Gate readback fields/time/semantic authority mismatch")
    if file_sha == recomputed:
        raise RuntimeError("Gate self digest unexpectedly equals file SHA")
    return {
        "status": f"{cfg['short']}_READER_SURFACE_GATE_BUILT",
        "route": cfg["short"],
        "issue_id": route,
        "gate_status": payload["status"],
        "pre_tex_recorded_at": pre["recorded_at"],
        "pre_tex_reviewed_at": pre["reviewed_at"],
        "gate_recorded_at": payload["recorded_at"],
        "semantic_authority_recorded_at": sa["recorded_at"],
        "semantic_authority_reviewed_at": sa["reviewed_at"],
        "gate_sha256": payload["gate_sha256"],
        "file_sha256": file_sha,
        "outputs": {"gate": {"path": cfg["gate_rel"], "sha256": file_sha}},
    }


def _artifact_refs(cfg):
    sem_rel = cfg["reviews"]["SEMANTIC_EDITORIAL"]["output_rel"]
    vis_rel = cfg["reviews"]["VISUAL"]["output_rel"]
    return {
        "reader-manuscript": cfg["manuscript_rel"],
        "validated-source": cfg["main_rel"],
        "publication-pdf": cfg["pdf_rel"],
        "quality-regression-bundle": cfg["bundle_rel"],
        "semantic-review": sem_rel,
        "visual-review": vis_rel,
        "reader-surface-gate": cfg["gate_rel"],
    }


def action_run_stage_validation(route):
    if pathlib.Path.cwd().resolve() != REPO_ROOT.resolve():
        raise RuntimeError("adapter cwd is not exact candidate-work")
    cfg = ROUTES[route]
    core = _core()
    for rel_key, pin_key in (("profile_rel", "profile_pin"), ("state_rel", "state_pin"),
                             ("manuscript_rel", "manuscript_pin"), ("main_rel", "main_pin"),
                             ("pdf_rel", "pdf_pin"), ("bundle_rel", "bundle_pin")):
        _verify_file(REPO_ROOT / cfg[rel_key], cfg[pin_key], f"{cfg['short']} {rel_key}")
    arts = _artifact_refs(cfg)
    for name, rel in arts.items():
        p = REPO_ROOT / rel
        if p.is_symlink() or not p.is_file():
            raise RuntimeError(f"missing stage artifact {name}: {rel}")
    report_path = REPO_ROOT / cfg["stage_report_rel"]
    if os.path.lexists(report_path):
        raise RuntimeError(f"refusing existing stage report: {cfg['stage_report_rel']}")
    if report_path.parent.is_symlink() or not report_path.parent.is_dir():
        raise RuntimeError("stage-validation report parent missing/symlink")
    checkpoint = REPO_ROOT / f"sources/{route}/orchestration/v2/checkpoints/DRAFT_COMPLETE.json"
    if os.path.lexists(checkpoint):
        raise RuntimeError("DRAFT_COMPLETE checkpoint unexpectedly exists before validation")
    argv = [sys.executable, "-B", "-m", "scripts.survey_stage_validation_v2",
            "--repo-root", str(REPO_ROOT),
            "--state", cfg["state_rel"]]
    for name in sorted(arts):
        argv.extend(["--artifact", f"{name}={arts[name]}"])
    argv.extend(["--output", cfg["stage_report_rel"]])
    env = os.environ.copy()
    env["PYTHONPATH"] = "."
    stage_child_begin_utc = _iso_utc_seconds(dt.datetime.now(dt.timezone.utc))
    proc = subprocess.run(argv, cwd=str(REPO_ROOT), env=env, capture_output=True,
                          text=True, check=False)
    stage_child_end_utc = _iso_utc_seconds(dt.datetime.now(dt.timezone.utc))
    if proc.returncode != 0:
        raise RuntimeError(f"stage_validation CLI failed rc={proc.returncode} "
                           f"stdout={proc.stdout!r} stderr={proc.stderr!r}")
    expected_stdout = str(REPO_ROOT / cfg["stage_report_rel"])
    if proc.stdout != expected_stdout + "\n" or proc.stderr != "":
        raise RuntimeError(f"stage_validation CLI output mismatch stdout={proc.stdout!r} "
                           f"stderr={proc.stderr!r}")
    payload = core.load_json(report_path)
    st = os.lstat(report_path)
    if report_path.is_symlink() or not report_path.is_file() or st.st_nlink != 1 \
            or stat.S_IMODE(st.st_mode) != 0o664:
        raise RuntimeError("stage report mode/type mismatch")
    keys = {"schema_version", "check_id", "status", "issue_id", "from_state", "to_state",
            "production_state", "production_profile", "implementation_commit_sha",
            "contract", "artifacts", "recorded_at"}
    if set(payload) != keys:
        raise RuntimeError("stage report keys mismatch")
    recorded_at = _parse_utc_seconds(payload.get("recorded_at"))
    stage_begin = _parse_utc_seconds(stage_child_begin_utc)
    stage_end = _parse_utc_seconds(stage_child_end_utc)
    if not stage_begin <= recorded_at <= stage_end:
        raise RuntimeError("stage report recorded_at outside actual stage child UTC-second window")
    cfg_doc = core.load_json(REPO_ROOT / core.DEFAULT_CONFIG)
    expected_contract = core.contract_identity(
        REPO_ROOT, cfg_doc, cfg["research_profile"], cfg["publication_profile"])
    expected_artifacts = [
        {"name": name, "path": arts[name], "sha256": _sha((REPO_ROOT / arts[name]).read_bytes())}
        for name in sorted(arts)
    ]
    if (payload.get("schema_version") != "2.0-rc1"
            or payload.get("check_id") != "CORE_STAGE_CONTRACT"
            or payload.get("status") != "PASS" or payload.get("issue_id") != route
            or payload.get("from_state") != "DRAFT_COMPLETE"
            or payload.get("to_state") != "VALIDATED_DRAFT"
            or payload.get("production_state") != {"path": cfg["state_rel"],
                                                   "sha256": cfg["state_pin"][1]}
            or payload.get("production_profile") != {"path": cfg["profile_rel"],
                                                     "sha256": cfg["profile_pin"][1]}
            or payload.get("implementation_commit_sha") != EXPECTED_COMMIT_SHA
            or payload.get("contract") != expected_contract
            or payload.get("artifacts") != expected_artifacts):
        raise RuntimeError("stage report readback fields mismatch")
    _verify_file(REPO_ROOT / cfg["state_rel"], cfg["state_pin"], "state after stage validation")
    if os.path.lexists(checkpoint):
        raise RuntimeError("DRAFT_COMPLETE checkpoint created by stage validation")
    state_doc = core.load_json(REPO_ROOT / cfg["state_rel"])
    if state_doc.get("lifecycle_state") != "DRAFT_COMPLETE" \
            or state_doc.get("machine_checkpoints", {}).get("validation") != "pending":
        raise RuntimeError("State unexpectedly advanced/changed during stage validation")
    file_b = report_path.read_bytes()
    return {
        "status": f"{cfg['short']}_STAGE_VALIDATION_PASS",
        "route": cfg["short"],
        "issue_id": route,
        "report_recorded_at": payload["recorded_at"],
        "stage_child_begin_utc": stage_child_begin_utc,
        "stage_child_end_utc": stage_child_end_utc,
        "implementation_commit_sha": payload["implementation_commit_sha"],
        "from_state": payload["from_state"],
        "to_state": payload["to_state"],
        "check_id": payload["check_id"],
        "artifact_names": [r["name"] for r in payload["artifacts"]],
        "cli_output_path": expected_stdout,
        "file_sha256": _sha(file_b),
        "outputs": {"report": {"path": cfg["stage_report_rel"], "sha256": _sha(file_b)}},
    }


ACTIONS = {
    "build-review-record": action_build_review_record,
    "build-reader-surface-gate": action_build_reader_surface_gate,
    "run-stage-validation": action_run_stage_validation,
}


def _dispatch(action, route, kind):
    if action == "build-review-record":
        if kind not in ("semantic", "visual"):
            raise RuntimeError("build-review-record requires --kind semantic|visual")
        return action_build_review_record(route, kind)
    if action == "build-reader-surface-gate":
        return action_build_reader_surface_gate(route)
    if action == "run-stage-validation":
        return action_run_stage_validation(route)
    raise RuntimeError(f"unknown action {action}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["build-review-record", "build-reader-surface-gate",
                                       "run-stage-validation"])
    ap.add_argument("--route", required=True, choices=sorted(ROUTES))
    ap.add_argument("--kind", choices=["semantic", "visual"])
    args = ap.parse_args()
    try:
        out = _dispatch(args.action, args.route, args.kind)
    except BaseException as exc:
        print(json.dumps({"status": "FAILED", "action": args.action, "route": args.route,
                          "kind": args.kind,
                          "error": f"{type(exc).__name__}: {exc}"}, indent=2), file=sys.stderr)
        return 1
    print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
