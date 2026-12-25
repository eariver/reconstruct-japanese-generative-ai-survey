#!/usr/bin/env python3
"""real-prep-v2: isolated operational copy setup, W34 DATA preflight, and
guarded future one-shot surface-only runner. Stdlib-only; no project imports,
no network, no reconstruct-workspace Git operations. Run `inspect` before
`setup`; never retry/reseal after any failure.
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
PREP = WS / "notes/rephase-1-reader-repair-20261223/real-prep-v2"
SCRIPT = pathlib.Path(__file__).resolve()

SOURCE_REL = ".rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work"
HEAD = "0ba0018d250c464823e4b35280742c005d290dfb"
PARENT = "4daf304f6e5f9682b4cb1724c3be313bc3202336"
TREE = "2be0686eccb2d5371c8b6727096a4f9ad922e4b4"
PARENT_TREE = "8166e6ca9ea638302a6a4b3b657fefa2429ccd73"
APPROVAL = "004269fbf09510942c0c510ed467c3af1b6651d8"
REVIEWED = "2454e54e82d438d1398c863bfd9dd6e7bccd134a"
BASE_RETENTION = "deaa75b0e10189334eb30583b5fcc3878ff3b701"
RECOVERY = "b40de600e9ed1f80cb278213ccf17aa5f3cd9de3"
REFS = {
    "refs/heads/codex/rephase-candidate-recovery": RECOVERY,
    "refs/heads/special/efficient-llm-2026-work": APPROVAL,
    "refs/heads/weekly/2026-W34-v2-work": APPROVAL,
    "refs/remotes/origin/special/efficient-llm-2026-work": APPROVAL,
    "refs/remotes/origin/weekly/2026-W34-v2-work": APPROVAL,
}
EXP782_REL = "notes/rephase-1-reader-repair-20261223/source-epoch/expected782.json"
OLD777_REL = "notes/rephase-1-draft-basis-scaling-repair-20261206/source-epoch-20261213T170522Z/expected777-manifest.json"
POST_INV_REL = "notes/rephase-1-draft-basis-scaling-repair-20261206/stage-advance-preparation-20261220T163700Z/raw-advance-SP/post-inventory.json"
GIT_ONLY_REL = ".rephase-1-editorial-runtime/draft-basis-scaling-real-20261213T172251Z/candidate-work/review-data-retained/git-only-retained-inventory-20261204T013614Z.json"
WEEKLY_R2_REL = "notes/rephase-1-reader-integration-20261222/weekly-input-r2.json"
LONGFORM_R2_REL = "notes/rephase-1-reader-integration-20261222/longform-input-r2.json"
BINDING_REL = "notes/rephase-1-reader-integration-20261222/independent-documentary-binding-machine.json"
RECHECK_REL = "notes/rephase-1-reader-integration-20261222/independent-integration-review-recheck-machine.json"
OLD_FAIL = "notes/rephase-1-reader-repair-20261223/real-prep/setup-evidence.json"
OLD_CODE = "notes/rephase-1-reader-repair-20261223/real-prep/code/operational_setup.py"
OLD_STOP = "notes/rephase-1-reader-repair-20261223/real-prep/STOP-FAILURE.md"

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
OLD_SHA = {
    OLD_FAIL: "969143533edccd110c9a7199db622ecb15dd29520ed743563548ee8b8c56d36c",
    OLD_CODE: "f8952b4a38850742e00798df117f76f6898145b27f804a4ba31fe0296f130bef",
    OLD_STOP: "8a8b3636b03d4ccdf572c4264a17e1415ee09264e424dcf6e796fa028c02015e",
}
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
     "new_dirs": ["sources/2026-W34/publication", "sources/2026-W34/publication/v2"]},
    {"key": "SP", "issue_id": "SP-efficient-llm-2026", "route": "longform",
     "script": "scripts/survey_longform_semantic_publication_v2.py",
     "mod": "scripts.survey_longform_semantic_publication_v2",
     "state": "sources/SP-efficient-llm-2026/production-state.json",
     "profile": "sources/SP-efficient-llm-2026/production-profile.json",
     "input": "sources/SP-efficient-llm-2026/execution/reader-repair/longform-input-r2.json",
     "output": "sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json",
     "new_dirs": ["sources/SP-efficient-llm-2026/publication", "sources/SP-efficient-llm-2026/publication/v2"]},
]
FLAGS = ["--repo-root", "--state", "--input", "--semantic-review", "--materialize-surface-only"]
STDOUT_KEYS = {"issue_id", "structured_surface", "surface_sha256", "status"}
TIMEOUT_SEC = 1200
TERM_GRACE_SEC = 5
CONFIRM_SCHEMA = "rephase-1-reader-real-v2-independent-confirmation-v1"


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
    if len(old777.get("files", {})) != 777:
        raise PrepError("expected777 structure mismatch")
    if len(post) != 12354:
        raise PrepError("post-inventory count mismatch")
    if gitonly.get("count") != 45 or len(gitonly.get("files", [])) != 45 or gitonly.get("distinct_oids") != 23:
        raise PrepError("git-only inventory structure mismatch")
    paths = [r["path"] for r in gitonly["files"]]
    if len(set(paths)) != 45:
        raise PrepError("git-only paths not unique")
    doc = binding.get("checks", {}).get("hashes_and_preservation", {})
    if doc.get("weekly_input_r2_sha256") != PINS[WEEKLY_R2_REL][1] or doc.get("longform_input_r2_sha256") != PINS[LONGFORM_R2_REL][1]:
        raise PrepError("independent documentary binding R2 hash mismatch")
    rc = recheck.get("pins", {})
    if rc.get(WEEKLY_R2_REL, {}).get("sha256") != PINS[WEEKLY_R2_REL][1] or rc.get(LONGFORM_R2_REL, {}).get("sha256") != PINS[LONGFORM_R2_REL][1]:
        raise PrepError("independent recheck R2 hash mismatch")
    return {"exp782": exp782, "old777": old777, "post": post, "gitonly": gitonly, "gitonly_paths": paths}


def walk_tree(root: pathlib.Path, skip_root_git: bool = True) -> dict:
    root = pathlib.Path(root)
    if root.is_symlink() or not root.is_dir():
        raise PrepError(f"inventory root invalid: {root}")
    files, dirs, nodes, bad = {}, [], {}, []
    total = 0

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
                p = pathlib.Path(e.path)
                sz = int(st.st_size)
                files[rel] = {"bytes": sz, "sha256": s256_file(p), "mode": mstr(st.st_mode), "nlink": int(st.st_nlink)}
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
    inp = {r["input"]: r for r in ROUTES}
    non_source_expected = set(post) - set(pins["old777"]["files"])
    source_paths = set(exp)
    input_paths = set(inp) if with_inputs else set()
    if with_inputs:
        for r in ROUTES:
            row = inp[r["input"]]
            if row["route"] != r["route"]:
                raise PrepError("input mapping route mismatch")
    actual_non_source = set(files) - source_paths - input_paths
    if actual_non_source != non_source_expected:
        raise PrepError(f"{label}: non-source path set mismatch missing={sorted(non_source_expected-actual_non_source)[:3]} extra={sorted(actual_non_source-non_source_expected)[:3]}")
    mism = []
    for rel, row in exp.items():
        a = files.get(rel)
        if a is None or a["bytes"] != row["bytes"] or a["sha256"] != row["sha256"] or a["mode"] != row["physical_mode"]:
            mism.append(rel)
    if mism:
        raise PrepError(f"{label}: 782 source verification failed {mism[:5]}")
    for rel in sorted(actual_non_source):
        a = files[rel]
        p = post[rel]
        if a["sha256"] != p["sha256"] or a["mode"] != p["phys"]:
            mism.append(rel)
    if mism:
        raise PrepError(f"{label}: 11,577 retained verification failed {mism[:5]}")
    for rel, (sz, sha, mode) in KEY_PINS.items():
        a = files.get(rel)
        if a is None or a["bytes"] != sz or a["sha256"] != sha or a["mode"] != mode:
            raise PrepError(f"{label}: key working pin mismatch {rel}")
    if with_inputs:
        for item in INPUT_PINS:
            a = files.get(item["dest"])
            if a is None or a["bytes"] != item["bytes"] or a["sha256"] != item["sha256"] or a["mode"] != "0o664":
                raise PrepError(f"{label}: input pin mismatch {item['dest']}")
    for rel in pins["gitonly_paths"]:
        if os.path.lexists(cp / rel):
            raise PrepError(f"{label}: git-only absence present {rel}")
        if rel in files or rel in exp or rel in post:
            raise PrepError(f"{label}: git-only path leaked {rel}")
    for r in ROUTES:
        if (cp / r["output"]).exists() or os.path.lexists(cp / r["output"]):
            raise PrepError(f"{label}: canonical output already exists {r['output']}")
        for d in r["new_dirs"]:
            if (cp / d).exists() or os.path.lexists(cp / d):
                raise PrepError(f"{label}: output dir already exists {d}")
    surface_hits = [rel for rel in files if rel.rsplit("/", 1)[-1] == "reader-surface-input-v2.json"]
    if surface_hits:
        raise PrepError(f"{label}: unexpected surface-named files {surface_hits[:5]}")
    if any("__pycache__" in rel or rel.endswith(".pyc") for rel in files):
        raise PrepError(f"{label}: pycache/pyc present")
    return {
        "source_files_782_ok": True,
        "retained_files_count": len(actual_non_source),
        "retained_files_ok": True,
        "inputs_present_exact": len(input_paths),
        "git_only_absent_45": True,
        "canonical_outputs_absent": True,
        "key_working_pins_ok": True,
    }


def input_pins() -> list:
    out = []
    for r in ROUTES:
        if r["route"] == "weekly":
            out.append({"route": r["route"], "issue_id": r["issue_id"], "source": WEEKLY_R2_REL, "dest": r["input"], "bytes": PINS[WEEKLY_R2_REL][0], "sha256": PINS[WEEKLY_R2_REL][1]})
        else:
            out.append({"route": r["route"], "issue_id": r["issue_id"], "source": LONGFORM_R2_REL, "dest": r["input"], "bytes": PINS[LONGFORM_R2_REL][0], "sha256": PINS[LONGFORM_R2_REL][1]})
    return out


INPUT_PINS = input_pins()


def derive_totals(files: dict, pins: dict, r2_bytes: dict) -> dict:
    exp = pins["exp782"]["files"]
    post = pins["post"]
    non_source = set(post) - set(pins["old777"]["files"])
    source_sum = sum(int(r["bytes"]) for r in exp.values())
    retained_sum = 0
    for rel in non_source:
        a = files.get(rel)
        if a is None or a["sha256"] != post[rel]["sha256"] or a["mode"] != post[rel]["phys"]:
            raise PrepError(f"cannot derive retained bytes; row mismatch {rel}")
        retained_sum += int(a["bytes"])
    input_sum = sum(len(b) for b in r2_bytes.values())
    if input_sum != sum(i["bytes"] for i in INPUT_PINS):
        raise PrepError("input byte sum mismatch vs pins")
    pre = source_sum + retained_sum
    op = pre + input_sum
    return {
        "derivation": "pinned 782 source rows bytes + 11,577 retained rows (sha/mode verified) bytes + two pinned R2 input rows bytes",
        "source_782_row_bytes_sum": source_sum,
        "source_782_rows": len(exp),
        "retained_11577_row_bytes_sum": retained_sum,
        "retained_rows": len(non_source),
        "input_r2_rows_bytes_sum": input_sum,
        "input_rows": len(INPUT_PINS),
        "source_pre_input_expected_count": len(exp) + len(non_source),
        "source_pre_input_expected_bytes": pre,
        "operational_with_inputs_expected_count": len(exp) + len(non_source) + len(INPUT_PINS),
        "operational_with_inputs_expected_bytes": op,
    }


def git_structure(cp: pathlib.Path, src: pathlib.Path) -> dict:
    gd = cp / ".git"
    if gd.is_symlink() or not gd.is_dir():
        raise PrepError("new .git missing/symlink")
    real, wsgit, srcgit = os.path.realpath(gd), os.path.realpath(WS / ".git"), os.path.realpath(src / ".git")
    if real != str(gd.resolve()) or real == wsgit or real.startswith(wsgit + os.sep) or real == srcgit:
        raise PrepError("new .git not independent")
    if (gd / "commondir").exists() or (gd / "objects/info/alternates").exists():
        raise PrepError("new .git commondir/alternates present")
    if s256_file(gd / "config") != CONFIG_SHA or s256_file(gd / "config.worktree") != CONFIG_WT_SHA:
        raise PrepError("new .git config hash mismatch")
    if (gd / "config").read_bytes() != (src / ".git/config").read_bytes() or (gd / "config.worktree").read_bytes() != (src / ".git/config.worktree").read_bytes():
        raise PrepError("new config differs from source")
    if sorted(os.listdir(gd / "hooks")) != sorted(HOOKS):
        raise PrepError("new hooks differ from sample-only set")
    if (gd / "shallow").read_text().strip() != SHALLOW:
        raise PrepError("new shallow mismatch")
    if (gd / "HEAD").read_text() != HEAD + "\n":
        raise PrepError("new HEAD raw mismatch")
    if (gd / "index.lock").exists():
        raise PrepError("new index.lock present")
    return {"git_dir": str(gd), "realpath": real, "distinct_from_workspace_and_source": True, "config_sha256": CONFIG_SHA, "config_worktree_sha256": CONFIG_WT_SHA, "hooks_sample_only": True, "commondir": False, "alternates": False, "shallow": SHALLOW, "head_raw": HEAD + "\n"}


def git_env(scratch: pathlib.Path) -> dict:
    return {
        "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
        "HOME": str(scratch / "iso-home"),
        "TMPDIR": str(scratch / "iso-tmp"),
        "LANG": "C",
        "LC_ALL": "C",
        "GIT_NO_LAZY_FETCH": "1",
        "GIT_OPTIONAL_LOCKS": "0",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
    }


def run_git(gd: pathlib.Path, wt: pathlib.Path, scratch: pathlib.Path, args: list, label: str, expected_rc=(0,), raw_dir: pathlib.Path | None = None) -> dict:
    env = git_env(scratch)
    argv = ["git", f"--git-dir={gd}", f"--work-tree={wt}", "--no-pager", *args]
    cwd = scratch / "git-cwd"
    t0 = utc()
    proc = subprocess.Popen(argv, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = proc.communicate(timeout=120)
    t1 = utc()
    rec = {"label": label, "argv": argv, "cwd": str(cwd), "env": env, "pid": proc.pid, "returncode": proc.returncode, "started_utc": t0, "ended_utc": t1, "stdout_bytes": len(out), "stdout_sha256": s256_bytes(out), "stderr_bytes": len(err), "stderr_sha256": s256_bytes(err)}
    if raw_dir is not None:
        raw_dir.mkdir(parents=True, exist_ok=True)
        (raw_dir / f"{label}.stdout.bin").write_bytes(out)
        (raw_dir / f"{label}.stderr.bin").write_bytes(err)
        (raw_dir / f"{label}.meta.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    if proc.returncode not in expected_rc:
        raise PrepError(f"git failed {label} rc={proc.returncode} {err[:200]!r}")
    return {"record": rec, "stdout": out, "stderr": err}


def verify_git_readonly(cp: pathlib.Path, src: pathlib.Path, files: dict, pins: dict, scratch: pathlib.Path, raw_dir: pathlib.Path | None) -> dict:
    gd = cp / ".git"
    st = git_structure(cp, src)
    recs = []
    def g(label, args, expected_rc=(0,)):
        r = run_git(gd, cp, scratch, args, label, expected_rc, raw_dir)
        recs.append(r["record"])
        return r
    head = g("rev-parse-HEAD", ["rev-parse", "HEAD"])["stdout"].decode().strip()
    tree = g("rev-parse-HEAD-tree", ["rev-parse", "HEAD^{tree}"])["stdout"].decode().strip()
    par = g("rev-list-parents-HEAD", ["rev-list", "--parents", "-n", "1", "HEAD"])["stdout"].decode().split()
    ptree = g("rev-parse-parent-tree", ["rev-parse", f"{PARENT}^{{tree}}"])["stdout"].decode().strip()
    if head != HEAD or tree != TREE or par != [HEAD, PARENT] or ptree != PARENT_TREE:
        raise PrepError(f"HEAD/parent/tree mismatch {head} {tree} {par} {ptree}")
    show = g("show-HEAD", ["show", "-s", "--format=%H%n%T%n%P%n%s", "HEAD"])["stdout"].decode().splitlines()
    if show[:3] != [HEAD, TREE, PARENT]:
        raise PrepError("show HEAD mismatch")
    anchors = {}
    for label, c in [("approval", APPROVAL), ("reviewed", REVIEWED), ("base", BASE_RETENTION), ("recovery", RECOVERY)]:
        x = g(f"show-{label}", ["show", "-s", "--format=%H%n%T%n%P%n%s", c])["stdout"].decode().splitlines()
        if x[0] != c:
            raise PrepError(f"anchor mismatch {label}")
        anchors[label] = {"commit": c, "tree": x[1], "parents": x[2].split(), "subject": x[3] if len(x) > 3 else ""}
    if len({APPROVAL, REVIEWED, BASE_RETENTION}) != 3:
        raise PrepError("anchor distinctness failed")
    for label, a, b in [("base->reviewed", BASE_RETENTION, REVIEWED), ("reviewed->approval", REVIEWED, APPROVAL), ("approval->parent", APPROVAL, PARENT), ("parent->head", PARENT, HEAD), ("recovery->head", RECOVERY, HEAD)]:
        g(f"is-ancestor-{label}", ["merge-base", "--is-ancestor", a, b])
    log = g("log-10", ["log", "--format=%H", "-n", "10", "HEAD"])["stdout"].decode().splitlines()
    if log[:5] != [HEAD, PARENT, APPROVAL, REVIEWED, BASE_RETENTION]:
        raise PrepError(f"log top mismatch {log[:5]}")
    refsout = g("for-each-ref", ["for-each-ref", "--format=%(refname)%09%(objecttype)%09%(objectname)", "refs/heads", "refs/remotes"])["stdout"].decode().splitlines()
    refs = {}
    for line in refsout:
        if line:
            a = line.split("\t")
            if len(a) != 3 or a[1] != "commit":
                raise PrepError("malformed ref line")
            refs[a[0]] = a[2]
    if refs != REFS:
        raise PrepError(f"refs mismatch {refs}")
    sr = g("symbolic-ref-HEAD", ["symbolic-ref", "-q", "HEAD"], expected_rc=(1,))
    if sr["record"]["returncode"] != 1 or sr["stdout"] != b"" or (gd / "HEAD").read_text() != HEAD + "\n":
        raise PrepError("HEAD not detached")
    lsraw = g("ls-tree", ["ls-tree", "-r", "-z", "HEAD"])["stdout"]
    entries = {}
    for row in lsraw.split(b"\0"):
        if not row:
            continue
        left, p = row.split(b"\t", 1)
        mode, typ, oid = left.split(b" ", 2)
        entries[p.decode()] = {"mode": mode.decode(), "type": typ.decode(), "oid": oid.decode()}
    matched = 0
    exp = pins["exp782"]["files"]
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
        raise PrepError(f"tree-only paths mismatch count={len(tree_only)}")
    disk_only = sorted(set(files) - set(entries))
    return {"git_structure": st, "head": head, "tree": tree, "parent": PARENT, "parent_tree": ptree, "anchors": anchors, "refs": refs, "log10_top": log, "committed_source_matched": matched, "tree_entry_count": len(entries), "tree_only_45_equal": True, "disk_only_count": len(disk_only), "disk_only_paths": disk_only, "ls_tree_sha256": s256_bytes(lsraw), "git_commands": recs}


def copy_tree(src: pathlib.Path, dst: pathlib.Path) -> None:
    st = src.lstat()
    if src.is_symlink() or not stat.S_ISDIR(st.st_mode):
        raise PrepError(f"bad copy source dir {src}")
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
            raise PrepError(f"refusing nonregular copy {s}")
    os.chmod(dst, stat.S_IMODE(st.st_mode))
    os.utime(dst, ns=(st.st_atime_ns, st.st_mtime_ns))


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
        tree = ast.parse(text)
        flags, store_true = [], False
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
            raise PrepError(f"entrypoint flags mismatch {rel}: {sorted(set(flags))}")
        markers = {}
        lines = text.splitlines()
        for needle in ["reader-surface-input-v2.json", "structured_surface", "surface_sha256", "SURFACE_MATERIALIZED", "publication"]:
            hits = [i + 1 for i, line in enumerate(lines) if needle in line]
            if not hits:
                raise PrepError(f"entrypoint source marker missing {rel}: {needle}")
            markers[needle] = hits
        out[r["key"]] = {
            "script": rel, "bytes": len(data), "sha256": s256_bytes(data), "sha256_pin": row["sha256"],
            "flags": sorted(set(flags)), "materialize_surface_store_true": store_true,
            "required_command_flags_present": (sorted(set(flags)) == sorted(FLAGS)),
            "source_markers_line_numbers": markers,
            "module": r["mod"],
            "stdout_schema": sorted(STDOUT_KEYS),
            "canonical_output": r["output"],
            "invocation_form": ["python3", "-m", r["mod"], "--repo-root", "<abs-copy>", "--state", "<abs-state>", "--input", "<abs-input>", "--materialize-surface-only"],
        }
    return out


def state_profile_data(cp: pathlib.Path, pins: dict, require_inputs: bool = True) -> dict:
    out = {}
    for r in ROUTES:
        stp, prp = cp / r["state"], cp / r["profile"]
        st, pr = json.loads(stp.read_text()), json.loads(prp.read_text())
        out[r["key"]] = {
            "issue_id": r["issue_id"],
            "state_rel": r["state"], "state_sha256": s256_file(stp), "state_mode": mstr(stp.lstat().st_mode),
            "state_lifecycle_data": st.get("lifecycle_state"), "state_issue_id_data": st.get("issue_id"),
            "profile_rel": r["profile"], "profile_sha256": s256_file(prp),
            "profile_source_root_data": pr.get("paths", {}).get("source_root"),
            "profile_survey_root_data": pr.get("paths", {}).get("survey_root"),
            "input_rel": r["input"],
            "input_dest_exists": (cp / r["input"]).exists() or os.path.lexists(cp / r["input"]),
            "output_rel": r["output"],
        }
        if st.get("lifecycle_state") != "DRAFT_COMPLETE" or st.get("issue_id") != r["issue_id"]:
            raise PrepError(f"state data observation failed {r['key']}")
        if pr.get("paths", {}).get("source_root") != f"sources/{r['issue_id']}":
            raise PrepError(f"profile source_root data mismatch {r['key']}")
        if pr.get("paths", {}).get("survey_root") != ("surveys/weekly/2026-W34" if r["key"] == "W34" else "surveys/special/efficient-llm-2026"):
            raise PrepError(f"profile survey_root data mismatch {r['key']}")
        if require_inputs:
            if not (cp / r["input"]).is_file() or (cp / r["input"]).is_symlink():
                raise PrepError(f"input missing {r['key']}")
            out[r["key"]]["input_sha256"] = s256_file(cp / r["input"])
            out[r["key"]]["input_issue_id_data"] = json.loads((cp / r["input"]).read_text()).get("issue_id")
            if out[r["key"]]["input_issue_id_data"] != r["issue_id"]:
                raise PrepError(f"input issue_id data mismatch {r['key']}")
        else:
            src_rel = WEEKLY_R2_REL if r["route"] == "weekly" else LONGFORM_R2_REL
            out[r["key"]]["input_source_pin_sha256"] = PINS[src_rel][1]
            out[r["key"]]["input_source_issue_id_data"] = json.loads(read_pin(src_rel).decode()).get("issue_id")
            if out[r["key"]]["input_source_issue_id_data"] != r["issue_id"]:
                raise PrepError(f"input source issue_id data mismatch {r['key']}")
            if out[r["key"]]["input_dest_exists"]:
                raise PrepError(f"input dest unexpectedly exists in source {r['key']}")
    return out


def old_failure_preserved() -> dict:
    out = {}
    for rel, expected in OLD_SHA.items():
        p = WS / rel
        if not p.is_file() or p.is_symlink() or s256_file(p) != expected:
            raise PrepError(f"old failure evidence changed or missing: {rel}")
        out[rel] = {"bytes": p.stat().st_size, "sha256": expected, "preserved": True}
    return out


def cmd_inspect(args) -> int:
    out_path = pathlib.Path(args.out) if args.out else PREP / "pre-run-inspection.json"
    if out_path.exists():
        raise PrepError(f"refusing existing inspection output {out_path}")
    pins = load_pins()
    old = old_failure_preserved()
    src = WS / SOURCE_REL
    src_w = walk_tree(src, skip_root_git=True)
    src_g = walk_tree(src / ".git", skip_root_git=False)
    checks = check_baseline_work(src, src_w["files"], pins, with_inputs=False, label="inspect-source")
    r2 = {"weekly": read_pin(WEEKLY_R2_REL), "longform": read_pin(LONGFORM_R2_REL)}
    derived = derive_totals(src_w["files"], pins, r2)
    if src_w["count"] != derived["source_pre_input_expected_count"] or src_w["total_bytes"] != derived["source_pre_input_expected_bytes"]:
        raise PrepError(f"source row-derived totals mismatch: count={src_w['count']} bytes={src_w['total_bytes']} derived={derived}")
    if (src / ".git/HEAD").read_text() != HEAD + "\n":
        raise PrepError("source HEAD raw mismatch")
    ep = inspect_entrypoints(src, pins)
    sp = state_profile_data(src, pins, require_inputs=False)
    if src_g["count"] < 1:
        raise PrepError("source .git inventory empty")
    out = {
        "schema": "rephase-1-reader-real-prep-v2-inspection-v1",
        "status": "INSPECTION_PASS",
        "utc": utc(),
        "script_sha256": s256_file(SCRIPT),
        "workspace": str(WS),
        "source_copy": str(src),
        "old_failure_preserved": old,
        "pins": {k: {"bytes": v[0], "sha256": v[1]} for k, v in PINS.items()},
        "source_before": {
            "worktree_count": src_w["count"], "worktree_bytes": src_w["total_bytes"],
            "worktree_inventory_sha256": src_w["inventory_sha256"],
            "worktree_dirs": src_w["dir_count"],
            "git_count": src_g["count"], "git_bytes": src_g["total_bytes"],
            "git_inventory_sha256": src_g["inventory_sha256"],
            "head_raw": HEAD + "\n",
        },
        "baseline_checks": checks,
        "derived_totals": derived,
        "entrypoints": ep,
        "state_profile_data_observation_only": sp,
        "stale_assumptions_fixed": [
            {"old_literal": 349249197, "meaning": "pre-input source worktree bytes (4daf baseline)", "fixed_by": "derived.source_pre_input_expected_bytes from pinned expected782 rows + verified retained rows"},
            {"old_literal": 349576084, "meaning": "with-inputs operational worktree bytes (old baseline + 2 inputs)", "fixed_by": "derived.operational_with_inputs_expected_bytes from pinned source rows + verified retained rows + pinned input bytes"},
        ],
        "stale_assumption_notes": [
            "Old totals were observed-baseline literals; new setup/plan/preflight derive counts/bytes from pinned expected782 rows, pinned post-inventory retained row hashes/modes and verified row bytes, plus pinned R2 input bytes.",
            "Counts are derived: 782 source + 11,577 retained = 12,359 pre-input; + 2 inputs = 12,361 operational baseline.",
            "Git repository file/object counts are dynamic inventories, not hardcoded.",
            "Entrypoint flags and output markers are inspected from source via stdlib AST/text; no project imports.",
        ],
        "boundary": "Read-only inspection; no copy, no writer, no reconstruct Git, no network, no project imports, no subagents.",
    }
    write_json_x(out_path, out)
    print(json.dumps({"status": "INSPECTION_PASS", "out": str(out_path), "derived": derived, "entrypoints": {k: {"flags": v["flags"], "materialize": v["materialize_surface_store_true"]} for k, v in ep.items()}}, indent=2))
    return 0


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
    scratch = pathlib.Path("/tmp/opencode") / f"reader-real-v2-setup-{st}"
    ev_path = PREP / "setup-evidence.json"
    id_path = PREP / "copy-identity.json"
    inv_dir = PREP / "inventories"
    raw_git = PREP / "raw-git-setup"
    if not PREP.is_dir():
        raise PrepError("real-prep-v2 missing")
    for p in (ev_path, id_path, inv_dir, raw_git, base, scratch):
        if p.exists() or os.path.lexists(p):
            raise PrepError(f"refusing existing path {p}")
    if not src.is_dir() or src.is_symlink():
        raise PrepError("source missing")
    pins = load_pins()
    old = old_failure_preserved()
    os.makedirs(scratch)
    for d in ("git-cwd", "iso-home", "iso-tmp"):
        os.mkdir(scratch / d)
    os.mkdir(inv_dir)
    evidence = {"schema": "rephase-1-reader-real-prep-v2-setup-v1", "status": "RUNNING", "result": None, "started_utc": utc(), "stamp": st, "source": str(src), "base": str(base), "candidate_work": str(cp), "scratch": str(scratch), "inspection_sha256": s256_file(insp_path), "pins": {k: {"bytes": v[0], "sha256": v[1]} for k, v in PINS.items()}, "checks": {}}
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
        if src_w0["count"] != derived["source_pre_input_expected_count"] or src_w0["total_bytes"] != derived["source_pre_input_expected_bytes"]:
            raise PrepError(f"source derived totals mismatch actual={src_w0['count']}/{src_w0['total_bytes']} derived={derived}")
        if (src / ".git/HEAD").read_text() != HEAD + "\n":
            raise PrepError("source HEAD mismatch")
        # copy
        os.mkdir(base)
        copy_tree(src, cp)
        cp_t = utc()
        new_w = walk_tree(cp)
        new_g = walk_tree(cp / ".git", skip_root_git=False)
        if new_w["files"] != src_w0["files"] or new_w["dirs"] != src_w0["dirs"]:
            raise PrepError("copied worktree differs from source")
        if new_g["files"] != src_g0["files"] or new_g["dirs"] != src_g0["dirs"]:
            raise PrepError("copied .git differs from source")
        src_inodes = {(v["dev"], v["ino"]) for v in src_w0["nodes"].values()} | {(v["dev"], v["ino"]) for v in src_g0["nodes"].values()}
        new_inodes = {(v["dev"], v["ino"]) for v in new_w["nodes"].values()} | {(v["dev"], v["ino"]) for v in new_g["nodes"].values()}
        if src_inodes & new_inodes:
            raise PrepError("inode overlap source/new")
        if sum(1 for v in new_w["files"].values() if v["nlink"] > 1) or sum(1 for v in new_g["files"].values() if v["nlink"] > 1):
            raise PrepError("new file nlink > 1")
        gs = git_structure(cp, src)
        gitv = verify_git_readonly(cp, src, new_w["files"], pins, scratch, raw_git)
        new_w2 = walk_tree(cp)
        new_g2 = walk_tree(cp / ".git", skip_root_git=False)
        src_w2 = walk_tree(src)
        src_g2 = walk_tree(src / ".git", skip_root_git=False)
        if new_w2["files"] != new_w["files"] or new_g2["files"] != new_g["files"] or new_g2["nodes"] != new_g["nodes"]:
            raise PrepError("copy changed during read-only Git")
        if src_w2["files"] != src_w0["files"] or src_g2["files"] != src_g0["files"] or src_w2["nodes"] != src_w0["nodes"] or src_g2["nodes"] != src_g0["nodes"]:
            raise PrepError("source changed during copy/Git")
        # place inputs
        placed = []
        for item in INPUT_PINS:
            data = r2[item["route"]]
            if s256_bytes(data) != item["sha256"] or len(data) != item["bytes"]:
                raise PrepError("R2 pin mismatch")
            dest = cp / item["dest"]
            os.mkdir(dest.parent, 0o775)
            os.chmod(dest.parent, 0o775)
            write_bytes_x(dest, data, 0o664)
            if s256_file(dest) != item["sha256"] or len(dest.read_bytes()) != item["bytes"]:
                raise PrepError("input copy verify failed")
            placed.append({"issue_id": item["issue_id"], "route": item["route"], "dest_rel": item["dest"], "source_rel": item["source"], "bytes": item["bytes"], "sha256": item["sha256"], "mode": "0o664", "dir_mode": "0o775"})
        final_w = walk_tree(cp)
        final_g = walk_tree(cp / ".git", skip_root_git=False)
        check_baseline_work(cp, final_w["files"], pins, with_inputs=True, label="setup-final")
        if final_w["count"] != derived["operational_with_inputs_expected_count"] or final_w["total_bytes"] != derived["operational_with_inputs_expected_bytes"]:
            raise PrepError(f"final derived totals mismatch actual={final_w['count']}/{final_w['total_bytes']} derived={derived}")
        expected_paths = set(src_w0["files"]) | {i["dest"] for i in INPUT_PINS}
        if set(final_w["files"]) != expected_paths:
            raise PrepError("final path set differs from source+inputs")
        if final_g["files"] != new_g["files"] or final_g["nodes"] != new_g["nodes"]:
            raise PrepError(".git changed after input placement")
        final_inodes = {(v["dev"], v["ino"]) for v in final_w["nodes"].values()} | {(v["dev"], v["ino"]) for v in final_g["nodes"].values()}
        if src_inodes & final_inodes:
            raise PrepError("inode overlap after inputs")
        src_w3 = walk_tree(src)
        src_g3 = walk_tree(src / ".git", skip_root_git=False)
        if src_w3["files"] != src_w0["files"] or src_g3["files"] != src_g0["files"] or src_w3["nodes"] != src_w0["nodes"] or src_g3["nodes"] != src_g0["nodes"]:
            raise PrepError("source changed after inputs")
        if src_w3["total_bytes"] != derived["source_pre_input_expected_bytes"] or final_w["total_bytes"] != derived["operational_with_inputs_expected_bytes"]:
            raise PrepError("derived total recheck failed")
        baseline_w = {"schema": "rephase-1-reader-real-prep-v2-baseline-worktree-v1", "created_utc": utc(), "copy_root": str(cp), "count": final_w["count"], "total_bytes": final_w["total_bytes"], "inventory_sha256": final_w["inventory_sha256"], "dirs": final_w["dirs"], "files": final_w["files"]}
        baseline_g = {"schema": "rephase-1-reader-real-prep-v2-baseline-git-v1", "created_utc": utc(), "git_dir": str(cp / ".git"), "count": final_g["count"], "total_bytes": final_g["total_bytes"], "inventory_sha256": final_g["inventory_sha256"], "dirs": final_g["dirs"], "files": final_g["files"]}
        bw_path, bg_path = inv_dir / "operational-baseline-worktree-inventory.json", inv_dir / "operational-baseline-git-inventory.json"
        write_json_x(bw_path, baseline_w)
        write_json_x(bg_path, baseline_g)
        # verify preservation of source .gitconfig exact pin? read-only file
        hg = pathlib.Path("/home/eariver/.gitconfig")
        home_before = {"bytes": hg.stat().st_size, "sha256": s256_file(hg), "mtime_ns": hg.stat().st_mtime_ns} if hg.exists() else None
        spdata = state_profile_data(cp, pins, require_inputs=True)
        hg_after = {"bytes": hg.stat().st_size, "sha256": s256_file(hg), "mtime_ns": hg.stat().st_mtime_ns} if hg.exists() else None
        if hg_after != home_before:
            raise PrepError("real HOME .gitconfig changed")
        evidence["checks"] = {
            "old_failure_preserved": old, "source_before": {"count": src_w0["count"], "bytes": src_w0["total_bytes"], "inventory_sha256": src_w0["inventory_sha256"], "git_count": src_g0["count"], "git_bytes": src_g0["total_bytes"], "git_inventory_sha256": src_g0["inventory_sha256"]},
            "source_checks": ck, "derived_totals": derived, "copy": {"started_utc": cp_t, "worktree_count": new_w["count"], "worktree_bytes": new_w["total_bytes"], "worktree_equal_source": True, "git_count": new_g["count"], "git_bytes": new_g["total_bytes"], "git_equal_source": True},
            "inode_separation_initial": {"source_nodes": len(src_inodes), "new_nodes": len(new_inodes), "overlap": 0, "new_files_nlink_gt1": 0},
            "git_structure": gs, "git_verification": gitv, "post_git_preservation": {"new_unchanged": True, "source_unchanged": True},
            "inputs": placed, "final": {"count": final_w["count"], "bytes": final_w["total_bytes"], "inventory_sha256": final_w["inventory_sha256"], "git_count": final_g["count"], "git_bytes": final_g["total_bytes"], "git_inventory_sha256": final_g["inventory_sha256"], "git_only_absent": True, "outputs_absent": True, "all_new_files_nlink_one": True, "inode_separation_final_overlap": 0},
            "baseline_inventories": {"worktree": {"rel": str(bw_path.relative_to(WS)), "bytes": bw_path.stat().st_size, "sha256": s256_file(bw_path), "entries": final_w["count"], "inventory_sha256": final_w["inventory_sha256"]}, "git": {"rel": str(bg_path.relative_to(WS)), "bytes": bg_path.stat().st_size, "sha256": s256_file(bg_path), "entries": final_g["count"], "inventory_sha256": final_g["inventory_sha256"]}},
            "state_profile_data": spdata, "home_gitconfig_before": home_before, "home_gitconfig_after": hg_after, "home_gitconfig_unchanged": True,
        }
        evidence.update({"status": "SETUP_COMPLETE", "result": "PASS", "finished_utc": utc(), "tooling": {"script": str(SCRIPT), "script_sha256": s256_file(SCRIPT), "python": platform.python_version(), "project_imports": [], "network": False, "subagents": False, "reconstruct_git": False, "git_commands": "read-only new copy only after independent .git check; scrubbed env; no lazy fetch"}})
        write_json_x(ev_path, evidence)
        ident = {"schema": "rephase-1-reader-real-prep-v2-copy-identity-v1", "stamp": st, "created_utc": evidence["finished_utc"], "source": str(src), "base": str(base), "candidate_work": str(cp), "git_dir": str(cp / ".git"), "head": HEAD, "parent": PARENT, "tree": TREE, "refs": REFS, "anchors": {"approval": APPROVAL, "reviewed": REVIEWED, "base_retention": BASE_RETENTION, "recovery": RECOVERY}, "inspection_sha256": evidence["inspection_sha256"], "setup_evidence_sha256": s256_file(ev_path), "script_sha256": s256_file(SCRIPT), "baseline_worktree": evidence["checks"]["baseline_inventories"]["worktree"], "baseline_git": evidence["checks"]["baseline_inventories"]["git"], "derived_totals": derived, "routes": ROUTES, "inputs": INPUT_PINS}
        write_json_x(id_path, ident)
        print(json.dumps({"status": "SETUP_COMPLETE", "result": "PASS", "candidate_work": str(cp), "stamp": st, "worktree_files": final_w["count"], "worktree_bytes": final_w["total_bytes"], "git_files": final_g["count"], "derived_totals": derived, "setup_evidence": str(ev_path), "copy_identity": str(id_path), "script_sha256": s256_file(SCRIPT)}, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        fail = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc(), "utc": utc()}
        evidence["status"], evidence["result"], evidence["failure"], evidence["finished_utc"] = "SETUP_FAILED", "FAIL", fail, utc()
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
        argv = ["python3", "-m", r["mod"], "--repo-root", str(cp), "--state", str(cp / r["state"]), "--input", str(cp / r["input"]), "--materialize-surface-only"]
        cmds[r["key"]] = {
            "route": r["route"], "issue_id": r["issue_id"], "argv": argv, "cwd": str(cp),
            "env_template": {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "HOME": "{run_scratch}/iso-home", "TMPDIR": "{run_scratch}/iso-tmp", "LANG": "C", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1", "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"},
            "timeout_sec": TIMEOUT_SEC, "term_grace_sec": TERM_GRACE_SEC, "supervision": "Popen(start_new_session=True); monotonic 1200s; owned pgid; TERM then 5s grace then KILL; wait/reap; stop on failure preserve partial",
            "marker": f"run_dir/raw-marker-{r['key']}.json",
            "canonical_output": str(cp / r["output"]), "canonical_output_rel": r["output"],
            "allowed_new_dirs": [str(cp / d) for d in r["new_dirs"]], "allowed_new_dirs_rel": r["new_dirs"],
            "expected_stdout_json_keys": sorted(STDOUT_KEYS),
        }
    return cmds


def cmd_plan(args) -> int:
    plan_path = PREP / "plan.json"
    if plan_path.exists():
        raise PrepError("plan exists")
    setup_p = PREP / "setup-evidence.json"
    ident_p = PREP / "copy-identity.json"
    insp_p = PREP / "pre-run-inspection.json"
    for p in (setup_p, ident_p, insp_p):
        if not p.is_file():
            raise PrepError(f"missing {p}")
    setup = json.loads(setup_p.read_text())
    ident = json.loads(ident_p.read_text())
    insp = json.loads(insp_p.read_text())
    if setup.get("status") != "SETUP_COMPLETE" or insp.get("status") != "INSPECTION_PASS":
        raise PrepError("setup/inspection not PASS")
    cp = pathlib.Path(ident["candidate_work"])
    if cp != WS / ".rephase-1-editorial-runtime" / f"reader-real-{ident['stamp']}" / "candidate-work":
        raise PrepError("copy identity path mismatch")
    for key in ("baseline_worktree", "baseline_git"):
        x = ident[key]
        p = WS / x["rel"]
        if not p.is_file() or p.stat().st_size != x["bytes"] or s256_file(p) != x["sha256"]:
            raise PrepError(f"baseline inventory hash mismatch {key}")
    plan = {
        "schema": "rephase-1-reader-real-prep-v2-plan-v1",
        "created_utc": utc(),
        "status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION",
        "script_path": str(SCRIPT), "script_sha256": s256_file(SCRIPT),
        "inspection_sha256": s256_file(insp_p), "setup_evidence_sha256": s256_file(setup_p),
        "copy_identity": ident,
        "derived_totals": setup["checks"]["derived_totals"],
        "baseline_worktree_inventory": ident["baseline_worktree"],
        "baseline_git_inventory": ident["baseline_git"],
        "routes": ROUTES,
        "commands": build_commands(cp),
        "execution_order": ["W34", "SP"],
        "sp_rule": "SP marker/preflight/launch only after W34 child exit0 and full W34 post verification; SP baseline is the exact W34 post inventory including W34 canonical surface (SHA recorded).",
        "supervision": {"timeout_sec": TIMEOUT_SEC, "term_grace_sec": TERM_GRACE_SEC, "new_session": True, "kill_only_owned_pgid": True, "term": "SIGTERM", "kill": "SIGKILL", "wait_reap": True, "stop_on_any_failure": True, "retry_allowed": False, "cleanup_allowed": False},
        "markers": {"per_child_exclusive_before_preflight": True, "W34": "raw-marker-W34.json", "SP": "raw-marker-SP.json", "created_in_run_dir_not_copy": True},
        "inventory_rules": {"pre_post": "full worktree relative path, bytes, sha256, mode, nlink; no symlinks/hardlink aliases", "W34_allowed_delta": {"new_files": [ROUTES[0]["output"]], "new_dirs": ROUTES[0]["new_dirs"]}, "SP_allowed_delta": {"new_files": [ROUTES[1]["output"]], "new_dirs": ROUTES[1]["new_dirs"]}, "preexisting_must_remain_byte_mode_nlink_inode_unchanged": True, "states_and_inputs_and_source782_unchanged": True, "git_head_refs_objects_inventory_unchanged": True},
        "output_contract": {"exactly_one_new_file_per_route": True, "stdout_json_fields": sorted(STDOUT_KEYS), "status": "SURFACE_MATERIALIZED", "semantic_or_pdf_claim": False},
        "data_preflight": {"W34": "NOT_RUN_AT_PLAN_TIME", "SP": "DEFERRED_PENDING_W34_POST"},
        "entrypoints_verified_from_source": insp["entrypoints"],
        "independent_confirmation": {"required_before_execute": True, "schema_version": CONFIRM_SCHEMA, "required_fields": {"verdict": "PASS", "independent_of_author_and_implementer": True, "plan_sha256": "<sha256 of this plan.json>", "script_sha256": "<script_sha256>", "baseline_worktree_inventory_sha256": ident["baseline_worktree"]["sha256"], "baseline_git_inventory_sha256": ident["baseline_git"]["sha256"], "approved_routes": ["W34", "SP"]}, "status": "PENDING"},
        "boundary": "No writer executed; no semantic validation/PDF/commit; read-only source inspection only; offline stdlib prep.",
    }
    write_json_x(plan_path, plan)
    print(json.dumps({"status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION", "plan": str(plan_path), "plan_sha256": s256_file(plan_path), "script_sha256": plan["script_sha256"], "derived_totals": plan["derived_totals"]}, indent=2))
    return 0


def verify_operational_baseline(cp: pathlib.Path, pins: dict, baseline_w: dict, baseline_g: dict, scratch: pathlib.Path, raw_git: pathlib.Path | None = None) -> tuple:
    cur_w = walk_tree(cp)
    cur_g = walk_tree(cp / ".git", skip_root_git=False)
    if cur_w["files"] != baseline_w["files"] or cur_w["dirs"] != baseline_w["dirs"] or cur_w["inventory_sha256"] != baseline_w["inventory_sha256"]:
        raise PrepError("worktree differs from saved operational baseline")
    if cur_g["files"] != baseline_g["files"] or cur_g["dirs"] != baseline_g["dirs"] or cur_g["inventory_sha256"] != baseline_g["inventory_sha256"]:
        raise PrepError(".git differs from saved operational baseline")
    if cur_w["count"] != baseline_w["count"] or cur_w["total_bytes"] != baseline_w["total_bytes"]:
        raise PrepError("baseline count/bytes mismatch")
    ck = check_baseline_work(cp, cur_w["files"], pins, with_inputs=True, label="operational-baseline")
    r2 = {"weekly": read_pin(WEEKLY_R2_REL), "longform": read_pin(LONGFORM_R2_REL)}
    derived = derive_totals(cur_w["files"], pins, r2)
    if cur_w["total_bytes"] != derived["operational_with_inputs_expected_bytes"] or cur_w["count"] != derived["operational_with_inputs_expected_count"]:
        raise PrepError("baseline derived totals mismatch")
    gs = git_structure(cp, WS / SOURCE_REL)
    gitv = verify_git_readonly(cp, WS / SOURCE_REL, cur_w["files"], pins, scratch, raw_git)
    after_w = walk_tree(cp)
    after_g = walk_tree(cp / ".git", skip_root_git=False)
    if after_w["files"] != cur_w["files"] or after_w["nodes"] != cur_w["nodes"] or after_g["files"] != cur_g["files"] or after_g["nodes"] != cur_g["nodes"]:
        raise PrepError("copy changed during preflight read-only checks")
    ep = inspect_entrypoints(cp, pins)
    return {"worktree_count": cur_w["count"], "worktree_bytes": cur_w["total_bytes"], "worktree_inventory_sha256": cur_w["inventory_sha256"], "git_count": cur_g["count"], "git_bytes": cur_g["total_bytes"], "git_inventory_sha256": cur_g["inventory_sha256"], "baseline_checks": ck, "derived_totals": derived, "git_structure": gs, "git_verification": gitv, "entrypoints": ep, "unchanged_after_preflight": True}, cur_w


def verify_plan_commands(plan: dict, cp: pathlib.Path, pins: dict) -> dict:
    out = {}
    exp_cmds = build_commands(cp)
    for r in ROUTES:
        key = r["key"]
        got = plan["commands"][key]
        exp = exp_cmds[key]
        if got["argv"] != exp["argv"] or got["cwd"] != exp["cwd"] or got["canonical_output"] != exp["canonical_output"] or got["allowed_new_dirs"] != exp["allowed_new_dirs"]:
            raise PrepError(f"planned command mismatch {key}")
        flags = [x for x in got["argv"] if x.startswith("--")]
        if sorted(flags) != sorted(["--repo-root", "--state", "--input", "--materialize-surface-only"]):
            raise PrepError(f"planned flags mismatch {key}: {flags}")
        if got["timeout_sec"] != TIMEOUT_SEC or got["term_grace_sec"] != TERM_GRACE_SEC:
            raise PrepError(f"planned timeout mismatch {key}")
        ep = out[key] = {"argv": got["argv"], "cwd": got["cwd"], "flags_used": flags, "env_template": got["env_template"], "timeout": got["timeout_sec"], "grace": got["term_grace_sec"], "marker": got["marker"], "output": got["canonical_output"]}
        for p in (got["argv"][got["argv"].index("--state") + 1], got["argv"][got["argv"].index("--input") + 1]):
            if not pathlib.Path(p).is_file() or pathlib.Path(p).is_symlink():
                raise PrepError(f"planned input/state missing {p}")
        if ep["env_template"].get("PYTHONDONTWRITEBYTECODE") != "1" or ep["env_template"].get("GIT_NO_LAZY_FETCH") != "1" or ep["env_template"].get("GIT_OPTIONAL_LOCKS") != "0":
            raise PrepError(f"planned env scrub mismatch {key}")
    if plan["execution_order"] != ["W34", "SP"]:
        raise PrepError("execution order mismatch")
    if plan["independent_confirmation"]["required_before_execute"] is not True or plan["independent_confirmation"]["schema_version"] != CONFIRM_SCHEMA:
        raise PrepError("independent confirmation plan requirement mismatch")
    return out


def cmd_data_preflight(args) -> int:
    plan_path = pathlib.Path(args.plan) if args.plan else PREP / "plan.json"
    out_path = pathlib.Path(args.out) if args.out else PREP / "data-preflight-W34.json"
    if out_path.exists():
        raise PrepError(f"refusing existing data preflight output {out_path}")
    if not plan_path.is_file():
        raise PrepError("plan missing")
    plan = json.loads(plan_path.read_text())
    if plan.get("schema") != "rephase-1-reader-real-prep-v2-plan-v1":
        raise PrepError("plan schema mismatch")
    if s256_file(SCRIPT) != plan["script_sha256"]:
        raise PrepError("script hash differs from plan")
    ident = plan["copy_identity"]
    cp = pathlib.Path(ident["candidate_work"])
    if not cp.is_dir() or cp.is_symlink():
        raise PrepError("copy missing")
    pins = load_pins()
    old = old_failure_preserved()
    for p, expected in [(PREP / "pre-run-inspection.json", plan["inspection_sha256"]), (PREP / "setup-evidence.json", plan["setup_evidence_sha256"])]:
        if not p.is_file() or s256_file(p) != expected:
            raise PrepError(f"plan evidence pin mismatch {p}")
    for key in ("baseline_worktree_inventory", "baseline_git_inventory"):
        x = plan[key]
        p = WS / x["rel"]
        if not p.is_file() or p.stat().st_size != x["bytes"] or s256_file(p) != x["sha256"]:
            raise PrepError(f"plan baseline inventory pin mismatch {key}")
    baseline_w = json.loads((WS / plan["baseline_worktree_inventory"]["rel"]).read_text())
    baseline_g = json.loads((WS / plan["baseline_git_inventory"]["rel"]).read_text())
    scratch = pathlib.Path("/tmp/opencode") / f"reader-real-v2-preflight-{stamp()}"
    if scratch.exists():
        raise PrepError("scratch exists")
    os.makedirs(scratch)
    for d in ("git-cwd", "iso-home", "iso-tmp"):
        os.mkdir(scratch / d)
    rawg = PREP / "raw-git-data-preflight"
    if rawg.exists():
        raise PrepError("raw-git-data-preflight exists")
    plan_cmds = verify_plan_commands(plan, cp, pins)
    summary, pre_w = verify_operational_baseline(cp, pins, baseline_w, baseline_g, scratch, rawg)
    if summary["derived_totals"] != plan["derived_totals"]:
        raise PrepError("derived totals differ from plan")
    ep = summary["entrypoints"]
    if sorted(ep["W34"]["flags"]) != sorted(FLAGS) or sorted(ep["SP"]["flags"]) != sorted(FLAGS):
        raise PrepError("entrypoint flags differ")
    if not (ep["W34"]["materialize_surface_store_true"] and ep["SP"]["materialize_surface_store_true"]):
        raise PrepError("entrypoint materialize flag missing")
    if plan["commands"]["W34"]["argv"][1:3] != ["-m", ROUTES[0]["mod"]]:
        raise PrepError("W34 module entrypoint mismatch")
    if plan["commands"]["SP"]["argv"][1:3] != ["-m", ROUTES[1]["mod"]]:
        raise PrepError("SP module entrypoint mismatch")
    # W34 DATA preflight (same preflight function as future execute); SP full DATA deferred pending W34 post.
    w34_entry = ep["W34"]
    sp_static = {"status": "DEFERRED_PENDING_W34_POST", "reason": "SP pre-baseline must equal exact W34 post inventory including W34 canonical surface SHA; no writer run exists.", "static_source_checks": {"entrypoint_inspected": True, "flags_ok": True, "input_present_and_hash_pinned": True, "state_pinned": True, "canonical_output_absent": True, "planned_command_matches": True}, "deferred_checks": ["SP pre-baseline equals exact W34 post inventory", "SP canonical output absence and dirs absence after W34", "SP marker-created exclusive preflight and W34/SP States and inputs unchanged after W34"]}
    out = {
        "schema": "rephase-1-reader-real-prep-v2-data-preflight-v1", "status": "DATA_PREFLIGHT_PASS",
        "utc": utc(), "plan_path": str(plan_path), "plan_sha256": s256_file(plan_path),
        "script_sha256": s256_file(SCRIPT), "w34": {"status": "DATA_PREFLIGHT_PASS", "route": "W34", "entrypoint": w34_entry, "planned_command": plan_cmds["W34"], "preflight": summary, "writes_to_copy": []},
        "sp": sp_static, "both_routes_entrypoints_inspected": True,
        "markers_created": [], "children_launched": [], "project_imports": [], "network": False, "real_writer_executed": False,
        "old_failure_preserved": old,
        "scratch": str(scratch), "raw_git_dir": str(rawg),
        "copy_unchanged_after_data_preflight": True,
        "boundary": "No real markers, no writer child, no project imports, no reconstruct Git; W34 same-preflight DATA PASS; SP full DATA deferred pending exact W34 post; independent confirmation still required before execute.",
    }
    # final no-write check after all preflight work
    post_w = walk_tree(cp)
    if post_w["files"] != pre_w["files"] or post_w["dirs"] != pre_w["dirs"] or post_w["nodes"] != pre_w["nodes"]:
        raise PrepError("copy changed during data preflight")
    write_json_x(out_path, out)
    print(json.dumps({"status": "DATA_PREFLIGHT_PASS", "out": str(out_path), "w34": "PASS", "sp": "DEFERRED_PENDING_W34_POST", "plan_sha256": out["plan_sha256"], "script_sha256": out["script_sha256"], "markers_created": [], "children_launched": [], "real_writer_executed": False}, indent=2))
    return 0


def make_run_scratch(run_stamp: str) -> pathlib.Path:
    p = pathlib.Path("/tmp/opencode") / f"reader-real-v2-run-{run_stamp}"
    if p.exists():
        raise PrepError("run scratch exists")
    os.makedirs(p)
    for d in ("iso-home", "iso-tmp", "git-cwd"):
        os.mkdir(p / d)
    return p


def run_supervised(argv: list, cwd: pathlib.Path, env: dict, stdout_path: pathlib.Path, stderr_path: pathlib.Path, timeout_sec: int, grace_sec: int) -> dict:
    if stdout_path.exists() or stderr_path.exists():
        raise PrepError("log path exists")
    out_f = stdout_path.open("xb")
    err_f = stderr_path.open("xb")
    try:
        t0_utc, m0 = utc(), time.monotonic()
        proc = subprocess.Popen(argv, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL, stdout=out_f, stderr=err_f, start_new_session=True, close_fds=True)
        pid = proc.pid
        pgid = os.getpgid(pid)
        if pgid != pid:
            raise PrepError("child not in own process group")
        timed_out, term_sent, kill_sent = False, False, False
        deadline = m0 + timeout_sec
        while proc.poll() is None:
            now = time.monotonic()
            if now >= deadline:
                timed_out = True
                os.killpg(pgid, signal.SIGTERM)
                term_sent = True
                grace_deadline = time.monotonic() + grace_sec
                while proc.poll() is None and time.monotonic() < grace_deadline:
                    time.sleep(0.05)
                if proc.poll() is None:
                    os.killpg(pgid, signal.SIGKILL)
                    kill_sent = True
                    proc.wait()
                break
            time.sleep(0.05)
        rc = proc.wait()
        t1_utc, elapsed = utc(), time.monotonic() - m0
    finally:
        out_f.close()
        err_f.close()
    return {"argv": argv, "cwd": str(cwd), "env": env, "pid": pid, "pgid": pgid, "started_utc": t0_utc, "ended_utc": t1_utc, "elapsed_sec": round(elapsed, 3), "timeout_sec": timeout_sec, "term_grace_sec": grace_sec, "returncode": rc, "timed_out": timed_out, "term_sent": term_sent, "kill_sent": kill_sent, "stdout_log": str(stdout_path), "stdout_bytes": stdout_path.stat().st_size, "stdout_sha256": s256_file(stdout_path), "stderr_log": str(stderr_path), "stderr_bytes": stderr_path.stat().st_size, "stderr_sha256": s256_file(stderr_path)}


def verify_route_post(cp: pathlib.Path, pre: dict, route: dict, pins: dict, pins_baseline_states: dict, pins_baseline_inputs: dict, pins_baseline_git: dict) -> dict:
    post = walk_tree(cp)
    new_files = sorted(set(post["files"]) - set(pre["files"]))
    gone = sorted(set(pre["files"]) - set(post["files"]))
    changed = sorted(rel for rel in set(pre["files"]) & set(post["files"]) if pre["files"][rel] != post["files"][rel])
    new_dirs = sorted(set(post["dirs"]) - set(pre["dirs"]))
    gone_dirs = sorted(set(pre["dirs"]) - set(post["dirs"]))
    if new_files != [route["output"]] or gone or changed or gone_dirs or new_dirs != sorted(route["new_dirs"]):
        raise PrepError(f"post delta mismatch {route['key']}: new_files={new_files} gone={gone[:5]} changed={changed[:5]} new_dirs={new_dirs} gone_dirs={gone_dirs[:5]}")
    pre_nodes = pre["nodes"]
    for rel in pre["files"]:
        if post["nodes"].get(rel) != pre_nodes.get(rel):
            raise PrepError(f"pre-existing node changed {rel}")
    if any(v["nlink"] > 1 for v in post["files"].values()):
        raise PrepError("nlink>1 after route")
    out_rel = route["output"]
    out_path = cp / out_rel
    if out_path.is_symlink() or not out_path.is_file() or out_path.stat().st_nlink != 1:
        raise PrepError("new output not regular/nlink1")
    for anc in out_path.parents:
        if anc == cp:
            break
        if anc.is_symlink():
            raise PrepError("symlink ancestor")
    # states/inputs/source782 pinned unchanged and git unchanged
    for rel, exp in pins_baseline_states.items():
        a = post["files"].get(rel)
        if not a or a["bytes"] != exp["bytes"] or a["sha256"] != exp["sha256"] or a["mode"] != exp["mode"]:
            raise PrepError(f"state changed {rel}")
    for rel, exp in pins_baseline_inputs.items():
        a = post["files"].get(rel)
        if not a or a["bytes"] != exp["bytes"] or a["sha256"] != exp["sha256"] or a["mode"] != exp["mode"]:
            raise PrepError(f"input changed {rel}")
    exp782 = pins["exp782"]["files"]
    for rel, row in exp782.items():
        a = post["files"].get(rel)
        if not a or a["bytes"] != row["bytes"] or a["sha256"] != row["sha256"] or a["mode"] != row["physical_mode"]:
            raise PrepError(f"source changed {rel}")
    gnow = walk_tree(cp / ".git", skip_root_git=False)
    if gnow["files"] != pins_baseline_git["files"] or gnow["dirs"] != pins_baseline_git["dirs"]:
        raise PrepError(".git changed during route")
    if post["count"] != pre["count"] + 1:
        raise PrepError("post count not pre+1")
    outrec = post["files"][out_rel]
    return {"post": post, "new_files": new_files, "new_dirs": new_dirs, "pre_existing_unchanged": True, "states_inputs_source782_unchanged": True, "git_unchanged_approx_fields_sha256_mode_nlink": True, "output": {"rel": out_rel, "bytes": outrec["bytes"], "sha256": outrec["sha256"], "mode": outrec["mode"], "nlink": outrec["nlink"]}, "outside_node_unchanged": True}


def cmd_execute(args) -> int:
    plan_path = pathlib.Path(args.plan) if args.plan else PREP / "plan.json"
    conf_path = pathlib.Path(args.confirmation)
    run_dir = pathlib.Path(args.run_dir)
    if not plan_path.is_file() or not conf_path.is_file():
        raise PrepError("plan/confirmation missing")
    plan = json.loads(plan_path.read_text())
    if plan.get("schema") != "rephase-1-reader-real-prep-v2-plan-v1":
        raise PrepError("plan schema mismatch")
    if s256_file(SCRIPT) != plan["script_sha256"]:
        raise PrepError("script hash differs from plan")
    conf = json.loads(conf_path.read_text())
    required = {
        "schema_version": CONFIRM_SCHEMA, "verdict": "PASS", "independent_of_author_and_implementer": True,
        "plan_sha256": s256_file(plan_path), "script_sha256": plan["script_sha256"],
        "baseline_worktree_inventory_sha256": plan["baseline_worktree_inventory"]["sha256"],
        "baseline_git_inventory_sha256": plan["baseline_git_inventory"]["sha256"],
        "approved_routes": ["W34", "SP"],
    }
    for k, v in required.items():
        if conf.get(k) != v:
            raise PrepError(f"independent confirmation mismatch {k}")
    if not str(conf.get("confirmed_utc", "")).endswith("Z"):
        raise PrepError("confirmation timestamp missing")
    if plan["independent_confirmation"].get("required_before_execute") is not True:
        raise PrepError("plan confirmation requirement missing")
    if not run_dir.name.startswith("run-") or run_dir.exists():
        raise PrepError("run dir must be new run-* path under real-prep-v2")
    run_dir.mkdir(parents=False, exist_ok=False)
    run_stamp = run_dir.name[4:]
    scratch = make_run_scratch(run_stamp)
    pins = load_pins()
    cp = pathlib.Path(plan["copy_identity"]["candidate_work"])
    baseline_w = json.loads((WS / plan["baseline_worktree_inventory"]["rel"]).read_text())
    baseline_g = json.loads((WS / plan["baseline_git_inventory"]["rel"]).read_text())
    plan_cmds = verify_plan_commands(plan, cp, pins)
    state_input_pins = {r["state"]: {k: baseline_w["files"][r["state"]][k] for k in ("bytes", "sha256", "mode")} for r in ROUTES}
    input_pins_map = {r["input"]: {k: baseline_w["files"][r["input"]][k] for k in ("bytes", "sha256", "mode")} for r in ROUTES}
    summary = {"schema": "rephase-1-reader-real-prep-v2-run-v1", "status": "RUNNING", "plan_sha256": s256_file(plan_path), "confirmation_sha256": s256_file(conf_path), "script_sha256": s256_file(SCRIPT), "run_dir": str(run_dir), "scratch": str(scratch), "routes": {}, "markers": []}

    def write_fail(exc, step):
        summary.update({"status": "REAL_SURFACE_ONLY_FAILED", "failure": {"step": step, "type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc(), "utc": utc()}})
        p = run_dir / "run-evidence.json"
        if not p.exists():
            write_json_x(p, summary)
        print(json.dumps({"status": "REAL_SURFACE_ONLY_FAILED", "failure": summary["failure"]}, indent=2), file=sys.stderr)
        return 1

    try:
        w34 = ROUTES[0]
        sp = ROUTES[1]
        # ---- W34 dedicated exclusive raw marker BEFORE its preflight ----
        m34 = run_dir / "raw-marker-W34.json"
        m34_obj = {"route": "W34", "created_utc": utc(), "plan_sha256": summary["plan_sha256"], "argv": plan["commands"]["W34"]["argv"], "marker_exclusive_only": True}
        write_json_x(m34, m34_obj)
        summary["markers"].append({"path": str(m34), "sha256": s256_file(m34), "bytes": m34.stat().st_size})
        summary["routes"]["W34"] = {"status": "PREFLIGHT_RUNNING", "marker": {"path": str(m34), "sha256": s256_file(m34)}}
        summary_scan, baseline_pre = verify_operational_baseline(cp, pins, baseline_w, baseline_g, scratch, None)
        if summary_scan["derived_totals"] != plan["derived_totals"]:
            raise PrepError("baseline derived totals mismatch plan")
        pre34 = baseline_pre
        if pre34["files"] != baseline_w["files"] or pre34["dirs"] != baseline_w["dirs"]:
            raise PrepError("W34 preflight baseline mismatch after marker")
        summary["routes"]["W34"]["preflight"] = {"baseline_match": True, "worktree_count": pre34["count"], "worktree_bytes": pre34["total_bytes"], "worktree_inventory_sha256": pre34["inventory_sha256"]}
        summary["routes"]["W34"]["pre_inventory"] = {"count": pre34["count"], "bytes": pre34["total_bytes"], "inventory_sha256": pre34["inventory_sha256"]}
        # launch W34
        cmd34 = plan["commands"]["W34"]
        env34 = {k: (v.replace("{run_scratch}", str(scratch)) if isinstance(v, str) else v) for k, v in cmd34["env_template"].items()}
        child34 = run_supervised(cmd34["argv"], pathlib.Path(cmd34["cwd"]), env34, run_dir / "W34.stdout.log", run_dir / "W34.stderr.log", cmd34["timeout_sec"], cmd34["term_grace_sec"])
        summary["routes"]["W34"]["child"] = child34
        if child34["returncode"] != 0 or child34["timed_out"]:
            raise PrepError(f"W34 child failed rc={child34['returncode']} timed_out={child34['timed_out']}")
        # parse stdout
        out34 = json.loads((run_dir / "W34.stdout.log").read_text())
        if set(out34.keys()) != STDOUT_KEYS or out34.get("issue_id") != "2026-W34" or out34.get("status") != "SURFACE_MATERIALIZED":
            raise PrepError("W34 stdout JSON contract mismatch")
        post34_check = verify_route_post(cp, pre34, w34, pins, state_input_pins, input_pins_map, baseline_g)
        out34_path = cp / w34["output"]
        if out34.get("structured_surface") != w34["output"] or out34.get("surface_sha256") != s256_file(out34_path):
            raise PrepError("W34 stdout output binding mismatch")
        if baseline_g["files"] != walk_tree(cp / ".git", skip_root_git=False)["files"]:
            raise PrepError(".git changed after W34")
        summary["routes"]["W34"].update({"status": "PASS", "stdout_json": out34, "post": {"count": post34_check["post"]["count"], "bytes": post34_check["post"]["total_bytes"], "inventory_sha256": post34_check["post"]["inventory_sha256"], "new_files": post34_check["new_files"], "new_dirs": post34_check["new_dirs"], "output": post34_check["output"], "states_inputs_source782_unchanged": True, "git_unchanged": True}})
        w34_post_inv = post34_check["post"]
        # ---- SP marker/preflight ONLY after W34 exact post captured ----
        msp = run_dir / "raw-marker-SP.json"
        msp_obj = {"route": "SP", "created_utc": utc(), "plan_sha256": summary["plan_sha256"], "argv": plan["commands"]["SP"]["argv"], "sp_baseline_equals_w34_post": {"count": w34_post_inv["count"], "bytes": w34_post_inv["total_bytes"], "inventory_sha256": w34_post_inv["inventory_sha256"]}, "w34_output_sha256": s256_file(out34_path)}
        write_json_x(msp, msp_obj)
        summary["markers"].append({"path": str(msp), "sha256": s256_file(msp), "bytes": msp.stat().st_size})
        summary["routes"]["SP"] = {"status": "PREFLIGHT_RUNNING", "marker": {"path": str(msp), "sha256": s256_file(msp)}, "baseline_equals_w34_post": msp_obj["sp_baseline_equals_w34_post"]}
        prep = walk_tree(cp)
        if prep["files"] != w34_post_inv["files"] or prep["dirs"] != w34_post_inv["dirs"] or prep["inventory_sha256"] != w34_post_inv["inventory_sha256"]:
            raise PrepError("SP baseline differs from exact W34 post")
        if prep["nodes"] != w34_post_inv["nodes"]:
            raise PrepError("SP baseline nodes differ from W34 post")
        summary["routes"]["SP"]["preflight"] = {"equals_w34_post": True, "worktree_count": prep["count"], "worktree_bytes": prep["total_bytes"], "worktree_inventory_sha256": prep["inventory_sha256"]}
        summary["routes"]["SP"]["pre_inventory"] = {"count": prep["count"], "bytes": prep["total_bytes"], "inventory_sha256": prep["inventory_sha256"]}
        cmdsp = plan["commands"]["SP"]
        envsp = {k: (v.replace("{run_scratch}", str(scratch)) if isinstance(v, str) else v) for k, v in cmdsp["env_template"].items()}
        childsp = run_supervised(cmdsp["argv"], pathlib.Path(cmdsp["cwd"]), envsp, run_dir / "SP.stdout.log", run_dir / "SP.stderr.log", cmdsp["timeout_sec"], cmdsp["term_grace_sec"])
        summary["routes"]["SP"]["child"] = childsp
        if childsp["returncode"] != 0 or childsp["timed_out"]:
            raise PrepError(f"SP child failed rc={childsp['returncode']} timed_out={childsp['timed_out']}")
        outsp = json.loads((run_dir / "SP.stdout.log").read_text())
        if set(outsp.keys()) != STDOUT_KEYS or outsp.get("issue_id") != "SP-efficient-llm-2026" or outsp.get("status") != "SURFACE_MATERIALIZED":
            raise PrepError("SP stdout JSON contract mismatch")
        postsp_check = verify_route_post(cp, prep, sp, pins, state_input_pins, input_pins_map, baseline_g)
        outsp_path = cp / sp["output"]
        if outsp.get("structured_surface") != sp["output"] or outsp.get("surface_sha256") != s256_file(outsp_path):
            raise PrepError("SP stdout output binding mismatch")
        summary["routes"]["SP"].update({"status": "PASS", "stdout_json": outsp, "post": {"count": postsp_check["post"]["count"], "bytes": postsp_check["post"]["total_bytes"], "inventory_sha256": postsp_check["post"]["inventory_sha256"], "new_files": postsp_check["new_files"], "new_dirs": postsp_check["new_dirs"], "output": postsp_check["output"], "states_inputs_source782_unchanged": True, "git_unchanged": True}})
        summary.update({"status": "REAL_SURFACE_ONLY_PASS_W34_AND_SP", "finished_utc": utc(), "final_inventory": {"count": postsp_check["post"]["count"], "bytes": postsp_check["post"]["total_bytes"], "inventory_sha256": postsp_check["post"]["inventory_sha256"]}, "note": "surface-only materialization evidence; no semantic/PDF/approval/commit inference"})
        write_json_x(run_dir / "run-evidence.json", summary)
        print(json.dumps({"status": summary["status"], "run_evidence": str(run_dir / "run-evidence.json"), "final_inventory": summary["final_inventory"]}, indent=2))
        return 0
    except Exception as exc:
        return write_fail(exc, "execute")


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("inspect")
    p.add_argument("--out", default=None)
    p = sub.add_parser("setup")
    p = sub.add_parser("plan")
    p = sub.add_parser("data-preflight")
    p.add_argument("--plan", default=None)
    p.add_argument("--out", default=None)
    p = sub.add_parser("execute")
    p.add_argument("--plan", default=None)
    p.add_argument("--confirmation", required=True)
    p.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    if args.cmd == "inspect":
        return cmd_inspect(args)
    if args.cmd == "setup":
        return cmd_setup(args)
    if args.cmd == "plan":
        return cmd_plan(args)
    if args.cmd == "data-preflight":
        return cmd_data_preflight(args)
    if args.cmd == "execute":
        return cmd_execute(args)
    raise PrepError("unknown command")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except PrepError as exc:
        print(json.dumps({"status": "STOP", "error": str(exc), "utc": utc()}, indent=2), file=sys.stderr)
        raise SystemExit(1)
