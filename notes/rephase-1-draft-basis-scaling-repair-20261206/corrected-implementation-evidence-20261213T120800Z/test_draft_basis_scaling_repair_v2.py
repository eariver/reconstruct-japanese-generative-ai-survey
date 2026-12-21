from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from scripts import survey_architecture_v2 as architecture
from scripts import survey_completeness_v2 as completeness
from scripts import survey_discovery_v2 as discovery
from scripts import survey_drafting_v2 as drafting
from scripts import survey_drafting_v2_base as drafting_base
from scripts import survey_evidence_v2 as evidence
from scripts import survey_production_v2 as core
from scripts import survey_review_attention_v2 as review_attention
from scripts import survey_screening_v2 as screening
from tests import test_survey_evidence_v2 as evidence_tests


def _sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _git_env(identity: str) -> dict:
    for _v in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR"):
        if os.environ.get(_v):
            raise AssertionError(f"unsafe inherited Git root override: {_v}")
    user = f"Synthetic {identity}-{os.getpid()}"
    email = f"{identity}-{os.getpid()}@example.invalid"
    return {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": user, "GIT_AUTHOR_EMAIL": email,
            "GIT_COMMITTER_NAME": user, "GIT_COMMITTER_EMAIL": email,
            "PYTHONDONTWRITEBYTECODE": "1", "GIT_NO_LAZY_FETCH": "1"}


class DraftBasisScalingRepairTests(unittest.TestCase):
    """Bounded Draft basis correctness + invocation-local reuse (small genuine fixtures).

    Synthetic fixtures labelled test data, never real Human approval.
    Real validators active (no PASS stubs). Fixture DBs independent
    (process-scoped OpenCode Test Operator identity, normal hooks, no
    empty/amend/bypass). Asserts intended seams fire (refusal messages),
    not hash-only mirror. No monkeypatch of Discovery authority.
    """

    def _record(self, issue_id, discovery_id, origin, source, *, parent_refs=None, obligation_ids=None, research_pass=0):
        return {
            "schema_version": "2.0-rc1",
            "issue_id": issue_id,
            "discovery_id": discovery_id,
            "provenance": {
                "origin": origin,
                "research_pass": research_pass,
                "parent_refs": parent_refs or [],
                "obligation_ids": obligation_ids or [],
                "reason": f"fixture provenance for {discovery_id}",
            },
            "source": copy.deepcopy(source),
        }

    def _real_discovery_acceptance(self, root: Path, cfg: dict, profile_path: Path, root_path: Path, issue_id: str, discovery_ids: list[str], research_profile: str) -> Path:
        from scripts import survey_discovery_v2 as discovery_mod
        from scripts import survey_x_intake_v2 as x_mod
        profile = core.load_json(profile_path)
        source_root = root / profile["paths"]["source_root"]
        raw_path = root / "raw/source.json"
        if not raw_path.is_file():
            raw_path.parent.mkdir(parents=True, exist_ok=True)
            raw_path.write_bytes(b'{"fixture":"shared raw"}\n')
        spec_path = source_root / "external" / "x" / "spec.json"
        spec_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path = source_root / "external" / "x" / "x-source-intake-v2.json"
        if research_profile == "WEEKLY":
            if not spec_path.is_file():
                core.write_json(spec_path, {
                    "decision": "REQUIRED",
                    "rationale": "WEEKLY profile requires Grok/X Source Intake (synthetic fixture run)",
                    "series_context": None,
                    "runs": [{
                        "run_id": "run-001",
                        "purpose": "Synthetic fixture X observation",
                        "research_questions": ["What is the synthetic target finding?"],
                        "coverage_focus": ["synthetic target"],
                        "time_scope": "2026-08-22",
                        "expected_result_filename": "result-001.md",
                    }],
                })
            if not manifest_path.is_file():
                x_mod.build_manifest(root, cfg, profile_path, core.load_json(spec_path), manifest_path)
            manifest_doc = core.load_json(manifest_path)
            if manifest_doc.get("status") != "COMPLETE":
                grok_raw = source_root / "external" / "x" / "run-001" / "result-001-raw.json"
                grok_raw.parent.mkdir(parents=True, exist_ok=True)
                if not grok_raw.is_file():
                    grok_raw.write_bytes(raw_path.read_bytes())
                x_mod.record_result(
                    root, cfg, manifest_path, "run-001", raw_path,
                    "result-001.md", "2026-08-22T02:00:00+09:00",
                    "2026-08-22T02:05:00+09:00", "SUCCESS",
                    "DISCOVERY_RECORDED", discovery_ids,
                    "Synthetic fixture Grok observation binds raw bytes")
        else:
            if not spec_path.is_file():
                core.write_json(spec_path, {
                    "decision": "NOT_REQUIRED",
                    "rationale": "thematic fixture does not require X intake",
                    "series_context": None,
                    "runs": [],
                })
            if not manifest_path.is_file():
                x_mod.build_manifest(root, cfg, profile_path, core.load_json(spec_path), manifest_path)
        acceptance_path = source_root / "discovery" / "discovery-accepted-v2.json"
        acceptance_path.parent.mkdir(parents=True, exist_ok=True)
        if not acceptance_path.is_file():
            discovery_mod.build_acceptance(root, root_path, manifest_path, issue_id, acceptance_path)
        discovery_mod.validate_acceptance(root, acceptance_path)
        return acceptance_path

    def _screening_results(self, root: Path, package_path: Path, decisions: dict[str, str]) -> Path:
        package = core.load_json(package_path)
        results_dir = package_path.parent / "results"
        results_dir.mkdir(parents=True, exist_ok=True)
        for batch in package["input"]["batches"]:
            rows = screening.read_jsonl(package_path.parent / batch["path"])
            core.write_json(
                results_dir / f"{batch['batch_id']}.json",
                {
                    "schema_version": "2.0-rc1",
                    "issue_id": package["issue_id"],
                    "batch_id": batch["batch_id"],
                    "basis": screening.expected_result_basis(root, package_path, package, batch),
                    "decisions": [
                        {
                            "discovery_id": row["discovery_id"],
                            "decision": decisions[row["discovery_id"]],
                            "reason": "explicit test disposition",
                            "scope_tags": ["fixture"],
                            "duplicate_group": None,
                            "verification_targets": ["canonical source"],
                            "confidence": "high",
                        }
                        for row in rows
                    ],
                },
            )
        return results_dir

    def _genuine_derived_chain(self, research_profile: str) -> dict:
        helper = evidence_tests.SurveyEvidenceV2Tests(
            methodName="test_evidence_package_is_exact_and_preserves_task_bytes"
        )
        helper.setUp()
        self.addCleanup(helper.tearDown)
        temp, root, cfg = helper.sandbox()
        self.addCleanup(temp.cleanup)
        profile_path, state_path = helper.init_profile(root, cfg, research_profile)
        issue_id = core.load_json(state_path)["issue_id"]
        head = core.repository_commit_sha(root)
        raw = root / "raw/source.json"
        raw.parent.mkdir(parents=True, exist_ok=True)
        raw.write_text('{"fixture":"shared raw"}\n', encoding="utf-8")
        source_a = helper.source("https://example.invalid/root-a")
        source_b = helper.source("https://example.invalid/root-b")
        roots = [
            self._record(issue_id, "root-a", "BASE", source_a),
            self._record(issue_id, "root-b", "BASE", source_b),
        ]
        children = [
            self._record(issue_id, "child-1", "REFERENCE_EXPANSION", source_a, parent_refs=["root-a"], research_pass=1),
            self._record(issue_id, "child-2", "REFERENCE_EXPANSION", source_b, parent_refs=["root-b"], research_pass=1),
        ]
        root_path = root / "sources" / issue_id / "discovery" / "discovery.jsonl"
        derived_path = root / "sources" / issue_id / "screening" / "input" / "event-discovery.jsonl"
        screening.write_jsonl(root_path, roots)
        screening.write_jsonl(derived_path, children)
        # Genuine Discovery acceptance (no mock): real X manifest + real validator.
        self._real_discovery_acceptance(root, cfg, profile_path, root_path, issue_id, ["root-a", "root-b"], research_profile)
        package_path = screening.prepare_package(
            root, state_path, derived_path,
            root / "sources" / issue_id / "screening" / "v2" / "package",
            head,
        )
        results_dir = self._screening_results(root, package_path, {"child-1": "KEEP", "child-2": "KEEP"})
        screening_acceptance = screening.accept_results(
            root, package_path, results_dir,
            root / "sources" / issue_id / "screening" / "v2" / "runs",
            head,
        )
        resolved = screening.resolve_effective_discovery_basis(root, package_path, head)
        self.assertEqual(resolved["mode"], "DERIVED_EXPANSION")
        _, evidence_acceptance = helper.make_evidence(root, state_path, derived_path, screening_acceptance)
        import shutil
        ev_acc_doc = core.load_json(evidence_acceptance)
        accepted_dir = profile_path.parent / "evidence" / "v2" / "accepted" / ev_acc_doc["result_set_sha256"]
        accepted_dir.parent.mkdir(parents=True, exist_ok=True)
        if not accepted_dir.exists():
            shutil.copytree(evidence_acceptance.parent, accepted_dir)
        views_acceptance = helper.make_views(root, profile_path, evidence_acceptance)
        ledger = evidence.build_materiality_ledger(
            root, profile_path, derived_path, screening_acceptance,
            evidence_acceptance, views_acceptance, head,
        )
        ledger_path = root / "sources" / issue_id / "materiality-ledger.json"
        evidence.write_materiality_ledger(ledger_path, ledger)
        profile = core.load_json(profile_path)
        evidence_rows = core.load_json(evidence_acceptance)["results"]
        obligations = [
            {
                "obligation_id": initial["obligation_id"],
                "dimension": initial["dimension"],
                "description": initial["description"],
                "status": "SATISFIED",
                "discovery_ids": ["child-1", "child-2"],
                "evidence_task_ids": [row["evidence_task_id"] for row in evidence_rows],
                "rationale": "fixture evidence satisfies the Profile initial obligation",
            }
            for initial in profile["research_scope"]["initial_obligations"]
        ]
        completeness_result = {
            "schema_version": "2.0-rc1",
            "issue_id": issue_id,
            "research_profile": research_profile,
            "basis": {
                "production_profile_sha256": core.sha256_file(profile_path),
                "materiality_ledger_sha256": core.sha256_file(ledger_path),
            },
            "overall_status": "READY",
            "obligations": obligations,
            "residual_limitations": [],
            "closure": (
                {
                    "expansion_passes": 1,
                    "final_pass_new_sources": 2,
                    "final_pass_new_material_obligations": 0,
                    "final_pass_new_material_obligations_open": 0,
                    "targeted_gap_fill_completed": True,
                    "open_material_obligations": 0,
                    "limitations": [],
                    "status": "COMPLETE",
                }
                if research_profile == "THEMATIC" else None
            ),
        }
        self.assertEqual(
            completeness.validate_profile_completeness(
                completeness_result, root, profile_path, derived_path,
                screening_acceptance, evidence_acceptance, views_acceptance,
                ledger_path, head,
            ), [],
        )
        completeness_path = root / "sources" / issue_id / "profile-completeness.json"
        core.write_json(completeness_path, completeness_result)
        matrix = architecture.derive_candidate_matrix(
            root, profile_path, derived_path, screening_acceptance,
            evidence_acceptance, views_acceptance, ledger_path,
            completeness_path, head,
        )
        matrix_path = root / "sources" / issue_id / "candidate-matrix-v2.json"
        architecture.write_candidate_matrix(matrix_path, matrix)
        return {
            "root": root, "cfg": cfg, "head": head,
            "profile_path": profile_path, "state_path": state_path,
            "issue_id": issue_id, "root_path": root_path, "derived_path": derived_path,
            "screening": screening_acceptance, "evidence": evidence_acceptance,
            "views": views_acceptance, "ledger_path": ledger_path,
            "completeness_path": completeness_path, "matrix_path": matrix_path,
            "matrix": matrix, "research_profile": research_profile,
        }

    def _genuine_direct_chain(self, research_profile: str) -> dict:
        helper = evidence_tests.SurveyEvidenceV2Tests(
            methodName="test_evidence_package_is_exact_and_preserves_task_bytes"
        )
        helper.setUp()
        self.addCleanup(helper.tearDown)
        temp, root, cfg = helper.sandbox()
        self.addCleanup(temp.cleanup)
        profile_path, state_path = helper.init_profile(root, cfg, research_profile)
        issue_id = core.load_json(state_path)["issue_id"]
        head = core.repository_commit_sha(root)
        raw = root / "raw/source.json"
        raw.parent.mkdir(parents=True, exist_ok=True)
        raw.write_text('{"fixture":"shared raw direct"}\n', encoding="utf-8")
        source_a = helper.source("https://example.invalid/direct-a")
        source_b = helper.source("https://example.invalid/direct-b")
        recs = [
            self._record(issue_id, "direct-a", "BASE", source_a),
            self._record(issue_id, "direct-b", "BASE", source_b),
        ]
        direct_path = root / "sources" / issue_id / "screening" / "input" / "event-discovery.jsonl"
        direct_path.parent.mkdir(parents=True, exist_ok=True)
        screening.write_jsonl(direct_path, recs)
        # For DIRECT, root_path == derived_path (same file). Genuine acceptance on same file.
        root_path = direct_path
        self._real_discovery_acceptance(root, cfg, profile_path, root_path, issue_id, ["direct-a", "direct-b"], research_profile)
        package_path = screening.prepare_package(
            root, state_path, direct_path,
            root / "sources" / issue_id / "screening" / "v2" / "package",
            head,
        )
        results_dir = self._screening_results(root, package_path, {"direct-a": "KEEP", "direct-b": "KEEP"})
        screening_acceptance = screening.accept_results(
            root, package_path, results_dir,
            root / "sources" / issue_id / "screening" / "v2" / "runs",
            head,
        )
        resolved = screening.resolve_effective_discovery_basis(root, package_path, head)
        self.assertEqual(resolved["mode"], "DIRECT")
        _, evidence_acceptance = helper.make_evidence(root, state_path, direct_path, screening_acceptance)
        import shutil
        ev_acc_doc = core.load_json(evidence_acceptance)
        accepted_dir = profile_path.parent / "evidence" / "v2" / "accepted" / ev_acc_doc["result_set_sha256"]
        accepted_dir.parent.mkdir(parents=True, exist_ok=True)
        if not accepted_dir.exists():
            shutil.copytree(evidence_acceptance.parent, accepted_dir)
        views_acceptance = helper.make_views(root, profile_path, evidence_acceptance)
        ledger = evidence.build_materiality_ledger(
            root, profile_path, direct_path, screening_acceptance,
            evidence_acceptance, views_acceptance, head,
        )
        ledger_path = root / "sources" / issue_id / "materiality-ledger.json"
        evidence.write_materiality_ledger(ledger_path, ledger)
        profile = core.load_json(profile_path)
        evidence_rows = core.load_json(evidence_acceptance)["results"]
        obligations = [
            {
                "obligation_id": initial["obligation_id"],
                "dimension": initial["dimension"],
                "description": initial["description"],
                "status": "SATISFIED",
                "discovery_ids": ["direct-a", "direct-b"],
                "evidence_task_ids": [row["evidence_task_id"] for row in evidence_rows],
                "rationale": "fixture evidence satisfies the Profile initial obligation",
            }
            for initial in profile["research_scope"]["initial_obligations"]
        ]
        completeness_result = {
            "schema_version": "2.0-rc1",
            "issue_id": issue_id,
            "research_profile": research_profile,
            "basis": {
                "production_profile_sha256": core.sha256_file(profile_path),
                "materiality_ledger_sha256": core.sha256_file(ledger_path),
            },
            "overall_status": "READY",
            "obligations": obligations,
            "residual_limitations": [],
            "closure": (
                {
                    "expansion_passes": 1,
                    "final_pass_new_sources": 0,
                    "final_pass_new_material_obligations": 0,
                    "final_pass_new_material_obligations_open": 0,
                    "targeted_gap_fill_completed": True,
                    "open_material_obligations": 0,
                    "limitations": [],
                    "status": "COMPLETE",
                }
                if research_profile == "THEMATIC" else None
            ),
        }
        self.assertEqual(
            completeness.validate_profile_completeness(
                completeness_result, root, profile_path, direct_path,
                screening_acceptance, evidence_acceptance, views_acceptance,
                ledger_path, head,
            ), [],
        )
        completeness_path = root / "sources" / issue_id / "profile-completeness.json"
        core.write_json(completeness_path, completeness_result)
        matrix = architecture.derive_candidate_matrix(
            root, profile_path, direct_path, screening_acceptance,
            evidence_acceptance, views_acceptance, ledger_path,
            completeness_path, head,
        )
        matrix_path = root / "sources" / issue_id / "candidate-matrix-v2.json"
        architecture.write_candidate_matrix(matrix_path, matrix)
        return {
            "root": root, "cfg": cfg, "head": head,
            "profile_path": profile_path, "state_path": state_path,
            "issue_id": issue_id, "root_path": root_path, "derived_path": direct_path,
            "screening": screening_acceptance, "evidence": evidence_acceptance,
            "views": views_acceptance, "ledger_path": ledger_path,
            "completeness_path": completeness_path, "matrix_path": matrix_path,
            "matrix": matrix, "research_profile": research_profile,
        }

    def _selection_for(self, chain: dict) -> dict:
        profile = core.load_json(chain["profile_path"])
        rows = sorted(chain["matrix"]["rows"], key=lambda r: r["candidate_id"])
        usages = ["PRIMARY", "SUPPORTING"]
        assignments = [
            {
                "candidate_id": row["candidate_id"],
                "disposition": "SELECTED",
                "rationale": "explicit editorial disposition for fixture",
                "architecture_usage": usages[i % len(usages)],
                "publication_role": f"{profile['publication_profile']}:FIXTURE_ROLE",
                "architecture_role": f"{profile['research_profile']}:FIXTURE_ROLE",
                "profile_extensions": {},
            }
            for i, row in enumerate(rows)
        ]
        return {
            "schema_version": "2.0-rc1",
            "issue_id": chain["matrix"]["issue_id"],
            "research_profile": chain["matrix"]["research_profile"],
            "publication_profile": profile["publication_profile"],
            "selection_version": "v0.1",
            "status": "ESTABLISHED",
            "basis": {
                "production_profile_sha256": core.sha256_file(chain["profile_path"]),
                "candidate_matrix_sha256": core.sha256_file(chain["matrix_path"]),
                "profile_completeness_sha256": core.sha256_file(chain["completeness_path"]),
                "materiality_ledger_sha256": core.sha256_file(chain["ledger_path"]),
            },
            "assignments": assignments,
            "summary": {
                "candidate_count": len(assignments),
                "disposition_counts": {"SELECTED": len(assignments)},
                "selected_count": len(assignments),
            },
        }

    def _architecture_for(self, chain: dict, selection_path: Path, research_profile: str, *, extra_packages: tuple[dict, ...] = ()) -> dict:
        selection = core.load_json(selection_path)
        usage = {r["candidate_id"]: r["architecture_usage"] for r in selection["assignments"]}
        primary = sorted(c for c, k in usage.items() if k == "PRIMARY")
        supporting = sorted(c for c, k in usage.items() if k == "SUPPORTING")
        profile = core.load_json(chain["profile_path"])
        boundaries = sorted({b for r in chain["matrix"]["rows"] for b in r["remaining_boundaries"]})
        return {
            "schema_version": "2.0-rc1",
            "issue_id": chain["matrix"]["issue_id"],
            "research_profile": research_profile,
            "publication_profile": profile["publication_profile"],
            "status": "PROPOSED",
            "basis": {
                "production_profile_sha256": core.sha256_file(chain["profile_path"]),
                "profile_completeness_sha256": core.sha256_file(chain["completeness_path"]),
                "materiality_ledger_sha256": core.sha256_file(chain["ledger_path"]),
                "candidate_matrix_sha256": core.sha256_file(chain["matrix_path"]),
                "candidate_selection_sha256": core.sha256_file(selection_path),
            },
            "editorial_thesis": "A bounded editorial thesis derived from selected evidence.",
            "architecture_goals": ["preserve evidence boundaries", "make compression auditable"],
            "page_plan": {"target_pages": 12, "max_pages": 24, "notes": "fixture-only planning"},
            "packages": [
                {
                    "package_id": "pkg-001",
                    "title": "Primary package",
                    "purpose": "Carry the selected candidates into drafting.",
                    "primary_candidate_ids": primary,
                    "supporting_candidate_ids": supporting,
                    "must_cover_requirements": ["subject identity"],
                    "boundaries": boundaries,
                    "drafting_order": 1,
                    "profile_extensions": (
                        {"lineage_package_role": "CORE"} if research_profile == "THEMATIC"
                        else {"weekly_package_role": "LATE_BREAKING"}
                    ),
                    "publication_extensions": (
                        {"longform_chapter_kind": "lineage"} if research_profile == "THEMATIC"
                        else {"magazine_package_kind": "late-breaking"}
                    ),
                },
                *extra_packages,
            ],
            "selected_exceptions": [],
            "profile_extensions": {},
            "publication_extensions": {},
            "human_review": {"reviewed_by": None, "reviewed_at": None, "review_reference": None},
        }

    def _authorized_chain(self, research_profile: str, *, extra_packages: tuple[dict, ...] = ()) -> dict:
        chain = self._genuine_derived_chain(research_profile)
        root = chain["root"]
        selection = self._selection_for(chain)
        selection_path = root / "selection-v2.json"
        core.write_json(selection_path, selection)
        plan = self._architecture_for(chain, selection_path, research_profile, extra_packages=extra_packages)
        architecture_path = root / "architecture-v2.json"
        core.write_json(architecture_path, plan)
        summary = architecture.build_architecture_review_summary(
            root, chain["profile_path"], chain["derived_path"], chain["screening"],
            chain["evidence"], chain["views"], chain["ledger_path"],
            chain["completeness_path"], chain["matrix_path"], selection_path,
            architecture_path, chain["head"],
        )
        self.assertEqual(summary["readiness"]["status"], "READY_FOR_ARCHITECTURE_REVIEW")
        summary_path = root / "architecture-review-summary-v2.json"
        core.write_json(summary_path, summary)
        attention_path = root / "architecture-review-attention-v2.json"
        review_attention.build_attention(root, chain["screening"], chain["ledger_path"], selection_path, attention_path)
        approval = {
            "schema_version": "2.0-rc1",
            "approval_id": f"approval:{chain['matrix']['issue_id']}:architecture",
            "issue_id": chain["matrix"]["issue_id"],
            "gate": "ARCHITECTURE_REVIEW",
            "decision": "APPROVED",
            "architecture_sha256": core.sha256_file(architecture_path),
            "architecture_review_summary_sha256": core.sha256_file(summary_path),
            "architecture_review_attention_sha256": core.sha256_file(attention_path),
            "reviewed_by": "human-reviewer",
            "reviewed_at": "2026-08-22T03:00:00+09:00",
            "review_reference": "human-gate-fixture",
        }
        approval_path = root / "architecture-approval-v2.json"
        core.write_json(approval_path, approval)
        chain.update({
            "selection_path": selection_path, "architecture_path": architecture_path,
            "review_summary_path": summary_path, "review_attention_path": attention_path,
            "approval_path": approval_path, "package_id": "pkg-001", "head": chain["head"],
        })
        return chain

    def _expectations(self, chain: dict) -> tuple[dict, list[dict], Path]:
        issue_id = chain["issue_id"]
        root_records = screening.read_jsonl(chain["root_path"])
        return (
            {"issue_id": issue_id, "research_profile": chain["research_profile"], "canonical_state_path": f"sources/{issue_id}/production-state.json"},
            root_records,
            chain["root_path"],
        )

    def _copy_prompts_before_result(self, chain: dict) -> None:
        import pathlib
        repo_src = Path(__file__).resolve().parents[1]
        for rel in [str(drafting.DRAFT_PROMPT), str(drafting.SYNTHESIS_PROMPT)]:
            src = repo_src / rel
            self.assertTrue(src.is_file(), f"prompt source missing: {src}")
            dst = chain["root"] / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(src.read_bytes())

    def _prearch_approved_chain(self, research_profile: str, tag: str) -> dict:
        from tests.test_prior_artifact_reader_repair_v2 import (
            _adopted_prearch_with_outputs,
            _advance_selection,
            _public_validate_and_advance_architecture,
            _public_validate_selection,
        )
        from scripts import survey_agent_control_v2 as agent_mod
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, research_profile, f"draftfix-{tag}-{research_profile.lower()}")
        cfg = chain["cfg"]
        report = _public_validate_selection(self, root, cfg, state_abs, source_root, f"draftfix-{tag}")
        _advance_selection(self, root, cfg, state_abs, source_root, report, f"draftfix-{tag}")
        _public_validate_and_advance_architecture(self, root, cfg, state_abs, source_root, f"draftfix-{tag}")
        state = core.load_json(state_abs)
        self.assertEqual(state.get("lifecycle_state"), "ARCHITECTURE_ESTABLISHED")
        self.assertEqual(agent_mod.validate_agent_state(root, cfg, state), [])
        # Explicit SYNTHETIC-labelled approval (test data, never real Human approval).
        updated = agent_mod.approve_architecture(
            root, cfg, state_abs,
            "SYNTHETIC_FIXTURE_REVIEWER-draft-basis-scaling",
            datetime(2026, 10, 28, 7, 0, 0, tzinfo=timezone.utc),
            "SYNTHETIC_FIXTURE_APPROVAL-draft-basis-scaling-test-data",
        )
        self.assertEqual(updated.get("human_gates", {}).get("architecture_review"), "approved")
        self.assertEqual(agent_mod.validate_agent_state(root, cfg, core.load_json(state_abs)), [])
        return {"helper_chain": chain, "state_abs": state_abs, "root": root, "source_root": source_root, "cfg": cfg}

    def _draft_input_for(self, root: Path, state_abs: Path, source_root: Path, research_profile: str, draft_version: str = "v0.1-test") -> tuple[Path, dict]:
        plan = core.load_json(source_root / "architecture-v2.json")
        matrix = core.load_json(source_root / "candidate-matrix-v2.json")
        state = core.load_json(state_abs)
        by_cand = {r["candidate_id"]: r for r in matrix.get("rows", [])}
        pkgs = []
        for row in sorted(plan["packages"], key=lambda r: (r["drafting_order"], r["package_id"])):
            pid = row["package_id"]
            cands = list(row.get("primary_candidate_ids", [])) + list(row.get("supporting_candidate_ids", []))
            deck_dids: list[str] = []
            for cid in cands:
                mrow = by_cand.get(cid)
                if isinstance(mrow, dict) and isinstance(mrow.get("discovery_ids"), list) and mrow["discovery_ids"]:
                    deck_dids = [str(mrow["discovery_ids"][0])]
                    break
            # Fallback: first matrix row discovery (should not happen for valid fixtures).
            if not deck_dids and matrix.get("rows"):
                first = matrix["rows"][0]
                if isinstance(first.get("discovery_ids"), list) and first["discovery_ids"]:
                    deck_dids = [str(first["discovery_ids"][0])]
            pkgs.append({
                "package_id": pid,
                "headline": f"SYNTHETIC test headline for {pid} ({research_profile})",
                "deck": f"SYNTHETIC test deck for {pid}.",
                "deck_discovery_ids": deck_dids,
                "blocks": [{
                    "block_id": f"{pid}-b1",
                    "block_type": "PARAGRAPH",
                    "text": f"SYNTHETIC test block for {pid}; reader-facing test data only.",
                    "ref_mode": "NONE",
                    "discovery_ids": [],
                }],
            })
        payload = {
            "schema_version": "2.0-rc1",
            "issue_id": state["issue_id"],
            "draft_version": draft_version,
            "runner": {"provider": "SYNTHETIC_FIXTURE_PROVIDER", "model": "SYNTHETIC_FIXTURE_MODEL", "invocation": "SYNTHETIC_FIXTURE_INVOCATION", "generated_at": "2026-10-28T07:00:00+00:00", "run_reference": None},
            "packages": pkgs,
            "synthesis": {
                "profile_payload": (
                    {"branch_transition_synthesis": "SYNTHETIC test synthesis",
                     "parallel_competing_relations": "SYNTHETIC test relations",
                     "unresolved_lineage_questions": "SYNTHETIC open questions",
                     "historical_attribution_boundaries": "SYNTHETIC boundaries"}
                    if research_profile == "THEMATIC" else
                    {"signals": "SYNTHETIC test signals",
                     "current_interpretation": "SYNTHETIC test interpretation",
                     "carry_over_summary": "SYNTHETIC carry-over"}
                ),
                "publication_payload": {},
            },
        }
        # Empty NONE refs are allowed (attribution NONE).
        input_path = source_root / f"draft-input-{research_profile.lower()}-synthetic.json"
        core.write_json(input_path, payload)
        return input_path, payload

    def test_pure_content_fix_derived_both_profiles(self) -> None:
        for profile in ("THEMATIC", "WEEKLY"):
            with self.subTest(profile=profile):
                chain = self._authorized_chain(profile)
                expectations, root_records, root_path = self._expectations(chain)
                basis = drafting_base._load_drafting_basis_content(
                    chain["root"], chain["profile_path"], chain["root_path"],
                    chain["screening"], chain["evidence"], chain["views"],
                    chain["ledger_path"], chain["completeness_path"],
                    chain["matrix_path"], chain["selection_path"],
                    chain["architecture_path"], chain["review_summary_path"],
                    chain["approval_path"], expectations, root_records, root_path,
                )
                self.assertIn("matrix", basis)
                self.assertIn("evidence", basis)
                self.assertTrue(chain["matrix_path"].is_file())

    def test_pure_content_direct_and_negatives(self) -> None:
        chain = self._genuine_direct_chain("THEMATIC")
        # Build minimal authorized chain for DIRECT content check via same helpers as DERIVED.
        selection = self._selection_for(chain)
        selection_path = chain["root"] / "selection-v2.json"
        core.write_json(selection_path, selection)
        plan = self._architecture_for(chain, selection_path, "THEMATIC")
        architecture_path = chain["root"] / "architecture-v2.json"
        core.write_json(architecture_path, plan)
        summary = architecture.build_architecture_review_summary(
            chain["root"], chain["profile_path"], chain["derived_path"], chain["screening"],
            chain["evidence"], chain["views"], chain["ledger_path"],
            chain["completeness_path"], chain["matrix_path"], selection_path,
            architecture_path, chain["head"],
        )
        summary_path = chain["root"] / "architecture-review-summary-v2.json"
        core.write_json(summary_path, summary)
        attention_path = chain["root"] / "architecture-review-attention-v2.json"
        review_attention.build_attention(chain["root"], chain["screening"], chain["ledger_path"], selection_path, attention_path)
        approval = {
            "schema_version": "2.0-rc1",
            "approval_id": f"approval:{chain['matrix']['issue_id']}:architecture",
            "issue_id": chain["matrix"]["issue_id"],
            "gate": "ARCHITECTURE_REVIEW",
            "decision": "APPROVED",
            "architecture_sha256": core.sha256_file(architecture_path),
            "architecture_review_summary_sha256": core.sha256_file(summary_path),
            "architecture_review_attention_sha256": core.sha256_file(attention_path),
            "reviewed_by": "human-reviewer",
            "reviewed_at": "2026-08-22T03:00:00+09:00",
            "review_reference": "human-gate-fixture",
        }
        approval_path = chain["root"] / "architecture-approval-v2.json"
        core.write_json(approval_path, approval)
        chain.update({"selection_path": selection_path, "architecture_path": architecture_path, "review_summary_path": summary_path, "approval_path": approval_path})
        expectations, root_records, root_path = self._expectations(chain)
        # DIRECT R==E must pass without mocks (root_path == derived_path).
        self.assertEqual(chain["root_path"], chain["derived_path"])
        basis = drafting_base._load_drafting_basis_content(
            chain["root"], chain["profile_path"], chain["derived_path"],
            chain["screening"], chain["evidence"], chain["views"],
            chain["ledger_path"], chain["completeness_path"],
            chain["matrix_path"], chain["selection_path"],
            chain["architecture_path"], chain["review_summary_path"],
            chain["approval_path"], expectations, root_records, root_path,
        )
        self.assertIn("matrix", basis)
        # Wrong R refuses with intended seam.
        with self.assertRaisesRegex(ValueError, "does not match validated Screening"):
            drafting_base._load_drafting_basis_content(
                chain["root"], chain["profile_path"], chain["root"] / "sources" / chain["issue_id"] / "discovery" / "unrelated.jsonl",
                chain["screening"], chain["evidence"], chain["views"],
                chain["ledger_path"], chain["completeness_path"],
                chain["matrix_path"], chain["selection_path"],
                chain["architecture_path"], chain["review_summary_path"],
                chain["approval_path"], expectations, root_records, root_path,
            )

    def test_shared_pure_helpers_direct_and_cross(self) -> None:
        for profile in ("THEMATIC", "WEEKLY"):
            with self.subTest(profile=profile):
                synth = {
                    "package_id": "pkg-002", "title": "Synthesis", "purpose": "Synth",
                    "primary_candidate_ids": [], "supporting_candidate_ids": [],
                    "must_cover_requirements": [], "boundaries": [],
                    "drafting_order": 2,
                    "profile_extensions": {}, "publication_extensions": {},
                }
                chain = self._authorized_chain(profile, extra_packages=(synth,))
                expectations, root_records, root_path = self._expectations(chain)
                basis = drafting_base._load_drafting_basis_content(
                    chain["root"], chain["profile_path"], chain["root_path"],
                    chain["screening"], chain["evidence"], chain["views"],
                    chain["ledger_path"], chain["completeness_path"],
                    chain["matrix_path"], chain["selection_path"],
                    chain["architecture_path"], chain["review_summary_path"],
                    chain["approval_path"], expectations, root_records, root_path,
                )
                matrix = basis["matrix"]
                ev_acc = basis["evidence"]
                plan = basis["architecture"]
                pkg_row = [r for r in plan["packages"] if r["package_id"] == "pkg-001"][0]
                inputs = drafting_base._build_evidence_inputs_direct(matrix, ev_acc, pkg_row, chain["evidence"])
                self.assertEqual(len(inputs), 2)
                from scripts import survey_drafting_v2 as drafting_mod
                ref_ids = drafting_mod._cross_package_reference_ids(plan, [r for r in plan["packages"] if r["package_id"] == "pkg-002"][0])
                self.assertEqual(len(ref_ids), 2)
                xinputs = drafting_base._build_evidence_inputs_cross(matrix, ev_acc, ref_ids, chain["evidence"])
                self.assertTrue(all(i["architecture_usage"] == "SUPPORTING" for i in xinputs))
                env = drafting_base._build_package_envelope(
                    basis["profile"], matrix, plan, ev_acc, pkg_row, "pkg-001",
                    chain["profile_path"], chain["architecture_path"], chain["review_summary_path"],
                    chain["approval_path"], chain["matrix_path"], chain["selection_path"],
                    chain["evidence"], inputs,
                )
                self.assertEqual(env["package_id"], "pkg-001")
                self.assertEqual(len(env["evidence_inputs"]), 2)
                # Byte/basis equality vs public derive on identical small chain (no mirror).
                pub = drafting.derive_draft_package(
                    chain["root"], chain["profile_path"], chain["root_path"],
                    chain["screening"], chain["evidence"], chain["views"],
                    chain["ledger_path"], chain["completeness_path"],
                    chain["matrix_path"], chain["selection_path"],
                    chain["architecture_path"], chain["review_summary_path"],
                    chain["approval_path"], "pkg-001", chain["head"],
                )
                self.assertEqual(env["basis"], pub["basis"])
                self.assertEqual(env["evidence_inputs"], pub["evidence_inputs"])

    def test_owned_phase_capture_and_build_once(self) -> None:
        from scripts import run_drafting_synthesis_v2_interactive as runner
        from scripts import survey_research_authority_v2 as low
        for profile in ("WEEKLY", "THEMATIC"):
            with self.subTest(profile=profile):
                ctx = self._prearch_approved_chain(profile, "capbuild")
                root, state_abs, cfg = ctx["root"], ctx["state_abs"], ctx["cfg"]
                repo_abs = root.resolve()
                input_path, _ = self._draft_input_for(root, state_abs, ctx["source_root"], profile)
                # Freeze LOW + extras BEFORE semantics; pins must be non-empty.
                low_rs = low._capture_selection_read_set(repo_abs, state_abs)
                self.assertTrue(getattr(low_rs, "is_prearch", False))
                extras = runner._capture_drafting_extras(repo_abs, state_abs, input_path, low_rs)
                self.assertTrue(len(extras["pins"]) > 20)
                self.assertIn("issue_id", extras["expectations"])
                self.assertTrue(len(extras["root_records"]) >= 1)
                self.assertEqual(extras["head"], core.repository_commit_sha(repo_abs))
                phase = runner._build_drafting_run_phase(repo_abs, state_abs, input_path)
                self.assertTrue(phase["_valid"] and phase["_phase_active"])
                self.assertEqual(phase["head"], core.repository_commit_sha(repo_abs))
                self.assertIn("upstream", phase)
                self.assertIn("validated", phase)
                # Union: both _upstream and facade ran (not claimed as single call).
                self.assertIn("evidence", phase["upstream"])
                self.assertIn("matrix", phase["validated"])

    def test_owned_derive_vs_public_byte_equality(self) -> None:
        from scripts import run_drafting_synthesis_v2_interactive as runner
        for profile in ("WEEKLY", "THEMATIC"):
            with self.subTest(profile=profile):
                ctx = self._prearch_approved_chain(profile, "deriveeq")
                root, state_abs = ctx["root"], ctx["state_abs"]
                repo_abs = root.resolve()
                # Need architecture with empty cross-package synthesis for this test.
                # Rebuild plan with pkg-002 empty synthesis via genuine chain? Use current single-pkg plan
                # for direct equality, plus cross-package check via shared helpers already proven.
                # Here assert owned derive equals public accepted-state facade byte-for-byte.
                input_path, _ = self._draft_input_for(root, state_abs, ctx["source_root"], profile)
                phase = runner._build_drafting_run_phase(repo_abs, state_abs, input_path)
                up = phase["upstream"]
                first_pid = sorted(core.load_json(ctx["source_root"] / "architecture-v2.json")["packages"], key=lambda r: (r["drafting_order"], r["package_id"]))[0]["package_id"]
                owned = runner._derive_package_from_phase(phase, first_pid)
                pub = drafting.derive_draft_package_from_accepted_state(
                    repo_abs, state_abs, up["profile"], up["discovery"], up["screening"], up["evidence"],
                    up["views"], up["ledger"], up["completeness"], up["matrix"], up["selection"],
                    up["architecture"], up["review"], up["approval"], first_pid,
                )
                self.assertEqual(owned["basis"], pub["basis"])
                self.assertEqual(owned["evidence_inputs"], pub["evidence_inputs"])
                self.assertEqual(owned["package_id"], pub["package_id"])
                # Synthesis input with versioned R4 refs must validate and match public shape.
                # Build minimal pairs via owned derive + synthetic result through real validators.
                self._copy_prompts_before_result({"root": root})
                pkg_path = root / f"owned-pkg-{profile.lower()}.json"
                core.write_json(pkg_path, owned)
                from tests import test_survey_drafting_v2 as drafting_tests
                helper = drafting_tests.SurveyDraftingV2Tests(methodName="test_weekly_and_thematic_share_generic_draft_contract_without_dummy_fields")
                result = helper.valid_result(owned, pkg_path, root / drafting.DRAFT_PROMPT)
                result_path = root / f"owned-res-{profile.lower()}.json"
                core.write_json(result_path, result)
                self.assertEqual(drafting_base.validate_draft_result(result, pkg_path, root / drafting.DRAFT_PROMPT), [])
                owned_sin = runner._build_synthesis_from_phase(phase, [(pkg_path, result_path)])
                pub_sin = drafting_base.build_synthesis_input(
                    repo_abs, up["profile"], up["architecture"], up["review"], up["approval"], [(pkg_path, result_path)],
                    up["evidence"], up["matrix"],
                )
                self.assertEqual(owned_sin["basis"], pub_sin["basis"])
                self.assertEqual(owned_sin["drafts"], pub_sin["drafts"])

    def test_owned_interactive_writer_weekly(self) -> None:
        from scripts import run_drafting_synthesis_v2_interactive as runner
        ctx = self._prearch_approved_chain("WEEKLY", "writerw")
        root, state_abs = ctx["root"], ctx["state_abs"]
        repo_abs = root.resolve()
        self._copy_prompts_before_result({"root": root})
        input_path, _ = self._draft_input_for(root, state_abs, ctx["source_root"], "WEEKLY")
        # Freeze prompts BEFORE result construction already done; assert prompt SHA binding later.
        out = runner._run_owned_interactive_phase(repo_abs, state_abs, input_path)
        self.assertIn("packages", out)
        self.assertEqual(len(out["packages"]), 1)
        # Original validators active on all outputs with versioned R4 refs.
        from scripts import survey_research_authority_v2 as low
        four = low.resolve_research_authority(repo_abs, state_abs)
        self.assertEqual(four.get("family"), "PREARCH")
        refs = four.get("artifact_refs", {})
        ev_ref = repo_abs / str(refs["evidence-acceptance"]["path"])
        mx_ref = ctx["source_root"] / "candidate-matrix-v2.json"
        for row in out["packages"]:
            pkg_p = repo_abs / row["package"]
            res_p = repo_abs / row["result"]
            pkg = core.load_json(pkg_p)
            state_doc = core.load_json(state_abs)
            profile_p = repo_abs / state_doc["profile"]["path"]
            arch_p = ctx["source_root"] / "architecture-v2.json"
            summ_p = ctx["source_root"] / "architecture-review-summary-v2.json"
            appr_p = repo_abs / state_doc["human_gate_provenance"]["architecture_review"]["path"]
            self.assertEqual(drafting.validate_self_contained_draft_package(pkg, profile_p, arch_p, summ_p, appr_p, ev_ref, mx_ref), [])
            self.assertEqual(drafting_base.validate_draft_result(core.load_json(res_p), pkg_p, root / drafting.DRAFT_PROMPT), [])
        sin_p = repo_abs / out["synthesis_input"]
        sres_p = repo_abs / out["synthesis_result"]
        arch_p = repo_abs / out["archive"]
        self.assertTrue(sin_p.is_file() and sres_p.is_file() and arch_p.is_file())
        self.assertEqual(drafting_base.validate_synthesis_result(core.load_json(sres_p), sin_p, root / drafting.SYNTHESIS_PROMPT), [])
        # Prompt SHA binding.
        res0 = core.load_json(repo_abs / out["packages"][0]["result"])
        self.assertEqual(res0["basis"]["prompt_sha256"], core.sha256_file(root / drafting.DRAFT_PROMPT))

    def test_owned_interactive_writer_thematic(self) -> None:
        from scripts import run_drafting_synthesis_v2_interactive as runner
        ctx = self._prearch_approved_chain("THEMATIC", "writert")
        root, state_abs = ctx["root"], ctx["state_abs"]
        repo_abs = root.resolve()
        self._copy_prompts_before_result({"root": root})
        input_path, _ = self._draft_input_for(root, state_abs, ctx["source_root"], "THEMATIC")
        out = runner._run_owned_interactive_phase(repo_abs, state_abs, input_path)
        self.assertEqual(len(out["packages"]), 1)
        for row in out["packages"]:
            pkg_p = repo_abs / row["package"]
            res_p = repo_abs / row["result"]
            self.assertEqual(drafting_base.validate_draft_result(core.load_json(res_p), pkg_p, root / drafting.DRAFT_PROMPT), [])
        sin_p = repo_abs / out["synthesis_input"]
        sres_p = repo_abs / out["synthesis_result"]
        self.assertEqual(drafting_base.validate_synthesis_result(core.load_json(sres_p), sin_p, root / drafting.SYNTHESIS_PROMPT), [])

    def test_late_drift_via_owned_phase(self) -> None:
        from scripts import run_drafting_synthesis_v2_interactive as runner
        ctx = self._prearch_approved_chain("WEEKLY", "latedrift")
        root, state_abs, source_root = ctx["root"], ctx["state_abs"], ctx["source_root"]
        repo_abs = root.resolve()
        self._copy_prompts_before_result({"root": root})
        input_path, _ = self._draft_input_for(root, state_abs, source_root, "WEEKLY")
        phase = runner._build_drafting_run_phase(repo_abs, state_abs, input_path)
        # Owned-phase recheck: mutate input file after phase build must refuse.
        orig_input = input_path.read_bytes()
        try:
            input_path.write_bytes(orig_input + b"\n")
            with self.assertRaisesRegex(ValueError, "input bytes changed|bytes changed|drift"):
                runner._recheck_drafting_phase(phase)
        finally:
            input_path.write_bytes(orig_input)
        # Foreign root must refuse (intended seam, not hash mirror).
        foreign = root / "sources" / core.load_json(state_abs)["issue_id"] / "discovery" / "foreign.jsonl"
        screening.write_jsonl(foreign, [{"schema_version": "2.0-rc1", "issue_id": core.load_json(state_abs)["issue_id"], "discovery_id": "x", "provenance": {"origin": "BASE", "research_pass": 0, "parent_refs": [], "obligation_ids": [], "reason": "x"}, "source": {"source_type": "paper", "collector_id": "c", "collector_run_id": "r", "observed_at": "2026-08-22T02:00:00+09:00", "title": "x", "locator": "x", "raw_paths": ["raw/source.json"], "published_at": "2025-01-01T00:00:00Z", "summary_text": "x", "metadata": {}}}])
        # Use genuine chain expectations for foreign check via _load_drafting_basis_content on fresh chain.
        fresh = self._authorized_chain("WEEKLY")
        exp, rec, rp = self._expectations(fresh)
        with self.assertRaisesRegex(ValueError, "does not match validated Screening|unreadable|Discovery"):
            drafting_base._load_drafting_basis_content(
                fresh["root"], fresh["profile_path"], foreign,
                fresh["screening"], fresh["evidence"], fresh["views"],
                fresh["ledger_path"], fresh["completeness_path"],
                fresh["matrix_path"], fresh["selection_path"],
                fresh["architecture_path"], fresh["review_summary_path"],
                fresh["approval_path"], exp, rec, rp,
            )

    def test_phase_expiry_and_no_reuse_via_real_owner(self) -> None:
        from scripts import run_drafting_synthesis_v2_interactive as runner
        ctx = self._prearch_approved_chain("WEEKLY", "expiry")
        root, state_abs = ctx["root"], ctx["state_abs"]
        repo_abs = root.resolve()
        self._copy_prompts_before_result({"root": root})
        input_path, _ = self._draft_input_for(root, state_abs, ctx["source_root"], "WEEKLY")
        phase = runner._build_drafting_run_phase(repo_abs, state_abs, input_path)
        # Real owner expiry: run to success, then reuse must refuse expired.
        out = runner._run_owned_interactive_phase(repo_abs, state_abs, input_path)
        self.assertIn("packages", out)
        # Phase returned by builder is invalidated by owner finally; reusing a stale phase dict must refuse.
        stale = {"_valid": True, "_phase_active": False, "repo_root": repo_abs, "state_path": state_abs, "low_read_set": phase["low_read_set"], "extras": phase["extras"], "head": phase["head"], "cfg_doc": phase["cfg_doc"], "input_doc": phase["input_doc"], "state_doc": phase["state_doc"], "input_path": input_path}
        with self.assertRaisesRegex(ValueError, "expired"):
            runner._recheck_drafting_phase(stale)
        # Failure path also invalidates: use same valid input to build second phase, then fake bad State.
        phase2 = runner._build_drafting_run_phase(repo_abs, state_abs, input_path)
        # Mutate state lifecycle to force failure on next recheck (keep original state_doc to force mismatch).
        cur = core.load_json(state_abs)
        bad = copy.deepcopy(cur)
        bad["lifecycle_state"] = "EVIDENCE_REVIEWED"
        tmp_state = root / "sources" / cur["issue_id"] / "production-state-bad.json"
        tmp_state.write_bytes(core.json_bytes(bad))
        fake_phase = copy.deepcopy(phase2)
        fake_phase["state_path"] = tmp_state
        # Do NOT update state_doc: cur (ARCHITECTURE_ESTABLISHED) vs tmp (EVIDENCE_REVIEWED) must mismatch.
        with self.assertRaisesRegex(ValueError, "lifecycle|expired|State"):
            runner._recheck_drafting_phase(fake_phase)

    def test_input_path_compat_and_state_containment(self) -> None:
        from scripts import run_drafting_synthesis_v2_interactive as runner
        ctx = self._prearch_approved_chain("WEEKLY", "pathcompat")
        root, state_abs = ctx["root"], ctx["state_abs"]
        repo_abs = root.resolve()
        # Absolute outside-repo authored input allowed (SHA/len bound, ancestor skipped only there).
        outside = Path("/tmp/opencode/outside-draft-input.json")
        outside.parent.mkdir(parents=True, exist_ok=True)
        # Copy genuine input bytes outside.
        genuine_in, _ = self._draft_input_for(root, state_abs, ctx["source_root"], "WEEKLY")
        outside.write_bytes(genuine_in.read_bytes())
        r, s, i = runner._resolve_author_paths(repo_abs, f"sources/{core.load_json(state_abs)['issue_id']}/production-state.json", str(outside))
        self.assertEqual(i, outside.resolve())
        pin, _ = runner._pin_file(repo_abs, i, "drafting input", allow_outside=True)
        self.assertEqual(pin[2], core.sha256_file(outside))
        # Repo-relative and CWD-relative preserve original semantics.
        r2, s2, i2 = runner._resolve_author_paths(repo_abs, "a.json", "b.json")
        self.assertEqual(s2, (repo_abs.resolve() / "a.json").resolve())
        # Non-input outside must be refused (only drafting input allows outside).
        outside_cfg = Path("/tmp/opencode/outside-cfg.json")
        outside_cfg.write_text('{"x":1}\n', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "escapes|outside not allowed"):
            runner._pin_file(repo_abs, outside_cfg.resolve(), "drafting default cfg")

    def test_pin_file_drift_and_head_real_git(self) -> None:
        from scripts import run_drafting_synthesis_v2_interactive as runner
        import tempfile
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as tmp:
            repo = Path(tmp)
            env = _git_env("draft-pin-head")
            subprocess.run(["git", "init", "-q"], cwd=str(repo), check=True, env=env, capture_output=True, timeout=60)
            subprocess.run(["git", "remote", "add", "origin", "https://example.invalid/draft-pin-head.git"], cwd=str(repo), check=True, env=env, capture_output=True, timeout=60)
            f = repo / "a.json"
            f.write_text('{"a":1}\n', encoding="utf-8")
            subprocess.run(["git", "add", "-A"], cwd=str(repo), check=True, env=env, capture_output=True, timeout=60)
            subprocess.run(["git", "-c", "user.name=Synthetic draft-pin-head", "-c", "user.email=draft-pin-head@example.invalid", "commit", "-q", "-m", "initial"], cwd=str(repo), check=True, env=env, capture_output=True, timeout=60)
            head1 = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo), capture_output=True, text=True, env=env, timeout=60).stdout.strip()
            pin, _ = runner._pin_file(repo, f, "test file")
            self.assertEqual(pin[2], core.sha256_file(f))
            f.write_text('{"a":2}\n', encoding="utf-8")
            extras = {"pins": (pin,), "head": head1}
            with self.assertRaisesRegex(ValueError, "bytes changed"):
                runner._recheck_drafting_extras(repo, extras)
            # Real HEAD move must be detected (not fake 0*40).
            f.write_text('{"a":3}\n', encoding="utf-8")
            subprocess.run(["git", "add", "-A"], cwd=str(repo), check=True, env=env, capture_output=True, timeout=60)
            subprocess.run(["git", "-c", "user.name=Synthetic draft-pin-head", "-c", "user.email=draft-pin-head@example.invalid", "commit", "-q", "-m", "second"], cwd=str(repo), check=True, env=env, capture_output=True, timeout=60)
            head2 = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo), capture_output=True, text=True, env=env, timeout=60).stdout.strip()
            self.assertNotEqual(head1, head2)
            extras2 = {"pins": (runner._pin_file(repo, f, "test file")[0],), "head": head1}
            with self.assertRaisesRegex(ValueError, "HEAD moved"):
                runner._recheck_drafting_extras(repo, extras2)

    def test_output_alias_ancestor_no_overwrite(self) -> None:
        from scripts import run_drafting_synthesis_v2_interactive as runner
        import tempfile
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as tmp:
            repo = Path(tmp)
            draft_root = repo / "sources" / "ISSUE" / "draft" / "v2"
            draft_root.mkdir(parents=True, exist_ok=True)
            pkg_path = draft_root / "packages" / "pkg-001" / "draft-package.json"
            pkg_path.parent.mkdir(parents=True, exist_ok=True)
            pkg_path.write_text("{}\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "refusing existing"):
                runner._require_no_alias_no_overwrite(pkg_path, "pkg-001")
            link = draft_root / "packages" / "pkg-001" / "draft-result.json"
            try:
                link.symlink_to(pkg_path)
            except OSError:
                pass
            else:
                with self.assertRaisesRegex(ValueError, "refusing existing"):
                    runner._require_no_alias_no_overwrite(link, "pkg-001")
            outside = repo / "outside.json"
            outside.write_text("{}\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "outside draft root"):
                runner._require_owned_ancestry(repo, outside, draft_root)
            inside = draft_root / "profile-synthesis-input.json"
            runner._require_owned_ancestry(repo, inside, draft_root)

    def test_historical_pure_live_ordinary_defaults(self) -> None:
        chain = self._authorized_chain("WEEKLY")
        expectations, root_records, root_path = self._expectations(chain)
        self.assertEqual(root_path, chain["root_path"])
        self.assertEqual(root_records, screening.read_jsonl(chain["root_path"]))
        scr_acc = core.load_json(chain["screening"])
        self.assertEqual(Path(chain["screening"]).parent.name, scr_acc["result_set_sha256"])
        pkg_path = Path(chain["screening"]).parent / "package.json"
        self.assertEqual(core.sha256_file(pkg_path), scr_acc["package_sha256"])
        self.assertEqual(chain["derived_path"].resolve(), chain["derived_path"].resolve())
        # Ordinary defaults: preparation path still works with IMPLEMENTATION_SHA (legacy, unchanged).
        head = chain["head"]
        pkg = drafting.derive_draft_package(
            chain["root"], chain["profile_path"], chain["root_path"],
            chain["screening"], chain["evidence"], chain["views"],
            chain["ledger_path"], chain["completeness_path"],
            chain["matrix_path"], chain["selection_path"],
            chain["architecture_path"], chain["review_summary_path"],
            chain["approval_path"], "pkg-001", head,
        )
        self.assertEqual(pkg["package_id"], "pkg-001")
        # Live on genuine PREARCH ESTABLISHED approved State must pass ==[] (not just isinstance).
        ctx = self._prearch_approved_chain("WEEKLY", "livecheck")
        from scripts import survey_agent_control_v2 as agent_mod
        st = core.load_json(ctx["state_abs"])
        self.assertEqual(agent_mod.validate_agent_state(ctx["root"], ctx["cfg"], st), [])


def up_evidence_path(root: Path, state_abs: Path, source_root: Path) -> Path:
    state = core.load_json(state_abs)
    # Resolve versioned evidence path via PREARCH four refs if present, else canonical.
    try:
        from scripts import survey_research_authority_v2 as low
        four = low.resolve_research_authority(root, state_abs)
        if four.get("family") == "PREARCH":
            refs = four.get("artifact_refs", {})
            if "evidence-acceptance" in refs:
                return str(root / str(refs["evidence-acceptance"]["path"]))
    except Exception:
        pass
    return str(source_root / "evidence-accepted.json")


if __name__ == "__main__":
    unittest.main()
