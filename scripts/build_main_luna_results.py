#!/usr/bin/env python3
"""Build machine-readable Luna segment results from results/main/*/record.json."""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from tcc_pilot.batch_gates import classify_model_outcome, evaluate_gates
from tcc_pilot.main_queue import latin_square_conditions

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "main"
FREEZE = ROOT / "config" / "main_sample_freeze_v1.0.json"
SHORTLIST_LABELS = {
    "main-case-01": ("urllib3", "CWE-295"),
    "main-case-02": ("html-sanitizer", "CWE-79"),
    "main-case-03": ("GitPython", "CWE-20"),
    "main-case-04": ("jwcrypto", "CWE-345"),
    "main-case-05": ("Werkzeug", "CWE-20"),
    "main-case-06": ("requests", "CWE-200"),
    "main-case-07": ("RestrictedPython", "CWE-913"),
    "main-case-08": ("Jinja", "CWE-79"),
    "main-case-09": ("waitress", "CWE-367"),
    "main-case-10": ("aiohttp", "CWE-772"),
    "main-case-11": ("MechanicalSoup", "CWE-20"),
    "main-case-12": ("starlette", "CWE-770"),
    "main-case-13": ("cookiecutter", "CWE-78"),
    "main-case-14": ("flask-cors", "CWE-346"),
    "main-case-15": ("dnspython", "CWE-696"),
    "main-case-16": ("Authlib", "CWE-354"),
    "main-case-17": ("h11", "CWE-444"),
    "main-case-18": ("Bottle", "CWE-93"),
    "main-case-19": ("HTTPX", "CWE-20"),
    "main-case-20": ("python-ecdsa", "CWE-20"),
    "main-case-21": ("Flask", "CWE-539"),
    "main-case-22": ("Django", "CWE-89"),
    "main-case-23": ("Gunicorn", "CWE-444"),
    "main-case-24": ("Paramiko", "CWE-345"),
    "main-case-25": ("python-jose", "CWE-327"),
    "main-case-26": ("treq", "CWE-200"),
    "main-case-27": ("Daphne", "CWE-444"),
    "main-case-28": ("PyYAML", "CWE-20"),
    "main-case-29": ("lxml", "CWE-79"),
    "main-case-30": ("Uvicorn", "CWE-74"),
}
COND_META = {
    "A": ("single", "snapshot", False, False),
    "B": ("single", "history", True, False),
    "C": ("multi", "snapshot", False, True),
    "D": ("multi", "history", True, True),
}


def accounting_valid(record: dict) -> bool:
    tokens = record.get("total_tokens") or {}
    service = int(record.get("service_total_tokens") or 0)
    if not service:
        service = int(tokens.get("input_tokens", 0)) + int(tokens.get("output_tokens", 0))
    sdk = int(record.get("sdk_total_tokens") or tokens.get("total_tokens") or 0)
    cw = int(tokens.get("cache_write_tokens", 0))
    cr = int(tokens.get("cache_read_tokens", 0))
    if sdk == 0 and service == 0:
        return False
    return service + cw + cr == sdk


def case_index(case_id: str) -> int:
    return int(case_id.split("-")[-1]) - 1


def build() -> tuple[dict, dict]:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    prompts = freeze["environment"]["prompts_sha256"]
    package_hashes = {
        item["id"]: item.get("package_content_sha256") for item in freeze.get("cases") or []
    }

    best: dict[tuple[str, str, int], tuple[str, Path, dict]] = {}
    orphans: list[dict] = []
    for path in RESULTS.glob("*/record.json"):
        record = json.loads(path.read_text(encoding="utf-8"))
        if "luna" not in str(record.get("model_id", "")).lower():
            continue
        if not record.get("evaluation"):
            orphans.append(
                {
                    "run_id": record.get("run_id"),
                    "case_id": record.get("case_id"),
                    "condition": record.get("condition"),
                    "repetition": record.get("repetition"),
                    "status": record.get("status"),
                    "result_dir": str(path.parent.relative_to(ROOT)),
                }
            )
            continue
        gate = evaluate_gates(record, expected_prompts_sha256=prompts)
        if not gate.advance:
            continue
        key = (str(record["case_id"]), str(record["condition"]), int(record["repetition"]))
        run_id = str(record.get("run_id") or "")
        prev = best.get(key)
        if prev is None or run_id > prev[0]:
            best[key] = (run_id, path, record)

    if len(best) != 360:
        raise SystemExit(f"expected 360 advance units, got {len(best)}")

    units: list[dict] = []
    for (case_id, condition, repetition), (run_id, path, record) in sorted(
        best.items(), key=lambda item: (item[0][0], item[0][1], item[0][2])
    ):
        outcome, category, inclusion = classify_model_outcome(record)
        orch, ctx, hist, multi = COND_META[condition]
        short, cwe = SHORTLIST_LABELS[case_id]
        order = latin_square_conditions(case_index(case_id))
        tokens = record.get("total_tokens") or {}
        evaluation = record.get("evaluation") or {}
        generated = record.get("generated_test_files") or []
        v_exits = [run.get("exit_code") for run in evaluation.get("vulnerable_runs") or []]
        f_exits = [run.get("exit_code") for run in evaluation.get("fixed_runs") or []]
        service = int(record.get("service_total_tokens") or 0)
        if not service:
            service = int(tokens.get("input_tokens", 0)) + int(tokens.get("output_tokens", 0))
        sdk = int(record.get("sdk_total_tokens") or tokens.get("total_tokens") or 0)
        gate = evaluate_gates(record, expected_prompts_sha256=prompts)
        units.append(
            {
                "unit_id": f"{case_id}-{condition}-luna-r{repetition}",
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
                "run_id": run_id,
                "model_id": record.get("model_id"),
                "model_params": "1m/medium/false",
                "success": bool(evaluation.get("success")),
                "model_outcome": outcome,
                "failure_category": category,
                "analysis_inclusion": bool(inclusion and gate.advance),
                "service_total_tokens": service,
                "sdk_total_tokens": sdk,
                "token_stop_triggered": bool(record.get("token_stop_triggered")),
                "accounting_valid": accounting_valid(record),
                "test_file": generated[0] if generated else None,
                "V_exit_codes": v_exits,
                "F_exit_codes": f_exits,
                "vulnerable_behavioral_failure": evaluation.get("vulnerable_behavioral_failure"),
                "fixed_pass": evaluation.get("fixed_pass"),
                "package_content_sha256": package_hashes.get(case_id),
                "result_dir": str(path.parent.relative_to(ROOT)),
            }
        )

    n_ok = sum(1 for u in units if u["success"])
    payload = {
        "schema_version": 1,
        "experiment": "main-confirmatory-n30-v1",
        "segment": "luna",
        "baseline": "main-experiment-baseline-v1.0",
        "sample_freeze": "config/main_sample_freeze_v1.0.json",
        "n_units": len(units),
        "n_successes": n_ok,
        "n_valid_failures": sum(1 for u in units if u["model_outcome"] == "valid_failure"),
        "protocol_deviations_in_official_units": 0,
        "service_tokens_total": sum(u["service_total_tokens"] for u in units),
        "prompts_sha256": prompts,
        "model_id": "gpt-5.6-luna",
        "model_params": {"context": "1m", "reasoning": "medium", "fast": "false"},
        "orphan_incomplete_runs": orphans,
        "panel_reconcile_note": {
            "csv": "usage-events-2026-08-31.csv (local)",
            "window_utc": "2026-08-30T00:56:41Z .. 2026-08-31T17:31:17Z",
            "panel_luna_rows": 1454,
            "panel_total_tokens_with_cache_components": 264795638,
            "harness_service_total_tokens": sum(u["service_total_tokens"] for u in units),
            "kind": "Included",
            "max_mode": "No",
            "model_ui": "gpt-5.6-luna-medium",
        },
        "units": units,
    }
    aggregates = {
        "by_condition": _bucket(units, key=lambda u: u["condition"]),
        "by_case": _bucket(units, key=lambda u: u["case_short"]),
        "by_case_id": _bucket(units, key=lambda u: u["case_id"]),
        "by_cwe": _bucket(units, key=lambda u: u["cwe"]),
        "by_context": _bucket(units, key=lambda u: u["context"]),
        "by_orchestration": _bucket(units, key=lambda u: u["orchestration"]),
        "failure_categories": dict(Counter(u["failure_category"] for u in units if not u["success"])),
        "success_rate_overall": n_ok / len(units),
    }
    return payload, aggregates


def _bucket(units: list[dict], *, key) -> dict:
    groups: dict[str, list[dict]] = defaultdict(list)
    for unit in units:
        groups[str(key(unit))].append(unit)
    out = {}
    for name, items in sorted(groups.items()):
        n = len(items)
        ok = sum(1 for item in items if item["success"])
        tok = sum(item["service_total_tokens"] for item in items)
        out[name] = {"n": n, "ok": ok, "tok": tok, "rate": ok / n if n else 0.0}
    return out


def write_csv(units: list[dict], path: Path) -> None:
    fields = [
        "unit_id",
        "case_id",
        "case_short",
        "cwe",
        "condition",
        "repetition",
        "orchestration",
        "context",
        "run_id",
        "success",
        "model_outcome",
        "failure_category",
        "analysis_inclusion",
        "service_total_tokens",
        "sdk_total_tokens",
        "token_stop_triggered",
        "accounting_valid",
        "test_file",
        "result_dir",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for unit in units:
            writer.writerow({field: unit.get(field) for field in fields})


def main() -> None:
    payload, aggregates = build()
    out_dir = ROOT / "docs" / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    units_path = out_dir / "main_luna_units.json"
    agg_path = out_dir / "main_luna_aggregates.json"
    csv_path = out_dir / "main_luna_units.csv"
    units_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    agg_path.write_text(json.dumps(aggregates, indent=2) + "\n", encoding="utf-8")
    write_csv(payload["units"], csv_path)
    print(f"Wrote {units_path}")
    print(f"Wrote {agg_path}")
    print(f"Wrote {csv_path}")
    print(
        f"n={payload['n_units']} ok={payload['n_successes']} "
        f"fail={payload['n_valid_failures']} tokens={payload['service_tokens_total']}"
    )


if __name__ == "__main__":
    main()
