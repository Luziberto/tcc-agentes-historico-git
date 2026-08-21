from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest

from tcc_pilot.agent_tools import ControlledTools, ToolPolicyError
from tcc_pilot.cursor_runner import (
    CONTROLLED_BUILTIN_TOOLS,
    CONTROLLED_DISALLOWED_TOOLS,
    build_agent_options,
)
from tcc_pilot.domain import Condition, ModelConfig, PublicCase
from tcc_pilot.tool_probe import assert_controlled_tool_policy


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


def make_model() -> ModelConfig:
    return ModelConfig(
        label="luna",
        model_id="gpt-5.6-luna",
        params={},
        enabled=True,
        use="test",
    )


class AgentOptionsContractTests(unittest.TestCase):
    def test_controlled_allowlist_includes_mcp_and_blocks_shell_family(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for code, context, expected_extra in (
                ("A", "snapshot", set()),
                ("B", "history", {"git_history"}),
                ("C", "snapshot", set()),
                ("D", "history", {"git_history"}),
            ):
                condition = Condition(code, "single" if code in {"A", "B"} else "multi", context)
                controlled = ControlledTools(root, make_case(), condition, FakeDocker())
                options = build_agent_options(
                    root,
                    make_model(),
                    controlled.as_cursor_custom_tools(),
                )
                self.assertEqual(set(options.tools), set(CONTROLLED_BUILTIN_TOOLS))
                self.assertEqual(set(options.tools), {"read", "grep", "glob", "ls", "mcp"})
                self.assertIn("shell", options.disallowed_tools)
                self.assertIn("task", options.disallowed_tools)
                self.assertIn("webSearch", options.disallowed_tools)
                self.assertEqual(set(CONTROLLED_DISALLOWED_TOOLS), set(options.disallowed_tools))
                self.assertIsNone(options.local.setting_sources)
                assert_controlled_tool_policy(options)

                names = set(options.local.custom_tools)
                expected = {"write_test_file", "run_candidate_tests"} | expected_extra
                self.assertEqual(names, expected)

    def test_writes_denied_until_phase_four_and_confined(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tools = ControlledTools(root, make_case(), Condition("A", "single", "snapshot"), FakeDocker())
            with self.assertRaises(ToolPolicyError):
                tools.write_test_file({"path": "test_x.py", "content": "pass"})
            with self.assertRaises(ToolPolicyError):
                tools.run_candidate_tests({})
            tools.enable_writes()
            tools.write_test_file({"path": "test_x.py", "content": "def test_x():\n    pass\n"})
            self.assertTrue((root / ".tcc_generated_tests" / "test_x.py").is_file())
            with self.assertRaises(ToolPolicyError):
                tools.write_test_file({"path": "../production.py", "content": "bad"})
