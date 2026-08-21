from pathlib import Path
import json
import unittest

from tcc_pilot.config import load_experiment, load_models
from tcc_pilot.domain import ProjectPaths
from tcc_pilot.token_budget import usage_service_total_tokens

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_LUNA_PARAMS = {
    "context": "1m",
    "reasoning": "medium",
    "fast": "false",
}


class LunaParamsPinTests(unittest.TestCase):
    def test_luna_model_id_and_explicit_params(self):
        raw = json.loads((ROOT / "config" / "models.json").read_text(encoding="utf-8"))
        luna = next(item for item in raw["models"] if item["label"] == "luna")
        self.assertEqual(luna["model_id"], "gpt-5.6-luna")
        self.assertEqual(luna["params"]["context"], "1m")
        self.assertEqual(luna["params"]["reasoning"], "medium")
        self.assertEqual(luna["params"]["fast"], "false")
        self.assertEqual(luna["params"], REQUIRED_LUNA_PARAMS)
        self.assertNotEqual(luna["params"], {})

    def test_load_models_exposes_pinned_params(self):
        models = load_models(ProjectPaths(ROOT))
        self.assertEqual(models["luna"].params, REQUIRED_LUNA_PARAMS)

    def test_config_no_longer_depends_on_empty_catalog_default(self):
        """Harness config must carry the three params explicitly."""
        luna = load_models(ProjectPaths(ROOT))["luna"]
        for key in ("context", "reasoning", "fast"):
            self.assertIn(key, luna.params)
            self.assertTrue(str(luna.params[key]).strip())

    def test_canonical_total_remains_input_plus_output(self):
        usage = {
            "input_tokens": 645_450,
            "output_tokens": 5_766,
            "cache_read_tokens": 587_850,
            "cache_write_tokens": 57_558,
            "total_tokens": 1_296_624,
        }
        self.assertEqual(usage_service_total_tokens(usage), 651_216)

    def test_token_stop_threshold_remains_two_million_canonical(self):
        exp = load_experiment(ProjectPaths(ROOT))
        raw = json.loads((ROOT / "config" / "experiment.json").read_text(encoding="utf-8"))
        self.assertEqual(raw.get("token_stop_metric"), "input_plus_output")
        self.assertEqual(raw.get("token_stop_threshold"), 2_000_000)
        self.assertEqual(raw.get("max_total_tokens_per_job"), 2_000_000)
        self.assertEqual(raw.get("baseline_tag"), "experiment-baseline-v1.4")

    def test_v1_4_evidence_matches_pin_and_panel(self):
        evidence = json.loads(
            (ROOT / "config" / "evidence" / "luna_variant_v1.4.json").read_text(encoding="utf-8")
        )
        self.assertEqual(evidence["harness_params"], REQUIRED_LUNA_PARAMS)
        self.assertTrue(evidence["default_variant"]["is_default"])
        self.assertEqual(len(evidence["catalog_sha256"]), 64)
        self.assertEqual(evidence["panel_observations"]["model_label"], "gpt-5.6-luna-medium")
        self.assertEqual(evidence["panel_observations"]["max_mode"], "No")
