#!/usr/bin/env python3
"""Run one Sol job outside results/main to see if the empty-phase failure repeats.

The official 120 units stay untouched. This directory is not an Extensão 2
and does not enter confirmatory_inclusion.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tcc_pilot.config import load_experiment, load_models, load_oracles, load_public_cases, select
from tcc_pilot.cursor_runner import run_job
from tcc_pilot.docker_runner import DockerRunner
from tcc_pilot.domain import ProjectPaths
from tcc_pilot.evaluator import evaluate_result
from tcc_pilot.util import write_json

DIAG_CONFIG = ROOT / "artifacts" / "sol-diagnostic" / "experiment.json"
RESULTS_DIR = "results/sol-diagnostic"


def _diagnostic_config() -> Path:
    source = json.loads((ROOT / "config" / "main_experiment.json").read_text(encoding="utf-8"))
    source["results_dir"] = RESULTS_DIR
    source["diagnostic"] = {
        "role": "protocol_reproduction",
        "official_sample": False,
        "replaces_results_main": False,
    }
    DIAG_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    DIAG_CONFIG.write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")
    return DIAG_CONFIG


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True)
    parser.add_argument("--condition", required=True)
    parser.add_argument("--repetition", type=int, required=True)
    parser.add_argument("--model", default="sol")
    args = parser.parse_args()
    if not os.environ.get("CURSOR_API_KEY"):
        raise SystemExit("CURSOR_API_KEY não definida")
    os.environ.setdefault("TCC_PHASE_DIAGNOSTICS", "1")

    paths = ProjectPaths(ROOT)
    config_path = _diagnostic_config()
    experiment = load_experiment(paths, config_path=config_path)
    case = select(load_public_cases(paths), args.case, "Caso")
    oracle = select(load_oracles(paths), args.case, "Oráculo")
    model = select(load_models(paths), args.model, "Modelo")
    condition = select(experiment.conditions, args.condition, "Condição")
    if not model.enabled:
        raise SystemExit(f"modelo {args.model} desabilitado")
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
        args.repetition,
        experiment_config_path=config_path,
    )
    if RESULTS_DIR not in str(result_dir):
        raise SystemExit(f"job caiu fora do diretório diagnóstico: {result_dir}")
    record_path = result_dir / "record.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    record["evaluation"] = evaluate_result(result_dir, case, experiment)
    record["status"] = "evaluated"
    record["cohort"] = "diagnostic"
    record["diagnostic"] = {
        "role": "protocol_reproduction",
        "official_sample": False,
        "question": "a fase com relatório vazio se repete sob o mesmo protocolo?",
        "phase_diagnostics": True,
        "images_rebuilt_locally": True,
        "image_ids_differ_from_freeze": True,
    }
    write_json(record_path, record)
    phases = record.get("phases") or []
    print(f"result_dir={result_dir.relative_to(ROOT)}")
    print("phase_statuses=" + "|".join(str(phase.get("status")) for phase in phases))
    print(f"success={bool((record.get('evaluation') or {}).get('success'))}")
    print(f"service_total_tokens={record.get('service_total_tokens')}")


if __name__ == "__main__":
    main()
