#!/usr/bin/env python3
"""real-prep-v3: isolated operational copy setup, W34 DATA preflight, and
guarded future surface-only runner. Stdlib-only; no project imports, network,
subagents or reconstruct-workspace Git.

Git verification uses ONLY direct `cat-file commit` body-OID recomputation for
the bounded chain HEAD->4daf->004269->2454->deaa, direct ref/HEAD file reads,
and `ls-tree` for committed-blob equality. No show/log/rev-list/merge-base/
for-each-ref/symbolic-ref/rev-parse walks. Recovery is a separate ref with no
ancestry assumption.
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import json
import os
import pathlib
import platform
import signal
import stat
import subprocess
import sys
import time
import traceback

WS = pathlib.Path(__file__).resolve().parents[4]
PREP = WS / "notes/rephase-1-reader-repair-20261223/real-prep-v3"
SCRIPT = pathlib.Path(__file__).resolve()

SOURCE_REL = ".rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work"
HEAD = "0ba0018d250c464823e4b35280742c005d290dfb"
PARENT = "4daf304f6e5f9682b4cb1724c3be313bc3202336"
TREE = "2be0686eccb2d5371c8b6727096a4f9ad922e4b4"
PARENT_TREE = "8166e6ca9ea638302a6a4b3b657fefa2429ccd73"
APPROVAL = "004269fbf09510942c0c510ed467c3af1b6651d8"
APPROVAL_TREE = "0b45d1fd10ef80b158546e0cd0b1c3b54ed9e7fc"
REVIEWED = "2454e54e82d438d1398c863bfd9dd6e7bccd134a"
REVIEWED_TREE = "a5483f43f7fcab28a983e83ccb703623bdcea4e3"
BASE_RETENTION = "deaa75b0e10189334eb30583b5fcc3878ff3b701"
RECOVERY = "b40de600e9ed1f80cb278213ccf17aa5f3cd9de3"
REFS = {
    "refs/heads/codex/rephase-candidate-recovery": RECOVERY,
    "refs/heads/special/efficient-llm-2026-work": APPROVAL,
    "refs/heads/weekly/2026-W34-v2-work": APPROVAL,
    "refs/remotes/origin/special/efficient-llm-2026-work": APPROVAL,
    "refs/remotes/origin/weekly/2026-W34-v2-work": APPROVAL,
}
PYTHONUSERBASE = "/home/eariver/.local"
EXP782_REL = "notes/rephase-1-reader-repair-20261223/source-epoch/expected782.json"
OLD777_REL = "notes/rephase-1-draft-basis-scaling-repair-20261206/source-epoch-20261213T170522Z/expected777-manifest.json"
POST_INV_REL = "notes/rephase-1-draft-basis-scaling-repair-20261206/stage-advance-preparation-20261220T163700Z/raw-advance-SP/post-inventory.json"
GIT_ONLY_REL = ".rephase-1-editorial-runtime/draft-basis-scaling-real-20261213T172251Z/candidate-work/review-data-retained/git-only-retained-inventory-20261204T013614Z.json"
WEEKLY_R2_REL = "notes/rephase-1-reader-integration-20261222/weekly-input-r2.json"
LONGFORM_R2_REL = "notes/rephase-1-reader-integration-20261222/longform-input-r2.json"
BINDING_REL = "notes/rephase-1-reader-integration-20261222/independent-documentary-binding-machine.json"
RECHECK_REL = "notes/rephase-1-reader-integration-20261222/independent-integration-review-recheck-machine.json"
OLD_RAW_INDEX_REL = "notes/rephase-1-reader-repair-20261223/source-epoch/raw-commands-index.json"
OLD_RAW_HEAD_REL = "notes/rephase-1-reader-repair-20261223/source-epoch/raw/rev-parse-HEAD-after-stdout.bin"
OLD_RAW_HEAD_COMMIT_REL = "notes/rephase-1-reader-repair-20261223/source-epoch/raw/cat-file-commit-after-stdout.bin"
OLD_RAW_LSTREE_REL = "notes/rephase-1-reader-repair-20261223/source-epoch/raw/ls-tree-HEAD-stdout.bin"

PINS = {
    EXP782_REL: (196567, "23afb2afaefea1dc5aa9b6607659a1548f0f05b8f32919e48a0d227c1902195f"),
    OLD777_REL: (195378, "873b84aa3965fee4f60ea4d84fec0c62a1a39f07684a418db6af092a8d9090c5"),
    POST_INV_REL: (3246789, "619648ea08a5b34bf6944f5a8a2cba01f8ccdde2f45900650a8ad70d50f26a16"),
    GIT_ONLY_REL: (12008, "e97f2b83a92b144e9564f4ac31b0c1774e731773f4dabdba4fb7de0e2d02d755"),
    WEEKLY_R2_REL: (103295, "f3fe96fea26d0786c7dd262654674dcb4a601db9d7cdc25167e39880c4e735fb"),
    LONGFORM_R2_REL: (223592, "0947cf7ede5b067d9e74e1ad54e3e6b819564ed26b1041862451f48b54f95af8"),
    BINDING_REL: (24865, "8a138f80af4d8e24999152c959455e722303dd821cdf184bfafee5e790957f0e"),
    RECHECK_REL: (10125, "8c15c2ddadf5e01905985c63e1ee645223602f9648127c39ea525a61036dd5bb"),
}
PRIOR = {
    "notes/rephase-1-reader-repair-20261223/real-prep/setup-evidence.json": "969143533edccd110c9a7199db622ecb15dd29520ed743563548ee8b8c56d36c",
    "notes/rephase-1-reader-repair-20261223/real-prep/code/operational_setup.py": "f8952b4a38850742e00798df117f76f6898145b27f804a4ba31fe0296f130bef",
    "notes/rephase-1-reader-repair-20261223/real-prep/STOP-FAILURE.md": "8a8b3636b03d4ccdf572c4264a17e1415ee09264e424dcf6e796fa028c02015e",
    "notes/rephase-1-reader-repair-20261223/real-prep-v2/setup-evidence.json": "2900fc2a47d29fc9804b8dc5d3b63278a17500d68c57ce3955ee2e11078f88c5",
    "notes/rephase-1-reader-repair-20261223/real-prep-v2/code/real_prep_v2.py": "4c46f8e7675de5d67b421012dc57407d51abea30cbe429b71f16d423186322ae",
    "notes/rephase-1-reader-repair-20261223/real-prep-v2/pre-run-inspection.json": "216666769ffcb265c1f019326b74f6967a84962cdc25a7737c2a9bae4e137f31",
    "notes/rephase-1-reader-repair-20261223/real-prep-v2/STALE-ASSUMPTIONS.md": "1e661fa39f5970ae8a505da3e187472ad939e269503eb3e41d50dc0f91a10861",
}
V2_PARTIAL_COPY = ".rephase-1-editorial-runtime/reader-real-20261224T151555Z/candidate-work"
CONFIG_SHA = "596bc2efcb8aad77e29cae72fcff2095e05bed0b857270262b5f7a5d24f12607"
CONFIG_WT_SHA = "bfefdfeb2bf56f4a5282c172fe3a69b4075e13fe3bf3cd54f6611bafa461c276"
HOOKS = [
    "applypatch-msg.sample", "commit-msg.sample", "fsmonitor-watchman.sample",
    "post-update.sample", "pre-applypatch.sample", "pre-commit.sample",
    "pre-merge-commit.sample", "pre-push.sample", "pre-rebase.sample",
    "pre-receive.sample", "prepare-commit-msg.sample", "push-to-checkout.sample",
    "sendemail-validate.sample", "update.sample",
]
SHALLOW = "774dd39a951c9ac3818e83dfffd4c7666efb0a20"
KEY_PINS = {
    "sources/2026-W34/production-state.json": (5467, "9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab", "0o664"),
    "sources/SP-efficient-llm-2026/production-state.json": (5623, "6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed", "0o664"),
    "sources/2026-W34/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json": (6784, "a7c9b63170e97226b02206e97f264f6e46c718cbdf3c37a7c9ab22f5c5d85d04", "0o664"),
    "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json": (8859, "90f10ffab9843d4c8f970ee2f5586282bb34cfaef96ea141c53b37ff1844961c", "0o664"),
    "sources/2026-W34/gates/architecture-approval.json": (674, "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065", "0o664"),
    "sources/SP-efficient-llm-2026/gates/architecture-approval.json": (700, "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54", "0o664"),
    "review-data-retained/human-decisions/architecture-approval-20261205.md": (2037, "be9672a2b1e6a2ecce10e17fa3f5a9f891bd97d69e76ec0e49ba2170d8ac9423", "0o664"),
}
ROUTES = [
    {"key": "W34", "issue_id": "2026-W34", "route": "weekly",
     "script": "scripts/survey_weekly_semantic_publication_v2.py",
     "mod": "scripts.survey_weekly_semantic_publication_v2",
     "state": "sources/2026-W34/production-state.json",
     "profile": "sources/2026-W34/production-profile.json",
     "input": "sources/2026-W34/execution/reader-repair/weekly-input-r2.json",
     "output": "sources/2026-W34/publication/v2/reader-surface-input-v2.json",
     "new_dirs": ["sources/2026-W34/publication", "sources/2026-W34/publication/v2"],
     "file_mode": "0o664", "dir_mode": "0o775"},
    {"key": "SP", "issue_id": "SP-efficient-llm-2026", "route": "longform",
     "script": "scripts/survey_longform_semantic_publication_v2.py",
     "mod": "scripts.survey_longform_semantic_publication_v2",
     "state": "sources/SP-efficient-llm-2026/production-state.json",
     "profile": "sources/SP-efficient-llm-2026/production-profile.json",
     "input": "sources/SP-efficient-llm-2026/execution/reader-repair/longform-input-r2.json",
     "output": "sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json",
     "new_dirs": ["sources/SP-efficient-llm-2026/publication", "sources/SP-efficient-llm-2026/publication/v2"],
     "file_mode": "0o644", "dir_mode": "0o775"},
]
FLAGS = ["--repo-root", "--state", "--input", "--semantic-review", "--materialize-surface-only"]
STDOUT_KEYS = {"issue_id", "structured_surface", "surface_sha256", "status"}
TIMEOUT_SEC = 1200
TERM_GRACE_SEC = 5
CHILD_UMASK = 0o002
CONFIRM_SCHEMA = "rephase-1-reader-real-v3-independent-confirmation-v1"


class PrepError(RuntimeError):
    pass


def utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def stamp() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def s256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def s256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with pathlib.Path(p).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_blob_sha1(b: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()


def mstr(mode: int) -> str:
    return oct(stat.S_IMODE(mode))


def jdigest(obj) -> str:
    return s256_bytes(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())


def write_json_x(path: pathlib.Path, obj) -> None:
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise PrepError("short write")
            off += n
    finally:
        os.close(fd)
    os.chmod(path, 0o644)


def write_bytes_x(path: pathlib.Path, data: bytes, mode: int = 0o644) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise PrepError("short write")
            off += n
    finally:
        os.close(fd)
    os.chmod(path, mode)


def read_pin(rel: str) -> bytes:
    size, sha = PINS[rel]
    p = WS / rel
    if not p.is_file() or p.is_symlink():
        raise PrepError(f"missing/aliased pin: {rel}")
    b = p.read_bytes()
    if len(b) != size or s256_bytes(b) != sha:
        raise PrepError(f"pin mismatch: {rel} bytes={len(b)} sha={s256_bytes(b)}")
    return b


def load_pins() -> dict:
    exp782 = json.loads(read_pin(EXP782_REL))
    old777 = json.loads(read_pin(OLD777_REL))
    post = json.loads(read_pin(POST_INV_REL))
    gitonly = json.loads(read_pin(GIT_ONLY_REL))
    binding = json.loads(read_pin(BINDING_REL))
    recheck = json.loads(read_pin(RECHECK_REL))
    if exp782.get("intended_files") != 782 or len(exp782.get("files", {})) != 782:
        raise PrepError("expected782 structure mismatch")
    if len(old777.get("files", {})) != 777 or len(post) != 12354:
        raise PrepError("old777/post-inventory count mismatch")
    if gitonly.get("count") != 45 or len(gitonly.get("files", [])) != 45 or gitonly.get("distinct_oids") != 23:
        raise PrepError("git-only inventory structure mismatch")
    paths = [r["path"] for r in gitonly["files"]]
    if len(set(paths)) != 45:
        raise PrepError("git-only paths not unique")
    doc = binding.get("checks", {}).get("hashes_and_preservation", {})
    if doc.get("weekly_input_r2_sha256") != PINS[WEEKLY_R2_REL][1] or doc.get("longform_input_r2_sha256") != PINS[LONGFORM_R2_REL][1]:
        raise PrepError("documentary binding R2 hash mismatch")
    rc = recheck.get("pins", {})
    if rc.get(WEEKLY_R2_REL, {}).get("sha256") != PINS[WEEKLY_R2_REL][1] or rc.get(LONGFORM_R2_REL, {}).get("sha256") != PINS[LONGFORM_R2_REL][1]:
        raise PrepError("recheck binding R2 hash mismatch")
    return {"exp782": exp782, "old777": old777, "post": post, "gitonly": gitonly, "gitonly_paths": paths}


def input_pins() -> list:
    return [
        {"route": "weekly", "issue_id": "2026-W34", "source": WEEKLY_R2_REL, "dest": ROUTES[0]["input"], "bytes": PINS[WEEKLY_R2_REL][0], "sha256": PINS[WEEKLY_R2_REL][1]},
        {"route": "longform", "issue_id": "SP-efficient-llm-2026", "source": LONGFORM_R2_REL, "dest": ROUTES[1]["input"], "bytes": PINS[LONGFORM_R2_REL][0], "sha256": PINS[LONGFORM_R2_REL][1]},
    ]


INPUT_PINS = input_pins()


def walk_tree(root: pathlib.Path, skip_root_git: bool = True) -> dict:
    root = pathlib.Path(root)
    if root.is_symlink() or not root.is_dir():
        raise PrepError(f"inventory root invalid: {root}")
    files, dirs, nodes, bad, total = {}, [], {}, [], 0

    def rec(dp: pathlib.Path, pref: str) -> None:
        nonlocal total
        for e in sorted(os.scandir(dp), key=lambda x: x.name):
            rel = e.name if not pref else pref + "/" + e.name
            if skip_root_git and not pref and e.name == ".git":
                continue
            st = e.stat(follow_symlinks=False)
            kind = "dir" if stat.S_ISDIR(st.st_mode) else ("file" if stat.S_ISREG(st.st_mode) else ("link" if stat.S_ISLNK(st.st_mode) else "other"))
            nodes[rel] = {"dev": int(st.st_dev), "ino": int(st.st_ino), "nlink": int(st.st_nlink), "mtime_ns": int(st.st_mtime_ns), "mode": mstr(st.st_mode), "kind": kind}
            if kind == "dir":
                dirs.append(rel)
                rec(pathlib.Path(e.path), rel)
            elif kind == "file":
                sz = int(st.st_size)
                files[rel] = {"bytes": sz, "sha256": s256_file(pathlib.Path(e.path)), "mode": mstr(st.st_mode), "nlink": int(st.st_nlink)}
                total += sz
            else:
                bad.append(rel)
    rec(root, "")
    if bad:
        raise PrepError(f"symlink/nonregular in inventory {root}: {bad[:5]}")
    return {"root": str(root), "files": files, "dirs": sorted(dirs), "nodes": nodes, "count": len(files), "dir_count": len(dirs), "total_bytes": total, "inventory_sha256": jdigest(files)}


def check_baseline_work(cp: pathlib.Path, files: dict, pins: dict, *, with_inputs: bool, label: str) -> dict:
    exp = pins["exp782"]["files"]
    post = pins["post"]
    non_source_expected = set(post) - set(pins["old777"]["files"])
    input_paths = {i["dest"] for i in INPUT_PINS} if with_inputs else set()
    actual_non_source = set(files) - set(exp) - input_paths
    if actual_non_source != non_source_expected:
        raise PrepError(f"{label}: non-source path set mismatch")
    for rel, row in exp.items():
        a = files.get(rel)
        if a is None or a["bytes"] != row["bytes"] or a["sha256"] != row["sha256"] or a["mode"] != row["physical_mode"]:
            raise PrepError(f"{label}: 782 source mismatch {rel}")
    for rel in non_source_expected:
        a = files[rel]
        p = post[rel]
        if a["sha256"] != p["sha256"] or a["mode"] != p["phys"]:
            raise PrepError(f"{label}: retained mismatch {rel}")
    for rel, (sz, sha, mode) in KEY_PINS.items():
        a = files.get(rel)
        if a is None or a["bytes"] != sz or a["sha256"] != sha or a["mode"] != mode:
            raise PrepError(f"{label}: key pin mismatch {rel}")
    if with_inputs:
        for i in INPUT_PINS:
            a = files.get(i["dest"])
            if a is None or a["bytes"] != i["bytes"] or a["sha256"] != i["sha256"] or a["mode"] != "0o664":
                raise PrepError(f"{label}: input pin mismatch {i['dest']}")
    for rel in pins["gitonly_paths"]:
        if os.path.lexists(cp / rel) or rel in files or rel in exp or rel in post:
            raise PrepError(f"{label}: git-only path failure {rel}")
    for r in ROUTES:
        if os.path.lexists(cp / r["output"]):
            raise PrepError(f"{label}: output exists {r['output']}")
        for d in r["new_dirs"]:
            if os.path.lexists(cp / d):
                raise PrepError(f"{label}: output dir exists {d}")
    if any(rel.rsplit("/", 1)[-1] == "reader-surface-input-v2.json" for rel in files):
        raise PrepError(f"{label}: surface-named file present")
    if any("__pycache__" in rel or rel.endswith(".pyc") for rel in files):
        raise PrepError(f"{label}: pycache/pyc present")
    return {"source_782_ok": True, "retained_11577_ok": True, "inputs_expected": len(input_paths), "git_only_45_absent": True, "outputs_absent": True}


def derive_totals(files: dict, pins: dict, r2_bytes: dict) -> dict:
    exp = pins["exp782"]["files"]
    post = pins["post"]
    non_source = set(post) - set(pins["old777"]["files"])
    source_sum = sum(int(r["bytes"]) for r in exp.values())
    retained_sum = 0
    for rel in non_source:
        a = files.get(rel)
        if a is None or a["sha256"] != post[rel]["sha256"] or a["mode"] != post[rel]["phys"]:
            raise PrepError(f"retained row mismatch deriving bytes {rel}")
        retained_sum += int(a["bytes"])
    input_sum = sum(len(b) for b in r2_bytes.values())
    if input_sum != sum(i["bytes"] for i in INPUT_PINS):
        raise PrepError("input byte sum mismatch")
    pre, op = source_sum + retained_sum, source_sum + retained_sum + input_sum
    return {
        "derivation": "pinned 782 expected782 row bytes + pinned-sha/mode-verified 11577 retained row bytes in copy + pinned R2 input bytes",
        "source_782_rows": len(exp), "source_782_row_bytes_sum": source_sum,
        "retained_rows": len(non_source), "retained_11577_row_bytes_sum": retained_sum,
        "input_rows": len(INPUT_PINS), "input_r2_rows_bytes_sum": input_sum,
        "source_pre_input_expected_count": len(exp) + len(non_source),
        "source_pre_input_expected_bytes": pre,
        "operational_with_inputs_expected_count": len(exp) + len(non_source) + len(INPUT_PINS),
        "operational_with_inputs_expected_bytes": op,
    }


def prior_preserved() -> dict:
    out = {}
    for rel, sha in PRIOR.items():
        p = WS / rel
        if not p.is_file() or p.is_symlink() or s256_file(p) != sha:
            raise PrepError(f"prior attempt evidence changed/missing: {rel}")
        out[rel] = {"bytes": p.stat().st_size, "sha256": sha, "preserved": True}
    p = WS / V2_PARTIAL_COPY
    if not p.is_dir() or p.is_symlink():
        raise PrepError("v2 partial copy missing")
    out["v2_partial_copy_preserved_present"] = {"path": V2_PARTIAL_COPY, "present": True, "not_modified": True}
    return out


def verify_old_raw_refs() -> dict:
    p = WS / OLD_RAW_INDEX_REL
    if not p.is_file() or p.is_symlink():
        raise PrepError("old raw index missing")
    raw = json.loads(p.read_text())
    found = []

    def rec(x):
        if isinstance(x, dict):
            if all(k in x for k in REFS):
                found.append({k: x[k] for k in REFS})
            for v in x.values():
                rec(v)
        elif isinstance(x, list):
            for v in x:
                rec(v)
    rec(raw)
    if not found or any(f != REFS for f in found):
        raise PrepError(f"old raw ref names/values mismatch: {found[:1]}")
    head_raw = (WS / OLD_RAW_HEAD_REL).read_bytes()
    if head_raw != (HEAD + "\n").encode():
        raise PrepError(f"old raw HEAD mismatch {head_raw!r}")
    body = (WS / OLD_RAW_HEAD_COMMIT_REL).read_bytes()
    recomputed = hashlib.sha1(b"commit " + str(len(body)).encode() + b"\0" + body).hexdigest()
    if recomputed != HEAD:
        raise PrepError(f"old raw HEAD commit body OID mismatch {recomputed}")
    if not (WS / OLD_RAW_LSTREE_REL).is_file():
        raise PrepError("old raw ls-tree missing")
    return {
        "raw_index_rel": OLD_RAW_INDEX_REL,
        "raw_index_bytes": p.stat().st_size, "raw_index_sha256": s256_file(p),
        "refs": REFS, "ref_dict_occurrences_verified": len(found),
        "head_raw": HEAD + "\n", "head_commit_body_oid_recomputed": recomputed,
        "ls_tree_raw_bytes": (WS / OLD_RAW_LSTREE_REL).stat().st_size,
        "verified_before_start": True,
    }


def pypdf_visibility(scratch: pathlib.Path) -> dict:
    for d in ("iso-home", "iso-tmp"):
        if not (scratch / d).is_dir():
            os.makedirs(scratch / d)
    env = {
        "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
        "HOME": str(scratch / "iso-home"),
        "TMPDIR": str(scratch / "iso-tmp"),
        "LANG": "C", "LC_ALL": "C",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONUSERBASE": PYTHONUSERBASE,
    }
    code = "import json,sys,site,pypdf; print(json.dumps({'executable':sys.executable,'version':getattr(pypdf,'__version__',None),'file':getattr(pypdf,'__file__',None),'userbase':site.getuserbase(),'pythonpath_has_userbase':any('eariver/.local' in p for p in sys.path)}))"
    r = subprocess.run(["python3", "-B", "-c", code], cwd=str(scratch), env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise PrepError(f"pypdf visibility probe failed rc={r.returncode}: {r.stderr[:300]}")
    try:
        info = json.loads(r.stdout.strip())
    except Exception as exc:
        raise PrepError(f"pypdf visibility output invalid: {exc} {r.stdout[:200]!r}")
    if not info.get("file") or not str(info["file"]).startswith("/home/eariver/.local/") or not info.get("version"):
        raise PrepError(f"pypdf not visible from installed userbase: {info}")
    if info.get("userbase") != PYTHONUSERBASE:
        raise PrepError(f"pypdf userbase mismatch {info.get('userbase')}")
    return {"scratch": str(scratch), "env_subset": env, "probe_stdout": info, "visible": True, "product_imports": [], "command": ["python3", "-B", "-c", code]}


def state_profile_data(cp: pathlib.Path, pins: dict, require_inputs: bool = True) -> dict:
    out = {}
    for r in ROUTES:
        st, pr = json.loads((cp / r["state"]).read_text()), json.loads((cp / r["profile"]).read_text())
        o = {
            "issue_id": r["issue_id"],
            "state_rel": r["state"], "state_sha256": s256_file(cp / r["state"]), "state_mode": mstr((cp / r["state"]).lstat().st_mode),
            "state_lifecycle_data": st.get("lifecycle_state"), "state_issue_id_data": st.get("issue_id"),
            "profile_rel": r["profile"], "profile_sha256": s256_file(cp / r["profile"]),
            "profile_source_root_data": pr.get("paths", {}).get("source_root"),
            "profile_survey_root_data": pr.get("paths", {}).get("survey_root"),
            "input_rel": r["input"], "input_dest_exists": os.path.lexists(cp / r["input"]), "output_rel": r["output"],
        }
        if st.get("lifecycle_state") != "DRAFT_COMPLETE" or st.get("issue_id") != r["issue_id"]:
            raise PrepError(f"state data observation failed {r['key']}")
        if pr.get("paths", {}).get("source_root") != f"sources/{r['issue_id']}" or pr.get("paths", {}).get("survey_root") != ("surveys/weekly/2026-W34" if r["key"] == "W34" else "surveys/special/efficient-llm-2026"):
            raise PrepError(f"profile path data mismatch {r['key']}")
        if require_inputs:
            if not (cp / r["input"]).is_file() or (cp / r["input"]).is_symlink():
                raise PrepError(f"input missing {r['key']}")
            o["input_sha256"] = s256_file(cp / r["input"])
            o["input_issue_id_data"] = json.loads((cp / r["input"]).read_text()).get("issue_id")
            if o["input_issue_id_data"] != r["issue_id"]:
                raise PrepError(f"input issue_id mismatch {r['key']}")
        else:
            src_rel = WEEKLY_R2_REL if r["route"] == "weekly" else LONGFORM_R2_REL
            o["input_source_pin_sha256"] = PINS[src_rel][1]
            o["input_source_issue_id_data"] = json.loads(read_pin(src_rel).decode()).get("issue_id")
            if o["input_source_issue_id_data"] != r["issue_id"] or o["input_dest_exists"]:
                raise PrepError(f"source input state mismatch {r['key']}")
        out[r["key"]] = o
    return out


def _line_hits(text: str, needles: list) -> dict:
    lines = text.splitlines()
    out = {}
    for n in needles:
        hits = [i + 1 for i, line in enumerate(lines) if n in line]
        if not hits:
            raise PrepError(f"source behavior marker missing: {n!r}")
        out[n] = hits
    return out


def inspect_entrypoints(cp: pathlib.Path, pins: dict) -> dict:
    exp = pins["exp782"]["files"]
    out = {}
    for r in ROUTES:
        rel = r["script"]
        p = cp / rel
        data = p.read_bytes()
        row = exp.get(rel)
        if row is None or len(data) != row["bytes"] or s256_bytes(data) != row["sha256"]:
            raise PrepError(f"entrypoint hash mismatch {rel}")
        text = data.decode()
        flags, store_true = [], False
        tree = ast.parse(text)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument":
                if node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                    fl = node.args[0].value
                    flags.append(fl)
                    if fl == "--materialize-surface-only":
                        for kw in node.keywords:
                            if kw.arg == "action" and isinstance(kw.value, ast.Constant) and kw.value.value == "store_true":
                                store_true = True
        if sorted(set(flags)) != sorted(FLAGS) or not store_true:
            raise PrepError(f"entrypoint flags mismatch {rel}")
        if r["key"] == "W34":
            needles = ["publication/v2", "publication_root.mkdir(parents=True, exist_ok=True)", "core.write_json(surface_path, surface)", "structured_surface", "surface_sha256", "SURFACE_MATERIALIZED"]
            core_rel = "scripts/survey_production_v2.py"
            core_bytes = (cp / core_rel).read_bytes()
            core_row = exp.get(core_rel)
            if core_row is None or len(core_bytes) != core_row["bytes"] or s256_bytes(core_bytes) != core_row["sha256"]:
                raise PrepError("core writer hash mismatch")
            core_text = core_bytes.decode()
            core_hits = _line_hits(core_text, ["def write_json", "path.parent.mkdir(parents=True, exist_ok=True)", "path.write_bytes(json_bytes(data))"])
            behavior = {
                "post_modes": {"file": r["file_mode"], "dirs": r["dir_mode"], "child_umask": "0o002",
                               "source_basis": "survey_production_v2.write_json -> Path.write_bytes default 0666&~0002 = 0664; mkdir default 0777&~0002 = 0775",
                               "core_script": core_rel, "core_sha256": s256_bytes(core_bytes), "core_lines": core_hits},
                "expected_dirs": r["new_dirs"], "expected_output_mode": r["file_mode"],
            }
        else:
            needles = ["\"publication\" / \"v2\"", "publication_root.mkdir(parents=True, exist_ok=True)", "_write_bytes_exclusive(surface_path", "os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)", "structured_surface", "surface_sha256", "SURFACE_MATERIALIZED"]
            behavior = {
                "post_modes": {"file": r["file_mode"], "dirs": r["dir_mode"], "child_umask": "0o002",
                               "source_basis": "_write_bytes_exclusive os.open(...,0o644) under umask 0o002 = 0644; mkdir default 0777&~0002 = 0775"},
                "expected_dirs": r["new_dirs"], "expected_output_mode": r["file_mode"],
            }
        hits = _line_hits(text, needles)
        out[r["key"]] = {
            "script": rel, "bytes": len(data), "sha256": s256_bytes(data), "sha256_pin": row["sha256"],
            "flags": sorted(set(flags)), "materialize_surface_store_true": store_true,
            "source_markers_line_numbers": hits,
            "stdout_schema": sorted(STDOUT_KEYS), "status": "SURFACE_MATERIALIZED",
            "canonical_output": r["output"],
            "behavior": behavior,
            "invocation_form": ["python3", "-m", r["mod"], "--repo-root", "<abs-copy>", "--state", "<abs-state>", "--input", "<abs-input>", "--materialize-surface-only"],
        }
    return out


def cmd_inspect(args) -> int:
    out_path = pathlib.Path(args.out) if args.out else PREP / "pre-run-inspection.json"
    if out_path.exists():
        raise PrepError(f"refusing existing inspection output {out_path}")
    pins = load_pins()
    prior = prior_preserved()
    rawrefs = verify_old_raw_refs()
    src = WS / SOURCE_REL
    w = walk_tree(src, skip_root_git=True)
    g = walk_tree(src / ".git", skip_root_git=False)
    ck = check_baseline_work(src, w["files"], pins, with_inputs=False, label="inspect-source")
    r2 = {"weekly": read_pin(WEEKLY_R2_REL), "longform": read_pin(LONGFORM_R2_REL)}
    derived = derive_totals(w["files"], pins, r2)
    if w["count"] != derived["source_pre_input_expected_count"] or w["total_bytes"] != derived["source_pre_input_expected_bytes"]:
        raise PrepError(f"derived totals mismatch actual={w['count']}/{w['total_bytes']} derived={derived}")
    if (src / ".git/HEAD").read_text() != HEAD + "\n":
        raise PrepError("source HEAD raw mismatch")
    ep = inspect_entrypoints(src, pins)
    sp = state_profile_data(src, pins, require_inputs=False)
    sc = pathlib.Path("/tmp/opencode") / f"reader-real-v3-inspect-{stamp()}"
    if sc.exists():
        raise PrepError("inspect scratch exists")
    os.makedirs(sc)
    pypdf = pypdf_visibility(sc)
    out = {
        "schema": "rephase-1-reader-real-prep-v3-inspection-v1",
        "status": "INSPECTION_PASS",
        "utc": utc(),
        "script_sha256": s256_file(SCRIPT),
        "workspace": str(WS),
        "source_copy": str(src),
        "prior_attempts_preserved": prior,
        "old_raw_refs_verified_before_start": rawrefs,
        "pins": {k: {"bytes": v[0], "sha256": v[1]} for k, v in PINS.items()},
        "source_before": {
            "worktree_count": w["count"], "worktree_bytes": w["total_bytes"], "worktree_inventory_sha256": w["inventory_sha256"], "worktree_dirs": w["dir_count"],
            "git_count": g["count"], "git_bytes": g["total_bytes"], "git_inventory_sha256": g["inventory_sha256"], "head_raw": HEAD + "\n",
        },
        "baseline_checks": ck,
        "derived_totals": derived,
        "entrypoints": ep,
        "pypdf_visibility": pypdf,
        "state_profile_data_observation_only": sp,
        "stale_assumptions_fixed": [
            {"old_literal": 349249197, "meaning": "pre-input source worktree bytes (4daf baseline)", "fixed_by": "derived.source_pre_input_expected_bytes"},
            {"old_literal": 349576084, "meaning": "with-inputs operational baseline bytes", "fixed_by": "derived.operational_with_inputs_expected_bytes"},
        ],
        "git_plan": {
            "direct": ["cat-file commit <oid> raw body -> recompute sha1('commit <len>\\0'+body)==oid", "parse tree/parents from commit body", "cat-file commit HEAD->4daf->004269->2454->deaa bounded exact parent/tree checks", "recovery separate ref, no ancestry assumption", "direct HEAD/refs file reads", "ls-tree -r -z <tree> committed blob equality"],
            "forbidden_not_run": ["show", "log", "rev-list", "merge-base", "for-each-ref", "symbolic-ref", "rev-parse"],
        },
        "boundary": "Read-only inspection; no copy, no writer, no reconstruct Git, no network, no project imports, no subagents.",
    }
    write_json_x(out_path, out)
    print(json.dumps({"status": "INSPECTION_PASS", "out": str(out_path), "derived": derived, "pypdf": pypdf["probe_stdout"], "entrypoint_modes": {k: v["behavior"]["post_modes"] for k, v in ep.items()}}, ensure_ascii=False, indent=2))
    return 0


def copy_tree(src: pathlib.Path, dst: pathlib.Path) -> None:
    st = src.lstat()
    if src.is_symlink() or not stat.S_ISDIR(st.st_mode):
        raise PrepError(f"bad copy source {src}")
    os.mkdir(dst)
    for e in sorted(os.scandir(src), key=lambda x: x.name):
        s, d = pathlib.Path(e.path), dst / e.name
        x = e.stat(follow_symlinks=False)
        if stat.S_ISDIR(x.st_mode):
            copy_tree(s, d)
        elif stat.S_ISREG(x.st_mode):
            fi = os.open(s, os.O_RDONLY)
            try:
                fo = os.open(d, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            except Exception:
                os.close(fi)
                raise
            try:
                while True:
                    b = os.read(fi, 1 << 20)
                    if not b:
                        break
                    off = 0
                    while off < len(b):
                        n = os.write(fo, b[off:])
                        if n <= 0:
                            raise PrepError("short copy write")
                        off += n
            finally:
                os.close(fi)
                os.close(fo)
            os.chmod(d, stat.S_IMODE(x.st_mode))
            os.utime(d, ns=(x.st_atime_ns, x.st_mtime_ns))
        else:
            raise PrepError(f"nonregular copy {s}")
    os.chmod(dst, stat.S_IMODE(st.st_mode))
    os.utime(dst, ns=(st.st_atime_ns, st.st_mtime_ns))


def git_structure(cp: pathlib.Path, src: pathlib.Path) -> dict:
    gd = cp / ".git"
    if gd.is_symlink() or not gd.is_dir():
        raise PrepError("new .git missing/symlink")
    real, wsgit, srcgit = os.path.realpath(gd), os.path.realpath(WS / ".git"), os.path.realpath(src / ".git")
    if real != str(gd.resolve()) or real == wsgit or real.startswith(wsgit + os.sep) or real == srcgit:
        raise PrepError("new .git not independent")
    if os.path.lexists(gd / "commondir") or os.path.lexists(gd / "objects/info/alternates"):
        raise PrepError("new .git commondir/alternates")
    if s256_file(gd / "config") != CONFIG_SHA or s256_file(gd / "config.worktree") != CONFIG_WT_SHA:
        raise PrepError("new config hash mismatch")
    if (gd / "config").read_bytes() != (src / ".git/config").read_bytes() or (gd / "config.worktree").read_bytes() != (src / ".git/config.worktree").read_bytes():
        raise PrepError("new config differs from source")
    if sorted(os.listdir(gd / "hooks")) != sorted(HOOKS):
        raise PrepError("new hooks mismatch")
    if (gd / "shallow").read_text().strip() != SHALLOW or (gd / "HEAD").read_text() != HEAD + "\n" or os.path.lexists(gd / "index.lock"):
        raise PrepError("new shallow/HEAD/lock mismatch")
    return {"git_dir": str(gd), "realpath": real, "independent": True, "config_sha256": CONFIG_SHA, "config_worktree_sha256": CONFIG_WT_SHA, "hooks_sample_only": True, "commondir": False, "alternates": False, "shallow": SHALLOW, "head_raw": HEAD + "\n"}


def git_env(scratch: pathlib.Path) -> dict:
    return {
        "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
        "HOME": str(scratch / "iso-home"), "TMPDIR": str(scratch / "iso-tmp"),
        "LANG": "C", "LC_ALL": "C",
        "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0",
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
    }


def run_git(gd: pathlib.Path, wt: pathlib.Path, scratch: pathlib.Path, args: list, label: str, raw_dir: pathlib.Path | None = None) -> dict:
    env = git_env(scratch)
    argv = ["git", f"--git-dir={gd}", f"--work-tree={wt}", "--no-pager", *args]
    cwd = scratch / "git-cwd"
    t0 = utc()
    p = subprocess.Popen(argv, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = p.communicate(timeout=120)
    t1 = utc()
    rec = {"label": label, "argv": argv, "cwd": str(cwd), "env": env, "pid": p.pid, "returncode": p.returncode, "started_utc": t0, "ended_utc": t1, "stdout_bytes": len(out), "stdout_sha256": s256_bytes(out), "stderr_bytes": len(err), "stderr_sha256": s256_bytes(err)}
    if raw_dir is not None:
        raw_dir.mkdir(parents=True, exist_ok=True)
        (raw_dir / f"{label}.stdout.bin").write_bytes(out)
        (raw_dir / f"{label}.stderr.bin").write_bytes(err)
        (raw_dir / f"{label}.meta.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    if p.returncode != 0:
        raise PrepError(f"git failed {label} rc={p.returncode} {err[:200]!r}")
    return {"record": rec, "stdout": out, "stderr": err}


def read_refs_direct(git_dir: pathlib.Path) -> dict:
    refs = {}
    rr = git_dir / "refs"
    for p in sorted(rr.rglob("*")):
        if p.is_file():
            rel = "refs/" + p.relative_to(rr).as_posix()
            v = p.read_text().strip()
            if not (len(v) == 40 and all(c in "0123456789abcdef" for c in v)):
                raise PrepError(f"bad loose ref {rel}: {v!r}")
            refs[rel] = v
    pp = git_dir / "packed-refs"
    if pp.exists():
        for line in pp.read_text().splitlines():
            if not line or line.startswith("#") or line.startswith("^"):
                continue
            oid, name = line.split(" ", 1)
            if not (len(oid) == 40 and all(c in "0123456789abcdef" for c in oid)):
                raise PrepError(f"bad packed ref {line}")
            refs[name] = oid
    return refs


def parse_commit_body(body: bytes, oid: str) -> dict:
    recomputed = hashlib.sha1(b"commit " + str(len(body)).encode() + b"\0" + body).hexdigest()
    if recomputed != oid:
        raise PrepError(f"commit object OID recompute mismatch {oid} != {recomputed}")
    header = body.split(b"\n\n", 1)[0].decode("utf-8", "replace")
    lines = header.splitlines()
    tree = [line[5:].strip() for line in lines if line.startswith("tree ")]
    parents = [line[7:].strip() for line in lines if line.startswith("parent ")]
    if len(tree) != 1 or not (len(tree[0]) == 40 and all(c in "0123456789abcdef" for c in tree[0])):
        raise PrepError(f"commit {oid} malformed tree header: {tree[:2]}")
    for p in parents:
        if len(p) != 40 or any(c not in "0123456789abcdef" for c in p):
            raise PrepError(f"commit {oid} malformed parent: {p!r}")
    return {"oid": oid, "oid_recomputed": recomputed, "body_bytes": len(body), "body_sha256": s256_bytes(body), "tree": tree[0], "parents": parents, "header_lines": [l for l in lines if l.startswith(("tree ", "parent ", "author ", "committer "))][:6]}


def verify_git_readonly(cp: pathlib.Path, src: pathlib.Path, files: dict, pins: dict, scratch: pathlib.Path, raw_dir: pathlib.Path | None) -> dict:
    gd = cp / ".git"
    st = git_structure(cp, src)
    if (gd / "HEAD").read_bytes() != (HEAD + "\n").encode():
        raise PrepError("HEAD file mismatch")
    refs = read_refs_direct(gd)
    if refs != REFS:
        raise PrepError(f"direct refs mismatch {refs}")
    recs = []
    def g(label, args):
        r = run_git(gd, cp, scratch, args, label, raw_dir)
        recs.append(r["record"])
        return r["stdout"]
    expected = {
        HEAD: (TREE, [PARENT]),
        PARENT: (PARENT_TREE, [APPROVAL]),
        APPROVAL: (APPROVAL_TREE, [REVIEWED]),
        REVIEWED: (REVIEWED_TREE, [BASE_RETENTION]),
    }
    infos = {}
    for oid in [HEAD, PARENT, APPROVAL, REVIEWED, BASE_RETENTION, RECOVERY]:
        body = g(f"cat-file-commit-{oid[:12]}", ["cat-file", "commit", oid])
        info = parse_commit_body(body, oid)
        if oid in expected:
            if info["tree"] != expected[oid][0] or info["parents"] != expected[oid][1]:
                raise PrepError(f"bounded chain mismatch at {oid}: tree={info['tree']} parents={info['parents']}")
        infos[oid] = info
    if len({HEAD, PARENT, APPROVAL, REVIEWED, BASE_RETENTION, RECOVERY}) != 6:
        raise PrepError("anchor commits not distinct")
    lsraw = g("ls-tree-tree", ["ls-tree", "-r", "-z", TREE])
    entries = {}
    for row in lsraw.split(b"\0"):
        if not row:
            continue
        left, p = row.split(b"\t", 1)
        mode, typ, oid = left.split(b" ", 2)
        entries[p.decode()] = {"mode": mode.decode(), "type": typ.decode(), "oid": oid.decode()}
    exp = pins["exp782"]["files"]
    matched = 0
    for rel, row in exp.items():
        e = entries.get(rel)
        if e is None or e["type"] != "blob" or e["mode"] != row["git_mode"]:
            raise PrepError(f"committed tree entry mismatch {rel}")
        data = (cp / rel).read_bytes()
        if e["oid"] != git_blob_sha1(data) or len(data) != row["bytes"] or s256_bytes(data) != row["sha256"]:
            raise PrepError(f"committed blob equality failed {rel}")
        matched += 1
    tree_only = sorted(set(entries) - set(files))
    if tree_only != sorted(pins["gitonly_paths"]):
        raise PrepError(f"tree-only mismatch {len(tree_only)}")
    disk_only = sorted(set(files) - set(entries))
    return {
        "git_structure": st, "head_file_raw": HEAD + "\n", "refs_direct": refs, "refs_exact_expected": True,
        "bounded_chain": {"HEAD": infos[HEAD], "4daf": infos[PARENT], "004269": infos[APPROVAL], "2454": infos[REVIEWED], "deaa": infos[BASE_RETENTION]},
        "bounded_chain_parent_edges": ["HEAD->4daf", "4daf->004269", "004269->2454", "2454->deaa"],
        "recovery": {"separate_ref": "refs/heads/codex/rephase-candidate-recovery", "object": RECOVERY, "commit_info": infos[RECOVERY], "ancestry_assumed": False, "ancestry_tested": False},
        "committed_source_records": {"matched": matched, "expected": 782, "tree_entry_count": len(entries), "tree_only_45": True, "tree_sha256_of_raw": s256_bytes(lsraw)},
        "disk_only_count": len(disk_only), "disk_only_paths": disk_only,
        "revised_walks_run": [], "git_commands": recs,
    }


def cmd_setup(args) -> int:
    insp_path = PREP / "pre-run-inspection.json"
    if not insp_path.is_file():
        raise PrepError("inspection must run before setup")
    insp = json.loads(insp_path.read_text())
    if insp.get("status") != "INSPECTION_PASS":
        raise PrepError("inspection not PASS")
    st = stamp()
    src = WS / SOURCE_REL
    base = WS / ".rephase-1-editorial-runtime" / f"reader-real-{st}"
    cp = base / "candidate-work"
    scratch = pathlib.Path("/tmp/opencode") / f"reader-real-v3-setup-{st}"
    ev_path, id_path, inv_dir, raw_git = PREP / "setup-evidence.json", PREP / "copy-identity.json", PREP / "inventories", PREP / "raw-git-setup"
    for p in (ev_path, id_path, inv_dir, raw_git, base, scratch):
        if p.exists() or os.path.lexists(p):
            raise PrepError(f"refusing existing path {p}")
    if not src.is_dir() or src.is_symlink():
        raise PrepError("source missing")
    pins = load_pins()
    prior = prior_preserved()
    os.makedirs(scratch)
    for d in ("git-cwd", "iso-home", "iso-tmp"):
        os.mkdir(scratch / d)
    os.mkdir(inv_dir)
    evidence = {"schema": "rephase-1-reader-real-prep-v3-setup-v1", "status": "RUNNING", "result": None, "started_utc": utc(), "stamp": st, "source": str(src), "base": str(base), "candidate_work": str(cp), "scratch": str(scratch), "inspection_sha256": s256_file(insp_path), "pins": {k: {"bytes": v[0], "sha256": v[1]} for k, v in PINS.items()}, "checks": {}}
    try:
        src_w0 = walk_tree(src)
        src_g0 = walk_tree(src / ".git", skip_root_git=False)
        if src_w0["inventory_sha256"] != insp["source_before"]["worktree_inventory_sha256"] or src_g0["inventory_sha256"] != insp["source_before"]["git_inventory_sha256"]:
            raise PrepError("source drift since inspection")
        ck = check_baseline_work(src, src_w0["files"], pins, with_inputs=False, label="setup-source")
        r2 = {"weekly": read_pin(WEEKLY_R2_REL), "longform": read_pin(LONGFORM_R2_REL)}
        derived = derive_totals(src_w0["files"], pins, r2)
        if derived != insp["derived_totals"]:
            raise PrepError("derived totals differ from inspection")
        if src_w0["count"] != derived["source_pre_input_expected_count"] or src_w0["total_bytes"] != derived["source_pre_input_expected_bytes"] or (src / ".git/HEAD").read_text() != HEAD + "\n":
            raise PrepError("source derived/count/head mismatch")
        os.mkdir(base)
        copy_tree(src, cp)
        new_w = walk_tree(cp)
        new_g = walk_tree(cp / ".git", skip_root_git=False)
        if new_w["files"] != src_w0["files"] or new_w["dirs"] != src_w0["dirs"] or new_g["files"] != src_g0["files"] or new_g["dirs"] != src_g0["dirs"]:
            raise PrepError("copy differs from source")
        src_inodes = {(v["dev"], v["ino"]) for v in src_w0["nodes"].values()} | {(v["dev"], v["ino"]) for v in src_g0["nodes"].values()}
        new_inodes = {(v["dev"], v["ino"]) for v in new_w["nodes"].values()} | {(v["dev"], v["ino"]) for v in new_g["nodes"].values()}
        if src_inodes & new_inodes or sum(1 for v in new_w["files"].values() if v["nlink"] > 1) or sum(1 for v in new_g["files"].values() if v["nlink"] > 1):
            raise PrepError("inode separation/nlink failed")
        gs = git_structure(cp, src)
        gitv = verify_git_readonly(cp, src, new_w["files"], pins, scratch, raw_git)
        new_w2 = walk_tree(cp); new_g2 = walk_tree(cp / ".git", skip_root_git=False); src_w2 = walk_tree(src); src_g2 = walk_tree(src / ".git", skip_root_git=False)
        if new_w2["files"] != new_w["files"] or new_g2["files"] != new_g["files"] or new_g2["nodes"] != new_g["nodes"] or src_w2["files"] != src_w0["files"] or src_g2["files"] != src_g0["files"] or src_w2["nodes"] != src_w0["nodes"] or src_g2["nodes"] != src_g0["nodes"]:
            raise PrepError("preservation after Git checks failed")
        placed = []
        for item in INPUT_PINS:
            data = r2[item["route"]]
            if len(data) != item["bytes"] or s256_bytes(data) != item["sha256"]:
                raise PrepError("input pin mismatch")
            dest = cp / item["dest"]
            os.mkdir(dest.parent, 0o775); os.chmod(dest.parent, 0o775)
            write_bytes_x(dest, data, 0o664)
            if s256_file(dest) != item["sha256"] or len(dest.read_bytes()) != item["bytes"]:
                raise PrepError("input copy verify failed")
            placed.append({"issue_id": item["issue_id"], "route": item["route"], "dest_rel": item["dest"], "sha256": item["sha256"], "bytes": item["bytes"], "mode": "0o664", "dir_mode": "0o775"})
        final_w = walk_tree(cp); final_g = walk_tree(cp / ".git", skip_root_git=False)
        check_baseline_work(cp, final_w["files"], pins, with_inputs=True, label="setup-final")
        if final_w["count"] != derived["operational_with_inputs_expected_count"] or final_w["total_bytes"] != derived["operational_with_inputs_expected_bytes"]:
            raise PrepError(f"final derived totals mismatch actual={final_w['count']}/{final_w['total_bytes']} derived={derived}")
        if set(final_w["files"]) != (set(src_w0["files"]) | {i["dest"] for i in INPUT_PINS}):
            raise PrepError("final path set mismatch")
        if final_g["files"] != new_g["files"] or final_g["nodes"] != new_g["nodes"]:
            raise PrepError(".git changed after inputs")
        final_inodes = {(v["dev"], v["ino"]) for v in final_w["nodes"].values()} | {(v["dev"], v["ino"]) for v in final_g["nodes"].values()}
        src_w3 = walk_tree(src); src_g3 = walk_tree(src / ".git", skip_root_git=False)
        if src_inodes & final_inodes or src_w3["files"] != src_w0["files"] or src_g3["files"] != src_g0["files"] or src_w3["nodes"] != src_w0["nodes"] or src_g3["nodes"] != src_g0["nodes"]:
            raise PrepError("source preservation/inode failed")
        if src_w3["total_bytes"] != derived["source_pre_input_expected_bytes"] or final_w["total_bytes"] != derived["operational_with_inputs_expected_bytes"]:
            raise PrepError("derived total recheck failed")
        bw = {"schema": "rephase-1-reader-real-prep-v3-baseline-worktree-v1", "created_utc": utc(), "copy_root": str(cp), "count": final_w["count"], "total_bytes": final_w["total_bytes"], "inventory_sha256": final_w["inventory_sha256"], "dirs": final_w["dirs"], "files": final_w["files"]}
        bg = {"schema": "rephase-1-reader-real-prep-v3-baseline-git-v1", "created_utc": utc(), "git_dir": str(cp / ".git"), "count": final_g["count"], "total_bytes": final_g["total_bytes"], "inventory_sha256": final_g["inventory_sha256"], "dirs": final_g["dirs"], "files": final_g["files"]}
        bwp, bgp = inv_dir / "operational-baseline-worktree-inventory.json", inv_dir / "operational-baseline-git-inventory.json"
        write_json_x(bwp, bw); write_json_x(bgp, bg)
        hg = pathlib.Path("/home/eariver/.gitconfig")
        hb = {"bytes": hg.stat().st_size, "sha256": s256_file(hg), "mtime_ns": hg.stat().st_mtime_ns} if hg.exists() else None
        spd = state_profile_data(cp, pins, require_inputs=True)
        ha = {"bytes": hg.stat().st_size, "sha256": s256_file(hg), "mtime_ns": hg.stat().st_mtime_ns} if hg.exists() else None
        if hb != ha:
            raise PrepError("HOME gitconfig changed")
        evidence["checks"] = {
            "prior_attempts_preserved": prior, "source_before": {"count": src_w0["count"], "bytes": src_w0["total_bytes"], "inventory_sha256": src_w0["inventory_sha256"], "git_count": src_g0["count"], "git_bytes": src_g0["total_bytes"], "git_inventory_sha256": src_g0["inventory_sha256"]},
            "source_checks": ck, "derived_totals": derived,
            "copy": {"worktree_count": new_w["count"], "worktree_bytes": new_w["total_bytes"], "worktree_equal_source": True, "git_count": new_g["count"], "git_bytes": new_g["total_bytes"], "git_equal_source": True},
            "inode_separation_initial": {"source_nodes": len(src_inodes), "new_nodes": len(new_inodes), "overlap": 0, "new_files_nlink_gt1": 0},
            "git_structure": gs, "git_verification": gitv, "post_git_preservation": {"new_unchanged": True, "source_unchanged": True},
            "inputs": placed,
            "final": {"count": final_w["count"], "bytes": final_w["total_bytes"], "inventory_sha256": final_w["inventory_sha256"], "git_count": final_g["count"], "git_bytes": final_g["total_bytes"], "git_inventory_sha256": final_g["inventory_sha256"], "all_new_files_nlink_one": True, "inode_separation_final_overlap": 0, "git_only_absent": True, "outputs_absent": True},
            "baseline_inventories": {"worktree": {"rel": str(bwp.relative_to(WS)), "bytes": bwp.stat().st_size, "sha256": s256_file(bwp), "entries": final_w["count"], "inventory_sha256": final_w["inventory_sha256"]}, "git": {"rel": str(bgp.relative_to(WS)), "bytes": bgp.stat().st_size, "sha256": s256_file(bgp), "entries": final_g["count"], "inventory_sha256": final_g["inventory_sha256"]}},
            "state_profile_data": spd, "home_gitconfig_before": hb, "home_gitconfig_after": ha, "home_gitconfig_unchanged": True,
        }
        evidence.update({"status": "SETUP_COMPLETE", "result": "PASS", "finished_utc": utc(), "tooling": {"script": str(SCRIPT), "script_sha256": s256_file(SCRIPT), "python": platform.python_version(), "project_imports": [], "network": False, "subagents": False, "reconstruct_git": False, "git_commands": "direct cat-file commit / ls-tree / direct HEAD+refs reads only; no revision walks; scrubbed env; no lazy fetch"}})
        write_json_x(ev_path, evidence)
        ident = {"schema": "rephase-1-reader-real-prep-v3-copy-identity-v1", "stamp": st, "created_utc": evidence["finished_utc"], "source": str(src), "base": str(base), "candidate_work": str(cp), "git_dir": str(cp / ".git"), "head": HEAD, "parent": PARENT, "tree": TREE, "refs": REFS, "anchors": {"approval": APPROVAL, "approval_tree": APPROVAL_TREE, "reviewed": REVIEWED, "reviewed_tree": REVIEWED_TREE, "base_retention": BASE_RETENTION, "recovery": RECOVERY, "recovery_ancestry_assumed": False}, "inspection_sha256": evidence["inspection_sha256"], "setup_evidence_sha256": s256_file(ev_path), "script_sha256": s256_file(SCRIPT), "baseline_worktree": evidence["checks"]["baseline_inventories"]["worktree"], "baseline_git": evidence["checks"]["baseline_inventories"]["git"], "derived_totals": derived, "routes": ROUTES, "inputs": INPUT_PINS, "pypdf_userbase": PYTHONUSERBASE}
        write_json_x(id_path, ident)
        print(json.dumps({"status": "SETUP_COMPLETE", "result": "PASS", "candidate_work": str(cp), "stamp": st, "worktree_files": final_w["count"], "worktree_bytes": final_w["total_bytes"], "git_files": final_g["count"], "derived_totals": derived, "setup_evidence": str(ev_path), "copy_identity": str(id_path), "script_sha256": s256_file(SCRIPT)}, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        fail = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc(), "utc": utc()}
        evidence.update({"status": "SETUP_FAILED", "result": "FAIL", "failure": fail, "finished_utc": utc()})
        try:
            if PREP.is_dir() and not ev_path.exists():
                write_json_x(ev_path, evidence)
        except Exception:
            pass
        print(json.dumps({"status": "SETUP_FAILED", "failure": fail}, indent=2), file=sys.stderr)
        return 1


def build_commands(cp: pathlib.Path) -> dict:
    cmds = {}
    for r in ROUTES:
        cmds[r["key"]] = {
            "route": r["route"], "issue_id": r["issue_id"],
            "argv": ["python3", "-m", r["mod"], "--repo-root", str(cp), "--state", str(cp / r["state"]), "--input", str(cp / r["input"]), "--materialize-surface-only"],
            "cwd": str(cp),
            "env_template": {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "HOME": "{run_scratch}/iso-home", "TMPDIR": "{run_scratch}/iso-tmp", "LANG": "C", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": PYTHONUSERBASE, "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"},
            "child_umask": "0o002", "timeout_sec": TIMEOUT_SEC, "term_grace_sec": TERM_GRACE_SEC,
            "supervision": "Popen(start_new_session=True); monotonic 1200s; owned pgid; TERM then 5s grace then KILL; wait/reap; stop on failure preserve partial",
            "marker": f"run_dir/raw-marker-{r['key']}.json",
            "canonical_output": str(cp / r["output"]), "canonical_output_rel": r["output"],
            "allowed_new_dirs": [str(cp / d) for d in r["new_dirs"]], "allowed_new_dirs_rel": r["new_dirs"],
            "expected_stdout_json_keys": sorted(STDOUT_KEYS), "expected_status": "SURFACE_MATERIALIZED",
            "expected_post_modes": {"file": r["file_mode"], "dirs": r["dir_mode"], "child_umask": "0o002"},
        }
    return cmds


def cmd_plan(args) -> int:
    plan_path = PREP / "plan.json"
    if plan_path.exists():
        raise PrepError("plan exists")
    setup_p, ident_p, insp_p = PREP / "setup-evidence.json", PREP / "copy-identity.json", PREP / "pre-run-inspection.json"
    for p in (setup_p, ident_p, insp_p):
        if not p.is_file():
            raise PrepError(f"missing {p}")
    setup = json.loads(setup_p.read_text()); ident = json.loads(ident_p.read_text()); insp = json.loads(insp_p.read_text())
    if setup.get("status") != "SETUP_COMPLETE" or insp.get("status") != "INSPECTION_PASS":
        raise PrepError("setup/inspection not PASS")
    cp = pathlib.Path(ident["candidate_work"])
    if cp != WS / ".rephase-1-editorial-runtime" / f"reader-real-{ident['stamp']}" / "candidate-work":
        raise PrepError("copy identity mismatch")
    for key in ("baseline_worktree", "baseline_git"):
        x = ident[key]
        p = WS / x["rel"]
        if not p.is_file() or p.stat().st_size != x["bytes"] or s256_file(p) != x["sha256"]:
            raise PrepError(f"baseline inventory pin mismatch {key}")
    plan = {
        "schema": "rephase-1-reader-real-prep-v3-plan-v1",
        "created_utc": utc(),
        "status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION",
        "script_path": str(SCRIPT), "script_sha256": s256_file(SCRIPT),
        "inspection_sha256": s256_file(insp_p), "setup_evidence_sha256": s256_file(setup_p),
        "copy_identity": ident, "derived_totals": setup["checks"]["derived_totals"],
        "baseline_worktree_inventory": ident["baseline_worktree"], "baseline_git_inventory": ident["baseline_git"],
        "routes": ROUTES, "commands": build_commands(cp), "execution_order": ["W34", "SP"],
        "sp_rule": "SP marker/preflight/launch only after W34 child exit0 and full W34 post verification; SP baseline is exact W34 post including canonical surface SHA.",
        "supervision": {"timeout_sec": TIMEOUT_SEC, "term_grace_sec": TERM_GRACE_SEC, "child_umask": "0o002", "new_session": True, "kill_only_owned_pgid": True, "term": "SIGTERM", "kill": "SIGKILL", "wait_reap": True, "stop_on_any_failure": True, "retry_allowed": False, "cleanup_allowed": False},
        "markers": {"per_child_exclusive_before_preflight": True, "W34": "raw-marker-W34.json", "SP": "raw-marker-SP.json", "created_in_run_dir_not_copy": True},
        "inventory_rules": {"pre_post": "full worktree relative path, bytes, sha256, mode, nlink; no symlinks/hardlink aliases; preexisting inode/mtime unchanged", "W34_allowed_delta": {"new_files": [ROUTES[0]["output"]], "new_dirs": ROUTES[0]["new_dirs"], "file_mode": ROUTES[0]["file_mode"], "dir_mode": ROUTES[0]["dir_mode"]}, "SP_allowed_delta": {"new_files": [ROUTES[1]["output"]], "new_dirs": ROUTES[1]["new_dirs"], "file_mode": ROUTES[1]["file_mode"], "dir_mode": ROUTES[1]["dir_mode"]}, "states_inputs_source782_git_unchanged": True},
        "entrypoints_verified_from_source": insp["entrypoints"],
        "pypdf_environment": {"PYTHONUSERBASE": PYTHONUSERBASE, "isolated_home": "{run_scratch}/iso-home", "checked_visible_before_operation": True, "inspect_probe": insp.get("pypdf_visibility")},
        "data_preflight": {"W34": "NOT_RUN_AT_PLAN_TIME", "SP": "DEFERRED_PENDING_W34_POST"},
        "independent_confirmation": {"required_before_execute": True, "schema_version": CONFIRM_SCHEMA, "required_fields": {"verdict": "PASS", "independent_of_author_and_implementer": True, "plan_sha256": "<sha256 of plan.json>", "script_sha256": "<script_sha256>", "baseline_worktree_inventory_sha256": ident["baseline_worktree"]["sha256"], "baseline_git_inventory_sha256": ident["baseline_git"]["sha256"], "approved_routes": ["W34", "SP"]}, "status": "PENDING"},
        "boundary": "No writer executed; no semantic validation/PDF/commit; offline stdlib prep; direct commit/ref Git checks only.",
    }
    write_json_x(plan_path, plan)
    print(json.dumps({"status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION", "plan": str(plan_path), "plan_sha256": s256_file(plan_path), "script_sha256": plan["script_sha256"], "derived_totals": plan["derived_totals"]}, indent=2))
    return 0


def verify_plan_commands(plan: dict, cp: pathlib.Path, pins: dict, source_ep: dict) -> dict:
    exp_cmds = build_commands(cp)
    out = {}
    for r in ROUTES:
        key = r["key"]
        got, exp = plan["commands"][key], exp_cmds[key]
        if got["argv"] != exp["argv"] or got["cwd"] != exp["cwd"] or got["canonical_output"] != exp["canonical_output"] or got["allowed_new_dirs"] != exp["allowed_new_dirs"] or got["expected_post_modes"] != exp["expected_post_modes"]:
            raise PrepError(f"planned command/behavior mismatch {key}")
        flags = [x for x in got["argv"] if x.startswith("--")]
        if sorted(flags) != sorted(["--repo-root", "--state", "--input", "--materialize-surface-only"]):
            raise PrepError(f"planned flags mismatch {key}: {flags}")
        if got["timeout_sec"] != TIMEOUT_SEC or got["term_grace_sec"] != TERM_GRACE_SEC or got["expected_stdout_json_keys"] != sorted(STDOUT_KEYS) or got["expected_status"] != "SURFACE_MATERIALIZED":
            raise PrepError(f"planned timeout/stdout mismatch {key}")
        if got["env_template"].get("PYTHONUSERBASE") != PYTHONUSERBASE or got["env_template"].get("PYTHONDONTWRITEBYTECODE") != "1" or got["env_template"].get("GIT_NO_LAZY_FETCH") != "1":
            raise PrepError(f"planned env mismatch {key}")
        if got["expected_post_modes"] != source_ep[key]["behavior"]["post_modes"] and not (
            got["expected_post_modes"]["file"] == source_ep[key]["behavior"]["post_modes"]["file"]
            and got["expected_post_modes"]["dirs"] == source_ep[key]["behavior"]["post_modes"]["dirs"]
            and got["expected_post_modes"]["child_umask"] == source_ep[key]["behavior"]["post_modes"]["child_umask"]
        ):
            raise PrepError(f"planned post modes differ from source {key}")
        if got["allowed_new_dirs_rel"] != source_ep[key]["behavior"]["expected_dirs"] or got["expected_post_modes"]["file"] != source_ep[key]["behavior"]["expected_output_mode"]:
            raise PrepError(f"planned dirs/mode differ from source {key}")
        for p in (got["argv"][got["argv"].index("--state") + 1], got["argv"][got["argv"].index("--input") + 1]):
            if not pathlib.Path(p).is_file() or pathlib.Path(p).is_symlink():
                raise PrepError(f"planned state/input missing {p}")
        out[key] = {"argv": got["argv"], "cwd": got["cwd"], "flags_used": flags, "env_template": got["env_template"], "timeout": got["timeout_sec"], "grace": got["term_grace_sec"], "marker": got["marker"], "output": got["canonical_output"], "post_modes": got["expected_post_modes"], "dirs": got["allowed_new_dirs_rel"]}
    if plan["execution_order"] != ["W34", "SP"] or plan["independent_confirmation"]["required_before_execute"] is not True or plan["independent_confirmation"]["schema_version"] != CONFIRM_SCHEMA:
        raise PrepError("plan order/confirmation mismatch")
    return out


def verify_operational_baseline(cp: pathlib.Path, pins: dict, baseline_w: dict, baseline_g: dict, scratch: pathlib.Path, raw_git: pathlib.Path | None = None) -> tuple:
    cur_w = walk_tree(cp); cur_g = walk_tree(cp / ".git", skip_root_git=False)
    if cur_w["files"] != baseline_w["files"] or cur_w["dirs"] != baseline_w["dirs"] or cur_w["inventory_sha256"] != baseline_w["inventory_sha256"] or cur_w["count"] != baseline_w["count"] or cur_w["total_bytes"] != baseline_w["total_bytes"]:
        raise PrepError("worktree differs from saved operational baseline")
    if cur_g["files"] != baseline_g["files"] or cur_g["dirs"] != baseline_g["dirs"] or cur_g["inventory_sha256"] != baseline_g["inventory_sha256"]:
        raise PrepError(".git differs from saved operational baseline")
    ck = check_baseline_work(cp, cur_w["files"], pins, with_inputs=True, label="operational-baseline")
    r2 = {"weekly": read_pin(WEEKLY_R2_REL), "longform": read_pin(LONGFORM_R2_REL)}
    derived = derive_totals(cur_w["files"], pins, r2)
    if cur_w["total_bytes"] != derived["operational_with_inputs_expected_bytes"] or cur_w["count"] != derived["operational_with_inputs_expected_count"]:
        raise PrepError("operational baseline derived totals mismatch")
    gs = git_structure(cp, WS / SOURCE_REL)
    gitv = verify_git_readonly(cp, WS / SOURCE_REL, cur_w["files"], pins, scratch, raw_git)
    after_w = walk_tree(cp); after_g = walk_tree(cp / ".git", skip_root_git=False)
    if after_w["files"] != cur_w["files"] or after_w["nodes"] != cur_w["nodes"] or after_g["files"] != cur_g["files"] or after_g["nodes"] != cur_g["nodes"]:
        raise PrepError("copy changed during preflight")
    ep = inspect_entrypoints(cp, pins)
    return {"worktree_count": cur_w["count"], "worktree_bytes": cur_w["total_bytes"], "worktree_inventory_sha256": cur_w["inventory_sha256"], "git_count": cur_g["count"], "git_bytes": cur_g["total_bytes"], "git_inventory_sha256": cur_g["inventory_sha256"], "baseline_checks": ck, "derived_totals": derived, "git_structure": gs, "git_verification": gitv, "entrypoints": ep, "unchanged_after_preflight": True}, cur_w


def cmd_data_preflight(args) -> int:
    plan_path = pathlib.Path(args.plan) if args.plan else PREP / "plan.json"
    out_path = pathlib.Path(args.out) if args.out else PREP / "data-preflight-W34.json"
    if out_path.exists() or not plan_path.is_file():
        raise PrepError("data preflight output exists or plan missing")
    plan = json.loads(plan_path.read_text())
    if plan.get("schema") != "rephase-1-reader-real-prep-v3-plan-v1" or s256_file(SCRIPT) != plan["script_sha256"]:
        raise PrepError("plan schema/script mismatch")
    ident = plan["copy_identity"]; cp = pathlib.Path(ident["candidate_work"])
    if not cp.is_dir() or cp.is_symlink():
        raise PrepError("copy missing")
    pins = load_pins(); prior = prior_preserved()
    for p, expected in [(PREP / "pre-run-inspection.json", plan["inspection_sha256"]), (PREP / "setup-evidence.json", plan["setup_evidence_sha256"])]:
        if not p.is_file() or s256_file(p) != expected:
            raise PrepError(f"plan evidence pin mismatch {p}")
    for key in ("baseline_worktree_inventory", "baseline_git_inventory"):
        x = plan[key]; p = WS / x["rel"]
        if not p.is_file() or p.stat().st_size != x["bytes"] or s256_file(p) != x["sha256"]:
            raise PrepError(f"baseline inventory pin mismatch {key}")
    bw = json.loads((WS / plan["baseline_worktree_inventory"]["rel"]).read_text())
    bg = json.loads((WS / plan["baseline_git_inventory"]["rel"]).read_text())
    scratch = pathlib.Path("/tmp/opencode") / f"reader-real-v3-preflight-{stamp()}"
    if scratch.exists() or (PREP / "raw-git-data-preflight").exists():
        raise PrepError("preflight scratch/raw exists")
    os.makedirs(scratch)
    for d in ("git-cwd", "iso-home", "iso-tmp"):
        os.mkdir(scratch / d)
    rawg = PREP / "raw-git-data-preflight"
    plan_cmds = verify_plan_commands(plan, cp, pins, plan["entrypoints_verified_from_source"])
    summary, pre_w = verify_operational_baseline(cp, pins, bw, bg, scratch, rawg)
    if summary["derived_totals"] != plan["derived_totals"]:
        raise PrepError("derived totals differ from plan")
    if summary["entrypoints"] != plan["entrypoints_verified_from_source"]:
        raise PrepError("entrypoint source inspection differs from plan")
    pyp = pypdf_visibility(scratch)
    if not pyp["visible"]:
        raise PrepError("pypdf not visible in planned isolated env")
    ep = summary["entrypoints"]
    if sorted(ep["W34"]["flags"]) != sorted(FLAGS) or sorted(ep["SP"]["flags"]) != sorted(FLAGS) or ep["W34"]["script"] != ROUTES[0]["script"] or ep["SP"]["script"] != ROUTES[1]["script"]:
        raise PrepError("entrypoint verification failed")
    if not (ep["W34"]["materialize_surface_store_true"] and ep["SP"]["materialize_surface_store_true"]):
        raise PrepError("materialize flag verification failed")
    out = {
        "schema": "rephase-1-reader-real-prep-v3-data-preflight-v1",
        "status": "DATA_PREFLIGHT_PASS", "utc": utc(),
        "plan_path": str(plan_path), "plan_sha256": s256_file(plan_path), "script_sha256": s256_file(SCRIPT),
        "w34": {"status": "DATA_PREFLIGHT_PASS", "route": "W34", "entrypoint": ep["W34"], "planned_command": plan_cmds["W34"], "preflight": summary, "writes_to_copy": []},
        "sp": {"status": "DEFERRED_PENDING_W34_POST", "reason": "SP pre-baseline must equal exact W34 post inventory including W34 canonical surface SHA; no writer run exists.", "static_source_checks": {"entrypoint_inspected": True, "flags_ok": True, "input_present_and_pinned": True, "state_pinned": True, "output_absent": True, "planned_command_matches": True, "expected_post_modes": ep["SP"]["behavior"]["post_modes"], "expected_dirs": ep["SP"]["behavior"]["expected_dirs"]}, "deferred_checks": ["SP pre-baseline equals exact W34 post inventory", "SP canonical output/dirs absence after W34", "SP marker/preflight and states/inputs unchanged after W34"]},
        "both_routes_entrypoints_inspected": True, "both_routes_source_behavior_checked_from_source": True,
        "pypdf_isolated_env": pyp,
        "markers_created": [], "children_launched": [], "project_imports": [], "network": False, "real_writer_executed": False,
        "prior_attempts_preserved": prior, "scratch": str(scratch), "raw_git_dir": str(rawg),
        "copy_unchanged_after_data_preflight": True,
        "boundary": "No real markers, no writer child, no project imports, no reconstruct Git; W34 same-preflight DATA PASS; SP full DATA deferred pending exact W34 post; independent confirmation still required before execute.",
    }
    post_w = walk_tree(cp)
    if post_w["files"] != pre_w["files"] or post_w["dirs"] != pre_w["dirs"] or post_w["nodes"] != pre_w["nodes"]:
        raise PrepError("copy changed during data preflight")
    write_json_x(out_path, out)
    print(json.dumps({"status": "DATA_PREFLIGHT_PASS", "out": str(out_path), "w34": "PASS", "sp": "DEFERRED_PENDING_W34_POST", "pypdf_visible": pyp["visible"], "plan_sha256": out["plan_sha256"], "script_sha256": out["script_sha256"], "markers_created": [], "children_launched": [], "real_writer_executed": False}, indent=2))
    return 0


def make_run_scratch(run_stamp: str) -> pathlib.Path:
    p = pathlib.Path("/tmp/opencode") / f"reader-real-v3-run-{run_stamp}"
    if p.exists():
        raise PrepError("run scratch exists")
    os.makedirs(p)
    for d in ("iso-home", "iso-tmp", "git-cwd"):
        os.mkdir(p / d)
    return p


def run_supervised(argv: list, cwd: pathlib.Path, env: dict, stdout_path: pathlib.Path, stderr_path: pathlib.Path, timeout_sec: int, grace_sec: int) -> dict:
    if stdout_path.exists() or stderr_path.exists():
        raise PrepError("log path exists")
    out_f, err_f = stdout_path.open("xb"), stderr_path.open("xb")
    try:
        t0, m0 = utc(), time.monotonic()
        proc = subprocess.Popen(argv, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL, stdout=out_f, stderr=err_f, start_new_session=True, close_fds=True)
        pid, pgid = proc.pid, os.getpgid(proc.pid)
        if pgid != pid:
            raise PrepError("child not in own process group")
        timed_out = term_sent = kill_sent = False
        deadline = m0 + timeout_sec
        while proc.poll() is None:
            if time.monotonic() >= deadline:
                timed_out = True
                os.killpg(pgid, signal.SIGTERM); term_sent = True
                gend = time.monotonic() + grace_sec
                while proc.poll() is None and time.monotonic() < gend:
                    time.sleep(0.05)
                if proc.poll() is None:
                    os.killpg(pgid, signal.SIGKILL); kill_sent = True
                break
            time.sleep(0.05)
        rc = proc.wait(); t1, elapsed = utc(), time.monotonic() - m0
    finally:
        out_f.close(); err_f.close()
    return {"argv": argv, "cwd": str(cwd), "env": env, "pid": pid, "pgid": pgid, "started_utc": t0, "ended_utc": t1, "elapsed_sec": round(elapsed, 3), "timeout_sec": timeout_sec, "term_grace_sec": grace_sec, "returncode": rc, "timed_out": timed_out, "term_sent": term_sent, "kill_sent": kill_sent, "stdout_log": str(stdout_path), "stdout_bytes": stdout_path.stat().st_size, "stdout_sha256": s256_file(stdout_path), "stderr_log": str(stderr_path), "stderr_bytes": stderr_path.stat().st_size, "stderr_sha256": s256_file(stderr_path)}


def verify_route_post(cp: pathlib.Path, pre: dict, route: dict, pins: dict, state_pins: dict, input_pins_map: dict, baseline_g: dict) -> dict:
    post = walk_tree(cp)
    new_files = sorted(set(post["files"]) - set(pre["files"]))
    gone = sorted(set(pre["files"]) - set(post["files"]))
    changed = sorted(rel for rel in set(pre["files"]) & set(post["files"]) if pre["files"][rel] != post["files"][rel])
    new_dirs = sorted(set(post["dirs"]) - set(pre["dirs"]))
    gone_dirs = sorted(set(pre["dirs"]) - set(post["dirs"]))
    if new_files != [route["output"]] or gone or changed or gone_dirs or new_dirs != sorted(route["new_dirs"]):
        raise PrepError(f"post delta mismatch {route['key']}: new_files={new_files} new_dirs={new_dirs} gone={gone[:3]} changed={changed[:3]}")
    for rel in pre["files"]:
        if post["nodes"].get(rel) != pre["nodes"].get(rel):
            raise PrepError(f"pre-existing node changed {rel}")
    if any(v["nlink"] > 1 for v in post["files"].values()):
        raise PrepError("nlink>1 after route")
    out_rel = route["output"]; out_path = cp / out_rel
    if out_path.is_symlink() or not out_path.is_file() or out_path.stat().st_nlink != 1:
        raise PrepError("new output not regular/nlink1")
    if post["files"][out_rel]["mode"] != route["file_mode"]:
        raise PrepError(f"new output mode mismatch {post['files'][out_rel]['mode']} != {route['file_mode']}")
    for d in route["new_dirs"]:
        n = post["nodes"].get(d)
        if n is None or n["kind"] != "dir" or n["mode"] != route["dir_mode"]:
            raise PrepError(f"new dir mode/type mismatch {d}: {n}")
    for rel, exp in state_pins.items():
        a = post["files"].get(rel)
        if not a or a["bytes"] != exp["bytes"] or a["sha256"] != exp["sha256"] or a["mode"] != exp["mode"]:
            raise PrepError(f"state changed {rel}")
    for rel, exp in input_pins_map.items():
        a = post["files"].get(rel)
        if not a or a["bytes"] != exp["bytes"] or a["sha256"] != exp["sha256"] or a["mode"] != exp["mode"]:
            raise PrepError(f"input changed {rel}")
    for rel, row in pins["exp782"]["files"].items():
        a = post["files"].get(rel)
        if not a or a["bytes"] != row["bytes"] or a["sha256"] != row["sha256"] or a["mode"] != row["physical_mode"]:
            raise PrepError(f"source changed {rel}")
    gnow = walk_tree(cp / ".git", skip_root_git=False)
    if gnow["files"] != baseline_g["files"] or gnow["dirs"] != baseline_g["dirs"]:
        raise PrepError(".git changed during route")
    return {"post": post, "new_files": new_files, "new_dirs": new_dirs, "output": {"rel": out_rel, "bytes": post["files"][out_rel]["bytes"], "sha256": post["files"][out_rel]["sha256"], "mode": post["files"][out_rel]["mode"], "nlink": 1}, "pre_existing_unchanged": True, "states_inputs_source782_unchanged": True, "git_unchanged": True}


def cmd_execute(args) -> int:
    plan_path = pathlib.Path(args.plan) if args.plan else PREP / "plan.json"
    conf_path, run_dir = pathlib.Path(args.confirmation), pathlib.Path(args.run_dir)
    if not plan_path.is_file() or not conf_path.is_file():
        raise PrepError("plan/confirmation missing")
    plan = json.loads(plan_path.read_text())
    if plan.get("schema") != "rephase-1-reader-real-prep-v3-plan-v1" or s256_file(SCRIPT) != plan["script_sha256"]:
        raise PrepError("plan schema/script mismatch")
    conf = json.loads(conf_path.read_text())
    required = {"schema_version": CONFIRM_SCHEMA, "verdict": "PASS", "independent_of_author_and_implementer": True, "plan_sha256": s256_file(plan_path), "script_sha256": plan["script_sha256"], "baseline_worktree_inventory_sha256": plan["baseline_worktree_inventory"]["sha256"], "baseline_git_inventory_sha256": plan["baseline_git_inventory"]["sha256"], "approved_routes": ["W34", "SP"]}
    for k, v in required.items():
        if conf.get(k) != v:
            raise PrepError(f"independent confirmation mismatch {k}")
    if not str(conf.get("confirmed_utc", "")).endswith("Z") or not run_dir.name.startswith("run-") or run_dir.exists():
        raise PrepError("confirmation timestamp/run dir invalid")
    run_dir.mkdir(parents=False, exist_ok=False)
    scratch = make_run_scratch(run_dir.name[4:])
    pins = load_pins(); cp = pathlib.Path(plan["copy_identity"]["candidate_work"])
    bw = json.loads((WS / plan["baseline_worktree_inventory"]["rel"]).read_text())
    bg = json.loads((WS / plan["baseline_git_inventory"]["rel"]).read_text())
    plan_cmds = verify_plan_commands(plan, cp, pins, plan["entrypoints_verified_from_source"])
    state_pins = {r["state"]: {k: bw["files"][r["state"]][k] for k in ("bytes", "sha256", "mode")} for r in ROUTES}
    input_map = {r["input"]: {k: bw["files"][r["input"]][k] for k in ("bytes", "sha256", "mode")} for r in ROUTES}
    summary = {"schema": "rephase-1-reader-real-prep-v3-run-v1", "status": "RUNNING", "plan_sha256": s256_file(plan_path), "confirmation_sha256": s256_file(conf_path), "script_sha256": s256_file(SCRIPT), "run_dir": str(run_dir), "scratch": str(scratch), "child_umask": "0o002", "routes": {}, "markers": []}
    os.umask(CHILD_UMASK)

    def fail(exc, step):
        summary.update({"status": "REAL_SURFACE_ONLY_FAILED", "failure": {"step": step, "type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc(), "utc": utc()}})
        p = run_dir / "run-evidence.json"
        if not p.exists():
            write_json_x(p, summary)
        print(json.dumps({"status": "REAL_SURFACE_ONLY_FAILED", "failure": summary["failure"]}, indent=2), file=sys.stderr)
        return 1

    try:
        w34, sp = ROUTES[0], ROUTES[1]
        # W34 dedicated exclusive marker BEFORE its preflight
        m34 = run_dir / "raw-marker-W34.json"
        write_json_x(m34, {"route": "W34", "created_utc": utc(), "plan_sha256": summary["plan_sha256"], "argv": plan["commands"]["W34"]["argv"], "marker_exclusive_only": True})
        summary["markers"].append({"path": str(m34), "sha256": s256_file(m34), "bytes": m34.stat().st_size})
        summary["routes"]["W34"] = {"status": "PREFLIGHT_RUNNING", "marker": {"path": str(m34), "sha256": s256_file(m34)}}
        summ34, pre34 = verify_operational_baseline(cp, pins, bw, bg, scratch, None)
        if summ34["derived_totals"] != plan["derived_totals"]:
            raise PrepError("W34 baseline derived totals mismatch")
        summary["routes"]["W34"]["preflight"] = {"baseline_match": True, "worktree_count": pre34["count"], "worktree_bytes": pre34["total_bytes"], "worktree_inventory_sha256": pre34["inventory_sha256"]}
        cmd34 = plan["commands"]["W34"]; env34 = {k: (v.replace("{run_scratch}", str(scratch)) if isinstance(v, str) else v) for k, v in cmd34["env_template"].items()}
        child34 = run_supervised(cmd34["argv"], pathlib.Path(cmd34["cwd"]), env34, run_dir / "W34.stdout.log", run_dir / "W34.stderr.log", cmd34["timeout_sec"], cmd34["term_grace_sec"])
        summary["routes"]["W34"]["child"] = child34
        if child34["returncode"] != 0 or child34["timed_out"]:
            raise PrepError(f"W34 child failed rc={child34['returncode']} timed_out={child34['timed_out']}")
        out34 = json.loads((run_dir / "W34.stdout.log").read_text())
        if set(out34) != STDOUT_KEYS or out34.get("issue_id") != "2026-W34" or out34.get("status") != "SURFACE_MATERIALIZED":
            raise PrepError("W34 stdout contract mismatch")
        p34 = verify_route_post(cp, pre34, w34, pins, state_pins, input_map, bg)
        if out34.get("structured_surface") != w34["output"] or out34.get("surface_sha256") != s256_file(cp / w34["output"]):
            raise PrepError("W34 stdout output binding mismatch")
        summary["routes"]["W34"].update({"status": "PASS", "stdout_json": out34, "post": {"count": p34["post"]["count"], "bytes": p34["post"]["total_bytes"], "inventory_sha256": p34["post"]["inventory_sha256"], "new_files": p34["new_files"], "new_dirs": p34["new_dirs"], "output": p34["output"]}})
        w34_post = p34["post"]
        # SP marker/preflight/launch only after exact W34 post
        msp = run_dir / "raw-marker-SP.json"
        write_json_x(msp, {"route": "SP", "created_utc": utc(), "plan_sha256": summary["plan_sha256"], "argv": plan["commands"]["SP"]["argv"], "baseline_equals_w34_post": {"count": w34_post["count"], "bytes": w34_post["total_bytes"], "inventory_sha256": w34_post["inventory_sha256"]}, "w34_output_sha256": s256_file(cp / w34["output"])})
        summary["markers"].append({"path": str(msp), "sha256": s256_file(msp), "bytes": msp.stat().st_size})
        summary["routes"]["SP"] = {"status": "PREFLIGHT_RUNNING", "marker": {"path": str(msp), "sha256": s256_file(msp)}}
        pre_sp = walk_tree(cp)
        if pre_sp["files"] != w34_post["files"] or pre_sp["dirs"] != w34_post["dirs"] or pre_sp["nodes"] != w34_post["nodes"] or pre_sp["inventory_sha256"] != w34_post["inventory_sha256"]:
            raise PrepError("SP baseline differs from exact W34 post")
        summary["routes"]["SP"]["preflight"] = {"equals_w34_post": True, "worktree_count": pre_sp["count"], "worktree_bytes": pre_sp["total_bytes"], "worktree_inventory_sha256": pre_sp["inventory_sha256"]}
        cmdsp = plan["commands"]["SP"]; envsp = {k: (v.replace("{run_scratch}", str(scratch)) if isinstance(v, str) else v) for k, v in cmdsp["env_template"].items()}
        childsp = run_supervised(cmdsp["argv"], pathlib.Path(cmdsp["cwd"]), envsp, run_dir / "SP.stdout.log", run_dir / "SP.stderr.log", cmdsp["timeout_sec"], cmdsp["term_grace_sec"])
        summary["routes"]["SP"]["child"] = childsp
        if childsp["returncode"] != 0 or childsp["timed_out"]:
            raise PrepError(f"SP child failed rc={childsp['returncode']} timed_out={childsp['timed_out']}")
        outsp = json.loads((run_dir / "SP.stdout.log").read_text())
        if set(outsp) != STDOUT_KEYS or outsp.get("issue_id") != "SP-efficient-llm-2026" or outsp.get("status") != "SURFACE_MATERIALIZED":
            raise PrepError("SP stdout contract mismatch")
        psp = verify_route_post(cp, pre_sp, sp, pins, state_pins, input_map, bg)
        if outsp.get("structured_surface") != sp["output"] or outsp.get("surface_sha256") != s256_file(cp / sp["output"]):
            raise PrepError("SP stdout output binding mismatch")
        summary["routes"]["SP"].update({"status": "PASS", "stdout_json": outsp, "post": {"count": psp["post"]["count"], "bytes": psp["post"]["total_bytes"], "inventory_sha256": psp["post"]["inventory_sha256"], "new_files": psp["new_files"], "new_dirs": psp["new_dirs"], "output": psp["output"]}})
        summary.update({"status": "REAL_SURFACE_ONLY_PASS_W34_AND_SP", "finished_utc": utc(), "final_inventory": {"count": psp["post"]["count"], "bytes": psp["post"]["total_bytes"], "inventory_sha256": psp["post"]["inventory_sha256"]}, "note": "surface-only materialization evidence; no semantic/PDF/approval/commit inference"})
        write_json_x(run_dir / "run-evidence.json", summary)
        print(json.dumps({"status": summary["status"], "run_evidence": str(run_dir / "run-evidence.json"), "final_inventory": summary["final_inventory"]}, indent=2))
        return 0
    except Exception as exc:
        return fail(exc, "execute")


def main() -> int:
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("inspect"); p.add_argument("--out", default=None)
    sub.add_parser("setup"); sub.add_parser("plan")
    p = sub.add_parser("data-preflight"); p.add_argument("--plan", default=None); p.add_argument("--out", default=None)
    p = sub.add_parser("execute"); p.add_argument("--plan", default=None); p.add_argument("--confirmation", required=True); p.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    return {"inspect": cmd_inspect, "setup": cmd_setup, "plan": cmd_plan, "data-preflight": cmd_data_preflight, "execute": cmd_execute}[args.cmd](args)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except PrepError as exc:
        print(json.dumps({"status": "STOP", "error": str(exc), "utc": utc()}, indent=2), file=sys.stderr)
        raise SystemExit(1)
