from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

from tcc_pilot.cursor_runner import SETTLE_BACKOFF_SECONDS, _usage_totals
from tcc_pilot.domain import ModelConfig, ProjectPaths
from tcc_pilot.records import CostRecord, sum_cost, PhaseRecord
from tcc_pilot.tool_probe import (
    PROBE_TOOLS,
    build_probe_agent_options,
    build_probe_custom_tools,
    run_tool_probe,
)


class FakeCustomTool:
    def __init__(self, execute, description=None, input_schema=None):
        self.execute = execute
        self.description = description
        self.input_schema = input_schema


class FakeRun:
    def __init__(self, observed, nonce):
        self.id = "probe-run"
        self.result = "OK"
        self._observed = observed
        self._nonce = nonce

    def messages(self):
        # Simulate the model calling the probe tool via the registered execute path.
        tool = build_probe_custom_tools(self._observed, custom_tool_factory=FakeCustomTool)[
            "probe_custom_tool"
        ]
        tool.execute({"nonce": self._nonce}, None)
        return []

    def wait(self):
        return SimpleNamespace(
            status="finished",
            duration_ms=5,
            usage=SimpleNamespace(
                input_tokens=3,
                output_tokens=1,
                cache_read_tokens=0,
                cache_write_tokens=0,
                total_tokens=4,
                reasoning_tokens=None,
            ),
            result="OK",
        )


class FakeProbeAgent:
    def __init__(self, options, observed, nonce):
        self.options = options
        self.agent_id = "probe-agent"
        self._observed = observed
        self._nonce = nonce

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def send(self, prompt):
        self.prompt = prompt
        return FakeRun(self._observed, self._nonce)

    def get_usage(self):
        return SimpleNamespace(
            cost=SimpleNamespace(raw_cost_cents=12.0, charged_cents=0.0)
        )


class ToolProbeMockTests(unittest.TestCase):
    def test_probe_options_offer_only_mcp_and_setting_sources_none(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            observed: dict[str, str] = {}
            model = ModelConfig("luna", "gpt-5.6-luna", {}, True, "test")
            options = build_probe_agent_options(root, model, observed)
            self.assertEqual(set(options.tools), set(PROBE_TOOLS))
            self.assertEqual(set(options.tools), {"mcp"})
            self.assertIsNone(options.local.setting_sources)
            self.assertIn("probe_custom_tool", options.local.custom_tools)

    def test_run_tool_probe_success_with_mocked_agent(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "config").mkdir()
            (root / "config" / "experiment.json").write_text("{}", encoding="utf-8")
            paths = ProjectPaths(root)
            model = ModelConfig("luna", "gpt-5.6-luna", {}, True, "test")
            nonce = "abc123nonce"

            def factory(options):
                # Capture the same observed dict used when options were built.
                # Re-build is not needed: run_tool_probe builds options then create(options).
                # We need the observed dict from inside run_tool_probe — inject via execute.
                # The factory receives options whose custom tool closes over observed.
                tool = options.local.custom_tools["probe_custom_tool"]

                class Agent:
                    def __enter__(self_inner):
                        return self_inner

                    def __exit__(self_inner, *args):
                        return False

                    def send(self_inner, prompt):
                        self_inner.prompt = prompt
                        tool.execute({"nonce": nonce}, None)
                        return FakeRun({}, nonce)

                    def get_usage(self_inner):
                        return SimpleNamespace(
                            cost=SimpleNamespace(raw_cost_cents=25.0, charged_cents=0.0)
                        )

                return Agent()

            # Patch FakeRun.messages to no-op so we don't double-call; execute already done in send.
            with patch.object(FakeRun, "messages", lambda self: []):
                result = run_tool_probe(paths, model, agent_factory=factory, nonce=nonce)
            self.assertTrue(result.success)
            self.assertEqual(result.classification, "infrastructure_preflight")
            self.assertEqual(result.observed_nonce, nonce)
            self.assertTrue(result.cost.settled)
            self.assertEqual(result.cost.raw_cost_usd, 0.25)
            self.assertEqual(result.cost.charged_usd, 0.0)


class SettlementTests(unittest.TestCase):
    def test_usage_totals_keeps_null_when_unsettled(self):
        agent = SimpleNamespace(get_usage=lambda: SimpleNamespace(cost=None))
        with patch("tcc_pilot.cursor_runner.time.sleep") as sleep:
            raw, charged, settled = _usage_totals(agent, settle=True)
        self.assertIsNone(raw)
        self.assertIsNone(charged)
        self.assertFalse(settled)
        self.assertEqual(
            [call.args[0] for call in sleep.call_args_list],
            list(SETTLE_BACKOFF_SECONDS),
        )

    def test_sum_cost_preserves_null_when_any_phase_unsettled(self):
        phases = [
            PhaseRecord(1, "a", cost=CostRecord(0.1, 0.0, True)),
            PhaseRecord(2, "b", cost=CostRecord(None, None, False)),
        ]
        total = sum_cost(phases)
        self.assertFalse(total.settled)
        self.assertIsNone(total.raw_cost_usd)
        self.assertIsNone(total.charged_usd)
