from __future__ import annotations

import importlib.metadata
import json
import os
import re
import shutil
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .agent_tools import ControlledTools
from .config import load_experiment
from .docker_runner import DockerRunner
from .domain import Condition, ModelConfig, OracleCase, ProjectPaths, PublicCase
from .prompts import MULTI_PHASES, SINGLE_PHASES, base_prompt, prompt_bundle_hash, read_prompt
from .records import (
    CostRecord,
    JobRecord,
    PhaseRecord,
    TokenRecord,
    service_total_tokens,
    sum_cost,
    sum_tokens,
    utc_now,
)
from .token_budget import (
    TOKEN_STOP_METRIC_INPUT_PLUS_OUTPUT,
    TokenStopController,
    TokenStopThresholdExceeded,
)
from .util import git_head_info, jsonable, sha256_file, tree_manifest, write_json
from .workspace import materialize_workspace, verify_workspace_truncation


CONTROLLED_BUILTIN_TOOLS = ("read", "grep", "glob", "ls", "mcp")
CONTROLLED_DISALLOWED_TOOLS = ("shell", "task", "webSearch")
SETTLE_BACKOFF_SECONDS = (1, 2, 4, 8, 15)
PHASE_DIAGNOSTICS_ENV = "TCC_PHASE_DIAGNOSTICS"
SECRET_ATTRIBUTE_HINTS = ("api_key", "apikey", "token", "secret", "password", "authorization")


def phase_diagnostics_enabled() -> bool:
    """Opt-in raw capture. Official runs leave this off and are unaffected."""
    return os.environ.get(PHASE_DIAGNOSTICS_ENV, "") not in ("", "0", "false", "False")


def _is_secret(name: str) -> bool:
    lowered = name.lower()
    return any(hint in lowered for hint in SECRET_ATTRIBUTE_HINTS)


def _describe(obj: Any, *, depth: int = 0) -> Any:
    """Best-effort JSON view of an SDK object, including private-ish attributes."""
    if obj is None or isinstance(obj, (bool, int, float)):
        return obj
    if isinstance(obj, str):
        return obj[:4000]
    if depth >= 3:
        return repr(obj)[:2000]
    if isinstance(obj, (list, tuple)):
        return [_describe(item, depth=depth + 1) for item in list(obj)[:50]]
    if isinstance(obj, dict):
        return {
            str(k): "<redacted>" if _is_secret(str(k)) else _describe(v, depth=depth + 1)
            for k, v in list(obj.items())[:50]
        }
    out: dict[str, Any] = {"__type__": type(obj).__name__}
    for name in sorted(set(dir(obj))):
        if name.startswith("__"):
            continue
        if _is_secret(name):
            out[name] = "<redacted>"
            continue
        try:
            value = getattr(obj, name)
        except Exception as exc:
            out[name] = f"<getattr failed: {type(exc).__name__}>"
            continue
        if callable(value):
            continue
        out[name] = _describe(value, depth=depth + 1)
    return out


def _sdk_imports() -> dict[str, Any]:
    try:
        from cursor_sdk import (
            Agent,
            AgentOptions,
            LocalAgentOptions,
            ModelParameterValue,
            ModelSelection,
        )
    except ImportError as exc:
        raise RuntimeError("Instale o projeto com: python -m pip install -e '.[dev]'") from exc
    return {
        "Agent": Agent,
        "AgentOptions": AgentOptions,
        "LocalAgentOptions": LocalAgentOptions,
        "ModelParameterValue": ModelParameterValue,
        "ModelSelection": ModelSelection,
    }


def cursor_sdk_version() -> str:
    try:
        return importlib.metadata.version("cursor-sdk")
    except importlib.metadata.PackageNotFoundError:
        return "not-installed"


def model_selection(model: ModelConfig) -> Any:
    sdk = _sdk_imports()
    params = [
        sdk["ModelParameterValue"](id=key, value=value)
        for key, value in sorted(model.params.items())
    ]
    return sdk["ModelSelection"](id=model.model_id, params=params)


def build_agent_options(
    workspace: Path,
    model: ModelConfig,
    custom_tools: dict[str, Any],
    *,
    tools: tuple[str, ...] | list[str] | None = None,
) -> Any:
    """Build AgentOptions for the controlled experimental harness."""
    sdk = _sdk_imports()
    return sdk["AgentOptions"](
        model=model_selection(model),
        tools=list(tools if tools is not None else CONTROLLED_BUILTIN_TOOLS),
        disallowed_tools=list(CONTROLLED_DISALLOWED_TOOLS),
        local=sdk["LocalAgentOptions"](
            cwd=str(workspace),
            custom_tools=custom_tools,
            setting_sources=None,
        ),
    )


def _usage_totals(agent: Any, *, settle: bool) -> tuple[float | None, float | None, bool]:
    """Return cumulative (raw_cents, charged_cents, settled).

    Unsettled usage is never coerced to zero: callers must store null costs.
    """
    last = None
    schedule = SETTLE_BACKOFF_SECONDS if settle else ()
    for attempt in range(len(schedule) + 1):
        try:
            last = agent.get_usage()
        except Exception:
            last = None
        if last is not None and getattr(last, "cost", None) is not None:
            cost = last.cost
            return float(cost.raw_cost_cents), float(cost.charged_cents), True
        if attempt < len(schedule):
            time.sleep(schedule[attempt])
    return None, None, False


def _token_record(usage: Any) -> TokenRecord:
    if usage is None:
        return TokenRecord()
    return TokenRecord(
        input_tokens=int(getattr(usage, "input_tokens", 0)),
        output_tokens=int(getattr(usage, "output_tokens", 0)),
        cache_read_tokens=int(getattr(usage, "cache_read_tokens", 0)),
        cache_write_tokens=int(getattr(usage, "cache_write_tokens", 0)),
        total_tokens=int(getattr(usage, "total_tokens", 0)),
        reasoning_tokens=getattr(usage, "reasoning_tokens", None),
    )


def _truncate_words(value: str, limit: int) -> str:
    words = value.split()
    if len(words) <= limit:
        return value
    return " ".join(words[:limit]) + "\n[REPORT TRUNCATED BY CONTROLLER]"


def _new_agent(workspace: Path, model: ModelConfig, controlled: ControlledTools) -> Any:
    sdk = _sdk_imports()
    options = build_agent_options(
        workspace,
        model,
        controlled.as_cursor_custom_tools(),
    )
    return sdk["Agent"].create(options)


def _execute_phase(
    agent: Any,
    prompt: str,
    phase: PhaseRecord,
    phase_dir: Path,
    previous_raw_cents: float | None,
    previous_charged_cents: float | None,
    token_stop: TokenStopController | None = None,
) -> tuple[str, float | None, float | None]:
    phase_dir.mkdir(parents=True, exist_ok=True)
    phase.status = "running"
    phase.agent_id = str(getattr(agent, "agent_id", ""))
    diagnostics = phase_diagnostics_enabled()
    diag: dict[str, Any] = {"phase_index": phase.index, "role": phase.role, "stream": []}

    def _dump_diagnostics() -> None:
        if not diagnostics:
            return
        path = phase_dir / f"phase_{phase.index:02d}_diagnostics.json"
        try:
            body = json.dumps(diag, indent=2, default=repr)
            path.write_text(re.sub(r"crsr_[A-Za-z0-9_-]+", "<redacted>", body), encoding="utf-8")
        except Exception as exc:  # diagnostics must never break a run
            diag["dump_error"] = f"{type(exc).__name__}: {exc}"

    try:
        # Idempotency-Key is only supported for cloud Send (v1); local runtime rejects it.
        run = agent.send(prompt)
        phase.sdk_run_id = str(getattr(run, "id", ""))
        if token_stop is not None:
            token_stop.reset_phase_stream()
        stream_error = ""
        for message in run.messages():
            if getattr(message, "type", "") == "status":
                # RunResult carries no error field; the cause only appears here.
                if str(getattr(message, "status", "")).upper() == "ERROR":
                    stream_error = str(getattr(message, "message", "") or "")
            if getattr(message, "type", "") == "tool_call":
                phase.tool_calls.append(
                    {
                        "name": str(getattr(message, "name", "")),
                        "status": str(getattr(message, "status", "")),
                    }
                )
            if diagnostics:
                diag["stream"].append(
                    {
                        "at": utc_now(),
                        "type": str(getattr(message, "type", "")),
                        "message": _describe(message),
                    }
                )
            if token_stop is not None:
                token_stop.on_stream_message(message, phase_index=phase.index, run=run)
        result = run.wait()
        if diagnostics:
            diag["result"] = _describe(result)
            diag["run_after_wait"] = _describe(run)
            diag["result_repr"] = repr(result)[:4000]
        report = str(getattr(result, "result", "") or getattr(run, "result", ""))
        phase.status = str(getattr(result, "status", "finished"))
        if stream_error and not phase.error_message:
            phase.error_type = phase.error_type or "SDKStatusError"
            phase.error_message = stream_error[:2000]
        phase.duration_ms = int(getattr(result, "duration_ms", 0) or 0)
        phase.tokens = _token_record(getattr(result, "usage", None))
        if token_stop is not None:
            token_stop.commit_phase_result_usage(getattr(result, "usage", None))
        transcript_name = f"phase_{phase.index:02d}_conversation.json"
        transcript_path = phase_dir / transcript_name
        try:
            transcript = run.conversation_json()
            transcript_path.write_text(str(transcript), encoding="utf-8")
            phase.transcript_file = transcript_name
        except Exception as exc:
            prefix = f"{phase.error_message} | " if phase.error_message else ""
            phase.error_message = f"{prefix}Transcript unavailable: {type(exc).__name__}"
        report_name = f"phase_{phase.index:02d}_{phase.role}.md"
        (phase_dir / report_name).write_text(report + "\n", encoding="utf-8")
        phase.report_file = report_name
        raw_cents, charged_cents, settled = _usage_totals(agent, settle=True)
        if diagnostics:
            diag["usage_settled"] = settled
            try:
                diag["agent_usage"] = _describe(agent.get_usage())
            except Exception as exc:
                diag["agent_usage"] = f"<get_usage failed: {type(exc).__name__}: {exc}>"
            diag["report_chars"] = len(report)
            diag["phase_status"] = phase.status
            _dump_diagnostics()
        if settled and raw_cents is not None and charged_cents is not None:
            baseline_raw = previous_raw_cents if previous_raw_cents is not None else 0.0
            baseline_charged = previous_charged_cents if previous_charged_cents is not None else 0.0
            phase.cost = CostRecord(
                raw_cost_usd=max(0.0, raw_cents - baseline_raw) / 100,
                charged_usd=max(0.0, charged_cents - baseline_charged) / 100,
                settled=True,
            )
            phase.finished_at = utc_now()
            return report, raw_cents, charged_cents
        phase.cost = CostRecord(raw_cost_usd=None, charged_usd=None, settled=False)
        phase.finished_at = utc_now()
        return report, previous_raw_cents, previous_charged_cents
    except TokenStopThresholdExceeded:
        phase.status = "cancelled"
        phase.error_type = "TokenStopThresholdExceeded"
        phase.error_message = (
            f"token_stop_threshold reached (job_tokens may overshoot by one turn)"
        )
        phase.finished_at = utc_now()
        diag["raised"] = "TokenStopThresholdExceeded"
        _dump_diagnostics()
        raise
    except Exception as exc:
        phase.status = "error"
        phase.error_type = type(exc).__name__
        phase.error_message = str(exc)[:2000]
        phase.finished_at = utc_now()
        diag["raised"] = f"{type(exc).__name__}: {exc}"
        _dump_diagnostics()
        raise


def _hash_configs(paths: ProjectPaths) -> tuple[str, str]:
    return sha256_file(paths.experiment_config), sha256_file(paths.models_config)


def _budget_raw_exceeded(total_cost: CostRecord, limit_usd: float) -> bool:
    return total_cost.raw_cost_usd is not None and total_cost.raw_cost_usd > limit_usd


def run_job(
    paths: ProjectPaths,
    case: PublicCase,
    oracle: OracleCase,
    condition: Condition,
    model: ModelConfig,
    repetition: int = 1,
    experiment_config_path: Path | None = None,
) -> Path:
    config_path = experiment_config_path or paths.experiment_config
    experiment = load_experiment(paths, config_path=config_path)
    raw_experiment = json.loads(config_path.read_text(encoding="utf-8"))
    token_threshold = int(
        raw_experiment.get(
            "token_stop_threshold",
            raw_experiment.get("max_total_tokens_per_job", 250_000),
        )
    )
    token_stop_metric = str(
        raw_experiment.get("token_stop_metric", TOKEN_STOP_METRIC_INPUT_PLUS_OUTPUT)
    )
    token_stop = TokenStopController(threshold=token_threshold, metric=token_stop_metric)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_id = f"{timestamp}-{case.id}-{condition.code}-{model.label}-r{repetition}-{uuid.uuid4().hex[:8]}"
    result_dir = paths.root / experiment.results_dir / run_id
    phase_dir = result_dir / "phases"
    workspace = paths.root / experiment.workspaces_dir / run_id
    result_dir.mkdir(parents=True, exist_ok=False)
    materialize_workspace(oracle, condition.context, workspace)

    ignored = {".git", case.generated_tests_dir, ".cursor"}
    baseline = tree_manifest(workspace, ignored)
    experiment_hash, models_hash = _hash_configs(paths)
    harness_commit, harness_dirty = git_head_info(paths.root)
    truncation_evidence = verify_workspace_truncation(workspace, oracle, condition.context)
    record = JobRecord(
        schema_version=1,
        run_id=run_id,
        case_id=case.id,
        condition=condition.code,
        orchestration=condition.orchestration,
        context=condition.context,
        model_label=model.label,
        model_id=model.model_id,
        model_params=model.params,
        repetition=repetition,
        seed=experiment.seed,
        harness_git_commit=harness_commit,
        harness_git_dirty=harness_dirty,
        git_history_truncation=truncation_evidence,
        experiment_config_sha256=experiment_hash,
        models_config_sha256=models_hash,
        prompts_sha256=prompt_bundle_hash(paths),
        cursor_sdk_version=cursor_sdk_version(),
        token_stop_threshold=token_threshold,
        token_stop_metric=token_stop_metric,
    )
    write_json(result_dir / "record.json", record)
    docker = DockerRunner(experiment.docker)
    controlled = ControlledTools(workspace, case, condition, docker)
    common = base_prompt(paths, case, condition, experiment.reports_word_limit)

    def _sync_token_totals() -> None:
        record.total_tokens = sum_tokens(record.phases)
        record.service_total_tokens = service_total_tokens(record.total_tokens)
        record.sdk_total_tokens = int(record.total_tokens.total_tokens)

    def _sync_token_stop_flags() -> None:
        record.token_stop_triggered = token_stop.triggered
        record.cancelled_at_phase = token_stop.cancelled_at_phase
        record.token_stop_metric = token_stop.metric
        if token_stop.triggered:
            record.budget_exceeded = True

    try:
        if condition.orchestration == "single":
            previous_raw: float | None = None
            previous_charged: float | None = None
            with _new_agent(workspace, model, controlled) as agent:
                for index, (role, relative) in enumerate(SINGLE_PHASES, start=1):
                    if not token_stop.may_start_phase(index):
                        _sync_token_stop_flags()
                        record.notes.extend(token_stop.notes)
                        raise TokenStopThresholdExceeded(
                            f"token_stop_threshold={token_threshold} blocked phase {index}"
                        )
                    if index == 4:
                        controlled.enable_writes()
                    phase = PhaseRecord(index=index, role=role)
                    record.phases.append(phase)
                    prompt = common + "\n" + read_prompt(paths, relative)
                    _, previous_raw, previous_charged = _execute_phase(
                        agent,
                        prompt,
                        phase,
                        phase_dir,
                        previous_raw,
                        previous_charged,
                        token_stop=token_stop,
                    )
                    record.total_cost = sum_cost(record.phases)
                    _sync_token_totals()
                    _sync_token_stop_flags()
                    write_json(result_dir / "record.json", record)
                    if _budget_raw_exceeded(record.total_cost, experiment.max_raw_cost_usd_per_job):
                        record.budget_exceeded = True
                        raise RuntimeError("Teto de custo bruto do job excedido entre fases")
        else:
            reports: dict[str, str] = {}
            for index, (role, relative) in enumerate(MULTI_PHASES, start=1):
                if not token_stop.may_start_phase(index):
                    _sync_token_stop_flags()
                    record.notes.extend(token_stop.notes)
                    raise TokenStopThresholdExceeded(
                        f"token_stop_threshold={token_threshold} blocked phase {index}"
                    )
                phase = PhaseRecord(index=index, role=role)
                record.phases.append(phase)
                if index == 4:
                    controlled.enable_writes()
                template = read_prompt(paths, relative)
                prompt = common + "\n" + template.format(
                    architecture_report=_truncate_words(reports.get("architecture_analyst", ""), experiment.reports_word_limit),
                    security_report=_truncate_words(reports.get("security_analyst", ""), experiment.reports_word_limit),
                    designer_report=_truncate_words(reports.get("test_designer", ""), experiment.reports_word_limit),
                )
                with _new_agent(workspace, model, controlled) as agent:
                    report, _, _ = _execute_phase(
                        agent,
                        prompt,
                        phase,
                        phase_dir,
                        None,
                        None,
                        token_stop=token_stop,
                    )
                reports[role] = report
                record.total_cost = sum_cost(record.phases)
                _sync_token_totals()
                _sync_token_stop_flags()
                write_json(result_dir / "record.json", record)
                if _budget_raw_exceeded(record.total_cost, experiment.max_raw_cost_usd_per_job):
                    record.budget_exceeded = True
                    raise RuntimeError("Teto de custo bruto do job excedido entre fases")
        record.status = "generated"
    except TokenStopThresholdExceeded as exc:
        record.status = "cancelled_token_stop"
        _sync_token_stop_flags()
        record.notes.extend(token_stop.notes)
        record.notes.append(f"{type(exc).__name__}: {str(exc)[:1000]}")
    except Exception as exc:
        record.status = "error"
        _sync_token_stop_flags()
        record.notes.append(f"{type(exc).__name__}: {str(exc)[:1000]}")
    finally:
        after = tree_manifest(workspace, ignored)
        record.modified_outside_tests = sorted(
            path for path in set(baseline) | set(after) if baseline.get(path) != after.get(path)
        )
        tests_dir = workspace / case.generated_tests_dir
        record.generated_test_files = sorted(
            path.relative_to(tests_dir).as_posix() for path in tests_dir.rglob("*.py")
        )
        if tests_dir.exists():
            shutil.copytree(tests_dir, result_dir / "generated_tests", dirs_exist_ok=True)
        record.total_cost = sum_cost(record.phases)
        _sync_token_totals()
        record.finished_at = utc_now()
        write_json(result_dir / "record.json", record)
    return result_dir


def list_cursor_models() -> list[dict[str, Any]]:
    try:
        from cursor_sdk import Cursor
    except ImportError as exc:
        raise RuntimeError("cursor-sdk não está instalado") from exc
    models = Cursor.models.list()
    items = getattr(models, "items", models)
    return [jsonable(model) for model in items]
