#!/usr/bin/env python3
import argparse
import ast
import datetime as dt
import hashlib
import importlib.util
import json
import os
import pathlib
import re
import stat
import sys
import time
import traceback

sys.dont_write_bytecode = True

WS = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
PACKET = WS / "notes/rephase-1-reader-source-20261226"
PDFOP = PACKET / "pdf-operation-v2"
LUA_FILE_IS_WRITABLE_SRC = pathlib.Path("/home/eariver/.TinyTeX/texmf-dist/tex/luatex/luaotfload/fontloader-l-file.lua")
LUA_CACHE_GEN_SRC = pathlib.Path("/home/eariver/.TinyTeX/texmf-dist/tex/luatex/luaotfload/fontloader-basics-gen.lua")
CACHE_DIR_NAMES = ("home", "tmp", "xdg-cache", "xdg-config", "texmfhome", "texmfvar", "texmfconfig", "texcache")
WRITABLE_ENV_KEYS = ("HOME", "TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "TEXMFHOME", "TEXMFVAR", "TEXMFCONFIG", "TEXMFCACHE")
SOOP = PACKET / "source-operation-v2"
PLAN_PATH = SOOP / "plan.json"
CONFIRM_PATH = SOOP / "independent-confirmation.json"
SOURCE_SUPERVISOR = SOOP / "code" / "source_supervisor.py"
RUN_DIR = SOOP / "run-source-01"
CAND = WS / ".rephase-1-editorial-runtime/reader-source-r3-20261225T182841Z/candidate-work"
RUNTIME_PARENT = WS / ".rephase-1-editorial-runtime"
STYLE_TEMPLATE_REL = "templates/survey/jgaisurvey.sty"
SOURCE_EPOCH_README = WS / "notes/rephase-1-reader-repair-20261223/source-epoch/README.md"
TEX_BIN = pathlib.Path("/home/eariver/.TinyTeX/bin/x86_64-linux")
LUALATEX = TEX_BIN / "lualatex"
BIBER = TEX_BIN / "biber"
LUALATEX_FMT = pathlib.Path("/home/eariver/.TinyTeX/texmf-var/web2c/luahbtex/lualatex.fmt")
TINYTEX_RELEASE = pathlib.Path("/home/eariver/.TinyTeX/release-texlive.txt")
SOURCE_DATE_EPOCH = "1798122979"
TOOL_TIMESTAMP_UTC = "2026-12-24T14:36:19Z"
FIXED_STEPS = [
    "lualatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex",
    "biber main",
    "lualatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex",
    "lualatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex",
]
EDITORIAL_FATAL_PATTERNS = [
    "! Undefined control sequence",
    "! Emergency stop",
    "! Fatal error",
    "! LaTeX Error",
    "No pages of output",
    "Latexmk: Errors",
    "Biber error",
    "Undefined control sequence",
    "Emergency stop",
    "Fatal error occurred",
]
ROUTES = {
    "W34": {
        "issue_id": "2026-W34",
        "route": "WEEKLY_GENERATED_V2",
        "profile": "WEEKLY_MAGAZINE",
        "survey_root_rel": "surveys/weekly/2026-W34",
        "receipt_rel": "sources/2026-W34/publication/v2/validated-source-manifest.json",
        "readback_stdout": RUN_DIR / "W34-receipt-readback.stdout.log",
        "readback_post": RUN_DIR / "W34-receipt-readback-post.json",
        "workflow": "weekly",
        "expected_files": ["main.tex", "references.bib", "jgaisurvey.sty"],
    },
    "SP": {
        "issue_id": "SP-efficient-llm-2026",
        "route": "LONGFORM_GENERATED_V1",
        "profile": "LONGFORM_SPECIAL",
        "survey_root_rel": "surveys/special/efficient-llm-2026",
        "receipt_rel": "sources/SP-efficient-llm-2026/publication/v2/validated-source-manifest.json",
        "readback_stdout": RUN_DIR / "SP-receipt-readback.stdout.log",
        "readback_post": RUN_DIR / "SP-receipt-readback-post.json",
        "workflow": "special",
        "expected_files": ["main.tex", "references.bib", "jgaisurvey.sty"],
    },
}


class PdfOpError(RuntimeError):
    pass


def utc():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def s256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def s256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def jdigest(obj):
    return s256_bytes(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))


def read_regular(path, label):
    p = pathlib.Path(path)
    st = os.lstat(p)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        raise PdfOpError(f"{label} is missing/symlink/nonregular: {p}")
    return p.read_bytes()


def load_json_regular(path, label):
    b = read_regular(path, label)
    try:
        return json.loads(b.decode("utf-8"))
    except Exception as exc:
        raise PdfOpError(f"{label} invalid JSON: {exc}") from exc


def assert_real_dir(path, label):
    p = pathlib.Path(path)
    st = os.lstat(p)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
        raise PdfOpError(f"{label} is missing/symlink/non-directory: {p}")


def assert_no_symlink_components(path, root, label):
    p = pathlib.Path(path)
    root = pathlib.Path(root)
    try:
        rel = p.relative_to(root)
    except ValueError as exc:
        raise PdfOpError(f"{label} escapes root: {p}") from exc
    cur = root
    for part in rel.parts:
        cur = cur / part
        st = os.lstat(cur)
        if stat.S_ISLNK(st.st_mode):
            raise PdfOpError(f"{label} has symlink component: {cur}")


def write_bytes_exclusive(path, data, mode=0o664):
    p = pathlib.Path(path)
    parent = p.parent
    assert_real_dir(parent, f"parent of {p}")
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), mode)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise PdfOpError(f"short write {p}")
            off += n
        try:
            os.fsync(fd)
        except OSError:
            pass
    finally:
        os.close(fd)
    try:
        os.chmod(p, mode)
    except OSError:
        pass
    return p


def write_json_exclusive(path, obj, mode=0o664):
    data = (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    write_bytes_exclusive(path, data, mode)
    return {"path": str(path), "bytes": len(data), "sha256": s256_bytes(data)}


def check_file_pin(path, rel, pin, label):
    p = pathlib.Path(path)
    assert_no_symlink_components(p, WS, label)
    if not p.is_file():
        raise PdfOpError(f"{label} missing: {rel}")
    b = read_regular(p, label)
    st = os.lstat(p)
    exp_bytes = pin.get("bytes")
    exp_sha = pin.get("sha256")
    exp_mode = pin.get("mode")
    if exp_bytes is not None and len(b) != exp_bytes:
        raise PdfOpError(f"{label} bytes mismatch: {len(b)} != {exp_bytes}")
    if exp_sha is not None and s256_bytes(b) != exp_sha:
        raise PdfOpError(f"{label} sha256 mismatch: {rel}")
    if exp_mode is not None and oct(stat.S_IMODE(st.st_mode)) != exp_mode:
        raise PdfOpError(f"{label} mode mismatch: {oct(stat.S_IMODE(st.st_mode))} != {exp_mode}")
    if st.st_nlink != 1:
        raise PdfOpError(f"{label} nlink != 1: {rel}")
    return {"rel": rel, "bytes": len(b), "sha256": s256_bytes(b), "mode": oct(stat.S_IMODE(st.st_mode)), "nlink": int(st.st_nlink)}


def verify_helper_module():
    plan = load_json_regular(PLAN_PATH, "source-operation plan")
    confirm = load_json_regular(CONFIRM_PATH, "source-operation confirmation")
    plan_sha = s256_file(PLAN_PATH)
    confirm_sha = s256_file(CONFIRM_PATH)
    sup_bytes = read_regular(SOURCE_SUPERVISOR, "source supervisor")
    sup_sha = s256_bytes(sup_bytes)
    if plan.get("schema") != "rephase-1-reader-source-sequence-v1" or plan.get("operation") != "run-source-01" or plan.get("scope") != "SOURCE_SEQUENCE_SP_THEN_W34":
        raise PdfOpError("source-operation plan identity mismatch")
    if confirm.get("schema_version") != "rephase-1-reader-source-sequence-confirmation-v1" or confirm.get("verdict") != "PASS" or confirm.get("independent_of_author_and_implementer") is not True:
        raise PdfOpError("source-operation confirmation invalid")
    if confirm.get("plan_sha256") != plan_sha:
        raise PdfOpError("confirmation plan_sha256 mismatch")
    if confirm.get("supervisor_sha256") != sup_sha or (plan.get("supervisor") or {}).get("sha256") != sup_sha:
        raise PdfOpError("source supervisor hash pin mismatch")
    if confirm.get("approved_scope") != plan.get("scope") or confirm.get("approved_operation") != plan.get("operation"):
        raise PdfOpError("confirmation scope/operation mismatch")
    if not isinstance(confirm.get("confirmed_utc"), str) or not confirm["confirmed_utc"].endswith("Z"):
        raise PdfOpError("confirmation timestamp invalid")
    pins = (plan.get("supervisor") or {}).get("v5_blocks")
    if not isinstance(pins, dict):
        raise PdfOpError("supervisor v5 block pins missing")
    text = sup_bytes.decode("utf-8")
    tree = ast.parse(text)
    lines = text.splitlines()
    found = {}
    forbidden_names = {"cmd_plan", "cmd_data_preflight", "cmd_smoke", "cmd_execute", "execute_plan", "verify_route_post", "verify_sp_data"}
    forbidden_found = []
    imports = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            if node.name in pins:
                found[node.name] = s256_bytes("\n".join(lines[node.lineno - 1:node.end_lineno]).encode("utf-8"))
            if node.name in forbidden_names:
                forbidden_found.append(node.name)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module.split(".")[0])
    if found != pins:
        raise PdfOpError(f"source supervisor block pin mismatch: found={found} expected={pins}")
    if forbidden_found:
        raise PdfOpError(f"forbidden historical runner functions present: {forbidden_found}")
    allowed_imports = {"__future__", "argparse", "ast", "datetime", "hashlib", "json", "os", "pathlib", "signal", "stat", "subprocess", "sys", "time", "traceback"}
    if not imports <= allowed_imports:
        raise PdfOpError(f"source supervisor imports unexpected modules: {sorted(imports - allowed_imports)}")
    spec = importlib.util.spec_from_file_location("pinned_source_supervisor", str(SOURCE_SUPERVISOR))
    if spec is None or spec.loader is None:
        raise PdfOpError("cannot load source supervisor spec")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    if s256_bytes(pathlib.Path(mod.__file__).read_bytes()) != sup_sha:
        raise PdfOpError("loaded source supervisor bytes mismatch")
    return mod, {
        "plan_path": str(PLAN_PATH.relative_to(WS)),
        "plan_sha256": plan_sha,
        "confirmation_path": str(CONFIRM_PATH.relative_to(WS)),
        "confirmation_sha256": confirm_sha,
        "confirmation_confirmed_utc": confirm.get("confirmed_utc"),
        "supervisor_path": str(SOURCE_SUPERVISOR.relative_to(WS)),
        "supervisor_sha256": sup_sha,
        "v5_blocks_verified": True,
        "v5_block_pins": pins,
        "old_runner_functions_absent": True,
        "loaded_helper_name": "run_supervised",
    }


def verify_source_operation(route, cfg, plan):
    evidence_path = RUN_DIR / "run-evidence.json"
    ev = load_json_regular(evidence_path, "source run evidence")
    if ev.get("status") != "SOURCE_SEQUENCE_PASS" or ev.get("operation") != "run-source-01" or ev.get("scope") != "SOURCE_SEQUENCE_SP_THEN_W34":
        raise PdfOpError("source-operation run evidence not SOURCE_SEQUENCE_PASS")
    if ev.get("plan_sha256") != s256_file(PLAN_PATH) or ev.get("confirmation_sha256") != s256_file(CONFIRM_PATH) or ev.get("supervisor_sha256") != s256_file(SOURCE_SUPERVISOR):
        raise PdfOpError("source-operation run evidence pin mismatch")
    steps = ev.get("steps") or {}
    for key in ("SP_SOURCE", "SP_RECEIPT_READBACK", "W34_SOURCE", "W34_RECEIPT_READBACK"):
        if (steps.get(key) or {}).get("status") != "PASS":
            raise PdfOpError(f"source-operation step not PASS: {key}")
    receipt_key = f"{route}_RECEIPT_READBACK"
    step = steps.get(receipt_key) or {}
    stdout_path = cfg["readback_stdout"]
    stdout_bytes = read_regular(stdout_path, "route receipt readback stdout")
    if s256_bytes(stdout_bytes) != (step.get("stdout") or {}).get("sha256"):
        raise PdfOpError("readback stdout sha mismatch vs run evidence")
    stdout_obj = json.loads(stdout_bytes.decode("utf-8"))
    if stdout_obj.get("status") != f"{route}_RECEIPT_READBACK_PASS":
        raise PdfOpError("readback stdout status mismatch")
    if stdout_obj.get("issue_id") != cfg["issue_id"] or stdout_obj.get("route") != cfg["route"]:
        raise PdfOpError("readback stdout issue/route mismatch")
    if stdout_obj.get("receipt_path") != cfg["receipt_rel"]:
        raise PdfOpError("readback stdout receipt path mismatch")
    post_path = cfg["readback_post"]
    post_bytes = read_regular(post_path, "route receipt readback post")
    if s256_bytes(post_bytes) != (step.get("post_file") or {}).get("sha256"):
        raise PdfOpError("readback post sha mismatch vs run evidence")
    post = json.loads(post_bytes.decode("utf-8"))
    post_rec = post.get("post") or {}
    if post_rec.get("status") != "POST_PASS":
        raise PdfOpError("readback post status mismatch")
    if post.get("stdout_json") != stdout_obj:
        raise PdfOpError("readback post stdout_json mismatch")
    binding = post_rec.get("readback_binding") or {}
    if binding.get("all_bindings_match") is not True:
        raise PdfOpError("readback binding not all_bindings_match")
    receipt_path = CAND / cfg["receipt_rel"]
    receipt_bytes = read_regular(receipt_path, "validated source receipt")
    if s256_bytes(receipt_bytes) != stdout_obj.get("receipt_file_sha256"):
        raise PdfOpError("actual receipt file hash mismatch vs readback")
    receipt = json.loads(receipt_bytes.decode("utf-8"))
    if receipt.get("issue_id") != cfg["issue_id"] or receipt.get("route") != cfg["route"] or receipt.get("status") != "ESTABLISHED":
        raise PdfOpError("actual receipt identity/status mismatch")
    if receipt.get("receipt_sha256") != stdout_obj.get("receipt_sha256"):
        raise PdfOpError("actual receipt self-digest mismatch vs readback")
    if receipt.get("outputs") != stdout_obj.get("outputs"):
        raise PdfOpError("actual receipt outputs mismatch vs readback")
    review_path = CAND / stdout_obj["review_path"]
    if s256_file(review_path) != stdout_obj.get("review_file_sha256"):
        raise PdfOpError("actual review file hash mismatch vs readback")
    surface_path = CAND / stdout_obj["surface_path"]
    if s256_file(surface_path) != stdout_obj.get("surface_sha256"):
        raise PdfOpError("actual surface file hash mismatch vs readback")
    if stdout_obj.get("review_decision") != "PASS" or stdout_obj.get("review_status") != "PASSED":
        raise PdfOpError("readback review not PASS/PASSED")
    template_path = CAND / STYLE_TEMPLATE_REL
    template_pin = (plan.get("preserved_pins") or {}).get("style_template") or {}
    if s256_file(template_path) != template_pin.get("sha256"):
        raise PdfOpError("style template hash mismatch vs source-operation plan pin")
    verified_pins = {}
    preserved = plan.get("preserved_pins") or {}
    for name, pin in sorted(preserved.items()):
        rel = pin["rel"]
        path = CAND / rel
        verified_pins[name] = check_file_pin(path, rel, pin, f"preserved pin {name}")
    receipt_outputs = receipt.get("outputs") or {}
    if set(receipt_outputs) != {"primary", "bibliography", "style"}:
        raise PdfOpError("receipt outputs shape mismatch")
    for role in ("primary", "bibliography", "style"):
        row = receipt_outputs[role]
        if row != stdout_obj["outputs"][role]:
            raise PdfOpError(f"receipt output role mismatch: {role}")
    return {
        "run_evidence_path": str(evidence_path.relative_to(WS)),
        "run_evidence_sha256": s256_bytes(read_regular(evidence_path, "source run evidence")),
        "run_status": ev.get("status"),
        "receipt_path": cfg["receipt_rel"],
        "receipt_file_sha256": s256_bytes(receipt_bytes),
        "receipt_sha256": receipt.get("receipt_sha256"),
        "readback_stdout_path": str(stdout_path.relative_to(WS)),
        "readback_stdout_sha256": s256_bytes(stdout_bytes),
        "readback_post_path": str(post_path.relative_to(WS)),
        "readback_post_sha256": s256_bytes(post_bytes),
        "review_path": stdout_obj["review_path"],
        "review_file_sha256": stdout_obj["review_file_sha256"],
        "surface_path": stdout_obj["surface_path"],
        "surface_sha256": stdout_obj["surface_sha256"],
        "outputs": receipt_outputs,
        "verified_preserved_pin_count": len(verified_pins),
        "verified_preserved_pins": verified_pins,
    }


def scan_safety(cfg, inputs):
    main_text = inputs["main.tex"]["text"]
    bib_text = inputs["references.bib"]["text"]
    sty_text = inputs["jgaisurvey.sty"]["text"]
    forbidden_names = [
        "input", "include", "includegraphics", "includepdf", "import", "subimport",
        "openin", "openout", "openfile", "closein", "closeout", "read", "write", "write18",
        "immediate", "special", "directlua", "latelua", "luaexec", "shellescape",
        "primitive", "pdfprimitive", "csname", "endcsname", "catcode", "uccode", "lccode",
        "everyjob", "output", "jobname", "def", "edef", "gdef", "xdef", "let", "futurelet",
        "lstinputlisting", "verbatiminput", "verbatim", "openout_any", "openin_any",
    ]
    forbidden_hits = {}
    for name in forbidden_names:
        count = len(re.findall(r"\\" + re.escape(name) + r"(?![A-Za-z@])", main_text))
        if count:
            forbidden_hits[name] = count
    if forbidden_hits:
        raise PdfOpError(f"unsafe TeX commands found in main.tex: {forbidden_hits}")
    structural = {
        "documentclass_jlreq": main_text.count(r"\documentclass[lualatex,a4paper,10pt]{jlreq}"),
        "usepackage_jgaisurvey": main_text.count(r"\usepackage{jgaisurvey}"),
        "addbibresource_references": main_text.count(r"\addbibresource{references.bib}"),
        "begin_document": main_text.count(r"\begin{document}"),
        "end_document": main_text.count(r"\end{document}"),
        "printbibliography": main_text.count(r"\printbibliography"),
    }
    if structural != {"documentclass_jlreq": 1, "usepackage_jgaisurvey": 1, "addbibresource_references": 1, "begin_document": 1, "end_document": 1, "printbibliography": 1}:
        raise PdfOpError(f"unexpected main.tex structure: {structural}")
    bib_fields = {}
    for m in re.finditer(r"(?m)^\s*([A-Za-z][A-Za-z0-9_-]*)\s*=", bib_text):
        k = m.group(1)
        bib_fields[k] = bib_fields.get(k, 0) + 1
    allowed_fields = {"title", "author", "url", "urldate"}
    if not set(bib_fields) <= allowed_fields:
        raise PdfOpError(f"unexpected bibliography fields: {sorted(set(bib_fields) - allowed_fields)}")
    url_values = re.findall(r"(?mi)^\s*url\s*=\s*\{([^}]*)\}", bib_text)
    bad_urls = [u for u in url_values if not (u.startswith("https://") or u.startswith("http://"))]
    if bad_urls:
        raise PdfOpError(f"unexpected non-http bibliography URL values: {len(bad_urls)}")
    bib_danger = {}
    for name in ["input", "include", "openout", "openin", "write", "read", "directlua", "latelua", "shellescape", "special"]:
        count = len(re.findall(r"\\" + re.escape(name) + r"(?![A-Za-z@])", bib_text))
        if count:
            bib_danger[name] = count
    if bib_danger or re.search(r"(?mi)^\s*file\s*=", bib_text):
        raise PdfOpError(f"unsafe bibliography content: {bib_danger or 'file field'}")
    bib_escapes = re.findall(r"\\[&_%#{}~^]", bib_text)
    sty_ok = "jgaisurvey.sty matches trusted template" if s256_bytes(sty_text.encode("utf-8")) == s256_bytes((CAND / STYLE_TEMPLATE_REL).read_bytes()) else ""
    if not sty_ok:
        raise PdfOpError("style bytes do not match template")
    url_count = len(re.findall(r"\\url\{", main_text))
    return {
        "main_tex_forbidden_command_hits": forbidden_hits,
        "main_tex_structure_counts": structural,
        "bibliography_field_counts": bib_fields,
        "bibliography_url_count": len(url_values),
        "bibliography_unexpected_url_schemes": 0,
        "bibliography_safe_tex_escape_count": len(bib_escapes),
        "bibliography_unsafe_commands": 0,
        "main_tex_url_command_count": url_count,
        "external_resource_commands": 0,
        "unsafe_commands": 0,
        "style_matches_template": True,
        "style_sha256": s256_bytes((CAND / STYLE_TEMPLATE_REL).read_bytes()),
        "note": "url and url fields are textual data only; no file/image/input or shell-escape commands present",
    }


def verify_inputs(cfg, source_info):
    survey_root = CAND / cfg["survey_root_rel"]
    assert_no_symlink_components(CAND, WS, "candidate-work")
    assert_no_symlink_components(survey_root, WS, "survey root")
    assert_real_dir(survey_root, "survey root")
    entries = sorted(os.listdir(survey_root))
    if entries != sorted(cfg["expected_files"]):
        raise PdfOpError(f"survey root entries mismatch: {entries}")
    output_rows = source_info["outputs"]
    role_to_name = {"primary": "main.tex", "bibliography": "references.bib", "style": "jgaisurvey.sty"}
    inputs = {}
    records = []
    for role, name in role_to_name.items():
        row = output_rows[role]
        rel = row["path"]
        if rel != f"{cfg['survey_root_rel']}/{name}":
            raise PdfOpError(f"receipt output path mismatch for {role}: {rel}")
        p = survey_root / name
        assert_no_symlink_components(p, WS, f"input {name}")
        b = read_regular(p, f"input {name}")
        st = os.lstat(p)
        if stat.S_IMODE(st.st_mode) & 0o111:
            raise PdfOpError(f"input unexpectedly executable: {name}")
        if st.st_nlink != 1:
            raise PdfOpError(f"input nlink != 1: {name}")
        if s256_bytes(b) != row["sha256"]:
            raise PdfOpError(f"input hash mismatch vs readback: {name}")
        try:
            text = b.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise PdfOpError(f"input not UTF-8: {name}: {exc}") from exc
        inputs[name] = {"text": text, "data": b, "bytes": len(b), "sha256": s256_bytes(b)}
        records.append({"role": role, "name": name, "rel": rel, "bytes": len(b), "sha256": s256_bytes(b), "mode": oct(stat.S_IMODE(st.st_mode)), "nlink": int(st.st_nlink)})
    template_bytes = read_regular(CAND / STYLE_TEMPLATE_REL, "style template")
    if template_bytes != inputs["jgaisurvey.sty"]["data"]:
        raise PdfOpError("staged style bytes differ from template")
    scan = scan_safety(cfg, inputs)
    return inputs, {
        "survey_root_rel": cfg["survey_root_rel"],
        "survey_root_entries": entries,
        "inputs": records,
        "style_template": {"rel": STYLE_TEMPLATE_REL, "bytes": len(template_bytes), "sha256": s256_bytes(template_bytes)},
        "safety_scan": scan,
    }


def verify_toolchain():
    lualatex_link_st = os.lstat(LUALATEX)
    if not stat.S_ISLNK(lualatex_link_st.st_mode):
        raise PdfOpError("lualatex is not a symlink; refusing symlink-name contract mismatch")
    link_target = os.readlink(LUALATEX)
    lualatex_real = pathlib.Path(os.path.realpath(LUALATEX))
    real_st = os.lstat(lualatex_real)
    if stat.S_ISLNK(real_st.st_mode) or not stat.S_ISREG(real_st.st_mode):
        raise PdfOpError("lualatex real target not regular")
    lualatex_bytes = read_regular(lualatex_real, "lualatex real binary")
    biber_real = pathlib.Path(os.path.realpath(BIBER))
    biber_st = os.lstat(biber_real)
    if stat.S_ISLNK(biber_st.st_mode) or not stat.S_ISREG(biber_st.st_mode):
        raise PdfOpError("biber real target not regular")
    biber_bytes = read_regular(biber_real, "biber binary")
    fmt_bytes = read_regular(LUALATEX_FMT, "lualatex format")
    release_text = read_regular(TINYTEX_RELEASE, "TinyTeX release").decode("utf-8", errors="replace")
    if "version 2026" not in release_text:
        raise PdfOpError("TinyTeX release not 2026")
    return {
        "tinytex_root": str(pathlib.Path("/home/eariver/.TinyTeX")),
        "release_line": release_text.splitlines()[0] if release_text else "",
        "lualatex": {
            "invocation_path": str(LUALATEX),
            "lstat_symlink": True,
            "link_target": link_target,
            "real_path": str(lualatex_real),
            "real_bytes": len(lualatex_bytes),
            "real_sha256": s256_bytes(lualatex_bytes),
        },
        "biber": {
            "path": str(BIBER),
            "real_path": str(biber_real),
            "bytes": len(biber_bytes),
            "sha256": s256_bytes(biber_bytes),
        },
        "lualatex_format": {"path": str(LUALATEX_FMT), "bytes": len(fmt_bytes), "sha256": s256_bytes(fmt_bytes)},
    }


def verify_tool_timestamp():
    readme = read_regular(SOURCE_EPOCH_README, "source epoch README").decode("utf-8")
    if "1798122979" not in readme or "2026-12-24T14:36:19Z" not in readme:
        raise PdfOpError("tool timestamp not found in source epoch README")
    return {"source_epoch_readme": str(SOURCE_EPOCH_README.relative_to(WS)), "source_date_epoch": int(SOURCE_DATE_EPOCH), "tool_timestamp_utc": TOOL_TIMESTAMP_UTC}


def collect_checks(route, cfg, plan):
    mod, helper_info = verify_helper_module()
    source_info = verify_source_operation(route, cfg, plan)
    inputs, input_info = verify_inputs(cfg, source_info)
    toolchain = verify_toolchain()
    timestamp = verify_tool_timestamp()
    lua_path_info = inspect_lua_path_handling()
    checks = {
        "route": route,
        "issue_id": cfg["issue_id"],
        "route_name": cfg["route"],
        "profile": cfg["profile"],
        "helper": helper_info,
        "source_operation": source_info,
        "inputs": input_info,
        "toolchain": toolchain,
        "timestamp": timestamp,
        "lua_path_handling": lua_path_info,
        "fixed_steps": FIXED_STEPS,
    }
    return mod, checks, inputs


def validate_relative_writable_env(env):
    for key in WRITABLE_ENV_KEYS:
        value = env.get(key)
        if not isinstance(value, str) or not value.startswith("./"):
            raise PdfOpError(f"writable env path not relative ./: {key}={value!r}")
        parts = value.split("/")
        if len(parts) != 2 or not parts[1] or parts[1].startswith(".") or "\\" in value or "\x00" in value or "\n" in value:
            raise PdfOpError(f"writable env path has unsafe/hidden component: {key}={value!r}")
        if any(ch in value for ch in " \t"):
            raise PdfOpError(f"writable env path contains whitespace: {key}={value!r}")
    if env.get("TEXMFCACHE") != "./texcache":
        raise PdfOpError("TEXMFCACHE must be relative ./texcache")
    if env.get("shell_escape") != "f":
        raise PdfOpError("shell_escape must be f")
    if env.get("openout_any") != "p":
        raise PdfOpError("openout_any must be p")
    return {k: env[k] for k in WRITABLE_ENV_KEYS}


def inspect_lua_path_handling():
    lf = LUA_FILE_IS_WRITABLE_SRC
    cg = LUA_CACHE_GEN_SRC
    lf_bytes = read_regular(lf, "luaotfload l-file")
    cg_bytes = read_regular(cg, "luaotfload basics-gen")
    lf_text = lf_bytes.decode("utf-8")
    cg_text = cg_bytes.decode("utf-8")
    checks = {
        "has_lfs_iswritablefile_branch": "lfs.iswritablefile" in lf_text,
        "has_io_open_fallback": 'name .. "/m_t_x_t_e_s_t.tmp"' in lf_text,
        "has_is_writable_assignment": "file.is_writable = lfs.iswritablefile" in lf_text,
        "cache_reads_TEXMFCACHE": "$TEXMFCACHE" in cg_text,
        "cache_uses_file_is_writable": "file.is_writable(cachepath)" in cg_text,
    }
    if not all(checks.values()):
        raise PdfOpError(f"luaotfload path handling inspection failed: {checks}")
    return {
        "file_is_writable_source": {"path": str(lf), "bytes": len(lf_bytes), "sha256": s256_bytes(lf_bytes)},
        "cache_generation_source": {"path": str(cg), "bytes": len(cg_bytes), "sha256": s256_bytes(cg_bytes)},
        "checks": checks,
        "observed_behavior": "file.is_writable uses lfs.iswritablefile when available, else io.open(<dir>/m_t_x_t_e_s_t.tmp,'wb'); cache loop tests $TEXMFCACHE then creates luatex-cache/generic under first writable path; absolute paths under hidden components are rejected by paranoid output checks, so relative ./texcache under cwd is required",
        "texmf_cache_env": "./texcache",
        "writable_env_policy": "all TeX/Biber writable paths relative ./<nonhidden-name> under build cwd; no absolute or dot-prefixed component",
    }


def runtime_layout(runtime):
    build = runtime / "build"
    records = runtime / "records"
    cache_dirs = {name: build / name for name in CACHE_DIR_NAMES}
    return build, records, cache_dirs


def env_for_runtime(runtime):
    build, records, cache_dirs = runtime_layout(runtime)
    dirs = {"build": build, "records": records}
    dirs.update(cache_dirs)
    env = {
        "PATH": f"{TEX_BIN}:/usr/bin:/bin",
        "HOME": "./home",
        "TMPDIR": "./tmp",
        "TMP": "./tmp",
        "TEMP": "./tmp",
        "XDG_CACHE_HOME": "./xdg-cache",
        "XDG_CONFIG_HOME": "./xdg-config",
        "TEXMFHOME": "./texmfhome",
        "TEXMFVAR": "./texmfvar",
        "TEXMFCONFIG": "./texmfconfig",
        "TEXMFCACHE": "./texcache",
        "SOURCE_DATE_EPOCH": SOURCE_DATE_EPOCH,
        "FORCE_SOURCE_DATE": "1",
        "TZ": "UTC",
        "LANG": "C",
        "LC_ALL": "C",
        "shell_escape": "f",
        "openout_any": "p",
        "PYTHONDONTWRITEBYTECODE": "1",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_CONFIG_SYSTEM": "/dev/null",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_ASKPASS": "/bin/false",
        "GIT_SSH_COMMAND": "/bin/false",
        "GIT_NO_LAZY_FETCH": "1",
        "GIT_OPTIONAL_LOCKS": "0",
    }
    validate_relative_writable_env(env)
    return dirs, env


def validate_runtime_path(runtime, route):
    p = pathlib.Path(runtime)
    if not p.is_absolute():
        raise PdfOpError("runtime path must be absolute")
    if p.parent.resolve() != RUNTIME_PARENT.resolve():
        raise PdfOpError("runtime parent must be .rephase-1-editorial-runtime")
    if not p.name.startswith(f"reader-pdf-{route}-"):
        raise PdfOpError(f"runtime name must start reader-pdf-{route}-")
    if os.path.lexists(p):
        raise PdfOpError(f"runtime path already exists: {p}")
    assert_no_symlink_components(RUNTIME_PARENT, WS, "runtime parent")
    assert_real_dir(RUNTIME_PARENT, "runtime parent")
    for forbidden in (CAND, CAND / ".git", WS / ".git"):
        rp = str(p.resolve()) if p.exists() else str(p)
        fp = str(forbidden.resolve())
        if rp == fp or rp.startswith(fp + os.sep) or fp.startswith(rp + os.sep):
            raise PdfOpError("runtime path conflicts with forbidden path")
    return p


def create_runtime(runtime, route, data_ref):
    runtime = validate_runtime_path(runtime, route)
    os.mkdir(runtime, 0o775)
    dirs, env = env_for_runtime(runtime)
    assert_real_dir(runtime, "runtime root")
    os.mkdir(dirs["build"], 0o775)
    os.mkdir(dirs["records"], 0o775)
    for name in CACHE_DIR_NAMES:
        os.mkdir(dirs[name], 0o775)
    for label, d in dirs.items():
        assert_real_dir(d, f"runtime {label}")
        if pathlib.Path(os.path.realpath(d)) != d:
            raise PdfOpError(f"runtime {label} realpath mismatch")
        if label == "build":
            if sorted(os.listdir(d)) != sorted(CACHE_DIR_NAMES):
                raise PdfOpError(f"runtime build creation mismatch: {sorted(os.listdir(d))}")
        elif os.listdir(d):
            raise PdfOpError(f"runtime {label} not empty after creation")
        if label not in ("build", "records"):
            if name_has_hidden_component(d.name):
                raise PdfOpError(f"cache dir hidden name: {d}")
            if not os.access(d, os.W_OK | os.X_OK):
                raise PdfOpError(f"runtime cache {label} not writable")
            if oct(stat.S_IMODE(os.lstat(d).st_mode)) != "0o775":
                raise PdfOpError(f"runtime cache {label} mode mismatch")
    marker_obj = {
        "schema": "rephase-1-reader-pdf-marker-v1",
        "route": route,
        "created_utc": utc(),
        "exclusive": True,
        "runtime_root": str(runtime),
        "data_record": data_ref,
        "recipe_steps": FIXED_STEPS,
        "source_date_epoch": int(SOURCE_DATE_EPOCH),
        "relative_writable_env": validate_relative_writable_env(env),
    }
    marker_path = dirs["records"] / "marker.json"
    marker_ref = write_json_exclusive(marker_path, marker_obj)
    return runtime, dirs, env, {"path": str(marker_path.relative_to(WS)), "absolute_path": str(marker_path), "bytes": marker_ref["bytes"], "sha256": marker_ref["sha256"]}


def name_has_hidden_component(name):
    return not name or name.startswith(".") or ".." in name or "/" in name or "\\" in name


def validate_runtime_for_real(runtime, route, marker_path, marker_ref):
    assert_real_dir(runtime, "runtime root")
    if pathlib.Path(os.path.realpath(runtime)) != runtime:
        raise PdfOpError("runtime realpath mismatch")
    dirs, env = env_for_runtime(runtime)
    validate_relative_writable_env(env)
    for label, d in dirs.items():
        assert_real_dir(d, f"runtime {label}")
        if pathlib.Path(os.path.realpath(d)) != d:
            raise PdfOpError(f"runtime {label} realpath mismatch")
    if sorted(os.listdir(dirs["build"])) != sorted(CACHE_DIR_NAMES):
        raise PdfOpError(f"build dir entries at REAL preflight mismatch: {sorted(os.listdir(dirs['build']))}")
    if sorted(os.listdir(dirs["records"])) != ["marker.json"]:
        raise PdfOpError("records dir has unexpected entries at REAL preflight")
    for name in CACHE_DIR_NAMES:
        d = dirs[name]
        if name_has_hidden_component(d.name) or not d.is_dir() or d.is_symlink() or os.listdir(d):
            raise PdfOpError(f"cache dir invalid at REAL preflight: {d}")
        if not os.access(d, os.W_OK | os.X_OK):
            raise PdfOpError(f"cache dir not writable at REAL preflight: {d}")
        if oct(stat.S_IMODE(os.lstat(d).st_mode)) != "0o775":
            raise PdfOpError(f"cache dir mode mismatch at REAL preflight: {d}")
    mp = pathlib.Path(marker_path)
    marker = load_json_regular(mp, "exclusive marker")
    if marker.get("route") != route or marker.get("exclusive") is not True:
        raise PdfOpError("marker identity/exclusive mismatch")
    if marker_ref is not None and (len(read_regular(mp, "marker")) != marker_ref["bytes"] or s256_file(mp) != marker_ref["sha256"]):
        raise PdfOpError("marker ref mismatch")
    return dirs, env, {"path": str(mp.relative_to(WS)), "absolute_path": str(mp), "bytes": len(read_regular(mp, "marker")), "sha256": s256_file(mp)}


def stage_inputs(inputs, build_dir, input_info):
    expected_files = ["main.tex", "references.bib", "jgaisurvey.sty"]
    staged = []
    for name in expected_files:
        src = inputs[name]
        dest = build_dir / name
        write_bytes_exclusive(dest, src["data"], 0o644)
        b = read_regular(dest, f"staged {name}")
        if s256_bytes(b) != src["sha256"] or len(b) != src["bytes"]:
            raise PdfOpError(f"staged input mismatch: {name}")
        st = os.lstat(dest)
        staged.append({"name": name, "path": str(dest), "bytes": len(b), "sha256": s256_bytes(b), "mode": oct(stat.S_IMODE(st.st_mode))})
    expected_entries = sorted(expected_files + list(CACHE_DIR_NAMES))
    if sorted(os.listdir(build_dir)) != expected_entries:
        raise PdfOpError(f"build dir entries mismatch after staging: {sorted(os.listdir(build_dir))} expected={expected_entries}")
    for entry in build_dir.iterdir():
        st = os.lstat(entry)
        if entry.name in expected_files:
            if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
                raise PdfOpError(f"unsafe staged input: {entry}")
        else:
            if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
                raise PdfOpError(f"unsafe cache entry: {entry}")
            if name_has_hidden_component(entry.name):
                raise PdfOpError(f"hidden cache entry: {entry}")
    return staged


def check_inputs_post(cfg, inputs):
    survey_root = CAND / cfg["survey_root_rel"]
    entries = sorted(os.listdir(survey_root))
    if entries != sorted(cfg["expected_files"]):
        raise PdfOpError(f"survey root entries changed after build: {entries}")
    out = []
    for name in cfg["expected_files"]:
        p = survey_root / name
        st = os.lstat(p)
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            raise PdfOpError(f"survey input type changed: {name}")
        b = read_regular(p, f"post input {name}")
        if b != inputs[name]["data"]:
            raise PdfOpError(f"survey input bytes changed: {name}")
        out.append({"name": name, "bytes": len(b), "sha256": s256_bytes(b), "mode": oct(stat.S_IMODE(st.st_mode))})
    return {"survey_root_entries": entries, "inputs_unchanged": True, "inputs": out}


def log_diagnostics(route, cfg, main_log_bytes, build_dir, records_dir, step_records):
    text = main_log_bytes.decode("utf-8", errors="replace")
    lines = text.splitlines()
    patterns = {
        "undefined_references_or_citations": r"LaTeX Warning: (There were undefined references|Citation .* undefined)",
        "biblatex_rerun": r"Package biblatex Warning: Please (re)?run",
        "overfull_hbox": r"Overfull \\hbox",
        "underfull_hbox": r"Underfull \\hbox",
        "missing_character": r"Missing character:",
    }
    findings = {}
    for key, pat in patterns.items():
        rx = re.compile(pat)
        matched = []
        for i, line in enumerate(lines, 1):
            if rx.search(line):
                matched.append({"line": i, "text": line[:500]})
        findings[key] = {"count": len(matched), "samples": matched[:80], "samples_truncated": max(0, len(matched) - 80)}
    weekly_blocking_keys = ["undefined_references_or_citations", "biblatex_rerun", "overfull_hbox", "underfull_hbox", "missing_character"]
    special_blocking_keys = ["undefined_references_or_citations", "biblatex_rerun", "missing_character"]
    layout_keys = ["overfull_hbox", "underfull_hbox"]
    weekly_blocking_count = sum(findings[k]["count"] for k in weekly_blocking_keys)
    special_blocking_count = sum(findings[k]["count"] for k in special_blocking_keys)
    layout_count = sum(findings[k]["count"] for k in layout_keys)
    page_matches = re.findall(r"Output written on .*?\((\d+) pages?", text, re.S)
    log_page_count = int(page_matches[-1]) if page_matches else None
    combined_parts = [text]
    for rec in step_records:
        for stream in ("stdout_path", "stderr_path"):
            p = pathlib.Path(rec[stream])
            combined_parts.append(read_regular(p, f"step {stream}").decode("utf-8", errors="replace"))
    combined = "\n".join(combined_parts)
    fatal_hits = [pat for pat in EDITORIAL_FATAL_PATTERNS if pat in combined]
    if cfg["workflow"] == "weekly":
        blocking_count = weekly_blocking_count
        workflow_status = "FAIL" if blocking_count > 0 else "PASS"
        blocking_keys = weekly_blocking_keys
        layout_finding_count = layout_count
    else:
        blocking_count = special_blocking_count
        workflow_status = "FAIL" if blocking_count > 0 or log_page_count is None else "PASS"
        blocking_keys = special_blocking_keys
        layout_finding_count = layout_count
    return {
        "route": route,
        "workflow": cfg["workflow"],
        "main_log": {"path": str((build_dir / "main.log").relative_to(WS)), "bytes": len(main_log_bytes), "sha256": s256_bytes(main_log_bytes)},
        "patterns": patterns,
        "findings": findings,
        "weekly_blocking_count": weekly_blocking_count,
        "special_blocking_count": special_blocking_count,
        "layout_finding_count": layout_count,
        "blocking_keys_for_route": blocking_keys,
        "route_blocking_count": blocking_count,
        "ci_workflow_would_fail_log_gate": workflow_status == "FAIL",
        "ci_workflow_log_status": workflow_status,
        "output_written_log_matches": page_matches,
        "log_page_count_last": log_page_count,
        "editorial_fatal_pattern_hits": fatal_hits,
        "combined_stdout_stderr_main_log_bytes": len(combined.encode("utf-8")),
    }


def strict_pypdf(pdf_path):
    from pypdf import PdfReader
    import pypdf
    pdf_bytes = read_regular(pdf_path, "built main.pdf")
    if not pdf_bytes.startswith(b"%PDF"):
        raise PdfOpError("built main.pdf lacks %PDF header")
    reader = PdfReader(str(pdf_path), strict=True)
    if reader.is_encrypted:
        raise PdfOpError("built main.pdf is encrypted")
    page_count = len(reader.pages)
    if page_count < 1:
        raise PdfOpError("built main.pdf has zero pages")
    return {
        "pypdf_version": getattr(pypdf, "__version__", "unknown"),
        "strict": True,
        "encrypted": False,
        "page_count": page_count,
        "pdf_bytes": len(pdf_bytes),
        "pdf_sha256": s256_bytes(pdf_bytes),
    }


def check_child_success(child, step_name):
    if not isinstance(child, dict):
        raise PdfOpError(f"{step_name} supervision returned non-dict")
    if child.get("exception") is not None:
        raise PdfOpError(f"{step_name} supervision exception: {child.get('exception')}")
    if child.get("timed_out"):
        raise PdfOpError(f"{step_name} timed out")
    if child.get("returncode") != 0:
        raise PdfOpError(f"{step_name} exited nonzero: {child.get('returncode')}")
    if not child.get("leader_reaped"):
        raise PdfOpError(f"{step_name} leader not reaped")
    if child.get("group_cleanup_failed"):
        raise PdfOpError(f"{step_name} group cleanup failed")
    if child.get("group_gone_after_reap") is not True:
        raise PdfOpError(f"{step_name} process group not observed gone after reap")
    if child.get("residual_members_at_normal_exit"):
        raise PdfOpError(f"{step_name} residual group members: {child.get('residual_members_at_normal_exit')}")


def build_artifacts_meta(build_dir):
    rows = []
    for entry in sorted(build_dir.iterdir(), key=lambda x: x.name):
        st = os.lstat(entry)
        kind = "file" if stat.S_ISREG(st.st_mode) else "dir" if stat.S_ISDIR(st.st_mode) else "symlink" if stat.S_ISLNK(st.st_mode) else "other"
        row = {"name": entry.name, "kind": kind, "mode": oct(stat.S_IMODE(st.st_mode)), "nlink": int(st.st_nlink), "bytes": int(st.st_size)}
        if kind == "file":
            row["sha256"] = s256_file(entry)
        elif kind == "dir":
            file_count = 0
            total_bytes = 0
            symlinks = 0
            names = []
            stack = [entry]
            while stack:
                cur = stack.pop()
                for child in sorted(cur.iterdir(), key=lambda x: x.name):
                    cst = os.lstat(child)
                    if stat.S_ISLNK(cst.st_mode):
                        symlinks += 1
                    elif stat.S_ISDIR(cst.st_mode):
                        stack.append(child)
                    elif stat.S_ISREG(cst.st_mode):
                        file_count += 1
                        total_bytes += cst.st_size
                        if len(names) < 12:
                            names.append(str(child.relative_to(entry)))
            row["tree_files"] = file_count
            row["tree_bytes"] = total_bytes
            row["tree_symlinks"] = symlinks
            row["tree_sample_names"] = names
        rows.append(row)
    return rows


def snapshot_shared_cache():
    roots = [
        pathlib.Path("/home/eariver/.TinyTeX/texmf-var"),
        pathlib.Path("/home/eariver/.TinyTeX/texmf-config"),
        pathlib.Path("/home/eariver/.TinyTeX/texmf-local"),
        pathlib.Path("/home/eariver/.cache/fontconfig"),
    ]
    entries = []
    total_bytes = 0
    for root in roots:
        if not os.path.lexists(root):
            entries.append({"path": str(root), "exists": False})
            continue
        rst = os.lstat(root)
        if stat.S_ISLNK(rst.st_mode) or not stat.S_ISDIR(rst.st_mode):
            raise PdfOpError(f"shared cache root unsafe: {root}")
        stack = [root]
        while stack:
            cur = stack.pop()
            for child in sorted(cur.iterdir(), key=lambda x: x.name):
                cst = os.lstat(child)
                rel = str(child.relative_to(root))
                if stat.S_ISLNK(cst.st_mode):
                    entries.append({"root": str(root), "rel": rel, "kind": "link", "mode": oct(stat.S_IMODE(cst.st_mode))})
                elif stat.S_ISDIR(cst.st_mode):
                    entries.append({"root": str(root), "rel": rel, "kind": "dir", "mode": oct(stat.S_IMODE(cst.st_mode)), "mtime_ns": int(cst.st_mtime_ns)})
                    stack.append(child)
                elif stat.S_ISREG(cst.st_mode):
                    total_bytes += cst.st_size
                    entries.append({"root": str(root), "rel": rel, "kind": "file", "mode": oct(stat.S_IMODE(cst.st_mode)), "bytes": int(cst.st_size), "mtime_ns": int(cst.st_mtime_ns), "sha256": s256_file(child)})
                else:
                    entries.append({"root": str(root), "rel": rel, "kind": "other", "mode": oct(stat.S_IMODE(cst.st_mode))})
    entries.sort(key=lambda x: (x["root"], x.get("rel", ""), x["kind"]))
    return {"entries": entries, "digest": jdigest(entries), "total_bytes": total_bytes, "entry_count": len(entries)}


def run_route(route, runtime_arg):
    cfg = ROUTES[route]
    plan = load_json_regular(PLAN_PATH, "source-operation plan")
    runtime = pathlib.Path(runtime_arg)
    record_paths = {
        "data": PDFOP / f"{route}-DATA.json",
        "real": PDFOP / f"{route}-REAL.json",
        "result": PDFOP / f"{route}-result.json",
        "ci": PDFOP / f"{route}-ci-diagnostics.json",
        "summary": PDFOP / f"{route}-summary.log",
    }
    for label, p in record_paths.items():
        if os.path.lexists(p):
            raise PdfOpError(f"packet record already exists for {route}: {label} {p}")
    started_utc = utc()
    start_mono = time.monotonic()
    stage = "init"
    failure = None
    result = None
    partial_steps = []
    try:
        stage = "DATA"
        shared_pre = snapshot_shared_cache()
        mod, checks, inputs = collect_checks(route, cfg, plan)
        checks_digest = jdigest(checks)
        data_obj = {
            "schema": "rephase-1-reader-pdf-data-preflight-v2",
            "status": "DATA_PASS",
            "route": route,
            "utc": utc(),
            "runtime": str(runtime),
            "checks_digest": checks_digest,
            "checks": checks,
            "shared_cache_pre_digest": shared_pre["digest"],
            "shared_cache_pre": {k: shared_pre[k] for k in ("digest", "total_bytes", "entry_count")},
        }
        data_ref = write_json_exclusive(record_paths["data"], data_obj)
        stage = "marker/runtime"
        runtime, dirs, env, marker_ref = create_runtime(runtime, route, {"path": str(record_paths["data"].relative_to(WS)), "bytes": data_ref["bytes"], "sha256": data_ref["sha256"]})
        stage = "REAL"
        mod2, checks2, inputs2 = collect_checks(route, cfg, plan)
        if jdigest(checks2) != checks_digest or inputs2["main.tex"]["sha256"] != inputs["main.tex"]["sha256"]:
            raise PdfOpError("REAL preflight differs from DATA preflight")
        dirs2, env2, marker2 = validate_runtime_for_real(runtime, route, marker_ref["absolute_path"], marker_ref)
        if env2 != env:
            raise PdfOpError("REAL env differs from DATA runtime env")
        real_obj = {
            "schema": "rephase-1-reader-pdf-real-preflight-v2",
            "status": "REAL_PREFLIGHT_PASS",
            "route": route,
            "utc": utc(),
            "runtime": str(runtime),
            "checks_digest": checks_digest,
            "identical_to_DATA": True,
            "marker": marker_ref,
            "runtime_dirs": {k: str(v) for k, v in dirs2.items()},
            "env": env2,
            "shared_cache_pre_digest": shared_pre["digest"],
        }
        real_ref = write_json_exclusive(record_paths["real"], real_obj)
        stage = "stage-inputs"
        staged = stage_inputs(inputs2, dirs2["build"], checks2["inputs"])
        stage = "build"
        step_specs = [
            ("00-lualatex", [str(LUALATEX), "-synctex=1", "-interaction=nonstopmode", "-file-line-error", "-halt-on-error", "main.tex"]),
            ("01-biber", [str(BIBER), "main"]),
            ("02-lualatex", [str(LUALATEX), "-synctex=1", "-interaction=nonstopmode", "-file-line-error", "-halt-on-error", "main.tex"]),
            ("03-lualatex", [str(LUALATEX), "-synctex=1", "-interaction=nonstopmode", "-file-line-error", "-halt-on-error", "main.tex"]),
        ]
        step_records = []
        partial_steps = step_records
        for idx, (name, argv) in enumerate(step_specs):
            stage = f"step:{name}"
            stdout_path = dirs2["records"] / f"{name}.stdout.log"
            stderr_path = dirs2["records"] / f"{name}.stderr.log"
            supervision_path = dirs2["records"] / f"{name}-supervision.json"
            t0 = time.monotonic()
            child = mod2.run_supervised(argv, dirs2["build"], env2, str(stdout_path), str(stderr_path), str(supervision_path), 1200, 5)
            elapsed = round(time.monotonic() - t0, 3)
            rec = {
                "step": name,
                "fixed_step": FIXED_STEPS[idx],
                "executed_argv": argv,
                "cwd": str(dirs2["build"]),
                "elapsed_sec": elapsed,
                "returncode": child.get("returncode") if isinstance(child, dict) else None,
                "timed_out": child.get("timed_out") if isinstance(child, dict) else None,
                "exception": child.get("exception") if isinstance(child, dict) else None,
                "started_utc": child.get("started_utc") if isinstance(child, dict) else None,
                "ended_utc": child.get("ended_utc") if isinstance(child, dict) else None,
                "leader_reaped": child.get("leader_reaped") if isinstance(child, dict) else None,
                "group_gone_after_reap": child.get("group_gone_after_reap") if isinstance(child, dict) else None,
                "group_cleanup_failed": child.get("group_cleanup_failed") if isinstance(child, dict) else None,
                "kill_sent": child.get("kill_sent") if isinstance(child, dict) else None,
                "term_sent": child.get("term_sent") if isinstance(child, dict) else None,
                "residual_members_at_normal_exit": child.get("residual_members_at_normal_exit") if isinstance(child, dict) else None,
                "stdout_path": str(stdout_path),
                "stdout_rel": str(stdout_path.relative_to(WS)),
                "stdout_bytes": stdout_path.stat().st_size if stdout_path.exists() else None,
                "stdout_sha256": s256_file(stdout_path) if stdout_path.exists() else None,
                "stderr_path": str(stderr_path),
                "stderr_rel": str(stderr_path.relative_to(WS)),
                "stderr_bytes": stderr_path.stat().st_size if stderr_path.exists() else None,
                "stderr_sha256": s256_file(stderr_path) if stderr_path.exists() else None,
                "supervision_path": str(supervision_path),
                "supervision_rel": str(supervision_path.relative_to(WS)),
                "supervision_bytes": supervision_path.stat().st_size if supervision_path.exists() else None,
                "supervision_sha256": s256_file(supervision_path) if supervision_path.exists() else None,
            }
            step_records.append(rec)
            check_child_success(child, name)
        stage = "outputs"
        pdf_path = dirs2["build"] / "main.pdf"
        log_path = dirs2["build"] / "main.log"
        for label, p in (("main.pdf", pdf_path), ("main.log", log_path)):
            st = os.lstat(p)
            if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode) or st.st_size < 1:
                raise PdfOpError(f"built {label} missing/empty/unsafe")
        pdf_info = strict_pypdf(pdf_path)
        log_bytes = read_regular(log_path, "built main.log")
        diag = log_diagnostics(route, cfg, log_bytes, dirs2["build"], dirs2["records"], step_records)
        digest_text = f"{pdf_info['pdf_sha256']}  main.pdf\n".encode("utf-8")
        digest_path = dirs2["build"] / "main.pdf.sha256"
        write_bytes_exclusive(digest_path, digest_text, 0o644)
        diag["route_workflow_status"] = diag["ci_workflow_log_status"]
        ci_ref = write_json_exclusive(record_paths["ci"], diag)
        post_inputs = check_inputs_post(cfg, inputs2)
        shared_post = snapshot_shared_cache()
        if shared_post["digest"] != shared_pre["digest"]:
            raise PdfOpError("shared TinyTeX/home cache changed during build")
        stage = "complete"
        elapsed_total = round(time.monotonic() - start_mono, 3)
        result = {
            "schema": "rephase-1-reader-pdf-diagnostic-result-v2",
            "status": "PDF_ASSEMBLED",
            "compilation_status": "STEPS_COMPLETED",
            "log_qa_status": diag["ci_workflow_log_status"],
            "log_qa_only_failure": diag["ci_workflow_log_status"] == "FAIL",
            "job_success": True,
            "editorial_acceptance": False,
            "route": route,
            "issue_id": cfg["issue_id"],
            "route_name": cfg["route"],
            "profile": cfg["profile"],
            "started_utc": started_utc,
            "finished_utc": utc(),
            "elapsed_sec": elapsed_total,
            "runtime_root": str(runtime),
            "packet_records": {
                "DATA": {"path": str(record_paths["data"].relative_to(WS)), "bytes": data_ref["bytes"], "sha256": data_ref["sha256"]},
                "REAL": {"path": str(record_paths["real"].relative_to(WS)), "bytes": real_ref["bytes"], "sha256": real_ref["sha256"]},
                "CI_DIAGNOSTICS": ci_ref,
            },
            "marker": marker_ref,
            "checks_digest": checks_digest,
            "data_real_identical": True,
            "recipe": {
                "kind": "fixed four-step direct recipe",
                "fixed_steps": FIXED_STEPS,
                "executed_absolute_argv": [r["executed_argv"] for r in step_records],
                "cwd": str(dirs2["build"]),
                "env": env2,
                "source_date_epoch": int(SOURCE_DATE_EPOCH),
                "tool_timestamp_utc": TOOL_TIMESTAMP_UTC,
            },
            "lua_path_handling": checks2["lua_path_handling"],
            "shared_cache_unchanged": True,
            "shared_cache_pre_digest": shared_pre["digest"],
            "shared_cache_post_digest": shared_post["digest"],
            "helper": checks2["helper"],
            "source_operation": checks2["source_operation"],
            "toolchain": checks2["toolchain"],
            "inputs": checks2["inputs"],
            "safety_scan": checks2["inputs"]["safety_scan"],
            "staged_inputs": staged,
            "steps": step_records,
            "build_dir": str(dirs2["build"]),
            "build_artifacts": build_artifacts_meta(dirs2["build"]),
            "outputs": {
                "publication_pdf_path": str(pdf_path),
                "publication_pdf_rel_to_ws": str(pdf_path.relative_to(WS)),
                "publication_pdf_sha256": pdf_info["pdf_sha256"],
                "publication_pdf_bytes": pdf_info["pdf_bytes"],
                "build_log_path": str(log_path),
                "build_log_rel_to_ws": str(log_path.relative_to(WS)),
                "build_log_sha256": s256_bytes(log_bytes),
                "build_log_bytes": len(log_bytes),
                "pdf_digest_path": str(digest_path),
                "pdf_digest_sha256": s256_bytes(digest_text),
                "pdf_digest_bytes": len(digest_text),
                "pdf_digest_content": digest_text.decode("utf-8"),
                "strict_pypdf": pdf_info,
            },
            "strict_pypdf_page_count": pdf_info["page_count"],
            "ci_diagnostics_ref": ci_ref,
            "ci_summary": {
                "workflow": diag["workflow"],
                "route_blocking_count": diag["route_blocking_count"],
                "weekly_blocking_count": diag["weekly_blocking_count"],
                "special_blocking_count": diag["special_blocking_count"],
                "layout_finding_count": diag["layout_finding_count"],
                "ci_workflow_log_status": diag["ci_workflow_log_status"],
                "log_page_count_last": diag["log_page_count_last"],
                "editorial_fatal_pattern_hits": diag["editorial_fatal_pattern_hits"],
            },
            "post_input_checks": post_inputs,
            "error": None,
        }
        summary_lines = [
            f"route={route} issue={cfg['issue_id']} status={result['status']} compilation_status={result['compilation_status']} log_qa_status={result['log_qa_status']}",
            f"started_utc={result['started_utc']} finished_utc={result['finished_utc']} elapsed_sec={result['elapsed_sec']}",
            f"runtime_root={runtime}",
            f"pdf_path={pdf_path}",
            f"log_path={log_path}",
            f"pdf_sha256={pdf_info['pdf_sha256']} pdf_bytes={pdf_info['pdf_bytes']} strict_pypdf_page_count={pdf_info['page_count']}",
            f"log_sha256={s256_bytes(log_bytes)} log_bytes={len(log_bytes)}",
            f"ci_workflow={diag['workflow']} ci_workflow_log_status={diag['ci_workflow_log_status']} route_blocking_count={diag['route_blocking_count']} layout_finding_count={diag['layout_finding_count']} log_page_count_last={diag['log_page_count_last']}",
            f"editorial_fatal_pattern_hits={diag['editorial_fatal_pattern_hits']}",
            f"shared_cache_unchanged={result['shared_cache_unchanged']} pre={shared_pre['digest']} post={shared_post['digest']}",
        ]
        for r in step_records:
            summary_lines.append(f"step={r['step']} rc={r['returncode']} elapsed_sec={r['elapsed_sec']} timed_out={r['timed_out']} stdout_bytes={r['stdout_bytes']} stderr_bytes={r['stderr_bytes']} supervision={r['supervision_rel']}")
        write_bytes_exclusive(record_paths["summary"], ("\n".join(summary_lines) + "\n").encode("utf-8"), 0o664)
        write_json_exclusive(record_paths["result"], result)
        print(json.dumps({
            "route": route,
            "status": result["status"],
            "compilation_status": result["compilation_status"],
            "log_qa_status": result["log_qa_status"],
            "runtime_root": str(runtime),
            "result_path": str(record_paths["result"].relative_to(WS)),
            "pdf_sha256": pdf_info["pdf_sha256"],
            "pdf_bytes": pdf_info["pdf_bytes"],
            "strict_pypdf_page_count": pdf_info["page_count"],
            "elapsed_sec": elapsed_total,
            "steps": [{"step": r["step"], "returncode": r["returncode"], "elapsed_sec": r["elapsed_sec"], "stdout_bytes": r["stdout_bytes"], "stderr_bytes": r["stderr_bytes"]} for r in step_records],
            "ci_workflow_log_status": diag["ci_workflow_log_status"],
            "route_blocking_count": diag["route_blocking_count"],
            "layout_finding_count": diag["layout_finding_count"],
        }, ensure_ascii=False, indent=2))
        return 0
    except BaseException as exc:
        if failure is None:
            failure = {
                "type": type(exc).__name__,
                "message": str(exc),
                "traceback": traceback.format_exc(),
                "stage": stage,
            }
        compilation_failed = stage.startswith("step:") or stage in ("outputs", "complete")
        fail_status = "PDF_COMPILATION_FAILED" if compilation_failed else "PDF_DIAGNOSTIC_FAILED"
        partial = None
        try:
            partial = {
                "runtime_root": str(runtime),
                "existing_runtime": os.path.lexists(runtime),
                "packet_existing": {k: os.path.lexists(v) for k, v in record_paths.items()},
            }
            if record_paths["result"].exists():
                partial["result_exists"] = True
        except Exception:
            pass
        failure_obj = {
            "schema": "rephase-1-reader-pdf-diagnostic-result-v2",
            "status": fail_status,
            "compilation_status": "FAILED" if compilation_failed else "NOT_STARTED",
            "log_qa_status": "NOT_EVALUATED",
            "job_success": False,
            "editorial_acceptance": False,
            "route": route,
            "issue_id": cfg["issue_id"],
            "route_name": cfg["route"],
            "profile": cfg["profile"],
            "started_utc": started_utc,
            "finished_utc": utc(),
            "elapsed_sec": round(time.monotonic() - start_mono, 3),
            "runtime_root": str(runtime),
            "failure_stage": stage,
            "error": failure,
            "steps": partial_steps,
            "partial": partial,
        }
        try:
            if not os.path.lexists(record_paths["result"]):
                write_json_exclusive(record_paths["result"], failure_obj)
        except BaseException as wexc:
            failure_obj["write_failure_error"] = f"{type(wexc).__name__}: {wexc}"
        try:
            print(json.dumps({
                "route": route,
                "status": fail_status,
                "compilation_status": failure_obj["compilation_status"],
                "log_qa_status": failure_obj["log_qa_status"],
                "stage": stage,
                "error": f"{type(exc).__name__}: {exc}",
                "runtime_root": str(runtime),
                "result_path": str(record_paths["result"].relative_to(WS)),
            }, ensure_ascii=False, indent=2))
        except Exception:
            pass
        return 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["run"])
    ap.add_argument("--route", required=True, choices=["W34", "SP"])
    ap.add_argument("--runtime", required=True)
    args = ap.parse_args()
    os.umask(0o002)
    if not PDFOP.is_dir() or PDFOP.is_symlink():
        raise SystemExit("pdf-operation packet directory missing or unsafe")
    return run_route(args.route, args.runtime)


if __name__ == "__main__":
    sys.exit(main())
