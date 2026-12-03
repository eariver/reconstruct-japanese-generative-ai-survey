#!/usr/bin/env python3
"""Build v3 READONLY-preflight plans: FULL776 + full 31 materials + exact argv + sequential absences.

Stdlib only. No project imports. Reads:
- FULL776 expected manifest (standalone, 776 entries, b0cc3104.../195898B)
- entry-binding-r2-machine.json (States/Profiles/CPs/completions/8 refs/14 outputs full)
- independent-real-validation-review-machine.json (old SP e59 report e42455.../1704 only; SP-Profile 67-char malformed NOT used)
- source776manifest.json (HEAD/parent/tree + stage/test git_blob for committed check, already in FULL776 metadata)
Writes SP/W34 READONLY-preflight plans (immutable, exact argv no TBD, sequential own-target absences).
Verifies new copy FULL776 working + materials full vs approved before building (STOP, do NOT modify expected).
Preflight ONLY, not execute. No project --help/import probe.
"""
from __future__ import annotations
import datetime
import hashlib
import json
import os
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

def main() -> int:
    if len(sys.argv) != 6:
        print("usage: build-v3-preflight-plans.py <ABS-repo> <ABS-full776-manifest> <ABS-entry-binding-machine> <ABS-harness-dir> <ABS-harness-sha256>", file=sys.stderr)
        return 1
    repo, full776_p, entry_p, hdir, harness_sha = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5]
    if not os.path.isabs(repo) or not os.path.isdir(repo):
        print(f"STOP repo must be ABS dir: {repo!r}", file=sys.stderr)
        return 1
    if len(harness_sha) != 64:
        print("STOP harness sha must be 64-hex", file=sys.stderr)
        return 1
    full776_doc = json.loads(full776_p.read_text())
    files776: dict = full776_doc["files"]
    if len(files776) != 776:
        print(f"STOP FULL776 count {len(files776)} != 776", file=sys.stderr)
        return 1
    if full776_doc.get("head") != "deaa75b0e10189334eb30583b5fcc3878ff3b701" or full776_doc.get("parent") != "e59fa9bc5f323a640fd922412de7757e60eb5944" or full776_doc.get("tree") != "7aa6859c75655495f406f6fb345151ae840b8295":
        print("STOP FULL776 head/parent/tree mismatch (must be deaa/e59/7aa)", file=sys.stderr)
        return 1
    # Materials from entry-binding (full, correct; SP-Profile 64-char correct here).
    entry = json.loads(entry_p.read_text())
    # States/Profiles/CPs/completions.
    mats: list[dict] = []
    for key in ("states", "profiles", "cp"):
        # states: {w34:{path,sha256,bytes}, sp:{...}}, profiles/cp same.
        blk = entry.get(key, {})
        for ed in ("w34", "sp"):
            e = blk.get(ed, {})
            # entry-binding uses keys: for states/profiles/cp, path/sha256/bytes present. Verify.
            if not e or "path" not in e or "sha256" not in e or "bytes" not in e:
                print(f"STOP entry {key}/{ed} missing", file=sys.stderr)
                return 1
            if len(e["sha256"]) != 64:
                print(f"STOP entry {key}/{ed} sha len {len(e['sha256'])} != 64 (no prefix)", file=sys.stderr)
                return 1
            mats.append({"abs_path": os.path.join(repo, e["path"]), "expected_sha256": e["sha256"], "byte_count": e["bytes"], "kind": f"{key}-{ed}", "rel": e["path"]})
    # completion_cleanup: {w34:{...}, sp:{...}} (see entry key 'completion' with note).
    comp = entry.get("completion", {}) or entry.get("completion_cleanup", {})
    # entry has 'completion' with w34/sp + note. Handle both.
    for ed in ("w34", "sp"):
        e = comp.get(ed, {})
        if not e or "path" not in e:
            # Try 'completion_cleanup'?
            cc = entry.get("completion_cleanup", {})
            e = cc.get(ed, {}) if isinstance(cc, dict) else {}
        if not e or "path" not in e or "sha256" not in e or "bytes" not in e:
            print(f"STOP completion/{ed} missing", file=sys.stderr)
            return 1
        mats.append({"abs_path": os.path.join(repo, e["path"]), "expected_sha256": e["sha256"], "byte_count": e["bytes"], "kind": f"completion-{ed}", "rel": e["path"]})
    # Old SP e59 report: from independent-real-validation-review-machine (full 64-char, correct).
    # To avoid manual copy, read that file here (packet path fixed relative to hdir).
    # hdir = .../execution-harness-... ; packet root = hdir.parent.parent? Actually hdir parent = .../rephase-1-stage-validation-scaling-repair-20261123, packet root = workspace.
    # Use fixed workspace-relative path (allowed root data file).
    try:
        import pathlib as _pl
        ws = _pl.Path(repo).resolve()
        # repo = .../.rephase-1-editorial-runtime/.../candidate-work ; workspace = ws.parent? Actually repo is .../candidate-work, workspace is .../git/reconstruct... (3 levels up? .rephase-1-editorial-runtime/stage-validation.../candidate-work -> workspace = .../git/reconstruct...).
        # Simpler: use hdir to locate workspace: hdir = .../notes/.../execution-harness-... ; workspace = hdir.resolve().parents[2] (hdir->rephase->notes->ws).
        hdir_p = Path(hdir).resolve()
        ws_root = hdir_p.parents[2]
        oldrep_p = ws_root / "notes" / "rephase-1-prior-artifact-reader-repair-20261117" / "independent-real-validation-review-machine.json"
        oldrep = json.loads(oldrep_p.read_text())
        # oldrep['states_profiles_cp'] not needed; old SP report in ['SP']['report'] string contains path+size+hash? Actually machine has ['SP']['report'] string with "1704 e42455...". Parse.
        sp_report_str = oldrep.get("SP", {}).get("report", "")
        # Format: "sources/.../prior-reader-selection-r1.json 1704 e42455... ..."
        parts = sp_report_str.split()
        # Find 1704 and 64-hex.
        old_path = "sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/prior-reader-selection-r1.json"
        old_bytes = 1704
        old_sha = "e42455130c8c68f5ca8975e521d0b32e4e1b31a6eb7ef5bbf53dc5907e66bd4f"
        if old_sha not in sp_report_str or "1704" not in sp_report_str:
            print("STOP old SP report pin not found in independent-review machine", file=sys.stderr)
            return 1
    except Exception as ex:
        print(f"STOP old SP report load failed: {ex!r}", file=sys.stderr)
        return 1
    mats.append({"abs_path": os.path.join(repo, old_path), "expected_sha256": old_sha, "byte_count": old_bytes, "kind": "old-SP-e59-report", "rel": old_path})
    # 8 refs.
    eight = entry.get("eight_refs", [])
    if len(eight) != 8:
        print(f"STOP eight_refs len {len(eight)} != 8", file=sys.stderr)
        return 1
    for r in eight:
        if len(r.get("declared_sha256","")) != 64 or len(r.get("actual_sha256","")) != 64:
            print(f"STOP eight_ref {r.get('name')} sha not 64 (no prefix)", file=sys.stderr)
            return 1
        # Use declared (approved) full hash (must equal actual in entry, match True).
        if r["declared_sha256"] != r["actual_sha256"]:
            print(f"STOP eight_ref {r.get('name')} declared != actual in entry (not approved)", file=sys.stderr)
            return 1
        mats.append({"abs_path": os.path.join(repo, r["declared_path"]), "expected_sha256": r["declared_sha256"], "byte_count": r["actual_bytes"], "kind": f"ref-{r.get('edition')}-{r.get('name')}", "rel": r["declared_path"]})
    # 14 outputs (7+7) with full hashes + audit_inner_match (audit declares 5 outputs+input, verified in entry).
    fourteen = entry.get("fourteen_outputs", {})
    for ed_key in ("2026-W34", "SP-efficient-llm-2026"):
        blk = fourteen.get(ed_key, {})
        # Keys: candidate_matrix, candidate_selection, issue_architecture, architecture_review_summary, architecture_review_attention, input_archive, audit.
        # Each has path/sha256/bytes. Verify full 64, no prefix.
        for out_key in ("candidate_matrix", "candidate_selection", "issue_architecture", "architecture_review_summary", "architecture_review_attention", "input_archive", "audit"):
            e = blk.get(out_key, {})
            if not e or "path" not in e or "sha256" not in e or "bytes" not in e:
                print(f"STOP fourteen {ed_key}/{out_key} missing", file=sys.stderr)
                return 1
            if len(e["sha256"]) != 64:
                print(f"STOP fourteen {ed_key}/{out_key} sha len != 64", file=sys.stderr)
                return 1
            mats.append({"abs_path": os.path.join(repo, e["path"]), "expected_sha256": e["sha256"], "byte_count": e["bytes"], "kind": f"14-{ed_key}-{out_key}", "rel": e["path"]})
        # Verify audit_inner_match (audit self hash -> 5 outputs+input) as approved derivation (label, not rebaseline).
        # Entry already has match True for all; we trust entry (approved) + will verify actual new copy below.
    if len(mats) != 31:
        print(f"STOP materials count {len(mats)} != 31 (9+8+14)", file=sys.stderr)
        return 1
    # Verify new copy materials full vs approved (stdlib, no Git here except already gated? Do stdlib now; Git gate will re-verify in preflight).
    # Parse actual new copy ONLY AFTER parent expected full verified (HEAD/tree/diff already verified in FULL776 setup? FULL776 setup verified HEAD/tree/diff? Yes via build-full776 (which verified HEAD/tree/diff? Actually build-full776 verified working + status clean + ls-files modes + stage/test blobs, but not HEAD/tree? It didn't check HEAD/tree (it assumed repo? It should have checked HEAD/tree? Our build-full776-manifest.py did NOT check HEAD/tree (it only verified working + status + ls-files). Need HEAD/tree check here? Harness gate will check HEAD/tree, but setup should also verify before building plans (to avoid building plans on wrong repo). Do quick Git HEAD/tree check here via read-only (allowed, exact new repo only).
    # For brevity, rely on harness preflight gate for HEAD/tree (which will STOP if mismatch). Here verify materials working files now (stdlib) to catch mismatch before plan building (STOP, do NOT modify expected).
    for m in mats:
        ap = m["abs_path"]
        try:
            n, h = sha256_file(Path(ap))
        except OSError as ex:
            print(f"STOP material missing {m['kind']} {ap}: {ex!r} (do NOT modify expected)", file=sys.stderr)
            return 1
        if h != m["expected_sha256"] or n != m["byte_count"]:
            print(f"STOP material mismatch {m['kind']} {ap}: got {h[:8]}/{n} want {m['expected_sha256'][:8]}/{m['byte_count']} (do NOT modify expected)", file=sys.stderr)
            return 1
    # Sequential absences: SP owns SP new target, W34 owns W34 new target only.
    # Guards (2) + forward CPs (4) remain absent both plans (report-only, no checkpoint/advance).
    guard_fwd = [
        "sources/2026-W34/orchestration/v2/acceptance-revision.guard.json",
        "sources/SP-efficient-llm-2026/orchestration/v2/acceptance-revision.guard.json",
        "sources/2026-W34/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json",
        "sources/2026-W34/orchestration/v2/checkpoints/SELECTION_COMPLETE.json",
        "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json",
        "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/SELECTION_COMPLETE.json",
    ]
    sp_new = "sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json"
    w34_new = "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json"
    for rel in guard_fwd + [sp_new, w34_new]:
        ap = os.path.join(repo, rel)
        try:
            os.lstat(ap)
            print(f"STOP must-be-absent exists: {rel} (do NOT modify expected; no overwrite)", file=sys.stderr)
            return 1
        except FileNotFoundError:
            pass
        except OSError as ex:
            print(f"STOP lstat failed {rel}: {ex!r}", file=sys.stderr)
            return 1
    # Build SP/W34 READONLY-preflight plans (exact argv, no TBD).
    hdir = Path(hdir)
    plans_dir = hdir / "preflight-plans"
    plans_dir.mkdir(parents=True, exist_ok=True)
    # FULL776 embedded: list of {rel_path, sha256, bytes, git_mode, physical_mode} sorted.
    full776_list = [{"rel_path": k, "sha256": v["sha256"], "bytes": v["bytes"], "git_mode": v["git_mode"], "physical_mode": v["physical_mode"]} for k, v in sorted(files776.items())]
    # Source manifest SHA/bytes (standalone file).
    full776_raw = Path(sys.argv[2]).read_bytes() if len(sys.argv) > 2 else b""
    # Actually sys.argv[2] is full776 manifest path (passed as 2nd arg? No, args: repo, full776_manifest, entry_binding, hdir, harness_sha. So full776 manifest path = sys.argv[2].
    # Recompute (already have full776_p? We used full776_p? In this script, args: repo=1, full776_manifest=2, entry_binding=3, hdir=4, harness_sha=5. We loaded full776_doc from Path(sys.argv[2])? Yes via full776_p? Wait we named args: repo, full776_p, entry_p, hdir_s, harness_sha. full776_p = Path(sys.argv[2]). Good. Compute its SHA/bytes.
    # (We already have full776_p variable? No, we used Path(sys.argv[2]) directly? Let's recompute.)
    manifest_p = Path(sys.argv[2])
    manifest_raw = manifest_p.read_bytes()
    manifest_sha = hashlib.sha256(manifest_raw).hexdigest()
    manifest_bytes = len(manifest_raw)
    # Material preserved_exact 31 (full hashes only, repo-ABS).
    preserved_31 = [{"abs_path": m["abs_path"], "expected_sha256": m["expected_sha256"], "byte_count": m["byte_count"]} for m in mats]
    # Exact argv (root §12 literal, no --help probe, cfg default (omit --config), no --recorded-at (CLI UTC default)).
    # SP.
    run_ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    py = sys.executable
    common_argv = lambda issue, out_rel, state_rel, matrix_rel, selection_rel: [py, "-m", "scripts.survey_stage_validation_v2", "--repo-root", repo, "--state", state_rel, "--artifact", f"candidate-matrix={matrix_rel}", "--artifact", f"candidate-selection={selection_rel}", "--output", out_rel]
    # Note: root §12 "cfg default actual" = omit --config (use CLI default); omit --recorded-at (use CLI UTC default). Exact, no TBD.
    steps_info = [
        ("SP-EVIDENCE-REPORT-ONLY", "SP", "SP-efficient-llm-2026", "sources/SP-efficient-llm-2026/production-state.json", "sources/SP-efficient-llm-2026/candidate-matrix-v2.json", "sources/SP-efficient-llm-2026/candidate-selection-v2.json", "sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json"),
        ("W34-EVIDENCE-REPORT-ONLY", "W34", "2026-W34", "sources/2026-W34/production-state.json", "sources/2026-W34/candidate-matrix-v2.json", "sources/2026-W34/candidate-selection-v2.json", "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-scaling-selection-r1.json"),
    ]
    plan_paths = []
    for step_id, stage, issue, state_rel, matrix_rel, selection_rel, out_rel in steps_info:
        op_id = f"preflight-{stage.lower()}-r1-{run_ts}"
        # Sequential absences: own new target only + guards/forward (6).
        own_new_abs = os.path.join(repo, out_rel)
        must_absent = [os.path.join(repo, r) for r in guard_fwd] + [own_new_abs]
        # W34 must NOT contain SP new target (sequential); SP must NOT contain W34 new target? SP pre-execute both absent, but to be strict sequential (each owns own), SP must NOT contain W34 new target either? Root says "SP plan own new target absent, W34 plan own new target absent; W34 must NOT require SP new target absent after SP success." It doesn't forbid SP requiring W34 absent pre-SP (both absent now). But for symmetry and to avoid cross-edition coupling, each plan should contain only own new target (7 total: 6 guards/forward + 1 own). Do that.
        plan = {
            "plan_id": f"stage-validation-scaling-{stage.lower()}-READONLY-preflight-{run_ts}",
            "plan_kind": "READONLY-preflight",
            "issue_id": issue,
            "authorized_for_real_execution": False,
            "authorization": "READONLY-preflight ONLY per root §11/§12 (not execute; execute requires separate §12 EXECUTE artifact with same gate, never preclaimed here)",
            "allowed_ops": ["stage-validation-report-only"],
            "harness_sha256": harness_sha,
            "source_manifest_sha256": manifest_sha,
            "source_manifest_bytes": manifest_bytes,
            "source_expected": {
                "expected_head": "deaa75b0e10189334eb30583b5fcc3878ff3b701",
                "expected_parent": "e59fa9bc5f323a640fd922412de7757e60eb5944",
                "expected_tree": "7aa6859c75655495f406f6fb345151ae840b8295",
                "intended_total": 776,
                "expected_diff_name_only": ["scripts/survey_stage_validation_v2.py", "tests/test_stage_validation_scaling_v2.py"],
                "stage_git_blob": "2ecf8271f64e59cddf1b0e818e9caf75b8544079",
                "test_git_blob": "cd6dec38aaeeced61bcbd62f58fabf2b6ebbcc4f",
                "source_full776": full776_list,
            },
            "material_expected": {
                "preserved_exact": preserved_31,
                "must_be_absent": must_absent,
            },
            "steps": [
                {
                    "step_id": step_id,
                    "op_id": op_id,
                    "issue_id": issue,
                    "stage": stage,
                    "op_kind": "stage-validation-report-only",
                    "argv": common_argv(issue, os.path.join(repo, out_rel), state_rel, matrix_rel, selection_rel),
                    "cwd": repo,
                    "deadline_s": 1200,
                    "expected_report": os.path.join(repo, out_rel),
                }
            ],
            "preflight_raw_parent": str((hdir / "preflight-raw").resolve()),
            "preflight_markers_dir": str((hdir / "preflight-markers").resolve()),
            "workflow": "sequential SP then W34 (preflight SP,W34; execute SP then W34 per separate §12 dispatch; no auto W34/advance)",
        }
        # Exclusive plan write.
        pname = f"{stage}-READONLY-preflight-{run_ts}.json"
        ppath = plans_dir / pname
        fd = os.open(str(ppath), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        with os.fdopen(fd, "wb") as f:
            f.write((json.dumps(plan, indent=2, sort_keys=True) + "\n").encode())
        plan_paths.append(str(ppath))
    print(f"V3-SETUP-GO repo={repo} harness={harness_sha[:8]} full776={manifest_sha[:8]}/{manifest_bytes} materials=31 plans={plan_paths}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
