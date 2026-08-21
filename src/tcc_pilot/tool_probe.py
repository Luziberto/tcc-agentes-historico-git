from __future__ import annotations

import shutil
import tempfile
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from .cursor_runner import (
    CONTROLLED_BUILTIN_TOOLS,
    CONTROLLED_DISALLOWED_TOOLS,
    build_agent_options,
    cursor_sdk_version,
    _usage_totals,
)
from .domain import ModelConfig, ProjectPaths
from .records import CostRecord, TokenRecord
from .util import write_json


PROBE_TOOLS = ("mcp",)


@dataclass
class ToolProbeResult:
    classification: str = "infrastructure_preflight"
    success: bool = False
    nonce: str = ""
    observed_nonce: str | None = None
    model_id: str = ""
    cursor_sdk_version: str = ""
    tokens: TokenRecord = field(default_factory=TokenRecord)
    cost: CostRecord = field(default_factory=CostRecord)
    error: str = ""
    record_path: str = ""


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


def build_probe_custom_tools(
    observed: dict[str, str],
    *,
    custom_tool_factory: Callable[..., Any] | None = None,
) -> dict[str, Any]:
    """Register a single harmless probe tool that records the nonce it receives."""
    if custom_tool_factory is None:
        from cursor_sdk import CustomTool

        custom_tool_factory = CustomTool

    def execute(args: dict[str, Any], _context: Any = None) -> dict[str, Any]:
        nonce = str(args.get("nonce", ""))
        observed["nonce"] = nonce
        return {"ok": True, "echo": nonce}

    return {
        "probe_custom_tool": custom_tool_factory(
            description="Infrastructure probe tool. Call exactly once with the provided nonce.",
            input_schema={
                "type": "object",
                "properties": {
                    "nonce": {
                        "type": "string",
                        "description": "Opaque nonce supplied by the controller",
                    }
                },
                "required": ["nonce"],
            },
            execute=execute,
        )
    }


def build_probe_agent_options(workspace: Path, model: ModelConfig, observed: dict[str, str]) -> Any:
    return build_agent_options(
        workspace,
        model,
        build_probe_custom_tools(observed),
        tools=PROBE_TOOLS,
    )


def run_tool_probe(
    paths: ProjectPaths,
    model: ModelConfig,
    *,
    agent_factory: Callable[[Any], Any] | None = None,
    nonce: str | None = None,
) -> ToolProbeResult:
    """Paid infrastructure preflight. Never counts as an experimental condition."""
    result = ToolProbeResult(
        nonce=nonce or uuid.uuid4().hex,
        model_id=model.model_id,
        cursor_sdk_version=cursor_sdk_version(),
    )
    artifacts = paths.root / "artifacts"
    artifacts.mkdir(parents=True, exist_ok=True)
    record_path = artifacts / f"tool-probe-{uuid.uuid4().hex[:12]}.json"
    result.record_path = str(record_path.relative_to(paths.root))

    workspaces_root = paths.root / "workspaces"
    workspaces_root.mkdir(parents=True, exist_ok=True)
    workspace = Path(tempfile.mkdtemp(prefix="tcc-tool-probe-", dir=str(workspaces_root)))
    observed: dict[str, str] = {}
    try:
        (workspace / "README.md").write_text(
            "Infrastructure probe workspace. No experimental case content.\n",
            encoding="utf-8",
        )
        options = build_probe_agent_options(workspace, model, observed)
        # Contractual invariants for the probe surface.
        if set(options.tools or []) != set(PROBE_TOOLS):
            raise RuntimeError(f"Unexpected probe tools allowlist: {options.tools}")
        if options.local is None or options.local.setting_sources is not None:
            raise RuntimeError("Probe must set setting_sources=None")
        if "probe_custom_tool" not in (options.local.custom_tools or {}):
            raise RuntimeError("probe_custom_tool missing from custom_tools")

        create = agent_factory
        if create is None:
            from cursor_sdk import Agent

            create = Agent.create

        prompt = (
            "You are running an infrastructure preflight, not an experiment. "
            f"Call the custom tool probe_custom_tool exactly once with nonce={result.nonce}. "
            "Do not use any other tools. After the tool returns, reply with OK."
        )
        with create(options) as agent:
            run = agent.send(prompt)
            for _ in run.messages():
                pass
            waited = run.wait()
            result.tokens = _token_record(getattr(waited, "usage", None))
            raw_cents, charged_cents, settled = _usage_totals(agent, settle=True)
            if settled and raw_cents is not None and charged_cents is not None:
                result.cost = CostRecord(
                    raw_cost_usd=raw_cents / 100,
                    charged_usd=charged_cents / 100,
                    settled=True,
                )
            else:
                result.cost = CostRecord(raw_cost_usd=None, charged_usd=None, settled=False)

        result.observed_nonce = observed.get("nonce")
        result.success = result.observed_nonce == result.nonce
        if not result.success:
            result.error = (
                "probe_custom_tool was not executed with the expected nonce "
                f"(observed={result.observed_nonce!r})"
            )
    except Exception as exc:
        result.success = False
        result.error = f"{type(exc).__name__}: {exc}"[:2000]
    finally:
        shutil.rmtree(workspace, ignore_errors=True)
        write_json(
            record_path,
            {
                "classification": result.classification,
                "success": result.success,
                "nonce": result.nonce,
                "observed_nonce": result.observed_nonce,
                "model_id": result.model_id,
                "cursor_sdk_version": result.cursor_sdk_version,
                "tokens": result.tokens,
                "cost": result.cost,
                "error": result.error,
            },
        )
    return result


def assert_controlled_tool_policy(options: Any) -> None:
    """Shared contractual checks for experimental AgentOptions."""
    if set(options.tools) != set(CONTROLLED_BUILTIN_TOOLS):
        raise AssertionError(f"Unexpected tools allowlist: {options.tools}")
    for name in CONTROLLED_DISALLOWED_TOOLS:
        if name not in options.disallowed_tools:
            raise AssertionError(f"Missing disallowed tool: {name}")
    if options.local is None or options.local.setting_sources is not None:
        raise AssertionError("setting_sources must be None")
