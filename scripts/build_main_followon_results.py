#!/usr/bin/env python3
"""Package official Terra (360) and Sol (original 60 + Ext1 60) units.

Official dir = newest results/main record that already passes advance gates,
the same rule as find_completed_result. Does not rewrite record.json.
Sol confirmatory_inclusion stays false. protocol_complete requires four phases
whose status is finished, completed, or ok.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from build_main_luna_results import COND_META, SHORTLIST_LABELS, case_index  # noqa: E402
from tcc_pilot.batch_gates import classify_model_outcome, evaluate_gates  # noqa: E402
from tcc_pilot.batch_supervisor import BatchUnit, find_completed_result  # noqa: E402
from tcc_pilot.domain import ProjectPaths  # noqa: E402
from tcc_pilot.main_queue import latin_square_conditions, load_main_queue, terra_segment  # noqa: E402
from tcc_pilot.sol_extension import (  # noqa: E402
    classify_cohort,
    expand_sol_units_for_cases,
    extension_unit_ids_from_config,
    original_unit_ids_from_queue,
)

RESULTS = ROOT / "results" / "main"
FREEZE_PATH = ROOT / "config" / "main_sample_freeze_v1.0.json"
EXT_PATH = ROOT / "config" / "sol_extension_v1.0.json"
OUT_DIR = ROOT / "docs" / "data"
FINISHED = {"finished", "completed", "ok"}
CSV_FIELDS = [
    "unit_id",
    "case_id",
    "case_short",
    "cwe",
    "condition",
    "repetition",
    "orchestration",
    "context",
    "cohort",
    "sol_block",
    "run_id",
    "success",
    "model_outcome",
    "failure_category",
    "analysis_inclusion",
    "protocol_complete",
    "confirmatory_inclusion",
    "observation_inclusion",
    "error_phase_count",
    "nonempty_error_reports",
    "phase_statuses",
    "service_total_tokens",
    "sdk_total_tokens",
    "token_stop_triggered",
    "accounting_valid",
    "test_file",
    "result_dir",
]


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _service(record: dict) -> int:
    if record.get("service_total_tokens") is not None:
        return int(record["service_total_tokens"])
    tokens = record.get("total_tokens") or {}
    return int(tokens.get("input_tokens", 0)) + int(tokens.get("output_tokens", 0))


def _sdk(record: dict) -> int:
    if record.get("sdk_total_tokens") is not None:
        return int(record["sdk_total_tokens"])
    tokens = record.get("total_tokens") or {}
    return int(tokens.get("total_tokens", 0))


def _accounting_valid(record: dict) -> bool:
    tokens = record.get("total_tokens") or {}
    service = _service(record)
    sdk = _sdk(record)
    cw = int(tokens.get("cache_write_tokens", 0))
    cr = int(tokens.get("cache_read_tokens", 0))
    if sdk == 0 and service == 0:
        return False
    return service + cw + cr == sdk


def _phase_audit(record: dict, result_dir: Path) -> dict:
    phases = record.get("phases") or []
    statuses = [str(phase.get("status") or "") for phase in phases]
    error_phases = [phase for phase in phases if str(phase.get("status")) not in FINISHED]
    nonempty = 0
    messages = 0
    for phase in error_phases:
        if str(phase.get("error_message") or "").strip():
            messages += 1
        report_name = str(phase.get("report_file") or "")
        report = result_dir / "phases" / report_name if report_name else None
        if report is not None and report.is_file() and report.stat().st_size > 1:
            nonempty += 1
    complete = len(phases) == 4 and not error_phases
    return {
        "protocol_complete": complete,
        "error_phase_count": len(error_phases),
        "nonempty_error_reports": nonempty,
        "error_phases_with_message": messages,
        "phase_statuses": "|".join(statuses),
    }


def _official_dir(unit: BatchUnit, prompts: str) -> Path | None:
    return find_completed_result(
        ProjectPaths(ROOT),
        unit,
        results_dir="results/main",
        expected_prompts_sha256=prompts,
    )


def _unit_row(
    record: dict,
    path: Path,
    *,
    prompts: str,
    package_hashes: dict,
    cohort: str | None,
    sol_block: str | None,
    confirmatory: bool,
) -> dict:
    case_id = str(record["case_id"])
    condition = str(record["condition"])
    repetition = int(record["repetition"])
    model_id = str(record.get("model_id", "")).lower()
    if "sol" in model_id:
        model_label = "sol"
    elif "terra" in model_id:
        model_label = "terra"
    else:
        raise SystemExit(f"unexpected model_id {record.get('model_id')!r} in {path}")
    outcome, category, inclusion = classify_model_outcome(record)
    orch, ctx, hist, multi = COND_META[condition]
    short, cwe = SHORTLIST_LABELS[case_id]
    order = latin_square_conditions(case_index(case_id))
    tokens = record.get("total_tokens") or {}
    evaluation = record.get("evaluation") or {}
    generated = record.get("generated_test_files") or []
    test_file = generated[0] if generated else None
    if not isinstance(test_file, str):
        test_file = None
    gate = evaluate_gates(record, expected_prompts_sha256=prompts)
    audit = _phase_audit(record, path)
    protocol_complete = bool(audit["protocol_complete"])
    analysis_inclusion = bool(inclusion and gate.advance)
    return {
        "unit_id": f"{case_id}-{condition}-{model_label}-r{repetition}",
        "case_id": case_id,
        "case_label": short,
        "case_short": short,
        "cwe": cwe,
        "condition": condition,
        "latin_square_position": order.index(condition) + 1,
        "orchestration": orch,
        "context": ctx,
        "factor_history": hist,
        "factor_multi": multi,
        "repetition": repetition,
        "cohort": cohort,
        "sol_block": sol_block,
        "run_id": record.get("run_id"),
        "model_id": record.get("model_id"),
        "model_params": "1m/medium/false",
        "success": bool(evaluation.get("success")),
        "model_outcome": outcome,
        "failure_category": category,
        "analysis_inclusion": analysis_inclusion,
        "protocol_complete": protocol_complete,
        "confirmatory_inclusion": bool(confirmatory and protocol_complete and analysis_inclusion),
        "observation_inclusion": bool((not confirmatory) and protocol_complete and analysis_inclusion),
        "error_phase_count": audit["error_phase_count"],
        "nonempty_error_reports": audit["nonempty_error_reports"],
        "error_phases_with_message": audit["error_phases_with_message"],
        "phase_statuses": audit["phase_statuses"],
        "service_total_tokens": _service(record),
        "sdk_total_tokens": _sdk(record),
        "cache_write_tokens": int(tokens.get("cache_write_tokens", 0)),
        "cache_read_tokens": int(tokens.get("cache_read_tokens", 0)),
        "token_stop_triggered": bool(record.get("token_stop_triggered")),
        "accounting_valid": _accounting_valid(record),
        "test_file": test_file,
        "V_exit_codes": [run.get("exit_code") for run in evaluation.get("vulnerable_runs") or []],
        "F_exit_codes": [run.get("exit_code") for run in evaluation.get("fixed_runs") or []],
        "vulnerable_behavioral_failure": evaluation.get("vulnerable_behavioral_failure"),
        "fixed_pass": evaluation.get("fixed_pass"),
        "package_content_sha256": package_hashes.get(case_id),
        "result_dir": str(path.relative_to(ROOT)),
    }


def _bucket(units: list[dict], *, key, success_key: str = "success") -> dict:
    groups: dict[str, list[dict]] = defaultdict(list)
    for unit in units:
        groups[str(key(unit))].append(unit)
    out = {}
    for name, items in sorted(groups.items()):
        n = len(items)
        ok = sum(1 for item in items if item[success_key])
        tok = sum(item["service_total_tokens"] for item in items)
        out[name] = {"n": n, "ok": ok, "tok": tok, "rate": ok / n if n else 0.0}
    return out


def _require(units: list[BatchUnit], found: dict[str, Path], label: str) -> None:
    missing = [unit.unit_id for unit in units if unit.unit_id not in found]
    if missing:
        raise SystemExit(f"{label}: missing {len(missing)} official units: {missing[:12]}")


def build_terra(freeze: dict, prompts: str, package_hashes: dict) -> tuple[dict, dict]:
    queue = load_main_queue(FREEZE_PATH)
    units_q = terra_segment(queue)
    found: dict[str, Path] = {}
    for unit in units_q:
        path = _official_dir(unit, prompts)
        if path is not None:
            found[unit.unit_id] = path
    _require(units_q, found, "terra")
    rows = []
    for unit in units_q:
        path = found[unit.unit_id]
        record = _load(path / "record.json")
        rows.append(
            _unit_row(
                record,
                path,
                prompts=prompts,
                package_hashes=package_hashes,
                cohort="original",
                sol_block=None,
                confirmatory=True,
            )
        )
    confirmatory = [row for row in rows if row["confirmatory_inclusion"]]
    payload = _payload(
        segment="terra",
        rows=rows,
        prompts=prompts,
        extra={
            "n_protocol_complete": sum(1 for row in rows if row["protocol_complete"]),
            "n_confirmatory": len(confirmatory),
            "n_technical_incomplete": sum(1 for row in rows if not row["protocol_complete"]),
            "role": "confirmatory_with_luna",
        },
    )
    aggregates = {
        "official_advance": _bucket(rows, key=lambda row: "all"),
        "by_condition_official": _bucket(rows, key=lambda row: row["condition"]),
        "by_condition_confirmatory": _bucket(confirmatory, key=lambda row: row["condition"]),
        "by_case_confirmatory": _bucket(confirmatory, key=lambda row: row["case_id"]),
        "by_context_confirmatory": _bucket(confirmatory, key=lambda row: row["context"]),
        "by_orchestration_confirmatory": _bucket(confirmatory, key=lambda row: row["orchestration"]),
        "failure_categories_official": dict(
            Counter(row["failure_category"] for row in rows if not row["success"])
        ),
        "failure_categories_confirmatory": dict(
            Counter(row["failure_category"] for row in confirmatory if not row["success"])
        ),
        "outcomes_official": dict(Counter(row["model_outcome"] for row in rows)),
        "incomplete_units": [
            {
                "unit_id": row["unit_id"],
                "phase_statuses": row["phase_statuses"],
                "model_outcome": row["model_outcome"],
                "failure_category": row["failure_category"],
                "service_total_tokens": row["service_total_tokens"],
            }
            for row in rows
            if not row["protocol_complete"]
        ],
    }
    return payload, aggregates


def build_sol(freeze: dict, prompts: str, package_hashes: dict, extension: dict) -> tuple[dict, dict]:
    queue = load_main_queue(FREEZE_PATH)
    case_ids = [str(item["id"]) for item in freeze["cases"]]
    original_ids = original_unit_ids_from_queue(queue)
    extension_ids = extension_unit_ids_from_config(extension, all_case_ids_in_order=case_ids)
    ext1_cases = list(extension["extension_blocks"]["ext1"]["case_ids"])
    ext2_cases = list(extension["extension_blocks"]["ext2"]["case_ids"])
    ext1_units = expand_sol_units_for_cases(ext1_cases, all_case_ids_in_order=case_ids)
    ext2_units = expand_sol_units_for_cases(ext2_cases, all_case_ids_in_order=case_ids)
    original_sol = [unit for unit in queue if unit.model == "sol"]
    planned = original_sol + ext1_units
    found: dict[str, Path] = {}
    for unit in planned:
        path = _official_dir(unit, prompts)
        if path is not None:
            found[unit.unit_id] = path
    _require(planned, found, "sol original+ext1")
    ext2_found = [unit.unit_id for unit in ext2_units if _official_dir(unit, prompts) is not None]
    if ext2_found:
        raise SystemExit(f"ext2 official units exist but were not authorized: {ext2_found[:8]}")

    rows = []
    for unit in planned:
        path = found[unit.unit_id]
        record = _load(path / "record.json")
        cohort = classify_cohort(unit.unit_id, original_ids=original_ids, extension_ids=extension_ids)
        if cohort is None:
            raise SystemExit(f"unclassified sol unit {unit.unit_id}")
        block = "original" if cohort == "original" else "ext1"
        recorded = record.get("cohort")
        if recorded is not None and recorded != cohort:
            raise SystemExit(
                f"{unit.unit_id} record cohort {recorded!r} != aggregator {cohort!r}"
            )
        rows.append(
            _unit_row(
                record,
                path,
                prompts=prompts,
                package_hashes=package_hashes,
                cohort=cohort,
                sol_block=block,
                confirmatory=False,
            )
        )
    if any(row["confirmatory_inclusion"] for row in rows):
        raise SystemExit("sol units must not enter confirmatory_inclusion")

    incomplete = [row for row in rows if not row["protocol_complete"]]
    observed = [row for row in rows if row["observation_inclusion"]]
    payload = _payload(
        segment="sol",
        rows=rows,
        prompts=prompts,
        extra={
            "cohorts": ["original", "extension"],
            "blocks_included": ["original", "ext1"],
            "ext2_executed": False,
            "n_protocol_complete": len(observed),
            "n_technical_incomplete": len(incomplete),
            "n_observation": len(observed),
            "n_observation_success": sum(1 for row in observed if row["success"]),
            "nonempty_error_reports": sum(row["nonempty_error_reports"] for row in rows),
            "error_phases_with_message": sum(row["error_phases_with_message"] for row in rows),
            "role": "not_confirmatory",
            "disposition": "docs/SOL_DISPOSITION.md",
        },
    )
    aggregates = {
        "by_block": _bucket(rows, key=lambda row: row["sol_block"]),
        "by_cohort": _bucket(rows, key=lambda row: row["cohort"]),
        "by_case": {
            case: {
                "n": len(items),
                "protocol_complete": sum(1 for item in items if item["protocol_complete"]),
                "success_among_complete": sum(
                    1 for item in items if item["protocol_complete"] and item["success"]
                ),
                "incomplete": sum(1 for item in items if not item["protocol_complete"]),
                "tok": sum(item["service_total_tokens"] for item in items),
            }
            for case, items in sorted(
                _group(rows, lambda row: row["case_id"]).items()
            )
        },
        "outcomes_incomplete": dict(Counter(row["model_outcome"] for row in incomplete)),
        "outcomes_observed": dict(Counter(row["model_outcome"] for row in observed)),
        "failure_categories_observed": dict(
            Counter(row["failure_category"] for row in observed if not row["success"])
        ),
        "incomplete_by_error_count": dict(Counter(row["error_phase_count"] for row in incomplete)),
        "incomplete_with_test": sum(1 for row in incomplete if row["test_file"]),
        "incomplete_without_test": sum(1 for row in incomplete if not row["test_file"]),
        "phase_status_patterns_incomplete": dict(
            Counter(row["phase_statuses"] for row in incomplete).most_common(8)
        ),
    }
    return payload, aggregates


def _group(rows: list[dict], key) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        groups[str(key(row))].append(row)
    return groups


def _payload(*, segment: str, rows: list[dict], prompts: str, extra: dict) -> dict:
    n_ok = sum(1 for row in rows if row["success"])
    body = {
        "schema_version": 1,
        "experiment": "main-confirmatory-n30-v1",
        "segment": segment,
        "baseline": "main-experiment-baseline-v1.0",
        "amendment": "sol-extension-amendment-v1.0" if segment == "sol" else None,
        "sample_freeze": "config/main_sample_freeze_v1.0.json",
        "n_units": len(rows),
        "n_successes": n_ok,
        "n_valid_failures": sum(1 for row in rows if row["model_outcome"] == "valid_failure"),
        "service_tokens_total": sum(row["service_total_tokens"] for row in rows),
        "prompts_sha256": prompts,
        "model_params": {"context": "1m", "reasoning": "medium", "fast": "false"},
        "selection": "newest results/main dir that passes evaluate_gates.advance",
    }
    body.update(extra)
    body["units"] = rows
    return body


def write_csv(units: list[dict], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for unit in units:
            writer.writerow({field: unit.get(field) for field in CSV_FIELDS})


def _write(stem: str, payload: dict, aggregates: dict) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    units_path = OUT_DIR / f"{stem}.json"
    agg_path = OUT_DIR / f"{stem.replace('_units', '_aggregates')}.json"
    csv_path = OUT_DIR / f"{stem}.csv"
    units_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    agg_path.write_text(json.dumps(aggregates, indent=2) + "\n", encoding="utf-8")
    write_csv(payload["units"], csv_path)
    print(
        f"{payload['segment']}: n={payload['n_units']} ok={payload['n_successes']} "
        f"protocol_complete={payload.get('n_protocol_complete')} "
        f"tokens={payload['service_tokens_total']}"
    )
    print(f"Wrote {units_path}")
    print(f"Wrote {agg_path}")
    print(f"Wrote {csv_path}")


def main() -> None:
    freeze = _load(FREEZE_PATH)
    extension = _load(EXT_PATH)
    prompts = freeze["environment"]["prompts_sha256"]
    package_hashes = {
        item["id"]: item.get("package_content_sha256") for item in freeze.get("cases") or []
    }
    terra_payload, terra_agg = build_terra(freeze, prompts, package_hashes)
    sol_payload, sol_agg = build_sol(freeze, prompts, package_hashes, extension)
    _write("main_terra_units", terra_payload, terra_agg)
    _write("main_sol_units", sol_payload, sol_agg)


if __name__ == "__main__":
    main()
