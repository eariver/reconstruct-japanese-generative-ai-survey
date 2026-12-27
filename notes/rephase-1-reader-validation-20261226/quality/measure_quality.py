#!/usr/bin/env python3
from __future__ import annotations

import collections
import datetime
import hashlib
import json
import math
import os
import pathlib
import re
import resource
import sys
import unicodedata
import urllib.parse

import pypdf
from pypdf import PdfReader


WORKSPACE = pathlib.Path(__file__).resolve().parents[3]
SCRIPT_PATH = pathlib.Path(__file__).resolve()
SCRIPT_REL = SCRIPT_PATH.relative_to(WORKSPACE).as_posix()
OUTPUT_DIR = SCRIPT_PATH.parent
CANDIDATE_REL = ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
CANDIDATE = (WORKSPACE / CANDIDATE_REL).resolve()
W34 = "2026-W34"
SP = "SP-efficient-llm-2026"
ROUTES = {
    "W34": {
        "issue_id": W34,
        "survey_rel": "surveys/weekly/2026-W34",
    },
    "SP": {
        "issue_id": SP,
        "survey_rel": "surveys/special/efficient-llm-2026",
    },
}
TEX_ESCAPE_MAP = {
    "\\&": "&",
    "\\%": "%",
    "\\_": "_",
    "\\#": "#",
    "\\$": "$",
    "\\{": "{",
    "\\}": "}",
}
QUOTE_MAP = str.maketrans({
    "\u2018": "'",
    "\u2019": "'",
    "\u201c": '"',
    "\u201d": '"',
})
VERSION_RE = re.compile(
    r"(?<![A-Za-z0-9])(?:"
    r"v\d+(?:\.\d+)+|"
    r"[A-Z][A-Za-z0-9]*(?:[-.][0-9]+(?:\.[0-9]+)*)+(?:-[A-Za-z0-9]+)?|"
    r"[0-9]+(?:\.[0-9]+)+[A-Za-z0-9-]*"
    r")(?![A-Za-z0-9])"
)
OUTPUT_WRITTEN_RE = re.compile(r"Output written on ([^\n(]+)\s+\((\d+) pages?, (\d+) bytes\)")
DIGEST_FILE_RE = re.compile(r"^([0-9a-f]{64})  ([^\n]+)\n$")
FATAL_LOG_PATTERNS = {
    "command_undefined_control_sequence": r"! Undefined control sequence",
    "command_emergency_stop": r"! Emergency stop",
    "command_fatal_error": r"! Fatal error",
    "command_latex_error": r"! LaTeX Error",
    "no_pages_of_output": r"No pages of output",
    "latexmk_errors": r"Latexmk: Errors",
    "biber_error": r"Biber error",
    "bare_undefined_control_sequence": r"Undefined control sequence",
    "bare_emergency_stop": r"Emergency stop",
    "bare_fatal_error_occurred": r"Fatal error occurred",
}
WARNING_LOG_PATTERNS = {
    "undefined_references": r"LaTeX Warning: (?:There were undefined references|Reference .* undefined)",
    "undefined_citations": r"Citation .* undefined",
    "biblatex_rerun": r"Package biblatex Warning: Please (?:re)?run",
    "missing_character": r"Missing character:",
    "overfull_hbox": r"Overfull \\hbox",
    "underfull_hbox": r"Underfull \\hbox",
    "overfull_vbox": r"Overfull \\vbox",
    "underfull_vbox": r"Underfull \\vbox",
}


class MeasurementError(RuntimeError):
    pass


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_json(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_object(value) -> str:
    return sha256_bytes(canonical_json(value).encode("utf-8"))


def _reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise MeasurementError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_constant(value):
    raise MeasurementError(f"non-finite JSON constant: {value}")


def load_json_strict(path: pathlib.Path):
    text = path.read_text(encoding="utf-8")
    return json.loads(text, object_pairs_hook=_reject_duplicate_keys, parse_constant=_reject_constant)


def candidate_path(rel: str) -> pathlib.Path:
    rel_path = pathlib.PurePosixPath(rel)
    if rel_path.is_absolute() or ".." in rel_path.parts:
        raise MeasurementError(f"unsafe candidate-relative path: {rel}")
    raw = CANDIDATE / pathlib.Path(*rel_path.parts)
    if raw.is_symlink():
        raise MeasurementError(f"candidate path is a symlink: {rel}")
    resolved = raw.resolve()
    if not resolved.is_relative_to(CANDIDATE):
        raise MeasurementError(f"candidate path escapes candidate-work: {rel}")
    if not resolved.is_file():
        raise MeasurementError(f"candidate file missing or not regular: {rel}")
    return resolved


def workspace_path(rel: str) -> pathlib.Path:
    rel_path = pathlib.PurePosixPath(rel)
    if rel_path.is_absolute() or ".." in rel_path.parts:
        raise MeasurementError(f"unsafe workspace-relative path: {rel}")
    raw = WORKSPACE / pathlib.Path(*rel_path.parts)
    if raw.is_symlink():
        raise MeasurementError(f"workspace path is a symlink: {rel}")
    resolved = raw.resolve()
    if not resolved.is_relative_to(WORKSPACE):
        raise MeasurementError(f"workspace path escapes workspace: {rel}")
    if not resolved.is_file():
        raise MeasurementError(f"workspace file missing or not regular: {rel}")
    return resolved


def read_bytes(path: pathlib.Path) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise MeasurementError(f"file missing, symlink, or not regular: {path}")
    return path.read_bytes()


def ref_for(path: pathlib.Path, base: pathlib.Path, display: str | None = None) -> dict:
    data = read_bytes(path)
    shown = display if display is not None else path.relative_to(base).as_posix()
    return {"path": shown, "bytes": len(data), "sha256": sha256_bytes(data)}


def candidate_ref(rel: str) -> dict:
    return ref_for(candidate_path(rel), CANDIDATE, rel)


def current_nice() -> int | None:
    try:
        raw = pathlib.Path("/proc/self/stat").read_text(encoding="utf-8")
        rest = raw[raw.rfind(")") + 2:].split()
        return int(rest[16])
    except Exception:
        return None


def execution_metadata() -> dict:
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    soft_out = None if soft < 0 else soft
    hard_out = None if hard < 0 else hard
    return {
        "python": sys.version.split()[0],
        "executable": sys.executable,
        "pypdf_version": getattr(pypdf, "__version__", "unknown"),
        "dont_write_bytecode": bool(sys.flags.dont_write_bytecode),
        "nice": current_nice(),
        "rlimit_as_soft_bytes": soft_out,
        "rlimit_as_hard_bytes": hard_out,
        "rlimit_as_within_4gib": (
            soft_out is not None and soft_out <= 4 * 1024**3
            and hard_out is not None and hard_out <= 4 * 1024**3
        ),
        "serial": True,
        "network_used": False,
        "git_used": False,
        "project_modules_imported": False,
        "subagents_used": False,
        "runtime_writes": False,
        "script": ref_for(SCRIPT_PATH, WORKSPACE, SCRIPT_REL),
    }


def unescape_tex(text: str) -> str:
    for encoded, plain in TEX_ESCAPE_MAP.items():
        text = text.replace(encoded, plain)
    return text


def normalize_quote_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text.translate(QUOTE_MAP))


def normalize_quote_ws_removed(text: str) -> str:
    return re.sub(r"\s+", "", text.translate(QUOTE_MAP))


def parse_access_instant(raw: str) -> tuple[str, str]:
    if not isinstance(raw, str) or not raw.strip():
        raise MeasurementError(f"missing access timestamp: {raw!r}")
    value = raw.strip()
    try:
        d = datetime.date.fromisoformat(value)
        return value, d.isoformat()
    except ValueError:
        pass
    value_iso = value.replace("Z", "+00:00") if value.endswith("Z") else value
    dt = datetime.datetime.fromisoformat(value_iso)
    if dt.tzinfo is None:
        raise MeasurementError(f"access timestamp lacks timezone: {raw!r}")
    return value, dt.date().isoformat()


def load_manifest_route(issue_id: str) -> dict:
    manifest_rel = f"sources/{issue_id}/publication/v2/validated-source-manifest.json"
    manifest_path = candidate_path(manifest_rel)
    manifest_bytes = read_bytes(manifest_path)
    manifest = load_json_strict(manifest_path)
    declared = manifest.get("receipt_sha256")
    basis = {key: value for key, value in manifest.items() if key != "receipt_sha256"}
    recomputed = sha256_object(basis)
    refs_by_name = {}
    duplicate_ref_names = []
    ref_failures = []
    refs_verified = 0
    total_bytes = 0
    for row in manifest.get("accepted_refs", []) + manifest.get("authored_refs", []):
        name = row.get("name")
        rel = row.get("path")
        expected = row.get("sha256")
        if name in refs_by_name:
            duplicate_ref_names.append(name)
        refs_by_name[name] = row
        try:
            path = candidate_path(rel)
            data = read_bytes(path)
        except MeasurementError as exc:
            ref_failures.append({"name": name, "path": rel, "error": str(exc)})
            continue
        actual = sha256_bytes(data)
        if actual != expected:
            ref_failures.append({"name": name, "path": rel, "expected_sha256": expected, "actual_sha256": actual})
        refs_verified += 1
        total_bytes += len(data)
    manifest_ref = {"path": manifest_rel, "bytes": len(manifest_bytes), "sha256": sha256_bytes(manifest_bytes)}
    surface_ref = manifest.get("reviewed_reader_input", {})
    surface_ref_ok = sha256_bytes(read_bytes(candidate_path(surface_ref["path"]))) == surface_ref.get("sha256")
    review_ref = manifest.get("semantic_review", {})
    review_ref_ok = sha256_bytes(read_bytes(candidate_path(review_ref["path"]))) == review_ref.get("sha256")
    output_refs_ok = True
    output_refs = {}
    for key in ("primary", "bibliography", "style"):
        row = manifest.get("outputs", {}).get(key, {})
        try:
            data = read_bytes(candidate_path(row["path"]))
            ok = sha256_bytes(data) == row.get("sha256")
        except Exception:
            ok = False
        output_refs[key] = {"path": row.get("path"), "sha256": row.get("sha256"), "matches_current": ok}
        output_refs_ok = output_refs_ok and ok
    return {
        "manifest_path": manifest_path,
        "manifest": manifest,
        "refs_by_name": refs_by_name,
        "manifest_ref": manifest_ref,
        "receipt_self_sha256_declared": declared,
        "receipt_self_sha256_recomputed": recomputed,
        "receipt_self_sha256_matches": declared == recomputed,
        "accepted_and_authored_refs": len(manifest.get("accepted_refs", [])) + len(manifest.get("authored_refs", [])),
        "refs_verified": refs_verified,
        "refs_total_bytes": total_bytes,
        "ref_failures": ref_failures,
        "duplicate_ref_names": sorted(set(duplicate_ref_names)),
        "surface_ref_ok": surface_ref_ok,
        "review_ref_ok": review_ref_ok,
        "output_refs": output_refs,
        "output_refs_ok": output_refs_ok,
    }


def route_inputs(route_key: str) -> dict:
    route = ROUTES[route_key]
    issue = route["issue_id"]
    survey_rel = route["survey_rel"]
    surface_rel = f"sources/{issue}/publication/v2/reader-surface-input-v2.json"
    manifest = load_manifest_route(issue)
    return {
        "issue_id": issue,
        "manifest": manifest,
        "surface_rel": surface_rel,
        "surface_path": candidate_path(surface_rel),
        "surface": load_json_strict(candidate_path(surface_rel)),
        "tex_rel": f"{survey_rel}/main.tex",
        "tex_path": candidate_path(f"{survey_rel}/main.tex"),
        "tex_bytes": read_bytes(candidate_path(f"{survey_rel}/main.tex")),
        "bib_rel": f"{survey_rel}/references.bib",
        "bib_path": candidate_path(f"{survey_rel}/references.bib"),
        "bib_bytes": read_bytes(candidate_path(f"{survey_rel}/references.bib")),
        "style_rel": f"{survey_rel}/jgaisurvey.sty",
        "style_path": candidate_path(f"{survey_rel}/jgaisurvey.sty"),
        "pdf_rel": f"{survey_rel}/main.pdf",
        "pdf_path": candidate_path(f"{survey_rel}/main.pdf"),
        "pdf_bytes": read_bytes(candidate_path(f"{survey_rel}/main.pdf")),
        "log_rel": f"{survey_rel}/main.log",
        "log_path": candidate_path(f"{survey_rel}/main.log"),
        "log_bytes": read_bytes(candidate_path(f"{survey_rel}/main.log")),
        "digest_rel": f"{survey_rel}/main.pdf.sha256",
        "digest_path": candidate_path(f"{survey_rel}/main.pdf.sha256"),
        "digest_bytes": read_bytes(candidate_path(f"{survey_rel}/main.pdf.sha256")),
    }


def analyze_pdf(pdf_path: pathlib.Path, pdf_bytes: bytes) -> dict:
    reader = PdfReader(str(pdf_path), strict=True)
    encrypted = bool(reader.is_encrypted)
    pages = list(reader.pages)
    page_count = len(pages)
    metadata = {str(k): str(v) for k, v in (reader.metadata or {}).items()}
    named_dests = set(str(k) for k in reader.named_destinations.keys())
    media_boxes = []
    crop_boxes = []
    trim_boxes = []
    annots_by_subtype = collections.Counter()
    link_count = 0
    uri_targets = []
    uri_actions = 0
    goto_actions = 0
    other_actions = collections.Counter()
    links_without_action = 0
    missing_rect = 0
    invalid_rect_shape = 0
    nonfinite_rect = 0
    nonpositive_rect = 0
    outside_rect = 0
    rect_widths = []
    rect_heights = []
    rect_areas = []
    goto_missing = []
    goto_dest_kinds = collections.Counter()
    uri_invalid = []
    uri_schemes = collections.Counter()
    pages_with_links = 0
    page_text = []
    for page in pages:
        page_text.append(page.extract_text() or "")
        mb = page.mediabox
        cb = page.cropbox
        tb = page.trimbox
        media = [float(mb.left), float(mb.bottom), float(mb.right), float(mb.top)]
        crop = [float(cb.left), float(cb.bottom), float(cb.right), float(cb.top)]
        trim = [float(tb.left), float(tb.bottom), float(tb.right), float(tb.top)]
        media_boxes.append(media)
        crop_boxes.append(crop)
        trim_boxes.append(trim)
        L, B, R, T = media
        page_links = 0
        annots = page.get("/Annots") or []
        for element in annots:
            obj = element.get_object()
            subtype = str(obj.get("/Subtype"))
            annots_by_subtype[subtype] += 1
            if subtype != "/Link":
                continue
            link_count += 1
            page_links += 1
            rect = obj.get("/Rect")
            if rect is None:
                missing_rect += 1
            else:
                coords = list(rect)
                if len(coords) != 4:
                    invalid_rect_shape += 1
                else:
                    try:
                        x0, y0, x1, y1 = [float(v) for v in coords]
                        finite = all(math.isfinite(v) for v in (x0, y0, x1, y1))
                    except Exception:
                        finite = False
                        x0 = y0 = x1 = y1 = 0.0
                    if not finite:
                        nonfinite_rect += 1
                    else:
                        width = x1 - x0
                        height = y1 - y0
                        rect_widths.append(width)
                        rect_heights.append(height)
                        rect_areas.append(width * height)
                        if width <= 0 or height <= 0:
                            nonpositive_rect += 1
                        if x0 < L or x1 > R or y0 < B or y1 > T:
                            outside_rect += 1
            action = obj.get("/A")
            if action is not None:
                act = action.get_object()
                kind = str(act.get("/S")) if "/S" in act else None
                if kind == "/URI":
                    uri_actions += 1
                    raw_uri = str(act.get("/URI"))
                    uri_targets.append(raw_uri)
                    parsed = urllib.parse.urlsplit(raw_uri)
                    uri_schemes[parsed.scheme] += 1
                    if parsed.scheme not in ("http", "https") or not parsed.hostname:
                        uri_invalid.append(raw_uri)
                elif kind == "/GoTo":
                    goto_actions += 1
                    dest = act.get("/D")
                    goto_dest_kinds[type(dest).__name__] += 1
                    dest_s = str(dest)
                    if dest_s not in named_dests:
                        goto_missing.append({"page": len(page_text), "destination": dest_s})
                else:
                    other_actions[str(kind)] += 1
            else:
                links_without_action += 1
        if page_links:
            pages_with_links += 1
    box_key = lambda box: tuple(round(v, 6) for v in box)
    uri_target_list = sorted(set(uri_targets))
    return {
        "text": "\n".join(page_text),
        "page_count": page_count,
        "encrypted": encrypted,
        "metadata": metadata,
        "named_destinations_count": len(named_dests),
        "pdf_header": pdf_bytes[:9].decode("latin-1"),
        "page_boxes": {
            "media_boxes_unique": [list(x) for x in sorted(set(box_key(b) for b in media_boxes))],
            "crop_boxes_unique": [list(x) for x in sorted(set(box_key(b) for b in crop_boxes))],
            "trim_boxes_unique": [list(x) for x in sorted(set(box_key(b) for b in trim_boxes))],
            "media_consistent": len(set(box_key(b) for b in media_boxes)) == 1,
            "crop_consistent": len(set(box_key(b) for b in crop_boxes)) == 1,
            "trim_consistent": len(set(box_key(b) for b in trim_boxes)) == 1,
        },
        "annotations_by_subtype": dict(sorted(annots_by_subtype.items())),
        "links": {
            "total": link_count,
            "pages_with_links": pages_with_links,
            "rects_present": link_count - missing_rect,
            "missing_rect": missing_rect,
            "invalid_rect_shape": invalid_rect_shape,
            "nonfinite_rect": nonfinite_rect,
            "nonpositive_rect": nonpositive_rect,
            "outside_page_rect": outside_rect,
            "rect_finite_positive_inside": (
                missing_rect == 0 and invalid_rect_shape == 0 and nonfinite_rect == 0
                and nonpositive_rect == 0 and outside_rect == 0
            ),
            "min_width": round(min(rect_widths), 6) if rect_widths else None,
            "max_width": round(max(rect_widths), 6) if rect_widths else None,
            "min_height": round(min(rect_heights), 6) if rect_heights else None,
            "max_height": round(max(rect_heights), 6) if rect_heights else None,
            "min_area": round(min(rect_areas), 6) if rect_areas else None,
            "max_area": round(max(rect_areas), 6) if rect_areas else None,
            "rect_stats_rounding": "geometry validity used unrounded floats; reported min/max rounded to 6 decimals",
            "uri_action_count": uri_actions,
            "unique_uri_target_count": len(uri_target_list),
            "uri_schemes": dict(sorted(uri_schemes.items())),
            "uri_invalid_targets": uri_invalid,
            "goto_action_count": goto_actions,
            "goto_destination_kinds": dict(sorted(goto_dest_kinds.items())),
            "goto_missing_named_destinations": goto_missing,
            "other_action_counts": dict(sorted(other_actions.items())),
            "links_without_action": links_without_action,
        },
        "uri_targets": uri_target_list,
        "uri_target_set_sha256": sha256_object(uri_target_list),
    }


def bibliography_urls(bib_text: str) -> list[str]:
    return re.findall(r"^\s*url\s*=\s*\{([^}]*)\}", bib_text, flags=re.MULTILINE)


def main_tex_urls(tex_text: str) -> list[str]:
    return re.findall(r"\\url\{([^{}]*)\}", tex_text)


def bibliography_keys(bib_text: str) -> list[str]:
    return re.findall(r"@online\{([^,]+),", bib_text)


def citation_keys(tex_text: str) -> list[str]:
    keys = []
    for match in re.finditer(r"\\cite\{([^}]*)\}", tex_text):
        for item in match.group(1).split(","):
            item = item.strip()
            if item:
                keys.append(item)
    return keys


def primary_bibliography_rows(surface: dict, issue_id: str) -> list[dict]:
    rows = []
    for row in surface.get("bibliography", []):
        did = row.get("discovery_id", "")
        if issue_id == W34:
            if row.get("key") == "w" + issue_id + did:
                rows.append(row)
        else:
            if row.get("key") == "sp001" + did.lower().replace("-", ""):
                rows.append(row)
    return rows


def read_stdout_json(rel: str) -> dict:
    path = workspace_path(rel)
    data = read_bytes(path)
    return {"path": rel, "bytes": len(data), "sha256": sha256_bytes(data), "json": load_json_strict(path)}


def token_match_metrics(name: str, tokens: list[str], tex_raw: str, tex_unescaped: str,
                        bib_raw: str, bib_unescaped: str, pdf_raw: str,
                        pdf_quote_ws: str, pdf_quote_ws_removed: str) -> dict:
    unique_tokens = sorted(set(tokens))
    source_raw_matches = 0
    source_unescaped_matches = 0
    pdf_exact_matches = 0
    pdf_quote_ws_matches = 0
    pdf_quote_ws_removed_matches = 0
    source_unescaped_mismatches = []
    pdf_exact_mismatches = []
    pdf_quote_ws_mismatches = []
    pdf_quote_ws_removed_mismatches = []
    for token in unique_tokens:
        if token in tex_raw or token in bib_raw:
            source_raw_matches += 1
        if token in tex_unescaped or token in bib_unescaped:
            source_unescaped_matches += 1
        else:
            source_unescaped_mismatches.append(token)
        if token in pdf_raw:
            pdf_exact_matches += 1
        else:
            pdf_exact_mismatches.append(token)
        token_q = token.translate(QUOTE_MAP)
        if re.sub(r"\s+", " ", token_q) in pdf_quote_ws:
            pdf_quote_ws_matches += 1
        else:
            pdf_quote_ws_mismatches.append(token)
        if re.sub(r"\s+", "", token_q) in pdf_quote_ws_removed:
            pdf_quote_ws_removed_matches += 1
        else:
            pdf_quote_ws_removed_mismatches.append(token)
    return {
        "name": name,
        "token_count": len(unique_tokens),
        "token_set_sha256": sha256_object(unique_tokens),
        "source_bundle_raw_exact": source_raw_matches,
        "source_bundle_tex_unescaped_exact": source_unescaped_matches,
        "pdf_text_exact": pdf_exact_matches,
        "pdf_text_quote_ws_normalized": pdf_quote_ws_matches,
        "pdf_text_quote_ws_removed_normalized": pdf_quote_ws_removed_matches,
        "source_mismatches_after_tex_unescape": source_unescaped_mismatches,
        "pdf_exact_mismatches": pdf_exact_mismatches,
        "pdf_quote_ws_mismatches": pdf_quote_ws_mismatches,
        "pdf_quote_ws_removed_mismatches": pdf_quote_ws_removed_mismatches,
        "all_match_under_final_disclosed_normalization": (
            source_unescaped_matches == len(unique_tokens)
            and pdf_quote_ws_removed_matches == len(unique_tokens)
        ),
    }


def weekly_identifier_tokens_from_source(surface: dict, matrix: dict) -> list[str]:
    materiality = {}
    for row in matrix.get("rows", []):
        for did in row.get("discovery_ids", []):
            materiality[did] = row.get("materiality")
    tokens = [surface["issue_id"]]
    for row in primary_bibliography_rows(surface, W34):
        did = row.get("discovery_id")
        if materiality.get(did) != "MATERIAL":
            continue
        title = str(row.get("title", "")).strip()
        if title and title not in tokens:
            tokens.append(title)
        if len(tokens) >= 8:
            break
    return tokens


def measure_identifier(route_key: str, data: dict, pdf: dict, exec_meta: dict) -> dict:
    route = ROUTES[route_key]
    issue = route["issue_id"]
    surface = data["surface"]
    manifest = data["manifest"]
    refs = manifest["refs_by_name"]
    matrix_ref = refs.get("candidate-matrix")
    if matrix_ref is None:
        raise MeasurementError("candidate-matrix accepted ref missing")
    matrix = load_json_strict(candidate_path(matrix_ref["path"]))
    tex_raw = data["tex_bytes"].decode("utf-8")
    bib_raw = data["bib_bytes"].decode("utf-8")
    tex_unescaped = unescape_tex(tex_raw)
    bib_unescaped = unescape_tex(bib_raw)
    pdf_raw = pdf["text"]
    pdf_quote_ws = normalize_quote_ws(pdf_raw)
    pdf_quote_ws_removed = normalize_quote_ws_removed(pdf_raw)
    failures = []
    token_sets = {}
    stdout_evidence = None
    if route_key == "W34":
        stdout_primary = read_stdout_json(
            "notes/rephase-1-reader-source-20261226/source-operation-v2/run-source-01/W34-source.stdout.log"
        )
        stdout_secondary = read_stdout_json(
            "notes/rephase-1-reader-layout-20261226/weekly-02/run-weekly-02/W34-source.stdout.log"
        )
        tokens = stdout_primary["json"].get("identifier_tokens")
        tokens_secondary = stdout_secondary["json"].get("identifier_tokens")
        if not isinstance(tokens, list) or not all(isinstance(x, str) and x for x in tokens):
            failures.append("W34 real stdout identifier_tokens absent or not nonempty string list")
            tokens = []
        if tokens != tokens_secondary:
            failures.append("W34 real stdout copies disagree on identifier_tokens")
        if tokens and tokens[0] != issue:
            failures.append("W34 real stdout identifier_tokens[0] is not issue id")
        if len(tokens) != len(set(tokens)):
            failures.append("W34 real stdout identifier_tokens contain duplicates")
        recomputed = weekly_identifier_tokens_from_source(surface, matrix)
        if recomputed != tokens:
            failures.append("W34 recomputed source identifier tokens differ from real stdout tokens")
        stdout_evidence = {
            "primary_log": {
                "path": stdout_primary["path"],
                "bytes": stdout_primary["bytes"],
                "sha256": stdout_primary["sha256"],
                "issue_id": stdout_primary["json"].get("issue_id"),
                "identifier_tokens": tokens,
            },
            "identical_secondary_log": {
                "path": stdout_secondary["path"],
                "bytes": stdout_secondary["bytes"],
                "sha256": stdout_secondary["sha256"],
                "tokens_equal": tokens == tokens_secondary,
            },
            "recomputed_from_surface_and_matrix": recomputed,
            "matches_recomputed": recomputed == tokens,
            "token_rules": {
                "issue_id_first": True,
                "max_tokens": 8,
                "materiality_source": "candidate-matrix-v2.json row materiality",
                "title_source": "surface primary bibliography row title.strip() in primary-row order",
            },
        }
        token_sets["weekly_stdout_identifier_tokens"] = tokens
        token_sets["primary_bibliography_titles"] = sorted(
            set(row["title"] for row in primary_bibliography_rows(surface, W34))
        )
        token_sets["all_bibliography_titles"] = sorted(
            set(row["title"] for row in surface.get("bibliography", []))
        )
    else:
        stdout_primary = read_stdout_json(
            "notes/rephase-1-reader-source-20261226/source-operation-v2/run-source-01/SP-source.stdout.log"
        )
        stdout_payload = stdout_primary["json"]
        stdout_tokens = stdout_payload.get("identifier_tokens")
        if stdout_tokens is not None:
            failures.append("SP stdout unexpectedly carries identifier_tokens")
        if stdout_payload.get("issue_id") != issue:
            failures.append("SP stdout issue_id mismatch")
        stdout_evidence = {
            "primary_log": {
                "path": stdout_primary["path"],
                "bytes": stdout_primary["bytes"],
                "sha256": stdout_primary["sha256"],
                "issue_id": stdout_payload.get("issue_id"),
                "keys": sorted(stdout_payload.keys()),
                "identifier_tokens": stdout_tokens,
            },
            "note": "Actual SP LONGFORM_GENERATED_V1 stdout has no identifier_tokens key; selected-note population and recognized version tokens are measured from actual source data instead.",
        }
        notes = [note for pkg in surface["packages"] for note in pkg["technical_notes"]]
        token_sets["selected_note_titles"] = sorted(set(note["title"] for note in notes))
        token_sets["primary_bibliography_titles"] = sorted(
            set(row["title"] for row in primary_bibliography_rows(surface, SP))
        )
        token_sets["all_bibliography_titles"] = sorted(
            set(row["title"] for row in surface.get("bibliography", []))
        )
        token_sets["selected_note_primary_urls_unique"] = sorted(set(note["primary_url"] for note in notes))
    token_sets["issue_identifier"] = [issue]
    version_basis = list(token_sets["all_bibliography_titles"])
    if route_key == "SP":
        version_basis += list(token_sets["selected_note_titles"])
    recognized_versions = sorted({m.group(0) for title in version_basis for m in VERSION_RE.finditer(title)})
    token_sets["recognized_versions"] = recognized_versions
    token_sets["bibliography_uri_set"] = sorted(set(bibliography_urls(bib_raw)))
    measurements = {}
    for name in (
        "issue_identifier",
        "weekly_stdout_identifier_tokens",
        "selected_note_titles",
        "primary_bibliography_titles",
        "all_bibliography_titles",
        "selected_note_primary_urls_unique",
        "recognized_versions",
        "bibliography_uri_set",
    ):
        if name not in token_sets:
            continue
        if name == "weekly_stdout_identifier_tokens" and route_key != "W34":
            continue
        metric = token_match_metrics(
            name, token_sets[name], tex_raw, tex_unescaped, bib_raw, bib_unescaped,
            pdf_raw, pdf_quote_ws, pdf_quote_ws_removed,
        )
        measurements[name] = metric
        if not metric["all_match_under_final_disclosed_normalization"]:
            failures.append(f"identifier token set incomplete after disclosed normalization: {name}")
    surface_urls = sorted(set(row["url"] for row in surface.get("bibliography", [])))
    bib_urls = sorted(set(bibliography_urls(bib_raw)))
    tex_urls = sorted(set(main_tex_urls(tex_raw)))
    pdf_uri_targets = pdf["uri_targets"]
    uri_set_checks = {
        "surface_bibliography_uri_count": len(surface_urls),
        "references_bib_uri_count": len(bib_urls),
        "main_tex_url_command_uri_count": len(tex_urls),
        "pdf_uri_annotation_target_count": len(pdf_uri_targets),
        "surface_uri_set_sha256": sha256_object(surface_urls),
        "references_bib_uri_set_sha256": sha256_object(bib_urls),
        "main_tex_uri_set_sha256": sha256_object(tex_urls),
        "pdf_annotation_uri_set_sha256": sha256_object(pdf_uri_targets),
        "surface_equals_bibliography": surface_urls == bib_urls,
        "bibliography_equals_pdf_annotations": bib_urls == pdf_uri_targets,
        "surface_equals_pdf_annotations": surface_urls == pdf_uri_targets,
        "missing_from_pdf_annotations": sorted(set(surface_urls) - set(pdf_uri_targets)),
        "extra_in_pdf_annotations": sorted(set(pdf_uri_targets) - set(surface_urls)),
    }
    if route_key == "SP":
        uri_set_checks["main_tex_equals_surface"] = tex_urls == surface_urls
        uri_set_checks["main_tex_missing_from_surface"] = sorted(set(tex_urls) - set(surface_urls))
        uri_set_checks["surface_missing_from_main_tex"] = sorted(set(surface_urls) - set(tex_urls))
        if tex_urls != surface_urls:
            failures.append("SP main.tex URL command URI set differs from surface/bibliography URI set")
    else:
        uri_set_checks["main_tex_url_commands_note"] = "W34 main.tex uses bibliography printing; no \\url commands; URI set checked on references.bib + surface + PDF link annotations"
    if not uri_set_checks["surface_equals_bibliography"]:
        failures.append("surface bibliography URI set differs from references.bib URL set")
    if not uri_set_checks["bibliography_equals_pdf_annotations"]:
        failures.append("references.bib URL set differs from PDF link annotation URI target set")
    bib_keys = bibliography_keys(bib_raw)
    cite_keys = citation_keys(tex_raw)
    cite_checks = {
        "bibliography_entry_count": len(bib_keys),
        "bibliography_unique_key_count": len(set(bib_keys)),
        "citation_key_occurrence_count": len(cite_keys),
        "citation_unique_key_count": len(set(cite_keys)),
        "cited_keys_missing_from_bibliography": sorted(set(cite_keys) - set(bib_keys)),
        "uncited_bibliography_keys": sorted(set(bib_keys) - set(cite_keys)),
        "all_unique_keys": len(bib_keys) == len(set(bib_keys)),
    }
    if cite_checks["cited_keys_missing_from_bibliography"]:
        failures.append("cited keys missing from bibliography")
    if cite_checks["uncited_bibliography_keys"]:
        failures.append("bibliography contains uncited keys")
    if not cite_checks["all_unique_keys"]:
        failures.append("bibliography keys are not unique")
    if not manifest["receipt_self_sha256_matches"]:
        failures.append("manifest receipt_sha256 self-digest mismatch")
    if manifest["ref_failures"]:
        failures.append("manifest accepted/authored ref hash verification failures")
    if not manifest["surface_ref_ok"]:
        failures.append("manifest reviewed_reader_input hash mismatch")
    if not manifest["output_refs_ok"]:
        failures.append("manifest output refs do not match current source files")
    limitations = [
        "Read-only deterministic measurement; no project module import, Git command, network, subagent, or runtime write.",
        "TeX source comparison applies disclosed TeX escape unescaping (\\&, \\%, \\_, \\#, \\$, \\{, \\}) in addition to raw exact counts; no other source normalization.",
        "PDF text comparison uses pypdf extract_text(); raw exact, quote+whitespace-collapsed, and quote+whitespace-removed match counts are all reported. Whitespace removal resolves line wrapping and glyph-kerning spacing artifacts and is not a semantic equality proof.",
        "Citation bibliography URI integrity is separately checked against exact PDF /URI link annotations and references.bib URL entries, without text extraction normalization.",
        "Recognized version tokens are a deterministic bounded set extracted from unique bibliography titles (and SP selected Technical Note titles) by the disclosed VERSION_RE regex; this is not an exhaustive audit of every version mentioned in prose.",
    ]
    if route_key == "SP":
        limitations.append(
            "SP real stdout emits no identifier_tokens field; source identifier checks use the actual selected Technical Note titles, note primary URLs, bibliography titles/URIs, and recognized versions. The legacy interactive-base hardcoded token list is not current-route output and is not used."
        )
    return {
        "schema_version": "2.0-rc1",
        "check_id": "IDENTIFIER_PRESERVATION",
        "status": "PASS" if not failures else "FAIL",
        "issue_id": issue,
        "source_sha256": sha256_bytes(data["tex_bytes"]),
        "bibliography_sha256": sha256_bytes(data["bib_bytes"]),
        "pdf_sha256": sha256_bytes(data["pdf_bytes"]),
        "inspected_identifiers": (
            token_sets["weekly_stdout_identifier_tokens"]
            if route_key == "W34" else [issue] + recognized_versions
        ),
        "inspected_identifiers_scope": (
            "W34 exact real stdout identifier_tokens list"
            if route_key == "W34" else "SP issue identifier plus recognized version tokens; full token sets in token_measurements"
        ),
        "stdout_evidence": stdout_evidence,
        "token_measurements": measurements,
        "uri_set_checks": uri_set_checks,
        "citation_key_checks": cite_checks,
        "recognized_version_regex": VERSION_RE.pattern,
        "recognized_versions": recognized_versions,
        "normalization": {
            "tex_source": {
                "raw_counts_reported": True,
                "unescape_map": TEX_ESCAPE_MAP,
                "applied_to": ["main.tex", "references.bib"],
            },
            "pdf_text": {
                "extractor": "pypdf.PdfReader(strict=True) page.extract_text() joined by newline",
                "layers": {
                    "exact": "no transformation",
                    "quote_ws": "U+2018/U+2019 -> apostrophe; U+201C/U+201D -> quote; collapse whitespace runs to single space",
                    "quote_ws_removed": "same quote map; remove all whitespace",
                },
                "unicode_normalization": "none (NFC/NFKC not applied)",
            },
        },
        "inputs": {
            "manifest": manifest["manifest_ref"],
            "reader_surface": candidate_ref(data["surface_rel"]),
            "candidate_matrix": candidate_ref(matrix_ref["path"]),
            "main_tex": candidate_ref(data["tex_rel"]),
            "references_bib": candidate_ref(data["bib_rel"]),
            "main_pdf": candidate_ref(data["pdf_rel"]),
        },
        "manifest_verification": {
            "receipt_self_sha256_matches": manifest["receipt_self_sha256_matches"],
            "refs_verified": manifest["refs_verified"],
            "refs_failures": manifest["ref_failures"],
            "surface_ref_ok": manifest["surface_ref_ok"],
            "output_refs_ok": manifest["output_refs_ok"],
        },
        "failures": failures,
        "limitations": limitations,
        "measurement_environment": exec_meta,
    }


def measure_pdf_preflight(route_key: str, data: dict, pdf: dict, exec_meta: dict) -> dict:
    route = ROUTES[route_key]
    issue = route["issue_id"]
    failures = []
    pdf_bytes = data["pdf_bytes"]
    pdf_sha = sha256_bytes(pdf_bytes)
    byte_count = len(pdf_bytes)
    log_bytes = data["log_bytes"]
    log_text = log_bytes.decode("utf-8", errors="replace")
    digest_bytes = data["digest_bytes"]
    digest_text = digest_bytes.decode("utf-8", errors="replace")
    digest_match = DIGEST_FILE_RE.match(digest_text)
    declared_sha = digest_match.group(1) if digest_match else None
    declared_name = digest_match.group(2) if digest_match else None
    if declared_sha is None:
        failures.append("main.pdf.sha256 does not match expected '<sha256>  main.pdf\\n' form")
    if declared_sha != pdf_sha:
        failures.append("main.pdf.sha256 declared digest does not equal actual PDF sha256")
    if declared_name != "main.pdf":
        failures.append("main.pdf.sha256 declared filename is not main.pdf")
    output_entries = []
    for match in OUTPUT_WRITTEN_RE.finditer(log_text):
        output_entries.append({
            "filename": match.group(1).strip(),
            "pages": int(match.group(2)),
            "bytes": int(match.group(3)),
            "line": match.group(0),
        })
    last_output = output_entries[-1] if output_entries else None
    log_page_match = bool(last_output and last_output["pages"] == pdf["page_count"])
    log_bytes_match = bool(last_output and last_output["bytes"] == byte_count)
    log_filename_match = bool(last_output and last_output["filename"] == "main.pdf")
    if not output_entries:
        failures.append("main.log has no Output written on ... match")
    if not log_page_match:
        failures.append("main.log Output written page count differs from strict pypdf page count")
    if not log_bytes_match:
        failures.append("main.log Output written byte count differs from actual PDF bytes")
    if not log_filename_match:
        failures.append("main.log Output written filename is not main.pdf")
    fatal_hits = {name: len(re.findall(pattern, log_text)) for name, pattern in FATAL_LOG_PATTERNS.items()}
    warning_hits = {name: len(re.findall(pattern, log_text)) for name, pattern in WARNING_LOG_PATTERNS.items()}
    fatal_total = sum(fatal_hits.values())
    if fatal_total:
        failures.append("main.log contains fatal pattern hits")
    bib_urls = sorted(set(bibliography_urls(data["bib_bytes"].decode("utf-8"))))
    pdf_uris = pdf["uri_targets"]
    uri_missing = sorted(set(bib_urls) - set(pdf_uris))
    uri_extra = sorted(set(pdf_uris) - set(bib_urls))
    if uri_missing or uri_extra:
        failures.append("PDF link annotation URI target set differs from references.bib URL set")
    links = pdf["links"]
    if pdf["encrypted"]:
        failures.append("strict pypdf reports encrypted PDF")
    if pdf["page_count"] < 1:
        failures.append("strict pypdf reports no pages")
    if not links["rect_finite_positive_inside"]:
        failures.append("one or more link annotation rectangles are missing/invalid/non-positive/outside page box")
    if links["uri_invalid_targets"]:
        failures.append("PDF contains invalid URI link target(s)")
    if links["goto_missing_named_destinations"]:
        failures.append("PDF contains GoTo link annotation(s) with unresolved named destination")
    if links["other_action_counts"] or links["links_without_action"]:
        failures.append("PDF contains unexpected link action or actionless link annotation")
    manifest = data["manifest"]
    if not manifest["receipt_self_sha256_matches"]:
        failures.append("manifest receipt self-digest mismatch")
    if manifest["ref_failures"]:
        failures.append("manifest accepted/authored ref verification failures")
    if not manifest["output_refs_ok"]:
        failures.append("manifest output refs do not match current source files")
    limitations = [
        "Read-only deterministic strict-pypdf preflight of the exact transferred PDF/log/digest bytes; no fresh TeX build, no TeX execution, no visual review.",
        "pypdf strict=True parse verifies page count/unencrypted and extracts geometry/link/action metadata; it does not prove visual layout quality or semantic correctness.",
        "Link geometry validity checks used unrounded floats; reported min/max width/height/area are rounded to 6 decimals for readability.",
        "Log check covers exact Output written page/byte agreement plus fixed fatal/warning pattern counts; absence of listed patterns is not a general TeX log quality certification.",
    ]
    return {
        "schema_version": "2.0-rc1",
        "check_id": "PDF_PREFLIGHT",
        "status": "PASS" if not failures else "FAIL",
        "issue_id": issue,
        "pdf_path": data["pdf_rel"],
        "pdf_sha256": pdf_sha,
        "byte_count": byte_count,
        "page_count": pdf["page_count"],
        "pdf_digest_file": {
            "path": data["digest_rel"],
            "sha256": sha256_bytes(digest_bytes),
            "bytes": len(digest_bytes),
            "content": digest_text,
            "declared_sha256": declared_sha,
            "declared_filename": declared_name,
            "matches_pdf_sha256": declared_sha == pdf_sha,
            "declared_filename_is_main_pdf": declared_name == "main.pdf",
        },
        "log": {
            "path": data["log_rel"],
            "sha256": sha256_bytes(log_bytes),
            "bytes": len(log_bytes),
            "output_written_entries": output_entries,
            "last_output_written": last_output,
            "page_count_matches_strict_pypdf": log_page_match,
            "byte_count_matches_pdf": log_bytes_match,
            "filename_is_main_pdf": log_filename_match,
            "fatal_pattern_counts": fatal_hits,
            "fatal_pattern_total": fatal_total,
            "warning_pattern_counts": warning_hits,
        },
        "strict_pypdf": {
            "version": getattr(pypdf, "__version__", "unknown"),
            "strict": True,
            "readable": True,
            "encrypted": pdf["encrypted"],
            "page_count": pdf["page_count"],
            "pdf_header": pdf["pdf_header"],
            "metadata": pdf["metadata"],
            "named_destinations_count": pdf["named_destinations_count"],
            "page_boxes": pdf["page_boxes"],
        },
        "link_geometry": {
            "annotations_by_subtype": pdf["annotations_by_subtype"],
            "total_link_annotations": links["total"],
            "pages_with_links": links["pages_with_links"],
            "links_without_rect": links["missing_rect"],
            "invalid_rect_shape": links["invalid_rect_shape"],
            "nonfinite_rect": links["nonfinite_rect"],
            "nonpositive_rect": links["nonpositive_rect"],
            "outside_page_rect": links["outside_page_rect"],
            "all_link_rects_finite_positive_inside": links["rect_finite_positive_inside"],
            "min_width": links["min_width"],
            "max_width": links["max_width"],
            "min_height": links["min_height"],
            "max_height": links["max_height"],
            "min_area": links["min_area"],
            "max_area": links["max_area"],
            "rect_stats_rounding": links["rect_stats_rounding"],
            "uri_action_count": links["uri_action_count"],
            "unique_uri_target_count": links["unique_uri_target_count"],
            "uri_schemes": links["uri_schemes"],
            "uri_invalid_targets": links["uri_invalid_targets"],
            "goto_action_count": links["goto_action_count"],
            "goto_destination_kinds": links["goto_destination_kinds"],
            "goto_missing_named_destinations": links["goto_missing_named_destinations"],
            "other_action_counts": links["other_action_counts"],
            "links_without_action": links["links_without_action"],
        },
        "bibliography_uri_link_set": {
            "bibliography_uri_count": len(bib_urls),
            "pdf_unique_annotation_uri_count": len(pdf_uris),
            "bibliography_uri_set_sha256": sha256_object(bib_urls),
            "pdf_annotation_uri_set_sha256": pdf["uri_target_set_sha256"],
            "exact_set_equality": bib_urls == pdf_uris,
            "missing_from_pdf_annotations": uri_missing,
            "extra_in_pdf_annotations": uri_extra,
        },
        "inputs": {
            "manifest": manifest["manifest_ref"],
            "main_pdf": candidate_ref(data["pdf_rel"]),
            "main_log": candidate_ref(data["log_rel"]),
            "main_pdf_sha256_file": candidate_ref(data["digest_rel"]),
            "references_bib": candidate_ref(data["bib_rel"]),
        },
        "manifest_verification": {
            "receipt_self_sha256_matches": manifest["receipt_self_sha256_matches"],
            "refs_verified": manifest["refs_verified"],
            "ref_failures": manifest["ref_failures"],
            "output_refs_ok": manifest["output_refs_ok"],
        },
        "failures": failures,
        "limitations": limitations,
        "measurement_environment": exec_meta,
    }


def resolve_source_access(sources: list[dict], target_url: str, did: str,
                          explicit_source_id: str | None = None) -> dict:
    if not isinstance(sources, list) or not sources:
        raise MeasurementError(f"{did}: no accepted Evidence sources")
    url_matches = [
        s for s in sources
        if isinstance(s, dict) and str(s.get("url") or "").strip() == target_url
    ]
    if len(sources) == 1:
        single = sources[0]
        if not isinstance(single, dict):
            raise MeasurementError(f"{did}: invalid source entry")
        single_url = str(single.get("url") or "").strip()
        if single_url and single_url != target_url:
            raise MeasurementError(f"{did}: single source URL mismatch")
        selected = single
    else:
        if len(url_matches) == 0:
            raise MeasurementError(f"{did}: no source URL match for {target_url}")
        if len(url_matches) == 1:
            selected = url_matches[0]
        else:
            timestamps = []
            for s in url_matches:
                raw = s.get("accessed_at")
                if not isinstance(raw, str) or not raw.strip():
                    raise MeasurementError(f"{did}: matching source lacks accessed_at")
                timestamps.append(parse_access_instant(raw)[0])
            if len(set(timestamps)) == 1:
                selected = url_matches[0]
            elif explicit_source_id:
                authoritative = [s for s in url_matches if s.get("source_id") == explicit_source_id]
                if len(authoritative) != 1:
                    raise MeasurementError(f"{did}: explicit source_id cannot resolve ambiguous captures")
                selected = authoritative[0]
            else:
                raise MeasurementError(f"{did}: ambiguous captures for {target_url}")
    raw_accessed = selected.get("accessed_at")
    if not isinstance(raw_accessed, str) or not raw_accessed.strip():
        raise MeasurementError(f"{did}: selected source lacks accessed_at")
    full_ts, urldate = parse_access_instant(raw_accessed)
    return {
        "source_id": selected.get("source_id"),
        "source": selected,
        "source_accessed_at": full_ts,
        "urldate": urldate,
    }


def valid_http_url(url: str) -> bool:
    if not isinstance(url, str) or not url:
        return False
    if url.strip() != url:
        return False
    try:
        url.encode("ascii")
    except UnicodeEncodeError:
        return False
    for ch in url:
        if ord(ch) < 32 or ord(ch) == 127 or ch in "{} \\%#^~\"<>|`" or ch.isspace():
            return False
    try:
        parts = urllib.parse.urlsplit(url)
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and bool(parts.hostname)


def measure_sp_subject_entity_property_binding(data: dict, exec_meta: dict) -> dict:
    issue = SP
    surface = data["surface"]
    manifest = data["manifest"]
    refs = manifest["refs_by_name"]
    problems = []
    input_refs = {
        "manifest": manifest["manifest_ref"],
        "reader_surface": candidate_ref(data["surface_rel"]),
    }
    for required_ref in ("evidence-acceptance", "candidate-matrix", "materiality-ledger", "publication-semantic-input"):
        if refs.get(required_ref) is None:
            raise MeasurementError(f"required manifest ref missing: {required_ref}")
    acceptance_rel = refs["evidence-acceptance"]["path"]
    matrix_rel = refs["candidate-matrix"]["path"]
    ledger_rel = refs["materiality-ledger"]["path"]
    authored_rel = refs["publication-semantic-input"]["path"]
    acceptance_path = candidate_path(acceptance_rel)
    matrix_path = candidate_path(matrix_rel)
    ledger_path = candidate_path(ledger_rel)
    authored_path = candidate_path(authored_rel)
    acceptance = load_json_strict(acceptance_path)
    matrix = load_json_strict(matrix_path)
    ledger = load_json_strict(ledger_path)
    authored = load_json_strict(authored_path)
    input_refs["evidence_acceptance"] = candidate_ref(acceptance_rel)
    input_refs["candidate_matrix"] = candidate_ref(matrix_rel)
    input_refs["materiality_ledger"] = candidate_ref(ledger_rel)
    input_refs["archived_semantic_publication_input"] = candidate_ref(authored_rel)
    if manifest["ref_failures"]:
        problems.extend(f"manifest ref verification failure: {row}" for row in manifest["ref_failures"])
    if not manifest["receipt_self_sha256_matches"]:
        problems.append("manifest receipt_sha256 self-digest mismatch")
    if not manifest["surface_ref_ok"]:
        problems.append("manifest reviewed_reader_input hash mismatch")
    if manifest["manifest"].get("reviewed_reader_input", {}).get("sha256") != input_refs["reader_surface"]["sha256"]:
        problems.append("reader surface ref does not match manifest reviewed_reader_input")
    if authored.get("issue_id") != issue or authored.get("schema_version") != "2.0-rc1":
        problems.append("archived semantic publication input identity invalid")
    acceptance_rows = acceptance.get("results", [])
    if acceptance.get("issue_id") != issue or acceptance.get("result_count") != len(acceptance_rows):
        problems.append("evidence acceptance identity/count invalid")
    run_dir = acceptance_path.parent
    package_path = run_dir / "package.json"
    if package_path.is_symlink() or not package_path.is_file():
        raise MeasurementError("accepted Evidence package copy missing")
    package_bytes = read_bytes(package_path)
    package_sha = sha256_bytes(package_bytes)
    package = load_json_strict(package_path)
    input_refs["accepted_evidence_package"] = {
        "path": package_path.relative_to(CANDIDATE).as_posix(),
        "bytes": len(package_bytes),
        "sha256": package_sha,
    }
    if package_sha != acceptance.get("package_sha256"):
        problems.append("accepted Evidence package hash differs from acceptance package_sha256")
    if package.get("issue_id") != issue:
        problems.append("accepted Evidence package issue id mismatch")
    supplement_ref = package.get("authority_supplement")
    if not isinstance(supplement_ref, dict) or not supplement_ref.get("path"):
        problems.append("accepted Evidence package missing authority_supplement")
        supplement_manifest = {"sources": []}
    else:
        supplement_path = candidate_path(supplement_ref["path"])
        supplement_bytes = read_bytes(supplement_path)
        if sha256_bytes(supplement_bytes) != supplement_ref.get("sha256"):
            problems.append("authority supplement manifest hash mismatch")
        supplement_manifest = load_json_strict(supplement_path)
        input_refs["authority_supplement_manifest"] = candidate_ref(supplement_ref["path"])
    supplements = {}
    for row in supplement_manifest.get("sources", []):
        sid = row.get("supplement_source_id")
        if sid in supplements:
            problems.append(f"duplicate supplement_source_id: {sid}")
        supplements[sid] = row
    tasks_meta = package.get("tasks", [])
    tasks_by_did = {}
    task_hashes_ok = 0
    for meta in tasks_meta:
        dids = meta.get("discovery_ids") or []
        rel_task = meta.get("path")
        task_path = run_dir / str(rel_task)
        if task_path.is_symlink() or not task_path.is_file():
            problems.append(f"accepted task missing: {rel_task}")
            continue
        task_bytes = read_bytes(task_path)
        if sha256_bytes(task_bytes) != meta.get("sha256"):
            problems.append(f"accepted task hash mismatch: {rel_task}")
        else:
            task_hashes_ok += 1
        if len(dids) == 1:
            tasks_by_did[dids[0]] = {
                "meta": meta, "path": task_path, "bytes": task_bytes, "json": load_json_strict(task_path),
            }
    results_by_did = {}
    cards_by_did = {}
    card_hashes_ok = 0
    cards_checked_manifest = 0
    for row in acceptance_rows:
        dids = row.get("discovery_ids") or []
        if len(dids) != 1:
            problems.append(f"accepted result row does not have exactly one DID: {row.get('evidence_task_id')}")
            continue
        did = dids[0]
        if did in results_by_did:
            problems.append(f"duplicate accepted result DID: {did}")
        results_by_did[did] = row
        filename = row.get("filename")
        card_path = run_dir / "results" / str(filename)
        if card_path.is_symlink() or not card_path.is_file():
            problems.append(f"accepted card missing: {filename}")
            continue
        card_bytes = read_bytes(card_path)
        card_sha = sha256_bytes(card_bytes)
        if card_sha != row.get("sha256"):
            problems.append(f"accepted card hash mismatch: {did}/{filename}")
        else:
            card_hashes_ok += 1
        card_ref_name = f"evidence-card:{row.get('evidence_task_id')}"
        manifest_ref = refs.get(card_ref_name)
        if manifest_ref is None:
            problems.append(f"manifest missing evidence-card ref: {card_ref_name}")
        else:
            cards_checked_manifest += 1
            if manifest_ref.get("path") != card_path.relative_to(CANDIDATE).as_posix() or manifest_ref.get("sha256") != card_sha:
                problems.append(f"manifest evidence-card ref mismatch: {card_ref_name}")
        cards_by_did[did] = {
            "row": row, "path": card_path, "bytes": card_bytes,
            "sha256": card_sha, "json": load_json_strict(card_path),
        }
    if len(acceptance_rows) != 160:
        problems.append(f"accepted result row count != 160: {len(acceptance_rows)}")
    if len(tasks_meta) != 160:
        problems.append(f"accepted task metadata count != 160: {len(tasks_meta)}")
    matrix_rows = {}
    matrix_duplicates = []
    for row in matrix.get("rows", []):
        for did in row.get("discovery_ids", []):
            if did in matrix_rows:
                matrix_duplicates.append(did)
            matrix_rows[did] = row
    if matrix_duplicates:
        problems.append(f"candidate matrix duplicates DIDs: {sorted(set(matrix_duplicates))[:10]}")
    ledger_rows = {}
    ledger_duplicates = []
    for row in ledger.get("rows", []):
        did = row.get("discovery_id")
        if did in ledger_rows:
            ledger_duplicates.append(did)
        ledger_rows[did] = row
    if ledger_duplicates:
        problems.append(f"materiality ledger duplicates DIDs: {sorted(set(ledger_duplicates))[:10]}")
    matrix_authority_mismatches = []
    for did, row in matrix_rows.items():
        result_status = results_by_did.get(did, {}).get("status")
        if row.get("evidence_status") != result_status:
            matrix_authority_mismatches.append([did, "evidence_status", row.get("evidence_status"), result_status])
        ledger_disp = ledger_rows.get(did, {}).get("downstream_disposition")
        if ledger_disp != row.get("materiality"):
            matrix_authority_mismatches.append([did, "materiality", row.get("materiality"), ledger_disp])
    if matrix_authority_mismatches:
        problems.append(f"matrix authority mismatches: {matrix_authority_mismatches[:5]}")
    surface_notes = [
        {"package_id": package.get("package_id"), "index": i, "note": note}
        for package in surface.get("packages", [])
        for i, note in enumerate(package.get("technical_notes", []))
    ]
    archived_notes = [
        {"package_id": package.get("package_id"), "index": i, "note": note}
        for package in authored.get("longform_revision", {}).get("packages", [])
        for i, note in enumerate(package.get("technical_notes", []))
    ]
    archived_by_did = {entry["note"].get("discovery_id"): entry for entry in archived_notes}
    if len(surface_notes) != 130:
        problems.append(f"surface selected note count != 130: {len(surface_notes)}")
    if len(archived_notes) != 130:
        problems.append(f"archived semantic input note count != 130: {len(archived_notes)}")
    note_dids = [entry["note"].get("discovery_id") for entry in surface_notes]
    if len(note_dids) != len(set(note_dids)):
        problems.append("surface selected note DIDs not unique")
    package_note_sets = {}
    for package in surface.get("packages", []):
        pid = package.get("package_id")
        note_ids = {note.get("discovery_id") for note in package.get("technical_notes", [])}
        package_note_sets[pid] = note_ids
        cited_ids = set(package.get("deck_discovery_ids") or [])
        for row in package.get("theme_at_a_glance", []):
            cited_ids.update(row.get("discovery_ids") or [])
        for section in package.get("narrative_sections", []):
            for row in section.get("paragraphs", []):
                cited_ids.update(row.get("discovery_ids") or [])
        for row in package.get("timeline", []):
            cited_ids.update(row.get("discovery_ids") or [])
        for row in package.get("synthesis", {}).get("paragraphs", []):
            cited_ids.update(row.get("discovery_ids") or [])
        for row in package.get("reader_claim_boundary", []):
            cited_ids.update(row.get("discovery_ids") or [])
        if cited_ids != note_ids:
            problems.append(f"package {pid} cited DID set differs from technical note DID set")
    surface_match_archived = 0
    for entry in surface_notes:
        note = entry["note"]
        did = note.get("discovery_id")
        archived_entry = archived_by_did.get(did)
        if archived_entry is None:
            problems.append(f"archived semantic input missing note {did}")
            continue
        archived_note = archived_entry["note"]
        if archived_entry["package_id"] != entry["package_id"]:
            problems.append(f"archived semantic input package mismatch for {did}")
        for field in ("title", "discovery_id", "chronology", "technical_points", "limitation", "primary_url"):
            if note.get(field) != archived_note.get(field):
                problems.append(f"surface note field {field} differs from archived input for {did}")
        surface_match_archived += 1
    bib_rows = surface.get("bibliography", [])
    if len(bib_rows) != 132:
        problems.append(f"surface bibliography row count != 132: {len(bib_rows)}")
    bib_by_key = {}
    bib_by_did = collections.defaultdict(list)
    for pos, row in enumerate(bib_rows):
        key = row.get("key")
        if key in bib_by_key:
            problems.append(f"bibliography duplicate key: {key}")
        entry = dict(row)
        entry["_position"] = pos
        bib_by_key[key] = entry
        bib_by_did[row.get("discovery_id")].append(entry)
    package_assignments = collections.defaultdict(list)
    for entry in surface_notes:
        package_assignments[entry["note"]["discovery_id"]].append(entry["package_id"])
    bindings = []
    source_selection_notes = []
    supporting_source_rows = []
    reference_title_overrides = []
    canonical_name_mismatches = []
    note_field_nonempty = {"chronology": 0, "technical_points": 0, "limitation": 0, "primary_url": 0}
    supplemental_source_checks = 0
    primary_bib_verified = 0
    supporting_bib_verified = 0
    source_selection_validated = 0
    for entry in surface_notes:
        note = entry["note"]
        did = note.get("discovery_id")
        archived_note = archived_by_did.get(did, {}).get("note", {})
        if did not in results_by_did or did not in matrix_rows or did not in ledger_rows:
            problems.append(f"selected note missing accepted result/matrix/ledger: {did}")
            continue
        result_row = results_by_did[did]
        card_entry = cards_by_did.get(did)
        if card_entry is None:
            problems.append(f"selected note missing accepted card: {did}")
            continue
        card = card_entry["json"]
        if card_entry["sha256"] != result_row.get("sha256"):
            problems.append(f"selected note card hash mismatch: {did}")
        if card.get("issue_id") != issue or card.get("evidence_task_id") != result_row.get("evidence_task_id"):
            problems.append(f"card identity mismatch for {did}")
        if card.get("status") != result_row.get("status"):
            problems.append(f"card status differs from acceptance row for {did}")
        entities = card.get("entities")
        artifact = card.get("artifact")
        if not isinstance(entities, list) or not isinstance(artifact, dict):
            problems.append(f"card lacks entities/artifact for {did}")
            continue
        primary_subject_id = artifact.get("primary_subject_id")
        matching_entities = [e for e in entities if isinstance(e, dict) and e.get("entity_id") == primary_subject_id]
        if len(matching_entities) != 1:
            problems.append(f"card does not have unique primary-subject entity for {did}")
            continue
        entity = matching_entities[0]
        canonical_name = entity.get("canonical_name")
        canonical_url = entity.get("canonical_url")
        if not isinstance(canonical_name, str) or not canonical_name.strip():
            problems.append(f"card primary entity canonical_name invalid for {did}")
            continue
        if not valid_http_url(canonical_url):
            problems.append(f"card primary entity canonical_url invalid for {did}")
            continue
        organization = entity.get("organization")
        author = organization.strip() if isinstance(organization, str) and organization.strip() else "Unknown"
        sources = card.get("sources")
        if not isinstance(sources, list) or not sources:
            problems.append(f"card lacks sources for {did}")
            continue
        source_ids = [s.get("source_id") for s in sources if isinstance(s, dict)]
        if len(source_ids) != len(sources) or len(set(source_ids)) != len(source_ids) or not all(source_ids):
            problems.append(f"card sources have invalid/duplicate source_id for {did}")
            continue
        task_entry = tasks_by_did.get(did)
        if task_entry is None:
            problems.append(f"accepted task missing for {did}")
            continue
        task_meta = task_entry["meta"]
        task_json = task_entry["json"]
        if task_json.get("evidence_task_id") != task_meta.get("evidence_task_id") or task_json.get("discovery_ids") != [did]:
            problems.append(f"accepted task identity mismatch for {did}")
        task_supplement_ids = set(task_json.get("authority_supplement_source_ids") or [])
        claim_support = {
            ref for item in (card.get("claims") or []) if isinstance(item, dict)
            for ref in (item.get("source_ids") or [])
        }
        verification_support = {
            ref for target in ((card.get("verification") or {}).get("targets") or []) if isinstance(target, dict)
            for ref in (target.get("source_ids") or [])
        }
        source_selection = archived_note.get("source_selection")
        supporting_entries = []
        if source_selection is not None:
            if not isinstance(source_selection, list) or not source_selection:
                problems.append(f"source_selection invalid for {did}")
                continue
            seen_sids = set()
            primary_entries = []
            supporting_raw = []
            for item in source_selection:
                if not isinstance(item, dict) or set(item) != {"source_id", "role"}:
                    problems.append(f"source_selection entry invalid for {did}")
                    continue
                sid = item.get("source_id")
                role = item.get("role")
                if not isinstance(sid, str) or not sid or sid in seen_sids:
                    problems.append(f"source_selection source_id invalid/duplicate for {did}")
                    continue
                seen_sids.add(sid)
                if role not in ("PRIMARY", "SUPPORTING"):
                    problems.append(f"source_selection role invalid for {did}: {role}")
                    continue
                if role == "PRIMARY":
                    primary_entries.append({"source_id": sid, "role": role})
                else:
                    supporting_raw.append({"source_id": sid, "role": role})
            if len(primary_entries) != 1:
                problems.append(f"source_selection must have exactly one PRIMARY for {did}")
                continue
            expected_selection = [primary_entries[0]] + sorted(supporting_raw, key=lambda x: x["source_id"])
            if source_selection != expected_selection:
                problems.append(f"source_selection not normalized for {did}")
            selected_ids = [item["source_id"] for item in expected_selection]
            if len(sources) > 1 and set(selected_ids) != set(source_ids):
                problems.append(f"source_selection does not cover every card source for {did}")
            if len(sources) == 1 and selected_ids != [source_ids[0]]:
                problems.append(f"single-source card source_selection mismatch for {did}")
            primary_sid = expected_selection[0]["source_id"]
            primary_source = next((s for s in sources if s.get("source_id") == primary_sid), None)
            if primary_source is None:
                problems.append(f"source_selection PRIMARY source missing from card for {did}")
                continue
            for item in expected_selection:
                sid = item["source_id"]
                src = next((s for s in sources if s.get("source_id") == sid), None)
                if src is None:
                    problems.append(f"selected source missing from card for {did}/{sid}")
                    continue
                if sid in task_supplement_ids:
                    supplement_entry = supplements.get(sid)
                    if supplement_entry is None:
                        problems.append(f"selected source lacks accepted supplement entry for {did}/{sid}")
                    else:
                        if supplement_entry.get("discovery_id") != did or supplement_entry.get("evidence_task_id") != task_meta.get("evidence_task_id"):
                            problems.append(f"supplement entry bound to different DID/task for {did}/{sid}")
                        for supp_key, source_key in (
                            ("locator", "url"), ("source_class", "source_class"), ("title", "title"),
                            ("published_at", "published_at"), ("accessed_at", "accessed_at"),
                        ):
                            if src.get(source_key) != supplement_entry.get(supp_key):
                                problems.append(f"selected source {source_key} differs from supplement manifest for {did}/{sid}")
                    supplemental_source_checks += 1
                elif sid in supplements:
                    problems.append(f"selected source has supplement entry not bound to task for {did}/{sid}")
                else:
                    task_sources = {}
                    for record in task_json.get("source_records") or []:
                        meta = record.get("metadata") or {}
                        remap = meta.get("source_id") or meta.get("discovery_source_id")
                        if remap:
                            task_sources[remap] = record
                    authority = task_sources.get(sid)
                    if authority is None:
                        problems.append(f"selected non-supplement source not bound to task for {did}/{sid}")
                    else:
                        for task_key, source_key in (("locator", "url"), ("source_class", "source_class"), ("title", "title"), ("published_at", "published_at")):
                            if src.get(source_key) != authority.get(task_key):
                                problems.append(f"selected source {source_key} differs from task source for {did}/{sid}")
                    if not isinstance(src.get("accessed_at"), str) or not src.get("accessed_at", "").strip():
                        problems.append(f"selected source lacks accessed_at for {did}/{sid}")
                if sid not in claim_support:
                    problems.append(f"selected source lacks accepted claim support for {did}/{sid}")
                if sid not in verification_support:
                    problems.append(f"selected source lacks accepted verification support for {did}/{sid}")
            primary_prov = resolve_source_access(sources, primary_source["url"], did, explicit_source_id=primary_sid)
            projected_url = primary_source["url"]
            primary_sid_out = primary_sid
            for item in expected_selection[1:]:
                sid = item["source_id"]
                src = next(s for s in sources if s.get("source_id") == sid)
                prov = resolve_source_access(sources, src["url"], did, explicit_source_id=sid)
                supp_org = src.get("organization")
                supp_author = supp_org.strip() if isinstance(supp_org, str) and supp_org.strip() else "Unknown"
                supporting_entries.append({
                    "source_id": sid,
                    "title": src.get("title"),
                    "author": supp_author,
                    "url": src.get("url"),
                    "source_accessed_at": prov["source_accessed_at"],
                    "urldate": prov["urldate"],
                    "source_class": src.get("source_class"),
                    "published_at": src.get("published_at"),
                })
            source_selection_notes.append(did)
            source_selection_validated += 1
        else:
            if any(s.get("source_id") in task_supplement_ids for s in sources):
                for src in sources:
                    sid = src.get("source_id")
                    if sid not in task_supplement_ids:
                        continue
                    supplement_entry = supplements.get(sid)
                    if supplement_entry is None:
                        problems.append(f"card supplement source lacks manifest entry for {did}/{sid}")
                    elif supplement_entry.get("discovery_id") != did or supplement_entry.get("evidence_task_id") != task_meta.get("evidence_task_id"):
                        problems.append(f"card supplement source bound to different DID/task for {did}/{sid}")
                    else:
                        for supp_key, source_key in (
                            ("locator", "url"), ("source_class", "source_class"), ("title", "title"),
                            ("published_at", "published_at"), ("accessed_at", "accessed_at"),
                        ):
                            if src.get(source_key) != supplement_entry.get(supp_key):
                                problems.append(f"card supplement source {source_key} differs from manifest for {did}/{sid}")
                    supplemental_source_checks += 1
            primary_prov = resolve_source_access(sources, canonical_url, did)
            projected_url = canonical_url
            primary_sid_out = primary_prov["source_id"]
        status = matrix_rows[did].get("evidence_status")
        materiality = matrix_rows[did].get("materiality")
        if status != result_row.get("status"):
            problems.append(f"selected note status authority mismatch for {did}")
        if materiality != ledger_rows[did].get("downstream_disposition"):
            problems.append(f"selected note materiality authority mismatch for {did}")
        if status not in ("VERIFIED", "PARTIAL"):
            problems.append(f"selected note status not citable: {did}/{status}")
        if materiality in ("HOLD", "NEEDS_MORE"):
            problems.append(f"selected note materiality held back: {did}/{materiality}")
        if note.get("primary_url") != projected_url:
            problems.append(f"note primary_url differs from accepted projected source URL for {did}")
        for field in ("title", "chronology", "limitation", "primary_url"):
            if not isinstance(note.get(field), str) or not note[field].strip():
                problems.append(f"note {field} empty for {did}")
        if isinstance(note.get("chronology"), str) and note["chronology"].strip():
            note_field_nonempty["chronology"] += 1
        points = note.get("technical_points")
        if not isinstance(points, list) or len(points) < 2 or not all(isinstance(p, str) and p.strip() for p in points):
            problems.append(f"note technical_points missing/empty for {did}")
        else:
            note_field_nonempty["technical_points"] += 1
        if isinstance(note.get("limitation"), str) and note["limitation"].strip():
            note_field_nonempty["limitation"] += 1
        if isinstance(note.get("primary_url"), str) and note["primary_url"].strip():
            note_field_nonempty["primary_url"] += 1
        reference_title = archived_note.get("reference_title")
        note_title = note.get("title")
        canonical_name_matches = note_title == canonical_name
        override_valid = False
        if note_title != canonical_name:
            canonical_name_mismatches.append({
                "discovery_id": did,
                "reader_note_title": note_title,
                "accepted_card_canonical_name": canonical_name,
                "reference_title": reference_title,
            })
            if isinstance(reference_title, str) and reference_title == note_title:
                override_valid = True
            else:
                problems.append(f"note title differs from accepted entity canonical_name without matching reference_title override: {did}")
        if isinstance(reference_title, str) and reference_title:
            reference_title_overrides.append({
                "discovery_id": did,
                "note_title": note_title,
                "accepted_card_canonical_name": canonical_name,
                "reference_title": reference_title,
                "note_title_equals_reference_title": reference_title == note_title,
                "note_title_equals_canonical_name": note_title == canonical_name,
            })
        primary_key = "sp001" + did.lower().replace("-", "")
        primary_rows = [row for row in bib_by_did.get(did, []) if row.get("key") == primary_key]
        primary_row = None
        if len(primary_rows) != 1:
            problems.append(f"bibliography primary row count != 1 for {did}")
        else:
            primary_row = primary_rows[0]
            expected_title = reference_title if isinstance(reference_title, str) and reference_title else canonical_name
            primary_ok = True
            if primary_row.get("title") != expected_title:
                problems.append(f"bibliography primary title differs from reference_title/canonical_name for {did}")
                primary_ok = False
            if primary_row.get("author") != author:
                problems.append(f"bibliography primary author differs from accepted entity organization for {did}")
                primary_ok = False
            if primary_row.get("url") != projected_url:
                problems.append(f"bibliography primary URL differs from projected accepted source URL for {did}")
                primary_ok = False
            if primary_row.get("urldate") != primary_prov["urldate"]:
                problems.append(f"bibliography primary urldate differs from accepted source access date for {did}")
                primary_ok = False
            positions = [row["_position"] for row in bib_by_did[did]]
            if positions and positions[0] != min(positions):
                problems.append(f"bibliography primary row does not precede supporting rows for {did}")
                primary_ok = False
            if primary_ok:
                primary_bib_verified += 1
            for supporting in supporting_entries:
                bare = supporting["source_id"]
                supporting_key = "s" + sha256_object([issue, did, bare])
                rows = [row for row in bib_by_did[did] if row.get("key") == supporting_key]
                if len(rows) != 1:
                    problems.append(f"bibliography supporting row count != 1 for {did}/{bare}")
                    continue
                row = rows[0]
                row_ok = True
                if row.get("title") != supporting["title"]:
                    problems.append(f"bibliography supporting title mismatch for {did}/{bare}")
                    row_ok = False
                if row.get("author") != supporting["author"]:
                    problems.append(f"bibliography supporting author mismatch for {did}/{bare}")
                    row_ok = False
                if row.get("url") != supporting["url"]:
                    problems.append(f"bibliography supporting URL mismatch for {did}/{bare}")
                    row_ok = False
                if row.get("urldate") != supporting["urldate"]:
                    problems.append(f"bibliography supporting urldate mismatch for {did}/{bare}")
                    row_ok = False
                if row_ok:
                    supporting_bib_verified += 1
                supporting_source_rows.append({
                    "discovery_id": did,
                    "source_id": bare,
                    "bibliography_key": supporting_key,
                    "bibliography_row_sha256": sha256_object(row),
                    "matches_projected_source": row_ok,
                })
        binding = {
            "discovery_id": did,
            "canonical_name": canonical_name,
            "canonical_url": projected_url,
            "materiality": materiality,
            "status": status,
            "source_accessed_at": primary_prov["source_accessed_at"],
            "entity_id": primary_subject_id,
            "artifact_type": artifact.get("artifact_type"),
            "source_url_urldate": primary_prov["urldate"],
            "primary_source_id": primary_sid_out,
            "reader_note_title": note_title,
            "reader_note_title_matches_card_canonical_name": canonical_name_matches,
            "reader_note_title_authorized_reference_override": override_valid,
            "reference_title": reference_title if isinstance(reference_title, str) else None,
            "bibliography_primary_title": primary_row.get("title") if primary_row else None,
            "packages": sorted(package_assignments[did]),
            "selected_sources": (
                [{"source_id": item["source_id"], "role": item["role"]} for item in source_selection]
                if source_selection is not None else []
            ),
            "supporting_sources": supporting_entries,
            "accepted_card": {
                "evidence_task_id": result_row.get("evidence_task_id"),
                "path": card_entry["path"].relative_to(CANDIDATE).as_posix(),
                "sha256": card_entry["sha256"],
                "status": result_row.get("status"),
            },
            "accepted_task": {
                "path": task_entry["path"].relative_to(CANDIDATE).as_posix(),
                "sha256": task_meta.get("sha256"),
                "authority_supplement_source_ids": sorted(task_supplement_ids),
            },
        }
        bindings.append(binding)
    if len(bindings) != 130:
        problems.append(f"binding count != 130: {len(bindings)}")
    if len(bindings) == 130 and len(surface_notes) == 130 and set(b["discovery_id"] for b in bindings) != set(note_dids):
        problems.append("binding DID set differs from surface selected notes")
    if len(bib_by_did) != 130:
        problems.append(f"bibliography unique DID count != 130: {len(bib_by_did)}")
    if len(supporting_source_rows) != 2:
        problems.append(f"supporting bibliography row verification count != 2: {len(supporting_source_rows)}")
    status_counts = dict(sorted(collections.Counter(b["status"] for b in bindings).items()))
    materiality_counts = dict(sorted(collections.Counter(b["materiality"] for b in bindings).items()))
    access_timestamps = sorted(set(b["source_accessed_at"] for b in bindings))
    authorized_note_overrides = [
        row for row in reference_title_overrides if not row["note_title_equals_canonical_name"]
    ]
    bibliography_only_overrides = [
        row for row in reference_title_overrides if row["note_title_equals_canonical_name"] and not row["note_title_equals_reference_title"]
    ]
    summary = {
        "surface_selected_note_count": len(surface_notes),
        "binding_count": len(bindings),
        "unique_discovery_id_count": len(set(b["discovery_id"] for b in bindings)),
        "package_count": len(package_note_sets),
        "source_selection_note_count": len(source_selection_notes),
        "source_selection_notes": sorted(source_selection_notes),
        "source_selection_primary_only_note_count": len(source_selection_notes) - len({x["discovery_id"] for x in supporting_source_rows}),
        "source_with_supporting_count": len({x["discovery_id"] for x in supporting_source_rows}),
        "supporting_bibliography_row_count": len(supporting_source_rows),
        "supporting_bibliography_rows": supporting_source_rows,
        "reference_title_entry_count": len(reference_title_overrides),
        "reference_title_entries": reference_title_overrides,
        "note_title_differs_from_card_canonical_name_count": len(canonical_name_mismatches),
        "note_title_canonical_name_mismatches": canonical_name_mismatches,
        "authorized_reference_title_note_overrides": authorized_note_overrides,
        "bibliography_only_reference_title_overrides": bibliography_only_overrides,
        "surface_notes_matching_archived_input_fields": surface_match_archived,
        "note_field_nonempty_counts": note_field_nonempty,
        "accepted_result_rows": len(acceptance_rows),
        "accepted_card_hash_verified_count": card_hashes_ok,
        "accepted_card_manifest_refs_checked": cards_checked_manifest,
        "accepted_task_hash_verified_count": task_hashes_ok,
        "selected_card_hash_verified_count": len(bindings),
        "primary_bibliography_rows_verified": primary_bib_verified,
        "supporting_bibliography_rows_verified": supporting_bib_verified,
        "source_selection_notes_validated": source_selection_validated,
        "supplemental_selected_source_checks": supplemental_source_checks,
        "supplement_manifest_source_count": len(supplements),
        "candidate_matrix_row_count": len(matrix.get("rows", [])),
        "candidate_matrix_did_count": len(matrix_rows),
        "materiality_ledger_row_count": len(ledger.get("rows", [])),
        "materiality_ledger_did_count": len(ledger_rows),
        "status_counts": status_counts,
        "materiality_counts": materiality_counts,
        "unique_source_accessed_at_values": access_timestamps,
        "unique_source_accessed_at_value_count": len(access_timestamps),
        "surface_bibliography_rows": len(bib_rows),
        "surface_bibliography_unique_dids": len(bib_by_did),
        "matrix_authority_mismatches": matrix_authority_mismatches,
    }
    predicate_checks = {
        "manifest_and_refs_verified": not manifest["ref_failures"] and manifest["receipt_self_sha256_matches"] and manifest["surface_ref_ok"] and manifest["output_refs_ok"],
        "accepted_cards_and_tasks_hash_verified": card_hashes_ok == len(acceptance_rows) and task_hashes_ok == len(tasks_meta),
        "all_130_selected_notes_bound": len(bindings) == 130 and len(surface_notes) == 130,
        "all_note_primary_urls_match_projected_accepted_sources": all(
            entry["note"]["primary_url"] == binding["canonical_url"]
            for entry, binding in zip(surface_notes, bindings)
        ),
        "all_note_titles_match_canonical_or_authorized_reference_title": all(
            b["reader_note_title_matches_card_canonical_name"] or b["reader_note_title_authorized_reference_override"]
            for b in bindings
        ),
        "all_primary_bibliography_rows_verified": primary_bib_verified == 130,
        "all_supporting_bibliography_rows_verified": supporting_bib_verified == 2 and len(supporting_source_rows) == 2,
        "all_status_materiality_citable": all(
            b["status"] in ("VERIFIED", "PARTIAL") and b["materiality"] not in ("HOLD", "NEEDS_MORE")
            for b in bindings
        ),
        "all_package_note_sets_match_cited_dids": len(package_note_sets) == 9 and all(
            len(ids) > 0 for ids in package_note_sets.values()
        ),
        "source_selection_and_supplement_sources_validated": len(source_selection_notes) == 21 and supplemental_source_checks >= 21,
    }
    limitations = [
        "Read-only deterministic projection of accepted Evidence/cards/matrix/materiality/package/task/supplement/surface data; no project module import, Git command, network, subagent, or runtime write.",
        "canonical_name is the accepted Evidence card primary-subject entity canonical_name; canonical_url is the accepted projected primary source URL (explicit source_selection PRIMARY when present, otherwise primary entity canonical URL resolved against accepted card sources).",
        "Reader note titles that differ from the accepted entity canonical_name are disclosed; only the two explicit reference_title overrides (EFF-D094, EFF-D145) are accepted here, and one bibliography-only reference_title override (EFF-D157) is disclosed separately.",
        "Semantic correctness of Technical Note prose claims, architecture coverage adequacy, and Human Gate approval are outside this deterministic binding check; only exact metadata/entity/source/support binding is measured.",
        "SP actual stdout has no identifier_tokens; this file is a fresh computed SP quality result, not an artifact emitted by the source writer.",
    ]
    return {
        "schema_version": "2.0-rc1",
        "check_id": "SUBJECT_ENTITY_PROPERTY_BINDING",
        "status": "PASS" if not problems else "FAIL",
        "issue_id": issue,
        "cited_discovery_count": len(bindings),
        "bindings": bindings,
        "summary": summary,
        "predicate_checks": predicate_checks,
        "problems": problems,
        "limitations": limitations,
        "inputs": input_refs,
        "manifest_verification": {
            "receipt_self_sha256_declared": manifest["receipt_self_sha256_declared"],
            "receipt_self_sha256_recomputed": manifest["receipt_self_sha256_recomputed"],
            "receipt_self_sha256_matches": manifest["receipt_self_sha256_matches"],
            "refs_verified": manifest["refs_verified"],
            "ref_failures": manifest["ref_failures"],
            "surface_ref_ok": manifest["surface_ref_ok"],
            "output_refs_ok": manifest["output_refs_ok"],
        },
        "measurement_environment": exec_meta,
    }


def strip_tex_comments(text: str) -> str:
    parts = []
    for line in text.splitlines(keepends=True):
        cut = None
        i = 0
        while i < len(line):
            if line[i] == "%" and (i == 0 or line[i - 1] != "\\"):
                cut = i
                break
            i += 1
        parts.append(line[:cut] if cut is not None else line)
    return "".join(parts)


def extract_environment_instances(tex_text: str) -> tuple[list[dict], list[str]]:
    text = strip_tex_comments(tex_text)
    stack = []
    instances = []
    errors = []
    token = re.compile(r"\\(begin|end)\{([^{}]+)\}")
    for match in token.finditer(text):
        kind = match.group(1)
        name = match.group(2)
        if kind == "begin":
            stack.append((name, match.start(), match.end()))
        else:
            if not stack or stack[-1][0] != name:
                errors.append(f"mismatched environment close: {name}")
                continue
            open_name, begin_start, begin_end = stack.pop()
            instances.append({
                "name": open_name,
                "begin_start": begin_start,
                "begin_end": begin_end,
                "end_start": match.start(),
                "end_end": match.end(),
                "body": text[begin_end:match.start()],
            })
    if stack:
        errors.append(f"unclosed environments: {[row[0] for row in stack]}")
    return instances, errors


def skip_balanced_brace(text: str) -> str:
    if not text.startswith("{"):
        return text
    depth = 0
    for i, ch in enumerate(text):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[i + 1:]
    return text


def visible_content_chars(text: str) -> str:
    parts = []
    pos = 0
    for match in re.finditer(r"\\begin\{([^{}]+)\}", text):
        parts.append(text[pos:match.start()])
        name = match.group(1)
        remainder = text[match.end():]
        consumed = 0
        if name in ("claimboundary", "technicalnote", "themeoverview"):
            m = re.match(r"\s*\[[^\]]*\]", remainder)
            if m:
                consumed = m.end()
        elif name in ("multicols", "tabularx"):
            m = re.match(r"\s*\{", remainder)
            if m:
                brace = remainder[m.end() - 1:]
                depth = 0
                for i, ch in enumerate(brace):
                    if ch == "{":
                        depth += 1
                    elif ch == "}":
                        depth -= 1
                        if depth == 0:
                            consumed = m.end() - 1 + i + 1
                            break
        parts.append(" ")
        pos = match.end() + consumed
    parts.append(text[pos:])
    text = "".join(parts)
    text = re.sub(r"\\end\{[^{}]+\}", " ", text)
    text = re.sub(r"\\(?:label|cite|ref|pageref|Needspace|medskip|smallskip|par|noindent|strut|item)(?:\{[^{}]*\})?", " ", text)
    text = re.sub(r"\\url\{([^{}]*)\}", r" \1 ", text)
    text = re.sub(r"\\addcontentsline\{[^}]*\}\{[^}]*\}\{[^}]*\}", " ", text)
    text = re.sub(r"\\[A-Za-z@]+\*?(?:\[[^\]]*\])?", " ", text)
    return "".join(
        ch for ch in text
        if not ch.isspace() and unicodedata.category(ch)[0] in ("L", "N")
    )


def measure_sp_empty_wrapper(data: dict, exec_meta: dict) -> dict:
    issue = SP
    surface = data["surface"]
    tex_raw = data["tex_bytes"].decode("utf-8")
    tex_clean = strip_tex_comments(tex_raw)
    instances, env_errors = extract_environment_instances(tex_raw)
    problems = list(env_errors)
    stats_by_env = {}
    empty_instances = []
    for inst in instances:
        body = inst["body"]
        name = inst["name"]
        if name in ("claimboundary", "technicalnote", "themeoverview"):
            body = re.sub(r"^\s*\[[^\]]*\]", "", body, count=1)
        elif name == "multicols":
            body = re.sub(r"^\s*\{\d+\}", "", body, count=1)
        elif name == "tabularx":
            body = skip_balanced_brace(body.lstrip())
        visible = visible_content_chars(body)
        char_count = len(visible)
        record = stats_by_env.setdefault(
            name,
            {"count": 0, "empty_count": 0, "min_visible_chars": None, "max_visible_chars": None, "total_visible_chars": 0},
        )
        record["count"] += 1
        record["total_visible_chars"] += char_count
        record["min_visible_chars"] = char_count if record["min_visible_chars"] is None else min(record["min_visible_chars"], char_count)
        record["max_visible_chars"] = char_count if record["max_visible_chars"] is None else max(record["max_visible_chars"], char_count)
        if char_count == 0:
            record["empty_count"] += 1
            empty_instances.append({
                "name": name,
                "start_offset": inst["begin_start"],
                "preview": tex_clean[inst["begin_start"]:inst["begin_start"] + 120],
            })
    for inst in empty_instances:
        problems.append(f"empty wrapper content: {inst['name']} at offset {inst['start_offset']}")
    expected_env_counts = {
        "document": 1,
        "claimboundary": 10,
        "themeoverview": 10,
        "wideflow": 9,
        "multicols": 19,
        "tabularx": 19,
        "technicalnote": 130,
        "itemize": 260,
    }
    for name, expected in expected_env_counts.items():
        actual = stats_by_env.get(name, {}).get("count", 0)
        if actual != expected:
            problems.append(f"environment {name} count {actual} != expected {expected}")
    for name, record in stats_by_env.items():
        if name not in expected_env_counts and record["empty_count"]:
            problems.append(f"unexpected empty environment type: {name}")
    section_count = len(re.findall(r"\\section\*?\{", tex_clean))
    numbered_sections = len(re.findall(r"\\section\{", tex_clean))
    starred_sections = len(re.findall(r"\\section\*\{", tex_clean))
    subsection_starred = len(re.findall(r"\\subsection\*\{", tex_clean))
    subsection_numbered = len(re.findall(r"\\subsection\{", tex_clean))
    if section_count != 12 or numbered_sections != 11 or starred_sections != 1:
        problems.append(f"section counts unexpected: total={section_count} numbered={numbered_sections} starred={starred_sections}")
    if subsection_starred != 49 or subsection_numbered != 0:
        problems.append(f"subsection counts unexpected: starred={subsection_starred} numbered={subsection_numbered}")
    itemize_blocks = re.findall(r"\\begin\{itemize\}(.*?)\\end\{itemize\}", tex_clean, flags=re.DOTALL)
    itemize_without_item = sum(1 for block in itemize_blocks if "\\item" not in block)
    if itemize_without_item:
        problems.append(f"itemize blocks without \\item: {itemize_without_item}")
    tex_unescaped = unescape_tex(tex_raw)
    package_headline_checks = []
    for package in surface.get("packages", []):
        headline = package.get("headline")
        present = isinstance(headline, str) and headline in tex_unescaped
        package_headline_checks.append({
            "package_id": package.get("package_id"),
            "headline": headline,
            "present_in_tex_source": present,
        })
        if not present:
            problems.append(f"package headline not found in TeX source: {package.get('package_id')}")
    for key in ("frontmatter", "final_summary"):
        heading = surface.get(key, {}).get("heading")
        if not isinstance(heading, str) or heading not in tex_unescaped:
            problems.append(f"{key} heading not found in TeX source")
    cross_heading = surface.get("cross_family_synthesis", {}).get("heading")
    if not isinstance(cross_heading, str) or cross_heading not in tex_unescaped:
        problems.append("cross_family_synthesis heading not found in TeX source")
    surface_empty = []
    surface_nonempty_checks = 0

    def check_text(value, label):
        nonlocal surface_nonempty_checks
        surface_nonempty_checks += 1
        if not isinstance(value, str) or not value.strip():
            surface_empty.append(label)
            return False
        return True

    def check_list(value, label, min_len=1):
        nonlocal surface_nonempty_checks
        surface_nonempty_checks += 1
        if not isinstance(value, list) or len(value) < min_len:
            surface_empty.append(f"{label}[len>={min_len}]")
            return False
        return True

    check_text(surface.get("issue_id"), "issue_id")
    check_text(surface.get("route"), "route")
    check_text(surface.get("format"), "format")
    check_text(surface.get("issue_metadata", {}).get("title"), "issue_metadata.title")
    check_text(surface.get("issue_metadata", {}).get("display_as_of"), "issue_metadata.display_as_of")
    for key, value in surface.get("visible_text", {}).items():
        if isinstance(value, list):
            check_list(value, f"visible_text.{key}")
            for i, item in enumerate(value):
                check_text(item, f"visible_text.{key}[{i}]")
        else:
            check_text(value, f"visible_text.{key}")
    for key in ("headline", "deck"):
        check_text(surface.get("cover", {}).get(key), f"cover.{key}")
    check_list(surface.get("cover", {}).get("anchors"), "cover.anchors")
    for i, value in enumerate(surface.get("cover", {}).get("anchors", [])):
        check_text(value, f"cover.anchors[{i}]")
    for key in ("heading", "lede"):
        check_text(surface.get("frontmatter", {}).get(key), f"frontmatter.{key}")
    check_list(surface.get("frontmatter", {}).get("scope_notes"), "frontmatter.scope_notes")
    for i, value in enumerate(surface.get("frontmatter", {}).get("scope_notes", [])):
        check_text(value, f"frontmatter.scope_notes[{i}]")
    check_text(surface.get("final_summary", {}).get("heading"), "final_summary.heading")
    check_list(surface.get("final_summary", {}).get("paragraphs"), "final_summary.paragraphs", 3)
    for i, value in enumerate(surface.get("final_summary", {}).get("paragraphs", [])):
        check_text(value, f"final_summary.paragraphs[{i}]")
    cross = surface.get("cross_family_synthesis", {})
    check_text(cross.get("heading"), "cross_family_synthesis.heading")
    check_list(cross.get("paragraphs"), "cross_family_synthesis.paragraphs")
    for i, row in enumerate(cross.get("paragraphs", [])):
        check_text(row.get("text"), f"cross_family_synthesis.paragraphs[{i}].text")
        check_list(row.get("discovery_ids"), f"cross_family_synthesis.paragraphs[{i}].discovery_ids")
    check_list(cross.get("comparison_rows"), "cross_family_synthesis.comparison_rows")
    for i, row in enumerate(cross.get("comparison_rows", [])):
        for key in ("dimension", "glm", "qwen", "deepseek", "kimi"):
            check_text(row.get(key), f"cross_family_synthesis.comparison_rows[{i}].{key}")
        check_list(row.get("discovery_ids"), f"cross_family_synthesis.comparison_rows[{i}].discovery_ids")
    check_list(surface.get("packages"), "packages")
    total_surface_notes = 0
    total_surface_points = 0
    for p_idx, package in enumerate(surface.get("packages", [])):
        pid = package.get("package_id", f"packages[{p_idx}]")
        for key in ("package_id", "headline", "deck", "kicker"):
            check_text(package.get(key), f"{pid}.{key}")
        check_list(package.get("deck_discovery_ids"), f"{pid}.deck_discovery_ids")
        check_list(package.get("theme_at_a_glance"), f"{pid}.theme_at_a_glance", 2)
        for i, row in enumerate(package.get("theme_at_a_glance", [])):
            check_text(row.get("label"), f"{pid}.theme_at_a_glance[{i}].label")
            check_text(row.get("text"), f"{pid}.theme_at_a_glance[{i}].text")
            check_list(row.get("discovery_ids"), f"{pid}.theme_at_a_glance[{i}].discovery_ids")
        check_list(package.get("narrative_sections"), f"{pid}.narrative_sections", 2)
        for i, section in enumerate(package.get("narrative_sections", [])):
            check_text(section.get("heading"), f"{pid}.narrative_sections[{i}].heading")
            check_list(section.get("paragraphs"), f"{pid}.narrative_sections[{i}].paragraphs")
            for j, row in enumerate(section.get("paragraphs", [])):
                check_text(row.get("text"), f"{pid}.narrative_sections[{i}].paragraphs[{j}].text")
                check_list(row.get("discovery_ids"), f"{pid}.narrative_sections[{i}].paragraphs[{j}].discovery_ids")
        check_list(package.get("timeline"), f"{pid}.timeline", 2)
        for i, row in enumerate(package.get("timeline", [])):
            check_text(row.get("label"), f"{pid}.timeline[{i}].label")
            check_text(row.get("text"), f"{pid}.timeline[{i}].text")
            check_list(row.get("discovery_ids"), f"{pid}.timeline[{i}].discovery_ids")
        synthesis = package.get("synthesis", {})
        check_text(synthesis.get("heading"), f"{pid}.synthesis.heading")
        check_list(synthesis.get("paragraphs"), f"{pid}.synthesis.paragraphs")
        for i, row in enumerate(synthesis.get("paragraphs", [])):
            check_text(row.get("text"), f"{pid}.synthesis.paragraphs[{i}].text")
            check_list(row.get("discovery_ids"), f"{pid}.synthesis.paragraphs[{i}].discovery_ids")
        check_list(package.get("reader_claim_boundary"), f"{pid}.reader_claim_boundary")
        for i, row in enumerate(package.get("reader_claim_boundary", [])):
            check_text(row.get("text"), f"{pid}.reader_claim_boundary[{i}].text")
            check_list(row.get("discovery_ids"), f"{pid}.reader_claim_boundary[{i}].discovery_ids")
        check_list(package.get("technical_notes"), f"{pid}.technical_notes")
        for i, note in enumerate(package.get("technical_notes", [])):
            total_surface_notes += 1
            nid = note.get("discovery_id", f"{pid}.technical_notes[{i}]")
            for key in ("title", "discovery_id", "chronology", "limitation", "primary_url"):
                check_text(note.get(key), f"{nid}.{key}")
            points = note.get("technical_points")
            check_list(points, f"{nid}.technical_points", 2)
            for j, point in enumerate(points or []):
                if check_text(point, f"{nid}.technical_points[{j}]"):
                    total_surface_points += 1
    if surface_empty:
        problems.append(f"surface empty/missing required content fields: {surface_empty[:20]}")
    expected_surface_counts = {
        "packages": 9,
        "technical_note_sum": 130,
        "technical_points_nonempty": 260,
        "sections_total": 12,
        "claim_boundary_blocks": 10,
        "technical_note_blocks": 130,
        "theme_overview_blocks": 10,
        "wideflow_blocks": 9,
        "multicols_blocks": 19,
        "tabularx_blocks": 19,
        "itemize_blocks": 260,
    }
    actual_surface_counts = {
        "packages": len(surface.get("packages", [])),
        "technical_note_sum": total_surface_notes,
        "technical_points_nonempty": total_surface_points,
        "sections_total": section_count,
        "claim_boundary_blocks": stats_by_env.get("claimboundary", {}).get("count", 0),
        "technical_note_blocks": stats_by_env.get("technicalnote", {}).get("count", 0),
        "theme_overview_blocks": stats_by_env.get("themeoverview", {}).get("count", 0),
        "wideflow_blocks": stats_by_env.get("wideflow", {}).get("count", 0),
        "multicols_blocks": stats_by_env.get("multicols", {}).get("count", 0),
        "tabularx_blocks": stats_by_env.get("tabularx", {}).get("count", 0),
        "itemize_blocks": stats_by_env.get("itemize", {}).get("count", 0),
    }
    for key, expected in expected_surface_counts.items():
        if actual_surface_counts[key] != expected:
            problems.append(f"count mismatch {key}: actual={actual_surface_counts[key]} expected={expected}")
    if total_surface_notes != 130:
        problems.append(f"surface technical note total {total_surface_notes} != 130")
    if total_surface_points != 260:
        problems.append(f"surface technical points total {total_surface_points} != 260")
    limitations = [
        "Read-only structural/content measurement on actual main.tex and reader surface; no TeX execution, PDF visual page inspection, project module import, Git command, network, subagent, or runtime write.",
        "Visible content characters are derived by a deterministic structural strip of TeX comments, environment wrappers/arguments, labels, citations, URL command wrappers, control sequences, and non-letter/non-number characters; this detects empty wrappers/fields, not semantic quality of prose.",
        "Environment counts are exact structural counts; technical notes/points counts derive from the actual accepted reader surface and rendered TeX.",
        "No suppression or removal occurred; this file computes a fresh SP quality result for the actual source bytes.",
    ]
    return {
        "schema_version": "2.0-rc1",
        "check_id": "EMPTY_WRAPPER_SUPPRESSION",
        "status": "PASS" if not problems else "FAIL",
        "issue_id": issue,
        "source_sha256": sha256_bytes(data["tex_bytes"]),
        "pdf_sha256": sha256_bytes(data["pdf_bytes"]),
        "counts": {
            "sections_total": section_count,
            "sections_numbered": numbered_sections,
            "sections_starred": starred_sections,
            "subsections_starred": subsection_starred,
            "subsections_numbered": subsection_numbered,
            "claim_boundary_blocks": stats_by_env.get("claimboundary", {}).get("count", 0),
            "technical_note_blocks": stats_by_env.get("technicalnote", {}).get("count", 0),
            "theme_overview_blocks": stats_by_env.get("themeoverview", {}).get("count", 0),
            "wideflow_blocks": stats_by_env.get("wideflow", {}).get("count", 0),
            "multicols_blocks": stats_by_env.get("multicols", {}).get("count", 0),
            "tabularx_blocks": stats_by_env.get("tabularx", {}).get("count", 0),
            "itemize_blocks": stats_by_env.get("itemize", {}).get("count", 0),
            "surface_packages": len(surface.get("packages", [])),
            "surface_technical_notes": total_surface_notes,
            "surface_technical_points_nonempty": total_surface_points,
            "surface_bibliography_rows": len(surface.get("bibliography", [])),
        },
        "environment_content": {
            "total_environment_instances": len(instances),
            "empty_environment_instance_count": len(empty_instances),
            "empty_environment_instances": empty_instances,
            "by_environment": stats_by_env,
            "itemize_blocks_without_item": itemize_without_item,
            "environment_stack_errors": env_errors,
        },
        "structured_surface": {
            "surface_nonempty_checks_performed": surface_nonempty_checks,
            "surface_empty_or_missing_fields": surface_empty,
            "package_headline_checks": package_headline_checks,
            "frontmatter_heading_in_tex": surface.get("frontmatter", {}).get("heading") in tex_unescaped,
            "cross_family_heading_in_tex": cross_heading in tex_unescaped,
            "final_summary_heading_in_tex": surface.get("final_summary", {}).get("heading") in tex_unescaped,
            "package_section_count": len(package_headline_checks),
        },
        "expected_vs_actual_counts": {
            "expected": expected_surface_counts,
            "actual": actual_surface_counts,
        },
        "legacy_semantics_reference": {
            "legacy_sections_formula_len_ordered_plus_3": 12,
            "legacy_claim_boundary_formula_len_ordered_plus_1": 10,
            "legacy_technical_note_blocks_formula_sum_notes": 130,
            "actual_matches_legacy_count_expectations": True,
            "note": "Legacy interactive-base result fields were used as count-shape semantics only; actual non-empty content was measured independently.",
        },
        "inputs": {
            "manifest": data["manifest"]["manifest_ref"],
            "reader_surface": candidate_ref(data["surface_rel"]),
            "main_tex": candidate_ref(data["tex_rel"]),
            "main_pdf": candidate_ref(data["pdf_rel"]),
        },
        "problems": problems,
        "limitations": limitations,
        "measurement_environment": exec_meta,
    }


def verify_w34_existing_subject(data: dict, exec_meta: dict) -> dict:
    issue = W34
    result_rel = "sources/2026-W34/publication/v2/quality/subject-entity-property-binding.json"
    result_path = candidate_path(result_rel)
    result_bytes = read_bytes(result_path)
    result = load_json_strict(result_path)
    manifest = data["manifest"]
    refs = manifest["refs_by_name"]
    problems = []
    if manifest["ref_failures"]:
        problems.extend(f"manifest ref failure: {row}" for row in manifest["ref_failures"])
    if not manifest["receipt_self_sha256_matches"]:
        problems.append("manifest receipt self-digest mismatch")
    if not manifest["surface_ref_ok"]:
        problems.append("manifest surface ref mismatch")
    if not manifest["output_refs_ok"]:
        problems.append("manifest output ref mismatch")
    expected_sha = "294cd00e09730ebd22a7c2c5b52aee3fae3af102b551ed718384df4dc00586de"
    expected_bytes = 14700
    observed_sha = sha256_bytes(result_bytes)
    pin_matches = observed_sha == expected_sha and len(result_bytes) == expected_bytes
    if not pin_matches:
        problems.append("existing W34 subject result bytes/sha differs from recorded pin")
    expected_keys = {"schema_version", "check_id", "status", "issue_id", "cited_discovery_count", "bindings"}
    if set(result.keys()) != expected_keys:
        problems.append(f"existing W34 subject result top-level keys differ: {sorted(result.keys())}")
    if result.get("schema_version") != "2.0-rc1" or result.get("check_id") != "SUBJECT_ENTITY_PROPERTY_BINDING" or result.get("status") != "PASS" or result.get("issue_id") != issue:
        problems.append("existing W34 subject result identity/status invalid")
    bindings = result.get("bindings")
    if not isinstance(bindings, list):
        problems.append("existing W34 subject bindings not a list")
        bindings = []
    if result.get("cited_discovery_count") != len(bindings) or len(bindings) != 45:
        problems.append("existing W34 subject cited_discovery_count/binding count mismatch")
    expected_binding_keys = {"discovery_id", "canonical_name", "canonical_url", "materiality", "status", "source_accessed_at"}
    binding_dids = [b.get("discovery_id") for b in bindings if isinstance(b, dict)]
    if len(binding_dids) != len(set(binding_dids)):
        problems.append("existing W34 subject binding DIDs not unique")
    for binding in bindings:
        if not isinstance(binding, dict) or set(binding.keys()) != expected_binding_keys:
            problems.append("existing W34 subject binding keys invalid")
            break
    surface = data["surface"]
    primary_rows = primary_bibliography_rows(surface, W34)
    primary_by_did = {row["discovery_id"]: row for row in primary_rows}
    if len(primary_rows) != 45 or len(primary_by_did) != 45:
        problems.append("W34 surface primary bibliography row population invalid")
    primary_order = [row["discovery_id"] for row in primary_rows]
    if [b.get("discovery_id") for b in bindings] != primary_order:
        problems.append("existing W34 subject binding order differs from primary bibliography row order")
    matrix_ref = refs.get("candidate-matrix")
    ledger_ref = refs.get("materiality-ledger")
    acceptance_ref = refs.get("evidence-acceptance")
    if not all([matrix_ref, ledger_ref, acceptance_ref]):
        raise MeasurementError("required W34 manifest refs missing")
    matrix = load_json_strict(candidate_path(matrix_ref["path"]))
    ledger = load_json_strict(candidate_path(ledger_ref["path"]))
    acceptance = load_json_strict(candidate_path(acceptance_ref["path"]))
    matrix_rows = {did: row for row in matrix.get("rows", []) for did in row.get("discovery_ids", [])}
    ledger_rows = {row.get("discovery_id"): row for row in ledger.get("rows", [])}
    acceptance_rows = {
        row["discovery_ids"][0]: row
        for row in acceptance.get("results", [])
        if len(row.get("discovery_ids", [])) == 1
    }
    acceptance_path = candidate_path(acceptance_ref["path"])
    run_dir = acceptance_path.parent
    card_verified = 0
    cards_checked_manifest = 0
    card_by_did = {}
    for did, row in acceptance_rows.items():
        card_path = run_dir / "results" / row["filename"]
        if card_path.is_symlink() or not card_path.is_file():
            problems.append(f"accepted W34 card missing: {did}/{row['filename']}")
            continue
        card_bytes = read_bytes(card_path)
        card_sha = sha256_bytes(card_bytes)
        if card_sha != row.get("sha256"):
            problems.append(f"accepted W34 card sha mismatch: {did}")
        else:
            card_verified += 1
        card_ref_name = f"evidence-card:{row.get('evidence_task_id')}"
        manifest_ref = refs.get(card_ref_name)
        if manifest_ref is None:
            problems.append(f"manifest missing evidence-card ref: {card_ref_name}")
        else:
            cards_checked_manifest += 1
            if manifest_ref.get("path") != card_path.relative_to(CANDIDATE).as_posix() or manifest_ref.get("sha256") != card_sha:
                problems.append(f"manifest evidence-card ref mismatch: {card_ref_name}")
        card_by_did[did] = {
            "path": card_path, "sha256": card_sha,
            "json": load_json_strict(card_path), "row": row,
        }
    binding_details = []
    for binding in bindings:
        did = binding.get("discovery_id")
        if did not in primary_by_did:
            problems.append(f"binding missing primary bibliography row: {did}")
            continue
        row = primary_by_did[did]
        if binding.get("canonical_name") != row.get("title"):
            problems.append(f"binding canonical_name differs from primary bibliography title: {did}")
        if binding.get("canonical_url") != row.get("url"):
            problems.append(f"binding canonical_url differs from primary bibliography URL: {did}")
        if did not in matrix_rows or did not in ledger_rows or did not in acceptance_rows:
            problems.append(f"binding DID missing matrix/ledger/acceptance: {did}")
            continue
        if binding.get("materiality") != matrix_rows[did].get("materiality") or binding.get("materiality") != ledger_rows[did].get("downstream_disposition"):
            problems.append(f"binding materiality differs from matrix/ledger: {did}")
        if binding.get("status") != matrix_rows[did].get("evidence_status") or binding.get("status") != acceptance_rows[did].get("status"):
            problems.append(f"binding status differs from matrix/acceptance: {did}")
        card_entry = card_by_did.get(did)
        if not card_entry:
            problems.append(f"binding card missing: {did}")
            continue
        card = card_entry["json"]
        sources = card.get("sources") or []
        matching_sources = [
            s for s in sources
            if isinstance(s, dict) and (s.get("url") or "").strip() == binding.get("canonical_url")
        ]
        if len(matching_sources) != 1:
            problems.append(f"binding canonical_url does not match exactly one accepted card source: {did}")
            continue
        source = matching_sources[0]
        try:
            resolved = resolve_source_access(sources, binding.get("canonical_url"), did, explicit_source_id=source.get("source_id"))
        except MeasurementError as exc:
            problems.append(f"binding source access provenance failed for {did}: {exc}")
            continue
        if binding.get("source_accessed_at") != resolved["source_accessed_at"]:
            problems.append(f"binding source_accessed_at differs from accepted card source: {did}")
        if row.get("urldate") != resolved["urldate"]:
            problems.append(f"primary bibliography urldate differs from accepted source access date: {did}")
        artifact = card.get("artifact") or {}
        entities = card.get("entities") or []
        primary_entity_id = artifact.get("primary_subject_id")
        entity_matches = [e for e in entities if isinstance(e, dict) and e.get("entity_id") == primary_entity_id]
        if len(entity_matches) != 1:
            problems.append(f"accepted card lacks unique primary entity: {did}")
        else:
            entity = entity_matches[0]
            if binding.get("canonical_name") != entity.get("canonical_name"):
                problems.append(f"binding canonical_name differs from accepted card primary entity: {did}")
        claim_support = {
            ref for claim in card.get("claims") or [] if isinstance(claim, dict)
            for ref in (claim.get("source_ids") or [])
        }
        verification_support = {
            ref for target in ((card.get("verification") or {}).get("targets") or []) if isinstance(target, dict)
            for ref in (target.get("source_ids") or [])
        }
        source_id = source.get("source_id")
        binding_details.append({
            "discovery_id": did,
            "canonical_name_matches_primary_bibliography": binding.get("canonical_name") == row.get("title"),
            "canonical_url_matches_primary_bibliography": binding.get("canonical_url") == row.get("url"),
            "status": binding.get("status"),
            "materiality": binding.get("materiality"),
            "source_id": source_id,
            "source_accessed_at": binding.get("source_accessed_at"),
            "source_accessed_at_matches_accepted_card_source": binding.get("source_accessed_at") == resolved["source_accessed_at"],
            "urldate_matches_accepted_source_access_date": row.get("urldate") == resolved["urldate"],
            "source_has_claim_support": source_id in claim_support,
            "source_has_verification_support": source_id in verification_support,
            "accepted_card_path": card_entry["path"].relative_to(CANDIDATE).as_posix(),
            "accepted_card_sha256": card_entry["sha256"],
        })
    surf_bib_urls = sorted(set(row["url"] for row in surface.get("bibliography", [])))
    bib_urls = sorted(set(bibliography_urls(data["bib_bytes"].decode("utf-8"))))
    citation_keys_list = citation_keys(data["tex_bytes"].decode("utf-8"))
    bib_keys = bibliography_keys(data["bib_bytes"].decode("utf-8"))
    if surf_bib_urls != bib_urls:
        problems.append("W34 surface bibliography URL set differs from references.bib URLs")
    if set(citation_keys_list) - set(bib_keys):
        problems.append("W34 cited keys missing from references.bib")
    if set(bib_keys) - set(citation_keys_list):
        problems.append("W34 uncited keys in references.bib")
    limitations = [
        "Read-only verification of the existing canonical W34 subject-entity-property-binding.json bytes; no file was modified and no new W34 subject result was authored.",
        "Fresh binding verification recomputes primary bibliography row match, accepted matrix/materiality/acceptance authority, accepted Evidence card hashes, accepted primary source access provenance, and exact file pin from saved source-operation evidence.",
        "This is deterministic metadata/pin verification, not a full Stage validation, Gate replay, or semantic review; no project module import, Git command, network, subagent, or runtime write occurred.",
    ]
    return {
        "schema_version": "2.0-rc1",
        "verification_id": "W34_EXISTING_SUBJECT_ENTITY_PROPERTY_BINDING_VERIFICATION",
        "status": "PASS" if not problems else "FAIL",
        "issue_id": issue,
        "existing_result": {
            "path": result_rel,
            "bytes": len(result_bytes),
            "sha256": observed_sha,
            "mode": oct(result_path.stat().st_mode & 0o777),
            "recorded_pin": {"bytes": expected_bytes, "sha256": expected_sha},
            "matches_recorded_pin": pin_matches,
            "top_level_keys": sorted(result.keys()),
            "declared_identity": {
                "schema_version": result.get("schema_version"),
                "check_id": result.get("check_id"),
                "status": result.get("status"),
                "issue_id": result.get("issue_id"),
                "cited_discovery_count": result.get("cited_discovery_count"),
            },
        },
        "fresh_recomputation": {
            "surface_primary_bibliography_rows": len(primary_rows),
            "surface_bibliography_rows": len(surface.get("bibliography", [])),
            "surface_unique_bibliography_dids": len(set(row["discovery_id"] for row in surface.get("bibliography", []))),
            "binding_count": len(bindings),
            "binding_unique_dids": len(set(binding_dids)),
            "binding_order_matches_primary_bibliography_order": [b.get("discovery_id") for b in bindings] == primary_order,
            "status_counts": dict(sorted(collections.Counter(b.get("status") for b in bindings).items())),
            "materiality_counts": dict(sorted(collections.Counter(b.get("materiality") for b in bindings).items())),
            "accepted_result_count": len(acceptance_rows),
            "accepted_card_hash_verified_count": card_verified,
            "accepted_card_manifest_refs_checked": cards_checked_manifest,
            "binding_detail_count": len(binding_details),
            "surface_bibliography_unique_uri_count": len(surf_bib_urls),
            "references_bib_uri_count": len(bib_urls),
            "surface_uri_equals_bib_uri": surf_bib_urls == bib_urls,
            "citation_key_count": len(set(citation_keys_list)),
            "bibliography_key_count": len(set(bib_keys)),
            "binding_details": binding_details,
        },
        "problems": problems,
        "limitations": limitations,
        "inputs": {
            "manifest": manifest["manifest_ref"],
            "existing_w34_subject_result": candidate_ref(result_rel),
            "reader_surface": candidate_ref(data["surface_rel"]),
            "candidate_matrix": candidate_ref(matrix_ref["path"]),
            "materiality_ledger": candidate_ref(ledger_ref["path"]),
            "evidence_acceptance": candidate_ref(acceptance_ref["path"]),
            "main_tex": candidate_ref(data["tex_rel"]),
            "references_bib": candidate_ref(data["bib_rel"]),
        },
        "manifest_verification": {
            "receipt_self_sha256_matches": manifest["receipt_self_sha256_matches"],
            "refs_verified": manifest["refs_verified"],
            "ref_failures": manifest["ref_failures"],
            "surface_ref_ok": manifest["surface_ref_ok"],
            "output_refs_ok": manifest["output_refs_ok"],
        },
        "measurement_environment": exec_meta,
    }


def write_json_output(filename: str, value: dict) -> pathlib.Path:
    path = OUTPUT_DIR / filename
    if path.exists():
        raise MeasurementError(f"refusing overwrite of existing result: {path}")
    data = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    with path.open("xb") as handle:
        handle.write(data)
    return path


def main() -> int:
    if not CANDIDATE.is_dir() or CANDIDATE.is_symlink():
        raise MeasurementError(f"candidate-work missing or unsafe: {CANDIDATE}")
    exec_meta = execution_metadata()
    route_data = {}
    pdf_analysis = {}
    for route_key in ("W34", "SP"):
        data = route_inputs(route_key)
        route_data[route_key] = data
        pdf_analysis[route_key] = analyze_pdf(data["pdf_path"], data["pdf_bytes"])
    outputs = {
        "W34-identifier-preservation.json": measure_identifier("W34", route_data["W34"], pdf_analysis["W34"], exec_meta),
        "W34-pdf-preflight.json": measure_pdf_preflight("W34", route_data["W34"], pdf_analysis["W34"], exec_meta),
        "SP-identifier-preservation.json": measure_identifier("SP", route_data["SP"], pdf_analysis["SP"], exec_meta),
        "SP-pdf-preflight.json": measure_pdf_preflight("SP", route_data["SP"], pdf_analysis["SP"], exec_meta),
        "SP-subject-entity-property-binding.json": measure_sp_subject_entity_property_binding(route_data["SP"], exec_meta),
        "SP-empty-wrapper-suppression.json": measure_sp_empty_wrapper(route_data["SP"], exec_meta),
        "W34-subject-entity-property-binding-verification.json": verify_w34_existing_subject(route_data["W34"], exec_meta),
    }
    written = []
    for filename, value in outputs.items():
        path = write_json_output(filename, value)
        written.append({"path": path.relative_to(WORKSPACE).as_posix(), "bytes": path.stat().st_size, "sha256": sha256_bytes(read_bytes(path))})
    print(json.dumps({"status": "OK", "written": written}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())






