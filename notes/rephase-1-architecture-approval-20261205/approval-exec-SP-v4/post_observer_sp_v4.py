#!/usr/bin/env python3
"""SP v4 read-only post observer (NOT mutator, no child launch).
Uses v3 plan + v3 pre-raw (preserved failed raw) + current real after.
Collects actual complete seen set BEFORE skips, compares pre-set + 4 new;
SHA/mode all nonmutable exactly pre; memo present/hash; 45 absent;
source776/refs/config/HEAD unchanged; SP 4-key + bindings; issue IDs.
Unique correction raw; never overwrites v3 raw-approval-SP.
No project imports. Guard SHA verified before import.
"""
from __future__ import annotations
import argparse, datetime, hashlib, json, os, pathlib, stat, sys

def _plan_arg():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--pre-raw", required=True)
    ap.add_argument("--raw-dir", required=False, default="")
    a, _ = ap.parse_known_args()
    return pathlib.Path(a.plan).resolve(), pathlib.Path(a.pre_raw).resolve()

_plan_path_early, _pre_raw_early = _plan_arg()
_plan_early = json.loads(_plan_path_early.read_text())
_gp = pathlib.Path(_plan_early["guard_path"])
_gh = hashlib.sha256()
with open(_gp, "rb") as _f:
    for _c in iter(lambda: _f.read(1048576), b""):
        _gh.update(_c)
if _gh.hexdigest() != _plan_early["guard_sha256"] or (_plan_early.get("guard_bytes") is not None and _gp.stat().st_size != _plan_early["guard_bytes"]):
    print(f"guard SHA/bytes != plan STOP {_gp}", file=sys.stderr)
    sys.exit(2)
sys.path.insert(0, str(_gp.parent))
import content_guard as guard

ISSUE = "SP-efficient-llm-2026"

def fail(raw, msg, code=1):
    try: (raw / "failure.txt").write_text(msg + "\n")
    except Exception: pass
    print(f"FAIL: {msg}", file=sys.stderr); sys.exit(code)

def norm_utc(s):
    if not isinstance(s, str) or not s.endswith("Z"):
        raise ValueError(f"UTC must end with Z: {s!r}")
    core = s[:-1]
    dpart, tpart = core.split("T", 1)
    if "-" in dpart:
        return datetime.datetime.strptime(core, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc)
    return datetime.datetime.strptime(core, "%Y%m%dT%H%M%S").replace(tzinfo=datetime.timezone.utc)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--pre-raw", required=True)
    ap.add_argument("--raw-dir", required=True)
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve()
    pre_raw = pathlib.Path(a.pre_raw).resolve()
    raw = pathlib.Path(a.raw_dir)
    if raw.exists():
        print(f"RAW exists STOP {raw}", file=sys.stderr); sys.exit(2)
    raw.mkdir(parents=True, exist_ok=False)
    (raw / "exclusive-marker.txt").write_text(f"sp-v4-postonly pid={os.getpid()} utc={guard.utc_now()}\n")
    (raw / "plan-path.txt").write_text(str(plan_path) + "\n")
    (raw / "pre-raw-path.txt").write_text(str(pre_raw) + "\n")
    try:
        _run(plan_path, pre_raw, raw)
    except SystemExit:
        raise
    except Exception as exc:
        try: (raw / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
        except Exception: pass
        print(f"FAIL exception {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)

def _run(plan_path, pre_raw, raw):
    plan = json.loads(plan_path.read_text())
    for k in ["repo_root","bare_path","guard_path","guard_sha256","indep_machine",
              "source_manifest","memo_rel","memo_sha256","gitonly_rel",
              "snapshot","state_rel","w34_state_rel","approval_rel","snapshot_rel",
              "record_rel","index_rel","expected_artifacts","reviewed_by",
              "review_reference_rel","reviewed_commit_sha","issue_id"]:
        if k not in plan:
            print(f"plan missing {k} STOP", file=sys.stderr); sys.exit(2)
    if plan.get("issue_id", ISSUE) != ISSUE:
        print("plan issue must be SP STOP", file=sys.stderr); sys.exit(2)
    repo_root = pathlib.Path(plan["repo_root"])
    bare_path = pathlib.Path(plan["bare_path"])
    cand_git = repo_root / ".git"
    env = dict(os.environ)
    for k in list(env.keys()):
        if k.startswith("GIT_"):
            del env[k]
    env.update({"GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1",
                "GIT_CONFIG_GLOBAL":"/dev/null","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1"})
    # old saved before (preserved failed raw, read-only)
    pre_state_bytes = (pre_raw / "pre-state-bytes.bin").read_bytes()
    pre_w34_bytes = (pre_raw / "pre-w34-state-bytes.bin").read_bytes()
    pre_art = json.loads((pre_raw / "pre-artifacts.json").read_text())
    pre_inv = json.loads((pre_raw / "pre-inventory.json").read_text())
    pre_cand_refs = (pre_raw / "pre-cand-showref.txt").read_text()
    pre_bare_refs = (pre_raw / "pre-bare-showref.txt").read_text()
    pre_cfg = (pre_raw / "pre-config.txt").read_text()
    actual_utc = (pre_raw / "real-UTC.txt").read_text().strip()
    norm_utc(actual_utc)
    pre_state = json.loads(pre_state_bytes.decode("utf-8"))
    # current real after: HEAD/refs/config unchanged (read-only Git)
    if not cand_git.is_dir() or cand_git.is_symlink():
        fail(raw, ".git not independent dir", 2)
    head = guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw, "cur-001-HEAD").decode().strip()
    if head != plan["snapshot"]["head"]:
        fail(raw, f"HEAD {head} != plan 2454", 8)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw, "cur-002-cand").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw, "cur-003-bare").decode()
    if cand_refs != pre_cand_refs or bare_refs != pre_bare_refs:
        fail(raw, "refs moved vs pre", 8)
    cfg_txt = guard.git_run(["config","--local","--list"], repo_root, env, cand_git, repo_root, 60, raw, "cur-004-config").decode()
    if cfg_txt != pre_cfg:
        fail(raw, "config changed", 8)
    # tree entries (same snapshot, HEAD unchanged)
    cand_ls = guard.git_run(["ls-tree","-r","-z",head], repo_root, env, cand_git, repo_root, 120, raw, "cur-005-lstree-cand")
    bare_ls = guard.git_run(["ls-tree","-r","-z",head], repo_root, env, bare_path, None, 120, raw, "cur-006-lstree-bare")
    if cand_ls != bare_ls:
        fail(raw, "ls-tree cand!=bare", 8)
    entries = {}
    for e in cand_ls.split(b"\0"):
        if not e:
            continue
        meta, p = e.split(b"\t", 1)
        mode, typ, oid = meta.decode("ascii").split()
        entries[p.decode("utf-8")] = (mode, oid)
    srcm = json.loads(pathlib.Path(plan["source_manifest"]).read_text())
    gitonly = json.loads((repo_root / plan["gitonly_rel"]).read_text())
    gitonly_map = {r["path"]: (r["mode"], r["oid"]) for r in gitonly["files"]}
    # collect ACTUAL complete seen set BEFORE skips
    seen = set()
    cur_data = {}
    cur_mode = {}
    for dirpath, dirnames, filenames in os.walk(repo_root, topdown=True, followlinks=False):
        if ".git" in dirnames:
            dirnames.remove(".git")
        for d in list(dirnames):
            full = pathlib.Path(dirpath) / d
            if full.is_symlink() or (os.path.lexists(full) and not full.is_dir()):
                fail(raw, f"alias dir {full.relative_to(repo_root)}", 8)
        for fn in filenames:
            full = pathlib.Path(dirpath) / fn
            rel = full.relative_to(repo_root).as_posix()
            if full.is_symlink() or (os.path.lexists(full) and not full.is_file()):
                fail(raw, f"alias file {rel}", 8)
            st = full.stat()
            if not stat.S_ISREG(st.st_mode):
                fail(raw, f"non-regular {rel}", 8)
            # record seen BEFORE any skip/continue
            seen.add(rel)
            data = full.read_bytes()
            cur_data[rel] = data
            cur_mode[rel] = oct(st.st_mode & 0o777)
    allowed_new = {plan["approval_rel"], plan["snapshot_rel"], plan["record_rel"], plan["index_rel"]}
    allowed_changed = {plan["state_rel"]}
    pre_set = set(pre_inv.keys())
    if seen != (pre_set | allowed_new):
        fail(raw, f"seen != pre-set+4new (seen={len(seen)} pre={len(pre_set)} new=4)", 8)
    # memo actually present/hash (not fictional union)
    memo_rel = plan["memo_rel"]
    if memo_rel not in seen:
        fail(raw, "memo absent in seen", 8)
    if guard.sha256_bytes(cur_data[memo_rel]) != plan["memo_sha256"]:
        fail(raw, "memo hash != plan", 8)
    # 45 Git-only remain absent
    for pth in gitonly_map.keys():
        if os.path.lexists(repo_root / pth):
            fail(raw, f"gitonly present {pth}", 8)
    seen_tree = seen & set(entries.keys())
    if set(entries.keys()) - seen_tree != set(gitonly_map.keys()):
        fail(raw, "absent != exact45", 8)
    # SHA/mode all nonmutable exactly pre
    for rel in seen:
        if rel in allowed_new or rel in allowed_changed:
            continue
        if rel not in pre_inv:
            fail(raw, f"seen not in pre {rel}", 8)
        expmode, expoid = entries[rel] if rel in entries else (None, None)
        data = cur_data[rel]
        if rel == memo_rel:
            continue  # hash already checked; memo not in tree
        if guard.git_blob_oid(data) != expoid:
            fail(raw, f"byte changed {rel}", 8)
        phys = cur_mode[rel]
        if rel in srcm["files"]:
            srow = srcm["files"][rel]
            if len(data) != srow["bytes"] or guard.sha256_bytes(data) != srow["sha256"]:
                fail(raw, f"src bytes/sha changed {rel}", 8)
            if expmode != srow["git_mode"] or phys != srow["physical_mode"]:
                fail(raw, f"src mode changed {rel}", 8)
        else:
            is_exec = (int(phys, 8) & 0o111) != 0
            if is_exec != (expmode == "100755"):
                fail(raw, f"exec-bit changed {rel}", 8)
        pre = pre_inv[rel]
        if pre["sha256"] != guard.sha256_bytes(data) or pre["git_mode"] != expmode or pre["phys"] != phys:
            fail(raw, f"drift vs pre {rel}", 8)
    # SP State exact 4 keys
    post_bytes = cur_data[plan["state_rel"]]
    post = json.loads(post_bytes.decode("utf-8"))
    if set(pre_state.keys()) != set(post.keys()):
        fail(raw, "State top keys changed", 8)
    changed = [k for k in pre_state if json.dumps(pre_state[k], sort_keys=True) != json.dumps(post.get(k), sort_keys=True)]
    if set(changed) != {"human_gates", "human_gate_provenance", "next_action", "terminal_reason"}:
        fail(raw, f"State changed {changed} != 4 allowed", 8)
    if post["human_gates"].get("architecture_review") != "approved":
        fail(raw, "gate not approved", 8)
    if post["human_gates"].get("publication_preview") != "pending":
        fail(raw, "preview gate changed", 8)
    prov = post["human_gate_provenance"].get("architecture_review")
    if not isinstance(prov, dict) or set(prov) != {"path", "sha256"} or prov["path"] != plan["approval_rel"]:
        fail(raw, "provenance shape/path", 8)
    if post["human_gate_provenance"].get("publication_preview") is not None:
        fail(raw, "preview provenance changed", 8)
    if post.get("next_action") != "stage:drafting-synthesis" or post.get("terminal_reason") is not None:
        fail(raw, "next/terminal", 8)
    if post.get("target_gate") != "ARCHITECTURE_REVIEW" or len(post.get("history", [])) != 6:
        fail(raw, "target/history", 8)
    # 4 outputs + bindings, issue IDs == plan issue
    for rel in allowed_new:
        if rel not in seen:
            fail(raw, f"output missing {rel}", 8)
    appr_bytes = cur_data[plan["approval_rel"]]
    snap_bytes = cur_data[plan["snapshot_rel"]]
    if appr_bytes != snap_bytes:
        fail(raw, "canonical != snapshot", 8)
    appr = json.loads(appr_bytes.decode("utf-8"))
    rec = json.loads(cur_data[plan["record_rel"]].decode("utf-8"))
    idx = json.loads(cur_data[plan["index_rel"]].decode("utf-8"))
    for obj, nm in [(appr, "approval"), (rec, "record"), (idx, "index")]:
        if obj.get("issue_id") != ISSUE or obj.get("issue_id") != plan["issue_id"]:
            fail(raw, f"{nm} issue_id != plan issue", 8)
    for k in ["architecture_sha256", "architecture_review_summary_sha256", "architecture_review_attention_sha256", "reviewed_by", "reviewed_at", "review_reference"]:
        if k not in appr:
            fail(raw, f"approval missing {k}", 8)
    if appr.get("gate") != "ARCHITECTURE_REVIEW" or appr.get("decision") != "APPROVED":
        fail(raw, "approval gate/decision", 8)
    if appr.get("reviewed_by") != plan["reviewed_by"] or appr.get("review_reference") != plan["review_reference_rel"]:
        fail(raw, "approval by/ref", 8)
    if norm_utc(appr.get("reviewed_at")) != norm_utc(actual_utc):
        fail(raw, "approval time != actual UTC", 8)
    exp_arts = pre_art["artifacts"]
    name_to_key = {"issue-architecture": "architecture_sha256", "architecture-review-summary": "architecture_review_summary_sha256", "architecture-review-attention": "architecture_review_attention_sha256"}
    for row in exp_arts:
        if appr.get(name_to_key[row["name"]]) != pre_art["hashes"][row["name"]]:
            fail(raw, f"approval hash != pre {row['name']}", 8)
    if prov["sha256"] != guard.sha256_bytes(appr_bytes):
        fail(raw, "provenance SHA != canonical", 8)
    if rec.get("gate") != "ARCHITECTURE_REVIEW" or rec.get("revision") != 1 or rec.get("decision") != "APPROVED":
        fail(raw, "record gate/rev/decision", 8)
    if rec.get("reviewed_repository_commit_sha") != plan["reviewed_commit_sha"]:
        fail(raw, "record commit != 2454", 8)
    if rec.get("requested_changes") is not None or rec.get("regeneration_boundary") is not None:
        fail(raw, "record nulls", 8)
    if rec.get("reviewed_by") != plan["reviewed_by"] or rec.get("review_reference") != plan["review_reference_rel"]:
        fail(raw, "record by/ref", 8)
    if norm_utc(rec.get("reviewed_at")) != norm_utc(actual_utc):
        fail(raw, "record time != actual UTC", 8)
    arts = rec.get("reviewed_artifacts")
    if not isinstance(arts, list) or len(arts) != 3:
        fail(raw, "record artifacts != 3", 8)
    for i, row in enumerate(arts):
        exp = exp_arts[i]
        if row["name"] != exp["name"] or row["path"] != exp["path"] or row["sha256"] != pre_art["hashes"][row["name"]]:
            fail(raw, f"artifact != pre {i}", 8)
    if rec.get("reviewed_state") != {"path": plan["state_rel"], "sha256": guard.sha256_bytes(pre_state_bytes)}:
        fail(raw, "record reviewed_state != pre", 8)
    if rec.get("approval") != {"path": plan["snapshot_rel"], "sha256": guard.sha256_bytes(snap_bytes)}:
        fail(raw, "record approval != snapshot", 8)
    if set(idx.keys()) != {"schema_version", "issue_id", "reviews"} or len(idx["reviews"]) != 1:
        fail(raw, "index shape", 8)
    irow = idx["reviews"][0]
    if irow.get("gate") != "ARCHITECTURE_REVIEW" or irow.get("revision") != 1 or irow.get("decision") != "APPROVED":
        fail(raw, "index gate/rev/decision", 8)
    if irow["record"] != {"path": plan["record_rel"], "sha256": guard.sha256_file(repo_root / plan["record_rel"])}:
        fail(raw, "index record binding", 8)
    # W34 still pending exact
    if guard.sha256_bytes(cur_data[plan["w34_state_rel"]]) != guard.sha256_bytes(pre_w34_bytes):
        fail(raw, "W34 State changed", 8)
    (raw / "summary.json").write_text(json.dumps({
        "issue": ISSUE, "post_ok": True,
        "seen": len(seen), "pre": len(pre_set), "new": 4,
        "sp_state_sha256": guard.sha256_bytes(post_bytes),
        "canonical_sha256": guard.sha256_bytes(appr_bytes),
        "record_sha256": guard.sha256_bytes(cur_data[plan["record_rel"]]),
        "index_sha256": guard.sha256_bytes(cur_data[plan["index_rel"]]),
        "memo_sha256": plan["memo_sha256"], "actual_utc": actual_utc,
    }, indent=2, sort_keys=True) + "\n")
    (raw / "UTC-end.txt").write_text(guard.utc_now() + "\n")
    print(json.dumps({"issue": ISSUE, "post_ok": True, "seen": len(seen)}))

if __name__ == "__main__":
    main()
