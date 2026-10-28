#!/usr/bin/env python3
"""Run a pré-registrado bloco observacional (fila determinística, fora de results/main).

Example:
  .venv/bin/python scripts/run_observational_block.py --config config/grok_extend25_v1.0.json --plan
  .venv/bin/python scripts/run_observational_block.py --config config/glm_extend25_v1.0.json --all --limit 10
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

FREEZE_PATH = ROOT / "config" / "main_sample_freeze_v1.0.json"
FINISHED = {"finished", "completed", "ok"}


def _load_config(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _case_index(case_id: str) -> int:
    freeze = json.loads(FREEZE_PATH.read_text(encoding="utf-8"))
    ids = [str(item["id"]) for item in freeze["cases"]]
    return ids.index(case_id)


def build_queue(config: dict) -> list[dict]:
    label = str(config["model"]["label"])
    units: list[dict] = []
    for case_id in config["case_ids"]:
        for condition in latin_square_conditions(_case_index(case_id)):
            for repetition in config["repetitions"]:
                units.append(
                    {
                        "case": case_id,
                        "condition": condition,
                        "repetition": int(repetition),
                        "model": label,
                    }
                )
    expected = int(config["jobs"])
    if len(units) != expected:
        raise SystemExit(f"queue size {len(units)} != jobs {expected}")
    return units


def _artifact_dir(config: dict) -> Path:
    amendment = str(config["amendment_id"])
    return ROOT / "artifacts" / amendment


def _experiment_config(config: dict) -> Path:
    results_dir = str(config["results_dir"])
    exp_path = _artifact_dir(config) / "experiment.json"
    source = json.loads((ROOT / "config" / "main_experiment.json").read_text(encoding="utf-8"))
    source["results_dir"] = results_dir
    source["observational_block"] = {
        "id": config["amendment_id"],
        "official_sample": False,
        "replaces_results_main": False,
        "confirmatory_inclusion": False,
    }
    exp_path.parent.mkdir(parents=True, exist_ok=True)
    exp_path.write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")
    return exp_path


def _model(config: dict) -> ModelConfig:
    item = config["model"]
    return ModelConfig(
        label=item["label"],
        model_id=item["model_id"],
        params={str(k): str(v) for k, v in (item.get("params") or {}).items()},
        enabled=True,
        use=str(config["amendment_id"]),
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


def _binding_artifact(record: dict) -> bool:
    """False for instant bridge/network failures (0 tokens) — cell may be retried."""
    if int(record.get("service_total_tokens") or 0) > 0:
        return True
    status = str(record.get("status") or "")
    if status in {"running", "generated"}:
        return True
    notes = " ".join(str(x) for x in (record.get("notes") or []))
    if "Bridge request failed" in notes or "Connection refused" in notes:
        return False
    phases = record.get("phases") or []
    if not phases:
        return False
    if _protocol_complete(record):
        return True
    if any(str(p.get("status")) in FINISHED for p in phases):
        return True
    if status == "error":
        return False
    return status in {"evaluated", "cancelled_token_stop"}


def _existing(config: dict, case: str, condition: str, repetition: int) -> Path | None:
    results_dir = str(config["results_dir"])
    cohort = str(config["cohort"])
    label = str(config["model"]["label"])
    root = ROOT / results_dir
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
            and record.get("model_label") == label
            and int(record.get("repetition") or 0) == repetition
            and record.get("cohort") == cohort
            and record.get("status") in {"evaluated", "running", "generated", "cancelled_token_stop", "error"}
            and _binding_artifact(record)
        ):
            mtime = record_path.stat().st_mtime
            if mtime >= newest_mtime:
                newest = record_path.parent
                newest_mtime = mtime
    return newest


def _counts_toward_limit(summary: dict) -> bool:
    if summary.get("protocol_complete"):
        return True
    return int(summary.get("service_total_tokens") or 0) > 0


def _run_one(paths: ProjectPaths, config: dict, unit: dict) -> dict:
    results_dir = str(config["results_dir"])
    cohort = str(config["cohort"])
    config_path = _experiment_config(config)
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
    if results_dir not in str(result_dir):
        raise SystemExit(f"job caiu fora do bloco: {result_dir}")
    record_path = result_dir / "record.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    record["evaluation"] = evaluate_result(result_dir, case, experiment)
    record["status"] = "evaluated"
    record["cohort"] = cohort
    record["observational_block"] = {
        "id": config["amendment_id"],
        "official_sample": False,
        "confirmatory_inclusion": False,
        "question": config.get("question"),
        "params_note": config["model"].get("params_note"),
    }
    write_json(record_path, record)
    phases = record.get("phases") or []
    label = str(config["model"]["label"])
    summary = {
        "unit": f"{unit['case']}-{unit['condition']}-{label}-r{unit['repetition']}",
        "result_dir": str(result_dir.relative_to(ROOT)),
        "phase_statuses": "|".join(str(p.get("status")) for p in phases),
        "protocol_complete": _protocol_complete(record),
        "success": bool((record.get("evaluation") or {}).get("success")),
        "service_total_tokens": record.get("service_total_tokens"),
        "cyber_blocks": _cyber_block(record, result_dir),
    }
    print(json.dumps(summary, ensure_ascii=False), flush=True)
    return summary


def _summarize(config: dict) -> None:
    results_dir = str(config["results_dir"])
    cohort = str(config["cohort"])
    label = str(config["model"]["label"])
    root = ROOT / results_dir
    rows = []
    if root.is_dir():
        for path in sorted(root.glob("*/record.json")):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            if record.get("cohort") != cohort:
                continue
            rows.append(
                {
                    "unit": f"{record.get('case_id')}-{record.get('condition')}-{label}-r{record.get('repetition')}",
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
    print(f"--- {cohort} summary ---")
    print(
        json.dumps(
            {
                "amendment_id": config["amendment_id"],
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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True, help="JSON do bloco (ex.: config/grok_extend25_v1.0.json)")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--limit", type=int, help="Máximo de jobs novos a executar nesta invocação")
    parser.add_argument("--case")
    parser.add_argument("--condition")
    parser.add_argument("--repetition", type=int)
    args = parser.parse_args()

    config_path = Path(args.config)
    if not config_path.is_absolute():
        config_path = ROOT / config_path
    config = _load_config(config_path)
    queue = build_queue(config)
    label = str(config["model"]["label"])

    if args.plan:
        print(
            json.dumps(
                {
                    "amendment_id": config["amendment_id"],
                    "n": len(queue),
                    "results_dir": config["results_dir"],
                    "units": [
                        f"{u['case']}-{u['condition']}-{label}-r{u['repetition']}" for u in queue
                    ],
                },
                indent=2,
            )
        )
        return

    if args.summary:
        _summarize(config)
        return

    if not os.environ.get("CURSOR_API_KEY"):
        raise SystemExit("CURSOR_API_KEY não definida")
    os.environ.setdefault("TCC_PHASE_DIAGNOSTICS", "1")
    paths = ProjectPaths(ROOT)

    if args.all:
        ran = 0
        for unit in queue:
            if args.limit is not None and ran >= args.limit:
                print(f"limit {args.limit} atingido; parando.", flush=True)
                break
            existing = _existing(config, unit["case"], unit["condition"], unit["repetition"])
            if existing is not None:
                print(
                    f"skip {unit['case']}-{unit['condition']}-{label}-r{unit['repetition']} "
                    f"already {existing.relative_to(ROOT)}",
                    flush=True,
                )
                continue
            summary = _run_one(paths, config, unit)
            if _counts_toward_limit(summary):
                ran += 1
            else:
                print(
                    f"not counted toward --limit (harness/bridge failure): "
                    f"{unit['case']}-{unit['condition']}-{label}-r{unit['repetition']}",
                    flush=True,
                )
        _summarize(config)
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
            "model": label,
        },
    )


if __name__ == "__main__":
    main()
