"""Sol extension amendment: selection, cohort, quota, budget inclusion, sol segment."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tcc_pilot.batch_supervisor import BatchUnit, run_main_batch, run_sol_extension_batch
from tcc_pilot.domain import ProjectPaths
from tcc_pilot.global_budget import accumulated_canonical_tokens
from tcc_pilot.main_queue import (
    LUNA_TERRA_UNIT_COUNT,
    SOL_UNIT_COUNT,
    load_main_queue,
    sol_segment,
)
from tcc_pilot.sol_extension import (
    EXPECTED_EXT1_CASE_IDS,
    EXPECTED_EXT2_CASE_IDS,
    EXPECTED_EXTENSION_CASE_IDS,
    assert_extension_config_matches_algorithm,
    classify_cohort,
    expand_sol_units_for_cases,
    extension_unit_ids_from_config,
    load_sol_extension_config,
    original_unit_ids_from_queue,
    primary_cwe,
    quota_allows_next_block,
    select_extension_case_ids,
)

ROOT = Path(__file__).resolve().parents[1]
FREEZE = ROOT / "config" / "main_sample_freeze_v1.0.json"
EXT_CFG = ROOT / "config" / "sol_extension_v1.0.json"


class SolExtensionSelectionTests(unittest.TestCase):
    def test_locked_extension_case_list_and_blocks(self):
        freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
        config = load_sol_extension_config(EXT_CFG)
        selected = select_extension_case_ids(freeze)
        self.assertEqual(selected, list(EXPECTED_EXTENSION_CASE_IDS))
        self.assertEqual(selected[:5], list(EXPECTED_EXT1_CASE_IDS))
        self.assertEqual(selected[5:], list(EXPECTED_EXT2_CASE_IDS))
        assert_extension_config_matches_algorithm(config, freeze)

    def test_primary_cwe_is_expected_cwe_private(self):
        freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
        case28 = next(c for c in freeze["cases"] if c["id"] == "main-case-28")
        self.assertEqual(primary_cwe(case28), "CWE-20")

    def test_quota_gate_formula(self):
        self.assertTrue(quota_allows_next_block(uso_atual_pct=50, consumo_pct_bloco_anterior=20))
        # 50 + 1.1*32 = 85.2 > 85
        self.assertFalse(quota_allows_next_block(uso_atual_pct=50, consumo_pct_bloco_anterior=32))
        self.assertTrue(quota_allows_next_block(uso_atual_pct=50, consumo_pct_bloco_anterior=31.8))


class SolSegmentEquivalenceTests(unittest.TestCase):
    def test_continue_sol_only_ids_match_frozen_tail(self):
        queue = load_main_queue(FREEZE)
        segment = sol_segment(queue)
        self.assertEqual(len(segment), SOL_UNIT_COUNT)
        self.assertEqual([u.unit_id for u in segment], [u.unit_id for u in queue[-SOL_UNIT_COUNT:]])
        self.assertEqual(queue.index(segment[0]), LUNA_TERRA_UNIT_COUNT * 2)
        self.assertTrue(all(u.model == "sol" for u in segment))
        # prompts / model pin unchanged vs freeze
        freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
        self.assertEqual(
            [u.case_id for u in segment[::12]],
            freeze["sol_stratification"]["case_ids"],
        )


class CohortAggregatorTests(unittest.TestCase):
    def test_classify_without_rewriting_records(self):
        freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
        config = load_sol_extension_config(EXT_CFG)
        queue = load_main_queue(FREEZE)
        all_ids = [str(c["id"]) for c in freeze["cases"]]
        original = original_unit_ids_from_queue(queue)
        extension = extension_unit_ids_from_config(config, all_case_ids_in_order=all_ids)
        self.assertEqual(len(original), 780)
        self.assertEqual(len(extension), 120)
        self.assertFalse(original & extension)
        luna_id = next(u.unit_id for u in queue if u.model == "luna")
        sol_orig = next(u.unit_id for u in queue if u.model == "sol")
        sol_ext = next(iter(extension))
        self.assertEqual(classify_cohort(luna_id, original_ids=original, extension_ids=extension), "original")
        self.assertEqual(classify_cohort(sol_orig, original_ids=original, extension_ids=extension), "original")
        self.assertEqual(classify_cohort(sol_ext, original_ids=original, extension_ids=extension), "extension")
        self.assertIsNone(classify_cohort("nope", original_ids=original, extension_ids=extension))


class ExtensionBudgetInclusionTests(unittest.TestCase):
    def test_extension_result_dir_counts_in_global_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            results = root / "results" / "main"
            # pretend original spend
            d1 = results / "20260101T000000Z-main-case-01-A-luna-r1-aaaaaaaa"
            d1.mkdir(parents=True)
            (d1 / "record.json").write_text(
                json.dumps({"service_total_tokens": 1000}),
                encoding="utf-8",
            )
            # extension-style dir under same results/main
            d2 = results / "20260101T010000Z-main-case-02-A-sol-r1-bbbbbbbb"
            d2.mkdir(parents=True)
            (d2 / "record.json").write_text(
                json.dumps(
                    {
                        "service_total_tokens": 2500,
                        "cohort": "extension",
                        "sol_extension_block": "ext1",
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(accumulated_canonical_tokens(results), 3500)

    def test_extension_runner_stops_on_global_cap(self):
        freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
        prompts = freeze["environment"]["prompts_sha256"]

        def fake_case(*_a, **_k):
            raise AssertionError("should not run jobs when budget exhausted")

        with tempfile.TemporaryDirectory() as directory:
            with patch(
                "tcc_pilot.batch_supervisor.accumulated_canonical_tokens",
                return_value=780_000_000,
            ), patch(
                "tcc_pilot.batch_supervisor.load_public_cases",
                side_effect=fake_case,
            ):
                reports = run_sol_extension_batch(
                    ProjectPaths(ROOT),
                    block="ext1",
                    confirm_spend=True,
                    reports_dir=Path(directory),
                    uso_atual_pct=40.0,
                    consumo_pct_bloco_anterior=10.0,
                    skip_completed=False,
                )
            self.assertEqual(reports, [])
            stopped = json.loads((Path(directory) / "batch-stopped.json").read_text())
            self.assertEqual(stopped["reason"], "global_token_budget_exceeded")


class ContinueSolRequiresPrefixTests(unittest.TestCase):
    def test_continue_sol_requires_luna_terra(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch(
                "tcc_pilot.batch_supervisor.find_completed_result",
                return_value=None,
            ), patch(
                "tcc_pilot.batch_supervisor.load_public_cases",
                return_value=[],
            ), patch(
                "tcc_pilot.batch_supervisor.load_oracles",
                return_value=[],
            ), patch(
                "tcc_pilot.batch_supervisor.load_models",
                return_value=[],
            ):
                with self.assertRaises(RuntimeError) as ctx:
                    run_main_batch(
                        ProjectPaths(ROOT),
                        confirm_spend=True,
                        continue_sol_only=True,
                        reports_dir=Path(directory),
                        require_frozen=False,
                        skip_completed=True,
                    )
            self.assertIn("Luna+Terra", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
