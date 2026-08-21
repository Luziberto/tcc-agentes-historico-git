from pathlib import Path
import unittest

from tcc_pilot.config import load_experiment, load_models, load_public_cases
from tcc_pilot.domain import ProjectPaths


ROOT = Path(__file__).resolve().parents[1]


class ConfigTests(unittest.TestCase):
    def test_design_is_exactly_two_by_two(self):
        config = load_experiment(ProjectPaths(ROOT))
        self.assertEqual(set(config.conditions), {"A", "B", "C", "D"})
        self.assertEqual(config.conditions["A"].context, "snapshot")
        self.assertEqual(config.conditions["D"].orchestration, "multi")

    def test_sample_model_and_case_load(self):
        paths = ProjectPaths(ROOT)
        self.assertIn("luna", load_models(paths))
        self.assertFalse(load_public_cases(paths)["toy-path-policy"].counts_toward_article)
