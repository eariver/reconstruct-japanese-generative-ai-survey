#!/usr/bin/env python3
"""Bound advance observer W34 then SP (immutable plan; DATA check + later Root dispatch).

Bound inputs: actual W34 4212B report, actual SP 6183B report, two exclusive
stage-review inputs, independent review document/machine pins, and strict
starting full inventory equality to SP validator pre-inventory + verified SP
report + both review files; SP starting inventory must equal W34 post-inventory.

Reuses proven supervisor/code guards: content_guard SHA+bytes checked BEFORE
import; isolated readonly Git only on candidate-work; scrubbed env; 1200s
owned child with TERM5/KILL/wait/reap; exclusive raw per edition; full file
inventory before/after; exact State diff versus actual saved pre-child bytes
and normal checkpoint (draft passed/provenance CP, history +1, lifecycle
DRAFT_COMPLETE, derived next action per config, both Human fields unchanged,
no other changes). STOP on any error; no repair/retry/cleanup.
DATA mode writes only its exclusive data-check dir, no child/project import
and no raw marker consumption. No project imports.
"""
from __future__ import annotations
import argparse, datetime, hashlib, json, os, pathlib, stat, sys

def _plan_arg():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--plan", required=True)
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

KINDS = {"DETERMINISTIC", "AGENT_RESEARCH", "AGENT_EDITORIAL", "AGENT_VISUAL"}
GATE_KEYS = {"ARCHITECTURE_REVIEW": "architecture_review", "PUBLICATION_PREVIEW": "publication_preview"}
STAGE_KEYS = {"schema_version", "check_id", "status", "issue_id", "from_state", "to_state",
              "production_state", "production_profile", "implementation_commit_sha",
              "contract", "artifacts", "recorded_at"}
CP_KEYS = {"schema_version", "issue_id", "from_state", "to_state", "checkpoints",
           "recorded_at", "implementation", "contract", "artifacts", "reviews", "summary"}
STATE_CHANGED = {"lifecycle_state", "machine_checkpoints", "checkpoint_provenance", "history", "next_action"}

def fail(raw, msg, code=1):
    if raw is not None:
        try:
            (raw / "failure.txt").write_text(msg + "\n")
        except Exception:
            pass
    print(f"FAIL: {msg}", file=sys.stderr)
    sys.exit(code)

def _strict_load(path, label):
    def _strict(pairs):
        o = {}
        for k, v in pairs:
            if k in o:
                raise ValueError(f"duplicate JSON key {k!r} in {label}")
            o[k] = v
        return o
    with open(path, "r", encoding="utf-8") as fh:
        v = json.load(fh, object_pairs_hook=_strict)
    if not isinstance(v, dict):
        raise ValueError(f"expected JSON object {label}")
    return v

def _has_placeholder(v):
    if isinstance(v, str):
        return v.startswith("TBD") or v.startswith("TEMPLATE")
    if isinstance(v, dict):
        return any(_has_placeholder(x) for x in v.values())
    if isinstance(v, list):
        return any(_has_placeholder(x) for x in v)
    return False

def _canonical_inventory_sha(inv):
    return hashlib.sha256(json.dumps(inv, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()

def _verify_regular_file(path, label, bytes_expected=None, sha_expected=None):
    if not isinstance(path, pathlib.Path):
        path = pathlib.Path(path)
    if path.is_symlink() or not path.is_file():
        fail(None, f"{label} missing/symlink/not-regular: {path}", 2)
    st = path.stat()
    if bytes_expected is not None and st.st_size != bytes_expected:
        fail(None, f"{label} bytes {st.st_size} != {bytes_expected}", 2)
    digest = guard.sha256_file(path)
    if sha_expected is not None and digest != sha_expected:
        fail(None, f"{label} sha256 {digest} != {sha_expected}", 2)
    return digest, st.st_size, oct(st.st_mode & 0o777)

def _verify_source_tools(plan, repo_root):
    pins = plan.get("source_tool_pins")
    if not isinstance(pins, dict) or not pins:
        fail(None, "plan source_tool_pins missing/empty", 2)
    checked = {}
    for rel, meta in sorted(pins.items()):
        if not isinstance(rel, str) or not isinstance(meta, dict):
            fail(None, "source_tool_pins row invalid", 2)
        p = repo_root / rel
        digest, size, phys = _verify_regular_file(p, f"source tool {rel}", meta.get("bytes"), meta.get("sha256"))
        checked[rel] = {"bytes": size, "sha256": digest, "phys": phys}
    return checked

def _load_expected_start_inventory(plan):
    pin = plan["sp_validator_pre_inventory"]
    p = pathlib.Path(pin["path"])
    _verify_regular_file(p, "SP validator pre-inventory", pin["bytes"], pin["sha256"])
    raw = _strict_load(p, "SP validator pre-inventory")
    if not isinstance(raw, dict):
        fail(None, "SP validator pre-inventory not object", 2)
    expected = {}
    for rel, row in raw.items():
        if not isinstance(rel, str) or not isinstance(row, dict) or "sha256" not in row or "phys" not in row:
            fail(None, f"SP pre-inventory row malformed {rel}", 2)
        expected[rel] = {"sha256": row["sha256"], "phys": row["phys"]}
    additions = plan["starting_inventory_additions"]
    if not isinstance(additions, list) or len(additions) != 3:
        fail(None, "starting_inventory_additions must be exact SP report + both reviews", 2)
    for add in additions:
        if not isinstance(add, dict) or not isinstance(add.get("path"), str):
            fail(None, "starting inventory addition shape invalid", 2)
        rel = add["path"]
        if rel in expected:
            fail(None, f"starting inventory addition duplicates SP pre-inventory {rel}", 2)
        _verify_regular_file(pathlib.Path(plan["repo_root"]) / rel, f"addition {rel}", add.get("bytes"), add.get("sha256"))
        expected[rel] = {"sha256": add["sha256"], "phys": add["phys"]}
    if len(expected) != plan["expected_start_count"]:
        fail(None, f"expected start count {len(expected)} != policy {plan['expected_start_count']}", 2)
    digest = _canonical_inventory_sha(expected)
    if digest != plan["expected_start_inventory_sha256"]:
        fail(None, f"expected start inventory sha256 {digest} != plan {plan['expected_start_inventory_sha256']}", 2)
    return expected, digest

def _sha_file(path, label):
    if path.is_symlink() or not path.is_file():
        fail(None, f"{label} missing/symlink/not-regular: {path}", 2)
    return guard.sha256_file(path)

def _iso_ok(s):
    if not isinstance(s, str) or not s.endswith("Z"):
        return False
    try:
        datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")
        return True
    except ValueError:
        return False

def scrub(repo_root):
    e = dict(os.environ)
    for k in list(e.keys()):
        if k.startswith("GIT_") or k in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP", "PYTHONSAFEPATH", "__PYVENV_LAUNCHER__"):
            del e[k]
    e.update({"GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1",
              "GIT_CONFIG_GLOBAL": "/dev/null", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1",
              "PYTHONPATH": str(repo_root)})
    return e

def _walk_inventory(repo_root, raw):
    found = {}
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
            data = full.read_bytes()
            found[rel] = {"sha256": guard.sha256_bytes(data), "phys": oct(st.st_mode & 0o777)}
    return found

def _git_preflight(plan, ed, repo_root, bare_path, env, raw, tag):
    cand_git = repo_root / ".git"
    if not cand_git.is_dir() or cand_git.is_symlink():
        fail(raw, ".git not independent dir", 6)
    if (cand_git / "commondir").exists() or (cand_git / "objects/info/alternates").exists():
        fail(raw, ".git has commondir/alternates", 6)
    if not bare_path.is_dir() or bare_path.is_symlink() or (bare_path / "objects/info/alternates").exists():
        fail(raw, "bare not independent/alternates", 6)
    snap = plan["snapshot"]
    ids = (snap["head"], plan["approval_head"], plan["reviewed"], plan["source_retention_head"])
    if len(set(ids)) != 4:
        fail(raw, f"actual source/approval/reviewed/retention identities not distinct {ids}", 6)
    if snap["parent"] != plan["approval_head"]:
        fail(raw, "snapshot parent != approval_head", 6)
    head = guard.git_run(["rev-parse", "--verify", "HEAD"], repo_root, env, cand_git, repo_root, 60, raw, f"{tag}-001-HEAD").decode().strip()
    if head != snap["head"]:
        fail(raw, f"HEAD {head} != {snap['head']}", 6)
    tree = guard.git_run(["rev-parse", "--verify", "HEAD^{tree}"], repo_root, env, cand_git, repo_root, 60, raw, f"{tag}-002-tree").decode().strip()
    if tree != snap["tree"]:
        fail(raw, f"tree {tree} != {snap['tree']}", 6)
    body = guard.git_run(["cat-file", "-p", "HEAD"], repo_root, env, cand_git, repo_root, 60, raw, f"{tag}-003-catfile").decode()
    if f"tree {snap['tree']}" not in body or f"parent {snap['parent']}" not in body:
        fail(raw, "catfile parent/tree mismatch", 6)
    try:
        guard.git_run(["merge-base", "--is-ancestor", plan["reviewed"], "HEAD"], repo_root, env, cand_git, repo_root, 60, raw, f"{tag}-004-reviewed-ancestor")
    except Exception:
        fail(raw, "reviewed not ancestor of HEAD", 6)
    if guard.git_run(["cat-file", "-t", plan["reviewed"]], repo_root, env, cand_git, repo_root, 60, raw, f"{tag}-005-reviewed-type").decode().strip() != "commit":
        fail(raw, "reviewed not commit", 6)
    cand_refs = guard.git_run(["show-ref"], repo_root, env, cand_git, repo_root, 60, raw, f"{tag}-006-cand").decode()
    bare_refs = guard.git_run(["show-ref"], repo_root, env, bare_path, None, 60, raw, f"{tag}-007-bare").decode()
    appr = plan["approval_head"]
    for br in ["refs/heads/weekly/2026-W34-v2-work", "refs/heads/special/efficient-llm-2026-work"]:
        if f"{appr} {br}" not in cand_refs or f"{appr} {br}" not in bare_refs:
            fail(raw, f"branch approval mismatch {br}", 6)
    for tr in ["refs/remotes/origin/weekly/2026-W34-v2-work", "refs/remotes/origin/special/efficient-llm-2026-work"]:
        if tr not in cand_refs:
            fail(raw, f"tracking absent {tr}", 6)
        if guard.git_run(["rev-parse", "--verify", tr], repo_root, env, cand_git, repo_root, 60, raw, f"{tag}-008-track").decode().strip() != appr:
            fail(raw, f"tracking != approval {tr}", 6)
    if f"{plan['source_retention_head']} refs/heads/retained-source/deaa" not in bare_refs:
        fail(raw, "bare retained-source/deaa mismatch", 6)
    cfg_txt = guard.git_run(["config", "--local", "--list"], repo_root, env, cand_git, repo_root, 60, raw, f"{tag}-009-config").decode()
    if f"remote.origin.url={bare_path}" not in cfg_txt:
        fail(raw, "origin not absolute sibling bare", 6)
    try:
        guard.git_run(["cat-file", "-t", snap["head"]], repo_root, env, bare_path, None, 60, raw, f"{tag}-010-bare-head")
        fail(raw, "bare unexpectedly has execution HEAD (approval-only)", 6)
    except Exception:
        pass
    cand_ls = guard.git_run(["ls-tree", "-r", "-z", snap["head"]], repo_root, env, cand_git, repo_root, 120, raw, f"{tag}-011-lstree")
    entries = {}
    for e in cand_ls.split(b"\0"):
        if not e:
            continue
        meta, p = e.split(b"\t", 1)
        mode, typ, oid = meta.decode("ascii").split()
        if typ != "blob" or mode not in ("100644", "100755"):
            fail(raw, "tree non-regular", 6)
        entries[p.decode("utf-8")] = (mode, oid)
    if len(entries) != snap["tree_total"] or len(set(o for _, o in entries.values())) != snap["distinct"]:
        fail(raw, "tree total/distinct mismatch", 6)
    gitonly = _strict_load(repo_root / plan["gitonly_rel"], "gitonly")
    gitonly_map = {r["path"]: (r["mode"], r["oid"]) for r in gitonly["files"]}
    for pth in gitonly_map:
        if os.path.lexists(repo_root / pth):
            fail(raw, f"gitonly present {pth}", 6)
    for key, shk, bk in [("source_manifest", "source_manifest_sha256", "source_manifest_bytes"),
                         ("old_source_manifest", "old_source_manifest_sha256", "old_source_manifest_bytes")]:
        p = pathlib.Path(plan[key])
        if _sha_file(p, key) != plan[shk] or p.stat().st_size != plan[bk]:
            fail(raw, f"{key} pin mismatch", 6)
    srcm = _strict_load(pathlib.Path(plan["source_manifest"]), "source_manifest")
    oldm = _strict_load(pathlib.Path(plan["old_source_manifest"]), "old_source_manifest")
    if oldm["source_identity"]["author_head"] != plan["source_retention_head"]:
        fail(raw, "old manifest author_head mismatch", 6)
    if srcm.get("old776_manifest_sha256") != plan["old_source_manifest_sha256"]:
        fail(raw, "new777 old776 link mismatch", 6)
    if _sha_file(repo_root / plan["gitonly_rel"], "gitonly") != plan["gitonly_sha256"] or (repo_root / plan["gitonly_rel"]).stat().st_size != plan["gitonly_bytes"]:
        fail(raw, "gitonly pin mismatch", 6)
    return {"cand_refs": cand_refs, "bare_refs": bare_refs, "cfg_txt": cfg_txt, "entries": entries, "gitonly_map": gitonly_map}

def _derive(cfg, st):
    if st["exception_gate"]["status"] == "required":
        return "EXCEPTION", "EXCEPTION_GATE_REQUIRED"
    lifecycle = st["lifecycle_state"]
    gate = cfg["orchestration"]["gate_at_state"].get(lifecycle)
    if gate:
        key = GATE_KEYS[gate]
        status = st["human_gates"][key]
        if status == "pending":
            return gate, "HUMAN_GATE_REACHED"
        if status == "rejected":
            return "EXCEPTION", "EXCEPTION_GATE_REQUIRED"
    if lifecycle == "RELEASED":
        return None, "COMPLETE"
    stage = cfg["orchestration"]["stage_plan"].get(lifecycle)
    if not isinstance(stage, dict):
        raise ValueError(f"no stage configured for {lifecycle}")
    return stage["handler"], None

def _validate_report_and_reviews(plan, ed, repo_root, pre_state, cfg):
    if _has_placeholder(ed):
        fail(None, "TEMPLATE/TBD edition fields unbound STOP", 2)
    report_path = repo_root / ed["report_rel"]
    if _sha_file(report_path, "report") != ed["report_sha256"] or report_path.stat().st_size != ed["report_bytes"]:
        fail(None, "report pin mismatch", 7)
    rep = _strict_load(report_path, "report")
    if set(rep.keys()) != STAGE_KEYS:
        fail(None, "report 12-field shape mismatch", 7)
    if (rep.get("schema_version") != "2.0-rc1" or rep.get("check_id") != "CORE_STAGE_CONTRACT"
            or rep.get("status") != "PASS" or rep.get("issue_id") != ed["issue_id"]
            or rep.get("from_state") != "ARCHITECTURE_ESTABLISHED" or rep.get("to_state") != "DRAFT_COMPLETE"
            or rep.get("implementation_commit_sha") != plan["snapshot"]["head"]):
        fail(None, "report identity/status/head mismatch", 7)
    if not _iso_ok(rep.get("recorded_at")):
        fail(None, "report recorded_at invalid", 7)
    if rep.get("production_state") != {"path": ed["state_rel"], "sha256": ed["pre_state_sha256"]}:
        fail(None, "report production_state != pre State pin", 7)
    if rep.get("production_profile") != pre_state.get("profile") or rep.get("contract") != pre_state.get("contract"):
        fail(None, "report profile/contract != pre State", 7)
    arts = rep.get("artifacts")
    amap = ed["artifact_map"]
    if not isinstance(arts, list) or len(arts) != len(amap):
        fail(None, "report artifacts count mismatch", 7)
    by = {}
    for row in arts:
        if not isinstance(row, dict) or set(row) != {"name", "path", "sha256"}:
            fail(None, "report artifact row shape invalid", 7)
        name, rel, sha = row["name"], row["path"], row["sha256"]
        if name in by or amap.get(name) != rel:
            fail(None, f"report artifact name/path != plan {name}", 7)
        if not isinstance(sha, str) or len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
            fail(None, f"report artifact sha shape {name}", 7)
        if _sha_file(repo_root / rel, f"artifact {name}") != sha:
            fail(None, f"report artifact live sha mismatch {name}", 7)
        by[name] = {"name": name, "path": rel, "sha256": sha}
    if set(by) != set(amap):
        fail(None, "report artifact names != plan artifact_map", 7)
    if "synthesis-input" not in by or "synthesis-result" not in by:
        fail(None, "report lacks synthesis pair", 7)
    rv_path = repo_root / ed["reviews_rel"]
    if _sha_file(rv_path, "reviews") != ed["reviews_sha256"]:
        fail(None, "reviews pin mismatch", 7)
    if rv_path.stat().st_size != ed["reviews_bytes"]:
        fail(None, "reviews bytes mismatch", 7)
    if oct(rv_path.stat().st_mode & 0o777) != ed["reviews_phys"]:
        fail(None, "reviews mode mismatch", 7)
    rv_doc = _strict_load(rv_path, "reviews")
    rows = rv_doc.get("reviews")
    if not isinstance(rows, list) or not rows:
        fail(None, "reviews must be nonempty array", 7)
    evidence_sources = ed.get("evidence_sources")
    if not isinstance(evidence_sources, list) or len(evidence_sources) != 2:
        fail(None, "edition evidence_sources must be review document + machine", 7)
    evidence_required = []
    for src in evidence_sources:
        if not isinstance(src, dict):
            fail(None, "evidence_sources row invalid", 7)
        sp_path = pathlib.Path(src["path"])
        _verify_regular_file(sp_path, f"review evidence {src.get('display_path')}", src.get("bytes"), src.get("sha256"))
        if not isinstance(src.get("display_path"), str) or not src["display_path"]:
            fail(None, "evidence_sources display_path missing", 7)
        evidence_required.append((src["display_path"], src["sha256"]))
    normalized = []
    seen = set()
    core_rows = 0
    agent_rows = 0
    for row in rows:
        if not isinstance(row, dict) or set(row) - {"check_id", "kind", "executor", "evidence", "result_path"}:
            fail(None, "review row shape invalid", 7)
        cid = row.get("check_id")
        kind = row.get("kind")
        ex = row.get("executor")
        ev = row.get("evidence")
        if not isinstance(cid, str) or not cid.strip() or cid in seen:
            fail(None, "review check_id invalid/duplicate", 7)
        seen.add(cid)
        if kind not in KINDS:
            fail(None, f"review kind invalid {cid}", 7)
        if not isinstance(ex, str) or not ex.strip() or not isinstance(ev, str) or not ev.strip():
            fail(None, f"review executor/evidence invalid {cid}", 7)
        rp = row.get("result_path")
        if kind == "DETERMINISTIC":
            if not isinstance(rp, str) or not rp:
                fail(None, f"deterministic review missing result_path {cid}", 7)
            rp_abs = (repo_root / rp).resolve()
            try:
                rp_rel = rp_abs.relative_to(repo_root.resolve()).as_posix()
            except ValueError:
                fail(None, f"deterministic review result escapes repo {cid}", 7)
            result = {"path": rp_rel, "sha256": _sha_file(rp_abs, f"review result {cid}")}
        else:
            if rp is not None:
                fail(None, f"agent review must not claim result_path {cid}", 7)
            result = None
        if cid == "CORE_STAGE_CONTRACT":
            core_rows += 1
            if kind != "DETERMINISTIC" or rp != ed["report_rel"]:
                fail(None, "CORE_STAGE_CONTRACT row must be deterministic to actual report", 7)
            if ed["report_rel"] not in ev or ed["report_sha256"] not in ev:
                fail(None, "CORE_STAGE_CONTRACT evidence not grounded in actual report path/sha", 7)
            result = {"path": ed["report_rel"], "sha256": ed["report_sha256"]}
        elif kind != "DETERMINISTIC":
            agent_rows += 1
            for disp, sha in evidence_required:
                if disp not in ev or sha not in ev:
                    fail(None, f"agent review evidence missing grounded source {cid}", 7)
        normalized.append({"check_id": cid, "kind": kind, "status": "PASS",
                           "executor": ex, "evidence": ev, "result": result})
    if core_rows != 1:
        fail(None, "reviews must contain exactly one CORE_STAGE_CONTRACT", 7)
    if agent_rows != 1 or len(rows) != 2:
        fail(None, "reviews must be exactly CORE_STAGE_CONTRACT + grounded agent editorial review", 7)
    if not ed.get("summary") or not isinstance(ed["summary"], str) or not ed["summary"].strip():
        fail(None, "summary required", 7)
    return rep, by, normalized

def _observe_post(plan, ed, cfg, repo_root, raw, pre_inv, pre_state_bytes, report, by, expected_reviews, pre_git, expected_post_count):
    post_inv = _walk_inventory(repo_root, raw)
    (raw / "post-inventory.json").write_text(json.dumps(post_inv, indent=2, sort_keys=True) + "\n")
    cp_rel = ed["checkpoint_rel"]
    state_rel = ed["state_rel"]
    if cp_rel in pre_inv or cp_rel not in post_inv:
        fail(raw, "checkpoint must be absent pre and present post", 8)
    if set(post_inv) != set(pre_inv) | {cp_rel}:
        fail(raw, "post seen != pre-set + checkpoint only", 8)
    if len(post_inv) != expected_post_count:
        fail(raw, f"post inventory count {len(post_inv)} != {expected_post_count}", 8)
    for rel in pre_inv:
        if rel == state_rel:
            continue
        if post_inv[rel] != pre_inv[rel]:
            fail(raw, f"unexpected pre-file change {rel}", 8)
    if post_inv[state_rel]["phys"] != pre_inv[state_rel]["phys"]:
        fail(raw, "State mode changed", 8)
    post_state_bytes = (repo_root / state_rel).read_bytes()
    (raw / "post-state-bytes.bin").write_bytes(post_state_bytes)
    post_state = _strict_load(repo_root / state_rel, "post State")
    pre_state = json.loads(pre_state_bytes.decode("utf-8"))
    cp_path = repo_root / cp_rel
    cp_sha = _sha_file(cp_path, "checkpoint")
    cp_bytes = cp_path.read_bytes()
    (raw / "post-checkpoint-bytes.bin").write_bytes(cp_bytes)
    cp = _strict_load(cp_path, "checkpoint")
    if set(cp.keys()) != CP_KEYS:
        fail(raw, "checkpoint key set invalid", 8)
    if (cp.get("schema_version") != "2.0-rc1" or cp.get("issue_id") != ed["issue_id"]
            or cp.get("from_state") != "ARCHITECTURE_ESTABLISHED" or cp.get("to_state") != "DRAFT_COMPLETE"
            or cp.get("checkpoints") != ["draft"]):
        fail(raw, "checkpoint identity/lifecycle invalid", 8)
    if not _iso_ok(cp.get("recorded_at")) or cp.get("summary") != ed["summary"]:
        fail(raw, "checkpoint recorded_at/summary invalid", 8)
    if cp.get("implementation") != {"repository_commit_sha": plan["snapshot"]["head"], "orchestrator_version": cfg["orchestrator_version"]}:
        fail(raw, "checkpoint implementation invalid", 8)
    if cp.get("contract") != pre_state.get("contract") or cp.get("contract") != report.get("contract"):
        fail(raw, "checkpoint contract != pre State/report", 8)
    cp_arts = cp.get("artifacts")
    if not isinstance(cp_arts, list) or len(cp_arts) != len(by):
        fail(raw, "checkpoint artifacts count mismatch", 8)
    cp_map = {}
    for row in cp_arts:
        if not isinstance(row, dict) or set(row) != {"name", "path", "sha256"}:
            fail(raw, "checkpoint artifact row shape invalid", 8)
        if row["name"] in cp_map:
            fail(raw, "checkpoint artifact duplicate name", 8)
        cp_map[row["name"]] = row
    if cp_map != by:
        fail(raw, "checkpoint artifacts != report artifacts", 8)
    for name, row in cp_map.items():
        if _sha_file(repo_root / row["path"], f"checkpoint artifact {name}") != row["sha256"]:
            fail(raw, f"checkpoint artifact live sha mismatch {name}", 8)
    if cp.get("reviews") != expected_reviews:
        fail(raw, "checkpoint reviews != truthful review input normalization", 8)
    # exact State diff against actual saved pre-child State
    if set(pre_state) != set(post_state):
        fail(raw, "State top-level keys changed", 8)
    prep = pre_state.get("checkpoint_provenance", {})
    postp = post_state.get("checkpoint_provenance", {})
    prec = pre_state.get("machine_checkpoints", {})
    postc = post_state.get("machine_checkpoints", {})
    if not isinstance(prep, dict) or not isinstance(postp, dict) or prep.get("draft") is not None:
        fail(raw, "pre checkpoint provenance draft must be null", 8)
    if set(prep) != set(postp) or set(prec) != set(postc):
        fail(raw, "checkpoint maps key set changed", 8)
    exp_prov = dict(prep)
    exp_prov["draft"] = {"path": cp_rel, "sha256": cp_sha}
    if postp != exp_prov:
        fail(raw, "checkpoint_provenance diff != draft authority only", 8)
    exp_cp = dict(prec)
    if exp_cp.get("draft") != "pending":
        fail(raw, "pre draft checkpoint must be pending", 8)
    exp_cp["draft"] = "passed"
    if postc != exp_cp:
        fail(raw, "machine_checkpoints diff != draft passed only", 8)
    if post_state.get("lifecycle_state") != "DRAFT_COMPLETE" or pre_state.get("lifecycle_state") != "ARCHITECTURE_ESTABLISHED":
        fail(raw, "lifecycle_state transition mismatch", 8)
    ph = post_state.get("history")
    prh = pre_state.get("history")
    if not isinstance(ph, list) or not isinstance(prh, list) or len(ph) != len(prh) + 1:
        fail(raw, "history must grow by exactly one row", 8)
    if ph[:-1] != prh:
        fail(raw, "history prior rows changed", 8)
    new_row = {"from": "ARCHITECTURE_ESTABLISHED", "to": "DRAFT_COMPLETE",
               "recorded_at": cp.get("recorded_at"), "repository_commit_sha": plan["snapshot"]["head"]}
    if ph[-1] != new_row:
        fail(raw, "history new row mismatch", 8)
    if post_state.get("human_gates") != pre_state.get("human_gates"):
        fail(raw, "human_gates changed", 8)
    if post_state.get("human_gate_provenance") != pre_state.get("human_gate_provenance"):
        fail(raw, "human_gate_provenance changed", 8)
    if post_state.get("human_gates") != {"architecture_review": "approved", "publication_preview": "pending"}:
        fail(raw, "both Human fields must stay approved/pending", 8)
    try:
        exp_action, exp_terminal = _derive(cfg, post_state)
        pre_action, pre_terminal = _derive(cfg, pre_state)
    except Exception as exc:
        fail(raw, f"config derivation failed: {exc}", 8)
    if post_state.get("next_action") != exp_action or post_state.get("terminal_reason") != exp_terminal:
        fail(raw, "derived next action/terminal mismatch", 8)
    if pre_state.get("next_action") != pre_action or pre_state.get("terminal_reason") != pre_terminal:
        fail(raw, "pre State derived control mismatch", 8)
    changed = {k for k in pre_state if pre_state[k] != post_state[k]}
    if changed != STATE_CHANGED:
        fail(raw, f"State changed keys {sorted(changed)} != allowed {sorted(STATE_CHANGED)}", 8)
    # Git invariants unchanged post
    post_git = _git_preflight(plan, ed, repo_root, pathlib.Path(plan["bare_path"]), scrub(repo_root), raw, "post")
    for k in ("cand_refs", "bare_refs", "cfg_txt"):
        if post_git[k] != pre_git[k]:
            fail(raw, f"post Git invariant changed {k}", 8)
    obs = {"issue_id": ed["issue_id"], "state_rel": state_rel,
           "pre_state_sha256": guard.sha256_bytes(pre_state_bytes),
           "post_state_sha256": guard.sha256_bytes(post_state_bytes),
           "checkpoint": {"path": cp_rel, "sha256": cp_sha, "bytes": len(cp_bytes)},
           "report": {"path": ed["report_rel"], "sha256": ed["report_sha256"], "bytes": ed["report_bytes"]},
           "reviews": {"path": ed["reviews_rel"], "sha256": ed["reviews_sha256"]},
           "lifecycle_state": post_state["lifecycle_state"],
           "next_action": post_state["next_action"], "terminal_reason": post_state["terminal_reason"],
           "changed_state_keys": sorted(changed), "history_last": ph[-1],
           "pre_inventory_count": len(pre_inv), "post_inventory_count": len(post_inv),
           "pre_inventory_sha256": _canonical_inventory_sha(pre_inv),
           "post_inventory_sha256": _canonical_inventory_sha(post_inv),
           "pre_inventory_equals_expected_start": bool(ed["issue_id"] == "2026-W34" and pre_inv == _load_expected_start_inventory(plan)[0])}
    (raw / "observation.json").write_text(json.dumps(obs, indent=2, sort_keys=True) + "\n")
    return obs, post_inv

def _prevalidate_edition(plan, ed, cfg, repo_root, expected_pre_inv, data_check=False):
    if _has_placeholder(ed):
        fail(None, "edition contains unbound placeholder", 2)
    state_path = repo_root / ed["state_rel"]
    if state_path.is_symlink() or not state_path.is_file():
        fail(None, "pre State missing/symlink/not-regular", 7)
    pre_state_bytes = state_path.read_bytes()
    if guard.sha256_bytes(pre_state_bytes) != ed["pre_state_sha256"] or len(pre_state_bytes) != ed["pre_state_bytes"]:
        fail(None, "pre State != plan pin", 7)
    pre_state = _strict_load(state_path, "pre State")
    if pre_state.get("issue_id") != ed["issue_id"] or pre_state.get("lifecycle_state") != "ARCHITECTURE_ESTABLISHED":
        fail(None, "pre State issue/lifecycle unexpected", 7)
    try:
        pre_action, pre_terminal = _derive(cfg, pre_state)
    except Exception as exc:
        fail(None, f"pre State control derivation failed: {exc}", 7)
    if pre_state.get("next_action") != pre_action or pre_state.get("terminal_reason") != pre_terminal:
        fail(None, "pre State derived control mismatch", 7)
    cp_rel = ed["checkpoint_rel"]
    if os.path.lexists(repo_root / cp_rel):
        fail(None, "target canonical checkpoint present pre", 7)
    if not data_check:
        if ed["issue_id"] == "2026-W34":
            for cp in (ed["checkpoint_rel"], plan["editions"][1]["checkpoint_rel"]):
                if os.path.lexists(repo_root / cp):
                    fail(None, f"pre-W34 checkpoint must be absent {cp}", 7)
        else:
            if not (repo_root / plan["editions"][0]["checkpoint_rel"]).is_file():
                fail(None, "W34 checkpoint must exist before SP advance", 7)
            if os.path.lexists(repo_root / ed["checkpoint_rel"]):
                fail(None, "SP checkpoint must be absent pre", 7)
    report, by, expected_reviews = _validate_report_and_reviews(plan, ed, repo_root, pre_state, cfg)
    pre_inv = _walk_inventory(repo_root, None)
    if pre_inv != expected_pre_inv:
        fail(None, f"pre inventory != required full baseline (actual={len(pre_inv)} expected={len(expected_pre_inv)}; actual_sha={_canonical_inventory_sha(pre_inv)} expected_sha={_canonical_inventory_sha(expected_pre_inv)})", 7)
    return {"pre_state_bytes": pre_state_bytes, "pre_state": pre_state,
            "report": report, "by": by, "expected_reviews": expected_reviews,
            "pre_inv": pre_inv}

def _run_edition(plan, ed, cfg, repo_root, bare_path, env, pre):
    raw = pathlib.Path(ed["raw_root"])
    if raw.exists() or os.path.lexists(raw):
        fail(None, f"raw root exists STOP {raw}", 2)
    raw.mkdir(parents=True, exist_ok=False)
    (raw / "exclusive-marker.txt").write_text(f"advance-observer-W34-SP {ed['issue_id']} pid={os.getpid()} utc={guard.utc_now()}\n")
    (raw / "plan-path.txt").write_text(str(pathlib.Path(plan["_plan_path"])) + "\n")
    (raw / "plan-sha256.txt").write_text(_sha_file(pathlib.Path(plan["_plan_path"]), "plan") + "\n")
    (raw / "mode.txt").write_text("REAL-ADVANCE-PREFLIGHT-THEN-CHILD\n")
    try:
        (raw / "pre-state-bytes.bin").write_bytes(pre["pre_state_bytes"])
        (raw / "pre-inventory.json").write_text(json.dumps(pre["pre_inv"], indent=2, sort_keys=True) + "\n")
        (raw / "pre-expected-inventory-sha256.txt").write_text(_canonical_inventory_sha(pre["pre_inv"]) + "\n")
        pre_git = _git_preflight(plan, ed, repo_root, bare_path, env, raw, "pre")
        arts = []
        for name in sorted(pre["by"]):
            arts.extend(["--artifact", f"{name}={pre['by'][name]['path']}"])
        argv = ["python3", "-m", "scripts.survey_agent_control_v2", "--repo-root", str(repo_root),
                "advance-stage", "--state", ed["state_rel"]] + arts + [
                "--reviews", ed["reviews_rel"], "--summary", ed["summary"]]
        if any((not isinstance(x, str)) or "TBD" in x or "TEMPLATE" in x for x in argv):
            fail(raw, "argv placeholder/invalid", 2)
        (raw / "real-argv.json").write_text(json.dumps(argv, indent=2) + "\n")
        r = guard.run_supervised(argv, repo_root, env, 1200, raw, "000-top-child", 5, new_session=True)
        (raw / "child-classification.json").write_text(json.dumps(
            {"exit": r["exit"], "timeout": r["timeout"], "killed": r["killed"],
             "pid": r["pid"], "pgid": r["pgid"], "wall_sec": r["wall"]}, indent=2) + "\n")
        post_ok = True
        post_err = ""
        obs = None
        post_inv = None
        try:
            obs, post_inv = _observe_post(plan, ed, cfg, repo_root, raw, pre["pre_inv"],
                                          pre["pre_state_bytes"], pre["report"], pre["by"],
                                          pre["expected_reviews"], pre_git, ed["expected_post_count"])
        except Exception as exc:
            post_ok = False
            post_err = f"{type(exc).__name__}: {exc}"
            try:
                (raw / "post-observation-failure.txt").write_text(post_err + "\n")
            except Exception:
                pass
        if r["timeout"] or r["exit"] != 0:
            print(f"child failed timeout={r['timeout']} exit={r['exit']} post_ok={post_ok} STOP", file=sys.stderr)
            sys.exit(10 if r["timeout"] else r["exit"] if isinstance(r["exit"], int) and r["exit"] != 0 else 10)
        if not post_ok:
            print(f"post-observer failed after child0 (fail-closed, no rerun) {post_err} STOP", file=sys.stderr)
            sys.exit(8)
        (raw / "advance-result.json").write_text(json.dumps({"issue_id": ed["issue_id"], "child_exit": r["exit"],
            "pid": r["pid"], "pgid": r["pgid"], "post_ok": True, "observation": obs}, indent=2, sort_keys=True) + "\n")
        print(json.dumps({"issue_id": ed["issue_id"], "child_exit": r["exit"],
                          "pid": r["pid"], "pgid": r["pgid"], "post_ok": True,
                          "checkpoint": obs["checkpoint"], "state": {
                              "pre_sha256": obs["pre_state_sha256"],
                              "post_sha256": obs["post_state_sha256"]}}, indent=2))
        (raw / "UTC-end.txt").write_text(guard.utc_now() + "\n")
        return post_inv
    except SystemExit:
        raise
    except Exception as exc:
        try:
            (raw / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
        except Exception:
            pass
        print(f"FAIL exception {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)

def _data_check(plan, plan_path, cfg, repo_root, bare_path, env, expected_start, expected_start_sha):
    data_dir = pathlib.Path(plan["data_check_dir"])
    if not data_dir.is_absolute():
        fail(None, "data_check_dir must be absolute", 2)
    if data_dir.exists() or os.path.lexists(data_dir):
        fail(None, f"data-check dir exists STOP {data_dir}", 2)
    data_dir.mkdir(parents=True, exist_ok=False)
    (data_dir / "data-check-marker.txt").write_text(f"binding-data-check pid={os.getpid()} utc={guard.utc_now()}\n")
    (data_dir / "mode.txt").write_text("DATA-CHECK-NO-CHILD-NO-RAW-MARKER\n")
    (data_dir / "plan-path.txt").write_text(str(plan_path) + "\n")
    (data_dir / "plan-sha256.txt").write_text(_sha_file(plan_path, "plan") + "\n")
    (data_dir / "guard-sha256.txt").write_text(plan["guard_sha256"] + "\n")
    try:
        if expected_start_sha != plan["expected_start_inventory_sha256"]:
            fail(data_dir, "expected start inventory hash mismatch", 2)
        actual_inv = _walk_inventory(repo_root, data_dir)
        (data_dir / "actual-inventory.json").write_text(json.dumps(actual_inv, indent=2, sort_keys=True) + "\n")
        actual_sha = _canonical_inventory_sha(actual_inv)
        if actual_inv != expected_start:
            fail(data_dir, f"actual starting inventory != SP pre-inventory + SP report + both reviews (actual={len(actual_inv)} expected={len(expected_start)})", 7)
        if len(actual_inv) != plan["expected_start_count"] or actual_sha != plan["expected_start_inventory_sha256"]:
            fail(data_dir, "actual starting inventory count/hash mismatch", 7)
        for ed in plan["editions"]:
            cp = repo_root / ed["checkpoint_rel"]
            if os.path.lexists(cp):
                fail(data_dir, f"canonical checkpoint present pre {cp}", 7)
        pre_w34 = _prevalidate_edition(plan, plan["editions"][0], cfg, repo_root, expected_start, data_check=True)
        pre_sp = _prevalidate_edition(plan, plan["editions"][1], cfg, repo_root, expected_start, data_check=True)
        git_ctx = _git_preflight(plan, plan["editions"][0], repo_root, bare_path, env, data_dir, "data")
        for ed in plan["editions"]:
            if os.path.lexists(pathlib.Path(ed["raw_root"])):
                fail(data_dir, f"raw advance root consumed/present {ed['raw_root']}", 7)
        (data_dir / "raw-advance-roots-absent.txt").write_text("both raw advance roots absent; no raw marker consumed\n")
        summary = {
            "mode": "DATA-CHECK-NO-CHILD-NO-RAW-MARKER",
            "status": "PASS",
            "plan": {"path": str(plan_path), "bytes": plan_path.stat().st_size, "sha256": _sha_file(plan_path, "plan")},
            "guard": {"path": plan["guard_path"], "bytes": plan["guard_bytes"], "sha256": plan["guard_sha256"], "sha_verified_before_import": True},
            "identities": {"execution_head": plan["snapshot"]["head"], "approval_head": plan["approval_head"],
                           "reviewed": plan["reviewed"], "source_retention_head": plan["source_retention_head"],
                           "tree": plan["snapshot"]["tree"], "parent": plan["snapshot"]["parent"]},
            "source_tool_pins_ok": True,
            "starting_inventory": {"expected_count": plan["expected_start_count"], "actual_count": len(actual_inv),
                                   "expected_sha256": plan["expected_start_inventory_sha256"], "actual_sha256": actual_sha,
                                   "sp_validator_pre_inventory": plan["sp_validator_pre_inventory"],
                                   "additions": plan["starting_inventory_additions"]},
            "reports_reviews": [{"issue_id": ed["issue_id"], "report": {"path": ed["report_rel"], "bytes": ed["report_bytes"], "sha256": ed["report_sha256"]},
                                 "reviews": {"path": ed["reviews_rel"], "bytes": ed["reviews_bytes"], "sha256": ed["reviews_sha256"], "phys": ed["reviews_phys"]},
                                 "pre_state": {"path": ed["state_rel"], "bytes": ed["pre_state_bytes"], "sha256": ed["pre_state_sha256"]},
                                 "checked_reviews": [{"check_id": r["check_id"], "kind": r["kind"], "executor": r["executor"], "result": r["result"]} for r in pre["expected_reviews"]],
                                 "artifact_count": len(pre["by"]), "evidence_sources": ed["evidence_sources"]}
                                for ed, pre in [(plan["editions"][0], pre_w34), (plan["editions"][1], pre_sp)]],
            "git_preflight": {"head": plan["snapshot"]["head"], "tree_total": plan["snapshot"]["tree_total"],
                              "bare_lacks_execution_head": True, "refs_config_checked": True,
                              "cand_refs_sha256": hashlib.sha256(git_ctx["cand_refs"].encode()).hexdigest(),
                              "bare_refs_sha256": hashlib.sha256(git_ctx["bare_refs"].encode()).hexdigest(),
                              "config_sha256": hashlib.sha256(git_ctx["cfg_txt"].encode()).hexdigest(),
                              "tree_entry_count": len(git_ctx["entries"])},
            "checkpoints_absent": [ed["checkpoint_rel"] for ed in plan["editions"]],
            "raw_advance_roots_absent": True, "no_child": True, "no_project_import_executed": True,
            "helper_import": "content_guard after SHA/bytes check only",
            "UTC_end": guard.utc_now()
        }
        (data_dir / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
        print(json.dumps({"DATA_CHECK_PASS": True, "starting_inventory_count": len(actual_inv),
                          "starting_inventory_sha256": actual_sha, "data_check_dir": str(data_dir)}, indent=2))
        return
    except SystemExit:
        raise
    except Exception as exc:
        try:
            (data_dir / "exception.txt").write_text(f"{type(exc).__name__}: {exc}\n")
        except Exception:
            pass
        print(f"FAIL data-check exception {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--data-check", action="store_true", default=False)
    a = ap.parse_args()
    plan_path = pathlib.Path(a.plan).resolve()
    plan = json.loads(plan_path.read_text())
    for k in ["status", "repo_root", "bare_path", "guard_path", "guard_sha256", "guard_bytes",
              "snapshot", "approval_head", "reviewed", "source_retention_head",
              "source_manifest", "source_manifest_sha256", "source_manifest_bytes",
              "old_source_manifest", "old_source_manifest_sha256", "old_source_manifest_bytes",
              "gitonly_rel", "gitonly_sha256", "gitonly_bytes", "source_tool_pins",
              "sp_validator_pre_inventory", "starting_inventory_additions",
              "expected_start_count", "expected_start_inventory_sha256", "expected_post_counts",
              "data_check_dir", "editions"]:
        if k not in plan:
            print(f"plan missing {k} STOP", file=sys.stderr)
            sys.exit(2)
    if str(plan.get("status", "")).startswith("TEMPLATE") or _has_placeholder(plan):
        print("plan TEMPLATE/TBD placeholders unbound STOP", file=sys.stderr)
        sys.exit(2)
    if not isinstance(plan["editions"], list) or [e.get("issue_id") for e in plan["editions"]] != ["2026-W34", "SP-efficient-llm-2026"]:
        print("plan editions must be exact W34 then SP STOP", file=sys.stderr)
        sys.exit(2)
    repo_root = pathlib.Path(plan["repo_root"])
    bare_path = pathlib.Path(plan["bare_path"])
    if not repo_root.is_absolute() or not bare_path.is_absolute():
        print("repo/bare must be absolute STOP", file=sys.stderr)
        sys.exit(2)
    plan["_plan_path"] = str(plan_path)
    cfg_path = repo_root / "config/survey-production-v2.json"
    try:
        cfg = _strict_load(cfg_path, "config")
    except Exception as exc:
        print(f"config unreadable STOP: {exc}", file=sys.stderr)
        sys.exit(2)
    _verify_source_tools(plan, repo_root)
    expected_start, expected_start_sha = _load_expected_start_inventory(plan)
    if len(expected_start) != plan["expected_start_count"]:
        print("expected_start_count mismatch STOP", file=sys.stderr)
        sys.exit(2)
    for ed in plan["editions"]:
        if not isinstance(ed, dict):
            print("edition shape invalid STOP", file=sys.stderr)
            sys.exit(2)
        for k in ["issue_id", "state_rel", "pre_state_sha256", "pre_state_bytes",
                  "report_rel", "report_sha256", "report_bytes", "checkpoint_rel",
                  "reviews_rel", "reviews_sha256", "reviews_bytes", "reviews_phys",
                  "summary", "raw_root", "artifact_map", "expected_post_count", "evidence_sources"]:
            if k not in ed:
                print(f"edition missing {k} STOP", file=sys.stderr)
                sys.exit(2)
        if plan["expected_post_counts"].get(ed["issue_id"]) != ed["expected_post_count"]:
            print("expected_post_count mismatch STOP", file=sys.stderr)
            sys.exit(2)
        if os.path.lexists(pathlib.Path(ed["raw_root"])):
            print(f"raw root exists pre STOP {ed['raw_root']}", file=sys.stderr)
            sys.exit(2)
    env = scrub(repo_root)
    if a.data_check:
        _data_check(plan, plan_path, cfg, repo_root, bare_path, env, expected_start, expected_start_sha)
        return
    post1 = None
    for idx, ed in enumerate(plan["editions"]):
        expected_pre = expected_start if idx == 0 else post1
        if expected_pre is None:
            print("missing prior post inventory STOP", file=sys.stderr)
            sys.exit(2)
        pre = _prevalidate_edition(plan, ed, cfg, repo_root, expected_pre, data_check=False)
        post = _run_edition(plan, ed, cfg, repo_root, bare_path, env, pre)
        if idx == 0:
            if len(post) != plan["expected_post_counts"]["2026-W34"]:
                print("W34 post inventory count mismatch STOP", file=sys.stderr)
                sys.exit(8)
            post1 = post
        else:
            if len(post) != plan["expected_post_counts"]["SP-efficient-llm-2026"]:
                print("SP post inventory count mismatch STOP", file=sys.stderr)
                sys.exit(8)
            if post1 is None or pre["pre_inv"] != post1:
                print("SP starting inventory != W34 post inventory STOP", file=sys.stderr)
                sys.exit(8)
    print(json.dumps({"ADVANCE_OBSERVER_PASS": True, "order": ["2026-W34", "SP-efficient-llm-2026"],
                      "starting_inventory_count": len(expected_start),
                      "final_inventory_count": len(post)}))

if __name__ == "__main__":
    main()
