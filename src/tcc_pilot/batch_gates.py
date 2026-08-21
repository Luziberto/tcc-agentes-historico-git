"""Post-job gates for sequential case batches (no Luna).

Scientific success/failure does not stop the batch. Only protocol anomalies do.
Never auto-retry a condition.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

REQUIRED_LUNA_PARAMS = {
    "context": "1m",
    "reasoning": "medium",
    "fast": "false",
}

CONTINUE_OUTCOMES = frozenset(
    {
        "valid_success",
        "valid_failure",
        "no_test_generated",  # protocol-predicted model/harness-adjacent outcome still countable
    }
)


@dataclass
class GateResult:
    advance: bool
    stop_reason: str | None = None
    model_outcome: str | None = None
    failure_category: str | None = None
    analysis_inclusion: bool | None = None
    notes: list[str] = field(default_factory=list)


def service_total_tokens(record: dict[str, Any]) -> int:
    if record.get("service_total_tokens") is not None:
        return int(record["service_total_tokens"])
    tokens = record.get("total_tokens") or {}
    return int(tokens.get("input_tokens", 0)) + int(tokens.get("output_tokens", 0))


def sdk_total_tokens(record: dict[str, Any]) -> int:
    if record.get("sdk_total_tokens") is not None:
        return int(record["sdk_total_tokens"])
    tokens = record.get("total_tokens") or {}
    return int(tokens.get("total_tokens", 0))


def accounting_valid(record: dict[str, Any]) -> bool:
    tokens = record.get("total_tokens") or {}
    service = service_total_tokens(record)
    sdk = sdk_total_tokens(record)
    cw = int(tokens.get("cache_write_tokens", 0))
    cr = int(tokens.get("cache_read_tokens", 0))
    if sdk == 0 and service == 0:
        return False
    return service + cw + cr == sdk


def classify_model_outcome(record: dict[str, Any]) -> tuple[str, str | None, bool]:
    """Return (model_outcome, failure_category, analysis_inclusion)."""
    evaluation = record.get("evaluation") or {}
    status = str(record.get("status") or "")
    if record.get("token_stop_triggered"):
        return "incomplete_due_to_token_stop", evaluation.get("failure_category"), False
    if status in {"error", "cancelled_token_stop"} and not evaluation:
        return "harness_error", status, False
    if evaluation.get("success"):
        return "valid_success", "success", True
    category = evaluation.get("failure_category") or "unknown"
    if category == "no_test_generated":
        return "no_test_generated", category, True
    v_ok = bool(evaluation.get("vulnerable_behavioral_failure"))
    f_ok = bool(evaluation.get("fixed_pass"))
    if (
        not evaluation.get("success")
        and evaluation.get("deterministic")
        and evaluation.get("no_production_changes")
        and not (evaluation.get("policy_findings") or [])
    ):
        # V fail + F fail (or F fail after V behavioral) → valid model failure
        if v_ok and not f_ok:
            return "valid_failure", "generated_test_fails_fixed_revision", True
        if category and category != "success":
            return "valid_failure", str(category), True
    return "valid_failure", str(category), True


def params_match_required(params: dict[str, Any] | None) -> bool:
    params = params or {}
    return (
        str(params.get("context")) == REQUIRED_LUNA_PARAMS["context"]
        and str(params.get("reasoning")) == REQUIRED_LUNA_PARAMS["reasoning"]
        and str(params.get("fast")) == REQUIRED_LUNA_PARAMS["fast"]
    )


def evaluate_gates(
    record: dict[str, Any],
    *,
    expected_prompts_sha256: str | None = None,
    require_generated_test: bool = False,
) -> GateResult:
    notes: list[str] = []
    status = str(record.get("status") or "")

    if status == "error":
        return GateResult(False, "harness_error", "harness_error", status, False, notes)

    if record.get("token_stop_triggered"):
        return GateResult(
            False,
            "token_stop_triggered",
            "incomplete_due_to_token_stop",
            (record.get("evaluation") or {}).get("failure_category"),
            False,
            notes,
        )

    phases = record.get("phases") or []
    if len(phases) != 4:
        return GateResult(False, "phase_count_not_4", notes=notes)
    unfinished = [p for p in phases if str(p.get("status")) not in {"finished", "completed", "ok"}]
    # cancelled mid-job already covered by token_stop; other non-finished → harness
    if unfinished and not record.get("evaluation"):
        return GateResult(False, "phases_incomplete", notes=notes)

    if not params_match_required(record.get("model_params")):
        return GateResult(False, "model_params_mismatch", notes=notes)

    if not accounting_valid(record):
        return GateResult(False, "accounting_invalid", notes=notes)

    modified = record.get("modified_outside_tests") or []
    if modified:
        return GateResult(False, "modified_outside_tests", notes=notes)

    evaluation = record.get("evaluation") or {}
    if not evaluation:
        return GateResult(False, "missing_evaluation", notes=notes)

    policy = evaluation.get("policy_findings") or []
    if policy:
        return GateResult(False, "policy_or_leak", notes=notes)

    if evaluation.get("no_production_changes") is False:
        return GateResult(False, "production_changes", notes=notes)

    if expected_prompts_sha256 and record.get("prompts_sha256") != expected_prompts_sha256:
        return GateResult(False, "prompts_hash_mismatch", notes=notes)

    generated = record.get("generated_test_files") or []
    if require_generated_test and not generated and not evaluation.get("success"):
        # still allow no_test_generated classification below
        notes.append("no_generated_test_files")

    outcome, category, inclusion = classify_model_outcome(record)
    if outcome not in CONTINUE_OUTCOMES:
        return GateResult(False, f"non_continuable_outcome:{outcome}", outcome, category, inclusion, notes)

    # Soft check: evaluated jobs should have artifact path fields present on disk checked by caller
    return GateResult(True, None, outcome, category, inclusion, notes)
