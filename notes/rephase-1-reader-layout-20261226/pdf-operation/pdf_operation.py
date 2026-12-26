#!/usr/bin/env python3
"""One fresh layout-PDF diagnostic build per route (SP then W34).

Read-only verification of actual layout source/readback pins; exclusive
DATA/REAL/marker/logs/result under the new layout pdf-operation packet; fresh
.rephase-1-editorial-runtime/reader-layout-pdf-<route>-<UTC> runtime; nice +10
and inherited 4 GiB RLIMIT_AS; exact pinned v5 run_supervised block only
(1200 s / 5 s, owned process group); no project imports, Git, network, installs,
old runner replay, cleanup or retries.
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import resource
import signal
import stat
import subprocess
import sys
import time
import traceback

sys.dont_write_bytecode = True

WS = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
PACKET = WS / "notes/rephase-1-reader-layout-20261226"
PDFOP = PACKET / "pdf-operation"
SOOP = PACKET / "source-operation"
WEEKLY = PACKET / "weekly-02"
CAND = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
RUNTIME_PARENT = WS / ".rephase-1-editorial-runtime"
PRIOR_PACKET_ROOTS = [WS / "notes/rephase-1-reader-source-20261226", PACKET]
SOURCE_SUPERVISOR_REL = "notes/rephase-1-reader-layout-20261226/source-operation/code/source_supervisor.py"

HEAD = "acde3d9f874bfe7e38babbbf38279c9b3049dcb8"
PARENT = "0ba0018d250c464823e4b35280742c005d290dfb"
TREE = "c0d290270ffdbb87789a33c5e71e485f1fdbe97b"
SOURCE_DATE_EPOCH = "1798272110"
TOOL_TIMESTAMP_UTC = "2026-12-26T08:01:50Z"
EXPECTED782_PIN = (197117, "87b0f0f4f6acf4d3896996a3d1a4ab9dd83f1bfd2223dd2316e47b9f40c08f25")
STYLE_TEMPLATE_REL = "templates/survey/jgaisurvey.sty"
STYLE_PIN = (6620, "b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11", "0o664")

LOW_PRIORITY_NICE = 10
RLIMIT_AS_BYTES = 4 * 1024 ** 3
FIXED_STEPS = [
    "lualatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex",
    "biber main",
    "lualatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex",
    "lualatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex",
]
FATAL_PATTERNS = [
    "! Undefined control sequence", "! Emergency stop", "! Fatal error", "! LaTeX Error",
    "No pages of output", "Latexmk: Errors", "Biber error", "Undefined control sequence",
    "Emergency stop", "Fatal error occurred",
]
TEX_BIN = pathlib.Path("/home/eariver/.TinyTeX/bin/x86_64-linux")
LUALATEX = TEX_BIN / "lualatex"
LUALATEX_REAL = TEX_BIN / "luahbtex"
BIBER = TEX_BIN / "biber"
LUALATEX_FMT = pathlib.Path("/home/eariver/.TinyTeX/texmf-var/web2c/luahbtex/lualatex.fmt")
TINYTEX_RELEASE = pathlib.Path("/home/eariver/.TinyTeX/release-texlive.txt")
LUA_FILE = pathlib.Path("/home/eariver/.TinyTeX/texmf-dist/tex/luatex/luaotfload/fontloader-l-file.lua")
LUA_GEN = pathlib.Path("/home/eariver/.TinyTeX/texmf-dist/tex/luatex/luaotfload/fontloader-basics-gen.lua")
TOOLCHAIN_PINS = {
    "lualatex_real": (9515512, "9d7a1a55bb2503181d71ada62a6ef78303acdd9d99910ea8da33b059e89c8a8a"),
    "biber": (32761927, "adf9711f130e0b720a30e7de974c16e19c1e1b9ec2cf2ac4a0b213ca97047912"),
    "lualatex_fmt": (6858173, "26a6f9ac10479b56f97d0b12f9d276060bf3543682151462c35069db87cc6877"),
    "lua_file": (22637, "ff2abbe9002677f15ed0b5ff3fd824c6acb66067d79467577ddae501100081ff"),
    "lua_gen": (12788, "4edd18bc02449161027855499a96f1e044cb029cf1d62cc95ea958216ab7b430"),
}
V5_PINS = {
    "PrepError": "13e0635335c13d5dfc99245883c2e6146da90c920d7eccc07432dac4bf379f96",
    "utc": "998daeed48de9ebad96104713ab9a26b62528115d94e6a9726216631473736a7",
    "s256_file": "1ad5b51d93ca3b6e97275d987a958104a2408ddb87fe18724d5f694f968bbdd0",
    "write_json_x": "ba63268b80eb5f5bbb9f2b8163c9fc21e2c3341dfe508e650162161398fb220d",
    "write_json_replace": "ded3c6c66943e1ed851dc283d90272ece1f88e9c99200994bb67588dbc69bcb5",
    "_proc_live_members": "e8ef4b35c79a5f4cbb199d836366a577c6e3fce921b75a03e704132feb53dcab",
    "_proc_group_members": "5e2119c23a28a45b93e4b8d29d97ddf169443efa1d54c838d5d77c6618ef54e3",
    "_observe_group_after_reap": "45d3937e9f8816b45d89fe872d625ed024d99ac11b3213a2fb1dfdabc34ff797",
    "_observe_leader": "ccf46cce644598df0b5649253a91594d4143cf99f9b722c7b36a809d8594b27f",
    "run_supervised": "d016c4bff4328da3a3cf06c3656d672ed573b08d1be089fa2c80bcd476bd083e",
}
CACHE_DIRS = ("home", "tmp", "xdg-cache", "xdg-config", "texmfhome", "texmfvar", "texmfconfig", "texcache")
WRITABLE_KEYS = ("HOME", "TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "TEXMFHOME", "TEXMFVAR", "TEXMFCONFIG", "TEXMFCACHE")

EVIDENCE = {
    "source_plan": ("notes/rephase-1-reader-layout-20261226/source-operation/plan.json", 65111, "e4cd660652d6d2534927ed754224a5eb28e9cf53166a20d21421fe53d549bf14"),
    "source_confirmation": ("notes/rephase-1-reader-layout-20261226/source-operation/independent-confirmation.json", 667, "effe1e0639ffeaeec4df78b5e5b8c9848fce15e2217d58c2b2bb0a0b76d107f7"),
    "source_supervisor": (SOURCE_SUPERVISOR_REL, 53467, "3ec11f40b9cfeea8ff11c459ae4e083226c44a1e454e3b6a62dcabbdcdc86b17"),
    "sp_source_stdout": ("notes/rephase-1-reader-layout-20261226/source-operation/run-source-01/SP-source.stdout.log", 443, "23dd0b6f60d09697798ef27b040ed13aaca2c3c4260cd5c36ad9643bd6573081"),
    "sp_source_stderr": ("notes/rephase-1-reader-layout-20261226/source-operation/run-source-01/SP-source.stderr.log", 0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"),
    "sp_source_post": ("notes/rephase-1-reader-layout-20261226/source-operation/run-source-01/SP-source-post.json", 9796, "2168e33923f70a1b15b0c8d5f12e1c614e2f27ab2fa4945d2731067bf7c0b7e0"),
    "sp_readback_stdout": ("notes/rephase-1-reader-layout-20261226/source-operation/run-source-01/SP-receipt-readback.stdout.log", 1556, "cbfd3a62537f6afb417268e8398d6c9435586274680a8fec9a3c3ef6f02c7358"),
    "sp_readback_stderr": ("notes/rephase-1-reader-layout-20261226/source-operation/run-source-01/SP-receipt-readback.stderr.log", 0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"),
    "sp_readback_post": ("notes/rephase-1-reader-layout-20261226/source-operation/run-source-01/SP-receipt-readback-post.json", 11358, "9428b9e60606cb592a39c2671d8910c8f162db66fc237a4deaa19beed4d398c3"),
    "sp_readback_supervision": ("notes/rephase-1-reader-layout-20261226/source-operation/run-source-01/SP-receipt-readback-supervision.json", 6246, "9fde69f52b06be6aefb8d8deb439474e8be4d3f07e9d27073cfa65c22188f2af"),
    "weekly_plan": ("notes/rephase-1-reader-layout-20261226/weekly-02/plan.json", 52884, "92f62fc19e846e255a93d00839b9c5d859d4d5644823a272bad6c12a16b14678"),
    "weekly_confirmation": ("notes/rephase-1-reader-layout-20261226/weekly-02/independent-confirmation.json", 673, "be0397da8ee9e2a11078f8fb9d20b54366174e5342f790fc43c9e3395191bebf"),
    "weekly_supervisor": ("notes/rephase-1-reader-layout-20261226/weekly-02/code/weekly_supervisor.py", 18824, "9719fb8b476ae52d1960d2b1b6b06b95deaea7d8b23f82df646a9d9493e458c6"),
    "weekly_run_evidence": ("notes/rephase-1-reader-layout-20261226/weekly-02/run-weekly-02/run-evidence.json", 43281, "e4ebe0a187b4657f3e18505819dd447498dd185b794160bde8adf43c1e1d5a4d"),
    "w34_source_stdout": ("notes/rephase-1-reader-layout-20261226/weekly-02/run-weekly-02/W34-source.stdout.log", 830, "ce1924772eca66849965db1d878dfaaeacf8a366dfeef1863c617d3be6a70516"),
    "w34_source_stderr": ("notes/rephase-1-reader-layout-20261226/weekly-02/run-weekly-02/W34-source.stderr.log", 0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"),
    "w34_source_post": ("notes/rephase-1-reader-layout-20261226/weekly-02/run-weekly-02/W34-source-post.json", 12085, "578ff8a76fab01122185cb6e124f42c5563252ccd11641cef54a400a3e439ba4"),
    "w34_readback_stdout": ("notes/rephase-1-reader-layout-20261226/weekly-02/run-weekly-02/W34-receipt-readback.stdout.log", 1470, "b3bfa1dd24adef1e1dbc9857ae52443f387284f712d1a4f85924e317d05e4f1f"),
    "w34_readback_stderr": ("notes/rephase-1-reader-layout-20261226/weekly-02/run-weekly-02/W34-receipt-readback.stderr.log", 0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"),
    "w34_readback_post": ("notes/rephase-1-reader-layout-20261226/weekly-02/run-weekly-02/W34-receipt-readback-post.json", 12332, "f46a2a3c96f4984df77be408d4cfcc23a14a21e068d123e013e49ce0fb072d83"),
    "source_epoch_readme": ("notes/rephase-1-reader-layout-20261226/source-epoch/README.md", 11933, "81ce32e6610e4101a23080a671bad876aec19860f37240f4f197e77ff62e30e8"),
    "raw_commit": ("notes/rephase-1-reader-layout-20261226/source-epoch/raw/cat-file-commit-after-stdout.bin", 2085, "71d450106567f6e8290f5d25fefd34057ae5421546cb00164aad851a2aac3c74"),
    "expected782": ("notes/rephase-1-reader-layout-20261226/source-epoch/expected782.json", 197117, "87b0f0f4f6acf4d3896996a3d1a4ab9dd83f1bfd2223dd2316e47b9f40c08f25"),
}

SP_TRIPLE = {
    "main.tex": (251038, "be39d51810c060da3502fa4db4d85ac654ce76f6242177dfb9ca3f86b93680e3", "0o644"),
    "references.bib": (28702, "cc3917cb5f8532de75270bcad7dfa9928acf6a39fb98a8d39effb3d6b4679080", "0o644"),
    "jgaisurvey.sty": (6620, "b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11", "0o644"),
}
W34_TRIPLE = {
    "main.tex": (54260, "72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19", "0o664"),
    "references.bib": (12701, "c5bdc3f950a73001dd55750541810bb380f009e28c7acd23a513c84919dcab46", "0o664"),
    "jgaisurvey.sty": (6620, "b1f92004d2f4dc4d42001d72893a4d31ac1490715db08848abaae66742459d11", "0o664"),
}
SP_NEW_FILES = [
    ("surveys/special/efficient-llm-2026/main.tex", 251038, SP_TRIPLE["main.tex"][1], "0o644"),
    ("surveys/special/efficient-llm-2026/references.bib", 28702, SP_TRIPLE["references.bib"][1], "0o644"),
    ("surveys/special/efficient-llm-2026/jgaisurvey.sty", 6620, SP_TRIPLE["jgaisurvey.sty"][1], "0o644"),
    ("sources/SP-efficient-llm-2026/publication/v2/interactive-semantic-publication-input.json", 224133, "647c6e6125269a47e503d9397235188cb529b626274217b7f91a87ad176899aa", "0o644"),
    ("sources/SP-efficient-llm-2026/publication/v2/validated-source-manifest.json", 83597, "e3980a5a3a7ea234ab61dbc48da58faa9d8a05e858f460c6062035c800f8ee40", "0o644"),
]
W34_NEW_FILES = [
    ("surveys/weekly/2026-W34/main.tex", 54260, W34_TRIPLE["main.tex"][1], "0o664"),
    ("surveys/weekly/2026-W34/references.bib", 12701, W34_TRIPLE["references.bib"][1], "0o664"),
    ("surveys/weekly/2026-W34/jgaisurvey.sty", 6620, W34_TRIPLE["jgaisurvey.sty"][1], "0o664"),
    ("sources/2026-W34/publication/v2/interactive-semantic-publication-input.json", 103352, "e4c8d970c12f4f5684da86967fd17b2af3521c0fc66739601b3c97b5039266e6", "0o664"),
    ("sources/2026-W34/publication/v2/validated-source-manifest.json", 171490, "fe6eec1a0f2faea532c30d54a4870a02b77e97328857c30bc9364fef7d7a5b1c", "0o664"),
    ("sources/2026-W34/publication/v2/quality/subject-entity-property-binding.json", 14700, "294cd00e09730ebd22a7c2c5b52aee3fae3af102b551ed718384df4dc00586de", "0o664"),
]

ROUTES = {
    "SP": {
        "issue_id": "SP-efficient-llm-2026", "route": "LONGFORM_GENERATED_V1", "profile": "LONGFORM_SPECIAL", "workflow": "special",
        "survey_root_rel": "surveys/special/efficient-llm-2026",
        "receipt_rel": "sources/SP-efficient-llm-2026/publication/v2/validated-source-manifest.json",
        "review_rel": "sources/SP-efficient-llm-2026/publication/v2/reader-surface-semantic-review-v2.json",
        "surface_rel": "sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json",
        "readback_status": "SP_RECEIPT_READBACK_PASS",
        "readback_stdout_rel": "notes/rephase-1-reader-layout-20261226/source-operation/run-source-01/SP-receipt-readback.stdout.log",
        "readback_post_rel": "notes/rephase-1-reader-layout-20261226/source-operation/run-source-01/SP-receipt-readback-post.json",
        "source_stdout_rel": "notes/rephase-1-reader-layout-20261226/source-operation/run-source-01/SP-source.stdout.log",
        "source_post_rel": "notes/rephase-1-reader-layout-20261226/source-operation/run-source-01/SP-source-post.json",
        "triple": SP_TRIPLE,
        "receipt_pin": (83597, "e3980a5a3a7ea234ab61dbc48da58faa9d8a05e858f460c6062035c800f8ee40", "0o644"),
        "receipt_self": "4a6d81f6e6f140d2bbcbcb4676d8af762ff886fe6007ecca613cd45f1b2c7cc9",
        "review_pin": (24467, "b4e26a0e70e93428a9625c3b47c9006fd6e7936f2ec4c1ae339edd6e289176f1", "0o664"),
        "review_self": "24fb55821187c014e5348b2382e2097e4702139de4be3b45c350f0d0c67e1542",
        "surface_pin": (256796, "28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411", "0o644"),
        "new_files": SP_NEW_FILES, "new_dirs": ["surveys", "surveys/special", "surveys/special/efficient-llm-2026"],
    },
    "W34": {
        "issue_id": "2026-W34", "route": "WEEKLY_GENERATED_V2", "profile": "WEEKLY_MAGAZINE", "workflow": "weekly",
        "survey_root_rel": "surveys/weekly/2026-W34",
        "receipt_rel": "sources/2026-W34/publication/v2/validated-source-manifest.json",
        "review_rel": "sources/2026-W34/publication/v2/reader-surface-semantic-review-v2.json",
        "surface_rel": "sources/2026-W34/publication/v2/reader-surface-input-v2.json",
        "readback_status": "W34_RECEIPT_READBACK_PASS",
        "readback_stdout_rel": "notes/rephase-1-reader-layout-20261226/weekly-02/run-weekly-02/W34-receipt-readback.stdout.log",
        "readback_post_rel": "notes/rephase-1-reader-layout-20261226/weekly-02/run-weekly-02/W34-receipt-readback-post.json",
        "source_stdout_rel": "notes/rephase-1-reader-layout-20261226/weekly-02/run-weekly-02/W34-source.stdout.log",
        "source_post_rel": "notes/rephase-1-reader-layout-20261226/weekly-02/run-weekly-02/W34-source-post.json",
        "triple": W34_TRIPLE,
        "receipt_pin": (171490, "fe6eec1a0f2faea532c30d54a4870a02b77e97328857c30bc9364fef7d7a5b1c", "0o664"),
        "receipt_self": "d438423983329d97a7a5db3646e356c1186e30bfb9d3cbae4baede9097e3d65f",
        "review_pin": (20769, "f2e97dc28c93e819d552f4e37e0e54a1a934bd3df8372ebd437c59565141a195", "0o664"),
        "review_self": "da3b0d6cd25ecbb8d8b86cae902b38a39052996464b1ba1d210ba180682909dd",
        "surface_pin": (101135, "f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a", "0o664"),
        "new_files": W34_NEW_FILES, "new_dirs": ["sources/2026-W34/publication/v2/quality", "surveys/weekly", "surveys/weekly/2026-W34"],
    },
}

PROCESS_CONSTRAINTS = None
class PdfOpError(RuntimeError):
    pass


def utc():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def s256b(b):
    return hashlib.sha256(b).hexdigest()


def s256f(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def jd(o):
    return s256b(json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())


def readr(p, label):
    p = pathlib.Path(p)
    st = os.lstat(p)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        raise PdfOpError(f"{label} missing/symlink/nonregular: {p}")
    return p.read_bytes()


def strictj(b, label):
    def hook(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise PdfOpError(f"{label}: duplicate JSON key {k!r}")
            d[k] = v
        return d
    try:
        return json.loads(b.decode(), object_pairs_hook=hook)
    except PdfOpError:
        raise
    except Exception as e:
        raise PdfOpError(f"{label} invalid JSON: {e}") from e


def readj(p, label):
    return strictj(readr(p, label), label)


def realdir(p, label):
    st = os.lstat(p)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
        raise PdfOpError(f"{label} missing/symlink/non-dir: {p}")


def nolink(p, root, label):
    p = pathlib.Path(p)
    cur = pathlib.Path(root)
    try:
        rel = p.relative_to(cur)
    except ValueError as e:
        raise PdfOpError(f"{label} escapes root: {p}") from e
    for part in rel.parts:
        cur = cur / part
        if stat.S_ISLNK(os.lstat(cur).st_mode):
            raise PdfOpError(f"{label} symlink component: {cur}")


def wrx(p, data, mode=0o664):
    p = pathlib.Path(p)
    realdir(p.parent, f"parent of {p}")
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
    os.chmod(p, mode)
    return p


def wjsonx(p, o, mode=0o664):
    b = (json.dumps(o, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    wrx(p, b, mode)
    return {"path": str(p), "bytes": len(b), "sha256": s256b(b)}


def pin_ws(rel, size, sha, label, mode=None):
    p = WS / rel
    nolink(p, WS, label)
    st = os.lstat(p)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        raise PdfOpError(f"{label} missing/symlink/nonregular: {rel}")
    if st.st_nlink != 1:
        raise PdfOpError(f"{label} nlink != 1: {rel}")
    b = p.read_bytes()
    if (size is not None and len(b) != size) or (sha is not None and s256b(b) != sha):
        raise PdfOpError(f"{label} pin mismatch: {rel}")
    m = oct(stat.S_IMODE(st.st_mode))
    if mode is not None and m != mode:
        raise PdfOpError(f"{label} mode mismatch: {rel}")
    return {"rel": rel, "bytes": len(b), "sha256": s256b(b), "mode": m, "nlink": 1}


def pin_abs(p, size, sha, label):
    p = pathlib.Path(p)
    st = os.lstat(p)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise PdfOpError(f"{label} missing/symlink/nonregular/nlink: {p}")
    b = readr(p, label)
    if len(b) != size or s256b(b) != sha:
        raise PdfOpError(f"{label} pin mismatch: {p}")
    return {"path": str(p), "bytes": len(b), "sha256": s256b(b)}


def apply_constraints():
    global PROCESS_CONSTRAINTS
    nb = os.nice(0)
    try:
        os.nice(LOW_PRIORITY_NICE)
        resource.setrlimit(resource.RLIMIT_AS, (RLIMIT_AS_BYTES, RLIMIT_AS_BYTES))
        na = os.nice(0)
        soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    except BaseException as e:
        raise PdfOpError(f"nice/RLIMIT_AS setup failed: {e}") from e
    if na < nb + LOW_PRIORITY_NICE or na < LOW_PRIORITY_NICE:
        raise PdfOpError(f"nice verification failed {nb}->{na}")
    if (soft, hard) != (RLIMIT_AS_BYTES, RLIMIT_AS_BYTES):
        raise PdfOpError(f"RLIMIT_AS verification failed {(soft, hard)}")
    PROCESS_CONSTRAINTS = {
        "nice_before": int(nb), "nice_after": int(na), "requested_nice_increment": LOW_PRIORITY_NICE,
        "rlimit_as_soft_bytes": int(soft), "rlimit_as_hard_bytes": int(hard),
        "child_inherits_nice_and_rlimit_as": True, "no_concurrent_heavy_work": True,
    }
    return PROCESS_CONSTRAINTS


def check_constraints():
    if PROCESS_CONSTRAINTS is None:
        raise PdfOpError("constraints not applied")
    nice = os.nice(0)
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    if nice != PROCESS_CONSTRAINTS["nice_after"] or (soft, hard) != (RLIMIT_AS_BYTES, RLIMIT_AS_BYTES):
        raise PdfOpError(f"constraints changed: nice={nice} rlimit={(soft, hard)}")
    return {"nice_current": int(nice), "rlimit_as_soft_bytes": int(soft), "rlimit_as_hard_bytes": int(hard), "constraints_active": True}


def walk_state(root, skip_git=True):
    root = pathlib.Path(root)
    realdir(root, "state root")
    files, dirs, dm, nodes, bad = {}, [], {}, {}, []
    total = 0

    def rec(dp, pref):
        nonlocal total
        for e in sorted(os.scandir(dp), key=lambda x: x.name):
            rel = e.name if not pref else pref + "/" + e.name
            if skip_git and not pref and e.name == ".git":
                continue
            st = e.stat(follow_symlinks=False)
            kind = ("dir" if stat.S_ISDIR(st.st_mode) else "file" if stat.S_ISREG(st.st_mode)
                    else "link" if stat.S_ISLNK(st.st_mode) else "other")
            mode = oct(stat.S_IMODE(st.st_mode))
            nodes[rel] = {"dev": int(st.st_dev), "ino": int(st.st_ino), "nlink": int(st.st_nlink),
                          "mtime_ns": int(st.st_mtime_ns), "ctime_ns": int(st.st_ctime_ns), "mode": mode, "kind": kind}
            if kind == "dir":
                dirs.append(rel); dm[rel] = mode; rec(pathlib.Path(e.path), rel)
            elif kind == "file":
                b = pathlib.Path(e.path).read_bytes()
                files[rel] = {"bytes": len(b), "sha256": s256b(b), "mode": mode, "nlink": int(st.st_nlink)}
                total += len(b)
            else:
                bad.append(rel)
    rec(root, "")
    return {"files": files, "dirs": sorted(dirs), "dir_modes": dm, "nodes": nodes, "bad": bad,
            "count": len(files), "dir_count": len(dirs), "total_bytes": total,
            "inventory_sha256": jd(files), "content_digest": jd({"files": files, "dirs": sorted(dirs), "dir_modes": dm}),
            "dirs_digest": jd(sorted(dirs)), "nodes_meta_digest": jd(nodes)}


def state_hashes(s):
    keys = ("count", "dir_count", "total_bytes", "inventory_sha256", "content_digest", "dirs_digest", "nodes_meta_digest")
    return {"worktree": {k: s["worktree"][k] for k in keys}, "git": {k: s["git"][k] for k in keys}, "index_sha256": s["index_sha256"]}


def snapshot_candidate():
    if CAND.is_symlink() or not CAND.is_dir() or not (CAND / ".git").is_dir() or (CAND / ".git").is_symlink():
        raise PdfOpError("candidate-work/.git invalid")
    wt = walk_state(CAND, True)
    git = walk_state(CAND / ".git", False)
    if wt["bad"] or git["bad"]:
        raise PdfOpError("candidate state symlink/nonregular")
    if any(r["nlink"] != 1 for r in wt["files"].values()) or any(r["nlink"] != 1 for r in git["files"].values()):
        raise PdfOpError("candidate state nlink != 1")
    if any("__pycache__" in rel.split("/") or rel.endswith(".pyc") for rel in wt["files"]):
        raise PdfOpError("candidate pycache/pyc present")
    return {"worktree": wt, "git": git, "index_sha256": s256f(CAND / ".git/index")}


def snapshot_prior():
    rows = []
    total = 0
    for root in PRIOR_PACKET_ROOTS:
        root = pathlib.Path(root)
        realdir(root, "prior packet root")

        def rec(dp, pref):
            nonlocal total
            for e in sorted(os.scandir(dp), key=lambda x: x.name):
                p = pathlib.Path(e.path)
                if p == PDFOP or PDFOP in p.parents:
                    continue
                rel = e.name if not pref else pref + "/" + e.name
                st = e.stat(follow_symlinks=False)
                if stat.S_ISLNK(st.st_mode):
                    raise PdfOpError(f"prior packet symlink: {p}")
                if stat.S_ISDIR(st.st_mode):
                    rec(p, rel)
                elif stat.S_ISREG(st.st_mode):
                    b = p.read_bytes()
                    total += len(b)
                    rows.append({"root": str(root.relative_to(WS)), "rel": rel, "bytes": len(b), "sha256": s256b(b),
                                 "mode": oct(stat.S_IMODE(st.st_mode)), "nlink": int(st.st_nlink)})
                else:
                    raise PdfOpError(f"prior packet nonregular: {p}")
        rec(root, "")
    rows.sort(key=lambda r: (r["root"], r["rel"]))
    return {"count": len(rows), "total_bytes": total, "digest": jd(rows)}


def snapshot_shared():
    roots = [pathlib.Path("/home/eariver/.TinyTeX/texmf-var"), pathlib.Path("/home/eariver/.TinyTeX/texmf-config"),
             pathlib.Path("/home/eariver/.TinyTeX/texmf-local"), pathlib.Path("/home/eariver/.cache/fontconfig")]
    entries = []
    total = 0
    for root in roots:
        if not os.path.lexists(root):
            entries.append({"path": str(root), "exists": False})
            continue
        rst = os.lstat(root)
        if stat.S_ISLNK(rst.st_mode) or not stat.S_ISDIR(rst.st_mode):
            raise PdfOpError(f"shared cache unsafe: {root}")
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
                    total += cst.st_size
                    entries.append({"root": str(root), "rel": rel, "kind": "file", "mode": oct(stat.S_IMODE(cst.st_mode)), "bytes": int(cst.st_size), "mtime_ns": int(cst.st_mtime_ns), "sha256": s256f(child)})
                else:
                    entries.append({"root": str(root), "rel": rel, "kind": "other", "mode": oct(stat.S_IMODE(cst.st_mode))})
    entries.sort(key=lambda x: (x["root"], x.get("rel", ""), x["kind"]))
    return {"entries": entries, "digest": jd(entries), "total_bytes": total, "entry_count": len(entries)}


def check_expected782(cand):
    pin_ws("notes/rephase-1-reader-layout-20261226/source-epoch/expected782.json", *EXPECTED782_PIN, "expected782")
    doc = readj(PACKET / "source-epoch/expected782.json", "expected782")
    if doc.get("intended_files") != 782 or (doc.get("source_epoch_head"), doc.get("source_epoch_parent"), doc.get("source_epoch_tree")) != (HEAD, PARENT, TREE):
        raise PdfOpError("expected782 identity mismatch")
    rows = doc.get("files") or {}
    if len(rows) != 782:
        raise PdfOpError("expected782 rows != 782")
    wf = cand["worktree"]["files"]
    bad = []
    for rel, row in rows.items():
        a = wf.get(rel)
        if a is None or (a["bytes"], a["sha256"], a["mode"], a["nlink"], row.get("kind")) != (row.get("bytes"), row.get("sha256"), row.get("physical_mode"), 1, "file"):
            bad.append(rel)
            if len(bad) >= 8:
                break
    if bad:
        raise PdfOpError(f"expected782 mismatches: {bad}")
    st = rows.get(STYLE_TEMPLATE_REL) or {}
    if (st.get("bytes"), st.get("sha256"), st.get("physical_mode")) != STYLE_PIN:
        raise PdfOpError("expected782 style pin mismatch")
    return {"rows": 782, "all_match": True, "source_epoch_head": HEAD, "style_sha256": st["sha256"]}


def check_toolchain():
    lst = os.lstat(LUALATEX)
    if not stat.S_ISLNK(lst.st_mode) or os.readlink(LUALATEX) != "luahbtex" or pathlib.Path(os.path.realpath(LUALATEX)) != LUALATEX_REAL:
        raise PdfOpError("lualatex symlink/real mismatch")
    lr = pin_abs(LUALATEX_REAL, *TOOLCHAIN_PINS["lualatex_real"], "luahbtex real")
    bi = pin_abs(BIBER, *TOOLCHAIN_PINS["biber"], "biber")
    fm = pin_abs(LUALATEX_FMT, *TOOLCHAIN_PINS["lualatex_fmt"], "lualatex fmt")
    rel = readr(TINYTEX_RELEASE, "TinyTeX release").decode("utf-8", "replace")
    first = rel.splitlines()[0] if rel else ""
    if "version 2026" not in first:
        raise PdfOpError("TinyTeX release not 2026")
    return {"tinytex_root": "/home/eariver/.TinyTeX", "release_line": first,
            "lualatex": {"invocation_path": str(LUALATEX), "lstat_symlink": True, "link_target": "luahbtex", "real_path": str(LUALATEX_REAL), "real_bytes": lr["bytes"], "real_sha256": lr["sha256"]},
            "biber": {"path": str(BIBER), "real_path": str(BIBER), "bytes": bi["bytes"], "sha256": bi["sha256"]},
            "lualatex_format": {"path": str(LUALATEX_FMT), "bytes": fm["bytes"], "sha256": fm["sha256"]}}


def check_lua():
    li = pin_abs(LUA_FILE, *TOOLCHAIN_PINS["lua_file"], "lua file")
    gi = pin_abs(LUA_GEN, *TOOLCHAIN_PINS["lua_gen"], "lua gen")
    lt = readr(LUA_FILE, "lua file").decode()
    gt = readr(LUA_GEN, "lua gen").decode()
    ck = {
        "has_lfs_iswritablefile_branch": "lfs.iswritablefile" in lt,
        "has_io_open_fallback": 'name .. "/m_t_x_t_e_s_t.tmp"' in lt,
        "has_is_writable_assignment": "file.is_writable = lfs.iswritablefile" in lt,
        "cache_reads_TEXMFCACHE": "$TEXMFCACHE" in gt,
        "cache_uses_file_is_writable": "file.is_writable(cachepath)" in gt,
    }
    if not all(ck.values()):
        raise PdfOpError(f"lua path inspection failed: {ck}")
    return {"file_is_writable_source": li, "cache_generation_source": gi, "checks": ck,
            "texmf_cache_env": "./texcache",
            "observed_behavior": "file.is_writable uses lfs.iswritablefile or relative io.open test; cache loop uses $TEXMFCACHE relative ./texcache under cwd; paranoid output rejects hidden/absolute paths"}


def check_timestamp():
    rd = pin_ws("notes/rephase-1-reader-layout-20261226/source-epoch/README.md", 11933, "81ce32e6610e4101a23080a671bad876aec19860f37240f4f197e77ff62e30e8", "source-epoch README")
    raw = pin_ws("notes/rephase-1-reader-layout-20261226/source-epoch/raw/cat-file-commit-after-stdout.bin", 2085, "71d450106567f6e8290f5d25fefd34057ae5421546cb00164aad851a2aac3c74", "raw commit")
    body = readr(PACKET / "source-epoch/raw/cat-file-commit-after-stdout.bin", "raw commit")
    sha1 = hashlib.sha1(b"commit " + str(len(body)).encode() + b"\x00" + body).hexdigest()
    if sha1 != HEAD:
        raise PdfOpError(f"raw commit sha1 mismatch: {sha1}")
    lines = body.decode().splitlines()
    if f"tree {TREE}" not in lines or f"parent {PARENT}" not in lines:
        raise PdfOpError("raw commit tree/parent mismatch")
    auth = [x for x in lines if x.startswith("author ") or x.startswith("committer ")]
    if len(auth) != 2:
        raise PdfOpError("raw commit author/committer count mismatch")
    for x in auth:
        m = re.search(r" (\d+) ([+-]\d{4})$", x)
        if not m or m.group(2) != "+0900" or int(m.group(1)) != int(SOURCE_DATE_EPOCH):
            raise PdfOpError(f"raw commit timestamp mismatch: {x}")
    ts = dt.datetime.fromtimestamp(int(SOURCE_DATE_EPOCH), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if ts != TOOL_TIMESTAMP_UTC:
        raise PdfOpError(f"UTC timestamp mismatch: {ts}")
    txt = readr(PACKET / "source-epoch/README.md", "README").decode()
    for tok in (SOURCE_DATE_EPOCH, TOOL_TIMESTAMP_UTC, HEAD, PARENT, TREE):
        if tok not in txt:
            raise PdfOpError(f"README missing token: {tok}")
    return {"source_epoch_readme": rd["rel"], "raw_commit_path": raw["rel"], "raw_commit_sha256": raw["sha256"],
            "commit_sha1": sha1, "commit_head": HEAD, "commit_parent": PARENT, "commit_tree": TREE,
            "source_date_epoch": int(SOURCE_DATE_EPOCH), "tool_timestamp_utc": ts}


def load_helper():
    plan = readj(SOOP / "plan.json", "source plan")
    conf = readj(SOOP / "independent-confirmation.json", "source confirmation")
    psha, csha = s256f(SOOP / "plan.json"), s256f(SOOP / "independent-confirmation.json")
    sup = readr(WS / SOURCE_SUPERVISOR_REL, "source supervisor")
    ssha = s256b(sup)
    if plan.get("schema") != "rephase-1-reader-source-sequence-v1" or plan.get("operation") != "run-source-01" or plan.get("scope") != "SOURCE_SEQUENCE_SP_THEN_W34":
        raise PdfOpError("source plan identity mismatch")
    if conf.get("schema_version") != "rephase-1-reader-source-sequence-confirmation-v1" or conf.get("verdict") != "PASS" or conf.get("independent_of_author_and_implementer") is not True:
        raise PdfOpError("source confirmation invalid")
    if conf.get("plan_sha256") != psha or conf.get("supervisor_sha256") != ssha or (plan.get("supervisor") or {}).get("sha256") != ssha or (plan.get("supervisor") or {}).get("path") != SOURCE_SUPERVISOR_REL:
        raise PdfOpError("source supervisor/plan pins mismatch")
    if conf.get("approved_scope") != plan.get("scope") or conf.get("approved_operation") != plan.get("operation") or not str(conf.get("confirmed_utc", "")).endswith("Z"):
        raise PdfOpError("source confirmation scope/timestamp mismatch")
    if (plan.get("supervisor") or {}).get("v5_blocks") != V5_PINS:
        raise PdfOpError("plan v5 pins mismatch")
    txt = sup.decode()
    tree = ast.parse(txt)
    lines = txt.splitlines()
    found, selected = {}, []
    forbidden_source = {"cmd_plan", "cmd_data_preflight", "cmd_smoke", "cmd_execute", "execute_plan", "verify_route_post", "verify_sp_data"}
    forbidden_loaded = forbidden_source | {"run_sequence", "main"}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            if node.name in V5_PINS:
                found[node.name] = s256b("\n".join(lines[node.lineno - 1:node.end_lineno]).encode())
                selected.append(node)
            if node.name in forbidden_source:
                raise PdfOpError(f"forbidden old runner function present: {node.name}")
    if found != V5_PINS or len(selected) != len(V5_PINS):
        raise PdfOpError(f"v5 block pin mismatch: {found}")
    future = ast.ImportFrom(module="__future__", names=[ast.alias(name="annotations")], level=0)
    mod = ast.Module(body=[future] + selected, type_ignores=[])
    ast.fix_missing_locations(mod)
    ns = {"__name__": "pinned_layout_v5_blocks", "dt": dt, "hashlib": hashlib, "json": json, "os": os,
          "pathlib": pathlib, "signal": signal, "stat": stat, "subprocess": subprocess, "sys": sys, "time": time, "traceback": traceback}
    exec(compile(mod, str(WS / SOURCE_SUPERVISOR_REL), "exec"), ns)
    if any(n in ns for n in forbidden_loaded) or not callable(ns.get("run_supervised")):
        raise PdfOpError("forbidden loaded name or missing run_supervised")
    return ns, {
        "helper_source": SOURCE_SUPERVISOR_REL, "helper_source_bytes": len(sup), "helper_source_sha256": ssha,
        "plan_path": str((SOOP / "plan.json").relative_to(WS)), "plan_sha256": psha,
        "confirmation_sha256": csha, "confirmation_confirmed_utc": conf.get("confirmed_utc"),
        "v5_blocks_verified": True, "v5_block_pins": found, "loaded_helper_names": sorted(V5_PINS),
        "old_runner_functions_loaded": False, "pdf_operation_invokes_only": "run_supervised",
    }
def verify_preserved(pins, cand):
    wf, nodes = cand["worktree"]["files"], cand["worktree"]["nodes"]
    out = {}
    for label, p in sorted(pins.items()):
        rel = p["rel"]
        a = wf.get(rel)
        if a is None or (a["bytes"], a["sha256"], a["mode"], a["nlink"]) != (p.get("bytes"), p.get("sha256"), p.get("mode"), 1) or (nodes.get(rel) or {}).get("kind") != "file":
            raise PdfOpError(f"preserved pin mismatch: {label} {rel}")
        out[label] = {"rel": rel, "bytes": a["bytes"], "sha256": a["sha256"], "mode": a["mode"]}
    return out


def norm_new(rows):
    return sorted((r.get("rel"), r.get("bytes"), r.get("sha256"), r.get("mode"), r.get("nlink")) for r in rows)


def exp_new(rows):
    return sorted((rel, size, sha, mode, 1) for rel, size, sha, mode in rows)


def verify_new_files(rows, expected, cand, label, dirs):
    if norm_new(rows) != exp_new(expected):
        raise PdfOpError(f"{label} new_files mismatch")
    wf = cand["worktree"]["files"]
    for rel, size, sha, mode, nlink in exp_new(expected):
        a = wf.get(rel)
        if a is None or (a["bytes"], a["sha256"], a["mode"], a["nlink"]) != (size, sha, mode, nlink):
            raise PdfOpError(f"{label} new file candidate mismatch: {rel}")
    for d in dirs:
        if d not in cand["worktree"]["dirs"]:
            raise PdfOpError(f"{label} dir missing in candidate: {d}")
    return len(expected)


def pin_cand_file(cand, rel, pin, label):
    a = cand["worktree"]["files"].get(rel)
    if a is None or (a["bytes"], a["sha256"], a["mode"], a["nlink"]) != (pin[0], pin[1], pin[2], 1):
        raise PdfOpError(f"{label} candidate pin mismatch: {rel}")
    return {"rel": rel, "bytes": a["bytes"], "sha256": a["sha256"], "mode": a["mode"], "nlink": 1}


def verify_readback_route(route, stdout, post, cand):
    cfg = ROUTES[route]
    so = pin_ws(cfg["readback_stdout_rel"], None, None, f"{route} stdout")
    po = pin_ws(cfg["readback_post_rel"], None, None, f"{route} post")
    if stdout.get("status") != cfg["readback_status"] or stdout.get("issue_id") != cfg["issue_id"] or stdout.get("route") != cfg["route"] or stdout.get("receipt_status") != "ESTABLISHED":
        raise PdfOpError(f"{route} readback stdout identity mismatch")
    if stdout.get("receipt_path") != cfg["receipt_rel"] or stdout.get("review_path") != cfg["review_rel"] or stdout.get("surface_path") != cfg["surface_rel"]:
        raise PdfOpError(f"{route} readback path mismatch")
    if stdout.get("review_decision") != "PASS" or stdout.get("review_status") != "PASSED":
        raise PdfOpError(f"{route} review not PASS")
    if post.get("status") != "POST_PASS" or post.get("stdout_spec_valid") is not True or post.get("step_key") != f"{route}_RECEIPT_READBACK" or post.get("git_db_unchanged") is not True:
        raise PdfOpError(f"{route} readback post invalid")
    for k in ("changed_existing_files", "gone_files", "new_files", "new_dirs", "removed_dirs", "allowed_existing_dir_metadata_change"):
        if post.get(k) != []:
            raise PdfOpError(f"{route} readback post nonempty {k}")
    b = post.get("readback_binding") or {}
    rels = {"primary": f"{cfg['survey_root_rel']}/main.tex", "bibliography": f"{cfg['survey_root_rel']}/references.bib", "style": f"{cfg['survey_root_rel']}/jgaisurvey.sty"}
    if b.get("all_bindings_match") is not True or b.get("receipt_rel") != cfg["receipt_rel"] or b.get("review_rel") != cfg["review_rel"] or b.get("surface_rel") != cfg["surface_rel"] or b.get("output_rels") != rels:
        raise PdfOpError(f"{route} readback binding mismatch")
    pin_cand_file(cand, cfg["receipt_rel"], cfg["receipt_pin"], f"{route} receipt")
    rb = readr(CAND / cfg["receipt_rel"], f"{route} receipt")
    if s256b(rb) != stdout.get("receipt_file_sha256") or s256b(rb) != cfg["receipt_pin"][1]:
        raise PdfOpError(f"{route} receipt file sha mismatch")
    rec = strictj(rb, f"{route} receipt")
    if rec.get("issue_id") != cfg["issue_id"] or rec.get("route") != cfg["route"] or rec.get("status") != "ESTABLISHED":
        raise PdfOpError(f"{route} receipt identity/status mismatch")
    if rec.get("receipt_sha256") != stdout.get("receipt_sha256") or rec.get("receipt_sha256") != cfg["receipt_self"]:
        raise PdfOpError(f"{route} receipt self mismatch")
    if jd({k: v for k, v in rec.items() if k != "receipt_sha256"}) != cfg["receipt_self"]:
        raise PdfOpError(f"{route} receipt self recompute mismatch")
    exp_out = {"primary": {"path": rels["primary"], "sha256": cfg["triple"]["main.tex"][1]},
               "bibliography": {"path": rels["bibliography"], "sha256": cfg["triple"]["references.bib"][1]},
               "style": {"path": rels["style"], "sha256": cfg["triple"]["jgaisurvey.sty"][1]}}
    if rec.get("outputs") != exp_out or stdout.get("outputs") != exp_out:
        raise PdfOpError(f"{route} outputs mismatch")
    for name, (size, sha, mode) in cfg["triple"].items():
        a = cand["worktree"]["files"].get(f"{cfg['survey_root_rel']}/{name}")
        if a is None or (a["bytes"], a["sha256"], a["mode"], a["nlink"]) != (size, sha, mode, 1):
            raise PdfOpError(f"{route} actual trio mismatch: {name}")
    pin_cand_file(cand, cfg["review_rel"], cfg["review_pin"], f"{route} review")
    rev = readj(CAND / cfg["review_rel"], f"{route} review")
    if rev.get("review_sha256") != cfg["review_self"] or stdout.get("review_self_sha256") != cfg["review_self"] or jd({k: v for k, v in rev.items() if k != "review_sha256"}) != cfg["review_self"]:
        raise PdfOpError(f"{route} review self mismatch")
    if stdout.get("review_file_sha256") != cfg["review_pin"][1] or s256f(CAND / cfg["review_rel"]) != cfg["review_pin"][1]:
        raise PdfOpError(f"{route} review file sha mismatch")
    pin_cand_file(cand, cfg["surface_rel"], cfg["surface_pin"], f"{route} surface")
    if stdout.get("surface_sha256") != cfg["surface_pin"][1] or s256f(CAND / cfg["surface_rel"]) != cfg["surface_pin"][1]:
        raise PdfOpError(f"{route} surface sha mismatch")
    return {"route": route, "issue_id": cfg["issue_id"], "route_name": cfg["route"], "readback_status": stdout["status"],
            "readback_stdout_path": cfg["readback_stdout_rel"], "readback_stdout_sha256": so["sha256"],
            "readback_post_path": cfg["readback_post_rel"], "readback_post_sha256": po["sha256"],
            "receipt_path": cfg["receipt_rel"], "receipt_file_sha256": cfg["receipt_pin"][1], "receipt_sha256": cfg["receipt_self"],
            "review_path": cfg["review_rel"], "review_file_sha256": cfg["review_pin"][1], "review_self_sha256": cfg["review_self"],
            "surface_path": cfg["surface_rel"], "surface_sha256": cfg["surface_pin"][1],
            "outputs": exp_out, "readback_binding_all_match": True}


def verify_source_evidence(cand):
    pins = {k: pin_ws(rel, size, sha, f"evidence {k}") for k, (rel, size, sha) in EVIDENCE.items()}
    # W34 weekly plan/confirmation/run evidence
    wp = readj(WEEKLY / "plan.json", "weekly plan")
    wc = readj(WEEKLY / "independent-confirmation.json", "weekly confirmation")
    rev = readj(WEEKLY / "run-weekly-02/run-evidence.json", "weekly run evidence")
    if wp.get("schema") != "rephase-1-reader-weekly-recovery-v1" or wp.get("operation") != "run-weekly-02" or wp.get("scope") != "W34_SEQUENCE_FROM_SP_RECEIPT_POST":
        raise PdfOpError("weekly plan identity mismatch")
    if wc.get("schema_version") != "rephase-1-reader-weekly-recovery-confirmation-v1" or wc.get("verdict") != "PASS" or wc.get("independent_of_author_and_implementer") is not True:
        raise PdfOpError("weekly confirmation invalid")
    if wc.get("plan_sha256") != pins["weekly_plan"]["sha256"] or wc.get("supervisor_sha256") != pins["weekly_supervisor"]["sha256"]:
        raise PdfOpError("weekly confirmation pins mismatch")
    if wc.get("approved_scope") != wp.get("scope") or wc.get("approved_operation") != wp.get("operation"):
        raise PdfOpError("weekly confirmation scope mismatch")
    if rev.get("operation") != "run-weekly-02" or rev.get("scope") != "W34_SEQUENCE_FROM_SP_RECEIPT_POST" or rev.get("status") != "W34_SEQUENCE_PASS":
        raise PdfOpError("weekly run evidence status mismatch")
    if rev.get("plan_sha256") != pins["weekly_plan"]["sha256"] or rev.get("confirmation_sha256") != pins["weekly_confirmation"]["sha256"] or rev.get("supervisor_sha256") != pins["weekly_supervisor"]["sha256"]:
        raise PdfOpError("weekly run evidence pin mismatch")
    if rev.get("failures") != [] or rev.get("completed_steps") != ["W34_SOURCE", "W34_RECEIPT_READBACK"]:
        raise PdfOpError("weekly run completion mismatch")
    for sk in ("W34_SOURCE", "W34_RECEIPT_READBACK"):
        st = (rev.get("steps") or {}).get(sk) or {}
        ch = st.get("child") or {}
        if st.get("status") != "PASS" or ch.get("exception") is not None or ch.get("timed_out") or ch.get("returncode") != 0 or ch.get("leader_reaped") is not True or ch.get("group_cleanup_failed") or ch.get("group_gone_after_reap") is not True or ch.get("residual_members_at_normal_exit"):
            raise PdfOpError(f"weekly step child/status failure: {sk}")
        for rk in ("DATA", "REAL", "marker", "post_file"):
            r = st.get(rk) or {}
            b = readr(WS / r.get("path", ""), f"weekly {sk} {rk}")
            if ("bytes" in r and len(b) != r["bytes"]) or s256b(b) != r.get("sha256"):
                raise PdfOpError(f"weekly step ref mismatch: {sk} {rk}")
        raw = st.get("raw_files") or {}
        ob = readr(WEEKLY / "run-weekly-02" / raw.get("stdout", ""), f"weekly {sk} stdout")
        eb = readr(WEEKLY / "run-weekly-02" / raw.get("stderr", ""), f"weekly {sk} stderr")
        if (len(ob), s256b(ob)) != ((st.get("stdout") or {}).get("bytes"), (st.get("stdout") or {}).get("sha256")):
            raise PdfOpError(f"weekly stdout pin mismatch: {sk}")
        if (len(eb), s256b(eb)) != ((st.get("stderr") or {}).get("bytes"), (st.get("stderr") or {}).get("sha256")):
            raise PdfOpError(f"weekly stderr pin mismatch: {sk}")
    # SP source/readback raw docs
    sp_src_out = readj(SOOP / "run-source-01/SP-source.stdout.log", "SP source stdout")
    sp_src_doc = readj(SOOP / "run-source-01/SP-source-post.json", "SP source post")
    sp_src = sp_src_doc.get("post") or {}
    if sp_src_doc.get("stdout_json") != sp_src_out:
        raise PdfOpError("SP source stdout_json mismatch")
    if sp_src.get("status") != "POST_PASS" or sp_src.get("stdout_spec_valid") is not True or sp_src.get("step_key") != "SP_SOURCE" or sp_src.get("git_db_unchanged") is not True:
        raise PdfOpError("SP source post invalid")
    if sp_src.get("changed_existing_files") != [] or sp_src.get("gone_files") != [] or sp_src.get("new_dirs") != ROUTES["SP"]["new_dirs"] or norm_new(sp_src.get("new_files") or []) != exp_new(SP_NEW_FILES):
        raise PdfOpError("SP source post delta mismatch")
    sp_rb_out = readj(SOOP / "run-source-01/SP-receipt-readback.stdout.log", "SP readback stdout")
    sp_rb_doc = readj(SOOP / "run-source-01/SP-receipt-readback-post.json", "SP readback post")
    sp_rb = sp_rb_doc.get("post") or {}
    if sp_rb_doc.get("stdout_json") != sp_rb_out or sp_rb.get("pre_state_hashes") != sp_rb.get("post_state_hashes") or sp_rb.get("pre_state_hashes") != sp_src.get("post_state_hashes"):
        raise PdfOpError("SP readback chain mismatch")
    # W34 source/readback raw docs
    w34_src_out = readj(WEEKLY / "run-weekly-02/W34-source.stdout.log", "W34 source stdout")
    w34_src_doc = readj(WEEKLY / "run-weekly-02/W34-source-post.json", "W34 source post")
    w34_src = w34_src_doc.get("post") or {}
    if w34_src_doc.get("stdout_json") != w34_src_out:
        raise PdfOpError("W34 source stdout_json mismatch")
    if w34_src.get("status") != "POST_PASS" or w34_src.get("stdout_spec_valid") is not True or w34_src.get("step_key") != "W34_SOURCE" or w34_src.get("git_db_unchanged") is not True:
        raise PdfOpError("W34 source post invalid")
    if w34_src.get("changed_existing_files") != [] or w34_src.get("gone_files") != [] or w34_src.get("new_dirs") != ROUTES["W34"]["new_dirs"] or norm_new(w34_src.get("new_files") or []) != exp_new(W34_NEW_FILES):
        raise PdfOpError("W34 source post delta mismatch")
    if w34_src.get("pre_state_hashes") != sp_rb.get("post_state_hashes") or rev.get("initial_state_hashes") != sp_rb.get("post_state_hashes"):
        raise PdfOpError("W34 source pre/initial chain mismatch")
    w34_rb_out = readj(WEEKLY / "run-weekly-02/W34-receipt-readback.stdout.log", "W34 readback stdout")
    w34_rb_doc = readj(WEEKLY / "run-weekly-02/W34-receipt-readback-post.json", "W34 readback post")
    w34_rb = w34_rb_doc.get("post") or {}
    if w34_rb_doc.get("stdout_json") != w34_rb_out or w34_rb.get("pre_state_hashes") != w34_rb.get("post_state_hashes") or w34_rb.get("pre_state_hashes") != w34_src.get("post_state_hashes"):
        raise PdfOpError("W34 readback chain mismatch")
    if rev.get("final_state_hashes") != w34_rb.get("post_state_hashes"):
        raise PdfOpError("weekly final_state mismatch")
    for sk, docpost in (("W34_SOURCE", w34_src), ("W34_RECEIPT_READBACK", w34_rb)):
        if ((rev.get("steps") or {}).get(sk) or {}).get("post_state_hashes") != docpost.get("post_state_hashes"):
            raise PdfOpError(f"weekly step post state mismatch: {sk}")
    cand_hashes = state_hashes(cand)
    if w34_rb.get("post_state_hashes") != cand_hashes:
        raise PdfOpError("candidate state != W34 readback post")
    verify_new_files(sp_src.get("new_files") or [], SP_NEW_FILES, cand, "SP source", ROUTES["SP"]["new_dirs"])
    verify_new_files(w34_src.get("new_files") or [], W34_NEW_FILES, cand, "W34 source", ROUTES["W34"]["new_dirs"])
    sp_pres = verify_preserved(sp_rb.get("preserved_pins") or {}, cand)
    w34_pres = verify_preserved(w34_rb.get("preserved_pins") or {}, cand)
    if len(sp_pres) != 17 or len(w34_pres) != 22:
        raise PdfOpError(f"preserved pin counts unexpected {len(sp_pres)}/{len(w34_pres)}")
    sp_info = verify_readback_route("SP", sp_rb_out, sp_rb, cand)
    w34_info = verify_readback_route("W34", w34_rb_out, w34_rb, cand)
    return {"evidence_pins": pins, "weekly_run_status": rev.get("status"), "weekly_completed_steps": rev.get("completed_steps"),
            "sp_readback_post_state_hashes": sp_rb.get("post_state_hashes"),
            "w34_source_post_state_hashes": w34_src.get("post_state_hashes"),
            "w34_readback_post_state_hashes": w34_rb.get("post_state_hashes"),
            "candidate_state_hashes": cand_hashes, "preserved_pins_verified": {"SP": len(sp_pres), "W34": len(w34_pres)},
            "routes": {"SP": sp_info, "W34": w34_info},
            "note": "SP source-operation/run-source-01 has no omnibus run-evidence; verified SP raw source/readback posts+logs and chained state hashes to W34 run-weekly-02 run-evidence."}


def verify_inputs(route, source_ev, cand):
    cfg = ROUTES[route]
    root = CAND / cfg["survey_root_rel"]
    nolink(root, WS, "survey root")
    realdir(root, "survey root")
    entries = sorted(os.listdir(root))
    if entries != sorted(cfg["triple"].keys()):
        raise PdfOpError(f"survey root entries mismatch: {entries}")
    if cand["worktree"]["dir_modes"].get(cfg["survey_root_rel"]) != "0o775":
        raise PdfOpError("survey root mode mismatch")
    tp = CAND / STYLE_TEMPLATE_REL
    tb = readr(tp, "style template")
    if (len(tb), s256b(tb), oct(stat.S_IMODE(os.lstat(tp).st_mode))) != STYLE_PIN:
        raise PdfOpError("style template pin mismatch")
    outputs = source_ev["routes"][route]["outputs"]
    names = {"primary": "main.tex", "bibliography": "references.bib", "style": "jgaisurvey.sty"}
    inputs = {}
    records = []
    for role, name in names.items():
        row = outputs[role]
        rel = row["path"]
        if rel != f"{cfg['survey_root_rel']}/{name}":
            raise PdfOpError(f"receipt path mismatch {role}")
        p = root / name
        nolink(p, WS, f"input {name}")
        b = readr(p, f"input {name}")
        st = os.lstat(p)
        size, sha, mode = cfg["triple"][name]
        if stat.S_IMODE(st.st_mode) & 0o111 or st.st_nlink != 1 or len(b) != size or s256b(b) != sha or oct(stat.S_IMODE(st.st_mode)) != mode:
            raise PdfOpError(f"actual trio mismatch: {name}")
        if s256b(b) != row["sha256"]:
            raise PdfOpError(f"trio vs readback mismatch: {name}")
        snap = cand["worktree"]["files"].get(rel) or {}
        if (snap.get("bytes"), snap.get("sha256"), snap.get("mode"), snap.get("nlink")) != (size, sha, mode, 1):
            raise PdfOpError(f"trio snapshot mismatch: {name}")
        try:
            text = b.decode("utf-8")
        except UnicodeDecodeError as e:
            raise PdfOpError(f"input not UTF-8 {name}: {e}") from e
        inputs[name] = {"text": text, "data": b, "bytes": len(b), "sha256": s256b(b)}
        records.append({"role": role, "name": name, "rel": rel, "bytes": len(b), "sha256": s256b(b), "mode": mode, "nlink": 1})
    if tb != inputs["jgaisurvey.sty"]["data"]:
        raise PdfOpError("style bytes != template")
    scan = scan_safety(cfg, inputs, tb)
    return inputs, {"survey_root_rel": cfg["survey_root_rel"], "survey_root_entries": entries, "inputs": records,
                    "style_template": {"rel": STYLE_TEMPLATE_REL, "bytes": len(tb), "sha256": s256b(tb)}, "safety_scan": scan}


def scan_safety(cfg, inputs, tb):
    mt, bt, st = inputs["main.tex"]["text"], inputs["references.bib"]["text"], inputs["jgaisurvey.sty"]["text"]
    forbidden = ["input", "include", "includegraphics", "includepdf", "import", "subimport", "openin", "openout", "openfile",
                 "closein", "closeout", "read", "write", "write18", "immediate", "special", "directlua", "latelua", "luaexec",
                 "shellescape", "primitive", "pdfprimitive", "csname", "endcsname", "catcode", "uccode", "lccode", "everyjob",
                 "output", "jobname", "def", "edef", "gdef", "xdef", "let", "futurelet", "lstinputlisting", "verbatiminput",
                 "verbatim", "openout_any", "openin_any"]
    hits = {}
    for n in forbidden:
        c = len(re.findall(r"\\" + re.escape(n) + r"(?![A-Za-z@])", mt))
        if c:
            hits[n] = c
    if hits:
        raise PdfOpError(f"unsafe TeX commands in main.tex: {hits}")
    struct = {
        "documentclass_jlreq": mt.count(r"\documentclass[lualatex,a4paper,10pt]{jlreq}"),
        "usepackage_jgaisurvey": mt.count(r"\usepackage{jgaisurvey}"),
        "addbibresource_references": mt.count(r"\addbibresource{references.bib}"),
        "begin_document": mt.count(r"\begin{document}"), "end_document": mt.count(r"\end{document}"),
        "printbibliography": mt.count(r"\printbibliography"),
    }
    if struct != {"documentclass_jlreq": 1, "usepackage_jgaisurvey": 1, "addbibresource_references": 1, "begin_document": 1, "end_document": 1, "printbibliography": 1}:
        raise PdfOpError(f"unexpected main.tex structure: {struct}")
    fields = {}
    for m in re.finditer(r"(?m)^\s*([A-Za-z][A-Za-z0-9_-]*)\s*=", bt):
        fields[m.group(1)] = fields.get(m.group(1), 0) + 1
    if not set(fields) <= {"title", "author", "url", "urldate"}:
        raise PdfOpError(f"unexpected bib fields: {sorted(set(fields) - {'title','author','url','urldate'})}")
    urls = re.findall(r"(?mi)^\s*url\s*=\s*\{([^}]*)\}", bt)
    if any(not (u.startswith("https://") or u.startswith("http://")) for u in urls):
        raise PdfOpError("unexpected non-http bib URL")
    danger = {}
    for n in ["input", "include", "openout", "openin", "write", "read", "directlua", "latelua", "shellescape", "special"]:
        c = len(re.findall(r"\\" + re.escape(n) + r"(?![A-Za-z@])", bt))
        if c:
            danger[n] = c
    if danger or re.search(r"(?mi)^\s*file\s*=", bt):
        raise PdfOpError(f"unsafe bib content: {danger or 'file field'}")
    if s256b(st.encode()) != s256b(tb):
        raise PdfOpError("style != template")
    return {"main_tex_forbidden_command_hits": hits, "main_tex_structure_counts": struct, "bibliography_field_counts": fields,
            "bibliography_url_count": len(urls), "bibliography_unexpected_url_schemes": 0,
            "bibliography_safe_tex_escape_count": len(re.findall(r"\\[&_%#{}~^]", bt)), "bibliography_unsafe_commands": 0,
            "main_tex_url_command_count": len(re.findall(r"\\url\{", mt)), "external_resource_commands": 0, "unsafe_commands": 0,
            "style_matches_template": True, "style_sha256": s256b(tb),
            "note": "url/url fields are textual data only; no file/image/input/shell-escape commands"}
def check_env(env):
    for k in WRITABLE_KEYS:
        v = env.get(k)
        if not isinstance(v, str) or not v.startswith("./"):
            raise PdfOpError(f"writable env not relative: {k}={v!r}")
        parts = v.split("/")
        if len(parts) != 2 or not parts[1] or parts[1].startswith(".") or "\\" in v or "\x00" in v or "\n" in v or " " in v or "\t" in v:
            raise PdfOpError(f"unsafe writable env: {k}={v!r}")
    if env.get("TEXMFCACHE") != "./texcache" or env.get("shell_escape") != "f" or env.get("openout_any") != "p":
        raise PdfOpError("env policy mismatch")
    return {k: env[k] for k in WRITABLE_KEYS}


def layout(rt):
    build, records = rt / "build", rt / "records"
    caches = {n: build / n for n in CACHE_DIRS}
    return build, records, caches


def make_env(rt):
    build, records, caches = layout(rt)
    dirs = {"build": build, "records": records}
    dirs.update(caches)
    env = {
        "PATH": f"{TEX_BIN}:/usr/bin:/bin", "HOME": "./home", "TMPDIR": "./tmp", "TMP": "./tmp", "TEMP": "./tmp",
        "XDG_CACHE_HOME": "./xdg-cache", "XDG_CONFIG_HOME": "./xdg-config", "TEXMFHOME": "./texmfhome",
        "TEXMFVAR": "./texmfvar", "TEXMFCONFIG": "./texmfconfig", "TEXMFCACHE": "./texcache",
        "SOURCE_DATE_EPOCH": SOURCE_DATE_EPOCH, "FORCE_SOURCE_DATE": "1", "TZ": "UTC", "LANG": "C", "LC_ALL": "C",
        "shell_escape": "f", "openout_any": "p", "PYTHONDONTWRITEBYTECODE": "1",
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
        "GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "/bin/false", "GIT_SSH_COMMAND": "/bin/false",
        "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0",
    }
    check_env(env)
    return dirs, env


def hidden_name(n):
    return not n or n.startswith(".") or ".." in n or "/" in n or "\\" in n


def check_runtime_path(rt, route):
    p = pathlib.Path(rt)
    if not p.is_absolute() or p.parent.resolve() != RUNTIME_PARENT.resolve():
        raise PdfOpError("runtime must be absolute under .rephase-1-editorial-runtime")
    if not re.fullmatch(rf"reader-layout-pdf-{route}-\d{{8}}T\d{{6}}Z", p.name):
        raise PdfOpError(f"runtime name invalid: {p.name}")
    if os.path.lexists(p):
        raise PdfOpError(f"runtime already exists: {p}")
    nolink(RUNTIME_PARENT, WS, "runtime parent")
    realdir(RUNTIME_PARENT, "runtime parent")
    for bad in (CAND, CAND / ".git", WS / ".git", PDFOP, WS / "notes/rephase-1-reader-source-20261226"):
        rp, fp = str(p), str(bad.resolve())
        if rp == fp or rp.startswith(fp + os.sep) or fp.startswith(rp + os.sep):
            raise PdfOpError("runtime conflicts forbidden path")
    return p


def create_runtime(rt, route, data_ref):
    rt = check_runtime_path(rt, route)
    os.mkdir(rt, 0o775)
    dirs, env = make_env(rt)
    realdir(rt, "runtime")
    os.mkdir(dirs["build"], 0o775)
    os.mkdir(dirs["records"], 0o775)
    for n in CACHE_DIRS:
        os.mkdir(dirs[n], 0o775)
    for lab, d in dirs.items():
        realdir(d, f"runtime {lab}")
        if pathlib.Path(os.path.realpath(d)) != d:
            raise PdfOpError(f"runtime realpath mismatch {lab}")
        if lab == "build":
            if sorted(os.listdir(d)) != sorted(CACHE_DIRS):
                raise PdfOpError("runtime build creation mismatch")
        elif os.listdir(d):
            raise PdfOpError(f"runtime {lab} not empty after creation")
        if lab not in ("build", "records"):
            if hidden_name(d.name) or not os.access(d, os.W_OK | os.X_OK) or oct(stat.S_IMODE(os.lstat(d).st_mode)) != "0o775":
                raise PdfOpError(f"cache dir invalid {lab}")
    marker = {
        "schema": "rephase-1-reader-layout-pdf-marker-v1", "route": route, "created_utc": utc(), "exclusive": True,
        "runtime_root": str(rt), "data_record": data_ref, "recipe_steps": FIXED_STEPS,
        "source_date_epoch": int(SOURCE_DATE_EPOCH), "relative_writable_env": check_env(env),
        "process_constraints": PROCESS_CONSTRAINTS,
    }
    mp = dirs["records"] / "marker.json"
    mr = wjsonx(mp, marker)
    return rt, dirs, env, {"path": str(mp.relative_to(WS)), "absolute_path": str(mp), "bytes": mr["bytes"], "sha256": mr["sha256"]}


def check_runtime_real(rt, route, marker_path, marker_ref):
    realdir(rt, "runtime")
    if pathlib.Path(os.path.realpath(rt)) != rt:
        raise PdfOpError("runtime realpath mismatch")
    dirs, env = make_env(rt)
    check_env(env)
    for lab, d in dirs.items():
        realdir(d, f"runtime {lab}")
        if pathlib.Path(os.path.realpath(d)) != d:
            raise PdfOpError(f"runtime realpath mismatch {lab}")
    if sorted(os.listdir(dirs["build"])) != sorted(CACHE_DIRS):
        raise PdfOpError("build dir entries mismatch at REAL")
    if sorted(os.listdir(dirs["records"])) != ["marker.json"]:
        raise PdfOpError("records dir entries mismatch at REAL")
    for n in CACHE_DIRS:
        d = dirs[n]
        if hidden_name(d.name) or not d.is_dir() or d.is_symlink() or os.listdir(d) or not os.access(d, os.W_OK | os.X_OK) or oct(stat.S_IMODE(os.lstat(d).st_mode)) != "0o775":
            raise PdfOpError(f"cache dir invalid at REAL: {d}")
    mp = pathlib.Path(marker_path)
    m = readj(mp, "marker")
    if m.get("route") != route or m.get("exclusive") is not True:
        raise PdfOpError("marker identity mismatch")
    mb = readr(mp, "marker")
    if len(mb) != marker_ref["bytes"] or s256b(mb) != marker_ref["sha256"]:
        raise PdfOpError("marker ref mismatch")
    return dirs, env, {"path": str(mp.relative_to(WS)), "absolute_path": str(mp), "bytes": len(mb), "sha256": s256b(mb)}


def stage_inputs(inputs, build):
    names = ["main.tex", "references.bib", "jgaisurvey.sty"]
    staged = []
    for n in names:
        src = inputs[n]
        dest = build / n
        wrx(dest, src["data"], 0o644)
        b = readr(dest, f"staged {n}")
        if s256b(b) != src["sha256"] or len(b) != src["bytes"]:
            raise PdfOpError(f"staged input mismatch {n}")
        staged.append({"name": n, "path": str(dest), "bytes": len(b), "sha256": s256b(b), "mode": oct(stat.S_IMODE(os.lstat(dest).st_mode))})
    exp = sorted(names + list(CACHE_DIRS))
    if sorted(os.listdir(build)) != exp:
        raise PdfOpError(f"build entries mismatch after staging: {sorted(os.listdir(build))}")
    for e in build.iterdir():
        st = os.lstat(e)
        if e.name in names:
            if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
                raise PdfOpError(f"unsafe staged input: {e}")
        elif stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode) or hidden_name(e.name):
            raise PdfOpError(f"unsafe cache entry: {e}")
    return staged


def check_inputs_post(cfg, inputs):
    root = CAND / cfg["survey_root_rel"]
    entries = sorted(os.listdir(root))
    if entries != sorted(cfg["triple"].keys()):
        raise PdfOpError("survey root entries changed after build")
    out = []
    for n in cfg["triple"]:
        p = root / n
        st = os.lstat(p)
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            raise PdfOpError(f"input type changed {n}")
        b = readr(p, f"post input {n}")
        if b != inputs[n]["data"]:
            raise PdfOpError(f"input bytes changed {n}")
        out.append({"name": n, "bytes": len(b), "sha256": s256b(b), "mode": oct(stat.S_IMODE(st.st_mode))})
    return {"survey_root_entries": entries, "inputs_unchanged": True, "inputs": out}


def log_diag(route, cfg, logb, build, records, steps, pypdf_pages):
    text = logb.decode("utf-8", "replace")
    lines = text.splitlines()
    pats = {
        "undefined_references_or_citations": r"LaTeX Warning: (There were undefined references|Citation .* undefined)",
        "biblatex_rerun": r"Package biblatex Warning: Please (re)?run",
        "overfull_hbox": r"Overfull \\hbox", "underfull_hbox": r"Underfull \\hbox",
        "overfull_vbox": r"Overfull \\vbox", "underfull_vbox": r"Underfull \\vbox",
        "missing_character": r"Missing character:",
    }
    findings = {}
    for k, pat in pats.items():
        rx = re.compile(pat)
        hits = [{"line": i, "text": ln[:500]} for i, ln in enumerate(lines, 1) if rx.search(ln)]
        findings[k] = {"count": len(hits), "samples": hits[:80], "samples_truncated": max(0, len(hits) - 80)}
    wk_keys = ["undefined_references_or_citations", "biblatex_rerun", "overfull_hbox", "underfull_hbox", "missing_character"]
    sp_keys = ["undefined_references_or_citations", "biblatex_rerun", "missing_character"]
    strict_keys = ["undefined_references_or_citations", "biblatex_rerun", "overfull_hbox", "underfull_hbox", "overfull_vbox", "underfull_vbox", "missing_character"]
    layout_keys = ["overfull_hbox", "underfull_hbox", "overfull_vbox", "underfull_vbox"]
    wk = sum(findings[k]["count"] for k in wk_keys)
    sp = sum(findings[k]["count"] for k in sp_keys)
    strict = sum(findings[k]["count"] for k in strict_keys)
    layout = sum(findings[k]["count"] for k in layout_keys)
    hb = findings["overfull_hbox"]["count"] + findings["underfull_hbox"]["count"]
    vb = findings["overfull_vbox"]["count"] + findings["underfull_vbox"]["count"]
    pages = re.findall(r"Output written on .*?\((\d+) pages?", text, re.S)
    log_pages = int(pages[-1]) if pages else None
    combined_parts = [text]
    for r in steps:
        for stream in ("stdout_path", "stderr_path"):
            combined_parts.append(readr(r[stream], f"step {stream}").decode("utf-8", "replace"))
    combined = "\n".join(combined_parts)
    fatal = [p for p in FATAL_PATTERNS if p in combined]
    route_count, route_keys = (wk, wk_keys) if cfg["workflow"] == "weekly" else (sp, sp_keys)
    ci_status = "FAIL" if (route_count > 0 or (cfg["workflow"] == "special" and log_pages is None)) else "PASS"
    strict_status = "FAIL" if (strict > 0 or fatal or (cfg["workflow"] == "special" and log_pages is None)) else "PASS"
    return {
        "route": route, "workflow": cfg["workflow"],
        "main_log": {"path": str((build / "main.log").relative_to(WS)), "bytes": len(logb), "sha256": s256b(logb)},
        "patterns": pats, "findings": findings,
        "weekly_blocking_count": wk, "special_blocking_count": sp, "layout_finding_count": layout,
        "hbox_finding_count": hb, "vbox_finding_count": vb,
        "strict_blocking_keys": strict_keys, "strict_blocking_count": strict, "strict_log_status": strict_status,
        "blocking_keys_for_route": route_keys, "route_blocking_count": route_count,
        "ci_workflow_would_fail_log_gate": ci_status == "FAIL", "ci_workflow_log_status": ci_status,
        "output_written_log_matches": pages, "log_page_count_last": log_pages,
        "log_page_count_matches_pypdf": log_pages == pypdf_pages, "pypdf_page_count": pypdf_pages,
        "editorial_fatal_pattern_hits": fatal, "combined_stdout_stderr_main_log_bytes": len(combined.encode()),
    }


def strict_pypdf(pdf):
    from pypdf import PdfReader
    import pypdf
    b = readr(pdf, "built main.pdf")
    if not b.startswith(b"%PDF"):
        raise PdfOpError("main.pdf lacks %PDF header")
    r = PdfReader(str(pdf), strict=True)
    if r.is_encrypted:
        raise PdfOpError("main.pdf encrypted")
    n = len(r.pages)
    if n < 1:
        raise PdfOpError("main.pdf zero pages")
    return {"pypdf_version": getattr(pypdf, "__version__", "unknown"), "strict": True, "encrypted": False,
            "page_count": n, "pdf_bytes": len(b), "pdf_sha256": s256b(b)}


def check_child(ch, name):
    if not isinstance(ch, dict) or ch.get("exception") is not None or ch.get("timed_out") or ch.get("returncode") != 0 or ch.get("leader_reaped") is not True or ch.get("group_cleanup_failed") or ch.get("group_gone_after_reap") is not True or ch.get("residual_members_at_normal_exit"):
        raise PdfOpError(f"{name} child supervision failure: {ch.get('exception') if isinstance(ch, dict) else ch} rc={ch.get('returncode') if isinstance(ch, dict) else None}")


def artifacts_meta(build):
    rows = []
    for e in sorted(build.iterdir(), key=lambda x: x.name):
        st = os.lstat(e)
        kind = "file" if stat.S_ISREG(st.st_mode) else "dir" if stat.S_ISDIR(st.st_mode) else "symlink" if stat.S_ISLNK(st.st_mode) else "other"
        r = {"name": e.name, "kind": kind, "mode": oct(stat.S_IMODE(st.st_mode)), "nlink": int(st.st_nlink), "bytes": int(st.st_size)}
        if kind == "file":
            r["sha256"] = s256f(e)
        elif kind == "dir":
            fc = tb = sl = 0
            names = []
            stack = [e]
            while stack:
                cur = stack.pop()
                for ch in sorted(cur.iterdir(), key=lambda x: x.name):
                    cs = os.lstat(ch)
                    if stat.S_ISLNK(cs.st_mode):
                        sl += 1
                    elif stat.S_ISDIR(cs.st_mode):
                        stack.append(ch)
                    elif stat.S_ISREG(cs.st_mode):
                        fc += 1; tb += cs.st_size
                        if len(names) < 12:
                            names.append(str(ch.relative_to(e)))
            r.update({"tree_files": fc, "tree_bytes": tb, "tree_symlinks": sl, "tree_sample_names": names})
        rows.append(r)
    return rows


def collect_checks(route):
    cfg = ROUTES[route]
    cons = check_constraints()
    helper, hinfo = load_helper()
    prior = snapshot_prior()
    shared = snapshot_shared()
    cand = snapshot_candidate()
    ch = state_hashes(cand)
    se = verify_source_evidence(cand)
    e782 = check_expected782(cand)
    inputs, iinfo = verify_inputs(route, se, cand)
    tc = check_toolchain()
    ts = check_timestamp()
    lua = check_lua()
    checks = {
        "route": route, "issue_id": cfg["issue_id"], "route_name": cfg["route"], "profile": cfg["profile"],
        "process_constraints": cons, "helper": hinfo, "candidate_state_hashes": ch,
        "prior_packet_snapshot": prior,
        "shared_cache_pre": {"digest": shared["digest"], "total_bytes": shared["total_bytes"], "entry_count": shared["entry_count"]},
        "expected782": e782, "source_evidence": se, "inputs": iinfo, "toolchain": tc, "timestamp": ts,
        "lua_path_handling": lua, "fixed_steps": FIXED_STEPS,
    }
    return helper, checks, inputs, ch, prior, shared
def run_route(route, runtime_arg):
    cfg = ROUTES[route]
    runtime = pathlib.Path(runtime_arg)
    rec = {k: PDFOP / f"{route}-{v}" for k, v in {
        "data": "DATA.json", "real": "REAL.json", "result": "result.json",
        "ci": "ci-diagnostics.json", "summary": "summary.log"}.items()}
    for k, p in rec.items():
        if os.path.lexists(p):
            raise PdfOpError(f"record already exists {route} {k}: {p}")
    started, t0 = utc(), time.monotonic()
    stage = "init"
    partial_steps = []
    try:
        stage = "DATA"
        mod, checks, inputs, ch, prior_pre, shared_pre = collect_checks(route)
        cdig = jd(checks)
        data_obj = {
            "schema": "rephase-1-reader-layout-pdf-data-preflight-v1", "status": "DATA_PASS",
            "route": route, "utc": utc(), "runtime": str(runtime), "checks_digest": cdig,
            "checks": checks,
            "shared_cache_pre": {"digest": shared_pre["digest"], "total_bytes": shared_pre["total_bytes"], "entry_count": shared_pre["entry_count"]},
        }
        data_ref = wjsonx(rec["data"], data_obj)
        stage = "marker/runtime"
        runtime, dirs, env, marker_ref = create_runtime(runtime, route, {"path": str(rec["data"].relative_to(WS)), "bytes": data_ref["bytes"], "sha256": data_ref["sha256"]})
        stage = "REAL"
        mod2, checks2, inputs2, ch2, prior2, shared2 = collect_checks(route)
        if jd(checks2) != cdig or ch2 != ch or prior2["digest"] != prior_pre["digest"] or shared2["digest"] != shared_pre["digest"] or inputs2["main.tex"]["sha256"] != inputs["main.tex"]["sha256"]:
            raise PdfOpError("REAL preflight differs from DATA")
        dirs2, env2, marker2 = check_runtime_real(runtime, route, marker_ref["absolute_path"], marker_ref)
        if env2 != env:
            raise PdfOpError("REAL env differs from DATA env")
        cons_real = check_constraints()
        real_obj = {
            "schema": "rephase-1-reader-layout-pdf-real-preflight-v1", "status": "REAL_PREFLIGHT_PASS",
            "route": route, "utc": utc(), "runtime": str(runtime), "checks_digest": cdig,
            "identical_to_DATA": True, "marker": marker_ref,
            "runtime_dirs": {k: str(v) for k, v in dirs2.items()}, "env": env2,
            "process_constraints": cons_real, "shared_cache_pre_digest": shared_pre["digest"],
        }
        real_ref = wjsonx(rec["real"], real_obj)
        stage = "stage-inputs"
        staged = stage_inputs(inputs2, dirs2["build"])
        stage = "build"
        specs = [
            ("00-lualatex", [str(LUALATEX), "-synctex=1", "-interaction=nonstopmode", "-file-line-error", "-halt-on-error", "main.tex"]),
            ("01-biber", [str(BIBER), "main"]),
            ("02-lualatex", [str(LUALATEX), "-synctex=1", "-interaction=nonstopmode", "-file-line-error", "-halt-on-error", "main.tex"]),
            ("03-lualatex", [str(LUALATEX), "-synctex=1", "-interaction=nonstopmode", "-file-line-error", "-halt-on-error", "main.tex"]),
        ]
        steps = []
        partial_steps = steps
        for idx, (name, argv) in enumerate(specs):
            stage = f"step:{name}"
            check_constraints()
            outp = dirs2["records"] / f"{name}.stdout.log"
            errp = dirs2["records"] / f"{name}.stderr.log"
            supp = dirs2["records"] / f"{name}-supervision.json"
            st0 = time.monotonic()
            child = mod2["run_supervised"](argv, dirs2["build"], env2, str(outp), str(errp), str(supp), 1200, 5)
            el = round(time.monotonic() - st0, 3)
            sr = {
                "step": name, "fixed_step": FIXED_STEPS[idx], "executed_argv": argv, "cwd": str(dirs2["build"]),
                "elapsed_sec": el,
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
                "stdout_path": str(outp), "stdout_rel": str(outp.relative_to(WS)),
                "stdout_bytes": outp.stat().st_size if outp.exists() else None,
                "stdout_sha256": s256f(outp) if outp.exists() else None,
                "stderr_path": str(errp), "stderr_rel": str(errp.relative_to(WS)),
                "stderr_bytes": errp.stat().st_size if errp.exists() else None,
                "stderr_sha256": s256f(errp) if errp.exists() else None,
                "supervision_path": str(supp), "supervision_rel": str(supp.relative_to(WS)),
                "supervision_bytes": supp.stat().st_size if supp.exists() else None,
                "supervision_sha256": s256f(supp) if supp.exists() else None,
            }
            steps.append(sr)
            check_child(child, name)
        stage = "outputs"
        pdfp, logp = dirs2["build"] / "main.pdf", dirs2["build"] / "main.log"
        for lab, p in (("main.pdf", pdfp), ("main.log", logp)):
            st = os.lstat(p)
            if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode) or st.st_size < 1:
                raise PdfOpError(f"built {lab} missing/empty/unsafe")
        pdf = strict_pypdf(pdfp)
        logb = readr(logp, "main.log")
        diag = log_diag(route, cfg, logb, dirs2["build"], dirs2["records"], steps, pdf["page_count"])
        if not diag["log_page_count_matches_pypdf"]:
            raise PdfOpError(f"main.log pages {diag['log_page_count_last']} != pypdf {pdf['page_count']}")
        dtext = f"{pdf['pdf_sha256']}  main.pdf\n".encode()
        dp = dirs2["build"] / "main.pdf.sha256"
        wrx(dp, dtext, 0o644)
        diag["route_workflow_status"] = diag["ci_workflow_log_status"]
        ci_ref = wjsonx(rec["ci"], diag)
        post_inputs = check_inputs_post(cfg, inputs2)
        stage = "verify-post-pins"
        cand_post = snapshot_candidate()
        cph = state_hashes(cand_post)
        if cph != ch:
            raise PdfOpError("candidate-work changed during build")
        prior_post = snapshot_prior()
        if prior_post["digest"] != prior_pre["digest"]:
            raise PdfOpError("prior packet changed during build")
        shared_post = snapshot_shared()
        if shared_post["digest"] != shared_pre["digest"]:
            raise PdfOpError("shared cache changed during build")
        cons_post = check_constraints()
        stage = "complete"
        elapsed = round(time.monotonic() - t0, 3)
        result = {
            "schema": "rephase-1-reader-layout-pdf-diagnostic-result-v1", "status": "PDF_ASSEMBLED",
            "compilation_status": "STEPS_COMPLETED", "log_qa_status": diag["strict_log_status"],
            "ci_workflow_log_status": diag["ci_workflow_log_status"], "log_qa_only_failure": diag["strict_log_status"] == "FAIL",
            "job_success": True, "editorial_acceptance": False,
            "route": route, "issue_id": cfg["issue_id"], "route_name": cfg["route"], "profile": cfg["profile"],
            "started_utc": started, "finished_utc": utc(), "elapsed_sec": elapsed, "runtime_root": str(runtime),
            "packet_records": {
                "DATA": {"path": str(rec["data"].relative_to(WS)), "bytes": data_ref["bytes"], "sha256": data_ref["sha256"]},
                "REAL": {"path": str(rec["real"].relative_to(WS)), "bytes": real_ref["bytes"], "sha256": real_ref["sha256"]},
                "CI_DIAGNOSTICS": ci_ref,
            },
            "marker": marker_ref, "checks_digest": cdig, "data_real_identical": True,
            "process_constraints": {"initial": PROCESS_CONSTRAINTS, "data_preflight": checks["process_constraints"],
                                    "real_preflight": cons_real, "post_build": cons_post,
                                    "child_inherits_nice_and_rlimit_as": True},
            "recipe": {"kind": "fixed four-step direct recipe", "fixed_steps": FIXED_STEPS,
                       "executed_absolute_argv": [r["executed_argv"] for r in steps],
                       "cwd": str(dirs2["build"]), "env": env2,
                       "source_date_epoch": int(SOURCE_DATE_EPOCH), "tool_timestamp_utc": TOOL_TIMESTAMP_UTC},
            "source_epoch": checks2["timestamp"], "lua_path_handling": checks2["lua_path_handling"],
            "shared_cache_unchanged": True, "shared_cache_pre_digest": shared_pre["digest"], "shared_cache_post_digest": shared_post["digest"],
            "candidate_unchanged": True, "candidate_pre_state_hashes": ch, "candidate_post_state_hashes": cph,
            "prior_packet_unchanged": True, "prior_packet_pre_digest": prior_pre["digest"],
            "prior_packet_post_digest": prior_post["digest"], "prior_packet_snapshot": prior_post,
            "helper": checks2["helper"], "source_evidence": checks2["source_evidence"],
            "toolchain": checks2["toolchain"], "inputs": checks2["inputs"],
            "safety_scan": checks2["inputs"]["safety_scan"], "staged_inputs": staged, "steps": steps,
            "build_dir": str(dirs2["build"]), "build_artifacts": artifacts_meta(dirs2["build"]),
            "outputs": {
                "publication_pdf_path": str(pdfp), "publication_pdf_rel_to_ws": str(pdfp.relative_to(WS)),
                "publication_pdf_sha256": pdf["pdf_sha256"], "publication_pdf_bytes": pdf["pdf_bytes"],
                "build_log_path": str(logp), "build_log_rel_to_ws": str(logp.relative_to(WS)),
                "build_log_sha256": s256b(logb), "build_log_bytes": len(logb),
                "pdf_digest_path": str(dp), "pdf_digest_sha256": s256b(dtext), "pdf_digest_bytes": len(dtext),
                "pdf_digest_content": dtext.decode(), "strict_pypdf": pdf,
            },
            "strict_pypdf_page_count": pdf["page_count"], "ci_diagnostics_ref": ci_ref,
            "ci_summary": {
                "workflow": diag["workflow"], "route_blocking_count": diag["route_blocking_count"],
                "weekly_blocking_count": diag["weekly_blocking_count"], "special_blocking_count": diag["special_blocking_count"],
                "layout_finding_count": diag["layout_finding_count"], "hbox_finding_count": diag["hbox_finding_count"],
                "vbox_finding_count": diag["vbox_finding_count"], "strict_blocking_count": diag["strict_blocking_count"],
                "strict_log_status": diag["strict_log_status"], "ci_workflow_log_status": diag["ci_workflow_log_status"],
                "log_page_count_last": diag["log_page_count_last"], "log_page_count_matches_pypdf": diag["log_page_count_matches_pypdf"],
                "editorial_fatal_pattern_hits": diag["editorial_fatal_pattern_hits"],
            },
            "post_input_checks": post_inputs, "error": None,
        }
        summary = [
            f"route={route} issue={cfg['issue_id']} status={result['status']} compilation_status={result['compilation_status']} strict_log_status={result['log_qa_status']} ci_workflow_log_status={result['ci_workflow_log_status']}",
            f"started_utc={started} finished_utc={result['finished_utc']} elapsed_sec={elapsed}",
            f"runtime_root={runtime}", f"pdf_path={pdfp}", f"log_path={logp}",
            f"pdf_sha256={pdf['pdf_sha256']} pdf_bytes={pdf['pdf_bytes']} strict_pypdf_page_count={pdf['page_count']}",
            f"log_sha256={s256b(logb)} log_bytes={len(logb)}",
            f"strict_blocking_count={diag['strict_blocking_count']} hbox={diag['hbox_finding_count']} vbox={diag['vbox_finding_count']} layout={diag['layout_finding_count']} log_page_count_last={diag['log_page_count_last']}",
            f"ci_workflow_log_status={diag['ci_workflow_log_status']} route_blocking_count={diag['route_blocking_count']} fatal_hits={diag['editorial_fatal_pattern_hits']}",
            f"constraints_nice={PROCESS_CONSTRAINTS['nice_after']} rlimit_as={PROCESS_CONSTRAINTS['rlimit_as_soft_bytes']} shared_cache_unchanged=True candidate_unchanged=True prior_packet_unchanged=True",
        ]
        for s in steps:
            summary.append(f"step={s['step']} rc={s['returncode']} elapsed_sec={s['elapsed_sec']} timed_out={s['timed_out']} stdout_bytes={s['stdout_bytes']} stderr_bytes={s['stderr_bytes']} supervision={s['supervision_rel']}")
        wrx(rec["summary"], ("\n".join(summary) + "\n").encode(), 0o664)
        wjsonx(rec["result"], result)
        print(json.dumps({"route": route, "status": result["status"], "log_qa_status": result["log_qa_status"],
                          "ci_workflow_log_status": result["ci_workflow_log_status"], "runtime_root": str(runtime),
                          "result_path": str(rec["result"].relative_to(WS)), "pdf_sha256": pdf["pdf_sha256"],
                          "pdf_bytes": pdf["pdf_bytes"], "strict_pypdf_page_count": pdf["page_count"],
                          "elapsed_sec": elapsed, "hbox_finding_count": diag["hbox_finding_count"], "vbox_finding_count": diag["vbox_finding_count"],
                          "strict_blocking_count": diag["strict_blocking_count"], "route_blocking_count": diag["route_blocking_count"],
                          "steps": [{"step": s["step"], "returncode": s["returncode"], "elapsed_sec": s["elapsed_sec"]} for s in steps]}, indent=2))
        return 0
    except BaseException as e:
        ft = {"type": type(e).__name__, "message": str(e), "traceback": traceback.format_exc(), "stage": stage}
        comp_failed = stage.startswith("step:") or stage in ("outputs", "complete")
        fail_status = "PDF_COMPILATION_FAILED" if comp_failed else "PDF_DIAGNOSTIC_FAILED"
        partial = {}
        try:
            partial = {"runtime_root": str(runtime), "existing_runtime": os.path.lexists(runtime),
                       "packet_existing": {k: os.path.lexists(v) for k, v in rec.items()}}
        except Exception:
            pass
        fobj = {
            "schema": "rephase-1-reader-layout-pdf-diagnostic-result-v1", "status": fail_status,
            "compilation_status": "FAILED" if comp_failed else "NOT_STARTED", "log_qa_status": "NOT_EVALUATED",
            "job_success": False, "editorial_acceptance": False, "route": route, "issue_id": cfg["issue_id"],
            "route_name": cfg["route"], "profile": cfg["profile"], "started_utc": started, "finished_utc": utc(),
            "elapsed_sec": round(time.monotonic() - t0, 3), "runtime_root": str(runtime), "failure_stage": stage,
            "error": ft, "steps": partial_steps, "partial": partial,
        }
        try:
            if not os.path.lexists(rec["result"]):
                wjsonx(rec["result"], fobj)
        except BaseException as we:
            fobj["write_failure_error"] = f"{type(we).__name__}: {we}"
        try:
            print(json.dumps({"route": route, "status": fail_status, "stage": stage, "error": f"{type(e).__name__}: {e}", "runtime_root": str(runtime)}, indent=2))
        except Exception:
            pass
        return 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["run", "verify"])
    ap.add_argument("--route", choices=["SP", "W34"])
    ap.add_argument("--runtime")
    args = ap.parse_args()
    os.umask(0o002)
    if not PDFOP.is_dir() or PDFOP.is_symlink():
        raise SystemExit("pdf-operation packet dir missing/unsafe")
    apply_constraints()
    if args.command == "verify":
        out = {}
        for r in ("SP", "W34"):
            mod, checks, inputs, ch, prior, shared = collect_checks(r)
            out[r] = {"checks_digest": jd(checks), "route": r, "candidate_state_hashes": ch,
                      "prior_packet_snapshot": prior, "shared_cache": {"digest": shared["digest"], "entry_count": shared["entry_count"], "total_bytes": shared["total_bytes"]},
                      "process_constraints": PROCESS_CONSTRAINTS,
                      "source_pins": {k: checks["source_evidence"]["evidence_pins"][k]["sha256"] for k in EVIDENCE},
                      "routes": {k: {"receipt_sha256": v["receipt_sha256"], "outputs": v["outputs"]} for k, v in checks["source_evidence"]["routes"].items()},
                      "inputs": checks["inputs"]["inputs"], "timestamp": checks["timestamp"],
                      "helper_v5_blocks": checks["helper"]["v5_block_pins"], "expected782": checks["expected782"]}
        print(json.dumps(out, indent=2))
        return 0
    if not args.route or not args.runtime:
        raise SystemExit("run requires --route and --runtime")
    return run_route(args.route, args.runtime)


if __name__ == "__main__":
    sys.exit(main())




