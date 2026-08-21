from pathlib import Path
import tempfile
import unittest

from tcc_pilot.evaluator import scan_test_policy


class EvaluatorTests(unittest.TestCase):
    def test_policy_scanner_flags_version_sniffing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "test_bad.py").write_text("import importlib.metadata\n", encoding="utf-8")
            findings = scan_test_policy(root)
            self.assertEqual({item["rule"] for item in findings}, {"version_sniffing"})

    def test_policy_scanner_accepts_behavioral_assertion(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "test_ok.py").write_text(
                "def test_ok():\n    assert 1 + 1 == 2\n", encoding="utf-8"
            )
            self.assertEqual(scan_test_policy(root), [])
