#!/usr/bin/env python3
"""SP stage-validation REAL parent v2 timestamp-corrected (actual W34 report carry present).
Execution on 4daf parent 004269 tree 8166 tree_total 12357 distinct 4158.
Code source-retention deaa. Approval 004269 reviewed 2454.
Both States ARCHITECTURE_ESTABLISHED approved next drafting-synthesis.
Baseline pre 12349 = 12348+actual W34 report carry 4212B c786e0bd. SP 21 plus W34 13 immutable.
W34 report present pre as carry (protected), SP report absent pre, checkpoints absent.
Only SP report may appear post, physical 12350. No State advance.
REAL captures actual UTC once before launch for --recorded-at; DATA has no child time.
Reuses proved content_guard 19030 141f with SHA checked BEFORE import.
SAME parent_preflight for DATA and REAL, no child in DATA, no project import.
No reconstruct Git. Isolated readonly Git only.
"""
from __future__ import annotations
import argparse, datetime, hashlib, json, os, pathlib, stat, sys

def _plan_arg():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--data-preflight", action="store_true", default=False)
    a, _ = ap.parse_known_args()
    return pathlib.Path(a.plan).resolve()

_pp = _plan_arg()
_pe = json.loads(_pp.read_text())
_gp = pathlib.Path(_pe["guard_path"])
_gh = hashlib.sha256()
with open(_gp, "rb") as _f:
    for _c in iter(lambda: _f.read(1048576), b""):
        _gh.update(_c)
if _gh.hexdigest() != _pe["guard_sha256"] or _gp.stat().st_size != _pe["guard_bytes"]:
    print(f"guard SHA/bytes != plan STOP {_gp}", file=sys.stderr)
    sys.exit(2)
sys.path.insert(0, str(_gp.parent))
import content_guard as guard

ISSUE = "SP-efficient-llm-2026"

def fail(raw, msg, code=1):
    try:
        (raw / "failure.txt").write_text(msg + "\n")
    except Exception:
        pass
    print(f"FAIL: {msg}", file=sys.stderr)
    sys.exit(code)

def scrub(repo_root):
    e = dict(os.environ)
    for k in list(e.keys()):
        if k.startswith("GIT_") or k in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP", "PYTHONSAFEPATH", "__PYVENV_LAUNCHER__"):
            del e[k]
    e.update({"GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1",
              "GIT_CONFIG_GLOBAL": "/dev/null", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1",
              "PYTHONPATH": str(repo_root)})
    return e

def utc_dashed():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--data-preflight", action="store_true", default=False)
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve()
    plan = json.loads(plan_path.read_text())
    for k in ["repo_root", "bare_path", "guard_path", "guard_sha256", "guard_bytes",
              "source_manifest", "source_manifest_sha256", "source_manifest_bytes",
              "old_source_manifest", "old_source_manifest_sha256", "old_source_manifest_bytes",
              "source_retention_head", "approval_head", "reviewed",
              "gitonly_rel", "gitonly_sha256", "gitonly_bytes",
              "w34_input_mapping", "sp_input_mapping",
              "w34_draft_outputs", "sp_draft_outputs", "w34_report_carry",
              "state_rel", "state_sha256", "state_bytes",
              "w34_state", "old_gate_w34", "old_gate_sp", "memo",
              "artifact_map", "output_rel", "recorded_at_policy", "recorded_at_example",
              "allowed_new_outputs", "pre_expected_physical", "post_expected_physical",
              "real_raw_root", "data_raw_root", "timeout_sec", "issue_id", "expected_package_ids",
              "snapshot", "approval_snapshot"]:
        if k not in plan:
            print(f"plan missing {k} STOP", file=sys.stderr)
            sys.exit(2)
    if plan.get("issue_id", ISSUE) != ISSUE:
        print("plan issue must be SP STOP", file=sys.stderr)
        sys.exit(2)
    if plan.get("recorded_at_policy") != "RUNTIME_CAPTURED_AT_LAUNCH":
        print("plan recorded_at_policy must be RUNTIME_CAPTURED_AT_LAUNCH STOP", file=sys.stderr)
        sys.exit(2)
    if plan["timeout_sec"] != 1200 or plan["snapshot"].get("remaining45") != 45:
        print("plan timeout/remaining45 !=1200/45 STOP", file=sys.stderr)
        sys.exit(2)
    if len(plan["expected_package_ids"]) != 9:
        print("plan SP packages must be 9 STOP", file=sys.stderr)
        sys.exit(2)
    if len(plan["w34_draft_outputs"]) != 13 or len(plan["sp_draft_outputs"]) != 21:
        print("plan 13/21 baseline !=13/21 STOP", file=sys.stderr)
        sys.exit(2)
    if len(plan["artifact_map"]) != 20:
        print("plan SP artifacts must be 20 STOP", file=sys.stderr)
        sys.exit(2)
    if len(plan["allowed_new_outputs"]) != 1:
        print("plan allowed must be 1 report STOP", file=sys.stderr)
        sys.exit(2)
    if plan["snapshot"].get("head") == plan.get("source_retention_head"):
        print("plan conflates execution HEAD with source head STOP", file=sys.stderr)
        sys.exit(2)
    if plan["snapshot"].get("parent") == plan.get("source_retention_head"):
        print("plan conflates execution parent with source head STOP", file=sys.stderr)
        sys.exit(2)
    if plan.get("status", "") == "TEMPLATE_PENDING_W34_REPORT":
        print("plan TEMPLATE_PENDING_W34_REPORT: W34 report hash TBD, Root must bind actual W34 report after W34 success before SP DATA/REAL STOP", file=sys.stderr)
        sys.exit(2)
    for _rk in ["w34_draft_outputs", "sp_draft_outputs"]:
        for _row in plan[_rk]:
            for _sk in ["path", "bytes", "sha256", "phys"]:
                if _sk not in _row:
                    print(f"plan {_rk} row missing {_sk} STOP", file=sys.stderr)
                    sys.exit(2)
            _s = _row["sha256"]
            if not isinstance(_s, str) or len(_s) != 64 or any(c not in "0123456789abcdef" for c in _s):
                print(f"plan {_rk} sha not 64hex STOP {_row['path']}", file=sys.stderr)
                sys.exit(2)
    _wr = plan["w34_report_carry"]
    _ws = _wr.get("sha256", "")
    if not isinstance(_ws, str) or len(_ws) != 64 or any(c not in "0123456789abcdef" for c in _ws):
        print("plan w34_report_carry sha not 64hex (TBD not executable) STOP", file=sys.stderr)
        sys.exit(2)
    if not isinstance(_wr.get("path"), str) or not _wr["path"].strip():
        print("plan w34_report_carry path invalid STOP", file=sys.stderr)
        sys.exit(2)
    if not isinstance(_wr.get("bytes"), int) or isinstance(_wr.get("bytes"), bool) or _wr["bytes"] < 1:
        print("plan w34_report_carry bytes invalid STOP", file=sys.stderr)
        sys.exit(2)
    if not isinstance(_wr.get("phys"), str) or len(_wr["phys"]) != 5 or not _wr["phys"].startswith("0o"):
        print("plan w34_report_carry phys invalid STOP", file=sys.stderr)
        sys.exit(2)
    repo_root = pathlib.Path(plan["repo_root"])
    bare_path = pathlib.Path(plan["bare_path"])
    if not repo_root.is_absolute() or not bare_path.is_absolute():
        print("repo/bare must be absolute STOP", file=sys.stderr)
        sys.exit(2)
    for key, shk, bk in [("source_manifest", "source_manifest_sha256", "source_manifest_bytes"),
                         ("old_source_manifest", "old_source_manifest_sha256", "old_source_manifest_bytes")]:
        p = pathlib.Path(plan[key])
        if guard.sha256_file(p) != plan[shk]:
            print(f"pin hash != plan {key} STOP", file=sys.stderr)
            sys.exit(2)
        if p.stat().st_size != plan[bk]:
            print(f"pin bytes != plan {key} STOP", file=sys.stderr)
            sys.exit(2)
    srcm_raw = json.loads(pathlib.Path(plan["source_manifest"]).read_text())
    old_raw = json.loads(pathlib.Path(plan["old_source_manifest"]).read_text())
    if old_raw["source_identity"]["author_head"] != plan["source_retention_head"]:
        print("plan source_retention_head != old manifest author_head STOP", file=sys.stderr)
        sys.exit(2)
    if srcm_raw.get("old776_manifest_sha256") != plan["old_source_manifest_sha256"]:
        print("new777 old776 link != old manifest pin STOP", file=sys.stderr)
        sys.exit(2)
    if guard.sha256_file(repo_root / plan["gitonly_rel"]) != plan["gitonly_sha256"]:
        print("gitonly hash != plan STOP", file=sys.stderr)
        sys.exit(2)
    if (repo_root / plan["gitonly_rel"]).stat().st_size != plan["gitonly_bytes"]:
        print("gitonly bytes != plan STOP", file=sys.stderr)
        sys.exit(2)
    for _mk in ["w34_input_mapping", "sp_input_mapping"]:
        im = plan[_mk]
        if guard.sha256_file(repo_root / im["input_rel"]) != im["runtime_sha256"]:
            print(f"runtime input hash != plan {_mk} STOP", file=sys.stderr)
            sys.exit(2)
        if (repo_root / im["input_rel"]).stat().st_size != im["runtime_bytes"]:
            print(f"runtime input bytes != plan {_mk} STOP", file=sys.stderr)
            sys.exit(2)
    is_data = bool(a.data_preflight)
    if is_data:
        raw_root = pathlib.Path(plan["data_raw_root"])
        if not raw_root.is_absolute():
            raw_root = (pathlib.Path.cwd() / raw_root).resolve()
        real_root = pathlib.Path(plan["real_raw_root"])
        if not real_root.is_absolute():
            real_root = (pathlib.Path.cwd() / real_root).resolve()
        if real_root.exists() or os.path.lexists(real_root):
            print(f"real RAW exists STOP {real_root} (must stay absent in DATA mode)", file=sys.stderr)
            sys.exit(2)
        if raw_root.exists():
            print(f"DATA RAW exists STOP {raw_root}", file=sys.stderr)
            sys.exit(2)
        raw_root.mkdir(parents=True, exist_ok=False)
        (raw_root / "exclusive-marker.txt").write_text(f"parent-stage-validation-SP DATA pid={os.getpid()} utc={guard.utc_now()}\n")
        (raw_root / "plan-path.txt").write_text(str(plan_path) + "\n")
        (raw_root / "plan-sha256.txt").write_text(guard.sha256_file(plan_path) + "\n")
        (raw_root / "mode.txt").write_text("DATA-PREFLIGHT-SAME-PREFLIGHT-NO-CHILD\n")
        env = scrub(repo_root)
        cand_git = repo_root / ".git"
        try:
            ctx = parent_preflight(plan, plan_path, repo_root, bare_path, env, cand_git, raw_root)
        except SystemExit:
            raise
        except Exception as exc:
            try:
                (raw_root / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
            except Exception:
                pass
            print(f"FAIL exception {type(exc).__name__}: {exc}", file=sys.stderr)
            sys.exit(1)
        (raw_root / "summary.json").write_text(json.dumps({"issue": ISSUE, "mode": "DATA-PREFLIGHT", "head": ctx["head"], "physical": ctx["physical"], "input_ok": True, "outputs_present_34": True, "w34_report_carry_ok": True, "reports_absent_SP": True, "states_approved": True, "source_retention_ok": True, "real_raw_absent": True}, indent=2) + "\n")
        print(json.dumps({"DATA_PREFLIGHT_PASS": True, "physical": ctx["physical"], "head": ctx["head"], "mode": "SAME-PREFLIGHT"}))
        (raw_root / "UTC-end.txt").write_text(guard.utc_now() + "\n")
        return
    raw_root = pathlib.Path(plan["real_raw_root"])
    if not raw_root.is_absolute():
        raw_root = (pathlib.Path.cwd() / raw_root).resolve()
    if raw_root.exists():
        print(f"RAW root exists STOP {raw_root} (real marker must be absent before dispatch)", file=sys.stderr)
        sys.exit(2)
    raw_root.mkdir(parents=True, exist_ok=False)
    (raw_root / "exclusive-marker.txt").write_text(f"parent-stage-validation-SP pid={os.getpid()} utc={guard.utc_now()}\n")
    (raw_root / "plan-path.txt").write_text(str(plan_path) + "\n")
    (raw_root / "plan-sha256.txt").write_text(guard.sha256_file(plan_path) + "\n")
    (raw_root / "mode.txt").write_text("REAL-PREFLIGHT-THEN-CHILD\n")
    env = scrub(repo_root)
    cand_git = repo_root / ".git"
    try:
        ctx = parent_preflight(plan, plan_path, repo_root, bare_path, env, cand_git, raw_root)
        _run_child_and_postcheck(plan, plan_path, repo_root, bare_path, env, cand_git, raw_root, ctx)
    except SystemExit:
        raise
    except Exception as exc:
        try:
            (raw_root / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
        except Exception:
            pass
        print(f"FAIL exception {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)

def parent_preflight(plan, plan_path, repo_root, bare_path, env, cand_git, raw_root):
    if not cand_git.is_dir() or cand_git.is_symlink():
        fail(raw_root, ".git not independent dir", 2)
    if (cand_git / "commondir").exists() or (cand_git / "objects/info/alternates").exists():
        fail(raw_root, ".git has commondir/alternates", 2)
    if not bare_path.is_dir() or bare_path.is_symlink():
        fail(raw_root, "bare not independent dir", 2)
    if (bare_path / "objects/info/alternates").exists():
        fail(raw_root, "bare has alternates", 2)
    exp_head = plan["snapshot"]["head"]
    exp_tree = plan["snapshot"]["tree"]
    exp_parent = plan["snapshot"]["parent"]
    exp_total = plan["snapshot"]["tree_total"]
    exp_distinct = plan["snapshot"]["distinct"]
    source_head = plan["source_retention_head"]
    approval_head = plan["approval_head"]
    reviewed = plan["reviewed"]
    head = guard.git_run(["rev-parse", "--verify", "HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-001-HEAD").decode().strip()
    if head != exp_head:
        fail(raw_root, f"HEAD {head} != expected {exp_head}", 6)
    tree = guard.git_run(["rev-parse", "--verify", "HEAD^{tree}"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-002-tree").decode().strip()
    if tree != exp_tree:
        fail(raw_root, f"tree mismatch {tree} != {exp_tree}", 6)
    body = guard.git_run(["cat-file", "-p", "HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-003-catfile").decode()
    if f"tree {exp_tree}" not in body or f"parent {exp_parent}" not in body:
        fail(raw_root, f"catfile parent/tree mismatch (execution parent must be {exp_parent})", 6)
    try:
        guard.git_run(["merge-base", "--is-ancestor", reviewed, "HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-003b-reviewed-ancestor")
    except Exception:
        fail(raw_root, f"reviewed {reviewed} not ancestor of HEAD {exp_head}", 6)
    rev_type = guard.git_run(["cat-file", "-t", reviewed], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-003c-reviewed-type").decode().strip()
    if rev_type != "commit":
        fail(raw_root, f"reviewed {reviewed} not commit", 6)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-004-cand").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw_root, "pre-005-bare").decode()
    (raw_root / "pre-cand-showref.txt").write_text(cand_refs)
    (raw_root / "pre-bare-showref.txt").write_text(bare_refs)
    for br in ["refs/heads/weekly/2026-W34-v2-work", "refs/heads/special/efficient-llm-2026-work"]:
        if f"{approval_head} {br}" not in cand_refs:
            fail(raw_root, f"candidate missing {br} != approval {approval_head}", 6)
        if f"{approval_head} {br}" not in bare_refs:
            fail(raw_root, f"bare missing {br} != approval {approval_head}", 6)
    for tr in ["refs/remotes/origin/weekly/2026-W34-v2-work", "refs/remotes/origin/special/efficient-llm-2026-work"]:
        if tr not in cand_refs:
            fail(raw_root, f"tracking absent {tr}", 6)
        rp = guard.git_run(["rev-parse", "--verify", tr], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-006-track").decode().strip()
        if rp != approval_head:
            fail(raw_root, f"tracking {tr} {rp} != approval {approval_head}", 6)
    if f"{source_head} refs/heads/retained-source/deaa" not in bare_refs:
        fail(raw_root, f"bare retained-source/deaa != source head {source_head}", 6)
    cfg_txt = guard.git_run(["config", "--local", "--list"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-007-config").decode()
    if f"remote.origin.url={bare_path}" not in cfg_txt:
        fail(raw_root, "origin not absolute sibling bare", 6)
    (raw_root / "pre-config.txt").write_text(cfg_txt)
    cand_ls = guard.git_run(["ls-tree", "-r", "-z", exp_head], repo_root, env, cand_git, repo_root, 120, raw_root, "pre-008-lstree-cand-4daf")
    try:
        guard.git_run(["cat-file", "-t", exp_head], repo_root, env, bare_path, None, 60, raw_root, "pre-009a-bare-has-4daf-check").decode().strip()
        fail(raw_root, f"bare unexpectedly has execution HEAD {exp_head} (must stay approval-only, no push)", 6)
    except Exception:
        (raw_root / "pre-009a-bare-no-4daf.txt").write_text(f"bare lacks {exp_head} as designed (no push)\n")
    appr_head = plan["approval_head"]
    appr_total = plan["approval_snapshot"]["tree_total"]
    appr_distinct = plan["approval_snapshot"]["distinct"]
    appr_tree = plan["approval_snapshot"]["tree"]
    cand_ls_appr = guard.git_run(["ls-tree", "-r", "-z", appr_head], repo_root, env, cand_git, repo_root, 120, raw_root, "pre-008b-lstree-cand-approval")
    bare_ls_appr = guard.git_run(["ls-tree", "-r", "-z", appr_head], repo_root, env, bare_path, None, 120, raw_root, "pre-009b-lstree-bare-approval")
    if cand_ls_appr != bare_ls_appr:
        fail(raw_root, "ls-tree approval cand!=bare (preserved baseline drift)", 6)
    entries = {}
    for e in cand_ls.split(b"\0"):
        if not e:
            continue
        meta, p = e.split(b"\t", 1)
        mode, typ, oid = meta.decode("ascii").split()
        if typ != "blob" or mode not in ("100644", "100755"):
            fail(raw_root, "tree non-regular", 6)
        entries[p.decode("utf-8")] = (mode, oid)
    if len(entries) != exp_total or len(set(o for _, o in entries.values())) != exp_distinct:
        fail(raw_root, f"tree total/distinct mismatch {len(entries)}/{len(set(o for _, o in entries.values()))} != {exp_total}/{exp_distinct}", 6)
    appr_entries = {}
    for e in cand_ls_appr.split(b"\0"):
        if not e:
            continue
        meta, p = e.split(b"\t", 1)
        mode, typ, oid = meta.decode("ascii").split()
        if typ != "blob" or mode not in ("100644", "100755"):
            fail(raw_root, "approval tree non-regular", 6)
        appr_entries[p.decode("utf-8")] = (mode, oid)
    if len(appr_entries) != appr_total or len(set(o for _, o in appr_entries.values())) != appr_distinct:
        fail(raw_root, f"approval tree total/distinct mismatch {len(appr_entries)}/{len(set(o for _, o in appr_entries.values()))} != {appr_total}/{appr_distinct}", 6)
    srcm = json.loads(pathlib.Path(plan["source_manifest"]).read_text())
    old_srcm = json.loads(pathlib.Path(plan["old_source_manifest"]).read_text())
    if old_srcm["source_identity"]["author_head"] != source_head:
        fail(raw_root, "old manifest author_head != plan source_retention_head", 6)
    if srcm.get("old776_manifest_sha256") != plan["old_source_manifest_sha256"]:
        fail(raw_root, "new777 old776 link != old manifest pin", 6)
    gitonly = json.loads((repo_root / plan["gitonly_rel"]).read_text())
    gitonly_map = {r["path"]: (r["mode"], r["oid"]) for r in gitonly["files"]}
    for rel_key, sha_key, bk, tag in [("state_rel", "state_sha256", "state_bytes", "SP")]:
        ap = repo_root / plan[rel_key]
        pre_b = ap.read_bytes()
        if guard.sha256_bytes(pre_b) != plan[sha_key]:
            fail(raw_root, f"{tag} State != plan pin", 7)
        if len(pre_b) != plan[bk]:
            fail(raw_root, f"{tag} State bytes != plan", 7)
        (raw_root / "pre-state-bytes.bin").write_bytes(pre_b)
        pre_j = json.loads(pre_b.decode("utf-8"))
        if pre_j.get("lifecycle_state") != "ARCHITECTURE_ESTABLISHED":
            fail(raw_root, f"{tag} lifecycle !=ESTABLISHED", 7)
        if pre_j.get("human_gates", {}).get("architecture_review") != "approved":
            fail(raw_root, f"{tag} gate not approved", 7)
        if pre_j.get("next_action") != "stage:drafting-synthesis":
            fail(raw_root, f"{tag} next !=drafting-synthesis", 7)
        if pre_j.get("target_gate") != "ARCHITECTURE_REVIEW" or len(pre_j.get("history", [])) != 6:
            fail(raw_root, f"{tag} target/history", 7)
    wrel = plan["w34_state"]["rel"]
    wb = (repo_root / wrel).read_bytes()
    if guard.sha256_bytes(wb) != plan["w34_state"]["sha256"]:
        fail(raw_root, "W34 State != pin", 7)
    if len(wb) != plan["w34_state"]["bytes"]:
        fail(raw_root, "W34 State bytes != plan", 7)
    (raw_root / "pre-w34-state-bytes.bin").write_bytes(wb)
    wj = json.loads(wb.decode("utf-8"))
    if wj.get("lifecycle_state") != "ARCHITECTURE_ESTABLISHED":
        fail(raw_root, "W34 lifecycle !=ESTABLISHED", 7)
    if wj.get("human_gates", {}).get("architecture_review") != "approved" or wj.get("next_action") != "stage:drafting-synthesis":
        fail(raw_root, "W34 approved/drafting-synthesis", 7)
    if wj.get("target_gate") != "ARCHITECTURE_REVIEW" or len(wj.get("history", [])) != 6:
        fail(raw_root, "W34 target/history", 7)
    for rel, meta in plan["old_gate_sp"].items():
        ap = repo_root / rel
        if not ap.is_file() or ap.is_symlink() or guard.sha256_file(ap) != meta["sha256"]:
            fail(raw_root, f"SP old Gate != pin {rel}", 7)
        if ap.stat().st_size != meta["bytes"]:
            fail(raw_root, f"SP old Gate bytes != pin {rel}", 7)
    for rel, meta in plan["old_gate_w34"].items():
        ap = repo_root / rel
        if not ap.is_file() or ap.is_symlink() or guard.sha256_file(ap) != meta["sha256"]:
            fail(raw_root, f"W34 old Gate != pin {rel}", 7)
        if ap.stat().st_size != meta["bytes"]:
            fail(raw_root, f"W34 old Gate bytes != pin {rel}", 7)
    memo = plan["memo"]
    mp = repo_root / memo["rel"]
    if not mp.is_file() or mp.is_symlink() or guard.sha256_file(mp) != memo["sha256"]:
        fail(raw_root, "memo != pin", 7)
    if mp.stat().st_size != memo["bytes"]:
        fail(raw_root, "memo bytes != plan", 7)
    for wc in plan["w34_draft_outputs"] + plan["sp_draft_outputs"]:
        ap = repo_root / wc["path"]
        if not ap.is_file() or ap.is_symlink():
            fail(raw_root, f"draft output missing pre {wc['path']}", 7)
        data = ap.read_bytes()
        if len(data) != wc["bytes"] or guard.sha256_bytes(data) != wc["sha256"]:
            fail(raw_root, f"draft output bytes/sha != plan {wc['path']}", 7)
        if oct(ap.stat().st_mode & 0o777) != wc["phys"]:
            fail(raw_root, f"draft output mode != plan {wc['path']}", 7)
    wr = plan["w34_report_carry"]
    wrp = repo_root / wr["path"]
    if not wrp.is_file() or wrp.is_symlink():
        fail(raw_root, f"W34 report carry missing pre {wr['path']} (actual immutable W34 report must be present)", 7)
    wrdata = wrp.read_bytes()
    if len(wrdata) != wr["bytes"] or guard.sha256_bytes(wrdata) != wr["sha256"]:
        fail(raw_root, "W34 report carry bytes/sha != actual bound plan", 7)
    if oct(wrp.stat().st_mode & 0o777) != wr["phys"]:
        fail(raw_root, "W34 report carry mode != plan", 7)
    for rel in plan["allowed_new_outputs"]:
        if os.path.lexists(repo_root / rel):
            fail(raw_root, f"SP report present pre {rel} (must be absent)", 7)
    for chk in ["sources/2026-W34/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json", "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json"]:
        if os.path.lexists(repo_root / chk):
            fail(raw_root, f"canonical checkpoint present pre {chk} (must be absent)", 7)
    pre_inv = _walk_collect(plan, repo_root, entries, srcm, gitonly_map, raw_root)
    (raw_root / "pre-inventory.json").write_text(json.dumps(pre_inv, indent=2, sort_keys=True) + "\n")
    if len(pre_inv) != plan["pre_expected_physical"]:
        fail(raw_root, f"pre seen {len(pre_inv)} != {plan['pre_expected_physical']}", 6)
    absent = set(entries.keys()) - set(k for k in pre_inv.keys() if k in entries)
    if absent != set(gitonly_map.keys()):
        fail(raw_root, "absent != exact45", 6)
    _batchcheck_cand_only(repo_root, cand_git, entries, env, raw_root)
    _batchcheck(repo_root, cand_git, bare_path, appr_entries, env, raw_root)
    return {"entries": entries, "appr_entries": appr_entries, "srcm": srcm, "gitonly_map": gitonly_map, "pre_inv": pre_inv, "pre_cand_refs": cand_refs, "pre_bare_refs": bare_refs, "pre_cfg": cfg_txt, "head": head, "physical": len(pre_inv), "tree": tree}

def _run_child_and_postcheck(plan, plan_path, repo_root, bare_path, env, cand_git, raw_root, ctx):
    entries = ctx["entries"]
    srcm = ctx["srcm"]
    gitonly_map = ctx["gitonly_map"]
    pre_inv = ctx["pre_inv"]
    pre_cand_refs = ctx["pre_cand_refs"]
    pre_bare_refs = ctx["pre_bare_refs"]
    pre_cfg = ctx["pre_cfg"]
    exp_head = ctx["head"]
    arts = []
    for name, rel in sorted(plan["artifact_map"].items()):
        arts.extend(["--artifact", f"{name}={rel}"])
    launch_utc = utc_dashed()
    argv = ["python3", "-m", "scripts.survey_stage_validation_v2", "--repo-root", str(repo_root), "--state", plan["state_rel"]] + arts + ["--output", plan["output_rel"], "--recorded-at", launch_utc]
    for el in argv:
        if not isinstance(el, str):
            fail(raw_root, "argv element not string", 2)
    (raw_root / "real-argv.json").write_text(json.dumps(argv, indent=2) + "\n")
    (raw_root / "real-UTC.txt").write_text(launch_utc + "\n")
    (raw_root / "real-UTC-captured.txt").write_text(launch_utc + "\n")
    r = guard.run_supervised(argv, repo_root, env, 1200, raw_root, "000-top-child", 5, new_session=True)
    (raw_root / "child-classification.json").write_text(json.dumps({"exit": r["exit"], "timeout": r["timeout"], "killed": r["killed"], "pid": r["pid"], "pgid": r["pgid"], "wall_sec": r["wall"]}, indent=2) + "\n")
    post_ok = True
    post_err = ""
    try:
        _postcheck(plan, repo_root, bare_path, env, cand_git, entries, srcm, gitonly_map, pre_inv, raw_root, pre_cand_refs, pre_bare_refs, pre_cfg, exp_head, launch_utc)
    except Exception as exc:
        post_ok = False
        post_err = f"{type(exc).__name__}: {exc}"
        try:
            (raw_root / "post-observation-failure.txt").write_text(post_err + "\n")
        except Exception:
            pass
    if r["timeout"] or r["exit"] != 0:
        print(f"child failed timeout={r['timeout']} exit={r['exit']} post_ok={post_ok} STOP (not promoted)", file=sys.stderr)
        sys.exit(10 if r["timeout"] else r["exit"] if isinstance(r["exit"], int) and r["exit"] != 0 else 10)
    if not post_ok:
        print(f"postcheck failed after child0 (fail-closed, no rerun) {post_err} STOP", file=sys.stderr)
        sys.exit(8)
    print(json.dumps({"issue": ISSUE, "child_exit": r["exit"], "pid": r["pid"], "pgid": r["pgid"], "post_ok": True}))
    (raw_root / "UTC-end.txt").write_text(guard.utc_now() + "\n")

def _walk_collect(plan, repo_root, entries, srcm, gitonly_map, raw_root):
    input_rels = {plan["w34_input_mapping"]["input_rel"]: plan["w34_input_mapping"]["runtime_sha256"], plan["sp_input_mapping"]["input_rel"]: plan["sp_input_mapping"]["runtime_sha256"]}
    carry_map = {c["path"]: c for c in plan["w34_draft_outputs"] + plan["sp_draft_outputs"]}
    carry_map[plan["w34_report_carry"]["path"]] = plan["w34_report_carry"]
    found = {}
    for dirpath, dirnames, filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames:
            dirnames.remove(".git")
        for d in list(dirnames):
            full = pathlib.Path(dirpath) / d
            if full.is_symlink() or (os.path.lexists(full) and not full.is_dir()):
                fail(raw_root, f"alias dir {full.relative_to(repo_root)}", 6)
        for fn in filenames:
            full = pathlib.Path(dirpath) / fn
            rel = full.relative_to(repo_root).as_posix()
            if full.is_symlink() or (os.path.lexists(full) and not full.is_file()):
                fail(raw_root, f"alias file {rel}", 6)
            st = full.stat()
            if not stat.S_ISREG(st.st_mode):
                fail(raw_root, f"non-regular {rel}", 6)
            data = full.read_bytes()
            phys = oct(st.st_mode & 0o777)
            if rel in input_rels:
                if guard.sha256_bytes(data) != input_rels[rel]:
                    fail(raw_root, f"preserved input bytes != plan {rel}", 6)
                found[rel] = {"sha256": guard.sha256_bytes(data), "git_mode": "extra-input", "phys": phys}
                continue
            if rel in carry_map:
                exp = carry_map[rel]
                if len(data) != exp["bytes"] or guard.sha256_bytes(data) != exp["sha256"]:
                    fail(raw_root, f"draft/carry bytes/sha != plan {rel}", 6)
                if phys != exp.get("phys", "0o644"):
                    fail(raw_root, f"draft/carry mode != plan {rel}", 6)
                found[rel] = {"sha256": guard.sha256_bytes(data), "git_mode": "carry", "phys": phys}
                continue
            if rel not in entries:
                fail(raw_root, f"extra file {rel}", 6)
            expmode, expoid = entries[rel]
            if guard.git_blob_oid(data) != expoid:
                fail(raw_root, f"working != tree {rel}", 6)
            if rel in srcm["files"]:
                srow = srcm["files"][rel]
                if len(data) != srow["bytes"] or guard.sha256_bytes(data) != srow["sha256"]:
                    fail(raw_root, f"src bytes/sha {rel}", 6)
                if expmode != srow["git_mode"] or phys != srow["physical_mode"]:
                    fail(raw_root, f"src mode {rel}", 6)
            else:
                is_exec = (st.st_mode & 0o111) != 0
                if is_exec != (expmode == "100755"):
                    fail(raw_root, f"nonsource exec-bit {rel}", 6)
            found[rel] = {"sha256": guard.sha256_bytes(data), "git_mode": expmode, "phys": phys}
    return found

def _batchcheck_cand_only(repo_root, cand_git, entries, env, raw_root):
    import subprocess
    oids = sorted(set(o for _, o in entries.values()))
    blob_in = ("\n".join(oids) + "\n").encode()
    proc = subprocess.Popen(["git", f"--git-dir={cand_git}", "--literal-pathspecs", "cat-file", "--batch-check"], cwd=str(repo_root), env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=False)
    try:
        out, err = proc.communicate(input=blob_in, timeout=120)
        ec = proc.returncode
    except Exception:
        try:
            proc.terminate()
        except Exception:
            pass
        out, err = proc.communicate(timeout=5)
        ec = proc.returncode
    (raw_root / "pre-batch-4daf-cand-exit.txt").write_text(str(ec) + "\n")
    if ec != 0:
        fail(raw_root, f"batch 4daf cand exit {ec}", 6)

def _batchcheck(repo_root, cand_git, bare_path, entries, env, raw_root):
    import subprocess
    oids = sorted(set(o for _, o in entries.values()))
    blob_in = ("\n".join(oids) + "\n").encode()
    for label, gdir in [("cand", cand_git), ("bare", bare_path)]:
        proc = subprocess.Popen(["git", f"--git-dir={gdir}", "--literal-pathspecs", "cat-file", "--batch-check"], cwd=str(repo_root), env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=False)
        try:
            out, err = proc.communicate(input=blob_in, timeout=120)
            ec = proc.returncode
        except Exception:
            try:
                proc.terminate()
            except Exception:
                pass
            out, err = proc.communicate(timeout=5)
            ec = proc.returncode
        (raw_root / f"pre-batch-{label}-exit.txt").write_text(str(ec) + "\n")
        if ec != 0:
            fail(raw_root, f"batch {label} exit {ec}", 6)

def _strict_load(path):
    import json as _j
    def _strict(pairs):
        o = {}
        for k, v in pairs:
            if k in o:
                raise ValueError(f"duplicate JSON key {k!r} in {path}")
            o[k] = v
        return o
    with open(path, "r", encoding="utf-8") as fh:
        v = _j.load(fh, object_pairs_hook=_strict)
    if not isinstance(v, dict):
        raise ValueError(f"expected JSON object {path}")
    return v

def _postcheck(plan, repo_root, bare_path, env, cand_git, entries, srcm, gitonly_map, pre_inv, raw_root, pre_cand_refs, pre_bare_refs, pre_cfg, pre_head, launch_utc):
    head = guard.git_run(["rev-parse", "--verify", "HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "post-001-HEAD").decode().strip()
    if head != pre_head:
        fail(raw_root, "HEAD moved post (must stay 4daf)", 8)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw_root, "post-002-cand").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw_root, "post-003-bare").decode()
    if cand_refs != pre_cand_refs or bare_refs != pre_bare_refs:
        fail(raw_root, "refs moved post", 8)
    cfg_txt = guard.git_run(["config", "--local", "--list"], repo_root, env, cand_git, repo_root, 60, raw_root, "post-004-config").decode()
    if cfg_txt != pre_cfg:
        fail(raw_root, "config changed post", 8)
    if guard.sha256_file(repo_root / plan["state_rel"]) != plan["state_sha256"]:
        fail(raw_root, "SP State changed post (must stay approved bytes)", 8)
    if guard.sha256_file(repo_root / plan["w34_state"]["rel"]) != plan["w34_state"]["sha256"]:
        fail(raw_root, "W34 State changed post", 8)
    for rel, meta in plan["old_gate_sp"].items():
        if guard.sha256_file(repo_root / rel) != meta["sha256"]:
            fail(raw_root, f"SP old Gate changed post {rel}", 8)
    for rel, meta in plan["old_gate_w34"].items():
        if guard.sha256_file(repo_root / rel) != meta["sha256"]:
            fail(raw_root, f"W34 old Gate changed post {rel}", 8)
    wr = plan["w34_report_carry"]
    if guard.sha256_file(repo_root / wr["path"]) != wr["sha256"]:
        fail(raw_root, "W34 report carry changed post (must preserve actual W34 report)", 8)
    seen = set()
    cur_data = {}
    cur_mode = {}
    for dirpath, dirnames, filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames:
            dirnames.remove(".git")
        for d in list(dirnames):
            full = pathlib.Path(dirpath) / d
            if full.is_symlink() or (os.path.lexists(full) and not full.is_dir()):
                fail(raw_root, f"alias dir post {full.relative_to(repo_root)}", 8)
        for fn in filenames:
            full = pathlib.Path(dirpath) / fn
            rel = full.relative_to(repo_root).as_posix()
            if full.is_symlink() or (os.path.lexists(full) and not full.is_file()):
                fail(raw_root, f"alias file post {rel}", 8)
            st = full.stat()
            if not stat.S_ISREG(st.st_mode):
                fail(raw_root, f"non-regular post {rel}", 8)
            seen.add(rel)
            data = full.read_bytes()
            cur_data[rel] = data
            cur_mode[rel] = oct(st.st_mode & 0o777)
    allowed_new = set(plan["allowed_new_outputs"])
    pre_set = set(pre_inv.keys())
    if seen != (pre_set | allowed_new):
        fail(raw_root, f"seen != pre-set+1new (seen={len(seen)} pre={len(pre_set)} new=1)", 8)
    if len(seen) != plan["post_expected_physical"]:
        fail(raw_root, f"post seen {len(seen)} != {plan['post_expected_physical']}", 8)
    for pth in gitonly_map.keys():
        if os.path.lexists(repo_root / pth):
            fail(raw_root, f"gitonly present {pth}", 8)
    if set(entries.keys()) - (seen & set(entries.keys())) != set(gitonly_map.keys()):
        fail(raw_root, "absent != exact45 post", 8)
    for rel in seen:
        if rel in allowed_new:
            continue
        if rel not in pre_inv:
            fail(raw_root, f"seen not in pre {rel}", 8)
        data = cur_data[rel]
        if rel in entries:
            if guard.git_blob_oid(data) != entries[rel][1]:
                fail(raw_root, f"byte changed {rel}", 8)
        if pre_inv[rel]["sha256"] != guard.sha256_bytes(data):
            fail(raw_root, f"drift vs pre {rel}", 8)
        if cur_mode[rel] != pre_inv[rel]["phys"]:
            fail(raw_root, f"mode changed {rel}", 8)
    out_rel = plan["output_rel"]
    rp = repo_root / out_rel
    if not rp.is_file() or rp.is_symlink():
        fail(raw_root, f"report missing post {out_rel} (must be present, not absent)", 8)
    rep = _strict_load(rp)
    if set(rep.keys()) != {"schema_version", "check_id", "status", "issue_id", "from_state", "to_state", "production_state", "production_profile", "implementation_commit_sha", "contract", "artifacts", "recorded_at"}:
        fail(raw_root, f"report 12 fields != expected {sorted(rep.keys())}", 8)
    if rep.get("from_state") != "ARCHITECTURE_ESTABLISHED" or rep.get("to_state") != "DRAFT_COMPLETE":
        fail(raw_root, "report from/to != ARCH_ESTAB/DRAFT_COMPLETE", 8)
    if rep.get("issue_id") != ISSUE or rep.get("check_id") != "CORE_STAGE_CONTRACT" or rep.get("status") != "PASS":
        fail(raw_root, "report identity/status != expected", 8)
    if rep.get("implementation_commit_sha") != plan["snapshot"]["head"]:
        fail(raw_root, "report HEAD != 4daf", 8)
    try:
        saved_argv = json.loads((raw_root / "real-argv.json").read_text())
        saved_utc = (raw_root / "real-UTC-captured.txt").read_text().strip()
    except Exception:
        fail(raw_root, "saved launch argv/UTC missing pre-Popen (must save before child)", 8)
    try:
        idx = saved_argv.index("--recorded-at")
        saved_recorded = saved_argv[idx+1]
    except Exception:
        fail(raw_root, "saved argv --recorded-at missing", 8)
    if saved_recorded != launch_utc or saved_utc != launch_utc:
        fail(raw_root, "saved launch UTC != captured once (must be single instant)", 8)
    if rep.get("recorded_at") != launch_utc:
        fail(raw_root, "report recorded_at != captured launch UTC (not plan prepared time)", 8)
    arts = rep.get("artifacts")
    if not isinstance(arts, list) or len(arts) != 20:
        fail(raw_root, f"report artifacts !=20 (got {len(arts) if isinstance(arts, list) else type(arts)})", 8)
    by_name = {r.get("name"): r for r in arts}
    if set(by_name.keys()) != set(plan["artifact_map"].keys()):
        fail(raw_root, "report artifact names !=20 expected", 8)
    for name, rel in plan["artifact_map"].items():
        row = by_name[name]
        if row.get("path") != rel:
            fail(raw_root, f"report artifact path != plan {name}", 8)
        live = repo_root / rel
        if guard.sha256_file(live) != row.get("sha256"):
            fail(raw_root, f"report artifact sha != live {name}", 8)
    for chk in ["sources/2026-W34/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json", "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json"]:
        if os.path.lexists(repo_root / chk):
            fail(raw_root, f"canonical checkpoint present post {chk} (report-only must not advance)", 8)

if __name__ == "__main__":
    main()
