#!/usr/bin/env python3
"""SP full source -> SP receipt readback -> W34 full source -> W34 readback planner/DATA.

Read-only stdlib python3 -B preparation: no project imports, no Git commands,
no writers/markers/children. Subcommands:
  plan            verify post-review-install baseline/static source facts and write plan.json
  data-preflight  verify plan/baseline, compile static child code, execute supervisor
                  self-check (stdlib only) and write data-preflight-source.json
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import pathlib
import stat
import subprocess
import sys
import time

WS = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
PACKET = WS / "notes/rephase-1-reader-layout-20261226"
SOOP = PACKET / "source-operation"
CODE_DIR = SOOP / "code"
PLANNER_SCRIPT = pathlib.Path(__file__).resolve()
SUPERVISOR_SCRIPT = CODE_DIR / "source_supervisor.py"
PLAN_PATH = SOOP / "plan.json"
DATA_PATH = SOOP / "data-preflight-source.json"
BASELINE_WARM = SOOP / "baseline-warm.json"
COPY = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
PYTHONUSERBASE = "/home/eariver/.local"
PLAN_SCHEMA = "rephase-1-reader-source-sequence-v1"
CONFIRM_SCHEMA = "rephase-1-reader-source-sequence-confirmation-v1"
DATA_SCHEMA = "rephase-1-reader-source-sequence-data-preflight-v1"
OPERATION = "run-source-01"
SCOPE = "SOURCE_SEQUENCE_SP_THEN_W34"

BASELINE_WARM_PIN = (16924, "f4f156c4dcfe9b3017ffc8b40b2b8fec46467749d55c0a2898e75c7dcafba71c")
HEAD = "acde3d9f874bfe7e38babbbf38279c9b3049dcb8"
PARENT = "0ba0018d250c464823e4b35280742c005d290dfb"
TREE = "c0d290270ffdbb87789a33c5e71e485f1fdbe97b"
BASE_WT = {
    "files": 12365, "dirs": 276, "total_bytes": 350497515,
    "inventory_sha256": "4bf5fdae503696fa9287323ec2a11ad239666c63e305c0e5ca14ef0414c19de5",
    "content_digest": "7349ad1aa7c03211816c9692b12c47083c7f53813365b945bd230118de86b8f3",
    "dirs_digest": "57d5af99db067553f5a51c4e129ec289d77405202cf4c9f9cc3920dcb53c977e",
    "nodes_meta_digest": "dc2cc9973d70aa0db5fcbc13bfa4b783d8c6c8a1cc2ce0b7bef380257276536a",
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
SP_DIR = "sources/SP-efficient-llm-2026"
W34_DIR = "sources/2026-W34"
SP_SOURCE_SCRIPT = "scripts/survey_longform_semantic_publication_v2.py"
SP_GENERATED_SCRIPT = "scripts/survey_longform_generated_v2.py"
SP_DERIVATION_SCRIPT = "scripts/survey_longform_derivation_v2.py"
W34_SOURCE_SCRIPT = "scripts/survey_weekly_semantic_publication_v2.py"
W34_DERIVATION_SCRIPT = "scripts/survey_weekly_derivation_v2.py"
SURFACE_GATE_SCRIPT = "scripts/survey_reader_surface_gate_v2.py"
PRODUCTION_SCRIPT = "scripts/survey_production_v2.py"
STYLE_TEMPLATE_REL = "templates/survey/jgaisurvey.sty"
STYLE_TEMPLATE_PIN = (6620, "b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11", "0o664")
SCRIPT_PINS = {
    SP_SOURCE_SCRIPT: (37671, "386f30a558be8366d972738e410dc2bbc38c6bff2738fab46ea3ad50f3ce2a3e"),
    SP_GENERATED_SCRIPT: (53778, "e4e41418bba8beedf3a3909a049a8194edbd2bd076ba5528834e85b2b379cfc9"),
    SP_DERIVATION_SCRIPT: (124524, "4171b5ea5a0611d9e3a24dacc533cb61d09838b6fc9ce9146409bb34f8237a0d"),
    W34_SOURCE_SCRIPT: (15377, "a6dd62a69e7071ff1ba008ff876cc72dd31138a468dee14127402b361326364c"),
    W34_DERIVATION_SCRIPT: (146364, "6cd9736c2ef1de0b483f86d767bd3416e786ac536be2b2ad5166ff897751b884"),
    SURFACE_GATE_SCRIPT: (116372, "1fda4ed21405a21fb3d2dc5ff2529cca2d658debb993e8cf37591294ad612923"),
    PRODUCTION_SCRIPT: (58572, "cdc6474b3c46e42ba51559562f925a320f2b64aeefaa866602e218d7fc9052ce"),
}
SP_REVIEW_REL = f"{SP_DIR}/publication/v2/reader-surface-semantic-review-v2.json"
W34_REVIEW_REL = f"{W34_DIR}/publication/v2/reader-surface-semantic-review-v2.json"
SP_REVIEW_PIN = (24467, "b4e26a0e70e93428a9625c3b47c9006fd6e7936f2ec4c1ae339edd6e289176f1", "0o664")
W34_REVIEW_PIN = (20769, "f2e97dc28c93e819d552f4e37e0e54a1a934bd3df8372ebd437c59565141a195", "0o664")
SP_REVIEW_SELF_SHA = "24fb55821187c014e5348b2382e2097e4702139de4be3b45c350f0d0c67e1542"
W34_REVIEW_SELF_SHA = "da3b0d6cd25ecbb8d8b86cae902b38a39052996464b1ba1d210ba180682909dd"
SP_REVIEW_PACKET = PACKET / "sp-r3-review/reader-surface-semantic-review-v2.json"
W34_REVIEW_PACKET = PACKET / "w34-review/reader-surface-semantic-review-v2.json"
SP_SURFACE_REL = f"{SP_DIR}/publication/v2/reader-surface-input-v2.json"
W34_SURFACE_REL = f"{W34_DIR}/publication/v2/reader-surface-input-v2.json"
SP_SURFACE_PIN = (256796, "28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411", "0o644")
W34_SURFACE_PIN = (101135, "f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a", "0o664")
SP_INPUT_REL = f"{SP_DIR}/execution/reader-repair/longform-input-r3.json"
W34_INPUT_REL = f"{W34_DIR}/execution/reader-repair/weekly-input-r3.json"
SP_INPUT_PIN = (224133, "647c6e6125269a47e503d9397235188cb529b626274217b7f91a87ad176899aa", "0o664")
W34_INPUT_PIN = (103352, "e4c8d970c12f4f5684da86967fd17b2af3521c0fc66739601b3c97b5039266e6", "0o664")
SP_RECEIPT_REL = f"{SP_DIR}/publication/v2/validated-source-manifest.json"
W34_RECEIPT_REL = f"{W34_DIR}/publication/v2/validated-source-manifest.json"
SP_ARCHIVE_REL = f"{SP_DIR}/publication/v2/interactive-semantic-publication-input.json"
W34_ARCHIVE_REL = f"{W34_DIR}/publication/v2/interactive-semantic-publication-input.json"
W34_SUBJECT_REL = f"{W34_DIR}/publication/v2/quality/subject-entity-property-binding.json"
STYLE_SOURCE_REL = "templates/survey/jgaisurvey.sty"
SP_SURVEY_ROOT = "surveys/special/efficient-llm-2026"
W34_SURVEY_ROOT = "surveys/weekly/2026-W34"
SP_MAIN_REL = f"{SP_SURVEY_ROOT}/main.tex"
SP_BIB_REL = f"{SP_SURVEY_ROOT}/references.bib"
SP_STYLE_REL = f"{SP_SURVEY_ROOT}/jgaisurvey.sty"
W34_MAIN_REL = f"{W34_SURVEY_ROOT}/main.tex"
W34_BIB_REL = f"{W34_SURVEY_ROOT}/references.bib"
W34_STYLE_REL = f"{W34_SURVEY_ROOT}/jgaisurvey.sty"
STATE_PINS = {
    f"{W34_DIR}/production-state.json": (5467, "9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab", "0o664"),
    f"{SP_DIR}/production-state.json": (5623, "6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed", "0o664"),
    f"{W34_DIR}/production-profile.json": (None, "2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1", None),
    f"{SP_DIR}/production-profile.json": (None, "aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45", None),
    f"{W34_DIR}/gates/architecture-approval.json": (674, "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065", "0o664"),
    f"{SP_DIR}/gates/architecture-approval.json": (700, "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54", "0o664"),
    "review-data-retained/human-decisions/architecture-approval-20261205.md": (2037, "be9672a2b1e6a2ecce10e17fa3f5a9f891bd97d69e76ec0e49ba2170d8ac9423", "0o664"),
    f"{W34_DIR}/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json": (6784, "a7c9b63170e97226b02206e97f264f6e46c718cbdf3c37a7c9ab22f5c5d85d04", "0o664"),
    f"{SP_DIR}/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json": (8859, "90f10ffab9843d4c8f970ee2f5586282bb34cfaef96ea141c53b37ff1844961c", "0o664"),
}
GIT_ONLY_REL = "review-data-retained/git-only-retained-inventory-20261204T013614Z.json"
GIT_ONLY_PIN = (12008, "e97f2b83a92b144e9564f4ac31b0c1774e731773f4dabdba4fb7de0e2d02d755")
EXP782_REL = "notes/rephase-1-reader-layout-20261226/source-epoch/expected782.json"
EXP782_PIN = (197117, "87b0f0f4f6acf4d3896996a3d1a4ab9dd83f1bfd2223dd2316e47b9f40c08f25")
V5_SOURCE = {"rel": "notes/rephase-1-reader-repair-20261223/real-prep-v5/code/real_supervisor_v5.py",
             "bytes": 92819, "sha256": "d410ad5a7230ac743b3af52dde8bc74e87edd8ffff30f5abb0f717e66d8f3115"}
HELPER_SOURCE = {"rel": "notes/rephase-1-reader-source-20261226/source-operation-v2/code/source_supervisor.py",
                 "bytes": 53462, "sha256": "ee776428e0bbfa20e01fdaf6ac2338a599ae2819cda6a8c400d5b4f9f6c76f66"}
V5_BLOCK_PINS = {
    "PrepError": "13e0635335c13d5dfc99245883c2e6146da90c920d7eccc07432dac4bf379f96",
    "utc": "998daeed48de9ebad96104713ab9a26b62528115d94e6a9726216631473736a7",
    "s256_file": "1ad5b51d93ca3b6e97275d987a958104a2408ddb87fe18724d5f694f968bbdd0",
    "write_json_x": "ba63268b80eb5f5bbb9f2b8163c9fc21e2c3341dfe508e650162161398fb220d",
    "write_json_replace": "ded3c6c66943e1ed851dc283d90272ece1f88e9c99200994bb67588dbc69bcb5",
    "_proc_live_members": "e8ef4b35c79a5f4cbb199d836366a577c6e3fce921b75a03e704132feb53dcab",
    "_proc_group_members": "5e2119c23a28a45b93e4b8d29d97ddf169443efa1d54c838d5d77c6618ef54e3",
    "_observe_group_after_reap": "45d3937e9f8816b45d89fe872d625ed024d99ac11b3213a2fb1dfdabc34ff797",
    "_observe_leader": "ccf46cce644598df0b5649253a91594d4143cf99f9b722c7b36a809d8594b27f",
    "run_supervised": "d016c4bff4328da3a3cf06c3656d672ed573b08d1be089fa2c80bcd476bd083e",
}
ENV_TEMPLATE = {
    "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
    "HOME": "{scratch}/iso-home", "TMPDIR": "{scratch}/iso-tmp", "XDG_CONFIG_HOME": "{scratch}/iso-xdg",
    "LANG": "C", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": PYTHONUSERBASE,
    "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
    "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
    "GIT_ASKPASS": "/bin/false", "GIT_SSH_COMMAND": "/bin/false",
}


def s256(b):
    return hashlib.sha256(b).hexdigest()


def s256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def jdigest(obj):
    return s256(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))


def walk(root, skip_git=True):
    root = pathlib.Path(root)
    files, dirs, dir_modes, nodes, bad = {}, [], {}, {}, []
    total = 0

    def rec(dp, pref):
        nonlocal total
        for e in sorted(os.scandir(dp), key=lambda x: x.name):
            rel = e.name if not pref else pref + "/" + e.name
            if skip_git and not pref and e.name == ".git":
                continue
            st = e.stat(follow_symlinks=False)
            kind = ("dir" if stat.S_ISDIR(st.st_mode) else "file" if stat.S_ISREG(st.st_mode)
                    else "link" if stat.S_ISLNK(st.st_mode) else "other")
            mode = oct(stat.S_IMODE(st.st_mode))
            nodes[rel] = {"dev": int(st.st_dev), "ino": int(st.st_ino), "nlink": int(st.st_nlink),
                          "mtime_ns": int(st.st_mtime_ns), "ctime_ns": int(st.st_ctime_ns),
                          "mode": mode, "kind": kind}
            if kind == "dir":
                dirs.append(rel)
                dir_modes[rel] = mode
                rec(pathlib.Path(e.path), rel)
            elif kind == "file":
                b = pathlib.Path(e.path).read_bytes()
                files[rel] = {"bytes": len(b), "sha256": s256(b), "mode": mode, "nlink": int(st.st_nlink)}
                total += len(b)
            else:
                bad.append(rel)

    rec(root, "")
    return {
        "files": files, "dirs": sorted(dirs), "dir_modes": dir_modes, "nodes": nodes, "bad": bad,
        "count": len(files), "dir_count": len(dirs), "total_bytes": total,
        "inventory_sha256": jdigest(files),
        "content_digest": jdigest({"files": files, "dirs": sorted(dirs), "dir_modes": dir_modes}),
        "dirs_digest": jdigest(sorted(dirs)),
        "nodes_meta_digest": jdigest(nodes),
    }


def verify_pin(copy, rel, pin):
    p = copy / rel
    if not p.is_file() or p.is_symlink():
        raise RuntimeError(f"preserved path missing/symlink: {rel}")
    b = p.read_bytes()
    st = os.lstat(p)
    n, h, m = pin
    if (n is not None and len(b) != n) or s256(b) != h or (m is not None and oct(stat.S_IMODE(st.st_mode)) != m) or st.st_nlink != 1:
        raise RuntimeError(f"preserved pin mismatch: {rel}")
    return {"rel": rel, "bytes": len(b), "sha256": s256(b), "mode": oct(stat.S_IMODE(st.st_mode)), "nlink": st.st_nlink}


def strict_json(data, label):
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


def validate_installed_review(path, issue, profile, surface_rel, surface_pin, expected_file_pin, expected_self_sha):
    b = path.read_bytes()
    if len(b) != expected_file_pin[0] or s256(b) != expected_file_pin[1]:
        raise RuntimeError(f"installed review pin mismatch {path}")
    obj = strict_json(b, "installed review")
    required = {"schema_version", "issue_id", "publication_profile", "review_kind", "reviewed_surface",
                "checks", "decision", "reviewed_by", "reviewed_at", "findings", "review_sha256"}
    if not required.issubset(obj):
        raise RuntimeError(f"installed review missing keys {sorted(required-set(obj))}")
    if obj.get("schema_version") != "2.0-rc1" or obj.get("issue_id") != issue or obj.get("publication_profile") != profile:
        raise RuntimeError("installed review identity mismatch")
    if obj.get("review_kind") != "SEMANTIC_EDITORIAL" or obj.get("decision") != "PASS" or obj.get("status") != "PASSED":
        raise RuntimeError("installed review not PASS/PASSED")
    rs = obj.get("reviewed_surface")
    if not isinstance(rs, dict) or rs != {"path": surface_rel, "sha256": surface_pin[1]}:
        raise RuntimeError("installed review surface binding mismatch")
    calc = jdigest({k: v for k, v in obj.items() if k != "review_sha256"})
    if obj.get("review_sha256") != calc or obj.get("review_sha256") != expected_self_sha:
        raise RuntimeError("installed review internal self-digest mismatch")
    checks = obj.get("checks")
    if not isinstance(checks, list) or not checks or any(c.get("status") != "PASS" for c in checks):
        raise RuntimeError("installed review checks invalid")
    if not any(c.get("check_id") == "READER_PIPELINE_INDEPENDENCE" for c in checks):
        raise RuntimeError("installed review missing independence check")
    for f in obj.get("findings", []):
        if f.get("severity") == "BLOCKING" and f.get("disposition") == "UNRESOLVED":
            raise RuntimeError("installed review unresolved blocking finding")
    return {"path": str(path.relative_to(WS)), "bytes": len(b),
            "review_file_sha256": s256(b), "review_self_sha256": obj["review_sha256"],
            "decision": obj["decision"], "status": obj["status"],
            "surface_path": rs["path"], "surface_sha256": rs["sha256"]}


def verify_baseline_full():
    wt = walk(COPY, True)
    git = walk(COPY / ".git", False)
    checks = {
        "worktree_baseline": all([
            wt["count"] == BASE_WT["files"], wt["dir_count"] == BASE_WT["dirs"],
            wt["total_bytes"] == BASE_WT["total_bytes"], wt["inventory_sha256"] == BASE_WT["inventory_sha256"],
            wt["content_digest"] == BASE_WT["content_digest"], wt["dirs_digest"] == BASE_WT["dirs_digest"],
            wt["nodes_meta_digest"] == BASE_WT["nodes_meta_digest"],
        ]),
        "git_baseline": all([
            git["count"] == BASE_GIT["files"], git["dir_count"] == BASE_GIT["dirs"],
            git["total_bytes"] == BASE_GIT["total_bytes"], git["inventory_sha256"] == BASE_GIT["inventory_sha256"],
            git["content_digest"] == BASE_GIT["content_digest"], git["dirs_digest"] == BASE_GIT["dirs_digest"],
            git["nodes_meta_digest"] == BASE_GIT["nodes_meta_digest"],
        ]),
        "git_index": (s256_file(COPY / ".git/index") == BASE_GIT["index_sha256"]
                      and (COPY / ".git/index").stat().st_size == BASE_GIT["index_bytes"]
                      and oct(stat.S_IMODE(os.lstat(COPY / ".git/index").st_mode)) == BASE_GIT["index_mode"]),
        "no_bad": not wt["bad"] and not git["bad"],
        "nlink1": all(r["nlink"] == 1 for r in wt["files"].values()) and all(r["nlink"] == 1 for r in git["files"].values()),
        "dirs_775": all(m == "0o775" for m in wt["dir_modes"].values()) and all(m == "0o775" for m in git["dir_modes"].values()),
        "no_pycache": not any("__pycache__" in p.split("/") or p.endswith(".pyc") for p in wt["files"]),
        "no_commondir_alternates": not os.path.lexists(COPY / ".git/commondir")
        and not os.path.lexists(COPY / ".git/objects/info/alternates")
        and not os.path.lexists(COPY / ".git/worktrees"),
        "head_shallow": (COPY / ".git/HEAD").read_text() == HEAD + "\n"
        and (COPY / ".git/shallow").read_text().strip() == "774dd39a951c9ac3818e83dfffd4c7666efb0a20",
        "no_index_lock": not os.path.lexists(COPY / ".git/index.lock"),
    }
    if not all(checks.values()):
        raise RuntimeError(f"baseline verification failed: {[k for k, v in checks.items() if not v]}")
    # Reviews/inputs/surfaces/states/style pins
    pins = {}
    for label, rel, pin in [
        ("sp_review", SP_REVIEW_REL, SP_REVIEW_PIN), ("w34_review", W34_REVIEW_REL, W34_REVIEW_PIN),
        ("sp_surface", SP_SURFACE_REL, SP_SURFACE_PIN), ("w34_surface", W34_SURFACE_REL, W34_SURFACE_PIN),
        ("sp_input", SP_INPUT_REL, SP_INPUT_PIN), ("w34_input", W34_INPUT_REL, W34_INPUT_PIN),
        ("style_template", STYLE_TEMPLATE_REL, STYLE_TEMPLATE_PIN),
    ]:
        pins[label] = verify_pin(COPY, rel, pin)
    for rel, pin in STATE_PINS.items():
        verify_pin(COPY, rel, pin)
    # Git-only 45 and expected782/source rows
    go = json.loads((COPY / GIT_ONLY_REL).read_text())
    go_paths = [r["path"] for r in go["files"]]
    if len(go_paths) != 45 or sum(1 for p in go_paths if not os.path.lexists(COPY / p)) != 45:
        raise RuntimeError("git-only 45 mismatch")
    eb = (WS / EXP782_REL).read_bytes()
    if len(eb) != EXP782_PIN[0] or s256(eb) != EXP782_PIN[1]:
        raise RuntimeError("expected782 pin mismatch")
    exp = json.loads(eb)
    mism = [rel for rel, row in exp["files"].items()
            if rel not in wt["files"] or wt["files"][rel]["bytes"] != row["bytes"]
            or wt["files"][rel]["sha256"] != row["sha256"] or wt["files"][rel]["mode"] != row["physical_mode"]]
    if len(exp["files"]) != 782 or mism:
        raise RuntimeError(f"source782 mismatch {mism[:5]}")
    # script pins
    for rel, (n, h) in SCRIPT_PINS.items():
        b = (COPY / rel).read_bytes()
        if len(b) != n or s256(b) != h:
            raise RuntimeError(f"script pin mismatch {rel}")
    return wt, git, {"checks": checks, "pins": pins, "git_only_45_absent": True,
                     "expected782_rows_match": True, "source_scripts_pinned": True}


def inspect_static_source_facts():
    def text(rel):
        return (COPY / rel).read_text(encoding="utf-8")
    sp_src = text(SP_SOURCE_SCRIPT)
    w34_src = text(W34_SOURCE_SCRIPT)
    sp_gen = text(SP_GENERATED_SCRIPT)
    w34_der = text(W34_DERIVATION_SCRIPT)
    gate = text(SURFACE_GATE_SCRIPT)
    prod = text(PRODUCTION_SCRIPT)
    markers = {
        "sp_flags": all(x in sp_src for x in ['"--repo-root"', '"--state"', '"--input"',
                                              '"--semantic-review"', '"--materialize-surface-only"']),
        "w34_flags": all(x in w34_src for x in ['"--repo-root"', '"--state"', '"--input"',
                                                '"--semantic-review"', '"--materialize-surface-only"']),
        "sp_paths_0644": all(x in sp_src for x in [
            'receipt_path = publication_root / "validated-source-manifest.json"',
            'archived_input = publication_root / "interactive-semantic-publication-input.json"',
            'primary_path = survey_root / "main.tex"',
            'bibliography_path = survey_root / "references.bib"',
            'style_path = survey_root / "jgaisurvey.sty"',
            'os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644',
            '_write_bytes_exclusive(primary_path', '_write_bytes_exclusive(bibliography_path',
            '_write_bytes_exclusive(style_path', '_write_bytes_exclusive(archived_input',
            '_write_bytes_exclusive(receipt_path',
        ]),
        "w34_paths_modes": all(x in w34_src for x in [
            'quality_root = publication_root / "quality"',
            'subject_path = quality_root / "subject-entity-property-binding.json"',
            'receipt_path = publication_root / "validated-source-manifest.json"',
            'archived_input = publication_root / "interactive-semantic-publication-input.json"',
            'primary_path.write_text(main_text, encoding="utf-8")',
            'bibliography_path.write_text(bibliography_text, encoding="utf-8")',
            'style_path.write_bytes(style_bytes)',
            'core.write_json(archived_input, core.load_json(input_path))',
            'core.write_json(receipt_path, receipt)',
            'core.write_json(subject_path, subject)',
            'survey_root.mkdir(parents=True, exist_ok=True)',
            'quality_root.mkdir(parents=True, exist_ok=True)',
        ]),
        "stdout_fields": all(x in sp_src for x in ['"issue_id"', '"source_root"', '"survey_root"',
                                                   '"source_manifest"', '"main_tex"', '"bibliography"', '"style"'])
        and all(x in w34_src for x in ['"issue_id"', '"source_root"', '"survey_root"',
                                       '"source_manifest"', '"main_tex"', '"bibliography"', '"style"',
                                       '"subject_result"', '"identifier_tokens"']),
        "validators_present": "def validate_receipt(" in sp_gen and "def validate_receipt(" in w34_der
        and "load_and_validate_reader_surface_semantic_review(" in sp_gen
        and "surface_gate.load_and_validate_semantic_review(" in w34_src
        and "def load_and_validate_reader_surface_semantic_review(" in gate,
        "write_helpers": "def write_json(" in prod and "path.parent.mkdir(parents=True, exist_ok=True)" in prod
        and "path.write_bytes(json_bytes(data))" in prod and "def json_bytes(" in prod,
    }
    if not all(markers.values()):
        raise RuntimeError(f"static source marker failure: {[k for k, v in markers.items() if not v]}")
    profiles = {}
    for issue, expected_source, expected_survey in [
        ("2026-W34", W34_DIR, W34_SURVEY_ROOT),
        ("SP-efficient-llm-2026", SP_DIR, SP_SURVEY_ROOT),
    ]:
        p = json.loads((COPY / f"sources/{issue}/production-profile.json").read_text())
        paths = p.get("paths", {})
        if paths.get("source_root") != expected_source or paths.get("survey_root") != expected_survey:
            raise RuntimeError(f"profile paths mismatch {issue}: {paths}")
        profiles[issue] = {"source_root": expected_source, "survey_root": expected_survey}
    for rel, pin in ((SP_INPUT_REL, (SP_INPUT_PIN[0], SP_INPUT_PIN[1])), (W34_INPUT_REL, (W34_INPUT_PIN[0], W34_INPUT_PIN[1]))):
        b = (COPY / rel).read_bytes()
        obj = json.loads(b.decode("utf-8"))
        canon = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        if canon != b:
            raise RuntimeError(f"input not canonical archive bytes: {rel}")
    return {"markers": markers, "profiles": profiles, "style_pin": {"bytes": STYLE_TEMPLATE_PIN[0], "sha256": STYLE_TEMPLATE_PIN[1]},
            "archive_pins": {"sp_archive": {"bytes": SP_INPUT_PIN[0], "sha256": SP_INPUT_PIN[1], "mode": "0o644"},
                             "w34_archive": {"bytes": W34_INPUT_PIN[0], "sha256": W34_INPUT_PIN[1], "mode": "0o664"}},
            "script_pins": SCRIPT_PINS}


def code_sp_full():
    return (
        "import runpy, sys\n"
        f"sys.argv = ['survey_longform_semantic_publication_v2', '--repo-root', {str(COPY)!r}, "
        f"'--state', {str(COPY / SP_DIR / 'production-state.json')!r}, "
        f"'--input', {str(COPY / SP_INPUT_REL)!r}, "
        f"'--semantic-review', {str(COPY / SP_REVIEW_REL)!r}]\n"
        "runpy.run_module('scripts.survey_longform_semantic_publication_v2', run_name='__main__')\n"
    )


def code_w34_full():
    return (
        "import runpy, sys\n"
        f"sys.argv = ['survey_weekly_semantic_publication_v2', '--repo-root', {str(COPY)!r}, "
        f"'--state', {str(COPY / W34_DIR / 'production-state.json')!r}, "
        f"'--input', {str(COPY / W34_INPUT_REL)!r}, "
        f"'--semantic-review', {str(COPY / W34_REVIEW_REL)!r}]\n"
        "runpy.run_module('scripts.survey_weekly_semantic_publication_v2', run_name='__main__')\n"
    )


def code_readback(issue, profile, review_rel, review_file_sha, review_self_sha, surface_rel, surface_sha, receipt_rel, route, status_out):
    mod = "survey_longform_generated_v2" if issue == "SP-efficient-llm-2026" else "survey_weekly_derivation_v2"
    return (
        "import hashlib, json, pathlib, sys\n"
        "root = pathlib.Path.cwd().resolve()\n"
        "sys.path.insert(0, str(root))\n"
        "from scripts import survey_reader_surface_gate_v2 as gate\n"
        f"from scripts import {mod} as validator_module\n"
        f"review_rel = {review_rel!r}\n"
        f"surface_rel = {surface_rel!r}\n"
        f"receipt_rel = {receipt_rel!r}\n"
        f"state_rel = {f'sources/{issue}/production-state.json'!r}\n"
        "review_path = root / review_rel\n"
        "surface_path = root / surface_rel\n"
        "receipt_path = root / receipt_rel\n"
        "state_path = root / state_rel\n"
        "def sha_file(path):\n"
        "    return hashlib.sha256(path.read_bytes()).hexdigest()\n"
        "review = gate.load_and_validate_reader_surface_semantic_review(\n"
        f"    root, review_path, expected_issue_id={issue!r},\n"
        f"    expected_publication_profile={profile!r}, expected_surface_path=surface_path,\n"
        f"    expected_surface_sha256={surface_sha!r}, require_pass=True)\n"
        "if review['review_sha256'] != " + repr(review_self_sha) + ":\n"
        "    raise SystemExit('review internal self-digest mismatch')\n"
        "if sha_file(review_path) != " + repr(review_file_sha) + ":\n"
        "    raise SystemExit('review physical file sha256 mismatch')\n"
        "if review['surface_path'] != surface_rel or review['surface_sha256'] != " + repr(surface_sha) + ":\n"
        "    raise SystemExit('review surface binding mismatch')\n"
        "if review['decision'] != 'PASS' or review['status'] != 'PASSED':\n"
        "    raise SystemExit('review not PASS/PASSED')\n"
        "receipt = validator_module.validate_receipt(root, receipt_path, state_path)\n"
        "if receipt.get('issue_id') != " + repr(issue) + " or receipt.get('route') != " + repr(route) + " or receipt.get('status') != 'ESTABLISHED':\n"
        "    raise SystemExit('receipt identity/status mismatch')\n"
        "if receipt.get('semantic_review') != {'path': review_rel, 'sha256': " + repr(review_file_sha) + "}:\n"
        "    raise SystemExit('receipt semantic review bind mismatch')\n"
        "if receipt.get('reviewed_reader_input') != {'path': surface_rel, 'sha256': review['surface_sha256']}:\n"
        "    raise SystemExit('receipt surface bind mismatch')\n"
        "if receipt.get('production_state_basis', {}).get('path') != state_rel or receipt.get('production_state_basis', {}).get('lifecycle_state') != 'DRAFT_COMPLETE':\n"
        "    raise SystemExit('receipt state basis mismatch')\n"
        "if sha_file(review_path) != " + repr(review_file_sha) + " or sha_file(surface_path) != " + repr(surface_sha) + ":\n"
        "    raise SystemExit('review/surface file drift')\n"
        "outputs = {k: {'path': receipt['outputs'][k]['path'], 'sha256': receipt['outputs'][k]['sha256']} for k in ('primary', 'bibliography', 'style')}\n"
        "out = {\n"
        f"    'status': {status_out!r}, 'issue_id': receipt['issue_id'], 'route': receipt['route'],\n"
        "    'receipt_status': receipt['status'], 'receipt_path': receipt_rel,\n"
        "    'receipt_file_sha256': sha_file(receipt_path), 'receipt_sha256': receipt['receipt_sha256'],\n"
        "    'review_path': review_rel, 'review_file_sha256': sha_file(review_path),\n"
        "    'review_self_sha256': review['review_sha256'],\n"
        "    'review_decision': review['decision'], 'review_status': review['status'],\n"
        "    'surface_path': surface_rel, 'surface_sha256': review['surface_sha256'],\n"
        "    'accepted_refs_count': len(receipt['accepted_refs']), 'authored_refs_count': len(receipt['authored_refs']),\n"
        "    'outputs': outputs,\n"
        "}\n"
        "print(json.dumps(out, ensure_ascii=False, indent=2))\n"
    )


def make_steps():
    env = dict(ENV_TEMPLATE)
    def cmd(code):
        return {"argv": ["python3", "-B", "-c", code], "code": code, "code_sha256": s256(code.encode()),
                "cwd": str(COPY), "env_template": env, "timeout_sec": 1200, "term_grace_sec": 5,
                "child_umask": "0o002"}
    sp_code = code_sp_full()
    sp_rb_code = code_readback("SP-efficient-llm-2026", "LONGFORM_SPECIAL", SP_REVIEW_REL,
                               SP_REVIEW_PIN[1], SP_REVIEW_SELF_SHA, SP_SURFACE_REL, SP_SURFACE_PIN[1],
                               SP_RECEIPT_REL, "LONGFORM_GENERATED_V1", "SP_RECEIPT_READBACK_PASS")
    w34_code = code_w34_full()
    w34_rb_code = code_readback("2026-W34", "WEEKLY_MAGAZINE", W34_REVIEW_REL,
                                W34_REVIEW_PIN[1], W34_REVIEW_SELF_SHA, W34_SURFACE_REL, W34_SURFACE_PIN[1],
                                W34_RECEIPT_REL, "WEEKLY_GENERATED_V2", "W34_RECEIPT_READBACK_PASS")
    for code in (sp_code, sp_rb_code, w34_code, w34_rb_code):
        compile(code, "<planned-child>", "exec")
    sp_new_files = [
        {"rel": SP_MAIN_REL, "mode": "0o644", "nlink": 1, "bytes": 251038, "sha256": "be39d51810c060da3502fa4db4d85ac654ce76f6242177dfb9ca3f86b93680e3"},
        {"rel": SP_BIB_REL, "mode": "0o644", "nlink": 1, "bytes": 28702, "sha256": "cc3917cb5f8532de75270bcad7dfa9928acf6a39fb98a8d39effb3d6b4679080"},
        {"rel": SP_STYLE_REL, "mode": "0o644", "nlink": 1, "bytes": STYLE_TEMPLATE_PIN[0], "sha256": STYLE_TEMPLATE_PIN[1]},
        {"rel": SP_ARCHIVE_REL, "mode": "0o644", "nlink": 1, "bytes": SP_INPUT_PIN[0], "sha256": SP_INPUT_PIN[1]},
        {"rel": SP_RECEIPT_REL, "mode": "0o644", "nlink": 1, "nonempty": True, "json_object": True, "bytes": None, "sha256": None},
    ]
    w34_new_files = [
        {"rel": W34_MAIN_REL, "mode": "0o664", "nlink": 1, "bytes": 54260, "sha256": "72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19"},
        {"rel": W34_BIB_REL, "mode": "0o664", "nlink": 1, "bytes": 12701, "sha256": "c5bdc3f950a73001dd55750541810bb380f009e28c7acd23a513c84919dcab46"},
        {"rel": W34_STYLE_REL, "mode": "0o664", "nlink": 1, "bytes": STYLE_TEMPLATE_PIN[0], "sha256": STYLE_TEMPLATE_PIN[1]},
        {"rel": W34_ARCHIVE_REL, "mode": "0o664", "nlink": 1, "bytes": W34_INPUT_PIN[0], "sha256": W34_INPUT_PIN[1]},
        {"rel": W34_RECEIPT_REL, "mode": "0o664", "nlink": 1, "nonempty": True, "json_object": True, "bytes": None, "sha256": None},
        {"rel": W34_SUBJECT_REL, "mode": "0o664", "nlink": 1, "nonempty": True, "json_object": True, "bytes": None, "sha256": None,
         "json_fixed_fields": {"schema_version": "2.0-rc1", "check_id": "SUBJECT_ENTITY_PROPERTY_BINDING",
                               "status": "PASS", "issue_id": "2026-W34"},
         "json_count_array": {"count_field": "cited_discovery_count", "array_field": "bindings", "min_count": 1}},
    ]
    sp_new_dirs = [{"rel": "surveys", "mode": "0o775"},
                   {"rel": "surveys/special", "mode": "0o775"},
                   {"rel": SP_SURVEY_ROOT, "mode": "0o775"}]
    w34_new_dirs = [{"rel": "surveys/weekly", "mode": "0o775"},
                    {"rel": W34_SURVEY_ROOT, "mode": "0o775"},
                    {"rel": f"{W34_DIR}/publication/v2/quality", "mode": "0o775"}]
    sp_out_spec = {
        "keys": ["issue_id", "source_root", "survey_root", "source_manifest", "main_tex", "bibliography", "style"],
        "fixed": {"issue_id": "SP-efficient-llm-2026", "source_root": SP_DIR, "survey_root": SP_SURVEY_ROOT,
                  "source_manifest": SP_RECEIPT_REL, "main_tex": SP_MAIN_REL,
                  "bibliography": SP_BIB_REL, "style": SP_STYLE_REL},
        "types": {"issue_id": "str", "source_root": "str", "survey_root": "str", "source_manifest": "str",
                  "main_tex": "str", "bibliography": "str", "style": "str"},
    }
    w34_out_spec = {
        "keys": ["issue_id", "source_root", "survey_root", "source_manifest", "main_tex", "bibliography",
                 "style", "subject_result", "identifier_tokens"],
        "fixed": {"issue_id": "2026-W34", "source_root": W34_DIR, "survey_root": W34_SURVEY_ROOT,
                  "source_manifest": W34_RECEIPT_REL, "main_tex": W34_MAIN_REL,
                  "bibliography": W34_BIB_REL, "style": W34_STYLE_REL, "subject_result": W34_SUBJECT_REL},
        "types": {"issue_id": "str", "source_root": "str", "survey_root": "str", "source_manifest": "str",
                  "main_tex": "str", "bibliography": "str", "style": "str", "subject_result": "str",
                  "identifier_tokens": "list[str]"},
        "list_rules": {"identifier_tokens": {"min_items": 1, "max_items": 8, "unique": True,
                                             "first": "2026-W34", "all_nonempty_str": True}},
    }
    def rb_spec(status_out, issue, route, review_rel, review_file_sha, review_self_sha, surface_rel, surface_sha, receipt_rel):
        fixed = {"status": status_out, "issue_id": issue, "route": route, "receipt_status": "ESTABLISHED",
                 "receipt_path": receipt_rel, "review_path": review_rel,
                 "review_file_sha256": review_file_sha, "review_self_sha256": review_self_sha,
                 "review_decision": "PASS", "review_status": "PASSED", "surface_path": surface_rel,
                 "surface_sha256": surface_sha, "authored_refs_count": 2}
        return {
            "keys": ["status", "issue_id", "route", "receipt_status", "receipt_path", "receipt_file_sha256",
                     "receipt_sha256", "review_path", "review_file_sha256", "review_self_sha256",
                     "review_decision", "review_status", "surface_path", "surface_sha256",
                     "accepted_refs_count", "authored_refs_count", "outputs"],
            "fixed": fixed, "types": {"accepted_refs_count": "int", "authored_refs_count": "int",
                                      "receipt_file_sha256": "hex64", "receipt_sha256": "hex64",
                                      "review_file_sha256": "hex64", "review_self_sha256": "hex64",
                                      "outputs": "outputs_map"},
            "int_min": {"accepted_refs_count": 1, "authored_refs_count": 2},
            "output_paths": {"primary": (SP_MAIN_REL if issue == "SP-efficient-llm-2026" else W34_MAIN_REL),
                             "bibliography": (SP_BIB_REL if issue == "SP-efficient-llm-2026" else W34_BIB_REL),
                             "style": (SP_STYLE_REL if issue == "SP-efficient-llm-2026" else W34_STYLE_REL)},
        }
    sp_rb_binding = {"receipt_rel": SP_RECEIPT_REL, "review_rel": SP_REVIEW_REL,
                     "review_file_sha256": SP_REVIEW_PIN[1], "review_self_sha256": SP_REVIEW_SELF_SHA,
                     "surface_rel": SP_SURFACE_REL, "surface_sha256": SP_SURFACE_PIN[1],
                     "output_rels": {"primary": SP_MAIN_REL, "bibliography": SP_BIB_REL, "style": SP_STYLE_REL}}
    w34_rb_binding = {"receipt_rel": W34_RECEIPT_REL, "review_rel": W34_REVIEW_REL,
                      "review_file_sha256": W34_REVIEW_PIN[1], "review_self_sha256": W34_REVIEW_SELF_SHA,
                      "surface_rel": W34_SURFACE_REL, "surface_sha256": W34_SURFACE_PIN[1],
                      "output_rels": {"primary": W34_MAIN_REL, "bibliography": W34_BIB_REL, "style": W34_STYLE_REL}}
    def raw(base):
        return {"marker": f"raw-marker-{base}.json", "stdout": f"{base}.stdout.log",
                "stderr": f"{base}.stderr.log", "supervision": f"{base}-supervision.json",
                "failure": f"{base}-failure.json", "data": f"{base}-DATA.json",
                "real": f"{base}-REAL.json", "post": f"{base}-post.json"}
    steps = [
        {
            "key": "SP_SOURCE", "kind": "full_source", "issue_id": "SP-efficient-llm-2026",
            "raw_files": raw("SP-source"), "command": cmd(sp_code),
            "stdout_spec": sp_out_spec, "readback_binding": None,
            "expected_new_files": sp_new_files, "expected_new_dirs": sp_new_dirs,
            "allowed_existing_dir_metadata_change": [f"{SP_DIR}/publication/v2"],
            "required_absent_paths": [x["rel"] for x in sp_new_files] + [x["rel"] for x in sp_new_dirs],
            "required_present_paths": [SP_INPUT_REL, SP_REVIEW_REL, SP_SURFACE_REL],
            "expected_count_delta": {"files": 5, "dirs": 3},
            "expected_effect": "Longform full source: 5 files all 0o644; new dirs surveys, surveys/special, surveys/special/efficient-llm-2026 all 0o775; existing SP publication/v2 metadata may change.",
        },
        {
            "key": "SP_RECEIPT_READBACK", "kind": "receipt_readback", "issue_id": "SP-efficient-llm-2026",
            "raw_files": raw("SP-receipt-readback"), "command": cmd(sp_rb_code),
            "stdout_spec": rb_spec("SP_RECEIPT_READBACK_PASS", "SP-efficient-llm-2026", "LONGFORM_GENERATED_V1",
                                   SP_REVIEW_REL, SP_REVIEW_PIN[1], SP_REVIEW_SELF_SHA,
                                   SP_SURFACE_REL, SP_SURFACE_PIN[1], SP_RECEIPT_REL),
            "readback_binding": sp_rb_binding,
            "expected_new_files": [], "expected_new_dirs": [],
            "allowed_existing_dir_metadata_change": [],
            "required_absent_paths": [],
            "required_present_paths": [SP_RECEIPT_REL, SP_REVIEW_REL, SP_SURFACE_REL] + [x["rel"] for x in sp_new_files],
            "expected_count_delta": {"files": 0, "dirs": 0},
            "expected_effect": "SP strict review reload + Longform validate_receipt; no writes.",
        },
        {
            "key": "W34_SOURCE", "kind": "full_source", "issue_id": "2026-W34",
            "raw_files": raw("W34-source"), "command": cmd(w34_code),
            "stdout_spec": w34_out_spec, "readback_binding": None,
            "expected_new_files": w34_new_files, "expected_new_dirs": w34_new_dirs,
            "allowed_existing_dir_metadata_change": ["surveys", f"{W34_DIR}/publication/v2"],
            "required_absent_paths": [x["rel"] for x in w34_new_files] + [x["rel"] for x in w34_new_dirs],
            "required_present_paths": [W34_INPUT_REL, W34_REVIEW_REL, W34_SURFACE_REL],
            "expected_count_delta": {"files": 6, "dirs": 3},
            "expected_effect": "Weekly full source: 6 files all 0o664; new dirs surveys/weekly, surveys/weekly/2026-W34, sources/2026-W34/publication/v2/quality all 0o775; existing surveys (from SP) and W34 publication/v2 metadata/nlink may change.",
        },
        {
            "key": "W34_RECEIPT_READBACK", "kind": "receipt_readback", "issue_id": "2026-W34",
            "raw_files": raw("W34-receipt-readback"), "command": cmd(w34_rb_code),
            "stdout_spec": rb_spec("W34_RECEIPT_READBACK_PASS", "2026-W34", "WEEKLY_GENERATED_V2",
                                   W34_REVIEW_REL, W34_REVIEW_PIN[1], W34_REVIEW_SELF_SHA,
                                   W34_SURFACE_REL, W34_SURFACE_PIN[1], W34_RECEIPT_REL),
            "readback_binding": w34_rb_binding,
            "expected_new_files": [], "expected_new_dirs": [],
            "allowed_existing_dir_metadata_change": [],
            "required_absent_paths": [],
            "required_present_paths": [W34_RECEIPT_REL, W34_REVIEW_REL, W34_SURFACE_REL] + [x["rel"] for x in w34_new_files],
            "expected_count_delta": {"files": 0, "dirs": 0},
            "expected_effect": "W34 explicit strict review reload + Weekly validate_receipt; no writes.",
        },
    ]
    return steps


def verify_supervisor_blocks():
    if not SUPERVISOR_SCRIPT.is_file() or SUPERVISOR_SCRIPT.is_symlink():
        raise RuntimeError("source_supervisor.py missing")
    data = SUPERVISOR_SCRIPT.read_bytes()
    text = data.decode()
    tree = ast.parse(text)
    lines = text.splitlines()
    found = {}
    forbidden = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            if node.name in V5_BLOCK_PINS:
                found[node.name] = s256("\n".join(lines[node.lineno - 1:node.end_lineno]).encode())
            if node.name in ("cmd_plan", "cmd_data_preflight", "cmd_smoke", "cmd_execute",
                             "execute_plan", "verify_route_post", "verify_sp_data"):
                forbidden.append(node.name)
    if found != V5_BLOCK_PINS:
        raise RuntimeError(f"supervisor pinned v5 blocks mismatch: {found}")
    if forbidden:
        raise RuntimeError(f"forbidden old runner/helper functions present: {sorted(forbidden)}")
    return {"path": str(SUPERVISOR_SCRIPT.relative_to(WS)), "bytes": len(data), "sha256": s256(data),
            "v5_source": V5_SOURCE, "helper_source": HELPER_SOURCE, "v5_blocks": V5_BLOCK_PINS,
            "old_runner_functions_absent": True}


def verified_baseline_for_plan():
    bw_b = BASELINE_WARM.read_bytes()
    if (len(bw_b), s256(bw_b)) != BASELINE_WARM_PIN:
        raise RuntimeError("baseline-warm pin mismatch")
    bw = strict_json(bw_b, "baseline-warm")
    if bw.get("status") != "BASELINE_WARM_PASS" or bw.get("reviews_installed_already_no_reinstall") is not True or bw.get("old_outputs_absent") is not True or bw.get("source_author_unchanged") is not True:
        raise RuntimeError("baseline-warm status/fields mismatch")
    pw = bw["postwarm_baseline"]["worktree"]
    pg = bw["postwarm_baseline"]["git"]
    if (pw.get("count"), pw.get("dir_count"), pw.get("total_bytes"), pw.get("inventory_sha256"), pw.get("content_digest"), pw.get("dirs_digest"), pw.get("nodes_meta_digest")) != (BASE_WT["files"], BASE_WT["dirs"], BASE_WT["total_bytes"], BASE_WT["inventory_sha256"], BASE_WT["content_digest"], BASE_WT["dirs_digest"], BASE_WT["nodes_meta_digest"]):
        raise RuntimeError("baseline-warm worktree pins mismatch")
    if (pg.get("count"), pg.get("dir_count"), pg.get("total_bytes"), pg.get("inventory_sha256"), pg.get("content_digest"), pg.get("dirs_digest"), pg.get("nodes_meta_digest"), pg.get("index_sha256"), pg.get("index_bytes"), pg.get("index_mode")) != (BASE_GIT["files"], BASE_GIT["dirs"], BASE_GIT["total_bytes"], BASE_GIT["inventory_sha256"], BASE_GIT["content_digest"], BASE_GIT["dirs_digest"], BASE_GIT["nodes_meta_digest"], BASE_GIT["index_sha256"], BASE_GIT["index_bytes"], BASE_GIT["index_mode"]):
        raise RuntimeError("baseline-warm git pins mismatch")
    ac = bw.get("author_verification", {}).get("commit", {})
    if ac.get("head") != HEAD or ac.get("parent") != PARENT or ac.get("tree") != TREE:
        raise RuntimeError("baseline-warm commit pins mismatch")
    ae = bw.get("author_verification", {}).get("expected782", {})
    if ae.get("sha256") != EXP782_PIN[1] or ae.get("bytes") != EXP782_PIN[0]:
        raise RuntimeError("baseline-warm expected782 pin mismatch")
    wt, git, base = verify_baseline_full()
    sp_rv = validate_installed_review(COPY / SP_REVIEW_REL, "SP-efficient-llm-2026", "LONGFORM_SPECIAL", SP_SURFACE_REL, SP_SURFACE_PIN, SP_REVIEW_PIN, SP_REVIEW_SELF_SHA)
    w34_rv = validate_installed_review(COPY / W34_REVIEW_REL, "2026-W34", "WEEKLY_MAGAZINE", W34_SURFACE_REL, W34_SURFACE_PIN, W34_REVIEW_PIN, W34_REVIEW_SELF_SHA)
    initial_absent = [SP_MAIN_REL, SP_BIB_REL, SP_STYLE_REL, SP_ARCHIVE_REL, SP_RECEIPT_REL, "surveys", "surveys/special", SP_SURVEY_ROOT, W34_MAIN_REL, W34_BIB_REL, W34_STYLE_REL, W34_ARCHIVE_REL, W34_RECEIPT_REL, W34_SUBJECT_REL, "surveys/weekly", W34_SURVEY_ROOT, f"{W34_DIR}/publication/v2/quality"]
    present_early = [r for r in initial_absent if os.path.lexists(COPY / r)]
    if present_early:
        raise RuntimeError(f"expected absent initial paths present: {present_early}")
    facts = inspect_static_source_facts()
    return wt, git, base, {"baseline_warm": {"rel": str(BASELINE_WARM.relative_to(WS)), "bytes": len(bw_b), "sha256": s256(bw_b)}, "reviews_installed": {"sp": sp_rv, "w34": w34_rv}, "initial_absent_verified": True, "static_source_facts": facts}

def build_plan():
    if PLAN_PATH.exists():
        raise RuntimeError("plan.json already exists")
    if not BASELINE_WARM.exists():
        raise RuntimeError("baseline-warm missing")
    wt, git, base, extra = verified_baseline_for_plan()
    sup = verify_supervisor_blocks()
    steps = make_steps()
    preserved = {
        "sp_review": {"rel": SP_REVIEW_REL, "bytes": SP_REVIEW_PIN[0], "sha256": SP_REVIEW_PIN[1], "mode": SP_REVIEW_PIN[2]},
        "w34_review": {"rel": W34_REVIEW_REL, "bytes": W34_REVIEW_PIN[0], "sha256": W34_REVIEW_PIN[1], "mode": W34_REVIEW_PIN[2]},
        "sp_surface": {"rel": SP_SURFACE_REL, "bytes": SP_SURFACE_PIN[0], "sha256": SP_SURFACE_PIN[1], "mode": SP_SURFACE_PIN[2]},
        "w34_surface": {"rel": W34_SURFACE_REL, "bytes": W34_SURFACE_PIN[0], "sha256": W34_SURFACE_PIN[1], "mode": W34_SURFACE_PIN[2]},
        "sp_input": {"rel": SP_INPUT_REL, "bytes": SP_INPUT_PIN[0], "sha256": SP_INPUT_PIN[1], "mode": SP_INPUT_PIN[2]},
        "w34_input": {"rel": W34_INPUT_REL, "bytes": W34_INPUT_PIN[0], "sha256": W34_INPUT_PIN[1], "mode": W34_INPUT_PIN[2]},
        "style_template": {"rel": STYLE_TEMPLATE_REL, "bytes": STYLE_TEMPLATE_PIN[0], "sha256": STYLE_TEMPLATE_PIN[1], "mode": STYLE_TEMPLATE_PIN[2]},
        "git_only_inventory": {"rel": GIT_ONLY_REL, "bytes": GIT_ONLY_PIN[0], "sha256": GIT_ONLY_PIN[1]},
    }
    for rel, pin in STATE_PINS.items():
        preserved[rel] = {"rel": rel, "bytes": pin[0], "sha256": pin[1], "mode": pin[2]}
    plan = {
        "schema": PLAN_SCHEMA,
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH",
        "operation": OPERATION, "scope": SCOPE,
        "paths": {"candidate_work": str(COPY), "source_operation": str(SOOP),
                  "packet": str(PACKET), "plan": str(PLAN_PATH.relative_to(WS)),
                  "baseline_warm": str(BASELINE_WARM.relative_to(WS)),
                  "sp_review": str(COPY / SP_REVIEW_REL), "w34_review": str(COPY / W34_REVIEW_REL),
                  "sp_surface": str(COPY / SP_SURFACE_REL), "w34_surface": str(COPY / W34_SURFACE_REL),
                  "sp_input": str(COPY / SP_INPUT_REL), "w34_input": str(COPY / W34_INPUT_REL)},
        "controller": {"path": str(PLANNER_SCRIPT.relative_to(WS)), "bytes": PLANNER_SCRIPT.stat().st_size,
                       "sha256": s256_file(PLANNER_SCRIPT)},
        "supervisor": sup,
        "baseline_worktree": BASE_WT, "baseline_git": BASE_GIT,
        "tool_epoch": {"head": HEAD, "parent": PARENT, "tree": TREE,
                       "expected782": {"path": EXP782_REL, "bytes": EXP782_PIN[0], "sha256": EXP782_PIN[1]},
                       "style_template": {"rel": STYLE_TEMPLATE_REL, "bytes": STYLE_TEMPLATE_PIN[0],
                                          "sha256": STYLE_TEMPLATE_PIN[1]},
                       "renderers": {"longform_generated": SCRIPT_PINS[SP_GENERATED_SCRIPT],
                                     "weekly_derivation": SCRIPT_PINS[W34_DERIVATION_SCRIPT]}},
        "baseline_context": {
            "baseline_warm": extra["baseline_warm"],
            "reviews_installed": extra["reviews_installed"],
            "initial_absent_verified": True,
            "baseline_checks": base,
        },
        "review_bindings": {
            "sp": {"review_rel": SP_REVIEW_REL, "review_bytes": SP_REVIEW_PIN[0],
                   "review_file_sha256": SP_REVIEW_PIN[1], "review_self_sha256": SP_REVIEW_SELF_SHA,
                   "reviewed_surface_rel": SP_SURFACE_REL, "reviewed_surface_sha256": SP_SURFACE_PIN[1],
                   "issue_id": "SP-efficient-llm-2026", "publication_profile": "LONGFORM_SPECIAL"},
            "w34": {"review_rel": W34_REVIEW_REL, "review_bytes": W34_REVIEW_PIN[0],
                    "review_file_sha256": W34_REVIEW_PIN[1], "review_self_sha256": W34_REVIEW_SELF_SHA,
                    "reviewed_surface_rel": W34_SURFACE_REL, "reviewed_surface_sha256": W34_SURFACE_PIN[1],
                    "issue_id": "2026-W34", "publication_profile": "WEEKLY_MAGAZINE"},
        },
        "preserved_pins": preserved,
        "derived_source_facts": extra["static_source_facts"],
        "steps": steps,
        "step_order": [s["key"] for s in steps],
        "execution_contract": {
            "order": ["SP_SOURCE", "SP_RECEIPT_READBACK", "W34_SOURCE", "W34_RECEIPT_READBACK"],
            "per_step_sequence": ["DATA check against exact previous verified post", "exclusive marker",
                                  "REAL preflight against same exact previous post", "child python3 -B -c cwd exact candidate",
                                  "post delta/DB/stdout/review-bind check", "record exact next post"],
            "child_form": "python3 -B -c <code>; cwd exactly candidate-work; no shell",
            "independent_timeouts": {"per_child_timeout_sec": 1200, "term_grace_sec": 5, "child_umask": "0o002"},
            "owned_child_process_group": True,
            "pure_stdlib_runner_supervision": "pinned v5 run_supervised blocks copied from reviewed sp-operation-v2 supervisor",
            "no_retry": True, "no_cleanup": True, "preserve_partial_outputs": True,
            "exclusive_raw_files_per_step": True,
            "current_code_no_patches": True, "existing_authority_only": True,
            "no_pdf_or_state_transition": True,
            "data_real_checks_chained_from_exact_previous_post": True,
        },
        "run_paths": {"run_dir_parent": str(SOOP), "run_dir_prefix": "run-", "expected_run_dir_name": OPERATION,
                      "scratch_path": f"/tmp/opencode/reader-layout-real-source-{OPERATION}", "fresh_only": True},
        "marker_and_raw": {"exclusive_markers": [s["raw_files"]["marker"] for s in steps],
                           "raw_files": [s["raw_files"] for s in steps],
                           "refusals": "source-operation/refusals/refusal-<stage>-<stamp>.json",
                           "partials_preserved": True, "cleanup_allowed": False, "retry_allowed": False},
        "confirmation": {
            "required_before_execute": True, "schema_version": CONFIRM_SCHEMA, "status": "PENDING",
            "required_fields": {
                "schema_version": CONFIRM_SCHEMA, "verdict": "PASS",
                "independent_of_author_and_implementer": True,
                "plan_sha256": "<sha256 plan.json>", "supervisor_sha256": sup["sha256"],
                "baseline_worktree_inventory_sha256": BASE_WT["inventory_sha256"],
                "baseline_git_inventory_sha256": BASE_GIT["inventory_sha256"],
                "approved_scope": SCOPE, "approved_operation": OPERATION,
                "confirmed_utc": "<UTC ending Z>",
            },
        },
        "boundary": "Prepared only; no confirmation file, marker, child, project import/writer, or execution. Pending independent review/confirmation and root dispatch.",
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
            "plan_bytes": len(data), "plan_sha256": s256(data),
            "planner_sha256": s256_file(PLANNER_SCRIPT), "supervisor_sha256": sup["sha256"],
            "step_order": [s["key"] for s in steps],
            "sp_full_additions": {"files": len(steps[0]["expected_new_files"]), "dirs": len(steps[0]["expected_new_dirs"]),
                                  "modes": sorted({r["mode"] for r in steps[0]["expected_new_files"]})},
            "w34_full_additions": {"files": len(steps[2]["expected_new_files"]), "dirs": len(steps[2]["expected_new_dirs"]),
                                   "modes": sorted({r["mode"] for r in steps[2]["expected_new_files"]})}}


def executor_self_check():
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    sc = pathlib.Path(f"/tmp/opencode/reader-source-r3-source-preflight-{stamp}")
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
        "spec=importlib.util.spec_from_file_location('source_supervisor_selfcheck',sys.argv[1])\n"
        "mod=importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(mod)\n"
        "print(json.dumps(mod.verify_own_v5_blocks(),sort_keys=True))\n"
    )
    cmd = ["python3", "-B", "-c", code, str(SUPERVISOR_SCRIPT)]
    proc = subprocess.run(cmd, cwd=str(sc), env=env, capture_output=True, text=True, timeout=60, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"source supervisor self-check failed rc={proc.returncode} {proc.stderr[:300]!r}")
    res = json.loads(proc.stdout.strip())
    if not res.get("v5_blocks_verified") or not res.get("old_runner_functions_absent"):
        raise RuntimeError(f"source supervisor self-check invalid: {res}")
    if any(os.listdir(sc / d) for d in ("iso-home", "iso-tmp", "iso-xdg")):
        raise RuntimeError("self-check isolated dirs not empty")
    if any(p.name == "__pycache__" or p.suffix == ".pyc" for p in CODE_DIR.rglob("*")):
        raise RuntimeError("self-check wrote bytecode")
    return {"method": "isolated python3 -B importlib load of source_supervisor.py + verify_own_v5_blocks(); no project import/writer/marker/child",
            "command": cmd, "cwd": str(sc), "returncode": proc.returncode,
            "stdout_bytes": len(proc.stdout.encode()), "stdout_sha256": s256(proc.stdout.encode()),
            "stderr_bytes": len(proc.stderr.encode()), "result": res, "passed": True}


def data_preflight():
    if DATA_PATH.exists():
        raise RuntimeError("data-preflight-source.json already exists")
    plan_b = PLAN_PATH.read_bytes()
    plan = strict_json(plan_b, "plan")
    if plan.get("schema") != PLAN_SCHEMA or plan.get("operation") != OPERATION or plan.get("scope") != SCOPE:
        raise RuntimeError("plan identity/schema mismatch")
    plan_sha = s256(plan_b)
    sup = verify_supervisor_blocks()
    if plan.get("controller", {}).get("sha256") != s256_file(PLANNER_SCRIPT):
        raise RuntimeError("plan controller pin mismatch")
    if plan.get("supervisor", {}).get("sha256") != sup["sha256"]:
        raise RuntimeError("plan supervisor pin mismatch")
    if plan.get("baseline_worktree") != BASE_WT or plan.get("baseline_git") != BASE_GIT:
        raise RuntimeError("plan baseline pins mismatch")
    wt, git, base, extra = verified_baseline_for_plan()
    spb = plan.get("review_bindings", {}).get("sp", {})
    w34b = plan.get("review_bindings", {}).get("w34", {})
    if (spb.get("review_file_sha256") != SP_REVIEW_PIN[1] or spb.get("review_self_sha256") != SP_REVIEW_SELF_SHA
            or w34b.get("review_file_sha256") != W34_REVIEW_PIN[1] or w34b.get("review_self_sha256") != W34_REVIEW_SELF_SHA):
        raise RuntimeError("plan review bindings mismatch (file/self domains)")
    # ensure plan steps compile and match expected pins/code structure
    steps = plan.get("steps", [])
    if [s.get("key") for s in steps] != ["SP_SOURCE", "SP_RECEIPT_READBACK", "W34_SOURCE", "W34_RECEIPT_READBACK"]:
        raise RuntimeError("plan step order mismatch")
    step_summaries = []
    for s in steps:
        cmd = s.get("command", {})
        code = cmd.get("code", "")
        if not isinstance(code, str) or cmd.get("argv") != ["python3", "-B", "-c", code] or cmd.get("cwd") != str(COPY):
            raise RuntimeError(f"step command form mismatch {s.get('key')}")
        if cmd.get("code_sha256") != s256(code.encode()):
            raise RuntimeError(f"step code pin mismatch {s.get('key')}")
        if cmd.get("timeout_sec") != 1200 or cmd.get("term_grace_sec") != 5 or cmd.get("child_umask") != "0o002":
            raise RuntimeError(f"step timeout/umask mismatch {s.get('key')}")
        compile(code, f"<plan-{s['key']}>", "exec")
        if cmd.get("env_template") != ENV_TEMPLATE:
            raise RuntimeError(f"step env template mismatch {s.get('key')}")
        # static review-validator calls present in readback code
        if s["kind"] == "receipt_readback":
            if "load_and_validate_reader_surface_semantic_review" not in code or "validate_receipt(" not in code:
                raise RuntimeError(f"readback code missing validator/review bind {s['key']}")
            rb = s.get("readback_binding", {})
            if not (rb.get("review_file_sha256") in (SP_REVIEW_PIN[1], W34_REVIEW_PIN[1])
                    and rb.get("review_self_sha256") in (SP_REVIEW_SELF_SHA, W34_REVIEW_SELF_SHA)
                    and rb.get("review_file_sha256") != rb.get("review_self_sha256")):
                raise RuntimeError(f"readback binding review file/self pins missing {s['key']}")
        for p in s.get("required_absent_paths", []):
            if os.path.lexists(COPY / p):
                raise RuntimeError(f"plan required-absent path present: {p}")
        step_summaries.append({
            "key": s["key"], "kind": s["kind"], "expected_new_files": s["expected_new_files"],
            "expected_new_dirs": s["expected_new_dirs"],
            "allowed_existing_dir_metadata_change": s["allowed_existing_dir_metadata_change"],
            "stdout_spec": s["stdout_spec"], "count_delta": s["expected_count_delta"],
            "command": {"argv_prefix": ["python3", "-B", "-c"], "code_sha256": cmd["code_sha256"],
                        "cwd": cmd["cwd"], "timeout_sec": 1200, "term_grace_sec": 5, "child_umask": "0o002"},
        })
    # no run artifacts/markers/confirmation yet
    for name in ("run-source-01", "refusals", "confirmation.json", "independent-confirmation.json"):
        if os.path.lexists(SOOP / name):
            raise RuntimeError(f"unexpected existing artifact {name}")
    if os.path.lexists(plan["run_paths"]["scratch_path"]):
        raise RuntimeError("expected scratch path already exists")
    esc = executor_self_check()
    post_wt, post_git, _ = walk(COPY, True), walk(COPY / ".git", False), None
    if post_wt != wt or post_git != git:
        raise RuntimeError("copy changed during source DATA preflight")
    out = {
        "schema": DATA_SCHEMA,
        "status": "DATA_PREFLIGHT_PASS",
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "plan_path": str(PLAN_PATH.relative_to(WS)), "plan_sha256": plan_sha,
        "planner_sha256": s256_file(PLANNER_SCRIPT), "supervisor_sha256": sup["sha256"],
        "copy": str(COPY),
        "baseline_worktree": BASE_WT, "baseline_git": BASE_GIT,
        "baseline_checks": base,
        "reviews_installed": extra["reviews_installed"],
        "baseline_warm": extra["baseline_warm"],
        "static_source_facts": extra["static_source_facts"],
        "executor_self_check": esc,
        "step_summaries": step_summaries,
        "data_real_chain": "Each step supervisor-run DATA and REAL preflights must equal exact previous verified post; initial baseline pinned here.",
        "markers_created": [], "children_launched": [], "project_imports": [], "network": False,
        "real_writer_executed": False,
        "copy_unchanged_after_data_preflight": True,
        "git_unchanged_after_data_preflight": True,
        "pre_post_hashes": {"worktree_inventory_sha256": post_wt["inventory_sha256"],
                            "worktree_content_digest": post_wt["content_digest"],
                            "worktree_nodes_meta_digest": post_wt["nodes_meta_digest"],
                            "git_inventory_sha256": post_git["inventory_sha256"],
                            "git_content_digest": post_git["content_digest"],
                            "index_sha256": s256_file(COPY / ".git/index")},
        "boundary": "Source sequence DATA preflight only; no project import/execution, marker, child, writer, or confirmation; plan pending independent confirmation and root dispatch.",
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
            "bytes": len(data), "sha256": s256(data), "plan_sha256": plan_sha,
            "executor_self_check_passed": esc["passed"], "markers_created": [],
            "children_launched": [], "project_imports": [], "real_writer_executed": False}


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
        print(json.dumps({"status": "STOP_UNEXPECTED_ERROR", "error": f"{type(exc).__name__}: {exc}",
                          "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
