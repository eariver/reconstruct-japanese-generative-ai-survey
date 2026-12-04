#!/usr/bin/env python3
"""Retain existing scoped snapshot 2454... by normal local branch+push only.
NO commit/amend/reset/repeat rename-enabled diff. Read-only recheck + 2 branches + origin URL + ONE atomic push + verify.
Tool deviation: apply_patch unavailable, used edit/write only (disclosed).
Scratch: /tmp/opencode only for this script; raw under authorized operation-retention.
Env: scrub GIT_*, GIT_NO_LAZY_FETCH=1, GIT_OPTIONAL_LOCKS=0, GIT_CONFIG_NOSYSTEM=1, GIT_CONFIG_GLOBAL=/dev/null.
Git: --literal-pathspecs global where used; status --no-renames; cached raw; no rename-enabled diff/status.
STOP on any failure including wrapper/preflight; no retry/new wrapper locally.
"""
import os, sys, json, subprocess, time, datetime, pathlib, hashlib, signal

ROOT = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
RUNTIME = ROOT / ".rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z"
CAND = RUNTIME / "candidate-work"
CAND_GIT = CAND / ".git"
BARE = RUNTIME / "review-origin.git"
INDEP = ROOT / "notes/rephase-1-architecture-review-surface-20261203/independent-snapshot-resolution-20261204T015235Z/independent-snapshot-resolution-machine.json"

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

# UTC for this run (unique NEW)
RUN_UTC = utc_now()
RAW = RUNTIME / "operation-retention" / f"retain-snapshot-{RUN_UTC}"
if RAW.exists():
    print(f"RAW exists, STOP (must be unique NEW): {RAW}", file=sys.stderr)
    sys.exit(2)
RAW.mkdir(parents=True, exist_ok=False)
# exclusive marker
marker = RAW / "exclusive-marker.txt"
if marker.exists():
    print("marker exists STOP", file=sys.stderr); sys.exit(2)
marker.write_text(f"retain-snapshot {RUN_UTC} pid={os.getpid()}\n")

def save_text(p, data, binary=False):
    if binary:
        pathlib.Path(p).write_bytes(data)
    else:
        pathlib.Path(p).write_text(data)

def run_git(name, argv, cwd, deadline, expect_exit=0):
    """argv includes 'git' as first element; cwd Path; saves raw; STOP on unexpected exit/timeout."""
    start_utc = utc_now()
    t0 = time.monotonic()
    # record argv/cwd/pid placeholder (pid after spawn)
    meta = {"name": name, "argv": argv, "cwd": str(cwd), "deadline_sec": deadline, "start_utc": start_utc}
    save_text(RAW / f"{name}-argv.json", json.dumps(argv, indent=2) + "\n")
    save_text(RAW / f"{name}-cwd.txt", str(cwd) + "\n")
    save_text(RAW / f"{name}-UTC-start.txt", start_utc + "\n")
    save_text(RAW / f"{name}-deadline-sec.txt", str(deadline) + "\n")
    # spawn with new session (owned)
    proc = subprocess.Popen(argv, cwd=str(cwd), env=ENV, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    save_text(RAW / f"{name}-pid.txt", str(proc.pid) + "\n")
    meta["pid"] = proc.pid
    try:
        out, err = proc.communicate(timeout=deadline)
        exit_code = proc.returncode
    except subprocess.TimeoutExpired:
        # TERM owned group, wait 5, KILL, reap
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except Exception:
            pass
        try:
            out, err = proc.communicate(timeout=5)
            exit_code = proc.returncode
            timed_out = True
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except Exception:
                pass
            out, err = proc.communicate()
            exit_code = proc.returncode
            timed_out = True
        end_utc = utc_now()
        wall = time.monotonic() - t0
        save_text(RAW / f"{name}-stdout.bin", out or b"", binary=True)
        save_text(RAW / f"{name}-stderr.bin", (err or b"") + f"\nTIMEOUT after {deadline}s\n".encode(), binary=True)
        save_text(RAW / f"{name}-exit.txt", str(exit_code) + "\n")
        save_text(RAW / f"{name}-UTC-end.txt", end_utc + "\n")
        save_text(RAW / f"{name}-wall-sec.txt", f"{wall:.3f}\n")
        meta.update({"end_utc": end_utc, "wall_sec": wall, "exit": exit_code, "timeout": True})
        save_text(RAW / f"{name}-meta.json", json.dumps(meta, indent=2) + "\n")
        print(f"TIMEOUT {name} STOP", file=sys.stderr)
        sys.exit(3)
    end_utc = utc_now()
    wall = time.monotonic() - t0
    save_text(RAW / f"{name}-stdout.bin", out or b"", binary=True)
    save_text(RAW / f"{name}-stderr.bin", err or b"", binary=True)
    save_text(RAW / f"{name}-exit.txt", str(exit_code) + "\n")
    save_text(RAW / f"{name}-UTC-end.txt", end_utc + "\n")
    save_text(RAW / f"{name}-wall-sec.txt", f"{wall:.3f}\n")
    meta.update({"end_utc": end_utc, "wall_sec": wall, "exit": exit_code})
    save_text(RAW / f"{name}-meta.json", json.dumps(meta, indent=2) + "\n")
    if exit_code != expect_exit:
        print(f"FAIL {name}: exit {exit_code} != expected {expect_exit}, STOP. cwd={cwd} argv={argv}", file=sys.stderr)
        # print stderr tail for diagnosis (not retry)
        try:
            print((err or b"")[:2000].decode(errors="replace"), file=sys.stderr)
        except Exception:
            pass
        sys.exit(4)
    return out, err, exit_code

def main():
    # load mechanical expected (no hand constants)
    indep = json.loads(pathlib.Path(INDEP).read_text())
    exp_head = indep["boundaries"]["cand_HEAD"]
    exp_tree = indep["commit"]["tree"]
    exp_parent = indep["commit"]["parent"]
    exp_tree_total = indep["counts"]["tree_total"]
    exp_distinct = indep["batchcheck"]["distinct"]
    exp_states = {t["path"]: t for t in indep["states"]["targets"]}
    exp_bare_refs = indep["bare"]["bare_refs"]
    # save expected copy
    save_text(RAW / "mechanical-expected.json", json.dumps({"head": exp_head, "tree": exp_tree, "parent": exp_parent, "tree_total": exp_tree_total, "distinct": exp_distinct, "indep_packet": str(INDEP)}, indent=2) + "\n")
    save_text(RAW / "script-path.txt", str(pathlib.Path(__file__).resolve()) + "\n")
    # preflight (python, no git mutation)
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

    # BEFORE rechecks
    out, _, _ = run_git("B00-rev-parse-HEAD", G("rev-parse", "--verify", "HEAD"), CAND, 60)
    head = out.decode().strip()
    if head != exp_head:
        print(f"HEAD mismatch {head} != {exp_head} STOP", file=sys.stderr); sys.exit(6)
    out, _, _ = run_git("B01-rev-parse-tree", G("rev-parse", "--verify", "HEAD^{tree}"), CAND, 60)
    tree = out.decode().strip()
    if tree != exp_tree:
        print(f"tree mismatch {tree} != {exp_tree} STOP", file=sys.stderr); sys.exit(6)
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
    # retained-source must still be deaa's parent? Actually retained-source/deaa -> deaa SHA
    out, _, _ = run_git("B04b-bare-rev-retained", GB("rev-parse", "--verify", "refs/heads/retained-source/deaa"), ROOT, 60)
    if out.decode().strip() != exp_parent:
        print(f"retained-source mismatch {out.decode().strip()} != {exp_parent} STOP", file=sys.stderr); sys.exit(6)
    out, _, _ = run_git("B05-cand-config", G("config", "--local", "--list"), CAND, 60)
    cfg_txt = out.decode()
    if "https://invalid.invalid/inert.git" not in cfg_txt:
        print("candidate origin not inert before STOP", file=sys.stderr); sys.exit(6)
    out, _, _ = run_git("B06-bare-config", GB("config", "--local", "--list"), ROOT, 60)
    # status norenames before (must be clean)
    out, err, _ = run_git("B07-status-norenames-before", G("status", "--porcelain", "--no-renames"), CAND, 120)
    if out != b"" or err != b"":
        print(f"status before not clean STOP stdout={len(out)} stderr={len(err)}", file=sys.stderr); sys.exit(6)
    # diff-index cached (index matches tree)
    out, err, _ = run_git("B08-diffindex-cached", G("diff-index", "--cached", "HEAD", "--"), CAND, 120)
    if out != b"" or err != b"":
        print("diff-index cached not empty STOP", file=sys.stderr); sys.exit(6)
    # snapshot absent in bare (expect exit 1)
    run_git("B09-bare-catfile-absent", GB("cat-file", "-e", f"{exp_head}^{{commit}}"), ROOT, 60, expect_exit=1)
    # 8 state blobs via git show (committed bytes must match mechanical pins)
    for i, (rel, t) in enumerate(sorted(exp_states.items())):
        out, _, _ = run_git(f"B10-state-{i:02d}", G("show", f"{exp_head}:{rel}"), CAND, 120)
        got_sha = hashlib.sha256(out).hexdigest()
        if got_sha != t["exp_sha"] or len(out) != t["exp_bytes"]:
            print(f"state mismatch {rel} got {got_sha}/{len(out)} exp {t['exp_sha']}/{t['exp_bytes']} STOP", file=sys.stderr); sys.exit(6)
        save_text(RAW / f"B10-state-{i:02d}-path.txt", rel + "\n")

    # MUTATE: only authorized branches + origin URL + one push
    run_git("M20-branch-weekly", G("branch", "weekly/2026-W34-v2-work", exp_head), CAND, 60)
    run_git("M21-branch-sp", G("branch", "special/efficient-llm-2026-work", exp_head), CAND, 60)
    run_git("M22-config-origin", G("config", "remote.origin.url", BARE_ABS), CAND, 60)
    out, _, _ = run_git("M23-config-verify", G("config", "--local", "--list"), CAND, 60)
    if BARE_ABS not in out.decode():
        print("origin URL not set STOP", file=sys.stderr); sys.exit(7)
    # ONE atomic push
    run_git("M24-push-atomic", G("push", "--atomic", "origin", "refs/heads/weekly/2026-W34-v2-work:refs/heads/weekly/2026-W34-v2-work", "refs/heads/special/efficient-llm-2026-work:refs/heads/special/efficient-llm-2026-work"), CAND, 300)

    # AFTER verify
    out, _, _ = run_git("A30-cand-showref", G("show-ref"), CAND, 60)
    cand_after = out.decode()
    save_text(RAW / "A30-cand-showref.txt", cand_after)
    for br in ["refs/heads/weekly/2026-W34-v2-work", "refs/heads/special/efficient-llm-2026-work"]:
        out2, _, _ = run_git(f"A33-revparse-{br.split('/')[-1]}", G("rev-parse", "--verify", br), CAND, 60)
        if out2.decode().strip() != exp_head:
            print(f"candidate {br} != {exp_head} STOP", file=sys.stderr); sys.exit(8)
    # tracking refs: record only, do NOT fabricate; if present must equal, if absent record absent (git push does not create them)
    out, _, _ = run_git("A30b-cand-showref-tracking", G("show-ref"), CAND, 60)
    tracking_txt = out.decode()
    has_tracking_w34 = "refs/remotes/origin/weekly/2026-W34-v2-work" in tracking_txt
    has_tracking_sp = "refs/remotes/origin/special/efficient-llm-2026-work" in tracking_txt
    save_text(RAW / "A30b-tracking-presence.json", json.dumps({"w34": has_tracking_w34, "sp": has_tracking_sp, "note": "push does not auto-create fetch tracking; absence is expected git behavior, not fabricated"}, indent=2) + "\n")
    # if tracking present, verify equality (strict)
    if has_tracking_w34:
        out2, _, _ = run_git("A33t-revparse-tracking-w34", G("rev-parse", "--verify", "refs/remotes/origin/weekly/2026-W34-v2-work"), CAND, 60)
        if out2.decode().strip() != exp_head:
            print("tracking w34 mismatch STOP", file=sys.stderr); sys.exit(8)
    if has_tracking_sp:
        out2, _, _ = run_git("A33t-revparse-tracking-sp", G("rev-parse", "--verify", "refs/remotes/origin/special/efficient-llm-2026-work"), CAND, 60)
        if out2.decode().strip() != exp_head:
            print("tracking sp mismatch STOP", file=sys.stderr); sys.exit(8)

    out, _, _ = run_git("A31-bare-showref", GB("show-ref"), ROOT, 60)
    bare_after = out.decode()
    save_text(RAW / "A31-bare-showref.txt", bare_after)
    for br in ["refs/heads/weekly/2026-W34-v2-work", "refs/heads/special/efficient-llm-2026-work"]:
        out2, _, _ = run_git(f"A31b-bare-revparse-{br.split('/')[-1]}", GB("rev-parse", "--verify", br), ROOT, 60)
        if out2.decode().strip() != exp_head:
            print(f"bare {br} != {exp_head} STOP", file=sys.stderr); sys.exit(8)
    # retained + b40 unchanged
    out2, _, _ = run_git("A31c-bare-retained", GB("rev-parse", "--verify", "refs/heads/retained-source/deaa"), ROOT, 60)
    if out2.decode().strip() != exp_parent:
        print("retained changed STOP", file=sys.stderr); sys.exit(8)
    # HEAD still
    out, _, _ = run_git("A40-HEAD-still", G("rev-parse", "--verify", "HEAD"), CAND, 60)
    if out.decode().strip() != exp_head:
        print("HEAD moved STOP", file=sys.stderr); sys.exit(8)
    # status after must be clean and equal before
    out, err, _ = run_git("A41-status-after", G("status", "--porcelain", "--no-renames"), CAND, 120)
    if out != b"" or err != b"":
        print("status after not clean STOP", file=sys.stderr); sys.exit(8)
    out, err, _ = run_git("A42-diffindex-after", G("diff-index", "--cached", "HEAD", "--"), CAND, 120)
    if out != b"" or err != b"":
        print("diffindex after not empty STOP", file=sys.stderr); sys.exit(8)
    # ls-tree counts both (12347)
    out_c, _, _ = run_git("A35-lstree-cand", G("ls-tree", "-r", exp_head), CAND, 300)
    # count lines: entries separated by \n, each line one entry
    cand_lines = out_c.decode().strip().split("\n")
    if len(cand_lines) != exp_tree_total:
        print(f"cand lstree {len(cand_lines)} != {exp_tree_total} STOP", file=sys.stderr); sys.exit(8)
    # collect OIDs for batch-check (field: mode SP type SP oid TAB path)
    def oids_from_lstree(data: bytes):
        oids = []
        for line in data.decode().splitlines():
            # format: "<mode> <type> <oid>\t<path>"
            try:
                meta, _path = line.split("\t", 1)
                parts = meta.split()
                oid = parts[2]
                oids.append(oid)
            except Exception:
                continue
        return oids
    cand_oids = oids_from_lstree(out_c)
    save_text(RAW / "A35-lstree-cand-count.txt", str(len(cand_lines)) + "\n")
    out_b, _, _ = run_git("A36-lstree-bare", GB("ls-tree", "-r", exp_head), ROOT, 300)
    bare_lines = out_b.decode().strip().split("\n")
    if len(bare_lines) != exp_tree_total:
        print(f"bare lstree {len(bare_lines)} != {exp_tree_total} STOP", file=sys.stderr); sys.exit(8)
    if out_b != out_c:
        print("ls-tree cand vs bare differ STOP", file=sys.stderr); sys.exit(8)
    bare_oids = oids_from_lstree(out_b)
    if set(cand_oids) != set(bare_oids):
        print("oid sets differ STOP", file=sys.stderr); sys.exit(8)
    # batch-check availability both (distinct 4150, zero missing)
    # use cat-file --batch-check with OID list via stdin; need custom runner (not run_git simple because stdin)
    def batch_check(name, git_base_args, oids, deadline):
        start_utc = utc_now(); t0 = time.monotonic()
        inp = ("\n".join(oids) + "\n").encode()
        argv = git_base_args + ["cat-file", "--batch-check"]
        save_text(RAW / f"{name}-argv.json", json.dumps(argv, indent=2) + "\n")
        save_text(RAW / f"{name}-UTC-start.txt", start_utc + "\n")
        save_text(RAW / f"{name}-deadline-sec.txt", str(deadline) + "\n")
        # cwd
        cwd = str(CAND) if "CAND" in name or "cand" in name.lower() else str(ROOT)
        # for bare, cwd ROOT with --git-dir=BARE; for cand, cwd CAND
        if "bare" in name.lower():
            cwd_p = ROOT
        else:
            cwd_p = CAND
        save_text(RAW / f"{name}-cwd.txt", str(cwd_p) + "\n")
        proc = subprocess.Popen(argv, cwd=str(cwd_p), env=ENV, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
        save_text(RAW / f"{name}-pid.txt", str(proc.pid) + "\n")
        try:
            outb, errb = proc.communicate(input=inp, timeout=deadline)
            ec = proc.returncode
        except subprocess.TimeoutExpired:
            try: os.killpg(proc.pid, signal.SIGTERM)
            except: pass
            try: outb, errb = proc.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                try: os.killpg(proc.pid, signal.SIGKILL)
                except: pass
                outb, errb = proc.communicate()
            ec = proc.returncode
            end_utc = utc_now(); wall = time.monotonic()-t0
            save_text(RAW / f"{name}-stdout.bin", outb or b"", binary=True)
            save_text(RAW / f"{name}-stderr.bin", (errb or b"")+b"\nTIMEOUT\n", binary=True)
            save_text(RAW / f"{name}-exit.txt", str(ec)+"\n")
            save_text(RAW / f"{name}-UTC-end.txt", end_utc+"\n")
            save_text(RAW / f"{name}-wall-sec.txt", f"{wall:.3f}\n")
            print(f"TIMEOUT {name} STOP", file=sys.stderr); sys.exit(9)
        end_utc = utc_now(); wall = time.monotonic()-t0
        save_text(RAW / f"{name}-stdout.bin", outb or b"", binary=True)
        save_text(RAW / f"{name}-stderr.bin", errb or b"", binary=True)
        save_text(RAW / f"{name}-exit.txt", str(ec)+"\n")
        save_text(RAW / f"{name}-UTC-end.txt", end_utc+"\n")
        save_text(RAW / f"{name}-wall-sec.txt", f"{wall:.3f}\n")
        save_text(RAW / f"{name}-meta.json", json.dumps({"argv": argv, "cwd": str(cwd_p), "pid": proc.pid, "deadline_sec": deadline, "start_utc": start_utc, "end_utc": end_utc, "wall_sec": wall, "exit": ec}, indent=2)+"\n")
        if ec != 0:
            print(f"FAIL {name} exit {ec} STOP", file=sys.stderr); sys.exit(9)
        # parse: each line "<oid> <type> <size>"; missing lines contain "missing"
        txt = outb.decode(errors="replace")
        missing = [l for l in txt.splitlines() if " missing" in l]
        if missing:
            print(f"{name} missing {len(missing)} STOP sample {missing[:3]}", file=sys.stderr); sys.exit(9)
        distinct = len(set(oids))
        save_text(RAW / f"{name}-summary.json", json.dumps({"checked": len(oids), "distinct": distinct, "missing": 0}, indent=2)+"\n")
        if distinct != exp_distinct:
            print(f"{name} distinct {distinct} != {exp_distinct} STOP", file=sys.stderr); sys.exit(9)
        return True
    batch_check("A37-batchcheck-cand", ["git", f"--git-dir={CAND_GIT}", f"--work-tree={CAND}", "--literal-pathspecs"], cand_oids, 300)
    batch_check("A38-batchcheck-bare", ["git", f"--git-dir={BARE}", "--literal-pathspecs"], bare_oids, 300)

    # summary
    summ = {"head": exp_head, "tree": exp_tree, "parent": exp_parent, "tree_total": exp_tree_total, "distinct": exp_distinct,
            "bare_abs": BARE_ABS, "run_utc": RUN_UTC, "raw": str(RAW),
            "branches": ["weekly/2026-W34-v2-work", "special/efficient-llm-2026-work"],
            "push": "atomic 2 refspecs OK", "tracking": {"w34": has_tracking_w34, "sp": has_tracking_sp}}
    save_text(RAW / "summary.json", json.dumps(summ, indent=2)+"\n")
    print(json.dumps(summ, indent=2))
    print(f"RAW={RAW}")

if __name__ == "__main__":
    main()
