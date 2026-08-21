from pathlib import Path
import json
import unittest

from tcc_pilot.config import load_models
from tcc_pilot.domain import ProjectPaths

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_LUNA_PARAMS = {
    "context": "1m",
    "reasoning": "medium",
    "fast": "false",
}


class LunaParamsPinTests(unittest.TestCase):
    def test_luna_params_explicitly_pinned_to_catalog_default(self):
        raw = json.loads((ROOT / "config" / "models.json").read_text(encoding="utf-8"))
        luna = next(item for item in raw["models"] if item["label"] == "luna")
        self.assertEqual(luna["model_id"], "gpt-5.6-luna")
        self.assertEqual(luna["params"], REQUIRED_LUNA_PARAMS)
        # All three keys must be present explicitly (not omitted / not empty dict).
        self.assertIn("context", luna["params"])
        self.assertIn("reasoning", luna["params"])
        self.assertIn("fast", luna["params"])

    def test_load_models_exposes_pinned_params(self):
        models = load_models(ProjectPaths(ROOT))
        self.assertEqual(models["luna"].params, REQUIRED_LUNA_PARAMS)

    def test_v1_4_evidence_matches_pin(self):
        evidence = json.loads(
            (ROOT / "config" / "evidence" / "luna_variant_v1.4.json").read_text(encoding="utf-8")
        )
        self.assertEqual(evidence["harness_params"], REQUIRED_LUNA_PARAMS)
        self.assertTrue(evidence["default_variant"]["is_default"])
        self.assertEqual(len(evidence["catalog_sha256"]), 64)
