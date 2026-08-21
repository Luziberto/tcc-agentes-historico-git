"""Job-level token stop threshold helpers (no native SDK max_tokens).

Cursor SDK exposes per-turn usage on stream messages (`type == \"usage\"`)
and `run.cancel()`. There is no SendOptions budget field, so the harness
accumulates reported totals and cancels when the threshold is reached.

Canonical stop metric (v1.3+): ``input_tokens + output_tokens``
(``token_stop_metric=input_plus_output``). This matches the Cursor panel
\"Total Tokens\" line. SDK ``total_tokens`` often equals
service_total + cache_write + cache_read because cache components are
already folded into ``input_tokens``; do **not** use SDK total for the
stop threshold or for panel reconciliation. Preserve SDK total only as
an audit field.

Because usage events arrive at turn end, a stop may overshoot the nominal
threshold by up to one turn.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

TOKEN_STOP_METRIC_INPUT_PLUS_OUTPUT = "input_plus_output"


class TokenStopThresholdExceeded(RuntimeError):
    """Raised when the job token_stop_threshold is reached or exceeded."""


def _attr_or_key(usage: Any, *names: str) -> Any:
    if usage is None:
        return None
    if isinstance(usage, dict):
        for name in names:
            if usage.get(name) is not None:
                return usage.get(name)
        return None
    for name in names:
        value = getattr(usage, name, None)
        if value is not None:
            return value
    return None


def usage_input_tokens(usage: Any) -> int:
    return int(_attr_or_key(usage, "input_tokens", "inputTokens") or 0)


def usage_output_tokens(usage: Any) -> int:
    return int(_attr_or_key(usage, "output_tokens", "outputTokens") or 0)


def usage_service_total_tokens(usage: Any) -> int:
    """Canonical consumption vs panel: input_tokens + output_tokens.

    Cache read/write are decompositions already reflected in input_tokens
    and must not be added again.
    """
    return usage_input_tokens(usage) + usage_output_tokens(usage)


def usage_sdk_total_tokens(usage: Any) -> int:
    """Native SDK ``total_tokens`` when present (audit only; may double-count cache)."""
    total = _attr_or_key(usage, "total_tokens", "totalTokens")
    if total is not None:
        return int(total)
    # Fallback without inventing a doubled sum: same as service total.
    return usage_service_total_tokens(usage)


def usage_total_tokens(usage: Any) -> int:
    """Backward-compatible alias for the canonical stop / panel metric."""
    return usage_service_total_tokens(usage)


def message_usage_delta(message: Any) -> int:
    """Extract canonical (input+output) token delta from a usage stream message."""
    if message is None:
        return 0
    msg_type = getattr(message, "type", None)
    if msg_type is None and isinstance(message, dict):
        msg_type = message.get("type")
    if msg_type != "usage":
        return 0
    usage = getattr(message, "usage", None)
    if usage is None and isinstance(message, dict):
        usage = message.get("usage")
    return usage_service_total_tokens(usage)


@dataclass
class TokenStopController:
    """Accumulate canonical job tokens and decide when to cancel / block phases."""

    threshold: int
    metric: str = TOKEN_STOP_METRIC_INPUT_PLUS_OUTPUT
    job_tokens: int = 0
    job_sdk_tokens: int = 0
    triggered: bool = False
    cancelled_at_phase: int | None = None
    phase_stream_tokens: int = 0
    notes: list[str] = field(default_factory=list)

    def remaining_before_phase(self) -> int:
        return max(0, self.threshold - self.job_tokens)

    def may_start_phase(self, phase_index: int) -> bool:
        if self.job_tokens >= self.threshold:
            self.triggered = True
            if self.cancelled_at_phase is None:
                self.cancelled_at_phase = phase_index
                self.notes.append(
                    f"token_stop_threshold blocked start of phase {phase_index} "
                    f"(metric={self.metric}, job_tokens={self.job_tokens}, "
                    f"threshold={self.threshold})"
                )
            return False
        return True

    def on_stream_message(self, message: Any, *, phase_index: int, run: Any | None = None) -> None:
        if message is None:
            return
        msg_type = getattr(message, "type", None)
        if msg_type is None and isinstance(message, dict):
            msg_type = message.get("type")
        if msg_type != "usage":
            return
        usage = getattr(message, "usage", None)
        if usage is None and isinstance(message, dict):
            usage = message.get("usage")
        delta = usage_service_total_tokens(usage)
        sdk_delta = usage_sdk_total_tokens(usage)
        if delta <= 0 and sdk_delta <= 0:
            return
        if delta > 0:
            self.phase_stream_tokens += delta
            self.job_tokens += delta
        if sdk_delta > 0:
            self.job_sdk_tokens += sdk_delta
        if self.job_tokens >= self.threshold and not self.triggered:
            self.triggered = True
            self.cancelled_at_phase = phase_index
            self.notes.append(
                f"token_stop_threshold reached during phase {phase_index} "
                f"(metric={self.metric}, job_tokens={self.job_tokens}, "
                f"sdk_job_tokens={self.job_sdk_tokens}, threshold={self.threshold}); "
                "overshoot of one turn is possible because usage arrives at turn end"
            )
            if run is not None and hasattr(run, "cancel"):
                try:
                    run.cancel()
                except Exception as exc:  # pragma: no cover - defensive
                    self.notes.append(f"run.cancel failed: {type(exc).__name__}: {exc}")
            raise TokenStopThresholdExceeded(
                f"token_stop_threshold={self.threshold} ({self.metric}) exceeded at "
                f"phase {phase_index} (job_tokens={self.job_tokens})"
            )

    def commit_phase_result_usage(self, usage: Any) -> None:
        """Reconcile after wait() when stream usage was incomplete.

        Compares canonical service totals (input+output). May trigger stop for
        the *next* phase only. SDK total is audit-only and not used for stop.
        """
        reported = usage_service_total_tokens(usage)
        sdk_reported = usage_sdk_total_tokens(usage)
        if sdk_reported > self.job_sdk_tokens and self.phase_stream_tokens == 0:
            # No stream usage events; credit SDK audit from wait() once.
            self.job_sdk_tokens = sdk_reported
        if reported <= self.phase_stream_tokens:
            self.phase_stream_tokens = 0
            return
        missing = reported - self.phase_stream_tokens
        self.job_tokens += missing
        self.phase_stream_tokens = 0
        if self.job_tokens >= self.threshold:
            self.triggered = True

    def reset_phase_stream(self) -> None:
        self.phase_stream_tokens = 0
