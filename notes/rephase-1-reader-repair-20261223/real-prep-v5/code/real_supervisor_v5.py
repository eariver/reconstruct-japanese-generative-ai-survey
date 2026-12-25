#!/usr/bin/env python3
"""real-prep-v5 small supervisor/plan over the verified v3 operational copy.

Stdlib-only; no project imports, no network, no subagents, no reconstruct Git.
Addresses independent-real-plan-review F1-F4:
 F1 reviewed baseline inventory files are size/SHA256-bound before JSON parsing
    and internal inventory consistency is checked before use
 F2 fresh entrypoint inspection is compared with the reviewed plan for every
    route before marker/child actions
 F3 owned process group is tracked with the unreaped leader (waitid WNOWAIT),
    monotonic remaining budgets, TERM grace then group SIGKILL even if leader
    exited, disappearance handling, reap, partial supervision records and
    exception-safe cleanup
 F4 run_dir/scratch must be fresh packet paths outside the operational/source
    copies and their .git; all run evidence is confined to one fresh run_dir.
SP DATA is run separately against the actual checked W34 post before the SP
marker/preflight. DATA mode never creates markers or children.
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
PREP = WS / "notes/rephase-1-reader-repair-20261223/real-prep-v5"
SCRIPT = pathlib.Path(__file__).resolve()
V3 = WS / "notes/rephase-1-reader-repair-20261223/real-prep-v3"
SOURCE_REL = ".rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work"
COPY_REL = ".rephase-1-editorial-runtime/reader-real-20261224T153250Z/candidate-work"
SOURCE = WS / SOURCE_REL
COPY = WS / COPY_REL
BW_REL = "notes/rephase-1-reader-repair-20261223/real-prep-v3/inventories/operational-baseline-worktree-inventory.json"
BG_REL = "notes/rephase-1-reader-repair-20261223/real-prep-v3/inventories/operational-baseline-git-inventory.json"
BW_BYTES, BW_SHA = 3850183, "5b1ef7a20d22e699ec9384d5194136cf36e1cbd7adc17b2f4040891056ef41fa"
BG_BYTES, BG_SHA = 826214, "cbeca4222b623ff1c6921c77af60a6cedc161b8777868c35e3f1d19ab1c15d04"
V3_REVIEWED_PINS = {
    BW_REL: (BW_BYTES, BW_SHA),
    BG_REL: (BG_BYTES, BG_SHA),
    "notes/rephase-1-reader-repair-20261223/real-prep-v3/copy-identity.json": (5598, "83e704cbd0051cba22f5453397e4fdef3a9dd4a89d99ef737d403e44cdf6f3fe"),
    "notes/rephase-1-reader-repair-20261223/real-prep-v3/setup-evidence.json": (33588, "db42b598497d92019373c8fc42d297af8f896d0b11e8c40e19953830104df2a8"),
    "notes/rephase-1-reader-repair-20261223/real-prep-v3/pre-run-inspection.json": (14907, "fe915cca19575ff5b55af048b05c0003c1ec5b29f1967d74257db6b58bcbc2e7"),
    "notes/rephase-1-reader-repair-20261223/real-prep-v3/plan.json": (23387, "9f1286a5c16d92f195fc332625896fd4f79ccaf265a7d600c4702a768e9368bc"),
    "notes/rephase-1-reader-repair-20261223/real-prep-v3/data-preflight-W34.json": (39632, "601ca8e4f4acad694438b19af84f820596c64cfc5b081ed51b9243f8170ad1bb"),
    "notes/rephase-1-reader-repair-20261223/real-prep-v3/code/real_prep_v3.py": (83210, "c93d8af6859b1ebaac6b91208f16e7b408265ed30754f98642f623345afd99db"),
}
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
PINS = {
    "notes/rephase-1-reader-repair-20261223/source-epoch/expected782.json": (196567, "23afb2afaefea1dc5aa9b6607659a1548f0f05b8f32919e48a0d227c1902195f"),
    "notes/rephase-1-draft-basis-scaling-repair-20261206/source-epoch-20261213T170522Z/expected777-manifest.json": (195378, "873b84aa3965fee4f60ea4d84fec0c62a1a39f07684a418db6af092a8d9090c5"),
    "notes/rephase-1-draft-basis-scaling-repair-20261206/stage-advance-preparation-20261220T163700Z/raw-advance-SP/post-inventory.json": (3246789, "619648ea08a5b34bf6944f5a8a2cba01f8ccdde2f45900650a8ad70d50f26a16"),
    ".rephase-1-editorial-runtime/draft-basis-scaling-real-20261213T172251Z/candidate-work/review-data-retained/git-only-retained-inventory-20261204T013614Z.json": (12008, "e97f2b83a92b144e9564f4ac31b0c1774e731773f4dabdba4fb7de0e2d02d755"),
    "notes/rephase-1-reader-integration-20261222/weekly-input-r2.json": (103295, "f3fe96fea26d0786c7dd262654674dcb4a601db9d7cdc25167e39880c4e735fb"),
    "notes/rephase-1-reader-integration-20261222/longform-input-r2.json": (223592, "0947cf7ede5b067d9e74e1ad54e3e6b819564ed26b1041862451f48b54f95af8"),
    "notes/rephase-1-reader-integration-20261222/independent-documentary-binding-machine.json": (24865, "8a138f80af4d8e24999152c959455e722303dd821cdf184bfafee5e790957f0e"),
    "notes/rephase-1-reader-integration-20261222/independent-integration-review-recheck-machine.json": (10125, "8c15c2ddadf5e01905985c63e1ee645223602f9648127c39ea525a61036dd5bb"),
}
EXP782_REL, OLD777_REL, POST_INV_REL, GIT_ONLY_REL = list(PINS)[:4]
WEEKLY_R2_REL, LONGFORM_R2_REL, BINDING_REL, RECHECK_REL = list(PINS)[4:]
CONFIG_SHA = "596bc2efcb8aad77e29cae72fcff2095e05bed0b857270262b5f7a5d24f12607"
CONFIG_WT_SHA = "bfefdfeb2bf56f4a5282c172fe3a69b4075e13fe3bf3cd54f6611bafa461c276"
HOOKS = ["applypatch-msg.sample", "commit-msg.sample", "fsmonitor-watchman.sample", "post-update.sample", "pre-applypatch.sample", "pre-commit.sample", "pre-merge-commit.sample", "pre-push.sample", "pre-rebase.sample", "pre-receive.sample", "prepare-commit-msg.sample", "push-to-checkout.sample", "sendemail-validate.sample", "update.sample"]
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
    {"key": "W34", "issue_id": "2026-W34", "route": "weekly", "script": "scripts/survey_weekly_semantic_publication_v2.py", "mod": "scripts.survey_weekly_semantic_publication_v2", "state": "sources/2026-W34/production-state.json", "profile": "sources/2026-W34/production-profile.json", "input": "sources/2026-W34/execution/reader-repair/weekly-input-r2.json", "output": "sources/2026-W34/publication/v2/reader-surface-input-v2.json", "new_dirs": ["sources/2026-W34/publication", "sources/2026-W34/publication/v2"], "file_mode": "0o664", "dir_mode": "0o775"},
    {"key": "SP", "issue_id": "SP-efficient-llm-2026", "route": "longform", "script": "scripts/survey_longform_semantic_publication_v2.py", "mod": "scripts.survey_longform_semantic_publication_v2", "state": "sources/SP-efficient-llm-2026/production-state.json", "profile": "sources/SP-efficient-llm-2026/production-profile.json", "input": "sources/SP-efficient-llm-2026/execution/reader-repair/longform-input-r2.json", "output": "sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json", "new_dirs": ["sources/SP-efficient-llm-2026/publication", "sources/SP-efficient-llm-2026/publication/v2"], "file_mode": "0o644", "dir_mode": "0o775"},
]
FLAGS = ["--repo-root", "--state", "--input", "--semantic-review", "--materialize-surface-only"]
STDOUT_KEYS = {"issue_id", "structured_surface", "surface_sha256", "status"}
TIMEOUT_SEC, TERM_GRACE_SEC, CHILD_UMASK = 1200, 5, 0o002
CONFIRM_SCHEMA = "rephase-1-reader-real-prep-v5-independent-confirmation-v1"


class PrepError(RuntimeError):
    pass


def utc():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def stamp():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def s256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def s256_file(p):
    h = hashlib.sha256()
    with pathlib.Path(p).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_blob_sha1(b):
    return hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()


def mstr(mode):
    return oct(stat.S_IMODE(mode))


def jdigest(obj):
    return s256_bytes(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())


def write_json_x(path, obj):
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


def write_json_replace(path, obj):
    path = pathlib.Path(path)
    data = (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    tmp = path.with_name(path.name + f".tmp.{os.getpid()}.{time.monotonic_ns()}")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise PrepError("short write")
            off += n
    finally:
        os.close(fd)
    os.replace(tmp, path)


def write_refusal_persistent(stage, exc, extra=None):
    d = PREP / "refusals"
    d.mkdir(parents=True, exist_ok=True)
    base_stamp = stamp()
    payload = {
        "schema": "rephase-1-reader-real-prep-v5-refusal-v1",
        "utc": utc(),
        "stage": stage,
        "error": {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()},
        "extra": extra or {},
    }
    for i in range(1000):
        name = f"refusal-{stage}-{base_stamp}.json" if i == 0 else f"refusal-{stage}-{base_stamp}-{i}.json"
        p = d / name
        if p.exists():
            continue
        try:
            write_json_x(p, payload)
            return p
        except FileExistsError:
            continue
    raise PrepError("could not write unique refusal evidence")


def assert_inventory_shape(obj, label):
    if not isinstance(obj, dict):
        raise PrepError(f"{label} inventory shape not dict")
    for key in ("files", "dirs", "nodes", "count", "total_bytes", "inventory_sha256"):
        if key not in obj:
            raise PrepError(f"{label} inventory missing {key}")
    if not isinstance(obj["files"], dict) or not isinstance(obj["dirs"], list) or not isinstance(obj["nodes"], dict):
        raise PrepError(f"{label} inventory container shape invalid")
    if obj["count"] != len(obj["files"]):
        raise PrepError(f"{label} count shape mismatch")
    if obj["total_bytes"] != sum(int(v["bytes"]) for v in obj["files"].values()):
        raise PrepError(f"{label} total_bytes shape mismatch")
    if obj["inventory_sha256"] != jdigest(obj["files"]):
        raise PrepError(f"{label} inventory_sha256 shape mismatch")
    return True


def assert_stdout_shape(obj, issuance):
    if not isinstance(obj, dict) or set(obj) != STDOUT_KEYS:
        raise PrepError(f"{issuance} stdout JSON shape invalid")
    for key in ("issue_id", "structured_surface", "surface_sha256", "status"):
        if not isinstance(obj.get(key), str) or not obj[key]:
            raise PrepError(f"{issuance} stdout field type invalid {key}")
    if len(obj["surface_sha256"]) != 64 or any(c not in "0123456789abcdef" for c in obj["surface_sha256"]):
        raise PrepError(f"{issuance} stdout sha shape invalid")
    if obj["status"] != "SURFACE_MATERIALIZED":
        raise PrepError(f"{issuance} stdout status invalid")
    return True


def assert_post_shape(p, label):
    if not isinstance(p, dict):
        raise PrepError(f"{label} post result not dict")
    for key in ("count", "bytes", "inventory_sha256", "new_files", "new_dirs", "output", "post_obj"):
        if key not in p:
            raise PrepError(f"{label} post result missing {key}")
    assert_inventory_shape(p["post_obj"], f"{label} post_obj")
    out = p["output"]
    if not isinstance(out, dict) or set(out) != {"rel", "bytes", "sha256", "mode"}:
        raise PrepError(f"{label} output shape invalid")
    return True


def load_exact(rel, nbytes, sha, label):
    p = WS / rel
    if p.is_symlink() or not p.is_file():
        raise PrepError(f"{label} missing/aliased: {rel}")
    b = p.read_bytes()
    if len(b) != nbytes or s256_bytes(b) != sha:
        raise PrepError(f"{label} pin mismatch: {rel} bytes={len(b)} sha={s256_bytes(b)}")
    return b


def read_pin(rel):
    n, s = PINS[rel]
    return load_exact(rel, n, s, rel)


def load_pins():
    exp = json.loads(read_pin(EXP782_REL))
    old = json.loads(read_pin(OLD777_REL))
    post = json.loads(read_pin(POST_INV_REL))
    gitonly = json.loads(read_pin(GIT_ONLY_REL))
    binding = json.loads(read_pin(BINDING_REL))
    recheck = json.loads(read_pin(RECHECK_REL))
    if exp.get("intended_files") != 782 or len(exp.get("files", {})) != 782 or len(old.get("files", {})) != 777 or len(post) != 12354:
        raise PrepError("manifest counts mismatch")
    paths = [r["path"] for r in gitonly.get("files", [])]
    if gitonly.get("count") != 45 or len(paths) != 45 or len(set(paths)) != 45 or gitonly.get("distinct_oids") != 23:
        raise PrepError("git-only inventory mismatch")
    doc = binding.get("checks", {}).get("hashes_and_preservation", {})
    if doc.get("weekly_input_r2_sha256") != PINS[WEEKLY_R2_REL][1] or doc.get("longform_input_r2_sha256") != PINS[LONGFORM_R2_REL][1]:
        raise PrepError("binding R2 mismatch")
    rc = recheck.get("pins", {})
    if rc.get(WEEKLY_R2_REL, {}).get("sha256") != PINS[WEEKLY_R2_REL][1] or rc.get(LONGFORM_R2_REL, {}).get("sha256") != PINS[LONGFORM_R2_REL][1]:
        raise PrepError("recheck R2 mismatch")
    return {"exp782": exp, "old777": old, "post": post, "gitonly_paths": paths}


def input_pins():
    return [
        {"route": "weekly", "issue_id": "2026-W34", "source": WEEKLY_R2_REL, "dest": ROUTES[0]["input"], "bytes": PINS[WEEKLY_R2_REL][0], "sha256": PINS[WEEKLY_R2_REL][1]},
        {"route": "longform", "issue_id": "SP-efficient-llm-2026", "source": LONGFORM_R2_REL, "dest": ROUTES[1]["input"], "bytes": PINS[LONGFORM_R2_REL][0], "sha256": PINS[LONGFORM_R2_REL][1]},
    ]


INPUT_PINS = input_pins()


def verify_reviewed_pins():
    out = {}
    for rel, (n, s) in V3_REVIEWED_PINS.items():
        load_exact(rel, n, s, "reviewed v3 evidence")
        out[rel] = {"bytes": n, "sha256": s, "preserved": True}
    return out


def validate_inventory_internal(obj, label, expected_root_key, expected_root, expected_count=None):
    if not isinstance(obj, dict) or not isinstance(obj.get("files"), dict) or not isinstance(obj.get("dirs"), list):
        raise PrepError(f"{label} structure invalid")
    if "schema" not in obj or obj.get(expected_root_key) != expected_root:
        raise PrepError(f"{label} root/schema mismatch")
    files, dirs = obj["files"], obj["dirs"]
    if len(dirs) != len(set(dirs)):
        raise PrepError(f"{label} duplicate dirs")
    if obj.get("count") != len(files):
        raise PrepError(f"{label} count != len(files)")
    if expected_count is not None and len(files) != expected_count:
        raise PrepError(f"{label} count != expected entries")
    total = 0
    for rel, rec in files.items():
        if not isinstance(rel, str) or not isinstance(rec, dict):
            raise PrepError(f"{label} malformed file row")
        if not isinstance(rec.get("bytes"), int) or rec["bytes"] < 0 or not isinstance(rec.get("sha256"), str) or len(rec["sha256"]) != 64 or not isinstance(rec.get("mode"), str) or not isinstance(rec.get("nlink"), int):
            raise PrepError(f"{label} malformed file record {rel}")
        total += rec["bytes"]
    if obj.get("total_bytes") != total:
        raise PrepError(f"{label} total_bytes inconsistency")
    if obj.get("inventory_sha256") != jdigest(files):
        raise PrepError(f"{label} internal inventory_sha256 mismatch")
    return {"entries": len(files), "dirs": len(dirs), "total_bytes": total, "inventory_sha256": obj["inventory_sha256"], "schema": obj["schema"]}


def load_reviewed_baselines(plan=None):
    """F1: verify reviewed inventory file bytes/SHA before parsing, then check
    internal consistency and (when given) plan binding equality."""
    if plan is not None:
        for key, rel, n, s in [
            ("baseline_worktree_inventory", BW_REL, BW_BYTES, BW_SHA),
            ("baseline_git_inventory", BG_REL, BG_BYTES, BG_SHA),
        ]:
            x = plan.get(key, {})
            if x.get("rel") != rel or x.get("bytes") != n or x.get("sha256") != s:
                raise PrepError(f"plan {key} does not equal reviewed v3 pin")
        if plan.get("copy_identity", {}).get("candidate_work") != str(COPY):
            raise PrepError("plan copy path mismatch")
    bw_b = load_exact(BW_REL, BW_BYTES, BW_SHA, "reviewed worktree inventory before parse")
    bg_b = load_exact(BG_REL, BG_BYTES, BG_SHA, "reviewed git inventory before parse")
    try:
        bw = json.loads(bw_b)
        bg = json.loads(bg_b)
    except Exception as exc:
        raise PrepError(f"reviewed inventory JSON parse failed after binding: {exc}") from exc
    wint = validate_inventory_internal(bw, "worktree baseline", "copy_root", str(COPY), 12361 if False else None)
    gint = validate_inventory_internal(bg, "git baseline", "git_dir", str(COPY / ".git"), None)
    if wint["entries"] != 12361 or wint["total_bytes"] != 350064800:
        raise PrepError("worktree baseline internal count/bytes unexpected")
    if gint["entries"] != 3897 or gint["total_bytes"] != 84020076:
        raise PrepError("git baseline internal count/bytes unexpected")
    if plan is not None:
        if plan["baseline_worktree_inventory"].get("entries") != wint["entries"] or plan["baseline_worktree_inventory"].get("inventory_sha256") != wint["inventory_sha256"]:
            raise PrepError("plan worktree baseline entries/inventory_sha mismatch")
        if plan["baseline_git_inventory"].get("entries") != gint["entries"] or plan["baseline_git_inventory"].get("inventory_sha256") != gint["inventory_sha256"]:
            raise PrepError("plan git baseline entries/inventory_sha mismatch")
    return {
        "file_binding_before_parse": {
            "worktree": {"rel": BW_REL, "bytes": BW_BYTES, "sha256": BW_SHA, "verified_before_json_parse": True},
            "git": {"rel": BG_REL, "bytes": BG_BYTES, "sha256": BG_SHA, "verified_before_json_parse": True},
        },
        "internal": {"worktree": wint, "git": gint},
        "bw": bw, "bg": bg,
    }


def walk_tree(root, skip_root_git=True):
    root = pathlib.Path(root)
    if root.is_symlink() or not root.is_dir():
        raise PrepError(f"inventory root invalid {root}")
    files, dirs, nodes, bad, total = {}, [], {}, [], 0

    def rec(dp, pref):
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
        raise PrepError(f"nonregular/symlink in {root}: {bad[:5]}")
    return {"root": str(root), "files": files, "dirs": sorted(dirs), "nodes": nodes, "count": len(files), "dir_count": len(dirs), "total_bytes": total, "inventory_sha256": jdigest(files)}


def check_work(cp, files, pins, *, with_inputs, label, allow_outputs=()):
    exp, post = pins["exp782"]["files"], pins["post"]
    non_source = set(post) - set(pins["old777"]["files"])
    inputs = {i["dest"] for i in INPUT_PINS} if with_inputs else set()
    actual_non = set(files) - set(exp) - inputs
    if allow_outputs:
        actual_non -= set(allow_outputs)
    if actual_non != non_source:
        raise PrepError(f"{label}: non-source set mismatch")
    for rel, row in exp.items():
        a = files.get(rel)
        if a is None or a["bytes"] != row["bytes"] or a["sha256"] != row["sha256"] or a["mode"] != row["physical_mode"]:
            raise PrepError(f"{label}: source row mismatch {rel}")
    for rel in non_source:
        a = files[rel]
        if a["sha256"] != post[rel]["sha256"] or a["mode"] != post[rel]["phys"]:
            raise PrepError(f"{label}: retained mismatch {rel}")
    for rel, (n, s, m) in KEY_PINS.items():
        a = files.get(rel)
        if a is None or a["bytes"] != n or a["sha256"] != s or a["mode"] != m:
            raise PrepError(f"{label}: key pin mismatch {rel}")
    if with_inputs:
        for i in INPUT_PINS:
            a = files.get(i["dest"])
            if a is None or a["bytes"] != i["bytes"] or a["sha256"] != i["sha256"] or a["mode"] != "0o664":
                raise PrepError(f"{label}: input pin mismatch {i['dest']}")
    for rel in pins["gitonly_paths"]:
        if os.path.lexists(cp / rel) or rel in files or rel in exp or rel in post:
            raise PrepError(f"{label}: git-only failure {rel}")
    if not allow_outputs:
        for r in ROUTES:
            if os.path.lexists(cp / r["output"]):
                raise PrepError(f"{label}: output exists {r['output']}")
            for d in r["new_dirs"]:
                if os.path.lexists(cp / d):
                    raise PrepError(f"{label}: output dir exists {d}")
    if any("__pycache__" in rel or rel.endswith(".pyc") for rel in files):
        raise PrepError(f"{label}: pycache/pyc present")
    return {"source_782_ok": True, "retained_11577_ok": True, "inputs_ok": len(inputs), "git_only_absent": True}


def derive_totals(files, pins, r2_bytes):
    exp, post = pins["exp782"]["files"], pins["post"]
    non_source = set(post) - set(pins["old777"]["files"])
    ss = sum(int(r["bytes"]) for r in exp.values())
    rs = 0
    for rel in non_source:
        a = files.get(rel)
        if a is None or a["sha256"] != post[rel]["sha256"] or a["mode"] != post[rel]["phys"]:
            raise PrepError(f"retained row mismatch {rel}")
        rs += int(a["bytes"])
    ins = sum(len(v) for v in r2_bytes.values())
    if ins != sum(i["bytes"] for i in INPUT_PINS):
        raise PrepError("input byte sum mismatch")
    return {
        "derivation": "pinned 782 source row bytes + pinned-sha/mode-verified 11577 retained row bytes + pinned R2 input bytes",
        "source_782_rows": len(exp), "source_782_row_bytes_sum": ss,
        "retained_rows": len(non_source), "retained_11577_row_bytes_sum": rs,
        "input_rows": len(INPUT_PINS), "input_r2_rows_bytes_sum": ins,
        "source_pre_input_expected_count": len(exp) + len(non_source),
        "source_pre_input_expected_bytes": ss + rs,
        "operational_with_inputs_expected_count": len(exp) + len(non_source) + len(INPUT_PINS),
        "operational_with_inputs_expected_bytes": ss + rs + ins,
    }


def inspect_entrypoints(cp, pins):
    exp = pins["exp782"]["files"]
    out = {}
    for r in ROUTES:
        rel = r["script"]
        data = (cp / rel).read_bytes()
        row = exp.get(rel)
        if row is None or len(data) != row["bytes"] or s256_bytes(data) != row["sha256"]:
            raise PrepError(f"entrypoint hash mismatch {rel}")
        text = data.decode()
        flags, store_true = [], False
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument" and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                fl = node.args[0].value
                flags.append(fl)
                if fl == "--materialize-surface-only":
                    for kw in node.keywords:
                        if kw.arg == "action" and isinstance(kw.value, ast.Constant) and kw.value.value == "store_true":
                            store_true = True
        if sorted(set(flags)) != sorted(FLAGS) or not store_true:
            raise PrepError(f"flags mismatch {rel}")

        def hits(needles):
            lines = text.splitlines()
            d = {}
            for n in needles:
                hs = [i + 1 for i, line in enumerate(lines) if n in line]
                if not hs:
                    raise PrepError(f"source marker missing {rel}: {n}")
                d[n] = hs
            return d
        if r["key"] == "W34":
            core_rel = "scripts/survey_production_v2.py"
            cb = (cp / core_rel).read_bytes()
            cr = exp.get(core_rel)
            if cr is None or len(cb) != cr["bytes"] or s256_bytes(cb) != cr["sha256"]:
                raise PrepError("core writer hash mismatch")
            ch = hits(["publication/v2", "publication_root.mkdir(parents=True, exist_ok=True)", "core.write_json(surface_path, surface)", "structured_surface", "surface_sha256", "SURFACE_MATERIALIZED"])
            clines = {}
            for n in ["def write_json", "path.parent.mkdir(parents=True, exist_ok=True)", "path.write_bytes(json_bytes(data))"]:
                hs = [i + 1 for i, line in enumerate(cb.decode().splitlines()) if n in line]
                if not hs:
                    raise PrepError(f"core marker missing {n}")
                clines[n] = hs
            behavior = {"post_modes": {"file": r["file_mode"], "dirs": r["dir_mode"], "child_umask": "0o002", "source_basis": "core.write_json->Path.write_bytes 0666&~0002=0664; mkdir 0777&~0002=0775", "core_script": core_rel, "core_sha256": s256_bytes(cb), "core_lines": clines}, "expected_dirs": r["new_dirs"], "expected_output_mode": r["file_mode"]}
        else:
            ch = hits(["\"publication\" / \"v2\"", "publication_root.mkdir(parents=True, exist_ok=True)", "_write_bytes_exclusive(surface_path", "os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)", "structured_surface", "surface_sha256", "SURFACE_MATERIALIZED"])
            behavior = {"post_modes": {"file": r["file_mode"], "dirs": r["dir_mode"], "child_umask": "0o002", "source_basis": "_write_bytes_exclusive os.open(...,0o644) under umask 0002; mkdir 0777&~0002=0775"}, "expected_dirs": r["new_dirs"], "expected_output_mode": r["file_mode"]}
        out[r["key"]] = {"script": rel, "bytes": len(data), "sha256": s256_bytes(data), "flags": sorted(set(flags)), "materialize_surface_store_true": store_true, "source_markers": ch, "stdout_schema": sorted(STDOUT_KEYS), "status": "SURFACE_MATERIALIZED", "canonical_output": r["output"], "behavior": behavior}
    return out


def git_structure(cp, src):
    gd = cp / ".git"
    if gd.is_symlink() or not gd.is_dir():
        raise PrepError("copy .git missing/symlink")
    real, wsgit, srcgit = os.path.realpath(gd), os.path.realpath(WS / ".git"), os.path.realpath(src / ".git")
    if real != str(gd.resolve()) or real == wsgit or real.startswith(wsgit + os.sep) or real == srcgit:
        raise PrepError("copy .git not independent")
    if os.path.lexists(gd / "commondir") or os.path.lexists(gd / "objects/info/alternates"):
        raise PrepError("copy commondir/alternates")
    if s256_file(gd / "config") != CONFIG_SHA or s256_file(gd / "config.worktree") != CONFIG_WT_SHA:
        raise PrepError("config pin mismatch")
    if (gd / "config").read_bytes() != (src / ".git/config").read_bytes() or (gd / "config.worktree").read_bytes() != (src / ".git/config.worktree").read_bytes():
        raise PrepError("config differs source")
    if sorted(os.listdir(gd / "hooks")) != sorted(HOOKS):
        raise PrepError("hooks mismatch")
    if (gd / "shallow").read_text().strip() != SHALLOW or (gd / "HEAD").read_text() != HEAD + "\n" or os.path.lexists(gd / "index.lock"):
        raise PrepError("shallow/HEAD/lock mismatch")
    return {"git_dir": str(gd), "realpath": real, "independent": True, "config_sha256": CONFIG_SHA, "config_worktree_sha256": CONFIG_WT_SHA, "hooks_sample_only": True, "commondir": False, "alternates": False, "shallow": SHALLOW, "head_raw": HEAD + "\n"}


def git_env(scratch):
    return {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "HOME": str(scratch / "iso-home"), "TMPDIR": str(scratch / "iso-tmp"), "LANG": "C", "LC_ALL": "C", "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"}


def run_git(gd, wt, scratch, args, label, raw_dir=None):
    env = git_env(scratch)
    argv = ["git", f"--git-dir={gd}", f"--work-tree={wt}", "--no-pager", *args]
    cwd = scratch / "git-cwd"
    t0 = utc()
    p = subprocess.Popen(argv, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = p.communicate(timeout=120)
    rec = {"label": label, "argv": argv, "cwd": str(cwd), "env": env, "pid": p.pid, "returncode": p.returncode, "started_utc": t0, "ended_utc": utc(), "stdout_bytes": len(out), "stdout_sha256": s256_bytes(out), "stderr_bytes": len(err), "stderr_sha256": s256_bytes(err)}
    if raw_dir is not None:
        raw_dir.mkdir(parents=True, exist_ok=True)
        (raw_dir / f"{label}.stdout.bin").write_bytes(out)
        (raw_dir / f"{label}.stderr.bin").write_bytes(err)
        (raw_dir / f"{label}.meta.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    if p.returncode != 0:
        raise PrepError(f"git failed {label} rc={p.returncode} {err[:200]!r}")
    return {"record": rec, "stdout": out}


def read_refs_direct(gd):
    refs = {}
    rr = gd / "refs"
    for p in sorted(rr.rglob("*")):
        if p.is_file():
            rel = "refs/" + p.relative_to(rr).as_posix()
            v = p.read_text().strip()
            if len(v) != 40 or any(c not in "0123456789abcdef" for c in v):
                raise PrepError(f"bad loose ref {rel}")
            refs[rel] = v
    pp = gd / "packed-refs"
    if pp.exists():
        for line in pp.read_text().splitlines():
            if not line or line.startswith(("#", "^")):
                continue
            oid, name = line.split(" ", 1)
            refs[name] = oid
    return refs


def parse_commit(body, oid):
    rec = hashlib.sha1(b"commit " + str(len(body)).encode() + b"\0" + body).hexdigest()
    if rec != oid:
        raise PrepError(f"commit OID recompute mismatch {oid}")
    lines = body.split(b"\n\n", 1)[0].decode("utf-8", "replace").splitlines()
    trees = [l[5:].strip() for l in lines if l.startswith("tree ")]
    parents = [l[7:].strip() for l in lines if l.startswith("parent ")]
    if len(trees) != 1 or len(trees[0]) != 40 or any(p.__len__() != 40 for p in parents):
        raise PrepError(f"malformed commit body {oid}")
    return {"oid": oid, "oid_recomputed": rec, "tree": trees[0], "parents": parents, "body_bytes": len(body), "body_sha256": s256_bytes(body)}


def verify_git_readonly(cp, files, pins, scratch, raw_dir):
    gd = cp / ".git"
    st = git_structure(cp, SOURCE)
    if (gd / "HEAD").read_bytes() != (HEAD + "\n").encode():
        raise PrepError("HEAD raw mismatch")
    refs = read_refs_direct(gd)
    if refs != REFS:
        raise PrepError("refs mismatch")
    recs = []
    def g(label, args):
        r = run_git(gd, cp, scratch, args, label, raw_dir)
        recs.append(r["record"])
        return r["stdout"]
    expected = {HEAD: (TREE, [PARENT]), PARENT: (PARENT_TREE, [APPROVAL]), APPROVAL: (APPROVAL_TREE, [REVIEWED]), REVIEWED: (REVIEWED_TREE, [BASE_RETENTION])}
    infos = {}
    for oid in [HEAD, PARENT, APPROVAL, REVIEWED, BASE_RETENTION, RECOVERY]:
        info = parse_commit(g(f"cat-file-commit-{oid[:12]}", ["cat-file", "commit", oid]), oid)
        if oid in expected and (info["tree"] != expected[oid][0] or info["parents"] != expected[oid][1]):
            raise PrepError(f"bounded chain mismatch {oid}")
        infos[oid] = info
    if len(set(infos)) != 6:
        raise PrepError("anchors not distinct")
    lsraw = g("ls-tree-tree", ["ls-tree", "-r", "-z", TREE])
    entries = {}
    for row in lsraw.split(b"\0"):
        if not row:
            continue
        left, p = row.split(b"\t", 1)
        mode, typ, oid = left.split(b" ", 2)
        entries[p.decode()] = {"mode": mode.decode(), "type": typ.decode(), "oid": oid.decode()}
    for rel, row in pins["exp782"]["files"].items():
        e = entries.get(rel)
        if e is None or e["type"] != "blob" or e["mode"] != row["git_mode"]:
            raise PrepError(f"tree entry mismatch {rel}")
        data = (cp / rel).read_bytes()
        if e["oid"] != git_blob_sha1(data) or len(data) != row["bytes"] or s256_bytes(data) != row["sha256"]:
            raise PrepError(f"blob equality mismatch {rel}")
    tree_only = sorted(set(entries) - set(files))
    if tree_only != sorted(pins["gitonly_paths"]):
        raise PrepError("tree-only mismatch")
    return {"git_structure": st, "head_file_raw": HEAD + "\n", "refs_direct": refs, "bounded_chain": {k: infos[k] for k in [HEAD, PARENT, APPROVAL, REVIEWED, BASE_RETENTION]}, "bounded_chain_edges": ["HEAD->4daf", "4daf->004269", "004269->2454", "2454->deaa"], "recovery": {"separate_ref": "refs/heads/codex/rephase-candidate-recovery", "object": RECOVERY, "commit_info": infos[RECOVERY], "ancestry_assumed": False}, "committed_sha256_raw_ls_tree": s256_bytes(lsraw), "tree_entry_count": len(entries), "tree_only_45": True, "disk_only_count": len(set(files) - set(entries)), "git_commands": recs}


def pypdf_visibility(scratch):
    for d in ("iso-home", "iso-tmp"):
        (scratch / d).mkdir(parents=True, exist_ok=True)
    env = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "HOME": str(scratch / "iso-home"), "TMPDIR": str(scratch / "iso-tmp"), "LANG": "C", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": PYTHONUSERBASE}
    code = "import json,sys,site,pypdf; print(json.dumps({'executable':sys.executable,'version':getattr(pypdf,'__version__',None),'file':getattr(pypdf,'__file__',None),'userbase':site.getuserbase()}))"
    r = subprocess.run(["python3", "-B", "-c", code], cwd=str(scratch), env=env, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise PrepError(f"pypdf probe failed {r.stderr[:200]}")
    info = json.loads(r.stdout.strip())
    if info.get("userbase") != PYTHONUSERBASE or not info.get("file") or not str(info["file"]).startswith("/home/eariver/.local/") or not info.get("version"):
        raise PrepError(f"pypdf not visible {info}")
    return {"scratch": str(scratch), "env_subset": env, "probe": info, "visible": True, "product_imports": [], "command": ["python3", "-B", "-c", code]}


def build_commands(cp):
    out = {}
    for r in ROUTES:
        out[r["key"]] = {
            "route": r["route"], "issue_id": r["issue_id"],
            "argv": ["python3", "-m", r["mod"], "--repo-root", str(cp), "--state", str(cp / r["state"]), "--input", str(cp / r["input"]), "--materialize-surface-only"],
            "cwd": str(cp),
            "env_template": {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "HOME": "{scratch}/iso-home", "TMPDIR": "{scratch}/iso-tmp", "LANG": "C", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": PYTHONUSERBASE, "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"},
            "child_umask": "0o002", "timeout_sec": TIMEOUT_SEC, "term_grace_sec": TERM_GRACE_SEC,
            "marker": f"run_dir/raw-marker-{r['key']}.json",
            "canonical_output": str(cp / r["output"]), "canonical_output_rel": r["output"],
            "allowed_new_dirs": [str(cp / d) for d in r["new_dirs"]], "allowed_new_dirs_rel": r["new_dirs"],
            "expected_stdout_json_keys": sorted(STDOUT_KEYS), "expected_status": "SURFACE_MATERIALIZED",
            "expected_post_modes": {"file": r["file_mode"], "dirs": r["dir_mode"], "child_umask": "0o002"},
        }
    return out


def verify_commands(plan, cp, fresh_ep):
    exp = build_commands(cp)
    out = {}
    for r in ROUTES:
        k = r["key"]
        got = plan["commands"][k]
        if got != exp[k]:
            for field in ("argv", "cwd", "canonical_output", "allowed_new_dirs", "expected_post_modes", "env_template", "timeout_sec", "term_grace_sec", "expected_stdout_json_keys", "expected_status"):
                if got.get(field) != exp[k].get(field):
                    raise PrepError(f"plan command mismatch {k}.{field}")
        flags = [x for x in got["argv"] if x.startswith("--")]
        if sorted(flags) != sorted(["--repo-root", "--state", "--input", "--materialize-surface-only"]):
            raise PrepError(f"plan flags mismatch {k}")
        if got["env_template"].get("PYTHONUSERBASE") != PYTHONUSERBASE or got["env_template"].get("PYTHONDONTWRITEBYTECODE") != "1" or got["env_template"].get("GIT_NO_LAZY_FETCH") != "1":
            raise PrepError(f"plan env mismatch {k}")
        if got["expected_post_modes"]["file"] != fresh_ep[k]["behavior"]["post_modes"]["file"] or got["expected_post_modes"]["dirs"] != fresh_ep[k]["behavior"]["post_modes"]["dirs"] or got["expected_post_modes"]["child_umask"] != "0o002":
            raise PrepError(f"plan modes mismatch source {k}")
        if got["allowed_new_dirs_rel"] != fresh_ep[k]["behavior"]["expected_dirs"]:
            raise PrepError(f"plan dirs mismatch source {k}")
        for p in (got["argv"][got["argv"].index("--state") + 1], got["argv"][got["argv"].index("--input") + 1]):
            if not pathlib.Path(p).is_file() or pathlib.Path(p).is_symlink():
                raise PrepError(f"plan input/state missing {p}")
        out[k] = got
    if plan["execution_order"] != ["W34", "SP"] or plan["independent_confirmation"]["required_before_execute"] is not True or plan["independent_confirmation"]["schema_version"] != CONFIRM_SCHEMA:
        raise PrepError("plan order/confirmation mismatch")
    return out


def verify_baseline_copy(pins, bases, scratch, raw_git, expected_ep=None):
    cp = COPY
    for d in scratch / "iso-home", scratch / "iso-tmp", scratch / "git-cwd":
        if not d.is_dir():
            raise PrepError(f"scratch dir missing {d}")
    pre_w = walk_tree(cp)
    assert_inventory_shape(pre_w, "preflight pre_w")
    pre_g = walk_tree(cp / ".git", skip_root_git=False)
    bw, bg = bases["bw"], bases["bg"]
    if pre_w["files"] != bw["files"] or pre_w["dirs"] != bw["dirs"] or pre_w["inventory_sha256"] != bw["inventory_sha256"] or pre_w["count"] != bw["count"] or pre_w["total_bytes"] != bw["total_bytes"]:
        raise PrepError("operational copy differs from reviewed worktree baseline")
    if pre_g["files"] != bg["files"] or pre_g["dirs"] != bg["dirs"] or pre_g["inventory_sha256"] != bg["inventory_sha256"] or pre_g["count"] != bg["count"] or pre_g["total_bytes"] != bg["total_bytes"]:
        raise PrepError("operational .git differs from reviewed git baseline")
    ck = check_work(cp, pre_w["files"], pins, with_inputs=True, label="baseline")
    r2 = {"weekly": read_pin(WEEKLY_R2_REL), "longform": read_pin(LONGFORM_R2_REL)}
    derived = derive_totals(pre_w["files"], pins, r2)
    if pre_w["count"] != derived["operational_with_inputs_expected_count"] or pre_w["total_bytes"] != derived["operational_with_inputs_expected_bytes"]:
        raise PrepError("baseline derived totals mismatch")
    gs = git_structure(cp, SOURCE)
    gitv = verify_git_readonly(cp, pre_w["files"], pins, scratch, raw_git)
    after_w = walk_tree(cp)
    after_g = walk_tree(cp / ".git", skip_root_git=False)
    if after_w["files"] != pre_w["files"] or after_w["nodes"] != pre_w["nodes"] or after_g["files"] != pre_g["files"] or after_g["nodes"] != pre_g["nodes"]:
        raise PrepError("copy changed during read-only preflight")
    fresh_ep = inspect_entrypoints(cp, pins)
    if expected_ep is not None and fresh_ep != expected_ep:
        raise PrepError("freshly inspected entrypoints differ from reviewed plan entrypoints (F2)")
    return {"baseline_binding": bases["file_binding_before_parse"], "baseline_internal": bases["internal"], "checks": ck, "derived_totals": derived, "worktree_count": pre_w["count"], "worktree_bytes": pre_w["total_bytes"], "worktree_inventory_sha256": pre_w["inventory_sha256"], "git_count": pre_g["count"], "git_bytes": pre_g["total_bytes"], "git_inventory_sha256": pre_g["inventory_sha256"], "git_structure": gs, "git_verification": gitv, "entrypoints_fresh": fresh_ep, "entrypoints_match_plan": expected_ep is not None and fresh_ep == expected_ep, "unchanged_after_preflight": True}, pre_w


def make_scratch(prefix):
    p = pathlib.Path("/tmp/opencode") / f"reader-real-v5-{prefix}-{stamp()}"
    if p.exists():
        raise PrepError(f"scratch exists {p}")
    os.makedirs(p)
    for d in ("git-cwd", "iso-home", "iso-tmp"):
        os.mkdir(p / d)
    return p


def cmd_plan(args):
    plan_path = PREP / "plan.json"
    if plan_path.exists():
        raise PrepError("plan.json already exists")
    pins = load_pins()
    reviewed = verify_reviewed_pins()
    bases = load_reviewed_baselines()
    scratch = make_scratch("plan")
    summary, _ = verify_baseline_copy(pins, bases, scratch, None, expected_ep=None)
    ep = summary["entrypoints_fresh"]
    cp = COPY
    plan = {
        "schema": "rephase-1-reader-real-prep-v5-plan-v1",
        "created_utc": utc(),
        "status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION",
        "script_path": str(SCRIPT), "script_sha256": s256_file(SCRIPT),
        "copy_identity": {"stamp": "20261224T153250Z", "candidate_work": str(cp), "source": str(SOURCE), "reused_v3": True, "no_new_setup": True},
        "reviewed_v3_evidence_preserved": reviewed,
        "baseline_worktree_inventory": {"rel": BW_REL, "bytes": BW_BYTES, "sha256": BW_SHA, "entries": bases["bw"]["count"], "inventory_sha256": bases["bw"]["inventory_sha256"]},
        "baseline_git_inventory": {"rel": BG_REL, "bytes": BG_BYTES, "sha256": BG_SHA, "entries": bases["bg"]["count"], "inventory_sha256": bases["bg"]["inventory_sha256"]},
        "baseline_internal_consistency": bases["internal"],
        "derived_totals": summary["derived_totals"],
        "baseline_checks": {"worktree": {k: summary[k] for k in ("worktree_count", "worktree_bytes", "worktree_inventory_sha256")}, "git": {k: summary[k] for k in ("git_count", "git_bytes", "git_inventory_sha256")}, "git_structure": summary["git_structure"], "git_verification": summary["git_verification"], "entrypoints_fresh_equals_plan_source": True},
        "routes": ROUTES, "commands": build_commands(cp), "execution_order": ["W34", "SP"],
        "entrypoints_verified_from_source": ep,
        "pypdf_environment": {"PYTHONUSERBASE": PYTHONUSERBASE, "isolated_home": "{scratch}/iso-home", "checked_by": "data-preflight"},
        "f1_baseline_binding": {"reviewed_inventory_files_verified_before_parse": True, "fail_closed_before_marker": True, "plan_pins_equality": True, "refusals_persisted_under": "real-prep-v5/refusals/refusal-*.json"},
        "f2_entrypoints": {"fresh_inspection_compared_to_plan": True, "when": ["plan", "W34 data-preflight", "W34 execute preflight after marker", "SP DATA before SP marker", "SP execute preflight after marker"], "fail_closed_before_child": True, "refusals_persisted_under": "real-prep-v5/refusals/refusal-*.json"},
        "f3_supervision": {"unreaped_leader_via": "os.waitid(P_PID,pid,WEXITED|WNOHANG|WNOWAIT) until group cleanup", "monotonic_remaining_budget": True, "timeout_sec": TIMEOUT_SEC, "term_grace_sec": TERM_GRACE_SEC, "child_umask": "0o002", "term": "SIGTERM to owned pgid before reap", "grace_then": "SIGKILL to owned pgid before reap even if leader exited; process-live scan excludes zombie leader", "disappearance_handling": "ProcessLookupError recorded as benign group disappearance", "reap": "leader reaped only after all group signals; post-reap group observation is /proc-only and never signals numeric group", "partial_observer_and_exit_record": "supervision JSON returned by run_supervised and written in run_dir for every return/exception with events, leader exit/reap, returncode, cleanup outcomes", "return_record": "run_supervised returns rec; exceptions still propagate after partial record write", "exception_safe_ownership": "all exceptions trigger TERM/KILL/reap cleanup for owned group before failure evidence", "residual_live_members_after_normal_exit_cleaned": True},
        "f4_evidence_scope": {"run_dir_rule": "fresh direct child run-<stamp> under real-prep-v5 only; reject inside operational/source copy or .git; refuse symlink/alias", "scratch_rule": "fresh /tmp/opencode/reader-real-v5-run-<stamp>, rejected if resolved inside copy/source/.git", "all_run_evidence_in_one_fresh_run_dir": True, "refusals_recorded_outside_copy": True, "refusal_files": "real-prep-v5/refusals/refusal-<stage>-<stamp>.json"},
        "sp_data_rule": "separate SP DATA preflight against actual checked W34 post runs and writes SP-DATA.json BEFORE any SP marker; failure writes independent SP-DATA-failure.json and preserves W34 outputs/evidence",
        "failure_evidence": {"per_route_files_in_run_dir": ["W34-supervision.json", "W34-failure.json if failed", "W34-post-inventory.json", "SP-DATA.json", "SP-DATA-failure.json if failed", "SP-supervision.json", "SP-failure.json if failed", "execute-failure.json fallback", "run-evidence.json"], "refusals": "real-prep-v5/refusals/refusal-<stage>-<stamp>.json", "preserve_partial_outputs": True, "cleanup_allowed": False, "retry_allowed": False},
        "success_path_shape_checks": {"pre_inventory": "assert_inventory_shape on pre34/pre_sp (includes nodes)", "stdout": "assert_stdout_shape exact STDOUT_KEYS/status/64-hex sha for W34 and SP", "post": "assert_post_shape + assert_inventory_shape on post_obj", "sp_equalities": "pre_sp files/dirs/nodes/count/total/inventory_sha must equal checked W34 post; SP DATA rechecks exact equality and output mode/SHA"},
        "markers": {"W34": "raw-marker-W34.json before W34 preflight", "SP": "raw-marker-SP.json only after W34 post verified and SP DATA PASS", "exclusive": True, "in_run_dir_not_copy": True},
        "data_preflight": {"W34": "NOT_RUN_AT_PLAN_TIME", "SP": "DEFERRED_PENDING_W34_POST"},
        "independent_confirmation": {"required_before_execute": True, "schema_version": CONFIRM_SCHEMA, "required_fields": {"verdict": "PASS", "independent_of_author_and_implementer": True, "plan_sha256": "<sha256 plan.json>", "script_sha256": s256_file(SCRIPT), "baseline_worktree_inventory_sha256": BW_SHA, "baseline_git_inventory_sha256": BG_SHA, "approved_routes": ["W34", "SP"]}, "status": "PENDING"},
        "boundary": "No writer; same verified v3 copy/baseline; no new setup; no project imports; no reconstruct Git; prior files untouched.",
    }
    write_json_x(plan_path, plan)
    print(json.dumps({"status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION", "plan": str(plan_path), "plan_sha256": s256_file(plan_path), "script_sha256": s256_file(SCRIPT)}, indent=2))
    return 0


def cmd_data_preflight(args):
    plan_path = pathlib.Path(args.plan) if args.plan else PREP / "plan.json"
    out_path = pathlib.Path(args.out) if args.out else PREP / "data-preflight-W34.json"
    if not plan_path.is_file() or plan_path.is_symlink() or out_path.exists() or out_path.resolve().parent != PREP.resolve():
        raise PrepError("plan missing or output path invalid")
    plan = json.loads(plan_path.read_text())
    if plan.get("schema") != "rephase-1-reader-real-prep-v5-plan-v1" or s256_file(SCRIPT) != plan["script_sha256"]:
        raise PrepError("plan schema/script mismatch")
    if plan["copy_identity"].get("candidate_work") != str(COPY) or plan["copy_identity"].get("no_new_setup") is not True:
        raise PrepError("plan copy identity mismatch")
    pins = load_pins()
    reviewed = verify_reviewed_pins()
    bases = load_reviewed_baselines(plan)
    scratch = make_scratch("data")
    rawg = PREP / "raw-git-data-preflight"
    if rawg.exists():
        raise PrepError("raw-git-data-preflight exists")
    fresh_ep = inspect_entrypoints(COPY, pins)
    if fresh_ep != plan["entrypoints_verified_from_source"]:
        raise PrepError("fresh entrypoints differ from plan (F2)")
    cmds = verify_commands(plan, COPY, fresh_ep)
    summary, pre_w = verify_baseline_copy(pins, bases, scratch, rawg, expected_ep=plan["entrypoints_verified_from_source"])
    if summary["derived_totals"] != plan["derived_totals"]:
        raise PrepError("derived totals differ from plan")
    pyp = pypdf_visibility(scratch)
    post_w = walk_tree(COPY)
    post_g = walk_tree(COPY / ".git", skip_root_git=False)
    if post_w["files"] != pre_w["files"] or post_w["dirs"] != pre_w["dirs"] or post_w["nodes"] != pre_w["nodes"]:
        raise PrepError("copy changed during W34 DATA preflight")
    if post_g["files"] != bases["bg"]["files"] or post_g["dirs"] != bases["bg"]["dirs"]:
        raise PrepError("copy .git changed during W34 DATA preflight")
    out = {
        "schema": "rephase-1-reader-real-prep-v5-data-preflight-v1",
        "status": "DATA_PREFLIGHT_PASS", "utc": utc(),
        "plan_path": str(plan_path), "plan_sha256": s256_file(plan_path), "script_sha256": s256_file(SCRIPT),
        "copy": str(COPY), "reviewed_v3_evidence_preserved": reviewed,
        "f1_baseline_binding": {"reviewed_inventory_files_verified_before_parse": True, "file_binding": bases["file_binding_before_parse"], "internal": bases["internal"], "plan_pins_match": True, "copy_matches_baseline_exactly": True},
        "f2_entrypoints": {"fresh_inspection_equals_plan": True, "entrypoints": fresh_ep},
        "w34": {"status": "DATA_PREFLIGHT_PASS", "route": "W34", "planned_command": cmds["W34"], "preflight": {k: summary[k] for k in summary if k not in ("entrypoints_fresh", "git_verification")}, "git_verification": summary["git_verification"], "entrypoint": fresh_ep["W34"], "writes_to_copy": []},
        "sp_data": {"status": "DEFERRED_PENDING_W34_POST", "reason": "requires actual checked W34 post; separate SP DATA must run before SP marker/preflight", "static_source_entrypoint_checked": True},
        "pypdf_isolated_env": pyp,
        "markers_created": [], "children_launched": [], "project_imports": [], "network": False, "real_writer_executed": False,
        "copy_unchanged_after_data_preflight": True, "git_unchanged_after_data_preflight": True,
        "scratch": str(scratch), "raw_git_dir": str(rawg),
        "evidence_scope": "all persistent evidence under notes/rephase-1-reader-repair-20261223/real-prep-v5/",
        "boundary": "W34 DATA only; no markers/children/writer; SP DATA deferred; independent confirmation still required before execute.",
    }
    write_json_x(out_path, out)
    print(json.dumps({"status": "DATA_PREFLIGHT_PASS", "out": str(out_path), "w34": "PASS", "sp_data": "DEFERRED_PENDING_W34_POST", "f1": "PASS", "f2": "PASS", "pypdf_visible": pyp["visible"], "markers_created": [], "children_launched": [], "real_writer_executed": False}, indent=2))
    return 0


# ---- F3/F4 execution supervisor helpers (prepared, not exercised by DATA) ----

def path_inside(child, parent):
    c, p = os.path.realpath(child), os.path.realpath(parent)
    return c == p or c.startswith(p + os.sep)


def validate_run_paths(run_dir, scratch):
    cp_real, src_real = os.path.realpath(COPY), os.path.realpath(SOURCE)
    prep_real = os.path.realpath(PREP)
    rd = pathlib.Path(run_dir)
    if rd.is_symlink() or os.path.lexists(rd) or rd.parent.resolve() != PREP.resolve() or not rd.name.startswith("run-"):
        raise PrepError("F4 run_dir must be a fresh direct child run-* of real-prep-v5")
    for forbidden in (COPY, SOURCE, COPY / ".git", SOURCE / ".git", WS / ".git"):
        if path_inside(rd, forbidden):
            raise PrepError(f"F4 run_dir inside forbidden path {forbidden}")
    rd_real = os.path.realpath(rd)
    if not (rd_real == str(rd.parent.resolve() / rd.name) and path_inside(rd_real, PREP) and not path_inside(rd_real, COPY) and not path_inside(rd_real, SOURCE)):
        raise PrepError("F4 run_dir alias/containment invalid")
    sc = pathlib.Path(scratch)
    if os.path.lexists(sc) or sc.is_symlink():
        raise PrepError("F4 scratch exists/alias")
    for forbidden in (COPY, SOURCE, COPY / ".git", SOURCE / ".git", WS / ".git"):
        if path_inside(sc, forbidden):
            raise PrepError(f"F4 scratch inside forbidden path {forbidden}")
    if path_inside(sc, PREP):
        raise PrepError("F4 scratch must be outside evidence packet (use /tmp/opencode)")
    return rd, sc


def _proc_live_members(pgid):
    live = []
    try:
        names = os.listdir("/proc")
    except OSError:
        return None
    for name in names:
        if not name.isdigit():
            continue
        try:
            text = pathlib.Path("/proc", name, "stat").read_text()
            after = text[text.rfind(")") + 2:].split()
            state, pgrp = after[0], int(after[2])
        except (OSError, ValueError, IndexError):
            continue
        if pgrp == pgid and state != "Z":
            live.append(int(name))
    return live


def _proc_group_members(pgid):
    members = []
    try:
        names = os.listdir("/proc")
    except OSError:
        return None
    for name in names:
        if not name.isdigit():
            continue
        try:
            text = pathlib.Path("/proc", name, "stat").read_text()
            after = text[text.rfind(")") + 2:].split()
            pgrp = int(after[2])
        except (OSError, ValueError, IndexError):
            continue
        if pgrp == pgid:
            members.append(int(name))
    return members


def _observe_group_after_reap(pgid, grace_sec, rec, ev):
    """Observe-only post-reap group check: never signal after leader reap."""
    kd = time.monotonic() + grace_sec
    while True:
        members = _proc_group_members(pgid)
        if members == []:
            rec["group_gone_after_reap"] = True
            ev("group_observed_gone_after_reap")
            return True
        if members is None:
            rec["group_gone_after_reap"] = False
            rec["group_cleanup_failed"] = True
            rec["group_observation_failed"] = True
            ev("group_observation_failed_after_reap")
            return False
        if time.monotonic() >= kd:
            rec["group_gone_after_reap"] = False
            rec["group_cleanup_failed"] = True
            rec["remaining_members_after_reap_observed"] = members
            ev("group_members_observed_after_reap", members=members)
            return False
        time.sleep(min(0.05, max(0.0, kd - time.monotonic())))


def _observe_leader(pid):
    """Return (state, info): 'running', 'exited' (with siginfo summary) or
    'missing'. Uses waitid WNOWAIT so the leader remains unreaped."""
    try:
        si = os.waitid(os.P_PID, pid, os.WEXITED | os.WNOHANG | os.WNOWAIT)
    except ChildProcessError as exc:
        return "missing", {"error": str(exc)}
    if si is None:
        return "running", None
    return "exited", {"si_code": int(si.si_code), "si_status": int(si.si_status), "si_pid": int(si.si_pid)}


def run_supervised(argv, cwd, env, stdout_path, stderr_path, supervision_path, timeout_sec, grace_sec):
    """Owned-group supervision with unreaped leader retention, monotonic
    remaining budgets, TERM grace forced group SIGKILL, reap, event record and
    exception-safe cleanup. Always attempts to write supervision_path."""
    rec = {"argv": argv, "cwd": str(cwd), "env": env, "timeout_sec": timeout_sec, "term_grace_sec": grace_sec, "pid": None, "pgid": None, "started_utc": utc(), "events": [], "timed_out": False, "term_sent": False, "term_disappeared": False, "kill_sent": False, "kill_disappeared": False, "leader_exit_observed": False, "leader_exit_info": None, "leader_reaped": False, "exit_status": None, "returncode": None, "group_gone_after_reap": None, "group_cleanup_failed": False, "exception": None, "stdout_bytes": None, "stderr_bytes": None, "stdout_sha256": None, "stderr_sha256": None}
    out_f = err_f = None
    proc = None

    def ev(name, **kw):
        e = {"event": name, "utc": utc(), "mono": time.monotonic()}
        e.update(kw)
        rec["events"].append(e)

    def signal_group(sig, name):
        if rec.get("leader_reaped"):
            ev("signal_refused_after_reap", name=name)
            raise PrepError("refusing to signal group after leader reap")
        try:
            os.killpg(rec["pgid"], sig)
            ev(name, signal=int(sig), delivered=True)
            return True
        except ProcessLookupError:
            ev(name, signal=int(sig), delivered=False, disappeared=True)
            return False

    def reap_leader():
        if rec["leader_reaped"] or proc is None:
            return
        try:
            pid, status = os.waitpid(rec["pid"], 0)
        except ChildProcessError as exc:
            ev("waitpid_child_process_error", error=str(exc))
            rec["leader_reaped"] = True
            return
        rc = os.waitstatus_to_exitcode(status) if hasattr(os, "waitstatus_to_exitcode") else (os.WTERMSIG(status) if os.WIFSIGNALED(status) else os.WEXITSTATUS(status))
        proc.returncode = rc
        rec.update({"leader_reaped": True, "exit_status": int(status), "returncode": rc})
        ev("leader_reaped", returncode=rc, wait_status=int(status))

    def cleanup_owned(reason, allow_grace=True):
        if proc is None or rec["pgid"] is None:
            return
        if rec["leader_reaped"]:
            if rec["group_gone_after_reap"] is None:
                _observe_group_after_reap(rec["pgid"], rec["term_grace_sec"], rec, ev)
            return
        if not rec["leader_exit_observed"]:
            st, info = _observe_leader(rec["pid"])
            if st == "exited":
                rec["leader_exit_observed"] = True
                rec["leader_exit_info"] = info
                ev("leader_exit_observed", reason=reason, **info)
        live = _proc_live_members(rec["pgid"])
        if live is None or live:
            rec.setdefault("members_in_cleanup", []).append({"utc": utc(), "members": live, "reason": reason})
            signal_group(signal.SIGTERM, "cleanup_term")
            if allow_grace:
                gd = time.monotonic() + rec["term_grace_sec"]
                while True:
                    if not rec["leader_exit_observed"]:
                        st, info = _observe_leader(rec["pid"])
                        if st == "exited":
                            rec["leader_exit_observed"] = True
                            rec["leader_exit_info"] = info
                            ev("leader_exit_observed", reason=reason, **info)
                    live = _proc_live_members(rec["pgid"])
                    if rec["leader_exit_observed"] and not live:
                        break
                    rem = gd - time.monotonic()
                    if rem <= 0:
                        break
                    time.sleep(min(0.05, rem))
            live = _proc_live_members(rec["pgid"])
            if live is None or live or (not rec["leader_exit_observed"]):
                if signal_group(signal.SIGKILL, "cleanup_kill"):
                    rec["kill_sent"] = True
        else:
            ev("cleanup_no_live_members", reason=reason)
        reap_leader()
        if rec["pgid"] is not None:
            _observe_group_after_reap(rec["pgid"], rec["term_grace_sec"], rec, ev)

    try:
        out_f = pathlib.Path(stdout_path).open("xb")
        err_f = pathlib.Path(stderr_path).open("xb")
        ev("starting")
        proc = subprocess.Popen(argv, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL, stdout=out_f, stderr=err_f, start_new_session=True, close_fds=True)
        rec["pid"] = proc.pid
        rec["pgid"] = proc.pid
        try:
            rec["pgid"] = os.getpgid(proc.pid)
        except ProcessLookupError:
            rec["pgid"] = proc.pid
        ev("spawned", pid=rec["pid"], pgid=rec["pgid"])
        if rec["pgid"] != rec["pid"]:
            raise PrepError(f"child group ownership mismatch pid={rec['pid']} pgid={rec['pgid']}")
        start_mono = time.monotonic()
        deadline = start_mono + timeout_sec
        leader_exited = False
        timed_out = False
        while True:
            st, info = _observe_leader(rec["pid"])
            if st == "exited":
                leader_exited = True
                rec["leader_exit_observed"] = True
                rec["leader_exit_info"] = info
                ev("leader_exit_observed", **info)
                break
            if st == "missing":
                ev("leader_missing", **(info or {}))
                raise PrepError("leader disappeared before observation/reap")
            rem = deadline - time.monotonic()
            if rem <= 0:
                timed_out = True
                rec["timed_out"] = True
                ev("timeout_reached", remaining=rem, deadline_mono=deadline)
                break
            time.sleep(min(0.05, rem))
        if timed_out:
            term_deadline = time.monotonic() + grace_sec
            if signal_group(signal.SIGTERM, "term_to_group"):
                rec["term_sent"] = True
            else:
                rec["term_disappeared"] = True
            while True:
                if not rec["leader_exit_observed"]:
                    st, info = _observe_leader(rec["pid"])
                    if st == "exited":
                        rec["leader_exit_observed"] = True
                        rec["leader_exit_info"] = info
                        ev("leader_exit_observed_during_grace", **info)
                    elif st == "missing":
                        ev("leader_missing_during_grace")
                live = _proc_live_members(rec["pgid"])
                if rec["leader_exit_observed"] and live == []:
                    break
                rem = term_deadline - time.monotonic()
                if rem <= 0:
                    ev("term_grace_expired", remaining=rem)
                    break
                time.sleep(min(0.05, rem))
            live = _proc_live_members(rec["pgid"])
            if live is None or live or not rec["leader_exit_observed"]:
                if signal_group(signal.SIGKILL, "kill_remaining_group"):
                    rec["kill_sent"] = True
                else:
                    rec["kill_disappeared"] = True
            else:
                ev("group_empty_at_grace_end_no_kill")
            # Keep leader unreaped through all group TERM/KILL signals above; now reap.
            if not rec["leader_exit_observed"]:
                # wait briefly for unreaped leader exit observation after KILL; still no reap yet
                kd = time.monotonic() + grace_sec
                while not rec["leader_exit_observed"] and time.monotonic() < kd:
                    st, info = _observe_leader(rec["pid"])
                    if st == "exited":
                        rec["leader_exit_observed"] = True
                        rec["leader_exit_info"] = info
                        ev("leader_exit_observed_after_kill", **info)
                        break
                    if st == "missing":
                        ev("leader_missing_after_kill")
                        break
                    time.sleep(0.05)
            reap_leader()
            if rec["pgid"] is not None:
                _observe_group_after_reap(rec["pgid"], grace_sec, rec, ev)
        else:
            # Leader exited before timeout while still unreaped; clean any live descendants first.
            live = _proc_live_members(rec["pgid"])
            if live is None or live:
                rec["residual_members_at_normal_exit"] = list(live or [])
                ev("residual_members_after_leader_exit", members=live)
                signal_group(signal.SIGTERM, "normal_exit_residual_term")
                gd = time.monotonic() + grace_sec
                while True:
                    live = _proc_live_members(rec["pgid"])
                    if not live or time.monotonic() >= gd:
                        break
                    time.sleep(min(0.05, max(0.0, gd - time.monotonic())))
                if live:
                    signal_group(signal.SIGKILL, "normal_exit_residual_kill")
                    rec["kill_sent"] = True
            reap_leader()
            if rec["pgid"] is not None:
                _observe_group_after_reap(rec["pgid"], grace_sec, rec, ev)
        rec["ended_utc"] = utc()
    except BaseException as exc:
        rec["exception"] = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc(), "utc": utc()}
        ev("exception", type=type(exc).__name__, message=str(exc))
        try:
            cleanup_owned("exception-safe ownership cleanup", allow_grace=True)
        except BaseException as cexc:
            rec["cleanup_exception"] = {"type": type(cexc).__name__, "message": str(cexc), "traceback": traceback.format_exc()}
            ev("cleanup_exception", message=str(cexc))
        rec["ended_utc"] = utc()
        raise
    finally:
        if out_f is not None:
            try:
                out_f.close()
            except Exception:
                pass
        if err_f is not None:
            try:
                err_f.close()
            except Exception:
                pass
        for key, p in (("stdout", stdout_path), ("stderr", stderr_path)):
            pp = pathlib.Path(p)
            if pp.exists():
                rec[f"{key}_bytes"] = pp.stat().st_size
                rec[f"{key}_sha256"] = s256_file(pp)
        # Preserve partial/full supervision record; never overwrite an earlier one.
        sp = pathlib.Path(supervision_path)
        if not sp.exists():
            try:
                write_json_x(sp, rec)
            except Exception as wexc:
                rec["record_write_error"] = str(wexc)
        else:
            try:
                write_json_replace(sp, rec)
            except Exception as wexc:
                rec["record_write_error"] = str(wexc)
    return rec


def cmd_smoke(args):
    out_path = pathlib.Path(args.out) if args.out else PREP / "smoke-evidence.json"
    smoke_dir = PREP / "smoke"
    if out_path.exists() or smoke_dir.exists() or out_path.resolve().parent != PREP.resolve():
        raise PrepError("smoke output path/dir not fresh or not under real-prep-v5")
    if out_path != smoke_dir / "smoke-evidence.json" and out_path.resolve().parent != PREP.resolve():
        raise PrepError("smoke output path invalid")
    # use one evidence dir inside packet for logs and evidence
    smoke_out = smoke_dir / "smoke-evidence.json"
    if smoke_out.exists():
        raise PrepError("smoke evidence exists")
    os.mkdir(smoke_dir)
    sc = make_scratch("smoke")
    env = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "HOME": str(sc / "iso-home"), "TMPDIR": str(sc / "iso-tmp"), "LANG": "C", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": PYTHONUSERBASE}
    required = {"argv", "cwd", "env", "pid", "pgid", "started_utc", "events", "timed_out", "term_sent", "term_disappeared", "kill_sent", "kill_disappeared", "leader_exit_observed", "leader_exit_info", "leader_reaped", "exit_status", "returncode", "group_gone_after_reap", "group_cleanup_failed", "exception", "stdout_bytes", "stderr_bytes", "stdout_sha256", "stderr_sha256"}

    def check_rec(rec, path, label):
        if not isinstance(rec, dict) or not required.issubset(rec):
            raise PrepError(f"{label}: supervisor return shape invalid")
        if not path.is_file() or json.loads(path.read_text()) != rec:
            raise PrepError(f"{label}: supervision record file mismatch")
        names = [e.get("event") for e in rec["events"]]
        if any(str(n).startswith("post_reap") for n in names):
            raise PrepError(f"{label}: post-reap signal event present")
        if rec.get("group_cleanup_failed") or rec.get("exception") or not rec.get("leader_reaped") or rec.get("group_gone_after_reap") is not True:
            raise PrepError(f"{label}: cleanup/reap failure")
        # prove no signal events after leader_reaped event index
        if "leader_reaped" in names:
            idx = names.index("leader_reaped")
            after = [n for n in names[idx + 1:] if "signal" in str(n) or "term_to_group" in str(n) or "kill" in str(n)]
            if after:
                raise PrepError(f"{label}: signal after reap event {after}")
        return {"event_order_tail": names[-8:], "no_post_reap_signal": True, "record_file_matches_return": True}

    # 1. harmless stdlib child success
    code_ok = "import sys; print('smoke-ok'); print('smoke-err', file=sys.stderr)"
    rec_ok = run_supervised(["python3", "-B", "-c", code_ok], sc, env, smoke_dir / "success.stdout.log", smoke_dir / "success.stderr.log", smoke_dir / "success-supervision.json", 5, 1)
    if rec_ok.get("returncode") != 0 or rec_ok.get("timed_out") or rec_ok.get("term_sent") or rec_ok.get("kill_sent") or rec_ok.get("residual_members_at_normal_exit"):
        raise PrepError(f"success smoke failed: {rec_ok.get('returncode')}")
    ok_chk = check_rec(rec_ok, smoke_dir / "success-supervision.json", "success-smoke")
    if "smoke-ok" not in (smoke_dir / "success.stdout.log").read_text() or "smoke-err" not in (smoke_dir / "success.stderr.log").read_text():
        raise PrepError("success smoke logs mismatch")
    # 2. harmless stdlib child ignoring TERM -> timeout TERM grace then KILL/reap
    code_to = "import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(30)"
    rec_to = run_supervised(["python3", "-B", "-c", code_to], sc, env, smoke_dir / "timeout.stdout.log", smoke_dir / "timeout.stderr.log", smoke_dir / "timeout-supervision.json", 0.3, 0.5)
    if not (rec_to.get("timed_out") and rec_to.get("term_sent") and rec_to.get("kill_sent") and rec_to.get("leader_reaped")):
        raise PrepError("timeout smoke did not exercise TERM/grace/KILL/reap")
    if rec_to.get("group_gone_after_reap") is not True or rec_to.get("returncode") not in (-9, 137):
        raise PrepError(f"timeout smoke reap/rc invalid: {rec_to.get('returncode')}")
    to_chk = check_rec(rec_to, smoke_dir / "timeout-supervision.json", "timeout-smoke")
    # 3. shape helper self-checks for success-path dict shapes (pre nodes, stdout, post)
    fake_inv = {"files": {"x": {"bytes": 1, "sha256": s256_bytes(b"x"), "mode": "0o644", "nlink": 1}}, "dirs": [], "nodes": {"x": {"dev": 0, "ino": 1, "nlink": 1, "mtime_ns": 0, "mode": "0o644", "kind": "file"}}, "count": 1, "total_bytes": 1, "inventory_sha256": jdigest({"x": {"bytes": 1, "sha256": s256_bytes(b"x"), "mode": "0o644", "nlink": 1}})}
    assert_inventory_shape(fake_inv, "shape smoke inventory")
    fake_stdout = {"issue_id": "2026-W34", "structured_surface": "sources/2026-W34/publication/v2/reader-surface-input-v2.json", "surface_sha256": "0" * 64, "status": "SURFACE_MATERIALIZED"}
    assert_stdout_shape(fake_stdout, "shape smoke stdout")
    fake_post = {"count": 1, "bytes": 1, "inventory_sha256": fake_inv["inventory_sha256"], "new_files": ["x"], "new_dirs": [], "output": {"rel": "x", "bytes": 1, "sha256": s256_bytes(b"x"), "mode": "0o644"}, "post_obj": fake_inv}
    assert_post_shape(fake_post, "shape smoke post")
    out = {"schema": "rephase-1-reader-real-prep-v5-supervisor-smoke-v1", "status": "SUPERVISOR_SMOKE_PASS", "utc": utc(), "script_sha256": s256_file(SCRIPT), "scratch": str(sc), "success": {"record": rec_ok, "checks": ok_chk, "stdout_sha256": s256_file(smoke_dir / "success.stdout.log"), "stderr_sha256": s256_file(smoke_dir / "success.stderr.log")}, "timeout_kill": {"record": rec_to, "checks": to_chk, "stdout_sha256": s256_file(smoke_dir / "timeout.stdout.log"), "stderr_sha256": s256_file(smoke_dir / "timeout.stderr.log")}, "shape_helpers_checked": {"inventory_pre_nodes": True, "stdout": True, "post": True}, "project_imports": [], "git_commands": [], "writer": False, "markers": [], "child_kind": "harmless stdlib python -B -c in /tmp/opencode scratch"}
    write_json_x(smoke_out, out)
    print(json.dumps({"status": "SUPERVISOR_SMOKE_PASS", "out": str(smoke_out), "success_rc": rec_ok["returncode"], "timeout_rc": rec_to["returncode"], "timeout_kill": rec_to["kill_sent"], "group_gone": rec_to["group_gone_after_reap"]}, indent=2))
    return 0


def cmd_execute(args):
    plan_path = pathlib.Path(args.plan) if args.plan else PREP / "plan.json"
    conf_path, run_dir = pathlib.Path(args.confirmation), pathlib.Path(args.run_dir)
    scratch = pathlib.Path("/tmp/opencode") / f"reader-real-v5-run-{run_dir.name[4:] if run_dir.name.startswith('run-') else run_dir.name}"
    rd = sc = None
    pre_stage = "pre-run"
    try:
        if not plan_path.is_file() or not conf_path.is_file():
            raise PrepError("plan/confirmation missing")
        plan = json.loads(plan_path.read_text())
        if plan.get("schema") != "rephase-1-reader-real-prep-v5-plan-v1" or s256_file(SCRIPT) != plan["script_sha256"]:
            raise PrepError("plan schema/script mismatch")
        conf = json.loads(conf_path.read_text())
        required = {"schema_version": CONFIRM_SCHEMA, "verdict": "PASS", "independent_of_author_and_implementer": True, "plan_sha256": s256_file(plan_path), "script_sha256": plan["script_sha256"], "baseline_worktree_inventory_sha256": BW_SHA, "baseline_git_inventory_sha256": BG_SHA, "approved_routes": ["W34", "SP"]}
        for k, v in required.items():
            if conf.get(k) != v:
                raise PrepError(f"independent confirmation mismatch {k}")
        if not str(conf.get("confirmed_utc", "")).endswith("Z"):
            raise PrepError("confirmation timestamp invalid")
        pre_stage = "F1-F2-pins"
        pins = load_pins()
        verify_reviewed_pins()
        bases = load_reviewed_baselines(plan)  # F1 before parsing inventory JSON
        fresh_ep = inspect_entrypoints(COPY, pins)
        if fresh_ep != plan["entrypoints_verified_from_source"]:
            raise PrepError("fresh entrypoints differ from plan (F2)")
        cmds = verify_commands(plan, COPY, fresh_ep)
        pre_stage = "F4-run-paths"
        rd, sc = validate_run_paths(run_dir, scratch)
        pre_stage = "run-paths-create"
        os.makedirs(sc)
        for d in ("git-cwd", "iso-home", "iso-tmp"):
            os.mkdir(sc / d)
        rd.mkdir(parents=False, exist_ok=False)
    except BaseException as exc:
        write_refusal_persistent(pre_stage, exc, {"requested_run_dir": str(run_dir), "requested_scratch": str(scratch), "plan_path": str(plan_path), "confirmation_path": str(conf_path)})
        raise
    summary = {"schema": "rephase-1-reader-real-prep-v5-run-v1", "status": "RUNNING", "plan_sha256": s256_file(plan_path), "confirmation_sha256": s256_file(conf_path), "script_sha256": s256_file(SCRIPT), "run_dir": str(rd), "scratch": str(sc), "child_umask": "0o002", "f1_baseline_binding": bases["file_binding_before_parse"], "f1_internal": bases["internal"], "f2_entrypoints_match_plan": True, "routes": {}, "markers": [], "failure_files": {"W34": "W34-failure.json", "SP": "SP-failure.json", "SP-DATA": "SP-DATA-failure.json", "execute": "execute-failure.json"}}
    os.umask(CHILD_UMASK)
    fail_names = {"W34": "W34-failure.json", "SP": "SP-failure.json", "SP-DATA": "SP-DATA-failure.json", "execute": "execute-failure.json"}

    def failure(stage, exc, extra=None):
        rec = {"status": "REAL_SURFACE_ONLY_FAILED", "stage": stage, "utc": utc(), "error": {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}}
        if extra:
            rec.update(extra)
        fp = rd / fail_names.get(stage, f"{stage}-failure.json")
        if not fp.exists():
            write_json_x(fp, rec)
        summary.update({"status": "REAL_SURFACE_ONLY_FAILED", "failure_stage": stage, "failure_file": str(fp), "failure_file_basename": fp.name, "failure": rec["error"]})
        ep = rd / "run-evidence.json"
        if not ep.exists():
            write_json_x(ep, summary)
        return 1

    try:
        w34, sp = ROUTES[0], ROUTES[1]
        try:
            # W34 exclusive marker BEFORE W34 preflight.
            m34 = rd / "raw-marker-W34.json"
            write_json_x(m34, {"route": "W34", "created_utc": utc(), "plan_sha256": summary["plan_sha256"], "argv": cmds["W34"]["argv"]})
            summary["markers"].append({"route": "W34", "path": str(m34), "sha256": s256_file(m34)})
            summary["routes"]["W34"] = {"status": "PREFLIGHT_RUNNING", "marker": {"path": str(m34), "sha256": s256_file(m34)}}
            summ34, pre34 = verify_baseline_copy(pins, bases, sc, rd / "raw-git-W34-preflight", expected_ep=plan["entrypoints_verified_from_source"])
            assert_inventory_shape(pre34, "W34 pre")
            if summ34["derived_totals"] != plan["derived_totals"]:
                raise PrepError("W34 derived totals differ plan")
            summary["f1_baseline_binding_verified_in_execute"] = True
            summary["f2_fresh_entrypoints_match_plan"] = True
            summary["routes"]["W34"]["preflight"] = {"baseline_match": True, "entrypoints_match_plan": True, "count": pre34["count"], "bytes": pre34["total_bytes"], "inventory_sha256": pre34["inventory_sha256"], "pre_nodes_count": len(pre34["nodes"])}
            pyp = pypdf_visibility(sc)
            summary["pypdf_preflight"] = pyp
            cmd34 = cmds["W34"]
            env34 = {k: (v.replace("{scratch}", str(sc)) if isinstance(v, str) else v) for k, v in cmd34["env_template"].items()}
            summary["routes"]["W34"]["supervision_record"] = str(rd / "W34-supervision.json")
            child34 = run_supervised(cmd34["argv"], pathlib.Path(cmd34["cwd"]), env34, rd / "W34.stdout.log", rd / "W34.stderr.log", rd / "W34-supervision.json", cmd34["timeout_sec"], cmd34["term_grace_sec"])
            summary["routes"]["W34"]["child"] = child34
            if not isinstance(child34, dict) or child34.get("timed_out") or child34.get("returncode") != 0 or child34.get("group_cleanup_failed") or child34.get("group_gone_after_reap") is not True or not child34.get("leader_reaped") or child34.get("residual_members_at_normal_exit") or child34.get("exception"):
                raise PrepError(f"W34 child failed/timeout/cleanup rc={child34.get('returncode') if isinstance(child34, dict) else 'non-dict'} timed_out={child34.get('timed_out') if isinstance(child34, dict) else None}")
            out34 = json.loads((rd / "W34.stdout.log").read_text())
            assert_stdout_shape(out34, "W34")
            if out34.get("issue_id") != "2026-W34" or out34.get("structured_surface") != w34["output"] or out34.get("surface_sha256") != s256_file(COPY / w34["output"]):
                raise PrepError("W34 stdout/output contract mismatch")
            p34 = verify_route_post(pre34, w34, pins, bases, summary)
            assert_post_shape(p34, "W34")
            summary["routes"]["W34"].update({"status": "PASS", "stdout_json": out34, "post": {k: p34[k] for k in ("count", "bytes", "inventory_sha256", "output")}, "new_files": p34["new_files"], "new_dirs": p34["new_dirs"]})
            w34_post = p34["post_obj"]
            assert_inventory_shape(w34_post, "W34 post_obj")
            write_json_x(rd / "W34-post-inventory.json", {"schema": "rephase-1-reader-real-prep-v5-w34-post-v1", "created_utc": utc(), "count": w34_post["count"], "total_bytes": w34_post["total_bytes"], "inventory_sha256": w34_post["inventory_sha256"], "dirs": w34_post["dirs"], "files": w34_post["files"], "nodes": w34_post["nodes"]})
        except BaseException as exc:
            extra = {"supervision_partial": str(rd / "W34-supervision.json")} if (rd / "W34-supervision.json").exists() else {}
            return failure("W34", exc, extra)
        # Separate SP DATA against actual checked W34 post BEFORE SP marker/preflight.
        try:
            spdata = verify_sp_data(pins, bases, plan, w34_post, sc, summary["routes"]["W34"]["stdout_json"])
            write_json_x(rd / "SP-DATA.json", spdata)
            summary["sp_data"] = {"status": "SP_DATA_PASS", "path": str(rd / "SP-DATA.json"), "sha256": s256_file(rd / "SP-DATA.json"), "before_sp_marker": True}
        except BaseException as exc:
            return failure("SP-DATA", exc, {"sp_marker_created": False, "w34_outputs_preserved": True, "w34_post_inventory_sha256": w34_post["inventory_sha256"]})
        try:
            # SP exclusive marker only after W34 post verified and SP DATA PASS.
            msp = rd / "raw-marker-SP.json"
            write_json_x(msp, {"route": "SP", "created_utc": utc(), "plan_sha256": summary["plan_sha256"], "argv": cmds["SP"]["argv"], "w34_post_inventory_sha256": w34_post["inventory_sha256"], "sp_data_sha256": summary["sp_data"]["sha256"]})
            summary["markers"].append({"route": "SP", "path": str(msp), "sha256": s256_file(msp)})
            summary["routes"]["SP"] = {"status": "PREFLIGHT_RUNNING", "marker": {"path": str(msp), "sha256": s256_file(msp)}, "sp_data": summary["sp_data"]}
            pre_sp = walk_tree(COPY)
            assert_inventory_shape(pre_sp, "SP pre")
            if any(pre_sp[k] != w34_post[k] for k in ("files", "dirs", "nodes", "inventory_sha256", "count", "total_bytes")):
                raise PrepError("SP preflight baseline differs from checked W34 post")
            fresh_ep_sp = inspect_entrypoints(COPY, pins)
            if fresh_ep_sp != plan["entrypoints_verified_from_source"]:
                raise PrepError("SP preflight fresh entrypoints differ plan (F2)")
            summary["routes"]["SP"]["preflight"] = {"equals_checked_w34_post": True, "entrypoints_match_plan": True, "count": pre_sp["count"], "bytes": pre_sp["total_bytes"], "inventory_sha256": pre_sp["inventory_sha256"], "pre_nodes_count": len(pre_sp["nodes"])}
            cmdsp = cmds["SP"]
            envsp = {k: (v.replace("{scratch}", str(sc)) if isinstance(v, str) else v) for k, v in cmdsp["env_template"].items()}
            summary["routes"]["SP"]["supervision_record"] = str(rd / "SP-supervision.json")
            childsp = run_supervised(cmdsp["argv"], pathlib.Path(cmdsp["cwd"]), envsp, rd / "SP.stdout.log", rd / "SP.stderr.log", rd / "SP-supervision.json", cmdsp["timeout_sec"], cmdsp["term_grace_sec"])
            summary["routes"]["SP"]["child"] = childsp
            if not isinstance(childsp, dict) or childsp.get("timed_out") or childsp.get("returncode") != 0 or childsp.get("group_cleanup_failed") or childsp.get("group_gone_after_reap") is not True or not childsp.get("leader_reaped") or childsp.get("residual_members_at_normal_exit") or childsp.get("exception"):
                raise PrepError(f"SP child failed/timeout/cleanup rc={childsp.get('returncode') if isinstance(childsp, dict) else 'non-dict'} timed_out={childsp.get('timed_out') if isinstance(childsp, dict) else None}")
            outsp = json.loads((rd / "SP.stdout.log").read_text())
            assert_stdout_shape(outsp, "SP")
            if outsp.get("issue_id") != "SP-efficient-llm-2026" or outsp.get("structured_surface") != sp["output"] or outsp.get("surface_sha256") != s256_file(COPY / sp["output"]):
                raise PrepError("SP stdout/output contract mismatch")
            psp = verify_route_post(pre_sp, sp, pins, bases, summary)
            assert_post_shape(psp, "SP")
            assert_inventory_shape(psp["post_obj"], "SP final post_obj")
            summary["routes"]["SP"].update({"status": "PASS", "stdout_json": outsp, "post": {k: psp[k] for k in ("count", "bytes", "inventory_sha256", "output")}, "new_files": psp["new_files"], "new_dirs": psp["new_dirs"]})
            summary.update({"status": "REAL_SURFACE_ONLY_PASS_W34_AND_SP", "finished_utc": utc(), "final_inventory": {"count": psp["count"], "bytes": psp["bytes"], "inventory_sha256": psp["inventory_sha256"]}, "note": "surface-only materialization; no semantic/PDF/approval inference"})
        except BaseException as exc:
            extra = {"supervision_partial": str(rd / "SP-supervision.json")} if (rd / "SP-supervision.json").exists() else {}
            return failure("SP", exc, extra)
        write_json_x(rd / "run-evidence.json", summary)
        print(json.dumps({"status": summary["status"], "run_evidence": str(rd / "run-evidence.json"), "final_inventory": summary["final_inventory"]}, indent=2))
        return 0
    except BaseException as exc:
        return failure("execute", exc)


def verify_route_post(pre, route, pins, bases, summary):
    assert_inventory_shape(pre, f"{route['key']} pre")
    post = walk_tree(COPY)
    assert_inventory_shape(post, f"{route['key']} post")
    pre_files, post_files = pre["files"], post["files"]
    new_files = sorted(set(post_files) - set(pre_files))
    gone = sorted(set(pre_files) - set(post_files))
    changed = sorted(r for r in set(pre_files) & set(post_files) if pre_files[r] != post_files[r])
    new_dirs = sorted(set(post["dirs"]) - set(pre["dirs"]))
    gone_dirs = sorted(set(pre["dirs"]) - set(post["dirs"]))
    if new_files != [route["output"]] or gone or changed or gone_dirs or new_dirs != sorted(route["new_dirs"]):
        raise PrepError(f"post delta mismatch {route['key']} new_files={new_files} new_dirs={new_dirs} gone={gone[:3]} changed={changed[:3]}")
    for rel in pre_files:
        if post["nodes"].get(rel) != pre["nodes"].get(rel):
            raise PrepError(f"pre-existing node changed {rel}")
    if any(v["nlink"] > 1 for v in post_files.values()):
        raise PrepError("nlink>1 after route")
    op = route["output"]
    if (COPY / op).is_symlink() or not (COPY / op).is_file() or (COPY / op).stat().st_nlink != 1:
        raise PrepError("new output alias/type")
    if post_files[op]["mode"] != route["file_mode"]:
        raise PrepError(f"new output mode mismatch {post_files[op]['mode']} != {route['file_mode']}")
    for d in route["new_dirs"]:
        n = post["nodes"].get(d)
        if n is None or n["kind"] != "dir" or n["mode"] != route["dir_mode"]:
            raise PrepError(f"new dir mismatch {d}")
    for rel in [r["state"] for r in ROUTES] + [r["input"] for r in ROUTES]:
        if post_files.get(rel) != bases["bw"]["files"][rel]:
            raise PrepError(f"state/input changed {rel}")
    for rel, row in pins["exp782"]["files"].items():
        a = post_files.get(rel)
        if a is None or a["bytes"] != row["bytes"] or a["sha256"] != row["sha256"] or a["mode"] != row["physical_mode"]:
            raise PrepError(f"source changed {rel}")
    gnow = walk_tree(COPY / ".git", skip_root_git=False)
    if gnow["files"] != bases["bg"]["files"] or gnow["dirs"] != bases["bg"]["dirs"]:
        raise PrepError(".git changed during route")
    return {"count": post["count"], "bytes": post["total_bytes"], "inventory_sha256": post["inventory_sha256"], "new_files": new_files, "new_dirs": new_dirs, "output": {"rel": op, "bytes": post_files[op]["bytes"], "sha256": post_files[op]["sha256"], "mode": post_files[op]["mode"]}, "post_obj": post}


def verify_sp_data(pins, bases, plan, w34_post, scratch, w34_stdout):
    assert_inventory_shape(w34_post, "w34_post")
    assert_stdout_shape(w34_stdout, "W34")
    cur = walk_tree(COPY)
    assert_inventory_shape(cur, "sp_data_cur")
    if cur["files"] != w34_post["files"] or cur["dirs"] != w34_post["dirs"] or cur["nodes"] != w34_post["nodes"] or cur["inventory_sha256"] != w34_post["inventory_sha256"] or cur["count"] != w34_post["count"] or cur["total_bytes"] != w34_post["total_bytes"]:
        raise PrepError("SP DATA baseline != actual checked W34 post")
    ep = inspect_entrypoints(COPY, pins)
    if ep != plan["entrypoints_verified_from_source"]:
        raise PrepError("SP DATA fresh entrypoints differ plan (F2)")
    cmds = verify_commands(plan, COPY, ep)
    sp_out = COPY / ROUTES[1]["output"]
    if os.path.lexists(sp_out):
        raise PrepError("SP canonical output already exists before SP DATA")
    for d in ROUTES[1]["new_dirs"]:
        if os.path.lexists(COPY / d):
            raise PrepError(f"SP output dir exists before SP DATA {d}")
    w34_out = COPY / ROUTES[0]["output"]
    if not w34_out.is_file() or w34_out.is_symlink() or s256_file(w34_out) != w34_stdout["surface_sha256"]:
        raise PrepError("W34 checked output binding missing/mismatch")
    if cur["files"][ROUTES[0]["output"]]["mode"] != ROUTES[0]["file_mode"]:
        raise PrepError("W34 output mode mismatch at SP DATA")
    for rel in [r["state"] for r in ROUTES] + [r["input"] for r in ROUTES]:
        if cur["files"].get(rel) != bases["bw"]["files"][rel]:
            raise PrepError(f"state/input changed before SP DATA {rel}")
    for rel, row in pins["exp782"]["files"].items():
        a = cur["files"].get(rel)
        if a is None or a["bytes"] != row["bytes"] or a["sha256"] != row["sha256"] or a["mode"] != row["physical_mode"]:
            raise PrepError(f"source changed before SP DATA {rel}")
    gnow = walk_tree(COPY / ".git", skip_root_git=False)
    if gnow["files"] != bases["bg"]["files"] or gnow["dirs"] != bases["bg"]["dirs"]:
        raise PrepError(".git changed before SP DATA")
    pyp = pypdf_visibility(scratch)
    return {"schema": "rephase-1-reader-real-prep-v5-sp-data-v1", "status": "SP_DATA_PASS", "utc": utc(), "baseline_equals_checked_w34_post": {"count": w34_post["count"], "total_bytes": w34_post["total_bytes"], "inventory_sha256": w34_post["inventory_sha256"]}, "w34_output_sha256": w34_stdout["surface_sha256"], "fresh_entrypoints_match_plan": True, "sp_planned_command": cmds["SP"], "sp_entrypoint": ep["SP"], "sp_output_absent": True, "sp_dirs_absent": True, "states_inputs_source782_git_unchanged": True, "pypdf_isolated_env": pyp, "marker_created": False, "children_launched": []}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    p = sub.add_parser("data-preflight")
    p.add_argument("--plan", default=None)
    p.add_argument("--out", default=None)
    p = sub.add_parser("smoke")
    p.add_argument("--out", default=None)
    p = sub.add_parser("execute")
    p.add_argument("--plan", default=None)
    p.add_argument("--confirmation", required=True)
    p.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    return {"plan": cmd_plan, "data-preflight": cmd_data_preflight, "smoke": cmd_smoke, "execute": cmd_execute}[args.cmd](args)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except PrepError as exc:
        print(json.dumps({"status": "STOP", "error": str(exc), "utc": utc()}, indent=2), file=sys.stderr)
        raise SystemExit(1)
