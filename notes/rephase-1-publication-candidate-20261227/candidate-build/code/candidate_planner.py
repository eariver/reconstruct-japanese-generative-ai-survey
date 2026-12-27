#!/usr/bin/env python3
"""Compact planner and DATA preflight for publication-candidate build.

Read-only stdlib preparation only: no project imports/execution, no Git
commands, no markers/children/writers. Pure helper blocks are loaded only from
the pinned prior-evidence planner source via AST selection.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import pathlib
import resource
import stat
import subprocess
import sys
import time

WS = pathlib.Path("/home/eariver/git/reconstruct-japanese-generative-ai-survey")
PACKET = WS / "notes/rephase-1-publication-candidate-20261227"
INITIAL = PACKET / "candidate-build"
CODE_DIR = INITIAL / "code"
PLANNER_SCRIPT = pathlib.Path(__file__).resolve()
SUPERVISOR_SCRIPT = CODE_DIR / "candidate_supervisor.py"
ADAPTER_SCRIPT = CODE_DIR / "candidate_adapter.py"
PLAN_PATH = INITIAL / "plan.json"
DATA_PATH = INITIAL / "data-preflight-candidate-build.json"
COPY = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
OLD_VALIDATION = WS / "notes/rephase-1-reader-validation-20261226"
OLD_PLANNER = WS / "notes/rephase-1-reader-layout-20261226/source-operation/code/source_planner.py"
OLD_PLANNER_PIN = (63180, "db066d75e66e282d4b8d6f9e91ca5c3ff2ec938c6ec954bf90fd8fcf0c543ba9")
OLD_SUPERVISOR = WS / "notes/rephase-1-reader-layout-20261226/source-operation/code/source_supervisor.py"
OLD_SUPERVISOR_PIN = (53467, "3ec11f40b9cfeea8ff11c459ae4e083226c44a1e454e3b6a62dcabbdcdc86b17")
WEEKLY02 = WS / "notes/rephase-1-reader-layout-20261226/weekly-02/code/weekly_supervisor.py"
WEEKLY02_PIN = (18824, "9719fb8b476ae52d1960d2b1b6b06b95deaea7d8b23f82df646a9d9493e458c6")
PLAN_SCHEMA = "rephase-1-publication-candidate-candidate-build-v1"
CONFIRM_SCHEMA = "rephase-1-publication-candidate-candidate-build-confirmation-v1"
DATA_SCHEMA = "rephase-1-publication-candidate-candidate-build-data-preflight-v1"
RUN_SCHEMA = "rephase-1-publication-candidate-candidate-build-run-v1"
OPERATION = "run-candidate-build-01"
SCOPE = "SP_CANDIDATE_STAGE_VALIDATION_THEN_W34_CANDIDATE_STAGE_VALIDATION"
RUN_DIR_NAME = "run-candidate-build-01"
RUN_DIR_PARENT = INITIAL
SCRATCH_PATH = "/tmp/opencode/publication-candidate-build-01"
PYTHONUSERBASE = "/home/eariver/.local"
HEAD = "acde3d9f874bfe7e38babbbf38279c9b3049dcb8"
SHALLOW = "774dd39a951c9ac3818e83dfffd4c7666efb0a20"
EXPECTED_COMMIT_SHA = HEAD

BASE_WT = {
    "files": 12404, "dirs": 283, "total_bytes": 353266743,
    "inventory_sha256": "963c649ab1e5d18be35d55ee3388da643038688d3a215b1802fe29043f73e27c",
    "content_digest": "74b1d147351aa88b6bbc684311b67af1670af016983cc7ed105b7c4428011cb9",
    "dirs_digest": "28bc5bd205295e2fe0671d3de8bf522d36e015dfbdff94ec08915a12f7f6ac35",
    "nodes_meta_digest": "729371bca69002efd487170d6aad65077356d795024e9298a19cec1c747e1706",
}
BASE_GIT = {
    "files": 3909, "dirs": 279, "total_bytes": 84156384,
    "inventory_sha256": "1ee968847d2db0d0f4d6453779cae1144bfe0946775747e163ca9336b9e0b3bf",
    "content_digest": "e117c2ac07a2327cb81d345fb447382bba0edaa1abd250bc9ef4e237d0e5b162",
    "dirs_digest": "79eedc342b380c9aaf55a4f9b5f13ee9d596cc0ed9553b2e52f9d517cbca8933",
    "nodes_meta_digest": "39a571263cc18e43e4312f151fde8c4cd56d4b58f92abc73416fe297f710491d",
    "index_sha256": "7ecf629611a7bc27ae9d7e6a282b0930fc85382328e33daf5a83e8ea40edd54a",
    "index_bytes": 2658670, "index_mode": "0o664",
}
SOURCE_PINS = {
    "scripts/survey_publication_v2.py": (155658, "705bcee32557a634c229acbbb58c42d8b34babd90d331f442c158ed59a67482d", "0o664"),
    "scripts/survey_stage_validation_v2.py": (113110, "cd0fa5c8a6a0cf590fe01ce5e067936effef0a995241c5dedb8fd4229bf06c3c", "0o664"),
    "scripts/survey_production_v2.py": (58572, "cdc6474b3c46e42ba51559562f925a320f2b64aeefaa866602e218d7fc9052ce", "0o664"),
    "scripts/survey_reader_publication_v2.py": (51361, "2713eec45e55e6126ef8642d0890beacc2fcf56f36831b165f5143ea0212aabc", "0o664"),
    "scripts/survey_quality_v2.py": (14422, "9492deb010e0273a9b0c5b470b79de6f5fe2b906e4504bdcb67f7bf0add544b5", "0o664"),
    "scripts/survey_schema_v2.py": (12381, "fb246e5187436860db6c43026d7fa92cce12326b62facb5ba556f642fba30153", "0o664"),
    "scripts/survey_research_authority_v2.py": (309483, "fd788b7444e5c38988d9946eec2542e35c5b9671e1bfaf9cddac5420120e5bf1", "0o664"),
    "config/survey-production-v2.json": (19097, "95fe3c283f54b356c02ebcb4964eea02282c239c93d7c7e748f28001fb4d8dc8", "0o664"),
    "schemas/publication-candidate-v2.schema.json": (3301, "a3fe0bc8dc21f79668e7017914f1e14b8933e1fb1cd7826c3a6515e01b42ed59", "0o664"),
}
CLAUSE = {
    "pipeline_contract_version": "2.0-rc1",
    "pipeline_contract_sha256": "3adfbda22131eac4017ef867aef2ebb2f346f884731c4ea8343e9062392eabd5",
    "quality_contract_version": "2.0-rc1",
    "quality_contract_sha256": "b5b955d524fb438c0f1b2c9490bea1da2083e79028d67a55ca424bbfc20f2958",
}
ROUTES = {
    "SP-efficient-llm-2026": {
        "short": "SP", "research_profile": "THEMATIC", "publication_profile": "LONGFORM_SPECIAL",
        "page_count": 65, "source_root": "sources/SP-efficient-llm-2026", "survey_root": "surveys/special/efficient-llm-2026",
        "state_rel": "sources/SP-efficient-llm-2026/production-state.json",
        "state_pin": (5992, "a3c06fe2262f12a095a9f818b39fec846b99e376757b58ba5b11bf191390d63f", "0o664"),
        "state_pre_sha": "6f4324f08adafa9003762d7fd67892357c272b07a16c7734271042afc50f6bed",
        "profile_rel": "sources/SP-efficient-llm-2026/production-profile.json",
        "profile_pin": (13748, "aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45", "0o664"),
        "checkpoint_rel": "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/DRAFT_COMPLETE.json",
        "checkpoint_pin": (3865, "ca2fcb24be66ad65077356e609d8f013089ec3f3793c9f45a9c4772d5e9601ea", "0o664"),
        "checkpoint_recorded_at": "2026-12-26T18:41:50Z",
        "old_report_rel": "sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-post-build-v2-SP.json",
        "old_report_pin": (2782, "6cbdf56e3ee9b8caa44bc4dae90a6d5ccf01f3bbedf0539bc2e18d0d96588b5b", "0o664"),
        "old_report_recorded_at": "2026-12-26T17:55:57Z",
        "pre_tex_review_rel": "sources/SP-efficient-llm-2026/publication/v2/reader-surface-semantic-review-v2.json",
        "pre_tex_review_pin": (24467, "b4e26a0e70e93428a9625c3b47c9006fd6e7936f2ec4c1ae339edd6e289176f1", "0o664"),
        "pre_tex_surface_rel": "sources/SP-efficient-llm-2026/publication/v2/reader-surface-input-v2.json",
        "pre_tex_surface_pin": (256796, "28b3b802fea2ec667835d1c08979b22f50256bfd654170ea4065bd1bada58411", "0o644"),
        "receipt_rel": "sources/SP-efficient-llm-2026/publication/v2/validated-source-manifest.json",
        "receipt_pin": (83597, "e3980a5a3a7ea234ab61dbc48da58faa9d8a05e858f460c6062035c800f8ee40", "0o644"),
        "architecture_rel": "sources/SP-efficient-llm-2026/architecture-v2.json",
        "architecture_pin": (33219, "4af84ab37d60145407adf393a519077aeb5debaea33f0f8305fda636a858396c", "0o664"),
        "approval_rel": "sources/SP-efficient-llm-2026/gates/architecture-approval.json",
        "approval_pin": (700, "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54", "0o664"),
        "review_index_rel": "sources/SP-efficient-llm-2026/gates/review-index.json",
        "review_index_pin": (388, "03d06ca184cd944f75bea1f4bb90ba7f944ea9881512d767bf06dec7e6867938", "0o664"),
        "arch_review_rel": "sources/SP-efficient-llm-2026/gates/reviews/architecture-r1.json",
        "arch_review_pin": (1605, "fc842409cc96bf15a473584d82db751bbdbc4a44aa26ea3193783e37951bb035", "0o664"),
        "arch_review_approval_rel": "sources/SP-efficient-llm-2026/gates/reviews/approvals/architecture-r1.json",
        "arch_review_approval_pin": (700, "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54", "0o664"),
        "candidate_rel": "sources/SP-efficient-llm-2026/publication/v2/publication-candidate-v2.json",
        "validated_draft_checkpoint_rel": "sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/VALIDATED_DRAFT.json",
        "preview_approval_rel": "sources/SP-efficient-llm-2026/gates/publication-preview-approval.json",
        "guard_rel": "sources/SP-efficient-llm-2026/orchestration/v2/acceptance-revision.guard.json",
        "report_rel": "sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-publication-candidate-SP.json",
        "artifacts": {
            "publication-pdf": {"rel": "surveys/special/efficient-llm-2026/main.pdf", "bytes": 748333, "sha256": "347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93", "mode": "0o664"},
            "quality-regression-bundle": {"rel": "sources/SP-efficient-llm-2026/publication/v2/quality-regression-bundle-v2.json", "bytes": 3531, "sha256": "6a53599fe88848836e480dac39251d52d8d5c2c8ce4ef4f33c18fd9df20f6a62", "mode": "0o664"},
            "reader-manuscript": {"rel": "sources/SP-efficient-llm-2026/publication/v2/reader-manuscript-v2.json", "bytes": 20387, "sha256": "1561b7a1c4e128607cc5634fe2f1a815dfeb1597619fb0558219a05d3044100e", "mode": "0o664"},
            "reader-surface-gate": {"rel": "sources/SP-efficient-llm-2026/publication/v2/reader-surface-gate-v2.json", "bytes": 7476, "sha256": "4a5019396d31373f6aabab8b36756c420451de3a51867adc4b9a577409417e7f", "mode": "0o664"},
            "semantic-review": {"rel": "sources/SP-efficient-llm-2026/publication/v2/semantic-editorial-review-v2.json", "bytes": 32716, "sha256": "37d9bcd0330fa51eb16a2ba65753cc9217ab9e4262d7be232067ee1726ba5ad0", "mode": "0o664"},
            "validated-source": {"rel": "surveys/special/efficient-llm-2026/main.tex", "bytes": 251038, "sha256": "be39d51810c060da3502fa4db4d85ac654ce76f6242177dfb9ca3f86b93680e3", "mode": "0o644"},
            "visual-review": {"rel": "sources/SP-efficient-llm-2026/publication/v2/visual-review-v2.json", "bytes": 11970, "sha256": "ceded8aef5893ad82f92fd0347c47b25fb8acedf00ce32b4dc2ab3cfe303a0d0", "mode": "0o664"},
        },
        "contract": {
            **CLAUSE,
            "research_profile_version": "2.0-rc1",
            "research_profile_sha256": "0f575e6d97caec72b2bf8b7f6b78a562d97ca67b2071193417b968ba3d73e6e8",
            "publication_profile_version": "2.0-rc1",
            "publication_profile_sha256": "a6859559dd1b9d42ab8fb4402b74b7bdd8611dbe65c8e02a7b022b545c20f4eb",
        },
        "prearch_record_path": "sources/SP-efficient-llm-2026/research/v2/acceptance-revisions/sp-repaired-20261112-r2/checkpoint/record.json",
        "prearch_record_sha": "2a528ed533010da6acc9efaef0e24fb59be62417724b00919e0c2f6983fec9f5",
    },
    "2026-W34": {
        "short": "W34", "research_profile": "WEEKLY", "publication_profile": "WEEKLY_MAGAZINE",
        "page_count": 15, "source_root": "sources/2026-W34", "survey_root": "surveys/weekly/2026-W34",
        "state_rel": "sources/2026-W34/production-state.json",
        "state_pin": (5823, "196c3bf82e5ab24383498e5d37abeb3ed37a017cb0492c81d7ffa47d4f4a5083", "0o664"),
        "state_pre_sha": "9c105141b584e8d988273452f8ef8e4da82ae4820ddea47e50f88e96aa21fcab",
        "profile_rel": "sources/2026-W34/production-profile.json",
        "profile_pin": (2371, "2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1", "0o664"),
        "checkpoint_rel": "sources/2026-W34/orchestration/v2/checkpoints/DRAFT_COMPLETE.json",
        "checkpoint_pin": (3715, "8d0925ddea0e9953f0f4358a4236be76bbcc21d96e1043e0ecc9609b034dbfdc", "0o664"),
        "checkpoint_recorded_at": "2026-12-26T18:43:42Z",
        "old_report_rel": "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-post-build-v2-W34.json",
        "old_report_pin": (2656, "fca07ec7c1ce9c71b7f9e1792b62985c8637f6784c318a14d186bd77cfcaa6eb", "0o664"),
        "old_report_recorded_at": "2026-12-26T18:09:52Z",
        "pre_tex_review_rel": "sources/2026-W34/publication/v2/reader-surface-semantic-review-v2.json",
        "pre_tex_review_pin": (20769, "f2e97dc28c93e819d552f4e37e0e54a1a934bd3df8372ebd437c59565141a195", "0o664"),
        "pre_tex_surface_rel": "sources/2026-W34/publication/v2/reader-surface-input-v2.json",
        "pre_tex_surface_pin": (101135, "f4f029ee6c21e1aa866e4484e4b98570e6053ad8b9543dc4dc93bcdcb83ca31a", "0o664"),
        "receipt_rel": "sources/2026-W34/publication/v2/validated-source-manifest.json",
        "receipt_pin": (171490, "fe6eec1a0f2faea532c30d54a4870a02b77e97328857c30bc9364fef7d7a5b1c", "0o664"),
        "architecture_rel": "sources/2026-W34/architecture-v2.json",
        "architecture_pin": (24447, "9a76294ef05688c11fa6e114e96c98723e47c418522998ce835385c12a595615", "0o664"),
        "approval_rel": "sources/2026-W34/gates/architecture-approval.json",
        "approval_pin": (674, "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065", "0o664"),
        "review_index_rel": "sources/2026-W34/gates/review-index.json",
        "review_index_pin": (362, "c33cd6a2ef0a604dba35b8db22e7839851c0400fcef03b6bc10e2b9bd16f6486", "0o664"),
        "arch_review_rel": "sources/2026-W34/gates/reviews/architecture-r1.json",
        "arch_review_pin": (1514, "d2c3e5e1fd23dcd5a809effa7e9928bccdf981861b1205548f74172eb744d326", "0o664"),
        "arch_review_approval_rel": "sources/2026-W34/gates/reviews/approvals/architecture-r1.json",
        "arch_review_approval_pin": (674, "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065", "0o664"),
        "candidate_rel": "sources/2026-W34/publication/v2/publication-candidate-v2.json",
        "validated_draft_checkpoint_rel": "sources/2026-W34/orchestration/v2/checkpoints/VALIDATED_DRAFT.json",
        "preview_approval_rel": "sources/2026-W34/gates/publication-preview-approval.json",
        "guard_rel": "sources/2026-W34/orchestration/v2/acceptance-revision.guard.json",
        "report_rel": "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-publication-candidate-W34.json",
        "artifacts": {
            "publication-pdf": {"rel": "surveys/weekly/2026-W34/main.pdf", "bytes": 380581, "sha256": "ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b", "mode": "0o664"},
            "quality-regression-bundle": {"rel": "sources/2026-W34/publication/v2/quality-regression-bundle-v2.json", "bytes": 2729, "sha256": "cde895e877660aabc154fece4a4b3d3163f548e3165dc71a29af88e193ace6b1", "mode": "0o664"},
            "reader-manuscript": {"rel": "sources/2026-W34/publication/v2/reader-manuscript-v2.json", "bytes": 18053, "sha256": "06cea6777da59bf855b2861347e05d9f171e3ee29370c3777f623fbcdd2ba5a7", "mode": "0o664"},
            "reader-surface-gate": {"rel": "sources/2026-W34/publication/v2/reader-surface-gate-v2.json", "bytes": 11899, "sha256": "b671d1d83de137e7957021b84fd596aa92a59537f046c85e6079a3a764bf65b2", "mode": "0o664"},
            "semantic-review": {"rel": "sources/2026-W34/publication/v2/semantic-editorial-review-v2.json", "bytes": 20508, "sha256": "66b41c5b8058ab633ff27faaa335194e6d912fa645f0e8b04370b6fb30650b0b", "mode": "0o664"},
            "validated-source": {"rel": "surveys/weekly/2026-W34/main.tex", "bytes": 54260, "sha256": "72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19", "mode": "0o664"},
            "visual-review": {"rel": "sources/2026-W34/publication/v2/visual-review-v2.json", "bytes": 6623, "sha256": "2e8d74307a4f01625cb392d880498eddee16c07899f8e2fbffb8b0e4aa862203", "mode": "0o664"},
        },
        "contract": {
            **CLAUSE,
            "research_profile_version": "2.0-rc1",
            "research_profile_sha256": "666f8a064b190ffd35216e26d6fdf2dd0fa932cac7b1b0d6448e262ded77b9a8",
            "publication_profile_version": "2.0-rc1",
            "publication_profile_sha256": "99adff93ff443e02bdcce639ce5fc4d4c959ee45a804da70efc4277db57fdddb",
        },
        "prearch_record_path": "sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/checkpoint/record.json",
        "prearch_record_sha": "73ab28ea79da8bb13d7083d30eda7fa3188f060f0dbaa96a65e2407daae3ac48",
    },
}
PRIOR_INPUT_PINS = {
    "run_evidence": (f"{OLD_VALIDATION.relative_to(WS)}/advance/run-advance-stage-01/run-evidence.json", (67107, "790bff720e2f09b4a264d2cea6e4f7fab8a805f9405f5263dc07fb0aa6c23f36", "0o644")),
    "independent_terminal_machine": (f"{OLD_VALIDATION.relative_to(WS)}/independent-terminal-machine.json", (40266, "9ce326e04e771f15538f5fdd742137ff1df2e6e0d78ab6d5bb10d55b4323323d", "0o664")),
    "closeout_resolution": (f"{OLD_VALIDATION.relative_to(WS)}/astra-closeout-resolution.md", (5436, "2399500f1c55fd8a6c8bee442aac920dba9f51fb056949a2f8d8d98b609826e6", "0o664")),
}
ENV_TEMPLATE = {
    "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
    "HOME": "{scratch}/iso-home", "TMPDIR": "{scratch}/iso-tmp", "XDG_CONFIG_HOME": "{scratch}/iso-xdg",
    "LANG": "C", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": PYTHONUSERBASE,
    "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
    "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
    "GIT_ASKPASS": "/bin/false", "GIT_SSH_COMMAND": "/bin/false",
}
CANDIDATE_KEYS = [
    "schema_version", "issue_id", "publication_profile", "status", "reader_manuscript",
    "source", "pdf", "quality_bundle", "semantic_review", "visual_review", "candidate_sha256",
]
STAGE_REPORT_KEYS = [
    "schema_version", "check_id", "status", "issue_id", "from_state", "to_state",
    "production_state", "production_profile", "implementation_commit_sha", "contract",
    "artifacts", "recorded_at",
]
HELPER_NAMES = {"s256", "s256_file", "jdigest", "walk", "verify_pin", "strict_json"}


def _load_pinned_bytes(path, pin, label):
    p = pathlib.Path(path)
    if p.is_symlink() or not p.is_file():
        raise RuntimeError(f"{label} missing/symlink: {p}")
    b = p.read_bytes()
    if len(b) != pin[0] or hashlib.sha256(b).hexdigest() != pin[1]:
        raise RuntimeError(f"{label} pin mismatch: {p}")
    return b


def load_reviewed_planner_helpers():
    b = _load_pinned_bytes(OLD_PLANNER, OLD_PLANNER_PIN, "reviewed old planner")
    text = b.decode("utf-8")
    tree = ast.parse(text, filename=str(OLD_PLANNER))
    selected = []
    names = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in HELPER_NAMES:
            selected.append(node)
            names.append(node.name)
    if sorted(names) != sorted(HELPER_NAMES):
        raise RuntimeError(f"reviewed planner helper whitelist incomplete: {sorted(HELPER_NAMES - set(names))}")
    module = ast.Module(body=selected, type_ignores=[])
    ast.fix_missing_locations(module)
    code = compile(module, str(OLD_PLANNER), "exec")
    exec(code, globals())
    return {"path": str(OLD_PLANNER.relative_to(WS)), "bytes": len(b),
            "sha256": hashlib.sha256(b).hexdigest(), "loaded_pure_helpers": sorted(names)}


def apply_constraints():
    before = os.nice(0)
    os.nice(10)
    after = os.nice(0)
    resource.setrlimit(resource.RLIMIT_AS, (4 * 1024 ** 3, 4 * 1024 ** 3))
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    if after < before + 10 or soft != 4 * 1024 ** 3 or hard != 4 * 1024 ** 3:
        raise RuntimeError(f"constraint verification failed nice={before}->{after} rlimit={(soft, hard)}")
    return {"nice_before": before, "nice_after": after, "nice_increment": 10,
            "rlimit_as_soft_bytes": soft, "rlimit_as_hard_bytes": hard}


def baseline_state_hashes(wt, git, index_sha):
    return {
        "worktree": {k: wt[k] for k in ("count", "dir_count", "total_bytes", "inventory_sha256",
                                        "content_digest", "dirs_digest", "nodes_meta_digest")},
        "git": {k: git[k] for k in ("count", "dir_count", "total_bytes", "inventory_sha256",
                                    "content_digest", "dirs_digest", "nodes_meta_digest")},
        "index_sha256": index_sha,
    }


def verify_baseline_full():
    wt = walk(COPY, True)
    git = walk(COPY / ".git", False)
    index_path = COPY / ".git/index"
    index_b = index_path.read_bytes()
    index_sha = s256(index_b)
    index_st = os.lstat(index_path)
    checks = {
        "worktree_baseline": all([
            wt["count"] == BASE_WT["files"], wt["dir_count"] == BASE_WT["dirs"],
            wt["total_bytes"] == BASE_WT["total_bytes"], wt["inventory_sha256"] == BASE_WT["inventory_sha256"],
            wt["content_digest"] == BASE_WT["content_digest"], wt["dirs_digest"] == BASE_WT["dirs_digest"],
            wt["nodes_meta_digest"] == BASE_WT["nodes_meta_digest"],
        ]),
        "git_baseline": all([
            git["count"] == BASE_GIT["files"], git["dir_count"] == BASE_GIT["dirs"],
            git["total_bytes"] == BASE_GIT["total_bytes"], git["inventory_sha256"] == BASE_GIT["inventory_sha256"],
            git["content_digest"] == BASE_GIT["content_digest"], git["dirs_digest"] == BASE_GIT["dirs_digest"],
            git["nodes_meta_digest"] == BASE_GIT["nodes_meta_digest"],
        ]),
        "git_index": (index_sha == BASE_GIT["index_sha256"]
                      and len(index_b) == BASE_GIT["index_bytes"]
                      and oct(stat.S_IMODE(index_st.st_mode)) == BASE_GIT["index_mode"]),
        "no_bad": not wt["bad"] and not git["bad"],
        "nlink1": all(r["nlink"] == 1 for r in wt["files"].values())
                   and all(r["nlink"] == 1 for r in git["files"].values()),
        "dirs_775": all(m == "0o775" for m in wt["dir_modes"].values())
                    and all(m == "0o775" for m in git["dir_modes"].values()),
        "no_pycache": not any("__pycache__" in p.split("/") or p.endswith(".pyc") for p in wt["files"]),
        "no_commondir_alternates_worktrees": not os.path.lexists(COPY / ".git/commondir")
        and not os.path.lexists(COPY / ".git/objects/info/alternates")
        and not os.path.lexists(COPY / ".git/worktrees"),
        "head_shallow": (COPY / ".git/HEAD").read_text() == HEAD + "\n"
        and (COPY / ".git/shallow").read_text().strip() == SHALLOW,
        "no_index_lock": not os.path.lexists(COPY / ".git/index.lock"),
    }
    if not all(checks.values()):
        raise RuntimeError(f"baseline verification failed: {[k for k, v in checks.items() if not v]}")
    return wt, git, {"checks": checks, "index_sha256": index_sha, "index_bytes": len(index_b),
                     "index_mode": oct(stat.S_IMODE(index_st.st_mode))}


def _json_doc(data, label):
    try:
        return strict_json(data, label)
    except RuntimeError:
        raise
    except Exception as exc:
        raise RuntimeError(f"{label} invalid JSON: {exc}") from exc


def _verify_rel_pin(rel, pin):
    return verify_pin(COPY, rel, pin)


def verify_prior_reader_validation(base_hashes):
    out = {}
    for label, (rel, pin) in PRIOR_INPUT_PINS.items():
        info = verify_pin(WS, rel, pin)
        out[label] = {"path": rel, "bytes": info["bytes"], "sha256": info["sha256"], "mode": info["mode"]}
    ev = _json_doc((WS / PRIOR_INPUT_PINS["run_evidence"][0]).read_bytes(), "prior run evidence")
    if ev.get("status") != "ADVANCE_STAGE_SEQUENCE_PASS":
        raise RuntimeError("prior reader-validation run status mismatch")
    if ev.get("completed_steps") != ["SP_ADVANCE_STAGE", "W34_ADVANCE_STAGE"]:
        raise RuntimeError("prior reader-validation completed steps mismatch")
    if ev.get("final_state_hashes") != base_hashes:
        raise RuntimeError("prior reader-validation final state hashes differ from current baseline")
    out["run_evidence"]["status"] = ev["status"]
    out["run_evidence"]["completed_steps"] = ev["completed_steps"]
    out["run_evidence"]["final_state_hashes"] = ev["final_state_hashes"]
    return out


def _artifact_ref(cfg, name):
    a = cfg["artifacts"][name]
    return {"path": a["rel"], "sha256": a["sha256"], "byte_count": a["bytes"]}


def _artifact_rows(cfg):
    return [{"name": n, "path": cfg["artifacts"][n]["rel"], "sha256": cfg["artifacts"][n]["sha256"]}
            for n in sorted(cfg["artifacts"])]


def verify_routes(wt):
    route_info = {}
    states_out = {}
    seven_out = {}
    for route, cfg in ROUTES.items():
        for key in ("state", "profile", "checkpoint", "old_report", "pre_tex_review",
                    "pre_tex_surface", "receipt", "architecture", "approval",
                    "review_index", "arch_review", "arch_review_approval"):
            _verify_rel_pin(cfg[key + "_rel"], cfg[key + "_pin"])
        for spec in cfg["artifacts"].values():
            _verify_rel_pin(spec["rel"], (spec["bytes"], spec["sha256"], spec["mode"]))
        state_b = (COPY / cfg["state_rel"]).read_bytes()
        state = _json_doc(state_b, f"{cfg['short']} state")
        expected_keys = ("schema_version", "issue_id", "research_profile", "publication_profile",
                         "lifecycle_state", "next_action", "terminal_reason", "implementation",
                         "history", "human_gates", "human_gate_provenance", "checkpoint_provenance",
                         "machine_checkpoints", "contract", "profile", "exception_gate")
        if any(k not in state for k in expected_keys):
            raise RuntimeError(f"{route} state missing keys")
        if state.get("schema_version") != "2.0-rc1" or state.get("issue_id") != route:
            raise RuntimeError(f"{route} state schema/issue mismatch")
        if state.get("research_profile") != cfg["research_profile"] or state.get("publication_profile") != cfg["publication_profile"]:
            raise RuntimeError(f"{route} state profile mismatch")
        if state.get("lifecycle_state") != "VALIDATED_DRAFT" or state.get("next_action") != "stage:publication-candidate" or state.get("terminal_reason") is not None:
            raise RuntimeError(f"{route} state transition fields mismatch")
        if state.get("implementation") != {"repository_commit_sha": "480823560c0c26ed2e5baa18e0e79a22b2839a27",
                                           "orchestrator_version": "survey-production-core-v2/0.15-postintegration-transport-thematic"}:
            raise RuntimeError(f"{route} state historical implementation mismatch")
        if state.get("profile") != {"path": cfg["profile_rel"], "sha256": cfg["profile_pin"][1]}:
            raise RuntimeError(f"{route} state profile ref mismatch")
        if state.get("contract") != cfg["contract"]:
            raise RuntimeError(f"{route} state contract mismatch")
        if state.get("human_gates") != {"architecture_review": "approved", "publication_preview": "pending"}:
            raise RuntimeError(f"{route} human gates mismatch")
        hgp = state.get("human_gate_provenance", {})
        if hgp.get("architecture_review") != {"path": cfg["approval_rel"], "sha256": cfg["approval_pin"][1]} or hgp.get("publication_preview") is not None:
            raise RuntimeError(f"{route} human gate provenance mismatch")
        if state.get("publication_revalidation_provenance") is not None:
            raise RuntimeError(f"{route} publication revalidation provenance not null")
        prov = state.get("checkpoint_provenance", {})
        if prov.get("validation") != {"path": cfg["checkpoint_rel"], "sha256": cfg["checkpoint_pin"][1]}:
            raise RuntimeError(f"{route} validation checkpoint provenance mismatch")
        for k in ("evidence", "materiality", "completeness"):
            if prov.get(k) != {"path": cfg["prearch_record_path"], "sha256": cfg["prearch_record_sha"]}:
                raise RuntimeError(f"{route} PREARCH {k} provenance mismatch")
        if prov.get("publication_preview") is not None:
            raise RuntimeError(f"{route} preview provenance not null")
        hist = state.get("history")
        expected_last = {"from": "DRAFT_COMPLETE", "to": "VALIDATED_DRAFT",
                         "recorded_at": cfg["checkpoint_recorded_at"], "repository_commit_sha": EXPECTED_COMMIT_SHA}
        if not isinstance(hist, list) or len(hist) != 8 or hist[-1] != expected_last:
            raise RuntimeError(f"{route} history mismatch")
        mc = state.get("machine_checkpoints", {})
        if (mc.get("validation") != "passed" or mc.get("publication_preview") != "pending"
                or mc.get("freeze") != "pending" or mc.get("release") != "pending"):
            raise RuntimeError(f"{route} machine checkpoints mismatch")
        if state.get("exception_gate", {}).get("status") != "inactive":
            raise RuntimeError(f"{route} exception_gate not inactive")

        checkpoint = _json_doc((COPY / cfg["checkpoint_rel"]).read_bytes(), f"{route} checkpoint")
        if checkpoint.get("schema_version") != "2.0-rc1" or checkpoint.get("issue_id") != route:
            raise RuntimeError(f"{route} checkpoint identity mismatch")
        if checkpoint.get("from_state") != "DRAFT_COMPLETE" or checkpoint.get("to_state") != "VALIDATED_DRAFT" \
                or checkpoint.get("checkpoints") != ["validation"] \
                or checkpoint.get("recorded_at") != cfg["checkpoint_recorded_at"]:
            raise RuntimeError(f"{route} checkpoint transition/time mismatch")
        if checkpoint.get("implementation") != {"repository_commit_sha": EXPECTED_COMMIT_SHA,
                                                "orchestrator_version": "survey-production-core-v2/0.15-postintegration-transport-thematic"}:
            raise RuntimeError(f"{route} checkpoint implementation mismatch")
        if checkpoint.get("contract") != cfg["contract"]:
            raise RuntimeError(f"{route} checkpoint contract mismatch")
        if checkpoint.get("artifacts") != _artifact_rows(cfg):
            raise RuntimeError(f"{route} checkpoint artifacts mismatch")
        reviews = checkpoint.get("reviews")
        if not isinstance(reviews, list) or len(reviews) != 1:
            raise RuntimeError(f"{route} checkpoint reviews mismatch")
        rv = reviews[0]
        if set(rv) != {"check_id", "kind", "status", "executor", "evidence", "result"}:
            raise RuntimeError(f"{route} checkpoint review keys mismatch")
        if (rv.get("check_id") != "CORE_STAGE_CONTRACT" or rv.get("kind") != "DETERMINISTIC"
                or rv.get("status") != "PASS"
                or rv.get("executor") != f"scripts.survey_stage_validation_v2@{EXPECTED_COMMIT_SHA}"
                or rv.get("result") != {"path": cfg["old_report_rel"], "sha256": cfg["old_report_pin"][1]}
                or not isinstance(rv.get("evidence"), str) or not rv["evidence"].strip()):
            raise RuntimeError(f"{route} checkpoint review fields mismatch")

        old_report = _json_doc((COPY / cfg["old_report_rel"]).read_bytes(), f"{route} old report")
        if set(old_report) != set(STAGE_REPORT_KEYS):
            raise RuntimeError(f"{route} old report keys mismatch")
        if (old_report.get("schema_version") != "2.0-rc1" or old_report.get("check_id") != "CORE_STAGE_CONTRACT"
                or old_report.get("status") != "PASS" or old_report.get("issue_id") != route
                or old_report.get("from_state") != "DRAFT_COMPLETE" or old_report.get("to_state") != "VALIDATED_DRAFT"):
            raise RuntimeError(f"{route} old report identity mismatch")
        if old_report.get("production_state") != {"path": cfg["state_rel"], "sha256": cfg["state_pre_sha"]}:
            raise RuntimeError(f"{route} old report state ref mismatch")
        if old_report.get("production_profile") != {"path": cfg["profile_rel"], "sha256": cfg["profile_pin"][1]}:
            raise RuntimeError(f"{route} old report profile ref mismatch")
        if old_report.get("implementation_commit_sha") != EXPECTED_COMMIT_SHA:
            raise RuntimeError(f"{route} old report implementation mismatch")
        if old_report.get("contract") != cfg["contract"] or old_report.get("artifacts") != _artifact_rows(cfg):
            raise RuntimeError(f"{route} old report contract/artifacts mismatch")
        if old_report.get("recorded_at") != cfg["old_report_recorded_at"]:
            raise RuntimeError(f"{route} old report recorded_at mismatch")

        sem = _json_doc((COPY / cfg["artifacts"]["semantic-review"]["rel"]).read_bytes(), f"{route} semantic review")
        vis = _json_doc((COPY / cfg["artifacts"]["visual-review"]["rel"]).read_bytes(), f"{route} visual review")
        for name, doc, kind in (("semantic", sem, "SEMANTIC_EDITORIAL"), ("visual", vis, "VISUAL")):
            if (doc.get("issue_id") != route or doc.get("publication_profile") != cfg["publication_profile"]
                    or doc.get("status") != "PASSED" or doc.get("review_kind") != kind
                    or doc.get("page_count") != cfg["page_count"]):
                raise RuntimeError(f"{route} {name} review fields mismatch")
            expected_manuscript = {"path": cfg["artifacts"]["reader-manuscript"]["rel"],
                                   "sha256": cfg["artifacts"]["reader-manuscript"]["sha256"]}
            if (doc.get("source") != _artifact_ref(cfg, "validated-source")
                    or doc.get("pdf") != _artifact_ref(cfg, "publication-pdf")
                    or doc.get("reader_manuscript") != expected_manuscript):
                raise RuntimeError(f"{route} {name} review authority refs mismatch")
            checks = doc.get("checks")
            if not isinstance(checks, list) or not checks or any(r.get("status") != "PASS" for r in checks):
                raise RuntimeError(f"{route} {name} review checks mismatch")
            if doc.get("review_sha256") != jdigest({k: v for k, v in doc.items() if k != "review_sha256"}):
                raise RuntimeError(f"{route} {name} review self digest mismatch")
        gate = _json_doc((COPY / cfg["artifacts"]["reader-surface-gate"]["rel"]).read_bytes(), f"{route} gate")
        if (gate.get("status") != "PASSED" or gate.get("issue_id") != route
                or gate.get("publication_profile") != cfg["publication_profile"]
                or gate.get("summary", {}).get("verdict") != "PASSED"):
            raise RuntimeError(f"{route} gate fields mismatch")
        pretex = _json_doc((COPY / cfg["pre_tex_review_rel"]).read_bytes(), f"{route} pre-TeX review")
        if (pretex.get("issue_id") != route or pretex.get("publication_profile") != cfg["publication_profile"]
                or pretex.get("decision") != "PASS" or pretex.get("status") != "PASSED"
                or pretex.get("review_kind") != "SEMANTIC_EDITORIAL"):
            raise RuntimeError(f"{route} pre-TeX review mismatch")
        receipt = _json_doc((COPY / cfg["receipt_rel"]).read_bytes(), f"{route} receipt")
        if receipt.get("status") != "ESTABLISHED" or receipt.get("issue_id") != route:
            raise RuntimeError(f"{route} receipt mismatch")
        arch = _json_doc((COPY / cfg["architecture_rel"]).read_bytes(), f"{route} architecture")
        if (arch.get("issue_id") != route or arch.get("research_profile") != cfg["research_profile"]
                or arch.get("publication_profile") != cfg["publication_profile"]):
            raise RuntimeError(f"{route} architecture identity mismatch")
        appr = _json_doc((COPY / cfg["approval_rel"]).read_bytes(), f"{route} approval")
        if (appr.get("issue_id") != route or appr.get("gate") != "ARCHITECTURE_REVIEW"
                or appr.get("decision") != "APPROVED"
                or appr.get("architecture_sha256") != cfg["architecture_pin"][1]):
            raise RuntimeError(f"{route} approval mismatch")

        parent_dirs = [
            (COPY / cfg["candidate_rel"]).parent, (COPY / cfg["report_rel"]).parent,
            (COPY / cfg["validated_draft_checkpoint_rel"]).parent, (COPY / cfg["preview_approval_rel"]).parent,
            (COPY / cfg["guard_rel"]).parent,
        ]
        for p in parent_dirs:
            st = os.lstat(p)
            if not stat.S_ISDIR(st.st_mode) or stat.S_ISLNK(st.st_mode) or oct(stat.S_IMODE(st.st_mode)) != "0o775":
                raise RuntimeError(f"{route} target parent not regular 0o775 dir: {p}")
        for rel in (cfg["candidate_rel"], cfg["report_rel"], cfg["validated_draft_checkpoint_rel"],
                    cfg["preview_approval_rel"], cfg["guard_rel"]):
            if os.path.lexists(COPY / rel):
                raise RuntimeError(f"{route} target/absent path present: {rel}")
        seven = {name: {**spec, "rel": spec["rel"]} for name, spec in cfg["artifacts"].items()}
        seven_out[route] = {
            "checkpoint_rel": cfg["checkpoint_rel"], "checkpoint_pin": {"bytes": cfg["checkpoint_pin"][0], "sha256": cfg["checkpoint_pin"][1], "mode": cfg["checkpoint_pin"][2]},
            "checkpoint_recorded_at": cfg["checkpoint_recorded_at"],
            "old_report_rel": cfg["old_report_rel"], "old_report_pin": {"bytes": cfg["old_report_pin"][0], "sha256": cfg["old_report_pin"][1], "mode": cfg["old_report_pin"][2]},
            "old_report_recorded_at": cfg["old_report_recorded_at"], "state_pre_sha256": cfg["state_pre_sha"],
            "artifacts": seven,
        }
        states_out[route] = {
            "rel": cfg["state_rel"], "bytes": cfg["state_pin"][0], "mode": cfg["state_pin"][2], "sha256": cfg["state_pin"][1],
            "lifecycle_state": state["lifecycle_state"], "next_action": state["next_action"],
            "terminal_reason": state["terminal_reason"],
            "history_length": len(state["history"]), "history_appended": state["history"][-1],
            "implementation_historical": state["implementation"]["repository_commit_sha"],
            "checkpoint_provenance_validation": prov["validation"],
            "human_gates": state["human_gates"],
            "publication_revalidation_provenance": state.get("publication_revalidation_provenance"),
            "contract": state["contract"],
            "prearch_triplet_path": cfg["prearch_record_path"],
            "prearch_triplet_sha256": cfg["prearch_record_sha"],
            "guard_rel": cfg["guard_rel"], "guard_absent": True,
        }
        route_info[route] = {
            "short": cfg["short"], "issue_id": route,
            "research_profile": cfg["research_profile"], "publication_profile": cfg["publication_profile"],
            "page_count": cfg["page_count"], "source_root": cfg["source_root"], "survey_root": cfg["survey_root"],
            "state_rel": cfg["state_rel"], "state_pin": {"bytes": cfg["state_pin"][0], "mode": cfg["state_pin"][2], "sha256": cfg["state_pin"][1]},
            "profile_rel": cfg["profile_rel"], "profile_pin": {"bytes": cfg["profile_pin"][0], "mode": cfg["profile_pin"][2], "sha256": cfg["profile_pin"][1]},
            "contract": cfg["contract"],
            "artifacts": {name: {"rel": spec["rel"], "bytes": spec["bytes"], "mode": spec["mode"], "sha256": spec["sha256"]} for name, spec in cfg["artifacts"].items()},
            "candidate_rel": cfg["candidate_rel"], "report_rel": cfg["report_rel"],
            "validated_draft_checkpoint_rel": cfg["validated_draft_checkpoint_rel"],
            "preview_approval_rel": cfg["preview_approval_rel"], "guard_rel": cfg["guard_rel"],
            "old_report_rel": cfg["old_report_rel"], "old_report_recorded_at": cfg["old_report_recorded_at"],
            "stage_validation_from_state": "VALIDATED_DRAFT", "stage_validation_to_state": "RELEASE_CANDIDATE",
            "candidate_status": "READY_FOR_PUBLICATION_PREVIEW",
        }
    hits = [p for p in wt["files"] if pathlib.Path(p).name in {
        "publication-candidate-v2.json", "VALIDATED_DRAFT.json",
        "publication-preview-approval.json", "acceptance-revision.guard.json",
    }]
    if hits:
        raise RuntimeError(f"forbidden target filename present in worktree: {hits[:5]}")
    return route_info, states_out, seven_out


def inspect_source_api():
    pub_b = (COPY / "scripts/survey_publication_v2.py").read_bytes()
    stage_b = (COPY / "scripts/survey_stage_validation_v2.py").read_bytes()
    pub_text = pub_b.decode("utf-8")
    stage_text = stage_b.decode("utf-8")
    pub_tree = ast.parse(pub_text, filename="scripts/survey_publication_v2.py")
    stage_tree = ast.parse(stage_text, filename="scripts/survey_stage_validation_v2.py")
    pub_funcs = {n.name: n for n in pub_tree.body if isinstance(n, ast.FunctionDef)}
    stage_funcs = {n.name: n for n in stage_tree.body if isinstance(n, ast.FunctionDef)}
    if "build_candidate" not in pub_funcs or "validate_candidate" not in pub_funcs:
        raise RuntimeError("publication candidate API functions missing")
    if "main" in pub_funcs or 'if __name__ == "__main__"' in pub_text:
        raise RuntimeError("survey_publication_v2 unexpectedly exposes CLI main")
    fn = pub_funcs["build_candidate"]
    args = [a.arg for a in fn.args.args]
    kwonly = [a.arg for a in fn.args.kwonlyargs]
    if args != ["repo_root", "issue_id", "publication_profile", "reader_manuscript_path", "source_path",
                "pdf_path", "page_count", "quality_bundle_path", "semantic_review_path",
                "visual_review_path", "output_path"]:
        raise RuntimeError(f"build_candidate positional args mismatch: {args}")
    if kwonly != ["renewal_source_proof_ref", "state_path"]:
        raise RuntimeError(f"build_candidate kwonly mismatch: {kwonly}")
    kw_defaults = [ast.unparse(d) if d is not None else None for d in fn.args.kw_defaults]
    if kw_defaults != ["None", "None"]:
        raise RuntimeError(f"build_candidate defaults mismatch: {kw_defaults}")
    require_ready_calls = sum(
        1 for n in ast.walk(fn)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "_dm022_require_ready"
    )
    write_immutable_calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call)
                              and isinstance(n.func, ast.Name) and n.func.id == "_write_immutable"]
    has_candidate_label = any(
        len(c.args) >= 3 and isinstance(c.args[2], ast.Constant) and c.args[2].value == "Publication Candidate"
        for c in write_immutable_calls
    )
    status_literal = any(isinstance(n, ast.Constant) and n.value == "READY_FOR_PUBLICATION_PREVIEW" for n in ast.walk(fn))
    if require_ready_calls != 2 or not has_candidate_label or not status_literal:
        raise RuntimeError("build_candidate source facts mismatch")

    if "validate_stage" not in stage_funcs or "main" not in stage_funcs:
        raise RuntimeError("stage validation functions missing")
    vs = stage_funcs["validate_stage"]
    vargs = [a.arg for a in vs.args.args]
    if vargs != ["repo_root", "cfg", "state_path", "supplied", "output_path", "recorded_at"]:
        raise RuntimeError(f"validate_stage args mismatch: {vargs}")
    flags = []
    for n in ast.walk(stage_funcs["main"]):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add_argument":
            for a in n.args:
                if isinstance(a, ast.Constant) and isinstance(a.value, str) and a.value.startswith("--"):
                    flags.append(a.value)
    required_flags = ["--repo-root", "--config", "--state", "--artifact", "--output", "--recorded-at"]
    if not set(required_flags).issubset(set(flags)):
        raise RuntimeError(f"stage CLI flags missing: {sorted(set(required_flags) - set(flags))}")
    if "--implementation-sha" in flags:
        raise RuntimeError("stage CLI unexpectedly exposes --implementation-sha")
    if "datetime.now(timezone.utc)" not in stage_text or "print(path)" not in stage_text or "return 2" not in stage_text:
        raise RuntimeError("stage CLI actual-UTC/print/error facts mismatch")
    if '"VALIDATED_DRAFT": {"publication-candidate"}' not in stage_text:
        raise RuntimeError("REQUIRED_CURRENT VALIDATED_DRAFT mismatch")

    config = _json_doc((COPY / "config/survey-production-v2.json").read_bytes(), "production config")
    plan_entry = config.get("orchestration", {}).get("stage_plan", {}).get("VALIDATED_DRAFT")
    expected_entry = {
        "action_kind": "LOCAL_SCRIPT", "handler": "stage:publication-candidate",
        "validator": "validate:publication-candidate", "validator_version": "2.0-rc1",
        "handoff_required": False, "next_state": "RELEASE_CANDIDATE", "checkpoints": [],
        "artifacts": [{"name": "publication-candidate", "path": "{source_root}/publication/v2/publication-candidate-v2.json"}],
    }
    if plan_entry != expected_entry:
        raise RuntimeError(f"config stage plan VALIDATED_DRAFT mismatch: {plan_entry}")
    state_auth = config.get("state_authority", {})
    if state_auth.get("authoritative_filename") != "production-state.json" \
            or state_auth.get("profile_filename") != "production-profile.json" \
            or state_auth.get("publication_preview_approval_path") != "gates/publication-preview-approval.json" \
            or state_auth.get("agent_checkpoint_dir") != "orchestration/v2/checkpoints":
        raise RuntimeError("state_authority config mismatch")

    schema = _json_doc((COPY / "schemas/publication-candidate-v2.schema.json").read_bytes(), "candidate schema")
    req = schema.get("required")
    if not isinstance(req, list) or sorted(req) != sorted(CANDIDATE_KEYS):
        raise RuntimeError(f"candidate schema required mismatch: {req}")
    props = schema.get("properties", {})
    if sorted(props) != sorted(CANDIDATE_KEYS + ["renewal_source_proof_ref"]) or schema.get("additionalProperties") is not False:
        raise RuntimeError("candidate schema properties mismatch")
    if props.get("status", {}).get("const") != "READY_FOR_PUBLICATION_PREVIEW" or props.get("schema_version", {}).get("const") != "2.0-rc1":
        raise RuntimeError("candidate schema constants mismatch")

    files = {}
    for rel, pin in SOURCE_PINS.items():
        files[rel] = {"path": str(COPY / rel), "bytes": pin[0], "sha256": pin[1]}
    return {
        "files": files,
        "signatures": {
            "build_candidate": {"module": "scripts.survey_publication_v2", "args": args, "kwonly": kwonly, "kw_defaults": kw_defaults},
            "validate_candidate": {"module": "scripts.survey_publication_v2",
                                   "args": [a.arg for a in pub_funcs["validate_candidate"].args.args],
                                   "kwonly": [a.arg for a in pub_funcs["validate_candidate"].args.kwonlyargs]},
            "validate_stage": {"module": "scripts.survey_stage_validation_v2", "args": vargs, "kwonly": []},
        },
        "source_facts": {
            "build_candidate_dm022_require_ready_calls": require_ready_calls,
            "build_candidate_write_immutable_publication_candidate": has_candidate_label,
            "build_candidate_status_literal": "READY_FOR_PUBLICATION_PREVIEW",
            "publication_module_has_no_cli": True,
            "stage_cli_flags": sorted(set(flags)),
            "stage_cli_required_flags_present": True,
            "stage_cli_forbids_implementation_sha_flag": True,
            "stage_cli_actual_now_utc_fallback": True,
            "stage_cli_prints_path_and_returns_2_on_error": True,
            "required_current_validated_draft": ["publication-candidate"],
            "config_stage_plan_validated_draft": expected_entry,
            "state_authority": {k: state_auth.get(k) for k in ("authoritative_filename", "profile_filename",
                                                                "publication_preview_approval_path", "agent_checkpoint_dir")},
            "candidate_schema_required": req,
            "candidate_schema_status_const": "READY_FOR_PUBLICATION_PREVIEW",
            "contract_expected": {route: cfg["contract"] for route, cfg in ROUTES.items()},
        },
    }


def build_preserved_pins():
    preserved = {}
    def add(rel, pin):
        preserved[rel] = {"rel": rel, "bytes": pin[0], "mode": pin[2], "sha256": pin[1]}
    for rel, pin in SOURCE_PINS.items():
        add(rel, pin)
    for route, cfg in ROUTES.items():
        for key in ("state", "profile", "checkpoint", "old_report", "pre_tex_review",
                    "pre_tex_surface", "receipt", "architecture", "approval",
                    "review_index", "arch_review", "arch_review_approval"):
            add(cfg[key + "_rel"], cfg[key + "_pin"])
        for spec in cfg["artifacts"].values():
            add(spec["rel"], (spec["bytes"], spec["sha256"], spec["mode"]))
    return preserved


def _adapter_top_level_imports():
    text = ADAPTER_SCRIPT.read_text(encoding="utf-8")
    tree = ast.parse(text, filename=str(ADAPTER_SCRIPT))
    mods = set()
    for node in tree.body:
        if isinstance(node, ast.Import):
            for a in node.names:
                mods.add(a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                raise RuntimeError("adapter top-level relative import")
            mods.add((node.module or "").split(".")[0])
    allowed = {"__future__", "argparse", "datetime", "hashlib", "inspect", "json",
               "os", "pathlib", "stat", "subprocess", "sys"}
    if not mods.issubset(allowed):
        raise RuntimeError(f"adapter top-level imports not stdlib-only: {sorted(mods - allowed)}")
    return sorted(mods)


def _check_code_files():
    if not SUPERVISOR_SCRIPT.is_file() or SUPERVISOR_SCRIPT.is_symlink():
        raise RuntimeError("supervisor script missing")
    if not ADAPTER_SCRIPT.is_file() or ADAPTER_SCRIPT.is_symlink():
        raise RuntimeError("adapter script missing")
    compile(SUPERVISOR_SCRIPT.read_text(encoding="utf-8"), str(SUPERVISOR_SCRIPT), "exec")
    compile(ADAPTER_SCRIPT.read_text(encoding="utf-8"), str(ADAPTER_SCRIPT), "exec")
    _load_pinned_bytes(WEEKLY02, WEEKLY02_PIN, "weekly-02 supervisor")
    _load_pinned_bytes(OLD_SUPERVISOR, OLD_SUPERVISOR_PIN, "source-operation supervisor")
    return {
        "supervisor": {"path": str(SUPERVISOR_SCRIPT.relative_to(WS)),
                       "bytes": SUPERVISOR_SCRIPT.stat().st_size, "sha256": s256_file(SUPERVISOR_SCRIPT)},
        "adapter": {"path": str(ADAPTER_SCRIPT.relative_to(WS)),
                    "bytes": ADAPTER_SCRIPT.stat().st_size, "sha256": s256_file(ADAPTER_SCRIPT),
                    "top_level_imports": _adapter_top_level_imports()},
        "weekly_02_supervisor_source": {"path": str(WEEKLY02.relative_to(WS)),
                                        "bytes": WEEKLY02_PIN[0], "sha256": WEEKLY02_PIN[1]},
        "source_operation_supervisor": {"path": str(OLD_SUPERVISOR.relative_to(WS)),
                                        "bytes": OLD_SUPERVISOR_PIN[0], "sha256": OLD_SUPERVISOR_PIN[1]},
    }


def verify_environment_full():
    wt, git, base = verify_baseline_full()
    hashes = baseline_state_hashes(wt, git, base["index_sha256"])
    prior = verify_prior_reader_validation(hashes)
    route_info, states_out, seven_out = verify_routes(wt)
    api = inspect_source_api()
    preserved = build_preserved_pins()
    verified_pins = {}
    for rel, spec in preserved.items():
        verified_pins[rel] = verify_pin(COPY, rel, (spec["bytes"], spec["sha256"], spec["mode"]))
    return {"wt": wt, "git": git, "base": base, "hashes": hashes, "prior": prior,
            "route_info": route_info, "states": states_out, "seven": seven_out,
            "api": api, "preserved": preserved, "verified_pins": verified_pins}


def _raw_names(base):
    return {
        "marker": f"raw-marker-{base}.json", "stdout": f"{base}.stdout.log",
        "stderr": f"{base}.stderr.log", "supervision": f"{base}-supervision.json",
        "failure": f"{base}-failure.json", "data": f"{base}-DATA.json",
        "real": f"{base}-REAL.json", "post": f"{base}-post.json",
    }


def _step_command(action, route):
    code = (
        "import runpy, sys\n"
        "sys.argv = ['publication_candidate_build_adapter', %r, '--route', %r]\n"
        "runpy.run_path(%r, run_name='__main__')\n"
    ) % (action, route, str(ADAPTER_SCRIPT.resolve()))
    return {
        "argv": ["python3", "-B", "-c", code], "code": code,
        "code_sha256": s256(code.encode()), "cwd": str(COPY),
        "env_template": ENV_TEMPLATE, "timeout_sec": 1200,
        "term_grace_sec": 5, "child_umask": "0o002",
    }


def _build_steps(route_info):
    steps = []
    for route in ("SP-efficient-llm-2026", "2026-W34"):
        cfg = {**ROUTES[route], "issue_id": route}
        facts = route_info[route]
        short = cfg["short"]
        common_present = [
            cfg["state_rel"], cfg["profile_rel"], cfg["checkpoint_rel"], cfg["old_report_rel"],
            cfg["pre_tex_review_rel"], cfg["pre_tex_surface_rel"], cfg["receipt_rel"],
            cfg["architecture_rel"], cfg["approval_rel"], cfg["review_index_rel"],
            cfg["arch_review_rel"], cfg["arch_review_approval_rel"],
        ] + [spec["rel"] for spec in cfg["artifacts"].values()]
        forbidden = [cfg["validated_draft_checkpoint_rel"], cfg["preview_approval_rel"], cfg["guard_rel"]]
        candidate_fixed = {"schema_version": "2.0-rc1", "issue_id": route,
                           "publication_profile": cfg["publication_profile"], "status": "READY_FOR_PUBLICATION_PREVIEW"}
        candidate_step = {
            "key": f"{short}_CANDIDATE", "kind": "candidate_build", "action": "build-candidate",
            "route": route, "issue_id": route, "raw_files": _raw_names(f"{short}-candidate"),
            "command": _step_command("build-candidate", route),
            "stdout_spec": {
                "keys": ["status", "route", "issue_id", "publication_profile", "file_sha256",
                         "candidate_sha256", "guard_absent", "state_unchanged", "outputs"],
                "fixed": {"status": f"{short}_CANDIDATE_BUILT", "route": short, "issue_id": route,
                          "publication_profile": cfg["publication_profile"], "guard_absent": True,
                          "state_unchanged": True},
                "types": {"file_sha256": "hex64", "candidate_sha256": "hex64", "outputs": "outputs_map"},
                "output_paths": {"candidate": cfg["candidate_rel"]},
            },
            "readback_binding": None,
            "expected_new_files": [{
                "rel": cfg["candidate_rel"], "bytes": None, "sha256": None, "mode": "0o664",
                "nlink": 1, "nonempty": True, "json_object": True, "json_fixed_fields": candidate_fixed,
            }],
            "expected_new_dirs": [],
            "allowed_existing_dir_metadata_change": [f"{cfg['source_root']}/publication/v2"],
            "required_absent_paths": [cfg["candidate_rel"], cfg["report_rel"], cfg["validated_draft_checkpoint_rel"],
                                      cfg["preview_approval_rel"], cfg["guard_rel"]],
            "required_present_paths": common_present,
            "expected_count_delta": {"files": 1, "dirs": 0},
            "expected_effect": "Canonical build_candidate on exact seven validated inputs; new candidate JSON only; State/authorities/Git DB unchanged; guard absent.",
            "output_json_check": {
                "rel": cfg["candidate_rel"], "role": "candidate",
                "expected_keys": CANDIDATE_KEYS, "fixed_fields": candidate_fixed,
                "self_digest_key": "candidate_sha256", "require_distinct_file_and_self_sha": True,
                "forbid_absent_after": forbidden,
            },
            "forbid_absent_after": forbidden,
        }
        report_fixed = {"schema_version": "2.0-rc1", "check_id": "CORE_STAGE_CONTRACT", "status": "PASS",
                        "issue_id": route, "from_state": "VALIDATED_DRAFT", "to_state": "RELEASE_CANDIDATE",
                        "implementation_commit_sha": EXPECTED_COMMIT_SHA}
        stage_step = {
            "key": f"{short}_STAGE_VALIDATION", "kind": "stage_validation", "action": "run-stage-validation",
            "route": route, "issue_id": route, "raw_files": _raw_names(f"{short}-stage-validation"),
            "command": _step_command("run-stage-validation", route),
            "stdout_spec": {
                "keys": ["status", "route", "issue_id", "report_recorded_at", "stage_child_begin_utc",
                         "stage_child_end_utc", "from_state", "to_state", "check_id", "implementation_commit_sha",
                         "artifact_names", "file_sha256", "guard_absent", "state_unchanged", "outputs"],
                "fixed": {"status": f"{short}_STAGE_VALIDATION_PASS", "route": short, "issue_id": route,
                          "from_state": "VALIDATED_DRAFT", "to_state": "RELEASE_CANDIDATE",
                          "check_id": "CORE_STAGE_CONTRACT", "implementation_commit_sha": EXPECTED_COMMIT_SHA,
                          "guard_absent": True, "state_unchanged": True},
                "types": {"report_recorded_at": "str", "stage_child_begin_utc": "str",
                          "stage_child_end_utc": "str", "artifact_names": "list[str]",
                          "file_sha256": "hex64", "outputs": "outputs_map"},
                "list_rules": {"artifact_names": {"min_items": 1, "max_items": 1, "unique": True,
                                                  "all_nonempty_str": True, "first": "publication-candidate"}},
                "output_paths": {"report": cfg["report_rel"]},
            },
            "readback_binding": None,
            "expected_new_files": [{
                "rel": cfg["report_rel"], "bytes": None, "sha256": None, "mode": "0o664",
                "nlink": 1, "nonempty": True, "json_object": True, "json_fixed_fields": report_fixed,
            }],
            "expected_new_dirs": [],
            "allowed_existing_dir_metadata_change": [f"{cfg['source_root']}/orchestration/v2/stage-validation"],
            "required_absent_paths": [cfg["report_rel"], cfg["validated_draft_checkpoint_rel"],
                                      cfg["preview_approval_rel"], cfg["guard_rel"]],
            "required_present_paths": common_present + [cfg["candidate_rel"]],
            "expected_count_delta": {"files": 1, "dirs": 0},
            "expected_effect": "Normal stage_validation CLI with only publication-candidate artifact; actual execution UTC report; no State/checkpoint/artifact write; guard absent.",
            "output_json_check": {
                "rel": cfg["report_rel"], "role": "report",
                "expected_keys": STAGE_REPORT_KEYS,
                "fixed_fields": {k: report_fixed[k] for k in ("schema_version", "check_id", "status", "issue_id",
                                                               "from_state", "to_state", "implementation_commit_sha")},
                "expected_artifact_name": "publication-candidate",
                "expected_artifact_rel": cfg["candidate_rel"],
                "expected_contract": cfg["contract"],
                "expected_production_state": {"path": cfg["state_rel"], "sha256": cfg["state_pin"][1]},
                "expected_production_profile": {"path": cfg["profile_rel"], "sha256": cfg["profile_pin"][1]},
                "stage_timestamp_check": {
                    "precision": "utc_seconds", "report_field": "recorded_at",
                    "summary_field": "report_recorded_at", "window_begin_field": "stage_child_begin_utc",
                    "window_end_field": "stage_child_end_utc", "require_within_supervisor_child_window": True,
                    "forbid_recorded_at": [cfg["old_report_recorded_at"]],
                },
                "forbid_absent_after": forbidden,
            },
            "forbid_absent_after": forbidden,
        }
        steps.extend([candidate_step, stage_step])
    return steps


def build_plan():
    for p in (PLAN_PATH, DATA_PATH, RUN_DIR_PARENT / RUN_DIR_NAME, pathlib.Path(SCRATCH_PATH),
              INITIAL / "independent-confirmation.json", INITIAL / "refusals"):
        if os.path.lexists(p):
            raise RuntimeError(f"planning target already exists: {p}")
    env = verify_environment_full()
    code = _check_code_files()
    steps = _build_steps(env["route_info"])
    preserved = build_preserved_pins()
    plan = {
        "schema": PLAN_SCHEMA,
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH",
        "operation": OPERATION, "scope": SCOPE,
        "paths": {
            "packet": str(PACKET), "candidate_build": str(INITIAL),
            "candidate_work": str(COPY), "plan": str(PLAN_PATH.relative_to(WS)),
            "controller": str(PLANNER_SCRIPT.relative_to(WS)),
            "supervisor": str(SUPERVISOR_SCRIPT.relative_to(WS)),
            "adapter": str(ADAPTER_SCRIPT.relative_to(WS)),
            "prior_reader_validation_packet": str(OLD_VALIDATION),
            "weekly_02_supervisor": str(WEEKLY02.relative_to(WS)),
            "source_operation_supervisor": str(OLD_SUPERVISOR.relative_to(WS)),
            "source_operation_planner": str(OLD_PLANNER.relative_to(WS)),
        },
        "controller": {"path": str(PLANNER_SCRIPT.relative_to(WS)),
                       "bytes": PLANNER_SCRIPT.stat().st_size, "sha256": s256_file(PLANNER_SCRIPT)},
        "supervisor": {
            **code["supervisor"],
            "weekly_02_supervisor_source": code["weekly_02_supervisor_source"],
            "pure_helper_source": code["source_operation_supervisor"],
            "old_runner_execution": False,
        },
        "adapter": {**code["adapter"], "actions": ["build-candidate", "run-stage-validation"],
                    "routes": ["SP-efficient-llm-2026", "2026-W34"]},
        "baseline_worktree": BASE_WT, "baseline_git": BASE_GIT,
        "baseline_state_hashes": env["hashes"],
        "tool_epoch": {"head": HEAD, "head_file_rel": ".git/HEAD", "head_file_content": HEAD + "\n",
                       "shallow": SHALLOW},
        "prior_reader_validation": env["prior"],
        "states": env["states"],
        "seven_cp_inputs": env["seven"],
        "preserved_pins": preserved,
        "route_facts": env["route_info"],
        "source_api_and_cli": env["api"],
        "steps": steps,
        "step_order": [s["key"] for s in steps],
        "execution_contract": {
            "order": ["SP_CANDIDATE", "SP_STAGE_VALIDATION", "W34_CANDIDATE", "W34_STAGE_VALIDATION"],
            "per_step_sequence": [
                "DATA check against exact previous verified post",
                "exclusive marker", "REAL preflight against same exact previous post",
                "child python3 -B -c cwd exact candidate",
                "full inventory post delta/DB/stdout/output-json check",
                "record exact next post",
            ],
            "child_form": "python3 -B -c <code>; cwd exactly candidate-work; no shell; adapter via runpy",
            "independent_timeouts": {"per_child_timeout_sec": 1200, "term_grace_sec": 5, "child_umask": "0o002"},
            "low_priority_nice": 10, "inherited_rlimit_as_bytes": 4 * 1024 ** 3,
            "no_concurrent_heavy_work": True, "serial": True,
            "owned_child_process_group": True,
            "pure_stdlib_runner_supervision": "confirmed weekly-02 pinned pure helpers only; old runner not loaded/called",
            "current_code_no_patches": True,
            "data_real_checks_chained_from_exact_previous_post": True,
            "exclusive_raw_files_per_step": True, "no_retry": True, "no_cleanup": True,
            "preserve_partial_outputs": True, "existing_authority_only": True,
            "no_direct_state_write": True, "no_state_advance": True,
            "no_real_action_during_preparation": True,
            "cli_recorded_at_argument_supplied": False,
            "stage_report_recorded_at_policy": "CLI execution-time UTC bound within actual stage child and supervisor child windows",
            "guard_must_remain_absent": True,
        },
        "run_paths": {"run_dir_parent": str(RUN_DIR_PARENT), "run_dir_prefix": "run-",
                      "expected_run_dir_name": RUN_DIR_NAME, "scratch_path": SCRATCH_PATH, "fresh_only": True},
        "marker_and_raw": {
            "exclusive_markers": [s["raw_files"]["marker"] for s in steps],
            "raw_files": [s["raw_files"] for s in steps],
            "refusals": "notes/rephase-1-publication-candidate-20261227/candidate-build/refusals/refusal-<stage>-<stamp>.json",
            "partials_preserved": True, "cleanup_allowed": False, "retry_allowed": False,
        },
        "confirmation": {
            "required_before_execute": True, "schema_version": CONFIRM_SCHEMA, "status": "PENDING",
            "required_fields": {
                "schema_version": CONFIRM_SCHEMA, "verdict": "PASS",
                "independent_of_author_and_implementer": True,
                "plan_sha256": "<sha256 plan.json>",
                "supervisor_sha256": code["supervisor"]["sha256"],
                "baseline_worktree_inventory_sha256": BASE_WT["inventory_sha256"],
                "baseline_git_inventory_sha256": BASE_GIT["inventory_sha256"],
                "approved_scope": SCOPE, "approved_operation": OPERATION,
                "confirmed_utc": "<UTC ending Z>",
            },
        },
        "boundary": "Prepared only; no project execution/import, adapter/CLI/writer, marker/child, network, Git command or cleanup. Pending independent confirmation and root dispatch.",
    }
    data = (json.dumps(plan, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    fd = os.open(PLAN_PATH, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o664)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise RuntimeError("short write plan")
            off += n
    finally:
        os.close(fd)
    os.chmod(PLAN_PATH, 0o664)
    return {
        "status": plan["status"], "plan_path": str(PLAN_PATH.relative_to(WS)),
        "plan_bytes": len(data), "plan_sha256": s256(data),
        "planner_sha256": plan["controller"]["sha256"],
        "supervisor_sha256": plan["supervisor"]["sha256"],
        "adapter_sha256": plan["adapter"]["sha256"],
        "operation": OPERATION, "scope": SCOPE, "step_order": plan["step_order"],
        "baseline_worktree_inventory_sha256": BASE_WT["inventory_sha256"],
        "baseline_git_inventory_sha256": BASE_GIT["inventory_sha256"],
    }


def _supervisor_self_check():
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    sc = pathlib.Path(f"/tmp/opencode/publication-candidate-build-data-{stamp}")
    if os.path.lexists(sc):
        raise RuntimeError(f"preflight scratch exists: {sc}")
    os.makedirs(sc)
    for d in ("iso-home", "iso-tmp", "iso-xdg"):
        os.mkdir(sc / d)
    env = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
           "HOME": str(sc / "iso-home"), "TMPDIR": str(sc / "iso-tmp"),
           "XDG_CONFIG_HOME": str(sc / "iso-xdg"), "LANG": "C", "LC_ALL": "C",
           "PYTHONDONTWRITEBYTECODE": "1"}
    code = (
        "import importlib.util,json,sys\n"
        "spec=importlib.util.spec_from_file_location('candidate_supervisor_selfcheck',sys.argv[1])\n"
        "mod=importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(mod)\n"
        "print(json.dumps(mod.verify_own_config(),sort_keys=True))\n"
    )
    cmd = ["python3", "-B", "-c", code, str(SUPERVISOR_SCRIPT)]
    proc = subprocess.run(cmd, cwd=str(sc), env=env, capture_output=True, text=True, timeout=60, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"supervisor self-check failed rc={proc.returncode} {proc.stderr[:500]!r}")
    res = json.loads(proc.stdout.strip())
    if not res.get("v5_blocks_verified") or not res.get("old_runner_functions_absent"):
        raise RuntimeError(f"supervisor self-check invalid: {res}")
    if any(os.listdir(sc / d) for d in ("iso-home", "iso-tmp", "iso-xdg")):
        raise RuntimeError("self-check isolated dirs not empty")
    if any(p.name == "__pycache__" or p.suffix == ".pyc" for p in CODE_DIR.rglob("*")):
        raise RuntimeError("self-check wrote bytecode in code dir")
    return {
        "method": "isolated python3 -B importlib load of candidate_supervisor.py + verify_own_config(); no project import/writer/marker/child",
        "command": cmd, "cwd": str(sc), "returncode": proc.returncode,
        "stdout_bytes": len(proc.stdout.encode()), "stdout_sha256": s256(proc.stdout.encode()),
        "stderr_bytes": len(proc.stderr.encode()), "result": res, "passed": True,
    }


def data_preflight():
    if DATA_PATH.exists():
        raise RuntimeError("data-preflight file already exists")
    for p in (RUN_DIR_PARENT / RUN_DIR_NAME, pathlib.Path(SCRATCH_PATH),
              INITIAL / "independent-confirmation.json", INITIAL / "refusals"):
        if os.path.lexists(p):
            raise RuntimeError(f"unexpected existing path before DATA preflight: {p}")
    plan_b = PLAN_PATH.read_bytes()
    plan = _json_doc(plan_b, "plan")
    if plan.get("schema") != PLAN_SCHEMA or plan.get("operation") != OPERATION or plan.get("scope") != SCOPE:
        raise RuntimeError("plan identity/schema mismatch")
    plan_sha = s256(plan_b)
    if plan.get("controller", {}).get("sha256") != s256_file(PLANNER_SCRIPT):
        raise RuntimeError("plan controller pin mismatch")
    if plan.get("supervisor", {}).get("sha256") != s256_file(SUPERVISOR_SCRIPT):
        raise RuntimeError("plan supervisor pin mismatch")
    if plan.get("adapter", {}).get("sha256") != s256_file(ADAPTER_SCRIPT):
        raise RuntimeError("plan adapter pin mismatch")
    if plan.get("supervisor", {}).get("weekly_02_supervisor_source", {}).get("sha256") != WEEKLY02_PIN[1]:
        raise RuntimeError("plan weekly-02 source pin mismatch")
    if plan.get("supervisor", {}).get("pure_helper_source", {}).get("sha256") != OLD_SUPERVISOR_PIN[1]:
        raise RuntimeError("plan pure helper source pin mismatch")
    if plan.get("baseline_worktree") != BASE_WT or plan.get("baseline_git") != BASE_GIT:
        raise RuntimeError("plan baseline pins mismatch")
    if plan.get("confirmation", {}).get("status") != "PENDING" or plan.get("confirmation", {}).get("required_before_execute") is not True:
        raise RuntimeError("plan confirmation status mismatch")
    if not (plan.get("marker_and_raw", {}).get("retry_allowed") is False
            and plan.get("marker_and_raw", {}).get("cleanup_allowed") is False
            and plan.get("marker_and_raw", {}).get("partials_preserved") is True):
        raise RuntimeError("plan retry/cleanup boundary mismatch")
    env = verify_environment_full()
    code = _check_code_files()
    if code["adapter"]["sha256"] != plan.get("adapter", {}).get("sha256"):
        raise RuntimeError("adapter code pin mismatch")
    for key, expected in (("route_facts", env["route_info"]), ("states", env["states"]),
                          ("seven_cp_inputs", env["seven"]), ("source_api_and_cli", env["api"]),
                          ("preserved_pins", env["preserved"]),
                          ("prior_reader_validation", env["prior"]),
                          ("baseline_state_hashes", env["hashes"])):
        if plan.get(key) != expected:
            raise RuntimeError(f"plan {key} differs from verified DATA state")
    if plan.get("tool_epoch") != {"head": HEAD, "head_file_rel": ".git/HEAD",
                                  "head_file_content": HEAD + "\n", "shallow": SHALLOW}:
        raise RuntimeError("plan tool_epoch mismatch")
    steps = plan.get("steps", [])
    expected_keys = ["SP_CANDIDATE", "SP_STAGE_VALIDATION", "W34_CANDIDATE", "W34_STAGE_VALIDATION"]
    if [s.get("key") for s in steps] != expected_keys or plan.get("step_order") != expected_keys:
        raise RuntimeError("plan step order mismatch")
    planned_new = {r["rel"] for st in steps for r in st["expected_new_files"]}
    step_summaries = []
    for s in steps:
        key = s["key"]
        cmd = s["command"]
        code_text = cmd["code"]
        if cmd.get("argv") != ["python3", "-B", "-c", code_text] or cmd.get("cwd") != str(COPY):
            raise RuntimeError(f"step command form mismatch {key}")
        if cmd.get("code_sha256") != s256(code_text.encode()):
            raise RuntimeError(f"step code pin mismatch {key}")
        if cmd.get("timeout_sec") != 1200 or cmd.get("term_grace_sec") != 5 or cmd.get("child_umask") != "0o002":
            raise RuntimeError(f"step timeout/umask mismatch {key}")
        compile(code_text, f"<plan-{key}>", "exec")
        if cmd.get("env_template") != ENV_TEMPLATE:
            raise RuntimeError(f"step env template mismatch {key}")
        route = s["route"]
        cfg = {**ROUTES[route], "issue_id": route}
        if s["kind"] == "candidate_build":
            expected_new = [cfg["candidate_rel"]]
        elif s["kind"] == "stage_validation":
            expected_new = [cfg["report_rel"]]
        else:
            raise RuntimeError(f"step kind mismatch {key}")
        rels = [r["rel"] for r in s["expected_new_files"]]
        if rels != expected_new or s["expected_new_dirs"] != []:
            raise RuntimeError(f"step expected new files mismatch {key}")
        if s["expected_count_delta"] != {"files": 1, "dirs": 0}:
            raise RuntimeError(f"step count delta mismatch {key}")
        for p in s.get("required_absent_paths", []):
            if os.path.lexists(COPY / p):
                raise RuntimeError(f"required-absent path present {key}: {p}")
        for p in s.get("required_present_paths", []):
            if p in planned_new:
                continue
            if p not in env["wt"]["files"] or not (COPY / p).is_file() or (COPY / p).is_symlink():
                raise RuntimeError(f"required-present path missing/alias {key}: {p}")
        if set(s["output_json_check"]["forbid_absent_after"]) != {
                cfg["validated_draft_checkpoint_rel"], cfg["preview_approval_rel"], cfg["guard_rel"]}:
            raise RuntimeError(f"step guard absence set mismatch {key}")
        step_summaries.append({
            "key": key, "kind": s["kind"], "action": s["action"], "route": route,
            "expected_new_files": rels, "expected_new_dirs": [],
            "allowed_existing_dir_metadata_change": s["allowed_existing_dir_metadata_change"],
            "stdout_spec_keys": s["stdout_spec"]["keys"],
            "output_json_check_keys": sorted(s["output_json_check"]),
            "command": {"cwd": cmd["cwd"], "code_sha256": cmd["code_sha256"],
                        "timeout_sec": 1200, "term_grace_sec": 5, "child_umask": "0o002"},
        })
    esc = _supervisor_self_check()
    post_wt, post_git = walk(COPY, True), walk(COPY / ".git", False)
    if post_wt != env["wt"] or post_git != env["git"]:
        raise RuntimeError("candidate-work changed during DATA preflight")
    post_hashes = baseline_state_hashes(post_wt, post_git, s256_file(COPY / ".git/index"))
    if post_hashes != env["hashes"]:
        raise RuntimeError("baseline state hashes changed during DATA preflight")
    out = {
        "schema": DATA_SCHEMA, "status": "DATA_PREFLIGHT_PASS",
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "plan_path": str(PLAN_PATH.relative_to(WS)), "plan_sha256": plan_sha,
        "planner_sha256": s256_file(PLANNER_SCRIPT),
        "supervisor_sha256": s256_file(SUPERVISOR_SCRIPT),
        "adapter_sha256": s256_file(ADAPTER_SCRIPT),
        "operation": OPERATION, "scope": SCOPE, "copy": str(COPY),
        "baseline_worktree": BASE_WT, "baseline_git": BASE_GIT,
        "baseline_checks": env["base"]["checks"],
        "baseline_state_hashes": env["hashes"],
        "prior_reader_validation_confirmed": env["prior"],
        "states": env["states"], "seven_cp_inputs": env["seven"],
        "preserved_pins": env["verified_pins"],
        "source_api_and_cli": env["api"],
        "route_facts": env["route_info"],
        "executor_self_check": esc,
        "step_summaries": step_summaries,
        "data_real_chain": "SP_CANDIDATE -> SP_STAGE_VALIDATION -> W34_CANDIDATE -> W34_STAGE_VALIDATION; each runtime DATA and REAL preflight must equal exact previous verified post; initial baseline pinned here.",
        "markers_created": [], "children_launched": [], "project_imports": [],
        "network": False, "real_writer_executed": False,
        "copy_unchanged_after_data_preflight": True, "git_unchanged_after_data_preflight": True,
        "pre_post_hashes": {
            "worktree_inventory_sha256": post_wt["inventory_sha256"],
            "worktree_content_digest": post_wt["content_digest"],
            "worktree_nodes_meta_digest": post_wt["nodes_meta_digest"],
            "git_inventory_sha256": post_git["inventory_sha256"],
            "git_content_digest": post_git["content_digest"],
            "index_sha256": s256_file(COPY / ".git/index"),
        },
        "boundary": "DATA preflight only; no project import/execution, marker, child, writer or confirmation; plan pending independent confirmation and root dispatch.",
    }
    data = (json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    fd = os.open(DATA_PATH, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o664)
    try:
        off = 0
        while off < len(data):
            n = os.write(fd, data[off:])
            if n <= 0:
                raise RuntimeError("short write data preflight")
            off += n
    finally:
        os.close(fd)
    os.chmod(DATA_PATH, 0o664)
    return {
        "status": "DATA_PREFLIGHT_PASS", "out": str(DATA_PATH.relative_to(WS)),
        "bytes": len(data), "sha256": s256(data), "plan_sha256": plan_sha,
        "planner_sha256": out["planner_sha256"], "supervisor_sha256": out["supervisor_sha256"],
        "adapter_sha256": out["adapter_sha256"],
        "executor_self_check_passed": esc["passed"],
        "markers_created": [], "children_launched": [], "project_imports": [],
        "real_writer_executed": False,
    }


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    sub.add_parser("data-preflight")
    args = ap.parse_args()
    try:
        constraints = apply_constraints()
        helper_info = load_reviewed_planner_helpers()
        out = build_plan() if args.cmd == "plan" else data_preflight()
        out["constraints"] = constraints
        out["reviewed_helper_source"] = helper_info
        print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "STOP_UNEXPECTED_ERROR",
                          "error": f"{type(exc).__name__}: {exc}",
                          "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
