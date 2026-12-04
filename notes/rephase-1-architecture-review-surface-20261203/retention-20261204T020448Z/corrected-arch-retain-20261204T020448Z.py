#!/usr/bin/env python3
"""Corrected one-shot retention of existing scoped snapshot 2454... (root §12).
Preserves original script/raw; B09 uses structured batch-check unpeeled OID, rc0 + '<OID> missing'.
NO commit/amend/reset/rename-enabled diff. Only 2 branches + origin URL + ONE atomic push + verify.
Tool deviation: apply_patch unavailable, used edit/write only (disclosed).
Raw: packet-only under retention-20261204T020448Z/raw-retain-<UTC>/ (preferred for retrieval).
Env scrubbed, literal-pathspecs global, status --no-renames, cached raw. STOP on any unexpected failure, no retry.
"""
import os, sys, json, subprocess, time, datetime, pathlib, hashlib, signal

ROOT = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
RUNTIME = ROOT / ".rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z"
CAND = RUNTIME / "candidate-work"
CAND_GIT = CAND / ".git"
BARE = RUNTIME / "review-origin.git"
INDEP = ROOT / "notes/rephase-1-architecture-review-surface-20261203/independent-snapshot-resolution-20261204T015235Z/independent-snapshot-resolution-machine.json"
PACKET = ROOT / "notes/rephase-1-architecture-review-surface-20261203/retention-20261204T020448Z"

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

ENV = scrub_env()
RUN_UTC = utc_now()
RAW = PACKET / f"raw-retain-{RUN_UTC}"
if RAW.exists():
    print(f"RAW exists STOP: {RAW}", file=sys.stderr); sys.exit(2)
RAW.mkdir(parents=True, exist_ok=False)
marker = RAW / "exclusive-marker.txt"
marker.write_text(f"retain-corrected {RUN_UTC} pid={os.getpid()}\n")

def save_text(p, data, binary=False):
    if binary:
        pathlib.Path(p).write_bytes(data)
    else:
        pathlib.Path(p).write_text(data)

def run_git(name, argv, cwd, deadline, expect_exit=0):
    start_utc = utc_now(); t0 = time.monotonic()
    save_text(RAW / f"{name}-argv.json", json.dumps(argv, indent=2) + "\n")
    save_text(RAW / f"{name}-cwd.txt", str(cwd) + "\n")
    save_text(RAW / f"{name}-UTC-start.txt", start_utc + "\n")
    save_text(RAW / f"{name}-deadline-sec.txt", str(deadline) + "\n")
    proc = subprocess.Popen(argv, cwd=str(cwd), env=ENV, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    save_text(RAW / f"{name}-pid.txt", str(proc.pid) + "\n")
    try:
        out, err = proc.communicate(timeout=deadline)
        ec = proc.returncode
    except subprocess.TimeoutExpired:
        try: os.killpg(proc.pid, signal.SIGTERM)
        except: pass
        try:
            out, err = proc.communicate(timeout=5); ec = proc.returncode
        except subprocess.TimeoutExpired:
            try: os.killpg(proc.pid, signal.SIGKILL)
            except: pass
            out, err = proc.communicate(); ec = proc.returncode
        end_utc = utc_now(); wall = time.monotonic() - t0
        save_text(RAW / f"{name}-stdout.bin", out or b"", binary=True)
        save_text(RAW / f"{name}-stderr.bin", (err or b"") + b"\nTIMEOUT\n", binary=True)
        save_text(RAW / f"{name}-exit.txt", str(ec) + "\n")
        save_text(RAW / f"{name}-UTC-end.txt", end_utc + "\n")
        save_text(RAW / f"{name}-wall-sec.txt", f"{wall:.3f}\n")
        save_text(RAW / f"{name}-meta.json", json.dumps({"name": name, "argv": argv, "cwd": str(cwd), "deadline_sec": deadline, "pid": proc.pid, "exit": ec, "timeout": True}, indent=2) + "\n")
        print(f"TIMEOUT {name} STOP", file=sys.stderr); sys.exit(3)
    end_utc = utc_now(); wall = time.monotonic() - t0
    save_text(RAW / f"{name}-stdout.bin", out or b"", binary=True)
    save_text(RAW / f"{name}-stderr.bin", err or b"", binary=True)
    save_text(RAW / f"{name}-exit.txt", str(ec) + "\n")
    save_text(RAW / f"{name}-UTC-end.txt", end_utc + "\n")
    save_text(RAW / f"{name}-wall-sec.txt", f"{wall:.3f}\n")
    save_text(RAW / f"{name}-meta.json", json.dumps({"name": name, "argv": argv, "cwd": str(cwd), "deadline_sec": deadline, "pid": proc.pid, "exit": ec, "start_utc": start_utc, "end_utc": end_utc, "wall_sec": wall}, indent=2) + "\n")
    if ec != expect_exit:
        print(f"FAIL {name}: exit {ec} != {expect_exit} STOP", file=sys.stderr)
        try: print((err or b"")[:2000].decode(errors="replace"), file=sys.stderr)
        except: pass
        sys.exit(4)
    return out, err, ec

def run_batchcheck_stdin(name, argv, cwd, stdin_bytes, deadline, expect_exit=0):
    start_utc = utc_now(); t0 = time.monotonic()
    save_text(RAW / f"{name}-argv.json", json.dumps(argv, indent=2) + "\n")
    save_text(RAW / f"{name}-cwd.txt", str(cwd) + "\n")
    save_text(RAW / f"{name}-UTC-start.txt", start_utc + "\n")
    save_text(RAW / f"{name}-deadline-sec.txt", str(deadline) + "\n")
    save_text(RAW / f"{name}-stdin.bin", stdin_bytes, binary=True)
    proc = subprocess.Popen(argv, cwd=str(cwd), env=ENV, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    save_text(RAW / f"{name}-pid.txt", str(proc.pid) + "\n")
    try:
        out, err = proc.communicate(input=stdin_bytes, timeout=deadline)
        ec = proc.returncode
    except subprocess.TimeoutExpired:
        try: os.killpg(proc.pid, signal.SIGTERM)
        except: pass
        try: out, err = proc.communicate(timeout=5); ec = proc.returncode
        except subprocess.TimeoutExpired:
            try: os.killpg(proc.pid, signal.SIGKILL)
            except: pass
            out, err = proc.communicate(); ec = proc.returncode
        end_utc = utc_now(); wall = time.monotonic() - t0
        save_text(RAW / f"{name}-stdout.bin", out or b"", binary=True)
        save_text(RAW / f"{name}-stderr.bin", (err or b"") + b"\nTIMEOUT\n", binary=True)
        save_text(RAW / f"{name}-exit.txt", str(ec) + "\n")
        save_text(RAW / f"{name}-UTC-end.txt", end_utc + "\n")
        save_text(RAW / f"{name}-wall-sec.txt", f"{wall:.3f}\n")
        print(f"TIMEOUT {name} STOP", file=sys.stderr); sys.exit(3)
    end_utc = utc_now(); wall = time.monotonic() - t0
    save_text(RAW / f"{name}-stdout.bin", out or b"", binary=True)
    save_text(RAW / f"{name}-stderr.bin", err or b"", binary=True)
    save_text(RAW / f"{name}-exit.txt", str(ec) + "\n")
    save_text(RAW / f"{name}-UTC-end.txt", end_utc + "\n")
    save_text(RAW / f"{name}-wall-sec.txt", f"{wall:.3f}\n")
    save_text(RAW / f"{name}-meta.json", json.dumps({"name": name, "argv": argv, "cwd": str(cwd), "deadline_sec": deadline, "pid": proc.pid, "exit": ec, "start_utc": start_utc, "end_utc": end_utc, "wall_sec": wall}, indent=2) + "\n")
    if ec != expect_exit:
        print(f"FAIL {name}: exit {ec} != {expect_exit} STOP", file=sys.stderr); sys.exit(4)
    return out, err, ec

def main():
    indep = json.loads(pathlib.Path(INDEP).read_text())
    exp_head = indep["boundaries"]["cand_HEAD"]
    exp_tree = indep["commit"]["tree"]
    exp_parent = indep["commit"]["parent"]
    exp_tree_total = indep["counts"]["tree_total"]
    exp_distinct = indep["batchcheck"]["distinct"]
    exp_states = {t["path"]: t for t in indep["states"]["targets"]}
    save_text(RAW / "mechanical-expected.json", json.dumps({"head": exp_head, "tree": exp_tree, "parent": exp_parent, "tree_total": exp_tree_total, "distinct": exp_distinct, "indep_packet": str(INDEP)}, indent=2) + "\n")
    save_text(RAW / "script-path.txt", str(pathlib.Path(__file__).resolve()) + "\n")
    pre = {}
    pre["cand_git_is_dir"] = CAND_GIT.is_dir() and not CAND_GIT.is_symlink()
    pre["bare_is_dir"] = BARE.is_dir() and not BARE.is_symlink()
    pre["no_cand_alternates"] = not (CAND_GIT / "objects/info/alternates").exists()
    pre["no_bare_alternates"] = not (BARE / "objects/info/alternates").exists()
    pre["no_cand_commondir"] = not (CAND_GIT / "commondir").exists()
    pre["run_utc"] = RUN_UTC
    save_text(RAW / "preflight.json", json.dumps(pre, indent=2) + "\n")
    if not (pre["cand_git_is_dir"] and pre["bare_is_dir"] and pre["no_cand_alternates"] and pre["no_bare_alternates"]):
        print("preflight FAIL STOP", file=sys.stderr); sys.exit(5)
    BARE_ABS = str(BARE.resolve())
    save_text(RAW / "bare-abs.txt", BARE_ABS + "\n")
    G = lambda *a: ["git", f"--git-dir={CAND_GIT}", f"--work-tree={CAND}", "--literal-pathspecs"] + list(a)
    GB = lambda *a: ["git", f"--git-dir={BARE}", "--literal-pathspecs"] + list(a)

    out, _, _ = run_git("B00-rev-parse-HEAD", G("rev-parse", "--verify", "HEAD"), CAND, 60)
    head = out.decode().strip()
    if head != exp_head:
        print(f"HEAD mismatch {head} != {exp_head} STOP", file=sys.stderr); sys.exit(6)
    out, _, _ = run_git("B01-rev-parse-tree", G("rev-parse", "--verify", "HEAD^{tree}"), CAND, 60)
    if out.decode().strip() != exp_tree:
        print("tree mismatch STOP", file=sys.stderr); sys.exit(6)
    out, _, _ = run_git("B02-catfile-HEAD", G("cat-file", "-p", "HEAD"), CAND, 60)
    body = out.decode()
    if f"tree {exp_tree}" not in body or f"parent {exp_parent}" not in body:
        print("catfile parent/tree mismatch STOP", file=sys.stderr); sys.exit(6)
    out, _, _ = run_git("B03-cand-showref", G("show-ref"), CAND, 60)
    cand_ref_txt = out.decode()
    save_text(RAW / "B03-cand-showref.txt", cand_ref_txt)
    if "weekly/2026-W34-v2-work" in cand_ref_txt or "special/efficient-llm-2026-work" in cand_ref_txt:
        print("profile branch already present in candidate STOP", file=sys.stderr); sys.exit(6)
    if "codex/rephase-candidate-recovery" not in cand_ref_txt:
        print("b40 missing in candidate STOP", file=sys.stderr); sys.exit(6)
    out, _, _ = run_git("B04-bare-showref", GB("show-ref"), ROOT, 60)
    bare_ref_txt = out.decode()
    save_text(RAW / "B04-bare-showref.txt", bare_ref_txt)
    if "weekly/2026-W34-v2-work" in bare_ref_txt or "special/efficient-llm-2026-work" in bare_ref_txt:
        print("profile branch already present in bare STOP", file=sys.stderr); sys.exit(6)
    if "codex/rephase-candidate-recovery" not in bare_ref_txt or "refs/heads/retained-source/deaa" not in bare_ref_txt:
        print("old bare refs missing STOP", file=sys.stderr); sys.exit(6)
    out, _, _ = run_git("B04b-bare-rev-retained", GB("rev-parse", "--verify", "refs/heads/retained-source/deaa"), ROOT, 60)
    if out.decode().strip() != exp_parent:
        print("retained-source mismatch STOP", file=sys.stderr); sys.exit(6)
    out, _, _ = run_git("B05-cand-config", G("config", "--local", "--list"), CAND, 60)
    if "https://invalid.invalid/inert.git" not in out.decode():
        print("candidate origin not inert before STOP", file=sys.stderr); sys.exit(6)
    out, _, _ = run_git("B06-bare-config", GB("config", "--local", "--list"), ROOT, 60)
    out, err, _ = run_git("B07-status-norenames-before", G("status", "--porcelain", "--no-renames"), CAND, 120)
    if out != b"" or err != b"":
        print("status before not clean STOP", file=sys.stderr); sys.exit(6)
    out, err, _ = run_git("B08-diffindex-cached", G("diff-index", "--cached", "HEAD", "--"), CAND, 120)
    if out != b"" or err != b"":
        print("diff-index cached not empty STOP", file=sys.stderr); sys.exit(6)
    # B09 corrected: structured batch-check unpeeled OID, rc0 + literal '<OID> missing', no broad nonzero tolerance
    stdin_oid = (exp_head + "\n").encode()
    out, err, _ = run_batchcheck_stdin("B09-bare-batchcheck-absent", ["git", f"--git-dir={BARE}", "--literal-pathspecs", "cat-file", "--batch-check"], ROOT, stdin_oid, 60, expect_exit=0)
    expected_missing = f"{exp_head} missing\n".encode()
    if out != expected_missing or err != b"":
        print(f"B09 absence proof mismatch STOP got stdout={out!r} stderr={err!r}", file=sys.stderr); sys.exit(6)
    # 8 state blobs via git show (committed bytes must match mechanical pins)
    for i, (rel, t) in enumerate(sorted(exp_states.items())):
        out, _, _ = run_git(f"B10-state-{i:02d}", G("show", f"{exp_head}:{rel}"), CAND, 120)
        got_sha = hashlib.sha256(out).hexdigest()
        if got_sha != t["exp_sha"] or len(out) != t["exp_bytes"]:
            print(f"state mismatch {rel} STOP", file=sys.stderr); sys.exit(6)
        save_text(RAW / f"B10-state-{i:02d}-path.txt", rel + "\n")

    # MUTATE: only authorized branches + origin URL + one push
    run_git("M20-branch-weekly", G("branch", "weekly/2026-W34-v2-work", exp_head), CAND, 60)
    run_git("M21-branch-sp", G("branch", "special/efficient-llm-2026-work", exp_head), CAND, 60)
    run_git("M22-config-origin", G("config", "remote.origin.url", BARE_ABS), CAND, 60)
    out, _, _ = run_git("M23-config-verify", G("config", "--local", "--list"), CAND, 60)
    if BARE_ABS not in out.decode():
        print("origin URL not set STOP", file=sys.stderr); sys.exit(7)
    run_git("M24-push-atomic", G("push", "--atomic", "origin", "refs/heads/weekly/2026-W34-v2-work:refs/heads/weekly/2026-W34-v2-work", "refs/heads/special/efficient-llm-2026-work:refs/heads/special/efficient-llm-2026-work"), CAND, 300)

    # AFTER verify
    out, _, _ = run_git("A30-cand-showref", G("show-ref"), CAND, 60)
    save_text(RAW / "A30-cand-showref.txt", out.decode())
    for br in ["refs/heads/weekly/2026-W34-v2-work", "refs/heads/special/efficient-llm-2026-work"]:
        out2, _, _ = run_git(f"A33-revparse-{br.split('/')[-1]}", G("rev-parse", "--verify", br), CAND, 60)
        if out2.decode().strip() != exp_head:
            print(f"candidate {br} mismatch STOP", file=sys.stderr); sys.exit(8)
    out, _, _ = run_git("A30b-cand-showref-tracking", G("show-ref"), CAND, 60)
    tracking_txt = out.decode()
    has_w34 = "refs/remotes/origin/weekly/2026-W34-v2-work" in tracking_txt
    has_sp = "refs/remotes/origin/special/efficient-llm-2026-work" in tracking_txt
    save_text(RAW / "A30b-tracking-presence.json", json.dumps({"w34": has_w34, "sp": has_sp, "note": "push does not auto-create fetch tracking; absence expected, not fabricated"}, indent=2) + "\n")
    if has_w34:
        out2, _, _ = run_git("A33t-tracking-w34", G("rev-parse", "--verify", "refs/remotes/origin/weekly/2026-W34-v2-work"), CAND, 60)
        if out2.decode().strip() != exp_head:
            print("tracking w34 mismatch STOP", file=sys.stderr); sys.exit(8)
    if has_sp:
        out2, _, _ = run_git("A33t-tracking-sp", G("rev-parse", "--verify", "refs/remotes/origin/special/efficient-llm-2026-work"), CAND, 60)
        if out2.decode().strip() != exp_head:
            print("tracking sp mismatch STOP", file=sys.stderr); sys.exit(8)
    out, _, _ = run_git("A31-bare-showref", GB("show-ref"), ROOT, 60)
    save_text(RAW / "A31-bare-showref.txt", out.decode())
    for br in ["refs/heads/weekly/2026-W34-v2-work", "refs/heads/special/efficient-llm-2026-work"]:
        out2, _, _ = run_git(f"A31b-bare-revparse-{br.split('/')[-1]}", GB("rev-parse", "--verify", br), ROOT, 60)
        if out2.decode().strip() != exp_head:
            print(f"bare {br} mismatch STOP", file=sys.stderr); sys.exit(8)
    out2, _, _ = run_git("A31c-bare-retained", GB("rev-parse", "--verify", "refs/heads/retained-source/deaa"), ROOT, 60)
    if out2.decode().strip() != exp_parent:
        print("retained changed STOP", file=sys.stderr); sys.exit(8)
    out, _, _ = run_git("A40-HEAD-still", G("rev-parse", "--verify", "HEAD"), CAND, 60)
    if out.decode().strip() != exp_head:
        print("HEAD moved STOP", file=sys.stderr); sys.exit(8)
    out, err, _ = run_git("A41-status-after", G("status", "--porcelain", "--no-renames"), CAND, 120)
    if out != b"" or err != b"":
        print("status after not clean STOP", file=sys.stderr); sys.exit(8)
    out, err, _ = run_git("A42-diffindex-after", G("diff-index", "--cached", "HEAD", "--"), CAND, 120)
    if out != b"" or err != b"":
        print("diffindex after not empty STOP", file=sys.stderr); sys.exit(8)
    out_c, _, _ = run_git("A35-lstree-cand", G("ls-tree", "-r", exp_head), CAND, 300)
    cand_lines = out_c.decode().strip().split("\n")
    if len(cand_lines) != exp_tree_total:
        print(f"cand lstree {len(cand_lines)} != {exp_tree_total} STOP", file=sys.stderr); sys.exit(8)
    def oids_from_lstree(data: bytes):
        oids = []
        for line in data.decode().splitlines():
            try:
                meta, _p = line.split("\t", 1)
                oids.append(meta.split()[2])
            except: continue
        return oids
    cand_oids = oids_from_lstree(out_c)
    save_text(RAW / "A35-lstree-cand-count.txt", str(len(cand_lines)) + "\n")
    out_b, _, _ = run_git("A36-lstree-bare", GB("ls-tree", "-r", exp_head), ROOT, 300)
    if out_b != out_c:
        print("ls-tree cand vs bare differ STOP", file=sys.stderr); sys.exit(8)
    if len(out_b.decode().strip().split("\n")) != exp_tree_total:
        print("bare lstree count mismatch STOP", file=sys.stderr); sys.exit(8)
    bare_oids = oids_from_lstree(out_b)
    if set(cand_oids) != set(bare_oids):
        print("oid sets differ STOP", file=sys.stderr); sys.exit(8)
    def batch_check(name, base_argv, oids, deadline):
        start_utc = utc_now(); t0 = time.monotonic()
        inp = ("\n".join(oids) + "\n").encode()
        save_text(RAW / f"{name}-argv.json", json.dumps(base_argv + ["cat-file", "--batch-check"], indent=2) + "\n")
        save_text(RAW / f"{name}-UTC-start.txt", start_utc + "\n")
        save_text(RAW / f"{name}-deadline-sec.txt", str(deadline) + "\n")
        cwd_p = CAND if "cand" in name.lower() else ROOT
        save_text(RAW / f"{name}-cwd.txt", str(cwd_p) + "\n")
        proc = subprocess.Popen(base_argv + ["cat-file", "--batch-check"], cwd=str(cwd_p), env=ENV, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
        save_text(RAW / f"{name}-pid.txt", str(proc.pid) + "\n")
        try:
            outb, errb = proc.communicate(input=inp, timeout=deadline); ec = proc.returncode
        except subprocess.TimeoutExpired:
            try: os.killpg(proc.pid, signal.SIGTERM)
            except: pass
            try: outb, errb = proc.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                try: os.killpg(proc.pid, signal.SIGKILL)
                except: pass
                outb, errb = proc.communicate()
            ec = proc.returncode
            end_utc = utc_now(); wall = time.monotonic() - t0
            save_text(RAW / f"{name}-stdout.bin", outb or b"", binary=True)
            save_text(RAW / f"{name}-stderr.bin", (errb or b"") + b"\nTIMEOUT\n", binary=True)
            save_text(RAW / f"{name}-exit.txt", str(ec) + "\n")
            save_text(RAW / f"{name}-UTC-end.txt", end_utc + "\n")
            save_text(RAW / f"{name}-wall-sec.txt", f"{wall:.3f}\n")
            print(f"TIMEOUT {name} STOP", file=sys.stderr); sys.exit(9)
        end_utc = utc_now(); wall = time.monotonic() - t0
        save_text(RAW / f"{name}-stdout.bin", outb or b"", binary=True)
        save_text(RAW / f"{name}-stderr.bin", errb or b"", binary=True)
        save_text(RAW / f"{name}-exit.txt", str(ec) + "\n")
        save_text(RAW / f"{name}-UTC-end.txt", end_utc + "\n")
        save_text(RAW / f"{name}-wall-sec.txt", f"{wall:.3f}\n")
        save_text(RAW / f"{name}-meta.json", json.dumps({"cwd": str(cwd_p), "pid": proc.pid, "exit": ec, "wall_sec": wall}, indent=2) + "\n")
        if ec != 0:
            print(f"FAIL {name} exit {ec} STOP", file=sys.stderr); sys.exit(9)
        txt = outb.decode(errors="replace")
        missing = [l for l in txt.splitlines() if " missing" in l]
        if missing:
            print(f"{name} missing {len(missing)} STOP", file=sys.stderr); sys.exit(9)
        if len(set(oids)) != exp_distinct:
            print(f"{name} distinct mismatch STOP", file=sys.stderr); sys.exit(9)
        save_text(RAW / f"{name}-summary.json", json.dumps({"checked": len(oids), "distinct": len(set(oids)), "missing": 0}, indent=2) + "\n")
    batch_check("A37-batchcheck-cand", ["git", f"--git-dir={CAND_GIT}", f"--work-tree={CAND}", "--literal-pathspecs"], cand_oids, 300)
    batch_check("A38-batchcheck-bare", ["git", f"--git-dir={BARE}", "--literal-pathspecs"], bare_oids, 300)
    summ = {"head": exp_head, "tree": exp_tree, "parent": exp_parent, "tree_total": exp_tree_total, "distinct": exp_distinct, "bare_abs": BARE_ABS, "run_utc": RUN_UTC, "raw": str(RAW), "branches": ["weekly/2026-W34-v2-work", "special/efficient-llm-2026-work"], "push": "atomic 2 refspecs OK", "tracking": {"w34": has_w34, "sp": has_sp}}
    save_text(RAW / "summary.json", json.dumps(summ, indent=2) + "\n")
    print(json.dumps(summ, indent=2))
    print(f"RAW={RAW}")

if __name__ == "__main__":
    main()
