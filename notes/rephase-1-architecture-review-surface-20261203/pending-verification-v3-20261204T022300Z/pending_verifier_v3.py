#!/usr/bin/env python3
"""Packet-specific pending verifier v3 (FROZEN for root/independent review).
Read-only pending checks. No writers, no approval payloads, no validate_stage.
Fixes §14: parent-raw-root vs child/ subdir, blob-SHA1 from read bytes (no 12302 Git),
one strict batch, numeric raw names, input-manifest pins checked, source776 full,
nonsource exec-bit + pre/post preservation, module path+SHA assert, exact pre/post,
lexists approval absence, nested Git no-setsid escape.
"""
from __future__ import annotations
import argparse
import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import content_guard as guard


def die(raw: pathlib.Path, msg: str, code: int = 1) -> None:
    try:
        (raw / "failure.txt").write_text(msg + "\n")
    except Exception:
        pass
    print(f"FAIL: {msg}", file=sys.stderr)
    sys.exit(code)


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
    if raw.parent.exists() is False:
        print(f"parent raw root missing {raw.parent} STOP", file=sys.stderr)
        sys.exit(2)
    raw.mkdir(parents=True, exist_ok=False)
    (raw / "exclusive-marker.txt").write_text(
        f"pending-verifier-v3 issue={a.issue_id} pid={os.getpid()} utc={guard.utc_now()}\n")
    (raw / "argv.json").write_text(json.dumps(sys.argv, indent=2) + "\n")
    (raw / "cwd.txt").write_text(os.getcwd() + "\n")
    (raw / "pid.txt").write_text(str(os.getpid()) + "\n")
    (raw / "UTC-start.txt").write_text(guard.utc_now() + "\n")
    try:
        _run(a.issue_id, repo_root, bare_path, indep_path, manifest_path, raw)
    except SystemExit:
        raise
    except Exception as exc:
        try:
            (raw / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
        except Exception:
            pass
        print(f"FAIL exception {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)


def _run(issue_id: str, repo_root: pathlib.Path, bare_path: pathlib.Path,
         indep_path: pathlib.Path, manifest_path: pathlib.Path, raw: pathlib.Path) -> None:
    for bad in ["GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
                "GIT_CEILING_DIRECTORIES"]:
        if bad in os.environ:
            die(raw, f"inherited {bad} present; parent must scrub", 2)
    if os.environ.get("PYTHONDONTWRITEBYTECODE") != "1":
        die(raw, "PYTHONDONTWRITEBYTECODE!=1", 2)
    if os.environ.get("PYTHONPATH") != str(repo_root):
        die(raw, "PYTHONPATH must be exactly candidate", 2)
    if pathlib.Path(os.getcwd()).resolve() != repo_root:
        die(raw, "cwd must be candidate", 2)
    if issue_id not in ("2026-W34", "SP-efficient-llm-2026"):
        die(raw, "unknown issue", 2)
    env = dict(os.environ)
    env["GIT_NO_LAZY_FETCH"] = "1"
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    env["LC_ALL"] = "C"
    indep = json.loads(indep_path.read_text())
    for k in ["boundaries", "commit", "counts", "batchcheck", "remaining45", "new4"]:
        if k not in indep:
            die(raw, f"indep missing {k}", 6)
    exp_head = indep["boundaries"]["cand_HEAD"]
    if not (isinstance(exp_head, str) and len(exp_head) == 40):
        die(raw, "indep head shape invalid", 6)
    new4_rels = indep["new4"]["four_paths"]
    cand_git = repo_root / ".git"
    for rel in new4_rels:
        committed = guard.git_run(["show", f"{exp_head}:{rel}"], repo_root, env,
                                  cand_git, repo_root, 120, raw, f"010-new4-{new4_rels.index(rel):02d}")
        working_p = repo_root / rel
        if os.path.lexists(working_p) is False or not working_p.is_file() or working_p.is_symlink():
            die(raw, f"new4 working missing/alias {rel}", 6)
        if guard.sha256_bytes(working_p.read_bytes()) != guard.sha256_bytes(committed):
            die(raw, f"new4 committed!=working {rel}", 6)
    inclusion_rel = [r for r in new4_rels if "inclusion-inventory" in r][0]
    gitonly_rel = [r for r in new4_rels if "git-only-retained" in r][0]
    incl = json.loads((repo_root / inclusion_rel).read_text())
    gitonly = json.loads((repo_root / gitonly_rel).read_text())
    src_manifest = json.loads(manifest_path.read_text())
    cfg_data = json.loads((repo_root / "config/survey-production-v2.json").read_text())
    for k in ["counts", "files"]:
        if k not in incl:
            die(raw, f"inclusion missing {k}", 6)
    for k in ["count", "files"]:
        if k not in gitonly:
            die(raw, f"gitonly missing {k}", 6)
    for k in ["files", "intended_files"]:
        if k not in src_manifest:
            die(raw, f"source-manifest missing {k}", 6)
    for k in ["state_authority", "orchestration"]:
        if k not in cfg_data:
            die(raw, f"cfg missing {k}", 6)
    (raw / "mechanical-pins.json").write_text(json.dumps(
        {"indep": str(indep_path), "manifest": str(manifest_path),
         "head": exp_head, "tree": indep["commit"]["tree"]}, indent=2) + "\n")
    try:
        before = guard.observe_full(repo_root, bare_path, indep, incl, gitonly,
                                    src_manifest, cfg_data, env, raw, "pre")
    except Exception as exc:
        die(raw, f"pre-observation FAILED: {type(exc).__name__}: {exc}", 6)
    (raw / "before-count.txt").write_text(str(before["total"]) + "\n")
    sys.path.insert(0, str(repo_root))
    import scripts.survey_human_gate_v2 as hg
    import scripts.survey_production_v2 as core
    hg_path = pathlib.Path(hg.__file__).resolve()
    core_path = pathlib.Path(core.__file__).resolve()
    exp_hg = (repo_root / "scripts/survey_human_gate_v2.py").resolve()
    exp_core = (repo_root / "scripts/survey_production_v2.py").resolve()
    (raw / "hg-file.txt").write_text(str(hg_path) + "\n")
    (raw / "core-file.txt").write_text(str(core_path) + "\n")
    hg_sha = guard.sha256_file(hg_path)
    core_sha = guard.sha256_file(core_path)
    (raw / "hg-sha.txt").write_text(hg_sha + "\n")
    (raw / "core-sha.txt").write_text(core_sha + "\n")
    if hg_path != exp_hg:
        die(raw, f"hg path != pinned {hg_path} vs {exp_hg}", 7)
    if core_path != exp_core:
        die(raw, f"core path != pinned {core_path} vs {exp_core}", 7)
    if "scripts/survey_human_gate_v2.py" not in src_manifest["files"]:
        die(raw, "hg not in source manifest", 7)
    if "scripts/survey_production_v2.py" not in src_manifest["files"]:
        die(raw, "core not in source manifest", 7)
    if hg_sha != src_manifest["files"]["scripts/survey_human_gate_v2.py"]["sha256"]:
        die(raw, "hg SHA != frozen manifest", 7)
    if core_sha != src_manifest["files"]["scripts/survey_production_v2.py"]["sha256"]:
        die(raw, "core SHA != frozen manifest", 7)
    cfg = core.load_json(repo_root / "config/survey-production-v2.json")
    state_rel = ("sources/2026-W34/production-state.json" if issue_id == "2026-W34"
                 else "sources/SP-efficient-llm-2026/production-state.json")
    state_path = repo_root / state_rel
    (raw / "state-path.txt").write_text(str(state_path) + "\n")
    state, profile, source_root = hg._state_context(repo_root, cfg, state_path)
    hg._dm022_require_ready(repo_root, state_path)
    hg._validate_gate_pending(state, "ARCHITECTURE_REVIEW")
    artifacts = hg._validate_pending_gate_surface(repo_root, cfg, state, profile, "ARCHITECTURE_REVIEW")
    if not (isinstance(artifacts, list) and len(artifacts) == 3):
        die(raw, "surface artifacts != 3 list", 7)
    for row in artifacts:
        for k in ["name", "path", "sha256"]:
            if k not in row:
                die(raw, f"artifact row missing {k}", 7)
    (raw / "operator-surface-artifacts.json").write_text(json.dumps(
        {"label": "supplemental operator read-only surface check (NOT direct approval, NOT invalidation)",
         "artifacts": artifacts}, indent=2) + "\n")
    reviewed_state = hg._authority(repo_root, state_path)
    for k in ["path", "sha256"]:
        if k not in reviewed_state:
            die(raw, f"reviewed_state missing {k}", 7)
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
    if os.path.lexists(approval_path):
        die(raw, f"approval present (lexists) {approval_path}", 7)
    (raw / "state-guard.json").write_text(json.dumps(
        {"lifecycle": state.get("lifecycle_state"), "gate": "pending",
         "provenance_null": True, "terminal": state.get("terminal_reason"),
         "approval_absent_lexists": True}, indent=2) + "\n")
    try:
        after = guard.observe_full(repo_root, bare_path, indep, incl, gitonly,
                                   src_manifest, cfg_data, env, raw, "post")
    except Exception as exc:
        die(raw, f"post-observation FAILED after child0 (fail-closed): {type(exc).__name__}: {exc}", 8)
    if set(before["files"].keys()) != set(after["files"].keys()):
        die(raw, "working set changed after project calls", 8)
    for p, b in before["files"].items():
        a2 = after["files"][p]
        if b != a2:
            die(raw, f"working bytes/mode changed {p}", 8)
    if after["head"] != exp_head:
        die(raw, "HEAD moved after", 8)
    (raw / "summary.json").write_text(json.dumps(
        {"issue": issue_id, "head": exp_head, "commit": commit_sha,
         "work_branch": work_branch, "artifacts": len(artifacts),
         "physical": len(before["files"])}, indent=2) + "\n")
    (raw / "UTC-end.txt").write_text(guard.utc_now() + "\n")
    print(json.dumps({"issue": issue_id, "commit": commit_sha, "artifacts": len(artifacts)}))


if __name__ == "__main__":
    main()
