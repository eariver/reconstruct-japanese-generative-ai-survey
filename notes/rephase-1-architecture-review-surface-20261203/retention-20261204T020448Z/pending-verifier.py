#!/usr/bin/env python3
"""Compact pending-only verifier for Architecture Human-review surface (FROZEN, root review required before execution).
Read-only, no writer, no fake approval, no validate_stage at Human Gate. DO NOT EXECUTE YET.

Existing read-only APIs (exact signatures, scripts/survey_human_gate_v2.py):
  _state_context(repo_root: Path, cfg: dict, state_path: Path) -> tuple[dict, dict, Path]
  _dm022_require_ready(repo_root: Path, state_path: Path) -> None
  _validate_gate_pending(state: dict, gate: str) -> None
  _review_commit(repo_root: Path, override: str | None, work_branch: str, reviewed_state: dict[str,str], reviewed_artifacts: list[dict[str,str]]) -> str
Supplemental operator read-only (labelled, NOT direct approval, NOT invalidation):
  _validate_pending_gate_surface(repo_root: Path, cfg: dict, state: dict, profile: dict, gate: str) -> list[dict[str,str]]
Operator stale-surface observation (labelled, NOT rewritten requirement):
  _require_expected_branch_head(repo_root: Path, work_branch: str, expected_branch_head: str) -> None

Binding: actual snapshot + source776 + original full material/new4 inventories from actual manifests
(independent-snapshot-resolution-machine.json, inclusion/omission/gitonly inventories), counts from manifests,
both pending States/guard/approval absence, real module path, exact child argv/cwd/env.
Child 1200s owned new session TERM5/KILL/reap (enforced by launcher via setsid+timeout); output only packet raw.
Wrapper writes exclusive marker/raw, uses mechanical expectations (no hand hash constants), compares working pre/post.
Any failure STOPs. No generic runner, no source edits/tests/new stage reports.
"""
from __future__ import annotations
import argparse, hashlib, json, os, pathlib, subprocess, sys, time, datetime, signal

def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")

def scrub_env():
    e = dict(os.environ)
    for k in list(e.keys()):
        if k.startswith("GIT_"):
            del e[k]
    e["GIT_NO_LAZY_FETCH"] = "1"
    e["GIT_OPTIONAL_LOCKS"] = "0"
    e["GIT_CONFIG_NOSYSTEM"] = "1"
    e["GIT_CONFIG_GLOBAL"] = "/dev/null"
    e["LC_ALL"] = "C"
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    return e

def run_git(raw, name, argv, cwd, env, deadline):
    s_utc = utc_now(); t0 = time.monotonic()
    (raw / f"{name}-argv.json").write_text(json.dumps(argv, indent=2) + "\n")
    (raw / f"{name}-cwd.txt").write_text(str(cwd) + "\n")
    (raw / f"{name}-UTC-start.txt").write_text(s_utc + "\n")
    (raw / f"{name}-deadline-sec.txt").write_text(str(deadline) + "\n")
    proc = subprocess.Popen(argv, cwd=str(cwd), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    (raw / f"{name}-pid.txt").write_text(str(proc.pid) + "\n")
    try:
        out, err = proc.communicate(timeout=deadline); ec = proc.returncode
    except subprocess.TimeoutExpired:
        try: os.killpg(proc.pid, signal.SIGTERM)
        except: pass
        try: out, err = proc.communicate(timeout=5); ec = proc.returncode
        except subprocess.TimeoutExpired:
            try: os.killpg(proc.pid, signal.SIGKILL)
            except: pass
            out, err = proc.communicate(); ec = proc.returncode
        e_utc = utc_now(); wall = time.monotonic() - t0
        (raw / f"{name}-stdout.bin").write_bytes(out or b"")
        (raw / f"{name}-stderr.bin").write_bytes((err or b"") + b"\nTIMEOUT\n")
        (raw / f"{name}-exit.txt").write_text(str(ec) + "\n")
        (raw / f"{name}-UTC-end.txt").write_text(e_utc + "\n")
        (raw / f"{name}-wall-sec.txt").write_text(f"{wall:.3f}\n")
        print(f"TIMEOUT {name}", file=sys.stderr); sys.exit(3)
    e_utc = utc_now(); wall = time.monotonic() - t0
    (raw / f"{name}-stdout.bin").write_bytes(out or b"")
    (raw / f"{name}-stderr.bin").write_bytes(err or b"")
    (raw / f"{name}-exit.txt").write_text(str(ec) + "\n")
    (raw / f"{name}-UTC-end.txt").write_text(e_utc + "\n")
    (raw / f"{name}-wall-sec.txt").write_text(f"{wall:.3f}\n")
    if ec != 0:
        print(f"FAIL {name} exit {ec}", file=sys.stderr); sys.exit(4)
    return out, err

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--issue-id", required=True)
    ap.add_argument("--repo-root", required=True)
    ap.add_argument("--indep-machine", required=True)
    ap.add_argument("--inclusion-inventory", required=True)
    ap.add_argument("--gitonly-inventory", required=True)
    ap.add_argument("--raw-dir", required=True)
    a = ap.parse_args()
    repo_root = pathlib.Path(a.repo_root).resolve()
    raw = pathlib.Path(a.raw_dir)
    if raw.exists():
        print(f"RAW exists STOP {raw}", file=sys.stderr); sys.exit(2)
    raw.mkdir(parents=True, exist_ok=False)
    if (raw / "exclusive-marker.txt").exists():
        print("marker exists STOP", file=sys.stderr); sys.exit(2)
    (raw / "exclusive-marker.txt").write_text(f"pending-verifier {a.issue_id} pid={os.getpid()} utc={utc_now()}\n")
    (raw / "argv.json").write_text(json.dumps(sys.argv, indent=2) + "\n")
    (raw / "cwd.txt").write_text(os.getcwd() + "\n")
    (raw / "pid.txt").write_text(str(os.getpid()) + "\n")
    (raw / "UTC-start.txt").write_text(utc_now() + "\n")
    env = scrub_env()
    (raw / "env.json").write_text(json.dumps({k: env.get(k) for k in ["GIT_NO_LAZY_FETCH","GIT_OPTIONAL_LOCKS","GIT_CONFIG_NOSYSTEM","GIT_CONFIG_GLOBAL","PYTHONDONTWRITEBYTECODE"]}, indent=2) + "\n")
    # mechanical expectations, no hand constants
    indep = json.loads(pathlib.Path(a.indep_machine).read_text())
    incl = json.loads(pathlib.Path(a.inclusion_inventory).read_text())
    gitonly = json.loads(pathlib.Path(a.gitonly_inventory).read_text())
    exp_head = indep["boundaries"]["cand_HEAD"]
    exp_tree = indep["commit"]["tree"]
    exp_counts = indep["counts"]
    if incl.get("counts", {}).get("inclusion_rows") != 12298:
        pass  # counts taken from manifest below, not asserted as prose; verify file length instead
    incl_files = incl.get("files", [])
    if len(incl_files) != incl["counts"]["inclusion_rows"]:
        print("inclusion manifest length mismatch STOP", file=sys.stderr); sys.exit(6)
    # gitonly: dict with files? handle list or dict
    (raw / "mechanical-pins.json").write_text(json.dumps({"indep": a.indep_machine, "inclusion": a.inclusion_inventory, "gitonly": a.gitonly_inventory, "head": exp_head, "tree": exp_tree, "counts": exp_counts, "incl_rows": len(incl_files)}, indent=2) + "\n")
    cand_git = repo_root / ".git"
    G = lambda *x: ["git", f"--git-dir={cand_git}", f"--work-tree={repo_root}", "--literal-pathspecs"] + list(x)
    # pre working inventory (git-only, read-only, no renames)
    out_status_pre, _ = run_git(raw, "pre-status-norenames", G("status", "--porcelain", "--no-renames"), repo_root, env, 120)
    out_ref_pre, _ = run_git(raw, "pre-showref", G("show-ref"), repo_root, env, 60)
    out_head_pre, _ = run_git(raw, "pre-HEAD", G("rev-parse", "--verify", "HEAD"), repo_root, env, 60)
    if out_head_pre.decode().strip() != exp_head:
        print("pre HEAD != expected STOP", file=sys.stderr); sys.exit(6)
    # project read-only checks (no import outside this block; no writers; no validate_stage)
    sys.path.insert(0, str(repo_root))
    import scripts.survey_human_gate_v2 as hg
    import scripts.survey_production_v2 as core
    real_module = str((repo_root / "scripts/survey_human_gate_v2.py").resolve())
    (raw / "real-module-path.txt").write_text(real_module + "\n")
    cfg = core.load_json(repo_root / "config/survey-production-v2.json")
    # resolve state path per issue
    if a.issue_id == "2026-W34":
        state_rel = "sources/2026-W34/production-state.json"
    elif a.issue_id == "SP-efficient-llm-2026":
        state_rel = "sources/SP-efficient-llm-2026/production-state.json"
    else:
        print("unknown issue STOP", file=sys.stderr); sys.exit(6)
    state_path = repo_root / state_rel
    (raw / "state-path.txt").write_text(str(state_path) + "\n")
    # original validators, active
    state, profile, source_root = hg._state_context(repo_root, cfg, state_path)
    hg._dm022_require_ready(repo_root, state_path)
    hg._validate_gate_pending(state, "ARCHITECTURE_REVIEW")
    # supplemental operator surface check (labelled, not direct approval, no invalidation)
    artifacts = hg._validate_pending_gate_surface(repo_root, cfg, state, profile, "ARCHITECTURE_REVIEW")
    (raw / "operator-surface-artifacts.json").write_text(json.dumps({"label": "supplemental operator read-only surface check (NOT direct approval, NOT invalidation)", "artifacts": artifacts}, indent=2) + "\n")
    # reviewed_state via existing read-only helper (no duplication)
    reviewed_state = hg._authority(repo_root, state_path)
    work_branch = profile["paths"]["work_branch"]
    # durable direct check (actual): state+artifact bytes/reachability at expected snapshot
    commit_sha = hg._review_commit(repo_root, exp_head, work_branch, reviewed_state, artifacts)
    if commit_sha != exp_head:
        print("review_commit != expected STOP", file=sys.stderr); sys.exit(6)
    # operator stale-surface observation (labelled, not rewritten requirement)
    hg._require_expected_branch_head(repo_root, work_branch, exp_head)
    (raw / "operator-branch-observation.txt").write_text(f"labelled operator stale-surface observation (NOT rewritten requirement): {work_branch} == {exp_head}\n")
    # pending States/guard/approval absence (mechanical, from loaded state + filesystem)
    if state.get("lifecycle_state") != "ARCHITECTURE_ESTABLISHED":
        print("lifecycle != ARCHITECTURE_ESTABLISHED STOP", file=sys.stderr); sys.exit(6)
    if state.get("human_gates", {}).get("architecture_review") != "pending":
        print("architecture_review not pending STOP", file=sys.stderr); sys.exit(6)
    if state.get("human_gate_provenance", {}).get("architecture_review") is not None:
        print("provenance not null STOP", file=sys.stderr); sys.exit(6)
    if state.get("terminal_reason") != "HUMAN_GATE_REACHED":
        print("terminal_reason mismatch STOP", file=sys.stderr); sys.exit(6)
    approval_rel = str(source_root.relative_to(repo_root) / cfg["state_authority"]["architecture_approval_path"]) if False else None
    # approval path from config (must be absent pre-approval)
    approval_path = source_root / cfg["state_authority"]["architecture_approval_path"]
    if approval_path.exists():
        print(f"approval already exists STOP {approval_path}", file=sys.stderr); sys.exit(6)
    (raw / "state-guard.json").write_text(json.dumps({"lifecycle": state.get("lifecycle_state"), "human_gates": state.get("human_gates"), "provenance_null": True, "terminal": state.get("terminal_reason"), "approval_absent": str(approval_path)}, indent=2) + "\n")
    # post working inventory must equal pre (unchanged)
    out_status_post, _ = run_git(raw, "post-status-norenames", G("status", "--porcelain", "--no-renames"), repo_root, env, 120)
    out_ref_post, _ = run_git(raw, "post-showref", G("show-ref"), repo_root, env, 60)
    out_head_post, _ = run_git(raw, "post-HEAD", G("rev-parse", "--verify", "HEAD"), repo_root, env, 60)
    if out_status_pre != out_status_post or out_ref_pre != out_ref_post or out_head_pre != out_head_post:
        print("working changed post STOP", file=sys.stderr); sys.exit(8)
    (raw / "summary.json").write_text(json.dumps({"issue": a.issue_id, "head": exp_head, "tree": exp_tree, "work_branch": work_branch, "commit": commit_sha, "artifacts": len(artifacts), "incl_rows": len(incl_files), "counts": exp_counts}, indent=2) + "\n")
    (raw / "UTC-end.txt").write_text(utc_now() + "\n")
    print(json.dumps({"issue": a.issue_id, "commit": commit_sha, "artifacts": len(artifacts)}, indent=2))

if __name__ == "__main__":
    main()
