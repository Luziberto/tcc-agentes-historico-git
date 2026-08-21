import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from tcc_pilot.batch_gates import (
    REQUIRED_LUNA_PARAMS,
    accounting_valid,
    classify_model_outcome,
    evaluate_gates,
)
from tcc_pilot.batch_supervisor import (
    BatchUnit,
    load_case_queue,
    remaining_queue,
    run_case_batch,
)


def _phase(status: str = "finished") -> dict:
    return {
        "index": 1,
        "role": "x",
        "status": status,
        "tokens": {
            "input_tokens": 100,
            "output_tokens": 10,
            "cache_read_tokens": 40,
            "cache_write_tokens": 20,
            "total_tokens": 170,
        },
    }


def _record(**overrides) -> dict:
    phases = [_phase() for _ in range(4)]
    for i, phase in enumerate(phases, start=1):
        phase["index"] = i
    base = {
        "status": "evaluated",
        "model_params": dict(REQUIRED_LUNA_PARAMS),
        "token_stop_triggered": False,
        "modified_outside_tests": [],
        "generated_test_files": ["t.py"],
        "prompts_sha256": "abc",
        "phases": phases,
        "total_tokens": {
            "input_tokens": 400,
            "output_tokens": 40,
            "cache_read_tokens": 160,
            "cache_write_tokens": 80,
            "total_tokens": 680,
        },
        "evaluation": {
            "success": True,
            "failure_category": "success",
            "vulnerable_behavioral_failure": True,
            "fixed_pass": True,
            "deterministic": True,
            "no_production_changes": True,
            "policy_findings": [],
        },
    }
    base.update(overrides)
    return base


class BatchGatesTests(unittest.TestCase):
    def test_accounting_identity(self):
        record = _record()
        self.assertTrue(accounting_valid(record))
        record["total_tokens"]["total_tokens"] = 999
        self.assertFalse(accounting_valid(record))

    def test_success_advances(self):
        gate = evaluate_gates(_record(), expected_prompts_sha256="abc")
        self.assertTrue(gate.advance)
        self.assertEqual(gate.model_outcome, "valid_success")

    def test_valid_failure_advances(self):
        record = _record(
            evaluation={
                "success": False,
                "failure_category": "oracle_or_policy_failure",
                "vulnerable_behavioral_failure": True,
                "fixed_pass": False,
                "deterministic": True,
                "no_production_changes": True,
                "policy_findings": [],
            }
        )
        gate = evaluate_gates(record, expected_prompts_sha256="abc")
        self.assertTrue(gate.advance)
        self.assertEqual(gate.model_outcome, "valid_failure")
        self.assertEqual(gate.failure_category, "generated_test_fails_fixed_revision")

    def test_token_stop_halts(self):
        gate = evaluate_gates(_record(token_stop_triggered=True), expected_prompts_sha256="abc")
        self.assertFalse(gate.advance)
        self.assertEqual(gate.stop_reason, "token_stop_triggered")

    def test_modified_outside_tests_halts(self):
        gate = evaluate_gates(
            _record(modified_outside_tests=["src/x.py"]),
            expected_prompts_sha256="abc",
        )
        self.assertFalse(gate.advance)
        self.assertEqual(gate.stop_reason, "modified_outside_tests")

    def test_policy_halts(self):
        record = _record()
        record["evaluation"]["policy_findings"] = ["leak"]
        record["evaluation"]["success"] = False
        gate = evaluate_gates(record, expected_prompts_sha256="abc")
        self.assertFalse(gate.advance)
        self.assertEqual(gate.stop_reason, "policy_or_leak")

    def test_wrong_params_halt(self):
        gate = evaluate_gates(
            _record(model_params={"context": "272k", "reasoning": "medium", "fast": "false"}),
            expected_prompts_sha256="abc",
        )
        self.assertFalse(gate.advance)
        self.assertEqual(gate.stop_reason, "model_params_mismatch")

    def test_prompts_mismatch_halts(self):
        gate = evaluate_gates(_record(), expected_prompts_sha256="other")
        self.assertFalse(gate.advance)
        self.assertEqual(gate.stop_reason, "prompts_hash_mismatch")


class BatchQueueTests(unittest.TestCase):
    def test_remaining_from_d_for_case_02(self):
        root = Path(__file__).resolve().parents[1]
        freeze = root / "config" / "sample_freeze_v1.4.json"
        queue = load_case_queue(freeze, "real-case-02")
        self.assertEqual([u.condition for u in queue], ["B", "C", "D", "A"])
        rem = remaining_queue(queue, from_condition="D")
        self.assertEqual([u.condition for u in rem], ["D", "A"])

    def test_batch_run_simulated_stops_on_anomaly_without_retry(self):
        root = Path(__file__).resolve().parents[1]
        paths = SimpleNamespace(
            root=root,
            experiment_config=root / "config" / "experiment.json",
        )
        # Patch loaders inside run_case_batch via fake run/evaluate
        calls: list[str] = []

        def fake_run(paths_arg, case, oracle, condition, model, repetition):
            calls.append(condition.code)
            tmp = Path(tempfile.mkdtemp()) / f"{condition.code}"
            tmp.mkdir()
            freeze = json.loads((root / "config" / "sample_freeze_v1.4.json").read_text())
            record = _record(prompts_sha256=freeze["environment"]["prompts_sha256"])
            if condition.code == "D":
                record["token_stop_triggered"] = True
                record["evaluation"] = {
                    "success": False,
                    "failure_category": "no_test_generated",
                    "deterministic": True,
                    "no_production_changes": True,
                    "policy_findings": [],
                    "vulnerable_behavioral_failure": False,
                    "fixed_pass": False,
                }
            (tmp / "record.json").write_text(json.dumps(record), encoding="utf-8")
            (tmp / "generated_tests").mkdir()
            (tmp / "phases").mkdir()
            return tmp

        def fake_eval(result_dir, case, experiment):
            return json.loads((result_dir / "record.json").read_text())["evaluation"]

        # Monkeypatch select/load by running only with injected fns — but run_case_batch
        # still calls load_public_cases. Use real project paths.
        from tcc_pilot.domain import ProjectPaths

        real_paths = ProjectPaths(root)
        with tempfile.TemporaryDirectory() as directory:
            reports = run_case_batch(
                real_paths,
                case_id="real-case-02",
                from_condition="D",
                confirm_spend=True,
                reports_dir=Path(directory),
                run_job_fn=fake_run,
                evaluate_fn=fake_eval,
                skip_completed=False,
            )
            stopped = json.loads((Path(directory) / "batch-stopped.json").read_text())
        self.assertEqual(calls, ["D"])  # did not continue to A
        self.assertEqual(len(reports), 1)
        self.assertFalse(reports[0].advanced)
        self.assertEqual(reports[0].gate.stop_reason, "token_stop_triggered")
        self.assertEqual(stopped["reason"], "token_stop_triggered")

    def test_batch_run_simulated_advances_d_then_a(self):
        root = Path(__file__).resolve().parents[1]
        from tcc_pilot.domain import ProjectPaths

        real_paths = ProjectPaths(root)
        calls: list[str] = []

        def fake_run(paths_arg, case, oracle, condition, model, repetition):
            calls.append(condition.code)
            tmp = Path(tempfile.mkdtemp()) / condition.code
            tmp.mkdir()
            freeze = json.loads((root / "config" / "sample_freeze_v1.4.json").read_text())
            record = _record(prompts_sha256=freeze["environment"]["prompts_sha256"])
            record["run_id"] = f"sim-{condition.code}"
            (tmp / "record.json").write_text(json.dumps(record), encoding="utf-8")
            (tmp / "generated_tests").mkdir()
            (tmp / "phases").mkdir()
            return tmp

        def fake_eval(result_dir, case, experiment):
            return json.loads((result_dir / "record.json").read_text())["evaluation"]

        with tempfile.TemporaryDirectory() as directory:
            reports = run_case_batch(
                real_paths,
                case_id="real-case-02",
                from_condition="D",
                confirm_spend=True,
                reports_dir=Path(directory),
                run_job_fn=fake_run,
                evaluate_fn=fake_eval,
                skip_completed=False,
            )
            complete = json.loads((Path(directory) / "batch-complete.json").read_text())
            summary = json.loads((Path(directory) / "batch-summary.json").read_text())
        self.assertEqual(calls, ["D", "A"])
        self.assertTrue(all(r.advanced for r in reports))
        self.assertEqual(complete["reason"], "case_completed")
        self.assertEqual(summary["stop_reason"], "case_completed")

    def test_skips_already_completed_units_without_rerun(self):
        root = Path(__file__).resolve().parents[1]
        from tcc_pilot.domain import ProjectPaths

        real_paths = ProjectPaths(root)
        calls: list[str] = []

        def fake_run(*_args, **_kwargs):
            calls.append("called")
            raise AssertionError("run_job não deve ser chamado para unidade já concluída")

        def fake_eval(*_args, **_kwargs):
            raise AssertionError("evaluate não deve reexecutar unidade concluída")

        with tempfile.TemporaryDirectory() as directory:
            reports = run_case_batch(
                real_paths,
                case_id="real-case-02",
                from_condition="D",
                confirm_spend=True,
                reports_dir=Path(directory),
                run_job_fn=fake_run,
                evaluate_fn=fake_eval,
                skip_completed=True,
            )
            complete = json.loads((Path(directory) / "batch-complete.json").read_text())
            summary = json.loads((Path(directory) / "batch-summary.json").read_text())
        self.assertEqual(calls, [])
        self.assertEqual([r.unit.condition for r in reports], ["D", "A"])
        self.assertTrue(all(r.skipped_already_completed for r in reports))
        self.assertTrue(all(r.advanced for r in reports))
        self.assertEqual(complete["reason"], "case_completed")
        self.assertEqual(summary["stop_reason"], "case_completed")


if __name__ == "__main__":
    unittest.main()
