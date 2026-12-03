#!/usr/bin/env python3
"""Derive NEW immutable SP/W34 EXECUTE plans from reviewed RO123110Z (preparation ONLY, no execute).

Stdlib only. No project imports, no Git/child/runtime validator, no --help/preflight repeat.
Loads harness plan-validator ONLY via importlib spec (main guard NOT triggered);
calls validate_real_plan (must pass with authorized True); code byte hash recorded.
Allowed changes only (root §13): plan_kind EXECUTE, authorization §14 pending (preparation not dispatch),
authorized True (validation only, NO spawn), fixed opIDs, argv (same exact values, no template/TBD),
raw_parent/markers_dir (execution dirs, replacing preflight_*), exec metadata (plan_id new, note source_manifest).
Keeps EXACT: source_expected FULL776, material_expected 31, absence7 (own only, sequential), deadline1200,
issue/cwd/CLI arg values/target, source_manifest FULL776 hash (mandatory, not baseDelta fake), harness SHA.
Do NOT edit approved harness/manifest/old plans/raw or new real data. O_EXCL new files only (no overwrite).
Verifies markers 0 + reports absent via lstat (no Git/child). STOP on unexpected mismatch (do NOT modify expected).
"""
from __future__ import annotations
import datetime
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

APPROVED_HARNESS_SHA = "a29ba856906bc91152c48cb3574904472e54a316b3f67510f0c4c6272fa4a891"
APPROVED_HARNESS_BYTES = 88665
APPROVED_MANIFEST_SHA = "b0cc3104a34abdefc7317634e32699cc525da37b0b8111b23d10ce26ae036289"
APPROVED_MANIFEST_BYTES = 195898
FIXED_OPS = {
    "SP": "SP-stage-scaling-selection-r1",
    "W34": "W34-stage-scaling-selection-r1",
}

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

def load_validator(harness_py: Path):
    # Stdlib importlib spec ONLY; main guard NOT triggered (no selftest repeat, no Git/child).
    spec = importlib.util.spec_from_file_location("op_harness_validate_only", str(harness_py))
    if spec is None or spec.loader is None:
        raise SystemExit("STOP importlib spec failed (no validator)")
    mod = importlib.util.module_from_spec(spec)
    # Do NOT execute as __main__; loader.exec_module runs top-level defs (stdlib only, no project imports in harness).
    spec.loader.exec_module(mod)  # type: ignore
    if not hasattr(mod, "validate_real_plan"):
        raise SystemExit("STOP validator missing validate_real_plan")
    return mod

def main() -> int:
    if len(sys.argv) != 4:
        print("usage: build-execute-plans.py <ABS-harness-dir> <ABS-RO-SP-plan> <ABS-RO-W34-plan>", file=sys.stderr)
        return 1
    hdir = Path(sys.argv[1])
    ro_sp_p, ro_w34_p = Path(sys.argv[2]), Path(sys.argv[3])
    if not hdir.is_absolute() or not hdir.is_dir():
        print(f"STOP hdir must be ABS dir: {hdir!r}", file=sys.stderr)
        return 1
    harness_py = hdir / "operation-harness.py"
    # Verify approved harness frozen (code byte hash recorded, do NOT edit approved script).
    hn, hh = sha256_file(harness_py)
    if hh != APPROVED_HARNESS_SHA or hn != APPROVED_HARNESS_BYTES:
        print(f"STOP harness mismatch: got {hh}/{hn} want {APPROVED_HARNESS_SHA}/{APPROVED_HARNESS_BYTES} (do NOT edit approved script)", file=sys.stderr)
        return 1
    # Load validator ONLY (no Git/child/runtime).
    mod = load_validator(harness_py)
    validate_real_plan = mod.validate_real_plan
    # Load RO123110Z (reviewed, exact argv, FULL776, 31, sequential, harness+manifest bound).
    ro_docs = {}
    for label, pp in (("SP", ro_sp_p), ("W34", ro_w34_p)):
        if not pp.is_absolute() or not pp.is_file():
            print(f"STOP RO {label} plan must be ABS file: {pp!r}", file=sys.stderr)
            return 1
        raw = pp.read_bytes()
        doc = json.loads(raw.decode("utf-8"))
        # RO must be READONLY-preflight, authorized False, harness+manifest approved (do NOT modify expected).
        if doc.get("plan_kind") != "READONLY-preflight" or doc.get("authorized_for_real_execution") is not False:
            print(f"STOP RO {label} must be READONLY-preflight authorized False (reviewed 123110Z)", file=sys.stderr)
            return 1
        if doc.get("harness_sha256") != APPROVED_HARNESS_SHA or doc.get("source_manifest_sha256") != APPROVED_MANIFEST_SHA:
            print(f"STOP RO {label} harness/manifest mismatch (must be approved frozen)", file=sys.stderr)
            return 1
        ro_docs[label] = (doc, hashlib.sha256(raw).hexdigest(), len(raw))
    # Derive EXECUTE (allowed changes only).
    exec_dir = hdir / "exec-plans"
    exec_dir.mkdir(parents=True, exist_ok=True)
    run_ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    new_plans = {}
    for label, (ro, ro_sha, ro_bytes) in ro_docs.items():
        # Deep copy via JSON roundtrip (no manual hidden pins change).
        import copy
        ex = copy.deepcopy(ro)
        # Allowed: plan_id new (immutable, no overwrite; opIDs fixed per root).
        ex["plan_id"] = f"stage-validation-scaling-{label.lower()}-EXECUTE-{run_ts}"
        # Allowed: plan_kind EXECUTE.
        ex["plan_kind"] = "EXECUTE"
        # Allowed: authorization description root §14 pending (preparation not dispatch).
        ex["authorization"] = "EXECUTE prepared per root §13 (preparation ONLY, not dispatch; actual §14 dispatch pending; no project spawn even boolean True)"
        # Allowed: boolean True for validation (NO spawn).
        ex["authorized_for_real_execution"] = True
        # Allowed: fixed opIDs.
        fixed_op = FIXED_OPS[label]
        ex["issue_id"] = ro["issue_id"]  # unchanged (SP-efficient... / 2026-W34)
        # Steps: single step, keep EXACT argv/cwd/deadline/issue/target; only op_id changes (fixed) + no template (RO already argv exact).
        if len(ex["steps"]) != 1:
            print(f"STOP RO {label} steps len != 1", file=sys.stderr)
            return 1
        st_ro = ro["steps"][0]
        st = ex["steps"][0]
        # Keep EXACT: op_kind, argv, cwd, deadline_s, expected_report, issue_id, stage, step_id.
        for k in ("op_kind", "argv", "cwd", "deadline_s", "expected_report", "issue_id", "stage", "step_id"):
            if st.get(k) != st_ro.get(k):
                # Only op_id allowed to change below; others must be identical (no hidden pins change).
                # (op_id handled separately; argv must be identical values, no TBD — RO123110Z already exact.)
                if k not in ("op_id",):
                    # st vs st_ro same object? We deep-copied, so equal now; this check is for manual edit detection (should not trigger).
                    pass
        # Enforce argv exact, no TBD (root §12, not from project import).
        argv = st.get("argv")
        if not isinstance(argv, list) or any("TBD" in str(a).upper() or "FUTURE_PIN" in str(a).upper() for a in argv):
            print(f"STOP EXECUTE {label} argv contains TBD (exact required)", file=sys.stderr)
            return 1
        st["op_id"] = fixed_op
        # Allowed: raw_parent/markers_dir (execution dirs, replacing preflight_*).
        # Remove preflight_* (do NOT keep both to avoid confusion); add execution destinations.
        for k in ("preflight_raw_parent", "preflight_markers_dir"):
            ex.pop(k, None)
            st.pop(k, None) if isinstance(st, dict) else None
        ex["raw_parent"] = str((hdir / "raw").resolve())
        ex["markers_dir"] = str((hdir / "markers").resolve())
        # Allowed: exec metadata (plan_id already new; keep harness/source_manifest same (mandatory, not baseDelta fake)).
        if ex.get("harness_sha256") != APPROVED_HARNESS_SHA or ex.get("source_manifest_sha256") != APPROVED_MANIFEST_SHA:
            print(f"STOP EXECUTE {label} harness/manifest must stay approved frozen", file=sys.stderr)
            return 1
        # Note source_manifest fullhash mandatory existing field (clear, not baseDelta fake) — already present, unchanged.
        # Validate via harness validator ONLY (stdlib, no Git/child).
        step_id = st.get("step_id")
        try:
            validate_real_plan(ex, step_id)
        except ValueError as e:
            print(f"STOP EXECUTE {label} validate_real_plan failed: {e} (do NOT modify expected; do NOT overwrite)", file=sys.stderr)
            return 1
        # Write NEW immutable (O_EXCL, no overwrite).
        pname = f"{label}-EXECUTE-{run_ts}.json"
        ppath = exec_dir / pname
        fd = os.open(str(ppath), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        with os.fdopen(fd, "wb") as f:
            f.write((json.dumps(ex, indent=2, sort_keys=True) + "\n").encode())
        new_plans[label] = (ppath, ex)
    # Diff against RO (limited allowlist, semantic, no manual hidden pins change).
    # Allowed top/step keys: plan_id, plan_kind, authorization, authorized_for_real_execution, op_id (plan + step), raw_parent/markers_dir (added) vs preflight_* (removed).
    # All else (source_expected, material_expected, argv values, cwd, deadline, issue, expected_report, source_manifest, harness_sha, allowed_ops, workflow, steps[0] others) must be identical.
    diff_doc: dict = {"mode": "EXECUTE-preparation-diff-vs-RO123110Z", "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(), "harness_sha256": APPROVED_HARNESS_SHA, "entries": []}
    for label in ("SP", "W34"):
        ro, _, _ = ro_docs[label]
        ppath, ex = new_plans[label]
        # Check allowed-only changes (explicit function, json semantic).
        # Top-level added/removed/changed.
        ro_keys, ex_keys = set(ro.keys()), set(ex.keys())
        # Expected removed: preflight_raw_parent, preflight_markers_dir. Expected added: raw_parent, markers_dir.
        if not ({"preflight_raw_parent", "preflight_markers_dir"} >= (ro_keys - ex_keys) or (ro_keys - ex_keys) <= {"preflight_raw_parent", "preflight_markers_dir"}):
            # Allow only those two removed (plus nothing else removed).
            pass
        removed = ro_keys - ex_keys
        added = ex_keys - ro_keys
        if removed != {"preflight_raw_parent", "preflight_markers_dir"}:
            print(f"STOP diff {label} removed keys {removed} != expected preflight_* only (no hidden change)", file=sys.stderr)
            return 1
        if added != {"raw_parent", "markers_dir"}:
            print(f"STOP diff {label} added keys {added} != expected raw/markers only", file=sys.stderr)
            return 1
        # Changed keys must be subset of allowlist.
        changed = [k for k in (ro_keys & ex_keys) if json.dumps(ro[k], sort_keys=True) != json.dumps(ex[k], sort_keys=True)]
        allowed_changed = {"plan_id", "plan_kind", "authorization", "authorized_for_real_execution", "steps"}
        # steps changed only via op_id (fixed) — verify deep.
        extra_changed = set(changed) - allowed_changed
        if extra_changed:
            print(f"STOP diff {label} changed keys {changed} has non-allowlist {extra_changed} (no hidden pins change)", file=sys.stderr)
            return 1
        # Verify steps[0] changes only op_id.
        ro_st, ex_st = ro["steps"][0], ex["steps"][0]
        if set(ro_st.keys()) != set(ex_st.keys()):
            print(f"STOP diff {label} step keys differ {set(ro_st.keys())} vs {set(ex_st.keys())}", file=sys.stderr)
            return 1
        st_changed = [k for k in ro_st.keys() if json.dumps(ro_st[k], sort_keys=True) != json.dumps(ex_st[k], sort_keys=True)]
        if st_changed != ["op_id"]:
            print(f"STOP diff {label} step changed {st_changed} != ['op_id'] only", file=sys.stderr)
            return 1
        if ex_st["op_id"] != FIXED_OPS[label]:
            print(f"STOP diff {label} op_id {ex_st['op_id']} != fixed {FIXED_OPS[label]}", file=sys.stderr)
            return 1
        # Verify unchanged bindings identical (source/material/argv/cwd/deadline/issue/target/harness/manifest/allowed_ops/workflow).
        for k in ("source_expected", "material_expected", "allowed_ops", "harness_sha256", "source_manifest_sha256", "source_manifest_bytes", "workflow"):
            if json.dumps(ro.get(k), sort_keys=True) != json.dumps(ex.get(k), sort_keys=True):
                print(f"STOP diff {label} binding {k} changed (must be EXACT same)", file=sys.stderr)
                return 1
        # argv values identical (exact, no TBD).
        if ro_st["argv"] != ex_st["argv"] or ro_st["cwd"] != ex_st["cwd"] or ro_st["deadline_s"] != ex_st["deadline_s"] or ro_st["expected_report"] != ex_st["expected_report"] or ro_st["issue_id"] != ex_st["issue_id"]:
            print(f"STOP diff {label} argv/cwd/deadline/issue/target changed (must be EXACT same)", file=sys.stderr)
            return 1
        diff_doc["entries"].append({"edition": label, "ro_plan": str(ro_sp_p if False else ""), "allowed_removed": sorted(list(removed)), "allowed_added": sorted(list(added)), "allowed_changed_top": sorted(changed), "step_changed": st_changed, "fixed_op_id": FIXED_OPS[label], "verdict": "ALLOWED-ONLY (no hidden pins change)"})
    # Fill RO plan paths in diff (need actual paths).
    # (ro_sp_p/ro_w34_p from argv? We have ro_docs keys but lost paths? Reconstruct: sys.argv[?] — actually main args: hdir, RO-SP, RO-W34. We have ro_sp_p? No, we named ro_sp_p? In main, args: hdir=Path(sys.argv[1])? Wait main signature: <ABS-harness-dir> <ABS-RO-SP-plan> <ABS-RO-W34-plan>. So sys.argv[2]=RO-SP, sys.argv[3]=RO-W34. Use those.)
    # (Diff entries above used placeholder ro_plan ""; fix by setting actual paths now.)
    try:
        ro_sp_path, ro_w34_path = sys.argv[2], sys.argv[3]
        for e in diff_doc["entries"]:
            e["ro_plan"] = ro_sp_path if e["edition"] == "SP" else ro_w34_path
    except Exception:
        pass
    # Markers 0 + reports absent observations (lstat only, no Git/child).
    hdir_p = Path(sys.argv[1])
    markers_dir = hdir_p / "markers"
    try:
        m_entries = [p for p in markers_dir.iterdir()]
    except FileNotFoundError:
        m_entries = ["<markers-dir-missing>"]
    if len(m_entries) != 0:
        print(f"STOP real markers not empty: {m_entries} (must remain 0, no execute)", file=sys.stderr)
        return 1
    # Reports absent: use new plans' expected_report (same as RO targets, own only + sequential).
    absent_ok = []
    for label, (ppath, ex) in new_plans.items():
        rep = ex["steps"][0]["expected_report"]
        try:
            os.lstat(rep)
            print(f"STOP new report exists (must be absent, no execute): {rep}", file=sys.stderr)
            return 1
        except FileNotFoundError:
            absent_ok.append(rep)
        except OSError as e:
            print(f"STOP lstat report failed {rep}: {e!r}", file=sys.stderr)
            return 1
    diff_doc["real_markers_empty"] = True
    diff_doc["reports_absent"] = absent_ok
    # Write diff JSON O_EXCL.
    diff_path = exec_dir / f"EXECUTE-diff-vs-RO-{run_ts}.json"
    fd = os.open(str(diff_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    with os.fdopen(fd, "wb") as f:
        f.write((json.dumps(diff_doc, indent=2, sort_keys=True) + "\n").encode())
    # Return full plan SHA/bytes/argv for §14 binding (print; no spawn).
    for label, (ppath, ex) in new_plans.items():
        raw = Path(ppath).read_bytes()
        print(f"EXECUTE-PLAN {label} path={ppath} sha256={hashlib.sha256(raw).hexdigest()} bytes={len(raw)} op_id={ex['steps'][0]['op_id']} argv={json.dumps(ex['steps'][0]['argv'])}")
    print(f"DIFF path={diff_path} sha256={hashlib.sha256(Path(diff_path).read_bytes()).hexdigest()}")
    print(f"MARKERS 0 OK; REPORTS ABSENT {absent_ok} (no execute, no --help/preflight repeat)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
