"""Job-level token stop threshold helpers (no native SDK max_tokens).

Cursor SDK exposes per-turn usage on stream messages (`type == \"usage\"`)
and `run.cancel()`. There is no SendOptions budget field, so the harness
accumulates reported totals and cancels when the threshold is reached.

Because usage events arrive at turn end, a stop may overshoot the nominal
threshold by up to one turn. Call this limit `token_stop_threshold`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


class TokenStopThresholdExceeded(RuntimeError):
    """Raised when the job token_stop_threshold is reached or exceeded."""


def usage_total_tokens(usage: Any) -> int:
    """Return billable-ish total for a usage payload.

    Prefer ``total_tokens`` when present; otherwise sum input+output+cache.
    Reasoning tokens are a subset of output and are not double-counted.
    """
    if usage is None:
        return 0
    total = getattr(usage, "total_tokens", None)
    if total is not None:
        return int(total)
    if isinstance(usage, dict):
        if usage.get("total_tokens") is not None:
            return int(usage["total_tokens"])
        if usage.get("totalTokens") is not None:
            return int(usage["totalTokens"])
        return int(usage.get("input_tokens", usage.get("inputTokens", 0)) or 0) + int(
            usage.get("output_tokens", usage.get("outputTokens", 0)) or 0
        ) + int(usage.get("cache_read_tokens", usage.get("cacheReadTokens", 0)) or 0) + int(
            usage.get("cache_write_tokens", usage.get("cacheWriteTokens", 0)) or 0
        )
    return (
        int(getattr(usage, "input_tokens", 0) or 0)
        + int(getattr(usage, "output_tokens", 0) or 0)
        + int(getattr(usage, "cache_read_tokens", 0) or 0)
        + int(getattr(usage, "cache_write_tokens", 0) or 0)
    )


def message_usage_delta(message: Any) -> int:
    """Extract token delta from a stream message, if it is a usage event."""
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
    return usage_total_tokens(usage)


@dataclass
class TokenStopController:
    """Accumulate job tokens and decide when to cancel / block phases."""

    threshold: int
    job_tokens: int = 0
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
                    f"(job_tokens={self.job_tokens}, threshold={self.threshold})"
                )
            return False
        return True

    def on_stream_message(self, message: Any, *, phase_index: int, run: Any | None = None) -> None:
        delta = message_usage_delta(message)
        if delta <= 0:
            return
        self.phase_stream_tokens += delta
        self.job_tokens += delta
        if self.job_tokens >= self.threshold and not self.triggered:
            self.triggered = True
            self.cancelled_at_phase = phase_index
            self.notes.append(
                f"token_stop_threshold reached during phase {phase_index} "
                f"(job_tokens={self.job_tokens}, threshold={self.threshold}); "
                "overshoot of one turn is possible because usage arrives at turn end"
            )
            if run is not None and hasattr(run, "cancel"):
                try:
                    run.cancel()
                except Exception as exc:  # pragma: no cover - defensive
                    self.notes.append(f"run.cancel failed: {type(exc).__name__}: {exc}")
            raise TokenStopThresholdExceeded(
                f"token_stop_threshold={self.threshold} exceeded at phase {phase_index} "
                f"(job_tokens={self.job_tokens})"
            )

    def commit_phase_result_usage(self, usage: Any) -> None:
        """Reconcile after wait() when stream usage was incomplete.

        If wait() reports more tokens than streamed, credit the difference to
        the job total (still may trigger stop for the *next* phase only).
        """
        reported = usage_total_tokens(usage)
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
