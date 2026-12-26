#!/usr/bin/env python3
import argparse
import ast
import datetime as dt
import hashlib
import importlib
import importlib.util
import inspect
import json
import os
import pathlib
import re
import stat
import sys
import time
import traceback

PYTHON_B_FLAG = bool(sys.flags.dont_write_bytecode)
sys.dont_write_bytecode = True

SCRIPT = pathlib.Path(__file__).resolve()
WS = SCRIPT.parents[3]
RUNTIME_PARENT = WS / ".rephase-1-editorial-runtime"
HELPER_PATH = SCRIPT.parents[2] / "rephase-1-reader-source-20261226/source-operation-v2/code/source_supervisor.py"
HELPER_SHA256 = "ee776428e0bbfa20e01fdaf6ac2338a599ae2819cda6a8c400d5b4f9f6c76f66"
V5_BLOCK_PINS = {
    "PrepError": "13e0635335c13d5dfc99245883c2e6146da90c920d7eccc07432dac4bf379f96",
    "_observe_group_after_reap": "45d3937e9f8816b45d89fe872d625ed024d99ac11b3213a2fb1dfdabc34ff797",
    "_observe_leader": "ccf46cce644598df0b5649253a91594d4143cf99f9b722c7b36a809d8594b27f",
    "_proc_group_members": "5e2119c23a28a45b93e4b8d29d97ddf169443efa1d54c838d5d77c6618ef54e3",
    "_proc_live_members": "e8ef4b35c79a5f4cbb199d836366a577c6e3fce921b75a03e704132feb53dcab",
    "run_supervised": "d016c4bff4328da3a3cf06c3656d672ed573b08d1be089fa2c80bcd476bd083e",
    "s256_file": "1ad5b51d93ca3b6e97275d987a958104a2408ddb87fe18724d5f694f968bbdd0",
    "utc": "998daeed48de9ebad96104713ab9a26b62528115d94e6a9726216631473736a7",
    "write_json_replace": "ded3c6c66943e1ed851dc283d90272ece1f88e9c99200994bb67588dbc69bcb5",
    "write_json_x": "ba63268b80eb5f5bbb9f2b8163c9fc21e2c3341dfe508e650162161398fb220d",
}
ALLOWED_HELPER_IMPORTS = {"__future__", "argparse", "ast", "datetime", "hashlib", "json", "os", "pathlib", "signal", "stat", "subprocess", "sys", "time", "traceback"}
FORBIDDEN_HELPER_NAMES = {"cmd_plan", "cmd_data_preflight", "cmd_smoke", "cmd_execute", "execute_plan", "verify_route_post", "verify_sp_data"}
TINYTEX_ROOT = pathlib.Path("/home/eariver/.TinyTeX")
TEX_BIN = TINYTEX_ROOT / "bin/x86_64-linux"
LUALATEX, BIBER = TEX_BIN / "lualatex", TEX_BIN / "biber"
LUALATEX_FMT = TINYTEX_ROOT / "texmf-var/web2c/luahbtex/lualatex.fmt"
TINYTEX_RELEASE = TINYTEX_ROOT / "release-texlive.txt"
LUA_FILE_IS_WRITABLE_SRC = TINYTEX_ROOT / "texmf-dist/tex/luatex/luaotfload/fontloader-l-file.lua"
LUA_CACHE_GEN_SRC = TINYTEX_ROOT / "texmf-dist/tex/luatex/luaotfload/fontloader-basics-gen.lua"
STYLE_REL = "templates/survey/jgaisurvey.sty"
SOURCE_DATE_EPOCH, TOOL_TIMESTAMP_UTC = "1798122979", "2026-12-24T14:36:19Z"
CACHE_DIR_NAMES = ("home", "tmp", "xdg-cache", "xdg-config", "texmfhome", "texmfvar", "texmfconfig", "texcache")
WRITABLE_ENV_KEYS = ("HOME", "TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "TEXMFHOME", "TEXMFVAR", "TEXMFCONFIG", "TEXMFCACHE")
FIXED_STEPS = [
    "lualatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex",
    "biber main",
    "lualatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex",
    "lualatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex",
]
STEP_NAMES = ("00-lualatex", "01-biber", "02-lualatex", "03-lualatex")
LUALATEX_ARGV = [str(LUALATEX), "-synctex=1", "-interaction=nonstopmode", "-file-line-error", "-halt-on-error", "main.tex"]
STEP_ARGS = (LUALATEX_ARGV, [str(BIBER), "main"], LUALATEX_ARGV, LUALATEX_ARGV)
EDITORIAL_FATAL_PATTERNS = ("! Undefined control sequence", "! Emergency stop", "! Fatal error", "! LaTeX Error", "No pages of output", "Latexmk: Errors", "Biber error", "Undefined control sequence", "Emergency stop", "Fatal error occurred")
LOG_PATTERNS = {
    "undefined_references_or_citations": r"LaTeX Warning: (There were undefined references|Citation .* undefined)",
    "biblatex_rerun": r"Package biblatex Warning: Please (re)?run",
    "missing_character": r"Missing character:",
    "overfull_hbox": r"Overfull \\hbox",
    "underfull_hbox": r"Underfull \\hbox",
    "overfull_vbox": r"Overfull \\vbox",
    "underfull_vbox": r"Underfull \\vbox",
}
WEEKLY_BLOCKING_KEYS = ["undefined_references_or_citations", "biblatex_rerun", "overfull_hbox", "underfull_hbox", "missing_character"]
SPECIAL_BLOCKING_KEYS = ["undefined_references_or_citations", "biblatex_rerun", "missing_character"]
LAYOUT_KEYS = ["overfull_hbox", "underfull_hbox", "overfull_vbox", "underfull_vbox"]
ROUTE_BLOCKING_KEYS = {"weekly": WEEKLY_BLOCKING_KEYS, "special": SPECIAL_BLOCKING_KEYS}
EXPECTED_SIGNATURES = {"render_main": ("surface",), "render_bibliography": ("surface",), "validate_generated_closure": ("main_text", "style_text")}
ROUTES = {
    "weekly": {"issue_id": "2026-W34", "route": "WEEKLY_GENERATED_V2", "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE", "module": "scripts/survey_weekly_derivation_v2.py", "module_import": "scripts.survey_weekly_derivation_v2", "input_rel": "sources/2026-W34/publication/v2/reader-surface-input-v2.json", "survey_root_rel": "surveys/weekly/2026-W34", "workflow": "weekly"},
    "special": {"issue_id": "SP-efficient-llm-2026", "route": "LONGFORM_GENERATED_V1", "research_profile": "THEMATIC", "publication_profile": "LONGFORM_SPECIAL", "module": "scripts/survey_longform_generated_v2.py", "module_import": "scripts.survey_longform_generated_v2", "input_rel": "sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json", "survey_root_rel": "surveys/special/efficient-llm-2026", "workflow": "special"},
}
ROUTE_ALIASES = {"weekly": "weekly", "w34": "weekly", "special": "special", "sp": "special"}
MAIN_FORBIDDEN = ("input", "include", "includegraphics", "includepdf", "import", "subimport", "openin", "openout", "openfile", "closein", "closeout", "read", "write", "write18", "immediate", "special", "directlua", "latelua", "luaexec", "shellescape", "primitive", "pdfprimitive", "csname", "endcsname", "catcode", "uccode", "lccode", "everyjob", "output", "jobname", "def", "edef", "gdef", "xdef", "let", "futurelet", "lstinputlisting", "verbatiminput", "verbatim", "openout_any", "openin_any")
STYLE_FORBIDDEN = ("input", "include", "includegraphics", "includepdf", "import", "subimport", "openin", "openout", "openfile", "closein", "closeout", "read", "write", "write18", "immediate", "special", "directlua", "latelua", "luaexec", "shellescape", "primitive", "pdfprimitive", "everyjob", "output", "jobname", "lstinputlisting", "verbatiminput")


class SmokeError(RuntimeError):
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
    try:
        st = os.lstat(p)
    except FileNotFoundError as exc:
        raise SmokeError(f"{label} missing: {p}") from exc
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise SmokeError(f"{label} missing/symlink/nonregular/nlink: {p}")
    return p.read_bytes()


def assert_real_dir(path, label):
    p = pathlib.Path(path)
    try:
        st = os.lstat(p)
    except FileNotFoundError as exc:
        raise SmokeError(f"{label} missing: {p}") from exc
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
        raise SmokeError(f"{label} missing/symlink/non-directory: {p}")


def assert_no_symlink_components(path, root, label):
    p = pathlib.Path(path)
    try:
        rel = p.relative_to(root)
    except ValueError as exc:
        raise SmokeError(f"{label} escapes root: {p}") from exc
    cur = root
    for part in rel.parts:
        if part in ("", ".", ".."):
            raise SmokeError(f"{label} has unsafe component: {part!r}")
        cur = cur / part
        try:
            st = os.lstat(cur)
        except FileNotFoundError as exc:
            raise SmokeError(f"{label} missing: {cur}") from exc
        if stat.S_ISLNK(st.st_mode):
            raise SmokeError(f"{label} has symlink component: {cur}")


def read_root_regular(root, rel, label):
    rel_path = pathlib.Path(rel)
    if rel_path.is_absolute() or any(part in ("", ".", "..") for part in rel_path.parts):
        raise SmokeError(f"{label} relative path invalid: {rel}")
    p = root / rel_path
    assert_no_symlink_components(p, root, label)
    st = os.lstat(p)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise SmokeError(f"{label} missing/symlink/nonregular/nlink: {p}")
    return p.read_bytes(), p


def write_bytes_exclusive(path, data, mode=0o664):
    p = pathlib.Path(path)
    assert_real_dir(p.parent, f"parent of {p}")
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), mode)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise SmokeError(f"short write {p}")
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


def load_strict_json_bytes(data, label):
    def reject_dupes(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise SmokeError(f"{label} duplicate JSON key: {key!r}")
            out[key] = value
        return out

    def reject_constant(value):
        raise SmokeError(f"{label} invalid JSON constant: {value}")

    try:
        obj = json.loads(data.decode("utf-8"), object_pairs_hook=reject_dupes, parse_constant=reject_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SmokeError(f"{label} invalid JSON/UTF-8: {exc}") from exc
    if not isinstance(obj, dict):
        raise SmokeError(f"{label} must be a JSON object")
    return obj


def pyc_snapshot(root):
    scripts = root / "scripts"
    if not scripts.is_dir():
        return set()
    return {str(p.relative_to(root)) for p in list(scripts.rglob("*.pyc")) + list(scripts.rglob("__pycache__"))}


def verify_helper_source():
    hb = read_regular(HELPER_PATH, "verified supervisor helper")
    hsha = s256_bytes(hb)
    if hsha != HELPER_SHA256:
        raise SmokeError(f"supervisor helper file sha256 mismatch: {hsha}")
    text = hb.decode("utf-8")
    tree, lines = ast.parse(text), text.splitlines()
    found, forbidden, imports = {}, [], set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            if node.name in V5_BLOCK_PINS:
                found[node.name] = s256_bytes("\n".join(lines[node.lineno - 1 : node.end_lineno]).encode("utf-8"))
            if node.name in FORBIDDEN_HELPER_NAMES:
                forbidden.append(node.name)
        elif isinstance(node, ast.Import):
            imports.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
    if found != V5_BLOCK_PINS:
        raise SmokeError(f"supervisor v5 block pin mismatch: {found}")
    if forbidden:
        raise SmokeError(f"old supervisor runner functions present: {sorted(forbidden)}")
    if not imports <= ALLOWED_HELPER_IMPORTS:
        raise SmokeError(f"supervisor helper unexpected imports: {sorted(imports - ALLOWED_HELPER_IMPORTS)}")
    return {"path": str(HELPER_PATH), "bytes": len(hb), "sha256": hsha, "v5_blocks_verified": True, "old_runner_functions_absent": True, "loaded_helper_name": "run_supervised"}


def load_supervised_helper():
    info = verify_helper_source()
    name = "pinned_render_smoke_supervisor"
    if name in sys.modules:
        del sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, str(HELPER_PATH))
    if spec is None or spec.loader is None:
        raise SmokeError("cannot load verified supervisor helper spec")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    if s256_file(mod.__file__) != HELPER_SHA256:
        raise SmokeError("loaded supervisor helper bytes mismatch")
    return mod, info


def verify_toolchain():
    try:
        lualatex_st = os.lstat(LUALATEX)
    except FileNotFoundError as exc:
        raise SmokeError(f"lualatex missing: {LUALATEX}") from exc
    link = stat.S_ISLNK(lualatex_st.st_mode)
    lualatex_real = pathlib.Path(os.path.realpath(LUALATEX))
    if stat.S_ISLNK(os.lstat(lualatex_real).st_mode) or not stat.S_ISREG(os.lstat(lualatex_real).st_mode):
        raise SmokeError("lualatex real target not regular")
    biber_real = pathlib.Path(os.path.realpath(BIBER))
    if stat.S_ISLNK(os.lstat(biber_real).st_mode) or not stat.S_ISREG(os.lstat(biber_real).st_mode):
        raise SmokeError("biber real target not regular")
    release_text = read_regular(TINYTEX_RELEASE, "TinyTeX release").decode("utf-8", errors="replace")
    if "version 2026" not in release_text:
        raise SmokeError("TinyTeX release not 2026")
    try:
        import pypdf
    except Exception as exc:
        raise SmokeError(f"pypdf import unavailable: {exc}") from exc
    return {
        "tinytex_root": str(TINYTEX_ROOT), "release_line": release_text.splitlines()[0] if release_text else "",
        "lualatex": {"invocation_path": str(LUALATEX), "lstat_symlink": link, "link_target": os.readlink(LUALATEX) if link else None, "real_path": str(lualatex_real), "real_bytes": os.lstat(lualatex_real).st_size, "real_sha256": s256_file(lualatex_real)},
        "biber": {"path": str(BIBER), "real_path": str(biber_real), "bytes": os.lstat(biber_real).st_size, "sha256": s256_file(biber_real)},
        "lualatex_format": {"path": str(LUALATEX_FMT), "bytes": os.lstat(LUALATEX_FMT).st_size, "sha256": s256_file(LUALATEX_FMT)},
        "pypdf_version": getattr(pypdf, "__version__", "unknown"),
    }


def inspect_lua_path_handling():
    lf_bytes = read_regular(LUA_FILE_IS_WRITABLE_SRC, "luaotfload l-file")
    cg_bytes = read_regular(LUA_CACHE_GEN_SRC, "luaotfload basics-gen")
    lf_text, cg_text = lf_bytes.decode("utf-8"), cg_bytes.decode("utf-8")
    checks = {
        "has_lfs_iswritablefile_branch": "lfs.iswritablefile" in lf_text,
        "has_io_open_fallback": 'name .. "/m_t_x_t_e_s_t.tmp"' in lf_text,
        "has_is_writable_assignment": "file.is_writable = lfs.iswritablefile" in lf_text,
        "cache_reads_TEXMFCACHE": "$TEXMFCACHE" in cg_text,
        "cache_uses_file_is_writable": "file.is_writable(cachepath)" in cg_text,
    }
    if not all(checks.values()):
        raise SmokeError(f"luaotfload path handling inspection failed: {checks}")
    return {"checks": checks, "file_is_writable_source": {"path": str(LUA_FILE_IS_WRITABLE_SRC), "sha256": s256_bytes(lf_bytes)}, "cache_generation_source": {"path": str(LUA_CACHE_GEN_SRC), "sha256": s256_bytes(cg_bytes)}, "texmf_cache_env": "./texcache"}


def validate_relative_writable_env(env):
    for key in WRITABLE_ENV_KEYS:
        value = env.get(key)
        if not isinstance(value, str) or not value.startswith("./"):
            raise SmokeError(f"writable env path not relative ./: {key}={value!r}")
        parts = value.split("/")
        if len(parts) != 2 or not parts[1] or parts[1].startswith(".") or any(ch in value for ch in "\\\x00\n \t"):
            raise SmokeError(f"writable env path unsafe: {key}={value!r}")
    if env.get("TEXMFCACHE") != "./texcache" or env.get("shell_escape") != "f" or env.get("openout_any") != "p":
        raise SmokeError("TEXMFCACHE/shell_escape/openout_any policy mismatch")
    return {k: env[k] for k in WRITABLE_ENV_KEYS}


def runtime_layout(job):
    build, records = job / "build", job / "records"
    return build, records, {name: build / name for name in CACHE_DIR_NAMES}


def env_for_job(job):
    build, records, cache_dirs = runtime_layout(job)
    dirs = {"build": build, "records": records, **cache_dirs}
    env = {
        "PATH": f"{TEX_BIN}:/usr/bin:/bin", "HOME": "./home", "TMPDIR": "./tmp", "TMP": "./tmp", "TEMP": "./tmp",
        "XDG_CACHE_HOME": "./xdg-cache", "XDG_CONFIG_HOME": "./xdg-config", "TEXMFHOME": "./texmfhome",
        "TEXMFVAR": "./texmfvar", "TEXMFCONFIG": "./texmfconfig", "TEXMFCACHE": "./texcache",
        "SOURCE_DATE_EPOCH": SOURCE_DATE_EPOCH, "FORCE_SOURCE_DATE": "1", "TZ": "UTC", "LANG": "C", "LC_ALL": "C",
        "shell_escape": "f", "openout_any": "p", "PYTHONDONTWRITEBYTECODE": "1", "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_TERMINAL_PROMPT": "0",
        "GIT_ASKPASS": "/bin/false", "GIT_SSH_COMMAND": "/bin/false", "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0",
    }
    validate_relative_writable_env(env)
    return dirs, env


def validate_root_arg(arg):
    p = pathlib.Path(arg)
    if not p.is_absolute():
        p = pathlib.Path.cwd() / p
    if not os.path.lexists(p):
        raise SmokeError(f"root missing: {p}")
    st = os.lstat(p)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
        raise SmokeError(f"root must be a real directory, not symlink: {p}")
    root = p.resolve(strict=True)
    assert_real_dir(root, "resolved root")
    return root


def validate_job_arg(arg, root):
    p = pathlib.Path(arg)
    if not p.is_absolute():
        p = pathlib.Path.cwd() / p
    p = pathlib.Path(os.path.abspath(p))
    assert_real_dir(RUNTIME_PARENT, "runtime parent")
    runtime_parent = RUNTIME_PARENT.resolve(strict=True)
    if p == runtime_parent or runtime_parent not in p.parents:
        raise SmokeError(f"job must be under {runtime_parent}: {p}")
    parent = p.parent
    if parent != runtime_parent and runtime_parent not in parent.parents:
        raise SmokeError(f"job parent escapes runtime parent: {parent}")
    cur = runtime_parent
    for part in parent.relative_to(runtime_parent).parts:
        cur = cur / part
        try:
            st = os.lstat(cur)
        except FileNotFoundError as exc:
            raise SmokeError(f"job parent missing: {cur}") from exc
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
            raise SmokeError(f"job parent component is symlink/non-directory: {cur}")
    if p.parent.resolve(strict=True) != parent:
        raise SmokeError("job parent realpath mismatch")
    ancestor = parent
    while True:
        if os.path.lexists(ancestor / ".git"):
            raise SmokeError(f"job path must not be inside a Git worktree/candidate root: {ancestor}")
        if ancestor == runtime_parent:
            break
        ancestor = ancestor.parent
    if os.path.lexists(p):
        raise SmokeError(f"job path already exists (must be fresh): {p}")
    root_r = root.resolve(strict=True)
    if p == root_r or p in root_r.parents or root_r in p.parents:
        raise SmokeError("job path conflicts with root")
    return p


def create_job(job):
    try:
        os.mkdir(job, 0o775)
    except FileExistsError as exc:
        raise SmokeError(f"job path exists: {job}") from exc
    assert_real_dir(job, "job root")
    if pathlib.Path(os.path.realpath(job)) != job:
        raise SmokeError("job realpath mismatch")
    for name in ("records", "inputs"):
        os.mkdir(job / name, 0o775)
        assert_real_dir(job / name, f"job {name}")
        if os.listdir(job / name):
            raise SmokeError(f"job {name} not empty after creation")


def create_runtime_dirs(job):
    build, records, cache_dirs = runtime_layout(job)
    if os.path.lexists(build):
        raise SmokeError(f"runtime build already exists: {build}")
    os.mkdir(build, 0o775)
    assert_real_dir(build, "runtime build")
    for name in CACHE_DIR_NAMES:
        d = cache_dirs[name]
        os.mkdir(d, 0o775)
        assert_real_dir(d, f"cache dir {name}")
        if not d.name or d.name.startswith(".") or ".." in d.name or os.listdir(d) or not os.access(d, os.W_OK | os.X_OK):
            raise SmokeError(f"cache dir invalid: {d}")
        if oct(stat.S_IMODE(os.lstat(d).st_mode)) != "0o775":
            raise SmokeError(f"cache dir mode mismatch: {d}")
    if sorted(os.listdir(build)) != sorted(CACHE_DIR_NAMES):
        raise SmokeError(f"build dir creation mismatch: {sorted(os.listdir(build))}")
    return build, records, cache_dirs


def validate_runtime_for_real(job, route_key):
    assert_real_dir(job, "job root")
    if pathlib.Path(os.path.realpath(job)) != job:
        raise SmokeError("job realpath mismatch")
    build, records, cache_dirs = runtime_layout(job)
    for label, d in {"build": build, "records": records, **cache_dirs}.items():
        assert_real_dir(d, f"runtime {label}")
        if pathlib.Path(os.path.realpath(d)) != d:
            raise SmokeError(f"runtime {label} realpath mismatch")
    if sorted(os.listdir(build)) != sorted(CACHE_DIR_NAMES):
        raise SmokeError(f"build dir entries at REAL preflight mismatch: {sorted(os.listdir(build))}")
    if sorted(os.listdir(records)) != ["DATA.json", "marker.json"]:
        raise SmokeError(f"records dir entries at REAL preflight mismatch: {sorted(os.listdir(records))}")
    for name in CACHE_DIR_NAMES:
        d = cache_dirs[name]
        if not d.is_dir() or d.is_symlink() or os.listdir(d) or not os.access(d, os.W_OK | os.X_OK) or oct(stat.S_IMODE(os.lstat(d).st_mode)) != "0o775":
            raise SmokeError(f"cache dir invalid at REAL preflight: {d}")
    marker_path = records / "marker.json"
    marker_bytes = read_regular(marker_path, "exclusive marker")
    marker = load_strict_json_bytes(marker_bytes, "exclusive marker")
    if marker.get("route") != route_key or marker.get("exclusive") is not True or marker.get("job") != str(job):
        raise SmokeError("marker identity/exclusive/job mismatch")
    return {"build": build, "records": records, **cache_dirs}, env_for_job(job)[1], {"path": str(marker_path), "bytes": len(marker_bytes), "sha256": s256_bytes(marker_bytes)}


def verify_script_origins(root):
    root_r = root.resolve(strict=True)
    origins = {}
    for name, mod in sorted(list(sys.modules.items())):
        if name != "scripts" and not name.startswith("scripts."):
            continue
        f = getattr(mod, "__file__", None)
        if f is None:
            paths = getattr(mod, "__path__", None)
            if paths is None:
                raise SmokeError(f"scripts module {name} lacks origin without namespace path")
            resolved = []
            for raw in paths:
                p = pathlib.Path(raw).resolve()
                if p != root_r and root_r not in p.parents:
                    raise SmokeError(f"namespace package {name} path escapes root: {p}")
                resolved.append(str(p.relative_to(root_r)))
            if not resolved:
                raise SmokeError(f"namespace package {name} has empty path")
            origins[name] = {"namespace_paths": sorted(resolved)}
        else:
            p = pathlib.Path(f).resolve()
            if root_r not in p.parents:
                raise SmokeError(f"scripts module {name} origin escapes root: {p}")
            origins[name] = str(p.relative_to(root_r))
    return origins


def verify_render_signatures(mod, module_path):
    expected_real = module_path.resolve(strict=True)
    out = {}
    for name, expected_params in EXPECTED_SIGNATURES.items():
        fn = getattr(mod, name, None)
        if fn is None or not inspect.isfunction(fn):
            raise SmokeError(f"renderer helper missing/not function: {name}")
        sig = inspect.signature(fn)
        params = list(sig.parameters.values())
        if tuple(p.name for p in params) != expected_params or any(p.kind != inspect.Parameter.POSITIONAL_OR_KEYWORD or p.default is not inspect.Parameter.empty for p in params):
            raise SmokeError(f"renderer signature mismatch {name}: {sig}")
        for label, src in (("co_filename", getattr(fn.__code__, "co_filename", None)), ("getsourcefile", inspect.getsourcefile(fn))):
            if not src or pathlib.Path(src).resolve() != expected_real:
                raise SmokeError(f"renderer {name} actual origin mismatch ({label}): {src}")
        if fn.__module__ != mod.__name__:
            raise SmokeError(f"renderer {name} module mismatch: {fn.__module__} != {mod.__name__}")
        out[name] = {"signature": str(sig), "expected_params": list(expected_params), "origin": str(expected_real)}
    return out


def load_render_module(root, cfg):
    module_bytes, module_path = read_root_regular(root, cfg["module"], "renderer module")
    for name in list(sys.modules):
        if name == "scripts" or name.startswith("scripts."):
            del sys.modules[name]
    root_str = str(root)
    while root_str in sys.path:
        sys.path.remove(root_str)
    sys.path.insert(0, root_str)
    mod = importlib.import_module(cfg["module_import"])
    mod_file = getattr(mod, "__file__", None)
    if not mod_file or pathlib.Path(mod_file).resolve() != module_path.resolve(strict=True):
        raise SmokeError(f"renderer module actual origin mismatch: {mod_file}")
    if s256_file(module_path) != s256_bytes(module_bytes):
        raise SmokeError("renderer module bytes changed during import")
    return mod, module_path, module_bytes


def scan_rendered_safety(main_text, bib_text, style_text):
    forbidden_hits = {name: len(re.findall(r"\\" + re.escape(name) + r"(?![A-Za-z@])", main_text)) for name in MAIN_FORBIDDEN}
    forbidden_hits = {k: v for k, v in forbidden_hits.items() if v}
    if forbidden_hits:
        raise SmokeError(f"unsafe TeX commands found in main.tex: {forbidden_hits}")
    structural = {
        "documentclass_jlreq": main_text.count(r"\documentclass[lualatex,a4paper,10pt]{jlreq}"),
        "usepackage_jgaisurvey": main_text.count(r"\usepackage{jgaisurvey}"),
        "addbibresource_references": main_text.count(r"\addbibresource{references.bib}"),
        "begin_document": main_text.count(r"\begin{document}"),
        "end_document": main_text.count(r"\end{document}"),
        "printbibliography": main_text.count(r"\printbibliography"),
    }
    if structural != {k: 1 for k in structural}:
        raise SmokeError(f"unexpected main.tex structure: {structural}")
    bib_fields = {}
    for match in re.finditer(r"(?m)^\s*([A-Za-z][A-Za-z0-9_-]*)\s*=", bib_text):
        bib_fields[match.group(1)] = bib_fields.get(match.group(1), 0) + 1
    if not set(bib_fields) <= {"title", "author", "url", "urldate"}:
        raise SmokeError(f"unexpected bibliography fields: {sorted(set(bib_fields) - {'title', 'author', 'url', 'urldate'})}")
    url_values = re.findall(r"(?mi)^\s*url\s*=\s*\{([^}]*)\}", bib_text)
    if [u for u in url_values if not (u.startswith("https://") or u.startswith("http://"))]:
        raise SmokeError("unexpected non-http bibliography URL values")
    bib_danger = {name: len(re.findall(r"\\" + re.escape(name) + r"(?![A-Za-z@])", bib_text)) for name in ("input", "include", "openout", "openin", "write", "read", "directlua", "latelua", "shellescape", "special")}
    bib_danger = {k: v for k, v in bib_danger.items() if v}
    if bib_danger or re.search(r"(?mi)^\s*file\s*=", bib_text):
        raise SmokeError(f"unsafe bibliography content: {bib_danger or 'file field'}")
    style_hits = {name: len(re.findall(r"\\" + re.escape(name) + r"(?![A-Za-z@])", style_text)) for name in STYLE_FORBIDDEN}
    style_hits = {k: v for k, v in style_hits.items() if v}
    if style_hits:
        raise SmokeError(f"unsafe external/resource commands in style: {style_hits}")
    return {
        "main_tex_forbidden_command_hits": forbidden_hits, "main_tex_structure_counts": structural,
        "main_tex_url_command_count": len(re.findall(r"\\url\{", main_text)),
        "bibliography_field_counts": bib_fields, "bibliography_url_count": len(url_values),
        "bibliography_safe_tex_escape_count": len(re.findall(r"\\[&_%#{}~^]", bib_text)),
        "style_external_command_hits": style_hits,
    }


def collect_preflight(root, route_key):
    cfg = ROUTES[route_key]
    pyc_before = pyc_snapshot(root)
    input_bytes, input_path = read_root_regular(root, cfg["input_rel"], "canonical reader input")
    input_obj = load_strict_json_bytes(input_bytes, "canonical reader input")
    for key, expected in {"schema_version": "2.0-rc1", "route": cfg["route"], "issue_id": cfg["issue_id"], "research_profile": cfg["research_profile"], "publication_profile": cfg["publication_profile"]}.items():
        if input_obj.get(key) != expected:
            raise SmokeError(f"canonical reader input {key} mismatch: {input_obj.get(key)!r} != {expected!r}")
    style_bytes, style_path = read_root_regular(root, STYLE_REL, "style template")
    style_text = style_bytes.decode("utf-8")
    mod, module_path, module_bytes = load_render_module(root, cfg)
    origins = verify_script_origins(root)
    signatures = verify_render_signatures(mod, module_path)
    main_text = mod.render_main(input_obj)
    if not isinstance(main_text, str):
        raise SmokeError("render_main did not return str")
    bib_text = mod.render_bibliography(input_obj)
    if not isinstance(bib_text, str):
        raise SmokeError("render_bibliography did not return str")
    mod.validate_generated_closure(main_text, style_text)
    origins.update(verify_script_origins(root))
    pyc_after = pyc_snapshot(root)
    if pyc_after != pyc_before:
        raise SmokeError(f"bytecode artifacts appeared under root scripts: {sorted(pyc_after - pyc_before)}")
    main_bytes, bib_bytes = main_text.encode("utf-8"), bib_text.encode("utf-8")
    if not main_bytes or not bib_bytes:
        raise SmokeError("rendered main/bibliography empty")
    checks = {
        "schema": "rephase-1-reader-layout-render-smoke-preflight-v1", "route": route_key, "issue_id": cfg["issue_id"], "route_name": cfg["route"], "profile": cfg["publication_profile"], "workflow": cfg["workflow"], "root": str(root),
        "input": {"path": str(input_path), "rel": cfg["input_rel"], "bytes": len(input_bytes), "sha256": s256_bytes(input_bytes), "route": input_obj["route"], "issue_id": input_obj["issue_id"], "research_profile": input_obj["research_profile"], "publication_profile": input_obj["publication_profile"]},
        "style": {"path": str(style_path), "rel": STYLE_REL, "bytes": len(style_bytes), "sha256": s256_bytes(style_bytes)},
        "renderer": {"module_rel": cfg["module"], "module_path": str(module_path), "module_bytes": len(module_bytes), "module_sha256": s256_bytes(module_bytes), "origins": origins, "signatures": signatures},
        "rendered": {"main_tex": {"bytes": len(main_bytes), "sha256": s256_bytes(main_bytes)}, "references_bib": {"bytes": len(bib_bytes), "sha256": s256_bytes(bib_bytes)}, "style": {"bytes": len(style_bytes), "sha256": s256_bytes(style_bytes)}},
        "closure_validated": True, "safety_scan": scan_rendered_safety(main_text, bib_text, style_text), "helper": verify_helper_source(), "toolchain": verify_toolchain(), "lua_path_handling": inspect_lua_path_handling(),
        "timestamp": {"source_date_epoch": int(SOURCE_DATE_EPOCH), "tool_timestamp_utc": TOOL_TIMESTAMP_UTC}, "fixed_steps": FIXED_STEPS,
        "bytecode": {"sys_dont_write_bytecode": bool(sys.dont_write_bytecode), "launched_with_B": PYTHON_B_FLAG},
    }
    return checks, {"input_bytes": input_bytes, "style_bytes": style_bytes, "main_bytes": main_bytes, "bib_bytes": bib_bytes}


def snapshot_shared_caches():
    roots = [TINYTEX_ROOT / "texmf-var", TINYTEX_ROOT / "texmf-config", TINYTEX_ROOT / "texmf-local", pathlib.Path("/home/eariver/.cache/fontconfig")]
    h = hashlib.sha256()
    total, count = 0, 0

    def add(row):
        nonlocal total, count
        h.update(json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8") + b"\n")
        total += row.get("bytes", 0)
        count += 1

    def visit(cur, root):
        for child in sorted(cur.iterdir(), key=lambda x: x.name):
            st = os.lstat(child)
            rel = str(child.relative_to(root))
            if stat.S_ISLNK(st.st_mode):
                add({"root": str(root), "rel": rel, "kind": "link", "mode": oct(stat.S_IMODE(st.st_mode))})
            elif stat.S_ISDIR(st.st_mode):
                add({"root": str(root), "rel": rel, "kind": "dir", "mode": oct(stat.S_IMODE(st.st_mode)), "mtime_ns": int(st.st_mtime_ns)})
                visit(child, root)
            elif stat.S_ISREG(st.st_mode):
                add({"root": str(root), "rel": rel, "kind": "file", "mode": oct(stat.S_IMODE(st.st_mode)), "bytes": int(st.st_size), "mtime_ns": int(st.st_mtime_ns), "sha256": s256_file(child)})
            else:
                add({"root": str(root), "rel": rel, "kind": "other", "mode": oct(stat.S_IMODE(st.st_mode))})

    for root in roots:
        if not os.path.lexists(root):
            add({"path": str(root), "exists": False})
            continue
        if stat.S_ISLNK(os.lstat(root).st_mode) or not stat.S_ISDIR(os.lstat(root).st_mode):
            raise SmokeError(f"shared cache root unsafe: {root}")
        visit(root, root)
    return {"digest": h.hexdigest(), "total_bytes": total, "entry_count": count}


def stage_inputs(rendered, build):
    data_by_name = {"main.tex": rendered["main_bytes"], "references.bib": rendered["bib_bytes"], "jgaisurvey.sty": rendered["style_bytes"]}
    staged = []
    for name, data in data_by_name.items():
        dest = build / name
        write_bytes_exclusive(dest, data, 0o644)
        got = read_regular(dest, f"staged {name}")
        if got != data:
            raise SmokeError(f"staged input mismatch: {name}")
        staged.append({"name": name, "path": str(dest), "bytes": len(got), "sha256": s256_bytes(got), "mode": oct(stat.S_IMODE(os.lstat(dest).st_mode))})
    expected = sorted(list(data_by_name) + list(CACHE_DIR_NAMES))
    if sorted(os.listdir(build)) != expected:
        raise SmokeError(f"build dir entries mismatch after staging: {sorted(os.listdir(build))} expected={expected}")
    return staged


def check_child_success(child, step_name):
    if not isinstance(child, dict):
        raise SmokeError(f"{step_name} supervision returned non-dict")
    if child.get("exception") is not None or child.get("timed_out") or child.get("returncode") != 0:
        raise SmokeError(f"{step_name} failed: rc={child.get('returncode')} timed_out={child.get('timed_out')} exc={child.get('exception')}")
    if not child.get("leader_reaped") or child.get("group_cleanup_failed") or child.get("group_gone_after_reap") is not True:
        raise SmokeError(f"{step_name} supervision cleanup failure")
    if child.get("residual_members_at_normal_exit"):
        raise SmokeError(f"{step_name} residual group members: {child.get('residual_members_at_normal_exit')}")


def strict_pypdf(pdf_path):
    from pypdf import PdfReader
    pdf_bytes = read_regular(pdf_path, "built main.pdf")
    if not pdf_bytes.startswith(b"%PDF"):
        raise SmokeError("built main.pdf lacks %PDF header")
    reader = PdfReader(str(pdf_path), strict=True)
    if reader.is_encrypted:
        raise SmokeError("built main.pdf is encrypted")
    if len(reader.pages) < 1:
        raise SmokeError("built main.pdf has zero pages")
    return {"pypdf_version": getattr(importlib.import_module("pypdf"), "__version__", "unknown"), "strict": True, "encrypted": False, "page_count": len(reader.pages), "pdf_bytes": len(pdf_bytes), "pdf_sha256": s256_bytes(pdf_bytes)}


def log_diagnostics(route_key, main_log_bytes, step_records):
    text = main_log_bytes.decode("utf-8", errors="replace")
    lines = text.splitlines()
    findings = {}
    for key, pattern in LOG_PATTERNS.items():
        rx = re.compile(pattern)
        matched = [{"line": idx, "text": line[:500]} for idx, line in enumerate(lines, 1) if rx.search(line)]
        findings[key] = {"count": len(matched), "samples": matched[:80], "samples_truncated": max(0, len(matched) - 80)}
    blocking_keys = ROUTE_BLOCKING_KEYS[route_key]
    blocking_count = sum(findings[k]["count"] for k in blocking_keys)
    layout_count = sum(findings[k]["count"] for k in LAYOUT_KEYS)
    page_matches = re.findall(r"Output written on .*?\((\d+) pages?", text, re.S)
    log_page_count = int(page_matches[-1]) if page_matches else None
    combined_parts = [text]
    for rec in step_records:
        for key in ("stdout_path", "stderr_path"):
            path = pathlib.Path(rec[key])
            if path.exists():
                combined_parts.append(read_regular(path, f"step {key}").decode("utf-8", errors="replace"))
    combined = "\n".join(combined_parts)
    fatal_hits = [p for p in EDITORIAL_FATAL_PATTERNS if p in combined]
    workflow_status = "FAIL" if blocking_count > 0 or (route_key == "special" and log_page_count is None) else "PASS"
    return {
        "route": route_key, "workflow": ROUTES[route_key]["workflow"], "patterns": LOG_PATTERNS, "findings": findings,
        "finding_counts": {k: findings[k]["count"] for k in LOG_PATTERNS}, "blocking_keys_for_route": blocking_keys,
        "route_blocking_count": blocking_count, "layout_keys": LAYOUT_KEYS, "layout_finding_count": layout_count,
        "hbox_finding_count": findings["overfull_hbox"]["count"] + findings["underfull_hbox"]["count"],
        "vbox_finding_count": findings["overfull_vbox"]["count"] + findings["underfull_vbox"]["count"],
        "ci_workflow_log_status": workflow_status, "ci_workflow_would_fail_log_gate": workflow_status == "FAIL",
        "output_written_log_matches": page_matches, "log_page_count_last": log_page_count,
        "editorial_fatal_pattern_hits": fatal_hits,
    }


def check_root_unchanged(root, route_key, checks):
    cfg = ROUTES[route_key]
    input_bytes, _ = read_root_regular(root, cfg["input_rel"], "canonical reader input")
    style_bytes, _ = read_root_regular(root, STYLE_REL, "style template")
    module_bytes, _ = read_root_regular(root, cfg["module"], "renderer module")
    if s256_bytes(input_bytes) != checks["input"]["sha256"] or s256_bytes(style_bytes) != checks["style"]["sha256"] or s256_bytes(module_bytes) != checks["renderer"]["module_sha256"]:
        raise SmokeError("root input/style/module changed during smoke")
    return True


def run_smoke(root, route_key, job):
    cfg = ROUTES[route_key]
    record_paths = {"data": job / "records" / "DATA.json", "real": job / "records" / "REAL.json", "marker": job / "records" / "marker.json", "ci": job / "records" / "ci-diagnostics.json", "result": job / "result.json", "summary": job / "summary.log", "input_snapshot": job / "inputs" / "reader-surface-input-v2.json"}
    for label, p in record_paths.items():
        if os.path.lexists(p):
            raise SmokeError(f"job record already exists: {label} {p}")
    started_utc, start_mono, stage, failure, partial_steps, job_created = utc(), time.monotonic(), "init", None, [], False
    try:
        create_job(job)
        job_created = True
        stage = "DATA"
        shared_pre = snapshot_shared_caches()
        checks_data, rendered_data = collect_preflight(root, route_key)
        checks_digest = jdigest(checks_data)
        input_snapshot_path = write_bytes_exclusive(record_paths["input_snapshot"], rendered_data["input_bytes"], 0o664)
        snapshot_bytes = read_regular(input_snapshot_path, "input snapshot")
        if s256_bytes(snapshot_bytes) != checks_data["input"]["sha256"]:
            raise SmokeError("input snapshot hash mismatch")
        input_snapshot = {"path": str(input_snapshot_path), "bytes": len(snapshot_bytes), "sha256": s256_bytes(snapshot_bytes)}
        data_obj = {"schema": "rephase-1-reader-layout-render-smoke-data-v1", "status": "DATA_PASS", "route": route_key, "issue_id": cfg["issue_id"], "utc": utc(), "root": str(root), "job": str(job), "checks_digest": checks_digest, "checks": checks_data, "input_snapshot": input_snapshot, "shared_cache_pre": shared_pre}
        data_ref = write_json_exclusive(record_paths["data"], data_obj)
        stage = "runtime"
        create_runtime_dirs(job)
        env = env_for_job(job)[1]
        marker_obj = {"schema": "rephase-1-reader-layout-render-smoke-marker-v1", "route": route_key, "issue_id": cfg["issue_id"], "created_utc": utc(), "exclusive": True, "root": str(root), "job": str(job), "data_record": data_ref, "input_snapshot": input_snapshot, "recipe_steps": FIXED_STEPS, "source_date_epoch": int(SOURCE_DATE_EPOCH), "tool_timestamp_utc": TOOL_TIMESTAMP_UTC, "relative_writable_env": validate_relative_writable_env(env)}
        write_json_exclusive(record_paths["marker"], marker_obj)
        stage = "REAL"
        checks_real, rendered_real = collect_preflight(root, route_key)
        if jdigest(checks_real) != checks_digest or any(rendered_real[k] != rendered_data[k] for k in ("input_bytes", "style_bytes", "main_bytes", "bib_bytes")):
            raise SmokeError("REAL preflight/rendered bytes differ from DATA")
        dirs_real, env_real, marker_real = validate_runtime_for_real(job, route_key)
        if env_real != env:
            raise SmokeError("REAL env differs from DATA runtime env")
        real_obj = {"schema": "rephase-1-reader-layout-render-smoke-real-v1", "status": "REAL_PREFLIGHT_PASS", "route": route_key, "issue_id": cfg["issue_id"], "utc": utc(), "root": str(root), "job": str(job), "checks_digest": checks_digest, "identical_to_DATA": True, "marker": marker_real, "runtime_dirs": {k: str(v) for k, v in dirs_real.items()}, "env": env_real, "shared_cache_pre_digest": shared_pre["digest"]}
        real_ref = write_json_exclusive(record_paths["real"], real_obj)
        stage = "stage-inputs"
        staged = stage_inputs(rendered_real, dirs_real["build"])
        stage = "build"
        helper_mod, helper_info = load_supervised_helper()
        step_records = []
        partial_steps = step_records
        for idx, (name, argv) in enumerate(zip(STEP_NAMES, STEP_ARGS)):
            stage = f"step:{name}"
            stdout_path, stderr_path, supervision_path = dirs_real["records"] / f"{name}.stdout.log", dirs_real["records"] / f"{name}.stderr.log", dirs_real["records"] / f"{name}-supervision.json"
            t0 = time.monotonic()
            child = helper_mod.run_supervised(argv, dirs_real["build"], env_real, str(stdout_path), str(stderr_path), str(supervision_path), 1200, 5)
            rec = {
                "step": name, "fixed_step": FIXED_STEPS[idx], "executed_argv": argv, "cwd": str(dirs_real["build"]), "elapsed_sec": round(time.monotonic() - t0, 3),
                "returncode": child.get("returncode") if isinstance(child, dict) else None, "timed_out": child.get("timed_out") if isinstance(child, dict) else None,
                "exception": child.get("exception") if isinstance(child, dict) else None, "started_utc": child.get("started_utc") if isinstance(child, dict) else None, "ended_utc": child.get("ended_utc") if isinstance(child, dict) else None,
                "leader_reaped": child.get("leader_reaped") if isinstance(child, dict) else None, "group_gone_after_reap": child.get("group_gone_after_reap") if isinstance(child, dict) else None,
                "group_cleanup_failed": child.get("group_cleanup_failed") if isinstance(child, dict) else None, "kill_sent": child.get("kill_sent") if isinstance(child, dict) else None, "term_sent": child.get("term_sent") if isinstance(child, dict) else None,
                "residual_members_at_normal_exit": child.get("residual_members_at_normal_exit") if isinstance(child, dict) else None,
                "stdout_path": str(stdout_path), "stdout_bytes": stdout_path.stat().st_size if stdout_path.exists() else None, "stdout_sha256": s256_file(stdout_path) if stdout_path.exists() else None,
                "stderr_path": str(stderr_path), "stderr_bytes": stderr_path.stat().st_size if stderr_path.exists() else None, "stderr_sha256": s256_file(stderr_path) if stderr_path.exists() else None,
                "supervision_path": str(supervision_path), "supervision_bytes": supervision_path.stat().st_size if supervision_path.exists() else None, "supervision_sha256": s256_file(supervision_path) if supervision_path.exists() else None,
            }
            step_records.append(rec)
            check_child_success(child, name)
        stage = "outputs"
        pdf_path, log_path = dirs_real["build"] / "main.pdf", dirs_real["build"] / "main.log"
        for label, p in (("main.pdf", pdf_path), ("main.log", log_path)):
            st = os.lstat(p)
            if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode) or st.st_size < 1:
                raise SmokeError(f"built {label} missing/empty/unsafe")
        pdf_info = strict_pypdf(pdf_path)
        log_bytes = read_regular(log_path, "built main.log")
        diag = log_diagnostics(route_key, log_bytes, step_records)
        digest_text = f"{pdf_info['pdf_sha256']}  main.pdf\n".encode("utf-8")
        digest_path = dirs_real["build"] / "main.pdf.sha256"
        write_bytes_exclusive(digest_path, digest_text, 0o644)
        ci_ref = write_json_exclusive(record_paths["ci"], diag)
        root_unchanged = check_root_unchanged(root, route_key, checks_real)
        shared_post = snapshot_shared_caches()
        if shared_post["digest"] != shared_pre["digest"]:
            raise SmokeError("shared TinyTeX/home cache changed during build")
        stage = "complete"
        elapsed_total = round(time.monotonic() - start_mono, 3)
        result = {
            "schema": "rephase-1-reader-layout-render-smoke-result-v1", "status": "PDF_ASSEMBLED", "compilation_status": "STEPS_COMPLETED", "log_qa_status": diag["ci_workflow_log_status"], "log_qa_only_failure": diag["ci_workflow_log_status"] == "FAIL", "job_success": True, "editorial_acceptance": False,
            "authority_note": "development renderer smoke only; no State, writer, receipt, review, Gate, approval, Candidate or Publication authority",
            "route": route_key, "issue_id": cfg["issue_id"], "route_name": cfg["route"], "profile": cfg["publication_profile"], "root": str(root), "job": str(job), "started_utc": started_utc, "finished_utc": utc(), "elapsed_sec": elapsed_total,
            "records": {"DATA": {"path": str(record_paths["data"]), "bytes": data_ref["bytes"], "sha256": data_ref["sha256"]}, "REAL": {"path": str(record_paths["real"]), "bytes": real_ref["bytes"], "sha256": real_ref["sha256"]}, "marker": marker_real, "input_snapshot": input_snapshot, "CI_DIAGNOSTICS": ci_ref},
            "checks_digest": checks_digest, "data_real_identical": True, "input": checks_real["input"], "style": checks_real["style"], "renderer": checks_real["renderer"], "rendered": checks_real["rendered"], "closure_validated": True, "safety_scan": checks_real["safety_scan"], "helper": helper_info, "toolchain": checks_real["toolchain"], "lua_path_handling": checks_real["lua_path_handling"], "timestamp": checks_real["timestamp"], "bytecode": checks_real["bytecode"],
            "recipe": {"kind": "fixed four-step direct lualatex-biber-lualatex-lualatex", "fixed_steps": FIXED_STEPS, "effective_argv": [r["executed_argv"] for r in step_records], "cwd": str(dirs_real["build"]), "env": env_real, "source_date_epoch": int(SOURCE_DATE_EPOCH), "tool_timestamp_utc": TOOL_TIMESTAMP_UTC},
            "runtime_dirs": {k: str(v) for k, v in dirs_real.items()}, "shared_cache_unchanged": True, "shared_cache_pre_digest": shared_pre["digest"], "shared_cache_post_digest": shared_post["digest"], "root_inputs_unchanged": root_unchanged, "staged_inputs": staged, "steps": step_records, "build_dir": str(dirs_real["build"]),
            "outputs": {"publication_pdf_path": str(pdf_path), "publication_pdf_sha256": pdf_info["pdf_sha256"], "publication_pdf_bytes": pdf_info["pdf_bytes"], "build_log_path": str(log_path), "build_log_sha256": s256_bytes(log_bytes), "build_log_bytes": len(log_bytes), "pdf_digest_path": str(digest_path), "pdf_digest_sha256": s256_bytes(digest_text), "pdf_digest_bytes": len(digest_text), "pdf_digest_content": digest_text.decode("utf-8"), "strict_pypdf": pdf_info},
            "metrics": {"strict_pypdf_page_count": pdf_info["page_count"], "log_page_count_last": diag["log_page_count_last"], "pdf_page_count_matches_log": pdf_info["page_count"] == diag["log_page_count_last"], "finding_counts": diag["finding_counts"], "overfull_hbox": diag["finding_counts"]["overfull_hbox"], "underfull_hbox": diag["finding_counts"]["underfull_hbox"], "overfull_vbox": diag["finding_counts"]["overfull_vbox"], "underfull_vbox": diag["finding_counts"]["underfull_vbox"], "missing_character": diag["finding_counts"]["missing_character"], "undefined_references_or_citations": diag["finding_counts"]["undefined_references_or_citations"], "biblatex_rerun": diag["finding_counts"]["biblatex_rerun"], "hbox_finding_count": diag["hbox_finding_count"], "vbox_finding_count": diag["vbox_finding_count"], "layout_finding_count": diag["layout_finding_count"], "route_blocking_count": diag["route_blocking_count"], "ci_workflow_log_status": diag["ci_workflow_log_status"], "editorial_fatal_pattern_hits": diag["editorial_fatal_pattern_hits"]},
            "ci_diagnostics_ref": ci_ref, "error": None,
        }
        summary_lines = [
            f"route={route_key} issue={cfg['issue_id']} status={result['status']} compilation_status={result['compilation_status']} log_qa_status={result['log_qa_status']}",
            f"root={root}", f"job={job}", f"started_utc={result['started_utc']} finished_utc={result['finished_utc']} elapsed_sec={result['elapsed_sec']}",
            f"input_sha256={checks_real['input']['sha256']} input_bytes={checks_real['input']['bytes']}", f"style_sha256={checks_real['style']['sha256']} style_bytes={checks_real['style']['bytes']}",
            f"renderer_module={checks_real['renderer']['module_rel']} module_sha256={checks_real['renderer']['module_sha256']}",
            f"rendered_main_sha256={checks_real['rendered']['main_tex']['sha256']} rendered_bib_sha256={checks_real['rendered']['references_bib']['sha256']}",
            f"pdf_path={pdf_path}", f"log_path={log_path}", f"pdf_sha256={pdf_info['pdf_sha256']} pdf_bytes={pdf_info['pdf_bytes']} strict_pypdf_page_count={pdf_info['page_count']} log_page_count_last={diag['log_page_count_last']}", f"log_sha256={s256_bytes(log_bytes)} log_bytes={len(log_bytes)}",
            f"counts overfull_hbox={diag['finding_counts']['overfull_hbox']} underfull_hbox={diag['finding_counts']['underfull_hbox']} overfull_vbox={diag['finding_counts']['overfull_vbox']} underfull_vbox={diag['finding_counts']['underfull_vbox']} missing_character={diag['finding_counts']['missing_character']} undefined_refs={diag['finding_counts']['undefined_references_or_citations']} biblatex_rerun={diag['finding_counts']['biblatex_rerun']}",
            f"layout_finding_count={diag['layout_finding_count']} route_blocking_count={diag['route_blocking_count']} ci_workflow_log_status={diag['ci_workflow_log_status']}",
            f"editorial_fatal_pattern_hits={diag['editorial_fatal_pattern_hits']}", f"shared_cache_unchanged={result['shared_cache_unchanged']} pre={shared_pre['digest']} post={shared_post['digest']}",
        ]
        for r in step_records:
            summary_lines.append(f"step={r['step']} argv={r['executed_argv']} rc={r['returncode']} elapsed_sec={r['elapsed_sec']} timed_out={r['timed_out']} stdout_bytes={r['stdout_bytes']} stderr_bytes={r['stderr_bytes']} supervision={r['supervision_path']}")
        write_bytes_exclusive(record_paths["summary"], ("\n".join(summary_lines) + "\n").encode("utf-8"), 0o664)
        write_json_exclusive(record_paths["result"], result)
        print(json.dumps({"route": route_key, "status": result["status"], "compilation_status": result["compilation_status"], "log_qa_status": result["log_qa_status"], "job": str(job), "result_path": str(record_paths["result"]), "summary_path": str(record_paths["summary"]), "pdf_path": str(pdf_path), "pdf_sha256": pdf_info["pdf_sha256"], "pdf_bytes": pdf_info["pdf_bytes"], "strict_pypdf_page_count": pdf_info["page_count"], "metrics": result["metrics"], "elapsed_sec": elapsed_total, "steps": [{"step": r["step"], "executed_argv": r["executed_argv"], "returncode": r["returncode"], "elapsed_sec": r["elapsed_sec"], "stdout_bytes": r["stdout_bytes"], "stderr_bytes": r["stderr_bytes"]} for r in step_records]}, ensure_ascii=False, indent=2))
        return 0
    except BaseException as exc:
        if failure is None:
            failure = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc(), "stage": stage}
        compilation_failed = stage.startswith("step:") or stage in ("outputs", "complete")
        fail_status = "PDF_COMPILATION_FAILED" if compilation_failed else ("SMOKE_PREFLIGHT_FAILED" if stage in ("DATA", "REAL", "stage-inputs", "init", "runtime") else "SMOKE_FAILED")
        failure_obj = {"schema": "rephase-1-reader-layout-render-smoke-result-v1", "status": fail_status, "compilation_status": "FAILED" if compilation_failed else "NOT_STARTED", "log_qa_status": "NOT_EVALUATED", "job_success": False, "editorial_acceptance": False, "authority_note": "development renderer smoke only; no State, writer, receipt, review, Gate, approval, Candidate or Publication authority", "route": route_key, "issue_id": cfg["issue_id"], "root": str(root), "job": str(job), "started_utc": started_utc, "finished_utc": utc(), "elapsed_sec": round(time.monotonic() - start_mono, 3), "failure_stage": stage, "error": failure, "steps": partial_steps}
        try:
            if job_created and not os.path.lexists(record_paths["result"]):
                write_json_exclusive(record_paths["result"], failure_obj)
        except BaseException:
            pass
        print(json.dumps({"route": route_key, "status": fail_status, "job": str(job), "failure_stage": stage, "error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1


def parse_route_arg(value):
    key = value.strip().lower()
    if key not in ROUTE_ALIASES:
        raise argparse.ArgumentTypeError(f"unsupported route: {value!r}")
    return ROUTE_ALIASES[key]


def main():
    ap = argparse.ArgumentParser(description="Development-only fresh TeX renderer smoke from an isolated author root canonical reader JSON using existing public pure render helpers.")
    ap.add_argument("--root", required=True, help="new isolated author root (candidate-work directory)")
    ap.add_argument("--route", required=True, type=parse_route_arg, help="weekly|special (aliases W34|SP)")
    ap.add_argument("--job", required=True, help="fresh job path under .rephase-1-editorial-runtime")
    args = ap.parse_args()
    try:
        root = validate_root_arg(args.root)
        job = validate_job_arg(args.job, root)
        return run_smoke(root, args.route, job)
    except BaseException as exc:
        print(json.dumps({"status": "SMOKE_FAILED", "error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
