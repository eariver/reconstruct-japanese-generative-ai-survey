#!/usr/bin/env python3
"""Compact planner and DATA preflight for one fresh W34 stage-validation child.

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
INITIAL = PACKET / "weekly-validation-04"
CODE_DIR = INITIAL / "code"
PLANNER_SCRIPT = pathlib.Path(__file__).resolve()
SUPERVISOR_SCRIPT = CODE_DIR / "weekly_validation_supervisor.py"
ADAPTER_SCRIPT = CODE_DIR / "weekly_validation_adapter.py"
CORRECTED_HELPER = CODE_DIR / "corrected_precondition_checks.py"
CORRECTED_HELPER_PIN = (3008, "f47553074f51772927f7fc81fb96450e4a03a52378950599bab9186cd60d1388", "0o664")
PLAN_PATH = INITIAL / "plan.json"
DATA_PATH = INITIAL / "data-preflight-weekly-validation-04.json"
COPY = WS / ".rephase-1-editorial-runtime/reader-layout-real-20261226T081207Z/candidate-work"
OLD_RUN = PACKET / "candidate-build/run-candidate-build-01"
OLD_PLANNER = WS / "notes/rephase-1-reader-layout-20261226/source-operation/code/source_planner.py"
OLD_PLANNER_PIN = (63180, "db066d75e66e282d4b8d6f9e91ca5c3ff2ec938c6ec954bf90fd8fcf0c543ba9")
OLD_SUPERVISOR = WS / "notes/rephase-1-reader-layout-20261226/source-operation/code/source_supervisor.py"
OLD_SUPERVISOR_PIN = (53467, "3ec11f40b9cfeea8ff11c459ae4e083226c44a1e454e3b6a62dcabbdcdc86b17")
WEEKLY02 = WS / "notes/rephase-1-reader-layout-20261226/weekly-02/code/weekly_supervisor.py"
WEEKLY02_PIN = (18824, "9719fb8b476ae52d1960d2b1b6b06b95deaea7d8b23f82df646a9d9493e458c6")
PLAN_SCHEMA = "rephase-1-publication-candidate-weekly-validation-04-v1"
CONFIRM_SCHEMA = "rephase-1-publication-candidate-weekly-validation-04-confirmation-v1"
DATA_SCHEMA = "rephase-1-publication-candidate-weekly-validation-04-data-preflight-v1"
OPERATION = "run-weekly-validation-04"
SCOPE = "W34_STAGE_VALIDATION_ONLY_FROM_VERIFIED_CANDIDATE_POST"
RUN_DIR_NAME = "run-weekly-validation-04"
RUN_DIR_PARENT = INITIAL
SCRATCH_PATH = "/tmp/opencode/publication-candidate-weekly-validation-04"
PYTHONUSERBASE = "/home/eariver/.local"
HEAD = "acde3d9f874bfe7e38babbbf38279c9b3049dcb8"
SHALLOW = "774dd39a951c9ac3818e83dfffd4c7666efb0a20"
SINGLE_TIMEOUT_SEC = 3600
TERM_GRACE_SEC = 5
BASE_WT = {
    "files": 12407, "dirs": 283, "total_bytes": 353271363,
    "inventory_sha256": "287fbe884b9e416b4bd6d896f4d9c2efb2c9a3fb411a0368826508c96cf30209",
    "content_digest": "eec9f97e1ecfe87d902afd97fefb408efe05ae3dcca568c75385de960b46ef22",
    "dirs_digest": "28bc5bd205295e2fe0671d3de8bf522d36e015dfbdff94ec08915a12f7f6ac35",
    "nodes_meta_digest": "9c21fb4843f116ba23bf9ba4a5899fc7516226749f0d6fccfb212d4d634a701f",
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
W34_CONTRACT = {
    **CLAUSE,
    "research_profile_version": "2.0-rc1",
    "research_profile_sha256": "666f8a064b190ffd35216e26d6fdf2dd0fa932cac7b1b0d6448e262ded77b9a8",
    "publication_profile_version": "2.0-rc1",
    "publication_profile_sha256": "99adff93ff443e02bdcce639ce5fc4d4c959ee45a804da70efc4277db57fdddb",
}
W34 = {
    "issue_id": "2026-W34", "short": "W34", "research_profile": "WEEKLY",
    "publication_profile": "WEEKLY_MAGAZINE", "page_count": 15,
    "source_root": "sources/2026-W34", "survey_root": "surveys/weekly/2026-W34",
    "state_rel": "sources/2026-W34/production-state.json",
    "state_pin": (5823, "196c3bf82e5ab24383498e5d37abeb3ed37a017cb0492c81d7ffa47d4f4a5083", "0o664"),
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
    "candidate_pin": (1506, "24dd3b1a87141be987472e7b06c193216d8c2dfd9abde1fb6e1ed60f6010da2c", "0o664"),
    "candidate_self_sha256": "a7e56cf09b14712328849819d6c1501592ec761207b64a81e601f07c013016a9",
    "validated_draft_checkpoint_rel": "sources/2026-W34/orchestration/v2/checkpoints/VALIDATED_DRAFT.json",
    "preview_approval_rel": "sources/2026-W34/gates/publication-preview-approval.json",
    "guard_rel": "sources/2026-W34/orchestration/v2/acceptance-revision.guard.json",
    "old_failed_report_rel": "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-publication-candidate-W34.json",
    "report_rel": "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-weekly-validation-04-W34.json",
    "artifacts": {
        "publication-pdf": {"rel": "surveys/weekly/2026-W34/main.pdf", "bytes": 380581, "sha256": "ac61e78020e17fd9eca51a9f33bb1cac8cda043e123148a2edd42d6dad1c0c9b", "mode": "0o664"},
        "quality-regression-bundle": {"rel": "sources/2026-W34/publication/v2/quality-regression-bundle-v2.json", "bytes": 2729, "sha256": "cde895e877660aabc154fece4a4b3d3163f548e3165dc71a29af88e193ace6b1", "mode": "0o664"},
        "reader-manuscript": {"rel": "sources/2026-W34/publication/v2/reader-manuscript-v2.json", "bytes": 18053, "sha256": "06cea6777da59bf855b2861347e05d9f171e3ee29370c3777f623fbcdd2ba5a7", "mode": "0o664"},
        "reader-surface-gate": {"rel": "sources/2026-W34/publication/v2/reader-surface-gate-v2.json", "bytes": 11899, "sha256": "b671d1d83de137e7957021b84fd596aa92a59537f046c85e6079a3a764bf65b2", "mode": "0o664"},
        "semantic-review": {"rel": "sources/2026-W34/publication/v2/semantic-editorial-review-v2.json", "bytes": 20508, "sha256": "66b41c5b8058ab633ff27faaa335194e6d912fa645f0e8b04370b6fb30650b0b", "mode": "0o664"},
        "validated-source": {"rel": "surveys/weekly/2026-W34/main.tex", "bytes": 54260, "sha256": "72002cab58fab06760848728a64ebbcd959a3ad54f78f781b3913ce7adaf1d19", "mode": "0o664"},
        "visual-review": {"rel": "sources/2026-W34/publication/v2/visual-review-v2.json", "bytes": 6623, "sha256": "2e8d74307a4f01625cb392d880498eddee16c07899f8e2fbffb8b0e4aa862203", "mode": "0o664"},
    },
    "contract": W34_CONTRACT,
    "prearch_record_path": "sources/2026-W34/research/v2/acceptance-revisions/w34-repaired-20261112-r2/checkpoint/record.json",
    "prearch_record_sha": "73ab28ea79da8bb13d7083d30eda7fa3188f060f0dbaa96a65e2407daae3ac48",
    "sp_report_recorded_at": "2026-12-27T02:29:47Z",
}
SP_PRESERVED = {
    "state": ("sources/SP-efficient-llm-2026/production-state.json", (5992, "a3c06fe2262f12a095a9f818b39fec846b99e376757b58ba5b11bf191390d63f", "0o664")),
    "profile": ("sources/SP-efficient-llm-2026/production-profile.json", (13748, "aff05fd573ce873afa24c0ede26c2b4591ee28b7048c9ed528e8fc389ed8ee45", "0o664")),
    "checkpoint": ("sources/SP-efficient-llm-2026/orchestration/v2/checkpoints/DRAFT_COMPLETE.json", (3865, "ca2fcb24be66ad65077356e609d8f013089ec3f3793c9f45a9c4772d5e9601ea", "0o664")),
    "candidate": ("sources/SP-efficient-llm-2026/publication/v2/publication-candidate-v2.json", (1596, "040d75a3271d26484d084e1378c8158056b6c28d7736bc9d540547685408c495", "0o664")),
    "stage_report": ("sources/SP-efficient-llm-2026/orchestration/v2/stage-validation/stage-validation-publication-candidate-SP.json", (1518, "3a51ba8d64d531d1f99c501a0487492292a66864888e4398346d242db72cbbdd", "0o664")),
}
V02_DIR = PACKET / "weekly-validation-02"
V02_REPORT_REL = "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-weekly-validation-02-W34.json"
V02_NONLAUNCH_ABSENT_PATHS = [
    str((V02_DIR / "run-weekly-validation-02").relative_to(WS)),
    str((V02_DIR / "refusals").relative_to(WS)),
    "/tmp/opencode/publication-candidate-weekly-validation-02",
]
V02_FILE_PINS = {
    "weekly_validation_02_plan": (f"{V02_DIR.relative_to(WS)}/plan.json", (41913, "c8e8d98740b633c7b8d44e0eb7ff7c8d9b41efb72a98d41d3309dd595e1f8feb", "0o664")),
    "weekly_validation_02_data_preflight": (f"{V02_DIR.relative_to(WS)}/data-preflight-weekly-validation-02.json", (31076, "2bb66ae10346a6c2634b6f397305a8ee7d500225cba8acfe8768f9431c674a36", "0o664")),
    "weekly_validation_02_confirmation": (f"{V02_DIR.relative_to(WS)}/independent-confirmation.json", (725, "4e6547e3ea6f11e4d22ee019f98f483a32c4654a6fcea8b98b36d3db1ee79101", "0o664")),
    "weekly_validation_02_planner": (f"{V02_DIR.relative_to(WS)}/code/weekly_validation_planner.py", (68484, "330c7d23b56a91866ac7c5964fb72c0d0777d519dd616c9d9750f49c83eb9cb7", "0o664")),
    "weekly_validation_02_supervisor": (f"{V02_DIR.relative_to(WS)}/code/weekly_validation_supervisor.py", (30943, "401126ff5a3aec8933da36efde5d59756337e4ac418e85dd93c3f4cd228a37fe", "0o664")),
    "weekly_validation_02_adapter": (f"{V02_DIR.relative_to(WS)}/code/weekly_validation_adapter.py", (20404, "4a561a83fdff99eca85409e6b05e284d0d7a5a89ea6f9a85de1bbb7e8e9f9b99", "0o664")),
}
V03_DIR = PACKET / "weekly-validation-03"
V03_REPORT_REL = "sources/2026-W34/orchestration/v2/stage-validation/stage-validation-weekly-validation-03-W34.json"
V03_FILE_PINS = {
    "weekly_validation_03_plan": (f"{V03_DIR.relative_to(WS)}/plan.json", (45918, "c97f0c685c7141354407cca75ea49c869969c8abc344d8d0bdb262bd786f4404", "0o664")),
    "weekly_validation_03_data_preflight": (f"{V03_DIR.relative_to(WS)}/data-preflight-weekly-validation-03.json", (34248, "4ff0160bc44fd0abbd9bfca27d12de777f4a72d940a9b54c2759e4344be0bccc", "0o664")),
    "weekly_validation_03_confirmation": (f"{V03_DIR.relative_to(WS)}/independent-confirmation.json", (725, "a65989b218fdc1794ae5e9da7aef64a1d9383a2048fc98571a44442dc90f625c", "0o664")),
    "weekly_validation_03_planner": (f"{V03_DIR.relative_to(WS)}/code/weekly_validation_planner.py", (74042, "9bf3816ed1f634901094c3305c7e431b83a20438b7177a14767e6d51f5e61c54", "0o664")),
    "weekly_validation_03_supervisor": (f"{V03_DIR.relative_to(WS)}/code/weekly_validation_supervisor.py", (31703, "cc1e6a410340a65ee58f46ce6c0bf1ff19ebba3fe6be040fa103abeeff046804", "0o664")),
    "weekly_validation_03_adapter": (f"{V03_DIR.relative_to(WS)}/code/weekly_validation_adapter.py", (20998, "5e70ac4badabfc32cca026f762fe589455be5fb1c917636c685ffe2af7395a46", "0o664")),
    "weekly_validation_03_failure": (f"{V03_DIR.relative_to(WS)}/run-weekly-validation-03/W34-stage-validation-03-failure.json", (1313, "56b019269f36b869926e19dbd9a67db8be1c8c61ad4af46a78917c9294d95a7f", "0o644")),
    "weekly_validation_03_run_evidence": (f"{V03_DIR.relative_to(WS)}/run-weekly-validation-03/run-evidence.json", (11817, "a785fe713bd326a1dc7b81358b692ffcc26acf3e453fe7f843917dc2b70ffae8", "0o644")),
}
PRIOR_EVIDENCE = {
    "astra_resolution": ("notes/rephase-1-publication-candidate-20261227/astra-resolution.md", (5491, "2c296648ef12363ae4b3fafbac1fceec15f29aed87a2c205e23be37d3c4ee3e8", "0o664")),
    "astra_continuation": ("notes/rephase-1-publication-candidate-20261227/astra-continuation.md", (923, "85426fea73c8deb4b7ed5d743f26b72522157dd7200a8ffe77bbf1f3880afb99", "0o664")),
    "independent_timeout_md": ("notes/rephase-1-publication-candidate-20261227/independent-timeout.md", (11799, "2e0e72678a219fc015c2fb7c204e2ab96e930e9c6079b7c9577203fd4a466712", "0o664")),
    "independent_timeout_machine": ("notes/rephase-1-publication-candidate-20261227/independent-timeout-machine.json", (20540, "a4c456c9d432a2ab382254123704db0b959ea5fb6f3869bce8e5ef1e50ff0a78", "0o664")),
    "candidate_build_plan": ("notes/rephase-1-publication-candidate-20261227/candidate-build/plan.json", (86536, "2abecd9d0fa22cd7dea4780b732152c99ccb5b658faec10a535aa7ee0757f332", "0o664")),
    "candidate_build_data_preflight": ("notes/rephase-1-publication-candidate-20261227/candidate-build/data-preflight-candidate-build.json", (53745, "08bae9ba8d3b9bf8a1c7386ed24b0ac9d1a0e75e57502daff354a0efa6546efb", "0o664")),
    "candidate_build_confirmation": ("notes/rephase-1-publication-candidate-20261227/candidate-build/independent-confirmation.json", (729, "54ff53f6ade9f389455ad77579114501004833993690caab6e559ecf331e5767", "0o664")),
    "candidate_build_failed_plan": ("notes/rephase-1-publication-candidate-20261227/candidate-build/failed-plan-attempt-1.json", (86536, "3dd73d2ac4f3d033f76cb10adba85df4135db5cae911d844a29268401ae35f56", "0o664")),
    "failed_run_evidence": (f"{OLD_RUN.relative_to(WS)}/run-evidence.json", (85559, "62ceb0369254e1c36381fa6564d1346ba24c8922aba510ae236d49972c5b7e79", "0o644")),
    "old_marker_W34_stage_validation": (f"{OLD_RUN.relative_to(WS)}/raw-marker-W34-stage-validation.json", (2182, "1229dd14ddac67aaea82529682b436e21db8e180e119bc00ca89a4e618627fbd", "0o644")),
    "old_W34_data": (f"{OLD_RUN.relative_to(WS)}/W34-stage-validation-DATA.json", (15217, "e1e6ec77fc60f6f00b13c104b1e69bf8561081bb116e4cd2a7d053353933bf61", "0o644")),
    "old_W34_real": (f"{OLD_RUN.relative_to(WS)}/W34-stage-validation-REAL.json", (15544, "5aba9127b25accbb5cf9704eeafe93d5c3d8c6877bf9f8ef3af1a905ac14e45a", "0o644")),
    "old_W34_supervision": (f"{OLD_RUN.relative_to(WS)}/W34-stage-validation-supervision.json", (3243, "fb8649a4dfab381711d694508cc6bc328df028512318e3845c5b7c14632e54eb", "0o644")),
    "old_W34_failure": (f"{OLD_RUN.relative_to(WS)}/W34-stage-validation-failure.json", (1040, "1ff0fed994e999295260f9174b12a5bdc0504e210e6d1aae7b45c710b6eda617", "0o644")),
    "old_W34_stdout": (f"{OLD_RUN.relative_to(WS)}/W34-stage-validation.stdout.log", (0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "0o664")),
    "old_W34_stderr": (f"{OLD_RUN.relative_to(WS)}/W34-stage-validation.stderr.log", (0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "0o664")),
    "old_W34_candidate_post": (f"{OLD_RUN.relative_to(WS)}/W34-candidate-post.json", (17935, "3cdfdab1a6adc1a770c646f965d8885dfd84189377013ebda992bf5fd8ec883a", "0o644")),
    "old_SP_stage_post": (f"{OLD_RUN.relative_to(WS)}/SP-stage-validation-post.json", (19057, "16758a89cc08550ad97e01bc7b83db0ecaf8f1af74c6a7feb367af3eb2080285", "0o644")),
    "old_SP_candidate_post": (f"{OLD_RUN.relative_to(WS)}/SP-candidate-post.json", (18022, "fc9b26dcb2f5f7e103c94e31924a51022256b420c7273ec0b3a6c30b667b6763", "0o644")),
    **V02_FILE_PINS,
    **V03_FILE_PINS,
}
ENV_TEMPLATE = {
    "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
    "HOME": "{scratch}/iso-home", "TMPDIR": "{scratch}/iso-tmp", "XDG_CONFIG_HOME": "{scratch}/iso-xdg",
    "LANG": "C", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUSERBASE": PYTHONUSERBASE,
    "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
    "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
    "GIT_ASKPASS": "/bin/false", "GIT_SSH_COMMAND": "/bin/false",
}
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
    selected, names = [], []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in HELPER_NAMES:
            selected.append(node); names.append(node.name)
    if sorted(names) != sorted(HELPER_NAMES):
        raise RuntimeError(f"reviewed planner helper whitelist incomplete: {sorted(HELPER_NAMES - set(names))}")
    module = ast.Module(body=selected, type_ignores=[])
    ast.fix_missing_locations(module)
    exec(compile(module, str(OLD_PLANNER), "exec"), globals())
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
        "git_index": (index_sha == BASE_GIT["index_sha256"] and len(index_b) == BASE_GIT["index_bytes"]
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


def _artifact_ref(spec):
    return {"path": spec["rel"], "sha256": spec["sha256"], "byte_count": spec["bytes"]}


def _artifact_rows(cfg):
    return [{"name": n, "path": cfg["artifacts"][n]["rel"], "sha256": cfg["artifacts"][n]["sha256"]}
            for n in sorted(cfg["artifacts"])]


def verify_prior_evidence():
    prior = {}
    for label, (rel, pin) in PRIOR_EVIDENCE.items():
        info = verify_pin(WS, rel, pin)
        prior[label] = {"rel": rel, "bytes": info["bytes"], "sha256": info["sha256"], "mode": info["mode"]}
    machine = _json_doc((WS / PRIOR_EVIDENCE["independent_timeout_machine"][0]).read_bytes(),
                        "independent timeout machine")
    cw = machine.get("candidate_work", {})
    inv = cw.get("inventory_recomputed", {})
    if inv.get("worktree") != {"files": BASE_WT["files"], "dirs": BASE_WT["dirs"],
                              "total_bytes": BASE_WT["total_bytes"],
                              "inventory_sha256": BASE_WT["inventory_sha256"],
                              "content_digest": BASE_WT["content_digest"],
                              "dirs_digest": BASE_WT["dirs_digest"],
                              "nodes_meta_digest": BASE_WT["nodes_meta_digest"]}:
        raise RuntimeError("independent timeout machine worktree does not match baseline")
    if inv.get("git") != {"files": BASE_GIT["files"], "dirs": BASE_GIT["dirs"],
                          "total_bytes": BASE_GIT["total_bytes"],
                          "inventory_sha256": BASE_GIT["inventory_sha256"],
                          "content_digest": BASE_GIT["content_digest"],
                          "dirs_digest": BASE_GIT["dirs_digest"],
                          "nodes_meta_digest": BASE_GIT["nodes_meta_digest"]}:
        raise RuntimeError("independent timeout machine git does not match baseline")
    if inv.get("index_sha256") != BASE_GIT["index_sha256"] or inv.get("bad_entries") != 0:
        raise RuntimeError("independent timeout machine index/bad mismatch")
    if not cw.get("matches_w34_candidate_post_exactly") or not cw.get("absent_targets", {}).get("W34_stage_validation_report_lexists") is False:
        raise RuntimeError("independent timeout machine target/post facts mismatch")
    to = machine.get("timeout_evidence", {})
    if (to.get("run_evidence_status") != "FAILED" or to.get("timeout_sec") != 1200
            or to.get("timed_out") is not True or to.get("failure_record_preserved") is not True
            or to.get("marker_preserved") is not True):
        raise RuntimeError("independent timeout machine timeout evidence mismatch")
    failed_ev = _json_doc((WS / PRIOR_EVIDENCE["failed_run_evidence"][0]).read_bytes(), "failed run evidence")
    if (failed_ev.get("status") != "FAILED" or failed_ev.get("operation") != "run-candidate-build-01"
            or failed_ev.get("failure_step") != "W34_STAGE_VALIDATION"
            or failed_ev.get("completed_steps") != ["SP_CANDIDATE", "SP_STAGE_VALIDATION", "W34_CANDIDATE"]):
        raise RuntimeError("failed run evidence fields mismatch")
    old_texts = [
        (WS / PRIOR_EVIDENCE["candidate_build_plan"][0]).read_text(),
        (WS / PRIOR_EVIDENCE["candidate_build_data_preflight"][0]).read_text(),
        (WS / PRIOR_EVIDENCE["failed_run_evidence"][0]).read_text(),
    ]
    for rel, _pin in V02_FILE_PINS.values():
        old_texts.append((WS / rel).read_text())
    for rel, _pin in V03_FILE_PINS.values():
        old_texts.append((WS / rel).read_text())
    if any(W34["report_rel"] in text for text in old_texts):
        raise RuntimeError("fresh report path was previously targeted in prior plan/data/evidence/code")
    if any(pathlib.Path(W34["report_rel"]).name in text for text in old_texts):
        raise RuntimeError("fresh report basename was previously targeted")
    for p in V02_NONLAUNCH_ABSENT_PATHS:
        path = pathlib.Path(p) if pathlib.Path(p).is_absolute() else WS / p
        if os.path.lexists(path):
            raise RuntimeError(f"weekly-validation-02 nonlaunch absent path unexpectedly present: {p}")
    v02_plan = _json_doc((WS / V02_FILE_PINS["weekly_validation_02_plan"][0]).read_bytes(), "v02 plan")
    v02_data = _json_doc((WS / V02_FILE_PINS["weekly_validation_02_data_preflight"][0]).read_bytes(), "v02 data")
    v02_conf = _json_doc((WS / V02_FILE_PINS["weekly_validation_02_confirmation"][0]).read_bytes(), "v02 confirmation")
    if (v02_plan.get("operation") != "run-weekly-validation-02"
            or v02_data.get("plan_sha256") != V02_FILE_PINS["weekly_validation_02_plan"][1][1]
            or v02_conf.get("plan_sha256") != V02_FILE_PINS["weekly_validation_02_plan"][1][1]
            or v02_conf.get("supervisor_sha256") != V02_FILE_PINS["weekly_validation_02_supervisor"][1][1]
            or v02_conf.get("verdict") != "PASS"):
        raise RuntimeError("weekly-validation-02 nonlaunch account pins mismatch")
    v03_plan = _json_doc((WS / V03_FILE_PINS["weekly_validation_03_plan"][0]).read_bytes(), "v03 plan")
    v03_data = _json_doc((WS / V03_FILE_PINS["weekly_validation_03_data_preflight"][0]).read_bytes(), "v03 data")
    v03_conf = _json_doc((WS / V03_FILE_PINS["weekly_validation_03_confirmation"][0]).read_bytes(), "v03 confirmation")
    v03_ev = _json_doc((WS / V03_FILE_PINS["weekly_validation_03_run_evidence"][0]).read_bytes(), "v03 run evidence")
    v03_fail = _json_doc((WS / V03_FILE_PINS["weekly_validation_03_failure"][0]).read_bytes(), "v03 failure")
    if (v03_plan.get("operation") != "run-weekly-validation-03"
            or v03_data.get("plan_sha256") != V03_FILE_PINS["weekly_validation_03_plan"][1][1]
            or v03_conf.get("plan_sha256") != V03_FILE_PINS["weekly_validation_03_plan"][1][1]
            or v03_conf.get("supervisor_sha256") != V03_FILE_PINS["weekly_validation_03_supervisor"][1][1]
            or v03_conf.get("verdict") != "PASS"):
        raise RuntimeError("weekly-validation-03 failed-before-child account pins mismatch")
    if (v03_ev.get("status") != "FAILED" or v03_ev.get("operation") != "run-weekly-validation-03"
            or v03_ev.get("failure_step") != "W34_STAGE_VALIDATION"
            or v03_ev.get("failure_stage") != "W34_STAGE_VALIDATION:DATA"
            or v03_ev.get("completed_steps") != []
            or v03_fail.get("marker_exists") is not False
            or v03_fail.get("raw_files_present") != []
            or v03_fail.get("error", {}).get("message") != "step timeout/umask mismatch"):
        raise RuntimeError("weekly-validation-03 failed-before-child evidence mismatch")
    v03_run = V03_DIR / "run-weekly-validation-03"
    if not v03_run.is_dir() or os.path.lexists(V03_DIR / "refusals"):
        raise RuntimeError("weekly-validation-03 run dir/refusals preservation mismatch")
    v03_scratch = pathlib.Path("/tmp/opencode/publication-candidate-weekly-validation-03")
    if not v03_scratch.is_dir() or sorted(p.name for p in v03_scratch.iterdir()) != ["iso-home", "iso-tmp", "iso-xdg"] \
            or any(p.is_file() or p.is_symlink() for p in v03_scratch.iterdir()):
        raise RuntimeError("weekly-validation-03 scratch preservation mismatch")
    if os.path.lexists(COPY / V03_REPORT_REL):
        raise RuntimeError("weekly-validation-03 report unexpectedly present")
    nonlaunch = {
        "status": "UNEXECUTED_NONLAUNCH_PIN_BLOCKER",
        "plan": {"rel": V02_FILE_PINS["weekly_validation_02_plan"][0],
                 "bytes": V02_FILE_PINS["weekly_validation_02_plan"][1][0],
                 "sha256": V02_FILE_PINS["weekly_validation_02_plan"][1][1]},
        "data_preflight": {"rel": V02_FILE_PINS["weekly_validation_02_data_preflight"][0],
                           "bytes": V02_FILE_PINS["weekly_validation_02_data_preflight"][1][0],
                           "sha256": V02_FILE_PINS["weekly_validation_02_data_preflight"][1][1]},
        "confirmation": {"rel": V02_FILE_PINS["weekly_validation_02_confirmation"][0],
                         "bytes": V02_FILE_PINS["weekly_validation_02_confirmation"][1][0],
                         "sha256": V02_FILE_PINS["weekly_validation_02_confirmation"][1][1]},
        "run_dir_absent": True, "refusals_absent": True, "scratch_absent": True,
        "reason": "Stopped before launch after final resolution update changed pinned astra-resolution evidence; no run directory/scratch/marker created.",
    }
    failed03 = {
        "status": "FAILED_BEFORE_CHILD_NO_MARKER_NO_CHILD",
        "plan": {"rel": V03_FILE_PINS["weekly_validation_03_plan"][0], "bytes": V03_FILE_PINS["weekly_validation_03_plan"][1][0],
                 "sha256": V03_FILE_PINS["weekly_validation_03_plan"][1][1]},
        "data_preflight": {"rel": V03_FILE_PINS["weekly_validation_03_data_preflight"][0], "bytes": V03_FILE_PINS["weekly_validation_03_data_preflight"][1][0],
                           "sha256": V03_FILE_PINS["weekly_validation_03_data_preflight"][1][1]},
        "confirmation": {"rel": V03_FILE_PINS["weekly_validation_03_confirmation"][0], "bytes": V03_FILE_PINS["weekly_validation_03_confirmation"][1][0],
                         "sha256": V03_FILE_PINS["weekly_validation_03_confirmation"][1][1]},
        "run_evidence": {"rel": V03_FILE_PINS["weekly_validation_03_run_evidence"][0], "bytes": V03_FILE_PINS["weekly_validation_03_run_evidence"][1][0],
                         "sha256": V03_FILE_PINS["weekly_validation_03_run_evidence"][1][1]},
        "failure": {"rel": V03_FILE_PINS["weekly_validation_03_failure"][0], "bytes": V03_FILE_PINS["weekly_validation_03_failure"][1][0],
                    "sha256": V03_FILE_PINS["weekly_validation_03_failure"][1][1]},
        "failure_stage": "W34_STAGE_VALIDATION:DATA", "error": "step timeout/umask mismatch",
        "completed_steps": [], "marker_exists": False, "child_launched": False,
        "run_dir_preserved": True, "refusals_absent": True, "scratch_preserved_empty_iso_dirs": True,
        "report_absent": True,
        "reason": "Pinned pure precondition_checks hardcoded 1200s; -04 corrects only W34 deadline to exact 3600s and preserves -03 evidence.",
    }
    return {"pins": prior, "weekly_validation_02_nonlaunch": nonlaunch,
            "weekly_validation_03_failed_before_child": failed03, "machine": {
        "path": PRIOR_EVIDENCE["independent_timeout_machine"][0],
        "bytes": PRIOR_EVIDENCE["independent_timeout_machine"][1][0],
        "sha256": PRIOR_EVIDENCE["independent_timeout_machine"][1][1],
        "verdict": machine.get("verdict"),
        "matches_w34_candidate_post_exactly": True,
        "worktree_inventory_sha256": inv.get("worktree", {}).get("inventory_sha256"),
        "git_inventory_sha256": inv.get("git", {}).get("inventory_sha256"),
        "index_sha256": inv.get("index_sha256"),
    }, "failed_run": {
        "path": PRIOR_EVIDENCE["failed_run_evidence"][0],
        "bytes": PRIOR_EVIDENCE["failed_run_evidence"][1][0],
        "sha256": PRIOR_EVIDENCE["failed_run_evidence"][1][1],
        "status": "FAILED", "completed_steps": failed_ev["completed_steps"],
        "failure_step": failed_ev["failure_step"],
    }}


def verify_w34_and_evidence(wt):
    cfg = W34
    for key in ("state", "profile", "checkpoint", "old_report", "pre_tex_review",
                "pre_tex_surface", "receipt", "architecture", "approval",
                "review_index", "arch_review", "arch_review_approval", "candidate"):
        rel = cfg[key + "_rel"]; pin = cfg[key + "_pin"]
        verify_pin(COPY, rel, pin)
    for spec in cfg["artifacts"].values():
        verify_pin(COPY, spec["rel"], (spec["bytes"], spec["sha256"], spec["mode"]))
    for label, (rel, pin) in SP_PRESERVED.items():
        verify_pin(COPY, rel, pin)

    state = _json_doc((COPY / cfg["state_rel"]).read_bytes(), "W34 state")
    if (state.get("schema_version") != "2.0-rc1" or state.get("issue_id") != cfg["issue_id"]
            or state.get("research_profile") != cfg["research_profile"]
            or state.get("publication_profile") != cfg["publication_profile"]):
        raise RuntimeError("W34 state identity mismatch")
    if (state.get("lifecycle_state") != "VALIDATED_DRAFT"
            or state.get("next_action") != "stage:publication-candidate"
            or state.get("terminal_reason") is not None):
        raise RuntimeError("W34 state transition fields mismatch")
    if state.get("implementation", {}).get("repository_commit_sha") != "480823560c0c26ed2e5baa18e0e79a22b2839a27":
        raise RuntimeError("W34 state historical implementation mismatch")
    if state.get("profile") != {"path": cfg["profile_rel"], "sha256": cfg["profile_pin"][1]}:
        raise RuntimeError("W34 state profile ref mismatch")
    if state.get("contract") != cfg["contract"]:
        raise RuntimeError("W34 state contract mismatch")
    if state.get("human_gates") != {"architecture_review": "approved", "publication_preview": "pending"}:
        raise RuntimeError("W34 state human gates mismatch")
    if state.get("publication_revalidation_provenance") is not None:
        raise RuntimeError("W34 publication_revalidation_provenance not null")
    prov = state.get("checkpoint_provenance", {})
    if prov.get("validation") != {"path": cfg["checkpoint_rel"], "sha256": cfg["checkpoint_pin"][1]}:
        raise RuntimeError("W34 validation provenance mismatch")
    for k in ("evidence", "materiality", "completeness"):
        if prov.get(k) != {"path": cfg["prearch_record_path"], "sha256": cfg["prearch_record_sha"]}:
            raise RuntimeError(f"W34 PREARCH {k} provenance mismatch")
    if prov.get("publication_preview") is not None:
        raise RuntimeError("W34 publication_preview provenance not null")
    hist = state.get("history")
    expected_last = {"from": "DRAFT_COMPLETE", "to": "VALIDATED_DRAFT",
                     "recorded_at": cfg["checkpoint_recorded_at"], "repository_commit_sha": HEAD}
    if not isinstance(hist, list) or len(hist) != 8 or hist[-1] != expected_last:
        raise RuntimeError("W34 state history mismatch")
    mc = state.get("machine_checkpoints", {})
    if (mc.get("validation") != "passed" or mc.get("publication_preview") != "pending"
            or mc.get("freeze") != "pending" or mc.get("release") != "pending"):
        raise RuntimeError("W34 state machine checkpoints mismatch")

    checkpoint = _json_doc((COPY / cfg["checkpoint_rel"]).read_bytes(), "W34 checkpoint")
    if (checkpoint.get("schema_version") != "2.0-rc1" or checkpoint.get("issue_id") != cfg["issue_id"]
            or checkpoint.get("from_state") != "DRAFT_COMPLETE" or checkpoint.get("to_state") != "VALIDATED_DRAFT"
            or checkpoint.get("checkpoints") != ["validation"]
            or checkpoint.get("recorded_at") != cfg["checkpoint_recorded_at"]
            or checkpoint.get("contract") != cfg["contract"]
            or checkpoint.get("artifacts") != _artifact_rows(cfg)):
        raise RuntimeError("W34 DRAFT_COMPLETE checkpoint fields mismatch")
    reviews = checkpoint.get("reviews")
    if not isinstance(reviews, list) or len(reviews) != 1:
        raise RuntimeError("W34 checkpoint reviews mismatch")
    rv = reviews[0]
    if (set(rv) != {"check_id", "kind", "status", "executor", "evidence", "result"}
            or rv.get("check_id") != "CORE_STAGE_CONTRACT" or rv.get("kind") != "DETERMINISTIC"
            or rv.get("status") != "PASS"
            or rv.get("executor") != f"scripts.survey_stage_validation_v2@{HEAD}"
            or rv.get("result") != {"path": cfg["old_report_rel"], "sha256": cfg["old_report_pin"][1]}):
        raise RuntimeError("W34 checkpoint review fields mismatch")

    old_report = _json_doc((COPY / cfg["old_report_rel"]).read_bytes(), "W34 old report")
    if (set(old_report) != set(STAGE_REPORT_KEYS) or old_report.get("status") != "PASS"
            or old_report.get("from_state") != "DRAFT_COMPLETE" or old_report.get("to_state") != "VALIDATED_DRAFT"
            or old_report.get("recorded_at") != cfg["old_report_recorded_at"]
            or old_report.get("contract") != cfg["contract"]
            or old_report.get("artifacts") != _artifact_rows(cfg)):
        raise RuntimeError("W34 old stage report fields mismatch")

    cand_b = (COPY / cfg["candidate_rel"]).read_bytes()
    cand = _json_doc(cand_b, "W34 candidate")
    if set(cand) != {"schema_version", "issue_id", "publication_profile", "status", "reader_manuscript",
                     "source", "pdf", "quality_bundle", "semantic_review", "visual_review", "candidate_sha256"}:
        raise RuntimeError("W34 candidate keys mismatch")
    if (cand.get("schema_version") != "2.0-rc1" or cand.get("issue_id") != cfg["issue_id"]
            or cand.get("publication_profile") != cfg["publication_profile"]
            or cand.get("status") != "READY_FOR_PUBLICATION_PREVIEW"):
        raise RuntimeError("W34 candidate fixed fields mismatch")
    expected_refs = {
        "reader_manuscript": _artifact_ref(cfg["artifacts"]["reader-manuscript"]),
        "source": _artifact_ref(cfg["artifacts"]["validated-source"]),
        "pdf": {"storage": "REPOSITORY_FILE", **_artifact_ref(cfg["artifacts"]["publication-pdf"]),
                "page_count": cfg["page_count"], "actions_artifact": None},
        "quality_bundle": _artifact_ref(cfg["artifacts"]["quality-regression-bundle"]),
        "semantic_review": _artifact_ref(cfg["artifacts"]["semantic-review"]),
        "visual_review": _artifact_ref(cfg["artifacts"]["visual-review"]),
    }
    for k, v in expected_refs.items():
        if cand.get(k) != v:
            raise RuntimeError(f"W34 candidate {k} authority mismatch")
    base = {k: v for k, v in cand.items() if k != "candidate_sha256"}
    if cand.get("candidate_sha256") != cfg["candidate_self_sha256"] or cand.get("candidate_sha256") != jdigest(base):
        raise RuntimeError("W34 candidate internal self digest mismatch")
    if cand.get("candidate_sha256") == cfg["candidate_pin"][1]:
        raise RuntimeError("W34 candidate file sha equals self digest")

    for rel in (cfg["report_rel"], cfg["old_failed_report_rel"], V02_REPORT_REL, V03_REPORT_REL,
                cfg["validated_draft_checkpoint_rel"], cfg["preview_approval_rel"], cfg["guard_rel"]):
        if os.path.lexists(COPY / rel):
            raise RuntimeError(f"W34 target/absent path present: {rel}")
    for p in ((COPY / cfg["report_rel"]).parent, (COPY / cfg["validated_draft_checkpoint_rel"]).parent,
              (COPY / cfg["preview_approval_rel"]).parent, (COPY / cfg["guard_rel"]).parent):
        st = os.lstat(p)
        if not stat.S_ISDIR(st.st_mode) or stat.S_ISLNK(st.st_mode) or oct(stat.S_IMODE(st.st_mode)) != "0o775":
            raise RuntimeError(f"W34 target parent not regular 0o775 dir: {p}")
    hits = [p for p in wt["files"] if pathlib.Path(p).name == pathlib.Path(cfg["report_rel"]).name]
    if hits:
        raise RuntimeError(f"fresh report basename already present in worktree: {hits[:3]}")
    if pathlib.Path(cfg["report_rel"]).name == pathlib.Path(cfg["old_failed_report_rel"]).name:
        raise RuntimeError("fresh report path equals old failed target")
    return {"state": state, "candidate": cand}


def verify_corrected_helper_source():
    info = verify_pin(CODE_DIR, "corrected_precondition_checks.py", CORRECTED_HELPER_PIN)
    old_text = OLD_SUPERVISOR.read_text(encoding="utf-8")
    old_tree = ast.parse(old_text, filename=str(OLD_SUPERVISOR))
    old_fn = [n for n in old_tree.body if isinstance(n, ast.FunctionDef) and n.name == "precondition_checks"][0]
    old_lines = old_text.splitlines()[old_fn.lineno - 1:old_fn.end_lineno]
    old_if = '    if cmd.get("timeout_sec") != 1200 or cmd.get("term_grace_sec") != 5 or cmd.get("child_umask") != "0o002":'
    if old_lines.count(old_if) != 1:
        raise RuntimeError("old precondition_checks timeout condition missing/duplicated")
    new_block = [
        '    expected_timeout = 3600 if (',
        '        step.get("key") == "W34_STAGE_VALIDATION"',
        '        and step.get("route") == "2026-W34"',
        '        and step.get("issue_id") == "2026-W34"',
        '        and step.get("kind") == "stage_validation"',
        '    ) else 1200',
        '    if cmd.get("timeout_sec") != expected_timeout or cmd.get("term_grace_sec") != 5 or cmd.get("child_umask") != "0o002":',
    ]
    expected_lines = []
    for line in old_lines:
        if line == old_if:
            expected_lines.extend(new_block)
        else:
            expected_lines.append(line)
    expected_text = "\n".join(expected_lines) + "\n"
    actual_text = CORRECTED_HELPER.read_text(encoding="utf-8")
    if actual_text != expected_text:
        raise RuntimeError("corrected helper differs from exact precondition_checks copy beyond timeout condition")
    new_tree = ast.parse(actual_text, filename=str(CORRECTED_HELPER))
    if len(new_tree.body) != 1 or not isinstance(new_tree.body[0], ast.FunctionDef)             or new_tree.body[0].name != "precondition_checks":
        raise RuntimeError("corrected helper must contain only precondition_checks")
    if [a.arg for a in new_tree.body[0].args.args] != ["plan", "step", "prev_state", "copy"]:
        raise RuntimeError("corrected helper arguments mismatch")
    return {"path": str(CORRECTED_HELPER.relative_to(WS)), "bytes": info["bytes"],
            "sha256": info["sha256"], "mode": info["mode"],
            "only_function": "precondition_checks", "other_checks_preserved_exact_text": True,
            "w34_expected_timeout_sec": 3600, "other_expected_timeout_sec": 1200,
            "old_helper_unchanged": True, "old_helper_pin": {"rel": str(OLD_SUPERVISOR.relative_to(WS)),
                                                              "bytes": OLD_SUPERVISOR_PIN[0], "sha256": OLD_SUPERVISOR_PIN[1]}}

def inspect_source_api():
    pub_text = (COPY / "scripts/survey_publication_v2.py").read_text(encoding="utf-8")
    stage_text = (COPY / "scripts/survey_stage_validation_v2.py").read_text(encoding="utf-8")
    pub_tree = ast.parse(pub_text, filename="scripts/survey_publication_v2.py")
    stage_tree = ast.parse(stage_text, filename="scripts/survey_stage_validation_v2.py")
    pub_funcs = {n.name: n for n in pub_tree.body if isinstance(n, ast.FunctionDef)}
    stage_funcs = {n.name: n for n in stage_tree.body if isinstance(n, ast.FunctionDef)}
    if "validate_candidate" not in pub_funcs or "build_candidate" not in pub_funcs:
        raise RuntimeError("publication API functions missing")
    if "main" in pub_funcs or 'if __name__ == "__main__"' in pub_text:
        raise RuntimeError("survey_publication_v2 unexpectedly exposes CLI main")
    vc = pub_funcs["validate_candidate"]
    vc_args = [a.arg for a in vc.args.args]
    vc_kw = [a.arg for a in vc.args.kwonlyargs]
    if vc_args != ["repo_root", "path"] or vc_kw != ["issue_id", "expected_proof_ref"]:
        raise RuntimeError(f"validate_candidate signature mismatch: {vc_args} {vc_kw}")
    if "validate_stage" not in stage_funcs or "main" not in stage_funcs:
        raise RuntimeError("stage validation functions missing")
    vs = stage_funcs["validate_stage"]
    vs_args = [a.arg for a in vs.args.args]
    if vs_args != ["repo_root", "cfg", "state_path", "supplied", "output_path", "recorded_at"]:
        raise RuntimeError(f"validate_stage args mismatch: {vs_args}")
    flags = []
    for n in ast.walk(stage_funcs["main"]):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add_argument":
            for a in n.args:
                if isinstance(a, ast.Constant) and isinstance(a.value, str) and a.value.startswith("--"):
                    flags.append(a.value)
    required_flags = ["--repo-root", "--config", "--state", "--artifact", "--output", "--recorded-at"]
    if not set(required_flags).issubset(set(flags)) or "--implementation-sha" in flags:
        raise RuntimeError(f"stage CLI flags mismatch: {sorted(set(flags))}")
    if "datetime.now(timezone.utc)" not in stage_text or "print(path)" not in stage_text or "return 2" not in stage_text:
        raise RuntimeError("stage CLI actual UTC/print/error facts mismatch")
    if '"VALIDATED_DRAFT": {"publication-candidate"}' not in stage_text:
        raise RuntimeError("REQUIRED_CURRENT VALIDATED_DRAFT mismatch")

    config = _json_doc((COPY / "config/survey-production-v2.json").read_bytes(), "production config")
    expected_entry = {
        "action_kind": "LOCAL_SCRIPT", "handler": "stage:publication-candidate",
        "validator": "validate:publication-candidate", "validator_version": "2.0-rc1",
        "handoff_required": False, "next_state": "RELEASE_CANDIDATE", "checkpoints": [],
        "artifacts": [{"name": "publication-candidate", "path": "{source_root}/publication/v2/publication-candidate-v2.json"}],
    }
    if config.get("orchestration", {}).get("stage_plan", {}).get("VALIDATED_DRAFT") != expected_entry:
        raise RuntimeError("config stage plan VALIDATED_DRAFT mismatch")
    state_auth = config.get("state_authority", {})
    if (state_auth.get("authoritative_filename") != "production-state.json"
            or state_auth.get("publication_preview_approval_path") != "gates/publication-preview-approval.json"
            or state_auth.get("agent_checkpoint_dir") != "orchestration/v2/checkpoints"):
        raise RuntimeError("state_authority config mismatch")
    schema = _json_doc((COPY / "schemas/publication-candidate-v2.schema.json").read_bytes(), "candidate schema")
    if schema.get("properties", {}).get("status", {}).get("const") != "READY_FOR_PUBLICATION_PREVIEW":
        raise RuntimeError("candidate schema status const mismatch")
    adapter_text = ADAPTER_SCRIPT.read_text(encoding="utf-8")
    if W34["report_rel"] not in adapter_text or "scripts.survey_stage_validation_v2" not in adapter_text:
        raise RuntimeError("adapter fresh report path or CLI module missing")
    if "--recorded-at" in adapter_text:
        raise RuntimeError("adapter unexpectedly supplies --recorded-at")
    corrected = verify_corrected_helper_source()
    files = {rel: {"path": str(COPY / rel), "bytes": pin[0], "sha256": pin[1]} for rel, pin in SOURCE_PINS.items()}
    return {
        "corrected_helper_source": corrected,
        "files": files,
        "signatures": {
            "validate_candidate": {"module": "scripts.survey_publication_v2", "args": vc_args, "kwonly": vc_kw},
            "validate_stage": {"module": "scripts.survey_stage_validation_v2", "args": vs_args, "kwonly": []},
        },
        "source_facts": {
            "publication_module_has_no_cli": True,
            "stage_cli_flags": sorted(set(flags)),
            "stage_cli_required_flags_present": True,
            "stage_cli_forbids_implementation_sha_flag": True,
            "stage_cli_actual_now_utc_fallback": True,
            "stage_cli_prints_path_and_returns_2_on_error": True,
            "required_current_validated_draft": ["publication-candidate"],
            "config_stage_plan_validated_draft": expected_entry,
            "candidate_schema_status_const": "READY_FOR_PUBLICATION_PREVIEW",
            "adapter_uses_unmodified_cli_module": "scripts.survey_stage_validation_v2",
            "adapter_report_rel": W34["report_rel"],
            "adapter_has_no_recorded_at_override": True,
        },
    }


def build_preserved_pins():
    preserved = {}
    def add(rel, pin):
        preserved[rel] = {"rel": rel, "bytes": pin[0], "mode": pin[2], "sha256": pin[1]}
    for rel, pin in SOURCE_PINS.items():
        add(rel, pin)
    for key in ("state", "profile", "checkpoint", "old_report", "pre_tex_review",
                "pre_tex_surface", "receipt", "architecture", "approval",
                "review_index", "arch_review", "arch_review_approval", "candidate"):
        add(W34[key + "_rel"], W34[key + "_pin"])
    for spec in W34["artifacts"].values():
        add(spec["rel"], (spec["bytes"], spec["sha256"], spec["mode"]))
    for label, (rel, pin) in SP_PRESERVED.items():
        add(rel, pin)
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
    for p in (SUPERVISOR_SCRIPT, ADAPTER_SCRIPT):
        if not p.is_file() or p.is_symlink():
            raise RuntimeError(f"script missing/symlink: {p}")
        compile(p.read_text(encoding="utf-8"), str(p), "exec")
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
    prior = verify_prior_evidence()
    w34 = verify_w34_and_evidence(wt)
    api = inspect_source_api()
    preserved = build_preserved_pins()
    verified = {rel: verify_pin(COPY, rel, (spec["bytes"], spec["sha256"], spec["mode"]))
                for rel, spec in preserved.items()}
    return {"wt": wt, "git": git, "base": base, "hashes": hashes, "prior": prior,
            "w34": w34, "api": api, "preserved": preserved, "verified_pins": verified}


def _raw_names(base):
    return {"marker": f"raw-marker-{base}.json", "stdout": f"{base}.stdout.log",
            "stderr": f"{base}.stderr.log", "supervision": f"{base}-supervision.json",
            "failure": f"{base}-failure.json", "data": f"{base}-DATA.json",
            "real": f"{base}-REAL.json", "post": f"{base}-post.json"}


def _step_command():
    code = (
        "import runpy, sys\n"
        "sys.argv = ['weekly_validation_04_adapter', 'run-stage-validation', '--route', '2026-W34']\n"
        "runpy.run_path(%r, run_name='__main__')\n"
    ) % (str(ADAPTER_SCRIPT.resolve()),)
    return {"argv": ["python3", "-B", "-c", code], "code": code,
            "code_sha256": s256(code.encode()), "cwd": str(COPY),
            "env_template": ENV_TEMPLATE, "timeout_sec": SINGLE_TIMEOUT_SEC,
            "term_grace_sec": TERM_GRACE_SEC, "child_umask": "0o002"}


def build_step():
    cfg = W34
    forbidden = [cfg["validated_draft_checkpoint_rel"], cfg["preview_approval_rel"], cfg["guard_rel"],
                 cfg["old_failed_report_rel"], V02_REPORT_REL, V03_REPORT_REL]
    common_present = [
        cfg["state_rel"], cfg["profile_rel"], cfg["candidate_rel"], cfg["checkpoint_rel"],
        cfg["old_report_rel"], cfg["pre_tex_review_rel"], cfg["pre_tex_surface_rel"],
        cfg["receipt_rel"], cfg["architecture_rel"], cfg["approval_rel"], cfg["review_index_rel"],
        cfg["arch_review_rel"], cfg["arch_review_approval_rel"],
    ] + [spec["rel"] for spec in cfg["artifacts"].values()]
    report_fixed = {"schema_version": "2.0-rc1", "check_id": "CORE_STAGE_CONTRACT", "status": "PASS",
                    "issue_id": cfg["issue_id"], "from_state": "VALIDATED_DRAFT",
                    "to_state": "RELEASE_CANDIDATE", "implementation_commit_sha": HEAD}
    return {
        "key": "W34_STAGE_VALIDATION", "kind": "stage_validation", "action": "run-stage-validation",
        "route": cfg["issue_id"], "issue_id": cfg["issue_id"],
        "raw_files": _raw_names("W34-stage-validation-04"),
        "command": _step_command(),
        "stdout_spec": {
            "keys": ["status", "route", "issue_id", "report_recorded_at", "stage_child_begin_utc",
                     "stage_child_end_utc", "from_state", "to_state", "check_id", "implementation_commit_sha",
                     "artifact_names", "file_sha256", "guard_absent", "state_unchanged", "outputs"],
            "fixed": {"status": "W34_STAGE_VALIDATION_PASS", "route": "W34", "issue_id": cfg["issue_id"],
                      "from_state": "VALIDATED_DRAFT", "to_state": "RELEASE_CANDIDATE",
                      "check_id": "CORE_STAGE_CONTRACT", "implementation_commit_sha": HEAD,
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
        "required_absent_paths": [cfg["report_rel"], cfg["old_failed_report_rel"], V02_REPORT_REL, V03_REPORT_REL,
                                  cfg["validated_draft_checkpoint_rel"], cfg["preview_approval_rel"], cfg["guard_rel"]],
        "required_present_paths": common_present,
        "expected_count_delta": {"files": 1, "dirs": 0},
        "expected_effect": "One fresh W34 stage-validation report via unmodified CLI with actual execution UTC; no State/checkpoint/artifact write; guard absent; old failed report stays absent.",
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
                "forbid_recorded_at": [cfg["old_report_recorded_at"], cfg["sp_report_recorded_at"]],
            },
            "forbid_absent_after": forbidden,
        },
        "forbid_absent_after": forbidden,
    }


def build_plan():
    for p in (PLAN_PATH, DATA_PATH, RUN_DIR_PARENT / RUN_DIR_NAME, pathlib.Path(SCRATCH_PATH),
              INITIAL / "independent-confirmation.json", INITIAL / "refusals"):
        if os.path.lexists(p):
            raise RuntimeError(f"planning target already exists: {p}")
    env = verify_environment_full()
    code = _check_code_files()
    step = build_step()
    preserved = build_preserved_pins()
    prior_evidence_flat = {label: {"rel": rel, "bytes": pin[0], "mode": pin[2], "sha256": pin[1]}
                          for label, (rel, pin) in PRIOR_EVIDENCE.items()}
    plan = {
        "schema": PLAN_SCHEMA,
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": "PLAN_PREPARED_PENDING_INDEPENDENT_CONFIRMATION_AND_ROOT_DISPATCH",
        "operation": OPERATION, "scope": SCOPE,
        "paths": {
            "packet": str(PACKET), "weekly_validation_04": str(INITIAL), "candidate_work": str(COPY),
            "plan": str(PLAN_PATH.relative_to(WS)), "controller": str(PLANNER_SCRIPT.relative_to(WS)),
            "supervisor": str(SUPERVISOR_SCRIPT.relative_to(WS)), "adapter": str(ADAPTER_SCRIPT.relative_to(WS)),
            "prior_candidate_build": str(PACKET / "candidate-build"),
            "prior_failed_run": str(OLD_RUN),
            "weekly_02_supervisor": str(WEEKLY02.relative_to(WS)),
            "source_operation_supervisor": str(OLD_SUPERVISOR.relative_to(WS)),
            "source_operation_planner": str(OLD_PLANNER.relative_to(WS)),
        },
        "controller": {"path": str(PLANNER_SCRIPT.relative_to(WS)),
                       "bytes": PLANNER_SCRIPT.stat().st_size, "sha256": s256_file(PLANNER_SCRIPT)},
        "supervisor": {**code["supervisor"], "weekly_02_supervisor_source": code["weekly_02_supervisor_source"],
                       "pure_helper_source": code["source_operation_supervisor"],
                       "old_runner_execution": False, "single_child_timeout_sec": SINGLE_TIMEOUT_SEC,
                       "term_grace_sec": TERM_GRACE_SEC},
        "adapter": {**code["adapter"], "actions": ["run-stage-validation"], "routes": ["2026-W34"]},
        "baseline_worktree": BASE_WT, "baseline_git": BASE_GIT,
        "baseline_state_hashes": env["hashes"],
        "tool_epoch": {"head": HEAD, "head_file_rel": ".git/HEAD", "head_file_content": HEAD + "\n",
                       "shallow": SHALLOW},
        "independent_timeout_machine": env["prior"]["machine"],
        "prior_failed_run": env["prior"]["failed_run"],
        "final_resolution": {"rel": "notes/rephase-1-publication-candidate-20261227/astra-resolution.md",
                             "bytes": 5491, "sha256": "2c296648ef12363ae4b3fafbac1fceec15f29aed87a2c205e23be37d3c4ee3e8",
                             "mode": "0o664", "status": "FINAL_IMMUTABLE", "section": "§7"},
        "final_continuation": {"rel": "notes/rephase-1-publication-candidate-20261227/astra-continuation.md",
                               "bytes": 923, "sha256": "85426fea73c8deb4b7ed5d743f26b72522157dd7200a8ffe77bbf1f3880afb99",
                               "mode": "0o664", "status": "IMMUTABLE", "section": "§8"},
        "corrected_helper_source": env["api"]["corrected_helper_source"],
        "weekly_validation_02_nonlaunch": env["prior"]["weekly_validation_02_nonlaunch"],
        "weekly_validation_03_failed_before_child": env["prior"]["weekly_validation_03_failed_before_child"],
        "preserved_absent_paths": V02_NONLAUNCH_ABSENT_PATHS,
        "prior_failed_evidence": prior_evidence_flat,
        "candidate": {
            "rel": W34["candidate_rel"], "bytes": W34["candidate_pin"][0], "mode": W34["candidate_pin"][2],
            "sha256": W34["candidate_pin"][1], "internal_candidate_sha256": W34["candidate_self_sha256"],
            "issue_id": W34["issue_id"], "publication_profile": W34["publication_profile"],
            "page_count": W34["page_count"], "status": "READY_FOR_PUBLICATION_PREVIEW",
            "file_sha_distinct_from_self_digest": True,
        },
        "state": {
            "rel": W34["state_rel"], "bytes": W34["state_pin"][0], "mode": W34["state_pin"][2],
            "sha256": W34["state_pin"][1], "lifecycle_state": "VALIDATED_DRAFT",
            "next_action": "stage:publication-candidate", "terminal_reason": None,
            "history_length": 8, "guard_absent": True,
        },
        "fresh_report": {
            "rel": W34["report_rel"], "bytes": None, "mode": "0o664", "sha256": None,
            "never_previously_targeted": True,
            "old_failed_report_rel": W34["old_failed_report_rel"],
            "old_failed_report_absent": True,
            "reason": "Fresh path not used by prior candidate-build, weekly-validation-02 or weekly-validation-03 plan/data/evidence/code; old failed, -02 and -03 report targets remain absent.",
        },
        "preserved_pins": preserved,
        "source_api_and_cli": env["api"],
        "steps": [step],
        "step_order": ["W34_STAGE_VALIDATION"],
        "execution_contract": {
            "order": ["W34_STAGE_VALIDATION"],
            "per_step_sequence": ["DATA check against exact previous verified post", "exclusive marker",
                                  "REAL preflight against same exact previous post",
                                  "child python3 -B -c cwd exact candidate",
                                  "full inventory post delta/DB/stdout/output-json check",
                                  "record exact next post"],
            "child_form": "python3 -B -c <code>; cwd exactly candidate-work; no shell; adapter via runpy",
            "independent_timeouts": {"per_child_timeout_sec": SINGLE_TIMEOUT_SEC,
                                     "term_grace_sec": TERM_GRACE_SEC, "child_umask": "0o002"},
            "low_priority_nice": 10, "inherited_rlimit_as_bytes": 4 * 1024 ** 3,
            "no_concurrent_heavy_work": True, "serial": True, "owned_child_process_group": True,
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
            "fresh_report_path_only": True,
            "prior_failed_run_closed_not_replayed": True,
            "precondition_checks_correction": "only new corrected_precondition_checks.py overrides precondition_checks at runtime; exact 3600s for W34_STAGE_VALIDATION only, 1200s for all other steps; all other checks byte-preserved; old helper untouched",
        },
        "run_paths": {"run_dir_parent": str(RUN_DIR_PARENT), "run_dir_prefix": "run-",
                      "expected_run_dir_name": RUN_DIR_NAME, "scratch_path": SCRATCH_PATH, "fresh_only": True},
        "marker_and_raw": {
            "exclusive_markers": [step["raw_files"]["marker"]],
            "raw_files": [step["raw_files"]],
            "refusals": "notes/rephase-1-publication-candidate-20261227/weekly-validation-04/refusals/refusal-<stage>-<stamp>.json",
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
        "boundary": "Prepared only; one fresh W34 stage-validation child with 3600s deadline; no project execution/import, adapter/CLI/writer, marker/child, network, Git command or cleanup. Prior candidate-build run/marker/failure, weekly-validation-02 nonlaunch account and weekly-validation-03 failed-before-child account preserved. Pending independent confirmation and root dispatch.",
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
        "single_child_timeout_sec": SINGLE_TIMEOUT_SEC, "term_grace_sec": TERM_GRACE_SEC,
        "baseline_worktree_inventory_sha256": BASE_WT["inventory_sha256"],
        "baseline_git_inventory_sha256": BASE_GIT["inventory_sha256"],
        "fresh_report_rel": W34["report_rel"],
    }


def _supervisor_self_check():
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    sc = pathlib.Path(f"/tmp/opencode/publication-candidate-weekly-validation-04-data-{stamp}")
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
        "spec=importlib.util.spec_from_file_location('weekly_validation_supervisor_selfcheck',sys.argv[1])\n"
        "mod=importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(mod)\n"
        "print(json.dumps(mod.verify_own_config(),sort_keys=True))\n"
    )
    cmd = ["python3", "-B", "-c", code, str(SUPERVISOR_SCRIPT)]
    proc = subprocess.run(cmd, cwd=str(sc), env=env, capture_output=True, text=True, timeout=60, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"supervisor self-check failed rc={proc.returncode} {proc.stderr[:500]!r}")
    res = json.loads(proc.stdout.strip())
    if (not res.get("v5_blocks_verified") or not res.get("old_runner_functions_absent")
            or res.get("single_child_timeout_sec") != SINGLE_TIMEOUT_SEC
            or res.get("term_grace_sec") != TERM_GRACE_SEC
            or res.get("corrected_precondition_checks_installed") is not True
            or res.get("corrected_helper_source", {}).get("sha256") != CORRECTED_HELPER_PIN[1]):
        raise RuntimeError(f"supervisor self-check invalid: {res}")
    if any(os.listdir(sc / d) for d in ("iso-home", "iso-tmp", "iso-xdg")):
        raise RuntimeError("self-check isolated dirs not empty")
    if any(p.name == "__pycache__" or p.suffix == ".pyc" for p in CODE_DIR.rglob("*")):
        raise RuntimeError("self-check wrote bytecode in code dir")
    return {
        "method": "isolated python3 -B importlib load of weekly_validation_supervisor.py + verify_own_config(); no project import/writer/marker/child",
        "command": cmd, "cwd": str(sc), "returncode": proc.returncode,
        "stdout_bytes": len(proc.stdout.encode()), "stdout_sha256": s256(proc.stdout.encode()),
        "stderr_bytes": len(proc.stderr.encode()), "result": res, "passed": True,
    }


def _runtime_guard_checks(plan_path):
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    sc = pathlib.Path(f"/tmp/opencode/publication-candidate-weekly-validation-04-guard-{stamp}")
    if os.path.lexists(sc):
        raise RuntimeError(f"preflight guard scratch exists: {sc}")
    os.makedirs(sc)
    for d in ("iso-home", "iso-tmp", "iso-xdg"):
        os.mkdir(sc / d)
    env = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
           "HOME": str(sc / "iso-home"), "TMPDIR": str(sc / "iso-tmp"),
           "XDG_CONFIG_HOME": str(sc / "iso-xdg"), "LANG": "C", "LC_ALL": "C",
           "PYTHONDONTWRITEBYTECODE": "1"}
    code = (
        "import importlib.util,json,sys\n"
        "spec=importlib.util.spec_from_file_location('weekly_validation_04_guard_check',sys.argv[1])\n"
        "mod=importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(mod)\n"
        "print(json.dumps(mod.preparation_guard_checks(sys.argv[2]),sort_keys=True))\n"
    )
    cmd = ["python3", "-B", "-c", code, str(SUPERVISOR_SCRIPT), str(plan_path)]
    proc = subprocess.run(cmd, cwd=str(sc), env=env, capture_output=True, text=True, timeout=300, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"runtime guard check failed rc={proc.returncode} {proc.stderr[:500]!r}")
    res = json.loads(proc.stdout.strip())
    if (res.get("data_check_status") != "DATA_PASS"
            or res.get("corrected_precondition_used_by_data_and_real") is not True
            or res.get("marker_created") is not False or res.get("child_launched") is not False
            or res.get("copy_unchanged") is not True or res.get("run_dir_absent") is not True
            or res.get("real_preflight_correct_step_after_precondition_error") != "exclusive marker missing at real preflight"):
        raise RuntimeError(f"runtime guard check result invalid: {res}")
    if [x.get("timeout_sec") for x in res.get("wrong_deadline_checks", [])] != [1200, 3601]:
        raise RuntimeError("runtime guard wrong deadline cases mismatch")
    if any(x.get("data_check_error") != "step timeout/umask mismatch"
           or x.get("real_preflight_error") != "step timeout/umask mismatch"
           for x in res.get("wrong_deadline_checks", [])):
        raise RuntimeError("runtime guard wrong deadline error mismatch")
    if any(os.listdir(sc / d) for d in ("iso-home", "iso-tmp", "iso-xdg")):
        raise RuntimeError("guard check isolated dirs not empty")
    if any(p.name == "__pycache__" or p.suffix == ".pyc" for p in CODE_DIR.rglob("*")):
        raise RuntimeError("guard check wrote bytecode in code dir")
    return {
        "method": "isolated python3 -B subprocess loads weekly_validation_supervisor.py and calls preparation_guard_checks(plan.json) with same runtime H.data_check/H.real_preflight",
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
    if (plan.get("confirmation", {}).get("status") != "PENDING"
            or plan.get("confirmation", {}).get("required_before_execute") is not True):
        raise RuntimeError("plan confirmation status mismatch")
    if not (plan.get("marker_and_raw", {}).get("retry_allowed") is False
            and plan.get("marker_and_raw", {}).get("cleanup_allowed") is False
            and plan.get("marker_and_raw", {}).get("partials_preserved") is True):
        raise RuntimeError("plan retry/cleanup boundary mismatch")
    env = verify_environment_full()
    code = _check_code_files()
    if code["adapter"]["sha256"] != plan.get("adapter", {}).get("sha256"):
        raise RuntimeError("adapter code pin mismatch")
    for key, expected in (("independent_timeout_machine", env["prior"]["machine"]),
                          ("prior_failed_run", env["prior"]["failed_run"]),
                          ("weekly_validation_02_nonlaunch", env["prior"]["weekly_validation_02_nonlaunch"]),
                          ("weekly_validation_03_failed_before_child", env["prior"]["weekly_validation_03_failed_before_child"]),
                          ("corrected_helper_source", env["api"]["corrected_helper_source"]),
                          ("prior_failed_evidence", {label: {"rel": rel, "bytes": pin[0], "mode": pin[2], "sha256": pin[1]}
                                                     for label, (rel, pin) in PRIOR_EVIDENCE.items()}),
                          ("source_api_and_cli", env["api"]),
                          ("preserved_pins", env["preserved"]),
                          ("baseline_state_hashes", env["hashes"])):
        if plan.get(key) != expected:
            raise RuntimeError(f"plan {key} differs from verified DATA state")
    if plan.get("tool_epoch") != {"head": HEAD, "head_file_rel": ".git/HEAD",
                                  "head_file_content": HEAD + "\n", "shallow": SHALLOW}:
        raise RuntimeError("plan tool_epoch mismatch")
    if plan.get("final_resolution") != {"rel": "notes/rephase-1-publication-candidate-20261227/astra-resolution.md",
                                        "bytes": 5491, "sha256": "2c296648ef12363ae4b3fafbac1fceec15f29aed87a2c205e23be37d3c4ee3e8",
                                        "mode": "0o664", "status": "FINAL_IMMUTABLE", "section": "§7"}:
        raise RuntimeError("plan final_resolution mismatch")
    if plan.get("final_continuation") != {"rel": "notes/rephase-1-publication-candidate-20261227/astra-continuation.md",
                                          "bytes": 923, "sha256": "85426fea73c8deb4b7ed5d743f26b72522157dd7200a8ffe77bbf1f3880afb99",
                                          "mode": "0o664", "status": "IMMUTABLE", "section": "§8"}:
        raise RuntimeError("plan final_continuation mismatch")
    if plan.get("preserved_absent_paths") != V02_NONLAUNCH_ABSENT_PATHS:
        raise RuntimeError("plan preserved_absent_paths mismatch")
    for p in V02_NONLAUNCH_ABSENT_PATHS:
        path = pathlib.Path(p) if pathlib.Path(p).is_absolute() else WS / p
        if os.path.lexists(path):
            raise RuntimeError(f"weekly-validation-02 nonlaunch path present at DATA preflight: {p}")
    steps = plan.get("steps", [])
    if len(steps) != 1 or steps[0].get("key") != "W34_STAGE_VALIDATION" or plan.get("step_order") != ["W34_STAGE_VALIDATION"]:
        raise RuntimeError("plan single step mismatch")
    s = steps[0]
    cmd = s["command"]
    code_text = cmd["code"]
    if (cmd.get("argv") != ["python3", "-B", "-c", code_text] or cmd.get("cwd") != str(COPY)
            or cmd.get("code_sha256") != s256(code_text.encode())
            or cmd.get("timeout_sec") != SINGLE_TIMEOUT_SEC
            or cmd.get("term_grace_sec") != TERM_GRACE_SEC
            or cmd.get("child_umask") != "0o002"
            or cmd.get("env_template") != ENV_TEMPLATE):
        raise RuntimeError("step command/timeout/env mismatch")
    compile(code_text, "<plan-W34_STAGE_VALIDATION>", "exec")
    if [r["rel"] for r in s["expected_new_files"]] != [W34["report_rel"]] or s["expected_new_dirs"] != []:
        raise RuntimeError("step expected new files mismatch")
    if s["expected_count_delta"] != {"files": 1, "dirs": 0}:
        raise RuntimeError("step count delta mismatch")
    for p in s["required_absent_paths"]:
        if os.path.lexists(COPY / p):
            raise RuntimeError(f"required-absent path present: {p}")
    for p in s["required_present_paths"]:
        if p not in env["wt"]["files"] or not (COPY / p).is_file() or (COPY / p).is_symlink():
            raise RuntimeError(f"required-present path missing/alias: {p}")
    if plan.get("fresh_report", {}).get("rel") != W34["report_rel"] \
            or plan.get("fresh_report", {}).get("never_previously_targeted") is not True \
            or plan.get("fresh_report", {}).get("old_failed_report_absent") is not True:
        raise RuntimeError("fresh report plan fields mismatch")
    if set(s["output_json_check"]["forbid_absent_after"]) != {
            W34["validated_draft_checkpoint_rel"], W34["preview_approval_rel"], W34["guard_rel"],
            W34["old_failed_report_rel"], V02_REPORT_REL, V03_REPORT_REL}:
        raise RuntimeError("step guard absence set mismatch")
    esc = _supervisor_self_check()
    guard = _runtime_guard_checks(PLAN_PATH)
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
        "single_child_timeout_sec": SINGLE_TIMEOUT_SEC, "term_grace_sec": TERM_GRACE_SEC,
        "baseline_worktree": BASE_WT, "baseline_git": BASE_GIT,
        "baseline_checks": env["base"]["checks"],
        "baseline_state_hashes": env["hashes"],
        "independent_timeout_machine": env["prior"]["machine"],
        "prior_failed_run": env["prior"]["failed_run"],
        "final_resolution": plan["final_resolution"],
        "final_continuation": plan["final_continuation"],
        "corrected_helper_source": env["api"]["corrected_helper_source"],
        "weekly_validation_02_nonlaunch": env["prior"]["weekly_validation_02_nonlaunch"],
        "weekly_validation_03_failed_before_child": env["prior"]["weekly_validation_03_failed_before_child"],
        "prior_failed_evidence": plan["prior_failed_evidence"],
        "candidate": plan["candidate"], "state": plan["state"], "fresh_report": plan["fresh_report"],
        "preserved_pins": env["verified_pins"],
        "source_api_and_cli": env["api"],
        "executor_self_check": esc,
        "runtime_data_real_guard_checks": guard,
        "step_summaries": [{
            "key": s["key"], "kind": s["kind"], "action": s["action"], "route": s["route"],
            "expected_new_files": [W34["report_rel"]], "expected_new_dirs": [],
            "allowed_existing_dir_metadata_change": s["allowed_existing_dir_metadata_change"],
            "stdout_spec_keys": s["stdout_spec"]["keys"],
            "output_json_check_keys": sorted(s["output_json_check"]),
            "command": {"cwd": cmd["cwd"], "code_sha256": cmd["code_sha256"],
                        "timeout_sec": SINGLE_TIMEOUT_SEC, "term_grace_sec": TERM_GRACE_SEC,
                        "child_umask": "0o002"},
        }],
        "data_real_chain": "One W34_STAGE_VALIDATION step; runtime DATA and REAL preflight must equal exact previous verified post; initial post is verified W34 candidate post.",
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
        "boundary": "DATA preflight only; no project import/execution, marker, child, writer or confirmation; fresh W34-only plan pending independent confirmation and root dispatch; prior candidate-build logs, weekly-validation-02 nonlaunch account and weekly-validation-03 failed-before-child account preserved.",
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
        "adapter_sha256": out["adapter_sha256"], "executor_self_check_passed": esc["passed"],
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
