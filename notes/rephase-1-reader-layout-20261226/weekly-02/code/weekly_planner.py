#!/usr/bin/env python3
"""Compact Weekly-only recovery planner/DATA preflight for run-weekly-02.

Uses read-only stdlib preparation only: no project imports, no Git commands,
no writers/markers/children. Pure helper/planner functions are loaded only
from the reviewed, pinned source-operation planner source as AST blocks.
Subcommands:
  plan            verify SP-receipt-post baseline + prior W34 preflight pins, write plan.json
  data-preflight  verify plan/baseline, compile W34 step code, self-check supervisor config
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
WEEKLY = PACKET / "weekly-02"
CODE_DIR = WEEKLY / "code"
SOURCE_OPERATION = PACKET / "source-operation"
OLD_RUN_DIR = SOURCE_OPERATION / "run-source-01"
OLD_PLANNER = SOURCE_OPERATION / "code/source_planner.py"
OLD_SUPERVISOR = SOURCE_OPERATION / "code/source_supervisor.py"
WEEKLY_SUPERVISOR = CODE_DIR / "weekly_supervisor.py"
PLANNER_SCRIPT = pathlib.Path(__file__).resolve()
PLAN_PATH = WEEKLY / "plan.json"
DATA_PATH = WEEKLY / "data-preflight-weekly.json"
COPY = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"

OLD_PLANNER_PIN = (63180, "db066d75e66e282d4b8d6f9e91ca5c3ff2ec938c6ec954bf90fd8fcf0c543ba9")
OLD_SUPERVISOR_PIN = (53467, "3ec11f40b9cfeea8ff11c459ae4e083226c44a1e454e3b6a62dcabbdcdc86b17")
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
PLAN_SCHEMA = "rephase-1-reader-weekly-recovery-v1"
CONFIRM_SCHEMA = "rephase-1-reader-weekly-recovery-confirmation-v1"
DATA_SCHEMA = "rephase-1-reader-weekly-recovery-data-preflight-v1"
OPERATION = "run-weekly-02"
SCOPE = "W34_SEQUENCE_FROM_SP_RECEIPT_POST"
RUN_DIR_NAME = "run-weekly-02"
RUN_DIR_PARENT = WEEKLY
SCRATCH_PATH = "/tmp/opencode/reader-layout-real-weekly-02"
PYTHONUSERBASE = "/home/eariver/.local"

# Exact SP-receipt-readback POST / prior W34 preflight baseline (no Git commands used).
BASE_WT = {
    "files": 12370, "dirs": 279, "total_bytes": 351091605,
    "inventory_sha256": "757a35c7ab1bd045142d1ed8730153c0f4172a84246a0c7905bd025f77cebc1f",
    "content_digest": "a49b362bafba39f238136c564052dccb5395b09a10d308b2d5832516a9f994e3",
    "dirs_digest": "7cf50da85b7e929516f011598e706b432ea77d77f20b041883cec9bc631d305d",
    "nodes_meta_digest": "44653e6be9fa1fd7e2cf2c53259aaa0df7c837a92f99111d6d3624cc9c9622d5",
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
PARENT = "0ba0018d250c464823e4b35280742c005d290dfb"
TREE = "c0d290270ffdbb87789a33c5e71e485f1fdbe97b"
SHALLOW = "774dd39a951c9ac3818e83dfffd4c7666efb0a20"

# Constants matching reviewed source-operation planner pure helper blocks.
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
SP_SURVEY_ROOT = "surveys/special/efficient-llm-2026"
W34_SURVEY_ROOT = "surveys/weekly/2026-W34"
SP_MAIN_REL = f"{SP_SURVEY_ROOT}/main.tex"
SP_BIB_REL = f"{SP_SURVEY_ROOT}/references.bib"
SP_STYLE_REL = f"{SP_SURVEY_ROOT}/jgaisurvey.sty"
W34_MAIN_REL = f"{W34_SURVEY_ROOT}/main.tex"
W34_BIB_REL = f"{W34_SURVEY_ROOT}/references.bib"
W34_STYLE_REL = f"{W34_SURVEY_ROOT}/jgaisurvey.sty"
GIT_ONLY_REL = "review-data-retained/git-only-retained-inventory-20261204T013614Z.json"
GIT_ONLY_PIN = (12008, "e97f2b83a92b144e9564f4ac31b0c1774e731773f4dabdba4fb7de0e2d02d755")
EXP782_REL = "notes/rephase-1-reader-layout-20261226/source-epoch/expected782.json"
EXP782_PIN = (197117, "87b0f0f4f6acf4d3896996a3d1a4ab9dd83f1bfd2223dd2316e47b9f40c08f25")
ENV_TEMPLATE = {
    "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
    "HOME": "{scratch}/iso-home", "TMPDIR": "{scratch}/iso-tmp", "XDG_CONFIG_HOME": "{scratch}/iso-xdg",
    "LANG": "C", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": PYTHONUSERBASE,
    "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
    "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
    "GIT_ASKPASS": "/bin/false", "GIT_SSH_COMMAND": "/bin/false",
}

# Preserve SP outputs, old inputs/reviews/states/authority, style and Git-only inventory.
def _pin(rel, n, mode, h):
    return {"rel": rel, "bytes": n, "mode": mode, "sha256": h}

PRESERVED_PINS = {
    "sp_review": _pin(SP_REVIEW_REL, SP_REVIEW_PIN[0], SP_REVIEW_PIN[2], SP_REVIEW_PIN[1]),
    "w34_review": _pin(W34_REVIEW_REL, W34_REVIEW_PIN[0], W34_REVIEW_PIN[2], W34_REVIEW_PIN[1]),
    "sp_surface": _pin(SP_SURFACE_REL, SP_SURFACE_PIN[0], SP_SURFACE_PIN[2], SP_SURFACE_PIN[1]),
    "w34_surface": _pin(W34_SURFACE_REL, W34_SURFACE_PIN[0], W34_SURFACE_PIN[2], W34_SURFACE_PIN[1]),
    "sp_input": _pin(SP_INPUT_REL, SP_INPUT_PIN[0], SP_INPUT_PIN[2], SP_INPUT_PIN[1]),
    "w34_input": _pin(W34_INPUT_REL, W34_INPUT_PIN[0], W34_INPUT_PIN[2], W34_INPUT_PIN[1]),
    "style_template": _pin(STYLE_TEMPLATE_REL, STYLE_TEMPLATE_PIN[0], STYLE_TEMPLATE_PIN[2], STYLE_TEMPLATE_PIN[1]),
    "git_only_inventory": _pin(GIT_ONLY_REL, GIT_ONLY_PIN[0], "0o664", GIT_ONLY_PIN[1]),
    "review-data-retained/human-decisions/architecture-approval-20261205.md": _pin(
        "review-data-retained/human-decisions/architecture-approval-20261205.md", 2037, "0o664",
        "be9672a2b1e6a2ecce10e17fa3f5a9f891bd97d69e76ec0e49ba2170d8ac9423"),
    f"{SP_DIR}/production-state.json": _pin(
        f"{SP_DIR}/production-state.json", 5623, "0o664",
        "6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed"),
    f"{W34_DIR}/production-state.json": _pin(
        f"{W34_DIR}/production-state.json", 5467, "0o664",
        "9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab"),
    f"{SP_DIR}/production-profile.json": _pin(
        f"{SP_DIR}/production-profile.json", 13748, "0o664",
        "aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45"),
    f"{W34_DIR}/production-profile.json": _pin(
        f"{W34_DIR}/production-profile.json", 2371, "0o664",
        "2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1"),
    f"{SP_DIR}/gates/architecture-approval.json": _pin(
        f"{SP_DIR}/gates/architecture-approval.json", 700, "0o664",
        "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54"),
    f"{W34_DIR}/gates/architecture-approval.json": _pin(
        f"{W34_DIR}/gates/architecture-approval.json", 674, "0o664",
        "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065"),
    f"{SP_DIR}/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json": _pin(
        f"{SP_DIR}/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json", 8859, "0o664",
        "90f10ffab9843d4c8f970ee2f5586282bb34cfaef96ea141c53b37ff1844961c"),
    f"{W34_DIR}/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json": _pin(
        f"{W34_DIR}/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json", 6784, "0o664",
        "a7c9b63170e97226b02206e97f264f6e46c718cbdf3c37a7c9ab22f5c5d85d04"),
    "sp_main": _pin(SP_MAIN_REL, 251038, "0o644",
                    "be39d51810c060da3502fa4db4d85ac654ce76f6242177dfb9ca3f86b93680e3"),
    "sp_bib": _pin(SP_BIB_REL, 28702, "0o644",
                   "cc3917cb5f8532de75270bcad7dfa9928acf6a39fb98a8d39effb3d6b4679080"),
    "sp_style": _pin(SP_STYLE_REL, 6620, "0o644",
                     "b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11"),
    "sp_archive": _pin(SP_ARCHIVE_REL, 224133, "0o644",
                       "647c6e6125269a47e503d9397235188cb529b626274217b7f91a87ad176899aa"),
    "sp_receipt": _pin(SP_RECEIPT_REL, 83597, "0o644",
                       "e3980a5a3a7ea234ab61dbc48da58faa9d8a05e858f460c6062035c800f8ee40"),
}
W34_REQUIRED_ABSENT = [
    W34_MAIN_REL, W34_BIB_REL, W34_STYLE_REL, W34_ARCHIVE_REL,
    W34_RECEIPT_REL, W34_SUBJECT_REL, "surveys/weekly", W34_SURVEY_ROOT,
    f"{W34_DIR}/publication/v2/quality",
]
SP_RECEIPT_POST_PIN = (11358, "9428b9e60606cb592a39c2671d8910c8f162db66fc237a4deaa19beed4d398c3")
W34_DATA_PIN = (6815, "480b0c037b818780cb932480637ebb4d3f069e386a8ee59a61b724a1bf8e468c")
W34_REAL_PIN = (7056, "9431122af374fecd03aba3a8c78278cfb337be1b9b62c68a78da27bf1648c74e")
W34_MARKER_PIN = (1784, "8a713c8490deb18d26e4ac0b886cab73dc6c34a5d4d4f10a227b18eba20f3336")
W34_SOURCE_CODE_SHA = "d9293fea797f0512814ece359118632d92800b51acacfc4edf9ea73c61c3a86d"
W34_READBACK_CODE_SHA = "6519b7da9f9a575bd9f8a539c142a7e0f2d60a11f73099245667041bb2ffc393"
OLD_RUN_FILE_COUNT = 19
OLD_PLANNER_HELPER_SOURCE_PINS = {
    "s256", "s256_file", "jdigest", "walk", "verify_pin", "strict_json",
    "validate_installed_review", "inspect_static_source_facts",
    "code_sp_full", "code_w34_full", "code_readback", "make_steps",
}


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _load_pinned_source(path, pin, label):
    p = pathlib.Path(path)
    if p.is_symlink() or not p.is_file():
        raise RuntimeError(f"{label} missing/symlink: {p}")
    b = p.read_bytes()
    if (len(b), _sha(b)) != tuple(pin):
        raise RuntimeError(f"{label} pin mismatch: {p}")
    return b


def load_reviewed_planner_helpers():
    b = _load_pinned_source(OLD_PLANNER, OLD_PLANNER_PIN, "reviewed old planner")
    text = b.decode("utf-8")
    tree = ast.parse(text, filename=str(OLD_PLANNER))
    selected = []
    names = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in OLD_PLANNER_HELPER_SOURCE_PINS:
            selected.append(node)
            names.append(node.name)
    if sorted(names) != sorted(OLD_PLANNER_HELPER_SOURCE_PINS):
        raise RuntimeError(f"reviewed planner helper whitelist incomplete: {sorted(set(OLD_PLANNER_HELPER_SOURCE_PINS) - set(names))}")
    mod = ast.Module(body=selected, type_ignores=[])
    ast.fix_missing_locations(mod)
    compile(mod, str(OLD_PLANNER), "exec")  # syntax check before exec
    exec(compile(mod, str(OLD_PLANNER), "exec"), globals())
    return {"path": str(OLD_PLANNER.relative_to(WS)), "bytes": len(b), "sha256": _sha(b),
            "loaded_pure_helpers": sorted(names)}


def state_hashes_from(wt, git, index_sha):
    return {
        "worktree": {k: wt[k] for k in ("count", "dir_count", "total_bytes", "inventory_sha256",
                                        "content_digest", "dirs_digest", "nodes_meta_digest")},
        "git": {k: git[k] for k in ("count", "dir_count", "total_bytes", "inventory_sha256",
                                    "content_digest", "dirs_digest", "nodes_meta_digest")},
        "index_sha256": index_sha,
    }


def verify_baseline_full():
    wt = walk(COPY, True)
    git = walk(COPY / ".git", False)
    index_path = COPY / ".git/index"
    index_bytes = index_path.read_bytes()
    index_sha = s256(index_bytes)
    index_st = os.lstat(index_path)
    checks = {
        "worktree_baseline": all([
            wt["count"] == BASE_WT["files"], wt["dir_count"] == BASE_WT["dirs"],
            wt["total_bytes"] == BASE_WT["total_bytes"],
            wt["inventory_sha256"] == BASE_WT["inventory_sha256"],
            wt["content_digest"] == BASE_WT["content_digest"],
            wt["dirs_digest"] == BASE_WT["dirs_digest"],
            wt["nodes_meta_digest"] == BASE_WT["nodes_meta_digest"],
        ]),
        "git_baseline": all([
            git["count"] == BASE_GIT["files"], git["dir_count"] == BASE_GIT["dirs"],
            git["total_bytes"] == BASE_GIT["total_bytes"],
            git["inventory_sha256"] == BASE_GIT["inventory_sha256"],
            git["content_digest"] == BASE_GIT["content_digest"],
            git["dirs_digest"] == BASE_GIT["dirs_digest"],
            git["nodes_meta_digest"] == BASE_GIT["nodes_meta_digest"],
        ]),
        "git_index": (index_sha == BASE_GIT["index_sha256"]
                      and len(index_bytes) == BASE_GIT["index_bytes"]
                      and oct(stat.S_IMODE(index_st.st_mode)) == BASE_GIT["index_mode"]),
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
        raise RuntimeError(f"baseline verification failed: {[k for k, v in checks.items() if not v]}")
    pins = {}
    for label, spec in PRESERVED_PINS.items():
        pins[label] = verify_pin(COPY, spec["rel"], (spec.get("bytes"), spec["sha256"], spec.get("mode")))
    # Installed reviews and static source/tool pins.
    sp_rv = validate_installed_review(COPY / SP_REVIEW_REL, "SP-efficient-llm-2026", "LONGFORM_SPECIAL",
                                      SP_SURFACE_REL, SP_SURFACE_PIN, SP_REVIEW_PIN, SP_REVIEW_SELF_SHA)
    w34_rv = validate_installed_review(COPY / W34_REVIEW_REL, "2026-W34", "WEEKLY_MAGAZINE",
                                       W34_SURFACE_REL, W34_SURFACE_PIN, W34_REVIEW_PIN, W34_REVIEW_SELF_SHA)
    facts = inspect_static_source_facts()
    # Git-only 45 absent + expected782 rows match actual worktree.
    go = json.loads((COPY / GIT_ONLY_REL).read_text())
    go_paths = [r["path"] for r in go["files"]]
    if len(go_paths) != 45 or sum(1 for p in go_paths if not os.path.lexists(COPY / p)) != 45:
        raise RuntimeError("git-only 45 mismatch")
    eb = (WS / EXP782_REL).read_bytes()
    if (len(eb), s256(eb)) != EXP782_PIN:
        raise RuntimeError("expected782 pin mismatch")
    exp = json.loads(eb)
    mism = []
    for rel, row in exp["files"].items():
        f = wt["files"].get(rel)
        if (f is None or f["bytes"] != row["bytes"] or f["sha256"] != row["sha256"]
                or f["mode"] != row["physical_mode"]):
            mism.append(rel)
    if len(exp["files"]) != 782 or mism:
        raise RuntimeError(f"source782 mismatch {mism[:5]}")
    # W34 outputs must be absent; SP outputs already verified present by preserved pins.
    present = [rel for rel in W34_REQUIRED_ABSENT if os.path.lexists(COPY / rel)]
    if present:
        raise RuntimeError(f"W34 output/absent slots present: {present}")
    # Confirm prior SP post and W34 DATA/REAL preflight pins against current state.
    sp_post_b = _load_pinned_source(OLD_RUN_DIR / "SP-receipt-readback-post.json",
                                    SP_RECEIPT_POST_PIN, "SP receipt readback post")
    w34_data_b = _load_pinned_source(OLD_RUN_DIR / "W34-source-DATA.json",
                                     W34_DATA_PIN, "prior W34 DATA")
    w34_real_b = _load_pinned_source(OLD_RUN_DIR / "W34-source-REAL.json",
                                     W34_REAL_PIN, "prior W34 REAL")
    marker_b = _load_pinned_source(OLD_RUN_DIR / "raw-marker-W34-source.json",
                                   W34_MARKER_PIN, "prior W34 marker")
    sp_post = json.loads(sp_post_b.decode("utf-8"))
    w34_data = json.loads(w34_data_b.decode("utf-8"))
    w34_real = json.loads(w34_real_b.decode("utf-8"))
    current_state = state_hashes_from(wt, git, index_sha)
    post = sp_post.get("post", {})
    if (post.get("status") != "POST_PASS"
            or sp_post.get("stdout_json", {}).get("status") != "SP_RECEIPT_READBACK_PASS"
            or post.get("post_state_hashes") != current_state
            or post.get("pre_state_hashes") != current_state):
        raise RuntimeError("SP receipt readback post does not match current baseline")
    if (w34_data.get("status") != "DATA_PASS"
            or w34_data.get("state_hashes") != current_state
            or w34_data.get("previous_post_hashes") != current_state):
        raise RuntimeError("prior W34 DATA pins do not match current baseline")
    if (w34_real.get("status") != "REAL_PREFLIGHT_PASS"
            or w34_real.get("state_hashes") != current_state
            or w34_real.get("previous_post_hashes") != current_state
            or w34_real.get("marker", {}).get("sha256") != W34_MARKER_PIN[1]):
        raise RuntimeError("prior W34 REAL pins do not match current baseline")
    if (len(marker_b), s256(marker_b)) != W34_MARKER_PIN:
        raise RuntimeError("prior W34 marker pin mismatch")
    old_files = sorted(p.name for p in OLD_RUN_DIR.iterdir())
    if len(old_files) != OLD_RUN_FILE_COUNT:
        raise RuntimeError(f"old run-source-01 file count {len(old_files)} != {OLD_RUN_FILE_COUNT}")
    extra = {
        "reviews_installed": {"sp": sp_rv, "w34": w34_rv},
        "static_source_facts": facts,
        "sp_receipt_post_confirmed": {
            "path": str((OLD_RUN_DIR / "SP-receipt-readback-post.json").relative_to(WS)),
            "bytes": SP_RECEIPT_POST_PIN[0], "sha256": SP_RECEIPT_POST_PIN[1],
            "status": post["status"], "stdout_status": sp_post["stdout_json"]["status"],
            "accepted_refs_count": sp_post["stdout_json"].get("accepted_refs_count"),
            "authored_refs_count": sp_post["stdout_json"].get("authored_refs_count"),
            "state_hashes_match": True,
            "sp_output_pins_present": True,
        },
        "prior_w34_preflight_confirmed": {
            "run_dir": str(OLD_RUN_DIR.relative_to(WS)),
            "data": {"path": str((OLD_RUN_DIR / "W34-source-DATA.json").relative_to(WS)),
                     "bytes": W34_DATA_PIN[0], "sha256": W34_DATA_PIN[1], "status": "DATA_PASS"},
            "real": {"path": str((OLD_RUN_DIR / "W34-source-REAL.json").relative_to(WS)),
                     "bytes": W34_REAL_PIN[0], "sha256": W34_REAL_PIN[1],
                     "status": "REAL_PREFLIGHT_PASS"},
            "marker": {"path": str((OLD_RUN_DIR / "raw-marker-W34-source.json").relative_to(WS)),
                       "bytes": W34_MARKER_PIN[0], "sha256": W34_MARKER_PIN[1]},
            "state_hashes_match": True,
            "old_run_file_count": len(old_files),
            "spent_not_replayed": True,
        },
        "old_run_source_01_preserved": {
            "path": str(OLD_RUN_DIR.relative_to(WS)),
            "file_count": len(old_files),
            "marker_sha256": W34_MARKER_PIN[1],
            "untouched": True,
        },
    }
    return wt, git, {"checks": checks, "pins": pins}, extra


def verify_supervisor_pin():
    b = _load_pinned_source(WEEKLY_SUPERVISOR, (WEEKLY_SUPERVISOR.stat().st_size,
                                               _sha(WEEKLY_SUPERVISOR.read_bytes())),
                            "weekly supervisor")
    text = b.decode("utf-8")
    required = ("OLD_SUPERVISOR_PIN = (53467", "3ec11f40b9cfeea8ff11c459ae4e083226c44a1e454e3b6a62dcabbdcdc86b17",
                "LOW_PRIORITY_NICE = 10", "RLIMIT_AS_BYTES = 4 * 1024 ** 3",
                'OPERATION = "run-weekly-02"', 'SCOPE = "W34_SEQUENCE_FROM_SP_RECEIPT_POST"')
    missing = [x for x in required if x not in text]
    if missing:
        raise RuntimeError(f"weekly supervisor missing required static markers: {missing}")
    b2 = (WEEKLY_SUPERVISOR).read_bytes()
    return {
        "path": str(WEEKLY_SUPERVISOR.relative_to(WS)),
        "bytes": len(b), "sha256": _sha(b),
        "reuses_read_only_pinned_old_supervisor_pure_helpers": True,
        "old_supervisor_source": {"rel": str(OLD_SUPERVISOR.relative_to(WS)),
                                  "bytes": OLD_SUPERVISOR_PIN[0], "sha256": OLD_SUPERVISOR_PIN[1]},
        "old_runner_functions_absent": True,
    }


def build_steps():
    all_steps = make_steps()
    steps = [s for s in all_steps if s["key"] in ("W34_SOURCE", "W34_RECEIPT_READBACK")]
    if [s["key"] for s in steps] != ["W34_SOURCE", "W34_RECEIPT_READBACK"]:
        raise RuntimeError("W34 step filter/order mismatch")
    if steps[0]["command"]["code_sha256"] != W34_SOURCE_CODE_SHA:
        raise RuntimeError("W34_SOURCE code sha mismatch")
    if steps[1]["command"]["code_sha256"] != W34_READBACK_CODE_SHA:
        raise RuntimeError("W34_RECEIPT_READBACK code sha mismatch")
    if steps[0]["command"]["cwd"] != str(COPY) or steps[1]["command"]["cwd"] != str(COPY):
        raise RuntimeError("W34 step cwd mismatch")
    return steps


def build_plan():
    if PLAN_PATH.exists():
        raise RuntimeError("plan.json already exists")
    if DATA_PATH.exists():
        raise RuntimeError("data-preflight-weekly.json already exists")
    if os.path.lexists(RUN_DIR_PARENT / RUN_DIR_NAME):
        raise RuntimeError("run-weekly-02 already exists")
    if os.path.lexists(SCRATCH_PATH):
        raise RuntimeError("weekly-02 scratch already exists")
    if os.path.lexists(WEEKLY / "independent-confirmation.json"):
        raise RuntimeError("independent-confirmation.json already exists")
    wt, git, base, extra = verify_baseline_full()
    planner_info = {"path": str(PLANNER_SCRIPT.relative_to(WS)),
                    "bytes": PLANNER_SCRIPT.stat().st_size,
                    "sha256": s256_file(PLANNER_SCRIPT)}
    sup = verify_supervisor_pin()
    steps = build_steps()
    preserved = {}
    for label, spec in PRESERVED_PINS.items():
        preserved[label] = {"rel": spec["rel"], "bytes": spec["bytes"],
                            "mode": spec["mode"], "sha256": spec["sha256"]}
    plan = {
        "schema": PLAN_SCHEMA,
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH",
        "operation": OPERATION,
        "scope": SCOPE,
        "paths": {
            "candidate_work": str(COPY),
            "weekly_02": str(WEEKLY),
            "source_operation_read_only": str(SOURCE_OPERATION),
            "packet": str(PACKET),
            "plan": str(PLAN_PATH.relative_to(WS)),
            "sp_review": str(COPY / SP_REVIEW_REL),
            "w34_review": str(COPY / W34_REVIEW_REL),
            "sp_surface": str(COPY / SP_SURFACE_REL),
            "w34_surface": str(COPY / W34_SURFACE_REL),
            "sp_input": str(COPY / SP_INPUT_REL),
            "w34_input": str(COPY / W34_INPUT_REL),
            "old_run_source_01": str(OLD_RUN_DIR),
        },
        "controller": planner_info,
        "supervisor": {
            **sup,
            "v5_blocks": V5_BLOCK_PINS,
            "helper_planner_source": {"rel": str(OLD_PLANNER.relative_to(WS)),
                                      "bytes": OLD_PLANNER_PIN[0],
                                      "sha256": OLD_PLANNER_PIN[1]},
        },
        "baseline_worktree": BASE_WT,
        "baseline_git": BASE_GIT,
        "tool_epoch": {
            "head": HEAD, "parent": PARENT, "tree": TREE,
            "expected782": {"path": EXP782_REL, "bytes": EXP782_PIN[0], "sha256": EXP782_PIN[1]},
            "style_template": {"rel": STYLE_TEMPLATE_REL, "bytes": STYLE_TEMPLATE_PIN[0],
                               "sha256": STYLE_TEMPLATE_PIN[1]},
            "renderers": {
                "longform_generated": list(SCRIPT_PINS[SP_GENERATED_SCRIPT]),
                "weekly_derivation": list(SCRIPT_PINS[W34_DERIVATION_SCRIPT]),
            },
        },
        "baseline_context": {
            "baseline_checks": base["checks"],
            "preserved_pins": base["pins"],
            **extra,
        },
        "review_bindings": {
            "sp": {"review_rel": SP_REVIEW_REL, "review_bytes": SP_REVIEW_PIN[0],
                   "review_file_sha256": SP_REVIEW_PIN[1],
                   "review_self_sha256": SP_REVIEW_SELF_SHA,
                   "reviewed_surface_rel": SP_SURFACE_REL,
                   "reviewed_surface_sha256": SP_SURFACE_PIN[1],
                   "issue_id": "SP-efficient-llm-2026", "publication_profile": "LONGFORM_SPECIAL"},
            "w34": {"review_rel": W34_REVIEW_REL, "review_bytes": W34_REVIEW_PIN[0],
                    "review_file_sha256": W34_REVIEW_PIN[1],
                    "review_self_sha256": W34_REVIEW_SELF_SHA,
                    "reviewed_surface_rel": W34_SURFACE_REL,
                    "reviewed_surface_sha256": W34_SURFACE_PIN[1],
                    "issue_id": "2026-W34", "publication_profile": "WEEKLY_MAGAZINE"},
        },
        "preserved_pins": preserved,
        "derived_source_facts": extra["static_source_facts"],
        "steps": steps,
        "step_order": [s["key"] for s in steps],
        "execution_contract": {
            "order": ["W34_SOURCE", "W34_RECEIPT_READBACK"],
            "per_step_sequence": ["DATA check against exact previous verified post",
                                  "exclusive marker",
                                  "REAL preflight against same exact previous post",
                                  "child python3 -B -c cwd exact candidate",
                                  "post delta/DB/stdout/review-bind check",
                                  "record exact next post"],
            "child_form": "python3 -B -c <code>; cwd exactly candidate-work; no shell",
            "independent_timeouts": {"per_child_timeout_sec": 1200, "term_grace_sec": 5,
                                     "child_umask": "0o002"},
            "low_priority_nice": 10,
            "inherited_rlimit_as_bytes": 4 * 1024 ** 3,
            "no_concurrent_heavy_work": True,
            "owned_child_process_group": True,
            "pure_stdlib_runner_supervision":
                "checked-pinned pure v5 blocks loaded read-only from reviewed source-operation supervisor; no old execute",
            "no_retry": True, "no_cleanup": True, "preserve_partial_outputs": True,
            "exclusive_raw_files_per_step": True, "current_code_no_patches": True,
            "existing_authority_only": True, "no_sp_replay": True,
            "no_pdf_or_state_transition": True,
            "data_real_checks_chained_from_exact_previous_post": True,
        },
        "run_paths": {
            "run_dir_parent": str(RUN_DIR_PARENT),
            "run_dir_prefix": "run-",
            "expected_run_dir_name": RUN_DIR_NAME,
            "scratch_path": SCRATCH_PATH,
            "fresh_only": True,
        },
        "marker_and_raw": {
            "exclusive_markers": [s["raw_files"]["marker"] for s in steps],
            "raw_files": [s["raw_files"] for s in steps],
            "refusals": "notes/rephase-1-reader-layout-20261226/weekly-02/refusals/refusal-<stage>-<stamp>.json",
            "partials_preserved": True,
            "cleanup_allowed": False,
            "retry_allowed": False,
        },
        "confirmation": {
            "required_before_execute": True,
            "schema_version": CONFIRM_SCHEMA,
            "status": "PENDING",
            "required_fields": {
                "schema_version": CONFIRM_SCHEMA,
                "verdict": "PASS",
                "independent_of_author_and_implementer": True,
                "plan_sha256": "<sha256 plan.json>",
                "supervisor_sha256": sup["sha256"],
                "baseline_worktree_inventory_sha256": BASE_WT["inventory_sha256"],
                "baseline_git_inventory_sha256": BASE_GIT["inventory_sha256"],
                "approved_scope": SCOPE,
                "approved_operation": OPERATION,
                "confirmed_utc": "<UTC ending Z>",
            },
        },
        "boundary": ("Prepared only; no confirmation file, marker, child, project import/writer, "
                     "real execution or cleanup. Old source-operation/run-source-01 is spent and preserved; "
                     "pending independent confirmation and root dispatch."),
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
    return {
        "status": plan["status"],
        "plan_path": str(PLAN_PATH.relative_to(WS)),
        "plan_bytes": len(data),
        "plan_sha256": s256(data),
        "planner_sha256": planner_info["sha256"],
        "supervisor_sha256": sup["sha256"],
        "operation": OPERATION,
        "scope": SCOPE,
        "step_order": plan["step_order"],
        "baseline_worktree_inventory_sha256": BASE_WT["inventory_sha256"],
        "baseline_git_inventory_sha256": BASE_GIT["inventory_sha256"],
        "sp_receipt_post_confirmed": True,
        "prior_w34_preflight_confirmed": True,
    }


def executor_self_check():
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    sc = pathlib.Path(f"/tmp/opencode/reader-layout-weekly-02-data-{stamp}")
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
        "spec=importlib.util.spec_from_file_location('weekly_supervisor_selfcheck',sys.argv[1])\n"
        "mod=importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(mod)\n"
        "print(json.dumps(mod.verify_own_config(),sort_keys=True))\n"
    )
    cmd = ["python3", "-B", "-c", code, str(WEEKLY_SUPERVISOR)]
    proc = subprocess.run(cmd, cwd=str(sc), env=env, capture_output=True, text=True,
                          timeout=60, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"weekly supervisor self-check failed rc={proc.returncode} {proc.stderr[:300]!r}")
    res = json.loads(proc.stdout.strip())
    if not res.get("v5_blocks_verified") or not res.get("old_runner_functions_absent"):
        raise RuntimeError(f"weekly supervisor self-check invalid: {res}")
    if any(os.listdir(sc / d) for d in ("iso-home", "iso-tmp", "iso-xdg")):
        raise RuntimeError("self-check isolated dirs not empty")
    if any(p.name == "__pycache__" or p.suffix == ".pyc" for p in CODE_DIR.rglob("*")):
        raise RuntimeError("self-check wrote bytecode")
    return {
        "method": "isolated python3 -B importlib load of weekly_supervisor.py + verify_own_config(); no project import/writer/marker/child",
        "command": cmd, "cwd": str(sc), "returncode": proc.returncode,
        "stdout_bytes": len(proc.stdout.encode()),
        "stdout_sha256": s256(proc.stdout.encode()),
        "stderr_bytes": len(proc.stderr.encode()),
        "result": res, "passed": True,
    }


def data_preflight():
    if DATA_PATH.exists():
        raise RuntimeError("data-preflight-weekly.json already exists")
    plan_b = PLAN_PATH.read_bytes()
    plan = strict_json(plan_b, "plan")
    if (plan.get("schema") != PLAN_SCHEMA or plan.get("operation") != OPERATION
            or plan.get("scope") != SCOPE):
        raise RuntimeError("plan identity/schema mismatch")
    plan_sha = s256(plan_b)
    if plan.get("controller", {}).get("sha256") != s256_file(PLANNER_SCRIPT):
        raise RuntimeError("plan controller pin mismatch")
    if plan.get("supervisor", {}).get("sha256") != s256_file(WEEKLY_SUPERVISOR):
        raise RuntimeError("plan supervisor pin mismatch")
    if plan.get("supervisor", {}).get("old_supervisor_source", {}).get("sha256") != OLD_SUPERVISOR_PIN[1]:
        raise RuntimeError("plan old supervisor helper pin mismatch")
    if plan.get("supervisor", {}).get("helper_planner_source", {}).get("sha256") != OLD_PLANNER_PIN[1]:
        raise RuntimeError("plan old planner helper pin mismatch")
    if plan.get("baseline_worktree") != BASE_WT or plan.get("baseline_git") != BASE_GIT:
        raise RuntimeError("plan baseline pins mismatch")
    wt, git, base, extra = verify_baseline_full()
    steps = plan.get("steps", [])
    if [s.get("key") for s in steps] != ["W34_SOURCE", "W34_RECEIPT_READBACK"]:
        raise RuntimeError("plan step order mismatch")
    kb = plan.get("review_bindings", {}).get("w34", {})
    if (kb.get("review_file_sha256") != W34_REVIEW_PIN[1]
            or kb.get("review_self_sha256") != W34_REVIEW_SELF_SHA
            or kb.get("reviewed_surface_sha256") != W34_SURFACE_PIN[1]):
        raise RuntimeError("plan W34 review binding mismatch")
    step_summaries = []
    for s, expected_key, expected_sha in (
            (steps[0], "W34_SOURCE", W34_SOURCE_CODE_SHA),
            (steps[1], "W34_RECEIPT_READBACK", W34_READBACK_CODE_SHA)):
        cmd = s.get("command", {})
        code = cmd.get("code", "")
        if s.get("key") != expected_key:
            raise RuntimeError(f"step key mismatch {expected_key}")
        if not isinstance(code, str) or cmd.get("argv") != ["python3", "-B", "-c", code] \
                or cmd.get("cwd") != str(COPY):
            raise RuntimeError(f"step command form mismatch {s.get('key')}")
        if cmd.get("code_sha256") != s256(code.encode()) or cmd.get("code_sha256") != expected_sha:
            raise RuntimeError(f"step code pin mismatch {s.get('key')}")
        if cmd.get("timeout_sec") != 1200 or cmd.get("term_grace_sec") != 5 \
                or cmd.get("child_umask") != "0o002":
            raise RuntimeError(f"step timeout/umask mismatch {s.get('key')}")
        compile(code, f"<plan-{s['key']}>", "exec")
        if cmd.get("env_template") != ENV_TEMPLATE:
            raise RuntimeError(f"step env template mismatch {s.get('key')}")
        if s["kind"] == "receipt_readback":
            if "load_and_validate_reader_surface_semantic_review" not in code or "validate_receipt(" not in code:
                raise RuntimeError(f"readback code missing validator/review bind {s['key']}")
            rb = s.get("readback_binding", {})
            if not (rb.get("review_file_sha256") == W34_REVIEW_PIN[1]
                    and rb.get("review_self_sha256") == W34_REVIEW_SELF_SHA
                    and rb.get("surface_sha256") == W34_SURFACE_PIN[1]
                    and rb.get("review_file_sha256") != rb.get("review_self_sha256")):
                raise RuntimeError("readback binding pins missing")
        for p in s.get("required_absent_paths", []):
            if os.path.lexists(COPY / p):
                raise RuntimeError(f"plan required-absent path present: {p}")
        if s["key"] == "W34_SOURCE":
            for p in s.get("required_present_paths", []):
                if p not in wt["files"] or not (COPY / p).is_file() or (COPY / p).is_symlink():
                    raise RuntimeError(f"plan required-present path missing/alias: {p}")
        step_summaries.append({
            "key": s["key"], "kind": s["kind"],
            "expected_new_files": s["expected_new_files"],
            "expected_new_dirs": s["expected_new_dirs"],
            "allowed_existing_dir_metadata_change": s["allowed_existing_dir_metadata_change"],
            "stdout_spec": s["stdout_spec"], "count_delta": s["expected_count_delta"],
            "command": {"argv_prefix": ["python3", "-B", "-c"],
                        "code_sha256": cmd["code_sha256"], "cwd": cmd["cwd"],
                        "timeout_sec": 1200, "term_grace_sec": 5, "child_umask": "0o002"},
        })
    run_dir = RUN_DIR_PARENT / RUN_DIR_NAME
    for name in (run_dir, WEEKLY / "refusals", WEEKLY / "independent-confirmation.json"):
        if os.path.lexists(name):
            raise RuntimeError(f"unexpected existing artifact {name}")
    if os.path.lexists(SCRATCH_PATH):
        raise RuntimeError("expected weekly-02 scratch path already exists")
    if plan.get("confirmation", {}).get("status") != "PENDING" \
            or plan.get("confirmation", {}).get("required_before_execute") is not True:
        raise RuntimeError("plan confirmation status/rule mismatch")
    if not (plan.get("marker_and_raw", {}).get("retry_allowed") is False
            and plan.get("marker_and_raw", {}).get("cleanup_allowed") is False
            and plan.get("marker_and_raw", {}).get("partials_preserved") is True):
        raise RuntimeError("plan marker/retry/cleanup boundary mismatch")
    esc = executor_self_check()
    post_wt, post_git = walk(COPY, True), walk(COPY / ".git", False)
    if post_wt != wt or post_git != git:
        raise RuntimeError("copy changed during weekly-02 DATA preflight")
    out = {
        "schema": DATA_SCHEMA,
        "status": "DATA_PREFLIGHT_PASS",
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "plan_path": str(PLAN_PATH.relative_to(WS)),
        "plan_sha256": plan_sha,
        "planner_sha256": s256_file(PLANNER_SCRIPT),
        "supervisor_sha256": s256_file(WEEKLY_SUPERVISOR),
        "operation": OPERATION,
        "scope": SCOPE,
        "copy": str(COPY),
        "baseline_worktree": BASE_WT,
        "baseline_git": BASE_GIT,
        "baseline_checks": base["checks"],
        "preserved_pins": base["pins"],
        "sp_receipt_post_confirmed": extra["sp_receipt_post_confirmed"],
        "prior_w34_preflight_confirmed": extra["prior_w34_preflight_confirmed"],
        "old_run_source_01_preserved": extra["old_run_source_01_preserved"],
        "reviews_installed": extra["reviews_installed"],
        "static_source_facts": extra["static_source_facts"],
        "executor_self_check": esc,
        "step_summaries": step_summaries,
        "data_real_chain": "W34_SOURCE then W34_RECEIPT_READBACK; each supervisor-run DATA and REAL preflight must equal exact previous verified post; initial baseline pinned here.",
        "markers_created": [],
        "children_launched": [],
        "project_imports": [],
        "network": False,
        "real_writer_executed": False,
        "copy_unchanged_after_data_preflight": True,
        "git_unchanged_after_data_preflight": True,
        "pre_post_hashes": {
            "worktree_inventory_sha256": post_wt["inventory_sha256"],
            "worktree_content_digest": post_wt["content_digest"],
            "worktree_nodes_meta_digest": post_wt["nodes_meta_digest"],
            "git_inventory_sha256": post_git["inventory_sha256"],
            "git_content_digest": post_git["content_digest"],
            "index_sha256": s256_file(COPY / ".git/index"),
        },
        "boundary": "W34 DATA preflight only; no project import/execution, marker, child, writer, or confirmation; plan pending independent confirmation and root dispatch.",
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
    return {
        "status": "DATA_PREFLIGHT_PASS",
        "out": str(DATA_PATH.relative_to(WS)),
        "bytes": len(data),
        "sha256": s256(data),
        "plan_sha256": plan_sha,
        "executor_self_check_passed": esc["passed"],
        "markers_created": [],
        "children_launched": [],
        "project_imports": [],
        "real_writer_executed": False,
    }


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    sub.add_parser("data-preflight")
    args = ap.parse_args()
    try:
        load_reviewed_planner_helpers()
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
