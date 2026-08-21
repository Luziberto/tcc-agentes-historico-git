from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

from tcc_pilot.cursor_runner import _execute_phase
from tcc_pilot.records import PhaseRecord


class FakeRun:
    def __init__(self):
        self.id = "run-1"
        self.result = "phase report"

    def messages(self):
        return []

    def wait(self):
        return SimpleNamespace(status="finished", duration_ms=12, usage=None, result="phase report")

    def conversation_json(self):
        return "{}"


class FakeAgent:
    def __init__(self):
        self.agent_id = "agent-1"
        self.send_calls: list[tuple[tuple, dict]] = []

    def send(self, *args, **kwargs):
        self.send_calls.append((args, kwargs))
        return FakeRun()

    def get_usage(self):
        return SimpleNamespace(cost=None)


class SendCallTests(unittest.TestCase):
    def test_execute_phase_sends_prompt_without_idempotency_key(self):
        agent = FakeAgent()
        phase = PhaseRecord(index=1, role="explorer")
        with tempfile.TemporaryDirectory() as directory:
            with patch("tcc_pilot.cursor_runner.time.sleep"):
                report, raw, charged = _execute_phase(
                    agent,
                    "prompt body",
                    phase,
                    Path(directory),
                    None,
                    None,
                )
        self.assertEqual(report, "phase report")
        self.assertIsNone(raw)
        self.assertIsNone(charged)
        self.assertFalse(phase.cost.settled)
        self.assertIsNone(phase.cost.raw_cost_usd)
        self.assertIsNone(phase.cost.charged_usd)
        self.assertEqual(len(agent.send_calls), 1)
        args, kwargs = agent.send_calls[0]
        self.assertEqual(args, ("prompt body",))
        self.assertNotIn("idempotency_key", kwargs)
        self.assertEqual(kwargs, {})
