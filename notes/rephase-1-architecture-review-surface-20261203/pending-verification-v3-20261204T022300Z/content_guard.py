#!/usr/bin/env python3
"""Shared stdlib-only guard v3 (packet-specific, no project validator).
run_supervised supports explicit new_session (top-level True, nested Git False).
git_blob_oid computes Git blob SHA1 from already-read bytes (no 12302 processes).
observe_full is the single reusable content/inventory/HEAD/ref/origin/absence check.
"""
from __future__ import annotations
import datetime
import hashlib
import json
import os
import pathlib
import signal
import stat
import subprocess
import time


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def git_blob_oid(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def run_supervised(argv: list[str], cwd: pathlib.Path, env: dict[str, str],
                   deadline_sec: int, raw_dir: pathlib.Path, name: str,
                   kill_after_sec: int = 5, new_session: bool = True) -> dict:
    raw_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()
    start_utc = utc_now()
    (raw_dir / f"{name}-argv.json").write_text(json.dumps(argv, indent=2) + "\n")
    (raw_dir / f"{name}-cwd.txt").write_text(str(cwd) + "\n")
    (raw_dir / f"{name}-UTC-start.txt").write_text(start_utc + "\n")
    (raw_dir / f"{name}-deadline-sec.txt").write_text(str(deadline_sec) + "\n")
    (raw_dir / f"{name}-new-session.txt").write_text(("1\n" if new_session else "0\n"))
    keep = ["GIT_NO_LAZY_FETCH", "GIT_OPTIONAL_LOCKS", "GIT_CONFIG_NOSYSTEM",
            "GIT_CONFIG_GLOBAL", "LC_ALL", "PYTHONDONTWRITEBYTECODE", "PYTHONPATH"]
    (raw_dir / f"{name}-env.json").write_text(
        json.dumps({k: env.get(k) for k in keep}, indent=2) + "\n")
    proc = subprocess.Popen(argv, cwd=str(cwd), env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            stdin=subprocess.DEVNULL, start_new_session=new_session)
    pid = proc.pid
    try:
        pgid = os.getpgid(pid)
    except Exception:
        pgid = -1
    (raw_dir / f"{name}-pid.txt").write_text(str(pid) + "\n")
    (raw_dir / f"{name}-pgid.txt").write_text(str(pgid) + "\n")
    timed_out = False
    killed = False
    try:
        out, err = proc.communicate(timeout=deadline_sec)
        ec = proc.returncode
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            if new_session:
                os.killpg(pid, signal.SIGTERM)
            else:
                proc.terminate()
        except Exception:
            pass
        try:
            out, err = proc.communicate(timeout=kill_after_sec)
            ec = proc.returncode
        except subprocess.TimeoutExpired:
            killed = True
            try:
                if new_session:
                    os.killpg(pid, signal.SIGKILL)
                else:
                    proc.kill()
            except Exception:
                pass
            out, err = proc.communicate()
            ec = proc.returncode
    end_utc = utc_now()
    wall = time.monotonic() - t0
    (raw_dir / f"{name}-stdout.bin").write_bytes(out or b"")
    (raw_dir / f"{name}-stderr.bin").write_bytes((err or b"") + (b"\nTIMEOUT\n" if timed_out else b""))
    (raw_dir / f"{name}-exit.txt").write_text(str(ec) + "\n")
    (raw_dir / f"{name}-UTC-end.txt").write_text(end_utc + "\n")
    (raw_dir / f"{name}-wall-sec.txt").write_text(f"{wall:.3f}\n")
    (raw_dir / f"{name}-timeout.txt").write_text(("1\n" if timed_out else "0\n"))
    (raw_dir / f"{name}-killed.txt").write_text(("1\n" if killed else "0\n"))
    meta = {"name": name, "argv": argv, "cwd": str(cwd), "pid": pid, "pgid": pgid,
            "deadline_sec": deadline_sec, "kill_after_sec": kill_after_sec,
            "new_session": new_session, "exit": ec, "timeout": timed_out,
            "killed": killed, "start_utc": start_utc, "end_utc": end_utc, "wall_sec": wall}
    (raw_dir / f"{name}-meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    return {"exit": ec, "timeout": timed_out, "killed": killed, "stdout": out or b"",
            "stderr": err or b"", "pid": pid, "pgid": pgid, "wall": wall, "meta": meta}


def _req(d: dict, keys: list[str], label: str) -> None:
    for k in keys:
        if k not in d:
            raise ValueError(f"{label} missing required key: {k}")


def git_run(argv_tail: list[str], cwd: pathlib.Path, env: dict[str, str],
            git_dir: pathlib.Path, work_tree: pathlib.Path | None,
            deadline: int, raw_dir: pathlib.Path, seq: str) -> bytes:
    base = ["git", f"--git-dir={git_dir}"]
    if work_tree is not None:
        base.append(f"--work-tree={work_tree}")
    base.append("--literal-pathspecs")
    base.extend(argv_tail)
    r = run_supervised(base, cwd, env, deadline, raw_dir, seq, 5, new_session=False)
    if r["timeout"]:
        raise RuntimeError(f"git timeout {seq}")
    if r["exit"] != 0:
        raise RuntimeError(f"git exit {r['exit']} {seq}: {r['stderr'][:1500]!r}")
    return r["stdout"]


def observe_full(repo_root: pathlib.Path, bare_path: pathlib.Path,
                 indep: dict, incl: dict, gitonly: dict, src_manifest: dict,
                 cfg_data: dict, env: dict[str, str], raw_dir: pathlib.Path,
                 seq_prefix: str) -> dict:
    seq = [0]
    def nxt(label: str) -> str:
        seq[0] += 1
        return f"{seq_prefix}-{seq[0]:03d}-{label}"
    cand_git = repo_root / ".git"
    if not cand_git.is_dir() or cand_git.is_symlink():
        raise ValueError(".git not independent ordinary dir")
    if (cand_git / "commondir").exists() or (cand_git / "objects/info/alternates").exists():
        raise ValueError(".git has commondir/alternates")
    if not bare_path.is_dir() or bare_path.is_symlink():
        raise ValueError("bare not independent ordinary dir")
    if (bare_path / "objects/info/alternates").exists():
        raise ValueError("bare has alternates")
    _req(indep, ["boundaries", "commit", "counts", "batchcheck", "remaining45", "new4"], "indep")
    _req(indep["boundaries"], ["cand_HEAD"], "indep.boundaries")
    _req(indep["commit"], ["tree", "parent"], "indep.commit")
    _req(indep["counts"], ["tree_total"], "indep.counts")
    exp_head = indep["boundaries"]["cand_HEAD"]
    exp_tree = indep["commit"]["tree"]
    exp_parent = indep["commit"]["parent"]
    exp_total = indep["counts"]["tree_total"]
    exp_distinct = indep["batchcheck"]["distinct"]
    exp45 = indep["remaining45"]["total"]
    new4_rels = indep["new4"]["four_paths"]
    if not (isinstance(exp_head, str) and len(exp_head) == 40):
        raise ValueError("indep head shape invalid")
    head = git_run(["rev-parse", "--verify", "HEAD"], repo_root, env, cand_git, repo_root, 60, raw_dir, nxt("HEAD")).decode().strip()
    if head != exp_head:
        raise ValueError(f"HEAD {head} != expected")
    tree = git_run(["rev-parse", "--verify", "HEAD^{tree}"], repo_root, env, cand_git, repo_root, 60, raw_dir, nxt("tree")).decode().strip()
    if tree != exp_tree:
        raise ValueError("tree mismatch")
    body = git_run(["cat-file", "-p", "HEAD"], repo_root, env, cand_git, repo_root, 60, raw_dir, nxt("catfile")).decode()
    if f"tree {exp_tree}" not in body or f"parent {exp_parent}" not in body:
        raise ValueError("catfile parent/tree mismatch")
    cand_refs = git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw_dir, nxt("cand-showref")).decode()
    bare_refs = git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw_dir, nxt("bare-showref")).decode()
    (raw_dir / f"{seq_prefix}-cand-showref.txt").write_text(cand_refs)
    (raw_dir / f"{seq_prefix}-bare-showref.txt").write_text(bare_refs)
    for br in ["refs/heads/weekly/2026-W34-v2-work", "refs/heads/special/efficient-llm-2026-work"]:
        if f"{exp_head} {br}" not in cand_refs:
            raise ValueError(f"candidate missing {br}")
        if f"{exp_head} {br}" not in bare_refs:
            raise ValueError(f"bare missing {br}")
    if f"{exp_parent} refs/heads/retained-source/deaa" not in bare_refs:
        raise ValueError("bare retained-source mismatch")
    for tr in ["refs/remotes/origin/weekly/2026-W34-v2-work", "refs/remotes/origin/special/efficient-llm-2026-work"]:
        if tr not in cand_refs:
            raise ValueError(f"tracking absent {tr}")
        rp = git_run(["rev-parse", "--verify", tr], repo_root, env, cand_git, repo_root, 60, raw_dir, nxt("track")).decode().strip()
        if rp != exp_head:
            raise ValueError(f"tracking {tr} != snapshot")
    cfg_txt = git_run(["config", "--local", "--list"], repo_root, env, cand_git, repo_root, 60, raw_dir, nxt("config")).decode()
    if f"remote.origin.url={str(bare_path)}" not in cfg_txt:
        raise ValueError("origin endpoint not absolute sibling bare")
    _req(incl, ["counts", "files"], "inclusion")
    _req(incl["counts"], ["inclusion_rows"], "inclusion.counts")
    if len(incl["files"]) != incl["counts"]["inclusion_rows"]:
        raise ValueError("inclusion length != counts")
    _req(gitonly, ["count", "files"], "gitonly")
    if len(gitonly["files"]) != gitonly["count"]:
        raise ValueError("gitonly length != count")
    if gitonly["count"] != exp45:
        raise ValueError("gitonly count != remaining45")
    cand_ls = git_run(["ls-tree", "-r", "-z", exp_head], repo_root, env, cand_git, repo_root, 120, raw_dir, nxt("lstree-cand"))
    bare_ls = git_run(["ls-tree", "-r", "-z", exp_head], repo_root, env, bare_path, None, 120, raw_dir, nxt("lstree-bare"))
    if cand_ls != bare_ls:
        raise ValueError("ls-tree cand!=bare")
    entries: dict[str, tuple[str, str]] = {}
    for e in cand_ls.split(b"\0"):
        if not e:
            continue
        meta, p = e.split(b"\t", 1)
        mode, typ, oid = meta.decode("ascii").split()
        path = p.decode("utf-8")
        if typ != "blob" or mode not in ("100644", "100755"):
            raise ValueError(f"tree non-regular {path}")
        entries[path] = (mode, oid)
    if len(entries) != exp_total:
        raise ValueError(f"tree total {len(entries)} != {exp_total}")
    if len(set(o for _, o in entries.values())) != exp_distinct:
        raise ValueError("distinct OID mismatch")
    incl_map = {}
    for r in incl["files"]:
        _req(r, ["path", "mode", "oid"], "inclusion.row")
        if r["path"] in incl_map:
            raise ValueError("inclusion duplicate paths")
        incl_map[r["path"]] = (r["mode"], r["oid"])
    gitonly_map = {}
    for r in gitonly["files"]:
        _req(r, ["path", "mode", "oid"], "gitonly.row")
        if r["path"] in gitonly_map:
            raise ValueError("gitonly duplicate paths")
        gitonly_map[r["path"]] = (r["mode"], r["oid"])
    for p, mo in incl_map.items():
        if p not in entries or entries[p] != mo:
            raise ValueError(f"inclusion/tree mismatch {p}")
    for p, mo in gitonly_map.items():
        if p not in entries or entries[p] != mo:
            raise ValueError(f"gitonly/tree mismatch {p}")
    for rel in new4_rels:
        if rel not in entries:
            raise ValueError(f"new4 absent from tree {rel}")
    if len(incl_map) + len(gitonly_map) + len(new4_rels) != exp_total:
        raise ValueError("12298+45+4 != tree_total")
    _req(src_manifest, ["files", "intended_files"], "source-manifest")
    if src_manifest["intended_files"] != 776 or len(src_manifest["files"]) != 776:
        raise ValueError("source manifest 776 shape invalid")
    for spath, srow in src_manifest["files"].items():
        _req(srow, ["bytes", "git_mode", "kind", "physical_mode", "sha256"], f"src {spath}")
        if srow["kind"] != "file" or srow["git_mode"] not in ("100644", "100755"):
            raise ValueError(f"src shape invalid {spath}")
        if spath not in entries or entries[spath][0] != srow["git_mode"]:
            raise ValueError(f"src tree mode mismatch {spath}")
    expected_physical = dict(incl_map)
    for rel in new4_rels:
        expected_physical[rel] = entries[rel]
    if len(expected_physical) != exp_total - exp45:
        raise ValueError("physical set size != tree-gitonly")
    found_modes: dict[str, str] = {}
    files_data: dict[str, dict] = {}
    for dirpath, dirnames, filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames:
            dirnames.remove(".git")
        for d in list(dirnames):
            full = pathlib.Path(dirpath) / d
            if full.is_symlink() or os.path.lexists(full) and not full.is_dir():
                raise ValueError(f"alias dir {full.relative_to(repo_root)}")
            if full.is_symlink():
                raise ValueError(f"symlink dir {full.relative_to(repo_root)}")
        for fn in filenames:
            full = pathlib.Path(dirpath) / fn
            rel = full.relative_to(repo_root).as_posix()
            if full.is_symlink() or os.path.lexists(full) and not full.is_file():
                raise ValueError(f"alias file {rel}")
            st = full.stat()
            if not stat.S_ISREG(st.st_mode):
                raise ValueError(f"non-regular {rel}")
            phys = oct(st.st_mode & 0o777)
            found_modes[rel] = phys
            if rel not in expected_physical:
                raise ValueError(f"extra file {rel}")
            data = full.read_bytes()
            expmode, expoid = expected_physical[rel]
            if git_blob_oid(data) != expoid:
                raise ValueError(f"working bytes != tree OID {rel}")
            if rel in src_manifest["files"]:
                srow = src_manifest["files"][rel]
                if len(data) != srow["bytes"] or sha256_bytes(data) != srow["sha256"]:
                    raise ValueError(f"src bytes/sha mismatch {rel}")
                if expmode != srow["git_mode"]:
                    raise ValueError(f"src git mode mismatch {rel}")
                if phys != srow["physical_mode"]:
                    raise ValueError(f"src physical mismatch {rel}")
            else:
                is_exec = (st.st_mode & 0o111) != 0
                want_exec = (expmode == "100755")
                if is_exec != want_exec:
                    raise ValueError(f"nonsource exec-bit mismatch {rel} {phys} vs {expmode}")
            files_data[rel] = {"sha256": sha256_bytes(data), "blob_oid": expoid, "mode_oct": phys, "git_mode": expmode}
    if set(found_modes.keys()) != set(expected_physical.keys()):
        extra = sorted(set(found_modes.keys()) - set(expected_physical.keys()))[:5]
        missing = sorted(set(expected_physical.keys()) - set(found_modes.keys()))[:5]
        raise ValueError(f"working set != expected extra={extra} missing={missing}")
    for p in gitonly_map.keys():
        if os.path.lexists(repo_root / p):
            raise ValueError(f"gitonly present {p}")
    all_oids = sorted(set(o for _, o in entries.values()))
    batch_in = ("\n".join(all_oids) + "\n").encode()
    for label, gdir in [("cand", cand_git), ("bare", bare_path)]:
        proc = subprocess.Popen(["git", f"--git-dir={gdir}", "--literal-pathspecs", "cat-file", "--batch-check"],
                                cwd=str(repo_root), env=env, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=False)
        try:
            out, err = proc.communicate(input=batch_in, timeout=120)
            ec = proc.returncode
        except subprocess.TimeoutExpired:
            try:
                proc.terminate()
            except Exception:
                pass
            try:
                out, err = proc.communicate(timeout=5)
                ec = proc.returncode
            except subprocess.TimeoutExpired:
                try:
                    proc.kill()
                except Exception:
                    pass
                out, err = proc.communicate()
                ec = proc.returncode
        (raw_dir / f"{seq_prefix}-batch-{label}-exit.txt").write_text(str(ec) + "\n")
        (raw_dir / f"{seq_prefix}-batch-{label}-stdout.bin").write_bytes(out or b"")
        (raw_dir / f"{seq_prefix}-batch-{label}-stderr.bin").write_bytes(err or b"")
        if ec != 0:
            raise ValueError(f"batchcheck {label} exit {ec}")
        lines = (out or b"").decode(errors="replace").splitlines()
        if len(lines) != len(all_oids):
            raise ValueError(f"batchcheck {label} rows {len(lines)} != {len(all_oids)}")
        for line in lines:
            parts = line.split()
            if len(parts) != 3 or parts[1] != "blob":
                raise ValueError(f"batchcheck {label} strict row invalid {line[:120]}")
            if parts[0] not in set(all_oids):
                raise ValueError(f"batchcheck {label} unknown OID")
            if " missing" in line:
                raise ValueError(f"batchcheck {label} missing")
    _req(cfg_data, ["state_authority", "orchestration"], "cfg")
    _req(cfg_data["state_authority"], ["architecture_approval_path"], "cfg.state_authority")
    for issue in ["2026-W34", "SP-efficient-llm-2026"]:
        srel = f"sources/{issue}/production-state.json"
        sp = repo_root / srel
        if not sp.is_file() or sp.is_symlink():
            raise ValueError(f"state missing {srel}")
        st = json.loads(sp.read_text())
        for k in ["lifecycle_state", "human_gates", "human_gate_provenance", "terminal_reason", "issue_id"]:
            if k not in st:
                raise ValueError(f"state {srel} missing {k}")
        if st["lifecycle_state"] != "ARCHITECTURE_ESTABLISHED":
            raise ValueError(f"lifecycle != ESTABLISHED {srel}")
        if st["human_gates"].get("architecture_review") != "pending":
            raise ValueError(f"gate not pending {srel}")
        if st["human_gate_provenance"].get("architecture_review") is not None:
            raise ValueError(f"provenance not null {srel}")
        if st["terminal_reason"] != "HUMAN_GATE_REACHED":
            raise ValueError(f"terminal mismatch {srel}")
        if st["issue_id"] != issue:
            raise ValueError(f"issue mismatch {srel}")
        prof_rel = f"sources/{issue}/production-profile.json"
        prof = json.loads((repo_root / prof_rel).read_text())
        if prof["paths"]["source_root"] != f"sources/{issue}":
            raise ValueError(f"profile source_root mismatch {issue}")
        src_root = repo_root / prof["paths"]["source_root"]
        appr = src_root / cfg_data["state_authority"]["architecture_approval_path"]
        if os.path.lexists(appr):
            raise ValueError(f"approval present {appr.relative_to(repo_root)}")
    return {"head": exp_head, "tree": exp_tree, "parent": exp_parent,
            "files": files_data, "total": len(files_data)}
