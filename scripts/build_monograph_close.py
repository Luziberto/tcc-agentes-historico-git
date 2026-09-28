#!/usr/bin/env python3
"""Aggregate confirmatory, observational and panel figures for the monograph.

Reads packaged Luna/Terra units, Kimi/GLM stratum records and the usage CSV.
Dollar amounts come from the researcher panel snapshot (100% of quota = US$ 400).
Claude rows are omitted from the study total.
"""

from __future__ import annotations

import csv
import json
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "data" / "monograph_close_v1.json"
CSV_PATH = Path("/home/luziberto/Downloads/usage-events-2026-09-22.csv")
FINISHED = {"finished", "completed", "ok"}
TERRA_INCOMPLETE = {
    "main-case-07-D-terra-r3",
    "main-case-15-B-terra-r1",
    "main-case-16-D-terra-r1",
    "main-case-19-C-terra-r3",
}
QUOTA_USD = 400.0
PANEL = [
    {"model": "gpt-5.6-luna-medium", "label": "Luna", "tokens": 264_800_000, "pct": 4.6, "in_study": True},
    {"model": "gpt-5.6-terra-medium", "label": "Terra", "tokens": 196_400_000, "pct": 38.9, "in_study": True},
    {"model": "gpt-5.6-sol-medium", "label": "Sol", "tokens": 40_600_000, "pct": 24.3, "in_study": True},
    {"model": "kimi-k3-high", "label": "Kimi", "tokens": 66_200_000, "pct": 17.5, "in_study": True},
    {"model": "glm-5.2-high", "label": "GLM", "tokens": 104_600_000, "pct": 11.3, "in_study": True},
]


def _wall_seconds(result_dir: str) -> float | None:
    path = ROOT / result_dir / "record.json"
    if not path.is_file():
        return None
    record = json.loads(path.read_text(encoding="utf-8"))
    try:
        start = datetime.fromisoformat(str(record["started_at"]).replace("Z", "+00:00"))
        end = datetime.fromisoformat(str(record["finished_at"]).replace("Z", "+00:00"))
    except (KeyError, ValueError):
        return None
    return (end - start).total_seconds()


def _condition_bucket(units: list[dict]) -> dict:
    out = {}
    for condition in "ABCD":
        subset = [unit for unit in units if unit.get("condition") == condition]
        tokens = [int(unit.get("service_total_tokens") or 0) for unit in subset]
        successes = sum(1 for unit in subset if unit.get("success"))
        walls = [value for unit in subset if (value := _wall_seconds(unit["result_dir"])) is not None]
        out[condition] = {
            "n": len(subset),
            "success": successes,
            "tokens_sum": sum(tokens),
            "tokens_median": int(statistics.median(tokens)) if tokens else None,
            "tokens_per_success": round(sum(tokens) / successes) if successes else None,
            "duration_median_s": int(statistics.median(walls)) if walls else None,
        }
    return out


def _failure_split(units: list[dict]) -> dict:
    fails_fixed = passes_vulnerable = other = 0
    for unit in units:
        if unit.get("success"):
            continue
        if unit.get("vulnerable_behavioral_failure") and not unit.get("fixed_pass"):
            fails_fixed += 1
        elif not unit.get("vulnerable_behavioral_failure") and unit.get("fixed_pass"):
            passes_vulnerable += 1
        else:
            other += 1
    return {
        "fails_on_fixed_after_behavioral_v": fails_fixed,
        "passes_fixed_without_behavioral_v": passes_vulnerable,
        "neither": other,
        "categories": dict(Counter(unit.get("failure_category") for unit in units)),
    }


def _confirmatory(path: str, drop: set[str] | None = None) -> dict:
    units = json.loads((ROOT / path).read_text(encoding="utf-8"))["units"]
    if drop:
        units = [unit for unit in units if unit.get("unit_id") not in drop]
    return {
        "n": len(units),
        "success": sum(1 for unit in units if unit.get("success")),
        "service_tokens": sum(int(unit.get("service_total_tokens") or 0) for unit in units),
        "by_condition": _condition_bucket(units),
        "failures": _failure_split(units),
    }


def _stratum(results_dir: str, cohort: str) -> dict:
    rows = []
    root = ROOT / results_dir
    for path in sorted(root.glob("*/record.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        if record.get("cohort") != cohort or record.get("status") != "evaluated":
            continue
        phases = record.get("phases") or []
        complete = len(phases) == 4 and all(str(phase.get("status")) in FINISHED for phase in phases)
        rows.append(
            {
                "case": record.get("case_id"),
                "complete": complete,
                "success": bool((record.get("evaluation") or {}).get("success")),
                "tokens": int(record.get("service_total_tokens") or 0),
            }
        )
    by_case = {}
    for case in sorted({row["case"] for row in rows}):
        subset = [row for row in rows if row["case"] == case]
        by_case[case] = {
            "n": len(subset),
            "protocol_complete": sum(1 for row in subset if row["complete"]),
            "success": sum(1 for row in subset if row["success"]),
        }
    return {
        "n": len(rows),
        "protocol_complete": sum(1 for row in rows if row["complete"]),
        "success": sum(1 for row in rows if row["success"]),
        "service_tokens": sum(row["tokens"] for row in rows),
        "by_case": by_case,
    }


def _csv_totals() -> dict:
    if not CSV_PATH.is_file():
        return {"path": str(CSV_PATH), "present": False}
    totals: dict[str, int] = defaultdict(int)
    with CSV_PATH.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            raw = (row.get("Total Tokens") or "").strip()
            totals[row.get("Model") or ""] += int(raw) if raw else 0
    return {
        "path": str(CSV_PATH),
        "present": True,
        "glm-5.2-high": totals.get("glm-5.2-high", 0),
        "kimi-k3-high": totals.get("kimi-k3-high", 0),
        "gpt-5.6-sol-medium": totals.get("gpt-5.6-sol-medium", 0),
        "note": "Este export não contém as linhas gpt-5.6-luna-medium nem gpt-5.6-terra-medium; esses totais vêm do painel e de exports anteriores.",
    }


def build() -> dict:
    panel = []
    for row in PANEL:
        item = dict(row)
        item["usd"] = round(row["pct"] / 100 * QUOTA_USD, 2)
        panel.append(item)
    study = [row for row in panel if row["in_study"]]
    return {
        "schema_version": 1,
        "quota_full_usd": QUOTA_USD,
        "usd_per_percentage_point": QUOTA_USD / 100,
        "panel_study": study,
        "panel_study_pct": round(sum(row["pct"] for row in study), 1),
        "panel_study_usd": round(sum(row["usd"] for row in study), 2),
        "claude_excluded": True,
        "luna": _confirmatory("docs/data/main_luna_units.json"),
        "terra_confirmatory": _confirmatory("docs/data/main_terra_units.json", TERRA_INCOMPLETE),
        "kimi_stratum": _stratum("results/kimi-stratum", "kimi_stratum"),
        "glm_stratum": _stratum("results/glm-stratum", "glm_stratum"),
        "csv_crosscheck": _csv_totals(),
    }


def main() -> None:
    payload = build()
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
