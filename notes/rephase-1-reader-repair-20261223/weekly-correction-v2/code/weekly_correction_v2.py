#!/usr/bin/env python3
"""Weekly-correction preparation + W34-only plan/DATA + guarded future execute.

Stdlib only; no project imports, no network, no subagents, no reconstruct Git.
Reuses the pinned v5 run_supervised function by verified script bytes.
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import importlib.util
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
PREP = WS / "notes/rephase-1-reader-repair-20261223/weekly-correction-v2"
REUSED = "notes/rephase-1-reader-repair-20261223/weekly-correction"
REUSED_COPY_IDENTITY_REL = REUSED + "/copy-identity.json"
REUSED_COPY_IDENTITY_BYTES, REUSED_COPY_IDENTITY_SHA = 4741, "352cf6f06602905cb710d30415c4d71bf3583f3d6f9222be83414ebd29a26f11"
REUSED_COPY_EVIDENCE_REL = REUSED + "/copy-evidence.json"
REUSED_COPY_EVIDENCE_BYTES, REUSED_COPY_EVIDENCE_SHA = 10392, "af575c543ac0c018f92db5f9e569d7c55341623be742c74645dd5c9bfee0c840"
REUSED_SP_PROVENANCE_REL = REUSED + "/sp-provenance.json"
REUSED_SP_PROVENANCE_BYTES, REUSED_SP_PROVENANCE_SHA = 2498, "938ed550a5a9da824c18359617ca0e9de21497020f2b5c2b6595f22f2c0661dc"
REUSED_EXPECTED_DIFF_REL = REUSED + "/expected-w34-surface-diff.json"
REUSED_EXPECTED_DIFF_BYTES, REUSED_EXPECTED_DIFF_SHA = 4206, "9098deb25e52629d2784ff2174bca644be88de7c452615618216c63234f63211"
SCRIPT = pathlib.Path(__file__).resolve()
AUTHOR = WS / ".rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work"
RUN01_COPY = WS / ".rephase-1-editorial-runtime/reader-real-20261224T153250Z/candidate-work"
V3_BW_REL = "notes/rephase-1-reader-repair-20261223/real-prep-v3/inventories/operational-baseline-worktree-inventory.json"
V3_BG_REL = "notes/rephase-1-reader-repair-20261223/real-prep-v3/inventories/operational-baseline-git-inventory.json"
V3_BW_BYTES, V3_BW_SHA = 3850183, "5b1ef7a20d22e699ec9384d5194136cf36e1cbd7adc17b2f4040891056ef41fa"
V3_BG_BYTES, V3_BG_SHA = 826214, "cbeca4222b623ff1c6921c77af60a6cedc161b8777868c35e3f1d19ab1c15d04"
V5_REL = "notes/rephase-1-reader-repair-20261223/real-prep-v5/code/real_supervisor_v5.py"
V5_BYTES, V5_SHA = 92819, "d410ad5a7230ac743b3af52dde8bc74e87edd8ffff30f5abb0f717e66d8f3115"
R2_WEEKLY_REL = "notes/rephase-1-reader-integration-20261222/weekly-input-r2.json"
R2_WEEKLY_BYTES, R2_WEEKLY_SHA = 103295, "f3fe96fea26d0786c7dd262654674dcb4a601db9d7cdc25167e39880c4e735fb"
R2_LONG_REL = "notes/rephase-1-reader-integration-20261222/longform-input-r2.json"
R2_LONG_BYTES, R2_LONG_SHA = 223592, "0947cf7ede5b067d9e74e1ad54e3e6b819564ed26b1041862451f48b54f95af8"
R3_REL = "notes/rephase-1-reader-repair-20261223/weekly-input-r3.json"
R3_BYTES, R3_SHA = 103352, "e4c8d970c12f4f5684da86967fd17b2af3521c0fc66739601b3c97b5039266e6"
RUN01_W34_REL = ".rephase-1-editorial-runtime/reader-real-20261224T153250Z/candidate-work/sources/2026-W34/publication/v2/reader-surface-input-v2.json"
RUN01_W34_BYTES, RUN01_W34_SHA = 101078, "6c2dde6e754b52c052d63f54c72dff7493ac96b50c9ac79fa4aa2b79d3bf7ff1"
RUN01_SP_REL = ".rephase-1-editorial-runtime/reader-real-20261224T153250Z/candidate-work/sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json"
RUN01_SP_BYTES, RUN01_SP_SHA = 256255, "a475848ba0828a1d2398ed03889148390891b52a3fd7783e2415cbfb2be0b3b0"
EXPECTED_SURFACE_BYTES, EXPECTED_SURFACE_SHA = 101135, "f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a"
EXPECTED_DIFF_PATHS = ["/reader_body/packages[1]/blocks[14]/text", "/reader_body/packages[4]/blocks[1]/text"]
EXPECTED_SURFACE_DIFF_PATHS = ["/packages[1]/blocks[14]/text", "/packages[4]/blocks[1]/text"]
SUBSTITUTIONS = [
    ("2028年初頭の800MW", "2028年の800MW"),
    ("土台やベンチマークを変えると堅牢性の順位は移らないという", "ある土台やベンチマークでの堅牢性の順位は、別の土台やベンチマークにはそのまま当てはめられないという"),
]
W34_R2_DEST = "sources/2026-W34/execution/reader-repair/weekly-input-r2.json"
W34_R3_DEST = "sources/2026-W34/execution/reader-repair/weekly-input-r3.json"
SP_R2_DEST = "sources/SP-efficient-llm-2026/execution/reader-repair/longform-input-r2.json"
SP_SURFACE_DEST = "sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json"
W34_SURFACE_DEST = "sources/2026-W34/publication/v2/reader-surface-input-v2.json"
SP_NEW_DIRS = ["sources/SP-efficient-llm-2026/publication", "sources/SP-efficient-llm-2026/publication/v2"]
W34_NEW_DIRS = ["sources/2026-W34/publication", "sources/2026-W34/publication/v2"]
W34_STATE_REL = "sources/2026-W34/production-state.json"
W34_PROFILE_REL = "sources/2026-W34/production-profile.json"
W34_SCRIPT_REL = "scripts/survey_weekly_semantic_publication_v2.py"
PYTHONUSERBASE = "/home/eariver/.local"
TIMEOUT_SEC, TERM_GRACE_SEC, CHILD_UMASK = 1200, 5, 0o002
CONFIRM_SCHEMA = "rephase-1-reader-weekly-correction-v1"
OLD_PINS = {
    V5_REL: (V5_BYTES, V5_SHA),
    "notes/rephase-1-reader-repair-20261223/weekly-correction/code/weekly_correction.py": (53018, "b62f983d554fccd6efd36e15ed70f6bb4cd3b0e96cdb6cfefa9928824f648fcf"),
    REUSED_COPY_IDENTITY_REL: (REUSED_COPY_IDENTITY_BYTES, REUSED_COPY_IDENTITY_SHA),
    REUSED_COPY_EVIDENCE_REL: (REUSED_COPY_EVIDENCE_BYTES, REUSED_COPY_EVIDENCE_SHA),
    REUSED_SP_PROVENANCE_REL: (REUSED_SP_PROVENANCE_BYTES, REUSED_SP_PROVENANCE_SHA),
    REUSED_EXPECTED_DIFF_REL: (REUSED_EXPECTED_DIFF_BYTES, REUSED_EXPECTED_DIFF_SHA),
    "notes/rephase-1-reader-repair-20261223/weekly-correction/plan.json": (14424, "79a355887a342eab8abc84aea50ea242062fbc2bebb9fa7455ef600c0f118d19"),
    "notes/rephase-1-reader-repair-20261223/weekly-correction/data-preflight-W34.json": (11604, "e5e0d6a534aab010607afaccb5d39eeefed6460a6887aead610e3679214c5dda"),
    "notes/rephase-1-reader-repair-20261223/weekly-correction/README.md": (3151, "7f4b3026a7558f2fd28d96be00dce37b3a56f94e67167bace21c3ae79df647a8"),
    "notes/rephase-1-reader-repair-20261223/weekly-correction/plan.md": (1741, "0dab7f2d9bc3187fe5b351c34dfa24001443db1ea79270e1eab88564bb26b469"),
    "notes/rephase-1-reader-repair-20261223/weekly-input-r3.json": (R3_BYTES, R3_SHA),
    "notes/rephase-1-reader-repair-20261223/real-prep-v5/plan.json": (36777, "0fd587da8f88fc5802c38b71f166f9f334e8167b55d2a55ffb43e2b70464fba2"),
    "notes/rephase-1-reader-repair-20261223/real-prep-v5/independent-confirmation.json": (628, "db4e24f5b6b83e07f6fc3e0ca6efc3dd961c9452dac5ef7cdde04402aa36bff7"),
    "notes/rephase-1-reader-repair-20261223/real-prep-v5/data-preflight-W34.json": (33325, "7fadc2f28a87e08a045277155ca6f0bee8567a99efda2600590fa3826de15424"),
    "notes/rephase-1-reader-repair-20261223/real-prep-v5/smoke/smoke-evidence.json": (7237, "df980ad686d8cdac349787464422e41672c16b50094c0e946326c3ea6bb41bcd"),
    "notes/rephase-1-reader-repair-20261223/real-prep-v5/run-reader-r2-01/SP-DATA.json": (5895, "dbac4df103705f46bacf8ffa9cded50d2121b20d5f0a76d6bec1c1e55df4ffc2"),
    "notes/rephase-1-reader-repair-20261223/real-prep-v5/run-reader-r2-01/SP.stdout.log": (267, "ce4a9dce7589b75812df7b67ba4c86c9bfd42be4793c4fa39e6b75245335b7ed"),
    "notes/rephase-1-reader-repair-20261223/real-prep-v5/run-reader-r2-01/W34.stdout.log": (241, "6f42e64e67e08bb101cfe72fc128826302b52b0b9f5d9f4268699ebd57c7e19d"),
    "notes/rephase-1-reader-repair-20261223/real-prep-v5/run-reader-r2-01/run-evidence.json": (13951, "1d24da707a694f2c9186292ffe67c0280d4df93bdfd33beab038d8d90dc9f7f8"),
}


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


def read_exact_file(path_or_rel, nbytes, sha, label):
    p = pathlib.Path(path_or_rel)
    if not p.is_absolute():
        p = WS / p
    if p.is_symlink() or not p.is_file():
        raise PrepError(f"{label} missing/aliased: {p}")
    b = p.read_bytes()
    if len(b) != nbytes or s256_bytes(b) != sha:
        raise PrepError(f"{label} pin mismatch: {p} bytes={len(b)} sha={s256_bytes(b)}")
    return b


def verify_old_pins():
    out = {}
    for rel, (n, s) in OLD_PINS.items():
        read_exact_file(rel, n, s, "old pinned file")
        out[rel] = {"bytes": n, "sha256": s, "unchanged": True}
    return out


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
            nodes[rel] = {"dev": int(st.st_dev), "ino": int(st.st_ino), "nlink": int(st.st_nlink), "mtime_ns": int(st.st_mtime_ns), "mode": oct(stat.S_IMODE(st.st_mode)), "kind": kind}
            if kind == "dir":
                dirs.append(rel)
                rec(pathlib.Path(e.path), rel)
            elif kind == "file":
                sz = int(st.st_size)
                files[rel] = {"bytes": sz, "sha256": s256_file(pathlib.Path(e.path)), "mode": oct(stat.S_IMODE(st.st_mode)), "nlink": int(st.st_nlink)}
                total += sz
            else:
                bad.append(rel)
    rec(root, "")
    if bad:
        raise PrepError(f"symlink/nonregular in {root}: {bad[:5]}")
    return {"root": str(root), "files": files, "dirs": sorted(dirs), "nodes": nodes, "count": len(files), "dir_count": len(dirs), "total_bytes": total, "inventory_sha256": jdigest(files)}


def walk_inodes(root, skip_root_git=True):
    root = pathlib.Path(root)
    out = set()

    def rec(dp, pref):
        for e in sorted(os.scandir(dp), key=lambda x: x.name):
            rel = e.name if not pref else pref + "/" + e.name
            if skip_root_git and not pref and e.name == ".git":
                continue
            st = e.stat(follow_symlinks=False)
            out.add((int(st.st_dev), int(st.st_ino)))
            if stat.S_ISDIR(st.st_mode):
                rec(pathlib.Path(e.path), rel)
    rec(root, "")
    return out


def validate_inventory(obj, label, root_key, expected_root, expected_count):
    if not isinstance(obj, dict) or not isinstance(obj.get("files"), dict) or not isinstance(obj.get("dirs"), list):
        raise PrepError(f"{label} shape invalid")
    if obj.get(root_key) != expected_root:
        raise PrepError(f"{label} root mismatch")
    if len(obj["dirs"]) != len(set(obj["dirs"])) or obj.get("count") != len(obj["files"]):
        raise PrepError(f"{label} dirs/count invalid")
    if expected_count is not None and len(obj["files"]) != expected_count:
        raise PrepError(f"{label} count unexpected {len(obj['files'])}")
    total = 0
    for rel, rec in obj["files"].items():
        if not isinstance(rec, dict) or not isinstance(rec.get("bytes"), int) or not isinstance(rec.get("sha256"), str) or len(rec["sha256"]) != 64 or not isinstance(rec.get("mode"), str) or not isinstance(rec.get("nlink"), int):
            raise PrepError(f"{label} malformed file record {rel}")
        total += rec["bytes"]
    if obj.get("total_bytes") != total or obj.get("inventory_sha256") != jdigest(obj["files"]):
        raise PrepError(f"{label} bytes/inventory sha mismatch")


def load_v3_baseline():
    wb = read_exact_file(V3_BW_REL, V3_BW_BYTES, V3_BW_SHA, "v3 worktree baseline before parse")
    gb = read_exact_file(V3_BG_REL, V3_BG_BYTES, V3_BG_SHA, "v3 git baseline before parse")
    bw, bg = json.loads(wb), json.loads(gb)
    validate_inventory(bw, "v3 worktree baseline", "copy_root", str(RUN01_COPY), 12361)
    validate_inventory(bg, "v3 git baseline", "git_dir", str(RUN01_COPY / ".git"), 3897)
    return bw, bg, {"worktree": {"rel": V3_BW_REL, "bytes": V3_BW_BYTES, "sha256": V3_BW_SHA}, "git": {"rel": V3_BG_REL, "bytes": V3_BG_BYTES, "sha256": V3_BG_SHA}}


def json_diff(a, b, path=""):
    out = []
    if type(a) != type(b):
        return [(path, a, b)]
    if isinstance(a, dict):
        if set(a) != set(b):
            return [(path, sorted(set(a) ^ set(b)), None)]
        for k in a:
            out += json_diff(a[k], b[k], path + "/" + k)
    elif isinstance(a, list):
        if len(a) != len(b):
            return [(path, len(a), len(b))]
        for i, (x, y) in enumerate(zip(a, b)):
            out += json_diff(x, y, path + f"[{i}]")
    elif a != b:
        out.append((path, a, b))
    return out


def verify_r3():
    r2 = read_exact_file(R2_WEEKLY_REL, R2_WEEKLY_BYTES, R2_WEEKLY_SHA, "R2 weekly input")
    r3 = read_exact_file(R3_REL, R3_BYTES, R3_SHA, "R3 weekly input")
    diffs = json_diff(json.loads(r2), json.loads(r3))
    if len(diffs) != 2 or [d[0] for d in diffs] != EXPECTED_DIFF_PATHS:
        raise PrepError(f"R3 JSON diff paths unexpected: {[d[0] for d in diffs]}")
    for path, old, new in diffs:
        if not isinstance(old, str) or not isinstance(new, str):
            raise PrepError(f"R3 diff non-string {path}")
        matched = False
        for so, sn in SUBSTITUTIONS:
            if old.count(so) == 1 and old.replace(so, sn) == new:
                matched = True
                break
        if not matched:
            raise PrepError(f"R3 diff does not match named substitution {path}")
    return {"rel": R3_REL, "bytes": R3_BYTES, "sha256": R3_SHA, "diff_paths": [d[0] for d in diffs], "exact_named_substitutions": True}


def expected_surface():
    run01 = read_exact_file(RUN01_W34_REL, RUN01_W34_BYTES, RUN01_W34_SHA, "run01 W34 surface")
    old1, new1 = SUBSTITUTIONS[0]
    old2, new2 = SUBSTITUTIONS[1]
    if run01.count(old1.encode()) != 1 or run01.count(old2.encode()) != 1:
        raise PrepError("run01 surface occurrence count not one for substitutions")
    exp = run01.replace(old1.encode(), new1.encode()).replace(old2.encode(), new2.encode())
    if len(exp) != EXPECTED_SURFACE_BYTES or s256_bytes(exp) != EXPECTED_SURFACE_SHA:
        raise PrepError("expected surface bytes/sha mismatch")
    diffs = json_diff(json.loads(run01), json.loads(exp))
    if len(diffs) != 2 or [d[0] for d in diffs] != EXPECTED_SURFACE_DIFF_PATHS:
        raise PrepError("expected surface diff paths unexpected")
    for path, old, new in diffs:
        if not isinstance(old, str) or not isinstance(new, str):
            raise PrepError("expected surface diff non-string")
        if not any(old.count(so) == 1 and old.replace(so, sn) == new for so, sn in SUBSTITUTIONS):
            raise PrepError(f"expected surface diff mismatch {path}")
    return {"previous_surface": {"path": RUN01_W34_REL, "bytes": RUN01_W34_BYTES, "sha256": RUN01_W34_SHA}, "expected_surface": {"path": W34_SURFACE_DEST, "bytes": EXPECTED_SURFACE_BYTES, "sha256": EXPECTED_SURFACE_SHA, "mode": "0o664"}, "diff_paths": EXPECTED_SURFACE_DIFF_PATHS, "diff_count": 2, "diffs": [{"path": d[0], "old": d[1], "new": d[2]} for d in diffs], "only_named_two_text_changes": True}


def copy_tree(src, dst):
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


def write_new_file(path, data, mode):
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


def verify_author_baseline(bw, bg):
    author_w = walk_tree(AUTHOR)
    author_g = walk_tree(AUTHOR / ".git", skip_root_git=False)
    inputs = {W34_R2_DEST, SP_R2_DEST}
    dirs_inputs = {"sources/2026-W34/execution/reader-repair", "sources/SP-efficient-llm-2026/execution/reader-repair"}
    expected_files = {k: v for k, v in bw["files"].items() if k not in inputs}
    expected_dirs = sorted(set(bw["dirs"]) - dirs_inputs)
    if set(author_w["files"]) != set(expected_files):
        raise PrepError("author copy worktree file set differs from v3 baseline minus inputs")
    for rel, rec in expected_files.items():
        if author_w["files"][rel] != rec:
            raise PrepError(f"author copy file differs from baseline {rel}")
    if author_w["dirs"] != expected_dirs:
        raise PrepError("author copy dirs differ from expected baseline minus input dirs")
    if author_g["files"] != bg["files"] or author_g["dirs"] != bg["dirs"] or author_g["inventory_sha256"] != bg["inventory_sha256"]:
        raise PrepError("author copy .git differs from v3 git baseline")
    return {"worktree": {"count": author_w["count"], "bytes": author_w["total_bytes"], "inventory_sha256": author_w["inventory_sha256"], "dirs": author_w["dir_count"]}, "git": {"count": author_g["count"], "bytes": author_g["total_bytes"], "inventory_sha256": author_g["inventory_sha256"], "dirs": author_g["dir_count"]}, "matches_baseline_minus_inputs": True}


def verify_new_copy(cp, bw, bg):
    w = walk_tree(cp)
    g = walk_tree(cp / ".git", skip_root_git=False)
    expected_files = (set(bw["files"]) - {W34_R2_DEST}) | {W34_R3_DEST, SP_SURFACE_DEST}
    if set(w["files"]) != expected_files:
        raise PrepError("new copy file set differs from baseline deltas")
    if os.path.lexists(cp / W34_R2_DEST):
        raise PrepError("W34 R2 must be absent in corrected copy")
    unchanged = 0
    for rel, rec in bw["files"].items():
        if rel == W34_R2_DEST:
            continue
        if w["files"].get(rel) != rec:
            raise PrepError(f"new copy baseline file changed {rel}")
        unchanged += 1
    if w["files"][W34_R3_DEST] != {"bytes": R3_BYTES, "sha256": R3_SHA, "mode": "0o664", "nlink": 1}:
        raise PrepError("W34 R3 record mismatch")
    if w["files"][SP_R2_DEST] != bw["files"][SP_R2_DEST]:
        raise PrepError("SP R2 record mismatch")
    if w["files"][SP_SURFACE_DEST] != {"bytes": RUN01_SP_BYTES, "sha256": RUN01_SP_SHA, "mode": "0o644", "nlink": 1}:
        raise PrepError("SP surface record mismatch")
    expected_dirs = sorted(set(bw["dirs"]) | set(SP_NEW_DIRS))
    if w["dirs"] != expected_dirs:
        raise PrepError(f"new copy dirs mismatch: {len(w['dirs'])} vs {len(expected_dirs)}")
    for d in SP_NEW_DIRS:
        n = w["nodes"].get(d)
        if n is None or n["kind"] != "dir" or n["mode"] != "0o775":
            raise PrepError(f"new SP dir mode/type mismatch {d}: {n}")
    if os.path.lexists(cp / W34_SURFACE_DEST) or os.path.lexists(cp / "sources/2026-W34/publication"):
        raise PrepError("W34 surface/publication dirs must not exist in corrected copy")
    if any("__pycache__" in rel or rel.endswith(".pyc") for rel in w["files"]):
        raise PrepError("pycache/pyc in corrected copy")
    if any(v["nlink"] != 1 for v in w["files"].values()) or any(v["nlink"] != 1 for v in g["files"].values()):
        raise PrepError("non-1 nlink file in corrected copy")
    if w["count"] != 12362 or w["dir_count"] != 274 or w["total_bytes"] != 350321112:
        raise PrepError(f"new copy counts/bytes unexpected {w['count']}/{w['dir_count']}/{w['total_bytes']}")
    if g["files"] != bg["files"] or g["dirs"] != bg["dirs"] or g["inventory_sha256"] != bg["inventory_sha256"] or g["count"] != 3897 or g["total_bytes"] != 84020076:
        raise PrepError("new copy .git differs from baseline")
    if s256_file(cp / ".git/index") != "afa7d6e64c57c99633839f7fe57095aaf9408682cc98257de90c3e821a488996":
        raise PrepError("new copy .git/index baseline hash mismatch")
    gd = cp / ".git"
    if gd.is_symlink() or not gd.is_dir() or os.path.lexists(gd / "commondir") or os.path.lexists(gd / "objects/info/alternates"):
        raise PrepError("new .git aliases/commondir/alternates present")
    real = os.path.realpath(gd)
    for forbidden in (WS / ".git", AUTHOR / ".git", RUN01_COPY / ".git"):
        fr = os.path.realpath(forbidden)
        if real == fr or real.startswith(fr + os.sep):
            raise PrepError(f"new .git realpath overlaps {forbidden}")
    new_nodes = {(v["dev"], v["ino"]) for v in w["nodes"].values()} | {(v["dev"], v["ino"]) for v in g["nodes"].values()}
    author_inodes = walk_inodes(AUTHOR, True) | walk_inodes(AUTHOR / ".git", False)
    v3_inodes = walk_inodes(RUN01_COPY, True) | walk_inodes(RUN01_COPY / ".git", False)
    ws_git_inodes = walk_inodes(WS / ".git", False)
    src_inodes = set()
    for p in (WS / R3_REL, WS / R2_LONG_REL, WS / RUN01_SP_REL):
        st = p.lstat()
        src_inodes.add((int(st.st_dev), int(st.st_ino)))
    overlap = new_nodes & (author_inodes | v3_inodes | ws_git_inodes | src_inodes)
    if overlap:
        raise PrepError(f"inode overlap in corrected copy: {len(overlap)}")
    return {
        "worktree": {"count": w["count"], "dirs": w["dir_count"], "total_bytes": w["total_bytes"], "inventory_sha256": w["inventory_sha256"]},
        "git": {"count": g["count"], "dirs": g["dir_count"], "total_bytes": g["total_bytes"], "inventory_sha256": g["inventory_sha256"]},
        "delta_vs_v3_baseline": {
            "added_files": [W34_R3_DEST, SP_SURFACE_DEST],
            "removed_files": [W34_R2_DEST],
            "changed_baseline_files": [],
            "added_dirs": SP_NEW_DIRS,
            "removed_dirs": [],
            "unchanged_baseline_files": unchanged,
            "baseline_files_seen": len(bw["files"]),
            "baseline_git_files_unchanged": 3897,
            "changed_baseline_git_files": [],
            "all_other_baseline_files_identical": True,
        },
        "new_files": {
            W34_R3_DEST: w["files"][W34_R3_DEST],
            SP_SURFACE_DEST: w["files"][SP_SURFACE_DEST],
            SP_R2_DEST: w["files"][SP_R2_DEST],
        },
        "no_w34_surface_or_publication_dirs": True,
        "git_strictly_equals_v3_baseline": True,
        "inode_separation": {"new_nodes": len(new_nodes), "overlap_author_v3_workspacegit_sourcefiles": 0, "all_new_files_nlink_one": True},
    }


def inspect_w34_entrypoint(cp, bw):
    rel = W34_SCRIPT_REL
    rec = bw["files"][rel]
    data = (cp / rel).read_bytes()
    if len(data) != rec["bytes"] or s256_bytes(data) != rec["sha256"]:
        raise PrepError("W34 entrypoint baseline hash mismatch")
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
    if sorted(set(flags)) != sorted(["--repo-root", "--state", "--input", "--semantic-review", "--materialize-surface-only"]) or not store_true:
        raise PrepError(f"W34 flags mismatch {sorted(set(flags))}")
    lines = text.splitlines()
    markers = {}
    for needle in ["publication/v2", "publication_root.mkdir(parents=True, exist_ok=True)", "core.write_json(surface_path, surface)", "structured_surface", "surface_sha256", "SURFACE_MATERIALIZED"]:
        hs = [i + 1 for i, line in enumerate(lines) if needle in line]
        if not hs:
            raise PrepError(f"W34 source marker missing {needle}")
        markers[needle] = hs
    return {"script": rel, "bytes": len(data), "sha256": s256_bytes(data), "flags": sorted(set(flags)), "materialize_store_true": store_true, "source_markers": markers, "stdout_schema": ["issue_id", "status", "structured_surface", "surface_sha256"], "status": "SURFACE_MATERIALIZED", "expected_file_mode": "0o664", "expected_dir_mode": "0o775"}


def check_copy_identity(ident):
    if ident.get("schema") != "rephase-1-reader-weekly-correction-copy-v1":
        raise PrepError("copy identity schema mismatch")
    cp = pathlib.Path(ident["candidate_work"])
    base = pathlib.Path(ident["base"])
    if cp != base / "candidate-work" or base.parent != WS / ".rephase-1-editorial-runtime" or not base.name.startswith("reader-corrected-"):
        raise PrepError("copy identity path invalid")
    if not cp.is_dir() or cp.is_symlink():
        raise PrepError("corrected copy missing")
    return cp


def load_reused_copy():
    verify_old_pins()
    raw = read_exact_file(REUSED_COPY_IDENTITY_REL, REUSED_COPY_IDENTITY_BYTES, REUSED_COPY_IDENTITY_SHA, "reused corrected copy identity before parse")
    ident = json.loads(raw)
    cp = check_copy_identity(ident)
    if ident.get("sp_provenance_sha256") != REUSED_SP_PROVENANCE_SHA or ident.get("expected_diff_sha256") != REUSED_EXPECTED_DIFF_SHA or ident.get("copy_evidence_sha256") != REUSED_COPY_EVIDENCE_SHA:
        raise PrepError("reused copy identity internal file hashes mismatch")
    return ident, cp


def load_v5_module():
    b = read_exact_file(V5_REL, V5_BYTES, V5_SHA, "v5 supervisor before import")
    spec = importlib.util.spec_from_file_location("_pinned_v5_supervisor", str(WS / V5_REL))
    if spec is None or spec.loader is None:
        raise PrepError("cannot create v5 module spec")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not callable(getattr(mod, "run_supervised", None)):
        raise PrepError("v5 run_supervised missing/not callable")
    if s256_file(WS / V5_REL) != V5_SHA or (WS / V5_REL).stat().st_size != V5_BYTES:
        raise PrepError("v5 script changed after verified load")
    return mod


def cmd_prepare(args):
    if (PREP / "copy-identity.json").exists() or (PREP / "copy-evidence.json").exists():
        raise PrepError("prepare evidence already exists")
    old_before = verify_old_pins()
    r3 = verify_r3()
    expected = expected_surface()
    bw, bg, bpins = load_v3_baseline()
    author_info = verify_author_baseline(bw, bg)
    st = stamp()
    base = WS / ".rephase-1-editorial-runtime" / f"reader-corrected-{st}"
    cp = base / "candidate-work"
    if base.exists() or os.path.lexists(base):
        raise PrepError(f"corrected copy target exists {base}")
    os.mkdir(base)
    copy_tree(AUTHOR, cp)
    cw = walk_tree(cp)
    cg = walk_tree(cp / ".git", skip_root_git=False)
    author_w = walk_tree(AUTHOR)
    author_g = walk_tree(AUTHOR / ".git", skip_root_git=False)
    if cw["files"] != author_w["files"] or cw["dirs"] != author_w["dirs"] or cg["files"] != author_g["files"] or cg["dirs"] != author_g["dirs"]:
        raise PrepError("raw copy differs from author")
    # add W34 R3 (in place of R2; R2 absent)
    os.mkdir(cp / "sources/2026-W34/execution/reader-repair", 0o775)
    os.chmod(cp / "sources/2026-W34/execution/reader-repair", 0o775)
    write_new_file(cp / W34_R3_DEST, read_exact_file(R3_REL, R3_BYTES, R3_SHA, "R3 input"), 0o664)
    # add SP R2 identical + SP surface byte-identical to run 01
    os.mkdir(cp / "sources/SP-efficient-llm-2026/execution/reader-repair", 0o775)
    os.chmod(cp / "sources/SP-efficient-llm-2026/execution/reader-repair", 0o775)
    write_new_file(cp / SP_R2_DEST, read_exact_file(R2_LONG_REL, R2_LONG_BYTES, R2_LONG_SHA, "SP R2 input"), 0o664)
    os.mkdir(cp / "sources/SP-efficient-llm-2026/publication", 0o775)
    os.chmod(cp / "sources/SP-efficient-llm-2026/publication", 0o775)
    os.mkdir(cp / "sources/SP-efficient-llm-2026/publication/v2", 0o775)
    os.chmod(cp / "sources/SP-efficient-llm-2026/publication/v2", 0o775)
    write_new_file(cp / SP_SURFACE_DEST, read_exact_file(RUN01_SP_REL, RUN01_SP_BYTES, RUN01_SP_SHA, "run01 SP surface"), 0o644)
    final = verify_new_copy(cp, bw, bg)
    old_after = verify_old_pins()
    author_w2 = walk_tree(AUTHOR)
    author_g2 = walk_tree(AUTHOR / ".git", skip_root_git=False)
    if author_w2["files"] != author_w["files"] or author_g2["files"] != author_g["files"] or author_w2["nodes"] != author_w["nodes"] or author_g2["nodes"] != author_g["nodes"]:
        raise PrepError("author copy changed during preparation")
    if old_before != old_after:
        raise PrepError("old pinned files changed during preparation")
    provenance = {
        "schema": "rephase-1-reader-weekly-correction-sp-provenance-v1",
        "run": "run-reader-r2-01",
        "run_copy": str(RUN01_COPY),
        "source_surface": {"path": str(WS / RUN01_SP_REL), "rel": "sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json", "bytes": RUN01_SP_BYTES, "sha256": RUN01_SP_SHA, "mode": "0o644"},
        "run01_stdout": {"path": "notes/rephase-1-reader-repair-20261223/real-prep-v5/run-reader-r2-01/SP.stdout.log", "bytes": 267, "sha256": "ce4a9dce7589b75812df7b67ba4c86c9bfd42be4793c4fa39e6b75245335b7ed"},
        "run01_sp_data": {"path": "notes/rephase-1-reader-repair-20261223/real-prep-v5/run-reader-r2-01/SP-DATA.json", "bytes": 5895, "sha256": "dbac4df103705f46bacf8ffa9cded50d2121b20d5f0a76d6bec1c1e55df4ffc2"},
        "run01_run_evidence": {"path": "notes/rephase-1-reader-repair-20261223/real-prep-v5/run-reader-r2-01/run-evidence.json", "bytes": 13951, "sha256": "1d24da707a694f2c9186292ffe67c0280d4df93bdfd33beab038d8d90dc9f7f8", "status": "REAL_SURFACE_ONLY_FAILED"},
        "run01_sp_input": {"path": "notes/rephase-1-reader-integration-20261222/longform-input-r2.json", "bytes": R2_LONG_BYTES, "sha256": R2_LONG_SHA},
        "new_copy_surface": {"path": str(cp / SP_SURFACE_DEST), "rel": SP_SURFACE_DEST, "bytes": RUN01_SP_BYTES, "sha256": RUN01_SP_SHA, "mode": "0o644", "byte_identical_to_run01": True},
        "independent_sp_review": "notes/rephase-1-reader-repair-20261223/independent-sp-surface-review.md",
        "independent_post_review": "notes/rephase-1-reader-repair-20261223/independent-real-post-review.md",
        "link": "Retained SP surface is the independently verified run-reader-r2-01 SP output; not regenerated; SP will not run in W34-only correction.",
    }
    exp_diff = {
        "schema": "rephase-1-reader-weekly-correction-expected-w34-surface-diff-v1",
        "expected_output": expected["expected_surface"],
        "previous_output": expected["previous_surface"],
        "diff_count": 2,
        "diff_paths": expected["diff_paths"],
        "diffs": expected["diffs"],
        "precise_statement": "expected output differs from run01 W34 surface only by the two named text changes; no other derived field change required or observed in full JSON leaf diff",
    }
    write_json_x(PREP / "sp-provenance.json", provenance)
    write_json_x(PREP / "expected-w34-surface-diff.json", exp_diff)
    evidence = {
        "schema": "rephase-1-reader-weekly-correction-prepare-v1",
        "status": "PREPARE_PASS", "utc": utc(), "stamp": st,
        "source_author": str(AUTHOR), "v3_baseline_pins": bpins,
        "author_before_after": author_info, "author_unchanged": True,
        "copy_base": str(base), "candidate_work": str(cp),
        "copy_after": final, "r3": r3, "expected_surface_diff": expected,
        "sp_provenance": "notes/rephase-1-reader-repair-20261223/weekly-correction/sp-provenance.json",
        "old_files_unchanged": True, "old_pins": old_after,
        "no_writer_markers_execute": True,
    }
    write_json_x(PREP / "copy-evidence.json", evidence)
    ident = {
        "schema": "rephase-1-reader-weekly-correction-copy-v1",
        "stamp": st, "created_utc": utc(), "base": str(base), "candidate_work": str(cp),
        "source_author": str(AUTHOR), "v3_baseline": bpins,
        "copy_after": final, "r3": r3, "expected_surface": expected["expected_surface"],
        "expected_surface_diff_paths": EXPECTED_SURFACE_DIFF_PATHS,
        "expected_surface_previous": expected["previous_surface"],
        "sp_provenance_rel": "notes/rephase-1-reader-repair-20261223/weekly-correction/sp-provenance.json",
        "sp_provenance_sha256": s256_file(PREP / "sp-provenance.json"),
        "expected_diff_rel": "notes/rephase-1-reader-repair-20261223/weekly-correction/expected-w34-surface-diff.json",
        "expected_diff_sha256": s256_file(PREP / "expected-w34-surface-diff.json"),
        "copy_evidence_sha256": s256_file(PREP / "copy-evidence.json"),
    }
    write_json_x(PREP / "copy-identity.json", ident)
    print(json.dumps({"status": "PREPARE_PASS", "copy": str(cp), "stamp": st, "worktree": final["worktree"], "git": final["git"], "delta": final["delta_vs_v3_baseline"], "expected_surface": expected["expected_surface"], "r3": r3}, ensure_ascii=False, indent=2))
    return 0


def cmd_plan(args):
    plan_path = PREP / "plan.json"
    if plan_path.exists():
        raise PrepError("plan exists")
    ident, cp = load_reused_copy()
    bw, bg, bpins = load_v3_baseline()
    if ident["v3_baseline"] != bpins:
        raise PrepError("copy identity baseline pins mismatch")
    final = verify_new_copy(cp, bw, bg)
    exp = expected_surface()
    r3 = verify_r3()
    if s256_file(WS / REUSED_SP_PROVENANCE_REL) != ident["sp_provenance_sha256"] or s256_file(WS / REUSED_EXPECTED_DIFF_REL) != ident["expected_diff_sha256"]:
        raise PrepError("copy identity provenance/expected diff hash mismatch")
    if s256_file(WS / REUSED_COPY_EVIDENCE_REL) != ident["copy_evidence_sha256"]:
        raise PrepError("copy identity copy-evidence hash mismatch")
    ep = inspect_w34_entrypoint(cp, bw)
    argv = ["python3", "-m", "scripts.survey_weekly_semantic_publication_v2", "--repo-root", str(cp), "--state", str(cp / W34_STATE_REL), "--input", str(cp / W34_R3_DEST), "--materialize-surface-only"]
    env_template = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "HOME": "{run_scratch}/iso-home", "TMPDIR": "{run_scratch}/iso-tmp", "LANG": "C", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": PYTHONUSERBASE, "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"}
    plan = {
        "schema": "rephase-1-reader-weekly-correction-plan-v1",
        "created_utc": utc(), "status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION",
        "script_path": str(SCRIPT), "script_sha256": s256_file(SCRIPT),
        "copy_identity": ident, "copy_identity_sha256": REUSED_COPY_IDENTITY_SHA,
        "copy_identity_reused_from": REUSED_COPY_IDENTITY_REL,
        "copy_after": final, "r3": r3,
        "expected_output": exp["expected_surface"], "expected_previous_output": exp["previous_surface"],
        "expected_output_diff_paths": exp["diff_paths"], "expected_output_diff_count": 2,
        "expected_output_only_two_text_changes": True,
        "expected_diff_rel": REUSED_EXPECTED_DIFF_REL,
        "sp_retained_surface": {"path": SP_SURFACE_DEST, "bytes": RUN01_SP_BYTES, "sha256": RUN01_SP_SHA, "mode": "0o644", "byte_identical_to_run01": True, "provenance_rel": REUSED_SP_PROVENANCE_REL},
        "v5_supervision_reuse": {"path": V5_REL, "bytes": V5_BYTES, "sha256": V5_SHA, "function": "run_supervised", "load": "importlib after exact bytes/sha verification", "v5_execute_or_setup_used": False},
        "w34_only": True, "sp_writer_allowed": False,
        "command": {"argv": argv, "cwd": str(cp), "env_template": env_template, "child_umask": "0o002", "timeout_sec": TIMEOUT_SEC, "term_grace_sec": TERM_GRACE_SEC,
                    "marker": "run_dir/raw-marker-W34.json", "canonical_output": str(cp / W34_SURFACE_DEST), "canonical_output_rel": W34_SURFACE_DEST,
                    "expected_stdout_json_keys": ["issue_id", "status", "structured_surface", "surface_sha256"], "expected_status": "SURFACE_MATERIALIZED",
                    "expected_post_modes": {"file": "0o664", "dirs": "0o775", "child_umask": "0o002"}},
        "entrypoint": ep,
        "post_rules": {"new_files_exactly": [W34_SURFACE_DEST], "new_dirs_exactly": W34_NEW_DIRS, "all_other_files_identical_to_corrected_baseline": True, "git_strictly_unchanged_from_v3_baseline": True, "git_commands_or_index_refresh_allowed": False, "sp_retained_surface_must_remain_identical": True, "w34_output_exact_expected_bytes_sha": True},
        "failure_evidence": {"refusals": "weekly-correction-v2/refusals/refusal-<stage>-<stamp>.json", "run_files": ["raw-marker-W34.json", "W34-supervision.json", "W34.stdout.log", "W34.stderr.log", "W34-failure.json", "execute-failure.json", "run-evidence.json"], "no_retry_cleanup": True},
        "data_preflight": {"W34": "NOT_RUN_AT_PLAN_TIME"},
        "independent_confirmation": {"required_before_execute": True, "schema_version": CONFIRM_SCHEMA, "required_fields": {"verdict": "PASS", "independent_of_author_and_implementer": True, "plan_sha256": "<sha256 plan.json>", "script_sha256": s256_file(SCRIPT), "baseline_worktree_inventory_sha256": V3_BW_SHA, "baseline_git_inventory_sha256": V3_BG_SHA, "approved_routes": ["W34"]}, "status": "PENDING"},
        "boundary": "No execute/writer/markers; W34-only plan; SP retained surface static; no old file edits; no project imports/reconstruct Git/network/subagents.",
    }
    write_json_x(plan_path, plan)
    print(json.dumps({"status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION", "plan": str(plan_path), "plan_sha256": s256_file(plan_path), "script_sha256": s256_file(SCRIPT), "copy": str(cp)}, indent=2))
    return 0


def make_scratch(prefix):
    p = pathlib.Path("/tmp/opencode") / f"reader-weekly-correction-v2-{prefix}-{stamp()}"
    if p.exists():
        raise PrepError(f"scratch exists {p}")
    os.makedirs(p)
    for d in ("git-cwd", "iso-home", "iso-tmp"):
        os.mkdir(p / d)
    return p


def pypdf_visibility(scratch):
    for d in ("iso-home", "iso-tmp"):
        if not (scratch / d).is_dir():
            os.makedirs(scratch / d)
    env = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "HOME": str(scratch / "iso-home"), "TMPDIR": str(scratch / "iso-tmp"), "LANG": "C", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": PYTHONUSERBASE}
    code = "import json,sys,site,pypdf; print(json.dumps({'executable':sys.executable,'version':getattr(pypdf,'__version__',None),'file':getattr(pypdf,'__file__',None),'userbase':site.getuserbase()}))"
    r = subprocess.run(["python3", "-B", "-c", code], cwd=str(scratch), env=env, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise PrepError(f"pypdf probe failed {r.stderr[:200]}")
    info = json.loads(r.stdout.strip())
    if info.get("userbase") != PYTHONUSERBASE or not str(info.get("file", "")).startswith("/home/eariver/.local/") or not info.get("version"):
        raise PrepError(f"pypdf not visible {info}")
    return {"scratch": str(scratch), "env_subset": env, "probe": info, "visible": True, "product_imports": []}


def cmd_data_preflight(args):
    plan_path = pathlib.Path(args.plan) if args.plan else PREP / "plan.json"
    out_path = pathlib.Path(args.out) if args.out else PREP / "data-preflight-W34.json"
    if not plan_path.is_file() or plan_path.is_symlink() or out_path.exists() or out_path.resolve().parent != PREP.resolve():
        raise PrepError("plan missing or data preflight output invalid")
    plan = json.loads(plan_path.read_text())
    if plan.get("schema") != "rephase-1-reader-weekly-correction-plan-v1" or s256_file(SCRIPT) != plan["script_sha256"]:
        raise PrepError("plan schema/script mismatch")
    ident = plan["copy_identity"]
    reused_ident, cp = load_reused_copy()
    if reused_ident != ident or plan.get("copy_identity_sha256") != REUSED_COPY_IDENTITY_SHA or plan.get("copy_identity_reused_from") != REUSED_COPY_IDENTITY_REL:
        raise PrepError("plan reused copy identity mismatch")
    old = verify_old_pins()
    bw, bg, bpins = load_v3_baseline()
    if plan["copy_identity"]["v3_baseline"] != bpins:
        raise PrepError("plan baseline pins mismatch")
    final = verify_new_copy(cp, bw, bg)
    if final != plan["copy_after"]:
        raise PrepError("copy delta summary differs plan")
    r3 = verify_r3()
    exp = expected_surface()
    if exp["expected_surface"] != plan["expected_output"] or exp["diff_paths"] != plan["expected_output_diff_paths"] or exp["previous_surface"] != plan["expected_previous_output"]:
        raise PrepError("expected output/diff differs plan")
    ep = inspect_w34_entrypoint(cp, bw)
    if ep != plan["entrypoint"]:
        raise PrepError("W34 entrypoint source inspection differs plan")
    if s256_file(WS / REUSED_SP_PROVENANCE_REL) != ident["sp_provenance_sha256"] or s256_file(WS / REUSED_EXPECTED_DIFF_REL) != ident["expected_diff_sha256"]:
        raise PrepError("provenance/expected diff hash mismatch")
    if s256_file(WS / REUSED_COPY_EVIDENCE_REL) != ident["copy_evidence_sha256"]:
        raise PrepError("copy-evidence hash mismatch")
    v5 = load_v5_module()
    # verify planned command/env/modes/flags
    cmd = plan["command"]
    flags = [x for x in cmd["argv"] if x.startswith("--")]
    if sorted(flags) != sorted(["--repo-root", "--state", "--input", "--materialize-surface-only"]):
        raise PrepError("planned W34 flags mismatch")
    if cmd["argv"][:3] != ["python3", "-m", "scripts.survey_weekly_semantic_publication_v2"] or cmd["argv"][cmd["argv"].index("--state") + 1] != str(cp / W34_STATE_REL) or cmd["argv"][cmd["argv"].index("--input") + 1] != str(cp / W34_R3_DEST):
        raise PrepError("planned W34 argv mismatch")
    if cmd["env_template"].get("PYTHONUSERBASE") != PYTHONUSERBASE or cmd["env_template"].get("PYTHONDONTWRITEBYTECODE") != "1" or cmd["env_template"].get("GIT_NO_LAZY_FETCH") != "1":
        raise PrepError("planned W34 env mismatch")
    if cmd["timeout_sec"] != TIMEOUT_SEC or cmd["term_grace_sec"] != TERM_GRACE_SEC or cmd["child_umask"] != "0o002" or cmd["expected_post_modes"] != {"file": "0o664", "dirs": "0o775", "child_umask": "0o002"}:
        raise PrepError("planned W34 timeout/modes mismatch")
    if cmd["expected_stdout_json_keys"] != ["issue_id", "status", "structured_surface", "surface_sha256"] or cmd["expected_status"] != "SURFACE_MATERIALIZED":
        raise PrepError("planned W34 stdout contract mismatch")
    if plan["post_rules"]["git_commands_or_index_refresh_allowed"] is not False or plan["post_rules"]["new_files_exactly"] != [W34_SURFACE_DEST] or plan["post_rules"]["new_dirs_exactly"] != W34_NEW_DIRS:
        raise PrepError("planned post rules mismatch")
    if plan["w34_only"] is not True or plan["sp_writer_allowed"] is not False or plan["v5_supervision_reuse"]["sha256"] != V5_SHA:
        raise PrepError("plan W34-only/v5 reuse mismatch")
    scratch = make_scratch("data")
    pyp = pypdf_visibility(scratch)
    # ensure copy unchanged after read-only preflight
    after = verify_new_copy(cp, bw, bg)
    if after != final:
        raise PrepError("copy changed during data preflight")
    out = {
        "schema": "rephase-1-reader-weekly-correction-data-preflight-v1",
        "status": "DATA_PREFLIGHT_PASS", "utc": utc(),
        "plan_path": str(plan_path), "plan_sha256": s256_file(plan_path), "script_sha256": s256_file(SCRIPT),
        "copy": str(cp), "copy_identity_sha256": REUSED_COPY_IDENTITY_SHA, "copy_identity_reused_from": REUSED_COPY_IDENTITY_REL,
        "baseline_pins": bpins, "copy_after": final, "r3": r3,
        "expected_output": exp["expected_surface"], "previous_output": exp["previous_surface"],
        "expected_output_diff_paths": exp["diff_paths"], "expected_output_diff_count": 2,
        "expected_output_only_two_text_changes": True, "expected_output_diff_evidence": REUSED_EXPECTED_DIFF_REL,
        "w34_entrypoint": ep, "planned_command": cmd,
        "v5_supervision_reuse": {"path": V5_REL, "bytes": V5_BYTES, "sha256": V5_SHA, "function": "run_supervised", "callable": True, "v5_execute_or_setup_called": False},
        "sp_retained_surface": plan["sp_retained_surface"],
        "sp_provenance_sha256": s256_file(WS / REUSED_SP_PROVENANCE_REL),
        "pypdf_isolated_env": pyp, "old_files_unchanged": old,
        "no_w34_surface_or_publication_dirs": True, "no_sp_writer": True,
        "markers_created": [], "children_launched": [], "project_imports": [], "network": False, "reconstruct_git": False, "real_writer_executed": False,
        "scratch": str(scratch),
        "boundary": "W34-only plan/DATA preflight; no execute/writer/markers; SP surface retained static from run01; no old file edits.",
    }
    write_json_x(out_path, out)
    print(json.dumps({"status": "DATA_PREFLIGHT_PASS", "out": str(out_path), "copy": str(cp), "w34_only": True, "expected_output": exp["expected_surface"], "diff_count": 2, "v5_run_supervised_callable": True, "pypdf_visible": pyp["visible"], "markers_created": [], "children_launched": [], "real_writer_executed": False}, ensure_ascii=False, indent=2))
    return 0


def write_refusal_persistent(stage, exc, extra=None):
    d = PREP / "refusals"
    d.mkdir(parents=True, exist_ok=True)
    base = stamp()
    payload = {
        "schema": "rephase-1-reader-weekly-correction-refusal-v1",
        "utc": utc(),
        "stage": stage,
        "error": {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()},
        "extra": extra or {},
    }
    for i in range(1000):
        p = d / (f"refusal-{stage}-{base}.json" if i == 0 else f"refusal-{stage}-{base}-{i}.json")
        if p.exists():
            continue
        try:
            write_json_x(p, payload)
            return p
        except FileExistsError:
            continue
    raise PrepError("could not write unique refusal evidence")


def cmd_execute(args):
    # Guarded future W34-only execute; intentionally not run in this unit.
    plan_path = pathlib.Path(args.plan) if args.plan else PREP / "plan.json"
    conf_path, run_dir = pathlib.Path(args.confirmation), pathlib.Path(args.run_dir)
    scratch = pathlib.Path("/tmp/opencode") / f"reader-weekly-corr-v2-run-{run_dir.name[4:] if run_dir.name.startswith('run-') else run_dir.name}"
    run_dir_created = False
    pre_stage = "pre-run"
    try:
        if not plan_path.is_file() or not conf_path.is_file():
            raise PrepError("plan/confirmation missing")
        plan = json.loads(plan_path.read_text())
        if plan.get("schema") != "rephase-1-reader-weekly-correction-plan-v1" or s256_file(SCRIPT) != plan["script_sha256"]:
            raise PrepError("plan schema/script mismatch")
        conf = json.loads(conf_path.read_text())
        required = {"schema_version": CONFIRM_SCHEMA, "verdict": "PASS", "independent_of_author_and_implementer": True, "plan_sha256": s256_file(plan_path), "script_sha256": plan["script_sha256"], "baseline_worktree_inventory_sha256": V3_BW_SHA, "baseline_git_inventory_sha256": V3_BG_SHA, "approved_routes": ["W34"]}
        for k, v in required.items():
            if conf.get(k) != v:
                raise PrepError(f"confirmation mismatch {k}")
        if not str(conf.get("confirmed_utc", "")).endswith("Z"):
            raise PrepError("confirmation timestamp invalid")
        pre_stage = "reused-copy"
        ident, cp = load_reused_copy()
        if ident != plan["copy_identity"] or plan.get("copy_identity_sha256") != REUSED_COPY_IDENTITY_SHA or plan.get("copy_identity_reused_from") != REUSED_COPY_IDENTITY_REL:
            raise PrepError("reused copy identity differs plan")
        bw, bg, bpins = load_v3_baseline()
        if plan["copy_identity"]["v3_baseline"] != bpins:
            raise PrepError("plan baseline pins mismatch")
        final = verify_new_copy(cp, bw, bg)
        if final != plan["copy_after"] or inspect_w34_entrypoint(cp, bw) != plan["entrypoint"]:
            raise PrepError("preflight baseline/entrypoint mismatch")
        pre_stage = "run-paths"
        if not run_dir.name.startswith("run-") or run_dir.exists() or run_dir.parent.resolve() != PREP.resolve() or pathlib.Path(os.path.realpath(run_dir)).as_posix() != str(run_dir.parent.resolve() / run_dir.name):
            raise PrepError("run_dir must be fresh run-* child of weekly-correction-v2")
        for forbidden in (cp, AUTHOR, cp / ".git", AUTHOR / ".git", WS / ".git"):
            if os.path.realpath(run_dir) == os.path.realpath(forbidden) or os.path.realpath(run_dir).startswith(os.path.realpath(forbidden) + os.sep):
                raise PrepError("run_dir inside forbidden path")
        if scratch.exists() or scratch.is_symlink():
            raise PrepError("run scratch exists/alias")
        for forbidden in (cp, AUTHOR, cp / ".git", AUTHOR / ".git", WS / ".git"):
            if os.path.realpath(scratch) == os.path.realpath(forbidden) or os.path.realpath(scratch).startswith(os.path.realpath(forbidden) + os.sep):
                raise PrepError("scratch inside forbidden path")
        pre_stage = "v5-load"
        v5 = load_v5_module()
        pre_stage = "run-paths-create"
        os.makedirs(scratch)
        for d in ("git-cwd", "iso-home", "iso-tmp"):
            os.mkdir(scratch / d)
        run_dir.mkdir(parents=False, exist_ok=False)
        run_dir_created = True
        os.umask(CHILD_UMASK)
        summary = {"schema": "rephase-1-reader-weekly-correction-run-v1", "status": "RUNNING", "plan_sha256": s256_file(plan_path), "confirmation_sha256": s256_file(conf_path), "run_dir": str(run_dir), "scratch": str(scratch), "w34_only": True}
    except BaseException as exc:
        if run_dir_created:
            rec = {"status": "REAL_SURFACE_ONLY_FAILED", "stage": "run-setup", "utc": utc(), "error": {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}}
            fp = run_dir / "execute-failure.json"
            if not fp.exists():
                write_json_x(fp, rec)
            ep = run_dir / "run-evidence.json"
            if not ep.exists():
                write_json_x(ep, {"schema": "rephase-1-reader-weekly-correction-run-v1", "status": "REAL_SURFACE_ONLY_FAILED", "failure_stage": "run-setup", "failure_file": str(fp), "failure": rec["error"], "run_dir": str(run_dir), "scratch": str(scratch), "w34_only": True})
            return 1
        write_refusal_persistent(pre_stage, exc, {"requested_run_dir": str(run_dir), "requested_scratch": str(scratch), "plan_path": str(plan_path), "confirmation_path": str(conf_path)})
        raise

    def fail(stage, exc):
        rec = {"status": "REAL_SURFACE_ONLY_FAILED", "stage": stage, "utc": utc(), "error": {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}}
        fname = "W34-failure.json" if stage == "W34" else "execute-failure.json"
        fp = run_dir / fname
        if not fp.exists():
            write_json_x(fp, rec)
        summary.update({"status": "REAL_SURFACE_ONLY_FAILED", "failure_stage": stage, "failure_file": str(fp), "failure": rec["error"]})
        ep = run_dir / "run-evidence.json"
        if not ep.exists():
            write_json_x(ep, summary)
        return 1

    try:
        try:
            m = run_dir / "raw-marker-W34.json"
            write_json_x(m, {"route": "W34", "created_utc": utc(), "plan_sha256": summary["plan_sha256"], "argv": plan["command"]["argv"]})
            summary["marker"] = {"path": str(m), "sha256": s256_file(m)}
            pre = walk_tree(cp)
            pre_g = walk_tree(cp / ".git", skip_root_git=False)
            cmd = plan["command"]
            env = {k: (v.replace("{run_scratch}", str(scratch)) if isinstance(v, str) else v) for k, v in cmd["env_template"].items()}
            summary["supervision_record"] = str(run_dir / "W34-supervision.json")
            child = v5.run_supervised(cmd["argv"], pathlib.Path(cmd["cwd"]), env, run_dir / "W34.stdout.log", run_dir / "W34.stderr.log", run_dir / "W34-supervision.json", cmd["timeout_sec"], cmd["term_grace_sec"])
            summary["child"] = child
            if not isinstance(child, dict) or child.get("returncode") != 0 or child.get("timed_out") or not child.get("leader_reaped") or child.get("group_gone_after_reap") is not True or child.get("group_cleanup_failed") or child.get("exception") or child.get("residual_members_at_normal_exit"):
                raise PrepError(f"W34 child failed/timed_out/residual rc={child.get('returncode') if isinstance(child, dict) else 'non-dict'}")
            sup_path = run_dir / "W34-supervision.json"
            if not sup_path.is_file() or json.loads(sup_path.read_text()) != child:
                raise PrepError("W34 supervision record missing or differs returned record")
            stdout = json.loads((run_dir / "W34.stdout.log").read_text())
            if not isinstance(stdout, dict) or set(stdout) != {"issue_id", "status", "structured_surface", "surface_sha256"} or stdout.get("status") != "SURFACE_MATERIALIZED" or stdout.get("issue_id") != "2026-W34" or stdout.get("structured_surface") != W34_SURFACE_DEST or stdout.get("surface_sha256") != EXPECTED_SURFACE_SHA:
                raise PrepError("W34 stdout contract mismatch")
            post = walk_tree(cp)
            post_g = walk_tree(cp / ".git", skip_root_git=False)
            new_files = sorted(set(post["files"]) - set(pre["files"]))
            gone = sorted(set(pre["files"]) - set(post["files"]))
            changed = sorted(r for r in set(pre["files"]) & set(post["files"]) if pre["files"][r] != post["files"][r])
            new_dirs = sorted(set(post["dirs"]) - set(pre["dirs"]))
            if new_files != [W34_SURFACE_DEST] or gone or changed or new_dirs != sorted(W34_NEW_DIRS):
                raise PrepError(f"W34 post delta mismatch files={new_files} dirs={new_dirs} gone={gone[:3]} changed={changed[:3]}")
            if post["files"][W34_SURFACE_DEST] != {"bytes": EXPECTED_SURFACE_BYTES, "sha256": EXPECTED_SURFACE_SHA, "mode": "0o664", "nlink": 1}:
                raise PrepError("W34 expected output identity/mode mismatch")
            for d in W34_NEW_DIRS:
                if post["nodes"].get(d, {}).get("kind") != "dir" or post["nodes"].get(d, {}).get("mode") != "0o775":
                    raise PrepError(f"W34 new dir mode/type mismatch {d}")
            for rel in pre["files"]:
                if post["files"][rel] != pre["files"][rel] or post["nodes"].get(rel) != pre["nodes"].get(rel):
                    raise PrepError(f"W34 pre-existing changed {rel}")
            if post_g["files"] != bg["files"] or post_g["dirs"] != bg["dirs"] or post_g["inventory_sha256"] != bg["inventory_sha256"]:
                raise PrepError("W34 .git changed from strict v3 baseline")
            summary.update({"status": "REAL_SURFACE_ONLY_PASS_W34", "finished_utc": utc(), "stdout_json": stdout, "output": {"path": W34_SURFACE_DEST, "bytes": EXPECTED_SURFACE_BYTES, "sha256": EXPECTED_SURFACE_SHA, "mode": "0o664"}, "post": {"count": post["count"], "dirs": post["dir_count"], "total_bytes": post["total_bytes"], "inventory_sha256": post["inventory_sha256"]}, "git_unchanged": True, "sp_surface_unchanged": True, "expected_two_text_changes_match": True})
        except BaseException as exc:
            return fail("W34", exc)
        write_json_x(run_dir / "run-evidence.json", summary)
        print(json.dumps({"status": summary["status"], "run_evidence": str(run_dir / "run-evidence.json"), "output": summary["output"]}, indent=2))
        return 0
    except BaseException as exc:
        return fail("execute", exc)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    p = sub.add_parser("data-preflight")
    p.add_argument("--plan", default=None)
    p.add_argument("--out", default=None)
    p = sub.add_parser("execute")
    p.add_argument("--plan", default=None)
    p.add_argument("--confirmation", required=True)
    p.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    return {"plan": cmd_plan, "data-preflight": cmd_data_preflight, "execute": cmd_execute}[args.cmd](args)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except PrepError as exc:
        print(json.dumps({"status": "STOP", "error": str(exc), "utc": utc()}, indent=2), file=sys.stderr)
        raise SystemExit(1)
