#!/usr/bin/env python3
"""Offline reconcile of Cursor usage CSV/rows vs a TCC pilot record.json.

Never fetches the network. Never reads cookies or API keys.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


COLUMN_ALIASES = {
    "cache_write": [
        "Input (w/ Cache Write)",
        "Input (with Cache Write)",
        "input_w_cache_write",
        "Cache Write",
    ],
    "cache_read": ["Cache Read", "cache_read", "CacheRead"],
    "output": ["Output Tokens", "Output", "output_tokens"],
    "total": ["Total Tokens", "Total", "total_tokens"],
    "uncached": [
        "Input (w/o Cache Write)",
        "Input (without Cache Write)",
        "input_wo_cache_write",
    ],
    "model": ["Model", "model"],
    "kind": ["Kind", "Cost", "Status"],
    "max_mode": ["Max Mode", "MaxMode"],
}


def _parse_int(value: str | int | float | None) -> int:
    if value is None:
        return 0
    if isinstance(value, (int, float)):
        return int(value)
    text = str(value).strip().replace(",", "").replace(" ", "")
    if text.endswith(("K", "k")):
        return int(float(text[:-1]) * 1000)
    if text.endswith(("M", "m")):
        return int(float(text[:-1]) * 1_000_000)
    return int(float(text)) if text else 0


def _pick(row: dict[str, str], keys: list[str]) -> str | None:
    lower = {k.lower().strip(): v for k, v in row.items()}
    for key in keys:
        if key in row and row[key] not in (None, ""):
            return row[key]
        if key.lower() in lower and lower[key.lower()] not in (None, ""):
            return lower[key.lower()]
    return None


def load_csv_rows(path: Path) -> list[dict[str, int | str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        rows: list[dict[str, int | str]] = []
        for raw in reader:
            model = _pick(raw, COLUMN_ALIASES["model"]) or ""
            if "luna" not in model.lower() and model:
                # keep luna rows; if model blank, still try
                continue
            total = _parse_int(_pick(raw, COLUMN_ALIASES["total"]))
            if total <= 0:
                continue
            rows.append(
                {
                    "model": model,
                    "kind": _pick(raw, COLUMN_ALIASES["kind"]) or "",
                    "max_mode": _pick(raw, COLUMN_ALIASES["max_mode"]) or "",
                    "cw": _parse_int(_pick(raw, COLUMN_ALIASES["cache_write"])),
                    "nocw": _parse_int(_pick(raw, COLUMN_ALIASES["uncached"])),
                    "cread": _parse_int(_pick(raw, COLUMN_ALIASES["cache_read"])),
                    "out": _parse_int(_pick(raw, COLUMN_ALIASES["output"])),
                    "total": total,
                }
            )
        return rows


def service_total(tokens: dict) -> int:
    return int(tokens.get("input_tokens", 0)) + int(tokens.get("output_tokens", 0))


def phase_rows(record: dict) -> list[dict]:
    out = []
    for phase in record.get("phases") or []:
        tok = phase.get("tokens") or {}
        out.append(
            {
                "index": phase.get("index"),
                "role": phase.get("role"),
                "cw": int(tok.get("cache_write_tokens", 0)),
                "cread": int(tok.get("cache_read_tokens", 0)),
                "out": int(tok.get("output_tokens", 0)),
                "input": int(tok.get("input_tokens", 0)),
                "total": service_total(tok),
                "sdk": int(tok.get("total_tokens", 0)),
            }
        )
    return out


def match_panel_to_phases(panel: list[dict], phases: list[dict]) -> list[tuple[dict, dict]]:
    by_total = {}
    for row in panel:
        by_total.setdefault(int(row["total"]), []).append(row)
    matched = []
    for phase in phases:
        bucket = by_total.get(int(phase["total"]))
        if not bucket:
            raise SystemExit(f"No panel row with Total={phase['total']} for phase {phase['index']}")
        matched.append((bucket.pop(0), phase))
    return matched


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, required=True)
    parser.add_argument("--csv", type=Path, help="Cursor usage export CSV")
    parser.add_argument(
        "--expect-service",
        type=int,
        help="If no CSV, only print harness service/sdk and expected panel total",
    )
    args = parser.parse_args()

    record = json.loads(args.record.read_text(encoding="utf-8"))
    tokens = record.get("total_tokens") or {}
    service = int(record.get("service_total_tokens") or service_total(tokens))
    sdk = int(record.get("sdk_total_tokens") or tokens.get("total_tokens") or 0)
    cw = int(tokens.get("cache_write_tokens", 0))
    cr = int(tokens.get("cache_read_tokens", 0))
    out = int(tokens.get("output_tokens", 0))
    inp = int(tokens.get("input_tokens", 0))

    print(f"run_id={record.get('run_id')}")
    print(f"service_total={service}")
    print(f"sdk_total={sdk}")
    print(f"accounting_valid={service + cw + cr == sdk}")
    print(f"components input={inp} output={out} cache_read={cr} cache_write={cw}")

    if not args.csv:
        print(f"expected_panel_total={service}")
        return 0

    panel = load_csv_rows(args.csv)
    phases = phase_rows(record)
    # Prefer rows whose totals match this job's phase totals
    phase_totals = {p["total"] for p in phases}
    panel_job = [r for r in panel if int(r["total"]) in phase_totals]
    if len(panel_job) < len(phases):
        # fallback: take all luna rows and hope match_panel works
        panel_job = panel

    pairs = match_panel_to_phases(panel_job, phases)
    sum_cw = sum(int(p["cw"]) for p, _ in pairs)
    sum_cr = sum(int(p["cread"]) for p, _ in pairs)
    sum_out = sum(int(p["out"]) for p, _ in pairs)
    sum_total = sum(int(p["total"]) for p, _ in pairs)
    sum_nocw = sum(int(p["nocw"]) for p, _ in pairs)

    checks = {
        "service_total": sum_total == service,
        "cache_write": sum_cw == cw,
        "cache_read": sum_cr == cr,
        "output": sum_out == out,
        "input": sum_cw + sum_nocw + sum_cr == inp,
    }
    print("phase_matches:")
    for prow, phase in pairs:
        ok = (
            int(prow["cw"]) == phase["cw"]
            and int(prow["cread"]) == phase["cread"]
            and int(prow["out"]) == phase["out"]
            and int(prow["total"]) == phase["total"]
        )
        print(
            f"  phase {phase['index']} {phase['role']}: panel_total={prow['total']} "
            f"exact={ok}"
        )
    print("job_checks:", checks)
    print("ALL_EXACT" if all(checks.values()) else "MISMATCH")
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
