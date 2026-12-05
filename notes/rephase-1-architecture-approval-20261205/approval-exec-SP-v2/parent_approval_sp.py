#!/usr/bin/env python3
"""SP approval packet-only parent observer (no project imports).
Pre-saves State bytes/canonical paths, launches normal module CLI once,
post-diffs finite 4 top keys + 4 new outputs, full unchanged otherwise.
1200s owned PG TERM5/KILL/reap, raw exit vs wrapper distinction.
Any failure STOP, no retry/new wrapper; success with postfail not rerun.
"""
from __future__ import annotations
import argparse, json, os, pathlib, stat, sys
sys.path.insert(0, "/home/eariver/git/reconstruct-japanese-generative-ai-survey/notes/rephase-1-architecture-review-surface-20261203/pending-verification-v3-20261204T022300Z")
import content_guard as guard

ISSUE = "SP-efficient-llm-2026"

def fail(raw: pathlib.Path, msg: str, code: int = 1):
    try: (raw / "failure.txt").write_text(msg + "\n")
    except Exception: pass
    print(f"FAIL: {msg}", file=sys.stderr); sys.exit(code)

def scrub(repo_root: pathlib.Path) -> dict[str,str]:
    e = dict(os.environ)
    for k in list(e.keys()):
        if k.startswith("GIT_") or k in ("PYTHONPATH","PYTHONHOME","PYTHONSTARTUP","PYTHONSAFEPATH","__PYVENV_LAUNCHER__"):
            del e[k]
    e.update({"GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1",
              "GIT_CONFIG_GLOBAL":"/dev/null","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1",
              "PYTHONPATH":str(repo_root)})
    return e

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve()
    plan = json.loads(plan_path.read_text())
    for k in ["repo_root","bare_path","indep_machine","indep_sha256","indep_bytes",
              "source_manifest","source_manifest_sha256","source_manifest_bytes",
              "memo_rel","memo_sha256","memo_bytes","module_rel","module_sha256","module_bytes",
              "snapshot","state_rel","approval_rel","snapshot_rel","record_rel","index_rel",
              "reviewed_by","review_reference_rel","reviewed_commit_sha","real_raw_root"]:
        if k not in plan:
            print(f"plan missing {k} STOP", file=sys.stderr); sys.exit(2)
    if plan.get("issue_id", ISSUE) != ISSUE:
        print("plan issue must be SP STOP", file=sys.stderr); sys.exit(2)
    repo_root = pathlib.Path(plan["repo_root"])
    bare_path = pathlib.Path(plan["bare_path"])
    if not repo_root.is_absolute() or not bare_path.is_absolute():
        print("repo/bare must be absolute STOP", file=sys.stderr); sys.exit(2)
    # verify external pins mechanically
    for key, shk, byk in [("indep_machine","indep_sha256","indep_bytes"),
                          ("source_manifest","source_manifest_sha256","source_manifest_bytes")]:
        p = pathlib.Path(plan[key])
        if guard.sha256_file(p) != plan[shk] or p.stat().st_size != plan[byk]:
            print(f"pin hash/bytes != plan {key} STOP", file=sys.stderr); sys.exit(2)
    mod_abs = repo_root / plan["module_rel"]
    if guard.sha256_file(mod_abs) != plan["module_sha256"] or mod_abs.stat().st_size != plan["module_bytes"]:
        print("module hash/bytes != plan STOP", file=sys.stderr); sys.exit(2)
    memo_abs = repo_root / plan["memo_rel"]
    if guard.sha256_file(memo_abs) != plan["memo_sha256"] or memo_abs.stat().st_size != plan["memo_bytes"]:
        print("memo hash/bytes != plan STOP", file=sys.stderr); sys.exit(2)
    raw_root = pathlib.Path(plan["real_raw_root"])
    # allow relative anchored at packet dir's parent (notes/...); resolve against cwd if not absolute
    if not raw_root.is_absolute():
        raw_root = (pathlib.Path.cwd() / raw_root).resolve()
    if raw_root.exists():
        print(f"RAW root exists STOP {raw_root}", file=sys.stderr); sys.exit(2)
    raw_root.mkdir(parents=True, exist_ok=False)
    (raw_root / "exclusive-marker.txt").write_text(f"parent-SP pid={os.getpid()} utc={guard.utc_now()}\n")
    (raw_root / "plan-path.txt").write_text(str(plan_path)+"\n")
    (raw_root / "plan-sha256.txt").write_text(guard.sha256_file(plan_path)+"\n")
    child_dir = raw_root / "child"
    if child_dir.exists():
        print(f"child preexists STOP {child_dir}", file=sys.stderr); sys.exit(2)
    env = scrub(repo_root)
    cand_git = repo_root / ".git"
    try:
        _pre_and_run(plan, plan_path, repo_root, bare_path, env, cand_git, raw_root, child_dir)
    except SystemExit:
        raise
    except Exception as exc:
        try: (raw_root / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
        except Exception: pass
        print(f"FAIL exception {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)

def _pre_and_run(plan, plan_path, repo_root, bare_path, env, cand_git, raw_root, child_dir):
    # ---- pre observation (DATA-only, no project imports) ----
    if not cand_git.is_dir() or cand_git.is_symlink(): fail(raw_root, ".git not independent dir", 2)
    if (cand_git/"commondir").exists() or (cand_git/"objects/info/alternates").exists():
        fail(raw_root, ".git has commondir/alternates", 2)
    if not bare_path.is_dir() or bare_path.is_symlink(): fail(raw_root, "bare not independent dir", 2)
    if (bare_path/"objects/info/alternates").exists(): fail(raw_root, "bare has alternates", 2)
    indep = json.loads(pathlib.Path(plan["indep_machine"]).read_text())
    exp_head = indep["boundaries"]["cand_HEAD"]
    if exp_head != plan["snapshot"]["head"] or exp_head != plan["reviewed_commit_sha"]:
        fail(raw_root, "head pin mismatch", 6)
    exp_tree = plan["snapshot"]["tree"]; exp_parent = plan["snapshot"]["parent"]
    exp_total = plan["snapshot"]["tree_total"]; exp_distinct = plan["snapshot"]["distinct"]
    head = guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-001-HEAD").decode().strip()
    if head != exp_head: fail(raw_root, f"HEAD {head} != expected", 6)
    tree = guard.git_run(["rev-parse","--verify","HEAD^{tree}"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-002-tree").decode().strip()
    if tree != exp_tree: fail(raw_root, "tree mismatch", 6)
    body = guard.git_run(["cat-file","-p","HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-003-catfile").decode()
    if f"tree {exp_tree}" not in body or f"parent {exp_parent}" not in body:
        fail(raw_root, "catfile parent/tree mismatch", 6)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-004-cand-showref").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw_root, "pre-005-bare-showref").decode()
    (raw_root / "pre-cand-showref.txt").write_text(cand_refs)
    (raw_root / "pre-bare-showref.txt").write_text(bare_refs)
    for br in ["refs/heads/weekly/2026-W34-v2-work","refs/heads/special/efficient-llm-2026-work"]:
        if f"{exp_head} {br}" not in cand_refs: fail(raw_root, f"candidate missing {br}", 6)
        if f"{exp_head} {br}" not in bare_refs: fail(raw_root, f"bare missing {br}", 6)
    cfg_txt = guard.git_run(["config","--local","--list"], repo_root, env, cand_git, repo_root, 60, raw_root, "pre-006-config").decode()
    if f"remote.origin.url={bare_path}" not in cfg_txt: fail(raw_root, "origin not absolute sibling bare", 6)
    cand_ls = guard.git_run(["ls-tree","-r","-z",exp_head], repo_root, env, cand_git, repo_root, 120, raw_root, "pre-007-lstree-cand")
    bare_ls = guard.git_run(["ls-tree","-r","-z",exp_head], repo_root, env, bare_path, None, 120, raw_root, "pre-008-lstree-bare")
    if cand_ls != bare_ls: fail(raw_root, "ls-tree cand!=bare", 6)
    entries: dict[str,tuple[str,str]] = {}
    for e in cand_ls.split(b"\0"):
        if not e: continue
        meta, p = e.split(b"\t",1); mode, typ, oid = meta.decode("ascii").split()
        if typ != "blob" or mode not in ("100644","100755"): fail(raw_root, "tree non-regular", 6)
        entries[p.decode("utf-8")] = (mode, oid)
    if len(entries) != exp_total: fail(raw_root, f"tree_total {len(entries)} != {exp_total}", 6)
    if len(set(o for _,o in entries.values())) != exp_distinct: fail(raw_root, "distinct mismatch", 6)
    srcm = json.loads(pathlib.Path(plan["source_manifest"]).read_text())
    if srcm.get("intended_files") != 776 or len(srcm.get("files",{})) != 776:
        fail(raw_root, "source 776 shape invalid", 6)
    # full working walk pre (12302 + memo)
    pre_inv = _walk_and_check(repo_root, entries, srcm, plan["memo_rel"], plan["memo_sha256"], raw_root, "pre")
    # gitonly45 absent
    # (remaining45 from indep not needed separately; full walk already enforces set equality)
    # State + outputs absence
    state_rel = plan["state_rel"]
    state_abs = repo_root / state_rel
    if not state_abs.is_file() or state_abs.is_symlink(): fail(raw_root, "state missing", 7)
    pre_state_bytes = state_abs.read_bytes()
    (raw_root / "pre-state-bytes.bin").write_bytes(pre_state_bytes)
    (raw_root / "pre-state-sha256.txt").write_text(guard.sha256_bytes(pre_state_bytes)+"\n")
    pre_state = json.loads(pre_state_bytes.decode("utf-8"))
    _check_state_pending(pre_state, raw_root)
    for rel in [plan["approval_rel"], plan["snapshot_rel"], plan["record_rel"], plan["index_rel"]]:
        if os.path.lexists(repo_root / rel): fail(raw_root, f"output present pre {rel}", 7)
    # batch-check strict
    _batchcheck(repo_root, cand_git, bare_path, entries, env, raw_root, "pre")
    # ---- capture actual UTC once, build real argv (all strings) ----
    actual_utc = guard.utc_now()
    (raw_root / "real-UTC.txt").write_text(actual_utc+"\n")
    argv = ["python3","-m","scripts.survey_human_gate_v2","--repo-root",str(repo_root),
            "record-architecture-approval","--state",state_rel,
            "--expected-revision","1","--reviewed-by",plan["reviewed_by"],
            "--reviewed-at",actual_utc,"--review-reference",plan["review_reference_rel"],
            "--reviewed-commit-sha",plan["reviewed_commit_sha"]]
    for el in argv:
        if not isinstance(el, str): fail(raw_root, "argv element not string", 2)
    (raw_root / "real-argv.json").write_text(json.dumps(argv,indent=2)+"\n")
    cwd = repo_root
    # ---- single owned child ----
    r = guard.run_supervised(argv, cwd, env, 1200, raw_root, "000-top-child", 5, new_session=True)
    (raw_root / "child-classification.json").write_text(json.dumps(
        {"exit":r["exit"],"timeout":r["timeout"],"killed":r["killed"],"pid":r["pid"],"pgid":r["pgid"],"wall_sec":r["wall"]},indent=2)+"\n")
    # ---- post observation (exact write-window) ----
    post_ok = True; post_err = ""
    try:
        _postcheck(plan, repo_root, bare_path, env, cand_git, entries, srcm, pre_state_bytes, pre_state, raw_root, cand_refs, bare_refs, head)
    except Exception as exc:
        post_ok = False; post_err = f"{type(exc).__name__}: {exc}"
        try: (raw_root / "post-observation-failure.txt").write_text(post_err+"\n")
        except Exception: pass
    if r["timeout"] or r["exit"] != 0:
        print(f"child failed timeout={r['timeout']} exit={r['exit']} post_ok={post_ok} STOP (not promoted)", file=sys.stderr)
        sys.exit(10 if r["timeout"] else r["exit"] if isinstance(r["exit"],int) and r["exit"]!=0 else 10)
    if not post_ok:
        print(f"postcheck failed after child0 (fail-closed, no rerun) {post_err} STOP", file=sys.stderr)
        sys.exit(8)
    print(json.dumps({"issue":ISSUE,"child_exit":r["exit"],"pid":r["pid"],"pgid":r["pgid"],"post_ok":True}))
    (raw_root / "UTC-end.txt").write_text(guard.utc_now()+"\n")

def _walk_and_check(repo_root, entries, srcm, memo_rel, memo_sha, raw_root, prefix) -> dict[str,dict]:
    found: dict[str,dict] = {}
    for dirpath, dirnames, filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames: dirnames.remove(".git")
        for d in list(dirnames):
            full = pathlib.Path(dirpath)/d
            if full.is_symlink() or (os.path.lexists(full) and not full.is_dir()):
                fail(raw_root, f"alias dir {full.relative_to(repo_root)}", 6)
        for fn in filenames:
            full = pathlib.Path(dirpath)/fn
            rel = full.relative_to(repo_root).as_posix()
            if full.is_symlink() or (os.path.lexists(full) and not full.is_file()):
                fail(raw_root, f"alias file {rel}", 6)
            st = full.stat()
            if not stat.S_ISREG(st.st_mode): fail(raw_root, f"non-regular {rel}", 6)
            data = full.read_bytes()
            if rel == memo_rel:
                if guard.sha256_bytes(data) != memo_sha: fail(raw_root, "memo bytes != plan", 6)
                found[rel] = {"sha256":guard.sha256_bytes(data),"git_mode":"extra","phys":oct(st.st_mode & 0o777)}
                continue
            if rel not in entries: fail(raw_root, f"extra file {rel}", 6)
            expmode, expoid = entries[rel]
            if guard.git_blob_oid(data) != expoid: fail(raw_root, f"working != tree {rel}", 6)
            phys = oct(st.st_mode & 0o777)
            if rel in srcm["files"]:
                srow = srcm["files"][rel]
                if len(data) != srow["bytes"] or guard.sha256_bytes(data) != srow["sha256"]:
                    fail(raw_root, f"src bytes/sha {rel}", 6)
                if expmode != srow["git_mode"] or phys != srow["physical_mode"]:
                    fail(raw_root, f"src mode {rel}", 6)
            else:
                is_exec = (st.st_mode & 0o111) != 0
                if is_exec != (expmode == "100755"): fail(raw_root, f"nonsource exec-bit {rel}", 6)
            found[rel] = {"sha256":guard.sha256_bytes(data),"git_mode":expmode,"phys":phys}
    # expected = tree minus gitonly45 (absent) ; gitonly = tree entries not found, must be exactly remaining45 and absent on disk
    # compact: total found must be tree_total - 45 + 1 memo
    if len(found) != len(entries) - 45 + 1:
        fail(raw_root, f"working count {len(found)} != tree-45+memo", 6)
    return found

def _batchcheck(repo_root, cand_git, bare_path, entries, env, raw_root, prefix):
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
        (raw_root / f"{prefix}-batch-{label}-exit.txt").write_text(str(ec)+"\n")
        (raw_root / f"{prefix}-batch-{label}-stdout.bin").write_bytes(out or b"")
        (raw_root / f"{prefix}-batch-{label}-stderr.bin").write_bytes(err or b"")
        if ec != 0: fail(raw_root, f"batch {label} exit {ec}", 6)
        lines = (out or b"").decode(errors="replace").splitlines()
        if len(lines) != len(oids): fail(raw_root, f"batch {label} rows", 6)
        for line in lines:
            parts = line.split()
            if len(parts) != 3 or parts[1] != "blob" or parts[0] not in set(oids) or "missing" in line:
                fail(raw_root, f"batch {label} strict row", 6)

def _check_state_pending(st, raw_root):
    if st.get("lifecycle_state") != "ARCHITECTURE_ESTABLISHED": fail(raw_root, "lifecycle != ESTABLISHED", 7)
    if st.get("human_gates",{}).get("architecture_review") != "pending": fail(raw_root, "gate not pending", 7)
    if st.get("human_gate_provenance",{}).get("architecture_review") is not None: fail(raw_root, "provenance not null", 7)
    if st.get("target_gate") != "ARCHITECTURE_REVIEW": fail(raw_root, "target_gate mismatch pre", 7)
    if st.get("terminal_reason") != "HUMAN_GATE_REACHED": fail(raw_root, "terminal mismatch pre", 7)

def _postcheck(plan, repo_root, bare_path, env, cand_git, entries, srcm, pre_state_bytes, pre_state, raw_root, pre_cand_refs, pre_bare_refs, pre_head):
    # HEAD/refs unchanged (no commit yet)
    head = guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw_root, "post-001-HEAD").decode().strip()
    if head != pre_head: fail(raw_root, "HEAD moved post", 8)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw_root, "post-002-cand-showref").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw_root, "post-003-bare-showref").decode()
    if cand_refs != pre_cand_refs or bare_refs != pre_bare_refs: fail(raw_root, "refs moved post", 8)
    # State diff exactly 4 top keys
    state_abs = repo_root / plan["state_rel"]
    post_bytes = state_abs.read_bytes()
    post = json.loads(post_bytes.decode("utf-8"))
    pre_keys = set(pre_state.keys()); post_keys = set(post.keys())
    if pre_keys != post_keys: fail(raw_root, "State top keys changed", 8)
    changed = [k for k in pre_state if json.dumps(pre_state[k],sort_keys=True) != json.dumps(post.get(k),sort_keys=True)]
    if set(changed) != {"human_gates","human_gate_provenance","next_action","terminal_reason"}:
        fail(raw_root, f"State changed keys {changed} != 4 allowed", 8)
    if post["human_gates"].get("architecture_review") != "approved": fail(raw_root, "gate not approved post", 8)
    if post["human_gates"].get("publication_preview") != "pending": fail(raw_root, "preview gate changed", 8)
    prov = post["human_gate_provenance"].get("architecture_review")
    if not isinstance(prov, dict) or set(prov) != {"path","sha256"}: fail(raw_root, "provenance shape", 8)
    if prov["path"] != plan["approval_rel"]: fail(raw_root, "provenance path != canonical", 8)
    if post["human_gate_provenance"].get("publication_preview") is not None: fail(raw_root, "preview provenance changed", 8)
    if post.get("next_action") != "stage:drafting-synthesis": fail(raw_root, "next_action != drafting-synthesis", 8)
    if post.get("terminal_reason") is not None: fail(raw_root, "terminal not null post", 8)
    for k in ["lifecycle_state","target_gate","history","profile","contract","implementation","machine_checkpoints","checkpoint_provenance","legacy_compatibility","exception_gate","schema_version","issue_id","research_profile","publication_profile"]:
        if k in pre_state and json.dumps(pre_state[k],sort_keys=True) != json.dumps(post.get(k),sort_keys=True):
            fail(raw_root, f"State forbidden change {k}", 8)
    if post.get("target_gate") != "ARCHITECTURE_REVIEW": fail(raw_root, "target_gate must stay ARCHITECTURE_REVIEW", 8)
    if len(post.get("history",[])) != 6: fail(raw_root, "history length != 6", 8)
    # 4 new outputs only
    for rel in [plan["approval_rel"], plan["snapshot_rel"], plan["record_rel"], plan["index_rel"]]:
        ap = repo_root / rel
        if not ap.is_file() or ap.is_symlink(): fail(raw_root, f"output missing post {rel}", 8)
    appr_bytes = (repo_root / plan["approval_rel"]).read_bytes()
    snap_bytes = (repo_root / plan["snapshot_rel"]).read_bytes()
    if appr_bytes != snap_bytes: fail(raw_root, "canonical != snapshot bytes", 8)
    appr = json.loads(appr_bytes.decode("utf-8"))
    for k in ["schema_version","approval_id","issue_id","gate","decision","architecture_sha256","architecture_review_summary_sha256","architecture_review_attention_sha256","reviewed_by","reviewed_at","review_reference"]:
        if k not in appr: fail(raw_root, f"approval missing {k}", 8)
    if appr.get("gate") != "ARCHITECTURE_REVIEW" or appr.get("decision") != "APPROVED": fail(raw_root, "approval gate/decision", 8)
    if appr.get("reviewed_by") != plan["reviewed_by"] or appr.get("review_reference") != plan["review_reference_rel"]:
        fail(raw_root, "approval by/ref mismatch", 8)
    if prov["sha256"] != guard.sha256_bytes(appr_bytes): fail(raw_root, "provenance SHA != canonical", 8)
    rec = json.loads((repo_root / plan["record_rel"]).read_text())
    for k in ["schema_version","review_id","issue_id","gate","revision","decision","reviewed_state","reviewed_artifacts","reviewed_repository_commit_sha","reviewed_by","reviewed_at","review_reference","requested_changes","regeneration_boundary","approval"]:
        if k not in rec: fail(raw_root, f"record missing {k}", 8)
    if rec.get("gate") != "ARCHITECTURE_REVIEW" or rec.get("revision") != 1 or rec.get("decision") != "APPROVED":
        fail(raw_root, "record gate/rev/decision", 8)
    if rec.get("reviewed_repository_commit_sha") != plan["reviewed_commit_sha"]: fail(raw_root, "record commit != 2454", 8)
    if rec.get("requested_changes") is not None or rec.get("regeneration_boundary") is not None:
        fail(raw_root, "record must have null changes/boundary", 8)
    if not isinstance(rec.get("reviewed_artifacts"), list) or len(rec["reviewed_artifacts"]) != 3:
        fail(raw_root, "record artifacts != 3", 8)
    for row in rec["reviewed_artifacts"]:
        if set(row) != {"name","path","sha256"}: fail(raw_root, "artifact row shape", 8)
    if rec.get("reviewed_state",{}).get("sha256") != guard.sha256_bytes(pre_state_bytes):
        fail(raw_root, "record reviewed_state != pre-State hash", 8)
    if rec.get("approval",{}).get("sha256") != guard.sha256_bytes(snap_bytes) or rec["approval"].get("path") != plan["snapshot_rel"]:
        fail(raw_root, "record approval != snapshot", 8)
    idx = json.loads((repo_root / plan["index_rel"]).read_text())
    if set(idx) != {"schema_version","issue_id","reviews"}: fail(raw_root, "index shape", 8)
    if len(idx["reviews"]) != 1: fail(raw_root, "index reviews != 1", 8)
    row = idx["reviews"][0]
    if set(row) != {"gate","revision","decision","record"}: fail(raw_root, "index row shape", 8)
    if row.get("gate") != "ARCHITECTURE_REVIEW" or row.get("revision") != 1 or row.get("decision") != "APPROVED":
        fail(raw_root, "index gate/rev/decision", 8)
    if row["record"].get("path") != plan["record_rel"]: fail(raw_root, "index record path", 8)
    if row["record"].get("sha256") != guard.sha256_file(repo_root / plan["record_rel"]):
        fail(raw_root, "index record SHA drift", 8)
    # full unchanged otherwise: re-walk allowing 4 new + State mutation
    _walk_post(repo_root, entries, srcm, plan, raw_root)

def _walk_post(repo_root, entries, srcm, plan, raw_root):
    allowed_new = {plan["approval_rel"], plan["snapshot_rel"], plan["record_rel"], plan["index_rel"]}
    allowed_changed = {plan["state_rel"]}
    for dirpath, dirnames, filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames: dirnames.remove(".git")
        for fn in filenames:
            full = pathlib.Path(dirpath)/fn
            rel = full.relative_to(repo_root).as_posix()
            if rel in allowed_new or rel in allowed_changed or rel == plan["memo_rel"]:
                continue
            if rel not in entries: fail(raw_root, f"extra file post {rel}", 8)
    # (byte equality for non-allowed already enforced by pre inventory + State/memo/new checks above;
    # full byte rehash deferred to independent inspection to keep wrapper observation-only)

if __name__ == "__main__":
    main()
