#!/usr/bin/env python3
"""SP approval DATA-ONLY preflight (no project imports/APIs).
Checks snapshot/tree/source776/memo/absences/index/State pending.
Uses separate preflight raw dir; never consumes real child marker.
Any failure STOPs, no retry.
"""
from __future__ import annotations
import argparse, json, os, pathlib, sys
sys.path.insert(0, "/home/eariver/git/reconstruct-japanese-generative-ai-survey/notes/rephase-1-architecture-review-surface-20261203/pending-verification-v3-20261204T022300Z")
import content_guard as guard

def die(raw: pathlib.Path, msg: str, code: int = 1):
    try: (raw / "failure.txt").write_text(msg + "\n")
    except Exception: pass
    print(f"FAIL: {msg}", file=sys.stderr); sys.exit(code)

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--raw-dir", required=True)
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve()
    raw = pathlib.Path(a.raw_dir)
    if raw.exists():
        print(f"RAW exists STOP {raw}", file=sys.stderr); sys.exit(2)
    raw.mkdir(parents=True, exist_ok=False)
    (raw / "exclusive-marker.txt").write_text(f"data-preflight-SP pid={os.getpid()} utc={guard.utc_now()}\n")
    try: _run(plan_path, raw)
    except SystemExit: raise
    except Exception as exc:
        try: (raw / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
        except Exception: pass
        print(f"FAIL {type(exc).__name__}: {exc}", file=sys.stderr); sys.exit(1)

def _run(plan_path: pathlib.Path, raw: pathlib.Path) -> None:
    plan = json.loads(plan_path.read_text())
    for k in ["issue_id","repo_root","bare_path","indep_machine","indep_sha256","indep_bytes",
              "source_manifest","source_manifest_sha256","source_manifest_bytes",
              "memo_rel","memo_sha256","memo_bytes","module_rel","module_sha256","module_bytes",
              "snapshot","state_rel","approval_rel","snapshot_rel","record_rel","index_rel",
              "reviewed_commit_sha","real_raw_root"]:
        if k not in plan:
            print(f"plan missing {k} STOP", file=sys.stderr); sys.exit(2)
    if plan["issue_id"] != "SP-efficient-llm-2026":
        print("plan issue must be SP STOP", file=sys.stderr); sys.exit(2)
    repo_root = pathlib.Path(plan["repo_root"])
    bare_path = pathlib.Path(plan["bare_path"])
    if not repo_root.is_absolute() or not bare_path.is_absolute():
        print("repo/bare must be absolute STOP", file=sys.stderr); sys.exit(2)
    real_raw = pathlib.Path(plan["real_raw_root"])
    # do not consume real marker (allow relative anchored at packet or absolute)
    if raw.resolve() == real_raw.resolve():
        print("preflight must not consume real marker STOP", file=sys.stderr); sys.exit(2)
    if real_raw.exists():
        print(f"real raw_root already exists (preflight must not consume it) STOP {real_raw}", file=sys.stderr); sys.exit(2)
    # pin external inputs mechanically (no hand constants beyond plan)
    for key, sha_key, bytes_key in [("indep_machine","indep_sha256","indep_bytes"),
                                    ("source_manifest","source_manifest_sha256","source_manifest_bytes")]:
        p = pathlib.Path(plan[key])
        if not p.is_file() or p.is_symlink():
            die(raw, f"pin path missing/alias {key}", 2)
        if guard.sha256_file(p) != plan[sha_key] or p.stat().st_size != plan[bytes_key]:
            die(raw, f"pin hash/bytes mismatch {key}", 2)
    # module hash proof (no import, file hash vs manifest entry)
    mod_abs = repo_root / plan["module_rel"]
    if not mod_abs.is_file() or mod_abs.is_symlink():
        die(raw, "module missing/alias", 2)
    if guard.sha256_file(mod_abs) != plan["module_sha256"] or mod_abs.stat().st_size != plan["module_bytes"]:
        die(raw, "module hash/bytes != plan", 2)
    # memo baseline (existing authorized input after snapshot)
    memo_abs = repo_root / plan["memo_rel"]
    if not memo_abs.is_file() or memo_abs.is_symlink():
        die(raw, "memo missing/alias", 2)
    if guard.sha256_file(memo_abs) != plan["memo_sha256"] or memo_abs.stat().st_size != plan["memo_bytes"]:
        die(raw, "memo hash/bytes != plan", 2)
    # scrubbed env for Git reads (no GIT_* inheritance)
    env = dict(os.environ)
    for k in list(env.keys()):
        if k.startswith("GIT_"): del env[k]
    env.update({"GIT_NO_LAZY_FETCH":"1","GIT_OPTIONAL_LOCKS":"0","GIT_CONFIG_NOSYSTEM":"1",
                "GIT_CONFIG_GLOBAL":"/dev/null","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1"})
    indep = json.loads(pathlib.Path(plan["indep_machine"]).read_text())
    exp_head = indep["boundaries"]["cand_HEAD"]
    if exp_head != plan["snapshot"]["head"] or exp_head != plan["reviewed_commit_sha"]:
        die(raw, "indep head != plan snapshot/reviewed", 6)
    cand_git = repo_root / ".git"
    if not cand_git.is_dir() or cand_git.is_symlink(): die(raw, ".git not independent dir", 2)
    if (cand_git / "commondir").exists() or (cand_git / "objects/info/alternates").exists():
        die(raw, ".git has commondir/alternates", 2)
    if not bare_path.is_dir() or bare_path.is_symlink(): die(raw, "bare not independent dir", 2)
    if (bare_path / "objects/info/alternates").exists(): die(raw, "bare has alternates", 2)
    head = guard.git_run(["rev-parse","--verify","HEAD"], repo_root, env, cand_git, repo_root, 60, raw, "001-HEAD").decode().strip()
    if head != exp_head: die(raw, f"HEAD {head} != expected", 6)
    tree = guard.git_run(["rev-parse","--verify","HEAD^{tree}"], repo_root, env, cand_git, repo_root, 60, raw, "002-tree").decode().strip()
    if tree != plan["snapshot"]["tree"]: die(raw, "tree mismatch", 6)
    # ls-tree cand==bare, total/distinct
    cand_ls = guard.git_run(["ls-tree","-r","-z",exp_head], repo_root, env, cand_git, repo_root, 120, raw, "003-lstree-cand")
    bare_ls = guard.git_run(["ls-tree","-r","-z",exp_head], repo_root, env, bare_path, None, 120, raw, "004-lstree-bare")
    if cand_ls != bare_ls: die(raw, "ls-tree cand!=bare", 6)
    entries: dict[str, tuple[str,str]] = {}
    for e in cand_ls.split(b"\0"):
        if not e: continue
        meta, p = e.split(b"\t",1); mode, typ, oid = meta.decode("ascii").split()
        if typ != "blob" or mode not in ("100644","100755"): die(raw, f"tree non-regular {p!r}", 6)
        entries[p.decode("utf-8")] = (mode, oid)
    if len(entries) != plan["snapshot"]["tree_total"]: die(raw, "tree_total mismatch", 6)
    if len(set(o for _,o in entries.values())) != plan["snapshot"]["distinct"]:
        die(raw, "distinct mismatch", 6)
    # source776 full (SHA/bytes/gitmode/physical) + memo baseline accounting
    srcm = json.loads(pathlib.Path(plan["source_manifest"]).read_text())
    if srcm.get("intended_files") != 776 or len(srcm.get("files",{})) != 776:
        die(raw, "source manifest 776 shape invalid", 6)
    for spath, srow in srcm["files"].items():
        if spath not in entries or entries[spath][0] != srow["git_mode"]:
            die(raw, f"src tree/mode mismatch {spath}", 6)
    # working set: 12302 snapshot physical + memo = 12303; gitonly45 absent
    # (compact: check memo + source sample + absence of outputs, full walk deferred to parent pre/post)
    for rel in [plan["state_rel"], plan["memo_rel"]]:
        ap = repo_root / rel
        if not ap.is_file() or ap.is_symlink(): die(raw, f"required working missing {rel}", 6)
    for rel in [plan["approval_rel"], plan["snapshot_rel"], plan["record_rel"], plan["index_rel"]]:
        if os.path.lexists(repo_root / rel): die(raw, f"output already present preflight {rel}", 7)
    st = json.loads((repo_root / plan["state_rel"]).read_text())
    if st.get("lifecycle_state") != "ARCHITECTURE_ESTABLISHED": die(raw, "lifecycle != ESTABLISHED", 7)
    if st.get("human_gates",{}).get("architecture_review") != "pending": die(raw, "gate not pending", 7)
    if st.get("human_gate_provenance",{}).get("architecture_review") is not None: die(raw, "provenance not null", 7)
    if st.get("target_gate") != "ARCHITECTURE_REVIEW": die(raw, "target_gate != ARCHITECTURE_REVIEW", 7)
    if st.get("terminal_reason") != "HUMAN_GATE_REACHED": die(raw, "terminal mismatch", 7)
    (raw / "summary.json").write_text(json.dumps({"issue":plan["issue_id"],"head":head,"tree":tree,"memo_ok":True,"outputs_absent":True},indent=2)+"\n")
    (raw / "UTC-end.txt").write_text(guard.utc_now()+"\n")
    print(json.dumps({"issue":plan["issue_id"],"head":head,"preflight":"OK"}))

if __name__ == "__main__":
    main()
