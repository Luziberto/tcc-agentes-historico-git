#!/usr/bin/env python3
"""Eligibility pilot: can a non-OpenAI model complete the frozen protocol?

Writes to results/eligibility-pilot/. Does not touch results/main, the 780-unit
queue, Sol Ext2, or confirmatory_inclusion.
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
from tcc_pilot.util import write_json

PILOT_PATH = ROOT / "config" / "eligibility_pilot_v1.0.json"
EXP_CONFIG = ROOT / "artifacts" / "eligibility-pilot" / "experiment.json"
RESULTS_DIR = "results/eligibility-pilot"
FINISHED = {"finished", "completed", "ok"}


def _load_pilot() -> dict:
    return json.loads(PILOT_PATH.read_text(encoding="utf-8"))


def _pilot_experiment() -> Path:
    source = json.loads((ROOT / "config" / "main_experiment.json").read_text(encoding="utf-8"))
    source["results_dir"] = RESULTS_DIR
    source["eligibility_pilot"] = {
        "id": "eligibility-pilot-v1.0",
        "official_sample": False,
        "replaces_results_main": False,
        "confirmatory_inclusion": False,
    }
    EXP_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    EXP_CONFIG.write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")
    return EXP_CONFIG


def _model(pilot: dict, label: str) -> ModelConfig:
    item = pilot["models"][label]
    return ModelConfig(
        label=item["label"],
        model_id=item["model_id"],
        params={str(k): str(v) for k, v in (item.get("params") or {}).items()},
        enabled=True,
        use="eligibility-pilot-v1.0",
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
        report = phase.get("report_file")
        diag = result_dir / "phases" / f"phase_{int(phase['index']):02d}_diagnostics.json"
        if diag.is_file():
            body = diag.read_text(encoding="utf-8", errors="replace")
            if needle in body.lower():
                hits.append(f"phase {phase.get('index')} diagnostics")
        if report:
            path = result_dir / "phases" / str(report)
            if path.is_file() and needle in path.read_text(encoding="utf-8", errors="replace").lower():
                hits.append(f"phase {phase.get('index')} report")
    return hits


def _existing(case: str, condition: str, model: str, repetition: int) -> Path | None:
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
            and record.get("model_label") == model
            and int(record.get("repetition") or 0) == repetition
            and record.get("status") == "evaluated"
        ):
            mtime = record_path.stat().st_mtime
            if mtime >= newest_mtime:
                newest = record_path.parent
                newest_mtime = mtime
    return newest


def _run_one(paths: ProjectPaths, pilot: dict, unit: dict) -> dict:
    label = str(unit["model"])
    if label == "glm" and pilot.get("hold_glm_until_kimi_closes"):
        raise SystemExit("GLM está em hold até o Kimi fechar as 8 unidades")
    config_path = _pilot_experiment()
    experiment = load_experiment(paths, config_path=config_path)
    case = select(load_public_cases(paths), unit["case"], "Caso")
    oracle = select(load_oracles(paths), unit["case"], "Oráculo")
    condition = select(experiment.conditions, unit["condition"], "Condição")
    model = _model(pilot, label)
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
        raise SystemExit(f"job caiu fora do piloto: {result_dir}")
    record_path = result_dir / "record.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    record["evaluation"] = evaluate_result(result_dir, case, experiment)
    record["status"] = "evaluated"
    record["cohort"] = "eligibility"
    record["eligibility_pilot"] = {
        "id": "eligibility-pilot-v1.0",
        "official_sample": False,
        "confirmatory_inclusion": False,
        "question": pilot["question"],
        "params_note": pilot["models"][label].get("params_note"),
    }
    write_json(record_path, record)
    phases = record.get("phases") or []
    statuses = "|".join(str(p.get("status")) for p in phases)
    complete = _protocol_complete(record)
    blocks = _cyber_block(record, result_dir)
    summary = {
        "unit": f"{unit['case']}-{unit['condition']}-{label}-r{unit['repetition']}",
        "result_dir": str(result_dir.relative_to(ROOT)),
        "phase_statuses": statuses,
        "protocol_complete": complete,
        "success": bool((record.get("evaluation") or {}).get("success")),
        "service_total_tokens": record.get("service_total_tokens"),
        "cyber_blocks": blocks,
    }
    print(json.dumps(summary, ensure_ascii=False), flush=True)
    return summary


def _summarize_all() -> None:
    root = ROOT / RESULTS_DIR
    rows = []
    if root.is_dir():
        for path in sorted(root.glob("*/record.json")):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            if record.get("cohort") != "eligibility":
                continue
            rows.append(
                {
                    "unit": f"{record.get('case_id')}-{record.get('condition')}-{record.get('model_label')}-r{record.get('repetition')}",
                    "protocol_complete": _protocol_complete(record),
                    "success": bool((record.get("evaluation") or {}).get("success")),
                    "tokens": record.get("service_total_tokens"),
                    "cyber_blocks": _cyber_block(record, path.parent),
                    "phases": "|".join(str(p.get("status")) for p in (record.get("phases") or [])),
                }
            )
    n = len(rows)
    ok = sum(1 for r in rows if r["protocol_complete"])
    blocked = sum(1 for r in rows if r["cyber_blocks"])
    print("--- eligibility summary ---")
    print(json.dumps({"n": n, "protocol_complete": ok, "cyber_blocked_units": blocked, "units": rows}, indent=2, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="kimi", choices=("kimi", "glm"))
    parser.add_argument("--case")
    parser.add_argument("--condition")
    parser.add_argument("--repetition", type=int)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()
    if args.summary:
        _summarize_all()
        return
    if not os.environ.get("CURSOR_API_KEY"):
        raise SystemExit("CURSOR_API_KEY não definida")
    os.environ.setdefault("TCC_PHASE_DIAGNOSTICS", "1")
    pilot = _load_pilot()
    paths = ProjectPaths(ROOT)

    if args.all:
        queue = [u for u in pilot["queue_kimi"] if u["model"] == args.model]
        if args.model == "glm":
            raise SystemExit("GLM em hold; rode --model kimi --all primeiro")
        summaries = []
        for unit in queue:
            existing = _existing(unit["case"], unit["condition"], unit["model"], unit["repetition"])
            if existing is not None:
                print(f"skip {unit['case']}-{unit['condition']}-{unit['model']}-r{unit['repetition']} already {existing.relative_to(ROOT)}")
                continue
            summaries.append(_run_one(paths, pilot, unit))
        _summarize_all()
        return

    if not (args.case and args.condition and args.repetition):
        raise SystemExit("informe --case --condition --repetition, ou --all, ou --summary")
    unit = {
        "case": args.case,
        "condition": args.condition,
        "repetition": args.repetition,
        "model": args.model,
    }
    _run_one(paths, pilot, unit)


if __name__ == "__main__":
    main()
