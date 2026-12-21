#!/usr/bin/env python3
"""SP drafting REAL continuation parent (preparation DATA only in this dispatch).
New execution on 4daf (parent 004269/tree 8166/tree_total 12357/distinct 4158),
code source-retention deaa (old776 author_head), approval branches 004269,
reviewed 2454 ancestor. Preserves original runtime/bare/SP14 byte-exact.
W34 actual 13 are immutable carry (present pre, protected), SP 21 absent pre.
Baseline pre 12327 = committed 12357-45 +2 inputs +W34 13; post 12348 = pre+21.
Reuses proved content_guard.run_supervised (19030B 141f...) with SHA checked BEFORE import.
Supports packet-only --data-preflight mode calling SAME parent_preflight
function as real mode, then STOP no child/project import. Separate exclusive
DATA raw, not real marker. Real mode still runs full prechecks.
No project imports. No reconstruct Git. Isolated readonly Git only.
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
    try: (raw / "failure.txt").write_text(msg + "\n")
    except Exception: pass
    print(f"FAIL: {msg}", file=sys.stderr); sys.exit(code)

def scrub(repo_root):
    e = dict(os.environ)
    for k in list(e.keys()):
        if k.startswith("GIT_") or k in ("PYTHONPATH","PYTHONHOME","PYTHONSTARTUP","PYTHONSAFEPATH","__PYVENV_LAUNCHER__"):
            del e[k]
    e.update({"GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1",
              "GIT_CONFIG_GLOBAL":"/dev/null","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1",
              "PYTHONPATH":str(repo_root)})
    return e

def utc_dashed():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--data-preflight", action="store_true", default=False)
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve()
    plan = json.loads(plan_path.read_text())
    for k in ["repo_root","bare_path","guard_path","guard_sha256","guard_bytes","source_manifest","source_manifest_sha256","source_manifest_bytes","old_source_manifest","old_source_manifest_sha256","old_source_manifest_bytes","source_retention_head","approval_head","reviewed","gitonly_rel","gitonly_sha256","gitonly_bytes","input_mapping","w34_input_mapping","w34_carry","state_rel","state_sha256","state_bytes","w34_state","old_gate_sp","old_gate_w34","snapshot","approval_snapshot","pre_expected_physical","post_expected_physical","allowed_new_outputs","allowed_new_outputs_count","expected_package_ids","real_raw_root","data_raw_root","timeout_sec","issue_id"]:
        if k not in plan:
            print(f"plan missing {k} STOP", file=sys.stderr); sys.exit(2)
    if plan["issue_id"] != ISSUE:
        print("plan issue must be SP STOP", file=sys.stderr); sys.exit(2)
    if plan["timeout_sec"] != 1200 or plan["snapshot"]["remaining45"] != 45:
        print("plan timeout/remaining45 !=1200/45 STOP", file=sys.stderr); sys.exit(2)
    if plan["allowed_new_outputs_count"] != 21 or len(plan["allowed_new_outputs"]) != 21:
        print("plan SP allowed must be 21 STOP", file=sys.stderr); sys.exit(2)
    if len(plan["w34_carry"]) != 13:
        print("plan W34 carry must be 13 STOP", file=sys.stderr); sys.exit(2)
    if len(plan["expected_package_ids"]) != 9:
        print("plan SP packages must be 9 STOP", file=sys.stderr); sys.exit(2)
    if plan["snapshot"]["head"] == plan["source_retention_head"]:
        print("plan conflates execution HEAD with source head STOP", file=sys.stderr); sys.exit(2)
    if plan["snapshot"]["parent"] == plan["source_retention_head"]:
        print("plan conflates execution parent with source head STOP", file=sys.stderr); sys.exit(2)
    repo_root = pathlib.Path(plan["repo_root"])
    bare_path = pathlib.Path(plan["bare_path"])
    if not repo_root.is_absolute() or not bare_path.is_absolute():
        print("repo/bare must be absolute STOP", file=sys.stderr); sys.exit(2)
    for key, shk, bk in [("source_manifest","source_manifest_sha256","source_manifest_bytes"),("old_source_manifest","old_source_manifest_sha256","old_source_manifest_bytes")]:
        p = pathlib.Path(plan[key])
        if guard.sha256_file(p) != plan[shk]:
            print(f"pin hash != plan {key} STOP", file=sys.stderr); sys.exit(2)
        if p.stat().st_size != plan[bk]:
            print(f"pin bytes != plan {key} STOP", file=sys.stderr); sys.exit(2)
    srcm_raw = json.loads(pathlib.Path(plan["source_manifest"]).read_text())
    old_raw = json.loads(pathlib.Path(plan["old_source_manifest"]).read_text())
    try:
        manifest_author = old_raw["source_identity"]["author_head"]
    except Exception:
        print("old manifest source_identity.author_head missing STOP", file=sys.stderr); sys.exit(2)
    if plan["source_retention_head"] != manifest_author:
        print(f"plan source_retention_head != old manifest author_head STOP", file=sys.stderr); sys.exit(2)
    try:
        linked_old = srcm_raw["old776_manifest_sha256"]
    except Exception:
        linked_old = None
    if linked_old != plan["old_source_manifest_sha256"]:
        print(f"new777 old776 link != old manifest pin STOP", file=sys.stderr); sys.exit(2)
    if guard.sha256_file(repo_root / plan["gitonly_rel"]) != plan["gitonly_sha256"]:
        print("gitonly hash != plan STOP", file=sys.stderr); sys.exit(2)
    if (repo_root / plan["gitonly_rel"]).stat().st_size != plan["gitonly_bytes"]:
        print("gitonly bytes != plan STOP", file=sys.stderr); sys.exit(2)
    im = plan["input_mapping"]
    if guard.sha256_file(repo_root / im["input_rel"]) != im["runtime_sha256"]:
        print("runtime SP input hash != plan STOP", file=sys.stderr); sys.exit(2)
    if (repo_root / im["input_rel"]).stat().st_size != im["runtime_bytes"]:
        print("runtime SP input bytes != plan STOP", file=sys.stderr); sys.exit(2)
    wim = plan["w34_input_mapping"]
    if guard.sha256_file(repo_root / wim["input_rel"]) != wim["runtime_sha256"]:
        print("runtime W34 input hash != plan STOP", file=sys.stderr); sys.exit(2)
    if (repo_root / wim["input_rel"]).stat().st_size != wim["runtime_bytes"]:
        print("runtime W34 input bytes != plan STOP", file=sys.stderr); sys.exit(2)
    is_data = bool(a.data_preflight)
    if is_data:
        raw_root = pathlib.Path(plan["data_raw_root"])
        if not raw_root.is_absolute():
            raw_root = (pathlib.Path.cwd() / raw_root).resolve()
        real_root = pathlib.Path(plan["real_raw_root"])
        if not real_root.is_absolute():
            real_root = (pathlib.Path.cwd() / real_root).resolve()
        if real_root.exists() or os.path.lexists(real_root):
            print(f"real RAW exists STOP {real_root} (must stay absent in DATA mode)", file=sys.stderr); sys.exit(2)
        if raw_root.exists():
            print(f"DATA RAW exists STOP {raw_root}", file=sys.stderr); sys.exit(2)
        raw_root.mkdir(parents=True, exist_ok=False)
        (raw_root / "exclusive-marker.txt").write_text(f"parent-drafting-SP-real DATA pid={os.getpid()} utc={guard.utc_now()}\n")
        (raw_root / "plan-path.txt").write_text(str(plan_path)+"\n")
        (raw_root / "plan-sha256.txt").write_text(guard.sha256_file(plan_path)+"\n")
        (raw_root / "mode.txt").write_text("DATA-PREFLIGHT-SAME-PREFLIGHT-NO-CHILD\n")
        env = scrub(repo_root)
        cand_git = repo_root / ".git"
        try:
            ctx = parent_preflight(plan, plan_path, repo_root, bare_path, env, cand_git, raw_root)
        except SystemExit:
            raise
        except Exception as exc:
            try: (raw_root / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
            except Exception: pass
            print(f"FAIL exception {type(exc).__name__}: {exc}", file=sys.stderr)
            sys.exit(1)
        (raw_root / "summary.json").write_text(json.dumps({"issue":ISSUE,"mode":"DATA-PREFLIGHT","head":ctx["head"],"physical":ctx["physical"],"input_ok":True,"outputs_absent":True,"w34_carry_ok":True,"states_approved":True,"source_retention_ok":True,"real_raw_absent":True}, indent=2)+"\n")
        print(json.dumps({"DATA_PREFLIGHT_PASS":True,"physical":ctx["physical"],"head":ctx["head"],"mode":"SAME-PREFLIGHT"}))
        (raw_root / "UTC-end.txt").write_text(guard.utc_now()+"\n")
        return
    raw_root = pathlib.Path(plan["real_raw_root"])
    if not raw_root.is_absolute():
        raw_root = (pathlib.Path.cwd() / raw_root).resolve()
    if raw_root.exists():
        print(f"RAW root exists STOP {raw_root} (real marker must be absent before dispatch)", file=sys.stderr); sys.exit(2)
    raw_root.mkdir(parents=True, exist_ok=False)
    (raw_root / "exclusive-marker.txt").write_text(f"parent-drafting-SP-real pid={os.getpid()} utc={guard.utc_now()}\n")
    (raw_root / "plan-path.txt").write_text(str(plan_path)+"\n")
    (raw_root / "plan-sha256.txt").write_text(guard.sha256_file(plan_path)+"\n")
    (raw_root / "mode.txt").write_text("REAL-PREFLIGHT-THEN-CHILD\n")
    env = scrub(repo_root)
    cand_git = repo_root / ".git"
    try:
        ctx = parent_preflight(plan, plan_path, repo_root, bare_path, env, cand_git, raw_root)
        _run_child_and_postcheck(plan, plan_path, repo_root, bare_path, env, cand_git, raw_root, ctx)
    except SystemExit:
        raise
    except Exception as exc:
        try: (raw_root / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
        except Exception: pass
        print(f"FAIL exception {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)

def parent_preflight(plan, plan_path, repo_root, bare_path, env, cand_git, raw_root):
    """SAME preflight used by DATA and REAL modes. No child, no project import."""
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
    head = guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-001-HEAD").decode().strip()
    if head != exp_head:
        fail(raw_root, f"HEAD {head} != expected {exp_head}", 6)
    tree = guard.git_run(["rev-parse","--verify","HEAD^{tree}"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-002-tree").decode().strip()
    if tree != exp_tree:
        fail(raw_root, f"tree mismatch {tree} != {exp_tree}", 6)
    body = guard.git_run(["cat-file","-p","HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-003-catfile").decode()
    if f"tree {exp_tree}" not in body or f"parent {exp_parent}" not in body:
        fail(raw_root, f"catfile parent/tree mismatch (execution parent must be {exp_parent})", 6)
    try:
        guard.git_run(["merge-base","--is-ancestor",reviewed,"HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-003b-reviewed-ancestor")
    except Exception:
        fail(raw_root, f"reviewed {reviewed} not ancestor of HEAD {exp_head}", 6)
    rev_type = guard.git_run(["cat-file","-t",reviewed], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-003c-reviewed-type").decode().strip()
    if rev_type != "commit":
        fail(raw_root, f"reviewed {reviewed} not commit", 6)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-004-cand").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw_root, "pre-005-bare").decode()
    (raw_root / "pre-cand-showref.txt").write_text(cand_refs)
    (raw_root / "pre-bare-showref.txt").write_text(bare_refs)
    for br in ["refs/heads/weekly/2026-W34-v2-work","refs/heads/special/efficient-llm-2026-work"]:
        if f"{approval_head} {br}" not in cand_refs:
            fail(raw_root, f"candidate missing {br} != approval {approval_head}", 6)
        if f"{approval_head} {br}" not in bare_refs:
            fail(raw_root, f"bare missing {br} != approval {approval_head}", 6)
    for tr in ["refs/remotes/origin/weekly/2026-W34-v2-work","refs/remotes/origin/special/efficient-llm-2026-work"]:
        if tr not in cand_refs:
            fail(raw_root, f"tracking absent {tr}", 6)
        rp = guard.git_run(["rev-parse","--verify",tr], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-006-track").decode().strip()
        if rp != approval_head:
            fail(raw_root, f"tracking {tr} {rp} != approval {approval_head}", 6)
    if f"{source_head} refs/heads/retained-source/deaa" not in bare_refs:
        fail(raw_root, f"bare retained-source/deaa != source head {source_head} (code source, not execution)", 6)
    cfg_txt = guard.git_run(["config","--local","--list"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-007-config").decode()
    if f"remote.origin.url={bare_path}" not in cfg_txt:
        fail(raw_root, "origin not absolute sibling bare", 6)
    (raw_root / "pre-config.txt").write_text(cfg_txt)
    cand_ls = guard.git_run(["ls-tree","-r","-z",exp_head], repo_root, env, cand_git, repo_root, 120, raw_root, "pre-008-lstree-cand-4daf")
    try:
        bare_has_4daf = guard.git_run(["cat-file","-t",exp_head], repo_root, env, bare_path, None, 60, raw_root, "pre-009a-bare-has-4daf-check").decode().strip()
        fail(raw_root, f"bare unexpectedly has execution HEAD {exp_head} (must stay approval-only, no push)", 6)
    except Exception as exc:
        (raw_root / "pre-009a-bare-no-4daf.txt").write_text(f"bare lacks {exp_head} as designed (no push)\n")
    appr_head = plan["approval_head"]
    appr_total = plan["approval_snapshot"]["tree_total"]
    appr_distinct = plan["approval_snapshot"]["distinct"]
    appr_tree = plan["approval_snapshot"]["tree"]
    cand_ls_appr = guard.git_run(["ls-tree","-r","-z",appr_head], repo_root, env, cand_git, repo_root, 120, raw_root, "pre-008b-lstree-cand-approval")
    bare_ls_appr = guard.git_run(["ls-tree","-r","-z",appr_head], repo_root, env, bare_path, None, 120, raw_root, "pre-009b-lstree-bare-approval")
    if cand_ls_appr != bare_ls_appr:
        fail(raw_root, "ls-tree approval cand!=bare (preserved baseline drift)", 6)
    entries = {}
    for e in cand_ls.split(b"\0"):
        if not e:
            continue
        meta, p = e.split(b"\t", 1)
        mode, typ, oid = meta.decode("ascii").split()
        if typ != "blob" or mode not in ("100644","100755"):
            fail(raw_root, "tree non-regular", 6)
        entries[p.decode("utf-8")] = (mode, oid)
    if len(entries) != exp_total or len(set(o for _,o in entries.values())) != exp_distinct:
        fail(raw_root, f"tree total/distinct mismatch {len(entries)}/{len(set(o for _,o in entries.values()))} != {exp_total}/{exp_distinct}", 6)
    appr_entries = {}
    for e in cand_ls_appr.split(b"\0"):
        if not e:
            continue
        meta, p = e.split(b"\t", 1)
        mode, typ, oid = meta.decode("ascii").split()
        if typ != "blob" or mode not in ("100644","100755"):
            fail(raw_root, "approval tree non-regular", 6)
        appr_entries[p.decode("utf-8")] = (mode, oid)
    if len(appr_entries) != appr_total or len(set(o for _,o in appr_entries.values())) != appr_distinct:
        fail(raw_root, f"approval tree total/distinct mismatch {len(appr_entries)}/{len(set(o for _,o in appr_entries.values()))} != {appr_total}/{appr_distinct}", 6)
    if plan["approval_snapshot"]["tree"] != appr_tree:
        fail(raw_root, "approval tree pin mismatch (plan)", 6)
    srcm = json.loads(pathlib.Path(plan["source_manifest"]).read_text())
    old_srcm = json.loads(pathlib.Path(plan["old_source_manifest"]).read_text())
    if old_srcm["source_identity"]["author_head"] != source_head:
        fail(raw_root, "old manifest author_head != plan source_retention_head", 6)
    if srcm["old776_manifest_sha256"] != plan["old_source_manifest_sha256"]:
        fail(raw_root, "new777 old776 link != old manifest pin", 6)
    gitonly = json.loads((repo_root / plan["gitonly_rel"]).read_text())
    gitonly_map = {r["path"]: (r["mode"], r["oid"]) for r in gitonly["files"]}
    for rel_key, sha_key, bk, tag in [("state_rel","state_sha256","state_bytes","SP")]:
        ap = repo_root / plan[rel_key]
        pre_b = ap.read_bytes()
        if guard.sha256_bytes(pre_b) != plan[sha_key]:
            fail(raw_root, f"{tag} State != plan pin", 7)
        if len(pre_b) != plan[bk]:
            fail(raw_root, f"{tag} State bytes != plan", 7)
        (raw_root / "pre-state-bytes.bin").write_bytes(pre_b)
        pre_j = json.loads(pre_b.decode("utf-8"))
        if pre_j["lifecycle_state"] != "ARCHITECTURE_ESTABLISHED":
            fail(raw_root, f"{tag} lifecycle !=ESTABLISHED", 7)
        if pre_j["human_gates"]["architecture_review"] != "approved":
            fail(raw_root, f"{tag} gate not approved", 7)
        if pre_j["next_action"] != "stage:drafting-synthesis":
            fail(raw_root, f"{tag} next !=drafting-synthesis", 7)
        if pre_j["target_gate"] != "ARCHITECTURE_REVIEW" or len(pre_j["history"]) != 6:
            fail(raw_root, f"{tag} target/history", 7)
    wrel = plan["w34_state"]["rel"]
    wsha = plan["w34_state"]["sha256"]
    wbytes = plan["w34_state"]["bytes"]
    wb = (repo_root / wrel).read_bytes()
    if guard.sha256_bytes(wb) != wsha:
        fail(raw_root, "W34 State != pin", 7)
    if len(wb) != wbytes:
        fail(raw_root, "W34 State bytes != plan", 7)
    (raw_root / "pre-w34-state-bytes.bin").write_bytes(wb)
    wj = json.loads(wb.decode("utf-8"))
    if wj["human_gates"]["architecture_review"] != "approved" or wj["next_action"] != "stage:drafting-synthesis":
        fail(raw_root, "W34 approved/drafting-synthesis", 7)
    if wj["lifecycle_state"] != "ARCHITECTURE_ESTABLISHED":
        fail(raw_root, "W34 lifecycle !=ESTABLISHED", 7)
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
    for rel in plan["allowed_new_outputs"]:
        if os.path.lexists(repo_root / rel):
            fail(raw_root, f"SP draft output present pre {rel} (must be absent)", 7)
    for wc in plan["w34_carry"]:
        ap = repo_root / wc["path"]
        if not ap.is_file() or ap.is_symlink():
            fail(raw_root, f"W34 carry missing pre {wc['path']}", 7)
        data = ap.read_bytes()
        if len(data) != wc["bytes"]:
            fail(raw_root, f"W34 carry bytes != plan {wc['path']}", 7)
        if guard.sha256_bytes(data) != wc["sha256"]:
            fail(raw_root, f"W34 carry sha != plan {wc['path']}", 7)
        if oct(ap.stat().st_mode & 0o777) != wc["phys"]:
            fail(raw_root, f"W34 carry mode != plan {wc['path']}", 7)
    pre_inv = _walk_collect(plan, repo_root, entries, srcm, gitonly_map, raw_root)
    (raw_root / "pre-inventory.json").write_text(json.dumps(pre_inv, indent=2, sort_keys=True)+"\n")
    if len(pre_inv) != plan["pre_expected_physical"]:
        fail(raw_root, f"pre seen {len(pre_inv)} != {plan['pre_expected_physical']}", 6)
    absent = set(entries.keys()) - set(k for k in pre_inv.keys() if k in entries)
    if absent != set(gitonly_map.keys()):
        fail(raw_root, "absent != exact45", 6)
    _batchcheck_cand_only(repo_root, cand_git, entries, env, raw_root)
    _batchcheck(repo_root, cand_git, bare_path, appr_entries, env, raw_root)
    return {"entries":entries,"appr_entries":appr_entries,"srcm":srcm,"gitonly_map":gitonly_map,"pre_inv":pre_inv,"pre_cand_refs":cand_refs,"pre_bare_refs":bare_refs,"pre_cfg":cfg_txt,"head":head,"physical":len(pre_inv),"tree":tree}

def _run_child_and_postcheck(plan, plan_path, repo_root, bare_path, env, cand_git, raw_root, ctx):
    entries = ctx["entries"]; srcm = ctx["srcm"]; gitonly_map = ctx["gitonly_map"]; pre_inv = ctx["pre_inv"]
    pre_cand_refs = ctx["pre_cand_refs"]; pre_bare_refs = ctx["pre_bare_refs"]; pre_cfg = ctx["pre_cfg"]; exp_head = ctx["head"]
    input_rel = plan["input_mapping"]["input_rel"]
    argv = ["python3","-m","scripts.run_drafting_synthesis_v2_agent","--repo-root",str(repo_root),
            "--state",plan["state_rel"],"--input",input_rel]
    for el in argv:
        if not isinstance(el, str):
            fail(raw_root, "argv element not string", 2)
    (raw_root / "real-argv.json").write_text(json.dumps(argv, indent=2)+"\n")
    (raw_root / "real-UTC.txt").write_text(utc_dashed()+"\n")
    r = guard.run_supervised(argv, repo_root, env, 1200, raw_root, "000-top-child", 5, new_session=True)
    (raw_root / "child-classification.json").write_text(json.dumps(
        {"exit":r["exit"],"timeout":r["timeout"],"killed":r["killed"],"pid":r["pid"],"pgid":r["pgid"],"wall_sec":r["wall"]}, indent=2)+"\n")
    post_ok = True
    post_err = ""
    try:
        _postcheck(plan, repo_root, bare_path, env, cand_git, entries, srcm, gitonly_map,
                   pre_inv, raw_root, pre_cand_refs, pre_bare_refs, pre_cfg, exp_head)
    except Exception as exc:
        post_ok = False
        post_err = f"{type(exc).__name__}: {exc}"
        try: (raw_root / "post-observation-failure.txt").write_text(post_err+"\n")
        except Exception: pass
    if r["timeout"] or r["exit"] != 0:
        print(f"child failed timeout={r['timeout']} exit={r['exit']} post_ok={post_ok} STOP (not promoted)", file=sys.stderr)
        sys.exit(10 if r["timeout"] else r["exit"] if isinstance(r["exit"], int) and r["exit"] != 0 else 10)
    if not post_ok:
        print(f"postcheck failed after child0 (fail-closed, no rerun) {post_err} STOP", file=sys.stderr)
        sys.exit(8)
    print(json.dumps({"issue":ISSUE,"child_exit":r["exit"],"pid":r["pid"],"pgid":r["pgid"],"post_ok":True}))
    (raw_root / "UTC-end.txt").write_text(guard.utc_now()+"\n")

def _walk_collect(plan, repo_root, entries, srcm, gitonly_map, raw_root):
    input_rel = plan["input_mapping"]["input_rel"]
    input_sha = plan["input_mapping"]["runtime_sha256"]
    input_bytes = plan["input_mapping"]["runtime_bytes"]
    w34_rel = plan["w34_input_mapping"]["input_rel"]
    w34_sha = plan["w34_input_mapping"]["runtime_sha256"]
    w34_bytes = plan["w34_input_mapping"]["runtime_bytes"]
    carry_map = {c["path"]: c for c in plan["w34_carry"]}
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
            if rel == input_rel:
                if guard.sha256_bytes(data) != input_sha:
                    fail(raw_root, "SP runtime input bytes != plan", 6)
                if len(data) != input_bytes:
                    fail(raw_root, "SP runtime input size != plan", 6)
                found[rel] = {"sha256":guard.sha256_bytes(data),"git_mode":"extra-input","phys":phys}
                continue
            if rel == w34_rel:
                if guard.sha256_bytes(data) != w34_sha:
                    fail(raw_root, "W34 preserved input bytes != plan", 6)
                if len(data) != w34_bytes:
                    fail(raw_root, "W34 preserved input size != plan", 6)
                found[rel] = {"sha256":guard.sha256_bytes(data),"git_mode":"extra-input","phys":phys}
                continue
            if rel in carry_map:
                exp = carry_map[rel]
                if len(data) != exp["bytes"] or guard.sha256_bytes(data) != exp["sha256"]:
                    fail(raw_root, f"W34 carry bytes/sha {rel}", 6)
                if phys != exp["phys"]:
                    fail(raw_root, f"W34 carry mode {rel}", 6)
                found[rel] = {"sha256":guard.sha256_bytes(data),"git_mode":"w34-carry","phys":phys}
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
            found[rel] = {"sha256":guard.sha256_bytes(data),"git_mode":expmode,"phys":phys}
    return found

def _batchcheck_cand_only(repo_root, cand_git, entries, env, raw_root):
    import subprocess
    oids = sorted(set(o for _,o in entries.values()))
    blob_in = ("\n".join(oids)+"\n").encode()
    proc = subprocess.Popen(["git",f"--git-dir={cand_git}","--literal-pathspecs","cat-file","--batch-check"],
                            cwd=str(repo_root),env=env,stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=False)
    try:
        out, err = proc.communicate(input=blob_in,timeout=120); ec = proc.returncode
    except Exception:
        try: proc.terminate()
        except Exception: pass
        out, err = proc.communicate(timeout=5); ec = proc.returncode
    (raw_root / f"pre-batch-4daf-cand-exit.txt").write_text(str(ec)+"\n")
    if ec != 0:
        fail(raw_root, f"batch 4daf cand exit {ec}", 6)

def _batchcheck(repo_root, cand_git, bare_path, entries, env, raw_root):
    import subprocess
    oids = sorted(set(o for _,o in entries.values()))
    blob_in = ("\n".join(oids)+"\n").encode()
    for label, gdir in [("cand",cand_git),("bare",bare_path)]:
        proc = subprocess.Popen(["git",f"--git-dir={gdir}","--literal-pathspecs","cat-file","--batch-check"],
                                cwd=str(repo_root),env=env,stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=False)
        try:
            out, err = proc.communicate(input=blob_in,timeout=120); ec = proc.returncode
        except Exception:
            try: proc.terminate()
            except Exception: pass
            out, err = proc.communicate(timeout=5); ec = proc.returncode
        (raw_root / f"pre-batch-{label}-exit.txt").write_text(str(ec)+"\n")
        if ec != 0:
            fail(raw_root, f"batch {label} exit {ec}", 6)

def _strict_load(path):
    import json as _j
    def _strict(pairs):
        o = {}
        for k,v in pairs:
            if k in o:
                raise ValueError(f"duplicate JSON key {k!r} in {path}")
            o[k]=v
        return o
    with open(path, "r", encoding="utf-8") as fh:
        v = _j.load(fh, object_pairs_hook=_strict)
    if not isinstance(v, dict):
        raise ValueError(f"expected JSON object {path}")
    return v

def _postcheck(plan, repo_root, bare_path, env, cand_git, entries, srcm, gitonly_map,
               pre_inv, raw_root, pre_cand_refs, pre_bare_refs, pre_cfg, pre_head):
    head = guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "post-001-HEAD").decode().strip()
    if head != pre_head:
        fail(raw_root, f"HEAD moved post (must stay {pre_head})", 8)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw_root, "post-002-cand").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw_root, "post-003-bare").decode()
    if cand_refs != pre_cand_refs or bare_refs != pre_bare_refs:
        fail(raw_root, "refs moved post", 8)
    cfg_txt = guard.git_run(["config","--local","--list"], repo_root, env, cand_git, repo_root, 60, raw_root, "post-004-config").decode()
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
        fail(raw_root, f"seen != pre-set+21new (seen={len(seen)} pre={len(pre_set)} new=21)", 8)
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
    input_rel = plan["input_mapping"]["input_rel"]
    input_obj = _strict_load(repo_root / input_rel)
    if set(input_obj) != {"schema_version","issue_id","draft_version","runner","packages","synthesis"}:
        fail(raw_root, "input envelope invalid", 8)
    if input_obj["schema_version"] != "2.0-rc1" or input_obj["issue_id"] != ISSUE:
        fail(raw_root, "input identity mismatch", 8)
    runner = input_obj["runner"]
    if set(runner) != {"provider","model","invocation","generated_at","run_reference"}:
        fail(raw_root, "input runner 5 fields", 8)
    spec_by_id = {r["package_id"]: r for r in input_obj["packages"]}
    if set(spec_by_id) != set(plan["expected_package_ids"]):
        fail(raw_root, "input packages !=9 expected", 8)
    for pid in plan["expected_package_ids"]:
        pkg_path = repo_root / f"sources/SP-efficient-llm-2026/draft/v2/packages/{pid}/draft-package.json"
        res_path = repo_root / f"sources/SP-efficient-llm-2026/draft/v2/packages/{pid}/draft-result.json"
        if not pkg_path.is_file() or pkg_path.is_symlink() or not res_path.is_file() or res_path.is_symlink():
            fail(raw_root, f"missing draft pair {pid}", 8)
        pkg = _strict_load(pkg_path)
        res = _strict_load(res_path)
        if pkg["package_id"] != pid or res["package_id"] != pid:
            fail(raw_root, f"package_id mismatch {pid}", 8)
        if pkg["issue_id"] != ISSUE or res["issue_id"] != ISSUE:
            fail(raw_root, f"issue mismatch {pid}", 8)
        if res["runner"] != runner:
            fail(raw_root, f"runner != input {pid}", 8)
        spec = spec_by_id[pid]
        if res["headline"] != spec["headline"] or res["deck"] != spec["deck"]:
            fail(raw_root, f"headline/deck != input {pid}", 8)
        res_blocks = res["blocks"]
        if not isinstance(res_blocks, list) or len(res_blocks) == 0:
            fail(raw_root, f"result blocks missing {pid}", 8)
        bnd = res_blocks[-1]
        if bnd["block_id"] != f"{pid}-boundaries" or bnd["block_type"] != "CLAIM_BOUNDARY":
            fail(raw_root, f"auto boundary missing {pid}", 8)
        res_by_id = {b["block_id"]: b for b in res_blocks if isinstance(b, dict)}
        for ib in spec["blocks"]:
            bid = ib["block_id"]
            if bid not in res_by_id:
                fail(raw_root, f"block {bid} missing in result {pid}", 8)
            if res_by_id[bid]["text"] != ib["text"]:
                fail(raw_root, f"block text != input {pid}/{bid}", 8)
            if res_by_id[bid]["block_type"] != ib["block_type"]:
                fail(raw_root, f"block type != input {pid}/{bid}", 8)
    syn_in_path = repo_root / "sources/SP-efficient-llm-2026/draft/v2/profile-synthesis-input.json"
    syn_res_path = repo_root / "sources/SP-efficient-llm-2026/draft/v2/profile-synthesis-result.json"
    if not syn_in_path.is_file() or not syn_res_path.is_file():
        fail(raw_root, "synthesis pair missing", 8)
    syn_in = _strict_load(syn_in_path)
    syn_res = _strict_load(syn_res_path)
    if syn_res["runner"] != runner:
        fail(raw_root, "synthesis runner != input", 8)
    if syn_res["profile_payload"] != input_obj["synthesis"]["profile_payload"]:
        fail(raw_root, "synthesis profile_payload != input", 8)
    if syn_res["publication_payload"] != input_obj["synthesis"]["publication_payload"]:
        fail(raw_root, "synthesis publication_payload != input", 8)
    arch_path = repo_root / "sources/SP-efficient-llm-2026/draft/v2/interactive-drafting-synthesis-input.json"
    if not arch_path.is_file():
        fail(raw_root, "archive missing", 8)
    arch_obj = _strict_load(arch_path)
    if arch_obj != input_obj:
        fail(raw_root, "archive parsed != input parsed (semantic equality required)", 8)

if __name__ == "__main__":
    main()
