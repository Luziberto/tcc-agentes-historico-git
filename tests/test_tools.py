from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest

from tcc_pilot.agent_tools import ControlledTools, ToolPolicyError
from tcc_pilot.domain import Condition, PublicCase


class FakeDocker:
    def run_tests(self, case, tests_dir, image):
        return SimpleNamespace(exit_code=1, passed=False, timed_out=False, stdout="FAIL", stderr="")


def make_case() -> PublicCase:
    return PublicCase(
        id="x",
        language="python",
        source_dataset="test",
        enabled=True,
        counts_toward_article=False,
        generated_tests_dir=".tcc_generated_tests",
        vulnerable_image="v",
        fixed_image="f",
        test_command=("python", "-m", "unittest"),
        task="x",
    )


class ToolTests(unittest.TestCase):
    def test_write_is_phase_gated_and_confined(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tools = ControlledTools(root, make_case(), Condition("A", "single", "snapshot"), FakeDocker())
            with self.assertRaises(ToolPolicyError):
                tools.write_test_file({"path": "test_x.py", "content": "pass"})
            tools.enable_writes()
            tools.write_test_file({"path": "test_x.py", "content": "def test_x(): pass\n"})
            self.assertTrue((root / ".tcc_generated_tests" / "test_x.py").is_file())
            with self.assertRaises(ToolPolicyError):
                tools.write_test_file({"path": "../production.py", "content": "bad"})

    def test_snapshot_condition_has_no_history_tool(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tools = ControlledTools(root, make_case(), Condition("A", "single", "snapshot"), FakeDocker())
            with self.assertRaises(ToolPolicyError):
                tools.git_history({"operation": "log"})
