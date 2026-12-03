#!/usr/bin/env python3
"""Build SP/W34 READONLY-preflight plans (machine-generated, no manual copy).

Stdlib only. No project imports, no --help/validator/runtime/test, no source
changes/commits/network/Production/subagents/reconstruct Git.
Git readonly ONLY on explicit NEW real copy (allowlisted rev-parse/log/
ls-files/diff/status, --no-pager, explicit --git-dir/--work-tree, scrubbed env
with NOSYSTEM/GLOBAL=/dev/null, lazy-fetch disabled, 30s timeout).
Reads approved pins from prior packet records (cited, not malformed prose).
Writes setup identity + immutable READONLY-preflight plans (packet NEW files).
Any mismatch STOPs (no local fix/retry). Preflight ONLY, not execute.
"""
from __future__ import annotations
import datetime
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

# Approved pins (from prior packet records, exact values, no invention):
# - source776manifest: head deaa..., parent e59..., tree 7aa..., stage c417/111759, test b354/60784, diff 2 files, intended 776.
# - independent-real-validation-review-machine: States a858/4162 + 38a6/4266, Profiles 2a8c/2371 + aff05/13748,
#   CPs 73ab/6054 + 2a528/6300, completions 80c12d/1972 + 70d8c/2009, old SP report e42455/1704, 14 outputs sizes+prefixes.
# - independent-real-validation-review.md §2: 14 outputs filenames, guard/forward-checkpoint paths, new-target absence.
APPROVED = {
    "head": "deaa75b0e10189334eb30583b5fcc3878ff3b701",
    "parent": "e59fa9bc5f323a640fd922412de7757e60eb5944",
    "tree": "7aa6859c75655495f406f6fb345151ae840b8295",
    "diff": ["scripts/survey_stage_validation_v2.py", "tests/test_stage_validation_scaling_v2.py"],
    "intended_total": 776,
    "stage": {"rel": "scripts/survey_stage_validation_v2.py", "sha256": "c4176599c99eddef980638d9c769dc452cfb42b7a333b855c6c08bab44c1adc8", "bytes": 111759},
    "test": {"rel": "tests/test_stage_validation_scaling_v2.py", "sha256": "b3543b7efc3dce1b9788d5608b29751a4f2df9a0f7993561d467f04e82b131fd", "bytes": 60784},
}

STATE_PROFILE_CP = [
    # (rel, expected_sha256, expected_bytes, kind)
    # Approved pins from entry-binding-r2-machine.json (correct) + independent-real-validation-review-machine (exact except SP-Profile malformed 67-char, NOT copied).
    # SP-Profile uses entry-binding correct 64-char aff05...c2b4591... (actual file matches entry-binding, not malformed 67-char a45-duplicated prose in independent-review machine/md).
    ("sources/2026-W34/production-state.json", "a8586351b096fda65793dfc20604fae9404f9e9ea06e164c3b9f9c72b576e47d", 4162, "W34-State"),
    ("sources/SP-efficient-llm-2026/production-state.json", "38a6341107a401128d32537cda101321b42b5ec9088d07baba43b2adc4014bde", 4266, "SP-State"),
    ("sources/2026-W34/production-profile.json", "2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1", 2371, "W34-Profile"),
    ("sources/SP-efficient-llm-2026/production-profile.json", "aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45", 13748, "SP-Profile"),
    ("sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/checkpoint/record.json", "73ab28ea79da8bb13d7083d30eda7fa3188f060f0dbaa96a65e2407daae3ac48", 6054, "W34-CP"),
    ("sources/SP-efficient-llm-2026/research/v2/acceptance-revisions/sp-repaired-20261112-r2/checkpoint/record.json", "2a528ed533010da6acc9efaef0e24fb59be62417724b00919e0c2f6983fec9f5", 6300, "SP-CP"),
    ("sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/completion/cleanup-completion.json", "80c12d0c53a76f21e3000c4e48a8e4ab843c2c63ac9cc69aeb3c9f20ddc46835", 1972, "W34-completion"),
    ("sources/SP-efficient-llm-2026/research/v2/acceptance-revisions/sp-repaired-20261112-r2/completion/cleanup-completion.json", "70d8c0896d2ce37c0aea2dc4e92cc4ef5008c48eddd54d2994d1f9c9fe41b8eb", 2009, "SP-completion"),
    ("sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/prior-reader-selection-r1.json", "e42455130c8c68f5ca8975e521d0b32e4e1b31a6eb7ef5bbf53dc5907e66bd4f", 1704, "old-SP-e59-report"),
]

FOURTEEN = [
    # (rel, expected_bytes, expected_sha_prefix8, label)
    ("sources/2026-W34/candidate-matrix-v2.json", 683098, "f4469c85", "W34-matrix"),
    ("sources/2026-W34/candidate-selection-v2.json", 375063, "f3a5000f", "W34-selection"),
    ("sources/2026-W34/architecture-v2.json", 24447, "9a76294e", "W34-architecture"),
    ("sources/2026-W34/architecture-review-summary-v2.json", 314350, "1b7f6076", "W34-summary"),
    ("sources/2026-W34/architecture-review-attention-v2.json", 18437, "d68b5f31", "W34-attention"),
    ("sources/2026-W34/orchestration/v2/interactive/selection-architecture-input.json", 378396, "15375476", "W34-input"),
    ("sources/2026-W34/orchestration/v2/interactive/selection-architecture-audit.json", 1436, "61d6a0bc", "W34-audit"),
    ("sources/SP-efficient-llm-2026/candidate-matrix-v2.json", 239359, "2f62e2a8", "SP-matrix"),
    ("sources/SP-efficient-llm-2026/candidate-selection-v2.json", 76603, "4e6884d6", "SP-selection"),
    ("sources/SP-efficient-llm-2026/architecture-v2.json", 33219, "4af84ab3", "SP-architecture"),
    ("sources/SP-efficient-llm-2026/architecture-review-summary-v2.json", 67700, "d0092e13", "SP-summary"),
    ("sources/SP-efficient-llm-2026/architecture-review-attention-v2.json", 15918, "482f3c21", "SP-attention"),
    ("sources/SP-efficient-llm-2026/orchestration/v2/interactive/selection-architecture-input.json", 72613, "072f90b6", "SP-input"),
    ("sources/SP-efficient-llm-2026/orchestration/v2/interactive/selection-architecture-audit.json", 1530, "ad5474da", "SP-audit"),
]

MUST_ABSENT_RELS = [
    "sources/2026-W34/orchestration/v2/acceptance-revision.guard.json",
    "sources/SP-efficient-llm-2026/orchestration/v2/acceptance-revision.guard.json",
    "sources/2026-W34/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json",
    "sources/2026-W34/orchestration/v2/checkpoints/SELECTION_COMPLETE.json",
    "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json",
    "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/SELECTION_COMPLETE.json",
    "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json",
    "sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json",
]

GIT_ALLOW = {"rev-parse", "log", "ls-files", "diff", "status"}


def sha256_file(p: Path) -> tuple[int, str]:
    h = hashlib.sha256()
    n = 0
    with open(p, "rb") as f:
        while True:
            c = f.read(65536)
            if not c:
                break
            h.update(c)
            n += len(c)
    return (n, h.hexdigest())


def git_env() -> dict[str, str]:
    e = dict(os.environ)
    for k in ["GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CEILING_DIRECTORIES", "GIT_DISCOVERY_ACROSS_FILESYSTEM", "GIT_CONFIG", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_NAMESPACE", "GIT_PREFIX"]:
        e.pop(k, None)
    e["GIT_NO_LAZY_FETCH"] = "1"
    e["GIT_OPTIONAL_LOCKS"] = "0"
    e["GIT_CONFIG_NOSYSTEM"] = "1"
    e["GIT_CONFIG_GLOBAL"] = "/dev/null"
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    e.pop("PYTHONHOME", None)
    e.pop("PYTHONPATH", None)
    for k in list(e.keys()):
        if k.startswith("GIT_CONFIG_") and k not in ("GIT_CONFIG_NOSYSTEM", "GIT_CONFIG_GLOBAL"):
            e.pop(k, None)
        if k.startswith("GIT_REPLACE_"):
            e.pop(k, None)
    return e


def git(repo: str, args: list[str]) -> str:
    if args[0] not in GIT_ALLOW:
        raise SystemExit(f"STOP git subcommand not allowlisted: {args[0]}")
    gd = os.path.join(repo, ".git")
    argv = ["git", "--no-pager", f"--git-dir={gd}", f"--work-tree={repo}"] + args
    try:
        r = subprocess.run(argv, cwd=repo, env=git_env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, shell=False, timeout=30, start_new_session=True, check=False, text=True)
    except subprocess.TimeoutExpired:
        raise SystemExit("STOP git timeout (no retry)")
    if r.returncode != 0:
        raise SystemExit(f"STOP git failed rc={r.returncode} args={args} err={r.stderr[:300]!r}")
    return r.stdout.strip()


def main() -> int:
    if len(sys.argv) != 4:
        print("usage: build-preflight-plans.py <ABS-real-copy> <ABS-harness-dir> <ABS-harness-sha256>", file=sys.stderr)
        return 1
    repo = sys.argv[1]
    hdir = Path(sys.argv[2])
    harness_sha = sys.argv[3]
    if not os.path.isabs(repo) or not os.path.isdir(repo):
        print(f"STOP repo must be ABS dir: {repo!r}", file=sys.stderr)
        return 1
    if len(harness_sha) != 64:
        print("STOP harness sha must be 64-hex", file=sys.stderr)
        return 1
    # 1. Git identity (readonly).
    toplevel = git(repo, ["rev-parse", "--show-toplevel"])
    head = git(repo, ["rev-parse", "HEAD"])
    parent = git(repo, ["rev-parse", "HEAD^"])
    tree = git(repo, ["rev-parse", "HEAD^{tree}"])
    diff = sorted([l for l in git(repo, ["diff", "--name-only", "HEAD^", "HEAD"]).splitlines() if l.strip()])
    obs: dict = {"toplevel": toplevel, "head": head, "parent": parent, "tree": tree, "diff": diff}
    if toplevel != repo:
        print(f"STOP toplevel {toplevel!r} != repo {repo!r}", file=sys.stderr)
        return 1
    if head != APPROVED["head"] or parent != APPROVED["parent"] or tree != APPROVED["tree"]:
        print(f"STOP HEAD/parent/tree mismatch: got {head}/{parent}/{tree}", file=sys.stderr)
        return 1
    if diff != sorted(APPROVED["diff"]):
        print(f"STOP diff mismatch: got {diff}", file=sys.stderr)
        return 1
    # 2. Stage/test pins.
    for key in ("stage", "test"):
        rel = APPROVED[key]["rel"]
        ap = os.path.join(repo, rel)
        n, h = sha256_file(Path(ap))
        if h != APPROVED[key]["sha256"] or n != APPROVED[key]["bytes"]:
            print(f"STOP {key} mismatch {ap}: got {h}/{n}", file=sys.stderr)
            return 1
        obs[key] = {"abs": ap, "sha256": h, "bytes": n}
    # 3. State/Profile/CP/completion/old-report exact.
    preserved = []
    for rel, exp_h, exp_n, kind in STATE_PROFILE_CP:
        ap = os.path.join(repo, rel)
        try:
            n, h = sha256_file(Path(ap))
        except OSError as e:
            print(f"STOP missing {kind} {ap}: {e!r}", file=sys.stderr)
            return 1
        if h != exp_h or n != exp_n:
            print(f"STOP {kind} mismatch {ap}: got {h}/{n} want {exp_h}/{exp_n}", file=sys.stderr)
            return 1
        preserved.append({"abs_path": ap, "expected_sha256": exp_h, "byte_count": exp_n, "kind": kind})
        obs[kind] = {"sha256": h, "bytes": n}
    # 4. 14 outputs sizes+prefix, record full.
    sized = []
    for rel, exp_n, exp_p, label in FOURTEEN:
        ap = os.path.join(repo, rel)
        try:
            n, h = sha256_file(Path(ap))
        except OSError as e:
            print(f"STOP missing 14-output {label} {ap}: {e!r}", file=sys.stderr)
            return 1
        if n != exp_n or not h.startswith(exp_p.lower()):
            print(f"STOP 14-output mismatch {label} {ap}: got {h[:8]}/{n} want {exp_p}/{exp_n}", file=sys.stderr)
            return 1
        sized.append({"abs_path": ap, "expected_bytes": exp_n, "expected_sha_prefix": exp_p, "label": label, "observed_sha256": h})
    obs["fourteen_ok"] = len(sized)
    # 5. Absences (must not exist, must not be symlink).
    absent = []
    for rel in MUST_ABSENT_RELS:
        ap = os.path.join(repo, rel)
        try:
            st = os.lstat(ap)
            import stat as sm
            if sm.S_ISLNK(st.st_mode):
                print(f"STOP must-be-absent is symlink: {ap}", file=sys.stderr)
                return 1
            print(f"STOP must-be-absent exists: {ap}", file=sys.stderr)
            return 1
        except FileNotFoundError:
            absent.append(ap)
        except OSError as e:
            print(f"STOP lstat failed {ap}: {e!r}", file=sys.stderr)
            return 1
    obs["absent_ok"] = len(absent)
    # 6. Source manifest SHA/bytes (approved packaging manifest, for plan binding).
    # setup dir is hdir/preflight-setup; manifest path is known packet file.
    # Find manifest via hdir parent: notes/.../implementation-.../final-full25-.../source776manifest.json
    # To avoid hardcoding packet layout, require caller to have verified manifest already;
    # here record harness + repo identity + observed material SHAs. Manifest SHA is added by caller? No:
    # read manifest from known relative location if present, else record without.
    manifest_info: dict = {}
    try:
        pkt = Path(hdir).resolve()
        # hdir = .../execution-harness-... ; parent = .../rephase-1-stage-validation-scaling-repair-20261123
        base = pkt.parent / "implementation-20261124T160612Z" / "final-full25-20261125T113138Z" / "source776manifest.json"
        if base.is_file():
            raw = base.read_bytes()
            manifest_info = {"path": str(base), "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
    except OSError:
        manifest_info = {}
    # 7. Write setup identity (machine-generated).
    setup_dir = hdir / "preflight-setup"
    setup_dir.mkdir(parents=True, exist_ok=True)
    run_ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    setup_doc = {
        "mode": "READONLY-preflight-setup",
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "repo": repo,
        "approved_head": APPROVED["head"],
        "approved_parent": APPROVED["parent"],
        "approved_tree": APPROVED["tree"],
        "git_observed": obs,
        "harness_sha256": harness_sha,
        "source_manifest": manifest_info,
        "preserved_exact_count": len(preserved),
        "sized_prefix_count": len(sized),
        "absent_count": len(absent),
        "verdict": "SETUP-GO (all approved pins match; new-target/guard/forward absent; 14 sizes+prefix match, full recorded)",
    }
    setup_path = setup_dir / f"setup-identity-{run_ts}.json"
    # Exclusive write (no overwrite).
    fd = os.open(str(setup_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    with os.fdopen(fd, "wb") as f:
        f.write((json.dumps(setup_doc, indent=2, sort_keys=True) + "\n").encode())
    # 8. Build SP/W34 READONLY-preflight plans (immutable, machine-generated).
    plans_dir = hdir / "preflight-plans"
    plans_dir.mkdir(parents=True, exist_ok=True)
    file_pins = [
        {"label": "stage-validator", "abs_path": os.path.join(repo, APPROVED["stage"]["rel"]), "expected_sha256": APPROVED["stage"]["sha256"], "byte_count": APPROVED["stage"]["bytes"]},
        {"label": "new-focused-test", "abs_path": os.path.join(repo, APPROVED["test"]["rel"]), "expected_sha256": APPROVED["test"]["sha256"], "byte_count": APPROVED["test"]["bytes"]},
    ]
    source_expected = {
        "expected_head": APPROVED["head"],
        "expected_parent": APPROVED["parent"],
        "expected_tree": APPROVED["tree"],
        "intended_total": 776,
        "expected_diff_name_only": sorted(APPROVED["diff"]),
        "file_pins": file_pins,
    }
    material_expected = {
        "preserved_exact": [{"abs_path": e["abs_path"], "expected_sha256": e["expected_sha256"], "byte_count": e["byte_count"]} for e in preserved],
        "sized_prefix_outputs": [{"abs_path": e["abs_path"], "expected_bytes": e["expected_bytes"], "expected_sha_prefix": e["expected_sha_prefix"]} for e in sized],
        "must_be_absent": absent,
    }
    # SP then W34, sequential, 1200s each, fresh per-edition reports (absent verified above).
    steps_info = [
        ("SP-EVIDENCE-REPORT-ONLY", "SP", "sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json"),
        ("W34-EVIDENCE-REPORT-ONLY", "W34", "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json"),
    ]
    plan_paths = []
    for step_id, stage, rel_report in steps_info:
        op_id = f"preflight-{stage.lower()}-r1-{run_ts}"
        plan = {
            "plan_id": f"stage-validation-scaling-{stage.lower()}-READONLY-preflight-{run_ts}",
            "plan_kind": "READONLY-preflight",
            "issue_id": "SP-efficient-llm-2026" if stage == "SP" else "2026-W34",
            "authorized_for_real_execution": False,
            "authorization": "READONLY-preflight ONLY per root §11 (not execute; execute requires separate §12 EXECUTE artifact)",
            "allowed_ops": ["stage-validation-report-only"],
            "harness_sha256": harness_sha,
            "source_manifest": manifest_info,
            "source_expected": source_expected,
            "material_expected": material_expected,
            "steps": [
                {
                    "step_id": step_id,
                    "op_id": op_id,
                    "issue_id": "SP-efficient-llm-2026" if stage == "SP" else "2026-W34",
                    "stage": stage,
                    "op_kind": "stage-validation-report-only",
                    "cwd": repo,
                    "deadline_s": 1200,
                    "expected_report": os.path.join(repo, rel_report),
                    "argv_template": [sys.executable, "-m", "scripts.survey_stage_validation_v2", "<exact-flags-TBD-for-§12-EXECUTE>"],
                    "note": "Preflight validates source/material gate only; argv not executed. EXECUTE argv exact flags filled only in §12 artifact.",
                }
            ],
            "preflight_raw_parent": str((hdir / "preflight-raw").resolve()),
            "preflight_markers_dir": str((hdir / "preflight-markers").resolve()),
            "workflow": "sequential SP then W34 (preflight order SP,W34; execute order SP then W34 per future dispatch)",
        }
        # Ensure preflight dirs exist (created earlier, but verify).
        for d in (hdir / "preflight-raw", hdir / "preflight-markers"):
            if not d.is_dir():
                print(f"STOP preflight dir missing: {d}", file=sys.stderr)
                return 1
        # Exclusive plan write (immutable, no overwrite).
        pname = f"{stage}-READONLY-preflight-{run_ts}.json"
        ppath = plans_dir / pname
        fd2 = os.open(str(ppath), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        with os.fdopen(fd2, "wb") as f:
            f.write((json.dumps(plan, indent=2, sort_keys=True) + "\n").encode())
        plan_paths.append(str(ppath))
    print(f"SETUP-GO repo={repo} harness={harness_sha[:8]} setup={setup_path} plans={plan_paths}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
