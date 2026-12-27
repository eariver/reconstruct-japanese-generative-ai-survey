def precondition_checks(plan, step, prev_state, copy):
    cur = snapshot_state(copy)
    if not states_equal(cur, prev_state):
        raise PrepError(f"current copy does not equal exact previous verified post for {step['key']}")
    checks = {"equals_exact_previous_post": True}
    wt = cur["worktree"]
    if wt["bad"] or cur["git"]["bad"]:
        raise PrepError("symlink/nonregular present")
    if any(r["nlink"] != 1 for r in wt["files"].values()) or any(r["nlink"] != 1 for r in cur["git"]["files"].values()):
        raise PrepError("nlink>1 present")
    if any("__pycache__" in p.split("/") or p.endswith(".pyc") for p in wt["files"]):
        raise PrepError("pycache/pyc present")
    if not all(m == "0o775" for m in wt["dir_modes"].values()) or not all(m == "0o775" for m in cur["git"]["dir_modes"].values()):
        raise PrepError("unexpected dir mode")
    bg = plan["baseline_git"]
    if (cur["git"]["inventory_sha256"], cur["git"]["content_digest"], cur["git"]["dirs_digest"],
        cur["index_sha256"]) != (bg["inventory_sha256"], bg["content_digest"], bg["dirs_digest"], bg["index_sha256"]):
        raise PrepError("current warmed Git DB differs from plan baseline")
    for rel in step.get("required_present_paths", []):
        if rel not in wt["files"] or rel not in wt["nodes"] or wt["nodes"][rel]["kind"] != "file":
            raise PrepError(f"required present path missing {rel}")
        if not os.path.lexists(copy / rel) or (copy / rel).is_symlink():
            raise PrepError(f"required present path alias/missing {rel}")
    for rel in step.get("required_absent_paths", []):
        if rel in wt["files"] or rel in wt["dirs"] or os.path.lexists(copy / rel):
            raise PrepError(f"required absent path present {rel}")
    preserved = verify_pin_list(copy, plan["preserved_pins"])
    cmd = step["command"]
    if cmd.get("argv") != ["python3", "-B", "-c", cmd.get("code")] or cmd.get("code_sha256") != s256_bytes(cmd.get("code", "").encode()):
        raise PrepError("step command form/code pin mismatch")
    if pathlib.Path(cmd.get("cwd", "")).resolve() != copy.resolve():
        raise PrepError("step cwd not exact candidate")
    expected_timeout = 3600 if (
        step.get("key") == "W34_STAGE_VALIDATION"
        and step.get("route") == "2026-W34"
        and step.get("issue_id") == "2026-W34"
        and step.get("kind") == "stage_validation"
    ) else 1200
    if cmd.get("timeout_sec") != expected_timeout or cmd.get("term_grace_sec") != 5 or cmd.get("child_umask") != "0o002":
        raise PrepError("step timeout/umask mismatch")
    compile(cmd["code"], f"<plan-{step['key']}>", "exec")
    return cur, {"state_hashes": state_hashes(cur), "preconditions": checks, "preserved_pins": preserved,
                 "required_present_count": len(step.get("required_present_paths", [])),
                 "required_absent_count": len(step.get("required_absent_paths", [])),
                 "git_baseline_match": True, "command_pinned": True}
