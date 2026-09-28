"""Sequential case-batch supervisor (one job at a time; never auto-retry)."""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable

from .batch_gates import GateResult, evaluate_gates, service_total_tokens
from .config import load_experiment, load_models, load_oracles, load_public_cases, select
from .cursor_runner import run_job
from .domain import ProjectPaths
from .evaluator import evaluate_result
from .global_budget import accumulated_canonical_tokens, budget_allows_next_job
from .util import write_json


@dataclass
class BatchUnit:
    case_id: str
    condition: str
    model: str = "luna"
    repetition: int = 1

    @property
    def unit_id(self) -> str:
        return f"{self.case_id}-{self.condition}-{self.model}-r{self.repetition}"


@dataclass
class BatchJobReport:
    unit: BatchUnit
    run_id: str | None = None
    result_dir: str | None = None
    gate: GateResult | None = None
    service_total_tokens: int | None = None
    artifact_sha256: dict[str, str] = field(default_factory=dict)
    advanced: bool = False
    skipped_already_completed: bool = False
    stop_reason: str | None = None


def load_case_queue(freeze_path: Path, case_id: str) -> list[BatchUnit]:
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    order = (freeze.get("design") or {}).get("execution_order") or []
    for entry in order:
        if entry.get("case_id") == case_id:
            return [
                BatchUnit(case_id=case_id, condition=str(cond))
                for cond in entry.get("conditions") or []
            ]
    raise ValueError(f"case_id not in freeze execution_order: {case_id}")


def remaining_queue(queue: list[BatchUnit], *, from_condition: str | None) -> list[BatchUnit]:
    if not from_condition:
        return list(queue)
    for index, unit in enumerate(queue):
        if unit.condition == from_condition:
            return queue[index:]
    raise ValueError(f"from_condition not in queue: {from_condition}")


def sha256_path(path: Path) -> str:
    digest = hashlib.sha256()
    if path.is_file():
        digest.update(path.read_bytes())
        return digest.hexdigest()
    for file_path in sorted(path.rglob("*")):
        if file_path.is_file():
            digest.update(file_path.relative_to(path).as_posix().encode())
            digest.update(file_path.read_bytes())
    return digest.hexdigest()


def artifact_hashes(result_dir: Path) -> dict[str, str]:
    out: dict[str, str] = {"result_dir": sha256_path(result_dir)}
    record = result_dir / "record.json"
    if record.is_file():
        out["record.json"] = sha256_path(record)
    tests = result_dir / "generated_tests"
    if tests.is_dir():
        out["generated_tests_dir"] = sha256_path(tests)
    phases = result_dir / "phases"
    if phases.is_dir():
        out["phases_dir"] = sha256_path(phases)
    return out


def find_completed_result(
    paths: ProjectPaths,
    unit: BatchUnit,
    *,
    results_dir: str,
    expected_prompts_sha256: str | None,
) -> Path | None:
    """Return newest evaluated result dir for this unit that already passes advance gates."""
    root = paths.root / results_dir
    if not root.is_dir():
        return None
    prefix = f"-{unit.case_id}-{unit.condition}-{unit.model}-r{unit.repetition}-"
    candidates = [
        path
        for path in root.iterdir()
        if path.is_dir() and prefix in path.name and (path / "record.json").is_file()
    ]
    candidates.sort(key=lambda path: path.stat().st_mtime, reverse=True)
    for path in candidates:
        record_path = path / "record.json"
        try:
            raw = record_path.read_text(encoding="utf-8").strip()
            if not raw:
                continue
            record = json.loads(raw)
        except (OSError, ValueError, json.JSONDecodeError):
            continue
        if not (record.get("evaluation") or {}):
            continue
        gate = evaluate_gates(record, expected_prompts_sha256=expected_prompts_sha256)
        if gate.advance:
            return path
    return None


def run_case_batch(
    paths: ProjectPaths,
    *,
    case_id: str,
    from_condition: str | None,
    confirm_spend: bool,
    freeze_path: Path | None = None,
    reports_dir: Path | None = None,
    run_job_fn: Callable[..., Path] = run_job,
    evaluate_fn: Callable[..., dict[str, Any]] = evaluate_result,
    skip_completed: bool = True,
) -> list[BatchJobReport]:
    if not confirm_spend:
        raise RuntimeError("batch-run exige --confirm-spend")

    experiment = load_experiment(paths)
    raw_experiment = json.loads(paths.experiment_config.read_text(encoding="utf-8"))
    freeze = freeze_path or (
        paths.root / str(raw_experiment.get("sample_freeze", "config/sample_freeze_v1.4.json"))
    )
    if not isinstance(freeze, Path):
        freeze = Path(freeze)
    if not freeze.is_absolute():
        freeze = paths.root / freeze
    queue = remaining_queue(load_case_queue(freeze, case_id), from_condition=from_condition)
    expected_prompts = json.loads(freeze.read_text(encoding="utf-8")).get("environment", {}).get(
        "prompts_sha256"
    )

    out_dir = reports_dir or (paths.root / "artifacts" / f"batch-{case_id}")
    out_dir.mkdir(parents=True, exist_ok=True)

    reports: list[BatchJobReport] = []
    stop_reason: str | None = None
    for unit in queue:
        case = select(load_public_cases(paths), unit.case_id, "Caso")
        oracle = select(load_oracles(paths), unit.case_id, "Oráculo")
        model = select(load_models(paths), unit.model, "Modelo")
        condition = select(experiment.conditions, unit.condition, "Condição")

        existing = (
            find_completed_result(
                paths,
                unit,
                results_dir=experiment.results_dir,
                expected_prompts_sha256=expected_prompts,
            )
            if skip_completed
            else None
        )
        skipped = False
        if existing is not None:
            result_dir = existing
            record = json.loads((result_dir / "record.json").read_text(encoding="utf-8"))
            skipped = True
        else:
            if run_job_fn is run_job and not os.environ.get("CURSOR_API_KEY"):
                raise RuntimeError("CURSOR_API_KEY não definida")
            result_dir = run_job_fn(paths, case, oracle, condition, model, unit.repetition)
            record_path = result_dir / "record.json"
            record = json.loads(record_path.read_text(encoding="utf-8"))
            evaluation = evaluate_fn(result_dir, case, experiment)
            record["evaluation"] = evaluation
            record["status"] = "evaluated"
            write_json(record_path, record)

        gate = evaluate_gates(record, expected_prompts_sha256=expected_prompts)
        try:
            result_rel = str(result_dir.relative_to(paths.root))
        except ValueError:
            result_rel = str(result_dir)
        report = BatchJobReport(
            unit=unit,
            run_id=str(record.get("run_id")),
            result_dir=result_rel,
            gate=gate,
            service_total_tokens=service_total_tokens(record),
            artifact_sha256=artifact_hashes(result_dir),
            advanced=bool(gate.advance),
            skipped_already_completed=skipped,
            stop_reason=None if gate.advance else gate.stop_reason,
        )
        reports.append(report)
        write_json(
            out_dir / f"{unit.condition}-report.json",
            {
                "unit": asdict(unit),
                "run_id": report.run_id,
                "result_dir": report.result_dir,
                "service_total_tokens": report.service_total_tokens,
                "skipped_already_completed": skipped,
                "gate": asdict(gate) if gate else None,
                "artifact_sha256": report.artifact_sha256,
            },
        )
        if not gate.advance:
            stop_reason = gate.stop_reason
            write_json(
                out_dir / "batch-stopped.json",
                {"reason": stop_reason, "at": unit.condition, "case_id": case_id},
            )
            break
    else:
        stop_reason = "case_completed"
        write_json(
            out_dir / "batch-complete.json",
            {
                "case_id": case_id,
                "units": len(reports),
                "reason": "case_completed",
                "from_condition": from_condition,
            },
        )

    write_json(
        out_dir / "batch-summary.json",
        {
            "case_id": case_id,
            "from_condition": from_condition,
            "stop_reason": stop_reason,
            "jobs": [_report_dict(item) for item in reports],
        },
    )
    return reports


def _write_job_report(out_dir: Path, report: BatchJobReport) -> None:
    unit = report.unit
    name = f"{unit.case_id}-{unit.condition}-r{unit.repetition}-report.json"
    write_json(
        out_dir / name,
        {
            "unit": asdict(unit),
            "run_id": report.run_id,
            "result_dir": report.result_dir,
            "service_total_tokens": report.service_total_tokens,
            "skipped_already_completed": report.skipped_already_completed,
            "gate": asdict(report.gate) if report.gate else None,
            "artifact_sha256": report.artifact_sha256,
        },
    )


def run_main_batch(
    paths: ProjectPaths,
    *,
    confirm_spend: bool,
    continue_after_first_case: bool = False,
    continue_luna_only: bool = False,
    continue_terra_only: bool = False,
    continue_sol_only: bool = False,
    from_index: int = 0,
    freeze_path: Path | None = None,
    experiment_config_path: Path | None = None,
    reports_dir: Path | None = None,
    run_job_fn: Callable[..., Path] = run_job,
    evaluate_fn: Callable[..., dict[str, Any]] = evaluate_result,
    skip_completed: bool = True,
    require_frozen: bool = True,
    dry_run: bool = False,
) -> list[BatchJobReport]:
    """Run the confirmatory 780-unit queue (sequential; never auto-retry).

    Default: first Luna case only (12 jobs), then ``first_case_checkpoint``.
    After human GO, ``continue_luna_only=True`` runs the remaining 348 Luna jobs
    (cases 02–30). ``continue_terra_only=True`` runs the 360 Terra jobs after Luna
    is complete. ``continue_sol_only=True`` runs the 60 Sol jobs after Luna+Terra
    (same IDs/order as the frozen queue tail). ``continue_after_first_case=True``
    runs the remaining 768 jobs (Luna + Terra + Sol). Valid model failure does
    not stop the queue. Draft sample cannot execute.
    """
    experiment_config_path = experiment_config_path or paths.main_experiment_config
    experiment = load_experiment(paths, config_path=experiment_config_path)
    raw_experiment = json.loads(experiment_config_path.read_text(encoding="utf-8"))
    freeze = freeze_path or (
        paths.root / str(raw_experiment.get("sample_freeze", "config/main_sample_freeze_v1.0.json"))
    )
    if not isinstance(freeze, Path):
        freeze = Path(freeze)
    if not freeze.is_absolute():
        freeze = paths.root / freeze

    from .main_queue import (
        UNITS_PER_CASE,
        assert_main_queue_executable,
        dry_run_ids,
        first_case_units,
        load_main_queue,
        LUNA_TERRA_UNIT_COUNT,
        luna_prefix,
        remaining_luna_after_first_case,
        remaining_main_queue,
        sol_segment,
        terra_segment,
    )

    freeze_data = json.loads(freeze.read_text(encoding="utf-8"))
    full_queue = load_main_queue(freeze)
    if dry_run:
        out_dir = reports_dir or (paths.root / "artifacts" / "main-batch")
        out_dir.mkdir(parents=True, exist_ok=True)
        ids = dry_run_ids(full_queue)
        write_json(out_dir / "dry-run-ids.json", {"count": len(ids), "unit_ids": ids})
        return []
    if not confirm_spend:
        raise RuntimeError("main-run exige --confirm-spend")
    if require_frozen:
        assert_main_queue_executable(freeze_data)

    expected_prompts = freeze_data.get("environment", {}).get("prompts_sha256")
    global_cap = int(
        raw_experiment.get("global_canonical_token_budget")
        or (freeze_data.get("limits") or {}).get(
            "global_canonical_token_budget", 180_000_000
        )
    )

    first = first_case_units(full_queue)
    segment_flags = sum(
        bool(flag)
        for flag in (
            continue_luna_only,
            continue_terra_only,
            continue_sol_only,
            continue_after_first_case,
        )
    )
    if segment_flags > 1:
        raise RuntimeError(
            "use apenas um de --continue-luna-only, --continue-terra-only, "
            "--continue-sol-only ou --continue-after-first-case"
        )
    if continue_luna_only or continue_after_first_case:
        missing_first = [
            unit
            for unit in first
            if find_completed_result(
                paths,
                unit,
                results_dir=experiment.results_dir,
                expected_prompts_sha256=expected_prompts,
            )
            is None
        ]
        if missing_first:
            raise RuntimeError(
                "continuação pós-checkpoint exige as 12 unidades Luna do primeiro caso "
                f"já concluídas; faltam {len(missing_first)}"
            )
    if continue_terra_only:
        missing_luna = [
            unit
            for unit in luna_prefix(full_queue)
            if find_completed_result(
                paths,
                unit,
                results_dir=experiment.results_dir,
                expected_prompts_sha256=expected_prompts,
            )
            is None
        ]
        if missing_luna:
            raise RuntimeError(
                "continue-terra-only exige as 360 unidades Luna já concluídas; "
                f"faltam {len(missing_luna)}"
            )
        remaining = terra_segment(full_queue)
        from_index = LUNA_TERRA_UNIT_COUNT
    elif continue_sol_only:
        missing_prefix = [
            unit
            for unit in full_queue[: LUNA_TERRA_UNIT_COUNT * 2]
            if find_completed_result(
                paths,
                unit,
                results_dir=experiment.results_dir,
                expected_prompts_sha256=expected_prompts,
            )
            is None
        ]
        if missing_prefix:
            raise RuntimeError(
                "continue-sol-only exige Luna+Terra (720) já concluídos; "
                f"faltam {len(missing_prefix)}"
            )
        remaining = sol_segment(full_queue)
        from_index = LUNA_TERRA_UNIT_COUNT * 2
    elif continue_luna_only:
        remaining = remaining_luna_after_first_case(full_queue)
        from_index = UNITS_PER_CASE
    elif continue_after_first_case:
        if from_index == 0:
            from_index = UNITS_PER_CASE
        remaining = remaining_main_queue(full_queue, from_index=from_index)
    else:
        remaining = remaining_main_queue(full_queue, from_index=from_index)
    if (
        not continue_after_first_case
        and not continue_luna_only
        and not continue_terra_only
        and not continue_sol_only
        and first
    ):
        remaining = [
            unit
            for unit in remaining
            if unit.case_id == first[0].case_id and unit.model == first[0].model
        ]

    out_dir = reports_dir or (paths.root / "artifacts" / "main-batch")
    out_dir.mkdir(parents=True, exist_ok=True)

    reports: list[BatchJobReport] = []
    stop_reason: str | None = None
    results_root = paths.root / experiment.results_dir

    def _stop(reason: str, unit: BatchUnit | None) -> None:
        nonlocal stop_reason
        stop_reason = reason
        payload: dict[str, Any] = {"reason": reason, "phase": "main"}
        if unit is not None:
            payload["at"] = asdict(unit)
        write_json(out_dir / "batch-stopped.json", payload)

    for unit in remaining:
        used = accumulated_canonical_tokens(results_root)
        if not budget_allows_next_job(used=used, cap=global_cap):
            _stop("global_token_budget_exceeded", unit)
            break

        case = select(load_public_cases(paths), unit.case_id, "Caso")
        oracle = select(load_oracles(paths), unit.case_id, "Oráculo")
        model = select(load_models(paths), unit.model, "Modelo")
        condition = select(experiment.conditions, unit.condition, "Condição")

        existing = (
            find_completed_result(
                paths,
                unit,
                results_dir=experiment.results_dir,
                expected_prompts_sha256=expected_prompts,
            )
            if skip_completed
            else None
        )
        skipped = False
        if existing is not None:
            result_dir = existing
            record = json.loads((result_dir / "record.json").read_text(encoding="utf-8"))
            skipped = True
        else:
            if run_job_fn is run_job and not os.environ.get("CURSOR_API_KEY"):
                raise RuntimeError("CURSOR_API_KEY não definida")
            try:
                result_dir = run_job_fn(
                    paths,
                    case,
                    oracle,
                    condition,
                    model,
                    unit.repetition,
                    experiment_config_path=experiment_config_path,
                )
            except TypeError:
                result_dir = run_job_fn(paths, case, oracle, condition, model, unit.repetition)
            record_path = result_dir / "record.json"
            record = json.loads(record_path.read_text(encoding="utf-8"))
            evaluation = evaluate_fn(result_dir, case, experiment)
            record["evaluation"] = evaluation
            record["status"] = "evaluated"
            if continue_sol_only:
                record["cohort"] = "original"
            write_json(record_path, record)

        gate = evaluate_gates(record, expected_prompts_sha256=expected_prompts)
        try:
            result_rel = str(result_dir.relative_to(paths.root))
        except ValueError:
            result_rel = str(result_dir)
        report = BatchJobReport(
            unit=unit,
            run_id=str(record.get("run_id")),
            result_dir=result_rel,
            gate=gate,
            service_total_tokens=service_total_tokens(record),
            artifact_sha256=artifact_hashes(result_dir),
            advanced=bool(gate.advance),
            skipped_already_completed=skipped,
            stop_reason=None if gate.advance else gate.stop_reason,
        )
        reports.append(report)
        _write_job_report(out_dir, report)
        if not gate.advance:
            _stop(gate.stop_reason or "gate_failed", unit)
            break
    else:
        if not continue_after_first_case and not continue_luna_only and not continue_terra_only and not continue_sol_only and len(reports) == UNITS_PER_CASE:
            stop_reason = "first_case_checkpoint"
            write_json(
                out_dir / "batch-complete.json",
                {
                    "reason": "first_case_checkpoint",
                    "units": len(reports),
                    "next": "continue_luna_only for remaining 348 Luna jobs (cases 02-30)",
                },
            )
        elif continue_luna_only and all(item.advanced for item in reports):
            stop_reason = "luna_segment_completed"
            write_json(
                out_dir / "batch-complete.json",
                {
                    "reason": "luna_segment_completed",
                    "units": len(reports),
                    "next": "continue_terra_only for 360 Terra jobs after explicit GO",
                },
            )
        elif continue_terra_only and all(item.advanced for item in reports):
            stop_reason = "terra_segment_completed"
            write_json(
                out_dir / "batch-complete.json",
                {
                    "reason": "terra_segment_completed",
                    "units": len(reports),
                    "next": "continue_sol_only for 60 Sol jobs after explicit GO",
                },
            )
        elif continue_sol_only and all(item.advanced for item in reports):
            stop_reason = "sol_segment_completed"
            write_json(
                out_dir / "batch-complete.json",
                {
                    "reason": "sol_segment_completed",
                    "units": len(reports),
                    "cohort": "original",
                    "next": "sol-extension-run --block ext1 after quota checkpoint",
                },
            )
        elif continue_after_first_case and all(item.advanced for item in reports):
            stop_reason = "main_queue_completed"
            write_json(
                out_dir / "batch-complete.json",
                {
                    "reason": "main_queue_completed",
                    "units": len(reports),
                    "from_index": from_index,
                },
            )
        else:
            stop_reason = "queue_segment_completed"
            write_json(
                out_dir / "batch-complete.json",
                {
                    "reason": stop_reason,
                    "units": len(reports),
                    "from_index": from_index,
                },
            )

    write_json(
        out_dir / "batch-summary.json",
        {
            "phase": "main",
            "from_index": from_index,
            "continue_after_first_case": continue_after_first_case,
            "continue_luna_only": continue_luna_only,
            "continue_terra_only": continue_terra_only,
            "continue_sol_only": continue_sol_only,
            "stop_reason": stop_reason,
            "global_canonical_tokens_used": accumulated_canonical_tokens(results_root),
            "global_canonical_token_budget": global_cap,
            "jobs": [_report_dict(item) for item in reports],
        },
    )
    return reports


def run_sol_extension_batch(
    paths: ProjectPaths,
    *,
    block: str,
    confirm_spend: bool,
    extension_config_path: Path | None = None,
    experiment_config_path: Path | None = None,
    freeze_path: Path | None = None,
    reports_dir: Path | None = None,
    run_job_fn: Callable[..., Path] = run_job,
    evaluate_fn: Callable[..., dict[str, Any]] = evaluate_result,
    skip_completed: bool = True,
    uso_atual_pct: float | None = None,
    consumo_pct_bloco_anterior: float | None = None,
) -> list[BatchJobReport]:
    """Run Ext1 or Ext2 Sol jobs (cohort=extension); shares the 780M global cap."""
    from .sol_extension import (
        BLOCK_JOBS,
        expand_sol_units_for_cases,
        extension_block_case_ids,
        load_sol_extension_config,
        quota_allows_next_block,
        select_extension_case_ids,
    )

    if block not in ("ext1", "ext2"):
        raise ValueError("block must be ext1 or ext2")
    if not confirm_spend:
        raise RuntimeError("sol-extension-run exige --confirm-spend")

    experiment_config_path = experiment_config_path or paths.main_experiment_config
    experiment = load_experiment(paths, config_path=experiment_config_path)
    raw_experiment = json.loads(experiment_config_path.read_text(encoding="utf-8"))
    freeze = freeze_path or (
        paths.root / str(raw_experiment.get("sample_freeze", "config/main_sample_freeze_v1.0.json"))
    )
    if not isinstance(freeze, Path):
        freeze = Path(freeze)
    if not freeze.is_absolute():
        freeze = paths.root / freeze
    ext_path = extension_config_path or (paths.root / "config" / "sol_extension_v1.0.json")
    if not ext_path.is_absolute():
        ext_path = paths.root / ext_path

    freeze_data = json.loads(freeze.read_text(encoding="utf-8"))
    ext_config = load_sol_extension_config(ext_path)
    all_case_ids = [str(item["id"]) for item in freeze_data.get("cases") or []]
    selected = select_extension_case_ids(freeze_data)
    if selected != list(ext_config.get("extension_case_ids") or []):
        raise RuntimeError("sol_extension config diverges from selection algorithm")
    case_ids = extension_block_case_ids(selected, block)  # type: ignore[arg-type]
    remaining = expand_sol_units_for_cases(case_ids, all_case_ids_in_order=all_case_ids)
    if len(remaining) != BLOCK_JOBS:
        raise RuntimeError(f"expected {BLOCK_JOBS} jobs for {block}, got {len(remaining)}")

    if block == "ext2":
        if uso_atual_pct is None or consumo_pct_bloco_anterior is None:
            raise RuntimeError(
                "ext2 exige --uso-atual-pct e --consumo-pct-bloco-anterior (checkpoint de cota)"
            )
        if not quota_allows_next_block(
            uso_atual_pct=uso_atual_pct,
            consumo_pct_bloco_anterior=consumo_pct_bloco_anterior,
        ):
            raise RuntimeError(
                "quota gate recusou Ext2: "
                f"{uso_atual_pct} + 1.10*{consumo_pct_bloco_anterior} > 85"
            )
    elif uso_atual_pct is not None and consumo_pct_bloco_anterior is not None:
        if not quota_allows_next_block(
            uso_atual_pct=uso_atual_pct,
            consumo_pct_bloco_anterior=consumo_pct_bloco_anterior,
        ):
            raise RuntimeError(
                "quota gate recusou Ext1: "
                f"{uso_atual_pct} + 1.10*{consumo_pct_bloco_anterior} > 85"
            )

    expected_prompts = freeze_data.get("environment", {}).get("prompts_sha256")
    global_cap = int(
        ext_config.get("global_canonical_token_budget")
        or raw_experiment.get("global_canonical_token_budget")
        or 780_000_000
    )
    out_dir = reports_dir or (paths.root / "artifacts" / "sol-extension")
    out_dir.mkdir(parents=True, exist_ok=True)
    results_root = paths.root / experiment.results_dir
    reports: list[BatchJobReport] = []
    stop_reason: str | None = None

    def _stop(reason: str, unit: BatchUnit | None) -> None:
        nonlocal stop_reason
        stop_reason = reason
        payload: dict[str, Any] = {"reason": reason, "phase": "sol_extension", "block": block}
        if unit is not None:
            payload["at"] = asdict(unit)
        write_json(out_dir / "batch-stopped.json", payload)

    for unit in remaining:
        used = accumulated_canonical_tokens(results_root)
        if not budget_allows_next_job(used=used, cap=global_cap):
            _stop("global_token_budget_exceeded", unit)
            break

        case = select(load_public_cases(paths), unit.case_id, "Caso")
        oracle = select(load_oracles(paths), unit.case_id, "Oráculo")
        model = select(load_models(paths), unit.model, "Modelo")
        condition = select(experiment.conditions, unit.condition, "Condição")

        existing = (
            find_completed_result(
                paths,
                unit,
                results_dir=experiment.results_dir,
                expected_prompts_sha256=expected_prompts,
            )
            if skip_completed
            else None
        )
        skipped = False
        if existing is not None:
            result_dir = existing
            record = json.loads((result_dir / "record.json").read_text(encoding="utf-8"))
            skipped = True
        else:
            if run_job_fn is run_job and not os.environ.get("CURSOR_API_KEY"):
                raise RuntimeError("CURSOR_API_KEY não definida")
            try:
                result_dir = run_job_fn(
                    paths,
                    case,
                    oracle,
                    condition,
                    model,
                    unit.repetition,
                    experiment_config_path=experiment_config_path,
                )
            except TypeError:
                result_dir = run_job_fn(paths, case, oracle, condition, model, unit.repetition)
            record_path = result_dir / "record.json"
            record = json.loads(record_path.read_text(encoding="utf-8"))
            evaluation = evaluate_fn(result_dir, case, experiment)
            record["evaluation"] = evaluation
            record["status"] = "evaluated"
            record["cohort"] = "extension"
            record["sol_extension_block"] = block
            write_json(record_path, record)

        gate = evaluate_gates(record, expected_prompts_sha256=expected_prompts)
        try:
            result_rel = str(result_dir.relative_to(paths.root))
        except ValueError:
            result_rel = str(result_dir)
        report = BatchJobReport(
            unit=unit,
            run_id=str(record.get("run_id")),
            result_dir=result_rel,
            gate=gate,
            service_total_tokens=service_total_tokens(record),
            artifact_sha256=artifact_hashes(result_dir),
            advanced=bool(gate.advance),
            skipped_already_completed=skipped,
            stop_reason=None if gate.advance else gate.stop_reason,
        )
        reports.append(report)
        _write_job_report(out_dir, report)
        if not gate.advance:
            _stop(gate.stop_reason or "gate_failed", unit)
            break
    else:
        if all(item.advanced for item in reports):
            stop_reason = f"sol_extension_{block}_completed"
            write_json(
                out_dir / "batch-complete.json",
                {
                    "reason": stop_reason,
                    "block": block,
                    "units": len(reports),
                    "cohort": "extension",
                    "case_ids": case_ids,
                },
            )

    write_json(
        out_dir / "batch-summary.json",
        {
            "phase": "sol_extension",
            "block": block,
            "cohort": "extension",
            "stop_reason": stop_reason,
            "global_canonical_tokens_used": accumulated_canonical_tokens(results_root),
            "global_canonical_token_budget": global_cap,
            "jobs": [_report_dict(item) for item in reports],
        },
    )
    return reports


def _report_dict(report: BatchJobReport) -> dict[str, Any]:
    return {
        "unit": asdict(report.unit),
        "run_id": report.run_id,
        "result_dir": report.result_dir,
        "service_total_tokens": report.service_total_tokens,
        "skipped_already_completed": report.skipped_already_completed,
        "gate": asdict(report.gate) if report.gate else None,
        "artifact_sha256": report.artifact_sha256,
        "advanced": report.advanced,
        "stop_reason": report.stop_reason,
    }
