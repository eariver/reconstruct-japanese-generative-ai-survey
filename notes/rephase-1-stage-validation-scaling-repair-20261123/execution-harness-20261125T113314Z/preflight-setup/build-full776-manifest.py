#!/usr/bin/env python3
"""Derive EXPECTED FULL776 from frozen baseline 775 + approved 2 updates.

Stdlib only. No project imports. Reads:
- frozen baseline 775 manifest aa549.../187642B (complete-prior-artifact-reader-manifest.json)
- source776manifest (deaa/e59/7aa + stage c417/test b354 + git blobs)
Writes NEW FULL776 expected manifest (776 unique paths, sha64/bytes/modes) + hash.
Verifies actual NEW real copy each row (working files) + committed (status clean for non-sources + ls-files batch + stage/test blobs).
Any mismatch STOPs (DO NOT modify expected). No source changes.
"""
from __future__ import annotations
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

def sha256_file(p: Path):
    h = hashlib.sha256()
    n = 0
    with open(p, "rb") as f:
        while True:
            c = f.read(65536)
            if not c:
                break
            h.update(c)
            n += len(c)
    return n, h.hexdigest()

def git_env():
    e = dict(os.environ)
    for k in ["GIT_DIR","GIT_WORK_TREE","GIT_INDEX_FILE","GIT_COMMON_DIR","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES","GIT_CEILING_DIRECTORIES","GIT_DISCOVERY_ACROSS_FILESYSTEM","GIT_CONFIG","GIT_CONFIG_GLOBAL","GIT_CONFIG_SYSTEM","GIT_NAMESPACE","GIT_PREFIX"]:
        e.pop(k, None)
    e["GIT_NO_LAZY_FETCH"] = "1"
    e["GIT_OPTIONAL_LOCKS"] = "0"
    e["GIT_CONFIG_NOSYSTEM"] = "1"
    e["GIT_CONFIG_GLOBAL"] = "/dev/null"
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    e.pop("PYTHONHOME", None)
    e.pop("PYTHONPATH", None)
    return e

def git(repo: str, args: list[str]) -> str:
    gd = os.path.join(repo, ".git")
    argv = ["git","--no-pager",f"--git-dir={gd}",f"--work-tree={repo}"] + args
    r = subprocess.run(argv, cwd=repo, env=git_env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, shell=False, timeout=30, start_new_session=True, check=False, text=True)
    if r.returncode != 0:
        raise SystemExit(f"STOP git {args} rc={r.returncode} err={r.stderr[:200]!r}")
    return r.stdout.strip()

def main() -> int:
    if len(sys.argv) != 5:
        print("usage: build-full776-manifest.py <ABS-repo> <ABS-baseline775-manifest> <ABS-source776manifest> <ABS-out-manifest>", file=sys.stderr)
        return 1
    repo, base_p, s776_p, out_p = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    base = json.loads(base_p.read_text())
    s776 = json.loads(s776_p.read_text())
    files = dict(base["files"])  # 775 entries
    if len(files) != 775:
        print(f"STOP baseline count {len(files)} != 775", file=sys.stderr)
        return 1
    # Approved updates (from source776manifest, not invented).
    stage_rel = "scripts/survey_stage_validation_v2.py"
    test_rel = "tests/test_stage_validation_scaling_v2.py"
    ch = s776["change"]
    # ch keys are the two paths; values have sha256/bytes/git_blob/git_mode.
    if set(ch.keys()) != {stage_rel, test_rel}:
        print(f"STOP source776 change keys {list(ch.keys())} != expected 2", file=sys.stderr)
        return 1
    for rel in (stage_rel, test_rel):
        e = ch[rel]
        if len(e["sha256"]) != 64 or not isinstance(e["bytes"], int):
            print(f"STOP change {rel} bad sha/bytes", file=sys.stderr)
            return 1
    # Update stage (must exist in baseline), add test (must NOT exist).
    if stage_rel not in files:
        print(f"STOP stage {stage_rel} missing in baseline", file=sys.stderr)
        return 1
    if test_rel in files:
        print(f"STOP test {test_rel} already in baseline (duplicate)", file=sys.stderr)
        return 1
    files[stage_rel] = {"bytes": ch[stage_rel]["bytes"], "git_mode": "100644", "kind": "file", "physical_mode": "0o664", "sha256": ch[stage_rel]["sha256"]}
    files[test_rel] = {"bytes": ch[test_rel]["bytes"], "git_mode": "100644", "kind": "file", "physical_mode": "0o664", "sha256": ch[test_rel]["sha256"]}
    if len(files) != 776:
        print(f"STOP derived count {len(files)} != 776", file=sys.stderr)
        return 1
    # Reject duplicates/prefix: keys unique by dict (no dup), values exact 64-hex (no prefix).
    for p, v in files.items():
        if len(v["sha256"]) != 64:
            print(f"STOP {p} sha len {len(v['sha256'])} != 64 (no prefix)", file=sys.stderr)
            return 1
        try:
            int(v["sha256"], 16)
        except ValueError:
            print(f"STOP {p} sha not hex", file=sys.stderr)
            return 1
        if v["sha256"] != v["sha256"].lower():
            print(f"STOP {p} sha not lowercase", file=sys.stderr)
            return 1
    # Write NEW manifest (sorted keys, immutable).
    out_doc = {
        "derived_from_baseline_manifest": {"path": str(base_p), "sha256": hashlib.sha256(base_p.read_bytes()).hexdigest(), "bytes": base_p.stat().st_size, "intended": 775},
        "derived_from_source776manifest": {"path": str(s776_p), "sha256": hashlib.sha256(s776_p.read_bytes()).hexdigest(), "bytes": s776_p.stat().st_size},
        "head": s776["head"],
        "parent": s776["parent"],
        "tree": s776["tree"],
        "intended_total": 776,
        "stage_git_blob": ch[stage_rel]["git_blob"],
        "stage_git_mode": ch[stage_rel]["git_mode"],
        "test_git_blob": ch[test_rel]["git_blob"],
        "test_git_mode": ch[test_rel]["git_mode"],
        "files": files,
    }
    # Exclusive write (no overwrite).
    fd = os.open(str(out_p), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    with os.fdopen(fd, "wb") as f:
        f.write((json.dumps(out_doc, indent=2, sort_keys=True) + "\n").encode())
    # Verify actual new copy each row (working).
    bad = []
    for rel, exp in files.items():
        ap = os.path.join(repo, rel)
        try:
            st = os.lstat(ap)
        except FileNotFoundError:
            bad.append(f"missing {rel}")
            continue
        import stat as sm
        if sm.S_ISLNK(st.st_mode):
            bad.append(f"symlink {rel}")
            continue
        if not sm.S_ISREG(st.st_mode):
            bad.append(f"not-regular {rel}")
            continue
        # Physical mode: expect 0o664? Baseline says 0o664 for all? Check: sample had 0o664. Enforce exact? Some files might be 0o600? Baseline physical_mode? For 775, all 0o664? Let's check: baseline files physical_mode? Sample 0o664. Assume all 0o664 (as in sample). Actually states have 0o600, but states not in 776 (776 has 0 sources). For 776 (no sources), all should be 0o664? Verify: check baseline physical_modes unique.
        # (We check below, but enforce expected from manifest, which is 0o664 for stage/test; for others, from baseline.)
        exp_phys = exp["physical_mode"]
        # lstat mode: compare low 3 octal digits? physical_mode "0o664" vs st_mode & 0o777 == 0o664?
        if oct(st.st_mode & 0o777) != exp_phys.replace("0o", "0o"):
            # Normalize: exp "0o664" vs oct(...) "0o664" string compare.
            if oct(st.st_mode & 0o777) != exp_phys:
                bad.append(f"mode {rel} got {oct(st.st_mode & 0o777)} want {exp_phys}")
                continue
        n, h = sha256_file(Path(ap))
        if h != exp["sha256"] or n != exp["bytes"]:
            bad.append(f"content {rel} got {h[:8]}/{n} want {exp['sha256'][:8]}/{exp['bytes']}")
    if bad:
        print(f"STOP FULL776 working mismatch ({len(bad)}): {bad[:5]}", file=sys.stderr)
        return 1
    # Committed check: non-sources clean (working==committed for 776, since 776 has 0 sources).
    st_out = git(repo, ["status", "--porcelain", "--", ".", ":!sources/"])
    if st_out.strip() != "":
        print(f"STOP non-sources not clean (776 must be clean): {st_out[:500]!r}", file=sys.stderr)
        return 1
    # Batch ls-files --stage for 776 modes + stage/test blobs.
    ls_out = git(repo, ["ls-files", "--stage"])
    # Parse: "<mode> <blob> <stage>\t<path>"
    mode_map: dict[str, tuple[str, str]] = {}
    for line in ls_out.splitlines():
        if not line.strip():
            continue
        # Format: "100644 <blob> 0\t<path>"
        try:
            meta, path = line.split("\t", 1)
            mode, blob, _ = meta.split()
            mode_map[path] = (mode, blob)
        except ValueError:
            print(f"STOP ls-files parse failed: {line!r}", file=sys.stderr)
            return 1
    for rel, exp in files.items():
        if rel not in mode_map:
            print(f"STOP ls-files missing {rel} (not tracked? Must be committed)", file=sys.stderr)
            return 1
        mode, blob = mode_map[rel]
        # git_mode in manifest is "100644", ls-files mode is "100644" (no leading 0? Actually ls-files gives "100644"). Manifest git_mode "100644" matches.
        if mode != exp["git_mode"].lstrip("0") and mode != exp["git_mode"]:
            # Normalize: manifest "100644" vs ls "100644" exact.
            if mode != "100644" or exp["git_mode"] != "100644":
                print(f"STOP git mode {rel} got {mode} want {exp['git_mode']}", file=sys.stderr)
                return 1
    # Stage/test blobs exact.
    if mode_map[stage_rel][1] != ch[stage_rel]["git_blob"] or mode_map[stage_rel][0] != "100644":
        print(f"STOP stage blob/mode mismatch: got {mode_map[stage_rel]} want {(ch[stage_rel]['git_blob'],'100644')}", file=sys.stderr)
        return 1
    if mode_map[test_rel][1] != ch[test_rel]["git_blob"] or mode_map[test_rel][0] != "100644":
        print(f"STOP test blob/mode mismatch", file=sys.stderr)
        return 1
    print(f"FULL776-GO repo={repo} count=776 working+committed ok manifest={out_p}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
