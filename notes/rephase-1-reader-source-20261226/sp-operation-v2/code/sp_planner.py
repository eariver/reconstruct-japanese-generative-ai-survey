#!/usr/bin/env python3
"""Small SP-only planner and DATA preflight on the warmed reader-source-r3 copy.

Stdlib-only, python3 -B. No project imports, no Git commands, no marker/child
creation, no real writer. Subcommands:
  plan            verify baseline and write compact SP-only plan.json
  data-preflight  re-verify baseline/plan/entrypoint + isolated pypdf visibility
                  and write data-preflight-SP.json (no copy writes)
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
TS = "20261225T182841Z"
NEW_COPY = WS / ".rephase-1-editorial-runtime" / f"reader-source-r3-{TS}" / "candidate-work"
SOURCE_COPY = WS / ".rephase-1-editorial-runtime/reader-corrected-20261225T125512Z/candidate-work"
PACKET = WS / "notes/rephase-1-reader-source-20261226"
SPOP = PACKET / "sp-operation-v2"
BASELINE_WARM = SPOP / "baseline-warm.json"
PLAN_PATH = SPOP / "plan.json"
DATA_PREFLIGHT_PATH = SPOP / "data-preflight-SP.json"
CODE_DIR = SPOP / "code"
PLANNER_SCRIPT = pathlib.Path(__file__).resolve()
SUPERVISOR_SCRIPT = CODE_DIR / "sp_supervisor.py"
PACKET_R3 = PACKET / "longform-input-r3.json"
SP_MACHINE = PACKET / "sp-correction-machine.json"
EXP782 = WS / "notes/rephase-1-reader-repair-20261223/source-epoch/expected782.json"
PYTHONUSERBASE = "/home/eariver/.local"
PLAN_SCHEMA = "rephase-1-reader-source-sp-execution-plan-v1"
CONFIRM_SCHEMA = "rephase-1-reader-source-sp-confirmation-v1"
DATA_SCHEMA = "rephase-1-reader-source-sp-data-preflight-v1"

BASELINE_WARM_PIN = (27991, "0a07fe5493824fa8e4b3e2ea8cc1dd36b57b5f40e577e2f2b353d89f4bc8168b")
SP_MACHINE_PIN = (56850, "05890572b0b5529687bb15a932caa9f261cb97beb0ca13af4d68f6af63c608b7")
R3_PACKET_PIN = (224133, "647c6e6125269a47e503d9397235188cb529b626274217b7f91a87ad176899aa", "0o664")
EXP782_PIN = (196567, "23afb2afaefea1dc5aa9b6607659a1548f0f05b8f32919e48a0d227c1902195f")
EXPECTED782_SOURCE_ROWS = 782
# Post-warm worktree/git baseline (from baseline-warm.json, independently recomputable).
BASE_WT = {
    "files": 12362, "dirs": 276, "total_bytes": 350166533,
    "inventory_sha256": "7051f93d79ddbaa15b0806096ca0d4ab1fb49c7c6178a9743e0fdaf9a0e1804c",
    "content_digest": "0a8a70cda024670ec50c48db8243addfeec6c3e88580d101554a0d9ef297f127",
    "dirs_digest": "57d5af99db067553f5a51c4e129ec289d77405202cf4c9f9cc3920dcb53c977e",
    "nodes_meta_digest": "73a472b57b4060a2d525d0a4f712ac247409c31ecf198c7fe8d9fc593d97b5c1",
}
BASE_GIT = {
    "files": 3897, "dirs": 279, "total_bytes": 84020076,
    "inventory_sha256": "9cc84856ae1f58216df37143de07f6f0ce4386caa77580cbbc27a62e5a323652",
    "content_digest": "94353275d297d91270657971e8cf108592fffcccb0af46ff8224ef02e33adbde",
    "dirs_digest": "79eedc342b380c9aaf55a4f9b5f13ee9d596cc0ed9553b2e52f9d517cbca8933",
    "index_sha256": "c2b63385b4c13ead045a8c39839266c5b99cc7ff0ad5af29f6bbd47641eaa580",
    "index_bytes": 2658670, "index_mode": "0o664",
    "prewarm_index_sha256": "afa7d6e64c57c99633839f7fe57095aaf9408682cc98257de90c3e821a488996",
    "prewarm_inventory_sha256": "ace0a84632c9c72eeadbd73a007d295b265ee007d2203acb2b095b68494e1620",
    "prewarm_content_digest": "46cfedb72b27c0d47e50b175c72e1963e383d7fe9c9afa00e149075268beaa90",
}
CONFIG_SHA = "95fe3c283f54b356c02ebcb4964eea02282c239c93d7c7e748f28001fb4d8dc8"
CONFIG_WT_SHA = "bfefdfeb2bf56f4a5282c172fe3a69b4075e13fe3bf3cd54f6611bafa461c276"
SPARSE_SHA = "795e39ab7f7321593ba691bdd23475ee369dd9ca5307d42c7d8e0a60ca5280e0"
GIT_CONFIG_SHA = "596bc2efcb8aad77e29cae72fcff2095e05bed0b857270262b5f7a5d24f12607"
HEAD = "0ba0018d250c464823e4b35280742c005d290dfb"
SHALLOW = "774dd39a951c9ac3818e83dfffd4c7666efb0a20"
REFS = {
    "refs/heads/codex/rephase-candidate-recovery": "b40de600e9ed1f80cb278213ccf17aa5f3cd9de3",
    "refs/heads/special/efficient-llm-2026-work": "004269fbf09510942c0c510ed467c3af1b6651d8",
    "refs/heads/weekly/2026-W34-v2-work": "004269fbf09510942c0c510ed467c3af1b6651d8",
    "refs/remotes/origin/special/efficient-llm-2026-work": "004269fbf09510942c0c510ed467c3af1b6651d8",
    "refs/remotes/origin/weekly/2026-W34-v2-work": "004269fbf09510942c0c510ed467c3af1b6651d8",
}
SP_DIR = "sources/SP-efficient-llm-2026"
SP_R2_INPUT_REL = f"{SP_DIR}/execution/reader-repair/longform-input-r2.json"
SP_R3_INPUT_REL = f"{SP_DIR}/execution/reader-repair/longform-input-r3.json"
SP_SURFACE_REL = f"{SP_DIR}/publication/v2/reader-surface-input-v2.json"
W34_SURFACE_REL = "sources/2026-W34/publication/v2/reader-surface-input-v2.json"
W34_R3_INPUT_REL = "sources/2026-W34/execution/reader-repair/weekly-input-r3.json"
W34_SURFACE_PIN = (101135, "f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a", "0o664")
W34_R3_PIN = (103352, "e4c8d970c12f4f5684da86967fd17b2af3521c0fc66739601b3c97b5039266e6", "0o664")
SP_R2_PIN = (223592, "0947cf7ede5b067d9e74e1ad54e3e6b819564ed26b1041862451f48b54f95af8", "0o664")
SP_OLD_SURFACE_PIN = (256255, "a475848ba0828a1d2398ed03889148390891b52a3fd7783e2415cbfb2be0b3b0", "0o644")
SP_SURFACE_PIN = (256796, "28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411", "0o644")
STATE_AND_KEY_PINS = {
    "sources/2026-W34/production-state.json": (5467, "9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab", "0o664"),
    "sources/SP-efficient-llm-2026/production-state.json": (5623, "6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed", "0o664"),
    "sources/2026-W34/production-profile.json": (None, "2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1", None),
    "sources/SP-efficient-llm-2026/production-profile.json": (None, "aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45", None),
    "sources/2026-W34/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json": (6784, "a7c9b63170e97226b02206e97f264f6e46c718cbdf3c37a7c9ab22f5c5d85d04", "0o664"),
    "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json": (8859, "90f10ffab9843d4c8f970ee2f5586282bb34cfaef96ea141c53b37ff1844961c", "0o664"),
    "sources/2026-W34/gates/architecture-approval.json": (674, "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065", "0o664"),
    "sources/SP-efficient-llm-2026/gates/architecture-approval.json": (700, "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54", "0o664"),
    "review-data-retained/human-decisions/architecture-approval-20261205.md": (2037, "be9672a2b1e6a2ecce10e17fa3f5a9f891bd97d69e76ec0e49ba2170d8ac9423", "0o664"),
}
GIT_ONLY_REL = "review-data-retained/git-only-retained-inventory-20261204T013614Z.json"
GIT_ONLY_PIN = (12008, "e97f2b83a92b144e9564f4ac31b0c1774e731773f4dabdba4fb7de0e2d02d755")
SP_SCRIPT_REL = "scripts/survey_longform_semantic_publication_v2.py"
SP_MOD = "scripts.survey_longform_semantic_publication_v2"
SP_SCRIPT_PIN = (37671, "386f30a558be8366d972738e410dc2bbc38c6bff2738fab46ea3ad50f3ce2a3e", "0o664")
FLAGS = ["--input", "--materialize-surface-only", "--repo-root", "--semantic-review", "--state"]
STDOUT_KEYS = sorted(["issue_id", "structured_surface", "surface_sha256", "status"])
EXPECTED_STDOUT_JSON = {
    "issue_id": "SP-efficient-llm-2026",
    "structured_surface": SP_SURFACE_REL,
    "surface_sha256": SP_SURFACE_PIN[1],
    "status": "SURFACE_MATERIALIZED",
}
V5_SUPERVISOR_REL = "notes/rephase-1-reader-repair-20261223/real-prep-v5/code/real_supervisor_v5.py"
V5_SUPERVISOR_PIN = (92819, "d410ad5a7230ac743b3af52dde8bc74e87edd8ffff30f5abb0f717e66d8f3115")
V5_BLOCKS = {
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


def walk_tree(root, skip_root_git=True):
    root = pathlib.Path(root)
    if root.is_symlink() or not root.is_dir():
        raise RuntimeError(f"invalid inventory root {root}")
    files, dirs, dir_modes, nodes, bad = {}, [], {}, {}, []
    total = 0

    def rec(dp, pref):
        nonlocal total
        for e in sorted(os.scandir(dp), key=lambda x: x.name):
            rel = e.name if not pref else pref + "/" + e.name
            if skip_root_git and not pref and e.name == ".git":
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
                sz = int(st.st_size)
                files[rel] = {"bytes": sz, "sha256": s256_file(pathlib.Path(e.path)),
                              "mode": mode, "nlink": int(st.st_nlink)}
                total += sz
            else:
                bad.append(rel)

    rec(root, "")
    return {
        "files": files, "dirs": sorted(dirs), "dir_modes": dir_modes, "nodes": nodes,
        "bad": bad, "count": len(files), "dir_count": len(dirs), "total_bytes": total,
        "inventory_sha256": jdigest(files),
        "content_digest": jdigest({"files": files, "dirs": sorted(dirs), "dir_modes": dir_modes}),
        "dirs_digest": jdigest(sorted(dirs)),
        "nodes_meta_digest": jdigest(nodes),
    }


def pin_file(path, expected):
    if not path.is_file() or path.is_symlink():
        return {"path": str(path), "present_regular": False, "matches": False}
    st = os.lstat(path)
    b = path.read_bytes()
    n, h, m = expected
    ok = (len(b) == n or n is None) and s256(b) == h and (m is None or oct(stat.S_IMODE(st.st_mode)) == m) and st.st_nlink == 1
    return {"bytes": len(b), "sha256": s256(b), "mode": oct(stat.S_IMODE(st.st_mode)),
            "nlink": st.st_nlink, "matches": ok}


def read_refs_direct():
    gd = NEW_COPY / ".git"
    refs = {}
    rr = gd / "refs"
    for p in sorted(rr.rglob("*")):
        if p.is_file():
            rel = "refs/" + p.relative_to(rr).as_posix()
            v = p.read_text().strip()
            if len(v) != 40 or any(c not in "0123456789abcdef" for c in v):
                raise RuntimeError(f"bad loose ref {rel}")
            refs[rel] = v
    if (gd / "packed-refs").exists():
        raise RuntimeError("unexpected packed-refs present")
    return refs


def verify_git_only_and_structure():
    git_only = read_json_regular(NEW_COPY / GIT_ONLY_REL, "git-only inventory")
    if (len((NEW_COPY / GIT_ONLY_REL).read_bytes()), s256_file(NEW_COPY / GIT_ONLY_REL)) != GIT_ONLY_PIN:
        raise RuntimeError("git-only inventory pin mismatch")
    paths = [r["path"] for r in git_only["files"]]
    if len(paths) != 45 or sum(1 for p in paths if not os.path.lexists(NEW_COPY / p)) != 45:
        raise RuntimeError("git-only 45 absence mismatch")
    gd = NEW_COPY / ".git"
    if os.path.realpath(NEW_COPY) != str(NEW_COPY) or os.path.realpath(gd) != str(gd):
        raise RuntimeError("copy/git realpath mismatch")
    if os.path.lexists(gd / "commondir") or os.path.lexists(gd / "objects/info/alternates") or os.path.lexists(gd / "worktrees"):
        raise RuntimeError("commondir/alternates/worktrees present")
    if (gd / "HEAD").read_text() != HEAD + "\n" or (gd / "shallow").read_text().strip() != SHALLOW:
        raise RuntimeError("HEAD/shallow mismatch")
    if s256_file(gd / "config") != GIT_CONFIG_SHA or s256_file(gd / "config.worktree") != CONFIG_WT_SHA:
        raise RuntimeError("git config pin mismatch")
    if s256_file(gd / "info/sparse-checkout") != SPARSE_SHA:
        raise RuntimeError("sparse-checkout pin mismatch")
    if read_refs_direct() != REFS:
        raise RuntimeError("refs mismatch")
    if os.path.lexists(gd / "index.lock"):
        raise RuntimeError("index.lock present")
    return {"git_only_count": 45, "git_only_sha256": GIT_ONLY_PIN[1], "all_45_absent": True,
            "no_commondir_alternates_worktrees": True, "head_raw": HEAD + "\n", "shallow": SHALLOW,
            "config_sha256": GIT_CONFIG_SHA, "config_worktree_sha256": CONFIG_WT_SHA,
            "sparse_checkout_sha256": SPARSE_SHA, "refs": REFS, "no_index_lock": True}


def inspect_entrypoint():
    data = (NEW_COPY / SP_SCRIPT_REL).read_bytes()
    if len(data) != SP_SCRIPT_PIN[0] or s256(data) != SP_SCRIPT_PIN[1]:
        raise RuntimeError("SP entrypoint script pin mismatch")
    text = data.decode()
    flags = []
    store_true = False
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument" \
                and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
            fl = node.args[0].value
            flags.append(fl)
            if fl == "--materialize-surface-only":
                for kw in node.keywords:
                    if kw.arg == "action" and isinstance(kw.value, ast.Constant) and kw.value.value == "store_true":
                        store_true = True
    if sorted(set(flags)) != FLAGS or not store_true:
        raise RuntimeError(f"SP entrypoint flags mismatch: {sorted(set(flags))} store_true={store_true}")
    needles = ['"publication" / "v2"', "publication_root.mkdir(parents=True, exist_ok=True)",
               "_write_bytes_exclusive(surface_path",
               "os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)",
               "structured_surface", "surface_sha256", "SURFACE_MATERIALIZED"]
    lines = text.splitlines()
    markers = {}
    for n in needles:
        hs = [i + 1 for i, line in enumerate(lines) if n in line]
        if not hs:
            raise RuntimeError(f"SP entrypoint marker missing: {n}")
        markers[n] = hs
    return {
        "script": SP_SCRIPT_REL, "bytes": len(data), "sha256": s256(data), "flags": sorted(set(flags)),
        "materialize_surface_store_true": store_true, "source_markers": markers,
        "stdout_schema": STDOUT_KEYS, "status": "SURFACE_MATERIALIZED",
        "canonical_output": SP_SURFACE_REL,
        "behavior": {
            "post_modes": {"file": "0o644", "dirs": "0o775", "child_umask": "0o002",
                           "source_basis": "_write_bytes_exclusive os.open(...,0o644) under umask 0002; mkdir 0777&~0002=0775"},
            "expected_dirs": [f"{SP_DIR}/publication", f"{SP_DIR}/publication/v2"],
            "expected_output_mode": "0o644",
        },
    }


def verify_baseline_full():
    wt = walk_tree(NEW_COPY, True)
    git = walk_tree(NEW_COPY / ".git", False)
    checks = {
        "worktree_counts_bytes_inventory_content_dirs": (
            wt["count"], wt["dir_count"], wt["total_bytes"], wt["inventory_sha256"],
            wt["content_digest"], wt["dirs_digest"]) == (
            BASE_WT["files"], BASE_WT["dirs"], BASE_WT["total_bytes"],
            BASE_WT["inventory_sha256"], BASE_WT["content_digest"], BASE_WT["dirs_digest"]),
        "worktree_nodes_meta": wt["nodes_meta_digest"] == BASE_WT["nodes_meta_digest"],
        "git_counts_bytes_inventory_content_dirs": (
            git["count"], git["dir_count"], git["total_bytes"], git["inventory_sha256"],
            git["content_digest"], git["dirs_digest"]) == (
            BASE_GIT["files"], BASE_GIT["dirs"], BASE_GIT["total_bytes"],
            BASE_GIT["inventory_sha256"], BASE_GIT["content_digest"], BASE_GIT["dirs_digest"]),
        "git_index_sha_bytes_mode": (
            s256_file(NEW_COPY / ".git/index"), (NEW_COPY / ".git/index").stat().st_size,
            oct(stat.S_IMODE(os.lstat(NEW_COPY / ".git/index").st_mode))) == (
            BASE_GIT["index_sha256"], BASE_GIT["index_bytes"], BASE_GIT["index_mode"]),
        "no_bad_nodes": len(wt["bad"]) == 0 and len(git["bad"]) == 0,
        "all_files_nlink_one": all(r["nlink"] == 1 for r in wt["files"].values())
        and all(r["nlink"] == 1 for r in git["files"].values()),
        "all_dirs_mode_0o775": all(v == "0o775" for v in wt["dir_modes"].values())
        and all(v == "0o775" for v in git["dir_modes"].values()),
        "no_pycache_pyc": not any("__pycache__" in p.split("/") or p.endswith(".pyc") for p in wt["files"]),
    }
    # Pinned specific files and absent/existing expectations.
    specific = {
        "sp_r3_input": pin_file(NEW_COPY / SP_R3_INPUT_REL, R3_PACKET_PIN),
        "weekly_surface": pin_file(NEW_COPY / W34_SURFACE_REL, W34_SURFACE_PIN),
        "weekly_r3_input": pin_file(NEW_COPY / W34_R3_INPUT_REL, W34_R3_PIN),
        "sp_script": pin_file(NEW_COPY / SP_SCRIPT_REL, SP_SCRIPT_PIN),
    }
    for rel, pin in STATE_AND_KEY_PINS.items():
        specific[rel] = pin_file(NEW_COPY / rel, pin)
    checks["specific_pins_match"] = all(v["matches"] for v in specific.values())
    if not (NEW_COPY / SP_R3_INPUT_REL).is_file():
        raise RuntimeError("R3 input missing")
    checks["old_sp_r2_input_absent"] = not os.path.lexists(NEW_COPY / SP_R2_INPUT_REL)
    checks["old_sp_surface_absent"] = not os.path.lexists(NEW_COPY / SP_SURFACE_REL)
    checks["target_output_absent"] = not os.path.lexists(NEW_COPY / SP_SURFACE_REL)
    pub = NEW_COPY / f"{SP_DIR}/publication"
    v2 = NEW_COPY / f"{SP_DIR}/publication/v2"
    checks["sp_publication_dirs_kept_empty_v2"] = (
        pub.is_dir() and not pub.is_symlink() and v2.is_dir() and not v2.is_symlink()
        and oct(stat.S_IMODE(os.lstat(pub).st_mode)) == "0o775"
        and oct(stat.S_IMODE(os.lstat(v2).st_mode)) == "0o775"
        and sorted(os.listdir(pub)) == ["v2"] and sorted(os.listdir(v2)) == [])
    checks["survey_special_root_absent"] = not os.path.lexists(NEW_COPY / "surveys/special/efficient-llm-2026")
    # expected782 source rows
    eb = EXP782.read_bytes()
    if len(eb) != EXP782_PIN[0] or s256(eb) != EXP782_PIN[1]:
        raise RuntimeError("expected782 pin mismatch")
    exp = json.loads(eb)
    mism = []
    for rel, row in exp["files"].items():
        a = wt["files"].get(rel)
        if a is None or a["bytes"] != row["bytes"] or a["sha256"] != row["sha256"] or a["mode"] != row["physical_mode"]:
            mism.append(rel)
    checks["expected782_all_rows_match"] = (
        exp.get("intended_files") == EXPECTED782_SOURCE_ROWS and len(exp["files"]) == EXPECTED782_SOURCE_ROWS and not mism
    )
    checks["git_only_and_structure"] = True  # verified explicitly below
    structure = verify_git_only_and_structure()
    extra = {
        "worktree": {k: wt[k] for k in ("count", "dir_count", "total_bytes", "inventory_sha256",
                                        "content_digest", "dirs_digest", "nodes_meta_digest")},
        "git": {k: git[k] for k in ("count", "dir_count", "total_bytes", "inventory_sha256",
                                    "content_digest", "dirs_digest")} | {
            "index_sha256": s256_file(NEW_COPY / ".git/index"),
            "index_bytes": (NEW_COPY / ".git/index").stat().st_size,
            "index_mode": oct(stat.S_IMODE(os.lstat(NEW_COPY / ".git/index").st_mode)),
        },
        "specific_pins": specific,
        "expected782": {"path": "notes/rephase-1-reader-repair-20261223/source-epoch/expected782.json",
                        "bytes": len(eb), "sha256": s256(eb), "intended_files": exp.get("intended_files"),
                        "rows_match": not mism, "mismatch_count": len(mism)},
        "structure": structure,
        "checks": checks,
    }
    if not all(checks.values()):
        raise RuntimeError(f"baseline verification failed: {[k for k, v in checks.items() if not v]}")
    return wt, git, extra


def read_json_regular(path, label):
    p = pathlib.Path(path)
    if p.is_symlink() or not p.is_file():
        raise RuntimeError(f"{label} missing/symlink: {p}")
    try:
        obj = json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:
        raise RuntimeError(f"{label} JSON invalid: {exc}") from exc
    if not isinstance(obj, dict):
        raise RuntimeError(f"{label} not JSON object")
    return obj


def verify_supervisor_blocks():
    if not SUPERVISOR_SCRIPT.is_file() or SUPERVISOR_SCRIPT.is_symlink():
        raise RuntimeError("supervisor script missing")
    data = SUPERVISOR_SCRIPT.read_bytes()
    text = data.decode()
    tree = ast.parse(text)
    lines = text.splitlines()
    found = {}
    forbidden = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            if node.name in V5_BLOCKS:
                found[node.name] = s256("\n".join(lines[node.lineno - 1:node.end_lineno]).encode())
            if node.name in {"cmd_plan", "cmd_data_preflight", "cmd_smoke", "cmd_execute",
                             "verify_route_post", "verify_sp_data"}:
                forbidden.add(node.name)
    if found != V5_BLOCKS:
        raise RuntimeError(f"supervisor pinned v5 blocks mismatch: {found}")
    if forbidden:
        raise RuntimeError(f"forbidden old v5 runner functions present: {sorted(forbidden)}")
    return {"path": str(SUPERVISOR_SCRIPT.relative_to(WS)), "bytes": len(data), "sha256": s256(data),
            "v5_source": {"rel": V5_SUPERVISOR_REL, "bytes": V5_SUPERVISOR_PIN[0], "sha256": V5_SUPERVISOR_PIN[1]},
            "v5_blocks": V5_BLOCKS, "old_runner_functions_absent": sorted(forbidden) == []}


def verify_machine_and_pins():
    mb = SP_MACHINE.read_bytes()
    if len(mb) != SP_MACHINE_PIN[0] or s256(mb) != SP_MACHINE_PIN[1]:
        raise RuntimeError("sp-correction-machine pin mismatch")
    machine = json.loads(mb)
    pins = machine.get("pins", {})
    r3 = pins.get("r3", {})
    exp = pins.get("expected_corrected_surface", {})
    if r3.get("bytes") != R3_PACKET_PIN[0] or r3.get("sha256") != R3_PACKET_PIN[1]:
        raise RuntimeError("sp-correction-machine R3 pin mismatch")
    if exp.get("bytes") != SP_SURFACE_PIN[0] or exp.get("sha256") != SP_SURFACE_PIN[1]:
        raise RuntimeError("sp-correction-machine expected surface pin mismatch")
    if not (PACKET_R3.is_file() and not PACKET_R3.is_symlink() and
            len(PACKET_R3.read_bytes()) == R3_PACKET_PIN[0] and s256_file(PACKET_R3) == R3_PACKET_PIN[1]):
        raise RuntimeError("packet R3 input pin mismatch")
    json.loads(PACKET_R3.read_text(encoding="utf-8"))
    return {"sp_correction_machine": {"path": "notes/rephase-1-reader-source-20261226/sp-correction-machine.json",
                                      "bytes": len(mb), "sha256": s256(mb)},
            "r3": {"path": "notes/rephase-1-reader-source-20261226/longform-input-r3.json",
                   "bytes": R3_PACKET_PIN[0], "sha256": R3_PACKET_PIN[1]},
            "expected_surface": {"rel": SP_SURFACE_REL, "bytes": SP_SURFACE_PIN[0],
                                 "sha256": SP_SURFACE_PIN[1], "mode": SP_SURFACE_PIN[2]},
            "correction_machine_status": machine.get("status")}


def build_plan():
    bw_bytes = BASELINE_WARM.read_bytes()
    if (len(bw_bytes), s256(bw_bytes)) != BASELINE_WARM_PIN:
        raise RuntimeError("baseline-warm pin mismatch")
    bw = json.loads(bw_bytes)
    if bw.get("status") != "BASELINE_WARM_PASS" or not all(bw.get("checks", {}).values()):
        raise RuntimeError("baseline-warm not PASS")
    if bw["paths"]["new_copy"] != str(NEW_COPY):
        raise RuntimeError("baseline-warm copy path mismatch")
    # Verify baseline-warm claimed postwarm values equal our compact constants.
    if bw["postwarm_baseline"]["worktree"]["inventory_sha256"] != BASE_WT["inventory_sha256"] or \
            bw["postwarm_baseline"]["git"]["inventory_sha256"] != BASE_GIT["inventory_sha256"] or \
            bw["index_transition"]["post_sha256"] != BASE_GIT["index_sha256"] or \
            bw["index_transition"]["pre_sha256"] != BASE_GIT["prewarm_index_sha256"] or \
            not bw["index_transition"]["stat_cache_only"]:
        raise RuntimeError("baseline-warm fields differ from pinned constants")
    wt, git, baseline = verify_baseline_full()
    ep = inspect_entrypoint()
    machine_info = verify_machine_and_pins()
    sup = verify_supervisor_blocks()
    # Verify warmed control paths/config relation matches baseline-warm.
    cfg = json.loads((NEW_COPY / "config/survey-production-v2.json").read_text())
    control_paths = ["config/survey-production-v2.json", *cfg["implementation_control_roots"],
                     "templates/survey/jgaisurvey.sty"]
    control_paths.extend(p for rows in cfg["contract_files"].values() for p in rows)
    control_paths = sorted(set(control_paths))
    if len(control_paths) != 85 or jdigest(control_paths) != "4598a2f8cb59ca606943597af737040d20bd8f3d8574a141b59dba0a050a80ad" \
            or s256_file(NEW_COPY / "config/survey-production-v2.json") != CONFIG_SHA:
        raise RuntimeError("control path/config pin mismatch")
    if os.path.exists(PLAN_PATH):
        raise RuntimeError("plan.json already exists")
    env_template = {
        "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
        "HOME": "{scratch}/iso-home", "TMPDIR": "{scratch}/iso-tmp", "XDG_CONFIG_HOME": "{scratch}/iso-xdg",
        "LANG": "C", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": PYTHONUSERBASE,
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
        "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
        "GIT_ASKPASS": "/bin/false", "GIT_SSH_COMMAND": "/bin/false",
    }
    argv = ["python3", "-m", SP_MOD, "--repo-root", str(NEW_COPY),
            "--state", str(NEW_COPY / f"{SP_DIR}/production-state.json"),
            "--input", str(NEW_COPY / SP_R3_INPUT_REL), "--materialize-surface-only"]
    expected_new_files = [{"rel": SP_SURFACE_REL, "bytes": SP_SURFACE_PIN[0],
                           "sha256": SP_SURFACE_PIN[1], "mode": SP_SURFACE_PIN[2]}]
    plan = {
        "schema": PLAN_SCHEMA,
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH",
        "scope": "SP_SURFACE_ONLY_SOURCE",
        "route_key": "SP",
        "paths": {
            "candidate_work": str(NEW_COPY), "source_corrected_copy": str(SOURCE_COPY),
            "packet": str(PACKET), "sp_operation": str(SPOP),
            "baseline_warm": str(BASELINE_WARM.relative_to(WS)),
            "sp_correction_machine": str(SP_MACHINE.relative_to(WS)),
            "input_r3": str(NEW_COPY / SP_R3_INPUT_REL),
            "output": str(NEW_COPY / SP_SURFACE_REL),
        },
        "controller": {"path": str(PLANNER_SCRIPT.relative_to(WS)), "bytes": PLANNER_SCRIPT.stat().st_size,
                       "sha256": s256_file(PLANNER_SCRIPT)},
        "supervisor": sup,
        "pins": {
            "baseline_warm": {"bytes": BASELINE_WARM_PIN[0], "sha256": BASELINE_WARM_PIN[1]},
            "sp_machine": machine_info["sp_correction_machine"],
            "r3_input": {"rel": SP_R3_INPUT_REL, "packet_rel": "notes/rephase-1-reader-source-20261226/longform-input-r3.json",
                         "bytes": R3_PACKET_PIN[0], "sha256": R3_PACKET_PIN[1], "mode": R3_PACKET_PIN[2]},
            "old_excluded": {
                "sp_r2_input": {"rel": SP_R2_INPUT_REL, "bytes": SP_R2_PIN[0], "sha256": SP_R2_PIN[1], "absent": True},
                "sp_old_surface": {"rel": SP_SURFACE_REL, "bytes": SP_OLD_SURFACE_PIN[0],
                                   "sha256": SP_OLD_SURFACE_PIN[1], "absent": True},
            },
            "expected_surface": machine_info["expected_surface"],
            "preserved_weekly": {
                "surface": {"rel": W34_SURFACE_REL, "bytes": W34_SURFACE_PIN[0], "sha256": W34_SURFACE_PIN[1], "mode": W34_SURFACE_PIN[2]},
                "r3_input": {"rel": W34_R3_INPUT_REL, "bytes": W34_R3_PIN[0], "sha256": W34_R3_PIN[1], "mode": W34_R3_PIN[2]},
            },
            "kept_existing_dirs": [f"{SP_DIR}/publication", f"{SP_DIR}/publication/v2"],
            "intact_sp_publication_dirs_mode": "0o775",
        },
        "baseline_worktree": BASE_WT,
        "baseline_git": BASE_GIT,
        "baseline_warm_index_transition": {
            "pre_sha256": BASE_GIT["prewarm_index_sha256"], "post_sha256": BASE_GIT["index_sha256"],
            "changed_entries": bw["index_transition"]["changed_entries"],
            "unchanged_entries": bw["index_transition"]["unchanged_entries"],
            "changed_fields": bw["index_transition"]["changed_field_counts"],
            "stat_cache_only": True,
            "extensions_bytes_sha256": bw["index_transition"]["extensions_bytes_sha256"],
            "changed_entries_stat_match_current_lstat": True,
            "unchanged_absent_git_only": 45,
            "unchanged_present_working_states": bw["index_transition"]["unchanged_present_dirty_paths"],
        },
        "warm_baseline_evidence": {
            "baseline_warm_rel": "notes/rephase-1-reader-source-20261226/sp-operation/baseline-warm.json",
            "baseline_warm_bytes": BASELINE_WARM_PIN[0], "baseline_warm_sha256": BASELINE_WARM_PIN[1],
            "prebound_db_equality_required_for_execution": True,
            "git_db_postwarm_inventory_sha256": BASE_GIT["inventory_sha256"],
            "warmed_index_stat_cache_only": True,
        },
        "derived": {
            "control_paths_count": len(control_paths), "control_paths_sha256": jdigest(control_paths),
            "config_sha256": CONFIG_SHA,
            "baseline_delta_from_corrected": {
                "excluded_exact_pins": [SP_R2_INPUT_REL, SP_SURFACE_REL],
                "inserted_exact_pin": SP_R3_INPUT_REL,
                "dirs_kept": True,
                "baseline_check": baseline,
            },
        },
        "entrypoint": ep,
        "route": {
            "key": "SP", "issue_id": "SP-efficient-llm-2026", "route": "longform",
            "script": SP_SCRIPT_REL, "script_sha256": SP_SCRIPT_PIN[1],
            "mod": SP_MOD,
            "state": f"{SP_DIR}/production-state.json",
            "input": SP_R3_INPUT_REL, "output": SP_SURFACE_REL,
            "expected_output_mode": SP_SURFACE_PIN[2],
            "existing_output_dirs": [f"{SP_DIR}/publication", f"{SP_DIR}/publication/v2"],
            "expected_new_dirs": [],
        },
        "command": {
            "argv": argv, "cwd": str(NEW_COPY), "env_template": env_template,
            "timeout_sec": 1200, "term_grace_sec": 5, "child_umask": "0o002",
            "surface_only": True,
            "expected_stdout_json": EXPECTED_STDOUT_JSON,
            "expected_stdout_keys": STDOUT_KEYS,
            "expected_stderr_bytes": 0,
        },
        "expected_delta": {
            "new_files": expected_new_files,
            "new_dirs": [],
            "no_changed_existing_files": True,
            "no_removed_files_or_dirs": True,
            "expected_post_counts": {"files": BASE_WT["files"] + 1, "dirs": BASE_WT["dirs"],
                                     "total_bytes": BASE_WT["total_bytes"] + SP_SURFACE_PIN[0]},
            "allowed_existing_dir_metadata_change": [f"{SP_DIR}/publication/v2"],
            "git_db_must_equal_postwarm_baseline": True,
            "weekly_and_other_paths_unchanged": True,
        },
        "metadata_changed_dirs_allowed_derived": [f"{SP_DIR}/publication/v2"],
        "required_absent_paths": [SP_R2_INPUT_REL, "surveys/special/efficient-llm-2026"],
        "preserved_pins": {
            "r3_input": {"rel": SP_R3_INPUT_REL, **pin_file(NEW_COPY / SP_R3_INPUT_REL, R3_PACKET_PIN)},
            "weekly_surface": {"rel": W34_SURFACE_REL, **pin_file(NEW_COPY / W34_SURFACE_REL, W34_SURFACE_PIN)},
            "weekly_r3_input": {"rel": W34_R3_INPUT_REL, **pin_file(NEW_COPY / W34_R3_INPUT_REL, W34_R3_PIN)},
        },
        "pypdf_environment": {"PYTHONUSERBASE": PYTHONUSERBASE, "checked_by": "data-preflight",
                              "isolated_home": "{scratch}/iso-home"},
        "supervision": {
            "reuses_pinned_v5_run_supervised": True,
            "v5_function_sha256": V5_BLOCKS["run_supervised"],
            "required_helper_blocks": {k: v for k, v in V5_BLOCKS.items() if k != "run_supervised"},
            "old_v5_runner_executed_or_imported": False,
            "executor_self_check_executed_in_data_preflight": True,
            "timeout_sec": 1200, "term_grace_sec": 5, "child_umask": "0o002",
            "owned_child_process_group": True,
            "single_child_execution": True,
            "reusable_for_later_source_receipt_scope": "generic plan-declared command + expected_delta/stdout/preserved pins; no surface-only-only hardcode in supervisor execute",
        },
        "marker_and_raw": {
            "marker": {"name": "raw-marker-SP.json", "exclusive": True, "created_in_fresh_run_dir_before_preflight_child": True},
            "raw_files": ["SP.stdout.log", "SP.stderr.log", "SP-supervision.json", "SP-failure.json", "run-evidence.json"],
            "refusals": "sp-operation/refusals/refusal-<stage>-<stamp>.json",
            "early_failures_retained": True, "partial_outputs_preserved": True, "cleanup_allowed": False, "retry_allowed": False,
        },
        "run_paths": {
            "run_dir_parent": str(SPOP), "run_dir_prefix": "run-",
            "scratch_template": "/tmp/opencode/reader-source-r3-sp-run-{suffix}",
            "fresh_only": True,
        },
        "confirmation": {
            "required_before_execute": True, "schema_version": CONFIRM_SCHEMA, "status": "PENDING",
            "required_fields": {
                "schema_version": CONFIRM_SCHEMA, "verdict": "PASS",
                "independent_of_author_and_implementer": True,
                "plan_sha256": "<sha256 plan.json>",
                "supervisor_sha256": sup["sha256"],
                "baseline_worktree_inventory_sha256": BASE_WT["inventory_sha256"],
                "baseline_git_inventory_sha256": BASE_GIT["inventory_sha256"],
                "approved_scope": "SP_SURFACE_ONLY_SOURCE",
                "confirmed_utc": "<UTC ending Z>",
            },
        },
        "boundary": "Plan only; no marker, child, real writer or publication execution; no confirmation file created; pending independent review/root dispatch.",
    }
    data = (json.dumps(plan, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    fd = os.open(PLAN_PATH, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o664)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise RuntimeError("short write plan.json")
            off += n
    finally:
        os.close(fd)
    os.chmod(PLAN_PATH, 0o664)
    return {"status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH",
            "plan_path": str(PLAN_PATH.relative_to(WS)), "plan_bytes": len(data), "plan_sha256": s256(data),
            "planner_sha256": s256_file(PLANNER_SCRIPT), "supervisor_sha256": sup["sha256"],
            "baseline_worktree_inventory_sha256": BASE_WT["inventory_sha256"],
            "baseline_git_inventory_sha256": BASE_GIT["inventory_sha256"],
            "expected_output": {"rel": SP_SURFACE_REL, "bytes": SP_SURFACE_PIN[0], "sha256": SP_SURFACE_PIN[1], "mode": SP_SURFACE_PIN[2]}}


def pypdf_visibility():
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    sc = pathlib.Path(f"/tmp/opencode/reader-source-r3-sp-preflight-{stamp}")
    if sc.exists():
        raise RuntimeError("pypdf scratch exists")
    os.makedirs(sc)
    for d in ("iso-home", "iso-tmp", "iso-xdg"):
        os.mkdir(sc / d)
    env = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
           "HOME": str(sc / "iso-home"), "TMPDIR": str(sc / "iso-tmp"),
           "XDG_CONFIG_HOME": str(sc / "iso-xdg"), "LANG": "C", "LC_ALL": "C",
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": PYTHONUSERBASE}
    code = "import json,sys,site,pypdf; print(json.dumps({'executable':sys.executable,'version':getattr(pypdf,'__version__',None),'file':getattr(pypdf,'__file__',None),'userbase':site.getuserbase()}))"
    proc = subprocess.run(["python3", "-B", "-c", code], cwd=str(sc), env=env,
                          capture_output=True, text=True, timeout=60, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"pypdf probe failed rc={proc.returncode} {proc.stderr[:200]!r}")
    info = json.loads(proc.stdout.strip())
    if info.get("userbase") != PYTHONUSERBASE or not info.get("file") or \
            not str(info["file"]).startswith("/home/eariver/.local/") or not info.get("version"):
        raise RuntimeError(f"pypdf not visible in isolated userbase: {info}")
    if any(os.listdir(sc / d) for d in ("iso-home", "iso-tmp", "iso-xdg")):
        raise RuntimeError("pypdf isolated dirs not empty after probe")
    return {"scratch": str(sc), "env_subset": env, "probe": info, "visible": True,
            "product_imports": [], "command": ["python3", "-B", "-c", code]}


def executor_self_check(scratch_root):
    sc = pathlib.Path(scratch_root)
    env = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
           "HOME": str(sc / "iso-home"), "TMPDIR": str(sc / "iso-tmp"),
           "XDG_CONFIG_HOME": str(sc / "iso-xdg"), "LANG": "C", "LC_ALL": "C",
           "PYTHONDONTWRITEBYTECODE": "1"}
    code = (
        "import importlib.util,json,sys\n"
        "spec=importlib.util.spec_from_file_location('sp_supervisor_selfcheck',sys.argv[1])\n"
        "mod=importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(mod)\n"
        "print(json.dumps(mod.verify_own_v5_blocks(),sort_keys=True))\n"
    )
    cmd = ["python3", "-B", "-c", code, str(SUPERVISOR_SCRIPT)]
    proc = subprocess.run(cmd, cwd=str(sc), env=env, capture_output=True, text=True,
                          timeout=60, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"executor self-check failed rc={proc.returncode} {proc.stderr[:300]!r}")
    res = json.loads(proc.stdout.strip())
    if not res.get("v5_blocks_verified") or not res.get("old_runner_functions_absent"):
        raise RuntimeError(f"executor self-check result invalid: {res}")
    if any(os.listdir(sc / d) for d in ("iso-home", "iso-tmp", "iso-xdg")):
        raise RuntimeError("executor self-check isolated dirs not empty after run")
    if any(p.name == "__pycache__" or p.suffix == ".pyc" for p in CODE_DIR.rglob("*")):
        raise RuntimeError("executor self-check wrote bytecode")
    return {
        "method": "execute code/sp_supervisor.py verify_own_v5_blocks() via isolated python3 -B importlib load (no execute_plan/marker/child; PYTHONDONTWRITEBYTECODE=1)",
        "command": cmd, "cwd": str(sc), "env_subset": env, "returncode": proc.returncode,
        "stdout_bytes": len(proc.stdout.encode()), "stdout_sha256": s256(proc.stdout.encode()),
        "stderr_bytes": len(proc.stderr.encode()), "result": res, "passed": True,
    }


def data_preflight():
    if DATA_PREFLIGHT_PATH.exists():
        raise RuntimeError("data-preflight-SP.json already exists")
    if not PLAN_PATH.is_file() or PLAN_PATH.is_symlink():
        raise RuntimeError("plan.json missing")
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    if plan.get("schema") != PLAN_SCHEMA:
        raise RuntimeError("plan schema mismatch")
    plan_sha = s256_file(PLAN_PATH)
    if plan.get("controller", {}).get("sha256") != s256_file(PLANNER_SCRIPT) or \
            plan.get("supervisor", {}).get("sha256") != s256_file(SUPERVISOR_SCRIPT):
        raise RuntimeError("plan controller/supervisor script pin mismatch")
    sup = verify_supervisor_blocks()
    if sup["sha256"] != plan["supervisor"]["sha256"]:
        raise RuntimeError("supervisor pin mismatch")
    bw = BASELINE_WARM.read_bytes()
    if (len(bw), s256(bw)) != BASELINE_WARM_PIN:
        raise RuntimeError("baseline-warm pin mismatch")
    machine_info = verify_machine_and_pins()
    pre_wt, pre_git, baseline = verify_baseline_full()
    ep = inspect_entrypoint()
    if ep != plan.get("entrypoint"):
        raise RuntimeError("fresh entrypoint differs from plan")
    # Rebuild expected command and compare plan.
    env_expected = {
        "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
        "HOME": "{scratch}/iso-home", "TMPDIR": "{scratch}/iso-tmp", "XDG_CONFIG_HOME": "{scratch}/iso-xdg",
        "LANG": "C", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": PYTHONUSERBASE,
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
        "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
        "GIT_ASKPASS": "/bin/false", "GIT_SSH_COMMAND": "/bin/false",
    }
    expected_argv = ["python3", "-m", SP_MOD, "--repo-root", str(NEW_COPY),
                     "--state", str(NEW_COPY / f"{SP_DIR}/production-state.json"),
                     "--input", str(NEW_COPY / SP_R3_INPUT_REL), "--materialize-surface-only"]
    cmd = plan.get("command", {})
    if cmd.get("argv") != expected_argv or cmd.get("cwd") != str(NEW_COPY) or \
            cmd.get("env_template") != env_expected or cmd.get("timeout_sec") != 1200 or \
            cmd.get("term_grace_sec") != 5 or cmd.get("child_umask") != "0o002" or \
            cmd.get("surface_only") is not True or cmd.get("expected_stdout_json") != EXPECTED_STDOUT_JSON or \
            cmd.get("expected_stdout_keys") != STDOUT_KEYS or cmd.get("expected_stderr_bytes") != 0:
        raise RuntimeError("plan command/env/supervision mismatch")
    if plan.get("baseline_worktree") != BASE_WT or plan.get("baseline_git") != BASE_GIT:
        raise RuntimeError("plan baseline pins mismatch")
    if plan.get("expected_delta", {}).get("new_files") != [
            {"rel": SP_SURFACE_REL, "bytes": SP_SURFACE_PIN[0], "sha256": SP_SURFACE_PIN[1], "mode": SP_SURFACE_PIN[2]}]:
        raise RuntimeError("plan expected delta mismatch")
    if plan.get("scope") != "SP_SURFACE_ONLY_SOURCE" or plan.get("route_key") != "SP" or \
            plan.get("marker_and_raw", {}).get("marker", {}).get("exclusive") is not True or \
            plan.get("marker_and_raw", {}).get("retry_allowed") is not False or \
            plan.get("marker_and_raw", {}).get("cleanup_allowed") is not False or \
            plan.get("confirmation", {}).get("required_before_execute") is not True or \
            plan.get("confirmation", {}).get("status") != "PENDING":
        raise RuntimeError("plan authority/boundary fields mismatch")
    # Ensure no markers/children/preexisting run evidence.
    for name in ("raw-marker-SP.json", "SP.stdout.log", "SP.stderr.log", "SP-supervision.json", "SP-failure.json"):
        if (SPOP / name).exists():
            raise RuntimeError(f"unexpected marker/run file exists: {name}")
    pyp = pypdf_visibility()
    esc = executor_self_check(pyp["scratch"])
    post_wt, post_git, _ = verify_baseline_full()
    unchanged = (pre_wt == post_wt and pre_git == post_git)
    if not unchanged:
        raise RuntimeError("copy changed during data preflight")
    out = {
        "schema": DATA_SCHEMA,
        "status": "DATA_PREFLIGHT_PASS",
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "plan_path": str(PLAN_PATH.relative_to(WS)), "plan_sha256": plan_sha,
        "planner_sha256": s256_file(PLANNER_SCRIPT), "supervisor_sha256": sup["sha256"],
        "copy": str(NEW_COPY),
        "baseline_warm": {"bytes": BASELINE_WARM_PIN[0], "sha256": BASELINE_WARM_PIN[1]},
        "machine": machine_info,
        "baseline": baseline,
        "entrypoint_fresh_equals_plan": True,
        "command": {"argv": expected_argv, "cwd": str(NEW_COPY), "env_template": env_expected,
                    "timeout_sec": 1200, "term_grace_sec": 5, "child_umask": "0o002"},
        "pypdf_isolated_env": pyp,
        "executor_self_check": esc,
        "markers_created": [], "children_launched": [],
        "project_imports": [], "network": False, "real_writer_executed": False,
        "copy_unchanged_after_data_preflight": True,
        "git_unchanged_after_data_preflight": True,
        "pre_post_hashes": {"worktree_inventory_sha256": post_wt["inventory_sha256"],
                            "worktree_content_digest": post_wt["content_digest"],
                            "git_inventory_sha256": post_git["inventory_sha256"],
                            "git_content_digest": post_git["content_digest"],
                            "index_sha256": s256_file(NEW_COPY / ".git/index")},
        "boundary": "DATA preflight only; includes executed supervisor self-check; no marker/child/real writer; plan pending independent confirmation and root dispatch.",
    }
    data = (json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    fd = os.open(DATA_PREFLIGHT_PATH, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o664)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise RuntimeError("short write data preflight")
            off += n
    finally:
        os.close(fd)
    os.chmod(DATA_PREFLIGHT_PATH, 0o664)
    return {"status": "DATA_PREFLIGHT_PASS", "out": str(DATA_PREFLIGHT_PATH.relative_to(WS)),
            "bytes": len(data), "sha256": s256(data), "plan_sha256": plan_sha,
            "pypdf_visible": pyp["visible"],
            "executor_self_check_passed": esc["passed"],
            "markers_created": [], "children_launched": [],
            "real_writer_executed": False}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    sub.add_parser("data-preflight")
    args = ap.parse_args()
    try:
        if args.cmd == "plan":
            out = build_plan()
        else:
            out = data_preflight()
        print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "STOP_UNEXPECTED_ERROR", "error": f"{type(exc).__name__}: {exc}",
                          "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
