#!/usr/bin/env python3
"""Prepare the isolated operational copy for generated reader surface-only runs.

Stdlib-only preparation code. It performs no project imports, no network,
no subagents and no reconstruct-workspace Git operations. It copies the
authorised isolated author copy byte-exactly (including .git), verifies the
copied tree against the frozen pins, places the two exact R2 inputs under the
edition-local execution/reader-repair directories, and emits machine evidence
under notes/rephase-1-reader-repair-20261223/real-prep/.

Run exactly once. If setup fails, do not retry or reseal.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import pathlib
import platform
import stat
import subprocess
import sys
import time
import traceback

SCRIPT_PATH = pathlib.Path(__file__).resolve()
WORKSPACE = SCRIPT_PATH.parents[4]
REAL_PREP = WORKSPACE / "notes/rephase-1-reader-repair-20261223/real-prep"

SOURCE_REL = ".rephase-1-editorial-runtime/reader-repair-20261223T135441Z/candidate-work"
EXPECTED_HEAD = "0ba0018d250c464823e4b35280742c005d290dfb"
EXPECTED_PARENT = "4daf304f6e5f9682b4cb1724c3be313bc3202336"
EXPECTED_TREE = "2be0686eccb2d5371c8b6727096a4f9ad922e4b4"
EXPECTED_PARENT_TREE = "8166e6ca9ea638302a6a4b3b657fefa2429ccd73"

COMMIT_APPROVAL_RESULT = "004269fbf09510942c0c510ed467c3af1b6651d8"
COMMIT_REVIEWED_SNAPSHOT = "2454e54e82d438d1398c863bfd9dd6e7bccd134a"
COMMIT_BASE_RETENTION = "deaa75b0e10189334eb30583b5fcc3878ff3b701"
COMMIT_RECOVERY = "b40de600e9ed1f80cb278213ccf17aa5f3cd9de3"

EXPECTED_REFS = {
    "refs/heads/codex/rephase-candidate-recovery": COMMIT_RECOVERY,
    "refs/heads/special/efficient-llm-2026-work": COMMIT_APPROVAL_RESULT,
    "refs/heads/weekly/2026-W34-v2-work": COMMIT_APPROVAL_RESULT,
    "refs/remotes/origin/special/efficient-llm-2026-work": COMMIT_APPROVAL_RESULT,
    "refs/remotes/origin/weekly/2026-W34-v2-work": COMMIT_APPROVAL_RESULT,
}

EXPECTED782_REL = "notes/rephase-1-reader-repair-20261223/source-epoch/expected782.json"
EXPECTED782_BYTES = 196567
EXPECTED782_SHA = "23afb2afaefea1dc5aa9b6607659a1548f0f05b8f32919e48a0d227c1902195f"
OLD777_REL = "notes/rephase-1-draft-basis-scaling-repair-20261206/source-epoch-20261213T170522Z/expected777-manifest.json"
OLD777_BYTES = 195378
OLD777_SHA = "873b84aa3965fee4f60ea4d84fec0c62a1a39f07684a418db6af092a8d9090c5"
POST_INV_REL = "notes/rephase-1-draft-basis-scaling-repair-20261206/stage-advance-preparation-20261220T163700Z/raw-advance-SP/post-inventory.json"
POST_INV_BYTES = 3246789
POST_INV_SHA = "619648ea08a5b34bf6944f5a8a2cba01f8ccdde2f45900650a8ad70d50f26a16"
GIT_ONLY_REL = ".rephase-1-editorial-runtime/draft-basis-scaling-real-20261213T172251Z/candidate-work/review-data-retained/git-only-retained-inventory-20261204T013614Z.json"
GIT_ONLY_BYTES = 12008
GIT_ONLY_SHA = "e97f2b83a92b144e9564f4ac31b0c1774e731773f4dabdba4fb7de0e2d02d755"

WEEKLY_R2_REL = "notes/rephase-1-reader-integration-20261222/weekly-input-r2.json"
WEEKLY_R2_BYTES = 103295
WEEKLY_R2_SHA = "f3fe96fea26d0786c7dd262654674dcb4a601db9d7cdc25167e39880c4e735fb"
LONGFORM_R2_REL = "notes/rephase-1-reader-integration-20261222/longform-input-r2.json"
LONGFORM_R2_BYTES = 223592
LONGFORM_R2_SHA = "0947cf7ede5b067d9e74e1ad54e3e6b819564ed26b1041862451f48b54f95af8"

INDEPENDENT_DOCUMENTARY_BINDING_REL = "notes/rephase-1-reader-integration-20261222/independent-documentary-binding-machine.json"
INDEPENDENT_RECHECK_REL = "notes/rephase-1-reader-integration-20261222/independent-integration-review-recheck-machine.json"

CONFIG_SHA = "596bc2efcb8aad77e29cae72fcff2095e05bed0b857270262b5f7a5d24f12607"
CONFIG_WORKTREE_SHA = "bfefdfeb2bf56f4a5282c172fe3a69b4075e13fe3bf3cd54f6611bafa461c276"
EXPECTED_HOOKS = [
    "applypatch-msg.sample",
    "commit-msg.sample",
    "fsmonitor-watchman.sample",
    "post-update.sample",
    "pre-applypatch.sample",
    "pre-commit.sample",
    "pre-merge-commit.sample",
    "pre-push.sample",
    "pre-rebase.sample",
    "pre-receive.sample",
    "prepare-commit-msg.sample",
    "push-to-checkout.sample",
    "sendemail-validate.sample",
    "update.sample",
]
EXPECTED_SHALLOW = "774dd39a951c9ac3818e83dfffd4c7666efb0a20"

KEY_WORKING_PINS = {
    "sources/2026-W34/production-state.json": {
        "bytes": 5467,
        "sha256": "9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab",
        "mode": "0o664",
    },
    "sources/SP-efficient-llm-2026/production-state.json": {
        "bytes": 5623,
        "sha256": "6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed",
        "mode": "0o664",
    },
    "sources/2026-W34/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json": {
        "bytes": 6784,
        "sha256": "a7c9b63170e97226b02206e97f264f6e46c718cbdf3c37a7c9ab22f5c5d85d04",
        "mode": "0o664",
    },
    "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json": {
        "bytes": 8859,
        "sha256": "90f10ffab9843d4c8f970ee2f5586282bb34cfaef96ea141c53b37ff1844961c",
        "mode": "0o664",
    },
    "sources/2026-W34/gates/architecture-approval.json": {
        "bytes": 674,
        "sha256": "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065",
        "mode": "0o664",
    },
    "sources/SP-efficient-llm-2026/gates/architecture-approval.json": {
        "bytes": 700,
        "sha256": "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54",
        "mode": "0o664",
    },
    "review-data-retained/human-decisions/architecture-approval-20261205.md": {
        "bytes": 2037,
        "sha256": "be9672a2b1e6a2ecce10e17fa3f5a9f891bd97d69e76ec0e49ba2170d8ac9423",
        "mode": "0o664",
    },
}

INPUTS = [
    {
        "issue_id": "2026-W34",
        "route": "weekly",
        "source_rel": WEEKLY_R2_REL,
        "dest_rel": "sources/2026-W34/execution/reader-repair/weekly-input-r2.json",
        "bytes": WEEKLY_R2_BYTES,
        "sha256": WEEKLY_R2_SHA,
    },
    {
        "issue_id": "SP-efficient-llm-2026",
        "route": "longform",
        "source_rel": LONGFORM_R2_REL,
        "dest_rel": "sources/SP-efficient-llm-2026/execution/reader-repair/longform-input-r2.json",
        "bytes": LONGFORM_R2_BYTES,
        "sha256": LONGFORM_R2_SHA,
    },
]

CANONICAL_OUTPUTS = {
    "2026-W34": "sources/2026-W34/publication/v2/reader-surface-input-v2.json",
    "SP-efficient-llm-2026": "sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json",
}
STATE_PATHS = {
    "2026-W34": "sources/2026-W34/production-state.json",
    "SP-efficient-llm-2026": "sources/SP-efficient-llm-2026/production-state.json",
}
PROFILE_PATHS = {
    "2026-W34": "sources/2026-W34/production-profile.json",
    "SP-efficient-llm-2026": "sources/SP-efficient-llm-2026/production-profile.json",
}


class SetupError(RuntimeError):
    pass


def utcnow() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def stamp_utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def mode_str(st_mode: int) -> str:
    return oct(stat.S_IMODE(st_mode))


def canonical_inventory_digest(files: dict) -> str:
    payload = json.dumps(files, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return sha256_bytes(payload)


def walk_inventory(root: pathlib.Path, *, skip_root_git: bool) -> dict:
    root = pathlib.Path(root)
    if root.is_symlink() or not root.is_dir():
        raise SetupError(f"inventory root missing, aliased or not a directory: {root}")
    files: dict = {}
    dirs: list = []
    nodes: dict = {}
    symlinks: list = []
    nonregular: list = []
    total_bytes = 0

    def rec(dir_path: pathlib.Path, rel_prefix: str) -> None:
        nonlocal total_bytes
        entries = sorted(os.scandir(dir_path), key=lambda e: e.name)
        for entry in entries:
            rel = entry.name if not rel_prefix else rel_prefix + "/" + entry.name
            if skip_root_git and not rel_prefix and entry.name == ".git":
                continue
            st = entry.stat(follow_symlinks=False)
            if stat.S_ISLNK(st.st_mode):
                symlinks.append(rel)
                continue
            nodes[rel] = {
                "dev": int(st.st_dev),
                "ino": int(st.st_ino),
                "nlink": int(st.st_nlink),
                "kind": "dir" if stat.S_ISDIR(st.st_mode) else ("file" if stat.S_ISREG(st.st_mode) else "other"),
            }
            if stat.S_ISDIR(st.st_mode):
                dirs.append(rel)
                rec(pathlib.Path(entry.path), rel)
            elif stat.S_ISREG(st.st_mode):
                p = pathlib.Path(entry.path)
                size = int(st.st_size)
                files[rel] = {
                    "bytes": size,
                    "sha256": sha256_file(p),
                    "mode": mode_str(st.st_mode),
                    "nlink": int(st.st_nlink),
                }
                total_bytes += size
            else:
                nonregular.append(rel)

    rec(root, "")
    if symlinks or nonregular:
        raise SetupError(f"inventory encountered symlinks={symlinks[:10]} nonregular={nonregular[:10]}")
    return {
        "root": str(root),
        "files": files,
        "dirs": sorted(dirs),
        "nodes": nodes,
        "count": len(files),
        "dir_count": len(dirs),
        "total_bytes": total_bytes,
        "inventory_sha256": canonical_inventory_digest(files),
    }


def nodes_digest(nodes: dict) -> str:
    payload = json.dumps(nodes, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha256_bytes(payload)


def inode_set(nodes: dict) -> set:
    return {(v["dev"], v["ino"]) for v in nodes.values()}


def stat_snapshot_for_preservation(root: pathlib.Path, *, skip_root_git: bool) -> dict:
    """Contains mtime_ns as well as inode so preservation is observable."""
    root = pathlib.Path(root)
    snap = {}

    def rec(dir_path: pathlib.Path, rel_prefix: str) -> None:
        for entry in sorted(os.scandir(dir_path), key=lambda e: e.name):
            rel = entry.name if not rel_prefix else rel_prefix + "/" + entry.name
            if skip_root_git and not rel_prefix and entry.name == ".git":
                continue
            st = entry.stat(follow_symlinks=False)
            if stat.S_ISLNK(st.st_mode):
                raise SetupError(f"symlink in snapshot: {rel}")
            snap[rel] = {
                "dev": int(st.st_dev),
                "ino": int(st.st_ino),
                "nlink": int(st.st_nlink),
                "mtime_ns": int(st.st_mtime_ns),
                "mode": mode_str(st.st_mode),
                "kind": "dir" if stat.S_ISDIR(st.st_mode) else ("file" if stat.S_ISREG(st.st_mode) else "other"),
            }
            if stat.S_ISDIR(st.st_mode):
                rec(pathlib.Path(entry.path), rel)

    rec(root, "")
    return snap


def read_pinned(path: pathlib.Path, expected_bytes: int, expected_sha: str, label: str) -> bytes:
    if not path.is_file() or path.is_symlink():
        raise SetupError(f"{label} missing or aliased: {path}")
    data = path.read_bytes()
    if len(data) != expected_bytes:
        raise SetupError(f"{label} bytes mismatch: {len(data)} != {expected_bytes}")
    actual_sha = sha256_bytes(data)
    if actual_sha != expected_sha:
        raise SetupError(f"{label} sha256 mismatch: {actual_sha} != {expected_sha}")
    return data


def load_json_pinned(path: pathlib.Path, expected_bytes: int, expected_sha: str, label: str):
    data = read_pinned(path, expected_bytes, expected_sha, label)
    try:
        return json.loads(data.decode("utf-8"))
    except Exception as exc:
        raise SetupError(f"{label} JSON parse failed: {exc}") from exc


def parse_expected782() -> dict:
    manifest = load_json_pinned(WORKSPACE / EXPECTED782_REL, EXPECTED782_BYTES, EXPECTED782_SHA, "expected782")
    if manifest.get("intended_files") != 782 or len(manifest.get("files", {})) != 782:
        raise SetupError("expected782 structure/count mismatch")
    return manifest


def parse_inputs_and_inventories():
    old777 = load_json_pinned(WORKSPACE / OLD777_REL, OLD777_BYTES, OLD777_SHA, "expected777")
    if len(old777.get("files", {})) != 777:
        raise SetupError("expected777 count mismatch")
    post_inv = load_json_pinned(WORKSPACE / POST_INV_REL, POST_INV_BYTES, POST_INV_SHA, "post-inventory")
    if len(post_inv) != 12354:
        raise SetupError(f"post-inventory count mismatch: {len(post_inv)}")
    git_only = load_json_pinned(WORKSPACE / GIT_ONLY_REL, GIT_ONLY_BYTES, GIT_ONLY_SHA, "git-only inventory")
    if git_only.get("count") != 45 or len(git_only.get("files", [])) != 45 or git_only.get("distinct_oids") != 23:
        raise SetupError("git-only inventory structure/count mismatch")
    git_only_paths = [row["path"] for row in git_only["files"]]
    if len(set(git_only_paths)) != 45:
        raise SetupError("git-only inventory paths not unique")
    return old777, post_inv, git_only, git_only_paths


def verify_expected_source(copy_root: pathlib.Path, work_files: dict, expected782: dict, label: str) -> dict:
    mismatches = []
    missing = []
    ok = 0
    for rel, row in expected782["files"].items():
        actual = work_files.get(rel)
        if actual is None:
            missing.append(rel)
            continue
        if actual["bytes"] != row["bytes"]:
            mismatches.append({"path": rel, "field": "bytes", "actual": actual["bytes"], "expected": row["bytes"]})
        if actual["sha256"] != row["sha256"]:
            mismatches.append({"path": rel, "field": "sha256", "actual": actual["sha256"], "expected": row["sha256"]})
        if actual["mode"] != row["physical_mode"]:
            mismatches.append({"path": rel, "field": "mode", "actual": actual["mode"], "expected": row["physical_mode"]})
        if not any(m["path"] == rel for m in mismatches):
            ok += 1
    if missing or mismatches or ok != 782:
        raise SetupError(f"{label}: expected782 check failed missing={missing[:5]} mismatches={mismatches[:5]} ok={ok}")
    return {
        "intended_files": 782,
        "present": 782,
        "ok": 782,
        "mismatches": [],
        "working_mode_git_not_checked_here": True,
    }


def verify_non_source(
    copy_root: pathlib.Path,
    work_files: dict,
    expected782: dict,
    old777: dict,
    post_inv: dict,
    label: str,
    *,
    excluded_paths=(),
) -> dict:
    source_paths = set(expected782["files"]) | set(excluded_paths)
    non_source_paths = set(work_files) - source_paths
    expected_non_source = set(post_inv) - set(old777["files"])
    if len(expected_non_source) != 11577:
        raise SetupError(f"{label}: expected_non_source count {len(expected_non_source)}")
    if len(non_source_paths) != 11577:
        raise SetupError(f"{label}: actual non-source count {len(non_source_paths)} (total {len(work_files)})")
    missing = sorted(expected_non_source - non_source_paths)
    extra = sorted(non_source_paths - expected_non_source)
    if missing or extra:
        raise SetupError(f"{label}: non-source set mismatch missing={missing[:5]} extra={extra[:5]}")
    mismatches = []
    for rel in sorted(non_source_paths):
        actual = work_files[rel]
        expected = post_inv[rel]
        if actual["sha256"] != expected["sha256"]:
            mismatches.append({"path": rel, "field": "sha256", "actual": actual["sha256"], "expected": expected["sha256"]})
        if actual["mode"] != expected["phys"]:
            mismatches.append({"path": rel, "field": "mode", "actual": actual["mode"], "expected": expected["phys"]})
    if mismatches:
        raise SetupError(f"{label}: non-source mismatches {mismatches[:5]}")
    key_pins = {}
    for rel, pin in KEY_WORKING_PINS.items():
        actual = work_files.get(rel)
        if actual is None:
            raise SetupError(f"{label}: key working pin missing {rel}")
        match = (
            actual["bytes"] == pin["bytes"]
            and actual["sha256"] == pin["sha256"]
            and actual["mode"] == pin["mode"]
        )
        if not match:
            raise SetupError(f"{label}: key working pin mismatch {rel}: {actual} vs {pin}")
        key_pins[rel] = {"actual": actual, "pin": pin, "match": True}
    return {
        "count": 11577,
        "missing": [],
        "extra": [],
        "sha256_or_mode_mismatches": [],
        "source_paths_excluded": 782,
        "old777_paths_in_inventory_excluded": 777,
        "key_working_pins": key_pins,
    }


def verify_git_only_absent(copy_root: pathlib.Path, work_files: dict, expected782: dict, post_inv: dict, git_only_paths: list, label: str) -> dict:
    present = []
    in_inv = []
    in_expected = []
    for rel in git_only_paths:
        if os.path.lexists(copy_root / rel):
            present.append(rel)
        if rel in work_files:
            in_inv.append(rel)
        if rel in expected782["files"] or rel in post_inv:
            in_expected.append(rel)
    if present or in_inv or in_expected:
        raise SetupError(f"{label}: git-only check failed present={present[:5]} in_inv={in_inv[:5]} in_expected={in_expected[:5]}")
    return {
        "declared_count": 45,
        "unique_paths": 45,
        "distinct_oids": 23,
        "absent_on_disk": 45,
        "present_on_disk": 0,
        "in_post_inventory": 0,
        "in_expected782": 0,
        "paths": git_only_paths,
    }


def verify_no_reader_outputs(copy_root: pathlib.Path, work_files: dict, label: str) -> dict:
    for issue, rel in CANONICAL_OUTPUTS.items():
        if (copy_root / rel).exists() or os.path.lexists(copy_root / rel):
            raise SetupError(f"{label}: canonical surface already exists {rel}")
        pubdir = copy_root / f"sources/{issue}/publication"
        if pubdir.exists() or os.path.lexists(pubdir):
            raise SetupError(f"{label}: publication directory already exists for {issue}")
    surface_named = sorted(rel for rel in work_files if rel.rsplit("/", 1)[-1] == "reader-surface-input-v2.json")
    if surface_named:
        raise SetupError(f"{label}: reader-surface-input-v2.json unexpectedly present: {surface_named[:5]}")
    return {
        "canonical_surface_absent": True,
        "edition_publication_dirs_absent": True,
        "surface_basename_hits_in_worktree": [],
    }


def verify_inputs_absent(copy_root: pathlib.Path, label: str) -> dict:
    status = {}
    for item in INPUTS:
        dest = copy_root / item["dest_rel"]
        parent = dest.parent
        if parent.exists() or os.path.lexists(parent):
            raise SetupError(f"{label}: input directory already exists: {parent}")
        if dest.exists() or os.path.lexists(dest):
            raise SetupError(f"{label}: input destination already exists: {dest}")
        status[item["issue_id"]] = {"parent_absent": True, "dest_absent": True}
    return status


def verify_independent_binding_pins() -> dict:
    binding = load_json_pinned(
        WORKSPACE / INDEPENDENT_DOCUMENTARY_BINDING_REL,
        (WORKSPACE / INDEPENDENT_DOCUMENTARY_BINDING_REL).stat().st_size,
        sha256_file(WORKSPACE / INDEPENDENT_DOCUMENTARY_BINDING_REL),
        "independent documentary binding machine",
    )
    recheck = load_json_pinned(
        WORKSPACE / INDEPENDENT_RECHECK_REL,
        (WORKSPACE / INDEPENDENT_RECHECK_REL).stat().st_size,
        sha256_file(WORKSPACE / INDEPENDENT_RECHECK_REL),
        "independent integration recheck machine",
    )
    doc_pins = binding.get("checks", {}).get("hashes_and_preservation", {})
    if doc_pins.get("weekly_input_r2_sha256") != WEEKLY_R2_SHA:
        raise SetupError("independent binding weekly R2 hash mismatch")
    if doc_pins.get("longform_input_r2_sha256") != LONGFORM_R2_SHA:
        raise SetupError("independent binding longform R2 hash mismatch")
    recheck_pins = recheck.get("pins", {})
    if recheck_pins.get("notes/rephase-1-reader-integration-20261222/weekly-input-r2.json", {}).get("sha256") != WEEKLY_R2_SHA:
        raise SetupError("independent recheck weekly R2 hash mismatch")
    if recheck_pins.get("notes/rephase-1-reader-integration-20261222/longform-input-r2.json", {}).get("sha256") != LONGFORM_R2_SHA:
        raise SetupError("independent recheck longform R2 hash mismatch")
    return {
        "documentary_binding_machine": {
            "path": INDEPENDENT_DOCUMENTARY_BINDING_REL,
            "bytes": (WORKSPACE / INDEPENDENT_DOCUMENTARY_BINDING_REL).stat().st_size,
            "sha256": sha256_file(WORKSPACE / INDEPENDENT_DOCUMENTARY_BINDING_REL),
            "weekly_input_r2_sha256": doc_pins.get("weekly_input_r2_sha256"),
            "longform_input_r2_sha256": doc_pins.get("longform_input_r2_sha256"),
        },
        "integration_recheck_machine": {
            "path": INDEPENDENT_RECHECK_REL,
            "bytes": (WORKSPACE / INDEPENDENT_RECHECK_REL).stat().st_size,
            "sha256": sha256_file(WORKSPACE / INDEPENDENT_RECHECK_REL),
            "weekly_pin_sha256": recheck_pins["notes/rephase-1-reader-integration-20261222/weekly-input-r2.json"]["sha256"],
            "longform_pin_sha256": recheck_pins["notes/rephase-1-reader-integration-20261222/longform-input-r2.json"]["sha256"],
        },
        "match": True,
    }


def verify_git_independence(copy_root: pathlib.Path, source_root: pathlib.Path) -> dict:
    git_dir = copy_root / ".git"
    if git_dir.is_symlink() or not git_dir.is_dir():
        raise SetupError(f"copy .git is missing, symlink, or not a directory: {git_dir}")
    ws_git = WORKSPACE / ".git"
    real_git = os.path.realpath(git_dir)
    real_ws_git = os.path.realpath(ws_git)
    real_source_git = os.path.realpath(source_root / ".git")
    if real_git != str(git_dir.resolve()):
        raise SetupError("copy .git realpath differs")
    if real_git == real_ws_git or real_git.startswith(real_ws_git + os.sep):
        raise SetupError("copy .git overlaps reconstruct workspace .git")
    if real_git == real_source_git:
        raise SetupError("copy .git equals source .git")
    if (git_dir / "commondir").exists() or os.path.lexists(git_dir / "commondir"):
        raise SetupError("copy .git has commondir")
    if (git_dir / "objects/info/alternates").exists() or os.path.lexists(git_dir / "objects/info/alternates"):
        raise SetupError("copy .git has alternates")
    config_bytes = (git_dir / "config").read_bytes()
    config_wt_bytes = (git_dir / "config.worktree").read_bytes()
    if sha256_bytes(config_bytes) != CONFIG_SHA:
        raise SetupError("copy .git/config hash differs from pinned config")
    if sha256_bytes(config_wt_bytes) != CONFIG_WORKTREE_SHA:
        raise SetupError("copy .git/config.worktree hash differs from pinned config")
    if config_bytes != (source_root / ".git/config").read_bytes():
        raise SetupError("copy config differs from source config")
    if config_wt_bytes != (source_root / ".git/config.worktree").read_bytes():
        raise SetupError("copy config.worktree differs from source config.worktree")
    hook_names = sorted(os.listdir(git_dir / "hooks"))
    if hook_names != EXPECTED_HOOKS:
        raise SetupError(f"copy hooks differ from sample-only expected set: {hook_names}")
    shallow = (git_dir / "shallow").read_text(encoding="utf-8")
    if shallow.strip() != EXPECTED_SHALLOW:
        raise SetupError(f"copy shallow unexpected: {shallow!r}")
    head_raw = (git_dir / "HEAD").read_text(encoding="utf-8")
    if head_raw != EXPECTED_HEAD + "\n":
        raise SetupError(f"copy .git/HEAD raw mismatch: {head_raw!r}")
    if (git_dir / "index.lock").exists():
        raise SetupError("copy .git/index.lock unexpectedly present")
    return {
        "git_dir": str(git_dir),
        "git_dir_realpath": real_git,
        "workspace_git_realpath": real_ws_git,
        "source_git_realpath": real_source_git,
        "distinct_from_workspace_and_source": True,
        "realpath_equals_path": True,
        "config_sha256": CONFIG_SHA,
        "config_worktree_sha256": CONFIG_WORKTREE_SHA,
        "config_equal_source": True,
        "config_worktree_equal_source": True,
        "hooks_exact_sample_set": True,
        "commondir_absent": True,
        "objects_info_alternates_absent": True,
        "shallow": EXPECTED_SHALLOW,
        "head_file_raw": head_raw,
    }


def _git_env(scratch_root: pathlib.Path) -> dict:
    return {
        "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
        "HOME": str(scratch_root / "iso-home"),
        "TMPDIR": str(scratch_root / "iso-tmp"),
        "LANG": "C",
        "LC_ALL": "C",
        "GIT_NO_LAZY_FETCH": "1",
        "GIT_OPTIONAL_LOCKS": "0",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
    }


def run_git_recorded(
    raw_dir: pathlib.Path,
    records: list,
    scratch_root: pathlib.Path,
    git_dir: pathlib.Path,
    work_tree: pathlib.Path,
    subargs: list[str],
    *,
    label: str,
    expected_rc=(0,),
) -> dict:
    argv = [
        "git",
        f"--git-dir={git_dir}",
        f"--work-tree={work_tree}",
        "--no-pager",
        *subargs,
    ]
    cwd = scratch_root / "git-cwd"
    env = _git_env(scratch_root)
    started = utcnow()
    proc = subprocess.Popen(
        argv,
        cwd=str(cwd),
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    out, err = proc.communicate(timeout=120)
    ended = utcnow()
    record = {
        "label": label,
        "argv": argv,
        "cwd": str(cwd),
        "env": env,
        "pid": proc.pid,
        "returncode": proc.returncode,
        "started_utc": started,
        "ended_utc": ended,
        "stdout_bytes": len(out),
        "stdout_sha256": sha256_bytes(out),
        "stderr_bytes": len(err),
        "stderr_sha256": sha256_bytes(err),
    }
    raw_dir.mkdir(parents=True, exist_ok=True)
    safe_label = label.replace("/", "_")
    (raw_dir / f"{safe_label}.meta.json").write_text(
        json.dumps({k: v for k, v in record.items() if k not in ("stdout_bytes", "stderr_bytes")}, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (raw_dir / f"{safe_label}.stdout.bin").write_bytes(out)
    (raw_dir / f"{safe_label}.stderr.bin").write_bytes(err)
    records.append(record)
    if proc.returncode not in expected_rc:
        raise SetupError(
            f"git command failed ({label}) rc={proc.returncode} stdout={out[:300]!r} stderr={err[:300]!r}"
        )
    return {"record": record, "stdout": out, "stderr": err}


def verify_git_readonly(copy_root: pathlib.Path, expected782: dict, work_files: dict, git_only_paths: list, scratch_root: pathlib.Path, raw_dir: pathlib.Path) -> dict:
    git_dir = copy_root / ".git"
    records: list = []
    # verify independence again immediately before Git invocation
    indep = verify_git_independence(copy_root, WORKSPACE / SOURCE_REL)
    git_dir = copy_root / ".git"

    def git(label, subargs, expected_rc=(0,)):
        return run_git_recorded(
            raw_dir, records, scratch_root, git_dir, copy_root, subargs,
            label=label, expected_rc=expected_rc,
        )

    head = git("rev-parse-HEAD", ["rev-parse", "HEAD"])["stdout"].decode().strip()
    if head != EXPECTED_HEAD:
        raise SetupError(f"HEAD mismatch: {head}")
    tree = git("rev-parse-HEAD-tree", ["rev-parse", "HEAD^{tree}"])["stdout"].decode().strip()
    if tree != EXPECTED_TREE:
        raise SetupError(f"tree mismatch: {tree}")
    parents_line = git("rev-list-parents-HEAD", ["rev-list", "--parents", "-n", "1", "HEAD"])["stdout"].decode().strip()
    parents = parents_line.split()
    if parents != [EXPECTED_HEAD, EXPECTED_PARENT]:
        raise SetupError(f"HEAD parents mismatch: {parents}")
    parent_tree = git("rev-parse-parent-tree", ["rev-parse", f"{EXPECTED_PARENT}^{{tree}}"])["stdout"].decode().strip()
    if parent_tree != EXPECTED_PARENT_TREE:
        raise SetupError(f"parent tree mismatch: {parent_tree}")
    show_head = git("show-HEAD", ["show", "-s", "--format=%H%n%T%n%P%n%s", "HEAD"])["stdout"].decode("utf-8").splitlines()
    if show_head[0] != EXPECTED_HEAD or show_head[1] != EXPECTED_TREE or show_head[2] != EXPECTED_PARENT:
        raise SetupError(f"show HEAD mismatch: {show_head[:4]}")

    anchors = {}
    for label, commit in [
        ("approval-result", COMMIT_APPROVAL_RESULT),
        ("reviewed-snapshot", COMMIT_REVIEWED_SNAPSHOT),
        ("base-retention", COMMIT_BASE_RETENTION),
        ("recovery", COMMIT_RECOVERY),
    ]:
        out = git(f"rev-parse-{label}", ["rev-parse", "--verify", f"{commit}^{{commit}}"])["stdout"].decode().strip()
        if out != commit:
            raise SetupError(f"anchor {label} rev-parse mismatch: {out} != {commit}")
        show = git(f"show-{label}", ["show", "-s", "--format=%H%n%T%n%P%n%s", commit])["stdout"].decode("utf-8").splitlines()
        if show[0] != commit:
            raise SetupError(f"anchor {label} show mismatch: {show[:1]}")
        anchors[label] = {"commit": commit, "tree": show[1], "parents": show[2].split(), "subject": show[3] if len(show) > 3 else ""}
    if len({COMMIT_APPROVAL_RESULT, COMMIT_REVIEWED_SNAPSHOT, COMMIT_BASE_RETENTION}) != 3:
        raise SetupError("prior approval/review/base commits are not distinct")

    ancestry_pairs = [
        ("base_to_review", COMMIT_BASE_RETENTION, COMMIT_REVIEWED_SNAPSHOT),
        ("review_to_approval", COMMIT_REVIEWED_SNAPSHOT, COMMIT_APPROVAL_RESULT),
        ("approval_to_parent", COMMIT_APPROVAL_RESULT, EXPECTED_PARENT),
        ("parent_to_head", EXPECTED_PARENT, EXPECTED_HEAD),
        ("recovery_to_head", COMMIT_RECOVERY, EXPECTED_HEAD),
    ]
    ancestry = {}
    for label, anc, desc in ancestry_pairs:
        rec = git(f"merge-base-{label}", ["merge-base", "--is-ancestor", anc, desc], expected_rc=(0,))
        ancestry[label] = {"ancestor": anc, "descendant": desc, "is_ancestor": rec["record"]["returncode"] == 0}
        if not ancestry[label]["is_ancestor"]:
            raise SetupError(f"ancestry false: {label}")

    log_out = git("log-10", ["log", "--format=%H", "-n", "10", "HEAD"])["stdout"].decode().splitlines()
    if log_out[:5] != [EXPECTED_HEAD, EXPECTED_PARENT, COMMIT_APPROVAL_RESULT, COMMIT_REVIEWED_SNAPSHOT, COMMIT_BASE_RETENTION]:
        raise SetupError(f"log ancestry order unexpected: {log_out[:6]}")
    if len(set([COMMIT_APPROVAL_RESULT, COMMIT_REVIEWED_SNAPSHOT, COMMIT_BASE_RETENTION])) != 3:
        raise SetupError("anchor distinctness check failed")
    if EXPECTED_HEAD in {COMMIT_APPROVAL_RESULT, COMMIT_REVIEWED_SNAPSHOT, COMMIT_BASE_RETENTION}:
        raise SetupError("HEAD overlaps retained approval identities")

    refs_out = git("for-each-ref", ["for-each-ref", "--format=%(refname)%09%(objecttype)%09%(objectname)", "refs/heads", "refs/remotes"])["stdout"].decode().splitlines()
    refs = {}
    for line in refs_out:
        if not line:
            continue
        parts = line.split("\t")
        if len(parts) != 3 or parts[1] != "commit":
            raise SetupError(f"malformed ref line: {line!r}")
        refs[parts[0]] = parts[2]
    if refs != EXPECTED_REFS:
        raise SetupError(f"refs mismatch: {refs} != {EXPECTED_REFS}")

    sym = git("symbolic-ref-q-HEAD", ["symbolic-ref", "-q", "HEAD"], expected_rc=(1,))
    if sym["record"]["returncode"] != 1 or sym["stdout"] != b"":
        raise SetupError(f"HEAD not detached as expected: rc={sym['record']['returncode']} out={sym['stdout']!r}")
    head_file = (git_dir / "HEAD").read_text(encoding="utf-8")
    if head_file != EXPECTED_HEAD + "\n":
        raise SetupError("HEAD file changed or not detached")

    ls_tree_raw = git("ls-tree-recursive-HEAD", ["ls-tree", "-r", "-z", "HEAD"])["stdout"]
    entries = {}
    for rec in ls_tree_raw.split(b"\0"):
        if not rec:
            continue
        try:
            left, path_b = rec.split(b"\t", 1)
            mode_b, type_b, oid_b = left.split(b" ", 2)
        except Exception as exc:
            raise SetupError(f"ls-tree parse failure: {exc}") from exc
        path = path_b.decode("utf-8")
        if path in entries:
            raise SetupError(f"duplicate tree path: {path}")
        entries[path] = {"mode": mode_b.decode(), "type": type_b.decode(), "oid": oid_b.decode()}
    if len(entries) != 12362:
        raise SetupError(f"tree entry count mismatch: {len(entries)}")
    if tree != EXPECTED_TREE:
        raise SetupError("tree mismatch after ls-tree")
    blob_mismatches = []
    missing = []
    matched = 0
    for rel, row in expected782["files"].items():
        entry = entries.get(rel)
        if entry is None:
            missing.append(rel)
            continue
        data = (copy_root / rel).read_bytes()
        computed = git_blob_sha1(data)
        if (
            entry["type"] != "blob"
            or entry["mode"] != row["git_mode"]
            or entry["oid"] != computed
            or len(data) != row["bytes"]
            or sha256_bytes(data) != row["sha256"]
        ):
            blob_mismatches.append({
                "path": rel,
                "entry": entry,
                "computed_blob_sha1": computed,
                "size": len(data),
                "sha256": sha256_bytes(data),
                "expected": row,
            })
        else:
            matched += 1
    if missing or blob_mismatches or matched != 782:
        raise SetupError(f"committed blob equality failed missing={missing[:5]} mismatches={blob_mismatches[:3]} matched={matched}")
    tree_only = sorted(set(entries) - set(work_files))
    if tree_only != sorted(git_only_paths):
        raise SetupError(f"tree-only paths mismatch: {len(tree_only)} vs {len(git_only_paths)} extra={sorted(set(tree_only)-set(git_only_paths))[:5]} missing={sorted(set(git_only_paths)-set(tree_only))[:5]}")
    disk_only = sorted(set(work_files) - set(entries))

    return {
        "git_independence_rechecked_immediately_before": indep,
        "head": head,
        "tree": tree,
        "parent": EXPECTED_PARENT,
        "parent_tree": parent_tree,
        "head_detached": True,
        "head_file_raw": head_file,
        "show_head": show_head,
        "anchors": anchors,
        "anchor_distinct": True,
        "ancestry": ancestry,
        "log10_top": log_out,
        "refs": refs,
        "refs_exact_expected": True,
        "committed_source_records": {
            "expected": 782,
            "matched": matched,
            "missing": [],
            "mismatches": [],
            "tree_entries": len(entries),
            "tree_sha256_of_raw_ls_tree": sha256_bytes(ls_tree_raw),
            "ls_tree_raw_bytes": len(ls_tree_raw),
            "mode_type_oid_and_working_bytes_match": True,
        },
        "tree_only_count": len(tree_only),
        "tree_only_equals_git_only": True,
        "disk_only_count": len(disk_only),
        "disk_only_paths": disk_only,
        "git_commands": records,
    }


def copy_tree(src: pathlib.Path, dst: pathlib.Path) -> None:
    src = pathlib.Path(src)
    dst = pathlib.Path(dst)
    if src.is_symlink() or not src.is_dir():
        raise SetupError(f"copy source invalid: {src}")
    st_root = src.lstat()
    os.mkdir(dst)
    child_inodes = {}
    for entry in sorted(os.scandir(src), key=lambda e: e.name):
        s = pathlib.Path(entry.path)
        d = dst / entry.name
        st = entry.stat(follow_symlinks=False)
        if stat.S_ISLNK(st.st_mode):
            raise SetupError(f"refusing symlink during copy: {s}")
        if stat.S_ISDIR(st.st_mode):
            copy_tree(s, d)
        elif stat.S_ISREG(st.st_mode):
            fd_src = os.open(s, os.O_RDONLY)
            try:
                fd_dst = os.open(d, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            except Exception:
                os.close(fd_src)
                raise
            try:
                while True:
                    chunk = os.read(fd_src, 1024 * 1024)
                    if not chunk:
                        break
                    while chunk:
                        n = os.write(fd_dst, chunk)
                        if n <= 0:
                            raise SetupError(f"short write copying {d}")
                        chunk = chunk[n:]
                os.fsync(fd_dst)
                st_dst = os.fstat(fd_dst)
                child_inodes[str(d)] = (st_dst.st_dev, st_dst.st_ino)
            finally:
                os.close(fd_src)
                os.close(fd_dst)
            os.chmod(d, stat.S_IMODE(st.st_mode))
            os.utime(d, ns=(st.st_atime_ns, st.st_mtime_ns))
        else:
            raise SetupError(f"refusing nonregular during copy: {s}")
    os.chmod(dst, stat.S_IMODE(st_root.st_mode))
    os.utime(dst, ns=(st_root.st_atime_ns, st_root.st_mtime_ns))


def write_json_exclusive(path: pathlib.Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        offset = 0
        while offset < len(data):
            n = os.write(fd, data[offset:])
            if n <= 0:
                raise SetupError(f"short write {path}")
            offset += n
    finally:
        os.close(fd)
    os.chmod(path, 0o644)


def write_bytes_exclusive(path: pathlib.Path, data: bytes, mode: int = 0o644) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    try:
        offset = 0
        while offset < len(data):
            n = os.write(fd, data[offset:])
            if n <= 0:
                raise SetupError(f"short write {path}")
            offset += n
        os.fsync(fd)
    finally:
        os.close(fd)
    os.chmod(path, mode)


def main() -> int:
    started_utc = utcnow()
    stamp = stamp_utc()
    source_root = WORKSPACE / SOURCE_REL
    base_dir = WORKSPACE / ".rephase-1-editorial-runtime" / f"reader-real-{stamp}"
    copy_root = base_dir / "candidate-work"
    scratch_root = pathlib.Path("/tmp/opencode") / f"reader-real-setup-{stamp}"
    raw_git_dir = REAL_PREP / "raw-git-setup"
    evidence_path = REAL_PREP / "setup-evidence.json"
    identity_path = REAL_PREP / "copy-identity.json"
    inv_dir = REAL_PREP / "inventories"

    checks = {}
    failure = None
    evidence = {
        "schema": "rephase-1-reader-real-operational-setup-v1",
        "status": "RUNNING",
        "result": None,
        "started_utc": started_utc,
        "stamp": stamp,
        "source_candidate_work": str(source_root),
        "base_dir": str(base_dir),
        "candidate_work": str(copy_root),
        "expected": {
            "head": EXPECTED_HEAD,
            "parent": EXPECTED_PARENT,
            "tree": EXPECTED_TREE,
            "worktree_files_before_inputs": 12359,
            "worktree_files_after_inputs": 12361,
            "source_files": 782,
            "non_source_files": 11577,
            "git_only_absences": 45,
        },
        "pins": {
            "expected782": {"rel": EXPECTED782_REL, "bytes": EXPECTED782_BYTES, "sha256": EXPECTED782_SHA},
            "old777": {"rel": OLD777_REL, "bytes": OLD777_BYTES, "sha256": OLD777_SHA},
            "post_inventory": {"rel": POST_INV_REL, "bytes": POST_INV_BYTES, "sha256": POST_INV_SHA},
            "git_only_inventory": {"rel": GIT_ONLY_REL, "bytes": GIT_ONLY_BYTES, "sha256": GIT_ONLY_SHA},
            "weekly_input_r2": {"rel": WEEKLY_R2_REL, "bytes": WEEKLY_R2_BYTES, "sha256": WEEKLY_R2_SHA},
            "longform_input_r2": {"rel": LONGFORM_R2_REL, "bytes": LONGFORM_R2_BYTES, "sha256": LONGFORM_R2_SHA},
            "config_sha256": CONFIG_SHA,
            "config_worktree_sha256": CONFIG_WORKTREE_SHA,
        },
        "checks": checks,
    }

    try:
        if not REAL_PREP.is_dir():
            raise SetupError(f"real-prep dir missing: {REAL_PREP}")
        if evidence_path.exists():
            raise SetupError(f"refusing existing evidence: {evidence_path}")
        if source_root.is_symlink() or not source_root.is_dir():
            raise SetupError(f"source author copy missing or aliased: {source_root}")
        if base_dir.exists() or os.path.lexists(base_dir):
            raise SetupError(f"new operational base already exists: {base_dir}")
        if scratch_root.exists() or os.path.lexists(scratch_root):
            raise SetupError(f"scratch root already exists: {scratch_root}")
        os.makedirs(scratch_root, exist_ok=False)
        os.mkdir(scratch_root / "git-cwd")
        os.mkdir(scratch_root / "iso-home")
        os.mkdir(scratch_root / "iso-tmp")
        if inv_dir.exists():
            raise SetupError(f"inventories dir already exists: {inv_dir}")
        os.mkdir(inv_dir)
        if raw_git_dir.exists():
            raise SetupError(f"raw-git dir already exists: {raw_git_dir}")

        expected782 = parse_expected782()
        old777, post_inv, git_only, git_only_paths = parse_inputs_and_inventories()
        binding = verify_independent_binding_pins()
        checks["independent_binding"] = binding

        # Check gitconfig preservation pin (read-only).
        home_gitconfig = pathlib.Path("/home/eariver/.gitconfig")
        home_pin = None
        if home_gitconfig.exists():
            home_pin = {
                "path": str(home_gitconfig),
                "bytes": home_gitconfig.stat().st_size,
                "sha256": sha256_file(home_gitconfig),
                "mtime_ns": home_gitconfig.stat().st_mtime_ns,
            }
        checks["home_gitconfig_before"] = home_pin

        # Pre-copy source inventory and checks.
        src_work_before = walk_inventory(source_root, skip_root_git=True)
        src_git_before = walk_inventory(source_root / ".git", skip_root_git=False)
        src_work_snap_before = stat_snapshot_for_preservation(source_root, skip_root_git=True)
        src_git_snap_before = stat_snapshot_for_preservation(source_root / ".git", skip_root_git=False)
        checks["source_before"] = {
            "worktree_count": src_work_before["count"],
            "worktree_bytes": src_work_before["total_bytes"],
            "worktree_inventory_sha256": src_work_before["inventory_sha256"],
            "git_count": src_git_before["count"],
            "git_bytes": src_git_before["total_bytes"],
            "git_inventory_sha256": src_git_before["inventory_sha256"],
            "worktree_dirs": src_work_before["dir_count"],
            "git_dirs": src_git_before["dir_count"],
            "source_head_file_raw": (source_root / ".git/HEAD").read_text(),
            "source_config_sha256": sha256_file(source_root / ".git/config"),
            "source_config_worktree_sha256": sha256_file(source_root / ".git/config.worktree"),
        }
        if src_work_before["count"] != 12359:
            raise SetupError(f"source worktree count {src_work_before['count']} != 12359")
        if src_work_before["total_bytes"] != 349249197:
            raise SetupError(f"source worktree bytes {src_work_before['total_bytes']} != 349249197")
        if (source_root / ".git/HEAD").read_text() != EXPECTED_HEAD + "\n":
            raise SetupError("source HEAD raw mismatch")
        checks["source_working_pins"] = verify_expected_source(source_root, src_work_before["files"], expected782, "source-pre")
        checks["source_non_source"] = verify_non_source(source_root, src_work_before["files"], expected782, old777, post_inv, "source-pre")
        checks["source_git_only"] = verify_git_only_absent(source_root, src_work_before["files"], expected782, post_inv, git_only_paths, "source-pre")
        checks["source_no_outputs"] = verify_no_reader_outputs(source_root, src_work_before["files"], "source-pre")
        checks["source_inputs_absent"] = verify_inputs_absent(source_root, "source-pre")

        # Create new independent byte copy including .git.
        os.mkdir(base_dir)
        copy_started = utcnow()
        copy_tree(source_root, copy_root)
        copy_finished = utcnow()
        checks["copy"] = {
            "method": "stdlib recursive regular-file byte copy (new files/dirs/inodes; modes and mtimes preserved; symlinks/nonregular refused)",
            "started_utc": copy_started,
            "finished_utc": copy_finished,
        }

        # Verify copy byte equality with source before any Git readback.
        new_work = walk_inventory(copy_root, skip_root_git=True)
        new_git = walk_inventory(copy_root / ".git", skip_root_git=False)
        if new_work["files"] != src_work_before["files"] or new_work["dirs"] != src_work_before["dirs"]:
            raise SetupError("copied worktree differs from source inventory")
        if new_git["files"] != src_git_before["files"] or new_git["dirs"] != src_git_before["dirs"]:
            raise SetupError("copied .git differs from source .git inventory")
        checks["copy_verification"] = {
            "worktree_count": new_work["count"],
            "worktree_bytes": new_work["total_bytes"],
            "worktree_inventory_sha256": new_work["inventory_sha256"],
            "worktree_equal_source": True,
            "git_count": new_git["count"],
            "git_bytes": new_git["total_bytes"],
            "git_inventory_sha256": new_git["inventory_sha256"],
            "git_equal_source": True,
            "git_objects_count": sum(1 for rel in new_git["files"] if rel.startswith("objects/") and "/info/" not in rel and "/pack/" not in rel),
        }
        new_work_nodes_before_git = new_work["nodes"]
        new_git_nodes_before_git = new_git["nodes"]
        src_all_inodes_before = inode_set(src_work_snap_before) | inode_set(src_git_snap_before)
        new_all_inodes_before = inode_set(new_work_nodes_before_git) | inode_set(new_git_nodes_before_git)
        if src_all_inodes_before & new_all_inodes_before:
            raise SetupError("inode overlap between source and new copy before Git")
        overlap_details = {
            "source_files_worktree": len(inode_set({k: v for k, v in src_work_before["nodes"].items() if v["kind"] == "file"})),
            "source_files_git": len(inode_set({k: v for k, v in src_git_before["nodes"].items() if v["kind"] == "file"})),
            "new_files_worktree": len(inode_set({k: v for k, v in new_work_nodes_before_git.items() if v["kind"] == "file"})),
            "new_files_git": len(inode_set({k: v for k, v in new_git_nodes_before_git.items() if v["kind"] == "file"})),
            "overlap_all_nodes": 0,
            "new_files_nlink_gt1": sum(1 for rel, v in new_work["files"].items() if v["nlink"] > 1) + sum(1 for rel, v in new_git["files"].items() if v["nlink"] > 1),
        }
        if overlap_details["new_files_nlink_gt1"] != 0:
            raise SetupError("new files have nlink>1")
        checks["inode_separation_initial"] = overlap_details

        # Independent .git verification before ANY Git invocation.
        checks["git_independence"] = verify_git_independence(copy_root, source_root)

        # Read-only Git verification on the NEW copy only.
        git_ver = verify_git_readonly(copy_root, expected782, new_work["files"], git_only_paths, scratch_root, raw_git_dir)
        checks["git_verification"] = git_ver

        # Verify .git unchanged after read-only Git, source unchanged, new worktree unchanged.
        new_git_after = walk_inventory(copy_root / ".git", skip_root_git=False)
        new_work_after_git = walk_inventory(copy_root, skip_root_git=True)
        if new_git_after["files"] != new_git["files"] or new_git_after["nodes"] != new_git_nodes_before_git:
            raise SetupError(".git changed during read-only Git commands")
        if new_work_after_git["files"] != new_work["files"]:
            raise SetupError("new worktree changed during read-only Git commands")
        src_work_after_git = walk_inventory(source_root, skip_root_git=True)
        src_git_after_git = walk_inventory(source_root / ".git", skip_root_git=False)
        src_work_snap_after_git = stat_snapshot_for_preservation(source_root, skip_root_git=True)
        src_git_snap_after_git = stat_snapshot_for_preservation(source_root / ".git", skip_root_git=False)
        if src_work_after_git["files"] != src_work_before["files"] or src_git_after_git["files"] != src_git_before["files"]:
            raise SetupError("source changed during copy/Git checks")
        if src_work_snap_after_git != src_work_snap_before or src_git_snap_after_git != src_git_snap_before:
            raise SetupError("source stat/inode/mtime changed during copy/Git checks")
        checks["post_git_preservation"] = {
            "new_git_content_unchanged": True,
            "new_git_nodes_unchanged": True,
            "new_worktree_content_unchanged": True,
            "source_worktree_unchanged": True,
            "source_git_unchanged": True,
            "source_inode_mtime_mode_unchanged": True,
        }

        # Place the two exact R2 inputs under edition-local execution/reader-repair/.
        input_records = []
        source_r2_bytes = {}
        for item in INPUTS:
            src = WORKSPACE / item["source_rel"]
            data = read_pinned(src, item["bytes"], item["sha256"], f"R2 input {item['issue_id']}")
            source_r2_bytes[item["issue_id"]] = data
            dest = copy_root / item["dest_rel"]
            parent = dest.parent
            os.mkdir(parent, 0o775)
            os.chmod(parent, 0o775)
            fd = os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o664)
            try:
                off = 0
                while off < len(data):
                    n = os.write(fd, data[off:])
                    if n <= 0:
                        raise SetupError(f"short write {dest}")
                    off += n
                os.fsync(fd)
                st = os.fstat(fd)
                ino = (st.st_dev, st.st_ino)
            finally:
                os.close(fd)
            os.chmod(dest, 0o664)
            actual = dest.read_bytes()
            if actual != data:
                raise SetupError(f"R2 input byte mismatch after copy: {dest}")
            if sha256_file(dest) != item["sha256"]:
                raise SetupError(f"R2 input sha mismatch: {dest}")
            input_records.append({
                "issue_id": item["issue_id"],
                "route": item["route"],
                "source_path": str(src),
                "source_bytes": item["bytes"],
                "source_sha256": item["sha256"],
                "dest_relative": item["dest_rel"],
                "dest_path": str(dest),
                "dest_bytes": len(actual),
                "dest_sha256": sha256_file(dest),
                "dest_mode": mode_str(dest.lstat().st_mode),
                "dest_dir": str(parent.relative_to(copy_root)),
                "dest_dir_mode": mode_str(parent.lstat().st_mode),
                "byte_exact": True,
                "new_inode_disjoint_from_source": ino not in src_all_inodes_before,
            })
        checks["inputs_copy"] = input_records

        # Final worktree verification after input placement.
        new_work_final = walk_inventory(copy_root, skip_root_git=True)
        new_git_final = walk_inventory(copy_root / ".git", skip_root_git=False)
        if new_work_final["count"] != 12361:
            raise SetupError(f"final worktree count {new_work_final['count']} != 12361")
        if new_work_final["total_bytes"] != 349576084:
            raise SetupError(f"final worktree bytes {new_work_final['total_bytes']} != 349576084")
        checks["final_working_pins"] = verify_expected_source(copy_root, new_work_final["files"], expected782, "new-final")
        checks["final_non_source"] = verify_non_source(
            copy_root,
            new_work_final["files"],
            expected782,
            old777,
            post_inv,
            "new-final",
            excluded_paths=[item["dest_rel"] for item in INPUTS],
        )
        checks["final_git_only"] = verify_git_only_absent(copy_root, new_work_final["files"], expected782, post_inv, git_only_paths, "new-final")
        checks["final_no_outputs"] = verify_no_reader_outputs(copy_root, new_work_final["files"], "new-final")
        # Verify the two inputs are the only added files relative to source.
        expected_final_paths = set(src_work_before["files"]) | {item["dest_rel"] for item in INPUTS}
        if set(new_work_final["files"]) != expected_final_paths:
            raise SetupError("final worktree path set differs from source+2 inputs")
        # Verify source files did not lose their exact bytes/modes.
        for rel, rec in src_work_before["files"].items():
            if new_work_final["files"].get(rel) != rec:
                raise SetupError(f"pre-existing file changed in final copy: {rel}")
        if new_git_final["files"] != new_git["files"]:
            raise SetupError("new .git changed after input placement")

        # Inode separation after all setup operations.
        new_work_snap_final = stat_snapshot_for_preservation(copy_root, skip_root_git=True)
        new_git_snap_final = stat_snapshot_for_preservation(copy_root / ".git", skip_root_git=False)
        src_work_snap_final = stat_snapshot_for_preservation(source_root, skip_root_git=True)
        src_git_snap_final = stat_snapshot_for_preservation(source_root / ".git", skip_root_git=False)
        src_all_inodes_final = inode_set(src_work_snap_final) | inode_set(src_git_snap_final)
        new_all_inodes_final = inode_set(new_work_snap_final) | inode_set(new_git_snap_final)
        if src_all_inodes_final & new_all_inodes_final:
            raise SetupError("inode overlap between source and new copy after setup")
        # Existing source/new nodes remain unchanged except the two declared new input dirs/files.
        if src_work_snap_final != src_work_snap_before or src_git_snap_final != src_git_snap_before:
            raise SetupError("source changed by final input placement checks")
        # New .git snapshot must equal its post-Git snapshot (already copied); check nodes unchanged.
        if nodes_digest(new_git_final["nodes"]) != nodes_digest(new_git["nodes"]):
            raise SetupError("new .git nodes changed during input placement")
        checks["inode_separation_final"] = {
            "source_all_nodes": len(src_all_inodes_final),
            "new_all_nodes": len(new_all_inodes_final),
            "overlap": 0,
            "new_worktree_files": new_work_final["count"],
            "new_worktree_dirs": new_work_final["dir_count"],
            "new_git_files": new_git_final["count"],
            "new_git_dirs": new_git_final["dir_count"],
            "new_worktree_files_nlink_gt1": sum(1 for rel, v in new_work_final["files"].items() if v["nlink"] > 1),
            "new_git_files_nlink_gt1": sum(1 for rel, v in new_git_final["files"].items() if v["nlink"] > 1),
            "all_new_files_nlink_one": all(v["nlink"] == 1 for v in new_work_final["files"].values()) and all(v["nlink"] == 1 for v in new_git_final["files"].values()),
        }
        if not checks["inode_separation_final"]["all_new_files_nlink_one"]:
            raise SetupError("some new files have nlink != 1")

        # Home .gitconfig unchanged.
        home_after = None
        if home_gitconfig.exists():
            home_after = {
                "path": str(home_gitconfig),
                "bytes": home_gitconfig.stat().st_size,
                "sha256": sha256_file(home_gitconfig),
                "mtime_ns": home_gitconfig.stat().st_mtime_ns,
            }
        if home_after != home_pin:
            raise SetupError("real HOME .gitconfig changed")
        checks["home_gitconfig_after"] = home_after
        checks["home_gitconfig_unchanged"] = True

        # Save full baseline inventories (post-input operational baseline).
        base_work_inv = {
            "schema": "rephase-1-reader-real-baseline-worktree-inventory-v1",
            "created_utc": utcnow(),
            "copy_root": str(copy_root),
            "excludes": [".git"],
            "count": new_work_final["count"],
            "total_bytes": new_work_final["total_bytes"],
            "inventory_sha256": new_work_final["inventory_sha256"],
            "dirs": new_work_final["dirs"],
            "files": new_work_final["files"],
        }
        base_git_inv = {
            "schema": "rephase-1-reader-real-baseline-git-inventory-v1",
            "created_utc": utcnow(),
            "git_dir": str(copy_root / ".git"),
            "count": new_git_final["count"],
            "total_bytes": new_git_final["total_bytes"],
            "inventory_sha256": new_git_final["inventory_sha256"],
            "dirs": new_git_final["dirs"],
            "files": new_git_final["files"],
        }
        base_work_path = inv_dir / "operational-baseline-worktree-inventory.json"
        base_git_path = inv_dir / "operational-baseline-git-inventory.json"
        write_json_exclusive(base_work_path, base_work_inv)
        write_json_exclusive(base_git_path, base_git_inv)
        checks["baseline_inventory_files"] = {
            "worktree": {
                "rel": str(base_work_path.relative_to(WORKSPACE)),
                "bytes": base_work_path.stat().st_size,
                "sha256": sha256_file(base_work_path),
                "entries": new_work_final["count"],
                "inventory_sha256": new_work_final["inventory_sha256"],
            },
            "git": {
                "rel": str(base_git_path.relative_to(WORKSPACE)),
                "bytes": base_git_path.stat().st_size,
                "sha256": sha256_file(base_git_path),
                "entries": new_git_final["count"],
                "inventory_sha256": new_git_final["inventory_sha256"],
            },
        }

        # Record state/profile data observations (no project imports).
        state_profiles = {}
        for issue in ("2026-W34", "SP-efficient-llm-2026"):
            state_path = copy_root / STATE_PATHS[issue]
            profile_path = copy_root / PROFILE_PATHS[issue]
            sp = json.loads(state_path.read_text(encoding="utf-8"))
            pr = json.loads(profile_path.read_text(encoding="utf-8"))
            state_profiles[issue] = {
                "state_path": STATE_PATHS[issue],
                "state_bytes": state_path.stat().st_size,
                "state_sha256": sha256_file(state_path),
                "state_mode": mode_str(state_path.lstat().st_mode),
                "state_lifecycle_state_data": sp.get("lifecycle_state"),
                "state_issue_id_data": sp.get("issue_id"),
                "profile_path": PROFILE_PATHS[issue],
                "profile_sha256": sha256_file(profile_path),
                "profile_source_root_data": pr.get("paths", {}).get("source_root"),
                "profile_survey_root_data": pr.get("paths", {}).get("survey_root"),
                "input_dest": next(item["dest_rel"] for item in INPUTS if item["issue_id"] == issue),
                "input_sha256": next(item["sha256"] for item in INPUTS if item["issue_id"] == issue),
                "canonical_surface_rel": CANONICAL_OUTPUTS[issue],
                "publication_dir_absent": not (copy_root / f"sources/{issue}/publication").exists(),
                "execution_reader_repair_entries": sorted(os.listdir(copy_root / f"sources/{issue}/execution/reader-repair")),
            }
        checks["state_profiles"] = state_profiles

        evidence["result"] = "PASS"
        evidence["status"] = "SETUP_COMPLETE"
        evidence["finished_utc"] = utcnow()
        evidence["copy_identity_path"] = str(identity_path)
        evidence["tooling"] = {
            "script": str(SCRIPT_PATH),
            "script_sha256": sha256_file(SCRIPT_PATH),
            "python": platform.python_version(),
            "project_imports": [],
            "subagents": False,
            "network": False,
            "reconstruct_git": False,
            "git_commands": "read-only, isolated new copy only, after independent .git verified, scrubbed env, no lazy fetch",
            "scratch_root": str(scratch_root),
            "tool_note": "apply_patch tool unavailable in this environment; files written via workspace edit/write tool and stdlib scripts; no scratch writes outside /tmp/opencode and real-prep",
        }
        write_json_exclusive(evidence_path, evidence)
        copy_identity = {
            "schema": "rephase-1-reader-real-copy-identity-v1",
            "stamp": stamp,
            "created_utc": evidence["finished_utc"],
            "source_candidate_work": str(source_root),
            "base_dir": str(base_dir),
            "candidate_work": str(copy_root),
            "git_dir": str(copy_root / ".git"),
            "head": EXPECTED_HEAD,
            "parent": EXPECTED_PARENT,
            "tree": EXPECTED_TREE,
            "refs": EXPECTED_REFS,
            "prior_anchors": {
                "approval_result": COMMIT_APPROVAL_RESULT,
                "reviewed_snapshot": COMMIT_REVIEWED_SNAPSHOT,
                "base_retention": COMMIT_BASE_RETENTION,
                "recovery": COMMIT_RECOVERY,
            },
            "baseline_worktree_inventory": checks["baseline_inventory_files"]["worktree"],
            "baseline_git_inventory": checks["baseline_inventory_files"]["git"],
            "inputs": [
                {
                    "issue_id": item["issue_id"],
                    "route": item["route"],
                    "dest_rel": item["dest_rel"],
                    "sha256": item["sha256"],
                    "bytes": item["bytes"],
                    "mode": "0o664",
                }
                for item in INPUTS
            ],
            "canonical_outputs": CANONICAL_OUTPUTS,
            "state_paths": STATE_PATHS,
            "profile_paths": PROFILE_PATHS,
            "worktree_files": 12361,
            "git_files": new_git_final["count"],
            "setup_evidence_sha256": sha256_file(evidence_path),
            "setup_script_sha256": sha256_file(SCRIPT_PATH),
        }
        write_json_exclusive(identity_path, copy_identity)
        print(json.dumps({
            "status": "SETUP_COMPLETE",
            "result": "PASS",
            "candidate_work": str(copy_root),
            "stamp": stamp,
            "worktree_files": 12361,
            "git_files": new_git_final["count"],
            "setup_evidence": str(evidence_path),
            "copy_identity": str(identity_path),
            "script_sha256": sha256_file(SCRIPT_PATH),
        }, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        failure = {
            "type": type(exc).__name__,
            "message": str(exc),
            "traceback": traceback.format_exc(),
            "utc": utcnow(),
        }
        evidence["status"] = "SETUP_FAILED"
        evidence["result"] = "FAIL"
        evidence["failure"] = failure
        evidence["finished_utc"] = utcnow()
        # Preserve failure evidence without overwriting any existing file.
        try:
            if REAL_PREP.is_dir() and not evidence_path.exists():
                write_json_exclusive(evidence_path, evidence)
        except Exception:
            pass
        print(json.dumps({"status": "SETUP_FAILED", "failure": failure}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
