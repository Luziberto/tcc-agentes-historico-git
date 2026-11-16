#!/usr/bin/env python3
"""Cruza export usage-events (Cursor) com started_at/finished_at dos record.json do harness."""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_COHORTS = [
    "grok-extend25",
    "glm-extend25",
    "composer-all30",
    "grok-stratum",
    "glm-stratum",
]

# Painel fora do protocolo. Não atribuir a job nem somar em unassigned.
# 19:39 -03 = 22:39 UTC. A segunda janela cobre CSV que grave o relógio do painel sem fuso.
# 89.7K no painel = arredondamento a 1 decimal: 89_650–89_749 tokens.
MANUAL_EXCLUSIONS = [
    {
        "id": "2026-11-05-grok-medium-89.7k",
        "model": "grok-4.7-medium",
        "tokens_min": 89_650,
        "tokens_max": 89_749,
        "windows_utc": [
            ("2026-11-05T22:37:00+00:00", "2026-11-05T22:41:00+00:00"),
            ("2026-11-05T19:37:00+00:00", "2026-11-05T19:41:00+00:00"),
        ],
        "note": (
            "Painel Nov 5, 07:39 PM, Included, grok-4.7-medium, 89.7K. "
            "Pesquisador: ignorar na vinculação. Fila do harness encerrou 15:01 -03."
        ),
    }
]


def parse_dt(s: str | None) -> datetime | None:
    if not s:
        return None
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def load_jobs(
    results_root: Path,
    cohorts: list[str],
    cutoff: datetime | None,
) -> list[dict]:
    jobs: list[dict] = []
    for cohort in cohorts:
        base = results_root / cohort
        if not base.is_dir():
            continue
        for rec_path in base.glob("*/record.json"):
            rec = json.loads(rec_path.read_text(encoding="utf-8"))
            st = parse_dt(rec.get("started_at"))
            fn = parse_dt(rec.get("finished_at"))
            if cutoff and st and st < cutoff:
                continue
            if not st:
                m = re.match(r"(\d{8}T\d{6})Z", rec_path.parent.name)
                if m:
                    st = datetime.strptime(m.group(1), "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc)
            jobs.append(
                {
                    "dir": rec_path.parent.name,
                    "unit": (
                        f"{rec['case_id']}-{rec['condition']}-{rec.get('model', '?')}-r{rec['repetition']}"
                    ),
                    "cohort": rec.get("cohort", cohort.replace("-", "_")),
                    "started": st,
                    "finished": fn,
                    "harness_tokens": int(rec.get("service_total_tokens") or 0),
                }
            )
    return [j for j in jobs if j["started"]]


def _exclusion_hit(event: dict) -> str | None:
    for rule in MANUAL_EXCLUSIONS:
        if event["model"] != rule["model"]:
            continue
        tokens = event["tokens"]
        if not (rule["tokens_min"] <= tokens <= rule["tokens_max"]):
            continue
        for start_s, end_s in rule["windows_utc"]:
            start = parse_dt(start_s)
            end = parse_dt(end_s)
            if start and end and start <= event["dt"] <= end:
                return rule["id"]
    return None


def load_events(csv_path: Path) -> tuple[list[dict], list[dict]]:
    events: list[dict] = []
    excluded: list[dict] = []
    with csv_path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            kind = (row.get("Kind") or "Included").strip()
            if kind != "Included":
                continue
            raw = row["Date"]
            dt = parse_dt(raw if raw.endswith("Z") else raw + "+00:00")
            event = {
                "dt": dt,
                "model": row["Model"],
                "tokens": int(row["Total Tokens"] or 0),
            }
            rule_id = _exclusion_hit(event)
            if rule_id:
                event["exclusion_id"] = rule_id
                excluded.append(event)
                continue
            events.append(event)
    events.sort(key=lambda e: e["dt"])
    return events, excluded


def assign_events_to_jobs(
    events: list[dict],
    jobs: list[dict],
    buffer: timedelta,
) -> tuple[dict[str, dict[str, int]], dict[str, int]]:
    job_models: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    unassigned: dict[str, int] = defaultdict(int)
    for ev in events:
        matched = [
            j
            for j in jobs
            if j["started"] - buffer
            <= ev["dt"]
            <= (j["finished"] or j["started"]) + buffer
        ]
        if not matched:
            unassigned[ev["model"]] += ev["tokens"]
            continue
        j = min(
            matched,
            key=lambda x: ((x["finished"] or x["started"]) - x["started"]).total_seconds(),
        )
        job_models[j["dir"]][ev["model"]] += ev["tokens"]
    return job_models, unassigned


def overnight_windows(log_dir: Path) -> list[tuple[str, datetime, datetime]]:
    out: list[tuple[str, datetime, datetime]] = []
    for lp in sorted(log_dir.glob("overnight_extend25_usd400_*.log")):
        text = lp.read_text(encoding="utf-8", errors="replace")
        sm = re.search(r"overnight extend25 start (\S+)", text)
        em = re.search(r"overnight extend25 end (\S+)", text)
        if not sm or not em:
            continue
        start = datetime.fromisoformat(sm.group(1)).astimezone(timezone.utc)
        end = datetime.fromisoformat(em.group(1)).astimezone(timezone.utc)
        out.append((lp.name, start, end))
    return out


def summarize_wave(events: list[dict], start: datetime, end: datetime) -> dict[str, int]:
    by_model: dict[str, int] = defaultdict(int)
    for ev in events:
        if start <= ev["dt"] <= end:
            by_model[ev["model"]] += ev["tokens"]
    return dict(by_model)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("usage_csv", type=Path)
    ap.add_argument(
        "--cutoff",
        default="2026-10-12T13:00:00+00:00",
        help="Ignora jobs iniciados antes (conta US$400 extend25).",
    )
    ap.add_argument(
        "--out-csv",
        type=Path,
        default=ROOT / "docs/data/usage_crossref_latest.csv",
    )
    ap.add_argument(
        "--out-json",
        type=Path,
        default=ROOT / "docs/data/usage_crossref_latest_summary.json",
    )
    args = ap.parse_args()

    cutoff = parse_dt(args.cutoff)
    jobs = load_jobs(ROOT / "results", DEFAULT_COHORTS, cutoff)
    events, excluded = load_events(args.usage_csv)
    buffer = timedelta(minutes=2)
    job_models, unassigned = assign_events_to_jobs(events, jobs, buffer)

    rows: list[dict] = []
    for j in sorted(jobs, key=lambda x: x["started"]):
        m = job_models[j["dir"]]
        comp = m.get("composer-2.5", 0) + m.get("composer-2.5-fast", 0)
        prot = m.get("grok-4.7-medium", 0) + m.get("glm-5.2-high", 0)
        if j["cohort"] == "composer_all30":
            # Pin fast=true: painel cobra composer-2.5-fast; composer-2.5 é stack residual.
            prot = m.get("composer-2.5-fast", 0)
        rows.append(
            {
                "unit": j["unit"],
                "cohort": j["cohort"],
                "started_utc": j["started"].isoformat(),
                "finished_utc": (j["finished"].isoformat() if j["finished"] else ""),
                "harness_service_tokens": j["harness_tokens"],
                "csv_grok_4_7_medium": m.get("grok-4.7-medium", 0),
                "csv_glm_5_2_high": m.get("glm-5.2-high", 0),
                "csv_composer_2_5": comp,
                "csv_grok_xhigh": m.get("grok-4.7-xhigh", 0),
                "csv_protocol_sum": prot,
                "csv_all_models_in_window": sum(m.values()),
            }
        )

    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    if rows:
        with args.out_csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    cohort_totals: dict[str, dict] = {}
    for cohort in sorted({r["cohort"] for r in rows}):
        sub = [r for r in rows if r["cohort"] == cohort]
        cohort_totals[cohort] = {
            "jobs": len(sub),
            "harness_service_tokens": sum(r["harness_service_tokens"] for r in sub),
            "csv_protocol_tokens": sum(r["csv_protocol_sum"] for r in sub),
            "csv_composer_tokens": sum(r["csv_composer_2_5"] for r in sub),
        }

    waves = []
    for name, start, end in overnight_windows(ROOT / "logs"):
        bm = summarize_wave(events, start, end)
        waves.append(
            {
                "log": name,
                "start_utc": start.isoformat(),
                "end_utc": end.isoformat(),
                "grok_4_7_medium": bm.get("grok-4.7-medium", 0),
                "glm_5_2_high": bm.get("glm-5.2-high", 0),
                "composer_2_5": bm.get("composer-2.5", 0),
                "grok_4_7_xhigh": bm.get("grok-4.7-xhigh", 0),
            }
        )

    summary = {
        "usage_csv": str(args.usage_csv.resolve()),
        "csv_event_count": len(events),
        "csv_range_utc": {
            "min": events[0]["dt"].isoformat(),
            "max": events[-1]["dt"].isoformat(),
        },
        "job_count": len(rows),
        "cohort_totals": cohort_totals,
        "excluded_manual": [
            {
                "id": rule["id"],
                "note": rule["note"],
                "events": sum(1 for ev in excluded if ev["exclusion_id"] == rule["id"]),
                "tokens": sum(ev["tokens"] for ev in excluded if ev["exclusion_id"] == rule["id"]),
            }
            for rule in MANUAL_EXCLUSIONS
        ],
        "unassigned_tokens_by_model": dict(sorted(unassigned.items(), key=lambda x: -x[1])),
        "overnight_waves": waves[-8:],
        "per_job_csv": str(args.out_csv.resolve()),
    }
    args.out_json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
