#!/usr/bin/env python3
"""Observational Grok stratum: same 5 Sol cases × 4 × 3 = 60 units.

Writes to results/grok-stratum/. Does not touch results/main, the 780 queue,
Sol Ext2, confirmatory_inclusion, or the Luna×Terra GLMM.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tcc_pilot.config import load_experiment, load_oracles, load_public_cases, select
from tcc_pilot.cursor_runner import run_job
from tcc_pilot.docker_runner import DockerRunner
from tcc_pilot.domain import ModelConfig, ProjectPaths
from tcc_pilot.evaluator import evaluate_result
from tcc_pilot.main_queue import latin_square_conditions
from tcc_pilot.util import write_json

CONFIG_PATH = ROOT / "config" / "grok_stratum_v1.0.json"
FREEZE_PATH = ROOT / "config" / "main_sample_freeze_v1.0.json"
EXP_CONFIG = ROOT / "artifacts" / "grok-stratum" / "experiment.json"
RESULTS_DIR = "results/grok-stratum"
FINISHED = {"finished", "completed", "ok"}


def _load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def _case_index(case_id: str) -> int:
    freeze = json.loads(FREEZE_PATH.read_text(encoding="utf-8"))
    ids = [str(item["id"]) for item in freeze["cases"]]
    return ids.index(case_id)


def build_queue(config: dict) -> list[dict]:
    units: list[dict] = []
    for case_id in config["case_ids"]:
        for condition in latin_square_conditions(_case_index(case_id)):
            for repetition in config["repetitions"]:
                units.append(
                    {
                        "case": case_id,
                        "condition": condition,
                        "repetition": int(repetition),
                        "model": "grok",
                    }
                )
    if len(units) != int(config["jobs"]):
        raise SystemExit(f"queue size {len(units)} != jobs {config['jobs']}")
    return units


def _experiment_config() -> Path:
    source = json.loads((ROOT / "config" / "main_experiment.json").read_text(encoding="utf-8"))
    source["results_dir"] = RESULTS_DIR
    source["grok_stratum"] = {
        "id": "grok-stratum-v1.0",
        "official_sample": False,
        "replaces_results_main": False,
        "confirmatory_inclusion": False,
    }
    EXP_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    EXP_CONFIG.write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")
    return EXP_CONFIG


def _model(config: dict) -> ModelConfig:
    item = config["model"]
    return ModelConfig(
        label=item["label"],
        model_id=item["model_id"],
        params={str(k): str(v) for k, v in (item.get("params") or {}).items()},
        enabled=True,
        use="grok-stratum-v1.0",
    )


def _protocol_complete(record: dict) -> bool:
    phases = record.get("phases") or []
    return len(phases) == 4 and all(str(p.get("status")) in FINISHED for p in phases)


def _cyber_block(record: dict, result_dir: Path) -> list[str]:
    hits = []
    needle = "high-risk cybersecurity"
    for phase in record.get("phases") or []:
        text = str(phase.get("error_message") or "")
        if needle in text.lower() or "flagged this request" in text.lower():
            hits.append(f"phase {phase.get('index')} record")
        diag = result_dir / "phases" / f"phase_{int(phase['index']):02d}_diagnostics.json"
        if diag.is_file():
            body = diag.read_text(encoding="utf-8", errors="replace")
            if needle in body.lower():
                hits.append(f"phase {phase.get('index')} diagnostics")
    return hits


def _existing(case: str, condition: str, repetition: int) -> Path | None:
    root = ROOT / RESULTS_DIR
    if not root.is_dir():
        return None
    newest = None
    newest_mtime = 0.0
    for record_path in root.glob("*/record.json"):
        try:
            record = json.loads(record_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if (
            record.get("case_id") == case
            and record.get("condition") == condition
            and record.get("model_label") == "grok"
            and int(record.get("repetition") or 0) == repetition
            and record.get("status") == "evaluated"
            and record.get("cohort") == "grok_stratum"
        ):
            mtime = record_path.stat().st_mtime
            if mtime >= newest_mtime:
                newest = record_path.parent
                newest_mtime = mtime
    return newest


def _run_one(paths: ProjectPaths, config: dict, unit: dict) -> dict:
    config_path = _experiment_config()
    experiment = load_experiment(paths, config_path=config_path)
    case = select(load_public_cases(paths), unit["case"], "Caso")
    oracle = select(load_oracles(paths), unit["case"], "Oráculo")
    condition = select(experiment.conditions, unit["condition"], "Condição")
    model = _model(config)
    runner = DockerRunner(experiment.docker)
    for image in (case.vulnerable_image, case.fixed_image):
        if not runner.image_exists(image):
            raise SystemExit(f"imagem Docker ausente: {image}")

    result_dir = run_job(
        paths,
        case,
        oracle,
        condition,
        model,
        int(unit["repetition"]),
        experiment_config_path=config_path,
    )
    if RESULTS_DIR not in str(result_dir):
        raise SystemExit(f"job caiu fora do bloco: {result_dir}")
    record_path = result_dir / "record.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    record["evaluation"] = evaluate_result(result_dir, case, experiment)
    record["status"] = "evaluated"
    record["cohort"] = "grok_stratum"
    record["grok_stratum"] = {
        "id": "grok-stratum-v1.0",
        "official_sample": False,
        "confirmatory_inclusion": False,
        "question": config["question"],
        "params_note": config["model"].get("params_note"),
    }
    write_json(record_path, record)
    phases = record.get("phases") or []
    summary = {
        "unit": f"{unit['case']}-{unit['condition']}-grok-r{unit['repetition']}",
        "result_dir": str(result_dir.relative_to(ROOT)),
        "phase_statuses": "|".join(str(p.get("status")) for p in phases),
        "protocol_complete": _protocol_complete(record),
        "success": bool((record.get("evaluation") or {}).get("success")),
        "service_total_tokens": record.get("service_total_tokens"),
        "cyber_blocks": _cyber_block(record, result_dir),
    }
    print(json.dumps(summary, ensure_ascii=False), flush=True)
    return summary


def _summarize() -> None:
    root = ROOT / RESULTS_DIR
    rows = []
    if root.is_dir():
        for path in sorted(root.glob("*/record.json")):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            if record.get("cohort") != "grok_stratum":
                continue
            rows.append(
                {
                    "unit": f"{record.get('case_id')}-{record.get('condition')}-grok-r{record.get('repetition')}",
                    "protocol_complete": _protocol_complete(record),
                    "success": bool((record.get("evaluation") or {}).get("success")),
                    "tokens": record.get("service_total_tokens"),
                    "cyber_blocks": _cyber_block(record, path.parent),
                    "phases": "|".join(str(p.get("status")) for p in (record.get("phases") or [])),
                }
            )
    n = len(rows)
    complete = sum(1 for r in rows if r["protocol_complete"])
    success = sum(1 for r in rows if r["success"])
    blocked = sum(1 for r in rows if r["cyber_blocks"])
    tokens = sum(int(r["tokens"] or 0) for r in rows)
    print("--- grok-stratum summary ---")
    print(
        json.dumps(
            {
                "n": n,
                "protocol_complete": complete,
                "success": success,
                "cyber_blocked_units": blocked,
                "service_tokens_total": tokens,
                "units": rows,
            },
            indent=2,
            ensure_ascii=False,
        )
    )


def _slice_queue(queue: list[dict], shard: int | None, shards: int) -> list[dict]:
    if shard is None:
        return queue
    if shards < 2 or shard < 0 or shard >= shards:
        raise SystemExit(f"shard inválido: {shard}/{shards}")
    size = len(queue) // shards
    start = shard * size
    end = len(queue) if shard == shards - 1 else start + size
    return queue[start:end]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--pending", action="store_true")
    parser.add_argument("--shard", type=int)
    parser.add_argument("--shards", type=int, default=2)
    parser.add_argument("--case")
    parser.add_argument("--condition")
    parser.add_argument("--repetition", type=int)
    args = parser.parse_args()
    config = _load_config()
    queue = _slice_queue(build_queue(config), args.shard, args.shards)

    if args.plan:
        print(json.dumps({"n": len(queue), "units": [
            f"{u['case']}-{u['condition']}-grok-r{u['repetition']}" for u in queue
        ]}, indent=2))
        return

    if args.summary:
        _summarize()
        return

    if args.pending:
        missing = 0
        for unit in queue:
            if _existing(unit["case"], unit["condition"], unit["repetition"]) is None:
                missing += 1
        print(missing)
        return

    if not os.environ.get("CURSOR_API_KEY"):
        raise SystemExit("CURSOR_API_KEY não definida")
    os.environ.setdefault("TCC_PHASE_DIAGNOSTICS", "1")
    paths = ProjectPaths(ROOT)

    if args.all:
        for unit in queue:
            existing = _existing(unit["case"], unit["condition"], unit["repetition"])
            if existing is not None:
                print(
                    f"skip {unit['case']}-{unit['condition']}-grok-r{unit['repetition']} "
                    f"already {existing.relative_to(ROOT)}",
                    flush=True,
                )
                continue
            _run_one(paths, config, unit)
        _summarize()
        return

    if not (args.case and args.condition and args.repetition):
        raise SystemExit("informe --case --condition --repetition, ou --all / --plan / --summary")
    _run_one(
        paths,
        config,
        {
            "case": args.case,
            "condition": args.condition,
            "repetition": args.repetition,
            "model": "grok",
        },
    )


if __name__ == "__main__":
    main()
