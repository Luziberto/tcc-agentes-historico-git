from types import SimpleNamespace
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tcc_pilot.cursor_runner import _execute_phase
from tcc_pilot.records import PhaseRecord, TokenRecord, service_total_tokens
from tcc_pilot.token_budget import (
    TOKEN_STOP_METRIC_INPUT_PLUS_OUTPUT,
    TokenStopController,
    TokenStopThresholdExceeded,
    message_usage_delta,
    usage_sdk_total_tokens,
    usage_service_total_tokens,
    usage_total_tokens,
)


# A-rep1 counted job (real-case-01 / A under v1.2) — panel-reconciled components.
A_REP1_USAGE = {
    "input_tokens": 645_450,
    "output_tokens": 5_766,
    "cache_read_tokens": 587_850,
    "cache_write_tokens": 57_558,
    "total_tokens": 1_296_624,
}


class TokenBudgetUnitTests(unittest.TestCase):
    def test_a_rep1_canonical_service_total_is_exactly_651216(self):
        self.assertEqual(usage_service_total_tokens(A_REP1_USAGE), 651_216)
        self.assertEqual(
            A_REP1_USAGE["input_tokens"] + A_REP1_USAGE["output_tokens"],
            651_216,
        )
        # Cache already inside input — must not be added again for panel compare.
        self.assertEqual(
            A_REP1_USAGE["input_tokens"],
            A_REP1_USAGE["cache_read_tokens"]
            + A_REP1_USAGE["cache_write_tokens"]
            + 42,
        )
        self.assertEqual(
            usage_sdk_total_tokens(A_REP1_USAGE),
            651_216
            + A_REP1_USAGE["cache_write_tokens"]
            + A_REP1_USAGE["cache_read_tokens"],
        )
        self.assertEqual(usage_sdk_total_tokens(A_REP1_USAGE), 1_296_624)
        # No fixed 2× assumption: ratio is cache-dependent.
        self.assertNotEqual(
            usage_sdk_total_tokens(A_REP1_USAGE) / usage_service_total_tokens(A_REP1_USAGE),
            2.0,
        )

    def test_service_total_ignores_sdk_total_tokens_field(self):
        usage = SimpleNamespace(
            input_tokens=10,
            output_tokens=5,
            cache_read_tokens=2,
            cache_write_tokens=1,
            total_tokens=99,
        )
        self.assertEqual(usage_service_total_tokens(usage), 15)
        self.assertEqual(usage_total_tokens(usage), 15)
        self.assertEqual(usage_sdk_total_tokens(usage), 99)

    def test_usage_total_sums_input_plus_output_only(self):
        usage = {
            "input_tokens": 10,
            "output_tokens": 5,
            "cache_read_tokens": 2,
            "cache_write_tokens": 3,
        }
        self.assertEqual(usage_service_total_tokens(usage), 15)

    def test_message_usage_delta_uses_input_plus_output(self):
        msg = SimpleNamespace(
            type="usage",
            usage=SimpleNamespace(
                input_tokens=40,
                output_tokens=10,
                cache_read_tokens=30,
                cache_write_tokens=5,
                total_tokens=85,
            ),
        )
        self.assertEqual(message_usage_delta(msg), 50)
        self.assertEqual(message_usage_delta(SimpleNamespace(type="tool_call")), 0)

    def test_controller_blocks_next_phase_after_threshold(self):
        ctl2 = TokenStopController(threshold=100, job_tokens=100)
        self.assertFalse(ctl2.may_start_phase(2))
        self.assertTrue(ctl2.triggered)
        self.assertEqual(ctl2.cancelled_at_phase, 2)
        self.assertEqual(ctl2.metric, TOKEN_STOP_METRIC_INPUT_PLUS_OUTPUT)

    def test_controller_cancels_run_and_raises_on_service_total(self):
        class FakeRun:
            def __init__(self):
                self.cancelled = False

            def cancel(self):
                self.cancelled = True

        run = FakeRun()
        ctl = TokenStopController(threshold=50)
        with self.assertRaises(TokenStopThresholdExceeded):
            ctl.on_stream_message(
                {
                    "type": "usage",
                    "usage": {
                        "input_tokens": 40,
                        "output_tokens": 20,
                        "cache_read_tokens": 30,
                        "cache_write_tokens": 5,
                        "total_tokens": 95,
                    },
                },
                phase_index=3,
                run=run,
            )
        self.assertTrue(run.cancelled)
        self.assertTrue(ctl.triggered)
        self.assertEqual(ctl.cancelled_at_phase, 3)
        self.assertEqual(ctl.job_tokens, 60)
        self.assertEqual(ctl.job_sdk_tokens, 95)

    def test_commit_phase_result_usage_fills_missing_stream_delta(self):
        ctl = TokenStopController(threshold=10_000, job_tokens=100, phase_stream_tokens=40)
        ctl.commit_phase_result_usage(
            SimpleNamespace(input_tokens=70, output_tokens=20, total_tokens=200)
        )
        self.assertEqual(ctl.job_tokens, 150)  # +50 missing (90-40)
        self.assertEqual(ctl.phase_stream_tokens, 0)

    def test_token_record_service_total_helper(self):
        tokens = TokenRecord(
            input_tokens=645_450,
            output_tokens=5_766,
            cache_read_tokens=587_850,
            cache_write_tokens=57_558,
            total_tokens=1_296_624,
        )
        self.assertEqual(service_total_tokens(tokens), 651_216)


class ExecutePhaseTokenStopTests(unittest.TestCase):
    def test_execute_phase_cancels_on_stream_usage_threshold(self):
        class FakeRun:
            def __init__(self):
                self.id = "run-stop"
                self.result = "partial"
                self.cancel_calls = 0

            def messages(self):
                yield SimpleNamespace(type="assistant")
                yield SimpleNamespace(
                    type="usage",
                    usage=SimpleNamespace(
                        input_tokens=70,
                        output_tokens=10,
                        cache_read_tokens=50,
                        total_tokens=140,
                    ),
                )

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
        self.assertEqual(ctl.job_tokens, 80)


if __name__ == "__main__":
    unittest.main()
