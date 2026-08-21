from types import SimpleNamespace
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tcc_pilot.cursor_runner import _execute_phase
from tcc_pilot.records import PhaseRecord
from tcc_pilot.token_budget import (
    TokenStopController,
    TokenStopThresholdExceeded,
    message_usage_delta,
    usage_total_tokens,
)


class TokenBudgetUnitTests(unittest.TestCase):
    def test_usage_total_prefers_total_tokens(self):
        usage = SimpleNamespace(
            input_tokens=10,
            output_tokens=5,
            cache_read_tokens=2,
            cache_write_tokens=1,
            total_tokens=99,
        )
        self.assertEqual(usage_total_tokens(usage), 99)

    def test_usage_total_sums_components_when_total_missing(self):
        usage = {
            "input_tokens": 10,
            "output_tokens": 5,
            "cache_read_tokens": 2,
            "cache_write_tokens": 3,
        }
        self.assertEqual(usage_total_tokens(usage), 20)

    def test_message_usage_delta_only_for_usage_type(self):
        msg = SimpleNamespace(type="usage", usage=SimpleNamespace(total_tokens=40))
        self.assertEqual(message_usage_delta(msg), 40)
        self.assertEqual(message_usage_delta(SimpleNamespace(type="tool_call")), 0)

    def test_controller_blocks_next_phase_after_threshold(self):
        ctl2 = TokenStopController(threshold=100, job_tokens=100)
        self.assertFalse(ctl2.may_start_phase(2))
        self.assertTrue(ctl2.triggered)
        self.assertEqual(ctl2.cancelled_at_phase, 2)

    def test_controller_cancels_run_and_raises(self):
        class FakeRun:
            def __init__(self):
                self.cancelled = False

            def cancel(self):
                self.cancelled = True

        run = FakeRun()
        ctl = TokenStopController(threshold=50)
        with self.assertRaises(TokenStopThresholdExceeded):
            ctl.on_stream_message(
                {"type": "usage", "usage": {"total_tokens": 60}},
                phase_index=3,
                run=run,
            )
        self.assertTrue(run.cancelled)
        self.assertTrue(ctl.triggered)
        self.assertEqual(ctl.cancelled_at_phase, 3)
        self.assertGreaterEqual(ctl.job_tokens, 60)

    def test_commit_phase_result_usage_fills_missing_stream_delta(self):
        ctl = TokenStopController(threshold=10_000, job_tokens=100, phase_stream_tokens=40)
        ctl.commit_phase_result_usage(SimpleNamespace(total_tokens=90))
        self.assertEqual(ctl.job_tokens, 150)  # +50 missing
        self.assertEqual(ctl.phase_stream_tokens, 0)


class ExecutePhaseTokenStopTests(unittest.TestCase):
    def test_execute_phase_cancels_on_stream_usage_threshold(self):
        class FakeRun:
            def __init__(self):
                self.id = "run-stop"
                self.result = "partial"
                self.cancel_calls = 0

            def messages(self):
                yield SimpleNamespace(type="assistant")
                yield SimpleNamespace(type="usage", usage=SimpleNamespace(total_tokens=80))

            def cancel(self):
                self.cancel_calls += 1

            def wait(self):
                raise AssertionError("wait should not be reached after token stop")

            def conversation_json(self):
                return "{}"

        class FakeAgent:
            agent_id = "agent-stop"

            def send(self, *args, **kwargs):
                return FakeRun()

            def get_usage(self):
                return SimpleNamespace(cost=None)

        agent = FakeAgent()
        phase = PhaseRecord(index=2, role="security_analyst")
        ctl = TokenStopController(threshold=50)
        with tempfile.TemporaryDirectory() as directory:
            with patch("tcc_pilot.cursor_runner.time.sleep"):
                with self.assertRaises(TokenStopThresholdExceeded):
                    _execute_phase(
                        agent,
                        "prompt",
                        phase,
                        Path(directory),
                        None,
                        None,
                        token_stop=ctl,
                    )
        self.assertEqual(phase.status, "cancelled")
        self.assertEqual(phase.error_type, "TokenStopThresholdExceeded")
        self.assertTrue(ctl.triggered)
        self.assertEqual(ctl.cancelled_at_phase, 2)


if __name__ == "__main__":
    unittest.main()
