#!/usr/bin/env python3
"""Preparation/plan and DATA preflight for publication-candidate advance-stage.

No project imports/execution, no Git commands, no network/subagents, no runtime
writes. Uses confirmed weekly-02 pure helper blocks for read-only inventory and
the non-writing supervisor self-check/guard check.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import importlib.util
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
INITIAL = PACKET / "advance-v3"
INPUTS_DIR = INITIAL / "inputs"
CODE_DIR = INITIAL / "code"
COPY = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
ADAPTER_SCRIPT = CODE_DIR / "advance_adapter.py"
SUPERVISOR_SCRIPT = CODE_DIR / "advance_supervisor.py"
PLANNER_SCRIPT = pathlib.Path(__file__).resolve()
PLAN_PATH = INITIAL / "plan.json"
DATA_PATH = INITIAL / "data-preflight-advance-stage.json"
WEEKLY02 = WS / "notes/rephase-1-reader-layout-20261226/weekly-02/code/weekly_supervisor.py"
WEEKLY02_PIN = (18824, "9719fb8b476ae52d1960d2b1b6b06b95deaea7d8b23f82df646a9d9493e458c6")
OLD_SUPERVISOR = WS / "notes/rephase-1-reader-layout-20261226/source-operation/code/source_supervisor.py"
OLD_SUPERVISOR_PIN = (53467, "3ec11f40b9cfeea8ff11c459ae4e083226c44a1e454e3b6a62dcabbdcdc86b17")
HEAD = "acde3d9f874bfe7e38babbbf38279c9b3049dcb8"
HISTORICAL_IMPLEMENTATION_SHA = "480823560c0c26ed2e5baa18e0e79a22b2839a27"
SHALLOW = "774dd39a951c9ac3818e83dfffd4c7666efb0a20"
PLAN_SCHEMA = "rephase-1-publication-candidate-advance-stage-v3"
CONFIRM_SCHEMA = "rephase-1-publication-candidate-advance-stage-v3-confirmation-v1"
DATA_SCHEMA = "rephase-1-publication-candidate-advance-stage-v3-data-preflight-v1"
OPERATION = "run-advance-stage-v3-01"
SCOPE = "SP_THEN_W34_NORMAL_ADVANCE_STAGE_VALIDATED_DRAFT_TO_RELEASE_CANDIDATE"
RUN_DIR_NAME = "run-advance-stage-v3-01"
RUN_DIR_PARENT = INITIAL
SCRATCH_PATH = "/tmp/opencode/publication-candidate-advance-stage-v3-01"
CHILD_UMASK = 0o002
SINGLE_TIMEOUT_SEC = 1200
TERM_GRACE_SEC = 5
SP_ID = "SP-efficient-llm-2026"
W34_ID = "2026-W34"
SOURCE_ROUTES = (SP_ID, W34_ID)
CONTRACT_KEYS = (
    "pipeline_contract_version", "pipeline_contract_sha256",
    "quality_contract_version", "quality_contract_sha256",
    "research_profile_version", "research_profile_sha256",
    "publication_profile_version", "publication_profile_sha256",
)
BASE_WT = {
    "files": 12408, "dirs": 283, "total_bytes": 353272829,
    "inventory_sha256": "2d4b3ae2c599e2ce7aed9e74ac31510a9eea73cc9181a8b3422cbc89e1651b79",
    "content_digest": "9d4de47b29f0ca30489dfe2884a4faafc25326d0b59796ef608d02c5e9225268",
    "dirs_digest": "28bc5bd205295e2fe0671d3de8bf522d36e015dfbdff94ec08915a12f7f6ac35",
    "nodes_meta_digest": "cf30bcc8ebf38bfe752550b5737e1afca572a2469f5a3852cd7c79b737c88f4d",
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
    "config/survey-production-v2.json": (19097, "95fe3c283f54b356c02ebcb4964eea02282c239c93d7c7e748f28001fb4d8dc8", "0o664"),
    "schemas/publication-candidate-v2.schema.json": (3301, "a3fe0bc8dc21f79668e7017914f1e14b8933e1fb1cd7826c3a6515e01b42ed59", "0o664"),
    "schemas/survey-production-profile.schema.json": (5241, "6ed6b4987a347bc91ebbaa21b55fc4dbcff86fabc7b1e2f82e1ddb83c51e5e4f", "0o664"),
    "schemas/survey-production-state.schema.json": (7557, "774e5fac94855e58f7e16d6d698d54d4fd37d83aea01c3bbe6eea687094ba8bd", "0o664"),
    "schemas/stage-checkpoint-v2.schema.json": (11682, "a1b97759c36174bb86567952f86729e5d06d4727a9fa0d26afa452cc085a5573", "0o664"),
    "scripts/survey_agent_control_v2.py": (212639, "1d168549035bc232fde7732525e4d292163ce89a14fb2ac6ca6aa9fd009c5be3", "0o664"),
    "scripts/survey_production_v2.py": (58572, "cdc6474b3c46e42ba51559562f925a320f2b64aeefaa866602e218d7fc9052ce", "0o664"),
    "scripts/survey_publication_v2.py": (155658, "705bcee32557a634c229acbbb58c42d8b34babd90d331f442c158ed59a67482d", "0o664"),
    "scripts/survey_stage_validation_v2.py": (113110, "cd0fa5c8a6a0cf590fe01ce5e067936effef0a995241c5dedb8fd4229bf06c3c", "0o664"),
    "scripts/survey_reader_publication_v2.py": (51361, "2713eec45e55e6126ef8642d0890beacc2fcf56f36831b165f5143ea0212aabc", "0o664"),
    "scripts/survey_reader_surface_gate_v2.py": (116372, "1fda4ed21405a21fb3d2dc5ff2529cca2d658debb993e8cf37591294ad612923", "0o664"),
    "scripts/survey_quality_v2.py": (14422, "9492deb010e0273a9b0c5b470b79de6f5fe2b906e4504bdcb67f7bf0add544b5", "0o664"),
    "scripts/survey_schema_v2.py": (12381, "fb246e5187436860db6c43026d7fa92cce12326b62facb5ba556f642fba30153", "0o664"),
    "scripts/survey_research_authority_v2.py": (309483, "fd788b7444e5c38988d9946eec2542e35c5b9671e1bfaf9cddac5420120e5bf1", "0o664"),
    "scripts/survey_publication_set_v2.py": (143853, "08af39f2289cdf080f2db01436ba659c2b68c4e16ff49d42bbd044ec3e2a3775", "0o664"),
    "scripts/survey_drafting_v2.py": (23733, "73f85ef4a349cbe2f6f82668a8b61991794c53525279843e20a11aa39119a532", "0o664"),
    "scripts/survey_review_attention_v2.py": (7796, "10126da7482ff5203aa47663c5795ff96c14a452b67ed60b74d690a86d0e5718", "0o664"),
}
CLAUSE = {
    "pipeline_contract_version": "2.0-rc1",
    "pipeline_contract_sha256": "3adfbda22131eac4017ef867aef2ebb2f346f884731c4ea8343e9062392eabd5",
    "quality_contract_version": "2.0-rc1",
    "quality_contract_sha256": "b5b955d524fb438c0f1b2c9490bea1da2083e79028d67a55ca424bbfc20f2958",
}
SP_CONTRACT = {
    **CLAUSE,
    "research_profile_version": "2.0-rc1",
    "research_profile_sha256": "0f575e6d97caec72b2bf8b7f6b78a562d97ca67b2071193417b968ba3d73e6e8",
    "publication_profile_version": "2.0-rc1",
    "publication_profile_sha256": "a6859559dd1b9d42ab8fb4402b74b7bdd8611dbe65c8e02a7b022b545c20f4eb",
}
W34_CONTRACT = {
    **CLAUSE,
    "research_profile_version": "2.0-rc1",
    "research_profile_sha256": "666f8a064b190ffd35216e26d6fdf2dd0fa932cac7b1b0d6448e262ded77b9a8",
    "publication_profile_version": "2.0-rc1",
    "publication_profile_sha256": "99adff93ff443e02bdcce639ce5fc4d4c959ee45a804da70efc4277db57fdddb",
}
OLD_FAILED_W34_REPORT = (
    "sources/2026-W34/orchestration/v2/stage-validation/"
    "stage-validation-publication-candidate-W34.json"
)
W34_V02_REPORT = (
    "sources/2026-W34/orchestration/v2/stage-validation/"
    "stage-validation-weekly-validation-02-W34.json"
)
W34_V03_REPORT = (
    "sources/2026-W34/orchestration/v2/stage-validation/"
    "stage-validation-weekly-validation-03-W34.json"
)
CB_RUN_REL = "notes/rephase-1-publication-candidate-20261227/candidate-build/run-candidate-build-01/run-evidence.json"
CB_RUN_PIN = (85559, "62ceb0369254e1c36381fa6564d1346ba24c8922aba510ae236d49972c5b7e79")
W04_RUN_REL = "notes/rephase-1-publication-candidate-20261227/weekly-validation-04/run-weekly-validation-04/run-evidence.json"
W04_RUN_PIN = (45182, "e4b640c50d74066f23c774eccbedd587f6a05ba75c2fdecce817b80b7a660dbf")
REQUIREMENT_PINS = {
    "astra_advance": {
        "rel": "notes/rephase-1-publication-candidate-20261227/astra-advance.md",
        "bytes": 1438, "sha256": "6e609221ef851c320256d373ecd8e667001b1e4f8db2c8c59a43ae785e8a92b9",
        "mode": "0o664", "section": "§9", "status": "PREPARED_INSTRUCTION"},
    "astra_resolution": {
        "rel": "notes/rephase-1-publication-candidate-20261227/astra-resolution.md",
        "bytes": 5491, "sha256": "2c296648ef12363ae4b3fafbac1fceec15f29aed87a2c205e23be37d3c4ee3e8",
        "mode": "0o664", "section": "§7", "status": "FINAL_IMMUTABLE"},
    "astra_continuation": {
        "rel": "notes/rephase-1-publication-candidate-20261227/astra-continuation.md",
        "bytes": 923, "sha256": "85426fea73c8deb4b7ed5d743f26b72522157dd7200a8ffe77bbf1f3880afb99",
        "mode": "0o664", "section": "§8", "status": "IMMUTABLE"},
    "astra_advance_correction": {
        "rel": "notes/rephase-1-publication-candidate-20261227/astra-advance-correction.md",
        "bytes": 797, "sha256": "84db4d8871c70c0b64970812eae06d508865059408b3f4e254e9de3e2d594650",
        "mode": "0o664", "section": "§10", "status": "FINAL_IMMUTABLE"},
    "independent_advance_plan": {
        "rel": "notes/rephase-1-publication-candidate-20261227/independent-advance-plan.md",
        "bytes": 10114, "sha256": "b0d11295a251e7bc69483fc319de189b1e0956a21206825185ac183a1afff458",
        "mode": "0o664", "section": "finding", "status": "INDEPENDENT_REVIEW"},
    "astra_advance_order": {
        "rel": "notes/rephase-1-publication-candidate-20261227/astra-advance-order.md",
        "bytes": 681, "sha256": "42f38631741991aa58158fb1bbbac6e302ed0733b6424479d7398d7d2d6b7334",
        "mode": "0o664", "section": "§11", "status": "FINAL_IMMUTABLE"},
}
PRESERVED_ABSENT_PATHS = [
    "notes/rephase-1-publication-candidate-20261227/weekly-validation-02/run-weekly-validation-02",
    "notes/rephase-1-publication-candidate-20261227/weekly-validation-02/refusals",
    "/tmp/opencode/publication-candidate-weekly-validation-02",
    "notes/rephase-1-publication-candidate-20261227/advance/run-advance-stage-01",
    "notes/rephase-1-publication-candidate-20261227/advance/refusals",
    "notes/rephase-1-publication-candidate-20261227/advance/independent-confirmation.json",
    "/tmp/opencode/publication-candidate-advance-stage-01",
    "notes/rephase-1-publication-candidate-20261227/advance-v2/data-preflight-advance-stage.json",
    "notes/rephase-1-publication-candidate-20261227/advance-v2/run-advance-stage-v2-01",
    "notes/rephase-1-publication-candidate-20261227/advance-v2/refusals",
    "notes/rephase-1-publication-candidate-20261227/advance-v2/independent-confirmation.json",
    "/tmp/opencode/publication-candidate-advance-stage-v2-01",
]
SP_W34_INFO = {
    SP_ID: {
        "short": "SP", "issue_id": SP_ID, "research_profile": "THEMATIC",
        "publication_profile": "LONGFORM_SPECIAL", "page_count": 65,
        "survey_root": "surveys/special/efficient-llm-2026",
        "profile_rel": f"sources/{SP_ID}/production-profile.json",
        "profile_pin": (13748, "aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45"),
        "profile_mode": "0o664",
        "state_rel": f"sources/{SP_ID}/production-state.json",
        "state_pin": (5992, "a3c06fe2262f12a095a9f818b39fec846b99e376757b58ba5b11bf191390d63f"),
        "state_mode": "0o664",
        "before_state_file_rel": "notes/rephase-1-publication-candidate-20261227/advance-v3/inputs/SP-before-state.json",
        "before_state_file_pin": (5992, "a3c06fe2262f12a095a9f818b39fec846b99e376757b58ba5b11bf191390d63f"),
        "review_input_file_rel": "notes/rephase-1-publication-candidate-20261227/advance-v3/inputs/SP-reviews.json",
        "review_input_file_pin": (1023, "4bd921bc19c2e5cadfb20298764167b46325db1b810c18536afab1fdf28d2ab4"),
        "review_input_rel": f"sources/{SP_ID}/orchestration/v2/stage-reviews/publication-candidate-advance-stage-SP.json",
        "review_input_bytes": 1023,
        "review_input_sha256": "4bd921bc19c2e5cadfb20298764167b46325db1b810c18536afab1fdf28d2ab4",
        "review_input_mode": "0o664",
        "report_rel": f"sources/{SP_ID}/orchestration/v2/stage-validation/stage-validation-publication-candidate-SP.json",
        "report_pin": (1518, "3a51ba8d64d531d1f99c501a0487492292a66864888e4398346d242db72cbbdd"),
        "report_recorded_at": "2026-12-27T02:29:47Z",
        "validation_checkpoint_rel": f"sources/{SP_ID}/orchestration/v2/checkpoints/DRAFT_COMPLETE.json",
        "validation_checkpoint_pin": (3865, "ca2fcb24be66ad65077356e609d8f013089ec3f3793c9f45a9c4772d5e9601ea"),
        "validation_checkpoint_recorded_at": "2026-12-26T18:41:50Z",
        "old_validation_report_rel": f"sources/{SP_ID}/orchestration/v2/stage-validation/stage-validation-post-build-v2-SP.json",
        "old_validation_report_pin": (2782, "6cbdf56e3ee9b8caa44bc4dae90a6d5ccf01f3bbedf0539bc2e18d0d96588b5b"),
        "prearch_record_rel": f"sources/{SP_ID}/research/v2/acceptance-revisions/sp-repaired-20261112-r2/checkpoint/record.json",
        "prearch_record_sha": "2a528ed533010da6acc9efaef0e24fb59be62417724b00919e0c2f6983fec9f5",
        "candidate_rel": f"sources/{SP_ID}/publication/v2/publication-candidate-v2.json",
        "candidate_pin": (1596, "040d75a3271d26484d084e1378c8158056b6c28d7736bc9d540547685408c495"),
        "candidate_mode": "0o664",
        "candidate_self_sha": "7310162545df8720013ba49733b163d9ad63cb3d17a34799034fbddb6f401afd",
        "contract": SP_CONTRACT,
        "orchestrator_version": "survey-production-core-v2/0.15-postintegration-transport-thematic",
        "checkpoint_rel": f"sources/{SP_ID}/orchestration/v2/checkpoints/VALIDATED_DRAFT.json",
        "guard_rel": f"sources/{SP_ID}/orchestration/v2/acceptance-revision.guard.json",
        "preview_approval_rel": f"sources/{SP_ID}/gates/publication-preview-approval.json",
        "summary": "SP-efficient-llm-2026 VALIDATED_DRAFT->RELEASE_CANDIDATE: normal advance-stage from actual publication-candidate CORE_STAGE_CONTRACT report with one exact publication-candidate artifact; validation provenance preserved and Preview pending; no Preview approval, Human decision or publication action.",
        "expected_control": {"lifecycle_state": "RELEASE_CANDIDATE", "next_action": "PUBLICATION_PREVIEW",
                             "terminal_reason": "HUMAN_GATE_REACHED"},
        "approval_pins": {
            f"sources/{SP_ID}/gates/architecture-approval.json": (700, "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54"),
            f"sources/{SP_ID}/gates/review-index.json": (388, "03d06ca184cd944f75bea1f4bb90ba7f944ea9881512d767bf06dec7e6867938"),
            f"sources/{SP_ID}/gates/reviews/architecture-r1.json": (1605, "fc842409cc96bf15a473584d82db751bbdbc4a44aa26ea3193783e37951bb035"),
            f"sources/{SP_ID}/gates/reviews/approvals/architecture-r1.json": (700, "472d89baee47c290db61df39da74f829cdc0cc682f4547bfce1585e5e36c2c54"),
        },
        "artifacts": {
            "publication-pdf": {"rel": "surveys/special/efficient-llm-2026/main.pdf", "bytes": 748333, "sha256": "347e0dd18f35b55ac88cee053c038390eff46ca37941ff07ebaad62349203a93", "mode": "0o664"},
            "quality-regression-bundle": {"rel": f"sources/{SP_ID}/publication/v2/quality-regression-bundle-v2.json", "bytes": 3531, "sha256": "6a53599fe88848836e480dac39251d52d8d5c2c8ce4ef4f33c18fd9df20f6a62", "mode": "0o664"},
            "reader-manuscript": {"rel": f"sources/{SP_ID}/publication/v2/reader-manuscript-v2.json", "bytes": 20387, "sha256": "1561b7a1c4e128607cc5634fe2f1a815dfeb1597619fb0558219a05d3044100e", "mode": "0o664"},
            "reader-surface-gate": {"rel": f"sources/{SP_ID}/publication/v2/reader-surface-gate-v2.json", "bytes": 7476, "sha256": "4a5019396d31373f6aabab8b36756c420451de3a51867adc4b9a577409417e7f", "mode": "0o664"},
            "semantic-review": {"rel": f"sources/{SP_ID}/publication/v2/semantic-editorial-review-v2.json", "bytes": 32716, "sha256": "37d9bcd0330fa51eb16a2ba65753cc9217ab9e4262d7be232067ee1726ba5ad0", "mode": "0o664"},
            "validated-source": {"rel": "surveys/special/efficient-llm-2026/main.tex", "bytes": 251038, "sha256": "be39d51810c060da3502fa4db4d85ac654ce76f6242177dfb9ca3f86b93680e3", "mode": "0o644"},
            "visual-review": {"rel": f"sources/{SP_ID}/publication/v2/visual-review-v2.json", "bytes": 11970, "sha256": "ceded8aef5893ad82f92fd0347c47b25fb8acedf00ce32b4dc2ab3cfe303a0d0", "mode": "0o664"},
            "publication-candidate": {"rel": f"sources/{SP_ID}/publication/v2/publication-candidate-v2.json", "bytes": 1596, "sha256": "040d75a3271d26484d084e1378c8158056b6c28d7736bc9d540547685408c495", "mode": "0o664"},
        },
    },
    W34_ID: {
        "short": "W34", "issue_id": W34_ID, "research_profile": "WEEKLY",
        "publication_profile": "WEEKLY_MAGAZINE", "page_count": 15,
        "survey_root": "surveys/weekly/2026-W34",
        "profile_rel": f"sources/{W34_ID}/production-profile.json",
        "profile_pin": (2371, "2a8c3089cec29eb64e121cdf0429eed38670df704ebe955079751198557cfeb1"),
        "profile_mode": "0o664",
        "state_rel": f"sources/{W34_ID}/production-state.json",
        "state_pin": (5823, "196c3bf82e5ab24383498e5d37abeb3ed37a017cb0492c81d7ffa47d4f4a5083"),
        "state_mode": "0o664",
        "before_state_file_rel": "notes/rephase-1-publication-candidate-20261227/advance-v3/inputs/W34-before-state.json",
        "before_state_file_pin": (5823, "196c3bf82e5ab24383498e5d37abeb3ed37a017cb0492c81d7ffa47d4f4a5083"),
        "review_input_file_rel": "notes/rephase-1-publication-candidate-20261227/advance-v3/inputs/W34-reviews.json",
        "review_input_file_pin": (983, "e6bec9e2ddc01bab0eb98dd6a1d1700493ef1bf248df9202881b60e67b18d7b3"),
        "review_input_rel": f"sources/{W34_ID}/orchestration/v2/stage-reviews/publication-candidate-advance-stage-W34.json",
        "review_input_bytes": 983,
        "review_input_sha256": "e6bec9e2ddc01bab0eb98dd6a1d1700493ef1bf248df9202881b60e67b18d7b3",
        "review_input_mode": "0o664",
        "report_rel": f"sources/{W34_ID}/orchestration/v2/stage-validation/stage-validation-weekly-validation-04-W34.json",
        "report_pin": (1466, "4d32b1205c696560de3bf9fcb651056a3d8c8585bef0ea2d112f74994878b585"),
        "report_recorded_at": "2026-12-27T03:48:39Z",
        "validation_checkpoint_rel": f"sources/{W34_ID}/orchestration/v2/checkpoints/DRAFT_COMPLETE.json",
        "validation_checkpoint_pin": (3715, "8d0925ddea0e9953f0f4358a4236be76bbcc21d96e1043e0ecc9609b034dbfdc"),
        "validation_checkpoint_recorded_at": "2026-12-26T18:43:42Z",
        "old_validation_report_rel": f"sources/{W34_ID}/orchestration/v2/stage-validation/stage-validation-post-build-v2-W34.json",
        "old_validation_report_pin": (2656, "fca07ec7c1ce9c71b7f9e1792b62985c8637f6784c318a14d186bd77cfcaa6eb"),
        "prearch_record_rel": f"sources/{W34_ID}/research/v2/acceptance-revisions/w34-repaired-20261112-r2/checkpoint/record.json",
        "prearch_record_sha": "73ab28ea79da8bb13d7083d30eda7fa3188f060f0dbaa96a65e2407daae3ac48",
        "candidate_rel": f"sources/{W34_ID}/publication/v2/publication-candidate-v2.json",
        "candidate_pin": (1506, "24dd3b1a87141be987472e7b06c193216d8c2dfd9abde1fb6e1ed60f6010da2c"),
        "candidate_mode": "0o664",
        "candidate_self_sha": "a7e56cf09b14712328849819d6c1501592ec761207b64a81e601f07c013016a9",
        "contract": W34_CONTRACT,
        "orchestrator_version": "survey-production-core-v2/0.15-postintegration-transport-thematic",
        "checkpoint_rel": f"sources/{W34_ID}/orchestration/v2/checkpoints/VALIDATED_DRAFT.json",
        "guard_rel": f"sources/{W34_ID}/orchestration/v2/acceptance-revision.guard.json",
        "preview_approval_rel": f"sources/{W34_ID}/gates/publication-preview-approval.json",
        "summary": "2026-W34 VALIDATED_DRAFT->RELEASE_CANDIDATE: normal advance-stage from actual weekly-validation-04 CORE_STAGE_CONTRACT report with one exact publication-candidate artifact; validation provenance preserved and Preview pending; no Preview approval, Human decision or publication action.",
        "expected_control": {"lifecycle_state": "RELEASE_CANDIDATE", "next_action": "PUBLICATION_PREVIEW",
                             "terminal_reason": "HUMAN_GATE_REACHED"},
        "approval_pins": {
            f"sources/{W34_ID}/gates/architecture-approval.json": (674, "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065"),
            f"sources/{W34_ID}/gates/review-index.json": (362, "c33cd6a2ef0a604dba35b8db22e7839851c0400fcef03b6bc10e2b9bd16f6486"),
            f"sources/{W34_ID}/gates/reviews/architecture-r1.json": (1514, "d2c3e5e1fd23dcd5a809effa7e9928bccdf981861b1205548f74172eb744d326"),
            f"sources/{W34_ID}/gates/reviews/approvals/architecture-r1.json": (674, "55b39bc15cb7b92336eee5ddf8a07f6a968f46975d2ea2d68c31fb8bf36b7065"),
        },
        "artifacts": {
            "publication-pdf": {"rel": "surveys/weekly/2026-W34/main.pdf", "bytes": 380581, "sha256": "ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b", "mode": "0o664"},
            "quality-regression-bundle": {"rel": f"sources/{W34_ID}/publication/v2/quality-regression-bundle-v2.json", "bytes": 2729, "sha256": "cde895e877660aabc154fece4a4b3d3163f548e3165dc71a29af88e193ace6b1", "mode": "0o664"},
            "reader-manuscript": {"rel": f"sources/{W34_ID}/publication/v2/reader-manuscript-v2.json", "bytes": 18053, "sha256": "06cea6777da59bf855b2861347e05d9f171e3ee29370c3777f623fbcdd2ba5a7", "mode": "0o664"},
            "reader-surface-gate": {"rel": f"sources/{W34_ID}/publication/v2/reader-surface-gate-v2.json", "bytes": 11899, "sha256": "b671d1d83de137e7957021b84fd596aa92a59537f046c85e6079a3a764bf65b2", "mode": "0o664"},
            "semantic-review": {"rel": f"sources/{W34_ID}/publication/v2/semantic-editorial-review-v2.json", "bytes": 20508, "sha256": "66b41c5b8058ab633ff27faaa335194e6d912fa645f0e8b04370b6fb30650b0b", "mode": "0o664"},
            "validated-source": {"rel": "surveys/weekly/2026-W34/main.tex", "bytes": 54260, "sha256": "72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19", "mode": "0o664"},
            "visual-review": {"rel": f"sources/{W34_ID}/publication/v2/visual-review-v2.json", "bytes": 6623, "sha256": "2e8d74307a4f01625cb392d880498eddee16c07899f8e2fbffb8b0e4aa862203", "mode": "0o664"},
            "publication-candidate": {"rel": f"sources/{W34_ID}/publication/v2/publication-candidate-v2.json", "bytes": 1506, "sha256": "24dd3b1a87141be987472e7b06c193216d8c2dfd9abde1fb6e1ed60f6010da2c", "mode": "0o664"},
        },
    },
}
_LOADED = {}


def _sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def _s256_file(p):
    h = hashlib.sha256()
    with pathlib.Path(p).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _strict_json(data, label):
    def hook(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj:
                raise RuntimeError(f"{label}: duplicate key {k!r}")
            obj[k] = v
        return obj
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=hook)
    except Exception as exc:
        raise RuntimeError(f"{label}: invalid JSON {exc}") from exc


def _verify_pin(base, rel, pin, label):
    p = pathlib.Path(base) / rel
    st = os.lstat(p)
    b = p.read_bytes()
    mode = oct(stat.S_IMODE(st.st_mode))
    if p.is_symlink() or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise RuntimeError(f"{label} type/symlink/nlink mismatch: {rel}")
    if len(b) != pin[0] or _sha_bytes(b) != pin[1]:
        raise RuntimeError(f"{label} pin mismatch: {rel}")
    if len(pin) > 2 and mode != pin[2]:
        raise RuntimeError(f"{label} mode mismatch: {rel}")
    return {"rel": rel, "bytes": len(b), "sha256": _sha_bytes(b), "mode": mode}


def _load_pinned_module(path, pin, name):
    p = pathlib.Path(path)
    if p.is_symlink() or not p.is_file():
        raise RuntimeError(f"pinned module missing/symlink: {p}")
    b = p.read_bytes()
    if (len(b), _sha_bytes(b)) != tuple(pin):
        raise RuntimeError(f"pinned module mismatch: {p}")
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _weekly02():
    if "weekly02" not in _LOADED:
        mod = _load_pinned_module(WEEKLY02, WEEKLY02_PIN, "confirmed_weekly02_supervisor")
        info = mod.verify_own_config()
        if not info.get("v5_blocks_verified") or not info.get("old_runner_functions_absent"):
            raise RuntimeError("weekly-02 helper verification failed")
        _LOADED["weekly02"] = mod
    return _LOADED["weekly02"]


def _adapter():
    if "adapter" not in _LOADED:
        text = ADAPTER_SCRIPT.read_text(encoding="utf-8")
        tree = ast.parse(text)
        top_imports = []
        for node in tree.body:
            if isinstance(node, ast.Import):
                top_imports.extend(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                top_imports.append(node.module or "")
        allowed = {"__future__", "argparse", "copy", "datetime", "hashlib", "json",
                   "os", "pathlib", "stat", "subprocess", "sys"}
        if set(top_imports) - allowed:
            raise RuntimeError(f"adapter top-level non-stdlib imports: {sorted(set(top_imports) - allowed)}")
        if ("--recorded" + "-at") in text or ("--implementation" + "-sha") in text:
            raise RuntimeError("adapter must not supply fixed CLI timestamp/implementation flags")
        mod = _load_pinned_module(ADAPTER_SCRIPT, (ADAPTER_SCRIPT.stat().st_size, _s256_file(ADAPTER_SCRIPT)),
                                  "publication_candidate_advance_adapter")
        _LOADED["adapter"] = mod
        _LOADED["adapter_info"] = {
            "path": str(ADAPTER_SCRIPT.relative_to(WS)),
            "bytes": ADAPTER_SCRIPT.stat().st_size, "sha256": _s256_file(ADAPTER_SCRIPT),
            "top_level_imports": sorted(top_imports),
        }
    return _LOADED["adapter"]


def _aggregate_file_hash(root, paths):
    digest = hashlib.sha256()
    for rel in sorted(paths):
        p = root / rel
        if p.is_symlink() or not p.is_file():
            raise RuntimeError(f"contract file missing/symlink: {rel}")
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        digest.update(p.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def _sha256_object(value):
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return _sha_bytes(payload)


def _contract_identity(root, cfg, research_profile, publication_profile):
    research = cfg["research_profiles"].get(research_profile)
    publication = cfg["publication_profiles"].get(publication_profile)
    if research is None or publication is None:
        raise RuntimeError("unknown profile in contract computation")
    pipeline = list(cfg["contract_files"]["pipeline"])
    pipeline.extend(["config/survey-production-v2.json",
                     "schemas/survey-production-profile.schema.json",
                     "schemas/survey-production-state.schema.json"])
    return {
        "pipeline_contract_version": cfg["pipeline_contract_version"],
        "pipeline_contract_sha256": _aggregate_file_hash(root, pipeline),
        "quality_contract_version": cfg["quality_contract_version"],
        "quality_contract_sha256": _aggregate_file_hash(root, cfg["contract_files"]["quality"]),
        "research_profile_version": research["version"],
        "research_profile_sha256": _sha256_object({"name": research_profile, "contract": research}),
        "publication_profile_version": publication["version"],
        "publication_profile_sha256": _sha256_object({"name": publication_profile, "contract": publication}),
    }


def _fn_sig(path, name):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    tree = ast.parse(text, filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return ([a.arg for a in node.args.args], [a.arg for a in node.args.kwonlyargs], ast.unparse(node.args))
    raise RuntimeError(f"function missing {path}:{name}")


def _dict_keys_for_assign(path, func_name, target_name):
    tree = ast.parse(pathlib.Path(path).read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == func_name:
            for sub in ast.walk(node):
                if isinstance(sub, ast.Assign) and len(sub.targets) == 1 \
                        and isinstance(sub.targets[0], ast.Name) and sub.targets[0].id == target_name \
                        and isinstance(sub.value, ast.Dict):
                    keys = []
                    for k in sub.value.keys:
                        if not isinstance(k, ast.Constant) or not isinstance(k.value, str):
                            return None
                        keys.append(k.value)
                    return keys
    return None


def _dict_keys_for_nested(path, func_name, target_name, nested_key):
    tree = ast.parse(pathlib.Path(path).read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == func_name:
            for sub in ast.walk(node):
                if isinstance(sub, ast.Assign) and len(sub.targets) == 1 \
                        and isinstance(sub.targets[0], ast.Name) and sub.targets[0].id == target_name \
                        and isinstance(sub.value, ast.Dict):
                    for k, v in zip(sub.value.keys, sub.value.values):
                        if isinstance(k, ast.Constant) and k.value == nested_key and isinstance(v, ast.Dict):
                            keys = []
                            for nk in v.keys:
                                if not isinstance(nk, ast.Constant) or not isinstance(nk.value, str):
                                    return None
                                keys.append(nk.value)
                            return keys
    return None


def _history_row_keys(path, func_name):
    tree = ast.parse(pathlib.Path(path).read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == func_name:
            for sub in ast.walk(node):
                if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr == "append" \
                        and sub.args and isinstance(sub.args[0], ast.Dict):
                    keys = []
                    for k in sub.args[0].keys:
                        if not isinstance(k, ast.Constant) or not isinstance(k.value, str):
                            return None
                        keys.append(k.value)
                    return keys
    return None


def _return_dict_keys(path, func_name):
    tree = ast.parse(pathlib.Path(path).read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == func_name:
            for sub in ast.walk(node):
                if isinstance(sub, ast.Return) and isinstance(sub.value, ast.Dict):
                    keys = []
                    for k in sub.value.keys:
                        if not isinstance(k, ast.Constant) or not isinstance(k.value, str):
                            return None
                        keys.append(k.value)
                    return keys
    return None


def _append_dict_keys(path, func_name, attr_name="append"):
    tree = ast.parse(pathlib.Path(path).read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == func_name:
            for sub in ast.walk(node):
                if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) \
                        and sub.func.attr == attr_name and sub.args \
                        and isinstance(sub.args[0], ast.Dict):
                    keys = []
                    for k in sub.args[0].keys:
                        if not isinstance(k, ast.Constant) or not isinstance(k.value, str):
                            return None
                        keys.append(k.value)
                    return keys
    return None


def _preserved_rel_set():
    rels = set(SOURCE_PINS)
    for issue, short in ((SP_ID, "SP"), (W34_ID, "W34")):
        info = SP_W34_INFO[issue]
        src = f"sources/{issue}"
        survey = info["survey_root"]
        rels.update([
            info["profile_rel"],
            f"{src}/architecture-v2.json",
            f"{src}/architecture-review-summary-v2.json",
            f"{src}/architecture-review-attention-v2.json",
            info["validation_checkpoint_rel"],
            f"{src}/publication/v2/interactive-semantic-publication-input.json",
            f"{src}/publication/v2/validated-source-manifest.json",
            f"{src}/publication/v2/reader-surface-semantic-review-v2.json",
            f"{src}/publication/v2/reader-surface-input-v2.json",
            info["old_validation_report_rel"],
            info["report_rel"],
            info["prearch_record_rel"],
            f"{survey}/main.tex", f"{survey}/references.bib", f"{survey}/jgaisurvey.sty",
            f"{survey}/main.pdf", f"{survey}/main.log", f"{survey}/main.pdf.sha256",
        ])
        rels.update(info["approval_pins"])
        rels.update(v["rel"] for v in info["artifacts"].values())
        quality_dir = COPY / f"{src}/publication/v2/quality"
        if quality_dir.is_symlink() or not quality_dir.is_dir():
            raise RuntimeError(f"quality dir missing/symlink: {quality_dir}")
        for p in sorted(quality_dir.iterdir()):
            if p.is_symlink() or not p.is_file():
                raise RuntimeError(f"unexpected quality entry: {p}")
            rels.add(str(p.relative_to(COPY)))
    return sorted(rels)


def _compute_preserved_pins():
    pins = {}
    for rel in _preserved_rel_set():
        p = COPY / rel
        st = os.lstat(p)
        b = p.read_bytes()
        if p.is_symlink() or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            raise RuntimeError(f"preserved pin source mode/type mismatch: {rel}")
        pins[rel] = {"rel": rel, "bytes": len(b), "mode": oct(stat.S_IMODE(st.st_mode)),
                     "sha256": _sha_bytes(b)}
    return pins


def _compute_prior_evidence():
    out = {}
    if not PACKET.is_dir():
        raise RuntimeError("packet missing")
    for p in sorted(PACKET.rglob("*")):
        rel_parts = p.relative_to(PACKET).parts
        if rel_parts and rel_parts[0] == "advance-v3":
            continue
        if not p.is_file():
            continue
        rel = str(p.relative_to(WS))
        st = os.lstat(p)
        b = p.read_bytes()
        if p.is_symlink() or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            raise RuntimeError(f"prior evidence type mismatch: {rel}")
        out[rel] = {"rel": rel, "bytes": len(b), "mode": oct(stat.S_IMODE(st.st_mode)),
                    "sha256": _sha_bytes(b)}
    if not out:
        raise RuntimeError("no prior evidence files found")
    return out


def _verify_requirements_and_prior():
    for label, spec in REQUIREMENT_PINS.items():
        _verify_pin(WS, spec["rel"], (spec["bytes"], spec["sha256"], spec["mode"]),
                    f"requirement {label}")
    prior = _compute_prior_evidence()
    for label, spec in prior.items():
        _verify_pin(WS, spec["rel"], (spec["bytes"], spec["sha256"], spec["mode"]),
                    f"prior evidence {label}")
    for raw in PRESERVED_ABSENT_PATHS:
        p = pathlib.Path(raw) if pathlib.Path(raw).is_absolute() else WS / raw
        if os.path.lexists(p):
            raise RuntimeError(f"preserved-absent path present: {raw}")
    return prior

def _verify_source_facts():
    agent_f = COPY / "scripts/survey_agent_control_v2.py"
    prod_f = COPY / "scripts/survey_production_v2.py"
    stage_f = COPY / "scripts/survey_stage_validation_v2.py"
    cfg_f = COPY / "config/survey-production-v2.json"
    files = {"agent": agent_f, "production": prod_f, "stage": stage_f, "config": cfg_f}
    data = {k: v.read_bytes() for k, v in files.items()}
    text = {k: b.decode("utf-8") for k, b in data.items()}
    cfg = _strict_json(data["config"], "production config")
    expected_sigs = {
        "build_stage_checkpoint": (["repo_root", "cfg", "state_path", "artifacts", "reviews_path",
                                   "summary", "recorded_at", "implementation_sha"], []),
        "advance_with_checkpoint": (["repo_root", "cfg", "state_path", "checkpoint_path"], []),
        "_load_reviews": (["repo_root", "path"], []),
        "validate_agent_state": (["repo_root", "cfg", "state"], []),
        "_validate_stage_artifacts": (["repo_root", "cfg", "state", "profile", "artifacts"], []),
        "_validate_core_stage_report": (["repo_root", "cfg", "state", "artifact_rows", "reviews"],
                                        ["state_path", "expected_contract", "expected_implementation_sha"]),
        "derive_control_fields": (["state", "cfg"], []),
        "refresh_state_control": (["state", "cfg"], []),
        "contract_identity": (["repo_root", "cfg", "research_profile", "publication_profile"], []),
    }
    sigs = {}
    for name, (exp_args, exp_kw) in expected_sigs.items():
        f = agent_f if name in ("build_stage_checkpoint", "advance_with_checkpoint", "_load_reviews",
                                "validate_agent_state", "_validate_stage_artifacts",
                                "_validate_core_stage_report") else prod_f
        args, kw, sig = _fn_sig(f, name)
        if args != exp_args or kw != exp_kw:
            raise RuntimeError(f"API signature mismatch {name}: args={args} kwonly={kw}")
        sigs[name] = {"module": "agent" if f == agent_f else "production",
                      "args": args, "kwonly": kw, "signature": sig}
    facts = {
        "agent_now_utc": "def _now() -> datetime:\n    return datetime.now(timezone.utc)" in text["agent"],
        "agent_cli_actual_now_fallback":
            "core.parse_instant(args.recorded_at) if args.recorded_at else _now()" in text["agent"],
        "agent_checkpoint_recorded_at": '"recorded_at": core.iso_utc(recorded_at)' in text["agent"],
        "agent_checkpoint_write": "core.write_json(path, payload)" in text["agent"],
        "agent_state_write": "core.write_json(state_path, updated)" in text["agent"],
        "agent_history_append": 'updated["history"].append({' in text["agent"],
        "agent_history_row_fields": all(x in text["agent"] for x in (
            '"from": current,', '"to": stage["next_state"],',
            '"recorded_at": record["recorded_at"],',
            '"repository_commit_sha": current_impl,')),
        "agent_review_allowed_fields":
            'allowed = {"check_id", "kind", "executor", "evidence", "result_path"}' in text["agent"],
        "agent_review_rejects_unsupported": "if set(row) - allowed:" in text["agent"],
        "agent_review_status_pass": '"status": "PASS",' in text["agent"],
        "agent_review_deterministic_result_path": 'if kind == "DETERMINISTIC":' in text["agent"],
        "agent_review_no_status_from_caller": (
            'allowed = {"check_id", "kind", "executor", "evidence", "result_path"}' in text["agent"]
            and '"status": "PASS",' in text["agent"]),
        "agent_summary_required":
            'if not isinstance(summary, str) or not summary.strip():\n        raise AgentControlError("Stage Checkpoint summary required")' in text["agent"],
        "agent_checkpoints_payload": '"checkpoints": list(stage.get("checkpoints", []))' in text["agent"],
        "agent_checkpoint_loop": 'for checkpoint in stage.get("checkpoints", []):' in text["agent"],
        "agent_advance_validation": all(x in text["agent"] for x in (
            'if set(record["checkpoints"]) != set(stage.get("checkpoints", [])):',
            'if record["issue_id"] != state["issue_id"] or record["from_state"] != state["lifecycle_state"] or record["to_state"] != stage["next_state"]:',
            'if record["contract"] != current_contract:',
            'if record["implementation"]["repository_commit_sha"] != current_impl')),
        "agent_advance_history": 'updated["history"].append({' in text["agent"],
        "agent_refresh_control": "updated = core.refresh_state_control(updated, cfg)" in text["agent"],
        "agent_cli_stdout_state": '"state": str(state_path.relative_to(root))' in text["agent"],
        "agent_cli_stdout_checkpoint": '"checkpoint": str(checkpoint.relative_to(root))' in text["agent"],
        "agent_cli_stdout_lifecycle": '"lifecycle_state": state["lifecycle_state"]' in text["agent"],
        "agent_cli_stdout_next_action": '"next_action": state["next_action"]' in text["agent"],
        "agent_cli_stdout_terminal": '"terminal_reason": state["terminal_reason"]' in text["agent"],
        "agent_cli_stdout_indent2": "}, indent=2))" in text["agent"],
        "production_iso_utc_seconds":
            'return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")' in text["production"],
        "production_json_bytes":
            'return (json.dumps(data, ensure_ascii=False, indent=2) + "\\n").encode("utf-8")' in text["production"],
        "production_write_json": "path.write_bytes(json_bytes(data))" in text["production"],
        "production_gate_at_state":
            'gate = cfg["orchestration"]["gate_at_state"].get(lifecycle)' in text["production"],
        "production_human_gate_reached":
            'if status == "pending":\n            return gate, "HUMAN_GATE_REACHED"' in text["production"],
        "production_refresh_control": all(x in text["production"] for x in (
            "def refresh_state_control(state: dict[str, Any], cfg: dict[str, Any]) -> dict[str, Any]:",
            'updated["next_action"] = action', 'updated["terminal_reason"] = terminal')),
        "production_rev_parse_head": '["git", "rev-parse", "HEAD"]' in text["production"],
        "stage_report_check_id": '"check_id": "CORE_STAGE_CONTRACT"' in text["stage"],
        "stage_report_status": '"status": "PASS"' in text["stage"],
        "stage_report_from_state": '"from_state": state["lifecycle_state"]' in text["stage"],
        "stage_report_to_state": '"to_state": cfg["orchestration"]["stage_plan"][state["lifecycle_state"]]["next_state"]' in text["stage"],
        "stage_report_impl_from_repo_head": "current_impl = core.repository_commit_sha(repo_root)" in text["stage"],
        "stage_report_recorded_at": '"recorded_at": core.iso_utc(recorded_at)' in text["stage"],
        "stage_required_current_validated_draft": '"VALIDATED_DRAFT": {"publication-candidate"}' in text["stage"],
        "stage_cli_actual_utc": "datetime.now(timezone.utc)" in text["stage"],
    }
    payload_keys = _dict_keys_for_assign(agent_f, "build_stage_checkpoint", "payload")
    implementation_keys = _dict_keys_for_nested(agent_f, "build_stage_checkpoint", "payload", "implementation")
    history_keys = _history_row_keys(agent_f, "advance_with_checkpoint")
    contract_keys = _return_dict_keys(prod_f, "contract_identity")
    authority_keys = _return_dict_keys(agent_f, "_authority")
    review_row_keys = _append_dict_keys(agent_f, "_load_reviews")
    expected_payload_keys = [
        "schema_version", "issue_id", "from_state", "to_state", "checkpoints",
        "recorded_at", "implementation", "contract", "artifacts", "reviews", "summary"]
    expected_impl_keys = ["repository_commit_sha", "orchestrator_version"]
    expected_history_keys = ["from", "to", "recorded_at", "repository_commit_sha"]
    expected_contract_keys = list(CONTRACT_KEYS)
    expected_authority_keys = ["path", "sha256"]
    expected_review_row_keys = ["check_id", "kind", "status", "executor", "evidence", "result"]
    if payload_keys != expected_payload_keys:
        raise RuntimeError(f"build_stage_checkpoint payload key order mismatch: {payload_keys}")
    if implementation_keys != expected_impl_keys:
        raise RuntimeError(f"implementation key order mismatch: {implementation_keys}")
    if history_keys != expected_history_keys:
        raise RuntimeError(f"history row key order mismatch: {history_keys}")
    if contract_keys != expected_contract_keys:
        raise RuntimeError(f"contract_identity key order mismatch: {contract_keys}")
    if authority_keys != expected_authority_keys:
        raise RuntimeError(f"_authority key order mismatch: {authority_keys}")
    if review_row_keys != expected_review_row_keys:
        raise RuntimeError(f"_load_reviews row key order mismatch: {review_row_keys}")
    if 'artifact_rows = [_named_authority(repo_root, name, path) for name, path in sorted(artifacts.items())]' not in text["agent"]:
        raise RuntimeError("artifact rows not sorted by artifact name")
    if 'return {"name": name, **_authority(repo_root, path, f"stage artifact {name}")}' not in text["agent"]:
        raise RuntimeError("_named_authority row key order missing")
    stage_cfg = cfg["orchestration"]["stage_plan"].get("VALIDATED_DRAFT", {})
    expected_stage = {
        "action_kind": "LOCAL_SCRIPT", "handler": "stage:publication-candidate",
        "validator": "validate:publication-candidate", "validator_version": "2.0-rc1",
        "handoff_required": False, "next_state": "RELEASE_CANDIDATE", "checkpoints": [],
        "artifacts": [{"name": "publication-candidate",
                       "path": "{source_root}/publication/v2/publication-candidate-v2.json"}],
    }
    if stage_cfg != expected_stage:
        raise RuntimeError("config stage plan VALIDATED_DRAFT mismatch")
    gate_at = cfg["orchestration"].get("gate_at_state", {})
    if gate_at.get("RELEASE_CANDIDATE") != "PUBLICATION_PREVIEW" \
            or gate_at.get("ARCHITECTURE_ESTABLISHED") != "ARCHITECTURE_REVIEW":
        raise RuntimeError("config gate_at_state mismatch")
    state_auth = cfg.get("state_authority", {})
    if (state_auth.get("authoritative_filename") != "production-state.json"
            or state_auth.get("profile_filename") != "production-profile.json"
            or state_auth.get("architecture_approval_path") != "gates/architecture-approval.json"
            or state_auth.get("publication_preview_approval_path") != "gates/publication-preview-approval.json"
            or state_auth.get("agent_checkpoint_dir") != "orchestration/v2/checkpoints"):
        raise RuntimeError("state_authority config mismatch")
    schema = _strict_json((COPY / "schemas/publication-candidate-v2.schema.json").read_bytes(),
                          "candidate schema")
    if schema.get("properties", {}).get("status", {}).get("const") != "READY_FOR_PUBLICATION_PREVIEW":
        raise RuntimeError("candidate schema status const mismatch")
    config_facts = {
        "orchestrator_version": cfg["orchestrator_version"],
        "stage_plan_validated_draft": expected_stage,
        "gate_at_state_release_candidate": gate_at["RELEASE_CANDIDATE"],
        "gate_at_state_architecture_established": gate_at["ARCHITECTURE_ESTABLISHED"],
        "state_authority": state_auth,
        "candidate_schema_status_const": "READY_FOR_PUBLICATION_PREVIEW",
        "required_current_validated_draft": ["publication-candidate"],
        "status": "checked",
    }
    if not all(facts.values()):
        raise RuntimeError(f"actual source semantics facts failed: {[k for k, v in facts.items() if not v]}")
    return {
        "files": {k: {"path": str(v.relative_to(WS)), "bytes": len(data[k]),
                      "sha256": _sha_bytes(data[k])} for k, v in files.items()},
        "signatures": sigs, "source_facts": facts, "config_facts": config_facts,
        "payload_key_order": payload_keys, "implementation_key_order": implementation_keys,
        "history_row_key_order": history_keys,
        "contract_key_order": contract_keys,
        "authority_key_order": authority_keys,
        "review_row_key_order": review_row_keys,
        "artifact_row_key_order": ["name", "path", "sha256"],
        "result_key_order": ["path", "sha256"],
        "artifact_rows_sorted_by_name": True,
    }

def _verify_routes(A, wt):
    cfg_doc = _strict_json((COPY / "config/survey-production-v2.json").read_bytes(), "production config")
    if A.REPO_ROOT.resolve() != COPY.resolve() or A.WS.resolve() != WS.resolve() \
            or A.PACKET.resolve() != PACKET.resolve() or A.ADVANCE_DIR.resolve() != INITIAL.resolve() \
            or A.INPUTS_DIR.resolve() != INPUTS_DIR.resolve():
        raise RuntimeError("adapter path constants mismatch")
    if A.EXPECTED_COMMIT_SHA != HEAD \
            or A.HISTORICAL_IMPLEMENTATION_SHA != HISTORICAL_IMPLEMENTATION_SHA \
            or set(A.ROUTES) != {SP_ID, W34_ID} or set(A.ACTIONS) != {"advance-stage"}:
        raise RuntimeError("adapter global constants/route/action mismatch")
    reserved_names = {
        "VALIDATED_DRAFT.json", "publication-preview-approval.json",
        "publication-candidate-advance-stage-SP.json",
        "publication-candidate-advance-stage-W34.json",
        "stage-validation-publication-candidate-W34.json",
        "stage-validation-weekly-validation-02-W34.json",
        "stage-validation-weekly-validation-03-W34.json",
    }
    hits = [p for p in wt["files"] if pathlib.Path(p).name in reserved_names]
    if hits:
        raise RuntimeError(f"unmatched slot basenames present in worktree: {hits[:5]}")
    route_facts = {}
    for route in SOURCE_ROUTES:
        info = SP_W34_INFO[route]
        cfg = A.ROUTES[route]
        short = info["short"]
        if cfg["short"] != short:
            raise RuntimeError("adapter short route mismatch")
        for key in ("research_profile", "publication_profile", "page_count", "profile_rel",
                    "state_rel", "before_state_file_rel", "review_input_file_rel",
                    "review_input_rel", "review_input_bytes", "review_input_sha256",
                    "review_input_mode", "report_rel", "report_recorded_at",
                    "validation_checkpoint_rel", "validation_checkpoint_recorded_at",
                    "prearch_record_rel", "prearch_record_sha", "checkpoint_rel",
                    "guard_rel", "preview_approval_rel", "summary", "orchestrator_version",
                    "profile_mode", "state_mode"):
            if cfg.get(key) != info[key]:
                raise RuntimeError(f"adapter route {key} mismatch {route}")
        for key in ("profile_pin", "state_pin", "before_state_file_pin", "review_input_file_pin",
                    "report_pin", "validation_checkpoint_pin"):
            if list(cfg[key]) != list(info[key]):
                raise RuntimeError(f"adapter route {key} pin mismatch {route}")
        if cfg["contract"] != info["contract"] or cfg["expected_control"] != info["expected_control"]:
            raise RuntimeError(f"adapter route contract/control mismatch {route}")
        if {k: list(v) for k, v in cfg["approval_pins"].items()} != \
                {k: list(v) for k, v in info["approval_pins"].items()}:
            raise RuntimeError(f"adapter approval pins mismatch {route}")
        if cfg["artifact_refs"] != {"publication-candidate": {
                "path": info["candidate_rel"], "bytes": info["candidate_pin"][0],
                "sha256": info["candidate_pin"][1], "mode": info["candidate_mode"]}}:
            raise RuntimeError(f"adapter artifact refs mismatch {route}")
        profile = _strict_json((COPY / cfg["profile_rel"]).read_bytes(), f"{route} profile")
        if (profile.get("issue_id") != route
                or profile.get("research_profile") != cfg["research_profile"]
                or profile.get("publication_profile") != cfg["publication_profile"]):
            raise RuntimeError(f"profile identity mismatch {route}")
        _verify_pin(COPY, cfg["profile_rel"], (cfg["profile_pin"][0], cfg["profile_pin"][1],
                                               cfg["profile_mode"]), f"{short} profile")
        _verify_pin(COPY, cfg["state_rel"], (cfg["state_pin"][0], cfg["state_pin"][1],
                                             cfg["state_mode"]), f"{short} state")
        state_b = (COPY / cfg["state_rel"]).read_bytes()
        snap_p = WS / cfg["before_state_file_rel"]
        snap_b = snap_p.read_bytes()
        if snap_p.is_symlink() or not snap_p.is_file() \
                or (len(snap_b), _sha_bytes(snap_b)) != tuple(cfg["before_state_file_pin"]) \
                or snap_b != state_b:
            raise RuntimeError(f"before-State snapshot mismatch {route}")
        state = _strict_json(state_b, "Production State")
        if (state.get("schema_version") != "2.0-rc1" or state.get("issue_id") != route
                or state.get("research_profile") != cfg["research_profile"]
                or state.get("publication_profile") != cfg["publication_profile"]):
            raise RuntimeError(f"pre-State identity mismatch {route}")
        if (state.get("lifecycle_state") != "VALIDATED_DRAFT"
                or state.get("next_action") != "stage:publication-candidate"
                or state.get("terminal_reason") is not None):
            raise RuntimeError(f"pre-State transition fields mismatch {route}")
        if state.get("profile") != {"path": cfg["profile_rel"], "sha256": cfg["profile_pin"][1]}:
            raise RuntimeError(f"pre-State profile ref mismatch {route}")
        contract = _contract_identity(COPY, cfg_doc, cfg["research_profile"], cfg["publication_profile"])
        if list(contract) != list(CONTRACT_KEYS):
            raise RuntimeError(f"computed contract key order mismatch {route}")
        if contract != cfg["contract"] or state.get("contract") != contract:
            raise RuntimeError(f"contract identity mismatch {route}")
        if state.get("implementation") != {
                "repository_commit_sha": HISTORICAL_IMPLEMENTATION_SHA,
                "orchestrator_version": cfg["orchestrator_version"]}:
            raise RuntimeError(f"pre-State historical implementation mismatch {route}")
        if state.get("human_gates") != {"architecture_review": "approved",
                                        "publication_preview": "pending"}:
            raise RuntimeError(f"pre-State Human gates mismatch {route}")
        approval_rel = f"sources/{route}/gates/architecture-approval.json"
        approval_pin = info["approval_pins"][approval_rel]
        if state.get("human_gate_provenance") != {
                "architecture_review": {"path": approval_rel, "sha256": approval_pin[1]},
                "publication_preview": None}:
            raise RuntimeError(f"pre-State Human gate provenance mismatch {route}")
        if state.get("target_gate") != "ARCHITECTURE_REVIEW" \
                or state.get("exception_gate") != {"status": "inactive", "reason": None} \
                or state.get("publication_revalidation_provenance") is not None:
            raise RuntimeError(f"pre-State auxiliary fields mismatch {route}")
        expected_mc = {
            "discovery": "passed", "screening": "passed", "evidence": "passed",
            "materiality": "passed", "completeness": "passed", "selection": "passed",
            "architecture": "passed", "draft": "passed", "validation": "passed",
            "publication_preview": "pending", "freeze": "pending", "release": "pending"}
        if state.get("machine_checkpoints") != expected_mc:
            raise RuntimeError(f"pre-State machine_checkpoints mismatch {route}")
        prov = state.get("checkpoint_provenance", {})
        if prov.get("validation") != {"path": cfg["validation_checkpoint_rel"],
                                      "sha256": cfg["validation_checkpoint_pin"][1]}:
            raise RuntimeError(f"pre-State validation provenance mismatch {route}")
        for key in ("evidence", "materiality", "completeness"):
            if prov.get(key) != {"path": cfg["prearch_record_rel"],
                                 "sha256": cfg["prearch_record_sha"]}:
                raise RuntimeError(f"pre-State {key} provenance mismatch {route}")
        if prov.get("publication_preview") is not None or prov.get("freeze") is not None \
                or prov.get("release") is not None or "VALIDATED_DRAFT" in prov:
            raise RuntimeError(f"pre-State provenance extra mismatch {route}")
        expected_last = {
            "from": "DRAFT_COMPLETE", "to": "VALIDATED_DRAFT",
            "recorded_at": cfg["validation_checkpoint_recorded_at"],
            "repository_commit_sha": HEAD}
        if not isinstance(state.get("history"), list) or len(state["history"]) != 8 \
                or state["history"][-1] != expected_last:
            raise RuntimeError(f"pre-State history mismatch {route}")
        for rel, pin in cfg["approval_pins"].items():
            _verify_pin(COPY, rel, (pin[0], pin[1], "0o664"), f"{short} approval authority")
        _verify_pin(COPY, cfg["validation_checkpoint_rel"],
                    (cfg["validation_checkpoint_pin"][0], cfg["validation_checkpoint_pin"][1], "0o664"),
                    f"{short} validation checkpoint")
        _verify_pin(COPY, info["old_validation_report_rel"],
                    (info["old_validation_report_pin"][0], info["old_validation_report_pin"][1], "0o664"),
                    f"{short} old validation report")
        prearch_st = os.lstat(COPY / cfg["prearch_record_rel"])
        _verify_pin(COPY, cfg["prearch_record_rel"],
                    (prearch_st.st_size, cfg["prearch_record_sha"], "0o664"),
                    f"{short} prearch record")
        report_summary, report_doc = A.validate_report(route)
        if report_doc.get("contract") != contract:
            raise RuntimeError(f"report contract mismatch {route}")
        for name, spec in info["artifacts"].items():
            _verify_pin(COPY, spec["rel"], (spec["bytes"], spec["sha256"], spec["mode"]),
                        f"{short} artifact {name}")
        cand = _strict_json((COPY / cfg["artifact_refs"]["publication-candidate"]["path"]).read_bytes(),
                            f"{short} candidate")
        if set(cand) != {"schema_version", "issue_id", "publication_profile", "status",
                         "reader_manuscript", "source", "pdf", "quality_bundle",
                         "semantic_review", "visual_review", "candidate_sha256"}:
            raise RuntimeError(f"candidate keys mismatch {route}")
        if (cand.get("schema_version") != "2.0-rc1" or cand.get("issue_id") != route
                or cand.get("publication_profile") != cfg["publication_profile"]
                or cand.get("status") != "READY_FOR_PUBLICATION_PREVIEW"):
            raise RuntimeError(f"candidate fixed fields mismatch {route}")

        def aref(name):
            spec = info["artifacts"][name]
            return {"path": spec["rel"], "sha256": spec["sha256"], "byte_count": spec["bytes"]}

        expected_refs = {
            "reader_manuscript": aref("reader-manuscript"),
            "source": aref("validated-source"),
            "pdf": {"storage": "REPOSITORY_FILE", **aref("publication-pdf"),
                    "page_count": info["page_count"], "actions_artifact": None},
            "quality_bundle": aref("quality-regression-bundle"),
            "semantic_review": aref("semantic-review"),
            "visual_review": aref("visual-review"),
        }
        for k, v in expected_refs.items():
            if cand.get(k) != v:
                raise RuntimeError(f"candidate {k} authority mismatch {route}")
        base = {k: v for k, v in cand.items() if k != "candidate_sha256"}
        if cand.get("candidate_sha256") != info["candidate_self_sha"] \
                or cand.get("candidate_sha256") != _LOADED["weekly02"].jdigest(base):
            raise RuntimeError(f"candidate internal self digest mismatch {route}")
        if cand.get("candidate_sha256") == info["candidate_pin"][1]:
            raise RuntimeError(f"candidate file sha equals self digest {route}")
        cp_doc = _strict_json((COPY / cfg["validation_checkpoint_rel"]).read_bytes(),
                              f"{short} DRAFT_COMPLETE checkpoint")
        if (cp_doc.get("schema_version") != "2.0-rc1" or cp_doc.get("issue_id") != route
                or cp_doc.get("from_state") != "DRAFT_COMPLETE"
                or cp_doc.get("to_state") != "VALIDATED_DRAFT"
                or cp_doc.get("checkpoints") != ["validation"]
                or cp_doc.get("recorded_at") != cfg["validation_checkpoint_recorded_at"]
                or cp_doc.get("implementation") != {
                    "repository_commit_sha": HEAD,
                    "orchestrator_version": cfg["orchestrator_version"]}
                or cp_doc.get("contract") != contract):
            raise RuntimeError(f"DRAFT_COMPLETE checkpoint fields mismatch {route}")
        cp_artifacts = [{"name": n, "path": info["artifacts"][n]["rel"],
                         "sha256": info["artifacts"][n]["sha256"]}
                        for n in sorted(info["artifacts"]) if n != "publication-candidate"]
        if cp_doc.get("artifacts") != cp_artifacts:
            raise RuntimeError(f"DRAFT_COMPLETE checkpoint artifacts mismatch {route}")
        cprev = cp_doc.get("reviews")
        if not isinstance(cprev, list) or len(cprev) != 1 or not isinstance(cprev[0], dict):
            raise RuntimeError(f"DRAFT_COMPLETE checkpoint review mismatch {route}")
        rv = cprev[0]
        if (set(rv) != {"check_id", "kind", "status", "executor", "evidence", "result"}
                or rv.get("check_id") != "CORE_STAGE_CONTRACT"
                or rv.get("kind") != "DETERMINISTIC" or rv.get("status") != "PASS"
                or rv.get("executor") != f"scripts.survey_stage_validation_v2@{HEAD}"
                or not isinstance(rv.get("evidence"), str) or not rv["evidence"].strip()
                or rv.get("result") != {"path": info["old_validation_report_rel"],
                                        "sha256": info["old_validation_report_pin"][1]}):
            raise RuntimeError(f"DRAFT_COMPLETE checkpoint review mismatch {route}")
        old_rep = _strict_json((COPY / info["old_validation_report_rel"]).read_bytes(),
                               f"{short} old validation report")
        if (old_rep.get("schema_version") != "2.0-rc1" or old_rep.get("check_id") != "CORE_STAGE_CONTRACT"
                or old_rep.get("status") != "PASS" or old_rep.get("issue_id") != route
                or old_rep.get("from_state") != "DRAFT_COMPLETE"
                or old_rep.get("to_state") != "VALIDATED_DRAFT"
                or old_rep.get("implementation_commit_sha") != HEAD
                or old_rep.get("contract") != contract
                or old_rep.get("artifacts") != cp_artifacts):
            raise RuntimeError(f"old validation report fields mismatch {route}")
        input_file_p = WS / cfg["review_input_file_rel"]
        input_file_b = input_file_p.read_bytes()
        if input_file_p.is_symlink() \
                or (len(input_file_b), _sha_bytes(input_file_b)) != tuple(cfg["review_input_file_pin"]):
            raise RuntimeError(f"review input file pin mismatch {route}")
        normalized, review_doc, review_bytes = A.validate_review_input(route)
        if len(review_bytes) != cfg["review_input_bytes"] \
                or _sha_bytes(review_bytes) != cfg["review_input_sha256"]:
            raise RuntimeError(f"review input values mismatch {route}")
        target = COPY / cfg["review_input_rel"]
        if os.path.lexists(target):
            raise RuntimeError(f"review input target already present {route}: {cfg['review_input_rel']}")
        parent = target.parent
        pst = os.lstat(parent)
        if parent.is_symlink() or not stat.S_ISDIR(pst.st_mode) or oct(stat.S_IMODE(pst.st_mode)) != "0o775":
            raise RuntimeError(f"review input parent missing/symlink/mode {route}")
        checkpoint = COPY / cfg["checkpoint_rel"]
        if os.path.lexists(checkpoint):
            raise RuntimeError(f"canonical checkpoint already present {route}")
        cst = os.lstat(checkpoint.parent)
        if checkpoint.parent.is_symlink() or not stat.S_ISDIR(cst.st_mode) \
                or oct(stat.S_IMODE(cst.st_mode)) != "0o775":
            raise RuntimeError(f"checkpoint parent missing/symlink/mode {route}")
        if os.path.lexists(COPY / cfg["guard_rel"]) or os.path.lexists(COPY / cfg["preview_approval_rel"]):
            raise RuntimeError(f"guard/preview approval present {route}")
        for rel in (OLD_FAILED_W34_REPORT, W34_V02_REPORT, W34_V03_REPORT):
            if os.path.lexists(COPY / rel):
                raise RuntimeError(f"old absent report slot present {route}: {rel}")
        if pathlib.Path(cfg["checkpoint_rel"]).name in [pathlib.Path(p).name for p in wt["files"]]:
            raise RuntimeError(f"checkpoint basename already present in worktree {route}")
        expected_stdout_obj = A.expected_cli_stdout_obj(route)
        expected_stdout_b = A.expected_cli_stdout_bytes(route)
        expected_stdout_expected = {
            "state": cfg["state_rel"], "checkpoint": cfg["checkpoint_rel"],
            "lifecycle_state": cfg["expected_control"]["lifecycle_state"],
            "next_action": cfg["expected_control"]["next_action"],
            "terminal_reason": cfg["expected_control"]["terminal_reason"],
        }
        if expected_stdout_obj != expected_stdout_expected:
            raise RuntimeError(f"expected stdout object mismatch {route}")
        sample_cp = A.expected_checkpoint_bytes(route, "2026-12-27T00:00:00Z", normalized)
        sample_cp_obj = _strict_json(sample_cp, f"{short} sample checkpoint")
        if (list(sample_cp_obj) != ["schema_version", "issue_id", "from_state", "to_state",
                                    "checkpoints", "recorded_at", "implementation", "contract",
                                    "artifacts", "reviews", "summary"]
                or sample_cp_obj.get("checkpoints") != []
                or sample_cp_obj.get("from_state") != "VALIDATED_DRAFT"
                or sample_cp_obj.get("to_state") != "RELEASE_CANDIDATE"
                or sample_cp_obj.get("artifacts") != [{
                    "name": "publication-candidate",
                    "path": cfg["artifact_refs"]["publication-candidate"]["path"],
                    "sha256": cfg["artifact_refs"]["publication-candidate"]["sha256"]}]
                or sample_cp_obj.get("summary") != cfg["summary"]):
            raise RuntimeError(f"expected checkpoint sample mismatch {route}")
        sample_state = A.expected_state_bytes(route, state_b, "2026-12-27T00:00:00Z", sample_cp)
        sample_state_obj = _strict_json(sample_state, f"{short} sample state")
        if (sample_state_obj.get("lifecycle_state") != "RELEASE_CANDIDATE"
                or sample_state_obj.get("next_action") != "PUBLICATION_PREVIEW"
                or sample_state_obj.get("terminal_reason") != "HUMAN_GATE_REACHED"
                or sample_state_obj.get("checkpoint_provenance") != state.get("checkpoint_provenance")
                or sample_state_obj.get("machine_checkpoints") != state.get("machine_checkpoints")
                or sample_state_obj.get("human_gates") != state.get("human_gates")
                or sample_state_obj.get("human_gate_provenance") != state.get("human_gate_provenance")
                or len(sample_state_obj.get("history", [])) != 9
                or sample_state_obj["history"][-1] != {
                    "from": "VALIDATED_DRAFT", "to": "RELEASE_CANDIDATE",
                    "recorded_at": "2026-12-27T00:00:00Z", "repository_commit_sha": HEAD}):
            raise RuntimeError(f"expected state sample mismatch {route}")
        required_present = sorted(set([
            info["profile_rel"], info["state_rel"], info["report_rel"],
            info["validation_checkpoint_rel"], info["prearch_record_rel"],
            info["old_validation_report_rel"], info["candidate_rel"],
            *info["approval_pins"].keys(), *[v["rel"] for v in info["artifacts"].values()],
        ]))
        route_facts[route] = {
            "issue_id": route, "short": short,
            "research_profile": cfg["research_profile"],
            "publication_profile": cfg["publication_profile"],
            "page_count": info["page_count"],
            "profile_rel": cfg["profile_rel"], "profile_pin": list(cfg["profile_pin"]),
            "profile_mode": cfg["profile_mode"],
            "state_rel": cfg["state_rel"], "state_pin": list(cfg["state_pin"]),
            "state_mode": cfg["state_mode"],
            "before_state_file": {"path": cfg["before_state_file_rel"],
                                  "bytes": len(snap_b), "sha256": _sha_bytes(snap_b)},
            "review_input_file": {"path": cfg["review_input_file_rel"],
                                  "bytes": len(input_file_b), "sha256": _sha_bytes(input_file_b)},
            "review_input": {"rel": cfg["review_input_rel"], "bytes": len(review_bytes),
                             "sha256": cfg["review_input_sha256"], "mode": cfg["review_input_mode"]},
            "normalized_reviews": normalized,
            "report_rel": cfg["report_rel"], "report_pin": list(cfg["report_pin"]),
            "report_recorded_at": report_doc["recorded_at"],
            "validation_checkpoint_rel": cfg["validation_checkpoint_rel"],
            "validation_checkpoint_pin": list(cfg["validation_checkpoint_pin"]),
            "validation_checkpoint_recorded_at": cfg["validation_checkpoint_recorded_at"],
            "prearch_record_rel": cfg["prearch_record_rel"],
            "prearch_record_sha": cfg["prearch_record_sha"],
            "artifacts": [{"name": n, "path": info["artifacts"][n]["rel"],
                           "bytes": info["artifacts"][n]["bytes"],
                           "sha256": info["artifacts"][n]["sha256"],
                           "mode": info["artifacts"][n]["mode"]}
                          for n in sorted(info["artifacts"])],
            "contract": {k: contract[k] for k in CONTRACT_KEYS},
            "expected_commit_sha": A.EXPECTED_COMMIT_SHA,
            "orchestrator_version": cfg["orchestrator_version"],
            "checkpoint_rel": cfg["checkpoint_rel"],
            "guard_rel": cfg["guard_rel"],
            "preview_approval_rel": cfg["preview_approval_rel"],
            "summary": cfg["summary"],
            "expected_post_control": cfg["expected_control"],
            "expected_cli_stdout": expected_stdout_obj,
            "expected_cli_stdout_bytes": len(expected_stdout_b),
            "expected_cli_stdout_sha256": _sha_bytes(expected_stdout_b),
            "expected_history_entry": {
                "from": "VALIDATED_DRAFT", "to": "RELEASE_CANDIDATE",
                "recorded_at_source": "checkpoint.recorded_at",
                "repository_commit_sha": A.EXPECTED_COMMIT_SHA,
            },
            "approval_pins": {rel: list(pin) for rel, pin in sorted(cfg["approval_pins"].items())},
            "required_present_paths": required_present,
            "expected_checkpoint_keys": list(sample_cp_obj.keys()),
            "expected_checkpoint_checkpoints": [],
            "expected_state_validation_provenance_preserved": True,
            "expected_state_preview_pending": True,
        }
    return route_facts, {
        "production_config": {
            "path": str((COPY / "config/survey-production-v2.json").relative_to(WS)),
            "bytes": len((COPY / "config/survey-production-v2.json").read_bytes()),
            "sha256": _s256_file(COPY / "config/survey-production-v2.json"),
            "orchestrator_version": cfg_doc["orchestrator_version"],
        },
    }

def _verify_baseline(H, A):
    wt = H.walk_tree(COPY, True)
    git = H.walk_tree(COPY / ".git", False)
    idx = COPY / ".git/index"
    idx_b = idx.read_bytes()
    idx_st = os.lstat(idx)
    checks = {
        "worktree_weekly_validation_04_post": all([
            wt["count"] == BASE_WT["files"], wt["dir_count"] == BASE_WT["dirs"],
            wt["total_bytes"] == BASE_WT["total_bytes"],
            wt["inventory_sha256"] == BASE_WT["inventory_sha256"],
            wt["content_digest"] == BASE_WT["content_digest"],
            wt["dirs_digest"] == BASE_WT["dirs_digest"],
            wt["nodes_meta_digest"] == BASE_WT["nodes_meta_digest"],
        ]),
        "git_transfer_post": all([
            git["count"] == BASE_GIT["files"], git["dir_count"] == BASE_GIT["dirs"],
            git["total_bytes"] == BASE_GIT["total_bytes"],
            git["inventory_sha256"] == BASE_GIT["inventory_sha256"],
            git["content_digest"] == BASE_GIT["content_digest"],
            git["dirs_digest"] == BASE_GIT["dirs_digest"],
            git["nodes_meta_digest"] == BASE_GIT["nodes_meta_digest"],
        ]),
        "git_index": (_sha_bytes(idx_b) == BASE_GIT["index_sha256"]
                      and len(idx_b) == BASE_GIT["index_bytes"]
                      and oct(stat.S_IMODE(idx_st.st_mode)) == BASE_GIT["index_mode"]
                      and idx_st.st_nlink == 1),
        "no_bad": not wt["bad"] and not git["bad"],
        "nlink1": all(r["nlink"] == 1 for r in wt["files"].values())
                   and all(r["nlink"] == 1 for r in git["files"].values()),
        "dirs_775": all(m == "0o775" for m in wt["dir_modes"].values())
                    and all(m == "0o775" for m in git["dir_modes"].values()),
        "no_pycache": not any("__pycache__" in p.split("/") or p.endswith(".pyc")
                              for p in wt["files"]),
        "no_commondir_alternates_worktrees": not os.path.lexists(COPY / ".git/commondir")
        and not os.path.lexists(COPY / ".git/objects/info/alternates")
        and not os.path.lexists(COPY / ".git/worktrees"),
        "no_index_lock": not os.path.lexists(COPY / ".git/index.lock"),
        "head_expected": (COPY / ".git/HEAD").read_text() == HEAD + "\n",
        "shallow_expected": (COPY / ".git/shallow").read_text().strip() == SHALLOW,
    }
    if not all(checks.values()):
        raise RuntimeError(f"baseline checks failed: {[k for k, v in checks.items() if not v]}")
    cb_b = (WS / CB_RUN_REL).read_bytes()
    if (len(cb_b), _sha_bytes(cb_b)) != CB_RUN_PIN:
        raise RuntimeError("candidate-build run evidence pin mismatch")
    cb_doc = _strict_json(cb_b, "candidate-build run evidence")
    if (cb_doc.get("status") != "FAILED" or cb_doc.get("operation") != "run-candidate-build-01"
            or cb_doc.get("completed_steps") != ["SP_CANDIDATE", "SP_STAGE_VALIDATION", "W34_CANDIDATE"]
            or cb_doc.get("failure_step") != "W34_STAGE_VALIDATION"):
        raise RuntimeError("candidate-build run evidence fields mismatch")
    for step_key, route, rel, pin in (
            ("SP_CANDIDATE", SP_ID, SP_W34_INFO[SP_ID]["candidate_rel"], SP_W34_INFO[SP_ID]["candidate_pin"]),
            ("SP_STAGE_VALIDATION", SP_ID, SP_W34_INFO[SP_ID]["report_rel"], SP_W34_INFO[SP_ID]["report_pin"]),
            ("W34_CANDIDATE", W34_ID, SP_W34_INFO[W34_ID]["candidate_rel"], SP_W34_INFO[W34_ID]["candidate_pin"])):
        st = cb_doc["steps"].get(step_key) or {}
        if st.get("status") != "PASS":
            raise RuntimeError(f"candidate-build step not PASS {step_key}")
        nf = st.get("post", {}).get("new_files", [])
        if len(nf) != 1 or nf[0].get("rel") != rel or nf[0].get("bytes") != pin[0] \
                or nf[0].get("sha256") != pin[1] or nf[0].get("mode") != "0o664":
            raise RuntimeError(f"candidate-build output mismatch {step_key}")
        if st.get("post", {}).get("changed_existing_files") != []:
            raise RuntimeError(f"candidate-build unexpected changed file {step_key}")
        ch = st.get("child") or {}
        if (ch.get("returncode") != 0 or ch.get("timed_out") is not False
                or ch.get("timeout_sec") != 1200 or ch.get("term_grace_sec") != 5):
            raise RuntimeError(f"candidate-build child record mismatch {step_key}")
    if os.path.lexists(COPY / OLD_FAILED_W34_REPORT):
        raise RuntimeError("old failed W34 report unexpectedly present")
    w04_b = (WS / W04_RUN_REL).read_bytes()
    if (len(w04_b), _sha_bytes(w04_b)) != W04_RUN_PIN:
        raise RuntimeError("weekly-validation-04 run evidence pin mismatch")
    w04_doc = _strict_json(w04_b, "weekly-validation-04 run evidence")
    if (w04_doc.get("status") != "WEEKLY_VALIDATION_04_PASS"
            or w04_doc.get("operation") != "run-weekly-validation-04"
            or w04_doc.get("completed_steps") != ["W34_STAGE_VALIDATION"]
            or w04_doc.get("failures") != []):
        raise RuntimeError("weekly-validation-04 run evidence fields mismatch")
    fsh = w04_doc.get("final_state_hashes", {})
    expected_wt = {"count": BASE_WT["files"], "dir_count": BASE_WT["dirs"],
                   "total_bytes": BASE_WT["total_bytes"],
                   "inventory_sha256": BASE_WT["inventory_sha256"],
                   "content_digest": BASE_WT["content_digest"],
                   "dirs_digest": BASE_WT["dirs_digest"],
                   "nodes_meta_digest": BASE_WT["nodes_meta_digest"]}
    expected_git = {"count": BASE_GIT["files"], "dir_count": BASE_GIT["dirs"],
                    "total_bytes": BASE_GIT["total_bytes"],
                    "inventory_sha256": BASE_GIT["inventory_sha256"],
                    "content_digest": BASE_GIT["content_digest"],
                    "dirs_digest": BASE_GIT["dirs_digest"],
                    "nodes_meta_digest": BASE_GIT["nodes_meta_digest"]}
    if fsh.get("worktree") != expected_wt or fsh.get("git") != expected_git \
            or fsh.get("index_sha256") != BASE_GIT["index_sha256"]:
        raise RuntimeError("weekly-validation-04 final state differs from baseline")
    w04_step = w04_doc["steps"].get("W34_STAGE_VALIDATION") or {}
    if w04_step.get("status") != "PASS":
        raise RuntimeError("weekly-validation-04 W34 step not PASS")
    w34_report_pin = SP_W34_INFO[W34_ID]["report_pin"]
    nf = w04_step.get("post", {}).get("new_files", [])
    if len(nf) != 1 or nf[0].get("rel") != SP_W34_INFO[W34_ID]["report_rel"] \
            or nf[0].get("bytes") != w34_report_pin[0] or nf[0].get("sha256") != w34_report_pin[1]:
        raise RuntimeError("weekly-validation-04 report output mismatch")
    if w04_step.get("post", {}).get("changed_existing_files") != []:
        raise RuntimeError("weekly-validation-04 unexpected changed file")
    ch = w04_step.get("child") or {}
    if (ch.get("returncode") != 0 or ch.get("timed_out") is not False
            or ch.get("timeout_sec") != 3600 or ch.get("term_grace_sec") != 5):
        raise RuntimeError("weekly-validation-04 child record mismatch")
    preserved = _compute_preserved_pins()
    H.verify_pin_list(COPY, preserved)
    prior = _verify_requirements_and_prior()
    route_facts, config_facts = _verify_routes(A, wt)
    srcfacts = _verify_source_facts()
    baseline_hashes = H.state_hashes({
        "worktree": wt, "git": git, "index_sha256": _sha_bytes(idx_b)})
    outputs = {
        SP_W34_INFO[SP_ID]["candidate_rel"]: {
            "path": SP_W34_INFO[SP_ID]["candidate_rel"],
            "bytes": SP_W34_INFO[SP_ID]["candidate_pin"][0],
            "mode": "0o664", "sha256": SP_W34_INFO[SP_ID]["candidate_pin"][1]},
        SP_W34_INFO[SP_ID]["report_rel"]: {
            "path": SP_W34_INFO[SP_ID]["report_rel"],
            "bytes": SP_W34_INFO[SP_ID]["report_pin"][0],
            "mode": "0o664", "sha256": SP_W34_INFO[SP_ID]["report_pin"][1]},
        SP_W34_INFO[W34_ID]["candidate_rel"]: {
            "path": SP_W34_INFO[W34_ID]["candidate_rel"],
            "bytes": SP_W34_INFO[W34_ID]["candidate_pin"][0],
            "mode": "0o664", "sha256": SP_W34_INFO[W34_ID]["candidate_pin"][1]},
        SP_W34_INFO[W34_ID]["report_rel"]: {
            "path": SP_W34_INFO[W34_ID]["report_rel"],
            "bytes": w34_report_pin[0],
            "mode": "0o664", "sha256": w34_report_pin[1]},
    }
    return {
        "checks": checks,
        "preserved_pins_verified": len(preserved),
        "preserved_pins": preserved,
        "prior_evidence": prior,
        "route_facts": route_facts,
        "production_config": config_facts["production_config"],
        "source_api_and_cli": srcfacts,
        "baseline_state_hashes": baseline_hashes,
        "candidate_build_run": {
            "path": CB_RUN_REL, "bytes": CB_RUN_PIN[0], "sha256": CB_RUN_PIN[1],
            "status": "FAILED",
            "completed_steps": ["SP_CANDIDATE", "SP_STAGE_VALIDATION", "W34_CANDIDATE"],
            "failure_step": "W34_STAGE_VALIDATION",
            "sp_candidate_first_success": True, "sp_report_first_success": True,
            "w34_candidate_success": True, "old_failed_w34_report_absent": True,
        },
        "post_weekly_validation_04": {
            "path": W04_RUN_REL, "bytes": W04_RUN_PIN[0], "sha256": W04_RUN_PIN[1],
            "status": "WEEKLY_VALIDATION_04_PASS",
            "final_state_matches_baseline": True,
            "outputs": outputs,
        },
        "time_and_stdout_policy": {
            "advance_stage_recorded_at": "CLI _now() actual UTC at execution; checkpoint recorded_at is canonical UTC seconds verified within actual advance CLI child begin/end and supervisor child window",
            "cli_supplied_recorded_at": False,
            "cli_supplied_implementation_sha": False,
            "fixed_timestamp": None,
            "checkpoint_history_source": "advance_with_checkpoint appends exact history row with checkpoint recorded_at and current HEAD commit",
            "stdout_source": "exact CLI print(json.dumps({state, checkpoint, lifecycle_state, next_action, terminal_reason}, indent=2))",
            "review_input_policy": "exclusive new JSON installed by adapter inside existing candidate stage-reviews directory pointing at actual deterministic report, without caller status",
            "summary_policy": "nonempty summary supplied by adapter and written verbatim into canonical checkpoint; source requires Stage Checkpoint summary",
        },
    }


def _verify_all():
    H = _weekly02()
    A = _adapter()
    evidence = _verify_baseline(H, A)
    absent = []
    for route in SOURCE_ROUTES:
        rf = evidence["route_facts"][route]
        absent.extend([rf["review_input"]["rel"], rf["checkpoint_rel"], rf["guard_rel"],
                       rf["preview_approval_rel"]])
        if rf["state_rel"] in evidence["preserved_pins"]:
            raise RuntimeError(f"state unexpectedly in preserved pins {route}")
    absent.extend([OLD_FAILED_W34_REPORT, W34_V02_REPORT, W34_V03_REPORT])
    absent = sorted(set(absent))
    present = [p for p in absent if os.path.lexists(COPY / p)]
    if present:
        raise RuntimeError(f"expected absent advance-stage target(s) present: {present}")
    if os.path.lexists(RUN_DIR_PARENT / RUN_DIR_NAME) or os.path.lexists(SCRATCH_PATH) \
            or os.path.lexists(INITIAL / "refusals") \
            or os.path.lexists(INITIAL / "independent-confirmation.json"):
        raise RuntimeError("fresh advance-stage run/confirmation slots not absent")
    evidence["adapter_config"] = {
        **_LOADED["adapter_info"],
        "routes": sorted(evidence["route_facts"]),
        "actions": sorted(A.ACTIONS),
        "pure_validators_exercised": ["validate_report", "validate_review_input",
                                      "expected_cli_stdout_obj", "expected_cli_stdout_bytes"],
    }
    evidence["target_absence"] = {
        "absent_verified": absent,
        "review_parents_existing_non_symlink": True,
        "checkpoint_parents_existing_non_symlink": True,
        "states_pre_VALIDATED_DRAFT_validation_passed": True,
        "preview_pending_and_approval_absent": True,
        "dm022_guards_absent": True,
        "old_failed_and_weekly_02_03_reports_absent": True,
        "unmatched_slots_absent": True,
    }
    evidence["time_and_stdout_policy"]["one_artifact_only"] = True
    evidence["time_and_stdout_policy"]["validation_provenance_preserved"] = True
    evidence["time_and_stdout_policy"]["preview_pending_preserved"] = True
    return evidence


def _raw_files(prefix):
    return {"data": f"{prefix}-DATA.json", "marker": f"raw-marker-{prefix}.json",
            "real": f"{prefix}-REAL.json", "pre_state": f"{prefix}-pre-state.json",
            "stdout": f"{prefix}.stdout.log", "stderr": f"{prefix}.stderr.log",
            "supervision": f"{prefix}-supervision.json", "post": f"{prefix}-post.json",
            "failure": f"{prefix}-failure.json"}


def _step_code(route):
    args = ["publication_candidate_advance_adapter", "advance-stage", "--route", route]
    code = (
        "import runpy, sys\n"
        f"sys.argv = {args!r}\n"
        f"runpy.run_path({str(ADAPTER_SCRIPT)!r}, run_name='__main__')\n"
    )
    compile(code, "<planned-advance-step>", "exec")
    return code


def _make_steps(route_facts):
    defs = [("SP_ADVANCE_STAGE", SP_ID, "SP-advance"),
            ("W34_ADVANCE_STAGE", W34_ID, "W34-advance")]
    steps = []
    all_absent = set()
    for route in SOURCE_ROUTES:
        r = route_facts[route]
        all_absent.update([r["review_input"]["rel"], r["checkpoint_rel"], r["guard_rel"],
                           r["preview_approval_rel"]])
    all_absent.update([OLD_FAILED_W34_REPORT, W34_V02_REPORT, W34_V03_REPORT])
    for key, route, prefix in defs:
        r = route_facts[route]
        code = _step_code(route)
        review_rel = r["review_input"]["rel"]
        checkpoint_rel = r["checkpoint_rel"]
        state_rel = r["state_rel"]
        if route == SP_ID:
            absent = sorted(all_absent)
            present = sorted(set(route_facts[SP_ID]["required_present_paths"])
                             | set(route_facts[W34_ID]["required_present_paths"]))
            forbid_after = sorted(set([
                route_facts[W34_ID]["review_input"]["rel"],
                route_facts[W34_ID]["checkpoint_rel"],
                route_facts[SP_ID]["guard_rel"], route_facts[SP_ID]["preview_approval_rel"],
                route_facts[W34_ID]["guard_rel"], route_facts[W34_ID]["preview_approval_rel"],
                OLD_FAILED_W34_REPORT, W34_V02_REPORT, W34_V03_REPORT]))
        else:
            absent = sorted(set([
                r["review_input"]["rel"], r["checkpoint_rel"], r["guard_rel"],
                r["preview_approval_rel"],
                route_facts[SP_ID]["guard_rel"], route_facts[SP_ID]["preview_approval_rel"],
                OLD_FAILED_W34_REPORT, W34_V02_REPORT, W34_V03_REPORT]))
            present = sorted(set(route_facts[SP_ID]["required_present_paths"])
                             | set(route_facts[W34_ID]["required_present_paths"]))
            forbid_after = sorted(set([
                route_facts[SP_ID]["guard_rel"], route_facts[SP_ID]["preview_approval_rel"],
                route_facts[W34_ID]["guard_rel"], route_facts[W34_ID]["preview_approval_rel"],
                OLD_FAILED_W34_REPORT, W34_V02_REPORT, W34_V03_REPORT]))
        stdout = {
            "keys": ["status", "route", "issue_id", "review_input_rel",
                     "review_input_sha256", "review_input_bytes",
                     "advance_child_begin_utc", "advance_child_end_utc",
                     "checkpoint_rel", "checkpoint_recorded_at", "checkpoint_sha256",
                     "state_rel", "state_sha256", "cli_stdout_sha256", "cli_stdout_bytes",
                     "cli_returncode", "cli_stderr_bytes", "outputs"],
            "fixed": {
                "status": f"{r['short']}_ADVANCE_STAGE_PASS",
                "route": r["short"], "issue_id": route,
                "review_input_rel": review_rel,
                "review_input_sha256": r["review_input"]["sha256"],
                "review_input_bytes": r["review_input"]["bytes"],
                "checkpoint_rel": checkpoint_rel, "state_rel": state_rel,
                "cli_stdout_sha256": r["expected_cli_stdout_sha256"],
                "cli_stdout_bytes": r["expected_cli_stdout_bytes"],
                "cli_returncode": 0, "cli_stderr_bytes": 0,
            },
            "types": {
                "advance_child_begin_utc": "str", "advance_child_end_utc": "str",
                "checkpoint_recorded_at": "str", "checkpoint_sha256": "hex64",
                "state_sha256": "hex64", "outputs": "outputs_map",
            },
            "output_paths": {"review-input": review_rel, "checkpoint": checkpoint_rel,
                             "state": state_rel},
        }
        step = {
            "key": key, "kind": "advance_stage", "action": "advance-stage",
            "route": route, "issue_id": route, "short": r["short"],
            "raw_files": _raw_files(prefix),
            "command": {
                "argv": ["python3", "-B", "-c", code], "code": code,
                "code_sha256": _sha_bytes(code.encode()), "cwd": str(COPY),
                "env_template": {
                    "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
                    "HOME": "{scratch}/iso-home", "TMPDIR": "{scratch}/iso-tmp",
                    "XDG_CONFIG_HOME": "{scratch}/iso-xdg", "LANG": "C", "LC_ALL": "C",
                    "PYTHONDONTWRITEBYTECODE": "1",
                    "PYTHONUSERBASE": "/home/eariver/.local",
                    "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
                    "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_NO_LAZY_FETCH": "1",
                    "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
                    "GIT_ASKPASS": "/bin/false", "GIT_SSH_COMMAND": "/bin/false",
                },
                "timeout_sec": SINGLE_TIMEOUT_SEC, "term_grace_sec": TERM_GRACE_SEC,
                "child_umask": "0o002",
            },
            "stdout_spec": stdout, "readback_binding": None,
            "expected_new_files": [
                {"rel": review_rel, "mode": "0o664", "nlink": 1,
                 "bytes": r["review_input"]["bytes"],
                 "sha256": r["review_input"]["sha256"],
                 "nonempty": True, "json_object": True},
                {"rel": checkpoint_rel, "mode": "0o664", "nlink": 1,
                 "bytes": None, "sha256": None, "nonempty": True, "json_object": True},
            ],
            "expected_changed_files": [
                {"rel": state_rel, "mode": "0o664", "nlink": 1,
                 "nonempty": True, "json_object": True},
            ],
            "expected_new_dirs": [],
            "allowed_existing_dir_metadata_change": [
                f"sources/{route}/orchestration/v2/stage-reviews",
                f"sources/{route}/orchestration/v2/checkpoints",
            ],
            "required_absent_paths": absent,
            "required_present_paths": present,
            "forbid_absent_after": forbid_after,
            "expected_count_delta": {"files": 2, "dirs": 0},
            "pre_state": {"rel": state_rel, "bytes": r["state_pin"][0],
                          "sha256": r["state_pin"][1],
                          "snapshot_path": r["before_state_file"]["path"],
                          "raw_files_key": "pre_state"},
            "review_input": r["review_input"],
            "expected_checkpoint": {
                "rel": checkpoint_rel,
                "schema_version": "2.0-rc1", "issue_id": route,
                "from_state": "VALIDATED_DRAFT", "to_state": "RELEASE_CANDIDATE",
                "checkpoints": [],
                "implementation": {"repository_commit_sha": r["expected_commit_sha"],
                                   "orchestrator_version": r["orchestrator_version"]},
                "contract": r["contract"], "artifacts": [
                    {"name": a["name"], "path": a["path"], "sha256": a["sha256"]}
                    for a in sorted(r["artifacts"], key=lambda x: x["name"])
                    if a["name"] == "publication-candidate"],
                "reviews": r["normalized_reviews"], "summary": r["summary"],
                "recorded_at_source": "actual advance CLI child UTC now serialized core.iso_utc seconds",
            },
            "expected_history_entry": r["expected_history_entry"],
            "expected_post_control": r["expected_post_control"],
            "expected_effect": (
                "Install exclusive local reviews input pointing at actual deterministic report; "
                "run normal survey_agent_control_v2 advance-stage CLI with exactly one "
                "publication-candidate artifact; CLI alone writes canonical VALIDATED_DRAFT checkpoint "
                "with checkpoints [] and updates State to RELEASE_CANDIDATE/PUBLICATION_PREVIEW/"
                "HUMAN_GATE_REACHED; verify exact CLI stdout, checkpoint/State bytes, history delta, "
                "unchanged validation provenance, unchanged approvals and all other bytes/modes."),
        }
        if key == "W34_ADVANCE_STAGE":
            step["w34_baseline_equals_post_of"] = "SP_ADVANCE_STAGE"
        steps.append(step)
    return steps


def _expected_outputs(steps):
    new_files = []
    changed_files = []
    new_dirs = []
    for s in steps:
        for r in s["expected_new_files"]:
            new_files.append({"rel": r["rel"], "step": s["key"], "mode": r["mode"],
                              "bytes": r.get("bytes"), "sha256": r.get("sha256")})
        for r in s["expected_changed_files"]:
            changed_files.append({"rel": r["rel"], "step": s["key"], "mode": r["mode"]})
        new_dirs.extend({"rel": r["rel"], "step": s["key"]} for r in s["expected_new_dirs"])
    return {"new_files": new_files, "changed_files": changed_files, "new_dirs": new_dirs,
            "total_new_files": len(new_files), "total_changed_files": len(changed_files),
            "total_new_dirs": len(new_dirs), "steps": len(steps),
            "note": "2 normal advance-stage steps SP then W34; 4 new files (2 review inputs + 2 canonical VALIDATED_DRAFT checkpoints with checkpoints []), 2 changed States; no other runtime changes"}

def _verify_supervisor_selfcheck():
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    sc = pathlib.Path(f"/tmp/opencode/publication-candidate-advance-stage-preflight-{stamp}")
    if os.path.lexists(sc):
        raise RuntimeError("preflight scratch exists")
    os.makedirs(sc)
    for d in ("iso-home", "iso-tmp", "iso-xdg"):
        os.mkdir(sc / d)
    env = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
           "HOME": str(sc / "iso-home"), "TMPDIR": str(sc / "iso-tmp"),
           "XDG_CONFIG_HOME": str(sc / "iso-xdg"), "LANG": "C", "LC_ALL": "C",
           "PYTHONDONTWRITEBYTECODE": "1"}
    code = (
        "import importlib.util,json,sys\n"
        "spec=importlib.util.spec_from_file_location('advance_supervisor_selfcheck',sys.argv[1])\n"
        "mod=importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(mod)\n"
        "print(json.dumps(mod.verify_own_config(),sort_keys=True))\n"
    )
    cmd = ["python3", "-B", "-c", code, str(SUPERVISOR_SCRIPT)]
    proc = subprocess.run(cmd, cwd=str(sc), env=env, capture_output=True, text=True,
                          timeout=60, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"supervisor self-check failed rc={proc.returncode} {proc.stderr[:500]!r}")
    res = json.loads(proc.stdout.strip())
    if (not res.get("v5_blocks_verified") or not res.get("old_runner_functions_absent")
            or res.get("per_child_timeout_sec") != SINGLE_TIMEOUT_SEC
            or res.get("term_grace_sec") != TERM_GRACE_SEC
            or res.get("child_umask") != "0o002"
            or res.get("precondition_checks_shared_by_data_and_real") is not True
            or res.get("precondition_checks_expected_timeout_sec") != 1200
            or res.get("precondition_checks_expected_term_grace_sec") != 5
            or res.get("precondition_checks_expected_child_umask") != "0o002"
            or res.get("low_priority_nice") != 10
            or res.get("inherited_rlimit_as_bytes") != 4 * 1024 ** 3):
        raise RuntimeError(f"supervisor self-check invalid: {res}")
    if any(os.listdir(sc / d) for d in ("iso-home", "iso-tmp", "iso-xdg")):
        raise RuntimeError("self-check isolated dirs not empty")
    if any(p.name == "__pycache__" or p.suffix == ".pyc" for p in CODE_DIR.rglob("*")):
        raise RuntimeError("self-check wrote bytecode in code dir")
    return {
        "method": "isolated python3 -B importlib load of advance_supervisor.py + verify_own_config(); pinned weekly-02 pure helpers only; no project import/writer/marker/child",
        "command": cmd, "cwd": str(sc), "returncode": proc.returncode,
        "stdout_bytes": len(proc.stdout.encode()),
        "stdout_sha256": _sbytes(proc.stdout.encode()),
        "stderr_bytes": len(proc.stderr.encode()), "result": res, "passed": True,
    }


def _sbytes(b):
    return hashlib.sha256(b).hexdigest()


def _runtime_guard_checks(plan_path):
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    sc = pathlib.Path(f"/tmp/opencode/publication-candidate-advance-stage-guard-{stamp}")
    if os.path.lexists(sc):
        raise RuntimeError("preflight guard scratch exists")
    os.makedirs(sc)
    for d in ("iso-home", "iso-tmp", "iso-xdg"):
        os.mkdir(sc / d)
    env = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
           "HOME": str(sc / "iso-home"), "TMPDIR": str(sc / "iso-tmp"),
           "XDG_CONFIG_HOME": str(sc / "iso-xdg"), "LANG": "C", "LC_ALL": "C",
           "PYTHONDONTWRITEBYTECODE": "1"}
    code = (
        "import importlib.util,json,sys\n"
        "spec=importlib.util.spec_from_file_location('publication_candidate_advance_guard_check',sys.argv[1])\n"
        "mod=importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(mod)\n"
        "print(json.dumps(mod.preparation_guard_checks(sys.argv[2]),sort_keys=True))\n"
    )
    cmd = ["python3", "-B", "-c", code, str(SUPERVISOR_SCRIPT), str(plan_path)]
    proc = subprocess.run(cmd, cwd=str(sc), env=env, capture_output=True, text=True,
                          timeout=600, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"runtime guard check failed rc={proc.returncode} {proc.stderr[:700]!r}")
    res = json.loads(proc.stdout.strip())
    if (res.get("status") != "RUNTIME_DATA_REAL_GUARD_CHECK_PASS"
            or res.get("precondition_used_by_data_and_real") is not True
            or res.get("marker_created") is not False or res.get("child_launched") is not False
            or res.get("copy_unchanged") is not True or res.get("run_dir_absent") is not True
            or res.get("missing_marker_absent_before_after") is not True):
        raise RuntimeError(f"runtime guard check result invalid: {res}")
    positives = res.get("positive_data_checks", [])
    if [p.get("step_key") for p in positives] != ["SP_ADVANCE_STAGE", "W34_ADVANCE_STAGE"] \
            or any(p.get("data_check_status") != "DATA_PASS"
                   or p.get("data_check_preconditions") != {"equals_exact_previous_post": True}
                   for p in positives):
        raise RuntimeError("runtime guard positive checks mismatch")
    wrong = res.get("wrong_guard_checks", [])
    expected_variants = [
        ("SP_ADVANCE_STAGE", "timeout_sec", 3600),
        ("SP_ADVANCE_STAGE", "timeout_sec", 1199),
        ("SP_ADVANCE_STAGE", "term_grace_sec", 4),
        ("SP_ADVANCE_STAGE", "term_grace_sec", 6),
        ("W34_ADVANCE_STAGE", "timeout_sec", 3600),
        ("W34_ADVANCE_STAGE", "term_grace_sec", 6),
    ]
    if [(w.get("step_key"), w.get("field"), w.get("value")) for w in wrong] != expected_variants:
        raise RuntimeError("runtime guard wrong variant list mismatch")
    if any(w.get("data_check_error") != "step timeout/umask mismatch"
           or w.get("real_preflight_error") != "step timeout/umask mismatch" for w in wrong):
        raise RuntimeError("runtime guard wrong variant error mismatch")
    real_missing = res.get("correct_real_missing_marker_checks", [])
    if [(r.get("step_key"), r.get("real_preflight_error_after_precondition")) for r in real_missing] != [
            ("SP_ADVANCE_STAGE", "exclusive marker missing at real preflight"),
            ("W34_ADVANCE_STAGE", "exclusive marker missing at real preflight")]:
        raise RuntimeError("runtime guard correct REAL missing marker checks mismatch")
    if res.get("process_nice") < 10 or list(res.get("process_rlimit_as", [])) != [
            4 * 1024 ** 3, 4 * 1024 ** 3]:
        raise RuntimeError(f"runtime guard resource constraints mismatch: {res.get('process_nice')} {res.get('process_rlimit_as')}")
    if any(os.listdir(sc / d) for d in ("iso-home", "iso-tmp", "iso-xdg")):
        raise RuntimeError("guard check isolated dirs not empty")
    if any(p.name == "__pycache__" or p.suffix == ".pyc" for p in CODE_DIR.rglob("*")):
        raise RuntimeError("guard check wrote bytecode in code dir")
    return {
        "method": "isolated python3 -B subprocess loads advance_supervisor.py and calls preparation_guard_checks(plan.json) with same runtime H.data_check/H.real_preflight; inherited planner nice/RLIMIT_AS",
        "command": cmd, "cwd": str(sc), "returncode": proc.returncode,
        "stdout_bytes": len(proc.stdout.encode()), "stdout_sha256": _sbytes(proc.stdout.encode()),
        "stderr_bytes": len(proc.stderr.encode()), "result": res, "passed": True,
    }


def _supervisor_prediction_checks(plan, evidence):
    A = _LOADED["adapter"]
    sup_pin = (plan["supervisor"]["bytes"], plan["supervisor"]["sha256"])
    S = _load_pinned_module(SUPERVISOR_SCRIPT, sup_pin, "advance_v3_supervisor_prediction")
    probe = "2026-12-27T05:00:00Z"
    expected_probe_sizes = {SP_ID: 2711, W34_ID: 2631}
    steps_by_route = {s["route"]: s for s in plan["steps"]}
    canonical_contract_order = list(CONTRACT_KEYS)
    canonical_top_order = [
        "schema_version", "issue_id", "from_state", "to_state", "checkpoints",
        "recorded_at", "implementation", "contract", "artifacts", "reviews", "summary"]
    canonical_impl_order = ["repository_commit_sha", "orchestrator_version"]
    canonical_artifact_order = ["name", "path", "sha256"]
    canonical_review_order = ["check_id", "kind", "status", "executor", "evidence", "result"]
    canonical_result_order = ["path", "sha256"]
    canonical_history_order = ["from", "to", "recorded_at", "repository_commit_sha"]
    out = {}
    for route in SOURCE_ROUTES:
        rf = plan["route_facts"][route]
        step = steps_by_route[route]
        ec = step["expected_checkpoint"]
        normalized_files, review_doc, review_bytes = A.validate_review_input(route)
        saved_review_bytes = (WS / rf["review_input_file"]["path"]).read_bytes()
        if review_bytes != saved_review_bytes:
            raise RuntimeError(f"saved review file bytes mismatch {route}")
        normalized_loaded = rf["normalized_reviews"]
        if normalized_loaded != normalized_files:
            raise RuntimeError(f"loaded plan normalized reviews differ from saved review file {route}")
        loaded_contract_order = list(rf["contract"].keys())
        loaded_step_contract_order = list(ec["contract"].keys())
        loaded_review_order = list(normalized_loaded[0].keys())
        loaded_review_result_order = list(normalized_loaded[0]["result"].keys())
        loaded_step_review_order = list(ec["reviews"][0].keys())
        sup_cp = S._expected_checkpoint_bytes(rf, probe)
        adp_cp_loaded = A.expected_checkpoint_bytes(route, probe, normalized_loaded)
        adp_cp_files = A.expected_checkpoint_bytes(route, probe, normalized_files)
        if not (sup_cp == adp_cp_loaded == adp_cp_files):
            raise RuntimeError(f"supervisor/adapter checkpoint prediction mismatch after load {route}")
        cp_obj = _strict_json(sup_cp, f"{route} prediction")
        if list(cp_obj) != canonical_top_order \
                or list(cp_obj["implementation"]) != canonical_impl_order \
                or list(cp_obj["contract"]) != canonical_contract_order \
                or [list(a.keys()) for a in cp_obj["artifacts"]] != [canonical_artifact_order] \
                or [list(r.keys()) for r in cp_obj["reviews"]] != [canonical_review_order] \
                or [list(r["result"].keys()) for r in cp_obj["reviews"]] != [canonical_result_order]:
            raise RuntimeError(f"predicted checkpoint CLI key ordering mismatch {route}")
        plan_logical = {
            "schema_version": ec["schema_version"],
            "issue_id": ec["issue_id"],
            "from_state": ec["from_state"],
            "to_state": ec["to_state"],
            "checkpoints": ec["checkpoints"],
            "recorded_at": probe,
            "implementation": ec["implementation"],
            "contract": ec["contract"],
            "artifacts": ec["artifacts"],
            "reviews": ec["reviews"],
            "summary": ec["summary"],
        }
        if cp_obj != plan_logical:
            raise RuntimeError(f"predicted checkpoint differs from plan logical values {route}")
        plan_canonical_obj = {
            "schema_version": plan_logical["schema_version"],
            "issue_id": plan_logical["issue_id"],
            "from_state": plan_logical["from_state"],
            "to_state": plan_logical["to_state"],
            "checkpoints": plan_logical["checkpoints"],
            "recorded_at": probe,
            "implementation": {
                "repository_commit_sha": plan_logical["implementation"]["repository_commit_sha"],
                "orchestrator_version": plan_logical["implementation"]["orchestrator_version"],
            },
            "contract": {k: plan_logical["contract"][k] for k in CONTRACT_KEYS},
            "artifacts": [{
                "name": a["name"], "path": a["path"], "sha256": a["sha256"],
            } for a in sorted(plan_logical["artifacts"], key=lambda r: r["name"])],
            "reviews": [{
                "check_id": r["check_id"], "kind": r["kind"], "status": r["status"],
                "executor": r["executor"], "evidence": r["evidence"],
                "result": {"path": r["result"]["path"], "sha256": r["result"]["sha256"]},
            } for r in plan_logical["reviews"]],
            "summary": plan_logical["summary"],
        }
        plan_cp = (json.dumps(plan_canonical_obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        if plan_cp != sup_cp:
            raise RuntimeError(f"predicted checkpoint differs from canonical plan bytes {route}")
        report = _strict_json((COPY / rf["report_rel"]).read_bytes(), f"{route} stage report")
        candidate_row = {
            "name": "publication-candidate",
            "path": next(a["path"] for a in rf["artifacts"] if a["name"] == "publication-candidate"),
            "sha256": next(a["sha256"] for a in rf["artifacts"] if a["name"] == "publication-candidate"),
        }
        prior_seven = sorted(a["name"] for a in rf["artifacts"]
                             if a["name"] != "publication-candidate")
        expected_prior = ["publication-pdf", "quality-regression-bundle", "reader-manuscript",
                          "reader-surface-gate", "semantic-review", "validated-source",
                          "visual-review"]
        if (cp_obj.get("artifacts") != [candidate_row]
                or report.get("artifacts") != [candidate_row]
                or ec.get("artifacts") != [candidate_row]
                or len(rf["artifacts"]) != 8 or prior_seven != expected_prior):
            raise RuntimeError(f"single-artifact checkpoint/report rows mismatch {route}")
        preserved = plan.get("preserved_pins", {})
        prior_verified = 0
        for a in rf["artifacts"]:
            spec = preserved.get(a["path"])
            if not isinstance(spec, dict) or spec.get("bytes") != a["bytes"] \
                    or spec.get("sha256") != a["sha256"] or spec.get("mode") != a["mode"]:
                raise RuntimeError(f"control artifact pin not preserved {route}:{a['name']}")
            if a["name"] != "publication-candidate":
                prior_verified += 1
        if prior_verified != 7:
            raise RuntimeError(f"prior control pins count mismatch {route}")
        snap_path = WS / rf["before_state_file"]["path"]
        state_b = snap_path.read_bytes()
        if (len(state_b), _sha_bytes(state_b)) != tuple(rf["state_pin"]) \
                or state_b != (COPY / rf["state_rel"]).read_bytes():
            raise RuntimeError(f"saved/current pre-State pin mismatch {route}")
        sup_state = S._expected_state_bytes(rf, state_b, probe, sup_cp)
        adp_state = A.expected_state_bytes(route, state_b, probe, sup_cp)
        if sup_state != adp_state:
            raise RuntimeError(f"supervisor/adapter successor State prediction mismatch {route}")
        pre_state = _strict_json(state_b, f"{route} pre-state")
        pred_state = _strict_json(sup_state, f"{route} predicted state")
        expected_state = json.loads(json.dumps(pre_state))
        expected_state["lifecycle_state"] = rf["expected_post_control"]["lifecycle_state"]
        expected_state["history"].append({
            "from": "VALIDATED_DRAFT",
            "to": rf["expected_post_control"]["lifecycle_state"],
            "recorded_at": probe,
            "repository_commit_sha": rf["expected_commit_sha"],
        })
        expected_state["next_action"] = rf["expected_post_control"]["next_action"]
        expected_state["terminal_reason"] = rf["expected_post_control"]["terminal_reason"]
        if pred_state != expected_state or list(pred_state) != list(pre_state):
            raise RuntimeError(f"predicted successor State differs from expected logical State {route}")
        if list(pred_state["history"][-1].keys()) != canonical_history_order:
            raise RuntimeError(f"predicted successor State history key order mismatch {route}")
        if (pred_state.get("checkpoint_provenance") != pre_state.get("checkpoint_provenance")
                or pred_state.get("machine_checkpoints") != pre_state.get("machine_checkpoints")
                or pred_state.get("human_gates") != pre_state.get("human_gates")
                or pred_state.get("human_gate_provenance") != pre_state.get("human_gate_provenance")
                or pred_state.get("checkpoint_provenance", {}).get("validation") != {
                    "path": rf["validation_checkpoint_rel"],
                    "sha256": rf["validation_checkpoint_pin"][1]}
                or pred_state.get("checkpoint_provenance", {}).get("publication_preview") is not None):
            raise RuntimeError(f"predicted successor State validation/preview preservation mismatch {route}")
        if (pred_state.get("lifecycle_state") != rf["expected_post_control"]["lifecycle_state"]
                or pred_state.get("next_action") != rf["expected_post_control"]["next_action"]
                or pred_state.get("terminal_reason") != rf["expected_post_control"]["terminal_reason"]
                or pred_state["history"][-1] != {
                    "from": "VALIDATED_DRAFT", "to": "RELEASE_CANDIDATE",
                    "recorded_at": probe, "repository_commit_sha": rf["expected_commit_sha"]}):
            raise RuntimeError(f"predicted successor State control mismatch {route}")
        if len(sup_cp) != expected_probe_sizes[route]:
            raise RuntimeError(f"predicted checkpoint probe size mismatch {route}: {len(sup_cp)}")
        loaded_order_differs = (
            loaded_contract_order != canonical_contract_order
            or loaded_step_contract_order != canonical_contract_order
            or loaded_review_order != canonical_review_order
            or loaded_step_review_order != canonical_review_order)
        if not loaded_order_differs:
            raise RuntimeError(f"post-load sorted plan ordering not exercised {route}")
        out[route] = {
            "short": rf["short"], "probe_recorded_at": probe,
            "plan_loaded_from_saved_file": True,
            "review_files_loaded_from_saved_paths": True,
            "saved_review_file_bytes": len(review_bytes),
            "saved_review_file_sha256": _sha_bytes(review_bytes),
            "loaded_plan_contract_key_order": loaded_contract_order,
            "loaded_plan_step_contract_key_order": loaded_step_contract_order,
            "loaded_plan_review_row_key_order": loaded_review_order,
            "loaded_plan_review_result_key_order": loaded_review_result_order,
            "loaded_plan_step_review_row_key_order": loaded_step_review_order,
            "canonical_contract_key_order": canonical_contract_order,
            "canonical_review_row_key_order": canonical_review_order,
            "canonical_result_key_order": canonical_result_order,
            "post_load_sorted_nested_order_differs_from_cli_order": True,
            "adapter_canonicalizes_loaded_plan_normalized_reviews": True,
            "supervisor_canonicalizes_loaded_plan_nested_fields": True,
            "supervisor_checkpoint_bytes": len(sup_cp),
            "supervisor_checkpoint_sha256": _sbytes(sup_cp),
            "adapter_checkpoint_bytes_from_loaded_plan_reviews": len(adp_cp_loaded),
            "adapter_checkpoint_sha256_from_loaded_plan_reviews": _sbytes(adp_cp_loaded),
            "adapter_checkpoint_bytes_from_saved_review_files": len(adp_cp_files),
            "adapter_checkpoint_sha256_from_saved_review_files": _sbytes(adp_cp_files),
            "plan_canonical_checkpoint_bytes": len(plan_cp),
            "plan_canonical_checkpoint_sha256": _sbytes(plan_cp),
            "checkpoint_prediction_matches_adapter_plan": True,
            "predicted_checkpoint_key_order": list(cp_obj),
            "predicted_checkpoint_contract_key_order": list(cp_obj["contract"]),
            "predicted_checkpoint_artifact_row_key_order": list(cp_obj["artifacts"][0]),
            "predicted_checkpoint_review_row_key_order": list(cp_obj["reviews"][0]),
            "predicted_checkpoint_result_key_order": list(cp_obj["reviews"][0]["result"]),
            "plan_logical_expected_values_match": True,
            "plan_sorted_logical_values_compared_separately": True,
            "predicted_checkpoint_artifact_rows": cp_obj.get("artifacts"),
            "stage_report_artifact_rows": report.get("artifacts"),
            "plan_expected_checkpoint_artifact_rows": ec.get("artifacts"),
            "stage_report_rows_match": True,
            "plan_expected_artifact_rows_match": True,
            "checkpoint_artifact_count": 1,
            "prior_control_artifact_pins_verified": prior_verified,
            "total_control_artifact_pins_verified": 8,
            "prior_control_artifact_names": prior_seven,
            "matches_independent_finding_probe_size": True,
            "successor_state": {
                "supervisor_state_bytes": len(sup_state),
                "supervisor_state_sha256": _sbytes(sup_state),
                "adapter_state_bytes": len(adp_state),
                "adapter_state_sha256": _sbytes(adp_state),
                "supervisor_adapter_state_bytes_match": True,
                "predicted_state_logical_match": True,
                "state_top_level_key_order_preserved": True,
                "state_history_row_key_order": list(pred_state["history"][-1]),
                "predicted_state_key_order": list(pred_state),
                "plan_expected_post_control_match": True,
                "plan_expected_history_entry_match": True,
                "validation_provenance_preserved": True,
                "preview_pending_preserved": True,
                "predicted_control": {
                    "lifecycle_state": pred_state["lifecycle_state"],
                    "next_action": pred_state["next_action"],
                    "terminal_reason": pred_state["terminal_reason"],
                },
                "history_length_after": len(pred_state["history"]),
                "history_appended": pred_state["history"][-1],
            },
        }
    return {
        "probe_recorded_at": probe,
        "supervisor_script": str(SUPERVISOR_SCRIPT.relative_to(WS)),
        "supervisor_sha256": sup_pin[1],
        "canonical_key_orders": {
            "payload": canonical_top_order,
            "implementation": canonical_impl_order,
            "contract": canonical_contract_order,
            "artifact_row": canonical_artifact_order,
            "review_row": canonical_review_order,
            "review_result": canonical_result_order,
            "history_row": canonical_history_order,
        },
        "routes": out,
        "both_routes_checkpoint_canonical_match": True,
        "both_routes_plan_logical_match": True,
        "both_routes_state_prediction_match": True,
        "prior_seven_artifact_pins_preserved_per_route": True,
        "single_current_candidate_predicted_per_route": True,
        "loaded_plan_and_review_files_exercised": True,
        "successor_states_exercised": True,
    }

def build_plan():
    if PLAN_PATH.exists() or DATA_PATH.exists():
        raise RuntimeError("plan/data preflight already exists")
    if os.path.lexists(RUN_DIR_PARENT / RUN_DIR_NAME) or os.path.lexists(SCRATCH_PATH) \
            or os.path.lexists(INITIAL / "refusals") \
            or os.path.lexists(INITIAL / "independent-confirmation.json"):
        raise RuntimeError("fresh advance-stage run/confirmation slots not absent")
    evidence = _verify_all()
    steps = _make_steps(evidence["route_facts"])
    meta = {
        "controller": {"path": str(PLANNER_SCRIPT.relative_to(WS)),
                       "bytes": PLANNER_SCRIPT.stat().st_size,
                       "sha256": _s256_file(PLANNER_SCRIPT)},
        "supervisor": {
            "path": str(SUPERVISOR_SCRIPT.relative_to(WS)),
            "bytes": SUPERVISOR_SCRIPT.stat().st_size,
            "sha256": _s256_file(SUPERVISOR_SCRIPT),
            "weekly_02_supervisor_source": {
                "path": str(WEEKLY02.relative_to(WS)),
                "bytes": WEEKLY02_PIN[0], "sha256": WEEKLY02_PIN[1]},
            "pure_helper_source": {
                "path": str(OLD_SUPERVISOR.relative_to(WS)),
                "bytes": OLD_SUPERVISOR_PIN[0], "sha256": OLD_SUPERVISOR_PIN[1]},
            "helpers_source": "confirmed weekly-02 load_reviewed_pure_helpers (v5 helpers only; old runner not loaded)",
            "old_runner_functions_absent": True,
            "per_child_timeout_sec": SINGLE_TIMEOUT_SEC,
            "term_grace_sec": TERM_GRACE_SEC,
            "child_umask": "0o002",
            "low_priority_nice": 10,
            "inherited_rlimit_as_bytes": 4 * 1024 ** 3,
            "precondition_checks_source": str(OLD_SUPERVISOR.relative_to(WS)),
            "precondition_checks_expected_timeout_sec": 1200,
            "precondition_checks_expected_term_grace_sec": 5,
            "precondition_checks_expected_child_umask": "0o002",
        },
        "adapter": evidence["adapter_config"],
    }
    requirements = {}
    for label, spec in REQUIREMENT_PINS.items():
        pin = _verify_pin(WS, spec["rel"], (spec["bytes"], spec["sha256"], spec["mode"]),
                          f"requirement {label}")
        requirements[label] = {**spec, "bytes": pin["bytes"], "sha256": pin["sha256"]}
    plan = {
        "schema": PLAN_SCHEMA,
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH",
        "operation": OPERATION, "scope": SCOPE,
        "requirements": requirements,
        "paths": {"candidate_work": str(COPY), "advance": str(INITIAL),
                  "packet": str(PACKET), "plan": str(PLAN_PATH.relative_to(WS)),
                  "controller": str(PLANNER_SCRIPT),
                  "adapter": str(ADAPTER_SCRIPT), "supervisor": str(SUPERVISOR_SCRIPT),
                  "inputs": str(INPUTS_DIR)},
        **meta,
        "baseline_worktree": BASE_WT, "baseline_git": BASE_GIT,
        "baseline_state_hashes": evidence["baseline_state_hashes"],
        "candidate_build_run": evidence["candidate_build_run"],
        "post_weekly_validation_04": evidence["post_weekly_validation_04"],
        "preserved_pins": evidence["preserved_pins"],
        "prior_evidence": evidence["prior_evidence"],
        "prior_evidence_count": len(evidence["prior_evidence"]),
        "preserved_absent_paths": PRESERVED_ABSENT_PATHS,
        "route_facts": evidence["route_facts"],
        "production_config": evidence["production_config"],
        "source_api_and_cli": evidence["source_api_and_cli"],
        "time_and_stdout_policy": evidence["time_and_stdout_policy"],
        "target_absence": evidence["target_absence"],
        "steps": steps, "step_order": [s["key"] for s in steps],
        "expected_outputs": _expected_outputs(steps),
        "execution_contract": {
            "order": [s["key"] for s in steps],
            "per_step_sequence": [
                "DATA check against exact previous verified post",
                "exclusive marker",
                "REAL preflight against same exact previous post",
                "preserve actual pre-State raw bytes exclusively before child",
                "child python3 -B -c cwd exact candidate (adapter installs exclusive review input then normal CLI)",
                "post exact delta/DB/stdout/checkpoint/State/history/approval check",
                "record exact next post"],
            "child_form": "python3 -B -c <code>; cwd exactly candidate-work; no shell; adapter via runpy; normal CLI via python3 -B -m",
            "independent_timeouts": {"per_child_timeout_sec": SINGLE_TIMEOUT_SEC,
                                     "term_grace_sec": TERM_GRACE_SEC, "child_umask": "0o002"},
            "cli_recorded_at_argument_supplied": False,
            "cli_implementation_sha_argument_supplied": False,
            "low_priority_nice": 10,
            "inherited_rlimit_as_bytes": 4 * 1024 ** 3,
            "no_concurrent_heavy_work": True, "owned_child_process_group": True,
            "pure_stdlib_runner_supervision": "confirmed weekly-02 pinned pure helpers only; old runner not loaded/called",
            "no_retry": True, "no_cleanup": True, "preserve_partial_outputs": True,
            "exclusive_raw_files_per_step": True, "current_code_no_patches": True,
            "existing_authority_only": True, "no_state_advance_direct_write": True,
            "no_candidate_or_preview_or_human_or_publication_action": True,
            "no_real_action_during_preparation": True,
            "data_real_checks_chained_from_exact_previous_post": True,
            "w34_baseline_equals_exact_sp_post": True,
            "one_artifact_only": True,
            "validation_provenance_preserved": True,
            "preview_pending_preserved": True,
        },
        "run_paths": {"run_dir_parent": str(RUN_DIR_PARENT),
                      "run_dir_prefix": "run-", "expected_run_dir_name": RUN_DIR_NAME,
                      "scratch_path": SCRATCH_PATH, "fresh_only": True},
        "marker_and_raw": {
            "exclusive_markers": [s["raw_files"]["marker"] for s in steps],
            "raw_files": [s["raw_files"] for s in steps],
            "refusals": "notes/rephase-1-publication-candidate-20261227/advance-v3/refusals/refusal-<stage>-<stamp>.json",
            "partials_preserved": True, "cleanup_allowed": False, "retry_allowed": False,
        },
        "confirmation": {
            "required_before_execute": True, "schema_version": CONFIRM_SCHEMA,
            "status": "PENDING",
            "required_fields": {
                "schema_version": CONFIRM_SCHEMA, "verdict": "PASS",
                "independent_of_author_and_implementer": True,
                "plan_sha256": "<sha256 plan.json>",
                "supervisor_sha256": meta["supervisor"]["sha256"],
                "baseline_worktree_inventory_sha256": BASE_WT["inventory_sha256"],
                "baseline_git_inventory_sha256": BASE_GIT["inventory_sha256"],
                "approved_scope": SCOPE, "approved_operation": OPERATION,
                "confirmed_utc": "<UTC ending Z>",
            },
        },
        "boundary": ("Prepared only; no project execution/import/action, no runtime writes, no State/checkpoint "
                     "creation, no Git command, network, subagent, marker or child. Pending independent "
                     "confirmation and root dispatch."),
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
    return {"status": plan["status"], "plan_path": str(PLAN_PATH.relative_to(WS)),
            "plan_bytes": len(data), "plan_sha256": _sbytes(data),
            "planner_sha256": _s256_file(PLANNER_SCRIPT),
            "supervisor_sha256": meta["supervisor"]["sha256"],
            "adapter_sha256": meta["adapter"]["sha256"],
            "operation": OPERATION, "scope": SCOPE, "step_order": plan["step_order"],
            "new_files": 4, "changed_files": 2, "state_advance": "pending_later_dispatch"}


def data_preflight(planner_constraints):
    if DATA_PATH.exists():
        raise RuntimeError("data-preflight-advance-stage.json already exists")
    plan_b = PLAN_PATH.read_bytes()
    plan = _strict_json(plan_b, "plan")
    if (plan.get("schema") != PLAN_SCHEMA or plan.get("operation") != OPERATION
            or plan.get("scope") != SCOPE):
        raise RuntimeError("plan identity/schema mismatch")
    plan_sha = _sbytes(plan_b)
    if plan.get("controller", {}).get("sha256") != _s256_file(PLANNER_SCRIPT):
        raise RuntimeError("plan controller pin mismatch")
    if plan.get("supervisor", {}).get("sha256") != _s256_file(SUPERVISOR_SCRIPT):
        raise RuntimeError("plan supervisor pin mismatch")
    if plan.get("adapter", {}).get("sha256") != _s256_file(ADAPTER_SCRIPT):
        raise RuntimeError("plan adapter pin mismatch")
    if plan.get("baseline_worktree") != BASE_WT or plan.get("baseline_git") != BASE_GIT:
        raise RuntimeError("plan baseline pins mismatch")
    evidence = _verify_all()
    steps = plan.get("steps", [])
    if [s.get("key") for s in steps] != ["SP_ADVANCE_STAGE", "W34_ADVANCE_STAGE"]:
        raise RuntimeError("plan step order mismatch")
    if plan.get("expected_outputs") != _expected_outputs(steps):
        raise RuntimeError("plan expected outputs mismatch")
    if plan.get("preserved_pins") != evidence["preserved_pins"]:
        raise RuntimeError("plan preserved pins mismatch")
    if plan.get("prior_evidence") != evidence["prior_evidence"]:
        raise RuntimeError("plan prior evidence pins mismatch")
    if plan.get("route_facts") != evidence["route_facts"] \
            or plan.get("production_config") != evidence["production_config"] \
            or plan.get("source_api_and_cli") != evidence["source_api_and_cli"] \
            or plan.get("time_and_stdout_policy") != evidence["time_and_stdout_policy"] \
            or plan.get("adapter", {}) != evidence["adapter_config"] \
            or plan.get("target_absence") != evidence["target_absence"] \
            or plan.get("candidate_build_run") != evidence["candidate_build_run"] \
            or plan.get("post_weekly_validation_04") != evidence["post_weekly_validation_04"] \
            or plan.get("baseline_state_hashes") != evidence["baseline_state_hashes"]:
        raise RuntimeError("plan verification facts differ from DATA verification")
    requirements = {}
    for label, spec in REQUIREMENT_PINS.items():
        pin = _verify_pin(WS, spec["rel"], (spec["bytes"], spec["sha256"], spec["mode"]),
                          f"requirement {label}")
        requirements[label] = {**spec, "bytes": pin["bytes"], "sha256": pin["sha256"]}
    if plan.get("requirements") != requirements:
        raise RuntimeError("plan requirements mismatch")
    summaries = []
    produced = set()
    for s in steps:
        cmd = s.get("command", {})
        code = cmd.get("code", "")
        if not isinstance(code, str) or cmd.get("argv") != ["python3", "-B", "-c", code] \
                or cmd.get("code_sha256") != _sha_bytes(code.encode()) \
                or cmd.get("cwd") != str(COPY) or cmd.get("timeout_sec") != SINGLE_TIMEOUT_SEC \
                or cmd.get("term_grace_sec") != TERM_GRACE_SEC or cmd.get("child_umask") != "0o002":
            raise RuntimeError(f"step command pin mismatch {s.get('key')}")
        compile(code, f"<plan-{s.get('key')}>", "exec")
        for p in s.get("required_absent_paths", []):
            if os.path.lexists(COPY / p):
                raise RuntimeError(f"required-absent present {p}")
        for p in s.get("required_present_paths", []):
            if p in produced:
                continue
            if not (COPY / p).is_file() or (COPY / p).is_symlink():
                raise RuntimeError(f"required-present missing {p}")
        produced.update(r["rel"] for r in s["expected_new_files"])
        produced.update(r["rel"] for r in s["expected_changed_files"])
        summaries.append({"key": s["key"], "action": s["action"], "route": s["route"],
                          "code_sha256": cmd["code_sha256"],
                          "expected_delta": s["expected_count_delta"],
                          "expected_new_files": s["expected_new_files"],
                          "expected_changed_files": s["expected_changed_files"],
                          "pre_state": s["pre_state"],
                          "expected_history_entry": s["expected_history_entry"],
                          "expected_checkpoint": s["expected_checkpoint"],
                          "forbid_absent_after": s["forbid_absent_after"],
                          "stdout_spec": s["stdout_spec"]})
    if plan.get("confirmation", {}).get("status") != "PENDING" \
            or plan.get("confirmation", {}).get("required_before_execute") is not True:
        raise RuntimeError("plan confirmation status mismatch")
    for name in (RUN_DIR_PARENT / RUN_DIR_NAME, INITIAL / "refusals",
                 INITIAL / "independent-confirmation.json"):
        if os.path.lexists(name):
            raise RuntimeError(f"unexpected existing advance-stage artifact {name}")
    if os.path.lexists(SCRATCH_PATH):
        raise RuntimeError("advance-stage scratch already exists")
    esc = _verify_supervisor_selfcheck()
    guard = _runtime_guard_checks(PLAN_PATH)
    predictions = _supervisor_prediction_checks(plan, evidence)
    H = _weekly02()
    wt2, git2 = H.walk_tree(COPY, True), H.walk_tree(COPY / ".git", False)
    if wt2["inventory_sha256"] != BASE_WT["inventory_sha256"] \
            or wt2["content_digest"] != BASE_WT["content_digest"] \
            or wt2["nodes_meta_digest"] != BASE_WT["nodes_meta_digest"] \
            or git2["inventory_sha256"] != BASE_GIT["inventory_sha256"] \
            or git2["content_digest"] != BASE_GIT["content_digest"] \
            or git2["nodes_meta_digest"] != BASE_GIT["nodes_meta_digest"] \
            or _s256_file(COPY / ".git/index") != BASE_GIT["index_sha256"]:
        raise RuntimeError("copy changed during advance-stage DATA preflight")
    post_hashes = H.state_hashes({
        "worktree": wt2, "git": git2, "index_sha256": _s256_file(COPY / ".git/index")})
    if post_hashes != evidence["baseline_state_hashes"]:
        raise RuntimeError("baseline state hashes changed during DATA preflight")
    out = {
        "schema": DATA_SCHEMA, "status": "DATA_PREFLIGHT_PASS",
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "plan_path": str(PLAN_PATH.relative_to(WS)), "plan_sha256": plan_sha,
        "planner_sha256": _s256_file(PLANNER_SCRIPT),
        "supervisor_sha256": _s256_file(SUPERVISOR_SCRIPT),
        "adapter_sha256": _s256_file(ADAPTER_SCRIPT),
        "operation": OPERATION, "scope": SCOPE, "copy": str(COPY),
        "single_child_timeout_sec": SINGLE_TIMEOUT_SEC,
        "term_grace_sec": TERM_GRACE_SEC, "child_umask": "0o002",
        "constraints": planner_constraints,
        "baseline_worktree": BASE_WT, "baseline_git": BASE_GIT,
        **evidence,
        "executor_self_check": esc,
        "runtime_data_real_guard_checks": guard,
        "supervisor_prediction_checks": predictions,
        "step_summaries": summaries,
        "markers_created": [], "children_launched": [], "project_imports": [],
        "network": False, "real_action_executed": False, "real_writer_executed": False,
        "runtime_writes": False, "state_advanced": False,
        "copy_unchanged_after_data_preflight": True,
        "git_unchanged_after_data_preflight": True,
        "pre_post_hashes": {
            "worktree_inventory_sha256": wt2["inventory_sha256"],
            "worktree_content_digest": wt2["content_digest"],
            "worktree_nodes_meta_digest": wt2["nodes_meta_digest"],
            "git_inventory_sha256": git2["inventory_sha256"],
            "git_content_digest": git2["content_digest"],
            "index_sha256": _s256_file(COPY / ".git/index"),
        },
        "data_real_chain": "Two steps SP then W34; each runtime DATA/REAL precondition must equal exact previous verified post (initial = weekly-validation-04 post baseline; W34 baseline must equal exact SP post); exclusive marker, pre-State raw, supervised child; full inventory post and prior evidence final recheck.",
        "boundary": ("Preparation/DATA preflight only; no real advance-stage CLI action, State/checkpoint write, "
                     "runtime write, marker, child, project import, Git command, network or confirmation. "
                     "Pending independent confirmation and root dispatch."),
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
    return {"status": "DATA_PREFLIGHT_PASS", "out": str(DATA_PATH.relative_to(WS)),
            "bytes": len(data), "sha256": _sbytes(data), "plan_sha256": plan_sha,
            "executor_self_check_passed": esc["passed"],
            "runtime_guard_check_passed": guard["passed"],
            "supervisor_prediction_checks_passed": all([
                predictions["both_routes_checkpoint_canonical_match"],
                predictions["both_routes_plan_logical_match"],
                predictions["both_routes_state_prediction_match"],
                predictions["prior_seven_artifact_pins_preserved_per_route"],
                predictions["single_current_candidate_predicted_per_route"],
                predictions["loaded_plan_and_review_files_exercised"],
                predictions["successor_states_exercised"],
            ]),
            "markers_created": [], "children_launched": [], "project_imports": [],
            "real_action_executed": False, "real_writer_executed": False,
            "runtime_writes": False, "state_advanced": False}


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


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    sub.add_parser("data-preflight")
    args = ap.parse_args()
    try:
        constraints = apply_constraints()
        out = build_plan() if args.cmd == "plan" else data_preflight(constraints)
        out["constraints"] = constraints
        print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "STOP_UNEXPECTED_ERROR",
                          "error": f"{type(exc).__name__}: {exc}",
                          "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
                         indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())




