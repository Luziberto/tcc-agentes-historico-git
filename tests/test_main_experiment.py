import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tcc_pilot.batch_gates import REQUIRED_LUNA_PARAMS
from tcc_pilot.batch_supervisor import run_main_batch
from tcc_pilot.domain import ProjectPaths
from tcc_pilot.global_budget import accumulated_canonical_tokens, budget_allows_next_job
from tcc_pilot.main_queue import (
    DEFAULT_SOL_CASE_IDS,
    LUNA_TERRA_UNIT_COUNT,
    MAIN_CASE_COUNT,
    MAIN_UNIT_COUNT,
    PILOT_CASE_IDS,
    SOL_UNIT_COUNT,
    UNITS_PER_CASE,
    UNITS_PER_CONDITION,
    UNITS_PER_REPETITION,
    assert_main_queue_executable,
    assert_pilot_cases_blocked,
    dry_run_ids,
    expand_full_main_queue,
    expand_main_units,
    first_case_units,
    latin_square_conditions,
    load_main_queue,
    luna_prefix,
    remaining_luna_after_first_case,
    terra_segment,
)


ROOT = Path(__file__).resolve().parents[1]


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


class MainQueueTests(unittest.TestCase):
    def test_latin_square_and_780_units(self):
        self.assertEqual(latin_square_conditions(0), ["A", "B", "C", "D"])
        self.assertEqual(latin_square_conditions(1), ["B", "C", "D", "A"])
        ids = [f"main-case-{i:02d}" for i in range(1, 31)]
        luna = expand_main_units(ids)
        self.assertEqual(len(luna), LUNA_TERRA_UNIT_COUNT)
        units = expand_full_main_queue(ids, DEFAULT_SOL_CASE_IDS)
        self.assertEqual(len(units), MAIN_UNIT_COUNT)
        first = first_case_units(units)
        self.assertEqual(len(first), 12)
        self.assertTrue(all(u.model == "luna" for u in first))
        self.assertEqual(UNITS_PER_CASE, 12)
        self.assertEqual(UNITS_PER_CONDITION, 195)
        self.assertEqual(UNITS_PER_REPETITION, 260)
        from collections import Counter

        dry_ids = dry_run_ids(units)
        self.assertEqual(len(dry_ids), 780)
        self.assertEqual(len(set(dry_ids)), 780)
        self.assertTrue(all(u.condition in {"A", "B", "C", "D"} for u in units))
        self.assertFalse(any(u.condition.lower() == "auto" for u in units))
        self.assertEqual(Counter(u.model for u in units)["luna"], 360)
        self.assertEqual(Counter(u.model for u in units)["terra"], 360)
        self.assertEqual(Counter(u.model for u in units)["sol"], SOL_UNIT_COUNT)
        self.assertEqual(Counter(u.condition for u in units)["A"], 195)
        self.assertEqual(Counter(u.repetition for u in units)[1], 260)
        self.assertTrue(all(u.case_id == "main-case-01" for u in first))
        self.assertEqual([u.condition for u in first], ["A"] * 3 + ["B"] * 3 + ["C"] * 3 + ["D"] * 3)
        self.assertEqual(units[12].case_id, "main-case-02")
        self.assertEqual(units[12].condition, "B")
        self.assertEqual(units[LUNA_TERRA_UNIT_COUNT].model, "terra")
        self.assertEqual(units[-1].model, "sol")
        luna_tail = remaining_luna_after_first_case(units)
        self.assertEqual(len(luna_tail), 348)
        self.assertTrue(all(u.model == "luna" for u in luna_tail))
        self.assertEqual(luna_tail[0].case_id, "main-case-02")
        self.assertEqual(luna_tail[-1].case_id, "main-case-30")
        luna_all = luna_prefix(units)
        self.assertEqual(len(luna_all), 360)
        self.assertTrue(all(u.model == "luna" for u in luna_all))
        terra = terra_segment(units)
        self.assertEqual(len(terra), 360)
        self.assertTrue(all(u.model == "terra" for u in terra))
        self.assertEqual(terra[0].unit_id, "main-case-01-A-terra-r1")
        self.assertEqual(terra[-1].case_id, "main-case-30")

    def test_rejects_pilot_cases(self):
        with self.assertRaises(ValueError):
            expand_main_units(["real-case-01"] + [f"x-{i}" for i in range(MAIN_CASE_COUNT - 1)])

    def test_freeze_queue_matches_rule(self):
        freeze = ROOT / "config" / "main_sample_freeze_v1.0.json"
        queue = load_main_queue(freeze)
        self.assertEqual(len(queue), 780)
        data = json.loads(freeze.read_text(encoding="utf-8"))
        ids = [item["id"] for item in data["cases"]]
        self.assertTrue(PILOT_CASE_IDS.isdisjoint(ids))
        self.assertTrue(data["experimental_sample_frozen"])
        excluded = {item["id"] for item in data["excluded_from_main_sample"]}
        self.assertGreaterEqual(excluded, {"real-case-01", "real-case-02", "real-case-03"})
        assert_pilot_cases_blocked(data)
        assert_main_queue_executable(data)

    def test_blocks_pyjwt_bleach_webob_by_cve_and_package(self):
        dirty = {
            "cases": [
                {"id": "main-case-01", "package": "PyJWT", "cve": "CVE-2022-29217"}
            ],
            "design": {"execution_units": []},
        }
        with self.assertRaises(ValueError) as ctx:
            assert_pilot_cases_blocked(dirty)
        message = str(ctx.exception)
        self.assertIn("CVE-2022-29217", message)

    def test_accumulates_excluded_jobs_in_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            job = root / "excluded-job"
            job.mkdir()
            (job / "record.json").write_text(
                json.dumps(
                    {
                        "analysis_inclusion": False,
                        "experimental_unit_status": "excluded_protocol_deviation",
                        "service_total_tokens": 50,
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(accumulated_canonical_tokens(root), 50)


class GlobalBudgetTests(unittest.TestCase):
    def test_cap_blocks_when_used_reaches_limit(self):
        self.assertTrue(budget_allows_next_job(used=116_699_505, cap=180_000_000))
        self.assertFalse(budget_allows_next_job(used=180_000_000, cap=180_000_000))

    def test_accumulates_service_total_from_results(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            job = root / "job-a"
            job.mkdir()
            (job / "record.json").write_text(
                json.dumps({"service_total_tokens": 100, "total_tokens": {"input_tokens": 80, "output_tokens": 20}}),
                encoding="utf-8",
            )
            self.assertEqual(accumulated_canonical_tokens(root), 100)


def _patch_loaders():
    cases = {
        f"main-case-{i:02d}": SimpleNamespace(id=f"main-case-{i:02d}", enabled=True)
        for i in range(1, 31)
    }
    oracles = dict(cases)
    return (
        patch("tcc_pilot.batch_supervisor.load_public_cases", return_value=cases),
        patch("tcc_pilot.batch_supervisor.load_oracles", return_value=oracles),
    )


class MainBatchTests(unittest.TestCase):
    def test_first_case_stops_after_12_even_on_valid_failure(self):
        freeze = json.loads((ROOT / "config" / "main_sample_freeze_v1.0.json").read_text())
        prompts = freeze["environment"]["prompts_sha256"]
        calls: list[tuple[str, str, int]] = []

        def fake_run(paths_arg, case, oracle, condition, model, repetition, **_kwargs):
            calls.append((case.id, condition.code, repetition))
            tmp = Path(tempfile.mkdtemp()) / f"{condition.code}-{repetition}"
            tmp.mkdir()
            evaluation = {
                "success": False,
                "failure_category": "generated_test_fails_fixed_revision",
                "vulnerable_behavioral_failure": True,
                "fixed_pass": False,
                "deterministic": True,
                "no_production_changes": True,
                "policy_findings": [],
            }
            record = _record(prompts_sha256=prompts, evaluation=evaluation)
            record["run_id"] = f"sim-{condition.code}-{repetition}"
            (tmp / "record.json").write_text(json.dumps(record), encoding="utf-8")
            (tmp / "generated_tests").mkdir()
            (tmp / "phases").mkdir()
            return tmp

        def fake_eval(result_dir, case, experiment):
            return json.loads((result_dir / "record.json").read_text())["evaluation"]

        p_cases, p_oracles = _patch_loaders()
        with p_cases, p_oracles, tempfile.TemporaryDirectory() as directory:
            reports = run_main_batch(
                ProjectPaths(ROOT),
                confirm_spend=True,
                reports_dir=Path(directory),
                run_job_fn=fake_run,
                evaluate_fn=fake_eval,
                skip_completed=False,
                require_frozen=False,
            )
            complete = json.loads((Path(directory) / "batch-complete.json").read_text())
            summary = json.loads((Path(directory) / "batch-summary.json").read_text())
        self.assertEqual(len(calls), 12)
        self.assertEqual(len(reports), 12)
        self.assertTrue(all(r.advanced for r in reports))
        self.assertEqual({r.gate.model_outcome for r in reports}, {"valid_failure"})
        self.assertEqual(complete["reason"], "first_case_checkpoint")
        self.assertEqual(summary["stop_reason"], "first_case_checkpoint")

    def test_continue_requires_first_case_complete(self):
        p_cases, p_oracles = _patch_loaders()
        with p_cases, p_oracles, tempfile.TemporaryDirectory() as directory:
            with patch(
                "tcc_pilot.batch_supervisor.find_completed_result",
                return_value=None,
            ):
                with self.assertRaises(RuntimeError) as ctx:
                    run_main_batch(
                        ProjectPaths(ROOT),
                        confirm_spend=True,
                        continue_after_first_case=True,
                        reports_dir=Path(directory),
                        run_job_fn=lambda *a, **k: Path(directory),
                        evaluate_fn=lambda *a, **k: {},
                        skip_completed=True,
                        require_frozen=False,
                    )
            self.assertIn("primeiro caso", str(ctx.exception))

    def test_continue_terra_requires_luna_complete(self):
        p_cases, p_oracles = _patch_loaders()
        with p_cases, p_oracles, tempfile.TemporaryDirectory() as directory:
            with patch(
                "tcc_pilot.batch_supervisor.find_completed_result",
                return_value=None,
            ):
                with self.assertRaises(RuntimeError) as ctx:
                    run_main_batch(
                        ProjectPaths(ROOT),
                        confirm_spend=True,
                        continue_terra_only=True,
                        reports_dir=Path(directory),
                        run_job_fn=lambda *a, **k: Path(directory),
                        evaluate_fn=lambda *a, **k: {},
                        skip_completed=True,
                        require_frozen=False,
                    )
            self.assertIn("360 unidades Luna", str(ctx.exception))

    def test_global_budget_stops_before_luna(self):
        freeze = json.loads((ROOT / "config" / "main_sample_freeze_v1.0.json").read_text())
        prompts = freeze["environment"]["prompts_sha256"]
        p_cases, p_oracles = _patch_loaders()

        def fake_run(*_args, **_kwargs):
            raise AssertionError("não deve gastar Luna após o teto global")

        with p_cases, p_oracles, tempfile.TemporaryDirectory() as directory:
            with patch(
                "tcc_pilot.batch_supervisor.accumulated_canonical_tokens",
                return_value=780_000_000,
            ):
                reports = run_main_batch(
                    ProjectPaths(ROOT),
                    confirm_spend=True,
                    reports_dir=Path(directory),
                    run_job_fn=fake_run,
                    evaluate_fn=lambda *a, **k: {},
                    skip_completed=False,
                    require_frozen=False,
                )
            stopped = json.loads((Path(directory) / "batch-stopped.json").read_text())
        self.assertEqual(reports, [])
        self.assertEqual(stopped["reason"], "global_token_budget_exceeded")
        self.assertEqual(prompts, freeze["environment"]["prompts_sha256"])

    def test_draft_sample_cannot_execute(self):
        freeze = json.loads((ROOT / "config" / "main_sample_freeze_v1.0.json").read_text())
        draft = dict(freeze)
        draft["experimental_sample_frozen"] = False
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as handle:
            json.dump(draft, handle)
            draft_path = Path(handle.name)
        try:
            with tempfile.TemporaryDirectory() as directory:
                with self.assertRaises(RuntimeError) as ctx:
                    run_main_batch(
                        ProjectPaths(ROOT),
                        confirm_spend=True,
                        freeze_path=draft_path,
                        reports_dir=Path(directory),
                        require_frozen=True,
                        skip_completed=False,
                        run_job_fn=lambda *a, **k: (_ for _ in ()).throw(AssertionError("Luna")),
                        evaluate_fn=lambda *a, **k: {},
                    )
            self.assertIn("draft", str(ctx.exception).lower())
        finally:
            draft_path.unlink(missing_ok=True)

    def test_dry_run_writes_780_unique_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            reports = run_main_batch(
                ProjectPaths(ROOT),
                confirm_spend=False,
                dry_run=True,
                reports_dir=Path(directory),
            )
            payload = json.loads((Path(directory) / "dry-run-ids.json").read_text())
        self.assertEqual(reports, [])
        self.assertEqual(payload["count"], 780)
        self.assertEqual(len(set(payload["unit_ids"])), 780)


if __name__ == "__main__":
    unittest.main()
