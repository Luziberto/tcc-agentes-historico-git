from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest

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
            report, raw, charged = _execute_phase(
                agent,
                "prompt body",
                phase,
                Path(directory),
                0.0,
                0.0,
            )
        self.assertEqual(report, "phase report")
        self.assertEqual(raw, 0.0)
        self.assertEqual(charged, 0.0)
        self.assertEqual(len(agent.send_calls), 1)
        args, kwargs = agent.send_calls[0]
        self.assertEqual(args, ("prompt body",))
        self.assertNotIn("idempotency_key", kwargs)
        self.assertEqual(kwargs, {})
