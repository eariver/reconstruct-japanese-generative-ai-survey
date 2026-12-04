#!/usr/bin/env python3
"""Packet-specific pending verifier v2 (FROZEN for root/independent review; DO NOT EXECUTE project child yet).
Read-only pending checks only. No writers, no approval payloads, no validate_stage.
Existing APIs (actual signatures from scripts/survey_human_gate_v2.py):
  _state_context(repo_root: Path, cfg: dict, state_path: Path) -> (state, profile, source_root)
  _dm022_require_ready(repo_root: Path, state_path: Path) -> None
  _validate_gate_pending(state: dict, gate: str) -> None
  _validate_pending_gate_surface(repo_root, cfg, state, profile, gate) -> list[dict]
  _authority(repo_root: Path, path: Path) -> dict[str,str]
  _review_commit(repo_root, override: str|None, work_branch: str, reviewed_state, reviewed_artifacts) -> str
  _require_expected_branch_head(repo_root, work_branch: str, expected_branch_head: str) -> None
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import content_guard as guard


def die(raw: pathlib.Path, msg: str, code: int = 1) -> None:
    (raw / "failure.txt").write_text(msg + "\n")
    print(f"FAIL: {msg}", file=sys.stderr)
    sys.exit(code)


def require_keys(d: dict, keys: list[str], label: str, raw: pathlib.Path) -> None:
    for k in keys:
        if k not in d:
            die(raw, f"{label} missing required key: {k}", 6)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--issue-id", required=True)
    ap.add_argument("--repo-root", required=True)
    ap.add_argument("--bare-path", required=True)
    ap.add_argument("--indep-machine", required=True)
    ap.add_argument("--source-manifest", required=True)
    ap.add_argument("--raw-dir", required=True)
    a = ap.parse_args()
    repo_root = pathlib.Path(a.repo_root).resolve()
    bare_path = pathlib.Path(a.bare_path).resolve()
    indep_path = pathlib.Path(a.indep_machine).resolve()
    manifest_path = pathlib.Path(a.source_manifest).resolve()
    raw = pathlib.Path(a.raw_dir)
    if raw.exists():
        print(f"RAW exists STOP {raw}", file=sys.stderr)
        sys.exit(2)
    raw.mkdir(parents=True, exist_ok=False)
    (raw / "exclusive-marker.txt").write_text(
        f"pending-verifier-v2 issue={a.issue_id} pid={os.getpid()} utc={guard.utc_now()}\n")
    (raw / "argv.json").write_text(json.dumps(sys.argv, indent=2) + "\n")
    (raw / "cwd.txt").write_text(os.getcwd() + "\n")
    (raw / "pid.txt").write_text(str(os.getpid()) + "\n")
    (raw / "UTC-start.txt").write_text(guard.utc_now() + "\n")
    try:
        _run(a.issue_id, repo_root, bare_path, indep_path, manifest_path, raw)
    except SystemExit:
        raise
    except Exception as exc:
        (raw / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
        print(f"FAIL exception {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)


def _run(issue_id: str, repo_root: pathlib.Path, bare_path: pathlib.Path,
         indep_path: pathlib.Path, manifest_path: pathlib.Path, raw: pathlib.Path) -> None:
    # Child env must already be scrubbed by parent; verify, do not repair.
    for bad in ["GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
                "GIT_CEILING_DIRECTORIES"]:
        if bad in os.environ:
            die(raw, f"inherited {bad} present; parent must scrub", 2)
    if os.environ.get("PYTHONDONTWRITEBYTECODE") != "1":
        die(raw, "PYTHONDONTWRITEBYTECODE!=1", 2)
    exp_pythonpath = str(repo_root)
    if os.environ.get("PYTHONPATH") != exp_pythonpath:
        die(raw, f"PYTHONPATH must be exactly candidate {exp_pythonpath}", 2)
    if pathlib.Path(os.getcwd()).resolve() != repo_root:
        die(raw, f"cwd must be candidate {repo_root}", 2)
    if issue_id not in ("2026-W34", "SP-efficient-llm-2026"):
        die(raw, f"unknown issue {issue_id}", 2)

    cand_git = repo_root / ".git"
    # .git independent validated before any Git.
    if not cand_git.is_dir() or cand_git.is_symlink():
        die(raw, ".git not independent ordinary dir", 5)
    if (cand_git / "commondir").exists() or (cand_git / "objects/info/alternates").exists():
        die(raw, ".git has commondir/alternates", 5)
    if not bare_path.is_dir() or bare_path.is_symlink():
        die(raw, "bare not independent ordinary dir", 5)
    if (bare_path / "objects/info/alternates").exists():
        die(raw, "bare has alternates", 5)

    env = dict(os.environ)
    env["GIT_NO_LAZY_FETCH"] = "1"
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    env["LC_ALL"] = "C"

    def git(args: list[str], cwd: pathlib.Path, git_dir: pathlib.Path,
            work_tree: pathlib.Path | None, deadline: int, name: str) -> bytes:
        base = ["git", f"--git-dir={git_dir}"]
        if work_tree is not None:
            base.append(f"--work-tree={work_tree}")
        base.append("--literal-pathspecs")
        base.extend(args)
        r = guard.run_supervised(base, cwd, env, deadline, raw, name, 5)
        if r["timeout"]:
            die(raw, f"git timeout {name}", 3)
        if r["exit"] != 0:
            die(raw, f"git exit {r['exit']} {name}: {r['stderr'][:2000]!r}", 4)
        return r["stdout"]

    # Mechanical expectations only; strict shapes, no get() fallback.
    indep = json.loads(indep_path.read_text())
    require_keys(indep, ["boundaries", "commit", "counts", "tree_modes", "new4", "remaining45"], "indep", raw)
    require_keys(indep["boundaries"], ["cand_HEAD"], "indep.boundaries", raw)
    require_keys(indep["commit"], ["tree", "parent"], "indep.commit", raw)
    require_keys(indep["counts"], ["tree_total"], "indep.counts", raw)
    exp_head: str = indep["boundaries"]["cand_HEAD"]
    exp_tree: str = indep["commit"]["tree"]
    exp_parent: str = indep["commit"]["parent"]
    exp_total: int = indep["counts"]["tree_total"]
    exp_distinct: int = indep["batchcheck"]["distinct"]
    exp45: int = indep["remaining45"]["total"]
    new4_rels: list[str] = indep["new4"]["four_paths"]
    if not (isinstance(exp_head, str) and len(exp_head) == 40):
        die(raw, "indep head shape invalid", 6)
    (raw / "mechanical-pins.json").write_text(json.dumps(
        {"indep": str(indep_path), "manifest": str(manifest_path),
         "head": exp_head, "tree": exp_tree, "parent": exp_parent,
         "tree_total": exp_total, "distinct": exp_distinct, "gitonly": exp45,
         "new4": new4_rels}, indent=2) + "\n")

    # HEAD/parent/tree bound.
    head = git(["rev-parse", "--verify", "HEAD"], repo_root, cand_git, repo_root, 60, "pre-HEAD").decode().strip()
    if head != exp_head:
        die(raw, f"HEAD {head} != expected {exp_head}", 6)
    tree = git(["rev-parse", "--verify", "HEAD^{tree}"], repo_root, cand_git, repo_root, 60, "pre-tree").decode().strip()
    if tree != exp_tree:
        die(raw, "tree mismatch", 6)
    body = git(["cat-file", "-p", "HEAD"], repo_root, cand_git, repo_root, 60, "pre-catfile").decode()
    if f"tree {exp_tree}" not in body or f"parent {exp_parent}" not in body:
        die(raw, "catfile parent/tree mismatch", 6)

    # Local/bare/tracking refs + origin endpoint bound.
    cand_ref_raw = git(["show-ref"], repo_root, cand_git, repo_root, 60, "pre-cand-showref")
    bare_ref_raw = git(["show-ref"], repo_root, bare_path, None, 60, "pre-bare-showref")
    cand_refs = cand_ref_raw.decode()
    bare_refs = bare_ref_raw.decode()
    (raw / "cand-showref.txt").write_text(cand_refs)
    (raw / "bare-showref.txt").write_text(bare_refs)
    for br in ["refs/heads/weekly/2026-W34-v2-work", "refs/heads/special/efficient-llm-2026-work"]:
        if f"{exp_head} {br}" not in cand_refs:
            die(raw, f"candidate missing {br} at snapshot", 6)
        if f"{exp_head} {br}" not in bare_refs:
            die(raw, f"bare missing {br} at snapshot", 6)
    if f"{exp_parent} refs/heads/retained-source/deaa" not in bare_refs:
        die(raw, "bare retained-source/deaa mismatch", 6)
    cfg_txt = git(["config", "--local", "--list"], repo_root, cand_git, repo_root, 60, "pre-config").decode()
    (raw / "cand-config.txt").write_text(cfg_txt)
    bare_abs = str(bare_path)
    if f"remote.origin.url={bare_abs}" not in cfg_txt:
        die(raw, "origin endpoint not absolute sibling bare", 6)
    # Tracking refs must exist after successful push (retention summary w34/sp true).
    for tr in ["refs/remotes/origin/weekly/2026-W34-v2-work", "refs/remotes/origin/special/efficient-llm-2026-work"]:
        if tr not in cand_refs:
            die(raw, f"tracking absent {tr}", 6)
        rp = git(["rev-parse", "--verify", tr], repo_root, cand_git, repo_root, 60,
                 "pre-track-" + tr.split("/")[-1]).decode().strip()
        if rp != exp_head:
            die(raw, f"tracking {tr} != snapshot", 6)

    # Retained inventories must match committed bytes BEFORE parsing.
    for rel in new4_rels:
        committed = git(["show", f"{exp_head}:{rel}"], repo_root, cand_git, repo_root, 120, "commit-show-" + rel.replace("/", "_")[:80])
        working_p = repo_root / rel
        if not working_p.is_file() or working_p.is_symlink():
            die(raw, f"new4 working missing/unsafe {rel}", 6)
        working = working_p.read_bytes()
        if guard.sha256_bytes(working) != guard.sha256_bytes(committed):
            die(raw, f"new4 committed!=working {rel}", 6)
    # Now parse strictly (no fallback).
    inclusion_rel = [r for r in new4_rels if "inclusion-inventory" in r][0]
    gitonly_rel = [r for r in new4_rels if "git-only-retained" in r][0]
    omission_rel = [r for r in new4_rels if "omission-inventory" in r][0]
    incl = json.loads((repo_root / inclusion_rel).read_text())
    require_keys(incl, ["counts", "files"], "inclusion", raw)
    require_keys(incl["counts"], ["inclusion_rows"], "inclusion.counts", raw)
    if len(incl["files"]) != incl["counts"]["inclusion_rows"]:
        die(raw, "inclusion length != counts", 6)
    gitonly = json.loads((repo_root / gitonly_rel).read_text())
    require_keys(gitonly, ["count", "files"], "gitonly", raw)
    if len(gitonly["files"]) != gitonly["count"]:
        die(raw, "gitonly length != count", 6)
    if gitonly["count"] != exp45:
        die(raw, "gitonly count != indep remaining45", 6)
    omission = json.loads((repo_root / omission_rel).read_text())
    require_keys(omission, ["counts", "files"], "omission", raw)

    # Full commit tree read via Git only verified bare/path.
    cand_ls = git(["ls-tree", "-r", "-z", exp_head], repo_root, cand_git, repo_root, 300, "lstree-cand")
    bare_ls = git(["ls-tree", "-r", "-z", exp_head], repo_root, bare_path, None, 300, "lstree-bare")
    if cand_ls != bare_ls:
        die(raw, "ls-tree cand!=bare", 6)
    entries: dict[str, tuple[str, str]] = {}
    for e in cand_ls.split(b"\0"):
        if not e:
            continue
        meta, p = e.split(b"\t", 1)
        mode, typ, oid = meta.decode("ascii").split()
        path = p.decode("utf-8")
        if typ != "blob" or mode not in ("100644", "100755"):
            die(raw, f"tree non-regular {path} {mode} {typ}", 6)
        entries[path] = (mode, oid)
    if len(entries) != exp_total:
        die(raw, f"tree total {len(entries)} != {exp_total}", 6)
    if len(set(o for _, o in entries.values())) != exp_distinct:
        die(raw, "distinct OID mismatch", 6)
    # Cross-check inclusion+gitonly+new4 == tree.
    incl_map = {r["path"]: (r["mode"], r["oid"]) for r in incl["files"]}
    if len(incl_map) != len(incl["files"]):
        die(raw, "inclusion duplicate paths", 6)
    gitonly_map = {r["path"]: (r["mode"], r["oid"]) for r in gitonly["files"]}
    for p, (m, o) in list(incl_map.items()) + [(r, tuple((repo_root / r).stat())) for r in []]:
        pass
    for p, (m, o) in incl_map.items():
        if p not in entries or entries[p] != (m, o):
            die(raw, f"inclusion/tree mismatch {p}", 6)
    for p, (m, o) in gitonly_map.items():
        if p not in entries or entries[p] != (m, o):
            die(raw, f"gitonly/tree mismatch {p}", 6)
    for rel in new4_rels:
        if rel not in entries:
            die(raw, f"new4 absent from tree {rel}", 6)
    if len(incl_map) + len(gitonly_map) + len(new4_rels) != exp_total:
        die(raw, "12298+45+4 != tree_total", 6)

    # Source776 frozen manifest strict schema, no rebaseline.
    sm = json.loads(manifest_path.read_text())
    require_keys(sm, ["files", "intended_files"], "source-manifest", raw)
    if sm["intended_files"] != 776 or len(sm["files"]) != 776:
        die(raw, "source manifest 776 shape invalid", 6)
    for spath, srow in sm["files"].items():
        require_keys(srow, ["bytes", "git_mode", "kind", "physical_mode", "sha256"], f"src {spath}", raw)
        if srow["kind"] != "file":
            die(raw, f"src kind not file {spath}", 6)
        if srow["git_mode"] not in ("100644", "100755"):
            die(raw, f"src git_mode invalid {spath}", 6)
        if spath not in entries:
            die(raw, f"src absent from tree {spath}", 6)
        if entries[spath][0] != srow["git_mode"]:
            die(raw, f"src tree mode mismatch {spath}", 6)

    # All 12302 physical bytes checked against Git blob hashes before project calls.
    expected_physical = dict(incl_map)
    for rel in new4_rels:
        expected_physical[rel] = entries[rel]
    if len(expected_physical) != exp_total - exp45:
        die(raw, "physical set size != 12302", 6)
    # No undescribed extra/alias files/caches; retain expected mode baseline from prior inclusion.
    found: dict[str, str] = {}
    for dirpath, dirnames, filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames:
            dirnames.remove(".git")
        # Any symlink dir entry is a finding.
        for d in list(dirnames):
            full = pathlib.Path(dirpath) / d
            if full.is_symlink():
                die(raw, f"symlink dir {full.relative_to(repo_root)}", 6)
        for fn in filenames:
            full = pathlib.Path(dirpath) / fn
            rel = full.relative_to(repo_root).as_posix()
            if full.is_symlink():
                die(raw, f"symlink file {rel}", 6)
            st = full.stat()
            import stat as statmod
            if not statmod.S_ISREG(st.st_mode):
                die(raw, f"non-regular {rel}", 6)
            found[rel] = oct(st.st_mode & 0o777)
    if set(found.keys()) != set(expected_physical.keys()):
        only_extra = sorted(set(found.keys()) - set(expected_physical.keys()))[:10]
        only_missing = sorted(set(expected_physical.keys()) - set(found.keys()))[:10]
        die(raw, f"working set != expected extra={only_extra} missing={only_missing}", 6)
    before_sha: dict[str, str] = {}
    for rel, (expmode, expoid) in expected_physical.items():
        full = repo_root / rel
        data = full.read_bytes()
        before_sha[rel] = guard.sha256_bytes(data)
        # Git blob identity via hash-object (no caller-rehashed baseline; compare to tree OID).
        ho = git(["hash-object", "--", rel], repo_root, cand_git, repo_root, 60,
                 "hash-" + rel.replace("/", "_")[-60:])
        # hash-object with work-tree path needs cwd-relative; use explicit work-tree above.
        # Output is single OID.
        if ho.decode().strip() != expoid:
            die(raw, f"working bytes != tree OID {rel}", 6)
        # Exact physical source modes: source776 from frozen manifest, others 664/775.
        if rel in sm["files"]:
            if found[rel] != sm["files"][rel]["physical_mode"]:
                die(raw, f"physical mode mismatch src {rel} {found[rel]}", 6)
        else:
            want = "0o775" if expmode == "100755" else "0o664"
            if found[rel] != want:
                die(raw, f"physical mode mismatch {rel} {found[rel]} != {want}", 6)
    # 45 Git-only absent but blobs available both DBs.
    for p in gitonly_map.keys():
        if (repo_root / p).exists() or (repo_root / p).is_symlink() or os.path.lexists(repo_root / p):
            die(raw, f"gitonly present in worktree {p}", 6)
    all_oids = sorted(set(o for _, o in entries.values()))
    batch_in = ("\n".join(all_oids) + "\n").encode()
    (raw / "batchcheck-stdin.txt").write_text(f"{len(all_oids)} oids\n")
    import subprocess as sp
    for label, gdir, cwd in [("cand", cand_git, repo_root), ("bare", bare_path, repo_root)]:
        proc = sp.Popen(["git", f"--git-dir={gdir}", "--literal-pathspecs",
                         "cat-file", "--batch-check"],
                        cwd=str(cwd), env=env, stdin=sp.PIPE,
                        stdout=sp.PIPE, stderr=sp.PIPE, start_new_session=True)
        out, err = proc.communicate(input=batch_in, timeout=300)
        (raw / f"batchcheck-{label}-exit.txt").write_text(str(proc.returncode) + "\n")
        (raw / f"batchcheck-{label}-stdout.bin").write_bytes(out)
        (raw / f"batchcheck-{label}-stderr.bin").write_bytes(err)
        if proc.returncode != 0:
            die(raw, f"batchcheck {label} exit {proc.returncode}", 6)
        missing = [l for l in out.decode(errors='replace').splitlines() if " missing" in l]
        if missing:
            die(raw, f"batchcheck {label} missing {len(missing)}", 6)
    (raw / "before-sha-count.txt").write_text(str(len(before_sha)) + "\n")

    # Project read-only calls (actual signatures). No writers/validate_stage.
    sys.path.insert(0, str(repo_root))
    import scripts.survey_human_gate_v2 as hg
    import scripts.survey_production_v2 as core
    (raw / "hg-file.txt").write_text(str(pathlib.Path(hg.__file__).resolve()) + "\n")
    (raw / "core-file.txt").write_text(str(pathlib.Path(core.__file__).resolve()) + "\n")
    (raw / "hg-sha.txt").write_text(guard.sha256_file(pathlib.Path(hg.__file__).resolve()) + "\n")
    (raw / "core-sha.txt").write_text(guard.sha256_file(pathlib.Path(core.__file__).resolve()) + "\n")
    cfg = core.load_json(repo_root / "config/survey-production-v2.json")
    state_rel = ("sources/2026-W34/production-state.json" if issue_id == "2026-W34"
                 else "sources/SP-efficient-llm-2026/production-state.json")
    state_path = repo_root / state_rel
    (raw / "state-path.txt").write_text(str(state_path) + "\n")
    state, profile, source_root = hg._state_context(repo_root, cfg, state_path)
    hg._dm022_require_ready(repo_root, state_path)
    hg._validate_gate_pending(state, "ARCHITECTURE_REVIEW")
    artifacts = hg._validate_pending_gate_surface(repo_root, cfg, state, profile, "ARCHITECTURE_REVIEW")
    (raw / "operator-surface-artifacts.json").write_text(json.dumps(
        {"label": "supplemental operator read-only surface check (NOT direct approval, NOT invalidation)",
         "artifacts": artifacts}, indent=2) + "\n")
    reviewed_state = hg._authority(repo_root, state_path)
    work_branch = profile["paths"]["work_branch"]
    commit_sha = hg._review_commit(repo_root, exp_head, work_branch, reviewed_state, artifacts)
    if commit_sha != exp_head:
        die(raw, "review_commit != snapshot", 7)
    hg._require_expected_branch_head(repo_root, work_branch, exp_head)
    (raw / "operator-branch-observation.txt").write_text(
        f"labelled operator stale-surface observation (NOT rewritten requirement): {work_branch} == {exp_head}\n")
    if state.get("lifecycle_state") != "ARCHITECTURE_ESTABLISHED":
        die(raw, "lifecycle != ARCHITECTURE_ESTABLISHED", 7)
    if state.get("human_gates", {}).get("architecture_review") != "pending":
        die(raw, "architecture_review not pending", 7)
    if state.get("human_gate_provenance", {}).get("architecture_review") is not None:
        die(raw, "provenance not null", 7)
    if state.get("terminal_reason") != "HUMAN_GATE_REACHED":
        die(raw, "terminal_reason mismatch", 7)
    approval_path = source_root / cfg["state_authority"]["architecture_approval_path"]
    if approval_path.exists():
        die(raw, f"approval already exists {approval_path}", 7)
    (raw / "state-guard.json").write_text(json.dumps(
        {"lifecycle": state.get("lifecycle_state"), "gate": state.get("human_gates", {}).get("architecture_review"),
         "provenance_null": True, "terminal": state.get("terminal_reason"),
         "approval_absent": str(approval_path)}, indent=2) + "\n")

    # Guarded full working/source inventory on return: full before/after content, not status-only.
    for rel, old_sha in before_sha.items():
        data = (repo_root / rel).read_bytes()
        if guard.sha256_bytes(data) != old_sha:
            die(raw, f"working changed after project calls {rel}", 8)
    head2 = git(["rev-parse", "--verify", "HEAD"], repo_root, cand_git, repo_root, 60, "post-HEAD").decode().strip()
    if head2 != exp_head:
        die(raw, "HEAD moved after", 8)
    (raw / "summary.json").write_text(json.dumps(
        {"issue": issue_id, "head": exp_head, "tree": exp_tree, "commit": commit_sha,
         "work_branch": work_branch, "artifacts": len(artifacts),
         "physical": len(before_sha), "gitonly": len(gitonly_map)}, indent=2) + "\n")
    (raw / "UTC-end.txt").write_text(guard.utc_now() + "\n")
    print(json.dumps({"issue": issue_id, "commit": commit_sha, "artifacts": len(artifacts)}))


if __name__ == "__main__":
    main()
