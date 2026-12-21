#!/usr/bin/env python3
"""Copy ALL relevant /tmp/opencode/newruntime verification evidence to NEW packet byte-exact, no GitDB/giant fixtures."""
import pathlib, shutil, os, sys, hashlib, json, datetime
TAG_PACKET="20261214T135037Z"
BASE_TMP=pathlib.Path("/tmp/opencode/newruntime")
PACKET=pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey/notes/rephase-1-draft-basis-scaling-repair-20261206")/f"verification-final-{TAG_PACKET}"
def sha_file(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(65536), b""): h.update(c)
    return h.hexdigest()
def fail(m):
    print(f"STOP: {m}", file=sys.stderr); sys.exit(1)
if PACKET.exists():
    fail(f"packet exists {PACKET}")
# parent verified via earlier ls, create
PACKET.mkdir(parents=True, exist_ok=False)
EVID=PACKET/"evidence"
EVID.mkdir(parents=True, exist_ok=False)
# collect relevant files: all under BASE_TMP excluding candidate-work and .git parts
src_files=[]
for dirpath, dirnames, filenames in os.walk(BASE_TMP):
    # prune candidate-work and .git to avoid giant fixtures/DB
    # dirnames modification affects walk
    if "candidate-work" in dirnames:
        dirnames.remove("candidate-work")
    if ".git" in dirnames:
        dirnames.remove(".git")
    # also prune verify-* candidate-work? Already pruned via candidate-work name? verify-parent-... contains candidate-work subdir, which we pruned when walking? Actually walk goes BASE_TMP -> verify-parent-... -> candidate-work. When at verify-parent-..., dirnames includes candidate-work, we remove it, so we won't descend. Good.
    # For safety, skip any path containing candidate-work or .git
    for fn in filenames:
        s=pathlib.Path(dirpath)/fn
        # skip __pycache__ and *.pyc
        if "__pycache__" in s.parts or s.suffix==".pyc":
            continue
        # skip packet script itself? No, include scripts (*.py) as relevant
        src_files.append(s)
# sort for determinism
src_files=sorted(src_files)
print(f"relevant files (excl candidate-work/.git): {len(src_files)}", flush=True)
mapping=[]
for s in src_files:
    rel=s.relative_to(BASE_TMP)
    d=EVID/rel
    d.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(s,d)
    # preserve mode? Use copyfile then chmod to src mode
    try:
        os.chmod(d, s.stat().st_mode & 0o777)
    except: pass
    h=sha_file(s)
    hd=sha_file(d)
    if h!=hd:
        fail(f"copy mismatch {s}")
    mapping.append({"src_tmp":str(s),"packet_rel":str(pathlib.Path("evidence")/rel),"sha256":h,"bytes":s.stat().st_size})
print(f"copied {len(mapping)} files byte-exact", flush=True)
# write mapping
(PACKET/"file-mapping.json").write_text(json.dumps({"packet":f"verification-final-{TAG_PACKET}","src_base":str(BASE_TMP),"count":len(mapping),"files":mapping},indent=1,sort_keys=True),encoding="utf-8")
# write mapping sha
map_sha=sha_file(PACKET/"file-mapping.json")
(PACKET/"file-mapping.sha256").write_text(f"{map_sha}  file-mapping.json\n",encoding="utf-8")
print(f"mapping sha {map_sha}",flush=True)
# write README with scope, §11 decision, outcomes, gaps (no reconstruct Git authority)
readme=f"""# Verification final — §11 narrow diagnostic disposition (docs-only evidence, no product change)

Root §11 (astra-repair-resolution.md §§133-141) controls. This packet preserves actual /tmp/opencode/newruntime verification evidence byte-exact (no GitDB/giant fixtures), preserves tmp originals, no lost raw/regenerated transcripts.

## Scope authorized
- NEW test-only evidence version updating exact regex to actual `canonical evidence accepted object`, keep `ValueError` + intended integrity predicate (not any exception). Shipping 4daf unchanged. No product/source changes.
- Final 5 adapted methods ONCE with existing fixture-HEAD adaptation. Do NOT claim original 13 single PASS.
- Parent 776 source under DB HEAD 4daf is PARENT-SOURCE only, not exact-parent-HEAD operational control. Not silently fixed/rerun decorative.
- Weekly + Longform Layer-B CURRENT retain exact api/proof/helper/4pin/closure scope, no High-U/PDF claim. Missing TeX is not install permission (no install).
- Real W34 running parallel — do NOT global-certify real copy unchanged. Original runtime/SP14/read materials read-only.

## Prior violation quarantine
- Prior corrective verifier reconstruct Git/HEAD investigation is violation; not repeated here, not used as authority, no minimal/no-body justification.
- Preserve all failed fixture/toolchain attempts + local retries in evidence (180001Z setup fail partial, 180002Z renewal_id uppercase fail, 180003Z toolchain missing fail, first 5-testonly 1error+1fail, retry 4pass1fail). No retroauthorize.

## Actual batches (numeric, from raw)
- Original affected batch (saved raw in prior packet `verify-20261213T173000Z`, preserved, not recopied as GitDB): 13 methods, 8 outright OK, 5 failing producing 7 ERROR entries via subTests (direct 1, derived 2 subTests, cross 1, weekly_thematic 2 subTests, synthesis 1). All 7 `implementation commit differs` (implsha4 vs fixture Git SHA).
- Parent-source control NEW (`parent-control-20261213T180001Z` in evidence): 5 methods, `Ran 5 tests FAILED errors=7`, same cause. Qualifies inherited deficiency; labelled PARENT-SOURCE only (DB HEAD still 4daf, working 776 parent bytes via blob).
- Current 8 NEW (`affected-8-current-20261213T180001Z`): `Ran 8 tests OK`, pre/post 777/777, binding from CURRENT_WORK.
- Test-only adaptation (fixture-HEAD shadowing, exact diffs in evidence): after fix, first run `Ran 5 FAILED failures=1 errors=1` (missed cross call-site + message mismatch, preserved), retry after missed-site fix `Ran 5 FAILED failures=1` (4 pass, 1 regex FAIL, preserved).
- Final 5 NEW (`final-5-20261214T134915Z`): `Ran 5 tests OK` (exit 0, wall 8.347s, unittest 7.977s), 0 errors/failures, includes derived 2 subTests + weekly_thematic 2 subTests passing. Pre/post product 4 unchanged (frozen 4daf), test 4 unchanged by run, binding from `testonly-final-.../candidate-work`.
- Do NOT sum old8/new5 as 13 single PASS.

## CURRENT bounded metadata (Layer-B, not High-U/PDF)
- Weekly prior CURRENT (`verify-20261213T173000Z/current-weekly`, preserved in prior packet): positive `CURRENT_PROOF_VALID` route `WEEKLY_GENERATED_V2`, closure 70 G76, control-root stage drift refusal → restore positive, 10s wall, registry runner control-root-only / drafting_v2 closure-ROW / base closure-ROW / stage control-root-only. Retains own scope.
- Longform NEW (`longform-current-20261213T180004Z` in evidence): positive `CURRENT_PROOF_VALID` route `LONGFORM_GENERATED_V1`, closure_len actual 70 family G76 (computed via `_expected_receipt_closure`, not Weekly guess), fixture `5c9a767e…` SP001/lf-boot-1 synthetic labelled NEW epoch commit, 4 pins match 4daf, loaded from fixture work (`survey_versioned_renewal_source_v2/history/v2/production_v2` from fixture), proof via longform renderers (`canonical_reader_bytes`/`render_main`/`render_bib`) + real trio/old refs + real closure (not weekly-only `_full_valid_proof`), `rerender equality True`, SAME proof stage control-root-only drift `BASIS_CURRENT_TOOL_DRIFT: dirty working tree on control roots` → restore positive, wall 7s, no reseal. High-U `prepare_renewal` not used (missing local texlive `/tmp/opencode/jgas-texlive…/lualatex`, preserved fails in `longform-current-...180002Z/180003Z`, no install per §11).

## Capture gaps / exactly available vs missing (qualified, no reconstruction)
- Available in evidence: all /tmp scripts (.py), raw stdout/stderr/exit/argv/cwd/env/pid/utc/wall, selected-methods, pins, bindings, diffs, registry/closure/loaded-files, finalize/verify/rerender/drift/restore JSONs, data basis/proof JSONs (small). See `file-mapping.json` ({len(mapping)} files, byte-exact SHA).
- Missing / not captured (qualified, not reconstructed): live console beyond saved stdout/stderr, full unittest --durations, per-subTest timing, fixture DB objects (excluded per no-Giant rule; fixture HEADs recorded, not DB), candidate-work trees + .git DBs (excluded; pins + trees recorded), real-continuation writer raw (parallel, out of scope), full777 fixture-runtime cert (only 4 pins checked per §11).
- No lost raw: tmp originals preserved; packet copies byte-exact (mapping SHA {map_sha[:12]}…).

## Independent review entry
- Qualify controls (parent-source limitation), final test-only batch (ValueError + `canonical evidence accepted object` predicate, not any-exception), and complete 146/777 applied source proof (separate `source-packaging/final-...` packet, not re-certified here).
- Shipping source remains 4daf; do not alter product to hide diagnostic wording.
- Tools: apply_patch preferred but unavailable in this env → used python copy/edit scripts in /tmp/opencode only (disclosed fallback). No subagents/network/install/reconstructGit/real writers. Any unexpected new error must STOP to root (final run had none beyond expected OK).
"""
(PACKET/"README.md").write_text(readme,encoding="utf-8")
print(f"packet {PACKET} ready",flush=True)
