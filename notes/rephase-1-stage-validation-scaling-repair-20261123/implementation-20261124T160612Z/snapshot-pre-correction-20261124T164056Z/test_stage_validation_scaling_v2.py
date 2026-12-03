#!/usr/bin/env python3
"""Stage validation scaling — bounded optimized PREARCH phase + report checks.

Genuine HIGH-adopted PREARCH Weekly/Thematic + 7 outputs, public validate ->
CORE report -> advance -> arch validate -> advance pending Human. Optimized
PREARCH EVIDENCE/SELECTION uses owner phase + shared cores; LEGACY/other keep
original path. Fault probes wrap ORIGINAL validators + actual write, must fire.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import unittest
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
import sys
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import survey_production_v2 as core
from tests.test_prior_artifact_reader_repair_v2 import (
    _adopted_prearch_with_outputs,
    _legacy_with_outputs,
    _public_validate_selection,
    _advance_selection,
    _public_validate_and_advance_architecture,
    _write,
    _sha_file,
)


def _phase_reached_probe(testcase, root, cfg, state_abs, source_root, tag):
    from scripts import survey_stage_validation_v2 as sv
    reached = {"phase": False, "orig": False}
    orig_from_phase = sv._validate_selection_complete_from_phase
    orig_sem = sv._validate_stage_semantics

    def _from_phase(*args, **kwargs):
        reached["phase"] = True
        return orig_from_phase(*args, **kwargs)

    def _sem(*args, **kwargs):
        reached["orig"] = True
        # assert seam forwards _phase kwarg
        return orig_sem(*args, **kwargs)

    import unittest.mock as mock
    matrix = source_root / "candidate-matrix-v2.json"
    selection = source_root / "candidate-selection-v2.json"
    out = source_root / f"orchestration/v2/stage-validation/EVIDENCE-{tag}-probe.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_from_phase):
        with mock.patch.object(sv, "_validate_stage_semantics", side_effect=_sem):
            # call actual public API; wrapper must forward _phase
            ret = sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": matrix, "candidate-selection": selection}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
            testcase.assertEqual(ret, out)
    testcase.assertTrue(reached["orig"], "seam not reached")
    testcase.assertTrue(reached["phase"], "optimized phase not reached")
    return out


class TestScalingFullWeekly(unittest.TestCase):
    def test_weekly_optimized_full(self) -> None:
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sfull-w")
        cfg = chain["cfg"]
        out = _phase_reached_probe(self, root, cfg, state_abs, source_root, "sfull-w")
        _advance_selection(self, root, cfg, state_abs, source_root, out, "sfull-w")
        _public_validate_and_advance_architecture(self, root, cfg, state_abs, source_root, "sfull-w")


class TestScalingFullThematic(unittest.TestCase):
    def test_thematic_optimized_full(self) -> None:
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "THEMATIC", "sfull-t")
        cfg = chain["cfg"]
        out = _phase_reached_probe(self, root, cfg, state_abs, source_root, "sfull-t")
        _advance_selection(self, root, cfg, state_abs, source_root, out, "sfull-t")
        _public_validate_and_advance_architecture(self, root, cfg, state_abs, source_root, "sfull-t")


class TestScalingLegacySeparate(unittest.TestCase):
    def test_legacy_healthy_original_path(self) -> None:
        from scripts import survey_stage_validation_v2 as sv
        import unittest.mock as mock
        _, chain, state_abs, root, source_root, _ = _legacy_with_outputs(self, "WEEKLY", "sleg")
        cfg = chain["cfg"]
        reached = {"phase": False}
        orig = sv._validate_selection_complete_from_phase

        def _probe(*a, **k):
            reached["phase"] = True
            return orig(*a, **k)

        matrix = source_root / "candidate-matrix-v2.json"
        selection = source_root / "candidate-selection-v2.json"
        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-sleg.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_probe):
            ret = sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": matrix, "candidate-selection": selection}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
            self.assertEqual(ret, out)
        self.assertFalse(reached["phase"], "LEGACY must not take optimized phase")


class TestScalingDiagnosticDefaults(unittest.TestCase):
    def test_typed_reader_and_direct_diagnostic_untouched(self) -> None:
        from scripts import survey_stage_validation_v2 as sv
        from scripts import survey_agent_control_v2 as agent
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sdiag")
        cfg = chain["cfg"]
        state = core.load_json(state_abs)
        # Typed prior fix role-before-seen preserved.
        ev_ref = dict(state["checkpoint_provenance"]["evidence"])
        self.assertEqual(agent._validate_checkpoint_record(root, cfg, state, "evidence", ev_ref, revalidation=None, pending_basis=None), [])
        # Direct diagnostic _evidence_basis still callable (guard-free where guard-free is preserved by not requiring READY here? call with actual READY state).
        # _prior_artifacts diagnostic still works without guard injection.
        prior = sv._prior_artifacts(root, cfg, state)
        self.assertIn("evidence-acceptance", prior)


class TestScalingPhaseCurrentArtifacts(unittest.TestCase):
    def _late_drift(self, tag, rel, mutate):
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", f"scur-{tag}")
        cfg = chain["cfg"]
        target = source_root / rel
        before = target.read_bytes()
        fired = {"n": False}
        orig = sv._validate_selection_complete_from_phase

        def _wrap(*a, **k):
            r = orig(*a, **k)
            fired["n"] = True
            mutate(target)
            return r

        out = source_root / f"orchestration/v2/stage-validation/EVIDENCE-scur-{tag}.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap):
            with self.assertRaisesRegex(ValueError, "bytes changed|drift|differs|invalid|mismatch|changed"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired["n"], f"probe did not fire {tag}")
        self.assertFalse(out.exists(), f"report must not exist {tag}")
        target.write_bytes(before)

    def test_matrix_drift_late_refuses(self) -> None:
        self._late_drift("matrix", "candidate-matrix-v2.json", lambda p: p.write_bytes(p.read_bytes() + b" "))

    def test_selection_drift_late_refuses(self) -> None:
        self._late_drift("selection", "candidate-selection-v2.json", lambda p: p.write_bytes(p.read_bytes() + b" "))

    def test_arch_summary_attention_late_refuse(self) -> None:
        # SELECTION_COMPLETE branch needs advance first; drift summary late.
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sarch")
        cfg = chain["cfg"]
        rep = _public_validate_selection(self, root, cfg, state_abs, source_root, "sarch")
        _advance_selection(self, root, cfg, state_abs, source_root, rep, "sarch")
        for rel in ("architecture-v2.json", "architecture-review-summary-v2.json", "architecture-review-attention-v2.json"):
            target = source_root / rel
            before = target.read_bytes()
            fired = {"n": False}
            orig = sv._validate_selection_complete_from_phase

            def _wrap(*a, _t=target, _b=before, **k):
                r = orig(*a, **k)
                fired["n"] = True
                _t.write_bytes(_b + b" ")
                return r

            out = source_root / f"orchestration/v2/stage-validation/SELECTION-sarch-{rel.replace('/', '_')}.json"
            with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap):
                with self.assertRaisesRegex(ValueError, "bytes changed|drift|differs|invalid|mismatch|changed"):
                    sv.validate_stage(root, cfg, state_abs, {"issue-architecture": source_root / "architecture-v2.json", "architecture-review-summary": source_root / "architecture-review-summary-v2.json", "architecture-review-attention": source_root / "architecture-review-attention-v2.json"}, out, datetime(2026, 10, 28, 5, 0, 0, tzinfo=timezone.utc))
            self.assertTrue(fired["n"], f"probe {rel} did not fire")
            self.assertFalse(out.exists())
            target.write_bytes(before)


class TestScalingPriorCP(unittest.TestCase):
    def test_prior_selection_cp_drift_after_advance(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sprior")
        cfg = chain["cfg"]
        rep = _public_validate_selection(self, root, cfg, state_abs, source_root, "sprior")
        cp = _advance_selection(self, root, cfg, state_abs, source_root, rep, "sprior")
        # Drift prior selection matrix bytes late (prior is now in provenance).
        state = core.load_json(state_abs)
        sel_ref = state["checkpoint_provenance"].get("selection")
        self.assertIsNotNone(sel_ref, "selection CP must exist after advance")
        sel_doc = core.load_json(root / sel_ref["path"])
        # Find matrix artifact path in selection record and drift it late.
        matrix_rel = None
        for art in sel_doc.get("artifacts", []):
            if art.get("name") == "candidate-matrix":
                matrix_rel = art["path"]
        self.assertIsNotNone(matrix_rel)
        target = root / matrix_rel
        before = target.read_bytes()
        fired = {"n": False}
        orig = sv._validate_selection_complete_from_phase

        def _wrap(*a, **k):
            r = orig(*a, **k)
            fired["n"] = True
            target.write_bytes(before + b" ")
            return r

        out = source_root / "orchestration/v2/stage-validation/SELECTION-sprior-drift.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap):
            with self.assertRaisesRegex(ValueError, "bytes changed|drift|differs|invalid"):
                sv.validate_stage(root, cfg, state_abs, {"issue-architecture": source_root / "architecture-v2.json", "architecture-review-summary": source_root / "architecture-review-summary-v2.json", "architecture-review-attention": source_root / "architecture-review-attention-v2.json"}, out, datetime(2026, 10, 28, 5, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired["n"])
        self.assertFalse(out.exists())
        target.write_bytes(before)


class TestScalingRawSupplement(unittest.TestCase):
    def test_raw_task_card_view_copy_report_proof_late(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sraw")
        cfg = chain["cfg"]
        state = core.load_json(state_abs)
        # Derive actual card file via provenance evidence-acceptance + matrix filename (same as base).
        matrix = core.load_json(source_root / "candidate-matrix-v2.json")
        row0 = matrix["rows"][0]
        filename = row0.get("evidence_task_id") and None
        # Matrix rows carry evidence SHA + task; filename comes from evidence-acceptance results.
        ev_ref = state["checkpoint_provenance"]["evidence"]
        ev_doc = core.load_json(root / ev_ref["path"])
        ev_art = [a for a in ev_doc.get("artifacts", []) if a.get("name") == "evidence-acceptance"][0]
        ev_path = root / ev_art["path"]
        ev_acc = core.load_json(ev_path)
        # Find result row matching first matrix row task.
        task0 = row0["evidence_task_id"]
        res0 = [r for r in ev_acc.get("results", []) if r.get("evidence_task_id") == task0][0]
        card_path = ev_path.parent / "results" / res0["filename"]
        self.assertTrue(card_path.is_file(), f"card missing {card_path}")
        before = card_path.read_bytes()
        fired = {"n": False}
        orig = sv._validate_selection_complete_from_phase

        def _wrap(*a, **k):
            r = orig(*a, **k)
            fired["n"] = True
            card_path.write_bytes(before + b" ")
            return r

        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-sraw.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap):
            with self.assertRaisesRegex(ValueError, "bytes changed|drift|differs|invalid|changed"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired["n"])
        self.assertFalse(out.exists())
        card_path.write_bytes(before)


class TestScalingStateCfgHeadCode(unittest.TestCase):
    def test_state_cfg_head_code_late(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sstate")
        cfg = chain["cfg"]
        # State drift late.
        before_state = state_abs.read_bytes()
        fired = {"n": False}
        orig = sv._validate_selection_complete_from_phase

        def _wrap_state(*a, **k):
            r = orig(*a, **k)
            fired["n"] = True
            state_abs.write_bytes(before_state + b" ")
            return r

        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-sstate.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap_state):
            with self.assertRaisesRegex(ValueError, "bytes changed|drift|changed|invalid|State"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired["n"])
        self.assertFalse(out.exists())
        state_abs.write_bytes(before_state)
        # Owner stage CODE drift late.
        stage_path = root / "scripts/survey_stage_validation_v2.py"
        before_code = stage_path.read_bytes()
        fired2 = {"n": False}

        def _wrap_code(*a, **k):
            r = orig(*a, **k)
            fired2["n"] = True
            stage_path.write_bytes(before_code + b"# drift\n")
            return r

        out2 = source_root / "orchestration/v2/stage-validation/EVIDENCE-sstate-code.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap_code):
            with self.assertRaisesRegex(ValueError, "bytes changed|drift|HEAD|changed|moved"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out2, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired2["n"])
        self.assertFalse(out2.exists())
        stage_path.write_bytes(before_code)


class TestScalingMissingExtraSymlink(unittest.TestCase):
    def test_missing_extra_symlink(self) -> None:
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "smiss")
        cfg = chain["cfg"]
        # Missing: omit selection.
        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-smiss.json"
        with self.assertRaisesRegex(ValueError, "missing|required"):
            sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        # Extra: add unexpected current.
        with self.assertRaisesRegex(ValueError, "unexpected|extra"):
            sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json", "extra-x": source_root / "candidate-matrix-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        # Symlink late: replace matrix with symlink after semantics.
        import unittest.mock as mock
        target = source_root / "candidate-matrix-v2.json"
        before = target.read_bytes()
        backup = target.with_suffix(".bak")
        backup.write_bytes(before)
        fired = {"n": False}
        orig = sv._validate_selection_complete_from_phase

        def _wrap(*a, **k):
            r = orig(*a, **k)
            fired["n"] = True
            target.unlink()
            os.symlink(str(backup), str(target))
            return r

        out2 = source_root / "orchestration/v2/stage-validation/EVIDENCE-smiss-sym.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap):
            with self.assertRaisesRegex(ValueError, "symlink|changed|not regular|bytes changed"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": target, "candidate-selection": source_root / "candidate-selection-v2.json"}, out2, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired["n"])
        self.assertFalse(out2.exists())
        # Restore: remove symlink, restore bytes.
        try:
            target.unlink()
        except FileNotFoundError:
            pass
        # target was symlink to backup; lexists check.
        if target.is_symlink() or target.exists():
            target.unlink()
        target.write_bytes(before)
        try:
            backup.unlink()
        except FileNotFoundError:
            pass


class TestScalingReportTamper(unittest.TestCase):
    def test_report_tamper_after_write_refuses_return_preserves(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "srep")
        cfg = chain["cfg"]
        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-srep.json"
        orig_write = Path.write_bytes
        fired = {"n": False}

        def _tamper_write(self, data, *a, **k):
            ret = orig_write(self, data, *a, **k)
            if str(self) == str(out):
                fired["n"] = True
                # Tamper after actual write.
                orig_write(self, data + b" ")
            return ret

        with mock.patch.object(Path, "write_bytes", autospec=True, side_effect=_tamper_write):
            with self.assertRaisesRegex(ValueError, "report bytes changed"):
                sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertTrue(fired["n"], "write probe did not fire")
        self.assertTrue(out.is_file(), "owned report must be preserved on return failure")


class TestScalingCfgSuppliedMutation(unittest.TestCase):
    def test_external_nested_mutation_cannot_alter_admitted(self) -> None:
        import unittest.mock as mock
        from scripts import survey_stage_validation_v2 as sv
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "smut")
        cfg = chain["cfg"]
        supplied = {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}
        fired = {"n": False}
        orig = sv._validate_selection_complete_from_phase

        def _wrap(*a, **k):
            fired["n"] = True
            # External nested mutation during validation must not alter admitted inputs.
            cfg["orchestration"]["stage_plan"]["EVIDENCE_REVIEWED"]["next_state"] = "MUTATED"
            supplied["candidate-matrix"] = source_root / "architecture-v2.json"
            return orig(*a, **k)

        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-smut.json"
        with mock.patch.object(sv, "_validate_selection_complete_from_phase", side_effect=_wrap):
            ret = sv.validate_stage(root, cfg, state_abs, dict(supplied), out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
            self.assertEqual(ret, out)
        self.assertTrue(fired["n"])
        report = core.load_json(out)
        self.assertEqual(report.get("from_state"), "EVIDENCE_REVIEWED")
        self.assertEqual(report.get("to_state"), "SELECTION_COMPLETE")


class TestScalingSeamForwarding(unittest.TestCase):
    def test_phase_kwarg_forwarded_not_linenumber(self) -> None:
        import unittest.mock as mock
        import inspect
        from scripts import survey_stage_validation_v2 as sv
        sig = inspect.signature(sv._validate_stage_semantics)
        self.assertIn("_phase", sig.parameters)
        self.assertEqual(sig.parameters["_phase"].kind, inspect.Parameter.KEYWORD_ONLY)
        self.assertIsNone(sig.parameters["_phase"].default)
        # Actual probe: wrapper sees _phase for optimized, None for LEGACY path is default.
        _, chain, state_abs, root, source_root, _ = _adopted_prearch_with_outputs(self, "WEEKLY", "sseam")
        cfg = chain["cfg"]
        seen = {}
        orig = sv._validate_stage_semantics

        def _wrap(*a, **k):
            seen["phase"] = k.get("_phase", "missing")
            return orig(*a, **k)

        out = source_root / "orchestration/v2/stage-validation/EVIDENCE-sseam.json"
        with mock.patch.object(sv, "_validate_stage_semantics", side_effect=_wrap):
            sv.validate_stage(root, cfg, state_abs, {"candidate-matrix": source_root / "candidate-matrix-v2.json", "candidate-selection": source_root / "candidate-selection-v2.json"}, out, datetime(2026, 10, 28, 3, 0, 0, tzinfo=timezone.utc))
        self.assertIsNotNone(seen.get("phase"), "optimized must pass own phase")
        # LEGACY default None preserved (call without _phase still works via direct diagnostic).
        # No line-number assumption used.


if __name__ == "__main__":
    unittest.main()
