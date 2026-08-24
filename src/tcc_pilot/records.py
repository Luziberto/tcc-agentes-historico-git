from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class TokenRecord:
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0
    total_tokens: int = 0
    reasoning_tokens: int | None = None


@dataclass
class CostRecord:
    raw_cost_usd: float | None = None
    charged_usd: float | None = None
    settled: bool = False


@dataclass
class PhaseRecord:
    index: int
    role: str
    agent_id: str = ""
    sdk_run_id: str = ""
    status: str = "not_started"
    started_at: str = field(default_factory=utc_now)
    finished_at: str = ""
    duration_ms: int = 0
    tokens: TokenRecord = field(default_factory=TokenRecord)
    cost: CostRecord = field(default_factory=CostRecord)
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    report_file: str = ""
    transcript_file: str = ""
    error_type: str = ""
    error_message: str = ""


@dataclass
class JobRecord:
    schema_version: int
    run_id: str
    case_id: str
    condition: str
    orchestration: str
    context: str
    model_label: str
    model_id: str
    model_params: dict[str, str]
    repetition: int
    seed: int
    started_at: str = field(default_factory=utc_now)
    finished_at: str = ""
    status: str = "running"
    harness_git_commit: str = ""
    harness_git_dirty: bool = False
    git_history_truncation: dict[str, Any] = field(default_factory=dict)
    experiment_config_sha256: str = ""
    models_config_sha256: str = ""
    prompts_sha256: str = ""
    cursor_sdk_version: str = ""
    phases: list[PhaseRecord] = field(default_factory=list)
    total_tokens: TokenRecord = field(default_factory=TokenRecord)
    total_cost: CostRecord = field(default_factory=CostRecord)
    budget_exceeded: bool = False
    token_stop_threshold: int | None = None
    token_stop_metric: str = "input_plus_output"
    token_stop_triggered: bool = False
    cancelled_at_phase: int | None = None
    service_total_tokens: int = 0
    sdk_total_tokens: int = 0
    analysis_inclusion: bool | None = None
    experimental_unit_status: str | None = None
    modified_outside_tests: list[str] = field(default_factory=list)
    generated_test_files: list[str] = field(default_factory=list)
    evaluation: dict[str, Any] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)


def service_total_tokens(tokens: TokenRecord) -> int:
    """Canonical panel-comparable total: input + output (cache is inside input)."""
    return int(tokens.input_tokens) + int(tokens.output_tokens)


def sum_tokens(phases: list[PhaseRecord]) -> TokenRecord:
    reasoning_values = [p.tokens.reasoning_tokens for p in phases if p.tokens.reasoning_tokens is not None]
    return TokenRecord(
        input_tokens=sum(p.tokens.input_tokens for p in phases),
        output_tokens=sum(p.tokens.output_tokens for p in phases),
        cache_read_tokens=sum(p.tokens.cache_read_tokens for p in phases),
        cache_write_tokens=sum(p.tokens.cache_write_tokens for p in phases),
        total_tokens=sum(p.tokens.total_tokens for p in phases),
        reasoning_tokens=sum(reasoning_values) if reasoning_values else None,
    )


def sum_cost(phases: list[PhaseRecord]) -> CostRecord:
    if not phases or not all(phase.cost.settled for phase in phases):
        return CostRecord(raw_cost_usd=None, charged_usd=None, settled=False)
    return CostRecord(
        raw_cost_usd=round(sum(float(phase.cost.raw_cost_usd or 0.0) for phase in phases), 6),
        charged_usd=round(sum(float(phase.cost.charged_usd or 0.0) for phase in phases), 6),
        settled=True,
    )

